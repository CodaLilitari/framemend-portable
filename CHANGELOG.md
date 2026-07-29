# Changelog

All notable fork-specific changes are documented here. The original
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
history remains available in Git. This changelog tracks work after the
upstream `portable-fix` baseline at commit `0bc38b9`.

## Unreleased

### Added

- Added a localized **Mask coverage** selector for Conservative, Standard, and
  Wider scene-local presets. Standard is the default; the same stable values
  are available through the Python API and
  `SORAWM_MASK_COVERAGE=conservative|standard|wider`.
- Added robust temporal detection-box stabilization, deterministic
  watermark-location boundaries, confidence and geometry validation, bounded
  short-gap interpolation, and resolution-aware mask expansion.
- Added an optional standalone **SeedVR2 7B FP8** post-process. The lean starter
  downloads and verifies its approximately **8.36 GiB** standard non-sharp
  DiT, FP16 VAE, and pinned NumZ source only when the option is first selected.
- Added a two-phase batch path: all native `*_clean` masters stream first, then
  a single SeedVR2 worker processes successful items and streams separate
  `*_clean_upscaled.mp4` derivatives one by one. Any MKV clean master produces
  a `*_clean_upscaled.mkv` derivative whose video is still lossy H.264.
- Added a conservative 1080-short-edge/1920-long-edge-maximum upscale preset,
  which skips any input that cannot be enlarged while respecting both caps,
  including `1920x720`, instead of silently downscaling it.
- Added periodic elapsed-time status updates so long-running 7B items remain
  visibly active between upstream progress events.
- Added a localized **Stop current batch** action with an out-of-band
  cancellation signal. The SeedVR2 supervisor polls it about every 0.25
  seconds and terminates the worker process tree while retaining completed
  native clean files; active cleaners and verified downloads stop at their
  next safe point.
- Added post-process stream preservation and recovery: compatible audio,
  subtitles/data, chapters, and metadata are remuxed where the derivative's
  output container permits, while native clean masters remain available after
  a skip, cancellation, worker failure, or mux fallback.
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
- Added Apache-2.0 notice and attribution for the pinned NumZ standalone
  SeedVR2 integration.

### Changed

- Replaced whole-segment average-box imputation with preset-controlled,
  frame-rate-aware median-center stabilization. Every preset keeps scene and
  watermark-location boundaries as hard stops and requires a supported local
  track before any missing frame is masked.
- The batch lifecycle now fully releases the detector and watermark-removal
  engine before post-processing. SeedVR2 runs in one isolated subprocess,
  reuses one model load for the post-process phase, and releases its CUDA
  context on exit; a later batch lazily reloads its cleaner.
- Documented that SeedVR2 reconstructs plausible rather than source-authentic
  fine detail and produces a high-quality lossy derivative. The native clean
  output remains the archival/editing master.
- Made the small first-run starter ZIP the default release artifact. It
  downloads the hash-locked private runtime, pinned FFmpeg, detector, and
  selected model packs on demand; `-FullOffline` retains the preassembled core
  runtime build.
- Kept the portable CUDA foundation fixed at **PyTorch 2.12.1+cu132** and
  TorchVision 0.27.1+cu132 instead of accepting DiffuEraser's older upstream
  Torch pins, preserving RTX 50-series `sm_120` support.
- Extended Lilitari's fork credit to the four-engine integration, on-demand
  verified packs, scene/track temporal-safety rework, and two-phase SeedVR2
  post-processing.

### Fixed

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
- Isolated SeedVR2 control events from upstream stdout/stderr progress output,
  so partial log lines cannot hide a completed item, and made every upstream
  item exception stop the shared cached worker before another video can reuse
  uncertain model state.
- Prevented already-large inputs from being silently downscaled to the
  SeedVR2 preset and then enlarged again, including wide inputs whose long
  edge already reaches 1920 even when the short edge is below 1080.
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

- SeedVR2 downloads are size- and SHA-256-verified, and its standalone source
  is pinned to commit `4490bd1f482e026674543386bb2a4d176da245b9`. A
  representative SeedVR2 CUDA derivative still needs user quality validation;
  no upscale result should replace the accepted `*_clean` master.
- DiffuEraser model/download, adapter, dependency, clip, and offload paths have
  automated coverage, but an actual DiffuEraser CUDA output render has **not**
  been validated on this machine. The engine remains explicitly experimental.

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
- Reproducible portable-build tooling with a complete hash lock, SHA-256
  verification, atomic installation, preflight checks, ZIP64 packaging,
  release checksum, and build manifest.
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
- Credited linkedlist771 for the original project and Lilitari for this fork's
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
