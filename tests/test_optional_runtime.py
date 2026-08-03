import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from framemend.cleaner import optional_runtime


class OptionalRuntimeExtractionTests(unittest.TestCase):
    @staticmethod
    def _write_archive(
        path: Path,
        *,
        omitted: str | None = None,
        unsafe_name: str | None = None,
    ) -> None:
        root = optional_runtime._ARCHIVE_ROOT
        with ZipFile(path, "w") as archive:
            for relative_name in sorted(
                optional_runtime._RUNTIME_SOURCE_ALLOWLIST
            ):
                if relative_name == omitted:
                    continue
                archive.writestr(
                    f"{root}/{relative_name}",
                    f"fixture:{relative_name}\n".encode(),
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

            source_root = optional_runtime._safe_extract_runtime(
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
            source_root = optional_runtime._safe_extract_runtime(
                archive,
                destination,
            )
            self.assertEqual(
                optional_runtime._safe_extract_runtime(archive, destination),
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
                optional_runtime._safe_extract_runtime(archive, destination)

    def test_interim_manifest_is_revalidated_and_renamed_without_extraction(
        self,
    ):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / "runtime"
            self._write_archive(archive)
            source_root = optional_runtime._safe_extract_runtime(
                archive,
                destination,
            )
            current_marker = (
                destination / optional_runtime._RUNTIME_SOURCE_MANIFEST
            )
            interim_marker = destination / ".source-manifest.json"
            current_marker.replace(interim_marker)
            archive.unlink()

            reused = optional_runtime._safe_extract_runtime(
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
                optional_runtime._safe_extract_runtime(archive, destination)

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
                optional_runtime._safe_extract_runtime(archive, destination)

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

            source_root = optional_runtime._safe_extract_runtime(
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
