# FrameMend Portable — visual Windows quick start

FrameMend Portable is an independent Windows-portable **Sora watermark
remover** fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. It is optimized for NVIDIA GeForce RTX GPUs with CUDA
acceleration and expanded temporal cleanup. It is not affiliated with or
endorsed by linkedlist771, OpenAI, or NVIDIA.

> **RC.8 prerelease:** This guide matches the released v0.1.0-rc.8 starter ZIP.
> The screenshots below were captured from a fresh drive-root extraction of
> that build. The batch examples use short, locally generated, benign test
> patterns rather than downloaded media.

For full option details, licensing notes, troubleshooting, and the complete
output-name matrix, see the
[detailed one-click portable guide](../one-click-portable.md). Developers
should use the separate
[source Gradio and Python API guide](developer-guide.md).

## 1. Download and fully extract

Download the lean Windows CUDA starter ZIP from the
[FrameMend Portable releases page](https://github.com/andreipemberton/framemend-portable/releases).
Choose the named FrameMend portable ZIP, not GitHub's automatically generated
**Source code** archives, and verify the accompanying SHA-256 file when one is
provided.

Fully extract the ZIP beneath a short local drive-root path, for example:

```text
C:\FrameMend-Portable\
D:\FrameMend-Portable\
```

Do not launch the application from inside the ZIP. Avoid a deeply nested
Downloads or Desktop folder, a cloud-synced folder, or a network drive for the
first test. The short path is defense in depth for Python packages, model
caches, and temporary files. FrameMend also uses short collision-safe staging
names, so enabling the system-wide Windows long-path policy is not required.

Double-click `run.bat` in the extracted folder.

The published release supplies the starter ZIP and a separate `.sha256` file.
The screenshot sequence begins after extraction so it does not imply that
GitHub's generated source archives are runnable portable builds.

## 2. Let the first launch finish

Leave the first-launch window open. The lean starter prepares a verified
private CPython 3.12/PyTorch CUDA runtime and FFmpeg inside the extracted
folder. Detector and cleaning-model files download and verify only when first
needed. Python, Git, FFmpeg, the CUDA Toolkit, and ComfyUI do not need to be
installed system-wide.

When preparation finishes, the local Web UI opens on `127.0.0.1`. A later
launch reuses the prepared private runtime.

![FrameMend Portable local Web UI after a successful fresh first launch](images/rc8/02-first-launch-local-ui.png)

*Figure 1 — After the fresh first-launch preparation completed, the FrameMend
Portable Web UI opened locally at `127.0.0.1`. Later launches reuse the private
runtime stored inside the extracted folder.*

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

![Three benign test videos selected in the FrameMend batch list](images/rc8/03-batch-selection-controls.png)

*Figure 2 — `Browse and add videos` accepts multiple files in one selection and
can be used again to append more. This documentation run selected three
locally generated test-pattern videos.*

## 4. Optional NVIDIA cleanup and upscaling

The independent NVIDIA controls support:

- **Cleanup:** Off by default, or same-resolution Denoise/Deblur;
- **Strength:** Low by default, then Medium, High, or Ultra;
- **Upscale:** Off by default;
- **Target:** aspect-preserving FHD, QHD, UHD (default), or 1.5x–4x;
- **NVIDIA quality:** Standard High (default), Standard Ultra, Clean-source
  High, or Clean-source Ultra; and
- **Codec:** Auto (default), H.264, or HEVC.

Cleanup runs before optional upscaling. When both are enabled, FrameMend makes
one final NVIDIA derivative and does not save a cleanup-only intermediate.
When watermark removal is enabled, the native `*_clean` master is still
published and retained.

Selecting cleanup or upscaling reveals an unchecked NVIDIA terms control.
First use requires explicit acceptance of the NVIDIA Software License
Agreement, AI Product Terms, and Open Model License. Only then does FrameMend
download and verify the pinned NVIDIA VFX runtime beneath `user_data`; the
portable ZIP does not redistribute it.

![Expanded NVIDIA cleanup and upscale controls with the terms box unchecked](images/rc8/04-nvidia-controls-and-terms.png)

*Figure 3 — Cleanup and upscaling are independent. Selecting either reveals
the NVIDIA terms control, which remains unchecked until the user explicitly
accepts it. The pinned runtime is downloaded only after that acceptance.*

## 5. Start, monitor, or stop the batch

Click **Process selected videos** once. Videos run sequentially for stable GPU
use. While work is active, the Process button is disabled and **Stop current
batch** is enabled. Each validated result appears in **Completed videos —
available immediately** instead of waiting for the whole queue.

A Stop request preserves completed outputs, native clean masters, and all
source files.

![An active three-video FrameMend batch with the Stop control enabled](images/rc8/05-active-batch-streaming.png)

*Figure 4 — During an active batch, `Process selected videos` is disabled,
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
- direct upscale: `*_upscaled`; and
- all three stages: `*_clean_denoised_upscaled` or
  `*_clean_deblurred_upscaled`.

See the [detailed guide](../one-click-portable.md) for the exact naming matrix.

![Completed individual clean videos and their permanent output folder](images/rc8/06-output-folder-and-names.png)

*Figure 5 — Each validated video is listed individually and remains beneath
the exact `user_data\gradio_outputs\processed_…` folder shown in the UI. There
is no combined results ZIP.*

## 7. Recover interrupted work manually

FrameMend writes an atomic `batch_state.json` after setup and every validated
item or stage. On a later launch, **Recover interrupted batch** appears only
when unfinished work is recoverable.

- **Resume selected batch** restores the saved settings, revalidates existing
  files, and retries only pending or interrupted work.
- **Dismiss** marks that recovery record abandoned without deleting sources,
  outputs, logs, or the manifest.

![Recover interrupted batch panel with Resume and Dismiss controls](images/rc8/07-recovery-panel.png)

*Figure 6 — The recovery panel appears only when unfinished work is
recoverable. Resume revalidates completed files and retries pending stages;
Dismiss abandons the recovery record without deleting user files.*

## Web UI versus command line

The portable Gradio/Web UI is the primary and recommended Windows interface.
FrameMend rc.8 does **not** provide a supported end-user video-processing CLI.
Developers can run the source Gradio interface or call the Python API with an
explicit output path; see the [developer guide](developer-guide.md).
