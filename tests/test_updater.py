import hashlib
import io
import json
import stat
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from framemend.updater import (
    CHANNEL_PREVIEW,
    CHANNEL_STABLE,
    PRODUCT,
    UPDATER_SCHEMA,
    UPDATE_MANIFEST_FILENAME,
    ArchiveLimits,
    FrameMendVersion,
    ReleasePolicyError,
    UpdateArchiveError,
    UpdateManifestError,
    UpdateStateError,
    archive_root_for,
    asset_name_for,
    default_update_state,
    extract_verified_update,
    inspect_update_archive,
    load_update_state,
    main,
    parse_release_tag,
    release_tag_for,
    select_update_release,
    validate_launcher_metadata,
    validate_release_candidate,
    validate_update_manifest,
    validate_update_state,
    verify_asset_file,
    verify_extracted_payload,
    write_update_state,
)


def _sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _release(
    version: str,
    *,
    immutable: bool = True,
    draft: bool = False,
    prerelease: bool | None = None,
    state: str = "uploaded",
    digest: str = "a" * 64,
    size: int = 1024,
    asset_name: str | None = None,
    download_url: str | None = None,
) -> dict[str, object]:
    parsed = FrameMendVersion.parse(version)
    tag = release_tag_for(parsed)
    expected_name = asset_name_for(parsed)
    return {
        "tag_name": tag,
        "draft": draft,
        "prerelease": parsed.is_prerelease if prerelease is None else prerelease,
        "immutable": immutable,
        "html_url": f"https://github.com/CodaLilitari/framemend-portable/releases/tag/{tag}",
        "published_at": "2026-08-08T12:00:00Z",
        "assets": [
            {
                "name": asset_name or expected_name,
                "state": state,
                "size": size,
                "digest": f"sha256:{digest}",
                "browser_download_url": download_url
                or (
                    "https://github.com/CodaLilitari/framemend-portable/"
                    f"releases/download/{tag}/{expected_name}"
                ),
            }
        ],
    }


def _manifest_payload(
    contents: dict[str, bytes] | None = None,
    *,
    version: str = "0.1.0-rc.12",
    delete: list[str] | None = None,
) -> tuple[dict[str, object], dict[str, bytes]]:
    selected = contents or {
        "run.bat": b"@echo off\r\n",
        "framemend/updater.py": b"# update policy\n",
    }
    payload: dict[str, object] = {
        "schema": 1,
        "product": PRODUCT,
        "version": version,
        "release_tag": release_tag_for(version),
        "source_commit": "a" * 40,
        "archive_root": archive_root_for(version),
        "minimum_updater_schema": UPDATER_SCHEMA,
        "files": [
            {
                "path": path,
                "size": len(content),
                "sha256": _sha256(content),
            }
            for path, content in selected.items()
        ],
        "delete": delete or [],
    }
    return payload, selected


def _write_archive(
    path: Path,
    payload: dict[str, object],
    contents: dict[str, bytes],
    *,
    extras: list[tuple[str | zipfile.ZipInfo, bytes]] | None = None,
    launcher_overrides: dict[str, object] | None = None,
) -> None:
    root = str(payload["archive_root"])
    raw_manifest = json.dumps(payload, sort_keys=True).encode("utf-8")
    launcher = {
        "schema": 1,
        "product": PRODUCT,
        "application_version": payload["version"],
        "release_tag": payload["release_tag"],
        "source_commit": payload["source_commit"],
        "updater_schema": UPDATER_SCHEMA,
        "update_manifest_sha256": _sha256(raw_manifest),
    }
    launcher.update(launcher_overrides or {})
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            f"{root}/{UPDATE_MANIFEST_FILENAME}",
            raw_manifest,
        )
        archive.writestr(
            f"{root}/launcher.dat",
            json.dumps(launcher, sort_keys=True).encode("utf-8"),
        )
        for relative, content in contents.items():
            archive.writestr(f"{root}/{relative}", content)
        for name, content in extras or []:
            archive.writestr(name, content)


class VersionAndReleasePolicyTests(unittest.TestCase):
    def test_versioned_asset_uses_a_fixed_short_archive_root(self):
        version = FrameMendVersion.parse("0.1.0")

        self.assertEqual(
            asset_name_for(version),
            "FrameMend-Portable-Windows-CUDA-v0.1.0.zip",
        )
        self.assertEqual(archive_root_for(version), "FM")
        with self.assertRaises(ReleasePolicyError):
            archive_root_for("0.1.0-rc.014")

    def test_strict_versions_sort_semantically(self):
        rc9 = FrameMendVersion.parse("0.1.0-rc.9")
        rc10 = FrameMendVersion.parse("0.1.0-rc.10")
        final = FrameMendVersion.parse("0.1.0")
        next_rc = FrameMendVersion.parse("0.1.1-rc.1")

        self.assertLess(rc9, rc10)
        self.assertLess(rc10, final)
        self.assertLess(final, next_rc)
        self.assertEqual(str(rc10), "0.1.0-rc.10")
        self.assertEqual(
            parse_release_tag("windows-cuda-v0.1.0-rc.10"),
            rc10,
        )

    def test_nonstrict_versions_and_tags_are_rejected(self):
        invalid = (
            "01.0.0",
            "0.01.0",
            "0.1.00",
            "0.1",
            "v0.1.0",
            "0.1.0rc1",
            "0.1.0-rc1",
            "0.1.0-beta.1",
            "0.1.0-rc.01",
        )
        for value in invalid:
            with self.subTest(value=value), self.assertRaises(ReleasePolicyError):
                FrameMendVersion.parse(value)
        with self.assertRaises(ReleasePolicyError):
            parse_release_tag("v0.1.0")

    def test_release_requires_exact_immutable_uploaded_asset_and_api_digest(self):
        candidate = validate_release_candidate(_release("0.1.0-rc.12"))

        self.assertEqual(candidate.version, FrameMendVersion.parse("0.1.0-rc.12"))
        self.assertTrue(candidate.immutable)
        self.assertEqual(candidate.asset_digest, f"sha256:{'a' * 64}")
        self.assertEqual(candidate.asset_name, asset_name_for(candidate.version))

    def test_release_policy_rejects_every_unsafe_boundary(self):
        cases = {
            "mutable": _release("0.1.0-rc.12", immutable=False),
            "draft": _release("0.1.0-rc.12", draft=True),
            "flag-mismatch": _release("0.1.0-rc.12", prerelease=False),
            "not-uploaded": _release("0.1.0-rc.12", state="new"),
            "wrong-name": _release("0.1.0-rc.12", asset_name="other.zip"),
            "bad-digest": _release("0.1.0-rc.12", digest="f" * 63),
            "empty": _release("0.1.0-rc.12", size=0),
            "oversize": _release("0.1.0-rc.12", size=1025),
            "http": _release(
                "0.1.0-rc.12",
                download_url="http://github.com/owner/repo/file.zip",
            ),
            "other-host": _release(
                "0.1.0-rc.12",
                download_url="https://example.com/file.zip",
            ),
            "other-repo": _release(
                "0.1.0-rc.12",
                download_url=(
                    "https://github.com/attacker/framemend-portable/releases/"
                    "download/windows-cuda-v0.1.0-rc.12/"
                    "FrameMend-Portable-Windows-CUDA-v0.1.0-rc.12.zip"
                ),
            ),
            "former-owner": _release(
                "0.1.0-rc.12",
                download_url=(
                    "https://github.com/andreipemberton/framemend-portable/"
                    "releases/download/windows-cuda-v0.1.0-rc.12/"
                    "FrameMend-Portable-Windows-CUDA-v0.1.0-rc.12.zip"
                ),
            ),
            "query": _release(
                "0.1.0-rc.12",
                download_url=(
                    "https://github.com/CodaLilitari/framemend-portable/"
                    "releases/download/windows-cuda-v0.1.0-rc.12/"
                    "FrameMend-Portable-Windows-CUDA-v0.1.0-rc.12.zip?redirect=1"
                ),
            ),
        }
        for label, release in cases.items():
            with self.subTest(label=label), self.assertRaises(ReleasePolicyError):
                validate_release_candidate(release, max_asset_bytes=1024)

    def test_duplicate_exact_asset_is_rejected(self):
        release = _release("0.1.0-rc.12")
        release["assets"].append(dict(release["assets"][0]))
        with self.assertRaises(ReleasePolicyError):
            validate_release_candidate(release)

    def test_selection_uses_semver_channel_skip_and_no_downgrade(self):
        releases = [
            _release("0.1.0-rc.9"),
            _release("0.1.0-rc.12"),
            _release("0.1.0-rc.10"),
            _release("0.1.0-rc.13", immutable=False),
        ]

        candidate = select_update_release(
            releases,
            "0.1.0-rc.9",
            channel=CHANNEL_PREVIEW,
        )
        self.assertEqual(str(candidate.version), "0.1.0-rc.12")
        self.assertIsNone(
            select_update_release(
                releases,
                "0.1.0-rc.12",
                channel=CHANNEL_PREVIEW,
            )
        )
        skipped = select_update_release(
            releases,
            "0.1.0-rc.9",
            channel=CHANNEL_PREVIEW,
            skipped_version="0.1.0-rc.12",
        )
        self.assertEqual(str(skipped.version), "0.1.0-rc.10")

    def test_stable_channel_excludes_prereleases(self):
        releases = [
            _release("0.1.1-rc.2"),
            _release("0.1.0"),
            _release("0.1.1-rc.1"),
        ]
        stable = select_update_release(
            releases,
            "0.1.0-rc.9",
            channel=CHANNEL_STABLE,
        )
        preview = select_update_release(
            releases,
            "0.1.0-rc.9",
            channel=CHANNEL_PREVIEW,
        )
        self.assertEqual(str(stable.version), "0.1.0")
        self.assertEqual(str(preview.version), "0.1.1-rc.2")

    def test_duplicate_valid_version_is_ambiguous(self):
        with self.assertRaises(ReleasePolicyError):
            select_update_release(
                [_release("0.1.0-rc.12"), _release("0.1.0-rc.12")],
                "0.1.0-rc.11",
                channel=CHANNEL_PREVIEW,
            )

    def test_unknown_channel_is_rejected(self):
        with self.assertRaises(ReleasePolicyError):
            select_update_release([], "0.1.0-rc.11", channel="nightly")


class UpdateAssetAndStateTests(unittest.TestCase):
    def test_asset_file_size_and_api_digest_are_verified(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            asset = Path(temp_dir) / "update.zip"
            content = b"verified update bytes"
            asset.write_bytes(content)

            digest = verify_asset_file(
                asset,
                f"sha256:{_sha256(content)}",
                expected_size=len(content),
            )

            self.assertEqual(digest, _sha256(content))
            with self.assertRaises(UpdateArchiveError):
                verify_asset_file(asset, f"sha256:{'0' * 64}")
            with self.assertRaises(UpdateArchiveError):
                verify_asset_file(
                    asset,
                    f"sha256:{_sha256(content)}",
                    expected_size=len(content) + 1,
                )

    def test_missing_state_uses_defaults_and_atomic_round_trip(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            state_path = Path(temp_dir) / "updates" / "state.json"
            self.assertEqual(load_update_state(state_path), default_update_state())
            state = default_update_state()
            self.assertEqual(state["channel"], CHANNEL_STABLE)
            state.update(
                {
                    "channel": CHANNEL_STABLE,
                    "etag": 'W/"abc123"',
                    "last_checked_at": "2026-08-08T12:00:00+00:00",
                    "skipped_version": "0.1.0-rc.12",
                }
            )

            written = write_update_state(state_path, state)

            self.assertEqual(written, state_path)
            self.assertEqual(load_update_state(state_path), state)
            self.assertEqual(list(state_path.parent.glob("*.tmp")), [])

    def test_state_rejects_unknown_keys_control_data_and_naive_time(self):
        cases = []
        unknown = default_update_state()
        unknown["secret"] = "no"
        cases.append(unknown)
        control = default_update_state()
        control["etag"] = "bad\r\nheader"
        cases.append(control)
        naive = default_update_state()
        naive["last_checked_at"] = "2026-08-08T12:00:00"
        cases.append(naive)
        invalid_skip = default_update_state()
        invalid_skip["skipped_version"] = "latest"
        cases.append(invalid_skip)
        invalid_channel = default_update_state()
        invalid_channel["channel"] = "nightly"
        cases.append(invalid_channel)

        for state in cases:
            with self.subTest(state=state), self.assertRaises(UpdateStateError):
                validate_update_state(state)

    def test_state_json_duplicate_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            state = Path(temp_dir) / "state.json"
            state.write_text(
                '{"schema":1,"schema":1,"automatic_checks":true}',
                encoding="utf-8",
            )
            with self.assertRaises(UpdateStateError):
                load_update_state(state)


class UpdateManifestTests(unittest.TestCase):
    def test_application_resources_remain_updater_managed(self):
        payload, _ = _manifest_payload(
            {"resources/ui/default-theme.json": b'{"theme":"default"}\n'}
        )

        manifest = validate_update_manifest(payload)

        self.assertEqual(
            [item.path for item in manifest.files],
            ["resources/ui/default-theme.json"],
        )

    def test_runtime_swap_and_previous_generation_roots_are_private(self):
        for relative in (
            "python.previous.20260808/python.exe",
            "ffmpeg.previous.20260808/ffmpeg.exe",
            ".fm-py/python.exe",
            ".fmold/python.exe",
            ".framemend-python.installing/python.exe",
            ".framemend-ffmpeg.installing/ffmpeg.exe",
        ):
            with self.subTest(relative=relative):
                payload, _ = _manifest_payload({relative: b"private runtime"})
                with self.assertRaisesRegex(UpdateManifestError, "private root"):
                    validate_update_manifest(payload)

    def test_valid_manifest_normalizes_hashes_and_paths(self):
        payload, contents = _manifest_payload()
        payload["source_commit"] = "A" * 40
        payload["files"][0]["sha256"] = _sha256(contents["run.bat"]).upper()

        manifest = validate_update_manifest(
            payload,
            expected_version="0.1.0-rc.12",
            expected_tag="windows-cuda-v0.1.0-rc.12",
        )

        self.assertEqual(manifest.source_commit, "a" * 40)
        self.assertEqual(manifest.files[0].sha256, _sha256(contents["run.bat"]))
        self.assertNotIn("launcher.dat", [item.path for item in manifest.files])

    def test_manifest_rejects_identity_and_schema_mismatches(self):
        mutations = {
            "schema": ("schema", 2),
            "product": ("product", "another-product"),
            "tag": ("release_tag", "windows-cuda-v0.1.0-rc.99"),
            "root": ("archive_root", "FrameMend-Wrong"),
            "commit": ("source_commit", "not-a-commit"),
            "updater": ("minimum_updater_schema", UPDATER_SCHEMA + 1),
            "older-updater": ("minimum_updater_schema", UPDATER_SCHEMA - 1),
        }
        for label, (key, value) in mutations.items():
            payload, _ = _manifest_payload()
            payload[key] = value
            with self.subTest(label=label), self.assertRaises(UpdateManifestError):
                validate_update_manifest(payload)

    def test_manifest_rejects_unknown_or_missing_keys(self):
        payload, _ = _manifest_payload()
        payload["unknown"] = True
        with self.assertRaises(UpdateManifestError):
            validate_update_manifest(payload)
        payload, _ = _manifest_payload()
        del payload["delete"]
        with self.assertRaises(UpdateManifestError):
            validate_update_manifest(payload)

    def test_manifest_rejects_unsafe_windows_and_private_paths(self):
        unsafe_paths = (
            "../escape.py",
            "/absolute.py",
            "C:/drive.py",
            "server\\share.py",
            "folder/file.py:stream",
            "folder/trailing. ",
            "CON.txt",
            "user_data/settings.json",
            "models/weights.bin",
            "python/python.exe",
            "ffmpeg/ffmpeg.exe",
        )
        for unsafe in unsafe_paths:
            content = b"unsafe"
            payload, _ = _manifest_payload({unsafe: content})
            with self.subTest(path=unsafe), self.assertRaises(UpdateManifestError):
                validate_update_manifest(payload)

    def test_manifest_rejects_case_and_parent_collisions(self):
        cases = (
            {"Readme.md": b"one", "README.MD": b"two"},
            {"framemend": b"file", "framemend/updater.py": b"child"},
        )
        for contents in cases:
            payload, _ = _manifest_payload(contents)
            with self.subTest(contents=contents), self.assertRaises(
                UpdateManifestError
            ):
                validate_update_manifest(payload)

    def test_manifest_rejects_install_delete_overlap(self):
        payload, _ = _manifest_payload(delete=["framemend"])
        with self.assertRaises(UpdateManifestError):
            validate_update_manifest(payload)

    def test_manifest_rejects_deleting_special_metadata(self):
        for special in ("UPDATE_MANIFEST.json", "launcher.dat"):
            payload, _ = _manifest_payload(delete=[special])
            with self.subTest(special=special), self.assertRaises(
                UpdateManifestError
            ):
                validate_update_manifest(payload)

    def test_manifest_rejects_bad_size_and_digest(self):
        payload, _ = _manifest_payload()
        payload["files"][0]["size"] = -1
        with self.assertRaises(UpdateManifestError):
            validate_update_manifest(payload)

    def test_manifest_rejects_special_metadata_in_managed_file_list(self):
        for special in ("UPDATE_MANIFEST.json", "launcher.dat"):
            payload, _ = _manifest_payload({special: b"special"})
            with self.subTest(special=special), self.assertRaises(
                UpdateManifestError
            ):
                validate_update_manifest(payload)


class LauncherMetadataTests(unittest.TestCase):
    def test_launcher_metadata_binds_exact_raw_manifest(self):
        payload, _ = _manifest_payload()
        raw_manifest = json.dumps(payload, sort_keys=True).encode("utf-8")
        manifest = validate_update_manifest(payload)
        launcher = {
            "schema": 1,
            "product": PRODUCT,
            "application_version": payload["version"],
            "release_tag": payload["release_tag"],
            "source_commit": payload["source_commit"],
            "updater_schema": UPDATER_SCHEMA,
            "update_manifest_sha256": _sha256(raw_manifest),
        }

        validated = validate_launcher_metadata(
            launcher,
            manifest=manifest,
            manifest_sha256=_sha256(raw_manifest),
        )

        self.assertEqual(validated.application_version, manifest.version)
        self.assertEqual(validated.release_tag, manifest.release_tag)
        self.assertEqual(validated.source_commit, manifest.source_commit)

    def test_launcher_metadata_rejects_mismatches_and_unknown_keys(self):
        payload, _ = _manifest_payload()
        raw_manifest = json.dumps(payload, sort_keys=True).encode("utf-8")
        manifest = validate_update_manifest(payload)
        base = {
            "schema": 1,
            "product": PRODUCT,
            "application_version": payload["version"],
            "release_tag": payload["release_tag"],
            "source_commit": payload["source_commit"],
            "updater_schema": UPDATER_SCHEMA,
            "update_manifest_sha256": _sha256(raw_manifest),
        }
        mutations = {
            "schema": ("schema", 2),
            "product": ("product", "wrong"),
            "version": ("application_version", "0.1.0-rc.99"),
            "tag": ("release_tag", "windows-cuda-v0.1.0-rc.99"),
            "commit": ("source_commit", "b" * 40),
            "updater": ("updater_schema", UPDATER_SCHEMA + 1),
            "manifest-hash": ("update_manifest_sha256", "0" * 64),
        }
        for label, (key, value) in mutations.items():
            launcher = dict(base)
            launcher[key] = value
            with self.subTest(label=label), self.assertRaises(ValueError):
                validate_launcher_metadata(
                    launcher,
                    manifest=manifest,
                    manifest_sha256=_sha256(raw_manifest),
                )
        launcher = dict(base)
        launcher["unexpected"] = True
        with self.assertRaises(ValueError):
            validate_launcher_metadata(
                launcher,
                manifest=manifest,
                manifest_sha256=_sha256(raw_manifest),
            )

    def test_archive_rejects_launcher_manifest_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            payload, contents = _manifest_payload()
            archive = root / "bad-launcher.zip"
            _write_archive(
                archive,
                payload,
                contents,
                launcher_overrides={"update_manifest_sha256": "0" * 64},
            )
            with self.assertRaises(ValueError):
                inspect_update_archive(archive)
        payload, _ = _manifest_payload()
        payload["files"][0]["sha256"] = "0" * 63
        with self.assertRaises(UpdateManifestError):
            validate_update_manifest(payload)


class UpdateArchiveTests(unittest.TestCase):
    def test_valid_archive_is_inventoried_hashed_extracted_and_reverified(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            payload, contents = _manifest_payload()
            archive = root / "update.zip"
            _write_archive(archive, payload, contents)

            inventory = inspect_update_archive(
                archive,
                expected_version="0.1.0-rc.12",
                expected_tag="windows-cuda-v0.1.0-rc.12",
            )
            extracted = extract_verified_update(
                archive,
                root / "staging",
                expected_version="0.1.0-rc.12",
            )

            self.assertEqual(inventory.entry_count, len(contents) + 2)
            self.assertEqual(inventory.manifest.archive_root, extracted.name)
            self.assertEqual(
                inventory.launcher.application_version,
                inventory.manifest.version,
            )
            self.assertEqual((extracted / "run.bat").read_bytes(), contents["run.bat"])
            verify_extracted_payload(extracted, inventory.manifest)

    def test_archive_rejects_windows_path_attacks_before_file_matching(self):
        attacks = (
            "../escape.py",
            "/absolute.py",
            "C:/drive.py",
            "folder\\backslash.py",
            "folder/file.py:stream",
            "folder/trailing. ",
            "NUL.txt",
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            for index, attack in enumerate(attacks):
                payload, contents = _manifest_payload()
                archive = root / f"attack-{index}.zip"
                _write_archive(
                    archive,
                    payload,
                    contents,
                    extras=[(f"{payload['archive_root']}/{attack}", b"attack")],
                )
                with self.subTest(path=attack), self.assertRaises(
                    UpdateArchiveError
                ):
                    inspect_update_archive(archive)

    def test_archive_rejects_case_insensitive_duplicates(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            payload, contents = _manifest_payload()
            archive = root / "duplicate.zip"
            _write_archive(
                archive,
                payload,
                contents,
                extras=[(f"{payload['archive_root']}/RUN.BAT", b"duplicate")],
            )
            with self.assertRaises(UpdateArchiveError):
                inspect_update_archive(archive)

    def test_archive_rejects_private_root_even_when_manifest_does_not_list_it(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            payload, contents = _manifest_payload()
            archive = root / "private.zip"
            _write_archive(
                archive,
                payload,
                contents,
                extras=[
                    (
                        f"{payload['archive_root']}/user_data/settings.json",
                        b"do not overwrite",
                    )
                ],
            )
            with self.assertRaises(UpdateArchiveError):
                inspect_update_archive(archive)

    def test_archive_rejects_symlink_member(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            payload, contents = _manifest_payload()
            link = zipfile.ZipInfo(f"{payload['archive_root']}/link")
            link.create_system = 3
            link.external_attr = (stat.S_IFLNK | 0o777) << 16
            archive = root / "symlink.zip"
            _write_archive(
                archive,
                payload,
                contents,
                extras=[(link, b"run.bat")],
            )
            with self.assertRaises(UpdateArchiveError):
                inspect_update_archive(archive)

    def test_archive_rejects_unlisted_files_directories_and_multiple_roots(self):
        extras = (
            [("{root}/extra.py", b"extra")],
            [("{root}/empty/", b"")],
            [("Other-Root/extra.py", b"extra")],
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            directory = Path(temp_dir)
            for index, extra_set in enumerate(extras):
                payload, contents = _manifest_payload()
                archive = directory / f"extra-{index}.zip"
                formatted = [
                    (name.format(root=payload["archive_root"]), content)
                    for name, content in extra_set
                ]
                _write_archive(
                    archive,
                    payload,
                    contents,
                    extras=formatted,
                )
                with self.subTest(index=index), self.assertRaises(
                    UpdateArchiveError
                ):
                    inspect_update_archive(archive)

    def test_archive_enforces_entry_expansion_and_per_file_limits(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            payload, contents = _manifest_payload()
            archive = root / "limited.zip"
            _write_archive(archive, payload, contents)
            cases = (
                ArchiveLimits(max_entries=2),
                ArchiveLimits(max_expanded_bytes=10),
                ArchiveLimits(max_file_bytes=10),
            )
            for limits in cases:
                with self.subTest(limits=limits), self.assertRaises(
                    UpdateArchiveError
                ):
                    inspect_update_archive(archive, limits=limits)

    def test_archive_rejects_declared_size_or_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            for field, value in (("size", 999), ("sha256", "0" * 64)):
                payload, contents = _manifest_payload()
                payload["files"][0][field] = value
                archive = root / f"mismatch-{field}.zip"
                _write_archive(archive, payload, contents)
                with self.subTest(field=field), self.assertRaises(
                    UpdateArchiveError
                ):
                    inspect_update_archive(archive)

    def test_extraction_requires_new_destination_and_removes_partial_failure(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            payload, contents = _manifest_payload()
            archive = root / "update.zip"
            _write_archive(archive, payload, contents)
            existing = root / "existing"
            existing.mkdir()
            with self.assertRaises(UpdateArchiveError):
                extract_verified_update(archive, existing)

    def test_extracted_payload_detects_tampering_and_extra_files(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            payload, contents = _manifest_payload()
            archive = root / "update.zip"
            _write_archive(archive, payload, contents)
            inventory = inspect_update_archive(archive)
            extracted = extract_verified_update(archive, root / "staging")
            (extracted / "run.bat").write_bytes(b"tampered")
            with self.assertRaises(UpdateArchiveError):
                verify_extracted_payload(extracted, inventory.manifest)

            extracted = extract_verified_update(archive, root / "staging-two")
            (extracted / "extra.py").write_text("extra", encoding="utf-8")
            with self.assertRaises(UpdateArchiveError):
                verify_extracted_payload(extracted, inventory.manifest)

    def test_lightweight_cli_extracts_and_writes_normalized_report(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            payload, contents = _manifest_payload()
            archive = root / "update.zip"
            staging = root / "staging"
            report = root / "inspection.json"
            _write_archive(archive, payload, contents)
            stdout = io.StringIO()
            stderr = io.StringIO()

            with redirect_stdout(stdout), redirect_stderr(stderr):
                exit_code = main(
                    [
                        "inspect-archive",
                        "--archive",
                        str(archive),
                        "--staging-dir",
                        str(staging),
                        "--expected-version",
                        "0.1.0-rc.12",
                        "--expected-tag",
                        "windows-cuda-v0.1.0-rc.12",
                        "--json-out",
                        str(report),
                    ]
                )

            self.assertEqual(exit_code, 0, stderr.getvalue())
            normalized = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(normalized["manifest"]["version"], "0.1.0-rc.12")
            self.assertEqual(
                normalized["launcher"]["update_manifest_sha256"],
                normalized["manifest"]["sha256"],
            )
            self.assertEqual(
                normalized["payload_root"],
                str((staging / payload["archive_root"]).resolve()),
            )
            self.assertEqual(
                {item["path"] for item in normalized["digests"]},
                {UPDATE_MANIFEST_FILENAME, "launcher.dat", *contents},
            )

    def test_lightweight_cli_returns_nonzero_without_staging_untrusted_archive(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            payload, contents = _manifest_payload()
            archive = root / "update.zip"
            staging = root / "staging"
            report = root / "inspection.json"
            _write_archive(
                archive,
                payload,
                contents,
                launcher_overrides={"source_commit": "b" * 40},
            )
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                exit_code = main(
                    [
                        "inspect-archive",
                        "--archive",
                        str(archive),
                        "--staging-dir",
                        str(staging),
                        "--expected-version",
                        "0.1.0-rc.12",
                        "--expected-tag",
                        "windows-cuda-v0.1.0-rc.12",
                        "--json-out",
                        str(report),
                    ]
                )
            self.assertEqual(exit_code, 2)
            self.assertFalse(staging.exists())
            self.assertFalse(report.exists())


if __name__ == "__main__":
    unittest.main()
