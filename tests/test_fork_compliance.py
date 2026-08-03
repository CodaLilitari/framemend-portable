"""Regression checks for upstream attribution and Apache-2.0 redistribution."""

from __future__ import annotations

import hashlib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM_URL = "https://github.com/linkedlist771/SoraWatermarkCleaner"
UPSTREAM_LICENSE_SHA256 = (
    "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"
)
E2FGVI_LICENSE_PATH = ROOT / "licenses" / "E2FGVI-CC-BY-NC-4.0.md"
E2FGVI_LICENSE_URL = (
    "https://github.com/MCG-NKU/E2FGVI/blob/"
    "709cbe319edc21b8a365a28e14cba595a93d62cf/LICENSE"
)
E2FGVI_LICENSE_SHA256 = (
    "14a453bf4b3d9c39719c93a36e8f341e281b30660e0982cfaf4768915a0e8358"
)

# These paths existed in the upstream portable-fix baseline and have been
# modified by this fork. Apache-2.0 section 4(b) requires each modified file to
# carry a prominent change notice.
MODIFIED_UPSTREAM_FILES = (
    ".gitignore",
    "README-zh.md",
    "README.md",
    "app.py",
    "example.py",
    "gradio_app.py",
    "one-click-portable.md",
    "pyproject.toml",
    "run.bat",
    "sorawm/configs.py",
    "sorawm/core.py",
    "sorawm/iopaint/__init__.py",
    "sorawm/iopaint/model/lama.py",
    "sorawm/utils/devices_utils.py",
    "sorawm/utils/download_utils.py",
    "sorawm/utils/ffmpeg_utils.py",
    "sorawm/utils/imputation_utils.py",
    "sorawm/utils/video_utils.py",
    "sorawm/watermark_cleaner.py",
    "sorawm/watermark_detector.py",
    "uv.lock",
)

MAINTAINED_READMES = (
    "README.md",
    "README-ru.md",
    "README-uk.md",
    "README-de.md",
    "README-cho.md",
    "README-zh.md",
)


def canonical_lf_bytes(path: Path) -> bytes:
    return path.read_bytes().replace(b"\r\n", b"\n")


class ForkComplianceTests(unittest.TestCase):
    def test_root_license_is_the_unmodified_upstream_apache_license(self):
        license_bytes = canonical_lf_bytes(ROOT / "LICENSE")

        self.assertEqual(
            hashlib.sha256(license_bytes).hexdigest(),
            UPSTREAM_LICENSE_SHA256,
        )
        self.assertIn(b"Apache License", license_bytes)
        self.assertIn(b"Version 2.0, January 2004", license_bytes)

    def test_e2fgvi_complete_license_matches_the_pinned_upstream_text(self):
        license_bytes = canonical_lf_bytes(E2FGVI_LICENSE_PATH)

        self.assertEqual(
            hashlib.sha256(license_bytes).hexdigest(),
            E2FGVI_LICENSE_SHA256,
        )
        self.assertIn(
            b"Creative Commons Attribution-NonCommercial 4.0 "
            b"International Public License",
            license_bytes,
        )
        self.assertIn(b"NonCommercial purposes only", license_bytes)
        self.assertIn(b"Copyright (c) 2022 MCG-NKU", license_bytes)

    def test_every_modified_upstream_file_has_a_prominent_notice(self):
        missing: list[str] = []
        for relative_path in MODIFIED_UPSTREAM_FILES:
            path = ROOT / relative_path
            opening = "\n".join(
                path.read_text(encoding="utf-8-sig").splitlines()[:12]
            )
            names_upstream = "linkedlist771/SoraWatermarkCleaner" in opening
            identifies_modification = (
                "Modified from " in opening
                or "Modification notice:" in opening
                or "修改声明" in opening
            )
            if not names_upstream or not identifies_modification:
                missing.append(relative_path)

        self.assertEqual(
            missing,
            [],
            "Missing prominent upstream modification notice: "
            + ", ".join(missing),
        )

    def test_all_maintained_readmes_retain_upstream_citation(self):
        missing: list[str] = []
        for relative_path in MAINTAINED_READMES:
            contents = (ROOT / relative_path).read_text(encoding="utf-8")
            required = (
                "linkedlist771",
                "SoraWatermarkCleaner",
                UPSTREAM_URL,
                "@misc{sorawatermarkcleaner2025",
            )
            if any(value not in contents for value in required):
                missing.append(relative_path)

        self.assertEqual(
            missing,
            [],
            "Missing original-project citation: " + ", ".join(missing),
        )

    def test_third_party_notices_identify_the_independent_fork(self):
        notices = (ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")

        self.assertIn(UPSTREAM_URL, notices)
        self.assertIn("Apache-2.0", notices)
        self.assertIn("independent", notices.casefold())
        self.assertIn("not affiliated with or endorsed", notices.casefold())
        self.assertIn("licenses/E2FGVI-CC-BY-NC-4.0.md", notices)
        self.assertIn(E2FGVI_LICENSE_URL, notices)


if __name__ == "__main__":
    unittest.main()
