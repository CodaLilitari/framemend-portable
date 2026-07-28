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
