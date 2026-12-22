import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient
from gradio.routes import App

_YOLO_CONFIG_ROOT = (
    Path(__file__).resolve().parents[1] / "gradio_outputs" / ".ultralytics"
)
(_YOLO_CONFIG_ROOT / "Ultralytics").mkdir(parents=True, exist_ok=True)
os.environ.setdefault("YOLO_CONFIG_DIR", str(_YOLO_CONFIG_ROOT))

import gradio_app
from framemend.core import AudioMergeError
from framemend.schemas import (
    CleanerType,
    MaskCoverage,
    NvidiaCodec,
    NvidiaStrength,
    NvidiaVSRQuality,
    NvidiaVSRTarget,
    OutputQuality,
    PostProcess,
)
from framemend.web_i18n import tr, validate_translations

MAINTAINED_UI_LOCALES = (
    "en",
    "ru",
    "uk",
    "de",
    "cho",
    "zh-Hans",
    "zh-Hant",
    "ja-JP",
    "ko-KR",
    "es-419",
    "pt-BR",
    "fr-FR",
    "th-TH",
    "vi-VN",
)


class _ProgressRecorder:
    def __init__(self):
        self.calls = []

    def __call__(self, value, desc=None):
        self.calls.append((value, desc))


class LanguageSelectorTests(unittest.TestCase):
    def test_selector_exposes_every_maintained_locale_with_neutral_label(self):
        config = gradio_app.demo.get_config_file()
        dropdown = next(
            component
            for component in config["components"]
            if component.get("props", {}).get("value") == "en"
            and component.get("type") == "dropdown"
        )

        self.assertEqual(
            dropdown["props"]["choices"],
            gradio_app.LANGUAGE_CHOICES,
        )
        self.assertEqual(
            dropdown["props"]["label"],
            "🌐 Interface language (14)",
        )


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
        for language in MAINTAINED_UI_LOCALES:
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

        for language in MAINTAINED_UI_LOCALES:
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

        modern_disabled = gradio_app._processing_mode_controls(
            False,
            PostProcess.NONE.value,
            "en",
            OutputQuality.SOURCE_FAITHFUL.value,
            CleanerType.LAMA.value,
            False,
            False,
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

        denoise = component_with_label(
            "checkbox",
            tr("en", "nvidia_denoise_enabled_label"),
        )
        denoise_strength = component_with_label(
            "dropdown",
            tr("en", "nvidia_denoise_strength_label"),
        )
        deblur = component_with_label(
            "checkbox",
            tr("en", "nvidia_deblur_enabled_label"),
        )
        deblur_strength = component_with_label(
            "dropdown",
            tr("en", "nvidia_deblur_strength_label"),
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
        self.assertFalse(denoise["value"])
        self.assertEqual(denoise_strength["value"], NvidiaStrength.LOW.value)
        self.assertFalse(denoise_strength["visible"])
        self.assertFalse(deblur["value"])
        self.assertEqual(deblur_strength["value"], NvidiaStrength.LOW.value)
        self.assertFalse(deblur_strength["visible"])
        self.assertFalse(upscale["value"])
        self.assertEqual(target["value"], NvidiaVSRTarget.UHD.value)
        self.assertFalse(target["visible"])
        self.assertEqual(quality["value"], NvidiaVSRQuality.HIGH.value)
        self.assertFalse(quality["visible"])
        self.assertEqual(codec["value"], NvidiaCodec.AUTO.value)
        self.assertFalse(codec["visible"])

        for language in MAINTAINED_UI_LOCALES:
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
                    current_nvidia_denoise_enabled=True,
                    current_nvidia_denoise_strength=(
                        NvidiaStrength.MEDIUM.value
                    ),
                    current_nvidia_deblur_enabled=True,
                    current_nvidia_deblur_strength=(
                        NvidiaStrength.HIGH.value
                    ),
                    current_nvidia_upscale_enabled=True,
                    current_nvidia_codec=NvidiaCodec.HEVC.value,
                )
                (
                    denoise_update,
                    denoise_strength_update,
                    deblur_update,
                    deblur_strength_update,
                    upscale_update,
                    codec_update,
                    chain_warning,
                    preserve_clean_update,
                ) = (
                    modern_updates[-8:]
                )
                self.assertTrue(denoise_update["value"])
                self.assertEqual(
                    denoise_strength_update["value"],
                    NvidiaStrength.MEDIUM.value,
                )
                self.assertTrue(denoise_strength_update["visible"])
                self.assertTrue(deblur_update["value"])
                self.assertEqual(
                    deblur_strength_update["value"],
                    NvidiaStrength.HIGH.value,
                )
                self.assertTrue(deblur_strength_update["visible"])
                self.assertTrue(upscale_update["value"])
                self.assertEqual(codec_update["value"], NvidiaCodec.HEVC.value)
                self.assertTrue(codec_update["visible"])
                self.assertTrue(chain_warning["visible"])
                self.assertEqual(
                    chain_warning["value"],
                    tr(language, "nvidia_cleanup_chain_warning"),
                )
                self.assertTrue(preserve_clean_update["value"])
                self.assertTrue(preserve_clean_update["visible"])
                self.assertEqual(
                    preserve_clean_update["label"],
                    tr(language, "preserve_clean_master_label"),
                )

    def test_clean_master_checkbox_defaults_on_and_only_shows_for_chain(self):
        components = gradio_app.demo.get_config_file()["components"]
        retention_checkboxes = [
            component
            for component in components
            if component["type"] == "checkbox"
            and component["props"].get("label")
            == "Keep watermark-removed master"
        ]
        self.assertEqual(len(retention_checkboxes), 1)
        self.assertTrue(retention_checkboxes[0]["props"]["value"])
        self.assertFalse(retention_checkboxes[0]["props"]["visible"])

        self.assertTrue(
            gradio_app._preserve_clean_master_visibility(
                True,
                False,
                False,
                True,
            )["visible"]
        )
        self.assertFalse(
            gradio_app._preserve_clean_master_visibility(
                False,
                True,
                True,
                True,
            )["visible"]
        )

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
            "en",
            False,
            False,
            False,
        )
        visible_updates = gradio_app._nvidia_control_visibility(
            "en",
            True,
            True,
            True,
        )
        self.assertTrue(all(update["visible"] is False for update in hidden_updates))
        self.assertTrue(all(update["visible"] is True for update in visible_updates))

    def test_nvidia_rc9_choices_are_localized_and_keep_stable_values(self):
        for language in MAINTAINED_UI_LOCALES:
            with self.subTest(language=language):
                quality_choices = gradio_app._nvidia_quality_choices(language)
                self.assertEqual(
                    [value for _, value in quality_choices],
                    [quality.value for quality in NvidiaVSRQuality],
                )
                strength_choices = gradio_app._nvidia_strength_choices(language)
                self.assertEqual(
                    [value for _, value in strength_choices],
                    [strength.value for strength in NvidiaStrength],
                )
                codec_choices = gradio_app._nvidia_codec_choices(language)
                self.assertEqual(
                    [value for _, value in codec_choices],
                    [codec.value for codec in NvidiaCodec],
                )
                for label, _ in (
                    quality_choices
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

    def test_unblend_is_offered_only_with_an_installed_mark_profile(self):
        for installed in (False, True):
            with (
                self.subTest(installed=installed),
                patch.object(
                    gradio_app,
                    "profile_installed",
                    return_value=installed,
                ),
            ):
                for language in MAINTAINED_UI_LOCALES:
                    values = [
                        value
                        for _, value in gradio_app._cleaner_choices(language)
                    ]
                    self.assertEqual(
                        CleanerType.UNBLEND.value in values,
                        installed,
                    )
                    self.assertEqual(
                        "Unblend" in gradio_app._cleaning_mode_info(language),
                        installed,
                    )
                    self.assertEqual(values[0], CleanerType.LAMA.value)

    def test_unblend_runtime_status_names_no_detector(self):
        for installed, expected in (
            (True, "Unblend (your own measured mark)"),
            (False, "Unblend unavailable"),
        ):
            with (
                self.subTest(installed=installed),
                patch.object(
                    gradio_app,
                    "profile_installed",
                    return_value=installed,
                ),
            ):
                status = gradio_app.get_runtime_status(
                    "en",
                    cleaner_type=CleanerType.UNBLEND,
                )
                self.assertIn(expected, status)
                self.assertNotIn("YOLO", status)

    def test_ui_exposes_every_cleaner_and_keeps_lama_as_default(self):
        with patch.object(gradio_app, "profile_installed", return_value=False):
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

    def test_language_updates_preserve_output_quality_value(self):
        updates = gradio_app.update_ui_language(
            "de",
            "e2fgvi_hq",
            "lossless_master",
        )
        quality_update = updates[3]
        self.assertEqual(quality_update["value"], "lossless_master")
        self.assertIn("Ausgabequalität", quality_update["label"])

    def test_all_locales_have_the_same_keys(self):
        self.assertEqual(validate_translations(), {})

    def test_main_honors_open_browser_environment_flag(self):
        with (
            patch.dict(
                os.environ,
                {"FRAMEMEND_OPEN_BROWSER": "false"},
                clear=False,
            ),
            patch.object(gradio_app.demo, "launch") as launch,
        ):
            gradio_app.main()

        self.assertFalse(launch.call_args.kwargs["inbrowser"])
        self.assertIs(
            launch.call_args.kwargs["theme"],
            gradio_app._APP_THEME,
        )

    def test_gradio_six_copy_button_uses_buttons_api(self):
        components = gradio_app.demo.get_config_file()["components"]
        output_folders = [
            component
            for component in components
            if component["type"] == "textbox"
            and component["props"].get("label") == "Output folder"
        ]

        self.assertEqual(len(output_folders), 1)
        self.assertEqual(output_folders[0]["props"]["buttons"], ["copy"])

    @unittest.skipUnless(os.name == "nt", "Windows path regression")
    def test_gradio_six_upload_modules_share_windows_path_guard(self):
        from gradio import route_utils, static_server
        from gradio_client import utils as client_utils

        sanitizer = client_utils.strip_invalid_filename_characters
        self.assertIs(route_utils.client_utils, client_utils)
        self.assertIs(static_server.client_utils, client_utils)
        self.assertTrue(
            getattr(sanitizer, "_framemend_windows_path_guard", False)
        )
        self.assertIs(
            getattr(sanitizer, "_framemend_original_sanitizer", None),
            gradio_app._ORIGINAL_GRADIO_FILENAME_SANITIZER,
        )

    def test_framemend_branding_retains_sora_function_and_fork_credit(self):
        canonical_url = (
            "https://github.com/CodaLilitari/framemend-portable"
        )
        for language in MAINTAINED_UI_LOCALES:
            with self.subTest(language=language):
                header = tr(language, "header")
                footer = tr(language, "footer")
                self.assertIn("FrameMend Portable", header)
                self.assertIn("Sora", header)
                self.assertIn("linkedlist771", footer)
                self.assertIn("SoraWatermarkCleaner", footer)
                self.assertIn("Andrei Pemberton", footer)
                self.assertIn("Coda Lilitari", footer)
                self.assertIn("andreipemberton", footer)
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
