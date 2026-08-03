from __future__ import annotations

import string
import unittest

from sorawm.web_i18n import TRANSLATIONS, tr, validate_translations

MAINTAINED_LOCALES = ("en", "ru", "uk", "de", "cho")

INDEPENDENT_NVIDIA_KEYS = (
    "nvidia_cleanup_label",
    "nvidia_cleanup_info",
    "nvidia_strength_label",
    "nvidia_strength_info",
    "nvidia_upscale_label",
    "nvidia_upscale_info",
    "nvidia_codec_label",
    "nvidia_codec_info",
)


def _fields(template: str) -> set[str]:
    return {
        field_name
        for _, field_name, _, _ in string.Formatter().parse(template)
        if field_name
    }


class WebI18nTests(unittest.TestCase):
    def test_all_locales_have_identical_translation_keys(self):
        self.assertEqual(validate_translations(), {})

    def test_independent_nvidia_controls_are_explicitly_localized(self):
        for locale in MAINTAINED_LOCALES:
            with self.subTest(locale=locale):
                translations = TRANSLATIONS[locale]
                for key in INDEPENDENT_NVIDIA_KEYS:
                    self.assertIn(key, translations)
                    self.assertGreater(len(translations[key].strip()), 3)

    def test_native_cleanup_fallback_preserves_required_placeholders(self):
        required = {"name", "width", "height"}
        for locale in MAINTAINED_LOCALES:
            with self.subTest(locale=locale):
                template = TRANSLATIONS[locale][
                    "nvidia_upscale_omitted_native"
                ]
                self.assertEqual(_fields(template), required)
                rendered = tr(
                    locale,
                    "nvidia_upscale_omitted_native",
                    name="clip.mp4",
                    width=1920,
                    height=1080,
                )
                self.assertIn("clip.mp4", rendered)
                self.assertIn("1920", rendered)
                self.assertIn("1080", rendered)

    def test_no_processing_status_is_localized_and_keeps_device_placeholder(
        self,
    ):
        for locale in MAINTAINED_LOCALES:
            with self.subTest(locale=locale):
                template = TRANSLATIONS[locale]["runtime_no_processing"]
                self.assertEqual(_fields(template), {"device"})
                rendered = tr(
                    locale,
                    "runtime_no_processing",
                    device="cuda:0",
                )
                self.assertIn("cuda:0", rendered)

    def test_legacy_status_keys_describe_generic_nvidia_processing(self):
        generic_keys = (
            "phase_prepare_upscaler",
            "phase_upscale",
            "upscale_phase_start",
            "upscale_only_phase_start",
            "item_upscale_complete",
            "item_upscale_failed",
            "upscale_setup_failed",
            "batch_upscale_summary",
            "batch_upscale_failures",
            "upscale_mux_warning",
        )
        for locale in MAINTAINED_LOCALES:
            with self.subTest(locale=locale):
                for key in generic_keys:
                    self.assertIn("NVIDIA", TRANSLATIONS[locale][key])

        for key in generic_keys:
            self.assertNotIn("upscal", TRANSLATIONS["en"][key].lower())

    def test_framemend_remains_clearly_a_sora_watermark_remover(self):
        for locale in MAINTAINED_LOCALES:
            with self.subTest(locale=locale):
                header = tr(locale, "header")
                self.assertIn("FrameMend Portable", header)
                self.assertIn("Sora", header)

        self.assertIn("Sora watermark remover", tr("en", "header"))


if __name__ == "__main__":
    unittest.main()
