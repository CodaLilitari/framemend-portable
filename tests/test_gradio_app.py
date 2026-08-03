import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient
from gradio.routes import App

_YOLO_CONFIG_ROOT = (
    Path(__file__).resolve().parents[1] / "gradio_outputs" / ".ultralytics"
)
(_YOLO_CONFIG_ROOT / "Ultralytics").mkdir(parents=True, exist_ok=True)
os.environ.setdefault("YOLO_CONFIG_DIR", str(_YOLO_CONFIG_ROOT))

import gradio_app  # noqa: E402
from sorawm.core import AudioMergeError  # noqa: E402
from sorawm.nvidia_vsr import NvidiaVSRJob, NvidiaVSROutcome  # noqa: E402
from sorawm.schemas import (  # noqa: E402
    CleanerType,
    MaskCoverage,
    NvidiaCleanupMode,
    NvidiaCleanupStrength,
    NvidiaCodec,
    NvidiaVSRQuality,
    NvidiaVSRTarget,
    OutputQuality,
    PostProcess,
)
from sorawm.web_i18n import tr, validate_translations  # noqa: E402


class _ProgressRecorder:
    def __init__(self):
        self.calls = []

    def __call__(self, value, desc=None):
        self.calls.append((value, desc))


class _FakeClock:
    def __init__(self, value: float = 0.0):
        self.value = value

    def __call__(self) -> float:
        return self.value


class _SuccessfulCleaner:
    def run(
        self,
        input_path,
        output_path,
        progress_callback=None,
        output_quality=None,
        mask_coverage=None,
        cancel_event=None,
    ):
        output_path.write_bytes(f"clean:{input_path.name}".encode())
        if progress_callback:
            progress_callback(100)


class _MixedCleaner:
    def run(
        self,
        input_path,
        output_path,
        progress_callback=None,
        output_quality=None,
        mask_coverage=None,
        cancel_event=None,
    ):
        if input_path.stem == "fails":
            raise RuntimeError("simulated failure")
        if input_path.stem == "audio":
            recovery_path = output_path.parent / f"temp_{output_path.name}"
            recovery_path.write_bytes(b"clean video without audio")
            raise AudioMergeError(
                recovery_path,
                RuntimeError("simulated audio failure"),
            )
        output_path.write_bytes(b"clean video")
        if progress_callback:
            progress_callback(100)


class GradioAppTests(unittest.TestCase):
    def test_nvidia_console_reporter_waits_for_validated_outcomes(self):
        first = NvidiaVSRJob(
            token="first",
            input_path=Path("one_clean.mp4"),
            output_path=Path("one_clean_upscaled.mp4"),
            target="uhd",
            quality="high_bitrate_high",
        )
        second = NvidiaVSRJob(
            token="second",
            input_path=Path("two_clean.mp4"),
            output_path=Path("two_clean_upscaled.mp4"),
            target="uhd",
            quality="high_bitrate_high",
        )
        clock = _FakeClock()
        lines = []
        reporter = gradio_app._NvidiaVSRConsoleReporter(
            [first, second],
            Path("C:/outputs"),
            clock=clock,
            emit=lines.append,
        )

        reporter.start()
        reporter.handle_event(
            {
                "event": "ready",
                "total": 2,
                "encoder": "h264_nvenc",
                "derivative": "lossy",
            }
        )
        clock.value = 1
        reporter.handle_event(
            {
                "event": "item_start",
                "token": "first",
                "index": 1,
                "total": 2,
                "input_width": 1280,
                "input_height": 704,
                "output_width": 3840,
                "output_height": 2112,
                "quality": "high_bitrate_high",
            }
        )
        reporter.handle_event(
            {
                "event": "heartbeat",
                "token": "first",
                "elapsed_seconds": 60,
            }
        )
        reporter.handle_event(
            {
                "event": "heartbeat",
                "token": "first",
                "elapsed_seconds": 75,
            }
        )
        reporter.handle_event(
            {
                "event": "item_complete",
                "token": "first",
                "index": 1,
                "total": 2,
                "frames": 300,
                "encoder": "h264_nvenc",
                "derivative": "lossy",
            }
        )
        self.assertFalse(any("] DONE" in line for line in lines))

        clock.value = 138
        reporter.report_outcome(
            NvidiaVSROutcome(
                job=first,
                output_path=first.output_path,
            )
        )
        clock.value = 140
        reporter.handle_event(
            {
                "event": "item_start",
                "token": "second",
                "index": 2,
                "total": 2,
                "input_width": 1280,
                "input_height": 704,
                "output_width": 3840,
                "output_height": 2112,
                "quality": "high_bitrate_high",
            }
        )
        clock.value = 154
        reporter.report_outcome(
            NvidiaVSROutcome(
                job=second,
                error="mux validation\nfailed",
            )
        )
        clock.value = 155
        reporter.finish()

        self.assertIn(
            "[NVIDIA VSR] START | items=2 | target=uhd "
            '| quality=high_bitrate_high | output="C:\\outputs"',
            lines,
        )
        self.assertTrue(
            any(
                "[1/2] START" in line
                and "1280x704 -> 3840x2112" in line
                for line in lines
            )
        )
        self.assertTrue(
            any(
                "[1/2] DONE" in line
                and "encoder=h264_nvenc" in line
                and "frames=300" in line
                and "elapsed=02:17" in line
                for line in lines
            )
        )
        self.assertTrue(
            any(
                "[2/2] FAIL" in line
                and 'error="mux validation failed"' in line
                and "elapsed=00:14" in line
                for line in lines
            )
        )
        self.assertEqual(
            sum("[1/2] ACTIVE" in line for line in lines),
            1,
        )
        self.assertTrue(
            any(
                "SUMMARY | done=1 | failed=1 | missing=0 | total=2" in line
                for line in lines
            )
        )

    def test_nvidia_console_reporter_handles_failure_before_item_start(self):
        job = NvidiaVSRJob(
            token="one",
            input_path=Path("one_clean.mp4"),
            output_path=Path("one_clean_upscaled.mp4"),
        )
        lines = []
        reporter = gradio_app._NvidiaVSRConsoleReporter(
            [job],
            Path("C:/outputs"),
            clock=_FakeClock(),
            emit=lines.append,
        )

        reporter.start()
        reporter.report_outcome(
            NvidiaVSROutcome(job=job, error="preparation failed")
        )
        reporter.finish()

        self.assertTrue(
            any(
                "[1/1] FAIL" in line
                and "elapsed=n/a" in line
                and "preparation failed" in line
                for line in lines
            )
        )

    def test_nvidia_console_reporter_tolerates_malformed_ready_total(self):
        job = NvidiaVSRJob(
            token="one",
            input_path=Path("one_clean.mp4"),
            output_path=Path("one_clean_upscaled.mp4"),
        )
        lines = []
        reporter = gradio_app._NvidiaVSRConsoleReporter(
            [job],
            Path("C:/outputs"),
            clock=_FakeClock(),
            emit=lines.append,
        )

        reporter.start()
        reporter.handle_event(
            {
                "event": "ready",
                "total": "not-a-number",
                "encoder": "h264_nvenc",
            }
        )
        reporter.handle_event(
            {
                "event": "item_start",
                "token": "one",
                "input_width": float("inf"),
                "input_height": 704,
                "output_width": 3840,
                "output_height": 2112,
            }
        )

        self.assertTrue(
            any("[NVIDIA VSR] READY | items=1" in line for line in lines)
        )
        self.assertTrue(any("size=n/a" in line for line in lines))

    def test_nvidia_console_reporter_ignores_unknown_and_reports_missing(self):
        first = NvidiaVSRJob(
            token="first",
            input_path=Path("one_clean.mp4"),
            output_path=Path("one_clean_upscaled.mp4"),
        )
        second = NvidiaVSRJob(
            token="second",
            input_path=Path("two_clean.mp4"),
            output_path=Path("two_clean_upscaled.mp4"),
        )
        unknown = NvidiaVSRJob(
            token="unknown",
            input_path=Path("unknown_clean.mp4"),
            output_path=Path("unknown_clean_upscaled.mp4"),
        )
        lines = []
        reporter = gradio_app._NvidiaVSRConsoleReporter(
            [first, second],
            Path("C:/outputs"),
            clock=_FakeClock(),
            emit=lines.append,
        )

        reporter.start()
        reporter.handle_event(
            {
                "event": "item_start",
                "token": "first",
                "input_width": 1280,
                "input_height": 704,
                "output_width": 3840,
                "output_height": 2112,
            }
        )
        reporter.handle_event(
            {
                "event": "item_start",
                "token": "first",
                "input_width": 1,
                "input_height": 1,
                "output_width": 2,
                "output_height": 2,
            }
        )
        reporter.report_outcome(
            NvidiaVSROutcome(job=first, output_path=first.output_path)
        )
        reporter.report_outcome(
            NvidiaVSROutcome(job=unknown, output_path=unknown.output_path)
        )
        reporter.finish()

        self.assertTrue(
            any(
                "[1/2] DONE" in line and "size=3840x2112" in line
                for line in lines
            )
        )
        self.assertTrue(
            any("IGNORED | token=unknown" in line for line in lines)
        )
        self.assertTrue(
            any(
                "SUMMARY | done=1 | failed=0 | missing=1 | total=2" in line
                for line in lines
            )
        )

    def test_mask_coverage_is_localized_and_defaults_to_standard(self):
        components = gradio_app.demo.get_config_file()["components"]
        mask_radios = [
            component
            for component in components
            if component["type"] == "radio"
            and component["props"].get("label") == "Mask coverage"
        ]
        self.assertEqual(len(mask_radios), 1)
        self.assertEqual(
            mask_radios[0]["props"]["value"],
            MaskCoverage.STANDARD.value,
        )

        expected_values = [
            MaskCoverage.CONSERVATIVE.value,
            MaskCoverage.STANDARD.value,
            MaskCoverage.WIDER.value,
        ]
        for language in ("en", "ru", "uk", "de", "cho"):
            with self.subTest(language=language):
                choices = gradio_app._mask_coverage_choices(language)
                self.assertEqual(
                    [value for _, value in choices],
                    expected_values,
                )
                updates = gradio_app.update_ui_language(
                    language,
                    CleanerType.LAMA.value,
                    "source_faithful",
                    False,
                    PostProcess.NONE.value,
                    MaskCoverage.WIDER.value,
                )
                mask_update = updates[-1]
                self.assertEqual(
                    mask_update["value"],
                    MaskCoverage.WIDER.value,
                )
                self.assertEqual(
                    mask_update["label"],
                    tr(language, "mask_coverage_label"),
                )

    def test_watermark_removal_defaults_on_and_localizes_without_resetting(self):
        components = gradio_app.demo.get_config_file()["components"]
        removal_checkboxes = [
            component
            for component in components
            if component["type"] == "checkbox"
            and component["props"].get("label") == "Remove watermarks"
        ]
        self.assertEqual(len(removal_checkboxes), 1)
        self.assertTrue(removal_checkboxes[0]["props"]["value"])

        for language in ("en", "ru", "uk", "de", "cho"):
            with self.subTest(language=language):
                updates = gradio_app.update_ui_language(
                    language,
                    current_watermark_removal=False,
                )
                removal_update = updates[-2]
                self.assertFalse(removal_update["value"])
                self.assertEqual(
                    removal_update["label"],
                    tr(language, "watermark_removal_label"),
                )
                self.assertEqual(
                    removal_update["info"],
                    tr(language, "watermark_removal_info"),
                )

        disabled = gradio_app._processing_mode_controls(
            False,
            PostProcess.NONE.value,
        )
        self.assertTrue(all(not update["interactive"] for update in disabled[:4]))
        self.assertEqual(
            disabled[4]["value"],
            PostProcess.NVIDIA_VSR.value,
        )
        self.assertFalse(disabled[4]["interactive"])
        self.assertTrue(all(update["visible"] for update in disabled[5:8]))
        self.assertIn("NVIDIA-only processing", disabled[8])

        modern_disabled = gradio_app._processing_mode_controls(
            False,
            PostProcess.NONE.value,
            "en",
            OutputQuality.SOURCE_FAITHFUL.value,
            CleanerType.LAMA.value,
            NvidiaCleanupMode.OFF.value,
            False,
        )
        self.assertEqual(len(modern_disabled), 5)
        self.assertTrue(
            all(not update["interactive"] for update in modern_disabled[:4])
        )
        self.assertIn("at least one action", modern_disabled[-1])

    def test_nvidia_controls_are_opt_in_and_locales_keep_stable_values(self):
        components = gradio_app.demo.get_config_file()["components"]
        postprocess_radios = [
            component
            for component in components
            if component["type"] == "radio"
            and component["props"].get("label") == "Optional post-process"
        ]
        self.assertEqual(postprocess_radios, [])

        def component_with_label(component_type, label):
            matches = [
                component
                for component in components
                if component["type"] == component_type
                and component["props"].get("label") == label
            ]
            self.assertEqual(len(matches), 1)
            return matches[0]["props"]

        cleanup = component_with_label(
            "radio",
            tr("en", "nvidia_cleanup_label"),
        )
        strength = component_with_label(
            "dropdown",
            tr("en", "nvidia_strength_label"),
        )
        upscale = component_with_label(
            "checkbox",
            tr("en", "nvidia_upscale_label"),
        )
        target = component_with_label(
            "dropdown",
            tr("en", "nvidia_target_label"),
        )
        quality = component_with_label(
            "dropdown",
            tr("en", "nvidia_quality_label"),
        )
        codec = component_with_label(
            "dropdown",
            tr("en", "nvidia_codec_label"),
        )
        self.assertEqual(cleanup["value"], NvidiaCleanupMode.OFF.value)
        self.assertEqual(strength["value"], NvidiaCleanupStrength.LOW.value)
        self.assertFalse(strength["visible"])
        self.assertFalse(upscale["value"])
        self.assertEqual(target["value"], NvidiaVSRTarget.UHD.value)
        self.assertFalse(target["visible"])
        self.assertEqual(quality["value"], NvidiaVSRQuality.HIGH.value)
        self.assertFalse(quality["visible"])
        self.assertEqual(codec["value"], NvidiaCodec.AUTO.value)
        self.assertFalse(codec["visible"])

        for language in ("en", "ru", "uk", "de", "cho"):
            with self.subTest(language=language):
                choices = gradio_app._postprocess_choices(language)
                self.assertEqual(
                    [value for _, value in choices],
                    [
                        PostProcess.NONE.value,
                        PostProcess.NVIDIA_VSR.value,
                    ],
                )
                self.assertEqual(
                    choices[1][0],
                    tr(language, "postprocess_nvidia"),
                )

                updates = gradio_app.update_ui_language(
                    language,
                    CleanerType.LAMA.value,
                    "source_faithful",
                    False,
                    PostProcess.NVIDIA_VSR.value,
                )
                postprocess_update = updates[5]
                self.assertEqual(
                    postprocess_update["value"],
                    PostProcess.NVIDIA_VSR.value,
                )
                self.assertEqual(
                    postprocess_update["label"],
                    tr(language, "postprocess_label"),
                )
                self.assertEqual(
                    [value for _, value in gradio_app._nvidia_target_choices(language)],
                    [target.value for target in NvidiaVSRTarget],
                )
                self.assertEqual(
                    [value for _, value in gradio_app._nvidia_quality_choices(language)],
                    [quality.value for quality in NvidiaVSRQuality],
                )
                self.assertEqual(
                    updates[6]["value"],
                    NvidiaVSRTarget.UHD.value,
                )
                self.assertEqual(
                    updates[7]["value"],
                    NvidiaVSRQuality.HIGH.value,
                )
                self.assertEqual(
                    updates[14]["value"],
                    tr(language, "stop_button"),
                )
                modern_updates = gradio_app.update_ui_language(
                    language,
                    current_nvidia_cleanup=NvidiaCleanupMode.DEBLUR.value,
                    current_nvidia_cleanup_strength=(
                        NvidiaCleanupStrength.HIGH.value
                    ),
                    current_nvidia_upscale_enabled=True,
                    current_nvidia_codec=NvidiaCodec.HEVC.value,
                )
                cleanup_update, strength_update, upscale_update, codec_update = (
                    modern_updates[-4:]
                )
                self.assertEqual(
                    cleanup_update["value"],
                    NvidiaCleanupMode.DEBLUR.value,
                )
                self.assertEqual(
                    strength_update["value"],
                    NvidiaCleanupStrength.HIGH.value,
                )
                self.assertTrue(strength_update["visible"])
                self.assertTrue(upscale_update["value"])
                self.assertEqual(codec_update["value"], NvidiaCodec.HEVC.value)
                self.assertTrue(codec_update["visible"])

        stop_buttons = [
            component
            for component in components
            if component["type"] == "button"
            and component["props"].get("variant") == "stop"
        ]
        self.assertEqual(len(stop_buttons), 1)
        self.assertEqual(
            stop_buttons[0]["props"]["value"],
            tr("en", "stop_button"),
        )
        hidden_updates = gradio_app._nvidia_control_visibility(
            NvidiaCleanupMode.OFF.value,
            False,
        )
        visible_updates = gradio_app._nvidia_control_visibility(
            NvidiaCleanupMode.DENOISE.value,
            True,
        )
        self.assertTrue(all(update["visible"] is False for update in hidden_updates))
        self.assertTrue(all(update["visible"] is True for update in visible_updates))

    def test_nvidia_rc8_choices_are_localized_and_keep_stable_values(self):
        for language in ("en", "ru", "uk", "de", "cho"):
            with self.subTest(language=language):
                quality_choices = gradio_app._nvidia_quality_choices(language)
                self.assertEqual(
                    [value for _, value in quality_choices],
                    [quality.value for quality in NvidiaVSRQuality],
                )
                cleanup_choices = gradio_app._nvidia_cleanup_choices(language)
                self.assertEqual(
                    [value for _, value in cleanup_choices],
                    [mode.value for mode in NvidiaCleanupMode],
                )
                strength_choices = gradio_app._nvidia_strength_choices(language)
                self.assertEqual(
                    [value for _, value in strength_choices],
                    [strength.value for strength in NvidiaCleanupStrength],
                )
                codec_choices = gradio_app._nvidia_codec_choices(language)
                self.assertEqual(
                    [value for _, value in codec_choices],
                    [codec.value for codec in NvidiaCodec],
                )
                for label, _ in (
                    quality_choices
                    + cleanup_choices
                    + strength_choices
                    + codec_choices
                ):
                    self.assertTrue(label.strip())

    def test_stop_request_sets_out_of_band_event_and_returns_localized_status(self):
        gradio_app._BATCH_CANCEL_EVENT.clear()
        try:
            status = gradio_app.request_batch_cancel("de")
            self.assertTrue(gradio_app._BATCH_CANCEL_EVENT.is_set())
            self.assertEqual(status, tr("de", "cancel_requested"))
        finally:
            gradio_app._BATCH_CANCEL_EVENT.clear()

    def test_stop_clicked_after_ui_start_is_not_erased_by_queued_batch(self):
        gradio_app._BATCH_CANCEL_EVENT.set()
        self.addCleanup(gradio_app._BATCH_CANCEL_EVENT.clear)
        process_update, stop_update = gradio_app._processing_started("en")
        self.assertFalse(gradio_app._BATCH_CANCEL_EVENT.is_set())
        self.assertFalse(process_update["interactive"])
        self.assertTrue(stop_update["interactive"])
        gradio_app.request_batch_cancel("en")

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "queued.mp4"
            source.write_bytes(b"source")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                ) as get_cleaner,
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(source)],
                        progress=_ProgressRecorder(),
                    )
                )

            get_cleaner.assert_not_called()
            manifest = next(
                (root / "outputs").glob("processed_*/batch_state.json")
            )
            self.assertEqual(
                gradio_app.load_batch_state(manifest)["status"],
                "cancelled",
            )
            self.assertEqual(updates[-1][0], [])
            self.assertIn(tr("en", "batch_cancelled"), updates[-1][2])

    def test_stop_interrupts_active_clean_item_and_removes_partial_output(self):
        class CancellingCleaner:
            def run(
                self,
                input_path,
                output_path,
                progress_callback=None,
                cancel_event=None,
                **kwargs,
            ):
                self.cancel_event = cancel_event
                Path(output_path).write_bytes(b"partial output")
                cancel_event.set()
                progress_callback(25)

        gradio_app._BATCH_CANCEL_EVENT.clear()
        self.addCleanup(gradio_app._BATCH_CANCEL_EVENT.clear)
        cleaner = CancellingCleaner()
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "active.mp4"
            source.write_bytes(b"source")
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
                        progress=_ProgressRecorder(),
                    )
                )

            self.assertIs(
                cleaner.cancel_event,
                gradio_app._BATCH_CANCEL_EVENT,
            )
            manifest_path = next(
                (root / "outputs").glob("processed_*/batch_state.json")
            )
            manifest = gradio_app.load_batch_state(manifest_path)
            item = manifest["items"][0]
            self.assertEqual(manifest["status"], "cancelled")
            self.assertEqual(item["clean_state"], "interrupted")
            self.assertFalse(Path(item["intended_outputs"]["clean"]).exists())
            self.assertEqual(manifest["failures"], [])
            self.assertEqual(updates[-1][0], [])

    def test_model_pack_download_progress_observes_stop_request(self):
        gradio_app._BATCH_CANCEL_EVENT.clear()
        self.addCleanup(gradio_app._BATCH_CANCEL_EVENT.clear)

        def cancel_during_download(
            pack,
            *,
            accept_noncommercial,
            progress_callback,
        ):
            gradio_app._BATCH_CANCEL_EVENT.set()
            progress_callback(SimpleNamespace(name="weights"), 8, 16)

        with (
            patch(
                "sorawm.model_packs.get_model_pack",
                return_value=object(),
            ),
            patch(
                "sorawm.model_packs.inspect_model_pack",
                return_value=SimpleNamespace(ready=False),
            ),
            patch(
                "sorawm.model_packs.install_model_pack",
                side_effect=cancel_during_download,
            ),
            self.assertRaisesRegex(RuntimeError, "stopped|cancelled"),
        ):
            gradio_app._prepare_optional_model_pack(
                CleanerType.PROPAINTER,
                accept_noncommercial=True,
                language="en",
                progress=_ProgressRecorder(),
            )

    def test_ui_exposes_every_cleaner_and_keeps_lama_as_default(self):
        choices = gradio_app._cleaner_choices("en")
        self.assertEqual(
            [value for _, value in choices],
            [
                CleanerType.LAMA.value,
                CleanerType.E2FGVI_HQ.value,
                CleanerType.PROPAINTER.value,
                CleanerType.DIFFUERASER.value,
            ],
        )
        self.assertIn("High Quality", choices[2][0])
        self.assertIn("on-demand", choices[2][0])
        self.assertIn("Experimental", choices[3][0])
        self.assertIn("very slow", choices[3][0])

        components = gradio_app.demo.get_config_file()["components"]
        cleaner_radios = [
            component
            for component in components
            if component["type"] == "radio"
            and component["props"].get("label") == "Cleaning mode"
        ]
        self.assertEqual(len(cleaner_radios), 1)
        self.assertEqual(
            cleaner_radios[0]["props"]["value"],
            CleanerType.LAMA.value,
        )

    def test_ui_exposes_explicit_multiple_file_controls(self):
        components = gradio_app.demo.get_config_file()["components"]
        upload_buttons = [
            component for component in components if component["type"] == "uploadbutton"
        ]
        interactive_files = [
            component
            for component in components
            if component["type"] == "file" and component["props"].get("interactive")
        ]

        self.assertEqual(len(upload_buttons), 1)
        self.assertEqual(
            upload_buttons[0]["props"]["file_count"],
            "multiple",
        )
        self.assertEqual(len(interactive_files), 1)
        self.assertEqual(
            interactive_files[0]["props"]["file_count"],
            "multiple",
        )
        self.assertEqual(
            interactive_files[0]["props"]["file_types"],
            gradio_app.VIDEO_FILE_TYPES,
        )

    def test_repeated_browse_selections_are_merged_and_deduplicated(self):
        merged, cleared = gradio_app.merge_video_selections(
            ["b.mp4", "c.mp4"],
            ["a.mp4", "b.mp4"],
        )
        self.assertEqual(merged, ["a.mp4", "b.mp4", "c.mp4"])
        self.assertIsNone(cleared)

    def test_windows_upload_names_stay_below_legacy_path_limit(self):
        cache_root = (
            Path("C:/FrameMend-Portable")
            / "dist"
            / "FrameMend-Portable-Windows-CUDA"
            / "user_data"
            / "cache"
            / "gradio"
        )
        original = (
            "697cc563e8b4819196f5b1276c21309f_"
            "2026-01-30_Male_character_male_voice_same_design_"
            "Silver_and_black_hair_Slightly_androgynous.mp4"
        )

        shortened = gradio_app._windows_safe_gradio_upload_name(
            original,
            cache_root,
        )
        destination = (
            cache_root
            / ("0" * gradio_app._GRADIO_UPLOAD_HASH_LENGTH)
            / shortened
        )

        self.assertTrue(shortened.endswith(".mp4"))
        self.assertLess(len(shortened), len(original))
        self.assertLessEqual(
            gradio_app._utf16_code_units(str(destination)),
            gradio_app._WINDOWS_UPLOAD_PATH_BUDGET,
        )

    @unittest.skipUnless(os.name == "nt", "Windows path regression")
    def test_long_upload_reaches_gradio_cache_on_windows(self):
        original = (
            "697cc563e8b4819196f5b1276c21309f_"
            "2026-01-30_Male_character_male_voice_same_design_"
            "Silver_and_black_hair_Slightly_androgynous.mp4"
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir) / (
                "portable-cache-with-a-deliberately-deep-windows-path"
            )
            cache_root.mkdir()
            with patch.dict(
                os.environ,
                {"GRADIO_TEMP_DIR": str(cache_root)},
            ):
                with gradio_app.gr.Blocks() as upload_demo:
                    gradio_app.gr.UploadButton(
                        file_count="multiple",
                        type="filepath",
                    )
                upload_demo.max_file_size = None
                app = App.create_app(upload_demo)
                with TestClient(app) as client:
                    response = client.post(
                        "/gradio_api/upload",
                        files=[
                            (
                                "files",
                                (original, b"test-video", "video/mp4"),
                            )
                        ],
                    )

            self.assertEqual(response.status_code, 200)
            uploaded_path = Path(response.json()[0])
            self.assertTrue(uploaded_path.is_file())
            self.assertEqual(uploaded_path.read_bytes(), b"test-video")
            self.assertLessEqual(
                gradio_app._utf16_code_units(str(uploaded_path)),
                gradio_app._WINDOWS_UPLOAD_PATH_BUDGET,
            )

    def test_clean_names_preserve_containers_and_avoid_collisions(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            reserved = set()
            first = gradio_app._next_clean_output_path(
                output_dir,
                Path("clip.mp4"),
                1,
                reserved,
            )
            second = gradio_app._next_clean_output_path(
                output_dir,
                Path("clip.mov"),
                2,
                reserved,
            )
            unsafe = gradio_app._next_clean_output_path(
                output_dir,
                Path("bad:name.avi"),
                3,
                reserved,
            )

            self.assertEqual(first.name, "clip_clean.mp4")
            self.assertEqual(second.name, "clip_clean.mov")
            self.assertEqual(unsafe.name, "bad_name_clean.avi")
            self.assertTrue(
                all(
                    "_clean." in path.name
                    for path in [
                        first,
                        second,
                        unsafe,
                    ]
                )
            )

    def test_clean_names_fit_deep_windows_paths_with_stable_hashes(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir) / ("deep_" + ("d" * 100))
            reserved = set()
            shared_prefix = "descriptive_" + ("x" * 180)
            first = gradio_app._next_clean_output_path(
                output_dir,
                Path(f"{shared_prefix}_first.mp4"),
                1,
                reserved,
                output_quality="lossless_master",
            )
            second = gradio_app._next_clean_output_path(
                output_dir,
                Path(f"{shared_prefix}_second.mp4"),
                2,
                reserved,
                output_quality="lossless_master",
            )
            duplicate = gradio_app._next_clean_output_path(
                output_dir,
                Path(f"{shared_prefix}_first.mp4"),
                3,
                reserved,
                output_quality="lossless_master",
            )

            for path in (first, second, duplicate):
                self.assertLessEqual(
                    gradio_app._utf16_code_units(str(path.resolve())),
                    gradio_app._WINDOWS_OUTPUT_PATH_BUDGET,
                )
                self.assertTrue(path.name.endswith("_clean.mkv"))
            self.assertNotEqual(first.name, second.name)
            self.assertTrue(duplicate.name.endswith("_2_clean.mkv"))

    def test_clean_name_budget_counts_utf16_and_rejects_impossibly_deep_folder(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            emoji_output = root / ("emoji_" + ("d" * 100))
            emoji_path = gradio_app._next_clean_output_path(
                emoji_output,
                Path(f"{'😀' * 100}.mp4"),
                1,
            )
            self.assertLessEqual(
                gradio_app._utf16_code_units(str(emoji_path.resolve())),
                gradio_app._WINDOWS_OUTPUT_PATH_BUDGET,
            )

            root_prefix_units = gradio_app._utf16_code_units(
                f"{root.resolve()}{os.sep}"
            )
            impossible_output = root / ("d" * (235 - root_prefix_units))
            with self.assertRaisesRegex(RuntimeError, "closer to the drive root"):
                gradio_app._next_clean_output_path(
                    impossible_output,
                    Path("clip.mp4"),
                    1,
                )

    def test_upscaled_names_keep_clean_suffix_avoid_collisions_and_fit_utf16(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            output_dir = root / ("portable-output-" + ("d" * 90))
            output_dir.mkdir()
            reserved = set()
            clean_path = output_dir / (
                f"{'😀' * 90}_very-long-clean-name_clean.mkv"
            )

            first = gradio_app._next_upscaled_output_path(
                output_dir,
                clean_path,
                1,
                reserved,
            )
            second = gradio_app._next_upscaled_output_path(
                output_dir,
                clean_path,
                1,
                reserved,
            )

            self.assertTrue(first.name.endswith("_clean_upscaled.mkv"))
            self.assertTrue(second.name.endswith("_2_clean_upscaled.mkv"))
            self.assertNotEqual(first.name.casefold(), second.name.casefold())
            for path in (first, second):
                self.assertLessEqual(
                    gradio_app._utf16_code_units(str(path.resolve())),
                    gradio_app._WINDOWS_OUTPUT_PATH_BUDGET,
                )

    def test_upscaled_names_use_source_suffix_without_claiming_cleaning(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            reserved = set()
            source_mov = output_dir / "movie.mov"
            source_mkv = output_dir / "archive.mkv"

            first = gradio_app._next_upscaled_output_path(
                output_dir,
                source_mov,
                1,
                reserved,
            )
            duplicate = gradio_app._next_upscaled_output_path(
                output_dir,
                source_mov,
                1,
                reserved,
            )
            mkv = gradio_app._next_upscaled_output_path(
                output_dir,
                source_mkv,
                2,
                reserved,
            )

            self.assertEqual(first.name, "movie_upscaled.mp4")
            self.assertEqual(duplicate.name, "movie_2_upscaled.mp4")
            self.assertEqual(mkv.name, "archive_upscaled.mkv")

    def test_rc8_nvidia_output_names_describe_the_stages_that_ran(self):
        cases = (
            ("source.mp4", "denoise", False, "source_denoised.mp4"),
            ("source.mp4", "deblur", False, "source_deblurred.mp4"),
            ("source.mp4", "off", True, "source_upscaled.mp4"),
            (
                "source.mp4",
                "denoise",
                True,
                "source_denoised_upscaled.mp4",
            ),
            ("source_clean.mp4", "denoise", False, "source_clean_denoised.mp4"),
            ("source_clean.mp4", "deblur", False, "source_clean_deblurred.mp4"),
            ("source_clean.mp4", "off", True, "source_clean_upscaled.mp4"),
            (
                "source_clean.mp4",
                "deblur",
                True,
                "source_clean_deblurred_upscaled.mp4",
            ),
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            for index, (name, cleanup, upscale, expected) in enumerate(
                cases,
                start=1,
            ):
                with self.subTest(
                    cleanup=cleanup,
                    upscale=upscale,
                    clean=name.endswith("_clean.mp4"),
                ):
                    actual = gradio_app._next_nvidia_output_path(
                        output_dir,
                        output_dir / name,
                        index,
                        cleanup_mode=cleanup,
                        upscale_enabled=upscale,
                    )
                    self.assertEqual(actual.name, expected)

    def test_upscale_only_requires_nvidia_without_creating_a_batch(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "source.mp4"
            input_path.write_bytes(b"original")
            output_root = root / "outputs"
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", output_root),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                ) as get_sora_wm,
                patch.object(gradio_app.processor, "release") as release,
                patch.object(
                    gradio_app,
                    "_prepare_optional_model_pack",
                ) as prepare_cleaner,
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        language="de",
                        postprocess=PostProcess.NONE.value,
                        watermark_removal=False,
                        progress=_ProgressRecorder(),
                    )
                )
                self.assertFalse(output_root.exists())

        self.assertEqual(len(updates), 1)
        self.assertEqual(updates[0][0], [])
        self.assertIn(
            tr("de", "processing_action_required"),
            updates[0][2],
        )
        get_sora_wm.assert_not_called()
        prepare_cleaner.assert_not_called()
        release.assert_not_called()

    def test_upscale_only_ignores_an_irrelevant_cleaner_value(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "source.mp4"
            input_path.write_bytes(b"original")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch(
                    "gradio_app.torch.cuda.is_available",
                    return_value=True,
                ),
                patch(
                    "sorawm.nvidia_vsr.inspect_nvidia_vfx_runtime",
                    return_value=SimpleNamespace(ready=True),
                ),
                patch.object(gradio_app.processor, "sora_wm", None),
                patch.object(gradio_app.processor, "cleaner_type", None),
                patch.object(gradio_app.processor, "release"),
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    return_value=(
                        False,
                        SimpleNamespace(
                            probable_vfr=False,
                            is_sdr_8bit=True,
                            has_rotation=False,
                            has_square_pixels=True,
                            width=3840,
                            height=2160,
                        ),
                    ),
                ),
                patch.object(
                    gradio_app,
                    "_prepare_optional_model_pack",
                ) as prepare_cleaner,
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        cleaner_type="irrelevant-in-upscale-only-mode",
                        postprocess=PostProcess.NVIDIA_VSR.value,
                        watermark_removal=False,
                        progress=_ProgressRecorder(),
                    )
                )

            prepare_cleaner.assert_not_called()
            self.assertEqual(input_path.read_bytes(), b"original")
            self.assertEqual(updates[-1][0], [])
            self.assertIn("created 0 of 0 eligible", updates[-1][2])

    def test_cleanup_only_streams_a_truthfully_named_output_and_exact_job(self):
        captured_jobs = []

        def fake_nvidia(jobs, *, event_callback=None, cancel_event=None):
            captured_jobs.extend(jobs)
            for job in jobs:
                job.output_path.write_bytes(b"denoised")
                yield NvidiaVSROutcome(
                    job=job,
                    output_path=job.output_path,
                )

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "source.mp4"
            input_path.write_bytes(b"original")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch(
                    "gradio_app.torch.cuda.is_available",
                    return_value=True,
                ),
                patch(
                    "sorawm.nvidia_vsr.inspect_nvidia_vfx_runtime",
                    return_value=SimpleNamespace(ready=True),
                ),
                patch.object(gradio_app.processor, "release"),
                patch.object(gradio_app, "_prepare_postprocess_runtime"),
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    return_value=(True, SimpleNamespace()),
                ) as candidate,
                patch(
                    "sorawm.nvidia_vsr.run_nvidia_vsr_batch",
                    side_effect=fake_nvidia,
                ),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        watermark_removal=False,
                        nvidia_cleanup=NvidiaCleanupMode.DENOISE.value,
                        nvidia_cleanup_strength=(
                            NvidiaCleanupStrength.HIGH.value
                        ),
                        nvidia_upscale_enabled=False,
                        nvidia_codec=NvidiaCodec.HEVC.value,
                        accept_nvidia_terms=True,
                        progress=_ProgressRecorder(),
                    )
                )

        self.assertEqual(
            [Path(path).name for path in updates[-1][0]],
            ["source_denoised.mp4"],
        )
        self.assertEqual(len(captured_jobs), 1)
        job = captured_jobs[0]
        self.assertEqual(job.cleanup_mode, NvidiaCleanupMode.DENOISE.value)
        self.assertEqual(
            job.cleanup_strength,
            NvidiaCleanupStrength.HIGH.value,
        )
        self.assertFalse(job.upscale_enabled)
        self.assertEqual(job.codec, NvidiaCodec.HEVC.value)
        self.assertEqual(
            candidate.call_args.kwargs,
            {
                "target": NvidiaVSRTarget.UHD.value,
                "upscale_enabled": False,
                "cleanup_mode": NvidiaCleanupMode.DENOISE.value,
                "cancel_event": gradio_app._BATCH_CANCEL_EVENT,
            },
        )

    def test_cleanup_continues_at_native_size_when_target_will_not_enlarge(self):
        captured_jobs = []
        details = SimpleNamespace(
            width=3840,
            height=2160,
            short_edge=2160,
            long_edge=3840,
        )

        def fake_nvidia(jobs, *, event_callback=None, cancel_event=None):
            captured_jobs.extend(jobs)
            for job in jobs:
                job.output_path.write_bytes(b"deblurred")
                yield NvidiaVSROutcome(
                    job=job,
                    output_path=job.output_path,
                )

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "already-uhd.mp4"
            input_path.write_bytes(b"original")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch(
                    "gradio_app.torch.cuda.is_available",
                    return_value=True,
                ),
                patch(
                    "sorawm.nvidia_vsr.inspect_nvidia_vfx_runtime",
                    return_value=SimpleNamespace(ready=True),
                ),
                patch.object(gradio_app.processor, "release"),
                patch.object(gradio_app, "_prepare_postprocess_runtime"),
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    return_value=(True, details),
                ),
                patch(
                    "sorawm.nvidia_vsr.run_nvidia_vsr_batch",
                    side_effect=fake_nvidia,
                ),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        watermark_removal=False,
                        nvidia_cleanup=NvidiaCleanupMode.DEBLUR.value,
                        nvidia_upscale_enabled=True,
                        accept_nvidia_terms=True,
                        progress=_ProgressRecorder(),
                    )
                )

        self.assertEqual(
            [Path(path).name for path in updates[-1][0]],
            ["already-uhd_deblurred.mp4"],
        )
        self.assertEqual(len(captured_jobs), 1)
        self.assertFalse(captured_jobs[0].upscale_enabled)
        self.assertIn(
            tr(
                "en",
                "nvidia_upscale_omitted_native",
                name=input_path.name,
                width=3840,
                height=2160,
            ),
            updates[-1][2],
        )

    def test_upscale_only_skips_cleaner_and_streams_source_derivatives(self):
        record_event = Mock()
        candidate_inputs = []

        def inspect_candidate(path, **kwargs):
            candidate_inputs.append(Path(path))
            return True, SimpleNamespace(short_edge=704)

        def fake_upscale(jobs, *, event_callback=None, cancel_event=None):
            self.assertIs(cancel_event, gradio_app._BATCH_CANCEL_EVENT)
            self.assertEqual(
                [job.input_path.name for job in jobs],
                ["one.mp4", "two.mkv"],
            )
            for index, job in enumerate(jobs, start=1):
                if event_callback is not None:
                    event_callback(
                        {
                            "event": "item_start",
                            "index": index,
                            "total": len(jobs),
                            "token": job.token,
                        }
                    )
                job.output_path.write_bytes(
                    f"upscaled:{job.input_path.name}".encode()
                )
                yield NvidiaVSROutcome(
                    job=job,
                    output_path=job.output_path,
                )

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_one = root / "one.mp4"
            input_two = root / "two.mkv"
            input_one.write_bytes(b"original-one")
            input_two.write_bytes(b"original-two")
            original_bytes = {
                input_one: input_one.read_bytes(),
                input_two: input_two.read_bytes(),
            }
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch(
                    "gradio_app.torch.cuda.is_available",
                    return_value=True,
                ),
                patch(
                    "sorawm.nvidia_vsr.inspect_nvidia_vfx_runtime",
                    return_value=SimpleNamespace(ready=True),
                ),
                patch.object(
                    gradio_app,
                    "_prepare_optional_model_pack",
                ) as prepare_cleaner,
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                ) as get_sora_wm,
                patch.object(gradio_app.processor, "sora_wm", None),
                patch.object(gradio_app.processor, "cleaner_type", None),
                patch.object(gradio_app.processor, "release") as release,
                patch.object(
                    gradio_app,
                    "_prepare_postprocess_runtime",
                ) as prepare_upscaler,
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    side_effect=inspect_candidate,
                ),
                patch(
                    "sorawm.nvidia_vsr.run_nvidia_vsr_batch",
                    side_effect=fake_upscale,
                ),
                patch.object(gradio_app, "record_run_event", record_event),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_one), str(input_two)],
                        cleaner_type=CleanerType.DIFFUERASER.value,
                        postprocess=PostProcess.NVIDIA_VSR.value,
                        accept_noncommercial=False,
                        watermark_removal=False,
                        progress=_ProgressRecorder(),
                    )
                )

            published = [Path(path) for path in updates[-1][0]]
            self.assertEqual(
                [path.name for path in published],
                ["one_upscaled.mp4", "two_upscaled.mkv"],
            )
            self.assertTrue(all(path.is_file() for path in published))
            self.assertTrue(
                any(len(update[0]) == 1 for update in updates)
            )
            self.assertEqual(len(updates[-1][0]), 2)
            self.assertFalse(any("_clean" in path.name for path in published))
            self.assertEqual(
                [path.name for path in candidate_inputs],
                ["one.mp4", "two.mkv"],
            )
            for source, expected in original_bytes.items():
                self.assertEqual(source.read_bytes(), expected)

            prepare_cleaner.assert_not_called()
            get_sora_wm.assert_not_called()
            release.assert_called_once_with()
            prepare_upscaler.assert_called_once()
            self.assertEqual(
                prepare_upscaler.call_args.kwargs["progress_start"],
                0.05,
            )
            event_names = [call.args[0] for call in record_event.call_args_list]
            self.assertIn("watermark_removal_skipped", event_names)
            self.assertIn("pre_upscale_release_start", event_names)
            self.assertNotIn("model_prepare_start", event_names)
            self.assertNotIn("item_start", event_names)
            batch_start = next(
                call
                for call in record_event.call_args_list
                if call.args[0] == "batch_start"
            )
            self.assertFalse(batch_start.kwargs["watermark_removal"])
            self.assertNotIn("Completed 0 of 2", updates[-1][2])
            self.assertIn(
                "created 2 of 2 eligible",
                updates[-1][2],
            )

    def test_upscale_only_candidate_cancellation_is_not_reported_as_failure(self):
        record_event = Mock()

        def cancel_during_probe(*args, **kwargs):
            gradio_app._BATCH_CANCEL_EVENT.set()
            raise RuntimeError("probe interrupted")

        self.addCleanup(gradio_app._BATCH_CANCEL_EVENT.clear)
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "source.mp4"
            input_path.write_bytes(b"original")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch(
                    "gradio_app.torch.cuda.is_available",
                    return_value=True,
                ),
                patch(
                    "sorawm.nvidia_vsr.inspect_nvidia_vfx_runtime",
                    return_value=SimpleNamespace(ready=True),
                ),
                patch.object(gradio_app.processor, "sora_wm", None),
                patch.object(gradio_app.processor, "cleaner_type", None),
                patch.object(gradio_app.processor, "release"),
                patch.object(
                    gradio_app,
                    "_prepare_postprocess_runtime",
                ) as prepare_upscaler,
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    side_effect=cancel_during_probe,
                ),
                patch(
                    "sorawm.nvidia_vsr.run_nvidia_vsr_batch",
                ) as run_upscaler,
                patch.object(gradio_app, "record_run_event", record_event),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        postprocess=PostProcess.NVIDIA_VSR.value,
                        watermark_removal=False,
                        progress=_ProgressRecorder(),
                    )
                )

            event_names = [
                call.args[0] for call in record_event.call_args_list
            ]
            self.assertIn("batch_cancelled", event_names)
            self.assertNotIn("upscale_candidate_failed", event_names)
            self.assertNotIn("upscaler_setup_failed", event_names)
            prepare_upscaler.assert_not_called()
            run_upscaler.assert_not_called()
            self.assertEqual(input_path.read_bytes(), b"original")
            self.assertEqual(updates[-1][0], [])
            self.assertIn(
                tr("en", "batch_cancelled"),
                updates[-1][2],
            )

    def test_upscale_only_setup_cancellation_is_terminal_cancellation(self):
        record_event = Mock()
        progress = _ProgressRecorder()

        def cancel_during_setup(*args, **kwargs):
            gradio_app._BATCH_CANCEL_EVENT.set()
            raise RuntimeError("setup interrupted")

        self.addCleanup(gradio_app._BATCH_CANCEL_EVENT.clear)
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "source.mp4"
            input_path.write_bytes(b"original")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch(
                    "gradio_app.torch.cuda.is_available",
                    return_value=True,
                ),
                patch(
                    "sorawm.nvidia_vsr.inspect_nvidia_vfx_runtime",
                    return_value=SimpleNamespace(ready=True),
                ),
                patch.object(gradio_app.processor, "sora_wm", None),
                patch.object(gradio_app.processor, "cleaner_type", None),
                patch.object(gradio_app.processor, "release"),
                patch.object(
                    gradio_app,
                    "_prepare_postprocess_runtime",
                    side_effect=cancel_during_setup,
                ),
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    return_value=(True, SimpleNamespace(short_edge=704)),
                ),
                patch(
                    "sorawm.nvidia_vsr.run_nvidia_vsr_batch",
                ) as run_upscaler,
                patch.object(gradio_app, "record_run_event", record_event),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        postprocess=PostProcess.NVIDIA_VSR.value,
                        watermark_removal=False,
                        progress=progress,
                    )
                )

            event_names = [
                call.args[0] for call in record_event.call_args_list
            ]
            self.assertIn("batch_cancelled", event_names)
            self.assertNotIn("upscaler_setup_failed", event_names)
            run_upscaler.assert_not_called()
            self.assertEqual(input_path.read_bytes(), b"original")
            self.assertEqual(updates[-1][0], [])
            self.assertIn(
                tr("en", "batch_cancelled"),
                updates[-1][2],
            )
            self.assertEqual(
                progress.calls[-1][1],
                tr("en", "batch_cancelled"),
            )

    def test_batch_streams_each_completed_file_without_a_zip(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_one = root / "one.mp4"
            input_two = root / "two.mov"
            input_one.write_bytes(b"one")
            input_two.write_bytes(b"two")
            progress = _ProgressRecorder()

            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=_SuccessfulCleaner(),
                ),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_one), str(input_two)],
                        progress=progress,
                    )
                )

            self.assertEqual(
                [len(update[0]) for update in updates],
                [0, 1, 2, 2],
            )
            output_folder = Path(updates[-1][1])
            self.assertTrue(output_folder.is_dir())
            self.assertEqual(
                sorted(Path(path).name for path in updates[-1][0]),
                ["one_clean.mp4", "two_clean.mov"],
            )
            self.assertFalse(any(output_folder.glob("*.zip")))
            self.assertTrue(
                all(Path(path).parent == output_folder for path in updates[-1][0])
            )
            self.assertTrue(progress.calls)

    def test_successful_batch_records_ordered_diagnostic_phases(self):
        class PhaseCleaner(_SuccessfulCleaner):
            def run(self, input_path, output_path, progress_callback=None, **kwargs):
                output_path.write_bytes(b"clean video")
                for percent in (10, 20, 50, 75, 95, 100):
                    progress_callback(percent)

        record_event = Mock()
        set_activity = Mock()
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "phase-test.mp4"
            input_path.write_bytes(b"benign-placeholder")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=PhaseCleaner(),
                ),
                patch.object(gradio_app, "record_run_event", record_event),
                patch.object(gradio_app, "set_run_activity", set_activity),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        postprocess=PostProcess.NONE.value,
                        progress=_ProgressRecorder(),
                    )
                )

        self.assertEqual(Path(updates[-1][0][0]).name, "phase-test_clean.mp4")
        event_calls = record_event.call_args_list
        self.assertEqual(
            [call.args[0] for call in event_calls],
            [
                "batch_start",
                "model_prepare_start",
                "model_prepare_complete",
                "item_start",
                "item_phase",
                "item_phase",
                "item_phase",
                "item_complete",
                "batch_complete",
            ],
        )
        batch_id = event_calls[0].kwargs["batch_id"]
        self.assertTrue(
            all(call.kwargs["batch_id"] == batch_id for call in event_calls)
        )
        self.assertEqual(
            [call.kwargs["phase"] for call in event_calls[4:7]],
            [
                "detect_watermark",
                "remove_watermark",
                "preserve_audio_metadata",
            ],
        )
        self.assertEqual(
            [call.kwargs["percent"] for call in event_calls[4:7]],
            [10, 50, 95],
        )
        for call in (event_calls[3], *event_calls[4:8]):
            self.assertEqual(call.kwargs["item_index"], 1)
            self.assertEqual(call.kwargs["item_total"], 1)
            self.assertEqual(call.kwargs["item_name"], "phase-test.mp4")
        self.assertEqual(event_calls[-1].kwargs["completed"], 1)
        self.assertEqual(event_calls[-1].kwargs["failed"], 0)
        self.assertEqual(event_calls[-1].kwargs["item_total"], 1)
        self.assertEqual(event_calls[-1].kwargs["postprocess"], "none")

        self.assertEqual(
            [call.args[0] for call in set_activity.call_args_list],
            [
                "batch_start",
                "model_prepare",
                "item_start",
                "detect_watermark",
                "detect_watermark",
                "remove_watermark",
                "remove_watermark",
                "preserve_audio_metadata",
                "preserve_audio_metadata",
                "item_complete",
                "batch_complete",
            ],
        )
        self.assertEqual(
            [
                call.kwargs["percent"]
                for call in set_activity.call_args_list[3:9]
            ],
            [10, 20, 50, 75, 95, 100],
        )

    def test_default_none_batch_does_not_release_or_start_nvidia_vsr(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "native.mp4"
            input_path.write_bytes(b"benign-placeholder")
            self.addCleanup(gradio_app._BATCH_CANCEL_EVENT.clear)
            gradio_app._BATCH_CANCEL_EVENT.clear()
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=_SuccessfulCleaner(),
                ),
                patch.object(gradio_app.processor, "release") as release,
                patch.object(
                    gradio_app,
                    "_prepare_postprocess_runtime",
                ) as prepare_postprocess,
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        progress=_ProgressRecorder(),
                    )
                )

        self.assertEqual(Path(updates[-1][0][0]).name, "native_clean.mp4")
        self.assertFalse(gradio_app._BATCH_CANCEL_EVENT.is_set())
        release.assert_not_called()
        prepare_postprocess.assert_not_called()

    def test_nvidia_vsr_batch_is_two_phase_and_streams_separate_derivatives(self):
        events = []
        record_event = Mock()
        set_activity = Mock()

        class RecordingCleaner(_SuccessfulCleaner):
            def run(self, input_path, output_path, **kwargs):
                events.append(f"clean:{input_path.name}")
                super().run(input_path, output_path, **kwargs)

        def fake_upscale(
            jobs,
            *,
            event_callback=None,
            cancel_event=None,
        ):
            events.append("upscale")
            self.assertIs(cancel_event, gradio_app._BATCH_CANCEL_EVENT)
            self.assertFalse(cancel_event.is_set())
            for index, job in enumerate(jobs, start=1):
                if event_callback is not None:
                    event_callback(
                        {
                            "event": "item_start",
                            "index": index,
                            "total": len(jobs),
                            "token": job.token,
                        }
                    )
                    event_callback(
                        {
                            "event": "heartbeat",
                            "index": index,
                            "total": len(jobs),
                            "token": job.token,
                            "elapsed_seconds": index * 60,
                        }
                    )
                job.output_path.write_bytes(b"benign-upscaled-placeholder")
                yield NvidiaVSROutcome(
                    job=job,
                    output_path=job.output_path,
                )

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            inputs = []
            for name in ("one.mp4", "two.mp4"):
                path = root / name
                path.write_bytes(b"benign-placeholder")
                inputs.append(str(path))

            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=RecordingCleaner(),
                ),
                patch.object(
                    gradio_app.processor,
                    "release",
                    side_effect=lambda: events.append("release"),
                ) as release,
                patch.object(
                    gradio_app,
                    "_prepare_postprocess_runtime",
                    side_effect=lambda *args, **kwargs: events.append("prepare"),
                ) as prepare,
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    return_value=(
                        True,
                        SimpleNamespace(short_edge=704),
                    ),
                ),
                patch(
                    "sorawm.nvidia_vsr.run_nvidia_vsr_batch",
                    side_effect=fake_upscale,
                ),
                patch.object(gradio_app, "record_run_event", record_event),
                patch.object(gradio_app, "set_run_activity", set_activity),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        inputs,
                        postprocess=PostProcess.NVIDIA_VSR.value,
                        accept_nvidia_terms=True,
                        progress=_ProgressRecorder(),
                    )
                )

            published = [Path(path) for path in updates[-1][0]]
            self.assertEqual(
                [path.name for path in published],
                [
                    "one_clean.mp4",
                    "two_clean.mp4",
                    "one_clean_upscaled.mp4",
                    "two_clean_upscaled.mp4",
                ],
            )
            self.assertTrue(all(path.is_file() for path in published))
            self.assertEqual(
                events,
                [
                    "clean:one.mp4",
                    "clean:two.mp4",
                    "release",
                    "prepare",
                    "upscale",
                ],
            )
            self.assertEqual(
                [len(update[0]) for update in updates],
                [0, 1, 2, 2, 3, 4, 4],
            )
            release.assert_called_once_with()
            prepare.assert_called_once()
            upscale_starts = [
                call
                for call in record_event.call_args_list
                if call.args[0] == "upscale_item_start"
            ]
            self.assertEqual(
                [call.kwargs["item_index"] for call in upscale_starts],
                [1, 2],
            )
            heartbeat_activity = [
                call
                for call in set_activity.call_args_list
                if call.args[0] == "upscale_item"
                and call.kwargs.get("elapsed_seconds", 0) > 0
            ]
            self.assertEqual(
                [
                    (
                        call.kwargs["item_index"],
                        call.kwargs["item_total"],
                        call.kwargs["elapsed_seconds"],
                    )
                    for call in heartbeat_activity
                ],
                [(1, 2, 60), (2, 2, 120)],
            )

    def test_watermark_cleanup_and_upscale_keep_master_without_cleanup_intermediate(
        self,
    ):
        captured_jobs = []
        details = SimpleNamespace(
            width=1280,
            height=704,
            short_edge=704,
            long_edge=1280,
        )

        def fake_nvidia(jobs, *, event_callback=None, cancel_event=None):
            captured_jobs.extend(jobs)
            for job in jobs:
                job.output_path.write_bytes(b"chained-result")
                yield NvidiaVSROutcome(
                    job=job,
                    output_path=job.output_path,
                )

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "shot.mp4"
            input_path.write_bytes(b"source")
            output_root = root / "outputs"
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", output_root),
                patch(
                    "gradio_app.torch.cuda.is_available",
                    return_value=True,
                ),
                patch(
                    "sorawm.nvidia_vsr.inspect_nvidia_vfx_runtime",
                    return_value=SimpleNamespace(ready=True),
                ),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=_SuccessfulCleaner(),
                ),
                patch.object(gradio_app.processor, "release"),
                patch.object(gradio_app, "_prepare_postprocess_runtime"),
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    return_value=(True, details),
                ),
                patch(
                    "sorawm.nvidia_vsr.run_nvidia_vsr_batch",
                    side_effect=fake_nvidia,
                ),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        watermark_removal=True,
                        nvidia_cleanup=NvidiaCleanupMode.DENOISE.value,
                        nvidia_cleanup_strength=(
                            NvidiaCleanupStrength.MEDIUM.value
                        ),
                        nvidia_upscale_enabled=True,
                        nvidia_codec=NvidiaCodec.AUTO.value,
                        accept_nvidia_terms=True,
                        progress=_ProgressRecorder(),
                    )
                )

            published = [Path(path) for path in updates[-1][0]]
            self.assertEqual(
                [path.name for path in published],
                [
                    "shot_clean.mp4",
                    "shot_clean_denoised_upscaled.mp4",
                ],
            )
            self.assertTrue(all(path.is_file() for path in published))
            self.assertFalse(
                any(
                    path.name == "shot_clean_denoised.mp4"
                    for path in output_root.rglob("*")
                )
            )
            self.assertEqual(len(captured_jobs), 1)
            job = captured_jobs[0]
            self.assertEqual(job.cleanup_mode, "denoise")
            self.assertEqual(job.cleanup_strength, "medium")
            self.assertTrue(job.upscale_enabled)
            self.assertEqual(job.codec, "auto")

    def test_nvidia_console_failures_and_malformed_events_do_not_break_batch(
        self,
    ):
        class ExplodingReporter:
            def __init__(self, *args, **kwargs):
                pass

            def start(self):
                raise RuntimeError("start logger failed")

            def handle_event(self, event):
                raise RuntimeError("event logger failed")

            def report_outcome(self, outcome):
                raise RuntimeError("outcome logger failed")

            def finish(self):
                raise RuntimeError("summary logger failed")

        def fake_upscale(
            jobs,
            *,
            event_callback=None,
            cancel_event=None,
        ):
            for job in jobs:
                if event_callback is not None:
                    event_callback(
                        {
                            "event": "item_start",
                            "index": 999,
                            "total": 1,
                            "token": job.token,
                        }
                    )
                    event_callback(
                        {
                            "event": "heartbeat",
                            "index": None,
                            "total": "invalid",
                            "elapsed_seconds": float("nan"),
                            "token": job.token,
                        }
                    )
                job.output_path.write_bytes(b"benign-upscaled-placeholder")
                yield NvidiaVSROutcome(
                    job=job,
                    output_path=job.output_path,
                )

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "malformed-events.mp4"
            input_path.write_bytes(b"benign-placeholder")
            progress = _ProgressRecorder()
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=_SuccessfulCleaner(),
                ),
                patch.object(gradio_app.processor, "release"),
                patch.object(gradio_app, "_prepare_postprocess_runtime"),
                patch.object(
                    gradio_app,
                    "_NvidiaVSRConsoleReporter",
                    ExplodingReporter,
                ),
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    return_value=(True, SimpleNamespace(short_edge=704)),
                ),
                patch(
                    "sorawm.nvidia_vsr.run_nvidia_vsr_batch",
                    side_effect=fake_upscale,
                ),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        postprocess=PostProcess.NVIDIA_VSR.value,
                        accept_nvidia_terms=True,
                        progress=progress,
                    )
                )

            published = [Path(path) for path in updates[-1][0]]
            self.assertEqual(
                [path.name for path in published],
                [
                    "malformed-events_clean.mp4",
                    "malformed-events_clean_upscaled.mp4",
                ],
            )
            self.assertTrue(all(path.is_file() for path in published))
            self.assertTrue(all(value <= 1.0 for value, _ in progress.calls))

    def test_nvidia_cancellation_records_cancelled_terminal_event(self):
        record_event = Mock()
        progress = _ProgressRecorder()

        def cancel_upscale(
            jobs,
            *,
            event_callback=None,
            cancel_event=None,
        ):
            self.assertIs(cancel_event, gradio_app._BATCH_CANCEL_EVENT)
            cancel_event.set()
            for job in jobs:
                yield NvidiaVSROutcome(job=job, error="post-process stopped")

        self.addCleanup(gradio_app._BATCH_CANCEL_EVENT.clear)
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "cancel-upscale.mp4"
            input_path.write_bytes(b"benign-placeholder")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=_SuccessfulCleaner(),
                ),
                patch.object(gradio_app.processor, "release"),
                patch.object(gradio_app, "_prepare_postprocess_runtime"),
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    return_value=(True, SimpleNamespace(short_edge=704)),
                ),
                patch(
                    "sorawm.nvidia_vsr.run_nvidia_vsr_batch",
                    side_effect=cancel_upscale,
                ),
                patch.object(gradio_app, "record_run_event", record_event),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        postprocess=PostProcess.NVIDIA_VSR.value,
                        accept_nvidia_terms=True,
                        progress=progress,
                    )
                )

        terminal_events = [
            call.args[0]
            for call in record_event.call_args_list
            if call.args[0] in {"batch_complete", "batch_cancelled"}
        ]
        self.assertEqual(terminal_events, ["batch_cancelled"])
        self.assertIn("stopped", updates[-1][2].casefold())
        self.assertEqual(Path(updates[-1][0][0]).name, "cancel-upscale_clean.mp4")
        self.assertEqual(
            progress.calls[-1][1],
            tr("en", "batch_cancelled"),
        )

    def test_nvidia_candidate_failure_is_recorded_and_keeps_clean_master(self):
        record_event = Mock()
        set_activity = Mock()
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "candidate-failure.mp4"
            input_path.write_bytes(b"benign-placeholder")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=_SuccessfulCleaner(),
                ),
                patch.object(gradio_app.processor, "release"),
                patch.object(gradio_app, "_prepare_postprocess_runtime") as prepare,
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    side_effect=RuntimeError("probe failed"),
                ),
                patch.object(gradio_app, "record_run_event", record_event),
                patch.object(gradio_app, "set_run_activity", set_activity),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        postprocess=PostProcess.NVIDIA_VSR.value,
                        accept_nvidia_terms=True,
                        progress=_ProgressRecorder(),
                    )
                )

        candidate_event = next(
            call
            for call in record_event.call_args_list
            if call.args[0] == "upscale_candidate_failed"
        )
        self.assertEqual(
            candidate_event.kwargs["item_name"],
            "candidate-failure_clean.mp4",
        )
        self.assertEqual(candidate_event.kwargs["error_type"], "RuntimeError")
        self.assertEqual(candidate_event.kwargs["error"], "probe failed")
        self.assertTrue(
            any(
                call.args[0] == "upscale_candidate_failed"
                for call in set_activity.call_args_list
            )
        )
        prepare.assert_not_called()
        self.assertEqual(
            Path(updates[-1][0][0]).name,
            "candidate-failure_clean.mp4",
        )

    def test_nvidia_vsr_setup_failure_preserves_every_native_clean_output(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "setup-failure.mp4"
            input_path.write_bytes(b"benign-placeholder")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=_SuccessfulCleaner(),
                ),
                patch.object(gradio_app.processor, "release"),
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    return_value=(
                        True,
                        SimpleNamespace(short_edge=704),
                    ),
                ),
                patch.object(
                    gradio_app,
                    "_prepare_postprocess_runtime",
                    side_effect=RuntimeError("offline setup failed"),
                ),
                patch(
                    "sorawm.nvidia_vsr.run_nvidia_vsr_batch",
                ) as run_upscale,
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        postprocess=PostProcess.NVIDIA_VSR.value,
                        accept_nvidia_terms=True,
                        progress=_ProgressRecorder(),
                    )
                )

            clean_path = Path(updates[-1][0][0])
            self.assertEqual(clean_path.name, "setup-failure_clean.mp4")
            self.assertTrue(clean_path.is_file())
            self.assertIn("offline setup failed", updates[-1][2])
            run_upscale.assert_not_called()

    def test_nvidia_vsr_on_cpu_fails_before_loading_or_running_a_cleaner(self):
        cleaner = Mock()
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "cpu-gated.mp4"
            input_path.write_bytes(b"benign-placeholder")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch(
                    "gradio_app.torch.cuda.is_available",
                    return_value=False,
                ),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=cleaner,
                ) as get_sora_wm,
                patch.object(gradio_app.processor, "release") as release,
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        postprocess=PostProcess.NVIDIA_VSR.value,
                        progress=_ProgressRecorder(),
                    )
                )

        self.assertTrue(updates)
        self.assertTrue(all(update[0] == [] for update in updates))
        self.assertIn("CUDA", updates[-1][2])
        get_sora_wm.assert_not_called()
        cleaner.run.assert_not_called()
        release.assert_not_called()

    def test_nvidia_vsr_terms_are_required_before_cleaning_on_first_use(self):
        cleaner = Mock()
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "terms-gated.mp4"
            input_path.write_bytes(b"benign-placeholder")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch(
                    "gradio_app.torch.cuda.is_available",
                    return_value=True,
                ),
                patch(
                    "sorawm.nvidia_vsr.inspect_nvidia_vfx_runtime",
                    return_value=SimpleNamespace(ready=False),
                ),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=cleaner,
                ) as get_sora_wm,
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        postprocess=PostProcess.NVIDIA_VSR.value,
                        accept_nvidia_terms=False,
                        progress=_ProgressRecorder(),
                    )
                )

        self.assertTrue(updates)
        self.assertTrue(all(update[0] == [] for update in updates))
        self.assertIn("NVIDIA", updates[-1][2])
        get_sora_wm.assert_not_called()
        cleaner.run.assert_not_called()

    def test_nvidia_vsr_item_failure_preserves_clean_and_continues(self):
        def failed_upscale(
            jobs,
            *,
            event_callback=None,
            cancel_event=None,
        ):
            self.assertIs(cancel_event, gradio_app._BATCH_CANCEL_EVENT)
            for job in jobs:
                yield NvidiaVSROutcome(job=job, error="simulated worker failure")

        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "worker-failure.mp4"
            input_path.write_bytes(b"benign-placeholder")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=_SuccessfulCleaner(),
                ),
                patch.object(gradio_app.processor, "release"),
                patch.object(gradio_app, "_prepare_postprocess_runtime"),
                patch(
                    "sorawm.nvidia_vsr.nvidia_vsr_candidate",
                    return_value=(
                        True,
                        SimpleNamespace(short_edge=704),
                    ),
                ),
                patch(
                    "sorawm.nvidia_vsr.run_nvidia_vsr_batch",
                    side_effect=failed_upscale,
                ),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        postprocess=PostProcess.NVIDIA_VSR.value,
                        accept_nvidia_terms=True,
                        progress=_ProgressRecorder(),
                    )
                )

            self.assertEqual(
                [Path(path).name for path in updates[-1][0]],
                ["worker-failure_clean.mp4"],
            )
            self.assertTrue(Path(updates[-1][0][0]).is_file())
            self.assertIn("simulated worker failure", updates[-1][2])

    def test_failure_continues_and_audio_recovery_is_renamed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            inputs = []
            for name in ("fails.mp4", "audio.mp4", "works.mp4"):
                path = root / name
                path.write_bytes(name.encode())
                inputs.append(str(path))

            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=_MixedCleaner(),
                ),
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        inputs,
                        language="de",
                        progress=_ProgressRecorder(),
                    )
                )

            self.assertEqual(
                [Path(path).name for path in updates[-1][0]],
                ["audio_clean.mp4", "works_clean.mp4"],
            )
            self.assertIn("simulated failure", updates[-1][2])
            self.assertIn("Audio konnte nicht zusammengeführt werden", updates[-1][2])
            self.assertNotIn("audio merge failed", updates[-1][2])
            self.assertFalse(
                any(
                    path.name.startswith("temp_")
                    for path in Path(updates[-1][1]).iterdir()
                )
            )

    def test_empty_batch_yields_a_localized_warning(self):
        updates = list(
            gradio_app.process_batch_videos(
                [],
                language="de",
                progress=_ProgressRecorder(),
            )
        )
        self.assertEqual(len(updates), 1)
        self.assertEqual(updates[0][0], [])
        self.assertIn("Wählen Sie", updates[0][2])

    def test_language_updates_preserve_cleaner_value(self):
        updates = gradio_app.update_ui_language("uk", "e2fgvi_hq")
        cleaner_update = updates[2]
        self.assertEqual(cleaner_update["value"], "e2fgvi_hq")
        self.assertIn("Режим очищення", cleaner_update["label"])

    def test_language_updates_preserve_diffueraser_and_translate_its_label(self):
        updates = gradio_app.update_ui_language("de", "diffueraser")
        cleaner_update = updates[2]
        self.assertEqual(cleaner_update["value"], "diffueraser")
        labels = {
            value: label for label, value in cleaner_update["choices"]
        }
        self.assertIn("Experimentell", labels["diffueraser"])
        self.assertIn("sehr langsam", labels["diffueraser"])

    def test_language_updates_preserve_noncommercial_acceptance(self):
        updates = gradio_app.update_ui_language(
            "de",
            "diffueraser",
            "source_faithful",
            True,
        )

        acceptance_update = updates[4]
        self.assertTrue(acceptance_update["value"])
        self.assertIn("nichtkommerziell", acceptance_update["label"])

    def test_optional_backend_requires_terms_before_any_model_setup(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "advanced.mp4"
            input_path.write_bytes(b"advanced")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                ) as get_sora_wm,
            ):
                updates = list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        cleaner_type="diffueraser",
                        accept_noncommercial=False,
                        progress=_ProgressRecorder(),
                    )
                )

        self.assertEqual(len(updates), 2)
        self.assertIn("non-commercial", updates[-1][2])
        get_sora_wm.assert_not_called()

    def test_runtime_status_describes_the_selected_on_demand_backend(self):
        with (
            patch(
                "gradio_app.get_device",
                return_value=gradio_app.torch.device("cuda"),
            ),
            patch(
                "gradio_app.get_device_summary",
                return_value="Test CUDA GPU",
            ),
            patch(
                "gradio_app.get_detection_batch_size",
                return_value=16,
            ),
        ):
            status = gradio_app.get_runtime_status(
                "en",
                "lossless_master",
                "diffueraser",
            )

        self.assertIn("Selected backend", status)
        self.assertIn("DiffuEraser", status)
        self.assertIn("experimental", status)
        self.assertIn("on-demand", status)
        self.assertIn("very slow", status)

    def test_runtime_status_marks_cuda_backend_unavailable_on_cpu(self):
        with (
            patch(
                "gradio_app.get_device",
                return_value=gradio_app.torch.device("cpu"),
            ),
            patch(
                "gradio_app.get_device_summary",
                return_value="CPU",
            ),
            patch(
                "gradio_app.get_detection_batch_size",
                return_value=1,
            ),
        ):
            status = gradio_app.get_runtime_status(
                "en",
                "lossless_master",
                "propainter",
            )

        self.assertIn("ProPainter unavailable", status)
        self.assertIn("CUDA required", status)

    def test_upscale_only_runtime_does_not_advertise_cleaner_or_detector(self):
        with (
            patch(
                "gradio_app.get_device",
                return_value=gradio_app.torch.device("cuda"),
            ),
            patch(
                "gradio_app.get_device_summary",
                return_value="Test CUDA GPU",
            ),
            patch(
                "gradio_app.get_detection_batch_size",
            ) as detector_batch,
            patch(
                "sorawm.nvidia_vsr.inspect_nvidia_vfx_runtime",
                return_value=SimpleNamespace(ready=True),
            ),
        ):
            status = gradio_app.get_runtime_status(
                "en",
                "lossless_master",
                "diffueraser",
                PostProcess.NVIDIA_VSR.value,
                False,
            )

        detector_batch.assert_not_called()
        self.assertIn("Watermark removal: off", status)
        self.assertIn("NVIDIA-only processing", status)
        self.assertNotIn("YOLO", status)
        self.assertNotIn("DiffuEraser", status)

    def test_language_updates_preserve_output_quality_value(self):
        updates = gradio_app.update_ui_language(
            "de",
            "e2fgvi_hq",
            "lossless_master",
        )
        quality_update = updates[3]
        self.assertEqual(quality_update["value"], "lossless_master")
        self.assertIn("Ausgabequalität", quality_update["label"])

    def test_lossless_batch_outputs_mkv_and_forwards_profile(self):
        class RecordingCleaner(_SuccessfulCleaner):
            output_qualities = []

            def run(
                self,
                input_path,
                output_path,
                progress_callback=None,
                output_quality=None,
                mask_coverage=None,
                cancel_event=None,
            ):
                self.output_qualities.append(output_quality)
                super().run(
                    input_path,
                    output_path,
                    progress_callback,
                    output_quality,
                    mask_coverage,
                    cancel_event,
                )

        cleaner = RecordingCleaner()
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "one.mp4"
            input_path.write_bytes(b"one")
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
                        [str(input_path)],
                        output_quality="lossless_master",
                        progress=_ProgressRecorder(),
                    )
                )

        self.assertEqual(Path(updates[-1][0][0]).suffix, ".mkv")
        self.assertEqual(cleaner.output_qualities, ["lossless_master"])

    def test_batch_forwards_selected_mask_coverage(self):
        class RecordingCleaner(_SuccessfulCleaner):
            mask_coverages = []

            def run(self, input_path, output_path, **kwargs):
                self.mask_coverages.append(kwargs.get("mask_coverage"))
                super().run(input_path, output_path, **kwargs)

        cleaner = RecordingCleaner()
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "one.mp4"
            input_path.write_bytes(b"one")
            with (
                patch.object(gradio_app, "GRADIO_OUTPUT_DIR", root / "outputs"),
                patch.object(
                    gradio_app.processor,
                    "get_sora_wm",
                    return_value=cleaner,
                ),
            ):
                list(
                    gradio_app.process_batch_videos(
                        [str(input_path)],
                        mask_coverage=MaskCoverage.WIDER.value,
                        progress=_ProgressRecorder(),
                    )
                )

        self.assertEqual(
            cleaner.mask_coverages,
            [MaskCoverage.WIDER],
        )

    def test_legacy_fourth_positional_progress_argument_still_works(self):
        cleaner = _SuccessfulCleaner()
        progress = _ProgressRecorder()
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "legacy.mp4"
            input_path.write_bytes(b"legacy")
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
                        [str(input_path)],
                        "lama",
                        "en",
                        progress,
                    )
                )

        self.assertEqual(Path(updates[-1][0][0]).name, "legacy_clean.mp4")
        self.assertTrue(progress.calls)

    def test_cuda_requirement_error_is_localized(self):
        with patch("gradio_app.torch.cuda.is_available", return_value=False):
            with self.assertRaisesRegex(
                RuntimeError,
                "benötigt eine NVIDIA-GPU mit CUDA",
            ):
                gradio_app.VideoProcessor().get_sora_wm(
                    "e2fgvi_hq",
                    language="de",
                )

    def test_new_temporal_backends_share_localized_cuda_gating(self):
        with patch("gradio_app.torch.cuda.is_available", return_value=False):
            for backend, display_name in (
                ("propainter", "ProPainter"),
                ("diffueraser", "DiffuEraser"),
            ):
                with self.subTest(backend=backend):
                    with self.assertRaisesRegex(
                        RuntimeError,
                        rf"{display_name}.*NVIDIA-GPU mit CUDA",
                    ):
                        gradio_app.VideoProcessor().get_sora_wm(
                            backend,
                            language="de",
                        )

    def test_all_locales_have_the_same_keys(self):
        self.assertEqual(validate_translations(), {})

    def test_framemend_branding_retains_sora_function_and_fork_credit(self):
        canonical_url = (
            "https://github.com/andreipemberton/framemend-portable"
        )
        for language in ("en", "ru", "uk", "de", "cho"):
            with self.subTest(language=language):
                header = tr(language, "header")
                footer = tr(language, "footer")
                self.assertIn("FrameMend Portable", header)
                self.assertIn("Sora", header)
                self.assertIn("linkedlist771", footer)
                self.assertIn("SoraWatermarkCleaner", footer)
                self.assertIn(canonical_url, footer)
                self.assertIn("OpenAI", footer)
                self.assertIn("NVIDIA", footer)

        self.assertIn("Sora watermark remover", tr("en", "header"))
        self.assertEqual(
            gradio_app.demo.title,
            "FrameMend Portable — Sora Watermark Remover",
        )


if __name__ == "__main__":
    unittest.main()
