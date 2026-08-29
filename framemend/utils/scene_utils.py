"""Lightweight hard-cut detection for temporal video inpainting.

Temporal inpainting models must not use reference frames from a different
shot.  This detector intentionally favors an occasional extra boundary over
letting a hard cut enter one inference clip.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

import numpy as np
from loguru import logger


def _env_float(name: str, default: float, minimum: float, maximum: float) -> float:
    value = os.environ.get(name)
    if value is None:
        return default
    try:
        parsed = float(value)
        if not minimum <= parsed <= maximum:
            raise ValueError
        return parsed
    except ValueError:
        logger.warning("Ignoring invalid {}={!r}; using {}", name, value, default)
        return default


def _env_int(name: str, default: int, minimum: int) -> int:
    value = os.environ.get(name)
    if value is None:
        return default
    try:
        parsed = int(value)
        if parsed < minimum:
            raise ValueError
        return parsed
    except ValueError:
        logger.warning("Ignoring invalid {}={!r}; using {}", name, value, default)
        return default


@dataclass(frozen=True, slots=True)
class SceneCutConfig:
    """Conservative thresholds for hard scene transitions."""

    mean_delta_threshold: float = 0.28
    paired_delta_threshold: float = 0.12
    histogram_distance_threshold: float = 0.45
    minimum_scene_frames: int = 4
    thumbnail_width: int = 64
    thumbnail_height: int = 36

    @classmethod
    def from_environment(cls) -> "SceneCutConfig":
        return cls(
            mean_delta_threshold=_env_float(
                "FRAMEMEND_SCENE_MEAN_DELTA",
                0.28,
                0.05,
                1.0,
            ),
            paired_delta_threshold=_env_float(
                "FRAMEMEND_SCENE_PAIRED_DELTA",
                0.12,
                0.02,
                1.0,
            ),
            histogram_distance_threshold=_env_float(
                "FRAMEMEND_SCENE_HISTOGRAM_DISTANCE",
                0.45,
                0.05,
                1.0,
            ),
            minimum_scene_frames=_env_int(
                "FRAMEMEND_SCENE_MIN_FRAMES",
                4,
                1,
            ),
        )


class SceneCutDetector:
    """Detect likely hard cuts in an ordered stream of BGR frames."""

    def __init__(self, config: SceneCutConfig | None = None):
        self.config = config or SceneCutConfig.from_environment()
        self._previous_luma: np.ndarray | None = None
        self._previous_histogram: np.ndarray | None = None
        self._last_boundary = 0

    def update(self, frame_bgr: np.ndarray, frame_index: int) -> bool:
        """Return ``True`` when ``frame_index`` begins a new shot."""
        luma = self._thumbnail_luma(frame_bgr)
        histogram = np.histogram(
            luma,
            bins=32,
            range=(0.0, 1.0),
        )[0].astype(np.float32)
        histogram /= max(float(histogram.sum()), 1.0)

        is_cut = False
        if self._previous_luma is not None and self._previous_histogram is not None:
            mean_delta = float(np.mean(np.abs(luma - self._previous_luma)))
            histogram_distance = float(
                np.abs(histogram - self._previous_histogram).sum() * 0.5
            )
            enough_frames = (
                frame_index - self._last_boundary
                >= self.config.minimum_scene_frames
            )
            is_cut = enough_frames and (
                mean_delta >= self.config.mean_delta_threshold
                or (
                    mean_delta >= self.config.paired_delta_threshold
                    and histogram_distance
                    >= self.config.histogram_distance_threshold
                )
            )
            if is_cut:
                self._last_boundary = frame_index
                logger.debug(
                    "Hard scene cut at frame {} (delta {:.3f}, histogram {:.3f})",
                    frame_index,
                    mean_delta,
                    histogram_distance,
                )

        self._previous_luma = luma
        self._previous_histogram = histogram
        return is_cut

    def _thumbnail_luma(self, frame_bgr: np.ndarray) -> np.ndarray:
        if frame_bgr.ndim != 3 or frame_bgr.shape[2] < 3:
            raise ValueError("scene-cut detection expects a BGR color frame")
        height, width = frame_bgr.shape[:2]
        if height < 1 or width < 1:
            raise ValueError("scene-cut detection received an empty frame")

        y_indices = np.linspace(
            0,
            height - 1,
            min(height, self.config.thumbnail_height),
            dtype=np.intp,
        )
        x_indices = np.linspace(
            0,
            width - 1,
            min(width, self.config.thumbnail_width),
            dtype=np.intp,
        )
        sampled = frame_bgr[np.ix_(y_indices, x_indices)].astype(np.float32)
        # ITU-R BT.601 luma weights for BGR input.
        return (
            sampled[..., 0] * 0.114
            + sampled[..., 1] * 0.587
            + sampled[..., 2] * 0.299
        ) / 255.0


def merge_segment_boundaries(
    total_frames: int,
    *boundary_groups: list[int],
) -> list[int]:
    """Return sorted, de-duplicated segment starts plus the final endpoint."""
    if total_frames < 0:
        raise ValueError("total_frames must be non-negative")
    boundaries = {0, total_frames}
    for group in boundary_groups:
        boundaries.update(
            int(boundary)
            for boundary in group
            if 0 < int(boundary) < total_frames
        )
    return sorted(boundaries)
