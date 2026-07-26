import os
import subprocess
from contextlib import suppress
from dataclasses import replace
from math import ceil, floor
from pathlib import Path
from typing import Callable, Iterable, Iterator
from uuid import uuid4

import numpy as np
from loguru import logger
from tqdm import tqdm

import ffmpeg

# 初始化ffmpeg路径配置（优先使用本地ffmpeg）
from sorawm.utils.ffmpeg_utils import (
    init_ffmpeg,
    is_encoder_usable,
    nvenc_requested,
)
from sorawm.utils.imputation_utils import (
    find_2d_data_bkps,
    find_idxs_interval,
    get_interval_average_bbox,
)
from sorawm.schemas import CleanerType
from sorawm.cleaner.e2fgvi_hq_cleaner import (
    E2FGVIHQCleaner,
    E2FGVIHQConfig,
)
from sorawm.utils.video_utils import VideoLoader
from sorawm.watermark_cleaner import WaterMarkCleaner
from sorawm.watermark_detector import SoraWaterMarkDetector

init_ffmpeg()


def _frame_batches(
    frames: Iterable[np.ndarray], batch_size: int
) -> Iterator[list[np.ndarray]]:
    batch = []
    for frame in frames:
        batch.append(frame)
        if len(batch) == batch_size:
            yield batch
            batch = []
    if batch:
        yield batch


def _finish_encoder(process, timeout: float = 30) -> int:
    """Close an FFmpeg pipe and ensure its child process exits."""
    with suppress(BrokenPipeError, OSError):
        if process.stdin is not None and not process.stdin.closed:
            process.stdin.close()

    try:
        return process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        process.terminate()
        try:
            return process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            return process.wait()


class AudioMergeError(RuntimeError):
    """Report an audio failure without losing the completed video-only file."""

    def __init__(self, recovery_path: Path, cause: Exception):
        self.recovery_path = recovery_path
        super().__init__(
            "Audio could not be merged. The cleaned video was preserved at "
            f"{recovery_path}"
        )
        self.__cause__ = cause


class SoraWM:
    def __init__(
        self,
        cleaner_type: CleanerType | str = CleanerType.LAMA,
        enable_torch_compile: bool | None = None,
        use_bf16: bool | None = None,
    ):
        self.cleaner_type = CleanerType(cleaner_type)
        self.mask_padding = 0
        self.detector = SoraWaterMarkDetector()
        if self.cleaner_type == CleanerType.LAMA:
            self.cleaner = WaterMarkCleaner()
        else:
            temporal_config = E2FGVIHQConfig.from_environment()
            if enable_torch_compile is not None:
                temporal_config = replace(
                    temporal_config,
                    enable_torch_compile=enable_torch_compile,
                )
            if use_bf16 is not None:
                temporal_config = replace(
                    temporal_config,
                    use_bf16=use_bf16,
                )
            self.mask_padding = temporal_config.mask_padding
            self.cleaner = E2FGVIHQCleaner(config=temporal_config)
        self.encoder = (
            "h264_nvenc"
            if (
                self.cleaner.device.type == "cuda"
                and nvenc_requested()
                and is_encoder_usable("h264_nvenc")
            )
            else "libx264"
        )
        logger.info("Video encoder ready: {}", self.encoder)

    @property
    def runtime_summary(self) -> str:
        precision = "FP16" if self.detector.use_half else "FP32"
        if self.cleaner_type == CleanerType.LAMA:
            cleaner_summary = f"LaMa FP32 x{self.cleaner.batch_size}"
        else:
            cleaner_summary = self.cleaner.runtime_summary
        return (
            f"{self.cleaner.device} | YOLO {precision} x"
            f"{self.detector.batch_size} | {cleaner_summary} | "
            f"{self.encoder}"
        )

    def _get_output_options(self, original_bitrate: str | None) -> dict[str, str]:
        if self.encoder == "h264_nvenc":
            options = {
                "pix_fmt": "yuv420p",
                "vcodec": "h264_nvenc",
                "preset": os.environ.get("SORAWM_NVENC_PRESET", "p6"),
                "tune": "hq",
                "profile": "high",
                "rc": "vbr",
                "cq": os.environ.get("SORAWM_NVENC_CQ", "18"),
                "multipass": "qres",
                "spatial_aq": "1",
                "temporal_aq": "1",
                "rc-lookahead": "20",
                "bf": "3",
                "b_ref_mode": "middle",
                "gpu": "0",
            }
            if original_bitrate:
                target_bitrate = int(int(original_bitrate) * 1.2)
                options["video_bitrate"] = str(target_bitrate)
                options["maxrate"] = str(int(target_bitrate * 1.5))
                options["bufsize"] = str(target_bitrate * 2)
            else:
                options["video_bitrate"] = "0"
            return options

        options = {
            "pix_fmt": "yuv420p",
            "vcodec": "libx264",
            "preset": "slow",
        }
        if original_bitrate:
            options["video_bitrate"] = str(int(int(original_bitrate) * 1.2))
        else:
            options["crf"] = "18"
        return options

    def run(
        self,
        input_video_path: Path,
        output_video_path: Path,
        progress_callback: Callable[[int], None] | None = None,
    ):
        input_video_loader = VideoLoader(input_video_path)
        output_video_path.parent.mkdir(parents=True, exist_ok=True)
        width = input_video_loader.width
        height = input_video_loader.height
        fps = input_video_loader.fps
        total_frames = input_video_loader.total_frames

        temp_output_path = output_video_path.parent / f"temp_{output_video_path.name}"
        output_options = self._get_output_options(input_video_loader.original_bitrate)

        frame_bboxes = {}
        detect_missed = []
        bbox_centers = []
        bboxes = []

        logger.debug(
            f"total frames: {total_frames}, fps: {fps}, width: {width}, height: {height}"
        )
        logger.info("Runtime profile: {}", self.runtime_summary)
        detected_frames = 0
        with tqdm(total=total_frames, desc="Detect watermarks") as progress_bar:
            for frame_batch in _frame_batches(
                input_video_loader, self.detector.batch_size
            ):
                detection_batch = self.detector.detect_batch(frame_batch)
                for detection_result in detection_batch:
                    idx = detected_frames
                    if detection_result["detected"]:
                        frame_bboxes[idx] = {"bbox": detection_result["bbox"]}
                        x1, y1, x2, y2 = detection_result["bbox"]
                        bbox_centers.append((int((x1 + x2) / 2), int((y1 + y2) / 2)))
                        bboxes.append((x1, y1, x2, y2))
                    else:
                        frame_bboxes[idx] = {"bbox": None}
                        detect_missed.append(idx)
                        bbox_centers.append(None)
                        bboxes.append(None)
                    detected_frames += 1

                progress_bar.update(len(frame_batch))
                if progress_callback:
                    progress = 10 + int((detected_frames / max(total_frames, 1)) * 40)
                    progress_callback(min(progress, 50))

        if detected_frames != total_frames:
            logger.warning(
                "FFmpeg reported {} frames but decoded {}; using the decoded count",
                total_frames,
                detected_frames,
            )
            total_frames = detected_frames

        logger.debug(f"detect missed frames: {detect_missed}")
        # logger.debug(f"bbox centers: \n{bbox_centers}")
        if detect_missed:
            # 1. find the bkps of the bbox centers
            bkps = find_2d_data_bkps(bbox_centers)
            # add the start and end position, to form the complete interval boundaries
            bkps_full = [0] + bkps + [total_frames]
            # logger.debug(f"bkps intervals: {bkps_full}")

            # 2. calculate the average bbox of each interval
            interval_bboxes = get_interval_average_bbox(bboxes, bkps_full)
            # logger.debug(f"interval average bboxes: {interval_bboxes}")

            # 3. find the interval index of each missed frame
            missed_intervals = find_idxs_interval(detect_missed, bkps_full)
            # logger.debug(
            #     f"missed frame intervals: {list(zip(detect_missed, missed_intervals))}"
            # )

            # 4. fill the missed frames with the average bbox of the corresponding interval
            for missed_idx, interval_idx in zip(detect_missed, missed_intervals):
                if (
                    interval_idx < len(interval_bboxes)
                    and interval_bboxes[interval_idx] is not None
                ):
                    frame_bboxes[missed_idx]["bbox"] = interval_bboxes[interval_idx]
                    logger.debug(
                        f"Filled missed frame {missed_idx} with bbox:\n"
                        f" {interval_bboxes[interval_idx]}"
                    )
                else:
                    # if the interval has no valid bbox, use the previous and next frame to complete (fallback strategy)
                    before = max(missed_idx - 1, 0)
                    after = min(missed_idx + 1, total_frames - 1)
                    before_box = frame_bboxes[before]["bbox"]
                    after_box = frame_bboxes[after]["bbox"]
                    if before_box:
                        frame_bboxes[missed_idx]["bbox"] = before_box
                    elif after_box:
                        frame_bboxes[missed_idx]["bbox"] = after_box
        else:
            del bboxes
            del bbox_centers
            del detect_missed

        input_video_loader = VideoLoader(input_video_path)
        process_out = (
            ffmpeg.input(
                "pipe:",
                format="rawvideo",
                pix_fmt="bgr24",
                s=f"{width}x{height}",
                r=fps,
            )
            .output(str(temp_output_path), **output_options)
            .overwrite_output()
            .global_args("-loglevel", "error")
            .run_async(pipe_stdin=True)
        )

        encoding_complete = False
        try:
            cleaned_frames = 0
            with tqdm(total=total_frames, desc="Remove watermarks") as progress_bar:
                if self.cleaner_type == CleanerType.LAMA:
                    for frame_batch in _frame_batches(
                        input_video_loader, self.cleaner.batch_size
                    ):
                        masks = [
                            self._mask_from_bbox(
                                frame_bboxes[cleaned_frames + offset]["bbox"],
                                width,
                                height,
                                self.mask_padding,
                            )
                            for offset in range(len(frame_batch))
                        ]
                        cleaned_batch = self.cleaner.clean_batch(frame_batch, masks)
                        for cleaned_frame in cleaned_batch:
                            process_out.stdin.write(cleaned_frame.tobytes())

                        cleaned_frames += len(frame_batch)
                        progress_bar.update(len(frame_batch))
                        if progress_callback:
                            progress = 50 + int(
                                (cleaned_frames / max(total_frames, 1)) * 45
                            )
                            progress_callback(min(progress, 95))
                else:
                    def frame_mask_pairs():
                        for frame_index, frame in enumerate(input_video_loader):
                            yield frame, self._mask_from_bbox(
                                frame_bboxes[frame_index]["bbox"],
                                width,
                                height,
                                self.mask_padding,
                            )

                    for cleaned_frame in self.cleaner.iter_clean(frame_mask_pairs()):
                        process_out.stdin.write(cleaned_frame.tobytes())
                        cleaned_frames += 1
                        progress_bar.update(1)
                        if progress_callback:
                            progress = 50 + int(
                                (cleaned_frames / max(total_frames, 1)) * 45
                            )
                            progress_callback(min(progress, 95))

                if cleaned_frames != total_frames:
                    raise RuntimeError(
                        f"Cleaner returned {cleaned_frames} frames; "
                        f"expected {total_frames}"
                    )
            encoding_complete = True
        finally:
            encoder_return_code = _finish_encoder(process_out)
            if not encoding_complete or encoder_return_code != 0:
                with suppress(OSError):
                    temp_output_path.unlink()

        if encoder_return_code != 0:
            raise RuntimeError(f"{self.encoder} failed while encoding the output video")

        # 95% - 99%
        if progress_callback:
            progress_callback(95)

        self.merge_audio_track(input_video_path, temp_output_path, output_video_path)

        if progress_callback:
            progress_callback(99)

    def merge_audio_track(
        self, input_video_path: Path, temp_output_path: Path, output_video_path: Path
    ):
        logger.info("Merging audio track...")
        try:
            probe = ffmpeg.probe(str(input_video_path))
            has_audio = any(
                stream.get("codec_type") == "audio" for stream in probe["streams"]
            )
        except Exception as exc:
            raise AudioMergeError(temp_output_path, exc) from exc

        if has_audio:
            mux_suffix = output_video_path.suffix or ".mp4"
            mux_output_path = output_video_path.parent / (
                f".{output_video_path.stem}.{uuid4().hex}.mux{mux_suffix}"
            )
            try:
                video_stream = ffmpeg.input(str(temp_output_path))
                audio_stream = ffmpeg.input(str(input_video_path)).audio
                (
                    ffmpeg.output(
                        video_stream,
                        audio_stream,
                        str(mux_output_path),
                        vcodec="copy",
                        acodec="aac",
                    )
                    .overwrite_output()
                    .run(quiet=True)
                )
                mux_output_path.replace(output_video_path)
            except Exception as exc:
                with suppress(OSError):
                    mux_output_path.unlink()
                raise AudioMergeError(temp_output_path, exc) from exc
            else:
                # The video-only intermediate is expendable only after atomic commit.
                with suppress(OSError):
                    temp_output_path.unlink()
        else:
            logger.info("No audio track found; keeping the cleaned video only")
            temp_output_path.replace(output_video_path)

        logger.info("Saved cleaned video at: {}", output_video_path)

    @staticmethod
    def _mask_from_bbox(
        bbox,
        width: int,
        height: int,
        padding: int = 0,
    ) -> np.ndarray:
        mask = np.zeros((height, width), dtype=np.uint8)
        if bbox is None:
            return mask
        x1 = floor(float(bbox[0])) - padding
        y1 = floor(float(bbox[1])) - padding
        x2 = ceil(float(bbox[2])) + padding
        y2 = ceil(float(bbox[3])) + padding
        x1, x2 = max(0, x1), min(width, x2)
        y1, y2 = max(0, y1), min(height, y2)
        if x2 > x1 and y2 > y1:
            mask[y1:y2, x1:x2] = 255
        return mask


if __name__ == "__main__":
    from pathlib import Path

    input_video_path = Path(
        "resources/19700121_1645_68e0a027836c8191a50bea3717ea7485.mp4"
    )
    output_video_path = Path("outputs/sora_watermark_removed.mp4")
    sora_wm = SoraWM()
    sora_wm.run(input_video_path, output_video_path)
