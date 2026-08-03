# SoraWatermarkCleaner — Portable CUDA + Streaming Batch Fork

**English** | [Русский](README-ru.md) | [Українська](README-uk.md) |
[Deutsch](README-de.md) | [Chahta Anumpa](README-cho.md) |
[中文](README-zh.md)

> The original [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> was created by **linkedlist771**. This fork's Windows portability, RTX
> 50-series CUDA profile, batch queue, four-engine cleaning path, scene/track
> temporal safety, optional NVIDIA VFX Video Super Resolution post-process,
> NVENC path, and
> source-preservation/recovery hardening were designed and implemented by
> **Lilitari**.

SoraWatermarkCleaner detects the moving Sora watermark with a YOLO model and
inpaints the detected region. Use it only on videos you own or are authorized
to modify.

Fork development history is tracked in [CHANGELOG.md](CHANGELOG.md).

**Project description:** Windows-portable Sora watermark remover with
multi-file batch processing, individual clean outputs, LaMa, E2FGVI-HQ,
ProPainter, experimental DiffuEraser, source-faithful NVENC and lossless-master
output profiles, optional NVIDIA VFX upscaling, RTX 50-series CUDA tuning,
and five selectable Web UI locales. CUDA is required for all temporal engines
and NVIDIA upscaling; LaMa has a slower CPU fallback. Enhanced by Lilitari.

<table>
  <tr>
    <td width="50%">
      <h3 align="center">Watermark removed</h3>
      <video src="https://github.com/user-attachments/assets/8cdc075e-7d15-4d04-8fa2-53dd287e5f4c" width="100%"></video>
    </td>
    <td width="50%">
      <h3 align="center">Original</h3>
      <video src="https://github.com/user-attachments/assets/4f032fc7-97da-471b-9a54-9de2a434fa57" width="100%"></video>
    </td>
  </tr>
</table>

## What this fork improves

- A self-bootstrapping, location-independent Windows launcher
- A private Python 3.12 runtime and FFmpeg kept inside the extracted folder
- Stable CUDA 13.2 PyTorch with native RTX 50-series (`sm_120`) support
- Click-to-browse multi-video selection, repeated add-more selection, and
  drag-and-drop
- A default-on **Remove watermarks** toggle: keep it enabled for individual
  `*_clean` outputs, or disable it to send the selected source videos directly
  to NVIDIA Video Super Resolution as an upscale-only batch
- Selectable English, Russian, Ukrainian, German, and modern Choctaw web UI;
  English is always the default
- Four cleaning engines: fast frame-batched LaMa, E2FGVI-HQ, optional
  ProPainter, and experimental DiffuEraser
- Optional NVIDIA VFX Video Super Resolution either after cleaning or directly
  from the untouched source, with separate `*_clean_upscaled` or `*_upscaled`
  derivatives and a verified, terms-gated first-use runtime download
- Hard scene cuts and watermark-track jumps split temporal inference, so
  unrelated shots or watermark positions are not mixed in one model window
- Selectable Conservative, Standard, and Wider mask coverage with validated
  scene-local box smoothing and bounded gap recovery
- Selectable balanced, high-quality H.264, and FFV1 lossless-master output
  profiles, with NVENC acceleration and automatic x264 fallback
- Exact no-reencode passthrough when no watermark is detected
- Bit-for-bit compatible audio copying, with high-quality AAC only as a
  compatibility fallback
- Source frame-rate, color tags, container metadata, and chapters preserved
  where the edited output format permits
- A complete hash-locked Windows dependency set plus SHA-256 verification and
  atomic installation for Python, pip, FFmpeg, and all three model files
- App-local Microsoft C++ runtime files, so PyTorch does not depend on a
  preinstalled Visual C++ Redistributable
- Local caches, models, temporary files, logs, and outputs — no dependency on a
  developer's AppData or Torch cache
- Audio-merge recovery that preserves a successfully cleaned video
- Local-only Gradio binding on `127.0.0.1` by default

## CUDA requirement — read this first

| Mode | Requirement | Notes |
|---|---|---|
| **LaMa (Fast)** | NVIDIA CUDA recommended, not mandatory | Has a much slower CPU fallback |
| **E2FGVI-HQ (Temporal Quality)** | **NVIDIA GPU with working CUDA driver required** | Established temporal option; model downloads on demand |
| **ProPainter (High Quality)** | **NVIDIA CUDA required** | Optional ~0.19 GiB non-commercial model pack |
| **DiffuEraser (Experimental)** | **NVIDIA CUDA required** | Adds ~8.86 GiB after ProPainter; extremely slow and not GPU-output validated on this machine |
| **NVIDIA Video Super Resolution (optional post-process)** | **NVIDIA CUDA required** | Pinned NVIDIA VFX 0.1.0.1; first use requires NVIDIA-terms acceptance and downloads about 468 MiB |
| **High-quality output** | Compatible NVIDIA driver/GPU recommended | NVENC P7/CQ16; automatically falls back to x264 |
| **Lossless master** | CPU FFV1 encoder included | Very large MKV; intended for archival/editing |

The bootstrap fixes the runtime at **PyTorch 2.12.1+cu132** and TorchVision
0.27.1+cu132, with native `sm_120` support. Users do **not** need to install the
CUDA Toolkit, system Python, Git, FFmpeg, or modify `PATH`. They do need a
current NVIDIA display driver for CUDA modes. Do not install an optional
backend's upstream requirements over this runtime: DiffuEraser's upstream pins
an older Torch build that would remove the proven RTX 50-series path.

## One-click portable Windows use

### Requirements

- 64-bit Windows 10 22H2 or Windows 11
- Internet access on first launch
- A writable extracted folder
- A current NVIDIA driver for E2FGVI-HQ (and for fast LaMa/NVENC processing)

### Start it

1. [Download the lean Windows CUDA starter ZIP](https://github.com/andreipemberton/SoraWatermarkCleaner/releases/download/windows-cuda-v0.1.0-rc.7/SoraWatermarkCleaner-Windows-CUDA-v0.1.0-rc.7.zip).
2. Extract the complete ZIP to a normal writable folder.
3. Double-click **`run.bat`**.
4. Leave the first-launch window open while the private runtime is prepared.
5. The app opens in your browser; select one video or a whole batch in the
   same queue.

The small starter ZIP intentionally omits the multi-gigabyte runtime and model
weights. Its first launch downloads a verified CPython embedded runtime, the
hash-locked **PyTorch 2.12.1+cu132** wheels, and pinned FFmpeg
`N-125773-g7002e01c19`. The detector and cleaning-model packs remain on demand,
are checked by exact size and SHA-256, and stay inside the portable folder.
NVIDIA VFX is also omitted. After explicit acceptance of NVIDIA's separate
terms, selecting the post-process downloads and verifies the pinned official
`nvidia-vfx` 0.1.0.1 wheel (about **468 MiB** downloaded and **793 MiB**
installed) under `user_data`. It is not copied into the starter or FullOffline
ZIP. After the one-time download, the folder can be moved to another location
or drive without installing system-wide software.

All mutable files stay under:

```text
models/       verified model files
user_data/    outputs, caches, logs, temporary files, and Gradio uploads
python/       private Python and CUDA runtime
ffmpeg/       private FFmpeg and ffprobe
```

If an old or incomplete private `python/` folder is detected, the bootstrap
preserves it as `python.previous.<timestamp>` before installing the verified
runtime.

### Crash diagnostics

After bootstrap and preflight finish, each app-server start writes a local run
folder under `user_data/logs/runs/<run-id>/`. It contains `console.log`
(mirrored console output), `gpu.csv` (periodic GPU telemetry), `faults.log`
(Python fault diagnostics), and `activity.json` (batch/model/video phase
markers). `status.running.json` exists while the run is active and is normally
replaced by `status.completed.json` or `status.failed.json` when it ends.

These files stay local and are not uploaded. Run folders remain until you
delete them, so remove unneeded folders manually from time to time. Logs can
contain video filenames and full filesystem paths; review them before sharing.
A forced reboot, driver reset, or system crash can leave `status.running.json`
behind. That means only that the app did not record a graceful finish, not that
it caused the crash.

### Build starter or full/offline ZIPs

The maintainer builder creates the small first-run starter by default:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

Use the explicit full/offline mode to preassemble the core runtime, FFmpeg, and
the three core model files:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

The builder emits a ZIP64 archive, a `.sha256` checksum, and
`PORTABLE_BUILD.json` under `dist/`. It copies an explicit application
allowlist rather than packaging the maintainer's existing environment. Release
builds refuse a dirty source tree; `-AllowDirty` exists only for local
development builds.

## Cleaning modes

### LaMa — fast

LaMa processes detected watermark crops in GPU batches. On an RTX 5070 Ti the
automatic profile uses FP16 YOLO detection batches of 16 and safe FP32 LaMa
batches of 8. LaMa can run on CPU, but video processing will be substantially
slower.

### E2FGVI-HQ — temporal quality

E2FGVI-HQ processes ordered frames in overlapping clips so it can use temporal
context and reduce frame-to-frame flicker. The RTX 5070 Ti profile defaults to:

- 24-frame clips with 6-frame overlap
- 5-frame neighbor radius and at most 3 reference frames
- 128-pixel stable crop margin
- 4-pixel backend mask padding plus the selected coverage preset
- 1.25-million-pixel padded crop cap
- BF16 inference with a small FP32 deformable-convolution section

E2FGVI-HQ and its checkpoint are licensed under **CC BY-NC 4.0** and are for
non-commercial use unless separate permission is obtained.

All temporal modes now stop their reference windows at detected hard scene
cuts and watermark-track boundaries. This specifically avoids feeding
unrelated shots or a different watermark corner into one temporal inference
window, a common cause of tearing and ghosted reconstruction.

### ProPainter — optional high quality

ProPainter uses propagation and transformer-based video inpainting for harder
motion and texture cases. Its verified on-demand pack is approximately
**0.19 GiB** and is not included in the starter ZIP. Review and accept the
S-Lab License 1.0 non-commercial terms before installing it:

```powershell
.\python\python.exe -m sorawm.model_packs install propainter --accept-noncommercial
```

### DiffuEraser — experimental

DiffuEraser adds diffusion refinement on top of a ProPainter prior. Its own
verified pack adds approximately **8.86 GiB**; with the ProPainter dependency,
the optional download is about **9.05 GiB** total. The portable adapter uses
native PyTorch SDPA, bounded native-resolution crops, and block-level CPU
offload so a 16 GB GPU has a feasible path, but offload makes it extremely slow.

```powershell
.\python\python.exe -m sorawm.model_packs install diffueraser --accept-noncommercial
```

**Validation status:** model manifests, resumable downloads, dependency
isolation, adapter imports, clip boundaries, and CPU/offload wiring have
automated coverage. An actual DiffuEraser CUDA output render has **not** been
validated on this machine; keep it experimental and use E2FGVI-HQ or ProPainter
for dependable work until a representative GPU render passes.

## Mask coverage and temporal stabilization

The Web UI exposes one **Mask coverage** choice for every cleaning engine:

- **Conservative** stabilizes verified detections with no additional
  preset padding. It preserves the most source imagery but can leave faint
  watermark edges.
- **Standard** is the default and recommended setting. It applies robust
  scene-local box smoothing, recovers only short supported detection gaps,
  and adds a modest resolution-aware margin.
- **Wider** uses a longer temporal window, bridges somewhat longer supported
  gaps, and expands the mask further for stubborn username or translucent
  edges. It asks the cleaner to reconstruct more genuine image area.

Every preset prevents an isolated detection from seeding a shot-wide track,
stops at hard scene cuts and watermark-location jumps, and refuses to fill
long unsupported gaps. Wider does not improve YOLO recall; it changes bounded
temporal recovery and expands the masks around retained detections.

## Optional NVIDIA Video Super Resolution post-process

NVIDIA Video Super Resolution is an upscaler, not a watermark-removal engine.
It can run after cleaning or directly from the selected source videos when the
default-on **Remove watermarks** toggle is disabled. It runs directly in this
PyTorch/Gradio portable app; **ComfyUI is not required**. Both NVIDIA modes
require 64-bit Windows, the bundled CPython 3.12 runtime, an NVIDIA CUDA GPU,
and a compatible current driver.

| Remove watermarks | NVIDIA Video Super Resolution | Files created |
| --- | --- | --- |
| On (default) | None | `*_clean` |
| On (default) | Enabled | `*_clean` plus `*_clean_upscaled` |
| Off | Automatically enabled | `*_upscaled` only, from the untouched source |

Turning removal off never creates an intermediate `*_clean` copy and never
runs the detector or a cleaning model. The original selected videos are never
modified. NVIDIA eligibility checks and first-use license acceptance still
apply.

The first selection requires explicit acceptance of the
[NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/),
[AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/),
and [Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/).
The app then downloads and verifies the pinned official
[`nvidia-vfx` 0.1.0.1](https://pypi.org/project/nvidia-vfx/) wheel. Its roughly
468 MiB download expands to about 793 MiB under `user_data`; neither portable
ZIP redistributes NVIDIA's wheel, DLLs, or models.

Choose an aspect-preserving **FHD (1920×1080), QHD (2560×1440), or UHD
(3840×2160)** envelope, or an explicit **1.5x, 2x, 3x, or 4x** scale. UHD is
the default and 4x is the NVIDIA VFX maximum. The app never warps the source;
if an envelope would require downscaling, it leaves the input untouched and
skips that derivative. The default quality is **Clean High**
(`HIGHBITRATE_HIGH`). **Clean Ultra** favors maximum detail, while
**Compressed** (`HIGH`) enables artifact suppression for visibly compressed
sources.

With watermark removal enabled, batch execution deliberately has two GPU
phases:

1. All selected videos are cleaned sequentially, and each `*_clean` master is
   published as soon as it finishes.
2. The detector and cleaner are fully released. One isolated NVIDIA VFX
   subprocess then loads Video Super Resolution once and processes the clean
   outputs, publishing separate `*_clean_upscaled.mp4` derivatives one by one;
   an MKV clean master instead produces `*_clean_upscaled.mkv`.
3. The subprocess exits and releases its CUDA context. A later batch lazily
   reloads the selected watermark-removal model.

With watermark removal disabled, the detector and cleaner are skipped
entirely. The app clears any model cached by an earlier batch, then sends the
original inputs to the isolated NVIDIA worker and publishes only
`*_upscaled.mp4` derivatives, or `*_upscaled.mkv` for MKV inputs.

During a long item, the page posts periodic elapsed-time updates so the job
does not appear frozen between frame-level progress updates.

Neither the native clean masters nor the original source files are overwritten.
They remain available if the upscale is skipped, cancelled, or fails. The
derivative makes a best-effort attempt to remux compatible audio,
subtitle/data streams, chapters, and container metadata from its input where
the output container permits; unsupported streams can be omitted with a
warning.

Video Super Resolution may reconstruct plausible fine detail; it cannot recover
information that was never present in the source. The current NVIDIA Python API
is applied per frame, so this integration does not claim temporal awareness.
Its derivative uses a high-quality **lossy H.264** video encode. This remains
true for both `*_clean_upscaled.mkv` and `*_upscaled.mkv`: MKV is only the
container and does **not** make that upscaled derivative lossless. Keep the
original source, and when removal is enabled also keep `*_clean`—preferably a
lossless master when storage allows—as the archival/editing source. Inspect the
upscaled derivative for faces, text, thin lines, and fast motion before
delivery.
Upscaling improves presentation, not watermark-removal accuracy.

The initial NVIDIA path supports constant-frame-rate, unrotated, square-pixel
SDR 8-bit input. HDR/10-bit, variable-frame-rate, rotated, and anamorphic
sources are skipped rather than silently converted or warped. For accepted
inputs, the RGB pipe uses an explicit source-aware color range and conversion
matrix instead of FFmpeg's implicit defaults. See NVIDIA's
[Python API](https://docs.nvidia.com/maxine/vfx-python/latest/api.html) and
[Video Super Resolution documentation](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
for the underlying API and filter constraints.

## Output quality and source preservation

The web UI defaults to **High quality — recommended**. On CUDA systems this
uses NVENC P7, CQ16, full-resolution multipass analysis, and no
source-bitrate-derived ceiling. It is still H.264 and therefore still lossy,
but no resizing or upscaling is applied during the cleaning encode. The
optional NVIDIA VFX derivative is a separate post-process. The balanced profile
retains the smaller/faster P6/CQ18 behavior.

**Lossless master** stores the cleaned BGR frames as FFV1 level 3 in MKV. It
does not introduce another lossy video generation, but files are very large
and native Windows/browser playback support is limited; VLC, mpv, FFmpeg, or
an FFV1-capable editor is recommended.

When the detector finds no watermark in any decoded frame, a normal output is
copied byte-for-byte to its same-container `_clean` name instead of being
decoded and encoded again. If lossless-master MKV was selected, the original
streams are losslessly remuxed into MKV without re-encoding. For edited
videos, compatible source audio is stream-copied without re-encoding; AAC
conversion is used only when the output container cannot accept the original
audio codec.

## Batch video processing

Use **Browse and add videos** to open the Windows multi-file picker. Hold
Ctrl or Shift to select several files, click the button again to add another
selection, or drag multiple MP4, MOV, AVI, or MKV files into the list. Leave
**Remove watermarks** enabled to clean the batch, or turn it off for an
upscale-only NVIDIA batch. Then click **Process selected videos** once.

When removal is enabled, videos run sequentially to keep GPU memory stable
while the detector and selected cleaner remain loaded for the cleaning phase.
In upscale-only mode, neither is loaded: the original inputs are handed to an
isolated NVIDIA worker, which loads VSR once for the queue and exits afterward.
As soon as a video finishes, it appears in the completed-files list and remains
in the displayed output folder. Normal clean outputs retain the source
container suffix, such as `name_clean.mp4` or `name_clean.mov`; lossless
masters use `name_clean.mkv`. Numeric suffixes are added only for collisions.
The web UI no longer waits for or creates a combined results ZIP.

When removal and NVIDIA Video Super Resolution are both enabled, the app first
creates the normal clean outputs, unloads the remover, and then runs one
upscaling phase for all successful items. Upscaled files appear individually
as `name_clean_upscaled.mp4`; an MKV clean master produces the lossy H.264
derivative `name_clean_upscaled.mkv`.

When removal is disabled, NVIDIA Video Super Resolution is forced on and the
original inputs go directly to that phase. Only `name_upscaled.mp4` is created,
or `name_upscaled.mkv` for an MKV source. No `name_clean.*` intermediate is
made, and every original remains untouched.

Use **Stop current batch** to request cancellation without waiting behind the
GPU queue. During NVIDIA upscaling, the supervisor checks that signal about every
0.25 seconds and terminates the worker process tree; all completed outputs and
all original inputs remain available. If a cleaner or verified download is
currently running, it stops cooperatively at the next safe point.

## Web UI languages

The selector at the top of the local page provides:

- English (`en`, default)
- Russian / Русский (`ru`)
- Ukrainian / Українська (`uk`)
- German / Deutsch (`de`)
- Modern Choctaw / Chahta Anumpa (`cho`)

These are the five selectable in-app locales. The Chinese README is a
documentation translation only; Chinese is not currently a sixth Web UI
locale.

The Choctaw localization uses contemporary Choctaw Nation orthography where a
documented equivalent is available and retains clear English technical terms
where no standardized software term could be verified. Community review is
welcome.

## Source installation

The portable launcher above is recommended for Windows users. Developers can
instead install from source with [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

On supported Windows/Linux x86-64 systems, this project selects PyTorch 2.12.1
with CUDA 13.2. FFmpeg must be installed or placed in `ffmpeg/` for a manual
source environment.

Run the Gradio interface:

```bash
python gradio_app.py
```

Basic Python usage:

```python
from pathlib import Path

from sorawm.core import SoraWM
from sorawm.schemas import CleanerType, MaskCoverage, OutputQuality

input_path = Path("input.mp4")
output_path = Path("cleaned.mp4")

# Fast default:
cleaner = SoraWM(cleaner_type=CleanerType.LAMA)

# Temporal quality (NVIDIA CUDA required):
# cleaner = SoraWM(cleaner_type=CleanerType.E2FGVI_HQ)

cleaner.run(
    input_path,
    output_path,
    output_quality=OutputQuality.SOURCE_FAITHFUL,
    mask_coverage=MaskCoverage.STANDARD,
)
```

## Advanced overrides

Portable defaults are appropriate for an RTX 5070 Ti. Optional environment
variables include:

- `SORAWM_DETECTION_BATCH_SIZE`
- `SORAWM_INPAINT_BATCH_SIZE`
- `SORAWM_USE_NVENC=0` to force software x264
- `SORAWM_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
- `SORAWM_MASK_COVERAGE=conservative|standard|wider`
- `SORAWM_NVENC_PRESET`, `SORAWM_NVENC_CQ`, and `SORAWM_NVENC_MULTIPASS`
- `SORAWM_GRADIO_PORT` to request a fixed local port
- `SORAWM_E2FGVI_CLIP_LENGTH`
- `SORAWM_E2FGVI_OVERLAP`
- `SORAWM_E2FGVI_NEIGHBOR_STRIDE`
- `SORAWM_E2FGVI_MAX_REFS`
- `SORAWM_E2FGVI_ROI_MARGIN`
- `SORAWM_E2FGVI_MASK_PADDING`
- `SORAWM_E2FGVI_MAX_ROI_PIXELS`
- `SORAWM_E2FGVI_BF16`
- `SORAWM_E2FGVI_COMPILE`

## Dataset

The original author published the labelled detector dataset on
[Hugging Face](https://huggingface.co/datasets/LLinked/sora-watermark-dataset).

## License and notices

The main SoraWatermarkCleaner source remains Apache-2.0. Optional/runtime
components retain their own licenses, including E2FGVI-HQ's CC BY-NC terms,
ProPainter's S-Lab 1.0 non-commercial terms, Stable Diffusion's OpenRAIL terms,
the separately licensed proprietary NVIDIA VFX package, Ultralytics'
AGPL-3.0 package, and the GPL FFmpeg build used by the portable bootstrap. Review
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) before redistribution or
commercial use.

## Citation

Please preserve the original project's citation:

```bibtex
@misc{sorawatermarkcleaner2025,
  author = {linkedlist771},
  title = {SoraWatermarkCleaner},
  year = {2025},
  url = {https://github.com/linkedlist771/SoraWatermarkCleaner}
}
```

## Acknowledgments

- **linkedlist771** for the original SoraWatermarkCleaner project and detector
- **Lilitari** for this fork's portable Windows runtime, CUDA/RTX 50-series
  optimization, streaming batch queue, five selectable Web UI locales, four-engine
  integration, scene/track temporal safety, optional verified model packs,
  two-phase NVIDIA VFX post-processing, source-preserving output profiles,
  NVENC path, and reliability improvements
- [IOPaint](https://github.com/Sanster/IOPaint) for the LaMa integration on
  which the focused runtime path is based
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI) for the temporal inpainting
  architecture
- [ProPainter](https://github.com/sczhou/ProPainter) and
  [DiffuEraser](https://github.com/lixiaowen-xw/DiffuEraser) for their optional
  video-inpainting architectures
- [NVIDIA Video Effects](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
  for the optional separately licensed Video Super Resolution runtime. This
  project is not endorsed by or affiliated with NVIDIA.
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) for object
  detection
