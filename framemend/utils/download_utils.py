# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
import hashlib
import json
import os
import threading
from pathlib import Path

import requests
from loguru import logger
from tqdm import tqdm

from framemend.configs import (
    WATER_MARK_DETECT_YOLO_WEIGHTS,
    WATER_MARK_DETECT_YOLO_WEIGHTS_HASH_JSON,
    WATER_MARK_DETECT_YOLO_WEIGHTS_SHA256,
    WATER_MARK_DETECT_YOLO_WEIGHTS_SIZE,
)

DETECTOR_URL = (
    "https://github.com/linkedlist771/SoraWatermarkCleaner/"
    "releases/download/V0.0.1/best.pt"
)
REMOTE_MODEL_VERSION_URL = (
    "https://raw.githubusercontent.com/linkedlist771/"
    "SoraWatermarkCleaner/refs/heads/main/model_version.json"
)


class ModelPreparationCancelled(RuntimeError):
    """Signal a cooperative stop while preparing a built-in model."""


def raise_if_model_preparation_cancelled(
    cancel_event: threading.Event | None,
) -> None:
    """Stop at a safe model-preparation boundary when requested."""
    if cancel_event is not None and cancel_event.is_set():
        raise ModelPreparationCancelled("Model preparation was cancelled")


def _stream_sha256(
    file_path: Path,
    *,
    cancel_event: threading.Event | None = None,
) -> str:
    digest = hashlib.sha256()
    with file_path.open("rb") as model_file:
        while True:
            raise_if_model_preparation_cancelled(cancel_event)
            chunk = model_file.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    raise_if_model_preparation_cancelled(cancel_event)
    return digest.hexdigest()


def _model_file_is_valid(
    model_path: Path,
    expected_sha256: str | None,
    expected_size: int | None,
    *,
    cancel_event: threading.Event | None = None,
) -> bool:
    raise_if_model_preparation_cancelled(cancel_event)
    if not model_path.is_file():
        return False
    if expected_size is not None and model_path.stat().st_size != expected_size:
        return False
    if expected_sha256 is not None:
        return (
            _stream_sha256(
                model_path,
                cancel_event=cancel_event,
            ).lower()
            == expected_sha256.lower()
        )
    return True


def ensure_model_downloaded(
    model_path: Path,
    url: str,
    *,
    expected_sha256: str | None = None,
    expected_size: int | None = None,
    force_download: bool = False,
    cancel_event: threading.Event | None = None,
) -> Path:
    """Download a model atomically and verify it before replacing the target."""
    raise_if_model_preparation_cancelled(cancel_event)
    if not force_download and _model_file_is_valid(
        model_path,
        expected_sha256,
        expected_size,
        cancel_event=cancel_event,
    ):
        logger.debug("Model already exists: {}", model_path)
        return model_path

    raise_if_model_preparation_cancelled(cancel_event)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    temp_file = model_path.with_suffix(model_path.suffix + ".download")
    if temp_file.exists():
        temp_file.unlink()

    logger.info("Downloading model from {}", url)
    response = None
    try:
        response = requests.get(
            url,
            stream=True,
            timeout=(15, 300),
            headers={"User-Agent": "FrameMend-Portable"},
        )
        response.raise_for_status()
        total_size = int(response.headers.get("content-length", 0))
        with (
            temp_file.open("wb") as model_file,
            tqdm(
                total=total_size or None,
                unit="B",
                unit_scale=True,
                desc=f"Downloading {model_path.name}",
            ) as progress_bar,
        ):
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                raise_if_model_preparation_cancelled(cancel_event)
                if chunk:
                    model_file.write(chunk)
                    progress_bar.update(len(chunk))
            raise_if_model_preparation_cancelled(cancel_event)

        if not _model_file_is_valid(
            temp_file,
            expected_sha256,
            expected_size,
            cancel_event=cancel_event,
        ):
            actual_size = temp_file.stat().st_size
            actual_sha256 = _stream_sha256(
                temp_file,
                cancel_event=cancel_event,
            )
            raise RuntimeError(
                f"Downloaded {model_path.name} failed verification "
                f"(size={actual_size}, sha256={actual_sha256})"
            )

        raise_if_model_preparation_cancelled(cancel_event)
        temp_file.replace(model_path)
        logger.success("Model ready: {}", model_path)
        return model_path
    except Exception:
        if temp_file.exists():
            temp_file.unlink()
        raise
    finally:
        if response is not None:
            close = getattr(response, "close", None)
            if callable(close):
                close()


def generate_sha256_hash(file_path: Path) -> str:
    return _stream_sha256(file_path)


def download_detector_weights(
    force_download: bool = False,
    *,
    cancel_event: threading.Event | None = None,
) -> Path:
    """Install the pinned detector atomically and reject corrupt downloads."""
    model_path = ensure_model_downloaded(
        WATER_MARK_DETECT_YOLO_WEIGHTS,
        DETECTOR_URL,
        expected_sha256=WATER_MARK_DETECT_YOLO_WEIGHTS_SHA256,
        expected_size=WATER_MARK_DETECT_YOLO_WEIGHTS_SIZE,
        force_download=force_download,
        cancel_event=cancel_event,
    )

    raise_if_model_preparation_cancelled(cancel_event)
    WATER_MARK_DETECT_YOLO_WEIGHTS_HASH_JSON.parent.mkdir(
        parents=True, exist_ok=True
    )
    with WATER_MARK_DETECT_YOLO_WEIGHTS_HASH_JSON.open(
        "w", encoding="utf-8"
    ) as version_file:
        json.dump({"sha256": WATER_MARK_DETECT_YOLO_WEIGHTS_SHA256}, version_file)

    raise_if_model_preparation_cancelled(cancel_event)
    check_updates = os.environ.get("FRAMEMEND_CHECK_MODEL_UPDATES", "0").strip().lower()
    if check_updates not in {"0", "false", "off", "no"}:
        try:
            response = requests.get(
                REMOTE_MODEL_VERSION_URL,
                timeout=(5, 10),
                headers={"User-Agent": "FrameMend-Portable"},
            )
            response.raise_for_status()
            raise_if_model_preparation_cancelled(cancel_event)
            remote_hash = str(response.json().get("sha256", "")).lower()
            if (
                len(remote_hash) == 64
                and remote_hash != WATER_MARK_DETECT_YOLO_WEIGHTS_SHA256
            ):
                logger.warning(
                    "A newer detector hash was advertised upstream, but this "
                    "portable build will keep the verified pinned release until "
                    "its artifact metadata is reviewed."
                )
        except (requests.RequestException, ValueError) as exc:
            logger.warning("Could not check for a detector update: {}", exc)

    raise_if_model_preparation_cancelled(cancel_event)
    return model_path
