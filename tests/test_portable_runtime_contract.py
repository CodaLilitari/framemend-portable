from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

from packaging.markers import default_environment
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

ROOT = Path(__file__).resolve().parent.parent
BOOTSTRAP = ROOT / "scripts" / "portable" / "bootstrap_windows.ps1"
UPDATE_CHECKER = ROOT / "scripts" / "portable" / "check_update_windows.ps1"
PORTABLE_BUILDER = ROOT / "scripts" / "portable" / "build_windows_portable.ps1"
WEB_LAUNCHER = ROOT / "scripts" / "portable" / "launch_windows.ps1"
CLI_LAUNCHER = ROOT / "scripts" / "portable" / "launch_cli_windows.ps1"
STALE_EXIT_CODE = 10


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


@unittest.skipUnless(shutil.which("powershell.exe"), "Windows PowerShell required")
class PortableRuntimeContractTests(unittest.TestCase):
    def _make_runtime(self, directory: Path) -> tuple[Path, Path]:
        root = directory / "portable"
        python_root = root / "python"
        ffmpeg_root = root / "ffmpeg"
        python_root.mkdir(parents=True)
        ffmpeg_root.mkdir(parents=True)

        requirements = (ROOT / "requirements-portable-windows.txt").read_bytes()
        (root / "requirements-portable-windows.txt").write_bytes(requirements)
        (python_root / "python.exe").write_bytes(b"not-a-real-python-runtime")
        (python_root / "python313._pth").write_text(
            "python313.zip\n.\n..\nLib\\site-packages\nimport site\n",
            encoding="ascii",
        )
        for name in ("ffmpeg.exe", "ffprobe.exe", "FFMPEG-LICENSE.txt"):
            (ffmpeg_root / name).write_bytes(f"fixture:{name}".encode())

        runtime_files = {
            "msvcp140.dll": b"fixture-msvcp140",
            "vcomp140.dll": b"fixture-vcomp140",
        }
        for name, content in runtime_files.items():
            (python_root / name).write_bytes(content)

        bootstrap_text = BOOTSTRAP.read_text(encoding="utf-8")
        strict_mode = "Set-StrictMode -Version 2.0"
        self.assertIn(strict_mode, bootstrap_text)
        bootstrap_text = bootstrap_text.replace(
            strict_mode,
            strict_mode
            + "\nfunction Get-FileHash { throw 'Get-FileHash must not be used' }",
            1,
        )
        replacements = {
            "size = 557728": f"size = {len(runtime_files['msvcp140.dll'])}",
            "0f885b509a685d2bbfa652fed26b5fb31d88fbdab0a978c641d1c7b8aa460aa9": (
                _sha256_bytes(runtime_files["msvcp140.dll"])
            ),
            "size = 193152": f"size = {len(runtime_files['vcomp140.dll'])}",
            "55aba23cdcd6484fbb06f4155b8ca75adfce7a881f10afd0c49457165e677164": (
                _sha256_bytes(runtime_files["vcomp140.dll"])
            ),
        }
        for old, new in replacements.items():
            self.assertIn(old, bootstrap_text)
            bootstrap_text = bootstrap_text.replace(old, new, 1)
        download_call = "Invoke-WebRequest -UseBasicParsing -Uri $Uri"
        self.assertIn(download_call, bootstrap_text)
        bootstrap_text = bootstrap_text.replace(
            download_call,
            "throw 'network access is forbidden in this test'\n        " + download_call,
            1,
        )
        bootstrap = directory / "bootstrap_windows.ps1"
        bootstrap.write_text(bootstrap_text, encoding="utf-8")

        marker = {
            "runtime_schema": 9,
            "created_utc": "2026-08-08T12:00:00.0000000Z",
            "python": "3.13.15",
            "python_archive": "python-3.13.15-embed-amd64.zip",
            "python_archive_sha256": (
                "d1f04d990aee1253d8569e8e5104e30fa9f5fa830899f14843448872d936a2cf"
            ),
            "pip": "26.2.1",
            "pip_wheel": "pip-26.2.1-py3-none-any.whl",
            "pip_wheel_size": 1816632,
            "pip_wheel_sha256": (
                "71138adf1f4ca900cdb7d289c21b7494329f2332b6d85f0e1c42108c0384ed3e"
            ),
            "torch": "2.13.0+cu130",
            "torchvision": "0.28.0+cu130",
            "torch_index": "https://download.pytorch.org/whl/cu130",
            "requirements_sha256": _sha256_bytes(requirements),
            "ffmpeg_asset": (
                "ffmpeg-n8.1.2-34-g9b6c8969e0-win64-gpl-8.1.zip"
            ),
            "ffmpeg_asset_size": 167405723,
            "ffmpeg_digest": (
                "sha256:cc4156d51387566ea8ba653fc3a04897"
                "bdf812fddf652428d9030bbf7ae24835"
            ),
            "app_local_msvcp140_size": len(runtime_files["msvcp140.dll"]),
            "app_local_msvcp140_sha256": _sha256_bytes(
                runtime_files["msvcp140.dll"]
            ),
            "app_local_vcomp140_size": len(runtime_files["vcomp140.dll"]),
            "app_local_vcomp140_sha256": _sha256_bytes(
                runtime_files["vcomp140.dll"]
            ),
        }
        marker_path = python_root / ".framemend-portable-runtime.json"
        marker_path.write_text(json.dumps(marker), encoding="utf-8")
        return root, bootstrap

    def _check(self, root: Path, bootstrap: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                "powershell.exe",
                "-NoLogo",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(bootstrap),
                "-Root",
                str(root),
                "-CheckCurrent",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            check=False,
        )

    @staticmethod
    def _write_committed_runtime_marker(
        python_directory: Path,
        *,
        created_utc: str = "2026-08-08T12:00:00Z",
    ) -> None:
        marker = {
            "runtime_schema": 9,
            "created_utc": created_utc,
            "python": "3.13.15",
            "requirements_sha256": "a" * 64,
        }
        (python_directory / ".framemend-portable-runtime.json").write_text(
            json.dumps(marker),
            encoding="utf-8",
        )

    def _run_runtime_transaction_helpers(
        self,
        root: Path,
        body: str,
        *,
        environment: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        command = (
            "$ErrorActionPreference='Stop';"
            "$tokens=$null;$errors=$null;"
            "$ast=[Management.Automation.Language.Parser]::ParseFile("
            "$env:FM_BOOTSTRAP,[ref]$tokens,[ref]$errors);"
            "if($errors.Count){throw ($errors|Out-String)};"
            "$wanted=@("
            "'Assert-PathUnderRoot','Remove-PortableDirectory',"
            "'Test-CommittedRuntimeMarker',"
            "'Restore-InterruptedPreviousRuntime',"
            "'Preserve-ImmediatePreviousRuntime',"
            "'Preserve-GradioHashSeed',"
            "'Find-ByteSequenceOffsets','Repair-StagedConsoleLaunchers',"
            "'Restore-PromotedPortableDirectory',"
            "'Restore-PromotedRuntimeSet','Write-RuntimeMarkerAtomically'"
            ");"
            "foreach($name in $wanted){"
            "$matches=@($ast.FindAll({param($node) "
            "$node -is "
            "[Management.Automation.Language.FunctionDefinitionAst] "
            "-and $node.Name -ceq $name},$true));"
            "if($matches.Count -ne 1){"
            "throw \"Expected one function named $name\"};"
            "Invoke-Expression ([string]$matches[0].Extent.Text)"
            "};"
            "$script:rootPath=[IO.Path]::GetFullPath("
            "$env:FM_RUNTIME_ROOT).TrimEnd('\\');"
            "$script:rootPrefix=$script:rootPath+'\\';"
            + body
        )
        return subprocess.run(
            [
                "powershell.exe",
                "-NoLogo",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                command,
            ],
            env={
                **os.environ,
                "FM_BOOTSTRAP": str(BOOTSTRAP),
                "FM_RUNTIME_ROOT": str(root),
                **(environment or {}),
            },
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            check=False,
        )

    def _run_path_budget_helper(
        self,
        root_value: str,
    ) -> subprocess.CompletedProcess[str]:
        command = (
            "$ErrorActionPreference='Stop';"
            "$tokens=$null;$errors=$null;"
            "$ast=[Management.Automation.Language.Parser]::ParseFile("
            "$env:FM_BOOTSTRAP,[ref]$tokens,[ref]$errors);"
            "if($errors.Count){throw ($errors|Out-String)};"
            "$functions=@($ast.FindAll({param($node) "
            "$node -is "
            "[Management.Automation.Language.FunctionDefinitionAst] "
            "-and $node.Name -ceq 'Assert-PortableRootPathBudget'},$true));"
            "if($functions.Count -ne 1){"
            "throw 'Expected one path-budget function'};"
            "Invoke-Expression ([string]$functions[0].Extent.Text);"
            "Assert-PortableRootPathBudget -Path $env:FM_TEST_ROOT"
        )
        return subprocess.run(
            [
                "powershell.exe",
                "-NoLogo",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                command,
            ],
            env={
                **os.environ,
                "FM_BOOTSTRAP": str(BOOTSTRAP),
                "FM_TEST_ROOT": root_value,
            },
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
            check=False,
        )

    def test_portable_root_path_budget_uses_measured_torch_inventory(self):
        at_limit = "C:\\" + ("a" * 49)
        over_limit = "C:\\" + ("a" * 50)
        longest_tail = (
            "\\Lib\\site-packages\\torch-2.13.0+cu130.dist-info\\licenses\\"
            "third_party\\kineto\\libkineto\\third_party\\dynolog\\third_party\\"
            "prometheus-cpp\\3rdparty\\civetweb\\src\\third_party\\"
            "duktape-1.5.2\\LICENSE.txt"
        )
        for runtime_name in ("python", ".fm-py", ".fmold"):
            with self.subTest(runtime_name=runtime_name):
                relative = runtime_name + longest_tail
                self.assertEqual(len(relative), 198)
                self.assertEqual(259 - (len(at_limit) + 1 + len(relative)), 8)

        accepted = self._run_path_budget_helper(at_limit)
        self.assertEqual(accepted.returncode, 0, accepted.stdout + accepted.stderr)

        rejected = self._run_path_budget_helper(over_limit)
        self.assertNotEqual(rejected.returncode, 0)
        message = (rejected.stdout + rejected.stderr).lower()
        self.assertIn("maximum 52", message)
        self.assertIn("directly under a drive root", message)
        self.assertIn("c:\\framemend", message)
        self.assertLessEqual(len(r"C:\FrameMend"), 52)

    def test_overbudget_root_fails_before_staging_or_network(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            suffix = "x" * max(1, 53 - len(str(base)) - 1)
            root = base / suffix
            root.mkdir()
            (root / "requirements-portable-windows.txt").write_bytes(
                (ROOT / "requirements-portable-windows.txt").read_bytes()
            )

            result = subprocess.run(
                [
                    "powershell.exe",
                    "-NoLogo",
                    "-NoProfile",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-File",
                    str(BOOTSTRAP),
                    "-Root",
                    str(root),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=20,
                check=False,
            )

            self.assertGreater(len(str(root)), 52)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(
                "portable folder path is too long",
                (result.stdout + result.stderr).lower(),
            )
            self.assertFalse((root / "user_data").exists())
            self.assertFalse((root / ".fm-py").exists())
            self.assertFalse((root / "python").exists())

    def test_check_current_is_no_python_and_detects_schema_and_lock_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            root, bootstrap = self._make_runtime(Path(temp))

            current = self._check(root, bootstrap)
            self.assertEqual(current.returncode, 0, current.stdout + current.stderr)
            self.assertIn("runtime contract is current", current.stdout)

            marker_path = root / "python" / ".framemend-portable-runtime.json"
            marker = json.loads(marker_path.read_text(encoding="utf-8"))
            marker["runtime_schema"] = 8
            marker_path.write_text(json.dumps(marker), encoding="utf-8")
            stale_schema = self._check(root, bootstrap)
            self.assertEqual(stale_schema.returncode, STALE_EXIT_CODE)
            self.assertIn("runtime_schema", stale_schema.stdout)

            marker["runtime_schema"] = 9
            marker_path.write_text(json.dumps(marker), encoding="utf-8")
            marker["ffmpeg_asset"] = (
                "ffmpeg-N-125773-g7002e01c19-win64-gpl.zip"
            )
            marker_path.write_text(json.dumps(marker), encoding="utf-8")
            stale_ffmpeg = self._check(root, bootstrap)
            self.assertEqual(stale_ffmpeg.returncode, STALE_EXIT_CODE)
            self.assertIn("ffmpeg_asset", stale_ffmpeg.stdout)

            marker["ffmpeg_asset"] = (
                "ffmpeg-n8.1.2-34-g9b6c8969e0-win64-gpl-8.1.zip"
            )
            marker_path.write_text(json.dumps(marker), encoding="utf-8")
            lock_path = root / "requirements-portable-windows.txt"
            lock_text = lock_path.read_text(encoding="utf-8")
            self.assertIn("torch==2.13.0+cu130", lock_text)
            lock_path.write_text(
                lock_text.replace(
                    "torch==2.13.0+cu130",
                    "torch==9.0.1+cu999",
                    1,
                ),
                encoding="utf-8",
            )
            stale_torch = self._check(root, bootstrap)
            self.assertEqual(stale_torch.returncode, STALE_EXIT_CODE)
            self.assertIn("torch", stale_torch.stdout)

            lock_path.write_text(lock_text, encoding="utf-8")
            with (root / "requirements-portable-windows.txt").open(
                "a", encoding="utf-8"
            ) as lock:
                lock.write("\n# changed release contract\n")
            stale_lock = self._check(root, bootstrap)
            self.assertEqual(stale_lock.returncode, STALE_EXIT_CODE)
            self.assertIn("requirements_sha256", stale_lock.stdout)

    def test_file_hashing_is_self_contained_without_get_file_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            sample = Path(temp) / "sample.bin"
            payload = b"FrameMend portable streaming SHA-256 test\x00\xff"
            sample.write_bytes(payload)
            expected = _sha256_bytes(payload)
            for script in (BOOTSTRAP, UPDATE_CHECKER, PORTABLE_BUILDER):
                with self.subTest(script=script.name):
                    source = script.read_text(encoding="utf-8")
                    self.assertNotIn("Get-FileHash", source)
                    command = (
                        "$ErrorActionPreference='Stop';"
                        "function Get-FileHash { throw 'cmdlet must not be used' };"
                        "$tokens=$null;$errors=$null;"
                        "$ast=[Management.Automation.Language.Parser]::ParseFile("
                        "$env:FM_HASH_SCRIPT,[ref]$tokens,[ref]$errors);"
                        "if($errors.Count){throw ($errors|Out-String)};"
                        "$functions=@($ast.FindAll({param($node) "
                        "$node -is "
                        "[Management.Automation.Language.FunctionDefinitionAst] "
                        "-and $node.Name -ceq 'Get-Sha256Hex'},$true));"
                        "if($functions.Count -ne 1){"
                        "throw 'Expected exactly one Get-Sha256Hex function'};"
                        "Invoke-Expression ([string]$functions[0].Extent.Text);"
                        "$held=[IO.File]::Open("
                        "$env:FM_HASH_SAMPLE,[IO.FileMode]::Open,"
                        "[IO.FileAccess]::Read,[IO.FileShare]::Read);"
                        "try{$actual=Get-Sha256Hex -Path $env:FM_HASH_SAMPLE}"
                        "finally{$held.Dispose()};"
                        "if($actual -cne $env:FM_HASH_EXPECTED){"
                        "throw \"Unexpected SHA-256: $actual\"};"
                        "[Console]::Out.Write($actual)"
                    )
                    result = subprocess.run(
                        [
                            "powershell.exe",
                            "-NoLogo",
                            "-NoProfile",
                            "-NonInteractive",
                            "-Command",
                            command,
                        ],
                        env={
                            **os.environ,
                            "FM_HASH_SCRIPT": str(script),
                            "FM_HASH_SAMPLE": str(sample),
                            "FM_HASH_EXPECTED": expected,
                        },
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=20,
                        check=False,
                    )
                    self.assertEqual(
                        result.returncode,
                        0,
                        result.stdout + result.stderr,
                    )
                    self.assertEqual(result.stdout, expected)

    def test_runtime_refresh_preserves_valid_gradio_recovery_hash_seed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "portable"
            existing_python = root / "python"
            staged_python = root / ".fm-py"
            old_seed = (
                existing_python
                / "Lib"
                / "site-packages"
                / "gradio"
                / "hash_seed.txt"
            )
            new_seed = (
                staged_python
                / "Lib"
                / "site-packages"
                / "gradio"
                / "hash_seed.txt"
            )
            old_seed.parent.mkdir(parents=True)
            new_seed.parent.mkdir(parents=True)
            old_seed.write_bytes(b"0123456789abcdef0123456789abcdef")
            new_seed.write_bytes(b"fedcba9876543210fedcba9876543210")

            result = self._run_runtime_transaction_helpers(
                root,
                "$preserved=Preserve-GradioHashSeed "
                "-ExistingPythonDirectory $env:FM_EXISTING_PYTHON "
                "-StagedPythonDirectory $env:FM_STAGED_PYTHON;"
                "if(-not $preserved){throw 'Expected seed preservation'}",
                environment={
                    "FM_EXISTING_PYTHON": str(existing_python),
                    "FM_STAGED_PYTHON": str(staged_python),
                },
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(
                new_seed.read_bytes(),
                b"0123456789abcdef0123456789abcdef",
            )

            old_seed.write_bytes(b"not-a-valid-gradio-hash-seed!!")
            new_seed.write_bytes(b"fedcba9876543210fedcba9876543210")
            invalid = self._run_runtime_transaction_helpers(
                root,
                "Preserve-GradioHashSeed "
                "-ExistingPythonDirectory $env:FM_EXISTING_PYTHON "
                "-StagedPythonDirectory $env:FM_STAGED_PYTHON",
                environment={
                    "FM_EXISTING_PYTHON": str(existing_python),
                    "FM_STAGED_PYTHON": str(staged_python),
                },
            )
            self.assertNotEqual(invalid.returncode, 0)
            self.assertIn(
                "unsafe file identity",
                (invalid.stdout + invalid.stderr).lower(),
            )
            self.assertEqual(
                new_seed.read_bytes(),
                b"fedcba9876543210fedcba9876543210",
            )

    def test_gradio_hash_seed_preservation_refuses_reparse_source(self):
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            root = temp_path / "portable"
            existing_python = root / "python"
            staged_python = root / ".fm-py"
            source_parent = existing_python / "Lib" / "site-packages"
            source_parent.mkdir(parents=True)
            destination = (
                staged_python
                / "Lib"
                / "site-packages"
                / "gradio"
                / "hash_seed.txt"
            )
            destination.parent.mkdir(parents=True)
            destination.write_bytes(b"fedcba9876543210fedcba9876543210")
            external = temp_path / "external-gradio"
            external.mkdir()
            sentinel = external / "hash_seed.txt"
            sentinel.write_bytes(b"0123456789abcdef0123456789abcdef")
            link = source_parent / "gradio"
            junction = subprocess.run(
                [
                    "powershell.exe",
                    "-NoLogo",
                    "-NoProfile",
                    "-Command",
                    (
                        "$ErrorActionPreference='Stop'; "
                        "New-Item -ItemType Junction -Path $env:FM_TEST_LINK "
                        "-Target $env:FM_TEST_TARGET | Out-Null"
                    ),
                ],
                env={
                    **os.environ,
                    "FM_TEST_LINK": str(link),
                    "FM_TEST_TARGET": str(external),
                },
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=20,
                check=False,
            )
            if junction.returncode != 0:
                self.skipTest("Windows junction creation is unavailable")
            try:
                refused = self._run_runtime_transaction_helpers(
                    root,
                    "Preserve-GradioHashSeed "
                    "-ExistingPythonDirectory $env:FM_EXISTING_PYTHON "
                    "-StagedPythonDirectory $env:FM_STAGED_PYTHON",
                    environment={
                        "FM_EXISTING_PYTHON": str(existing_python),
                        "FM_STAGED_PYTHON": str(staged_python),
                    },
                )
                self.assertNotEqual(refused.returncode, 0)
                self.assertIn(
                    "reparse point",
                    (refused.stdout + refused.stderr).lower(),
                )
                self.assertEqual(
                    destination.read_bytes(),
                    b"fedcba9876543210fedcba9876543210",
                )
                self.assertEqual(
                    sentinel.read_bytes(),
                    b"0123456789abcdef0123456789abcdef",
                )
            finally:
                link.rmdir()

    def test_physical_drive_console_launcher_is_rebound_before_promotion(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "portable"
            staged_python = root / ".fm-py"
            final_python = root / "python"
            scripts = staged_python / "Scripts"
            scripts.mkdir(parents=True)
            final_python.mkdir()
            old_runtime = final_python / "sentinel.txt"
            old_runtime.write_bytes(b"old runtime must remain untouched")

            staged_executable = str(staged_python / "python.exe").encode("utf-8")
            final_executable = str(final_python / "python.exe").encode("utf-8")
            self.assertEqual(len(staged_executable), len(final_executable))
            prefix = b"MZ\x00FrameMend-launcher-stub\x00"
            suffix = b"\nPK\x03\x04zip-payload\x00\xff"
            launcher = scripts / "gradio.exe"
            original = prefix + b"#!" + staged_executable + suffix
            launcher.write_bytes(original)
            native = scripts / "ruff.exe"
            native_payload = b"MZ\x00native-executable-without-launcher-shebang"
            native.write_bytes(native_payload)

            result = self._run_runtime_transaction_helpers(
                root,
                "$count=Repair-StagedConsoleLaunchers "
                "-StagedPythonDirectory $env:FM_STAGED_PYTHON "
                "-FinalPythonDirectory $env:FM_FINAL_PYTHON;"
                "if($count -ne 1){throw \"Unexpected repair count: $count\"}",
                environment={
                    "FM_STAGED_PYTHON": str(staged_python),
                    "FM_FINAL_PYTHON": str(final_python),
                },
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            rebound = launcher.read_bytes()
            self.assertEqual(len(rebound), len(original))
            self.assertNotIn(staged_executable, rebound)
            self.assertEqual(rebound.count(final_executable), 1)
            self.assertEqual(
                rebound,
                prefix + b"#!" + final_executable + suffix,
            )
            self.assertEqual(native.read_bytes(), native_payload)
            self.assertEqual(
                old_runtime.read_bytes(),
                b"old runtime must remain untouched",
            )

    def test_console_launcher_rebind_fails_closed_without_touching_old_runtime(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "portable"
            staged_python = root / ".fm-py"
            final_python = root / "python"
            scripts = staged_python / "Scripts"
            scripts.mkdir(parents=True)
            final_python.mkdir()
            old_runtime = final_python / "sentinel.txt"
            old_runtime.write_bytes(b"old runtime")

            staged_executable = str(staged_python / "python.exe").encode("utf-8")
            signature = b"#!" + staged_executable + b"\nPK"
            malformed = scripts / "gradio.exe"
            original = b"MZ" + signature + b"first" + signature + b"second"
            malformed.write_bytes(original)

            result = self._run_runtime_transaction_helpers(
                root,
                "Repair-StagedConsoleLaunchers "
                "-StagedPythonDirectory $env:FM_STAGED_PYTHON "
                "-FinalPythonDirectory $env:FM_FINAL_PYTHON",
                environment={
                    "FM_STAGED_PYTHON": str(staged_python),
                    "FM_FINAL_PYTHON": str(final_python),
                },
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn(
                "one exact shebang/archive binding",
                result.stdout + result.stderr,
            )
            self.assertEqual(malformed.read_bytes(), original)
            self.assertEqual(old_runtime.read_bytes(), b"old runtime")

    def test_console_launcher_rebind_refuses_reparse_scripts_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            root = temp_path / "portable"
            staged_python = root / ".fm-py"
            final_python = root / "python"
            staged_python.mkdir(parents=True)
            final_python.mkdir()
            external_scripts = temp_path / "external-scripts"
            external_scripts.mkdir()
            sentinel = external_scripts / "sentinel.exe"
            sentinel.write_bytes(b"must-not-be-touched")
            scripts_link = staged_python / "Scripts"
            junction = subprocess.run(
                [
                    "powershell.exe",
                    "-NoLogo",
                    "-NoProfile",
                    "-Command",
                    (
                        "$ErrorActionPreference='Stop'; "
                        "New-Item -ItemType Junction -Path $env:FM_TEST_LINK "
                        "-Target $env:FM_TEST_TARGET | Out-Null"
                    ),
                ],
                env={
                    **os.environ,
                    "FM_TEST_LINK": str(scripts_link),
                    "FM_TEST_TARGET": str(external_scripts),
                },
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=20,
                check=False,
            )
            if junction.returncode != 0:
                self.skipTest("Windows junction creation is unavailable")
            try:
                result = self._run_runtime_transaction_helpers(
                    root,
                    "Repair-StagedConsoleLaunchers "
                    "-StagedPythonDirectory $env:FM_STAGED_PYTHON "
                    "-FinalPythonDirectory $env:FM_FINAL_PYTHON",
                    environment={
                        "FM_STAGED_PYTHON": str(staged_python),
                        "FM_FINAL_PYTHON": str(final_python),
                    },
                )

                self.assertNotEqual(result.returncode, 0)
                self.assertIn(
                    "reparse point",
                    (result.stdout + result.stderr).lower(),
                )
                self.assertEqual(sentinel.read_bytes(), b"must-not-be-touched")
            finally:
                scripts_link.rmdir()

    def test_immediate_previous_runtime_rotates_once_and_restores_after_crash(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "portable"
            current = root / "python"
            previous = root / ".fmold"
            current.mkdir(parents=True)
            previous.mkdir()
            (current / "identity.txt").write_bytes(b"current-generation")
            (previous / "identity.txt").write_bytes(b"older-generation")
            self._write_committed_runtime_marker(current)

            rotated = self._run_runtime_transaction_helpers(
                root,
                "$path=Preserve-ImmediatePreviousRuntime "
                "-CurrentPath $env:FM_CURRENT "
                "-PreviousPath $env:FM_PREVIOUS;"
                "if($path -cne $env:FM_PREVIOUS){throw 'Unexpected backup path'}",
                environment={
                    "FM_CURRENT": str(current),
                    "FM_PREVIOUS": str(previous),
                },
            )

            self.assertEqual(rotated.returncode, 0, rotated.stdout + rotated.stderr)
            self.assertFalse(current.exists())
            self.assertEqual(
                (previous / "identity.txt").read_bytes(),
                b"current-generation",
            )

            restored = self._run_runtime_transaction_helpers(
                root,
                "$restored=Restore-InterruptedPreviousRuntime "
                "-CurrentPath $env:FM_CURRENT "
                "-PreviousPath $env:FM_PREVIOUS;"
                "if(-not $restored){throw 'Expected interrupted restore'}",
                environment={
                    "FM_CURRENT": str(current),
                    "FM_PREVIOUS": str(previous),
                },
            )

            self.assertEqual(restored.returncode, 0, restored.stdout + restored.stderr)
            self.assertFalse(previous.exists())
            self.assertEqual(
                (current / "identity.txt").read_bytes(),
                b"current-generation",
            )

    def test_previous_runtime_rotation_refuses_reparse_before_touching_current(self):
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            root = temp_path / "portable"
            current = root / "python"
            current.mkdir(parents=True)
            current_sentinel = current / "identity.txt"
            current_sentinel.write_bytes(b"current-must-survive")
            self._write_committed_runtime_marker(current)
            external = temp_path / "external-old-runtime"
            external.mkdir()
            external_sentinel = external / "identity.txt"
            external_sentinel.write_bytes(b"external-must-survive")
            previous = root / ".fmold"
            junction = subprocess.run(
                [
                    "powershell.exe",
                    "-NoLogo",
                    "-NoProfile",
                    "-Command",
                    (
                        "$ErrorActionPreference='Stop'; "
                        "New-Item -ItemType Junction -Path $env:FM_TEST_LINK "
                        "-Target $env:FM_TEST_TARGET | Out-Null"
                    ),
                ],
                env={
                    **os.environ,
                    "FM_TEST_LINK": str(previous),
                    "FM_TEST_TARGET": str(external),
                },
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=20,
                check=False,
            )
            if junction.returncode != 0:
                self.skipTest("Windows junction creation is unavailable")
            try:
                refused = self._run_runtime_transaction_helpers(
                    root,
                    "Preserve-ImmediatePreviousRuntime "
                    "-CurrentPath $env:FM_CURRENT "
                    "-PreviousPath $env:FM_PREVIOUS",
                    environment={
                        "FM_CURRENT": str(current),
                        "FM_PREVIOUS": str(previous),
                    },
                )

                self.assertNotEqual(refused.returncode, 0)
                self.assertIn(
                    "reparse point",
                    (refused.stdout + refused.stderr).lower(),
                )
                self.assertEqual(
                    current_sentinel.read_bytes(),
                    b"current-must-survive",
                )
                self.assertEqual(
                    external_sentinel.read_bytes(),
                    b"external-must-survive",
                )
            finally:
                previous.rmdir()

    def test_interrupted_promotion_restores_last_good_over_uncommitted_current(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "portable"
            current = root / "python"
            previous = root / ".fmold"
            current.mkdir(parents=True)
            previous.mkdir()
            (current / "identity.txt").write_bytes(b"uncommitted-promotion")
            (previous / "identity.txt").write_bytes(b"last-known-good")
            self._write_committed_runtime_marker(previous)

            restored = self._run_runtime_transaction_helpers(
                root,
                "$restored=Restore-InterruptedPreviousRuntime "
                "-CurrentPath $env:FM_CURRENT "
                "-PreviousPath $env:FM_PREVIOUS;"
                "if(-not $restored){throw 'Expected interrupted restore'}",
                environment={
                    "FM_CURRENT": str(current),
                    "FM_PREVIOUS": str(previous),
                },
            )

            self.assertEqual(restored.returncode, 0, restored.stdout + restored.stderr)
            self.assertFalse(previous.exists())
            self.assertEqual(
                (current / "identity.txt").read_bytes(),
                b"last-known-good",
            )
            self.assertTrue(
                (current / ".framemend-portable-runtime.json").is_file()
            )

    def test_stale_but_committed_current_is_not_treated_as_interrupted(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "portable"
            current = root / "python"
            previous = root / ".fmold"
            current.mkdir(parents=True)
            previous.mkdir()
            (current / "identity.txt").write_bytes(b"committed-current")
            (previous / "identity.txt").write_bytes(b"older-rollback")
            self._write_committed_runtime_marker(
                current,
                created_utc="2026-08-08T13:00:00Z",
            )
            # The older rollback marker may even be damaged. A committed current
            # runtime remains authoritative until normal dependency rotation.
            (previous / ".framemend-portable-runtime.json").write_text(
                "not-json",
                encoding="utf-8",
            )

            result = self._run_runtime_transaction_helpers(
                root,
                "$restored=Restore-InterruptedPreviousRuntime "
                "-CurrentPath $env:FM_CURRENT "
                "-PreviousPath $env:FM_PREVIOUS;"
                "if($restored){throw 'Committed current was incorrectly restored'}",
                environment={
                    "FM_CURRENT": str(current),
                    "FM_PREVIOUS": str(previous),
                },
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(
                (current / "identity.txt").read_bytes(),
                b"committed-current",
            )
            self.assertEqual(
                (previous / "identity.txt").read_bytes(),
                b"older-rollback",
            )

    def test_invalid_previous_marker_cannot_replace_uncommitted_current(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "portable"
            current = root / "python"
            previous = root / ".fmold"
            current.mkdir(parents=True)
            previous.mkdir()
            current_sentinel = current / "identity.txt"
            previous_sentinel = previous / "identity.txt"
            current_sentinel.write_bytes(b"uncommitted-current-must-survive")
            previous_sentinel.write_bytes(b"invalid-previous-must-survive")
            (previous / ".framemend-portable-runtime.json").write_text(
                "{}",
                encoding="utf-8",
            )

            refused = self._run_runtime_transaction_helpers(
                root,
                "Restore-InterruptedPreviousRuntime "
                "-CurrentPath $env:FM_CURRENT "
                "-PreviousPath $env:FM_PREVIOUS",
                environment={
                    "FM_CURRENT": str(current),
                    "FM_PREVIOUS": str(previous),
                },
            )

            self.assertNotEqual(refused.returncode, 0)
            self.assertIn(
                "rollback marker is not valid",
                (refused.stdout + refused.stderr).lower(),
            )
            self.assertEqual(
                current_sentinel.read_bytes(),
                b"uncommitted-current-must-survive",
            )
            self.assertEqual(
                previous_sentinel.read_bytes(),
                b"invalid-previous-must-survive",
            )

    def test_runtime_transaction_helpers_restore_both_roots_and_commit_marker(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "portable"
            python_root = root / "python"
            python_backup = root / ".fmold"
            ffmpeg_root = root / "ffmpeg"
            ffmpeg_backup = root / "ffmpeg.previous.fixture"
            fresh_root = root / "fresh-runtime"
            for directory in (
                python_root,
                python_backup,
                ffmpeg_root,
                ffmpeg_backup,
                fresh_root,
                root / "user_data",
                root / "models",
            ):
                directory.mkdir(parents=True)
            (python_root / "identity.txt").write_bytes(b"new-python")
            (python_backup / "identity.txt").write_bytes(b"old-python")
            (ffmpeg_root / "identity.txt").write_bytes(b"new-ffmpeg")
            (ffmpeg_backup / "identity.txt").write_bytes(b"old-ffmpeg")
            (fresh_root / "identity.txt").write_bytes(b"invalid-fresh")
            user_sentinel = root / "user_data" / "sentinel.bin"
            model_sentinel = root / "models" / "sentinel.bin"
            user_sentinel.write_bytes(b"preserve-user-data")
            model_sentinel.write_bytes(b"preserve-models")
            marker_path = python_root / ".framemend-portable-runtime.json"

            body = (
                "Restore-PromotedRuntimeSet "
                "-PythonPromoted $true "
                "-PythonPath $env:FM_PYTHON_CURRENT "
                "-PythonBackupPath $env:FM_PYTHON_BACKUP "
                "-FfmpegPromoted $true "
                "-FfmpegPath $env:FM_FFMPEG_CURRENT "
                "-FfmpegBackupPath $env:FM_FFMPEG_BACKUP;"
                "Restore-PromotedPortableDirectory "
                "-CurrentPath $env:FM_FRESH_CURRENT "
                "-BackupPath '' -Label 'Fresh runtime';"
                "$marker=[ordered]@{schema=8;state='committed'};"
                "Write-RuntimeMarkerAtomically "
                "-Path $env:FM_MARKER -Marker $marker"
            )
            result = self._run_runtime_transaction_helpers(
                root,
                body,
                environment={
                    "FM_PYTHON_CURRENT": str(python_root),
                    "FM_PYTHON_BACKUP": str(python_backup),
                    "FM_FFMPEG_CURRENT": str(ffmpeg_root),
                    "FM_FFMPEG_BACKUP": str(ffmpeg_backup),
                    "FM_FRESH_CURRENT": str(fresh_root),
                    "FM_MARKER": str(marker_path),
                },
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(
                (python_root / "identity.txt").read_bytes(),
                b"old-python",
            )
            self.assertEqual(
                (ffmpeg_root / "identity.txt").read_bytes(),
                b"old-ffmpeg",
            )
            self.assertFalse(python_backup.exists())
            self.assertFalse(ffmpeg_backup.exists())
            self.assertFalse(fresh_root.exists())
            self.assertEqual(
                json.loads(marker_path.read_text(encoding="utf-8-sig")),
                {"schema": 8, "state": "committed"},
            )
            self.assertEqual(user_sentinel.read_bytes(), b"preserve-user-data")
            self.assertEqual(model_sentinel.read_bytes(), b"preserve-models")
            self.assertEqual(
                list(python_root.glob(".framemend-portable-runtime.json.tmp.*")),
                [],
            )

    def test_runtime_rollback_failure_preserves_backup_and_restores_other_root(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "portable"
            root.mkdir()
            python_root = root / "python"
            python_root.write_bytes(b"not-a-directory")
            python_backup = root / ".fmold"
            python_backup.mkdir()
            (python_backup / "identity.txt").write_bytes(b"old-python")
            ffmpeg_root = root / "ffmpeg"
            ffmpeg_root.mkdir()
            (ffmpeg_root / "identity.txt").write_bytes(b"new-ffmpeg")
            ffmpeg_backup = root / "ffmpeg.previous.fixture"
            ffmpeg_backup.mkdir()
            (ffmpeg_backup / "identity.txt").write_bytes(b"old-ffmpeg")

            result = self._run_runtime_transaction_helpers(
                root,
                (
                    "Restore-PromotedRuntimeSet "
                    "-PythonPromoted $true "
                    "-PythonPath $env:FM_PYTHON_CURRENT "
                    "-PythonBackupPath $env:FM_PYTHON_BACKUP "
                    "-FfmpegPromoted $true "
                    "-FfmpegPath $env:FM_FFMPEG_CURRENT "
                    "-FfmpegBackupPath $env:FM_FFMPEG_BACKUP"
                ),
                environment={
                    "FM_PYTHON_CURRENT": str(python_root),
                    "FM_PYTHON_BACKUP": str(python_backup),
                    "FM_FFMPEG_CURRENT": str(ffmpeg_root),
                    "FM_FFMPEG_BACKUP": str(ffmpeg_backup),
                },
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Private Python runtime", result.stderr)
            self.assertEqual(python_root.read_bytes(), b"not-a-directory")
            self.assertEqual(
                (python_backup / "identity.txt").read_bytes(),
                b"old-python",
            )
            self.assertEqual(
                (ffmpeg_root / "identity.txt").read_bytes(),
                b"old-ffmpeg",
            )
            self.assertFalse(ffmpeg_backup.exists())

    def test_atomic_runtime_marker_failure_preserves_old_marker_and_cleans_temp(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "portable"
            python_root = root / "python"
            python_root.mkdir(parents=True)
            marker_path = python_root / ".framemend-portable-runtime.json"
            old_marker = b'{"schema":7,"state":"old"}\n'
            marker_path.write_bytes(old_marker)
            replace_backup = Path(str(marker_path) + ".replace-backup")
            replace_backup.mkdir()

            result = self._run_runtime_transaction_helpers(
                root,
                (
                    "$marker=[ordered]@{schema=8;state='new'};"
                    "Write-RuntimeMarkerAtomically "
                    "-Path $env:FM_MARKER -Marker $marker"
                ),
                environment={"FM_MARKER": str(marker_path)},
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(marker_path.read_bytes(), old_marker)
            self.assertTrue(replace_backup.is_dir())
            self.assertEqual(
                list(python_root.glob(".framemend-portable-runtime.json.tmp.*")),
                [],
            )

    def test_runtime_commit_and_rollback_order_is_explicit(self):
        bootstrap = BOOTSTRAP.read_text(encoding="utf-8")
        budget_check = bootstrap.index(
            "[void](Assert-PortableRootPathBudget -Path $rootPath)"
        )
        first_directory_create = bootstrap.index(
            "New-Item -ItemType Directory -Path $safeDirectory",
            budget_check,
        )
        transaction_start = bootstrap.index("$pythonBackupPath = $null")
        rotation = bootstrap.index(
            "$pythonBackupPath = Preserve-ImmediatePreviousRuntime",
            transaction_start,
        )
        promotion = bootstrap.index(
            "Move-Item -LiteralPath $pythonInstalling -Destination $pythonRoot",
            rotation,
        )
        preflight = bootstrap.index(
            "Invoke-Checked -Executable $finalPython",
            transaction_start,
        )
        launcher_smoke = bootstrap.index(
            'Join-Path $pythonRoot "Scripts\\gradio.exe"',
            preflight,
        )
        marker_commit = bootstrap.index(
            "Write-RuntimeMarkerAtomically -Path $runtimeMarker",
            launcher_smoke,
        )
        committed = bootstrap.index(
            "$runtimeCommitCompleted = $true",
            marker_commit,
        )
        rollback = bootstrap.index(
            "Restore-PromotedRuntimeSet",
            committed,
        )
        ffmpeg_cleanup = bootstrap.index(
            "if ($runtimeCommitCompleted -and $null -ne $ffmpegBackupPath)",
            rollback,
        )
        self.assertLess(budget_check, first_directory_create)
        self.assertLess(first_directory_create, transaction_start)
        self.assertLess(transaction_start, rotation)
        self.assertLess(rotation, promotion)
        self.assertLess(transaction_start, preflight)
        self.assertLess(preflight, launcher_smoke)
        self.assertLess(launcher_smoke, marker_commit)
        self.assertLess(marker_commit, committed)
        self.assertLess(committed, rollback)
        self.assertLess(rollback, ffmpeg_cleanup)
        self.assertNotIn(
            "Remove-PortableDirectory -Path $ffmpegBackupPath",
            bootstrap[transaction_start:marker_commit],
        )
        self.assertNotIn(
            "Remove-PortableDirectory -Path $pythonBackupPath",
            bootstrap,
        )

        rotation_start = bootstrap.index(
            "function Preserve-ImmediatePreviousRuntime"
        )
        rotation_end = bootstrap.index(
            "function Restore-PromotedPortableDirectory",
            rotation_start,
        )
        rotation_function = bootstrap[rotation_start:rotation_end]
        self.assertLess(
            rotation_function.index("Remove-PortableDirectory -Path $safePrevious"),
            rotation_function.index(
                "Move-Item -LiteralPath $safeCurrent -Destination $safePrevious"
            ),
        )

        restore_start = bootstrap.index("function Restore-PromotedRuntimeSet")
        restore_end = bootstrap.index(
            "function Write-RuntimeMarkerAtomically",
            restore_start,
        )
        restore_function = bootstrap[restore_start:restore_end]
        self.assertLess(
            restore_function.index("if ($FfmpegPromoted)"),
            restore_function.index("if ($PythonPromoted)"),
        )
        marker_function = bootstrap[
            restore_end:transaction_start
        ]
        self.assertIn("[IO.File]::Replace", marker_function)
        self.assertIn("[IO.File]::Move", marker_function)
        self.assertNotIn(
            "$newMarker | ConvertTo-Json | Set-Content",
            bootstrap,
        )

    def test_launchers_check_contract_before_private_python(self):
        web = WEB_LAUNCHER.read_text(encoding="utf-8")
        cli = CLI_LAUNCHER.read_text(encoding="utf-8")

        web_check = web.index("\nConfirm-PortableRuntime\n")
        web_initialize = web.index("\nInitialize-PortableDirectories\n", web_check)
        web_environment = web.index("\n$env:FRAMEMEND_DATA_DIR", web_initialize)
        web_update = web.index("\nInvoke-PortableUpdateChecker\n", web_check)
        web_preflight = web.index("& $python $preflight", web_update)
        self.assertLess(web_check, web_initialize)
        self.assertLess(web_initialize, web_environment)
        self.assertLess(web_check, web_update)
        self.assertLess(web_update, web_preflight)

        cli_help = cli.index("if ($helpRequested -or $versionRequested)")
        cli_check = cli.index("    Confirm-PortableRuntime", cli_help)
        cli_initialize = cli.index(
            "    Initialize-PortableDirectories", cli_check
        )
        cli_environment = cli.index("    Set-PortableEnvironment", cli_initialize)
        cli_preflight = cli.index("& $python $preflight", cli_check)
        self.assertLess(cli_help, cli_check)
        self.assertLess(cli_check, cli_initialize)
        self.assertLess(cli_initialize, cli_environment)
        self.assertLess(cli_check, cli_preflight)

        for launcher in (web, cli):
            function_start = launcher.index("function Confirm-PortableRuntime")
            function_end = launcher.index("\n}", function_start)
            function = launcher[function_start:function_end]
            self.assertLess(function.index("-CheckCurrent"), function.index("-Force"))
            self.assertIn("$runtimeStatus -ne $runtimeStaleExitCode", function)

    def test_check_current_refuses_a_reparse_private_runtime(self):
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            root, bootstrap = self._make_runtime(temp_path)
            python_root = root / "python"
            shutil.rmtree(python_root)
            external = temp_path / "external-python"
            external.mkdir()
            sentinel = external / "sentinel.txt"
            sentinel.write_bytes(b"must-not-be-touched")
            junction = subprocess.run(
                [
                    "powershell.exe",
                    "-NoLogo",
                    "-NoProfile",
                    "-Command",
                    (
                        "$ErrorActionPreference='Stop'; "
                        "New-Item -ItemType Junction -Path $env:FM_TEST_LINK "
                        "-Target $env:FM_TEST_TARGET | Out-Null"
                    ),
                ],
                env={
                    **os.environ,
                    "FM_TEST_LINK": str(python_root),
                    "FM_TEST_TARGET": str(external),
                },
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=20,
                check=False,
            )
            if junction.returncode != 0:
                self.skipTest("Windows junction creation is unavailable")
            try:
                refused = self._check(root, bootstrap)
                self.assertNotEqual(refused.returncode, 0)
                self.assertIn(
                    "reparse point",
                    (refused.stdout + refused.stderr).lower(),
                )
                self.assertEqual(sentinel.read_bytes(), b"must-not-be-touched")
            finally:
                python_root.rmdir()

    def test_web_launcher_refuses_reparse_data_root_before_writing(self):
        with tempfile.TemporaryDirectory() as temp:
            temp_path = Path(temp)
            root = temp_path / "portable"
            scripts = root / "scripts" / "portable"
            scripts.mkdir(parents=True)
            shutil.copy2(WEB_LAUNCHER, scripts / WEB_LAUNCHER.name)
            (root / "gradio_app.py").write_text("raise AssertionError\n")
            (scripts / "bootstrap_windows.ps1").write_text(
                "param([string]$Root, [switch]$CheckCurrent, [switch]$Force)\n"
                "if ($CheckCurrent) { exit 0 }\n"
                "throw 'bootstrap must not run'\n",
                encoding="utf-8",
            )
            external = temp_path / "external-data"
            external.mkdir()
            sentinel = external / "sentinel.txt"
            sentinel.write_bytes(b"must-not-be-touched")
            data_root = root / "user_data"
            junction = subprocess.run(
                [
                    "powershell.exe",
                    "-NoLogo",
                    "-NoProfile",
                    "-Command",
                    (
                        "$ErrorActionPreference='Stop'; "
                        "New-Item -ItemType Junction -Path $env:FM_TEST_LINK "
                        "-Target $env:FM_TEST_TARGET | Out-Null"
                    ),
                ],
                env={
                    **os.environ,
                    "FM_TEST_LINK": str(data_root),
                    "FM_TEST_TARGET": str(external),
                },
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=20,
                check=False,
            )
            if junction.returncode != 0:
                self.skipTest("Windows junction creation is unavailable")
            try:
                launched = subprocess.run(
                    [
                        "powershell.exe",
                        "-NoLogo",
                        "-NoProfile",
                        "-ExecutionPolicy",
                        "Bypass",
                        "-File",
                        str(scripts / WEB_LAUNCHER.name),
                    ],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=20,
                    check=False,
                )
                self.assertNotEqual(launched.returncode, 0)
                self.assertIn(
                    "reparse point",
                    (launched.stdout + launched.stderr).lower(),
                )
                self.assertEqual(sentinel.read_bytes(), b"must-not-be-touched")
                self.assertEqual(
                    {path.name for path in external.iterdir()},
                    {"sentinel.txt"},
                )
            finally:
                data_root.rmdir()

    def test_bootstrap_and_preflight_derive_torch_identity_from_release_lock(self):
        bootstrap = BOOTSTRAP.read_text(encoding="utf-8")
        preflight = (ROOT / "scripts" / "portable" / "preflight.py").read_text(
            encoding="utf-8"
        )

        self.assertIn("Get-LockedRequirementVersion", bootstrap)
        self.assertIn("Get-LockedTorchIndex", bootstrap)
        self.assertNotIn('$torchVersion = "2.13.0"', bootstrap)
        self.assertNotIn('$torchvisionVersion = "0.28.0"', bootstrap)
        self.assertIn("_cuda_version_from_torch_build", preflight)
        self.assertNotIn("PACKAGE_VERSIONS", preflight)
        self.assertNotIn('startswith("2.13.0")', preflight)
        self.assertNotIn('startswith(\n        "0.28.0"', preflight)

    def test_every_direct_portable_requirement_is_resolved_by_the_lock(self):
        pattern = re.compile(r"^([A-Za-z0-9_.-]+)==([^\\\s]+)")

        def parse(path: Path) -> dict[str, str]:
            versions: dict[str, str] = {}
            for line in path.read_text(encoding="utf-8").splitlines():
                match = pattern.match(line)
                if match is not None:
                    normalized = re.sub(r"[-_.]+", "-", match.group(1)).lower()
                    versions[normalized] = match.group(2)
            return versions

        direct = parse(ROOT / "requirements-portable-windows.in")
        locked = parse(ROOT / "requirements-portable-windows.txt")
        self.assertTrue(direct)
        for name, version in direct.items():
            with self.subTest(distribution=name):
                self.assertIn(name, locked)
                self.assertEqual(locked[name].split("+", 1)[0], version)

    def test_security_refresh_targets_are_explicit_and_exact(self):
        pattern = re.compile(r"^([A-Za-z0-9_.-]+)==([^\\\s]+)")

        def parse_lines(lines: list[str]) -> dict[str, str]:
            versions: dict[str, str] = {}
            for line in lines:
                match = pattern.match(line)
                if match is not None:
                    normalized = re.sub(r"[-_.]+", "-", match.group(1)).lower()
                    versions[normalized] = match.group(2)
            return versions

        expected_direct = {
            "diffusers": "0.40.0",
            "fastapi": "0.141.1",
            "gradio": "6.25.0",
            "pillow": "12.3.0",
            "requests": "2.34.2",
            "setuptools": "84.0.0",
            "starlette": "1.6.0",
            "torch": "2.13.0",
            "torchvision": "0.28.0",
        }
        direct = parse_lines(
            (ROOT / "requirements-portable-windows.in")
            .read_text(encoding="utf-8")
            .splitlines()
        )
        locked = parse_lines(
            (ROOT / "requirements-portable-windows.txt")
            .read_text(encoding="utf-8")
            .splitlines()
        )
        project = tomllib.loads(
            (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        )
        project_dependencies = parse_lines(project["project"]["dependencies"])
        self.assertEqual(project["project"]["requires-python"], ">=3.12,<3.14")
        self.assertEqual(
            (ROOT / ".python-version").read_text(encoding="utf-8").strip(),
            "3.13.15",
        )
        bootstrap = BOOTSTRAP.read_text(encoding="utf-8")
        preflight = (ROOT / "scripts" / "portable" / "preflight.py").read_text(
            encoding="utf-8"
        )
        self.assertIn('$pythonVersion = "3.13.15"', bootstrap)
        self.assertIn("sys.version_info[:3] != (3, 13, 15)", preflight)

        for name, version in expected_direct.items():
            with self.subTest(distribution=name):
                self.assertEqual(direct.get(name), version)
                self.assertEqual(project_dependencies.get(name), version)
                self.assertEqual(locked[name].split("+", 1)[0], version)

        self.assertEqual(locked["torch"], "2.13.0+cu130")
        self.assertEqual(locked["torchvision"], "0.28.0+cu130")

    @unittest.skipUnless(shutil.which("uv"), "uv is required for lock parity")
    def test_uv_and_portable_locks_match_for_windows_python_313(self):
        exported = subprocess.run(
            [
                shutil.which("uv") or "uv",
                "export",
                "--frozen",
                "--no-hashes",
                "--no-header",
                "--no-emit-project",
                "--no-dev",
                "--python",
                sys.executable,
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=60,
            check=False,
        )
        self.assertEqual(
            exported.returncode,
            0,
            exported.stdout + exported.stderr,
        )

        marker_environment = default_environment()
        marker_environment.update(
            {
                "implementation_name": "cpython",
                "implementation_version": "3.13.15",
                "os_name": "nt",
                "platform_machine": "AMD64",
                "platform_python_implementation": "CPython",
                "platform_system": "Windows",
                "python_full_version": "3.13.15",
                "python_version": "3.13",
                "sys_platform": "win32",
                "extra": "",
            }
        )
        source_versions: dict[str, str] = {}
        for line in exported.stdout.splitlines():
            if not line or line[0].isspace() or line.startswith("#"):
                continue
            requirement = Requirement(line)
            if (
                requirement.marker is not None
                and not requirement.marker.evaluate(marker_environment)
            ):
                continue
            exact_versions = [
                specifier.version
                for specifier in requirement.specifier
                if specifier.operator == "=="
            ]
            self.assertEqual(exact_versions, exact_versions[:1], line)
            self.assertEqual(len(exact_versions), 1, line)
            name = canonicalize_name(requirement.name)
            if name in source_versions:
                self.assertEqual(source_versions[name], exact_versions[0], line)
            source_versions[name] = exact_versions[0]

        portable_versions: dict[str, str] = {}
        portable_pattern = re.compile(r"^([A-Za-z0-9_.-]+)==([^\\\s]+)")
        for line in (
            ROOT / "requirements-portable-windows.txt"
        ).read_text(encoding="utf-8").splitlines():
            match = portable_pattern.match(line)
            if match is not None:
                portable_versions[canonicalize_name(match.group(1))] = match.group(2)

        self.assertEqual(len(portable_versions), 91)
        self.assertEqual(source_versions, portable_versions)


if __name__ == "__main__":
    unittest.main()
