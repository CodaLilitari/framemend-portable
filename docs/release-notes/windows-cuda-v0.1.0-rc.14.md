# FrameMend Portable Windows CUDA v0.1.0-rc.14

FrameMend Portable is an independent Windows-portable **Sora watermark
remover** fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. It is not affiliated with or endorsed by linkedlist771,
OpenAI, or NVIDIA.

RC.14 adds a default-on **Keep watermark-removed master** setting across the
Web UI, CLI, Python API, and recovery state. Clear it or pass
`--no-preserve-clean-master` to omit only the generated `*_clean` master
after a chained NVIDIA derivative validates and a fresh strong validation
confirms the generated clean file is unchanged. A user-replaced or edited file
is never deleted. Failure, cancellation, or fatal NVIDIA setup surfaces the
retained validated clean fallback and keeps it recoverable; original source
videos are never deleted.

## Prerelease identity and availability boundary

This document describes the local RC.14 candidate. It does not by itself
establish that the tag or assets are currently available. Before use, verify
the exact clean commit, immutable GitHub release record, public re-download,
and checksum.

The intended release identity is:

- tag: `windows-cuda-v0.1.0-rc.14`
- lean starter: `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.14.zip`
- checksum: `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.14.zip.sha256`
- ZIP top-level folder: `FM`
- recommended installed path: `C:\FM`

Only the lean starter ZIP and adjacent checksum are eligible public binary
assets. FullOffline remains developer-local and must not be published.

## Short permanent portable path

RC.14 separates the descriptive GitHub asset filename from the installation
folder. The ZIP now has one fixed `FM` archive root, and the concise Windows
instruction is to extract it as `C:\FM` and run `C:\FM\run.bat`. This leaves
substantial space beneath the measured
52-character portable-root limit for PyTorch packages, model caches, and
transactional runtime paths.

The update manifest, Python validator, PowerShell validator, deterministic ZIP
creator, and release builder all enforce the same case-sensitive `FM`
root. The long versioned filename remains mandatory for GitHub release
selection and checksum binding.

## Compact output and recovery paths

New automatic Web and CLI batches use
`b_YYYYMMDD_HHMMSS_xxxxxx`. Automatic output suffixes are compact stage tokens
in processing order: `_clean` for watermark removal, `_dn` for Denoise, `_db`
for Deblur, and `_up` for Upscale. The longest all-stage suffix is
`_clean_dn_db_up`.

FrameMend now budgets Web upload paths, generated outputs, and explicit outputs
against a conservative 220-UTF-16-unit Windows limit before processing. It
shortens eligible automatic names deterministically and rejects an explicit
path that cannot be fitted safely, avoiding late failures inside Python,
FFmpeg, or a model runtime.

Normal batch state remains `batch_state.json` within the batch folder. New
external recovery state is flat under `.fm-b\<batch-id>.json`; existing
`processed_*\batch_state.json` and
`.framemend-batches\<id>\batch_state.json` manifests remain readable in place.
Atomic state temporaries now use `.fm-s-<uuid>.tmp`. The optional ProPainter
source is extracted to `models\optional\propainter\runtime\src` with bounded
`.fm-src-*` transaction siblings, and updater archive validation stages under
`user_data\updates\<transaction>\p\FM`.

## Manual upgrade boundary and updater schema 2

RC.14 is the current one-time manual clean-install boundary. The RC.12/RC.13 Windows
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

Install RC.14 cleanly at `C:\FM` and keep the older folder as rollback.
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

This remains a technical compliance audit, not legal advice. The current
20-component manifest records 9 verified and 11 unverified entries, including
detector and PCM weight rights. The active E2FGVI-HQ extraction is also
unverified because its nested FuseFormer-derived source has no license
declaration at the compared revision, although the upstream E2FGVI project and
checkpoint are treated under CC BY-NC 4.0. Noncommercial and unresolved-license
acknowledgements do not create permission or a license grant. The lean starter
is classified `PASS_WITH_UNRESOLVED_WARNINGS`; FullOffline is classified
`FAIL_CLOSED_DO_NOT_PUBLISH`. See `LICENSE_SCOPE.md`,
`THIRD_PARTY_NOTICES.md`, `THIRD_PARTY_COMPONENTS.json`, and
`docs/license-audit/windows-cuda-v0.1.0-rc.14.md`.

The local Web UI and maintained user documentation now offer fourteen language
choices: English, Russian, Ukrainian, German, modern Choctaw, Simplified
Chinese, Traditional Chinese, Japanese, Korean, Latin American Spanish,
Brazilian Portuguese, French, Thai / ไทย, and Vietnamese / Tiếng Việt. OpenAI's
[Sora 2 launch page](https://openai.com/index/sora-2/) names only the initial
United States/Canada rollout and publishes no country-by-country popularity
figures. [Independent reporting on the historical Android launch](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/)
names the United States, Canada, Japan, South Korea, Taiwan, Thailand, and
Vietnam; this is not a statement of current service availability. The seven audience additions reflect
OpenAI's official
[Japanese](https://openai.com/ja-JP/index/sora-2/),
[Korean](https://openai.com/ko-KR/index/sora-2/),
[Latin American Spanish](https://openai.com/es-419/index/sora-2/),
[Brazilian Portuguese](https://openai.com/pt-BR/index/sora-2/),
[French](https://openai.com/fr-FR/index/sora-2/),
[Thai](https://openai.com/th-TH/index/sora-2/), and
[Vietnamese](https://openai.com/vi-VN/index/sora-2/) Sora 2 localizations.
The locale set serves launch-market and broader audience coverage; it is not a
verified popularity ranking or evidence of availability, endorsement, or a
country-specific rollout. Those localized OpenAI pages now state that the
original Sora experience was discontinued on April 26, 2026, so they do not
establish current product availability.

## Validation status

Final candidate counts and hashes are intentionally not asserted in this source
note. Publication is gated on the complete automated suite, deterministic
starter build, installed-client archive inspection, fresh `C:\FM`
extraction/bootstrap, second-launch idempotence check, CLI smoke test, Web
startup, archive-exclusion audit, and the focused updater/recovery/path-budget
tests described in the release checklist.

For a claimed public RC.14 release, treat the immutable GitHub release record,
the exact tagged commit, the attached `.zip.sha256`, and a clean public
re-download as the authoritative final evidence. A local candidate filename or
this document alone does not prove publication or establish a final test count.
