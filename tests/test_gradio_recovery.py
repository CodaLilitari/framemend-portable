from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import gradio_app
from framemend.batch_recovery import (
    list_recoverable_batches,
    load_batch_state,
    new_batch_state,
    write_batch_state,
)
from framemend.pipeline import BatchResult


def _recoverable_manifest(root: Path) -> Path:
    manifest = root / "processed_test" / "batch_state.json"
    state = new_batch_state(
        batch_id="test",
        batch_dir=manifest.parent,
        settings={
            "watermark": True,
            "cleaner": "e2fgvi_hq",
            "output_quality": "source_faithful",
            "mask_coverage": "standard",
            "denoise_strength": "low",
            "deblur_strength": None,
            "upscale_target": "uhd",
            "upscale_quality": "high",
            "codec": "auto",
            "accept_noncommercial_terms": True,
            "accept_nvidia_terms": True,
            "accept_unresolved_licenses": True,
        },
        items=[
            {
                "index": 1,
                "clean_requested": True,
                "clean_state": "pending",
                "nvidia_requested": True,
                "nvidia_state": "pending",
            }
        ],
    )
    write_batch_state(manifest, state)
    return manifest


class GradioRecoveryIntegrationTests(unittest.TestCase):
    def setUp(self):
        gradio_app._BATCH_CANCEL_EVENT.clear()

    def tearDown(self):
        gradio_app._BATCH_CANCEL_EVENT.clear()

    def test_panel_restores_settings_and_independent_required_gates(self):
        with tempfile.TemporaryDirectory() as temporary:
            output_root = Path(temporary)
            manifest = _recoverable_manifest(output_root)
            with patch.object(
                gradio_app,
                "GRADIO_OUTPUT_DIR",
                output_root,
            ):
                updates = gradio_app.refresh_recovery_panel("en")

        self.assertTrue(updates[0]["visible"])
        self.assertEqual(updates[2]["value"], str(manifest.resolve()))
        for value in (
            "e2fgvi_hq",
            "source_faithful",
            "standard",
            "low",
            "uhd",
            "high",
            "auto",
        ):
            self.assertIn(value, updates[5])
        for gate in updates[6:9]:
            self.assertTrue(gate["visible"])
            self.assertFalse(gate["value"])

    def test_resume_adapter_passes_only_current_explicit_acceptances(self):
        requests = []

        class _Pipeline:
            def __init__(self, *, event_callback):
                self.event_callback = event_callback

            def run(self, request):
                requests.append(request)
                return BatchResult(
                    batch_id="test",
                    batch_dir=request.recovery_manifest.parent,
                    manifest_path=request.recovery_manifest,
                    outputs=(),
                    failures=(),
                    warnings=(),
                )

        with tempfile.TemporaryDirectory() as temporary:
            manifest = _recoverable_manifest(Path(temporary))
            with patch.object(gradio_app, "BatchPipeline", _Pipeline):
                updates = list(
                    gradio_app.resume_interrupted_batch(
                        str(manifest),
                        "en",
                        True,
                        True,
                        True,
                        progress=None,
                    )
                )

        self.assertEqual(len(requests), 1)
        request = requests[0]
        self.assertEqual(request.recovery_manifest, manifest.resolve())
        self.assertTrue(request.recovery_accept_noncommercial_terms)
        self.assertTrue(request.recovery_accept_nvidia_terms)
        self.assertTrue(request.recovery_accept_unresolved_licenses)
        self.assertFalse(updates[-1][3]["visible"])

    def test_dismiss_marks_abandoned_without_deleting_user_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            output_root = Path(temporary)
            manifest = _recoverable_manifest(output_root)
            existing = manifest.parent / "finished.mp4"
            existing.write_bytes(b"finished")
            with patch.object(
                gradio_app,
                "GRADIO_OUTPUT_DIR",
                output_root,
            ):
                updates = gradio_app.dismiss_interrupted_batch(
                    str(manifest),
                    "de",
                )

            self.assertTrue(existing.exists())
            self.assertEqual(load_batch_state(manifest)["status"], "abandoned")
            self.assertEqual(list_recoverable_batches(output_root), [])
            self.assertFalse(updates[0]["visible"])
            self.assertIn("nicht gelöscht", updates[-1])


if __name__ == "__main__":
    unittest.main()
