# Added by FrameMend Portable, an independent fork of linkedlist771/SoraWatermarkCleaner.
"""Overlay arithmetic and the small network that repairs codec damage.

Subtracting the mark recovers the picture up to what the video encoder lost
while the mark was on it. The network sees that subtraction in seven frames and
adds a correction. Its last layer starts at zero, so an untrained network
returns the plain subtraction.
"""

from __future__ import annotations

from pathlib import Path

import torch
from safetensors.torch import load_file
from torch import nn
from torch.nn import functional

_PLANES_PER_FRAME = 17


class _ResidualBlock(nn.Module):
    def __init__(self, channels: int):
        super().__init__()
        self.first = nn.Conv2d(channels, channels, 3, padding=1)
        self.second = nn.Conv2d(channels, channels, 3, padding=1)
        self.gain = nn.Parameter(torch.full((1,), 0.2))

    def forward(self, values: torch.Tensor) -> torch.Tensor:
        return values + self.gain * self.second(
            functional.silu(self.first(values))
        )


def _blocks(channels: int, count: int) -> nn.Sequential:
    return nn.Sequential(*(_ResidualBlock(channels) for _ in range(count)))


class RepairNetwork(nn.Module):
    """U-Net over half-resolution planes of consecutive frames."""

    def __init__(self, frames: int = 7, channels: int = 64):
        super().__init__()
        self.frames = frames
        self.enter = nn.Conv2d(
            _PLANES_PER_FRAME * frames,
            channels,
            3,
            padding=1,
        )
        self.encode_1 = _blocks(channels, 2)
        self.down_1 = nn.Conv2d(channels, 2 * channels, 2, 2)
        self.encode_2 = _blocks(2 * channels, 3)
        self.down_2 = nn.Conv2d(2 * channels, 3 * channels, 2, 2)
        self.middle = _blocks(3 * channels, 5)
        self.up_2 = nn.ConvTranspose2d(3 * channels, 2 * channels, 2, 2)
        self.fuse_2 = nn.Conv2d(4 * channels, 2 * channels, 1)
        self.decode_2 = _blocks(2 * channels, 2)
        self.up_1 = nn.ConvTranspose2d(2 * channels, channels, 2, 2)
        self.fuse_1 = nn.Conv2d(2 * channels, channels, 1)
        self.decode_1 = _blocks(channels, 3)
        self.leave = nn.Conv2d(channels, 6, 3, padding=1)
        nn.init.zeros_(self.leave.weight)
        nn.init.zeros_(self.leave.bias)

    def forward(self, values: torch.Tensor) -> torch.Tensor:
        fine = self.encode_1(self.enter(values))
        coarse = self.encode_2(self.down_1(fine))
        middle = self.middle(self.down_2(coarse))
        coarse = self.decode_2(
            self.fuse_2(torch.cat([self.up_2(middle), coarse], 1))
        )
        fine = self.decode_1(
            self.fuse_1(torch.cat([self.up_1(coarse), fine], 1))
        )
        return self.leave(fine)


def load_network(
    weights_path: Path,
    *,
    frames: int,
    channels: int,
    device: torch.device,
) -> RepairNetwork:
    """Load trained weights; safetensors files cannot execute code."""
    network = RepairNetwork(frames=frames, channels=channels)
    network.load_state_dict(load_file(str(weights_path)), strict=True)
    return network.to(device).eval()


def subtract_mark(
    luma: torch.Tensor,
    chroma: torch.Tensor,
    opacity: torch.Tensor,
    *,
    mark_luma: float,
    mark_chroma: float,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Undo ``shown = picture * (1 - opacity) + mark * opacity``.

    Shapes are ``[batch, frame, row, column]`` for luma and opacity and
    ``[batch, frame, 2, row / 2, column / 2]`` for chroma, all scaled to 0..1.
    """
    chroma_opacity = functional.avg_pool2d(opacity, 2)
    picture_luma = (luma - (mark_luma / 255) * opacity) / (1 - opacity)
    picture_chroma = (
        chroma - (mark_chroma / 255) * chroma_opacity[:, :, None]
    ) / (1 - chroma_opacity[:, :, None])
    return (
        picture_luma.clamp(-0.1, 1.1),
        picture_chroma.clamp(-0.1, 1.1),
        chroma_opacity,
    )


def restore(
    network: RepairNetwork,
    luma: torch.Tensor,
    chroma: torch.Tensor,
    opacity: torch.Tensor,
    *,
    mark_luma: float,
    mark_chroma: float,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Return the repaired center frame as luma and chroma in 0..1."""
    batch, frames, height, width = luma.shape
    picture_luma, picture_chroma, chroma_opacity = subtract_mark(
        luma,
        chroma,
        opacity,
        mark_luma=mark_luma,
        mark_chroma=mark_chroma,
    )

    def fold(values: torch.Tensor) -> torch.Tensor:
        return functional.pixel_unshuffle(
            values.reshape(batch * frames, 1, height, width),
            2,
        ).reshape(batch, frames, 4, height // 2, width // 2)

    planes = torch.cat(
        [
            fold(picture_luma),
            picture_chroma,
            fold(luma),
            chroma,
            fold(opacity),
            chroma_opacity[:, :, None],
        ],
        2,
    ).reshape(batch, frames * _PLANES_PER_FRAME, height // 2, width // 2)
    correction = network(planes * 2 - 1) * 0.5
    center = frames // 2
    return (
        picture_luma[:, center]
        + functional.pixel_shuffle(correction[:, :4], 2)[:, 0],
        picture_chroma[:, center] + correction[:, 4:],
    )
