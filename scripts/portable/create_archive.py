"""Create a deterministic ZIP64 archive for a portable Windows folder."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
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
    "THIRD_PARTY_COMPONENTS.json",
    "THIRD_PARTY_NOTICES.md",
}
PRIVATE_STAGE_ROOTS = {"ffmpeg", "models", "python", "user_data"}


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
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise RuntimeError(f"Invalid portable build manifest: {exc}") from exc
    if (
        manifest.get("package_flavor") != "starter"
        or manifest.get("release_eligible") is not True
    ):
        raise RuntimeError(
            "Only a release-eligible lean starter stage may be archived"
        )

    missing = sorted(
        name for name in REQUIRED_RELEASE_FILES if not (source / name).is_file()
    )
    if missing:
        raise RuntimeError(
            "Starter stage is missing compliance files: " + ", ".join(missing)
        )

    leaked: list[str] = []
    for path in source.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(source)
        if relative.parts and relative.parts[0].casefold() in PRIVATE_STAGE_ROOTS:
            leaked.append(relative.as_posix())
    if leaked:
        raise RuntimeError(
            "Starter stage contains private runtime/model payload: "
            + ", ".join(sorted(leaked))
        )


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
            for path in sorted(source.rglob("*")):
                if path.is_dir() or _is_ignored_build_artifact(path, source):
                    continue
                if path.is_symlink():
                    raise RuntimeError(f"symbolic links are not portable: {path}")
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
