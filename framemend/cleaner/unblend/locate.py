# Added by FrameMend Portable, an independent fork of linkedlist771/SoraWatermarkCleaner.
"""Find the measured mark in a clip and confirm whose mark it is.

The mark holds one position for a fixed number of frames (a slot), then moves.
Matching uses the mark's text, which never animates, in the logarithm of the
distance to white. There the mark adds the same amount to every pixel, so it is
found equally well on black and on pale backgrounds.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass

import cv2
import numpy as np

from framemend.cleaner.unblend.frames import PlanarClip
from framemend.cleaner.unblend.profile import SIDES, Box, UnblendProfile

_CONFIDENT_MATCH = 0.55
_CONFIDENT_MARGIN = 0.1
_POSITION_TOLERANCE = 3
# The product word above the name is the same on every account's mark. Where it
# reads clearly, the name line under it has to read just as clearly. Across all
# 876 mark positions of 223 clips from the profile's account the word scored at
# least 0.79 and the name never fell more than 0.09 behind it. On clips from 24
# other accounts the name always fell more than 0.32 behind.
_READABLE_WORD = 0.7
_LARGEST_NAME_GAP = 0.2


class UnblendRefusal(RuntimeError):
    """The clip is outside what this cleaner can reverse with certainty."""


@dataclass(frozen=True, slots=True)
class MarkPosition:
    """Where the measured mark is drawn during one slot."""

    side: str
    x: int
    y: int
    score: float


@dataclass(frozen=True, slots=True)
class MarkPlan:
    """The mark's position for every slot; no positions means no mark."""

    positions: tuple[MarkPosition | None, ...]
    evidence: str

    @property
    def marked(self) -> bool:
        return any(position is not None for position in self.positions)


@dataclass(frozen=True, slots=True)
class _Candidate:
    side: str
    x: int
    y: int
    score: float
    margin: float

    def as_position(self) -> MarkPosition:
        return MarkPosition(self.side, self.x, self.y, self.score)


type _Positions = list[MarkPosition | None]
type _Samples = list[list[np.ndarray] | None]


def high_pass(values: np.ndarray, sigma: float = 4) -> np.ndarray:
    values = np.asarray(values, np.float32)
    return values - cv2.GaussianBlur(values, (0, 0), sigma)


def distance_to_white(luma: np.ndarray, white: float) -> np.ndarray:
    """Return the domain in which the mark is a constant offset."""
    return -np.log(np.clip(white - np.asarray(luma, np.float32), 0, None) + 3.0)


def mark_offset(profile: UnblendProfile, side: str) -> np.ndarray:
    """Return the offset the still mark adds in the distance-to-white domain."""
    return -np.log(1 - profile.matte(side, profile.reference_frame))


class MarkFinder:
    """Search a clip for one profile's mark."""

    def __init__(self, profile: UnblendProfile):
        self.profile = profile
        self._text = {}
        self._text_half = {}
        self._offset = {}
        for side in SIDES:
            offset = high_pass(mark_offset(profile, side))
            top, bottom, left, right = profile.text_box[side]
            text = offset[top:bottom, left:right]
            self._offset[side] = offset
            self._text[side] = text
            self._text_half[side] = cv2.resize(
                text,
                None,
                fx=0.5,
                fy=0.5,
                interpolation=cv2.INTER_AREA,
            )

    def find(
        self,
        clip: PlanarClip,
        *,
        cancel_event: threading.Event | None = None,
    ) -> MarkPlan:
        """Return the plan, or raise when the clip must be left alone."""
        candidates, samples = self._search(clip, cancel_event)
        positions, evidence = self._settle(clip, candidates, samples)
        if positions is not None and not positions:
            return MarkPlan((), evidence)

        shown = positions or [
            candidate.as_position() if candidate is not None else None
            for candidate in candidates
        ]
        handle = self.profile.handle
        readings = self._read_marks(clip, shown)
        if any(word - name > _LARGEST_NAME_GAP for word, name in readings):
            raise UnblendRefusal(
                "this clip carries another account's mark. Unblend only "
                f"reverses {handle}; the clip was left untouched"
            )
        if positions is None:
            raise UnblendRefusal(
                f"the {handle} mark could not be located with certainty "
                f"({evidence}); choose another engine for this clip"
            )
        if not readings:
            raise UnblendRefusal(
                f"the name on the mark cannot be read, so it is not certain "
                f"that it is {handle}; choose another engine for this clip"
            )
        return MarkPlan(tuple(positions), evidence)

    def _sample_frames(self, slot: int, frames: int, step: int) -> list[int]:
        length = self.profile.slot_frames
        start = slot * length
        # A clip's last frames can already be fading out.
        return [
            start + offset
            for offset in range(8, length - 8, step)
            if start + offset < frames - 3
        ]

    def _search(
        self,
        clip: PlanarClip,
        cancel_event: threading.Event | None,
    ) -> tuple[list[_Candidate | None], _Samples]:
        """Match the text over whole frames; the mark also sits off its anchors."""
        slots = -(-len(clip) // self.profile.slot_frames)
        candidates: list[_Candidate | None] = []
        samples: _Samples = []
        for slot in range(slots):
            if cancel_event is not None and cancel_event.is_set():
                raise RuntimeError("Video processing was stopped")
            frames = self._sample_frames(slot, len(clip), 12)
            if not frames:
                candidates.append(None)
                samples.append(None)
                continue
            images = [
                high_pass(distance_to_white(clip.luma(frame), self.profile.luma))
                for frame in frames
            ]
            samples.append(images)
            candidates.append(self._search_slot(images))
        return candidates, samples

    def _search_slot(self, images: list[np.ndarray]) -> _Candidate:
        rough: list[tuple[str, int, int]] = []
        for side in SIDES:
            top, _, left, _ = self.profile.text_box[side]
            scores = sum(
                cv2.matchTemplate(
                    cv2.resize(
                        image,
                        None,
                        fx=0.5,
                        fy=0.5,
                        interpolation=cv2.INTER_AREA,
                    ),
                    self._text_half[side],
                    cv2.TM_CCOEFF_NORMED,
                )
                for image in images
            ) / len(images)
            for _ in range(3):
                _, _, _, (column, row) = cv2.minMaxLoc(scores)
                rough.append((side, column * 2 - left, row * 2 - top))
                cv2.rectangle(
                    scores,
                    (column - 14, row - 10),
                    (column + 14, row + 10),
                    -1,
                    -1,
                )
        exact = sorted(
            (self._score_at(images, side, x, y, 4) for side, x, y in rough),
            key=lambda match: -match.score,
        )
        best = exact[0]
        rivals = [
            other.score
            for other in exact[1:]
            if abs(other.x - best.x) > 8
            or abs(other.y - best.y) > 8
            or other.side != best.side
        ]
        return _Candidate(
            best.side,
            best.x,
            best.y,
            round(best.score, 3),
            round(best.score - max(rivals or [0]), 3),
        )

    def _score_at(
        self,
        images: list[np.ndarray],
        side: str,
        x: int,
        y: int,
        radius: int = 0,
    ) -> MarkPosition:
        """Return the best mean text match within ``radius`` pixels."""
        template = self._text[side]
        rows, columns = template.shape
        height, width = images[0].shape
        top, _, left, _ = self.profile.text_box[side]
        text_x, text_y = x + left, y + top
        x0, y0 = max(0, text_x - radius), max(0, text_y - radius)
        x1 = min(width, text_x + columns + radius)
        y1 = min(height, text_y + rows + radius)
        if x1 - x0 < columns or y1 - y0 < rows:
            return MarkPosition(side, x, y, -1.0)
        scores = sum(
            cv2.matchTemplate(
                image[y0:y1, x0:x1],
                template,
                cv2.TM_CCOEFF_NORMED,
            )
            for image in images
        ) / len(images)
        _, score, _, (column, row) = cv2.minMaxLoc(scores)
        return MarkPosition(
            side,
            column + x0 - left,
            row + y0 - top,
            float(score),
        )

    def _settle(
        self,
        clip: PlanarClip,
        candidates: list[_Candidate | None],
        samples: _Samples,
    ) -> tuple[_Positions | None, str]:
        """Choose one position per slot.

        Returns ``None`` when unsure and an empty list when there is no mark.
        """
        live = [
            slot
            for slot, candidate in enumerate(candidates)
            if candidate is not None
        ]
        if not live:
            return None, "the clip is too short"
        good = {
            slot
            for slot in live
            if candidates[slot].score >= _CONFIDENT_MATCH
            and candidates[slot].margin >= _CONFIDENT_MARGIN
        }
        if len(good) == len(live):
            return [
                candidate.as_position() if candidate is not None else None
                for candidate in candidates
            ], "matched in every position"

        cycle_match = 0.0
        ranked = self._rank_cycles(clip, candidates, samples, live, good)
        if ranked:
            cycle_match, positions, scores = ranked[0]
            runner_up = ranked[1][0] if len(ranked) > 1 else 0.0
            if (
                cycle_match > 0.16
                and cycle_match - runner_up > 0.1
                and min(scores) > -0.02
            ):
                return positions, (
                    f"followed the known cycle, mean match {cycle_match:.2f}"
                )
        # On dark clips the same cycle runs inside a smaller box. One missing
        # slot can then be taken from its twin one cycle earlier or later.
        period = len(self.profile.cycles[0]) if self.profile.cycles else 0
        if period and len(good) >= len(live) - 1 and len(live) > period:
            missing = next(slot for slot in live if slot not in good)
            twins = sorted(
                slot for slot in good if slot % period == missing % period
            )
            if twins:
                positions = [
                    candidate.as_position() if candidate is not None else None
                    for candidate in candidates
                ]
                twin = candidates[twins[0]]
                positions[missing] = MarkPosition(
                    twin.side,
                    twin.x,
                    twin.y,
                    candidates[missing].score,
                )
                return positions, (
                    f"position {missing + 1} taken from position {twins[0] + 1}"
                )
        strongest = max(candidates[slot].score for slot in live)
        if not good and cycle_match < 0.06 and strongest < 0.32:
            return [], f"no mark found, best match {strongest:.2f}"
        return None, f"best match {strongest:.2f}, cycle {cycle_match:.2f}"

    def _rank_cycles(
        self,
        clip: PlanarClip,
        candidates: list[_Candidate | None],
        samples: _Samples,
        live: list[int],
        good: set[int],
    ) -> list[tuple[float, _Positions, list[float]]]:
        anchors = self.profile.anchors.get((clip.width, clip.height), {})
        ranked = []
        for cycle in self.profile.cycles:
            expected = [
                anchors.get(cycle[slot % len(cycle)])
                for slot in range(len(candidates))
            ]
            if any(expected[slot] is None for slot in live):
                continue
            scores = {
                slot: self._score_at(samples[slot], *expected[slot]).score
                for slot in live
            }
            clash = any(
                slot in good
                and (
                    candidates[slot].side != expected[slot][0]
                    or abs(candidates[slot].x - expected[slot][1])
                    > _POSITION_TOLERANCE
                    or abs(candidates[slot].y - expected[slot][2])
                    > _POSITION_TOLERANCE
                )
                for slot in live
            )
            positions: _Positions = [
                MarkPosition(*expected[slot], round(scores[slot], 3))
                if slot in scores
                else None
                for slot in range(len(candidates))
            ]
            ranked.append(
                (
                    -9.0 if clash else float(np.mean(list(scores.values()))),
                    positions,
                    list(scores.values()),
                )
            )
        return sorted(ranked, key=lambda entry: -entry[0])

    def _read_marks(
        self,
        clip: PlanarClip,
        positions: _Positions,
    ) -> list[tuple[float, float]]:
        """Return (product word, name line) matches for every readable slot."""
        readings = []
        for slot, position in enumerate(positions):
            if position is None:
                continue
            picture = self._average_mark(clip, slot, position)
            if picture is None:
                continue
            word = self._read_box(
                picture,
                position.side,
                self.profile.word_box[position.side],
            )
            if word >= _READABLE_WORD:
                name = self._read_box(
                    picture,
                    position.side,
                    self.profile.name_box[position.side],
                )
                readings.append((word, name))
        return readings

    _READ_MARGIN = 8

    def _average_mark(
        self,
        clip: PlanarClip,
        slot: int,
        position: MarkPosition,
    ) -> np.ndarray | None:
        """Average the marked area so the still mark stands out of the motion."""
        frames = self._sample_frames(slot, len(clip), 6)
        if not frames:
            return None
        margin = self._READ_MARGIN
        width, height = self.profile.sprite_size
        x0, y0 = max(0, position.x - margin), max(0, position.y - margin)
        x1 = min(clip.width, position.x + width + margin)
        y1 = min(clip.height, position.y + height + margin)
        total = np.zeros((height + 2 * margin, width + 2 * margin), np.float32)
        target = total[
            y0 - position.y + margin : y1 - position.y + margin,
            x0 - position.x + margin : x1 - position.x + margin,
        ]
        for frame in frames:
            target += high_pass(
                distance_to_white(
                    clip.luma(frame)[y0:y1, x0:x1],
                    self.profile.luma,
                )
            )
        return total / len(frames)

    def _read_box(self, picture: np.ndarray, side: str, box: Box) -> float:
        top, bottom, left, right = box
        margin, reach = self._READ_MARGIN, 2
        area = picture[
            margin + top - reach : margin + bottom + reach,
            margin + left - reach : margin + right + reach,
        ]
        shape = self._offset[side][top:bottom, left:right]
        return float(cv2.matchTemplate(area, shape, cv2.TM_CCOEFF_NORMED).max())
