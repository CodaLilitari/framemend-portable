import hashlib
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from framemend.cleaner import optional_runtime


class OptionalRuntimeExtractionTests(unittest.TestCase):
    @staticmethod
    def _extract_runtime(archive: Path, destination: Path) -> Path:
        return optional_runtime._safe_extract_runtime(
            archive,
            destination,
            expected_archive_size=archive.stat().st_size,
            expected_archive_sha256=hashlib.sha256(
                archive.read_bytes()
            ).hexdigest(),
        )

    @staticmethod
    def _write_archive(
        path: Path,
        *,
        omitted: str | None = None,
        unsafe_name: str | None = None,
        overrides: dict[str, bytes] | None = None,
    ) -> None:
        root = optional_runtime._ARCHIVE_ROOT
        overrides = overrides or {}
        with ZipFile(path, "w") as archive:
            for relative_name in sorted(
                optional_runtime._RUNTIME_SOURCE_ALLOWLIST
            ):
                if relative_name == omitted:
                    continue
                archive.writestr(
                    f"{root}/{relative_name}",
                    overrides.get(
                        relative_name,
                        f"fixture:{relative_name}\n".encode(),
                    ),
                )
            archive.writestr(
                f"{root}/nodes.py",
                b"must not be redistributed by the allowlisted extractor\n",
            )
            archive.writestr(
                f"{root}/examples/demo.mp4",
                b"unused demo media",
            )
            if unsafe_name is not None:
                archive.writestr(unsafe_name, b"unsafe")

    def test_extracts_only_the_exact_inference_allowlist(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / "runtime"
            self._write_archive(archive)

            source_root = self._extract_runtime(
                archive,
                destination,
            )
            extracted = {
                path.relative_to(source_root).as_posix()
                for path in source_root.rglob("*")
                if path.is_file()
            }
            manifest = json.loads(
                (
                    destination
                    / optional_runtime._RUNTIME_SOURCE_MANIFEST
                ).read_text(
                    encoding="utf-8"
                )
            )

        self.assertEqual(
            extracted,
            set(optional_runtime._RUNTIME_SOURCE_ALLOWLIST),
        )
        self.assertNotIn("nodes.py", extracted)
        self.assertNotIn("examples/demo.mp4", extracted)
        self.assertEqual(manifest["schema"], 2)
        self.assertEqual(
            set(manifest["files"]),
            set(optional_runtime._RUNTIME_SOURCE_ALLOWLIST),
        )

    def test_verified_allowlist_is_reused_but_tampering_is_rejected(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / "runtime"
            self._write_archive(archive)
            source_root = self._extract_runtime(
                archive,
                destination,
            )
            self.assertEqual(
                self._extract_runtime(archive, destination),
                source_root,
            )
            (source_root / "libs" / "diffueraser.py").write_text(
                "tampered",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(
                optional_runtime.OptionalRuntimeLoadError,
                "stale",
            ):
                self._extract_runtime(archive, destination)

    def test_verified_fp16_overlay_is_reused_but_tampering_is_rejected(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / "runtime"
            original = "AUDITED_ORIGINAL_LOADER"
            replacement = "FRAMEMEND_FP16_LOADER"
            self._write_archive(
                archive,
                overrides={
                    "libs/diffueraser.py": (
                        f"before\n{original}\nafter\n".encode()
                    ),
                },
            )

            with patch.object(
                optional_runtime,
                "_FP16_OVERLAY_REPLACEMENTS",
                ((original, replacement),),
            ):
                source_root = self._extract_runtime(
                    archive,
                    destination,
                )
                optional_runtime._apply_diffueraser_fp16_overlay(source_root)

                self.assertEqual(
                    self._extract_runtime(
                        archive,
                        destination,
                    ),
                    source_root,
                )

                loader = source_root / "libs" / "diffueraser.py"
                loader.write_bytes(
                    loader.read_bytes().replace(b"\n", b"\r\n")
                )
                self.assertEqual(
                    self._extract_runtime(
                        archive,
                        destination,
                    ),
                    source_root,
                )
                loader.write_text(
                    loader.read_text(encoding="utf-8") + "tampered\n",
                    encoding="utf-8",
                )
                with self.assertRaisesRegex(
                    optional_runtime.OptionalRuntimeLoadError,
                    "stale",
                ):
                    self._extract_runtime(
                        archive,
                        destination,
                    )

    def test_forged_extraction_manifest_cannot_authorize_tampering(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / "runtime"
            original = "AUDITED_ORIGINAL_LOADER"
            replacement = "FRAMEMEND_FP16_LOADER"
            self._write_archive(
                archive,
                overrides={
                    "libs/diffueraser.py": (
                        f"before\n{original}\nafter\n".encode()
                    ),
                },
            )

            with patch.object(
                optional_runtime,
                "_FP16_OVERLAY_REPLACEMENTS",
                ((original, replacement),),
            ):
                source_root = self._extract_runtime(
                    archive,
                    destination,
                )
                optional_runtime._apply_diffueraser_fp16_overlay(source_root)
                loader = source_root / "libs" / "diffueraser.py"
                tampered = (
                    loader.read_text(encoding="utf-8")
                    + "# injected code\n"
                )
                loader.write_text(tampered, encoding="utf-8")

                manifest_path = (
                    destination
                    / optional_runtime._RUNTIME_SOURCE_MANIFEST
                )
                manifest = json.loads(
                    manifest_path.read_text(encoding="utf-8")
                )
                reconstructed = tampered.replace(
                    replacement,
                    original,
                    1,
                )
                manifest["files"]["libs/diffueraser.py"] = hashlib.sha256(
                    reconstructed.encode("utf-8")
                ).hexdigest()
                manifest_path.write_text(
                    json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8",
                )

                with self.assertRaisesRegex(
                    optional_runtime.OptionalRuntimeLoadError,
                    "stale",
                ):
                    self._extract_runtime(
                        archive,
                        destination,
                    )

    def test_runtime_archive_must_match_its_expected_hash(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / "runtime"
            self._write_archive(archive)
            expected_size = archive.stat().st_size
            expected_hash = hashlib.sha256(archive.read_bytes()).hexdigest()
            tampered = bytearray(archive.read_bytes())
            tampered[-1] ^= 1
            archive.write_bytes(tampered)

            with self.assertRaisesRegex(
                optional_runtime.OptionalRuntimeLoadError,
                "failed verification",
            ):
                optional_runtime._safe_extract_runtime(
                    archive,
                    destination,
                    expected_archive_size=expected_size,
                    expected_archive_sha256=expected_hash,
                )

    def test_fp16_overlay_without_exact_marker_is_rejected(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / "runtime"
            original = "AUDITED_ORIGINAL_LOADER"
            replacement = "FRAMEMEND_FP16_LOADER"
            self._write_archive(
                archive,
                overrides={
                    "libs/diffueraser.py": (
                        f"before\n{original}\nafter\n".encode()
                    ),
                },
            )

            with patch.object(
                optional_runtime,
                "_FP16_OVERLAY_REPLACEMENTS",
                ((original, replacement),),
            ):
                source_root = self._extract_runtime(
                    archive,
                    destination,
                )
                optional_runtime._apply_diffueraser_fp16_overlay(source_root)
                (source_root / optional_runtime._FP16_OVERLAY_MARKER).unlink()

                with self.assertRaisesRegex(
                    optional_runtime.OptionalRuntimeLoadError,
                    "stale",
                ):
                    self._extract_runtime(
                        archive,
                        destination,
                    )

    def test_interim_manifest_is_revalidated_and_renamed_without_extraction(
        self,
    ):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / "runtime"
            self._write_archive(archive)
            source_root = self._extract_runtime(
                archive,
                destination,
            )
            current_marker = (
                destination / optional_runtime._RUNTIME_SOURCE_MANIFEST
            )
            interim_marker = destination / ".source-manifest.json"
            current_marker.replace(interim_marker)
            reused = self._extract_runtime(
                archive,
                destination,
            )

            self.assertEqual(reused, source_root)
            self.assertTrue(current_marker.is_file())
            self.assertFalse(interim_marker.exists())

    def test_missing_allowlisted_file_is_rejected_atomically(self):
        missing = "libs/diffueraser.py"
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / "runtime"
            self._write_archive(archive, omitted=missing)

            with self.assertRaisesRegex(
                optional_runtime.OptionalRuntimeLoadError,
                "missing audited files",
            ):
                self._extract_runtime(archive, destination)

            self.assertFalse(destination.exists())
            self.assertFalse(
                destination.with_name(
                    f".framemend-{destination.name}.installing"
                ).exists()
            )

    def test_unsafe_archive_member_is_rejected_even_when_not_allowlisted(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / "runtime"
            self._write_archive(
                archive,
                unsafe_name=f"{optional_runtime._ARCHIVE_ROOT}/../escape.py",
            )

            with self.assertRaisesRegex(
                optional_runtime.OptionalRuntimeLoadError,
                "Unsafe path",
            ):
                self._extract_runtime(archive, destination)

            self.assertFalse(destination.exists())

    def test_exact_rc8_marker_migrates_without_preserving_demo_files(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / "runtime"
            destination.mkdir()
            (destination / ".source-commit").write_text(
                optional_runtime._SOURCE_COMMIT + "\n",
                encoding="ascii",
            )
            (destination / "legacy-demo.mp4").write_bytes(b"old demo")
            self._write_archive(archive)

            source_root = self._extract_runtime(
                archive,
                destination,
            )

            self.assertTrue(
                (source_root / "propainter" / "inference.py").is_file()
            )
            self.assertFalse((destination / "legacy-demo.mp4").exists())
            self.assertTrue(
                (
                    destination
                    / optional_runtime._RUNTIME_SOURCE_MANIFEST
                ).is_file()
            )


if __name__ == "__main__":
    unittest.main()
