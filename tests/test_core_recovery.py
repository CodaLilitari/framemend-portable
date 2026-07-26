import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

_YOLO_CONFIG_ROOT = (
    Path(__file__).resolve().parents[1] / "gradio_outputs" / ".ultralytics"
)
(_YOLO_CONFIG_ROOT / "Ultralytics").mkdir(parents=True, exist_ok=True)
os.environ.setdefault("YOLO_CONFIG_DIR", str(_YOLO_CONFIG_ROOT))

from sorawm.core import AudioMergeError, SoraWM


class _FailingFFmpegOutput:
    def overwrite_output(self):
        return self

    def run(self, quiet=True):
        raise RuntimeError("simulated mux failure")


class _Input:
    audio = object()


class AudioRecoveryTests(unittest.TestCase):
    def test_fractional_bbox_is_rounded_outward_and_padded(self):
        mask = SoraWM._mask_from_bbox(
            (10.8, 11.2, 20.1, 21.1),
            width=40,
            height=40,
            padding=2,
        )

        expected = np.zeros((40, 40), np.uint8)
        expected[9:24, 8:23] = 255
        self.assertTrue(np.array_equal(mask, expected))

    def test_audio_mux_failure_preserves_cleaned_video_and_existing_output(self):
        sora_wm = SoraWM.__new__(SoraWM)
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "input.mp4"
            temp_output = root / "temp_cleaned.mp4"
            final_output = root / "cleaned.mp4"
            temp_output.write_bytes(b"completed-cleaned-video")
            final_output.write_bytes(b"previous-result")

            with (
                patch(
                    "sorawm.core.ffmpeg.probe",
                    return_value={"streams": [{"codec_type": "audio"}]},
                ),
                patch("sorawm.core.ffmpeg.input", return_value=_Input()),
                patch(
                    "sorawm.core.ffmpeg.output",
                    return_value=_FailingFFmpegOutput(),
                ),
            ):
                with self.assertRaises(AudioMergeError) as raised:
                    sora_wm.merge_audio_track(
                        input_path,
                        temp_output,
                        final_output,
                    )

            self.assertEqual(raised.exception.recovery_path, temp_output)
            self.assertEqual(
                temp_output.read_bytes(),
                b"completed-cleaned-video",
            )
            self.assertEqual(final_output.read_bytes(), b"previous-result")
            self.assertEqual(list(root.glob(".*.mux.mp4")), [])

    def test_no_audio_atomically_promotes_cleaned_video(self):
        sora_wm = SoraWM.__new__(SoraWM)
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "input.mp4"
            temp_output = root / "temp_cleaned.mp4"
            final_output = root / "cleaned.mp4"
            temp_output.write_bytes(b"completed-cleaned-video")

            with patch(
                "sorawm.core.ffmpeg.probe",
                return_value={"streams": [{"codec_type": "video"}]},
            ):
                sora_wm.merge_audio_track(
                    input_path,
                    temp_output,
                    final_output,
                )

            self.assertFalse(temp_output.exists())
            self.assertEqual(
                final_output.read_bytes(),
                b"completed-cleaned-video",
            )


if __name__ == "__main__":
    unittest.main()
