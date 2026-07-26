import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


_YOLO_CONFIG_ROOT = (
    Path(__file__).resolve().parents[1] / "gradio_outputs" / ".ultralytics"
)
(_YOLO_CONFIG_ROOT / "Ultralytics").mkdir(parents=True, exist_ok=True)
os.environ.setdefault("YOLO_CONFIG_DIR", str(_YOLO_CONFIG_ROOT))

import gradio_app  # noqa: E402
from sorawm.core import AudioMergeError  # noqa: E402
from sorawm.web_i18n import validate_translations  # noqa: E402


class _ProgressRecorder:
    def __init__(self):
        self.calls = []

    def __call__(self, value, desc=None):
        self.calls.append((value, desc))


class _SuccessfulCleaner:
    def run(self, input_path, output_path, progress_callback=None):
        output_path.write_bytes(f"clean:{input_path.name}".encode())
        if progress_callback:
            progress_callback(100)


class _MixedCleaner:
    def run(self, input_path, output_path, progress_callback=None):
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

    def test_clean_names_keep_suffix_and_avoid_collisions(self):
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
            self.assertEqual(second.name, "clip_2_clean.mp4")
            self.assertEqual(unsafe.name, "bad_name_clean.mp4")
            self.assertTrue(
                all(
                    path.name.endswith("_clean.mp4")
                    for path in [
                        first,
                        second,
                        unsafe,
                    ]
                )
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
                ["one_clean.mp4", "two_clean.mp4"],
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

    def test_all_locales_have_the_same_keys(self):
        self.assertEqual(validate_translations(), {})


if __name__ == "__main__":
    unittest.main()
