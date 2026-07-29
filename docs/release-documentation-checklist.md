# Stable-release documentation gate

Complete this documentation pass after the feature set and Web UI layout are
frozen, before promoting the Windows CUDA build from a prerelease.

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
C:\SoraWatermarkCleaner-Windows-CUDA\
D:\SoraWatermarkCleaner-Windows-CUDA\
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
7. Choosing a cleaning engine, output profile, language, and optional
   post-process.
8. Any first-use model download and license-acceptance prompt. For NVIDIA
   Video Super Resolution, capture the unchecked-by-default acceptance control,
   links to all three NVIDIA terms, download progress, and ready state.
9. Starting and stopping a batch, including what completed files are retained.
10. Individual results appearing as each video completes.
11. The displayed output-folder field and the same folder opened in Explorer.
12. Native `*_clean` masters and optional `*_clean_upscaled` derivatives.
13. The most common recovery messages and where to find logs.

Use safe, non-personal Sora 2 demonstration clips. Redact usernames, unrelated
files, browser accounts, access tokens, and machine-specific private details.
Add concise alt text and a caption to every screenshot.

## Output locations and naming

State these rules explicitly in both the quick-start guide and the detailed
reference:

- A portable Gradio batch is saved beneath:

  ```text
  <portable-folder>\user_data\gradio_outputs\
      cleaned_YYYYMMDD_HHMMSS_xxxxxx\
  ```

  The exact permanent folder for the current batch is displayed in the Web UI.

- A source-run Gradio batch defaults to:

  ```text
  <repository>\gradio_outputs\cleaned_YYYYMMDD_HHMMSS_xxxxxx\
  ```

  If `SORAWM_DATA_DIR` is set, it instead uses:

  ```text
  <SORAWM_DATA_DIR>\gradio_outputs\cleaned_YYYYMMDD_HHMMSS_xxxxxx\
  ```

- Normal completed masters retain the source container where possible and use
  `<original-name>_clean.<source-extension>`. Lossless masters use MKV.
- NVIDIA VFX outputs are separate lossy derivatives named
  `<original-name>_clean_upscaled.mp4`, or MKV when derived from an MKV master.
  They never replace the native clean master.
- Document the aspect-preserving FHD/QHD/UHD and 1.5x/2x/3x/4x target choices,
  UHD default, 4x maximum, and the Clean High, Clean Ultra, and Compressed
  quality choices.
- State that the initial NVIDIA path supports SDR 8-bit sources and rejects
  HDR/10-bit input. Do not describe the per-frame API integration as temporal.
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
- Validate one short NVIDIA VFX CUDA derivative from a clean first-use install
  and verify that the native `*_clean` file, audio sync, aspect ratio, frame
  rate, and selected output target remain correct.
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
