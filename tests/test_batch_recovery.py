import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from framemend.batch_recovery import (
    BATCH_METADATA_DIRECTORY,
    BATCH_STATE_FILENAME,
    BATCH_STATE_SCHEMA,
    OUTPUT_VALIDATION_SCHEMA,
    fingerprint_matches,
    item_needs_work,
    list_recoverable_batches,
    load_batch_state,
    mark_abandoned,
    new_batch_state,
    revalidate_for_resume,
    set_stage_state,
    source_fingerprint,
    write_batch_state,
)


def _item(source: Path, output: Path) -> dict[str, object]:
    return {
        "index": 1,
        "name": source.name,
        "source": source_fingerprint(source),
        "source_state": "valid",
        "intended_outputs": {
            "clean": str(output.resolve()),
            "nvidia": None,
        },
        "clean_requested": True,
        "clean_state": "pending",
        "clean_validation": None,
        "nvidia_requested": False,
        "nvidia_state": "skipped",
        "nvidia_validation": None,
        "failures": [],
        "warnings": [],
    }


class BatchRecoveryTests(unittest.TestCase):
    def test_schema_one_cleanup_modes_map_to_independent_strengths(self):
        cases = (
            ("off", None, None),
            ("denoise", "medium", None),
            ("deblur", None, "medium"),
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            for index, (mode, denoise, deblur) in enumerate(cases):
                with self.subTest(mode=mode):
                    manifest = root / str(index) / BATCH_STATE_FILENAME
                    manifest.parent.mkdir()
                    manifest.write_text(
                        json.dumps(
                            {
                                "schema": 1,
                                "settings": {
                                    "nvidia_cleanup": mode,
                                    "nvidia_cleanup_strength": "medium",
                                },
                                "items": [],
                            }
                        ),
                        encoding="utf-8",
                    )

                    migrated = load_batch_state(manifest)

                    self.assertEqual(
                        migrated["settings"]["nvidia_denoise_strength"],
                        denoise,
                    )
                    self.assertEqual(
                        migrated["settings"]["nvidia_deblur_strength"],
                        deblur,
                    )

    def test_schema_one_is_atomically_migrated_without_losing_outputs(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            batch_dir = root / "processed_demo"
            output = batch_dir / "source_clean.mp4"
            output.parent.mkdir(parents=True)
            output.write_bytes(b"validated output")
            payload = new_batch_state(
                batch_id="demo",
                batch_dir=batch_dir,
                settings={
                    "cleaner_type": "lama",
                    "nvidia_cleanup": "deblur",
                    "nvidia_cleanup_strength": "high",
                },
                items=[_item(source, output)],
            )
            set_stage_state(
                payload,
                1,
                "clean",
                "complete",
                output_path=output,
            )
            manifest = batch_dir / BATCH_STATE_FILENAME
            write_batch_state(manifest, payload)
            legacy = json.loads(manifest.read_text(encoding="utf-8"))
            legacy["schema"] = 1
            legacy["settings"]["nvidia_cleanup"] = "deblur"
            legacy["settings"]["nvidia_cleanup_strength"] = "high"
            legacy["settings"].pop("nvidia_denoise_strength", None)
            legacy["settings"].pop("nvidia_deblur_strength", None)
            intended_outputs = legacy["items"][0]["intended_outputs"].copy()
            validation = legacy["items"][0]["clean_validation"].copy()
            manifest.write_text(
                json.dumps(legacy, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )

            migrated = load_batch_state(manifest)

            self.assertEqual(migrated["schema"], BATCH_STATE_SCHEMA)
            self.assertIsNone(
                migrated["settings"]["nvidia_denoise_strength"]
            )
            self.assertEqual(
                migrated["settings"]["nvidia_deblur_strength"],
                "high",
            )
            self.assertNotIn("nvidia_cleanup", migrated["settings"])
            self.assertNotIn("nvidia_cleanup_strength", migrated["settings"])
            self.assertEqual(
                migrated["items"][0]["intended_outputs"],
                intended_outputs,
            )
            self.assertEqual(
                migrated["items"][0]["clean_validation"],
                validation,
            )
            self.assertFalse(
                list(batch_dir.glob(f".{BATCH_STATE_FILENAME}.*.tmp"))
            )
            persisted = json.loads(manifest.read_text(encoding="utf-8"))
            self.assertEqual(persisted["schema"], BATCH_STATE_SCHEMA)

    def test_atomic_manifest_tracks_pending_and_completed_validations(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            batch_dir = root / "processed_demo"
            output = batch_dir / "source_clean.mp4"
            payload = new_batch_state(
                batch_id="demo",
                batch_dir=batch_dir,
                settings={"cleaner_type": "lama"},
                items=[_item(source, output)],
            )
            manifest = batch_dir / BATCH_STATE_FILENAME

            write_batch_state(manifest, payload)
            self.assertEqual(
                payload["pending_work"],
                [{"item_index": 1, "stage": "clean", "state": "pending"}],
            )
            self.assertFalse(
                list(batch_dir.glob(f".{BATCH_STATE_FILENAME}.*.tmp"))
            )

            output.write_bytes(b"validated output")
            set_stage_state(
                payload,
                1,
                "clean",
                "complete",
                output_path=output,
            )
            write_batch_state(manifest, payload)
            loaded = load_batch_state(manifest)

            self.assertEqual(loaded["pending_work"], [])
            self.assertEqual(len(loaded["completed_validations"]), 1)
            validation = loaded["items"][0]["clean_validation"]
            self.assertEqual(
                validation["validation_schema"],
                OUTPUT_VALIDATION_SCHEMA,
            )
            self.assertEqual(len(validation["sha256"]), 64)
            self.assertTrue(fingerprint_matches(output, validation))
            json.loads(manifest.read_text(encoding="utf-8"))

    def test_completion_validation_failure_leaves_stage_retryable(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            output = root / "processed_demo" / "source_clean.mp4"
            output.parent.mkdir(parents=True)
            output.write_bytes(b"candidate output")
            payload = new_batch_state(
                batch_id="demo",
                batch_dir=output.parent,
                settings={"cleaner_type": "lama"},
                items=[_item(source, output)],
            )
            payload["items"][0]["clean_state"] = "running"

            with (
                patch(
                    "framemend.batch_recovery.output_validation",
                    side_effect=OSError("hash read failed"),
                ),
                self.assertRaisesRegex(OSError, "hash read failed"),
            ):
                set_stage_state(
                    payload,
                    1,
                    "clean",
                    "complete",
                    output_path=output,
                )

            item = payload["items"][0]
            self.assertEqual(item["clean_state"], "running")
            self.assertIsNone(item["clean_validation"])
            self.assertTrue(item_needs_work(item))

    def test_resume_distrusts_changed_output_and_retries_failed_or_running(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            batch_dir = root / "processed_demo"
            output = batch_dir / "source_clean.mp4"
            output.parent.mkdir(parents=True)
            output.write_bytes(b"first")
            payload = new_batch_state(
                batch_id="demo",
                batch_dir=batch_dir,
                settings={"cleaner_type": "lama"},
                items=[_item(source, output)],
            )
            set_stage_state(
                payload,
                1,
                "clean",
                "complete",
                output_path=output,
            )

            output.write_bytes(b"replaced")
            messages = revalidate_for_resume(payload)

            self.assertEqual(payload["status"], "running")
            self.assertEqual(payload["items"][0]["clean_state"], "pending")
            self.assertIsNone(payload["items"][0]["clean_validation"])
            self.assertEqual(len(messages), 1)

            payload["items"][0]["clean_state"] = "running"
            revalidate_for_resume(payload)
            self.assertEqual(payload["items"][0]["clean_state"], "pending")

    def test_resume_detects_same_size_same_mtime_output_corruption(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            batch_dir = root / "processed_demo"
            output = batch_dir / "source_clean.mp4"
            output.parent.mkdir(parents=True)
            output.write_bytes(b"original")
            payload = new_batch_state(
                batch_id="demo",
                batch_dir=batch_dir,
                settings={"cleaner_type": "lama"},
                items=[_item(source, output)],
            )
            set_stage_state(
                payload,
                1,
                "clean",
                "complete",
                output_path=output,
            )
            original_stat = output.stat()

            output.write_bytes(b"corrupt!")
            os.utime(
                output,
                ns=(original_stat.st_atime_ns, original_stat.st_mtime_ns),
            )
            self.assertEqual(output.stat().st_size, original_stat.st_size)
            self.assertEqual(output.stat().st_mtime_ns, original_stat.st_mtime_ns)

            messages = revalidate_for_resume(payload)

            self.assertEqual(payload["items"][0]["clean_state"], "pending")
            self.assertIsNone(payload["items"][0]["clean_validation"])
            self.assertEqual(len(messages), 1)

    def test_resume_conservatively_retries_legacy_weak_validation(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            batch_dir = root / "processed_demo"
            output = batch_dir / "source_clean.mp4"
            output.parent.mkdir(parents=True)
            output.write_bytes(b"unchanged output")
            payload = new_batch_state(
                batch_id="demo",
                batch_dir=batch_dir,
                settings={"cleaner_type": "lama"},
                items=[_item(source, output)],
            )
            set_stage_state(
                payload,
                1,
                "clean",
                "complete",
                output_path=output,
            )
            validation = payload["items"][0]["clean_validation"]
            validation.pop("validation_schema")
            validation.pop("sha256")

            messages = revalidate_for_resume(payload)

            self.assertEqual(payload["items"][0]["clean_state"], "pending")
            self.assertIsNone(payload["items"][0]["clean_validation"])
            self.assertEqual(len(messages), 1)

    def test_invalid_clean_master_also_invalidates_dependent_nvidia_output(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            batch_dir = root / "processed_demo"
            clean_output = batch_dir / "source_clean.mp4"
            nvidia_output = batch_dir / "source_clean_upscaled.mp4"
            batch_dir.mkdir(parents=True)
            clean_output.write_bytes(b"clean master")
            nvidia_output.write_bytes(b"nvidia derivative")
            item = _item(source, clean_output)
            item["intended_outputs"]["nvidia"] = str(nvidia_output.resolve())
            item["nvidia_requested"] = True
            item["nvidia_state"] = "pending"
            payload = new_batch_state(
                batch_id="demo",
                batch_dir=batch_dir,
                settings={"cleaner_type": "lama"},
                items=[item],
            )
            set_stage_state(
                payload,
                1,
                "clean",
                "complete",
                output_path=clean_output,
            )
            set_stage_state(
                payload,
                1,
                "nvidia",
                "complete",
                output_path=nvidia_output,
            )

            clean_output.write_bytes(b"changed clean master")
            messages = revalidate_for_resume(payload)

            recovered_item = payload["items"][0]
            self.assertEqual(recovered_item["clean_state"], "pending")
            self.assertEqual(recovered_item["nvidia_state"], "pending")
            self.assertIsNone(recovered_item["clean_validation"])
            self.assertIsNone(recovered_item["nvidia_validation"])
            self.assertTrue(nvidia_output.is_file())
            self.assertEqual(len(messages), 2)
            self.assertIn("depends on a clean master", messages[1])

    def test_listing_and_dismissal_keep_existing_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            batch_dir = root / "processed_demo"
            output = batch_dir / "source_clean.mp4"
            output.parent.mkdir(parents=True)
            output.write_bytes(b"partial user file")
            payload = new_batch_state(
                batch_id="demo",
                batch_dir=batch_dir,
                settings={"cleaner_type": "lama"},
                items=[_item(source, output)],
            )
            manifest = batch_dir / BATCH_STATE_FILENAME
            write_batch_state(manifest, payload)

            recoverable = list_recoverable_batches(root)
            self.assertEqual([batch.batch_id for batch in recoverable], ["demo"])

            mark_abandoned(manifest)

            self.assertEqual(list_recoverable_batches(root), [])
            self.assertEqual(output.read_bytes(), b"partial user file")
            self.assertEqual(load_batch_state(manifest)["status"], "abandoned")

    def test_listing_discovers_external_output_metadata_manifests(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            output_dir = root / "user-chosen-output"
            output = output_dir / "source_clean.mp4"
            manifest = (
                output_dir
                / BATCH_METADATA_DIRECTORY
                / "external-demo"
                / BATCH_STATE_FILENAME
            )
            payload = new_batch_state(
                batch_id="external-demo",
                batch_dir=output_dir,
                settings={"cleaner_type": "lama"},
                items=[_item(source, output)],
            )
            write_batch_state(manifest, payload)

            from_parent = list_recoverable_batches(root)
            from_output_dir = list_recoverable_batches(output_dir)

            self.assertEqual(
                [batch.manifest_path for batch in from_parent],
                [manifest.resolve()],
            )
            self.assertEqual(
                [batch.manifest_path for batch in from_output_dir],
                [manifest.resolve()],
            )


if __name__ == "__main__":
    unittest.main()
