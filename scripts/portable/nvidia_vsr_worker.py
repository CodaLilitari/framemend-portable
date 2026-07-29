"""Isolated NVIDIA VFX Video Super Resolution batch worker.

The controller starts one worker process per selected batch.  This script
decodes CFR RGB frames with the bundled FFmpeg, runs NVIDIA VSR on CUDA, and
encodes a high-quality but lossy video-only staging MP4.  The controller keeps
the cleaned source untouched, validates the staging file, and remuxes source
audio, metadata, and compatible ancillary streams afterward.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import threading
import time
import traceback
from contextlib import suppress
from fractions import Fraction
from pathlib import Path
from typing import BinaryIO, TextIO

EVENT_PREFIX = "SORAWM_EVENT "
_EMIT_LOCK = threading.Lock()
_PROTOCOL_STREAM: TextIO | None = None
_REDIRECTED_STDOUT_OWNER: TextIO | None = None
_PROGRESS_INTERVAL_SECONDS = 0.5


class _EncoderError(RuntimeError):
    """Raised when FFmpeg's selected video encoder cannot complete an item."""


def _configure_protocol() -> None:
    """Reserve original stdout for events and route native logs to stderr."""
    global _PROTOCOL_STREAM, _REDIRECTED_STDOUT_OWNER
    if _PROTOCOL_STREAM is not None:
        return
    protocol_fd: int | None = None
    try:
        original_stdout = sys.stdout
        protocol_fd = os.dup(original_stdout.fileno())
        os.set_inheritable(protocol_fd, False)
        os.dup2(sys.stderr.fileno(), sys.stdout.fileno())
        _PROTOCOL_STREAM = os.fdopen(
            protocol_fd,
            "w",
            encoding="utf-8",
            errors="backslashreplace",
            buffering=1,
            newline="\n",
        )
        protocol_fd = None
        _REDIRECTED_STDOUT_OWNER = original_stdout
        sys.stdout = sys.stderr
    except (AttributeError, OSError, ValueError) as exc:
        if protocol_fd is not None:
            os.close(protocol_fd)
        raise RuntimeError(
            "Could not create the isolated NVIDIA VSR event channel"
        ) from exc


def _emit(event: str, **values: object) -> None:
    payload = {"event": event, **values}
    with _EMIT_LOCK:
        message = EVENT_PREFIX + json.dumps(payload, ensure_ascii=False) + "\n"
        if _PROTOCOL_STREAM is None:
            sys.stderr.write(message)
            sys.stderr.flush()
            return
        try:
            _PROTOCOL_STREAM.write(message)
            _PROTOCOL_STREAM.flush()
        except OSError:
            # The controller owns worker lifetime.  If its private event pipe
            # disappears, do not leave CUDA or FFmpeg work running.
            os._exit(3)


def _read_jobs(manifest: Path) -> list[dict[str, object]]:
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if data.get("schema") != 1:
        raise RuntimeError("NVIDIA VSR worker manifest has unsupported schema")
    jobs = data.get("jobs")
    if not isinstance(jobs, list) or not jobs:
        raise RuntimeError("NVIDIA VSR worker manifest has no jobs")
    seen_tokens: set[str] = set()
    validated: list[dict[str, object]] = []
    for raw_job in jobs:
        if not isinstance(raw_job, dict):
            raise TypeError(
                "NVIDIA VSR worker manifest contains an invalid job"
            )
        for key in ("token", "input", "output", "quality"):
            if not isinstance(raw_job.get(key), str) or not raw_job[key]:
                raise RuntimeError(
                    f"NVIDIA VSR worker job is missing {key!r}"
                )
        token = str(raw_job["token"])
        if token in seen_tokens:
            raise RuntimeError(
                f"NVIDIA VSR worker manifest repeats token {token!r}"
            )
        seen_tokens.add(token)
        for key in ("width", "height", "output_width", "output_height"):
            try:
                value = int(raw_job[key])
            except (KeyError, TypeError, ValueError) as exc:
                raise RuntimeError(
                    f"NVIDIA VSR worker job has invalid {key!r}"
                ) from exc
            if value <= 0:
                raise RuntimeError(
                    f"NVIDIA VSR worker job has invalid {key!r}"
                )
            raw_job[key] = value
        try:
            fps = float(raw_job["fps"])
        except (KeyError, TypeError, ValueError) as exc:
            raise RuntimeError(
                "NVIDIA VSR worker job has invalid frame rate"
            ) from exc
        if fps <= 0:
            raise RuntimeError(
                "NVIDIA VSR worker job has invalid frame rate"
            )
        raw_job["fps"] = fps
        frames = raw_job.get("frames")
        if frames is not None:
            try:
                frames = int(frames)
            except (TypeError, ValueError) as exc:
                raise RuntimeError(
                    "NVIDIA VSR worker job has invalid frame count"
                ) from exc
            if frames <= 0:
                frames = None
        raw_job["frames"] = frames
        matrix = str(raw_job.get("conversion_matrix") or "")
        if matrix not in {"bt709", "bt601", "smpte240m"}:
            raise RuntimeError(
                "NVIDIA VSR worker job has invalid conversion matrix"
            )
        color_range = str(raw_job.get("conversion_range") or "")
        if color_range not in {"tv", "pc"}:
            raise RuntimeError(
                "NVIDIA VSR worker job has invalid conversion range"
            )
        validated.append(raw_job)
    return validated


def _add_private_runtime(runtime_root: Path) -> list[object]:
    runtime_root = runtime_root.resolve()
    package_root = runtime_root / "nvvfx"
    if not package_root.is_dir():
        raise RuntimeError(
            f"Private NVIDIA VFX runtime is incomplete: {runtime_root}"
        )
    sys.path.insert(0, str(runtime_root))

    dll_directories: list[Path] = [runtime_root, package_root]
    for candidate in package_root.rglob("*"):
        if candidate.is_file() and candidate.suffix.casefold() == ".dll":
            dll_directories.append(candidate.parent)
    unique_directories = list(dict.fromkeys(dll_directories))
    os.environ["PATH"] = os.pathsep.join(
        [*(str(path) for path in unique_directories), os.environ.get("PATH", "")]
    )
    handles: list[object] = []
    if os.name == "nt" and hasattr(os, "add_dll_directory"):
        for directory in unique_directories:
            with suppress(OSError):
                handles.append(os.add_dll_directory(str(directory)))
    return handles


def _load_runtime(runtime_root: Path):
    os.environ.setdefault(
        "PYTORCH_CUDA_ALLOC_CONF",
        "backend:cudaMallocAsync",
    )
    os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")
    dll_handles = _add_private_runtime(runtime_root)

    import numpy
    import torch
    from nvvfx import VideoSuperRes

    if not torch.cuda.is_available():
        raise RuntimeError(
            "NVIDIA VSR requires a CUDA-capable NVIDIA GPU, but CUDA is "
            "unavailable in this private Python runtime"
        )
    quality_levels = {
        "high": VideoSuperRes.QualityLevel.HIGH,
        "high_bitrate_high": (
            VideoSuperRes.QualityLevel.HIGHBITRATE_HIGH
        ),
        "high_bitrate_ultra": (
            VideoSuperRes.QualityLevel.HIGHBITRATE_ULTRA
        ),
    }
    return numpy, torch, VideoSuperRes, quality_levels, dll_handles


def _fps_expression(fps: float) -> str:
    fraction = Fraction(str(fps)).limit_denominator(100_100)
    return f"{fraction.numerator}/{fraction.denominator}"


def _nvenc_is_usable(ffmpeg: Path, width: int, height: int) -> bool:
    """Exercise the actual encoder/profile at the requested geometry."""
    command = [
        str(ffmpeg),
        "-hide_banner",
        "-loglevel",
        "error",
        "-nostdin",
        "-f",
        "lavfi",
        "-i",
        f"color=size={width}x{height}:rate=1:duration=1",
        "-frames:v",
        "1",
        "-an",
        "-c:v",
        "h264_nvenc",
        "-preset",
        "p7",
        "-tune",
        "hq",
        "-rc",
        "vbr",
        "-cq",
        "12",
        "-b:v",
        "0",
        "-profile:v",
        "high",
        "-pix_fmt",
        "yuv420p",
        "-f",
        "null",
        "-",
    ]
    try:
        result = subprocess.run(
            command,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0


def _decoder_command(ffmpeg: Path, job: dict[str, object]) -> list[str]:
    matrix = str(job["conversion_matrix"])
    color_range = str(job["conversion_range"])
    return [
        str(ffmpeg),
        "-hide_banner",
        "-loglevel",
        "error",
        "-nostdin",
        "-i",
        str(job["input"]),
        "-map",
        "0:v:0",
        "-an",
        "-sn",
        "-dn",
        "-fps_mode",
        "passthrough",
        "-vf",
        (
            f"scale=in_range={color_range}:out_range=pc:"
            f"in_color_matrix={matrix}:out_color_matrix={matrix},"
            "format=rgb24"
        ),
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "pipe:1",
    ]


def _color_arguments(job: dict[str, object]) -> list[str]:
    matrix = str(job["conversion_matrix"])
    color_range = str(job["conversion_range"])
    tagged_matrix = "smpte170m" if matrix == "bt601" else matrix
    arguments: list[str] = [
        "-color_range",
        color_range,
        "-colorspace",
        tagged_matrix,
    ]
    valid_values = {
        "bt709",
        "smpte170m",
        "bt470bg",
        "smpte240m",
        "bt2020nc",
        "bt2020c",
    }
    values = (
        ("color_primaries", "-color_primaries"),
        ("color_transfer", "-color_trc"),
    )
    for key, option in values:
        value = str(job.get(key) or "").casefold()
        if value in valid_values:
            arguments.extend([option, value])
    return arguments


def _encoder_command(
    ffmpeg: Path,
    job: dict[str, object],
    *,
    use_nvenc: bool,
) -> list[str]:
    fps = _fps_expression(float(job["fps"]))
    command = [
        str(ffmpeg),
        "-hide_banner",
        "-loglevel",
        "error",
        "-nostdin",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-video_size",
        f"{job['output_width']}x{job['output_height']}",
        "-framerate",
        fps,
        "-i",
        "pipe:0",
        "-map",
        "0:v:0",
        "-an",
        "-fps_mode",
        "cfr",
        "-vf",
        (
            f"scale=in_range=pc:out_range={job['conversion_range']}:"
            f"in_color_matrix={job['conversion_matrix']}:"
            f"out_color_matrix={job['conversion_matrix']},format=yuv420p"
        ),
    ]
    if use_nvenc:
        command.extend(
            [
                "-c:v",
                "h264_nvenc",
                "-preset",
                "p7",
                "-tune",
                "hq",
                "-rc",
                "vbr",
                "-cq",
                "12",
                "-b:v",
                "0",
                "-profile:v",
                "high",
            ]
        )
    else:
        # Visually transparent fallback.  It is intentionally not the default
        # because CPU x264 can be slow for UHD derivatives.
        command.extend(
            [
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "12",
                "-profile:v",
                "high",
            ]
        )
    command.extend(
        [
            "-pix_fmt",
            "yuv420p",
            *_color_arguments(job),
            "-movflags",
            "+faststart",
            str(job["output"]),
        ]
    )
    return command


def _read_exact(stream: BinaryIO, size: int) -> bytes:
    chunks: list[bytes] = []
    remaining = size
    while remaining:
        chunk = stream.read(remaining)
        if not chunk:
            break
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def _is_fatal_runtime_error(exc: Exception) -> bool:
    error_type = type(exc).__name__.casefold()
    message = str(exc).casefold()
    return (
        "outofmemory" in error_type
        or "cuda out of memory" in message
        or "cuda error" in message
        or "cudnn_status" in message
        or "device-side assert" in message
        or "illegal memory access" in message
        or "unspecified launch failure" in message
        or "misaligned address" in message
        or "launch timeout" in message
        or "cublas_status" in message
        or "nvvfx" in error_type
    )


class _ActiveVSR:
    """Keep one active effect, reloading only if geometry/profile changes."""

    def __init__(self, video_super_res, quality_levels):
        self._video_super_res = video_super_res
        self._quality_levels = quality_levels
        self._manager = None
        self._effect = None
        self._profile: tuple[int, int, int, int, str] | None = None

    def get(
        self,
        input_width: int,
        input_height: int,
        output_width: int,
        output_height: int,
        quality: str,
    ):
        # Input geometry is part of the profile as NVIDIA may select internal
        # resources based on the requested scale, not only the output size.
        profile = (
            input_width,
            input_height,
            output_width,
            output_height,
            quality,
        )
        if self._effect is not None and self._profile == profile:
            return self._effect
        self.close()
        try:
            quality_level = self._quality_levels[quality]
        except KeyError as exc:
            raise RuntimeError(
                f"Unsupported NVIDIA VSR quality {quality!r}"
            ) from exc
        manager = self._video_super_res(quality=quality_level, device=0)
        entered = manager.__enter__()
        if entered is None:
            entered = manager
        try:
            entered.output_width = output_width
            entered.output_height = output_height
            entered.load()
        except Exception:
            manager.__exit__(*sys.exc_info())
            raise
        self._manager = manager
        self._effect = entered
        self._profile = profile
        return entered

    def close(self) -> None:
        if self._effect is None:
            return
        manager, self._manager = self._manager, None
        self._effect = None
        self._profile = None
        if manager is not None:
            with suppress(Exception):
                manager.__exit__(None, None, None)


def _cleanup_child(process: subprocess.Popen[bytes] | None) -> None:
    if process is None or process.poll() is not None:
        return
    with suppress(OSError):
        process.terminate()
    with suppress(subprocess.TimeoutExpired):
        process.wait(timeout=5)
    if process.poll() is None:
        with suppress(OSError):
            process.kill()
        with suppress(subprocess.TimeoutExpired):
            process.wait(timeout=5)


def _process_item(
    job: dict[str, object],
    *,
    ffmpeg: Path,
    use_nvenc: bool,
    numpy,
    torch,
    active_vsr: _ActiveVSR,
    item_index: int,
    item_total: int,
) -> int:
    input_width = int(job["width"])
    input_height = int(job["height"])
    output_width = int(job["output_width"])
    output_height = int(job["output_height"])
    expected_frames = job.get("frames")
    token = str(job["token"])
    frame_bytes = input_width * input_height * 3
    decoder: subprocess.Popen[bytes] | None = None
    encoder: subprocess.Popen[bytes] | None = None
    frames = 0
    try:
        decoder = subprocess.Popen(
            _decoder_command(ffmpeg, job),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=None,
            shell=False,
        )
        encoder = subprocess.Popen(
            _encoder_command(ffmpeg, job, use_nvenc=use_nvenc),
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=None,
            shell=False,
        )
        assert decoder.stdout is not None
        assert encoder.stdin is not None
        effect = active_vsr.get(
            input_width,
            input_height,
            output_width,
            output_height,
            str(job["quality"]),
        )
        last_progress = 0.0
        while True:
            raw = _read_exact(decoder.stdout, frame_bytes)
            if not raw:
                break
            if len(raw) != frame_bytes:
                raise RuntimeError(
                    "FFmpeg decoder returned an incomplete RGB frame"
                )
            # frombuffer is read-only, so copy before creating the tensor.
            frame = numpy.frombuffer(raw, dtype=numpy.uint8).reshape(
                input_height,
                input_width,
                3,
            ).copy()
            input_tensor = (
                torch.from_numpy(frame)
                .permute(2, 0, 1)
                .contiguous()
                .to(device="cuda", dtype=torch.float32)
                .div_(255.0)
            )
            result = effect.run(input_tensor)
            # NVIDIA owns the DLPack result storage and may reuse it on the next
            # run.  Clone immediately before doing any other effect operation.
            output_tensor = torch.from_dlpack(result.image).clone()
            del result, input_tensor
            if tuple(output_tensor.shape) == (
                1,
                3,
                output_height,
                output_width,
            ):
                output_tensor = output_tensor.squeeze(0)
            if tuple(output_tensor.shape) == (
                3,
                output_height,
                output_width,
            ):
                output_tensor = output_tensor.permute(1, 2, 0)
            elif tuple(output_tensor.shape) != (
                output_height,
                output_width,
                3,
            ):
                raise RuntimeError(
                    "NVIDIA VSR returned an unexpected tensor shape "
                    f"{tuple(output_tensor.shape)!r}"
                )
            output_frame = (
                output_tensor.clamp_(0.0, 1.0)
                .mul_(255.0)
                .round_()
                .to(dtype=torch.uint8)
                .contiguous()
                .cpu()
                .numpy()
            )
            del output_tensor
            try:
                encoder.stdin.write(output_frame.tobytes())
            except BrokenPipeError as exc:
                raise _EncoderError(
                    "FFmpeg encoder stopped before the NVIDIA VSR item ended"
                ) from exc
            frames += 1
            now = time.monotonic()
            if now - last_progress >= _PROGRESS_INTERVAL_SECONDS:
                _emit(
                    "progress",
                    token=token,
                    index=item_index,
                    total=item_total,
                    frame=frames,
                    frames=expected_frames,
                )
                last_progress = now

        decoder.stdout.close()
        decoder_return = decoder.wait(timeout=60)
        encoder.stdin.close()
        try:
            encoder_return = encoder.wait(timeout=300)
        except subprocess.TimeoutExpired as exc:
            encoder_name = "h264_nvenc" if use_nvenc else "libx264"
            raise _EncoderError(
                f"FFmpeg {encoder_name} encoder timed out"
            ) from exc
        if decoder_return != 0:
            raise RuntimeError(
                f"FFmpeg decoder exited with code {decoder_return}"
            )
        if encoder_return != 0:
            encoder_name = "h264_nvenc" if use_nvenc else "libx264"
            raise _EncoderError(
                f"FFmpeg {encoder_name} encoder exited with code "
                f"{encoder_return}"
            )
        output_path = Path(str(job["output"]))
        if frames <= 0 or not output_path.is_file():
            raise RuntimeError(
                "NVIDIA VSR returned without creating a completed video"
            )
        if output_path.stat().st_size <= 0:
            raise RuntimeError("NVIDIA VSR created an empty staging video")
        return frames
    finally:
        if decoder is not None and decoder.stdout is not None:
            with suppress(OSError):
                decoder.stdout.close()
        if encoder is not None and encoder.stdin is not None:
            with suppress(OSError):
                encoder.stdin.close()
        _cleanup_child(decoder)
        _cleanup_child(encoder)


def _process_item_with_encoder_fallback(
    job: dict[str, object],
    *,
    ffmpeg: Path,
    use_nvenc: bool,
    numpy,
    torch,
    active_vsr: _ActiveVSR,
    item_index: int,
    item_total: int,
) -> tuple[int, bool]:
    """Run an item and retry once with x264 if NVENC itself fails."""
    try:
        frames = _process_item(
            job,
            ffmpeg=ffmpeg,
            use_nvenc=use_nvenc,
            numpy=numpy,
            torch=torch,
            active_vsr=active_vsr,
            item_index=item_index,
            item_total=item_total,
        )
        return frames, use_nvenc
    except _EncoderError as exc:
        if not use_nvenc:
            raise
        with suppress(OSError):
            Path(str(job["output"])).unlink()
        print(
            "NVIDIA VSR NVENC encode failed; retrying this item once with "
            f"libx264: {exc}",
            file=sys.stderr,
            flush=True,
        )
        frames = _process_item(
            job,
            ffmpeg=ffmpeg,
            use_nvenc=False,
            numpy=numpy,
            torch=torch,
            active_vsr=active_vsr,
            item_index=item_index,
            item_total=item_total,
        )
        return frames, False


def _parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--runtime-root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--ffmpeg", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    options = _parse_arguments()
    _configure_protocol()
    jobs = _read_jobs(options.manifest.resolve())
    ffmpeg = options.ffmpeg.resolve()
    if not ffmpeg.is_file():
        raise RuntimeError(f"Bundled FFmpeg is missing: {ffmpeg}")
    numpy, torch, video_super_res, quality_levels, dll_handles = (
        _load_runtime(options.runtime_root.resolve())
    )
    # Retain the add_dll_directory handles for the entire native runtime life.
    _ = dll_handles
    nvenc_profiles = {
        (int(job["output_width"]), int(job["output_height"])): _nvenc_is_usable(
            ffmpeg,
            int(job["output_width"]),
            int(job["output_height"]),
        )
        for job in jobs
    }
    if all(nvenc_profiles.values()):
        encoder_summary = "h264_nvenc"
    elif any(nvenc_profiles.values()):
        encoder_summary = "mixed h264_nvenc/libx264"
    else:
        encoder_summary = "libx264"
    active_vsr = _ActiveVSR(video_super_res, quality_levels)

    _emit(
        "ready",
        total=len(jobs),
        encoder=encoder_summary,
        derivative="lossy",
    )
    try:
        for index, job in enumerate(jobs, start=1):
            token = str(job["token"])
            _emit(
                "item_start",
                token=token,
                index=index,
                total=len(jobs),
                input_width=job["width"],
                input_height=job["height"],
                output_width=job["output_width"],
                output_height=job["output_height"],
                quality=job["quality"],
            )
            heartbeat_stop = threading.Event()
            item_started = time.monotonic()

            def emit_heartbeat(
                stop: threading.Event = heartbeat_stop,
                current_token: str = token,
                current_index: int = index,
                started: float = item_started,
            ) -> None:
                while not stop.wait(15):
                    _emit(
                        "heartbeat",
                        token=current_token,
                        index=current_index,
                        total=len(jobs),
                        elapsed_seconds=int(
                            time.monotonic() - started
                        ),
                    )

            heartbeat = threading.Thread(
                target=emit_heartbeat,
                name=f"nvidia-vsr-heartbeat-{index}",
                daemon=True,
            )
            heartbeat.start()
            use_nvenc = nvenc_profiles[
                (int(job["output_width"]), int(job["output_height"]))
            ]
            try:
                frames, used_nvenc = _process_item_with_encoder_fallback(
                    job,
                    ffmpeg=ffmpeg,
                    use_nvenc=use_nvenc,
                    numpy=numpy,
                    torch=torch,
                    active_vsr=active_vsr,
                    item_index=index,
                    item_total=len(jobs),
                )
                _emit(
                    "item_complete",
                    token=token,
                    index=index,
                    total=len(jobs),
                    frames=frames,
                    encoder=(
                        "h264_nvenc" if used_nvenc else "libx264"
                    ),
                    derivative="lossy",
                )
            except Exception as exc:  # noqa: BLE001 - isolate per-item failure
                detail = str(exc) or type(exc).__name__
                with suppress(OSError):
                    Path(str(job["output"])).unlink()
                _emit(
                    "item_failed",
                    token=token,
                    index=index,
                    total=len(jobs),
                    error=detail,
                    traceback=traceback.format_exc(limit=8),
                )
                active_vsr.close()
                if _is_fatal_runtime_error(exc):
                    _emit(
                        "fatal",
                        token=token,
                        error=(
                            "NVIDIA VSR CUDA/native state is no longer safe "
                            f"to reuse: {detail}"
                        ),
                    )
                    return 2
            finally:
                heartbeat_stop.set()
                heartbeat.join(timeout=1)
    finally:
        active_vsr.close()
        with suppress(Exception):
            torch.cuda.empty_cache()
    _emit("finished", total=len(jobs))
    return 0


if __name__ == "__main__":
    try:
        exit_code = main()
    except KeyboardInterrupt:
        _emit("cancelled")
        raise
    except Exception as exc:
        _emit(
            "fatal",
            error=str(exc) or type(exc).__name__,
            traceback=traceback.format_exc(limit=12),
        )
        raise
    raise SystemExit(exit_code)
