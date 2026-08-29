"""Regression checks for upstream attribution and Apache-2.0 redistribution."""

from __future__ import annotations

import hashlib
import subprocess
import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINNED_FORK_BASE = "de906cdbab0beb0413ee1d4eaa6f44c3dca98a31"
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

MAINTAINED_READMES = (
    "README.md",
    "README-ru.md",
    "README-uk.md",
    "README-de.md",
    "README-cho.md",
    "README-zh.md",
    "README-zh-Hant.md",
    "README-ja.md",
    "README-ko.md",
    "README-th.md",
    "README-es-419.md",
    "README-pt-BR.md",
    "README-fr.md",
    "README-vi.md",
)

# These project-machine metadata formats cannot carry a human-readable
# modification banner without changing or invalidating their consumers.  They
# remain covered by the diff-derived audit below, but their fork notice lives
# in the maintained README/changelog instead of inside the generated/semantic
# payload itself.
NOTICE_CONSTRAINED_METADATA = frozenset(
    {
        ".python-version",
        "uv.lock",
    }
)


def canonical_lf_bytes(path: Path) -> bytes:
    return path.read_bytes().replace(b"\r\n", b"\n")


def _git_bytes(*arguments: str) -> bytes:
    completed = subprocess.run(
        ["git", *arguments],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
    return completed.stdout


def modified_upstream_text_files() -> tuple[str, ...]:
    """Derive retained modified files from the pinned upstream fork base.

    A current ``framemend/...`` path maps to ``sorawm/...`` when that path
    existed at the pinned base. Deleted upstream files need no in-file notice,
    while new FrameMend-only files are not mislabeled as upstream changes.
    """

    base_paths = {
        value.decode("utf-8")
        for value in _git_bytes(
            "ls-tree",
            "-r",
            "--name-only",
            "-z",
            PINNED_FORK_BASE,
        ).split(b"\0")
        if value
    }
    current_paths = {
        value.decode("utf-8")
        for value in _git_bytes(
            "ls-files",
            "-co",
            "--exclude-standard",
            "-z",
        ).split(b"\0")
        if value
    }
    modified: list[str] = []
    for relative_path in sorted(current_paths):
        path = ROOT / relative_path
        if not path.is_file():
            continue
        base_path = relative_path
        if relative_path.startswith("framemend/"):
            renamed_base = "sorawm/" + relative_path.removeprefix(
                "framemend/"
            )
            if renamed_base in base_paths:
                base_path = renamed_base
        if base_path not in base_paths:
            continue
        try:
            current_text = path.read_text(encoding="utf-8-sig")
            base_text = _git_bytes(
                "show",
                f"{PINNED_FORK_BASE}:{base_path}",
            ).decode("utf-8-sig")
        except UnicodeDecodeError:
            continue
        if current_text.replace("\r\n", "\n") != base_text.replace(
            "\r\n",
            "\n",
        ):
            modified.append(relative_path)
    return tuple(modified)


class ForkComplianceTests(unittest.TestCase):
    def test_pinned_fork_base_is_available_and_ancestral(self):
        _git_bytes("cat-file", "-e", f"{PINNED_FORK_BASE}^{{commit}}")
        completed = subprocess.run(
            ["git", "merge-base", "--is-ancestor", PINNED_FORK_BASE, "HEAD"],
            cwd=ROOT,
            check=False,
            capture_output=True,
        )
        self.assertEqual(
            completed.returncode,
            0,
            "Pinned fork base is not an ancestor of HEAD",
        )

    def test_framemend_import_succeeds_and_sorawm_import_fails(self):
        script = (
            "import sys\n"
            f"sys.path.insert(0, {str(ROOT)!r})\n"
            "import framemend\n"
            "try:\n"
            "    import sorawm\n"
            "except ModuleNotFoundError as exc:\n"
            "    assert exc.name == 'sorawm'\n"
            "else:\n"
            "    raise AssertionError('legacy sorawm package still imports')\n"
        )
        completed = subprocess.run(
            [sys.executable, "-I", "-c", script],
            cwd=ROOT,
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            completed.returncode,
            0,
            completed.stdout + completed.stderr,
        )

    def test_active_runtime_has_no_obsolete_namespace_or_staging_prefix(self):
        active_paths = [
            *(ROOT / "framemend").rglob("*.py"),
            *(ROOT / "scripts").rglob("*.py"),
            *(ROOT / "scripts").rglob("*.ps1"),
            ROOT / "gradio_app.py",
            ROOT / "run.bat",
            ROOT / "framemend-cli.bat",
            ROOT / "pyproject.toml",
        ]
        forbidden = ("sorawm", "SoraWM", "SORAWM", ".swc-")
        violations: list[str] = []
        for path in active_paths:
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8-sig")
            for token in forbidden:
                if token in text:
                    violations.append(
                        f"{path.relative_to(ROOT).as_posix()}: {token}"
                    )
        self.assertEqual(
            violations,
            [],
            "Obsolete active namespace identifiers remain: "
            + ", ".join(violations),
        )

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
        modified_files = modified_upstream_text_files()
        self.assertTrue(modified_files)
        for relative_path in modified_files:
            if relative_path in NOTICE_CONSTRAINED_METADATA:
                continue
            path = ROOT / relative_path
            opening = "\n".join(
                path.read_text(encoding="utf-8-sig").splitlines()[:24]
            )
            names_upstream = "linkedlist771/SoraWatermarkCleaner" in opening
            identifies_modification = (
                "modified from " in opening.casefold()
                or "modification notice:" in opening.casefold()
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

    def test_notice_constrained_metadata_exceptions_are_diff_derived(self):
        modified_files = set(modified_upstream_text_files())

        self.assertLessEqual(
            NOTICE_CONSTRAINED_METADATA,
            modified_files,
            "A notice exception no longer corresponds to a modified "
            "upstream-origin file",
        )
        self.assertEqual(
            (ROOT / ".python-version").read_text(encoding="utf-8").strip(),
            "3.13.15",
        )
        self.assertTrue(
            (ROOT / "uv.lock").read_text(encoding="utf-8").startswith(
                'version = 1\n'
            )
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

    def test_readmes_credit_andrei_and_coda_without_package_identity(self):
        missing: list[str] = []
        for relative_path in MAINTAINED_READMES:
            contents = (ROOT / relative_path).read_text(encoding="utf-8")
            required = (
                "Andrei Pemberton",
                "Coda Lilitari",
                "https://github.com/andreipemberton",
            )
            if any(value not in contents for value in required):
                missing.append(relative_path)

        self.assertEqual(
            missing,
            [],
            "Missing Andrei/Coda Lilitari collaboration credit: "
            + ", ".join(missing),
        )

        project_text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        project = tomllib.loads(project_text)["project"]
        self.assertNotIn("Coda Lilitari", project_text)
        self.assertEqual(
            project["authors"],
            [
                {
                    "name": "Andrei Pemberton",
                    "email": (
                        "309512030+andreipemberton@users.noreply.github.com"
                    ),
                }
            ],
        )
        self.assertEqual(project["maintainers"], project["authors"])
        self.assertNotIn(
            "lilitari" + "@users.noreply.github.com",
            (ROOT / "pyproject.toml").read_text(encoding="utf-8"),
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
