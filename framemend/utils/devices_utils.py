# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
import os
from functools import lru_cache

import torch
from loguru import logger


def _positive_int_setting(name: str, default: int) -> int:
    value = os.environ.get(name)
    if value is None:
        return default

    try:
        parsed = int(value)
        if parsed < 1:
            raise ValueError
        return parsed
    except ValueError:
        logger.warning(f"Ignoring invalid {name}={value!r}; using {default}")
        return default


def _configure_cuda() -> None:
    # LaMa stays in FP32 because its FFT operations do not support arbitrary
    # crop sizes in FP16. TF32 still lets Blackwell Tensor Cores accelerate
    # compatible FP32 convolutions without changing the model's dtype.
    torch.backends.cudnn.benchmark = True
    torch.backends.cudnn.deterministic = False
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    torch.set_float32_matmul_precision("high")


@lru_cache()
def get_device():
    requested = os.environ.get("FRAMEMEND_DEVICE", "auto").strip().lower()
    if requested not in {"auto", "cpu", "cuda", "mps"}:
        logger.warning(f"Unknown FRAMEMEND_DEVICE={requested!r}; using auto detection")
        requested = "auto"

    device = "cpu"
    if requested == "cpu":
        device = "cpu"
    elif requested == "cuda":
        if torch.cuda.is_available():
            device = "cuda:0"
        else:
            logger.warning("CUDA was requested but is unavailable; falling back to CPU")
    elif requested == "mps":
        if torch.backends.mps.is_available():
            device = "mps"
        else:
            logger.warning("MPS was requested but is unavailable; falling back to CPU")
    elif torch.cuda.is_available():
        device = "cuda:0"
    elif torch.backends.mps.is_available():
        device = "mps"

    resolved = torch.device(device)
    if resolved.type == "cuda":
        _configure_cuda()
        properties = torch.cuda.get_device_properties(resolved)
        architecture = f"sm_{properties.major}{properties.minor}"
        supported_architectures = torch.cuda.get_arch_list()
        if supported_architectures and architecture not in supported_architectures:
            logger.warning(
                "This PyTorch build does not include native {} support; "
                "install a newer CUDA build for {}",
                architecture,
                properties.name,
            )
        logger.info(
            "CUDA acceleration enabled: {} ({:.1f} GB VRAM, CUDA {}, capability {}.{})",
            properties.name,
            properties.total_memory / 1024**3,
            torch.version.cuda,
            properties.major,
            properties.minor,
        )
    else:
        logger.info(f"Using device: {resolved}")

    return resolved


def get_detection_batch_size(device: torch.device | None = None) -> int:
    device = device or get_device()
    default = 16 if device.type == "cuda" else 1
    return _positive_int_setting("FRAMEMEND_DETECTION_BATCH_SIZE", default)


def get_inpaint_batch_size(device: torch.device | None = None) -> int:
    device = device or get_device()
    default = 8 if device.type == "cuda" else 1
    return _positive_int_setting("FRAMEMEND_INPAINT_BATCH_SIZE", default)


def get_unblend_batch_size(device: torch.device | None = None) -> int:
    device = device or get_device()
    default = 48 if device.type == "cuda" else 8
    return _positive_int_setting("FRAMEMEND_UNBLEND_BATCH_SIZE", default)


@lru_cache()
def is_bf16_supported() -> bool:
    """Return whether CUDA can execute the E2FGVI-HQ BF16 profile."""
    return bool(torch.cuda.is_available() and torch.cuda.is_bf16_supported())


def get_device_summary(device: torch.device | None = None) -> str:
    device = device or get_device()
    if device.type == "cuda":
        name = torch.cuda.get_device_name(device)
        return f"{name} | CUDA {torch.version.cuda}"
    return str(device).upper()
