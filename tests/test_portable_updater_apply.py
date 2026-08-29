"""Bounded Windows integration tests for the portable update transaction.

These tests exercise only temporary files and the detached PowerShell applier.
They do not contact GitHub, initialize CUDA, download models, or launch the app.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from collections.abc import Mapping
from pathlib import Path

from scripts.portable.generate_update_metadata import (
    LAUNCHER_FILES,
    generate_update_metadata,
)

OLD_VERSION = "0.1.0-rc.13"
NEW_VERSION = "0.1.0-rc.14"
OLD_COMMIT = "1" * 40
NEW_COMMIT = "2" * 40
PRODUCT = "framemend-portable"


def _json_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _write_file(path: Path, value: str | bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(value, bytes):
        path.write_bytes(value)
    else:
        path.write_text(value, encoding="utf-8")


def _write_portable_stage(
    stage: Path,
    *,
    version: str,
    source_commit: str,
    payloads: Mapping[str, str | bytes] | None = None,
    legacy_versioned_root: bool = False,
) -> tuple[bytes, bytes]:
    """Create a minimal but genuine updater-aware starter-stage inventory."""

    release_tag = f"windows-cuda-v{version}"
    expected_name = (
        f"FrameMend-Portable-Windows-CUDA-v{version}"
        if legacy_versioned_root
        else "FM"
    )
    if stage.name != expected_name:
        raise AssertionError(f"test stage must be named {expected_name}")
    stage.mkdir(parents=True, exist_ok=True)

    portable_build = {
        "build_schema": 6,
        "application_version": version,
        "release_tag": release_tag,
        "source_commit": source_commit,
        "package_flavor": "starter",
        "release_eligible": True,
        "updater_schema": 1 if legacy_versioned_root else 2,
        "updater_aware": True,
        "update_channel": "preview" if legacy_versioned_root else "stable",
        "update_repository": "andreipemberton/framemend-portable",
        "immutable_release_required": True,
        "update_manifest": "UPDATE_MANIFEST.json",
        "commit_marker_file": "launcher.dat",
        "private_roots": ["user_data", "models", "python", "ffmpeg"],
        "launcher_files": [*LAUNCHER_FILES, "launcher.dat"],
    }
    _write_file(stage / "PORTABLE_BUILD.json", _json_bytes(portable_build))
    _write_file(stage / "THIRD_PARTY_NOTICES.md", "test notices\n")
    _write_file(stage / "THIRD_PARTY_COMPONENTS.json", "{}\n")
    _write_file(stage / "ASSET_PROVENANCE.json", "{}\n")
    for relative in LAUNCHER_FILES:
        _write_file(
            stage / Path(*relative.split("/")),
            f"test launcher {version}: {relative}\n",
        )
    for relative, value in (payloads or {}).items():
        _write_file(stage / Path(*relative.split("/")), value)

    if legacy_versioned_root:
        records = []
        for path in sorted(
            candidate for candidate in stage.rglob("*") if candidate.is_file()
        ):
            relative = path.relative_to(stage).as_posix()
            payload = path.read_bytes()
            records.append(
                {
                    "path": relative,
                    "size": len(payload),
                    "sha256": hashlib.sha256(payload).hexdigest(),
                }
            )
        manifest = {
            "schema": 1,
            "product": PRODUCT,
            "version": version,
            "release_tag": release_tag,
            "source_commit": source_commit,
            "archive_root": expected_name,
            "minimum_updater_schema": 1,
            "files": records,
            "delete": [],
        }
        manifest_path = stage / "UPDATE_MANIFEST.json"
        manifest_path.write_bytes(_json_bytes(manifest))
        launcher = {
            "schema": 1,
            "product": PRODUCT,
            "application_version": version,
            "release_tag": release_tag,
            "source_commit": source_commit,
            "update_manifest_sha256": hashlib.sha256(
                manifest_path.read_bytes()
            ).hexdigest(),
            "updater_schema": 1,
        }
        launcher_path = stage / "launcher.dat"
        launcher_path.write_bytes(_json_bytes(launcher))
    else:
        manifest_path, launcher_path = generate_update_metadata(
            stage,
            application_version=version,
            release_tag=release_tag,
            source_commit=source_commit,
        )
    return manifest_path.read_bytes(), launcher_path.read_bytes()


def _add_private_sentinels(root: Path) -> dict[str, bytes]:
    sentinels = {
        "user_data/preferences.json": b'{"theme":"local"}\n',
        "user_data/gradio_outputs/finished.mp4": b"user output",
        "models/detector/weights.pt": b"private model",
        "python/python.exe": b"private embedded Python",
        "python.previous.20260808/python.exe": b"previous private Python",
        ".fmold/python.exe": b"immediate previous Python",
        "ffmpeg/bin/ffmpeg.exe": b"private FFmpeg",
        "ffmpeg.previous.20260808/ffmpeg.exe": b"previous private FFmpeg",
        ".fm-py/staged.txt": b"current Python staging",
        ".framemend-python.installing/staged.txt": b"unfinished Python staging",
        ".framemend-ffmpeg.installing/staged.txt": b"unfinished FFmpeg staging",
    }
    for relative, value in sentinels.items():
        _write_file(root / Path(*relative.split("/")), value)
    return sentinels


def _assert_files_equal(
    testcase: unittest.TestCase,
    root: Path,
    expected: Mapping[str, bytes],
) -> None:
    for relative, value in expected.items():
        with testcase.subTest(relative=relative):
            testcase.assertEqual(
                (root / Path(*relative.split("/"))).read_bytes(),
                value,
            )


@unittest.skipUnless(sys.platform == "win32", "Windows updater integration")
class PortableUpdaterApplyIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.repository_root = Path(__file__).resolve().parent.parent
        cls.applier = (
            cls.repository_root / "scripts" / "portable" / "apply_update_windows.ps1"
        )
        cls.powershell = shutil.which("powershell.exe") or shutil.which("powershell")
        if cls.powershell is None:
            raise unittest.SkipTest("Windows PowerShell is unavailable")

    def _installed_root(
        self,
        base: Path,
        *,
        payloads: Mapping[str, str | bytes] | None = None,
    ) -> Path:
        root = base / f"FrameMend-Portable-Windows-CUDA-v{OLD_VERSION}"
        _write_portable_stage(
            root,
            version=OLD_VERSION,
            source_commit=OLD_COMMIT,
            payloads=payloads,
            legacy_versioned_root=True,
        )
        return root

    def _update_stage(
        self,
        root: Path,
        *,
        transaction_name: str,
        payloads: Mapping[str, str | bytes] | None = None,
    ) -> tuple[Path, Path]:
        transaction = root / "user_data" / "updates" / transaction_name
        stage = (
            transaction
            / "p"
            / "FM"
        )
        _write_portable_stage(
            stage,
            version=NEW_VERSION,
            source_commit=NEW_COMMIT,
            payloads=payloads,
        )
        return transaction, stage

    def _run_apply(
        self,
        root: Path,
        *,
        transaction: Path | None = None,
        stage: Path | None = None,
        recover_journal: Path | None = None,
        no_relaunch: bool = True,
    ) -> subprocess.CompletedProcess[str]:
        command = [
            str(self.powershell),
            "-NoLogo",
            "-NoProfile",
            "-NonInteractive",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(self.applier),
            "-Root",
            str(root),
        ]
        if recover_journal is not None:
            command.extend(["-RecoverJournal", str(recover_journal)])
        else:
            if transaction is None or stage is None:
                raise AssertionError("normal apply requires transaction and stage")
            command.extend(
                [
                    "-StagedRoot",
                    str(stage),
                    "-TransactionRoot",
                    str(transaction),
                    # This is deliberately an impossible signed 32-bit PID.
                    "-WaitProcessIds",
                    "2147483647",
                ]
            )
        if no_relaunch:
            command.append("-NoRelaunch")
        process = subprocess.Popen(
            command,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        try:
            stdout, _ = process.communicate(timeout=45)
        except subprocess.TimeoutExpired:
            process.kill()
            process.communicate()
            raise
        result = subprocess.CompletedProcess(
            command,
            process.returncode,
            stdout=stdout,
            stderr=None,
        )
        result.process_id = process.pid
        return result

    def test_schema2_short_root_updates_to_a_later_short_root(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "FM"
            _write_portable_stage(
                root,
                version="0.1.0-rc.14",
                source_commit="4" * 40,
                payloads={"framemend/current.py": "VALUE = 'rc14'\n"},
            )
            private = _add_private_sentinels(root)
            transaction = root / "user_data" / "updates" / "rc15"
            stage = transaction / "p" / "FM"
            _write_portable_stage(
                stage,
                version="0.1.0-rc.15",
                source_commit="5" * 40,
                payloads={"framemend/current.py": "VALUE = 'rc15'\n"},
            )

            result = self._run_apply(
                root,
                transaction=transaction,
                stage=stage,
            )

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(
                (root / "framemend" / "current.py").read_text(encoding="utf-8"),
                "VALUE = 'rc15'\n",
            )
            installed_manifest = json.loads(
                (root / "UPDATE_MANIFEST.json").read_text(encoding="utf-8")
            )
            installed_launcher = json.loads(
                (root / "launcher.dat").read_text(encoding="utf-8")
            )
            self.assertEqual(installed_manifest["archive_root"], "FM")
            self.assertEqual(installed_manifest["minimum_updater_schema"], 2)
            self.assertEqual(installed_launcher["updater_schema"], 2)
            _assert_files_equal(self, root, private)

    def test_apply_rejects_wrong_incoming_archive_root_without_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = self._installed_root(
                Path(temp_dir),
                payloads={"framemend/current.py": "VALUE = 'old'\n"},
            )
            old_manifest = (root / "UPDATE_MANIFEST.json").read_bytes()
            old_launcher = (root / "launcher.dat").read_bytes()
            transaction, stage = self._update_stage(
                root,
                transaction_name="wrong-archive-root",
                payloads={"framemend/current.py": "VALUE = 'new'\n"},
            )
            manifest_path = stage / "UPDATE_MANIFEST.json"
            launcher_path = stage / "launcher.dat"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["archive_root"] = "FrameMend"
            manifest_path.write_bytes(_json_bytes(manifest))
            launcher = json.loads(launcher_path.read_text(encoding="utf-8"))
            launcher["update_manifest_sha256"] = hashlib.sha256(
                manifest_path.read_bytes()
            ).hexdigest()
            launcher_path.write_bytes(_json_bytes(launcher))

            result = self._run_apply(
                root,
                transaction=transaction,
                stage=stage,
            )

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("archive root", result.stdout.lower())
            self.assertEqual((root / "UPDATE_MANIFEST.json").read_bytes(), old_manifest)
            self.assertEqual((root / "launcher.dat").read_bytes(), old_launcher)
            self.assertEqual(
                (root / "framemend" / "current.py").read_text(encoding="utf-8"),
                "VALUE = 'old'\n",
            )

    def test_apply_rejects_wrong_staged_leaf_without_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = self._installed_root(
                Path(temp_dir),
                payloads={"framemend/current.py": "VALUE = 'old'\n"},
            )
            old_manifest = (root / "UPDATE_MANIFEST.json").read_bytes()
            old_launcher = (root / "launcher.dat").read_bytes()
            transaction, stage = self._update_stage(
                root,
                transaction_name="wrong-staged-leaf",
                payloads={"framemend/current.py": "VALUE = 'new'\n"},
            )
            wrong_stage = stage.with_name("FrameMend")
            stage.rename(wrong_stage)

            result = self._run_apply(
                root,
                transaction=transaction,
                stage=wrong_stage,
            )

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("archive root", result.stdout.lower())
            self.assertEqual((root / "UPDATE_MANIFEST.json").read_bytes(), old_manifest)
            self.assertEqual((root / "launcher.dat").read_bytes(), old_launcher)
            self.assertEqual(
                (root / "framemend" / "current.py").read_text(encoding="utf-8"),
                "VALUE = 'old'\n",
            )

    def test_successful_apply_relaunches_once_into_committed_new_contract(self) -> None:
        """Exercise the real post-transaction ``run.bat`` relaunch path.

        The replacement launcher is a deterministic probe rather than the real
        GPU/Web UI launcher, so this remains isolated, offline, and CUDA-free.
        It records the committed metadata and private-Python identity that the
        restarted process actually observes.
        """

        probe_relative = "scripts/portable/relaunch_probe.ps1"
        probe_script = r'''param(
    [Parameter(Mandatory = $true)][string]$Root
)
$ErrorActionPreference = "Stop"
$rootPath = [IO.Path]::GetFullPath($Root)
function Get-ProbeSha256 {
    param([Parameter(Mandatory = $true)][string]$Path)
    $stream = [IO.File]::OpenRead($Path)
    $sha = [Security.Cryptography.SHA256]::Create()
    try {
        return ([BitConverter]::ToString($sha.ComputeHash($stream))).Replace("-", "").ToLowerInvariant()
    } finally {
        $sha.Dispose()
        $stream.Dispose()
    }
}
$launcher = Get-Content -LiteralPath (Join-Path $rootPath "launcher.dat") -Raw |
    ConvertFrom-Json
$build = Get-Content -LiteralPath (Join-Path $rootPath "PORTABLE_BUILD.json") -Raw |
    ConvertFrom-Json
$record = [ordered]@{
    process_id = $PID
    application_version = [string]$launcher.application_version
    source_commit = [string]$launcher.source_commit
    portable_version = [string]$build.application_version
    portable_source_commit = [string]$build.source_commit
    update_check = [string]$env:FRAMEMEND_UPDATE_CHECK
    working_directory = [IO.Path]::GetFullPath([Environment]::CurrentDirectory)
    python_sha256 = Get-ProbeSha256 -Path (Join-Path $rootPath "python\python.exe")
    run_bat_sha256 = Get-ProbeSha256 -Path (Join-Path $rootPath "run.bat")
}
$probePath = Join-Path $rootPath "user_data\updates\relaunch-probe.jsonl"
[IO.Directory]::CreateDirectory((Split-Path -Parent $probePath)) | Out-Null
[IO.File]::AppendAllText(
    $probePath,
    (($record | ConvertTo-Json -Compress) + [Environment]::NewLine),
    (New-Object Text.UTF8Encoding($false))
)
Start-Sleep -Milliseconds 300
'''
        run_batch = r'''@echo off
setlocal
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "%~dp0scripts\portable\relaunch_probe.ps1" -Root "%~dp0." >> "%~dp0user_data\updates\relaunch-probe-output.log" 2>&1
exit /b %ERRORLEVEL%
'''

        with tempfile.TemporaryDirectory() as temp_dir:
            root = self._installed_root(
                Path(temp_dir),
                payloads={
                    "framemend/current.py": "VALUE = 'old'\n",
                    "run.bat": "@echo off\r\nexit /b 91\r\n",
                },
            )
            private = _add_private_sentinels(root)
            old_run_hash = hashlib.sha256((root / "run.bat").read_bytes()).hexdigest()
            transaction, stage = self._update_stage(
                root,
                transaction_name="apply-and-relaunch",
                payloads={
                    "framemend/current.py": "VALUE = 'new'\n",
                    "run.bat": run_batch,
                    probe_relative: probe_script,
                },
            )
            expected_run_hash = hashlib.sha256((stage / "run.bat").read_bytes()).hexdigest()

            result = self._run_apply(
                root,
                transaction=transaction,
                stage=stage,
                no_relaunch=False,
            )

            self.assertEqual(result.returncode, 0, result.stdout)
            probe_path = root / "user_data" / "updates" / "relaunch-probe.jsonl"
            deadline = time.monotonic() + 10
            while not probe_path.exists() and time.monotonic() < deadline:
                time.sleep(0.05)
            probe_output_path = (
                root / "user_data" / "updates" / "relaunch-probe-output.log"
            )
            probe_output = (
                probe_output_path.read_text(encoding="utf-8", errors="replace")
                if probe_output_path.exists()
                else "<no probe output>"
            )
            self.assertTrue(
                probe_path.exists(),
                f"{result.stdout}\nRelaunch probe output:\n{probe_output}",
            )
            time.sleep(1)
            records = [
                json.loads(line)
                for line in probe_path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            self.assertEqual(len(records), 1, records)
            record = records[0]
            self.assertGreater(record["process_id"], 0)
            self.assertEqual(record["application_version"], NEW_VERSION)
            self.assertEqual(record["source_commit"], NEW_COMMIT)
            self.assertEqual(record["portable_version"], NEW_VERSION)
            self.assertEqual(record["portable_source_commit"], NEW_COMMIT)
            self.assertEqual(record["update_check"], "never")
            self.assertEqual(
                Path(record["working_directory"]),
                root.resolve(),
            )
            self.assertEqual(
                record["python_sha256"],
                hashlib.sha256(private["python/python.exe"]).hexdigest(),
            )
            self.assertEqual(record["run_bat_sha256"], expected_run_hash)
            self.assertNotEqual(record["run_bat_sha256"], old_run_hash)
            self.assertEqual(
                (root / "framemend" / "current.py").read_text(encoding="utf-8"),
                "VALUE = 'new'\n",
            )
            _assert_files_equal(self, root, private)
            journal = json.loads(
                (transaction / "update-journal.json").read_text(encoding="utf-8-sig")
            )
            self.assertEqual(journal["phase"], "applied")
            self.assertEqual(journal["operations"][-1]["path"], "launcher.dat")
            try:
                os.kill(record["process_id"], 0)
            except OSError:
                pass
            else:
                self.fail(f"relaunch probe PID still exists: {record['process_id']}")

            evidence_path = os.environ.get("FRAMEMEND_UPDATER_TEST_EVIDENCE", "")
            if evidence_path:
                installed_launcher = json.loads(
                    (root / "launcher.dat").read_text(encoding="utf-8")
                )
                evidence = {
                    "applier_process_id": result.process_id,
                    "relaunch_process_id": record["process_id"],
                    "before": {
                        "application_version": OLD_VERSION,
                        "source_commit": OLD_COMMIT,
                        "run_bat_sha256": old_run_hash,
                    },
                    "after": {
                        "application_version": installed_launcher[
                            "application_version"
                        ],
                        "source_commit": installed_launcher["source_commit"],
                        "run_bat_sha256": record["run_bat_sha256"],
                        "update_check": record["update_check"],
                        "working_directory": record["working_directory"],
                    },
                    "private_root_sha256": {
                        relative: hashlib.sha256(value).hexdigest()
                        for relative, value in sorted(private.items())
                    },
                    "relaunch_record_count": len(records),
                    "relaunch_process_exited": True,
                    "journal_phase": journal["phase"],
                    "journal_final_operation": journal["operations"][-1]["path"],
                }
                _write_file(Path(evidence_path), _json_bytes(evidence))

    def test_transactional_apply_preserves_private_roots_and_commits_marker_last(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = self._installed_root(
                Path(temp_dir),
                payloads={
                    "framemend/current.py": "VALUE = 'old'\n",
                    "framemend/stale.py": "STALE = True\n",
                },
            )
            private = _add_private_sentinels(root)
            _write_file(root / "LOCAL_NOTES.txt", "keep this local file\n")
            transaction, stage = self._update_stage(
                root,
                transaction_name="apply-success",
                payloads={
                    "framemend/current.py": "VALUE = 'new'\n",
                    "framemend/new_feature.py": "ENABLED = True\n",
                },
            )
            old_manifest = json.loads(
                (root / "UPDATE_MANIFEST.json").read_text(encoding="utf-8")
            )
            old_launcher = json.loads(
                (root / "launcher.dat").read_text(encoding="utf-8")
            )
            incoming_manifest = json.loads(
                (stage / "UPDATE_MANIFEST.json").read_text(encoding="utf-8")
            )
            self.assertEqual(
                old_manifest["archive_root"],
                f"FrameMend-Portable-Windows-CUDA-v{OLD_VERSION}",
            )
            self.assertEqual(old_manifest["minimum_updater_schema"], 1)
            self.assertEqual(old_launcher["updater_schema"], 1)
            self.assertEqual(incoming_manifest["archive_root"], "FM")
            self.assertEqual(incoming_manifest["minimum_updater_schema"], 2)

            result = self._run_apply(
                root,
                transaction=transaction,
                stage=stage,
            )

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(
                (root / "framemend" / "current.py").read_text(encoding="utf-8"),
                "VALUE = 'new'\n",
            )
            self.assertEqual(
                (root / "framemend" / "new_feature.py").read_text(encoding="utf-8"),
                "ENABLED = True\n",
            )
            self.assertFalse((root / "framemend" / "stale.py").exists())
            self.assertEqual(
                (root / "LOCAL_NOTES.txt").read_text(encoding="utf-8"),
                "keep this local file\n",
            )
            _assert_files_equal(self, root, private)

            installed_manifest = (root / "UPDATE_MANIFEST.json").read_bytes()
            installed_launcher = json.loads(
                (root / "launcher.dat").read_text(encoding="utf-8")
            )
            self.assertEqual(
                installed_manifest, (stage / "UPDATE_MANIFEST.json").read_bytes()
            )
            self.assertEqual(
                installed_launcher["application_version"],
                NEW_VERSION,
            )
            self.assertEqual(
                installed_launcher["update_manifest_sha256"],
                hashlib.sha256(installed_manifest).hexdigest(),
            )

            journal = json.loads(
                (transaction / "update-journal.json").read_text(encoding="utf-8-sig")
            )
            self.assertEqual(journal["phase"], "applied")
            self.assertGreater(len(journal["operations"]), 1)
            self.assertEqual(journal["operations"][-1]["path"], "launcher.dat")
            self.assertFalse((root / "user_data" / "updates" / ".apply.lock").exists())

    def test_unknown_local_file_collision_is_refused_without_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = self._installed_root(
                Path(temp_dir),
                payloads={"framemend/current.py": "VALUE = 'old'\n"},
            )
            private = _add_private_sentinels(root)
            unknown = root / "extensions" / "local_plugin.py"
            _write_file(unknown, "USER_VALUE = 1\n")
            old_manifest = (root / "UPDATE_MANIFEST.json").read_bytes()
            old_launcher = (root / "launcher.dat").read_bytes()
            transaction, stage = self._update_stage(
                root,
                transaction_name="unknown-collision",
                payloads={
                    "framemend/current.py": "VALUE = 'new'\n",
                    "extensions/local_plugin.py": "RELEASE_VALUE = 2\n",
                },
            )

            result = self._run_apply(
                root,
                transaction=transaction,
                stage=stage,
            )

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("unknown local file", result.stdout.lower())
            self.assertEqual(unknown.read_text(encoding="utf-8"), "USER_VALUE = 1\n")
            self.assertEqual(
                (root / "framemend" / "current.py").read_text(encoding="utf-8"),
                "VALUE = 'old'\n",
            )
            self.assertEqual((root / "UPDATE_MANIFEST.json").read_bytes(), old_manifest)
            self.assertEqual((root / "launcher.dat").read_bytes(), old_launcher)
            _assert_files_equal(self, root, private)
            self.assertFalse((transaction / "update-journal.json").exists())
            self.assertFalse((root / "user_data" / "updates" / ".apply.lock").exists())

    def test_mid_transaction_failure_rolls_back_every_completed_operation(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = self._installed_root(
                Path(temp_dir),
                payloads={
                    "framemend/current.py": "VALUE = 'old'\n",
                    "zparent": b"this file prevents a child directory\n",
                },
            )
            private = _add_private_sentinels(root)
            old_manifest = json.loads(
                (root / "UPDATE_MANIFEST.json").read_text(encoding="utf-8")
            )
            old_owned = {
                record["path"]: (root / Path(*record["path"].split("/"))).read_bytes()
                for record in old_manifest["files"]
            }
            old_owned["UPDATE_MANIFEST.json"] = (
                root / "UPDATE_MANIFEST.json"
            ).read_bytes()
            old_owned["launcher.dat"] = (root / "launcher.dat").read_bytes()
            transaction, stage = self._update_stage(
                root,
                transaction_name="forced-rollback",
                payloads={
                    "framemend/current.py": "VALUE = 'new'\n",
                    "zparent/child.txt": "cannot be installed\n",
                },
            )

            result = self._run_apply(
                root,
                transaction=transaction,
                stage=stage,
            )

            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn(
                "previous framemend files were restored", result.stdout.lower()
            )
            _assert_files_equal(self, root, old_owned)
            _assert_files_equal(self, root, private)
            self.assertTrue((root / "zparent").is_file())
            self.assertFalse((root / "zparent" / "child.txt").exists())
            journal = json.loads(
                (transaction / "update-journal.json").read_text(encoding="utf-8-sig")
            )
            self.assertEqual(journal["phase"], "rolled-back")
            self.assertTrue(journal["error"])
            self.assertTrue(
                any(
                    operation["path"] == "framemend/current.py"
                    and operation["action"] == "installed"
                    for operation in journal["operations"]
                )
            )
            self.assertFalse((root / "user_data" / "updates" / ".apply.lock").exists())

    def test_interrupted_journal_recovery_restores_operations_in_reverse(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = self._installed_root(
                Path(temp_dir),
                payloads={
                    "framemend/current.py": "VALUE = 'old'\n",
                    "framemend/stale.py": "STALE = True\n",
                },
            )
            private = _add_private_sentinels(root)
            transaction = root / "user_data" / "updates" / "interrupted"
            staged_root = transaction / "python-staged" / "payload"
            staged_root.mkdir(parents=True)
            backup_root = transaction / "backup"

            current = root / "framemend" / "current.py"
            new_file = root / "framemend" / "new_during_update.py"
            stale = root / "framemend" / "stale.py"
            manifest = root / "UPDATE_MANIFEST.json"
            launcher = root / "launcher.dat"
            old_manifest = manifest.read_bytes()
            old_launcher = launcher.read_bytes()
            _write_file(backup_root / "framemend" / "current.py", current.read_bytes())
            _write_file(backup_root / "framemend" / "stale.py", stale.read_bytes())
            _write_file(backup_root / "UPDATE_MANIFEST.json", old_manifest)
            _write_file(backup_root / "launcher.dat", old_launcher)
            _write_file(current, "VALUE = 'partially updated'\n")
            _write_file(new_file, "PARTIAL = True\n")
            stale.unlink()
            _write_file(manifest, '{"partial":"new manifest"}\n')
            _write_file(launcher, '{"partial":"new final marker"}\n')

            operations = [
                {
                    "path": "framemend/current.py",
                    "destination": str(current.resolve()),
                    "backup": str((backup_root / "framemend" / "current.py").resolve()),
                    "existed": True,
                    "action": "installed",
                },
                {
                    "path": "framemend/new_during_update.py",
                    "destination": str(new_file.resolve()),
                    "backup": "",
                    "existed": False,
                    "action": "installed",
                },
                {
                    "path": "framemend/stale.py",
                    "destination": str(stale.resolve()),
                    "backup": str((backup_root / "framemend" / "stale.py").resolve()),
                    "existed": True,
                    "action": "removed-stale",
                },
                {
                    "path": "UPDATE_MANIFEST.json",
                    "destination": str(manifest.resolve()),
                    "backup": str((backup_root / "UPDATE_MANIFEST.json").resolve()),
                    "existed": True,
                    "action": "installed",
                },
                {
                    "path": "launcher.dat",
                    "destination": str(launcher.resolve()),
                    "backup": str((backup_root / "launcher.dat").resolve()),
                    "existed": True,
                    "action": "installed",
                },
            ]
            journal_path = transaction / "update-journal.json"
            journal_path.write_bytes(
                _json_bytes(
                    {
                        "schema": 1,
                        "product": PRODUCT,
                        "phase": "applying",
                        "updated_utc": "2026-08-08T00:00:00+00:00",
                        "root": str(root.resolve()),
                        "staged_root": str(staged_root.resolve()),
                        "operations": operations,
                        "error": "simulated power loss",
                    }
                )
            )

            result = self._run_apply(
                root,
                recover_journal=journal_path,
            )

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(current.read_text(encoding="utf-8"), "VALUE = 'old'\n")
            self.assertFalse(new_file.exists())
            self.assertEqual(stale.read_text(encoding="utf-8"), "STALE = True\n")
            self.assertEqual(manifest.read_bytes(), old_manifest)
            self.assertEqual(launcher.read_bytes(), old_launcher)
            _assert_files_equal(self, root, private)
            recovered = json.loads(journal_path.read_text(encoding="utf-8-sig"))
            self.assertEqual(recovered["phase"], "rolled-back")
            self.assertEqual(recovered["error"], "simulated power loss")
            self.assertFalse((root / "user_data" / "updates" / ".apply.lock").exists())


if __name__ == "__main__":
    unittest.main()
