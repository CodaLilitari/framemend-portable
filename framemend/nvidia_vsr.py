# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
"""Optional NVIDIA VFX Video Super Resolution post-processing.

The proprietary NVIDIA runtime is deliberately kept out of the portable
application itself.  A user who selects this post-process must explicitly
accept NVIDIA's current terms before the exact, pinned Windows wheel is
downloaded into ``user_data/runtime``.  Inference runs in a child process so
all native and CUDA allocations are released when a batch ends or is stopped.
"""

from __future__ import annotations

import ctypes
import hashlib
import importlib.metadata
import json
import os
import platform
import queue
import shutil
import stat
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import deque
from collections.abc import Callable, Iterator, Sequence
from contextlib import suppress
from dataclasses import dataclass
from datetime import UTC, datetime
from fractions import Fraction
from pathlib import Path
from uuid import uuid4

from loguru import logger

from framemend.configs import FFMPEG_DIR_PATH, ROOT
from framemend.core import AudioMergeError, FrameMend, _reserve_staging_path
from framemend.utils.ffmpeg_utils import (
    get_ffmpeg_executable,
    get_ffprobe_executable,
)

NVIDIA_VFX_VERSION = "0.1.0.1"
NVIDIA_VFX_WHEEL_FILENAME = (
    "nvidia_vfx-0.1.0.1-cp312-abi3-win_amd64.whl"
)
NVIDIA_VFX_WHEEL_URL = (
    "https://pypi.nvidia.com/nvidia-vfx/"
    "nvidia_vfx-0.1.0.1-cp312-abi3-win_amd64.whl"
)
NVIDIA_VFX_WHEEL_SHA256 = (
    "b6cfaff5f435ad18329a1e1c1ac3ceb36f2aa6cfb0774d271c0bcc3aeaf31c53"
)
NVIDIA_VFX_WHEEL_SIZE = 490_396_952
NVIDIA_VFX_EMBEDDED_LICENSES = {
    (
        "nvidia_vfx-0.1.0.1.dist-info/licenses/packaging/"
        "NVIDIA-Open-Model-License-Agreements-24-10-2025.pdf"
    ): {
        "size": 79_005,
        "sha256": (
            "4d2fb590aa9b30c47f2058bff17291df7fa2aa0c1bd775a20703da9bb267cfab"
        ),
    },
    (
        "nvidia_vfx-0.1.0.1.dist-info/licenses/packaging/"
        "NVIDIA-Software-License-Agreement-2025.05.05.pdf"
    ): {
        "size": 186_823,
        "sha256": (
            "887d7381eed7cd2e6d9fbfa9c9bbda4e32df20bf506cff79dc5c8dae20ccc531"
        ),
    },
    (
        "nvidia_vfx-0.1.0.1.dist-info/licenses/packaging/"
        "product-specific-terms-for-nvidia-ai-products-2025.05.05.pdf"
    ): {
        "size": 66_627,
        "sha256": (
            "5c755ab1145deb6ce422c2d376f4c3adb55da9f6f2492f35e6d4759e7e3e5499"
        ),
    },
    (
        "nvidia_vfx-0.1.0.1.dist-info/licenses/packaging/THIRD_PARTY.md"
    ): {
        "size": 13_449,
        "sha256": (
            "079c2cec811e34bbe321cd66578c7f1092c68550a5d0bfc5edd96f02e8fe68b8"
        ),
    },
    (
        "nvidia_vfx-0.1.0.1.dist-info/licenses/packaging/"
        "ThirdPartyLicenses_VFX_SDK.txt"
    ): {
        "size": 1_383_377,
        "sha256": (
            "207b323c79c8d73a1570378597b77dd6ce15d05d0391d9c4d1aef628490bbe70"
        ),
    },
}

NVIDIA_TERMS = {
    "nvidia_software_license_agreement": {
        "last_modified": "2026-05-07",
        "url": (
            "https://www.nvidia.com/en-us/agreements/enterprise-software/"
            "nvidia-software-license-agreement/"
        ),
    },
    "ai_product_terms": {
        "last_modified": "2026-04-15",
        "url": (
            "https://www.nvidia.com/en-us/agreements/enterprise-software/"
            "product-specific-terms-for-ai-products/"
        ),
    },
    "nvidia_open_model_license": {
        "last_modified": "2025-10-24",
        "url": (
            "https://www.nvidia.com/en-us/agreements/enterprise-software/"
            "nvidia-open-model-license/"
        ),
    },
}

_USER_DATA_ROOT = ROOT / "user_data"
_RUNTIME_ROOT = _USER_DATA_ROOT / "runtime" / "nvidia_vfx"
_CACHE_ROOT = _USER_DATA_ROOT / "cache" / "nvidia-vfx"
_ACCEPTANCE_FILENAME = ".framemend-nvidia-terms.json"
_RUNTIME_IDENTITY_FILENAME = ".framemend-nvidia-vfx-runtime.json"
_RUNTIME_INSTALL_PREFIX = ".framemend-nvidia-vfx-installing-"
_RUNTIME_BACKUP_PREFIX = ".framemend-nvidia-vfx-previous-"
_WORKER_MANIFEST_PREFIX = ".framemend-nvidia-vfx-jobs-"
_EVENT_PREFIX = "FRAMEMEND_EVENT "
_WORKER_SILENCE_TIMEOUT_SECONDS = 600
_WORKER_NO_PROGRESS_TIMEOUT_SECONDS = 600
_RECOVERY_REMUX_TIMEOUT_SECONDS = 300
_INSTALL_TIMEOUT_SECONDS = 1_800
_VALID_TARGETS = frozenset(
    {"fhd", "qhd", "uhd", "1.5x", "2x", "3x", "4x"}
)
_VALID_QUALITIES = frozenset(
    {"high", "ultra", "high_bitrate_high", "high_bitrate_ultra"}
)
_VALID_CLEANUP_STRENGTHS = frozenset(
    {"low", "medium", "high", "ultra"}
)
_VALID_CODECS = frozenset({"auto", "h264", "hevc"})
_H264_MAX_DIMENSION = 4096
_HEVC_MAX_DIMENSION = 8192
_TARGET_ENVELOPES = {
    "fhd": (1080, 1920),
    "qhd": (1440, 2560),
    "uhd": (2160, 3840),
}
_TARGET_ALIASES = {
    "1080p": "fhd",
    "full_hd": "fhd",
    "fullhd": "fhd",
    "1440p": "qhd",
    "2k": "qhd",
    "2160p": "uhd",
    "4k": "uhd",
    "1.5": "1.5x",
    "2": "2x",
    "3": "3x",
    "4": "4x",
}
_QUALITY_ALIASES = {
    "clean_high": "high_bitrate_high",
    "clean_ultra": "high_bitrate_ultra",
}


class NvidiaVSRError(RuntimeError):
    """Raised when runtime preparation or a validated VSR derivative fails."""


@dataclass(frozen=True, slots=True)
class VideoProbe:
    path: Path
    width: int
    height: int
    fps: float
    nominal_fps: float
    duration: float
    frames: int | None
    audio_streams: int
    ancillary_streams: int
    pixel_format: str
    bits_per_raw_sample: int | None
    color_transfer: str
    color_primaries: str
    color_space: str
    color_range: str = ""
    sample_aspect_ratio: str = "1:1"
    rotation_degrees: float = 0.0
    chroma_location: str = ""
    codec_name: str = ""

    @property
    def short_edge(self) -> int:
        return min(self.width, self.height)

    @property
    def long_edge(self) -> int:
        return max(self.width, self.height)

    @property
    def probable_vfr(self) -> bool:
        if self.fps <= 0 or self.nominal_fps <= 0:
            return False
        return (
            abs(self.fps - self.nominal_fps)
            / max(self.fps, self.nominal_fps)
            > 0.001
        )

    @property
    def is_sdr_8bit(self) -> bool:
        pixel_format = self.pixel_format.casefold()
        transfer = self.color_transfer.casefold()
        primaries = self.color_primaries.casefold()
        color_space = self.color_space.casefold()
        high_bit_markers = (
            "p010",
            "p012",
            "p016",
            "p210",
            "p212",
            "p216",
            "p410",
            "p412",
            "p416",
            "rgb48",
            "rgba64",
            "gray10",
            "gray12",
            "gray16",
        )
        if any(marker in pixel_format for marker in high_bit_markers):
            return False
        if any(
            marker in pixel_format
            for marker in (
                "p9le",
                "p9be",
                "p10le",
                "p10be",
                "p12le",
                "p12be",
                "p14le",
                "p14be",
                "p16le",
                "p16be",
            )
        ):
            return False
        if (
            self.bits_per_raw_sample is not None
            and self.bits_per_raw_sample > 8
        ):
            return False
        return (
            transfer not in {"smpte2084", "arib-std-b67"}
            and primaries != "bt2020"
            and color_space not in {"bt2020nc", "bt2020c"}
        )

    @property
    def has_square_pixels(self) -> bool:
        value = self.sample_aspect_ratio.strip().casefold()
        if value in {"", "n/a", "unknown", "0:1", "0/1"}:
            return True
        try:
            return Fraction(value.replace(":", "/")) == 1
        except (ValueError, ZeroDivisionError):
            return False

    @property
    def has_rotation(self) -> bool:
        normalized = self.rotation_degrees % 360.0
        return min(normalized, 360.0 - normalized) > 0.01


@dataclass(frozen=True, slots=True)
class NvidiaVFXRuntimeStatus:
    ready: bool
    reason: str
    runtime_root: Path
    installed_version: str | None = None
    terms_current: bool = False


@dataclass(frozen=True, slots=True)
class NvidiaVFXJob:
    token: str
    input_path: Path
    output_path: Path
    target: str = "uhd"
    quality: str = "high"
    denoise_strength: str | None = None
    deblur_strength: str | None = None
    upscale_enabled: bool = True
    codec: str = "auto"


@dataclass(frozen=True, slots=True)
class NvidiaVFXOutcome:
    job: NvidiaVFXJob
    output_path: Path | None = None
    error: str | None = None
    warning: str | None = None

    @property
    def success(self) -> bool:
        return self.output_path is not None and self.error is None


@dataclass(frozen=True, slots=True)
class _PreparedNvidiaJob:
    job: NvidiaVFXJob
    source: VideoProbe
    stage_path: Path
    output_width: int
    output_height: int
    quality: str
    denoise_strength: str | None
    deblur_strength: str | None
    upscale_enabled: bool
    codec: str
    warning: str | None = None


NvidiaVFXEventCallback = Callable[[dict[str, object]], None]
NvidiaVFXProgressCallback = Callable[[dict[str, object]], None]


def _normalize_target(target: str) -> str:
    normalized = str(target).strip().casefold().replace(" ", "_")
    normalized = _TARGET_ALIASES.get(normalized, normalized)
    if normalized not in _VALID_TARGETS:
        choices = ", ".join(sorted(_VALID_TARGETS))
        raise NvidiaVSRError(
            f"Unknown NVIDIA VSR target {target!r}; choose one of {choices}"
        )
    return normalized


def _normalize_quality(quality: str) -> str:
    normalized = str(quality).strip().casefold().replace("-", "_")
    normalized = _QUALITY_ALIASES.get(normalized, normalized)
    if normalized not in _VALID_QUALITIES:
        choices = ", ".join(sorted(_VALID_QUALITIES))
        raise NvidiaVSRError(
            f"Unknown NVIDIA VSR quality {quality!r}; choose one of {choices}"
        )
    return normalized


def _normalize_cleanup_strength(
    strength: str | None,
    *,
    effect: str,
) -> str | None:
    if strength is None:
        return None
    normalized = str(strength).strip().casefold().replace("-", "_")
    if normalized not in _VALID_CLEANUP_STRENGTHS:
        choices = ", ".join(sorted(_VALID_CLEANUP_STRENGTHS))
        raise NvidiaVSRError(
            f"Unknown NVIDIA {effect} strength "
            f"{strength!r}; choose one of {choices}"
        )
    return normalized


def _normalize_codec(codec: str) -> str:
    normalized = str(codec).strip().casefold().replace(".", "")
    aliases = {
        "avc": "h264",
        "h_264": "h264",
        "h265": "hevc",
        "h_265": "hevc",
    }
    normalized = aliases.get(normalized, normalized)
    if normalized not in _VALID_CODECS:
        choices = ", ".join(sorted(_VALID_CODECS))
        raise NvidiaVSRError(
            f"Unknown NVIDIA output codec {codec!r}; choose one of {choices}"
        )
    return normalized


def _resolve_codec(codec: str, width: int, height: int) -> str:
    normalized = _normalize_codec(codec)
    largest_dimension = max(width, height)
    if largest_dimension > _HEVC_MAX_DIMENSION:
        raise NvidiaVSRError(
            "NVIDIA output dimensions exceed the supported 8192-pixel "
            f"codec envelope ({width}x{height})"
        )
    if normalized == "auto":
        return (
            "hevc"
            if largest_dimension > _H264_MAX_DIMENSION
            else "h264"
        )
    if normalized == "h264" and largest_dimension > _H264_MAX_DIMENSION:
        raise NvidiaVSRError(
            "H.264 output is limited to 4096 pixels per side in this "
            f"portable workflow; choose Auto or HEVC for {width}x{height}"
        )
    return normalized


def _parse_rate(value: object) -> float:
    if value in (None, "", "N/A", "0/0"):
        return 0.0
    try:
        return float(Fraction(str(value)))
    except (ValueError, ZeroDivisionError):
        return 0.0


def _parse_frame_count(stream: dict[str, object]) -> int | None:
    for key in ("nb_read_frames", "nb_frames"):
        value = stream.get(key)
        if value not in (None, "", "N/A"):
            with suppress(TypeError, ValueError):
                count = int(str(value))
                if count > 0:
                    return count
    return None


def _optional_int(value: object) -> int | None:
    if value in (None, "", "N/A", "0"):
        return None
    with suppress(TypeError, ValueError):
        number = int(str(value))
        if number > 0:
            return number
    return None


def _parse_rotation(stream: dict[str, object]) -> float:
    candidates: list[object] = []
    tags = stream.get("tags")
    if isinstance(tags, dict):
        candidates.append(tags.get("rotate"))
    side_data = stream.get("side_data_list")
    if isinstance(side_data, list):
        candidates.extend(
            item.get("rotation")
            for item in side_data
            if isinstance(item, dict)
        )
    for value in candidates:
        if value not in (None, "", "N/A"):
            with suppress(TypeError, ValueError):
                return float(value)
    return 0.0


def _effective_color_matrix(details: VideoProbe) -> str:
    """Choose an explicit FFmpeg conversion matrix for SDR RGB piping."""
    color_space = details.color_space.strip().casefold()
    if color_space == "bt709":
        return "bt709"
    if color_space in {"smpte170m", "bt470bg", "fcc"}:
        return "bt601"
    if color_space == "smpte240m":
        return "smpte240m"
    # FFmpeg commonly omits tags on generated H.264. Use the conventional
    # HD/SD split instead of allowing swscale to make an implicit choice.
    if details.width >= 1280 or details.height > 576:
        return "bt709"
    return "bt601"


def _effective_color_range(details: VideoProbe) -> str:
    """Normalize FFprobe range names for FFmpeg's scale filter."""
    color_range = details.color_range.strip().casefold()
    if color_range in {"pc", "jpeg", "full"}:
        return "pc"
    if color_range in {"tv", "mpeg", "limited"}:
        return "tv"
    pixel_format = details.pixel_format.strip().casefold()
    return "pc" if pixel_format.startswith(("rgb", "bgr", "gbr")) else "tv"


def probe_video(
    path: Path,
    *,
    count_frames: bool = False,
    cancel_event: threading.Event | None = None,
) -> VideoProbe:
    """Probe timing, format, bit depth, and stream topology with FFprobe."""
    path = Path(path).resolve()
    command = [get_ffprobe_executable(), "-v", "error"]
    if count_frames:
        command.append("-count_frames")
    command.extend(
        ["-show_streams", "-show_format", "-of", "json", str(path)]
    )
    result = _run_cancelable(
        command,
        timeout=300,
        cancel_event=cancel_event,
        cancellation_message="NVIDIA VSR post-process was stopped",
        timeout_message=f"FFprobe timed out while validating {path.name}",
    )
    if result.returncode != 0:
        error = result.stderr.strip()
        raise NvidiaVSRError(
            f"FFprobe could not validate {path.name}: "
            f"{error or 'unknown error'}"
        )
    try:
        payload = json.loads(result.stdout)
        streams = payload["streams"]
        video_streams = [
            stream
            for stream in streams
            if stream.get("codec_type") == "video"
            and not stream.get("disposition", {}).get("attached_pic")
        ]
        if len(video_streams) != 1:
            raise ValueError(
                f"expected one usable video stream, found {len(video_streams)}"
            )
        video = video_streams[0]
        width = int(video["width"])
        height = int(video["height"])
        fps = _parse_rate(video.get("avg_frame_rate"))
        nominal_fps = _parse_rate(video.get("r_frame_rate"))
        if fps <= 0:
            fps = nominal_fps
        duration_value = video.get("duration")
        if duration_value in (None, "", "N/A"):
            duration_value = payload.get("format", {}).get("duration")
        duration = float(duration_value)
    except (KeyError, TypeError, ValueError) as exc:
        raise NvidiaVSRError(
            f"FFprobe returned incomplete video data for {path.name}: {exc}"
        ) from exc
    if width <= 0 or height <= 0 or fps <= 0 or duration <= 0:
        raise NvidiaVSRError(f"{path.name} has invalid dimensions or timing")

    return VideoProbe(
        path=path,
        width=width,
        height=height,
        fps=fps,
        nominal_fps=nominal_fps or fps,
        duration=duration,
        frames=_parse_frame_count(video),
        audio_streams=sum(
            stream.get("codec_type") == "audio" for stream in streams
        ),
        ancillary_streams=sum(
            (
                stream.get("codec_type")
                in {"subtitle", "data", "attachment"}
                or (
                    stream.get("codec_type") == "video"
                    and stream.get("disposition", {}).get("attached_pic")
                )
            )
            for stream in streams
        ),
        pixel_format=str(video.get("pix_fmt") or ""),
        bits_per_raw_sample=_optional_int(video.get("bits_per_raw_sample")),
        color_transfer=str(video.get("color_transfer") or ""),
        color_primaries=str(video.get("color_primaries") or ""),
        color_space=str(video.get("color_space") or ""),
        color_range=str(video.get("color_range") or ""),
        sample_aspect_ratio=str(video.get("sample_aspect_ratio") or "1:1"),
        rotation_degrees=_parse_rotation(video),
        chroma_location=str(video.get("chroma_location") or ""),
        codec_name=str(video.get("codec_name") or ""),
    )


def _even_floor(value: float) -> int:
    return max(2, int(value) // 2 * 2)


def target_dimensions(
    details: VideoProbe,
    target: str = "uhd",
) -> tuple[int, int, float]:
    """Return even, aspect-preserving output dimensions with at most 4x scale."""
    normalized = _normalize_target(target)
    if normalized in _TARGET_ENVELOPES:
        target_short, target_long = _TARGET_ENVELOPES[normalized]
        scale = min(
            target_short / details.short_edge,
            target_long / details.long_edge,
            4.0,
        )
    else:
        scale = min(float(normalized.removesuffix("x")), 4.0)

    if scale <= 1.0:
        return details.width, details.height, scale
    output_width = _even_floor(details.width * scale)
    output_height = _even_floor(details.height * scale)
    actual_scale = min(
        output_width / details.width,
        output_height / details.height,
    )
    if actual_scale > 4.0:
        output_width = _even_floor(details.width * 4.0)
        output_height = _even_floor(details.height * 4.0)
        actual_scale = min(
            output_width / details.width,
            output_height / details.height,
        )
    return output_width, output_height, actual_scale


def nvidia_vfx_candidate(
    path: Path,
    target: str = "uhd",
    *,
    upscale_enabled: bool = True,
    denoise_strength: str | None = None,
    deblur_strength: str | None = None,
    cancel_event: threading.Event | None = None,
) -> tuple[bool, VideoProbe]:
    """Return whether this input can run the selected NVIDIA operation(s)."""
    details = probe_video(path, cancel_event=cancel_event)
    normalized_denoise = _normalize_cleanup_strength(
        denoise_strength,
        effect="denoise",
    )
    normalized_deblur = _normalize_cleanup_strength(
        deblur_strength,
        effect="deblur",
    )
    if upscale_enabled:
        output_width, output_height, _ = target_dimensions(details, target)
        upscale_is_useful = (
            output_width > details.width or output_height > details.height
        )
    else:
        upscale_is_useful = False
    useful_operation = (
        upscale_is_useful
        or normalized_denoise is not None
        or normalized_deblur is not None
    )
    return (
        details.is_sdr_8bit
        and not details.probable_vfr
        and details.has_square_pixels
        and not details.has_rotation
        and useful_operation
    ), details


def _acceptance_payload() -> dict[str, object]:
    return {
        "schema": 2,
        "package": "nvidia-vfx",
        "package_version": NVIDIA_VFX_VERSION,
        "wheel_sha256": NVIDIA_VFX_WHEEL_SHA256,
        "embedded_licenses": {
            path: dict(metadata)
            for path, metadata in NVIDIA_VFX_EMBEDDED_LICENSES.items()
        },
        "terms": NVIDIA_TERMS,
    }


def _runtime_identity_payload() -> dict[str, object]:
    """Describe the exact wheel used to construct the private runtime.

    This identity is deliberately independent from terms acceptance.  Terms
    may be renewed for an unchanged runtime, but accepting terms must never
    make an older or otherwise different wheel installation current.
    """
    return {
        "schema": 1,
        "package": "nvidia-vfx",
        "package_version": NVIDIA_VFX_VERSION,
        "wheel_filename": NVIDIA_VFX_WHEEL_FILENAME,
        "wheel_size": NVIDIA_VFX_WHEEL_SIZE,
        "wheel_sha256": NVIDIA_VFX_WHEEL_SHA256,
    }


def _read_runtime_identity(runtime_root: Path) -> dict[str, object] | None:
    marker = runtime_root / _RUNTIME_IDENTITY_FILENAME
    try:
        payload = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None
    return payload if isinstance(payload, dict) else None


def _runtime_identity_is_current(payload: dict[str, object] | None) -> bool:
    if payload is None:
        return False
    expected = _runtime_identity_payload()
    if set(payload) != {*expected, "installed_at_utc"}:
        return False
    if not all(payload.get(key) == value for key, value in expected.items()):
        return False
    installed_at = payload.get("installed_at_utc")
    if not isinstance(installed_at, str):
        return False
    try:
        installed_time = datetime.fromisoformat(installed_at)
    except ValueError:
        return False
    return installed_time.tzinfo is not None


def _read_acceptance(runtime_root: Path) -> dict[str, object] | None:
    marker = runtime_root / _ACCEPTANCE_FILENAME
    try:
        payload = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return None
    return payload if isinstance(payload, dict) else None


def _terms_are_current(payload: dict[str, object] | None) -> bool:
    if payload is None:
        return False
    expected = _acceptance_payload()
    if not all(
        payload.get(key) == expected[key]
        for key in (
            "schema",
            "package",
            "package_version",
            "wheel_sha256",
            "embedded_licenses",
            "terms",
        )
    ):
        return False
    accepted_at = payload.get("accepted_at_utc")
    if not isinstance(accepted_at, str):
        return False
    try:
        accepted_time = datetime.fromisoformat(accepted_at)
    except ValueError:
        return False
    return accepted_time.tzinfo is not None


def _is_app_owned_nvidia_vfx_runtime(runtime_root: Path) -> bool:
    """Recognize only an installed package with a FrameMend runtime marker."""
    if not runtime_root.is_dir() or not (runtime_root / "nvvfx").is_dir():
        return False
    installed_version = _installed_version(runtime_root)
    if not isinstance(installed_version, str) or not installed_version:
        return False

    for marker_name, timestamp_key in (
        (_RUNTIME_IDENTITY_FILENAME, "installed_at_utc"),
        (_ACCEPTANCE_FILENAME, "accepted_at_utc"),
    ):
        marker = runtime_root / marker_name
        if not marker.is_file() or _is_reparse_path(marker):
            continue
        try:
            payload = json.loads(marker.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError):
            continue
        if not isinstance(payload, dict):
            continue
        timestamp = payload.get(timestamp_key)
        wheel_sha256 = payload.get("wheel_sha256")
        if (
            payload.get("package") != "nvidia-vfx"
            or payload.get("package_version") != installed_version
            or not isinstance(payload.get("schema"), int)
            or payload["schema"] < 1
            or not isinstance(wheel_sha256, str)
            or len(wheel_sha256) != 64
            or any(character not in "0123456789abcdef" for character in wheel_sha256)
            or not isinstance(timestamp, str)
        ):
            continue
        try:
            recorded_at = datetime.fromisoformat(timestamp)
        except ValueError:
            continue
        if recorded_at.tzinfo is None:
            continue
        if marker_name == _RUNTIME_IDENTITY_FILENAME:
            if (
                not isinstance(payload.get("wheel_filename"), str)
                or not str(payload["wheel_filename"]).endswith(".whl")
                or not isinstance(payload.get("wheel_size"), int)
                or payload["wheel_size"] <= 0
            ):
                continue
        elif not isinstance(payload.get("embedded_licenses"), dict) or not isinstance(
            payload.get("terms"), dict
        ):
            continue
        return True
    return False


def _installed_version(runtime_root: Path) -> str | None:
    try:
        distributions = importlib.metadata.distributions(path=[runtime_root])
        for distribution in distributions:
            name = (distribution.metadata.get("Name") or "").casefold()
            if name.replace("_", "-") == "nvidia-vfx":
                return distribution.version
    except (OSError, ValueError):
        return None
    return None


def _verify_embedded_licenses(runtime_root: Path) -> tuple[bool, str]:
    """Verify every license file embedded in the exact pinned NVIDIA wheel."""
    for relative_path, expected in NVIDIA_VFX_EMBEDDED_LICENSES.items():
        license_path = runtime_root.joinpath(*relative_path.split("/"))
        if not license_path.is_file():
            return (
                False,
                (
                    "NVIDIA VFX runtime is missing its embedded license file "
                    f"{relative_path}"
                ),
            )
        try:
            digest, size = _sha256_and_size(license_path)
        except OSError as exc:
            return (
                False,
                (
                    "NVIDIA VFX embedded license file could not be read "
                    f"({relative_path}): {exc}"
                ),
            )
        if (
            size != expected["size"]
            or digest.casefold() != str(expected["sha256"]).casefold()
        ):
            return (
                False,
                (
                    "NVIDIA VFX embedded license file does not match the "
                    f"pinned wheel ({relative_path})"
                ),
            )
    return True, "NVIDIA VFX embedded license files match the pinned wheel"


def _write_runtime_identity(runtime_root: Path) -> None:
    """Commit install identity only after the pinned runtime is verified."""
    version = _installed_version(runtime_root)
    if version != NVIDIA_VFX_VERSION:
        raise NvidiaVSRError(
            "Cannot record NVIDIA VFX runtime identity: installed version "
            f"{version!r} does not match pinned {NVIDIA_VFX_VERSION}"
        )
    licenses_valid, license_reason = _verify_embedded_licenses(runtime_root)
    if not licenses_valid:
        raise NvidiaVSRError(
            "Cannot record NVIDIA VFX runtime identity: " + license_reason
        )
    payload = {
        **_runtime_identity_payload(),
        "installed_at_utc": datetime.now(UTC).isoformat(),
    }
    marker = runtime_root / _RUNTIME_IDENTITY_FILENAME
    temporary = marker.with_suffix(marker.suffix + ".tmp")
    temporary.unlink(missing_ok=True)
    try:
        temporary.write_text(
            json.dumps(payload, indent=2, sort_keys=True),
            encoding="utf-8",
        )
        os.replace(temporary, marker)
    except OSError:
        temporary.unlink(missing_ok=True)
        raise


def _is_reparse_path(path: Path) -> bool:
    """Return whether *path* is a symlink, junction, or other reparse point."""
    if path.is_symlink():
        return True
    try:
        attributes = getattr(os.lstat(path), "st_file_attributes", 0)
    except OSError:
        return False
    return bool(attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))


def _assert_safe_nvidia_private_path(path: Path) -> Path:
    """Keep NVIDIA runtime/cache operations on a plain local tree."""
    private_path = Path(os.path.abspath(path))
    current = private_path
    while True:
        if _is_reparse_path(current):
            raise NvidiaVSRError(
                "Refusing NVIDIA VFX runtime through a link or reparse point: "
                f"{current}"
            )
        parent = current.parent
        if parent == current:
            break
        current = parent
    if private_path.exists() and not private_path.is_dir():
        raise NvidiaVSRError(
            f"Refusing non-directory NVIDIA VFX private path: {private_path}"
        )
    if not private_path.exists():
        return private_path

    for directory, directory_names, file_names in os.walk(
        private_path,
        topdown=True,
        followlinks=False,
    ):
        current = Path(directory)
        if _is_reparse_path(current):
            raise NvidiaVSRError(
                f"Refusing reparse directory in NVIDIA VFX runtime: {current}"
            )
        for name in directory_names:
            child = current / name
            if _is_reparse_path(child):
                raise NvidiaVSRError(
                    f"Refusing linked directory in NVIDIA VFX runtime: {child}"
                )
        for name in file_names:
            child = current / name
            if _is_reparse_path(child) or not child.is_file():
                raise NvidiaVSRError(
                    f"Refusing special file in NVIDIA VFX runtime: {child}"
                )
    return private_path


def inspect_nvidia_vfx_runtime() -> NvidiaVFXRuntimeStatus:
    """Inspect the private optional runtime without importing native libraries."""
    runtime_root = Path(os.path.abspath(_RUNTIME_ROOT))
    try:
        runtime_root = _assert_safe_nvidia_private_path(runtime_root)
    except NvidiaVSRError as exc:
        return NvidiaVFXRuntimeStatus(
            ready=False,
            reason=str(exc),
            runtime_root=runtime_root,
        )
    if not runtime_root.is_dir():
        return NvidiaVFXRuntimeStatus(
            ready=False,
            reason="NVIDIA VFX runtime has not been installed",
            runtime_root=runtime_root,
        )
    package_root = runtime_root / "nvvfx"
    if not package_root.is_dir():
        return NvidiaVFXRuntimeStatus(
            ready=False,
            reason="NVIDIA VFX runtime is incomplete (nvvfx is missing)",
            runtime_root=runtime_root,
        )
    version = _installed_version(runtime_root)
    if version != NVIDIA_VFX_VERSION:
        return NvidiaVFXRuntimeStatus(
            ready=False,
            reason=(
                "NVIDIA VFX runtime version is missing or does not match "
                f"the pinned {NVIDIA_VFX_VERSION}"
            ),
            runtime_root=runtime_root,
            installed_version=version,
        )
    if not _runtime_identity_is_current(_read_runtime_identity(runtime_root)):
        return NvidiaVFXRuntimeStatus(
            ready=False,
            reason=(
                "NVIDIA VFX runtime install identity is missing or does not "
                "match the exact pinned wheel"
            ),
            runtime_root=runtime_root,
            installed_version=version,
        )
    licenses_valid, license_reason = _verify_embedded_licenses(runtime_root)
    if not licenses_valid:
        return NvidiaVFXRuntimeStatus(
            ready=False,
            reason=license_reason,
            runtime_root=runtime_root,
            installed_version=version,
            terms_current=False,
        )
    terms_current = _terms_are_current(_read_acceptance(runtime_root))
    if not terms_current:
        return NvidiaVFXRuntimeStatus(
            ready=False,
            reason=(
                "NVIDIA terms have not been accepted for this pinned runtime"
            ),
            runtime_root=runtime_root,
            installed_version=version,
            terms_current=False,
        )
    return NvidiaVFXRuntimeStatus(
        ready=True,
        reason="NVIDIA VFX runtime is ready",
        runtime_root=runtime_root,
        installed_version=version,
        terms_current=True,
    )


def _emit_progress(
    callback: NvidiaVFXProgressCallback | None,
    event: str,
    **values: object,
) -> None:
    if callback is not None:
        callback({"event": event, **values})


def _sha256_and_size(path: Path) -> tuple[str, int]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as source:
        while chunk := source.read(8 * 1024 * 1024):
            digest.update(chunk)
            size += len(chunk)
    return digest.hexdigest(), size


def _verified_cached_wheel() -> Path | None:
    cache_root = _assert_safe_nvidia_private_path(_CACHE_ROOT)
    wheel_path = cache_root / NVIDIA_VFX_WHEEL_FILENAME
    if not wheel_path.is_file():
        return None
    digest, size = _sha256_and_size(wheel_path)
    if size == NVIDIA_VFX_WHEEL_SIZE and digest == NVIDIA_VFX_WHEEL_SHA256:
        return wheel_path
    with suppress(OSError):
        wheel_path.unlink()
    return None


def _download_wheel(
    *,
    progress_callback: NvidiaVFXProgressCallback | None,
    cancel_event: threading.Event | None,
) -> Path:
    cached = _verified_cached_wheel()
    if cached is not None:
        _emit_progress(
            progress_callback,
            "runtime_download_complete",
            bytes=NVIDIA_VFX_WHEEL_SIZE,
            total=NVIDIA_VFX_WHEEL_SIZE,
            cached=True,
        )
        return cached

    cache_root = _assert_safe_nvidia_private_path(_CACHE_ROOT)
    cache_root.mkdir(parents=True, exist_ok=True)
    cache_root = _assert_safe_nvidia_private_path(cache_root)
    destination = cache_root / NVIDIA_VFX_WHEEL_FILENAME
    partial = destination.with_suffix(destination.suffix + ".part")
    existing = partial.stat().st_size if partial.is_file() else 0
    if existing > NVIDIA_VFX_WHEEL_SIZE:
        partial.unlink()
        existing = 0
    elif existing == NVIDIA_VFX_WHEEL_SIZE:
        digest, _ = _sha256_and_size(partial)
        if digest == NVIDIA_VFX_WHEEL_SHA256:
            os.replace(partial, destination)
            _emit_progress(
                progress_callback,
                "runtime_download_complete",
                bytes=existing,
                total=NVIDIA_VFX_WHEEL_SIZE,
                cached=True,
            )
            return destination
        partial.unlink()
        existing = 0

    request = urllib.request.Request(
        NVIDIA_VFX_WHEEL_URL,
        headers={
            "User-Agent": "FrameMend-Portable-NvidiaVFX/1",
            **({"Range": f"bytes={existing}-"} if existing else {}),
        },
    )
    _emit_progress(
        progress_callback,
        "runtime_download_start",
        bytes=existing,
        total=NVIDIA_VFX_WHEEL_SIZE,
        url=NVIDIA_VFX_WHEEL_URL,
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            status = getattr(response, "status", response.getcode())
            append = bool(existing and status == 206)
            if existing and not append:
                existing = 0
            mode = "ab" if append else "wb"
            downloaded = existing
            last_report = 0.0
            with partial.open(mode) as output:
                while True:
                    if cancel_event is not None and cancel_event.is_set():
                        raise NvidiaVSRError(
                            "NVIDIA VFX runtime download was stopped"
                        )
                    chunk = response.read(4 * 1024 * 1024)
                    if not chunk:
                        break
                    output.write(chunk)
                    downloaded += len(chunk)
                    now = time.monotonic()
                    if now - last_report >= 0.25:
                        _emit_progress(
                            progress_callback,
                            "runtime_download_progress",
                            bytes=downloaded,
                            total=NVIDIA_VFX_WHEEL_SIZE,
                        )
                        last_report = now
    except NvidiaVSRError:
        raise
    except (OSError, urllib.error.URLError) as exc:
        raise NvidiaVSRError(
            f"Could not download the pinned NVIDIA VFX runtime: {exc}"
        ) from exc

    digest, size = _sha256_and_size(partial)
    if size != NVIDIA_VFX_WHEEL_SIZE:
        raise NvidiaVSRError(
            "NVIDIA VFX download is incomplete: "
            f"expected {NVIDIA_VFX_WHEEL_SIZE} bytes, received {size}"
        )
    if digest != NVIDIA_VFX_WHEEL_SHA256:
        with suppress(OSError):
            partial.unlink()
        raise NvidiaVSRError(
            "NVIDIA VFX download failed SHA-256 verification"
        )
    os.replace(partial, destination)
    _emit_progress(
        progress_callback,
        "runtime_download_complete",
        bytes=size,
        total=NVIDIA_VFX_WHEEL_SIZE,
        cached=False,
    )
    return destination


class _WindowsKillJob:
    """Kill a child process and every descendant when this handle is closed."""

    _KILL_ON_JOB_CLOSE = 0x00002000
    _EXTENDED_LIMIT_INFORMATION = 9

    def __init__(self, process: subprocess.Popen[str]):
        if os.name != "nt":
            raise OSError("Windows Job Objects are unavailable")

        from ctypes import wintypes

        class _IoCounters(ctypes.Structure):
            _fields_ = [
                ("ReadOperationCount", ctypes.c_uint64),
                ("WriteOperationCount", ctypes.c_uint64),
                ("OtherOperationCount", ctypes.c_uint64),
                ("ReadTransferCount", ctypes.c_uint64),
                ("WriteTransferCount", ctypes.c_uint64),
                ("OtherTransferCount", ctypes.c_uint64),
            ]

        class _BasicLimits(ctypes.Structure):
            _fields_ = [
                ("PerProcessUserTimeLimit", ctypes.c_int64),
                ("PerJobUserTimeLimit", ctypes.c_int64),
                ("LimitFlags", wintypes.DWORD),
                ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t),
                ("ActiveProcessLimit", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t),
                ("PriorityClass", wintypes.DWORD),
                ("SchedulingClass", wintypes.DWORD),
            ]

        class _ExtendedLimits(ctypes.Structure):
            _fields_ = [
                ("BasicLimitInformation", _BasicLimits),
                ("IoInfo", _IoCounters),
                ("ProcessMemoryLimit", ctypes.c_size_t),
                ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t),
                ("PeakJobMemoryUsed", ctypes.c_size_t),
            ]

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateJobObjectW.argtypes = [
            ctypes.c_void_p,
            wintypes.LPCWSTR,
        ]
        kernel32.CreateJobObjectW.restype = wintypes.HANDLE
        kernel32.SetInformationJobObject.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            ctypes.c_void_p,
            wintypes.DWORD,
        ]
        kernel32.SetInformationJobObject.restype = wintypes.BOOL
        kernel32.AssignProcessToJobObject.argtypes = [
            wintypes.HANDLE,
            wintypes.HANDLE,
        ]
        kernel32.AssignProcessToJobObject.restype = wintypes.BOOL
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL
        handle = kernel32.CreateJobObjectW(None, None)
        if not handle:
            raise ctypes.WinError(ctypes.get_last_error())
        limits = _ExtendedLimits()
        limits.BasicLimitInformation.LimitFlags = self._KILL_ON_JOB_CLOSE
        if not kernel32.SetInformationJobObject(
            handle,
            self._EXTENDED_LIMIT_INFORMATION,
            ctypes.byref(limits),
            ctypes.sizeof(limits),
        ):
            kernel32.CloseHandle(handle)
            raise ctypes.WinError(ctypes.get_last_error())
        process_handle = wintypes.HANDLE(int(process._handle))  # type: ignore[attr-defined]
        if not kernel32.AssignProcessToJobObject(handle, process_handle):
            kernel32.CloseHandle(handle)
            raise ctypes.WinError(ctypes.get_last_error())
        self._kernel32 = kernel32
        self._handle = handle

    def close(self) -> None:
        handle, self._handle = self._handle, None
        if handle:
            self._kernel32.CloseHandle(handle)


def _terminate_process_tree(
    process: subprocess.Popen[str],
    job_object: _WindowsKillJob | None,
) -> None:
    if process.poll() is not None:
        if job_object is not None:
            job_object.close()
        return
    if job_object is not None:
        job_object.close()
        with suppress(subprocess.TimeoutExpired):
            process.wait(timeout=10)
            return

    try:
        import psutil

        parent = psutil.Process(process.pid)
        descendants = parent.children(recursive=True)
        for child in descendants:
            with suppress(psutil.Error):
                child.terminate()
        with suppress(psutil.Error):
            parent.terminate()
        _, alive = psutil.wait_procs([*descendants, parent], timeout=8)
        for child in alive:
            with suppress(psutil.Error):
                child.kill()
    except Exception:  # noqa: BLE001 - cleanup must survive optional psutil faults
        with suppress(OSError):
            process.terminate()
    with suppress(subprocess.TimeoutExpired):
        process.wait(timeout=10)
    if process.poll() is None:
        with suppress(OSError):
            process.kill()
        with suppress(subprocess.TimeoutExpired):
            process.wait(timeout=5)


def _run_cancelable(
    command: list[str],
    *,
    timeout: int,
    cancel_event: threading.Event | None,
    cancellation_message: str = "NVIDIA VFX runtime setup was stopped",
    timeout_message: str = "NVIDIA VFX runtime setup timed out",
) -> subprocess.CompletedProcess[str]:
    if cancel_event is not None and cancel_event.is_set():
        raise NvidiaVSRError(cancellation_message)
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
        text=True,
        encoding="utf-8",
        errors="replace",
        shell=False,
        creationflags=creation_flags,
    )
    job_object: _WindowsKillJob | None = None
    if os.name == "nt":
        with suppress(OSError):
            job_object = _WindowsKillJob(process)
    started = time.monotonic()
    stdout = ""
    stderr = ""
    try:
        while True:
            try:
                stdout, stderr = process.communicate(timeout=0.25)
                break
            except subprocess.TimeoutExpired:
                pass
            if cancel_event is not None and cancel_event.is_set():
                raise NvidiaVSRError(cancellation_message)
            if time.monotonic() - started > timeout:
                raise NvidiaVSRError(timeout_message)
        return subprocess.CompletedProcess(
            command,
            process.returncode,
            stdout,
            stderr,
        )
    finally:
        if process.poll() is None:
            _terminate_process_tree(process, job_object)
        elif job_object is not None:
            job_object.close()


def _verify_runtime_import(
    runtime_root: Path,
    *,
    cancel_event: threading.Event | None,
) -> None:
    script = (
        "import importlib.metadata as m,json,os,sys;"
        "from pathlib import Path;"
        f"root=Path({str(runtime_root)!r});"
        "sys.path.insert(0,str(root));"
        "dirs={root,root/'nvvfx',"
        "*(p.parent for p in (root/'nvvfx').rglob('*.dll'))};"
        "handles=[os.add_dll_directory(str(p)) for p in dirs "
        "if hasattr(os,'add_dll_directory') and p.is_dir()];"
        "from nvvfx import VideoSuperRes;"
        "required=('HIGH','ULTRA','DENOISE_LOW','DENOISE_MEDIUM',"
        "'DENOISE_HIGH','DENOISE_ULTRA','DEBLUR_LOW','DEBLUR_MEDIUM',"
        "'DEBLUR_HIGH','DEBLUR_ULTRA','HIGHBITRATE_HIGH',"
        "'HIGHBITRATE_ULTRA');"
        "qualities={name:int(getattr(VideoSuperRes.QualityLevel,name)) "
        "for name in required};"
        "version=next((d.version for d in m.distributions(path=[root]) "
        "if (d.metadata.get('Name') or '').lower().replace('_','-')"
        "=='nvidia-vfx'),None);"
        "print('FRAMEMEND_RUNTIME '+json.dumps({'version':version,"
        "'api':VideoSuperRes.__name__,'qualities':qualities}))"
    )
    result = _run_cancelable(
        [sys.executable, "-I", "-c", script],
        timeout=300,
        cancel_event=cancel_event,
    )
    marker = next(
        (
            line.removeprefix("FRAMEMEND_RUNTIME ")
            for line in result.stdout.splitlines()
            if line.startswith("FRAMEMEND_RUNTIME ")
        ),
        None,
    )
    if result.returncode != 0 or marker is None:
        detail = (result.stderr or result.stdout).strip()
        raise NvidiaVSRError(
            "The installed NVIDIA VFX runtime could not be imported in an "
            f"isolated process: {detail or 'runtime import failed'}"
        )
    try:
        payload = json.loads(marker)
    except json.JSONDecodeError as exc:
        raise NvidiaVSRError(
            "The NVIDIA VFX runtime import check returned invalid data"
        ) from exc
    if payload.get("version") != NVIDIA_VFX_VERSION:
        raise NvidiaVSRError(
            "The installed NVIDIA VFX runtime reported an unexpected version"
        )


def _write_acceptance(runtime_root: Path) -> None:
    licenses_valid, license_reason = _verify_embedded_licenses(runtime_root)
    if not licenses_valid:
        raise NvidiaVSRError(
            "Cannot record NVIDIA terms acceptance: " + license_reason
        )
    payload = {
        **_acceptance_payload(),
        "accepted_at_utc": datetime.now(UTC).isoformat(),
    }
    marker = runtime_root / _ACCEPTANCE_FILENAME
    temporary = marker.with_suffix(".json.tmp")
    temporary.write_text(
        json.dumps(payload, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    os.replace(temporary, marker)


def _remove_runtime_path(path: Path) -> None:
    if not path.exists() and not path.is_symlink():
        return
    if path.is_dir() and not _is_reparse_path(path):
        shutil.rmtree(path)
    else:
        path.unlink()


def _promote_nvidia_vfx_runtime(staged: Path, destination: Path) -> None:
    """Atomically promote a verified sibling and restore the old one on error."""
    staged = _assert_safe_nvidia_private_path(staged)
    destination = _assert_safe_nvidia_private_path(destination)
    backup: Path | None = None
    if destination.exists() or destination.is_symlink():
        if not _is_app_owned_nvidia_vfx_runtime(destination):
            raise NvidiaVSRError(
                "Refusing to replace an unrecognized NVIDIA VFX runtime tree: "
                f"{destination}"
            )
        backup = destination.parent / (
            f"{_RUNTIME_BACKUP_PREFIX}{uuid4().hex[:10]}"
        )
        os.replace(destination, backup)
    try:
        os.replace(staged, destination)
    except OSError as promotion_error:
        if backup is not None:
            try:
                os.replace(backup, destination)
            except OSError as rollback_error:
                raise NvidiaVSRError(
                    "Could not promote the verified NVIDIA VFX runtime and "
                    "could not restore the previous runtime: "
                    f"{rollback_error}"
                ) from promotion_error
        raise
    if backup is not None:
        try:
            _remove_runtime_path(backup)
        except OSError as exc:
            logger.warning(
                "The previous NVIDIA VFX runtime could not be removed from {}: {}",
                backup,
                exc,
            )


def prepare_nvidia_vfx_runtime(
    *,
    accept_terms: bool,
    progress_callback: NvidiaVFXProgressCallback | None = None,
    cancel_event: threading.Event | None = None,
) -> NvidiaVFXRuntimeStatus:
    """Download, verify, and privately install the pinned NVIDIA runtime."""
    if not accept_terms:
        raise NvidiaVSRError(
            "NVIDIA VFX is proprietary. Accept the linked NVIDIA Software "
            "License Agreement, AI Product Terms, and Open Model License "
            "before downloading or using this optional runtime."
        )
    if sys.platform != "win32" or platform.machine().casefold() not in {
        "amd64",
        "x86_64",
    }:
        raise NvidiaVSRError(
            "The pinned NVIDIA VFX runtime supports 64-bit Windows only"
        )
    if sys.implementation.name != "cpython" or sys.version_info < (3, 12):
        raise NvidiaVSRError(
            "The pinned NVIDIA VFX runtime requires CPython 3.12 or newer"
        )
    if cancel_event is not None and cancel_event.is_set():
        raise NvidiaVSRError("NVIDIA VFX runtime setup was stopped")

    _assert_safe_nvidia_private_path(_RUNTIME_ROOT)
    current = inspect_nvidia_vfx_runtime()
    if current.runtime_root.exists() and not _is_app_owned_nvidia_vfx_runtime(
        current.runtime_root
    ):
        raise NvidiaVSRError(
            "Refusing to replace an unrecognized NVIDIA VFX runtime tree: "
            f"{current.runtime_root}"
        )
    identity_current = _runtime_identity_is_current(
        _read_runtime_identity(current.runtime_root)
    )
    licenses_valid, _ = _verify_embedded_licenses(current.runtime_root)
    if (
        current.installed_version == NVIDIA_VFX_VERSION
        and identity_current
        and licenses_valid
    ):
        _verify_runtime_import(
            current.runtime_root,
            cancel_event=cancel_event,
        )
        _write_acceptance(current.runtime_root)
        return inspect_nvidia_vfx_runtime()

    wheel = _download_wheel(
        progress_callback=progress_callback,
        cancel_event=cancel_event,
    )
    runtime_parent = current.runtime_root.parent
    runtime_parent.mkdir(parents=True, exist_ok=True)
    temporary = runtime_parent / (
        f"{_RUNTIME_INSTALL_PREFIX}{uuid4().hex[:10]}"
    )
    temporary.mkdir()
    try:
        _emit_progress(
            progress_callback,
            "runtime_install_start",
            version=NVIDIA_VFX_VERSION,
        )
        result = _run_cancelable(
            [
                sys.executable,
                "-m",
                "pip",
                "--isolated",
                "install",
                "--disable-pip-version-check",
                "--no-deps",
                "--no-input",
                "--target",
                str(temporary),
                str(wheel),
            ],
            timeout=_INSTALL_TIMEOUT_SECONDS,
            cancel_event=cancel_event,
        )
        if result.returncode != 0:
            detail = (result.stderr or result.stdout).strip()
            raise NvidiaVSRError(
                "Could not install the pinned NVIDIA VFX runtime: "
                f"{detail or 'pip failed'}"
            )
        if _installed_version(temporary) != NVIDIA_VFX_VERSION:
            raise NvidiaVSRError(
                "The NVIDIA VFX private install has an unexpected version"
            )
        _verify_runtime_import(temporary, cancel_event=cancel_event)
        _write_runtime_identity(temporary)
        _write_acceptance(temporary)
        _promote_nvidia_vfx_runtime(temporary, current.runtime_root)
        _emit_progress(
            progress_callback,
            "runtime_install_complete",
            version=NVIDIA_VFX_VERSION,
            runtime_root=str(current.runtime_root),
        )
    except Exception:
        with suppress(OSError):
            shutil.rmtree(temporary)
        raise
    return inspect_nvidia_vfx_runtime()


def _validate_source(
    source: VideoProbe,
    job: NvidiaVFXJob,
) -> tuple[int, int, bool, str | None]:
    if source.probable_vfr:
        raise NvidiaVSRError(
            f"{job.input_path.name} appears to use variable frame rate; "
            "NVIDIA VSR currently preserves CFR inputs only"
        )
    if not source.is_sdr_8bit:
        raise NvidiaVSRError(
            f"{job.input_path.name} is HDR or higher than 8-bit. This first "
            "NVIDIA VSR integration accepts SDR 8-bit input only."
        )
    if source.has_rotation:
        raise NvidiaVSRError(
            f"{job.input_path.name} uses rotation/display-matrix metadata. "
            "This first NVIDIA VSR integration accepts unrotated video only."
        )
    if not source.has_square_pixels:
        raise NvidiaVSRError(
            f"{job.input_path.name} uses non-square pixels "
            f"({source.sample_aspect_ratio}). This first NVIDIA VSR "
            "integration accepts square-pixel video only."
        )
    denoise_strength = _normalize_cleanup_strength(
        job.denoise_strength,
        effect="denoise",
    )
    deblur_strength = _normalize_cleanup_strength(
        job.deblur_strength,
        effect="deblur",
    )
    if not isinstance(job.upscale_enabled, bool):
        raise NvidiaVSRError("NVIDIA upscale_enabled must be true or false")
    cleanup_enabled = (
        denoise_strength is not None or deblur_strength is not None
    )
    if not cleanup_enabled and not job.upscale_enabled:
        raise NvidiaVSRError(
            "Enable NVIDIA denoise, deblur, upscaling, or a combination "
            "before processing"
        )
    effective_upscale = job.upscale_enabled
    warning: str | None = None
    if effective_upscale:
        output_width, output_height, _ = target_dimensions(source, job.target)
        if output_width <= source.width and output_height <= source.height:
            if not cleanup_enabled:
                raise NvidiaVSRError(
                    f"{job.input_path.name} is already "
                    f"{source.width}x{source.height}; target {job.target!r} "
                    "will not downscale or rewrite it"
                )
            effective_upscale = False
            output_width, output_height = source.width, source.height
            warning = (
                f"{job.input_path.name} is already {source.width}x"
                f"{source.height}; target {job.target!r} does not enlarge it, "
                "so NVIDIA cleanup will run at native resolution without "
                "upscaling"
            )
    else:
        output_width, output_height = source.width, source.height
    _resolve_codec(job.codec, output_width, output_height)
    return output_width, output_height, effective_upscale, warning


def _validate_processed_video(
    source: VideoProbe,
    stage_path: Path,
    worker_frames: int,
    expected_width: int,
    expected_height: int,
    *,
    expected_codec: str | None = None,
    cancel_event: threading.Event | None = None,
) -> VideoProbe:
    stage = probe_video(
        stage_path,
        count_frames=True,
        cancel_event=cancel_event,
    )
    if stage.audio_streams:
        raise NvidiaVSRError(
            "The NVIDIA staging video unexpectedly contains audio"
        )
    if stage.probable_vfr:
        raise NvidiaVSRError("NVIDIA processing produced variable-rate timing")
    if stage.has_rotation or not stage.has_square_pixels:
        raise NvidiaVSRError(
            "NVIDIA processing produced unexpected display geometry metadata"
        )
    if (stage.width, stage.height) != (expected_width, expected_height):
        raise NvidiaVSRError(
            "NVIDIA processing returned unexpected dimensions "
            f"{stage.width}x{stage.height}; expected "
            f"{expected_width}x{expected_height}"
        )
    normalized_stage_codec = stage.codec_name.strip().casefold()
    if expected_codec == "h264" and normalized_stage_codec not in {
        "h264",
        "avc",
    }:
        raise NvidiaVSRError(
            "NVIDIA processing did not produce the requested H.264 stream"
        )
    if expected_codec == "hevc" and normalized_stage_codec not in {
        "hevc",
        "h265",
    }:
        raise NvidiaVSRError(
            "NVIDIA processing did not produce the requested HEVC stream"
        )
    if stage.frames is not None and stage.frames != worker_frames:
        raise NvidiaVSRError(
            f"NVIDIA processing reported {worker_frames} frames but FFprobe found "
            f"{stage.frames}"
        )
    if source.frames is not None and worker_frames != source.frames:
        raise NvidiaVSRError(
            f"NVIDIA processing returned {worker_frames} frames; "
            f"expected {source.frames}"
        )
    fps_tolerance = max(0.001, source.fps * 0.00001)
    if abs(stage.fps - source.fps) > fps_tolerance:
        raise NvidiaVSRError(
            f"NVIDIA processing changed frame rate from {source.fps:.6f} to "
            f"{stage.fps:.6f}"
        )
    source_duration = (
        source.frames / source.fps
        if source.frames is not None
        else source.duration
    )
    stage_duration = (
        stage.frames / stage.fps
        if stage.frames is not None
        else stage.duration
    )
    duration_tolerance = max(0.05, 1.5 / source.fps)
    if abs(stage_duration - source_duration) > duration_tolerance:
        raise NvidiaVSRError(
            "NVIDIA processing changed duration by more than "
            f"{duration_tolerance:.3f}s"
        )
    source_aspect = source.width / source.height
    stage_aspect = stage.width / stage.height
    if abs(stage_aspect - source_aspect) / source_aspect > 0.005:
        raise NvidiaVSRError("NVIDIA processing changed display aspect ratio")
    if stage.width / source.width > 4.01 or stage.height / source.height > 4.01:
        raise NvidiaVSRError("NVIDIA processing exceeded the supported 4x scale")
    if _effective_color_range(stage) != _effective_color_range(source):
        raise NvidiaVSRError("NVIDIA processing changed the source color range")
    if _effective_color_matrix(stage) != _effective_color_matrix(source):
        raise NvidiaVSRError("NVIDIA processing changed the source color matrix")
    source_chroma = source.chroma_location.strip().casefold()
    stage_chroma = stage.chroma_location.strip().casefold()
    if source_chroma and stage_chroma != source_chroma:
        raise NvidiaVSRError(
            "NVIDIA processing changed the source chroma location"
        )
    return stage


# Backward-compatible private alias used by existing downstream tests/tools.
_validate_upscaled_video = _validate_processed_video


def _promote_video_only(
    stage_path: Path,
    final_path: Path,
    *,
    cancel_event: threading.Event | None = None,
) -> None:
    stage_path = Path(stage_path)
    final_path = Path(final_path)
    if stage_path.suffix.casefold() == final_path.suffix.casefold():
        stage_path.replace(final_path)
        return
    remux_path = _reserve_staging_path(
        final_path,
        "nvidia-vsr-recovery",
        final_path.suffix,
    )
    command = [
        get_ffmpeg_executable(),
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(stage_path),
        "-map",
        "0:v:0",
        "-map_metadata",
        "0",
        "-c:v",
        "copy",
    ]
    if final_path.suffix.casefold() in {".mp4", ".mov"}:
        command.extend(["-movflags", "+faststart"])
    command.append(str(remux_path))
    try:
        result = _run_cancelable(
            command,
            timeout=_RECOVERY_REMUX_TIMEOUT_SECONDS,
            cancel_event=cancel_event,
            cancellation_message="NVIDIA VSR post-process was stopped",
            timeout_message="Video-only recovery remux timed out",
        )
    except NvidiaVSRError:
        with suppress(OSError):
            remux_path.unlink()
        raise
    if result.returncode != 0:
        error = result.stderr.strip()
        with suppress(OSError):
            remux_path.unlink()
        raise NvidiaVSRError(
            "Video-only recovery could not create the requested container: "
            f"{error or 'FFmpeg remux failed'}"
        )
    remux_path.replace(final_path)
    with suppress(OSError):
        stage_path.unlink()


def _promote_with_source_streams(
    source_path: Path,
    stage_path: Path,
    final_path: Path,
    *,
    cancel_event: threading.Event | None = None,
) -> str | None:
    try:
        return FrameMend.merge_audio_track(
            source_path,
            stage_path,
            final_path,
            cancel_event=cancel_event,
        )
    except AudioMergeError as exc:
        recovery_path = Path(exc.recovery_path)
        _promote_video_only(
            recovery_path,
            final_path,
            cancel_event=cancel_event,
        )
        return "Audio or ancillary streams could not be preserved"


def _validate_final_video(
    source: VideoProbe,
    stage: VideoProbe,
    final_path: Path,
    *,
    cancel_event: threading.Event | None = None,
) -> str | None:
    final = probe_video(
        final_path,
        count_frames=True,
        cancel_event=cancel_event,
    )
    fps_tolerance = max(0.001, stage.fps * 0.00001)
    if (final.width, final.height) != (stage.width, stage.height):
        raise NvidiaVSRError("Final mux changed the processed dimensions")
    if abs(final.fps - stage.fps) > fps_tolerance:
        raise NvidiaVSRError("Final mux changed the processed frame rate")
    if (
        _effective_color_range(final) != _effective_color_range(stage)
        or _effective_color_matrix(final) != _effective_color_matrix(stage)
    ):
        raise NvidiaVSRError("Final mux changed the processed color signaling")
    if (
        stage.codec_name
        and final.codec_name
        and stage.codec_name.casefold() != final.codec_name.casefold()
    ):
        raise NvidiaVSRError("Final mux changed the processed video codec")
    source_chroma = source.chroma_location.strip().casefold()
    stage_chroma = stage.chroma_location.strip().casefold()
    final_chroma = final.chroma_location.strip().casefold()
    expected_chroma = stage_chroma or source_chroma
    if expected_chroma and final_chroma != expected_chroma:
        raise NvidiaVSRError(
            "Final mux changed the processed video chroma location"
        )
    if (
        stage.frames is not None
        and final.frames is not None
        and final.frames != stage.frames
    ):
        raise NvidiaVSRError("Final mux changed the processed frame count")
    stage_duration = (
        stage.frames / stage.fps
        if stage.frames is not None
        else stage.duration
    )
    final_duration = (
        final.frames / final.fps
        if final.frames is not None
        else final.duration
    )
    duration_tolerance = max(0.05, 1.5 / stage.fps)
    if abs(final_duration - stage_duration) > duration_tolerance:
        raise NvidiaVSRError("Final mux changed the processed video duration")

    warnings: list[str] = []
    if final.audio_streams < source.audio_streams:
        warnings.append("one or more source audio streams were omitted")
    if final.ancillary_streams < source.ancillary_streams:
        warnings.append("one or more ancillary source streams were omitted")
    return "; ".join(warnings) if warnings else None


def _worker_environment(runtime_root: Path) -> dict[str, str]:
    environment = os.environ.copy()
    environment["PYTHONUNBUFFERED"] = "1"
    environment["PYTHONUTF8"] = "1"
    environment["PYTHONIOENCODING"] = "utf-8"
    environment.setdefault(
        "PYTORCH_CUDA_ALLOC_CONF",
        "backend:cudaMallocAsync",
    )
    environment["PATH"] = (
        str(FFMPEG_DIR_PATH.resolve())
        + os.pathsep
        + environment.get("PATH", "")
    )
    # The worker also receives an explicit path argument; this ensures native
    # dependency lookup sees the private runtime from process start.
    environment["FRAMEMEND_NVIDIA_VFX_RUNTIME"] = str(runtime_root)
    return environment


def _run_nvidia_vfx_batch_impl(
    jobs: Sequence[NvidiaVFXJob],
    *,
    event_callback: NvidiaVFXEventCallback | None = None,
    cancel_event: threading.Event | None = None,
) -> Iterator[NvidiaVFXOutcome]:
    if not jobs:
        return
    if cancel_event is not None and cancel_event.is_set():
        raise NvidiaVSRError("NVIDIA VSR post-process was stopped")
    runtime = inspect_nvidia_vfx_runtime()
    if not runtime.ready:
        raise NvidiaVSRError(runtime.reason)
    worker_script = (
        ROOT / "scripts" / "portable" / "nvidia_vsr_worker.py"
    )
    if not worker_script.is_file():
        raise NvidiaVSRError(f"NVIDIA VSR worker is missing: {worker_script}")

    prepared: list[_PreparedNvidiaJob] = []
    preparation_failures: list[NvidiaVFXOutcome] = []
    for job in jobs:
        try:
            if job.input_path.resolve() == job.output_path.resolve():
                raise NvidiaVSRError(
                    "NVIDIA VFX output must be separate from the input"
                )
            quality = _normalize_quality(job.quality)
            denoise_strength = _normalize_cleanup_strength(
                job.denoise_strength,
                effect="denoise",
            )
            deblur_strength = _normalize_cleanup_strength(
                job.deblur_strength,
                effect="deblur",
            )
            source = probe_video(
                job.input_path,
                count_frames=True,
                cancel_event=cancel_event,
            )
            (
                output_width,
                output_height,
                effective_upscale,
                preparation_warning,
            ) = _validate_source(source, job)
            codec = _resolve_codec(
                job.codec,
                output_width,
                output_height,
            )
            stage_path = _reserve_staging_path(
                job.output_path,
                "nvidia-vsr",
                ".mp4",
            )
            prepared.append(
                _PreparedNvidiaJob(
                    job=job,
                    source=source,
                    stage_path=stage_path,
                    output_width=output_width,
                    output_height=output_height,
                    quality=quality,
                    denoise_strength=denoise_strength,
                    deblur_strength=deblur_strength,
                    upscale_enabled=effective_upscale,
                    codec=codec,
                    warning=preparation_warning,
                )
            )
        except Exception as exc:  # noqa: BLE001 - one bad item must not stop batch
            preparation_failures.append(
                NvidiaVFXOutcome(job=job, error=str(exc))
            )
    if not prepared:
        yield from preparation_failures
        return

    manifest_path = prepared[0].job.output_path.parent / (
        f"{_WORKER_MANIFEST_PREFIX}{uuid4().hex[:10]}.json"
    )
    manifest_temp = manifest_path.with_suffix(".json.tmp")
    try:
        manifest = {
            "schema": 3,
            "jobs": [
                {
                    "token": item.job.token,
                    "input": str(item.job.input_path.resolve()),
                    "output": str(item.stage_path.resolve()),
                    "width": item.source.width,
                    "height": item.source.height,
                    "output_width": item.output_width,
                    "output_height": item.output_height,
                    "fps": item.source.fps,
                    "frames": item.source.frames,
                    "quality": item.quality,
                    "denoise_strength": item.denoise_strength,
                    "deblur_strength": item.deblur_strength,
                    "upscale_enabled": item.upscale_enabled,
                    "codec": item.codec,
                    "color_transfer": item.source.color_transfer,
                    "color_primaries": item.source.color_primaries,
                    "color_space": item.source.color_space,
                    "color_range": item.source.color_range,
                    "chroma_location": item.source.chroma_location,
                    "conversion_matrix": _effective_color_matrix(item.source),
                    "conversion_range": _effective_color_range(item.source),
                }
                for item in prepared
            ],
        }
        manifest_temp.write_text(
            json.dumps(manifest, indent=2),
            encoding="utf-8",
        )
        os.replace(manifest_temp, manifest_path)
    except Exception:
        with suppress(OSError):
            manifest_temp.unlink(missing_ok=True)
        with suppress(OSError):
            manifest_path.unlink(missing_ok=True)
        for item in prepared:
            with suppress(OSError):
                item.stage_path.unlink()
        raise

    command = [
        sys.executable,
        "-u",
        str(worker_script.resolve()),
        "--runtime-root",
        str(runtime.runtime_root),
        "--manifest",
        str(manifest_path),
        "--ffmpeg",
        get_ffmpeg_executable(),
    ]
    creation_flags = 0
    if os.name == "nt":
        creation_flags = (
            getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            | getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )
    process: subprocess.Popen[str] | None = None
    job_object: _WindowsKillJob | None = None
    stages = {
        item.job.token: item
        for item in prepared
    }
    handled: set[str] = set()
    output_tail: deque[str] = deque(maxlen=40)

    try:
        yield from preparation_failures
        if cancel_event is not None and cancel_event.is_set():
            raise NvidiaVSRError("NVIDIA VSR post-process was stopped")
        process = subprocess.Popen(
            command,
            cwd=ROOT,
            env=_worker_environment(runtime.runtime_root),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            shell=False,
            creationflags=creation_flags,
        )
        if os.name == "nt":
            try:
                job_object = _WindowsKillJob(process)
            except OSError as exc:
                logger.warning(
                    "Could not attach NVIDIA VSR worker to a Windows Job "
                    "Object; using explicit process-tree cleanup: {}",
                    exc,
                )

        event_queue: queue.Queue[str | None] = queue.Queue()
        log_queue: queue.Queue[str | None] = queue.Queue()

        def read_events() -> None:
            assert process is not None and process.stdout is not None
            try:
                for line in process.stdout:
                    event_queue.put(line)
            finally:
                event_queue.put(None)

        def read_logs() -> None:
            assert process is not None and process.stderr is not None
            try:
                for line in process.stderr:
                    log_queue.put(line)
            finally:
                log_queue.put(None)

        event_reader = threading.Thread(
            target=read_events,
            name="framemend-nvidia-vfx-event-reader",
            daemon=True,
        )
        log_reader = threading.Thread(
            target=read_logs,
            name="framemend-nvidia-vfx-log-reader",
            daemon=True,
        )
        event_reader.start()
        log_reader.start()

        stream_ended = False
        log_stream_ended = False
        fatal_error: str | None = None
        worker_started = time.monotonic()
        last_worker_liveness = worker_started
        last_worker_progress = worker_started
        progress_frames: dict[str, int] = {}
        started_tokens: set[str] = set()
        worker_ready = False
        allowed_events = {
            "ready",
            "item_start",
            "progress",
            "heartbeat",
            "item_complete",
            "item_failed",
            "fatal",
            "finished",
            "cancelled",
        }
        while not stream_ended:
            now = time.monotonic()
            if (
                now - last_worker_liveness
                > _WORKER_SILENCE_TIMEOUT_SECONDS
            ):
                raise NvidiaVSRError(
                    "NVIDIA VSR worker produced no event or heartbeat "
                    f"for {_WORKER_SILENCE_TIMEOUT_SECONDS // 60} minutes"
                )
            if (
                now - last_worker_progress
                > _WORKER_NO_PROGRESS_TIMEOUT_SECONDS
            ):
                raise NvidiaVSRError(
                    "NVIDIA VSR worker made no processing progress "
                    f"for {_WORKER_NO_PROGRESS_TIMEOUT_SECONDS // 60} minutes"
                )
            while not log_stream_ended:
                try:
                    log_line = log_queue.get_nowait()
                except queue.Empty:
                    break
                if log_line is None:
                    log_stream_ended = True
                    break
                retained_log_line = log_line.rstrip()
                output_tail.append(retained_log_line)
                if retained_log_line:
                    logger.debug(
                        "[NVIDIA VSR worker] {}",
                        retained_log_line,
                    )
            if cancel_event is not None and cancel_event.is_set():
                raise NvidiaVSRError("NVIDIA VSR post-process was stopped")
            try:
                line = event_queue.get(timeout=0.25)
            except queue.Empty:
                if process.poll() is not None and not event_reader.is_alive():
                    break
                continue
            if line is None:
                stream_ended = True
                continue
            if not line.startswith(_EVENT_PREFIX):
                raise NvidiaVSRError(
                    "NVIDIA VSR worker sent an invalid event record"
                )
            try:
                event = json.loads(line[len(_EVENT_PREFIX) :])
            except json.JSONDecodeError as exc:
                raise NvidiaVSRError(
                    "NVIDIA VSR worker sent malformed event data"
                ) from exc
            if (
                not isinstance(event, dict)
                or not isinstance(event.get("event"), str)
                or event["event"] not in allowed_events
            ):
                raise NvidiaVSRError(
                    "NVIDIA VSR worker sent an invalid event payload"
                )
            event_received_at = time.monotonic()
            last_worker_liveness = event_received_at
            if event_callback is not None:
                event_callback(event)
            event_name = event["event"]
            token = str(event.get("token", ""))
            if event_name == "ready" and not worker_ready:
                worker_ready = True
                last_worker_progress = event_received_at
            elif (
                token in stages
                and token not in handled
                and event_name == "item_start"
                and token not in started_tokens
            ):
                started_tokens.add(token)
                last_worker_progress = event_received_at
            elif (
                token in stages
                and token not in handled
                and event_name in {"item_complete", "item_failed"}
            ):
                last_worker_progress = event_received_at
            elif (
                token in stages
                and token not in handled
                and event_name == "progress"
            ):
                try:
                    frame = int(event.get("frame", -1))
                except (TypeError, ValueError):
                    frame = -1
                if frame > progress_frames.get(token, -1):
                    progress_frames[token] = frame
                    last_worker_progress = event_received_at
            if event_name == "fatal":
                fatal_error = str(
                    event.get("error") or "NVIDIA VSR worker failed"
                )
                continue
            if token not in stages or token in handled:
                continue
            item = stages[token]
            job = item.job
            source = item.source
            stage_path = item.stage_path
            if event_name == "item_failed":
                handled.add(token)
                with suppress(OSError):
                    stage_path.unlink()
                yield NvidiaVFXOutcome(
                    job=job,
                    error=str(
                        event.get("error") or "NVIDIA VSR item failed"
                    ),
                )
                continue
            if event_name != "item_complete":
                continue

            handled.add(token)
            try:
                worker_frames = int(event["frames"])
                validation_started = time.perf_counter()
                stage = _validate_processed_video(
                    source,
                    stage_path,
                    worker_frames,
                    item.output_width,
                    item.output_height,
                    expected_codec=item.codec,
                    cancel_event=cancel_event,
                )
                validation_seconds = time.perf_counter() - validation_started
                remux_started = time.perf_counter()
                remux_warning = _promote_with_source_streams(
                    job.input_path,
                    stage_path,
                    job.output_path,
                    cancel_event=cancel_event,
                )
                remux_seconds = time.perf_counter() - remux_started
                final_validation_started = time.perf_counter()
                validation_warning = _validate_final_video(
                    source,
                    stage,
                    job.output_path,
                    cancel_event=cancel_event,
                )
                final_validation_seconds = (
                    time.perf_counter() - final_validation_started
                )
                warning = "; ".join(
                    message
                    for message in (
                        item.warning,
                        remux_warning,
                        validation_warning,
                    )
                    if message
                ) or None
                worker_timings = event.get("timings", {})
                if not isinstance(worker_timings, dict):
                    worker_timings = {}
                finalized_timings = {
                    **worker_timings,
                    "validation_seconds": round(
                        validation_seconds + final_validation_seconds,
                        6,
                    ),
                    "remux_seconds": round(remux_seconds, 6),
                }
                try:
                    worker_total = float(
                        worker_timings.get("total_seconds", 0.0)
                    )
                except (TypeError, ValueError):
                    worker_total = 0.0
                finalized_timings["total_seconds"] = round(
                    worker_total
                    + validation_seconds
                    + remux_seconds
                    + final_validation_seconds,
                    6,
                )
                logger.info(
                    "NVIDIA processing metrics: input={} codec={} "
                    "encoder={} timings={} gpu={}",
                    job.input_path.name,
                    event.get("codec", item.codec),
                    event.get("encoder", "unknown"),
                    finalized_timings,
                    event.get("gpu", {}),
                )
                if event_callback is not None:
                    event_callback(
                        {
                            "event": "item_finalized",
                            "token": token,
                            "codec": event.get("codec", item.codec),
                            "validation_seconds": round(
                                validation_seconds
                                + final_validation_seconds,
                                4,
                            ),
                            "remux_seconds": round(remux_seconds, 4),
                            "worker_timings": worker_timings,
                            "timings": finalized_timings,
                            "gpu": event.get("gpu", {}),
                        }
                    )
                yield NvidiaVFXOutcome(
                    job=job,
                    output_path=job.output_path,
                    warning=warning,
                )
            except Exception as exc:  # noqa: BLE001 - report validation per item
                with suppress(OSError):
                    stage_path.unlink()
                with suppress(OSError):
                    job.output_path.unlink()
                yield NvidiaVFXOutcome(job=job, error=str(exc))

        return_code = process.wait(timeout=30)
        event_reader.join(timeout=1)
        log_reader.join(timeout=1)
        while True:
            try:
                log_line = log_queue.get_nowait()
            except queue.Empty:
                break
            if log_line is not None:
                retained_log_line = log_line.rstrip()
                output_tail.append(retained_log_line)
                if retained_log_line:
                    logger.debug(
                        "[NVIDIA VSR worker] {}",
                        retained_log_line,
                    )
        if return_code != 0 and fatal_error is None:
            fatal_error = f"NVIDIA VSR worker exited with code {return_code}"
        if fatal_error is not None and output_tail:
            fatal_error += f" (last output: {output_tail[-1]})"
        for token, item in stages.items():
            if token in handled:
                continue
            with suppress(OSError):
                item.stage_path.unlink()
            yield NvidiaVFXOutcome(
                job=item.job,
                error=(
                    fatal_error
                    or "NVIDIA VSR worker ended before this item"
                ),
            )
    finally:
        if process is not None:
            _terminate_process_tree(process, job_object)
        with suppress(OSError):
            manifest_path.unlink(missing_ok=True)
        with suppress(OSError):
            manifest_temp.unlink(missing_ok=True)
        for item in prepared:
            with suppress(OSError):
                item.stage_path.unlink()


def run_nvidia_vfx_batch(
    jobs: Sequence[NvidiaVFXJob],
    *,
    event_callback: NvidiaVFXEventCallback | None = None,
    cancel_event: threading.Event | None = None,
) -> Iterator[NvidiaVFXOutcome]:
    """Run a private worker and convert batch failures into per-item outcomes."""
    handled: set[str] = set()
    try:
        for outcome in _run_nvidia_vfx_batch_impl(
            jobs,
            event_callback=event_callback,
            cancel_event=cancel_event,
        ):
            handled.add(outcome.job.token)
            yield outcome
    except Exception as exc:  # noqa: BLE001 - convert controller fault per item
        for job in jobs:
            if job.token not in handled:
                yield NvidiaVFXOutcome(job=job, error=str(exc))
