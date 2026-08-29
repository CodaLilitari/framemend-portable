# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
"""Verified, opt-in model packs for heavyweight optional cleaners.

The core portable application deliberately does not install or replace
PyTorch from this module.  DiffuEraser upstream pins an older CUDA stack;
mixing that stack into the proven RTX 50-series runtime would make the
portable build larger and could silently remove Blackwell support.

This module owns only model artifacts and readiness reporting.  The optional
Python dependency layer is installed separately by the portable bootstrap.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
import shutil
import stat
import threading
from collections.abc import Callable, Iterable, Mapping
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

import requests
from packaging.specifiers import SpecifierSet
from packaging.version import Version
from tqdm import tqdm

from framemend.configs import MODEL_DIR


class ModelPackError(RuntimeError):
    """Base error for optional model-pack setup."""


class ModelPackLicenseError(ModelPackError):
    """Raised when a restricted model license has not been acknowledged."""


class ModelPackUnresolvedLicenseError(ModelPackLicenseError):
    """Raised when an unresolved artifact license was not acknowledged."""


class ModelPackNotReadyError(ModelPackError):
    """Raised when an optional backend cannot yet be loaded safely."""


class ModelPackCancelled(ModelPackError):
    """Raised when optional model-pack setup is cooperatively cancelled."""


@dataclass(frozen=True, slots=True)
class RuntimeRequirement:
    """A Python distribution requirement for an optional worker."""

    distribution: str
    specifier: str
    installer_managed: bool = True

    def installed_version(self) -> str | None:
        try:
            return importlib.metadata.version(self.distribution)
        except importlib.metadata.PackageNotFoundError:
            return None

    def is_satisfied(self) -> bool:
        installed = self.installed_version()
        if installed is None:
            return False
        return Version(installed) in SpecifierSet(self.specifier)


@dataclass(frozen=True, slots=True)
class ModelArtifact:
    """One immutable file in a model pack."""

    name: str
    relative_path: PurePosixPath
    url: str
    size: int
    sha256: str
    license_id: str
    source_url: str
    checksum_provenance: str = "upstream"

    def __post_init__(self) -> None:
        if self.size <= 0:
            raise ValueError(f"{self.name} must have a positive size")
        if len(self.sha256) != 64:
            raise ValueError(f"{self.name} must have a SHA-256 digest")
        if self.relative_path.is_absolute() or ".." in self.relative_path.parts:
            raise ValueError(f"{self.name} has an unsafe relative path")


@dataclass(frozen=True, slots=True)
class ModelPack:
    """A versioned collection of model files and runtime requirements."""

    name: str
    schema: int
    display_name: str
    artifacts: tuple[ModelArtifact, ...]
    requirements: tuple[RuntimeRequirement, ...]
    dependencies: tuple[str, ...]
    requires_noncommercial_acceptance: bool
    license_notice: str
    license_files: tuple[str, ...] = ()
    requires_unresolved_license_acceptance: bool = False

    @property
    def total_size(self) -> int:
        return sum(artifact.size for artifact in self.artifacts)

    @property
    def total_gib(self) -> float:
        return self.total_size / (1024**3)


@dataclass(frozen=True, slots=True)
class ModelPackStatus:
    """Read-only readiness details suitable for a CLI or web UI."""

    pack: ModelPack
    root: Path
    missing_artifacts: tuple[str, ...]
    invalid_artifacts: tuple[str, ...]
    missing_requirements: tuple[str, ...]
    incompatible_requirements: tuple[str, ...]
    missing_pack_dependencies: tuple[str, ...]
    license_accepted: bool
    unresolved_licenses_accepted: bool
    marker_valid: bool

    @property
    def ready(self) -> bool:
        return not (
            self.missing_artifacts
            or self.invalid_artifacts
            or self.missing_requirements
            or self.incompatible_requirements
            or self.missing_pack_dependencies
            or not self.license_accepted
            or not self.unresolved_licenses_accepted
            or not self.marker_valid
        )

    def actionable_message(self) -> str:
        if self.ready:
            return f"{self.pack.display_name} model pack is verified and ready."

        details: list[str] = []
        if self.missing_requirements:
            details.append(
                "missing optional packages: "
                + ", ".join(self.missing_requirements)
            )
        if self.incompatible_requirements:
            details.append(
                "incompatible packages: "
                + ", ".join(self.incompatible_requirements)
            )
        if self.missing_pack_dependencies:
            details.append(
                "model-pack dependencies not ready: "
                + ", ".join(self.missing_pack_dependencies)
            )
        if self.missing_artifacts:
            details.append(
                f"{len(self.missing_artifacts)} model files are missing"
            )
        if self.invalid_artifacts:
            details.append(
                f"{len(self.invalid_artifacts)} model files are unverified or changed"
            )
        if not self.license_accepted:
            details.append("the non-commercial ProPainter terms are not accepted")
        if not self.unresolved_licenses_accepted:
            details.append(
                "the unresolved PCM model-license warning is not acknowledged"
            )
        if not self.marker_valid and not (
            self.missing_artifacts or self.invalid_artifacts
        ):
            details.append("the verified pack marker is missing or stale")

        acceptance_flag = (
            " --accept-noncommercial"
            if self.pack.requires_noncommercial_acceptance
            else ""
        )
        if self.pack.requires_unresolved_license_acceptance:
            acceptance_flag += " --accept-unresolved-licenses"
        setup = (
            f"{self.pack.total_gib:.2f} GiB is required. Once the optional "
            "dependency installer is present, run "
            f"`python\\python.exe -m framemend.model_packs install "
            f"{self.pack.name}{acceptance_flag}` from the portable folder. "
            "Use only this app's pinned runtime and model-pack installer so its "
            "CUDA 13.0/RTX 50 support and verified artifacts remain intact."
        )
        return (
            f"{self.pack.display_name} is not ready ({'; '.join(details)}). "
            + setup
        )


_DIFFUERASER_REVISION = "ad510dca07fa8e155d4bd8d002085bb8ec8f60e5"
_PCM_REVISION = "39560fead4ce00f94db3cb8e93dd8fba90ec0be6"
_VAE_REVISION = "31f26fdeee1355a5c34592e401dd41e45d25a493"
_SD15_REVISION = "451f4fe16113bff5a5d2269ed5ad43b0592e9a14"


def _hf_url(repository: str, revision: str, path: str) -> str:
    return (
        f"https://huggingface.co/{repository}/resolve/{revision}/"
        f"{path}?download=true"
    )


def _artifact(
    name: str,
    relative_path: str,
    url: str,
    size: int,
    sha256: str,
    license_id: str,
    source_url: str,
    *,
    checksum_provenance: str = "upstream",
) -> ModelArtifact:
    return ModelArtifact(
        name=name,
        relative_path=PurePosixPath(relative_path),
        url=url,
        size=size,
        sha256=sha256,
        license_id=license_id,
        source_url=source_url,
        checksum_provenance=checksum_provenance,
    )


_COMBINED_DIFFUERASER_MODEL_PACK = ModelPack(
    name="_combined_diffueraser",
    schema=2,
    display_name="DiffuEraser + ProPainter",
    artifacts=(
        _artifact(
            "DiffuEraser BrushNet config",
            "diffueraser/brushnet/config.json",
            _hf_url(
                "lixiaowen/diffuEraser",
                _DIFFUERASER_REVISION,
                "brushnet/config.json",
            ),
            1_376,
            "92174cb0cd518a72aed116c519f3fdb4a35bb76af58b2079ed9d94fceec7c9e3",
            "Apache-2.0",
            "https://huggingface.co/lixiaowen/diffuEraser",
        ),
        _artifact(
            "DiffuEraser BrushNet weights",
            "diffueraser/brushnet/diffusion_pytorch_model.safetensors",
            _hf_url(
                "lixiaowen/diffuEraser",
                _DIFFUERASER_REVISION,
                "brushnet/diffusion_pytorch_model.safetensors",
            ),
            3_544_367_048,
            "5f195c3984af3409cdb4dca7d769fcc25e3d888e389b30790d4b56a9d3c96645",
            "Apache-2.0",
            "https://huggingface.co/lixiaowen/diffuEraser",
        ),
        _artifact(
            "DiffuEraser temporal UNet config",
            "diffueraser/unet_main/config.json",
            _hf_url(
                "lixiaowen/diffuEraser",
                _DIFFUERASER_REVISION,
                "unet_main/config.json",
            ),
            1_913,
            "3400053062af89e978c505c2771d77083721164cf7d394e0ffc780d0f20a2749",
            "Apache-2.0",
            "https://huggingface.co/lixiaowen/diffuEraser",
        ),
        _artifact(
            "DiffuEraser temporal UNet weights",
            "diffueraser/unet_main/diffusion_pytorch_model.safetensors",
            _hf_url(
                "lixiaowen/diffuEraser",
                _DIFFUERASER_REVISION,
                "unet_main/diffusion_pytorch_model.safetensors",
            ),
            5_253_497_856,
            "fa67bf91027d6a67fcf7aba70c876f2fdf23691bd5026b8e017742fa516a64a8",
            "Apache-2.0",
            "https://huggingface.co/lixiaowen/diffuEraser",
        ),
        _artifact(
            "PCM SD1.5 two-step LoRA",
            "pcm/pcm_sd15_smallcfg_2step_converted.safetensors",
            _hf_url(
                "wangfuyun/PCM_Weights",
                _PCM_REVISION,
                "sd15/pcm_sd15_smallcfg_2step_converted.safetensors",
            ),
            134_621_524,
            "4c5f27a727d12146de4b1d987cee3343bca89b085d12b03c45297af05ce88ef4",
            "LicenseRef-PCM-Weights-Unresolved",
            (
                "https://huggingface.co/wangfuyun/PCM_Weights/tree/"
                f"{_PCM_REVISION}"
            ),
        ),
        _artifact(
            "SD VAE config",
            "vae/config.json",
            _hf_url(
                "stabilityai/sd-vae-ft-mse",
                _VAE_REVISION,
                "config.json",
            ),
            547,
            "92d3dfb746fca211a2c9e019e285f8597412211728dce3c5bcf4eda0f2d62e7e",
            "MIT",
            "https://huggingface.co/stabilityai/sd-vae-ft-mse",
        ),
        _artifact(
            "SD VAE weights",
            "vae/diffusion_pytorch_model.safetensors",
            _hf_url(
                "stabilityai/sd-vae-ft-mse",
                _VAE_REVISION,
                "diffusion_pytorch_model.safetensors",
            ),
            334_643_276,
            "a1d993488569e928462932c8c38a0760b874d166399b14414135bd9c42df5815",
            "MIT",
            "https://huggingface.co/stabilityai/sd-vae-ft-mse",
        ),
        _artifact(
            "Stable Diffusion pipeline index",
            "sd15/model_index.json",
            _hf_url(
                "stable-diffusion-v1-5/stable-diffusion-v1-5",
                _SD15_REVISION,
                "model_index.json",
            ),
            541,
            "e2f6f22e274374010aec30c79eb2d6e53fff4a36ac0225523a92cb2d41a83347",
            "CreativeML-OpenRAIL-M",
            "https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5",
        ),
        _artifact(
            "Stable Diffusion scheduler config",
            "sd15/scheduler/scheduler_config.json",
            _hf_url(
                "stable-diffusion-v1-5/stable-diffusion-v1-5",
                _SD15_REVISION,
                "scheduler/scheduler_config.json",
            ),
            308,
            "699cce92eb7c122e2eb7dfdea78e6187fda76a5ed4a8e42319b85610e620e091",
            "CreativeML-OpenRAIL-M",
            "https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5",
        ),
        _artifact(
            "Stable Diffusion text encoder config",
            "sd15/text_encoder/config.json",
            _hf_url(
                "stable-diffusion-v1-5/stable-diffusion-v1-5",
                _SD15_REVISION,
                "text_encoder/config.json",
            ),
            617,
            "845df614cb9327ae7bbea027316246fae917827407da6df13572e41b5f93b4cc",
            "CreativeML-OpenRAIL-M",
            "https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5",
        ),
        _artifact(
            "Stable Diffusion FP16 text encoder",
            "sd15/text_encoder/model.fp16.safetensors",
            _hf_url(
                "stable-diffusion-v1-5/stable-diffusion-v1-5",
                _SD15_REVISION,
                "text_encoder/model.fp16.safetensors",
            ),
            246_144_864,
            "77795e2023adcf39bc29a884661950380bd093cf0750a966d473d1718dc9ef4e",
            "CreativeML-OpenRAIL-M",
            "https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5",
        ),
        _artifact(
            "Stable Diffusion tokenizer merges",
            "sd15/tokenizer/merges.txt",
            _hf_url(
                "stable-diffusion-v1-5/stable-diffusion-v1-5",
                _SD15_REVISION,
                "tokenizer/merges.txt",
            ),
            524_619,
            "9fd691f7c8039210e0fced15865466c65820d09b63988b0174bfe25de299051a",
            "CreativeML-OpenRAIL-M",
            "https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5",
        ),
        _artifact(
            "Stable Diffusion special-token map",
            "sd15/tokenizer/special_tokens_map.json",
            _hf_url(
                "stable-diffusion-v1-5/stable-diffusion-v1-5",
                _SD15_REVISION,
                "tokenizer/special_tokens_map.json",
            ),
            472,
            "c4864a9376a8401918425bed71fc14fc0e81f9b59ec45c1cf96cccb2df508eac",
            "CreativeML-OpenRAIL-M",
            "https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5",
        ),
        _artifact(
            "Stable Diffusion tokenizer config",
            "sd15/tokenizer/tokenizer_config.json",
            _hf_url(
                "stable-diffusion-v1-5/stable-diffusion-v1-5",
                _SD15_REVISION,
                "tokenizer/tokenizer_config.json",
            ),
            806,
            "00439066fcba73de57644cf41e4e3b9f2dbb09d7f3fc2005898ba52399045882",
            "CreativeML-OpenRAIL-M",
            "https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5",
        ),
        _artifact(
            "Stable Diffusion tokenizer vocabulary",
            "sd15/tokenizer/vocab.json",
            _hf_url(
                "stable-diffusion-v1-5/stable-diffusion-v1-5",
                _SD15_REVISION,
                "tokenizer/vocab.json",
            ),
            1_059_962,
            "e089ad92ba36837a0d31433e555c8f45fe601ab5c221d4f607ded32d9f7a4349",
            "CreativeML-OpenRAIL-M",
            "https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5",
        ),
        _artifact(
            "ProPainter",
            "propainter/ProPainter.pth",
            "https://github.com/sczhou/ProPainter/releases/download/v0.1.0/ProPainter.pth",
            157_780_510,
            "12c070c4b48f374c91d8a2a17851140b85c159621080989f9e191bbc18bd6591",
            "S-Lab-1.0-NC",
            "https://github.com/sczhou/ProPainter/releases/tag/v0.1.0",
            checksum_provenance="content-addressed mirror; release recheck required",
        ),
        _artifact(
            "ProPainter RAFT",
            "propainter/raft-things.pth",
            "https://github.com/sczhou/ProPainter/releases/download/v0.1.0/raft-things.pth",
            21_108_000,
            "fcfa4125d6418f4de95d84aec20a3c5f4e205101715a79f193243c186ac9a7e1",
            "S-Lab-1.0-NC",
            "https://github.com/sczhou/ProPainter/releases/tag/v0.1.0",
            checksum_provenance="content-addressed mirror; release recheck required",
        ),
        _artifact(
            "ProPainter recurrent flow completion",
            "propainter/recurrent_flow_completion.pth",
            "https://github.com/sczhou/ProPainter/releases/download/v0.1.0/recurrent_flow_completion.pth",
            20_348_681,
            "22939a1a7900da878dbe1ccd011d646b1bfb30b8290039d8ff0e0c2fefbfd283",
            "S-Lab-1.0-NC",
            "https://github.com/sczhou/ProPainter/releases/tag/v0.1.0",
            checksum_provenance="content-addressed mirror; release recheck required",
        ),
    ),
    requirements=(
        RuntimeRequirement("torch", "==2.13.0+cu130", installer_managed=False),
        RuntimeRequirement(
            "torchvision",
            "==0.28.0+cu130",
            installer_managed=False,
        ),
        RuntimeRequirement("diffusers", "==0.40.0"),
        RuntimeRequirement("transformers", "==5.14.1"),
        RuntimeRequirement("accelerate", "==1.14.0"),
        RuntimeRequirement("peft", "==0.19.1"),
        RuntimeRequirement("huggingface-hub", "==1.28.0"),
        RuntimeRequirement("tokenizers", "==0.22.2"),
        RuntimeRequirement("safetensors", "==0.8.0"),
        RuntimeRequirement("einops", "==0.8.2"),
        RuntimeRequirement("scipy", "==1.18.0"),
    ),
    dependencies=(),
    requires_noncommercial_acceptance=True,
    license_notice=(
        "DiffuEraser uses ProPainter as its prior. ProPainter code and weights "
        "are licensed for non-commercial use under the S-Lab License 1.0; "
        "commercial use requires permission from its authors. Stable Diffusion "
        "components retain the CreativeML Open RAIL-M terms. The pinned PCM "
        "weight repository publishes no license declaration; acknowledging "
        "that unresolved status does not grant permission."
    ),
    requires_unresolved_license_acceptance=True,
)


_PROPAINTER_ARTIFACT_NAMES = {
    "ProPainter",
    "ProPainter RAFT",
    "ProPainter recurrent flow completion",
}
_RUNTIME_SOURCE_ARTIFACT = _artifact(
    "Pinned portable DiffuEraser runtime source",
    "runtime/ComfyUI_DiffuEraser-c846187.zip",
    (
        "https://github.com/smthemex/ComfyUI_DiffuEraser/archive/"
        "c8461876ad092206ccb1f951bb2ef5820ad7028f.zip"
    ),
    3_379_669,
    "60958989d3dc26138e093c414e24c5d0eaeb01acedc2983ca3885ac0ddf3759c",
    (
        "MIT + Apache-2.0 + S-Lab-1.0-NC + BSD-3-Clause + "
        "unresolved vendored provenance"
    ),
    "https://github.com/smthemex/ComfyUI_DiffuEraser",
)

PROPAINTER_MODEL_PACK = ModelPack(
    name="propainter",
    schema=3,
    display_name="ProPainter",
    artifacts=(
        _RUNTIME_SOURCE_ARTIFACT,
        *tuple(
            artifact
            for artifact in _COMBINED_DIFFUERASER_MODEL_PACK.artifacts
            if artifact.name in _PROPAINTER_ARTIFACT_NAMES
        ),
    ),
    requirements=(
        RuntimeRequirement("torch", "==2.13.0+cu130", installer_managed=False),
        RuntimeRequirement(
            "torchvision",
            "==0.28.0+cu130",
            installer_managed=False,
        ),
        RuntimeRequirement("einops", "==0.8.2"),
        RuntimeRequirement("scipy", "==1.18.0"),
    ),
    dependencies=(),
    requires_noncommercial_acceptance=True,
    license_notice=(
        "ProPainter code and weights are licensed for non-commercial use "
        "under the S-Lab License 1.0. Commercial use requires permission "
        "from the ProPainter authors. The pinned adapter wrapper is MIT, "
        "while its modified vendored ProPainter/RAFT source mapping remains "
        "unresolved; acknowledgment does not grant permission."
    ),
    license_files=(
        "ProPainter-S-Lab-1.0.txt",
        "ComfyUI-DiffuEraser-MIT.txt",
        "RAFT-BSD-3-Clause.txt",
        "OpticalFlow-Visualization-MIT.txt",
    ),
    requires_unresolved_license_acceptance=True,
)

DIFFUERASER_MODEL_PACK = ModelPack(
    name="diffueraser",
    schema=3,
    display_name="DiffuEraser",
    artifacts=tuple(
        artifact
        for artifact in _COMBINED_DIFFUERASER_MODEL_PACK.artifacts
        if artifact.name not in _PROPAINTER_ARTIFACT_NAMES
    ),
    requirements=_COMBINED_DIFFUERASER_MODEL_PACK.requirements,
    dependencies=("propainter",),
    requires_noncommercial_acceptance=True,
    license_notice=_COMBINED_DIFFUERASER_MODEL_PACK.license_notice,
    license_files=(
        "Stable-Diffusion-CreativeML-OpenRAIL-M.txt",
        "SD-VAE-ft-MSE-MIT.txt",
        "Apache-2.0.txt",
    ),
    requires_unresolved_license_acceptance=True,
)

MODEL_PACKS: Mapping[str, ModelPack] = {
    PROPAINTER_MODEL_PACK.name: PROPAINTER_MODEL_PACK,
    DIFFUERASER_MODEL_PACK.name: DIFFUERASER_MODEL_PACK,
}


def get_model_pack(name: str) -> ModelPack:
    try:
        return MODEL_PACKS[name]
    except KeyError as exc:
        choices = ", ".join(sorted(MODEL_PACKS))
        raise ModelPackError(
            f"Unknown model pack {name!r}; available packs: {choices}"
        ) from exc


def model_pack_root(
    pack: ModelPack | str = DIFFUERASER_MODEL_PACK,
    *,
    model_dir: Path | None = None,
) -> Path:
    if isinstance(pack, str):
        pack = get_model_pack(pack)
    return _assert_safe_model_pack_root(
        Path(model_dir or MODEL_DIR) / "optional" / pack.name
    )


def _is_reparse_path(path: Path) -> bool:
    if path.is_symlink():
        return True
    try:
        attributes = getattr(os.lstat(path), "st_file_attributes", 0)
    except OSError:
        return False
    return bool(attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))


def _lexical_absolute(path: Path) -> Path:
    return Path(os.path.abspath(path))


def _assert_no_reparse_ancestry(path: Path, *, boundary: Path | None = None) -> Path:
    candidate = _lexical_absolute(path)
    stop = _lexical_absolute(boundary) if boundary is not None else None
    if stop is not None and not candidate.is_relative_to(stop):
        raise ModelPackError(f"Refusing model-pack path outside {stop}: {candidate}")
    current = candidate
    while True:
        if _is_reparse_path(current):
            raise ModelPackError(
                f"Refusing model-pack path through a link or reparse point: {current}"
            )
        if stop is not None and current == stop:
            break
        parent = current.parent
        if parent == current:
            break
        current = parent
    return candidate


def _assert_safe_model_pack_root(root: Path) -> Path:
    candidate = _assert_no_reparse_ancestry(root)
    if candidate.exists() and not candidate.is_dir():
        raise ModelPackError(f"Model-pack root is not a directory: {candidate}")
    return candidate


def _artifact_path(root: Path, artifact: ModelArtifact) -> Path:
    root = _assert_safe_model_pack_root(root)
    candidate = root.joinpath(*artifact.relative_path.parts)
    return _assert_no_reparse_ancestry(candidate, boundary=root)


def _license_source_path(name: str) -> Path:
    """Resolve one bundled license without accepting relative subpaths."""
    if not name or Path(name).name != name:
        raise ModelPackError(f"Unsafe bundled license name: {name!r}")
    repository_root = Path(__file__).resolve().parent.parent
    source = (
        repository_root / "LICENSE"
        if name == "Apache-2.0.txt"
        else repository_root / "licenses" / name
    )
    if not source.is_file():
        raise ModelPackError(
            f"Required bundled license text is missing: {source}"
        )
    return source


def _license_path(root: Path, name: str) -> Path:
    root = _assert_safe_model_pack_root(root)
    return _assert_no_reparse_ancestry(root / "licenses" / name, boundary=root)


def _raise_if_cancelled(cancel_event: threading.Event | None) -> None:
    if cancel_event is not None and cancel_event.is_set():
        raise ModelPackCancelled("Optional model-pack setup was cancelled")


def _sha256(
    path: Path,
    *,
    cancel_event: threading.Event | None = None,
) -> str:
    _raise_if_cancelled(cancel_event)
    digest = hashlib.sha256()
    with path.open("rb") as source:
        while True:
            _raise_if_cancelled(cancel_event)
            chunk = source.read(8 * 1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    _raise_if_cancelled(cancel_event)
    return digest.hexdigest()


def _marker_path(root: Path, pack: ModelPack) -> Path:
    return root / f".framemend-{pack.name}-pack-v{pack.schema}.json"


def _read_marker(root: Path, pack: ModelPack) -> dict | None:
    marker_path = _marker_path(root, pack)
    if not marker_path.is_file():
        return None
    try:
        marker = json.loads(marker_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if (
        marker.get("pack") != pack.name
        or marker.get("schema") != pack.schema
        or not isinstance(marker.get("artifacts"), dict)
        or (
            pack.license_files
            and not isinstance(marker.get("licenses"), dict)
        )
    ):
        return None
    return marker


def _requirement_problem(
    requirement: RuntimeRequirement,
) -> tuple[str | None, str | None]:
    installed = requirement.installed_version()
    label = f"{requirement.distribution}{requirement.specifier}"
    if installed is None:
        return label, None
    if not requirement.is_satisfied():
        return None, f"{label} (installed {installed})"
    return None, None


def inspect_model_pack(
    pack: ModelPack | str = DIFFUERASER_MODEL_PACK,
    *,
    root: Path | None = None,
) -> ModelPackStatus:
    """Inspect readiness without hashing multi-gigabyte files every launch."""
    if isinstance(pack, str):
        pack = get_model_pack(pack)
    root = _assert_safe_model_pack_root(Path(root or model_pack_root(pack)))
    marker = _read_marker(root, pack)
    marker_artifacts = marker.get("artifacts", {}) if marker else {}
    marker_licenses = marker.get("licenses", {}) if marker else {}

    missing: list[str] = []
    invalid: list[str] = []
    for artifact in pack.artifacts:
        path = _artifact_path(root, artifact)
        if not path.is_file():
            missing.append(str(artifact.relative_path))
            continue
        entry = marker_artifacts.get(str(artifact.relative_path))
        stat = path.stat()
        if (
            not isinstance(entry, dict)
            or entry.get("sha256") != artifact.sha256
            or entry.get("size") != artifact.size
            or entry.get("mtime_ns") != stat.st_mtime_ns
            or stat.st_size != artifact.size
        ):
            invalid.append(str(artifact.relative_path))

    for license_name in pack.license_files:
        destination = _license_path(root, license_name)
        relative_name = f"licenses/{license_name}"
        if not destination.is_file():
            missing.append(relative_name)
            continue
        entry = marker_licenses.get(license_name)
        try:
            source = _license_source_path(license_name)
            expected_hash = _sha256(source)
        except ModelPackError:
            invalid.append(relative_name)
            continue
        stat = destination.stat()
        if (
            not isinstance(entry, dict)
            or entry.get("sha256") != expected_hash
            or entry.get("size") != stat.st_size
            or entry.get("mtime_ns") != stat.st_mtime_ns
        ):
            invalid.append(relative_name)

    missing_requirements: list[str] = []
    incompatible_requirements: list[str] = []
    for requirement in pack.requirements:
        missing_item, incompatible_item = _requirement_problem(requirement)
        if missing_item:
            missing_requirements.append(missing_item)
        if incompatible_item:
            incompatible_requirements.append(incompatible_item)

    accepted = bool(marker and marker.get("noncommercial_accepted"))
    unresolved_accepted = bool(
        marker and marker.get("unresolved_licenses_accepted")
    )
    missing_pack_dependencies: list[str] = []
    for dependency_name in pack.dependencies:
        dependency = get_model_pack(dependency_name)
        dependency_root = root.parent / dependency.name
        if not inspect_model_pack(dependency, root=dependency_root).ready:
            missing_pack_dependencies.append(dependency.display_name)
    return ModelPackStatus(
        pack=pack,
        root=root,
        missing_artifacts=tuple(missing),
        invalid_artifacts=tuple(invalid),
        missing_requirements=tuple(missing_requirements),
        incompatible_requirements=tuple(incompatible_requirements),
        missing_pack_dependencies=tuple(missing_pack_dependencies),
        license_accepted=accepted
        or not pack.requires_noncommercial_acceptance,
        unresolved_licenses_accepted=unresolved_accepted
        or not pack.requires_unresolved_license_acceptance,
        marker_valid=marker is not None,
    )


def require_model_pack(
    pack: ModelPack | str = DIFFUERASER_MODEL_PACK,
    *,
    root: Path | None = None,
) -> Path:
    status = inspect_model_pack(pack, root=root)
    if not status.ready:
        raise ModelPackNotReadyError(status.actionable_message())
    return status.root


DownloadProgress = Callable[[ModelArtifact, int, int], None]


InstallPlan = tuple[tuple[ModelPack, Path], ...]


def _build_install_plan(pack: ModelPack, root: Path) -> InstallPlan:
    """Return dependencies first, with each pack installed only once."""
    ordered: list[tuple[ModelPack, Path]] = []
    visited: set[tuple[str, Path]] = set()
    visiting: set[str] = set()

    def visit(candidate: ModelPack, candidate_root: Path) -> None:
        key = (candidate.name, candidate_root)
        if key in visited:
            return
        if candidate.name in visiting:
            raise ModelPackError(
                f"Cyclic model-pack dependency involving {candidate.name}"
            )
        visiting.add(candidate.name)
        for dependency_name in candidate.dependencies:
            dependency = get_model_pack(dependency_name)
            visit(
                dependency,
                candidate_root.parent / dependency.name,
            )
        visiting.remove(candidate.name)
        visited.add(key)
        ordered.append((candidate, candidate_root))

    visit(pack, root)
    return tuple(ordered)


def _preflight_runtime_requirements(
    plan: InstallPlan,
    *,
    cancel_event: threading.Event | None = None,
) -> None:
    """Refuse model transfer until the tested Python stack is present."""
    _raise_if_cancelled(cancel_event)
    missing: set[str] = set()
    incompatible: set[str] = set()
    for pack, _ in plan:
        _raise_if_cancelled(cancel_event)
        for requirement in pack.requirements:
            _raise_if_cancelled(cancel_event)
            missing_item, incompatible_item = _requirement_problem(requirement)
            if missing_item:
                missing.add(missing_item)
            if incompatible_item:
                incompatible.add(incompatible_item)

    if not missing and not incompatible:
        return

    problems: list[str] = []
    if missing:
        problems.append("missing: " + ", ".join(sorted(missing)))
    if incompatible:
        problems.append(
            "incompatible: " + ", ".join(sorted(incompatible))
        )
    raise ModelPackNotReadyError(
        "Optional model download has not started because its tested runtime "
        f"is not ready ({'; '.join(problems)}). Run the portable first-run "
        "dependency setup, then retry. Do not install the upstream "
        "DiffuEraser requirements file because it replaces the RTX 50-series "
        "Torch runtime."
    )


def _nearest_existing_path(path: Path) -> Path:
    candidate = _assert_safe_model_pack_root(path)
    while not candidate.exists():
        parent = candidate.parent
        if parent == candidate:
            raise ModelPackError(
                f"Cannot resolve a disk for optional model path {path}"
            )
        candidate = parent
    return candidate


def _remaining_artifact_bytes(
    artifact: ModelArtifact,
    destination: Path,
    *,
    force: bool,
    cancel_event: threading.Event | None = None,
) -> int:
    _raise_if_cancelled(cancel_event)
    if (
        not force
        and destination.is_file()
        and destination.stat().st_size == artifact.size
        and _sha256(destination, cancel_event=cancel_event) == artifact.sha256
    ):
        return 0
    if force:
        return artifact.size

    partial = destination.with_name(destination.name + ".part")
    if not partial.is_file():
        return artifact.size
    partial_size = partial.stat().st_size
    if not 0 <= partial_size <= artifact.size:
        return artifact.size
    return artifact.size - partial_size


def _preflight_free_disk(
    plan: InstallPlan,
    *,
    force: bool,
    cancel_event: threading.Event | None = None,
) -> None:
    """Check all packs and dependencies before the first network request."""
    _raise_if_cancelled(cancel_event)
    required_by_device: dict[int, int] = {}
    disk_path_by_device: dict[int, Path] = {}
    for pack, root in plan:
        _raise_if_cancelled(cancel_event)
        existing = _nearest_existing_path(root)
        device = existing.stat().st_dev
        disk_path_by_device.setdefault(device, existing)
        required_by_device.setdefault(device, 0)
        for artifact in pack.artifacts:
            _raise_if_cancelled(cancel_event)
            required_by_device[device] += _remaining_artifact_bytes(
                artifact,
                _artifact_path(root, artifact),
                force=force,
                cancel_event=cancel_event,
            )

    for device, required in required_by_device.items():
        _raise_if_cancelled(cancel_event)
        if required == 0:
            continue
        # Leave room for filesystem bookkeeping, pack markers, and extraction
        # of the small pinned source archive.
        reserve = max(256 * 1024**2, required // 50)
        free = shutil.disk_usage(disk_path_by_device[device]).free
        if free < required + reserve:
            gib = 1024**3
            raise ModelPackError(
                "Optional model download has not started: "
                f"{required / gib:.2f} GiB remains to download and "
                f"{reserve / gib:.2f} GiB must remain free, but only "
                f"{free / gib:.2f} GiB is available on "
                f"{disk_path_by_device[device].anchor or disk_path_by_device[device]}. "
                "Free disk space or choose another application-local model "
                "folder, then retry."
            )


@contextmanager
def _installation_lock(root: Path, pack: ModelPack):
    """Serialize setup with an atomic, application-local lock file."""
    root.mkdir(parents=True, exist_ok=True)
    lock_path = root / ".framemend-install.lock"
    try:
        descriptor = os.open(
            lock_path,
            os.O_CREAT | os.O_EXCL | os.O_WRONLY,
        )
    except FileExistsError as exc:
        try:
            owner = lock_path.read_text(encoding="utf-8").strip()
        except OSError:
            owner = "owner unknown"
        raise ModelPackError(
            f"{pack.display_name} setup is already running ({owner}). "
            "If no setup process is running, remove only "
            f"{lock_path} and retry."
        ) from exc

    try:
        payload = json.dumps(
            {
                "pack": pack.name,
                "pid": os.getpid(),
                "started_utc": datetime.now(UTC).isoformat(),
            }
        ).encode("utf-8")
        os.write(descriptor, payload)
        os.close(descriptor)
        descriptor = -1
        yield
    finally:
        if descriptor >= 0:
            os.close(descriptor)
        lock_path.unlink(missing_ok=True)


def _download_verified(
    artifact: ModelArtifact,
    destination: Path,
    *,
    force: bool = False,
    progress_callback: DownloadProgress | None = None,
    cancel_event: threading.Event | None = None,
) -> Path:
    """Download one artifact atomically, retaining a valid partial on failure."""
    _raise_if_cancelled(cancel_event)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if (
        not force
        and destination.is_file()
        and destination.stat().st_size == artifact.size
        and _sha256(destination, cancel_event=cancel_event) == artifact.sha256
    ):
        return destination

    partial = destination.with_name(destination.name + ".part")
    if force:
        partial.unlink(missing_ok=True)
    offset = partial.stat().st_size if partial.is_file() else 0
    if offset > artifact.size:
        partial.unlink()
        offset = 0

    headers = {"User-Agent": "FrameMend-Portable"}
    if offset:
        headers["Range"] = f"bytes={offset}-"

    _raise_if_cancelled(cancel_event)
    response = requests.get(
        artifact.url,
        stream=True,
        timeout=(20, 900),
        headers=headers,
    )
    try:
        if offset and response.status_code == 206:
            mode = "ab"
        elif response.status_code == 200:
            mode = "wb"
            offset = 0
        elif response.status_code == 416 and offset == artifact.size:
            mode = None
        else:
            response.raise_for_status()
            mode = "wb"
            offset = 0

        if mode is not None:
            with partial.open(mode) as output, tqdm(
                total=artifact.size,
                initial=offset,
                unit="B",
                unit_scale=True,
                desc=artifact.name,
            ) as progress_bar:
                completed = offset
                _raise_if_cancelled(cancel_event)
                for chunk in response.iter_content(chunk_size=8 * 1024 * 1024):
                    _raise_if_cancelled(cancel_event)
                    if not chunk:
                        continue
                    output.write(chunk)
                    completed += len(chunk)
                    progress_bar.update(len(chunk))
                    if progress_callback:
                        progress_callback(
                            artifact,
                            completed,
                            artifact.size,
                        )
                    _raise_if_cancelled(cancel_event)
    finally:
        response.close()

    _raise_if_cancelled(cancel_event)
    if not partial.is_file() or partial.stat().st_size != artifact.size:
        actual = partial.stat().st_size if partial.is_file() else 0
        raise ModelPackError(
            f"{artifact.name} download is incomplete "
            f"({actual}/{artifact.size} bytes); rerun setup to resume."
        )
    actual_hash = _sha256(partial, cancel_event=cancel_event)
    if actual_hash != artifact.sha256:
        partial.unlink(missing_ok=True)
        raise ModelPackError(
            f"{artifact.name} failed SHA-256 verification "
            f"({actual_hash}); the partial file was removed."
        )
    _raise_if_cancelled(cancel_event)
    os.replace(partial, destination)
    return destination


def _write_verified_marker(
    root: Path,
    pack: ModelPack,
    *,
    noncommercial_accepted: bool,
    unresolved_licenses_accepted: bool = False,
    cancel_event: threading.Event | None = None,
) -> Path:
    _raise_if_cancelled(cancel_event)
    artifacts: dict[str, dict[str, int | str]] = {}
    for artifact in pack.artifacts:
        _raise_if_cancelled(cancel_event)
        path = _artifact_path(root, artifact)
        if (
            not path.is_file()
            or path.stat().st_size != artifact.size
            or _sha256(path, cancel_event=cancel_event) != artifact.sha256
        ):
            raise ModelPackError(
                f"Cannot mark an unverified artifact ready: "
                f"{artifact.relative_path}"
            )
        stat = path.stat()
        artifacts[str(artifact.relative_path)] = {
            "size": artifact.size,
            "sha256": artifact.sha256,
            "mtime_ns": stat.st_mtime_ns,
        }

    licenses: dict[str, dict[str, int | str]] = {}
    for license_name in pack.license_files:
        _raise_if_cancelled(cancel_event)
        source = _license_source_path(license_name)
        destination = _license_path(root, license_name)
        destination.parent.mkdir(parents=True, exist_ok=True)
        expected_hash = _sha256(source, cancel_event=cancel_event)
        if (
            not destination.is_file()
            or destination.stat().st_size != source.stat().st_size
            or _sha256(destination, cancel_event=cancel_event) != expected_hash
        ):
            temporary_license = destination.with_suffix(
                destination.suffix + ".tmp"
            )
            temporary_license.unlink(missing_ok=True)
            try:
                shutil.copy2(source, temporary_license)
                _raise_if_cancelled(cancel_event)
                os.replace(temporary_license, destination)
            except Exception:
                temporary_license.unlink(missing_ok=True)
                raise
        stat = destination.stat()
        licenses[license_name] = {
            "size": stat.st_size,
            "sha256": expected_hash,
            "mtime_ns": stat.st_mtime_ns,
        }

    _raise_if_cancelled(cancel_event)
    marker = {
        "pack": pack.name,
        "schema": pack.schema,
        "verified_utc": datetime.now(UTC).isoformat(),
        "noncommercial_accepted": noncommercial_accepted,
        "unresolved_licenses_accepted": unresolved_licenses_accepted,
        "artifacts": artifacts,
        "licenses": licenses,
    }
    marker_path = _marker_path(root, pack)
    temporary = marker_path.with_suffix(marker_path.suffix + ".tmp")
    temporary.unlink(missing_ok=True)
    try:
        temporary.write_text(
            json.dumps(marker, indent=2, sort_keys=True),
            encoding="utf-8",
        )
        _raise_if_cancelled(cancel_event)
        os.replace(temporary, marker_path)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    return marker_path


def install_model_pack(
    pack: ModelPack | str = DIFFUERASER_MODEL_PACK,
    *,
    root: Path | None = None,
    accept_noncommercial: bool = False,
    accept_unresolved_licenses: bool = False,
    force: bool = False,
    progress_callback: DownloadProgress | None = None,
    cancel_event: threading.Event | None = None,
) -> Path:
    """Download and verify a pack after explicit license acceptance.

    This function never invokes pip and never changes torch or torchvision.
    """
    _raise_if_cancelled(cancel_event)
    if isinstance(pack, str):
        pack = get_model_pack(pack)
    if pack.requires_noncommercial_acceptance and not accept_noncommercial:
        raise ModelPackLicenseError(
            pack.license_notice
            + " Pass accept_noncommercial=True only after reviewing those terms."
        )
    if (
        pack.requires_unresolved_license_acceptance
        and not accept_unresolved_licenses
    ):
        raise ModelPackUnresolvedLicenseError(
            pack.license_notice
            + " Pass accept_unresolved_licenses=True only after reviewing "
            "the unresolved component entry in THIRD_PARTY_NOTICES.md. "
            "Acknowledgment is not a license grant."
        )

    root = _assert_safe_model_pack_root(Path(root or model_pack_root(pack)))
    plan = _build_install_plan(pack, root)
    for planned_pack, _ in plan:
        _raise_if_cancelled(cancel_event)
        if (
            planned_pack.requires_noncommercial_acceptance
            and not accept_noncommercial
        ):
            raise ModelPackLicenseError(
                planned_pack.license_notice
                + " Pass accept_noncommercial=True only after reviewing "
                "those terms."
            )
        if (
            planned_pack.requires_unresolved_license_acceptance
            and not accept_unresolved_licenses
        ):
            raise ModelPackUnresolvedLicenseError(
                planned_pack.license_notice
                + " Pass accept_unresolved_licenses=True only after reviewing "
                "the unresolved component entry in THIRD_PARTY_NOTICES.md. "
                "Acknowledgment is not a license grant."
            )

    # These checks intentionally happen before directory creation, lock files,
    # or the first HTTP request.
    _preflight_runtime_requirements(plan, cancel_event=cancel_event)
    _preflight_free_disk(
        plan,
        force=force,
        cancel_event=cancel_event,
    )
    _raise_if_cancelled(cancel_event)

    with ExitStack() as locks:
        for planned_pack, planned_root in plan:
            _raise_if_cancelled(cancel_event)
            locks.enter_context(
                _installation_lock(planned_root, planned_pack)
            )
            _raise_if_cancelled(cancel_event)
        for planned_pack, planned_root in plan:
            _raise_if_cancelled(cancel_event)
            for artifact in planned_pack.artifacts:
                _raise_if_cancelled(cancel_event)
                _download_verified(
                    artifact,
                    _artifact_path(planned_root, artifact),
                    force=force,
                    progress_callback=progress_callback,
                    cancel_event=cancel_event,
                )
                _raise_if_cancelled(cancel_event)
            _write_verified_marker(
                planned_root,
                planned_pack,
                noncommercial_accepted=accept_noncommercial,
                unresolved_licenses_accepted=accept_unresolved_licenses,
                cancel_event=cancel_event,
            )
            _raise_if_cancelled(cancel_event)
    _raise_if_cancelled(cancel_event)
    return root


def optional_installer_requirements(
    pack: ModelPack | str = DIFFUERASER_MODEL_PACK,
) -> tuple[str, ...]:
    """Return extras only; deliberately excludes torch and torchvision."""
    if isinstance(pack, str):
        pack = get_model_pack(pack)
    return tuple(
        requirement.distribution + requirement.specifier
        for requirement in pack.requirements
        if requirement.installer_managed
    )


def _format_status(status: ModelPackStatus) -> str:
    lines = [
        f"{status.pack.display_name}: {'ready' if status.ready else 'not ready'}",
        f"Location: {status.root}",
        f"Download size: {status.pack.total_gib:.2f} GiB",
    ]
    for label, values in (
        ("Missing models", status.missing_artifacts),
        ("Unverified models", status.invalid_artifacts),
        ("Missing packages", status.missing_requirements),
        ("Incompatible packages", status.incompatible_requirements),
        ("Model-pack dependencies", status.missing_pack_dependencies),
    ):
        if values:
            lines.append(f"{label}: {', '.join(values)}")
    if not status.license_accepted:
        lines.append("License acceptance: required")
    if not status.unresolved_licenses_accepted:
        lines.append("Unresolved-license acknowledgment: required")
    return "\n".join(lines)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Inspect or install optional Sora cleaner model packs."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("status", "install"):
        subparser = subparsers.add_parser(command)
        subparser.add_argument("pack", choices=sorted(MODEL_PACKS))
        subparser.add_argument("--root", type=Path)
        if command == "install":
            subparser.add_argument(
                "--accept-noncommercial",
                action="store_true",
            )
            subparser.add_argument(
                "--accept-unresolved-licenses",
                action="store_true",
                help=(
                    "Acknowledge that some pinned weights have no declared "
                    "license; this is not a permission grant."
                ),
            )
            subparser.add_argument("--force", action="store_true")
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    args = _build_parser().parse_args(list(argv) if argv is not None else None)
    pack = get_model_pack(args.pack)
    if args.command == "status":
        print(_format_status(inspect_model_pack(pack, root=args.root)))
        return 0
    try:
        installed_root = install_model_pack(
            pack,
            root=args.root,
            accept_noncommercial=args.accept_noncommercial,
            accept_unresolved_licenses=args.accept_unresolved_licenses,
            force=args.force,
        )
    except ModelPackError as exc:
        print(f"Setup failed: {exc}")
        return 2
    print(f"{pack.display_name} model pack verified at {installed_root}")
    status = inspect_model_pack(pack, root=installed_root)
    if status.missing_requirements or status.incompatible_requirements:
        print(status.actionable_message())
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
