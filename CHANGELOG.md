# Changelog

All notable fork-specific changes are documented here. The original
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
history remains available in Git. This changelog tracks work after the
upstream `portable-fix` baseline at commit `0bc38b9`.

## Unreleased

### Fixed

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
