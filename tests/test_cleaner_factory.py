import os
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

_YOLO_CONFIG_ROOT = (
    Path(__file__).resolve().parents[1] / "gradio_outputs" / ".ultralytics"
)
(_YOLO_CONFIG_ROOT / "Ultralytics").mkdir(parents=True, exist_ok=True)
os.environ.setdefault("YOLO_CONFIG_DIR", str(_YOLO_CONFIG_ROOT))

from framemend.core import _create_cleaner
from framemend.schemas import CleanerType


class CleanerFactoryTests(unittest.TestCase):
    def test_every_cleaner_type_constructs_only_its_named_backend(self):
        lama = MagicMock(name="lama")
        e2fgvi = MagicMock(name="e2fgvi")
        propainter = MagicMock(name="propainter")
        propainter.config.mask_padding = 6
        diffueraser = MagicMock(name="diffueraser")
        diffueraser.config.mask_padding = 8
        unblend = MagicMock(name="unblend")

        with (
            patch("framemend.core.WaterMarkCleaner", return_value=lama) as lama_cls,
            patch("framemend.core.E2FGVIHQCleaner", return_value=e2fgvi) as e2_cls,
            patch(
                "framemend.cleaner.propainter_cleaner.ProPainterCleaner",
                return_value=propainter,
            ) as propainter_cls,
            patch(
                "framemend.cleaner.diffueraser_cleaner.DiffuEraserCleaner",
                return_value=diffueraser,
            ) as diffueraser_cls,
            patch(
                "framemend.cleaner.unblend_cleaner.UnblendCleaner",
                return_value=unblend,
            ) as unblend_cls,
        ):
            created_lama, lama_padding = _create_cleaner(CleanerType.LAMA)
            created_e2, _ = _create_cleaner(CleanerType.E2FGVI_HQ)
            created_propainter, propainter_padding = _create_cleaner(
                CleanerType.PROPAINTER
            )
            created_diffueraser, diffueraser_padding = _create_cleaner(
                CleanerType.DIFFUERASER
            )
            created_unblend, unblend_padding = _create_cleaner(CleanerType.UNBLEND)

        self.assertIs(created_lama, lama)
        self.assertIs(created_e2, e2fgvi)
        self.assertIs(created_propainter, propainter)
        self.assertIs(created_diffueraser, diffueraser)
        self.assertIs(created_unblend, unblend)
        self.assertEqual(lama_padding, 0)
        self.assertEqual(propainter_padding, 6)
        self.assertEqual(diffueraser_padding, 8)
        self.assertEqual(unblend_padding, 0)
        lama_cls.assert_called_once_with()
        e2_cls.assert_called_once()
        propainter_cls.assert_called_once_with()
        diffueraser_cls.assert_called_once_with()
        unblend_cls.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
