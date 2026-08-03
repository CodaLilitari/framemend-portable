import csv
import io
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from framemend import diagnostics
from scripts.portable import app_entry

_FIXED_NOW = datetime(2026, 8, 2, 12, 34, 56, tzinfo=UTC)


class _RecordingDiagnostics:
    def __init__(self, calls):
        self.calls = calls

    def record_event(self, event, **fields):
        self.calls.append(("record_event", event, fields))

    def set_activity(self, phase, **fields):
        self.calls.append(("set_activity", phase, fields))

    def close(self, **fields):
        self.calls.append(("close", fields))


class DiagnosticsTests(unittest.TestCase):
    @contextmanager
    def _session(self, data_root: Path, **kwargs):
        original_stdout = sys.stdout
        original_stderr = sys.stderr
        run = None
        with (
            patch.object(
                diagnostics.faulthandler,
                "is_enabled",
                return_value=False,
            ),
            patch.object(diagnostics.faulthandler, "enable") as enable_faults,
            patch.object(diagnostics.faulthandler, "disable") as disable_faults,
        ):
            try:
                run = diagnostics.RunDiagnostics(
                    data_root,
                    now=lambda: _FIXED_NOW,
                    telemetry_enabled=False,
                    **kwargs,
                )
                yield run, enable_faults, disable_faults
            finally:
                if run is not None:
                    run.close(outcome="test_cleanup")
                sys.stdout = original_stdout
                sys.stderr = original_stderr

    @staticmethod
    def _read_json_lines(path: Path):
        return [
            json.loads(line)
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]

    def test_import_has_no_filesystem_or_console_side_effects(self):
        repository_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp_dir:
            unused_data_root = Path(temp_dir) / "must-not-be-created"
            script = textwrap.dedent(
                """
                import os
                import sys
                from pathlib import Path

                data_root = Path(sys.argv[1])
                os.environ["FRAMEMEND_DATA_DIR"] = str(data_root)
                original_stdout = sys.stdout
                original_stderr = sys.stderr
                import framemend.diagnostics as diagnostics

                if data_root.exists():
                    raise SystemExit(10)
                if sys.stdout is not original_stdout or sys.stderr is not original_stderr:
                    raise SystemExit(11)
                if diagnostics.get_run_diagnostics() is not None:
                    raise SystemExit(12)
                """
            )

            result = subprocess.run(
                [sys.executable, "-c", script, str(unused_data_root)],
                cwd=repository_root,
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
            )

        self.assertEqual(
            result.returncode,
            0,
            msg=f"stdout={result.stdout!r}\nstderr={result.stderr!r}",
        )

    def test_console_activity_marker_and_clean_close_are_durable(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            data_root = Path(temp_dir)
            original_stdout = sys.stdout
            original_stderr = sys.stderr
            with self._session(
                data_root,
                run_id="clean-test",
            ) as (run, enable_faults, disable_faults):
                self.assertIsNot(sys.stdout, original_stdout)
                self.assertIsNot(sys.stderr, original_stderr)
                print("stdout diagnostic evidence")
                print("stderr diagnostic evidence", file=sys.stderr)
                run.record_event(
                    "batch_item_start",
                    item_name=r"C:\private\clip.mp4",
                    **{"invalid-key": "discarded"},
                )
                run.set_activity(
                    "remove_watermark",
                    item_name=r"C:\private\clip.mp4",
                    index=2,
                    total=4,
                )

                running = json.loads(run.running_path.read_text(encoding="utf-8"))
                activity = json.loads(run.activity_path.read_text(encoding="utf-8"))
                self.assertEqual(running["status"], "running")
                self.assertEqual(running["run_id"], "clean-test")
                self.assertEqual(activity["phase"], "remove_watermark")
                self.assertEqual(activity["item_name"], "clip.mp4")
                self.assertEqual(activity["index"], 2)
                self.assertNotIn("invalid-key", activity)

                run.close(outcome="completed")
                run.close(outcome="completed")

                self.assertIs(sys.stdout, original_stdout)
                self.assertIs(sys.stderr, original_stderr)
                self.assertFalse(run.running_path.exists())
                terminal_path = run.run_dir / "status.completed.json"
                self.assertTrue(terminal_path.is_file())
                terminal = json.loads(terminal_path.read_text(encoding="utf-8"))
                self.assertEqual(terminal["status"], "completed")
                self.assertEqual(terminal["outcome"], "completed")

                console = run.console_path.read_text(encoding="utf-8")
                self.assertIn("stdout diagnostic evidence", console)
                self.assertIn("stderr diagnostic evidence", console)
                self.assertIn("Session completed", console)

                events = self._read_json_lines(run.events_path)
                self.assertEqual(events[0]["event"], "application_start")
                batch_event = next(
                    event for event in events if event["event"] == "batch_item_start"
                )
                self.assertEqual(batch_event["item_name"], "clip.mp4")
                self.assertNotIn("invalid-key", batch_event)
                self.assertEqual(events[-1]["event"], "application_end")
                self.assertEqual(events[-1]["outcome"], "completed")

                enable_faults.assert_called_once()
                disable_faults.assert_called_once_with()

    def test_failed_close_preserves_error_and_removes_running_marker(self):
        with (
            tempfile.TemporaryDirectory() as temp_dir,
            self._session(
                Path(temp_dir),
                run_id="failed-test",
            ) as (run, _, _),
        ):
            error = RuntimeError("simulated launch failure")
            run.set_activity(
                "web_app_import",
                module="gradio_app",
            )
            run.close(outcome="failed", error=error)

            self.assertFalse(run.running_path.exists())
            failed_path = run.run_dir / "status.failed.json"
            self.assertTrue(failed_path.is_file())
            failed = json.loads(failed_path.read_text(encoding="utf-8"))
            self.assertEqual(failed["status"], "failed")
            self.assertEqual(failed["outcome"], "failed")
            self.assertEqual(failed["error_type"], "RuntimeError")
            self.assertEqual(failed["error"], "simulated launch failure")

            activity = json.loads(run.activity_path.read_text(encoding="utf-8"))
            self.assertEqual(activity["phase"], "web_app_import")
            self.assertEqual(activity["module"], "gradio_app")

            events = self._read_json_lines(run.events_path)
            self.assertEqual(events[-1]["event"], "application_end")
            self.assertEqual(events[-1]["outcome"], "failed")
            self.assertEqual(events[-1]["error_type"], "RuntimeError")

    def test_gpu_sample_parses_multiple_rows_without_real_nvidia_smi(self):
        csv_buffer = io.StringIO(newline="")
        writer = csv.writer(csv_buffer, lineterminator="\n")
        writer.writerow(
            [
                "0",
                "NVIDIA GeForce RTX 5070 Ti",
                "580.88",
                "P2",
                "61",
                "98",
                "45",
                "14000",
                "16303",
                "250.50",
                "300.00",
                "2500",
                "14001",
                "2800",
                "15001",
            ]
        )
        writer.writerow(
            [
                "1",
                "NVIDIA Test GPU, Secondary",
                "580.88",
                "P8",
                "39",
                "0",
                "N/A",
                "512",
                "8192",
                "[Not Supported]",
                "200.00",
                "300",
                "500",
                "1800",
                "7000",
            ]
        )
        runner = Mock(
            return_value=SimpleNamespace(
                returncode=0,
                stdout=csv_buffer.getvalue(),
                stderr="",
            )
        )

        with (
            tempfile.TemporaryDirectory() as temp_dir,
            self._session(
                Path(temp_dir),
                run_id="gpu-valid",
                command_runner=runner,
            ) as (run, _, _),
        ):
            run.sample_gpu_once()
            with run.gpu_path.open(encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))

        self.assertEqual(len(rows), 2)
        self.assertEqual([row["status"] for row in rows], ["ok", "ok"])
        self.assertEqual([row["index"] for row in rows], ["0", "1"])
        self.assertEqual(rows[0]["name"], "NVIDIA GeForce RTX 5070 Ti")
        self.assertEqual(rows[0]["memory.used"], "14000")
        self.assertEqual(rows[1]["name"], "NVIDIA Test GPU, Secondary")
        self.assertEqual(rows[1]["utilization.memory"], "N/A")
        self.assertEqual(rows[1]["power.draw"], "[Not Supported]")
        self.assertEqual(rows[0]["clocks.max.graphics"], "2800")
        self.assertEqual(rows[1]["clocks.max.memory"], "7000")

        runner.assert_called_once()
        command = runner.call_args.args[0]
        options = runner.call_args.kwargs
        self.assertEqual(command[0], "nvidia-smi")
        self.assertIn("--query-gpu=index,name,driver_version", command[1])
        self.assertEqual(command[2], "--format=csv,noheader,nounits")
        self.assertEqual(options["timeout"], 4.0)
        self.assertFalse(options["check"])
        self.assertFalse(options["shell"])
        self.assertTrue(options["capture_output"])
        self.assertTrue(options["text"])

    def test_gpu_sample_records_timeout_and_nonzero_exit(self):
        runner = Mock(
            side_effect=[
                subprocess.TimeoutExpired("nvidia-smi", 4.0),
                SimpleNamespace(
                    returncode=9,
                    stdout="",
                    stderr="driver unavailable\n",
                ),
            ]
        )

        with (
            tempfile.TemporaryDirectory() as temp_dir,
            self._session(
                Path(temp_dir),
                run_id="gpu-errors",
                command_runner=runner,
            ) as (run, _, _),
        ):
            run.sample_gpu_once()
            run.sample_gpu_once()
            with run.gpu_path.open(encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))

        self.assertEqual(
            [row["status"] for row in rows],
            ["timeout", "command_error"],
        )
        self.assertIn("exceeded 4 seconds", rows[0]["detail"])
        self.assertEqual(rows[1]["detail"], "driver unavailable")
        self.assertEqual(runner.call_count, 2)

    def test_abrupt_process_exit_leaves_running_marker_and_activity(self):
        repository_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp_dir:
            data_root = Path(temp_dir) / "child-data"
            script = textwrap.dedent(
                """
                import os
                import sys
                from pathlib import Path
                from framemend.diagnostics import start_run_diagnostics

                run = start_run_diagnostics(
                    Path(sys.argv[1]),
                    telemetry_enabled=False,
                    run_id="abrupt-test",
                )
                if run is None:
                    raise SystemExit(20)
                run.set_activity(
                    "remove_watermark",
                    item_name="crash-candidate.mp4",
                    index=3,
                    total=10,
                )
                print("evidence immediately before abrupt exit")
                os._exit(23)
                """
            )

            result = subprocess.run(
                [sys.executable, "-c", script, str(data_root)],
                cwd=repository_root,
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
            )

            run_dir = data_root / "logs" / "runs" / "abrupt-test"
            self.assertEqual(
                result.returncode,
                23,
                msg=f"stdout={result.stdout!r}\nstderr={result.stderr!r}",
            )
            self.assertTrue((run_dir / "status.running.json").is_file())
            self.assertFalse((run_dir / "status.completed.json").exists())
            self.assertFalse((run_dir / "status.failed.json").exists())
            activity = json.loads(
                (run_dir / "activity.json").read_text(encoding="utf-8")
            )
            self.assertEqual(activity["phase"], "remove_watermark")
            self.assertEqual(activity["item_name"], "crash-candidate.mp4")
            self.assertEqual(activity["index"], 3)
            console = (run_dir / "console.log").read_text(encoding="utf-8")
            self.assertIn("evidence immediately before abrupt exit", console)


class PortableAppEntryTests(unittest.TestCase):
    def test_main_starts_diagnostics_before_loading_web_app_and_closes_cleanly(self):
        calls = []
        recording_diagnostics = _RecordingDiagnostics(calls)
        web_app = SimpleNamespace(main=lambda: calls.append(("web_main",)))

        def start(data_root):
            calls.append(("start_diagnostics", data_root))
            return recording_diagnostics

        def load_web_app():
            calls.append(("load_web_app",))
            return web_app

        with tempfile.TemporaryDirectory() as temp_dir:
            data_root = Path(temp_dir)
            with (
                patch.dict(
                    os.environ,
                    {"FRAMEMEND_DATA_DIR": str(data_root)},
                ),
                patch(
                    "framemend.diagnostics.start_run_diagnostics",
                    side_effect=start,
                ),
                patch.object(
                    app_entry,
                    "_load_web_app",
                    side_effect=load_web_app,
                ),
            ):
                exit_code = app_entry.main()

        self.assertEqual(exit_code, 0)
        self.assertEqual(
            calls,
            [
                ("start_diagnostics", data_root),
                ("load_web_app",),
                ("record_event", "web_app_imported", {}),
                ("set_activity", "web_app_ready", {}),
                ("web_main",),
                ("close", {"outcome": "completed"}),
            ],
        )

    def test_main_closes_failed_diagnostics_and_reraises_web_error(self):
        calls = []
        recording_diagnostics = _RecordingDiagnostics(calls)
        error = RuntimeError("web import failed")

        def start(data_root):
            calls.append(("start_diagnostics", data_root))
            return recording_diagnostics

        def fail_load():
            calls.append(("load_web_app",))
            raise error

        with (
            patch.dict(os.environ, {}, clear=True),
            patch(
                "framemend.diagnostics.start_run_diagnostics",
                side_effect=start,
            ),
            patch.object(app_entry, "_load_web_app", side_effect=fail_load),
            patch.object(app_entry.traceback, "print_exc") as print_exc,
            self.assertRaises(RuntimeError) as raised,
        ):
            app_entry.main()

        self.assertIs(raised.exception, error)
        self.assertEqual(calls[0], ("start_diagnostics", None))
        self.assertEqual(calls[1], ("load_web_app",))
        self.assertEqual(
            calls[2],
            ("close", {"outcome": "failed", "error": error}),
        )
        print_exc.assert_called_once_with()

    def test_main_closes_interrupted_diagnostics_without_loading_gradio_server(self):
        calls = []
        recording_diagnostics = _RecordingDiagnostics(calls)
        web_app = SimpleNamespace(main=Mock(side_effect=KeyboardInterrupt))

        with (
            patch.dict(os.environ, {}, clear=True),
            patch(
                "framemend.diagnostics.start_run_diagnostics",
                return_value=recording_diagnostics,
            ),
            patch.object(app_entry, "_load_web_app", return_value=web_app),
        ):
            exit_code = app_entry.main()

        self.assertEqual(exit_code, 130)
        web_app.main.assert_called_once_with()
        self.assertEqual(
            calls,
            [
                ("record_event", "web_app_imported", {}),
                ("set_activity", "web_app_ready", {}),
                ("close", {"outcome": "interrupted"}),
            ],
        )


if __name__ == "__main__":
    unittest.main()
