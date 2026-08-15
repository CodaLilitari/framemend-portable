# FrameMend Portable RC.9 bounded RTX validation

**Result: passed for the bounded configuration below.** This is a technical
validation of the RC.9 candidate on one RTX 5070 Ti system, not a universal
hardware, quality, stability, compatibility, or legal-clearance claim.

The current [visual Windows quick start](../windows-quick-start.md) uses
privacy-cropped RC.12 Web UI screenshots made with the same
verified-benign synthetic-media policy. The historical RC.9 validation result
below remains the processing baseline carried forward by RC.12.

## Environment

- Date: 2026-08-03
- GPU: NVIDIA GeForce RTX 5070 Ti, 16,303 MiB reported VRAM
- Driver: 610.62
- PyTorch: 2.12.1+cu132 with native `sm_120` support
- NVIDIA VFX Python runtime: pinned 0.1.0.1
- Application path: fresh drive-root RC.9 portable candidate extraction
- Input media: short, locally generated, verified-benign SDR 8-bit test clips
  with CFR video, AAC audio, BT.709 signaling, and identifying container
  metadata. No public or randomly downloaded media was used.

## Results

| Gate | Result |
| --- | --- |
| Three consecutive Denoise Low → Deblur Low → Standard High UHD runs | Passed without OOM, native CUDA failure, or driver reset |
| Three-effect VRAM headroom | Passed; driver-reported free VRAM after effect loading remained far above the required 2 GiB |
| UHD geometry | 960×540 became 3840×2160 without aspect-ratio change |
| Repeatability | All three validated UHD derivatives had the same byte size and SHA-256 |
| Cleanup only | Denoise-only, Deblur-only, and Denoise → Deblur all completed at source resolution |
| Upscale only above 4096 | Auto selected `hevc_nvenc`; 704×1280 became 2816×5120 with MP4 `hvc1` tagging |
| Three-item chain | One isolated worker processed three sequential Denoise → Deblur → Upscale jobs and retained each validated output |
| Cancellation | Cancellation after live worker progress terminated the isolated worker, removed staging media, retained the atomic manifest, and left the item recoverable |
| Manual recovery | The cancelled NVIDIA stage resumed from its manifest and completed successfully |
| Worker and VRAM release | No NVIDIA worker or FFmpeg child remained; observed idle VRAM returned to or below the pre-gate baseline |
| Audio and cadence | Source/output video frame counts, CFR, start time, video duration, and audio duration matched in the checked pairs |
| Signaling and metadata | BT.709 range/matrix signaling, pixel format, compatible AAC audio, language tag, and test title metadata were retained |

Representative checked pairs:

- 12 source frames → 12 UHD frames at 12 fps, with exactly 1.000 seconds of
  video and audio.
- 48 source frames → 48 cleanup-only frames at 24 fps, with exactly 2.000
  seconds of video and audio.
- One portrait source frame → one 2816×5120 HEVC frame, with exactly 1.000
  seconds of video and audio.

The worker's structured metrics reported independent effect, transfer,
encode, validation, and remux durations and used NVENC for the tested H.264
and HEVC outputs.

## Visual inspection and limits

Three sampled motion positions remained geometrically coherent with no observed
frame tearing or warping. The deliberately saturated, high-contrast synthetic
pattern did expose visible edge smoothing and mild halo/ringing after the full
three-effect chain. This is why:

- NVIDIA processing is off by default;
- Denoise and Deblur default to Low when enabled;
- selecting both cleanup effects shows an overprocessing warning; and
- the combined path is documented as an advanced, source-dependent option.

The check does not establish that Denoise + Deblur will improve every Sora
source or that every RTX model and driver combination will behave identically.
Users should compare a short representative segment before committing to a
long batch, especially when the source contains intentional grain, compression
blocks, bokeh, severe motion blur, or very sharp high-contrast edges.

## Distribution boundary

This validation does not resolve the detector-weight, PCM-weight, Big-LaMa
checkpoint, SPyNet checkpoint-scope, Ultralytics AGPL posture, Microsoft
runtime, or full Python-runtime redistribution findings recorded in
`THIRD_PARTY_COMPONENTS.json`. The public artifact remains a lean starter that
does not redistribute the private runtime, FFmpeg binary, models, NVIDIA
runtime, or `user_data`. The audit is technical documentation, not legal
advice.
