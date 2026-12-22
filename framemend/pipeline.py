"""UI-neutral batch orchestration for FrameMend.

Both the command-line and Web UI adapters use this module for processing
order, durable recovery state, output naming, cancellation, and validation.
The service intentionally contains no Gradio imports.
"""

from __future__ import annotations

import os
import re
import threading
from collections.abc import Callable, Iterable
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from framemend.batch_recovery import (
    BATCH_METADATA_DIRECTORY,
    BATCH_OUTPUT_DIRECTORY_PREFIX,
    BATCH_STATE_FILENAME,
    load_batch_state,
    mark_abandoned,
    new_batch_state,
    output_validation_matches,
    revalidate_for_resume,
    set_stage_state,
    source_fingerprint,
    verified_source_fingerprint_for_resume,
    write_batch_state,
)
from framemend.core import AudioMergeError, FrameMend
from framemend.diagnostics import (
    get_run_diagnostics,
    record_run_event,
    set_run_activity,
    start_run_diagnostics,
)
from framemend.model_packs import (
    ModelPackCancelled,
    get_model_pack,
    install_model_pack,
)
from framemend.nvidia_vsr import (
    NvidiaVFXJob,
    prepare_nvidia_vfx_runtime,
    run_nvidia_vfx_batch,
)
from framemend.schemas import (
    CleanerType,
    MaskCoverage,
    NvidiaCodec,
    NvidiaStrength,
    NvidiaVSRQuality,
    NvidiaVSRTarget,
    OutputQuality,
)
from framemend.utils.download_utils import ModelPreparationCancelled

VIDEO_SUFFIXES = frozenset({".mp4", ".mov", ".avi", ".mkv"})
_INVALID_WINDOWS_FILENAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_MAX_OUTPUT_PATH_UNITS = 220
_NAME_HASH_UNITS = 10


class PipelineError(RuntimeError):
    """A batch-level validation or setup failure."""


class PipelineCancelled(PipelineError):
    """Cooperative cancellation requested by the caller."""


@dataclass(frozen=True, slots=True)
class BatchSettings:
    """All behavior that must survive interrupted-batch recovery."""

    watermark: bool = True
    cleaner: str = CleanerType.LAMA.value
    output_quality: str = OutputQuality.SOURCE_FAITHFUL.value
    mask_coverage: str = MaskCoverage.STANDARD.value
    denoise_strength: str | None = None
    deblur_strength: str | None = None
    upscale_target: str | None = None
    upscale_quality: str = NvidiaVSRQuality.HIGH.value
    codec: str = NvidiaCodec.AUTO.value
    preserve_clean_master: bool = True
    accept_noncommercial_terms: bool = False
    accept_nvidia_terms: bool = False
    accept_unresolved_licenses: bool = False

    @property
    def upscale_enabled(self) -> bool:
        return self.upscale_target is not None

    @property
    def nvidia_enabled(self) -> bool:
        return (
            self.denoise_strength is not None
            or self.deblur_strength is not None
            or self.upscale_enabled
        )

    @property
    def uses_detector(self) -> bool:
        """Whether this job loads the detector with unresolved weight rights.

        Unblend matches its own measured mark and never loads the detector.
        """

        return (
            self.watermark and CleanerType(self.cleaner) != CleanerType.UNBLEND
        )

    @property
    def clean_master_retained(self) -> bool:
        """Whether a native watermark-removal output is a public result.

        Watermark-only processing must always retain its sole output.  The
        preference therefore applies only when a later NVIDIA derivative is
        selected.
        """

        return bool(
            self.watermark
            and (self.preserve_clean_master or not self.nvidia_enabled)
        )

    def normalized(self) -> BatchSettings:
        cleaner = CleanerType(self.cleaner).value
        output_quality = OutputQuality(self.output_quality).value
        mask_coverage = MaskCoverage(self.mask_coverage).value
        denoise = (
            NvidiaStrength(self.denoise_strength).value
            if self.denoise_strength
            else None
        )
        deblur = (
            NvidiaStrength(self.deblur_strength).value
            if self.deblur_strength
            else None
        )
        target = (
            NvidiaVSRTarget(self.upscale_target).value
            if self.upscale_target
            else None
        )
        quality = NvidiaVSRQuality(self.upscale_quality).value
        codec = NvidiaCodec(self.codec).value
        normalized = BatchSettings(
            watermark=bool(self.watermark),
            cleaner=cleaner,
            output_quality=output_quality,
            mask_coverage=mask_coverage,
            denoise_strength=denoise,
            deblur_strength=deblur,
            upscale_target=target,
            upscale_quality=quality,
            codec=codec,
            preserve_clean_master=bool(self.preserve_clean_master),
            accept_noncommercial_terms=bool(self.accept_noncommercial_terms),
            accept_nvidia_terms=bool(self.accept_nvidia_terms),
            accept_unresolved_licenses=bool(self.accept_unresolved_licenses),
        )
        normalized.validate()
        return normalized

    def validate(self) -> None:
        if not self.watermark and not self.nvidia_enabled:
            raise PipelineError("At least one processing stage must be enabled")
        cleaner = CleanerType(self.cleaner)
        if (
            self.watermark
            and cleaner
            in {
                CleanerType.E2FGVI_HQ,
                CleanerType.PROPAINTER,
                CleanerType.DIFFUERASER,
            }
            and not self.accept_noncommercial_terms
        ):
            raise PipelineError(
                f"{cleaner.value} requires explicit acceptance of its "
                "non-commercial terms"
            )
        if self.uses_detector and not self.accept_unresolved_licenses:
            raise PipelineError(
                "Watermark detection currently uses a detector whose weight "
                "license is unresolved. Pass the explicit unresolved-license "
                "acknowledgment after reviewing THIRD_PARTY_NOTICES.md; "
                "acknowledgment is not a license grant."
            )
        if (
            self.watermark
            and cleaner == CleanerType.DIFFUERASER
            and not self.accept_unresolved_licenses
        ):
            raise PipelineError(
                "DiffuEraser requires acknowledgment of the unresolved PCM "
                "weight license"
            )
        if self.nvidia_enabled and not self.accept_nvidia_terms:
            raise PipelineError(
                "NVIDIA processing requires explicit acceptance of NVIDIA's "
                "current VFX terms"
            )

    @classmethod
    def from_mapping(cls, values: dict[str, object]) -> BatchSettings:
        """Restore canonical or pre-RC.9 persisted settings.

        Alternate keys are accepted only for durable batch-state migration;
        they are not supported Python or environment-variable aliases.
        """

        if "upscale_target" in values:
            upscale_target = values.get("upscale_target")
        else:
            upscale_enabled = bool(
                values.get(
                    "nvidia_upscale_enabled",
                    values.get("postprocess") == "nvidia_vsr",
                )
            )
            upscale_target = (
                values.get("nvidia_target", NvidiaVSRTarget.UHD.value)
                if upscale_enabled
                else None
            )
        return cls(
            watermark=bool(
                values.get(
                    "watermark",
                    values.get("watermark_removal", True),
                )
            ),
            cleaner=str(
                values.get(
                    "cleaner",
                    values.get("cleaner_type", CleanerType.LAMA.value),
                )
            ),
            output_quality=str(
                values.get(
                    "output_quality",
                    OutputQuality.SOURCE_FAITHFUL.value,
                )
            ),
            mask_coverage=str(
                values.get("mask_coverage", MaskCoverage.STANDARD.value)
            ),
            denoise_strength=(
                str(value)
                if (
                    value := values.get(
                        "denoise_strength",
                        values.get("nvidia_denoise_strength"),
                    )
                )
                else None
            ),
            deblur_strength=(
                str(value)
                if (
                    value := values.get(
                        "deblur_strength",
                        values.get("nvidia_deblur_strength"),
                    )
                )
                else None
            ),
            upscale_target=(
                str(upscale_target) if upscale_target is not None else None
            ),
            upscale_quality=str(
                values.get(
                    "upscale_quality",
                    values.get(
                        "nvidia_quality",
                        NvidiaVSRQuality.HIGH.value,
                    ),
                )
            ),
            codec=str(
                values.get(
                    "codec",
                    values.get("nvidia_codec", NvidiaCodec.AUTO.value),
                )
            ),
            preserve_clean_master=bool(
                values.get("preserve_clean_master", True)
            ),
            accept_noncommercial_terms=bool(
                values.get(
                    "accept_noncommercial_terms",
                    values.get("accept_noncommercial", False),
                )
            ),
            accept_nvidia_terms=bool(
                values.get("accept_nvidia_terms", False)
            ),
            accept_unresolved_licenses=bool(
                values.get("accept_unresolved_licenses", False)
            ),
        ).normalized()


@dataclass(frozen=True, slots=True)
class BatchRequest:
    """One new or resumed batch request."""

    inputs: tuple[Path, ...] = ()
    output_dir: Path | None = None
    explicit_output: Path | None = None
    settings: BatchSettings = field(default_factory=BatchSettings)
    recovery_manifest: Path | None = None
    cancel_event: threading.Event | None = None
    recovery_accept_noncommercial_terms: bool = False
    recovery_accept_nvidia_terms: bool = False
    recovery_accept_unresolved_licenses: bool = False
    interface: str = "python"


@dataclass(frozen=True, slots=True)
class BatchEvent:
    """Structured progress emitted to UI and CLI adapters."""

    kind: str
    message: str
    item_index: int | None = None
    total_items: int | None = None
    progress: float | None = None
    output_path: Path | None = None
    stage: str | None = None
    details: dict[str, object] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class BatchResult:
    batch_id: str
    batch_dir: Path
    manifest_path: Path
    outputs: tuple[Path, ...]
    failures: tuple[str, ...]
    warnings: tuple[str, ...]
    cancelled: bool = False

    @property
    def success(self) -> bool:
        return not self.failures and not self.cancelled


BatchEventCallback = Callable[[BatchEvent], None]


def _utf16_units(value: str) -> int:
    return len(value.encode("utf-16-le")) // 2


def _truncate_utf16(value: str, units: int) -> str:
    if units <= 0:
        return ""
    result: list[str] = []
    used = 0
    for character in value:
        width = _utf16_units(character)
        if used + width > units:
            break
        result.append(character)
        used += width
    return "".join(result)


def _safe_stem(path: Path, index: int) -> str:
    stem = _INVALID_WINDOWS_FILENAME_CHARS.sub("_", path.stem).strip(" .")
    return stem or f"video_{index:03d}"


def _fit_stem(
    output_dir: Path,
    source: Path,
    stem: str,
    tail: str,
) -> str:
    prefix = f"{output_dir.resolve()}{os.sep}"
    available = (
        _MAX_OUTPUT_PATH_UNITS
        - _utf16_units(prefix)
        - _utf16_units(tail)
    )
    if available < 8:
        raise PipelineError(
            "The output folder is too deep for reliable Windows handling. "
            "Move FrameMend closer to the drive root."
        )
    if _utf16_units(stem) <= available:
        return stem
    import hashlib

    digest = hashlib.sha256(source.name.encode("utf-8")).hexdigest()[
        :_NAME_HASH_UNITS
    ]
    marker = f"_{digest}"
    shortened = _truncate_utf16(stem, available - _utf16_units(marker)).rstrip(
        " ."
    )
    return f"{shortened}{marker}" if shortened else _truncate_utf16(
        digest, available
    )


def _reserve_output(
    output_dir: Path,
    source: Path,
    index: int,
    *,
    visible_suffix: str,
    extension: str,
    reserved: set[str],
) -> Path:
    stem = _safe_stem(source, index)
    if stem.casefold().endswith("_clean") and visible_suffix.startswith("_clean"):
        stem = stem[: -len("_clean")]
    duplicate_index = 1
    while True:
        duplicate = "" if duplicate_index == 1 else f"_{duplicate_index}"
        tail = f"{duplicate}{visible_suffix}{extension}"
        fitted = _fit_stem(output_dir, source, stem, tail)
        candidate = output_dir / f"{fitted}{tail}"
        key = candidate.name.casefold()
        if key not in reserved and not candidate.exists():
            reserved.add(key)
            return candidate
        duplicate_index += 1


def _reserve_explicit_output(
    requested: Path,
    source: Path,
    *,
    default_extension: str,
    reserved: set[str],
) -> Path:
    """Resolve a user-supplied filename without overwriting any existing file."""

    requested = Path(requested).expanduser().resolve()
    requested.parent.mkdir(parents=True, exist_ok=True)
    if not requested.suffix:
        requested = requested.with_suffix(default_extension)
    if requested.resolve() == source.resolve():
        raise PipelineError("Source and output paths must differ")

    duplicate_index = 1
    while True:
        duplicate = "" if duplicate_index == 1 else f"_{duplicate_index}"
        tail = f"{duplicate}{requested.suffix}"
        fitted = _fit_stem(
            requested.parent,
            source,
            requested.stem,
            tail,
        )
        candidate = requested.with_name(f"{fitted}{tail}")
        key = candidate.name.casefold()
        if (
            candidate.resolve() != source.resolve()
            and key not in reserved
            and not candidate.exists()
        ):
            reserved.add(key)
            return candidate
        duplicate_index += 1


def _clean_extension(source: Path, quality: str) -> str:
    if OutputQuality(quality) == OutputQuality.LOSSLESS_MASTER:
        return ".mkv"
    return (
        source.suffix.casefold()
        if source.suffix.casefold() in VIDEO_SUFFIXES
        else ".mp4"
    )


def _nvidia_suffix(settings: BatchSettings, *, cleaned: bool) -> str:
    suffix = "_clean" if cleaned else ""
    if settings.denoise_strength:
        suffix += "_dn"
    if settings.deblur_strength:
        suffix += "_db"
    if settings.upscale_enabled:
        suffix += "_up"
    return suffix


def expand_inputs(
    values: Iterable[Path | str],
    *,
    recursive: bool = False,
) -> tuple[Path, ...]:
    """Expand files/directories deterministically without duplicates."""

    resolved: dict[str, Path] = {}
    for raw_value in values:
        value = Path(raw_value).expanduser().resolve()
        candidates: Iterable[Path]
        if value.is_dir():
            candidates = value.rglob("*") if recursive else value.glob("*")
        else:
            candidates = (value,)
        for candidate in candidates:
            if not candidate.is_file():
                continue
            if candidate.suffix.casefold() not in VIDEO_SUFFIXES:
                continue
            item = candidate.resolve()
            resolved[os.path.normcase(str(item))] = item
    return tuple(
        sorted(
            resolved.values(),
            key=lambda path: (str(path).casefold(), str(path)),
        )
    )


class BatchPipeline:
    """Sequential, recoverable FrameMend processing service."""

    def __init__(
        self,
        *,
        event_callback: BatchEventCallback | None = None,
    ) -> None:
        self._event_callback = event_callback

    def _emit(
        self,
        kind: str,
        message: str,
        **values: object,
    ) -> None:
        event = BatchEvent(kind=kind, message=message, **values)
        if self._event_callback is not None:
            self._event_callback(event)

    @staticmethod
    def _raise_if_cancelled(cancel_event: threading.Event | None) -> None:
        if cancel_event is not None and cancel_event.is_set():
            raise PipelineCancelled("Processing was cancelled")

    @staticmethod
    def _default_output_dir() -> Path:
        configured = os.environ.get("FRAMEMEND_DATA_DIR")
        data_root = (
            Path(configured).expanduser().resolve()
            if configured
            else Path(__file__).resolve().parents[1] / "user_data"
        )
        stamp = datetime.now(UTC).astimezone().strftime("%Y%m%d_%H%M%S")
        return (
            data_root
            / "cli_outputs"
            / f"{BATCH_OUTPUT_DIRECTORY_PREFIX}{stamp}_{uuid4().hex[:6]}"
        )

    @staticmethod
    def _prepare_models(
        settings: BatchSettings,
        cancel_event: threading.Event | None = None,
    ) -> None:
        if not settings.watermark:
            return
        cleaner = CleanerType(settings.cleaner)
        pack_name = {
            CleanerType.PROPAINTER: "propainter",
            CleanerType.DIFFUERASER: "diffueraser",
        }.get(cleaner)
        if pack_name is None:
            return
        try:
            install_model_pack(
                get_model_pack(pack_name),
                accept_noncommercial=settings.accept_noncommercial_terms,
                accept_unresolved_licenses=settings.accept_unresolved_licenses,
                cancel_event=cancel_event,
            )
        except ModelPackCancelled as exc:
            raise PipelineCancelled(str(exc)) from exc

    @staticmethod
    def _settings_for_manifest(settings: BatchSettings) -> dict[str, object]:
        return asdict(settings)

    def _plan_new_batch(
        self,
        request: BatchRequest,
        settings: BatchSettings,
    ) -> tuple[
        str,
        Path,
        Path,
        dict[str, object],
    ]:
        inputs = tuple(Path(path).expanduser().resolve() for path in request.inputs)
        if not inputs:
            raise PipelineError("No supported input videos were selected")
        for path in inputs:
            if not path.is_file():
                raise PipelineError(f"Input video does not exist: {path}")
        if request.explicit_output is not None and len(inputs) != 1:
            raise PipelineError("--output requires exactly one input video")

        batch_dir = (
            Path(request.output_dir).expanduser().resolve()
            if request.output_dir is not None
            else (
                Path(request.explicit_output).expanduser().resolve().parent
                if request.explicit_output is not None
                else self._default_output_dir()
            )
        )
        batch_dir.mkdir(parents=True, exist_ok=True)
        now = datetime.now(UTC).astimezone()
        batch_id = f"{now:%Y%m%d_%H%M%S}_{uuid4().hex[:6]}"
        reserved: set[str] = set()
        items: list[dict[str, object]] = []

        for index, source in enumerate(inputs, start=1):
            clean_output: Path | None = None
            if settings.watermark:
                if request.explicit_output is not None and not settings.nvidia_enabled:
                    clean_output = _reserve_explicit_output(
                        request.explicit_output,
                        source,
                        default_extension=_clean_extension(
                            source,
                            settings.output_quality,
                        ),
                        reserved=reserved,
                    )
                else:
                    clean_output = _reserve_output(
                        batch_dir,
                        source,
                        index,
                        visible_suffix="_clean",
                        extension=_clean_extension(
                            source,
                            settings.output_quality,
                        ),
                        reserved=reserved,
                    )

            nvidia_output: Path | None = None
            if settings.nvidia_enabled:
                nvidia_source = clean_output or source
                if request.explicit_output is not None:
                    nvidia_output = _reserve_explicit_output(
                        request.explicit_output,
                        source,
                        default_extension=(
                            ".mkv"
                            if nvidia_source.suffix.casefold() == ".mkv"
                            else ".mp4"
                        ),
                        reserved=reserved,
                    )
                else:
                    extension = (
                        ".mkv"
                        if nvidia_source.suffix.casefold() == ".mkv"
                        else ".mp4"
                    )
                    nvidia_output = _reserve_output(
                        batch_dir,
                        nvidia_source,
                        index,
                        visible_suffix=_nvidia_suffix(
                            settings,
                            cleaned=settings.watermark,
                        ),
                        extension=extension,
                        reserved=reserved,
                    )

            items.append(
                {
                    "index": index,
                    "source": source_fingerprint(source),
                    "intended_outputs": {
                        "clean": str(clean_output) if clean_output else None,
                        "nvidia": (
                            str(nvidia_output) if nvidia_output else None
                        ),
                    },
                    "clean_requested": settings.watermark,
                    "nvidia_requested": settings.nvidia_enabled,
                    "clean_publication_requested": (
                        settings.clean_master_retained
                    ),
                    "clean_disposition": (
                        "not_requested"
                        if not settings.watermark
                        else (
                            "retained"
                            if settings.clean_master_retained
                            else "temporary_until_nvidia"
                        )
                    ),
                    "clean_state": (
                        "pending" if settings.watermark else "skipped"
                    ),
                    "nvidia_state": (
                        "pending" if settings.nvidia_enabled else "skipped"
                    ),
                    "clean_validation": None,
                    "nvidia_validation": None,
                    "clean_last_error": None,
                    "nvidia_last_error": None,
                    "failures": [],
                    "warnings": [],
                }
            )

        state = new_batch_state(
            batch_id=batch_id,
            batch_dir=batch_dir,
            settings=self._settings_for_manifest(settings),
            items=items,
        )
        external_output = (
            request.explicit_output is not None
            or (
                request.output_dir is not None
                and request.interface.casefold() != "web"
            )
        )
        if external_output:
            manifest_root = batch_dir / BATCH_METADATA_DIRECTORY
            candidate_id = batch_id
            collision_index = 2
            while (manifest_root / f"{candidate_id}.json").exists():
                candidate_id = f"{batch_id}_{collision_index}"
                collision_index += 1
            if candidate_id != batch_id:
                batch_id = candidate_id
                state["batch_id"] = batch_id
            manifest = manifest_root / f"{batch_id}.json"
        else:
            manifest = batch_dir / BATCH_STATE_FILENAME
        write_batch_state(manifest, state)
        return batch_id, batch_dir, manifest, state

    def _load_recovery(
        self,
        manifest: Path,
        request: BatchRequest,
    ) -> tuple[
        str,
        Path,
        Path,
        BatchSettings,
        dict[str, object],
        list[str],
        dict[int, str],
    ]:
        manifest = Path(manifest).expanduser().resolve()
        state = load_batch_state(manifest)
        restored_values = dict(state["settings"])
        # Acceptance is an action for this invocation, not a durable API
        # credential. Preserve the exact processing settings but require every
        # manual recovery adapter to present its current explicit gates again.
        restored_values["accept_noncommercial_terms"] = (
            request.recovery_accept_noncommercial_terms
        )
        restored_values["accept_nvidia_terms"] = (
            request.recovery_accept_nvidia_terms
        )
        restored_values["accept_unresolved_licenses"] = (
            request.recovery_accept_unresolved_licenses
        )
        settings = BatchSettings.from_mapping(restored_values)
        def recovery_validation_progress(
            completed: int,
            total: int,
            item_index: int,
            stage: str,
        ) -> None:
            self._emit(
                "recovery_validation_progress",
                f"Validating completed outputs: {completed}/{total}",
                item_index=completed,
                total_items=total,
                stage="recovery",
                progress=(float(completed) / float(total)) if total else 1.0,
                details={
                    "validated_item_index": item_index,
                    "validated_stage": stage,
                },
            )

        notes = revalidate_for_resume(
            state,
            progress_callback=recovery_validation_progress,
        )
        unavailable_sources: dict[int, str] = {}
        for item in state["items"]:
            index = int(item.get("index", 0))
            clean_needs_source = bool(item.get("clean_requested")) and (
                item.get("clean_state") not in {"complete", "skipped"}
            )
            nvidia_needs_source = (
                bool(item.get("nvidia_requested"))
                and item.get("nvidia_state") not in {"complete", "skipped"}
                and not bool(item.get("clean_requested"))
            )
            # A completed item needs no original source. Likewise, an
            # interrupted NVIDIA derivative can resume from its independently
            # revalidated native clean master. Only stages that will actually
            # read the original input should enforce its persisted fingerprint.
            if not clean_needs_source and not nvidia_needs_source:
                continue
            expected = item.get("source")
            source_path: Path | None = None
            if isinstance(expected, dict) and expected.get("path"):
                source_path = Path(str(expected["path"])).expanduser()
            verified_fingerprint = None
            if source_path is not None and isinstance(expected, dict):
                verified_fingerprint = verified_source_fingerprint_for_resume(
                    source_path,
                    expected,
                )
            if verified_fingerprint is not None:
                # A strong slow-path validation refreshes timestamp-only drift
                # and upgrades legacy Gradio fingerprints before the atomic
                # manifest write below.  Failed checks never mutate identity.
                if verified_fingerprint != expected:
                    item["source"] = verified_fingerprint
                continue

            source_name = (
                source_path.name if source_path is not None else f"item {index}"
            )
            message = (
                f"{source_name}: source changed or is missing; item {index} "
                "was not resumed"
            )
            unavailable_sources[index] = message

            # Record the problem on the first unfinished requested stage. A
            # future manual recovery resets this state to pending, so restoring
            # the persisted source identity makes the item retryable.
            retry_stage: str | None = None
            for stage in ("clean", "nvidia"):
                if (
                    item.get(f"{stage}_requested")
                    and item.get(f"{stage}_state")
                    not in {"complete", "skipped"}
                ):
                    retry_stage = stage
                    set_stage_state(
                        state,
                        index,
                        stage,
                        "failed",
                    )
                    break
            if retry_stage is not None:
                item[f"{retry_stage}_last_error"] = message
            failure_entry = {
                "item_index": index,
                "stage": "source",
                "message": message,
                "recorded_at": datetime.now(UTC).isoformat(timespec="seconds"),
            }
            item.setdefault("failures", []).append(dict(failure_entry))
            state.setdefault("failures", []).append(failure_entry)
        state["settings"] = self._settings_for_manifest(settings)
        state["status"] = "running"
        state["cancelled"] = False
        write_batch_state(manifest, state)
        return (
            str(state["batch_id"]),
            Path(str(state["batch_dir"])).expanduser().resolve(),
            manifest,
            settings,
            state,
            notes,
            unavailable_sources,
        )

    @staticmethod
    def _clean_is_public(
        settings: BatchSettings,
        item: dict[str, object],
    ) -> bool:
        """Return the persisted publication decision, with legacy fallback."""

        return bool(
            item.get(
                "clean_publication_requested",
                settings.clean_master_retained,
            )
        )

    @staticmethod
    def _consume_generated_clean_master(
        item: dict[str, object],
        *,
        batch_dir: Path,
    ) -> str | None:
        """Remove only a generated clean intermediate after final validation.

        The original source and NVIDIA derivative are guarded explicitly.  A
        cleanup failure is non-fatal: the native master remains validated and
        the caller publishes a warning instead of risking user media.
        """

        intended = item.get("intended_outputs")
        source_record = item.get("source")
        if not isinstance(intended, dict) or not isinstance(source_record, dict):
            return (
                "Generated clean intermediate metadata is incomplete; it "
                "was retained"
            )
        clean_value = intended.get("clean")
        nvidia_value = intended.get("nvidia")
        source_value = source_record.get("path")
        if not clean_value or not nvidia_value or not source_value:
            return (
                "Generated clean intermediate metadata is incomplete; it "
                "was retained"
            )

        clean_path = Path(str(clean_value)).expanduser().resolve()
        source_path = Path(str(source_value)).expanduser().resolve()
        nvidia_path = Path(str(nvidia_value)).expanduser().resolve()
        if clean_path in {source_path, nvidia_path}:
            return "Generated clean intermediate path was unsafe; it was retained"
        try:
            clean_path.relative_to(batch_dir.expanduser().resolve())
        except ValueError:
            return (
                "Generated clean intermediate was outside the batch output "
                "folder; it was retained"
            )
        if not clean_path.stem.casefold().endswith("_clean"):
            return (
                "Generated clean intermediate did not have the expected "
                "_clean suffix; it was retained"
            )
        if not clean_path.exists():
            item["clean_state"] = "skipped"
            item["clean_validation"] = None
            item["clean_disposition"] = "consumed_after_nvidia"
            return None
        clean_validation = item.get("clean_validation")
        if (
            not isinstance(clean_validation, dict)
            or not clean_validation.get("path")
            or Path(str(clean_validation["path"])).expanduser().resolve()
            != clean_path
            or not output_validation_matches(clean_path, clean_validation)
        ):
            return (
                "Generated clean intermediate changed after validation; it "
                "was retained"
            )
        try:
            clean_path.unlink()
        except FileNotFoundError:
            pass
        except OSError as exc:
            return (
                "Could not remove the generated clean intermediate; it was "
                f"retained: {exc}"
            )

        item["clean_state"] = "skipped"
        item["clean_validation"] = None
        item["clean_disposition"] = "consumed_after_nvidia"
        return None

    def _publish_retained_clean_fallbacks(
        self,
        *,
        settings: BatchSettings,
        state: dict[str, object],
        batch_dir: Path,
        published: list[Path],
        warnings: list[str],
        total: int,
        reason: str,
    ) -> None:
        """Surface validated temporary clean masters when NVIDIA cannot finish."""

        if not settings.watermark or settings.clean_master_retained:
            return
        known = {path.resolve() for path in published}
        for item in state.get("items", []):
            if not isinstance(item, dict) or item.get("clean_state") != "complete":
                continue
            validation = item.get("clean_validation")
            if not isinstance(validation, dict) or not validation.get("path"):
                continue
            clean_path = Path(str(validation["path"])).expanduser().resolve()
            intended = item.get("intended_outputs")
            source_record = item.get("source")
            intended_clean = (
                Path(str(intended.get("clean"))).expanduser().resolve()
                if isinstance(intended, dict) and intended.get("clean")
                else None
            )
            source_path = (
                Path(str(source_record.get("path"))).expanduser().resolve()
                if isinstance(source_record, dict) and source_record.get("path")
                else None
            )
            try:
                clean_path.relative_to(batch_dir.expanduser().resolve())
                inside_batch = True
            except ValueError:
                inside_batch = False
            if (
                intended_clean != clean_path
                or source_path == clean_path
                or not inside_batch
                or not clean_path.stem.casefold().endswith("_clean")
                or not output_validation_matches(clean_path, validation)
            ):
                warnings.append(
                    f"{clean_path.name}: {reason}; the generated clean "
                    "master was missing, moved, or changed after validation "
                    "and was not published as a validated output"
                )
                continue
            if clean_path in known:
                continue
            known.add(clean_path)
            published.append(clean_path)
            warning = (
                f"{clean_path.name}: {reason}; the generated clean master "
                "was retained for recovery"
            )
            warnings.append(warning)
            self._emit(
                "output_ready",
                f"Saved {clean_path.name}",
                item_index=int(item.get("index", 0)) or None,
                total_items=total,
                output_path=clean_path,
                stage="clean",
            )

    def run(self, request: BatchRequest) -> BatchResult:
        """Run or manually resume a sequential batch."""

        cancel_event = request.cancel_event
        processor: FrameMend | None = None
        fatal_error: BaseException | None = None
        diagnostics_outcome = "completed"
        if request.recovery_manifest is not None:
            (
                batch_id,
                batch_dir,
                manifest,
                settings,
                state,
                recovery_notes,
                unavailable_sources,
            ) = self._load_recovery(request.recovery_manifest, request)
        else:
            settings = request.settings.normalized()
            (
                batch_id,
                batch_dir,
                manifest,
                state,
            ) = self._plan_new_batch(request, settings)
            recovery_notes = []
            unavailable_sources = {}

        existing_diagnostics = get_run_diagnostics()
        diagnostics = start_run_diagnostics()
        owns_diagnostics = (
            diagnostics is not None and diagnostics is not existing_diagnostics
        )
        failures: list[str] = list(unavailable_sources.values())
        warnings: list[str] = list(recovery_notes)
        published: list[Path] = []
        total = len(state["items"])
        record_run_event(
            "batch_start",
            batch_id=batch_id,
            item_total=total,
            interface=request.interface,
        )
        set_run_activity("batch_start", batch_id=batch_id, item_total=total)
        self._emit(
            "batch_started",
            f"Batch {batch_id} started in {batch_dir}",
            total_items=total,
            details={"manifest": str(manifest)},
        )
        for index, message in unavailable_sources.items():
            self._emit(
                "item_failed",
                message,
                item_index=index,
                total_items=total,
                stage="source",
            )

        try:
            self._raise_if_cancelled(cancel_event)
            clean_work_pending = settings.watermark and any(
                bool(item.get("clean_requested"))
                and item.get("clean_state") not in {"complete", "skipped"}
                and int(item["index"]) not in unavailable_sources
                for item in state["items"]
            )
            if clean_work_pending:
                self._prepare_models(settings, cancel_event)
            if settings.watermark:
                if clean_work_pending:
                    try:
                        processor_kwargs: dict[str, object] = {
                            "cleaner_type": settings.cleaner,
                        }
                        if cancel_event is not None:
                            processor_kwargs["cancel_event"] = cancel_event
                        processor = FrameMend(**processor_kwargs)
                    except ModelPreparationCancelled as exc:
                        raise PipelineCancelled(str(exc)) from exc
                for item in state["items"]:
                    index = int(item["index"])
                    if item.get("clean_state") == "complete":
                        validation = item.get("clean_validation")
                        if (
                            isinstance(validation, dict)
                            and self._clean_is_public(settings, item)
                        ):
                            published.append(Path(str(validation["path"])))
                        continue
                    if index in unavailable_sources:
                        continue
                    if processor is None:
                        raise PipelineError(
                            "Recovery state contains pending cleanup work "
                            "without an initialized cleaner"
                        )
                    self._raise_if_cancelled(cancel_event)
                    source = Path(str(item["source"]["path"]))
                    output = Path(str(item["intended_outputs"]["clean"]))
                    set_stage_state(state, index, "clean", "running")
                    write_batch_state(manifest, state)
                    self._emit(
                        "item_started",
                        f"Cleaning {source.name}",
                        item_index=index,
                        total_items=total,
                        stage="clean",
                    )

                    def progress(percent: int, *, _index: int = index) -> None:
                        self._emit(
                            "item_progress",
                            f"Cleaning item {_index}: {percent}%",
                            item_index=_index,
                            total_items=total,
                            stage="clean",
                            progress=max(0.0, min(float(percent) / 100.0, 1.0)),
                        )

                    try:
                        processor.run(
                            source,
                            output,
                            progress_callback=progress,
                            output_quality=settings.output_quality,
                            mask_coverage=settings.mask_coverage,
                            cancel_event=cancel_event,
                        )
                    except AudioMergeError as exc:
                        recovered = Path(exc.recovery_path)
                        if recovered.resolve() != output.resolve():
                            recovered.replace(output)
                        warning = (
                            f"{source.name}: compatible audio could not be "
                            "restored; the validated video-only output was kept"
                        )
                        warnings.append(warning)
                        set_stage_state(
                            state,
                            index,
                            "clean",
                            "complete",
                            output_path=output,
                            warning=warning,
                        )
                    except Exception as exc:
                        if cancel_event is not None and cancel_event.is_set():
                            raise PipelineCancelled(
                                "Processing was cancelled"
                            ) from exc
                        message = f"{source.name}: {exc}"
                        failures.append(message)
                        set_stage_state(
                            state,
                            index,
                            "clean",
                            "failed",
                            error=str(exc),
                        )
                        write_batch_state(manifest, state)
                        self._emit(
                            "item_failed",
                            message,
                            item_index=index,
                            total_items=total,
                            stage="clean",
                        )
                        continue
                    else:
                        set_stage_state(
                            state,
                            index,
                            "clean",
                            "complete",
                            output_path=output,
                        )
                    write_batch_state(manifest, state)
                    if self._clean_is_public(settings, item):
                        published.append(output)
                        self._emit(
                            "output_ready",
                            f"Saved {output.name}",
                            item_index=index,
                            total_items=total,
                            output_path=output,
                            stage="clean",
                        )
                if processor is not None:
                    processor.close()
                    processor = None

            self._raise_if_cancelled(cancel_event)
            if settings.nvidia_enabled:
                jobs: list[NvidiaVFXJob] = []
                item_by_token: dict[str, dict[str, object]] = {}
                for item in state["items"]:
                    index = int(item["index"])
                    if item.get("nvidia_state") == "complete":
                        validation = item.get("nvidia_validation")
                        if isinstance(validation, dict):
                            published.append(Path(str(validation["path"])))
                        continue
                    if index in unavailable_sources:
                        continue
                    if settings.watermark and item.get("clean_state") != "complete":
                        continue
                    source = (
                        Path(str(item["intended_outputs"]["clean"]))
                        if settings.watermark
                        else Path(str(item["source"]["path"]))
                    )
                    output = Path(str(item["intended_outputs"]["nvidia"]))
                    token = f"{index}-{uuid4().hex[:10]}"
                    jobs.append(
                        NvidiaVFXJob(
                            token=token,
                            input_path=source,
                            output_path=output,
                            target=settings.upscale_target
                            or NvidiaVSRTarget.UHD.value,
                            quality=settings.upscale_quality,
                            denoise_strength=settings.denoise_strength,
                            deblur_strength=settings.deblur_strength,
                            upscale_enabled=settings.upscale_enabled,
                            codec=settings.codec,
                        )
                    )
                    item_by_token[token] = item
                    set_stage_state(state, index, "nvidia", "running")
                write_batch_state(manifest, state)

                if jobs:
                    set_run_activity("nvidia_setup", batch_id=batch_id)
                    prepare_nvidia_vfx_runtime(
                        accept_terms=settings.accept_nvidia_terms,
                        progress_callback=lambda event: self._emit(
                            "runtime_progress",
                            str(
                                event.get("message")
                                or event.get("event")
                                or event
                            ),
                            stage="nvidia",
                            details=dict(event),
                        ),
                        cancel_event=cancel_event,
                    )

                    def nvidia_event(event: dict[str, object]) -> None:
                        token = str(event.get("token") or "")
                        item = item_by_token.get(token)
                        self._emit(
                            "nvidia_progress",
                            str(
                                event.get("message")
                                or event.get("event")
                                or event
                            ),
                            item_index=(
                                int(item["index"])
                                if item is not None
                                else None
                            ),
                            total_items=total,
                            stage="nvidia",
                            details=dict(event),
                        )

                    for outcome in run_nvidia_vfx_batch(
                        jobs,
                        event_callback=nvidia_event,
                        cancel_event=cancel_event,
                    ):
                        self._raise_if_cancelled(cancel_event)
                        item = item_by_token[outcome.job.token]
                        index = int(item["index"])
                        if outcome.success and outcome.output_path is not None:
                            set_stage_state(
                                state,
                                index,
                                "nvidia",
                                "complete",
                                output_path=outcome.output_path,
                                warning=outcome.warning,
                            )
                            if outcome.warning:
                                warnings.append(
                                    f"{outcome.job.input_path.name}: "
                                    f"{outcome.warning}"
                                )
                            if (
                                settings.watermark
                                and not self._clean_is_public(settings, item)
                            ):
                                live_item = next(
                                    candidate
                                    for candidate in state["items"]
                                    if int(candidate["index"]) == index
                                )
                                cleanup_warning = (
                                    self._consume_generated_clean_master(
                                        live_item,
                                        batch_dir=batch_dir,
                                    )
                                )
                                if cleanup_warning:
                                    warnings.append(
                                        f"{outcome.job.input_path.name}: "
                                        f"{cleanup_warning}"
                                    )
                                    self._publish_retained_clean_fallbacks(
                                        settings=settings,
                                        state={"items": [live_item]},
                                        batch_dir=batch_dir,
                                        published=published,
                                        warnings=warnings,
                                        total=total,
                                        reason=(
                                            "the generated clean master "
                                            "could not be consumed"
                                        ),
                                    )
                            published.append(outcome.output_path)
                            self._emit(
                                "output_ready",
                                f"Saved {outcome.output_path.name}",
                                item_index=index,
                                total_items=total,
                                output_path=outcome.output_path,
                                stage="nvidia",
                            )
                        else:
                            message = (
                                f"{outcome.job.input_path.name}: "
                                f"{outcome.error or 'NVIDIA processing failed'}"
                            )
                            failures.append(message)
                            set_stage_state(
                                state,
                                index,
                                "nvidia",
                                "failed",
                                error=(
                                    outcome.error
                                    or "NVIDIA processing failed"
                                ),
                            )
                            self._emit(
                                "item_failed",
                                message,
                                item_index=index,
                                total_items=total,
                                stage="nvidia",
                            )
                            if (
                                settings.watermark
                                and not self._clean_is_public(settings, item)
                            ):
                                self._publish_retained_clean_fallbacks(
                                    settings=settings,
                                    state={"items": [item]},
                                    batch_dir=batch_dir,
                                    published=published,
                                    warnings=warnings,
                                    total=total,
                                    reason="NVIDIA processing failed",
                                )
                        write_batch_state(manifest, state)
                    self._raise_if_cancelled(cancel_event)

            state["cancelled"] = False
            state["status"] = "failed" if failures else "complete"
            diagnostics_outcome = "failed" if failures else "completed"
            write_batch_state(manifest, state)
            result = BatchResult(
                batch_id=batch_id,
                batch_dir=batch_dir,
                manifest_path=manifest,
                outputs=tuple(dict.fromkeys(path.resolve() for path in published)),
                failures=tuple(failures),
                warnings=tuple(warnings),
            )
            self._emit(
                "batch_finished",
                (
                    f"Batch finished with {len(failures)} failure(s)"
                    if failures
                    else "Batch completed successfully"
                ),
                total_items=total,
                details={
                    "outputs": [str(path) for path in result.outputs],
                    "failures": list(result.failures),
                },
            )
            record_run_event(
                "batch_finished",
                batch_id=batch_id,
                outcome=diagnostics_outcome,
                failure_count=len(failures),
                output_count=len(result.outputs),
            )
            set_run_activity(
                "batch_finished",
                batch_id=batch_id,
                outcome=diagnostics_outcome,
                failure_count=len(failures),
                output_count=len(result.outputs),
            )
            return result
        except PipelineCancelled as exc:
            diagnostics_outcome = "cancelled"
            self._publish_retained_clean_fallbacks(
                settings=settings,
                state=state,
                batch_dir=batch_dir,
                published=published,
                warnings=warnings,
                total=total,
                reason="NVIDIA processing did not complete",
            )
            state["cancelled"] = True
            state["status"] = "cancelled"
            write_batch_state(manifest, state)
            self._emit("batch_cancelled", str(exc), total_items=total)
            record_run_event(
                "batch_cancelled",
                batch_id=batch_id,
                outcome="cancelled",
            )
            set_run_activity(
                "batch_cancelled",
                batch_id=batch_id,
                outcome="cancelled",
            )
            return BatchResult(
                batch_id=batch_id,
                batch_dir=batch_dir,
                manifest_path=manifest,
                outputs=tuple(dict.fromkeys(path.resolve() for path in published)),
                failures=tuple(failures),
                warnings=tuple(warnings),
                cancelled=True,
            )
        except BaseException as exc:
            fatal_error = exc
            diagnostics_outcome = "failed"
            self._publish_retained_clean_fallbacks(
                settings=settings,
                state=state,
                batch_dir=batch_dir,
                published=published,
                warnings=warnings,
                total=total,
                reason="NVIDIA processing did not complete",
            )
            state["status"] = "failed"
            state.setdefault("failures", []).append(
                {
                    "stage": "batch",
                    "message": str(exc),
                }
            )
            write_batch_state(manifest, state)
            self._emit("batch_failed", str(exc), total_items=total)
            record_run_event(
                "batch_failed",
                batch_id=batch_id,
                outcome="failed",
                error=str(exc),
            )
            set_run_activity(
                "batch_failed",
                batch_id=batch_id,
                outcome="failed",
                error=str(exc),
            )
            raise
        finally:
            if processor is not None:
                processor.close()
            if owns_diagnostics and diagnostics is not None:
                diagnostics.close(
                    outcome=diagnostics_outcome,
                    error=fatal_error,
                )


def dismiss_recovery_manifest(path: Path) -> None:
    """Mark a recoverable batch abandoned without deleting any files."""

    mark_abandoned(path)


def process_batch(
    request: BatchRequest,
    *,
    event_callback: BatchEventCallback | None = None,
) -> BatchResult:
    """Process a new or recovery request through the shared pipeline."""

    return BatchPipeline(event_callback=event_callback).run(request)


def recover_batch(
    manifest: Path,
    *,
    event_callback: BatchEventCallback | None = None,
    cancel_event: threading.Event | None = None,
    accept_noncommercial_terms: bool = False,
    accept_nvidia_terms: bool = False,
    accept_unresolved_licenses: bool = False,
    interface: str = "python",
) -> BatchResult:
    """Manually resume only pending or invalidated work from a manifest."""

    return process_batch(
        BatchRequest(
            recovery_manifest=Path(manifest),
            cancel_event=cancel_event,
            recovery_accept_noncommercial_terms=accept_noncommercial_terms,
            recovery_accept_nvidia_terms=accept_nvidia_terms,
            recovery_accept_unresolved_licenses=accept_unresolved_licenses,
            interface=interface,
        ),
        event_callback=event_callback,
    )
