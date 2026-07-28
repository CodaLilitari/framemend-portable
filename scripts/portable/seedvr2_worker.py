"""Isolated SeedVR2 batch worker for the portable Windows application.

This process intentionally imports the pinned upstream runtime only after CUDA
visibility and allocator settings are configured.  The parent Gradio process
can therefore release its watermark-removal models first, and process exit
provides a hard boundary for all SeedVR2 CUDA allocations.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import threading
import time
import traceback
from pathlib import Path
from typing import TextIO


EVENT_PREFIX = "SORAWM_EVENT "
_EMIT_LOCK = threading.Lock()
_PROTOCOL_STREAM: TextIO | None = None
_REDIRECTED_STDOUT_OWNER: TextIO | None = None


def _configure_protocol() -> None:
    """Reserve the original stdout pipe for events and route all logs to stderr."""
    global _PROTOCOL_STREAM, _REDIRECTED_STDOUT_OWNER
    if _PROTOCOL_STREAM is not None:
        return

    protocol_fd: int | None = None
    try:
        original_stdout = sys.stdout
        protocol_fd = os.dup(original_stdout.fileno())
        os.set_inheritable(protocol_fd, False)
        os.dup2(sys.stderr.fileno(), sys.stdout.fileno())
        _PROTOCOL_STREAM = os.fdopen(
            protocol_fd,
            "w",
            encoding="utf-8",
            errors="backslashreplace",
            buffering=1,
            newline="\n",
        )
        protocol_fd = None
        _REDIRECTED_STDOUT_OWNER = original_stdout
        sys.stdout = sys.stderr
    except (AttributeError, OSError, ValueError) as exc:
        if protocol_fd is not None:
            os.close(protocol_fd)
        raise RuntimeError(
            "Could not create the isolated SeedVR2 event channel"
        ) from exc


def _emit(event: str, **values) -> None:
    payload = {"event": event, **values}
    with _EMIT_LOCK:
        message = EVENT_PREFIX + json.dumps(payload, ensure_ascii=False) + "\n"
        if _PROTOCOL_STREAM is None:
            sys.stderr.write(message)
            sys.stderr.flush()
            return
        try:
            _PROTOCOL_STREAM.write(message)
            _PROTOCOL_STREAM.flush()
        except OSError:
            # The controller owns worker lifetime. If its private event pipe
            # disappears, stop immediately instead of leaving CUDA work alive.
            os._exit(3)


def _load_upstream(runtime_source: Path):
    inference_path = runtime_source / "inference_cli.py"
    if not inference_path.is_file():
        raise RuntimeError(
            f"Pinned SeedVR2 runtime is missing inference_cli.py: {runtime_source}"
        )

    os.environ.setdefault(
        "PYTORCH_CUDA_ALLOC_CONF",
        "backend:cudaMallocAsync",
    )
    os.environ.setdefault("CUDA_VISIBLE_DEVICES", "0")
    inherited_pythonpath = os.environ.get("PYTHONPATH", "")
    sys.path.insert(0, str(runtime_source))
    os.chdir(runtime_source)

    spec = importlib.util.spec_from_file_location(
        "_sorawm_seedvr2_upstream",
        inference_path,
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load the pinned SeedVR2 inference module")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    os.environ["PYTHONPATH"] = str(runtime_source) + (
        os.pathsep + inherited_pythonpath if inherited_pythonpath else ""
    )
    return module


def _upstream_arguments(
    upstream,
    *,
    first_input: str,
    model_dir: Path,
    dit_model: str,
    resolution: int,
    max_resolution: int,
    blocks_to_swap: int,
    chunk_size: int,
):
    cli_arguments = [
        str(Path(upstream.__file__).resolve()),
        first_input,
        "--output_format",
        "mp4",
        "--video_backend",
        "ffmpeg",
        "--model_dir",
        str(model_dir),
        "--dit_model",
        dit_model,
        "--resolution",
        str(resolution),
        "--max_resolution",
        str(max_resolution),
        "--batch_size",
        "5",
        "--uniform_batch_size",
        "--chunk_size",
        str(chunk_size),
        "--temporal_overlap",
        "3",
        "--cuda_device",
        "0",
        "--dit_offload_device",
        "cpu",
        "--vae_offload_device",
        "cpu",
        "--tensor_offload_device",
        "cpu",
        "--blocks_to_swap",
        str(blocks_to_swap),
        "--swap_io_components",
        "--vae_encode_tiled",
        "--vae_encode_tile_size",
        "1024",
        "--vae_encode_tile_overlap",
        "128",
        "--vae_decode_tiled",
        "--vae_decode_tile_size",
        "768",
        "--vae_decode_tile_overlap",
        "128",
        "--attention_mode",
        "sdpa",
        "--cache_dit",
        "--cache_vae",
        "--color_correction",
        "lab",
        "--seed",
        "42",
    ]
    previous_arguments = sys.argv
    try:
        sys.argv = cli_arguments
        return upstream.parse_arguments()
    finally:
        sys.argv = previous_arguments


def _read_jobs(manifest: Path) -> list[dict[str, str]]:
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if data.get("schema") != 1:
        raise RuntimeError("SeedVR2 worker manifest has an unsupported schema")
    jobs = data.get("jobs")
    if not isinstance(jobs, list) or not jobs:
        raise RuntimeError("SeedVR2 worker manifest has no jobs")
    seen_tokens: set[str] = set()
    for job in jobs:
        if not isinstance(job, dict):
            raise RuntimeError("SeedVR2 worker manifest contains an invalid job")
        for key in ("token", "input", "output"):
            if not isinstance(job.get(key), str) or not job[key]:
                raise RuntimeError(
                    f"SeedVR2 worker manifest job is missing {key!r}"
                )
        if job["token"] in seen_tokens:
            raise RuntimeError(
                f"SeedVR2 worker manifest repeats token {job['token']!r}"
            )
        seen_tokens.add(job["token"])
    return jobs


def _is_fatal_runtime_error(exc: Exception) -> bool:
    """Identify CUDA faults that make a shared runner unsafe to reuse."""
    error_type = type(exc).__name__.casefold()
    message = str(exc).casefold()
    return (
        "outofmemory" in error_type
        or "cuda out of memory" in message
        or "cuda error" in message
        or "cudnn_status" in message
        or "device-side assert" in message
        or "illegal memory access" in message
        or "unspecified launch failure" in message
        or "misaligned address" in message
        or "launch timeout" in message
        or "cublas_status" in message
    )


def _parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--runtime-source", type=Path, required=True)
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--dit-model", required=True)
    parser.add_argument("--resolution", type=int, default=1080)
    parser.add_argument("--max-resolution", type=int, default=1920)
    parser.add_argument("--blocks-to-swap", type=int, default=16)
    parser.add_argument("--chunk-size", type=int, default=45)
    return parser.parse_args()


def main() -> int:
    options = _parse_arguments()
    _configure_protocol()
    jobs = _read_jobs(options.manifest.resolve())
    upstream = _load_upstream(options.runtime_source.resolve())
    upstream_args = _upstream_arguments(
        upstream,
        first_input=jobs[0]["input"],
        model_dir=options.model_dir.resolve(),
        dit_model=options.dit_model,
        resolution=options.resolution,
        max_resolution=options.max_resolution,
        blocks_to_swap=options.blocks_to_swap,
        chunk_size=options.chunk_size,
    )
    runner_cache: dict[str, object] = {}
    device_list = ["0"]

    _emit("ready", total=len(jobs))
    for index, job in enumerate(jobs, start=1):
        token = job["token"]
        input_path = str(Path(job["input"]).resolve())
        output_path = str(Path(job["output"]).resolve())
        _emit(
            "item_start",
            token=token,
            index=index,
            total=len(jobs),
        )
        heartbeat_stop = threading.Event()
        item_started = time.monotonic()

        def emit_heartbeat() -> None:
            while not heartbeat_stop.wait(15):
                _emit(
                    "heartbeat",
                    token=token,
                    index=index,
                    total=len(jobs),
                    elapsed_seconds=int(time.monotonic() - item_started),
                )

        heartbeat = threading.Thread(
            target=emit_heartbeat,
            name=f"seedvr2-heartbeat-{index}",
            daemon=True,
        )
        heartbeat.start()
        try:
            frames = upstream.process_single_file(
                input_path,
                upstream_args,
                device_list,
                output_path,
                format_auto_detected=False,
                runner_cache=runner_cache,
            )
            if frames <= 0 or not Path(output_path).is_file():
                raise RuntimeError(
                    "SeedVR2 returned without creating a completed video"
                )
            _emit(
                "item_complete",
                token=token,
                index=index,
                total=len(jobs),
                frames=int(frames),
            )
        except Exception as exc:
            detail = str(exc) or type(exc).__name__
            _emit(
                "item_failed",
                token=token,
                index=index,
                total=len(jobs),
                error=detail,
                traceback=traceback.format_exc(limit=8),
            )
            if _is_fatal_runtime_error(exc):
                fatal_detail = (
                    "SeedVR2 CUDA state is no longer safe to reuse: "
                    f"{detail}"
                )
            else:
                fatal_detail = (
                    "SeedVR2 stopped after an item failure so its shared "
                    f"model state cannot be reused unsafely: {detail}"
                )
            _emit("fatal", token=token, error=fatal_detail)
            return 2
        finally:
            heartbeat_stop.set()
            heartbeat.join(timeout=1)

    _emit("finished", total=len(jobs))
    return 0


if __name__ == "__main__":
    try:
        exit_code = main()
    except KeyboardInterrupt:
        _emit("cancelled")
        raise
    except Exception as exc:
        _emit(
            "fatal",
            error=str(exc) or type(exc).__name__,
            traceback=traceback.format_exc(limit=12),
        )
        raise
    raise SystemExit(exit_code)
