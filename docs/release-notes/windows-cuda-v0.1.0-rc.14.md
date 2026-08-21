# FrameMend Portable Windows CUDA v0.1.0-rc.14

FrameMend Portable is an independent Windows-portable **Sora watermark
remover** fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. It is not affiliated with or endorsed by linkedlist771,
OpenAI, or NVIDIA.

## Prerelease identity and availability boundary

This document describes the local RC.14 candidate. It does not by itself
establish that the tag or assets are currently available. Before use, verify
the exact clean commit, immutable GitHub release record, public re-download,
and checksum.

The intended release identity is:

- tag: `windows-cuda-v0.1.0-rc.14`
- lean starter: `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.14.zip`
- checksum: `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.14.zip.sha256`
- ZIP top-level folder: `FrameMend`
- recommended installed path: `C:\FrameMend`

Only the lean starter ZIP and adjacent checksum are eligible public binary
assets. FullOffline remains developer-local and must not be published.

## Short permanent portable path

RC.14 separates the descriptive GitHub asset filename from the installation
folder. The ZIP now has one fixed `FrameMend` archive root, and the concise
Windows instruction is to extract it as `C:\FrameMend` and run
`C:\FrameMend\run.bat`. This leaves substantial space beneath the measured
52-character portable-root limit for PyTorch packages, model caches, and
transactional runtime paths.

The update manifest, Python validator, PowerShell validator, deterministic ZIP
creator, and release builder all enforce the same case-sensitive `FrameMend`
root. The long versioned filename remains mandatory for GitHub release
selection and checksum binding.

## Manual upgrade boundary and updater schema 2

RC.14 is a one-time manual upgrade boundary. The RC.12/RC.13 Windows
PowerShell 5.1 checker could treat GitHub's multi-release JSON response as one
nested array, so Boolean fields became arrays and discovery stopped. Those
versions also require the old versioned ZIP root and therefore cannot validate
the new fixed root.

RC.14 assigns the REST response before enumerating it, which preserves each
release as an individual object under Windows PowerShell 5.1. Updater
capability advances to 2 while `UPDATE_MANIFEST.json` and `launcher.dat` retain
their schema-1 JSON shapes. Incoming RC.14 and later payloads require updater
schema 2 and the fixed root. The transactional applier retains bounded support
for validating an already-installed schema-1 ownership manifest, allowing the
real old/new contract transition to be tested without weakening the incoming
payload.

Install RC.14 cleanly at `C:\FrameMend` and keep the older folder as rollback.
Copy only finished user-owned outputs or settings that are explicitly needed.
Do not merge private Python or FFmpeg runtimes, updater transaction folders,
temporary/cache files, or pending recovery state. Let downloaded model packs
revalidate or reinstall.

## Runtime and compliance boundary

RC.14 retains RC.13's hash-locked CPython 3.13.15, pip 26.2.1, PyTorch
2.13.0+cu130, TorchVision 0.28.0+cu130, CUDA 13.0, Gradio 6.25.0, Diffusers
0.40.0, and stable FFmpeg contract. The generated Windows dependency lock
still contains 91 distributions. No package upgrade is introduced by this
corrective candidate.

This remains a technical compliance audit, not legal advice. Detector-weight
and PCM-weight rights remain unresolved, and acknowledgment does not create
permission or a license grant. See `THIRD_PARTY_NOTICES.md` and
`THIRD_PARTY_COMPONENTS.json`.

## Validation status

The source suite completed under the exact retained RC.13 dependency contract
(CPython 3.13.15, Gradio 6.25.0, PyTorch 2.13.0+cu130, CUDA 13.0) with **406
passed, 1 skipped, 1 warning, and 428 subtests**. The retained warning is the
known Starlette TestClient/httpx deprecation notice. Focused tests exercised
the actual Windows PowerShell multi-release checker, a realistic schema-1
versioned-root RC.13 ownership manifest transitioning to schema 2, later
schema-2 short-root updating, launcher-last commit, private-root preservation,
and the measured 52-character path-budget diagnostic.

RC.14 must remain unpublished until the exact clean candidate also passes the
deterministic starter build, installed-client archive inspection, fresh
`C:\FrameMend` extraction/bootstrap, second-launch idempotence check, CLI smoke
test, Web startup, and archive-exclusion audit. Final commit, ZIP hash, and
bounded package evidence belong here only after those gates complete.
