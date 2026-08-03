"""Public ProPainter cleaner backed by the optional verified model pack."""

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
class ProPainterConfig(OptionalTemporalConfig):
    """Conservative native-resolution settings for a 16 GB CUDA GPU."""

    clip_length: int = 24
    overlap_frames: int = 6
    mask_padding: int = 6
    reference_stride: int = 10
    neighbor_length: int = 10
    subvideo_length: int = 24
    raft_iterations: int = 20
    fps_hint: float = 30.0


class ProPainterCleaner(OptionalTemporalCleaner):
    """Stream native-resolution crops through pinned ProPainter inference."""

    backend_name = "ProPainter"

    def __init__(
        self,
        config: ProPainterConfig | None = None,
        *,
        runner: TemporalClipRunner | None = None,
        runtime_factory: RuntimeFactory = create_optional_runtime,
        device: torch.device | None = None,
        pack_root: Path | None = None,
    ):
        resolved_config = config or ProPainterConfig()
        resolved_device = device or get_device()
        if runner is None:
            runner = runtime_factory(
                "propainter",
                device=resolved_device,
                config=resolved_config,
                pack_root=pack_root,
            )
        super().__init__(
            resolved_config,
            runner=runner,
            device=resolved_device,
        )
