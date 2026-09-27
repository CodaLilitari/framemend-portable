import hashlib
import json
import re
import tempfile
import unittest
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from framemend.updater import validate_update_manifest
from scripts.portable.create_archive import main as create_archive_main
from scripts.portable.generate_update_metadata import (
    LAUNCHER_FILES,
    generate_update_metadata,
)

E2FGVI_LICENSE_SHA256 = (
    "14a453bf4b3d9c39719c93a36e8f341e281b30660e0982cfaf4768915a0e8358"
)
TEST_COMMIT = "a" * 40
TEST_VERSION = "0.1.1"
TEST_TAG = "windows-cuda-v0.1.1"
TEST_ARCHIVE_ROOT = "FM"
TEST_ARCHIVE_NAME = "FrameMend-Portable-Windows-CUDA-v0.1.1.zip"


def _write_release_stage_metadata(stage: Path) -> None:
    (stage / "PORTABLE_BUILD.json").write_text(
        json.dumps(
            {
                "build_schema": 6,
                "application_version": TEST_VERSION,
                "release_tag": TEST_TAG,
                "source_commit": TEST_COMMIT,
                "package_flavor": "starter",
                "release_eligible": True,
                "updater_schema": 2,
                "updater_aware": True,
                "update_channel": "stable",
                "update_repository": "CodaLilitari/framemend-portable",
                "immutable_release_required": True,
                "update_manifest": "UPDATE_MANIFEST.json",
                "commit_marker_file": "launcher.dat",
                "private_roots": ["user_data", "models", "python", "ffmpeg"],
                "launcher_files": [*LAUNCHER_FILES, "launcher.dat"],
            }
        ),
        encoding="utf-8",
    )
    for name in (
        "LICENSE",
        "THIRD_PARTY_NOTICES.md",
        "THIRD_PARTY_COMPONENTS.json",
        "ASSET_PROVENANCE.json",
    ):
        (stage / name).write_text("{}\n", encoding="utf-8")
    for relative in LAUNCHER_FILES:
        path = stage / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"test launcher: {relative}\n", encoding="utf-8")


def _finalize_update_metadata(stage: Path) -> None:
    generate_update_metadata(
        stage,
        application_version=TEST_VERSION,
        release_tag=TEST_TAG,
        source_commit=TEST_COMMIT,
    )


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
            '$releaseStageName = "FM"',
            builder,
        )
        self.assertIn(
            f'$releaseArchiveName = "{TEST_ARCHIVE_NAME}"',
            builder,
        )
        default_output = Path(r"C:\SoraWatermarkCleaner\dist")
        full_offline_root = default_output / "FrameMend-Full-LOCAL"
        development_root = default_output / "FrameMend-Dev-LOCAL"
        self.assertLessEqual(len(str(full_offline_root)), 52)
        self.assertLessEqual(len(str(development_root)), 52)
        self.assertIn(
            '$fullOfflineStageName = "FrameMend-Full-LOCAL"',
            builder,
        )
        self.assertIn(
            '$developmentStageName = "FrameMend-Dev-LOCAL"',
            builder,
        )
        self.assertIn("application_version = $applicationVersion", builder)
        self.assertIn("release_tag = $releaseTag", builder)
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
            "README-zh-Hant.md",
            "README-ja.md",
            "README-ko.md",
            "README-th.md",
            "README-es-419.md",
            "README-pt-BR.md",
            "README-fr.md",
            "README-vi.md",
        ):
            self.assertIn(f'"{readme}"', builder)

        self.assertIn('"LICENSE_SCOPE.md"', builder)
        self.assertIn(
            '"docs\\license-audit\\windows-cuda-v0.1.0.md"',
            builder,
        )
        self.assertIn(
            '"docs\\license-audit\\windows-cuda-v0.1.1.md"',
            builder,
        )

        self.assertIn('"CHANGELOG.md"', builder)
        self.assertIn('"one-click-portable.md"', builder)
        for documentation_file in (
            "docs\\windows-user-guide.md",
            "docs\\windows-quick-start.md",
            "docs\\cli-reference.md",
            "docs\\validation\\rc9-rtx-5070-ti.md",
            "docs\\release-notes\\windows-cuda-v0.1.0-rc.12.md",
            "docs\\release-notes\\windows-cuda-v0.1.0-rc.13.md",
            "docs\\release-notes\\windows-cuda-v0.1.0-rc.14.md",
            "docs\\release-notes\\windows-cuda-v0.1.0.md",
            "docs\\release-notes\\windows-cuda-v0.1.1.md",
        ):
            self.assertIn(f'"{documentation_file}"', builder)
        self.assertIn('$screenshotDirectories = @("rc14")', builder)
        self.assertIn('"docs\\images\\$screenshotDirectory"', builder)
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
        for updater_file in (
            "framemend\\updater.py",
            "scripts\\portable\\check_update_windows.ps1",
            "scripts\\portable\\apply_update_windows.ps1",
            "scripts\\portable\\generate_update_metadata.py",
        ):
            self.assertIn(f'"{updater_file}"', builder)
        self.assertIn("Updater-aware v0.1.1 build is incomplete", builder)
        self.assertIn("build_schema = 6", builder)
        self.assertIn('$updateChannel = "stable"', builder)
        self.assertIn('update_channel = $updateChannel', builder)
        self.assertIn("if ($FullOffline -or $AllowDirty)", builder)
        self.assertIn("-m framemend.updater inspect-archive", builder)
        self.assertIn("Final starter ZIP failed", builder)
        self.assertIn("audit.manifest.source_commit", builder)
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
        for forbidden_native_extension in (
            '".dll"',
            '".dylib"',
            '".exe"',
            '".lib"',
            '".pyd"',
            '".so"',
        ):
            self.assertIn(forbidden_native_extension, builder)

    def test_portable_builder_defaults_to_a_first_run_starter(self):
        repository_root = Path(__file__).resolve().parent.parent
        builder = (
            repository_root
            / "scripts"
            / "portable"
            / "build_windows_portable.ps1"
        ).read_text(encoding="utf-8")

        self.assertIn("[switch]$FullOffline", builder)
        self.assertIn("starter_local_development_stage", builder)
        self.assertIn("first_run_bootstrap = -not $FullOffline", builder)
        self.assertIn("runtime_included = [bool]$FullOffline", builder)
        self.assertIn("release_eligible = (", builder)
        self.assertIn(
            "(-not $FullOffline) -and (-not $AllowDirty) -and (-not $sourceDirty)",
            builder,
        )
        self.assertIn("git -C $sourceRoot show -s --format=%ct $gitCommit", builder)
        self.assertIn('throw "git rev-parse failed."', builder)
        self.assertIn('throw "git status failed."', builder)
        self.assertIn("(-not $FullOffline) -and", builder)
        self.assertIn("(-not $AllowDirty) -and", builder)
        self.assertIn("[DateTimeOffset]::FromUnixTimeSeconds", builder)
        self.assertIn("built_utc = $buildUtc", builder)
        self.assertNotIn(
            'built_utc = [DateTime]::UtcNow.ToString("o")',
            builder,
        )
        self.assertIn("if ($FullOffline) {", builder)
        self.assertIn("FULL_OFFLINE_LOCAL_ONLY.txt", builder)
        self.assertIn("No ZIP or SHA-256 release asset was created", builder)
        self.assertIn('$developmentStageName = "FrameMend-Dev-LOCAL"', builder)
        self.assertIn("DEVELOPMENT_LOCAL_ONLY.txt", builder)
        self.assertIn("No ZIP, SHA-256, UPDATE_MANIFEST.json, or launcher.dat", builder)
        self.assertIn("if ($AllowDirty) {", builder)
        self.assertNotIn("Compress-Archive", builder)
        self.assertIn("Get-Command python.exe", builder)
        self.assertIn("$archiveScript", builder)
        self.assertNotIn("[Alias(\"IncludeModels\")]", builder)
        self.assertNotIn("[switch]$IncludeModels", builder)

    def test_zip64_builder_uses_one_top_level_folder(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            source = temp_path / TEST_ARCHIVE_ROOT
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
            _finalize_update_metadata(source)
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
                    sorted(
                        [
                            f"{TEST_ARCHIVE_ROOT}/ASSET_PROVENANCE.json",
                            f"{TEST_ARCHIVE_ROOT}/LICENSE",
                            f"{TEST_ARCHIVE_ROOT}/PORTABLE_BUILD.json",
                            f"{TEST_ARCHIVE_ROOT}/THIRD_PARTY_COMPONENTS.json",
                            f"{TEST_ARCHIVE_ROOT}/THIRD_PARTY_NOTICES.md",
                            f"{TEST_ARCHIVE_ROOT}/UPDATE_MANIFEST.json",
                            f"{TEST_ARCHIVE_ROOT}/launcher.dat",
                            f"{TEST_ARCHIVE_ROOT}/licenses/upstream.txt",
                            f"{TEST_ARCHIVE_ROOT}/scripts/check.txt",
                            *(
                                f"{TEST_ARCHIVE_ROOT}/{relative}"
                                for relative in LAUNCHER_FILES
                            ),
                        ]
                    ),
                )

    def test_zip_package_carries_the_complete_e2fgvi_license(self):
        repository_root = Path(__file__).resolve().parent.parent
        source_license = (
            repository_root / "licenses" / "E2FGVI-CC-BY-NC-4.0.md"
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            stage = temp_path / TEST_ARCHIVE_ROOT
            staged_licenses = stage / "licenses"
            staged_licenses.mkdir(parents=True)
            staged_license = staged_licenses / source_license.name
            staged_license.write_bytes(source_license.read_bytes())
            _write_release_stage_metadata(stage)
            _finalize_update_metadata(stage)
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
                f"{TEST_ARCHIVE_ROOT}/licenses/"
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
            source = temp_path / TEST_ARCHIVE_ROOT
            source.mkdir()
            (source / "runtime.dll").write_bytes(b"portable-runtime" * 4096)
            _write_release_stage_metadata(source)
            _finalize_update_metadata(source)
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
                info = zip_file.getinfo(f"{TEST_ARCHIVE_ROOT}/runtime.dll")
                self.assertEqual(info.compress_type, ZIP_DEFLATED)
                self.assertLess(info.compress_size, info.file_size)

    def test_update_metadata_is_exact_and_launcher_binds_final_manifest(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            stage = Path(temp_dir) / TEST_ARCHIVE_ROOT
            stage.mkdir()
            _write_release_stage_metadata(stage)
            payload = stage / "framemend" / "feature.py"
            payload.parent.mkdir()
            payload.write_text("VALUE = 12\n", encoding="utf-8")

            manifest_path, launcher_path = generate_update_metadata(
                stage,
                application_version=TEST_VERSION,
                release_tag=TEST_TAG,
                source_commit=TEST_COMMIT,
            )
            manifest_bytes = manifest_path.read_bytes()
            manifest = json.loads(manifest_bytes)
            launcher = json.loads(launcher_path.read_bytes())

            self.assertEqual(
                set(manifest),
                {
                    "schema",
                    "product",
                    "version",
                    "release_tag",
                    "source_commit",
                    "archive_root",
                    "minimum_updater_schema",
                    "files",
                    "delete",
                },
            )
            self.assertEqual(manifest["version"], TEST_VERSION)
            self.assertEqual(manifest["archive_root"], TEST_ARCHIVE_ROOT)
            self.assertEqual(manifest["delete"], [])
            validated = validate_update_manifest(
                manifest,
                expected_version=TEST_VERSION,
                expected_tag=TEST_TAG,
            )
            self.assertEqual(str(validated.version), TEST_VERSION)
            paths = [record["path"] for record in manifest["files"]]
            self.assertEqual(paths, sorted(paths))
            self.assertIn("framemend/feature.py", paths)
            self.assertNotIn("UPDATE_MANIFEST.json", paths)
            self.assertNotIn("launcher.dat", paths)
            self.assertTrue(all("\\" not in path for path in paths))
            self.assertEqual(
                set(launcher),
                {
                    "schema",
                    "product",
                    "application_version",
                    "release_tag",
                    "source_commit",
                    "update_manifest_sha256",
                    "updater_schema",
                },
            )
            self.assertEqual(
                launcher["update_manifest_sha256"],
                hashlib.sha256(manifest_bytes).hexdigest(),
            )

    def test_update_metadata_rejects_a_private_runtime_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            stage = Path(temp_dir) / TEST_ARCHIVE_ROOT
            stage.mkdir()
            _write_release_stage_metadata(stage)
            private = stage / "user_data" / "never-managed.txt"
            private.parent.mkdir()
            private.write_text("private\n", encoding="utf-8")

            with self.assertRaisesRegex(RuntimeError, "private state/runtime"):
                _finalize_update_metadata(stage)

    def test_update_metadata_rejects_runtime_swap_and_previous_roots(self):
        for relative in (
            "python.previous.20260808/python.exe",
            "ffmpeg.previous.20260808/ffmpeg.exe",
            ".fm-py/python.exe",
            ".fmold/python.exe",
            ".framemend-python.installing/python.exe",
            ".framemend-ffmpeg.installing/ffmpeg.exe",
        ):
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as temp_dir:
                stage = Path(temp_dir) / TEST_ARCHIVE_ROOT
                stage.mkdir()
                _write_release_stage_metadata(stage)
                private = stage / relative
                private.parent.mkdir()
                private.write_bytes(b"private runtime")

                with self.assertRaisesRegex(RuntimeError, "private state/runtime"):
                    _finalize_update_metadata(stage)

    def test_archive_rejects_a_managed_file_changed_after_inventory(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            stage = Path(temp_dir) / TEST_ARCHIVE_ROOT
            stage.mkdir()
            _write_release_stage_metadata(stage)
            managed = stage / "framemend" / "changed.py"
            managed.parent.mkdir()
            managed.write_text("before\n", encoding="utf-8")
            _finalize_update_metadata(stage)
            managed.write_text("after\n", encoding="utf-8")
            archive = Path(temp_dir) / "must-not-exist.zip"

            import sys
            from unittest.mock import patch

            with (
                patch.object(
                    sys,
                    "argv",
                    ["create_archive.py", str(stage), str(archive)],
                ),
                self.assertRaisesRegex(RuntimeError, "size/SHA-256"),
            ):
                create_archive_main()

            self.assertFalse(archive.exists())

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
            source = temp_path / TEST_ARCHIVE_ROOT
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

    def test_release_archive_requires_the_upstream_license(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            source = temp_path / TEST_ARCHIVE_ROOT
            source.mkdir()
            _write_release_stage_metadata(source)
            (source / "LICENSE").unlink()
            _finalize_update_metadata(source)
            archive = temp_path / "must-not-exist.zip"

            import sys
            from unittest.mock import patch

            with (
                patch.object(
                    sys,
                    "argv",
                    ["create_archive.py", str(source), str(archive)],
                ),
                self.assertRaisesRegex(RuntimeError, "LICENSE"),
            ):
                create_archive_main()

            self.assertFalse(archive.exists())

    def test_release_archive_rejects_private_payload_leakage(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            source = temp_path / TEST_ARCHIVE_ROOT
            source.mkdir()
            _write_release_stage_metadata(source)
            _finalize_update_metadata(source)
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

    def test_release_archive_rejects_runtime_swap_and_previous_roots(self):
        import sys
        from unittest.mock import patch

        for relative in (
            "python.previous.20260808/python.exe",
            "ffmpeg.previous.20260808/ffmpeg.exe",
            ".fm-py/python.exe",
            ".fmold/python.exe",
            ".framemend-python.installing/python.exe",
            ".framemend-ffmpeg.installing/ffmpeg.exe",
        ):
            with self.subTest(relative=relative), tempfile.TemporaryDirectory() as temp_dir:
                temp_path = Path(temp_dir)
                source = temp_path / TEST_ARCHIVE_ROOT
                source.mkdir()
                _write_release_stage_metadata(source)
                _finalize_update_metadata(source)
                leaked = source / relative
                leaked.parent.mkdir()
                leaked.write_bytes(b"private runtime")
                archive = temp_path / "must-not-exist.zip"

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

        self.assertIn("$runtimeSchema = 9", bootstrap)
        self.assertIn("[switch]$CheckCurrent", bootstrap)
        self.assertIn("Get-RuntimeContractStatus", bootstrap)
        self.assertIn("requirements_sha256 = $RequirementsSha256", bootstrap)
        self.assertIn("Get-LockedRequirementVersion", bootstrap)
        self.assertIn("Get-LockedTorchIndex", bootstrap)
        self.assertIn("app_local_vcomp140_sha256", bootstrap)
        self.assertIn("-not $markerExistedBeforeBootstrap", bootstrap)
        self.assertIn('"-m", "pip", "--isolated", "install"', bootstrap)
        self.assertIn("--require-hashes", bootstrap)
        self.assertNotIn("--no-binary=antlr4-python3-runtime", bootstrap)
        self.assertNotIn("$setuptoolsWheel", bootstrap)
        self.assertIn("autobuild-2026-07-31-14-10", bootstrap)
        self.assertIn(
            "ffmpeg-n8.1.2-34-g9b6c8969e0-win64-gpl-8.1.zip",
            bootstrap,
        )
        self.assertIn(
            "cc4156d51387566ea8ba653fc3a04897"
            "bdf812fddf652428d9030bbf7ae24835",
            bootstrap,
        )
        self.assertIn("$ffmpegSize = 167405723", bootstrap)
        self.assertIn("Install-AppLocalRuntime", bootstrap)
        self.assertIn("Set-EmbeddedPythonPath", bootstrap)
        self.assertIn("-IncludeApplicationRoot", bootstrap)
        self.assertIn(
            '$pythonInstalling = Join-Path $rootPath ".fm-py"',
            bootstrap,
        )
        self.assertIn(
            '$pythonBackupRoot = Join-Path $rootPath ".fmold"',
            bootstrap,
        )
        self.assertIn(
            '$legacyPythonInstalling = Join-Path $rootPath '
            '".framemend-python.installing"',
            bootstrap,
        )
        self.assertIn("Assert-PortableRootPathBudget -Path $rootPath", bootstrap)
        self.assertNotRegex(bootstrap, r"(?i)\bsubst(?:\.exe)?\b")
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
        self.assertIn("build_schema = 6", builder)
        self.assertIn("nvidia_vfx_included = $false", builder)

    def test_visual_documentation_includes_every_rc14_figure(self):
        repository_root = Path(__file__).resolve().parent.parent
        quick_start = (
            repository_root / "docs" / "windows-quick-start.md"
        ).read_text(encoding="utf-8")
        cli_reference = (
            repository_root / "docs" / "cli-reference.md"
        ).read_text(encoding="utf-8")
        normalized_quick_start = " ".join(quick_start.split())

        expected_figures = (
            "02-web-ui-home.jpg",
            "03-synthetic-multi-file-selection.jpg",
            "04-nvidia-denoise-deblur-chain.jpg",
            "05-nvidia-upscale-settings.jpg",
            "06-synthetic-batch-active.jpg",
            "07-synthetic-completed-outputs.jpg",
        )
        for figure in expected_figures:
            with self.subTest(figure=figure):
                self.assertIn(f"images/rc14/{figure}", quick_start)
                figure_path = repository_root / "docs" / "images" / "rc14" / figure
                self.assertTrue(figure_path.is_file())
                self.assertGreater(figure_path.stat().st_size, 10_000)

        self.assertNotIn("images/rc9/", quick_start)
        self.assertNotIn("images/rc12/", quick_start)
        self.assertNotIn("images/rc14-draft/", quick_start)
        self.assertNotIn("is reserved for", quick_start)
        self.assertIn("RC.14", quick_start)
        self.assertIn("verified-benign synthetic clips", normalized_quick_start)
        self.assertIn("SYNTHETIC_RC14_…", quick_start)
        self.assertIn("never video", quick_start)
        self.assertIn("machine-private paths", quick_start)
        self.assertIn("No video frame", quick_start)
        self.assertIn("shared `framemend.pipeline` service", cli_reference)
        self.assertIn("framemend-cli.bat process", cli_reference)

    def test_windows_user_guide_covers_portable_boundaries(self):
        repository_root = Path(__file__).resolve().parent.parent
        user_guide = (
            repository_root / "docs" / "windows-user-guide.md"
        ).read_text(encoding="utf-8")
        normalized_guide = " ".join(user_guide.split())

        for required_text in (
            "64-bit Windows 10 22H2 or Windows 11",
            "Internet access during first launch",
            "FRAMEMEND_DATA_DIR",
            "Do not extract v0.1.1 over a running older installation",
            "supported constant-frame-rate (CFR) input",
            "accepts SDR 8-bit input only",
            "E2FGVI-HQ, ProPainter, or DiffuEraser",
            "Strictly revalidates completed outputs",
            "timestamp alone drifted",
            "recover --root D:\\FrameMend-Outputs",
            "Foreign, corrupt-marker, or linked runtime trees",
            "verified-benign user-owned or synthetic clips",
        ):
            with self.subTest(required_text=required_text):
                self.assertIn(required_text, normalized_guide)

        self.assertNotIn("DRAFT — NOT RELEASED OR PUBLISHED", user_guide)
        self.assertNotIn("images/rc12/", user_guide)
        self.assertNotIn("images/rc14-draft/", user_guide)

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
