# Added by FrameMend Portable, an independent fork of linkedlist771/SoraWatermarkCleaner.
"""Give back the finest texture the encoder dropped under the mark.

The reversal recovers brightness, color, and shape, but Sora's encoder threw
away very fine detail such as weave or fur below the more opaque parts. The same
surface is visible without the mark just before and after each slot. The finest
band is borrowed from there along the optical flow, only where both views agree
and only where the repaired area really is softer.
"""

from __future__ import annotations

import itertools
import threading
from dataclasses import dataclass

import cv2
import numpy as np

from framemend.cleaner.unblend.frames import FramePatch, PlanarClip
from framemend.cleaner.unblend.locate import MarkPlan, MarkPosition
from framemend.cleaner.unblend.profile import UnblendProfile

_FINE_SIGMA = 1.6
_COARSE_SIGMA = 5.0
_MARGIN = 40
_NEIGHBOR_FRAMES = 3
_LEAST_TEXTURE = 0.8
# Correlation of the next coarser band: no trust below, full trust above.
_AGREEMENT = (0.7, 0.95)
# Brightness difference in levels: full trust below, no trust above.
_DIFFERENCE = (1.0, 5.0)


@dataclass(slots=True)
class _Borrowed:
    """One uncovered frame, aligned with the frame being repaired."""

    distance: int
    picture: np.ndarray
    fine: np.ndarray


def _blur(values: np.ndarray, sigma: float) -> np.ndarray:
    return cv2.GaussianBlur(values, (0, 0), sigma)


def _new_flow_estimator() -> cv2.DISOpticalFlow:
    estimator = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    estimator.setFinestScale(0)
    return estimator


def _shot_starts(clip: PlanarClip, first: int, last: int) -> set[int]:
    """Return frames at which the whole picture jumps to another shot."""
    small = [
        cv2.resize(
            clip.luma(frame),
            None,
            fx=0.125,
            fy=0.125,
            interpolation=cv2.INTER_AREA,
        ).astype(np.float32)
        for frame in range(first, last)
    ]
    change = [0.0] + [
        float(np.abs(after - before).mean())
        for before, after in itertools.pairwise(small)
    ]
    usual = np.median(change[1:]) if len(change) > 1 else 0
    return {
        first + index
        for index, value in enumerate(change)
        if value > max(2.5, 5 * usual)
    }


class DetailRestorer:
    """Borrow fine texture for every slot that has some."""

    def __init__(self, profile: UnblendProfile):
        self.profile = profile

    def patches(
        self,
        clip: PlanarClip,
        plan: MarkPlan,
        *,
        cancel_event: threading.Event | None = None,
    ) -> list[FramePatch]:
        """Return sharper brightness areas for an already repaired clip."""
        result: list[FramePatch] = []
        for slot, position in enumerate(plan.positions):
            if cancel_event is not None and cancel_event.is_set():
                raise RuntimeError("Video processing was stopped")
            if position is not None and self._has_texture(clip, slot, position):
                result.extend(self._slot_patches(clip, slot, position, cancel_event))
        return result

    def _slot_range(self, clip: PlanarClip, slot: int) -> tuple[int, int]:
        start = slot * self.profile.slot_frames
        return start, min(len(clip), start + self.profile.slot_frames)

    def _has_texture(
        self,
        clip: PlanarClip,
        slot: int,
        position: MarkPosition,
    ) -> bool:
        """Skip smooth surroundings such as sky, bokeh, or dark walls."""
        start, stop = self._slot_range(clip, slot)
        width, height = self.profile.sprite_size
        matte = self.profile.matte(
            position.side,
            start + self.profile.reference_frame,
        )
        around = (
            cv2.dilate((matte > 0.003).astype(np.uint8), np.ones((5, 5))) == 0
        )
        strengths = []
        for frame in range(start + 4, stop - 2, 10):
            picture = clip.luma(frame)[
                position.y : position.y + height,
                position.x : position.x + width,
            ].astype(np.float32)
            fine = np.abs(picture - _blur(picture, _FINE_SIGMA))
            strengths.append(np.percentile(_blur(fine, 6)[around], 85))
        return bool(strengths) and float(np.median(strengths)) >= _LEAST_TEXTURE

    def _slot_patches(
        self,
        clip: PlanarClip,
        slot: int,
        position: MarkPosition,
        cancel_event: threading.Event | None,
    ) -> list[FramePatch]:
        profile = self.profile
        width, height = profile.sprite_size
        start, stop = self._slot_range(clip, slot)
        first = max(0, start - _NEIGHBOR_FRAMES)
        last = min(len(clip), stop + _NEIGHBOR_FRAMES)
        left, top = max(0, position.x - _MARGIN), max(0, position.y - _MARGIN)
        right = min(clip.width, position.x + width + _MARGIN)
        bottom = min(clip.height, position.y + height + _MARGIN)
        pictures = {
            frame: clip.luma(frame)[top:bottom, left:right].copy()
            for frame in range(first, last)
        }
        uncovered = [
            frame
            for frame in range(first, last)
            if not start <= frame < stop or profile.schedule(frame)[0] == 0
        ]
        shot_starts = _shot_starts(clip, first, last)
        covered = [
            frame
            for frame in range(start, stop)
            if profile.schedule(frame)[0] > 0
        ]
        borrowed: dict[int, list[_Borrowed]] = {frame: [] for frame in covered}
        for earlier in (True, False):
            self._align(
                pictures,
                covered if earlier else covered[::-1],
                uncovered,
                shot_starts,
                earlier,
                borrowed,
                cancel_event,
            )

        patches = []
        for frame in covered:
            if not borrowed[frame]:
                continue
            picture = pictures[frame].astype(np.float32)
            opacity = np.zeros(picture.shape, np.float32)
            sprite = profile.applied_matte(position.side, frame)
            row, column = position.y - top, position.x - left
            target = opacity[row : row + height, column : column + width]
            target[...] = sprite[: target.shape[0], : target.shape[1]]
            patches.append(
                FramePatch(
                    frame,
                    top,
                    left,
                    self._sharpen(picture, opacity, borrowed[frame]),
                )
            )
        return patches

    def _align(
        self,
        pictures: dict[int, np.ndarray],
        covered: list[int],
        uncovered: list[int],
        shot_starts: set[int],
        earlier: bool,
        borrowed: dict[int, list[_Borrowed]],
        cancel_event: threading.Event | None,
    ) -> None:
        """Warp the nearest uncovered frame of the same shot onto each frame."""
        first, last = min(pictures), max(pictures) + 1
        rows, columns = pictures[first].shape
        grid_y, grid_x = np.mgrid[0:rows, 0:columns].astype(np.float32)
        previous: tuple[int, int, np.ndarray] | None = None
        estimator = _new_flow_estimator()
        layers: dict[int, tuple[np.ndarray, np.ndarray]] = {}
        for frame in covered:
            if cancel_event is not None and cancel_event.is_set():
                raise RuntimeError("Video processing was stopped")
            begins = max([cut for cut in shot_starts if cut <= frame] + [first])
            ends = min([cut for cut in shot_starts if cut > frame] + [last])
            choices = [
                other
                for other in uncovered
                if begins <= other < ends
                and (other < frame if earlier else other > frame)
            ]
            if not choices:
                continue
            reference = max(choices) if earlier else min(choices)
            step = -1 if earlier else 1
            # Following the same reference frame by frame keeps the flow stable.
            guess = (
                previous[2].copy()
                if previous is not None
                and previous[0] == frame + step
                and previous[1] == reference
                else None
            )
            if guess is None:
                # OpenCV keeps the last starting flow inside the object and uses
                # it again when none is given, reading out of bounds if the area
                # has a different size. A new object starts clean.
                estimator = _new_flow_estimator()
            flow = estimator.calc(pictures[frame], pictures[reference], guess)
            previous = (frame, reference, flow)
            if reference not in layers:
                # The fine band is taken before warping. Where the flow is torn
                # beside an edge, warping the picture first would leave specks.
                picture = pictures[reference].astype(np.float32)
                layers[reference] = (
                    picture,
                    picture - _blur(picture, _FINE_SIGMA),
                )
            borrowed[frame].append(
                _Borrowed(
                    abs(frame - reference),
                    *(
                        cv2.remap(
                            layer,
                            grid_x + flow[..., 0],
                            grid_y + flow[..., 1],
                            cv2.INTER_LANCZOS4,
                            borderMode=cv2.BORDER_REFLECT,
                        )
                        for layer in layers[reference]
                    ),
                )
            )

    def _sharpen(
        self,
        picture: np.ndarray,
        opacity: np.ndarray,
        sources: list[_Borrowed],
    ) -> np.ndarray:
        """Swap the finest band where the borrowed picture can be trusted."""
        smooth = _blur(picture, _FINE_SIGMA)
        band = smooth - _blur(picture, _COARSE_SIGMA)
        texture = _blur(np.abs(picture - smooth), 6)
        total: np.ndarray | float = 0
        weight: np.ndarray | float = 1e-6
        trust = []
        for source in sources:
            other = source.picture
            other_band = _blur(other, _FINE_SIGMA) - _blur(other, _COARSE_SIGMA)
            # The repair gets the next coarser band right, so agreement there
            # tells how far the borrowed fine band belongs to this spot.
            agreement = _blur(band * other_band, 6) / np.sqrt(
                _blur(band * band, 6) * _blur(other_band * other_band, 6) + 0.6
            )
            difference = _blur(np.abs(_blur(picture, 3) - _blur(other, 3)), 4)
            confidence = np.clip(
                (agreement - _AGREEMENT[0]) / (_AGREEMENT[1] - _AGREEMENT[0]),
                0,
                1,
            ) * np.clip(
                (_DIFFERENCE[1] - difference)
                / (_DIFFERENCE[1] - _DIFFERENCE[0]),
                0,
                1,
            )
            other_texture = _blur(np.abs(source.fine), 6)
            confidence = (
                confidence
                * np.clip((other_texture - 0.5) / 0.5, 0, 1)
                * np.clip(
                    (0.9 * other_texture - texture)
                    / (0.2 * other_texture + 1e-3),
                    0,
                    1,
                )
            )
            confidence = confidence * (1 / (1 + source.distance / 30.0))
            # Nothing may stand out from the texture it is borrowed from.
            limit = 3 * other_texture + 2
            total = total + confidence**2 * np.clip(source.fine, -limit, limit)
            weight = weight + confidence**2
            trust.append(confidence * (1 + source.distance / 30.0))
        strength = np.clip(
            _blur(np.clip(opacity / self.profile.full_opacity, 0, 1), 1.0),
            0,
            1,
        ) * _blur(np.maximum.reduce(trust).astype(np.float32), 2)
        sharper = picture + strength * (total / weight - (picture - smooth))
        return np.clip(np.rint(sharper), 0, 255).astype(np.uint8)
