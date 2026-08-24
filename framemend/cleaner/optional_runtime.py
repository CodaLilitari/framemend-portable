"""Pinned ProPainter/DiffuEraser runtime loaded only after explicit setup.

The inference source is the MIT ComfyUI adapter archive at commit
``c8461876ad092206ccb1f951bb2ef5820ad7028f``. It contains attributed,
modified copies of DiffuEraser, Hugging Face, ProPainter, RAFT, and optical-flow
visualization source under their respective terms. Exact vendored-source
revision mapping remains explicitly unresolved. The verified archive is
allowlist-extracted under the application-local model folder; it is never
imported from a user's ComfyUI installation.
"""

from __future__ import annotations

import gc
import hashlib
import importlib
import importlib.util
import json
import os
import shutil
import stat
import sys
import types
import uuid
import zipfile
from collections.abc import Sequence
from pathlib import Path, PurePosixPath
from typing import Any

import numpy as np
import torch
from loguru import logger
from PIL import Image

from framemend.model_packs import (
    DIFFUERASER_MODEL_PACK,
    PROPAINTER_MODEL_PACK,
    ModelPackError,
    model_pack_root,
    require_model_pack,
)


class OptionalRuntimeLoadError(RuntimeError):
    """Raised when verified optional sources cannot be loaded."""


_SOURCE_COMMIT = "c8461876ad092206ccb1f951bb2ef5820ad7028f"
_PACKAGE_NAME = "_framemend_diffueraser_c846187"
_FP16_OVERLAY_MARKER = ".framemend-fp16-loader-v1"
_RUNTIME_SOURCE_MANIFEST = ".fm-src-v3.json"
_LEGACY_RUNTIME_SOURCE_MANIFEST = ".framemend-source-manifest-v2.json"
_INTERIM_SOURCE_MANIFEST = ".source-manifest.json"
_LEGACY_RUNTIME_LAYOUT_SCHEMA = 2
_RUNTIME_LAYOUT_SCHEMA = 3
_ARCHIVE_ROOT = f"ComfyUI_DiffuEraser-{_SOURCE_COMMIT}"
_EXTRACTION_DIRECTORY = "src"
_LEGACY_EXTRACTION_DIRECTORY = f"source-{_SOURCE_COMMIT[:7]}"
_RUNTIME_INSTALL_PREFIX = ".fm-src-i-"
_RUNTIME_BACKUP_PREFIX = ".fm-src-b-"
_RUNTIME_SOURCE_ALLOWLIST = frozenset(
    {
        "LICENSE",
        "libs/__init__.py",
        "libs/brushnet_CA.py",
        "libs/diffueraser.py",
        "libs/pipeline_diffueraser.py",
        "libs/transformer_temporal.py",
        "libs/unet_2d_blocks.py",
        "libs/unet_2d_condition.py",
        "libs/unet_3d_blocks.py",
        "libs/unet_motion_model.py",
        "libs/v1-inference.yaml",
        "propainter/inference.py",
        "propainter/RAFT/__init__.py",
        "propainter/RAFT/corr.py",
        "propainter/RAFT/extractor.py",
        "propainter/RAFT/raft.py",
        "propainter/RAFT/update.py",
        "propainter/RAFT/utils/__init__.py",
        "propainter/RAFT/utils/flow_viz.py",
        "propainter/RAFT/utils/frame_utils.py",
        "propainter/RAFT/utils/utils.py",
        "propainter/model/__init__.py",
        "propainter/model/misc.py",
        "propainter/model/propainter.py",
        "propainter/model/recurrent_flow_completion.py",
        "propainter/model/modules/__init__.py",
        "propainter/model/modules/base_module.py",
        "propainter/model/modules/deformconv.py",
        "propainter/model/modules/flow_comp_raft.py",
        "propainter/model/modules/flow_loss_utils.py",
        "propainter/model/modules/sparse_transformer.py",
        "propainter/model/modules/spectral_norm.py",
        "propainter/utils/__init__.py",
        "propainter/utils/download_util.py",
        "sd15_repo/model_index.json",
        "sd15_repo/scheduler/scheduler_config.json",
        "sd15_repo/tokenizer/merges.txt",
        "sd15_repo/tokenizer/special_tokens_map.json",
        "sd15_repo/tokenizer/tokenizer_config.json",
        "sd15_repo/tokenizer/vocab.json",
        "sd15_repo/vae/config.json",
    }
)
_FP16_OVERLAY_REPLACEMENTS = (
    (
        """        vae_config=AutoencoderKL.load_config(os.path.join(repo,"vae/config.json"))
        self.vae=AutoencoderKL.from_config(vae_config)
        self.vae.load_state_dict(load_file(ckpt_path) if ckpt_path.endswith(".safetensors") else torch.load(ckpt_path,weights_only=False),strict=False)""",
        """        vae_config = AutoencoderKL.load_config(
            os.path.join(repo, "vae/config.json")
        )
        self.vae = AutoencoderKL.from_pretrained(
            os.path.dirname(ckpt_path),
            torch_dtype=torch.float16,
            local_files_only=True,
            use_safetensors=True,
            sample_size=vae_config["sample_size"],
            force_upcast=vae_config.get("force_upcast", True),
            scaling_factor=vae_config.get("scaling_factor", 0.18215),
        )""",
    ),
    (
        """        self.brushnet = BrushNetModel.from_pretrained(diffueraser_path, subfolder="brushnet")""",
        """        self.brushnet = BrushNetModel.from_pretrained(
            diffueraser_path,
            subfolder="brushnet",
            torch_dtype=torch.float16,
            local_files_only=True,
            use_safetensors=True,
        )""",
    ),
    (
        """        self.unet_main = UNetMotionModel.from_pretrained(
            diffueraser_path, subfolder="unet_main",
        )""",
        """        self.unet_main = UNetMotionModel.from_pretrained(
            diffueraser_path,
            subfolder="unet_main",
            torch_dtype=torch.float16,
            local_files_only=True,
            use_safetensors=True,
        )""",
    ),
    (
        """        self.pipeline = StableDiffusionDiffuEraserPipeline.from_pretrained(
            repo,
            vae=self.vae,
            text_encoder=None,
            tokenizer=self.tokenizer,
            unet=self.unet_main,
            brushnet=self.brushnet,
            safety_checker=None,#no need\x20
        ).to(self.device, torch.float16)""",
        """        self.pipeline = StableDiffusionDiffuEraserPipeline.from_pretrained(
            repo,
            vae=self.vae,
            text_encoder=None,
            tokenizer=self.tokenizer,
            unet=self.unet_main,
            brushnet=self.brushnet,
            safety_checker=None,
            feature_extractor=None,
            requires_safety_checker=False,
            torch_dtype=torch.float16,
            local_files_only=True,
        ).to(self.device)""",
    ),
)


def _apply_diffueraser_fp16_overlay(source_root: Path) -> Path:
    """Apply the audited FP16 loader fix to the exact pinned source."""
    source_path = source_root / "libs" / "diffueraser.py"
    try:
        source = source_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise OptionalRuntimeLoadError(
            "The pinned DiffuEraser loader could not be read for its "
            "portable FP16 compatibility overlay"
        ) from exc

    patched = source
    changed = False
    for original, replacement in _FP16_OVERLAY_REPLACEMENTS:
        original_count = patched.count(original)
        replacement_count = patched.count(replacement)
        if original_count == 1 and replacement_count == 0:
            patched = patched.replace(original, replacement, 1)
            changed = True
            continue
        if original_count == 0 and replacement_count == 1:
            continue
        raise OptionalRuntimeLoadError(
            "The pinned DiffuEraser loader does not match the audited "
            "portable FP16 overlay. Repair the optional model pack before "
            "running DiffuEraser."
        )

    marker_path = source_root / _FP16_OVERLAY_MARKER
    marker_text = f"{_SOURCE_COMMIT}\n"
    if changed:
        temporary = source_path.with_name(source_path.name + ".framemend-updating")
        try:
            temporary.write_bytes(patched.encode("utf-8"))
            os.replace(temporary, source_path)
        except Exception:
            temporary.unlink(missing_ok=True)
            raise
    if (
        not marker_path.is_file()
        or marker_path.read_text(encoding="ascii") != marker_text
    ):
        marker_temporary = marker_path.with_name(marker_path.name + ".updating")
        try:
            marker_temporary.write_bytes(marker_text.encode("ascii"))
            os.replace(marker_temporary, marker_path)
        except Exception:
            marker_temporary.unlink(missing_ok=True)
            raise
    return source_root


def _runtime_allowlist_digest() -> str:
    payload = "\n".join(sorted(_RUNTIME_SOURCE_ALLOWLIST)) + "\n"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _runtime_source_artifact():
    relative_path = PurePosixPath(
        "runtime/ComfyUI_DiffuEraser-c846187.zip"
    )
    return next(
        artifact
        for artifact in PROPAINTER_MODEL_PACK.artifacts
        if artifact.relative_path == relative_path
    )


def _archive_source_files(
    source_zip: Path,
    *,
    expected_archive_size: int | None = None,
    expected_archive_sha256: str | None = None,
) -> dict[str, bytes]:
    """Return pristine allowlisted bytes from the verified pinned archive."""
    artifact = _runtime_source_artifact()
    expected_size = (
        artifact.size
        if expected_archive_size is None
        else expected_archive_size
    )
    expected_hash = (
        artifact.sha256
        if expected_archive_sha256 is None
        else expected_archive_sha256
    )
    try:
        if source_zip.stat().st_size != expected_size:
            raise OptionalRuntimeLoadError(
                f"Pinned optional runtime archive failed verification: "
                f"{source_zip}"
            )
        digest = hashlib.sha256(source_zip.read_bytes()).hexdigest()
    except OSError as exc:
        raise OptionalRuntimeLoadError(
            f"Pinned optional runtime archive could not be read: {source_zip}"
        ) from exc
    if digest != expected_hash:
        raise OptionalRuntimeLoadError(
            f"Pinned optional runtime archive failed verification: "
            f"{source_zip}"
        )

    files: dict[str, bytes] = {}
    seen_members: set[str] = set()
    try:
        with zipfile.ZipFile(source_zip) as archive:
            for member in archive.infolist():
                relative = PurePosixPath(member.filename)
                if (
                    len(relative.parts) < 2
                    or relative.parts[0] != _ARCHIVE_ROOT
                    or member.is_dir()
                ):
                    continue
                inner = PurePosixPath(*relative.parts[1:]).as_posix()
                if inner not in _RUNTIME_SOURCE_ALLOWLIST:
                    continue
                folded = inner.casefold()
                if folded in seen_members:
                    raise OptionalRuntimeLoadError(
                        f"Duplicate allowlisted runtime member: {inner}"
                    )
                seen_members.add(folded)
                files[inner] = archive.read(member)
    except (OSError, zipfile.BadZipFile) as exc:
        raise OptionalRuntimeLoadError(
            f"Pinned optional runtime archive could not be read: {source_zip}"
        ) from exc

    missing = sorted(_RUNTIME_SOURCE_ALLOWLIST - set(files))
    if missing:
        raise OptionalRuntimeLoadError(
            "The pinned optional runtime archive is missing audited files: "
            + ", ".join(missing)
        )
    return files


def _is_verified_diffueraser_fp16_overlay(
    source_root: Path,
    pristine_loader: bytes,
    actual_loader: bytes,
) -> bool:
    """Accept only FrameMend's exact deterministic loader transformation.

    Both the canonical LF output and the RC.9 Windows CRLF output are derived
    from the pinned archive bytes, rather than from the writable extraction
    manifest. That lets later runs accept FrameMend's known transformation
    without accepting arbitrary source or manifest edits.
    """
    marker_path = source_root / _FP16_OVERLAY_MARKER
    try:
        if (
            marker_path.read_text(encoding="ascii")
            != f"{_SOURCE_COMMIT}\n"
        ):
            return False
        patched = pristine_loader.decode("utf-8")
    except (OSError, UnicodeError):
        return False

    for original, replacement in _FP16_OVERLAY_REPLACEMENTS:
        if patched.count(original) != 1 or patched.count(replacement) != 0:
            return False
        patched = patched.replace(original, replacement, 1)

    canonical = patched.encode("utf-8")
    legacy_windows = patched.replace("\n", "\r\n").encode("utf-8")
    return actual_loader in (canonical, legacy_windows)


def _read_runtime_source_manifest(destination: Path) -> dict[str, Any] | None:
    payload: dict[str, Any] | None = None
    for marker_name in (
        _RUNTIME_SOURCE_MANIFEST,
        _LEGACY_RUNTIME_SOURCE_MANIFEST,
        _INTERIM_SOURCE_MANIFEST,
    ):
        try:
            candidate = json.loads(
                (destination / marker_name).read_text(encoding="utf-8")
            )
        except (OSError, ValueError):
            continue
        if isinstance(candidate, dict):
            payload = candidate
            break
    if payload is None:
        return None
    if (
        payload.get("schema") != _RUNTIME_LAYOUT_SCHEMA
        or payload.get("source_commit") != _SOURCE_COMMIT
        or payload.get("allowlist_sha256") != _runtime_allowlist_digest()
        or not isinstance(payload.get("files"), dict)
        or set(payload.get("files", {})) != _RUNTIME_SOURCE_ALLOWLIST
    ):
        return None
    return payload


def _is_reparse_path(path: Path) -> bool:
    """Return whether *path* is a link, junction, or other reparse point."""

    if path.is_symlink():
        return True
    try:
        attributes = getattr(os.lstat(path), "st_file_attributes", 0)
    except OSError:
        return False
    return bool(attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))


def _assert_safe_runtime_target(source_zip: Path, destination: Path) -> None:
    """Restrict extraction and replacement to the app-owned sibling target."""

    if not source_zip.is_file() or _is_reparse_path(source_zip):
        raise OptionalRuntimeLoadError(
            f"Refusing unsafe optional runtime archive: {source_zip}"
        )
    if destination.name != _EXTRACTION_DIRECTORY:
        raise OptionalRuntimeLoadError(
            f"Refusing foreign optional runtime target: {destination}"
        )
    try:
        archive_parent = source_zip.parent.resolve(strict=True)
        destination_parent = destination.parent.resolve(strict=True)
    except OSError as exc:
        raise OptionalRuntimeLoadError(
            "The optional runtime archive and extraction parent must exist"
        ) from exc
    if archive_parent != destination_parent:
        raise OptionalRuntimeLoadError(
            "The optional runtime extraction must remain beside its verified archive"
        )
    current = destination.parent
    while True:
        if _is_reparse_path(current):
            raise OptionalRuntimeLoadError(
                f"Refusing optional runtime path through a link or reparse point: {current}"
            )
        parent = current.parent
        if parent == current:
            break
        current = parent
    if _is_reparse_path(destination) or (
        destination.exists() and not destination.is_dir()
    ):
        raise OptionalRuntimeLoadError(
            f"Refusing unsafe optional runtime target: {destination}"
        )


def _assert_plain_runtime_tree(destination: Path) -> None:
    """Reject links, reparse points, and special files in an installed tree."""

    if _is_reparse_path(destination):
        raise OptionalRuntimeLoadError(
            f"Refusing linked optional runtime extraction: {destination}"
        )
    for directory, directory_names, file_names in os.walk(
        destination,
        topdown=True,
        followlinks=False,
    ):
        current = Path(directory)
        if _is_reparse_path(current):
            raise OptionalRuntimeLoadError(
                f"Refusing reparse directory in optional runtime: {current}"
            )
        for name in directory_names:
            child = current / name
            if _is_reparse_path(child):
                raise OptionalRuntimeLoadError(
                    f"Refusing linked directory in optional runtime: {child}"
                )
        for name in file_names:
            child = current / name
            if _is_reparse_path(child) or not child.is_file():
                raise OptionalRuntimeLoadError(
                    f"Refusing special file in optional runtime: {child}"
                )


def _is_app_owned_runtime_tree(destination: Path) -> bool:
    """Recognize only FrameMend/current-adapter extraction markers."""

    legacy = destination / ".source-commit"
    legacy_source_root = destination / _ARCHIVE_ROOT
    try:
        if (
            legacy.is_file()
            and not _is_reparse_path(legacy)
            and legacy.read_text(encoding="ascii").strip() == _SOURCE_COMMIT
            and legacy_source_root.is_dir()
            and all(
                legacy_source_root.joinpath(
                    *PurePosixPath(name).parts,
                ).is_file()
                for name in _RUNTIME_SOURCE_ALLOWLIST
            )
        ):
            return True
    except (OSError, UnicodeError):
        pass
    for marker_name in (
        _RUNTIME_SOURCE_MANIFEST,
        _LEGACY_RUNTIME_SOURCE_MANIFEST,
        _INTERIM_SOURCE_MANIFEST,
    ):
        marker = destination / marker_name
        if not marker.is_file() or _is_reparse_path(marker):
            continue
        try:
            payload = json.loads(marker.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        source_commit = (
            payload.get("source_commit") if isinstance(payload, dict) else None
        )
        allowlist_digest = (
            payload.get("allowlist_sha256") if isinstance(payload, dict) else None
        )
        files = payload.get("files") if isinstance(payload, dict) else None
        schema = payload.get("schema") if isinstance(payload, dict) else None
        source_root = (
            destination
            if schema == _RUNTIME_LAYOUT_SCHEMA
            else (
                destination / _ARCHIVE_ROOT
                if schema == _LEGACY_RUNTIME_LAYOUT_SCHEMA
                else None
            )
        )
        if (
            isinstance(payload, dict)
            and set(payload) == {
                "schema",
                "source_commit",
                "allowlist_sha256",
                "files",
            }
            and schema
            in {_LEGACY_RUNTIME_LAYOUT_SCHEMA, _RUNTIME_LAYOUT_SCHEMA}
            and source_commit == _SOURCE_COMMIT
            and allowlist_digest == _runtime_allowlist_digest()
            and isinstance(files, dict)
            and set(files) == _RUNTIME_SOURCE_ALLOWLIST
            and all(
                isinstance(name, str)
                and isinstance(digest, str)
                and len(digest) == 64
                and all(character in "0123456789abcdef" for character in digest)
                for name, digest in files.items()
            )
            and source_root is not None
            and all(
                source_root.joinpath(*PurePosixPath(name).parts).is_file()
                for name in _RUNTIME_SOURCE_ALLOWLIST
            )
        ):
            return True
    return False


def _verified_extracted_root(
    source_zip: Path,
    destination: Path,
    *,
    expected_archive_size: int | None = None,
    expected_archive_sha256: str | None = None,
) -> Path | None:
    if not destination.exists():
        return None
    _assert_plain_runtime_tree(destination)
    archive_files = _archive_source_files(
        source_zip,
        expected_archive_size=expected_archive_size,
        expected_archive_sha256=expected_archive_sha256,
    )
    manifest = _read_runtime_source_manifest(destination)
    if manifest is None:
        return None
    archive_hashes = {
        relative_name: hashlib.sha256(contents).hexdigest()
        for relative_name, contents in archive_files.items()
    }
    if manifest["files"] != archive_hashes:
        return None

    source_root = destination
    for relative_name, pristine_contents in archive_files.items():
        path = source_root.joinpath(*PurePosixPath(relative_name).parts)
        if not path.is_file():
            return None
        actual_contents = path.read_bytes()
        if (
            actual_contents != pristine_contents
            and (
                relative_name != "libs/diffueraser.py"
                or not _is_verified_diffueraser_fp16_overlay(
                    source_root,
                    pristine_contents,
                    actual_contents,
                )
            )
        ):
            return None
    marker = destination / _RUNTIME_SOURCE_MANIFEST
    if not marker.is_file():
        temporary = marker.with_name(marker.name + ".updating")
        try:
            temporary.write_text(
                json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            os.replace(temporary, marker)
            (destination / _INTERIM_SOURCE_MANIFEST).unlink(missing_ok=True)
        except Exception:
            temporary.unlink(missing_ok=True)
            raise
    return source_root


def _safe_extract_runtime(
    source_zip: Path,
    destination: Path,
    *,
    expected_archive_size: int | None = None,
    expected_archive_sha256: str | None = None,
) -> Path:
    """Extract only the audited inference allowlist from the pinned archive."""
    source_zip = Path(source_zip)
    destination = Path(destination)
    _assert_safe_runtime_target(source_zip, destination)
    verified_root = _verified_extracted_root(
        source_zip,
        destination,
        expected_archive_size=expected_archive_size,
        expected_archive_sha256=expected_archive_sha256,
    )
    if verified_root is not None:
        return verified_root

    if destination.exists():
        _assert_plain_runtime_tree(destination)
        if not _is_app_owned_runtime_tree(destination):
            raise OptionalRuntimeLoadError(
                f"Refusing to replace an unrecognized optional runtime tree: "
                f"{destination}"
            )

    temporary = destination.with_name(
        f"{_RUNTIME_INSTALL_PREFIX}{uuid.uuid4().hex}"
    )
    backup = destination.with_name(
        f"{_RUNTIME_BACKUP_PREFIX}{uuid.uuid4().hex}"
    )
    temporary.mkdir(parents=True)
    try:
        with zipfile.ZipFile(source_zip) as archive:
            extracted: dict[str, str] = {}
            seen_members: set[str] = set()
            for member in archive.infolist():
                relative = PurePosixPath(member.filename)
                if (
                    relative.is_absolute()
                    or ".." in relative.parts
                    or not relative.parts
                ):
                    raise OptionalRuntimeLoadError(
                        f"Unsafe path in optional runtime archive: {member.filename}"
                    )
                unix_mode = member.external_attr >> 16
                if (unix_mode & 0o170000) == 0o120000:
                    raise OptionalRuntimeLoadError(
                        f"Links are not allowed in the runtime archive: "
                        f"{member.filename}"
                    )
                if relative.parts[0] != _ARCHIVE_ROOT:
                    raise OptionalRuntimeLoadError(
                        "The pinned optional runtime archive has an unexpected "
                        f"root: {relative.parts[0]}"
                    )
                if member.is_dir():
                    continue
                inner = PurePosixPath(*relative.parts[1:]).as_posix()
                if inner not in _RUNTIME_SOURCE_ALLOWLIST:
                    continue
                folded = inner.casefold()
                if folded in seen_members:
                    raise OptionalRuntimeLoadError(
                        f"Duplicate allowlisted runtime member: {inner}"
                    )
                seen_members.add(folded)
                target = temporary.joinpath(*PurePosixPath(inner).parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as source, target.open("wb") as output:
                    shutil.copyfileobj(source, output)
                extracted[inner] = hashlib.sha256(target.read_bytes()).hexdigest()

        missing = sorted(_RUNTIME_SOURCE_ALLOWLIST - set(extracted))
        if missing:
            raise OptionalRuntimeLoadError(
                "The pinned optional runtime archive is missing audited files: "
                + ", ".join(missing)
            )
        (temporary / _RUNTIME_SOURCE_MANIFEST).write_text(
            json.dumps(
                {
                    "schema": _RUNTIME_LAYOUT_SCHEMA,
                    "source_commit": _SOURCE_COMMIT,
                    "allowlist_sha256": _runtime_allowlist_digest(),
                    "files": dict(sorted(extracted.items())),
                },
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )
        prepared_root = _verified_extracted_root(
            source_zip,
            temporary,
            expected_archive_size=expected_archive_size,
            expected_archive_sha256=expected_archive_sha256,
        )
        if prepared_root is None:
            raise OptionalRuntimeLoadError(
                "The prepared optional runtime failed final verification"
            )
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise

    old_moved = False
    try:
        if destination.exists():
            os.replace(destination, backup)
            old_moved = True
        try:
            os.replace(temporary, destination)
        except Exception as promotion_error:
            if old_moved:
                if destination.exists():
                    raise OptionalRuntimeLoadError(
                        "Optional runtime promotion failed and left an unsafe "
                        f"destination; the previous runtime remains at {backup}"
                    ) from promotion_error
                try:
                    os.replace(backup, destination)
                    old_moved = False
                except Exception as rollback_error:
                    raise OptionalRuntimeLoadError(
                        "Optional runtime promotion and rollback both failed; "
                        f"the previous runtime remains at {backup}"
                    ) from rollback_error
                raise OptionalRuntimeLoadError(
                    "Optional runtime promotion failed; the previous extraction "
                    "was restored"
                ) from promotion_error
            raise OptionalRuntimeLoadError(
                "Optional runtime promotion failed before an installed "
                "extraction was changed"
            ) from promotion_error
    finally:
        if temporary.exists():
            try:
                shutil.rmtree(temporary)
            except OSError as exc:
                logger.warning(
                    "Could not remove optional runtime staging directory {}: {}",
                    temporary,
                    exc,
                )

    if old_moved and backup.exists():
        try:
            shutil.rmtree(backup)
        except OSError as exc:
            logger.warning(
                "Could not remove previous optional runtime backup {}: {}",
                backup,
                exc,
            )

    source_root = destination
    if not (source_root / "libs" / "diffueraser.py").is_file():
        raise OptionalRuntimeLoadError(
            "The extracted optional runtime is missing DiffuEraser source"
        )
    if not (source_root / "propainter" / "inference.py").is_file():
        raise OptionalRuntimeLoadError(
            "The extracted optional runtime is missing ProPainter source"
        )
    return source_root


def _to_tensors_factory():
    """Return the tiny inference transform without importing matplotlib."""

    class _ToTensors:
        def __call__(self, images):
            arrays = [np.asarray(image) for image in images]
            if arrays[0].ndim == 2:
                stacked = np.stack(
                    [array[:, :, None] for array in arrays],
                    axis=2,
                )
            else:
                stacked = np.stack(arrays, axis=2)
            return (
                torch.from_numpy(np.ascontiguousarray(stacked))
                .permute(2, 3, 0, 1)
                .contiguous()
                .float()
                .div_(255)
            )

    return _ToTensors()


def _install_source_package(source_root: Path) -> str:
    """Expose the extracted tree as a package without running its Comfy init."""
    existing = sys.modules.get(_PACKAGE_NAME)
    if existing is not None:
        existing_paths = tuple(str(path) for path in existing.__path__)
        if str(source_root) not in existing_paths:
            raise OptionalRuntimeLoadError(
                "A different optional runtime source is already loaded"
            )
        return _PACKAGE_NAME

    package = types.ModuleType(_PACKAGE_NAME)
    package.__file__ = str(source_root / "__init__.py")
    package.__package__ = _PACKAGE_NAME
    package.__path__ = [str(source_root)]
    package.__spec__ = importlib.util.spec_from_loader(
        _PACKAGE_NAME,
        loader=None,
        is_package=True,
    )
    sys.modules[_PACKAGE_NAME] = package

    # ProPainter inference imports only ``to_tensors`` from this otherwise
    # training-oriented module. Injecting the focused implementation avoids a
    # matplotlib dependency and its large portable footprint.
    core_package_name = f"{_PACKAGE_NAME}.propainter.core"
    core_package = types.ModuleType(core_package_name)
    core_package.__path__ = [str(source_root / "propainter" / "core")]
    core_package.__package__ = core_package_name
    core_package.__spec__ = importlib.util.spec_from_loader(
        core_package_name,
        loader=None,
        is_package=True,
    )
    sys.modules[core_package_name] = core_package

    utils_name = core_package_name + ".utils"
    focused_utils = types.ModuleType(utils_name)
    focused_utils.to_tensors = _to_tensors_factory
    focused_utils.__package__ = core_package_name
    sys.modules[utils_name] = focused_utils
    return _PACKAGE_NAME


def _runtime_source_root(propainter_root: Path) -> Path:
    runtime_root = propainter_root / "runtime"
    archive = runtime_root / "ComfyUI_DiffuEraser-c846187.zip"
    source_root = _safe_extract_runtime(
        archive,
        runtime_root / _EXTRACTION_DIRECTORY,
    )
    legacy = runtime_root / _LEGACY_EXTRACTION_DIRECTORY
    if legacy.exists():
        try:
            _assert_plain_runtime_tree(legacy)
            if _is_app_owned_runtime_tree(legacy):
                shutil.rmtree(legacy)
            else:
                logger.warning(
                    "Preserving unrecognized legacy optional runtime tree: {}",
                    legacy,
                )
        except (OSError, OptionalRuntimeLoadError) as exc:
            logger.warning(
                "Could not retire the verified legacy optional runtime tree {}: {}",
                legacy,
                exc,
            )
    return source_root


def _diffueraser_source_root(propainter_root: Path) -> Path:
    source_root = _runtime_source_root(propainter_root)
    return _apply_diffueraser_fp16_overlay(source_root)


def _bgr_frames_to_pil(frames_bgr: Sequence[np.ndarray]) -> list[Image.Image]:
    return [
        Image.fromarray(np.ascontiguousarray(frame[:, :, ::-1]))
        for frame in frames_bgr
    ]


def _masks_to_pil(masks: Sequence[np.ndarray]) -> list[Image.Image]:
    return [
        Image.fromarray((mask > 127).astype(np.uint8) * 255)
        for mask in masks
    ]


def _pil_frames_to_bgr(frames: Sequence[Image.Image]) -> list[np.ndarray]:
    return [
        np.ascontiguousarray(np.asarray(frame.convert("RGB"))[:, :, ::-1])
        for frame in frames
    ]


class ProPainterRuntime:
    """Actual pinned ProPainter inference runtime."""

    def __init__(
        self,
        *,
        device: torch.device,
        config: Any,
        pack_root: Path | None = None,
    ):
        if device.type != "cuda":
            raise OptionalRuntimeLoadError(
                "ProPainter portable mode requires an NVIDIA CUDA GPU"
            )
        self.device = device
        self.config = config
        self.pack_root = require_model_pack(
            PROPAINTER_MODEL_PACK,
            root=pack_root or model_pack_root(PROPAINTER_MODEL_PACK),
        )
        source_root = _runtime_source_root(self.pack_root)
        package = _install_source_package(source_root)
        try:
            inference = importlib.import_module(
                f"{package}.propainter.inference"
            )
        except Exception as exc:
            raise OptionalRuntimeLoadError(
                "The pinned ProPainter runtime could not import. Run the "
                "portable optional-dependency repair; do not install upstream "
                "Torch pins."
            ) from exc

        self._model = inference.Propainter(device)
        weights = self.pack_root / "propainter"
        self._model.load_propainter(
            str(weights / "raft-things.pth"),
            str(weights / "recurrent_flow_completion.pth"),
            str(weights / "ProPainter.pth"),
        )

    @property
    def runtime_summary(self) -> str:
        return "pinned c846187 runtime, FP16 native crop"

    def to(self, device: torch.device) -> None:
        self._model.to(device)
        self.device = device

    def clean_clip(
        self,
        frames_bgr: Sequence[np.ndarray],
        masks: Sequence[np.ndarray],
    ) -> list[np.ndarray]:
        if not frames_bgr:
            return []
        height, width = frames_bgr[0].shape[:2]
        frames = _bgr_frames_to_pil(frames_bgr)
        mask_frames = _masks_to_pil(masks)
        with torch.inference_mode():
            cleaned = self._model.forward(
                frames,
                mask_frames,
                load_videobypath=False,
                width=width,
                height=height,
                mask_dilation=0,
                ref_stride=int(getattr(self.config, "reference_stride", 10)),
                neighbor_length=int(
                    getattr(self.config, "neighbor_length", 10)
                ),
                subvideo_length=int(
                    getattr(self.config, "subvideo_length", 24)
                ),
                raft_iter=int(getattr(self.config, "raft_iterations", 20)),
                save_fps=float(getattr(self.config, "fps_hint", 30.0)),
                fp16=True,
            )
        return _pil_frames_to_bgr(cleaned)

    def close(self) -> None:
        model, self._model = self._model, None
        if model is not None:
            try:
                model.to(torch.device("cpu"))
            except RuntimeError as exc:
                logger.debug("ProPainter CPU cleanup was incomplete: {}", exc)
        del model
        gc.collect()
        torch.cuda.empty_cache()


class DiffuEraserRuntime:
    """Actual pinned DiffuEraser runtime with ProPainter prior."""

    def __init__(
        self,
        *,
        device: torch.device,
        config: Any,
        pack_root: Path | None = None,
        propainter_root: Path | None = None,
    ):
        if device.type != "cuda":
            raise OptionalRuntimeLoadError(
                "DiffuEraser portable mode requires an NVIDIA CUDA GPU"
            )
        self.device = device
        self.config = config
        requested_root = Path(
            pack_root or model_pack_root(DIFFUERASER_MODEL_PACK)
        ).resolve()
        self.pack_root = require_model_pack(
            DIFFUERASER_MODEL_PACK,
            root=requested_root,
        )
        requested_propainter_root = Path(
            propainter_root
            or requested_root.parent / PROPAINTER_MODEL_PACK.name
        ).resolve()
        self.propainter_root = require_model_pack(
            PROPAINTER_MODEL_PACK,
            root=requested_propainter_root,
        )
        source_root = _diffueraser_source_root(self.propainter_root)
        package = _install_source_package(source_root)
        try:
            diffueraser_module = importlib.import_module(
                f"{package}.libs.diffueraser"
            )
            from diffusers.hooks import apply_group_offloading
            from transformers import CLIPTextModel, CLIPTokenizer
        except Exception as exc:
            raise OptionalRuntimeLoadError(
                "The pinned DiffuEraser runtime could not import. Run the "
                "portable optional-dependency repair; do not install upstream "
                "Torch pins."
            ) from exc

        # Generate the official blank SD1.5 prompt embedding once. The model
        # does not use a user prompt, so the 246 MB text encoder is then freed.
        sd15_root = self.pack_root / "sd15"
        tokenizer = CLIPTokenizer.from_pretrained(
            sd15_root / "tokenizer",
            local_files_only=True,
        )
        text_encoder = CLIPTextModel.from_pretrained(
            sd15_root,
            subfolder="text_encoder",
            variant="fp16",
            torch_dtype=torch.float16,
            local_files_only=True,
            use_safetensors=True,
        ).to(device)
        tokens = tokenizer(
            "",
            padding="max_length",
            max_length=tokenizer.model_max_length,
            truncation=True,
            return_tensors="pt",
        )
        with torch.inference_mode():
            self._prompt_embedding = text_encoder(
                tokens.input_ids.to(device)
            )[0].detach().cpu()
        text_encoder.to("cpu")
        del text_encoder, tokenizer, tokens
        gc.collect()
        torch.cuda.empty_cache()

        self._prior = ProPainterRuntime(
            device=device,
            config=config,
            pack_root=self.propainter_root,
        )
        self._prior.to(torch.device("cpu"))
        torch.cuda.empty_cache()

        self._model = diffueraser_module.DiffuEraser(device)
        source_sd15 = source_root / "sd15_repo"
        self._model.load_model(
            str(source_sd15),
            str(self.pack_root / "diffueraser"),
            str(self.pack_root / "vae" / "diffusion_pytorch_model.safetensors"),
            str(source_root / "libs" / "v1-inference.yaml"),
            str(
                self.pack_root
                / "pcm"
                / "pcm_sd15_smallcfg_2step_converted.safetensors"
            ),
        )

        # Modern Diffusers uses PyTorch scaled-dot-product attention by
        # default. Do not activate an alternate xFormers processor.
        if hasattr(torch.backends.cuda, "enable_flash_sdp"):
            torch.backends.cuda.enable_flash_sdp(True)
            torch.backends.cuda.enable_mem_efficient_sdp(True)
            torch.backends.cuda.enable_math_sdp(True)

        group_size = int(getattr(config, "offload_group_size", 2))
        apply_group_offloading(
            self._model.pipeline.unet,
            onload_device=device,
            offload_device=torch.device("cpu"),
            offload_type="block_level",
            num_blocks_per_group=group_size,
            non_blocking=False,
            use_stream=False,
        )
        apply_group_offloading(
            self._model.pipeline.brushnet,
            onload_device=device,
            offload_device=torch.device("cpu"),
            offload_type="block_level",
            num_blocks_per_group=group_size,
            non_blocking=False,
            use_stream=False,
        )

    @property
    def runtime_summary(self) -> str:
        return "pinned c846187 runtime, two-step PCM, block offload"

    def clean_clip(
        self,
        frames_bgr: Sequence[np.ndarray],
        masks: Sequence[np.ndarray],
    ) -> list[np.ndarray]:
        if not frames_bgr:
            return []
        if len(frames_bgr) != 22:
            raise OptionalRuntimeLoadError(
                "DiffuEraser runtime requires exactly 22 padded frames per clip"
            )
        height, width = frames_bgr[0].shape[:2]
        frames = _bgr_frames_to_pil(frames_bgr)
        mask_frames = _masks_to_pil(masks)

        self._prior.to(self.device)
        prior_bgr = self._prior.clean_clip(frames_bgr, masks)
        self._prior.to(torch.device("cpu"))
        torch.cuda.empty_cache()
        prior_frames = _bgr_frames_to_pil(prior_bgr)

        positive = [[self._prompt_embedding]]
        with torch.inference_mode():
            cleaned = self._model.forward(
                frames,
                mask_frames,
                prior_frames,
                str(self.pack_root / "runtime"),
                positive,
                load_videobypath=False,
                max_img_size=max(width, height),
                video_length=len(frames) / float(
                    getattr(self.config, "fps_hint", 30.0)
                ),
                mask_dilation_iter=0,
                nframes=22,
                seed=int(getattr(self.config, "seed", 0)),
                blended=bool(getattr(self.config, "blended", False)),
                num_inference_steps=int(
                    getattr(self.config, "inference_steps", 2)
                ),
                fps=float(getattr(self.config, "fps_hint", 30.0)),
                img_size=(width, height),
                if_save_video=False,
            )
        return _pil_frames_to_bgr(cleaned)

    def close(self) -> None:
        prior, self._prior = self._prior, None
        model, self._model = self._model, None
        if prior is not None:
            prior.close()
        # UNet and BrushNet use Diffusers group-offload hooks. Calling
        # pipeline.to("cpu") is explicitly unsupported for those modules and
        # only emits misleading warnings; normal hooks return each group to CPU
        # after a successful forward pass. Drop the complete graph as well so
        # an interrupted forward cannot retain tensors, then collect it before
        # releasing PyTorch's cached CUDA allocations.
        del prior, model
        self._prompt_embedding = None
        gc.collect()
        torch.cuda.empty_cache()


def create_optional_runtime(
    backend: str,
    *,
    device: torch.device,
    config: Any,
    pack_root: Path | None = None,
    propainter_root: Path | None = None,
):
    """Injectable factory used by the public cleaner adapters."""
    normalized = backend.strip().casefold()
    try:
        if normalized == "propainter":
            return ProPainterRuntime(
                device=device,
                config=config,
                pack_root=pack_root,
            )
        if normalized == "diffueraser":
            return DiffuEraserRuntime(
                device=device,
                config=config,
                pack_root=pack_root,
                propainter_root=propainter_root,
            )
    except ModelPackError:
        raise
    except OptionalRuntimeLoadError:
        raise
    except Exception as exc:
        raise OptionalRuntimeLoadError(
            f"{backend} failed to initialize from the verified optional "
            "runtime. The current adapter is experimental; preserve this "
            "error and use E2FGVI-HQ while the compatibility issue is reviewed."
        ) from exc
    raise ValueError(f"Unknown optional backend: {backend}")
