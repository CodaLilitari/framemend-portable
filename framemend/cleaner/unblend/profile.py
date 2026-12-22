# Added by FrameMend Portable, an independent fork of linkedlist771/SoraWatermarkCleaner.
"""Measured mark profiles for the Unblend cleaner.

A profile holds one account's mark: its opacity for every frame of the
animation, when it fades and moves, and the repair weights trained against it.
FrameMend ships no profile. The files are read from ``models/unblend`` and are
checked against the sizes and SHA-256 digests in their manifest before use.
"""

from __future__ import annotations

import json
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from framemend.configs import UNBLEND_PROFILE_DIR
from framemend.utils.download_utils import (
    _model_file_is_valid,
    raise_if_model_preparation_cancelled,
)

PROFILE_FORMAT = 1
PROFILE_MANIFEST = "profile.json"
MARK_FILE = "mark.npz"
WEIGHTS_FILE = "weights.safetensors"
# "L": icon on the left of the text. "R": icon on the right of the text.
SIDES = ("L", "R")
_MAX_REVERSIBLE_OPACITY = 0.95

type Box = tuple[int, int, int, int]


class UnblendProfileError(RuntimeError):
    """The mark profile is missing, damaged, or not usable by this version."""


@dataclass(frozen=True, slots=True)
class UnblendProfile:
    """One account's measured mark. Boxes are (top, bottom, left, right)."""

    name: str
    handle: str
    weights_path: Path
    # Opacity of the full-strength mark, [frame, row, column], per arrangement.
    opacity: dict[str, np.ndarray]
    # Fade level (0..1) and downward slide in pixels for every measured frame.
    level: np.ndarray
    slide: np.ndarray
    luma: float
    chroma: float
    full_opacity: float
    slot_frames: int
    schedule_frames: int
    reference_frame: int
    text_box: dict[str, Box]
    word_box: dict[str, Box]
    name_box: dict[str, Box]
    fade_steps: tuple[tuple[float, int], ...]
    end_step: tuple[float, int]
    end_frames: int
    frame_rate: float
    frame_sizes: tuple[tuple[int, int], ...]
    anchors: dict[tuple[int, int], dict[str, tuple[str, int, int]]]
    cycles: tuple[tuple[str, ...], ...]
    crop_size: tuple[int, int]
    crop_padding: tuple[int, int]
    network_channels: int
    network_offsets: tuple[int, ...]

    @property
    def measured_frames(self) -> int:
        return int(self.level.shape[0])

    @property
    def sprite_size(self) -> tuple[int, int]:
        """Return (width, height) of the measured mark."""
        _, height, width = self.opacity[SIDES[0]].shape
        return int(width), int(height)

    def matte(self, side: str, frame: int) -> np.ndarray:
        """Return the full-strength opacity for one frame of the clip."""
        return self.opacity[side][min(frame, self.measured_frames - 1)]

    def schedule(self, frame: int) -> tuple[float, int]:
        """Return the measured fade level and slide for one frame."""
        index = min(frame, self.measured_frames - 1)
        return float(self.level[index]), int(self.slide[index])

    def applied_matte(self, side: str, frame: int) -> np.ndarray:
        """Return the opacity as drawn: slid down and faded."""
        level, slide = self.schedule(frame)
        return np.roll(self.matte(side, frame), slide, 0) * level


def profile_installed(directory: Path | None = None) -> bool:
    """Return whether a profile is present, without reading its large files."""
    root = Path(directory) if directory is not None else UNBLEND_PROFILE_DIR
    return all(
        (root / name).is_file()
        for name in (PROFILE_MANIFEST, MARK_FILE, WEIGHTS_FILE)
    )


def _boxes(values: Any, width: int, height: int) -> dict[str, Box]:
    boxes: dict[str, Box] = {}
    for side in SIDES:
        top, bottom, left, right = (int(value) for value in values[side])
        if not (0 <= top < bottom <= height and 0 <= left < right <= width):
            raise ValueError(f"box {values[side]} is outside the measured mark")
        boxes[side] = (top, bottom, left, right)
    return boxes


def _check_mark(
    opacity: dict[str, np.ndarray],
    level: np.ndarray,
    slide: np.ndarray,
) -> None:
    frames = level.shape[0]
    shapes = {opacity[side].shape for side in SIDES}
    if len(shapes) != 1 or level.ndim != 1 or slide.shape != level.shape:
        raise ValueError("mark arrays have inconsistent shapes")
    if next(iter(shapes))[0] != frames or frames < 1:
        raise ValueError("mark arrays cover different numbers of frames")
    for side in SIDES:
        values = opacity[side]
        if not np.isfinite(values).all() or values.min() < 0:
            raise ValueError("mark opacity is not a valid matte")
        if values.max() > _MAX_REVERSIBLE_OPACITY:
            raise ValueError("an opaque mark cannot be reversed")
    if not np.isfinite(level).all() or level.min() < 0 or level.max() > 1:
        raise ValueError("fade levels must be between 0 and 1")


def load_profile(
    directory: Path | None = None,
    *,
    cancel_event: threading.Event | None = None,
) -> UnblendProfile:
    """Read and verify the installed profile."""
    root = Path(directory) if directory is not None else UNBLEND_PROFILE_DIR
    raise_if_model_preparation_cancelled(cancel_event)
    if not profile_installed(root):
        raise UnblendProfileError(
            "Unblend needs the measured profile of your own mark, and none is "
            f"installed in {root}. Use ProPainter, E2FGVI-HQ, or LaMa instead."
        )
    try:
        manifest = json.loads(
            (root / PROFILE_MANIFEST).read_text(encoding="utf-8")
        )
        if manifest["format"] != PROFILE_FORMAT:
            raise UnblendProfileError(
                f"The Unblend profile in {root} uses format "
                f"{manifest['format']}; this version reads format "
                f"{PROFILE_FORMAT}"
            )
        for file_name in (MARK_FILE, WEIGHTS_FILE):
            record = manifest["files"][file_name]
            if not _model_file_is_valid(
                root / file_name,
                str(record["sha256"]),
                int(record["size"]),
                cancel_event=cancel_event,
            ):
                raise UnblendProfileError(
                    f"The Unblend profile file {file_name} is damaged: it does "
                    "not match the size and SHA-256 in profile.json"
                )
        with np.load(root / MARK_FILE, allow_pickle=False) as arrays:
            opacity = {
                side: arrays[side].astype(np.float32, copy=False)
                for side in SIDES
            }
            level = arrays["level"].astype(np.float32, copy=False)
            slide = arrays["slide"].astype(np.int64, copy=False)
        _check_mark(opacity, level, slide)
        _, height, width = opacity[SIDES[0]].shape
        mark, video, network = (
            manifest["mark"],
            manifest["video"],
            manifest["network"],
        )
        handle = str(manifest["handle"]).strip()
        if len(handle) < 2 or not handle.startswith("@"):
            raise ValueError("the profile does not name an account")
        profile = UnblendProfile(
            name=str(manifest["name"]),
            handle=handle,
            weights_path=root / WEIGHTS_FILE,
            opacity=opacity,
            level=level,
            slide=slide,
            luma=float(mark["luma"]),
            chroma=float(mark["chroma"]),
            full_opacity=float(mark["opacity"]),
            slot_frames=int(mark["slot_frames"]),
            schedule_frames=int(mark["schedule_frames"]),
            reference_frame=int(mark["reference_frame"]),
            text_box=_boxes(mark["text_box"], width, height),
            word_box=_boxes(mark["word_box"], width, height),
            name_box=_boxes(mark["name_box"], width, height),
            fade_steps=tuple(
                (float(step), int(shift)) for step, shift in mark["fade_steps"]
            ),
            end_step=(float(mark["end_step"][0]), int(mark["end_step"][1])),
            end_frames=int(mark["end_frames"]),
            frame_rate=float(video["frame_rate"]),
            frame_sizes=tuple(
                (int(entry["width"]), int(entry["height"]))
                for entry in video["sizes"]
            ),
            anchors={
                (int(entry["width"]), int(entry["height"])): {
                    label: (str(side), int(x), int(y))
                    for label, (side, x, y) in entry["anchors"].items()
                }
                for entry in video["sizes"]
            },
            cycles=tuple(
                tuple(str(label) for label in cycle)
                for cycle in video["cycles"]
            ),
            crop_size=(int(network["crop"][0]), int(network["crop"][1])),
            crop_padding=(
                int(network["padding"][0]),
                int(network["padding"][1]),
            ),
            network_channels=int(network["channels"]),
            network_offsets=tuple(int(value) for value in network["offsets"]),
        )
    except UnblendProfileError:
        raise
    except (KeyError, IndexError, OSError, TypeError, ValueError) as exc:
        raise UnblendProfileError(
            f"The Unblend profile in {root} could not be read: {exc}"
        ) from exc
    raise_if_model_preparation_cancelled(cancel_event)
    return profile
