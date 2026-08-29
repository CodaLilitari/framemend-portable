import hashlib
import json
import unittest
import warnings
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from framemend.cleaner import optional_runtime


class OptionalRuntimeImageConversionTests(unittest.TestCase):
    def test_pillow_conversion_preserves_modes_pixels_without_deprecations(self):
        np = optional_runtime.np
        frame_bgr = np.array(
            [
                [[1, 2, 3], [4, 5, 6]],
                [[7, 8, 9], [10, 11, 12]],
            ],
            dtype=np.uint8,
        )
        mask = np.array([[0, 127], [128, 255]], dtype=np.uint8)

        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            frame = optional_runtime._bgr_frames_to_pil([frame_bgr])[0]
            mask_image = optional_runtime._masks_to_pil([mask])[0]

        self.assertEqual(frame.mode, "RGB")
        self.assertEqual(mask_image.mode, "L")
        np.testing.assert_array_equal(
            np.asarray(frame),
            frame_bgr[:, :, ::-1],
        )
        np.testing.assert_array_equal(
            np.asarray(mask_image),
            np.array([[0, 0], [255, 255]], dtype=np.uint8),
        )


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
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
            self._write_archive(archive)

            source_root = self._extract_runtime(
                archive,
                destination,
            )
            extracted = {
                path.relative_to(source_root).as_posix()
                for path in source_root.rglob("*")
                if path.is_file()
                and path.name
                not in {
                    optional_runtime._RUNTIME_SOURCE_MANIFEST,
                    optional_runtime._LEGACY_RUNTIME_SOURCE_MANIFEST,
                    optional_runtime._INTERIM_SOURCE_MANIFEST,
                }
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
        self.assertEqual(
            manifest["schema"],
            optional_runtime._RUNTIME_LAYOUT_SCHEMA,
        )
        self.assertEqual(
            set(manifest["files"]),
            set(optional_runtime._RUNTIME_SOURCE_ALLOWLIST),
        )

    def test_verified_allowlist_is_reused_and_tampering_is_migrated(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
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

            migrated = self._extract_runtime(archive, destination)

            self.assertEqual(migrated, source_root)
            self.assertEqual(
                (migrated / "libs" / "diffueraser.py").read_bytes(),
                b"fixture:libs/diffueraser.py\n",
            )
            self.assertFalse(
                any(temp.glob(f"{optional_runtime._RUNTIME_INSTALL_PREFIX}*"))
            )
            self.assertFalse(
                any(temp.glob(f"{optional_runtime._RUNTIME_BACKUP_PREFIX}*"))
            )

    def test_verified_fp16_overlay_is_reused_and_tampering_is_migrated(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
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
                migrated = self._extract_runtime(archive, destination)
                self.assertEqual(migrated, source_root)
                self.assertEqual(
                    (migrated / "libs" / "diffueraser.py").read_text(
                        encoding="utf-8"
                    ),
                    f"before\n{original}\nafter\n",
                )

    def test_forged_extraction_manifest_cannot_authorize_tampering(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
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

                migrated = self._extract_runtime(archive, destination)
                self.assertEqual(migrated, source_root)
                self.assertEqual(
                    (migrated / "libs" / "diffueraser.py").read_text(
                        encoding="utf-8"
                    ),
                    f"before\n{original}\nafter\n",
                )

    def test_runtime_archive_must_match_its_expected_hash(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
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

    def test_fp16_overlay_without_exact_marker_is_migrated(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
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

                migrated = self._extract_runtime(archive, destination)
                self.assertEqual(migrated, source_root)
                self.assertEqual(
                    (migrated / "libs" / "diffueraser.py").read_text(
                        encoding="utf-8"
                    ),
                    f"before\n{original}\nafter\n",
                )

    def test_interim_manifest_is_revalidated_and_renamed_without_extraction(
        self,
    ):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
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
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
            self._write_archive(archive, omitted=missing)

            with self.assertRaisesRegex(
                optional_runtime.OptionalRuntimeLoadError,
                "missing audited files",
            ):
                self._extract_runtime(archive, destination)

            self.assertFalse(destination.exists())
            self.assertFalse(
                any(temp.glob(f"{optional_runtime._RUNTIME_INSTALL_PREFIX}*"))
            )

    def test_failed_rebuild_preserves_the_stale_app_owned_runtime(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
            self._write_archive(archive)
            source_root = self._extract_runtime(archive, destination)
            loader = source_root / "libs" / "diffueraser.py"
            loader.write_bytes(b"preserve-this-stale-runtime")
            self._write_archive(archive, omitted="libs/diffueraser.py")

            with self.assertRaisesRegex(
                optional_runtime.OptionalRuntimeLoadError,
                "missing audited files",
            ):
                self._extract_runtime(archive, destination)

            self.assertEqual(loader.read_bytes(), b"preserve-this-stale-runtime")
            self.assertFalse(
                any(temp.glob(f"{optional_runtime._RUNTIME_BACKUP_PREFIX}*"))
            )
            self.assertFalse(
                any(temp.glob(f"{optional_runtime._RUNTIME_INSTALL_PREFIX}*"))
            )

    def test_promotion_failure_rolls_back_the_previous_runtime(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
            self._write_archive(archive)
            source_root = self._extract_runtime(archive, destination)
            loader = source_root / "libs" / "diffueraser.py"
            loader.write_bytes(b"old-runtime-must-return")
            real_replace = optional_runtime.os.replace

            def fail_promotion(source, target):
                source_path = Path(source)
                if (
                    source_path.name.startswith(
                        optional_runtime._RUNTIME_INSTALL_PREFIX
                    )
                    and Path(target) == destination
                ):
                    raise OSError("simulated promotion failure")
                return real_replace(source, target)

            with (
                patch.object(optional_runtime.os, "replace", fail_promotion),
                self.assertRaisesRegex(
                    optional_runtime.OptionalRuntimeLoadError,
                    "previous extraction was restored",
                ),
            ):
                self._extract_runtime(archive, destination)

            self.assertEqual(loader.read_bytes(), b"old-runtime-must-return")
            self.assertFalse(
                any(temp.glob(f"{optional_runtime._RUNTIME_BACKUP_PREFIX}*"))
            )
            self.assertFalse(
                any(temp.glob(f"{optional_runtime._RUNTIME_INSTALL_PREFIX}*"))
            )

    def test_unrecognized_foreign_tree_is_never_replaced(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
            self._write_archive(archive)
            destination.mkdir()
            sentinel = destination / "user-file.txt"
            sentinel.write_bytes(b"foreign")

            with self.assertRaisesRegex(
                optional_runtime.OptionalRuntimeLoadError,
                "unrecognized optional runtime tree",
            ):
                self._extract_runtime(archive, destination)

            self.assertEqual(sentinel.read_bytes(), b"foreign")

    def test_corrupt_marker_cannot_authorize_recursive_replacement(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
            self._write_archive(archive)
            destination.mkdir()
            sentinel = destination / "user-file.txt"
            sentinel.write_bytes(b"preserve-corrupt-marker-tree")
            (
                destination / optional_runtime._RUNTIME_SOURCE_MANIFEST
            ).write_text("{definitely not json", encoding="utf-8")

            with self.assertRaisesRegex(
                optional_runtime.OptionalRuntimeLoadError,
                "unrecognized optional runtime tree",
            ):
                self._extract_runtime(archive, destination)

            self.assertEqual(
                sentinel.read_bytes(), b"preserve-corrupt-marker-tree"
            )

    def test_forged_marker_without_app_source_tree_cannot_authorize_replacement(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
            self._write_archive(archive)
            destination.mkdir()
            sentinel = destination / "user-file.txt"
            sentinel.write_bytes(b"preserve-foreign-tree")
            forged = {
                "schema": optional_runtime._RUNTIME_LAYOUT_SCHEMA,
                "source_commit": optional_runtime._SOURCE_COMMIT,
                "allowlist_sha256": optional_runtime._runtime_allowlist_digest(),
                "files": {
                    name: "0" * 64
                    for name in optional_runtime._RUNTIME_SOURCE_ALLOWLIST
                },
            }
            (destination / optional_runtime._RUNTIME_SOURCE_MANIFEST).write_text(
                json.dumps(forged),
                encoding="utf-8",
            )

            with self.assertRaisesRegex(
                optional_runtime.OptionalRuntimeLoadError,
                "unrecognized optional runtime tree",
            ):
                self._extract_runtime(archive, destination)

            self.assertEqual(sentinel.read_bytes(), b"preserve-foreign-tree")

    def test_foreign_target_name_is_refused(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / "not-framemend-owned"
            self._write_archive(archive)

            with self.assertRaisesRegex(
                optional_runtime.OptionalRuntimeLoadError,
                "foreign optional runtime target",
            ):
                self._extract_runtime(archive, destination)

            self.assertFalse(destination.exists())

    def test_reparse_archive_is_refused_before_extraction(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
            self._write_archive(archive)
            real_reparse_check = optional_runtime._is_reparse_path

            def mark_archive_reparse(path):
                return Path(path) == archive or real_reparse_check(Path(path))

            with (
                patch.object(
                    optional_runtime,
                    "_is_reparse_path",
                    mark_archive_reparse,
                ),
                self.assertRaisesRegex(
                    optional_runtime.OptionalRuntimeLoadError,
                    "unsafe optional runtime archive",
                ),
            ):
                self._extract_runtime(archive, destination)

            self.assertFalse(destination.exists())

    def test_linked_destination_is_refused(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
            foreign = temp / "foreign"
            foreign.mkdir()
            self._write_archive(archive)
            try:
                destination.symlink_to(foreign, target_is_directory=True)
            except OSError as exc:
                self.skipTest(f"directory symlinks unavailable: {exc}")

            with self.assertRaisesRegex(
                optional_runtime.OptionalRuntimeLoadError,
                "unsafe optional runtime target",
            ):
                self._extract_runtime(archive, destination)

    def test_unsafe_archive_member_is_rejected_even_when_not_allowlisted(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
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
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
            destination.mkdir()
            self._write_archive(archive)
            with ZipFile(archive) as source:
                source.extractall(destination)
            (destination / ".source-commit").write_text(
                optional_runtime._SOURCE_COMMIT + "\n",
                encoding="ascii",
            )
            (destination / "legacy-demo.mp4").write_bytes(b"old demo")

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
            self.assertFalse(
                (destination / optional_runtime._ARCHIVE_ROOT).exists()
            )

    def test_runtime_root_retires_verified_legacy_layout_after_flat_install(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            runtime_root = root / "runtime"
            current = runtime_root / optional_runtime._EXTRACTION_DIRECTORY
            current.mkdir(parents=True)
            legacy = (
                runtime_root / optional_runtime._LEGACY_EXTRACTION_DIRECTORY
            )
            legacy_source = legacy / optional_runtime._ARCHIVE_ROOT
            for relative_name in optional_runtime._RUNTIME_SOURCE_ALLOWLIST:
                path = legacy_source.joinpath(*relative_name.split("/"))
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(f"fixture:{relative_name}\n".encode())
            (legacy / ".source-commit").write_text(
                optional_runtime._SOURCE_COMMIT + "\n",
                encoding="ascii",
            )

            with patch.object(
                optional_runtime,
                "_safe_extract_runtime",
                return_value=current,
            ):
                result = optional_runtime._runtime_source_root(root)

            self.assertEqual(result, current)
            self.assertFalse(legacy.exists())

    def test_runtime_root_retires_exact_rc13_schema2_legacy_layout(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            runtime_root = root / "runtime"
            current = runtime_root / optional_runtime._EXTRACTION_DIRECTORY
            legacy = (
                runtime_root / optional_runtime._LEGACY_EXTRACTION_DIRECTORY
            )
            legacy_source = legacy / optional_runtime._ARCHIVE_ROOT
            file_hashes = {}
            for relative_name in optional_runtime._RUNTIME_SOURCE_ALLOWLIST:
                contents = f"fixture:{relative_name}\n".encode()
                path = legacy_source.joinpath(*relative_name.split("/"))
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(contents)
                file_hashes[relative_name] = hashlib.sha256(contents).hexdigest()
            (
                legacy / optional_runtime._LEGACY_RUNTIME_SOURCE_MANIFEST
            ).write_text(
                json.dumps(
                    {
                        "schema": optional_runtime._LEGACY_RUNTIME_LAYOUT_SCHEMA,
                        "source_commit": optional_runtime._SOURCE_COMMIT,
                        "allowlist_sha256": (
                            optional_runtime._runtime_allowlist_digest()
                        ),
                        "files": file_hashes,
                    },
                    sort_keys=True,
                )
                + "\n",
                encoding="utf-8",
            )

            def install_flat_source(archive, destination, **kwargs):
                del archive, kwargs
                self.assertTrue(legacy.is_dir())
                self.assertEqual(destination, current)
                destination.mkdir(parents=True)
                (destination / "flat-install-complete").write_bytes(b"ready")
                return destination

            with patch.object(
                optional_runtime,
                "_safe_extract_runtime",
                side_effect=install_flat_source,
            ):
                result = optional_runtime._runtime_source_root(root)

            self.assertEqual(result, current)
            self.assertTrue((current / "flat-install-complete").is_file())
            self.assertFalse(legacy.exists())

    def test_runtime_root_preserves_unrecognized_legacy_sibling(self):
        with TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            runtime_root = root / "runtime"
            current = runtime_root / optional_runtime._EXTRACTION_DIRECTORY
            current.mkdir(parents=True)
            legacy = (
                runtime_root / optional_runtime._LEGACY_EXTRACTION_DIRECTORY
            )
            legacy.mkdir()
            sentinel = legacy / "user-file.txt"
            sentinel.write_bytes(b"foreign")

            with patch.object(
                optional_runtime,
                "_safe_extract_runtime",
                return_value=current,
            ):
                result = optional_runtime._runtime_source_root(root)

            self.assertEqual(result, current)
            self.assertTrue(legacy.is_dir())
            self.assertEqual(sentinel.read_bytes(), b"foreign")

    def test_legacy_commit_marker_without_source_tree_is_not_ownership(self):
        with TemporaryDirectory() as temp_dir:
            temp = Path(temp_dir)
            archive = temp / "runtime.zip"
            destination = temp / optional_runtime._EXTRACTION_DIRECTORY
            destination.mkdir()
            self._write_archive(archive)
            (destination / ".source-commit").write_text(
                optional_runtime._SOURCE_COMMIT + "\n",
                encoding="ascii",
            )
            sentinel = destination / "user-file.txt"
            sentinel.write_bytes(b"preserve-foreign-tree")

            with self.assertRaisesRegex(
                optional_runtime.OptionalRuntimeLoadError,
                "unrecognized optional runtime tree",
            ):
                self._extract_runtime(archive, destination)

            self.assertEqual(sentinel.read_bytes(), b"preserve-foreign-tree")


if __name__ == "__main__":
    unittest.main()
