# ruff: noqa: SIM117

import hashlib
import os
import re
import subprocess
import threading
import unittest
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from framemend.model_packs import (
    DIFFUERASER_MODEL_PACK,
    PROPAINTER_MODEL_PACK,
    ModelArtifact,
    ModelPack,
    ModelPackCancelled,
    ModelPackError,
    ModelPackLicenseError,
    ModelPackNotReadyError,
    ModelPackUnresolvedLicenseError,
    _artifact_path,
    _download_verified,
    _installation_lock,
    _marker_path,
    _sha256,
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
    unresolved: bool = False,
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
            requires_unresolved_license_acceptance=unresolved,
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
    unresolved_accepted: bool = False,
) -> None:
    root.mkdir(parents=True, exist_ok=True)
    destination = _artifact_path(root, pack.artifacts[0])
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(content)
    _write_verified_marker(
        root,
        pack,
        noncommercial_accepted=accepted,
        unresolved_licenses_accepted=unresolved_accepted,
    )


class ModelPackTests(unittest.TestCase):
    def test_reparse_model_pack_root_is_refused_without_external_write(self):
        pack, _ = make_tiny_pack("linked")
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            root = temp / "models" / "optional" / pack.name
            root.parent.mkdir(parents=True)
            external = temp / "external-models"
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
                    "FM_TEST_LINK": str(root),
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
                with self.assertRaisesRegex(ModelPackError, "reparse point"):
                    inspect_model_pack(pack, root=root)
                self.assertEqual(sentinel.read_bytes(), b"must-not-be-touched")
            finally:
                root.rmdir()

    def test_pre_cancelled_install_stops_before_setup_or_network(self):
        pack, _ = make_tiny_pack("cancelled")
        cancel = threading.Event()
        cancel.set()
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / pack.name
            with (
                patch(
                    "framemend.model_packs._preflight_runtime_requirements"
                ) as runtime_preflight,
                patch(
                    "framemend.model_packs._preflight_free_disk"
                ) as disk_preflight,
                patch("framemend.model_packs.requests.get") as request,
            ):
                with self.assertRaises(ModelPackCancelled):
                    install_model_pack(
                        pack,
                        root=root,
                        cancel_event=cancel,
                    )

            runtime_preflight.assert_not_called()
            disk_preflight.assert_not_called()
            request.assert_not_called()
            self.assertFalse(root.exists())

    def test_cancellation_between_artifacts_releases_install_lock(self):
        first_content = b"first-model"
        second_content = b"second-model"
        artifacts = tuple(
            ModelArtifact(
                name=f"{name} test model",
                relative_path=PurePosixPath(f"weights/{name}.bin"),
                url=f"https://example.invalid/{name}.bin",
                size=len(content),
                sha256=hashlib.sha256(content).hexdigest(),
                license_id="test-only",
                source_url="https://example.invalid/source",
            )
            for name, content in (
                ("first", first_content),
                ("second", second_content),
            )
        )
        pack = ModelPack(
            name="two-artifacts",
            schema=1,
            display_name="Two Artifacts",
            artifacts=artifacts,
            requirements=(),
            dependencies=(),
            requires_noncommercial_acceptance=False,
            license_notice="Test terms.",
        )
        cancel = threading.Event()

        def download_once(artifact, destination, **kwargs):
            del artifact, destination
            self.assertIs(kwargs["cancel_event"], cancel)
            cancel.set()

        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / pack.name
            with (
                patch("framemend.model_packs._preflight_free_disk"),
                patch(
                    "framemend.model_packs._download_verified",
                    side_effect=download_once,
                ) as download,
                patch(
                    "framemend.model_packs._write_verified_marker"
                ) as marker,
            ):
                with self.assertRaises(ModelPackCancelled):
                    install_model_pack(
                        pack,
                        root=root,
                        cancel_event=cancel,
                    )

            download.assert_called_once()
            marker.assert_not_called()
            self.assertFalse((root / ".framemend-install.lock").exists())

    def test_download_cancellation_preserves_resumable_partial(self):
        content = b"first-second"
        artifact = ModelArtifact(
            name="resumable test model",
            relative_path=PurePosixPath("weights/model.bin"),
            url="https://example.invalid/model.bin",
            size=len(content),
            sha256=hashlib.sha256(content).hexdigest(),
            license_id="test-only",
            source_url="https://example.invalid/source",
        )
        cancel = threading.Event()

        class FakeResponse:
            status_code = 200

            def __init__(self):
                self.closed = False

            def iter_content(self, *, chunk_size):
                self.assert_chunk_size = chunk_size
                yield b"first"
                cancel.set()
                yield b"-second"

            def raise_for_status(self):
                return None

            def close(self):
                self.closed = True

        response = FakeResponse()
        with TemporaryDirectory() as temp_dir:
            destination = Path(temp_dir) / "weights" / "model.bin"
            with patch(
                "framemend.model_packs.requests.get",
                return_value=response,
            ):
                with self.assertRaises(ModelPackCancelled):
                    _download_verified(
                        artifact,
                        destination,
                        cancel_event=cancel,
                    )

            partial = destination.with_name(destination.name + ".part")
            self.assertEqual(partial.read_bytes(), b"first")
            self.assertFalse(destination.exists())
            self.assertTrue(response.closed)

    def test_sha256_checks_cancellation_between_large_chunks(self):
        class CancelDuringHash:
            def __init__(self):
                self.checks = 0

            def is_set(self):
                self.checks += 1
                return self.checks >= 3

        with TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "large.bin"
            path.write_bytes(b"x" * (8 * 1024 * 1024 + 1))

            with self.assertRaises(ModelPackCancelled):
                _sha256(path, cancel_event=CancelDuringHash())

            self.assertTrue(path.is_file())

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
        self.assertTrue(
            PROPAINTER_MODEL_PACK.requires_unresolved_license_acceptance
        )
        self.assertTrue(DIFFUERASER_MODEL_PACK.requires_noncommercial_acceptance)
        self.assertTrue(
            DIFFUERASER_MODEL_PACK.requires_unresolved_license_acceptance
        )
        pcm_artifact = next(
            artifact
            for artifact in DIFFUERASER_MODEL_PACK.artifacts
            if "PCM" in artifact.name
        )
        self.assertEqual(
            pcm_artifact.license_id,
            "LicenseRef-PCM-Weights-Unresolved",
        )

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
        self.assertIn("diffusers==0.40.0", requirements)
        self.assertIn("transformers==5.14.1", requirements)
        self.assertIn("accelerate==1.14.0", requirements)
        self.assertIn("peft==0.19.1", requirements)

    def test_model_pack_runtime_pins_match_portable_release_lock(self):
        lock_path = (
            Path(__file__).resolve().parents[1]
            / "requirements-portable-windows.txt"
        )
        locked_versions: dict[str, str] = {}
        pattern = re.compile(r"^([A-Za-z0-9_.-]+)==([^\\\s]+)")

        for line in lock_path.read_text(encoding="utf-8").splitlines():
            match = pattern.match(line)
            if match is None:
                continue
            name = re.sub(r"[-_.]+", "-", match.group(1)).lower()
            locked_versions[name] = match.group(2)

        missing: list[str] = []
        for pack in (PROPAINTER_MODEL_PACK, DIFFUERASER_MODEL_PACK):
            for requirement in pack.requirements:
                name = re.sub(
                    r"[-_.]+",
                    "-",
                    requirement.distribution,
                ).lower()
                locked = locked_versions.get(name)
                if locked is None:
                    missing.append(f"{pack.name}:{requirement.distribution}")
                    continue
                with self.subTest(pack=pack.name, distribution=name):
                    self.assertEqual(requirement.specifier, f"=={locked}")

        self.assertEqual(
            missing,
            [],
            "Every optional model-pack runtime dependency must be centrally "
            "pinned by the portable release lock.",
        )

    def test_noncommercial_acceptance_fails_before_network_or_filesystem_changes(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "propainter"
            with patch("framemend.model_packs._download_verified") as download:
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

    def test_unresolved_acceptance_fails_before_network_or_filesystem_changes(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / "diffueraser"
            with patch("framemend.model_packs._download_verified") as download:
                with self.assertRaisesRegex(
                    ModelPackUnresolvedLicenseError,
                    "Acknowledgment is not a license grant",
                ):
                    install_model_pack(
                        DIFFUERASER_MODEL_PACK,
                        root=root,
                        accept_noncommercial=True,
                        accept_unresolved_licenses=False,
                    )

            download.assert_not_called()
            self.assertFalse(root.exists())

    def test_selecting_propainter_does_not_schedule_diffueraser_artifacts(self):
        scheduled = []
        with TemporaryDirectory() as temp_dir:
            with (
                patch("framemend.model_packs._preflight_runtime_requirements"),
                patch("framemend.model_packs._preflight_free_disk"),
                patch(
                    "framemend.model_packs._download_verified",
                    side_effect=lambda artifact, destination, **kwargs: scheduled.append(
                        artifact.name
                    ),
                ),
                patch("framemend.model_packs._write_verified_marker"),
            ):
                install_model_pack(
                    PROPAINTER_MODEL_PACK,
                    root=Path(temp_dir) / "propainter",
                    accept_noncommercial=True,
                    accept_unresolved_licenses=True,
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
                patch("framemend.model_packs._preflight_runtime_requirements"),
                patch("framemend.model_packs._preflight_free_disk"),
                patch(
                    "framemend.model_packs._download_verified",
                    side_effect=lambda artifact, destination, **kwargs: scheduled.append(
                        artifact.name
                    ),
                ),
                patch("framemend.model_packs._write_verified_marker"),
            ):
                install_model_pack(
                    DIFFUERASER_MODEL_PACK,
                    root=Path(temp_dir) / "diffueraser",
                    accept_noncommercial=True,
                    accept_unresolved_licenses=True,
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
                "framemend.model_packs._sha256",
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
                "framemend.model_packs.get_model_pack",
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
                    "framemend.model_packs.RuntimeRequirement.installed_version",
                    return_value=None,
                ),
                patch("framemend.model_packs._preflight_free_disk") as disk_check,
                patch("framemend.model_packs._download_verified") as download,
            ):
                with self.assertRaisesRegex(
                    ModelPackNotReadyError,
                    "download has not started",
                ):
                    install_model_pack(
                        PROPAINTER_MODEL_PACK,
                        root=root,
                        accept_noncommercial=True,
                        accept_unresolved_licenses=True,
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
                    "framemend.model_packs.shutil.disk_usage",
                    return_value=SimpleNamespace(free=0),
                ),
                patch("framemend.model_packs._download_verified") as download,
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
                self.assertTrue(
                    (root / ".framemend-install.lock").is_file()
                )
                with self.assertRaisesRegex(
                    ModelPackError,
                    "already running",
                ):
                    with _installation_lock(root, pack):
                        self.fail("a second installer acquired the same lock")

            self.assertFalse((root / ".framemend-install.lock").exists())
            with _installation_lock(root, pack):
                self.assertTrue(
                    (root / ".framemend-install.lock").is_file()
                )

    def test_require_model_pack_explains_safe_cuda_setup(self):
        with TemporaryDirectory() as temp_dir:
            with self.assertRaises(ModelPackNotReadyError) as raised:
                require_model_pack(
                    DIFFUERASER_MODEL_PACK,
                    root=Path(temp_dir) / "diffueraser",
                )

        message = str(raised.exception)
        self.assertIn("--accept-noncommercial", message)
        self.assertIn("--accept-unresolved-licenses", message)
        self.assertIn("pinned runtime and model-pack installer", message)
        self.assertIn("CUDA 13.0/RTX 50", message)

    def test_unresolved_marker_gate_is_persisted_and_enforced(self):
        pack, content = make_tiny_pack("unresolved", unresolved=True)
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir) / pack.name
            materialize_ready_pack(root, pack, content)
            status = inspect_model_pack(pack, root=root)
            self.assertFalse(status.ready)
            self.assertFalse(status.unresolved_licenses_accepted)

            _write_verified_marker(
                root,
                pack,
                noncommercial_accepted=False,
                unresolved_licenses_accepted=True,
            )
            status = inspect_model_pack(pack, root=root)

        self.assertTrue(status.ready)
        self.assertTrue(status.unresolved_licenses_accepted)


if __name__ == "__main__":
    unittest.main()
