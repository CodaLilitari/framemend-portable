# ruff: noqa: SIM117

import hashlib
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from sorawm.model_packs import (
    DIFFUERASER_MODEL_PACK,
    PROPAINTER_MODEL_PACK,
    SEEDVR2_DIT_FILENAME,
    SEEDVR2_MODEL_PACK,
    SEEDVR2_VAE_FILENAME,
    ModelArtifact,
    ModelPack,
    ModelPackError,
    ModelPackLicenseError,
    ModelPackNotReadyError,
    _artifact_path,
    _installation_lock,
    _marker_path,
    _write_verified_marker,
    inspect_model_pack,
    install_model_pack,
    optional_installer_requirements,
    require_model_pack,
)


def make_tiny_pack(
    name: str,
    *,
    dependencies: tuple[str, ...] = (),
    restricted: bool = False,
    license_files: tuple[str, ...] = (),
) -> tuple[ModelPack, bytes]:
    content = f"{name}-model".encode("ascii")
    artifact = ModelArtifact(
        name=f"{name} test model",
        relative_path=PurePosixPath("weights/model.bin"),
        url="https://example.invalid/model.bin",
        size=len(content),
        sha256=hashlib.sha256(content).hexdigest(),
        license_id="test-only",
        source_url="https://example.invalid/source",
    )
    return (
        ModelPack(
            name=name,
            schema=1,
            display_name=name.title(),
            artifacts=(artifact,),
            requirements=(),
            dependencies=dependencies,
            requires_noncommercial_acceptance=restricted,
            license_notice="Test non-commercial terms.",
            license_files=license_files,
        ),
        content,
    )


def materialize_ready_pack(
    root: Path,
    pack: ModelPack,
    content: bytes,
    *,
    accepted: bool = False,
) -> None:
    root.mkdir(parents=True, exist_ok=True)
    destination = _artifact_path(root, pack.artifacts[0])
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)
    _write_verified_marker(
        root,
        pack,
        noncommercial_accepted=accepted,
    )


class ModelPackTests(unittest.TestCase):
    def test_seedvr2_pack_uses_immutable_revision_pins_and_apache_terms(self):
        artifacts = {
            str(artifact.relative_path): artifact
            for artifact in SEEDVR2_MODEL_PACK.artifacts
        }

        self.assertEqual(SEEDVR2_MODEL_PACK.name, "seedvr2_7b_fp8")
        self.assertEqual(SEEDVR2_MODEL_PACK.schema, 1)
        self.assertEqual(SEEDVR2_MODEL_PACK.dependencies, ())
        self.assertFalse(
            SEEDVR2_MODEL_PACK.requires_noncommercial_acceptance
        )
        self.assertEqual(
            SEEDVR2_MODEL_PACK.license_files,
            ("Apache-2.0.txt",),
        )
        self.assertTrue(
            all(
                artifact.license_id == "Apache-2.0"
                for artifact in SEEDVR2_MODEL_PACK.artifacts
            )
        )

        runtime = artifacts["runtime/SeedVR2-4490bd1.zip"]
        dit = artifacts[SEEDVR2_DIT_FILENAME]
        vae = artifacts[SEEDVR2_VAE_FILENAME]
        self.assertEqual(runtime.size, 4_864_981)
        self.assertEqual(
            runtime.sha256,
            "04c61842bc00fd8673e6bc9a3b1b1935955461f363791070ed14d67d2a2e77fb",
        )
        self.assertIn(
            "4490bd1f482e026674543386bb2a4d176da245b9",
            runtime.url,
        )
        self.assertEqual(dit.size, 8_466_296_338)
        self.assertEqual(
            dit.sha256,
            "3d68b5ec0b295ae28092e355c8cad870edd00b817b26587d0cb8f9dd2df19bb2",
        )
        self.assertIn(
            "ac66d6d98fa49975d893b58c55bff7677191c862",
            dit.url,
        )
        self.assertEqual(vae.size, 501_324_814)
        self.assertEqual(
            vae.sha256,
            "20678548f420d98d26f11442d3528f8b8c94e57ee046ef93dbb7633da8612ca1",
        )
        self.assertIn(
            "09ced71023636e9bc8cdf9cdecfb2625d1e691e8",
            vae.url,
        )
        for artifact in (runtime, dit, vae):
            self.assertNotIn("/main/", artifact.url)
            self.assertNotIn("/latest/", artifact.url)
            self.assertEqual(len(artifact.sha256), 64)

        with self.assertRaises(FrozenInstanceError):
            runtime.size = 1
        with self.assertRaises(FrozenInstanceError):
            SEEDVR2_MODEL_PACK.schema = 2

    def test_seedvr2_pack_declares_worker_requirements_without_replacing_torch(self):
        requirements = {
            requirement.distribution: requirement
            for requirement in SEEDVR2_MODEL_PACK.requirements
        }

        self.assertEqual(requirements["torch"].specifier, "==2.12.1+cu132")
        self.assertFalse(requirements["torch"].installer_managed)
        self.assertEqual(
            requirements["torchvision"].specifier,
            "==0.27.1+cu132",
        )
        self.assertFalse(requirements["torchvision"].installer_managed)
        for distribution, specifier in (
            ("omegaconf", "==2.3.1"),
            ("rotary-embedding-torch", "==0.9.1"),
            ("gguf", "==0.19.0"),
        ):
            self.assertIn(distribution, requirements)
            self.assertEqual(
                requirements[distribution].specifier,
                specifier,
            )
            self.assertTrue(requirements[distribution].installer_managed)

    def test_propainter_is_a_small_independent_pack_and_diffueraser_depends_on_it(self):
        pro_paths = {
            str(artifact.relative_path)
            for artifact in PROPAINTER_MODEL_PACK.artifacts
        }
        diff_paths = {
            str(artifact.relative_path)
            for artifact in DIFFUERASER_MODEL_PACK.artifacts
        }

        self.assertLess(PROPAINTER_MODEL_PACK.total_size, 256 * 1024**2)
        self.assertGreater(DIFFUERASER_MODEL_PACK.total_size, 8 * 1024**3)
        self.assertEqual(DIFFUERASER_MODEL_PACK.dependencies, ("propainter",))
        self.assertEqual(PROPAINTER_MODEL_PACK.dependencies, ())
        self.assertTrue(pro_paths.isdisjoint(diff_paths))
        self.assertTrue(any("runtime/" in path for path in pro_paths))
        self.assertTrue(any("propainter/" in path for path in pro_paths))
        self.assertFalse(any("propainter/" in path for path in diff_paths))
        self.assertTrue(PROPAINTER_MODEL_PACK.requires_noncommercial_acceptance)
        self.assertTrue(DIFFUERASER_MODEL_PACK.requires_noncommercial_acceptance)

    def test_optional_lock_helper_never_returns_torch_wheels(self):
        requirements = optional_installer_requirements(
            DIFFUERASER_MODEL_PACK
        )
        normalized_names = {
            requirement.split("=", 1)[0].lower()
            for requirement in requirements
        }

        self.assertNotIn("torch", normalized_names)
        self.assertNotIn("torchvision", normalized_names)
        self.assertIn("diffusers==0.39.0", requirements)
        self.assertIn("transformers==5.14.1", requirements)
        self.assertIn("accelerate==1.14.0", requirements)
        self.assertIn("peft==0.19.1", requirements)

    def test_noncommercial_acceptance_fails_before_network_or_filesystem_changes(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "propainter"
            with patch("sorawm.model_packs._download_verified") as download:
                with self.assertRaisesRegex(
                    ModelPackLicenseError,
                    "non-commercial",
                ):
                    install_model_pack(
                        PROPAINTER_MODEL_PACK,
                        root=root,
                        accept_noncommercial=False,
                    )

            download.assert_not_called()
            self.assertFalse(root.exists())

    def test_selecting_propainter_does_not_schedule_diffueraser_artifacts(self):
        scheduled = []
        with TemporaryDirectory() as temp_dir:
            with (
                patch("sorawm.model_packs._preflight_runtime_requirements"),
                patch("sorawm.model_packs._preflight_free_disk"),
                patch(
                    "sorawm.model_packs._download_verified",
                    side_effect=lambda artifact, destination, **kwargs: scheduled.append(
                        artifact.name
                    ),
                ),
                patch("sorawm.model_packs._write_verified_marker"),
            ):
                install_model_pack(
                    PROPAINTER_MODEL_PACK,
                    root=Path(temp_dir) / "propainter",
                    accept_noncommercial=True,
                )

        self.assertEqual(
            scheduled,
            [artifact.name for artifact in PROPAINTER_MODEL_PACK.artifacts],
        )
        self.assertFalse(
            set(scheduled)
            & {artifact.name for artifact in DIFFUERASER_MODEL_PACK.artifacts}
        )

    def test_selecting_diffueraser_schedules_propainter_dependency_first(self):
        scheduled = []
        with TemporaryDirectory() as temp_dir:
            with (
                patch("sorawm.model_packs._preflight_runtime_requirements"),
                patch("sorawm.model_packs._preflight_free_disk"),
                patch(
                    "sorawm.model_packs._download_verified",
                    side_effect=lambda artifact, destination, **kwargs: scheduled.append(
                        artifact.name
                    ),
                ),
                patch("sorawm.model_packs._write_verified_marker"),
            ):
                install_model_pack(
                    DIFFUERASER_MODEL_PACK,
                    root=Path(temp_dir) / "diffueraser",
                    accept_noncommercial=True,
                )

        pro_names = [
            artifact.name for artifact in PROPAINTER_MODEL_PACK.artifacts
        ]
        diff_names = [
            artifact.name for artifact in DIFFUERASER_MODEL_PACK.artifacts
        ]
        self.assertEqual(scheduled, pro_names + diff_names)

    def test_verified_marker_makes_a_small_pack_ready_without_rehash_on_status(self):
        pack, content = make_tiny_pack("tiny")
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / pack.name
            materialize_ready_pack(root, pack, content)

            with patch(
                "sorawm.model_packs._sha256",
                side_effect=AssertionError("status must trust verified stat data"),
            ):
                status = inspect_model_pack(pack, root=root)

        self.assertTrue(status.ready)
        self.assertTrue(status.marker_valid)

    def test_verified_marker_materializes_and_tracks_bundled_license_text(self):
        license_name = "ProPainter-S-Lab-1.0.txt"
        pack, content = make_tiny_pack(
            "licensed",
            license_files=(license_name,),
        )
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / pack.name
            materialize_ready_pack(root, pack, content)
            installed_license = root / "licenses" / license_name

            self.assertTrue(installed_license.is_file())
            self.assertIn("S-Lab License 1.0", installed_license.read_text())
            self.assertTrue(inspect_model_pack(pack, root=root).ready)

            installed_license.unlink()
            status = inspect_model_pack(pack, root=root)

        self.assertFalse(status.ready)
        self.assertIn(
            f"licenses/{license_name}",
            status.missing_artifacts,
        )

    def test_missing_dependency_blocks_an_otherwise_verified_pack(self):
        dependency, dependency_content = make_tiny_pack("dependency")
        pack, content = make_tiny_pack(
            "main",
            dependencies=(dependency.name,),
        )
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / pack.name
            dependency_root = root.parent / dependency.name
            materialize_ready_pack(root, pack, content)
            materialize_ready_pack(
                dependency_root,
                dependency,
                dependency_content,
            )

            with patch(
                "sorawm.model_packs.get_model_pack",
                return_value=dependency,
            ):
                self.assertTrue(inspect_model_pack(pack, root=root).ready)
                _marker_path(dependency_root, dependency).unlink()
                status = inspect_model_pack(pack, root=root)

        self.assertFalse(status.ready)
        self.assertEqual(
            status.missing_pack_dependencies,
            (dependency.display_name,),
        )

    def test_runtime_preflight_fails_before_disk_check_lock_or_download(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "propainter"
            with (
                patch(
                    "sorawm.model_packs.RuntimeRequirement.installed_version",
                    return_value=None,
                ),
                patch("sorawm.model_packs._preflight_free_disk") as disk_check,
                patch("sorawm.model_packs._download_verified") as download,
            ):
                with self.assertRaisesRegex(
                    ModelPackNotReadyError,
                    "download has not started",
                ):
                    install_model_pack(
                        PROPAINTER_MODEL_PACK,
                        root=root,
                        accept_noncommercial=True,
                    )

            disk_check.assert_not_called()
            download.assert_not_called()
            self.assertFalse(root.exists())

    def test_disk_preflight_fails_before_lock_or_download(self):
        pack, _ = make_tiny_pack("no-space")
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / pack.name
            with (
                patch(
                    "sorawm.model_packs.shutil.disk_usage",
                    return_value=SimpleNamespace(free=0),
                ),
                patch("sorawm.model_packs._download_verified") as download,
            ):
                with self.assertRaisesRegex(
                    ModelPackError,
                    "download has not started",
                ):
                    install_model_pack(pack, root=root)

            download.assert_not_called()
            self.assertFalse(root.exists())

    def test_application_local_install_lock_is_exclusive_and_recoverable(self):
        pack, _ = make_tiny_pack("locked")
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / pack.name
            with _installation_lock(root, pack):
                self.assertTrue((root / ".install.lock").is_file())
                with self.assertRaisesRegex(
                    ModelPackError,
                    "already running",
                ):
                    with _installation_lock(root, pack):
                        self.fail("a second installer acquired the same lock")

            self.assertFalse((root / ".install.lock").exists())
            with _installation_lock(root, pack):
                self.assertTrue((root / ".install.lock").is_file())

    def test_require_model_pack_explains_safe_cuda_setup(self):
        with TemporaryDirectory() as temp_dir:
            with self.assertRaises(ModelPackNotReadyError) as raised:
                require_model_pack(
                    DIFFUERASER_MODEL_PACK,
                    root=Path(temp_dir) / "diffueraser",
                )

        message = str(raised.exception)
        self.assertIn("--accept-noncommercial", message)
        self.assertIn("pinned runtime and model-pack installer", message)
        self.assertIn("CUDA 13.2/RTX 50", message)


if __name__ == "__main__":
    unittest.main()
