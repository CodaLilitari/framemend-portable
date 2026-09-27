# FrameMend Portable Windows CUDA v0.1.1

The **CodaLilitari account-migration release** of FrameMend Portable, the
independent Windows Sora watermark remover and NVIDIA RTX/CUDA video toolkit
fork of [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner).
It is not affiliated with or endorsed by linkedlist771, OpenAI or NVIDIA.

## What changed

- Source, releases, documentation and updater identity consistently target
  `CodaLilitari/framemend-portable`.
- A separately versioned lean package completes the source-only migration.
  Historical tags and Git ancestry are preserved, not rewritten.
- **Andrei Pemberton** retains Git/package authorship; **Coda Lilitari** retains
  AI collaboration credit. The publication account is not a new source author.
- All fourteen maintained README editions describe the manual migration.
  Screenshots remain the historical RC.14 UI baseline.

Processing code, models, dependency pins and private-runtime contracts are
unchanged from v0.1.0, including its 91 distributions. Watermark removal,
Denoise/Deblur, optional upscaling, CLI/Web parity, manual batch recovery and
clean-master retention are unchanged. No new GPU benchmark is claimed.

## Stable package identity

- Repository: [CodaLilitari/framemend-portable](https://github.com/CodaLilitari/framemend-portable)
- Tag: `windows-cuda-v0.1.1`
- Lean ZIP: `FrameMend-Portable-Windows-CUDA-v0.1.1.zip`
- Checksum: `FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256`
- Recommended fresh install: `C:\FM`
- Stable update channel, updater schema 2, fixed `FM` archive root

This source note does not by itself establish that the tag or assets are
currently available; verify the actual immutable release record and checksum.
Only the lean ZIP and checksum are binary release assets. No private Python,
FFmpeg/NVIDIA binaries, weights, user media, caches, logs, recovery state or
developer-local FullOffline data are included.

## Manual installation

Old clients cannot discover the account move from the former endpoint. Follow
the [manual account migration](../account-migration.md): verify the ZIP,
preserve the old installation and extract into a fresh short folder. Do not
retarget one script or disable origin/integrity checks. Source videos and
finished outputs need not move. `framemend-cli.bat --version` prints `0.1.1`
without model loading, downloads or browser opening.

The older RC.14 manual clean-install boundary is preserved: immutable
RC.12/RC.13 Windows PowerShell 5.1 checkers could not support the corrected
multi-release response handling and short-root contract. Those historical
packages are not overwritten by this release.

The maintainer reported restrictions on both accounts on 2026-09-27.
Authenticated publication and anonymous availability are distinct. Verify
actual asset access; the local application remains usable when update checks
fail. No alternative account or validation bypass is introduced.

## Validation and licenses

Release gates: complete automated suite, namespace/provenance and version
checks, deterministic clean-commit packaging, manifest/exclusion audits,
local CLI/Web smoke checks, and authenticated asset re-download/hash checks.
Public access is checked and reported separately.

The inventory remains **20 components: 9 verified and 11 unverified**. The lean
starter is `PASS_WITH_UNRESOLVED_WARNINGS`; FullOffline remains
`FAIL_CLOSED_DO_NOT_PUBLISH`. Detector/model rights, source provenance and
runtime redistribution questions remain unresolved. Acknowledgments are not
license grants. This is not legal advice or full legal clearance.

See the [v0.1.1 carry-forward audit](../license-audit/windows-cuda-v0.1.1.md),
[third-party notices](../../THIRD_PARTY_NOTICES.md) and
[component manifest](../../THIRD_PARTY_COMPONENTS.json).
