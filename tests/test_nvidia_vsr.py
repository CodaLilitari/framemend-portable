import hashlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from framemend import nvidia_vsr
from framemend.nvidia_vsr import (
    NVIDIA_VFX_EMBEDDED_LICENSES,
    NVIDIA_VFX_VERSION,
    NvidiaVFXJob,
    NvidiaVFXRuntimeStatus,
    NvidiaVSRError,
    VideoProbe,
    inspect_nvidia_vfx_runtime,
    nvidia_vfx_candidate,
    prepare_nvidia_vfx_runtime,
    run_nvidia_vfx_batch,
    target_dimensions,
)


def make_embedded_license_fixture(
    runtime_root: Path,
    *,
    content: bytes = b"FrameMend NVIDIA license verification fixture\n",
) -> dict[str, dict[str, int | str]]:
    relative_path = (
        "nvidia_vfx-0.1.0.1.dist-info/licenses/packaging/"
        "NVIDIA-License-Fixture.txt"
    )
    target = runtime_root.joinpath(*relative_path.split("/"))
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    return {
        relative_path: {
            "size": len(content),
            "sha256": hashlib.sha256(content).hexdigest(),
        }
    }


def write_runtime_identity_fixture(
    runtime_root: Path,
    *,
    wheel_sha256: str | None = None,
    package_version: str | None = None,
) -> None:
    payload = {
        **nvidia_vsr._runtime_identity_payload(),
        "installed_at_utc": "2026-08-03T12:00:00+00:00",
    }
    if wheel_sha256 is not None:
        payload["wheel_sha256"] = wheel_sha256
    if package_version is not None:
        payload["package_version"] = package_version
    (runtime_root / nvidia_vsr._RUNTIME_IDENTITY_FILENAME).write_text(
        json.dumps(payload),
        encoding="utf-8",
    )


def write_nvidia_distribution_fixture(runtime_root: Path, version: str) -> None:
    distribution = runtime_root / f"nvidia_vfx-{version}.dist-info"
    distribution.mkdir(parents=True, exist_ok=True)
    (distribution / "METADATA").write_text(
        f"Metadata-Version: 2.1\nName: nvidia-vfx\nVersion: {version}\n",
        encoding="utf-8",
    )


def make_probe(
    path: Path,
    *,
    width: int = 1280,
    height: int = 720,
    fps: float = 30.0,
    nominal_fps: float | None = None,
    frames: int | None = 300,
    pixel_format: str = "yuv420p",
    bits_per_raw_sample: int | None = 8,
    color_transfer: str = "bt709",
    color_primaries: str = "bt709",
    color_space: str = "bt709",
    color_range: str = "tv",
    sample_aspect_ratio: str = "1:1",
    rotation_degrees: float = 0.0,
    chroma_location: str = "left",
    codec_name: str = "h264",
    audio_streams: int = 1,
) -> VideoProbe:
    return VideoProbe(
        path=path,
        width=width,
        height=height,
        fps=fps,
        nominal_fps=fps if nominal_fps is None else nominal_fps,
        duration=(frames / fps if frames is not None else 10.0),
        frames=frames,
        audio_streams=audio_streams,
        ancillary_streams=0,
        pixel_format=pixel_format,
        bits_per_raw_sample=bits_per_raw_sample,
        color_transfer=color_transfer,
        color_primaries=color_primaries,
        color_space=color_space,
        color_range=color_range,
        sample_aspect_ratio=sample_aspect_ratio,
        rotation_degrees=rotation_degrees,
        chroma_location=chroma_location,
        codec_name=codec_name,
    )


class _FakeResponse:
    def __init__(self, content: bytes, *, status: int = 200):
        self._stream = io.BytesIO(content)
        self.status = status

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def getcode(self) -> int:
        return self.status

    def read(self, size: int = -1) -> bytes:
        return self._stream.read(size)


def load_worker_module():
    worker_path = (
        Path(__file__).resolve().parents[1]
        / "scripts"
        / "portable"
        / "nvidia_vsr_worker.py"
    )
    module_name = f"_framemend_nvidia_vsr_worker_test_{id(worker_path)}"
    spec = importlib.util.spec_from_file_location(module_name, worker_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load NVIDIA VSR worker for testing")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


class NvidiaVSRGeometryTests(unittest.TestCase):
    def test_resolution_targets_preserve_landscape_aspect(self):
        details = make_probe(Path("landscape.mp4"), width=1280, height=704)

        self.assertEqual(target_dimensions(details, "fhd"), (1920, 1056, 1.5))
        self.assertEqual(target_dimensions(details, "qhd"), (2560, 1408, 2.0))
        self.assertEqual(target_dimensions(details, "uhd"), (3840, 2112, 3.0))

    def test_portrait_target_uses_portrait_envelope_without_warping(self):
        details = make_probe(Path("portrait.mp4"), width=704, height=1280)

        width, height, scale = target_dimensions(details, "uhd")

        self.assertEqual((width, height, scale), (2112, 3840, 3.0))
        self.assertAlmostEqual(
            width / height,
            details.width / details.height,
            places=7,
        )

    def test_explicit_scale_is_capped_at_four_and_dimensions_are_even(self):
        details = make_probe(Path("small.mp4"), width=641, height=359)

        width, height, scale = target_dimensions(details, "4x")

        self.assertEqual((width, height), (2564, 1436))
        self.assertEqual(scale, 4.0)
        self.assertEqual(width % 2, 0)
        self.assertEqual(height % 2, 0)
        self.assertLessEqual(width / details.width, 4.0)
        self.assertLessEqual(height / details.height, 4.0)

    def test_target_envelope_is_also_capped_at_four(self):
        details = make_probe(Path("tiny.mp4"), width=320, height=240)

        self.assertEqual(
            target_dimensions(details, "uhd"),
            (1280, 960, 4.0),
        )

    def test_candidate_accepts_sdr_cfr_and_rejects_ineligible_inputs(self):
        path = Path("clean.mp4")
        cases = (
            (make_probe(path), "uhd", True),
            (
                make_probe(
                    path,
                    fps=24.0,
                    nominal_fps=30.0,
                ),
                "uhd",
                False,
            ),
            (
                make_probe(
                    path,
                    pixel_format="yuv420p10le",
                    bits_per_raw_sample=10,
                    color_transfer="smpte2084",
                    color_primaries="bt2020",
                    color_space="bt2020nc",
                ),
                "uhd",
                False,
            ),
            (
                make_probe(path, width=3840, height=2160),
                "uhd",
                False,
            ),
            (
                make_probe(path, sample_aspect_ratio="4:3"),
                "uhd",
                False,
            ),
            (
                make_probe(path, rotation_degrees=90),
                "uhd",
                False,
            ),
        )

        for details, target, expected in cases:
            with self.subTest(details=details, target=target):
                with patch.object(
                    nvidia_vsr,
                    "probe_video",
                    return_value=details,
                ):
                    eligible, returned = nvidia_vfx_candidate(path, target)
                self.assertIs(returned, details)
                self.assertEqual(eligible, expected)

    def test_unknown_target_is_rejected(self):
        with self.assertRaisesRegex(NvidiaVSRError, "Unknown NVIDIA VSR target"):
            target_dimensions(make_probe(Path("video.mp4")), "8x")

    def test_quality_and_codec_mappings_include_standard_ultra(self):
        self.assertEqual(nvidia_vsr._normalize_quality("Ultra"), "ultra")
        self.assertEqual(
            nvidia_vsr._normalize_quality("clean_ultra"),
            "high_bitrate_ultra",
        )
        self.assertEqual(
            nvidia_vsr._resolve_codec("auto", 4096, 4096),
            "h264",
        )
        self.assertEqual(
            nvidia_vsr._resolve_codec("auto", 4098, 2160),
            "hevc",
        )
        with self.assertRaisesRegex(NvidiaVSRError, "H.264 output is limited"):
            nvidia_vsr._resolve_codec("h264", 4098, 2160)
        with self.assertRaisesRegex(NvidiaVSRError, "exceed.*8192"):
            nvidia_vsr._resolve_codec("hevc", 8194, 2160)

    def test_cleanup_only_is_a_candidate_and_no_op_is_not(self):
        details = make_probe(
            Path("already-uhd.mp4"),
            width=3840,
            height=2160,
        )
        with patch.object(nvidia_vsr, "probe_video", return_value=details):
            cleanup_only, _ = nvidia_vfx_candidate(
                details.path,
                "uhd",
                upscale_enabled=False,
                denoise_strength="low",
            )
            no_operation, _ = nvidia_vfx_candidate(
                details.path,
                "uhd",
                upscale_enabled=False,
            )
            cleanup_with_no_growth, _ = nvidia_vfx_candidate(
                details.path,
                "uhd",
                upscale_enabled=True,
                denoise_strength="low",
            )
        self.assertTrue(cleanup_only)
        self.assertFalse(no_operation)
        self.assertTrue(cleanup_with_no_growth)

        output_width, output_height, effective_upscale, warning = (
            nvidia_vsr._validate_source(
                details,
                NvidiaVFXJob(
                    token="cleanup-native",
                    input_path=details.path,
                    output_path=Path("already-uhd_denoised.mp4"),
                    target="uhd",
                    denoise_strength="low",
                    upscale_enabled=True,
                ),
            )
        )
        self.assertEqual((output_width, output_height), (3840, 2160))
        self.assertFalse(effective_upscale)
        self.assertIn("without upscaling", warning)

    def test_source_validation_rejects_no_op_and_oversized_h264(self):
        details = make_probe(Path("video.mp4"), width=2048, height=1080)
        with self.assertRaisesRegex(NvidiaVSRError, "Enable NVIDIA denoise"):
            nvidia_vsr._validate_source(
                details,
                NvidiaVFXJob(
                    token="noop",
                    input_path=details.path,
                    output_path=Path("noop.mp4"),
                    upscale_enabled=False,
                ),
            )
        with self.assertRaisesRegex(NvidiaVSRError, "H.264 output is limited"):
            nvidia_vsr._validate_source(
                details,
                NvidiaVFXJob(
                    token="h264-too-large",
                    input_path=details.path,
                    output_path=Path("large.mp4"),
                    target="3x",
                    codec="h264",
                ),
            )

    def test_processed_video_validation_checks_actual_codec(self):
        source = make_probe(Path("source.mp4"), codec_name="h264")
        stage = make_probe(
            Path("stage.mp4"),
            width=2560,
            height=1440,
            codec_name="hevc",
            audio_streams=0,
        )
        with (
            patch.object(nvidia_vsr, "probe_video", return_value=stage),
            self.assertRaisesRegex(NvidiaVSRError, "requested H.264"),
        ):
            nvidia_vsr._validate_processed_video(
                source,
                stage.path,
                worker_frames=300,
                expected_width=2560,
                expected_height=1440,
                expected_codec="h264",
            )

    def test_processed_video_requires_known_source_chroma_location(self):
        source = make_probe(Path("source.mp4"), chroma_location="left")
        for stage_chroma in ("", "center"):
            with self.subTest(stage_chroma=stage_chroma):
                stage = make_probe(
                    Path("stage.mp4"),
                    width=2560,
                    height=1440,
                    chroma_location=stage_chroma,
                    audio_streams=0,
                )
                with (
                    patch.object(
                        nvidia_vsr,
                        "probe_video",
                        return_value=stage,
                    ),
                    self.assertRaisesRegex(
                        NvidiaVSRError,
                        "changed the source chroma location",
                    ),
                ):
                    nvidia_vsr._validate_processed_video(
                        source,
                        stage.path,
                        worker_frames=300,
                        expected_width=2560,
                        expected_height=1440,
                    )

    def test_final_video_requires_known_upstream_chroma_location(self):
        source = make_probe(Path("source.mp4"), chroma_location="left")
        stage = make_probe(
            Path("stage.mp4"),
            width=2560,
            height=1440,
            chroma_location="left",
            audio_streams=0,
        )
        for final_chroma in ("", "center"):
            with self.subTest(final_chroma=final_chroma):
                final = make_probe(
                    Path("final.mp4"),
                    width=2560,
                    height=1440,
                    chroma_location=final_chroma,
                )
                with (
                    patch.object(
                        nvidia_vsr,
                        "probe_video",
                        return_value=final,
                    ),
                    self.assertRaisesRegex(
                        NvidiaVSRError,
                        "changed the processed video chroma location",
                    ),
                ):
                    nvidia_vsr._validate_final_video(
                        source,
                        stage,
                        final.path,
                    )

    def test_color_conversion_defaults_are_explicit_and_source_aware(self):
        untagged_hd = make_probe(
            Path("hd.mp4"),
            color_space="",
            color_range="",
        )
        untagged_sd = make_probe(
            Path("sd.mp4"),
            width=640,
            height=480,
            color_space="",
            color_range="",
        )
        full_rgb = make_probe(
            Path("rgb.mkv"),
            pixel_format="rgb24",
            color_range="",
        )

        self.assertEqual(
            nvidia_vsr._effective_color_matrix(untagged_hd),
            "bt709",
        )
        self.assertEqual(
            nvidia_vsr._effective_color_matrix(untagged_sd),
            "bt601",
        )
        self.assertEqual(nvidia_vsr._effective_color_range(untagged_hd), "tv")
        self.assertEqual(nvidia_vsr._effective_color_range(full_rgb), "pc")


class NvidiaVFXRuntimeTests(unittest.TestCase):
    _LICENSE_CONTENT = b"verified NVIDIA runtime license fixture\n"
    _LICENSE_RELATIVE = "licenses/NVIDIA-License-Fixture.txt"

    @classmethod
    def _license_manifest(cls) -> dict[str, dict[str, int | str]]:
        return {
            cls._LICENSE_RELATIVE: {
                "size": len(cls._LICENSE_CONTENT),
                "sha256": hashlib.sha256(cls._LICENSE_CONTENT).hexdigest(),
            }
        }

    @classmethod
    def _write_runtime_files(cls, root: Path, version: str, label: str) -> None:
        (root / "nvvfx").mkdir(parents=True, exist_ok=True)
        write_nvidia_distribution_fixture(root, version)
        license_path = root.joinpath(*cls._LICENSE_RELATIVE.split("/"))
        license_path.parent.mkdir(parents=True, exist_ok=True)
        license_path.write_bytes(cls._LICENSE_CONTENT)
        (root / "runtime-label.txt").write_text(label, encoding="utf-8")

    @classmethod
    def _fake_pip_install(cls, command, **_kwargs):
        if "--isolated" not in command:
            raise AssertionError("optional NVIDIA install must ignore pip config")
        target = Path(command[command.index("--target") + 1])
        cls._write_runtime_files(target, NVIDIA_VFX_VERSION, "new")
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")

    def test_private_runtime_install_prefix_uses_framemend_namespace(self):
        self.assertEqual(
            nvidia_vsr._RUNTIME_INSTALL_PREFIX,
            ".framemend-nvidia-vfx-installing-",
        )
        self.assertEqual(
            nvidia_vsr._WORKER_MANIFEST_PREFIX,
            ".framemend-nvidia-vfx-jobs-",
        )

    def test_reparse_runtime_is_refused_before_download_or_replacement(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            runtime_root = Path(temp_dir) / "runtime" / "nvidia_vfx"
            runtime_root.mkdir(parents=True)

            def fake_reparse(path):
                return Path(path) == runtime_root

            with (
                patch.object(nvidia_vsr, "_RUNTIME_ROOT", runtime_root),
                patch.object(
                    nvidia_vsr,
                    "_is_reparse_path",
                    side_effect=fake_reparse,
                ),
                patch.object(nvidia_vsr.sys, "platform", "win32"),
                patch.object(
                    nvidia_vsr.platform,
                    "machine",
                    return_value="AMD64",
                ),
                patch.object(nvidia_vsr, "_download_wheel") as download,
                self.assertRaisesRegex(
                    nvidia_vsr.NvidiaVSRError,
                    "link or reparse point",
                ),
            ):
                prepare_nvidia_vfx_runtime(accept_terms=True)

            download.assert_not_called()
            self.assertTrue(runtime_root.is_dir())

    def test_reparse_cache_is_refused_before_network_or_external_write(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            cache_root = temp / "cache" / "nvidia-vfx"
            cache_root.parent.mkdir()
            external = temp / "external-cache"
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
                    "FM_TEST_LINK": str(cache_root),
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
                with (
                    patch.object(nvidia_vsr, "_CACHE_ROOT", cache_root),
                    patch.object(nvidia_vsr.urllib.request, "urlopen") as urlopen,
                    self.assertRaisesRegex(
                        nvidia_vsr.NvidiaVSRError,
                        "link or reparse point",
                    ),
                ):
                    nvidia_vsr._download_wheel(
                        progress_callback=None,
                        cancel_event=None,
                    )
                urlopen.assert_not_called()
                self.assertEqual(sentinel.read_bytes(), b"must-not-be-touched")
            finally:
                cache_root.rmdir()

    def test_embedded_license_manifest_is_pinned_to_exact_wheel_files(self):
        self.assertEqual(len(NVIDIA_VFX_EMBEDDED_LICENSES), 5)
        self.assertEqual(
            NVIDIA_VFX_EMBEDDED_LICENSES[
                (
                    "nvidia_vfx-0.1.0.1.dist-info/licenses/packaging/"
                    "NVIDIA-Software-License-Agreement-2025.05.05.pdf"
                )
            ],
            {
                "size": 186_823,
                "sha256": (
                    "887d7381eed7cd2e6d9fbfa9c9bbda4e32df20bf506cff79dc5"
                    "c8dae20ccc531"
                ),
            },
        )
        self.assertEqual(
            NVIDIA_VFX_EMBEDDED_LICENSES[
                (
                    "nvidia_vfx-0.1.0.1.dist-info/licenses/packaging/"
                    "ThirdPartyLicenses_VFX_SDK.txt"
                )
            ],
            {
                "size": 1_383_377,
                "sha256": (
                    "207b323c79c8d73a1570378597b77dd6ce15d05d0391d9c4d1ae"
                    "f628490bbe70"
                ),
            },
        )
        payload = nvidia_vsr._acceptance_payload()
        self.assertEqual(payload["schema"], 2)
        self.assertEqual(
            payload["embedded_licenses"],
            NVIDIA_VFX_EMBEDDED_LICENSES,
        )

    def test_runtime_status_requires_package_version_and_current_terms(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            runtime_root = Path(temp_dir) / "nvidia_vfx"
            with patch.object(nvidia_vsr, "_RUNTIME_ROOT", runtime_root):
                missing = inspect_nvidia_vfx_runtime()
                self.assertFalse(missing.ready)
                self.assertIn("not been installed", missing.reason)

                (runtime_root / "nvvfx").mkdir(parents=True)
                license_manifest = make_embedded_license_fixture(runtime_root)
                license_patch = patch.object(
                    nvidia_vsr,
                    "NVIDIA_VFX_EMBEDDED_LICENSES",
                    license_manifest,
                )
                with license_patch:
                    with patch.object(
                        nvidia_vsr,
                        "_installed_version",
                        return_value="0.0.0",
                    ):
                        wrong_version = inspect_nvidia_vfx_runtime()
                    self.assertFalse(wrong_version.ready)
                    self.assertEqual(
                        wrong_version.installed_version,
                        "0.0.0",
                    )

                    with patch.object(
                        nvidia_vsr,
                        "_installed_version",
                        return_value=NVIDIA_VFX_VERSION,
                    ):
                        write_runtime_identity_fixture(runtime_root)
                        no_terms = inspect_nvidia_vfx_runtime()
                        self.assertFalse(no_terms.ready)
                        self.assertFalse(no_terms.terms_current)

                        nvidia_vsr._write_acceptance(runtime_root)
                        ready = inspect_nvidia_vfx_runtime()
                    self.assertTrue(ready.ready)
                    self.assertTrue(ready.terms_current)
                    self.assertEqual(
                        ready.installed_version,
                        NVIDIA_VFX_VERSION,
                    )

    def test_stale_terms_marker_is_not_current(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            runtime_root = Path(temp_dir) / "nvidia_vfx"
            (runtime_root / "nvvfx").mkdir(parents=True)
            license_manifest = make_embedded_license_fixture(runtime_root)

            with (
                patch.object(nvidia_vsr, "_RUNTIME_ROOT", runtime_root),
                patch.object(
                    nvidia_vsr,
                    "NVIDIA_VFX_EMBEDDED_LICENSES",
                    license_manifest,
                ),
                patch.object(
                    nvidia_vsr,
                    "_installed_version",
                    return_value=NVIDIA_VFX_VERSION,
                ),
            ):
                write_runtime_identity_fixture(runtime_root)
                marker = runtime_root / nvidia_vsr._ACCEPTANCE_FILENAME
                payload = nvidia_vsr._acceptance_payload()
                payload["wheel_sha256"] = "stale"
                marker.write_text(json.dumps(payload), encoding="utf-8")
                status = inspect_nvidia_vfx_runtime()

            self.assertFalse(status.ready)
            self.assertFalse(status.terms_current)

    def test_runtime_status_rejects_missing_or_tampered_embedded_license(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            runtime_root = Path(temp_dir) / "nvidia_vfx"
            (runtime_root / "nvvfx").mkdir(parents=True)
            license_manifest = make_embedded_license_fixture(runtime_root)
            relative_path = next(iter(license_manifest))
            marker = runtime_root / nvidia_vsr._ACCEPTANCE_FILENAME

            with (
                patch.object(nvidia_vsr, "_RUNTIME_ROOT", runtime_root),
                patch.object(
                    nvidia_vsr,
                    "NVIDIA_VFX_EMBEDDED_LICENSES",
                    license_manifest,
                ),
                patch.object(
                    nvidia_vsr,
                    "_installed_version",
                    return_value=NVIDIA_VFX_VERSION,
                ),
            ):
                write_runtime_identity_fixture(runtime_root)
                payload = {
                    **nvidia_vsr._acceptance_payload(),
                    "accepted_at_utc": "2026-08-03T12:00:00+00:00",
                }
                marker.write_text(json.dumps(payload), encoding="utf-8")
                license_path = runtime_root.joinpath(*relative_path.split("/"))
                license_path.unlink()
                missing = inspect_nvidia_vfx_runtime()
                self.assertFalse(missing.ready)
                self.assertIn("missing its embedded license", missing.reason)

                license_path.write_bytes(b"tampered")
                tampered = inspect_nvidia_vfx_runtime()
                self.assertFalse(tampered.ready)
                self.assertIn("does not match the pinned wheel", tampered.reason)

    def test_write_acceptance_refuses_unverified_embedded_licenses(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            runtime_root = Path(temp_dir) / "nvidia_vfx"
            license_manifest = {
                "licenses/NVIDIA-License.txt": {
                    "size": 5,
                    "sha256": hashlib.sha256(b"terms").hexdigest(),
                }
            }
            with (
                patch.object(
                    nvidia_vsr,
                    "NVIDIA_VFX_EMBEDDED_LICENSES",
                    license_manifest,
                ),
                self.assertRaisesRegex(
                    NvidiaVSRError,
                    "missing its embedded license",
                ),
            ):
                nvidia_vsr._write_acceptance(runtime_root)

            self.assertFalse(
                (runtime_root / nvidia_vsr._ACCEPTANCE_FILENAME).exists()
            )

    def test_prepare_revalidates_existing_runtime_without_redownload(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            runtime_root = Path(temp_dir) / "runtime" / "nvidia_vfx"
            (runtime_root / "nvvfx").mkdir(parents=True)
            license_manifest = make_embedded_license_fixture(runtime_root)
            write_runtime_identity_fixture(runtime_root)
            with (
                patch.object(nvidia_vsr, "_RUNTIME_ROOT", runtime_root),
                patch.object(
                    nvidia_vsr,
                    "NVIDIA_VFX_EMBEDDED_LICENSES",
                    license_manifest,
                ),
                patch.object(
                    nvidia_vsr,
                    "_installed_version",
                    return_value=NVIDIA_VFX_VERSION,
                ),
                patch.object(nvidia_vsr.sys, "platform", "win32"),
                patch.object(
                    nvidia_vsr.platform,
                    "machine",
                    return_value="AMD64",
                ),
                patch.object(nvidia_vsr, "_verify_runtime_import") as verify,
                patch.object(nvidia_vsr, "_download_wheel") as download,
            ):
                status = prepare_nvidia_vfx_runtime(accept_terms=True)

            self.assertTrue(status.ready)
            verify.assert_called_once_with(runtime_root, cancel_event=None)
            download.assert_not_called()
            payload = json.loads(
                (
                    runtime_root / nvidia_vsr._ACCEPTANCE_FILENAME
                ).read_text(encoding="utf-8")
            )
            self.assertEqual(payload["schema"], 2)
            self.assertEqual(
                payload["embedded_licenses"],
                license_manifest,
            )

    def test_unrecognized_existing_runtime_is_refused_without_download(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            runtime_root = Path(temp_dir) / "runtime" / "nvidia_vfx"
            runtime_root.mkdir(parents=True)
            sentinel = runtime_root / "user-file.txt"
            sentinel.write_bytes(b"preserve-foreign-tree")

            with (
                patch.object(nvidia_vsr, "_RUNTIME_ROOT", runtime_root),
                patch.object(nvidia_vsr.sys, "platform", "win32"),
                patch.object(
                    nvidia_vsr.platform,
                    "machine",
                    return_value="AMD64",
                ),
                patch.object(nvidia_vsr, "_download_wheel") as download,
                self.assertRaisesRegex(
                    NvidiaVSRError,
                    "unrecognized NVIDIA VFX runtime tree",
                ),
            ):
                prepare_nvidia_vfx_runtime(accept_terms=True)

            download.assert_not_called()
            self.assertEqual(sentinel.read_bytes(), b"preserve-foreign-tree")

    def test_inspection_requires_separate_install_identity(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            runtime_root = Path(temp_dir) / "nvidia_vfx"
            self._write_runtime_files(
                runtime_root,
                NVIDIA_VFX_VERSION,
                "unidentified",
            )
            manifest = self._license_manifest()
            with (
                patch.object(nvidia_vsr, "_RUNTIME_ROOT", runtime_root),
                patch.object(
                    nvidia_vsr,
                    "NVIDIA_VFX_EMBEDDED_LICENSES",
                    manifest,
                ),
            ):
                nvidia_vsr._write_acceptance(runtime_root)
                status = inspect_nvidia_vfx_runtime()

            self.assertFalse(status.ready)
            self.assertIn("install identity", status.reason)

    def test_same_version_stale_wheel_identity_is_reinstalled(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            runtime_root = Path(temp_dir) / "runtime" / "nvidia_vfx"
            self._write_runtime_files(runtime_root, NVIDIA_VFX_VERSION, "old")
            write_runtime_identity_fixture(
                runtime_root,
                wheel_sha256="0" * 64,
            )
            wheel = Path(temp_dir) / "pinned.whl"
            wheel.write_bytes(b"mocked")
            manifest = self._license_manifest()

            with (
                patch.object(nvidia_vsr, "_RUNTIME_ROOT", runtime_root),
                patch.object(
                    nvidia_vsr,
                    "NVIDIA_VFX_EMBEDDED_LICENSES",
                    manifest,
                ),
                patch.object(nvidia_vsr.sys, "platform", "win32"),
                patch.object(
                    nvidia_vsr.platform,
                    "machine",
                    return_value="AMD64",
                ),
                patch.object(
                    nvidia_vsr,
                    "_download_wheel",
                    return_value=wheel,
                ) as download,
                patch.object(
                    nvidia_vsr,
                    "_run_cancelable",
                    side_effect=self._fake_pip_install,
                ),
                patch.object(nvidia_vsr, "_verify_runtime_import"),
            ):
                status = prepare_nvidia_vfx_runtime(accept_terms=True)

            self.assertTrue(status.ready)
            self.assertEqual(
                (runtime_root / "runtime-label.txt").read_text(encoding="utf-8"),
                "new",
            )
            self.assertTrue(
                nvidia_vsr._runtime_identity_is_current(
                    nvidia_vsr._read_runtime_identity(runtime_root)
                )
            )
            download.assert_called_once()

    def test_different_version_runtime_is_replaced(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            runtime_root = Path(temp_dir) / "runtime" / "nvidia_vfx"
            self._write_runtime_files(runtime_root, "0.0.0", "old-version")
            write_runtime_identity_fixture(
                runtime_root,
                package_version="0.0.0",
            )
            wheel = Path(temp_dir) / "pinned.whl"
            wheel.write_bytes(b"mocked")
            manifest = self._license_manifest()

            with (
                patch.object(nvidia_vsr, "_RUNTIME_ROOT", runtime_root),
                patch.object(
                    nvidia_vsr,
                    "NVIDIA_VFX_EMBEDDED_LICENSES",
                    manifest,
                ),
                patch.object(nvidia_vsr.sys, "platform", "win32"),
                patch.object(
                    nvidia_vsr.platform,
                    "machine",
                    return_value="AMD64",
                ),
                patch.object(
                    nvidia_vsr,
                    "_download_wheel",
                    return_value=wheel,
                ),
                patch.object(
                    nvidia_vsr,
                    "_run_cancelable",
                    side_effect=self._fake_pip_install,
                ),
                patch.object(nvidia_vsr, "_verify_runtime_import"),
            ):
                status = prepare_nvidia_vfx_runtime(accept_terms=True)

            self.assertTrue(status.ready)
            self.assertEqual(status.installed_version, NVIDIA_VFX_VERSION)
            self.assertEqual(
                (runtime_root / "runtime-label.txt").read_text(encoding="utf-8"),
                "new",
            )

    def test_failed_promotion_rolls_back_and_preserves_old_runtime(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            runtime_root = Path(temp_dir) / "runtime" / "nvidia_vfx"
            self._write_runtime_files(runtime_root, "0.0.0", "old-version")
            write_runtime_identity_fixture(
                runtime_root,
                package_version="0.0.0",
            )
            old_identity = (
                runtime_root / nvidia_vsr._RUNTIME_IDENTITY_FILENAME
            ).read_bytes()
            wheel = Path(temp_dir) / "pinned.whl"
            wheel.write_bytes(b"mocked")
            manifest = self._license_manifest()
            real_replace = os.replace
            promotion_failed = False

            def fail_new_runtime_promotion(source, destination):
                nonlocal promotion_failed
                source_path = Path(source)
                destination_path = Path(destination)
                if (
                    not promotion_failed
                    and source_path.is_dir()
                    and source_path.name.startswith(
                        nvidia_vsr._RUNTIME_INSTALL_PREFIX
                    )
                    and destination_path == runtime_root
                ):
                    promotion_failed = True
                    raise OSError("simulated promotion failure")
                return real_replace(source, destination)

            with (
                patch.object(nvidia_vsr, "_RUNTIME_ROOT", runtime_root),
                patch.object(
                    nvidia_vsr,
                    "NVIDIA_VFX_EMBEDDED_LICENSES",
                    manifest,
                ),
                patch.object(nvidia_vsr.sys, "platform", "win32"),
                patch.object(
                    nvidia_vsr.platform,
                    "machine",
                    return_value="AMD64",
                ),
                patch.object(
                    nvidia_vsr,
                    "_download_wheel",
                    return_value=wheel,
                ),
                patch.object(
                    nvidia_vsr,
                    "_run_cancelable",
                    side_effect=self._fake_pip_install,
                ),
                patch.object(nvidia_vsr, "_verify_runtime_import"),
                patch.object(
                    nvidia_vsr.os,
                    "replace",
                    side_effect=fail_new_runtime_promotion,
                ),
                self.assertRaisesRegex(OSError, "simulated promotion failure"),
            ):
                prepare_nvidia_vfx_runtime(accept_terms=True)

            self.assertTrue(promotion_failed)
            self.assertEqual(
                (runtime_root / "runtime-label.txt").read_text(encoding="utf-8"),
                "old-version",
            )
            self.assertEqual(
                (
                    runtime_root / nvidia_vsr._RUNTIME_IDENTITY_FILENAME
                ).read_bytes(),
                old_identity,
            )
            self.assertFalse(
                any(
                    child.name.startswith(nvidia_vsr._RUNTIME_BACKUP_PREFIX)
                    for child in runtime_root.parent.iterdir()
                )
            )

    def test_terms_marker_requires_a_timezone_aware_acceptance_timestamp(self):
        payload = {
            **nvidia_vsr._acceptance_payload(),
            "accepted_at_utc": "not-a-timestamp",
        }
        self.assertFalse(nvidia_vsr._terms_are_current(payload))
        payload["accepted_at_utc"] = "2026-07-29T10:00:00"
        self.assertFalse(nvidia_vsr._terms_are_current(payload))
        payload["accepted_at_utc"] = "2026-07-29T10:00:00+00:00"
        self.assertTrue(nvidia_vsr._terms_are_current(payload))

    def test_terms_marker_requires_exact_embedded_license_manifest(self):
        payload = {
            **nvidia_vsr._acceptance_payload(),
            "accepted_at_utc": "2026-08-03T12:00:00+00:00",
        }
        self.assertTrue(nvidia_vsr._terms_are_current(payload))
        payload["embedded_licenses"] = {}
        self.assertFalse(nvidia_vsr._terms_are_current(payload))

    def test_prepare_rejects_unaccepted_terms_before_writes_or_network(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            runtime_root = Path(temp_dir) / "runtime" / "nvidia_vfx"
            cache_root = Path(temp_dir) / "cache"
            with (
                patch.object(nvidia_vsr, "_RUNTIME_ROOT", runtime_root),
                patch.object(nvidia_vsr, "_CACHE_ROOT", cache_root),
                patch.object(nvidia_vsr, "_download_wheel") as download,
                self.assertRaisesRegex(NvidiaVSRError, "proprietary"),
            ):
                prepare_nvidia_vfx_runtime(accept_terms=False)

            download.assert_not_called()
            self.assertFalse(runtime_root.exists())
            self.assertFalse(cache_root.exists())

    def test_cancelled_command_is_rejected_before_spawning_a_process(self):
        cancel_event = threading.Event()
        cancel_event.set()
        with (
            patch.object(nvidia_vsr.subprocess, "Popen") as popen,
            self.assertRaisesRegex(NvidiaVSRError, "post-process was stopped"),
        ):
            nvidia_vsr._run_cancelable(
                [sys.executable, "-c", "pass"],
                timeout=10,
                cancel_event=cancel_event,
                cancellation_message="NVIDIA VSR post-process was stopped",
            )
        popen.assert_not_called()

    def test_runtime_import_probe_requires_rc8_quality_levels(self):
        captured = {}

        def fake_run(command, **_kwargs):
            script = command[-1]
            compile(script, "<nvidia-runtime-probe>", "exec")
            captured["script"] = script
            return types.SimpleNamespace(
                returncode=0,
                stdout=(
                    "FRAMEMEND_RUNTIME "
                    + json.dumps(
                        {
                            "version": NVIDIA_VFX_VERSION,
                            "api": "VideoSuperRes",
                            "qualities": {},
                        }
                    )
                ),
                stderr="",
            )

        with patch.object(
            nvidia_vsr,
            "_run_cancelable",
            side_effect=fake_run,
        ):
            nvidia_vsr._verify_runtime_import(
                Path("private-runtime"),
                cancel_event=None,
            )

        self.assertIn("DENOISE_ULTRA", captured["script"])
        self.assertIn("DEBLUR_ULTRA", captured["script"])
        self.assertIn("HIGHBITRATE_ULTRA", captured["script"])


class NvidiaVFXDownloadTests(unittest.TestCase):
    def _download_patches(self, cache_root: Path, content: bytes):
        return (
            patch.object(nvidia_vsr, "_CACHE_ROOT", cache_root),
            patch.object(
                nvidia_vsr,
                "NVIDIA_VFX_WHEEL_FILENAME",
                "nvidia_vfx-test.whl",
            ),
            patch.object(
                nvidia_vsr,
                "NVIDIA_VFX_WHEEL_SIZE",
                len(content),
            ),
            patch.object(
                nvidia_vsr,
                "NVIDIA_VFX_WHEEL_SHA256",
                hashlib.sha256(content).hexdigest(),
            ),
        )

    def test_download_verifies_size_hash_and_reports_completion(self):
        content = b"verified NVIDIA wheel fixture"
        events: list[dict[str, object]] = []
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir)
            patches = self._download_patches(cache_root, content)
            with (
                patches[0],
                patches[1],
                patches[2],
                patches[3],
                patch.object(
                    nvidia_vsr.urllib.request,
                    "urlopen",
                    return_value=_FakeResponse(content),
                ),
            ):
                result = nvidia_vsr._download_wheel(
                    progress_callback=events.append,
                    cancel_event=None,
                )

            self.assertEqual(result.read_bytes(), content)
            self.assertFalse(result.with_suffix(result.suffix + ".part").exists())
            self.assertEqual(events[0]["event"], "runtime_download_start")
            self.assertEqual(
                events[-1],
                {
                    "event": "runtime_download_complete",
                    "bytes": len(content),
                    "total": len(content),
                    "cached": False,
                },
            )

    def test_download_resumes_partial_file_with_range_request(self):
        content = b"0123456789abcdef"
        existing = content[:6]
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir)
            partial = cache_root / "nvidia_vfx-test.whl.part"
            partial.write_bytes(existing)
            urlopen = Mock(
                return_value=_FakeResponse(content[len(existing) :], status=206)
            )
            patches = self._download_patches(cache_root, content)
            with (
                patches[0],
                patches[1],
                patches[2],
                patches[3],
                patch.object(
                    nvidia_vsr.urllib.request,
                    "urlopen",
                    urlopen,
                ),
            ):
                result = nvidia_vsr._download_wheel(
                    progress_callback=None,
                    cancel_event=None,
                )

            request = urlopen.call_args.args[0]
            self.assertEqual(request.get_header("Range"), "bytes=6-")
            self.assertEqual(result.read_bytes(), content)

    def test_ignored_range_response_restarts_instead_of_appending(self):
        content = b"complete wheel body"
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir)
            partial = cache_root / "nvidia_vfx-test.whl.part"
            partial.write_bytes(b"stale prefix")
            patches = self._download_patches(cache_root, content)
            with (
                patches[0],
                patches[1],
                patches[2],
                patches[3],
                patch.object(
                    nvidia_vsr.urllib.request,
                    "urlopen",
                    return_value=_FakeResponse(content, status=200),
                ),
            ):
                result = nvidia_vsr._download_wheel(
                    progress_callback=None,
                    cancel_event=None,
                )

            self.assertEqual(result.read_bytes(), content)

    def test_bad_hash_is_rejected_and_partial_is_removed(self):
        expected = b"correct wheel body"
        tampered = b"tampered wheel bod"
        self.assertEqual(len(expected), len(tampered))
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir)
            patches = self._download_patches(cache_root, expected)
            with (
                patches[0],
                patches[1],
                patches[2],
                patches[3],
                patch.object(
                    nvidia_vsr.urllib.request,
                    "urlopen",
                    return_value=_FakeResponse(tampered),
                ),
                self.assertRaisesRegex(NvidiaVSRError, "SHA-256"),
            ):
                nvidia_vsr._download_wheel(
                    progress_callback=None,
                    cancel_event=None,
                )

            self.assertFalse((cache_root / "nvidia_vfx-test.whl").exists())
            self.assertFalse((cache_root / "nvidia_vfx-test.whl.part").exists())

    def test_verified_cached_wheel_avoids_network(self):
        content = b"already cached wheel"
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_root = Path(temp_dir)
            wheel = cache_root / "nvidia_vfx-test.whl"
            wheel.write_bytes(content)
            patches = self._download_patches(cache_root, content)
            with (
                patches[0],
                patches[1],
                patches[2],
                patches[3],
                patch.object(
                    nvidia_vsr.urllib.request,
                    "urlopen",
                ) as urlopen,
            ):
                result = nvidia_vsr._download_wheel(
                    progress_callback=None,
                    cancel_event=None,
                )

            self.assertEqual(result, wheel)
            urlopen.assert_not_called()


class _FakeWorkerProcess:
    def __init__(self, stdout: str, stderr: str = "", return_code: int = 0):
        self.stdout = io.StringIO(stdout)
        self.stderr = io.StringIO(stderr)
        self.returncode = return_code
        self.pid = 12345

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        return self.returncode


class NvidiaVSRBatchTests(unittest.TestCase):
    def test_controller_fault_becomes_one_error_outcome_per_job(self):
        jobs = [
            NvidiaVFXJob(
                token="one",
                input_path=Path("one.mp4"),
                output_path=Path("one_upscaled.mp4"),
            ),
            NvidiaVFXJob(
                token="two",
                input_path=Path("two.mp4"),
                output_path=Path("two_upscaled.mp4"),
            ),
        ]
        with patch.object(
            nvidia_vsr,
            "_run_nvidia_vfx_batch_impl",
            side_effect=NvidiaVSRError("simulated worker fault"),
        ):
            outcomes = list(run_nvidia_vfx_batch(jobs))

        self.assertEqual([outcome.job for outcome in outcomes], jobs)
        self.assertTrue(
            all(outcome.error == "simulated worker fault" for outcome in outcomes)
        )
        self.assertTrue(all(not outcome.success for outcome in outcomes))

    def test_malformed_worker_protocol_is_reported_and_staging_is_cleaned(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source_path = root / "clean.mp4"
            source_path.write_bytes(b"source")
            output_path = root / "clean_upscaled.mp4"
            stage_path = root / ".stage.mp4"
            job = NvidiaVFXJob(
                token="bad-protocol",
                input_path=source_path,
                output_path=output_path,
            )
            source = make_probe(source_path)
            runtime = NvidiaVFXRuntimeStatus(
                ready=True,
                reason="ready",
                runtime_root=root / "runtime",
                installed_version=NVIDIA_VFX_VERSION,
                terms_current=True,
            )
            process = _FakeWorkerProcess("FRAMEMEND_EVENT {this is not json}\n")
            captured_manifest = {}

            def start_worker(command, **kwargs):
                del kwargs
                manifest_index = command.index("--manifest") + 1
                captured_manifest.update(
                    json.loads(
                        Path(command[manifest_index]).read_text(
                            encoding="utf-8"
                        )
                    )
                )
                return process

            with (
                patch.object(
                    nvidia_vsr,
                    "inspect_nvidia_vfx_runtime",
                    return_value=runtime,
                ),
                patch.object(
                    nvidia_vsr,
                    "probe_video",
                    return_value=source,
                ),
                patch.object(
                    nvidia_vsr,
                    "_reserve_staging_path",
                    return_value=stage_path,
                ),
                patch.object(
                    nvidia_vsr.subprocess,
                    "Popen",
                    side_effect=start_worker,
                ),
                patch.object(nvidia_vsr, "_terminate_process_tree"),
                patch.object(
                    nvidia_vsr,
                    "_WindowsKillJob",
                    side_effect=OSError("disabled in test"),
                ),
            ):
                outcomes = list(run_nvidia_vfx_batch([job]))

            self.assertEqual(len(outcomes), 1)
            self.assertIn("malformed event data", outcomes[0].error)
            self.assertFalse(stage_path.exists())
            self.assertFalse(output_path.exists())
            self.assertEqual(captured_manifest["schema"], 3)
            self.assertIsNone(
                captured_manifest["jobs"][0]["denoise_strength"]
            )
            self.assertIsNone(
                captured_manifest["jobs"][0]["deblur_strength"]
            )
            self.assertEqual(
                list(root.glob(".framemend-nvidia-vfx-jobs-*.json")),
                [],
            )

    def test_heartbeats_do_not_mask_worker_no_progress_timeout(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source_path = root / "clean.mp4"
            source_path.write_bytes(b"source")
            output_path = root / "clean_upscaled.mp4"
            stage_path = root / ".stage.mp4"
            job = NvidiaVFXJob(
                token="stalled",
                input_path=source_path,
                output_path=output_path,
            )
            source = make_probe(source_path)
            runtime = NvidiaVFXRuntimeStatus(
                ready=True,
                reason="ready",
                runtime_root=root / "runtime",
                installed_version=NVIDIA_VFX_VERSION,
                terms_current=True,
            )

            def event(name: str, **payload: object) -> str:
                return (
                    nvidia_vsr._EVENT_PREFIX
                    + json.dumps({"event": name, **payload})
                    + "\n"
                )

            stdout = "".join(
                [
                    event("ready", total=1),
                    event("item_start", token=job.token),
                    event("progress", token=job.token, frame=1, frames=300),
                    *(
                        line
                        for index in range(1, 10)
                        for line in (
                            event(
                                "heartbeat",
                                token=job.token,
                                elapsed_seconds=index * 15,
                            ),
                            event(
                                "progress",
                                token=job.token,
                                frame=1,
                                frames=300,
                            ),
                        )
                    ),
                ]
            )
            process = _FakeWorkerProcess(stdout)
            clock = [0.0]

            def monotonic() -> float:
                now = clock[0]
                clock[0] += 0.02
                return now

            with (
                patch.object(
                    nvidia_vsr,
                    "inspect_nvidia_vfx_runtime",
                    return_value=runtime,
                ),
                patch.object(
                    nvidia_vsr,
                    "probe_video",
                    return_value=source,
                ),
                patch.object(
                    nvidia_vsr,
                    "_reserve_staging_path",
                    return_value=stage_path,
                ),
                patch.object(
                    nvidia_vsr.subprocess,
                    "Popen",
                    return_value=process,
                ),
                patch.object(
                    nvidia_vsr,
                    "_terminate_process_tree",
                ) as terminate,
                patch.object(
                    nvidia_vsr,
                    "_WindowsKillJob",
                    side_effect=OSError("disabled in test"),
                ),
                patch.object(
                    nvidia_vsr,
                    "_WORKER_SILENCE_TIMEOUT_SECONDS",
                    60.0,
                ),
                patch.object(
                    nvidia_vsr,
                    "_WORKER_NO_PROGRESS_TIMEOUT_SECONDS",
                    0.05,
                ),
                patch.object(
                    nvidia_vsr.time,
                    "monotonic",
                    side_effect=monotonic,
                ),
            ):
                outcomes = list(run_nvidia_vfx_batch([job]))

            self.assertEqual(len(outcomes), 1)
            self.assertIn("no processing progress", outcomes[0].error)
            terminate.assert_called_once()
            self.assertIs(terminate.call_args.args[0], process)
            self.assertFalse(stage_path.exists())
            self.assertFalse(output_path.exists())


class NvidiaVSRWorkerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.worker = load_worker_module()

    def test_manifest_validation_accepts_valid_jobs_and_rejects_duplicates(self):
        valid_job = {
            "token": "one",
            "input": "input.mp4",
            "output": "output.mp4",
            "width": 1280,
            "height": 720,
            "output_width": 2560,
            "output_height": 1440,
            "fps": 30,
            "frames": 90,
            "quality": "high_bitrate_high",
            "denoise_strength": None,
            "deblur_strength": None,
            "upscale_enabled": True,
            "codec": "auto",
            "conversion_matrix": "bt709",
            "conversion_range": "tv",
            "chroma_location": "left",
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            manifest = Path(temp_dir) / "jobs.json"
            manifest.write_text(
                json.dumps({"schema": 3, "jobs": [valid_job]}),
                encoding="utf-8",
            )
            jobs = self.worker._read_jobs(manifest)
            self.assertEqual(jobs[0]["fps"], 30.0)
            self.assertEqual(jobs[0]["frames"], 90)
            self.assertIsNone(jobs[0]["denoise_strength"])
            self.assertIsNone(jobs[0]["deblur_strength"])
            self.assertTrue(jobs[0]["upscale_enabled"])
            self.assertEqual(jobs[0]["codec"], "h264")

            manifest.write_text(
                json.dumps({"schema": 3, "jobs": [valid_job, valid_job.copy()]}),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(RuntimeError, "repeats token"):
                self.worker._read_jobs(manifest)

    def test_schema_three_accepts_three_effect_chain_and_resolves_auto_codec(self):
        chained_job = {
            "token": "chain",
            "input": "input.mp4",
            "output": "output.mp4",
            "width": 1920,
            "height": 1080,
            "output_width": 5120,
            "output_height": 2880,
            "fps": 30,
            "frames": 90,
            "quality": "ultra",
            "denoise_strength": "medium",
            "deblur_strength": "high",
            "upscale_enabled": True,
            "codec": "auto",
            "conversion_matrix": "bt709",
            "conversion_range": "tv",
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            manifest = Path(temp_dir) / "jobs.json"
            manifest.write_text(
                json.dumps({"schema": 3, "jobs": [chained_job]}),
                encoding="utf-8",
            )
            [job] = self.worker._read_jobs(manifest)
        self.assertEqual(job["quality"], "ultra")
        self.assertEqual(job["denoise_strength"], "medium")
        self.assertEqual(job["deblur_strength"], "high")
        self.assertEqual(job["codec"], "hevc")

    def test_schema_three_rejects_no_op_and_cleanup_resize(self):
        base_job = {
            "token": "bad",
            "input": "input.mp4",
            "output": "output.mp4",
            "width": 1280,
            "height": 720,
            "output_width": 1280,
            "output_height": 720,
            "fps": 30,
            "frames": 90,
            "quality": "high",
            "denoise_strength": None,
            "deblur_strength": None,
            "upscale_enabled": False,
            "codec": "auto",
            "conversion_matrix": "bt709",
            "conversion_range": "tv",
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            manifest = Path(temp_dir) / "jobs.json"
            manifest.write_text(
                json.dumps({"schema": 3, "jobs": [base_job]}),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(RuntimeError, "no enabled operation"):
                self.worker._read_jobs(manifest)

            cleanup_resize = {
                **base_job,
                "deblur_strength": "low",
                "output_width": 1920,
                "output_height": 1080,
            }
            manifest.write_text(
                json.dumps({"schema": 3, "jobs": [cleanup_resize]}),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(RuntimeError, "preserve source"):
                self.worker._read_jobs(manifest)

            manifest.write_text(
                json.dumps({"schema": 2, "jobs": [base_job]}),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(RuntimeError, "unsupported schema"):
                self.worker._read_jobs(manifest)

    def test_runtime_maps_standard_ultra_and_all_cleanup_strengths(self):
        class QualityLevel:
            HIGH = 3
            ULTRA = 4
            DENOISE_LOW = 8
            DENOISE_MEDIUM = 9
            DENOISE_HIGH = 10
            DENOISE_ULTRA = 11
            DEBLUR_LOW = 12
            DEBLUR_MEDIUM = 13
            DEBLUR_HIGH = 14
            DEBLUR_ULTRA = 15
            HIGHBITRATE_HIGH = 18
            HIGHBITRATE_ULTRA = 19

        VideoSuperRes = type(
            "VideoSuperRes",
            (),
            {"QualityLevel": QualityLevel},
        )

        fake_nvvfx = types.ModuleType("nvvfx")
        fake_nvvfx.VideoSuperRes = VideoSuperRes
        fake_numpy = types.ModuleType("numpy")
        fake_torch = types.ModuleType("torch")
        fake_torch.cuda = type(
            "FakeCuda",
            (),
            {"is_available": staticmethod(lambda: True)},
        )
        with (
            patch.object(
                self.worker,
                "_add_private_runtime",
                return_value=[],
            ),
            patch.dict(
                sys.modules,
                {
                    "numpy": fake_numpy,
                    "torch": fake_torch,
                    "nvvfx": fake_nvvfx,
                },
            ),
        ):
            _, _, _, quality_levels, _ = self.worker._load_runtime(Path("."))

        self.assertEqual(
            quality_levels,
            {
                "high": 3,
                "ultra": 4,
                "denoise_low": 8,
                "denoise_medium": 9,
                "denoise_high": 10,
                "denoise_ultra": 11,
                "deblur_low": 12,
                "deblur_medium": 13,
                "deblur_high": 14,
                "deblur_ultra": 15,
                "high_bitrate_high": 18,
                "high_bitrate_ultra": 19,
            },
        )

    def test_encoder_profiles_are_high_quality_cfr_video_only(self):
        job = {
            "input": "input.mp4",
            "output": "output.mp4",
            "output_width": 3840,
            "output_height": 2160,
            "fps": 30000 / 1001,
            "color_primaries": "bt709",
            "color_transfer": "bt709",
            "color_space": "bt709",
            "conversion_matrix": "bt709",
            "conversion_range": "tv",
            "chroma_location": "left",
            "codec": "h264",
        }

        nvenc = self.worker._encoder_command(
            Path("ffmpeg.exe"),
            job,
            use_nvenc=True,
        )
        x264 = self.worker._encoder_command(
            Path("ffmpeg.exe"),
            job,
            use_nvenc=False,
        )
        decoder = self.worker._decoder_command(Path("ffmpeg.exe"), job)

        self.assertIn("3840x2160", nvenc)
        self.assertIn("h264_nvenc", nvenc)
        self.assertIn("p7", nvenc)
        self.assertIn("12", nvenc[nvenc.index("-cq") + 1])
        self.assertIn("-fps_mode", nvenc)
        self.assertIn("cfr", nvenc)
        self.assertIn("-an", nvenc)
        self.assertIn(
            "scale=in_range=pc:out_range=tv:"
            "in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p",
            nvenc,
        )
        self.assertEqual(nvenc[nvenc.index("-color_range") + 1], "tv")
        self.assertEqual(nvenc[nvenc.index("-colorspace") + 1], "bt709")
        self.assertEqual(
            nvenc[nvenc.index("-chroma_sample_location") + 1],
            "left",
        )
        self.assertIn(
            "scale=in_range=tv:out_range=pc:"
            "in_color_matrix=bt709:out_color_matrix=bt709,format=rgb24",
            decoder,
        )
        self.assertEqual(
            decoder[decoder.index("-fps_mode") + 1],
            "passthrough",
        )
        self.assertIn("libx264", x264)
        self.assertEqual(x264[x264.index("-crf") + 1], "12")
        self.assertEqual(nvenc[-1], "output.mp4")
        self.assertEqual(x264[-1], "output.mp4")

    def test_hevc_profiles_use_hvc1_and_matching_software_fallback(self):
        job = {
            "input": "input.mp4",
            "output": "output.mp4",
            "output_width": 5120,
            "output_height": 2880,
            "fps": 30,
            "conversion_matrix": "bt709",
            "conversion_range": "tv",
            "codec": "hevc",
        }
        nvenc = self.worker._encoder_command(
            Path("ffmpeg.exe"),
            job,
            use_nvenc=True,
        )
        software = self.worker._encoder_command(
            Path("ffmpeg.exe"),
            job,
            use_nvenc=False,
        )
        self.assertIn("hevc_nvenc", nvenc)
        self.assertIn("libx265", software)
        self.assertEqual(nvenc[nvenc.index("-tag:v") + 1], "hvc1")
        self.assertEqual(software[software.index("-tag:v") + 1], "hvc1")
        self.assertEqual(
            self.worker._resolve_codec("auto", 4096, 4096),
            "h264",
        )
        self.assertEqual(
            self.worker._resolve_codec("auto", 4098, 2160),
            "hevc",
        )

    def test_active_profile_reuses_exact_match_and_reloads_on_geometry_or_quality(self):
        managers = []

        class FakeManager:
            def __init__(self, quality, device):
                self.quality = quality
                self.device = device
                self.output_width = None
                self.output_height = None
                self.loaded = 0
                self.exited = 0
                managers.append(self)

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, traceback):
                self.exited += 1

            def load(self):
                self.loaded += 1

        active = self.worker._ActiveVSR(
            FakeManager,
            {
                "high": 3,
                "high_bitrate_high": 18,
            },
        )

        first = active.get(1280, 720, 2560, 1440, "high")
        reused = active.get(1280, 720, 2560, 1440, "high")
        geometry_changed = active.get(1920, 1080, 2560, 1440, "high")
        quality_changed = active.get(
            1920,
            1080,
            2560,
            1440,
            "high_bitrate_high",
        )
        active.close()

        self.assertIs(first, reused)
        self.assertIsNot(first, geometry_changed)
        self.assertIsNot(geometry_changed, quality_changed)
        self.assertEqual(len(managers), 3)
        self.assertEqual([manager.loaded for manager in managers], [1, 1, 1])
        self.assertEqual([manager.exited for manager in managers], [1, 1, 1])
        self.assertEqual(
            (managers[-1].output_width, managers[-1].output_height),
            (2560, 1440),
        )
        self.assertEqual(managers[-1].quality, 18)
        self.assertEqual(managers[-1].device, 0)

    def test_three_effects_use_one_stream_and_clone_before_next_call(self):
        events = []

        class FakeTensor:
            def __init__(self, name):
                self.name = name

            def clone(self):
                events.append((self.name, "clone"))
                return FakeTensor(f"{self.name}-owned")

        class FakeTorch:
            @staticmethod
            def from_dlpack(image):
                events.append((image, "from_dlpack"))
                return FakeTensor(image)

        class FakeEffect:
            def __init__(self, name):
                self.name = name

            def run(self, tensor, *, non_blocking, stream_ptr):
                events.append(
                    (
                        self.name,
                        "run",
                        tensor.name,
                        non_blocking,
                        stream_ptr,
                    )
                )
                return type("Result", (), {"image": f"{self.name}-capsule"})()

        timings = {
            "denoise_seconds": 0.0,
            "deblur_seconds": 0.0,
            "upscale_seconds": 0.0,
        }
        result = self.worker._apply_effects(
            FakeTensor("input"),
            denoise_effect=FakeEffect("denoise"),
            deblur_effect=FakeEffect("deblur"),
            upscale_effect=FakeEffect("upscale"),
            torch=FakeTorch,
            stream_ptr=8675309,
            timings=timings,
        )

        self.assertEqual(result.name, "upscale-capsule-owned")
        self.assertEqual(
            events,
            [
                ("denoise", "run", "input", False, 8675309),
                ("denoise-capsule", "from_dlpack"),
                ("denoise-capsule", "clone"),
                (
                    "deblur",
                    "run",
                    "denoise-capsule-owned",
                    False,
                    8675309,
                ),
                ("deblur-capsule", "from_dlpack"),
                ("deblur-capsule", "clone"),
                (
                    "upscale",
                    "run",
                    "deblur-capsule-owned",
                    False,
                    8675309,
                ),
                ("upscale-capsule", "from_dlpack"),
                ("upscale-capsule", "clone"),
            ],
        )
        self.assertGreaterEqual(timings["denoise_seconds"], 0.0)
        self.assertGreaterEqual(timings["deblur_seconds"], 0.0)
        self.assertGreaterEqual(timings["upscale_seconds"], 0.0)

    def test_three_effect_pipeline_preflights_and_tears_down_in_reverse(self):
        lifecycle = []

        class FakeManager:
            def __init__(self, quality, device):
                self.quality = quality
                self.device = device
                self.output_width = None
                self.output_height = None
                lifecycle.append(("create", quality))

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, traceback):
                lifecycle.append(("exit", self.quality))

            def load(self):
                lifecycle.append(("load", self.quality))

        class FakeCuda:
            @staticmethod
            def synchronize():
                lifecycle.append(("synchronize", None))

            @staticmethod
            def mem_get_info():
                return 2 * 1024**3, 16 * 1024**3

            @staticmethod
            def memory_allocated():
                return 100

            @staticmethod
            def memory_reserved():
                return 200

            @staticmethod
            def max_memory_allocated():
                return 300

            @staticmethod
            def max_memory_reserved():
                return 400

        fake_torch = type("FakeTorch", (), {"cuda": FakeCuda})()
        pipeline = self.worker._ActiveNvidiaPipeline(
            FakeManager,
            {"denoise_low": 8, "deblur_medium": 13, "high": 3},
        )
        denoise, deblur, upscale, stats = pipeline.prepare(
            {
                "width": 1280,
                "height": 720,
                "output_width": 2560,
                "output_height": 1440,
                "denoise_strength": "low",
                "deblur_strength": "medium",
                "upscale_enabled": True,
                "quality": "high",
            },
            fake_torch,
        )
        self.assertIsNotNone(denoise)
        self.assertIsNotNone(deblur)
        self.assertIsNotNone(upscale)
        self.assertEqual(stats["driver_free_bytes"], 2 * 1024**3)
        pipeline.close()
        self.assertLess(
            lifecycle.index(("load", 8)),
            lifecycle.index(("load", 13)),
        )
        self.assertLess(
            lifecycle.index(("load", 13)),
            lifecycle.index(("load", 3)),
        )
        self.assertLess(
            lifecycle.index(("exit", 3)),
            lifecycle.index(("exit", 13)),
        )
        self.assertLess(
            lifecycle.index(("exit", 13)),
            lifecycle.index(("exit", 8)),
        )

    def test_combined_pipeline_rejects_less_than_one_gib_headroom(self):
        exited = []

        class FakeManager:
            def __init__(self, quality, device):
                self.quality = quality

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, traceback):
                exited.append(self.quality)

            def load(self):
                return None

        class FakeCuda:
            @staticmethod
            def synchronize():
                return None

            @staticmethod
            def mem_get_info():
                return 1024**3 - 1, 16 * 1024**3

            @staticmethod
            def empty_cache():
                return None

        fake_torch = type("FakeTorch", (), {"cuda": FakeCuda})()
        pipeline = self.worker._ActiveNvidiaPipeline(
            FakeManager,
            {"deblur_low": 12, "ultra": 4},
        )
        with self.assertRaisesRegex(
            self.worker._VramHeadroomError,
            "at least 1.00 GiB",
        ) as raised:
            pipeline.prepare(
                {
                    "width": 1280,
                    "height": 720,
                    "output_width": 2560,
                    "output_height": 1440,
                    "denoise_strength": None,
                    "deblur_strength": "low",
                    "upscale_enabled": True,
                    "quality": "ultra",
                },
                fake_torch,
            )
        self.assertEqual(exited, [4, 12])
        self.assertTrue(
            self.worker._is_fatal_runtime_error(raised.exception)
        )

    def test_three_effect_pipeline_requires_two_gib_headroom(self):
        exited = []

        class FakeManager:
            def __init__(self, quality, device):
                self.quality = quality

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, traceback):
                exited.append(self.quality)

            def load(self):
                return None

        class FakeCuda:
            @staticmethod
            def synchronize():
                return None

            @staticmethod
            def mem_get_info():
                return 2 * 1024**3 - 1, 16 * 1024**3

            @staticmethod
            def empty_cache():
                return None

        fake_torch = type("FakeTorch", (), {"cuda": FakeCuda})()
        pipeline = self.worker._ActiveNvidiaPipeline(
            FakeManager,
            {
                "denoise_low": 8,
                "deblur_low": 12,
                "high": 3,
            },
        )

        with self.assertRaisesRegex(
            self.worker._VramHeadroomError,
            "at least 2.00 GiB",
        ) as raised:
            pipeline.prepare(
                {
                    "width": 1280,
                    "height": 720,
                    "output_width": 2560,
                    "output_height": 1440,
                    "denoise_strength": "low",
                    "deblur_strength": "low",
                    "upscale_enabled": True,
                    "quality": "high",
                },
                fake_torch,
            )

        self.assertEqual(exited, [3, 12, 8])
        self.assertTrue(
            self.worker._is_fatal_runtime_error(raised.exception)
        )

    def test_prepare_surfaces_async_cuda_error_and_closes_in_reverse(self):
        lifecycle = []

        class FakeManager:
            def __init__(self, quality, device):
                self.quality = quality

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, traceback):
                lifecycle.append(("exit", self.quality))

            def load(self):
                lifecycle.append(("load", self.quality))

        class FakeCuda:
            @staticmethod
            def synchronize():
                lifecycle.append(("synchronize", None))
                raise RuntimeError("CUDA error: unspecified launch failure")

            @staticmethod
            def empty_cache():
                lifecycle.append(("empty_cache", None))

        fake_torch = type("FakeTorch", (), {"cuda": FakeCuda})()
        pipeline = self.worker._ActiveNvidiaPipeline(
            FakeManager,
            {"denoise_low": 8, "high": 3},
        )

        with self.assertRaisesRegex(
            RuntimeError,
            "CUDA error: unspecified launch failure",
        ) as raised:
            pipeline.prepare(
                {
                    "width": 1280,
                    "height": 720,
                    "output_width": 2560,
                    "output_height": 1440,
                    "denoise_strength": "low",
                    "deblur_strength": None,
                    "upscale_enabled": True,
                    "quality": "high",
                },
                fake_torch,
            )

        self.assertEqual(
            lifecycle,
            [
                ("load", 8),
                ("load", 3),
                ("synchronize", None),
                ("exit", 3),
                ("exit", 8),
                ("empty_cache", None),
            ],
        )
        self.assertTrue(
            self.worker._is_fatal_runtime_error(raised.exception)
        )

    def test_profile_transition_surfaces_native_effect_close_failure(self):
        managers = []

        class FakeManager:
            def __init__(self, quality, device):
                self.quality = quality
                managers.append(self)

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, traceback):
                raise RuntimeError(f"close failed for quality {self.quality}")

            def load(self):
                return None

        active = self.worker._ActiveVSR(
            FakeManager,
            {"high": 3, "ultra": 4},
        )
        active.get(1280, 720, 2560, 1440, "high")

        with self.assertRaisesRegex(
            self.worker._NativeEffectCloseError,
            "profile transition",
        ) as raised:
            active.get(1280, 720, 3840, 2160, "ultra")

        self.assertEqual(len(managers), 1)
        self.assertIsNone(active._effect)
        self.assertTrue(
            self.worker._is_fatal_runtime_error(raised.exception)
        )

    def test_prepare_keeps_cuda_error_primary_when_close_also_fails(self):
        class FakeManager:
            def __init__(self, quality, device):
                self.quality = quality

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, traceback):
                raise RuntimeError(f"close failed for quality {self.quality}")

            def load(self):
                return None

        class FakeCuda:
            @staticmethod
            def synchronize():
                raise RuntimeError("CUDA error: illegal memory access")

            @staticmethod
            def empty_cache():
                return None

        fake_torch = type("FakeTorch", (), {"cuda": FakeCuda})()
        pipeline = self.worker._ActiveNvidiaPipeline(
            FakeManager,
            {"deblur_low": 12, "ultra": 4},
        )

        with self.assertRaisesRegex(
            RuntimeError,
            "CUDA error: illegal memory access",
        ) as raised:
            pipeline.prepare(
                {
                    "width": 1280,
                    "height": 720,
                    "output_width": 3840,
                    "output_height": 2160,
                    "denoise_strength": None,
                    "deblur_strength": "low",
                    "upscale_enabled": True,
                    "quality": "ultra",
                },
                fake_torch,
            )

        self.assertIsInstance(
            raised.exception.__cause__,
            self.worker._NativeEffectCloseError,
        )
        self.assertTrue(
            self.worker._is_fatal_runtime_error(raised.exception)
        )

    def test_main_does_not_mask_a_hung_call_with_daemon_heartbeats(self):
        job = {
            "token": "one",
            "input": "input.mp4",
            "output": "output.mp4",
            "width": 1280,
            "height": 720,
            "output_width": 2560,
            "output_height": 1440,
            "quality": "high",
            "denoise_strength": None,
            "deblur_strength": None,
            "upscale_enabled": True,
            "codec": "h264",
        }
        events = []

        def capture_event(event, **values):
            events.append({"event": event, **values})

        fake_cuda = type(
            "FakeCuda",
            (),
            {"empty_cache": staticmethod(lambda: None)},
        )
        fake_torch = type("FakeTorch", (), {"cuda": fake_cuda})()
        final_pipeline = Mock()
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            ffmpeg = root / "ffmpeg.exe"
            ffmpeg.touch()
            options = types.SimpleNamespace(
                runtime_root=root,
                manifest=root / "jobs.json",
                ffmpeg=ffmpeg,
            )
            with (
                patch.object(
                    self.worker,
                    "_parse_arguments",
                    return_value=options,
                ),
                patch.object(self.worker, "_configure_protocol"),
                patch.object(
                    self.worker,
                    "_read_jobs",
                    return_value=[job],
                ),
                patch.object(
                    self.worker,
                    "_load_runtime",
                    return_value=(
                        object(),
                        fake_torch,
                        object(),
                        {},
                        [],
                    ),
                ),
                patch.object(
                    self.worker,
                    "_nvenc_is_usable",
                    return_value=True,
                ),
                patch.object(
                    self.worker,
                    "_process_item_with_encoder_fallback",
                    return_value=(5, True),
                ),
                patch.object(
                    self.worker,
                    "_ActiveNvidiaPipeline",
                    return_value=final_pipeline,
                ),
                patch.object(self.worker, "_emit", side_effect=capture_event),
                patch.object(
                    self.worker.threading,
                    "Thread",
                    side_effect=AssertionError(
                        "worker must not start an independent heartbeat thread"
                    ),
                ),
            ):
                result = self.worker.main()

        self.assertEqual(result, 0)
        self.assertEqual(
            [event["event"] for event in events],
            ["ready", "item_start", "item_complete", "finished"],
        )
        final_pipeline.close.assert_called_once_with(best_effort=True)

    def test_nvenc_preflight_probes_each_distinct_profile_once(self):
        jobs = [
            {
                "codec": "h264",
                "output_width": 1920,
                "output_height": 1080,
            },
            {
                "codec": "h264",
                "output_width": 1920,
                "output_height": 1080,
            },
            {
                "codec": "hevc",
                "output_width": 5120,
                "output_height": 2880,
            },
        ]
        ffmpeg = Path("ffmpeg.exe")
        with patch.object(
            self.worker,
            "_nvenc_is_usable",
            side_effect=[True, False],
        ) as probe:
            profiles = self.worker._probe_nvenc_profiles(ffmpeg, jobs)

        self.assertEqual(
            profiles,
            {
                ("h264", 1920, 1080): True,
                ("hevc", 5120, 2880): False,
            },
        )
        self.assertEqual(
            probe.call_args_list,
            [
                unittest.mock.call(ffmpeg, 1920, 1080, "h264"),
                unittest.mock.call(ffmpeg, 5120, 2880, "hevc"),
            ],
        )

    def test_nvenc_encoder_failure_retries_item_once_with_x264(self):
        job = {"output": "upscaled.mp4"}
        with patch.object(
            self.worker,
            "_process_item",
            side_effect=[self.worker._EncoderError("NVENC failed"), 42],
        ) as process_item:
            frames, used_nvenc = (
                self.worker._process_item_with_encoder_fallback(
                    job,
                    ffmpeg=Path("ffmpeg.exe"),
                    use_nvenc=True,
                    numpy=object(),
                    torch=object(),
                    active_vsr=object(),
                    item_index=1,
                    item_total=1,
                )
            )

        self.assertEqual(frames, 42)
        self.assertFalse(used_nvenc)
        self.assertEqual(process_item.call_count, 2)
        self.assertTrue(process_item.call_args_list[0].kwargs["use_nvenc"])
        self.assertFalse(process_item.call_args_list[1].kwargs["use_nvenc"])

    def test_x264_encoder_failure_is_not_retried(self):
        job = {"output": "upscaled.mp4"}
        with (
            patch.object(
                self.worker,
                "_process_item",
                side_effect=self.worker._EncoderError("x264 failed"),
            ) as process_item,
            self.assertRaisesRegex(
                self.worker._EncoderError,
                "x264 failed",
            ),
        ):
            self.worker._process_item_with_encoder_fallback(
                job,
                ffmpeg=Path("ffmpeg.exe"),
                use_nvenc=False,
                numpy=object(),
                torch=object(),
                active_vsr=object(),
                item_index=1,
                item_total=1,
            )

        process_item.assert_called_once()

    def test_fatal_error_classifier_distinguishes_cuda_state(self):
        self.assertTrue(
            self.worker._is_fatal_runtime_error(RuntimeError("CUDA out of memory"))
        )
        self.assertFalse(
            self.worker._is_fatal_runtime_error(RuntimeError("input file is missing"))
        )


if __name__ == "__main__":
    unittest.main()
