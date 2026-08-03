from __future__ import annotations

import string
import unittest

from framemend.web_i18n import TRANSLATIONS, tr, validate_translations

MAINTAINED_LOCALES = ("en", "ru", "uk", "de", "cho")

INDEPENDENT_NVIDIA_KEYS = (
    "nvidia_denoise_enabled_label",
    "nvidia_denoise_enabled_info",
    "nvidia_denoise_strength_label",
    "nvidia_denoise_strength_info",
    "nvidia_deblur_enabled_label",
    "nvidia_deblur_enabled_info",
    "nvidia_deblur_strength_label",
    "nvidia_deblur_strength_info",
    "nvidia_cleanup_chain_warning",
    "nvidia_upscale_label",
    "nvidia_upscale_info",
    "nvidia_codec_label",
    "nvidia_codec_info",
)

COMPLIANCE_KEYS = (
    "technical_license_warning",
    "unresolved_license_accept_label",
    "unresolved_license_accept_info",
)

RECOVERY_DETAIL_KEYS = (
    "recovery_setting_on",
    "recovery_setting_off",
    "recovery_settings_summary",
    "recovery_requirements_summary",
    "recovery_requirement_noncommercial",
    "recovery_requirement_nvidia",
    "recovery_requirement_unresolved",
    "recovery_requirements_none",
    "recovery_details_failed",
)

PIPELINE_FIELDS = {
    "pipeline_complete": {"outputs"},
    "pipeline_partial": {"outputs", "failed", "details"},
    "pipeline_cancelled": {"outputs"},
    "pipeline_setup_failed": {"error"},
}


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

    def test_license_warning_and_acknowledgement_are_localized(self):
        for locale in MAINTAINED_LOCALES:
            with self.subTest(locale=locale):
                translations = TRANSLATIONS[locale]
                for key in COMPLIANCE_KEYS:
                    self.assertIn(key, translations)
                    self.assertGreater(len(translations[key].strip()), 20)
                    if locale != "en":
                        self.assertNotEqual(
                            translations[key],
                            TRANSLATIONS["en"][key],
                        )

        english_warning = tr("en", "technical_license_warning").lower()
        self.assertIn("not legal advice", english_warning)
        self.assertIn("unresolved", english_warning)
        self.assertIn("does not grant permission", english_warning)
        self.assertIn(
            "not permission",
            tr("en", "unresolved_license_accept_info").lower(),
        )

    def test_pipeline_status_placeholders_are_stable_in_every_locale(self):
        for locale in MAINTAINED_LOCALES:
            for key, required_fields in PIPELINE_FIELDS.items():
                with self.subTest(locale=locale, key=key):
                    self.assertEqual(
                        _fields(TRANSLATIONS[locale][key]),
                        required_fields,
                    )

    def test_recovery_settings_and_gate_requirements_are_localized(self):
        for locale in MAINTAINED_LOCALES:
            with self.subTest(locale=locale):
                translations = TRANSLATIONS[locale]
                for key in RECOVERY_DETAIL_KEYS:
                    self.assertIn(key, translations)
                    self.assertGreaterEqual(len(translations[key].strip()), 2)
                self.assertEqual(
                    _fields(translations["recovery_settings_summary"]),
                    {
                        "pending",
                        "total",
                        "watermark",
                        "cleaner",
                        "output_quality",
                        "mask",
                        "denoise",
                        "deblur",
                        "upscale",
                        "upscale_quality",
                        "codec",
                    },
                )
                self.assertEqual(
                    _fields(translations["recovery_requirements_summary"]),
                    {"requirements"},
                )
                self.assertEqual(
                    _fields(translations["recovery_details_failed"]),
                    {"error"},
                )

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
