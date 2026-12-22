# FrameMend command-line guide

FrameMend v0.1.0 supports the same processing stages from the portable command
line and the Web UI. Both adapters use the shared `framemend.pipeline` service;
the CLI does not import or start Gradio.

For a portable extraction, use:

```powershell
.\framemend-cli.bat <command> [options]
```

For a source checkout or installed package, use either:

```powershell
python -m framemend <command> [options]
framemend <command> [options]
```

Run `.\framemend-cli.bat --help` and
`.\framemend-cli.bat process --help` for the complete current option list.
Help does not load models, initialize CUDA, download files, start Gradio, or
open a browser.

## Portable update boundary

Historically, RC.12 was the first updater-aware portable version, so RC.11 and
earlier could not discover it themselves. That transition required a manual
RC.12 installation; it is background context, not the current installation
instruction. The `run.bat` Web-launch prompt defaults to **No**. Normal CLI
commands — including `framemend web` and `framemend-cli.bat web` — never check
for, prompt for, download, or apply a portable update. There is no implicit
terms acceptance or background update path in the CLI.

RC.14 introduced the one-time manual clean-install boundary: the immutable
RC.12/RC.13 checker cannot correctly enumerate GitHub responses containing
multiple releases and expects the old versioned archive root. Stop the old app,
install stable v0.1.0 cleanly
at `C:\FM`, and keep the prior folder as rollback. Copy only finished
user-owned outputs or explicitly needed settings; do not merge `python/`,
`ffmpeg/`, updater transactions, caches, or pending recovery state. Automatic
schema-2 updates may resume from the clean v0.1.0 installation.

When a Web-launch update is explicitly accepted, only an exact newer immutable
GitHub release whose API SHA-256, canonical ZIP, `UPDATE_MANIFEST.json`, and
manifest-bound `launcher.dat` all agree can be applied. It preserves
`models/`, `python/`, `ffmpeg/`, `user_data/`, outputs, logs, and recovery
state, then reopens FrameMend. Offline or failed checks start the installed
version instead.

## Terms and unresolved-license acknowledgments

The current 20-component inventory records 9 verified and 11 unverified
entries. The CLI never accepts terms implicitly:

- Watermark removal currently requires
  `--accept-unresolved-licenses` because the detector-weight rights remain
  unresolved. DiffuEraser also uses a PCM weight whose repository declares no
  license. The E2FGVI-HQ adaptation contains FuseFormer-derived source whose
  compared revision publishes no license, so its component status is also
  `unverified`.
- E2FGVI-HQ, ProPainter, and DiffuEraser require
  `--accept-noncommercial-terms`.
- `--cleaner unblend` loads neither the detector nor a model pack and requires
  no acknowledgment for watermark removal.
- Denoise, Deblur, or upscaling requires `--accept-nvidia-terms`.

An unresolved-license acknowledgment records that you reviewed the warning. It
does not create permission, cure a license problem, or represent legal advice.
Inspect the current inventory first:

```powershell
.\framemend-cli.bat licenses
.\framemend-cli.bat licenses --json
```

## Processing examples

The examples use `input.mp4`. Quote any path containing spaces.

### Watermark removal only

```powershell
.\framemend-cli.bat process input.mp4 `
  --watermark `
  --cleaner lama `
  --accept-unresolved-licenses
```

For a non-commercial temporal cleaner:

```powershell
.\framemend-cli.bat process input.mp4 `
  --cleaner e2fgvi-hq `
  --accept-noncommercial-terms `
  --accept-unresolved-licenses
```

The other cleaner values are `propainter`, `diffueraser`, and `unblend`. Output
quality can be `balanced`, `source-faithful`, or `lossless-master`; mask coverage
can be `conservative`, `standard`, or `wider`.

Clips that carry your own measured mark can be recovered instead of repainted:

```powershell
.\framemend-cli.bat process input.mp4 --cleaner unblend
```

`unblend` needs the private profile of that mark in `models/unblend`; see the
[README](../README.md#unblend--recovery-under-your-own-mark). Clips with
another account's mark, an unsupported size, or a mark that cannot be located
with certainty are reported as failed items and left untouched, and the batch
continues. `--mask-coverage` has no effect on it.

### Denoise only

```powershell
.\framemend-cli.bat process input.mp4 `
  --no-watermark `
  --denoise low `
  --accept-nvidia-terms
```

### Deblur only

```powershell
.\framemend-cli.bat process input.mp4 `
  --no-watermark `
  --deblur low `
  --accept-nvidia-terms
```

### Denoise and Deblur at the source resolution

```powershell
.\framemend-cli.bat process input.mp4 `
  --no-watermark `
  --denoise low `
  --deblur low `
  --accept-nvidia-terms
```

When both are selected, FrameMend performs Denoise first and Deblur second.
This is a FrameMend engineering choice: NVIDIA identifies both as
same-resolution operations and recommends Deblur as a possible
super-resolution pre-process, but does not prescribe this two-cleanup order.
Inspect the result for texture loss, halos, and ringing.

### Upscale only

```powershell
.\framemend-cli.bat process input.mp4 `
  --no-watermark `
  --upscale uhd `
  --upscale-model standard-high `
  --codec auto `
  --accept-nvidia-terms
```

Targets are `fhd`, `qhd`, `uhd`, `1.5x`, `2x`, `3x`, and `4x`.
Upscale models are `standard-high`, `standard-ultra`, `clean-high`, and
`clean-ultra`.

### Cleanup followed by upscale

```powershell
.\framemend-cli.bat process input.mp4 `
  --no-watermark `
  --denoise low `
  --upscale uhd `
  --accept-nvidia-terms
```

To use both cleanup effects:

```powershell
.\framemend-cli.bat process input.mp4 `
  --no-watermark `
  --denoise low `
  --deblur low `
  --upscale uhd `
  --accept-nvidia-terms
```

FrameMend performs the selected NVIDIA stages in memory and makes one final
encode; it does not create a hidden lossy cleanup intermediate.

### Watermark removal followed by one NVIDIA stage

Watermark removal plus Deblur:

```powershell
.\framemend-cli.bat process input.mp4 `
  --watermark `
  --deblur low `
  --accept-unresolved-licenses `
  --accept-nvidia-terms
```

Watermark removal plus upscaling:

```powershell
.\framemend-cli.bat process input.mp4 `
  --watermark `
  --upscale uhd `
  --accept-unresolved-licenses `
  --accept-nvidia-terms
```

The native `*_clean` master is published and retained before any NVIDIA
derivative by default. Add `--no-preserve-clean-master` to omit that generated
master after the NVIDIA result validates. Failure or cancellation keeps it for
recovery, and watermark-only jobs always keep their output.

Automatic output names use short stage tokens in processing order:

| Processing | Automatic suffix |
| --- | --- |
| Watermark removal | `_clean` |
| Denoise / Deblur / both | `_dn` / `_db` / `_dn_db` |
| Upscale | `_up` |
| Watermark + Denoise + Deblur + Upscale | `_clean_dn_db_up` |

Other combinations concatenate the same `clean`, `dn`, `db`, and `up` tokens
in stage order. Legacy recovery manifests keep their exact recorded filenames.

### All stages

```powershell
.\framemend-cli.bat process input.mp4 `
  --watermark `
  --cleaner propainter `
  --denoise low `
  --deblur low `
  --upscale uhd `
  --upscale-model standard-high `
  --codec auto `
  --preserve-clean-master `
  --accept-noncommercial-terms `
  --accept-unresolved-licenses `
  --accept-nvidia-terms
```

The order is:

```text
watermark removal → Denoise → Deblur → Upscale
```

FrameMend cleans every batch item sequentially and publishes its native master,
unloads the watermark models, and then starts one isolated NVIDIA worker.
Videos are never processed in parallel on the GPU.

## Files, directories, and output destinations

Multiple files and directories can be mixed. Directories are non-recursive by
default, duplicates are removed, and resolved inputs are sorted
deterministically:

```powershell
.\framemend-cli.bat process .\clips first.mp4 second.mp4 `
  --output-dir D:\FrameMend-Outputs `
  --accept-unresolved-licenses
```

Add `--recursive` to include videos in subdirectories.

`--output FILE` requires exactly one resolved input and names the final selected
stage:

```powershell
.\framemend-cli.bat process input.mp4 `
  --output D:\FrameMend-Outputs\finished.mp4 `
  --upscale qhd `
  --accept-unresolved-licenses `
  --accept-nvidia-terms
```

When watermark removal and an NVIDIA stage are both enabled, the explicit file
is the NVIDIA derivative and the collision-safe native `*_clean` master remains
beside it by default. Use `--no-preserve-clean-master` to omit the generated
master only after the derivative validates and a fresh strong validation proves
that generated clean file is unchanged. A user-replaced or edited file is not
deleted. Cancellation, item failure, or fatal NVIDIA setup reports the retained
validated clean fallback and keeps it recoverable. FrameMend never overwrites a
source or existing output.

Without `--output` or `--output-dir`, the CLI creates:

```text
user_data\cli_outputs\b_<timestamp>_<id>\
```

Each completed output is printed as soon as it validates. A later item failure
does not remove earlier outputs. Generated output paths are fitted to a
220-UTF-16-unit Windows budget; source files are never renamed or modified.

When you choose `--output-dir` or `--output`, media is still written directly
where requested, while each batch gets an isolated recovery record at
`.fm-b\<batch-id>.json`. This prevents a later run
that reuses the same destination from overwriting an earlier recovery record.
Legacy `processed_*\batch_state.json` and
`.framemend-batches\<batch-id>\batch_state.json` records remain readable in
place.

## Recovery

List recoverable CLI batches:

```powershell
.\framemend-cli.bat recover
```

To search a destination supplied through `--output-dir`, name that root:

```powershell
.\framemend-cli.bat recover --root D:\FrameMend-Outputs
```

Resume one manifest manually:

```powershell
.\framemend-cli.bat recover `
  D:\FrameMend-Outputs\.fm-b\20260803_120000_ab12cd.json
```

Dismiss it without deleting inputs or outputs:

```powershell
.\framemend-cli.bat recover `
  D:\FrameMend-Outputs\.fm-b\20260803_120000_ab12cd.json `
  --dismiss
```

Recovery restores the exact saved settings, strongly revalidates completed
files, and retries only pending, interrupted, or invalidated stages.

## Diagnostics and model preparation

Inspect Python, FFmpeg, the NVIDIA driver, and installed PyTorch metadata
without initializing CUDA or loading a model:

```powershell
.\framemend-cli.bat doctor
```

Inspect optional model packs:

```powershell
.\framemend-cli.bat models status
.\framemend-cli.bat models status propainter diffueraser
```

Install ProPainter:

```powershell
.\framemend-cli.bat models install propainter `
  --accept-noncommercial-terms
```

Install DiffuEraser:

```powershell
.\framemend-cli.bat models install diffueraser `
  --accept-noncommercial-terms `
  --accept-unresolved-licenses
```

## Web UI from the CLI

The CLI-oriented command prints the local address and does not open a browser
unless requested:

```powershell
.\framemend-cli.bat web
.\framemend-cli.bat web --open-browser
```

`run.bat` remains the browser-oriented portable launcher.

## Exit codes

| Code | Meaning |
| ---: | --- |
| `0` | Every requested item completed |
| `1` | One or more items failed; earlier validated outputs were retained |
| `2` | Usage, setup, terms, model, or preflight failure |
| `130` | User cancellation |
