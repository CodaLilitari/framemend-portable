import hashlib
import re
import tempfile
import unittest
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from scripts.portable.create_archive import main as create_archive_main

E2FGVI_LICENSE_SHA256 = (
    "14a453bf4b3d9c39719c93a36e8f341e281b30660e0982cfaf4768915a0e8358"
)


def _write_release_stage_metadata(stage: Path) -> None:
    (stage / "PORTABLE_BUILD.json").write_text(
        '{"package_flavor":"starter","release_eligible":true}',
        encoding="utf-8",
    )
    for name in (
        "THIRD_PARTY_NOTICES.md",
        "THIRD_PARTY_COMPONENTS.json",
        "ASSET_PROVENANCE.json",
    ):
        (stage / name).write_text("{}\n", encoding="utf-8")


class PortableScriptTests(unittest.TestCase):
    def test_framemend_branding_preserves_fork_provenance(self):
        repository_root = Path(__file__).resolve().parent.parent
        builder = (
            repository_root
            / "scripts"
            / "portable"
            / "build_windows_portable.ps1"
        ).read_text(encoding="utf-8")
        launcher = (
            repository_root
            / "scripts"
            / "portable"
            / "launch_windows.ps1"
        ).read_text(encoding="utf-8")
        project = (repository_root / "pyproject.toml").read_text(
            encoding="utf-8"
        )
        model_downloads = (
            repository_root / "framemend" / "utils" / "download_utils.py"
        ).read_text(encoding="utf-8")

        self.assertIn(
            '$releaseStageName = "FrameMend-Portable-Windows-CUDA-v0.1.0-rc.10"',
            builder,
        )
        self.assertIn(
            "Starting FrameMend Portable - Sora watermark remover",
            launcher,
        )
        self.assertIn('name = "framemend-portable"', project)
        self.assertIn("FRAMEMEND_DATA_DIR", launcher)
        self.assertIn(
            "linkedlist771/SoraWatermarkCleaner",
            model_downloads,
        )

    def test_launcher_is_location_safe_and_private(self):
        repository_root = Path(__file__).resolve().parent.parent
        batch_launcher = (repository_root / "run.bat").read_text(encoding="utf-8")
        powershell_launcher = (
            repository_root / "scripts" / "portable" / "launch_windows.ps1"
        ).read_text(encoding="utf-8")

        self.assertIn("%~dp0", batch_launcher)
        self.assertIn("FRAMEMEND_DATA_DIR", powershell_launcher)
        self.assertIn("FRAMEMEND_MODEL_DIR", powershell_launcher)
        self.assertIn("YOLO_CONFIG_DIR", powershell_launcher)
        self.assertIn("CUDA_CACHE_PATH", powershell_launcher)
        self.assertIn("127.0.0.1", powershell_launcher)
        self.assertIn("app_entry.py", powershell_launcher)
        self.assertIn("-u -X faulthandler", powershell_launcher)
        self.assertIn("exit $LASTEXITCODE", powershell_launcher)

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
        for documentation_file in (
            "docs\\windows-quick-start.md",
            "docs\\cli-reference.md",
            "docs\\validation\\rc9-rtx-5070-ti.md",
            "docs\\release-notes\\windows-cuda-v0.1.0-rc.10.md",
        ):
            self.assertIn(f'"{documentation_file}"', builder)
        self.assertIn(
            '$screenshotSource = Join-Path $sourceRoot "docs\\images\\rc9"',
            builder,
        )
        self.assertIn(
            "Test-Path -LiteralPath $screenshotSource -PathType Container",
            builder,
        )
        self.assertIn(
            "$destinationParent = Split-Path -Parent $destinationPath",
            builder,
        )
        self.assertNotIn('"docs\\release-documentation-checklist.md"', builder)
        self.assertIn('"LICENSE"', builder)
        self.assertIn('"THIRD_PARTY_NOTICES.md"', builder)
        self.assertIn('"THIRD_PARTY_COMPONENTS.json"', builder)
        self.assertIn('"ASSET_PROVENANCE.json"', builder)
        self.assertIn('"framemend-cli.bat"', builder)
        self.assertIn('$licenseSource = Join-Path $sourceRoot "licenses"', builder)
        self.assertIn('"licenses\\Apache-2.0.txt"', builder)
        self.assertTrue(
            (
                repository_root
                / "licenses"
                / "Ultralytics-AGPL-3.0.txt"
            ).is_file()
        )
        self.assertTrue(
            (
                repository_root
                / "licenses"
                / "FFmpeg-GPL-3.0.txt"
            ).is_file()
        )
        e2fgvi_license = (
            repository_root / "licenses" / "E2FGVI-CC-BY-NC-4.0.md"
        )
        self.assertTrue(e2fgvi_license.is_file())
        self.assertEqual(
            hashlib.sha256(
                e2fgvi_license.read_bytes().replace(b"\r\n", b"\n")
            ).hexdigest(),
            E2FGVI_LICENSE_SHA256,
        )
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
        self.assertIn(
            "release_eligible = (-not $FullOffline) -and (-not $sourceDirty)",
            builder,
        )
        self.assertIn("if ($FullOffline) {", builder)
        self.assertIn("FULL_OFFLINE_LOCAL_ONLY.txt", builder)
        self.assertIn("No ZIP or SHA-256 release asset was created", builder)
        self.assertNotIn("Compress-Archive", builder)
        self.assertIn("Get-Command python.exe", builder)
        self.assertIn("$archiveScript", builder)
        self.assertNotIn("[Alias(\"IncludeModels\")]", builder)
        self.assertNotIn("[switch]$IncludeModels", builder)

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
            _write_release_stage_metadata(source)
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
                        "Portable App/ASSET_PROVENANCE.json",
                        "Portable App/PORTABLE_BUILD.json",
                        "Portable App/THIRD_PARTY_COMPONENTS.json",
                        "Portable App/THIRD_PARTY_NOTICES.md",
                        "Portable App/licenses/upstream.txt",
                        "Portable App/run.bat",
                        "Portable App/scripts/check.txt",
                    ],
                )

    def test_zip_package_carries_the_complete_e2fgvi_license(self):
        repository_root = Path(__file__).resolve().parent.parent
        source_license = (
            repository_root / "licenses" / "E2FGVI-CC-BY-NC-4.0.md"
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            stage = temp_path / "FrameMend-Portable-Windows-CUDA"
            staged_licenses = stage / "licenses"
            staged_licenses.mkdir(parents=True)
            staged_license = staged_licenses / source_license.name
            staged_license.write_bytes(source_license.read_bytes())
            _write_release_stage_metadata(stage)
            archive = temp_path / "framemend-portable.zip"

            import sys
            from unittest.mock import patch

            with patch.object(
                sys,
                "argv",
                ["create_archive.py", str(stage), str(archive)],
            ):
                self.assertEqual(create_archive_main(), 0)

            archive_path = (
                "FrameMend-Portable-Windows-CUDA/licenses/"
                "E2FGVI-CC-BY-NC-4.0.md"
            )
            with ZipFile(archive) as zip_file:
                self.assertIn(archive_path, zip_file.namelist())
                license_bytes = zip_file.read(archive_path).replace(
                    b"\r\n",
                    b"\n",
                )

            self.assertEqual(
                hashlib.sha256(license_bytes).hexdigest(),
                E2FGVI_LICENSE_SHA256,
            )

    def test_native_binaries_are_compressed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            source = temp_path / "Portable App"
            source.mkdir()
            (source / "runtime.dll").write_bytes(b"portable-runtime" * 4096)
            _write_release_stage_metadata(source)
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

    def test_archive_rejects_a_full_offline_local_stage(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            source = temp_path / "FrameMend-FullOffline"
            source.mkdir()
            (source / "FULL_OFFLINE_LOCAL_ONLY.txt").write_text(
                "local only\n",
                encoding="utf-8",
            )
            archive = temp_path / "must-not-exist.zip"

            import sys
            from unittest.mock import patch

            with (
                patch.object(
                    sys,
                    "argv",
                    ["create_archive.py", str(source), str(archive)],
                ),
                self.assertRaisesRegex(RuntimeError, "local-only"),
            ):
                create_archive_main()

            self.assertFalse(archive.exists())

    def test_archive_rejects_stage_without_build_manifest(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            source = temp_path / "FrameMend-Starter"
            source.mkdir()
            archive = temp_path / "must-not-exist.zip"

            import sys
            from unittest.mock import patch

            with (
                patch.object(
                    sys,
                    "argv",
                    ["create_archive.py", str(source), str(archive)],
                ),
                self.assertRaisesRegex(RuntimeError, "PORTABLE_BUILD.json"),
            ):
                create_archive_main()

            self.assertFalse(archive.exists())

    def test_release_archive_rejects_private_payload_leakage(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            source = temp_path / "FrameMend-Starter"
            source.mkdir()
            _write_release_stage_metadata(source)
            leaked = source / "models" / "secret.safetensors"
            leaked.parent.mkdir()
            leaked.write_bytes(b"private model")
            archive = temp_path / "must-not-exist.zip"

            import sys
            from unittest.mock import patch

            with (
                patch.object(
                    sys,
                    "argv",
                    ["create_archive.py", str(source), str(archive)],
                ),
                self.assertRaisesRegex(RuntimeError, "private runtime/model"),
            ):
                create_archive_main()

            self.assertFalse(archive.exists())

    def test_bootstrap_uses_hash_lock_pinned_ffmpeg_and_app_local_runtime(self):
        repository_root = Path(__file__).resolve().parent.parent
        bootstrap = (
            repository_root / "scripts" / "portable" / "bootstrap_windows.ps1"
        ).read_text(encoding="utf-8")

        self.assertIn("$runtimeSchema = 7", bootstrap)
        self.assertIn("--require-hashes", bootstrap)
        self.assertNotIn("--no-binary=antlr4-python3-runtime", bootstrap)
        self.assertNotIn("$setuptoolsWheel", bootstrap)
        self.assertIn("autobuild-2026-07-26-13-28", bootstrap)
        self.assertIn("Install-AppLocalRuntime", bootstrap)
        self.assertIn("Set-EmbeddedPythonPath", bootstrap)
        self.assertIn("-IncludeApplicationRoot", bootstrap)
        self.assertNotIn("releases/latest", bootstrap)

        preflight = (
            repository_root / "scripts" / "portable" / "preflight.py"
        ).read_text(encoding="utf-8")
        self.assertIn("validate_translations", preflight)
        self.assertIn("load_component_manifest", preflight)
        self.assertIn("load_asset_manifest", preflight)
        self.assertIn("runtime_distribution_inventory", preflight)
        self.assertIn(
            'report["runtime_license_inventory_count"]',
            preflight,
        )
        self.assertIn(
            'report["runtime_license_inventory"]',
            preflight,
        )

    def test_nvidia_vsr_worker_and_module_are_included_by_the_portable_builder(self):
        repository_root = Path(__file__).resolve().parent.parent
        builder = (
            repository_root
            / "scripts"
            / "portable"
            / "build_windows_portable.ps1"
        ).read_text(encoding="utf-8")

        self.assertTrue((repository_root / "framemend" / "nvidia_vsr.py").is_file())
        self.assertTrue(
            (
                repository_root
                / "scripts"
                / "portable"
                / "nvidia_vsr_worker.py"
            ).is_file()
        )
        self.assertIn(
            'Get-ChildItem -LiteralPath (Join-Path $sourceRoot "framemend") -File',
            builder,
        )
        self.assertIn(
            '-LiteralPath (Join-Path $sourceRoot "scripts\\portable")',
            builder,
        )
        self.assertIn(
            'foreach ($applicationTree in @(',
            builder,
        )
        for application_tree in (
            "docs",
            "licenses",
            "resources",
            "scripts",
            "framemend",
        ):
            with self.subTest(application_tree=application_tree):
                self.assertRegex(
                    builder,
                    rf'(?m)^\s*"{re.escape(application_tree)}",?$',
                )
        self.assertIn(
            "-LiteralPath $applicationTreePath",
            builder,
        )
        self.assertIn("build_schema = 5", builder)
        self.assertIn("nvidia_vfx_included = $false", builder)

    def test_visual_documentation_includes_every_rc9_figure(self):
        repository_root = Path(__file__).resolve().parent.parent
        quick_start = (
            repository_root / "docs" / "windows-quick-start.md"
        ).read_text(encoding="utf-8")
        cli_reference = (
            repository_root / "docs" / "cli-reference.md"
        ).read_text(encoding="utf-8")

        expected_figures = (
            "02-first-launch-local-ui.png",
            "03-batch-selection-controls.png",
            "04-nvidia-cleanup-chain.png",
            "05-nvidia-upscale-and-terms.png",
            "06-active-batch-controls.png",
            "07-completed-individual-outputs.png",
        )
        for figure in expected_figures:
            with self.subTest(figure=figure):
                self.assertIn(f"images/rc9/{figure}", quick_start)
                figure_path = repository_root / "docs" / "images" / "rc9" / figure
                self.assertTrue(figure_path.is_file())
                self.assertGreater(figure_path.stat().st_size, 10_000)

        self.assertNotIn("RC9 SCREENSHOT PLACEHOLDER", quick_start)
        self.assertIn("captured after the RC.9 UI freeze", quick_start)
        self.assertIn("fresh drive-root portable extraction", quick_start)
        self.assertIn("locally generated, benign test", quick_start)
        self.assertIn("shared `framemend.pipeline` service", cli_reference)
        self.assertIn("framemend-cli.bat process", cli_reference)

    def test_seed_only_dependencies_are_absent_from_portable_runtime(self):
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

        for package, import_name in (
            ("omegaconf", "omegaconf"),
            ("rotary-embedding-torch", "rotary_embedding_torch"),
            ("gguf", "gguf"),
        ):
            with self.subTest(package=package):
                self.assertNotRegex(direct, rf"(?m)^{re.escape(package)}==")
                self.assertNotRegex(locked, rf"(?m)^{re.escape(package)}==")
                self.assertNotIn(f'"{import_name}"', preflight)


if __name__ == "__main__":
    unittest.main()
