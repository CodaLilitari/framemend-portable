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
- Added an optional standalone **NVIDIA VFX Video Super Resolution**
  post-process. After explicit NVIDIA-terms acceptance, the app downloads and
  verifies the pinned official `nvidia-vfx` 0.1.0.1 wheel (about 468 MiB
  downloaded and 793 MiB installed) under `user_data`.
- Added a default-on **Remove watermarks** toggle. With it enabled, a batch
  creates native `*_clean` outputs and can optionally add
  `*_clean_upscaled` derivatives. With it disabled, NVIDIA Video Super
  Resolution is selected automatically, the detector and cleaner are skipped,
  and the untouched source videos produce only `*_upscaled` derivatives.
- Added a two-phase clean-and-upscale path: all native `*_clean` masters stream
  first, then a single isolated NVIDIA VFX worker processes successful items
  and streams separate `*_clean_upscaled` derivatives one by one. The
  upscale-only path sends the original inputs directly to the same isolated
  worker without creating intermediate `*_clean` copies.
- Added aspect-preserving FHD, QHD, and UHD target envelopes plus 1.5x, 2x,
  3x, and 4x scale choices. UHD is the default and 4x is the maximum.
- Added selectable NVIDIA quality modes: Clean High
  (`HIGHBITRATE_HIGH`, default), Clean Ultra (`HIGHBITRATE_ULTRA`), and
  Compressed (`HIGH`) for artifact suppression.
- Added periodic elapsed-time status updates so long-running items remain
  visibly active between progress events.
- Added durable, local-only per-run diagnostics under
  `user_data/logs/runs/<run-id>/`: mirrored console output in `console.log`,
  periodic NVIDIA GPU telemetry in `gpu.csv`, Python fault output in
  `faults.log`, batch/model/video phase markers in `activity.json`, and one of
  `status.running.json`, `status.completed.json`, or `status.failed.json` for
  the run lifecycle. A forced reboot or system/driver failure can leave
  `status.running.json` behind; that shows only that a graceful shutdown was
  not recorded and is not proof that the application caused the crash.
- Added a localized **Stop current batch** action with an out-of-band
  cancellation signal. The NVIDIA VFX supervisor polls it about every 0.25
  seconds and terminates the worker process tree while retaining completed
  outputs and untouched source files; active cleaners and verified downloads
  stop at their next safe point.
- Added post-process stream preservation and recovery: the app makes a
  best-effort attempt to remux compatible audio, subtitles/data, chapters, and
  metadata where the derivative's output container permits. Native clean
  masters and original source files remain untouched after a skip,
  cancellation, worker failure, or mux fallback; unsupported streams can be
  omitted with a warning.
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
- Added NVIDIA VFX proprietary-license notices, explicit non-default
  acceptance, embedded-license preservation, and safeguards that exclude the
  NVIDIA wheel, DLLs, and models from starter and FullOffline archives.

### Changed

- Replaced the previous unreleased upscaler implementation with NVIDIA VFX
  Video Super Resolution before publishing it as a release feature.
- Replaced whole-segment average-box imputation with preset-controlled,
  frame-rate-aware median-center stabilization. Every preset keeps scene and
  watermark-location boundaries as hard stops and requires a supported local
  track before any missing frame is masked.
- The batch lifecycle now fully releases the detector and watermark-removal
  engine before NVIDIA processing, including any model cached by an earlier
  batch when upscale-only mode is selected. NVIDIA VFX runs in one isolated
  subprocess, reuses one filter load for the phase, and releases its CUDA
  context on exit; a later cleaning batch lazily reloads its cleaner.
- Documented that Video Super Resolution may reconstruct plausible rather than
  source-authentic detail and always produces a high-quality lossy H.264
  derivative, including inside MKV. The original source—and, when cleaning is
  enabled, the native clean output—remains the archival/editing master. The
  current path is per-frame, constant-frame-rate SDR 8-bit. HDR/10-bit,
  rotated, anamorphic, and variable-frame-rate input is skipped rather than
  silently changed.
- Made the small first-run starter ZIP the default release artifact. It
  downloads the hash-locked private runtime, pinned FFmpeg, detector, and
  selected model packs on demand; `-FullOffline` retains the preassembled core
  runtime build.
- Kept the portable CUDA foundation fixed at **PyTorch 2.12.1+cu132** and
  TorchVision 0.27.1+cu132 instead of accepting DiffuEraser's older upstream
  Torch pins, preserving RTX 50-series `sm_120` support.
- Extended Lilitari's fork credit to the four-engine integration, on-demand
  verified packs, scene/track temporal-safety rework, and two-phase NVIDIA VFX
  post-processing.

### Fixed

- Advanced temporal cleaners now adaptively split a scene/track segment into
  overlapping native-resolution windows when its combined watermark ROI would
  exceed the configured pixel or side budget. Every aligned crop is preflighted
  before inference, actual overlap controls emission and blending, and only a
  genuinely unsplittable single frame fails with an actionable diagnostic.
  ProPainter and DiffuEraser never silently resize or downscale a crop.
- NVIDIA VFX post-processing now prints a concise, trustworthy console
  lifecycle: phase `START`/`READY`, per-item `START`/`ACTIVE`/`DONE`/`FAIL`,
  and a final `SUMMARY`, including the available target, quality, geometry,
  encoder, frame, elapsed-time, and output details. A worker
  `item_complete` event is treated only as provisional metadata; `DONE` is
  emitted only after the controller validates the derivative and completes
  stream restoration.
- NVIDIA VFX worker stderr is now mirrored into the persistent application log
  instead of existing only as a short in-memory error tail, retaining native
  worker diagnostics when a post-process or GPU driver fails.
- Long-running cleaner and NVIDIA post-process activity markers now refresh
  periodically without per-frame disk writes. Candidate-inspection failures
  retain their filename and traceback, and a stop request during upscaling is
  recorded as cancellation rather than a completed batch.
- DiffuEraser's VAE, BrushNet, temporal UNet, and pipeline now load directly
  in FP16 through the supported Diffusers loader path before the device-only
  CUDA move. This removes the misleading empty `float32: []` cast warnings,
  preserves any loader-declared FP32 exceptions, avoids constructing the two
  largest checkpoints fully in FP32 first, and uses Diffusers' compatibility
  mapping for the VAE weights instead of a permissive manual state-dict load.
  The exact-match, idempotent overlay also upgrades already-extracted pinned
  runtimes and refuses to modify source that does not match the audited
  commit.
- Removed DiffuEraser's unsupported teardown-time
  `pipeline.to("cpu")` call after group offloading. UNet and BrushNet groups
  already return to CPU around inference; shutdown now drops the complete
  model graph, runs garbage collection, and clears the CUDA cache without the
  misleading group-offload and FP16-on-CPU warnings.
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
- Isolated upscaler control events from upstream stdout/stderr progress output,
  so partial log lines cannot hide a completed item, and made every upstream
  item exception stop the shared cached worker before another video can reuse
  uncertain model state.
- Prevented target envelopes from silently downscaling already-large inputs.
  Explicit scale factors remain capped at NVIDIA VFX's 4x maximum.
- Added explicit color-range and matrix conversion around the RGB NVIDIA pipe,
  plus geometry-profile NVENC preflights and safe x264 fallback selection.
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

- The pinned NVIDIA VFX wheel is size- and SHA-256-verified after explicit
  terms acceptance. User-side RTX 5070 Ti testing confirmed NVIDIA upscaling
  and ProPainter output quality on the processed files. The rc.6 diagnostic
  lifecycle, crash-marker survival, GPU sampler, and console lifecycle have
  automated coverage, but the exact starter archive still requires a clean,
  fresh-extraction validation; no upscale result should replace the accepted
  `*_clean` master.
- The rc.7 toggle and direct source-to-NVIDIA path passed all 176 automated
  tests, including default-on behavior, skipped cleaner/model setup,
  collision-safe `*_upscaled` naming, incremental publication, untouched
  source bytes, localized state retention, cached-model release, and
  cancellation during candidate probing or runtime setup. No new
  representative GPU render was performed for this UI-routing change.
- The adaptive DiffuEraser path completed the exact 430-frame RTX 5070 Ti input
  that previously failed on a 704x824 combined moving ROI. It retained the
  native 704x1280 geometry, 30 fps, all 430 frames, and the copied 96 kHz AAC
  source-audio stream. DiffuEraser remains explicitly experimental pending
  broader content testing.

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
