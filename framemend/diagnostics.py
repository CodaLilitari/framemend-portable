"""Crash-resistant local diagnostics for the portable Windows application.

This module intentionally uses only the Python standard library so diagnostics
can start before Gradio, PyTorch, Loguru, or any optional model code is
imported. Diagnostic failures are non-fatal: video processing must never
depend on the logging path being available.
"""

from __future__ import annotations

import csv
import faulthandler
import json
import os
import platform
import subprocess
import sys
import threading
from collections.abc import Callable, Mapping
from contextlib import suppress
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, TextIO
from uuid import uuid4

_GPU_QUERY_FIELDS = (
    "index",
    "name",
    "driver_version",
    "pstate",
    "temperature.gpu",
    "utilization.gpu",
    "utilization.memory",
    "memory.used",
    "memory.total",
    "power.draw",
    "power.limit",
    "clocks.current.graphics",
    "clocks.current.memory",
    "clocks.max.graphics",
    "clocks.max.memory",
)
_GPU_CSV_FIELDS = ("sample_utc", "status", "detail", *_GPU_QUERY_FIELDS)
_DEFAULT_TELEMETRY_SECONDS = 12.0
_GPU_QUERY_TIMEOUT_SECONDS = 4.0
_MAX_FIELD_LENGTH = 2_000

_ACTIVE_RUN: RunDiagnostics | None = None
_ACTIVE_RUN_LOCK = threading.RLock()


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _utc_text(now: datetime) -> str:
    if now.tzinfo is None:
        now = now.replace(tzinfo=UTC)
    return now.astimezone(UTC).isoformat(timespec="milliseconds")


def _safe_text(value: object, *, limit: int = _MAX_FIELD_LENGTH) -> str:
    text = str(value).replace("\x00", "\ufffd")
    return text if len(text) <= limit else f"{text[:limit]}…"


def _safe_fields(fields: Mapping[str, object]) -> dict[str, object]:
    safe: dict[str, object] = {}
    for raw_key, value in fields.items():
        key = str(raw_key)
        if not key.replace("_", "").isalnum():
            continue
        if value is None or isinstance(value, (bool, int, float)):
            safe[key] = value
            continue
        text = _safe_text(value)
        if key in {"item_name", "input_name", "output_name"}:
            text = Path(text).name
        safe[key] = text
    return safe


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    try:
        with temporary.open(
            "w",
            encoding="utf-8",
            errors="backslashreplace",
            newline="\n",
        ) as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        with suppress(OSError):
            temporary.unlink()


def _atomic_write_json(path: Path, payload: Mapping[str, object]) -> None:
    _atomic_write_text(
        path,
        json.dumps(
            payload,
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n",
    )


class _TeeTextIO:
    """Mirror a text stream to a shared, promptly flushed run log."""

    def __init__(
        self,
        original: TextIO,
        log_handle: TextIO,
        lock: threading.RLock,
    ):
        self._original = original
        self._log_handle = log_handle
        self._lock = lock
        self._log_failed = False

    @property
    def encoding(self):
        return getattr(self._original, "encoding", "utf-8")

    @property
    def errors(self):
        return getattr(self._original, "errors", "replace")

    @property
    def closed(self):
        return getattr(self._original, "closed", False)

    @property
    def name(self):
        return getattr(self._original, "name", "<console>")

    def write(self, text: str) -> int:
        with self._lock:
            try:
                written = self._original.write(text)
            except UnicodeEncodeError:
                encoding = self.encoding or "utf-8"
                console_safe = text.encode(
                    encoding,
                    errors="backslashreplace",
                ).decode(encoding, errors="strict")
                with suppress(Exception):
                    self._original.write(console_safe)
                written = len(text)
            except Exception:  # noqa: BLE001 - preserve the durable file sink
                written = len(text)
            with suppress(Exception):
                self._original.flush()
            if not self._log_failed:
                try:
                    self._log_handle.write(text)
                    self._log_handle.flush()
                except Exception:  # noqa: BLE001 - diagnostics must be non-fatal
                    self._log_failed = True
            return written

    def flush(self) -> None:
        with self._lock:
            with suppress(Exception):
                self._original.flush()
            if not self._log_failed:
                try:
                    self._log_handle.flush()
                except Exception:  # noqa: BLE001 - diagnostics must be non-fatal
                    self._log_failed = True

    def isatty(self) -> bool:
        return bool(getattr(self._original, "isatty", lambda: False)())

    def fileno(self) -> int:
        return self._original.fileno()

    def writable(self) -> bool:
        return True

    def __getattr__(self, name: str):
        return getattr(self._original, name)


class _GpuTelemetryThread(threading.Thread):
    def __init__(
        self,
        owner: RunDiagnostics,
        *,
        interval_seconds: float,
    ):
        super().__init__(name="framemend-gpu-telemetry", daemon=True)
        self._owner = owner
        self._interval_seconds = max(float(interval_seconds), 0.05)
        self._stop_event = threading.Event()

    def stop(self) -> None:
        self._stop_event.set()

    def run(self) -> None:
        while not self._stop_event.is_set():
            self._owner.sample_gpu_once()
            if self._stop_event.wait(self._interval_seconds):
                return


class RunDiagnostics:
    """One portable-app run's console, fault, activity, and GPU evidence."""

    def __init__(
        self,
        data_root: Path,
        *,
        now: Callable[[], datetime] = _utc_now,
        command_runner: Callable[..., Any] = subprocess.run,
        telemetry_interval: float = _DEFAULT_TELEMETRY_SECONDS,
        telemetry_enabled: bool = True,
        run_id: str | None = None,
    ):
        self._now = now
        self._command_runner = command_runner
        self._lock = threading.RLock()
        self._gpu_lock = threading.RLock()
        self._closed = False
        self._telemetry_thread: _GpuTelemetryThread | None = None
        self._fault_handler_installed = False
        self._fault_handler_was_enabled = faulthandler.is_enabled()
        self._original_stdout = sys.stdout
        self._original_stderr = sys.stderr

        data_root = Path(data_root).expanduser().resolve()
        self.logs_root = data_root / "logs"
        self.runs_root = self.logs_root / "runs"
        self.runs_root.mkdir(parents=True, exist_ok=True)
        started = self._now()
        generated_id = f"{started:%Y%m%d-%H%M%S}_pid-{os.getpid()}_{uuid4().hex[:8]}"
        self.run_id = run_id or generated_id
        if not self.run_id or any(
            char not in "-_." and not char.isalnum() for char in self.run_id
        ):
            raise ValueError("Diagnostic run ID contains unsafe characters")
        self.run_dir = self.runs_root / self.run_id
        self.run_dir.mkdir(parents=False, exist_ok=False)

        self.console_path = self.run_dir / "console.log"
        self.gpu_path = self.run_dir / "gpu.csv"
        self.faults_path = self.run_dir / "faults.log"
        self.events_path = self.run_dir / "events.jsonl"
        self.activity_path = self.run_dir / "activity.json"
        self.running_path = self.run_dir / "status.running.json"
        self._console_handle: TextIO | None = None
        self._gpu_handle: TextIO | None = None
        self._faults_handle: TextIO | None = None
        self._events_handle: TextIO | None = None
        self._stdout_tee: _TeeTextIO | None = None
        self._stderr_tee: _TeeTextIO | None = None

        try:
            self._start(started, telemetry_enabled, telemetry_interval)
        except BaseException:
            self._cleanup_failed_start()
            raise

    def _start(
        self,
        started: datetime,
        telemetry_enabled: bool,
        telemetry_interval: float,
    ) -> None:
        self._console_handle = self.console_path.open(
            "a",
            encoding="utf-8",
            errors="backslashreplace",
            buffering=1,
        )
        self._gpu_handle = self.gpu_path.open(
            "a",
            encoding="utf-8",
            errors="backslashreplace",
            newline="",
            buffering=1,
        )
        self._faults_handle = self.faults_path.open(
            "a",
            encoding="utf-8",
            errors="backslashreplace",
            buffering=1,
        )
        self._events_handle = self.events_path.open(
            "a",
            encoding="utf-8",
            errors="backslashreplace",
            buffering=1,
        )

        writer = csv.DictWriter(self._gpu_handle, fieldnames=_GPU_CSV_FIELDS)
        writer.writeheader()
        self._gpu_handle.flush()
        os.fsync(self._gpu_handle.fileno())

        self._stdout_tee = _TeeTextIO(
            self._original_stdout,
            self._console_handle,
            self._lock,
        )
        self._stderr_tee = _TeeTextIO(
            self._original_stderr,
            self._console_handle,
            self._lock,
        )
        sys.stdout = self._stdout_tee
        sys.stderr = self._stderr_tee

        faulthandler.enable(file=self._faults_handle, all_threads=True)
        self._fault_handler_installed = True

        marker = {
            "schema": 1,
            "status": "running",
            "run_id": self.run_id,
            "pid": os.getpid(),
            "started_utc": _utc_text(started),
            "python": platform.python_version(),
            "platform": platform.platform(),
            **self._portable_build_metadata(),
        }
        _atomic_write_json(self.running_path, marker)
        _atomic_write_text(self.logs_root / "latest.txt", f"{self.run_id}\n")

        self.record_event("application_start")
        self.set_activity("application_start")

        earlier_incomplete = self._earlier_incomplete_runs()
        print(f"[DIAGNOSTICS] Run log: {self.run_dir}")
        print(
            "[DIAGNOSTICS] GPU telemetry interval: "
            f"{float(telemetry_interval):g} seconds"
        )
        if earlier_incomplete:
            print(
                "[DIAGNOSTICS] Found "
                f"{len(earlier_incomplete)} earlier run marker(s). Those runs "
                "may still be active or may have ended without a normal exit; "
                "the marker does not prove the app caused a system crash."
            )

        if telemetry_enabled:
            self._telemetry_thread = _GpuTelemetryThread(
                self,
                interval_seconds=telemetry_interval,
            )
            self._telemetry_thread.start()

    def _portable_build_metadata(self) -> dict[str, object]:
        manifest_path = self.logs_root.parent.parent / "PORTABLE_BUILD.json"
        try:
            payload = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError, TypeError):
            return {}
        result: dict[str, object] = {}
        for source, target in (
            ("source_commit", "build_commit"),
            ("package_flavor", "build_flavor"),
            ("built_utc", "build_utc"),
        ):
            value = payload.get(source)
            if value is not None:
                result[target] = _safe_text(value, limit=200)
        return result

    def _earlier_incomplete_runs(self) -> list[Path]:
        incomplete: list[Path] = []
        with suppress(OSError):
            for candidate in self.runs_root.iterdir():
                if candidate == self.run_dir or not candidate.is_dir():
                    continue
                running = candidate / "status.running.json"
                if not running.is_file():
                    continue
                if (candidate / "status.completed.json").exists() or (
                    candidate / "status.failed.json"
                ).exists():
                    continue
                incomplete.append(candidate)
        return incomplete

    def _cleanup_failed_start(self) -> None:
        if sys.stdout is self._stdout_tee:
            sys.stdout = self._original_stdout
        if sys.stderr is self._stderr_tee:
            sys.stderr = self._original_stderr
        if self._fault_handler_installed:
            with suppress(Exception):
                faulthandler.disable()
            if self._fault_handler_was_enabled:
                with suppress(Exception):
                    faulthandler.enable(file=sys.__stderr__, all_threads=True)
        for handle in (
            self._events_handle,
            self._gpu_handle,
            self._faults_handle,
            self._console_handle,
        ):
            if handle is not None:
                with suppress(Exception):
                    handle.close()

    def record_event(self, event: str, **fields: object) -> None:
        if self._closed or self._events_handle is None:
            return
        payload = {
            "timestamp_utc": _utc_text(self._now()),
            "event": _safe_text(event, limit=200),
            **_safe_fields(fields),
        }
        try:
            with self._lock:
                self._events_handle.write(
                    json.dumps(payload, ensure_ascii=False, sort_keys=True) + "\n"
                )
                self._events_handle.flush()
                os.fsync(self._events_handle.fileno())
        except Exception:  # noqa: BLE001 - diagnostics must be non-fatal
            return

    def set_activity(self, phase: str, **fields: object) -> None:
        if self._closed:
            return
        payload = {
            "schema": 1,
            "run_id": self.run_id,
            "updated_utc": _utc_text(self._now()),
            "phase": _safe_text(phase, limit=200),
            **_safe_fields(fields),
        }
        with suppress(Exception):
            _atomic_write_json(self.activity_path, payload)

    def sample_gpu_once(self) -> None:
        timestamp = _utc_text(self._now())
        command = [
            "nvidia-smi",
            f"--query-gpu={','.join(_GPU_QUERY_FIELDS)}",
            "--format=csv,noheader,nounits",
        ]
        creationflags = (
            getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
        )
        try:
            result = self._command_runner(
                command,
                capture_output=True,
                text=True,
                timeout=_GPU_QUERY_TIMEOUT_SECONDS,
                check=False,
                shell=False,
                creationflags=creationflags,
            )
            if int(result.returncode) != 0:
                detail = _safe_text(
                    getattr(result, "stderr", "") or f"exit {result.returncode}",
                    limit=500,
                ).strip()
                self._write_gpu_rows(
                    [
                        {
                            "sample_utc": timestamp,
                            "status": "command_error",
                            "detail": detail,
                        }
                    ]
                )
                return
            parsed = list(csv.reader(str(result.stdout).splitlines()))
            rows: list[dict[str, object]] = []
            for values in parsed:
                if not values or all(not value.strip() for value in values):
                    continue
                if len(values) != len(_GPU_QUERY_FIELDS):
                    self._write_gpu_rows(
                        [
                            {
                                "sample_utc": timestamp,
                                "status": "parse_error",
                                "detail": (
                                    f"expected {len(_GPU_QUERY_FIELDS)} fields, "
                                    f"received {len(values)}"
                                ),
                            }
                        ]
                    )
                    return
                row: dict[str, object] = {
                    "sample_utc": timestamp,
                    "status": "ok",
                    "detail": "",
                }
                row.update(
                    {
                        field: value.strip()
                        for field, value in zip(_GPU_QUERY_FIELDS, values)
                    }
                )
                rows.append(row)
            if not rows:
                rows = [
                    {
                        "sample_utc": timestamp,
                        "status": "no_gpu_rows",
                        "detail": "nvidia-smi returned no GPU rows",
                    }
                ]
            self._write_gpu_rows(rows)
        except FileNotFoundError:
            self._write_gpu_rows(
                [
                    {
                        "sample_utc": timestamp,
                        "status": "unavailable",
                        "detail": "nvidia-smi was not found",
                    }
                ]
            )
        except subprocess.TimeoutExpired:
            self._write_gpu_rows(
                [
                    {
                        "sample_utc": timestamp,
                        "status": "timeout",
                        "detail": (
                            "nvidia-smi exceeded "
                            f"{_GPU_QUERY_TIMEOUT_SECONDS:g} seconds"
                        ),
                    }
                ]
            )
        except Exception as exc:  # noqa: BLE001 - record and keep sampling
            self._write_gpu_rows(
                [
                    {
                        "sample_utc": timestamp,
                        "status": "telemetry_error",
                        "detail": f"{type(exc).__name__}: {_safe_text(exc, limit=400)}",
                    }
                ]
            )
        finally:
            self._sync_text_logs()

    def _sync_text_logs(self) -> None:
        """Make recent console and Python-fault evidence durable periodically."""
        if not self._lock.acquire(blocking=False):
            return
        try:
            for handle in (self._console_handle, self._faults_handle):
                if handle is None:
                    continue
                with suppress(Exception):
                    handle.flush()
                    os.fsync(handle.fileno())
        finally:
            self._lock.release()

    def _write_gpu_rows(self, rows: list[Mapping[str, object]]) -> None:
        if self._closed or self._gpu_handle is None:
            return
        try:
            with self._gpu_lock:
                writer = csv.DictWriter(
                    self._gpu_handle,
                    fieldnames=_GPU_CSV_FIELDS,
                    extrasaction="ignore",
                )
                for row in rows:
                    writer.writerow(row)
                self._gpu_handle.flush()
                os.fsync(self._gpu_handle.fileno())
        except Exception:  # noqa: BLE001 - diagnostics must be non-fatal
            return

    def close(
        self,
        *,
        outcome: str = "completed",
        error: BaseException | None = None,
    ) -> None:
        global _ACTIVE_RUN

        with self._lock:
            if self._closed:
                return
            self.record_event(
                "application_end",
                outcome=outcome,
                error_type=type(error).__name__ if error else None,
                error=_safe_text(error, limit=1_000) if error else None,
            )

            if self._telemetry_thread is not None:
                self._telemetry_thread.stop()
                self._telemetry_thread.join(timeout=_GPU_QUERY_TIMEOUT_SECONDS + 1.0)

            is_failure = outcome == "failed"
            terminal_path = self.run_dir / (
                "status.failed.json" if is_failure else "status.completed.json"
            )
            terminal = {
                "schema": 1,
                "status": "failed" if is_failure else "completed",
                "outcome": _safe_text(outcome, limit=100),
                "run_id": self.run_id,
                "pid": os.getpid(),
                "ended_utc": _utc_text(self._now()),
            }
            if error is not None:
                terminal["error_type"] = type(error).__name__
                terminal["error"] = _safe_text(error, limit=1_000)
            with suppress(Exception):
                _atomic_write_json(terminal_path, terminal)
                self.running_path.unlink(missing_ok=True)

            print(f"[DIAGNOSTICS] Session {outcome}; logs retained at {self.run_dir}")
            for handle in (
                self._console_handle,
                self._events_handle,
                self._gpu_handle,
                self._faults_handle,
            ):
                if handle is not None:
                    with suppress(Exception):
                        handle.flush()
                        os.fsync(handle.fileno())

            self._closed = True
            if self._fault_handler_installed:
                with suppress(Exception):
                    faulthandler.disable()
                self._fault_handler_installed = False

            if sys.stdout is self._stdout_tee:
                sys.stdout = self._original_stdout
            if sys.stderr is self._stderr_tee:
                sys.stderr = self._original_stderr

            for handle in (
                self._events_handle,
                self._gpu_handle,
                self._faults_handle,
                self._console_handle,
            ):
                if handle is not None:
                    with suppress(Exception):
                        handle.close()

            if self._fault_handler_was_enabled:
                with suppress(Exception):
                    faulthandler.enable(file=sys.__stderr__, all_threads=True)

        with _ACTIVE_RUN_LOCK:
            if _ACTIVE_RUN is self:
                _ACTIVE_RUN = None


def start_run_diagnostics(
    data_root: Path | str | None = None,
    *,
    now: Callable[[], datetime] = _utc_now,
    command_runner: Callable[..., Any] = subprocess.run,
    telemetry_interval: float | None = None,
    telemetry_enabled: bool = True,
    run_id: str | None = None,
) -> RunDiagnostics | None:
    """Start one process-wide diagnostic run, degrading safely on failure."""

    global _ACTIVE_RUN

    with _ACTIVE_RUN_LOCK:
        if _ACTIVE_RUN is not None and not _ACTIVE_RUN._closed:
            return _ACTIVE_RUN
        if data_root is None:
            configured = os.environ.get("FRAMEMEND_DATA_DIR")
            data_root = (
                Path(configured) if configured else Path(__file__).resolve().parents[1]
            )
        if telemetry_interval is None:
            configured_interval = os.environ.get(
                "FRAMEMEND_GPU_TELEMETRY_SECONDS",
                str(_DEFAULT_TELEMETRY_SECONDS),
            )
            try:
                telemetry_interval = min(
                    max(float(configured_interval), 5.0),
                    60.0,
                )
            except ValueError:
                telemetry_interval = _DEFAULT_TELEMETRY_SECONDS
        try:
            run = RunDiagnostics(
                Path(data_root),
                now=now,
                command_runner=command_runner,
                telemetry_interval=telemetry_interval,
                telemetry_enabled=telemetry_enabled,
                run_id=run_id,
            )
        except Exception as exc:  # noqa: BLE001 - app startup must continue
            with suppress(Exception):
                print(
                    "[DIAGNOSTICS] Persistent logging could not start; "
                    f"continuing without it ({type(exc).__name__}: {exc}).",
                    file=sys.__stderr__ or sys.stderr,
                )
            return None
        _ACTIVE_RUN = run
        return run


def get_run_diagnostics() -> RunDiagnostics | None:
    with _ACTIVE_RUN_LOCK:
        return _ACTIVE_RUN


def record_run_event(event: str, **fields: object) -> None:
    run = get_run_diagnostics()
    if run is not None:
        with suppress(Exception):
            run.record_event(event, **fields)


def set_run_activity(phase: str, **fields: object) -> None:
    run = get_run_diagnostics()
    if run is not None:
        with suppress(Exception):
            run.set_activity(phase, **fields)
