# Added by FrameMend Portable, an independent fork of linkedlist771/SoraWatermarkCleaner.
"""Supported command-line adapter for FrameMend.

Parser construction uses only the Python standard library.  Heavy application
modules are imported inside command handlers so every ``--help`` path remains
free of model loading, CUDA initialization, downloads, Gradio startup, and
browser side effects.
"""

from __future__ import annotations

import argparse
import importlib
import importlib.metadata
import json
import os
import platform
import shutil
import signal
import subprocess
import sys
import threading
import traceback
from collections.abc import Sequence
from pathlib import Path
from types import ModuleType
from typing import Any

EXIT_SUCCESS = 0
EXIT_ITEM_FAILURE = 1
EXIT_USAGE_OR_SETUP = 2
EXIT_CANCELLED = 130

_CLEANERS = ("lama", "e2fgvi_hq", "propainter", "diffueraser", "unblend")
_STRENGTHS = ("low", "medium", "high", "ultra")
_UPSCALE_TARGETS = ("fhd", "qhd", "uhd", "1.5x", "2x", "3x", "4x")
_UPSCALE_MODELS = (
    "standard-high",
    "standard-ultra",
    "clean-high",
    "clean-ultra",
)
_UPSCALE_MODEL_VALUES = {
    "standard-high": "high",
    "standard-ultra": "ultra",
    "clean-high": "high_bitrate_high",
    "clean-ultra": "high_bitrate_ultra",
}
_MODEL_PACKS = ("propainter", "diffueraser")


def _enum_value(
    value: str,
    *,
    choices: tuple[str, ...],
    label: str,
) -> str:
    normalized = value.strip().casefold().replace("-", "_")
    if normalized not in choices:
        rendered = ", ".join(item.replace("_", "-") for item in choices)
        raise argparse.ArgumentTypeError(
            f"{label} must be one of: {rendered}"
        )
    return normalized


def _cleaner(value: str) -> str:
    return _enum_value(value, choices=_CLEANERS, label="cleaner")


def _output_quality(value: str) -> str:
    return _enum_value(
        value,
        choices=("balanced", "source_faithful", "lossless_master"),
        label="output quality",
    )


def _mask_coverage(value: str) -> str:
    return _enum_value(
        value,
        choices=("conservative", "standard", "wider"),
        label="mask coverage",
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="framemend",
        description=(
            "FrameMend Portable: an independent Sora watermark remover and "
            "optional NVIDIA RTX video cleanup/upscaling workflow."
        ),
    )
    parser.add_argument(
        "--version",
        action="version",
        version="FrameMend Portable 0.1.1",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    process = commands.add_parser(
        "process",
        help="Process one or more videos or directories.",
        description=(
            "Process files and directories sequentially. Directories are "
            "non-recursive unless --recursive is supplied."
        ),
    )
    process.add_argument(
        "inputs",
        nargs="+",
        type=Path,
        help="Input video files or directories.",
    )
    process.add_argument(
        "--recursive",
        action="store_true",
        help="Search input directories recursively.",
    )
    destination = process.add_mutually_exclusive_group()
    destination.add_argument(
        "--output",
        type=Path,
        help=(
            "Requested final output filename; requires one resolved input and "
            "uses a numeric suffix instead of overwriting an existing file."
        ),
    )
    destination.add_argument(
        "--output-dir",
        type=Path,
        help="Directory for collision-safe individual outputs.",
    )
    watermark = process.add_mutually_exclusive_group()
    watermark.add_argument(
        "--watermark",
        dest="watermark",
        action="store_true",
        help="Remove the watermark (default).",
    )
    watermark.add_argument(
        "--no-watermark",
        dest="watermark",
        action="store_false",
        help="Skip watermark removal.",
    )
    process.set_defaults(watermark=True)
    process.add_argument(
        "--cleaner",
        type=_cleaner,
        default="lama",
        metavar="{lama,e2fgvi-hq,propainter,diffueraser,unblend}",
        help=(
            "Watermark removal backend (default: lama). unblend reverses the "
            "one measured mark whose profile is installed in models/unblend "
            "and refuses every other mark."
        ),
    )
    process.add_argument(
        "--output-quality",
        type=_output_quality,
        default="source_faithful",
        metavar="{balanced,source-faithful,lossless-master}",
        help="Native cleaned-master encoding profile.",
    )
    process.add_argument(
        "--mask-coverage",
        type=_mask_coverage,
        default="standard",
        metavar="{conservative,standard,wider}",
        help="Temporal watermark-mask coverage.",
    )
    process.add_argument(
        "--denoise",
        choices=_STRENGTHS,
        metavar="{low,medium,high,ultra}",
        help="Enable same-resolution NVIDIA Denoise.",
    )
    process.add_argument(
        "--deblur",
        choices=_STRENGTHS,
        metavar="{low,medium,high,ultra}",
        help="Enable same-resolution NVIDIA Deblur after Denoise.",
    )
    process.add_argument(
        "--upscale",
        choices=_UPSCALE_TARGETS,
        metavar="{fhd,qhd,uhd,1.5x,2x,3x,4x}",
        help="Enable aspect-preserving NVIDIA upscaling.",
    )
    process.add_argument(
        "--upscale-model",
        choices=_UPSCALE_MODELS,
        default="standard-high",
        help="NVIDIA upscale quality semantics (default: standard-high).",
    )
    process.add_argument(
        "--codec",
        choices=("auto", "h264", "hevc"),
        default="auto",
        help="Final NVIDIA derivative codec (default: auto).",
    )
    clean_master = process.add_mutually_exclusive_group()
    clean_master.add_argument(
        "--preserve-clean-master",
        dest="preserve_clean_master",
        action="store_true",
        help=(
            "Keep the native watermark-removed master as well as the NVIDIA "
            "derivative (default)."
        ),
    )
    clean_master.add_argument(
        "--no-preserve-clean-master",
        dest="preserve_clean_master",
        action="store_false",
        help=(
            "After a validated NVIDIA derivative, remove only the generated "
            "native clean intermediate. Watermark-only jobs always keep it."
        ),
    )
    process.set_defaults(preserve_clean_master=True)
    process.add_argument(
        "--accept-noncommercial-terms",
        action="store_true",
        help="Explicitly accept applicable non-commercial model terms.",
    )
    process.add_argument(
        "--accept-nvidia-terms",
        action="store_true",
        help="Explicitly accept the NVIDIA VFX terms.",
    )
    process.add_argument(
        "--accept-unresolved-licenses",
        action="store_true",
        help=(
            "Acknowledge applicable unresolved license warnings. This is not "
            "a permission grant."
        ),
    )

    recover = commands.add_parser(
        "recover",
        help="List, resume, or dismiss an interrupted batch.",
    )
    recover.add_argument(
        "manifest",
        nargs="?",
        type=Path,
        help=(
            "Exact recovery JSON path, a batch directory containing "
            "batch_state.json, or an output directory containing one .fm-b "
            "sidecar."
        ),
    )
    recover.add_argument(
        "--root",
        type=Path,
        help="CLI output root to search when listing interrupted batches.",
    )
    recover.add_argument(
        "--dismiss",
        action="store_true",
        help="Mark the selected batch abandoned without deleting files.",
    )
    recover.add_argument(
        "--accept-noncommercial-terms",
        action="store_true",
        help=(
            "Re-accept applicable non-commercial terms when resuming a "
            "migrated or stale recovery record."
        ),
    )
    recover.add_argument(
        "--accept-nvidia-terms",
        action="store_true",
        help="Re-accept the NVIDIA VFX terms for the recovered batch.",
    )
    recover.add_argument(
        "--accept-unresolved-licenses",
        action="store_true",
        help=(
            "Re-acknowledge unresolved license warnings for recovery. This "
            "is not a permission grant."
        ),
    )

    commands.add_parser(
        "doctor",
        help="Inspect the local Windows/NVIDIA/FFmpeg setup without loading CUDA.",
    )

    models = commands.add_parser(
        "models",
        help="Inspect or install optional verified model packs.",
    )
    model_commands = models.add_subparsers(
        dest="models_command",
        required=True,
    )
    model_status = model_commands.add_parser(
        "status",
        help="Show optional model-pack readiness.",
    )
    model_status.add_argument(
        "packs",
        nargs="*",
        choices=_MODEL_PACKS,
        metavar="PACK",
        help="Pack name; omit to inspect every optional pack.",
    )
    model_status.add_argument(
        "--model-dir",
        type=Path,
        help="Override the base model directory.",
    )
    model_install = model_commands.add_parser(
        "install",
        help="Download and verify one or more optional model packs.",
    )
    model_install.add_argument(
        "packs",
        nargs="+",
        choices=_MODEL_PACKS,
        metavar="PACK",
    )
    model_install.add_argument(
        "--model-dir",
        type=Path,
        help="Override the base model directory.",
    )
    model_install.add_argument(
        "--accept-noncommercial-terms",
        action="store_true",
    )
    model_install.add_argument(
        "--accept-unresolved-licenses",
        action="store_true",
        help="Acknowledgment only; this is not a permission grant.",
    )
    model_install.add_argument("--force", action="store_true")

    licenses = commands.add_parser(
        "licenses",
        help="Inspect the technical license/provenance inventory.",
    )
    licenses.add_argument(
        "--json",
        action="store_true",
        help="Emit the machine-readable report.",
    )

    web = commands.add_parser(
        "web",
        help="Launch the local Web UI.",
    )
    web.add_argument(
        "--open-browser",
        action="store_true",
        help="Open the local UI in the default browser.",
    )
    return parser


def _load_pipeline() -> ModuleType:
    return importlib.import_module("framemend.pipeline")


def _load_recovery() -> ModuleType:
    return importlib.import_module("framemend.batch_recovery")


def _print_event(event: object) -> None:
    message = getattr(event, "message", str(event))
    kind = getattr(event, "kind", "")
    output_path = getattr(event, "output_path", None)
    stream = sys.stdout if kind == "output_ready" else sys.stderr
    if kind == "output_ready" and output_path is not None:
        print(str(output_path), file=stream, flush=True)
    elif kind != "item_progress":
        print(message, file=stream, flush=True)


def _install_cancel_handler(cancel_event: threading.Event):
    if threading.current_thread() is not threading.main_thread():
        return None
    previous = signal.getsignal(signal.SIGINT)

    def request_cancel(_signum: int, _frame: object) -> None:
        if cancel_event.is_set():
            raise KeyboardInterrupt
        cancel_event.set()
        print(
            "Cancellation requested; finishing the current safe boundary...",
            file=sys.stderr,
            flush=True,
        )

    signal.signal(signal.SIGINT, request_cancel)
    return previous


def _restore_cancel_handler(previous: object) -> None:
    if previous is not None:
        signal.signal(signal.SIGINT, previous)


def _result_exit_code(result: object) -> int:
    if bool(getattr(result, "cancelled", False)):
        return EXIT_CANCELLED
    if tuple(getattr(result, "failures", ())):
        return EXIT_ITEM_FAILURE
    return EXIT_SUCCESS


def _print_result(result: object) -> None:
    for warning in tuple(getattr(result, "warnings", ())):
        print(f"Warning: {warning}", file=sys.stderr)
    for failure in tuple(getattr(result, "failures", ())):
        print(f"Failed: {failure}", file=sys.stderr)
    manifest = getattr(result, "manifest_path", None)
    if manifest is not None:
        print(f"Batch state: {manifest}", file=sys.stderr)


def _run_pipeline_request(pipeline_module: ModuleType, request: object) -> int:
    processor = pipeline_module.BatchPipeline(event_callback=_print_event)
    result = processor.run(request)
    _print_result(result)
    return _result_exit_code(result)


def _command_process(args: argparse.Namespace) -> int:
    pipeline = _load_pipeline()
    inputs = pipeline.expand_inputs(args.inputs, recursive=args.recursive)
    if not inputs:
        print(
            "Setup failed: no supported input videos were found.",
            file=sys.stderr,
        )
        return EXIT_USAGE_OR_SETUP
    if args.output is not None and len(inputs) != 1:
        print(
            "Setup failed: --output requires exactly one resolved input video.",
            file=sys.stderr,
        )
        return EXIT_USAGE_OR_SETUP

    settings = pipeline.BatchSettings(
        watermark=args.watermark,
        cleaner=args.cleaner,
        output_quality=args.output_quality,
        mask_coverage=args.mask_coverage,
        denoise_strength=args.denoise,
        deblur_strength=args.deblur,
        upscale_target=args.upscale,
        upscale_quality=_UPSCALE_MODEL_VALUES[args.upscale_model],
        codec=args.codec,
        preserve_clean_master=args.preserve_clean_master,
        accept_noncommercial_terms=args.accept_noncommercial_terms,
        accept_nvidia_terms=args.accept_nvidia_terms,
        accept_unresolved_licenses=args.accept_unresolved_licenses,
    )
    cancel_event = threading.Event()
    request = pipeline.BatchRequest(
        inputs=inputs,
        output_dir=args.output_dir,
        explicit_output=args.output,
        settings=settings,
        cancel_event=cancel_event,
        interface="cli",
    )
    previous = _install_cancel_handler(cancel_event)
    try:
        return _run_pipeline_request(pipeline, request)
    finally:
        _restore_cancel_handler(previous)


def _default_recovery_root() -> Path:
    configured = os.environ.get("FRAMEMEND_DATA_DIR")
    data_root = (
        Path(configured).expanduser().resolve()
        if configured
        else Path(__file__).resolve().parents[1] / "user_data"
    )
    return data_root / "cli_outputs"


def _manifest_path(value: Path) -> Path:
    path = value.expanduser().resolve()
    if not path.is_dir():
        return path
    direct = path / "batch_state.json"
    if direct.is_file():
        return direct
    metadata_root = path if path.name == ".fm-b" else path / ".fm-b"
    sidecars = sorted(
        (candidate.resolve() for candidate in metadata_root.glob("*.json")),
        key=lambda candidate: (str(candidate).casefold(), str(candidate)),
    )
    if len(sidecars) == 1:
        return sidecars[0]
    if len(sidecars) > 1:
        raise ValueError(
            "The output directory contains multiple recovery sidecars; "
            "pass the exact .fm-b JSON path."
        )
    return direct


def _command_recover(args: argparse.Namespace) -> int:
    recovery = _load_recovery()
    if args.manifest is None:
        if args.dismiss:
            print(
                "Setup failed: --dismiss requires a recovery manifest.",
                file=sys.stderr,
            )
            return EXIT_USAGE_OR_SETUP
        root = (
            args.root.expanduser().resolve()
            if args.root is not None
            else _default_recovery_root()
        )
        batches = recovery.list_recoverable_batches(root)
        if not batches:
            print(f"No recoverable batches found under {root}.")
            return EXIT_SUCCESS
        for batch in batches:
            print(
                f"{batch.manifest_path}\t{batch.pending_items}/"
                f"{batch.total_items} pending\t{batch.updated_at}"
            )
        return EXIT_SUCCESS

    manifest = _manifest_path(args.manifest)
    if args.dismiss:
        pipeline = _load_pipeline()
        pipeline.dismiss_recovery_manifest(manifest)
        print(f"Marked batch abandoned: {manifest}")
        return EXIT_SUCCESS

    pipeline = _load_pipeline()
    cancel_event = threading.Event()
    request = pipeline.BatchRequest(
        recovery_manifest=manifest,
        cancel_event=cancel_event,
        recovery_accept_noncommercial_terms=(
            args.accept_noncommercial_terms
        ),
        recovery_accept_nvidia_terms=args.accept_nvidia_terms,
        recovery_accept_unresolved_licenses=(
            args.accept_unresolved_licenses
        ),
        interface="cli",
    )
    previous = _install_cancel_handler(cancel_event)
    try:
        return _run_pipeline_request(pipeline, request)
    finally:
        _restore_cancel_handler(previous)


def _find_ffmpeg() -> Path | None:
    repository_root = Path(__file__).resolve().parents[1]
    bundled = repository_root / "ffmpeg" / (
        "ffmpeg.exe" if os.name == "nt" else "ffmpeg"
    )
    if bundled.is_file():
        return bundled
    discovered = shutil.which("ffmpeg")
    return Path(discovered).resolve() if discovered else None


def _query_nvidia() -> tuple[bool, str]:
    executable = shutil.which("nvidia-smi")
    if not executable:
        return False, "nvidia-smi was not found"
    try:
        completed = subprocess.run(
            [
                executable,
                "--query-gpu=name,driver_version,memory.total",
                "--format=csv,noheader",
            ],
            capture_output=True,
            check=False,
            text=True,
            timeout=8,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return False, f"nvidia-smi failed: {exc}"
    detail = completed.stdout.strip() or completed.stderr.strip()
    return completed.returncode == 0 and bool(completed.stdout.strip()), detail


def _command_doctor(_args: argparse.Namespace) -> int:
    supported_python = (3, 12) <= sys.version_info[:2] < (3, 14)
    ffmpeg = _find_ffmpeg()
    nvidia_ok, nvidia_detail = _query_nvidia()
    try:
        torch_version = importlib.metadata.version("torch")
    except importlib.metadata.PackageNotFoundError:
        torch_version = "not installed"

    checks = (
        (
            supported_python,
            "Python",
            f"{platform.python_version()} at {sys.executable}",
        ),
        (ffmpeg is not None, "FFmpeg", str(ffmpeg or "not found")),
        (nvidia_ok, "NVIDIA", nvidia_detail or "no GPU rows returned"),
        (torch_version != "not installed", "PyTorch package", torch_version),
    )
    for passed, label, detail in checks:
        print(f"[{'OK' if passed else 'FAIL'}] {label}: {detail}")
    print(
        "Doctor used package metadata and nvidia-smi only; it did not "
        "initialize CUDA or load any model."
    )
    return (
        EXIT_SUCCESS
        if all(passed for passed, _label, _detail in checks)
        else EXIT_USAGE_OR_SETUP
    )


def _model_root(models: ModuleType, pack: Any, base: Path | None) -> Path:
    if base is None:
        return models.model_pack_root(pack)
    return (
        base.expanduser().resolve()
        / "optional"
        / pack.name
    )


def _print_model_status(status: Any) -> None:
    pack = status.pack
    state = "ready" if bool(status.ready) else "not ready"
    print(f"{pack.display_name}: {state}")
    print(f"Location: {status.root}")
    if not bool(status.ready):
        print(status.actionable_message())


def _command_models(args: argparse.Namespace) -> int:
    models = importlib.import_module("framemend.model_packs")
    packs = tuple(args.packs) or _MODEL_PACKS
    if args.models_command == "status":
        for index, name in enumerate(packs):
            if index:
                print()
            pack = models.get_model_pack(name)
            status = models.inspect_model_pack(
                pack,
                root=_model_root(models, pack, args.model_dir),
            )
            _print_model_status(status)
        return EXIT_SUCCESS

    cancel_event = threading.Event()
    previous = _install_cancel_handler(cancel_event)
    try:
        for name in packs:
            pack = models.get_model_pack(name)

            def progress(
                artifact: object,
                downloaded: int,
                total: int,
                *,
                _pack_name: str = name,
            ) -> None:
                label = getattr(artifact, "name", _pack_name)
                percent = int(downloaded * 100 / total) if total else 0
                print(f"{label}: {percent}%", file=sys.stderr)

            installed = models.install_model_pack(
                pack,
                root=_model_root(models, pack, args.model_dir),
                accept_noncommercial=args.accept_noncommercial_terms,
                accept_unresolved_licenses=args.accept_unresolved_licenses,
                force=args.force,
                progress_callback=progress,
                cancel_event=cancel_event,
            )
            print(f"{pack.display_name} verified at {installed}")
        return EXIT_SUCCESS
    except models.ModelPackCancelled as exc:
        print(f"Cancelled: {exc}", file=sys.stderr)
        return EXIT_CANCELLED
    finally:
        _restore_cancel_handler(previous)


def _command_licenses(args: argparse.Namespace) -> int:
    compliance = importlib.import_module("framemend.compliance")
    report = compliance.build_compliance_report()
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(compliance.format_compliance_report(report))
    return EXIT_SUCCESS


def _command_web(args: argparse.Namespace) -> int:
    os.environ["FRAMEMEND_OPEN_BROWSER"] = (
        "1" if args.open_browser else "0"
    )
    host = os.environ.get("FRAMEMEND_GRADIO_HOST", "127.0.0.1")
    configured_port = os.environ.get("FRAMEMEND_GRADIO_PORT")
    if configured_port:
        print(f"Local UI: http://{host}:{configured_port}")
    else:
        print(
            "Starting the local UI; Gradio will print the selected local URL "
            "below."
        )

    diagnostics_module = importlib.import_module("framemend.diagnostics")
    configured_root = os.environ.get("FRAMEMEND_DATA_DIR")
    diagnostics = diagnostics_module.start_run_diagnostics(
        Path(configured_root) if configured_root else None
    )
    try:
        web_app = importlib.import_module("gradio_app")
        if diagnostics is not None:
            diagnostics.record_event("web_app_imported", interface="cli")
            diagnostics.set_activity("web_app_ready", interface="cli")
        web_app.main()
    except KeyboardInterrupt:
        if diagnostics is not None:
            diagnostics.close(outcome="interrupted")
        return EXIT_CANCELLED
    except BaseException as exc:
        traceback.print_exc()
        if diagnostics is not None:
            diagnostics.close(outcome="failed", error=exc)
        raise
    else:
        if diagnostics is not None:
            diagnostics.close(outcome="completed")
        return EXIT_SUCCESS


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a stable process exit code."""
    parser = _build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    handlers = {
        "process": _command_process,
        "recover": _command_recover,
        "doctor": _command_doctor,
        "models": _command_models,
        "licenses": _command_licenses,
        "web": _command_web,
    }
    try:
        return handlers[args.command](args)
    except KeyboardInterrupt:
        print("Cancelled.", file=sys.stderr)
        return EXIT_CANCELLED
    except Exception as exc:  # noqa: BLE001 - stable CLI setup exit contract
        print(f"Setup failed: {exc}", file=sys.stderr)
        return EXIT_USAGE_OR_SETUP
