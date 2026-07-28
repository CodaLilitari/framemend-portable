import io
import json
import subprocess
import sys
import threading
import unittest
from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

from scripts.portable import seedvr2_worker
from sorawm import seedvr2


def _probe(
    path: Path,
    *,
    width: int = 640,
    height: int = 360,
    fps: float = 30.0,
    duration: float = 2.0,
    frames: int | None = 60,
    audio_streams: int = 0,
    ancillary_streams: int = 0,
) -> seedvr2.VideoProbe:
    return seedvr2.VideoProbe(
        path=path,
        width=width,
        height=height,
        fps=fps,
        nominal_fps=fps,
        duration=duration,
        frames=frames,
        audio_streams=audio_streams,
        ancillary_streams=ancillary_streams,
    )


class SeedVR2ModuleTests(unittest.TestCase):
    def test_candidate_requires_the_1080p_preset_to_actually_scale_up(self):
        cases = (
            (_probe(Path("normal-low-resolution.mp4")), True),
            (
                _probe(
                    Path("wide-1920x720.mp4"),
                    width=1920,
                    height=720,
                ),
                False,
            ),
            (
                _probe(
                    Path("tall-720x1920.mp4"),
                    width=720,
                    height=1920,
                ),
                False,
            ),
            (
                _probe(
                    Path("larger-than-target.mp4"),
                    width=2560,
                    height=1440,
                ),
                False,
            ),
        )

        for details, expected in cases:
            with self.subTest(
                dimensions=(details.width, details.height),
                expected=expected,
            ):
                with patch(
                    "sorawm.seedvr2.probe_video",
                    return_value=details,
                ):
                    eligible, returned = seedvr2.seedvr2_candidate(
                        details.path
                    )
                self.assertEqual(eligible, expected)
                self.assertIs(returned, details)

    def test_runtime_extraction_rejects_backslash_traversal_without_escape(self):
        with TemporaryDirectory() as temp_dir:
            pack_root = Path(temp_dir) / "seedvr2-pack"
            runtime_dir = pack_root / "runtime"
            runtime_dir.mkdir(parents=True)
            escaped_path = runtime_dir / "escaped.txt"
            member = SimpleNamespace(
                filename=r"..\escaped.txt",
                external_attr=0,
                is_dir=lambda: False,
            )
            archive = MagicMock()
            archive.__enter__.return_value = archive
            archive.infolist.return_value = [member]

            with (
                patch(
                    "sorawm.seedvr2.zipfile.ZipFile",
                    return_value=archive,
                ),
                patch.object(
                    Path,
                    "open",
                    side_effect=AssertionError(
                        "unsafe member reached filesystem write"
                    ),
                ),
                self.assertRaisesRegex(
                    seedvr2.SeedVR2Error,
                    "Unsafe path",
                ),
            ):
                seedvr2._safe_extract_runtime(pack_root)

            archive.open.assert_not_called()
            self.assertFalse(escaped_path.exists())
            self.assertFalse(
                (runtime_dir / "source-4490bd1.installing").exists()
            )

    def test_runtime_extraction_rejects_drive_style_member_before_any_write(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            pack_root = root / "seedvr2-pack"
            runtime_dir = pack_root / "runtime"
            runtime_dir.mkdir(parents=True)
            escaped_path = root.parent / f"{root.name}-drive-escape.txt"
            member = SimpleNamespace(
                filename=str(escaped_path),
                external_attr=0,
                is_dir=lambda: False,
            )
            archive = MagicMock()
            archive.__enter__.return_value = archive
            archive.infolist.return_value = [member]

            with (
                patch(
                    "sorawm.seedvr2.zipfile.ZipFile",
                    return_value=archive,
                ),
                patch.object(
                    Path,
                    "open",
                    side_effect=AssertionError(
                        "unsafe member reached filesystem write"
                    ),
                ),
                self.assertRaisesRegex(
                    seedvr2.SeedVR2Error,
                    "Unsafe path",
                ),
            ):
                seedvr2._safe_extract_runtime(pack_root)

            archive.open.assert_not_called()
            self.assertFalse(escaped_path.exists())
            self.assertFalse(
                (runtime_dir / "source-4490bd1.installing").exists()
            )

    def test_validated_output_must_preserve_frames_timing_aspect_and_have_no_audio(self):
        source_path = Path("benign-clean.mp4")
        stage_path = Path("benign-upscaled.mp4")
        source = _probe(
            source_path,
            audio_streams=1,
            ancillary_streams=1,
        )
        valid_stage = _probe(
            stage_path,
            width=1920,
            height=1080,
        )

        with patch("sorawm.seedvr2.probe_video", return_value=valid_stage):
            self.assertEqual(
                seedvr2._validate_upscaled_video(source, stage_path, 60),
                valid_stage,
            )

        invalid_cases = (
            (valid_stage, 59, "reported 59 frames"),
            (
                _probe(stage_path, width=1920, height=1080, audio_streams=1),
                60,
                "contains audio streams",
            ),
            (
                _probe(stage_path, width=1920, height=1080, fps=24.0),
                60,
                "changed frame rate",
            ),
            (
                _probe(stage_path, width=1440, height=1080),
                60,
                "aspect ratio",
            ),
        )
        for stage, worker_frames, expected in invalid_cases:
            with self.subTest(expected=expected):
                with (
                    patch("sorawm.seedvr2.probe_video", return_value=stage),
                    self.assertRaisesRegex(seedvr2.SeedVR2Error, expected),
                ):
                    seedvr2._validate_upscaled_video(
                        source,
                        stage_path,
                        worker_frames,
                    )

    def test_worker_level_failure_becomes_one_recoverable_outcome_per_job(self):
        jobs = [
            seedvr2.SeedVR2Job(
                token=f"item-{index}",
                input_path=Path(f"clean-{index}.mp4"),
                output_path=Path(f"clean-{index}_upscaled.mp4"),
            )
            for index in range(2)
        ]
        with patch(
            "sorawm.seedvr2._run_seedvr2_batch_impl",
            side_effect=RuntimeError("worker unavailable"),
        ):
            outcomes = list(seedvr2.run_seedvr2_batch(jobs))

        self.assertEqual([outcome.job for outcome in outcomes], jobs)
        self.assertTrue(
            all(outcome.error == "worker unavailable" for outcome in outcomes)
        )
        self.assertTrue(all(not outcome.success for outcome in outcomes))

    def test_final_validation_reports_missing_source_stream_topology(self):
        source = _probe(
            Path("benign-clean.mp4"),
            audio_streams=2,
            ancillary_streams=2,
        )
        stage = _probe(
            Path("benign-stage.mp4"),
            width=1920,
            height=1080,
        )
        final = _probe(
            Path("benign-final.mp4"),
            width=1920,
            height=1080,
            audio_streams=1,
            ancillary_streams=0,
        )

        with patch("sorawm.seedvr2.probe_video", return_value=final):
            warning = seedvr2._validate_final_video(
                source,
                stage,
                final.path,
            )

        self.assertIn("audio streams were omitted", warning)
        self.assertIn("ancillary source streams were omitted", warning)

        complete_final = _probe(
            final.path,
            width=1920,
            height=1080,
            audio_streams=2,
            ancillary_streams=2,
        )
        with patch(
            "sorawm.seedvr2.probe_video",
            return_value=complete_final,
        ):
            self.assertIsNone(
                seedvr2._validate_final_video(
                    source,
                    stage,
                    final.path,
                )
            )

    def test_stream_promotion_propagates_mux_warning(self):
        warning = "source data stream was omitted"
        with patch.object(
            seedvr2.SoraWM,
            "merge_audio_track",
            return_value=warning,
        ) as merge:
            returned = seedvr2._promote_with_source_streams(
                Path("benign-clean.mp4"),
                Path("benign-stage.mp4"),
                Path("benign-final.mp4"),
            )

        self.assertEqual(returned, warning)
        merge.assert_called_once_with(
            Path("benign-clean.mp4"),
            Path("benign-stage.mp4"),
            Path("benign-final.mp4"),
        )

    def test_mp4_recovery_is_remuxed_before_mkv_promotion(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "benign-clean.mkv"
            recovery = root / ".benign-stage.mp4"
            final = root / "benign-clean-upscaled.mkv"
            remux = root / ".benign-recovery.mkv"
            source.write_bytes(b"benign-source-placeholder")
            recovery.write_bytes(b"benign-mp4-placeholder")

            def fake_run(command, **kwargs):
                self.assertEqual(Path(command[command.index("-i") + 1]), recovery)
                self.assertEqual(Path(command[-1]), remux)
                self.assertEqual(
                    command[command.index("-c:v") + 1],
                    "copy",
                )
                remux.write_bytes(b"benign-mkv-placeholder")
                return SimpleNamespace(returncode=0, stderr=b"")

            with (
                patch.object(
                    seedvr2.SoraWM,
                    "merge_audio_track",
                    side_effect=seedvr2.AudioMergeError(
                        recovery,
                        RuntimeError("simulated mux failure"),
                    ),
                ),
                patch(
                    "sorawm.seedvr2._reserve_staging_path",
                    return_value=remux,
                ),
                patch(
                    "sorawm.seedvr2.subprocess.run",
                    side_effect=fake_run,
                ) as run,
            ):
                warning = seedvr2._promote_with_source_streams(
                    source,
                    recovery,
                    final,
                )

            self.assertEqual(
                warning,
                "Audio or ancillary streams could not be preserved",
            )
            self.assertTrue(final.is_file())
            self.assertEqual(final.suffix, ".mkv")
            self.assertEqual(final.read_bytes(), b"benign-mkv-placeholder")
            self.assertFalse(recovery.exists())
            self.assertFalse(remux.exists())
            run.assert_called_once()

    def test_inflight_cancel_terminates_worker_and_returns_recoverable_outcomes(self):
        class FakeProcess:
            def __init__(self):
                self.stdout = io.StringIO("")
                self.stderr = io.StringIO("")
                self.pid = 4321

            def poll(self):
                return None

            def wait(self, timeout=None):
                return 0

        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            runtime_source = root / "runtime"
            runtime_source.mkdir()
            jobs = []
            stage_paths = []
            for index in range(2):
                input_path = root / f"clean-{index}.mp4"
                input_path.write_bytes(b"benign-clean-placeholder")
                jobs.append(
                    seedvr2.SeedVR2Job(
                        token=f"video-{index:04d}",
                        input_path=input_path,
                        output_path=root / f"clean-{index}_upscaled.mp4",
                    )
                )
                stage_paths.append(root / f".stage-{index}.mp4")

            cancel_event = threading.Event()
            process = FakeProcess()

            def fake_popen(command, **kwargs):
                cancel_event.set()
                return process

            def fake_probe(path, *, count_frames=False):
                return _probe(Path(path), audio_streams=1)

            with (
                patch(
                    "sorawm.seedvr2.require_model_pack",
                    return_value=root,
                ),
                patch(
                    "sorawm.seedvr2._safe_extract_runtime",
                    return_value=runtime_source,
                ),
                patch(
                    "sorawm.seedvr2._reserve_staging_path",
                    side_effect=stage_paths,
                ),
                patch(
                    "sorawm.seedvr2.probe_video",
                    side_effect=fake_probe,
                ),
                patch(
                    "sorawm.seedvr2.subprocess.Popen",
                    side_effect=fake_popen,
                ) as popen,
                patch(
                    "sorawm.seedvr2._WindowsKillJob",
                    side_effect=OSError,
                ),
                patch("sorawm.seedvr2._terminate_process_tree") as terminate,
            ):
                outcomes = list(
                    seedvr2.run_seedvr2_batch(
                        jobs,
                        cancel_event=cancel_event,
                    )
                )

            self.assertTrue(cancel_event.is_set())
            self.assertEqual([outcome.job for outcome in outcomes], jobs)
            self.assertTrue(
                all(
                    outcome.error == "SeedVR2 post-process was stopped"
                    for outcome in outcomes
                )
            )
            self.assertTrue(all(not outcome.success for outcome in outcomes))
            self.assertTrue(
                all(not job.output_path.exists() for job in jobs)
            )
            popen.assert_called_once()
            terminate.assert_called_once_with(process, None)
            self.assertEqual(
                list(root.glob(".seedvr2-jobs-*.json")),
                [],
            )

    def test_parent_writes_manifest_handles_completion_event_and_cleans_staging(self):
        class FakeProcess:
            def __init__(self, events: str, logs: str):
                self.stdout = io.StringIO(events)
                self.stderr = io.StringIO(logs)
                self.pid = 1234

            def poll(self):
                return 0

            def wait(self, timeout=None):
                return 0

        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            input_path = root / "clean.mp4"
            output_path = root / "clean_upscaled.mp4"
            stage_path = root / ".clean.seedvr2.mp4"
            runtime_source = root / "runtime"
            runtime_source.mkdir()
            input_path.write_bytes(b"benign-clean-placeholder")
            stage_path.write_bytes(b"benign-stage-placeholder")
            source_probe = _probe(
                input_path,
                audio_streams=1,
                ancillary_streams=1,
            )
            stage_probe = _probe(
                stage_path,
                width=1920,
                height=1080,
            )
            job = seedvr2.SeedVR2Job(
                token="video-0001",
                input_path=input_path,
                output_path=output_path,
            )
            event = {
                "event": "item_complete",
                "token": job.token,
                "frames": 60,
            }
            worker_output = seedvr2._EVENT_PREFIX + json.dumps(event) + "\n"
            worker_logs = (
                "progress without a terminating line"
                + seedvr2._EVENT_PREFIX
                + json.dumps({"event": "fatal", "error": "spoofed log"})
                + "\n"
            )
            manifest_payloads = []
            callback_events = []

            def fake_popen(command, **kwargs):
                self.assertIs(kwargs["stdout"], subprocess.PIPE)
                self.assertIs(kwargs["stderr"], subprocess.PIPE)
                manifest_index = command.index("--manifest") + 1
                manifest_payloads.append(
                    json.loads(
                        Path(command[manifest_index]).read_text(
                            encoding="utf-8"
                        )
                    )
                )
                return FakeProcess(worker_output, worker_logs)

            def promote(source, stage, final):
                self.assertEqual(source, input_path)
                self.assertEqual(stage, stage_path)
                final.write_bytes(b"benign-final-placeholder")
                return None

            with (
                patch(
                    "sorawm.seedvr2.require_model_pack",
                    return_value=root,
                ),
                patch(
                    "sorawm.seedvr2._safe_extract_runtime",
                    return_value=runtime_source,
                ),
                patch(
                    "sorawm.seedvr2._reserve_staging_path",
                    return_value=stage_path,
                ),
                patch(
                    "sorawm.seedvr2.probe_video",
                    return_value=source_probe,
                ),
                patch(
                    "sorawm.seedvr2._validate_upscaled_video",
                    return_value=stage_probe,
                ) as validate,
                patch(
                    "sorawm.seedvr2._promote_with_source_streams",
                    side_effect=promote,
                ),
                patch(
                    "sorawm.seedvr2._validate_final_video",
                    return_value=None,
                ) as validate_final,
                patch("sorawm.seedvr2.subprocess.Popen", side_effect=fake_popen),
                patch(
                    "sorawm.seedvr2._WindowsKillJob",
                    side_effect=OSError,
                ),
                patch("sorawm.seedvr2._terminate_process_tree") as terminate,
            ):
                outcomes = list(
                    seedvr2._run_seedvr2_batch_impl(
                        [job],
                        event_callback=callback_events.append,
                    )
                )

            self.assertEqual(len(outcomes), 1)
            self.assertTrue(outcomes[0].success)
            self.assertEqual(outcomes[0].output_path, output_path)
            self.assertTrue(output_path.is_file())
            self.assertEqual(callback_events, [event])
            validate.assert_called_once_with(source_probe, stage_path, 60)
            validate_final.assert_called_once_with(
                source_probe,
                stage_probe,
                output_path,
            )
            terminate.assert_called_once()
            self.assertEqual(manifest_payloads[0]["schema"], 1)
            self.assertEqual(
                manifest_payloads[0]["jobs"],
                [
                    {
                        "token": job.token,
                        "input": str(input_path.resolve()),
                        "output": str(stage_path.resolve()),
                    }
                ],
            )
            self.assertEqual(
                list(root.glob(".seedvr2-jobs-*.json")),
                [],
            )
            self.assertFalse(stage_path.exists())

    def test_termination_closes_job_object_for_active_worker_tree(self):
        process = Mock()
        process.poll.return_value = None
        process.wait.return_value = 0
        job_object = Mock()

        seedvr2._terminate_process_tree(process, job_object)

        job_object.close.assert_called_once_with()
        process.wait.assert_called_once_with(timeout=10)
        process.terminate.assert_not_called()
        process.kill.assert_not_called()


class SeedVR2WorkerTests(unittest.TestCase):
    def test_broken_protocol_channel_exits_worker_immediately(self):
        stream = Mock()
        stream.write.side_effect = BrokenPipeError("controller disconnected")
        with (
            patch.object(seedvr2_worker, "_PROTOCOL_STREAM", stream),
            patch(
                "scripts.portable.seedvr2_worker.os._exit",
                side_effect=SystemExit(3),
            ) as hard_exit,
        ):
            with self.assertRaisesRegex(SystemExit, "3"):
                seedvr2_worker._emit("heartbeat")
        hard_exit.assert_called_once_with(3)

    def test_manifest_accepts_unicode_paths_and_rejects_missing_fields(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            manifest = root / "jobs.json"
            expected = [
                {
                    "token": "video-0001",
                    "input": str(root / "добрий-clean.mp4"),
                    "output": str(root / "добрий-clean-upscaled.mp4"),
                }
            ]
            manifest.write_text(
                json.dumps({"schema": 1, "jobs": expected}, ensure_ascii=False),
                encoding="utf-8",
            )
            self.assertEqual(seedvr2_worker._read_jobs(manifest), expected)

            for invalid in (
                {"schema": 1, "jobs": []},
                {"schema": 2, "jobs": expected},
                {
                    "schema": 1,
                    "jobs": [{"token": "video-0001", "input": "input.mp4"}],
                },
                {
                    "schema": 1,
                    "jobs": [expected[0], dict(expected[0])],
                },
            ):
                manifest.write_text(json.dumps(invalid), encoding="utf-8")
                with self.subTest(invalid=invalid):
                    with self.assertRaises(RuntimeError):
                        seedvr2_worker._read_jobs(manifest)

    def test_cuda_state_faults_are_fatal_but_ordinary_item_errors_are_not(self):
        class TorchOutOfMemoryError(RuntimeError):
            pass

        fatal_errors = (
            TorchOutOfMemoryError("allocation failed"),
            RuntimeError("CUDA out of memory"),
            RuntimeError("device-side assert triggered"),
            RuntimeError("an illegal memory access was encountered"),
            RuntimeError("CUBLAS_STATUS_EXECUTION_FAILED"),
        )
        for error in fatal_errors:
            with self.subTest(error=str(error)):
                self.assertTrue(
                    seedvr2_worker._is_fatal_runtime_error(error)
                )

        for error in (
            RuntimeError("unsupported input container"),
            ValueError("invalid frame count"),
        ):
            with self.subTest(error=str(error)):
                self.assertFalse(
                    seedvr2_worker._is_fatal_runtime_error(error)
                )

    def test_upstream_arguments_use_conservative_cached_7b_preset_and_restore_argv(self):
        captured = {}

        def parse_arguments():
            captured["argv"] = list(sys.argv)
            return SimpleNamespace(parsed=True)

        upstream = SimpleNamespace(
            __file__=str(Path("runtime") / "inference_cli.py"),
            parse_arguments=parse_arguments,
        )
        previous = list(sys.argv)
        result = seedvr2_worker._upstream_arguments(
            upstream,
            first_input="benign-clean.mp4",
            model_dir=Path("models"),
            dit_model="seedvr2-7b-fp8.safetensors",
            resolution=1080,
            max_resolution=1920,
            blocks_to_swap=16,
            chunk_size=45,
        )

        self.assertTrue(result.parsed)
        self.assertEqual(sys.argv, previous)
        arguments = captured["argv"]
        for flag, value in (
            ("--batch_size", "5"),
            ("--attention_mode", "sdpa"),
            ("--blocks_to_swap", "16"),
            ("--chunk_size", "45"),
            ("--resolution", "1080"),
            ("--max_resolution", "1920"),
        ):
            self.assertEqual(arguments[arguments.index(flag) + 1], value)
        for flag in (
            "--cache_dit",
            "--cache_vae",
            "--swap_io_components",
            "--vae_encode_tiled",
            "--vae_decode_tiled",
        ):
            self.assertIn(flag, arguments)
        self.assertNotIn("--prepend_frames", arguments)

    def test_worker_reuses_cache_across_successful_jobs(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            manifest = root / "jobs.json"
            jobs = [
                {
                    "token": "good",
                    "input": str(root / "good-clean.mp4"),
                    "output": str(root / "good-clean-upscaled.mp4"),
                },
                {
                    "token": "also-good",
                    "input": str(root / "also-good-clean.mp4"),
                    "output": str(root / "also-good-clean-upscaled.mp4"),
                },
            ]
            manifest.write_text(
                json.dumps({"schema": 1, "jobs": jobs}),
                encoding="utf-8",
            )
            options = Namespace(
                runtime_source=root / "runtime",
                model_dir=root / "models",
                manifest=manifest,
                dit_model="seedvr2-7b-fp8.safetensors",
                resolution=1080,
                max_resolution=1920,
                blocks_to_swap=16,
                chunk_size=45,
            )
            runner_cache_ids = []

            class FakeUpstream:
                __file__ = str(root / "runtime" / "inference_cli.py")

                @staticmethod
                def parse_arguments():
                    return SimpleNamespace()

                @staticmethod
                def process_single_file(
                    input_path,
                    args,
                    devices,
                    output_path,
                    *,
                    format_auto_detected,
                    runner_cache,
                ):
                    runner_cache_ids.append(id(runner_cache))
                    Path(output_path).write_bytes(b"benign-upscaled-placeholder")
                    return 7

            output = io.StringIO()
            with (
                patch(
                    "scripts.portable.seedvr2_worker._parse_arguments",
                    return_value=options,
                ),
                patch(
                    "scripts.portable.seedvr2_worker._load_upstream",
                    return_value=FakeUpstream(),
                ),
                patch.object(
                    seedvr2_worker,
                    "_PROTOCOL_STREAM",
                    output,
                ),
            ):
                self.assertEqual(seedvr2_worker.main(), 0)

            events = [
                json.loads(line[len(seedvr2_worker.EVENT_PREFIX) :])
                for line in output.getvalue().splitlines()
                if line.startswith(seedvr2_worker.EVENT_PREFIX)
            ]
            self.assertEqual(
                [event["event"] for event in events],
                [
                    "ready",
                    "item_start",
                    "item_complete",
                    "item_start",
                    "item_complete",
                    "finished",
                ],
            )
            self.assertEqual(events[2]["token"], "good")
            self.assertEqual(events[2]["frames"], 7)
            self.assertEqual(events[4]["token"], "also-good")
            self.assertEqual(len(set(runner_cache_ids)), 1)
            self.assertTrue(Path(jobs[0]["output"]).is_file())
            self.assertTrue(Path(jobs[1]["output"]).is_file())

    def test_any_processing_exception_stops_the_shared_worker(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            manifest = root / "jobs.json"
            jobs = [
                {
                    "token": "fails-first",
                    "input": str(root / "fails-first-clean.mp4"),
                    "output": str(root / "fails-first-clean-upscaled.mp4"),
                },
                {
                    "token": "must-not-run",
                    "input": str(root / "must-not-run-clean.mp4"),
                    "output": str(root / "must-not-run-clean-upscaled.mp4"),
                },
            ]
            manifest.write_text(
                json.dumps({"schema": 1, "jobs": jobs}),
                encoding="utf-8",
            )
            options = Namespace(
                runtime_source=root / "runtime",
                model_dir=root / "models",
                manifest=manifest,
                dit_model="seedvr2-7b-fp8.safetensors",
                resolution=1080,
                max_resolution=1920,
                blocks_to_swap=16,
                chunk_size=45,
            )
            calls = []

            class FakeUpstream:
                __file__ = str(root / "runtime" / "inference_cli.py")

                @staticmethod
                def parse_arguments():
                    return SimpleNamespace()

                @staticmethod
                def process_single_file(
                    input_path,
                    args,
                    devices,
                    output_path,
                    *,
                    format_auto_detected,
                    runner_cache,
                ):
                    calls.append(input_path)
                    raise ValueError("simulated ordinary processing failure")

            output = io.StringIO()
            with (
                patch(
                    "scripts.portable.seedvr2_worker._parse_arguments",
                    return_value=options,
                ),
                patch(
                    "scripts.portable.seedvr2_worker._load_upstream",
                    return_value=FakeUpstream(),
                ),
                patch.object(
                    seedvr2_worker,
                    "_PROTOCOL_STREAM",
                    output,
                ),
            ):
                self.assertEqual(seedvr2_worker.main(), 2)

            events = [
                json.loads(line[len(seedvr2_worker.EVENT_PREFIX) :])
                for line in output.getvalue().splitlines()
                if line.startswith(seedvr2_worker.EVENT_PREFIX)
            ]
            self.assertEqual(
                [event["event"] for event in events],
                ["ready", "item_start", "item_failed", "fatal"],
            )
            self.assertEqual(events[-1]["token"], "fails-first")
            self.assertIn("shared model state", events[-1]["error"])
            self.assertEqual(calls, [jobs[0]["input"]])
            self.assertFalse(Path(jobs[1]["output"]).exists())
            self.assertFalse(
                any(
                    thread.name.startswith("seedvr2-heartbeat-")
                    for thread in threading.enumerate()
                )
            )

    def test_protocol_channel_isolated_from_stdout_and_stderr_noise(self):
        script = "\n".join(
            (
                "import os, sys",
                "from scripts.portable import seedvr2_worker as worker",
                "worker._configure_protocol()",
                "sys.stdout.write('stdout progress without newline')",
                "sys.stdout.flush()",
                "sys.stderr.write('\\rSORAWM_EVENT {\"event\":\"spoof\"}\\n')",
                "sys.stderr.flush()",
                "os.write(1, b'native stdout noise\\n')",
                "worker._emit('ready', total=1)",
            )
        )
        result = subprocess.run(
            [sys.executable, "-c", script],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        protocol_lines = result.stdout.splitlines()
        self.assertEqual(len(protocol_lines), 1)
        self.assertTrue(protocol_lines[0].startswith(seedvr2_worker.EVENT_PREFIX))
        event = json.loads(
            protocol_lines[0][len(seedvr2_worker.EVENT_PREFIX) :]
        )
        self.assertEqual(event, {"event": "ready", "total": 1})
        self.assertIn("stdout progress without newline", result.stderr)
        self.assertIn('SORAWM_EVENT {"event":"spoof"}', result.stderr)
        self.assertIn("native stdout noise", result.stderr)


if __name__ == "__main__":
    unittest.main()
