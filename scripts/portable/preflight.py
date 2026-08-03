# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
"""Validate a FrameMend Portable private Windows runtime."""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import importlib
import importlib.metadata
import json
import os
import re
import subprocess
import sys
from pathlib import Path

MODEL_SPECS = {
    "best.pt": (
        19_159_322,
        "79b44170111bd206d4964966b3b35adef1b3b15e7acf6427a95d35a2c715f987",
    ),
    "big-lama.pt": (
        205_669_692,
        "344c77bbcb158f17dd143070d1e789f38a66c04202311ae3a258ef66667a9ea9",
    ),
    "checkpoint/E2FGVI-HQ-CVPR22.pth": (
        164_535_938,
        "afff989d41205598a79ce24630b9c83af4b0a06f45b137979a25937d94c121a5",
    ),
}

PACKAGE_VERSIONS = {
    "accelerate": "1.14.0",
    "diffusers": "0.39.0",
    "einops": "0.8.2",
    "fastapi": "0.115.12",
    "ffmpeg-python": "0.2.0",
    "gradio": "5.49.1",
    "loguru": "0.7.3",
    "numpy": "2.2.6",
    "opencv-python": "4.12.0.88",
    "pandas": "2.3.3",
    "peft": "0.19.1",
    "pydantic": "2.11.10",
    "requests": "2.32.5",
    "ruptures": "1.1.10",
    "safetensors": "0.8.0",
    "scikit-learn": "1.7.2",
    "scipy": "1.18.0",
    "starlette": "0.46.2",
    "tqdm": "4.67.1",
    "transformers": "5.14.1",
    "ultralytics": "8.3.213",
    "uvicorn": "0.34.2",
}

APP_LOCAL_RUNTIME_SPECS = {
    "msvcp140.dll": (
        557_728,
        "0f885b509a685d2bbfa652fed26b5fb31d88fbdab0a978c641d1c7b8aa460aa9",
    ),
    "vcomp140.dll": (
        193_152,
        "55aba23cdcd6484fbb06f4155b8ca75adfce7a881f10afd0c49457165e677164",
    ),
}


def _inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _run_binary(path: Path, argument: str) -> str:
    result = subprocess.run(
        [str(path), argument],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=20,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"{path.name} returned exit code {result.returncode}")
    return (result.stdout or result.stderr).splitlines()[0]


def _normalize_distribution_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _locked_versions(lock_path: Path) -> dict[str, str]:
    locked: dict[str, str] = {}
    pattern = re.compile(r"^([A-Za-z0-9_.-]+)==([^\\\s]+)")
    with lock_path.open(encoding="utf-8") as lock_file:
        for line in lock_file:
            match = pattern.match(line)
            if match:
                locked[_normalize_distribution_name(match.group(1))] = match.group(2)
    return locked


def _loaded_windows_module(name: str) -> Path | None:
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.GetModuleHandleW.argtypes = [ctypes.c_wchar_p]
    kernel32.GetModuleHandleW.restype = ctypes.c_void_p
    kernel32.GetModuleFileNameW.argtypes = [
        ctypes.c_void_p,
        ctypes.c_wchar_p,
        ctypes.c_uint32,
    ]
    handle = kernel32.GetModuleHandleW(name)
    if not handle:
        return None
    buffer = ctypes.create_unicode_buffer(32_768)
    if not kernel32.GetModuleFileNameW(handle, buffer, len(buffer)):
        return None
    return Path(buffer.value).resolve()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--require-cuda", action="store_true")
    args = parser.parse_args()

    root = args.root.resolve()
    failures: list[str] = []
    warnings: list[str] = []
    root_text = str(root)
    if root_text not in sys.path:
        sys.path.insert(0, root_text)
    runtime_license_inventory: list[dict] = []
    compliance = None

    try:
        compliance = importlib.import_module("framemend.compliance")
        compliance.load_component_manifest(
            root / "THIRD_PARTY_COMPONENTS.json"
        )
        compliance.load_asset_manifest(root / "ASSET_PROVENANCE.json")
        print("[OK] component and asset provenance manifests")
    except Exception as exc:
        failures.append(f"compliance manifest validation failed: {exc}")

    if sys.version_info[:3] != (3, 12, 10):
        failures.append(
            f"expected private Python 3.12.10, found {sys.version.split()[0]}"
        )
    if not _inside(Path(sys.executable), root):
        failures.append(f"Python is not inside the portable folder: {sys.executable}")

    lock_path = root / "requirements-portable-windows.txt"
    if not lock_path.is_file():
        failures.append(f"missing dependency lock: {lock_path}")
    else:
        locked_versions = _locked_versions(lock_path)
        if not locked_versions:
            failures.append(f"dependency lock contains no pinned packages: {lock_path}")
        for distribution_name, expected_version in locked_versions.items():
            try:
                actual_version = importlib.metadata.version(distribution_name)
            except importlib.metadata.PackageNotFoundError:
                failures.append(f"missing locked package: {distribution_name}")
                continue
            if actual_version != expected_version:
                failures.append(
                    f"expected locked {distribution_name} {expected_version}, "
                    f"found {actual_version}"
                )

    for variable in (
        "FRAMEMEND_DATA_DIR",
        "FRAMEMEND_MODEL_DIR",
        "XDG_CACHE_HOME",
        "TORCH_HOME",
        "HF_HOME",
        "YOLO_CONFIG_DIR",
        "GRADIO_TEMP_DIR",
        "MPLCONFIGDIR",
        "PYTHONPYCACHEPREFIX",
        "CUDA_CACHE_PATH",
        "TORCHINDUCTOR_CACHE_DIR",
        "TRITON_CACHE_DIR",
        "TEMP",
        "TMP",
    ):
        value = os.environ.get(variable)
        if not value:
            failures.append(f"{variable} is not configured")
        elif not _inside(Path(value), root):
            failures.append(f"{variable} escapes the portable folder: {value}")

    imports = {
        "accelerate": "Accelerate",
        "diffusers": "Diffusers",
        "einops": "Einops",
        "torch": "PyTorch",
        "torchvision": "TorchVision",
        "cv2": "OpenCV",
        "gradio": "Gradio",
        "ultralytics": "Ultralytics",
        "ffmpeg": "ffmpeg-python",
        "ruptures": "ruptures",
        "sklearn": "scikit-learn",
        "requests": "requests",
        "peft": "PEFT",
        "safetensors": "Safetensors",
        "scipy": "SciPy",
        "transformers": "Transformers",
    }
    imported = {}
    for module_name, display_name in imports.items():
        try:
            imported[module_name] = importlib.import_module(module_name)
        except Exception as exc:
            failures.append(f"{display_name} import failed: {exc}")

    for distribution_name, expected_version in PACKAGE_VERSIONS.items():
        try:
            actual_version = importlib.metadata.version(distribution_name)
        except importlib.metadata.PackageNotFoundError:
            failures.append(f"missing package: {distribution_name}")
            continue
        if actual_version != expected_version:
            failures.append(
                f"expected {distribution_name} {expected_version}, "
                f"found {actual_version}"
            )

    python_root = Path(sys.executable).resolve().parent
    try:
        if compliance is None:
            raise RuntimeError("compliance module did not load")
        runtime_license_inventory = compliance.runtime_distribution_inventory(
            site_packages=python_root / "Lib" / "site-packages",
            lock_path=lock_path,
        )
        unresolved_runtime = [
            item["name"]
            for item in runtime_license_inventory
            if item["status"] != "installed"
        ]
        if unresolved_runtime:
            warnings.append(
                "runtime license metadata requires review for: "
                + ", ".join(unresolved_runtime)
            )
        if any(
            item.get("audit_status") != "verified"
            for item in runtime_license_inventory
        ):
            warnings.append(
                "the generated runtime component inventory is a technical "
                "metadata audit, not verified redistribution clearance; "
                "FullOffline remains local-only"
            )
        print(
            "[OK] runtime license inventory: "
            f"{len(runtime_license_inventory)} locked distributions"
        )
    except Exception as exc:
        failures.append(f"runtime license inventory failed: {exc}")
    for runtime_name, (expected_size, expected_hash) in APP_LOCAL_RUNTIME_SPECS.items():
        runtime_path = python_root / runtime_name
        if not runtime_path.is_file():
            failures.append(f"missing app-local Microsoft C++ runtime: {runtime_path}")
        elif runtime_path.stat().st_size != expected_size:
            failures.append(f"invalid app-local runtime size: {runtime_path}")
        elif _sha256(runtime_path).lower() != expected_hash:
            failures.append(f"invalid app-local runtime SHA-256: {runtime_path}")

    torch = imported.get("torch")
    torchvision = imported.get("torchvision")
    if torch is not None:
        if not str(torch.__version__).startswith("2.12.1"):
            failures.append(f"expected PyTorch 2.12.1, found {torch.__version__}")
        if torch.version.cuda != "13.2":
            failures.append(
                f"expected the CUDA 13.2 PyTorch build, found CUDA {torch.version.cuda}"
            )

        cuda_available = bool(torch.cuda.is_available())
        if cuda_available:
            device_name = torch.cuda.get_device_name(0)
            capability = torch.cuda.get_device_capability(0)
            arch_list = set(torch.cuda.get_arch_list())
            if capability >= (12, 0) and "sm_120" not in arch_list:
                failures.append(
                    "this PyTorch build lacks sm_120 support required by RTX 50-series"
                )
            print(
                f"[OK] CUDA: {device_name}, capability {capability[0]}.{capability[1]}, "
                f"PyTorch {torch.__version__}"
            )
        else:
            message = (
                "CUDA is unavailable. LaMa can use its slow CPU fallback; "
                "E2FGVI-HQ, ProPainter, and DiffuEraser are disabled."
            )
            if args.require_cuda:
                failures.append(message)
            else:
                warnings.append(message)

    if torchvision is not None and not str(torchvision.__version__).startswith(
        "0.27.1"
    ):
        failures.append(
            f"expected TorchVision 0.27.1, found {torchvision.__version__}"
        )

    loaded_msvcp = _loaded_windows_module("msvcp140.dll")
    expected_msvcp = (python_root / "msvcp140.dll").resolve()
    if loaded_msvcp is None:
        failures.append("Microsoft msvcp140.dll was not loaded with the native runtime")
    elif loaded_msvcp != expected_msvcp:
        failures.append(
            "Microsoft C++ runtime escaped the portable folder: "
            f"{loaded_msvcp}"
        )
    else:
        print(f"[OK] app-local Microsoft C++ runtime: {loaded_msvcp}")

    for binary_name in ("ffmpeg.exe", "ffprobe.exe"):
        binary_path = root / "ffmpeg" / binary_name
        if not binary_path.is_file():
            failures.append(f"missing bundled binary: {binary_path}")
            continue
        try:
            first_line = _run_binary(binary_path, "-version")
            print(f"[OK] {binary_name}: {first_line}")
        except Exception as exc:
            failures.append(str(exc))

    model_root = Path(
        os.environ.get("FRAMEMEND_MODEL_DIR", root / "models")
    ).resolve()
    for relative_path, (expected_size, expected_hash) in MODEL_SPECS.items():
        model_path = model_root / relative_path
        if not model_path.exists():
            continue
        if model_path.stat().st_size != expected_size:
            failures.append(f"invalid model size: {model_path}")
        elif _sha256(model_path).lower() != expected_hash:
            failures.append(f"invalid model SHA-256: {model_path}")
        else:
            print(f"[OK] verified model: {relative_path}")

    if not args.quick and not failures:
        try:
            importlib.import_module("framemend.core")
            importlib.import_module("gradio_app")
            web_i18n = importlib.import_module("framemend.web_i18n")
            missing_translations = web_i18n.validate_translations()
            if missing_translations:
                raise RuntimeError(
                    "incomplete web translations: "
                    f"{missing_translations}"
                )
            print("[OK] application imports")
        except Exception as exc:
            failures.append(f"application import failed: {exc}")

    report = {
        "root": str(root),
        "python": sys.version.split()[0],
        "cuda_available": bool(
            torch is not None and torch.cuda.is_available()
        ),
        "failures": failures,
        "warnings": warnings,
    }
    if args.quick:
        report["runtime_license_inventory_count"] = len(
            runtime_license_inventory
        )
    else:
        report["runtime_license_inventory"] = runtime_license_inventory
    print(json.dumps(report, indent=2))
    for warning in warnings:
        print(f"[WARNING] {warning}")
    if failures:
        for failure in failures:
            print(f"[FAIL] {failure}", file=sys.stderr)
        return 1
    print("[OK] portable runtime preflight passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
