"""Create a deterministic ZIP64 archive for a portable Windows folder."""

from __future__ import annotations

import argparse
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


def _is_ignored_build_artifact(path: Path, source: Path) -> bool:
    relative = path.relative_to(source)
    return bool(
        IGNORED_DIRECTORY_NAMES.intersection(relative.parts)
        or path.suffix.lower() in IGNORED_SUFFIXES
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
