# SoraWatermarkCleaner — Portable CUDA + Streaming Batch Fork

**English** | [Русский](README-ru.md) | [Українська](README-uk.md) |
[Deutsch](README-de.md) | [Chahta Anumpa](README-cho.md) |
[中文](README-zh.md)

> The original [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> was created by **linkedlist771**. This fork's Windows portability, RTX
> 50-series CUDA profile, batch queue, four-engine cleaning path, scene/track
> temporal safety, NVENC path, and source-preservation/recovery hardening were
> designed and implemented by **Lilitari**.

SoraWatermarkCleaner detects the moving Sora watermark with a YOLO model and
inpaints the detected region. Use it only on videos you own or are authorized
to modify.

Fork development history is tracked in [CHANGELOG.md](CHANGELOG.md).

**Project description:** Windows-portable Sora watermark remover with
multi-file batch processing, individual clean outputs, LaMa, E2FGVI-HQ,
ProPainter, experimental DiffuEraser, source-faithful NVENC and lossless-master
output profiles, RTX 50-series CUDA tuning, and five selectable Web UI locales.
CUDA is required for all temporal engines; LaMa has a slower CPU fallback.
Enhanced by Lilitari.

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
- Sequential GPU processing with every completed video shown immediately as
  an individual `*_clean` file in a listed output folder
- Selectable English, Russian, Ukrainian, German, and modern Choctaw web UI;
  English is always the default
- Four cleaning engines: fast frame-batched LaMa, E2FGVI-HQ, optional
  ProPainter, and experimental DiffuEraser
- Hard scene cuts and watermark-track jumps split temporal inference, so
  unrelated shots or watermark positions are not mixed in one model window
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

1. [Download this branch as a ZIP](https://github.com/andreipemberton/SoraWatermarkCleaner/archive/refs/heads/codex/slim-diffueraser-rework.zip).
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
After those one-time downloads, the folder can be moved to another location or
drive without installing system-wide software.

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
- 4-pixel removal-mask padding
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

## Output quality and source preservation

The web UI defaults to **High quality — recommended**. On CUDA systems this
uses NVENC P7, CQ16, full-resolution multipass analysis, and no
source-bitrate-derived ceiling. It is still H.264 and therefore still lossy,
but no resizing or upscaling is applied. The balanced profile retains the
smaller/faster P6/CQ18 behavior.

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
selection, or drag multiple MP4, MOV, AVI, or MKV files into the list. Choose
one cleaning mode and click **Clean selected videos** once.

Videos run sequentially to keep GPU memory stable while the detector and
selected cleaner remain loaded. As soon as a video finishes, it appears in
the completed-files list and remains in the displayed output folder. Normal
outputs retain the source container suffix, such as `name_clean.mp4` or
`name_clean.mov`; lossless masters use `name_clean.mkv`. Numeric suffixes are
added only for collisions. The web UI no longer waits for or creates a
combined results ZIP.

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
from sorawm.schemas import CleanerType, OutputQuality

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
)
```

## Advanced overrides

Portable defaults are appropriate for an RTX 5070 Ti. Optional environment
variables include:

- `SORAWM_DETECTION_BATCH_SIZE`
- `SORAWM_INPAINT_BATCH_SIZE`
- `SORAWM_USE_NVENC=0` to force software x264
- `SORAWM_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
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
Ultralytics' AGPL-3.0 package, and the GPL FFmpeg build used by the portable
bootstrap. Review [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) before
redistribution or commercial use.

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
  source-preserving output profiles, NVENC path, and reliability improvements
- [IOPaint](https://github.com/Sanster/IOPaint) for the LaMa integration on
  which the focused runtime path is based
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI) for the temporal inpainting
  architecture
- [ProPainter](https://github.com/sczhou/ProPainter) and
  [DiffuEraser](https://github.com/lixiaowen-xw/DiffuEraser) for their optional
  video-inpainting architectures
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) for object
  detection
