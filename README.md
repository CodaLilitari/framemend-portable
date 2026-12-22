# FrameMend Portable — Sora watermark remover and NVIDIA RTX video toolkit

> **v0.1.1 — account migration only:** the canonical repository is [CodaLilitari/framemend-portable](https://github.com/CodaLilitari/framemend-portable).
> The maintainer reports restrictions on both GitHub accounts. The links below identify intended release assets; they do not prove publication or public access.
> Existing packages do not switch accounts automatically. Use a verified ZIP in a fresh folder and retain the old installation; see [manual migration](docs/account-migration.md). A locally supplied package can be installed without public GitHub access, but first-launch component downloads still need network access.
> Processing code and dependencies are unchanged. The v0.1.0 test evidence and RC.14 screenshots are historical; no new GPU test is claimed.
> [FrameMend-Portable-Windows-CUDA-v0.1.1.zip](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip) · [SHA-256](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256)

> **Modification notice:** This README was modified from
> [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> by the FrameMend Portable fork; see [CHANGELOG.md](CHANGELOG.md).

**Windows-portable Sora watermark remover, video denoise/deblur tool, and
upscaler with Web UI and CLI — an independent fork optimized for NVIDIA GeForce
RTX and CUDA.**

> **v0.1.1 stable release identity:** the release tag is
> `windows-cuda-v0.1.1`, with
> `FrameMend-Portable-Windows-CUDA-v0.1.1.zip` and its adjacent
> `.zip.sha256` file as the only eligible public binary assets. When available,
> download those exact named files from the
> [Releases page](https://github.com/CodaLilitari/framemend-portable/releases);
> do not use GitHub's automatically generated source-code archives as the
> portable app. This document does not by itself establish that an asset is
> currently available; verify the immutable release record and checksum on the
> Releases page. The bounded v0.1.0 evidence is recorded in the
> [release notes](docs/release-notes/windows-cuda-v0.1.0.md);
> it does not establish universal hardware, stability, compatibility, or
> visual-quality guarantees.
>
> **Technical license warning:** v0.1.0's 20-component inventory records 9
> verified and 11 unverified entries, including detector weights, PCM weights,
> and the active E2FGVI/FuseFormer-derived-source finding. This is not legal
> advice, and this build is not represented as fully license-cleared.
> Acknowledging a warning records that it was reviewed; it does not create
> permission, cure a licensing issue, or grant additional rights.
>
**English** | [Русский](README-ru.md) | [Українська](README-uk.md) |
[Deutsch](README-de.md) | [Chahta Anumpa](README-cho.md) |
[简体中文](README-zh.md) | [繁體中文](README-zh-Hant.md) |
[日本語](README-ja.md) | [한국어](README-ko.md) |
[Español — Latinoamérica](README-es-419.md) |
[Português — Brasil](README-pt-BR.md) | [Français](README-fr.md) |
[ไทย](README-th.md) | [Tiếng Việt](README-vi.md)

**Documentation:** [Complete Windows user guide](docs/windows-user-guide.md) ·
[Visual Windows quick start](docs/windows-quick-start.md) ·
[Detailed one-click portable guide](one-click-portable.md) ·
[CLI reference](docs/cli-reference.md) ·
[Source, Python, and Web interfaces](docs/developer-guide.md) ·
[v0.1.0 release notes](docs/release-notes/windows-cuda-v0.1.0.md)

> **Independent-fork notice:** FrameMend Portable is an independent fork of
> [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner),
> created by **linkedlist771** and distributed under Apache-2.0. It is not
> affiliated with or endorsed by linkedlist771, OpenAI, or NVIDIA.
>
> This fork's Windows portability, RTX 50-series CUDA profile, batch queue,
> four-engine cleaning path, advanced scene/track-safe temporal cleanup,
> optional NVIDIA VFX cleanup and Video Super Resolution processing, NVENC
> path, interrupted-batch recovery, and source-preservation hardening were
> developed by **Andrei Pemberton**
> ([@andreipemberton](https://github.com/andreipemberton)) in collaboration
> with **Coda Lilitari**, the project’s AI coding collaborator. Current source publication uses
> [CodaLilitari](https://github.com/CodaLilitari); original authorship remains intact.

FrameMend Portable detects the moving Sora watermark with a YOLO model and
inpaints the detected region. Use it only on videos you own or are authorized
to modify.

Fork development history is tracked in [CHANGELOG.md](CHANGELOG.md).

**Project description:** FrameMend Portable is an independent,
Windows-portable Sora watermark remover with
multi-file batch processing, individual clean outputs, LaMa, E2FGVI-HQ,
ProPainter, experimental DiffuEraser, source-faithful NVENC and lossless-master
output profiles, optional same-resolution NVIDIA VFX cleanup and upscaling,
RTX 50-series CUDA tuning, expanded temporal cleanup, manual interrupted-batch
recovery, and fourteen selectable Web UI locales. CUDA is required for all temporal
engines and NVIDIA VFX processing; LaMa has a slower CPU fallback. Developed
by Andrei Pemberton with AI collaborator Coda Lilitari.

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
- An updater-aware portable layout. v0.1.1 is the current stable clean-install
  baseline at `C:\FM`: immutable RC.12/RC.13 packages have an incompatible
  release parser and archive-root contract. RC.14 introduced the corrected
  schema-2 updater and permanent short archive root retained by v0.1.1; later
  stable schema-2 updates can be offered at Web startup and are applied only
  after immutable GitHub release metadata, the exact ZIP digest, the internal
  managed-file inventory, and the final `launcher.dat` commit marker agree
- A private CPython 3.13.15 runtime and FFmpeg kept inside the extracted folder
- PyTorch 2.13.0 and TorchVision 0.28.0 on CUDA 13.0, with native RTX
  50-series (`sm_120`) support
- A coordinated runtime security refresh to pip 26.2.1, Gradio 6.25.0,
  FastAPI 0.141.1, Starlette 1.6.0, Pillow 12.3.0, and Requests 2.34.2,
  plus Diffusers 0.40.0's sharded-checkpoint path-validation fix, while
  retaining tested Transformers 5.14.1 and
  moving FFmpeg to retained stable build `n8.1.2-34-g9b6c8969e0`
- The bounded DiffuEraser gate described below was repeated under Diffusers
  0.40.0: the 22×264×264 synthetic CUDA probe passed on an RTX 5070 Ti with
  exact outside-mask pixels. This is final-runtime evidence for that bounded
  probe only, not representative real-video validation
- Click-to-browse multi-video selection, repeated add-more selection, and
  drag-and-drop
- An independent **Remove watermarks** toggle plus optional NVIDIA
  same-resolution Denoise and Deblur controls plus optional upscaling.
  Cleanup-only, upscale-only, and any supported chain can run without watermark
  removal; only a batch with every processing stage disabled is rejected
- Denoise and Deblur can be selected independently or together. The advanced
  chain runs Denoise → Deblur → Upscale and warns about possible texture loss,
  halos, ringing, and overprocessing
- A supported CLI and Python batch API backed by the same
  `framemend.pipeline` service as the Web UI, including processing, recovery,
  diagnostics, model preparation, license inspection, and cancellation
- Selectable English, Russian, Ukrainian, German, modern Choctaw, Simplified
  Chinese, and Traditional Chinese Web UI; English is always the default
- Four cleaning engines: fast frame-batched LaMa, E2FGVI-HQ, optional
  ProPainter, and experimental DiffuEraser
- Unblend, a separate engine for your own clips. It computes the picture back
  under one measured mark instead of painting over it, and it refuses every
  other mark. It appears only where a private profile of that mark is installed
- Optional NVIDIA VFX Denoise and/or Deblur at the source resolution, followed
  sequentially by optional Video Super Resolution with one final encode.
  Native `*_clean` masters are retained by default; a visible advanced option
  can omit an unchanged generated master only after the chained NVIDIA result
  validates and a fresh strong validation confirms that the master is
  unchanged. User-replaced or edited masters are retained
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
- Atomic `batch_state.json` manifests and a localized, manual **Recover
  interrupted batch** panel that revalidates finished files and retries only
  pending or interrupted work. Schema 3 adds strong source digests and keeps
  recoverable schema-1/schema-2 manifests loadable without discarding completed
  outputs. A narrow legacy Gradio-cache check can prove timestamp-only rewrites
  without weakening path, size, or changed-content rejection
- Recovery validation and bounded errors are visible; controls and a
  server-side single-flight lock prevent duplicate Resume requests; the Web UI
  publishes only outputs newly completed by the current resume attempt
- Local-only Gradio binding on `127.0.0.1` by default

## CUDA requirement — read this first

| Mode | Requirement | Notes |
|---|---|---|
| **LaMa (Fast)** | NVIDIA CUDA recommended, not mandatory | Has a much slower CPU fallback |
| **E2FGVI-HQ (Temporal Quality)** | **NVIDIA GPU with working CUDA driver required** | Established temporal option; model downloads on demand |
| **ProPainter (High Quality)** | **NVIDIA CUDA required** | Optional ~0.19 GiB non-commercial model pack |
| **DiffuEraser (Experimental)** | **NVIDIA CUDA required** | Adds ~8.86 GiB after ProPainter; extremely slow; one bounded 22×264×264 synthetic CUDA probe passed on an RTX 5070 Ti, not representative real-video validation |
| **Unblend (your own measured mark)** | NVIDIA CUDA recommended, not mandatory | Needs a private mark profile, which FrameMend does not ship; loads no detector and no model pack |
| **NVIDIA Denoise/Deblur and Video Super Resolution (optional)** | **NVIDIA CUDA required** | Pinned NVIDIA VFX 0.1.0.1; first use requires NVIDIA-terms acceptance and downloads about 468 MiB |
| **High-quality output** | Compatible NVIDIA driver/GPU recommended | NVENC P7/CQ16; automatically falls back to x264 |
| **Lossless master** | CPU FFV1 encoder included | Very large MKV; intended for archival/editing |

The bootstrap fixes the runtime at **PyTorch 2.13.0+cu130** and TorchVision
0.28.0+cu130, with native `sm_120` support. Users do **not** need to install the
CUDA Toolkit, system Python, Git, FFmpeg, or modify `PATH`. They do need a
current NVIDIA display driver for CUDA modes. Do not install an optional
backend's upstream requirements over this runtime: DiffuEraser's upstream pins
an older Torch build that would remove the proven RTX 50-series path.

The refreshed private runtime uses **CPython 3.13.15** and **pip 26.2.1**.
Gradio 6.25.0, FastAPI 0.141.1, Starlette 1.6.0, Pillow 12.3.0, and Requests
2.34.2 replace the preceding Web/runtime stack. During a verified runtime
rebuild, the launcher preserves a valid existing Gradio upload-cache hash seed
so interrupted-batch recovery can continue to authenticate compatible cached
uploads; it does not weaken source-content validation.

## One-click portable Windows use

### Requirements

- 64-bit Windows 10 22H2 or Windows 11
- Internet access on first launch
- A writable extracted folder
- A current NVIDIA driver for E2FGVI-HQ (and for fast LaMa/NVENC processing)

### Start it

1. Verify v0.1.1 on the Releases page, then download the
   `FrameMend-Portable-Windows-CUDA-v0.1.1.zip`
   starter and its adjacent
   `.zip.sha256`.
   Those filenames do not by themselves prove availability; confirm the
   immutable release record and checksum before use.
2. Extract the complete ZIP so the app is at **`C:\FM`**.
3. Double-click **`C:\FM\run.bat`**.
4. Leave the first-launch window open while the private runtime is prepared.
5. The app opens in your browser; select one video or a whole batch in the
   same queue.

The ZIP contains one short top-level folder named `FM`. Do not run the
app from inside the ZIP. `C:\FM` plus the application's short,
collision-safe staging names avoids the known third-party path limits without
requiring the system-wide Windows long-path policy. New automatic batch folders
use `b_YYYYMMDD_HHMMSS_xxxxxx`, and generated output/upload paths are fitted to
a 220-UTF-16-unit Windows budget without renaming or modifying source videos.

The small starter ZIP intentionally omits the multi-gigabyte runtime and model
weights. Its first launch downloads verified **CPython 3.13.15** and **pip
26.2.1** artifacts, the hash-locked **PyTorch 2.13.0+cu130** and TorchVision
0.28.0+cu130 wheels, and pinned FFmpeg
`n8.1.2-34-g9b6c8969e0`. The detector and cleaning-model packs remain on demand,
are checked by exact size and SHA-256, and stay inside the portable folder.
NVIDIA VFX is also omitted. After explicit acceptance of NVIDIA's separate
terms, selecting the post-process downloads and verifies the pinned official
`nvidia-vfx` 0.1.0.1 wheel (about **468 MiB** downloaded and **793 MiB**
installed) under `user_data`. The public lean ZIP does not redistribute
NVIDIA's wheel, DLLs, or models. After the one-time download, the folder can be
moved to another location or drive without installing system-wide software.

All mutable files stay under:

```text
models/       verified model files
user_data/    outputs, caches, logs, temporary files, and Gradio uploads
python/       private Python and CUDA runtime
ffmpeg/       private FFmpeg and ffprobe
```

### Portable update prompts

Historically, RC.12 was the first updater-enabled package, so RC.11 and earlier
could not discover it by themselves. That transition required a manual RC.12
installation. It is background context, not the current installation
instruction. The update prompt defaults to **No**: no update ZIP is downloaded
and no managed application file is changed unless the user explicitly agrees.

RC.14 introduced the one-time manual clean-install boundary. The RC.12/RC.13
checker could not correctly enumerate a GitHub response containing multiple
releases, and those packages expected a versioned folder inside every update
ZIP. v0.1.1 is the current stable clean-install baseline at `C:\FM`; it retains
RC.14's fixed release parser, updater schema 2, and permanent short archive root
used by later automatic updates. Do not extract it
over a running installation. Keep the old folder until the new installation
has started successfully. Copy only finished user-owned outputs or settings
that you explicitly need, and let model packs revalidate or reinstall. Do not
merge `python`, `ffmpeg`, updater transactions, temporary/cache files, or
pending recovery state from the old installation.

An offline computer, timeout, GitHub API limit, malformed response, mutable
release, or failed verification never blocks normal startup; FrameMend records
a bounded local diagnostic and opens the installed version. The normal CLI
never prompts and never installs an update implicitly.

Automatic apply is limited to an exact, immutable GitHub release from
`CodaLilitari/framemend-portable`. The selected ZIP digest must match
GitHub's immutable asset metadata, its `UPDATE_MANIFEST.json` must match every
managed application file, and `launcher.dat` must bind that exact manifest.
FrameMend stages and validates the application before replacing managed files,
preserves rollback copies, and installs `launcher.dat` last as the commit
marker before reopening the app.

The updater never owns or deletes `user_data/`, `models/`, `python/`, or
`ffmpeg/`. Outputs, caches, logs, recovery manifests, accepted-term markers,
downloaded model packs, optional NVIDIA components, and the private runtime
remain in place. If a release cannot be proven immutable and internally
consistent, FrameMend may report it but will not auto-apply it.

After an accepted application update reopens FrameMend, a PowerShell-only
contract check runs before private Python, PyTorch, or CUDA. It compares the
release's runtime schema and exact requirements digest plus the pinned Python,
pip, PyTorch, TorchVision, FFmpeg, and app-local runtime identities. A matching
runtime is reused. A stale runtime is rebuilt from the new release's hash-locked
dependencies first, while the last committed `python/` folder is moved to the
fixed `.fmold` rollback folder. FrameMend retains exactly one immediate previous
runtime generation; the fixed six-character name keeps the verified Windows
path budget deterministic. If setup is interrupted after promotion but before
the new runtime marker is committed, the next launch restores the validated
`.fmold` generation. This is how a later release can upgrade PyTorch without
bundling or directly overwriting the multi-gigabyte private runtime in the lean
updater ZIP. The portable release's dependency pins are authoritative; custom
dependency versions are supported through source installations with a
separately managed environment, not by modifying the portable private runtime.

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

### Build the public starter or a local developer FullOffline archive

The maintainer builder creates the small first-run starter by default:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

For local development only, the explicit FullOffline mode can preassemble the
core runtime, FFmpeg, and three core model files:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

The builder emits a ZIP64 archive, a `.sha256` checksum, schema-6
`PORTABLE_BUILD.json`, an exact `UPDATE_MANIFEST.json` managed-file inventory,
and the manifest-bound `launcher.dat` commit marker under `dist/`. It copies an
explicit application allowlist rather than packaging the maintainer's existing
environment. Release builds refuse a dirty source tree. `-AllowDirty` produces
only an unpacked `-DEVELOPMENT-LOCAL-ONLY` starter stage; it deliberately emits
no ZIP, checksum, update manifest, or `launcher.dat` and must not be published.

**FullOffline is developer-local tooling only.** CI and release scripts must
not upload it. The v0.1.1 public release boundary is the lean starter
ZIP plus its SHA-256 file only, until FFmpeg corresponding-source handling, a runtime
SBOM, Microsoft DLL redistribution rights, and every model-license entry are
resolved.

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

The upstream E2FGVI-HQ project and its checkpoint are treated under **CC BY-NC
4.0** and are for non-commercial use unless separate permission is obtained.
The active FrameMend adaptation also contains FuseFormer-derived source whose
compared revision publishes no license. The combined E2FGVI-HQ component is
therefore `unverified` and requires the unresolved-license acknowledgment as
well as non-commercial acceptance; acknowledgment is not permission.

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
.\python\python.exe -m framemend.model_packs install propainter --accept-noncommercial
```

### DiffuEraser — experimental

DiffuEraser adds diffusion refinement on top of a ProPainter prior. Its own
verified pack adds approximately **8.86 GiB**; with the ProPainter dependency,
the optional download is about **9.05 GiB** total. The portable adapter uses
native PyTorch SDPA, bounded native-resolution crops, and block-level CPU
offload so a 16 GB GPU has a feasible path, but offload makes it extremely slow.

```powershell
.\python\python.exe -m framemend.model_packs install diffueraser --accept-noncommercial
```

**Validation status:** model manifests, resumable downloads, dependency
isolation, adapter imports, clip boundaries, and CPU/offload wiring have
automated coverage. Under Diffusers 0.40.0, a bounded synthetic CUDA inference
passed on an RTX 5070 Ti at the backend's minimum supported crop above 256
pixels: 22 frames at 264×264 with two-step PCM. Model load took 24.643 seconds
and inference took 19.186 seconds. Pixels outside the mask matched exactly;
peak PyTorch allocation/reservation was **5,716,349,440/5,989,466,112 bytes**,
and both counters returned to 33,554,432 bytes after teardown. Driver-reported
total use was 5,093 MiB before and 4,969 MiB after the probe. This was a
minimum-compliant synthetic probe, not representative real-video visual-quality,
duration, or stability validation. DiffuEraser remains experimental and
extremely slow; use E2FGVI-HQ or ProPainter for dependable work.

### Unblend — recovery under your own mark

The other engines paint new content over the marked area. Unblend subtracts the
mark instead: Sora draws it at a fixed opacity, so the picture underneath can be
computed back. A small network then repairs what the video encoder changed along
the mark's edges, and the finest texture is taken from neighboring frames in
which the spot is uncovered. Pixels away from the mark are never changed; only
the usual encoding of the output file touches them.

This works for one account's mark only, and only once that mark has been
measured. The measurement is a *profile*: three files in `models/unblend`.
FrameMend neither ships nor downloads one, and the updater leaves the folder
alone. Without a profile the engine stays hidden in the Web UI, and the CLI says
what is missing.

The account name in the mark is a credit, so Unblend reads it before it changes
anything:

- **Your own mark:** the clip is cleaned.
- **Another account's mark:** the clip is refused and left untouched.
- **No mark:** the source is passed through without re-encoding.
- **Anything it was not measured for:** the clip is refused with the reason. It
  accepts original 1280×704 and 704×1280 files at 30 fps, up to about 15
  seconds.

It needs neither the watermark detector nor a model pack, so it requires no
non-commercial or unresolved-license acknowledgment. **Mask coverage** has no
effect on it, and a lossless master keeps the source's YUV 4:2:0 values.

**Validation status:** four clips that never carried a mark were stamped with
the measured mark, slightly varied in strength and sharpness, and encoded with
Sora's settings, so the true picture was known. None of them was used to train
the repair network. Over their 1,184 marked frames the average accuracy on the
mark's pixels was 44.1 dB PSNR for Unblend, 24.8 dB for ProPainter, and 24.2 dB
for DiffuEraser. None of the three left the mark itself behind; the difference
is how closely the area matches the true picture. All 24 test clips from 24
other accounts were refused. A 15-second clip takes about 3 to 6 seconds on an
RTX 5070 Ti and about a minute on two CPU cores. These are results for one
account's mark, not a general benchmark. Very fine texture such as fur or
fishnet can stay slightly softer than the original.

## Mask coverage and temporal stabilization

The Web UI exposes one **Mask coverage** choice for every inpainting engine:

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

## Optional NVIDIA cleanup and upscaling (RC.9)

RC.9 separates NVIDIA Denoise, Deblur, and upscaling into independent controls. It
runs inside this PyTorch/Gradio portable app; **ComfyUI is not required**.
Every NVIDIA stage requires 64-bit Windows, the bundled CPython 3.13.15 runtime,
an NVIDIA GeForce RTX GPU with working CUDA support, and a compatible current
NVIDIA driver. Either Studio or Game Ready drivers can work; Studio is the
conservative recommendation for long creator workloads, but driver branch
alone is not a guarantee of stability.

- **Denoise:** Off by default. When enabled, it has its own Low (default),
  Medium, High, or Ultra strength.
- **Deblur:** Independently Off by default, with its own Low (default), Medium,
  High, or Ultra strength.
- Both cleanup effects may be enabled together. The UI then shows an advanced
  warning about texture loss, halos, ringing, and overprocessing.
- **Upscale:** Off by default.
- **Target:** UHD by default, with aspect-preserving FHD, QHD, UHD, and
  1.5x/2x/3x/4x choices. The source is never warped or downscaled to satisfy a
  target.
- **Upscale model:** **Standard High** by default; Standard Ultra,
  Clean-source High, and Clean-source Ultra are also available. Standard modes
  suit typical compressed video; clean-source modes are intended for
  already-clean, high-bitrate input.
- **Codec:** Auto by default. Auto selects H.264 when both output dimensions
  are at most 4096 pixels and HEVC when either dimension is above 4096.
  Explicit H.264 above that envelope is rejected with guidance; any dimension
  above 8192 is rejected.

The NVIDIA terms control appears whenever cleanup or upscaling is selected.
First use requires explicit acceptance of the
[NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/),
[AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/),
and [Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/).
The app then downloads and verifies the pinned official
[`nvidia-vfx` 0.1.0.1](https://pypi.org/project/nvidia-vfx/) wheel. Its roughly
468 MiB download expands to about 793 MiB under `user_data`; the public lean
ZIP does not redistribute NVIDIA's wheel, DLLs, or models.

The processing choices and output names are:

| Processing | Output |
| --- | --- |
| Watermark removal only | `*_clean` |
| Direct Denoise / Deblur | `*_dn` / `*_db` |
| Direct Denoise + Deblur | `*_dn_db` |
| Direct upscale | `*_up` |
| Direct cleanup + upscale | `*_dn_up` / `*_db_up` |
| Direct Denoise + Deblur + upscale | `*_dn_db_up` |
| Watermark + cleanup | `*_clean_dn` / `*_clean_db` |
| Watermark + Denoise + Deblur | `*_clean_dn_db` |
| Watermark + upscale | `*_clean_up` |
| Watermark + one cleanup + upscale | `*_clean_dn_up` / `*_clean_db_up` |
| Watermark + both cleanups + upscale | `*_clean_dn_db_up` |

The compact suffix tokens are `_clean` (watermark removal), `_dn` (Denoise),
`_db` (Deblur), and `_up` (Upscale), always in processing order. Existing
recovery manifests continue to use their exact recorded legacy filenames.

Watermark removal may be turned off for Denoise-only, Deblur-only, both
cleanups, upscale-only, or any supported cleanup-plus-upscale chain. The app
rejects only a batch in which watermark removal, both cleanup effects, and
upscaling are all disabled. Originals are never modified.

When watermark removal is enabled, all videos are cleaned sequentially. By
default each native `*_clean` master is published first. Clear **Keep
watermark-removed master** to omit that generated file only after the NVIDIA
derivative validates and a fresh strong validation confirms that the generated
clean file has not changed. User-replaced or edited clean files are retained.
The detector and cleaner are then fully released before one isolated NVIDIA
worker starts. For each frame, the worker executes strictly:

```text
decode → optional Denoise → optional Deblur → optional Upscale → one download/final encode
```

Denoise → Deblur → Upscale is a FrameMend engineering inference. NVIDIA
documents Denoise and Deblur as same-resolution operations and identifies
Deblur as useful before super resolution, but it does not prescribe the order
of the two cleanup effects. Deblurring noisy material can amplify artifacts;
inspect a two-cleanup result carefully.

Cleanup precedes upscaling, but no NVIDIA cleanup-only intermediate is saved
when upscaling follows it. The native `*_clean` master is retained by default.
If its retention option is cleared, FrameMend removes only that generated file
after the NVIDIA derivative validates and a fresh strong validation confirms
that the generated clean file has not changed. A clean file that the user has
replaced or edited is retained. On cancellation or a fatal NVIDIA setup
failure, the UI and recovery manifest surface every retained, validated clean
fallback and keep it recoverable. Watermark-only jobs always retain their
output. With watermark removal disabled, the worker receives the untouched
source directly.

H.264 output uses NVENC when its preflight succeeds; HEVC uses the matching
HEVC NVENC encoder and `hvc1` tagging for MP4 compatibility. If NVENC
preflight fails, the console and logs visibly report the matching x264 or x265
software fallback. NVIDIA derivatives are still **lossy** even when the
container is MKV. Compatible audio, metadata, chapters, and ancillary streams
are preserved where the output container permits.

Video Super Resolution may reconstruct plausible fine detail; it cannot
recover information that was never present in the source. The NVIDIA Python
API is applied per frame, so this integration does not claim temporal
awareness. Keep the original and, when watermark removal is enabled, the
native `*_clean` master as archival/editing sources. Inspect derivatives for
faces, text, thin lines, fast motion, oversmoothing, and ringing. Upscaling
improves presentation, not watermark-removal accuracy.

The initial NVIDIA path supports constant-frame-rate, unrotated, square-pixel
SDR 8-bit input. HDR/10-bit, variable-frame-rate, rotated, and anamorphic
sources are skipped rather than silently converted or warped. For accepted
inputs, the RGB pipe uses an explicit source-aware color range and conversion
matrix instead of FFmpeg's implicit defaults. See NVIDIA's
[Python API](https://docs.nvidia.com/maxine/vfx-python/latest/api.html) and
[Video Super Resolution documentation](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
for the underlying API and filter constraints.

The earlier two-effect cleanup-plus-upscale implementation passed its bounded
rc.8 gate on 2026-08-03 on an RTX 5070 Ti. RC.9's new three-effect Denoise →
Deblur → Upscale chain separately passed its
[bounded RTX 5070 Ti matrix](docs/validation/rc9-rtx-5070-ti.md) on the same
date: three consecutive full-chain runs, cleanup-only modes, HEVC above 4096,
cancellation and recovery, audio/cadence checks, worker exit, and VRAM return
all completed without OOM or driver reset. Synthetic visual inspection found
visible edge smoothing and mild halo/ringing after the full chain, so the
combined path remains an advanced, source-dependent option rather than a
universal quality recommendation.

## Output quality and source preservation

The web UI defaults to **High quality — recommended**. On CUDA systems this
uses NVENC P7, CQ16, full-resolution multipass analysis, and no
source-bitrate-derived ceiling. It is still H.264 and therefore still lossy,
but no resizing or upscaling is applied during the watermark-removal encode.
Optional NVIDIA cleanup/upscaling uses its own single final encode. The
balanced watermark-removal profile retains the smaller/faster P6/CQ18
behavior.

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
**Remove watermarks** enabled to clean the batch, or turn it off for direct
NVIDIA cleanup, upscaling, or both. Then click **Process selected videos**
once.

The permanent folder is shown in the Web UI. Portable batches are stored under:

```text
<portable-folder>\user_data\gradio_outputs\
b_YYYYMMDD_HHMMSS_xxxxxx\
```

A source-run Web UI defaults to
`<repository>\gradio_outputs\b_YYYYMMDD_HHMMSS_xxxxxx\`, or to the same
path beneath `FRAMEMEND_DATA_DIR` when that variable is set. The supported CLI
defaults to `user_data\cli_outputs\b_<timestamp>_<id>\`;
`--output-dir` selects a batch directory and `--output` requires exactly one
resolved input.

When removal is enabled, videos run sequentially to keep GPU memory stable
while the detector and selected cleaner remain loaded for the cleaning phase.
In direct NVIDIA mode, neither is loaded: the original inputs are handed to an
isolated NVIDIA worker, which loads the selected effect or effects once for
the queue and exits afterward.
As soon as a video finishes, it appears in the completed-files list and remains
in the displayed output folder. Normal clean outputs retain the source
container suffix, such as `name_clean.mp4` or `name_clean.mov`; lossless
masters use `name_clean.mkv`. Numeric suffixes are added only for collisions.
The web UI no longer waits for or creates a combined results ZIP.

When watermark removal and either NVIDIA stage are enabled, the app creates the
native clean outputs, unloads the remover, and then processes all successful
items in one NVIDIA phase. It retains those masters by default; clear the
retention checkbox to keep only validated NVIDIA derivatives after a fresh
strong validation also confirms the generated clean file is unchanged. Files
replaced or edited by the user are retained. The exact suffix follows the table
above. No cleanup-only NVIDIA intermediate is saved.

When watermark removal is disabled, the original inputs go directly to the
selected NVIDIA stage or stages. There is no `name_clean.*` intermediate, and
every original remains untouched.

Use **Stop current batch** to request cancellation without waiting behind the
GPU queue. During NVIDIA processing, the supervisor checks that signal and
terminates the worker process tree safely; all completed outputs, native clean
masters, and original inputs remain available. If a cleaner or verified
download is currently running, it stops cooperatively at the next safe point.

### Interrupted-batch recovery

The shared Web UI/CLI pipeline writes schema-3 `batch_state.json` atomically
after setup and after every validated item or stage. It records exact settings,
source fingerprints, intended outputs, completed validations, failures,
cancellation, and pending work. On a later launch, a localized **Recover
interrupted batch** panel is shown only when a recoverable manifest exists.

Recovery is always manual. **Resume** restores the exact saved settings,
revalidates existing outputs, retains valid completed files, and retries only
pending or interrupted work. **Dismiss** marks the batch abandoned without
deleting sources, outputs, logs, or the manifest. A failed later item never
removes an earlier validated result. New manifests persist a strong SHA-256
identity for every source. A timestamp-only rewrite is accepted only when the
bytes still match that identity. RC.11's legacy Web compatibility path is
limited to a configured Gradio content-addressed upload cache and verifies its
seeded digest; arbitrary paths and path, size, or content changes remain
rejected. Recoverable schema-1 and schema-2 manifests remain loadable and
upgrade atomically to schema 3 on the next write. CLI users run
`framemend recover`.

While recovery runs, Resume, Dismiss, and the selector are disabled and a
server-side single-flight lock rejects duplicates. Validation and bounded
failure details are shown in the status area. Only files newly completed by
the current attempt are published to the Web UI; older validated outputs
remain in their displayed folder without being rehashed.

Default/Web batch folders keep `batch_state.json` beside their media. Reused
CLI `--output-dir` or `--output` destinations keep collision-safe recovery
records under `.fm-b\<batch-id>.json`; use
`framemend recover --root <output-folder>` to list them. Legacy
`processed_*\batch_state.json` and
`.framemend-batches\<batch-id>\batch_state.json` records remain readable in
place; recovery never renames their validated outputs.

## Supported command line and Python pipeline

Portable users run **`framemend-cli.bat`**. Source or installed-package users
run `framemend` or `python -m framemend`. The supported commands are:

- `framemend process`
- `framemend recover`
- `framemend doctor`
- `framemend models status|install`
- `framemend licenses [--json]`
- `framemend web [--open-browser]`

`process` accepts multiple files or directories, searches directories
non-recursively unless `--recursive` is supplied, and supports watermark
removal, either or both cleanup effects, upscaling, and every supported chain.
The CLI never accepts component terms implicitly. See the
[complete CLI reference](docs/cli-reference.md) for flags, output rules,
examples, recovery, and exit codes.

The Web UI, CLI, and supported Python batch API are adapters over
`framemend.pipeline`. RC.9 is a clean namespace break: there is no `sorawm`
import shim, `SoraWM` alias, or `SORAWM_*` environment-variable fallback.
Existing recoverable batch data is migrated for data preservation, not API
compatibility. See the [developer guide](docs/developer-guide.md).

## Web UI languages

The selector at the top of the local page provides:

- English (`en`, default)
- Russian / Русский (`ru`)
- Ukrainian / Українська (`uk`)
- German / Deutsch (`de`)
- Modern Choctaw / Chahta Anumpa (`cho`)
- Simplified Chinese / 简体中文 (`zh-Hans`)
- Traditional Chinese / 繁體中文 (`zh-Hant`)
- Japanese / 日本語 (`ja-JP`)
- Korean / 한국어 (`ko-KR`)
- Latin American Spanish / Español — Latinoamérica (`es-419`)
- Brazilian Portuguese / Português — Brasil (`pt-BR`)
- French / Français (`fr-FR`)
- Thai / ไทย (`th-TH`)
- Vietnamese / Tiếng Việt (`vi-VN`)

These are the fourteen selectable in-app locales. English remains the default;
Simplified and Traditional Chinese are independently selectable rather than
being inferred from the browser or operating-system locale.

OpenAI's [Sora 2 launch page](https://openai.com/index/sora-2/) documents the
initial United States/Canada rollout but does not publish country-by-country
popularity figures. A contemporary [TechCrunch report](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/)
documents that the historical Android launch covered the United States, Canada,
Japan, South Korea, Taiwan, Thailand, and Vietnam. OpenAI also published localized
Sora 2 information in
[Japanese](https://openai.com/ja-JP/index/sora-2/),
[Korean](https://openai.com/ko-KR/index/sora-2/),
[Latin American Spanish](https://openai.com/es-419/index/sora-2/),
[Brazilian Portuguese](https://openai.com/pt-BR/index/sora-2/),
[French](https://openai.com/fr-FR/index/sora-2/),
[Thai](https://openai.com/th-TH/index/sora-2/), and
[Vietnamese](https://openai.com/vi-VN/index/sora-2/). This locale set serves
launch-market and broader audience coverage; it is not a verified popularity
ranking or evidence of endorsement or a country-specific rollout. The localized
OpenAI pages now state that the original Sora experience was discontinued on
April 26, 2026, so they do not establish current product availability.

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

The reproducible source baseline is CPython 3.13.15. On supported
Windows/Linux x86-64 systems, this project selects PyTorch 2.13.0 with CUDA
13.0. FFmpeg must be installed or placed in `ffmpeg/` for a manual source
environment.

Run the supported Web command without opening a browser:

```bash
python -m framemend web
```

Add `--open-browser` only when desired. Portable `run.bat` remains the
browser-oriented launcher.

Supported Python batch usage:

```python
from pathlib import Path

from framemend import BatchRequest, BatchSettings, process_batch

result = process_batch(
    BatchRequest(
        inputs=(Path("input.mp4"),),
        output_dir=Path("outputs"),
        settings=BatchSettings(
            watermark=True,
            cleaner="lama",
            preserve_clean_master=True,
            accept_unresolved_licenses=True,
        ),
    )
)

for output in result.outputs:
    print(output)
```

## Advanced overrides

Portable defaults are appropriate for an RTX 5070 Ti. Optional environment
variables include:

- `FRAMEMEND_DETECTION_BATCH_SIZE`
- `FRAMEMEND_INPAINT_BATCH_SIZE`
- `FRAMEMEND_UNBLEND_BATCH_SIZE`
- `FRAMEMEND_USE_NVENC=0` to force software x264
- `FRAMEMEND_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
- `FRAMEMEND_MASK_COVERAGE=conservative|standard|wider`
- `FRAMEMEND_NVENC_PRESET`, `FRAMEMEND_NVENC_CQ`, and `FRAMEMEND_NVENC_MULTIPASS`
- `FRAMEMEND_GRADIO_PORT` to request a fixed local port
- `FRAMEMEND_E2FGVI_CLIP_LENGTH`
- `FRAMEMEND_E2FGVI_OVERLAP`
- `FRAMEMEND_E2FGVI_NEIGHBOR_STRIDE`
- `FRAMEMEND_E2FGVI_MAX_REFS`
- `FRAMEMEND_E2FGVI_ROI_MARGIN`
- `FRAMEMEND_E2FGVI_MASK_PADDING`
- `FRAMEMEND_E2FGVI_MAX_ROI_PIXELS`
- `FRAMEMEND_E2FGVI_BF16`
- `FRAMEMEND_E2FGVI_COMPILE`

## Dataset

The original author published the labelled detector dataset on
[Hugging Face](https://huggingface.co/datasets/LLinked/sora-watermark-dataset).

## License and notices

> **Technical compliance audit, not legal advice.** Unresolved entries remain
> unresolved; FrameMend Portable v0.1.1 is not represented as fully
> license-cleared. Accepting terms or acknowledging a warning does not grant
> permission and does not replace a rights review for the intended use and
> redistribution.

FrameMend Portable remains an Apache-2.0 fork of SoraWatermarkCleaner by
linkedlist771. The root [LICENSE](LICENSE) is preserved. FrameMend Portable is
independent and is not affiliated with or endorsed by linkedlist771, OpenAI,
or NVIDIA.
Optional/runtime components retain their own licenses and unresolved status:

- Ultralytics remains temporarily distributed under AGPL-3.0, with the complete
  AGPL text and source location included. The detector-weight rights remain
  unresolved; the AGPL distribution posture does not resolve them.
- The upstream E2FGVI-HQ project/checkpoint and ProPainter have non-commercial
  terms. FrameMend's E2FGVI adaptation includes FuseFormer-derived source whose
  compared revision publishes no license; the modified vendored ProPainter/RAFT
  and DiffuEraser source mapping is also not fully pinned. Those components
  remain `unverified`. Stable Diffusion components have their own OpenRAIL
  terms, and NVIDIA VFX requires separate NVIDIA terms.
- LaMa/Big-LaMa and SpyNet/OpenMMLab code and weight provenance are recorded
  separately. A code license is not automatically a license for model weights;
  entries remain `unverified` where weight rights are not independently
  established.
- The pinned PCM weight repository declares no license. Its status is
  unresolved, not Apache-2.0.
- The portable FFmpeg build is GPL. FullOffline remains local developer tooling
  and is not a public release asset.

Review the source-license boundary in [LICENSE_SCOPE.md](LICENSE_SCOPE.md), the
complete [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), the machine-readable
[THIRD_PARTY_COMPONENTS.json](THIRD_PARTY_COMPONENTS.json), and the dated
[v0.1.0 technical license audit](docs/license-audit/windows-cuda-v0.1.0.md)
before use, redistribution, or commercial deployment.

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
- **Andrei Pemberton**
  ([@andreipemberton](https://github.com/andreipemberton)) and **Coda Lilitari**
  (AI coding collaborator) for this fork's
  portable Windows runtime, CUDA/RTX 50-series
  optimization, streaming batch queue, fourteen selectable Web UI locales, four-engine
  integration, scene/track temporal safety, optional verified model packs,
  sequential NVIDIA VFX cleanup/upscaling, interrupted-batch recovery,
  source-preserving output profiles, NVENC path, and reliability improvements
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
