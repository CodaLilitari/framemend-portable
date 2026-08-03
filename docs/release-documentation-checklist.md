# FrameMend Portable stable-release documentation gate

Complete this documentation pass after the feature set and Web UI layout are
frozen, before promoting the Windows CUDA build from a prerelease.

> **Current state:** v0.1.0-rc.8 was published as a prerelease on 2026-08-03.
> The bounded RTX 5070 Ti processing and interrupted-batch recovery gates
> passed. The final runtime code passed a fresh drive-root launch and benign
> UI/documentation run; the clean tagged archive, checksum, tag provenance,
> release assets, fork relationship, and six screenshots were then audited.
> Promotion from prerelease to a stable release remains a separate gate.

## Naming, fork status, and attribution

- Use **FrameMend Portable** as the current public project name.
- The main English subtitle must include the exact phrase
  **Sora watermark remover**.
- Describe the project as an independent Windows portable fork optimized for
  NVIDIA GeForce RTX GPUs with CUDA acceleration and expanded or advanced
  temporal cleanup. Do not claim it is “best” or “better” without a documented
  comparative benchmark.
- State clearly that it is an independent fork of
  [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
  by linkedlist771 and is not affiliated with or endorsed by linkedlist771,
  OpenAI, or NVIDIA.
- Preserve the original author attribution, Apache-2.0 license, original
  BibTeX citation, acknowledgments, and full Lilitari enhancement credit.
- Verify every modified upstream-derived file carries a prominent
  FrameMend-fork modification notice, as required by Apache-2.0 section 4(b).
- Audit the staged portable folder and final ZIP for the root `LICENSE`,
  `THIRD_PARTY_NOTICES.md`, and applicable complete third-party license texts.
- Use `https://github.com/andreipemberton/framemend-portable` for current
  fork-owned repository links. Keep upstream and model URLs unchanged.
- Preserve historical rc.1–rc.7 tag names and archive filenames. Add an rc.8
  download link only after the matching release asset exists and is verified.

## Audience and supported entry points

Document these paths separately so users are never asked to infer that they
behave the same way:

1. **Portable Windows Gradio/Web UI** — the primary and recommended path for
   normal Windows users.
2. **Source-run Gradio/Web UI** — intended for developers who install the
   project from source.
3. **Python API** — intended for developers and scripts.
4. **Command line** — do not describe the current Python example as a finished
   end-user CLI. Before release, either add and validate a real video CLI or
   state clearly that one is not currently provided.

The user-facing guide should lead with the portable Gradio path. It must not
require knowledge of Python, Git, FFmpeg, CUDA Toolkit installation, or
ComfyUI.

## Windows extraction guidance

Recommend fully extracting the ZIP directly beneath a local drive letter, for
example:

```text
C:\FrameMend-Portable\
D:\FrameMend-Portable\
```

Explain that users must not run the application from inside the ZIP. A short,
drive-root folder reduces path depth for Python packages, model caches,
temporary files, and third-party tools. It is defense in depth in addition to
the application's own safe staging-name and output-name handling; it is not a
request to weaken Windows security or require the system-wide long-path policy.

Also advise against deeply nested Downloads/Desktop folders, cloud-synced
folders, and network drives for the first test.

## Screenshot walkthrough

Use current screenshots from a clean Windows test extraction and cover, in
order:

1. The downloaded release assets and which ZIP a new user should choose.
2. Extracting the complete ZIP to a short drive-root folder.
3. The extracted folder and `run.bat`.
4. The first-launch terminal while the private runtime and FFmpeg are prepared.
5. The local browser page and confirmation that it binds to `127.0.0.1`.
6. Selecting multiple videos with **Browse and add videos**, including
   Ctrl/Shift multi-select and adding another selection.
7. Choosing a cleaning engine, output profile, language, independent NVIDIA
   Cleanup and Upscale controls, cleanup strength, target, upscale model, and
   output codec.
8. Any first-use model download and license-acceptance prompt. For either
   NVIDIA cleanup or upscaling, capture the unchecked-by-default acceptance
   control, links to all three NVIDIA terms, download progress, and ready
   state.
9. Starting and stopping a batch, including what completed files are retained.
10. Individual results appearing as each video completes.
11. The displayed output-folder field and the same folder opened in Explorer.
12. Native `*_clean` masters and representative direct/chained NVIDIA
    derivatives using the naming matrix below.
13. The manual **Recover interrupted batch** panel, Resume, Dismiss, and the
    most common recovery/log messages.

Use only short, verified-benign, user-owned demonstration clips; do not fetch
random public videos for documentation. Redact usernames, unrelated files,
browser accounts, access tokens, and machine-specific private details. Add
concise alt text and a caption to every screenshot.

## Output locations and naming

State these rules explicitly in both the quick-start guide and the detailed
reference:

- A portable Gradio batch is saved beneath:

  ```text
  <portable-folder>\user_data\gradio_outputs\
      processed_YYYYMMDD_HHMMSS_xxxxxx\
  ```

  The exact permanent folder for the current batch is displayed in the Web UI.

- A source-run Gradio batch defaults to:

  ```text
  <repository>\gradio_outputs\processed_YYYYMMDD_HHMMSS_xxxxxx\
  ```

  If `SORAWM_DATA_DIR` is set, it instead uses:

  ```text
  <SORAWM_DATA_DIR>\gradio_outputs\processed_YYYYMMDD_HHMMSS_xxxxxx\
  ```

- Normal completed masters retain the source container where possible and use
  `<original-name>_clean.<source-extension>`. Lossless masters use MKV.
- NVIDIA VFX outputs are separate lossy derivatives. Document the exact matrix:

  | Processing | Output |
  | --- | --- |
  | Watermark only | `*_clean` |
  | Direct Denoise / Deblur | `*_denoised` / `*_deblurred` |
  | Direct upscale | `*_upscaled` |
  | Direct cleanup + upscale | `*_denoised_upscaled` / `*_deblurred_upscaled` |
  | Watermark + cleanup | `*_clean_denoised` / `*_clean_deblurred` |
  | Watermark + upscale | `*_clean_upscaled` |
  | All three | `*_clean_denoised_upscaled` / `*_clean_deblurred_upscaled` |

  When watermark removal is enabled, NVIDIA outputs never replace the native
  clean master. When cleanup is followed by upscaling, no cleanup-only
  intermediate is saved.
- Document the aspect-preserving FHD/QHD/UHD and 1.5x/2x/3x/4x target choices,
  UHD default, 4x maximum, and Standard High (default), Standard Ultra,
  Clean-source High, and Clean-source Ultra model choices.
- Document Cleanup Off (default), Denoise, and Deblur; Strength Low (default),
  Medium, High, and Ultra; Upscale Off by default; and Codec Auto (default),
  H.264, and HEVC.
- Document that Auto uses H.264 only when both dimensions are at most 4096 and
  HEVC when either dimension is above 4096; explicit H.264 above 4096 fails
  preflight, and any dimension above 8192 is rejected. Document visible
  x264/x265 fallback reporting and HEVC `hvc1` tagging.
- State the per-frame order as `decode → optional cleanup → optional upscale →
  one final encode`, and state clearly that NVIDIA cleanup is
  same-resolution.
- State that the initial NVIDIA path supports SDR 8-bit sources and rejects
  HDR/10-bit input. Do not describe the per-frame API integration as temporal.
- Explain atomic `batch_state.json`, exact-setting restoration, output
  revalidation, pending-only retry, and Dismiss marking a batch abandoned
  without deleting anything.
- Python API callers choose the destination by passing `output_path`; the API
  does not silently select the Gradio batch folder.
- If a real CLI is added, document and test its default output directory,
  `--output`/`--output-dir` behavior, collision handling, batch naming, and exit
  codes before presenting it as supported.

## Required validation before capturing screenshots

- Start from the exact release-candidate starter ZIP, not the development
  checkout.
- Test a fresh drive-root extraction as a standard Windows user.
- Complete first launch and a second launch using the prepared private runtime.
- Process a safe multi-video Sora 2 batch through Gradio and inspect every
  advertised output path and filename.
- Exercise no-watermark passthrough, one actual watermark removal, Stop current
  batch, and one optional-model first-use path.
- **Completed 2026-08-03:** the bounded RTX 5070 Ti matrix passed Standard High
  upscale-only; Denoise Low cleanup-only and chained; Deblur Low cleanup-only
  and chained; Auto HEVC at 4128x1024; a three-video chained Gradio batch;
  cancellation; exact CFR/frame/duration/aspect, color/chroma and metadata
  signaling, bit-identical copied audio, visual inspection, worker exit, and
  VRAM-release checks.
- **Completed 2026-08-03:** three consecutive combined cleanup-plus-upscale
  invocations avoided OOM and driver reset and retained 14.62 GiB of
  driver-reported free VRAM after both effects loaded, exceeding the 1 GiB
  gate. Chaining is therefore enabled in the rc.8 prerelease.
- **Completed 2026-08-03:** after forced termination immediately after the
  first clean manifest, manual resume retained the first validated output with
  the same SHA-256 and retried only pending work. Cancellation left no output
  or staging residue and the worker exited. Dismiss must continue to delete
  nothing.
- Inspect both portable archives and confirm that neither redistributes the
  NVIDIA wheel, DLLs, or models. Confirm the installed package preserves its
  embedded license files under `user_data`.
- If a CLI is added, run its help, single-file, multi-file, explicit-output,
  failure, and cancellation paths. Do not document untested commands.
- Retake screenshots after any UI wording, layout, filename, or output-folder
  change.

## Documentation deliverables

- A short visual quick start linked near the top of `README.md`.
- A detailed portable Windows guide linked from the release notes.
- A separate developer page for source Gradio and the Python API or validated
  CLI.
- Matching output-location and troubleshooting language in all maintained
  translations.
- A final link and screenshot check against the published release assets.
- **Completed 2026-08-03:** six genuine screenshots from the fresh drive-root
  extraction document the local UI, multi-file selection, NVIDIA controls and
  terms, active batch state, permanent individual outputs, and manual recovery.
- **Completed 2026-08-03:** the named ZIP and `.sha256` assets were published
  at tag `windows-cuda-v0.1.0-rc.8`; GitHub reports the expected asset digest,
  and the repository remains a fork of `linkedlist771/SoraWatermarkCleaner`.
