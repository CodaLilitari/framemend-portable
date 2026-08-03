import os
import subprocess
import threading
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

from framemend.core import AudioMergeError, FrameMend
from framemend.schemas import CleanerType, OutputQuality
from framemend.utils.ffmpeg_utils import (
    get_ffmpeg_executable,
    get_ffprobe_executable,
)


class _NoWatermarkDetector:
    batch_size = 2
    use_half = False

    @staticmethod
    def detect_batch(frames):
        return [
            {
                "detected": False,
                "bbox": None,
                "confidence": None,
                "center": None,
            }
            for _ in frames
        ]


class _UnusedCleaner:
    batch_size = 1
    device = type("Device", (), {"type": "cpu"})()


class AudioRecoveryTests(unittest.TestCase):
    def test_run_honors_a_preexisting_cancellation_before_video_open(self):
        framemend = FrameMend.__new__(FrameMend)
        cancel_event = threading.Event()
        cancel_event.set()

        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "input.mp4"
            output_path = root / "input_clean.mp4"
            input_path.write_bytes(b"source-video-bytes")

            with (
                patch(
                    "framemend.core.VideoLoader",
                    side_effect=AssertionError("video must not be opened"),
                ),
                self.assertRaisesRegex(RuntimeError, "stopped|cancelled"),
            ):
                framemend.run(
                    input_path,
                    output_path,
                    cancel_event=cancel_event,
                )

            self.assertFalse(output_path.exists())

    def test_fractional_bbox_is_rounded_outward_and_padded(self):
        mask = FrameMend._mask_from_bbox(
            (10.8, 11.2, 20.1, 21.1),
            width=40,
            height=40,
            padding=2,
        )

        expected = np.zeros((40, 40), np.uint8)
        expected[9:24, 8:23] = 255
        self.assertTrue(np.array_equal(mask, expected))

    def test_source_faithful_nvenc_profile_has_no_bitrate_ceiling_or_scale(self):
        framemend = FrameMend.__new__(FrameMend)
        framemend.encoder = "h264_nvenc"
        with patch.dict(os.environ, {}, clear=True):
            options = framemend._get_output_options(
                "4000000",
                OutputQuality.SOURCE_FAITHFUL,
            )

        self.assertEqual(options["preset"], "p7")
        self.assertEqual(options["cq"], "16")
        self.assertEqual(options["multipass"], "fullres")
        self.assertEqual(options["video_bitrate"], "0")
        self.assertNotIn("maxrate", options)
        self.assertNotIn("bufsize", options)
        self.assertFalse(any("scale" in key for key in options))

    def test_lossless_master_uses_rgb_ffv1(self):
        framemend = FrameMend.__new__(FrameMend)
        framemend.encoder = "h264_nvenc"
        options = framemend._get_output_options(
            "4000000",
            OutputQuality.LOSSLESS_MASTER,
        )

        self.assertEqual(options["vcodec"], "ffv1")
        self.assertEqual(options["pix_fmt"], "bgr0")
        self.assertEqual(options["level"], "3")

    def test_no_detection_copies_source_bytes_without_starting_encoder(self):
        class FakeVideoLoader:
            width = 2
            height = 2
            fps = 30.0
            frame_rate = "30/1"
            total_frames = 2
            original_bitrate = "1000"

            def __init__(self, _path):
                pass

            def __iter__(self):
                yield np.zeros((2, 2, 3), np.uint8)
                yield np.zeros((2, 2, 3), np.uint8)

        framemend = FrameMend.__new__(FrameMend)
        framemend.detector = _NoWatermarkDetector()
        framemend.cleaner = _UnusedCleaner()
        framemend.cleaner_type = CleanerType.LAMA
        framemend.encoder = "libx264"

        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "input.mp4"
            output_path = root / "input_clean.mp4"
            input_path.write_bytes(b"source-video-bytes")

            with (
                patch("framemend.core.VideoLoader", FakeVideoLoader),
                patch(
                    "framemend.core.ffmpeg.input",
                    side_effect=AssertionError("encoder must not start"),
                ),
            ):
                framemend.run(input_path, output_path)

            self.assertEqual(output_path.read_bytes(), input_path.read_bytes())
            self.assertFalse(any(root.glob(".framemend-pass-*.mp4")))

    def test_no_detection_long_lossless_name_uses_short_remux_staging(self):
        class FakeVideoLoader:
            width = 2
            height = 2
            fps = 30.0
            frame_rate = "30/1"
            total_frames = 2
            original_bitrate = "1000"

            def __init__(self, _path):
                pass

            def __iter__(self):
                yield np.zeros((2, 2, 3), np.uint8)
                yield np.zeros((2, 2, 3), np.uint8)

        framemend = FrameMend.__new__(FrameMend)
        framemend.detector = _NoWatermarkDetector()
        framemend.cleaner = _UnusedCleaner()
        framemend.cleaner_type = CleanerType.LAMA
        framemend.encoder = "libx264"
        commands = []

        def successful_remux(command, capture_output, check):
            commands.append(command)
            staging_path = Path(command[-1])
            self.assertTrue(staging_path.exists())
            staging_path.write_bytes(b"losslessly-remuxed-source")
            return subprocess.CompletedProcess(command, 0, b"", b"")

        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "input.mp4"
            input_path.write_bytes(b"source-video-bytes")
            final_tail = "_clean.mkv"
            target_final_units = 230
            parent_units = len(f"{root.resolve()}{os.sep}".encode("utf-16-le")) // 2
            stem_units = target_final_units - parent_units - len(final_tail)
            output_path = root / f"{'x' * stem_units}{final_tail}"
            legacy_staging_path = root / (
                f".{output_path.stem}.{'0' * 32}.passthrough.mkv"
            )
            legacy_units = (
                len(str(legacy_staging_path.resolve()).encode("utf-16-le")) // 2
            )
            self.assertGreaterEqual(legacy_units, 260)

            with (
                patch("framemend.core.VideoLoader", FakeVideoLoader),
                patch("framemend.core.subprocess.run", side_effect=successful_remux),
                patch(
                    "framemend.core.ffmpeg.input",
                    side_effect=AssertionError("encoder must not start"),
                ),
            ):
                framemend.run(
                    input_path,
                    output_path,
                    output_quality=OutputQuality.LOSSLESS_MASTER,
                )

            self.assertEqual(output_path.read_bytes(), b"losslessly-remuxed-source")
            self.assertEqual(len(commands), 1)
            command = commands[0]
            staging_path = Path(command[-1])
            self.assertEqual(staging_path.parent, output_path.parent)
            self.assertTrue(
                staging_path.name.startswith(".framemend-pass-")
            )
            self.assertEqual(staging_path.suffix, ".mkv")
            self.assertNotIn(output_path.stem, staging_path.name)
            self.assertEqual(command[command.index("-c") + 1], "copy")
            self.assertFalse(staging_path.exists())

    def test_audio_mux_failure_preserves_cleaned_video_and_existing_output(self):
        framemend = FrameMend.__new__(FrameMend)
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "input.mp4"
            temp_output = root / "temp_cleaned.mp4"
            final_output = root / "cleaned.mp4"
            temp_output.write_bytes(b"completed-cleaned-video")
            final_output.write_bytes(b"previous-result")

            with (
                patch(
                    "framemend.core.ffmpeg.probe",
                    return_value={
                        "streams": [
                            {"codec_type": "video"},
                            {"codec_type": "audio", "channels": 2},
                        ]
                    },
                ),
                patch(
                    "framemend.core.subprocess.run",
                    return_value=subprocess.CompletedProcess(
                        args=[],
                        returncode=1,
                        stdout=b"",
                        stderr=b"simulated mux failure",
                    ),
                ),
            ):
                with self.assertRaises(AudioMergeError) as raised:
                    framemend.merge_audio_track(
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

    def test_compatible_audio_is_stream_copied(self):
        framemend = FrameMend.__new__(FrameMend)
        commands = []

        def successful_mux(command, capture_output, check, timeout=None):
            commands.append(command)
            Path(command[-1]).write_bytes(b"muxed-with-original-audio")
            return subprocess.CompletedProcess(command, 0, b"", b"")

        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "input.mp4"
            temp_output = root / "temp_cleaned.mp4"
            final_output = root / "cleaned.mp4"
            input_path.write_bytes(b"source")
            temp_output.write_bytes(b"cleaned-video")

            with (
                patch(
                    "framemend.core.ffmpeg.probe",
                    return_value={
                        "streams": [
                            {"codec_type": "video"},
                            {"codec_type": "audio", "channels": 2},
                        ]
                    },
                ),
                patch("framemend.core.subprocess.run", side_effect=successful_mux),
            ):
                framemend.merge_audio_track(input_path, temp_output, final_output)

            self.assertEqual(final_output.read_bytes(), b"muxed-with-original-audio")
            self.assertFalse(temp_output.exists())
            self.assertEqual(len(commands), 1)
            self.assertEqual(
                commands[0][commands[0].index("-c:a") + 1],
                "copy",
            )
            self.assertTrue(
                Path(commands[0][-1]).name.startswith(".framemend-mux-")
            )
            self.assertIn("-map_metadata", commands[0])
            self.assertEqual(
                commands[0][commands[0].index("-map_metadata:s:a:0") + 1],
                "1:s:a:0",
            )
            self.assertIn("-map_chapters", commands[0])

    def test_mapped_stream_metadata_is_preserved_per_stream(self):
        framemend = FrameMend.__new__(FrameMend)
        commands = []

        def successful_mux(command, capture_output, check, timeout=None):
            commands.append(command)
            Path(command[-1]).write_bytes(b"muxed-with-stream-metadata")
            return subprocess.CompletedProcess(command, 0, b"", b"")

        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "input.mkv"
            temp_output = root / "processed.mkv"
            final_output = root / "processed_final.mkv"
            input_path.write_bytes(b"source")
            temp_output.write_bytes(b"processed-video")

            with (
                patch(
                    "framemend.core.ffmpeg.probe",
                    return_value={
                        "streams": [
                            {"codec_type": "video"},
                            {
                                "codec_type": "audio",
                                "channels": 2,
                                "tags": {"language": "eng"},
                            },
                            {
                                "codec_type": "audio",
                                "channels": 2,
                                "tags": {"language": "fra"},
                            },
                            {
                                "codec_type": "subtitle",
                                "tags": {"language": "deu"},
                            },
                            {
                                "codec_type": "data",
                                "tags": {"title": "timed metadata"},
                            },
                            {
                                "codec_type": "attachment",
                                "tags": {"filename": "font.ttf"},
                            },
                        ]
                    },
                ),
                patch("framemend.core.subprocess.run", side_effect=successful_mux),
            ):
                framemend.merge_audio_track(
                    input_path,
                    temp_output,
                    final_output,
                )

        command = commands[0]
        for stream_specifier in ("a:0", "a:1", "s:0", "d:0", "t:0"):
            option = f"-map_metadata:s:{stream_specifier}"
            with self.subTest(stream_specifier=stream_specifier):
                self.assertEqual(
                    command[command.index(option) + 1],
                    f"1:s:{stream_specifier}",
                )
        self.assertEqual(command[command.index("-c:a") + 1], "copy")

    def test_real_ffmpeg_remux_retains_audio_language_without_reencoding(self):
        framemend = FrameMend.__new__(FrameMend)
        ffmpeg_executable = get_ffmpeg_executable()
        ffprobe_executable = get_ffprobe_executable()
        for executable in (ffmpeg_executable, ffprobe_executable):
            try:
                subprocess.run(
                    [executable, "-version"],
                    capture_output=True,
                    check=True,
                    timeout=10,
                )
            except (OSError, subprocess.SubprocessError) as exc:
                self.skipTest(f"FFmpeg integration tools are unavailable: {exc}")

        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "source.mp4"
            temp_output = root / "processed.mp4"
            final_output = root / "processed_final.mp4"
            source_command = [
                ffmpeg_executable,
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "lavfi",
                "-i",
                "color=c=blue:s=64x64:r=24:d=0.5",
                "-f",
                "lavfi",
                "-i",
                "sine=frequency=440:sample_rate=48000:duration=0.5",
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-c:v",
                "mpeg4",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-metadata:s:a:0",
                "language=eng",
                str(input_path),
            ]
            processed_command = [
                ffmpeg_executable,
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "lavfi",
                "-i",
                "color=c=red:s=64x64:r=24:d=0.5",
                "-c:v",
                "mpeg4",
                "-pix_fmt",
                "yuv420p",
                "-an",
                str(temp_output),
            ]
            for command in (source_command, processed_command):
                subprocess.run(
                    command,
                    capture_output=True,
                    check=True,
                    timeout=30,
                )

            warning = framemend.merge_audio_track(
                input_path,
                temp_output,
                final_output,
            )

            def probe_audio_value(entry: str) -> str:
                result = subprocess.run(
                    [
                        ffprobe_executable,
                        "-v",
                        "error",
                        "-select_streams",
                        "a:0",
                        "-show_entries",
                        entry,
                        "-of",
                        "default=noprint_wrappers=1:nokey=1",
                        str(final_output),
                    ],
                    capture_output=True,
                    check=True,
                    timeout=10,
                    text=True,
                )
                return result.stdout.strip()

            def audio_packet_hash(video_path: Path) -> str:
                result = subprocess.run(
                    [
                        ffmpeg_executable,
                        "-hide_banner",
                        "-loglevel",
                        "error",
                        "-i",
                        str(video_path),
                        "-map",
                        "0:a:0",
                        "-c",
                        "copy",
                        "-f",
                        "hash",
                        "-hash",
                        "md5",
                        "-",
                    ],
                    capture_output=True,
                    check=True,
                    timeout=10,
                    text=True,
                )
                return result.stdout.strip()

            self.assertIsNone(warning)
            self.assertEqual(probe_audio_value("stream=codec_name"), "aac")
            self.assertEqual(probe_audio_value("stream_tags=language"), "eng")
            self.assertEqual(
                audio_packet_hash(final_output),
                audio_packet_hash(input_path),
            )

    def test_incompatible_audio_uses_high_quality_aac_fallback(self):
        framemend = FrameMend.__new__(FrameMend)
        commands = []

        def copy_fails_then_aac_succeeds(
            command,
            capture_output,
            check,
            timeout=None,
        ):
            commands.append(command)
            audio_codec = command[command.index("-c:a") + 1]
            if audio_codec == "copy":
                return subprocess.CompletedProcess(command, 1, b"", b"incompatible")
            Path(command[-1]).write_bytes(b"muxed-with-aac")
            return subprocess.CompletedProcess(command, 0, b"", b"")

        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "input.mp4"
            temp_output = root / "temp_cleaned.mp4"
            final_output = root / "cleaned.mp4"
            input_path.write_bytes(b"source")
            temp_output.write_bytes(b"cleaned-video")

            with (
                patch(
                    "framemend.core.ffmpeg.probe",
                    return_value={
                        "streams": [
                            {"codec_type": "video"},
                            {"codec_type": "audio", "channels": 2},
                        ]
                    },
                ),
                patch(
                    "framemend.core.subprocess.run",
                    side_effect=copy_fails_then_aac_succeeds,
                ),
            ):
                framemend.merge_audio_track(input_path, temp_output, final_output)

            self.assertEqual(len(commands), 2)
            fallback = commands[-1]
            self.assertEqual(fallback[fallback.index("-c:a") + 1], "aac")
            self.assertEqual(fallback[fallback.index("-b:a") + 1], "256k")
            self.assertEqual(final_output.read_bytes(), b"muxed-with-aac")

    def test_atomic_mux_replace_failure_keeps_video_recovery(self):
        framemend = FrameMend.__new__(FrameMend)

        def successful_mux(command, capture_output, check, timeout=None):
            Path(command[-1]).write_bytes(b"staged-mux")
            return subprocess.CompletedProcess(command, 0, b"", b"")

        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "input.mp4"
            temp_output = root / "temp_cleaned.mp4"
            final_output = root / "cleaned.mp4"
            input_path.write_bytes(b"source")
            temp_output.write_bytes(b"recoverable-video")
            final_output.write_bytes(b"locked-existing-output")

            with (
                patch(
                    "framemend.core.ffmpeg.probe",
                    return_value={
                        "streams": [
                            {"codec_type": "video"},
                            {"codec_type": "audio", "channels": 2},
                        ]
                    },
                ),
                patch("framemend.core.subprocess.run", side_effect=successful_mux),
                patch.object(Path, "replace", side_effect=OSError("destination locked")),
            ):
                with self.assertRaises(AudioMergeError) as raised:
                    framemend.merge_audio_track(
                        input_path,
                        temp_output,
                        final_output,
                    )

            self.assertEqual(raised.exception.recovery_path, temp_output)
            self.assertEqual(temp_output.read_bytes(), b"recoverable-video")
            self.assertEqual(final_output.read_bytes(), b"locked-existing-output")
            self.assertEqual(list(root.glob(".*.mux.mp4")), [])

    def test_no_audio_atomically_promotes_cleaned_video(self):
        framemend = FrameMend.__new__(FrameMend)
        commands = []

        def successful_mux(command, capture_output, check, timeout=None):
            commands.append(command)
            Path(command[-1]).write_bytes(b"completed-cleaned-video")
            return subprocess.CompletedProcess(command, 0, b"", b"")

        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "input.mp4"
            temp_output = root / "temp_cleaned.mp4"
            final_output = root / "cleaned.mp4"
            temp_output.write_bytes(b"completed-cleaned-video")

            with patch(
                "framemend.core.ffmpeg.probe",
                return_value={"streams": [{"codec_type": "video"}]},
            ), patch("framemend.core.subprocess.run", side_effect=successful_mux):
                framemend.merge_audio_track(input_path, temp_output, final_output)

            self.assertFalse(temp_output.exists())
            self.assertEqual(
                final_output.read_bytes(),
                b"completed-cleaned-video",
            )
            self.assertIn("1:a?", commands[0])


if __name__ == "__main__":
    unittest.main()
