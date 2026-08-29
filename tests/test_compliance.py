import hashlib
import json
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from framemend.compliance import (
    ComplianceAcceptanceError,
    build_compliance_report,
    load_asset_manifest,
    load_component_manifest,
    locked_runtime_artifacts,
    locked_runtime_requirements,
    require_acceptances,
    required_acceptances,
    runtime_distribution_inventory,
    validate_component_manifest,
)

ROOT = Path(__file__).resolve().parent.parent


class ComplianceManifestTests(unittest.TestCase):
    def test_checked_in_component_and_asset_manifests_validate(self):
        components = load_component_manifest()
        assets = load_asset_manifest()

        self.assertEqual(components["schema"], 1)
        self.assertTrue(components["technical_audit_only"])
        self.assertEqual(
            components["release_policy"]["full_offline"],
            "local-stage-only-no-archive",
        )
        self.assertEqual(
            components["release_policy"]["audit_date"],
            "2026-08-29",
        )
        self.assertEqual(
            components["release_policy"]["audit_report"],
            "docs/license-audit/windows-cuda-v0.1.0.md",
        )
        self.assertEqual(
            components["release_policy"]["starter_audit_classification"],
            "PASS_WITH_UNRESOLVED_WARNINGS",
        )
        self.assertEqual(
            components["release_policy"]["full_offline_audit_classification"],
            "FAIL_CLOSED_DO_NOT_PUBLISH",
        )
        self.assertEqual(len(components["license_files"]), 13)
        self.assertEqual(len(assets["assets"]), 6)
        self.assertFalse(
            any(
                asset["path"].startswith("docs/images/rc9/")
                for asset in assets["assets"]
            )
        )

        attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8")
        for byte_pinned_pattern in (
            "LICENSE text eol=lf",
            "THIRD_PARTY_COMPONENTS.json text eol=lf",
            "requirements-portable-windows.txt text eol=lf",
            "licenses/*.txt text eol=lf",
            "licenses/*.md text eol=lf",
        ):
            self.assertIn(byte_pinned_pattern, attributes)
        self.assertEqual(
            {
                asset["path"]
                for asset in assets["assets"]
                if asset["path"].startswith("docs/images/rc14/")
            },
            {
                "docs/images/rc14/02-web-ui-home.jpg",
                "docs/images/rc14/03-synthetic-multi-file-selection.jpg",
                "docs/images/rc14/04-nvidia-denoise-deblur-chain.jpg",
                "docs/images/rc14/05-nvidia-upscale-settings.jpg",
                "docs/images/rc14/06-synthetic-batch-active.jpg",
                "docs/images/rc14/07-synthetic-completed-outputs.jpg",
            },
        )
        self.assertEqual(
            {
                source["name"]: source["sha256"]
                for source in assets["source_inputs"]
            },
            {
                "SYNTHETIC_RC14_landscape_grid.mp4": (
                    "7620eae1795e6da07e7f5efd4e17949d571607f79866607d167138e272af9341"
                ),
                "SYNTHETIC_RC14_portrait_bars.mp4": (
                    "551b391490f5d3b481f81b5f3a7ee6488e3ab7da6408380ae5ada8fa6c579fb3"
                ),
                "SYNTHETIC_RC14_square_motion.mp4": (
                    "ae9fb8ad4d066025d35b47e85a263b93e62109b059531e4aea2cf4d0d63f13fe"
                ),
            },
        )

    def test_unverified_components_are_visible_and_never_claim_clearance(self):
        manifest = load_component_manifest()
        by_id = {
            component["id"]: component
            for component in manifest["components"]
        }
        expected_unverified = {
            "e2fgvi-hq",
            "propainter",
            "diffueraser",
            "pcm-sd15-weight",
            "big-lama-checkpoint",
            "openmmlab-spynet",
            "sora-watermark-detector-weight",
            "ultralytics",
            "ultralytics-thop",
            "portable-python-lock",
            "microsoft-app-local-runtime",
        }

        actual_unverified = {
            component["id"]
            for component in manifest["components"]
            if component["audit_status"] != "verified"
        }
        self.assertEqual(actual_unverified, expected_unverified)
        self.assertEqual(len(manifest["components"]), 20)
        self.assertEqual(
            sum(
                component["audit_status"] == "verified"
                for component in manifest["components"]
            ),
            9,
        )
        for component_id in expected_unverified:
            component = by_id[component_id]
            self.assertEqual(component["audit_status"], "unverified")
            self.assertTrue(component["warning"])
        self.assertEqual(
            by_id["pcm-sd15-weight"]["license"]["expression"],
            "NOASSERTION",
        )
        self.assertIn(
            "unresolved-license",
            by_id["pcm-sd15-weight"]["acceptance"],
        )

    def test_terms_gates_are_machine_readable_and_explicit(self):
        self.assertEqual(
            required_acceptances(
                ("e2fgvi-hq", "pcm-sd15-weight", "nvidia-vfx")
            ),
            frozenset(
                {"noncommercial", "unresolved-license", "nvidia-terms"}
            ),
        )
        self.assertEqual(
            required_acceptances(("propainter", "diffueraser")),
            frozenset({"noncommercial", "unresolved-license"}),
        )
        self.assertEqual(
            required_acceptances(("e2fgvi-hq",)),
            frozenset({"noncommercial", "unresolved-license"}),
        )
        with self.assertRaisesRegex(
            ComplianceAcceptanceError,
            "Acknowledging an unresolved license is not a permission grant",
        ):
            require_acceptances(
                ("e2fgvi-hq", "pcm-sd15-weight", "nvidia-vfx"),
                accept_noncommercial=True,
                accept_nvidia_terms=True,
            )

        require_acceptances(
            ("e2fgvi-hq", "pcm-sd15-weight", "nvidia-vfx"),
            accept_noncommercial=True,
            accept_nvidia_terms=True,
            accept_unresolved_licenses=True,
        )

    def test_local_lock_hash_is_validated(self):
        manifest = load_component_manifest()
        mutated = json.loads(json.dumps(manifest))
        component = next(
            item
            for item in mutated["components"]
            if item["id"] == "portable-python-lock"
        )
        component["artifacts"][0]["sha256"] = "0" * 64

        problems = validate_component_manifest(mutated, root=ROOT)

        self.assertTrue(
            any("local SHA-256 changed" in problem for problem in problems)
        )

    def test_every_optional_model_pack_artifact_has_exact_manifest_provenance(self):
        from framemend.model_packs import (
            DIFFUERASER_MODEL_PACK,
            PROPAINTER_MODEL_PACK,
        )

        manifest = load_component_manifest()
        recorded = {
            artifact["sha256"]: artifact
            for component in manifest["components"]
            for artifact in component["artifacts"]
        }
        expected = {
            artifact.sha256: artifact
            for pack in (PROPAINTER_MODEL_PACK, DIFFUERASER_MODEL_PACK)
            for artifact in pack.artifacts
        }

        self.assertTrue(set(expected).issubset(recorded))
        for digest, artifact in expected.items():
            with self.subTest(artifact=artifact.name):
                self.assertEqual(
                    recorded[digest]["size_bytes"],
                    artifact.size,
                )
                self.assertEqual(recorded[digest]["source_url"], artifact.url)

    def test_complete_release_license_texts_are_pinned(self):
        expected = {
            "Ultralytics-AGPL-3.0.txt": (
                "e9df4c4e4e64b8168a71c3c67668dcff"
                "abbe8fca11d4ac4a7d5482562cd1679c",
                30_000,
            ),
            "FFmpeg-GPL-3.0.txt": (
                "0ae0485a5bd37a63e63603596417e4eb0"
                "e653334fa6c7f932ca3a0e85d4af227",
                30_000,
            ),
            "RAFT-BSD-3-Clause.txt": (
                "399af7e243d625e8dea2b3f81fec676e"
                "a19bacf7d9ce8cfd4ce15530d8a66173",
                1_400,
            ),
            "OpticalFlow-Visualization-MIT.txt": (
                "969351bbf2a1f249aa0339df51b08fd6"
                "aae8986f3c4bb2e1f5f75c7e992cdb01",
                1_000,
            ),
            "T2T-ViT-Clear-BSD.txt": (
                "aa9ef78719c4db82567d6c9ef8fb8f97"
                "df550de3a71b65ae4bdd0953a2d0197b",
                1_700,
            ),
            "Focal-Transformer-MIT.txt": (
                "7c77a44a8acd9b41fdc209864a8016b3"
                "d430b5d0e09309818d5b7444336df744",
                1_000,
            ),
            "CycleGAN-pix2pix-Composite-BSD.txt": (
                "5474d910fc756107f149fb5ea08e5573"
                "64d1607acda4e79a03b8e8f7a6279593",
                3_500,
            ),
        }
        for filename, (expected_hash, minimum_size) in expected.items():
            with self.subTest(filename=filename):
                path = ROOT / "licenses" / filename
                self.assertTrue(path.is_file())
                self.assertGreater(path.stat().st_size, minimum_size)
                self.assertEqual(
                    hashlib.sha256(path.read_bytes()).hexdigest(),
                    expected_hash,
                )

    def test_every_locked_distribution_is_inventoryable(self):
        requirements = locked_runtime_requirements()
        artifacts = locked_runtime_artifacts()
        self.assertEqual(len(requirements), 91)
        self.assertEqual(set(requirements), set(artifacts))
        self.assertTrue(
            all(record["sha256"] for record in artifacts.values())
        )

        with TemporaryDirectory() as temp_dir:
            lock = Path(temp_dir) / "lock.txt"
            lock.write_text(
                "Known_Package==1.2.3 \\\n"
                "    --hash=sha256:" + "0" * 64 + "\n"
                "missing-package==4.5.6 \\\n"
                "    --hash=sha256:" + "1" * 64 + "\n",
                encoding="utf-8",
            )
            known = SimpleNamespace(
                metadata={
                    "Name": "known-package",
                    "License-Expression": "MIT",
                },
                files=[Path("known_package-1.2.3.dist-info/LICENSE")],
                version="1.2.3",
            )
            with patch(
                "framemend.compliance.importlib.metadata.distributions",
                return_value=[known],
            ):
                inventory = runtime_distribution_inventory(
                    site_packages=Path(temp_dir),
                    lock_path=lock,
                )

        self.assertEqual(
            [(item["name"], item["status"]) for item in inventory],
            [
                ("known-package", "installed"),
                ("missing-package", "missing"),
            ],
        )
        self.assertEqual(inventory[0]["license_expression"], "MIT")
        self.assertEqual(inventory[0]["audit_status"], "unverified")
        self.assertEqual(inventory[0]["redistribution"], "unverified")
        self.assertEqual(
            inventory[0]["locked_artifact_sha256"],
            ["0" * 64],
        )
        self.assertEqual(
            inventory[0]["license_files"],
            ["known_package-1.2.3.dist-info/LICENSE"],
        )

    def test_report_retains_technical_audit_disclaimer(self):
        report = build_compliance_report(include_runtime=False)
        self.assertTrue(report["technical_audit_only"])
        self.assertIn("not legal advice", report["audit_disclaimer"])
        self.assertIn("pcm-sd15-weight", report["unverified_component_ids"])

    def test_release_license_scope_and_dated_audit_are_explicit(self):
        scope = (ROOT / "LICENSE_SCOPE.md").read_text(encoding="utf-8")
        audit = (
            ROOT
            / "docs"
            / "license-audit"
            / "windows-cuda-v0.1.0.md"
        ).read_text(encoding="utf-8")

        self.assertIn("Apache-2.0 does not automatically apply", scope)
        self.assertIn("E2FGVI-HQ and its checkpoint", scope)
        self.assertIn("PASS_WITH_UNRESOLVED_WARNINGS", audit)
        self.assertIn("FAIL_CLOSED_DO_NOT_PUBLISH", audit)
        self.assertIn("9 verified and 11 unverified", " ".join(audit.split()))
        self.assertIn("Free-of-charge distribution does not waive", audit)

    def test_obsolete_demo_server_assets_are_not_tracked_runtime_inputs(self):
        for relative_name in (
            ".streamlit/config.toml",
            "notebooks/imputation.ipynb",
            "assests/wechat_reward.jpg",
            "mds/reward.md",
            "resources/model_version.json",
            "resources/watermark_template.png",
            "framemend/utils/watermark_utls.py",
        ):
            with self.subTest(relative_name=relative_name):
                self.assertFalse((ROOT / relative_name).exists())

    def test_tracked_binary_and_media_files_are_explicitly_allowlisted(self):
        if not (ROOT / ".git").exists():
            self.skipTest("tracked-file audit requires a Git checkout")
        completed = subprocess.run(
            ["git", "ls-files", "-z"],
            cwd=ROOT,
            check=True,
            capture_output=True,
        )
        tracked = {
            Path(path.decode("utf-8"))
            for path in completed.stdout.split(b"\0")
            if path
        }
        binary_suffixes = {
            ".7z",
            ".avi",
            ".bin",
            ".bmp",
            ".dll",
            ".exe",
            ".gif",
            ".ico",
            ".jpeg",
            ".jpg",
            ".mkv",
            ".mov",
            ".mp4",
            ".onnx",
            ".pth",
            ".pt",
            ".pyd",
            ".safetensors",
            ".webm",
            ".webp",
            ".whl",
            ".zip",
        }
        tracked_binary = {
            path for path in tracked if path.suffix.lower() in binary_suffixes
        }
        provenance = load_asset_manifest()
        documented_assets = {
            Path(asset["path"]) for asset in provenance["assets"]
        }

        self.assertEqual(tracked_binary, documented_assets)


if __name__ == "__main__":
    unittest.main()
