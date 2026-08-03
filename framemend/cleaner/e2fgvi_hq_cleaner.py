"""Temporal E2FGVI-HQ inference adapted for the modern TorchVision CUDA stack.

The architecture and checkpoint originate from MCG-NKU/E2FGVI and are licensed
for non-commercial use under CC BY-NC 4.0. See THIRD_PARTY_NOTICES.md.
"""

from __future__ import annotations

import gc
import os
import threading
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass
from itertools import islice
from pathlib import Path

import numpy as np
import torch
from loguru import logger

from framemend.configs import (
    E2FGVI_HQ_CHECKPOINT_PATH,
    E2FGVI_HQ_CHECKPOINT_REMOTE_URL,
    E2FGVI_HQ_CHECKPOINT_SHA256,
    E2FGVI_HQ_CHECKPOINT_SIZE,
)
from framemend.models.model.e2fgvi_hq import InpaintGenerator
from framemend.utils.devices_utils import get_device, is_bf16_supported
from framemend.utils.download_utils import (
    ensure_model_downloaded,
    raise_if_model_preparation_cancelled,
)


def _env_int(name: str, default: int, minimum: int = 1) -> int:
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


def _env_bool(name: str, default: bool) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    logger.warning("Ignoring invalid {}={!r}; using {}", name, value, default)
    return default


@dataclass(frozen=True, slots=True)
class E2FGVIHQConfig:
    """Bounded temporal inference settings suitable for a 16 GB CUDA GPU."""

    clip_length: int = 24
    overlap_frames: int = 6
    neighbor_stride: int = 5
    reference_stride: int = 10
    max_reference_frames: int = 3
    roi_margin: int = 128
    minimum_roi_size: int = 128
    max_padded_roi_pixels: int = 1_250_000
    mask_padding: int = 4
    use_bf16: bool = True
    enable_torch_compile: bool = False

    @classmethod
    def from_environment(cls) -> "E2FGVIHQConfig":
        return cls(
            clip_length=_env_int("FRAMEMEND_E2FGVI_CLIP_LENGTH", 24, 2),
            overlap_frames=_env_int("FRAMEMEND_E2FGVI_OVERLAP", 6, 0),
            neighbor_stride=_env_int("FRAMEMEND_E2FGVI_NEIGHBOR_STRIDE", 5),
            reference_stride=_env_int("FRAMEMEND_E2FGVI_REFERENCE_STRIDE", 10),
            max_reference_frames=_env_int("FRAMEMEND_E2FGVI_MAX_REFS", 3, 0),
            roi_margin=_env_int("FRAMEMEND_E2FGVI_ROI_MARGIN", 128, 0),
            minimum_roi_size=_env_int("FRAMEMEND_E2FGVI_MIN_ROI", 128, 32),
            max_padded_roi_pixels=_env_int(
                "FRAMEMEND_E2FGVI_MAX_ROI_PIXELS",
                1_250_000,
                60 * 108,
            ),
            mask_padding=_env_int("FRAMEMEND_E2FGVI_MASK_PADDING", 4, 0),
            use_bf16=_env_bool(
                "FRAMEMEND_E2FGVI_BF16", is_bf16_supported()
            ),
            enable_torch_compile=_env_bool("FRAMEMEND_E2FGVI_COMPILE", False),
        )


class E2FGVIHQCleaner:
    """Clean ordered frame/mask clips while keeping GPU memory bounded."""

    def __init__(
        self,
        config: E2FGVIHQConfig | None = None,
        checkpoint_path: Path = E2FGVI_HQ_CHECKPOINT_PATH,
        model: torch.nn.Module | None = None,
        device: torch.device | None = None,
        cancel_event: threading.Event | None = None,
    ):
        raise_if_model_preparation_cancelled(cancel_event)
        self.config = config or E2FGVIHQConfig.from_environment()
        self.device = device or get_device()
        if self.device.type != "cuda" and model is None:
            raise RuntimeError(
                "E2FGVI-HQ Temporal Quality mode requires an NVIDIA CUDA GPU. "
                "Choose Fast (LaMa) when CUDA is unavailable."
            )

        self.use_bf16 = bool(
            self.config.use_bf16
            and self.device.type == "cuda"
            and is_bf16_supported()
        )
        self._compiled = False
        self._checkpoint_path: Path | None = None
        self._fp32_fallback_state: dict[str, torch.Tensor] | None = None

        if model is None:
            ensure_model_downloaded(
                checkpoint_path,
                E2FGVI_HQ_CHECKPOINT_REMOTE_URL,
                expected_sha256=E2FGVI_HQ_CHECKPOINT_SHA256,
                expected_size=E2FGVI_HQ_CHECKPOINT_SIZE,
                cancel_event=cancel_event,
            )
            raise_if_model_preparation_cancelled(cancel_event)
            self._checkpoint_path = checkpoint_path
            model = InpaintGenerator(
                init_weights=False,
                spynet_pretrained=False,
            )
            raise_if_model_preparation_cancelled(cancel_event)
            state = self._load_checkpoint_state(checkpoint_path)
            raise_if_model_preparation_cancelled(cancel_event)
            model.load_state_dict(state, strict=True)
            raise_if_model_preparation_cancelled(cancel_event)
        elif self.use_bf16:
            self._fp32_fallback_state = {
                key: value.detach().cpu().clone()
                for key, value in model.state_dict().items()
            }

        raise_if_model_preparation_cancelled(cancel_event)
        self._eager_model = model.eval().to(self.device)
        raise_if_model_preparation_cancelled(cancel_event)
        if self.use_bf16:
            self._eager_model = self._eager_model.to(dtype=torch.bfloat16)
            raise_if_model_preparation_cancelled(cancel_event)
        self.model = self._eager_model

        if self.config.enable_torch_compile:
            raise_if_model_preparation_cancelled(cancel_event)
            try:
                self.model = torch.compile(
                    self._eager_model,
                    mode="reduce-overhead",
                    dynamic=True,
                )
                self._compiled = True
            except Exception as exc:
                logger.warning(
                    "E2FGVI-HQ compilation is unavailable; using eager CUDA: {}",
                    exc,
                )
            raise_if_model_preparation_cancelled(cancel_event)

        precision = "BF16" if self.use_bf16 else "FP32"
        logger.info(
            "E2FGVI-HQ ready: device={}, precision={}, clip={} overlap={} "
            "neighbors=+/-{} refs<={} compile={}",
            self.device,
            precision,
            self.config.clip_length,
            self.config.overlap_frames,
            self.config.neighbor_stride,
            self.config.max_reference_frames,
            self._compiled,
        )

    @property
    def runtime_summary(self) -> str:
        precision = "BF16" if self.use_bf16 else "FP32"
        compiled = " compiled" if self._compiled else ""
        return (
            f"E2FGVI-HQ {precision}{compiled} "
            f"clips {self.config.clip_length}/{self.config.overlap_frames}"
        )

    def close(self) -> None:
        """Release this backend before switching to another GPU model."""
        self.model = None
        self._eager_model = None
        self._fp32_fallback_state = None
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    def iter_clean(
        self,
        frame_mask_pairs: Iterable[tuple[np.ndarray, np.ndarray]],
        segment_boundaries: Sequence[int] | None = None,
    ) -> Iterator[np.ndarray]:
        """Yield cleaned BGR frames without mixing references across shots."""
        if segment_boundaries is None:
            yield from self._iter_clean_segment(frame_mask_pairs)
            return

        boundaries = [int(boundary) for boundary in segment_boundaries]
        if (
            len(boundaries) < 2
            or boundaries[0] != 0
            or any(right <= left for left, right in zip(boundaries, boundaries[1:]))
        ):
            raise ValueError(
                "segment_boundaries must start at zero and be strictly increasing"
            )

        iterator = iter(frame_mask_pairs)
        emitted = 0
        for left, right in zip(boundaries, boundaries[1:]):
            segment_length = right - left
            segment = islice(iterator, segment_length)
            for cleaned_frame in self._iter_clean_segment(segment):
                emitted += 1
                yield cleaned_frame
        try:
            next(iterator)
        except StopIteration:
            return
        raise ValueError(
            "segment_boundaries end before the frame stream; "
            f"processed {emitted} frames"
        )

    def _iter_clean_segment(
        self,
        frame_mask_pairs: Iterable[tuple[np.ndarray, np.ndarray]],
    ) -> Iterator[np.ndarray]:
        """Clean one shot using overlapping temporal clips."""
        clip_length = max(2, self.config.clip_length)
        overlap = min(
            max(0, self.config.overlap_frames),
            max(0, clip_length - 2),
        )
        iterator = iter(frame_mask_pairs)
        buffer: list[tuple[np.ndarray, np.ndarray]] = []
        pending_overlap: list[np.ndarray] | None = None

        while True:
            exhausted = False
            while len(buffer) < clip_length:
                try:
                    buffer.append(next(iterator))
                except StopIteration:
                    exhausted = True
                    break

            if not buffer:
                break

            lookahead = None
            if not exhausted:
                try:
                    lookahead = next(iterator)
                except StopIteration:
                    exhausted = True

            cleaned = self.clean_clip(
                [item[0] for item in buffer],
                [item[1] for item in buffer],
            )

            if pending_overlap:
                blend_count = min(len(pending_overlap), len(cleaned))
                for index in range(blend_count):
                    alpha = (index + 1) / (blend_count + 1)
                    mask_pixels = buffer[index][1] > 127
                    blended_pixels = np.clip(
                        pending_overlap[index][mask_pixels].astype(np.float32)
                        * (1 - alpha)
                        + cleaned[index][mask_pixels].astype(np.float32) * alpha,
                        0,
                        255,
                    ).astype(np.uint8)
                    cleaned[index][mask_pixels] = blended_pixels

            if exhausted:
                yield from cleaned
                break

            emit_count = len(cleaned) - overlap
            if emit_count < 1:
                raise RuntimeError("E2FGVI-HQ overlap must be smaller than its clip")
            yield from cleaned[:emit_count]

            pending_overlap = cleaned[emit_count:]
            buffer = buffer[emit_count:]
            if lookahead is not None:
                buffer.append(lookahead)

    def clean_clip(
        self,
        frames_bgr: Sequence[np.ndarray],
        masks: Sequence[np.ndarray],
    ) -> list[np.ndarray]:
        """Clean one clip using small location crops across the full timeline."""
        if len(frames_bgr) != len(masks):
            raise ValueError("frames and masks must have the same length")
        if not frames_bgr:
            return []

        height, width = frames_bgr[0].shape[:2]
        for frame, mask in zip(frames_bgr, masks):
            if frame.shape != (height, width, 3):
                raise ValueError("all E2FGVI-HQ frames must have the same shape")
            if mask.shape[:2] != (height, width):
                raise ValueError("every mask must match its frame")

        location_groups = self._mask_location_groups(masks, width, height)
        if not location_groups:
            return [frame.copy() for frame in frames_bgr]
        if len(location_groups) > 1:
            logger.debug(
                "Processing {} bounded watermark regions across this temporal clip",
                len(location_groups),
            )

        results = [frame.copy() for frame in frames_bgr]
        for frame_indices in location_groups:
            included = set(frame_indices)
            group_masks = [
                mask if index in included else np.zeros_like(mask)
                for index, mask in enumerate(masks)
            ]
            cleaned_group = self._clean_mask_group(frames_bgr, group_masks)
            for index in frame_indices:
                mask_pixels = group_masks[index] > 127
                results[index][mask_pixels] = cleaned_group[index][mask_pixels]
        return results

    def _clean_mask_group(
        self,
        frames_bgr: Sequence[np.ndarray],
        masks: Sequence[np.ndarray],
    ) -> list[np.ndarray]:
        """Clean one spatial mask group while retaining the full timeline."""
        height, width = frames_bgr[0].shape[:2]
        roi = self._stable_roi(masks, width, height)
        if roi is None:
            return [frame.copy() for frame in frames_bgr]
        padded_area = self._padded_roi_area(roi)
        if padded_area > self.config.max_padded_roi_pixels:
            raise RuntimeError(
                "A watermark region is too large for the configured E2FGVI-HQ "
                "GPU crop limit. Increase FRAMEMEND_E2FGVI_MAX_ROI_PIXELS or use "
                "Fast (LaMa) mode for this video."
            )

        left, top, right, bottom = roi
        frames_rgb = np.ascontiguousarray(
            np.stack(
                [
                    frame[top:bottom, left:right, ::-1]
                    for frame in frames_bgr
                ]
            )
        )
        mask_crops = np.ascontiguousarray(
            np.stack(
                [
                    (mask[top:bottom, left:right] > 127).astype(np.uint8) * 255
                    for mask in masks
                ]
            )
        )

        requested_length = len(frames_rgb)
        if requested_length == 1:
            frames_rgb = np.concatenate([frames_rgb, frames_rgb], axis=0)
            mask_crops = np.concatenate([mask_crops, mask_crops], axis=0)

        cleaned_rgb = self._inpaint_sequence(frames_rgb, mask_crops)
        results: list[np.ndarray] = []
        for index, original_bgr in enumerate(frames_bgr):
            result = original_bgr.copy()
            predicted_bgr = cleaned_rgb[index][:, :, ::-1]
            mask_pixels = mask_crops[index] > 0
            result_crop = result[top:bottom, left:right]
            result_crop[mask_pixels] = predicted_bgr[mask_pixels]
            results.append(result)
        return results[:requested_length]

    def _mask_location_groups(
        self,
        masks: Sequence[np.ndarray],
        width: int,
        height: int,
    ) -> list[list[int]]:
        """Cluster rectangular frame masks by location, then enforce a crop cap."""
        entries = [
            (index, self._mask_bbox(mask))
            for index, mask in enumerate(masks)
        ]
        entries = [
            (index, bbox) for index, bbox in entries if bbox is not None
        ]
        if not entries:
            return []

        parent = list(range(len(entries)))

        def find(index: int) -> int:
            while parent[index] != index:
                parent[index] = parent[parent[index]]
                index = parent[index]
            return index

        def union(first: int, second: int) -> None:
            first_root, second_root = find(first), find(second)
            if first_root != second_root:
                parent[second_root] = first_root

        short_side = min(width, height)
        location_gap = max(64, min(256, short_side // 4))
        for first in range(len(entries)):
            for second in range(first + 1, len(entries)):
                if self._bbox_gap(entries[first][1], entries[second][1]) <= location_gap:
                    union(first, second)

        clusters: dict[int, list[int]] = {}
        for entry_index, (frame_index, _) in enumerate(entries):
            clusters.setdefault(find(entry_index), []).append(frame_index)

        bounded_groups: list[list[int]] = []
        for frame_indices in clusters.values():
            bounded_groups.extend(
                self._split_group_to_cap(
                    sorted(frame_indices),
                    masks,
                    width,
                    height,
                )
            )
        return sorted(bounded_groups, key=lambda group: min(group))

    def _split_group_to_cap(
        self,
        frame_indices: list[int],
        masks: Sequence[np.ndarray],
        width: int,
        height: int,
    ) -> list[list[int]]:
        roi = self._stable_roi(
            [masks[index] for index in frame_indices],
            width,
            height,
        )
        if roi is None or self._padded_roi_area(roi) <= self.config.max_padded_roi_pixels:
            return [frame_indices]
        if len(frame_indices) == 1:
            raise RuntimeError(
                "A single watermark mask exceeds the E2FGVI-HQ GPU crop limit. "
                "Increase FRAMEMEND_E2FGVI_MAX_ROI_PIXELS or use Fast (LaMa) mode."
            )

        centers = {
            index: self._bbox_center(self._mask_bbox(masks[index]))
            for index in frame_indices
        }
        x_values = [centers[index][0] for index in frame_indices]
        y_values = [centers[index][1] for index in frame_indices]
        axis = 0 if max(x_values) - min(x_values) >= max(y_values) - min(y_values) else 1
        ordered = sorted(frame_indices, key=lambda index: centers[index][axis])
        gaps = [
            centers[ordered[index + 1]][axis] - centers[ordered[index]][axis]
            for index in range(len(ordered) - 1)
        ]
        largest_gap = max(gaps)
        candidates = [
            index + 1 for index, gap in enumerate(gaps) if gap == largest_gap
        ]
        midpoint = len(ordered) / 2
        split_at = min(candidates, key=lambda value: abs(value - midpoint))
        return self._split_group_to_cap(
            ordered[:split_at],
            masks,
            width,
            height,
        ) + self._split_group_to_cap(
            ordered[split_at:],
            masks,
            width,
            height,
        )

    @staticmethod
    def _mask_bbox(
        mask: np.ndarray,
    ) -> tuple[int, int, int, int] | None:
        ys, xs = np.nonzero(mask > 127)
        if not len(xs):
            return None
        return (
            int(xs.min()),
            int(ys.min()),
            int(xs.max()) + 1,
            int(ys.max()) + 1,
        )

    @staticmethod
    def _bbox_center(
        bbox: tuple[int, int, int, int] | None,
    ) -> tuple[float, float]:
        if bbox is None:
            raise ValueError("cannot calculate the center of an empty mask")
        left, top, right, bottom = bbox
        return ((left + right) / 2, (top + bottom) / 2)

    @staticmethod
    def _bbox_gap(
        first: tuple[int, int, int, int],
        second: tuple[int, int, int, int],
    ) -> int:
        first_left, first_top, first_right, first_bottom = first
        second_left, second_top, second_right, second_bottom = second
        horizontal = max(
            first_left - second_right,
            second_left - first_right,
            0,
        )
        vertical = max(
            first_top - second_bottom,
            second_top - first_bottom,
            0,
        )
        return max(horizontal, vertical)

    @staticmethod
    def _padded_roi_area(roi: tuple[int, int, int, int]) -> int:
        left, top, right, bottom = roi
        height = bottom - top
        width = right - left
        padded_height = ((height + 59) // 60) * 60
        padded_width = ((width + 107) // 108) * 108
        return padded_height * padded_width

    def _stable_roi(
        self,
        masks: Sequence[np.ndarray],
        width: int,
        height: int,
    ) -> tuple[int, int, int, int] | None:
        min_x, min_y = width, height
        max_x = max_y = -1
        for mask in masks:
            ys, xs = np.nonzero(mask > 127)
            if len(xs):
                min_x = min(min_x, int(xs.min()))
                max_x = max(max_x, int(xs.max()) + 1)
                min_y = min(min_y, int(ys.min()))
                max_y = max(max_y, int(ys.max()) + 1)
        if max_x < 0:
            return None

        margin = self.config.roi_margin
        left = max(0, min_x - margin)
        top = max(0, min_y - margin)
        right = min(width, max_x + margin)
        bottom = min(height, max_y + margin)

        minimum = self.config.minimum_roi_size
        left, right = self._expand_interval(left, right, width, minimum)
        top, bottom = self._expand_interval(top, bottom, height, minimum)
        return left, top, right, bottom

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

    def _reference_ids(
        self,
        center: int,
        neighbor_ids: Sequence[int],
        length: int,
    ) -> list[int]:
        if self.config.max_reference_frames == 0:
            return []
        excluded = set(neighbor_ids)
        candidates = [
            index
            for index in range(0, length, self.config.reference_stride)
            if index not in excluded
        ]
        candidates.sort(key=lambda index: (abs(index - center), index))
        selected = candidates[: self.config.max_reference_frames]
        return sorted(selected)

    @staticmethod
    def _mirror_pad(
        tensor: torch.Tensor,
        height_pad: int,
        width_pad: int,
    ) -> torch.Tensor:
        for dimension, padding in ((3, height_pad), (4, width_pad)):
            remaining = padding
            while remaining > 0:
                flipped = torch.flip(tensor, [dimension])
                take = min(remaining, flipped.shape[dimension])
                slices = [slice(None)] * flipped.ndim
                slices[dimension] = slice(0, take)
                tensor = torch.cat([tensor, flipped[tuple(slices)]], dim=dimension)
                remaining -= take
        return tensor

    def _predict(
        self,
        selected_images: torch.Tensor,
        selected_masks: torch.Tensor,
        local_count: int,
        height: int,
        width: int,
    ) -> torch.Tensor:
        while True:
            dtype = torch.bfloat16 if self.use_bf16 else torch.float32
            images = selected_images.to(self.device, dtype=dtype)
            masks = selected_masks.to(self.device, dtype=dtype)
            masked_images = images * (1 - masks)
            height_pad = (60 - height % 60) % 60
            width_pad = (108 - width % 108) % 108
            masked_images = self._mirror_pad(
                masked_images,
                height_pad,
                width_pad,
            )

            try:
                with torch.inference_mode():
                    predictions, _ = self.model(masked_images, local_count)
                predictions = predictions[:local_count, :, :height, :width]
                predictions = ((predictions.float() + 1) / 2).clamp(0, 1)
                if not torch.isfinite(predictions).all():
                    raise RuntimeError("E2FGVI-HQ produced non-finite pixels")
                return predictions.cpu()
            except torch.cuda.OutOfMemoryError as exc:
                torch.cuda.empty_cache()
                raise RuntimeError(
                    "E2FGVI-HQ ran out of VRAM. Reduce "
                    "FRAMEMEND_E2FGVI_NEIGHBOR_STRIDE or FRAMEMEND_E2FGVI_MAX_REFS."
                ) from exc
            except Exception as exc:
                if self._compiled:
                    logger.warning(
                        "Compiled E2FGVI-HQ failed; retrying with eager CUDA: {}",
                        exc,
                    )
                    self.model = self._eager_model
                    self._compiled = False
                    continue
                if self.use_bf16:
                    logger.warning(
                        "E2FGVI-HQ BF16 failed; retrying in FP32: {}",
                        exc,
                    )
                    self._restore_fp32_model()
                    continue
                raise

    def _restore_fp32_model(self) -> None:
        """Restore original FP32 weights after a failed BF16 inference."""
        self._eager_model = self._eager_model.float()
        if self._checkpoint_path is not None:
            fp32_state = self._load_checkpoint_state(self._checkpoint_path)
            self._eager_model.load_state_dict(fp32_state, strict=True)
        elif self._fp32_fallback_state is not None:
            self._eager_model.load_state_dict(
                self._fp32_fallback_state,
                strict=True,
            )
        self.model = self._eager_model
        self.use_bf16 = False

    @staticmethod
    def _load_checkpoint_state(
        checkpoint_path: Path,
    ) -> dict[str, torch.Tensor]:
        """Load and normalize an E2FGVI checkpoint state dictionary."""
        state = torch.load(
            checkpoint_path,
            map_location="cpu",
            weights_only=True,
        )
        if isinstance(state, dict):
            for key in ("state_dict", "model", "netG", "generator"):
                candidate = state.get(key)
                if isinstance(candidate, dict):
                    state = candidate
                    break
        if not isinstance(state, dict):
            raise RuntimeError(
                f"Unsupported E2FGVI-HQ checkpoint format: {checkpoint_path}"
            )
        return {
            key.removeprefix("module."): value for key, value in state.items()
        }

    def _inpaint_sequence(
        self,
        frames_rgb: np.ndarray,
        masks: np.ndarray,
    ) -> list[np.ndarray]:
        length, height, width = frames_rgb.shape[:3]
        images = (
            torch.from_numpy(frames_rgb)
            .permute(0, 3, 1, 2)
            .unsqueeze(0)
            .float()
            / 127.5
            - 1
        )
        mask_tensors = (
            torch.from_numpy(masks)
            .unsqueeze(1)
            .unsqueeze(0)
            .float()
            / 255.0
        )

        accumulated: list[np.ndarray | None] = [None] * length
        counts = np.zeros(length, dtype=np.int32)
        stride = self.config.neighbor_stride

        for center in range(0, length, stride):
            neighbor_ids = list(
                range(
                    max(0, center - stride),
                    min(length, center + stride + 1),
                )
            )
            reference_ids = self._reference_ids(
                center,
                neighbor_ids,
                length,
            )
            selected_ids = neighbor_ids + reference_ids
            predictions = self._predict(
                images[:, selected_ids],
                mask_tensors[:, selected_ids],
                len(neighbor_ids),
                height,
                width,
            )
            predictions_np = (
                predictions.permute(0, 2, 3, 1).numpy() * 255
            ).astype(np.float32)

            for local_index, frame_index in enumerate(neighbor_ids):
                if accumulated[frame_index] is None:
                    accumulated[frame_index] = predictions_np[local_index]
                else:
                    accumulated[frame_index] += predictions_np[local_index]
                counts[frame_index] += 1

        results: list[np.ndarray] = []
        for index in range(length):
            original = frames_rgb[index].copy()
            if accumulated[index] is not None and counts[index] > 0:
                prediction = np.clip(
                    accumulated[index] / counts[index],
                    0,
                    255,
                ).astype(np.uint8)
                mask_pixels = masks[index] > 0
                original[mask_pixels] = prediction[mask_pixels]
            results.append(original)
        return results
