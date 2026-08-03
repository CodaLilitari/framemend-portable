"""Focused LaMa cleaner used by the Sora video pipeline.

This module intentionally avoids importing IOPaint's complete model registry.
That registry eagerly imports diffusion, notebook, and server dependencies that
are unrelated to watermark removal and make a Windows portable runtime much
larger.
"""

# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
import threading
from collections.abc import Sequence
from pathlib import Path

import cv2
import numpy as np
import torch
from loguru import logger

from framemend.configs import (
    LAMA_CLEAN_WEIGHTS,
    LAMA_CLEAN_WEIGHTS_REMOTE_URL,
    LAMA_CLEAN_WEIGHTS_SHA256,
    LAMA_CLEAN_WEIGHTS_SIZE,
)
from framemend.utils.devices_utils import get_device, get_inpaint_batch_size
from framemend.utils.download_utils import (
    ensure_model_downloaded,
    raise_if_model_preparation_cancelled,
)


def _ceil_modulo(value: int, modulo: int) -> int:
    return value if value % modulo == 0 else (value // modulo + 1) * modulo


def _boxes_from_mask(mask: np.ndarray) -> list[np.ndarray]:
    height, width = mask.shape[:2]
    _, threshold = cv2.threshold(mask, 127, 255, 0)
    contours, _ = cv2.findContours(
        threshold, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    boxes = []
    for contour in contours:
        x, y, box_width, box_height = cv2.boundingRect(contour)
        box = np.array([x, y, x + box_width, y + box_height], dtype=int)
        box[::2] = np.clip(box[::2], 0, width)
        box[1::2] = np.clip(box[1::2], 0, height)
        boxes.append(box)
    return boxes


class WaterMarkCleaner:
    """Load only Big LaMa and batch its bounded watermark crops."""

    crop_trigger_size = 800
    crop_margin = 128
    pad_modulo = 8

    def __init__(
        self,
        *,
        checkpoint_path: Path = LAMA_CLEAN_WEIGHTS,
        model: torch.nn.Module | None = None,
        device: torch.device | None = None,
        batch_size: int | None = None,
        cancel_event: threading.Event | None = None,
    ):
        raise_if_model_preparation_cancelled(cancel_event)
        self.device = device or get_device()
        self.batch_size = batch_size or get_inpaint_batch_size(self.device)
        self.checkpoint_path = checkpoint_path

        if model is None:
            ensure_model_downloaded(
                checkpoint_path,
                LAMA_CLEAN_WEIGHTS_REMOTE_URL,
                expected_sha256=LAMA_CLEAN_WEIGHTS_SHA256,
                expected_size=LAMA_CLEAN_WEIGHTS_SIZE,
                cancel_event=cancel_event,
            )
            raise_if_model_preparation_cancelled(cancel_event)
            logger.info("Loading LaMa from: {}", checkpoint_path)
            model = torch.jit.load(checkpoint_path, map_location="cpu")

        raise_if_model_preparation_cancelled(cancel_event)
        self.model = model.eval().to(self.device)
        raise_if_model_preparation_cancelled(cancel_event)
        logger.info(
            "Watermark cleaner ready: model=lama, device={}, batch={}, precision=FP32",
            self.device,
            self.batch_size,
        )

    def clean(self, input_image: np.ndarray, watermark_mask: np.ndarray) -> np.ndarray:
        return self.clean_batch([input_image], [watermark_mask])[0]

    def close(self) -> None:
        """Release the LaMa model before another large CUDA phase."""
        self.model = None

    def clean_batch(
        self,
        input_images: Sequence[np.ndarray],
        watermark_masks: Sequence[np.ndarray],
    ) -> list[np.ndarray]:
        if len(input_images) != len(watermark_masks):
            raise ValueError(
                "input_images and watermark_masks must contain the same number of items"
            )
        if not input_images:
            return []

        results = [image.copy() for image in input_images]
        tasks: list[tuple[int, list[int], np.ndarray, np.ndarray]] = []

        for frame_index, (image, mask) in enumerate(
            zip(input_images, watermark_masks)
        ):
            if not np.any(mask > 127):
                continue

            if max(image.shape) > self.crop_trigger_size:
                for box in _boxes_from_mask(mask):
                    crop_image, crop_mask, crop_box = self._crop_box(
                        image, mask, box
                    )
                    tasks.append((frame_index, crop_box, crop_image, crop_mask))
            else:
                height, width = image.shape[:2]
                tasks.append((frame_index, [0, 0, width, height], image, mask))

        for start in range(0, len(tasks), self.batch_size):
            batch = tasks[start : start + self.batch_size]
            batch_results = self._forward_batch(
                [task[2] for task in batch],
                [task[3] for task in batch],
            )

            for task, inpaint_result in zip(batch, batch_results):
                frame_index, (left, top, right, bottom), crop_image, crop_mask = task
                blend_mask = crop_mask
                if blend_mask.ndim == 2:
                    blend_mask = blend_mask[:, :, np.newaxis]
                alpha = blend_mask.astype(np.float32) / 255.0
                blended = (
                    inpaint_result.astype(np.float32) * alpha
                    + crop_image.astype(np.float32) * (1.0 - alpha)
                ).astype(np.uint8)
                results[frame_index][top:bottom, left:right, :] = blended

        return results

    def _crop_box(
        self,
        image: np.ndarray,
        mask: np.ndarray,
        box: Sequence[int],
    ) -> tuple[np.ndarray, np.ndarray, list[int]]:
        box_height = int(box[3] - box[1])
        box_width = int(box[2] - box[0])
        center_x = int((box[0] + box[2]) // 2)
        center_y = int((box[1] + box[3]) // 2)
        image_height, image_width = image.shape[:2]

        crop_width = box_width + self.crop_margin * 2
        crop_height = box_height + self.crop_margin * 2
        raw_left = center_x - crop_width // 2
        raw_right = center_x + crop_width // 2
        raw_top = center_y - crop_height // 2
        raw_bottom = center_y + crop_height // 2

        left = max(raw_left, 0)
        right = min(raw_right, image_width)
        top = max(raw_top, 0)
        bottom = min(raw_bottom, image_height)

        if raw_left < 0:
            right += abs(raw_left)
        if raw_right > image_width:
            left -= raw_right - image_width
        if raw_top < 0:
            bottom += abs(raw_top)
        if raw_bottom > image_height:
            top -= raw_bottom - image_height

        left = max(left, 0)
        right = min(right, image_width)
        top = max(top, 0)
        bottom = min(bottom, image_height)

        return (
            image[top:bottom, left:right, :],
            mask[top:bottom, left:right],
            [left, top, right, bottom],
        )

    @torch.inference_mode()
    def _forward_batch(
        self,
        images: Sequence[np.ndarray],
        masks: Sequence[np.ndarray],
    ) -> list[np.ndarray]:
        original_sizes = [image.shape[:2] for image in images]
        batch_modulo = (
            32
            if self.device.type == "cuda" and len(images) > 1
            else self.pad_modulo
        )
        target_height = max(
            _ceil_modulo(height, batch_modulo) for height, _ in original_sizes
        )
        target_width = max(
            _ceil_modulo(width, batch_modulo) for _, width in original_sizes
        )

        def pad(array: np.ndarray) -> np.ndarray:
            if array.ndim == 2:
                array = array[:, :, np.newaxis]
            height, width = array.shape[:2]
            return np.pad(
                array,
                ((0, target_height - height), (0, target_width - width), (0, 0)),
                mode="symmetric",
            )

        image_batch = np.stack(
            [
                np.transpose(pad(image).astype(np.float32) / 255.0, (2, 0, 1))
                for image in images
            ]
        )
        mask_batch = np.stack(
            [
                (
                    np.transpose(pad(mask).astype(np.float32) / 255.0, (2, 0, 1))
                    > 0
                ).astype(np.float32)
                for mask in masks
            ]
        )

        image_tensor = torch.from_numpy(image_batch).to(self.device)
        mask_tensor = torch.from_numpy(mask_batch).to(self.device)
        output = self.model(image_tensor, mask_tensor)
        output_batch = output.detach().float().cpu().numpy()

        results = []
        for index, (height, width) in enumerate(original_sizes):
            result = np.transpose(
                output_batch[index, :, :height, :width], (1, 2, 0)
            )
            results.append(np.clip(result * 255.0, 0, 255).astype(np.uint8))
        return results
