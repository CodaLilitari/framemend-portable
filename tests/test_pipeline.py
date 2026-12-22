import json
import os
import tempfile
import threading
import unittest
from pathlib import Path
from typing import ClassVar
from unittest.mock import Mock, patch

from framemend.batch_recovery import (
    BATCH_METADATA_DIRECTORY,
    BATCH_OUTPUT_DIRECTORY_PREFIX,
    BATCH_STATE_FILENAME,
    output_validation,
    set_stage_state,
    write_batch_state,
)
from framemend.model_packs import ModelPackCancelled
from framemend.nvidia_vsr import NvidiaVFXOutcome
from framemend.pipeline import (
    BatchPipeline,
    BatchRequest,
    BatchSettings,
    PipelineCancelled,
    PipelineError,
    expand_inputs,
)
from framemend.utils.download_utils import ensure_model_downloaded


class _FakeFrameMend:
    instances: ClassVar[list["_FakeFrameMend"]] = []
    runs: ClassVar[list[Path]] = []

    def __init__(self, *, cleaner_type, cancel_event=None):
        self.cleaner_type = cleaner_type
        self.cancel_event = cancel_event
        self.closed = False
        self.__class__.instances.append(self)

    def run(
        self,
        input_path,
        output_path,
        *,
        progress_callback,
        output_quality,
        mask_coverage,
        cancel_event,
    ):
        del output_quality, mask_coverage
        if cancel_event is not None and cancel_event.is_set():
            raise RuntimeError("cancelled before fake cleaner")
        self.__class__.runs.append(Path(input_path).resolve())
        output_path.write_bytes(b"validated clean video")
        progress_callback(100)

    def close(self):
        self.closed = True


class PipelineSettingsTests(unittest.TestCase):
    def test_no_op_is_rejected(self):
        with self.assertRaisesRegex(PipelineError, "At least one"):
            BatchSettings(
                watermark=False,
                accept_unresolved_licenses=True,
            ).normalized()

    def test_watermark_requires_unresolved_license_acknowledgment(self):
        with self.assertRaisesRegex(PipelineError, "unresolved"):
            BatchSettings(watermark=True).normalized()

    def test_noncommercial_cleaners_require_explicit_acceptance(self):
        with self.assertRaisesRegex(PipelineError, "non-commercial"):
            BatchSettings(
                cleaner="e2fgvi_hq",
                accept_unresolved_licenses=True,
            ).normalized()

    def test_unblend_loads_no_detector_and_needs_no_model_acknowledgment(self):
        settings = BatchSettings(cleaner="unblend").normalized()
        self.assertTrue(settings.watermark)
        self.assertFalse(settings.uses_detector)
        self.assertTrue(BatchSettings(cleaner="lama").uses_detector)
        self.assertFalse(
            BatchSettings(watermark=False, cleaner="lama").uses_detector
        )

    def test_unblend_does_not_waive_the_nvidia_terms(self):
        with self.assertRaisesRegex(PipelineError, "NVIDIA"):
            BatchSettings(cleaner="unblend", upscale_target="uhd").normalized()

    def test_nvidia_stage_requires_explicit_terms_acceptance(self):
        with self.assertRaisesRegex(PipelineError, "NVIDIA"):
            BatchSettings(
                watermark=False,
                denoise_strength="low",
            ).normalized()

    def test_independent_cleanup_strengths_are_preserved(self):
        settings = BatchSettings(
            watermark=False,
            denoise_strength="medium",
            deblur_strength="ultra",
            accept_nvidia_terms=True,
        ).normalized()

        self.assertEqual(settings.denoise_strength, "medium")
        self.assertEqual(settings.deblur_strength, "ultra")
        self.assertFalse(settings.upscale_enabled)

    def test_clean_master_retention_defaults_on_and_watermark_only_overrides_off(
        self,
    ):
        chained = BatchSettings(
            upscale_target="uhd",
            accept_nvidia_terms=True,
            accept_unresolved_licenses=True,
        ).normalized()
        watermark_only = BatchSettings(
            preserve_clean_master=False,
            accept_unresolved_licenses=True,
        ).normalized()

        self.assertTrue(chained.preserve_clean_master)
        self.assertTrue(chained.clean_master_retained)
        self.assertFalse(watermark_only.preserve_clean_master)
        self.assertTrue(watermark_only.clean_master_retained)

    def test_recovery_mapping_translates_rc8_gradio_keys_only_for_data(self):
        settings = BatchSettings.from_mapping(
            {
                "watermark_removal": True,
                "cleaner_type": "propainter",
                "output_quality": "source_faithful",
                "mask_coverage": "wider",
                "nvidia_denoise_strength": "low",
                "nvidia_deblur_strength": "medium",
                "nvidia_upscale_enabled": True,
                "nvidia_target": "qhd",
                "nvidia_quality": "ultra",
                "nvidia_codec": "hevc",
                "accept_noncommercial": True,
                "accept_nvidia_terms": True,
                "accept_unresolved_licenses": True,
            }
        )

        self.assertEqual(settings.cleaner, "propainter")
        self.assertEqual(settings.denoise_strength, "low")
        self.assertEqual(settings.deblur_strength, "medium")
        self.assertEqual(settings.upscale_target, "qhd")
        self.assertEqual(settings.upscale_quality, "ultra")
        self.assertEqual(settings.codec, "hevc")
        self.assertTrue(settings.preserve_clean_master)


class PipelineInputTests(unittest.TestCase):
    def test_directory_expansion_is_deduplicated_sorted_and_nonrecursive(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            nested = root / "nested"
            nested.mkdir()
            first = root / "B.MP4"
            second = root / "a.mov"
            ignored = root / "notes.txt"
            nested_video = nested / "nested.mkv"
            for path in (first, second, ignored, nested_video):
                path.write_bytes(b"x")

            shallow = expand_inputs((root, first))
            recursive = expand_inputs((root,), recursive=True)

            self.assertEqual(
                shallow,
                tuple(
                    sorted(
                        (first.resolve(), second.resolve()),
                        key=lambda path: (str(path).casefold(), str(path)),
                    )
                ),
            )
            self.assertIn(nested_video.resolve(), recursive)
            self.assertEqual(len(recursive), 3)


class PipelinePlanningTests(unittest.TestCase):
    def _plan_name(self, settings: BatchSettings) -> str:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "sample.mp4"
            source.write_bytes(b"source")
            pipeline = BatchPipeline()
            _, _, _, state = pipeline._plan_new_batch(
                BatchRequest(
                    inputs=(source,),
                    output_dir=root / "out",
                    settings=settings,
                ),
                settings.normalized(),
            )
            outputs = state["items"][0]["intended_outputs"]
            return Path(outputs["nvidia"]).stem

    def test_output_suffix_matrix(self):
        cases = {
            "dn": BatchSettings(
                watermark=False,
                denoise_strength="low",
                accept_nvidia_terms=True,
            ),
            "db": BatchSettings(
                watermark=False,
                deblur_strength="low",
                accept_nvidia_terms=True,
            ),
            "dn_db": BatchSettings(
                watermark=False,
                denoise_strength="low",
                deblur_strength="low",
                accept_nvidia_terms=True,
            ),
            "dn_db_up": BatchSettings(
                watermark=False,
                denoise_strength="low",
                deblur_strength="low",
                upscale_target="uhd",
                accept_nvidia_terms=True,
            ),
            "clean_dn_db_up": BatchSettings(
                watermark=True,
                denoise_strength="low",
                deblur_strength="low",
                upscale_target="uhd",
                accept_nvidia_terms=True,
                accept_unresolved_licenses=True,
            ),
        }
        for expected, settings in cases.items():
            with self.subTest(expected=expected):
                self.assertEqual(self._plan_name(settings), f"sample_{expected}")

    def test_explicit_final_output_retains_native_clean_master_and_avoids_collision(
        self,
    ):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            requested = root / "chosen.mp4"
            requested.write_bytes(b"existing")
            settings = BatchSettings(
                upscale_target="uhd",
                accept_nvidia_terms=True,
                accept_unresolved_licenses=True,
            ).normalized()

            _, _, _, state = BatchPipeline()._plan_new_batch(
                BatchRequest(
                    inputs=(source,),
                    explicit_output=requested,
                    settings=settings,
                ),
                settings,
            )
            outputs = state["items"][0]["intended_outputs"]

            self.assertTrue(Path(outputs["clean"]).name.endswith("_clean.mp4"))
            self.assertEqual(Path(outputs["nvidia"]).name, "chosen_2.mp4")

    def test_planning_persists_clean_master_publication_choice(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            settings = BatchSettings(
                upscale_target="uhd",
                preserve_clean_master=False,
                accept_nvidia_terms=True,
                accept_unresolved_licenses=True,
            ).normalized()

            _, _, _, state = BatchPipeline()._plan_new_batch(
                BatchRequest(
                    inputs=(source,),
                    output_dir=root / "output",
                    settings=settings,
                ),
                settings,
            )

        item = state["items"][0]
        self.assertFalse(item["clean_publication_requested"])
        self.assertEqual(item["clean_disposition"], "temporary_until_nvidia")
        self.assertFalse(state["settings"]["preserve_clean_master"])

    def test_external_output_batches_use_unique_metadata_directories(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            output_dir = root / "chosen-output"
            settings = BatchSettings(
                accept_unresolved_licenses=True,
            ).normalized()
            pipeline = BatchPipeline()

            _, first_batch_dir, first_manifest, first_state = (
                pipeline._plan_new_batch(
                    BatchRequest(
                        inputs=(source,),
                        output_dir=output_dir,
                        settings=settings,
                        interface="cli",
                    ),
                    settings,
                )
            )
            # Model a completed media publication so the second plan also
            # proves that media collision handling remains in the requested
            # directory rather than the metadata directory.
            first_output = Path(
                str(first_state["items"][0]["intended_outputs"]["clean"])
            )
            first_output.write_bytes(b"first result")
            _, second_batch_dir, second_manifest, second_state = (
                pipeline._plan_new_batch(
                    BatchRequest(
                        inputs=(source,),
                        output_dir=output_dir,
                        settings=settings,
                        interface="cli",
                    ),
                    settings,
                )
            )

            self.assertEqual(first_batch_dir, output_dir.resolve())
            self.assertEqual(second_batch_dir, output_dir.resolve())
            self.assertNotEqual(first_manifest, second_manifest)
            self.assertTrue(first_manifest.is_file())
            self.assertTrue(second_manifest.is_file())
            self.assertEqual(
                first_manifest.parent.name,
                BATCH_METADATA_DIRECTORY,
            )
            self.assertEqual(
                second_manifest.parent.name,
                BATCH_METADATA_DIRECTORY,
            )
            self.assertEqual(first_manifest.suffix, ".json")
            self.assertEqual(second_manifest.suffix, ".json")
            second_output = Path(
                str(second_state["items"][0]["intended_outputs"]["clean"])
            )
            self.assertEqual(second_output.parent, output_dir.resolve())
            self.assertNotEqual(second_output, first_output)

    def test_explicit_file_batch_manifest_does_not_replace_prior_state(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            requested = root / "chosen.mp4"
            settings = BatchSettings(
                accept_unresolved_licenses=True,
            ).normalized()
            pipeline = BatchPipeline()

            _, _, first_manifest, _ = pipeline._plan_new_batch(
                BatchRequest(
                    inputs=(source,),
                    explicit_output=requested,
                    settings=settings,
                    interface="cli",
                ),
                settings,
            )
            _, _, second_manifest, _ = pipeline._plan_new_batch(
                BatchRequest(
                    inputs=(source,),
                    explicit_output=requested,
                    settings=settings,
                    interface="cli",
                ),
                settings,
            )

            self.assertNotEqual(first_manifest, second_manifest)
            self.assertTrue(first_manifest.is_file())
            self.assertTrue(second_manifest.is_file())
            self.assertEqual(
                first_manifest.parent.name,
                BATCH_METADATA_DIRECTORY,
            )
            self.assertEqual(
                second_manifest.parent.name,
                BATCH_METADATA_DIRECTORY,
            )

    def test_default_and_web_unique_output_dirs_keep_root_manifest(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            settings = BatchSettings(
                accept_unresolved_licenses=True,
            ).normalized()
            pipeline = BatchPipeline()
            default_dir = root / "processed_default"

            with patch.object(
                BatchPipeline,
                "_default_output_dir",
                return_value=default_dir,
            ):
                _, _, default_manifest, _ = pipeline._plan_new_batch(
                    BatchRequest(inputs=(source,), settings=settings),
                    settings,
                )
            web_dir = root / "processed_web_unique"
            _, _, web_manifest, _ = pipeline._plan_new_batch(
                BatchRequest(
                    inputs=(source,),
                    output_dir=web_dir,
                    settings=settings,
                    interface="web",
                ),
                settings,
            )

            self.assertEqual(
                default_manifest,
                default_dir / BATCH_STATE_FILENAME,
            )
            self.assertEqual(
                web_manifest,
                web_dir / BATCH_STATE_FILENAME,
            )

    def test_default_output_directory_uses_short_batch_component(self):
        with tempfile.TemporaryDirectory() as temporary:
            with patch.dict(
                os.environ,
                {"FRAMEMEND_DATA_DIR": temporary},
            ):
                output_dir = BatchPipeline._default_output_dir()

        self.assertEqual(output_dir.parent.name, "cli_outputs")
        self.assertTrue(
            output_dir.name.startswith(BATCH_OUTPUT_DIRECTORY_PREFIX)
        )
        self.assertEqual(len(output_dir.name), 24)

    def test_generated_and_explicit_outputs_fit_220_unit_budget(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / ("s" * 170 + ".mp4")
            source.write_bytes(b"source")
            settings = BatchSettings(
                denoise_strength="low",
                deblur_strength="low",
                upscale_target="uhd",
                accept_nvidia_terms=True,
                accept_unresolved_licenses=True,
            ).normalized()
            pipeline = BatchPipeline()

            _, _, _, generated_state = pipeline._plan_new_batch(
                BatchRequest(
                    inputs=(source,),
                    output_dir=root / "generated",
                    settings=settings,
                ),
                settings,
            )
            generated = Path(
                str(
                    generated_state["items"][0]["intended_outputs"][
                        "nvidia"
                    ]
                )
            )
            _, _, _, explicit_state = pipeline._plan_new_batch(
                BatchRequest(
                    inputs=(source,),
                    explicit_output=root / ("chosen" * 35 + ".mp4"),
                    settings=settings,
                ),
                settings,
            )
            explicit = Path(
                str(
                    explicit_state["items"][0]["intended_outputs"][
                        "nvidia"
                    ]
                )
            )

        self.assertLessEqual(
            len(str(generated).encode("utf-16-le")) // 2,
            220,
        )
        self.assertTrue(generated.stem.endswith("_clean_dn_db_up"))
        self.assertLessEqual(
            len(str(explicit).encode("utf-16-le")) // 2,
            220,
        )
        self.assertNotEqual(explicit.stem, "chosen" * 35)

    def test_recovery_requires_current_explicit_terms_acknowledgment(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            pipeline = BatchPipeline()
            settings = BatchSettings(
                watermark=True,
                accept_unresolved_licenses=True,
            ).normalized()
            _, _, manifest, _ = pipeline._plan_new_batch(
                BatchRequest(
                    inputs=(source,),
                    output_dir=root / "out",
                    settings=settings,
                ),
                settings,
            )

            with self.assertRaisesRegex(PipelineError, "unresolved"):
                pipeline._load_recovery(
                    manifest,
                    BatchRequest(recovery_manifest=manifest),
                )

            restored = pipeline._load_recovery(
                manifest,
                BatchRequest(
                    recovery_manifest=manifest,
                    recovery_accept_unresolved_licenses=True,
                ),
            )
            self.assertTrue(restored[3].accept_unresolved_licenses)


class PipelineExecutionTests(unittest.TestCase):
    def setUp(self):
        _FakeFrameMend.instances.clear()
        _FakeFrameMend.runs.clear()

    def test_recovery_skips_changed_source_continues_and_retries_after_restore(
        self,
    ):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            first = root / "first.mp4"
            second = root / "second.mp4"
            first.write_bytes(b"original first")
            second.write_bytes(b"original second")
            first_stat = first.stat()
            settings = BatchSettings(
                accept_unresolved_licenses=True,
            ).normalized()
            pipeline = BatchPipeline()
            _, _, manifest, state = pipeline._plan_new_batch(
                BatchRequest(
                    inputs=(first, second),
                    output_dir=root / "output",
                    settings=settings,
                    interface="cli",
                ),
                settings,
            )
            first_output = Path(
                str(state["items"][0]["intended_outputs"]["clean"])
            )
            second_output = Path(
                str(state["items"][1]["intended_outputs"]["clean"])
            )
            first.write_bytes(b"changed source with a different size")

            diagnostics_patches = (
                patch("framemend.pipeline.FrameMend", _FakeFrameMend),
                patch("framemend.pipeline.get_run_diagnostics", return_value=None),
                patch("framemend.pipeline.start_run_diagnostics", return_value=None),
            )
            with diagnostics_patches[0], diagnostics_patches[1], diagnostics_patches[2]:
                first_result = pipeline.run(
                    BatchRequest(
                        recovery_manifest=manifest,
                        recovery_accept_unresolved_licenses=True,
                        interface="cli",
                    )
                )

            self.assertFalse(first_result.success)
            self.assertEqual(len(first_result.failures), 1)
            self.assertIn("source changed or is missing", first_result.failures[0])
            self.assertFalse(first_output.exists())
            self.assertTrue(second_output.is_file())
            self.assertEqual(_FakeFrameMend.runs, [second.resolve()])
            interrupted = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual(interrupted["items"][0]["clean_state"], "failed")
            self.assertEqual(interrupted["items"][1]["clean_state"], "complete")
            self.assertTrue(interrupted["items"][0]["failures"])

            first.write_bytes(b"original first")
            os.utime(
                first,
                ns=(first_stat.st_atime_ns, first_stat.st_mtime_ns),
            )
            with (
                patch("framemend.pipeline.FrameMend", _FakeFrameMend),
                patch("framemend.pipeline.get_run_diagnostics", return_value=None),
                patch("framemend.pipeline.start_run_diagnostics", return_value=None),
            ):
                restored_result = pipeline.run(
                    BatchRequest(
                        recovery_manifest=manifest,
                        recovery_accept_unresolved_licenses=True,
                        interface="cli",
                    )
                )

            self.assertTrue(restored_result.success)
            self.assertTrue(first_output.is_file())
            self.assertEqual(
                _FakeFrameMend.runs,
                [second.resolve(), first.resolve()],
            )
            completed = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual(completed["status"], "complete")
            self.assertEqual(completed["items"][0]["clean_state"], "complete")
            self.assertEqual(completed["items"][1]["clean_state"], "complete")

    def test_two_item_recovery_accepts_same_bytes_after_timestamp_rewrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            first = root / "first.mp4"
            second = root / "second.mp4"
            first.write_bytes(b"first source")
            second.write_bytes(b"second source")
            settings = BatchSettings(
                accept_unresolved_licenses=True,
            ).normalized()
            pipeline = BatchPipeline()
            _, _, manifest, state = pipeline._plan_new_batch(
                BatchRequest(
                    inputs=(first, second),
                    output_dir=root / "output",
                    settings=settings,
                    interface="cli",
                ),
                settings,
            )
            first_output = Path(
                str(state["items"][0]["intended_outputs"]["clean"])
            )
            second_output = Path(
                str(state["items"][1]["intended_outputs"]["clean"])
            )
            first_output.write_bytes(b"validated first output")
            set_stage_state(
                state,
                1,
                "clean",
                "complete",
                output_path=first_output,
            )
            write_batch_state(manifest, state)
            second_stat = second.stat()
            os.utime(
                second,
                ns=(
                    second_stat.st_atime_ns,
                    second_stat.st_mtime_ns + 1_000_000_000,
                ),
            )

            with (
                patch("framemend.pipeline.FrameMend", _FakeFrameMend),
                patch("framemend.pipeline.get_run_diagnostics", return_value=None),
                patch("framemend.pipeline.start_run_diagnostics", return_value=None),
            ):
                result = pipeline.run(
                    BatchRequest(
                        recovery_manifest=manifest,
                        recovery_accept_unresolved_licenses=True,
                        interface="cli",
                    )
                )

            self.assertTrue(result.success)
            self.assertEqual(_FakeFrameMend.runs, [second.resolve()])
            self.assertTrue(first_output.is_file())
            self.assertTrue(second_output.is_file())
            completed = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual(completed["status"], "complete")
            self.assertEqual(
                completed["items"][1]["source"]["mtime_ns"],
                second.stat().st_mtime_ns,
            )

    def test_two_item_recovery_rejects_changed_bytes_after_timestamp_rewrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            first = root / "first.mp4"
            second = root / "second.mp4"
            original = b"second-original"
            tampered = b"second-tampered"
            self.assertEqual(len(original), len(tampered))
            first.write_bytes(b"first source")
            second.write_bytes(original)
            settings = BatchSettings(
                accept_unresolved_licenses=True,
            ).normalized()
            pipeline = BatchPipeline()
            _, _, manifest, state = pipeline._plan_new_batch(
                BatchRequest(
                    inputs=(first, second),
                    output_dir=root / "output",
                    settings=settings,
                    interface="cli",
                ),
                settings,
            )
            first_output = Path(
                str(state["items"][0]["intended_outputs"]["clean"])
            )
            second_output = Path(
                str(state["items"][1]["intended_outputs"]["clean"])
            )
            first_output.write_bytes(b"validated first output")
            set_stage_state(
                state,
                1,
                "clean",
                "complete",
                output_path=first_output,
            )
            write_batch_state(manifest, state)
            second.write_bytes(tampered)
            changed_stat = second.stat()
            os.utime(
                second,
                ns=(
                    changed_stat.st_atime_ns,
                    changed_stat.st_mtime_ns + 1_000_000_000,
                ),
            )

            with (
                patch("framemend.pipeline.FrameMend", _FakeFrameMend),
                patch("framemend.pipeline.get_run_diagnostics", return_value=None),
                patch("framemend.pipeline.start_run_diagnostics", return_value=None),
            ):
                result = pipeline.run(
                    BatchRequest(
                        recovery_manifest=manifest,
                        recovery_accept_unresolved_licenses=True,
                        interface="cli",
                    )
                )

            self.assertFalse(result.success)
            self.assertEqual(_FakeFrameMend.runs, [])
            self.assertTrue(first_output.is_file())
            self.assertFalse(second_output.exists())
            self.assertEqual(len(result.failures), 1)
            self.assertIn("source changed or is missing", result.failures[0])

    def test_optional_model_installer_receives_pipeline_cancel_event(self):
        cancel = threading.Event()
        settings = BatchSettings(
            cleaner="propainter",
            accept_noncommercial_terms=True,
            accept_unresolved_licenses=True,
        )
        with patch("framemend.pipeline.install_model_pack") as install:
            BatchPipeline._prepare_models(settings, cancel)

        self.assertIs(install.call_args.kwargs["cancel_event"], cancel)

    def test_optional_model_install_cancellation_becomes_pipeline_cancellation(
        self,
    ):
        cancel = threading.Event()
        settings = BatchSettings(
            cleaner="propainter",
            accept_noncommercial_terms=True,
            accept_unresolved_licenses=True,
        )
        with (
            patch(
                "framemend.pipeline.install_model_pack",
                side_effect=ModelPackCancelled("setup cancelled"),
            ),
            self.assertRaisesRegex(PipelineCancelled, "setup cancelled"),
        ):
            BatchPipeline._prepare_models(settings, cancel)

    def test_clean_master_is_published_before_chained_nvidia_derivative(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            events = []
            seen_jobs = []

            def fake_runner(jobs, *, event_callback, cancel_event):
                del event_callback, cancel_event
                seen_jobs.extend(jobs)
                for job in jobs:
                    job.output_path.write_bytes(b"validated NVIDIA video")
                    yield NvidiaVFXOutcome(
                        job=job,
                        output_path=job.output_path,
                    )

            settings = BatchSettings(
                watermark=True,
                denoise_strength="low",
                deblur_strength="medium",
                upscale_target="uhd",
                accept_nvidia_terms=True,
                accept_unresolved_licenses=True,
            )
            with (
                patch("framemend.pipeline.FrameMend", _FakeFrameMend),
                patch(
                    "framemend.pipeline.prepare_nvidia_vfx_runtime",
                    return_value=Mock(ready=True),
                ) as prepare,
                patch(
                    "framemend.pipeline.run_nvidia_vfx_batch",
                    side_effect=fake_runner,
                ),
                patch("framemend.pipeline.get_run_diagnostics", return_value=None),
                patch("framemend.pipeline.start_run_diagnostics", return_value=None),
            ):
                result = BatchPipeline(event_callback=events.append).run(
                    BatchRequest(
                        inputs=(source,),
                        output_dir=root / "output",
                        settings=settings,
                    )
                )

            self.assertTrue(result.success)
            self.assertEqual(len(result.outputs), 2)
            self.assertEqual(
                [path.stem for path in result.outputs],
                [
                    "source_clean",
                    "source_clean_dn_db_up",
                ],
            )
            self.assertEqual(len(seen_jobs), 1)
            self.assertEqual(seen_jobs[0].denoise_strength, "low")
            self.assertEqual(seen_jobs[0].deblur_strength, "medium")
            self.assertTrue(seen_jobs[0].upscale_enabled)
            self.assertTrue(_FakeFrameMend.instances[0].closed)
            prepare.assert_called_once()
            self.assertLess(
                next(
                    index
                    for index, event in enumerate(events)
                    if event.output_path
                    and event.output_path.stem == "source_clean"
                ),
                next(
                    index
                    for index, event in enumerate(events)
                    if event.output_path
                    and event.output_path.stem.endswith("_up")
                ),
            )
            manifest = json.loads(result.manifest_path.read_text("utf-8"))
            self.assertEqual(manifest["status"], "complete")

    def test_unchecked_clean_master_is_consumed_only_after_valid_derivative(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            events = []

            def fake_runner(jobs, *, event_callback, cancel_event):
                del event_callback, cancel_event
                for job in jobs:
                    self.assertTrue(job.input_path.is_file())
                    job.output_path.write_bytes(b"validated NVIDIA video")
                    yield NvidiaVFXOutcome(
                        job=job,
                        output_path=job.output_path,
                    )

            settings = BatchSettings(
                watermark=True,
                upscale_target="uhd",
                preserve_clean_master=False,
                accept_nvidia_terms=True,
                accept_unresolved_licenses=True,
            )
            with (
                patch("framemend.pipeline.FrameMend", _FakeFrameMend),
                patch(
                    "framemend.pipeline.prepare_nvidia_vfx_runtime",
                    return_value=Mock(ready=True),
                ),
                patch(
                    "framemend.pipeline.run_nvidia_vfx_batch",
                    side_effect=fake_runner,
                ),
                patch("framemend.pipeline.get_run_diagnostics", return_value=None),
                patch("framemend.pipeline.start_run_diagnostics", return_value=None),
            ):
                result = BatchPipeline(event_callback=events.append).run(
                    BatchRequest(
                        inputs=(source,),
                        output_dir=root / "output",
                        settings=settings,
                    )
                )

            manifest = json.loads(result.manifest_path.read_text("utf-8"))
            item = manifest["items"][0]
            clean_path = Path(item["intended_outputs"]["clean"])
            derivative = Path(item["intended_outputs"]["nvidia"])
            self.assertTrue(result.success)
            self.assertTrue(source.is_file())
            self.assertFalse(clean_path.exists())
            self.assertTrue(derivative.is_file())
            self.assertEqual(result.outputs, (derivative.resolve(),))
            self.assertEqual(item["clean_state"], "skipped")
            self.assertEqual(item["clean_disposition"], "consumed_after_nvidia")
            self.assertIsNone(item["clean_validation"])
            self.assertEqual(
                [event.stage for event in events if event.kind == "output_ready"],
                ["nvidia"],
            )

    def test_unchecked_clean_master_is_retained_when_nvidia_fails(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")

            def fake_runner(jobs, *, event_callback, cancel_event):
                del event_callback, cancel_event
                for job in jobs:
                    yield NvidiaVFXOutcome(job=job, error="simulated failure")

            settings = BatchSettings(
                watermark=True,
                upscale_target="uhd",
                preserve_clean_master=False,
                accept_nvidia_terms=True,
                accept_unresolved_licenses=True,
            )
            with (
                patch("framemend.pipeline.FrameMend", _FakeFrameMend),
                patch(
                    "framemend.pipeline.prepare_nvidia_vfx_runtime",
                    return_value=Mock(ready=True),
                ),
                patch(
                    "framemend.pipeline.run_nvidia_vfx_batch",
                    side_effect=fake_runner,
                ),
                patch("framemend.pipeline.get_run_diagnostics", return_value=None),
                patch("framemend.pipeline.start_run_diagnostics", return_value=None),
            ):
                result = BatchPipeline().run(
                    BatchRequest(
                        inputs=(source,),
                        output_dir=root / "output",
                        settings=settings,
                    )
                )

            manifest = json.loads(result.manifest_path.read_text("utf-8"))
            item = manifest["items"][0]
            clean_path = Path(item["intended_outputs"]["clean"])
            self.assertFalse(result.success)
            self.assertTrue(source.is_file())
            self.assertTrue(clean_path.is_file())
            self.assertEqual(result.outputs, (clean_path.resolve(),))
            self.assertEqual(item["clean_state"], "complete")
            self.assertEqual(item["clean_disposition"], "temporary_until_nvidia")
            self.assertTrue(
                any("retained for recovery" in warning for warning in result.warnings)
            )

    def test_changed_clean_master_is_not_published_when_nvidia_fails(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")

            def fake_runner(jobs, *, event_callback, cancel_event):
                del event_callback, cancel_event
                for job in jobs:
                    original_stat = job.input_path.stat()
                    job.input_path.write_bytes(job.input_path.read_bytes()[::-1])
                    os.utime(
                        job.input_path,
                        ns=(original_stat.st_atime_ns, original_stat.st_mtime_ns),
                    )
                    yield NvidiaVFXOutcome(job=job, error="simulated failure")

            settings = BatchSettings(
                watermark=True,
                upscale_target="uhd",
                preserve_clean_master=False,
                accept_nvidia_terms=True,
                accept_unresolved_licenses=True,
            )
            with (
                patch("framemend.pipeline.FrameMend", _FakeFrameMend),
                patch(
                    "framemend.pipeline.prepare_nvidia_vfx_runtime",
                    return_value=Mock(ready=True),
                ),
                patch(
                    "framemend.pipeline.run_nvidia_vfx_batch",
                    side_effect=fake_runner,
                ),
                patch("framemend.pipeline.get_run_diagnostics", return_value=None),
                patch("framemend.pipeline.start_run_diagnostics", return_value=None),
            ):
                result = BatchPipeline().run(
                    BatchRequest(
                        inputs=(source,),
                        output_dir=root / "output",
                        settings=settings,
                    )
                )

            manifest = json.loads(result.manifest_path.read_text("utf-8"))
            clean_path = Path(manifest["items"][0]["intended_outputs"]["clean"])
            self.assertFalse(result.success)
            self.assertTrue(clean_path.is_file())
            self.assertEqual(result.outputs, ())
            self.assertTrue(
                any("changed after validation" in warning for warning in result.warnings)
            )

    def test_clean_intermediate_cleanup_rejects_path_outside_batch_folder(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            batch_dir = root / "output"
            batch_dir.mkdir()
            source = root / "source.mp4"
            derivative = batch_dir / "source_clean_up.mp4"
            unrelated = root / "unrelated_clean.mp4"
            source.write_bytes(b"source")
            derivative.write_bytes(b"derivative")
            unrelated.write_bytes(b"keep me")
            item = {
                "source": {"path": str(source)},
                "intended_outputs": {
                    "clean": str(unrelated),
                    "nvidia": str(derivative),
                },
                "clean_state": "complete",
                "clean_validation": {"path": str(unrelated)},
                "clean_disposition": "temporary_until_nvidia",
            }

            warning = BatchPipeline._consume_generated_clean_master(
                item,
                batch_dir=batch_dir,
            )

            self.assertIn("outside the batch output folder", warning or "")
            self.assertEqual(unrelated.read_bytes(), b"keep me")
            self.assertEqual(item["clean_state"], "complete")
            self.assertEqual(
                item["clean_disposition"],
                "temporary_until_nvidia",
            )

    def test_clean_intermediate_cleanup_retains_changed_validated_file(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            batch_dir = root / "output"
            batch_dir.mkdir()
            source = root / "source.mp4"
            clean = batch_dir / "source_clean.mp4"
            derivative = batch_dir / "source_clean_up.mp4"
            source.write_bytes(b"source")
            clean.write_bytes(b"clean-one")
            derivative.write_bytes(b"derivative")
            validation = output_validation(clean)
            original_stat = clean.stat()
            clean.write_bytes(b"clean-two")
            os.utime(
                clean,
                ns=(original_stat.st_atime_ns, original_stat.st_mtime_ns),
            )
            item = {
                "source": {"path": str(source)},
                "intended_outputs": {
                    "clean": str(clean),
                    "nvidia": str(derivative),
                },
                "clean_state": "complete",
                "clean_validation": validation,
                "clean_disposition": "temporary_until_nvidia",
            }

            warning = BatchPipeline._consume_generated_clean_master(
                item,
                batch_dir=batch_dir,
            )

            self.assertIn("changed after validation", warning or "")
            self.assertEqual(clean.read_bytes(), b"clean-two")
            self.assertEqual(item["clean_state"], "complete")

    def test_changed_clean_master_is_not_published_after_valid_derivative(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")

            def fake_runner(jobs, *, event_callback, cancel_event):
                del event_callback, cancel_event
                for job in jobs:
                    original_stat = job.input_path.stat()
                    job.input_path.write_bytes(job.input_path.read_bytes()[::-1])
                    os.utime(
                        job.input_path,
                        ns=(original_stat.st_atime_ns, original_stat.st_mtime_ns),
                    )
                    job.output_path.write_bytes(b"validated NVIDIA video")
                    yield NvidiaVFXOutcome(
                        job=job,
                        output_path=job.output_path,
                    )

            settings = BatchSettings(
                watermark=True,
                upscale_target="uhd",
                preserve_clean_master=False,
                accept_nvidia_terms=True,
                accept_unresolved_licenses=True,
            )
            with (
                patch("framemend.pipeline.FrameMend", _FakeFrameMend),
                patch(
                    "framemend.pipeline.prepare_nvidia_vfx_runtime",
                    return_value=Mock(ready=True),
                ),
                patch(
                    "framemend.pipeline.run_nvidia_vfx_batch",
                    side_effect=fake_runner,
                ),
                patch("framemend.pipeline.get_run_diagnostics", return_value=None),
                patch("framemend.pipeline.start_run_diagnostics", return_value=None),
            ):
                result = BatchPipeline().run(
                    BatchRequest(
                        inputs=(source,),
                        output_dir=root / "output",
                        settings=settings,
                    )
                )

            manifest = json.loads(result.manifest_path.read_text("utf-8"))
            item = manifest["items"][0]
            clean_path = Path(item["intended_outputs"]["clean"])
            derivative = Path(item["intended_outputs"]["nvidia"])
            self.assertTrue(result.success)
            self.assertTrue(clean_path.is_file())
            self.assertTrue(derivative.is_file())
            self.assertEqual(result.outputs, (derivative.resolve(),))
            self.assertTrue(
                any("changed after validation" in warning for warning in result.warnings)
            )

    def test_cancelled_nvidia_setup_surfaces_retained_clean_fallback(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            events = []
            settings = BatchSettings(
                watermark=True,
                upscale_target="uhd",
                preserve_clean_master=False,
                accept_nvidia_terms=True,
                accept_unresolved_licenses=True,
            )
            with (
                patch("framemend.pipeline.FrameMend", _FakeFrameMend),
                patch(
                    "framemend.pipeline.prepare_nvidia_vfx_runtime",
                    side_effect=PipelineCancelled("simulated cancellation"),
                ),
                patch("framemend.pipeline.get_run_diagnostics", return_value=None),
                patch("framemend.pipeline.start_run_diagnostics", return_value=None),
            ):
                result = BatchPipeline(event_callback=events.append).run(
                    BatchRequest(
                        inputs=(source,),
                        output_dir=root / "output",
                        settings=settings,
                    )
                )

            manifest = json.loads(result.manifest_path.read_text("utf-8"))
            clean = Path(manifest["items"][0]["intended_outputs"]["clean"])
            self.assertTrue(result.cancelled)
            self.assertEqual(result.outputs, (clean.resolve(),))
            self.assertTrue(clean.is_file())
            self.assertEqual(
                manifest["items"][0]["clean_disposition"],
                "temporary_until_nvidia",
            )
            self.assertEqual(
                [event.output_path for event in events if event.kind == "output_ready"],
                [clean],
            )

    def test_fatal_nvidia_setup_surfaces_retained_clean_fallback_event(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            events = []
            settings = BatchSettings(
                watermark=True,
                upscale_target="uhd",
                preserve_clean_master=False,
                accept_nvidia_terms=True,
                accept_unresolved_licenses=True,
            )
            with (
                patch("framemend.pipeline.FrameMend", _FakeFrameMend),
                patch(
                    "framemend.pipeline.prepare_nvidia_vfx_runtime",
                    side_effect=RuntimeError("simulated fatal setup failure"),
                ),
                patch("framemend.pipeline.get_run_diagnostics", return_value=None),
                patch("framemend.pipeline.start_run_diagnostics", return_value=None),
            ):
                with self.assertRaisesRegex(RuntimeError, "simulated fatal"):
                    BatchPipeline(event_callback=events.append).run(
                        BatchRequest(
                            inputs=(source,),
                            output_dir=root / "output",
                            settings=settings,
                        )
                    )

            clean_events = [
                event for event in events if event.kind == "output_ready"
            ]
            self.assertEqual(len(clean_events), 1)
            clean = clean_events[0].output_path
            self.assertIsNotNone(clean)
            assert clean is not None
            self.assertTrue(clean.is_file())

    def test_changed_clean_master_is_not_published_on_cancel_or_fatal_setup(self):
        for failure in ("cancel", "fatal"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                source = root / "source.mp4"
                source.write_bytes(b"source")
                events = []

                def tamper_then_fail(*args, **kwargs):
                    del args, kwargs
                    clean = next((root / "output").glob("*_clean.mp4"))
                    original_stat = clean.stat()
                    clean.write_bytes(clean.read_bytes()[::-1])
                    os.utime(
                        clean,
                        ns=(original_stat.st_atime_ns, original_stat.st_mtime_ns),
                    )
                    if failure == "cancel":
                        raise PipelineCancelled("simulated cancellation")
                    raise RuntimeError("simulated fatal setup failure")

                settings = BatchSettings(
                    watermark=True,
                    upscale_target="uhd",
                    preserve_clean_master=False,
                    accept_nvidia_terms=True,
                    accept_unresolved_licenses=True,
                )
                with (
                    patch("framemend.pipeline.FrameMend", _FakeFrameMend),
                    patch(
                        "framemend.pipeline.prepare_nvidia_vfx_runtime",
                        side_effect=tamper_then_fail,
                    ),
                    patch("framemend.pipeline.get_run_diagnostics", return_value=None),
                    patch("framemend.pipeline.start_run_diagnostics", return_value=None),
                ):
                    pipeline = BatchPipeline(event_callback=events.append)
                    if failure == "fatal":
                        with self.assertRaisesRegex(RuntimeError, "simulated fatal"):
                            pipeline.run(
                                BatchRequest(
                                    inputs=(source,),
                                    output_dir=root / "output",
                                    settings=settings,
                                )
                            )
                        result = None
                    else:
                        result = pipeline.run(
                            BatchRequest(
                                inputs=(source,),
                                output_dir=root / "output",
                                settings=settings,
                            )
                        )

                self.assertFalse(
                    any(event.kind == "output_ready" for event in events)
                )
                if result is not None:
                    self.assertEqual(result.outputs, ())
                    self.assertTrue(
                        any(
                            "changed after validation" in warning
                            for warning in result.warnings
                        )
                    )

    def test_pre_cancelled_request_returns_130_style_result_without_models(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            cancel = threading.Event()
            cancel.set()
            with (
                patch("framemend.pipeline.FrameMend") as processor,
                patch("framemend.pipeline.get_run_diagnostics", return_value=None),
                patch("framemend.pipeline.start_run_diagnostics", return_value=None),
            ):
                result = BatchPipeline().run(
                    BatchRequest(
                        inputs=(source,),
                        output_dir=root / "output",
                        settings=BatchSettings(
                            accept_unresolved_licenses=True,
                        ),
                        cancel_event=cancel,
                    )
                )

            self.assertTrue(result.cancelled)
            processor.assert_not_called()

    def test_detector_stream_download_cancellation_is_not_an_item_failure(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            target = root / "models" / "best.pt"
            partial = target.with_suffix(".pt.download")
            cancel = threading.Event()
            seen_cancel_events = []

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

            def cancel_during_detector_download(
                force_download=False,
                *,
                cancel_event=None,
            ):
                del force_download
                seen_cancel_events.append(cancel_event)
                return ensure_model_downloaded(
                    target,
                    "https://example.invalid/best.pt",
                    cancel_event=cancel_event,
                )

            with (
                patch(
                    "framemend.watermark_detector.download_detector_weights",
                    side_effect=cancel_during_detector_download,
                ),
                patch(
                    "framemend.utils.download_utils.requests.get",
                    return_value=CancellingResponse(),
                ),
                patch(
                    "framemend.pipeline.get_run_diagnostics",
                    return_value=None,
                ),
                patch(
                    "framemend.pipeline.start_run_diagnostics",
                    return_value=None,
                ),
            ):
                result = BatchPipeline().run(
                    BatchRequest(
                        inputs=(source,),
                        output_dir=root / "output",
                        settings=BatchSettings(
                            accept_unresolved_licenses=True,
                        ),
                        cancel_event=cancel,
                    )
                )

            self.assertTrue(result.cancelled)
            self.assertEqual(result.failures, ())
            self.assertEqual(seen_cancel_events, [cancel])
            self.assertFalse(target.exists())
            self.assertFalse(partial.exists())
            manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["status"], "cancelled")
            self.assertEqual(manifest["items"][0]["clean_state"], "pending")

    def test_nvidia_cancellation_is_not_reported_as_item_failure(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            cancel = threading.Event()

            def cancelled_runner(jobs, *, event_callback, cancel_event):
                del event_callback
                cancel_event.set()
                for job in jobs:
                    yield NvidiaVFXOutcome(job=job, error="worker stopped")

            with (
                patch(
                    "framemend.pipeline.prepare_nvidia_vfx_runtime",
                    return_value=Mock(ready=True),
                ),
                patch(
                    "framemend.pipeline.run_nvidia_vfx_batch",
                    side_effect=cancelled_runner,
                ),
                patch("framemend.pipeline.get_run_diagnostics", return_value=None),
                patch("framemend.pipeline.start_run_diagnostics", return_value=None),
            ):
                result = BatchPipeline().run(
                    BatchRequest(
                        inputs=(source,),
                        output_dir=root / "output",
                        settings=BatchSettings(
                            watermark=False,
                            denoise_strength="low",
                            accept_nvidia_terms=True,
                        ),
                        cancel_event=cancel,
                    )
                )

            self.assertTrue(result.cancelled)
            self.assertEqual(result.failures, ())
            manifest = json.loads(result.manifest_path.read_text("utf-8"))
            self.assertEqual(manifest["status"], "cancelled")
            self.assertEqual(manifest["items"][0]["nvidia_state"], "running")

    def test_cleaner_cancellation_is_not_reported_as_item_failure(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            cancel = threading.Event()

            class CancellingFrameMend(_FakeFrameMend):
                def run(self, *args, **kwargs):
                    del args
                    kwargs["cancel_event"].set()
                    raise RuntimeError("Video processing was stopped")

            with (
                patch(
                    "framemend.pipeline.FrameMend",
                    CancellingFrameMend,
                ),
                patch(
                    "framemend.pipeline.get_run_diagnostics",
                    return_value=None,
                ),
                patch(
                    "framemend.pipeline.start_run_diagnostics",
                    return_value=None,
                ),
            ):
                result = BatchPipeline().run(
                    BatchRequest(
                        inputs=(source,),
                        output_dir=root / "output",
                        settings=BatchSettings(
                            accept_unresolved_licenses=True,
                        ),
                        cancel_event=cancel,
                    )
                )

            self.assertTrue(result.cancelled)
            self.assertEqual(result.failures, ())
            manifest = json.loads(result.manifest_path.read_text("utf-8"))
            self.assertEqual(manifest["status"], "cancelled")
            self.assertEqual(manifest["items"][0]["clean_state"], "running")

    def test_nvidia_only_recovery_does_not_reload_completed_cleaner(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            settings = BatchSettings(
                cleaner="propainter",
                denoise_strength="low",
                accept_noncommercial_terms=True,
                accept_nvidia_terms=True,
                accept_unresolved_licenses=True,
            ).normalized()
            pipeline = BatchPipeline()
            _, _, manifest, state = pipeline._plan_new_batch(
                BatchRequest(
                    inputs=(source,),
                    output_dir=root / "output",
                    settings=settings,
                    interface="cli",
                ),
                settings,
            )
            clean_output = Path(
                str(state["items"][0]["intended_outputs"]["clean"])
            )
            clean_output.write_bytes(b"validated clean master")
            set_stage_state(
                state,
                1,
                "clean",
                "complete",
                output_path=clean_output,
            )
            write_batch_state(manifest, state)
            source.unlink()

            def fake_runner(jobs, *, event_callback, cancel_event):
                del event_callback, cancel_event
                for job in jobs:
                    job.output_path.write_bytes(b"validated NVIDIA video")
                    yield NvidiaVFXOutcome(
                        job=job,
                        output_path=job.output_path,
                    )

            with (
                patch("framemend.pipeline.FrameMend") as cleaner,
                patch("framemend.pipeline.install_model_pack") as install,
                patch(
                    "framemend.pipeline.prepare_nvidia_vfx_runtime",
                    return_value=Mock(ready=True),
                ),
                patch(
                    "framemend.pipeline.run_nvidia_vfx_batch",
                    side_effect=fake_runner,
                ),
                patch(
                    "framemend.pipeline.get_run_diagnostics",
                    return_value=None,
                ),
                patch(
                    "framemend.pipeline.start_run_diagnostics",
                    return_value=None,
                ),
            ):
                result = pipeline.run(
                    BatchRequest(
                        recovery_manifest=manifest,
                        recovery_accept_noncommercial_terms=True,
                        recovery_accept_nvidia_terms=True,
                        recovery_accept_unresolved_licenses=True,
                        interface="cli",
                    )
                )

            self.assertTrue(result.success)
            cleaner.assert_not_called()
            install.assert_not_called()
            self.assertEqual(
                [path.name for path in result.outputs],
                [
                    clean_output.name,
                    "source_clean_dn.mp4",
                ],
            )

    def test_completed_recovery_does_not_require_original_source(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            settings = BatchSettings(
                watermark=False,
                denoise_strength="low",
                accept_nvidia_terms=True,
            ).normalized()
            pipeline = BatchPipeline()
            _, _, manifest, state = pipeline._plan_new_batch(
                BatchRequest(
                    inputs=(source,),
                    output_dir=root / "output",
                    settings=settings,
                    interface="cli",
                ),
                settings,
            )
            output = Path(
                str(state["items"][0]["intended_outputs"]["nvidia"])
            )
            output.write_bytes(b"validated derivative")
            set_stage_state(
                state,
                1,
                "nvidia",
                "complete",
                output_path=output,
            )
            state["status"] = "complete"
            write_batch_state(manifest, state)
            source.unlink()

            with (
                patch(
                    "framemend.pipeline.prepare_nvidia_vfx_runtime"
                ) as prepare,
                patch(
                    "framemend.pipeline.run_nvidia_vfx_batch"
                ) as runner,
                patch(
                    "framemend.pipeline.get_run_diagnostics",
                    return_value=None,
                ),
                patch(
                    "framemend.pipeline.start_run_diagnostics",
                    return_value=None,
                ),
            ):
                result = pipeline.run(
                    BatchRequest(
                        recovery_manifest=manifest,
                        recovery_accept_nvidia_terms=True,
                        interface="cli",
                    )
                )

            self.assertTrue(result.success)
            self.assertEqual(result.failures, ())
            self.assertEqual(result.outputs, (output.resolve(),))
            prepare.assert_not_called()
            runner.assert_not_called()


if __name__ == "__main__":
    unittest.main()
