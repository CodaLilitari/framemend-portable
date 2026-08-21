"""Keep current runtime documentation bound to the portable lock."""

from __future__ import annotations

import hashlib
import json
import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "requirements-portable-windows.txt"
COMPONENTS = ROOT / "THIRD_PARTY_COMPONENTS.json"

MAINTAINED_READMES = (
    "README.md",
    "README-ru.md",
    "README-uk.md",
    "README-de.md",
    "README-cho.md",
    "README-zh.md",
)

CURRENT_RUNTIME_DOCS = (
    *MAINTAINED_READMES,
    "one-click-portable.md",
    "docs/windows-quick-start.md",
    "docs/developer-guide.md",
    "THIRD_PARTY_NOTICES.md",
)

CURRENT_VERSION = "0.1.0-rc.14"
CURRENT_PACKAGE_VERSION = "0.1.0rc14"
CURRENT_TAG = "windows-cuda-v0.1.0-rc.14"
CURRENT_ARCHIVE_ROOT = "FrameMend"
CURRENT_ARCHIVE_NAME = "FrameMend-Portable-Windows-CUDA-v0.1.0-rc.14.zip"
CURRENT_IDENTITY_DOCS = (
    *MAINTAINED_READMES,
    "one-click-portable.md",
    "docs/windows-quick-start.md",
    "docs/windows-user-guide.md",
    "docs/release-documentation-checklist.md",
    "docs/release-notes/windows-cuda-v0.1.0-rc.14.md",
)


def _component(component_id: str) -> dict[str, object]:
    payload = json.loads(COMPONENTS.read_text(encoding="utf-8"))
    return next(
        entry
        for entry in payload["components"]
        if entry["id"] == component_id
    )


class DependencyDocumentationTests(unittest.TestCase):
    def test_portable_lock_manifest_identity_and_count_are_current(self):
        lock_bytes = LOCK.read_bytes()
        locked_count = len(
            re.findall(
                rb"(?m)^[A-Za-z0-9][A-Za-z0-9_.-]*==",
                lock_bytes,
            )
        )
        component = _component("portable-python-lock")
        artifact = component["artifacts"][0]

        self.assertEqual(locked_count, 91)
        self.assertEqual(artifact["size_bytes"], len(lock_bytes))
        self.assertEqual(
            artifact["sha256"],
            hashlib.sha256(lock_bytes).hexdigest(),
        )
        self.assertIn(
            f"pins {locked_count} distributions",
            component["warning"],
        )
        notices = (ROOT / "THIRD_PARTY_NOTICES.md").read_text(
            encoding="utf-8"
        )
        self.assertIn(
            f"hash lock currently pins {locked_count} distributions",
            notices,
        )

    def test_cpython_component_matches_portable_bootstrap(self):
        component = _component("cpython-embed")
        artifact = component["artifacts"][0]

        self.assertEqual(component["version_or_revision"], "3.13.15")
        self.assertEqual(
            artifact,
            {
                "name": "python-3.13.15-embed-amd64.zip",
                "source_url": (
                    "https://www.python.org/ftp/python/3.13.15/"
                    "python-3.13.15-embed-amd64.zip"
                ),
                "size_bytes": 11009825,
                "sha256": (
                    "d1f04d990aee1253d8569e8e5104e30f"
                    "a9f5fa830899f14843448872d936a2cf"
                ),
            },
        )
        bootstrap = (
            ROOT / "scripts" / "portable" / "bootstrap_windows.ps1"
        ).read_text(encoding="utf-8")
        for value in (
            'pythonVersion = "3.13.15"',
            artifact["name"],
            artifact["sha256"],
        ):
            self.assertIn(value, bootstrap)

    def test_pip_bootstrap_component_matches_verified_download_contract(self):
        component = _component("pip-bootstrap-wheel")
        artifact = component["artifacts"][0]

        self.assertEqual(component["version_or_revision"], "26.2.1")
        self.assertEqual(component["license"]["expression"], "MIT")
        self.assertEqual(
            component["redistribution"],
            "not-redistributed-by-starter-local-bootstrap-only",
        )
        self.assertEqual(
            artifact,
            {
                "name": "pip-26.2.1-py3-none-any.whl",
                "source_url": (
                    "https://files.pythonhosted.org/packages/f3/6e/"
                    "1736e5b4ae2b778ef2f81c47d797de9f891d4d8acb047a24ca37a60294dd/"
                    "pip-26.2.1-py3-none-any.whl"
                ),
                "size_bytes": 1816632,
                "sha256": (
                    "71138adf1f4ca900cdb7d289c21b7494"
                    "329f2332b6d85f0e1c42108c0384ed3e"
                ),
            },
        )
        bootstrap = (
            ROOT / "scripts" / "portable" / "bootstrap_windows.ps1"
        ).read_text(encoding="utf-8")
        for value in (
            'pipVersion = "26.2.1"',
            artifact["name"],
            artifact["source_url"].rsplit("/", 1)[0],
            str(artifact["size_bytes"]),
            artifact["sha256"],
            "-ExpectedSize $pipSize",
        ):
            self.assertIn(value, bootstrap)

    def test_python_license_metadata_boundaries_are_recorded(self):
        notices = (ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
        normalized_notices = " ".join(notices.split())
        torch_expression = (
            "Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause "
            "AND BSD-3-Clause AND BSL-1.0 AND MIT"
        )
        for value in (
            "PyTorch **2.13.0+cu130**",
            "https://github.com/pytorch/pytorch",
            f"`METADATA` declares `License-Expression: {torch_expression}`",
            "TorchVision **0.28.0+cu130**",
            "https://github.com/pytorch/vision",
            "`METADATA` declares `License: BSD`",
            "not one blanket license",
        ):
            self.assertIn(value, normalized_notices)

        thop = _component("ultralytics-thop")
        self.assertEqual(thop["version_or_revision"], "2.1.6")
        self.assertEqual(
            thop["source_url"],
            "https://github.com/ultralytics/thop",
        )
        self.assertEqual(thop["license"]["expression"], "AGPL-3.0-only")
        self.assertEqual(thop["audit_status"], "unverified")
        self.assertEqual(thop["acceptance"], ["unresolved-license"])
        for value in (
            "`ultralytics-thop` **2.1.6**",
            "https://github.com/ultralytics/thop",
            "AGPL-3.0",
            "remains **unresolved**",
        ):
            self.assertIn(value, normalized_notices)

    def test_ffmpeg_component_matches_retained_bootstrap_asset(self):
        component = _component("ffmpeg-btbn")
        artifact = component["artifacts"][0]
        expected_name = (
            "ffmpeg-n8.1.2-34-g9b6c8969e0-win64-gpl-8.1.zip"
        )

        self.assertEqual(
            component["version_or_revision"],
            (
                "n8.1.2-34-g9b6c8969e0-20260731 "
                "autobuild-2026-07-31-14-10"
            ),
        )
        self.assertEqual(
            artifact,
            {
                "name": expected_name,
                "source_url": (
                    "https://github.com/BtbN/FFmpeg-Builds/releases/download/"
                    "autobuild-2026-07-31-14-10/"
                    + expected_name
                ),
                "size_bytes": 167405723,
                "sha256": (
                    "cc4156d51387566ea8ba653fc3a04897"
                    "bdf812fddf652428d9030bbf7ae24835"
                ),
            },
        )
        bootstrap = (
            ROOT / "scripts" / "portable" / "bootstrap_windows.ps1"
        ).read_text(encoding="utf-8")
        for value in (
            expected_name,
            "autobuild-2026-07-31-14-10",
            str(artifact["size_bytes"]),
            artifact["sha256"],
        ):
            self.assertIn(value, bootstrap)

        for relative_path in CURRENT_RUNTIME_DOCS:
            with self.subTest(relative_path=relative_path):
                text = (ROOT / relative_path).read_text(encoding="utf-8")
                self.assertIn("n8.1.2-34-g9b6c8969e0", text)

    def test_current_runtime_guides_identify_the_refreshed_baseline(self):
        for relative_path in CURRENT_RUNTIME_DOCS:
            with self.subTest(relative_path=relative_path):
                text = (ROOT / relative_path).read_text(encoding="utf-8")
                normalized = " ".join(text.split())
                self.assertIn("3.13.15", normalized)
                self.assertIn("2.13.0+cu130", normalized)
                self.assertIn("0.28.0+cu130", normalized)
                self.assertIn("pip 26.2.1", normalized)
                self.assertIn("Gradio 6.25.0", normalized)

    def test_localized_diffueraser_status_matches_bounded_cuda_evidence(self):
        localized_evidence = {
            "README.md": ("Pixels outside the mask matched exactly", "not representative"),
            "README-ru.md": ("Пиксели вне маски совпали точно", "а не показательная"),
            "README-uk.md": ("Пікселі поза маскою збіглися точно", "а не показова"),
            "README-de.md": ("Pixel außerhalb der Maske stimmten exakt", "keine repräsentative"),
            "README-cho.md": ("Mask im outside pixel moma yʋt exact match", "validation kiyo"),
            "README-zh.md": ("遮罩外像素完全一致", "不是对真实视频"),
        }
        obsolete_claims = (
            "not GPU-output validated",
            "CUDA output render has **not** been validated",
            "CUDA-Ausgabe auf diesem Rechner nicht validiert",
            "本机尚未实际验证 DiffuEraser 的 CUDA 输出渲染",
            "actual DiffuEraser CUDA output render **ik ʋlhpiso kiyo**",
        )

        for relative_path, localized in localized_evidence.items():
            with self.subTest(relative_path=relative_path):
                text = (ROOT / relative_path).read_text(encoding="utf-8")
                section = re.search(
                    r"(?ms)^### DiffuEraser.*?(?=^## )",
                    text,
                )
                table_row = next(
                    line
                    for line in text.splitlines()
                    if line.startswith("| **DiffuEraser")
                )

                self.assertIsNotNone(section)
                section_text = " ".join(section.group(0).split())
                for value in (
                    "RTX 5070 Ti",
                    "264×264",
                    "PCM",
                    "E2FGVI-HQ",
                    "ProPainter",
                    *localized,
                ):
                    self.assertIn(value, section_text)
                self.assertRegex(
                    section_text,
                    r"5(?:[ ., ])716(?:[ ., ])349(?:[ ., ])440/"
                    r"5(?:[ ., ])989(?:[ ., ])466(?:[ ., ])112",
                )
                self.assertIn("22×264×264", table_row)
                self.assertIn("RTX 5070 Ti", table_row)
                for obsolete in obsolete_claims:
                    self.assertNotIn(obsolete, text)

    def test_localized_nvidia_requirement_uses_exact_portable_python(self):
        translations = (ROOT / "framemend" / "web_i18n.py").read_text(
            encoding="utf-8"
        )
        self.assertEqual(
            translations.count("CPython 3.13.15"),
            5,
        )
        self.assertNotIn("portable CPython 3.13,", translations)

    def test_rc13_changelog_records_runtime_boundary(self):
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertLess(
            changelog.index("## v0.1.0-rc.13 — 2026-08-21"),
            changelog.index("## v0.1.0-rc.12"),
        )
        rc13 = changelog.split("## v0.1.0-rc.12", 1)[0]
        for value in (
            "CPython 3.13.15",
            "pip 26.2.1",
            "Gradio 6.25.0",
            "PyTorch 2.13.0",
            "TorchVision 0.28.0",
            "CUDA 13.0",
            "Gradio upload-cache hash seed",
        ):
            self.assertIn(value, rc13)

        project = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))
        lock = tomllib.loads((ROOT / "uv.lock").read_text("utf-8"))
        framemend_lock = next(
            package
            for package in lock["package"]
            if package["name"] == "framemend-portable"
        )
        builder = (ROOT / "scripts" / "portable" / "build_windows_portable.ps1").read_text(
            encoding="utf-8"
        )
        notes = (
            ROOT / "docs" / "release-notes" / f"{CURRENT_TAG}.md"
        ).read_text(encoding="utf-8")
        current_docs = [
            (ROOT / relative_path).read_text(encoding="utf-8")
            for relative_path in CURRENT_IDENTITY_DOCS
        ]

        self.assertEqual(project["project"]["version"], CURRENT_PACKAGE_VERSION)
        self.assertEqual(framemend_lock["version"], CURRENT_PACKAGE_VERSION)
        self.assertIn(
            f'__version__ = "{CURRENT_VERSION}"',
            (ROOT / "framemend" / "__init__.py").read_text(encoding="utf-8"),
        )
        self.assertIn(
            f"FrameMend Portable {CURRENT_VERSION}",
            (ROOT / "framemend" / "cli.py").read_text(encoding="utf-8"),
        )
        self.assertIn(
            f"FrameMend Portable {CURRENT_VERSION}",
            (
                ROOT / "scripts" / "portable" / "launch_cli_windows.ps1"
            ).read_text(encoding="utf-8"),
        )
        self.assertIn(f'$applicationVersion = "{CURRENT_VERSION}"', builder)
        self.assertIn(f'$releaseTag = "{CURRENT_TAG}"', builder)
        self.assertIn(CURRENT_ARCHIVE_ROOT, builder)
        self.assertIn(
            '"docs\\release-notes\\windows-cuda-v0.1.0-rc.14.md"',
            builder,
        )
        self.assertTrue(all(CURRENT_VERSION in text for text in current_docs))
        self.assertTrue(all(CURRENT_TAG in text for text in current_docs))
        self.assertTrue(all(CURRENT_ARCHIVE_NAME in text for text in current_docs))
        self.assertTrue(all(r"C:\FrameMend" in text for text in current_docs))
        self.assertTrue(
            all(
                rf"C:\FrameMend-Portable-Windows-CUDA-v{CURRENT_VERSION}"
                not in text
                for text in current_docs
            )
        )
        self.assertIn(
            "does not by itself establish that the tag or assets are currently available",
            " ".join(notes.split()),
        )
        self.assertIn("fixed `FrameMend` archive root", notes)
        self.assertIn("Windows PowerShell 5.1", notes)
        self.assertIn("manual upgrade boundary", notes)
        self.assertIn("91 distributions", notes)


if __name__ == "__main__":
    unittest.main()
