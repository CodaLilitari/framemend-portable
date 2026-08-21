import hashlib
import json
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
        self.assertEqual(len(components["license_files"]), 8)
        self.assertEqual(len(assets["assets"]), 6)
        self.assertFalse(
            any(
                asset["path"].startswith("docs/images/rc9/")
                for asset in assets["assets"]
            )
        )
        self.assertEqual(
            {
                asset["path"]
                for asset in assets["assets"]
                if asset["path"].startswith("docs/images/rc12/")
            },
            {
                "docs/images/rc12/02-web-ui-home.jpg",
                "docs/images/rc12/03-synthetic-multi-file-selection.jpg",
                "docs/images/rc12/04-nvidia-denoise-deblur-chain.jpg",
                "docs/images/rc12/05-nvidia-upscale-settings.jpg",
                "docs/images/rc12/06-synthetic-batch-active.jpg",
                "docs/images/rc12/07-synthetic-completed-outputs.jpg",
            },
        )
        self.assertEqual(
            {
                source["name"]: source["sha256"]
                for source in assets["source_inputs"]
            },
            {
                "SYNTHETIC_ONLY_landscape_grid_30fps.mp4": (
                    "ee03026388d6f4313076345d561ff03ee62eee2f14466d240192b366d4eba12e"
                ),
                "SYNTHETIC_ONLY_portrait_bars_24fps.mp4": (
                    "89c9c8ce76a123946eefc9c37e3260ac8ecd56c96bfb8bbc15e91a894965f002"
                ),
                "SYNTHETIC_ONLY_square_motion_30fps.mp4": (
                    "cbb496389fa33cdb7ec82417f3e35912bb4be57be239c8dcfacbb969d1387608"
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
            "pcm-sd15-weight",
            "big-lama-checkpoint",
            "openmmlab-spynet",
            "sora-watermark-detector-weight",
            "ultralytics",
            "ultralytics-thop",
            "portable-python-lock",
            "microsoft-app-local-runtime",
        }

        self.assertTrue(expected_unverified.issubset(by_id))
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

    def test_full_agpl_and_ffmpeg_license_texts_are_pinned(self):
        expected = {
            "Ultralytics-AGPL-3.0.txt": (
                "e9df4c4e4e64b8168a71c3c67668dcff"
                "abbe8fca11d4ac4a7d5482562cd1679c"
            ),
            "FFmpeg-GPL-3.0.txt": (
                "0ae0485a5bd37a63e63603596417e4eb0"
                "e653334fa6c7f932ca3a0e85d4af227"
            ),
        }
        for filename, expected_hash in expected.items():
            with self.subTest(filename=filename):
                path = ROOT / "licenses" / filename
                self.assertTrue(path.is_file())
                self.assertGreater(path.stat().st_size, 30_000)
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


if __name__ == "__main__":
    unittest.main()
