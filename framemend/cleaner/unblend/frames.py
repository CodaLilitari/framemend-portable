# Added by FrameMend Portable, an independent fork of linkedlist771/SoraWatermarkCleaner.
"""Decoded 4:2:0 frames held in one buffer and edited in place.

Unblend works on the exact values the decoder produced. Converting to RGB and
back would round every pixel of the picture twice, so the frames stay planar.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
import threading
from collections.abc import Callable, Iterable
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from framemend.utils.ffmpeg_utils import get_ffmpeg_executable


@dataclass(frozen=True, slots=True)
class FramePatch:
    """New pixel values for one area of one frame.

    ``chroma`` is ``[2, rows / 2, columns / 2]`` and needs an even-aligned area;
    ``None`` leaves the colors alone.
    """

    frame: int
    top: int
    left: int
    luma: np.ndarray
    chroma: np.ndarray | None = None


class PlanarClip:
    """8-bit limited-range YUV 4:2:0 frames of one clip."""

    def __init__(self, width: int, height: int, capacity: int):
        if width < 2 or height < 2 or width % 2 or height % 2:
            raise ValueError("4:2:0 frames need even, positive dimensions")
        self.width = width
        self.height = height
        self._luma_size = width * height
        self.frame_size = self._luma_size * 3 // 2
        self._data = np.empty((max(capacity, 1), self.frame_size), np.uint8)
        self._count = 0

    def __len__(self) -> int:
        return self._count

    def reserve(self) -> np.ndarray:
        """Return the buffer for the next frame, growing when needed."""
        if self._count == self._data.shape[0]:
            larger = np.empty(
                (self._data.shape[0] + 64, self.frame_size),
                np.uint8,
            )
            larger[: self._count] = self._data
            self._data = larger
        return self._data[self._count]

    def commit(self) -> None:
        """Keep the frame that was written into the reserved buffer."""
        self._count += 1

    def append(self, luma: np.ndarray, blue: np.ndarray, red: np.ndarray) -> None:
        """Add one frame from its planes."""
        self.reserve()
        index = self._count
        self.commit()
        self.luma(index)[...] = luma
        planes = self.chroma(index)
        planes[0][...] = blue
        planes[1][...] = red

    def luma(self, index: int) -> np.ndarray:
        """Return a writable view of one frame's brightness plane."""
        self._check(index)
        return self._data[index, : self._luma_size].reshape(
            self.height,
            self.width,
        )

    def chroma(self, index: int) -> tuple[np.ndarray, np.ndarray]:
        """Return writable views of one frame's two color planes."""
        self._check(index)
        quarter = self._luma_size // 4
        shape = (self.height // 2, self.width // 2)
        planes = self._data[index, self._luma_size :]
        return planes[:quarter].reshape(shape), planes[quarter:].reshape(shape)

    def apply(self, patches: Iterable[FramePatch]) -> None:
        """Write new pixel values into the clip."""
        for patch in patches:
            height, width = patch.luma.shape
            self.luma(patch.frame)[
                patch.top : patch.top + height,
                patch.left : patch.left + width,
            ] = patch.luma
            if patch.chroma is None:
                continue
            for plane, values in zip(
                self.chroma(patch.frame),
                patch.chroma,
                strict=True,
            ):
                plane[
                    patch.top // 2 : (patch.top + height) // 2,
                    patch.left // 2 : (patch.left + width) // 2,
                ] = values

    def frame_bytes(self, index: int) -> memoryview:
        """Return one frame in the layout FFmpeg's rawvideo muxer expects."""
        self._check(index)
        return memoryview(self._data[index])

    def _check(self, index: int) -> None:
        if not 0 <= index < self._count:
            raise IndexError(f"frame {index} is outside the clip")


def _read_exactly(stream, target: np.ndarray) -> int:
    view = memoryview(target)
    filled = 0
    while filled < len(view):
        received = stream.readinto(view[filled:])
        if not received:
            break
        filled += received
    return filled


def read_clip(
    path: Path,
    *,
    width: int,
    height: int,
    expected_frames: int,
    maximum_frames: int,
    cancel_event: threading.Event | None = None,
    progress: Callable[[int], None] | None = None,
) -> PlanarClip | None:
    """Decode a whole clip, or return ``None`` when it is longer than allowed."""
    # One spare frame lets the end of the stream be detected without growing.
    clip = PlanarClip(
        width,
        height,
        min(max(expected_frames, 1), maximum_frames) + 1,
    )
    command = [
        get_ffmpeg_executable(),
        "-nostdin",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(path),
        "-map",
        "0:v:0",
        "-fps_mode",
        "passthrough",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "yuv420p",
        "pipe:1",
    ]
    with tempfile.TemporaryFile() as errors:
        process = subprocess.Popen(
            command,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=errors,
            bufsize=clip.frame_size,
            creationflags=(
                getattr(subprocess, "CREATE_NO_WINDOW", 0)
                if os.name == "nt"
                else 0
            ),
        )
        finished = False
        try:
            while True:
                if cancel_event is not None and cancel_event.is_set():
                    raise RuntimeError("Video processing was stopped")
                received = _read_exactly(process.stdout, clip.reserve())
                if received == 0:
                    finished = True
                    break
                if received != clip.frame_size:
                    raise RuntimeError("FFmpeg returned an incomplete frame")
                if len(clip) == maximum_frames:
                    return None
                clip.commit()
                if progress is not None:
                    progress(len(clip))
        finally:
            process.stdout.close()
            if not finished:
                with suppress(OSError):
                    process.kill()
            return_code = process.wait()
        if return_code != 0:
            errors.seek(0)
            detail = errors.read().decode(errors="replace").strip()
            raise RuntimeError(
                f"FFmpeg could not decode the clip: {detail or 'unknown error'}"
            )
    if len(clip) == 0:
        raise RuntimeError("FFmpeg decoded zero video frames")
    return clip
