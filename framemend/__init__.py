# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
"""Public Python API for FrameMend.

The package root deliberately uses lazy exports.  Importing :mod:`framemend`
therefore does not initialize CUDA, load a model, start Gradio, or touch the
network.  Applications can use :class:`framemend.pipeline.BatchPipeline` for
the supported batch workflow or :class:`framemend.core.FrameMend` for the
lower-level watermark-removal engine.
"""

from __future__ import annotations

from importlib import import_module
from typing import Any

__version__ = "0.1.0-rc.12"

__all__ = [
    "BatchEvent",
    "BatchPipeline",
    "BatchRequest",
    "BatchResult",
    "BatchSettings",
    "CleanerType",
    "FrameMend",
    "MaskCoverage",
    "NvidiaCodec",
    "NvidiaStrength",
    "NvidiaVSRQuality",
    "NvidiaVSRTarget",
    "OutputQuality",
    "PipelineCancelled",
    "PipelineError",
    "dismiss_recovery_manifest",
    "expand_inputs",
    "process_batch",
    "recover_batch",
]

_LAZY_EXPORTS = {
    "FrameMend": ("framemend.core", "FrameMend"),
    "BatchEvent": ("framemend.pipeline", "BatchEvent"),
    "BatchPipeline": ("framemend.pipeline", "BatchPipeline"),
    "BatchRequest": ("framemend.pipeline", "BatchRequest"),
    "BatchResult": ("framemend.pipeline", "BatchResult"),
    "BatchSettings": ("framemend.pipeline", "BatchSettings"),
    "PipelineCancelled": ("framemend.pipeline", "PipelineCancelled"),
    "PipelineError": ("framemend.pipeline", "PipelineError"),
    "dismiss_recovery_manifest": (
        "framemend.pipeline",
        "dismiss_recovery_manifest",
    ),
    "expand_inputs": ("framemend.pipeline", "expand_inputs"),
    "process_batch": ("framemend.pipeline", "process_batch"),
    "recover_batch": ("framemend.pipeline", "recover_batch"),
    "CleanerType": ("framemend.schemas", "CleanerType"),
    "MaskCoverage": ("framemend.schemas", "MaskCoverage"),
    "NvidiaCodec": ("framemend.schemas", "NvidiaCodec"),
    "NvidiaStrength": ("framemend.schemas", "NvidiaStrength"),
    "NvidiaVSRQuality": ("framemend.schemas", "NvidiaVSRQuality"),
    "NvidiaVSRTarget": ("framemend.schemas", "NvidiaVSRTarget"),
    "OutputQuality": ("framemend.schemas", "OutputQuality"),
}


def __getattr__(name: str) -> Any:
    try:
        module_name, attribute_name = _LAZY_EXPORTS[name]
    except KeyError as exc:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}") from exc
    value = getattr(import_module(module_name), attribute_name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
