from __future__ import annotations

import tempfile
import threading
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
from framemend.pipeline import BatchEvent, BatchResult
from framemend.web_i18n import tr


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
        self.assertFalse(gradio_app._RECOVERY_RUN_LOCK.locked())

    def tearDown(self):
        gradio_app._BATCH_CANCEL_EVENT.clear()
        if gradio_app._RECOVERY_RUN_LOCK.locked():
            gradio_app._RECOVERY_RUN_LOCK.release()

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

    def test_unblend_recovery_asks_for_no_model_acknowledgment(self):
        with tempfile.TemporaryDirectory() as temporary:
            output_root = Path(temporary)
            manifest = _recoverable_manifest(output_root)
            state = load_batch_state(manifest)
            state["settings"].update(
                cleaner="unblend",
                denoise_strength=None,
                upscale_target=None,
            )
            write_batch_state(manifest, state)
            with patch.object(gradio_app, "GRADIO_OUTPUT_DIR", output_root):
                updates = gradio_app.refresh_recovery_panel("en")

        self.assertIn("unblend", updates[5])
        self.assertIn(tr("en", "recovery_requirements_none"), updates[5])
        for gate in updates[6:9]:
            self.assertFalse(gate["visible"])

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

    def test_multi_item_resume_publishes_only_outputs_from_this_attempt(self):
        class _Pipeline:
            def __init__(self, *, event_callback):
                self.event_callback = event_callback

            def run(self, request):
                batch_dir = request.recovery_manifest.parent
                prior_outputs = tuple(
                    batch_dir / f"prior_{index}.mp4" for index in range(2)
                )
                new_outputs = tuple(
                    batch_dir / f"new_{index}.mp4" for index in range(2)
                )
                for output in (*prior_outputs, *new_outputs):
                    output.write_bytes(output.name.encode("utf-8"))
                self.event_callback(
                    BatchEvent(
                        kind="batch_started",
                        message="recovery validation complete",
                        total_items=6,
                    )
                )
                for index, output in enumerate(new_outputs, start=3):
                    self.event_callback(
                        BatchEvent(
                            kind="output_ready",
                            message=f"Saved {output.name}",
                            item_index=index,
                            total_items=6,
                            output_path=output,
                            stage="clean",
                        )
                    )
                failures = tuple(
                    f"source_{index}.mp4: source changed or is missing"
                    for index in range(6)
                )
                return BatchResult(
                    batch_id="test",
                    batch_dir=batch_dir,
                    manifest_path=request.recovery_manifest,
                    outputs=(*prior_outputs, *new_outputs),
                    failures=failures,
                    warnings=(),
                )

        with tempfile.TemporaryDirectory() as temporary:
            manifest = _recoverable_manifest(Path(temporary))
            with patch.object(gradio_app, "BatchPipeline", _Pipeline):
                updates = list(
                    gradio_app.resume_interrupted_batch_from_ui(
                        str(manifest),
                        "en",
                        True,
                        True,
                        True,
                        progress=None,
                    )
                )

        published_updates = [update[0] for update in updates]
        published_names = {
            Path(output).name
            for outputs in published_updates
            for output in outputs
        }
        self.assertEqual(published_names, {"new_0.mp4", "new_1.mp4"})
        self.assertEqual(
            [Path(output).name for output in published_updates[-1]],
            ["new_0.mp4", "new_1.mp4"],
        )
        self.assertNotIn("prior_0.mp4", published_names)
        self.assertTrue(
            any(
                "only unfinished work will run" in update[2]
                for update in updates
            )
        )
        self.assertIn("source_0.mp4", updates[-1][2])
        self.assertIn("(+3 more; see batch_state.json)", updates[-1][2])
        self.assertLess(len(updates[-1][2]), 1000)

    def test_duplicate_resume_is_rejected_by_server_side_lock(self):
        started = threading.Event()
        release = threading.Event()
        calls: list[object] = []
        first_updates: list[tuple[object, ...]] = []

        class _BlockingPipeline:
            def __init__(self, *, event_callback):
                self.event_callback = event_callback

            def run(self, request):
                calls.append(request)
                started.set()
                if not release.wait(timeout=5):
                    raise TimeoutError("test did not release recovery pipeline")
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

            def consume_first() -> None:
                first_updates.extend(
                    gradio_app.resume_interrupted_batch_from_ui(
                        str(manifest),
                        "en",
                        True,
                        True,
                        True,
                        progress=None,
                    )
                )

            with patch.object(
                gradio_app,
                "BatchPipeline",
                _BlockingPipeline,
            ):
                worker = threading.Thread(target=consume_first, daemon=True)
                worker.start()
                self.assertTrue(started.wait(timeout=2))
                duplicate_updates = list(
                    gradio_app.resume_interrupted_batch_from_ui(
                        str(manifest),
                        "en",
                        True,
                        True,
                        True,
                        progress=None,
                    )
                )
                self.assertEqual(len(calls), 1)
                self.assertEqual(duplicate_updates[-1][0], [])
                self.assertIn(
                    "another recovery run is already active",
                    duplicate_updates[-1][2],
                )
                release.set()
                worker.join(timeout=5)

        self.assertFalse(worker.is_alive())
        self.assertTrue(first_updates)
        self.assertEqual(len(calls), 1)
        self.assertFalse(gradio_app._RECOVERY_RUN_LOCK.locked())

    def test_recovery_controls_disable_and_restore_as_one_group(self):
        started = gradio_app._recovery_processing_started("en")
        finished = gradio_app._recovery_processing_finished("en")

        self.assertFalse(started[0]["interactive"])
        self.assertTrue(started[1]["interactive"])
        for update in started[2:]:
            self.assertFalse(update["interactive"])

        self.assertTrue(finished[0]["interactive"])
        self.assertFalse(finished[1]["interactive"])
        for update in finished[2:]:
            self.assertTrue(update["interactive"])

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
