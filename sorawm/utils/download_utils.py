import hashlib
import json
import os
from pathlib import Path

import requests
from loguru import logger
from tqdm import tqdm

from sorawm.configs import (
    WATER_MARK_DETECT_YOLO_WEIGHTS,
    WATER_MARK_DETECT_YOLO_WEIGHTS_HASH_JSON,
)

DETECTOR_URL = "https://github.com/linkedlist771/SoraWatermarkCleaner/releases/download/V0.0.1/best.pt"
REMOTE_MODEL_VERSION_URL = "https://raw.githubusercontent.com/linkedlist771/SoraWatermarkCleaner/refs/heads/main/model_version.json"


def _stream_sha256(file_path: Path) -> str:
    digest = hashlib.sha256()
    with file_path.open("rb") as model_file:
        for chunk in iter(lambda: model_file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _model_file_is_valid(
    model_path: Path,
    expected_sha256: str | None,
    expected_size: int | None,
) -> bool:
    if not model_path.is_file():
        return False
    if expected_size is not None and model_path.stat().st_size != expected_size:
        return False
    if expected_sha256 is not None:
        return _stream_sha256(model_path).lower() == expected_sha256.lower()
    return True


def ensure_model_downloaded(
    model_path: Path,
    url: str,
    *,
    expected_sha256: str | None = None,
    expected_size: int | None = None,
    force_download: bool = False,
) -> Path:
    """Download a model atomically and verify it before replacing the target."""
    if not force_download and _model_file_is_valid(
        model_path, expected_sha256, expected_size
    ):
        logger.debug(f"Model already exists: {model_path}")
        return model_path

    model_path.parent.mkdir(parents=True, exist_ok=True)
    temp_file = model_path.with_suffix(model_path.suffix + ".download")
    if temp_file.exists():
        temp_file.unlink()

    logger.info(f"Downloading model from {url}")
    try:
        response = requests.get(url, stream=True, timeout=300)
        response.raise_for_status()
        total_size = int(response.headers.get("content-length", 0))
        with temp_file.open("wb") as model_file:
            with tqdm(
                total=total_size or None,
                unit="B",
                unit_scale=True,
                desc=f"Downloading {model_path.name}",
            ) as progress_bar:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        model_file.write(chunk)
                        progress_bar.update(len(chunk))

        if not _model_file_is_valid(temp_file, expected_sha256, expected_size):
            actual_size = temp_file.stat().st_size
            actual_sha256 = _stream_sha256(temp_file)
            raise RuntimeError(
                f"Downloaded {model_path.name} failed verification "
                f"(size={actual_size}, sha256={actual_sha256})"
            )

        temp_file.replace(model_path)
        logger.success(f"Model ready: {model_path}")
        return model_path
    except Exception:
        if temp_file.exists():
            temp_file.unlink()
        raise


def generate_sha256_hash(file_path: Path) -> str:
    return _stream_sha256(file_path)


def download_detector_weights(force_download: bool = False):
    ## 1. check if model exists and if we need to download
    if not WATER_MARK_DETECT_YOLO_WEIGHTS.exists() or force_download:
        logger.debug(f"Downloading weights from {DETECTOR_URL}")
        WATER_MARK_DETECT_YOLO_WEIGHTS.parent.mkdir(parents=True, exist_ok=True)
        temp_file = WATER_MARK_DETECT_YOLO_WEIGHTS.with_suffix(".tmp")

        try:
            response = requests.get(DETECTOR_URL, stream=True, timeout=300)
            response.raise_for_status()
            total_size = int(response.headers.get("content-length", 0))
            with open(temp_file, "wb") as f:
                with tqdm(
                    total=total_size, unit="B", unit_scale=True, desc="Downloading"
                ) as pbar:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            pbar.update(len(chunk))
            if WATER_MARK_DETECT_YOLO_WEIGHTS.exists():
                WATER_MARK_DETECT_YOLO_WEIGHTS.unlink()
            temp_file.rename(WATER_MARK_DETECT_YOLO_WEIGHTS)

            logger.success(f"✓ Weights downloaded: {WATER_MARK_DETECT_YOLO_WEIGHTS}")
            new_hash = generate_sha256_hash(WATER_MARK_DETECT_YOLO_WEIGHTS)
            WATER_MARK_DETECT_YOLO_WEIGHTS_HASH_JSON.parent.mkdir(
                parents=True, exist_ok=True
            )
            with WATER_MARK_DETECT_YOLO_WEIGHTS_HASH_JSON.open("w") as f:
                json.dump({"sha256": new_hash}, f)
            logger.debug(f"Hash updated: {new_hash[:8]}...")
            return

        except requests.exceptions.RequestException as e:
            if temp_file.exists():
                temp_file.unlink()
            raise RuntimeError(f"Download failed: {e}")

    ## 2. check the local hash, if it exits, compare it with the remote one(with timeout)
    ## if not, generate it then compare.
    local_sha256_hash = None
    # WATER_MARK_DETECT_YOLO_WEIGHTS_HASH_JSON
    if not WATER_MARK_DETECT_YOLO_WEIGHTS_HASH_JSON.exists():
        pass
    else:
        # if it has not hash,
        with WATER_MARK_DETECT_YOLO_WEIGHTS_HASH_JSON.open("r") as f:
            hash_data = json.load(f)
            local_sha256_hash = hash_data.get("sha256", None)

    if local_sha256_hash is None:
        # generate the hash and update the config
        logger.info(f"Generating sha256 hash for {WATER_MARK_DETECT_YOLO_WEIGHTS}")
        local_sha256_hash = generate_sha256_hash(WATER_MARK_DETECT_YOLO_WEIGHTS)
        WATER_MARK_DETECT_YOLO_WEIGHTS_HASH_JSON.parent.mkdir(
            parents=True, exist_ok=True
        )
        with WATER_MARK_DETECT_YOLO_WEIGHTS_HASH_JSON.open("w") as f:
            json.dump({"sha256": local_sha256_hash}, f)

    check_updates = os.environ.get("SORAWM_CHECK_MODEL_UPDATES", "0").strip().lower()
    if check_updates in {"0", "false", "off", "no"}:
        logger.debug("Skipping remote detector update check")
        return

    remote_sha256_hash = None
    try:
        response = requests.get(REMOTE_MODEL_VERSION_URL, timeout=10)
        response.raise_for_status()
        remote_sha256_hash = response.json().get("sha256", None)
    except requests.exceptions.RequestException as e:
        logger.error(f"Failed to get remote sha256 hash: {e}")
        remote_sha256_hash = None

    ## 3. after the compare, if there is a new version, download it and replace the local and
    ## update the hash
    logger.debug(f"Local hash: {local_sha256_hash}, Remote hash: {remote_sha256_hash}")
    if remote_sha256_hash is None:
        pass
    else:
        if local_sha256_hash != remote_sha256_hash:
            logger.info("Hash mismatch detected, updating model...")
            download_detector_weights(force_download=True)
        else:
            logger.debug("Model is up-to-date")
