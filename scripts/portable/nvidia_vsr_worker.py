"""Isolated NVIDIA VFX Video Super Resolution batch worker.

The controller starts one worker process per selected batch.  This script
decodes CFR RGB frames with the bundled FFmpeg, runs NVIDIA VSR on CUDA, and
encodes a high-quality but lossy video-only staging MP4.  The controller keeps
the cleaned source untouched, validates the staging file, and remuxes source
audio, metadata, and compatible ancillary streams afterward.
"""

from __future__ import annotations

import argparse
import gc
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

EVENT_PREFIX = "FRAMEMEND_EVENT "
_EMIT_LOCK = threading.Lock()
_PROTOCOL_STREAM: TextIO | None = None
_REDIRECTED_STDOUT_OWNER: TextIO | None = None
_PROGRESS_INTERVAL_SECONDS = 0.5
_MIN_COMBINED_HEADROOM_BYTES = 1024**3
_MIN_THREE_EFFECT_HEADROOM_BYTES = 2 * 1024**3
_H264_MAX_DIMENSION = 4096
_HEVC_MAX_DIMENSION = 8192
_UPSCALE_QUALITIES = frozenset(
    {"high", "ultra", "high_bitrate_high", "high_bitrate_ultra"}
)
_CLEANUP_STRENGTHS = frozenset({"low", "medium", "high", "ultra"})
_CODECS = frozenset({"auto", "h264", "hevc"})


class _EncoderError(RuntimeError):
    """Raised when FFmpeg's selected video encoder cannot complete an item."""


class _VramHeadroomError(RuntimeError):
    """Raised when loaded effects leave too little driver-reported VRAM."""


class _NativeEffectCloseError(RuntimeError):
    """Raised when an NVIDIA native effect cannot be released safely."""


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
    schema = data.get("schema")
    if schema != 3:
        raise RuntimeError("NVIDIA VFX worker manifest has unsupported schema")
    jobs = data.get("jobs")
    if not isinstance(jobs, list) or not jobs:
        raise RuntimeError("NVIDIA VSR worker manifest has no jobs")
    seen_tokens: set[str] = set()
    validated: list[dict[str, object]] = []
    for untrusted_job in jobs:
        raw_job = dict(untrusted_job) if isinstance(untrusted_job, dict) else None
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
        quality = str(raw_job["quality"]).strip().casefold()
        if quality not in _UPSCALE_QUALITIES:
            raise RuntimeError(
                f"NVIDIA VSR worker job has invalid quality {quality!r}"
            )
        raw_job["quality"] = quality
        cleanup_strengths: dict[str, str | None] = {}
        for effect in ("denoise", "deblur"):
            key = f"{effect}_strength"
            value = raw_job.get(key)
            if value is None:
                cleanup_strengths[key] = None
                continue
            if not isinstance(value, str):
                raise TypeError(
                    f"NVIDIA VFX worker job has invalid {effect} strength"
                )
            normalized = value.strip().casefold()
            if normalized not in _CLEANUP_STRENGTHS:
                raise RuntimeError(
                    f"NVIDIA VFX worker job has invalid {effect} strength"
                )
            cleanup_strengths[key] = normalized
        upscale_enabled = raw_job.get("upscale_enabled")
        codec = str(raw_job.get("codec") or "").strip().casefold()
        if not isinstance(upscale_enabled, bool):
            raise TypeError(
                "NVIDIA VFX worker job has invalid upscale_enabled"
            )
        if codec not in _CODECS:
            raise RuntimeError("NVIDIA VFX worker job has invalid codec")
        if (
            cleanup_strengths["denoise_strength"] is None
            and cleanup_strengths["deblur_strength"] is None
            and not upscale_enabled
        ):
            raise RuntimeError(
                "NVIDIA VFX worker job has no enabled operation"
            )
        input_geometry = (int(raw_job["width"]), int(raw_job["height"]))
        output_geometry = (
            int(raw_job["output_width"]),
            int(raw_job["output_height"]),
        )
        if not upscale_enabled and output_geometry != input_geometry:
            raise RuntimeError(
                "Cleanup-only NVIDIA VFX job must preserve source resolution"
            )
        if upscale_enabled and (
            output_geometry[0] < input_geometry[0]
            or output_geometry[1] < input_geometry[1]
            or output_geometry == input_geometry
        ):
            raise RuntimeError(
                "NVIDIA upscale job must enlarge at least one dimension"
            )
        raw_job.update(cleanup_strengths)
        raw_job["upscale_enabled"] = upscale_enabled
        raw_job["codec"] = _resolve_codec(
            codec,
            output_geometry[0],
            output_geometry[1],
        )
        validated.append(raw_job)
    return validated


def _resolve_codec(codec: str, width: int, height: int) -> str:
    """Apply the conservative codec envelopes used by the controller."""
    normalized = str(codec).strip().casefold()
    if normalized not in _CODECS:
        raise RuntimeError(f"Unsupported NVIDIA output codec {codec!r}")
    largest_dimension = max(int(width), int(height))
    if largest_dimension > _HEVC_MAX_DIMENSION:
        raise RuntimeError(
            "NVIDIA output dimensions exceed the 8192-pixel HEVC envelope"
        )
    if normalized == "auto":
        normalized = (
            "hevc"
            if largest_dimension > _H264_MAX_DIMENSION
            else "h264"
        )
    if normalized == "h264" and largest_dimension > _H264_MAX_DIMENSION:
        raise RuntimeError(
            "H.264 output is limited to 4096 pixels per side; "
            "choose Auto or HEVC"
        )
    return normalized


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
        "ultra": VideoSuperRes.QualityLevel.ULTRA,
        "denoise_low": VideoSuperRes.QualityLevel.DENOISE_LOW,
        "denoise_medium": VideoSuperRes.QualityLevel.DENOISE_MEDIUM,
        "denoise_high": VideoSuperRes.QualityLevel.DENOISE_HIGH,
        "denoise_ultra": VideoSuperRes.QualityLevel.DENOISE_ULTRA,
        "deblur_low": VideoSuperRes.QualityLevel.DEBLUR_LOW,
        "deblur_medium": VideoSuperRes.QualityLevel.DEBLUR_MEDIUM,
        "deblur_high": VideoSuperRes.QualityLevel.DEBLUR_HIGH,
        "deblur_ultra": VideoSuperRes.QualityLevel.DEBLUR_ULTRA,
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


def _encoder_name(codec: str, use_nvenc: bool) -> str:
    names = {
        ("h264", True): "h264_nvenc",
        ("h264", False): "libx264",
        ("hevc", True): "hevc_nvenc",
        ("hevc", False): "libx265",
    }
    try:
        return names[(codec, use_nvenc)]
    except KeyError as exc:
        raise RuntimeError(f"Unsupported encoder codec {codec!r}") from exc


def _nvenc_is_usable(
    ffmpeg: Path,
    width: int,
    height: int,
    codec: str = "h264",
) -> bool:
    """Exercise the actual encoder/profile at the requested geometry."""
    codec = _resolve_codec(codec, width, height)
    encoder = _encoder_name(codec, True)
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
        encoder,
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
        "high" if codec == "h264" else "main",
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


def _probe_nvenc_profiles(
    ffmpeg: Path,
    jobs: list[dict[str, object]],
) -> dict[tuple[str, int, int], bool]:
    """Probe each distinct codec/geometry profile exactly once per worker."""
    profiles = sorted(
        {
            (
                str(job["codec"]),
                int(job["output_width"]),
                int(job["output_height"]),
            )
            for job in jobs
        }
    )
    return {
        profile: _nvenc_is_usable(
            ffmpeg,
            profile[1],
            profile[2],
            profile[0],
        )
        for profile in profiles
    }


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
    chroma_location = str(job.get("chroma_location") or "").casefold()
    if chroma_location in {
        "left",
        "center",
        "topleft",
        "top",
        "bottomleft",
        "bottom",
    }:
        arguments.extend(["-chroma_sample_location", chroma_location])
    return arguments


def _encoder_command(
    ffmpeg: Path,
    job: dict[str, object],
    *,
    use_nvenc: bool,
) -> list[str]:
    fps = _fps_expression(float(job["fps"]))
    codec = _resolve_codec(
        str(job.get("codec") or "h264"),
        int(job["output_width"]),
        int(job["output_height"]),
    )
    encoder = _encoder_name(codec, use_nvenc)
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
                encoder,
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
                "high" if codec == "h264" else "main",
            ]
        )
    else:
        # Visually transparent software fallback. It is intentionally not the
        # default because CPU encoding can be slow for UHD derivatives.
        command.extend(
            [
                "-c:v",
                encoder,
                "-preset",
                "medium",
                "-crf",
                "12",
                "-profile:v",
                "high" if codec == "h264" else "main",
            ]
        )
    if codec == "hevc":
        command.extend(["-tag:v", "hvc1"])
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
    if (
        isinstance(exc, (_VramHeadroomError, _NativeEffectCloseError))
        or "outofmemory" in error_type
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
        or "nvvfx" in message
        or "nvcv" in error_type
        or "nvcv" in message
        or "driver shutting down" in message
    ):
        return True
    if isinstance(exc, BaseExceptionGroup):
        return any(
            _is_fatal_runtime_error(nested)
            for nested in exc.exceptions
            if isinstance(nested, Exception)
        )
    linked = exc.__cause__ or exc.__context__
    return (
        isinstance(linked, Exception)
        and linked is not exc
        and _is_fatal_runtime_error(linked)
    )


class _ActiveVSR:
    """Keep one active effect, reloading only if geometry/profile changes."""

    def __init__(self, video_super_res, quality_levels):
        self._video_super_res = video_super_res
        self._quality_levels = quality_levels
        self._manager = None
        self._effect = None
        self._profile: tuple[int, int, int, int, str] | None = None

    def matches(
        self,
        input_width: int,
        input_height: int,
        output_width: int,
        output_height: int,
        quality: str,
    ) -> bool:
        return self._effect is not None and self._profile == (
            input_width,
            input_height,
            output_width,
            output_height,
            quality,
        )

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
        except Exception as load_error:
            try:
                manager.__exit__(
                    type(load_error),
                    load_error,
                    load_error.__traceback__,
                )
            except Exception as close_error:  # noqa: BLE001 - native boundary
                raise _NativeEffectCloseError(
                    "NVIDIA effect teardown failed after effect loading "
                    "did not complete"
                ) from ExceptionGroup(
                    "NVIDIA effect loading and teardown both failed",
                    [load_error, close_error],
                )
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
            try:
                manager.__exit__(None, None, None)
            except Exception as exc:
                raise _NativeEffectCloseError(
                    "NVIDIA effect teardown failed during a profile "
                    "transition"
                ) from exc


def _driver_memory_stats(torch) -> dict[str, int]:
    """Return driver and allocator counters without making them mandatory."""
    stats: dict[str, int] = {}
    with suppress(Exception):
        free_bytes, total_bytes = torch.cuda.mem_get_info()
        stats["driver_free_bytes"] = int(free_bytes)
        stats["driver_total_bytes"] = int(total_bytes)
        stats["driver_used_bytes"] = int(total_bytes) - int(free_bytes)
    with suppress(Exception):
        stats["torch_allocated_bytes"] = int(torch.cuda.memory_allocated())
    with suppress(Exception):
        stats["torch_reserved_bytes"] = int(torch.cuda.memory_reserved())
    with suppress(Exception):
        stats["torch_peak_allocated_bytes"] = int(
            torch.cuda.max_memory_allocated()
        )
    with suppress(Exception):
        stats["torch_peak_reserved_bytes"] = int(
            torch.cuda.max_memory_reserved()
        )
    return stats


def _cleanup_quality(
    job: dict[str, object],
    effect: str,
) -> str | None:
    strength = job[f"{effect}_strength"]
    if strength is None:
        return None
    return f"{effect}_{strength}"


class _ActiveNvidiaPipeline:
    """Keep at most denoise, deblur, and upscale effects loaded."""

    def __init__(self, video_super_res, quality_levels):
        self._denoise = _ActiveVSR(video_super_res, quality_levels)
        self._deblur = _ActiveVSR(video_super_res, quality_levels)
        self._upscale = _ActiveVSR(video_super_res, quality_levels)

    def prepare(
        self,
        job: dict[str, object],
        torch,
    ) -> tuple[
        object | None,
        object | None,
        object | None,
        dict[str, int],
    ]:
        """Load every selected effect before FFmpeg starts streaming frames."""
        input_width = int(job["width"])
        input_height = int(job["height"])
        output_width = int(job["output_width"])
        output_height = int(job["output_height"])
        denoise_quality = _cleanup_quality(job, "denoise")
        deblur_quality = _cleanup_quality(job, "deblur")
        upscale_enabled = bool(job["upscale_enabled"])
        upscale_quality = str(job["quality"])

        denoise_effect = None
        deblur_effect = None
        upscale_effect = None
        try:
            # Drop mismatched effects in reverse execution order before
            # allocating their replacements. This prevents a transient fourth
            # native effect. Close failures are fatal: silently reusing a
            # partially released native CUDA graph is unsafe.
            if not upscale_enabled or not self._upscale.matches(
                input_width,
                input_height,
                output_width,
                output_height,
                upscale_quality,
            ):
                self._upscale.close()
            if deblur_quality is None or not self._deblur.matches(
                input_width,
                input_height,
                input_width,
                input_height,
                deblur_quality or "",
            ):
                self._deblur.close()
            if denoise_quality is None or not self._denoise.matches(
                input_width,
                input_height,
                input_width,
                input_height,
                denoise_quality or "",
            ):
                self._denoise.close()
            if denoise_quality is not None:
                denoise_effect = self._denoise.get(
                    input_width,
                    input_height,
                    input_width,
                    input_height,
                    denoise_quality,
                )
            if deblur_quality is not None:
                deblur_effect = self._deblur.get(
                    input_width,
                    input_height,
                    input_width,
                    input_height,
                    deblur_quality,
                )
            if upscale_enabled:
                upscale_effect = self._upscale.get(
                    input_width,
                    input_height,
                    output_width,
                    output_height,
                    upscale_quality,
                )
            # Effect loading may enqueue CUDA work. Synchronize before reading
            # headroom so asynchronous launch failures are reported here,
            # while the worker still knows which transition caused them.
            torch.cuda.synchronize()
            stats = _driver_memory_stats(torch)
            free_bytes = stats.get("driver_free_bytes")
            effect_count = sum(
                effect is not None
                for effect in (
                    denoise_effect,
                    deblur_effect,
                    upscale_effect,
                )
            )
            if effect_count >= 2:
                if free_bytes is None:
                    raise _VramHeadroomError(
                        "Could not read driver VRAM headroom after loading "
                        "the combined NVIDIA VFX effects"
                    )
                required_headroom = (
                    _MIN_THREE_EFFECT_HEADROOM_BYTES
                    if effect_count == 3
                    else _MIN_COMBINED_HEADROOM_BYTES
                )
                if free_bytes < required_headroom:
                    raise _VramHeadroomError(
                        "Combined NVIDIA VFX processing left only "
                        f"{free_bytes / (1024**3):.2f} GiB of "
                        "driver-reported VRAM free; at least "
                        f"{required_headroom / (1024**3):.2f} GiB "
                        "headroom is required"
                    )
            return denoise_effect, deblur_effect, upscale_effect, stats
        except Exception as prepare_error:
            cleanup_errors: list[Exception] = []
            try:
                self.close()
            except Exception as close_error:  # noqa: BLE001 - native boundary
                cleanup_errors.append(close_error)
            gc.collect()
            try:
                torch.cuda.empty_cache()
            except Exception as cache_error:  # noqa: BLE001 - CUDA boundary
                cleanup_errors.append(cache_error)
            if cleanup_errors:
                cleanup_error: Exception
                if len(cleanup_errors) == 1:
                    cleanup_error = cleanup_errors[0]
                else:
                    cleanup_error = ExceptionGroup(
                        "NVIDIA prepare cleanup failed",
                        cleanup_errors,
                    )
                prepare_error.add_note(
                    "Additional NVIDIA cleanup failure: "
                    f"{cleanup_error}"
                )
                raise prepare_error from cleanup_error
            raise

    def close(self, *, best_effort: bool = False) -> None:
        """Release native effects in the reverse of execution order."""
        close_errors: list[Exception] = []
        for active_effect in (
            self._upscale,
            self._deblur,
            self._denoise,
        ):
            try:
                active_effect.close()
            except Exception as exc:  # noqa: BLE001 - native boundary
                close_errors.append(exc)
        if close_errors and not best_effort:
            if len(close_errors) == 1:
                raise close_errors[0]
            raise _NativeEffectCloseError(
                "Multiple NVIDIA effects failed to close"
            ) from ExceptionGroup(
                "NVIDIA effect teardown failures",
                close_errors,
            )


def _run_effect(
    effect,
    input_tensor,
    *,
    torch,
    stream_ptr: int,
):
    """Run one blocking effect and immediately take ownership of its output."""
    result = effect.run(
        input_tensor,
        non_blocking=False,
        stream_ptr=stream_ptr,
    )
    # NVIDIA's capsule aliases native storage that may be reused by the next
    # call or teardown. Clone before any other effect operation.
    output_tensor = torch.from_dlpack(result.image).clone()
    del result
    return output_tensor


def _apply_effects(
    input_tensor,
    *,
    denoise_effect,
    deblur_effect,
    upscale_effect,
    torch,
    stream_ptr: int,
    timings: dict[str, float],
):
    """Execute denoise, deblur, then upscale on one shared CUDA stream."""
    output_tensor = input_tensor
    if denoise_effect is not None:
        started = time.perf_counter()
        denoised = _run_effect(
            denoise_effect,
            output_tensor,
            torch=torch,
            stream_ptr=stream_ptr,
        )
        timings["denoise_seconds"] += time.perf_counter() - started
        if output_tensor is not input_tensor:
            del output_tensor
        output_tensor = denoised
    if deblur_effect is not None:
        started = time.perf_counter()
        deblurred = _run_effect(
            deblur_effect,
            output_tensor,
            torch=torch,
            stream_ptr=stream_ptr,
        )
        timings["deblur_seconds"] += time.perf_counter() - started
        if output_tensor is not input_tensor:
            del output_tensor
        output_tensor = deblurred
    if upscale_effect is not None:
        started = time.perf_counter()
        upscaled = _run_effect(
            upscale_effect,
            output_tensor,
            torch=torch,
            stream_ptr=stream_ptr,
        )
        timings["upscale_seconds"] += time.perf_counter() - started
        if output_tensor is not input_tensor:
            del output_tensor
        output_tensor = upscaled
    return output_tensor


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
    active_vsr: _ActiveNvidiaPipeline,
    item_index: int,
    item_total: int,
    metrics: dict[str, object] | None = None,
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
    item_started = time.perf_counter()
    timings = {
        "effect_preflight_seconds": 0.0,
        "decode_wait_seconds": 0.0,
        "upload_preparation_seconds": 0.0,
        "denoise_seconds": 0.0,
        "deblur_seconds": 0.0,
        "upscale_seconds": 0.0,
        "download_seconds": 0.0,
        "encoder_backpressure_flush_seconds": 0.0,
        "total_seconds": 0.0,
    }
    if metrics is not None:
        metrics.clear()
    with suppress(Exception):
        torch.cuda.reset_peak_memory_stats()
    gpu_before = _driver_memory_stats(torch)
    try:
        preflight_started = time.perf_counter()
        (
            denoise_effect,
            deblur_effect,
            upscale_effect,
            gpu_after_load,
        ) = active_vsr.prepare(job, torch)
        timings["effect_preflight_seconds"] = (
            time.perf_counter() - preflight_started
        )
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
        last_progress = 0.0
        while True:
            decode_started = time.perf_counter()
            raw = _read_exact(decoder.stdout, frame_bytes)
            timings["decode_wait_seconds"] += (
                time.perf_counter() - decode_started
            )
            if not raw:
                break
            if len(raw) != frame_bytes:
                raise RuntimeError(
                    "FFmpeg decoder returned an incomplete RGB frame"
                )
            preparation_started = time.perf_counter()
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
            stream_ptr = int(torch.cuda.current_stream().cuda_stream)
            timings["upload_preparation_seconds"] += (
                time.perf_counter() - preparation_started
            )
            output_tensor = _apply_effects(
                input_tensor,
                denoise_effect=denoise_effect,
                deblur_effect=deblur_effect,
                upscale_effect=upscale_effect,
                torch=torch,
                stream_ptr=stream_ptr,
                timings=timings,
            )
            del input_tensor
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
            download_started = time.perf_counter()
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
            timings["download_seconds"] += (
                time.perf_counter() - download_started
            )
            try:
                encode_started = time.perf_counter()
                encoder.stdin.write(output_frame.tobytes())
                timings["encoder_backpressure_flush_seconds"] += (
                    time.perf_counter() - encode_started
                )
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
            del frame, output_frame, raw

        decoder.stdout.close()
        decode_flush_started = time.perf_counter()
        decoder_return = decoder.wait(timeout=60)
        timings["decode_wait_seconds"] += (
            time.perf_counter() - decode_flush_started
        )
        encode_flush_started = time.perf_counter()
        try:
            encoder.stdin.close()
        except BrokenPipeError as exc:
            raise _EncoderError(
                "FFmpeg encoder closed while flushing the NVIDIA item"
            ) from exc
        try:
            encoder_return = encoder.wait(timeout=300)
        except subprocess.TimeoutExpired as exc:
            encoder_name = _encoder_name(str(job["codec"]), use_nvenc)
            raise _EncoderError(
                f"FFmpeg {encoder_name} encoder timed out"
            ) from exc
        timings["encoder_backpressure_flush_seconds"] += (
            time.perf_counter() - encode_flush_started
        )
        if decoder_return != 0:
            raise RuntimeError(
                f"FFmpeg decoder exited with code {decoder_return}"
            )
        if encoder_return != 0:
            encoder_name = _encoder_name(str(job["codec"]), use_nvenc)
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
        timings["total_seconds"] = time.perf_counter() - item_started
        if metrics is not None:
            metrics["timings"] = {
                key: round(value, 6)
                for key, value in timings.items()
            }
            metrics["gpu"] = {
                "before": gpu_before,
                "after_effect_load": gpu_after_load,
                "after_item": _driver_memory_stats(torch),
            }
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
    active_vsr: _ActiveNvidiaPipeline,
    item_index: int,
    item_total: int,
    metrics: dict[str, object] | None = None,
) -> tuple[int, bool]:
    """Run an item and retry once with the matching software encoder."""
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
            metrics=metrics,
        )
        return frames, use_nvenc
    except _EncoderError as exc:
        if not use_nvenc:
            raise
        with suppress(OSError):
            Path(str(job["output"])).unlink()
        fallback_encoder = _encoder_name(
            str(job.get("codec") or "h264"),
            False,
        )
        print(
            "NVIDIA VFX NVENC encode failed; retrying this item once with "
            f"{fallback_encoder}: {exc}",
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
            metrics=metrics,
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
    nvenc_profiles = _probe_nvenc_profiles(ffmpeg, jobs)
    selected_encoders = {
        _encoder_name(str(job["codec"]), nvenc_profiles[
            (
                str(job["codec"]),
                int(job["output_width"]),
                int(job["output_height"]),
            )
        ])
        for job in jobs
    }
    encoder_summary = "/".join(sorted(selected_encoders))
    active_vsr = _ActiveNvidiaPipeline(video_super_res, quality_levels)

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
                denoise_strength=job["denoise_strength"],
                deblur_strength=job["deblur_strength"],
                upscale_enabled=job["upscale_enabled"],
                codec=job["codec"],
            )
            profile = (
                str(job["codec"]),
                int(job["output_width"]),
                int(job["output_height"]),
            )
            use_nvenc = nvenc_profiles[profile]
            if not use_nvenc:
                print(
                    "NVIDIA VFX NVENC preflight failed for "
                    f"{job['output_width']}x{job['output_height']} "
                    f"{job['codec']}; using "
                    f"{_encoder_name(str(job['codec']), False)}.",
                    file=sys.stderr,
                    flush=True,
                )
            metrics: dict[str, object] = {}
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
                    metrics=metrics,
                )
                actual_encoder = _encoder_name(
                    str(job["codec"]),
                    used_nvenc,
                )
                _emit(
                    "item_complete",
                    token=token,
                    index=index,
                    total=len(jobs),
                    frames=frames,
                    encoder=actual_encoder,
                    codec=job["codec"],
                    timings=metrics.get("timings", {}),
                    gpu=metrics.get("gpu", {}),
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
                try:
                    active_vsr.close()
                except Exception as close_error:
                    exc.add_note(
                        "NVIDIA effect teardown also failed: "
                        f"{close_error}"
                    )
                    raise exc from close_error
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
        # Process exit is the only place teardown is best-effort. Transition
        # closes above remain strict so errors cannot be hidden and followed by
        # unsafe effect reuse.
        active_vsr.close(best_effort=True)
        gc.collect()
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
