# FrameMend Portable RC.14 documentation and release gate

Complete this documentation pass after the feature set and Web UI layout are
frozen, before promoting the Windows CUDA build from a prerelease.

> **Release-preparation state:** RC.14's bounded evidence must be recorded in
> the RC.14 release notes before publication.
> This checklist does not by itself establish that a tag, ZIP, or checksum is
> publicly available; verify the exact immutable GitHub release record.
> This is not a universal hardware, quality, stability, or compatibility
> guarantee. The target release tag is
> `windows-cuda-v0.1.0-rc.14`; the only eligible public binary files are
> `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.14.zip` and its adjacent
> `.zip.sha256`. Do not mark the publication checklist complete until the
> exact clean tagged commit, final archive, tests, attached checksum, GitHub
> asset digest, and fork relationship are verified.
>
> **Technical compliance warning:** the current 20-component manifest records
> 9 verified and 11 unverified entries. Unresolved detector-weight,
> PCM-weight, and E2FGVI/FuseFormer-derived-source findings remain. This
> checklist is not legal advice. Acknowledgment does not create permission,
> resolve a license, or make RC.14 fully license-cleared.

**Maintained language documents:** [English](../README.md) ·
[Русский](../README-ru.md) · [Українська](../README-uk.md) ·
[Deutsch](../README-de.md) · [Chahta Anumpa](../README-cho.md) ·
[简体中文](../README-zh.md) · [繁體中文](../README-zh-Hant.md) ·
[日本語](../README-ja.md) · [한국어](../README-ko.md) ·
[Español — Latinoamérica](../README-es-419.md) ·
[Português — Brasil](../README-pt-BR.md) · [Français](../README-fr.md) ·
[ไทย](../README-th.md) · [Tiếng Việt](../README-vi.md)

## Naming, fork status, and attribution

- Use **FrameMend Portable** as the current public project name.
- The main English subtitle must include the exact phrase
  **Sora watermark remover**.
- Describe the project as an independent Windows portable fork optimized for
  NVIDIA GeForce RTX GPUs with CUDA acceleration and expanded or advanced
  temporal cleanup. Do not claim it is “best” or “better” without a documented
  comparative benchmark.
- State clearly that it is an independent fork of
  [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
  by linkedlist771 and is not affiliated with or endorsed by linkedlist771,
  OpenAI, or NVIDIA.
- Preserve the original author attribution, Apache-2.0 license, original
  BibTeX citation, acknowledgments, and full Andrei Pemberton/Lilitari
  collaborative enhancement credit.
- Verify that all fourteen maintained language documents and Web UI choices
  use the same native labels and locale codes. Treat OpenAI's official
  [Thai](https://openai.com/th-TH/index/sora-2/) and
  [Vietnamese](https://openai.com/vi-VN/index/sora-2/) Sora 2 localizations as
  launch-market and broader audience-coverage evidence only; OpenAI's
  [launch page](https://openai.com/index/sora-2/) documents the initial
  United States/Canada rollout and provides no country-by-country popularity
  figures. Link the
  [independent report on the historical Android launch](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/),
  which names the United States, Canada, Japan, South Korea, Taiwan, Thailand,
  and Vietnam, without implying current service availability. Do not infer a verified
  popularity ranking, availability, endorsement, or a country-specific rollout
  from localized pages. Those pages now state that the original Sora experience
  was discontinued on April 26, 2026; preserve that historical boundary.
- Verify every modified upstream-derived file carries a prominent
  FrameMend-fork modification notice, as required by Apache-2.0 section 4(b).
- Audit the staged portable folder and final ZIP for the root `LICENSE`,
  `THIRD_PARTY_NOTICES.md`, and applicable complete third-party license texts.
- Use `https://github.com/andreipemberton/framemend-portable` for current
  fork-owned repository links. Keep upstream and model URLs unchanged.
- Preserve historical tag names and archive filenames. Add direct RC.14 asset
  links only after the matching ZIP and SHA-256 exist and are independently
  verified.

## License and distribution boundary

- Publish only the lean starter ZIP and its SHA-256. FullOffline is
  developer-local tooling; CI and release scripts must refuse to upload it.
- Retain the untouched upstream Apache-2.0 license and diff-derived
  modification audit against the pinned fork base.
- Include the complete Ultralytics AGPL-3.0 text and source location while
  stating that detector-weight rights remain unresolved. AGPL distribution
  compliance is not a detector-weight license.
- Record LaMa/Big-LaMa and SpyNet/OpenMMLab code and weight provenance
  separately. Never infer a model-weight license solely from a code license.
- Record that the pinned PCM weight repository declares no license; mark it
  unresolved, not Apache-2.0.
- Record E2FGVI at the granularity actually distributed: the upstream E2FGVI
  project and checkpoint are treated under CC BY-NC 4.0, while the active
  extraction also contains FuseFormer-derived source whose compared revision
  has no license declaration. Keep that active component unverified and require
  both noncommercial-terms and unresolved-license acknowledgements.
- Audit [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) and
  [THIRD_PARTY_COMPONENTS.json](../THIRD_PARTY_COMPONENTS.json). Unknown
  components may not remain silent.
- Keep the technical-audit/not-legal-advice warning prominent in the Web UI,
  CLI, Python API documentation, release notes, and all maintained READMEs.

## Audience and supported entry points

Document these adapters over the shared `framemend.pipeline` service:

1. **Portable Windows Gradio/Web UI** — the primary and recommended path for
   normal Windows users.
2. **Portable CLI** — `framemend-cli.bat`, with full batch feature parity.
3. **Source/installed CLI** — `framemend` or `python -m framemend`.
4. **Source-run Gradio/Web UI** — `framemend web`; it prints the URL and opens
   no browser unless `--open-browser` is supplied.
5. **Supported Python batch API** — `framemend.pipeline`, intended for
   developers and scripts.

The old `sorawm` import, `SoraWM` alias, and `SORAWM_*` environment variables
must fail or remain absent by design. Schema-1 recovery migration is data
preservation, not legacy API compatibility.

Link and validate [the CLI reference](cli-reference.md) and
[the developer guide](developer-guide.md).

The user-facing guide should lead with the portable Web UI while documenting
the CLI as fully supported. Neither path should require knowledge of a system
Python, Git, FFmpeg, CUDA Toolkit installation, or ComfyUI.

## Windows extraction guidance

Recommend one exact short path:

```text
C:\FM
```

Explain that users must not run the application from inside the ZIP. A short,
drive-root folder reduces path depth for Python packages, model caches,
temporary files, and third-party tools. It is defense in depth in addition to
the application's own safe staging-name and output-name handling; it is not a
request to weaken Windows security or require the system-wide long-path policy.

Also advise against deeply nested Downloads/Desktop folders, cloud-synced
folders, and network drives for the first test.

## Updater documentation and immutable-release gate

- Treat RC.12 only as historical background: it was the first updater-aware
  release and that earlier transition required a manual installation. Do not
  present RC.12 as the current installation instruction.
- State plainly that RC.14 is the current one-time manual clean-install boundary because the
  RC.12/RC.13 Windows PowerShell 5.1 release parser and versioned archive-root
  contract cannot accept RC.14's fixed `FM` archive root. Require a
  clean `C:\FM` install and warn against merging runtimes, caches,
  updater transactions, or pending recovery state.
- Document only the portable Web-launch path: after a clean RC.14 installation, `run.bat` checks at
  most once per day and shows an opt-in prompt with **No** as the default.
  Normal CLI commands never prompt for or implicitly apply updates.
- Require one exact newer release from `andreipemberton/framemend-portable`.
  GitHub must report it as published and immutable, and its tag, channel,
  canonical ZIP name, size, and API-provided SHA-256 must agree with the
  expected candidate. Draft, mutable, ambiguous, same-version, older, skipped-
  prerelease, malformed, or mismatched-channel releases are ineligible.
- Require the downloaded ZIP digest, safe single-root archive shape, strict
  schema-1 `UPDATE_MANIFEST.json` inventory, and manifest-bound schema-1
  `launcher.dat` to agree before apply. The managed inventory excludes the two
  metadata files to avoid a hash cycle; `launcher.dat` binds the exact final
  manifest bytes.
- Require staged validation before replacement, rollback on a pre-commit
  failure, `launcher.dat` installation last, and successful reopening of the
  Web launcher. An active batch must never be killed to update.
- Confirm that update ownership excludes `models/`, `python/`, `ffmpeg/`, and
  `user_data/`. Outputs, logs, downloaded components, terms markers, and batch-
  recovery state must survive both success and rollback.
- Document offline, timeout, GitHub API limit, malformed response, decline,
  download failure, digest mismatch, and invalid archive as nonblocking: the
  already installed version starts and a bounded local diagnostic is retained.
- Audit schema-6 `PORTABLE_BUILD.json` for the exact version, release tag,
  `preview` channel, source commit, updater schema, repository, immutable-
  release requirement, private roots, and launcher-file list.

## Screenshot walkthrough

The RC.14 screenshots were captured after the Web UI freeze and replace the
historical RC.12 set. They show the preserve-master control, complete language
selector, compact names, and current output behavior. The images use short,
locally generated,
verified-benign synthetic clips. The crops must show only FrameMend controls and
synthetic filenames; they must not show File Explorer, an internal folder tree,
a terminal, a browser account, a machine-private path, or a video frame. The
maintained files are:

1. `images/rc14/02-web-ui-home.jpg`
2. `images/rc14/03-synthetic-multi-file-selection.jpg`
3. `images/rc14/04-nvidia-denoise-deblur-chain.jpg`
4. `images/rc14/05-nvidia-upscale-settings.jpg`
5. `images/rc14/06-synthetic-batch-active.jpg`
6. `images/rc14/07-synthetic-completed-outputs.jpg`

The maintained walkthrough must cover, in order:

1. The downloaded release assets and which ZIP a new user should choose,
   explained in text with verified links and checksums rather than a screenshot.
2. Extracting the complete ZIP to a short drive-root folder and launching
   `run.bat`, explained in text without capturing the user's Explorer layout or
   internal directory structure.
3. First-launch private-runtime and FFmpeg preparation, explained in text with
   the expected progress and failure states rather than a terminal screenshot.
4. The local browser page and confirmation that it binds to `127.0.0.1`.
5. Selecting multiple videos with **Browse and add videos**, including
   Ctrl/Shift multi-select and adding another selection.
6. Choosing a cleaning engine, output profile, language, independent NVIDIA
   Denoise, Deblur, and Upscale controls, both cleanup strengths, target,
   upscale model, the advanced overprocessing warning, output codec, and the
   default-on **Keep watermark-removed master** control.
7. Any first-use model download and license-acceptance prompt. For either
   NVIDIA cleanup or upscaling, capture the unchecked-by-default acceptance
   control, links to all three NVIDIA terms, download progress, and ready
   state.
8. Starting and stopping a batch, including what completed files are retained.
9. Individual results appearing as each video completes.
10. The output-folder rule and where results are saved, explained in text; do
    not capture the user's Explorer window, internal folder structure, or a
    machine-private absolute path.
11. Native `*_clean` masters and representative direct/chained NVIDIA
    derivatives using the naming matrix below.
12. The manual **Recover interrupted batch** panel, Resume, Dismiss, and the
    most common recovery/log messages.
13. The portable CLI help, representative `process` command, default
    `user_data\cli_outputs\b_<timestamp>_<id>` directory, and
    `recover`/`doctor`/`licenses` commands.

Use only short, verified-benign, user-owned demonstration clips; do not fetch
random public videos for documentation. Redact usernames, unrelated files,
browser accounts, access tokens, and machine-specific private details. Add
concise alt text and a caption to every screenshot. Do not use Explorer or
internal-directory screenshots in published documentation.

## Output locations and naming

State these rules explicitly in both the quick-start guide and the detailed
reference:

- A portable Gradio batch is saved beneath:

  ```text
  <portable-folder>\user_data\gradio_outputs\
      b_YYYYMMDD_HHMMSS_xxxxxx\
  ```

  The exact permanent folder for the current batch is displayed in the Web UI.

- A source-run Gradio batch defaults to:

  ```text
  <repository>\gradio_outputs\b_YYYYMMDD_HHMMSS_xxxxxx\
  ```

  If `FRAMEMEND_DATA_DIR` is set, it instead uses:

  ```text
  <FRAMEMEND_DATA_DIR>\gradio_outputs\b_YYYYMMDD_HHMMSS_xxxxxx\
  ```

- A portable or source CLI batch defaults to:

  ```text
  <data-root>\cli_outputs\b_<timestamp>_<id>\
  ```

  `--output FILE` requires exactly one resolved input. `--output-dir DIR`
  supports any batch size. Inputs from files and directories are deduplicated
  and sorted deterministically; directory traversal is non-recursive unless
  `--recursive` is supplied. Existing files and source files are never
  overwritten; collisions receive numeric suffixes.

- Normal completed masters retain the source container where possible and use
  `<original-name>_clean.<source-extension>`. Lossless masters use MKV.
- NVIDIA VFX outputs are separate lossy derivatives. Document the exact matrix:

  | Processing | Output |
  | --- | --- |
  | Watermark only | `*_clean` |
  | Direct Denoise / Deblur | `*_dn` / `*_db` |
  | Direct Denoise + Deblur | `*_dn_db` |
  | Direct upscale | `*_up` |
  | Direct cleanup + upscale | `*_dn_up` / `*_db_up` |
  | Direct Denoise + Deblur + upscale | `*_dn_db_up` |
  | Watermark + cleanup | `*_clean_dn` / `*_clean_db` |
  | Watermark + Denoise + Deblur | `*_clean_dn_db` |
  | Watermark + upscale | `*_clean_up` |
  | Watermark + one cleanup + upscale | `*_clean_dn_up` / `*_clean_db_up` |
  | All four | `*_clean_dn_db_up` |

  Define the compact tokens beside every user-facing matrix: `_clean` is
  watermark removal, `_dn` is Denoise, `_db` is Deblur, and `_up` is Upscale;
  tokens remain in stage order.

  When watermark removal is enabled, retain and publish the native clean master
  by default. If the user clears **Keep watermark-removed master** or passes
  `--no-preserve-clean-master`, delete only that generated clean file after the
  NVIDIA derivative validates and a fresh strong validation confirms that the
  generated clean file is unchanged. Never delete a user-replaced or edited
  file. Failure, cancellation, or fatal NVIDIA setup must surface the retained
  validated clean fallback and keep it recoverable; watermark-only always keeps
  its sole output, and source/existing files are never deleted or overwritten. When cleanup is followed by
  upscaling, no cleanup-only encoded intermediate is saved.
- Document the conservative 220-UTF-16-unit budget applied to Web upload paths,
  generated outputs, and explicit outputs before processing. Automatic names
  may be shortened deterministically; explicit paths must be fitted or rejected
  with guidance rather than failing deep in Python or FFmpeg.
- Document the aspect-preserving FHD/QHD/UHD and 1.5x/2x/3x/4x target choices,
  UHD default, 4x maximum, and Standard High (default), Standard Ultra,
  Clean-source High, and Clean-source Ultra model choices.
- Document Denoise and Deblur as independently Off by default, each with its
  own Low (default), Medium, High, and Ultra strength; Upscale Off by default;
  and Codec Auto (default), H.264, and HEVC. Selecting both cleanup effects
  must show an advanced overprocessing warning.
- Document that Auto uses H.264 only when both dimensions are at most 4096 and
  HEVC when either dimension is above 4096; explicit H.264 above 4096 fails
  preflight, and any dimension above 8192 is rejected. Document visible
  x264/x265 fallback reporting and HEVC `hvc1` tagging.
- State the per-frame order as `decode → optional Denoise → optional Deblur →
  optional Upscale → one final encode`. State clearly that both cleanup
  effects are same-resolution and that the Denoise-before-Deblur order is a
  FrameMend engineering inference, not an NVIDIA-prescribed order.
- State that the initial NVIDIA path supports SDR 8-bit sources and rejects
  HDR/10-bit input. Do not describe the per-frame API integration as temporal.
- Explain schema-3 atomic `batch_state.json`, schema-1/schema-2 migration,
  exact-setting restoration, output revalidation, pending-only retry, and
  Dismiss marking a batch abandoned without deleting anything. External
  recovery state uses flat `.fm-b\<batch-id>.json` sidecars; legacy
  `processed_*\batch_state.json` and
  `.framemend-batches\<id>\batch_state.json` remain readable in place.
- Document CLI exit codes 0, 1, 2, and 130; explicit terms gates; collision
  handling; recovery; and individual output publication. The CLI must never
  import or initialize Gradio.

## Required validation before capturing screenshots

The bounded RC.9 RTX 5070 Ti gate passed on the documented machine. The exact
scope, measurements, visual limitations, and distribution warnings are in the
[RC.9 validation report](validation/rc9-rtx-5070-ti.md). Passing this bounded
gate must never be presented as a universal guarantee.

- Start from the exact release-candidate starter ZIP, not the development
  checkout.
- Test a fresh drive-root extraction as a standard Windows user.
- Complete first launch and a second launch using the prepared private runtime.
- Confirm RC.11 cannot self-update and the documented RC.12 transition is
  manual. From RC.12, test the daily-check throttle, default-**No** decline,
  explicit acceptance, prompt suppression for every normal CLI path, and
  successful post-update reopen.
- Exercise offline startup, timeout, GitHub API failure or limit, malformed
  response, draft/mutable release, wrong channel, same/older version, skipped
  prerelease, duplicate/missing asset, wrong canonical name or size, asset
  SHA-256 mismatch, unsafe ZIP paths, case collisions, unexpected files,
  manifest mismatch, and invalid `launcher.dat`. Every case must leave the
  installed version startable and must not partially commit the candidate.
- Force apply failures before and during managed-file replacement. Verify
  rollback, confirm that `launcher.dat` is committed last, and hash sentinels
  under `models/`, `python/`, `ffmpeg/`, and `user_data/` before and after both
  success and rollback. Include completed outputs, logs, accepted-term markers,
  and a pending schema-3 recovery manifest among those sentinels.
- Confirm the exact clean RC.14 archive contains schema-6
  `PORTABLE_BUILD.json`, strict schema-1 `UPDATE_MANIFEST.json`, updater schema
  2, fixed `FM` archive root, and schema-1 `launcher.dat`; independently
  recompute every managed size/SHA-256 and the
  launcher's final manifest digest. GitHub must mark the promoted release
  immutable and expose the matching asset digest before automatic apply is
  described as available.
- Verify the updater validates incoming archives under
  `user_data\updates\<transaction>\p\FM`, optional ProPainter source extracts to
  `models\optional\propainter\runtime\src`, transient extraction siblings use
  bounded `.fm-src-*` names, and atomic recovery-state writes use bounded
  `.fm-s-<uuid>.tmp` names. Verified legacy `source-c846187` is retired only
  after the replacement succeeds.
- Process a safe multi-video Sora 2 batch through Gradio and inspect every
  advertised output path and filename.
- Exercise no-watermark passthrough, one actual watermark removal, Stop current
  batch, both preserve-master settings, and one optional-model first-use path.
- Treat the 2026-08-03 rc.8 two-effect results as historical context only.
  They do not satisfy the RC.9 three-effect gate.
- Run three consecutive bounded RTX 5070 Ti
  Denoise Low → Deblur Low → Standard High UHD invocations. Require at least
  2 GiB driver-reported free VRAM headroom with all three effects loaded and no
  OOM or driver reset.
- Validate Denoise-only, Deblur-only, both cleanups without upscaling,
  upscale-only, Auto HEVC above 4096, a three-video full-chain batch,
  cancellation, exact CFR/frame/duration/aspect, color/chroma and metadata
  signaling, audio sync, worker exit, VRAM return, and visual texture,
  halo/ringing, tearing, and warping checks.
- Force termination after a completed stage. Confirm schema-3 manual resume
  retains validated outputs, retries only pending work, and migrates a
  schema-1 fixture without deleting any output. Confirm Dismiss deletes
  nothing.
- Exercise a real multi-item timestamp-only source rewrite: confirm strong
  digest validation accepts unchanged bytes, rejects changed bytes of the same
  size, upgrades a proven legacy Gradio cache identity, and leaves arbitrary
  legacy paths strict.
- Confirm recovery validation and bounded errors are visible, recovery controls
  stay disabled while active, a duplicate Resume is rejected server-side, and
  only outputs newly completed by the current attempt are returned to Gradio.
- Inspect the lean starter archive and confirm it excludes the NVIDIA wheel,
  DLLs, models, `user_data`, and all FullOffline payloads. Confirm installed
  NVIDIA files preserve embedded licenses under `user_data`.
- Run all CLI help commands without model loading, downloads, CUDA
  initialization, Gradio startup, or browser opening. Run single-file,
  multi-file, directories with and without recursion, every stage combination,
  explicit output, output directory, collision, partial failure, cancellation,
  recovery, doctor, model status/install, and license inspection.
- Retake screenshots after any UI wording, layout, filename, or output-folder
  change.

## Documentation deliverables

- A short visual quick start linked near the top of `README.md`.
- A detailed portable Windows guide linked from the release notes.
- A separate [developer page](developer-guide.md) for source Web use and the
  shared Python API, plus the [complete CLI reference](cli-reference.md).
- Matching output-location and troubleshooting language in all maintained
  translations.
- A final link and screenshot check against the published release assets.
- New RC.14 screenshots with matching entries in `ASSET_PROVENANCE.json`,
  captured only after UI freeze and without any Explorer/internal-path view.
- After all gates pass, verify that the exact RC.14 tag, ZIP, `.sha256`, commit,
  GitHub digest, and fork relationship match. Only then replace
  release-target wording with published-release wording and add direct asset
  links.
