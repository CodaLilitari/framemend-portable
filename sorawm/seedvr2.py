"""Verified, isolated SeedVR2 post-processing for cleaned videos."""

from __future__ import annotations

import ctypes
import json
import os
import queue
import shutil
import subprocess
import sys
import threading
import time
import zipfile
from collections import deque
from collections.abc import Callable, Iterator, Sequence
from contextlib import suppress
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path, PurePosixPath
from uuid import uuid4

from loguru import logger

from sorawm.configs import FFMPEG_DIR_PATH, ROOT
from sorawm.core import AudioMergeError, SoraWM, _reserve_staging_path
from sorawm.model_packs import (
    SEEDVR2_DIT_FILENAME,
    SEEDVR2_MODEL_PACK,
    model_pack_root,
    require_model_pack,
)
from sorawm.utils.ffmpeg_utils import (
    get_ffmpeg_executable,
    get_ffprobe_executable,
)


_SOURCE_COMMIT = "4490bd1f482e026674543386bb2a4d176da245b9"
_SOURCE_ARCHIVE = "SeedVR2-4490bd1.zip"
_EVENT_PREFIX = "SORAWM_EVENT "
_TARGET_SHORT_EDGE = 1080
_MAX_EDGE = 1920
_WORKER_SILENCE_TIMEOUT_SECONDS = 600
_RECOVERY_REMUX_TIMEOUT_SECONDS = 300


class SeedVR2Error(RuntimeError):
    """Raised when an upscale worker or its validated output fails."""


@dataclass(frozen=True, slots=True)
class VideoProbe:
    path: Path
    width: int
    height: int
    fps: float
    nominal_fps: float
    duration: float
    frames: int | None
    audio_streams: int
    ancillary_streams: int

    @property
    def short_edge(self) -> int:
        return min(self.width, self.height)

    @property
    def long_edge(self) -> int:
        return max(self.width, self.height)

    @property
    def probable_vfr(self) -> bool:
        if self.fps <= 0 or self.nominal_fps <= 0:
            return False
        return (
            abs(self.fps - self.nominal_fps)
            / max(self.fps, self.nominal_fps)
            > 0.001
        )


@dataclass(frozen=True, slots=True)
class SeedVR2Job:
    token: str
    input_path: Path
    output_path: Path


@dataclass(frozen=True, slots=True)
class SeedVR2Outcome:
    job: SeedVR2Job
    output_path: Path | None = None
    error: str | None = None
    warning: str | None = None

    @property
    def success(self) -> bool:
        return self.output_path is not None and self.error is None


SeedVR2EventCallback = Callable[[dict[str, object]], None]


def _parse_rate(value: object) -> float:
    if value in (None, "", "N/A", "0/0"):
        return 0.0
    try:
        return float(Fraction(str(value)))
    except (ValueError, ZeroDivisionError):
        return 0.0


def _parse_frame_count(stream: dict[str, object]) -> int | None:
    for key in ("nb_read_frames", "nb_frames"):
        value = stream.get(key)
        if value not in (None, "", "N/A"):
            with suppress(TypeError, ValueError):
                count = int(str(value))
                if count > 0:
                    return count
    return None


def probe_video(path: Path, *, count_frames: bool = False) -> VideoProbe:
    """Probe timing and stream topology using the bundled FFprobe."""
    path = Path(path).resolve()
    command = [
        get_ffprobe_executable(),
        "-v",
        "error",
    ]
    if count_frames:
        command.append("-count_frames")
    command.extend(
        [
            "-show_streams",
            "-show_format",
            "-of",
            "json",
            str(path),
        ]
    )
    result = subprocess.run(
        command,
        capture_output=True,
        check=False,
        timeout=300,
    )
    if result.returncode != 0:
        error = result.stderr.decode(errors="replace").strip()
        raise SeedVR2Error(
            f"FFprobe could not validate {path.name}: {error or 'unknown error'}"
        )
    try:
        payload = json.loads(result.stdout.decode("utf-8"))
        streams = payload["streams"]
        video_streams = [
            stream
            for stream in streams
            if stream.get("codec_type") == "video"
            and not stream.get("disposition", {}).get("attached_pic")
        ]
        if len(video_streams) != 1:
            raise ValueError(
                f"expected one usable video stream, found {len(video_streams)}"
            )
        video = video_streams[0]
        width = int(video["width"])
        height = int(video["height"])
        fps = _parse_rate(video.get("avg_frame_rate"))
        nominal_fps = _parse_rate(video.get("r_frame_rate"))
        if fps <= 0:
            fps = nominal_fps
        duration_value = video.get("duration")
        if duration_value in (None, "", "N/A"):
            duration_value = payload.get("format", {}).get("duration")
        duration = float(duration_value)
    except (KeyError, TypeError, ValueError) as exc:
        raise SeedVR2Error(
            f"FFprobe returned incomplete video data for {path.name}: {exc}"
        ) from exc
    if width <= 0 or height <= 0 or fps <= 0 or duration <= 0:
        raise SeedVR2Error(f"{path.name} has invalid video dimensions or timing")

    return VideoProbe(
        path=path,
        width=width,
        height=height,
        fps=fps,
        nominal_fps=nominal_fps or fps,
        duration=duration,
        frames=_parse_frame_count(video),
        audio_streams=sum(
            stream.get("codec_type") == "audio" for stream in streams
        ),
        ancillary_streams=sum(
            (
                stream.get("codec_type")
                in {"subtitle", "data", "attachment"}
                or (
                    stream.get("codec_type") == "video"
                    and stream.get("disposition", {}).get("attached_pic")
                )
            )
            for stream in streams
        ),
    )


def _target_scale(details: VideoProbe) -> float:
    return min(
        _TARGET_SHORT_EDGE / details.short_edge,
        _MAX_EDGE / details.long_edge,
    )


def seedvr2_candidate(path: Path) -> tuple[bool, VideoProbe]:
    """Return false when the fixed preset would not increase resolution."""
    details = probe_video(path)
    return _target_scale(details) > 1.0, details


def _safe_extract_runtime(pack_root: Path) -> Path:
    archive_path = pack_root / "runtime" / _SOURCE_ARCHIVE
    destination = pack_root / "runtime" / "source-4490bd1"
    marker = destination / ".source-commit"
    if (
        marker.is_file()
        and marker.read_text(encoding="ascii").strip() == _SOURCE_COMMIT
    ):
        roots = [
            path
            for path in destination.iterdir()
            if path.is_dir() and path.name != "__pycache__"
        ]
        if len(roots) == 1 and (roots[0] / "inference_cli.py").is_file():
            return roots[0]

    if destination.exists():
        raise SeedVR2Error(
            f"SeedVR2 runtime extraction is stale at {destination}. Remove only "
            "that source-4490bd1 folder and retry."
        )

    temporary = destination.with_name(destination.name + ".installing")
    if temporary.exists():
        raise SeedVR2Error(
            f"An interrupted SeedVR2 extraction exists at {temporary}. Remove "
            "only that .installing folder and retry."
        )
    temporary.mkdir(parents=True)
    try:
        with zipfile.ZipFile(archive_path) as archive:
            top_levels: set[str] = set()
            extraction_root = temporary.resolve()
            for member in archive.infolist():
                if "\\" in member.filename:
                    raise SeedVR2Error(
                        f"Unsafe path in SeedVR2 runtime: {member.filename}"
                    )
                relative = PurePosixPath(member.filename)
                if (
                    relative.is_absolute()
                    or ".." in relative.parts
                    or not relative.parts
                    or any(":" in part for part in relative.parts)
                ):
                    raise SeedVR2Error(
                        f"Unsafe path in SeedVR2 runtime: {member.filename}"
                    )
                unix_mode = member.external_attr >> 16
                if (unix_mode & 0o170000) == 0o120000:
                    raise SeedVR2Error(
                        f"Links are not allowed in SeedVR2 runtime: "
                        f"{member.filename}"
                    )
                top_levels.add(relative.parts[0])
                target = temporary.joinpath(*relative.parts).resolve()
                if not target.is_relative_to(extraction_root):
                    raise SeedVR2Error(
                        f"Unsafe path in SeedVR2 runtime: {member.filename}"
                    )
                if member.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(member) as source, target.open("wb") as output:
                    shutil.copyfileobj(source, output)
        if len(top_levels) != 1:
            raise SeedVR2Error(
                "The pinned SeedVR2 archive has an unexpected layout"
            )
        (temporary / ".source-commit").write_text(
            _SOURCE_COMMIT,
            encoding="ascii",
        )
        os.replace(temporary, destination)
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise

    source_root = destination / next(iter(top_levels))
    if not (source_root / "inference_cli.py").is_file():
        raise SeedVR2Error(
            "The extracted SeedVR2 runtime is missing inference_cli.py"
        )
    if not (source_root / "src" / "utils" / "model_registry.py").is_file():
        raise SeedVR2Error(
            "The extracted SeedVR2 runtime is missing its model registry"
        )
    return source_root


class _WindowsKillJob:
    """Kill a worker and every descendant when this handle is closed."""

    _KILL_ON_JOB_CLOSE = 0x00002000
    _EXTENDED_LIMIT_INFORMATION = 9

    def __init__(self, process: subprocess.Popen[str]):
        if os.name != "nt":
            raise OSError("Windows Job Objects are unavailable")

        from ctypes import wintypes

        class _IoCounters(ctypes.Structure):
            _fields_ = [
                ("ReadOperationCount", ctypes.c_uint64),
                ("WriteOperationCount", ctypes.c_uint64),
                ("OtherOperationCount", ctypes.c_uint64),
                ("ReadTransferCount", ctypes.c_uint64),
                ("WriteTransferCount", ctypes.c_uint64),
                ("OtherTransferCount", ctypes.c_uint64),
            ]

        class _BasicLimits(ctypes.Structure):
            _fields_ = [
                ("PerProcessUserTimeLimit", ctypes.c_int64),
                ("PerJobUserTimeLimit", ctypes.c_int64),
                ("LimitFlags", wintypes.DWORD),
                ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t),
                ("ActiveProcessLimit", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t),
                ("PriorityClass", wintypes.DWORD),
                ("SchedulingClass", wintypes.DWORD),
            ]

        class _ExtendedLimits(ctypes.Structure):
            _fields_ = [
                ("BasicLimitInformation", _BasicLimits),
                ("IoInfo", _IoCounters),
                ("ProcessMemoryLimit", ctypes.c_size_t),
                ("JobMemoryLimit", ctypes.c_size_t),
                ("PeakProcessMemoryUsed", ctypes.c_size_t),
                ("PeakJobMemoryUsed", ctypes.c_size_t),
            ]

        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.CreateJobObjectW.argtypes = [
            ctypes.c_void_p,
            wintypes.LPCWSTR,
        ]
        kernel32.CreateJobObjectW.restype = wintypes.HANDLE
        kernel32.SetInformationJobObject.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            ctypes.c_void_p,
            wintypes.DWORD,
        ]
        kernel32.SetInformationJobObject.restype = wintypes.BOOL
        kernel32.AssignProcessToJobObject.argtypes = [
            wintypes.HANDLE,
            wintypes.HANDLE,
        ]
        kernel32.AssignProcessToJobObject.restype = wintypes.BOOL
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL
        handle = kernel32.CreateJobObjectW(None, None)
        if not handle:
            raise ctypes.WinError(ctypes.get_last_error())
        limits = _ExtendedLimits()
        limits.BasicLimitInformation.LimitFlags = self._KILL_ON_JOB_CLOSE
        if not kernel32.SetInformationJobObject(
            handle,
            self._EXTENDED_LIMIT_INFORMATION,
            ctypes.byref(limits),
            ctypes.sizeof(limits),
        ):
            kernel32.CloseHandle(handle)
            raise ctypes.WinError(ctypes.get_last_error())
        process_handle = wintypes.HANDLE(int(process._handle))  # type: ignore[attr-defined]
        if not kernel32.AssignProcessToJobObject(handle, process_handle):
            kernel32.CloseHandle(handle)
            raise ctypes.WinError(ctypes.get_last_error())
        self._kernel32 = kernel32
        self._handle = handle

    def close(self) -> None:
        handle, self._handle = self._handle, None
        if handle:
            self._kernel32.CloseHandle(handle)


def _terminate_process_tree(
    process: subprocess.Popen[str],
    job_object: _WindowsKillJob | None,
) -> None:
    if process.poll() is not None:
        if job_object is not None:
            job_object.close()
        return
    if job_object is not None:
        job_object.close()
        with suppress(subprocess.TimeoutExpired):
            process.wait(timeout=10)
            return

    try:
        import psutil

        parent = psutil.Process(process.pid)
        descendants = parent.children(recursive=True)
        for child in descendants:
            with suppress(psutil.Error):
                child.terminate()
        with suppress(psutil.Error):
            parent.terminate()
        _, alive = psutil.wait_procs([*descendants, parent], timeout=8)
        for child in alive:
            with suppress(psutil.Error):
                child.kill()
    except Exception:
        with suppress(OSError):
            process.terminate()
    with suppress(subprocess.TimeoutExpired):
        process.wait(timeout=10)
    if process.poll() is None:
        with suppress(OSError):
            process.kill()
        with suppress(subprocess.TimeoutExpired):
            process.wait(timeout=5)


def _validate_upscaled_video(
    source: VideoProbe,
    stage_path: Path,
    worker_frames: int,
) -> VideoProbe:
    stage = probe_video(stage_path, count_frames=True)
    if stage.audio_streams:
        raise SeedVR2Error(
            "The SeedVR2 staging video unexpectedly contains audio streams"
        )
    if stage.probable_vfr:
        raise SeedVR2Error("SeedVR2 produced unexpected variable-rate timing")
    if source.probable_vfr:
        raise SeedVR2Error(
            "Variable-frame-rate input is not accepted by this SeedVR2 preset"
        )

    if stage.frames is not None and stage.frames != worker_frames:
        raise SeedVR2Error(
            f"SeedVR2 reported {worker_frames} frames but FFprobe found "
            f"{stage.frames}"
        )
    if source.frames is not None and worker_frames != source.frames:
        raise SeedVR2Error(
            f"SeedVR2 returned {worker_frames} frames; expected {source.frames}"
        )
    fps_tolerance = max(0.001, source.fps * 0.00001)
    if abs(stage.fps - source.fps) > fps_tolerance:
        raise SeedVR2Error(
            f"SeedVR2 changed frame rate from {source.fps:.6f} to "
            f"{stage.fps:.6f}"
        )
    source_video_duration = (
        source.frames / source.fps
        if source.frames is not None
        else source.duration
    )
    stage_video_duration = (
        stage.frames / stage.fps
        if stage.frames is not None
        else stage.duration
    )
    duration_tolerance = max(0.05, 1.5 / source.fps)
    if abs(stage_video_duration - source_video_duration) > duration_tolerance:
        raise SeedVR2Error(
            f"SeedVR2 changed duration by more than {duration_tolerance:.3f}s"
        )
    source_aspect = source.width / source.height
    stage_aspect = stage.width / stage.height
    if abs(stage_aspect - source_aspect) / source_aspect > 0.005:
        raise SeedVR2Error("SeedVR2 changed display aspect ratio unexpectedly")
    if stage.short_edge < source.short_edge:
        raise SeedVR2Error("SeedVR2 unexpectedly reduced the source resolution")

    scale = _target_scale(source)
    expected_short = round(source.short_edge * scale)
    if abs(stage.short_edge - expected_short) > 64:
        raise SeedVR2Error(
            f"SeedVR2 returned an unexpected resolution "
            f"{stage.width}x{stage.height}"
        )
    if stage.long_edge > _MAX_EDGE + 64:
        raise SeedVR2Error(
            f"SeedVR2 exceeded the {_MAX_EDGE}px maximum edge"
        )
    return stage


def _promote_with_source_streams(
    source_path: Path,
    stage_path: Path,
    final_path: Path,
) -> str | None:
    try:
        return SoraWM.merge_audio_track(source_path, stage_path, final_path)
    except AudioMergeError as exc:
        recovery_path = Path(exc.recovery_path)
        _promote_video_only(recovery_path, final_path)
        return "Audio or ancillary streams could not be preserved"


def _promote_video_only(stage_path: Path, final_path: Path) -> None:
    """Promote recovery video without ever mislabeling its container."""
    stage_path = Path(stage_path)
    final_path = Path(final_path)
    if stage_path.suffix.casefold() == final_path.suffix.casefold():
        stage_path.replace(final_path)
        return

    remux_path = _reserve_staging_path(
        final_path,
        "seedvr2-recovery",
        final_path.suffix,
    )
    command = [
        get_ffmpeg_executable(),
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(stage_path),
        "-map",
        "0:v:0",
        "-map_metadata",
        "0",
        "-c:v",
        "copy",
    ]
    if final_path.suffix.casefold() in {".mp4", ".mov"}:
        command.extend(["-movflags", "+faststart"])
    command.append(str(remux_path))
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            check=False,
            timeout=_RECOVERY_REMUX_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired as exc:
        with suppress(OSError):
            remux_path.unlink()
        raise SeedVR2Error(
            "Video-only recovery remux timed out"
        ) from exc
    if result.returncode != 0:
        error = result.stderr.decode(errors="replace").strip()
        with suppress(OSError):
            remux_path.unlink()
        raise SeedVR2Error(
            "Video-only recovery could not create the requested container: "
            f"{error or 'FFmpeg remux failed'}"
        )
    remux_path.replace(final_path)
    with suppress(OSError):
        stage_path.unlink()


def _validate_final_video(
    source: VideoProbe,
    stage: VideoProbe,
    final_path: Path,
) -> str | None:
    final = probe_video(final_path, count_frames=True)
    fps_tolerance = max(0.001, stage.fps * 0.00001)
    if (final.width, final.height) != (stage.width, stage.height):
        raise SeedVR2Error("Final mux changed the upscaled dimensions")
    if abs(final.fps - stage.fps) > fps_tolerance:
        raise SeedVR2Error("Final mux changed the upscaled frame rate")
    if (
        stage.frames is not None
        and final.frames is not None
        and final.frames != stage.frames
    ):
        raise SeedVR2Error("Final mux changed the upscaled frame count")

    stage_duration = (
        stage.frames / stage.fps
        if stage.frames is not None
        else stage.duration
    )
    final_duration = (
        final.frames / final.fps
        if final.frames is not None
        else final.duration
    )
    duration_tolerance = max(0.05, 1.5 / stage.fps)
    if abs(final_duration - stage_duration) > duration_tolerance:
        raise SeedVR2Error("Final mux changed the upscaled video duration")

    warnings: list[str] = []
    if final.audio_streams < source.audio_streams:
        warnings.append("one or more source audio streams were omitted")
    if final.ancillary_streams < source.ancillary_streams:
        warnings.append("one or more ancillary source streams were omitted")
    return "; ".join(warnings) if warnings else None


def _worker_environment() -> dict[str, str]:
    environment = os.environ.copy()
    environment["PYTHONUNBUFFERED"] = "1"
    environment["PYTHONUTF8"] = "1"
    environment["PYTHONIOENCODING"] = "utf-8"
    environment.setdefault(
        "PYTORCH_CUDA_ALLOC_CONF",
        "backend:cudaMallocAsync",
    )
    environment["PATH"] = (
        str(FFMPEG_DIR_PATH.resolve())
        + os.pathsep
        + environment.get("PATH", "")
    )
    return environment


def _run_seedvr2_batch_impl(
    jobs: Sequence[SeedVR2Job],
    *,
    event_callback: SeedVR2EventCallback | None = None,
    cancel_event: threading.Event | None = None,
) -> Iterator[SeedVR2Outcome]:
    """Run one cached SeedVR2 worker and yield each validated derivative."""
    if not jobs:
        return
    if cancel_event is not None and cancel_event.is_set():
        raise SeedVR2Error("SeedVR2 post-process was stopped")

    pack_root = require_model_pack(
        SEEDVR2_MODEL_PACK,
        root=model_pack_root(SEEDVR2_MODEL_PACK),
    )
    runtime_source = _safe_extract_runtime(pack_root)
    worker_script = ROOT / "scripts" / "portable" / "seedvr2_worker.py"
    if not worker_script.is_file():
        raise SeedVR2Error(f"SeedVR2 worker is missing: {worker_script}")

    prepared: list[tuple[SeedVR2Job, VideoProbe, Path]] = []
    preparation_failures: list[SeedVR2Outcome] = []
    for job in jobs:
        try:
            source = probe_video(job.input_path, count_frames=True)
            if source.probable_vfr:
                raise SeedVR2Error(
                    f"{job.input_path.name} appears to use variable frame rate; "
                    "this SeedVR2 preset preserves CFR inputs only"
                )
            if _target_scale(source) <= 1.0:
                raise SeedVR2Error(
                    f"{job.input_path.name} is already {source.width}x"
                    f"{source.height}; the 1080px-short/1920px-long preset "
                    "will not downscale it"
                )
            stage_path = _reserve_staging_path(
                job.output_path,
                "seedvr2",
                ".mp4",
            )
            prepared.append((job, source, stage_path))
        except Exception as exc:
            preparation_failures.append(
                SeedVR2Outcome(job=job, error=str(exc))
            )

    if not prepared:
        yield from preparation_failures
        return

    manifest_path = prepared[0][0].output_path.parent / (
        f".seedvr2-jobs-{uuid4().hex[:10]}.json"
    )
    manifest_temp = manifest_path.with_suffix(".json.tmp")
    try:
        manifest = {
            "schema": 1,
            "jobs": [
                {
                    "token": job.token,
                    "input": str(job.input_path.resolve()),
                    "output": str(stage_path.resolve()),
                }
                for job, _, stage_path in prepared
            ],
        }
        manifest_temp.write_text(
            json.dumps(manifest, indent=2),
            encoding="utf-8",
        )
        os.replace(manifest_temp, manifest_path)
    except Exception:
        with suppress(OSError):
            manifest_temp.unlink(missing_ok=True)
        with suppress(OSError):
            manifest_path.unlink(missing_ok=True)
        for _, _, stage_path in prepared:
            with suppress(OSError):
                stage_path.unlink()
        raise

    command = [
        sys.executable,
        "-u",
        str(worker_script.resolve()),
        "--runtime-source",
        str(runtime_source),
        "--model-dir",
        str(pack_root),
        "--manifest",
        str(manifest_path),
        "--dit-model",
        SEEDVR2_DIT_FILENAME,
        "--resolution",
        str(_TARGET_SHORT_EDGE),
        "--max-resolution",
        str(_MAX_EDGE),
        "--blocks-to-swap",
        "16",
        "--chunk-size",
        "45",
    ]
    creation_flags = 0
    if os.name == "nt":
        creation_flags = (
            getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            | getattr(subprocess, "CREATE_NO_WINDOW", 0)
        )
    process: subprocess.Popen[str] | None = None
    job_object: _WindowsKillJob | None = None
    stages = {
        job.token: (job, source, stage_path)
        for job, source, stage_path in prepared
    }
    handled: set[str] = set()
    output_tail: deque[str] = deque(maxlen=40)

    try:
        # Once staging paths exist, do not yield until cleanup ownership is
        # active. Closing the generator at any later yield now runs ``finally``.
        yield from preparation_failures
        if cancel_event is not None and cancel_event.is_set():
            raise SeedVR2Error("SeedVR2 post-process was stopped")
        process = subprocess.Popen(
            command,
            cwd=runtime_source,
            env=_worker_environment(),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            shell=False,
            creationflags=creation_flags,
        )
        if os.name == "nt":
            try:
                job_object = _WindowsKillJob(process)
            except OSError as exc:
                logger.warning(
                    "Could not attach SeedVR2 worker to a Windows Job Object; "
                    "falling back to explicit process-tree cleanup: {}",
                    exc,
                )

        event_queue: queue.Queue[str | None] = queue.Queue()
        log_queue: queue.Queue[str | None] = queue.Queue()

        def read_events() -> None:
            assert process is not None and process.stdout is not None
            try:
                for line in process.stdout:
                    event_queue.put(line)
            finally:
                event_queue.put(None)

        def read_logs() -> None:
            assert process is not None and process.stderr is not None
            try:
                for line in process.stderr:
                    log_queue.put(line)
            finally:
                log_queue.put(None)

        event_reader = threading.Thread(
            target=read_events,
            name="seedvr2-event-reader",
            daemon=True,
        )
        log_reader = threading.Thread(
            target=read_logs,
            name="seedvr2-log-reader",
            daemon=True,
        )
        event_reader.start()
        log_reader.start()

        stream_ended = False
        log_stream_ended = False
        fatal_error: str | None = None
        last_worker_activity = time.monotonic()
        while not stream_ended:
            while not log_stream_ended:
                try:
                    log_line = log_queue.get_nowait()
                except queue.Empty:
                    break
                if log_line is None:
                    log_stream_ended = True
                    break
                output_tail.append(log_line.rstrip())
            if cancel_event is not None and cancel_event.is_set():
                raise SeedVR2Error("SeedVR2 post-process was stopped")
            try:
                line = event_queue.get(timeout=0.25)
            except queue.Empty:
                if process.poll() is not None and not event_reader.is_alive():
                    break
                if (
                    time.monotonic() - last_worker_activity
                    > _WORKER_SILENCE_TIMEOUT_SECONDS
                ):
                    raise SeedVR2Error(
                        "SeedVR2 worker produced no output or heartbeat for "
                        f"{_WORKER_SILENCE_TIMEOUT_SECONDS // 60} minutes"
                    )
                continue
            if line is None:
                stream_ended = True
                continue
            last_worker_activity = time.monotonic()
            if not line.startswith(_EVENT_PREFIX):
                raise SeedVR2Error(
                    "SeedVR2 worker sent an invalid event-channel record"
                )
            try:
                event = json.loads(line[len(_EVENT_PREFIX) :])
            except json.JSONDecodeError as exc:
                raise SeedVR2Error(
                    "SeedVR2 worker sent malformed event data"
                ) from exc
            if not isinstance(event, dict) or not isinstance(
                event.get("event"), str
            ):
                raise SeedVR2Error(
                    "SeedVR2 worker sent an invalid event payload"
                )
            if event["event"] not in {
                "ready",
                "item_start",
                "heartbeat",
                "item_complete",
                "item_failed",
                "fatal",
                "finished",
                "cancelled",
            }:
                raise SeedVR2Error(
                    f"SeedVR2 worker sent unknown event {event['event']!r}"
                )
            if event_callback is not None:
                event_callback(event)
            event_name = event.get("event")
            token = str(event.get("token", ""))
            if event_name == "fatal":
                fatal_error = str(event.get("error") or "SeedVR2 worker failed")
                continue
            if token not in stages or token in handled:
                continue
            job, source, stage_path = stages[token]
            if event_name == "item_failed":
                handled.add(token)
                with suppress(OSError):
                    stage_path.unlink()
                yield SeedVR2Outcome(
                    job=job,
                    error=str(event.get("error") or "SeedVR2 item failed"),
                )
                continue
            if event_name != "item_complete":
                continue

            handled.add(token)
            try:
                worker_frames = int(event["frames"])
                stage = _validate_upscaled_video(
                    source,
                    stage_path,
                    worker_frames,
                )
                warning = _promote_with_source_streams(
                    job.input_path,
                    stage_path,
                    job.output_path,
                )
                validation_warning = _validate_final_video(
                    source,
                    stage,
                    job.output_path,
                )
                if validation_warning:
                    warning = "; ".join(
                        item
                        for item in (warning, validation_warning)
                        if item
                    )
                yield SeedVR2Outcome(
                    job=job,
                    output_path=job.output_path,
                    warning=warning,
                )
            except Exception as exc:
                with suppress(OSError):
                    stage_path.unlink()
                with suppress(OSError):
                    job.output_path.unlink()
                yield SeedVR2Outcome(job=job, error=str(exc))

        return_code = process.wait(timeout=30)
        event_reader.join(timeout=1)
        log_reader.join(timeout=1)
        while True:
            try:
                log_line = log_queue.get_nowait()
            except queue.Empty:
                break
            if log_line is not None:
                output_tail.append(log_line.rstrip())
        if return_code != 0 and fatal_error is None:
            fatal_error = f"SeedVR2 worker exited with code {return_code}"
        if fatal_error is not None and output_tail:
            fatal_error += f" (last output: {output_tail[-1]})"
        for token, (job, _, stage_path) in stages.items():
            if token in handled:
                continue
            with suppress(OSError):
                stage_path.unlink()
            yield SeedVR2Outcome(
                job=job,
                error=fatal_error or "SeedVR2 worker ended before this item",
            )
    finally:
        if process is not None:
            _terminate_process_tree(process, job_object)
        with suppress(OSError):
            manifest_path.unlink(missing_ok=True)
        with suppress(OSError):
            manifest_temp.unlink(missing_ok=True)
        for _, _, stage_path in prepared:
            with suppress(OSError):
                stage_path.unlink()


def run_seedvr2_batch(
    jobs: Sequence[SeedVR2Job],
    *,
    event_callback: SeedVR2EventCallback | None = None,
    cancel_event: threading.Event | None = None,
) -> Iterator[SeedVR2Outcome]:
    """Convert a worker-level failure into per-item recoverable outcomes."""
    handled: set[str] = set()
    try:
        for outcome in _run_seedvr2_batch_impl(
            jobs,
            event_callback=event_callback,
            cancel_event=cancel_event,
        ):
            handled.add(outcome.job.token)
            yield outcome
    except Exception as exc:
        for job in jobs:
            if job.token not in handled:
                yield SeedVR2Outcome(job=job, error=str(exc))
