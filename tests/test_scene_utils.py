import unittest

import numpy as np

from framemend.utils.scene_utils import (
    SceneCutConfig,
    SceneCutDetector,
    merge_segment_boundaries,
)


class SceneCutDetectorTests(unittest.TestCase):
    def make_detector(self):
        return SceneCutDetector(
            SceneCutConfig(
                minimum_scene_frames=2,
                thumbnail_width=16,
                thumbnail_height=9,
            )
        )

    def test_detects_a_hard_cut(self):
        detector = self.make_detector()
        frames = [
            np.zeros((32, 48, 3), np.uint8),
            np.zeros((32, 48, 3), np.uint8),
            np.full((32, 48, 3), 255, np.uint8),
        ]

        self.assertEqual(
            [detector.update(frame, index) for index, frame in enumerate(frames)],
            [False, False, True],
        )

    def test_small_frame_changes_do_not_create_boundaries(self):
        detector = self.make_detector()
        results = []
        for index, value in enumerate((30, 35, 40, 45, 50, 55)):
            frame = np.full((32, 48, 3), value, np.uint8)
            results.append(detector.update(frame, index))

        self.assertFalse(any(results))

    def test_boundary_merge_is_sorted_unique_and_bounded(self):
        self.assertEqual(
            merge_segment_boundaries(20, [8, 4, 8], [-1, 12, 30]),
            [0, 4, 8, 12, 20],
        )


if __name__ == "__main__":
    unittest.main()
