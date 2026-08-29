# FrameMend Portable Windows CUDA v0.1.0

FrameMend Portable is an independent Windows-portable **Sora watermark
remover** fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. It is not affiliated with or endorsed by linkedlist771,
OpenAI, or NVIDIA.

Version 0.1.0 is the first stable FrameMend Portable release. It promotes the
validated RC.14 implementation without adding a processing feature,
dependency, model, or runtime. It retains watermark removal, independent
NVIDIA Denoise and Deblur, NVIDIA upscaling, short Windows paths, manual batch
recovery, CLI/Web parity, updater schema 2, and the default-on option to keep a
validated native `*_clean` master before a chained derivative.

## Stable release identity

- tag: `windows-cuda-v0.1.0`
- lean starter: `FrameMend-Portable-Windows-CUDA-v0.1.0.zip`
- checksum: `FrameMend-Portable-Windows-CUDA-v0.1.0.zip.sha256`
- ZIP top-level folder: `FM`
- recommended installed path: `C:\FM`
- update channel: `stable`

This source note does not by itself establish that the tag or assets are
currently available; verify the immutable GitHub release record and checksum.

Only the lean starter ZIP and adjacent checksum are eligible public binary
assets. FullOffline remains developer-local and must not be published. The
starter contains source, launchers, documentation, notices, and immutable
update metadata; it does not contain the private Python runtime, FFmpeg
binaries, NVIDIA runtime, model weights, user data, caches, logs, or pending
recovery state.

## Credit and provenance correction

The stable release keeps all Git authorship, package authorship, repository
ownership, and release authority under **Andrei Pemberton**. **Coda Lilitari**
is credited only in human-facing project descriptions, READMEs,
documentation, and visible application credits. It is not represented as a
GitHub account, package identity, author/committer, or machine identity.

The unchanged upstream Apache-2.0 license, linkedlist771 attribution,
SoraWatermarkCleaner citation, fork relationship, modification notices, and
non-endorsement statements remain intact.

## Processing validation carried into stable

RC.9's bounded RTX 5070 Ti NVIDIA validation remains the documented hardware
baseline for the Denoise → Deblur → Upscale chain. RC.13's broader runtime,
model-load, NVENC, updater, and two-item recovery gates remain the documented
portable-runtime baseline. RC.14 added the short-root packaging, path-budget,
clean-master retention, and updater corrections promoted here.

The maintainer has additionally completed user-owned real-video runs with both
ProPainter and DiffuEraser and reports that both processed successfully with
good output quality. This is maintainer/user validation, not a universal
benchmark or a change to either component's license classification.

## Runtime baseline

Version 0.1.0 retains the RC.13/RC.14 hash-locked runtime contract:

- CPython 3.13.15
- pip 26.2.1
- PyTorch 2.13.0+cu130
- TorchVision 0.28.0+cu130
- CUDA 13.0 runtime wheels
- Gradio 6.25.0
- Diffusers 0.40.0
- 91 distributions pinned by hash
- stable BtbN FFmpeg n8.1.2 contract

No dependency refresh is part of the stable promotion.

## Installation and updates

RC.14 introduced the manual clean-install boundary because the immutable
RC.12/RC.13 Windows PowerShell 5.1 checker could not accept the corrected
multi-release response handling and fixed `FM` archive root. Install the stable
release cleanly at `C:\FM`. Keep an older installation as rollback until the
stable launch is verified. Copy only finished user-owned outputs or explicitly
needed settings; do not merge private Python or FFmpeg runtimes, updater
transaction folders, caches, or pending recovery state.

Version 0.1.0 uses updater schema 2 and the fixed `FM` archive root. Its stable
channel ignores future prereleases and offers only a newer eligible immutable
stable release. Update prompts default to **No** and no update is installed
without explicit acceptance.

## Technical license boundary

The stable audit carries forward the unchanged 20-component inventory: 9
verified and 11 unverified entries. The lean starter is classified
`PASS_WITH_UNRESOLVED_WARNINGS`; FullOffline is classified
`FAIL_CLOSED_DO_NOT_PUBLISH`. Noncommercial and unresolved-license
acknowledgments do not create permission or a license grant.

See:

- [`LICENSE_SCOPE.md`](../../LICENSE_SCOPE.md)
- [`THIRD_PARTY_NOTICES.md`](../../THIRD_PARTY_NOTICES.md)
- [`THIRD_PARTY_COMPONENTS.json`](../../THIRD_PARTY_COMPONENTS.json)
- [v0.1.0 technical license audit](../license-audit/windows-cuda-v0.1.0.md)

This is a technical compliance assessment, not legal advice.

## Release gate

The stable release is eligible only after the complete automated suite passes
against the final source tree, the deterministic lean archive validates as an
installed-client update payload, the archive exclusion audit passes, the CLI
and Web launch contracts smoke-test successfully, and the public release asset
re-download matches the attached SHA-256 sidecar. The GitHub release record,
exact tag, attached checksum, and re-download verification are the final
publication evidence.
