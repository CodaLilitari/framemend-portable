# FrameMend Portable — source Gradio and Python API

This page documents the developer-facing interfaces separately from the
recommended portable Windows workflow.

FrameMend Portable is an independent fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. The original Apache-2.0 license, attribution, and citation
remain applicable. FrameMend Portable is not affiliated with or endorsed by
linkedlist771, OpenAI, or NVIDIA.

For normal Windows use, start with the
[visual Windows quick start](windows-quick-start.md) and
[detailed one-click guide](../one-click-portable.md).

## Supported entry points

| Interface | Intended audience | Status in rc.8 |
| --- | --- | --- |
| Portable Windows Gradio/Web UI | Normal Windows users | Primary and recommended |
| Source-run Gradio/Web UI | Developers working from a checkout | Supported |
| Python API | Developers and scripts | Supported with an explicit `output_path` |
| End-user video CLI | Command-line users | **Not currently provided** |

The maintenance commands for downloading optional model packs are not a
general video-processing CLI. Do not present the internal worker, preflight,
or model-pack commands as supported replacements for the Web UI.

## Source environment

Install the source environment with
[uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

The project selects its supported PyTorch/CUDA dependencies through
`pyproject.toml` and `uv.lock`. A manual source environment also needs FFmpeg
and ffprobe either installed on the system or placed in the repository's
`ffmpeg/` folder.

Do not install an optional backend's upstream requirements over this
environment. In particular, older DiffuEraser Torch pins can replace the
validated RTX 50-series CUDA path.

## Run the source Gradio interface

Run:

```bash
uv run python gradio_app.py
```

The interface binds to `127.0.0.1` by default. Set
`SORAWM_GRADIO_PORT` before launch only when a fixed local port is needed.

The source-run Web UI defaults to:

```text
<repository>\gradio_outputs\
    processed_YYYYMMDD_HHMMSS_xxxxxx\
```

If `SORAWM_DATA_DIR` is set, it instead uses:

```text
<SORAWM_DATA_DIR>\gradio_outputs\
    processed_YYYYMMDD_HHMMSS_xxxxxx\
```

The exact permanent batch folder is displayed in the Web UI. Completed files
appear individually as they validate; no combined results ZIP is created.

The source Gradio interface uses the same batch controls, independent NVIDIA
cleanup/upscaling choices, output naming, cancellation behavior, and manual
`batch_state.json` recovery flow as the portable interface. Optional NVIDIA
VFX still requires Windows x64, a supported NVIDIA RTX/CUDA environment, and
explicit acceptance of NVIDIA's separate terms before its pinned runtime is
downloaded.

## Python API

Python callers choose the destination explicitly. The API does not silently
select a Gradio batch folder:

```python
from pathlib import Path

from sorawm.core import SoraWM
from sorawm.schemas import CleanerType, MaskCoverage, OutputQuality

input_path = Path("input.mp4")
output_path = Path("outputs/input_clean.mp4")

cleaner = SoraWM(cleaner_type=CleanerType.LAMA)
cleaner.run(
    input_path,
    output_path,
    output_quality=OutputQuality.SOURCE_FAITHFUL,
    mask_coverage=MaskCoverage.STANDARD,
)
```

For temporal E2FGVI-HQ cleaning on a compatible NVIDIA CUDA system:

```python
cleaner = SoraWM(cleaner_type=CleanerType.E2FGVI_HQ)
```

Keep source and destination paths distinct. `SoraWM.run` creates a missing
destination parent directory, but the caller remains responsible for choosing
the output name, deciding collision behavior, and recording failures for a
scripted batch.

## No supported video CLI in rc.8

FrameMend rc.8 does not ship a validated end-user command such as
`framemend input.mp4 --output ...`. Use the portable or source Gradio interface
for interactive single-file and batch processing, or write a Python caller
around `SoraWM`.

A future video CLI must define and test its default output directory,
`--output`/`--output-dir` behavior, collision handling, batch naming, exit
codes, failures, and cancellation before it is documented as supported.

## Useful source overrides

Portable defaults are suitable for the validated RTX 5070 Ti profile.
Developer overrides include:

- `SORAWM_DATA_DIR`
- `SORAWM_GRADIO_PORT`
- `SORAWM_DETECTION_BATCH_SIZE`
- `SORAWM_INPAINT_BATCH_SIZE`
- `SORAWM_USE_NVENC=0` to force software x264
- `SORAWM_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
- `SORAWM_MASK_COVERAGE=conservative|standard|wider`
- `SORAWM_NVENC_PRESET`, `SORAWM_NVENC_CQ`, and
  `SORAWM_NVENC_MULTIPASS`
- `SORAWM_E2FGVI_CLIP_LENGTH`
- `SORAWM_E2FGVI_OVERLAP`
- `SORAWM_E2FGVI_NEIGHBOR_STRIDE`
- `SORAWM_E2FGVI_MAX_REFS`
- `SORAWM_E2FGVI_ROI_MARGIN`
- `SORAWM_E2FGVI_MASK_PADDING`
- `SORAWM_E2FGVI_MAX_ROI_PIXELS`
- `SORAWM_E2FGVI_BF16`
- `SORAWM_E2FGVI_COMPILE`

Change one performance override at a time and validate a short representative
clip before starting a long batch.
