# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
import os
from typing import Sequence

import cv2
import numpy as np
import torch

from sorawm.iopaint.helper import (
    ceil_modulo,
    download_model,
    get_cache_path_by_url,
    load_jit_model,
    norm_img,
)
from sorawm.iopaint.schema import InpaintRequest

from ...configs import LAMA_CLEAN_WEIGHTS
from .base import InpaintModel

LAMA_MODEL_URL = os.environ.get(
    "LAMA_MODEL_URL",
    "https://github.com/Sanster/models/releases/download/add_big_lama/big-lama.pt",
)
LAMA_MODEL_MD5 = os.environ.get("LAMA_MODEL_MD5", "e3aa4aaa15225a33ec84f9f4bc47e500")

ANIME_LAMA_MODEL_URL = os.environ.get(
    "ANIME_LAMA_MODEL_URL",
    "https://github.com/Sanster/models/releases/download/AnimeMangaInpainting/anime-manga-big-lama.pt",
)
ANIME_LAMA_MODEL_MD5 = os.environ.get(
    "ANIME_LAMA_MODEL_MD5", "29f284f36a0a510bcacf39ecf4c4d54f"
)


class LaMa(InpaintModel):
    name = "lama"
    pad_mod = 8
    is_erase_model = True

    @staticmethod
    def download():
        download_model(LAMA_MODEL_URL, LAMA_MODEL_MD5)

    def init_model(self, device, **kwargs):
        self.model = load_jit_model(LAMA_MODEL_URL, device, LAMA_MODEL_MD5).eval()

    @staticmethod
    def is_downloaded() -> bool:
        return os.path.exists(get_cache_path_by_url(LAMA_MODEL_URL))

    def forward(self, image, mask, config: InpaintRequest):
        """Input image and output image have same size
        image: [H, W, C] RGB
        mask: [H, W]
        return: BGR IMAGE
        """
        image = norm_img(image)
        mask = norm_img(mask)

        mask = (mask > 0) * 1
        image = torch.from_numpy(image).unsqueeze(0).to(self.device)
        mask = torch.from_numpy(mask).unsqueeze(0).to(self.device)

        inpainted_image = self.model(image, mask)

        cur_res = inpainted_image[0].permute(1, 2, 0).detach().cpu().numpy()
        cur_res = np.clip(cur_res * 255, 0, 255).astype("uint8")
        cur_res = cv2.cvtColor(cur_res, cv2.COLOR_RGB2BGR)
        return cur_res

    @torch.inference_mode()
    def forward_batch(
        self,
        images: Sequence[np.ndarray],
        masks: Sequence[np.ndarray],
    ) -> list[np.ndarray]:
        """Run differently sized LaMa crops together in one FP32 CUDA batch."""
        if len(images) != len(masks):
            raise ValueError("images and masks must contain the same number of items")
        if not images:
            return []

        original_sizes = [image.shape[:2] for image in images]
        # Bucket CUDA batches into a small set of shapes. This lets cuDNN reuse
        # its optimized execution plans as the detected box moves by a few
        # pixels between frames.
        batch_pad_mod = (
            32 if self.device.type == "cuda" and len(images) > 1 else self.pad_mod
        )
        target_height = max(
            ceil_modulo(height, batch_pad_mod) for height, _ in original_sizes
        )
        target_width = max(
            ceil_modulo(width, batch_pad_mod) for _, width in original_sizes
        )

        def pad_to_batch_shape(array: np.ndarray) -> np.ndarray:
            if array.ndim == 2:
                array = array[:, :, np.newaxis]
            height, width = array.shape[:2]
            return np.pad(
                array,
                ((0, target_height - height), (0, target_width - width), (0, 0)),
                mode="symmetric",
            )

        image_batch = np.stack(
            [norm_img(pad_to_batch_shape(image)) for image in images]
        )
        mask_batch = np.stack(
            [(norm_img(pad_to_batch_shape(mask)) > 0) * 1 for mask in masks]
        )

        image_tensor = torch.from_numpy(image_batch).to(self.device)
        mask_tensor = torch.from_numpy(mask_batch).to(self.device)
        inpainted_batch = self.model(image_tensor, mask_tensor).detach().cpu().numpy()

        results = []
        for index, (height, width) in enumerate(original_sizes):
            result = np.transpose(inpainted_batch[index, :, :height, :width], (1, 2, 0))
            result = np.clip(result * 255, 0, 255).astype("uint8")
            results.append(cv2.cvtColor(result, cv2.COLOR_RGB2BGR))
        return results


class AnimeLaMa(LaMa):
    name = "anime-lama"

    @staticmethod
    def download():
        download_model(ANIME_LAMA_MODEL_URL, ANIME_LAMA_MODEL_MD5)

    def init_model(self, device, **kwargs):
        # self.model = load_jit_model(
        #     ANIME_LAMA_MODEL_URL, device, ANIME_LAMA_MODEL_MD5
        # ).eval()
        self.model = torch.jit.load(LAMA_CLEAN_WEIGHTS, map_location="cpu").to(device)

    @staticmethod
    def is_downloaded() -> bool:
        return os.path.exists(get_cache_path_by_url(ANIME_LAMA_MODEL_URL))
