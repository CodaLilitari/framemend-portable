import re
import tempfile
import unittest
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from scripts.portable.create_archive import main as create_archive_main


class PortableScriptTests(unittest.TestCase):
    def test_launcher_is_location_safe_and_private(self):
        repository_root = Path(__file__).resolve().parent.parent
        batch_launcher = (repository_root / "run.bat").read_text(encoding="utf-8")
        powershell_launcher = (
            repository_root / "scripts" / "portable" / "launch_windows.ps1"
        ).read_text(encoding="utf-8")

        self.assertIn("%~dp0", batch_launcher)
        self.assertIn("SORAWM_DATA_DIR", powershell_launcher)
        self.assertIn("SORAWM_MODEL_DIR", powershell_launcher)
        self.assertIn("YOLO_CONFIG_DIR", powershell_launcher)
        self.assertIn("CUDA_CACHE_PATH", powershell_launcher)
        self.assertIn("127.0.0.1", powershell_launcher)

    def test_portable_builder_includes_every_localized_readme(self):
        repository_root = Path(__file__).resolve().parent.parent
        builder = (
            repository_root
            / "scripts"
            / "portable"
            / "build_windows_portable.ps1"
        ).read_text(encoding="utf-8")

        for readme in (
            "README.md",
            "README-ru.md",
            "README-uk.md",
            "README-de.md",
            "README-cho.md",
            "README-zh.md",
        ):
            self.assertIn(f'"{readme}"', builder)

        self.assertIn('"CHANGELOG.md"', builder)
        self.assertIn('"one-click-portable.md"', builder)
        self.assertIn('$licenseSource = Join-Path $sourceRoot "licenses"', builder)
        self.assertIn('"licenses\\Apache-2.0.txt"', builder)
        self.assertIn("Safeguarded existing portable user_data", builder)
        self.assertIn("Restored existing portable user_data", builder)
        self.assertIn("includes_models = $includesModels", builder)
        self.assertIn('Where-Object { $_.Name -eq "__pycache__" }', builder)
        self.assertIn('Where-Object { $_.Extension -in @(".pyc", ".pyo") }', builder)

    def test_portable_builder_defaults_to_a_first_run_starter(self):
        repository_root = Path(__file__).resolve().parent.parent
        builder = (
            repository_root
            / "scripts"
            / "portable"
            / "build_windows_portable.ps1"
        ).read_text(encoding="utf-8")

        self.assertIn("[switch]$FullOffline", builder)
        self.assertIn('package_flavor = $(if ($FullOffline)', builder)
        self.assertIn("first_run_bootstrap = -not $FullOffline", builder)
        self.assertIn("runtime_included = [bool]$FullOffline", builder)
        self.assertIn("if ($FullOffline) {", builder)
        self.assertIn("Compress-Archive", builder)
        self.assertIn(
            "-IncludeModels is retained as a compatibility alias for -FullOffline",
            builder,
        )

    def test_zip64_builder_uses_one_top_level_folder(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            source = temp_path / "Portable App"
            source.mkdir()
            (source / "run.bat").write_text("@echo off\n", encoding="utf-8")
            nested = source / "scripts"
            nested.mkdir()
            (nested / "check.txt").write_text("ok\n", encoding="utf-8")
            cache = nested / "__pycache__"
            cache.mkdir()
            (cache / "local.cpython-312.pyc").write_bytes(b"local-build-path")
            (nested / "legacy.pyo").write_bytes(b"legacy-bytecode")
            licenses = source / "licenses"
            licenses.mkdir()
            (licenses / "upstream.txt").write_text(
                "upstream terms\n",
                encoding="utf-8",
            )
            archive = temp_path / "portable.zip"

            import sys
            from unittest.mock import patch

            with patch.object(
                sys,
                "argv",
                ["create_archive.py", str(source), str(archive)],
            ):
                self.assertEqual(create_archive_main(), 0)

            with ZipFile(archive) as zip_file:
                self.assertEqual(
                    sorted(zip_file.namelist()),
                    [
                        "Portable App/licenses/upstream.txt",
                        "Portable App/run.bat",
                        "Portable App/scripts/check.txt",
                    ],
                )

    def test_native_binaries_are_compressed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            source = temp_path / "Portable App"
            source.mkdir()
            (source / "runtime.dll").write_bytes(b"portable-runtime" * 4096)
            archive = temp_path / "portable.zip"

            import sys
            from unittest.mock import patch

            with patch.object(
                sys,
                "argv",
                ["create_archive.py", str(source), str(archive)],
            ):
                self.assertEqual(create_archive_main(), 0)

            with ZipFile(archive) as zip_file:
                info = zip_file.getinfo("Portable App/runtime.dll")
                self.assertEqual(info.compress_type, ZIP_DEFLATED)
                self.assertLess(info.compress_size, info.file_size)

    def test_bootstrap_uses_hash_lock_pinned_ffmpeg_and_app_local_runtime(self):
        repository_root = Path(__file__).resolve().parent.parent
        bootstrap = (
            repository_root / "scripts" / "portable" / "bootstrap_windows.ps1"
        ).read_text(encoding="utf-8")

        self.assertIn("$runtimeSchema = 6", bootstrap)
        self.assertIn("--require-hashes", bootstrap)
        self.assertIn("$setuptoolsVersion = \"81.0.0\"", bootstrap)
        self.assertIn(
            "$setuptoolsSha256 = "
            '"fdd925d5c5d9f62e4b74b30d6dd7828ce236fd6ed998a08d81de62ce5a6310d6"',
            bootstrap,
        )
        self.assertIn(
            '"--no-binary=antlr4-python3-runtime"',
            bootstrap,
        )
        self.assertIn('"--no-build-isolation"', bootstrap)
        self.assertIn(
            '"-m", "zipfile", "-e", $setuptoolsWheel, $sitePackages',
            bootstrap,
        )
        self.assertIn("autobuild-2026-07-26-13-28", bootstrap)
        self.assertIn("Install-AppLocalRuntime", bootstrap)
        self.assertIn("Set-EmbeddedPythonPath", bootstrap)
        self.assertIn("-IncludeApplicationRoot", bootstrap)
        self.assertNotIn("releases/latest", bootstrap)

        preflight = (
            repository_root / "scripts" / "portable" / "preflight.py"
        ).read_text(encoding="utf-8")
        self.assertIn("validate_translations", preflight)

    def test_seedvr2_worker_and_module_are_included_by_the_portable_builder(self):
        repository_root = Path(__file__).resolve().parent.parent
        builder = (
            repository_root
            / "scripts"
            / "portable"
            / "build_windows_portable.ps1"
        ).read_text(encoding="utf-8")

        self.assertTrue((repository_root / "sorawm" / "seedvr2.py").is_file())
        self.assertTrue(
            (
                repository_root
                / "scripts"
                / "portable"
                / "seedvr2_worker.py"
            ).is_file()
        )
        self.assertIn(
            'Get-ChildItem -LiteralPath (Join-Path $sourceRoot "sorawm") -File',
            builder,
        )
        self.assertIn(
            '-LiteralPath (Join-Path $sourceRoot "scripts\\portable")',
            builder,
        )
        self.assertIn("build_schema = 3", builder)

    def test_seedvr2_dependency_pins_are_direct_hashed_and_preflighted(self):
        repository_root = Path(__file__).resolve().parent.parent
        direct = (
            repository_root / "requirements-portable-windows.in"
        ).read_text(encoding="utf-8")
        locked = (
            repository_root / "requirements-portable-windows.txt"
        ).read_text(encoding="utf-8")
        preflight = (
            repository_root / "scripts" / "portable" / "preflight.py"
        ).read_text(encoding="utf-8")

        for package, version, import_name in (
            ("omegaconf", "2.3.1", "omegaconf"),
            (
                "rotary-embedding-torch",
                "0.9.1",
                "rotary_embedding_torch",
            ),
            ("gguf", "0.19.0", "gguf"),
        ):
            with self.subTest(package=package):
                self.assertRegex(
                    direct,
                    rf"(?m)^{re.escape(package)}=={re.escape(version)}$",
                )
                lock_lines = locked.splitlines()
                package_index = next(
                    index
                    for index, line in enumerate(lock_lines)
                    if line.startswith(f"{package}=={version} ")
                )
                self.assertTrue(lock_lines[package_index].endswith("\\"))
                hash_lines = []
                for line in lock_lines[package_index + 1 :]:
                    if line.startswith("    #"):
                        break
                    hash_lines.append(line)
                self.assertTrue(
                    any(
                        re.fullmatch(
                            r"    --hash=sha256:[0-9a-f]{64}( \\)?",
                            line,
                        )
                        for line in hash_lines
                    )
                )
                self.assertIn(f'"{import_name}"', preflight)


if __name__ == "__main__":
    unittest.main()
