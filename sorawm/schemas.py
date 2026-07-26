from enum import Enum


class CleanerType(str, Enum):
    """Video-cleaning backends exposed by the application."""

    LAMA = "lama"
    E2FGVI_HQ = "e2fgvi_hq"
