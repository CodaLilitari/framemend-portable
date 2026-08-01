"""Shared native-resolution adapter for heavyweight temporal backends."""

from __future__ import annotations

import gc
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from typing import Protocol

import numpy as np
import torch
from loguru import logger


class OptionalBackendError(RuntimeError):
    """Raised when an optional temporal backend cannot run safely."""


class TemporalClipRunner(Protocol):
    """Small boundary around a loaded optional inference runtime."""

    @property
    def runtime_summary(self) -> str: ...

    def clean_clip(
        self,
        frames_bgr: Sequence[np.ndarray],
        masks: Sequence[np.ndarray],
    ) -> Sequence[np.ndarray]: ...

    def close(self) -> None: ...


type FrameMaskPair = tuple[np.ndarray, np.ndarray]
type FrameMaskShot = tuple[np.ndarray, np.ndarray, bool]
type NativeROI = tuple[int, int, int, int]
type MaskBounds = tuple[int, int, int, int]

MAX_NATIVE_ROI_SIDE = 960


@dataclass(frozen=True, slots=True)
class _PlannedWindow:
    start: int
    end: int
    roi: NativeROI | None


@dataclass(frozen=True, slots=True)
class OptionalTemporalConfig:
    """Bounded defaults that avoid whole-frame upscaling on a 16 GB GPU."""

    clip_length: int
    overlap_frames: int
    roi_margin: int = 128
    minimum_roi_size: int = 256
    max_roi_pixels: int = 589_824
    alignment: int = 8
    track_jump_fraction: float = 0.35
    mask_padding: int = 0
    precision: str = "FP16"
    attention_backend: str = "SDPA"
    max_roi_side: int = MAX_NATIVE_ROI_SIDE

    def __post_init__(self) -> None:
        if self.clip_length < 2:
            raise ValueError("clip_length must be at least 2")
        if not 0 <= self.overlap_frames < self.clip_length:
            raise ValueError("overlap_frames must be smaller than clip_length")
        if self.roi_margin < 0:
            raise ValueError("roi_margin cannot be negative")
        if self.minimum_roi_size < 8:
            raise ValueError("minimum_roi_size must be at least 8")
        if self.max_roi_pixels < self.minimum_roi_size**2:
            raise ValueError(
                "max_roi_pixels must fit the configured minimum ROI"
            )
        if self.max_roi_side < self.minimum_roi_size:
            raise ValueError(
                "max_roi_side must fit the configured minimum ROI"
            )
        if self.max_roi_side > MAX_NATIVE_ROI_SIDE:
            raise ValueError(
                "max_roi_side cannot exceed the upstream 960-pixel "
                "native-resolution cap"
            )
        if self.alignment < 1:
            raise ValueError("alignment must be positive")
        if self.mask_padding < 0:
            raise ValueError("mask_padding cannot be negative")
        if self.attention_backend.upper() != "SDPA":
            raise ValueError(
                "Only native PyTorch SDPA is supported in the portable runtime"
            )


class OptionalTemporalCleaner:
    """Stream clips through an injected runner without changing clean pixels."""

    backend_name = "Optional temporal cleaner"

    def __init__(
        self,
        config: OptionalTemporalConfig,
        *,
        runner: TemporalClipRunner,
        device: torch.device,
    ):
        self.config = config
        self.runner: TemporalClipRunner | None = runner
        self.device = device

    @property
    def runtime_summary(self) -> str:
        runner_summary = (
            self.runner.runtime_summary if self.runner is not None else "closed"
        )
        return (
            f"{self.backend_name} {self.config.precision} "
            f"{self.config.attention_backend} "
            f"clips {self.config.clip_length}/{self.config.overlap_frames} "
            f"native ROI <= {self.config.max_roi_side}px/side and "
            f"{self.config.max_roi_pixels:,} px | "
            f"{runner_summary}"
        )

    def close(self) -> None:
        runner, self.runner = self.runner, None
        if runner is not None:
            runner.close()
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    def iter_clean(
        self,
        frame_mask_pairs: Iterable[FrameMaskPair | FrameMaskShot],
        *,
        segment_boundaries: Sequence[int] | None = None,
    ) -> Iterator[np.ndarray]:
        """Yield ordered frames, respecting explicit shots and track jumps.

        A third boolean item may be supplied to mark a new shot before that
        frame. Two-item ``(frame, mask)`` input remains compatible with the
        existing core iterator.
        """
        if self.runner is None:
            raise OptionalBackendError(
                f"{self.backend_name} was closed before inference"
            )

        segment: list[FrameMaskPair] = []
        segment_start_index = 0
        previous_center: tuple[float, float] | None = None
        previous_shape: tuple[int, int] | None = None
        boundaries = {
            int(boundary)
            for boundary in (segment_boundaries or ())
            if int(boundary) > 0
        }

        for frame_index, item in enumerate(frame_mask_pairs):
            if len(item) == 2:
                frame, mask = item
                shot_break = False
            elif len(item) == 3:
                frame, mask, shot_break = item
                shot_break = bool(shot_break)
            else:
                raise ValueError(
                    "Temporal inputs must be (frame, mask) or "
                    "(frame, mask, shot_break)"
                )

            frame, mask = self._validate_pair(frame, mask)
            height, width = frame.shape[:2]
            center = self._mask_center(mask)
            track_jump = bool(
                segment
                and previous_center is not None
                and center is not None
                and previous_shape == (height, width)
                and max(
                    abs(center[0] - previous_center[0]) / max(width, 1),
                    abs(center[1] - previous_center[1]) / max(height, 1),
                )
                > self.config.track_jump_fraction
            )
            shape_change = bool(
                segment and previous_shape != (height, width)
            )

            boundary_break = frame_index in boundaries
            if segment and (
                shot_break or boundary_break or track_jump or shape_change
            ):
                yield from self._iter_segment(
                    segment,
                    source_start_index=segment_start_index,
                )
                segment = []

            if not segment:
                segment_start_index = frame_index
            segment.append((frame, mask))
            previous_center = center
            previous_shape = (height, width)

        if segment:
            yield from self._iter_segment(
                segment,
                source_start_index=segment_start_index,
            )

    def _iter_segment(
        self,
        segment: Sequence[FrameMaskPair],
        *,
        source_start_index: int = 0,
    ) -> Iterator[np.ndarray]:
        plans, adapted = self._plan_windows(
            segment,
            source_start_index=source_start_index,
        )
        if adapted:
            logger.info(
                "{} adapted native temporal windows for source frames "
                "{}-{} ({} window(s), overlap <= {}); no spatial resize "
                "was used",
                self.backend_name,
                source_start_index + 1,
                source_start_index + len(segment),
                len(plans),
                self.config.overlap_frames,
            )

        pending_overlap: list[np.ndarray] | None = None
        previous_end = 0
        for plan_index, plan in enumerate(plans):
            real_clip = list(segment[plan.start : plan.end])
            real_count = len(real_clip)
            padded_clip = list(real_clip)
            if real_count < self.config.clip_length:
                padded_clip.extend(
                    [real_clip[-1]] * (self.config.clip_length - real_count)
                )

            cleaned = self._clean_window(
                padded_clip,
                planned_roi=plan.roi,
            )[:real_count]
            if pending_overlap:
                blend_count = min(
                    len(pending_overlap),
                    len(cleaned),
                    max(0, previous_end - plan.start),
                )
                for index in range(blend_count):
                    alpha = (index + 1) / (blend_count + 1)
                    mask_pixels = real_clip[index][1] > 127
                    blended = np.clip(
                        pending_overlap[index][mask_pixels].astype(np.float32)
                        * (1.0 - alpha)
                        + cleaned[index][mask_pixels].astype(np.float32)
                        * alpha,
                        0,
                        255,
                    ).astype(np.uint8)
                    cleaned[index][mask_pixels] = blended

            final_window = plan_index + 1 == len(plans)
            if final_window:
                yield from cleaned
                return

            next_start = plans[plan_index + 1].start
            emit_count = next_start - plan.start
            yield from cleaned[:emit_count]
            pending_overlap = [
                frame.copy() for frame in cleaned[emit_count:]
            ]
            previous_end = plan.end

    def _plan_windows(
        self,
        segment: Sequence[FrameMaskPair],
        *,
        source_start_index: int,
    ) -> tuple[list[_PlannedWindow], bool]:
        """Choose the longest fitting native windows and feasible overlaps."""
        if not segment:
            return [], False

        height, width = segment[0][0].shape[:2]
        bounds = [self._mask_bounds(mask) for _, mask in segment]
        for index, item_bounds in enumerate(bounds):
            roi = self._stable_roi_from_bounds(
                [item_bounds],
                width,
                height,
            )
            required_width, required_height = self._aligned_roi_size(roi)
            if self._roi_exceeds_limits(required_width, required_height):
                raise self._oversized_roi_error(
                    required_width,
                    required_height,
                    source_frame=source_start_index + index,
                )

        plans: list[_PlannedWindow] = []
        adapted = False
        start = 0
        total = len(segment)
        while start < total:
            maximum_end = min(start + self.config.clip_length, total)
            chosen_end = start
            chosen_roi: NativeROI | None = None
            for end in range(maximum_end, start, -1):
                roi = self._stable_roi_from_bounds(
                    bounds[start:end],
                    width,
                    height,
                )
                required_width, required_height = self._aligned_roi_size(roi)
                if not self._roi_exceeds_limits(
                    required_width,
                    required_height,
                ):
                    chosen_end = end
                    chosen_roi = roi
                    break
            if chosen_end <= start:
                raise AssertionError("Singleton ROI preflight did not advance")

            plans.append(
                _PlannedWindow(
                    start=start,
                    end=chosen_end,
                    roi=chosen_roi,
                )
            )
            if chosen_end < maximum_end:
                adapted = True
            if chosen_end >= total:
                break

            maximum_overlap = min(
                self.config.overlap_frames,
                chosen_end - start - 1,
            )
            chosen_overlap = 0
            for overlap in range(maximum_overlap, -1, -1):
                next_start = chosen_end - overlap
                roi = self._stable_roi_from_bounds(
                    bounds[next_start : chosen_end + 1],
                    width,
                    height,
                )
                required_width, required_height = self._aligned_roi_size(roi)
                if not self._roi_exceeds_limits(
                    required_width,
                    required_height,
                ):
                    chosen_overlap = overlap
                    break
            if chosen_overlap < maximum_overlap:
                adapted = True
            start = chosen_end - chosen_overlap

        return plans, adapted

    def _clean_window(
        self,
        pairs: Sequence[FrameMaskPair],
        *,
        planned_roi: NativeROI | None = None,
    ) -> list[np.ndarray]:
        frames = [frame for frame, _ in pairs]
        masks = [mask for _, mask in pairs]
        if not any(np.any(mask > 127) for mask in masks):
            return [frame.copy() for frame in frames]

        roi = planned_roi or self._stable_roi(
            masks,
            frames[0].shape[1],
            frames[0].shape[0],
        )
        if roi is None:
            return [frame.copy() for frame in frames]
        left, top, right, bottom = roi
        crop_width = right - left
        crop_height = bottom - top
        aligned_width, aligned_height = self._aligned_roi_size(roi)
        if self._roi_exceeds_limits(aligned_width, aligned_height):
            raise self._oversized_roi_error(
                aligned_width,
                aligned_height,
            )

        frame_crops = [
            np.ascontiguousarray(frame[top:bottom, left:right])
            for frame in frames
        ]
        mask_crops = [
            np.ascontiguousarray(mask[top:bottom, left:right])
            for mask in masks
        ]
        padded_frames, pads = self._pad_frames(
            frame_crops,
            aligned_width,
            aligned_height,
        )
        padded_masks = self._pad_masks(
            mask_crops,
            aligned_width,
            aligned_height,
            pads,
        )

        if self.runner is None:
            raise OptionalBackendError(
                f"{self.backend_name} was closed before inference"
            )
        predicted = list(
            self.runner.clean_clip(padded_frames, padded_masks)
        )
        if len(predicted) != len(frames):
            raise OptionalBackendError(
                f"{self.backend_name} returned {len(predicted)} frames; "
                f"expected {len(frames)}"
            )

        pad_left, pad_top = pads
        results: list[np.ndarray] = []
        for source, mask, prediction in zip(frames, masks, predicted):
            prediction = np.asarray(prediction)
            expected_shape = (aligned_height, aligned_width, 3)
            if prediction.shape != expected_shape:
                raise OptionalBackendError(
                    f"{self.backend_name} returned shape {prediction.shape}; "
                    f"expected {expected_shape}"
                )
            predicted_crop = prediction[
                pad_top : pad_top + crop_height,
                pad_left : pad_left + crop_width,
            ]
            result = source.copy()
            result_crop = result[top:bottom, left:right]
            mask_crop = mask[top:bottom, left:right] > 127
            result_crop[mask_crop] = predicted_crop[mask_crop]
            results.append(result)
        return results

    def _stable_roi(
        self,
        masks: Sequence[np.ndarray],
        width: int,
        height: int,
    ) -> NativeROI | None:
        return self._stable_roi_from_bounds(
            [self._mask_bounds(mask) for mask in masks],
            width,
            height,
        )

    @staticmethod
    def _mask_bounds(mask: np.ndarray) -> MaskBounds | None:
        y_values, x_values = np.nonzero(mask > 127)
        if not len(x_values):
            return None
        return (
            int(x_values.min()),
            int(y_values.min()),
            int(x_values.max()) + 1,
            int(y_values.max()) + 1,
        )

    def _stable_roi_from_bounds(
        self,
        bounds: Sequence[MaskBounds | None],
        width: int,
        height: int,
    ) -> NativeROI | None:
        present = [item for item in bounds if item is not None]
        if not present:
            return None
        margin = self.config.roi_margin
        left = max(0, min(item[0] for item in present) - margin)
        right = min(
            width,
            max(item[2] for item in present) + margin,
        )
        top = max(0, min(item[1] for item in present) - margin)
        bottom = min(
            height,
            max(item[3] for item in present) + margin,
        )
        left, right = self._expand_interval(
            left,
            right,
            width,
            self.config.minimum_roi_size,
        )
        top, bottom = self._expand_interval(
            top,
            bottom,
            height,
            self.config.minimum_roi_size,
        )
        return left, top, right, bottom

    def _aligned_roi_size(
        self,
        roi: NativeROI | None,
    ) -> tuple[int, int]:
        if roi is None:
            return 0, 0
        left, top, right, bottom = roi
        aligned_height = self._aligned_size(
            max(bottom - top, self.config.minimum_roi_size)
        )
        aligned_width = self._aligned_size(
            max(right - left, self.config.minimum_roi_size)
        )
        return aligned_width, aligned_height

    def _roi_exceeds_limits(self, width: int, height: int) -> bool:
        return (
            width * height > self.config.max_roi_pixels
            or width > self.config.max_roi_side
            or height > self.config.max_roi_side
        )

    def _oversized_roi_error(
        self,
        width: int,
        height: int,
        *,
        source_frame: int | None = None,
    ) -> OptionalBackendError:
        location = (
            "this shot"
            if source_frame is None
            else f"source frame {source_frame + 1}"
        )
        return OptionalBackendError(
            f"{self.backend_name} needs a {width}x{height} native crop for "
            f"{location}, above the configured limits of "
            f"{self.config.max_roi_side}px per side and "
            f"{self.config.max_roi_pixels:,} pixels. Temporal windows are "
            "split automatically when motion alone causes the overflow, but "
            "this frame cannot be reduced further. The upstream 960-pixel "
            "native-side cap is fixed, and the portable adapter will not "
            "silently downscale and upscale the source."
        )

    @staticmethod
    def _expand_interval(
        start: int,
        end: int,
        limit: int,
        minimum: int,
    ) -> tuple[int, int]:
        target = min(limit, minimum)
        if end - start >= target:
            return start, end
        center = (start + end) // 2
        expanded_start = max(0, min(center - target // 2, limit - target))
        return expanded_start, expanded_start + target

    def _aligned_size(self, size: int) -> int:
        alignment = self.config.alignment
        return ((size + alignment - 1) // alignment) * alignment

    @staticmethod
    def _pad_frames(
        frames: Sequence[np.ndarray],
        target_width: int,
        target_height: int,
    ) -> tuple[list[np.ndarray], tuple[int, int]]:
        height, width = frames[0].shape[:2]
        pad_x = target_width - width
        pad_y = target_height - height
        pad_left = pad_x // 2
        pad_right = pad_x - pad_left
        pad_top = pad_y // 2
        pad_bottom = pad_y - pad_top
        mode = "reflect" if width > 1 and height > 1 else "edge"
        return (
            [
                np.ascontiguousarray(
                    np.pad(
                        frame,
                        (
                            (pad_top, pad_bottom),
                            (pad_left, pad_right),
                            (0, 0),
                        ),
                        mode=mode,
                    )
                )
                for frame in frames
            ],
            (pad_left, pad_top),
        )

    @staticmethod
    def _pad_masks(
        masks: Sequence[np.ndarray],
        target_width: int,
        target_height: int,
        pads: tuple[int, int],
    ) -> list[np.ndarray]:
        pad_left, pad_top = pads
        height, width = masks[0].shape[:2]
        pad_right = target_width - width - pad_left
        pad_bottom = target_height - height - pad_top
        return [
            np.ascontiguousarray(
                np.pad(
                    mask,
                    (
                        (pad_top, pad_bottom),
                        (pad_left, pad_right),
                    ),
                    mode="constant",
                )
            )
            for mask in masks
        ]

    @staticmethod
    def _validate_pair(
        frame: np.ndarray,
        mask: np.ndarray,
    ) -> FrameMaskPair:
        frame = np.asarray(frame)
        mask = np.asarray(mask)
        if frame.ndim != 3 or frame.shape[2] != 3:
            raise ValueError("Every temporal frame must be HxWx3 BGR")
        if mask.shape[:2] != frame.shape[:2] or mask.ndim != 2:
            raise ValueError("Every temporal mask must be HxW and match its frame")
        if frame.dtype != np.uint8:
            raise ValueError("Temporal frames must use uint8 pixels")
        if mask.dtype != np.uint8:
            mask = (mask > 0).astype(np.uint8) * 255
        return np.ascontiguousarray(frame), np.ascontiguousarray(mask)

    @staticmethod
    def _mask_center(mask: np.ndarray) -> tuple[float, float] | None:
        ys, xs = np.nonzero(mask > 127)
        if not len(xs):
            return None
        return float(xs.mean()), float(ys.mean())
