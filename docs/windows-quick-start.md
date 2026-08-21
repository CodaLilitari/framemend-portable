# FrameMend Portable — visual Windows quick start

FrameMend Portable is an independent Windows-portable **Sora watermark
remover** fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. It is optimized for NVIDIA GeForce RTX GPUs with CUDA
acceleration and expanded temporal cleanup. It is not affiliated with or
endorsed by linkedlist771, OpenAI, or NVIDIA.

The FrameMend fork is maintained and released by **Andrei Pemberton**
([@andreipemberton](https://github.com/andreipemberton)), with development
collaboration from **Lilitari**, the project's AI coding collaborator. Lilitari
is a credit name, not a GitHub account or repository owner.

> **RC.14 prerelease identity:** the release tag is
> `windows-cuda-v0.1.0-rc.14`, and the only eligible public binary files are
> `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.14.zip` plus its adjacent
> `.zip.sha256`. This guide does not by itself establish that either asset is
> currently available; verify the immutable release record and checksum on the
> Releases page. Its bounded runtime, GPU, NVENC, NVIDIA VFX, and two-item
> recovery evidence is recorded in the
> [RC.14 release notes](release-notes/windows-cuda-v0.1.0-rc.14.md); it is
> not a universal hardware, visual-quality, stability, or compatibility
> guarantee. The screenshots below remain the unchanged RC.12 captures from
> the local Web UI using short, locally generated,
> verified-benign synthetic clips. They show controls and synthetic-only
> filenames, never video frames or machine-private paths.
>
> **Technical license warning:** detector-weight and PCM-weight rights remain
> unresolved. Ultralytics is temporarily distributed under AGPL-3.0 with its
> source location and full license text, but that does not resolve the
> detector-weight rights. This is not legal advice, and acknowledgment is not
> permission or a license grant. Review
> [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md) and
> [THIRD_PARTY_COMPONENTS.json](../THIRD_PARTY_COMPONENTS.json).

**Languages:** [English](../README.md) · [Русский](../README-ru.md) ·
[Українська](../README-uk.md) · [Deutsch](../README-de.md) ·
[Chahta Anumpa](../README-cho.md) · [中文](../README-zh.md)

For full option details, licensing notes, troubleshooting, and the complete
output-name matrix, see the
[complete Windows user guide](windows-user-guide.md) and the
[detailed one-click portable guide](../one-click-portable.md). Command-line
users should use the [CLI reference](cli-reference.md); developers should use
the [source, Python, and Web guide](developer-guide.md).

## 1. Download and fully extract

Verify the prerelease on the Releases page, then download the canonical
[`FrameMend-Portable-Windows-CUDA-v0.1.0-rc.14.zip`](https://github.com/andreipemberton/framemend-portable/releases/download/windows-cuda-v0.1.0-rc.14/FrameMend-Portable-Windows-CUDA-v0.1.0-rc.14.zip)
and adjacent
[`.zip.sha256`](https://github.com/andreipemberton/framemend-portable/releases/download/windows-cuda-v0.1.0-rc.14/FrameMend-Portable-Windows-CUDA-v0.1.0-rc.14.zip.sha256).
Those URLs do not by themselves prove that the files are available. Use the
adjacent SHA-256 file to verify the download. Do
not use GitHub's automatically generated **Source code** archives as the
portable app.

The ZIP has one short top-level folder. Extract it so the app is at:

```text
C:\FrameMend
```

Do not launch the application from inside the ZIP. Avoid a deeply nested
Downloads or Desktop folder, a cloud-synced folder, or a network drive for the
first test. The short path is defense in depth for Python packages, model
caches, and temporary files. FrameMend also uses short collision-safe staging
names, so enabling the system-wide Windows long-path policy is not required.
Setup checks its path budget before creating caches or downloading anything;
it does not change Windows policy or create a mapped drive.

Double-click `C:\FrameMend\run.bat`.

### First updater-enabled transition

RC.12 must be installed manually once: RC.11 and earlier do not contain the
update checker or apply protocol. After that transition, portable Web launches
through `run.bat` check at most once per day for a newer eligible release. The
prompt is opt-in and defaults to **No**. Normal CLI commands never prompt for
or install updates.

RC.14 is another one-time manual boundary: the RC.12/RC.13 Windows PowerShell
5.1 checker mishandled GitHub responses containing multiple releases, and its
archive contract required a versioned top-level folder. Install RC.14 cleanly
at `C:\FrameMend`. Its updater schema 2 fixes the parser and establishes the
fixed `FrameMend` archive root used by later automatic updates. Keep the prior
folder as rollback; copy only finished user-owned outputs or settings, and do
not merge runtimes, updater transactions, caches, or pending recovery state.

Automatic apply is restricted to one exact newer immutable release from
`andreipemberton/framemend-portable`. GitHub API metadata must identify the
canonical ZIP and its SHA-256, the archive's strict `UPDATE_MANIFEST.json`
must match every managed application file, and `launcher.dat` must bind that
same manifest. A verified update is staged before any replacement, commits
`launcher.dat` last, and reopens FrameMend. A decline, offline computer,
timeout, malformed response, mutable release, download failure, or validation
failure starts the already installed version without blocking normal use.

The updater never replaces or deletes `models/`, `python/`, `ffmpeg/`, or
`user_data/`. Downloaded models and runtimes, outputs, logs, and interrupted-
batch recovery data remain in the extracted folder.

When an accepted update changes the pinned Python/PyTorch dependency contract,
the reopened launcher detects that mismatch entirely in PowerShell before it
runs private Python or initializes CUDA. It prepares the new verified runtime,
moves the last committed runtime into the fixed `.fmold` rollback folder,
validates the replacement, and only then starts FrameMend. Exactly one immediate
previous generation is retained; the deterministic six-character folder name
preserves the verified Windows path budget. If promotion is interrupted before
the new marker is committed, the next launch restores the validated `.fmold`
generation. A current matching runtime is reused without reinstalling it.

When rebuilding, the launcher also copies a valid existing Gradio upload-cache
hash seed into the staged runtime. This preserves authentication of compatible
cached uploads used by interrupted-batch recovery; it does not accept a changed
source or weaken the saved source fingerprint.

The intended RC.14 public-release boundary remains the lean starter ZIP and
separate `.sha256` only. FullOffline remains local developer tooling and must
not be uploaded by release scripts or CI.

## 2. Let the first launch finish

Leave the first-launch window open. The lean starter prepares verified CPython
3.13.15 and pip 26.2.1 artifacts, PyTorch 2.13.0+cu130 and TorchVision
0.28.0+cu130, and retained stable FFmpeg `n8.1.2-34-g9b6c8969e0` inside the
extracted folder. The refreshed private
runtime also pins Gradio 6.25.0, FastAPI 0.141.1, Starlette 1.6.0, Pillow
12.3.0, Requests 2.34.2, and security-updated Diffusers 0.40.0 while retaining
Transformers 5.14.1. Detector and cleaning-model files download
and verify only when first needed. Python, Git, FFmpeg, the CUDA Toolkit, and
ComfyUI do not need to be installed system-wide.

When preparation finishes, the local Web UI opens on `127.0.0.1`. A later
launch reuses the prepared private runtime when its exact release contract is
still current.

![FrameMend Portable RC.12 local Web UI home and language selector, with no video frame or input filename shown](images/rc12/02-web-ui-home.jpg)

*Figure 1 — The prepared RC.12 portable app serves its Web UI locally at
`127.0.0.1`. The control-only capture shows no video frame, source filename,
account, or machine path.*

## 3. Select the work and settings

English is the default Web UI language. Russian, Ukrainian, German, and modern
Choctaw are also selectable.

Leave **Remove watermarks** enabled for Sora watermark removal. Choose the
cleaning engine, mask coverage, and output profile. Use **Browse and add
videos** to open the Windows multi-file picker:

- hold Ctrl or Shift to select several files;
- click the button again to append another selection; or
- drag several MP4, MOV, AVI, or MKV files into the list.

The originals are never overwritten.

![FrameMend Portable RC.12 multi-file selection showing exactly three SYNTHETIC_ONLY input filenames, enabled Process, disabled Stop, and no video frame](images/rc12/03-synthetic-multi-file-selection.jpg)

*Figure 2 — `Browse and add videos` selected three locally generated
`SYNTHETIC_ONLY_…` test-pattern clips. The button can be used again to append
more files. Process is enabled, Stop is disabled, and no video frame or machine
path is shown.*

## 4. Optional NVIDIA cleanup and upscaling

The independent NVIDIA controls support:

- **Denoise:** independently Off by default, with Low (default), Medium, High,
  or Ultra strength;
- **Deblur:** independently Off by default, with its own Low (default), Medium,
  High, or Ultra strength;
- **Upscale:** Off by default;
- **Target:** aspect-preserving FHD, QHD, UHD (default), or 1.5x–4x;
- **NVIDIA quality:** Standard High (default), Standard Ultra, Clean-source
  High, or Clean-source Ultra; and
- **Codec:** Auto (default), H.264, or HEVC.

Denoise and Deblur may be enabled separately or together. When both are
selected, the advanced chain is:

```text
Denoise → Deblur → Upscale
```

That order is a FrameMend engineering inference, not an NVIDIA-prescribed
two-cleanup order. Deblurring noisy input can amplify artifacts, so the UI
warns about texture loss, halos, ringing, and overprocessing. FrameMend makes
one final NVIDIA derivative and does not save a cleanup-only intermediate.
When watermark removal is enabled, the native `*_clean` master is still
published and retained.

Turn **Remove watermarks** off to run Denoise-only, Deblur-only, both
same-resolution cleanup effects, upscale-only, or a cleanup-plus-upscale chain
directly on the unchanged source.

Selecting cleanup or upscaling reveals an unchecked NVIDIA terms control.
First use requires explicit acceptance of the NVIDIA Software License
Agreement, AI Product Terms, and Open Model License. Only then does FrameMend
download and verify the pinned NVIDIA VFX runtime beneath `user_data`; the
portable ZIP does not redistribute it.

![FrameMend Portable RC.12 Denoise and Deblur controls enabled at Low, with the advanced cleanup warning and no video frame shown](images/rc12/04-nvidia-denoise-deblur-chain.jpg)

*Figure 3 — Denoise and Deblur are independent. Enabling both reveals the
advanced overprocessing warning and preserves the Denoise → Deblur order. This
settings-only capture shows no video frame or input filename.*

![FrameMend Portable RC.12 NVIDIA upscale target, codec, quality, and explicit terms controls, with no video frame shown](images/rc12/05-nvidia-upscale-settings.jpg)

*Figure 4 — Upscaling has independent target, quality, and codec controls.
NVIDIA processing remains unavailable until the user explicitly accepts the
linked NVIDIA terms. Only Web UI controls are visible; no video frame or input
filename is shown.*

## 5. Start, monitor, or stop the batch

Click **Process selected videos** once. Videos run sequentially for stable GPU
use. While work is active, the Process button is disabled and **Stop current
batch** is enabled. Each validated result appears in **Completed videos —
available immediately** instead of waiting for the whole queue.

A Stop request preserves completed outputs, native clean masters, and all
source files.

![Active FrameMend Portable RC.12 batch showing three SYNTHETIC_ONLY input filenames, Process disabled, Stop enabled, and no video frame](images/rc12/06-synthetic-batch-active.jpg)

*Figure 5 — During an active batch, `Process selected videos` is disabled,
`Stop current batch` is enabled, and the status identifies the current item.
The visible files are locally generated `SYNTHETIC_ONLY_…` test patterns;
no source or output video frame and no machine path are shown. Validated files
stream into the completed-results list as each item finishes.*

## 6. Find the individual output files

The exact permanent folder is displayed in the Web UI. Portable batches are
stored beneath:

```text
<portable-folder>\user_data\gradio_outputs\
    processed_YYYYMMDD_HHMMSS_xxxxxx\
```

FrameMend does not create a combined results ZIP. Representative suffixes
include:

- watermark removal: `*_clean`;
- direct Denoise or Deblur: `*_denoised` or `*_deblurred`;
- direct Denoise plus Deblur: `*_denoised_deblurred`;
- direct upscale: `*_upscaled`; and
- watermark removal plus both cleanups and upscale:
  `*_clean_denoised_deblurred_upscaled`.

See the [detailed guide](../one-click-portable.md) for the exact naming matrix.

![FrameMend Portable RC.12 completed batch showing Outputs 3 and three SYNTHETIC_ONLY clean filenames, with no video frame or machine path](images/rc12/07-synthetic-completed-outputs.jpg)

*Figure 6 — The local Web UI reports `Processing complete. Outputs: 3` and
lists each generated `_clean` file individually. Validated videos remain in
the permanent output directory reported by the UI; there is no combined
results ZIP. No video frame or machine path is shown.*

## 7. Recover interrupted work manually

The shared Web UI/CLI pipeline writes a schema-3 `batch_state.json` atomically
after setup and every validated item or stage. On a later launch, **Recover
interrupted batch** appears only when unfinished work is recoverable. A
recoverable schema-1 or schema-2 manifest remains loadable and upgrades
atomically on its next write without discarding completed outputs.

- **Resume selected batch** restores the saved settings, revalidates existing
  files, and retries only pending or interrupted work. RC.14 stores a strong
  source digest and can safely accept a timestamp-only rewrite only after the
  current bytes still prove the saved content identity. Its legacy Gradio
  compatibility path is restricted to a configured, content-addressed Gradio
  upload cache; path or size changes remain rejected.
- **Dismiss** marks that recovery record abandoned without deleting sources,
  outputs, logs, or the manifest.

During a resume, the recovery controls remain disabled and a server-side lock
rejects duplicate Resume requests. The status reports when validation has
finished and shows bounded failure details. The output list contains only files
newly completed by that resume attempt; older validated outputs stay safely in
the listed output folder without being republished or rehashed by Gradio.

Default Web batches keep `batch_state.json` in the displayed batch folder.
CLI runs that reuse a chosen `--output-dir` keep separate manifests under
`.framemend-batches\<batch-id>\batch_state.json`, so later runs cannot replace
earlier recovery state.

The recovery panel is intentionally absent when no recoverable manifest
exists. When it appears, Resume revalidates completed files and retries only
pending stages; Dismiss abandons the recovery record without deleting user
files.

## Web UI, command line, and Python

The portable Web UI remains the recommended graphical Windows interface.
Portable CLI users run `framemend-cli.bat`; source users run `framemend` or
`python -m framemend`. CLI outputs default to:

```text
<portable-folder>\user_data\cli_outputs\
    processed_<timestamp>_<id>\
```

The Web UI, CLI, and supported Python API all use `framemend.pipeline`. RC.9
is a clean namespace break with no `sorawm` import shim, `SoraWM` alias, or
`SORAWM_*` fallback. See the [CLI reference](cli-reference.md) for every
processing combination and the [developer guide](developer-guide.md) for the
Python API.
