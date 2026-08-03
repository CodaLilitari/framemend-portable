import json
import os
import tempfile
import unittest
from pathlib import Path

from sorawm.batch_recovery import (
    BATCH_STATE_FILENAME,
    OUTPUT_VALIDATION_SCHEMA,
    fingerprint_matches,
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


if __name__ == "__main__":
    unittest.main()
