"""Durable state for resumable local Gradio video batches.

The state file intentionally contains only JSON-compatible values. It lives
either beside a unique batch output set or as a flat JSON sidecar below the
chosen output directory's ``.fm-b`` metadata tree, so a portable installation
can be moved without a database. Legacy metadata locations remain discoverable.
Every update is written through a short same-directory temporary file before
``os.replace`` makes it visible.
"""

from __future__ import annotations

import hashlib
import json
import os
from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path
from typing import Any
from uuid import uuid4

BATCH_STATE_FILENAME = "batch_state.json"
BATCH_METADATA_DIRECTORY = ".fm-b"
LEGACY_BATCH_METADATA_DIRECTORY = ".framemend-batches"
BATCH_OUTPUT_DIRECTORY_PREFIX = "b_"
LEGACY_BATCH_OUTPUT_DIRECTORY_PREFIX = "processed_"
_BATCH_STATE_TEMP_PREFIX = ".fm-s-"
BATCH_STATE_SCHEMA = 3
OUTPUT_VALIDATION_SCHEMA = 2
_RECOVERABLE_STATES = frozenset({"running", "cancelled", "interrupted", "failed"})
_TERMINAL_ITEM_STATES = frozenset({"complete", "skipped"})
_RETRYABLE_ITEM_STATES = frozenset({"failed", "interrupted", "pending", "running"})
_STAGES = ("clean", "nvidia")
_HASH_CHUNK_BYTES = 4 * 1024 * 1024


def _utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _stat_fingerprint(path: Path) -> dict[str, Any]:
    """Return the path metadata used around stable content hashing."""

    resolved = Path(path).expanduser().resolve()
    stat = resolved.stat()
    return {
        "path": str(resolved),
        "size": int(stat.st_size),
        "mtime_ns": int(stat.st_mtime_ns),
    }


def source_fingerprint(path: Path) -> dict[str, Any]:
    """Return a strong source identity suitable for durable batch recovery.

    New manifests persist a neutral SHA-256 digest in addition to the cheap
    path, size, and timestamp fast path.  Hashing is bracketed by metadata
    reads so a source that changes while a batch is being planned is never
    recorded as stable.
    """

    before = _stat_fingerprint(path)
    sha256 = _sha256_file(Path(before["path"]))
    after = _stat_fingerprint(path)
    if not _same_file_identity(before, after):
        raise OSError(f"Source changed while hashing: {before['path']}")
    return {**after, "sha256": sha256}


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(_HASH_CHUNK_BYTES), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _same_file_identity(
    first: dict[str, Any],
    second: dict[str, Any],
) -> bool:
    return (
        first["path"].casefold() == second["path"].casefold()
        and first["size"] == second["size"]
        and first["mtime_ns"] == second["mtime_ns"]
    )


def output_validation(path: Path) -> dict[str, Any]:
    """Record the validated output identity used to trust completed work.

    The processing backends perform their own media/container validation before
    returning success. The recovery record supplements that with a SHA-256
    content digest so even a same-size replacement with a preserved timestamp
    is never silently treated as complete after a restart.
    """

    before = _stat_fingerprint(path)
    if before["size"] <= 0:
        raise ValueError(f"Validated output is empty: {before['path']}")
    sha256 = _sha256_file(Path(before["path"]))
    after = _stat_fingerprint(path)
    if not _same_file_identity(before, after):
        raise OSError(f"Validated output changed while hashing: {before['path']}")
    return {
        **after,
        "validation_schema": OUTPUT_VALIDATION_SCHEMA,
        "sha256": sha256,
        "validated_at": _utc_now(),
    }


def _valid_sha256(value: Any) -> bool:
    if not isinstance(value, str) or len(value) != 64:
        return False
    return all(character in "0123456789abcdefABCDEF" for character in value)


def fingerprint_matches(path: Path, expected: dict[str, Any]) -> bool:
    """Return whether a file exactly matches its persisted identity.

    This strict helper remains the completed-output validation path. Source
    recovery uses :func:`verified_source_fingerprint_for_resume` so a
    timestamp-only rewrite can take the explicit strong-digest fallback.
    """

    try:
        current = _stat_fingerprint(path)
    except OSError:
        return False
    if not (
        current["path"].casefold() == str(expected.get("path", "")).casefold()
        and current["size"] == expected.get("size")
        and current["mtime_ns"] == expected.get("mtime_ns")
    ):
        return False

    expected_sha256 = expected.get("sha256")
    if expected_sha256 is None:
        return True
    if not _valid_sha256(expected_sha256):
        return False
    try:
        actual_sha256 = _sha256_file(Path(current["path"]))
        after = _stat_fingerprint(path)
    except OSError:
        return False
    return _same_file_identity(current, after) and (
        actual_sha256.casefold() == expected_sha256.casefold()
    )


def _installed_gradio_hash_seed_path() -> Path | None:
    """Locate Gradio's persisted seed without importing the Gradio package."""

    try:
        distribution = metadata.distribution("gradio")
    except metadata.PackageNotFoundError:
        return None
    candidate = Path(distribution.locate_file("gradio/hash_seed.txt"))
    return candidate.resolve() if candidate.is_file() else None


def _legacy_gradio_cache_fingerprint(
    path: Path,
    current: dict[str, Any],
    *,
    gradio_cache_root: Path | None,
    gradio_hash_seed_path: Path | None,
) -> dict[str, Any] | None:
    """Strongly validate an RC.9 Gradio upload and return its new identity.

    Gradio 5 stores uploads as ``<cache>/<seeded-sha256>/<filename>`` where the
    directory digest is SHA-256 over ``hash_seed || file_bytes``.  This narrow
    compatibility path is allowed only for a file directly below a configured
    Gradio cache root.  It does not import Gradio, trust timestamps, or weaken
    recovery for arbitrary legacy source paths.
    """

    configured_root = gradio_cache_root
    if configured_root is None:
        configured = os.environ.get("GRADIO_TEMP_DIR")
        if not configured:
            return None
        configured_root = Path(configured)
    try:
        root = Path(configured_root).expanduser().resolve()
        resolved = Path(current["path"]).resolve()
    except OSError:
        return None
    if resolved.parent.parent != root:
        return None
    expected_seeded_digest = resolved.parent.name
    if not _valid_sha256(expected_seeded_digest):
        return None

    seed_path = gradio_hash_seed_path or _installed_gradio_hash_seed_path()
    if seed_path is None:
        return None
    try:
        seed = Path(seed_path).read_text(encoding="utf-8").strip().encode("utf-8")
    except (OSError, UnicodeError):
        return None
    if not seed:
        return None

    neutral = hashlib.sha256()
    seeded = hashlib.sha256()
    seeded.update(seed)
    try:
        with resolved.open("rb") as handle:
            for chunk in iter(lambda: handle.read(_HASH_CHUNK_BYTES), b""):
                neutral.update(chunk)
                seeded.update(chunk)
        after = _stat_fingerprint(resolved)
    except OSError:
        return None
    if not _same_file_identity(current, after):
        return None
    if seeded.hexdigest().casefold() != expected_seeded_digest.casefold():
        return None
    return {**after, "sha256": neutral.hexdigest()}


def verified_source_fingerprint_for_resume(
    path: Path,
    expected: dict[str, Any],
    *,
    gradio_cache_root: Path | None = None,
    gradio_hash_seed_path: Path | None = None,
) -> dict[str, Any] | None:
    """Validate a source for resume and return a safe persisted fingerprint.

    Matching path, size, and timestamp is the normal no-I/O fast path.  A
    timestamp-only difference is accepted only after a strong content check:
    either the neutral digest stored by current manifests, or the persisted
    seeded Gradio-cache identity used by legacy schema-2 Web batches.  A
    successful slow-path check refreshes the timestamp and migrates legacy
    fingerprints to neutral SHA-256.  Path or size changes are never accepted.
    """

    try:
        current = _stat_fingerprint(path)
    except OSError:
        return None
    if not (
        current["path"].casefold() == str(expected.get("path", "")).casefold()
        and current["size"] == expected.get("size")
    ):
        return None
    if current["mtime_ns"] == expected.get("mtime_ns"):
        return deepcopy(expected)

    expected_sha256 = expected.get("sha256")
    if expected_sha256 is not None:
        if not _valid_sha256(expected_sha256):
            return None
        try:
            actual_sha256 = _sha256_file(Path(current["path"]))
            after = _stat_fingerprint(path)
        except OSError:
            return None
        if not _same_file_identity(current, after):
            return None
        if actual_sha256.casefold() != expected_sha256.casefold():
            return None
        return {**after, "sha256": actual_sha256}

    return _legacy_gradio_cache_fingerprint(
        path,
        current,
        gradio_cache_root=gradio_cache_root,
        gradio_hash_seed_path=gradio_hash_seed_path,
    )


def output_validation_matches(path: Path, expected: dict[str, Any]) -> bool:
    """Return whether a completed output has a current strong validation.

    Early RC8 development manifests recorded only size and timestamp. They
    remain loadable, but a manual resume conservatively retries those stages
    because the weak record cannot rule out same-size content replacement.
    """

    if expected.get("validation_schema") != OUTPUT_VALIDATION_SCHEMA:
        return False
    if not _valid_sha256(expected.get("sha256")):
        return False
    return fingerprint_matches(path, expected)


def new_batch_state(
    *,
    batch_id: str,
    batch_dir: Path,
    settings: dict[str, Any],
    items: list[dict[str, Any]],
) -> dict[str, Any]:
    """Create the canonical initial state payload."""
    now = _utc_now()
    return {
        "schema": BATCH_STATE_SCHEMA,
        "batch_id": str(batch_id),
        "batch_dir": str(Path(batch_dir).expanduser().resolve()),
        "status": "running",
        "created_at": now,
        "updated_at": now,
        "settings": deepcopy(settings),
        "items": deepcopy(items),
        "failures": [],
        "warnings": [],
        "cancelled": False,
        "pending_work": [],
        "completed_validations": [],
    }


def _refresh_summaries(payload: dict[str, Any]) -> None:
    """Refresh the explicit pending/completed indexes stored in the manifest."""

    pending_work: list[dict[str, Any]] = []
    completed_validations: list[dict[str, Any]] = []
    for item in payload.get("items", []):
        item_index = int(item.get("index", 0))
        for stage in _STAGES:
            if not item.get(f"{stage}_requested"):
                continue
            state = str(item.get(f"{stage}_state") or "pending")
            if state == "complete":
                validation = item.get(f"{stage}_validation")
                if isinstance(validation, dict):
                    completed_validations.append(
                        {
                            "item_index": item_index,
                            "stage": stage,
                            "output": deepcopy(validation),
                        }
                    )
            elif state != "skipped":
                pending_work.append(
                    {
                        "item_index": item_index,
                        "stage": stage,
                        "state": state,
                    }
                )
    payload["pending_work"] = pending_work
    payload["completed_validations"] = completed_validations


def write_batch_state(path: Path, payload: dict[str, Any]) -> Path:
    """Atomically persist a batch state file and return its resolved path."""
    target = Path(path).expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    document = deepcopy(payload)
    document["schema"] = BATCH_STATE_SCHEMA
    document["updated_at"] = _utc_now()
    _refresh_summaries(document)
    temporary = target.with_name(
        f"{_BATCH_STATE_TEMP_PREFIX}{uuid4().hex}.tmp"
    )
    try:
        with temporary.open("w", encoding="utf-8", newline="\n") as handle:
            json.dump(document, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, target)
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass
    payload.clear()
    payload.update(document)
    return target


def _migrate_schema_one(payload: dict[str, Any]) -> dict[str, Any]:
    """Translate RC.8's exclusive cleanup setting to independent effects."""

    migrated = deepcopy(payload)
    settings = migrated.get("settings")
    if not isinstance(settings, dict):
        raise TypeError("Batch state is missing settings")

    cleanup_mode = str(settings.pop("nvidia_cleanup", "off"))
    cleanup_strength = str(settings.pop("nvidia_cleanup_strength", "low"))
    if cleanup_mode not in {"off", "denoise", "deblur"}:
        raise ValueError(
            f"Unsupported schema-1 NVIDIA cleanup mode: {cleanup_mode!r}"
        )
    if cleanup_strength not in {"low", "medium", "high", "ultra"}:
        raise ValueError(
            "Unsupported schema-1 NVIDIA cleanup strength: "
            f"{cleanup_strength!r}"
        )

    settings["nvidia_denoise_strength"] = (
        cleanup_strength if cleanup_mode == "denoise" else None
    )
    settings["nvidia_deblur_strength"] = (
        cleanup_strength if cleanup_mode == "deblur" else None
    )
    migrated["schema"] = BATCH_STATE_SCHEMA
    return migrated


def load_batch_state(path: Path) -> dict[str, Any]:
    """Load state, retaining compatibility with schema-1/2 recovery data."""
    target = Path(path).expanduser().resolve()
    payload = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise TypeError("Batch state must be a JSON object")
    schema = payload.get("schema")
    if schema not in {1, 2, BATCH_STATE_SCHEMA}:
        raise ValueError(
            f"Unsupported batch state schema: {schema!r}"
        )
    if not isinstance(payload.get("settings"), dict):
        raise TypeError("Batch state is missing settings")
    items = payload.get("items")
    if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
        raise ValueError("Batch state is missing items")
    if schema == 1:
        payload = _migrate_schema_one(payload)
        write_batch_state(target, payload)
    return payload


def item_needs_work(item: dict[str, Any]) -> bool:
    """Return whether either requested stage is not terminal."""
    if item.get("clean_requested") and item.get("clean_state") not in (
        _TERMINAL_ITEM_STATES
    ):
        return True
    return bool(
        item.get("nvidia_requested")
        and item.get("nvidia_state") not in _TERMINAL_ITEM_STATES
    )


def set_stage_state(
    payload: dict[str, Any],
    item_index: int,
    stage: str,
    state: str,
    *,
    output_path: Path | None = None,
    error: str | None = None,
    warning: str | None = None,
) -> dict[str, Any]:
    """Update one processing stage and its structured history in memory."""

    if stage not in _STAGES:
        raise ValueError(f"Unknown recovery stage: {stage}")
    item = next(
        (
            candidate
            for candidate in payload.get("items", [])
            if int(candidate.get("index", 0)) == int(item_index)
        ),
        None,
    )
    if item is None:
        raise KeyError(f"Unknown recovery item index: {item_index}")
    validation: dict[str, Any] | None = None
    if state == "complete":
        if output_path is None:
            raise ValueError("A completed stage requires an output path")
        # Validate before publishing the terminal state in memory. If hashing
        # or filesystem validation fails, the caller can persist the existing
        # pending/running/failed state and recovery will still retry the stage.
        validation = output_validation(output_path)

    item[f"{stage}_state"] = str(state)
    if state == "complete":
        item[f"{stage}_validation"] = validation
        item[f"{stage}_last_error"] = None
    else:
        item[f"{stage}_validation"] = None
    if error:
        item[f"{stage}_last_error"] = str(error)
        entry = {
            "item_index": int(item_index),
            "stage": stage,
            "message": str(error),
            "recorded_at": _utc_now(),
        }
        item.setdefault("failures", []).append(deepcopy(entry))
        payload.setdefault("failures", []).append(entry)
    if warning:
        entry = {
            "item_index": int(item_index),
            "stage": stage,
            "message": str(warning),
            "recorded_at": _utc_now(),
        }
        item.setdefault("warnings", []).append(deepcopy(entry))
        payload.setdefault("warnings", []).append(entry)
    _refresh_summaries(payload)
    return item


RecoveryValidationCallback = Callable[[int, int, int, str], None]


def revalidate_for_resume(
    payload: dict[str, Any],
    *,
    progress_callback: RecoveryValidationCallback | None = None,
) -> list[str]:
    """Prepare interrupted state for retry and distrust changed outputs.

    Completed files remain complete only when their recorded SHA-256 validation
    still matches. Older weak validations are intentionally retried.
    Running/interrupted/failed stages become pending; this makes the user's
    explicit Resume action the only retry trigger.
    """

    messages: list[str] = []
    validation_total = sum(
        1
        for item in payload.get("items", [])
        for stage in _STAGES
        if item.get(f"{stage}_requested")
        and item.get(f"{stage}_state") == "complete"
    )
    validation_completed = 0
    for item in payload.get("items", []):
        item_index = int(item.get("index", 0))
        for stage in _STAGES:
            if not item.get(f"{stage}_requested"):
                continue
            state_key = f"{stage}_state"
            state = str(item.get(state_key) or "pending")
            if state == "complete":
                expected = item.get(f"{stage}_validation")
                output = item.get("intended_outputs", {}).get(stage)
                if (
                    not isinstance(expected, dict)
                    or not output
                    or not output_validation_matches(Path(output), expected)
                    or int(expected.get("size", 0)) <= 0
                ):
                    item[state_key] = "pending"
                    item[f"{stage}_validation"] = None
                    messages.append(
                        f"Item {item_index} {stage} output changed or is missing"
                    )
                validation_completed += 1
                if progress_callback is not None:
                    progress_callback(
                        validation_completed,
                        validation_total,
                        item_index,
                        stage,
                    )
            elif state in _RETRYABLE_ITEM_STATES:
                item[state_key] = "pending"
                item[f"{stage}_validation"] = None
        # A derivative produced from a clean master is only trustworthy while
        # that prerequisite remains validated. If the master was downgraded,
        # retry NVIDIA processing even when its own file hash still matches.
        clean_was_consumed = (
            item.get("clean_disposition") == "consumed_after_nvidia"
        )
        if (
            clean_was_consumed
            and item.get("nvidia_state") != "complete"
        ):
            item["clean_state"] = "pending"
            item["clean_validation"] = None
            item["clean_disposition"] = "temporary_until_nvidia"
            messages.append(
                f"Item {item_index} clean intermediate must be regenerated "
                "for NVIDIA retry"
            )
            clean_was_consumed = False
        if (
            item.get("clean_requested")
            and item.get("nvidia_requested")
            and not clean_was_consumed
            and item.get("clean_state") != "complete"
            and item.get("nvidia_state") == "complete"
        ):
            item["nvidia_state"] = "pending"
            item["nvidia_validation"] = None
            messages.append(
                f"Item {item_index} nvidia output depends on a clean master "
                "that must be regenerated"
            )
    payload["status"] = "running"
    payload["cancelled"] = False
    _refresh_summaries(payload)
    return messages


def is_recoverable(payload: dict[str, Any]) -> bool:
    """Return whether a payload represents unfinished, user-recoverable work."""
    return payload.get("status") in _RECOVERABLE_STATES and any(
        item_needs_work(item) for item in payload.get("items", [])
    )


@dataclass(frozen=True, slots=True)
class RecoverableBatch:
    manifest_path: Path
    batch_id: str
    updated_at: str
    pending_items: int
    total_items: int


def list_recoverable_batches(output_root: Path) -> list[RecoverableBatch]:
    """Return valid recoverable batches, newest first."""
    root = Path(output_root).expanduser().resolve()
    if not root.is_dir():
        return []
    batches: list[RecoverableBatch] = []
    candidates = {
        candidate.resolve()
        for candidate in (
            root / BATCH_STATE_FILENAME,
            *root.glob(
                f"{BATCH_OUTPUT_DIRECTORY_PREFIX}*/{BATCH_STATE_FILENAME}"
            ),
            *root.glob(
                f"{LEGACY_BATCH_OUTPUT_DIRECTORY_PREFIX}*/"
                f"{BATCH_STATE_FILENAME}"
            ),
            *root.glob(f"**/{BATCH_METADATA_DIRECTORY}/*.json"),
            *root.glob(
                f"**/{LEGACY_BATCH_METADATA_DIRECTORY}/*/"
                f"{BATCH_STATE_FILENAME}"
            ),
        )
        if candidate.is_file()
    }
    for manifest in candidates:
        try:
            payload = load_batch_state(manifest)
        except (
            OSError,
            TypeError,
            UnicodeError,
            json.JSONDecodeError,
            ValueError,
        ):
            continue
        if not is_recoverable(payload):
            continue
        items = payload["items"]
        batches.append(
            RecoverableBatch(
                manifest_path=manifest.resolve(),
                batch_id=str(
                    payload.get("batch_id")
                    or (
                        manifest.stem
                        if manifest.parent.name == BATCH_METADATA_DIRECTORY
                        else manifest.parent.name
                    )
                ),
                updated_at=str(payload.get("updated_at") or ""),
                pending_items=sum(item_needs_work(item) for item in items),
                total_items=len(items),
            )
        )
    return sorted(
        batches,
        key=lambda batch: (batch.updated_at, batch.batch_id),
        reverse=True,
    )


def mark_abandoned(path: Path) -> dict[str, Any]:
    """Mark a recovery record dismissed without deleting user data."""
    payload = load_batch_state(path)
    payload["status"] = "abandoned"
    write_batch_state(path, payload)
    return payload
