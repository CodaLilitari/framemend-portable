import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from framemend import cli


class CliTests(unittest.TestCase):
    def test_package_import_is_lazy(self):
        completed = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "import framemend,sys;"
                    "assert 'framemend.core' not in sys.modules;"
                    "assert 'torch' not in sys.modules;"
                    "assert 'gradio' not in sys.modules;"
                    "assert callable(framemend.__getattr__)"
                ),
            ],
            capture_output=True,
            check=False,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_module_help_does_not_import_pipeline(self):
        completed = subprocess.run(
            [
                sys.executable,
                "-c",
                (
                    "import runpy,sys;"
                    "sys.argv=['framemend','--help'];"
                    "\ntry: runpy.run_module('framemend',run_name='__main__')"
                    "\nexcept SystemExit as exc:"
                    "\n assert exc.code == 0"
                    "\nelse: raise AssertionError('missing SystemExit')"
                    "\nassert 'framemend.pipeline' not in sys.modules"
                    "\nassert 'torch' not in sys.modules"
                    "\nassert 'gradio' not in sys.modules"
                ),
            ],
            capture_output=True,
            check=False,
            text=True,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_every_help_path_avoids_heavy_imports(self):
        commands = (
            ["--help"],
            ["process", "--help"],
            ["recover", "--help"],
            ["doctor", "--help"],
            ["models", "--help"],
            ["models", "status", "--help"],
            ["models", "install", "--help"],
            ["licenses", "--help"],
            ["web", "--help"],
        )
        for arguments in commands:
            with self.subTest(arguments=arguments):
                with (
                    patch.object(
                        cli,
                        "_load_pipeline",
                        side_effect=AssertionError("pipeline imported"),
                    ),
                    patch.object(
                        cli,
                        "_load_recovery",
                        side_effect=AssertionError("recovery imported"),
                    ),
                    patch.object(
                        cli.importlib,
                        "import_module",
                        side_effect=AssertionError("lazy module imported"),
                    ),
                    contextlib.redirect_stdout(io.StringIO()),
                    self.assertRaises(SystemExit) as raised,
                ):
                    cli.main(arguments)
                self.assertEqual(raised.exception.code, 0)

    def test_process_maps_all_stages_and_terms_to_shared_request(self):
        input_path = Path("input.mp4").resolve()
        output_dir = Path("out").resolve()
        captured = {}

        class FakeSettings:
            def __init__(self, **values):
                captured["settings"] = values

        class FakeRequest:
            def __init__(self, **values):
                captured["request"] = values

        class FakeProcessor:
            def __init__(self, *, event_callback):
                captured["callback"] = event_callback

            def run(self, request):
                captured["run_request"] = request
                return types.SimpleNamespace(
                    cancelled=False,
                    failures=(),
                    warnings=(),
                    manifest_path=Path("batch_state.json"),
                )

        pipeline = types.SimpleNamespace(
            expand_inputs=lambda values, recursive: (input_path,),
            BatchSettings=FakeSettings,
            BatchRequest=FakeRequest,
            BatchPipeline=FakeProcessor,
        )
        with (
            patch.object(cli, "_load_pipeline", return_value=pipeline),
            patch.object(cli, "_install_cancel_handler", return_value=None),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            code = cli.main(
                [
                    "process",
                    "input.mp4",
                    "--output-dir",
                    str(output_dir),
                    "--cleaner",
                    "e2fgvi-hq",
                    "--output-quality",
                    "lossless-master",
                    "--mask-coverage",
                    "wider",
                    "--denoise",
                    "medium",
                    "--deblur",
                    "high",
                    "--upscale",
                    "uhd",
                    "--upscale-model",
                    "clean-ultra",
                    "--codec",
                    "hevc",
                    "--no-preserve-clean-master",
                    "--accept-noncommercial-terms",
                    "--accept-nvidia-terms",
                    "--accept-unresolved-licenses",
                ]
            )

        self.assertEqual(code, 0)
        self.assertEqual(
            captured["settings"],
            {
                "watermark": True,
                "cleaner": "e2fgvi_hq",
                "output_quality": "lossless_master",
                "mask_coverage": "wider",
                "denoise_strength": "medium",
                "deblur_strength": "high",
                "upscale_target": "uhd",
                "upscale_quality": "high_bitrate_ultra",
                "codec": "hevc",
                "preserve_clean_master": False,
                "accept_noncommercial_terms": True,
                "accept_nvidia_terms": True,
                "accept_unresolved_licenses": True,
            },
        )
        self.assertEqual(captured["request"]["inputs"], (input_path,))
        self.assertEqual(captured["request"]["output_dir"], output_dir)

    def test_every_cleaner_can_be_selected(self):
        from framemend.schemas import CleanerType

        parser = cli._build_parser()
        for cleaner in CleanerType:
            spelled = cleaner.value.replace("_", "-")
            with self.subTest(cleaner=spelled):
                args = parser.parse_args(
                    ["process", "clip.mp4", "--cleaner", spelled]
                )
                self.assertEqual(args.cleaner, cleaner.value)

    def test_process_rejects_explicit_output_for_resolved_batch(self):
        pipeline = types.SimpleNamespace(
            expand_inputs=lambda values, recursive: (
                Path("one.mp4"),
                Path("two.mp4"),
            )
        )
        stderr = io.StringIO()
        with (
            patch.object(cli, "_load_pipeline", return_value=pipeline),
            contextlib.redirect_stderr(stderr),
        ):
            code = cli.main(
                ["process", ".", "--output", "result.mp4"]
            )
        self.assertEqual(code, 2)
        self.assertIn("exactly one", stderr.getvalue())

    def test_pipeline_exit_codes_are_stable(self):
        for cancelled, failures, expected in (
            (False, (), 0),
            (False, ("bad",), 1),
            (True, (), 130),
        ):
            with self.subTest(cancelled=cancelled, failures=failures):
                result = types.SimpleNamespace(
                    cancelled=cancelled,
                    failures=failures,
                )
                self.assertEqual(cli._result_exit_code(result), expected)

    def test_recover_lists_without_loading_pipeline(self):
        record = types.SimpleNamespace(
            manifest_path=Path("output/batch_state.json"),
            pending_items=2,
            total_items=3,
            updated_at="2026-08-03T12:00:00Z",
        )
        recovery = types.SimpleNamespace(
            list_recoverable_batches=Mock(return_value=[record])
        )
        stdout = io.StringIO()
        with (
            patch.object(cli, "_load_recovery", return_value=recovery),
            patch.object(
                cli,
                "_load_pipeline",
                side_effect=AssertionError("pipeline loaded while listing"),
            ),
            contextlib.redirect_stdout(stdout),
        ):
            code = cli.main(["recover", "--root", "output"])
        self.assertEqual(code, 0)
        self.assertIn("2/3 pending", stdout.getvalue())

    def test_manifest_path_resolves_legacy_batch_and_one_flat_sidecar(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            legacy = root / "legacy" / "batch_state.json"
            legacy.parent.mkdir()
            legacy.write_text("{}", encoding="utf-8")
            sidecar = root / "chosen" / ".fm-b" / "batch-id.json"
            sidecar.parent.mkdir(parents=True)
            sidecar.write_text("{}", encoding="utf-8")

            self.assertEqual(cli._manifest_path(legacy.parent), legacy.resolve())
            self.assertEqual(
                cli._manifest_path(sidecar.parent.parent),
                sidecar.resolve(),
            )
            self.assertEqual(
                cli._manifest_path(sidecar.parent),
                sidecar.resolve(),
            )

    def test_manifest_path_rejects_ambiguous_flat_sidecars(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            metadata = root / ".fm-b"
            metadata.mkdir()
            (metadata / "one.json").write_text("{}", encoding="utf-8")
            (metadata / "two.json").write_text("{}", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "multiple recovery"):
                cli._manifest_path(root)

    def test_recover_passes_explicit_reacceptance_overrides(self):
        captured = {}

        class FakeRequest:
            def __init__(self, **values):
                captured.update(values)

        class FakeProcessor:
            def __init__(self, *, event_callback):
                self.event_callback = event_callback

            def run(self, request):
                return types.SimpleNamespace(
                    cancelled=False,
                    failures=(),
                    warnings=(),
                    manifest_path=Path("batch_state.json"),
                )

        pipeline = types.SimpleNamespace(
            BatchRequest=FakeRequest,
            BatchPipeline=FakeProcessor,
        )
        with (
            patch.object(
                cli,
                "_load_recovery",
                return_value=types.SimpleNamespace(),
            ),
            patch.object(cli, "_load_pipeline", return_value=pipeline),
            patch.object(cli, "_install_cancel_handler", return_value=None),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            code = cli.main(
                [
                    "recover",
                    "batch_state.json",
                    "--accept-noncommercial-terms",
                    "--accept-nvidia-terms",
                    "--accept-unresolved-licenses",
                ]
            )

        self.assertEqual(code, 0)
        self.assertTrue(captured["recovery_accept_noncommercial_terms"])
        self.assertTrue(captured["recovery_accept_nvidia_terms"])
        self.assertTrue(captured["recovery_accept_unresolved_licenses"])

    def test_licenses_json_is_machine_readable(self):
        report = {"schema": 1, "unverified_component_ids": ["pcm"]}
        compliance = types.SimpleNamespace(
            build_compliance_report=Mock(return_value=report),
            format_compliance_report=Mock(),
        )
        stdout = io.StringIO()
        original_import = cli.importlib.import_module

        def load(name):
            if name == "framemend.compliance":
                return compliance
            return original_import(name)

        with (
            patch.object(cli.importlib, "import_module", side_effect=load),
            contextlib.redirect_stdout(stdout),
        ):
            code = cli.main(["licenses", "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(stdout.getvalue()), report)

    def test_models_status_without_pack_inspects_every_optional_pack(self):
        statuses = {
            name: types.SimpleNamespace(
                pack=types.SimpleNamespace(display_name=name),
                root=Path(name),
                ready=True,
            )
            for name in ("propainter", "diffueraser")
        }
        models = types.SimpleNamespace(
            get_model_pack=lambda name: types.SimpleNamespace(name=name),
            model_pack_root=lambda pack: Path(pack.name),
            inspect_model_pack=lambda pack, root: statuses[pack.name],
        )
        original_import = cli.importlib.import_module

        def load(name):
            if name == "framemend.model_packs":
                return models
            return original_import(name)

        with (
            patch.object(cli.importlib, "import_module", side_effect=load),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            code = cli.main(["models", "status"])
        self.assertEqual(code, 0)

    def test_models_install_uses_cooperative_cancellation_and_returns_130(self):
        class FakeCancelled(Exception):
            pass

        seen = {}

        def install(_pack, **kwargs):
            seen.update(kwargs)
            raise FakeCancelled("download stopped")

        models = types.SimpleNamespace(
            ModelPackCancelled=FakeCancelled,
            get_model_pack=lambda name: types.SimpleNamespace(
                name=name,
                display_name=name,
            ),
            model_pack_root=lambda pack: Path(pack.name),
            install_model_pack=install,
        )
        original_import = cli.importlib.import_module

        def load(name):
            if name == "framemend.model_packs":
                return models
            return original_import(name)

        stderr = io.StringIO()
        with (
            patch.object(cli.importlib, "import_module", side_effect=load),
            patch.object(cli, "_install_cancel_handler", return_value=None),
            contextlib.redirect_stderr(stderr),
        ):
            code = cli.main(["models", "install", "propainter"])

        self.assertEqual(code, 130)
        self.assertIn("download stopped", stderr.getvalue())
        self.assertIn("cancel_event", seen)
        self.assertFalse(seen["cancel_event"].is_set())

    def test_web_defaults_to_no_browser_and_imports_gradio_only_on_command(self):
        diagnostics = Mock()
        diagnostics_module = types.SimpleNamespace(
            start_run_diagnostics=Mock(return_value=diagnostics)
        )
        web_app = types.SimpleNamespace(main=Mock())
        requested = []

        def load(name):
            requested.append(name)
            if name == "framemend.diagnostics":
                return diagnostics_module
            if name == "gradio_app":
                return web_app
            raise AssertionError(name)

        with (
            patch.object(cli.importlib, "import_module", side_effect=load),
            patch.dict(os.environ, {}, clear=False),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            os.environ.pop("FRAMEMEND_OPEN_BROWSER", None)
            code = cli.main(["web"])
            self.assertEqual(os.environ["FRAMEMEND_OPEN_BROWSER"], "0")

        self.assertEqual(code, 0)
        self.assertEqual(
            requested,
            ["framemend.diagnostics", "gradio_app"],
        )
        web_app.main.assert_called_once_with()
        diagnostics.close.assert_called_once_with(outcome="completed")

    def test_setup_exception_returns_two(self):
        pipeline = types.SimpleNamespace(
            expand_inputs=Mock(side_effect=RuntimeError("preflight failed"))
        )
        stderr = io.StringIO()
        with (
            patch.object(cli, "_load_pipeline", return_value=pipeline),
            contextlib.redirect_stderr(stderr),
        ):
            code = cli.main(["process", "input.mp4"])
        self.assertEqual(code, 2)
        self.assertIn("preflight failed", stderr.getvalue())


class PortableCliLauncherTests(unittest.TestCase):
    def test_portable_cli_launcher_is_private_and_browser_neutral(self):
        root = Path(__file__).resolve().parents[1]
        batch = (root / "framemend-cli.bat").read_text(encoding="utf-8")
        launcher = (
            root / "scripts" / "portable" / "launch_cli_windows.ps1"
        ).read_text(encoding="utf-8")

        self.assertIn("%~dp0", batch)
        self.assertIn("launch_cli_windows.ps1", batch)
        self.assertIn("FRAMEMEND_DATA_DIR", launcher)
        self.assertIn("FRAMEMEND_MODEL_DIR", launcher)
        self.assertIn("CUDA_CACHE_PATH", launcher)
        self.assertIn("-m framemend @CliArguments", launcher)
        self.assertIn("$helpRequested", launcher)
        self.assertLess(
            launcher.index("if ($helpRequested -or $versionRequested)"),
            launcher.index("    Confirm-PortableRuntime"),
        )
        self.assertNotIn("app_entry.py", launcher)
        self.assertNotIn("Start-Process", launcher)


if __name__ == "__main__":
    unittest.main()
