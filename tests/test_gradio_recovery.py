import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import gradio_app
from sorawm.batch_recovery import (
    BATCH_STATE_FILENAME,
    load_batch_state,
)
from sorawm.nvidia_vsr import NvidiaVSROutcome
from sorawm.schemas import (
    NvidiaCleanupMode,
    NvidiaCleanupStrength,
    NvidiaCodec,
    OutputQuality,
    PostProcess,
)
from sorawm.web_i18n import tr


class _ProgressRecorder:
    def __init__(self):
        self.calls = []

    def __call__(self, value, *, desc=""):
        self.calls.append((value, desc))


class _InterruptSecondCleaner:
    def __init__(self):
        self.calls = []

    def run(self, input_path, output_path, **kwargs):
        self.calls.append(Path(input_path).name)
        if len(self.calls) == 2:
            raise KeyboardInterrupt("forced test interruption")
        Path(output_path).write_bytes(b"first clean output")


class _RecordingCleaner:
    def __init__(self):
        self.calls = []

    def run(self, input_path, output_path, **kwargs):
        self.calls.append(Path(input_path).name)
        Path(output_path).write_bytes(
            f"cleaned {Path(input_path).name}".encode()
        )


class GradioRecoveryIntegrationTests(unittest.TestCase):
    def tearDown(self):
        gradio_app._BATCH_CANCEL_EVENT.clear()

    def test_successful_batch_writes_exact_complete_manifest(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "clip.mp4"
            source.write_bytes(b"source")
            cleaner = _RecordingCleaner()
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=cleaner,
                ),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(source)],
                        output_quality=OutputQuality.SOURCE_FAITHFUL.value,
                        progress=_ProgressRecorder(),
                    )
                )

            output_dir = Path(updates[-1][1])
            manifest = load_batch_state(output_dir / BATCH_STATE_FILENAME)
            self.assertEqual(manifest["status"], "complete")
            self.assertFalse(manifest["cancelled"])
            self.assertEqual(manifest["pending_work"], [])
            self.assertEqual(
                manifest["settings"]["output_quality"],
                OutputQuality.SOURCE_FAITHFUL.value,
            )
            self.assertEqual(manifest["items"][0]["source"]["path"], str(source))
            self.assertEqual(manifest["items"][0]["clean_state"], "complete")
            self.assertEqual(len(manifest["completed_validations"]), 1)

    def test_manual_resume_revalidates_complete_file_and_retries_only_interrupted(
        self,
    ):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            sources = []
            for name in ("one.mp4", "two.mp4"):
                source = root / name
                source.write_bytes(name.encode())
                sources.append(source)
            first_cleaner = _InterruptSecondCleaner()
            output_root = root / "outputs"
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", output_root),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=first_cleaner,
                ),
            ):
                generator = gradio_app.process_batch_videos(
                    [str(path) for path in sources],
                    progress=_ProgressRecorder(),
                )
                with self.assertRaises(KeyboardInterrupt):
                    list(generator)

            manifest_path = next(
                output_root.glob(f"processed_*/{BATCH_STATE_FILENAME}")
            )
            interrupted = load_batch_state(manifest_path)
            self.assertEqual(
                [item["clean_state"] for item in interrupted["items"]],
                ["complete", "running"],
            )

            resume_cleaner = _RecordingCleaner()
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", output_root),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=resume_cleaner,
                ),
            ):
                updates = list(
                    gradio_app.resume_interrupted_batch(
                        str(manifest_path),
                        "en",
                        progress=_ProgressRecorder(),
                    )
                )

            self.assertEqual(resume_cleaner.calls, ["two.mp4"])
            self.assertEqual(
                [Path(path).name for path in updates[-1][0]],
                ["one_clean.mp4", "two_clean.mp4"],
            )
            resumed = load_batch_state(manifest_path)
            self.assertEqual(resumed["status"], "complete")
            self.assertEqual(resumed["pending_work"], [])
            self.assertFalse(updates[-1][3]["visible"])

    def test_dismiss_hides_panel_without_deleting_batch_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "clip.mp4"
            source.write_bytes(b"source")
            output_root = root / "outputs"
            cleaner = _InterruptSecondCleaner()
            # Force its first invocation to be the interrupting second call.
            cleaner.calls.append("prior")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", output_root),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=cleaner,
                ),
            ):
                with self.assertRaises(KeyboardInterrupt):
                    list(
                        gradio_app.process_batch_videos(
                            [str(source)],
                            progress=_ProgressRecorder(),
                        )
                    )
                manifest_path = next(
                    output_root.glob(f"processed_*/{BATCH_STATE_FILENAME}")
                )
                batch_dir = manifest_path.parent
                user_file = batch_dir / "keep-me.txt"
                user_file.write_text("keep", encoding="utf-8")

                panel, selector, status = (
                    gradio_app.dismiss_interrupted_batch(
                        str(manifest_path),
                        "de",
                    )
                )

            self.assertFalse(panel["visible"])
            self.assertIsNone(selector["value"])
            self.assertEqual(user_file.read_text(encoding="utf-8"), "keep")
            self.assertEqual(load_batch_state(manifest_path)["status"], "abandoned")
            self.assertEqual(status, tr("de", "recovery_dismissed"))

    def test_nvidia_resume_keeps_clean_masters_and_retries_only_interrupted_job(
        self,
    ):
        def interrupt_second_job(
            jobs,
            *,
            event_callback=None,
            cancel_event=None,
        ):
            first_job, _second_job = jobs
            first_job.output_path.write_bytes(b"first NVIDIA output")
            yield NvidiaVSROutcome(
                job=first_job,
                output_path=first_job.output_path,
            )
            raise KeyboardInterrupt("forced NVIDIA interruption")

        resumed_jobs = []

        def finish_pending_job(
            jobs,
            *,
            event_callback=None,
            cancel_event=None,
        ):
            for job in jobs:
                resumed_jobs.append(job)
                job.output_path.write_bytes(b"resumed NVIDIA output")
                yield NvidiaVSROutcome(job=job, output_path=job.output_path)

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            sources = []
            for name in ("one.mp4", "two.mp4"):
                source = root / name
                source.write_bytes(name.encode())
                sources.append(source)
            output_root = root / "outputs"
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", output_root),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=_RecordingCleaner(),
                ),
                patch.object(gradio_app.processor, "release"),
                patch.object(gradio_app, "_prepare_postprocess_runtime"),
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    return_value=(
                        True,
                        SimpleNamespace(
                            width=1280,
                            height=704,
                            short_edge=704,
                            long_edge=1280,
                        ),
                    ),
                ),
                patch(
                    "sorawm.nvidia_vsr.run_nvidia_vsr_batch",
                    side_effect=interrupt_second_job,
                ),
            ):
                with self.assertRaises(KeyboardInterrupt):
                    list(
                        gradio_app.process_batch_videos(
                            [str(path) for path in sources],
                            postprocess=PostProcess.NVIDIA_VSR.value,
                            nvidia_cleanup=NvidiaCleanupMode.DENOISE.value,
                            nvidia_cleanup_strength=(
                                NvidiaCleanupStrength.HIGH.value
                            ),
                            nvidia_upscale_enabled=True,
                            nvidia_codec=NvidiaCodec.HEVC.value,
                            accept_nvidia_terms=True,
                            progress=_ProgressRecorder(),
                        )
                    )

            manifest_path = next(
                output_root.glob(f"processed_*/{BATCH_STATE_FILENAME}")
            )
            interrupted = load_batch_state(manifest_path)
            self.assertEqual(
                [item["clean_state"] for item in interrupted["items"]],
                ["complete", "complete"],
            )
            self.assertEqual(
                [item["nvidia_state"] for item in interrupted["items"]],
                ["complete", "running"],
            )
            self.assertEqual(
                interrupted["settings"]["nvidia_cleanup"],
                NvidiaCleanupMode.DENOISE.value,
            )
            self.assertEqual(
                interrupted["settings"]["nvidia_cleanup_strength"],
                NvidiaCleanupStrength.HIGH.value,
            )
            self.assertTrue(
                interrupted["settings"]["nvidia_upscale_enabled"]
            )
            self.assertEqual(
                interrupted["settings"]["nvidia_codec"],
                NvidiaCodec.HEVC.value,
            )

            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", output_root),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                ) as get_cleaner,
                patch.object(gradio_app.processor, "release"),
                patch.object(gradio_app, "_prepare_postprocess_runtime"),
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    return_value=(
                        True,
                        SimpleNamespace(
                            width=1280,
                            height=704,
                            short_edge=704,
                            long_edge=1280,
                        ),
                    ),
                ),
                patch(
                    "sorawm.nvidia_vsr.run_nvidia_vsr_batch",
                    side_effect=finish_pending_job,
                ),
            ):
                updates = list(
                    gradio_app.resume_interrupted_batch(
                        str(manifest_path),
                        "en",
                        progress=_ProgressRecorder(),
                    )
                )

            get_cleaner.assert_not_called()
            self.assertEqual(
                [job.input_path.name for job in resumed_jobs],
                ["two_clean.mp4"],
            )
            self.assertEqual(resumed_jobs[0].cleanup_mode, "denoise")
            self.assertEqual(resumed_jobs[0].cleanup_strength, "high")
            self.assertTrue(resumed_jobs[0].upscale_enabled)
            self.assertEqual(resumed_jobs[0].codec, "hevc")
            self.assertEqual(
                {
                    Path(path).name
                    for path in updates[-1][0]
                },
                {
                    "one_clean.mp4",
                    "two_clean.mp4",
                    "one_clean_denoised_upscaled.mp4",
                    "two_clean_denoised_upscaled.mp4",
                },
            )
            self.assertIn(
                tr(
                    "en",
                    "batch_upscale_summary",
                    completed=2,
                    total=2,
                ),
                updates[-1][2],
            )
            resumed = load_batch_state(manifest_path)
            self.assertEqual(resumed["status"], "complete")
            self.assertEqual(
                [item["nvidia_state"] for item in resumed["items"]],
                ["complete", "complete"],
            )

    def test_processing_button_states_and_single_stop_click(self):
        process, stop = gradio_app._processing_started("en")
        self.assertFalse(process["interactive"])
        self.assertTrue(stop["interactive"])

        status, stopping = gradio_app.request_batch_cancel_controls("en")
        self.assertIn("Stop requested", status)
        self.assertFalse(stopping["interactive"])
        self.assertEqual(stopping["value"], tr("en", "stopping_button"))

        process, stop = gradio_app._processing_finished("en")
        self.assertTrue(process["interactive"])
        self.assertFalse(stop["interactive"])


if __name__ == "__main__":
    unittest.main()
