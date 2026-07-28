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

import gradio_app  # noqa: E402
from sorawm.core import AudioMergeError  # noqa: E402
from sorawm.schemas import CleanerType  # noqa: E402
from sorawm.web_i18n import validate_translations  # noqa: E402


class _ProgressRecorder:
    def __init__(self):
        self.calls = []

    def __call__(self, value, desc=None):
        self.calls.append((value, desc))


class _SuccessfulCleaner:
    def run(
        self,
        input_path,
        output_path,
        progress_callback=None,
        output_quality=None,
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
            Path("C:/SoraWatermarkCleaner")
            / "dist"
            / "SoraWatermarkCleaner-Windows-CUDA"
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
            ):
                self.output_qualities.append(output_quality)
                super().run(
                    input_path,
                    output_path,
                    progress_callback,
                    output_quality,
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


if __name__ == "__main__":
    unittest.main()
