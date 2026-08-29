import tempfile
import unittest
from pathlib import Path
from typing import ClassVar
from unittest.mock import patch

import gradio_app
from framemend.batch_recovery import new_batch_state, write_batch_state
from framemend.pipeline import BatchEvent, BatchResult


class _Progress:
    def __init__(self):
        self.calls = []

    def __call__(self, value, *, desc=""):
        self.calls.append((value, desc))


class _FakePipeline:
    requests: ClassVar[list[object]] = []

    def __init__(self, *, event_callback):
        self.event_callback = event_callback

    def run(self, request):
        self.__class__.requests.append(request)
        output = request.output_dir / "clip_clean_dn_db_up.mp4"
        output.write_bytes(b"finished")
        self.event_callback(
            BatchEvent(
                kind="output_ready",
                message="saved",
                item_index=1,
                total_items=1,
                output_path=output,
                stage="nvidia",
            )
        )
        return BatchResult(
            batch_id="test",
            batch_dir=request.output_dir,
            manifest_path=request.output_dir / "batch_state.json",
            outputs=(output,),
            failures=(),
            warnings=(),
        )


class GradioPipelineAdapterTests(unittest.TestCase):
    def setUp(self):
        _FakePipeline.requests.clear()
        gradio_app._BATCH_CANCEL_EVENT.clear()

    def tearDown(self):
        gradio_app._BATCH_CANCEL_EVENT.clear()

    def test_web_controls_map_to_shared_pipeline_request(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "clip.mp4"
            source.write_bytes(b"source")
            with (
                patch.object(
                    gradio_app,
                    "GRADIO_OUTPUT_DIR",
                    root / "outputs",
                ),
                patch.object(
                    gradio_app,
                    "BatchPipeline",
                    _FakePipeline,
                ),
            ):
                updates = list(
                    gradio_app.process_batch_videos_from_ui(
                        [str(source)],
                        "lama",
                        "en",
                        "source_faithful",
                        False,
                        "none",
                        "standard",
                        "uhd",
                        "high",
                        True,
                        True,
                        True,
                        "low",
                        True,
                        "medium",
                        True,
                        "auto",
                        True,
                        False,
                        progress=_Progress(),
                    )
                )

        self.assertEqual(len(_FakePipeline.requests), 1)
        request = _FakePipeline.requests[0]
        self.assertEqual(request.interface, "web")
        self.assertEqual(request.settings.denoise_strength, "low")
        self.assertEqual(request.settings.deblur_strength, "medium")
        self.assertEqual(request.settings.upscale_target, "uhd")
        self.assertTrue(request.settings.watermark)
        self.assertTrue(request.settings.accept_unresolved_licenses)
        self.assertFalse(request.settings.preserve_clean_master)
        self.assertEqual(
            Path(updates[-1][0][0]).name,
            "clip_clean_dn_db_up.mp4",
        )

    def test_compatibility_recovery_displays_persisted_batch_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            batch_dir = root / "chosen-output"
            metadata = root / ".fm-b"
            metadata.mkdir()
            manifest = metadata / "batch.json"
            state = new_batch_state(
                batch_id="batch",
                batch_dir=batch_dir,
                settings={"watermark": True},
                items=[],
            )
            write_batch_state(manifest, state)

            class _RecoveryPipeline(_FakePipeline):
                def run(self, request):
                    self.__class__.requests.append(request)
                    return BatchResult(
                        batch_id="batch",
                        batch_dir=batch_dir,
                        manifest_path=manifest,
                        outputs=(),
                        failures=(),
                        warnings=(),
                    )

            _RecoveryPipeline.requests = []
            with patch.object(
                gradio_app,
                "BatchPipeline",
                _RecoveryPipeline,
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [],
                        recovery_manifest=str(manifest),
                        accept_unresolved_licenses=True,
                        progress=_Progress(),
                    )
                )

        self.assertEqual(
            _RecoveryPipeline.requests[0].recovery_manifest,
            manifest.resolve(),
        )
        self.assertTrue(updates)
        self.assertTrue(
            all(Path(update[1]) == batch_dir.resolve() for update in updates)
        )

    def test_compatibility_batch_callable_is_only_a_shared_pipeline_adapter(
        self,
    ):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "clip.mp4"
            source.write_bytes(b"source")
            with (
                patch.object(
                    gradio_app,
                    "GRADIO_OUTPUT_DIR",
                    root / "outputs",
                ),
                patch.object(gradio_app, "BatchPipeline", _FakePipeline),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(source)],
                        accept_unresolved_licenses=True,
                        progress=_Progress(),
                    )
                )

        self.assertEqual(len(_FakePipeline.requests), 1)
        request = _FakePipeline.requests[0]
        self.assertEqual(request.interface, "web")
        self.assertTrue(request.settings.watermark)
        self.assertTrue(request.settings.accept_unresolved_licenses)
        self.assertTrue(request.settings.preserve_clean_master)
        self.assertTrue(updates[-1][0])

    def test_web_rejects_watermark_processing_without_unresolved_ack(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "clip.mp4"
            source.write_bytes(b"source")
            with (
                patch.object(
                    gradio_app,
                    "GRADIO_OUTPUT_DIR",
                    root / "outputs",
                ),
                patch.object(
                    gradio_app,
                    "BatchPipeline",
                    _FakePipeline,
                ),
            ):
                updates = list(
                    gradio_app.process_batch_videos_from_ui(
                        [str(source)],
                        "lama",
                        "de",
                        "source_faithful",
                        False,
                        "none",
                        "standard",
                        "uhd",
                        "high",
                        False,
                        True,
                        False,
                        "low",
                        False,
                        "low",
                        False,
                        "auto",
                        False,
                        progress=_Progress(),
                    )
                )

        self.assertEqual(_FakePipeline.requests, [])
        self.assertEqual(len(updates), 1)
        self.assertIn("unresolved", updates[0][2].casefold())

    def test_recovery_passes_only_explicit_terms_overrides(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = root / "batch_state.json"
            manifest.write_text("{}", encoding="utf-8")

            class _RecoveryPipeline(_FakePipeline):
                def run(self, request):
                    self.__class__.requests.append(request)
                    return BatchResult(
                        batch_id="recovered",
                        batch_dir=root,
                        manifest_path=manifest,
                        outputs=(),
                        failures=(),
                        warnings=(),
                    )

            _RecoveryPipeline.requests = []
            with patch.object(
                gradio_app,
                "BatchPipeline",
                _RecoveryPipeline,
            ):
                updates = list(
                    gradio_app.resume_interrupted_batch_from_ui(
                        str(manifest),
                        "en",
                        True,
                        True,
                        True,
                        progress=_Progress(),
                    )
                )

        request = _RecoveryPipeline.requests[0]
        self.assertEqual(request.recovery_manifest, manifest.resolve())
        self.assertTrue(request.recovery_accept_noncommercial_terms)
        self.assertTrue(request.recovery_accept_nvidia_terms)
        self.assertTrue(request.recovery_accept_unresolved_licenses)
        self.assertFalse(updates[-1][3]["visible"])

    def test_recovery_view_restores_exact_settings_and_owns_its_gates(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = root / "batch_state.json"
            state = new_batch_state(
                batch_id="restore-me",
                batch_dir=root,
                settings={
                    "watermark": True,
                    "cleaner": "diffueraser",
                    "output_quality": "lossless_master",
                    "mask_coverage": "wider",
                    "denoise_strength": "medium",
                    "deblur_strength": "ultra",
                    "upscale_target": "qhd",
                    "upscale_quality": "high_bitrate_ultra",
                    "codec": "hevc",
                    "preserve_clean_master": False,
                    "accept_noncommercial_terms": True,
                    "accept_nvidia_terms": True,
                    "accept_unresolved_licenses": True,
                },
                items=[
                    {
                        "index": 1,
                        "clean_requested": True,
                        "clean_state": "complete",
                        "nvidia_requested": True,
                        "nvidia_state": "pending",
                    }
                ],
            )
            write_batch_state(manifest, state)

            summary, noncommercial, nvidia, unresolved = (
                gradio_app._recovery_manifest_view(manifest, "en")
            )
            updates = gradio_app.update_recovery_selection(manifest, "de")

        for exact_value in (
            "diffueraser",
            "lossless_master",
            "wider",
            "medium",
            "ultra",
            "qhd",
            "high_bitrate_ultra",
            "hevc",
            "Off",
        ):
            self.assertIn(exact_value, summary)
        self.assertTrue(noncommercial)
        self.assertTrue(nvidia)
        self.assertTrue(unresolved)
        self.assertEqual(len(updates), 4)
        for gate in updates[1:]:
            self.assertTrue(gate["visible"])
            self.assertFalse(gate["value"])

    def test_recovery_gates_are_derived_from_manifest_not_current_job(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            manifest = root / "batch_state.json"
            state = new_batch_state(
                batch_id="lama-only",
                batch_dir=root,
                settings={
                    "watermark": True,
                    "cleaner": "lama",
                    "output_quality": "source_faithful",
                    "mask_coverage": "standard",
                    "denoise_strength": None,
                    "deblur_strength": None,
                    "upscale_target": None,
                    "upscale_quality": "high",
                    "codec": "auto",
                    "accept_unresolved_licenses": True,
                },
                items=[],
            )
            write_batch_state(manifest, state)
            (
                _summary,
                noncommercial,
                nvidia,
                unresolved,
            ) = gradio_app._recovery_manifest_view(manifest, "uk")

        self.assertFalse(noncommercial)
        self.assertFalse(nvidia)
        self.assertTrue(unresolved)


if __name__ == "__main__":
    unittest.main()
