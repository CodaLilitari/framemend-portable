import unittest
from pathlib import Path
from unittest.mock import patch

from framemend.utils.video_utils import VideoLoader


class VideoLoaderMetadataTests(unittest.TestCase):
    def test_fractional_frame_rate_and_color_tags_are_preserved(self):
        probe = {
            "streams": [
                {
                    "codec_type": "video",
                    "width": 1920,
                    "height": 1080,
                    "avg_frame_rate": "30000/1001",
                    "r_frame_rate": "30000/1001",
                    "nb_frames": "300",
                    "bit_rate": "5000000",
                    "color_range": "tv",
                    "color_space": "bt709",
                    "color_transfer": "bt709",
                    "color_primaries": "bt709",
                    "chroma_location": "left",
                    "display_aspect_ratio": "16:9",
                }
            ],
            "format": {"duration": "10.01"},
        }

        with patch("framemend.utils.video_utils.ffmpeg.probe", return_value=probe):
            loader = VideoLoader(Path("input.mp4"))

        self.assertEqual(loader.frame_rate, "30000/1001")
        self.assertAlmostEqual(loader.fps, 30000 / 1001)
        self.assertEqual(
            loader.get_output_color_options(),
            {
                "color_range": "tv",
                "colorspace": "bt709",
                "chroma_sample_location": "left",
                "color_trc": "bt709",
                "color_primaries": "bt709",
                "aspect": "16:9",
            },
        )

    def test_rgb_lossless_output_uses_full_range_without_chroma_tag(self):
        probe = {
            "streams": [
                {
                    "codec_type": "video",
                    "width": 1280,
                    "height": 720,
                    "avg_frame_rate": "30/1",
                    "r_frame_rate": "30/1",
                    "nb_frames": "30",
                    "color_range": "tv",
                    "color_space": "bt709",
                    "color_transfer": "bt709",
                    "color_primaries": "bt709",
                    "chroma_location": "left",
                }
            ],
            "format": {"duration": "1"},
        }

        with patch("framemend.utils.video_utils.ffmpeg.probe", return_value=probe):
            loader = VideoLoader(Path("input.mp4"))

        options = loader.get_output_color_options(rgb_lossless=True)
        self.assertEqual(options["color_range"], "pc")
        self.assertEqual(options["colorspace"], "rgb")
        self.assertNotIn("chroma_sample_location", options)


if __name__ == "__main__":
    unittest.main()
