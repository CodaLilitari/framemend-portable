# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
"""Local web interface for FrameMend Portable."""

from __future__ import annotations

import hashlib
import os
import queue
import tempfile
import threading
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import gradio as gr
from gradio_client import utils as gradio_client_utils

from framemend.batch_recovery import (
    BATCH_OUTPUT_DIRECTORY_PREFIX,
    list_recoverable_batches,
    load_batch_state,
    mark_abandoned,
)
from framemend.cleaner.unblend.profile import profile_installed
from framemend.configs import GRADIO_OUTPUT_DIR
from framemend.pipeline import (
    BatchEvent,
    BatchPipeline,
    BatchRequest,
    BatchResult,
    BatchSettings,
)
from framemend.schemas import (
    CleanerType,
    MaskCoverage,
    NvidiaCodec,
    NvidiaStrength,
    NvidiaVSRQuality,
    NvidiaVSRTarget,
    OutputQuality,
    PostProcess,
)
from framemend.utils.devices_utils import (
    get_detection_batch_size,
    get_device,
    get_device_summary,
    get_inpaint_batch_size,
    is_bf16_supported,
)
from framemend.utils.ffmpeg_utils import is_encoder_usable, nvenc_requested
from framemend.web_i18n import (
    DEFAULT_LANGUAGE,
    LANGUAGE_CHOICES,
    normalize_language,
    tr,
)

VIDEO_FILE_TYPES = [".mp4", ".mov", ".avi", ".mkv"]
_WINDOWS_UPLOAD_PATH_BUDGET = 220
_GRADIO_UPLOAD_HASH_LENGTH = 64
_ACTIVE_GRADIO_FILENAME_SANITIZER = (
    gradio_client_utils.strip_invalid_filename_characters
)
_ORIGINAL_GRADIO_FILENAME_SANITIZER = getattr(
    _ACTIVE_GRADIO_FILENAME_SANITIZER,
    "_framemend_original_sanitizer",
    _ACTIVE_GRADIO_FILENAME_SANITIZER,
)
_CUDA_REQUIRED_CLEANERS = frozenset(
    {
        CleanerType.E2FGVI_HQ,
        CleanerType.PROPAINTER,
        CleanerType.DIFFUERASER,
    }
)
_BATCH_CANCEL_EVENT = threading.Event()
_RECOVERY_RUN_LOCK = threading.Lock()
_STATUS_DETAIL_LIMIT = 3
_STATUS_DETAIL_CHAR_LIMIT = 240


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
    *,
    max_bytes: int = 200,
) -> str:
    """Keep Gradio upload destinations below legacy Windows MAX_PATH."""
    cleaned = _ORIGINAL_GRADIO_FILENAME_SANITIZER(
        filename,
        max_bytes=max_bytes,
    )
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
    """Apply the filename guard used by Gradio's local upload endpoint.

    Gradio 6 routes uploads through ``gradio.route_utils.upload_fn`` (and may
    re-export that function from its static-server module). Those paths retain
    a reference to the shared ``gradio_client.utils`` module, so wrapping the
    sanitizer on that module covers both the normal FastAPI route and optional
    static workers. Replacing only ``gradio.routes.client_utils`` covered the
    Gradio 5 route but no longer reaches the Gradio 6 upload implementation.
    """
    if os.name != "nt":
        return
    _windows_safe_gradio_upload_name("upload.mp4")
    current = gradio_client_utils.strip_invalid_filename_characters
    if getattr(current, "_framemend_windows_path_guard", False):
        return

    def _framemend_windows_upload_name(
        filename: str,
        max_bytes: int = 200,
    ) -> str:
        return _windows_safe_gradio_upload_name(
            filename,
            max_bytes=max_bytes,
        )

    _framemend_windows_upload_name._framemend_windows_path_guard = True
    _framemend_windows_upload_name._framemend_original_sanitizer = (
        _ORIGINAL_GRADIO_FILENAME_SANITIZER
    )
    gradio_client_utils.strip_invalid_filename_characters = (
        _framemend_windows_upload_name
    )


_configure_windows_gradio_upload_safety()


def get_runtime_status(
    language: str = DEFAULT_LANGUAGE,
    output_quality: OutputQuality | str = OutputQuality.SOURCE_FAITHFUL,
    cleaner_type: CleanerType | str = CleanerType.LAMA,
    postprocess: PostProcess | str = PostProcess.NONE,
    watermark_removal: bool = True,
    *,
    nvidia_denoise_strength: NvidiaStrength | str | None = None,
    nvidia_deblur_strength: NvidiaStrength | str | None = None,
    nvidia_upscale_enabled: bool | None = None,
) -> str:
    """Describe the active acceleration path in the selected language."""
    language = normalize_language(language)
    output_quality = OutputQuality(output_quality)
    cleaner_type = CleanerType(cleaner_type)
    postprocess = PostProcess(postprocess)
    denoise_enabled = nvidia_denoise_strength is not None
    deblur_enabled = nvidia_deblur_strength is not None
    upscale_enabled = (
        postprocess == PostProcess.NVIDIA_VSR
        if nvidia_upscale_enabled is None
        else bool(nvidia_upscale_enabled)
    )
    nvidia_enabled = denoise_enabled or deblur_enabled or upscale_enabled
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
        elif cleaner_type == CleanerType.DIFFUERASER:
            backend = (
                tr(language, "backend_diffueraser_ready")
                if device.type == "cuda"
                else tr(language, "backend_diffueraser_unavailable")
            )
        else:
            backend = (
                tr(language, "backend_unblend_ready")
                if profile_installed()
                else tr(language, "backend_unblend_unavailable")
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
        if cleaner_type == CleanerType.UNBLEND:
            runtime = tr(
                language,
                "runtime_without_detector",
                device=get_device_summary(device),
                backend=backend,
                encoder=encoder,
            )
        else:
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
        from framemend.nvidia_vsr import inspect_nvidia_vfx_runtime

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
    nvidia_denoise_enabled: bool,
    nvidia_deblur_enabled: bool,
    nvidia_upscale_enabled: bool,
) -> str:
    """Describe the stages selected by the independent NVIDIA controls."""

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
        nvidia_denoise_strength=(
            NvidiaStrength.LOW if nvidia_denoise_enabled else None
        ),
        nvidia_deblur_strength=(
            NvidiaStrength.LOW if nvidia_deblur_enabled else None
        ),
        nvidia_upscale_enabled=nvidia_upscale_enabled,
    )


def _cleaner_choices(language: str) -> list[tuple[str, str]]:
    """Return localized backend labels without changing their stable values.

    Unblend is useless without the measured profile of the user's own mark, so
    it is offered only where one is installed.
    """
    choices = [
        (tr(language, "mode_lama"), CleanerType.LAMA.value),
        (tr(language, "mode_e2fgvi"), CleanerType.E2FGVI_HQ.value),
        (tr(language, "mode_propainter"), CleanerType.PROPAINTER.value),
        (tr(language, "mode_diffueraser"), CleanerType.DIFFUERASER.value),
    ]
    if profile_installed():
        choices.append((tr(language, "mode_unblend"), CleanerType.UNBLEND.value))
    return choices


def _cleaning_mode_info(language: str) -> str:
    """Return the engine help, naming Unblend only where it is offered."""
    info = tr(language, "cleaning_mode_info")
    if profile_installed():
        info = f"{info} {tr(language, 'cleaning_mode_info_unblend')}"
    return info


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


def _nvidia_strength_choices(language: str) -> list[tuple[str, str]]:
    """Return NVIDIA cleanup strengths without changing stable values."""
    return [
        (tr(language, "nvidia_strength_low"), NvidiaStrength.LOW.value),
        (
            tr(language, "nvidia_strength_medium"),
            NvidiaStrength.MEDIUM.value,
        ),
        (
            tr(language, "nvidia_strength_high"),
            NvidiaStrength.HIGH.value,
        ),
        (
            tr(language, "nvidia_strength_ultra"),
            NvidiaStrength.ULTRA.value,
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
    language: str,
    denoise_enabled: bool,
    deblur_enabled: bool,
    upscale_enabled: bool,
):
    """Show only the controls needed by the selected NVIDIA stages."""
    language = normalize_language(language)
    denoise_visible = bool(denoise_enabled)
    deblur_visible = bool(deblur_enabled)
    upscale_visible = bool(upscale_enabled)
    any_nvidia = denoise_visible or deblur_visible or upscale_visible
    return (
        gr.update(visible=denoise_visible),
        gr.update(visible=deblur_visible),
        gr.update(visible=upscale_visible),
        gr.update(visible=upscale_visible),
        gr.update(visible=any_nvidia),
        gr.update(visible=any_nvidia),
        gr.update(
            value=tr(language, "nvidia_cleanup_chain_warning"),
            visible=denoise_visible and deblur_visible,
        ),
    )


def _preserve_clean_master_visibility(
    watermark_removal: bool,
    denoise_enabled: bool,
    deblur_enabled: bool,
    upscale_enabled: bool,
):
    """Show the retention preference only for a chained clean workflow."""

    return gr.update(
        visible=bool(
            watermark_removal
            and (denoise_enabled or deblur_enabled or upscale_enabled)
        )
    )


def _processing_mode_controls(
    watermark_removal: bool,
    current_postprocess: PostProcess | str = PostProcess.NONE,
    language: str = DEFAULT_LANGUAGE,
    current_quality: OutputQuality | str = OutputQuality.SOURCE_FAITHFUL,
    current_cleaner: CleanerType | str = CleanerType.LAMA,
    current_denoise: bool = False,
    current_deblur: bool = False,
    current_upscale: bool = False,
):
    """Enable watermark controls independently from NVIDIA processing."""
    enabled = bool(watermark_removal)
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
            nvidia_denoise_strength=(
                NvidiaStrength.LOW if current_denoise else None
            ),
            nvidia_deblur_strength=(
                NvidiaStrength.LOW if current_deblur else None
            ),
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
    progress=gr.Progress(),  # noqa: B008
    nvidia_denoise_strength: str | None = None,
    nvidia_deblur_strength: str | None = None,
    nvidia_upscale_enabled: bool | None = None,
    nvidia_codec: str = NvidiaCodec.AUTO.value,
    recovery_manifest: str | Path | None = None,
    accept_unresolved_licenses: bool = False,
    preserve_clean_master: bool = True,
):
    """Compatibility-shaped thin adapter over the shared batch pipeline.

    Processing, model lifetime, NVIDIA orchestration, recovery, naming, and
    validation all live in :mod:`framemend.pipeline`. This wrapper preserves
    the older Gradio callable shape for local API clients without maintaining a
    second execution engine.
    """

    if not isinstance(output_quality, (str, OutputQuality)):
        progress = output_quality
        output_quality = OutputQuality.SOURCE_FAITHFUL.value
    if not isinstance(accept_noncommercial, bool):
        progress = accept_noncommercial
        accept_noncommercial = False
    if not isinstance(postprocess, (str, PostProcess)):
        progress = postprocess
        postprocess = PostProcess.NONE.value
    if not isinstance(mask_coverage, (str, MaskCoverage)):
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

    language = normalize_language(language)
    if recovery_manifest is not None:
        manifest = Path(str(recovery_manifest)).expanduser().resolve()
        try:
            recovered_batch_dir = Path(
                str(load_batch_state(manifest)["batch_dir"])
            ).expanduser().resolve()
        except (KeyError, OSError, TypeError, UnicodeError, ValueError):
            # The shared pipeline reports the authoritative manifest error.
            # This fallback is display-only for an unreadable legacy record.
            recovered_batch_dir = manifest.parent
        request = BatchRequest(
            recovery_manifest=manifest,
            cancel_event=_BATCH_CANCEL_EVENT,
            recovery_accept_noncommercial_terms=bool(accept_noncommercial),
            recovery_accept_nvidia_terms=bool(accept_nvidia_terms),
            recovery_accept_unresolved_licenses=bool(
                accept_unresolved_licenses
            ),
            interface="web",
        )
        yield from _shared_pipeline_updates(
            request,
            language=language,
            output_folder=recovered_batch_dir,
            progress=progress,
            publish_terminal_outputs=False,
        )
        return

    upscale_enabled = (
        PostProcess(postprocess) == PostProcess.NVIDIA_VSR
        if nvidia_upscale_enabled is None
        else bool(nvidia_upscale_enabled)
    )
    yield from process_batch_videos_from_ui(
        input_videos,
        cleaner_type,
        language,
        str(OutputQuality(output_quality).value),
        bool(accept_noncommercial),
        str(PostProcess(postprocess).value),
        str(MaskCoverage(mask_coverage).value),
        str(NvidiaVSRTarget(nvidia_target).value),
        str(NvidiaVSRQuality(nvidia_quality).value),
        bool(accept_nvidia_terms),
        bool(watermark_removal),
        nvidia_denoise_strength is not None,
        str(nvidia_denoise_strength or NvidiaStrength.LOW.value),
        nvidia_deblur_strength is not None,
        str(nvidia_deblur_strength or NvidiaStrength.LOW.value),
        upscale_enabled,
        str(NvidiaCodec(nvidia_codec).value),
        bool(accept_unresolved_licenses),
        bool(preserve_clean_master),
        progress=progress,
    )


def _new_web_batch_dir() -> Path:
    """Create a unique Web UI output folder for the shared pipeline."""

    GRADIO_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for _attempt in range(100):
        stamp = datetime.now(UTC).astimezone().strftime("%Y%m%d_%H%M%S")
        candidate = (
            GRADIO_OUTPUT_DIR
            / f"{BATCH_OUTPUT_DIRECTORY_PREFIX}{stamp}_{uuid4().hex[:6]}"
        )
        try:
            candidate.mkdir(parents=False, exist_ok=False)
        except FileExistsError:
            continue
        return candidate
    raise RuntimeError("Could not reserve a unique Web UI output folder")


def _compact_status_details(
    messages: Iterable[str],
    *,
    language: str,
) -> str:
    """Bound terminal status text while retaining actionable first failures."""

    compact: list[str] = []
    for raw_message in messages:
        message = " ".join(str(raw_message).split())
        if len(message) > _STATUS_DETAIL_CHAR_LIMIT:
            message = message[: _STATUS_DETAIL_CHAR_LIMIT - 1].rstrip() + "…"
        if message and message not in compact:
            compact.append(message)

    visible = compact[:_STATUS_DETAIL_LIMIT]
    details = "; ".join(visible)
    hidden = len(compact) - len(visible)
    if hidden:
        more = tr(language, "recovery_more_failures", count=hidden)
        details += f"; … ({more})"
    return details


def _stream_pipeline_updates(
    request: BatchRequest,
    *,
    language: str,
    output_folder: Path,
    progress,
    publish_terminal_outputs: bool,
):
    """Run the shared service off-thread and stream Gradio-safe updates."""

    language = normalize_language(language)
    event_queue: queue.Queue[tuple[str, object]] = queue.Queue()
    published: list[str] = []
    failed_items = 0
    total_hint = max(len(request.inputs), 1)
    if request.recovery_manifest is not None:
        try:
            recovery_state = load_batch_state(request.recovery_manifest)
            recovery_items = recovery_state.get("items", [])
            if isinstance(recovery_items, list):
                total_hint = max(len(recovery_items), 1)
        except (OSError, TypeError, UnicodeError, ValueError):
            # The pipeline owns authoritative manifest validation and will
            # return its localized setup failure through the normal channel.
            pass

    def on_event(event: BatchEvent) -> None:
        event_queue.put(("event", event))

    def run_pipeline() -> None:
        try:
            result = BatchPipeline(event_callback=on_event).run(request)
        except BaseException as exc:  # noqa: BLE001
            event_queue.put(("error", exc))
        else:
            event_queue.put(("result", result))

    worker = threading.Thread(
        target=run_pipeline,
        name="framemend-web-pipeline",
        daemon=True,
    )
    worker.start()
    yield (
        published.copy(),
        str(output_folder.resolve()),
        tr(
            language,
            "queue_ready",
            total=total_hint,
            folder=str(output_folder.resolve()),
        ),
    )

    terminal_result: BatchResult | None = None
    while terminal_result is None:
        try:
            kind, payload = event_queue.get(timeout=0.25)
        except queue.Empty:
            if not worker.is_alive():
                worker.join(timeout=0.1)
                break
            continue

        if kind == "event":
            event = payload
            if not isinstance(event, BatchEvent):
                continue
            if event.progress is not None and progress is not None:
                item_index = max(event.item_index or 1, 1)
                item_total = max(event.total_items or 1, 1)
                overall = min(
                    0.99,
                    max(
                        0.0,
                        ((item_index - 1) + event.progress) / item_total,
                    ),
                )
                description = event.message
                if event.kind == "recovery_validation_progress":
                    description = tr(
                        language,
                        "recovery_validation_progress",
                        completed=event.item_index or 0,
                        total=event.total_items or total_hint,
                    )
                progress(overall, desc=description)
            if (
                event.kind == "batch_started"
                and request.recovery_manifest is not None
            ):
                yield (
                    published.copy(),
                    str(output_folder.resolve()),
                    tr(
                        language,
                        "recovery_resume_ready",
                        total=event.total_items or total_hint,
                        folder=str(output_folder.resolve()),
                    ),
                )
            elif event.kind == "output_ready" and event.output_path is not None:
                rendered = str(event.output_path.resolve())
                if rendered not in published:
                    published.append(rendered)
                yield (
                    published.copy(),
                    str(output_folder.resolve()),
                    tr(
                        language,
                        "item_complete",
                        index=event.item_index or len(published),
                        total=event.total_items or total_hint,
                        output=event.output_path.name,
                        completed=len(published),
                        failed=failed_items,
                    ),
                )
            elif event.kind == "item_failed":
                failed_items += 1
                yield (
                    published.copy(),
                    str(output_folder.resolve()),
                    tr(
                        language,
                        "item_failed",
                        index=event.item_index or failed_items,
                        total=event.total_items or total_hint,
                        name="video",
                        error=event.message,
                        completed=len(published),
                        failed=failed_items,
                    ),
                )
            continue

        if kind == "error":
            error = payload
            if progress is not None:
                progress(1.0, desc=tr(language, "progress_complete"))
            yield (
                published.copy(),
                str(output_folder.resolve()),
                tr(
                    language,
                    "pipeline_setup_failed",
                    error=str(error),
                ),
            )
            worker.join(timeout=1.0)
            return None

        if kind == "result" and isinstance(payload, BatchResult):
            terminal_result = payload

    worker.join(timeout=1.0)
    if terminal_result is None:
        yield (
            published.copy(),
            str(output_folder.resolve()),
            tr(
                language,
                "pipeline_setup_failed",
                error="the processing worker stopped without a result",
            ),
        )
        return None

    if publish_terminal_outputs:
        published = [str(path.resolve()) for path in terminal_result.outputs]
    if terminal_result.cancelled:
        status = tr(
            language,
            "pipeline_cancelled",
            outputs=len(published),
        )
    elif terminal_result.failures:
        status = tr(
            language,
            "pipeline_partial",
            outputs=len(published),
            failed=len(terminal_result.failures),
            details=_compact_status_details(
                terminal_result.failures,
                language=language,
            ),
        )
    else:
        status = tr(
            language,
            "pipeline_complete",
            outputs=len(published),
        )
    if terminal_result.warnings:
        status += "\n" + tr(
            language,
            "batch_warnings",
            details="; ".join(terminal_result.warnings),
        )
    if progress is not None:
        progress(1.0, desc=tr(language, "progress_complete"))
    yield published, str(terminal_result.batch_dir.resolve()), status
    return terminal_result


def _shared_pipeline_updates(
    request: BatchRequest,
    *,
    language: str,
    output_folder: Path,
    progress,
    publish_terminal_outputs: bool = True,
):
    """Serialize Web recovery runs and stream only this attempt's outputs."""

    recovery_run = request.recovery_manifest is not None
    acquired = False
    if recovery_run:
        acquired = _RECOVERY_RUN_LOCK.acquire(blocking=False)
        if not acquired:
            yield (
                [],
                str(output_folder.resolve()),
                tr(
                    normalize_language(language),
                    "recovery_resume_failed",
                    error=tr(
                        normalize_language(language),
                        "recovery_already_active",
                    ),
                ),
            )
            return None

    try:
        return (
            yield from _stream_pipeline_updates(
                request,
                language=language,
                output_folder=output_folder,
                progress=progress,
                publish_terminal_outputs=publish_terminal_outputs,
            )
        )
    finally:
        if acquired:
            _RECOVERY_RUN_LOCK.release()


def process_batch_videos_from_ui(
    input_videos: list[str] | str | None,
    cleaner_type: str,
    language: str,
    output_quality: str,
    accept_noncommercial: bool,
    postprocess: str,
    mask_coverage: str,
    nvidia_target: str,
    nvidia_quality: str,
    accept_nvidia_terms: bool,
    watermark_removal: bool,
    nvidia_denoise_enabled: bool,
    nvidia_denoise_strength: str,
    nvidia_deblur_enabled: bool,
    nvidia_deblur_strength: str,
    nvidia_upscale_enabled: bool,
    nvidia_codec: str,
    accept_unresolved_licenses: bool = False,
    preserve_clean_master: bool = True,
    progress=gr.Progress(),  # noqa: B008
):
    """Adapt Web UI controls to the UI-neutral RC.9 batch service."""

    del postprocess
    language = normalize_language(language)
    input_paths = tuple(
        Path(value).expanduser().resolve()
        for value in _coerce_file_list(input_videos)
    )
    if not input_paths:
        yield [], str(GRADIO_OUTPUT_DIR.resolve()), tr(language, "no_videos")
        return

    settings = BatchSettings(
        watermark=watermark_removal,
        cleaner=cleaner_type,
        output_quality=output_quality,
        mask_coverage=mask_coverage,
        denoise_strength=(
            nvidia_denoise_strength if nvidia_denoise_enabled else None
        ),
        deblur_strength=(
            nvidia_deblur_strength if nvidia_deblur_enabled else None
        ),
        upscale_target=nvidia_target if nvidia_upscale_enabled else None,
        upscale_quality=nvidia_quality,
        codec=nvidia_codec,
        preserve_clean_master=preserve_clean_master,
        accept_noncommercial_terms=accept_noncommercial,
        accept_nvidia_terms=accept_nvidia_terms,
        accept_unresolved_licenses=accept_unresolved_licenses,
    )
    try:
        settings = settings.normalized()
        output_folder = _new_web_batch_dir()
    except (OSError, TypeError, ValueError, RuntimeError) as exc:
        yield (
            [],
            str(GRADIO_OUTPUT_DIR.resolve()),
            tr(language, "pipeline_setup_failed", error=str(exc)),
        )
        return

    request = BatchRequest(
        inputs=input_paths,
        output_dir=output_folder,
        settings=settings,
        cancel_event=_BATCH_CANCEL_EVENT,
        interface="web",
    )
    yield from _shared_pipeline_updates(
        request,
        language=language,
        output_folder=output_folder,
        progress=progress,
    )


def resume_interrupted_batch_from_ui(
    manifest_path: str | Path | None,
    language: str = DEFAULT_LANGUAGE,
    accept_noncommercial: bool = False,
    accept_nvidia_terms: bool = False,
    accept_unresolved_licenses: bool = False,
    progress=gr.Progress(),  # noqa: B008
):
    """Resume a manifest through the same service used by new Web batches."""

    language = normalize_language(language)
    if not manifest_path:
        yield (
            [],
            str(GRADIO_OUTPUT_DIR.resolve()),
            tr(language, "recovery_select_required"),
            gr.update(visible=True),
            gr.update(),
        )
        return
    manifest = Path(str(manifest_path)).expanduser().resolve()
    try:
        recovered_batch_dir = Path(
            str(load_batch_state(manifest)["batch_dir"])
        ).expanduser().resolve()
    except (KeyError, OSError, TypeError, UnicodeError, ValueError):
        # The shared pipeline will surface the authoritative load error. This
        # fallback only prevents the UI adapter from masking it first.
        recovered_batch_dir = manifest.parent
    request = BatchRequest(
        recovery_manifest=manifest,
        cancel_event=_BATCH_CANCEL_EVENT,
        recovery_accept_noncommercial_terms=accept_noncommercial,
        recovery_accept_nvidia_terms=accept_nvidia_terms,
        recovery_accept_unresolved_licenses=accept_unresolved_licenses,
        interface="web",
    )
    iterator = _shared_pipeline_updates(
        request,
        language=language,
        output_folder=recovered_batch_dir,
        progress=progress,
        publish_terminal_outputs=False,
    )
    terminal_result: BatchResult | None = None
    latest_outputs: list[str] = []
    latest_folder = str(recovered_batch_dir)
    while True:
        try:
            outputs, folder, status = next(iterator)
        except StopIteration as stop:
            if isinstance(stop.value, BatchResult):
                terminal_result = stop.value
            break
        latest_outputs = outputs
        latest_folder = folder
        yield (
            outputs,
            folder,
            status,
            gr.update(visible=True),
            gr.update(value=str(manifest)),
        )
    if terminal_result is not None and terminal_result.success:
        yield (
            latest_outputs,
            latest_folder,
            tr(
                language,
                "pipeline_complete",
                outputs=len(latest_outputs),
            ),
            gr.update(visible=False),
            gr.update(value=None),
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


def _recovery_manifest_view(
    manifest_path: str | Path | None,
    language: str = DEFAULT_LANGUAGE,
) -> tuple[str, bool, bool, bool]:
    """Describe the exact persisted settings and gates for one resume."""

    language = normalize_language(language)
    if not manifest_path:
        return tr(language, "recovery_none"), False, False, False
    try:
        state = load_batch_state(
            Path(str(manifest_path)).expanduser().resolve()
        )
        raw_settings = state.get("settings")
        if not isinstance(raw_settings, dict):
            raise TypeError("manifest settings are invalid")

        # Acceptance is intentionally not restored as a credential. Supplying
        # true values here only allows canonical parsing so the UI can explain
        # which current acknowledgements the selected resume will require.
        display_values = dict(raw_settings)
        display_values["accept_noncommercial_terms"] = True
        display_values["accept_nvidia_terms"] = True
        display_values["accept_unresolved_licenses"] = True
        settings = BatchSettings.from_mapping(display_values)

        items = [
            item for item in state.get("items", []) if isinstance(item, dict)
        ]
        pending = len(
            [
                item
                for item in items
                if any(
                    item.get(f"{stage}_requested")
                    and item.get(f"{stage}_state")
                    not in {"complete", "skipped"}
                    for stage in ("clean", "nvidia")
                )
            ]
        )
        off = tr(language, "recovery_setting_off")
        summary = tr(
            language,
            "recovery_settings_summary",
            pending=pending,
            total=len(items),
            watermark=(
                tr(language, "recovery_setting_on")
                if settings.watermark
                else off
            ),
            cleaner=settings.cleaner if settings.watermark else off,
            output_quality=(
                settings.output_quality if settings.watermark else off
            ),
            mask=settings.mask_coverage if settings.watermark else off,
            denoise=settings.denoise_strength or off,
            deblur=settings.deblur_strength or off,
            upscale=settings.upscale_target or off,
            upscale_quality=(
                settings.upscale_quality if settings.upscale_enabled else off
            ),
            codec=settings.codec if settings.nvidia_enabled else off,
            clean_master=(
                tr(language, "recovery_setting_on")
                if settings.clean_master_retained
                else off
            ),
        )
        needs_noncommercial = settings.watermark and CleanerType(
            settings.cleaner
        ) in _CUDA_REQUIRED_CLEANERS
        needs_nvidia = settings.nvidia_enabled
        needs_unresolved = settings.uses_detector
        required_labels = []
        if needs_noncommercial:
            required_labels.append(
                tr(language, "recovery_requirement_noncommercial")
            )
        if needs_nvidia:
            required_labels.append(
                tr(language, "recovery_requirement_nvidia")
            )
        if needs_unresolved:
            required_labels.append(
                tr(language, "recovery_requirement_unresolved")
            )
        summary += "\n\n" + tr(
            language,
            "recovery_requirements_summary",
            requirements=(
                ", ".join(required_labels)
                if required_labels
                else tr(language, "recovery_requirements_none")
            ),
        )
        return (
            summary,
            needs_noncommercial,
            needs_nvidia,
            needs_unresolved,
        )
    except (KeyError, OSError, TypeError, UnicodeError, ValueError) as exc:
        return (
            tr(language, "recovery_details_failed", error=str(exc)),
            False,
            False,
            False,
        )


def _recovery_gate_updates(
    manifest_path: str | Path | None,
    language: str = DEFAULT_LANGUAGE,
    *,
    accept_noncommercial: bool = False,
    accept_nvidia_terms: bool = False,
    accept_unresolved_licenses: bool = False,
):
    """Return manifest-derived summary and independent recovery gate controls."""

    language = normalize_language(language)
    summary, needs_noncommercial, needs_nvidia, needs_unresolved = (
        _recovery_manifest_view(manifest_path, language)
    )
    return (
        summary,
        gr.update(
            value=bool(accept_noncommercial) if needs_noncommercial else False,
            label=tr(language, "noncommercial_accept_label"),
            info=tr(language, "noncommercial_accept_info"),
            visible=needs_noncommercial,
        ),
        gr.update(
            value=bool(accept_nvidia_terms) if needs_nvidia else False,
            label=tr(language, "nvidia_terms_accept_label"),
            info=tr(language, "nvidia_terms_accept_info"),
            visible=needs_nvidia,
        ),
        gr.update(
            value=(
                bool(accept_unresolved_licenses)
                if needs_unresolved
                else False
            ),
            label=tr(language, "unresolved_license_accept_label"),
            info=tr(language, "unresolved_license_accept_info"),
            visible=needs_unresolved,
        ),
    )


def update_recovery_selection(
    manifest_path: str | Path | None,
    language: str = DEFAULT_LANGUAGE,
):
    """Reset explicit gates and show the selected manifest's fixed settings."""

    return _recovery_gate_updates(manifest_path, language)


def refresh_recovery_panel(
    language: str = DEFAULT_LANGUAGE,
    selected_manifest: str | None = None,
    accept_noncommercial: bool = False,
    accept_nvidia_terms: bool = False,
    accept_unresolved_licenses: bool = False,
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
    summary, noncommercial_gate, nvidia_gate, unresolved_gate = (
        _recovery_gate_updates(
            selected,
            language,
            accept_noncommercial=accept_noncommercial,
            accept_nvidia_terms=accept_nvidia_terms,
            accept_unresolved_licenses=accept_unresolved_licenses,
        )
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
        summary,
        noncommercial_gate,
        nvidia_gate,
        unresolved_gate,
    )


def resume_interrupted_batch(
    manifest_path: str | None,
    language: str = DEFAULT_LANGUAGE,
    accept_noncommercial: bool = False,
    accept_nvidia_terms: bool = False,
    accept_unresolved_licenses: bool = False,
    progress=gr.Progress(),  # noqa: B008
):
    """Compatibility-shaped adapter over the shared recovery pipeline."""

    language = normalize_language(language)
    if not manifest_path:
        panel, _, selector, _, _, _, _, _, _ = refresh_recovery_panel(
            language
        )
        yield (
            [],
            str(GRADIO_OUTPUT_DIR.resolve()),
            tr(language, "recovery_none"),
            panel,
            selector,
        )
        return
    yield from resume_interrupted_batch_from_ui(
        manifest_path,
        language,
        accept_noncommercial,
        accept_nvidia_terms,
        accept_unresolved_licenses,
        progress=progress,
    )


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
    (
        panel,
        _heading,
        selector,
        _resume,
        _dismiss,
        summary,
        noncommercial_gate,
        nvidia_gate,
        unresolved_gate,
    ) = refresh_recovery_panel(language)
    return (
        panel,
        selector,
        summary,
        noncommercial_gate,
        nvidia_gate,
        unresolved_gate,
        status,
    )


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


def _recovery_processing_started(language: str = DEFAULT_LANGUAGE):
    """Disable all recovery mutation controls while a resume is active."""

    process_button, stop_button = _processing_started(language)
    return (
        process_button,
        stop_button,
        gr.update(interactive=False),
        gr.update(interactive=False),
        gr.update(interactive=False),
    )


def _recovery_processing_finished(language: str = DEFAULT_LANGUAGE):
    """Restore recovery controls after the resume generator terminates."""

    language = normalize_language(language)
    process_button, stop_button = _processing_finished(language)
    return (
        process_button,
        stop_button,
        gr.update(
            value=tr(language, "recovery_resume_button"),
            interactive=True,
        ),
        gr.update(
            value=tr(language, "recovery_dismiss_button"),
            interactive=True,
        ),
        gr.update(interactive=True),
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
    current_nvidia_denoise_enabled: bool | None = None,
    current_nvidia_denoise_strength: str | None = None,
    current_nvidia_deblur_enabled: bool | None = None,
    current_nvidia_deblur_strength: str | None = None,
    current_nvidia_upscale_enabled: bool | None = None,
    current_nvidia_codec: str | None = None,
    current_unresolved_acceptance: bool = False,
    current_recovery_noncommercial_acceptance: bool = False,
    current_recovery_nvidia_acceptance: bool = False,
    current_recovery_unresolved_acceptance: bool = False,
    current_preserve_clean_master: bool = True,
):
    """Update all visible app-authored strings without resetting file values."""
    language = normalize_language(language)
    modern_controls = any(
        value is not None
        for value in (
            current_nvidia_denoise_enabled,
            current_nvidia_denoise_strength,
            current_nvidia_deblur_enabled,
            current_nvidia_deblur_strength,
            current_nvidia_upscale_enabled,
            current_nvidia_codec,
        )
    )
    selected_denoise = bool(current_nvidia_denoise_enabled)
    selected_denoise_strength = NvidiaStrength(
        current_nvidia_denoise_strength or NvidiaStrength.LOW.value
    )
    selected_deblur = bool(current_nvidia_deblur_enabled)
    selected_deblur_strength = NvidiaStrength(
        current_nvidia_deblur_strength or NvidiaStrength.LOW.value
    )
    selected_upscale = (
        PostProcess(current_postprocess) == PostProcess.NVIDIA_VSR
        if current_nvidia_upscale_enabled is None
        else bool(current_nvidia_upscale_enabled)
    )
    selected_codec = NvidiaCodec(
        current_nvidia_codec or NvidiaCodec.AUTO.value
    )
    any_nvidia = selected_denoise or selected_deblur or selected_upscale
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
        current_recovery_noncommercial_acceptance,
        current_recovery_nvidia_acceptance,
        current_recovery_unresolved_acceptance,
    )
    base_updates = (
        tr(language, "header"),
        get_runtime_status(
            language,
            current_quality,
            current_cleaner,
            current_postprocess,
            current_watermark_removal,
            nvidia_denoise_strength=(
                selected_denoise_strength if selected_denoise else None
            ),
            nvidia_deblur_strength=(
                selected_deblur_strength if selected_deblur else None
            ),
            nvidia_upscale_enabled=selected_upscale,
        ),
        gr.update(
            choices=cleaner_choices,
            value=CleanerType(current_cleaner).value,
            label=tr(language, "cleaning_mode_label"),
            info=_cleaning_mode_info(language),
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
        tr(language, "technical_license_warning"),
        gr.update(
            value=bool(current_unresolved_acceptance),
            label=tr(language, "unresolved_license_accept_label"),
            info=tr(language, "unresolved_license_accept_info"),
        ),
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
            value=selected_denoise,
            label=tr(language, "nvidia_denoise_enabled_label"),
            info=tr(language, "nvidia_denoise_enabled_info"),
        ),
        gr.update(
            choices=_nvidia_strength_choices(language),
            value=selected_denoise_strength.value,
            label=tr(language, "nvidia_denoise_strength_label"),
            info=tr(language, "nvidia_denoise_strength_info"),
            visible=selected_denoise,
        ),
        gr.update(
            value=selected_deblur,
            label=tr(language, "nvidia_deblur_enabled_label"),
            info=tr(language, "nvidia_deblur_enabled_info"),
        ),
        gr.update(
            choices=_nvidia_strength_choices(language),
            value=selected_deblur_strength.value,
            label=tr(language, "nvidia_deblur_strength_label"),
            info=tr(language, "nvidia_deblur_strength_info"),
            visible=selected_deblur,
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
        gr.update(
            value=tr(language, "nvidia_cleanup_chain_warning"),
            visible=selected_denoise and selected_deblur,
        ),
        gr.update(
            value=bool(current_preserve_clean_master),
            label=tr(language, "preserve_clean_master_label"),
            info=tr(language, "preserve_clean_master_info"),
            visible=bool(current_watermark_removal and any_nvidia),
        ),
    )


_APP_THEME = gr.themes.Soft()


with gr.Blocks(
    title="FrameMend Portable — Sora Watermark Remover",
) as demo:
    with gr.Row():
        language = gr.Dropdown(
            choices=LANGUAGE_CHOICES,
            value=DEFAULT_LANGUAGE,
            label="🌐 Interface language (14)",
            filterable=False,
            scale=0,
            min_width=260,
        )

    header = gr.Markdown(tr(DEFAULT_LANGUAGE, "header"))
    license_warning = gr.Markdown(
        tr(DEFAULT_LANGUAGE, "technical_license_warning")
    )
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
        recovery_settings = gr.Markdown(tr(DEFAULT_LANGUAGE, "recovery_none"))
        recovery_accept_noncommercial = gr.Checkbox(
            value=False,
            label=tr(DEFAULT_LANGUAGE, "noncommercial_accept_label"),
            info=tr(DEFAULT_LANGUAGE, "noncommercial_accept_info"),
            visible=False,
        )
        recovery_accept_nvidia_terms = gr.Checkbox(
            value=False,
            label=tr(DEFAULT_LANGUAGE, "nvidia_terms_accept_label"),
            info=tr(DEFAULT_LANGUAGE, "nvidia_terms_accept_info"),
            visible=False,
        )
        recovery_accept_unresolved_licenses = gr.Checkbox(
            value=False,
            label=tr(DEFAULT_LANGUAGE, "unresolved_license_accept_label"),
            info=tr(DEFAULT_LANGUAGE, "unresolved_license_accept_info"),
            visible=False,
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
        info=_cleaning_mode_info(DEFAULT_LANGUAGE),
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
    # callers. The current Web UI exposes independent NVIDIA controls below.
    postprocess = gr.State(
        value=PostProcess.NONE.value,
    )
    nvidia_denoise_enabled = gr.Checkbox(
        value=False,
        label=tr(DEFAULT_LANGUAGE, "nvidia_denoise_enabled_label"),
        info=tr(DEFAULT_LANGUAGE, "nvidia_denoise_enabled_info"),
    )
    nvidia_denoise_strength = gr.Dropdown(
        choices=_nvidia_strength_choices(DEFAULT_LANGUAGE),
        value=NvidiaStrength.LOW.value,
        label=tr(DEFAULT_LANGUAGE, "nvidia_denoise_strength_label"),
        info=tr(DEFAULT_LANGUAGE, "nvidia_denoise_strength_info"),
        filterable=False,
        visible=False,
    )
    nvidia_deblur_enabled = gr.Checkbox(
        value=False,
        label=tr(DEFAULT_LANGUAGE, "nvidia_deblur_enabled_label"),
        info=tr(DEFAULT_LANGUAGE, "nvidia_deblur_enabled_info"),
    )
    nvidia_deblur_strength = gr.Dropdown(
        choices=_nvidia_strength_choices(DEFAULT_LANGUAGE),
        value=NvidiaStrength.LOW.value,
        label=tr(DEFAULT_LANGUAGE, "nvidia_deblur_strength_label"),
        info=tr(DEFAULT_LANGUAGE, "nvidia_deblur_strength_info"),
        filterable=False,
        visible=False,
    )
    nvidia_cleanup_chain_warning = gr.Markdown(
        tr(DEFAULT_LANGUAGE, "nvidia_cleanup_chain_warning"),
        visible=False,
    )
    nvidia_upscale_enabled = gr.Checkbox(
        value=False,
        label=tr(DEFAULT_LANGUAGE, "nvidia_upscale_label"),
        info=tr(DEFAULT_LANGUAGE, "nvidia_upscale_info"),
    )
    preserve_clean_master = gr.Checkbox(
        value=True,
        label=tr(DEFAULT_LANGUAGE, "preserve_clean_master_label"),
        info=tr(DEFAULT_LANGUAGE, "preserve_clean_master_info"),
        visible=False,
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
    accept_unresolved_licenses = gr.Checkbox(
        value=False,
        label=tr(DEFAULT_LANGUAGE, "unresolved_license_accept_label"),
        info=tr(DEFAULT_LANGUAGE, "unresolved_license_accept_info"),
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
            buttons=["copy"],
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
            nvidia_denoise_enabled,
            nvidia_denoise_strength,
            nvidia_deblur_enabled,
            nvidia_deblur_strength,
            nvidia_upscale_enabled,
            nvidia_codec,
            accept_unresolved_licenses,
            recovery_accept_noncommercial,
            recovery_accept_nvidia_terms,
            recovery_accept_unresolved_licenses,
            preserve_clean_master,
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
            recovery_settings,
            recovery_accept_noncommercial,
            recovery_accept_nvidia_terms,
            recovery_accept_unresolved_licenses,
            license_warning,
            accept_unresolved_licenses,
            watermark_removal,
            mask_coverage,
            nvidia_denoise_enabled,
            nvidia_denoise_strength,
            nvidia_deblur_enabled,
            nvidia_deblur_strength,
            nvidia_upscale_enabled,
            nvidia_codec,
            nvidia_cleanup_chain_warning,
            preserve_clean_master,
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
            nvidia_denoise_enabled,
            nvidia_deblur_enabled,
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
            nvidia_denoise_enabled,
            nvidia_deblur_enabled,
            nvidia_upscale_enabled,
        ],
        outputs=runtime_status,
        queue=False,
    )

    nvidia_denoise_enabled.change(
        fn=_runtime_status_from_controls,
        inputs=[
            language,
            output_quality,
            cleaner_type,
            watermark_removal,
            nvidia_denoise_enabled,
            nvidia_deblur_enabled,
            nvidia_upscale_enabled,
        ],
        outputs=runtime_status,
        queue=False,
    )
    nvidia_deblur_enabled.change(
        fn=_runtime_status_from_controls,
        inputs=[
            language,
            output_quality,
            cleaner_type,
            watermark_removal,
            nvidia_denoise_enabled,
            nvidia_deblur_enabled,
            nvidia_upscale_enabled,
        ],
        outputs=runtime_status,
        queue=False,
    )
    nvidia_denoise_enabled.change(
        fn=_nvidia_control_visibility,
        inputs=[
            language,
            nvidia_denoise_enabled,
            nvidia_deblur_enabled,
            nvidia_upscale_enabled,
        ],
        outputs=[
            nvidia_denoise_strength,
            nvidia_deblur_strength,
            nvidia_target,
            nvidia_quality,
            nvidia_codec,
            accept_nvidia_terms,
            nvidia_cleanup_chain_warning,
        ],
        queue=False,
    )
    nvidia_deblur_enabled.change(
        fn=_nvidia_control_visibility,
        inputs=[
            language,
            nvidia_denoise_enabled,
            nvidia_deblur_enabled,
            nvidia_upscale_enabled,
        ],
        outputs=[
            nvidia_denoise_strength,
            nvidia_deblur_strength,
            nvidia_target,
            nvidia_quality,
            nvidia_codec,
            accept_nvidia_terms,
            nvidia_cleanup_chain_warning,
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
            nvidia_denoise_enabled,
            nvidia_deblur_enabled,
            nvidia_upscale_enabled,
        ],
        outputs=runtime_status,
        queue=False,
    )
    for retention_trigger in (
        watermark_removal,
        nvidia_denoise_enabled,
        nvidia_deblur_enabled,
        nvidia_upscale_enabled,
    ):
        retention_trigger.change(
            fn=_preserve_clean_master_visibility,
            inputs=[
                watermark_removal,
                nvidia_denoise_enabled,
                nvidia_deblur_enabled,
                nvidia_upscale_enabled,
            ],
            outputs=preserve_clean_master,
            queue=False,
        )
    nvidia_upscale_enabled.change(
        fn=_nvidia_control_visibility,
        inputs=[
            language,
            nvidia_denoise_enabled,
            nvidia_deblur_enabled,
            nvidia_upscale_enabled,
        ],
        outputs=[
            nvidia_denoise_strength,
            nvidia_deblur_strength,
            nvidia_target,
            nvidia_quality,
            nvidia_codec,
            accept_nvidia_terms,
            nvidia_cleanup_chain_warning,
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
            nvidia_denoise_enabled,
            nvidia_deblur_enabled,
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
        fn=process_batch_videos_from_ui,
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
            nvidia_denoise_enabled,
            nvidia_denoise_strength,
            nvidia_deblur_enabled,
            nvidia_deblur_strength,
            nvidia_upscale_enabled,
            nvidia_codec,
            accept_unresolved_licenses,
            preserve_clean_master,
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
        fn=_recovery_processing_started,
        inputs=[language],
        outputs=[
            batch_process_btn,
            batch_stop_btn,
            recovery_resume_btn,
            recovery_dismiss_btn,
            recovery_selector,
        ],
        queue=False,
    )
    recovery_run_event = recovery_start_event.then(
        fn=resume_interrupted_batch_from_ui,
        inputs=[
            recovery_selector,
            language,
            recovery_accept_noncommercial,
            recovery_accept_nvidia_terms,
            recovery_accept_unresolved_licenses,
        ],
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
        fn=_recovery_processing_finished,
        inputs=[language],
        outputs=[
            batch_process_btn,
            batch_stop_btn,
            recovery_resume_btn,
            recovery_dismiss_btn,
            recovery_selector,
        ],
        queue=False,
    )
    recovery_dismiss_btn.click(
        fn=dismiss_interrupted_batch,
        inputs=[recovery_selector, language],
        outputs=[
            recovery_panel,
            recovery_selector,
            recovery_settings,
            recovery_accept_noncommercial,
            recovery_accept_nvidia_terms,
            recovery_accept_unresolved_licenses,
            batch_status,
        ],
        queue=False,
    )
    recovery_selector.change(
        fn=update_recovery_selection,
        inputs=[recovery_selector, language],
        outputs=[
            recovery_settings,
            recovery_accept_noncommercial,
            recovery_accept_nvidia_terms,
            recovery_accept_unresolved_licenses,
        ],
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
            recovery_settings,
            recovery_accept_noncommercial,
            recovery_accept_nvidia_terms,
            recovery_accept_unresolved_licenses,
        ],
        queue=False,
    )

demo.queue(max_size=4, default_concurrency_limit=1)


def main() -> None:
    """Launch the local-only Gradio interface."""
    configured_port = os.environ.get("FRAMEMEND_GRADIO_PORT")
    open_browser = os.environ.get(
        "FRAMEMEND_OPEN_BROWSER",
        "1",
    ).strip().casefold() not in {"0", "false", "no", "off"}
    demo.launch(
        server_name=os.environ.get("FRAMEMEND_GRADIO_HOST", "127.0.0.1"),
        server_port=int(configured_port) if configured_port else None,
        share=False,
        show_error=True,
        quiet=False,
        inbrowser=open_browser,
        allowed_paths=[str(GRADIO_OUTPUT_DIR.resolve())],
        theme=_APP_THEME,
    )


if __name__ == "__main__":
    main()
