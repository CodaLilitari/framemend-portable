"""Generate deterministic metadata for a FrameMend portable update payload.

``UPDATE_MANIFEST.json`` inventories every application-managed file in a
starter stage except itself and ``launcher.dat``.  The latter is written only
after the final manifest bytes exist and binds those bytes by SHA-256.  This
breaks the otherwise unavoidable self-hash cycle and lets the Windows updater
commit ``launcher.dat`` last.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
from pathlib import Path, PurePosixPath
from typing import Any

UPDATE_MANIFEST_NAME = "UPDATE_MANIFEST.json"
LAUNCHER_STATE_NAME = "launcher.dat"
UPDATE_MANIFEST_SCHEMA = 1
UPDATER_SCHEMA = 1
PRODUCT = "framemend-portable"
UPDATE_CHANNEL = "preview"
UPDATE_REPOSITORY = "andreipemberton/framemend-portable"
PRIVATE_ROOTS = ("user_data", "models", "python", "ffmpeg")
LAUNCHER_FILES = (
    "run.bat",
    "framemend-cli.bat",
    "scripts/portable/launch_windows.ps1",
    "scripts/portable/launch_cli_windows.ps1",
    "scripts/portable/check_update_windows.ps1",
    "scripts/portable/apply_update_windows.ps1",
)
LAUNCHER_AUDIT_FILES = (*LAUNCHER_FILES, LAUNCHER_STATE_NAME)
_METADATA_NAMES = frozenset({UPDATE_MANIFEST_NAME, LAUNCHER_STATE_NAME})
_IGNORED_DIRECTORY_NAMES = frozenset({"__pycache__"})
_IGNORED_SUFFIXES = frozenset({".pyc", ".pyo"})
_VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+(?:-rc\.[0-9]+)?$")
_COMMIT_RE = re.compile(r"^(?:[0-9a-fA-F]{40}|[0-9a-fA-F]{64})$")


def _is_private_root(name: str) -> bool:
    folded = name.casefold()
    return (
        folded in PRIVATE_ROOTS
        or folded.startswith(("python.previous.", "ffmpeg.previous."))
        or folded
        in {
            ".fm-py",
            ".fmold",
            ".framemend-python.installing",
            ".framemend-ffmpeg.installing",
        }
    )


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def _is_reparse_path(path: Path) -> bool:
    """Return whether *path* is a link/junction or another reparse point."""

    if path.is_symlink():
        return True
    is_junction = getattr(path, "is_junction", None)
    if is_junction is not None and is_junction():
        return True
    try:
        attributes = path.stat(follow_symlinks=False).st_file_attributes
    except (AttributeError, OSError):
        return False
    return bool(attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def _iter_regular_files(root: Path):
    """Yield a deterministic tree while refusing every reparse boundary."""

    if _is_reparse_path(root):
        raise RuntimeError(f"Portable stage is a reparse point: {root}")
    for directory, directory_names, file_names in os.walk(
        root,
        topdown=True,
        followlinks=False,
    ):
        directory_names.sort()
        file_names.sort()
        current = Path(directory)
        if _is_reparse_path(current):
            raise RuntimeError(f"Reparse directory is not portable: {current}")
        for name in directory_names:
            child = current / name
            if _is_reparse_path(child):
                raise RuntimeError(f"Reparse directory is not portable: {child}")
        for name in file_names:
            child = current / name
            if _is_reparse_path(child) or not child.is_file():
                raise RuntimeError(f"Special files are not portable: {child}")
            yield child


def _json_bytes(payload: dict[str, Any]) -> bytes:
    return (
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    ).encode("utf-8")


def _validated_relative_path(path: Path, root: Path) -> str:
    relative = path.relative_to(root)
    rendered = relative.as_posix()
    parsed = PurePosixPath(rendered)
    if (
        not rendered
        or parsed.is_absolute()
        or ".." in parsed.parts
        or "\\" in rendered
    ):
        raise RuntimeError(f"Unsafe managed path: {rendered!r}")
    return rendered


def managed_file_inventory(stage: Path) -> list[dict[str, object]]:
    """Return the exact, sorted application-managed file inventory."""

    root = Path(stage).resolve()
    if not root.is_dir():
        raise RuntimeError(f"Portable stage does not exist: {root}")

    records: list[dict[str, object]] = []
    folded_paths: dict[str, str] = {}
    for path in sorted(
        _iter_regular_files(root),
        key=lambda candidate: candidate.relative_to(root).as_posix(),
    ):
        relative = _validated_relative_path(path, root)
        if relative in _METADATA_NAMES:
            continue
        parsed_relative = PurePosixPath(relative)
        if (
            _IGNORED_DIRECTORY_NAMES.intersection(parsed_relative.parts)
            or path.suffix.casefold() in _IGNORED_SUFFIXES
        ):
            continue
        first_part = parsed_relative.parts[0]
        if _is_private_root(first_part):
            raise RuntimeError(
                "Starter update metadata cannot inventory private state/runtime: "
                f"{relative}"
            )
        folded = relative.casefold()
        existing = folded_paths.get(folded)
        if existing is not None:
            raise RuntimeError(
                "Case-insensitive managed path collision: "
                f"{existing!r} and {relative!r}"
            )
        folded_paths[folded] = relative
        records.append(
            {
                "path": relative,
                "sha256": _sha256(path),
                "size": path.stat().st_size,
            }
        )
    return records


def generate_update_metadata(
    stage: Path,
    *,
    application_version: str,
    release_tag: str,
    source_commit: str,
) -> tuple[Path, Path]:
    """Write the update manifest followed by its bound launcher state."""

    root = Path(stage).resolve()
    if _VERSION_RE.fullmatch(application_version) is None:
        raise RuntimeError(
            f"Invalid FrameMend application version: {application_version!r}"
        )
    expected_tag = f"windows-cuda-v{application_version}"
    if release_tag != expected_tag:
        raise RuntimeError(
            f"Release tag must be {expected_tag!r}, found {release_tag!r}"
        )
    expected_root = f"FrameMend-Portable-Windows-CUDA-v{application_version}"
    if root.name != expected_root:
        raise RuntimeError(
            f"Portable archive root must be {expected_root!r}, found {root.name!r}"
        )
    if _COMMIT_RE.fullmatch(source_commit) is None:
        raise RuntimeError("Source commit must be a 40- or 64-digit hash")
    portable_build_path = root / "PORTABLE_BUILD.json"
    try:
        portable_build = json.loads(
            portable_build_path.read_text(encoding="utf-8-sig")
        )
    except (OSError, ValueError) as exc:
        raise RuntimeError(f"Invalid PORTABLE_BUILD.json: {exc}") from exc
    expected_build_fields = {
        "build_schema": 6,
        "application_version": application_version,
        "release_tag": release_tag,
        "source_commit": source_commit,
        "package_flavor": "starter",
        "release_eligible": True,
        "updater_schema": UPDATER_SCHEMA,
        "updater_aware": True,
        "update_channel": UPDATE_CHANNEL,
        "update_repository": UPDATE_REPOSITORY,
        "immutable_release_required": True,
        "update_manifest": UPDATE_MANIFEST_NAME,
        "commit_marker_file": LAUNCHER_STATE_NAME,
        "private_roots": list(PRIVATE_ROOTS),
        "launcher_files": list(LAUNCHER_AUDIT_FILES),
    }
    for key, expected in expected_build_fields.items():
        if portable_build.get(key) != expected:
            raise RuntimeError(
                f"PORTABLE_BUILD.json {key!r} must be {expected!r}, "
                f"found {portable_build.get(key)!r}"
            )

    missing_launchers = [
        relative for relative in LAUNCHER_FILES if not (root / relative).is_file()
    ]
    if missing_launchers:
        raise RuntimeError(
            "Updater-aware portable stage is missing launcher files: "
            + ", ".join(missing_launchers)
        )

    inventory = managed_file_inventory(root)
    manifest = {
        "schema": UPDATE_MANIFEST_SCHEMA,
        "product": PRODUCT,
        "version": application_version,
        "release_tag": release_tag,
        "source_commit": source_commit,
        "archive_root": root.name,
        "minimum_updater_schema": UPDATER_SCHEMA,
        "files": inventory,
        "delete": [],
    }
    manifest_bytes = _json_bytes(manifest)
    manifest_path = root / UPDATE_MANIFEST_NAME
    manifest_path.write_bytes(manifest_bytes)

    launcher = {
        "schema": 1,
        "product": PRODUCT,
        "application_version": application_version,
        "release_tag": release_tag,
        "source_commit": source_commit,
        "update_manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "updater_schema": UPDATER_SCHEMA,
    }
    launcher_path = root / LAUNCHER_STATE_NAME
    launcher_path.write_bytes(_json_bytes(launcher))
    return manifest_path, launcher_path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", type=Path)
    parser.add_argument("--application-version", required=True)
    parser.add_argument("--release-tag", required=True)
    parser.add_argument("--source-commit", required=True)
    args = parser.parse_args()
    manifest, launcher = generate_update_metadata(
        args.stage,
        application_version=args.application_version,
        release_tag=args.release_tag,
        source_commit=args.source_commit,
    )
    print(manifest)
    print(launcher)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
