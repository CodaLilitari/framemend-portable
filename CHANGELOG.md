# FrameMend Portable changelog

All notable fork-specific changes are documented here for
[FrameMend Portable](https://github.com/CodaLilitari/framemend-portable).
The original
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
history remains available in Git. This changelog tracks work after the
upstream `portable-fix` baseline at commit `0bc38b9`. Historical release tags,
archive names, and entries below remain unchanged.

Maintained README languages:
[English](README.md) · [Русский](README-ru.md) ·
[Українська](README-uk.md) · [Deutsch](README-de.md) ·
[Chahta Anumpa](README-cho.md) · [简体中文](README-zh.md) ·
[繁體中文](README-zh-Hant.md) · [日本語](README-ja.md) ·
[한국어](README-ko.md) · [Español — Latinoamérica](README-es-419.md) ·
[Português — Brasil](README-pt-BR.md) · [Français](README-fr.md) ·
[ไทย](README-th.md) · [Tiếng Việt](README-vi.md).

## Unreleased

- Add **Unblend**, a cleaning engine for your own clips. It subtracts one
  measured mark and repairs codec damage instead of repainting the area, works
  on the source's YUV 4:2:0 values, and changes no pixel away from the mark
  before the output is encoded. It refuses clips that carry another account's
  mark, passes unmarked clips through unchanged, and does not save a result in
  which the mark is still visible.
- Unblend needs a private profile of the mark in `models/unblend`. FrameMend
  does not ship or download one; the Web UI lists the engine only where a
  profile is installed. It is available in the Web UI, CLI, Python API, and
  interrupted-batch recovery.
- Require the unresolved-license acknowledgment only for jobs that load the
  watermark detector. Unblend does not; every other engine still does.
- Add `FRAMEMEND_UNBLEND_BATCH_SIZE`.
- Describe Unblend in all fourteen interface locales and README editions.

## v0.1.1 — 2026-09-27

- Complete the source account migration with a separately versioned lean
  portable package targeting `CodaLilitari/framemend-portable`. Updater,
  launcher, build and documentation identities agree; old tags are unchanged.
- Preserve Andrei Pemberton's authorship, Coda Lilitari's collaboration credit,
  linkedlist771's original fork relationship, upstream license and citation.
- Document the manual account migration. Never bypass exact-origin/integrity
  checks or change just one script inside an old installation.
- Retain v0.1.0's processing implementation, dependencies, model contracts,
  fourteen UI locales and unresolved-license classifications. No new GPU
  benchmark or full legal clearance is claimed.
- Distinguish authenticated release publication from public availability:
  account restrictions can prevent anonymous access. Only the lean ZIP and
  SHA-256 sidecar are eligible binary release assets.

## v0.1.0 — 2026-08-29

> Stable identity: `windows-cuda-v0.1.0`. The only eligible public binary
> files are `FrameMend-Portable-Windows-CUDA-v0.1.0.zip` and its adjacent
> `.zip.sha256`; the ZIP retains the short `FM` root and updater schema 2.

- Promoted the validated RC.14 feature tree to FrameMend Portable's first
  stable release without changing the processing pipeline, UI layout, model
  set, private runtime, FFmpeg build, or dependency lock.
- Switched new installations and release metadata from the preview update
  channel to the stable channel. Stable clients ignore future release
  candidates unless the user explicitly changes channel policy.
- Corrected the human-facing collaboration credit to **Coda Lilitari** while
  keeping Git/package authorship, maintenance, commit, tag, and machine
  metadata solely under Andrei Pemberton's identity.
- Carried forward the completed technical compliance classification: 20
  inventoried components, 9 verified and 11 unverified. The lean starter
  remains `PASS_WITH_UNRESOLVED_WARNINGS`; FullOffline remains local-only and
  must not be published.
- Recorded Andrei Pemberton's successful real-workflow validation of ProPainter
  and DiffuEraser as maintainer testimony. This does not alter their documented
  provenance status or establish a universal compatibility benchmark.
- Added stable release notes and a dated stable audit carry-forward while
  preserving RC.14 screenshots and prior release records as historical
  provenance.

## v0.1.0-rc.14 — 2026-08-24

> Prerelease identity: `windows-cuda-v0.1.0-rc.14`. The only eligible public
> binary files are
> `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.14.zip` and its adjacent
> `.zip.sha256`. This source entry does not by itself prove current public
> availability; verify the immutable GitHub release record and checksum.

- Shortened the ZIP's sole top-level folder to `FM` and made
  `C:\FM` the one concise recommended Windows install path. The
  descriptive GitHub asset and checksum filenames remain versioned.
- Added a default-on **Keep watermark-removed master** setting to the Web UI,
  CLI, Python API, and recovery state. When disabled for a chained NVIDIA job,
  only the generated `_clean` master is removed after the derivative validates
  and a fresh strong validation confirms that generated file is unchanged.
  User-replaced or edited files are never deleted. Failure, cancellation, or
  fatal NVIDIA setup surfaces the retained validated clean fallback and keeps
  it recoverable; watermark-only keeps its sole output, and source/existing
  files are never deleted or overwritten.
- Compacted automatic batch folders to `b_YYYYMMDD_HHMMSS_xxxxxx` and stage
  suffixes to `_clean`, `_dn`, `_db`, and `_up` in processing order. The longest
  all-stage suffix is now `_clean_dn_db_up`.
- Moved new external recovery state to flat `.fm-b\<batch-id>.json` sidecars,
  bounded atomic state temporaries to `.fm-s-<uuid>.tmp`, optional ProPainter
  source to `runtime\src` with `.fm-src-*` transaction siblings, and updater
  archive validation to `user_data\updates\<transaction>\p\FM`. Existing
  `processed_*\batch_state.json` and
  `.framemend-batches\<id>\batch_state.json` recovery data remains readable.
- Added a conservative 220-UTF-16-unit budget for Web upload paths, generated
  outputs, and explicit outputs so excessively long names fail or are shortened
  predictably before deep Python, FFmpeg, or model-runtime work begins.
- Advanced updater capability to schema 2 for the changed archive-root
  contract while retaining the schema-1 manifest and launcher JSON shapes.
  Archive creation, metadata generation, Python inspection, PowerShell
  inspection, and transactional apply now bind the fixed root consistently.
- Fixed the Windows PowerShell 5.1 GitHub release enumerator by assigning the
  REST response before wrapping it as an array. The former direct expression
  could preserve a multi-release response as one nested object array and turn
  scalar Boolean fields into arrays.
- Marked RC.14 as an explicit one-time manual upgrade boundary. Immutable
  RC.12/RC.13 packages contain both the release-enumeration defect and the old
  versioned-root validator; RC.14 cannot safely retrofit either contract into
  those existing assets.
- Added regression coverage for distinct versioned asset/fixed archive-root
  identities, the real Windows PowerShell multi-release path, and transition
  from a realistic updater-schema-1 RC.13 ownership manifest to a schema-2
  short-root payload.
- Retained RC.13's 91-distribution private-runtime dependency lock unchanged;
  RC.14 is a packaging, updater, and documentation correction rather than a
  package refresh.
- Corrected the component audit to 9 verified and 11 unverified entries. The
  active E2FGVI-HQ extraction remains unverified because its nested
  FuseFormer-derived source has no license declaration at the compared
  revision; noncommercial and unresolved-license acknowledgements remain
  mandatory and do not create permission.
- Expanded the maintained local Web UI and documentation set to fourteen
  language choices by adding Simplified Chinese, Traditional Chinese,
  Japanese, Korean, Latin American Spanish, Brazilian Portuguese, French,
  Thai, and Vietnamese. OpenAI's
  [Sora 2 launch page](https://openai.com/index/sora-2/) documents the initial
  United States/Canada rollout but publishes no country-by-country popularity
  figures. [Independent reporting on the historical Android launch](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/)
  names the United States, Canada, Japan, South Korea, Taiwan, Thailand, and
  Vietnam; this is not a statement of current service availability. OpenAI also publishes official Sora 2
  information in
  [Japanese](https://openai.com/ja-JP/index/sora-2/),
  [Korean](https://openai.com/ko-KR/index/sora-2/),
  [Latin American Spanish](https://openai.com/es-419/index/sora-2/),
  [Brazilian Portuguese](https://openai.com/pt-BR/index/sora-2/),
  [French](https://openai.com/fr-FR/index/sora-2/),
  [Thai](https://openai.com/th-TH/index/sora-2/), and
  [Vietnamese](https://openai.com/vi-VN/index/sora-2/). This locale set serves
  launch-market and broader audience coverage; it is not a verified popularity
  ranking or evidence of availability, endorsement, or a country-specific
  rollout. Those localized OpenAI pages now state that the original Sora
  experience was discontinued on April 26, 2026, so they do not establish
  current product availability.

## v0.1.0-rc.13 — 2026-08-21

> Prerelease identity: `windows-cuda-v0.1.0-rc.13`. The only eligible public
> binary assets are the lean
> `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.13.zip` and adjacent
> `.zip.sha256`. Their names do not by themselves prove current availability;
> verify the immutable GitHub release record, public re-download, and checksum
> before use.

- Refreshed the portable interpreter baseline from CPython 3.12.10 to the
  official CPython 3.13.15 Windows embeddable package and updated the separately
  verified bootstrap wheel from pip 26.1.2 to pip 26.2.1. The runtime contract
  binds the exact archive names, sizes, and SHA-256 identities and rebuilds a
  stale private runtime transactionally instead of modifying it in place.
- Migrated the local Web stack from Gradio 5.49.1 to Gradio 6.25.0 and refreshed
  FastAPI to 0.141.1, Starlette to 1.6.0, Pillow to 12.3.0, and Requests to
  2.34.2 as one coordinated security update. The application remains bound to
  local `127.0.0.1` by default, and CLI help/version paths still avoid Gradio,
  downloads, model loading, and CUDA initialization.
- Advanced the Windows GPU runtime to PyTorch 2.13.0 and TorchVision 0.28.0
  from the official CUDA 13.0 wheel index while retaining native RTX 50-series
  `sm_120` code. Diffusers 0.40.0 adds upstream validation against malicious
  sharded-checkpoint path entries; Transformers 5.14.1 and NVIDIA VFX 0.1.0.1
  remain at their previously tested integration versions.
- Replaced the expired short-retention BtbN FFmpeg daily asset with the exact
  stable n8.1 build `n8.1.2-34-g9b6c8969e0-20260731` from retained month-end
  release `autobuild-2026-07-31-14-10`. The bootstrap pins its 167,405,723-byte
  ZIP and SHA-256
  `cc4156d51387566ea8ba653fc3a04897bdf812fddf652428d9030bbf7ae24835`;
  inspection confirmed the included GPLv3-or-later text, CUDA acceleration, and
  working H.264/HEVC NVENC on the RTX 5070 Ti. Mutable `latest` and ordinary
  daily assets remain disallowed.
- Preserved a valid existing Gradio upload-cache hash seed when rebuilding the
  private runtime, so the narrow legacy recovery path can continue to verify
  compatible content-addressed uploads after the Gradio migration. Missing,
  malformed, linked, or otherwise unsafe seed identities are not adopted, and
  source path, size, digest, and completed-output validation remain unchanged.
- Shortened only the transactional Python staging directory to `.fm-py` after
  the complete pinned Torch wheel inventory exposed a classic-Windows path
  overflow in the former staging name. Setup now rejects portable roots longer
  than 52 characters before creating caches or downloading artifacts, explains
  how to move the complete folder directly under a drive root, and continues to
  recognize and safely remove the legacy staging directory during a rebuild.
  The updater and archive audits protect both staging names and the fixed
  six-character `.fmold` rollback directory. FrameMend retains one immediate
  previous committed Python runtime, restores it when promotion is interrupted
  before the new atomic marker commit, and no longer creates unbounded
  `python.previous.<timestamp>` directories; legacy timestamped rollback roots
  remain protected. Final, staging, and rollback trees therefore share the same
  measured path bound. FrameMend does not enable Windows long paths or create a
  `SUBST` drive. The nonredistributable developer FullOffline stage now uses the
  short physical folder
  `FrameMend-Full-LOCAL`, and dirty development stages use
  `FrameMend-Dev-LOCAL`, while retaining version and release-tag identity in
  `PORTABLE_BUILD.json`; public starter naming is unchanged.
- Rebound pip-generated Windows console launchers from the equal-length private
  staging interpreter path to the final `python` path before promotion. The
  repair is restricted to exact nonlinked `#!<python>\nPK` launcher structures,
  fails closed on duplicates or residual staging bytes, leaves native tools
  untouched, and smoke-tests `gradio.exe --help` before committing the runtime
  marker. FrameMend's supported public launchers remain `run.bat`,
  `framemend-cli.bat`, and `python\python.exe -m framemend`.
- Updated the six maintained runtime guides, Windows quick-start and developer
  documentation, Web UI requirement messages, third-party notices, and
  machine-readable component inventory for the new pinned runtime. Historical
  release notes and validation records remain unchanged.
- Completed a bounded local RC.13 gate on an RTX 5070 Ti with the fresh schema-9
  runtime: synthetic YOLO, LaMa, E2FGVI-HQ, ProPainter, DiffuEraser, real H.264
  and HEVC NVENC, and an NVIDIA VFX Denoise → Deblur → UHD upscale probe passed.
  After the final Diffusers 0.40.0 security update, the full source suite again
  reported 403 passed, 1 skipped, 1 warning, and 416 subtests, and a fresh
  two-frame 128×128 ProPainter CUDA probe passed with exact outside-mask pixels
  and PyTorch counters returning to 32 MiB after teardown. The exact
  22×264×264 DiffuEraser gate was then repeated under Diffusers 0.40.0: load took
  24.643 seconds, inference took 19.186 seconds, outside-mask pixels matched
  exactly, peak PyTorch allocation/reservation was
  5,716,349,440/5,989,466,112 bytes, and both counters returned to 33,554,432
  bytes after teardown. Driver-reported total use was 5,093 MiB before and
  4,969 MiB after the probe. A manual two-item cancel/recover rehearsal
  preserved the first output and processed only the pending second item; no
  worker remained. These bounded synthetic checks do not claim broad real-video
  visual quality or universal hardware and stability guarantees.

## v0.1.0-rc.12 — 2026-08-15

> Prerelease tag: `windows-cuda-v0.1.0-rc.12`. The public binary assets are the
> lean
> `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.12.zip` and adjacent
> `.zip.sha256`. RC.12 is the first updater-enabled release and therefore must
> itself be installed manually; RC.11 and earlier cannot add the updater to an
> existing folder. The release remains a prerelease and retains the documented
> validation and unresolved-license boundaries below.

- Added a startup-only portable update prompt for Web launches. **No** is the
  safe default; declining downloads no update ZIP and changes no managed
  application file, and normal CLI commands never prompt for or implicitly
  apply an update.
- Limited automatic selection to an exact newer release from
  `andreipemberton/framemend-portable` whose GitHub release is marked immutable
  and whose uploaded lean ZIP has the expected canonical name, size, and
  SHA-256 asset digest. Draft, mutable, malformed, mismatched-channel, skipped,
  same-version, older, or ambiguous candidates are rejected.
- Kept update discovery nonblocking for offline use. Network failures,
  timeouts, API limits, malformed responses, failed verification, cancellation,
  or a declined prompt continue into the installed application without model
  loading, CUDA initialization, or a forced update.
- Added schema-6 `PORTABLE_BUILD.json`, strict schema-1
  `UPDATE_MANIFEST.json`, and schema-1 `launcher.dat`. The release builder
  records the version, tag, channel, source commit, updater protocol,
  repository, immutable-release requirement, private roots, launcher files,
  and exact SHA-256/size inventory of every managed application file.
  `UPDATE_MANIFEST.json` and `launcher.dat` are deliberately outside the
  self-hashed inventory; `launcher.dat` binds the exact final manifest digest
  and is the last installed commit marker.
- Made the archive creator independently recompute the inventory and reject
  missing, extra, altered, case-colliding, private-runtime, or malformed update
  metadata before producing a ZIP. The builder then exercises the same strict
  archive validator used by installed clients against the final ZIP before it
  emits the checksum.
- Kept `-AllowDirty` as developer tooling without weakening release checks: it
  now creates only an unpacked `-DEVELOPMENT-LOCAL-ONLY` stage and deliberately
  emits no ZIP, checksum, update manifest, or `launcher.dat`.
- Staged verified application updates before apply, retained rollback material,
  and preserved the private `user_data`, `models`, `python`, and `ffmpeg` roots.
  Outputs, logs, recovery manifests, caches, accepted-term markers, downloaded
  model packs, NVIDIA components, and the private runtime are not updater-owned.
- Added a PowerShell-only private-runtime contract gate before any post-update
  Python, PyTorch, or CUDA call. Runtime schema 8 binds the requirements digest,
  Python archive, pip wheel, PyTorch/TorchVision/index, FFmpeg asset, embedded
  path order, and both app-local runtime DLL identities. A mismatch rebuilds
  the staged hash-locked runtime directly and preserves the preceding runtime;
  a readable older marker cannot be adopted as current. Pip bootstrap and
  validation now use isolated mode, and the application root precedes
  site-packages in embedded Python's path.
- Removed dependence on PowerShell's optional `Get-FileHash` cmdlet from the
  portable bootstrap, updater, applier, and release builder. All four now use a
  bounded streaming .NET SHA-256 helper, including detached update/relaunch
  paths where cmdlet autoloading may be unavailable.
- Made private-runtime promotion transactional through final preflight and the
  atomic runtime-marker commit. If the new Python or FFmpeg runtime fails
  validation or marker creation, FrameMend restores FFmpeg and then Python in
  reverse order; on success it retains the preceding Python runtime and removes
  the temporary FFmpeg backup only after the commit marker exists.
- Bound the separately downloaded NVIDIA VFX runtime to the exact pinned wheel
  filename, version, size, and SHA-256 in an install marker that is independent
  from terms acceptance. A stale runtime is built and verified in a sibling
  directory, then promoted with rollback instead of being blessed by renewed
  terms or requiring manual deletion.
- Replaced the stale ProPainter/DiffuEraser extraction error with a guarded,
  atomic migration for structurally recognized FrameMend source trees. The new
  allowlisted extraction is verified before promotion, the preceding tree is
  restored on promotion failure, and foreign, corrupt-marker, linked, or
  reparse-point trees are refused without deletion. Optional model-pack runtime
  pins now have a release test that requires exact agreement with the central
  portable dependency lock.
- Preserved the upstream Apache-2.0 license, linkedlist771 attribution,
  independent-fork disclaimer, unresolved-license warnings, Andrei Pemberton
  maintainer credit, and Coda Lilitari AI-collaborator credit. RC.12 does not claim a
  new GPU-quality result; RC.9 remains the bounded RTX 5070 Ti processing
  baseline until a new hardware gate is completed.
- Added the complete Windows user guide and six provenance-hashed Web UI
  screenshots captured only with locally generated synthetic clips. The
  current documentation and lean archive contain no Explorer, terminal,
  internal-folder-tree, browser-account, machine-private-path, or video-frame
  screenshot; orphaned RC.9 captures were removed from the current branch and
  remain only in historical Git/release history.

## v0.1.0-rc.11 — 2026-08-08

> Prerelease target: `windows-cuda-v0.1.0-rc.11`. The only intended public
> assets are `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.11.zip` and
> `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.11.zip.sha256`. RC.11 is not
> represented as published or fully validated until the clean-tag, automated,
> archive, portable-bootstrap, and bounded hardware gates are complete.

- Added strong SHA-256 source identities to new recovery manifests. A source
  whose timestamp changes is accepted only when its persisted content digest
  still matches; path or size changes remain rejected.
- Added a tightly scoped compatibility check for legacy RC.9/RC.10 Web batches
  affected by timestamp-only Gradio upload-cache rewrites. It validates the
  configured Gradio cache layout and Gradio's persisted seeded content digest
  before refreshing the source fingerprint; arbitrary legacy paths receive no
  relaxed treatment.
- Made recovery validation and bounded failure details visible in the Web UI,
  disabled recovery mutation controls during a resume, and added a server-side
  single-flight lock so duplicate Resume requests cannot start another run.
- Changed Web recovery publication to stream only outputs newly completed by
  the current resume attempt instead of republishing and rehashing every
  previously validated output.
- Added multi-item regression coverage for timestamp-only source rewrites,
  content-change rejection, newly completed output publication, and duplicate
  resume protection.
- Preserved the lean public ZIP boundary, unresolved-license warnings,
  upstream fork provenance and attribution. No new GPU or complete release
  validation is claimed by this changelog entry.
- Clarified current public credits: FrameMend Portable is maintained and
  released by Andrei Pemberton, with development collaboration from Coda Lilitari,
  the project's AI coding collaborator. Coda Lilitari is a credit name rather than
  a GitHub account or repository owner. Published commits, tags, and RC.11
  assets were left unchanged and were not rewritten.

## v0.1.0-rc.10 — 2026-08-06

> Prerelease tag: `windows-cuda-v0.1.0-rc.10`. The public lean starter
> assets are `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.10.zip` and
> `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.10.zip.sha256` only. This
> corrective release supersedes RC.9 without moving or replacing its
> published tag.

- Fixed RC.9's recurring false `Optional runtime extraction is stale` error
  after DiffuEraser applied FrameMend's audited FP16 loader transformation.
- Runtime reuse now derives pristine source bytes from the hash-pinned
  ProPainter runtime ZIP. It accepts only the pristine loader, FrameMend's
  canonical LF overlay, or RC.9's exact legacy Windows CRLF overlay with the
  matching commit marker.
- Forged extraction manifests, altered archives, partial overlays, missing
  markers, and arbitrary source changes remain rejected.
- Clarified the recovery validation boundary: RC.9's live CUDA recovery gate
  resumed one item, while its two-input recovery coverage used a mocked
  cleaner. The earlier RC.8 hardware gate resumed a three-item batch; RC.10
  does not present that earlier result as a new live multi-item recovery run.

## v0.1.0-rc.9 — 2026-08-03

> Prerelease tag: `windows-cuda-v0.1.0-rc.9`. The public lean starter assets
> are `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.9.zip` and
> `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.9.zip.sha256` only; the extracted
> root folder is `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.9`. The bounded
> RTX 5070 Ti processing, recovery, clean-namespace/provenance, technical
> component-manifest, fresh portable bootstrap, CLI, and archive-exclusion
> gates passed on 2026-08-03. This is not a universal hardware, quality, or
> legal-compliance guarantee.
>
> **Technical compliance warning:** unresolved detector-weight and PCM-weight
> rights remain. This audit is not legal advice, and RC.9 is not represented
> as fully license-cleared. Acknowledging an unresolved entry is not permission
> or a license grant.

### FrameMend namespace and shared interfaces

- Moved the active Python package from `sorawm` to `framemend` and renamed the
  primary implementation class to `FrameMend`.
- Made RC.9 a deliberate clean namespace break: no `sorawm` import shim,
  `SoraWM` alias, `SORAWM_*` environment fallback, or legacy worker/runtime
  protocol remains in active code.
- Retained the upstream SoraWatermarkCleaner fork relationship, Git ancestry,
  untouched Apache-2.0 root license, linkedlist771 attribution and citation,
  independent-fork disclaimer, and Coda Lilitari enhancement credit.
- Replaced hard-coded modified-file lists with a diff-derived audit against the
  pinned fork base `de906cdbab0beb0413ee1d4eaa6f44c3dca98a31`.
- Added the shared `framemend.pipeline` service for ordering, model lifetime,
  collision-safe naming, output validation, recovery, cancellation,
  diagnostics, failure continuation, and individual output publication.
- Made the Web UI, supported CLI, and supported Python batch API adapters over
  that one service. CLI startup and help do not import or initialize Gradio,
  CUDA, models, downloads, or a browser.
- Added `framemend process`, `recover`, `doctor`, `models status|install`,
  `licenses [--json]`, and `web [--open-browser]`, plus
  `python -m framemend` and portable `framemend-cli.bat` entry points.
- Added deterministic multi-file/directory input resolution, optional
  recursion, collision-safe output paths, explicit single-file `--output`,
  batch `--output-dir`, default `user_data\cli_outputs\processed_<timestamp>_<id>`
  output, explicit terms gates, and exit codes 0, 1, 2, and 130.
- Added complete CLI and Python documentation in
  [docs/cli-reference.md](docs/cli-reference.md) and
  [docs/developer-guide.md](docs/developer-guide.md).

### Independent NVIDIA Denoise, Deblur, and Upscale

- Replaced the mutually exclusive cleanup selector with independent Denoise
  and Deblur toggles and strengths. Both default Off; an enabled effect
  defaults to Low with Medium, High, and Ultra choices.
- Added the advanced per-frame chain:
  `decode → optional Denoise → optional Deblur → optional Upscale → one
  download/final encode`.
- Documented Denoise-before-Deblur as a FrameMend engineering inference.
  NVIDIA describes both as same-resolution effects and Deblur as useful before
  super resolution, but does not prescribe the order of the two cleanup
  effects. The UI warns about texture loss, halos, ringing, and overprocessing.
- Added cleanup-only and all combined output names, including
  `*_denoised_deblurred`, `*_denoised_deblurred_upscaled`,
  `*_clean_denoised_deblurred`, and
  `*_clean_denoised_deblurred_upscaled`.
- Advanced the isolated NVIDIA worker protocol to schema 3. Every blocking
  NVIDIA call uses the current CUDA stream; every DLPack result is cloned
  immediately before another effect or teardown.
- Preloads selected persistent effects before decode, enforces a 2 GiB
  driver-reported free-VRAM gate for the three-effect chain, and closes in
  reverse order: Upscale → Deblur → Denoise. Effects are never moved to CPU.
- Retains native `*_clean` masters, one final derivative encode, automatic
  H.264/HEVC selection, NVENC with visible x264/x265 fallback, audio/metadata
  preservation, isolated worker termination, and separate timing metrics.
- Passed the bounded RC.9 RTX 5070 Ti three-effect gate: three consecutive
  Denoise Low → Deblur Low → Standard High UHD runs completed without an
  OOM or driver reset and retained the required VRAM headroom. The combined
  chain remains an advanced opt-in because synthetic high-contrast inspection
  still showed mild smoothing and edge halo/ringing risk.

### Recovery and portable identity

- Advanced `batch_state.json` to schema 2 and added atomic in-place migration
  of recoverable schema-1 manifests without discarding completed outputs.
- Revalidates exact saved settings and completed files and retries only
  pending/interrupted work. Dismiss marks a batch abandoned without deleting
  sources, outputs, logs, or the manifest.
- Named the portable archive
  `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.9.zip` and its extracted root
  folder `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.9`.
- Revalidates existing compatible model/runtime artifacts and writes new
  FrameMend markers without redownloading valid large files. NVIDIA terms must
  be accepted again against the new marker and exact embedded-license hashes.

### License and public-distribution remediation

- Removed the unused vendored IOPaint tree, obsolete Streamlit/server/demo
  entry points, unused demonstration media, and unused templates from the
  active public package.
- Replaced full ComfyUI_DiffuEraser extraction for ProPainter with an exact
  source-and-license allowlist and added an asset-provenance manifest for
  retained runtime assets.
- Added machine-readable
  [THIRD_PARTY_COMPONENTS.json](THIRD_PARTY_COMPONENTS.json) records with
  versions, revisions, hashes, license files, redistribution status,
  acceptance requirements, and `verified`/`unverified` status.
- Corrected PCM provenance: its pinned weight repository declares no license,
  so it is unresolved rather than Apache-2.0.
- Kept Ultralytics temporarily under its AGPL-3.0 distribution posture,
  including complete AGPL text and source location, while separately marking
  the detector-weight rights unresolved.
- Records LaMa/Big-LaMa and SpyNet/OpenMMLab code and weight provenance
  separately. A code license is not automatically a model-weight license.
- Requires the same NVIDIA, non-commercial, and unresolved-license gates in
  the Web UI, CLI, and Python batch API. Acknowledgment does not confer
  permission.
- Limits public release assets to the lean starter ZIP and SHA-256. FullOffline
  remains developer-local tooling and is blocked from CI/release uploads until
  FFmpeg corresponding-source handling, a runtime SBOM, Microsoft DLL rights,
  and all model-license entries are resolved.

### RC.9 release validation

- Passed the complete automated suite, clean-namespace/provenance audit,
  component-manifest audit, archive-exclusion audit, fresh drive-root portable
  bootstrap, and portable CLI/Web smoke checks from the clean release source.
- Passed three consecutive bounded RTX 5070 Ti
  Denoise Low → Deblur Low → Standard High UHD chains, cleanup-only,
  Denoise-only, Deblur-only, a three-video chained batch, and an above-4096
  HEVC output. Cancellation and manual recovery completed without losing prior
  outputs; audio/video duration and frame-rate checks remained synchronized;
  the isolated worker exited and VRAM returned to the pre-gate idle range.
- Performed the bounded gate with short, verified-benign synthetic clips. The
  temporal inspection found no tearing or warping, but visible smoothing and
  mild halo/ringing on saturated high-contrast edges keep combined Denoise →
  Deblur → Upscale explicitly advanced and opt-in. See
  [docs/validation/rc9-rtx-5070-ti.md](docs/validation/rc9-rtx-5070-ti.md).
- Confined the tag and lean ZIP/SHA pair to
  `andreipemberton/framemend-portable`. The upstream author's repository was
  not written to, and FullOffline was not made a public release asset.

## v0.1.0-rc.8 — 2026-08-03

> Prerelease tag: `windows-cuda-v0.1.0-rc.8`. The lean starter asset is
> `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.8.zip`, with the adjacent
> `.zip.sha256` file. The bounded RTX 5070 Ti processing and interrupted-batch
> recovery gates passed on 2026-08-03; this is not a universal hardware or
> quality guarantee.

### RC.8 processing and recovery

- Replaced the combined NVIDIA post-process selector with independent controls:
  same-resolution Cleanup (Off, Denoise, or Deblur), cleanup Strength (Low,
  Medium, High, or Ultra), Upscale (Off/On), target, upscale model, and output
  Codec (Auto, H.264, or HEVC). Cleanup and upscaling both default Off;
  Standard High is the default upscale model and Auto is the default codec.
- Added true Standard Ultra alongside Standard High and separate Clean-source
  High/Ultra modes. Standard modes are intended for typical compressed video;
  clean-source modes are intended for already-clean, high-bitrate sources.
- Added cleanup-only, upscale-only, and sequential cleanup-plus-upscale
  operation with or without watermark removal. A batch is rejected only when
  watermark removal, NVIDIA cleanup, and NVIDIA upscaling are all disabled.
- Added exact stage-aware names:
  `*_denoised`, `*_deblurred`, `*_upscaled`,
  `*_denoised_upscaled`, `*_deblurred_upscaled`,
  `*_clean_denoised`, `*_clean_deblurred`, `*_clean_upscaled`,
  `*_clean_denoised_upscaled`, and `*_clean_deblurred_upscaled`.
- Preserved batch-level GPU ordering: all native `*_clean` masters are
  validated and published first, watermark models are unloaded, and one
  isolated NVIDIA worker then performs per-frame
  `decode → optional cleanup → optional upscale → one final encode`. No
  cleanup intermediate is saved when upscaling follows it.
- Advanced the worker manifest to schema 2 while retaining schema-1
  compatibility. Every blocking NVIDIA call uses the current CUDA stream, and
  each DLPack result is cloned before another effect call or teardown. Effects
  close in reverse order without moving them to CPU.
- Added conservative codec envelopes: Auto selects H.264 when both dimensions
  are at most 4096 and HEVC when either exceeds 4096; explicit H.264 above
  4096 fails preflight with guidance, and any dimension above 8192 is rejected.
  Matching NVENC encoders, HEVC `hvc1` MP4 tagging, and visibly reported
  x264/x265 fallbacks are used.
- Added combined-effect preflight with at least 1 GiB of driver-reported VRAM
  headroom, fatal CUDA/OOM worker cleanup, reverse teardown, structured
  per-stage timings, actual codec reporting, and driver/PyTorch VRAM metrics.
  Existing `gpu.csv` temperature and utilization monitoring is retained.
- Added atomic `batch_state.json` manifests containing exact settings, source
  fingerprints, intended outputs, completed validations, failures,
  cancellation, and pending work. A localized manual recovery panel restores
  exact settings, revalidates outputs, and retries only pending/interrupted
  work; dismissing marks the batch abandoned without deleting anything.
- Disabled Process while a batch is active; Stop is enabled only during work
  and changes to “Stopping…” after the first click.
- Renamed the independent fork to **FrameMend Portable** in maintained
  documentation while retaining the prominent description **Sora watermark
  remover**, the original Apache-2.0 license and BibTeX citation, linkedlist771
  attribution, and Coda Lilitari enhancement credit. The project remains
  independent and is not endorsed by linkedlist771, OpenAI, or NVIDIA.

### Changed

- Adopted the public name **FrameMend Portable** for this independent Windows
  portable fork. Current documentation describes it as a Sora watermark
  remover optimized for NVIDIA GeForce RTX GPUs with CUDA acceleration and
  expanded temporal cleanup.
- Updated fork-owned repository links to
  `andreipemberton/framemend-portable` while retaining historical rc.1–rc.7
  tags and archive filenames. RC.8 uses the
  `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.8.zip` asset name.
- Clarified throughout the maintained documentation that FrameMend Portable is
  an Apache-2.0 fork of SoraWatermarkCleaner by linkedlist771; it is not
  affiliated with or endorsed by linkedlist771, OpenAI, or NVIDIA. Original
  attribution, the original BibTeX citation, and full Coda Lilitari enhancement
  credit remain intact.
- Standardized current feature wording on **expanded** or **advanced temporal
  cleanup** without making an unbenchmarked “best” or “better” claim.
- Added explicit modification notices to upstream-derived files changed by
  this fork, as required by Apache-2.0 section 4(b), and retained the original
  license, attribution, citation, and third-party acknowledgments.
- Added a portable-packaging regression check that the root `LICENSE` and
  `THIRD_PARTY_NOTICES.md` remain in every staged release.

### Added

- Added a localized **Mask coverage** selector for Conservative, Standard, and
  Wider scene-local presets. Standard is the default; the same stable values
  are available through the Python API and
  `SORAWM_MASK_COVERAGE=conservative|standard|wider`.
- Added robust temporal detection-box stabilization, deterministic
  watermark-location boundaries, confidence and geometry validation, bounded
  short-gap interpolation, and resolution-aware mask expansion.
- Added optional NVIDIA VFX same-resolution cleanup and Video Super Resolution.
  After explicit NVIDIA-terms acceptance, the app downloads and verifies the
  pinned official `nvidia-vfx` 0.1.0.1 wheel (about 468 MiB downloaded and
  793 MiB installed) under `user_data`.
- Added a **Remove watermarks** toggle. With it enabled, a batch creates and
  retains native `*_clean` masters before any selected NVIDIA derivative.
  With it disabled, the detector and cleaner are skipped and the untouched
  sources can run through cleanup-only, upscale-only, or chained NVIDIA work.
- Added a two-phase watermark-plus-NVIDIA path: native `*_clean` masters stream
  first, then a single isolated NVIDIA VFX worker processes successful items
  and streams exact stage-named derivatives one by one. Direct NVIDIA paths
  send original inputs to the worker without creating `*_clean` copies.
- Added aspect-preserving FHD, QHD, and UHD target envelopes plus 1.5x, 2x,
  3x, and 4x scale choices. UHD is the default and 4x is the maximum.
- Added selectable NVIDIA upscale models: Standard High (`HIGH`, default),
  Standard Ultra (`ULTRA`), Clean-source High (`HIGHBITRATE_HIGH`), and
  Clean-source Ultra (`HIGHBITRATE_ULTRA`).
- Added periodic elapsed-time status updates so long-running items remain
  visibly active between progress events.
- Added durable, local-only per-run diagnostics under
  `user_data/logs/runs/<run-id>/`: mirrored console output in `console.log`,
  periodic NVIDIA GPU telemetry in `gpu.csv`, Python fault output in
  `faults.log`, batch/model/video phase markers in `activity.json`, and one of
  `status.running.json`, `status.completed.json`, or `status.failed.json` for
  the run lifecycle. A forced reboot or system/driver failure can leave
  `status.running.json` behind; that shows only that a graceful shutdown was
  not recorded and is not proof that the application caused the crash.
- Added a localized **Stop current batch** action with an out-of-band
  cancellation signal. The NVIDIA VFX supervisor polls it about every 0.25
  seconds and terminates the worker process tree while retaining completed
  outputs and untouched source files; active cleaners and verified downloads
  stop at their next safe point.
- Added post-process stream preservation and recovery: the app makes a
  best-effort attempt to remux compatible audio, subtitles/data, chapters, and
  metadata where the derivative's output container permits. Native clean
  masters and original source files remain untouched after a skip,
  cancellation, worker failure, or mux fallback; unsupported streams can be
  omitted with a warning.
- Added selectable ProPainter and experimental DiffuEraser paths alongside
  LaMa and E2FGVI-HQ, for four Web UI cleaning-engine choices.
- Added verified, resumable, on-demand model packs with explicit license
  acceptance: approximately 0.19 GiB for ProPainter and an additional
  8.86 GiB for DiffuEraser (about 9.05 GiB with its ProPainter dependency).
- Added bounded native-resolution adapters, PyTorch SDPA, and block-level CPU
  offload for a feasible—though extremely slow—DiffuEraser path on a 16 GB GPU.
- Added model-pack manifests, dependency isolation, safe source extraction, and
  tests for artifact verification, clip boundaries, and offload wiring.
- Added complete S-Lab, CreativeML Open RAIL-M, MIT, and Apache license texts
  to portable archives; optional pack installs preserve and verify the
  applicable copies beside their downloaded artifacts.
- Added NVIDIA VFX proprietary-license notices, explicit non-default
  acceptance, embedded-license preservation, and safeguards that exclude the
  NVIDIA wheel, DLLs, and models from starter and FullOffline archives.

### Changed

- Replaced the previous unreleased upscaler implementation with NVIDIA VFX
  Video Super Resolution before publishing it as a release feature.
- Replaced whole-segment average-box imputation with preset-controlled,
  frame-rate-aware median-center stabilization. Every preset keeps scene and
  watermark-location boundaries as hard stops and requires a supported local
  track before any missing frame is masked.
- The batch lifecycle now fully releases the detector and watermark-removal
  engine before NVIDIA processing, including any model cached by an earlier
  batch when upscale-only mode is selected. NVIDIA VFX runs in one isolated
  subprocess, reuses one filter load for the phase, and releases its CUDA
  context on exit; a later cleaning batch lazily reloads its cleaner.
- Documented that Video Super Resolution may reconstruct plausible rather than
  source-authentic detail and produces a lossy H.264 or HEVC derivative,
  including inside MKV. The original source—and, when watermark removal is
  enabled, the native clean output—remains the archival/editing master. The
  current path is per-frame, constant-frame-rate SDR 8-bit. HDR/10-bit,
  rotated, anamorphic, and variable-frame-rate input is skipped rather than
  silently changed.
- Made the small first-run starter ZIP the default release artifact. It
  downloads the hash-locked private runtime, pinned FFmpeg, detector, and
  selected model packs on demand; `-FullOffline` retains the preassembled core
  runtime build.
- Kept the portable CUDA foundation fixed at **PyTorch 2.12.1+cu132** and
  TorchVision 0.27.1+cu132 instead of accepting DiffuEraser's older upstream
  Torch pins, preserving RTX 50-series `sm_120` support.
- Extended Coda Lilitari's fork credit to the four-engine integration, on-demand
  verified packs, scene/track temporal-safety rework, sequential NVIDIA VFX
  cleanup/upscaling, and interrupted-batch recovery.

### Fixed

- Advanced temporal cleaners now adaptively split a scene/track segment into
  overlapping native-resolution windows when its combined watermark ROI would
  exceed the configured pixel or side budget. Every aligned crop is preflighted
  before inference, actual overlap controls emission and blending, and only a
  genuinely unsplittable single frame fails with an actionable diagnostic.
  ProPainter and DiffuEraser never silently resize or downscale a crop.
- NVIDIA VFX post-processing now prints a concise, trustworthy console
  lifecycle: phase `START`/`READY`, per-item `START`/`ACTIVE`/`DONE`/`FAIL`,
  and a final `SUMMARY`, including the available target, quality, geometry,
  encoder, frame, elapsed-time, and output details. A worker
  `item_complete` event is treated only as provisional metadata; `DONE` is
  emitted only after the controller validates the derivative and completes
  stream restoration.
- NVIDIA VFX worker stderr is now mirrored into the persistent application log
  instead of existing only as a short in-memory error tail, retaining native
  worker diagnostics when a post-process or GPU driver fails.
- Long-running cleaner and NVIDIA post-process activity markers now refresh
  periodically without per-frame disk writes. Candidate-inspection failures
  retain their filename and traceback, and a stop request during upscaling is
  recorded as cancellation rather than a completed batch.
- DiffuEraser's VAE, BrushNet, temporal UNet, and pipeline now load directly
  in FP16 through the supported Diffusers loader path before the device-only
  CUDA move. This removes the misleading empty `float32: []` cast warnings,
  preserves any loader-declared FP32 exceptions, avoids constructing the two
  largest checkpoints fully in FP32 first, and uses Diffusers' compatibility
  mapping for the VAE weights instead of a permissive manual state-dict load.
  The exact-match, idempotent overlay also upgrades already-extracted pinned
  runtimes and refuses to modify source that does not match the audited
  commit.
- Removed DiffuEraser's unsupported teardown-time
  `pipeline.to("cpu")` call after group offloading. UNet and BrushNet groups
  already return to CPU around inference; shutdown now drops the complete
  model graph, runs garbage collection, and clears the CUDA cache without the
  misleading group-offload and FP16-on-CPU warnings.
- Fixed first-run private-Python installation on clean Windows extractions.
  The bootstrap now preloads a pinned, hash-verified Setuptools wheel and
  permits only OmegaConf's source-only `antlr4-python3-runtime==4.9.3`
  dependency to build without isolation; every other dependency remains
  wheel-only and the complete application lock remains hash-enforced.
- Prevented one isolated YOLO detection from seeding a removal mask across an
  otherwise undetected shot, and prevented long unsupported gaps from being
  filled from distant detections.
- Prevented a sandwiched one-frame spatial outlier from creating hard core
  track boundaries when compatible detections resume around it, while
  retaining its mask on that frame only.
- Reduced frame-to-frame mask-edge jitter while retaining fractional detector
  coordinates until the final outward mask rounding. Smoothing now uses actual
  frame distance and never shrinks coverage inside the raw detected box.
- Prevented optional upscaling from overwriting or replacing a successful
  native-resolution clean master.
- Isolated upscaler control events from upstream stdout/stderr progress output,
  so partial log lines cannot hide a completed item, and made every upstream
  item exception stop the shared cached worker before another video can reuse
  uncertain model state.
- Prevented target envelopes from silently downscaling already-large inputs.
  Explicit scale factors remain capped at NVIDIA VFX's 4x maximum.
- Added explicit color-range and matrix conversion around the RGB NVIDIA pipe,
  plus geometry-profile NVENC preflights and safe x264 fallback selection.
- Split temporal inference at hard scene cuts and watermark-track boundaries,
  preventing unrelated shots or watermark corners from sharing one reference
  window and reducing a source of tearing and ghosted reconstruction.
- Replaced source-name-derived passthrough, encoded-video, and audio-mux
  staging filenames with short, collision-safe names in the destination
  directory. This prevents misleading `WinError 3` failures at the legacy
  Windows path boundary without requiring users to enable long-path policy.
- Made Web UI output naming budget the complete resolved path in UTF-16 code
  units. Normal descriptive `<original>_clean` names remain unchanged; only
  genuinely unsafe names are shortened and given a stable hash.
- Added regression coverage for long no-watermark lossless remuxes, short
  atomic staging paths, deep output folders, duplicate names, and non-BMP
  Unicode filenames.
- Enforced ProPainter's fixed 960-pixel native-side limit before either
  advanced engine starts, preventing its upstream code from silently resizing
  a thin crop and avoiding a late shape mismatch.
- Removed local `__pycache__`, `.pyc`, and `.pyo` files from starter and
  full/offline archives so release ZIPs do not leak local paths or stale
  bytecode.

### Validation note

- On 2026-08-03 the bounded hardware matrix passed on an RTX 5070 Ti with
  NVIDIA driver 610.62, PyTorch 2.12.1+cu132, CUDA 13.2, and `sm_120`:
  Standard High upscale-only; Denoise Low and Deblur Low both cleanup-only and
  chained; and Auto HEVC at 4128x1024 using `hevc_nvenc` with final `hvc1`
  tagging.
- Three consecutive combined cleanup-plus-upscale invocations completed
  without OOM or driver reset. Driver-reported free VRAM after both effects
  loaded was 14.62 GiB, comfortably above the 1 GiB release threshold, so the
  combined path passed its rc.8 hardware gate.
- A three-video Gradio watermark-removal, Denoise Low, and upscale batch
  retained all three native `*_clean` masters and published all three NVIDIA
  derivatives without cleanup intermediates. Cancellation left no
  output or staging residue, the worker exited, and VRAM returned near its
  pre-run baseline.
- Exact CFR, frame count, duration, aspect ratio, color/chroma signaling,
  format metadata, stream language, and bit-identical copied audio were
  verified across the bounded outputs. After forced termination immediately
  after the first clean manifest, manual recovery preserved the first output's
  SHA-256 and retried only pending work.
- Visual review of the benign geometric-pattern fixtures found no obvious
  ringing, tearing, or warping. Denoise Low visibly softened a
  high-frequency checker texture, so Cleanup remains Off by default and Low
  strength plus output inspection remains the conservative recommendation.
- The pinned NVIDIA VFX wheel is size- and SHA-256-verified after explicit
  terms acceptance. User-side RTX 5070 Ti testing confirmed NVIDIA upscaling
  and ProPainter output quality on the processed files. The rc.6 diagnostic
  lifecycle, crash-marker survival, GPU sampler, and console lifecycle have
  automated coverage. The rc.8 release uses the named
  `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.8.zip` starter and adjacent
  `.zip.sha256` file; no NVIDIA derivative should replace an accepted native
  `*_clean` master.
- The rc.7 toggle and direct source-to-NVIDIA path passed all 176 automated
  tests, including default-on behavior, skipped cleaner/model setup,
  collision-safe `*_upscaled` naming, incremental publication, untouched
  source bytes, localized state retention, cached-model release, and
  cancellation during candidate probing or runtime setup. No new
  representative GPU render was performed for this UI-routing change.
- The adaptive DiffuEraser path completed the exact 430-frame RTX 5070 Ti input
  that previously failed on a 704x824 combined moving ROI. It retained the
  native 704x1280 geometry, 30 fps, all 430 frames, and the copied 96 kHz AAC
  source-audio stream. DiffuEraser remains explicitly experimental pending
  broader content testing.

## 2026-07-26 — Portable CUDA and streaming batch fork

### Added

- E2FGVI-HQ temporal video inpainting with overlapping clips, bounded stable
  watermark crops, verified model downloads, and an RTX 5070 Ti CUDA profile.
- Explicit multi-file browsing, repeated add-more selection, drag-and-drop,
  sequential GPU processing, cleaner reuse, and individual results displayed
  as soon as each video finishes.
- Selectable English, Russian, Ukrainian, German, and modern Choctaw Web UI
  translations, with English as the default.
- Balanced, source-faithful H.264, and FFV1/MKV lossless-master output
  profiles.
- A self-contained Windows launcher with embedded Python, FFmpeg,
  CUDA-enabled PyTorch, app-local Microsoft runtime libraries, models, caches,
  logs, temporary files, and outputs.
- Provenance-recorded portable-build tooling with a complete dependency hash
  lock, SHA-256 download verification, atomic installation, preflight checks,
  ZIP64 packaging, a release checksum, and a build manifest.
- Localized documentation, third-party notices, and regression coverage for
  cleaning, batching, recovery, output fidelity, and portable startup.

### Changed

- Tuned YOLO, LaMa, E2FGVI-HQ, and NVENC behavior for RTX 50-series GPUs using
  CUDA 13.2-capable PyTorch.
- Preserved source frame rate, color and display tags, metadata, chapters,
  compatible audio, and supported ancillary streams where the destination
  container permits.
- Copied clean source videos byte-for-byte when possible, or losslessly
  remuxed them for a lossless-master MKV, instead of needlessly re-encoding.
- Retained source container suffixes for normal outputs and used MKV only for
  lossless masters.
- Credited linkedlist771 for the original project and Coda Lilitari for this fork's
  portability, CUDA, batch, localization, temporal-inpainting, output-quality,
  and reliability work.

### Fixed

- Protected long Gradio upload names from legacy Windows path-limit failures
  using deterministic UTF-16-aware shortening.
- Preserved completed video-only results when audio or metadata muxing fails.
- Supported sources with no audio track and used AAC only when source audio
  cannot be copied into the selected container.
- Improved subpixel detection-box rounding, mask coverage, moving-corner ROI
  grouping, and short or empty watermark-track handling.
- Hardened portable startup so incomplete private runtimes are recovered
  safely and application imports cannot interfere with dependency setup.

### Commit provenance

- `ea3c184` — Optimize CUDA pipeline and add E2FGVI batch mode
- `0570662` — Make Windows CUDA build reproducibly portable
- `1eb649d` — Stream localized batch outputs in the Web UI
- `87c3434` — Harden Windows portable startup and uploads
- `b8e717f` — Preserve source fidelity and portable outputs
