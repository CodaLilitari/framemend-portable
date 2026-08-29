import unittest

import numpy as np

from framemend.watermark_detector import FrameMendWatermarkDetector


class _FakeTensor:
    def __init__(self, value):
        self.value = np.asarray(value, dtype=np.float32)

    def cpu(self):
        return self

    def numpy(self):
        return self.value


class _FakeBox:
    xyxy = [_FakeTensor([10.25, 11.5, 20.75, 21.125])]
    conf = [_FakeTensor(0.9)]


class _FakeBoxes:
    def __len__(self):
        return 1

    def __getitem__(self, _index):
        return _FakeBox()


class _FakeResult:
    boxes = _FakeBoxes()


class WatermarkDetectorPrecisionTests(unittest.TestCase):
    def test_bbox_retains_subpixel_precision_for_outward_mask_rounding(self):
        result = FrameMendWatermarkDetector._parse_result(_FakeResult())

        self.assertEqual(
            result["bbox"],
            (10.25, 11.5, 20.75, 21.125),
        )
        self.assertEqual(result["center"], (15, 16))


if __name__ == "__main__":
    unittest.main()
