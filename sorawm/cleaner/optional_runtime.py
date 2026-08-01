"""Pinned ProPainter/DiffuEraser runtime loaded only after explicit setup.

The inference source is the current MIT ComfyUI adapter at commit
``c8461876ad092206ccb1f951bb2ef5820ad7028f``.  It carries the upstream
DiffuEraser (Apache-2.0) and ProPainter (S-Lab 1.0 non-commercial) sources.
The verified archive is extracted under the application-local model folder;
it is never imported from a user's ComfyUI installation.
"""

from __future__ import annotations

import gc
import importlib
import importlib.util
import os
import shutil
import sys
import types
import zipfile
from collections.abc import Sequence
from pathlib import Path, PurePosixPath
from typing import Any

import numpy as np
import torch
from loguru import logger
from PIL import Image

from sorawm.model_packs import (
    DIFFUERASER_MODEL_PACK,
    PROPAINTER_MODEL_PACK,
    ModelPackError,
    model_pack_root,
    require_model_pack,
)


class OptionalRuntimeLoadError(RuntimeError):
    """Raised when verified optional sources cannot be loaded."""


_SOURCE_COMMIT = "c8461876ad092206ccb1f951bb2ef5820ad7028f"
_PACKAGE_NAME = "_sorawm_diffueraser_c846187"
_FP16_OVERLAY_MARKER = ".sorawm-fp16-loader-v1"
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
        temporary = source_path.with_name(source_path.name + ".sorawm-updating")
        try:
            temporary.write_text(patched, encoding="utf-8")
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
            marker_temporary.write_text(marker_text, encoding="ascii")
            os.replace(marker_temporary, marker_path)
        except Exception:
            marker_temporary.unlink(missing_ok=True)
            raise
    return source_root


def _safe_extract_runtime(source_zip: Path, destination: Path) -> Path:
    """Extract a pinned source archive without accepting traversal or links."""
    marker = destination / ".source-commit"
    if marker.is_file() and marker.read_text(encoding="ascii").strip() == _SOURCE_COMMIT:
        roots = [
            path
            for path in destination.iterdir()
            if path.is_dir() and path.name != "__pycache__"
        ]
        if len(roots) == 1:
            return roots[0]

    if destination.exists():
        raise OptionalRuntimeLoadError(
            f"Optional runtime extraction is stale at {destination}. "
            "Remove only that optional runtime folder and rerun model setup."
        )

    temporary = destination.with_name(destination.name + ".installing")
    if temporary.exists():
        raise OptionalRuntimeLoadError(
            f"An interrupted optional runtime extraction exists at {temporary}. "
            "Remove only that .installing folder and retry."
        )
    temporary.mkdir(parents=True)
    try:
        with zipfile.ZipFile(source_zip) as archive:
            top_levels: set[str] = set()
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
                top_levels.add(relative.parts[0])
                target = temporary.joinpath(*relative.parts)
                if member.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as source, target.open("wb") as output:
                    shutil.copyfileobj(source, output)

        if len(top_levels) != 1:
            raise OptionalRuntimeLoadError(
                "The pinned optional runtime archive has an unexpected layout"
            )
        (temporary / ".source-commit").write_text(
            _SOURCE_COMMIT,
            encoding="ascii",
        )
        os.replace(temporary, destination)
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise

    source_root = destination / next(iter(top_levels))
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
    archive = (
        propainter_root
        / "runtime"
        / "ComfyUI_DiffuEraser-c846187.zip"
    )
    return _safe_extract_runtime(
        archive,
        propainter_root / "runtime" / "source-c846187",
    )


def _diffueraser_source_root(propainter_root: Path) -> Path:
    source_root = _runtime_source_root(propainter_root)
    return _apply_diffueraser_fp16_overlay(source_root)


def _bgr_frames_to_pil(frames_bgr: Sequence[np.ndarray]) -> list[Image.Image]:
    return [
        Image.fromarray(np.ascontiguousarray(frame[:, :, ::-1]), mode="RGB")
        for frame in frames_bgr
    ]


def _masks_to_pil(masks: Sequence[np.ndarray]) -> list[Image.Image]:
    return [
        Image.fromarray((mask > 127).astype(np.uint8) * 255, mode="L")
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
