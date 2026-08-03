import unittest

from framemend.utils.imputation_utils import (
    find_2d_data_bkps,
    get_interval_average_bbox,
)


class ImputationSafetyTests(unittest.TestCase):
    def test_breakpoint_detection_handles_empty_and_missing_sequences(self):
        self.assertEqual(find_2d_data_bkps([]), [])
        self.assertEqual(find_2d_data_bkps([None]), [])
        self.assertEqual(find_2d_data_bkps([None, None, None]), [])

    def test_breakpoint_detection_handles_a_constant_track(self):
        self.assertEqual(
            find_2d_data_bkps([(10.5, 20.5), None, (10.5, 20.5)]),
            [],
        )

    def test_breakpoint_detection_handles_short_mixed_tracks(self):
        self.assertEqual(find_2d_data_bkps([(10.0, 20.0), None]), [])
        self.assertEqual(
            find_2d_data_bkps([(10.0, 20.0), None, (30.0, 40.0)]),
            [],
        )

    def test_average_bbox_retains_fractional_precision(self):
        averages = get_interval_average_bbox(
            [
                (10.25, 11.5, 20.75, 21.125),
                (10.75, 12.0, 21.25, 21.875),
            ],
            [0, 2],
        )

        self.assertEqual(averages, [(10.5, 11.75, 21.0, 21.5)])


if __name__ == "__main__":
    unittest.main()
