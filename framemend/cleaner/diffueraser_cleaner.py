"""Public DiffuEraser cleaner backed by the optional verified model pack."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import torch

from framemend.cleaner.optional_runtime import create_optional_runtime
from framemend.cleaner.optional_temporal import (
    OptionalTemporalCleaner,
    OptionalTemporalConfig,
    TemporalClipRunner,
)
from framemend.utils.devices_utils import get_device

RuntimeFactory = Callable[..., TemporalClipRunner]


@dataclass(frozen=True, slots=True)
class DiffuEraserConfig(OptionalTemporalConfig):
    """Two-step PCM settings matched to the pinned 22-frame adapter."""

    clip_length: int = 22
    overlap_frames: int = 6
    max_roi_pixels: int = 262_144
    mask_padding: int = 8
    reference_stride: int = 10
    neighbor_length: int = 10
    subvideo_length: int = 22
    raft_iterations: int = 20
    fps_hint: float = 30.0
    inference_steps: int = 2
    seed: int = 0
    blended: bool = False
    offload_group_size: int = 2

    def __post_init__(self) -> None:
        OptionalTemporalConfig.__post_init__(self)
        if self.clip_length != 22:
            raise ValueError(
                "The pinned DiffuEraser runtime requires clip_length=22"
            )
        if self.inference_steps < 1:
            raise ValueError("inference_steps must be positive")
        if self.offload_group_size < 1:
            raise ValueError("offload_group_size must be positive")


class DiffuEraserCleaner(OptionalTemporalCleaner):
    """Stream native-resolution crops through pinned DiffuEraser inference."""

    backend_name = "DiffuEraser"

    def __init__(
        self,
        config: DiffuEraserConfig | None = None,
        *,
        runner: TemporalClipRunner | None = None,
        runtime_factory: RuntimeFactory = create_optional_runtime,
        device: torch.device | None = None,
        pack_root: Path | None = None,
        propainter_root: Path | None = None,
    ):
        resolved_config = config or DiffuEraserConfig()
        resolved_device = device or get_device()
        if runner is None:
            runner = runtime_factory(
                "diffueraser",
                device=resolved_device,
                config=resolved_config,
                pack_root=pack_root,
                propainter_root=propainter_root,
            )
        super().__init__(
            resolved_config,
            runner=runner,
            device=resolved_device,
        )
