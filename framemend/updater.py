"""Trust-boundary helpers for FrameMend Portable self-updates.

This module deliberately performs no network requests and imports only the
Python standard library.  A launcher or UI adapter may obtain GitHub release
JSON, but it must pass that data through the strict policy helpers here before
downloading or applying anything.

The updater owns only the lean application payload.  Persistent or downloaded
roots such as ``user_data``, ``models``, ``python``, and ``ffmpeg`` are never
valid update-manifest targets.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import unicodedata
import zipfile
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from functools import total_ordering
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import urlparse
from uuid import uuid4

PRODUCT = "framemend-portable"
REPOSITORY_OWNER = "andreipemberton"
REPOSITORY_NAME = "framemend-portable"
RELEASE_TAG_PREFIX = "windows-cuda-v"
PORTABLE_ARCHIVE_PREFIX = "FrameMend-Portable-Windows-CUDA-v"
PORTABLE_ARCHIVE_ROOT = "FrameMend"
UPDATE_MANIFEST_FILENAME = "UPDATE_MANIFEST.json"
LAUNCHER_METADATA_FILENAME = "launcher.dat"
UPDATE_MANIFEST_SCHEMA = 1
LAUNCHER_METADATA_SCHEMA = 1
UPDATE_STATE_SCHEMA = 1
UPDATER_SCHEMA = 2

CHANNEL_STABLE = "stable"
CHANNEL_PREVIEW = "preview"
UPDATE_CHANNELS = frozenset({CHANNEL_STABLE, CHANNEL_PREVIEW})

DEFAULT_MAX_ASSET_BYTES = 512 * 1024 * 1024
DEFAULT_MAX_ARCHIVE_ENTRIES = 1024
DEFAULT_MAX_EXPANDED_BYTES = 512 * 1024 * 1024
DEFAULT_MAX_FILE_BYTES = 256 * 1024 * 1024
MAX_UPDATE_MANIFEST_BYTES = 1024 * 1024
MAX_LAUNCHER_METADATA_BYTES = 64 * 1024
_HASH_CHUNK_BYTES = 1024 * 1024

# These roots contain user work, downloaded runtimes/models, build material,
# or developer state.  A lean application update must not modify them.
PRIVATE_INSTALL_ROOTS = frozenset(
    {
        ".git",
        ".fm-py",
        ".fmold",
        ".framemend-ffmpeg.installing",
        ".framemend-python.installing",
        ".idea",
        ".pytest_cache",
        ".ruff_cache",
        ".streamlit",
        ".venv",
        "data",
        "datasets",
        "dist",
        "ffmpeg",
        "gradio_outputs",
        "logs",
        "mds",
        "models",
        "output",
        "outputs",
        "python",
        "user_data",
        "version",
        "working_dir",
    }
)

_VERSION_RE = re.compile(
    r"^(?P<major>0|[1-9][0-9]*)\."
    r"(?P<minor>0|[1-9][0-9]*)\."
    r"(?P<patch>0|[1-9][0-9]*)"
    r"(?:-rc\.(?P<rc>0|[1-9][0-9]*))?$"
)
_SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")
_COMMIT_RE = re.compile(r"^(?:[0-9a-fA-F]{40}|[0-9a-fA-F]{64})$")
_WINDOWS_DRIVE_RE = re.compile(r"^[A-Za-z]:")
_WINDOWS_DEVICE_RE = re.compile(
    r"^(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?$",
    re.IGNORECASE,
)
_WINDOWS_INVALID_CHARS = frozenset('<>:"|?*')


class UpdateValidationError(ValueError):
    """Base class for rejected update metadata or payloads."""


class ReleasePolicyError(UpdateValidationError):
    """A GitHub release does not satisfy FrameMend's update policy."""


class UpdateStateError(UpdateValidationError):
    """Persistent updater state is malformed or unsafe."""


class UpdateManifestError(UpdateValidationError):
    """An update manifest is malformed or targets unsafe paths."""


class LauncherMetadataError(UpdateValidationError):
    """The install commit marker is malformed or disagrees with its manifest."""


class UpdateArchiveError(UpdateValidationError):
    """An update ZIP is malformed, unsafe, or inconsistent with its manifest."""


@total_ordering
@dataclass(frozen=True)
class FrameMendVersion:
    """The deliberately narrow version format accepted by FrameMend releases."""

    major: int
    minor: int
    patch: int
    rc: int | None = None

    @classmethod
    def parse(cls, value: str) -> FrameMendVersion:
        if not isinstance(value, str):
            raise ReleasePolicyError("FrameMend version must be a string")
        match = _VERSION_RE.fullmatch(value)
        if match is None:
            raise ReleasePolicyError(
                "FrameMend version must use MAJOR.MINOR.PATCH or "
                "MAJOR.MINOR.PATCH-rc.NUMBER"
            )
        return cls(
            major=int(match.group("major")),
            minor=int(match.group("minor")),
            patch=int(match.group("patch")),
            rc=int(match.group("rc")) if match.group("rc") is not None else None,
        )

    @property
    def is_prerelease(self) -> bool:
        return self.rc is not None

    def _sort_key(self) -> tuple[int, int, int, int, int]:
        # A final release sorts after every release candidate with the same
        # core version.
        return (
            self.major,
            self.minor,
            self.patch,
            1 if self.rc is None else 0,
            self.rc if self.rc is not None else 0,
        )

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, FrameMendVersion):
            return NotImplemented
        return self._sort_key() < other._sort_key()

    def __str__(self) -> str:
        base = f"{self.major}.{self.minor}.{self.patch}"
        return base if self.rc is None else f"{base}-rc.{self.rc}"


def parse_release_tag(tag_name: str) -> FrameMendVersion:
    """Parse an exact FrameMend Windows-CUDA release tag."""

    if not isinstance(tag_name, str) or not tag_name.startswith(
        RELEASE_TAG_PREFIX
    ):
        raise ReleasePolicyError("Release tag is not a FrameMend Windows-CUDA tag")
    return FrameMendVersion.parse(tag_name.removeprefix(RELEASE_TAG_PREFIX))


def release_tag_for(version: FrameMendVersion | str) -> str:
    parsed = _coerce_version(version)
    return f"{RELEASE_TAG_PREFIX}{parsed}"


def archive_root_for(version: FrameMendVersion | str) -> str:
    _coerce_version(version)
    return PORTABLE_ARCHIVE_ROOT


def asset_name_for(version: FrameMendVersion | str) -> str:
    parsed = _coerce_version(version)
    return f"{PORTABLE_ARCHIVE_PREFIX}{parsed}.zip"


def _coerce_version(value: FrameMendVersion | str) -> FrameMendVersion:
    if isinstance(value, FrameMendVersion):
        return value
    return FrameMendVersion.parse(value)


def _api_sha256(value: Any, *, error_type: type[UpdateValidationError]) -> str:
    if not isinstance(value, str) or not value.startswith("sha256:"):
        raise error_type("Expected a GitHub API sha256: digest")
    hexadecimal = value.removeprefix("sha256:")
    if _SHA256_RE.fullmatch(hexadecimal) is None:
        raise error_type("SHA-256 digest must contain exactly 64 hexadecimal digits")
    return hexadecimal.lower()


def _plain_sha256(value: Any, *, error_type: type[UpdateValidationError]) -> str:
    if not isinstance(value, str) or _SHA256_RE.fullmatch(value) is None:
        raise error_type("SHA-256 must contain exactly 64 hexadecimal digits")
    return value.lower()


def _positive_bounded_int(
    value: Any,
    *,
    maximum: int,
    label: str,
    error_type: type[UpdateValidationError],
    allow_zero: bool = False,
) -> int:
    minimum = 0 if allow_zero else 1
    if isinstance(value, bool) or not isinstance(value, int):
        raise error_type(f"{label} must be an integer")
    if not minimum <= value <= maximum:
        raise error_type(f"{label} must be between {minimum} and {maximum}")
    return value


@dataclass(frozen=True)
class ReleaseCandidate:
    """A published release whose exact ZIP satisfies the automatic policy."""

    version: FrameMendVersion
    tag_name: str
    prerelease: bool
    immutable: bool
    asset_name: str
    asset_size: int
    asset_digest: str
    browser_download_url: str
    html_url: str | None = None
    published_at: str | None = None


def validate_release_candidate(
    release: Mapping[str, Any],
    *,
    max_asset_bytes: int = DEFAULT_MAX_ASSET_BYTES,
) -> ReleaseCandidate:
    """Require an immutable release and its exact uploaded lean ZIP."""

    if not isinstance(release, Mapping):
        raise ReleasePolicyError("Release metadata must be a mapping")
    if release.get("draft") is not False:
        raise ReleasePolicyError("Draft releases are not automatic-update candidates")
    if release.get("immutable") is not True:
        raise ReleasePolicyError("Automatic updates require an immutable release")

    tag_name = release.get("tag_name")
    version = parse_release_tag(tag_name)
    prerelease = release.get("prerelease")
    if not isinstance(prerelease, bool):
        raise ReleasePolicyError("Release prerelease flag must be boolean")
    if prerelease != version.is_prerelease:
        raise ReleasePolicyError("Release prerelease flag disagrees with its tag")

    assets = release.get("assets")
    if not isinstance(assets, Sequence) or isinstance(assets, (str, bytes)):
        raise ReleasePolicyError("Release assets must be a list")
    expected_name = asset_name_for(version)
    matches = [
        asset
        for asset in assets
        if isinstance(asset, Mapping) and asset.get("name") == expected_name
    ]
    if len(matches) != 1:
        raise ReleasePolicyError(
            f"Release must contain exactly one asset named {expected_name}"
        )
    asset = matches[0]
    if asset.get("state") != "uploaded":
        raise ReleasePolicyError("Release ZIP is not in the uploaded state")
    asset_size = _positive_bounded_int(
        asset.get("size"),
        maximum=max_asset_bytes,
        label="Release ZIP size",
        error_type=ReleasePolicyError,
    )
    hexadecimal = _api_sha256(
        asset.get("digest"),
        error_type=ReleasePolicyError,
    )

    download_url = asset.get("browser_download_url")
    if not isinstance(download_url, str):
        raise ReleasePolicyError("Release ZIP download URL is missing")
    parsed_url = urlparse(download_url)
    expected_download_path = (
        f"/{REPOSITORY_OWNER}/{REPOSITORY_NAME}/releases/download/"
        f"{tag_name}/{expected_name}"
    )
    if (
        parsed_url.scheme != "https"
        or parsed_url.netloc != "github.com"
        or parsed_url.path != expected_download_path
        or parsed_url.params
        or parsed_url.query
        or parsed_url.fragment
    ):
        raise ReleasePolicyError(
            "Release ZIP URL must exactly match the FrameMend GitHub release asset"
        )

    html_url = release.get("html_url")
    if html_url is not None and not isinstance(html_url, str):
        raise ReleasePolicyError("Release page URL must be a string or null")
    published_at = release.get("published_at")
    if published_at is not None and not isinstance(published_at, str):
        raise ReleasePolicyError("Release publication time must be a string or null")

    return ReleaseCandidate(
        version=version,
        tag_name=tag_name,
        prerelease=prerelease,
        immutable=True,
        asset_name=expected_name,
        asset_size=asset_size,
        asset_digest=f"sha256:{hexadecimal}",
        browser_download_url=download_url,
        html_url=html_url,
        published_at=published_at,
    )


def select_update_release(
    releases: Iterable[Mapping[str, Any]],
    installed_version: FrameMendVersion | str,
    *,
    channel: str = CHANNEL_PREVIEW,
    skipped_version: FrameMendVersion | str | None = None,
    max_asset_bytes: int = DEFAULT_MAX_ASSET_BYTES,
) -> ReleaseCandidate | None:
    """Select the highest strictly newer release allowed by ``channel``.

    Malformed or mutable releases are ignored rather than allowed to block an
    older valid candidate.  Two policy-valid releases for the same version are
    ambiguous and therefore rejected.
    """

    if channel not in UPDATE_CHANNELS:
        raise ReleasePolicyError(f"Unknown update channel: {channel!r}")
    installed = _coerce_version(installed_version)
    skipped = _coerce_version(skipped_version) if skipped_version is not None else None
    candidates: dict[FrameMendVersion, ReleaseCandidate] = {}
    for release in releases:
        try:
            candidate = validate_release_candidate(
                release,
                max_asset_bytes=max_asset_bytes,
            )
        except ReleasePolicyError:
            continue
        if candidate.version <= installed or candidate.version == skipped:
            continue
        if channel == CHANNEL_STABLE and candidate.prerelease:
            continue
        if candidate.version in candidates:
            raise ReleasePolicyError(
                f"Multiple valid releases claim version {candidate.version}"
            )
        candidates[candidate.version] = candidate
    if not candidates:
        return None
    return candidates[max(candidates)]


def verify_asset_file(
    path: Path,
    expected_digest: str,
    *,
    expected_size: int | None = None,
) -> str:
    """Verify a downloaded asset against GitHub's API size and SHA-256."""

    expected_sha256 = _api_sha256(
        expected_digest,
        error_type=UpdateArchiveError,
    )
    asset = Path(path)
    if asset.is_symlink() or not asset.is_file():
        raise UpdateArchiveError("Downloaded update asset is not a regular file")
    before = asset.stat()
    if expected_size is not None:
        required_size = _positive_bounded_int(
            expected_size,
            maximum=DEFAULT_MAX_ASSET_BYTES,
            label="Expected asset size",
            error_type=UpdateArchiveError,
        )
        if before.st_size != required_size:
            raise UpdateArchiveError("Downloaded update asset size does not match")
    digest = _sha256_file(asset)
    after = asset.stat()
    if (
        before.st_size != after.st_size
        or before.st_mtime_ns != after.st_mtime_ns
        or before.st_ctime_ns != after.st_ctime_ns
    ):
        raise UpdateArchiveError("Downloaded update asset changed while hashing")
    if digest != expected_sha256:
        raise UpdateArchiveError("Downloaded update asset SHA-256 does not match")
    return digest


def default_update_state() -> dict[str, Any]:
    """Return a new, JSON-compatible updater-preference document."""

    return {
        "schema": UPDATE_STATE_SCHEMA,
        "automatic_checks": True,
        "channel": CHANNEL_PREVIEW,
        "etag": None,
        "last_checked_at": None,
        "skipped_version": None,
    }


def _optional_bounded_string(
    value: Any,
    *,
    label: str,
    maximum: int,
    error_type: type[UpdateValidationError],
) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str) or not value or len(value) > maximum:
        raise error_type(f"{label} must be null or a non-empty bounded string")
    if any(ord(character) < 32 for character in value):
        raise error_type(f"{label} contains control characters")
    return value


def validate_update_state(payload: Mapping[str, Any]) -> dict[str, Any]:
    """Return normalized updater state or reject unknown/unsafe data."""

    if not isinstance(payload, Mapping):
        raise UpdateStateError("Update state must be a JSON object")
    allowed = frozenset(default_update_state())
    unknown = set(payload) - allowed
    if unknown:
        raise UpdateStateError(f"Unknown update-state keys: {sorted(unknown)}")
    state = {**default_update_state(), **dict(payload)}
    if state["schema"] != UPDATE_STATE_SCHEMA:
        raise UpdateStateError("Unsupported update-state schema")
    if not isinstance(state["automatic_checks"], bool):
        raise UpdateStateError("automatic_checks must be boolean")
    if state["channel"] not in UPDATE_CHANNELS:
        raise UpdateStateError("Update channel must be stable or preview")
    state["etag"] = _optional_bounded_string(
        state["etag"],
        label="ETag",
        maximum=512,
        error_type=UpdateStateError,
    )
    checked_at = _optional_bounded_string(
        state["last_checked_at"],
        label="last_checked_at",
        maximum=64,
        error_type=UpdateStateError,
    )
    if checked_at is not None:
        try:
            parsed = datetime.fromisoformat(checked_at)
        except ValueError as exc:
            raise UpdateStateError("last_checked_at is not ISO-8601") from exc
        if parsed.tzinfo is None:
            raise UpdateStateError("last_checked_at must include a UTC offset")
    state["last_checked_at"] = checked_at
    skipped = state["skipped_version"]
    if skipped is not None:
        if not isinstance(skipped, str):
            raise UpdateStateError("skipped_version must be a string or null")
        try:
            state["skipped_version"] = str(FrameMendVersion.parse(skipped))
        except ReleasePolicyError as exc:
            raise UpdateStateError("skipped_version is invalid") from exc
    return state


def load_update_state(path: Path) -> dict[str, Any]:
    """Load updater state; a missing file yields conservative defaults."""

    state_path = Path(path)
    if not state_path.exists():
        return default_update_state()
    if state_path.is_symlink() or not state_path.is_file():
        raise UpdateStateError("Update-state path is not a regular file")
    try:
        payload = _strict_json_loads(state_path.read_bytes(), UpdateStateError)
    except OSError as exc:
        raise UpdateStateError(f"Could not read update state: {exc}") from exc
    return validate_update_state(payload)


def write_update_state(path: Path, payload: Mapping[str, Any]) -> Path:
    """Validate and atomically persist updater state beside its destination."""

    normalized = validate_update_state(payload)
    state_path = Path(path)
    state_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = state_path.with_name(f".{state_path.name}.{uuid4().hex}.tmp")
    encoded = (json.dumps(normalized, indent=2, sort_keys=True) + "\n").encode(
        "utf-8"
    )
    try:
        with temporary.open("xb") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, state_path)
    finally:
        temporary.unlink(missing_ok=True)
    return state_path


@dataclass(frozen=True)
class ManifestFile:
    path: str
    size: int
    sha256: str


@dataclass(frozen=True)
class UpdateManifest:
    schema: int
    product: str
    version: FrameMendVersion
    release_tag: str
    source_commit: str
    archive_root: str
    minimum_updater_schema: int
    files: tuple[ManifestFile, ...]
    delete: tuple[str, ...]

    @property
    def files_by_path(self) -> dict[str, ManifestFile]:
        return {_path_key(item.path): item for item in self.files}


@dataclass(frozen=True)
class LauncherMetadata:
    schema: int
    product: str
    application_version: FrameMendVersion
    release_tag: str
    source_commit: str
    update_manifest_sha256: str
    updater_schema: int


def _safe_windows_relative_path(
    value: Any,
    *,
    error_type: type[UpdateValidationError],
    private_roots: bool,
) -> str:
    if not isinstance(value, str) or not value:
        raise error_type("Update path must be a non-empty string")
    if len(value) > 1024:
        raise error_type("Update path is too long")
    if value.startswith(("/", "\\")) or _WINDOWS_DRIVE_RE.match(value):
        raise error_type(f"Update path must be relative: {value!r}")
    if "\\" in value:
        raise error_type(f"Update path must use forward slashes: {value!r}")
    if any(ord(character) < 32 for character in value):
        raise error_type(f"Update path contains control characters: {value!r}")
    if any(character in _WINDOWS_INVALID_CHARS for character in value):
        raise error_type(f"Update path contains Windows-special characters: {value!r}")
    components = value.split("/")
    if any(not component or component in {".", ".."} for component in components):
        raise error_type(f"Update path contains an unsafe component: {value!r}")
    for component in components:
        if len(component) > 255:
            raise error_type(f"Update path component is too long: {value!r}")
        if component.endswith((".", " ")):
            raise error_type(
                f"Update path component ends in a dot or space: {value!r}"
            )
        if _WINDOWS_DEVICE_RE.fullmatch(component):
            raise error_type(f"Update path uses a Windows device name: {value!r}")
    normalized = PurePosixPath(*components).as_posix()
    if normalized != value:
        raise error_type(f"Update path is not in canonical form: {value!r}")
    first_component = components[0].casefold()
    if private_roots and (
        first_component in PRIVATE_INSTALL_ROOTS
        or first_component.startswith(("python.previous.", "ffmpeg.previous."))
    ):
        raise error_type(f"Update path targets a private root: {value!r}")
    return normalized


def _path_key(value: str) -> str:
    return unicodedata.normalize("NFC", value).casefold()


def _paths_conflict(first: str, second: str) -> bool:
    """Return whether either Windows path is the other's file ancestor."""

    first_key = _path_key(first)
    second_key = _path_key(second)
    return (
        first_key == second_key
        or first_key.startswith(second_key + "/")
        or second_key.startswith(first_key + "/")
    )


def validate_update_manifest(
    payload: Mapping[str, Any],
    *,
    expected_version: FrameMendVersion | str | None = None,
    expected_tag: str | None = None,
) -> UpdateManifest:
    """Validate an exact, lean FrameMend update manifest."""

    if not isinstance(payload, Mapping):
        raise UpdateManifestError("Update manifest must be a JSON object")
    required = {
        "schema",
        "product",
        "version",
        "release_tag",
        "source_commit",
        "archive_root",
        "minimum_updater_schema",
        "files",
        "delete",
    }
    if set(payload) != required:
        missing = sorted(required - set(payload))
        unknown = sorted(set(payload) - required)
        raise UpdateManifestError(
            f"Update-manifest keys mismatch; missing={missing}, unknown={unknown}"
        )
    if payload["schema"] != UPDATE_MANIFEST_SCHEMA:
        raise UpdateManifestError("Unsupported update-manifest schema")
    if payload["product"] != PRODUCT:
        raise UpdateManifestError("Update manifest is for another product")
    try:
        version = FrameMendVersion.parse(payload["version"])
    except ReleasePolicyError as exc:
        raise UpdateManifestError("Update-manifest version is invalid") from exc
    release_tag = payload["release_tag"]
    if release_tag != release_tag_for(version):
        raise UpdateManifestError("Update-manifest tag disagrees with its version")
    if expected_version is not None and version != _coerce_version(expected_version):
        raise UpdateManifestError("Update manifest is for an unexpected version")
    if expected_tag is not None and release_tag != expected_tag:
        raise UpdateManifestError("Update manifest is for an unexpected release tag")
    source_commit = payload["source_commit"]
    if not isinstance(source_commit, str) or _COMMIT_RE.fullmatch(source_commit) is None:
        raise UpdateManifestError("source_commit must be a 40- or 64-digit hash")
    archive_root = payload["archive_root"]
    if archive_root != archive_root_for(version):
        raise UpdateManifestError("Update-manifest archive root is not canonical")
    minimum_schema = _positive_bounded_int(
        payload["minimum_updater_schema"],
        maximum=UPDATER_SCHEMA,
        label="minimum_updater_schema",
        error_type=UpdateManifestError,
    )
    if minimum_schema != UPDATER_SCHEMA:
        raise UpdateManifestError(
            "Update manifest requires an obsolete updater capability"
        )

    raw_files = payload["files"]
    if not isinstance(raw_files, Sequence) or isinstance(raw_files, (str, bytes)):
        raise UpdateManifestError("Update-manifest files must be a list")
    if not raw_files or len(raw_files) > DEFAULT_MAX_ARCHIVE_ENTRIES:
        raise UpdateManifestError("Update-manifest file count is outside limits")
    files: list[ManifestFile] = []
    file_keys: set[str] = set()
    for raw_file in raw_files:
        if not isinstance(raw_file, Mapping) or set(raw_file) != {
            "path",
            "size",
            "sha256",
        }:
            raise UpdateManifestError("Each manifest file needs path, size, sha256")
        path = _safe_windows_relative_path(
            raw_file["path"],
            error_type=UpdateManifestError,
            private_roots=True,
        )
        if _path_key(path) in {
            _path_key(UPDATE_MANIFEST_FILENAME),
            _path_key(LAUNCHER_METADATA_FILENAME),
        }:
            raise UpdateManifestError(
                "Manifest and launcher metadata cannot appear in the file list"
            )
        key = _path_key(path)
        if key in file_keys:
            raise UpdateManifestError("Manifest has case-insensitive duplicate files")
        if any(_paths_conflict(path, existing.path) for existing in files):
            raise UpdateManifestError("Manifest has a file/parent path collision")
        file_keys.add(key)
        size = _positive_bounded_int(
            raw_file["size"],
            maximum=DEFAULT_MAX_FILE_BYTES,
            label=f"Size for {path}",
            error_type=UpdateManifestError,
            allow_zero=True,
        )
        digest = _plain_sha256(
            raw_file["sha256"],
            error_type=UpdateManifestError,
        )
        files.append(ManifestFile(path=path, size=size, sha256=digest))

    raw_delete = payload["delete"]
    if not isinstance(raw_delete, Sequence) or isinstance(raw_delete, (str, bytes)):
        raise UpdateManifestError("Update-manifest delete must be a list")
    if len(raw_delete) > DEFAULT_MAX_ARCHIVE_ENTRIES:
        raise UpdateManifestError("Update-manifest delete count is outside limits")
    deleted: list[str] = []
    delete_keys: set[str] = set()
    for raw_path in raw_delete:
        path = _safe_windows_relative_path(
            raw_path,
            error_type=UpdateManifestError,
            private_roots=True,
        )
        if any(
            _paths_conflict(path, special)
            for special in (UPDATE_MANIFEST_FILENAME, LAUNCHER_METADATA_FILENAME)
        ):
            raise UpdateManifestError(
                "A deletion path cannot target update metadata"
            )
        key = _path_key(path)
        if any(_paths_conflict(path, item.path) for item in files):
            raise UpdateManifestError(
                "A deletion path cannot overlap an installed file"
            )
        if key in delete_keys:
            raise UpdateManifestError("Manifest has duplicate deletion paths")
        if any(_paths_conflict(path, existing) for existing in deleted):
            raise UpdateManifestError("Manifest has overlapping deletion paths")
        delete_keys.add(key)
        deleted.append(path)

    return UpdateManifest(
        schema=UPDATE_MANIFEST_SCHEMA,
        product=PRODUCT,
        version=version,
        release_tag=release_tag,
        source_commit=source_commit.lower(),
        archive_root=archive_root,
        minimum_updater_schema=minimum_schema,
        files=tuple(files),
        delete=tuple(deleted),
    )


def load_update_manifest(
    path: Path,
    *,
    expected_version: FrameMendVersion | str | None = None,
    expected_tag: str | None = None,
) -> UpdateManifest:
    manifest_path = Path(path)
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise UpdateManifestError("Update manifest is not a regular file")
    if manifest_path.stat().st_size > MAX_UPDATE_MANIFEST_BYTES:
        raise UpdateManifestError("Update manifest is too large")
    try:
        payload = _strict_json_loads(
            manifest_path.read_bytes(),
            UpdateManifestError,
        )
    except OSError as exc:
        raise UpdateManifestError(f"Could not read update manifest: {exc}") from exc
    return validate_update_manifest(
        payload,
        expected_version=expected_version,
        expected_tag=expected_tag,
    )


def validate_launcher_metadata(
    payload: Mapping[str, Any],
    *,
    manifest: UpdateManifest,
    manifest_sha256: str,
) -> LauncherMetadata:
    """Validate ``launcher.dat`` as the manifest's exact install marker."""

    if not isinstance(payload, Mapping):
        raise LauncherMetadataError("Launcher metadata must be a JSON object")
    required = {
        "schema",
        "product",
        "application_version",
        "release_tag",
        "source_commit",
        "update_manifest_sha256",
        "updater_schema",
    }
    if set(payload) != required:
        missing = sorted(required - set(payload))
        unknown = sorted(set(payload) - required)
        raise LauncherMetadataError(
            f"Launcher-metadata keys mismatch; missing={missing}, unknown={unknown}"
        )
    if payload["schema"] != LAUNCHER_METADATA_SCHEMA:
        raise LauncherMetadataError("Unsupported launcher-metadata schema")
    if payload["product"] != PRODUCT:
        raise LauncherMetadataError("Launcher metadata is for another product")
    try:
        version = FrameMendVersion.parse(payload["application_version"])
    except ReleasePolicyError as exc:
        raise LauncherMetadataError("Launcher application_version is invalid") from exc
    if version != manifest.version:
        raise LauncherMetadataError("Launcher version disagrees with update manifest")
    release_tag = payload["release_tag"]
    if release_tag != manifest.release_tag or release_tag != release_tag_for(version):
        raise LauncherMetadataError("Launcher tag disagrees with update manifest")
    source_commit = payload["source_commit"]
    if not isinstance(source_commit, str) or _COMMIT_RE.fullmatch(source_commit) is None:
        raise LauncherMetadataError("Launcher source_commit is invalid")
    if source_commit.casefold() != manifest.source_commit.casefold():
        raise LauncherMetadataError("Launcher commit disagrees with update manifest")
    expected_manifest_sha256 = _plain_sha256(
        manifest_sha256,
        error_type=LauncherMetadataError,
    )
    recorded_manifest_sha256 = _plain_sha256(
        payload["update_manifest_sha256"],
        error_type=LauncherMetadataError,
    )
    if recorded_manifest_sha256 != expected_manifest_sha256:
        raise LauncherMetadataError("Launcher manifest SHA-256 does not match")
    updater_schema = _positive_bounded_int(
        payload["updater_schema"],
        maximum=UPDATER_SCHEMA,
        label="Launcher updater_schema",
        error_type=LauncherMetadataError,
    )
    if updater_schema < manifest.minimum_updater_schema:
        raise LauncherMetadataError(
            "Launcher updater_schema is older than the manifest requires"
        )
    return LauncherMetadata(
        schema=LAUNCHER_METADATA_SCHEMA,
        product=PRODUCT,
        application_version=version,
        release_tag=release_tag,
        source_commit=source_commit.lower(),
        update_manifest_sha256=recorded_manifest_sha256,
        updater_schema=updater_schema,
    )


def load_launcher_metadata(
    path: Path,
    *,
    manifest: UpdateManifest,
    manifest_sha256: str,
) -> LauncherMetadata:
    metadata_path = Path(path)
    if metadata_path.is_symlink() or not metadata_path.is_file():
        raise LauncherMetadataError("Launcher metadata is not a regular file")
    if metadata_path.stat().st_size > MAX_LAUNCHER_METADATA_BYTES:
        raise LauncherMetadataError("Launcher metadata is too large")
    try:
        payload = _strict_json_loads(
            metadata_path.read_bytes(),
            LauncherMetadataError,
        )
    except OSError as exc:
        raise LauncherMetadataError(f"Could not read launcher metadata: {exc}") from exc
    return validate_launcher_metadata(
        payload,
        manifest=manifest,
        manifest_sha256=manifest_sha256,
    )


@dataclass(frozen=True)
class ArchiveLimits:
    max_entries: int = DEFAULT_MAX_ARCHIVE_ENTRIES
    max_expanded_bytes: int = DEFAULT_MAX_EXPANDED_BYTES
    max_file_bytes: int = DEFAULT_MAX_FILE_BYTES

    def __post_init__(self) -> None:
        for name, value in (
            ("max_entries", self.max_entries),
            ("max_expanded_bytes", self.max_expanded_bytes),
            ("max_file_bytes", self.max_file_bytes),
        ):
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"{name} must be a positive integer")


@dataclass(frozen=True)
class ArchiveInventory:
    manifest: UpdateManifest
    manifest_sha256: str
    launcher: LauncherMetadata
    launcher_sha256: str
    entry_count: int
    expanded_bytes: int
    file_digests: tuple[tuple[str, str], ...]

    @property
    def digests_by_path(self) -> dict[str, str]:
        return dict(self.file_digests)


def _strict_json_loads(
    raw: bytes,
    error_type: type[UpdateValidationError],
) -> Any:
    if raw.startswith(b"\xef\xbb\xbf"):
        raise error_type("JSON must be UTF-8 without a byte-order mark")

    def reject_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise error_type(f"JSON contains duplicate key {key!r}")
            result[key] = value
        return result

    try:
        text = raw.decode("utf-8", errors="strict")
        return json.loads(text, object_pairs_hook=reject_duplicates)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise error_type("JSON is not valid strict UTF-8 JSON") from exc


def _zip_entry_mode_is_safe(info: zipfile.ZipInfo) -> bool:
    unix_mode = (info.external_attr >> 16) & 0xFFFF
    file_type = stat.S_IFMT(unix_mode)
    return file_type in {0, stat.S_IFREG, stat.S_IFDIR}


def _is_reparse_path(path: Path) -> bool:
    if path.is_symlink():
        return True
    is_junction = getattr(path, "is_junction", None)
    return bool(is_junction is not None and is_junction())


def _read_zip_member(
    archive: zipfile.ZipFile,
    info: zipfile.ZipInfo,
    *,
    maximum: int,
) -> tuple[bytes, str]:
    digest = hashlib.sha256()
    chunks: list[bytes] = []
    total = 0
    with archive.open(info, "r") as source:
        while True:
            chunk = source.read(_HASH_CHUNK_BYTES)
            if not chunk:
                break
            total += len(chunk)
            if total > maximum:
                raise UpdateArchiveError(f"Archive member is too large: {info.filename}")
            digest.update(chunk)
            chunks.append(chunk)
    if total != info.file_size:
        raise UpdateArchiveError(f"Archive member size changed: {info.filename}")
    return b"".join(chunks), digest.hexdigest()


def _hash_zip_member(
    archive: zipfile.ZipFile,
    info: zipfile.ZipInfo,
    *,
    maximum: int,
) -> str:
    digest = hashlib.sha256()
    total = 0
    with archive.open(info, "r") as source:
        while True:
            chunk = source.read(_HASH_CHUNK_BYTES)
            if not chunk:
                break
            total += len(chunk)
            if total > maximum:
                raise UpdateArchiveError(f"Archive member is too large: {info.filename}")
            digest.update(chunk)
    if total != info.file_size:
        raise UpdateArchiveError(f"Archive member size changed: {info.filename}")
    return digest.hexdigest()


def _validate_zip_structure(
    archive: zipfile.ZipFile,
    limits: ArchiveLimits,
) -> tuple[
    list[tuple[zipfile.ZipInfo, str, bool]],
    int,
    str,
    zipfile.ZipInfo,
    zipfile.ZipInfo,
]:
    infos = archive.infolist()
    if not infos or len(infos) > limits.max_entries:
        raise UpdateArchiveError("Archive entry count is outside limits")
    normalized: list[tuple[zipfile.ZipInfo, str, bool]] = []
    keys: set[str] = set()
    file_paths: list[str] = []
    expanded = 0
    roots: set[str] = set()
    manifest_infos: list[zipfile.ZipInfo] = []
    launcher_infos: list[zipfile.ZipInfo] = []
    for info in infos:
        if info.flag_bits & 0x1:
            raise UpdateArchiveError("Encrypted ZIP entries are not supported")
        if not _zip_entry_mode_is_safe(info):
            raise UpdateArchiveError(f"Archive contains a link or special file: {info.filename}")
        is_directory = info.is_dir() or info.filename.endswith("/")
        raw_name = info.filename[:-1] if is_directory else info.filename
        name = _safe_windows_relative_path(
            raw_name,
            error_type=UpdateArchiveError,
            private_roots=False,
        )
        key = _path_key(name)
        if key in keys:
            raise UpdateArchiveError("Archive has case-insensitive duplicate paths")
        keys.add(key)
        parts = name.split("/")
        roots.add(parts[0])
        if not is_directory and len(parts) < 2:
            raise UpdateArchiveError("Archive files must be below one archive root")
        if is_directory:
            if info.file_size != 0:
                raise UpdateArchiveError("Archive directory entry has file content")
        else:
            if any(_paths_conflict(name, existing) for existing in file_paths):
                raise UpdateArchiveError("Archive has a file/parent path collision")
            file_paths.append(name)
            if info.file_size < 0 or info.file_size > limits.max_file_bytes:
                raise UpdateArchiveError(f"Archive member is too large: {name}")
            expanded += info.file_size
            if expanded > limits.max_expanded_bytes:
                raise UpdateArchiveError("Archive expanded size exceeds the limit")
            if len(parts) == 2 and parts[1] == UPDATE_MANIFEST_FILENAME:
                manifest_infos.append(info)
            if len(parts) == 2 and parts[1] == LAUNCHER_METADATA_FILENAME:
                launcher_infos.append(info)
        normalized.append((info, name, is_directory))
    if len(roots) != 1:
        raise UpdateArchiveError("Archive must contain exactly one top-level root")
    if len(manifest_infos) != 1:
        raise UpdateArchiveError("Archive must contain exactly one update manifest")
    if len(launcher_infos) != 1:
        raise UpdateArchiveError("Archive must contain exactly one launcher.dat")
    return (
        normalized,
        expanded,
        roots.pop(),
        manifest_infos[0],
        launcher_infos[0],
    )


def inspect_update_archive(
    path: Path,
    *,
    expected_version: FrameMendVersion | str | None = None,
    expected_tag: str | None = None,
    limits: ArchiveLimits | None = None,
) -> ArchiveInventory:
    """Inventory and hash a ZIP without extracting it."""

    archive_path = Path(path)
    if archive_path.is_symlink() or not archive_path.is_file():
        raise UpdateArchiveError("Update archive is not a regular file")
    selected_limits = limits or ArchiveLimits()
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            (
                normalized,
                expanded,
                root,
                manifest_info,
                launcher_info,
            ) = _validate_zip_structure(archive, selected_limits)
            if manifest_info.file_size > MAX_UPDATE_MANIFEST_BYTES:
                raise UpdateArchiveError("Update manifest is too large")
            raw_manifest, manifest_digest = _read_zip_member(
                archive,
                manifest_info,
                maximum=MAX_UPDATE_MANIFEST_BYTES,
            )
            manifest_payload = _strict_json_loads(raw_manifest, UpdateManifestError)
            manifest = validate_update_manifest(
                manifest_payload,
                expected_version=expected_version,
                expected_tag=expected_tag,
            )
            if root != manifest.archive_root:
                raise UpdateArchiveError("Archive root disagrees with update manifest")
            if launcher_info.file_size > MAX_LAUNCHER_METADATA_BYTES:
                raise UpdateArchiveError("launcher.dat is too large")
            raw_launcher, launcher_digest = _read_zip_member(
                archive,
                launcher_info,
                maximum=MAX_LAUNCHER_METADATA_BYTES,
            )
            launcher_payload = _strict_json_loads(
                raw_launcher,
                LauncherMetadataError,
            )
            launcher = validate_launcher_metadata(
                launcher_payload,
                manifest=manifest,
                manifest_sha256=manifest_digest,
            )

            actual_files: dict[str, tuple[zipfile.ZipInfo, str]] = {}
            actual_directories: set[str] = set()
            for info, name, is_directory in normalized:
                parts = name.split("/")
                if parts[0] != manifest.archive_root:
                    raise UpdateArchiveError("Archive contains an unexpected root")
                if len(parts) == 1:
                    if not is_directory:
                        raise UpdateArchiveError("Archive root must be a directory")
                    actual_directories.add("")
                    continue
                relative = "/".join(parts[1:])
                _safe_windows_relative_path(
                    relative,
                    error_type=UpdateArchiveError,
                    private_roots=True,
                )
                if is_directory:
                    actual_directories.add(_path_key(relative))
                else:
                    actual_files[_path_key(relative)] = (info, relative)

            expected_files = manifest.files_by_path
            manifest_key = _path_key(UPDATE_MANIFEST_FILENAME)
            launcher_key = _path_key(LAUNCHER_METADATA_FILENAME)
            if set(actual_files) != set(expected_files) | {
                manifest_key,
                launcher_key,
            }:
                raise UpdateArchiveError(
                    "Archive files do not exactly match the update manifest"
                )
            expected_directories = {""}
            for relative in [
                UPDATE_MANIFEST_FILENAME,
                LAUNCHER_METADATA_FILENAME,
                *[item.path for item in manifest.files],
            ]:
                parts = relative.split("/")[:-1]
                for index in range(1, len(parts) + 1):
                    expected_directories.add(_path_key("/".join(parts[:index])))
            if not actual_directories <= expected_directories:
                raise UpdateArchiveError("Archive contains an unlisted directory")

            digests: list[tuple[str, str]] = [
                (UPDATE_MANIFEST_FILENAME, manifest_digest),
                (LAUNCHER_METADATA_FILENAME, launcher_digest),
            ]
            for key, expected in expected_files.items():
                info, relative = actual_files[key]
                if relative != expected.path:
                    raise UpdateArchiveError(
                        f"Archive path spelling disagrees for {expected.path}"
                    )
                if info.file_size != expected.size:
                    raise UpdateArchiveError(
                        f"Archive size disagrees for {expected.path}"
                    )
                digest = _hash_zip_member(
                    archive,
                    info,
                    maximum=selected_limits.max_file_bytes,
                )
                if digest != expected.sha256:
                    raise UpdateArchiveError(
                        f"Archive SHA-256 disagrees for {expected.path}"
                    )
                digests.append((relative, digest))
    except zipfile.BadZipFile as exc:
        raise UpdateArchiveError("Update archive is corrupt") from exc
    return ArchiveInventory(
        manifest=manifest,
        manifest_sha256=manifest_digest,
        launcher=launcher,
        launcher_sha256=launcher_digest,
        entry_count=len(normalized),
        expanded_bytes=expanded,
        file_digests=tuple(digests),
    )


def extract_verified_update(
    archive_path: Path,
    destination: Path,
    *,
    expected_version: FrameMendVersion | str | None = None,
    expected_tag: str | None = None,
    limits: ArchiveLimits | None = None,
) -> Path:
    """Extract a fully inventoried update into a new disposable directory."""

    selected_limits = limits or ArchiveLimits()
    inventory = inspect_update_archive(
        archive_path,
        expected_version=expected_version,
        expected_tag=expected_tag,
        limits=selected_limits,
    )
    target = Path(destination)
    if target.exists() or target.is_symlink():
        raise UpdateArchiveError("Update extraction destination must not exist")
    target.parent.mkdir(parents=True, exist_ok=True)
    if any(_is_reparse_path(parent) for parent in (target.parent, *target.parents)):
        raise UpdateArchiveError("Update extraction path contains a reparse point")
    target.mkdir()
    expected_digests = inventory.digests_by_path
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            normalized, _, root, _, _ = _validate_zip_structure(
                archive,
                selected_limits,
            )
            if root != inventory.manifest.archive_root:
                raise UpdateArchiveError("Archive changed before extraction")
            for info, name, is_directory in normalized:
                output = target.joinpath(*name.split("/"))
                resolved = output.resolve(strict=False)
                try:
                    resolved.relative_to(target.resolve())
                except ValueError as exc:
                    raise UpdateArchiveError("Archive extraction escaped staging") from exc
                if is_directory:
                    output.mkdir(parents=True, exist_ok=True)
                    continue
                output.parent.mkdir(parents=True, exist_ok=True)
                relative = "/".join(name.split("/")[1:])
                if relative not in expected_digests:
                    raise UpdateArchiveError("Archive changed before extraction")
                digest = hashlib.sha256()
                total = 0
                with archive.open(info, "r") as source, output.open("xb") as sink:
                    while True:
                        chunk = source.read(_HASH_CHUNK_BYTES)
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > selected_limits.max_file_bytes:
                            raise UpdateArchiveError(
                                f"Archive member expanded beyond its limit: {relative}"
                            )
                        sink.write(chunk)
                        digest.update(chunk)
                    sink.flush()
                    os.fsync(sink.fileno())
                if total != info.file_size:
                    raise UpdateArchiveError(
                        f"Extracted size disagrees for {relative}"
                    )
                if digest.hexdigest() != expected_digests[relative]:
                    raise UpdateArchiveError(
                        f"Extracted SHA-256 disagrees for {relative}"
                    )
        payload_root = target / inventory.manifest.archive_root
        verify_extracted_payload(payload_root, inventory.manifest)
        return payload_root
    except BaseException:
        shutil.rmtree(target, ignore_errors=True)
        raise


def verify_extracted_payload(root: Path, manifest: UpdateManifest) -> None:
    """Require an extracted tree to contain only the declared, hashed payload."""

    payload_root = Path(root)
    if _is_reparse_path(payload_root) or not payload_root.is_dir():
        raise UpdateArchiveError("Extracted payload root is not a regular directory")
    actual: dict[str, Path] = {}
    for directory, directory_names, file_names in os.walk(
        payload_root,
        topdown=True,
        followlinks=False,
    ):
        directory_path = Path(directory)
        for name in list(directory_names):
            child = directory_path / name
            if _is_reparse_path(child):
                raise UpdateArchiveError("Extracted payload contains a reparse point")
        for name in file_names:
            child = directory_path / name
            if _is_reparse_path(child) or not child.is_file():
                raise UpdateArchiveError("Extracted payload contains a special file")
            relative = child.relative_to(payload_root).as_posix()
            _safe_windows_relative_path(
                relative,
                error_type=UpdateArchiveError,
                private_roots=True,
            )
            key = _path_key(relative)
            if key in actual:
                raise UpdateArchiveError("Extracted payload has duplicate file paths")
            actual[key] = child
    expected = manifest.files_by_path
    manifest_key = _path_key(UPDATE_MANIFEST_FILENAME)
    launcher_key = _path_key(LAUNCHER_METADATA_FILENAME)
    if set(actual) != set(expected) | {manifest_key, launcher_key}:
        raise UpdateArchiveError("Extracted files do not exactly match the manifest")
    raw_manifest = actual[manifest_key].read_bytes()
    manifest_sha256 = hashlib.sha256(raw_manifest).hexdigest()
    loaded = load_update_manifest(
        actual[manifest_key],
        expected_version=manifest.version,
        expected_tag=manifest.release_tag,
    )
    if loaded != manifest:
        raise UpdateArchiveError("Extracted update manifest changed")
    load_launcher_metadata(
        actual[launcher_key],
        manifest=manifest,
        manifest_sha256=manifest_sha256,
    )
    for key, item in expected.items():
        path = actual[key]
        if path.stat().st_size != item.size or _sha256_file(path) != item.sha256:
            raise UpdateArchiveError(f"Extracted file verification failed: {item.path}")


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(_HASH_CHUNK_BYTES), b""):
            digest.update(chunk)
    return digest.hexdigest()


def archive_report(
    inventory: ArchiveInventory,
    *,
    archive_path: Path,
    payload_root: Path,
) -> dict[str, Any]:
    """Return the normalized handoff document consumed by the Windows helper."""

    manifest = inventory.manifest
    launcher = inventory.launcher
    return {
        "schema": 1,
        "archive": str(Path(archive_path).resolve()),
        "payload_root": str(Path(payload_root).resolve()),
        "entry_count": inventory.entry_count,
        "expanded_bytes": inventory.expanded_bytes,
        "manifest": {
            "schema": manifest.schema,
            "product": manifest.product,
            "version": str(manifest.version),
            "release_tag": manifest.release_tag,
            "source_commit": manifest.source_commit,
            "archive_root": manifest.archive_root,
            "minimum_updater_schema": manifest.minimum_updater_schema,
            "sha256": inventory.manifest_sha256,
            "files": [
                {
                    "path": item.path,
                    "size": item.size,
                    "sha256": item.sha256,
                }
                for item in manifest.files
            ],
            "delete": list(manifest.delete),
        },
        "launcher": {
            "schema": launcher.schema,
            "product": launcher.product,
            "application_version": str(launcher.application_version),
            "release_tag": launcher.release_tag,
            "source_commit": launcher.source_commit,
            "updater_schema": launcher.updater_schema,
            "update_manifest_sha256": launcher.update_manifest_sha256,
            "sha256": inventory.launcher_sha256,
        },
        "digests": [
            {"path": path, "sha256": digest}
            for path, digest in inventory.file_digests
        ],
    }


def _write_atomic_json(path: Path, payload: Mapping[str, Any]) -> Path:
    output = Path(path)
    if output.is_symlink():
        raise UpdateArchiveError("JSON output path must not be a symbolic link")
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f".{output.name}.{uuid4().hex}.tmp")
    encoded = (json.dumps(payload, indent=2, sort_keys=True) + "\n").encode(
        "utf-8"
    )
    try:
        with temporary.open("xb") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, output)
    finally:
        temporary.unlink(missing_ok=True)
    return output


def _cli_parser():
    import argparse

    parser = argparse.ArgumentParser(
        prog="python -m framemend.updater",
        description="Validate and stage a FrameMend Portable update archive.",
    )
    subcommands = parser.add_subparsers(dest="command", required=True)
    inspect_parser = subcommands.add_parser(
        "inspect-archive",
        help="strictly inspect, hash, extract, and re-verify an update ZIP",
    )
    inspect_parser.add_argument("--archive", type=Path, required=True)
    inspect_parser.add_argument("--staging-dir", type=Path, required=True)
    inspect_parser.add_argument("--expected-version", required=True)
    inspect_parser.add_argument("--expected-tag", required=True)
    inspect_parser.add_argument("--json-out", type=Path, required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the lightweight archive-inspection CLI."""

    import sys

    parser = _cli_parser()
    arguments = parser.parse_args(argv)
    if arguments.command != "inspect-archive":  # pragma: no cover - argparse
        parser.error("unknown command")
    staging_created = False
    try:
        staging = arguments.staging_dir.resolve(strict=False)
        json_output = arguments.json_out.resolve(strict=False)
        try:
            json_output.relative_to(staging)
        except ValueError:
            pass
        else:
            raise UpdateArchiveError(
                "--json-out must be outside the disposable staging directory"
            )
        payload_root = extract_verified_update(
            arguments.archive,
            arguments.staging_dir,
            expected_version=arguments.expected_version,
            expected_tag=arguments.expected_tag,
        )
        staging_created = True
        # Re-inspect after extraction so the report is derived from the same
        # strict policy object used by independently callable validation.
        inventory = inspect_update_archive(
            arguments.archive,
            expected_version=arguments.expected_version,
            expected_tag=arguments.expected_tag,
        )
        verify_extracted_payload(payload_root, inventory.manifest)
        report = archive_report(
            inventory,
            archive_path=arguments.archive,
            payload_root=payload_root,
        )
        _write_atomic_json(arguments.json_out, report)
    except (OSError, UpdateValidationError) as exc:
        if staging_created:
            shutil.rmtree(arguments.staging_dir, ignore_errors=True)
        print(f"FrameMend update validation failed: {exc}", file=sys.stderr)
        return 2
    print(str(payload_root.resolve()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
