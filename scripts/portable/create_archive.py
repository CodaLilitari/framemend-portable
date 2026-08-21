"""Create a deterministic ZIP64 archive for a portable Windows folder."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

ALREADY_COMPRESSED = {
    ".7z",
    ".avi",
    ".gz",
    ".jpg",
    ".jpeg",
    ".mp4",
    ".png",
    ".pt",
    ".pth",
    ".whl",
    ".zip",
}
FIXED_TIME = (2025, 1, 1, 0, 0, 0)
IGNORED_DIRECTORY_NAMES = {"__pycache__"}
IGNORED_SUFFIXES = {".pyc", ".pyo"}
REQUIRED_RELEASE_FILES = {
    "ASSET_PROVENANCE.json",
    "LICENSE",
    "launcher.dat",
    "THIRD_PARTY_COMPONENTS.json",
    "THIRD_PARTY_NOTICES.md",
    "UPDATE_MANIFEST.json",
}
PRIVATE_STAGE_ROOTS = {"ffmpeg", "models", "python", "user_data"}
PRIVATE_ROOT_AUDIT = ["user_data", "models", "python", "ffmpeg"]
UPDATE_METADATA_FILES = {"UPDATE_MANIFEST.json", "launcher.dat"}
UPDATE_CHANNEL = "preview"
UPDATE_REPOSITORY = "andreipemberton/framemend-portable"
REQUIRED_LAUNCHER_FILES = (
    "run.bat",
    "framemend-cli.bat",
    "scripts/portable/launch_windows.ps1",
    "scripts/portable/launch_cli_windows.ps1",
    "scripts/portable/check_update_windows.ps1",
    "scripts/portable/apply_update_windows.ps1",
)
LAUNCHER_AUDIT_FILES = (*REQUIRED_LAUNCHER_FILES, "launcher.dat")
_VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+(?:-rc\.[0-9]+)?$")
_COMMIT_RE = re.compile(r"^(?:[0-9a-fA-F]{40}|[0-9a-fA-F]{64})$")


def _is_private_stage_root(name: str) -> bool:
    folded = name.casefold()
    return (
        folded in PRIVATE_STAGE_ROOTS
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
    """Yield regular files deterministically without crossing reparse points."""

    if _is_reparse_path(root):
        raise RuntimeError(f"portable stage is a reparse point: {root}")
    for directory, directory_names, file_names in os.walk(
        root,
        topdown=True,
        followlinks=False,
    ):
        directory_names.sort()
        file_names.sort()
        current = Path(directory)
        if _is_reparse_path(current):
            raise RuntimeError(f"reparse directory is not portable: {current}")
        for name in directory_names:
            child = current / name
            if _is_reparse_path(child):
                raise RuntimeError(f"reparse directory is not portable: {child}")
        for name in file_names:
            child = current / name
            if _is_reparse_path(child) or not child.is_file():
                raise RuntimeError(f"special files are not portable: {child}")
            yield child


def _load_json(path: Path, description: str) -> dict[str, object]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise RuntimeError(f"Invalid {description}: {exc}") from exc
    if not isinstance(payload, dict):
        raise TypeError(f"Invalid {description}: expected a JSON object")
    return payload


def _is_ignored_build_artifact(path: Path, source: Path) -> bool:
    relative = path.relative_to(source)
    return bool(
        IGNORED_DIRECTORY_NAMES.intersection(relative.parts)
        or path.suffix.lower() in IGNORED_SUFFIXES
    )


def _validate_release_stage(source: Path) -> None:
    """Reject a local FullOffline stage or leaked private payload."""
    if (source / "FULL_OFFLINE_LOCAL_ONLY.txt").exists():
        raise RuntimeError("FullOffline is local-only and cannot be archived")

    manifest_path = source / "PORTABLE_BUILD.json"
    if not manifest_path.is_file():
        raise RuntimeError(
            "Portable release stage is missing PORTABLE_BUILD.json"
        )
    manifest = _load_json(manifest_path, "portable build manifest")
    if (
        manifest.get("build_schema") != 6
        or manifest.get("package_flavor") != "starter"
        or manifest.get("release_eligible") is not True
        or manifest.get("updater_schema") != 1
        or manifest.get("updater_aware") is not True
        or manifest.get("update_channel") != UPDATE_CHANNEL
        or manifest.get("update_repository") != UPDATE_REPOSITORY
        or manifest.get("immutable_release_required") is not True
        or manifest.get("update_manifest") != "UPDATE_MANIFEST.json"
        or manifest.get("commit_marker_file") != "launcher.dat"
        or manifest.get("private_roots") != PRIVATE_ROOT_AUDIT
        or manifest.get("launcher_files") != list(LAUNCHER_AUDIT_FILES)
        or not isinstance(manifest.get("application_version"), str)
        or not manifest.get("application_version")
        or not isinstance(manifest.get("release_tag"), str)
        or not manifest.get("release_tag")
        or not isinstance(manifest.get("source_commit"), str)
        or not manifest.get("source_commit")
    ):
        raise RuntimeError(
            "Only an updater-aware, release-eligible lean starter stage may "
            "be archived"
        )

    missing = sorted(
        name for name in REQUIRED_RELEASE_FILES if not (source / name).is_file()
    )
    if missing:
        raise RuntimeError(
            "Starter stage is missing compliance files: " + ", ".join(missing)
        )

    leaked: list[str] = []
    stage_files = tuple(
        sorted(
            _iter_regular_files(source),
            key=lambda candidate: candidate.relative_to(source).as_posix(),
        )
    )
    for path in stage_files:
        relative = path.relative_to(source)
        if relative.parts and _is_private_stage_root(relative.parts[0]):
            leaked.append(relative.as_posix())
    if leaked:
        raise RuntimeError(
            "Starter stage contains private runtime/model payload: "
            + ", ".join(sorted(leaked))
        )

    update_manifest_path = source / "UPDATE_MANIFEST.json"
    launcher_path = source / "launcher.dat"
    update_manifest_bytes = update_manifest_path.read_bytes()
    if update_manifest_bytes.startswith(b"\xef\xbb\xbf"):
        raise RuntimeError("UPDATE_MANIFEST.json must be UTF-8 without a BOM")
    launcher_bytes = launcher_path.read_bytes()
    if launcher_bytes.startswith(b"\xef\xbb\xbf"):
        raise RuntimeError("launcher.dat must be UTF-8 without a BOM")
    update_manifest = _load_json(update_manifest_path, "update manifest")
    launcher = _load_json(launcher_path, "launcher state")

    required_update_keys = {
        "schema",
        "product",
        "version",
        "release_tag",
        "source_commit",
        "archive_root",
        "minimum_updater_schema",
        "files",
        "delete",
    }
    if set(update_manifest) != required_update_keys:
        raise RuntimeError("Update manifest keys do not match updater schema 1")
    required_launcher_keys = {
        "schema",
        "product",
        "application_version",
        "release_tag",
        "source_commit",
        "update_manifest_sha256",
        "updater_schema",
    }
    if set(launcher) != required_launcher_keys:
        raise RuntimeError("launcher.dat keys do not match launcher schema 1")
    if update_manifest.get("schema") != 1:
        raise RuntimeError("Update manifest schema must be 1")
    if launcher.get("schema") != 1:
        raise RuntimeError("Launcher state schema must be 1")
    expected_version = manifest.get("application_version")
    expected_tag = manifest.get("release_tag")
    expected_commit = manifest.get("source_commit")
    if (
        not isinstance(expected_version, str)
        or _VERSION_RE.fullmatch(expected_version) is None
        or expected_tag != f"windows-cuda-v{expected_version}"
        or _COMMIT_RE.fullmatch(str(expected_commit)) is None
        or source.name
        != f"FrameMend-Portable-Windows-CUDA-v{expected_version}"
    ):
        raise RuntimeError("Portable build release identity is not canonical")
    if (
        update_manifest.get("product") != "framemend-portable"
        or update_manifest.get("version") != expected_version
        or update_manifest.get("release_tag") != expected_tag
        or update_manifest.get("source_commit") != expected_commit
        or update_manifest.get("minimum_updater_schema") != 1
        or update_manifest.get("delete") != []
    ):
        raise RuntimeError("Update manifest disagrees with PORTABLE_BUILD.json")
    if (
        launcher.get("product") != "framemend-portable"
        or launcher.get("application_version") != expected_version
        or launcher.get("release_tag") != expected_tag
        or launcher.get("source_commit") != expected_commit
        or launcher.get("updater_schema") != 1
    ):
        raise RuntimeError("Launcher state disagrees with PORTABLE_BUILD.json")
    if update_manifest.get("archive_root") != source.name:
        raise RuntimeError("Update manifest archive_root does not match stage name")
    manifest_digest = hashlib.sha256(update_manifest_bytes).hexdigest()
    if launcher.get("update_manifest_sha256") != manifest_digest:
        raise RuntimeError("launcher.dat does not bind the exact update manifest")

    records = update_manifest.get("files")
    if not isinstance(records, list):
        raise TypeError("Update manifest files must be a list")
    expected_files: dict[str, tuple[int, str]] = {}
    for record in records:
        if not isinstance(record, dict):
            raise TypeError("Invalid managed file record")
        relative = record.get("path")
        size = record.get("size")
        sha256 = record.get("sha256")
        parsed = PurePosixPath(relative) if isinstance(relative, str) else None
        if (
            not isinstance(relative, str)
            or not relative
            or "\\" in relative
            or parsed is None
            or parsed.is_absolute()
            or ".." in parsed.parts
            or ":" in parsed.parts[0]
            or relative in UPDATE_METADATA_FILES
            or not isinstance(size, int)
            or size < 0
            or not isinstance(sha256, str)
            or len(sha256) != 64
            or any(character not in "0123456789abcdefABCDEF" for character in sha256)
        ):
            raise RuntimeError(f"Invalid managed file record: {record!r}")
        folded = relative.casefold()
        if folded in expected_files:
            raise RuntimeError(
                f"Duplicate case-insensitive managed file path: {relative}"
            )
        expected_files[folded] = (size, sha256.lower())

    actual_files: dict[str, Path] = {}
    for path in stage_files:
        if _is_ignored_build_artifact(path, source):
            continue
        relative = path.relative_to(source).as_posix()
        if relative in UPDATE_METADATA_FILES:
            continue
        folded = relative.casefold()
        if folded in actual_files:
            raise RuntimeError(
                f"Case-insensitive archive path collision: {relative}"
            )
        actual_files[folded] = path
    if set(actual_files) != set(expected_files):
        missing_managed = sorted(set(expected_files) - set(actual_files))
        unexpected = sorted(set(actual_files) - set(expected_files))
        raise RuntimeError(
            "Update manifest does not exactly match staged files; missing="
            f"{missing_managed}, unexpected={unexpected}"
        )
    for folded, path in actual_files.items():
        expected_size, expected_hash = expected_files[folded]
        if path.stat().st_size != expected_size or _sha256(path) != expected_hash:
            raise RuntimeError(
                "Managed file failed size/SHA-256 validation: "
                f"{path.relative_to(source).as_posix()}"
            )

    for relative in REQUIRED_LAUNCHER_FILES:
        if not (source / relative).is_file():
            raise RuntimeError(f"Required updater launcher is missing: {relative}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()

    source = args.source.resolve()
    destination = args.destination.resolve()
    if not source.is_dir():
        raise SystemExit(f"source folder does not exist: {source}")
    if source == destination or source in destination.parents:
        raise SystemExit("destination must not be inside the source folder")
    _validate_release_stage(source)

    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".part")
    if temporary.exists():
        temporary.unlink()

    try:
        with ZipFile(
            temporary,
            "w",
            compression=ZIP_DEFLATED,
            compresslevel=6,
            allowZip64=True,
        ) as archive:
            for path in sorted(
                _iter_regular_files(source),
                key=lambda candidate: candidate.relative_to(source).as_posix(),
            ):
                if _is_ignored_build_artifact(path, source):
                    continue
                relative = Path(source.name) / path.relative_to(source)
                info = ZipInfo(relative.as_posix(), date_time=FIXED_TIME)
                info.create_system = 0
                info.external_attr = 0o100644 << 16
                compression = (
                    ZIP_STORED
                    if path.suffix.lower() in ALREADY_COMPRESSED
                    else ZIP_DEFLATED
                )
                info.compress_type = compression
                with path.open("rb") as source_file, archive.open(
                    info, "w", force_zip64=True
                ) as target_file:
                    while chunk := source_file.read(4 * 1024 * 1024):
                        target_file.write(chunk)

        os.replace(temporary, destination)
    except Exception:
        if temporary.exists():
            temporary.unlink()
        raise

    print(destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
