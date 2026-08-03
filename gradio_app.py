# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
"""Local web interface for FrameMend Portable."""

from __future__ import annotations

import gc
import hashlib
import os
import re
import tempfile
import threading
from collections.abc import Callable, Iterable, Sequence
from contextlib import suppress
from datetime import datetime
from pathlib import Path
from time import monotonic
from typing import TYPE_CHECKING
from uuid import uuid4

import gradio as gr
import gradio.routes as gradio_routes
import torch
from gradio_client import utils as gradio_client_utils
from loguru import logger

from sorawm.batch_recovery import (
    BATCH_STATE_FILENAME,
    fingerprint_matches,
    item_needs_work,
    list_recoverable_batches,
    load_batch_state,
    mark_abandoned,
    new_batch_state,
    revalidate_for_resume,
    set_stage_state,
    source_fingerprint,
    write_batch_state,
)
from sorawm.configs import GRADIO_OUTPUT_DIR
from sorawm.core import AudioMergeError, SoraWM
from sorawm.diagnostics import record_run_event, set_run_activity
from sorawm.schemas import (
    CleanerType,
    MaskCoverage,
    NvidiaCleanupMode,
    NvidiaCleanupStrength,
    NvidiaCodec,
    NvidiaVSRQuality,
    NvidiaVSRTarget,
    OutputQuality,
    PostProcess,
)
from sorawm.utils.devices_utils import (
    get_detection_batch_size,
    get_device,
    get_device_summary,
    get_inpaint_batch_size,
    is_bf16_supported,
)
from sorawm.utils.ffmpeg_utils import is_encoder_usable, nvenc_requested
from sorawm.web_i18n import (
    DEFAULT_LANGUAGE,
    LANGUAGE_CHOICES,
    normalize_language,
    tr,
)

if TYPE_CHECKING:
    from sorawm.nvidia_vsr import NvidiaVSRJob, NvidiaVSROutcome

VIDEO_FILE_TYPES = [".mp4", ".mov", ".avi", ".mkv"]
_INVALID_WINDOWS_FILENAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_WINDOWS_UPLOAD_PATH_BUDGET = 240
_WINDOWS_OUTPUT_PATH_BUDGET = 240
_GRADIO_UPLOAD_HASH_LENGTH = 64
_OUTPUT_NAME_HASH_LENGTH = 10
_ORIGINAL_GRADIO_FILENAME_SANITIZER = (
    gradio_client_utils.strip_invalid_filename_characters
)
_CUDA_REQUIRED_CLEANERS = frozenset(
    {
        CleanerType.E2FGVI_HQ,
        CleanerType.PROPAINTER,
        CleanerType.DIFFUERASER,
    }
)
_CLEANER_NAMES = {
    CleanerType.LAMA: "LaMa",
    CleanerType.E2FGVI_HQ: "E2FGVI-HQ",
    CleanerType.PROPAINTER: "ProPainter",
    CleanerType.DIFFUERASER: "DiffuEraser",
}
_OPTIONAL_MODEL_PACK_NAMES = {
    CleanerType.PROPAINTER: "propainter",
    CleanerType.DIFFUERASER: "diffueraser",
}
_POSTPROCESS_NAMES = {
    PostProcess.NONE: "None",
    PostProcess.NVIDIA_VSR: "NVIDIA VFX VSR",
}
_BATCH_CANCEL_EVENT = threading.Event()
_RECOVERY_MANIFEST_NAME = BATCH_STATE_FILENAME


class _NvidiaVSRConsoleReporter:
    """Emit concise, trustworthy lifecycle records for the hidden VSR worker."""

    def __init__(
        self,
        jobs: Sequence[NvidiaVSRJob],
        output_folder: Path,
        *,
        clock: Callable[[], float] = monotonic,
        emit: Callable[[str], None] | None = None,
    ):
        self._jobs = {job.token: job for job in jobs}
        self._positions = {
            job.token: (index, len(jobs))
            for index, job in enumerate(jobs, start=1)
        }
        self._output_folder = output_folder
        self._clock = clock
        self._emit_line = emit or (lambda line: logger.info("{}", line))
        self._phase_started: float | None = None
        self._item_started: dict[str, float] = {}
        self._metadata: dict[str, dict[str, object]] = {}
        self._heartbeat_minutes: dict[str, int] = {}
        self._reported_outcomes: set[str] = set()
        self._completed = 0
        self._failed = 0

    @staticmethod
    def _one_line(value: object) -> str:
        return " ".join(str(value).splitlines()).strip().replace('"', "'")

    @staticmethod
    def _elapsed(seconds: float | None) -> str:
        if seconds is None:
            return "n/a"
        whole_seconds = max(0, int(seconds))
        hours, remainder = divmod(whole_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        if hours:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
        return f"{minutes:02d}:{seconds:02d}"

    @staticmethod
    def _geometry(metadata: dict[str, object]) -> str:
        try:
            return (
                f"{int(metadata['input_width'])}x"
                f"{int(metadata['input_height'])} -> "
                f"{int(metadata['output_width'])}x"
                f"{int(metadata['output_height'])}"
            )
        except (KeyError, OverflowError, TypeError, ValueError):
            return "size=n/a"

    @staticmethod
    def _output_geometry(metadata: dict[str, object]) -> str:
        try:
            return (
                f"{int(metadata['output_width'])}x"
                f"{int(metadata['output_height'])}"
            )
        except (KeyError, OverflowError, TypeError, ValueError):
            return "n/a"

    def _emit(self, line: str) -> None:
        try:
            self._emit_line(line)
        except Exception as exc:  # noqa: BLE001 - logging cannot break a batch
            logger.debug("NVIDIA VSR console reporter failed: {}", exc)

    def start(self) -> None:
        self._phase_started = self._clock()
        jobs = list(self._jobs.values())
        if not jobs:
            return
        first = jobs[0]
        self._emit(
            "[NVIDIA VSR] START"
            f" | items={len(jobs)}"
            f" | target={self._one_line(first.target)}"
            f" | quality={self._one_line(first.quality)}"
            f' | output="{self._one_line(self._output_folder)}"'
        )

    def handle_event(self, event: dict[str, object]) -> None:
        event_name = str(event.get("event") or "")
        if event_name == "ready":
            try:
                total = int(event.get("total", len(self._jobs)))
            except (OverflowError, TypeError, ValueError):
                total = len(self._jobs)
            self._emit(
                "[NVIDIA VSR] READY"
                f" | items={total}"
                f" | encoder={self._one_line(event.get('encoder', 'n/a'))}"
                f" | derivative={self._one_line(event.get('derivative', 'lossy'))}"
            )
            return

        token = str(event.get("token") or "")
        job = self._jobs.get(token)
        if job is None:
            return
        if event_name == "item_start":
            if token in self._item_started:
                return
            metadata = self._metadata.setdefault(token, {})
            metadata.update(event)
            self._item_started[token] = self._clock()
            index, total = self._positions[token]
            self._emit(
                f"[NVIDIA VSR] [{index}/{total}] START"
                f' | input="{self._one_line(job.input_path.name)}"'
                f" | {self._geometry(metadata)}"
                f" | target={self._one_line(job.target)}"
                f" | quality={self._one_line(job.quality)}"
            )
            return
        if event_name == "item_complete":
            metadata = self._metadata.setdefault(token, {})
            metadata.update(event)
            return
        if event_name != "heartbeat":
            return

        try:
            elapsed_seconds = max(0, int(event.get("elapsed_seconds", 0)))
        except (OverflowError, TypeError, ValueError):
            return
        elapsed_minutes = elapsed_seconds // 60
        if (
            elapsed_minutes < 1
            or self._heartbeat_minutes.get(token) == elapsed_minutes
        ):
            return
        self._heartbeat_minutes[token] = elapsed_minutes
        index, total = self._positions[token]
        self._emit(
            f"[NVIDIA VSR] [{index}/{total}] ACTIVE"
            f' | input="{self._one_line(job.input_path.name)}"'
            f" | elapsed={self._elapsed(elapsed_seconds)}"
        )

    def report_outcome(self, outcome: NvidiaVSROutcome) -> None:
        token = outcome.job.token
        if token not in self._jobs:
            self._emit(
                "[NVIDIA VSR] IGNORED"
                f" | token={self._one_line(token)}"
                " | reason=unknown-job"
            )
            return
        if token in self._reported_outcomes:
            return
        self._reported_outcomes.add(token)
        index, total = self._positions.get(
            token,
            (len(self._reported_outcomes), len(self._jobs)),
        )
        started = self._item_started.get(token)
        elapsed = None if started is None else self._clock() - started
        metadata = self._metadata.get(token, {})
        if outcome.success:
            self._completed += 1
            assert outcome.output_path is not None
            line = (
                f"[NVIDIA VSR] [{index}/{total}] DONE"
                f' | output="{self._one_line(outcome.output_path.name)}"'
                f" | size={self._output_geometry(metadata)}"
                f" | encoder={self._one_line(metadata.get('encoder', 'n/a'))}"
                f" | frames={self._one_line(metadata.get('frames', 'n/a'))}"
                f" | elapsed={self._elapsed(elapsed)}"
            )
            if outcome.warning:
                line += f' | warning="{self._one_line(outcome.warning)}"'
            self._emit(line)
            return

        self._failed += 1
        self._emit(
            f"[NVIDIA VSR] [{index}/{total}] FAIL"
            f' | input="{self._one_line(outcome.job.input_path.name)}"'
            f" | elapsed={self._elapsed(elapsed)}"
            f' | error="{self._one_line(outcome.error or "unknown error")}"'
        )

    def report_setup_failure(self, error: object) -> None:
        self._failed = len(self._jobs)
        self._reported_outcomes.update(self._jobs)
        self._emit(
            "[NVIDIA VSR] SETUP FAIL"
            f' | error="{self._one_line(error)}"'
        )

    def finish(self) -> None:
        elapsed = (
            None
            if self._phase_started is None
            else self._clock() - self._phase_started
        )
        missing = max(0, len(self._jobs) - len(self._reported_outcomes))
        self._emit(
            "[NVIDIA VSR] SUMMARY"
            f" | done={self._completed}"
            f" | failed={self._failed}"
            f" | missing={missing}"
            f" | total={len(self._jobs)}"
            f" | elapsed={self._elapsed(elapsed)}"
            f' | output="{self._one_line(self._output_folder)}"'
        )


def _call_nvidia_console_reporter(
    action: Callable[..., object],
    *args: object,
) -> None:
    """Keep optional console reporting from changing processing outcomes."""
    try:
        action(*args)
    except Exception as exc:  # noqa: BLE001 - reporting must be best-effort
        logger.debug(
            "NVIDIA VSR console action {} failed: {}",
            getattr(action, "__name__", type(action).__name__),
            exc,
        )


def _nvidia_event_int(
    event: dict[str, object],
    key: str,
    fallback: int,
    *,
    minimum: int,
) -> int:
    """Parse an untrusted worker progress field without raising."""
    try:
        value = int(event.get(key, fallback))
    except (OverflowError, TypeError, ValueError):
        value = fallback
    return max(minimum, value)


def _utf16_code_units(value: str) -> int:
    """Return the path length Windows uses for non-BMP characters."""
    return len(value.encode("utf-16-le")) // 2


def _truncate_utf16(value: str, maximum_units: int) -> str:
    if maximum_units <= 0:
        return ""
    shortened: list[str] = []
    used_units = 0
    for character in value:
        character_units = _utf16_code_units(character)
        if used_units + character_units > maximum_units:
            break
        shortened.append(character)
        used_units += character_units
    return "".join(shortened)


def _windows_safe_gradio_upload_name(
    filename: str,
    cache_root: str | Path | None = None,
) -> str:
    """Keep Gradio upload destinations below legacy Windows MAX_PATH."""
    cleaned = _ORIGINAL_GRADIO_FILENAME_SANITIZER(filename)
    if os.name != "nt" and cache_root is None:
        return cleaned

    configured_cache = cache_root or os.environ.get("GRADIO_TEMP_DIR")
    if configured_cache is None:
        configured_cache = Path(tempfile.gettempdir()) / "gradio"
    cache_path = Path(configured_cache).expanduser().resolve()
    destination_prefix = (
        f"{cache_path}{os.sep}"
        f"{'0' * _GRADIO_UPLOAD_HASH_LENGTH}{os.sep}"
    )
    filename_budget = max(
        1,
        _WINDOWS_UPLOAD_PATH_BUDGET
        - _utf16_code_units(destination_prefix),
    )
    if _utf16_code_units(cleaned) <= filename_budget:
        return cleaned

    suffix = Path(cleaned).suffix
    digest_marker = "_" + hashlib.sha256(
        cleaned.encode("utf-8"),
    ).hexdigest()[:10]
    suffix_units = _utf16_code_units(suffix)
    if suffix_units >= filename_budget:
        raise RuntimeError(
            "The portable folder path is too deep for Windows uploads. "
            "Move FrameMend Portable closer to the drive root."
        )
    marker_budget = filename_budget - suffix_units
    if _utf16_code_units(digest_marker) >= marker_budget:
        digest = _truncate_utf16(
            digest_marker.lstrip("_"),
            marker_budget,
        )
        return f"{digest}{suffix}"

    reserved_units = _utf16_code_units(digest_marker + suffix)
    stem = cleaned[: -len(suffix)] if suffix else cleaned
    stem = _truncate_utf16(
        stem,
        filename_budget - reserved_units,
    ).rstrip(" .")
    if not stem:
        stem = "upload"
        stem = _truncate_utf16(
            stem,
            filename_budget - reserved_units,
        )
    return f"{stem}{digest_marker}{suffix}"


def _configure_windows_gradio_upload_safety() -> None:
    """Apply the filename guard used by Gradio's local upload endpoint."""
    if os.name != "nt":
        return
    _windows_safe_gradio_upload_name("upload.mp4")
    current = gradio_routes.client_utils
    if getattr(current, "_sorawm_windows_path_guard", False):
        return

    class _RoutesClientUtilsProxy:
        _sorawm_windows_path_guard = True

        def __init__(self, wrapped):
            self._wrapped = wrapped

        def __getattr__(self, name: str):
            return getattr(self._wrapped, name)

        @staticmethod
        def strip_invalid_filename_characters(filename: str) -> str:
            return _windows_safe_gradio_upload_name(filename)

    gradio_routes.client_utils = _RoutesClientUtilsProxy(current)


_configure_windows_gradio_upload_safety()


class VideoProcessor:
    """Keep one selected cleaner loaded while a local queue is running."""

    def __init__(self):
        self.sora_wm: SoraWM | None = None
        self.cleaner_type: CleanerType | None = None

    def release(self) -> None:
        """Release the complete cleaner/detector graph and cached CUDA memory."""
        sora_wm, self.sora_wm = self.sora_wm, None
        self.cleaner_type = None
        if sora_wm is not None:
            close = getattr(sora_wm, "close", None)
            if callable(close):
                try:
                    close()
                except Exception as exc:
                    logger.warning(
                        "Cleaner release reported an error; continuing: {}",
                        exc,
                    )
        gc.collect()
        if torch.cuda.is_available():
            try:
                torch.cuda.empty_cache()
            except Exception as exc:
                logger.warning(
                    "CUDA cache release reported an error; continuing: {}",
                    exc,
                )

    def get_sora_wm(
        self,
        cleaner_type: CleanerType | str = CleanerType.LAMA,
        language: str = DEFAULT_LANGUAGE,
    ) -> SoraWM:
        requested_type = CleanerType(cleaner_type)
        if (
            requested_type in _CUDA_REQUIRED_CLEANERS
            and not torch.cuda.is_available()
        ):
            raise RuntimeError(
                tr(
                    language,
                    "cuda_required_error",
                    backend=_CLEANER_NAMES[requested_type],
                )
            )
        if self.sora_wm is not None and self.cleaner_type != requested_type:
            self.release()

        if self.sora_wm is None:
            self.sora_wm = SoraWM(cleaner_type=requested_type)
            self.cleaner_type = requested_type
        return self.sora_wm


processor = VideoProcessor()


def _prepare_optional_model_pack(
    cleaner_type: CleanerType,
    *,
    accept_noncommercial: bool,
    language: str,
    progress,
) -> None:
    """Prepare a selected heavyweight pack before loading its CUDA runtime."""
    if _BATCH_CANCEL_EVENT.is_set():
        raise RuntimeError(tr(language, "batch_cancelled"))
    pack_name = _OPTIONAL_MODEL_PACK_NAMES.get(cleaner_type)
    if pack_name is None:
        return
    if not accept_noncommercial:
        raise RuntimeError(
            tr(
                language,
                "noncommercial_accept_error",
                backend=_CLEANER_NAMES[cleaner_type],
            )
        )

    from sorawm.model_packs import (
        get_model_pack,
        inspect_model_pack,
        install_model_pack,
    )

    pack = get_model_pack(pack_name)
    if inspect_model_pack(pack).ready:
        return

    def report_download(artifact, completed: int, total: int) -> None:
        if _BATCH_CANCEL_EVENT.is_set():
            raise RuntimeError(tr(language, "batch_cancelled"))
        percent = int((completed / max(total, 1)) * 100)
        progress(
            min(0.09, max(0.001, percent / 1000)),
            desc=tr(
                language,
                "model_setup_progress",
                backend=_CLEANER_NAMES[cleaner_type],
                artifact=artifact.name,
                percent=percent,
            ),
        )

    install_model_pack(
        pack,
        accept_noncommercial=True,
        progress_callback=report_download,
    )


def _prepare_postprocess_runtime(
    postprocess: PostProcess,
    *,
    accept_nvidia_terms: bool,
    language: str,
    progress,
    progress_start: float = 0.58,
    progress_span: float = 0.12,
) -> None:
    """Prepare a selected post-process only after the cleaner is released."""
    if postprocess == PostProcess.NONE:
        return
    if postprocess != PostProcess.NVIDIA_VSR:
        raise ValueError(f"Unsupported post-process: {postprocess}")
    if _BATCH_CANCEL_EVENT.is_set():
        raise RuntimeError(tr(language, "batch_cancelled"))
    if not torch.cuda.is_available():
        raise RuntimeError(
            tr(
                language,
                "cuda_required_error",
                backend=_POSTPROCESS_NAMES[postprocess],
            )
        )

    from sorawm.nvidia_vsr import (
        inspect_nvidia_vfx_runtime,
        prepare_nvidia_vfx_runtime,
    )

    runtime_status = inspect_nvidia_vfx_runtime()
    if runtime_status.ready:
        return
    if not accept_nvidia_terms:
        raise RuntimeError(tr(language, "nvidia_terms_accept_error"))

    def report_setup(event: dict[str, object]) -> None:
        if _BATCH_CANCEL_EVENT.is_set():
            raise RuntimeError(tr(language, "batch_cancelled"))
        completed = max(0, int(event.get("bytes", 0)))
        total = max(1, int(event.get("total", 1)))
        percent = int((completed / total) * 100)
        progress(
            progress_start
            + progress_span * min(max(completed / total, 0.0), 1.0),
            desc=tr(
                language,
                "model_setup_progress",
                backend=_POSTPROCESS_NAMES[postprocess],
                artifact=str(event.get("phase") or "runtime"),
                percent=percent,
            ),
        )

    prepare_nvidia_vfx_runtime(
        accept_terms=True,
        progress_callback=report_setup,
        cancel_event=_BATCH_CANCEL_EVENT,
    )


def _progress_phase(pct: int, language: str = DEFAULT_LANGUAGE) -> str:
    if pct < 50:
        return tr(language, "phase_detect")
    if pct < 95:
        return tr(language, "phase_remove")
    return tr(language, "phase_audio")


def get_runtime_status(
    language: str = DEFAULT_LANGUAGE,
    output_quality: OutputQuality | str = OutputQuality.SOURCE_FAITHFUL,
    cleaner_type: CleanerType | str = CleanerType.LAMA,
    postprocess: PostProcess | str = PostProcess.NONE,
    watermark_removal: bool = True,
    *,
    nvidia_cleanup: NvidiaCleanupMode | str = NvidiaCleanupMode.OFF,
    nvidia_upscale_enabled: bool | None = None,
) -> str:
    """Describe the active acceleration path in the selected language."""
    language = normalize_language(language)
    output_quality = OutputQuality(output_quality)
    cleaner_type = CleanerType(cleaner_type)
    postprocess = PostProcess(postprocess)
    cleanup_mode = NvidiaCleanupMode(nvidia_cleanup)
    upscale_enabled = (
        postprocess == PostProcess.NVIDIA_VSR
        if nvidia_upscale_enabled is None
        else bool(nvidia_upscale_enabled)
    )
    nvidia_enabled = (
        cleanup_mode != NvidiaCleanupMode.OFF or upscale_enabled
    )
    device = get_device()
    if watermark_removal:
        detector_precision = "FP16" if device.type == "cuda" else "FP32"
        if cleaner_type == CleanerType.LAMA:
            backend = tr(
                language,
                "backend_lama_ready",
                batch=get_inpaint_batch_size(device),
            )
        elif cleaner_type == CleanerType.E2FGVI_HQ:
            backend = (
                tr(
                    language,
                    "backend_e2fgvi_ready",
                    precision="BF16" if is_bf16_supported() else "FP32",
                )
                if device.type == "cuda"
                else tr(language, "backend_e2fgvi_unavailable")
            )
        elif cleaner_type == CleanerType.PROPAINTER:
            backend = (
                tr(language, "backend_propainter_ready")
                if device.type == "cuda"
                else tr(language, "backend_propainter_unavailable")
            )
        else:
            backend = (
                tr(language, "backend_diffueraser_ready")
                if device.type == "cuda"
                else tr(language, "backend_diffueraser_unavailable")
            )
        if output_quality == OutputQuality.LOSSLESS_MASTER:
            encoder = tr(language, "encoder_lossless")
        else:
            encoder = (
                "NVENC"
                if (
                    device.type == "cuda"
                    and nvenc_requested()
                    and is_encoder_usable("h264_nvenc")
                )
                else "x264"
            )
        runtime = tr(
            language,
            "runtime",
            device=get_device_summary(device),
            detector_precision=detector_precision,
            detector_batch=get_detection_batch_size(device),
            backend=backend,
            encoder=encoder,
        )
    elif nvidia_enabled:
        runtime = tr(
            language,
            "runtime_upscale_only",
            device=get_device_summary(device),
        )
    else:
        runtime = tr(
            language,
            "runtime_no_processing",
            device=get_device_summary(device),
        )
    if not nvidia_enabled:
        postprocess_status = tr(language, "postprocess_none_status")
    else:
        from sorawm.nvidia_vsr import inspect_nvidia_vfx_runtime

        if device.type != "cuda":
            postprocess_status = tr(
                language,
                "postprocess_nvidia_unavailable",
            )
        elif inspect_nvidia_vfx_runtime().ready:
            postprocess_status = tr(language, "postprocess_nvidia_ready")
        else:
            postprocess_status = tr(language, "postprocess_nvidia_first_use")
    return runtime + tr(
        language,
        "runtime_postprocess",
        postprocess=postprocess_status,
    )


def _runtime_status_from_controls(
    language: str,
    output_quality: OutputQuality | str,
    cleaner_type: CleanerType | str,
    watermark_removal: bool,
    nvidia_cleanup: NvidiaCleanupMode | str,
    nvidia_upscale_enabled: bool,
) -> str:
    """Adapt independent RC.8 controls to the stable runtime-status API."""

    return get_runtime_status(
        language,
        output_quality,
        cleaner_type,
        (
            PostProcess.NVIDIA_VSR
            if nvidia_upscale_enabled
            else PostProcess.NONE
        ),
        watermark_removal,
        nvidia_cleanup=nvidia_cleanup,
        nvidia_upscale_enabled=nvidia_upscale_enabled,
    )


def _cleaner_choices(language: str) -> list[tuple[str, str]]:
    """Return localized backend labels without changing their stable values."""
    return [
        (tr(language, "mode_lama"), CleanerType.LAMA.value),
        (tr(language, "mode_e2fgvi"), CleanerType.E2FGVI_HQ.value),
        (tr(language, "mode_propainter"), CleanerType.PROPAINTER.value),
        (tr(language, "mode_diffueraser"), CleanerType.DIFFUERASER.value),
    ]


def _postprocess_choices(language: str) -> list[tuple[str, str]]:
    """Return localized post-process labels with stable values."""
    return [
        (tr(language, "postprocess_none"), PostProcess.NONE.value),
        (
            tr(language, "postprocess_nvidia"),
            PostProcess.NVIDIA_VSR.value,
        ),
    ]


def _nvidia_target_choices(language: str) -> list[tuple[str, str]]:
    """Return NVIDIA VSR size presets without changing their stable values."""
    return [
        (tr(language, "nvidia_target_fhd"), NvidiaVSRTarget.FHD.value),
        (tr(language, "nvidia_target_qhd"), NvidiaVSRTarget.QHD.value),
        (tr(language, "nvidia_target_uhd"), NvidiaVSRTarget.UHD.value),
        (
            tr(language, "nvidia_target_scale_1_5x"),
            NvidiaVSRTarget.SCALE_1_5X.value,
        ),
        (
            tr(language, "nvidia_target_scale_2x"),
            NvidiaVSRTarget.SCALE_2X.value,
        ),
        (
            tr(language, "nvidia_target_scale_3x"),
            NvidiaVSRTarget.SCALE_3X.value,
        ),
        (
            tr(language, "nvidia_target_scale_4x"),
            NvidiaVSRTarget.SCALE_4X.value,
        ),
    ]


def _nvidia_quality_choices(language: str) -> list[tuple[str, str]]:
    """Return the curated NVIDIA VSR quality modes."""
    return [
        (
            tr(language, "nvidia_quality_standard_high"),
            NvidiaVSRQuality.HIGH.value,
        ),
        (
            tr(language, "nvidia_quality_standard_ultra"),
            NvidiaVSRQuality.ULTRA.value,
        ),
        (
            tr(language, "nvidia_quality_clean_high"),
            NvidiaVSRQuality.HIGH_BITRATE_HIGH.value,
        ),
        (
            tr(language, "nvidia_quality_clean_ultra"),
            NvidiaVSRQuality.HIGH_BITRATE_ULTRA.value,
        ),
    ]


def _nvidia_cleanup_choices(language: str) -> list[tuple[str, str]]:
    """Return optional same-resolution NVIDIA cleanup modes."""
    return [
        (tr(language, "nvidia_cleanup_off"), NvidiaCleanupMode.OFF.value),
        (
            tr(language, "nvidia_cleanup_denoise"),
            NvidiaCleanupMode.DENOISE.value,
        ),
        (
            tr(language, "nvidia_cleanup_deblur"),
            NvidiaCleanupMode.DEBLUR.value,
        ),
    ]


def _nvidia_strength_choices(language: str) -> list[tuple[str, str]]:
    """Return NVIDIA cleanup strengths without changing stable values."""
    return [
        (tr(language, "nvidia_strength_low"), NvidiaCleanupStrength.LOW.value),
        (
            tr(language, "nvidia_strength_medium"),
            NvidiaCleanupStrength.MEDIUM.value,
        ),
        (
            tr(language, "nvidia_strength_high"),
            NvidiaCleanupStrength.HIGH.value,
        ),
        (
            tr(language, "nvidia_strength_ultra"),
            NvidiaCleanupStrength.ULTRA.value,
        ),
    ]


def _nvidia_codec_choices(language: str) -> list[tuple[str, str]]:
    """Return NVIDIA output codec choices."""
    return [
        (tr(language, "nvidia_codec_auto"), NvidiaCodec.AUTO.value),
        (tr(language, "nvidia_codec_h264"), NvidiaCodec.H264.value),
        (tr(language, "nvidia_codec_hevc"), NvidiaCodec.HEVC.value),
    ]


def _nvidia_control_visibility(
    cleanup_mode: NvidiaCleanupMode | PostProcess | str,
    upscale_enabled: bool | None = None,
):
    """Show NVIDIA controls for both legacy and independent RC.8 callers."""
    if upscale_enabled is None:
        visible = PostProcess(cleanup_mode) == PostProcess.NVIDIA_VSR
        return (
            gr.update(visible=visible),
            gr.update(visible=visible),
            gr.update(visible=visible),
        )

    cleanup_visible = (
        NvidiaCleanupMode(cleanup_mode) != NvidiaCleanupMode.OFF
    )
    upscale_visible = bool(upscale_enabled)
    any_nvidia = cleanup_visible or upscale_visible
    return (
        gr.update(visible=cleanup_visible),
        gr.update(visible=upscale_visible),
        gr.update(visible=upscale_visible),
        gr.update(visible=any_nvidia),
        gr.update(visible=any_nvidia),
    )


def _processing_mode_controls(
    watermark_removal: bool,
    current_postprocess: PostProcess | str = PostProcess.NONE,
    language: str = DEFAULT_LANGUAGE,
    current_quality: OutputQuality | str = OutputQuality.SOURCE_FAITHFUL,
    current_cleaner: CleanerType | str = CleanerType.LAMA,
    current_cleanup: NvidiaCleanupMode | str = NvidiaCleanupMode.OFF,
    current_upscale: bool | None = None,
):
    """Keep legacy positional UI callers valid while RC.8 controls evolve."""
    enabled = bool(watermark_removal)
    if current_upscale is None:
        selected_postprocess = (
            PostProcess(current_postprocess)
            if enabled
            else PostProcess.NVIDIA_VSR
        )
        nvidia_visible = selected_postprocess == PostProcess.NVIDIA_VSR
        return (
            gr.update(interactive=enabled),
            gr.update(interactive=enabled),
            gr.update(interactive=enabled),
            gr.update(interactive=enabled),
            gr.update(
                value=selected_postprocess.value,
                interactive=enabled,
            ),
            gr.update(visible=nvidia_visible),
            gr.update(visible=nvidia_visible),
            gr.update(visible=nvidia_visible),
            get_runtime_status(
                language,
                current_quality,
                current_cleaner,
                selected_postprocess,
                enabled,
            ),
        )

    return (
        gr.update(interactive=enabled),
        gr.update(interactive=enabled),
        gr.update(interactive=enabled),
        gr.update(interactive=enabled),
        get_runtime_status(
            language,
            current_quality,
            current_cleaner,
            (
                PostProcess.NVIDIA_VSR
                if current_upscale
                else PostProcess.NONE
            ),
            enabled,
            nvidia_cleanup=current_cleanup,
            nvidia_upscale_enabled=current_upscale,
        ),
    )


def _mask_coverage_choices(language: str) -> list[tuple[str, str]]:
    """Return localized mask-coverage labels with stable values."""
    return [
        (
            tr(language, "mask_coverage_conservative"),
            MaskCoverage.CONSERVATIVE.value,
        ),
        (
            tr(language, "mask_coverage_standard"),
            MaskCoverage.STANDARD.value,
        ),
        (
            tr(language, "mask_coverage_wider"),
            MaskCoverage.WIDER.value,
        ),
    ]


def _coerce_file_list(
    files: str | Path | Iterable[str | Path] | None,
) -> list[str]:
    if files is None:
        return []
    if isinstance(files, (str, Path)):
        return [str(files)]
    return [str(path) for path in files if path]


def merge_video_selections(
    newly_uploaded: list[str] | str | None,
    current_selection: list[str] | str | None,
) -> tuple[list[str], None]:
    """Append repeated browse selections without duplicating uploaded paths."""
    merged: list[str] = []
    seen: set[str] = set()
    for path in [
        *_coerce_file_list(current_selection),
        *_coerce_file_list(newly_uploaded),
    ]:
        key = os.path.normcase(os.path.abspath(path))
        if key not in seen:
            seen.add(key)
            merged.append(path)
    return merged, None


def _safe_output_stem(input_path: Path, fallback_index: int) -> str:
    stem = _INVALID_WINDOWS_FILENAME_CHARS.sub("_", input_path.stem)
    stem = stem.strip(" .")
    return stem or f"video_{fallback_index:03d}"


def _fit_clean_output_stem(
    stem: str,
    input_path: Path,
    output_dir: Path,
    duplicate: str,
    suffix: str,
    visible_suffix: str = "_clean",
) -> str:
    """Fit a descriptive output stem inside a legacy-Windows-safe path."""

    output_prefix = f"{output_dir.expanduser().resolve()}{os.sep}"
    fixed_tail = f"{duplicate}{visible_suffix}{suffix}"
    available_units = (
        _WINDOWS_OUTPUT_PATH_BUDGET
        - _utf16_code_units(output_prefix)
        - _utf16_code_units(fixed_tail)
    )
    if available_units < 8:
        raise RuntimeError(
            "The output folder path is too deep for reliable Windows file "
            "handling. Move FrameMend Portable closer to the drive root."
        )
    if _utf16_code_units(stem) <= available_units:
        return stem

    digest = hashlib.sha256(input_path.name.encode("utf-8")).hexdigest()[
        :_OUTPUT_NAME_HASH_LENGTH
    ]
    digest_marker = f"_{digest}"
    marker_units = _utf16_code_units(digest_marker)
    if marker_units >= available_units:
        return _truncate_utf16(digest, available_units)

    shortened = _truncate_utf16(
        stem,
        available_units - marker_units,
    ).rstrip(" .")
    if not shortened:
        return _truncate_utf16(digest, available_units)
    return f"{shortened}{digest_marker}"


def _next_clean_output_path(
    output_dir: Path,
    input_path: Path,
    fallback_index: int,
    reserved_names: set[str] | None = None,
    output_quality: OutputQuality | str = OutputQuality.SOURCE_FAITHFUL,
) -> Path:
    """Return a collision-safe ``_clean`` name with a truthful container suffix."""
    reserved_names = reserved_names if reserved_names is not None else set()
    output_quality = OutputQuality(output_quality)
    stem = _safe_output_stem(input_path, fallback_index)
    if output_quality == OutputQuality.LOSSLESS_MASTER:
        suffix = ".mkv"
    else:
        input_suffix = input_path.suffix.casefold()
        suffix = input_suffix if input_suffix in VIDEO_FILE_TYPES else ".mp4"
    duplicate_index = 1
    while True:
        duplicate = "" if duplicate_index == 1 else f"_{duplicate_index}"
        fitted_stem = _fit_clean_output_stem(
            stem,
            input_path,
            output_dir,
            duplicate,
            suffix,
        )
        candidate = output_dir / f"{fitted_stem}{duplicate}_clean{suffix}"
        key = candidate.name.casefold()
        if key not in reserved_names and not candidate.exists():
            reserved_names.add(key)
            return candidate
        duplicate_index += 1


def _next_upscaled_output_path(
    output_dir: Path,
    clean_path: Path,
    fallback_index: int,
    reserved_names: set[str] | None = None,
) -> Path:
    """Return a collision-safe ``*_clean_upscaled`` or ``*_upscaled`` path."""
    return _next_nvidia_output_path(
        output_dir,
        clean_path,
        fallback_index,
        cleanup_mode=NvidiaCleanupMode.OFF,
        upscale_enabled=True,
        reserved_names=reserved_names,
    )


def _next_nvidia_output_path(
    output_dir: Path,
    input_path: Path,
    fallback_index: int,
    *,
    cleanup_mode: NvidiaCleanupMode | str,
    upscale_enabled: bool,
    reserved_names: set[str] | None = None,
) -> Path:
    """Return a collision-safe name describing exactly the NVIDIA stages."""
    reserved_names = reserved_names if reserved_names is not None else set()
    cleanup_mode = NvidiaCleanupMode(cleanup_mode)
    if cleanup_mode == NvidiaCleanupMode.OFF and not upscale_enabled:
        raise ValueError("At least one NVIDIA stage must be enabled")
    clean_stem = _safe_output_stem(input_path, fallback_index)
    if clean_stem.casefold().endswith("_clean"):
        stem = clean_stem[:-len("_clean")]
        visible_suffix = "_clean"
    else:
        stem = clean_stem
        visible_suffix = ""
    if cleanup_mode == NvidiaCleanupMode.DENOISE:
        visible_suffix += "_denoised"
    elif cleanup_mode == NvidiaCleanupMode.DEBLUR:
        visible_suffix += "_deblurred"
    if upscale_enabled:
        visible_suffix += "_upscaled"
    suffix = ".mkv" if input_path.suffix.casefold() == ".mkv" else ".mp4"
    duplicate_index = 1
    while True:
        duplicate = "" if duplicate_index == 1 else f"_{duplicate_index}"
        fitted_stem = _fit_clean_output_stem(
            stem,
            input_path,
            output_dir,
            duplicate,
            suffix,
            visible_suffix=visible_suffix,
        )
        candidate = output_dir / (
            f"{fitted_stem}{duplicate}{visible_suffix}{suffix}"
        )
        key = candidate.name.casefold()
        if key not in reserved_names and not candidate.exists():
            reserved_names.add(key)
            return candidate
        duplicate_index += 1


def _rename_recovery_output(recovery_path: Path, intended_path: Path) -> Path:
    """Move a video-only recovery file to its promised ``_clean`` name."""
    recovery_path = Path(recovery_path)
    intended_path = Path(intended_path)
    if recovery_path.resolve() == intended_path.resolve():
        return intended_path
    intended_path.parent.mkdir(parents=True, exist_ok=True)
    recovery_path.replace(intended_path)
    return intended_path


def process_video(
    input_video,
    cleaner_type: str = CleanerType.LAMA.value,
    language: str = DEFAULT_LANGUAGE,
    output_quality: str = OutputQuality.SOURCE_FAITHFUL.value,
    mask_coverage: str = MaskCoverage.STANDARD.value,
    progress=gr.Progress(),
):
    """Clean one video while preserving the public single-file API."""
    if not isinstance(output_quality, (str, OutputQuality)):
        # Before output profiles were added, progress was the fourth positional
        # parameter. Keep those local/API callers working.
        progress = output_quality
        output_quality = OutputQuality.SOURCE_FAITHFUL.value
    if not isinstance(mask_coverage, (str, MaskCoverage)):
        # Preserve callers that passed progress as the fifth positional value.
        progress = mask_coverage
        mask_coverage = MaskCoverage.STANDARD.value
    language = normalize_language(language)
    if input_video is None:
        return None, tr(language, "single_missing")

    input_path = Path(input_video)
    output_dir = GRADIO_OUTPUT_DIR
    output_dir.mkdir(parents=True, exist_ok=True)
    selected_quality = OutputQuality(output_quality)
    selected_mask_coverage = MaskCoverage(mask_coverage)
    output_path = _next_clean_output_path(
        output_dir,
        input_path,
        1,
        output_quality=selected_quality,
    )

    def update_progress(pct: int):
        pct = max(0, min(int(pct), 100))
        progress(
            pct / 100,
            desc=f"{_progress_phase(pct, language)}... {pct}%",
        )

    try:
        progress(
            0,
            desc=tr(
                language,
                "progress_start",
                index=1,
                total=1,
                name=input_path.name,
            ),
        )
        sora_wm = processor.get_sora_wm(CleanerType(cleaner_type), language)
        sora_wm.run(
            input_path,
            output_path,
            progress_callback=update_progress,
            output_quality=selected_quality,
            mask_coverage=selected_mask_coverage,
        )
        progress(1.0, desc=tr(language, "progress_complete"))
        return (
            str(output_path),
            tr(language, "single_success", output=output_path.name),
        )
    except AudioMergeError as exc:
        recovered_path = _rename_recovery_output(
            exc.recovery_path,
            output_path,
        )
        progress(1.0, desc=tr(language, "progress_complete"))
        return (
            str(recovered_path),
            tr(
                language,
                "single_audio_warning",
                output=recovered_path.name,
            ),
        )
    except Exception as exc:
        error_message = tr(language, "single_failed", error=str(exc))
        print(error_message)
        return None, error_message


def _batch_status(
    language: str,
    completed: list[Path],
    total: int,
    failures: list[str],
    warnings: list[str],
    *,
    include_cleaning: bool = True,
    upscale_total: int | None = None,
    upscale_completed: int = 0,
    upscale_failures: list[str] | None = None,
) -> str:
    status_lines: list[str] = []
    if include_cleaning:
        status_lines.append(
            tr(
                language,
                "batch_summary",
                completed=len(completed),
                total=total,
            )
        )
    if include_cleaning and failures:
        status_lines.append(
            tr(
                language,
                "batch_failures",
                count=len(failures),
                details=" | ".join(failures),
            )
        )
    if warnings:
        status_lines.append(
            tr(
                language,
                "batch_warnings",
                details=" | ".join(warnings),
            )
        )
    if upscale_total is not None:
        status_lines.append(
            tr(
                language,
                "batch_upscale_summary",
                completed=upscale_completed,
                total=upscale_total,
            )
        )
    if upscale_failures:
        status_lines.append(
            tr(
                language,
                "batch_upscale_failures",
                count=len(upscale_failures),
                details=" | ".join(upscale_failures),
            )
        )
    return "\n".join(status_lines)


def _recovery_item(
    batch_state: dict[str, object],
    item_index: int,
) -> dict[str, object]:
    """Return one manifest item by its stable one-based batch index."""

    for item in batch_state.get("items", []):
        if (
            isinstance(item, dict)
            and int(item.get("index", 0)) == int(item_index)
        ):
            return item
    raise KeyError(f"Recovery manifest has no item {item_index}")


def _recovery_output_path(
    item: dict[str, object],
    stage: str,
) -> Path | None:
    outputs = item.get("intended_outputs")
    if not isinstance(outputs, dict):
        return None
    value = outputs.get(stage)
    return Path(str(value)) if value else None


def _recovery_settings(
    *,
    cleaner_type: str,
    language: str,
    output_quality: OutputQuality,
    accept_noncommercial: bool,
    postprocess: PostProcess,
    mask_coverage: MaskCoverage,
    nvidia_target: NvidiaVSRTarget,
    nvidia_quality: NvidiaVSRQuality,
    nvidia_cleanup: NvidiaCleanupMode,
    nvidia_cleanup_strength: NvidiaCleanupStrength,
    nvidia_upscale_enabled: bool,
    nvidia_codec: NvidiaCodec,
    accept_nvidia_terms: bool,
    watermark_removal: bool,
) -> dict[str, object]:
    """Return every setting needed to reproduce the current batch."""

    return {
        "cleaner_type": str(cleaner_type),
        "language": normalize_language(language),
        "output_quality": output_quality.value,
        "accept_noncommercial": bool(accept_noncommercial),
        "postprocess": postprocess.value,
        "mask_coverage": mask_coverage.value,
        "nvidia_target": nvidia_target.value,
        "nvidia_quality": nvidia_quality.value,
        "nvidia_cleanup": nvidia_cleanup.value,
        "nvidia_cleanup_strength": nvidia_cleanup_strength.value,
        "nvidia_upscale_enabled": bool(nvidia_upscale_enabled),
        "nvidia_codec": nvidia_codec.value,
        "accept_nvidia_terms": bool(accept_nvidia_terms),
        "watermark_removal": bool(watermark_removal),
    }


def _new_recovery_items(
    input_paths: Sequence[Path],
    batch_dir: Path,
    *,
    output_quality: OutputQuality,
    watermark_removal: bool,
    nvidia_requested: bool,
    nvidia_cleanup: NvidiaCleanupMode = NvidiaCleanupMode.OFF,
    nvidia_upscale_enabled: bool = True,
) -> tuple[list[dict[str, object]], set[str]]:
    """Plan collision-safe outputs before any expensive model work starts."""

    items: list[dict[str, object]] = []
    reserved_names: set[str] = set()
    for item_index, source_path in enumerate(input_paths, start=1):
        clean_path = (
            _next_clean_output_path(
                batch_dir,
                source_path,
                item_index,
                reserved_names,
                output_quality=output_quality,
            )
            if watermark_removal
            else None
        )
        nvidia_input = clean_path if clean_path is not None else source_path
        nvidia_path = (
            _next_nvidia_output_path(
                batch_dir,
                nvidia_input,
                item_index,
                cleanup_mode=nvidia_cleanup,
                upscale_enabled=nvidia_upscale_enabled,
                reserved_names=reserved_names,
            )
            if nvidia_requested
            else None
        )
        items.append(
            {
                "index": item_index,
                "name": source_path.name,
                "source": source_fingerprint(source_path),
                "source_state": "valid",
                "intended_outputs": {
                    "clean": str(clean_path.resolve()) if clean_path else None,
                    "nvidia": (
                        str(nvidia_path.resolve()) if nvidia_path else None
                    ),
                },
                "clean_requested": bool(watermark_removal),
                "clean_state": "pending" if watermark_removal else "skipped",
                "clean_validation": None,
                "nvidia_requested": bool(nvidia_requested),
                "nvidia_effective_upscale": bool(nvidia_upscale_enabled),
                "nvidia_state": "pending" if nvidia_requested else "skipped",
                "nvidia_validation": None,
                "failures": [],
                "warnings": [],
            }
        )
    return items, reserved_names


def _restore_validated_outputs(
    batch_state: dict[str, object],
) -> tuple[list[Path], list[Path], set[str]]:
    """Restore validated clean masters and NVIDIA derivatives after restart."""

    completed_paths: list[Path] = []
    published_paths: list[Path] = []
    reserved_names: set[str] = set()
    for item in batch_state.get("items", []):
        if not isinstance(item, dict):
            continue
        for stage in ("clean", "nvidia"):
            output_path = _recovery_output_path(item, stage)
            if output_path is not None:
                reserved_names.add(output_path.name.casefold())
            if item.get(f"{stage}_state") != "complete":
                continue
            if output_path is None:
                continue
            if stage == "clean":
                completed_paths.append(output_path)
            published_paths.append(output_path)
    return completed_paths, published_paths, reserved_names


def _set_recovery_terminal(
    manifest_path: Path,
    batch_state: dict[str, object],
    *,
    cancelled: bool,
) -> None:
    """Atomically record the terminal or retryable status of a batch."""

    has_pending = any(
        item_needs_work(item)
        for item in batch_state.get("items", [])
        if isinstance(item, dict)
    )
    batch_state["cancelled"] = bool(cancelled)
    if cancelled:
        batch_state["status"] = "cancelled"
    elif has_pending:
        batch_state["status"] = "failed"
    else:
        batch_state["status"] = "complete"
    write_batch_state(manifest_path, batch_state)


def request_batch_cancel(language: str = DEFAULT_LANGUAGE) -> str:
    """Request cooperative cancellation from a non-queued UI event."""
    _BATCH_CANCEL_EVENT.set()
    return tr(normalize_language(language), "cancel_requested")


def process_batch_videos(
    input_videos: list[str] | str | None,
    cleaner_type: str = CleanerType.LAMA.value,
    language: str = DEFAULT_LANGUAGE,
    output_quality: str = OutputQuality.SOURCE_FAITHFUL.value,
    accept_noncommercial: bool = False,
    postprocess: str = PostProcess.NONE.value,
    mask_coverage: str = MaskCoverage.STANDARD.value,
    nvidia_target: str = NvidiaVSRTarget.UHD.value,
    nvidia_quality: str = NvidiaVSRQuality.HIGH.value,
    accept_nvidia_terms: bool = False,
    watermark_removal: bool = True,
    progress=gr.Progress(),
    nvidia_cleanup: str = NvidiaCleanupMode.OFF.value,
    nvidia_cleanup_strength: str = NvidiaCleanupStrength.LOW.value,
    nvidia_upscale_enabled: bool | None = None,
    nvidia_codec: str = NvidiaCodec.AUTO.value,
    recovery_manifest: str | Path | None = None,
):
    """Run selected cleaning/NVIDIA stages and stream each validated output."""
    if not isinstance(output_quality, (str, OutputQuality)):
        # Preserve the pre-profile fourth positional progress argument.
        progress = output_quality
        output_quality = OutputQuality.SOURCE_FAITHFUL.value
    if not isinstance(accept_noncommercial, bool):
        # Preserve callers that passed progress as the fifth positional value
        # after output profiles were introduced.
        progress = accept_noncommercial
        accept_noncommercial = False
    if not isinstance(postprocess, (str, PostProcess)):
        # Preserve callers that passed progress in the sixth position.
        progress = postprocess
        postprocess = PostProcess.NONE.value
    if not isinstance(mask_coverage, (str, MaskCoverage)):
        # Preserve callers that passed progress in the seventh position.
        progress = mask_coverage
        mask_coverage = MaskCoverage.STANDARD.value
    if not isinstance(nvidia_target, (str, NvidiaVSRTarget)):
        progress = nvidia_target
        nvidia_target = NvidiaVSRTarget.UHD.value
    if not isinstance(nvidia_quality, (str, NvidiaVSRQuality)):
        progress = nvidia_quality
        nvidia_quality = NvidiaVSRQuality.HIGH.value
    if not isinstance(accept_nvidia_terms, bool):
        progress = accept_nvidia_terms
        accept_nvidia_terms = False
    if not isinstance(watermark_removal, bool):
        progress = watermark_removal
        watermark_removal = True
    batch_state: dict[str, object] | None = None
    manifest_path: Path | None = None
    recovery_notes: list[str] = []
    source_errors: dict[int, str] = {}
    is_recovery = recovery_manifest is not None
    if is_recovery:
        try:
            manifest_path = Path(str(recovery_manifest)).expanduser().resolve()
            batch_state = load_batch_state(manifest_path)
            settings = batch_state["settings"]
            if not isinstance(settings, dict):
                raise TypeError("Recovery manifest settings are invalid")
            cleaner_type = str(settings["cleaner_type"])
            language = str(settings["language"])
            output_quality = str(settings["output_quality"])
            accept_noncommercial = bool(settings["accept_noncommercial"])
            postprocess = str(settings["postprocess"])
            mask_coverage = str(settings["mask_coverage"])
            nvidia_target = str(settings["nvidia_target"])
            nvidia_quality = str(settings["nvidia_quality"])
            nvidia_cleanup = str(
                settings.get("nvidia_cleanup", NvidiaCleanupMode.OFF.value)
            )
            nvidia_cleanup_strength = str(
                settings.get(
                    "nvidia_cleanup_strength",
                    NvidiaCleanupStrength.LOW.value,
                )
            )
            nvidia_upscale_enabled = bool(
                settings.get(
                    "nvidia_upscale_enabled",
                    settings.get("postprocess") == PostProcess.NVIDIA_VSR.value,
                )
            )
            nvidia_codec = str(
                settings.get("nvidia_codec", NvidiaCodec.AUTO.value)
            )
            accept_nvidia_terms = bool(settings["accept_nvidia_terms"])
            watermark_removal = bool(settings["watermark_removal"])
            input_paths = [
                Path(str(item["source"]["path"]))
                for item in batch_state["items"]
            ]
        except (
            KeyError,
            OSError,
            TypeError,
            UnicodeError,
            ValueError,
        ) as exc:
            language = normalize_language(language)
            yield (
                [],
                str(GRADIO_OUTPUT_DIR.resolve()),
                tr(language, "recovery_resume_failed", error=str(exc)),
            )
            return
    else:
        input_paths = [
            Path(video) for video in _coerce_file_list(input_videos)
        ]
    language = normalize_language(language)
    if not input_paths:
        yield (
            [],
            str(GRADIO_OUTPUT_DIR.resolve()),
            tr(language, "no_videos"),
        )
        return

    total_videos = len(input_paths)
    selected_quality = OutputQuality(output_quality)
    selected_postprocess = PostProcess(postprocess)
    selected_mask_coverage = MaskCoverage(mask_coverage)
    selected_nvidia_target = NvidiaVSRTarget(nvidia_target)
    selected_nvidia_quality = NvidiaVSRQuality(nvidia_quality)
    selected_nvidia_cleanup = NvidiaCleanupMode(nvidia_cleanup)
    selected_nvidia_cleanup_strength = NvidiaCleanupStrength(
        nvidia_cleanup_strength
    )
    selected_nvidia_upscale = (
        selected_postprocess == PostProcess.NVIDIA_VSR
        if nvidia_upscale_enabled is None
        else bool(nvidia_upscale_enabled)
    )
    selected_nvidia_codec = NvidiaCodec(nvidia_codec)
    nvidia_requested = (
        selected_nvidia_cleanup != NvidiaCleanupMode.OFF
        or selected_nvidia_upscale
    )
    # Keep the legacy post-process value meaningful for API callers and
    # diagnostics while the RC.8 Web UI uses independent NVIDIA controls.
    selected_postprocess = (
        PostProcess.NVIDIA_VSR if nvidia_requested else PostProcess.NONE
    )
    if not watermark_removal and not nvidia_requested:
        error_message = tr(
            language,
            "queue_start_failed",
            error=tr(language, "processing_action_required"),
        )
        yield [], str(GRADIO_OUTPUT_DIR.resolve()), error_message
        return
    if nvidia_requested and not torch.cuda.is_available():
        error_message = tr(
            language,
            "queue_start_failed",
            error=tr(
                language,
                "cuda_required_error",
                backend=_POSTPROCESS_NAMES[selected_postprocess],
            ),
        )
        yield [], str(GRADIO_OUTPUT_DIR.resolve()), error_message
        return
    if nvidia_requested:
        from sorawm.nvidia_vsr import inspect_nvidia_vfx_runtime

        runtime_state = inspect_nvidia_vfx_runtime()
        if not runtime_state.ready and not accept_nvidia_terms:
            error_message = tr(
                language,
                "queue_start_failed",
                error=tr(language, "nvidia_terms_accept_error"),
            )
            yield [], str(GRADIO_OUTPUT_DIR.resolve()), error_message
            return
    cleaning_progress_weight = 0.0
    if watermark_removal:
        cleaning_progress_weight = (
            0.55
            if nvidia_requested
            else 1.0
        )
    upscale_prepare_progress = 0.58 if watermark_removal else 0.05
    upscale_run_progress_start = 0.70 if watermark_removal else 0.20
    if is_recovery:
        assert batch_state is not None
        assert manifest_path is not None
        batch_id = str(batch_state["batch_id"])
        batch_dir = Path(str(batch_state["batch_dir"])).expanduser().resolve()
        if manifest_path.parent != batch_dir:
            yield (
                [],
                str(GRADIO_OUTPUT_DIR.resolve()),
                tr(
                    language,
                    "recovery_resume_failed",
                    error="Manifest and batch folder do not match",
                ),
            )
            return
        batch_dir.mkdir(parents=True, exist_ok=True)
        recovery_notes.extend(revalidate_for_resume(batch_state))
        for item in batch_state["items"]:
            if not isinstance(item, dict):
                continue
            item_index = int(item.get("index", 0))
            source = item.get("source")
            source_path = (
                Path(str(source.get("path")))
                if isinstance(source, dict) and source.get("path")
                else None
            )
            if (
                source_path is None
                or not isinstance(source, dict)
                or not fingerprint_matches(source_path, source)
            ):
                error = tr(
                    language,
                    "recovery_source_changed",
                    name=str(item.get("name") or item_index),
                )
                source_errors[item_index] = error
                item["source_state"] = "changed_or_missing"
                failure_entry = {
                    "item_index": item_index,
                    "stage": "source",
                    "message": error,
                    "recorded_at": datetime.now().astimezone().isoformat(),
                }
                if not any(
                    isinstance(entry, dict)
                    and entry.get("stage") == "source"
                    and entry.get("message") == error
                    for entry in item.setdefault("failures", [])
                ):
                    item["failures"].append(failure_entry.copy())
                    batch_state.setdefault("failures", []).append(failure_entry)
            else:
                item["source_state"] = "valid"
        batch_state["status"] = "running"
        batch_state["cancelled"] = False
        write_batch_state(manifest_path, batch_state)
    else:
        batch_id = f"{datetime.now():%Y%m%d_%H%M%S}_{uuid4().hex[:6]}"
        batch_dir = GRADIO_OUTPUT_DIR / f"processed_{batch_id}"
        batch_dir.mkdir(parents=True, exist_ok=False)
        manifest_path = batch_dir / _RECOVERY_MANIFEST_NAME
        try:
            planned_items, _ = _new_recovery_items(
                input_paths,
                batch_dir,
                output_quality=selected_quality,
                watermark_removal=watermark_removal,
                nvidia_requested=nvidia_requested,
                nvidia_cleanup=selected_nvidia_cleanup,
                nvidia_upscale_enabled=selected_nvidia_upscale,
            )
            batch_state = new_batch_state(
                batch_id=batch_id,
                batch_dir=batch_dir,
                settings=_recovery_settings(
                    cleaner_type=cleaner_type,
                    language=language,
                    output_quality=selected_quality,
                    accept_noncommercial=bool(accept_noncommercial),
                    postprocess=selected_postprocess,
                    mask_coverage=selected_mask_coverage,
                    nvidia_target=selected_nvidia_target,
                    nvidia_quality=selected_nvidia_quality,
                    nvidia_cleanup=selected_nvidia_cleanup,
                    nvidia_cleanup_strength=selected_nvidia_cleanup_strength,
                    nvidia_upscale_enabled=selected_nvidia_upscale,
                    nvidia_codec=selected_nvidia_codec,
                    accept_nvidia_terms=bool(accept_nvidia_terms),
                    watermark_removal=watermark_removal,
                ),
                items=planned_items,
            )
            write_batch_state(manifest_path, batch_state)
        except Exception as exc:
            error_message = tr(
                language,
                "queue_start_failed",
                error=str(exc),
            )
            yield [], str(batch_dir.resolve()), error_message
            return
    assert batch_state is not None
    assert manifest_path is not None
    folder_text = str(batch_dir.resolve())
    record_run_event(
        "batch_resume" if is_recovery else "batch_start",
        batch_id=batch_id,
        item_total=total_videos,
        cleaner=cleaner_type,
        output_quality=selected_quality.value,
        mask_coverage=selected_mask_coverage.value,
        postprocess=selected_postprocess.value,
        watermark_removal=watermark_removal,
    )
    set_run_activity(
        "batch_resume" if is_recovery else "batch_start",
        batch_id=batch_id,
        item_total=total_videos,
        cleaner=cleaner_type,
        postprocess=selected_postprocess.value,
        watermark_removal=watermark_removal,
    )
    logger.info(
        "[BATCH {}] {} | items={} | cleaner={} | output={} | "
        "mask={} | postprocess={} | watermark_removal={}",
        batch_id,
        "RESUME" if is_recovery else "START",
        total_videos,
        cleaner_type,
        selected_quality.value,
        selected_mask_coverage.value,
        selected_postprocess.value,
        watermark_removal,
    )

    yield (
        [
            str(path)
            for path in _restore_validated_outputs(batch_state)[1]
        ],
        folder_text,
        tr(
            language,
            "recovery_resume_ready" if is_recovery else "queue_ready",
            total=total_videos,
            folder=folder_text,
        ),
    )

    completed_paths, published_paths, _reserved_names = (
        _restore_validated_outputs(batch_state)
    )
    restored_nvidia_paths = [
        output_path
        for item in batch_state["items"]
        if isinstance(item, dict) and item.get("nvidia_state") == "complete"
        for output_path in [_recovery_output_path(item, "nvidia")]
        if output_path is not None
    ]
    failures: list[str] = list(source_errors.values())
    warnings: list[str] = list(recovery_notes)
    selected_cleaner = (
        CleanerType(cleaner_type) if watermark_removal else CleanerType.LAMA
    )
    sora_wm: SoraWM | None = None
    clean_work_pending = watermark_removal and any(
        isinstance(item, dict)
        and item.get("clean_requested")
        and item.get("clean_state") not in {"complete", "skipped"}
        and int(item.get("index", 0)) not in source_errors
        for item in batch_state["items"]
    )
    if clean_work_pending:
        try:
            record_run_event(
                "model_prepare_start",
                batch_id=batch_id,
                cleaner=selected_cleaner.value,
            )
            set_run_activity(
                "model_prepare",
                batch_id=batch_id,
                cleaner=selected_cleaner.value,
                item_total=total_videos,
                postprocess=selected_postprocess.value,
            )
            _prepare_optional_model_pack(
                selected_cleaner,
                accept_noncommercial=bool(accept_noncommercial),
                language=language,
                progress=progress,
            )
            sora_wm = processor.get_sora_wm(selected_cleaner, language)
            if _BATCH_CANCEL_EVENT.is_set():
                raise RuntimeError(tr(language, "batch_cancelled"))
            record_run_event(
                "model_prepare_complete",
                batch_id=batch_id,
                cleaner=selected_cleaner.value,
            )
        except Exception as exc:
            if _BATCH_CANCEL_EVENT.is_set():
                _set_recovery_terminal(
                    manifest_path,
                    batch_state,
                    cancelled=True,
                )
                cancelled_warning = tr(language, "batch_cancelled")
                record_run_event(
                    "batch_cancelled",
                    batch_id=batch_id,
                    completed=len(completed_paths),
                    failed=len(failures),
                    item_total=total_videos,
                )
                set_run_activity(
                    "batch_cancelled",
                    batch_id=batch_id,
                    completed=len(completed_paths),
                    failed=len(failures),
                    item_total=total_videos,
                )
                progress(1.0, desc=cancelled_warning)
                yield (
                    [str(path) for path in published_paths],
                    folder_text,
                    _batch_status(
                        language,
                        completed_paths,
                        total_videos,
                        failures,
                        [*warnings, cancelled_warning],
                        include_cleaning=watermark_removal,
                    ),
                )
                return
            batch_state["status"] = "failed"
            batch_state.setdefault("failures", []).append(
                {
                    "item_index": None,
                    "stage": "setup",
                    "message": str(exc),
                    "recorded_at": datetime.now().astimezone().isoformat(),
                }
            )
            write_batch_state(manifest_path, batch_state)
            error_message = tr(
                language,
                "queue_start_failed",
                error=str(exc),
            )
            record_run_event(
                "batch_setup_failed",
                batch_id=batch_id,
                cleaner=cleaner_type,
                error_type=type(exc).__name__,
                error=str(exc),
            )
            set_run_activity(
                "batch_setup_failed",
                batch_id=batch_id,
                cleaner=cleaner_type,
                error_type=type(exc).__name__,
            )
            logger.opt(exception=exc).error(
                "[BATCH {}] SETUP FAIL | cleaner={} | {}",
                batch_id,
                cleaner_type,
                exc,
            )
            yield (
                [str(path) for path in published_paths],
                folder_text,
                error_message,
            )
            return
    elif not watermark_removal:
        record_run_event(
            "watermark_removal_skipped",
            batch_id=batch_id,
            item_total=total_videos,
            postprocess=selected_postprocess.value,
        )
        set_run_activity(
            "watermark_removal_skipped",
            batch_id=batch_id,
            item_total=total_videos,
            postprocess=selected_postprocess.value,
        )
        logger.info(
            "[BATCH {}] WATERMARK REMOVAL SKIPPED | items={}",
            batch_id,
            total_videos,
        )

    cleaning_inputs = input_paths if watermark_removal else []
    for video_index, input_path in enumerate(cleaning_inputs, start=1):
        recovery_item = _recovery_item(batch_state, video_index)
        if recovery_item.get("clean_state") in {"complete", "skipped"}:
            continue
        if video_index in source_errors:
            continue
        if _BATCH_CANCEL_EVENT.is_set():
            warnings.append(tr(language, "batch_cancelled"))
            break
        output_path = _recovery_output_path(recovery_item, "clean")
        if output_path is None:
            error = f"Recovery manifest has no clean output for {input_path.name}"
            failures.append(f"{input_path.name}: {error}")
            set_stage_state(
                batch_state,
                video_index,
                "clean",
                "failed",
                error=error,
            )
            write_batch_state(manifest_path, batch_state)
            continue
        set_stage_state(batch_state, video_index, "clean", "running")
        write_batch_state(manifest_path, batch_state)
        diagnostic_phase: str | None = None
        diagnostic_activity_at = 0.0
        diagnostic_activity_bucket = -1
        record_run_event(
            "item_start",
            batch_id=batch_id,
            cleaner=selected_cleaner.value,
            item_name=input_path.name,
            item_index=video_index,
            item_total=total_videos,
        )
        set_run_activity(
            "item_start",
            batch_id=batch_id,
            cleaner=selected_cleaner.value,
            item_name=input_path.name,
            item_index=video_index,
            item_total=total_videos,
            postprocess=selected_postprocess.value,
        )
        logger.info(
            "[BATCH {}] ITEM START [{}/{}] | {}",
            batch_id,
            video_index,
            total_videos,
            input_path.name,
        )

        def update_progress(
            pct: int,
            current_index: int = video_index,
            current_name: str = input_path.name,
        ):
            nonlocal diagnostic_activity_at, diagnostic_activity_bucket
            nonlocal diagnostic_phase
            if _BATCH_CANCEL_EVENT.is_set():
                raise RuntimeError(tr(language, "batch_cancelled"))
            pct = max(0, min(int(pct), 100))
            phase = (
                "detect_watermark"
                if pct < 50
                else "remove_watermark"
                if pct < 95
                else "preserve_audio_metadata"
            )
            phase_changed = phase != diagnostic_phase
            if phase_changed:
                diagnostic_phase = phase
                record_run_event(
                    "item_phase",
                    batch_id=batch_id,
                    phase=phase,
                    cleaner=selected_cleaner.value,
                    item_name=current_name,
                    item_index=current_index,
                    item_total=total_videos,
                    percent=pct,
                )
            activity_now = monotonic()
            activity_bucket = pct // 5
            if (
                phase_changed
                or activity_bucket != diagnostic_activity_bucket
                or activity_now - diagnostic_activity_at >= 30.0
            ):
                diagnostic_activity_at = activity_now
                diagnostic_activity_bucket = activity_bucket
                set_run_activity(
                    phase,
                    batch_id=batch_id,
                    cleaner=selected_cleaner.value,
                    item_name=current_name,
                    item_index=current_index,
                    item_total=total_videos,
                    percent=pct,
                    postprocess=selected_postprocess.value,
                )
            overall_progress = cleaning_progress_weight * (
                ((current_index - 1) + pct / 100) / total_videos
            )
            progress(
                overall_progress,
                desc=(
                    f"[{current_index}/{total_videos}] {current_name}: "
                    f"{_progress_phase(pct, language)}... {pct}%"
                ),
            )

        progress(
            cleaning_progress_weight
            * ((video_index - 1) / total_videos),
            desc=tr(
                language,
                "progress_start",
                index=video_index,
                total=total_videos,
                name=input_path.name,
            ),
        )

        try:
            assert sora_wm is not None
            sora_wm.run(
                input_path,
                output_path,
                progress_callback=update_progress,
                output_quality=selected_quality,
                mask_coverage=selected_mask_coverage,
                cancel_event=_BATCH_CANCEL_EVENT,
            )
            set_stage_state(
                batch_state,
                video_index,
                "clean",
                "complete",
                output_path=output_path,
            )
            write_batch_state(manifest_path, batch_state)
            completed_paths.append(output_path)
            published_paths.append(output_path)
            record_run_event(
                "item_complete",
                batch_id=batch_id,
                cleaner=selected_cleaner.value,
                item_name=input_path.name,
                output_name=output_path.name,
                item_index=video_index,
                item_total=total_videos,
            )
            set_run_activity(
                "item_complete",
                batch_id=batch_id,
                cleaner=selected_cleaner.value,
                item_name=input_path.name,
                output_name=output_path.name,
                item_index=video_index,
                item_total=total_videos,
            )
            logger.info(
                "[BATCH {}] ITEM DONE [{}/{}] | {}",
                batch_id,
                video_index,
                total_videos,
                output_path.name,
            )
            item_status = tr(
                language,
                "item_complete",
                index=video_index,
                total=total_videos,
                output=output_path.name,
                completed=len(completed_paths),
                failed=len(failures),
            )
        except AudioMergeError as exc:
            recovered_path = _rename_recovery_output(
                exc.recovery_path,
                output_path,
            )
            completed_paths.append(recovered_path)
            published_paths.append(recovered_path)
            record_run_event(
                "item_audio_recovery",
                batch_id=batch_id,
                cleaner=selected_cleaner.value,
                item_name=input_path.name,
                output_name=recovered_path.name,
                item_index=video_index,
                item_total=total_videos,
                error_type=(
                    type(exc.__cause__).__name__
                    if exc.__cause__ is not None
                    else type(exc).__name__
                ),
                error=str(exc.__cause__ or exc),
            )
            set_run_activity(
                "item_audio_recovery",
                batch_id=batch_id,
                cleaner=selected_cleaner.value,
                item_name=input_path.name,
                output_name=recovered_path.name,
                item_index=video_index,
                item_total=total_videos,
            )
            logger.warning(
                "[BATCH {}] ITEM AUDIO WARNING [{}/{}] | {} | {}",
                batch_id,
                video_index,
                total_videos,
                recovered_path.name,
                exc,
            )
            warnings.append(
                tr(
                    language,
                    "audio_warning_detail",
                    name=input_path.name,
                )
            )
            set_stage_state(
                batch_state,
                video_index,
                "clean",
                "complete",
                output_path=recovered_path,
                warning=str(exc),
            )
            write_batch_state(manifest_path, batch_state)
            item_status = tr(
                language,
                "item_audio_warning",
                index=video_index,
                total=total_videos,
                output=recovered_path.name,
                completed=len(completed_paths),
                failed=len(failures),
            )
        except Exception as exc:
            with suppress(OSError):
                output_path.unlink()
            if _BATCH_CANCEL_EVENT.is_set():
                set_stage_state(
                    batch_state,
                    video_index,
                    "clean",
                    "interrupted",
                )
                write_batch_state(manifest_path, batch_state)
                cancelled_warning = tr(language, "batch_cancelled")
                if cancelled_warning not in warnings:
                    warnings.append(cancelled_warning)
                item_status = cancelled_warning
                yield (
                    [str(path) for path in published_paths],
                    folder_text,
                    item_status,
                )
                break
            failure = f"{input_path.name}: {exc}"
            failures.append(failure)
            set_stage_state(
                batch_state,
                video_index,
                "clean",
                "failed",
                error=str(exc),
            )
            write_batch_state(manifest_path, batch_state)
            record_run_event(
                "item_failed",
                batch_id=batch_id,
                cleaner=selected_cleaner.value,
                item_name=input_path.name,
                item_index=video_index,
                item_total=total_videos,
                error_type=type(exc).__name__,
                error=str(exc),
            )
            set_run_activity(
                "item_failed",
                batch_id=batch_id,
                cleaner=selected_cleaner.value,
                item_name=input_path.name,
                item_index=video_index,
                item_total=total_videos,
                error_type=type(exc).__name__,
            )
            logger.opt(exception=exc).error(
                "[BATCH {}] ITEM FAIL [{}/{}] | {} | {}",
                batch_id,
                video_index,
                total_videos,
                input_path.name,
                exc,
            )
            item_status = tr(
                language,
                "item_failed",
                index=video_index,
                total=total_videos,
                name=input_path.name,
                error=str(exc),
                completed=len(completed_paths),
                failed=len(failures),
            )

        yield (
            [str(path) for path in published_paths],
            folder_text,
            item_status,
        )

    if _BATCH_CANCEL_EVENT.is_set():
        _set_recovery_terminal(
            manifest_path,
            batch_state,
            cancelled=True,
        )
        record_run_event(
            "batch_cancelled",
            batch_id=batch_id,
            completed=len(completed_paths),
            failed=len(failures),
            item_total=total_videos,
        )
        set_run_activity(
            "batch_cancelled",
            batch_id=batch_id,
            completed=len(completed_paths),
            failed=len(failures),
            item_total=total_videos,
        )
        logger.warning(
            "[BATCH {}] CANCELLED | completed={} | failed={} | total={}",
            batch_id,
            len(completed_paths),
            len(failures),
            total_videos,
        )
        progress(1.0, desc=tr(language, "batch_cancelled"))
        yield (
            [str(path) for path in published_paths],
            folder_text,
            _batch_status(
                language,
                completed_paths,
                total_videos,
                failures,
                warnings,
                include_cleaning=watermark_removal,
            ),
        )
        return

    if selected_postprocess == PostProcess.NONE:
        _set_recovery_terminal(
            manifest_path,
            batch_state,
            cancelled=False,
        )
        clean_terminal_event = (
            "batch_complete"
            if batch_state["status"] == "complete"
            else "batch_failed"
        )
        record_run_event(
            clean_terminal_event,
            batch_id=batch_id,
            completed=len(completed_paths),
            failed=len(failures),
            item_total=total_videos,
            postprocess=selected_postprocess.value,
        )
        set_run_activity(
            clean_terminal_event,
            batch_id=batch_id,
            completed=len(completed_paths),
            failed=len(failures),
            item_total=total_videos,
        )
        logger.info(
            "[BATCH {}] {} | completed={} | failed={} | total={}",
            batch_id,
            "COMPLETE" if batch_state["status"] == "complete" else "INCOMPLETE",
            len(completed_paths),
            len(failures),
            total_videos,
        )
        progress(1.0, desc=tr(language, "progress_complete"))
        yield (
            [str(path) for path in published_paths],
            folder_text,
            _batch_status(
                language,
                completed_paths,
                total_videos,
                failures,
                warnings,
            ),
        )
        return

    # Remove any active cleaner graph before the isolated NVIDIA VFX worker
    # creates its own CUDA context. Direct-upscale mode never loads a cleaner,
    # but it may inherit one cached by an earlier batch in this server process.
    if watermark_removal:
        progress(0.56, desc=tr(language, "phase_release_cleaner"))
        record_run_event(
            "cleaner_release_start",
            batch_id=batch_id,
            cleaner=selected_cleaner.value,
        )
        set_run_activity(
            "cleaner_release",
            batch_id=batch_id,
            cleaner=selected_cleaner.value,
            postprocess=selected_postprocess.value,
        )
        sora_wm = None
        processor.release()
        record_run_event(
            "cleaner_release_complete",
            batch_id=batch_id,
            cleaner=selected_cleaner.value,
        )
    else:
        progress(0.02, desc=tr(language, "phase_release_cleaner"))
        cached_cleaner = (
            processor.cleaner_type.value
            if processor.cleaner_type is not None
            else "unknown"
        )
        record_run_event(
            "pre_upscale_release_start",
            batch_id=batch_id,
            cleaner=cached_cleaner,
        )
        set_run_activity(
            "pre_upscale_release",
            batch_id=batch_id,
            cleaner=cached_cleaner,
            postprocess=selected_postprocess.value,
        )
        processor.release()
        record_run_event(
            "pre_upscale_release_complete",
            batch_id=batch_id,
            cleaner=cached_cleaner,
        )

    from sorawm.nvidia_vsr import (
        NvidiaVSRJob,
        nvidia_vsr_candidate,
        target_dimensions,
    )

    upscale_jobs: list[NvidiaVSRJob] = []
    upscale_job_items: dict[str, int] = {}
    upscale_failures: list[str] = []
    upscale_candidates: list[tuple[int, Path, dict[str, object]]] = []
    for item in batch_state["items"]:
        if not isinstance(item, dict) or not item.get("nvidia_requested"):
            continue
        candidate_index = int(item.get("index", 0))
        if item.get("nvidia_state") in {"complete", "skipped"}:
            continue
        if candidate_index in source_errors:
            continue
        if watermark_removal:
            if item.get("clean_state") != "complete":
                continue
            clean_path = _recovery_output_path(item, "clean")
        else:
            source = item.get("source")
            clean_path = (
                Path(str(source.get("path")))
                if isinstance(source, dict) and source.get("path")
                else None
            )
        if clean_path is not None:
            upscale_candidates.append((candidate_index, clean_path, item))
    for candidate_index, clean_path, recovery_item in upscale_candidates:
        if _BATCH_CANCEL_EVENT.is_set():
            break
        try:
            eligible, details = nvidia_vsr_candidate(
                clean_path,
                target=selected_nvidia_target.value,
                upscale_enabled=selected_nvidia_upscale,
                cleanup_mode=selected_nvidia_cleanup.value,
                cancel_event=_BATCH_CANCEL_EVENT,
            )
            effective_upscale = selected_nvidia_upscale
            if (
                eligible
                and selected_nvidia_upscale
                and selected_nvidia_cleanup != NvidiaCleanupMode.OFF
            ):
                output_width, output_height, _ = target_dimensions(
                    details,
                    selected_nvidia_target.value,
                )
                if (
                    output_width <= details.width
                    and output_height <= details.height
                ):
                    effective_upscale = False
                    warning = tr(
                        language,
                        "nvidia_upscale_omitted_native",
                        name=clean_path.name,
                        width=details.width,
                        height=details.height,
                    )
                    warnings.append(warning)
                    old_output = _recovery_output_path(
                        recovery_item,
                        "nvidia",
                    )
                    if old_output is not None:
                        _reserved_names.discard(old_output.name.casefold())
                    actual_output = _next_nvidia_output_path(
                        batch_dir,
                        clean_path,
                        candidate_index,
                        cleanup_mode=selected_nvidia_cleanup,
                        upscale_enabled=False,
                        reserved_names=_reserved_names,
                    )
                    intended_outputs = recovery_item.get("intended_outputs")
                    if not isinstance(intended_outputs, dict):
                        raise ValueError(
                            "Recovery manifest has invalid intended outputs"
                        )
                    intended_outputs["nvidia"] = str(actual_output.resolve())
                    recovery_item["nvidia_effective_upscale"] = False
                    existing_warnings = recovery_item.setdefault(
                        "warnings",
                        [],
                    )
                    if not any(
                        isinstance(entry, dict)
                        and entry.get("message") == warning
                        for entry in existing_warnings
                    ):
                        warning_entry = {
                            "item_index": candidate_index,
                            "stage": "nvidia",
                            "message": warning,
                            "recorded_at": (
                                datetime.now().astimezone().isoformat()
                            ),
                        }
                        existing_warnings.append(warning_entry.copy())
                        batch_state.setdefault("warnings", []).append(
                            warning_entry
                        )
                    write_batch_state(manifest_path, batch_state)
            if not eligible:
                if details.probable_vfr:
                    warning_key = "upscale_skipped_vfr"
                    warning_values = {}
                elif not details.is_sdr_8bit:
                    warning_key = "upscale_skipped_hdr"
                    warning_values = {}
                elif details.has_rotation:
                    warning_key = "upscale_skipped_rotation"
                    warning_values = {}
                elif not details.has_square_pixels:
                    warning_key = "upscale_skipped_sar"
                    warning_values = {
                        "sar": details.sample_aspect_ratio,
                    }
                else:
                    warning_key = "upscale_skipped_resolution"
                    warning_values = {
                        "width": details.width,
                        "height": details.height,
                    }
                warnings.append(
                    tr(
                        language,
                        warning_key,
                        name=clean_path.name,
                        **warning_values,
                    )
                )
                set_stage_state(
                    batch_state,
                    candidate_index,
                    "nvidia",
                    "skipped",
                    warning=warnings[-1],
                )
                write_batch_state(manifest_path, batch_state)
                continue
            output_path = _recovery_output_path(recovery_item, "nvidia")
            if output_path is None:
                raise ValueError(
                    f"Recovery manifest has no NVIDIA output for {clean_path.name}"
                )
            token = f"video-{candidate_index:04d}"
            upscale_jobs.append(
                NvidiaVSRJob(
                    token=token,
                    input_path=clean_path,
                    output_path=output_path,
                    target=selected_nvidia_target.value,
                    quality=selected_nvidia_quality.value,
                    cleanup_mode=selected_nvidia_cleanup.value,
                    cleanup_strength=selected_nvidia_cleanup_strength.value,
                    upscale_enabled=effective_upscale,
                    codec=selected_nvidia_codec.value,
                )
            )
            upscale_job_items[token] = candidate_index
            set_stage_state(
                batch_state,
                candidate_index,
                "nvidia",
                "running",
            )
            write_batch_state(manifest_path, batch_state)
        except Exception as exc:
            if _BATCH_CANCEL_EVENT.is_set():
                break
            upscale_failures.append(f"{clean_path.name}: {exc}")
            set_stage_state(
                batch_state,
                candidate_index,
                "nvidia",
                "failed",
                error=str(exc),
            )
            write_batch_state(manifest_path, batch_state)
            record_run_event(
                "upscale_candidate_failed",
                batch_id=batch_id,
                postprocess=selected_postprocess.value,
                item_name=clean_path.name,
                item_index=candidate_index,
                item_total=len(upscale_candidates),
                error_type=type(exc).__name__,
                error=str(exc),
            )
            set_run_activity(
                "upscale_candidate_failed",
                batch_id=batch_id,
                postprocess=selected_postprocess.value,
                item_name=clean_path.name,
                item_index=candidate_index,
                item_total=len(upscale_candidates),
                error_type=type(exc).__name__,
            )
            logger.opt(exception=exc).error(
                "[BATCH {}] UPSCALE CANDIDATE FAIL [{}/{}] | {} | {}",
                batch_id,
                candidate_index,
                len(upscale_candidates),
                clean_path.name,
                exc,
            )
            continue

    if _BATCH_CANCEL_EVENT.is_set():
        _set_recovery_terminal(
            manifest_path,
            batch_state,
            cancelled=True,
        )
        cancelled_warning = tr(language, "batch_cancelled")
        if cancelled_warning not in warnings:
            warnings.append(cancelled_warning)
        eligible_total = len(restored_nvidia_paths) + len(upscale_jobs)
        record_run_event(
            "batch_cancelled",
            batch_id=batch_id,
            completed=len(completed_paths),
            failed=len(failures),
            item_total=total_videos,
            postprocess=selected_postprocess.value,
            watermark_removal=watermark_removal,
            upscale_completed=len(restored_nvidia_paths),
            upscale_failed=len(upscale_failures),
            upscale_total=eligible_total,
        )
        set_run_activity(
            "batch_cancelled",
            batch_id=batch_id,
            completed=len(completed_paths),
            failed=len(failures),
            item_total=total_videos,
            postprocess=selected_postprocess.value,
            watermark_removal=watermark_removal,
            upscale_completed=len(restored_nvidia_paths),
            upscale_failed=len(upscale_failures),
            upscale_total=eligible_total,
        )
        logger.warning(
            "[BATCH {}] CANCELLED BEFORE UPSCALE | eligible={}",
            batch_id,
            eligible_total,
        )
        progress(1.0, desc=cancelled_warning)
        yield (
            [str(path) for path in published_paths],
            folder_text,
            _batch_status(
                language,
                completed_paths,
                total_videos,
                failures,
                warnings,
                include_cleaning=watermark_removal,
                upscale_total=eligible_total,
                upscale_completed=len(restored_nvidia_paths),
                upscale_failures=upscale_failures,
            ),
        )
        return

    pending_upscale_total = len(upscale_jobs)
    restored_upscale_total = len(restored_nvidia_paths)
    upscale_total = restored_upscale_total + pending_upscale_total
    upscale_console = _NvidiaVSRConsoleReporter(upscale_jobs, batch_dir)
    if upscale_jobs:
        _call_nvidia_console_reporter(upscale_console.start)
    phase_status = tr(
        language,
        (
            "upscale_phase_start"
            if watermark_removal
            else "upscale_only_phase_start"
        ),
        total=upscale_total,
    )
    yield (
        [str(path) for path in published_paths],
        folder_text,
        phase_status,
    )

    if upscale_jobs:
        try:
            record_run_event(
                "upscaler_prepare_start",
                batch_id=batch_id,
                postprocess=selected_postprocess.value,
                item_total=upscale_total,
            )
            set_run_activity(
                "upscaler_prepare",
                batch_id=batch_id,
                postprocess=selected_postprocess.value,
                item_total=upscale_total,
            )
            progress(
                upscale_prepare_progress,
                desc=tr(language, "phase_prepare_upscaler"),
            )
            _prepare_postprocess_runtime(
                selected_postprocess,
                accept_nvidia_terms=bool(accept_nvidia_terms),
                language=language,
                progress=progress,
                progress_start=upscale_prepare_progress,
                progress_span=(
                    upscale_run_progress_start - upscale_prepare_progress
                ),
            )
            record_run_event(
                "upscaler_prepare_complete",
                batch_id=batch_id,
                postprocess=selected_postprocess.value,
                item_total=upscale_total,
            )
        except Exception as exc:
            if _BATCH_CANCEL_EVENT.is_set():
                _set_recovery_terminal(
                    manifest_path,
                    batch_state,
                    cancelled=True,
                )
                _call_nvidia_console_reporter(upscale_console.finish)
                cancelled_warning = tr(language, "batch_cancelled")
                if cancelled_warning not in warnings:
                    warnings.append(cancelled_warning)
                record_run_event(
                    "batch_cancelled",
                    batch_id=batch_id,
                    completed=len(completed_paths),
                    failed=len(failures),
                    item_total=total_videos,
                    postprocess=selected_postprocess.value,
                    watermark_removal=watermark_removal,
                    upscale_completed=restored_upscale_total,
                    upscale_failed=0,
                    upscale_total=upscale_total,
                )
                set_run_activity(
                    "batch_cancelled",
                    batch_id=batch_id,
                    completed=len(completed_paths),
                    failed=len(failures),
                    item_total=total_videos,
                    postprocess=selected_postprocess.value,
                    watermark_removal=watermark_removal,
                    upscale_completed=restored_upscale_total,
                    upscale_failed=0,
                    upscale_total=upscale_total,
                )
                logger.warning(
                    "[BATCH {}] CANCELLED DURING UPSCALER SETUP | {}",
                    batch_id,
                    exc,
                )
                progress(1.0, desc=cancelled_warning)
                yield (
                    [str(path) for path in published_paths],
                    folder_text,
                    _batch_status(
                        language,
                        completed_paths,
                        total_videos,
                        failures,
                        warnings,
                        include_cleaning=watermark_removal,
                        upscale_total=upscale_total,
                        upscale_completed=restored_upscale_total,
                    ),
                )
                return
            for job in upscale_jobs:
                set_stage_state(
                    batch_state,
                    upscale_job_items[job.token],
                    "nvidia",
                    "failed",
                    error=str(exc),
                )
            _set_recovery_terminal(
                manifest_path,
                batch_state,
                cancelled=False,
            )
            upscale_failures.append(str(exc))
            _call_nvidia_console_reporter(
                upscale_console.report_setup_failure,
                exc,
            )
            _call_nvidia_console_reporter(upscale_console.finish)
            record_run_event(
                "upscaler_setup_failed",
                batch_id=batch_id,
                postprocess=selected_postprocess.value,
                error_type=type(exc).__name__,
                error=str(exc),
            )
            set_run_activity(
                "upscaler_setup_failed",
                batch_id=batch_id,
                postprocess=selected_postprocess.value,
                error_type=type(exc).__name__,
            )
            logger.opt(exception=exc).error(
                "[BATCH {}] UPSCALER SETUP FAIL | {}",
                batch_id,
                exc,
            )
            setup_error = tr(
                language,
                "upscale_setup_failed",
                error=str(exc),
            )
            print(setup_error)
            progress(1.0, desc=tr(language, "progress_complete"))
            yield (
                [str(path) for path in published_paths],
                folder_text,
                _batch_status(
                    language,
                    completed_paths,
                    total_videos,
                    failures,
                    warnings,
                    include_cleaning=watermark_removal,
                    upscale_total=upscale_total,
                    upscale_completed=restored_upscale_total,
                    upscale_failures=upscale_failures,
                ),
            )
            return

    upscaled_paths: list[Path] = list(restored_nvidia_paths)
    if upscale_jobs:
        from sorawm.nvidia_vsr import run_nvidia_vsr_batch

        def report_upscale_event(event: dict[str, object]) -> None:
            _call_nvidia_console_reporter(
                upscale_console.handle_event,
                event,
            )
            event_name = event.get("event")
            if event_name not in {"item_start", "heartbeat"}:
                return
            worker_index = _nvidia_event_int(event, "index", 1, minimum=1)
            worker_total = _nvidia_event_int(
                event,
                "total",
                max(pending_upscale_total, 1),
                minimum=1,
            )
            worker_index = min(worker_index, worker_total)
            active_job = (
                upscale_jobs[worker_index - 1]
                if 0 < worker_index <= len(upscale_jobs)
                else None
            )
            index = restored_upscale_total + worker_index
            total = max(upscale_total, 1)
            elapsed_suffix = ""
            elapsed = 0
            if event_name == "heartbeat":
                elapsed = _nvidia_event_int(
                    event,
                    "elapsed_seconds",
                    0,
                    minimum=0,
                )
                elapsed_suffix = f" ({elapsed // 60:02d}:{elapsed % 60:02d})"
            if event_name == "item_start":
                record_run_event(
                    "upscale_item_start",
                    batch_id=batch_id,
                    postprocess=selected_postprocess.value,
                    item_name=(
                        active_job.input_path.name
                        if active_job is not None
                        else None
                    ),
                    item_index=index,
                    item_total=total,
                )
            set_run_activity(
                "upscale_item",
                batch_id=batch_id,
                postprocess=selected_postprocess.value,
                item_name=(
                    active_job.input_path.name
                    if active_job is not None
                    else None
                ),
                item_index=index,
                item_total=total,
                elapsed_seconds=elapsed,
            )
            progress(
                upscale_run_progress_start
                + (1.0 - upscale_run_progress_start)
                * ((index - 1) / total),
                desc=(
                    f"[{index}/{total}] "
                    f"{tr(language, 'phase_upscale')}{elapsed_suffix}"
                ),
            )

        for outcome_index, outcome in enumerate(
            run_nvidia_vsr_batch(
                upscale_jobs,
                event_callback=report_upscale_event,
                cancel_event=_BATCH_CANCEL_EVENT,
            ),
            start=1,
        ):
            displayed_outcome_index = restored_upscale_total + outcome_index
            set_run_activity(
                "upscale_item",
                batch_id=batch_id,
                postprocess=selected_postprocess.value,
                item_name=outcome.job.input_path.name,
                item_index=displayed_outcome_index,
                item_total=upscale_total,
            )
            _call_nvidia_console_reporter(
                upscale_console.report_outcome,
                outcome,
            )
            progress(
                upscale_run_progress_start
                + (1.0 - upscale_run_progress_start)
                * (
                    min(displayed_outcome_index, upscale_total)
                    / max(upscale_total, 1)
                ),
                desc=tr(language, "phase_upscale"),
            )
            if outcome.success:
                assert outcome.output_path is not None
                set_stage_state(
                    batch_state,
                    upscale_job_items[outcome.job.token],
                    "nvidia",
                    "complete",
                    output_path=outcome.output_path,
                    warning=outcome.warning,
                )
                write_batch_state(manifest_path, batch_state)
                upscaled_paths.append(outcome.output_path)
                published_paths.append(outcome.output_path)
                record_run_event(
                    "upscale_item_complete",
                    batch_id=batch_id,
                    postprocess=selected_postprocess.value,
                    item_name=outcome.job.input_path.name,
                    output_name=outcome.output_path.name,
                    item_index=displayed_outcome_index,
                    item_total=upscale_total,
                )
                if outcome.warning:
                    warnings.append(
                        tr(
                            language,
                            "upscale_mux_warning",
                            name=outcome.job.input_path.name,
                            details=outcome.warning,
                        )
                    )
                item_status = tr(
                    language,
                    "item_upscale_complete",
                    index=displayed_outcome_index,
                    total=upscale_total,
                    output=outcome.output_path.name,
                )
            else:
                failure = (
                    f"{outcome.job.input_path.name}: "
                    f"{outcome.error or 'unknown NVIDIA VSR error'}"
                )
                upscale_failures.append(failure)
                set_stage_state(
                    batch_state,
                    upscale_job_items[outcome.job.token],
                    "nvidia",
                    (
                        "interrupted"
                        if _BATCH_CANCEL_EVENT.is_set()
                        else "failed"
                    ),
                    error=outcome.error or "unknown NVIDIA VSR error",
                )
                write_batch_state(manifest_path, batch_state)
                record_run_event(
                    "upscale_item_failed",
                    batch_id=batch_id,
                    postprocess=selected_postprocess.value,
                    item_name=outcome.job.input_path.name,
                    item_index=displayed_outcome_index,
                    item_total=upscale_total,
                    error=outcome.error or "unknown NVIDIA VSR error",
                )
                item_status = tr(
                    language,
                    "item_upscale_failed",
                    index=displayed_outcome_index,
                    total=upscale_total,
                    name=outcome.job.input_path.name,
                    error=outcome.error or "unknown NVIDIA VSR error",
                )
            yield (
                [str(path) for path in published_paths],
                folder_text,
                item_status,
            )

    if upscale_jobs:
        _call_nvidia_console_reporter(upscale_console.finish)
    postprocess_cancelled = _BATCH_CANCEL_EVENT.is_set()
    if postprocess_cancelled:
        cancelled_warning = tr(language, "batch_cancelled")
        if cancelled_warning not in warnings:
            warnings.append(cancelled_warning)
    _set_recovery_terminal(
        manifest_path,
        batch_state,
        cancelled=postprocess_cancelled,
    )
    terminal_event = (
        "batch_cancelled"
        if postprocess_cancelled
        else "batch_complete"
        if batch_state["status"] == "complete"
        else "batch_failed"
    )
    record_run_event(
        terminal_event,
        batch_id=batch_id,
        completed=len(completed_paths),
        failed=len(failures),
        item_total=total_videos,
        postprocess=selected_postprocess.value,
        watermark_removal=watermark_removal,
        upscale_completed=len(upscaled_paths),
        upscale_failed=len(upscale_failures),
        upscale_total=upscale_total,
    )
    set_run_activity(
        terminal_event,
        batch_id=batch_id,
        completed=len(completed_paths),
        failed=len(failures),
        item_total=total_videos,
        postprocess=selected_postprocess.value,
        watermark_removal=watermark_removal,
        upscale_completed=len(upscaled_paths),
        upscale_failed=len(upscale_failures),
        upscale_total=upscale_total,
    )
    terminal_log = logger.warning if postprocess_cancelled else logger.info
    terminal_label = (
        "CANCELLED"
        if postprocess_cancelled
        else "COMPLETE"
        if batch_state["status"] == "complete"
        else "INCOMPLETE"
    )
    if watermark_removal:
        terminal_log(
            "[BATCH {}] {} | clean={}/{} | upscale={}/{} | "
            "clean_failures={} | upscale_failures={}",
            batch_id,
            terminal_label,
            len(completed_paths),
            total_videos,
            len(upscaled_paths),
            upscale_total,
            len(failures),
            len(upscale_failures),
        )
    else:
        terminal_log(
            "[BATCH {}] {} | clean=skipped | upscale={}/{} | "
            "upscale_failures={}",
            batch_id,
            terminal_label,
            len(upscaled_paths),
            upscale_total,
            len(upscale_failures),
        )
    progress(
        1.0,
        desc=tr(
            language,
            "batch_cancelled" if postprocess_cancelled else "progress_complete",
        ),
    )
    yield (
        [str(path) for path in published_paths],
        folder_text,
        _batch_status(
            language,
            completed_paths,
            total_videos,
            failures,
            warnings,
            include_cleaning=watermark_removal,
            upscale_total=upscale_total,
            upscale_completed=len(upscaled_paths),
            upscale_failures=upscale_failures,
        ),
    )


def _recoverable_batch_choices(language: str) -> list[tuple[str, str]]:
    """Return localized labels with stable absolute manifest-path values."""

    language = normalize_language(language)
    return [
        (
            tr(
                language,
                "recovery_choice",
                batch_id=batch.batch_id,
                updated_at=batch.updated_at,
                pending=batch.pending_items,
                total=batch.total_items,
            ),
            str(batch.manifest_path),
        )
        for batch in list_recoverable_batches(GRADIO_OUTPUT_DIR)
    ]


def refresh_recovery_panel(
    language: str = DEFAULT_LANGUAGE,
    selected_manifest: str | None = None,
):
    """Refresh the launch-time recovery panel without starting any work."""

    language = normalize_language(language)
    choices = _recoverable_batch_choices(language)
    values = {value for _, value in choices}
    selected = (
        selected_manifest
        if selected_manifest in values
        else choices[0][1]
        if choices
        else None
    )
    return (
        gr.update(visible=bool(choices)),
        (
            f"{tr(language, 'recovery_heading')}\n\n"
            f"{tr(language, 'recovery_help')}"
        ),
        gr.update(
            choices=choices,
            value=selected,
            label=tr(language, "recovery_select_label"),
        ),
        gr.update(value=tr(language, "recovery_resume_button")),
        gr.update(value=tr(language, "recovery_dismiss_button")),
    )


def resume_interrupted_batch(
    manifest_path: str | None,
    language: str = DEFAULT_LANGUAGE,
    progress=gr.Progress(),
):
    """Manually resume exactly one persisted batch."""

    language = normalize_language(language)
    if not manifest_path:
        panel, _, selector, _, _ = refresh_recovery_panel(language)
        yield (
            [],
            str(GRADIO_OUTPUT_DIR.resolve()),
            tr(language, "recovery_none"),
            panel,
            selector,
        )
        return
    for outputs, folder, status in process_batch_videos(
        None,
        language=language,
        progress=progress,
        recovery_manifest=manifest_path,
    ):
        panel, _, selector, _, _ = refresh_recovery_panel(
            language,
            manifest_path,
        )
        yield outputs, folder, status, panel, selector


def dismiss_interrupted_batch(
    manifest_path: str | None,
    language: str = DEFAULT_LANGUAGE,
):
    """Abandon one recovery record while preserving every user file."""

    language = normalize_language(language)
    if manifest_path:
        try:
            mark_abandoned(Path(manifest_path))
            status = tr(language, "recovery_dismissed")
        except (OSError, TypeError, UnicodeError, ValueError) as exc:
            status = tr(language, "recovery_resume_failed", error=str(exc))
    else:
        status = tr(language, "recovery_none")
    panel, _, selector, _, _ = refresh_recovery_panel(language)
    return panel, selector, status


def _processing_started(language: str = DEFAULT_LANGUAGE):
    """Disable duplicate starts and enable Stop for active work."""

    language = normalize_language(language)
    # Clear stale state before Stop becomes interactive. Clearing inside the
    # queued generator would erase a user's click made during queue startup.
    _BATCH_CANCEL_EVENT.clear()
    return (
        gr.update(interactive=False),
        gr.update(
            value=tr(language, "stop_button"),
            interactive=True,
        ),
    )


def _processing_finished(language: str = DEFAULT_LANGUAGE):
    """Restore batch controls after a worker generator terminates."""

    language = normalize_language(language)
    return (
        gr.update(
            value=tr(language, "process_button"),
            interactive=True,
        ),
        gr.update(
            value=tr(language, "stop_button"),
            interactive=False,
        ),
    )


def request_batch_cancel_controls(language: str = DEFAULT_LANGUAGE):
    """Request cancellation and make the single Stop click visibly sticky."""

    language = normalize_language(language)
    status = request_batch_cancel(language)
    return (
        status,
        gr.update(
            value=tr(language, "stopping_button"),
            interactive=False,
        ),
    )


def update_ui_language(
    language: str,
    current_cleaner: str = CleanerType.LAMA.value,
    current_quality: str = OutputQuality.SOURCE_FAITHFUL.value,
    current_noncommercial_acceptance: bool = False,
    current_postprocess: str = PostProcess.NONE.value,
    current_mask_coverage: str = MaskCoverage.STANDARD.value,
    current_nvidia_target: str = NvidiaVSRTarget.UHD.value,
    current_nvidia_quality: str = NvidiaVSRQuality.HIGH.value,
    current_nvidia_terms_acceptance: bool = False,
    current_watermark_removal: bool = True,
    current_recovery_manifest: str | None = None,
    current_nvidia_cleanup: str | None = None,
    current_nvidia_cleanup_strength: str | None = None,
    current_nvidia_upscale_enabled: bool | None = None,
    current_nvidia_codec: str | None = None,
):
    """Update all visible app-authored strings without resetting file values."""
    language = normalize_language(language)
    modern_controls = any(
        value is not None
        for value in (
            current_nvidia_cleanup,
            current_nvidia_cleanup_strength,
            current_nvidia_upscale_enabled,
            current_nvidia_codec,
        )
    )
    selected_cleanup = NvidiaCleanupMode(
        current_nvidia_cleanup or NvidiaCleanupMode.OFF.value
    )
    selected_strength = NvidiaCleanupStrength(
        current_nvidia_cleanup_strength or NvidiaCleanupStrength.LOW.value
    )
    selected_upscale = (
        PostProcess(current_postprocess) == PostProcess.NVIDIA_VSR
        if current_nvidia_upscale_enabled is None
        else bool(current_nvidia_upscale_enabled)
    )
    selected_codec = NvidiaCodec(
        current_nvidia_codec or NvidiaCodec.AUTO.value
    )
    any_nvidia = selected_cleanup != NvidiaCleanupMode.OFF or selected_upscale
    cleaner_choices = _cleaner_choices(language)
    quality_choices = [
        (tr(language, "quality_balanced"), OutputQuality.BALANCED.value),
        (
            tr(language, "quality_source_faithful"),
            OutputQuality.SOURCE_FAITHFUL.value,
        ),
        (
            tr(language, "quality_lossless_master"),
            OutputQuality.LOSSLESS_MASTER.value,
        ),
    ]
    recovery_updates = refresh_recovery_panel(
        language,
        current_recovery_manifest,
    )
    base_updates = (
        tr(language, "header"),
        get_runtime_status(
            language,
            current_quality,
            current_cleaner,
            current_postprocess,
            current_watermark_removal,
            nvidia_cleanup=selected_cleanup,
            nvidia_upscale_enabled=selected_upscale,
        ),
        gr.update(
            choices=cleaner_choices,
            value=CleanerType(current_cleaner).value,
            label=tr(language, "cleaning_mode_label"),
            info=tr(language, "cleaning_mode_info"),
        ),
        gr.update(
            choices=quality_choices,
            value=OutputQuality(current_quality).value,
            label=tr(language, "output_quality_label"),
            info=tr(language, "output_quality_info"),
        ),
        gr.update(
            value=bool(current_noncommercial_acceptance),
            label=tr(language, "noncommercial_accept_label"),
            info=tr(language, "noncommercial_accept_info"),
        ),
        gr.update(
            choices=_postprocess_choices(language),
            value=PostProcess(current_postprocess).value,
            label=tr(language, "postprocess_label"),
            info=tr(language, "postprocess_info"),
        ),
        gr.update(
            choices=_nvidia_target_choices(language),
            value=NvidiaVSRTarget(current_nvidia_target).value,
            label=tr(language, "nvidia_target_label"),
            info=tr(language, "nvidia_target_info"),
            visible=selected_upscale if modern_controls else None,
        ),
        gr.update(
            choices=_nvidia_quality_choices(language),
            value=NvidiaVSRQuality(current_nvidia_quality).value,
            label=tr(language, "nvidia_quality_label"),
            info=tr(language, "nvidia_quality_info"),
            visible=selected_upscale if modern_controls else None,
        ),
        gr.update(
            value=bool(current_nvidia_terms_acceptance),
            label=tr(language, "nvidia_terms_accept_label"),
            info=tr(language, "nvidia_terms_accept_info"),
            visible=any_nvidia if modern_controls else None,
        ),
        tr(language, "select_heading"),
        tr(language, "select_help"),
        gr.update(label=tr(language, "browse_button")),
        gr.update(label=tr(language, "selected_videos_label")),
        gr.update(value=tr(language, "process_button")),
        gr.update(value=tr(language, "stop_button")),
        gr.update(label=tr(language, "status_label")),
        gr.update(label=tr(language, "output_folder_label")),
        gr.update(label=tr(language, "completed_outputs_label")),
        tr(language, "instructions"),
        tr(language, "footer"),
        *recovery_updates,
        gr.update(
            value=bool(current_watermark_removal),
            label=tr(language, "watermark_removal_label"),
            info=tr(language, "watermark_removal_info"),
        ),
        gr.update(
            choices=_mask_coverage_choices(language),
            value=MaskCoverage(current_mask_coverage).value,
            label=tr(language, "mask_coverage_label"),
            info=tr(language, "mask_coverage_info"),
        ),
    )
    if not modern_controls:
        return base_updates
    return (
        *base_updates,
        gr.update(
            choices=_nvidia_cleanup_choices(language),
            value=selected_cleanup.value,
            label=tr(language, "nvidia_cleanup_label"),
            info=tr(language, "nvidia_cleanup_info"),
        ),
        gr.update(
            choices=_nvidia_strength_choices(language),
            value=selected_strength.value,
            label=tr(language, "nvidia_strength_label"),
            info=tr(language, "nvidia_strength_info"),
            visible=selected_cleanup != NvidiaCleanupMode.OFF,
        ),
        gr.update(
            value=selected_upscale,
            label=tr(language, "nvidia_upscale_label"),
            info=tr(language, "nvidia_upscale_info"),
        ),
        gr.update(
            choices=_nvidia_codec_choices(language),
            value=selected_codec.value,
            label=tr(language, "nvidia_codec_label"),
            info=tr(language, "nvidia_codec_info"),
            visible=any_nvidia,
        ),
    )


with gr.Blocks(
    title="FrameMend Portable — Sora Watermark Remover",
    theme=gr.themes.Soft(),
) as demo:
    with gr.Row():
        language = gr.Dropdown(
            choices=LANGUAGE_CHOICES,
            value=DEFAULT_LANGUAGE,
            label="Language / Язык / Мова / Sprache / Chahta Anumpa",
            filterable=False,
            scale=0,
            min_width=260,
        )

    header = gr.Markdown(tr(DEFAULT_LANGUAGE, "header"))
    runtime_status = gr.Markdown(
        get_runtime_status(
            DEFAULT_LANGUAGE,
            cleaner_type=CleanerType.LAMA,
        )
    )
    with gr.Group(visible=False) as recovery_panel:
        recovery_heading = gr.Markdown(
            f"{tr(DEFAULT_LANGUAGE, 'recovery_heading')}\n\n"
            f"{tr(DEFAULT_LANGUAGE, 'recovery_help')}"
        )
        recovery_selector = gr.Dropdown(
            choices=[],
            value=None,
            label=tr(DEFAULT_LANGUAGE, "recovery_select_label"),
            filterable=False,
        )
        with gr.Row():
            recovery_resume_btn = gr.Button(
                tr(DEFAULT_LANGUAGE, "recovery_resume_button"),
                variant="primary",
            )
            recovery_dismiss_btn = gr.Button(
                tr(DEFAULT_LANGUAGE, "recovery_dismiss_button"),
                variant="secondary",
            )

    watermark_removal = gr.Checkbox(
        value=True,
        label=tr(DEFAULT_LANGUAGE, "watermark_removal_label"),
        info=tr(DEFAULT_LANGUAGE, "watermark_removal_info"),
    )
    cleaner_type = gr.Radio(
        choices=_cleaner_choices(DEFAULT_LANGUAGE),
        value=CleanerType.LAMA.value,
        label=tr(DEFAULT_LANGUAGE, "cleaning_mode_label"),
        info=tr(DEFAULT_LANGUAGE, "cleaning_mode_info"),
    )

    output_quality = gr.Radio(
        choices=[
            (
                tr(DEFAULT_LANGUAGE, "quality_balanced"),
                OutputQuality.BALANCED.value,
            ),
            (
                tr(DEFAULT_LANGUAGE, "quality_source_faithful"),
                OutputQuality.SOURCE_FAITHFUL.value,
            ),
            (
                tr(DEFAULT_LANGUAGE, "quality_lossless_master"),
                OutputQuality.LOSSLESS_MASTER.value,
            ),
        ],
        value=OutputQuality.SOURCE_FAITHFUL.value,
        label=tr(DEFAULT_LANGUAGE, "output_quality_label"),
        info=tr(DEFAULT_LANGUAGE, "output_quality_info"),
    )
    mask_coverage = gr.Radio(
        choices=_mask_coverage_choices(DEFAULT_LANGUAGE),
        value=MaskCoverage.STANDARD.value,
        label=tr(DEFAULT_LANGUAGE, "mask_coverage_label"),
        info=tr(DEFAULT_LANGUAGE, "mask_coverage_info"),
    )
    # Keep the legacy post-process value in the event signature for Python/API
    # callers. The RC.8 Web UI exposes independent NVIDIA controls below.
    postprocess = gr.State(
        value=PostProcess.NONE.value,
    )
    nvidia_cleanup = gr.Radio(
        choices=_nvidia_cleanup_choices(DEFAULT_LANGUAGE),
        value=NvidiaCleanupMode.OFF.value,
        label=tr(DEFAULT_LANGUAGE, "nvidia_cleanup_label"),
        info=tr(DEFAULT_LANGUAGE, "nvidia_cleanup_info"),
    )
    nvidia_cleanup_strength = gr.Dropdown(
        choices=_nvidia_strength_choices(DEFAULT_LANGUAGE),
        value=NvidiaCleanupStrength.LOW.value,
        label=tr(DEFAULT_LANGUAGE, "nvidia_strength_label"),
        info=tr(DEFAULT_LANGUAGE, "nvidia_strength_info"),
        filterable=False,
        visible=False,
    )
    nvidia_upscale_enabled = gr.Checkbox(
        value=False,
        label=tr(DEFAULT_LANGUAGE, "nvidia_upscale_label"),
        info=tr(DEFAULT_LANGUAGE, "nvidia_upscale_info"),
    )
    with gr.Row():
        nvidia_target = gr.Dropdown(
            choices=_nvidia_target_choices(DEFAULT_LANGUAGE),
            value=NvidiaVSRTarget.UHD.value,
            label=tr(DEFAULT_LANGUAGE, "nvidia_target_label"),
            info=tr(DEFAULT_LANGUAGE, "nvidia_target_info"),
            filterable=False,
            visible=False,
        )
        nvidia_codec = gr.Dropdown(
            choices=_nvidia_codec_choices(DEFAULT_LANGUAGE),
            value=NvidiaCodec.AUTO.value,
            label=tr(DEFAULT_LANGUAGE, "nvidia_codec_label"),
            info=tr(DEFAULT_LANGUAGE, "nvidia_codec_info"),
            filterable=False,
            visible=False,
        )
        nvidia_quality = gr.Dropdown(
            choices=_nvidia_quality_choices(DEFAULT_LANGUAGE),
            value=NvidiaVSRQuality.HIGH.value,
            label=tr(DEFAULT_LANGUAGE, "nvidia_quality_label"),
            info=tr(DEFAULT_LANGUAGE, "nvidia_quality_info"),
            filterable=False,
            visible=False,
        )
    accept_nvidia_terms = gr.Checkbox(
        value=False,
        label=tr(DEFAULT_LANGUAGE, "nvidia_terms_accept_label"),
        info=tr(DEFAULT_LANGUAGE, "nvidia_terms_accept_info"),
        visible=False,
    )
    accept_noncommercial = gr.Checkbox(
        value=False,
        label=tr(DEFAULT_LANGUAGE, "noncommercial_accept_label"),
        info=tr(DEFAULT_LANGUAGE, "noncommercial_accept_info"),
    )

    select_heading = gr.Markdown(tr(DEFAULT_LANGUAGE, "select_heading"))
    select_help = gr.Markdown(tr(DEFAULT_LANGUAGE, "select_help"))
    browse_button = gr.UploadButton(
        label=tr(DEFAULT_LANGUAGE, "browse_button"),
        file_count="multiple",
        file_types=VIDEO_FILE_TYPES,
        type="filepath",
        variant="secondary",
        size="lg",
    )
    batch_input = gr.Files(
        label=tr(DEFAULT_LANGUAGE, "selected_videos_label"),
        file_types=VIDEO_FILE_TYPES,
        type="filepath",
        height=240,
        interactive=True,
        allow_reordering=True,
    )
    with gr.Row():
        batch_process_btn = gr.Button(
            tr(DEFAULT_LANGUAGE, "process_button"),
            variant="primary",
            size="lg",
        )
        batch_stop_btn = gr.Button(
            tr(DEFAULT_LANGUAGE, "stop_button"),
            variant="stop",
            size="lg",
            interactive=False,
        )

    with gr.Row():
        batch_status = gr.Textbox(
            label=tr(DEFAULT_LANGUAGE, "status_label"),
            interactive=False,
            lines=5,
            scale=2,
        )
        output_folder = gr.Textbox(
            value=str(GRADIO_OUTPUT_DIR.resolve()),
            label=tr(DEFAULT_LANGUAGE, "output_folder_label"),
            interactive=False,
            show_copy_button=True,
            lines=2,
            scale=2,
        )

    batch_outputs = gr.Files(
        label=tr(DEFAULT_LANGUAGE, "completed_outputs_label"),
        interactive=False,
    )
    instructions = gr.Markdown(tr(DEFAULT_LANGUAGE, "instructions"))
    footer = gr.Markdown(tr(DEFAULT_LANGUAGE, "footer"))

    browse_button.upload(
        fn=merge_video_selections,
        inputs=[browse_button, batch_input],
        outputs=[batch_input, browse_button],
        queue=False,
    )

    language.change(
        fn=update_ui_language,
        inputs=[
            language,
            cleaner_type,
            output_quality,
            accept_noncommercial,
            postprocess,
            mask_coverage,
            nvidia_target,
            nvidia_quality,
            accept_nvidia_terms,
            watermark_removal,
            recovery_selector,
            nvidia_cleanup,
            nvidia_cleanup_strength,
            nvidia_upscale_enabled,
            nvidia_codec,
        ],
        outputs=[
            header,
            runtime_status,
            cleaner_type,
            output_quality,
            accept_noncommercial,
            postprocess,
            nvidia_target,
            nvidia_quality,
            accept_nvidia_terms,
            select_heading,
            select_help,
            browse_button,
            batch_input,
            batch_process_btn,
            batch_stop_btn,
            batch_status,
            output_folder,
            batch_outputs,
            instructions,
            footer,
            recovery_panel,
            recovery_heading,
            recovery_selector,
            recovery_resume_btn,
            recovery_dismiss_btn,
            watermark_removal,
            mask_coverage,
            nvidia_cleanup,
            nvidia_cleanup_strength,
            nvidia_upscale_enabled,
            nvidia_codec,
        ],
        queue=False,
    )

    output_quality.change(
        fn=_runtime_status_from_controls,
        inputs=[
            language,
            output_quality,
            cleaner_type,
            watermark_removal,
            nvidia_cleanup,
            nvidia_upscale_enabled,
        ],
        outputs=runtime_status,
        queue=False,
    )

    cleaner_type.change(
        fn=_runtime_status_from_controls,
        inputs=[
            language,
            output_quality,
            cleaner_type,
            watermark_removal,
            nvidia_cleanup,
            nvidia_upscale_enabled,
        ],
        outputs=runtime_status,
        queue=False,
    )

    nvidia_cleanup.change(
        fn=_runtime_status_from_controls,
        inputs=[
            language,
            output_quality,
            cleaner_type,
            watermark_removal,
            nvidia_cleanup,
            nvidia_upscale_enabled,
        ],
        outputs=runtime_status,
        queue=False,
    )
    nvidia_cleanup.change(
        fn=_nvidia_control_visibility,
        inputs=[nvidia_cleanup, nvidia_upscale_enabled],
        outputs=[
            nvidia_cleanup_strength,
            nvidia_target,
            nvidia_quality,
            nvidia_codec,
            accept_nvidia_terms,
        ],
        queue=False,
    )
    nvidia_upscale_enabled.change(
        fn=_runtime_status_from_controls,
        inputs=[
            language,
            output_quality,
            cleaner_type,
            watermark_removal,
            nvidia_cleanup,
            nvidia_upscale_enabled,
        ],
        outputs=runtime_status,
        queue=False,
    )
    nvidia_upscale_enabled.change(
        fn=_nvidia_control_visibility,
        inputs=[nvidia_cleanup, nvidia_upscale_enabled],
        outputs=[
            nvidia_cleanup_strength,
            nvidia_target,
            nvidia_quality,
            nvidia_codec,
            accept_nvidia_terms,
        ],
        queue=False,
    )
    watermark_removal.change(
        fn=_processing_mode_controls,
        inputs=[
            watermark_removal,
            postprocess,
            language,
            output_quality,
            cleaner_type,
            nvidia_cleanup,
            nvidia_upscale_enabled,
        ],
        outputs=[
            cleaner_type,
            output_quality,
            mask_coverage,
            accept_noncommercial,
            runtime_status,
        ],
        queue=False,
    )

    batch_process_event = batch_process_btn.click(
        fn=_processing_started,
        inputs=[language],
        outputs=[batch_process_btn, batch_stop_btn],
        queue=False,
    )
    batch_run_event = batch_process_event.then(
        fn=process_batch_videos,
        inputs=[
            batch_input,
            cleaner_type,
            language,
            output_quality,
            accept_noncommercial,
            postprocess,
            mask_coverage,
            nvidia_target,
            nvidia_quality,
            accept_nvidia_terms,
            watermark_removal,
            nvidia_cleanup,
            nvidia_cleanup_strength,
            nvidia_upscale_enabled,
            nvidia_codec,
        ],
        outputs=[batch_outputs, output_folder, batch_status],
        concurrency_limit=1,
        concurrency_id="gpu-video-processing",
    )
    batch_run_event.then(
        fn=_processing_finished,
        inputs=[language],
        outputs=[batch_process_btn, batch_stop_btn],
        queue=False,
    )
    batch_stop_btn.click(
        fn=request_batch_cancel_controls,
        inputs=[language],
        outputs=[batch_status, batch_stop_btn],
        queue=False,
    )
    recovery_start_event = recovery_resume_btn.click(
        fn=_processing_started,
        inputs=[language],
        outputs=[batch_process_btn, batch_stop_btn],
        queue=False,
    )
    recovery_run_event = recovery_start_event.then(
        fn=resume_interrupted_batch,
        inputs=[recovery_selector, language],
        outputs=[
            batch_outputs,
            output_folder,
            batch_status,
            recovery_panel,
            recovery_selector,
        ],
        concurrency_limit=1,
        concurrency_id="gpu-video-processing",
    )
    recovery_run_event.then(
        fn=_processing_finished,
        inputs=[language],
        outputs=[batch_process_btn, batch_stop_btn],
        queue=False,
    )
    recovery_dismiss_btn.click(
        fn=dismiss_interrupted_batch,
        inputs=[recovery_selector, language],
        outputs=[recovery_panel, recovery_selector, batch_status],
        queue=False,
    )
    demo.load(
        fn=refresh_recovery_panel,
        inputs=[language, recovery_selector],
        outputs=[
            recovery_panel,
            recovery_heading,
            recovery_selector,
            recovery_resume_btn,
            recovery_dismiss_btn,
        ],
        queue=False,
    )

demo.queue(max_size=4, default_concurrency_limit=1)


def main() -> None:
    """Launch the local-only Gradio interface."""
    configured_port = os.environ.get("SORAWM_GRADIO_PORT")
    demo.launch(
        server_name=os.environ.get("SORAWM_GRADIO_HOST", "127.0.0.1"),
        server_port=int(configured_port) if configured_port else None,
        share=False,
        show_error=True,
        quiet=False,
        inbrowser=True,
        allowed_paths=[str(GRADIO_OUTPUT_DIR.resolve())],
    )


if __name__ == "__main__":
    main()
