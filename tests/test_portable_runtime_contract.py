from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOTSTRAP = ROOT / "scripts" / "portable" / "bootstrap_windows.ps1"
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
        (python_root / "python312._pth").write_text(
            "python312.zip\n.\n..\nLib\\site-packages\nimport site\n",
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
            "runtime_schema": 8,
            "created_utc": "2026-08-08T12:00:00.0000000Z",
            "python": "3.12.10",
            "python_archive": "python-3.12.10-embed-amd64.zip",
            "python_archive_sha256": (
                "4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3"
            ),
            "pip": "26.1.2",
            "pip_wheel": "pip-26.1.2-py3-none-any.whl",
            "pip_wheel_sha256": (
                "382ff9f685ee3bc25864f820aa50505825f10f5458ffff07e30a6d96e5715cab"
            ),
            "torch": "2.12.1+cu132",
            "torchvision": "0.27.1+cu132",
            "torch_index": "https://download.pytorch.org/whl/cu132",
            "requirements_sha256": _sha256_bytes(requirements),
            "ffmpeg_asset": "ffmpeg-N-125773-g7002e01c19-win64-gpl.zip",
            "ffmpeg_asset_size": 168740859,
            "ffmpeg_digest": (
                "sha256:7b4bba1c917d2eb6528726cd1c1c4002af6e0c5b5a68271ed703fe28f15626a7"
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

    def test_check_current_is_no_python_and_detects_schema_and_lock_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            root, bootstrap = self._make_runtime(Path(temp))

            current = self._check(root, bootstrap)
            self.assertEqual(current.returncode, 0, current.stdout + current.stderr)
            self.assertIn("runtime contract is current", current.stdout)

            marker_path = root / "python" / ".framemend-portable-runtime.json"
            marker = json.loads(marker_path.read_text(encoding="utf-8"))
            marker["runtime_schema"] = 7
            marker_path.write_text(json.dumps(marker), encoding="utf-8")
            stale_schema = self._check(root, bootstrap)
            self.assertEqual(stale_schema.returncode, STALE_EXIT_CODE)
            self.assertIn("runtime_schema", stale_schema.stdout)

            marker["runtime_schema"] = 8
            marker_path.write_text(json.dumps(marker), encoding="utf-8")
            lock_path = root / "requirements-portable-windows.txt"
            lock_text = lock_path.read_text(encoding="utf-8")
            self.assertIn("torch==2.12.1+cu132", lock_text)
            lock_path.write_text(
                lock_text.replace(
                    "torch==2.12.1+cu132",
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
        self.assertNotIn('$torchVersion = "2.12.1"', bootstrap)
        self.assertNotIn('$torchvisionVersion = "0.27.1"', bootstrap)
        self.assertIn("_cuda_version_from_torch_build", preflight)
        self.assertNotIn("PACKAGE_VERSIONS", preflight)
        self.assertNotIn('startswith("2.12.1")', preflight)
        self.assertNotIn('startswith(\n        "0.27.1"', preflight)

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


if __name__ == "__main__":
    unittest.main()
