# Added by FrameMend Portable, an independent fork of linkedlist771/SoraWatermarkCleaner.
"""Public Unblend cleaner: compute the picture back under one measured mark."""

from __future__ import annotations

import gc
import threading
from collections.abc import Callable
from pathlib import Path

import torch
from loguru import logger

from framemend.cleaner.unblend.detail import DetailRestorer
from framemend.cleaner.unblend.frames import PlanarClip, read_clip
from framemend.cleaner.unblend.locate import MarkFinder, UnblendRefusal
from framemend.cleaner.unblend.network import load_network
from framemend.cleaner.unblend.profile import load_profile
from framemend.cleaner.unblend.restore import MarkReverser, leftover_trace
from framemend.utils.devices_utils import (
    get_device,
    get_unblend_batch_size,
    is_bf16_supported,
)
from framemend.utils.video_utils import VideoLoader

# Finished clips stay below 0.11 and marked originals are near 0.85.
_LARGEST_LEFTOVER = 0.3
_UNTAGGED = {None, "", "unknown", "unspecified", "reserved", "N/A"}


class UnblendCleaner:
    """Reverse the installed profile's mark; refuse everything else.

    Unlike the inpainting cleaners it works on whole clips, needs neither the
    watermark detector nor a mask, and changes no pixel away from the mark.
    """

    backend_name = "Unblend"

    def __init__(
        self,
        *,
        profile_dir: Path | None = None,
        device: torch.device | None = None,
        cancel_event: threading.Event | None = None,
    ):
        self.device = device or get_device()
        self.profile = load_profile(profile_dir, cancel_event=cancel_event)
        self.batch_size = get_unblend_batch_size(self.device)
        self.use_bf16 = self.device.type == "cuda" and is_bf16_supported()
        self._finder = MarkFinder(self.profile)
        self._details = DetailRestorer(self.profile)
        self._reverser: MarkReverser | None = MarkReverser(
            self.profile,
            load_network(
                self.profile.weights_path,
                frames=len(self.profile.network_offsets),
                channels=self.profile.network_channels,
                device=self.device,
            ),
            device=self.device,
            batch_size=self.batch_size,
            use_bf16=self.use_bf16,
        )

    @property
    def runtime_summary(self) -> str:
        precision = "BF16" if self.use_bf16 else "FP32"
        return (
            f"{self.backend_name} {precision} x{self.batch_size} "
            f"for {self.profile.handle}"
        )

    def close(self) -> None:
        self._reverser = None
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    def require_supported(self, video: VideoLoader) -> None:
        """Refuse files whose pixels are not the ones the mark was measured on."""
        sizes = self.profile.frame_sizes
        info = video.video_info
        found = f"{video.width}x{video.height} at {video.fps:g} fps"
        if (video.width, video.height) not in sizes or (
            abs(video.fps - self.profile.frame_rate) > 0.01
        ):
            expected = " or ".join(f"{width}x{height}" for width, height in sizes)
            raise UnblendRefusal(
                f"Unblend reverses untouched {expected} files at "
                f"{self.profile.frame_rate:g} fps, and this clip is {found}; "
                "choose another engine for it"
            )
        if info.get("pix_fmt") != "yuv420p" or (
            info.get("color_range") not in _UNTAGGED | {"tv", "mpeg"}
        ):
            raise UnblendRefusal(
                "Unblend needs the original 8-bit 4:2:0 file, and this one was "
                f"converted ({info.get('pix_fmt')}); choose another engine for it"
            )
        if any(
            side_data.get("rotation")
            for side_data in info.get("side_data_list", [])
        ):
            raise UnblendRefusal(
                "Unblend does not read clips that are stored rotated; "
                "choose another engine for it"
            )

    def clean(
        self,
        path: Path,
        video: VideoLoader,
        *,
        cancel_event: threading.Event | None = None,
        progress: Callable[[float], None] | None = None,
    ) -> PlanarClip | None:
        """Return the repaired frames, or ``None`` when the clip has no mark."""
        if self._reverser is None:
            raise RuntimeError("The Unblend cleaner has been closed")

        def report(value: float) -> None:
            if progress is not None:
                progress(value)

        self.require_supported(video)
        expected = max(video.total_frames, 1)
        clip = read_clip(
            path,
            width=video.width,
            height=video.height,
            expected_frames=expected,
            maximum_frames=self.profile.measured_frames,
            cancel_event=cancel_event,
            progress=lambda count: report(0.3 * min(count / expected, 1.0)),
        )
        if clip is None:
            seconds = self.profile.measured_frames / self.profile.frame_rate
            raise UnblendRefusal(
                f"the mark is only measured for the first {seconds:.1f} seconds "
                "and this clip is longer; choose another engine for it"
            )
        plan = self._finder.find(clip, cancel_event=cancel_event)
        report(0.45)
        if not plan.marked:
            logger.info("Unblend: {}", plan.evidence)
            return None

        before = leftover_trace(clip, plan, self.profile)
        clip.apply(
            self._reverser.patches(
                clip,
                plan,
                cancel_event=cancel_event,
                progress=lambda value: report(0.45 + 0.3 * value),
            )
        )
        clip.apply(self._details.patches(clip, plan, cancel_event=cancel_event))
        after = leftover_trace(clip, plan, self.profile)
        largest = max(
            (abs(value) for value in after if value is not None),
            default=0.0,
        )
        logger.info(
            "Unblend: {} position(s) {}; trace of the mark {} before, {} after",
            sum(position is not None for position in plan.positions),
            plan.evidence,
            max((value for value in before if value is not None), default=0.0),
            largest,
        )
        if largest > _LARGEST_LEFTOVER:
            raise UnblendRefusal(
                f"the mark did not come off cleanly (trace {largest:.2f}), so "
                "nothing was saved; choose another engine for this clip"
            )
        report(1.0)
        return clip
