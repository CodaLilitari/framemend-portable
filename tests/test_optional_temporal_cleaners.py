import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np
import torch

from framemend.cleaner import optional_runtime
from framemend.cleaner.diffueraser_cleaner import (
    DiffuEraserCleaner,
    DiffuEraserConfig,
)
from framemend.cleaner.optional_temporal import OptionalBackendError
from framemend.cleaner.propainter_cleaner import (
    ProPainterCleaner,
    ProPainterConfig,
)


class FakeTemporalRunner:
    def __init__(self, fill_value: int = 211):
        self.fill_value = fill_value
        self.calls: list[list[int]] = []
        self.mask_shapes: list[list[tuple[int, int]]] = []
        self.closed = False

    @property
    def runtime_summary(self) -> str:
        return "injected fake runtime"

    def clean_clip(self, frames_bgr, masks):
        self.calls.append([int(frame[0, 0, 0]) for frame in frames_bgr])
        self.mask_shapes.append([mask.shape for mask in masks])
        return [
            np.full_like(frame, self.fill_value)
            for frame in frames_bgr
        ]

    def close(self) -> None:
        self.closed = True


class SequencedTemporalRunner(FakeTemporalRunner):
    def __init__(self, fill_values: list[int]):
        super().__init__()
        self.fill_values = fill_values

    def clean_clip(self, frames_bgr, masks):
        call_index = len(self.calls)
        self.calls.append([int(frame[0, 0, 0]) for frame in frames_bgr])
        self.mask_shapes.append([mask.shape for mask in masks])
        return [
            np.full_like(frame, self.fill_values[call_index])
            for frame in frames_bgr
        ]


def make_frame(index: int, *, size: int = 32) -> np.ndarray:
    frame = np.empty((size, size, 3), dtype=np.uint8)
    frame[..., 0] = index
    frame[..., 1] = np.arange(size, dtype=np.uint8)[None, :]
    frame[..., 2] = np.arange(size, dtype=np.uint8)[:, None]
    return frame


def make_mask(*, size: int = 32) -> np.ndarray:
    mask = np.zeros((size, size), dtype=np.uint8)
    mask[14:18, 13:19] = 255
    return mask


class OptionalTemporalCleanerTests(unittest.TestCase):
    def test_propainter_preserves_every_unmasked_source_pixel(self):
        runner = FakeTemporalRunner(fill_value=203)
        cleaner = ProPainterCleaner(
            ProPainterConfig(
                clip_length=4,
                overlap_frames=1,
                roi_margin=0,
                minimum_roi_size=8,
                max_roi_pixels=32 * 32,
            ),
            runner=runner,
            device=torch.device("cpu"),
        )
        frames = [make_frame(index) for index in range(3)]
        masks = [make_mask() for _ in frames]

        outputs = list(cleaner.iter_clean(zip(frames, masks)))

        self.assertEqual(len(outputs), len(frames))
        self.assertEqual(len(runner.calls), 1)
        for output, source, mask in zip(outputs, frames, masks):
            self.assertTrue(np.array_equal(output[mask == 0], source[mask == 0]))
            self.assertTrue(np.all(output[mask > 0] == 203))

    def test_explicit_segment_boundary_never_mixes_shots(self):
        runner = FakeTemporalRunner()
        cleaner = ProPainterCleaner(
            ProPainterConfig(
                clip_length=4,
                overlap_frames=1,
                roi_margin=0,
                minimum_roi_size=8,
                max_roi_pixels=32 * 32,
            ),
            runner=runner,
            device=torch.device("cpu"),
        )
        frames = [make_frame(index) for index in range(6)]
        masks = [make_mask() for _ in frames]

        outputs = list(
            cleaner.iter_clean(
                zip(frames, masks),
                segment_boundaries=[0, 3, 6],
            )
        )

        self.assertEqual(len(outputs), 6)
        self.assertEqual(len(runner.calls), 2)
        self.assertTrue(all(index < 3 for index in runner.calls[0]))
        self.assertTrue(all(index >= 3 for index in runner.calls[1]))

    def test_fitting_segment_keeps_configured_window_and_overlap(self):
        runner = FakeTemporalRunner()
        cleaner = ProPainterCleaner(
            ProPainterConfig(
                clip_length=4,
                overlap_frames=1,
                roi_margin=0,
                minimum_roi_size=8,
                max_roi_pixels=32 * 32,
            ),
            runner=runner,
            device=torch.device("cpu"),
        )
        frames = [make_frame(index) for index in range(7)]
        masks = [make_mask() for _ in frames]

        outputs = list(cleaner.iter_clean(zip(frames, masks)))

        self.assertEqual(len(outputs), 7)
        self.assertEqual(
            runner.calls,
            [
                [0, 1, 2, 3],
                [3, 4, 5, 6],
            ],
        )

    def test_oversized_motion_union_uses_adaptive_native_windows(self):
        runner = FakeTemporalRunner(fill_value=203)
        cleaner = ProPainterCleaner(
            ProPainterConfig(
                clip_length=4,
                overlap_frames=1,
                roi_margin=0,
                minimum_roi_size=8,
                max_roi_pixels=8 * 32,
                track_jump_fraction=1.0,
            ),
            runner=runner,
            device=torch.device("cpu"),
        )
        frames = []
        masks = []
        for index, left in enumerate((2, 10, 22, 34)):
            frame = np.zeros((32, 64, 3), dtype=np.uint8)
            frame[..., 0] = index
            frame[..., 1] = np.arange(64, dtype=np.uint8)[None, :]
            frame[..., 2] = np.arange(32, dtype=np.uint8)[:, None]
            mask = np.zeros((32, 64), dtype=np.uint8)
            mask[12:16, left : left + 4] = 255
            frames.append(frame)
            masks.append(mask)

        outputs = list(cleaner.iter_clean(zip(frames, masks)))

        self.assertEqual(len(outputs), 4)
        self.assertEqual(
            runner.calls,
            [
                [0, 1, 2, 2],
                [2, 3, 3, 3],
            ],
        )
        for shapes in runner.mask_shapes:
            self.assertTrue(
                all(
                    height * width <= cleaner.config.max_roi_pixels
                    for height, width in shapes
                )
            )
        for output, source, mask in zip(outputs, frames, masks):
            self.assertTrue(np.array_equal(output[mask == 0], source[mask == 0]))
            self.assertTrue(np.all(output[mask > 0] == 203))

    def test_adaptive_windows_reduce_overlap_and_blend_actual_overlap(self):
        runner = SequencedTemporalRunner([100, 200])
        cleaner = ProPainterCleaner(
            ProPainterConfig(
                clip_length=4,
                overlap_frames=2,
                roi_margin=0,
                minimum_roi_size=8,
                max_roi_pixels=8 * 24,
                track_jump_fraction=1.0,
            ),
            runner=runner,
            device=torch.device("cpu"),
        )
        frames = []
        masks = []
        for index, left in enumerate((2, 10, 18, 34, 34, 34)):
            frame = np.zeros((32, 64, 3), dtype=np.uint8)
            frame[..., 0] = index
            mask = np.zeros((32, 64), dtype=np.uint8)
            mask[12:16, left : left + 4] = 255
            frames.append(frame)
            masks.append(mask)

        outputs = list(cleaner.iter_clean(zip(frames, masks)))

        self.assertEqual(len(outputs), len(frames))
        self.assertEqual(
            runner.calls,
            [
                [0, 1, 2, 2],
                [2, 3, 4, 5],
            ],
        )
        expected_mask_values = [100, 100, 150, 200, 200, 200]
        for output, mask, expected in zip(
            outputs,
            masks,
            expected_mask_values,
        ):
            self.assertTrue(np.all(output[mask > 0] == expected))

    def test_adaptive_singleton_windows_always_advance(self):
        runner = FakeTemporalRunner(fill_value=203)
        cleaner = ProPainterCleaner(
            ProPainterConfig(
                clip_length=4,
                overlap_frames=2,
                roi_margin=0,
                minimum_roi_size=8,
                max_roi_pixels=8 * 24,
                track_jump_fraction=1.0,
            ),
            runner=runner,
            device=torch.device("cpu"),
        )
        frames = []
        masks = []
        for index, left in enumerate((2, 34, 2, 34)):
            frame = np.zeros((32, 64, 3), dtype=np.uint8)
            frame[..., 0] = index
            mask = np.zeros((32, 64), dtype=np.uint8)
            mask[12:16, left : left + 4] = 255
            frames.append(frame)
            masks.append(mask)

        outputs = list(cleaner.iter_clean(zip(frames, masks)))

        self.assertEqual(len(outputs), len(frames))
        self.assertEqual(
            runner.calls,
            [
                [0, 0, 0, 0],
                [1, 1, 1, 1],
                [2, 2, 2, 2],
                [3, 3, 3, 3],
            ],
        )

    def test_later_singleton_overflow_fails_before_any_inference(self):
        runner = FakeTemporalRunner()
        cleaner = ProPainterCleaner(
            ProPainterConfig(
                clip_length=4,
                overlap_frames=1,
                roi_margin=0,
                minimum_roi_size=8,
                max_roi_pixels=64 * 64,
                track_jump_fraction=1.0,
            ),
            runner=runner,
            device=torch.device("cpu"),
        )
        frames = [make_frame(index, size=80) for index in range(3)]
        masks = [make_mask(size=80), np.full((80, 80), 255, dtype=np.uint8)]
        masks.append(make_mask(size=80))

        with self.assertRaisesRegex(
            OptionalBackendError,
            r"source frame 2.*will not silently downscale",
        ):
            list(cleaner.iter_clean(zip(frames, masks)))

        self.assertEqual(runner.calls, [])

    def test_runtime_factory_is_injected_without_loading_models(self):
        calls = []
        runners = []

        def runtime_factory(backend, **kwargs):
            calls.append((backend, kwargs))
            runner = FakeTemporalRunner()
            runners.append(runner)
            return runner

        pro_root = Path("C:/portable/models/optional/propainter")
        diff_root = Path("C:/portable/models/optional/diffueraser")
        propainter = ProPainterCleaner(
            runtime_factory=runtime_factory,
            device=torch.device("cpu"),
            pack_root=pro_root,
        )
        diffueraser = DiffuEraserCleaner(
            runtime_factory=runtime_factory,
            device=torch.device("cpu"),
            pack_root=diff_root,
            propainter_root=pro_root,
        )

        self.assertEqual([call[0] for call in calls], ["propainter", "diffueraser"])
        self.assertEqual(calls[0][1]["pack_root"], pro_root)
        self.assertEqual(calls[1][1]["pack_root"], diff_root)
        self.assertEqual(calls[1][1]["propainter_root"], pro_root)
        self.assertIs(calls[0][1]["config"], propainter.config)
        self.assertIs(calls[1][1]["config"], diffueraser.config)
        self.assertIn("injected fake runtime", diffueraser.runtime_summary)

        propainter.close()
        diffueraser.close()
        self.assertTrue(all(runner.closed for runner in runners))

    def test_diffueraser_defaults_are_bounded_for_the_pinned_runtime(self):
        config = DiffuEraserConfig()

        self.assertEqual(config.clip_length, 22)
        self.assertEqual(config.overlap_frames, 6)
        self.assertEqual(config.max_roi_pixels, 512 * 512)
        self.assertEqual(config.max_roi_side, 960)
        self.assertEqual(config.mask_padding, 8)
        self.assertEqual(config.attention_backend, "SDPA")
        self.assertEqual(config.inference_steps, 2)
        self.assertEqual(ProPainterConfig().max_roi_side, 960)

    def test_diffueraser_fp16_overlay_is_strict_and_idempotent(self):
        legacy_source = "\n\n".join(
            original
            for original, _replacement in (
                optional_runtime._FP16_OVERLAY_REPLACEMENTS
            )
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            source_root = Path(temp_dir) / "runtime"
            source_path = source_root / "libs" / "diffueraser.py"
            source_path.parent.mkdir(parents=True)
            source_path.write_text(legacy_source, encoding="utf-8")

            result = optional_runtime._apply_diffueraser_fp16_overlay(
                source_root
            )
            first_pass = source_path.read_text(encoding="utf-8")
            second_result = optional_runtime._apply_diffueraser_fp16_overlay(
                source_root
            )

            self.assertEqual(result, source_root)
            self.assertEqual(second_result, source_root)
            self.assertEqual(
                source_path.read_text(encoding="utf-8"),
                first_pass,
            )
            self.assertEqual(
                first_pass.count("torch_dtype=torch.float16"),
                4,
            )
            self.assertEqual(
                first_pass.count("local_files_only=True"),
                4,
            )
            self.assertNotIn(
                ".to(self.device, torch.float16)",
                first_pass,
            )
            self.assertIn(".to(self.device)", first_pass)
            self.assertIn("feature_extractor=None", first_pass)
            self.assertIn("requires_safety_checker=False", first_pass)
            self.assertIn(
                "AutoencoderKL.from_pretrained(",
                first_pass,
            )
            self.assertNotIn(
                "self.vae.load_state_dict(",
                first_pass,
            )
            marker = source_root / optional_runtime._FP16_OVERLAY_MARKER
            self.assertEqual(
                marker.read_text(encoding="ascii"),
                optional_runtime._SOURCE_COMMIT + "\n",
            )

    def test_diffueraser_fp16_overlay_rejects_source_drift(self):
        legacy_source = "\n\n".join(
            original
            for original, _replacement in (
                optional_runtime._FP16_OVERLAY_REPLACEMENTS
            )
        )
        first_original = optional_runtime._FP16_OVERLAY_REPLACEMENTS[0][0]
        drifted_source = legacy_source.replace(
            first_original,
            "# unexpected loader implementation",
            1,
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            source_root = Path(temp_dir) / "runtime"
            source_path = source_root / "libs" / "diffueraser.py"
            source_path.parent.mkdir(parents=True)
            source_path.write_text(drifted_source, encoding="utf-8")

            with self.assertRaisesRegex(
                optional_runtime.OptionalRuntimeLoadError,
                "does not match the audited",
            ):
                optional_runtime._apply_diffueraser_fp16_overlay(source_root)

            self.assertEqual(
                source_path.read_text(encoding="utf-8"),
                drifted_source,
            )
            self.assertFalse(
                (
                    source_root
                    / optional_runtime._FP16_OVERLAY_MARKER
                ).exists()
            )

    def test_diffueraser_source_root_always_applies_fp16_overlay(self):
        pack_root = Path("C:/portable/models/optional/propainter")
        source_root = pack_root / "runtime" / "source-root"
        with (
            patch.object(
                optional_runtime,
                "_runtime_source_root",
                return_value=source_root,
            ) as runtime_source,
            patch.object(
                optional_runtime,
                "_apply_diffueraser_fp16_overlay",
                return_value=source_root,
            ) as apply_overlay,
        ):
            result = optional_runtime._diffueraser_source_root(pack_root)

        self.assertEqual(result, source_root)
        runtime_source.assert_called_once_with(pack_root)
        apply_overlay.assert_called_once_with(source_root)

    def test_diffueraser_close_drops_group_offloaded_graph_without_pipeline_to(self):
        runtime = optional_runtime.DiffuEraserRuntime.__new__(
            optional_runtime.DiffuEraserRuntime
        )
        prior = MagicMock()
        model = MagicMock()
        runtime._prior = prior
        runtime._model = model
        runtime._prompt_embedding = object()

        with (
            patch.object(optional_runtime.gc, "collect") as collect,
            patch.object(optional_runtime.torch.cuda, "empty_cache") as empty_cache,
        ):
            runtime.close()

        prior.close.assert_called_once_with()
        model.pipeline.to.assert_not_called()
        self.assertIsNone(runtime._prior)
        self.assertIsNone(runtime._model)
        self.assertIsNone(runtime._prompt_embedding)
        collect.assert_called_once_with()
        empty_cache.assert_called_once_with()

    def test_diffueraser_rejects_unsafe_or_incompatible_settings(self):
        with self.assertRaisesRegex(ValueError, "clip_length=22"):
            DiffuEraserConfig(clip_length=24)
        with self.assertRaisesRegex(ValueError, "minimum ROI"):
            DiffuEraserConfig(max_roi_pixels=255 * 255)
        with self.assertRaisesRegex(ValueError, "minimum ROI"):
            DiffuEraserConfig(max_roi_side=255)
        for config_type in (ProPainterConfig, DiffuEraserConfig):
            with self.subTest(
                config=config_type.__name__
            ), self.assertRaisesRegex(
                ValueError,
                "cannot exceed.*960",
            ):
                config_type(max_roi_side=968)
        with self.assertRaisesRegex(ValueError, "mask_padding"):
            DiffuEraserConfig(mask_padding=-1)
        with self.assertRaisesRegex(ValueError, "SDPA"):
            DiffuEraserConfig(attention_backend="xformers")

    def test_oversized_native_roi_fails_before_inference(self):
        runner = FakeTemporalRunner()
        cleaner = ProPainterCleaner(
            ProPainterConfig(
                clip_length=4,
                overlap_frames=1,
                roi_margin=0,
                minimum_roi_size=8,
                max_roi_pixels=64 * 64,
            ),
            runner=runner,
            device=torch.device("cpu"),
        )
        frame = make_frame(7, size=80)
        mask = np.full((80, 80), 255, dtype=np.uint8)

        with self.assertRaisesRegex(
            OptionalBackendError,
            "will not silently downscale",
        ):
            list(cleaner.iter_clean([(frame, mask)]))

        self.assertEqual(runner.calls, [])

    def test_thin_crop_over_side_limit_fails_despite_fitting_area_budget(self):
        frame = np.zeros((32, 968, 3), dtype=np.uint8)
        mask = np.full((32, 968), 255, dtype=np.uint8)

        for cleaner_type, config in (
            (ProPainterCleaner, ProPainterConfig()),
            (DiffuEraserCleaner, DiffuEraserConfig()),
        ):
            with self.subTest(cleaner=cleaner_type.__name__):
                self.assertLessEqual(968 * 256, config.max_roi_pixels)
                runner = FakeTemporalRunner()
                cleaner = cleaner_type(
                    config,
                    runner=runner,
                    device=torch.device("cpu"),
                )

                with self.assertRaisesRegex(
                    OptionalBackendError,
                    "960px per side",
                ):
                    list(cleaner.iter_clean([(frame, mask)]))

                self.assertEqual(runner.calls, [])

    def test_mask_padding_is_constant_and_does_not_create_false_mask_pixels(self):
        runner = FakeTemporalRunner()
        cleaner = ProPainterCleaner(
            ProPainterConfig(
                clip_length=2,
                overlap_frames=0,
                roi_margin=0,
                minimum_roi_size=16,
                max_roi_pixels=16 * 16,
            ),
            runner=runner,
            device=torch.device("cpu"),
        )
        tiny_frame = make_frame(3, size=12)
        tiny_mask = np.zeros((12, 12), dtype=np.uint8)
        tiny_mask[5:7, 5:7] = 255

        list(cleaner.iter_clean([(tiny_frame, tiny_mask)]))

        self.assertEqual(runner.mask_shapes, [[(16, 16), (16, 16)]])

    def test_closed_cleaner_fails_actionably(self):
        cleaner = ProPainterCleaner(
            runner=FakeTemporalRunner(),
            device=torch.device("cpu"),
        )
        cleaner.close()

        with self.assertRaisesRegex(OptionalBackendError, "closed"):
            list(cleaner.iter_clean([(make_frame(1), make_mask())]))


if __name__ == "__main__":
    unittest.main()
