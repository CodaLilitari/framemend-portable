# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
import gc
import os
import shutil
import subprocess
import tempfile
import threading
import time
from collections.abc import Callable, Iterable, Iterator
from contextlib import suppress
from dataclasses import replace
from math import ceil, floor
from pathlib import Path

import numpy as np
import torch
from loguru import logger
from tqdm import tqdm

import ffmpeg
from framemend.cleaner.e2fgvi_hq_cleaner import (
    E2FGVIHQCleaner,
    E2FGVIHQConfig,
)
from framemend.schemas import CleanerType, MaskCoverage, OutputQuality
from framemend.utils.download_utils import (
    raise_if_model_preparation_cancelled,
)

# 初始化ffmpeg路径配置（优先使用本地ffmpeg）
from framemend.utils.ffmpeg_utils import (
    get_ffmpeg_executable,
    init_ffmpeg,
    is_encoder_usable,
    nvenc_requested,
)
from framemend.utils.scene_utils import SceneCutDetector, merge_segment_boundaries
from framemend.utils.temporal_bbox_utils import (
    get_extra_mask_padding,
    stabilize_bboxes,
)
from framemend.utils.video_utils import VideoLoader
from framemend.watermark_cleaner import WaterMarkCleaner
from framemend.watermark_detector import FrameMendWatermarkDetector

init_ffmpeg()

_FFMPEG_MUX_TIMEOUT_SECONDS = 300
_CANCELABLE_COPY_CHUNK_BYTES = 8 * 1024 * 1024


def _raise_if_cancelled(
    cancel_event: threading.Event | None,
    message: str = "Video processing was stopped",
) -> None:
    """Raise promptly at cooperative boundaries without touching final outputs."""
    if cancel_event is not None and cancel_event.is_set():
        raise RuntimeError(message)


def _copy_file_cancelable(
    source_path: Path,
    destination_path: Path,
    *,
    cancel_event: threading.Event,
) -> None:
    """Copy one source file while retaining cancellation-safe staging semantics."""
    with Path(source_path).open("rb") as source, Path(destination_path).open(
        "wb"
    ) as destination:
        while True:
            _raise_if_cancelled(cancel_event)
            chunk = source.read(_CANCELABLE_COPY_CHUNK_BYTES)
            if not chunk:
                break
            destination.write(chunk)
        destination.flush()
        os.fsync(destination.fileno())
    _raise_if_cancelled(cancel_event)
    shutil.copystat(source_path, destination_path)


def _run_mux_command(
    command: list[str],
    *,
    timeout: int,
    cancel_event: threading.Event | None,
) -> subprocess.CompletedProcess[bytes]:
    """Run a mux command with cooperative cancellation when requested."""
    if cancel_event is None:
        return subprocess.run(
            command,
            capture_output=True,
            check=False,
            timeout=timeout,
        )
    if cancel_event.is_set():
        raise RuntimeError("FFmpeg stream preservation was stopped")

    creation_flags = 0
    if os.name == "nt":
        creation_flags = (
            getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            | getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )
    process = subprocess.Popen(
        command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        shell=False,
        creationflags=creation_flags,
    )
    started = time.monotonic()
    try:
        while True:
            try:
                stdout, stderr = process.communicate(timeout=0.25)
                return subprocess.CompletedProcess(
                    command,
                    process.returncode,
                    stdout,
                    stderr,
                )
            except subprocess.TimeoutExpired:
                pass
            if cancel_event.is_set():
                raise RuntimeError("FFmpeg stream preservation was stopped")
            if time.monotonic() - started > timeout:
                raise subprocess.TimeoutExpired(command, timeout)
    finally:
        if process.poll() is None:
            with suppress(OSError):
                process.terminate()
            with suppress(subprocess.TimeoutExpired):
                process.wait(timeout=5)
            if process.poll() is None:
                with suppress(OSError):
                    process.kill()
                with suppress(subprocess.TimeoutExpired):
                    process.wait(timeout=5)


def _reserve_staging_path(
    output_video_path: Path,
    purpose: str,
    suffix: str | None = None,
) -> Path:
    """Reserve a short same-directory path for atomic output promotion.

    Staging names must not repeat the user-visible output stem. Doing so can
    push an otherwise valid output past the legacy Windows MAX_PATH boundary.
    ``mkstemp`` provides collision-safe reservation while the same directory
    keeps the final ``replace`` atomic.
    """

    output_video_path = Path(output_video_path)
    output_video_path.parent.mkdir(parents=True, exist_ok=True)
    staging_suffix = suffix or output_video_path.suffix or ".tmp"
    descriptor, staging_name = tempfile.mkstemp(
        dir=output_video_path.parent,
        prefix=f".framemend-{purpose}-",
        suffix=staging_suffix,
    )
    os.close(descriptor)
    return Path(staging_name)


def _resolve_output_quality(
    output_quality: OutputQuality | str | None,
) -> OutputQuality:
    configured = output_quality or os.environ.get(
        "FRAMEMEND_OUTPUT_QUALITY",
        OutputQuality.SOURCE_FAITHFUL.value,
    )
    try:
        return OutputQuality(configured)
    except ValueError as exc:
        choices = ", ".join(profile.value for profile in OutputQuality)
        raise ValueError(
            f"Unknown output quality {configured!r}; choose one of: {choices}"
        ) from exc


def _resolve_mask_coverage(
    mask_coverage: MaskCoverage | str | None,
) -> MaskCoverage:
    configured = mask_coverage or os.environ.get(
        "FRAMEMEND_MASK_COVERAGE",
        MaskCoverage.STANDARD.value,
    )
    try:
        return MaskCoverage(configured)
    except ValueError as exc:
        choices = ", ".join(profile.value for profile in MaskCoverage)
        raise ValueError(
            f"Unknown mask coverage {configured!r}; choose one of: {choices}"
        ) from exc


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


def _create_cleaner(
    cleaner_type: CleanerType,
    *,
    enable_torch_compile: bool | None = None,
    use_bf16: bool | None = None,
    cancel_event: threading.Event | None = None,
):
    """Construct exactly the selected backend with no silent fallback."""
    raise_if_model_preparation_cancelled(cancel_event)
    cancel_kwargs = {"cancel_event": cancel_event} if cancel_event is not None else {}
    if cleaner_type == CleanerType.LAMA:
        cleaner = WaterMarkCleaner(**cancel_kwargs)
        return cleaner, 0

    if cleaner_type == CleanerType.E2FGVI_HQ:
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
        cleaner = E2FGVIHQCleaner(
            config=temporal_config,
            **cancel_kwargs,
        )
        return cleaner, temporal_config.mask_padding

    if cleaner_type == CleanerType.PROPAINTER:
        from framemend.cleaner.propainter_cleaner import ProPainterCleaner

        raise_if_model_preparation_cancelled(cancel_event)
        cleaner = ProPainterCleaner()
        raise_if_model_preparation_cancelled(cancel_event)
        return cleaner, int(getattr(cleaner.config, "mask_padding", 6))

    if cleaner_type == CleanerType.DIFFUERASER:
        from framemend.cleaner.diffueraser_cleaner import DiffuEraserCleaner

        raise_if_model_preparation_cancelled(cancel_event)
        cleaner = DiffuEraserCleaner()
        raise_if_model_preparation_cancelled(cancel_event)
        return cleaner, int(getattr(cleaner.config, "mask_padding", 8))

    if cleaner_type == CleanerType.UNBLEND:
        from framemend.cleaner.unblend_cleaner import UnblendCleaner

        return UnblendCleaner(**cancel_kwargs), 0

    raise ValueError(f"Unsupported cleaning backend: {cleaner_type}")


class FrameMend:
    def __init__(
        self,
        cleaner_type: CleanerType | str = CleanerType.LAMA,
        enable_torch_compile: bool | None = None,
        use_bf16: bool | None = None,
        cancel_event: threading.Event | None = None,
    ):
        raise_if_model_preparation_cancelled(cancel_event)
        self.cleaner_type = CleanerType(cleaner_type)
        self.detector = None
        self.cleaner = None
        cancel_kwargs = (
            {"cancel_event": cancel_event} if cancel_event is not None else {}
        )
        try:
            # Unblend matches its own mark and never loads the detector.
            if self.cleaner_type != CleanerType.UNBLEND:
                self.detector = FrameMendWatermarkDetector(**cancel_kwargs)
            raise_if_model_preparation_cancelled(cancel_event)
            self.cleaner, self.mask_padding = _create_cleaner(
                self.cleaner_type,
                enable_torch_compile=enable_torch_compile,
                use_bf16=use_bf16,
                cancel_event=cancel_event,
            )
            raise_if_model_preparation_cancelled(cancel_event)
        except Exception:
            self.close()
            raise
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

    def close(self) -> None:
        """Release detector and cleaner state before a different GPU phase."""
        cleaner = getattr(self, "cleaner", None)
        detector = getattr(self, "detector", None)
        self.cleaner = None
        self.detector = None

        for component in (cleaner, detector):
            try:
                close = getattr(component, "close", None)
                if callable(close):
                    close()
                elif component is not None and hasattr(component, "model"):
                    component.model = None
            except Exception as exc:
                logger.warning(
                    "A model cleanup hook failed; continuing CUDA cleanup: {}",
                    exc,
                )

        gc.collect()
        if torch.cuda.is_available():
            try:
                torch.cuda.empty_cache()
            except Exception as exc:
                logger.warning(
                    "CUDA cache cleanup reported an error: {}",
                    exc,
                )

    @property
    def runtime_summary(self) -> str:
        if self.detector is None:
            return (
                f"{self.cleaner.device} | no detector | "
                f"{self.cleaner.runtime_summary} | {self.encoder}"
            )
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

    def _get_output_options(
        self,
        original_bitrate: str | None,
        output_quality: OutputQuality | str = OutputQuality.SOURCE_FAITHFUL,
    ) -> dict[str, str]:
        output_quality = OutputQuality(output_quality)
        if output_quality == OutputQuality.LOSSLESS_MASTER:
            return {
                "pix_fmt": "bgr0",
                "vcodec": "ffv1",
                "level": "3",
                "coder": "1",
                "context": "1",
                "slicecrc": "1",
            }

        if self.encoder == "h264_nvenc":
            source_faithful = output_quality == OutputQuality.SOURCE_FAITHFUL
            options = {
                "pix_fmt": "yuv420p",
                "vcodec": "h264_nvenc",
                "preset": os.environ.get(
                    "FRAMEMEND_NVENC_PRESET",
                    "p7" if source_faithful else "p6",
                ),
                "tune": "hq",
                "profile": "high",
                "rc": "vbr",
                "cq": os.environ.get(
                    "FRAMEMEND_NVENC_CQ",
                    "16" if source_faithful else "18",
                ),
                "multipass": os.environ.get(
                    "FRAMEMEND_NVENC_MULTIPASS",
                    "fullres" if source_faithful else "qres",
                ),
                "spatial-aq": "1",
                "temporal-aq": "1",
                "rc-lookahead": "20",
                "bf": "3",
                "b_ref_mode": "middle",
                "gpu": "0",
            }
            if source_faithful:
                # Constant-quality mode must not be constrained by a source-derived
                # bitrate ceiling on complex scenes.
                options["video_bitrate"] = "0"
            elif original_bitrate:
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
        if output_quality == OutputQuality.SOURCE_FAITHFUL:
            options["crf"] = "16"
        elif original_bitrate:
            options["video_bitrate"] = str(int(int(original_bitrate) * 1.2))
        else:
            options["crf"] = "18"
        return options

    @staticmethod
    def _bbox_has_area(bbox) -> bool:
        if bbox is None or len(bbox) < 4:
            return False
        return float(bbox[2]) > float(bbox[0]) and float(bbox[3]) > float(bbox[1])

    @staticmethod
    def _preserve_unmodified_input(
        input_video_path: Path,
        output_video_path: Path,
        *,
        cancel_event: threading.Event | None = None,
    ) -> None:
        """Atomically preserve a video whose detector found no watermark."""
        input_video_path = Path(input_video_path)
        output_video_path = Path(output_video_path)
        _raise_if_cancelled(cancel_event)
        if input_video_path.resolve() == output_video_path.resolve():
            logger.info("No watermark detected; the source path is already the output")
            return

        output_video_path.parent.mkdir(parents=True, exist_ok=True)
        suffix = output_video_path.suffix or input_video_path.suffix or ".video"
        staging_path = _reserve_staging_path(
            output_video_path,
            "pass",
            suffix,
        )
        try:
            if input_video_path.suffix.casefold() == output_video_path.suffix.casefold():
                if cancel_event is None:
                    shutil.copy2(input_video_path, staging_path)
                else:
                    _copy_file_cancelable(
                        input_video_path,
                        staging_path,
                        cancel_event=cancel_event,
                    )
            else:
                command = [
                    get_ffmpeg_executable(),
                    "-hide_banner",
                    "-loglevel",
                    "error",
                    "-y",
                    "-i",
                    str(input_video_path),
                    "-map",
                    "0",
                    "-map_metadata",
                    "0",
                    "-map_chapters",
                    "0",
                    "-c",
                    "copy",
                    str(staging_path),
                ]
                if cancel_event is None:
                    result = subprocess.run(
                        command,
                        capture_output=True,
                        check=False,
                    )
                else:
                    result = _run_mux_command(
                        command,
                        timeout=_FFMPEG_MUX_TIMEOUT_SECONDS,
                        cancel_event=cancel_event,
                    )
                if result.returncode != 0:
                    error = result.stderr.decode(errors="replace").strip()
                    raise RuntimeError(
                        "No watermark was detected, but FFmpeg could not "
                        f"losslessly remux the source: {error or 'unknown error'}"
                    )

            _raise_if_cancelled(cancel_event)
            staging_path.replace(output_video_path)
        finally:
            with suppress(OSError):
                staging_path.unlink()

        logger.info(
            "No watermark detected; preserved the source without re-encoding at: {}",
            output_video_path,
        )

    def run(
        self,
        input_video_path: Path,
        output_video_path: Path,
        progress_callback: Callable[[int], None] | None = None,
        output_quality: OutputQuality | str | None = None,
        mask_coverage: MaskCoverage | str | None = None,
        cancel_event: threading.Event | None = None,
    ):
        input_video_path = Path(input_video_path)
        output_video_path = Path(output_video_path)
        _raise_if_cancelled(cancel_event)
        output_quality = _resolve_output_quality(output_quality)
        mask_coverage = _resolve_mask_coverage(mask_coverage)
        if (
            output_quality == OutputQuality.LOSSLESS_MASTER
            and output_video_path.suffix.casefold() != ".mkv"
        ):
            raise ValueError("The lossless-master profile requires an .mkv output path")

        if self.cleaner_type == CleanerType.UNBLEND:
            self._run_unblend(
                input_video_path,
                output_video_path,
                progress_callback=progress_callback,
                output_quality=output_quality,
                cancel_event=cancel_event,
            )
            return

        input_video_loader = VideoLoader(input_video_path)
        output_video_path.parent.mkdir(parents=True, exist_ok=True)
        width = input_video_loader.width
        height = input_video_loader.height
        fps = input_video_loader.fps
        total_frames = input_video_loader.total_frames

        frame_bboxes = {}
        detect_missed = []
        bboxes = []
        confidences = []
        scene_boundaries = []
        scene_detector = SceneCutDetector()

        logger.debug(
            f"total frames: {total_frames}, fps: {fps}, width: {width}, height: {height}"
        )
        logger.info(
            "Runtime profile: {} | output {} | mask {}",
            self.runtime_summary,
            output_quality.value,
            mask_coverage.value,
        )
        detected_frames = 0
        with tqdm(total=total_frames, desc="Detect watermarks") as progress_bar:
            for frame_batch in _frame_batches(
                input_video_loader, self.detector.batch_size
            ):
                _raise_if_cancelled(cancel_event)
                detection_batch = self.detector.detect_batch(frame_batch)
                for frame, detection_result in zip(frame_batch, detection_batch):
                    idx = detected_frames
                    if scene_detector.update(frame, idx):
                        scene_boundaries.append(idx)
                    if detection_result["detected"]:
                        frame_bboxes[idx] = {"bbox": detection_result["bbox"]}
                        x1, y1, x2, y2 = detection_result["bbox"]
                        bboxes.append((x1, y1, x2, y2))
                        confidences.append(detection_result.get("confidence"))
                    else:
                        frame_bboxes[idx] = {"bbox": None}
                        detect_missed.append(idx)
                        bboxes.append(None)
                        confidences.append(None)
                    detected_frames += 1

                progress_bar.update(len(frame_batch))
                if progress_callback:
                    progress = 10 + int((detected_frames / max(total_frames, 1)) * 40)
                    progress_callback(min(progress, 50))
                _raise_if_cancelled(cancel_event)

        if detected_frames != total_frames:
            logger.warning(
                "FFmpeg reported {} frames but decoded {}; using the decoded count",
                total_frames,
                detected_frames,
            )
            total_frames = detected_frames

        if detected_frames == 0:
            raise RuntimeError("FFmpeg decoded zero video frames")

        if not any(
            self._bbox_has_area(frame_info["bbox"])
            for frame_info in frame_bboxes.values()
        ):
            self._preserve_unmodified_input(
                input_video_path,
                output_video_path,
                cancel_event=cancel_event,
            )
            if progress_callback:
                progress_callback(99)
            return

        logger.debug(f"detect missed frames: {detect_missed}")
        stabilization = stabilize_bboxes(
            bboxes,
            confidences,
            scene_boundaries,
            width=width,
            height=height,
            fps=fps,
            profile=mask_coverage,
        )
        segment_boundaries = merge_segment_boundaries(
            total_frames,
            list(stabilization.segment_boundaries),
        )
        frame_bboxes = {
            index: {"bbox": bbox}
            for index, bbox in enumerate(stabilization.boxes)
        }
        logger.info(
            "Temporal masks: {} track(s), {} accepted detection(s), "
            "{} local-only detection(s), {} gap frame(s) recovered, "
            "{} edge frame(s) held",
            stabilization.tracks,
            stabilization.accepted_detections,
            stabilization.local_only_detections,
            stabilization.interpolated_frames,
            stabilization.extended_frames,
        )
        if not any(
            self._bbox_has_area(frame_info["bbox"])
            for frame_info in frame_bboxes.values()
        ):
            logger.info(
                "No validated watermark track remained after temporal safety"
            )
            self._preserve_unmodified_input(
                input_video_path,
                output_video_path,
                cancel_event=cancel_event,
            )
            if progress_callback:
                progress_callback(99)
            return

        if len(segment_boundaries) > 2:
            logger.info(
                "Temporal safety: {} shot/watermark-track segments",
                len(segment_boundaries) - 1,
            )
        effective_mask_padding = (
            self.mask_padding
            + get_extra_mask_padding(
                mask_coverage,
                width,
                height,
            )
        )
        logger.info(
            "Mask padding: {} px backend + {} px coverage = {} px",
            self.mask_padding,
            effective_mask_padding - self.mask_padding,
            effective_mask_padding,
        )
        del bboxes
        del confidences
        del detect_missed

        output_options = self._get_output_options(
            input_video_loader.original_bitrate,
            output_quality,
        )
        output_options.update(
            input_video_loader.get_output_color_options(
                rgb_lossless=output_quality == OutputQuality.LOSSLESS_MASTER,
            )
        )
        input_video_loader = VideoLoader(input_video_path)
        temp_output_path = _reserve_staging_path(
            output_video_path,
            "video",
        )
        try:
            process_out = (
                ffmpeg.input(
                    "pipe:",
                    format="rawvideo",
                    pix_fmt="bgr24",
                    s=f"{width}x{height}",
                    r=input_video_loader.frame_rate,
                )
                .output(str(temp_output_path), **output_options)
                .overwrite_output()
                .global_args("-loglevel", "error")
                .run_async(pipe_stdin=True)
            )
        except Exception:
            with suppress(OSError):
                temp_output_path.unlink()
            raise

        encoding_complete = False
        try:
            cleaned_frames = 0
            with tqdm(total=total_frames, desc="Remove watermarks") as progress_bar:
                if self.cleaner_type == CleanerType.LAMA:
                    for frame_batch in _frame_batches(
                        input_video_loader, self.cleaner.batch_size
                    ):
                        _raise_if_cancelled(cancel_event)
                        masks = [
                            self._mask_from_bbox(
                                frame_bboxes[cleaned_frames + offset]["bbox"],
                                width,
                                height,
                                effective_mask_padding,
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
                        _raise_if_cancelled(cancel_event)
                else:
                    def frame_mask_pairs():
                        for frame_index, frame in enumerate(input_video_loader):
                            _raise_if_cancelled(cancel_event)
                            yield frame, self._mask_from_bbox(
                                frame_bboxes[frame_index]["bbox"],
                                width,
                                height,
                                effective_mask_padding,
                            )

                    for cleaned_frame in self.cleaner.iter_clean(
                        frame_mask_pairs(),
                        segment_boundaries=segment_boundaries,
                    ):
                        _raise_if_cancelled(cancel_event)
                        process_out.stdin.write(cleaned_frame.tobytes())
                        cleaned_frames += 1
                        progress_bar.update(1)
                        if progress_callback:
                            progress = 50 + int(
                                (cleaned_frames / max(total_frames, 1)) * 45
                            )
                            progress_callback(min(progress, 95))
                        _raise_if_cancelled(cancel_event)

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
            raise RuntimeError(
                f"{output_options['vcodec']} failed while encoding the output video"
            )

        # 95% - 99%
        if progress_callback:
            progress_callback(95)

        _raise_if_cancelled(cancel_event)
        self.merge_audio_track(
            input_video_path,
            temp_output_path,
            output_video_path,
            cancel_event=cancel_event,
        )

        if progress_callback:
            progress_callback(99)
        _raise_if_cancelled(cancel_event)

    def _run_unblend(
        self,
        input_video_path: Path,
        output_video_path: Path,
        *,
        progress_callback: Callable[[int], None] | None,
        output_quality: OutputQuality,
        cancel_event: threading.Event | None,
    ) -> None:
        """Reverse a measured mark on the source's own YUV 4:2:0 planes."""
        video = VideoLoader(input_video_path)
        output_video_path.parent.mkdir(parents=True, exist_ok=True)
        logger.info(
            "Runtime profile: {} | output {}",
            self.runtime_summary,
            output_quality.value,
        )

        def report(percent: int) -> None:
            if progress_callback:
                progress_callback(percent)

        clip = self.cleaner.clean(
            input_video_path,
            video,
            cancel_event=cancel_event,
            progress=lambda value: report(10 + int(value * 60)),
        )
        if clip is None:
            self._preserve_unmodified_input(
                input_video_path,
                output_video_path,
                cancel_event=cancel_event,
            )
            report(99)
            return

        output_options = self._get_output_options(
            video.original_bitrate,
            output_quality,
        )
        # Every profile keeps the source's planes; RGB would round them twice.
        output_options["pix_fmt"] = "yuv420p"
        output_options.update(video.get_output_color_options())
        temp_output_path = _reserve_staging_path(output_video_path, "video")
        encoding_complete = False
        encoder_return_code = None
        try:
            process_out = (
                ffmpeg.input(
                    "pipe:",
                    format="rawvideo",
                    pix_fmt="yuv420p",
                    s=f"{video.width}x{video.height}",
                    r=video.frame_rate,
                )
                .output(str(temp_output_path), **output_options)
                .overwrite_output()
                .global_args("-loglevel", "error")
                .run_async(pipe_stdin=True)
            )
            try:
                for index in range(len(clip)):
                    _raise_if_cancelled(cancel_event)
                    process_out.stdin.write(clip.frame_bytes(index))
                    report(70 + int((index + 1) / len(clip) * 25))
                encoding_complete = True
            except OSError as exc:
                raise RuntimeError(
                    f"{output_options['vcodec']} stopped while encoding the "
                    "output video"
                ) from exc
            finally:
                encoder_return_code = _finish_encoder(process_out)
        finally:
            if not encoding_complete or encoder_return_code != 0:
                with suppress(OSError):
                    temp_output_path.unlink()

        if encoder_return_code != 0:
            raise RuntimeError(
                f"{output_options['vcodec']} failed while encoding the output video"
            )
        _raise_if_cancelled(cancel_event)
        self.merge_audio_track(
            input_video_path,
            temp_output_path,
            output_video_path,
            cancel_event=cancel_event,
        )
        report(99)
        _raise_if_cancelled(cancel_event)

    @staticmethod
    def merge_audio_track(
        input_video_path: Path,
        temp_output_path: Path,
        output_video_path: Path,
        *,
        cancel_event: threading.Event | None = None,
    ):
        logger.info("Preserving source audio and metadata...")
        try:
            probe = ffmpeg.probe(str(input_video_path))
            streams = probe.get("streams", [])
            audio_streams = [
                stream for stream in streams if stream.get("codec_type") == "audio"
            ]
        except Exception as exc:
            raise AudioMergeError(temp_output_path, exc) from exc

        has_audio = bool(audio_streams)
        has_ancillary_streams = any(
            stream.get("codec_type") in {"subtitle", "data", "attachment"}
            for stream in streams
        )
        mux_suffix = output_video_path.suffix or ".mp4"
        mux_output_path = _reserve_staging_path(
            output_video_path,
            "mux",
            mux_suffix,
        )

        attempts: list[tuple[bool, str, str | None]] = [(True, "copy", None)]
        if has_ancillary_streams:
            attempts.append((False, "copy", None))
        if has_audio:
            channel_count = max(
                (int(stream.get("channels", 2)) for stream in audio_streams),
                default=2,
            )
            fallback_kbps = min(max(channel_count * 128, 256), 768)
            attempts.append((False, "aac", f"{fallback_kbps}k"))

        last_error: Exception | None = None
        for include_ancillary, audio_codec, audio_bitrate in attempts:
            command = [
                get_ffmpeg_executable(),
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-i",
                str(temp_output_path),
                "-i",
                str(input_video_path),
                "-map",
                "0:v:0",
                "-map",
                "1:a?",
            ]
            if include_ancillary:
                command.extend(
                    [
                        "-map",
                        "1:s?",
                        "-map",
                        "1:d?",
                        "-map",
                        "1:t?",
                    ]
                )
            command.extend(
                [
                    "-map_metadata",
                    "1",
                    "-map_metadata:s:v:0",
                    "1:s:v:0",
                ]
            )
            mapped_metadata_streams = {"a": len(audio_streams)}
            if include_ancillary:
                mapped_metadata_streams.update(
                    {
                        stream_specifier: sum(
                            stream.get("codec_type") == codec_type
                            for stream in streams
                        )
                        for stream_specifier, codec_type in (
                            ("s", "subtitle"),
                            ("d", "data"),
                            ("t", "attachment"),
                        )
                    }
                )
            for stream_specifier, stream_count in mapped_metadata_streams.items():
                for stream_index in range(stream_count):
                    command.extend(
                        [
                            f"-map_metadata:s:{stream_specifier}:{stream_index}",
                            f"1:s:{stream_specifier}:{stream_index}",
                        ]
                    )
            command.extend(
                [
                    "-map_chapters",
                    "1",
                    "-c:v",
                    "copy",
                    "-c:a",
                    audio_codec,
                ]
            )
            if audio_bitrate:
                command.extend(["-b:a", audio_bitrate])
            if include_ancillary:
                command.extend(
                    [
                        "-c:s",
                        "copy",
                        "-c:d",
                        "copy",
                        "-c:t",
                        "copy",
                    ]
                )
            if mux_suffix.casefold() in {".mp4", ".mov"}:
                command.extend(["-movflags", "+faststart"])
            command.append(str(mux_output_path))

            try:
                result = _run_mux_command(
                    command,
                    timeout=_FFMPEG_MUX_TIMEOUT_SECONDS,
                    cancel_event=cancel_event,
                )
            except subprocess.TimeoutExpired:
                last_error = RuntimeError(
                    "FFmpeg stream preservation timed out after "
                    f"{_FFMPEG_MUX_TIMEOUT_SECONDS // 60} minutes"
                )
                continue
            except RuntimeError:
                with suppress(OSError):
                    mux_output_path.unlink()
                raise
            if result.returncode == 0:
                preservation_warnings: list[str] = []
                try:
                    mux_output_path.replace(output_video_path)
                except OSError as exc:
                    with suppress(OSError):
                        mux_output_path.unlink()
                    raise AudioMergeError(temp_output_path, exc) from exc
                with suppress(OSError):
                    temp_output_path.unlink()
                if not has_audio:
                    logger.info("No source audio track; preserved source metadata")
                elif audio_codec == "copy":
                    logger.info("Copied compatible source audio without re-encoding")
                else:
                    logger.warning(
                        "Source audio could not be copied into {}; used AAC {} fallback",
                        mux_suffix,
                        audio_bitrate,
                    )
                    preservation_warnings.append(
                        "source audio was re-encoded as AAC"
                    )
                if has_ancillary_streams and not include_ancillary:
                    logger.warning(
                        "The output container could not preserve ancillary source streams"
                    )
                    preservation_warnings.append(
                        "one or more ancillary source streams were omitted"
                    )
                logger.info("Saved processed video at: {}", output_video_path)
                return (
                    "; ".join(preservation_warnings)
                    if preservation_warnings
                    else None
                )

            error = result.stderr.decode(errors="replace").strip()
            last_error = RuntimeError(error or "FFmpeg mux failed")

        with suppress(OSError):
            mux_output_path.unlink()
        if (
            not has_audio
            and temp_output_path.suffix.casefold()
            == output_video_path.suffix.casefold()
        ):
            logger.warning(
                "Source metadata could not be remuxed; keeping the cleaned video only"
            )
            temp_output_path.replace(output_video_path)
            preservation_warning = (
                "source metadata or ancillary streams could not be remuxed"
            )
        else:
            raise AudioMergeError(
                temp_output_path,
                last_error or RuntimeError("FFmpeg mux failed"),
            )

        logger.info("Saved processed video at: {}", output_video_path)
        return preservation_warning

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
