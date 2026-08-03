# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
from enum import Enum


class CleanerType(str, Enum):
    """Video-cleaning backends exposed by the application."""

    LAMA = "lama"
    E2FGVI_HQ = "e2fgvi_hq"
    PROPAINTER = "propainter"
    DIFFUERASER = "diffueraser"


class OutputQuality(str, Enum):
    """Output fidelity profiles exposed by the application."""

    BALANCED = "balanced"
    SOURCE_FAITHFUL = "source_faithful"
    LOSSLESS_MASTER = "lossless_master"


class MaskCoverage(str, Enum):
    """Temporal watermark-mask coverage profiles exposed by the application."""

    CONSERVATIVE = "conservative"
    STANDARD = "standard"
    WIDER = "wider"


class PostProcess(str, Enum):
    """Optional second-phase processing applied after cleaning completes."""

    NONE = "none"
    NVIDIA_VSR = "nvidia_vsr"


class NvidiaVSRTarget(str, Enum):
    """Aspect-preserving NVIDIA VSR output sizing modes."""

    FHD = "fhd"
    QHD = "qhd"
    UHD = "uhd"
    SCALE_1_5X = "1.5x"
    SCALE_2X = "2x"
    SCALE_3X = "3x"
    SCALE_4X = "4x"


class NvidiaVSRQuality(str, Enum):
    """Curated NVIDIA VSR quality modes for selected video."""

    HIGH = "high"
    ULTRA = "ultra"
    HIGH_BITRATE_HIGH = "high_bitrate_high"
    HIGH_BITRATE_ULTRA = "high_bitrate_ultra"


class NvidiaCleanupMode(str, Enum):
    """Optional same-resolution NVIDIA cleanup applied before upscaling."""

    OFF = "off"
    DENOISE = "denoise"
    DEBLUR = "deblur"


class NvidiaCleanupStrength(str, Enum):
    """NVIDIA denoise/deblur strength."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    ULTRA = "ultra"


class NvidiaCodec(str, Enum):
    """Video codec selection for NVIDIA-generated derivatives."""

    AUTO = "auto"
    H264 = "h264"
    HEVC = "hevc"
