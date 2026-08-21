from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APPLIER = ROOT / "scripts" / "portable" / "apply_update_windows.ps1"
CHECKER = ROOT / "scripts" / "portable" / "check_update_windows.ps1"
BOOTSTRAP = ROOT / "scripts" / "portable" / "bootstrap_windows.ps1"
BUILDER = ROOT / "scripts" / "portable" / "build_windows_portable.ps1"
LAUNCHERS = (
    "run.bat",
    "framemend-cli.bat",
    "scripts/portable/launch_windows.ps1",
    "scripts/portable/launch_cli_windows.ps1",
    "scripts/portable/check_update_windows.ps1",
    "scripts/portable/apply_update_windows.ps1",
)


def _json_bytes(value: object) -> bytes:
    return (json.dumps(value, indent=2) + "\n").encode()


def _write_metadata(
    root: Path,
    *,
    version: str,
    files: dict[str, bytes],
    delete: tuple[str, ...] = (),
) -> None:
    records = []
    for relative, payload in sorted(files.items()):
        destination = root / Path(relative)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(payload)
        records.append(
            {
                "path": relative.replace("\\", "/"),
                "size": len(payload),
                "sha256": hashlib.sha256(payload).hexdigest(),
            }
        )
    release_tag = f"windows-cuda-v{version}"
    manifest = {
        "schema": 1,
        "product": "framemend-portable",
        "version": version,
        "release_tag": release_tag,
        "source_commit": "a" * 40,
        "archive_root": "FrameMend",
        "minimum_updater_schema": 2,
        "files": records,
        "delete": list(delete),
    }
    manifest_bytes = _json_bytes(manifest)
    (root / "UPDATE_MANIFEST.json").write_bytes(manifest_bytes)
    launcher = {
        "schema": 1,
        "product": "framemend-portable",
        "application_version": version,
        "release_tag": release_tag,
        "source_commit": "a" * 40,
        "updater_schema": 2,
        "update_manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
    }
    (root / "launcher.dat").write_bytes(_json_bytes(launcher))


def _powershell(*arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "powershell.exe",
            "-NoLogo",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            *arguments,
        ],
        text=True,
        capture_output=True,
        timeout=30,
        check=False,
    )


def _write_portable_build(root: Path, *, version: str) -> None:
    (root / "PORTABLE_BUILD.json").write_bytes(
        _json_bytes(
            {
                "build_schema": 6,
                "application_version": version,
                "release_tag": f"windows-cuda-v{version}",
                "update_channel": "prerelease",
                "updater_schema": 2,
                "updater_aware": True,
                "update_repository": "andreipemberton/framemend-portable",
                "immutable_release_required": True,
                "update_manifest": "UPDATE_MANIFEST.json",
                "commit_marker_file": "launcher.dat",
                "source_commit": "a" * 40,
                "package_flavor": "starter",
                "release_eligible": True,
            }
        )
    )


class PortableUpdaterWindowsTests(unittest.TestCase):
    def test_scripts_parse_without_powershell_errors(self) -> None:
        for script in (BOOTSTRAP, CHECKER, APPLIER, BUILDER):
            command = (
                "$tokens=$null;$errors=$null;"
                "[void][Management.Automation.Language.Parser]::ParseFile("
                f"'{script}',[ref]$tokens,[ref]$errors);"
                "if($errors.Count){$errors|%{$_.ToString()};exit 1}"
            )
            result = _powershell("-Command", command)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_checker_enumerates_a_nested_multi_release_response(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            portable = Path(temporary) / "FrameMend"
            portable.mkdir(parents=True)
            _write_metadata(
                portable,
                version="0.1.0-rc.14",
                files={"app.txt": b"installed app"},
            )
            _write_portable_build(portable, version="0.1.0-rc.14")
            (portable / "python").mkdir()
            (portable / "python" / "python.exe").write_bytes(b"test")
            (portable / "framemend").mkdir()
            (portable / "framemend" / "updater.py").write_text(
                "# test updater\n",
                encoding="utf-8",
            )

            checker = str(CHECKER).replace("'", "''")
            root = str(portable).replace("'", "''")
            command = rf"""
$env:FRAMEMEND_UPDATE_CHECK = 'always'
function Get-CimInstance {{
    [CmdletBinding()]
    param(
        [Parameter(Position = 0)][string]$ClassName,
        [string]$Filter
    )
    return @()
}}
function Invoke-RestMethod {{
    [CmdletBinding()]
    param(
        [switch]$UseBasicParsing,
        [string]$Uri,
        [int]$TimeoutSec,
        [hashtable]$Headers
    )
    Write-Host '__MOCK_MULTI_RELEASE_REACHED__'
    $items = [object[]]@(
        [pscustomobject]@{{
            draft = $false
            prerelease = $true
            immutable = $true
            tag_name = 'windows-cuda-v0.1.0-rc.14'
            assets = @()
        }},
        [pscustomobject]@{{
            draft = $false
            prerelease = $true
            immutable = $true
            tag_name = 'windows-cuda-v0.1.0-rc.13'
            assets = @()
        }}
    )
    Write-Output -NoEnumerate $items
}}
& '{checker}' -Root '{root}'
exit $LASTEXITCODE
"""
            result = _powershell("-Command", command)
            combined = result.stdout + result.stderr

            self.assertEqual(result.returncode, 0, combined)
            self.assertIn("__MOCK_MULTI_RELEASE_REACHED__", combined)
            self.assertNotIn("malformed", combined.lower())
            update_log = portable / "user_data" / "updates" / "update.log"
            self.assertFalse(
                update_log.exists(),
                update_log.read_text(encoding="utf-8-sig")
                if update_log.exists()
                else "",
            )
            self.assertTrue(
                (portable / "user_data" / "updates" / "check-state.json").is_file()
            )

    def test_recovery_only_accepts_bound_installed_commit_marker(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            portable = Path(temporary) / "FrameMend"
            portable.mkdir(parents=True)
            _write_metadata(
                portable,
                version="0.1.0-rc.12",
                files={"app.txt": b"installed app"},
            )
            _write_portable_build(portable, version="0.1.0-rc.12")

            result = _powershell(
                "-File",
                str(CHECKER),
                "-Root",
                str(portable),
                "-RecoveryOnly",
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

            launcher_path = portable / "launcher.dat"
            launcher = json.loads(launcher_path.read_text(encoding="utf-8"))
            launcher["update_manifest_sha256"] = "0" * 64
            launcher_path.write_bytes(_json_bytes(launcher))
            rejected = _powershell(
                "-File",
                str(CHECKER),
                "-Root",
                str(portable),
                "-RecoveryOnly",
            )
            self.assertEqual(rejected.returncode, 76, rejected.stdout + rejected.stderr)

    def test_apply_preserves_private_unknown_and_commits_launcher_last(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            portable = Path(temporary) / "FrameMend"
            transaction = portable / "user_data" / "updates" / "txn"
            staged = (
                transaction
                / "python-staged"
                / "FrameMend"
            )
            portable.mkdir(parents=True)
            staged.mkdir(parents=True)

            old_files = {relative: f"old:{relative}".encode() for relative in LAUNCHERS}
            old_files.update({"app.txt": b"old app", "obsolete.txt": b"old obsolete"})
            _write_metadata(portable, version="0.1.0-rc.12", files=old_files)
            new_files = {relative: f"new:{relative}".encode() for relative in LAUNCHERS}
            new_files.update({"app.txt": b"new app"})
            _write_metadata(
                staged,
                version="0.1.0-rc.13",
                files=new_files,
                delete=("obsolete.txt",),
            )
            for private in ("user_data", "models", "python", "ffmpeg"):
                marker = portable / private / "keep.bin"
                marker.parent.mkdir(parents=True, exist_ok=True)
                marker.write_bytes(private.encode())
            (portable / "unknown.txt").write_text("keep me", encoding="utf-8")

            result = _powershell(
                "-File",
                str(APPLIER),
                "-Root",
                str(portable),
                "-StagedRoot",
                str(staged),
                "-TransactionRoot",
                str(transaction),
                "-WaitProcessIds",
                "900001",
                "-NoRelaunch",
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual((portable / "app.txt").read_bytes(), b"new app")
            self.assertFalse((portable / "obsolete.txt").exists())
            self.assertEqual(
                (transaction / "backup" / "obsolete.txt").read_bytes(),
                b"old obsolete",
            )
            self.assertEqual((portable / "unknown.txt").read_text(), "keep me")
            for private in ("user_data", "models", "python", "ffmpeg"):
                self.assertEqual(
                    (portable / private / "keep.bin").read_bytes(),
                    private.encode(),
                )
            journal = json.loads(
                (transaction / "update-journal.json").read_text(encoding="utf-8-sig")
            )
            self.assertEqual(journal["phase"], "applied")
            self.assertEqual(journal["operations"][-1]["path"], "launcher.dat")

    def test_apply_refuses_locally_modified_managed_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            portable = Path(temporary) / "FrameMend"
            transaction = portable / "user_data" / "updates" / "txn"
            staged = transaction / "python-staged" / "payload"
            portable.mkdir(parents=True)
            staged.mkdir(parents=True)
            old_files = {relative: f"old:{relative}".encode() for relative in LAUNCHERS}
            old_files["app.txt"] = b"old app"
            _write_metadata(portable, version="0.1.0-rc.12", files=old_files)
            old_launcher = (portable / "launcher.dat").read_bytes()
            (portable / "app.txt").write_bytes(b"user-local edit")
            new_files = {relative: f"new:{relative}".encode() for relative in LAUNCHERS}
            new_files["app.txt"] = b"new app"
            _write_metadata(staged, version="0.1.0-rc.13", files=new_files)

            result = _powershell(
                "-File",
                str(APPLIER),
                "-Root",
                str(portable),
                "-StagedRoot",
                str(staged),
                "-TransactionRoot",
                str(transaction),
                "-WaitProcessIds",
                "900001",
                "-NoRelaunch",
            )
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertEqual((portable / "app.txt").read_bytes(), b"user-local edit")
            self.assertEqual((portable / "launcher.dat").read_bytes(), old_launcher)
            self.assertIn("locally modified", (result.stdout + result.stderr).lower())

    def test_recovery_restores_recorded_backup(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            portable = Path(temporary) / "FrameMend"
            transaction = portable / "user_data" / "updates" / "txn"
            backup = transaction / "backup" / "app.txt"
            destination = portable / "app.txt"
            staged = transaction / "python-staged" / "payload"
            staged.mkdir(parents=True)
            backup.parent.mkdir(parents=True)
            backup.write_bytes(b"before")
            destination.write_bytes(b"after")
            shutil.copy2(APPLIER, transaction / "apply_update_windows.ps1")
            journal = {
                "schema": 1,
                "product": "framemend-portable",
                "phase": "applying",
                "updated_utc": "2026-08-08T00:00:00Z",
                "root": str(portable),
                "staged_root": str(staged),
                "operations": [
                    {
                        "path": "app.txt",
                        "destination": str(destination),
                        "backup": str(backup),
                        "existed": True,
                        "action": "installed",
                    }
                ],
                "error": "power loss",
            }
            journal_path = transaction / "update-journal.json"
            journal_path.write_bytes(_json_bytes(journal))

            result = _powershell(
                "-File",
                str(transaction / "apply_update_windows.ps1"),
                "-Root",
                str(portable),
                "-RecoverJournal",
                str(journal_path),
                "-NoRelaunch",
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(destination.read_bytes(), b"before")
            recovered = json.loads(journal_path.read_text(encoding="utf-8-sig"))
            self.assertEqual(recovered["phase"], "rolled-back")


if __name__ == "__main__":
    unittest.main()
