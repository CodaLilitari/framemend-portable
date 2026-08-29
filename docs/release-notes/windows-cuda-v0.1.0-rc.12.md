# FrameMend Portable Windows CUDA v0.1.0-rc.12

FrameMend Portable is an independent Windows-portable **Sora watermark
remover** fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. It adds a shared Web UI and CLI batch pipeline plus optional
NVIDIA RTX Denoise, Deblur, and Video Super Resolution stages.

FrameMend is not affiliated with or endorsed by linkedlist771, OpenAI, or
NVIDIA.

## Release identity and download

RC.12 is the first updater-enabled FrameMend Portable prerelease. It carries
forward the bounded RC.9 RTX 5070 Ti processing baseline and does not claim a
new universal GPU, quality, stability, or compatibility result.

The release tag and public binary files are:

- `windows-cuda-v0.1.0-rc.12`
- `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.12.zip`
- `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.12.zip.sha256`

Download the two named files from the
[FrameMend Portable releases page](https://github.com/andreipemberton/framemend-portable/releases).
GitHub's automatically generated **Source code** archives are not the portable
application. Verify the named lean starter ZIP against its adjacent checksum,
fully extract it beneath a short writable drive-root path such as
`C:\FrameMend-Portable-Windows-CUDA-v0.1.0-rc.12\`, and run `run.bat`.

For installation, Web UI, processing, recovery, CLI, and troubleshooting
instructions, see the [complete Windows user guide](https://github.com/andreipemberton/framemend-portable/blob/windows-cuda-v0.1.0-rc.12/docs/windows-user-guide.md).

## One manual transition

RC.11 and earlier do not contain the RC.12 update checker or commit protocol,
so they cannot discover or install RC.12 automatically. RC.12 must be
downloaded and extracted manually once. Do not extract it over a running older
installation or move an installation while a batch is active.

After that transition, Web launches can check at startup for a newer eligible
release. The prompt defaults to **No**. No update is downloaded, staged, or
applied without explicit user agreement. Normal CLI processing never prompts
and never installs an update implicitly.

## Verification and immutable-release boundary

Automatic apply is restricted to a release that satisfies all of these rules:

- It belongs to the exact public fork
  `andreipemberton/framemend-portable`.
- GitHub reports the release as published and immutable, not a draft.
- Its tag, prerelease flag, update channel, canonical ZIP name, size, and
  GitHub-provided SHA-256 asset digest agree.
- The downloaded ZIP matches that exact length and digest.
- The archive has one canonical FrameMend root, safe Windows paths, bounded
  entry and expanded sizes, and no links, traversal, private roots, unexpected
  files, or case-insensitive path collisions.
- Its strict `UPDATE_MANIFEST.json` version, tag, source commit, archive root,
  file sizes, and SHA-256 values match every managed application file exactly.
- The separately generated `launcher.dat` binds the exact final update
  manifest digest and agrees with the installed version/tag/source identity.

Mutable releases, drafts, malformed metadata, missing or duplicate assets,
same-version or older releases, and any digest/inventory disagreement are not
automatic-update candidates.

## Safe startup, apply, and rollback behavior

- Offline use is nonblocking. A network error, timeout, GitHub API limit,
  malformed response, rejected candidate, failed download, cancellation, or
  failed validation records a bounded local diagnostic and starts the already
  installed version.
- The update checker is lightweight and does not initialize Gradio, Torch,
  CUDA, Ultralytics, NVIDIA VFX, or cleaning models.
- A verified payload is extracted into a transaction-specific staging folder
  and revalidated before any managed application file changes.
- Existing managed files receive rollback copies. If apply fails before the
  final commit marker, FrameMend restores the previous managed files and keeps
  the installed version active.
- `launcher.dat` is installed last. Only that final step commits the new
  installed-version identity, after which the launcher reopens FrameMend.
- Before the reopened launcher calls private Python, a PowerShell-only schema-8
  runtime-contract check compares the exact requirements SHA-256, Python
  archive, pip wheel, PyTorch, TorchVision, CUDA wheel index, FFmpeg asset,
  embedded path order, and both app-local runtime DLL identities. A mismatch
  rebuilds and validates the new release-pinned runtime first; a match reuses
  the existing runtime without downloads.
- Portable hashing uses a self-contained streaming .NET SHA-256 implementation
  rather than relying on `Get-FileHash` cmdlet autoloading. This applies to the
  bootstrap, update checker, detached applier, and release builder.
- Python and FFmpeg promotion remains uncommitted until final preflight passes
  and the runtime marker is written atomically. A precommit failure restores
  FFmpeg and then Python in reverse order; a successful commit retains the
  preceding Python directory as a rollback/reference copy and only then removes
  the temporary FFmpeg backup.
- Concurrent or active processing is not forcibly terminated to update. No
  updater path silently cancels Python, FFmpeg, NVIDIA, or model work.

## Preserved portable state

The updater owns only the lean application payload. It does not delete or
replace these private roots:

- `user_data/` — outputs, caches, uploads, logs, diagnostics, update state, and
  interrupted-batch manifests
- `models/` — detector, cleaning models, optional model packs, NVIDIA runtime,
  and exact terms markers
- `python/` — the private embedded Python/PyTorch/CUDA runtime
- `ffmpeg/` — the private FFmpeg and ffprobe runtime

Original videos, completed outputs, pending recoveries, downloaded models,
optional NVIDIA components, and user settings remain in the same extracted
folder. The update protocol never accepts component license terms on the
user's behalf. A changed embedded license identity must still pass its normal
explicit terms gate.

Preserving `python/` during the application-file transaction does not freeze
old dependencies forever. If the newly installed release changes its runtime
contract, the subsequent launcher rebuilds the private runtime before PyTorch
or CUDA starts and keeps the previous directory as a rollback/reference copy
under `python.previous.<timestamp>`.

Optional runtimes follow the same release-authoritative principle without being
folded into the large core environment. NVIDIA VFX records an install identity
separate from its terms marker and reuses the runtime only when the exact pinned
wheel version, filename, size, SHA-256, embedded licenses, and import check all
agree. ProPainter/DiffuEraser source extraction reuses a verified allowlisted
tree; a stale, structurally recognized FrameMend tree is rebuilt and verified
in a sibling directory before an atomic promotion. Promotion failure restores
the preceding tree. Foreign, corrupt-marker, linked, or reparse-point trees are
preserved and refused rather than recursively replaced.

## Build and archive metadata

The RC.12 starter contains:

- schema-6 `PORTABLE_BUILD.json` with exact version, tag, update channel,
  source commit, updater schema, repository, immutable-release requirement,
  private-root boundary, and launcher-file audit metadata;
- strict schema-1 `UPDATE_MANIFEST.json` with an exact sorted relative path,
  byte length, and SHA-256 record for every managed application file; and
- schema-1 `launcher.dat`, generated after the final manifest and containing
  that manifest's SHA-256.

The builder refuses an incomplete updater source set, a dirty release source,
private runtime/model files in the lean stage, a missing required launcher, or
any archive whose recomputed inventory differs from its final manifest. The
explicit `-AllowDirty` developer path creates only an unpacked local-only stage;
it cannot emit update metadata, a ZIP, or a checksum.

## Retained FrameMend workflow

- Four watermark cleaners: LaMa, E2FGVI-HQ, ProPainter, and DiffuEraser.
- Multiple inputs with collision-safe individual outputs.
- Shared Web UI, CLI, and Python batch pipeline.
- Independent NVIDIA Denoise and Deblur controls.
- Optional NVIDIA Video Super Resolution with automatic H.264/HEVC selection.
- Cleanup-only, upscale-only, watermark-only, and sequential combined flows.
- Native `*_clean` master retention when watermark removal is enabled.
- Atomic interrupted-batch manifests and manual recovery.
- Five selectable Web UI languages and six maintained README languages.

The packaged Windows user guide includes six provenance-hashed FrameMend Web UI
screenshots made with locally generated synthetic clips. No Explorer, terminal,
internal folder tree, browser account, machine-private path, or video frame is
shown. Historical RC.9 captures remain in historical Git/release history but
are not present in the RC.12 current tree or lean archive.

The bounded RTX 5070 Ti processing result remains the RC.9 validation
baseline. RC.12 does not claim a new GPU-quality result until a new bounded
hardware gate is completed. Combined cleanup can soften texture or introduce
halos and ringing, so all NVIDIA stages remain opt-in.

## Validation boundary

The RC.12 release procedure requires these results to be recorded from the
exact tagged source and archive:

- complete automated, updater-policy, launcher/apply, recovery, namespace,
  provenance, localization, component-manifest, and archive tests;
- a clean-drive-root first bootstrap from the exact RC.12 ZIP;
- an offline/no-update startup, explicit decline, immutable verified update,
  failed-download, digest-mismatch, apply rollback, and reopen test;
- preservation hashes for representative `user_data`, `models`, `python`, and
  `ffmpeg` sentinels across a mocked and a bounded real portable update;
- confirmation that normal CLI processing never prompts;
- archive inspection proving one top-level folder and no private runtime,
  model, `user_data`, `.git`, bytecode, or FullOffline payload; and
- a bounded RTX 5070 Ti regression gate if RC.12 is to make any new processing
  or quality claim.

## Licensing and distribution warning

This release contains a technical compliance audit, not legal advice, and is
not represented as fully license-cleared. Detector-weight, PCM-weight,
Big-LaMa checkpoint, and SPyNet checkpoint-scope questions remain unresolved;
Ultralytics is temporarily present under AGPL-3.0. Acknowledging an unresolved
entry does not create permission or grant a license.

The public asset remains a lean starter. It excludes the private Python
runtime, FFmpeg binary, models, NVIDIA wheel and DLLs, `user_data`, and
PyNvVideoCodec. FullOffline remains developer-local and is not a public release
asset.

## Credits

- Original project: linkedlist771's
  [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
- FrameMend Portable development and release engineering: Andrei Pemberton,
  with AI collaborator Coda Lilitari (credited by name; no GitHub account)
