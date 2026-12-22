# Added by FrameMend Portable, an independent fork of linkedlist771/SoraWatermarkCleaner.
"""Compute the picture back wherever the mark was drawn."""

from __future__ import annotations

import threading
from collections.abc import Callable

import cv2
import numpy as np
import torch
from torch.nn import functional

from framemend.cleaner.unblend.frames import FramePatch, PlanarClip
from framemend.cleaner.unblend.locate import (
    MarkPlan,
    MarkPosition,
    distance_to_white,
    high_pass,
    mark_offset,
)
from framemend.cleaner.unblend.network import RepairNetwork, restore
from framemend.cleaner.unblend.profile import UnblendProfile

_CONTEXT_FRAMES = 4
# Another fade step replaces the usual one only when it clearly fits better.
_CLEARLY_BETTER = 0.85


def _edge_energy(
    picture: np.ndarray,
    matte: np.ndarray,
    level: float,
    luma: float,
) -> float:
    """Measure the mark's own edges left after subtracting it at one level."""
    opacity = level * matte
    restored = (picture.astype(np.float32) - luma * opacity) / (1 - opacity)
    edges = cv2.dilate(
        (np.abs(high_pass(matte, 2)) > 0.02).astype(np.uint8),
        np.ones((3, 3), np.uint8),
    )
    left_over = np.abs(high_pass(restored, 2))[edges > 0].mean()
    return float(left_over * (1 - 0.4 * level))


class MarkReverser:
    """Apply the reversed blend and the repair network to one clip."""

    def __init__(
        self,
        profile: UnblendProfile,
        network: RepairNetwork,
        *,
        device: torch.device,
        batch_size: int,
        use_bf16: bool,
    ):
        self.profile = profile
        self.network = network
        self.device = device
        self.batch_size = batch_size
        self.use_bf16 = use_bf16

    def patches(
        self,
        clip: PlanarClip,
        plan: MarkPlan,
        *,
        cancel_event: threading.Event | None = None,
        progress: Callable[[float], None] | None = None,
    ) -> list[FramePatch]:
        """Return repaired areas without changing the clip.

        Neighboring slots read each other's frames, so nothing is written until
        every slot is done.
        """
        result: list[FramePatch] = []
        for slot, position in enumerate(plan.positions):
            if cancel_event is not None and cancel_event.is_set():
                raise RuntimeError("Video processing was stopped")
            if position is not None:
                result.extend(self._slot_patches(clip, slot, position, cancel_event))
            if progress is not None:
                progress((slot + 1) / len(plan.positions))
        return result

    def _schedule(
        self,
        clip: PlanarClip,
        frame: int,
        position: MarkPosition,
    ) -> tuple[float, int]:
        """Return how strongly the mark is drawn and how far it has slid."""
        profile = self.profile
        level, slide = profile.schedule(frame)
        ending = frame >= len(clip) - profile.end_frames
        if (ending and level > 0.9) or frame >= profile.schedule_frames:
            return self._closest_step(
                clip.luma(frame),
                profile.matte(position.side, frame),
                position,
                profile.end_step if ending else (1.0, 0),
            )
        return level, slide

    def _closest_step(
        self,
        luma: np.ndarray,
        matte: np.ndarray,
        position: MarkPosition,
        usual: tuple[float, int],
    ) -> tuple[float, int]:
        width, height = self.profile.sprite_size
        picture = luma[
            position.y : position.y + height,
            position.x : position.x + width,
        ]
        energy = {
            step: _edge_energy(
                picture,
                np.roll(matte, step[1], 0),
                step[0],
                self.profile.luma,
            )
            for step in dict.fromkeys((*self.profile.fade_steps, usual))
        }
        best = min(energy, key=energy.get)
        return best if energy[best] < _CLEARLY_BETTER * energy[usual] else usual

    def _placed_matte(
        self,
        position: MarkPosition,
        frame: int,
        left: int,
        top: int,
        slide: int,
    ) -> np.ndarray:
        """Return the matte on the working area's canvas."""
        canvas_width, canvas_height = self.profile.crop_size
        canvas = np.zeros((canvas_height, canvas_width), np.float32)
        sprite = self.profile.matte(position.side, frame)
        x, y = position.x - left, position.y - top + slide
        height = min(sprite.shape[0], canvas_height - y)
        width = min(sprite.shape[1], canvas_width - x)
        canvas[y : y + height, x : x + width] = sprite[:height, :width]
        return canvas

    def _slot_patches(
        self,
        clip: PlanarClip,
        slot: int,
        position: MarkPosition,
        cancel_event: threading.Event | None,
    ) -> list[FramePatch]:
        profile = self.profile
        width, height = profile.crop_size
        pad_x, pad_y = profile.crop_padding
        left = min(max((position.x - pad_x) & ~1, 0), clip.width - width)
        top = min(max((position.y - pad_y) & ~1, 0), clip.height - height)
        start = slot * profile.slot_frames
        stop = min(len(clip), start + profile.slot_frames)
        first = max(0, start - _CONTEXT_FRAMES)
        last = min(len(clip), stop + _CONTEXT_FRAMES)
        count = last - first

        levels = np.zeros(count, np.float32)
        slides = np.zeros(count, int)
        for frame in range(start, stop):
            levels[frame - first], slides[frame - first] = self._schedule(
                clip,
                frame,
                position,
            )

        area = (slice(top, top + height), slice(left, left + width))
        chroma_area = (
            slice(top // 2, (top + height) // 2),
            slice(left // 2, (left + width) // 2),
        )
        luma = (
            torch.from_numpy(
                np.stack([clip.luma(frame)[area] for frame in range(first, last)])
            )
            .to(self.device)
            .float()
            / 255
        )
        chroma = (
            torch.from_numpy(
                np.stack(
                    [
                        np.stack(
                            [plane[chroma_area] for plane in clip.chroma(frame)]
                        )
                        for frame in range(first, last)
                    ]
                )
            )
            .to(self.device)
            .float()
            / 255
        )
        opacity = torch.from_numpy(
            np.stack(
                [
                    self._placed_matte(
                        position,
                        frame,
                        left,
                        top,
                        slides[frame - first],
                    )
                    * levels[frame - first]
                    for frame in range(first, last)
                ]
            )
        ).to(self.device)

        marked = [
            frame for frame in range(start, stop) if levels[frame - first] > 0
        ]
        result: list[FramePatch] = []
        for offset in range(0, len(marked), self.batch_size):
            if cancel_event is not None and cancel_event.is_set():
                raise RuntimeError("Video processing was stopped")
            frames = marked[offset : offset + self.batch_size]
            centers = torch.tensor(frames) - first
            window = torch.stack(
                [
                    (centers + shift).clamp(0, count - 1)
                    for shift in profile.network_offsets
                ],
                1,
            ).to(self.device)
            centers = centers.to(self.device)
            with (
                torch.inference_mode(),
                torch.autocast(
                    self.device.type,
                    dtype=torch.bfloat16,
                    enabled=self.use_bf16,
                ),
            ):
                new_luma, new_chroma = restore(
                    self.network,
                    luma[window],
                    chroma[window],
                    opacity[window],
                    mark_luma=profile.luma,
                    mark_chroma=profile.chroma,
                )
            # Only pixels under the mark, plus a soft two-pixel rim, may change.
            covered = (opacity[centers][:, None] > 0.003).float()
            blend = functional.avg_pool2d(
                functional.max_pool2d(covered, 5, 1, 2),
                3,
                1,
                1,
            )
            chroma_blend = functional.max_pool2d(blend, 2)
            new_luma = (
                luma[centers] * 255 * (1 - blend[:, 0])
                + new_luma.float() * 255 * blend[:, 0]
            )
            new_chroma = (
                chroma[centers] * 255 * (1 - chroma_blend)
                + new_chroma.float() * 255 * chroma_blend
            )
            luma_values = new_luma.round().clamp(0, 255).byte().cpu().numpy()
            chroma_values = new_chroma.round().clamp(0, 255).byte().cpu().numpy()
            result.extend(
                FramePatch(
                    frame,
                    top,
                    left,
                    luma_values[index],
                    chroma_values[index],
                )
                for index, frame in enumerate(frames)
            )
        return result


def leftover_trace(
    clip: PlanarClip,
    plan: MarkPlan,
    profile: UnblendProfile,
) -> tuple[float | None, ...]:
    """Correlate what is left with the mark's own shape; 0 means no trace."""
    width, height = profile.sprite_size
    length = profile.slot_frames
    result: list[float | None] = []
    for slot, position in enumerate(plan.positions):
        if position is None:
            result.append(None)
            continue
        shape = high_pass(mark_offset(profile, position.side), 3)[8:-8]
        frames = range(
            slot * length + 6,
            min(len(clip) - 3, (slot + 1) * length - 6),
            6,
        )
        if not frames:
            result.append(None)
            continue
        average = sum(
            high_pass(
                distance_to_white(
                    clip.luma(frame)[
                        position.y : position.y + height,
                        position.x : position.x + width,
                    ],
                    profile.luma,
                ),
                3,
            )[8:-8]
            for frame in frames
        ) / len(frames)
        scale = np.sqrt((average * average).sum() * (shape * shape).sum())
        result.append(round(float((average * shape).sum() / (scale + 1e-6)), 3))
    return tuple(result)
