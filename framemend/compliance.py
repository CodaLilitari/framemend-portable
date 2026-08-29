"""Machine-readable third-party provenance and technical compliance reporting.

This module intentionally uses only the Python standard library so ``licenses``
and preflight reporting never initialize CUDA, models, Gradio, or downloads.
The report is a technical inventory, not legal advice or a permission grant.
"""

from __future__ import annotations

import hashlib
import importlib.metadata
import json
import re
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
COMPONENT_MANIFEST_PATH = ROOT / "THIRD_PARTY_COMPONENTS.json"
ASSET_MANIFEST_PATH = ROOT / "ASSET_PROVENANCE.json"
PORTABLE_LOCK_PATH = ROOT / "requirements-portable-windows.txt"

_SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")
_LOCK_PATTERN = re.compile(r"^([A-Za-z0-9_.-]+)==([^\\\s]+)")
_LOCK_HASH_PATTERN = re.compile(r"--hash=sha256:([0-9a-f]{64})")
_AUDIT_STATUSES = {"verified", "unverified"}
_ACCEPTANCE_KEYS = {
    "noncommercial",
    "nvidia-terms",
    "unresolved-license",
}


class ComplianceManifestError(RuntimeError):
    """Raised when the checked-in technical inventory is malformed."""


class ComplianceAcceptanceError(RuntimeError):
    """Raised when required third-party terms were not acknowledged."""


def _normalized_distribution_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).casefold()


def _load_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ComplianceManifestError(f"Missing compliance manifest: {path}") from exc
    except (OSError, ValueError) as exc:
        raise ComplianceManifestError(
            f"Could not read compliance manifest {path}: {exc}"
        ) from exc
    if not isinstance(payload, dict):
        raise ComplianceManifestError(f"Manifest root must be an object: {path}")
    return payload


def load_component_manifest(
    path: Path | None = None,
    *,
    validate: bool = True,
) -> dict[str, Any]:
    """Load the static component inventory without importing application code."""
    manifest_path = Path(path or COMPONENT_MANIFEST_PATH).resolve()
    payload = _load_json(manifest_path)
    if validate:
        problems = validate_component_manifest(
            payload,
            root=manifest_path.parent,
        )
        if problems:
            raise ComplianceManifestError("; ".join(problems))
    return payload


def load_asset_manifest(
    path: Path | None = None,
    *,
    validate: bool = True,
) -> dict[str, Any]:
    """Load and optionally verify the retained tracked-asset inventory."""
    manifest_path = Path(path or ASSET_MANIFEST_PATH).resolve()
    payload = _load_json(manifest_path)
    if validate:
        problems = validate_asset_manifest(
            payload,
            root=manifest_path.parent,
        )
        if problems:
            raise ComplianceManifestError("; ".join(problems))
    return payload


def _safe_repo_path(root: Path, relative_name: str) -> Path | None:
    relative = Path(relative_name)
    if not relative_name or relative.is_absolute() or ".." in relative.parts:
        return None
    root = root.resolve()
    candidate = (root / relative).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return None
    return candidate


def validate_component_manifest(
    payload: Mapping[str, Any],
    *,
    root: Path = ROOT,
) -> tuple[str, ...]:
    """Return deterministic structural/provenance problems for the manifest."""
    problems: list[str] = []
    if payload.get("schema") != 1:
        problems.append("THIRD_PARTY_COMPONENTS.json schema must be 1")
    if payload.get("technical_audit_only") is not True:
        problems.append("component manifest must retain technical-audit disclaimer")

    license_file_records = payload.get("license_files")
    registered_license_files: set[str] = set()
    if not isinstance(license_file_records, list) or not license_file_records:
        problems.append("component manifest must contain license_files")
    else:
        for index, record in enumerate(license_file_records):
            label = f"license_files[{index}]"
            if not isinstance(record, dict):
                problems.append(f"{label} must be an object")
                continue
            relative_name = record.get("path")
            if not isinstance(relative_name, str):
                problems.append(f"{label}.path must be a string")
                continue
            if relative_name in registered_license_files:
                problems.append(f"duplicate license file: {relative_name}")
            registered_license_files.add(relative_name)
            path = _safe_repo_path(root, relative_name)
            if path is None:
                problems.append(f"unsafe license file path: {relative_name}")
                continue
            if not path.is_file():
                problems.append(f"missing registered license file: {relative_name}")
                continue
            size = record.get("size_bytes")
            digest = record.get("sha256")
            if (
                not isinstance(size, int)
                or isinstance(size, bool)
                or size <= 0
                or path.stat().st_size != size
            ):
                problems.append(f"registered license size changed: {relative_name}")
            if (
                not isinstance(digest, str)
                or not _SHA256_PATTERN.fullmatch(digest)
                or _sha256(path) != digest
            ):
                problems.append(f"registered license SHA-256 changed: {relative_name}")

    components = payload.get("components")
    if not isinstance(components, list) or not components:
        return (*problems, "component manifest must contain components")

    seen_ids: set[str] = set()
    for index, component in enumerate(components):
        label = f"components[{index}]"
        if not isinstance(component, dict):
            problems.append(f"{label} must be an object")
            continue
        component_id = component.get("id")
        if not isinstance(component_id, str) or not component_id:
            problems.append(f"{label}.id must be a non-empty string")
            component_id = label
        elif component_id in seen_ids:
            problems.append(f"duplicate component id: {component_id}")
        else:
            seen_ids.add(component_id)
        label = str(component_id)

        for field in (
            "name",
            "kind",
            "version_or_revision",
            "source_url",
            "redistribution",
            "audit_status",
            "warning",
        ):
            if not isinstance(component.get(field), str):
                problems.append(f"{label}.{field} must be a string")

        status = component.get("audit_status")
        if status not in _AUDIT_STATUSES:
            problems.append(f"{label}.audit_status is invalid")
        if status == "unverified" and not component.get("warning"):
            problems.append(f"{label} is unverified without a visible warning")

        acceptance = component.get("acceptance")
        if not isinstance(acceptance, list):
            problems.append(f"{label}.acceptance must be a list")
        else:
            unknown = sorted(set(acceptance) - _ACCEPTANCE_KEYS)
            if unknown:
                problems.append(
                    f"{label}.acceptance has unknown values: {', '.join(unknown)}"
                )

        artifacts = component.get("artifacts")
        if not isinstance(artifacts, list):
            problems.append(f"{label}.artifacts must be a list")
        else:
            for artifact_index, artifact in enumerate(artifacts):
                artifact_label = f"{label}.artifacts[{artifact_index}]"
                if not isinstance(artifact, dict):
                    problems.append(f"{artifact_label} must be an object")
                    continue
                for field in ("name", "source_url"):
                    if not isinstance(artifact.get(field), str):
                        problems.append(f"{artifact_label}.{field} must be a string")
                digest = artifact.get("sha256")
                if not isinstance(digest, str) or not _SHA256_PATTERN.fullmatch(
                    digest
                ):
                    problems.append(f"{artifact_label}.sha256 must be lowercase SHA-256")
                size = artifact.get("size_bytes")
                if size is not None and (
                    not isinstance(size, int) or isinstance(size, bool) or size <= 0
                ):
                    problems.append(
                        f"{artifact_label}.size_bytes must be null or positive"
                    )
                if artifact.get("source_url") == "repository-local":
                    local_name = artifact.get("name")
                    local_path = (
                        _safe_repo_path(root, local_name)
                        if isinstance(local_name, str)
                        else None
                    )
                    if local_path is None:
                        problems.append(
                            f"{artifact_label}.name is not a safe local path"
                        )
                    elif not local_path.is_file():
                        problems.append(
                            f"{artifact_label} is missing local artifact: "
                            f"{local_name}"
                        )
                    else:
                        if (
                            isinstance(digest, str)
                            and _SHA256_PATTERN.fullmatch(digest)
                            and _sha256(local_path) != digest
                        ):
                            problems.append(
                                f"{artifact_label} local SHA-256 changed: "
                                f"{local_name}"
                            )
                        if (
                            isinstance(size, int)
                            and not isinstance(size, bool)
                            and local_path.stat().st_size != size
                        ):
                            problems.append(
                                f"{artifact_label} local size changed: "
                                f"{local_name}"
                            )

        license_data = component.get("license")
        if not isinstance(license_data, dict):
            problems.append(f"{label}.license must be an object")
            continue
        expression = license_data.get("expression")
        if not isinstance(expression, str) or not expression:
            problems.append(f"{label}.license.expression must be non-empty")
        license_files = license_data.get("files")
        if not isinstance(license_files, list):
            problems.append(f"{label}.license.files must be a list")
        else:
            for relative_name in license_files:
                if not isinstance(relative_name, str):
                    problems.append(f"{label}.license.files contains a non-string")
                    continue
                path = _safe_repo_path(root, relative_name)
                if path is None:
                    problems.append(f"{label} has unsafe license path: {relative_name}")
                elif not path.is_file():
                    problems.append(f"{label} is missing license file: {relative_name}")
                elif relative_name not in registered_license_files:
                    problems.append(
                        f"{label} uses an unregistered license file: "
                        f"{relative_name}"
                    )
        source_urls = license_data.get("source_urls")
        if not isinstance(source_urls, list) or any(
            not isinstance(url, str) for url in source_urls
        ):
            problems.append(f"{label}.license.source_urls must be a string list")

    return tuple(problems)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_asset_manifest(
    payload: Mapping[str, Any],
    *,
    root: Path = ROOT,
) -> tuple[str, ...]:
    problems: list[str] = []
    if payload.get("schema") != 1:
        problems.append("ASSET_PROVENANCE.json schema must be 1")
    assets = payload.get("assets")
    if not isinstance(assets, list):
        return (*problems, "asset manifest must contain an assets list")

    seen: set[str] = set()
    for index, asset in enumerate(assets):
        label = f"assets[{index}]"
        if not isinstance(asset, dict):
            problems.append(f"{label} must be an object")
            continue
        relative_name = asset.get("path")
        if not isinstance(relative_name, str):
            problems.append(f"{label}.path must be a string")
            continue
        if relative_name in seen:
            problems.append(f"duplicate asset path: {relative_name}")
        seen.add(relative_name)
        path = _safe_repo_path(root, relative_name)
        if path is None:
            problems.append(f"unsafe asset path: {relative_name}")
            continue
        if not path.is_file():
            problems.append(f"missing tracked asset: {relative_name}")
            continue
        expected_size = asset.get("size_bytes")
        if path.stat().st_size != expected_size:
            problems.append(f"asset size changed: {relative_name}")
        expected_hash = asset.get("sha256")
        if (
            not isinstance(expected_hash, str)
            or not _SHA256_PATTERN.fullmatch(expected_hash)
            or _sha256(path) != expected_hash
        ):
            problems.append(f"asset SHA-256 changed: {relative_name}")
        for field in ("purpose", "provenance", "redistribution"):
            if not isinstance(asset.get(field), str) or not asset.get(field):
                problems.append(f"{label}.{field} must be non-empty")
    return tuple(problems)


def locked_runtime_requirements(
    lock_path: Path | None = None,
) -> dict[str, str]:
    return {
        name: record["version"]
        for name, record in locked_runtime_artifacts(lock_path).items()
    }


def locked_runtime_artifacts(
    lock_path: Path | None = None,
) -> dict[str, dict[str, Any]]:
    """Parse versions, accepted artifact hashes, and configured indexes."""
    path = Path(lock_path or PORTABLE_LOCK_PATH)
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        raise ComplianceManifestError(f"Could not read dependency lock: {path}") from exc

    artifacts: dict[str, dict[str, Any]] = {}
    current_name: str | None = None
    for line in lines:
        match = _LOCK_PATTERN.match(line)
        if match:
            current_name = _normalized_distribution_name(match.group(1))
            artifacts[current_name] = {
                "version": match.group(2),
                "sha256": [],
                "indexes": [],
            }
        if current_name is None:
            continue
        for digest in _LOCK_HASH_PATTERN.findall(line):
            artifacts[current_name]["sha256"].append(digest)
        annotation = line.strip()
        if annotation.startswith("# from https://"):
            artifacts[current_name]["indexes"].append(
                annotation.removeprefix("# from ").strip()
            )

    if not artifacts:
        raise ComplianceManifestError(f"No locked distributions found in {path}")
    for record in artifacts.values():
        record["sha256"] = sorted(set(record["sha256"]))
        record["indexes"] = sorted(set(record["indexes"]))
    return dict(sorted(artifacts.items()))


def _distribution_license_files(
    distribution: importlib.metadata.Distribution,
) -> list[str]:
    results: list[str] = []
    for relative in distribution.files or ():
        name = Path(str(relative)).name.casefold()
        if name.startswith(("license", "copying", "notice", "authors")):
            results.append(str(relative).replace("\\", "/"))
    return sorted(set(results))


def _distribution_license_file_records(
    distribution: importlib.metadata.Distribution,
) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for relative_name in _distribution_license_files(distribution):
        record: dict[str, Any] = {
            "path": relative_name,
            "size_bytes": None,
            "sha256": None,
        }
        try:
            path = Path(distribution.locate_file(relative_name))
            if path.is_file():
                record["size_bytes"] = path.stat().st_size
                record["sha256"] = _sha256(path)
        except (AttributeError, OSError, TypeError, ValueError):
            pass
        records.append(record)
    return records


def _distribution_source_metadata(
    distribution: importlib.metadata.Distribution,
) -> tuple[list[str], str | None]:
    metadata = distribution.metadata
    urls: list[str] = []
    get_all = getattr(metadata, "get_all", None)
    project_urls = get_all("Project-URL") if callable(get_all) else None
    for value in project_urls or ():
        _, separator, url = value.partition(",")
        candidate = (url if separator else value).strip()
        if candidate.startswith(("https://", "http://")):
            urls.append(candidate)
    home_page = metadata.get("Home-page")
    if isinstance(home_page, str) and home_page.startswith(("https://", "http://")):
        urls.append(home_page)

    source_revision = None
    try:
        direct_url_text = distribution.read_text("direct_url.json")
    except (AttributeError, OSError, TypeError):
        direct_url_text = None
    if direct_url_text:
        try:
            direct_url = json.loads(direct_url_text)
        except ValueError:
            direct_url = {}
        url = direct_url.get("url")
        if isinstance(url, str) and url.startswith(("https://", "http://")):
            urls.append(url)
        vcs_info = direct_url.get("vcs_info")
        if isinstance(vcs_info, dict):
            commit_id = vcs_info.get("commit_id")
            if isinstance(commit_id, str) and commit_id:
                source_revision = commit_id
    return sorted(set(urls)), source_revision


def runtime_distribution_inventory(
    *,
    site_packages: Path | None = None,
    lock_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Inventory every distribution in the portable hash lock.

    Missing or ambiguous license metadata remains visible instead of being
    guessed. The installed ``.dist-info`` license files are reported by path.
    """
    locked = locked_runtime_artifacts(lock_path)
    if site_packages is None:
        candidates = list(importlib.metadata.distributions())
    else:
        candidates = list(
            importlib.metadata.distributions(path=[str(Path(site_packages))])
        )
    installed: dict[str, importlib.metadata.Distribution] = {}
    for distribution in candidates:
        name = distribution.metadata.get("Name")
        if name:
            installed[_normalized_distribution_name(name)] = distribution

    inventory: list[dict[str, Any]] = []
    for name, lock_record in locked.items():
        expected_version = lock_record["version"]
        distribution = installed.get(name)
        if distribution is None:
            inventory.append(
                {
                    "name": name,
                    "expected_version": expected_version,
                    "installed_version": None,
                    "locked_artifact_sha256": lock_record["sha256"],
                    "index_urls": lock_record["indexes"],
                    "source_urls": [],
                    "source_revision": None,
                    "license_expression": "NOASSERTION",
                    "license_files": [],
                    "license_file_records": [],
                    "redistribution": "unverified",
                    "acceptance": [],
                    "audit_status": "unverified",
                    "warning": (
                        "The locked distribution is missing, so its installed "
                        "metadata and license files could not be inventoried."
                    ),
                    "status": "missing",
                }
            )
            continue
        metadata = distribution.metadata
        raw_expression = (
            metadata.get("License-Expression")
            or metadata.get("License")
            or "NOASSERTION"
        ).strip()
        license_files = _distribution_license_files(distribution)
        license_file_records = _distribution_license_file_records(distribution)
        if (
            not raw_expression
            or raw_expression.casefold() == "unknown"
        ):
            expression = "NOASSERTION"
        elif "\n" in raw_expression or len(raw_expression) > 512:
            expression = "SEE-LICENSE-FILES" if license_files else "NOASSERTION"
        else:
            expression = raw_expression
        source_urls, source_revision = _distribution_source_metadata(distribution)
        status = (
            "installed"
            if distribution.version == expected_version
            else "version-mismatch"
        )
        if expression == "NOASSERTION" and not license_files:
            status = f"{status}-license-unresolved"
        inventory.append(
            {
                "name": name,
                "expected_version": expected_version,
                "installed_version": distribution.version,
                "locked_artifact_sha256": lock_record["sha256"],
                "index_urls": lock_record["indexes"],
                "source_urls": source_urls,
                "source_revision": source_revision,
                "license_expression": expression,
                "license_files": license_files,
                "license_file_records": license_file_records,
                "redistribution": "unverified",
                "acceptance": [],
                "audit_status": "unverified",
                "warning": (
                    "This is an automated installed-metadata record. Exact "
                    "source revision and redistribution analysis have not "
                    "been legally verified."
                ),
                "status": status,
            }
        )
    return inventory


def required_acceptances(
    component_ids: Iterable[str] | None = None,
    *,
    manifest: Mapping[str, Any] | None = None,
) -> frozenset[str]:
    payload = dict(manifest or load_component_manifest())
    selected = None if component_ids is None else set(component_ids)
    found: set[str] = set()
    known: set[str] = set()
    for component in payload["components"]:
        component_id = component["id"]
        known.add(component_id)
        if selected is None or component_id in selected:
            found.update(component["acceptance"])
    if selected is not None:
        unknown = sorted(selected - known)
        if unknown:
            raise ComplianceManifestError(
                "Unknown component ids: " + ", ".join(unknown)
            )
    return frozenset(found)


def require_acceptances(
    component_ids: Iterable[str],
    *,
    accept_noncommercial: bool = False,
    accept_nvidia_terms: bool = False,
    accept_unresolved_licenses: bool = False,
) -> None:
    """Enforce gates without implying that acknowledgment grants rights."""
    required = required_acceptances(component_ids)
    accepted = {
        key
        for key, value in (
            ("noncommercial", accept_noncommercial),
            ("nvidia-terms", accept_nvidia_terms),
            ("unresolved-license", accept_unresolved_licenses),
        )
        if value
    }
    missing = sorted(required - accepted)
    if missing:
        raise ComplianceAcceptanceError(
            "Required third-party acknowledgments are missing: "
            + ", ".join(missing)
            + ". Acknowledging an unresolved license is not a permission grant."
        )


def build_compliance_report(
    *,
    include_runtime: bool = True,
    site_packages: Path | None = None,
) -> dict[str, Any]:
    manifest = load_component_manifest()
    load_asset_manifest()
    components = manifest["components"]
    report: dict[str, Any] = {
        "schema": 1,
        "technical_audit_only": True,
        "audit_disclaimer": manifest["audit_disclaimer"],
        "release_policy": manifest["release_policy"],
        "components": components,
        "unverified_component_ids": [
            component["id"]
            for component in components
            if component["audit_status"] != "verified"
        ],
        "required_acceptances": sorted(required_acceptances(manifest=manifest)),
    }
    if include_runtime:
        report["runtime_distributions"] = runtime_distribution_inventory(
            site_packages=site_packages
        )
    return report


def format_compliance_report(report: Mapping[str, Any]) -> str:
    components = report["components"]
    unverified = report["unverified_component_ids"]
    lines = [
        "FrameMend third-party technical compliance report",
        "This is a technical inventory, not legal advice or a permission grant.",
        f"Components: {len(components)}",
        f"Unverified: {len(unverified)}",
    ]
    for component in components:
        marker = "UNVERIFIED" if component["audit_status"] != "verified" else "verified"
        lines.append(
            f"- [{marker}] {component['name']}: "
            f"{component['license']['expression']}"
        )
        if component["warning"]:
            lines.append(f"  {component['warning']}")
    runtime = report.get("runtime_distributions")
    if isinstance(runtime, list):
        installation_issues = [
            item for item in runtime if item["status"] != "installed"
        ]
        lines.append(
            f"Portable runtime distributions: {len(runtime)} "
            f"({len(installation_issues)} installation issues; all remain "
            "technical-audit-unverified for redistribution)"
        )
    return "\n".join(lines)
