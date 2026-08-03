import unittest

from framemend.schemas import MaskCoverage
from framemend.utils.temporal_bbox_utils import (
    get_extra_mask_padding,
    get_mask_coverage_policy,
    stabilize_bboxes,
)


class TemporalBBoxStabilizationTests(unittest.TestCase):
    width = 1280
    height = 704
    fps = 30.0
    bbox = (10.25, 11.5, 110.75, 61.125)

    def stabilize(
        self,
        boxes,
        *,
        profile=MaskCoverage.STANDARD,
        boundaries=None,
        confidences=None,
        width=None,
        height=None,
        fps=None,
    ):
        if confidences is None:
            confidences = [
                0.9 if bbox is not None else None
                for bbox in boxes
            ]
        return stabilize_bboxes(
            boxes,
            confidences,
            boundaries,
            width=width or self.width,
            height=height or self.height,
            fps=fps or self.fps,
            profile=profile,
        )

    def test_isolated_detection_remains_local_and_cannot_seed_a_shot(self):
        result = self.stabilize(
            [None, None, self.bbox, None, None],
        )

        self.assertEqual(
            result.boxes,
            (None, None, self.bbox, None, None),
        )
        self.assertEqual(result.accepted_detections, 0)
        self.assertEqual(result.local_only_detections, 1)
        self.assertEqual(result.interpolated_frames, 0)

    def test_two_hits_do_not_create_a_track_or_bridge_a_gap(self):
        result = self.stabilize(
            [self.bbox, None, self.bbox, None],
        )

        self.assertEqual(
            result.boxes,
            (self.bbox, None, self.bbox, None),
        )
        self.assertEqual(result.tracks, 0)

    def test_three_consistent_hits_recover_a_short_internal_gap(self):
        result = self.stabilize(
            [self.bbox, None, self.bbox, self.bbox],
        )

        self.assertEqual(result.boxes[1], self.bbox)
        self.assertEqual(result.interpolated_frames, 1)
        self.assertEqual(result.tracks, 1)

    def test_standard_does_not_bridge_a_five_frame_internal_gap(self):
        boxes = (
            [self.bbox] * 3
            + [None] * 5
            + [self.bbox] * 3
        )

        result = self.stabilize(boxes)

        self.assertTrue(all(bbox is None for bbox in result.boxes[3:8]))
        self.assertEqual(result.tracks, 2)

    def test_wider_bridges_five_frames_but_not_nine(self):
        five_frame_gap = (
            [self.bbox] * 3
            + [None] * 5
            + [self.bbox] * 3
        )
        nine_frame_gap = (
            [self.bbox] * 3
            + [None] * 9
            + [self.bbox] * 3
        )

        recovered = self.stabilize(
            five_frame_gap,
            profile=MaskCoverage.WIDER,
        )
        preserved = self.stabilize(
            nine_frame_gap,
            profile=MaskCoverage.WIDER,
        )

        self.assertTrue(all(bbox is not None for bbox in recovered.boxes))
        self.assertTrue(
            all(bbox is None for bbox in preserved.boxes[3:12])
        )

    def test_corner_jump_adds_a_boundary_and_never_interpolates_between(self):
        left = (10.0, 10.0, 110.0, 60.0)
        right = (1100.0, 620.0, 1200.0, 680.0)
        result = self.stabilize(
            [left, left, left, None, right, right, right],
            profile=MaskCoverage.WIDER,
        )

        self.assertIn(4, result.segment_boundaries)
        self.assertNotEqual(result.boxes[3], right)
        self.assertEqual(result.boxes[4], right)

    def test_explicit_scene_cut_prevents_cross_scene_support(self):
        left = (10.0, 10.0, 110.0, 60.0)
        nearby = (12.0, 10.0, 112.0, 60.0)
        result = self.stabilize(
            [left, left, left, None, nearby, nearby, nearby],
            boundaries=[4],
            profile=MaskCoverage.WIDER,
        )

        self.assertIn(4, result.segment_boundaries)
        self.assertEqual(result.boxes[3], left)
        self.assertEqual(result.boxes[4], nearby)

    def test_median_center_resists_a_compatible_geometric_outlier(self):
        boxes = [
            (10.0, 10.0, 20.0, 20.0),
            (12.0, 10.0, 22.0, 20.0),
            (18.0, 10.0, 28.0, 20.0),
            (11.0, 10.0, 21.0, 20.0),
            (13.0, 10.0, 23.0, 20.0),
        ]

        result = self.stabilize(
            boxes,
            width=100,
            height=100,
        )

        self.assertLess(result.boxes[2][0], 15.0)
        self.assertLessEqual(result.boxes[2][0], boxes[2][0])
        self.assertGreaterEqual(result.boxes[2][2], boxes[2][2])
        self.assertIsInstance(result.boxes[2][0], float)

    def test_sparse_motion_uses_frame_distance_and_interpolates_in_place(self):
        first = (10.0, 10.0, 110.0, 60.0)
        middle = (48.0, 10.0, 148.0, 60.0)
        last = (86.0, 10.0, 186.0, 60.0)
        result = self.stabilize(
            [first] + [None] * 4 + [middle] + [None] * 4 + [last],
        )

        self.assertEqual(result.boxes[0], first)
        self.assertEqual(result.boxes[5], middle)
        self.assertEqual(result.boxes[10], last)
        self.assertAlmostEqual(result.boxes[1][0], 17.6)
        self.assertAlmostEqual(result.boxes[6][0], 55.6)
        self.assertEqual(result.interpolated_frames, 8)

    def test_incompatible_one_frame_outlier_remains_local(self):
        stable = (10.0, 10.0, 110.0, 60.0)
        outlier = (1100.0, 620.0, 1200.0, 680.0)

        result = self.stabilize(
            [stable, stable, stable, outlier, stable, stable, stable],
            profile=MaskCoverage.WIDER,
        )

        self.assertEqual(result.boxes[3], outlier)
        self.assertEqual(result.segment_boundaries, (0, 7))
        self.assertEqual(result.accepted_detections, 6)
        self.assertEqual(result.local_only_detections, 1)

    def test_edge_singletons_do_not_split_a_supported_adjacent_track(self):
        stable = (10.0, 10.0, 110.0, 60.0)
        outlier = (1100.0, 620.0, 1200.0, 680.0)

        leading = self.stabilize(
            [outlier, stable, stable, stable],
            profile=MaskCoverage.WIDER,
        )
        trailing = self.stabilize(
            [stable, stable, stable, outlier],
            profile=MaskCoverage.WIDER,
        )

        for result, outlier_index in ((leading, 0), (trailing, 3)):
            with self.subTest(outlier_index=outlier_index):
                self.assertEqual(result.segment_boundaries, (0, 4))
                self.assertEqual(result.boxes[outlier_index], outlier)
                self.assertEqual(result.accepted_detections, 3)
                self.assertEqual(result.local_only_detections, 1)

    def test_validated_track_holds_only_short_scene_edges(self):
        result = self.stabilize(
            [None, self.bbox, self.bbox, self.bbox, None],
        )
        isolated = self.stabilize(
            [None, None, self.bbox, None],
        )

        self.assertEqual(result.boxes[0], self.bbox)
        self.assertEqual(result.boxes[4], self.bbox)
        self.assertEqual(
            isolated.boxes,
            (None, None, self.bbox, None),
        )

    def test_invalid_boxes_are_removed_and_partial_boxes_are_clipped(self):
        partial = (-5.0, -2.0, 20.5, 21.5)
        invalid = [
            (float("nan"), 1.0, 2.0, 3.0),
            (1.0, float("inf"), 2.0, 3.0),
            (5.0, 5.0, 5.0, 7.0),
            (200.0, 200.0, 210.0, 220.0),
        ]
        boxes = [partial, partial, partial] + invalid

        result = self.stabilize(
            boxes,
            width=100,
            height=100,
            profile=MaskCoverage.CONSERVATIVE,
        )

        self.assertEqual(result.boxes[1], (0.0, 0.0, 20.5, 21.5))
        self.assertTrue(all(bbox is None for bbox in result.boxes[3:]))

    def test_low_confidence_boxes_do_not_form_a_track(self):
        result = self.stabilize(
            [self.bbox, self.bbox, self.bbox],
            confidences=[0.24, 0.24, 0.24],
        )

        self.assertEqual(result.boxes, (None, None, None))

    def test_padding_is_monotonic_and_resolution_aware(self):
        self.assertEqual(
            get_extra_mask_padding(
                MaskCoverage.CONSERVATIVE,
                1280,
                704,
            ),
            0,
        )
        self.assertEqual(
            get_extra_mask_padding(MaskCoverage.STANDARD, 1280, 704),
            3,
        )
        self.assertEqual(
            get_extra_mask_padding(MaskCoverage.WIDER, 1280, 704),
            6,
        )

    def test_temporal_windows_scale_with_frame_rate_and_remain_odd(self):
        standard = get_mask_coverage_policy(MaskCoverage.STANDARD)

        self.assertEqual(standard.temporal_frames(30), (5, 4, 2))
        self.assertEqual(standard.temporal_frames(60), (11, 8, 4))

    def test_invalid_profile_is_rejected(self):
        with self.assertRaises(ValueError):
            get_mask_coverage_policy("unknown")


if __name__ == "__main__":
    unittest.main()
