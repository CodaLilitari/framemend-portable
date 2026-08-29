import threading
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import torch
import torch.nn.functional as functional

from framemend.cleaner.e2fgvi_hq_cleaner import (
    E2FGVIHQCleaner,
    E2FGVIHQConfig,
)
from framemend.models.model.modules.feat_prop import modulated_deform_conv2d
from framemend.utils.download_utils import ModelPreparationCancelled


class ConstantRedModel(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.calls = 0

    def forward(self, inputs, local_count):
        self.calls += 1
        output = torch.full_like(inputs[0], -1)
        output[:, 0] = 1
        return output, None


def make_cleaner(**overrides):
    settings = {
        "clip_length": 4,
        "overlap_frames": 2,
        "neighbor_stride": 1,
        "reference_stride": 2,
        "max_reference_frames": 0,
        "roi_margin": 0,
        "minimum_roi_size": 32,
        "max_padded_roi_pixels": 1_250_000,
        "mask_padding": 4,
        "use_bf16": False,
        "enable_torch_compile": False,
    }
    settings.update(overrides)
    model = ConstantRedModel()
    cleaner = E2FGVIHQCleaner(
        E2FGVIHQConfig(**settings),
        model=model,
        device=torch.device("cpu"),
    )
    return cleaner, model


class E2FGVIHQCleanerTests(unittest.TestCase):
    def test_first_use_download_receives_cancel_event(self):
        cancel = threading.Event()
        config = E2FGVIHQConfig(
            use_bf16=False,
            enable_torch_compile=False,
        )
        with (
            patch(
                "framemend.cleaner.e2fgvi_hq_cleaner.ensure_model_downloaded",
                side_effect=ModelPreparationCancelled(
                    "Model preparation was cancelled"
                ),
            ) as download,
            self.assertRaises(ModelPreparationCancelled),
        ):
            E2FGVIHQCleaner(
                config=config,
                checkpoint_path=Path("missing-e2fgvi.pth"),
                device=torch.device("cuda"),
                cancel_event=cancel,
            )

        self.assertIs(download.call_args.kwargs["cancel_event"], cancel)

    def test_iter_clean_emits_every_frame_once_and_preserves_unmasked_pixels(self):
        cleaner, _ = make_cleaner()
        frames = [np.full((40, 40, 3), index, np.uint8) for index in range(10)]
        masks = []
        for _ in frames:
            mask = np.zeros((40, 40), np.uint8)
            mask[18:22, 18:22] = 255
            masks.append(mask)

        outputs = list(cleaner.iter_clean(zip(frames, masks)))

        self.assertEqual(len(outputs), len(frames))
        for output, original, mask in zip(outputs, frames, masks):
            self.assertEqual(output.shape, original.shape)
            self.assertEqual(output.dtype, np.uint8)
            self.assertTrue(np.array_equal(output[mask == 0], original[mask == 0]))
            expected_red = np.array([0, 0, 255], np.uint8)
            self.assertTrue(np.all(output[mask > 0] == expected_red))

    def test_iter_clean_never_builds_a_clip_across_segment_boundaries(self):
        cleaner, _ = make_cleaner(clip_length=4, overlap_frames=2)
        frames = [np.full((40, 40, 3), index, np.uint8) for index in range(10)]
        masks = []
        for _ in frames:
            mask = np.zeros((40, 40), np.uint8)
            mask[18:22, 18:22] = 255
            masks.append(mask)

        observed_clips = []
        original_clean_clip = cleaner.clean_clip

        def recording_clean_clip(clip_frames, clip_masks):
            observed_clips.append([int(frame[0, 0, 0]) for frame in clip_frames])
            return original_clean_clip(clip_frames, clip_masks)

        cleaner.clean_clip = recording_clean_clip
        outputs = list(
            cleaner.iter_clean(
                zip(frames, masks),
                segment_boundaries=[0, 5, 10],
            )
        )

        self.assertEqual(len(outputs), len(frames))
        self.assertTrue(observed_clips)
        for clip in observed_clips:
            self.assertTrue(all(index < 5 for index in clip) or all(index >= 5 for index in clip))

    def test_empty_clip_is_copied_without_running_the_model(self):
        cleaner, model = make_cleaner()
        frames = [np.full((32, 32, 3), 17, np.uint8) for _ in range(3)]
        masks = [np.zeros((32, 32), np.uint8) for _ in frames]

        outputs = cleaner.clean_clip(frames, masks)

        self.assertEqual(model.calls, 0)
        self.assertTrue(
            all(
                np.array_equal(output, frame)
                for output, frame in zip(outputs, frames)
            )
        )

    def test_stable_roi_covers_motion_and_clamps_to_frame_edges(self):
        cleaner, _ = make_cleaner(roi_margin=5)
        first = np.zeros((50, 60), np.uint8)
        second = np.zeros_like(first)
        first[0:4, 0:6] = 255
        second[44:50, 52:60] = 255

        self.assertEqual(
            cleaner._stable_roi([first, second], 60, 50),
            (0, 0, 60, 50),
        )

    def test_corner_jumps_use_separate_bounded_location_groups(self):
        cleaner, _ = make_cleaner(roi_margin=8)
        masks = []
        positions = [
            (8, 8),
            (8, 8),
            (372, 8),
            (372, 8),
            (8, 372),
            (8, 372),
            (372, 372),
            (372, 372),
        ]
        for left, top in positions:
            mask = np.zeros((400, 400), np.uint8)
            mask[top : top + 20, left : left + 20] = 255
            masks.append(mask)

        groups = cleaner._mask_location_groups(masks, 400, 400)

        self.assertEqual(
            [set(group) for group in groups],
            [{0, 1}, {2, 3}, {4, 5}, {6, 7}],
        )
        for group in groups:
            roi = cleaner._stable_roi([masks[index] for index in group], 400, 400)
            self.assertLessEqual(
                cleaner._padded_roi_area(roi),
                cleaner.config.max_padded_roi_pixels,
            )

    def test_same_corner_jitter_stays_in_one_location_group(self):
        cleaner, _ = make_cleaner(roi_margin=8)
        masks = []
        for offset in (0, 3, 7, 2):
            mask = np.zeros((400, 400), np.uint8)
            mask[20 + offset : 40 + offset, 24:50] = 255
            masks.append(mask)

        self.assertEqual(
            cleaner._mask_location_groups(masks, 400, 400),
            [[0, 1, 2, 3]],
        )

    def test_oversized_single_region_fails_before_model_inference(self):
        cleaner, model = make_cleaner(
            roi_margin=0,
            max_padded_roi_pixels=60 * 108,
        )
        frame = np.zeros((240, 240, 3), np.uint8)
        mask = np.zeros((240, 240), np.uint8)
        mask[10:230, 10:230] = 255

        with self.assertRaisesRegex(RuntimeError, "crop limit"):
            cleaner.clean_clip([frame], [mask])

        self.assertEqual(model.calls, 0)

    def test_padded_roi_area_matches_model_alignment(self):
        self.assertEqual(
            E2FGVIHQCleaner._padded_roi_area((0, 0, 109, 61)),
            120 * 216,
        )

    def test_minimum_roi_size_is_preserved_at_an_edge(self):
        cleaner, _ = make_cleaner(roi_margin=0, minimum_roi_size=32)
        mask = np.zeros((50, 60), np.uint8)
        mask[0:2, 0:2] = 255

        self.assertEqual(cleaner._stable_roi([mask], 60, 50), (0, 0, 32, 32))

    def test_mirror_padding_reaches_requested_shape_for_small_inputs(self):
        tensor = torch.arange(1 * 2 * 3 * 8 * 9).reshape(1, 2, 3, 8, 9)

        padded = E2FGVIHQCleaner._mirror_pad(tensor, 20, 25)

        self.assertEqual(padded.shape, (1, 2, 3, 28, 34))

    def test_torchvision_deformable_convolution_matches_regular_convolution(self):
        torch.manual_seed(7)
        inputs = torch.randn(2, 4, 8, 9)
        weights = torch.randn(3, 4, 3, 3)
        bias = torch.randn(3)
        offsets = torch.zeros(2, 18, 8, 9)
        mask = torch.ones(2, 9, 8, 9)

        actual = modulated_deform_conv2d(
            inputs,
            offsets,
            mask,
            weights,
            bias,
            padding=1,
        )
        expected = functional.conv2d(inputs, weights, bias, padding=1)

        self.assertTrue(
            torch.allclose(actual, expected, atol=1e-5, rtol=1e-5)
        )

    def test_fp32_restore_reloads_unrounded_checkpoint_weights(self):
        class TinyModel(torch.nn.Module):
            def __init__(self):
                super().__init__()
                self.weight = torch.nn.Parameter(
                    torch.tensor([1.001], dtype=torch.float32)
                )

        cleaner, _ = make_cleaner()
        original = torch.tensor([1.001], dtype=torch.float32)
        with TemporaryDirectory() as temp_dir:
            checkpoint = Path(temp_dir) / "tiny.pth"
            torch.save({"state_dict": {"module.weight": original}}, checkpoint)
            cleaner._eager_model = TinyModel().to(dtype=torch.bfloat16)
            rounded = cleaner._eager_model.weight.detach().float().clone()
            cleaner._checkpoint_path = checkpoint
            cleaner.use_bf16 = True

            cleaner._restore_fp32_model()

        restored = cleaner._eager_model.weight.detach()
        self.assertEqual(restored.dtype, torch.float32)
        self.assertTrue(torch.equal(restored, original))
        self.assertFalse(torch.equal(restored, rounded))


if __name__ == "__main__":
    unittest.main()
