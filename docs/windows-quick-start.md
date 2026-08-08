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

> **RC.12 candidate status:** RC.12 is the first updater-aware candidate. It
> carries forward the RC.11 recovery fixes and the bounded RC.9 RTX 5070 Ti
> release gate from the documented test machine. No new GPU or complete RC.12
> release validation is claimed until
> the clean-tag gates finish. This is not a universal hardware, quality,
> stability, or compatibility guarantee. The target release tag is
> `windows-cuda-v0.1.0-rc.12`, and the intended public files are
> `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.12.zip` plus its adjacent
> `.zip.sha256`. The screenshots below were captured after the RC.9 UI freeze
> from a fresh drive-root portable extraction using short, locally generated,
> verified-benign clips. See the
> [bounded validation report](validation/rc9-rtx-5070-ti.md) for the tested
> scope and limitations.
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
[detailed one-click portable guide](../one-click-portable.md). Command-line
users should use the [CLI reference](cli-reference.md); developers should use
the [source, Python, and Web guide](developer-guide.md).

## 1. Download and fully extract

Download
`FrameMend-Portable-Windows-CUDA-v0.1.0-rc.12.zip` and its adjacent
`.zip.sha256` from the
[FrameMend Portable releases page](https://github.com/andreipemberton/framemend-portable/releases).
Use the adjacent SHA-256 file to verify the download. Do not use GitHub's
automatically generated **Source code** archives as the portable app.

Fully extract the ZIP beneath a short local drive-root path, for example:

```text
C:\FrameMend-Portable-Windows-CUDA-v0.1.0-rc.12\
D:\FrameMend-Portable-Windows-CUDA-v0.1.0-rc.12\
```

Do not launch the application from inside the ZIP. Avoid a deeply nested
Downloads or Desktop folder, a cloud-synced folder, or a network drive for the
first test. The short path is defense in depth for Python packages, model
caches, and temporary files. FrameMend also uses short collision-safe staging
names, so enabling the system-wide Windows long-path policy is not required.

Double-click `run.bat` in the extracted folder.

### First updater-enabled transition

RC.12 must be installed manually once: RC.11 and earlier do not contain the
update checker or apply protocol. After that transition, portable Web launches
through `run.bat` check at most once per day for a newer eligible release. The
prompt is opt-in and defaults to **No**. Normal CLI commands never prompt for
or install updates.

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
keeps the preceding one under `python.previous.<timestamp>`, validates the
replacement, and only then starts FrameMend. A current matching runtime is
reused without reinstalling it.

The RC.12 public-release boundary remains the lean starter ZIP and separate
`.sha256` only. FullOffline remains local developer tooling and must not be
uploaded by release scripts or CI.

## 2. Let the first launch finish

Leave the first-launch window open. The lean starter prepares a verified
private CPython 3.12/PyTorch CUDA runtime and FFmpeg inside the extracted
folder. Detector and cleaning-model files download and verify only when first
needed. Python, Git, FFmpeg, the CUDA Toolkit, and ComfyUI do not need to be
installed system-wide.

When preparation finishes, the local Web UI opens on `127.0.0.1`. A later
launch reuses the prepared private runtime when its exact release contract is
still current.

![FrameMend RC.9 local Web UI after first-launch preparation](images/rc9/02-first-launch-local-ui.png)

*Figure 1 — The prepared RC.9 portable app serves its Web UI locally at
`127.0.0.1`. A later launch reuses the private runtime in the extracted
folder.*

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

![Three benign test videos selected in the FrameMend RC.9 batch list](images/rc9/03-batch-selection-controls.png)

*Figure 2 — `Browse and add videos` accepts multiple files in one selection and
can be used again to append more. This documentation run used a
locally generated, benign test set containing three test-pattern videos.*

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

![Independent Denoise and Deblur controls in FrameMend RC.9](images/rc9/04-nvidia-cleanup-chain.png)

*Figure 3 — Denoise and Deblur are independent. Enabling both reveals the
advanced overprocessing warning and preserves the Denoise → Deblur order.*

![FrameMend RC.9 NVIDIA upscale settings and explicit terms gate](images/rc9/05-nvidia-upscale-and-terms.png)

*Figure 4 — Upscaling has independent target, quality, and codec controls.
NVIDIA processing remains unavailable until the user explicitly accepts the
linked NVIDIA terms.*

## 5. Start, monitor, or stop the batch

Click **Process selected videos** once. Videos run sequentially for stable GPU
use. While work is active, the Process button is disabled and **Stop current
batch** is enabled. Each validated result appears in **Completed videos —
available immediately** instead of waiting for the whole queue.

A Stop request preserves completed outputs, native clean masters, and all
source files.

![An active FrameMend RC.9 batch with Process disabled and Stop enabled](images/rc9/06-active-batch-controls.png)

*Figure 5 — During an active batch, `Process selected videos` is disabled,
`Stop current batch` is enabled, and the status identifies the current item.
Validated files stream into the completed-results list as each item finishes.*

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

![Completed individual FrameMend RC.9 outputs and their permanent output folder](images/rc9/07-completed-individual-outputs.png)

*Figure 6 — Each validated video is listed individually and remains beneath
the exact `user_data\gradio_outputs\processed_…` folder shown in the UI. There
is no combined results ZIP.*

## 7. Recover interrupted work manually

The shared Web UI/CLI pipeline writes a schema-3 `batch_state.json` atomically
after setup and every validated item or stage. On a later launch, **Recover
interrupted batch** appears only when unfinished work is recoverable. A
recoverable schema-1 or schema-2 manifest remains loadable and upgrades
atomically on its next write without discarding completed outputs.

- **Resume selected batch** restores the saved settings, revalidates existing
  files, and retries only pending or interrupted work. RC.12 stores a strong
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
