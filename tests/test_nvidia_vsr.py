import hashlib
import importlib.util
import io
import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from sorawm import nvidia_vsr
from sorawm.nvidia_vsr import (
    NVIDIA_VFX_VERSION,
    NvidiaVFXRuntimeStatus,
    NvidiaVSRError,
    NvidiaVSRJob,
    VideoProbe,
    inspect_nvidia_vfx_runtime,
    nvidia_vsr_candidate,
    prepare_nvidia_vfx_runtime,
    run_nvidia_vsr_batch,
    target_dimensions,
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
) -> VideoProbe:
    return VideoProbe(
        path=path,
        width=width,
        height=height,
        fps=fps,
        nominal_fps=fps if nominal_fps is None else nominal_fps,
        duration=(frames / fps if frames is not None else 10.0),
        frames=frames,
        audio_streams=1,
        ancillary_streams=0,
        pixel_format=pixel_format,
        bits_per_raw_sample=bits_per_raw_sample,
        color_transfer=color_transfer,
        color_primaries=color_primaries,
        color_space=color_space,
        color_range=color_range,
        sample_aspect_ratio=sample_aspect_ratio,
        rotation_degrees=rotation_degrees,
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
    module_name = f"_sorawm_nvidia_vsr_worker_test_{id(worker_path)}"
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
                    eligible, returned = nvidia_vsr_candidate(path, target)
                self.assertIs(returned, details)
                self.assertEqual(eligible, expected)

    def test_unknown_target_is_rejected(self):
        with self.assertRaisesRegex(NvidiaVSRError, "Unknown NVIDIA VSR target"):
            target_dimensions(make_probe(Path("video.mp4")), "8x")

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
    def test_runtime_status_requires_package_version_and_current_terms(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            runtime_root = Path(temp_dir) / "nvidia_vfx"
            with patch.object(nvidia_vsr, "_RUNTIME_ROOT", runtime_root):
                missing = inspect_nvidia_vfx_runtime()
                self.assertFalse(missing.ready)
                self.assertIn("not been installed", missing.reason)

                (runtime_root / "nvvfx").mkdir(parents=True)
                with patch.object(
                    nvidia_vsr,
                    "_installed_version",
                    return_value="0.0.0",
                ):
                    wrong_version = inspect_nvidia_vfx_runtime()
                self.assertFalse(wrong_version.ready)
                self.assertEqual(wrong_version.installed_version, "0.0.0")

                with patch.object(
                    nvidia_vsr,
                    "_installed_version",
                    return_value=NVIDIA_VFX_VERSION,
                ):
                    no_terms = inspect_nvidia_vfx_runtime()
                    self.assertFalse(no_terms.ready)
                    self.assertFalse(no_terms.terms_current)

                    nvidia_vsr._write_acceptance(runtime_root)
                    ready = inspect_nvidia_vfx_runtime()
                self.assertTrue(ready.ready)
                self.assertTrue(ready.terms_current)
                self.assertEqual(ready.installed_version, NVIDIA_VFX_VERSION)

    def test_stale_terms_marker_is_not_current(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            runtime_root = Path(temp_dir) / "nvidia_vfx"
            (runtime_root / "nvvfx").mkdir(parents=True)
            marker = runtime_root / nvidia_vsr._ACCEPTANCE_FILENAME
            payload = nvidia_vsr._acceptance_payload()
            payload["wheel_sha256"] = "stale"
            marker.write_text(json.dumps(payload), encoding="utf-8")

            with (
                patch.object(nvidia_vsr, "_RUNTIME_ROOT", runtime_root),
                patch.object(
                    nvidia_vsr,
                    "_installed_version",
                    return_value=NVIDIA_VFX_VERSION,
                ),
            ):
                status = inspect_nvidia_vfx_runtime()

            self.assertFalse(status.ready)
            self.assertFalse(status.terms_current)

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
            NvidiaVSRJob(
                token="one",
                input_path=Path("one.mp4"),
                output_path=Path("one_upscaled.mp4"),
            ),
            NvidiaVSRJob(
                token="two",
                input_path=Path("two.mp4"),
                output_path=Path("two_upscaled.mp4"),
            ),
        ]
        with patch.object(
            nvidia_vsr,
            "_run_nvidia_vsr_batch_impl",
            side_effect=NvidiaVSRError("simulated worker fault"),
        ):
            outcomes = list(run_nvidia_vsr_batch(jobs))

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
            job = NvidiaVSRJob(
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
            process = _FakeWorkerProcess("SORAWM_EVENT {this is not json}\n")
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
                patch.object(nvidia_vsr, "_terminate_process_tree"),
                patch.object(
                    nvidia_vsr,
                    "_WindowsKillJob",
                    side_effect=OSError("disabled in test"),
                ),
            ):
                outcomes = list(run_nvidia_vsr_batch([job]))

            self.assertEqual(len(outcomes), 1)
            self.assertIn("malformed event data", outcomes[0].error)
            self.assertFalse(stage_path.exists())
            self.assertFalse(output_path.exists())
            self.assertEqual(
                list(root.glob(".nvidia-vsr-jobs-*.json")),
                [],
            )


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
            "conversion_matrix": "bt709",
            "conversion_range": "tv",
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            manifest = Path(temp_dir) / "jobs.json"
            manifest.write_text(
                json.dumps({"schema": 1, "jobs": [valid_job]}),
                encoding="utf-8",
            )
            jobs = self.worker._read_jobs(manifest)
            self.assertEqual(jobs[0]["fps"], 30.0)
            self.assertEqual(jobs[0]["frames"], 90)

            manifest.write_text(
                json.dumps({"schema": 1, "jobs": [valid_job, valid_job.copy()]}),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(RuntimeError, "repeats token"):
                self.worker._read_jobs(manifest)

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
