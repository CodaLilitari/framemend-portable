# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
import threading
from collections.abc import Sequence

import numpy as np
from loguru import logger

from framemend.configs import WATER_MARK_DETECT_YOLO_WEIGHTS
from framemend.utils.devices_utils import get_detection_batch_size, get_device
from framemend.utils.download_utils import (
    download_detector_weights,
    raise_if_model_preparation_cancelled,
)
from ultralytics import YOLO


class FrameMendWatermarkDetector:
    """Detect the Sora watermark region while retaining subpixel coordinates."""

    def __init__(
        self,
        *,
        cancel_event: threading.Event | None = None,
    ) -> None:
        raise_if_model_preparation_cancelled(cancel_event)
        download_detector_weights(cancel_event=cancel_event)
        raise_if_model_preparation_cancelled(cancel_event)
        self.device = get_device()
        self.batch_size = get_detection_batch_size(self.device)
        self.use_half = self.device.type == "cuda"
        self.image_size = 640

        raise_if_model_preparation_cancelled(cancel_event)
        logger.debug("Begin to load YOLO watermark detection model.")
        self.model = YOLO(WATER_MARK_DETECT_YOLO_WEIGHTS)
        raise_if_model_preparation_cancelled(cancel_event)
        self.model.to(str(self.device))
        raise_if_model_preparation_cancelled(cancel_event)
        self.model.eval()
        logger.info(
            "YOLO detector ready: device={}, batch={}, precision={}",
            self.device,
            self.batch_size,
            "FP16" if self.use_half else "FP32",
        )

    @staticmethod
    def _parse_result(result):
        if len(result.boxes) == 0:
            return {
                "detected": False,
                "bbox": None,
                "confidence": None,
                "center": None,
            }

        box = result.boxes[0]
        xyxy = box.xyxy[0].cpu().numpy()
        x1, y1, x2, y2 = (
            float(xyxy[0]),
            float(xyxy[1]),
            float(xyxy[2]),
            float(xyxy[3]),
        )
        confidence = float(box.conf[0].cpu().numpy())
        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2

        return {
            "detected": True,
            "bbox": (x1, y1, x2, y2),
            "confidence": confidence,
            "center": (int(center_x), int(center_y)),
        }

    def detect_batch(
        self,
        input_images: Sequence[np.ndarray],
    ) -> list[dict[str, object]]:
        if not input_images:
            return []

        results = self.model.predict(
            source=list(input_images),
            device=0 if self.device.type == "cuda" else str(self.device),
            half=self.use_half,
            imgsz=self.image_size,
            max_det=1,
            batch=self.batch_size,
            verbose=False,
        )
        return [self._parse_result(result) for result in results]

    def detect(self, input_image: np.ndarray) -> dict[str, object]:
        return self.detect_batch([input_image])[0]

    def close(self) -> None:
        """Release the detector model before another large CUDA phase."""
        self.model = None
