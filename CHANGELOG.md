# Changelog

All notable fork-specific changes are documented here. The original
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
history remains available in Git. This changelog tracks work after the
upstream `portable-fix` baseline at commit `0bc38b9`.

## Unreleased

### Added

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

### Changed

- Made the small first-run starter ZIP the default release artifact. It
  downloads the hash-locked private runtime, pinned FFmpeg, detector, and
  selected model packs on demand; `-FullOffline` retains the preassembled core
  runtime build.
- Kept the portable CUDA foundation fixed at **PyTorch 2.12.1+cu132** and
  TorchVision 0.27.1+cu132 instead of accepting DiffuEraser's older upstream
  Torch pins, preserving RTX 50-series `sm_120` support.
- Extended Lilitari's fork credit to the four-engine integration, on-demand
  verified packs, and scene/track temporal-safety rework.

### Fixed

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
