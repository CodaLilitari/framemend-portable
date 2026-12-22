# FrameMend Portable v0.1.1 Windows user guide

> **v0.1.1 — account migration only:** the canonical repository is [CodaLilitari/framemend-portable](https://github.com/CodaLilitari/framemend-portable).
> The maintainer reports restrictions on both GitHub accounts. The links below identify intended release assets; they do not prove publication or public access.
> Existing packages do not switch accounts automatically. Use a verified ZIP in a fresh folder and retain the old installation; see [manual migration](account-migration.md). A locally supplied package can be installed without public GitHub access, but first-launch component downloads still need network access.
> Processing code and dependencies are unchanged. The v0.1.0 test evidence and RC.14 screenshots are historical; no new GPU test is claimed.
> [FrameMend-Portable-Windows-CUDA-v0.1.1.zip](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip) · [SHA-256](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256)

FrameMend Portable is a Windows CUDA fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner).
It is designed for local Sora video watermark removal, optional same-resolution
NVIDIA cleanup, and optional NVIDIA upscaling. FrameMend is independent and is
not affiliated with or endorsed by linkedlist771, OpenAI, or NVIDIA.

This guide leads with the browser-based interface. The portable command line
uses the same batch pipeline and is covered later.

> **v0.1.1 stable release identity:** this guide targets v0.1.1 and tag
> `windows-cuda-v0.1.1`. The only eligible public binary assets are the
> canonical lean starter ZIP and adjacent checksum. This guide does not by
> itself establish their current availability; verify the immutable release
> record and checksum on the Releases page. The screenshots are RC.14
> synthetic, control-only captures of the unchanged stable UI; bounded v0.1.0
> evidence is in the [release notes](release-notes/windows-cuda-v0.1.0.md).

## Before you start

You need:

- 64-bit Windows 10 22H2 or Windows 11.
- A compatible NVIDIA RTX GPU and a current NVIDIA driver. Studio and Game
  Ready drivers use the same CUDA driver stack; Studio is recommended for long
  creator workloads, while Game Ready is supported when it meets the required
  CUDA level.
- Internet access during first launch and when installing optional model packs
  or the NVIDIA runtime.
- A writable extracted folder. Do not run FrameMend from inside the ZIP.
- Enough free disk space for the private Python runtime, optional model packs,
  native clean masters, and any upscaled derivatives. UHD outputs can be much
  larger than their sources.
- Video files you own or are authorized to process.

By default, the portable Web UI keeps its private runtime, models, caches,
logs, recovery records, and outputs inside the extracted portable folder.
There are deliberate exceptions: CLI `--output` and `--output-dir` can publish
files elsewhere, and `FRAMEMEND_DATA_DIR` can place the managed data root
elsewhere. It does not require a system-wide Python installation or PowerShell
upgrade.

### Use a short extraction path

Extract the portable folder directly under a drive letter:

```text
C:\FM
```

This is recommended even when Windows long-path support is enabled. FFmpeg,
Python packages, temporary files, uploaded filenames, and third-party model
code do not all handle long paths identically. A short drive-root extraction
prevents avoidable failures without renaming your original videos.

## Install and first launch

1. Verify the stable release on the Releases page, then download the canonical
   `FrameMend-Portable-Windows-CUDA-v0.1.1.zip`
   and adjacent
   `.zip.sha256`.
   Those URLs do not by themselves prove that the files are available. Do not
   use GitHub's automatically generated
   **Source code** archives.
2. Verify the published SHA-256 checksum before extraction.
3. Extract the ZIP so the app is at `C:\FM`.
4. Double-click `C:\FM\run.bat`.
5. Leave the launcher running while it prepares the private runtime.

Do not extract v0.1.1 over a running older installation. Do not move an
installation while a batch is active or still needs recovery; its manifest
contains exact paths. RC.14 introduced the one-time manual clean-install
boundary because the RC.12/RC.13 checker could not enumerate a multi-release
GitHub response and expected a versioned archive root. Stop the old app, install
stable v0.1.1 cleanly at
`C:\FM`, and keep the old folder as rollback. Copy only finished
user-owned outputs or settings; do not merge `python`, `ffmpeg`, updater
transactions, caches, or pending recovery state. Let model packs revalidate or
reinstall. Never run the application from inside the ZIP.

On a fresh installation, the launcher downloads or reuses exact pinned
artifacts, builds a private Python runtime, installs the release-locked PyTorch
CUDA stack and application dependencies, verifies FFmpeg, then runs a CUDA
preflight before starting the local Web UI.

If a newer FrameMend release changes its dependency lock, the launcher detects
the stale runtime **before starting private Python or CUDA**, builds the new
runtime in the short `.fm-py` staging directory, verifies it, moves the last
committed runtime into the fixed `.fmold` rollback directory, and only then
starts the updated app. FrameMend retains exactly one immediate previous runtime
generation. The fixed six-character staging and rollback names keep the
verified Windows path budget deterministic; an interrupted promotion restores
the committed `.fmold` generation before another rebuild. Users do not inherit
an older installation's PyTorch or dependency versions unless they deliberately
replace managed release files.

After the clean v0.1.1 installation, `run.bat` may check GitHub for a newer
eligible schema-2 release at most once per day. The prompt
defaults to **No**. Declining does not download an update ZIP or change managed
application files. Offline or failed checks continue with the installed
version. Portable CLI commands never prompt for updates.

## The local Web UI

FrameMend binds to `127.0.0.1` by default. The page is served by your own
computer and is not a public upload service.

The default language is English. Russian, Ukrainian, German, modern Choctaw,
Simplified Chinese, Traditional Chinese, Japanese, Korean, Latin American
Spanish, Brazilian Portuguese, and French are selectable from the language
control. Changing the language does not change processing settings.

![FrameMend Portable RC.14 local Web UI home with its complete language selector, with no video frame or input filename shown](images/rc14/02-web-ui-home.jpg)

*Figure 1 — The RC.14 Web UI is served locally and defaults to English. This
control-only capture shows no video frame, source filename, account, or
machine path.*

### Add one or many videos

- Click the file selector and use Windows' multi-select controls to choose
  several videos at once.
- Or drag a group of videos onto the upload area.
- The batch runs sequentially on one GPU. FrameMend does not launch parallel
  GPU model jobs.
- Individual completed outputs appear as each item finishes. The batch is not
  held until a ZIP archive can be created.

![FrameMend Portable RC.14 multi-file selection showing exactly three SYNTHETIC_RC14 input filenames, enabled Process, disabled Stop, and no video frame](images/rc14/03-synthetic-multi-file-selection.jpg)

*Figure 2 — `Browse and add videos` selected three locally generated
`SYNTHETIC_RC14_…` test-pattern clips. Process is enabled before the batch
starts and Stop is disabled. No video frame, account, or machine path is
shown.*

The permanent output directory is shown in the interface. Portable Web batches
normally live under:

```text
<portable-folder>\user_data\gradio_outputs\b_<timestamp>_<id>\
```

The files shown in the browser are the same individual files stored in that
folder.

## Choose processing stages

At least one processing stage must be enabled. The stages always run in this
order:

```text
optional watermark removal
    -> optional NVIDIA Denoise
    -> optional NVIDIA Deblur
    -> optional NVIDIA Upscale
    -> one final encode for the NVIDIA chain
```

Denoise before Deblur is a FrameMend engineering choice: deblurring noisy
material can amplify noise. Selecting both cleanup effects is an advanced
option and may remove real fine texture. Start at **Low** and compare results.

### Watermark removal

Watermark removal is enabled by default. Choose a cleaning engine based on the
shot:

- **LaMa** — fastest spatial fallback; useful for simple backgrounds.
- **E2FGVI-HQ** — temporal inpainting for moving footage.
- **ProPainter** — temporal alternative that can preserve structure well.
- **DiffuEraser** — highest-compute diffusion option for difficult motion and
  texture, with separate noncommercial terms.
- **Unblend** — for your own clips only. It computes the picture back under your
  own measured mark instead of painting over it, and refuses clips that carry
  anyone else's. It is listed only when the private profile of your mark is
  installed in `models\unblend`; see the
  [README](../README.md#unblend--recovery-under-your-own-mark).

Use **Mask coverage** to control how conservatively the detected watermark
region is expanded and stabilized. More coverage can prevent partial remnants,
but too much can replace surrounding real detail. Unblend does not use it.

Use the source-faithful output when you want a broadly playable native clean
master. Lossless masters are valuable for editing but may be large and can
stutter in ordinary media players; playback difficulty alone does not prove
the file is corrupt.

### NVIDIA same-resolution cleanup

NVIDIA cleanup is off by default.

- **Denoise** reduces noise and compression contamination without changing
  dimensions.
- **Deblur** restores edge definition without changing dimensions.
- Each effect has Low, Medium, High, and Ultra strengths.
- Denoise and Deblur may be enabled independently or together.

Cleanup-only processing is supported. Turn watermark removal and upscaling off,
then enable at least one cleanup effect.

![FrameMend Portable RC.14 Denoise and Deblur controls enabled at Low, with the advanced cleanup warning and no video frame shown](images/rc14/04-nvidia-denoise-deblur-chain.jpg)

*Figure 3 — Denoise and Deblur are independent controls. When both are
enabled, the Web UI states the Denoise → Deblur → optional Upscale order and
warns about overprocessing. This settings-only capture shows no video frame or
input filename.*

### NVIDIA upscaling

Upscaling is off by default. When enabled:

- **Target:** FHD, QHD, UHD, or 1.5x through 4x.
- **Model:** Standard High is the default for ordinary compressed Sora video.
  Standard Ultra is stronger. Clean-source High and Clean-source Ultra are for
  already-clean, high-bitrate material.
- **Codec:** Auto chooses H.264 when both output dimensions are at most 4096 and
  HEVC when either dimension exceeds 4096. Explicit H.264 or HEVC overrides are
  available for advanced use.

For supported constant-frame-rate (CFR) input, FrameMend preserves aspect ratio
and the supported CFR cadence. A portrait source remains portrait; a landscape
source remains landscape. Target presets fit inside the selected envelope
without stretching, and FrameMend never downscales a source to satisfy a target.
The NVIDIA path currently accepts SDR 8-bit input only and refuses probable
variable-frame-rate input, HDR or greater-than-8-bit video, non-square pixels,
and rotation/display-matrix input rather than silently changing them. Auto
selects HEVC when either output dimension exceeds 4096; an explicit H.264
request then fails preflight, and any output dimension above 8192 is rejected.

![FrameMend Portable RC.14 NVIDIA upscale target, codec, quality, default-on clean-master retention, and explicit terms controls, with no video frame shown](images/rc14/05-nvidia-upscale-settings.jpg)

*Figure 4 — Upscaling exposes independent target, codec, quality, and the
default-on **Keep watermark-removed master** control.
The NVIDIA terms acknowledgement is explicit and unchecked in this capture.
Only Web UI controls are visible; no video frame or input filename is shown.*

## Terms and license acknowledgements

FrameMend does not treat a checkbox saved in an old manifest as a permanent
credential. A new Web processing or recovery invocation shows the
acknowledgements required by its exact settings; the CLI requires the matching
explicit flags.

You may see:

- The current 20-component technical inventory reports 9 verified and 11
  unverified entries.
- Noncommercial model terms for E2FGVI-HQ, ProPainter, or DiffuEraser.
- NVIDIA VFX terms for Denoise, Deblur, or Upscale.
- An unresolved-license warning for every watermark-removal run that uses the
  detector, which is every engine except Unblend, because the detector-weight
  rights remain unresolved; some model-weight entries, such as
  DiffuEraser's PCM weight, are unresolved as well. The active E2FGVI-HQ
  extraction is also unverified because its nested FuseFormer-derived source
  has no license declaration at the compared revision, even though the
  upstream E2FGVI project and checkpoint are treated under CC BY-NC 4.0.

Read the notices before accepting. The component manifest and license inspector
are technical compliance aids, not legal advice, and acceptance warnings do not
create permission that a component license does not grant.

## Start, monitor, and stop a batch

1. Confirm the selected files, processing stages, target, output quality, and
   required acknowledgements.
2. Click **Process** once.
3. While work is active, Process is disabled and Stop is enabled.
4. After Stop is clicked once, it changes to **Stopping...** while the current
   native operation exits safely.

The console and persistent diagnostics distinguish detection, model setup,
cleanup, upscaling, encoding, validation, and remux stages. NVIDIA processing
runs in an isolated worker so its native CUDA allocations are released when the
batch ends or is stopped.

![Active FrameMend Portable RC.14 batch showing three SYNTHETIC_RC14 input filenames, Process disabled, Stop enabled, and no video frame](images/rc14/06-synthetic-batch-active.jpg)

*Figure 5 — A local synthetic-only three-video batch is active. The three
visible files are generated test patterns named `SYNTHETIC_RC14_…`; Process is
disabled and Stop is enabled while work is running. No source or output video
frame and no machine path are shown.*

## Output naming

FrameMend keeps names predictable and collision-safe:

| Enabled stages | Typical suffix |
|---|---|
| Watermark removal | `_clean` |
| Denoise only | `_dn` |
| Deblur only | `_db` |
| Denoise + Deblur | `_dn_db` |
| Upscale only | `_up` |
| Denoise + Upscale | `_dn_up` |
| Deblur + Upscale | `_db_up` |
| Denoise + Deblur + Upscale | `_dn_db_up` |
| Watermark + all NVIDIA stages | `_clean_dn_db_up` |

The compact stage tokens are `_clean` (watermark removal), `_dn` (Denoise),
`_db` (Deblur), and `_up` (Upscale), always in processing order. Automatic
Web uploads, CLI outputs, and explicit output paths are fitted to a conservative
220-UTF-16-unit Windows path budget before processing begins.

When watermark removal is enabled, the native `*_clean` master is retained and
published even when NVIDIA processing follows by default. Clear **Keep
watermark-removed master** to omit that generated file after the NVIDIA
derivative validates **and** a fresh strong validation confirms that the
generated clean file is unchanged. FrameMend does not delete a user-replaced or
edited file. Failure, cancellation, or fatal NVIDIA setup surfaces the retained
validated clean fallback and keeps it recoverable; watermark-only jobs always
keep their output. NVIDIA cleanup and upscaling use
one final encode; FrameMend does not hide a lossy cleanup intermediate between
those stages.

Existing files and source videos are never overwritten. A numeric suffix is
added when a requested output name already exists.

![FrameMend Portable RC.14 completed batch showing Outputs 3 and three compact SYNTHETIC_RC14 chained-output filenames, with no video frame or machine path](images/rc14/07-synthetic-completed-outputs.jpg)

*Figure 6 — The local Web UI reports `Processing complete. Outputs: 3` and
lists each synthetic `_clean_dn_db_up` video individually as soon as it is validated.
No video frame, account, or machine path is shown.*

## Recover an interrupted batch

Every normal batch folder has an atomically written `batch_state.json`
containing exact settings, source identities, intended outputs, completed
validations, failures, pending work, and cancellation state. External recovery
state is stored as a flat `.fm-b\<batch-id>.json` sidecar beneath the configured
data root. Existing `processed_*\batch_state.json` and
`.framemend-batches\<id>\batch_state.json` manifests remain readable in place
for recovery.

Recovery is manual:

1. Reconnect the drive and launch the **same portable extraction** that owns the
   batch.
2. Look for **Recover interrupted batch** near the top of the Web UI.
3. Select the pending batch and review its restored settings.
4. Re-accept the currently required terms.
5. Click **Resume selected batch** once.

The Web UI only discovers manifests under the launched installation's configured
output root. It does not search every drive or every old FrameMend extraction.
If the recovery panel is absent, first confirm that the original drive is
connected and that you launched the folder containing its `user_data` directory.

On Resume, FrameMend:

- Strictly revalidates completed outputs by path, size, nanosecond timestamp,
  and SHA-256. A changed completed output is invalidated and retried.
- May accept a pending source whose timestamp alone drifted only after a strong
  content digest matches; path or size changes are refused, and same-size files
  are never trusted blindly.
- Preserves valid completed native masters and derivatives.
- Retries only pending, interrupted, running, failed, or invalidated stages.
- Restores the exact saved processing settings.
- Disables Resume, Dismiss, and the selector while recovery is active.
- Streams only outputs completed during the current attempt to the Web result
  list. Completed outputs are still SHA-validated once, but older files are not
  then republished and rehashed a second time by Gradio.
- Continues later items after an individual item failure where safe.

Choosing **Dismiss** marks the manifest abandoned. It does not delete outputs,
sources, or recovery data.

### Bounded RC.12 recovery rehearsal

On August 15, 2026, the RC.12 validation build resumed a bounded two-item
rehearsal cloned from a real stalled 120-item RC.9 batch. Both completed clean
masters were strongly revalidated, and only their pending NVIDIA stages ran.

Results on an RTX 5070 Ti:

| Check | Item 1 | Item 2 |
|---|---:|---:|
| Source clean master | 704x1280, 30 fps | 704x1280, 30 fps |
| Final derivative | 2112x3840, 30 fps | 2112x3840, 30 fps |
| Duration | 13.9 s | 14.8 s |
| Duration delta | 0.000 s | 0.000 s |
| Audio | 1 AAC stream retained | 1 AAC stream retained |
| Final video | H.264, yuv420p, BT.709 | H.264, yuv420p, BT.709 |
| Manifest validation | SHA-256/size/mtime matched | SHA-256/size/mtime matched |

The recovery finished with zero pending stages, zero failures, and zero
warnings. The isolated NVIDIA worker exited, transient staging files were
removed, VRAM returned to baseline, and the original RC.9 manifest remained
byte-for-byte unchanged. This validates the bounded recovery path; it is not a
claim that every model, GPU, input format, or 60-item continuation has been
tested.

## Portable CLI

The CLI and Web UI use the same `framemend.pipeline` service. Help and version
commands do not initialize CUDA, start Gradio, open a browser, or download
models.

Open PowerShell in the extracted folder:

```powershell
.\framemend-cli.bat --help
.\framemend-cli.bat doctor
.\framemend-cli.bat licenses
.\framemend-cli.bat models status
```

### Watermark removal only

```powershell
.\framemend-cli.bat process .\input.mp4 `
  --watermark `
  --cleaner propainter `
  --output-quality source-faithful `
  --accept-noncommercial-terms `
  --accept-unresolved-licenses `
  --output-dir .\outputs
```

### NVIDIA cleanup only

```powershell
.\framemend-cli.bat process .\input.mp4 `
  --no-watermark `
  --denoise low `
  --deblur low `
  --accept-nvidia-terms `
  --output-dir .\outputs
```

### Upscale only

```powershell
.\framemend-cli.bat process .\input.mp4 `
  --no-watermark `
  --upscale uhd `
  --upscale-model standard-high `
  --codec auto `
  --accept-nvidia-terms `
  --output-dir .\outputs
```

### Full chain

```powershell
.\framemend-cli.bat process .\clips `
  --watermark `
  --cleaner diffueraser `
  --denoise low `
  --deblur low `
  --upscale uhd `
  --upscale-model standard-high `
  --codec auto `
  --accept-noncommercial-terms `
  --accept-nvidia-terms `
  --accept-unresolved-licenses `
  --output-dir .\outputs
```

Directories are non-recursive unless `--recursive` is added. Inputs are
deduplicated and sorted deterministically. `--output FILE` requires one input;
`--output-dir DIR` supports batches.

### CLI recovery

List recoverable CLI batches in the default `user_data\cli_outputs` root:

```powershell
.\framemend-cli.bat recover
```

The bare command lists recoverable CLI batches only beneath that default root;
it does not search every drive, Web output root, or custom output destination.

Search a custom root previously supplied with `--output-dir`:

```powershell
.\framemend-cli.bat recover --root D:\FrameMend-Outputs
```

Resume one exact manifest:

```powershell
.\framemend-cli.bat recover `
  "C:\FM\user_data\gradio_outputs\b_...\batch_state.json" `
  --accept-noncommercial-terms `
  --accept-nvidia-terms `
  --accept-unresolved-licenses
```

An exact Web or CLI `batch_state.json` may be supplied positionally as shown,
provided its original files and configured data/output roots are still
available.

CLI exit codes are `0` for complete success, `1` when one or more items fail,
`2` for usage/setup/preflight failure, and `130` for cancellation.

For the complete command matrix, see [CLI reference](cli-reference.md).

## Troubleshooting

### No recovery panel appears

- Confirm the drive containing the interrupted batch is connected.
- Launch the portable folder that contains that batch's `user_data` directory.
- Confirm `batch_state.json` is under the displayed Web output root.
- Completed or deliberately abandoned manifests are not offered for recovery.
- Do not move or rename source files while a batch is pending unless you intend
  to rebind or recreate the recovery state.

### Recovery appears idle

- Give completed-output validation time to hash large prior files.
- Read the visible recovery status; v0.1.1 reports validation progress.
- Check `user_data\logs\runs\<run-id>\activity.json` for the current phase.
- Check `events.jsonl`, `console.log`, `faults.log`, and `gpu.csv` in the same
  run directory.
- Do not click Resume repeatedly. The UI and server both reject duplicate
  recovery runs.

### A path cannot be found

- Move the portable extraction to a short drive-root folder.
- Keep source filenames, output directories, and extraction names reasonably
  short.
- FrameMend shortens collision-safe output names, but third-party runtimes may
  still encounter legacy Windows path limits.
- Enabling Windows long paths can help compatible applications; it is not a
  substitute for a short portable path.

### NVIDIA processing does not start

- Confirm a compatible RTX GPU and current driver are installed.
- Run `.\framemend-cli.bat doctor`.
- Re-read and accept the current NVIDIA terms when prompted.
- Check free VRAM and close other GPU-heavy applications.
- Review `gpu.csv` for memory, utilization, temperature, power, and driver
  telemetry.
- A structurally recognized stale FrameMend-managed NVIDIA runtime is rebuilt
  atomically from the exact cached wheel. Foreign, corrupt-marker, or linked
  runtime trees are refused and preserved; follow the exact setup error and do
  not fabricate marker files or recursively delete broad model/runtime roots.

### The GPU driver resets

- Return GPU core and memory offsets to stock, including Afterburner profiles.
- Reboot, then retry one short file before a large batch.
- Use Low cleanup strengths first.
- Preserve the run log, `gpu.csv`, manifest, and completed outputs for diagnosis.
- Completed validated files remain available even when a later item fails.

### A lossless master stutters or loses sync during playback

- Test in a professional editor or player with good support for the master
  codec before assuming corruption.
- Inspect container duration, stream time bases, and audio timestamps with
  FFprobe.
- Use the source-faithful MP4 for ordinary playback and delivery.
- Keep the lossless master for editing or archival workflows where its size and
  decode load are acceptable.

## Documentation screenshot privacy policy

FrameMend documentation screenshots use only short, verified-benign
user-owned or synthetic clips. A documentation capture must not expose a real
pending batch or open and display a user's video frame. Before publication,
every image is checked for usernames, browser accounts, tokens, unrelated
files, machine-private paths, and real input/output filenames; those details
must be excluded or redacted. Every published figure also needs concise alt
text, a useful caption, recorded source provenance, and a visual privacy check.
