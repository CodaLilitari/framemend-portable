import hashlib
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch

from framemend.utils.download_utils import (
    ModelPreparationCancelled,
    ensure_model_downloaded,
)
from framemend.watermark_cleaner import WaterMarkCleaner


class _ConstantModel(torch.nn.Module):
    def __init__(self, value: float = 0.75):
        super().__init__()
        self.value = value
        self.calls = 0

    def forward(self, images, masks):
        self.calls += 1
        return torch.full_like(images, self.value)


class LaMaCleanerTests(unittest.TestCase):
    def test_masked_pixels_are_replaced_and_unmasked_pixels_are_exact(self):
        model = _ConstantModel()
        cleaner = WaterMarkCleaner(
            model=model,
            device=torch.device("cpu"),
            batch_size=2,
        )
        image = np.arange(64 * 96 * 3, dtype=np.uint8).reshape(64, 96, 3)
        mask = np.zeros((64, 96), dtype=np.uint8)
        mask[13:39, 21:73] = 255

        result = cleaner.clean(image, mask)

        self.assertTrue(np.array_equal(result[mask == 0], image[mask == 0]))
        self.assertTrue(np.all(result[mask == 255] == 191))
        self.assertEqual(model.calls, 1)

    def test_empty_masks_do_not_run_the_model(self):
        model = _ConstantModel()
        cleaner = WaterMarkCleaner(
            model=model,
            device=torch.device("cpu"),
            batch_size=2,
        )
        images = [
            np.full((32, 48, 3), 17, dtype=np.uint8),
            np.full((32, 48, 3), 29, dtype=np.uint8),
        ]
        masks = [np.zeros((32, 48), dtype=np.uint8) for _ in images]

        results = cleaner.clean_batch(images, masks)

        self.assertEqual(model.calls, 0)
        for source, result in zip(images, results):
            self.assertTrue(np.array_equal(source, result))

    def test_edge_crop_keeps_frame_shape(self):
        model = _ConstantModel(0.5)
        cleaner = WaterMarkCleaner(
            model=model,
            device=torch.device("cpu"),
            batch_size=1,
        )
        image = np.full((900, 1200, 3), 23, dtype=np.uint8)
        mask = np.zeros((900, 1200), dtype=np.uint8)
        mask[:35, :61] = 255

        result = cleaner.clean(image, mask)

        self.assertEqual(result.shape, image.shape)
        self.assertTrue(np.array_equal(result[mask == 0], image[mask == 0]))
        self.assertTrue(np.all(result[mask == 255] == 127))

    def test_first_use_download_receives_cancel_event(self):
        cancel = threading.Event()
        with (
            patch(
                "framemend.watermark_cleaner.ensure_model_downloaded",
                side_effect=ModelPreparationCancelled(
                    "Model preparation was cancelled"
                ),
            ) as download,
            self.assertRaises(ModelPreparationCancelled),
        ):
            WaterMarkCleaner(
                checkpoint_path=Path("missing-lama.pt"),
                device=torch.device("cpu"),
                batch_size=1,
                cancel_event=cancel,
            )

        self.assertIs(download.call_args.kwargs["cancel_event"], cancel)


class VerifiedDownloadTests(unittest.TestCase):
    def test_valid_existing_artifact_does_not_use_network(self):
        payload = b"verified-model-payload"
        expected_hash = hashlib.sha256(payload).hexdigest()
        with tempfile.TemporaryDirectory() as temp_dir:
            model_path = Path(temp_dir) / "model.pt"
            model_path.write_bytes(payload)

            with patch(
                "framemend.utils.download_utils.requests.get"
            ) as request_get:
                result = ensure_model_downloaded(
                    model_path,
                    "https://example.invalid/model.pt",
                    expected_sha256=expected_hash,
                    expected_size=len(payload),
                )

            self.assertEqual(result, model_path)
            request_get.assert_not_called()

    def test_streamed_download_cancellation_removes_partial_file(self):
        cancel = threading.Event()

        class CancellingResponse:
            def __init__(self):
                self.headers = {"content-length": "12"}

            @staticmethod
            def raise_for_status():
                return None

            @staticmethod
            def iter_content(*, chunk_size):
                self.assertEqual(chunk_size, 1024 * 1024)
                yield b"first-"
                cancel.set()
                yield b"second"

        with tempfile.TemporaryDirectory() as temp_dir:
            model_path = Path(temp_dir) / "model.pt"
            partial_path = model_path.with_suffix(".pt.download")
            with (
                patch(
                    "framemend.utils.download_utils.requests.get",
                    return_value=CancellingResponse(),
                ),
                self.assertRaisesRegex(
                    ModelPreparationCancelled,
                    "cancelled",
                ),
            ):
                ensure_model_downloaded(
                    model_path,
                    "https://example.invalid/model.pt",
                    cancel_event=cancel,
                )

            self.assertFalse(model_path.exists())
            self.assertFalse(partial_path.exists())


if __name__ == "__main__":
    unittest.main()
