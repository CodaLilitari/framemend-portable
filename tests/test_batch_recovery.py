import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from framemend.batch_recovery import (
    BATCH_METADATA_DIRECTORY,
    BATCH_OUTPUT_DIRECTORY_PREFIX,
    BATCH_STATE_FILENAME,
    BATCH_STATE_SCHEMA,
    LEGACY_BATCH_METADATA_DIRECTORY,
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
    verified_source_fingerprint_for_resume,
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
    def test_source_fingerprint_persists_neutral_sha256(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "source.mp4"
            source.write_bytes(b"source bytes")

            fingerprint = source_fingerprint(source)

            self.assertEqual(
                fingerprint["sha256"],
                hashlib.sha256(b"source bytes").hexdigest(),
            )

    def test_source_timestamp_drift_requires_matching_neutral_digest(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source = Path(temp_dir) / "source.mp4"
            original = b"source-two-original"
            tampered = b"source-two-tampered"
            self.assertEqual(len(original), len(tampered))
            source.write_bytes(original)
            expected = source_fingerprint(source)
            stat = source.stat()
            os.utime(
                source,
                ns=(stat.st_atime_ns, stat.st_mtime_ns + 1_000_000_000),
            )

            refreshed = verified_source_fingerprint_for_resume(source, expected)

            self.assertIsNotNone(refreshed)
            assert refreshed is not None
            self.assertNotEqual(refreshed["mtime_ns"], expected["mtime_ns"])
            self.assertEqual(refreshed["sha256"], expected["sha256"])

            source.write_bytes(tampered)
            changed_stat = source.stat()
            os.utime(
                source,
                ns=(
                    changed_stat.st_atime_ns,
                    changed_stat.st_mtime_ns + 1_000_000_000,
                ),
            )
            self.assertIsNone(
                verified_source_fingerprint_for_resume(source, expected)
            )

    def test_legacy_gradio_cache_timestamp_drift_uses_persisted_seeded_hash(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            cache_root = root / "gradio"
            seed_path = root / "hash_seed.txt"
            seed = "persisted-test-seed"
            content = b"legacy gradio upload"
            seed_path.write_text(seed, encoding="utf-8")
            seeded_digest = hashlib.sha256(seed.encode("utf-8") + content).hexdigest()
            source = cache_root / seeded_digest / "source.mp4"
            source.parent.mkdir(parents=True)
            source.write_bytes(content)
            expected = source_fingerprint(source)
            expected.pop("sha256")
            stat = source.stat()
            os.utime(
                source,
                ns=(stat.st_atime_ns, stat.st_mtime_ns + 1_000_000_000),
            )

            refreshed = verified_source_fingerprint_for_resume(
                source,
                expected,
                gradio_cache_root=cache_root,
                gradio_hash_seed_path=seed_path,
            )

            self.assertIsNotNone(refreshed)
            assert refreshed is not None
            self.assertEqual(
                refreshed["sha256"],
                hashlib.sha256(content).hexdigest(),
            )
            self.assertEqual(refreshed["mtime_ns"], source.stat().st_mtime_ns)

            tampered = b"tamper gradio upload"
            self.assertEqual(len(content), len(tampered))
            source.write_bytes(tampered)
            changed_stat = source.stat()
            os.utime(
                source,
                ns=(
                    changed_stat.st_atime_ns,
                    changed_stat.st_mtime_ns + 1_000_000_000,
                ),
            )
            self.assertIsNone(
                verified_source_fingerprint_for_resume(
                    source,
                    expected,
                    gradio_cache_root=cache_root,
                    gradio_hash_seed_path=seed_path,
                )
            )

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

    def test_schema_two_manifest_remains_loadable_and_upgrades_on_next_write(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            output = root / "processed_demo" / "source_clean.mp4"
            payload = new_batch_state(
                batch_id="legacy-two",
                batch_dir=output.parent,
                settings={"cleaner_type": "lama"},
                items=[_item(source, output)],
            )
            payload["schema"] = 2
            manifest = output.parent / BATCH_STATE_FILENAME
            manifest.parent.mkdir(parents=True)
            manifest.write_text(json.dumps(payload), encoding="utf-8")

            loaded = load_batch_state(manifest)

            self.assertEqual(loaded["schema"], 2)
            write_batch_state(manifest, loaded)
            self.assertEqual(load_batch_state(manifest)["schema"], 3)

    def test_resume_revalidation_reports_each_completed_stage(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            clean = root / "source_clean.mp4"
            clean.write_bytes(b"clean")
            nvidia = root / "source_clean_upscaled.mp4"
            nvidia.write_bytes(b"upscaled")
            item = _item(source, clean)
            item["nvidia_requested"] = True
            item["nvidia_state"] = "pending"
            item["intended_outputs"]["nvidia"] = str(nvidia)
            payload = new_batch_state(
                batch_id="progress",
                batch_dir=root,
                settings={"cleaner_type": "lama"},
                items=[item],
            )
            set_stage_state(payload, 1, "clean", "complete", output_path=clean)
            set_stage_state(payload, 1, "nvidia", "complete", output_path=nvidia)
            progress: list[tuple[int, int, int, str]] = []

            revalidate_for_resume(
                payload,
                progress_callback=lambda *values: progress.append(values),
            )

            self.assertEqual(progress, [(1, 2, 1, "clean"), (2, 2, 1, "nvidia")])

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
                list(batch_dir.glob(".fm-s-*.tmp"))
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
                list(batch_dir.glob(".fm-s-*.tmp"))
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

    def test_consumed_clean_intermediate_does_not_invalidate_final_derivative(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            batch_dir = root / "processed_demo"
            clean_output = batch_dir / "source_clean.mp4"
            nvidia_output = batch_dir / "source_clean_upscaled.mp4"
            batch_dir.mkdir(parents=True)
            nvidia_output.write_bytes(b"nvidia derivative")
            item = _item(source, clean_output)
            item["intended_outputs"]["nvidia"] = str(nvidia_output.resolve())
            item["clean_publication_requested"] = False
            item["clean_disposition"] = "consumed_after_nvidia"
            item["clean_state"] = "skipped"
            item["nvidia_requested"] = True
            item["nvidia_state"] = "pending"
            payload = new_batch_state(
                batch_id="demo",
                batch_dir=batch_dir,
                settings={"preserve_clean_master": False},
                items=[item],
            )
            set_stage_state(
                payload,
                1,
                "nvidia",
                "complete",
                output_path=nvidia_output,
            )

            messages = revalidate_for_resume(payload)

            recovered_item = payload["items"][0]
            self.assertEqual(recovered_item["clean_state"], "skipped")
            self.assertEqual(recovered_item["nvidia_state"], "complete")
            self.assertEqual(messages, [])
            self.assertFalse(clean_output.exists())

    def test_invalid_derivative_regenerates_consumed_clean_intermediate(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            batch_dir = root / "processed_demo"
            clean_output = batch_dir / "source_clean.mp4"
            nvidia_output = batch_dir / "source_clean_upscaled.mp4"
            batch_dir.mkdir(parents=True)
            nvidia_output.write_bytes(b"nvidia derivative")
            item = _item(source, clean_output)
            item["intended_outputs"]["nvidia"] = str(nvidia_output.resolve())
            item["clean_publication_requested"] = False
            item["clean_disposition"] = "consumed_after_nvidia"
            item["clean_state"] = "skipped"
            item["nvidia_requested"] = True
            item["nvidia_state"] = "pending"
            payload = new_batch_state(
                batch_id="demo",
                batch_dir=batch_dir,
                settings={"preserve_clean_master": False},
                items=[item],
            )
            set_stage_state(
                payload,
                1,
                "nvidia",
                "complete",
                output_path=nvidia_output,
            )
            nvidia_output.write_bytes(b"changed derivative")

            messages = revalidate_for_resume(payload)

            recovered_item = payload["items"][0]
            self.assertEqual(recovered_item["clean_state"], "pending")
            self.assertEqual(recovered_item["nvidia_state"], "pending")
            self.assertEqual(
                recovered_item["clean_disposition"],
                "temporary_until_nvidia",
            )
            self.assertTrue(
                any("must be regenerated" in message for message in messages)
            )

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
                / "external-demo.json"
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

    def test_listing_discovers_new_and_legacy_batch_layouts(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            source = root / "source.mp4"
            source.write_bytes(b"source")
            new_dir = root / f"{BATCH_OUTPUT_DIRECTORY_PREFIX}demo"
            legacy_output_dir = root / "chosen-output"
            manifests = (
                new_dir / BATCH_STATE_FILENAME,
                legacy_output_dir
                / LEGACY_BATCH_METADATA_DIRECTORY
                / "legacy-external"
                / BATCH_STATE_FILENAME,
            )
            for batch_id, manifest in zip(
                ("new-auto", "legacy-external"),
                manifests,
                strict=True,
            ):
                payload = new_batch_state(
                    batch_id=batch_id,
                    batch_dir=manifest.parent,
                    settings={"cleaner_type": "lama"},
                    items=[_item(source, manifest.parent / "source_clean.mp4")],
                )
                write_batch_state(manifest, payload)

            recovered = list_recoverable_batches(root)

            self.assertEqual(
                {batch.batch_id for batch in recovered},
                {"new-auto", "legacy-external"},
            )
            self.assertEqual(
                {batch.manifest_path for batch in recovered},
                {manifest.resolve() for manifest in manifests},
            )


if __name__ == "__main__":
    unittest.main()
