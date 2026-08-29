# FrameMend Portable Windows CUDA v0.1.0-rc.9

FrameMend Portable is an independent Windows-portable **Sora watermark
remover** fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. RC.9 establishes the FrameMend code identity, adds a
supported CLI over the same batch pipeline as the Web UI, and adds optional
NVIDIA Denoise, Deblur, and Video Super Resolution stages for GeForce RTX
systems.

FrameMend is not affiliated with or endorsed by linkedlist771, OpenAI, or
NVIDIA.

## Download

The only public binary assets for this prerelease are:

- `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.9.zip`
- `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.9.zip.sha256`

Download both attached files and verify the ZIP against the adjacent SHA-256
file. Do not use GitHub's automatically generated **Source code** archives as
the portable application.

Fully extract the starter ZIP beneath a short local drive-root path, such as
`C:\FrameMend-Portable-Windows-CUDA-v0.1.0-rc.9\`, then run `run.bat`. The
starter prepares its private Python, PyTorch CUDA, and FFmpeg runtime on first
launch. Models and the NVIDIA VFX runtime are downloaded only when first
needed and only after their applicable terms gates are accepted.

See the [visual Windows quick start](../windows-quick-start.md),
[complete portable guide](../../one-click-portable.md), and
[CLI reference](../cli-reference.md).

## What changed

- The active Python namespace is now `framemend`. The documented Python entry
  point is `framemend.core.FrameMend`.
- The namespace migration is an intentional clean break: there is no `sorawm`
  import shim, `SoraWM` alias, or `SORAWM_*` environment-variable fallback.
- Gradio and the new CLI are adapters over one UI-neutral
  `framemend.pipeline` implementation for ordering, output naming, recovery,
  cancellation, diagnostics, and failure continuation.
- Supported commands include `framemend process`, `recover`, `doctor`,
  `models status|install`, `licenses`, and `web`, plus
  `python -m framemend` and portable `framemend-cli.bat`.
- `framemend web` prints the local URL and does not open a browser unless
  `--open-browser` is supplied. The existing `run.bat` remains the
  browser-oriented launcher.
- Files and non-recursive directories can be processed together. `--recursive`
  enables directory recursion; inputs are deduplicated and sorted
  deterministically.
- Atomic schema-2 batch manifests support manual interrupted-batch recovery.
  Existing schema-1 recovery records are migrated in place without deleting
  validated outputs.
- Completed videos remain individually available as they finish. Existing
  files and source files are never overwritten.

## NVIDIA cleanup and upscaling

Denoise and Deblur are independent, same-resolution options. Upscaling is a
separate option. When all are selected, each frame follows:

```text
decode → Denoise → Deblur → Upscale → one final encode
```

Denoise-before-Deblur is a FrameMend engineering inference, not an ordering
prescribed by NVIDIA. The Web UI warns that selecting both cleanup effects can
overprocess a source or introduce texture loss, halos, or ringing.

Defaults remain conservative:

- watermark removal: On;
- Denoise, Deblur, and Upscale: Off;
- enabled cleanup strength: Low;
- upscale target: UHD;
- upscale model: Standard High; and
- codec: Auto.

Cleanup-only remains at source resolution. When watermark removal is enabled,
the native `*_clean` master is always retained and NVIDIA processing creates a
separate derivative. A cleanup-plus-upscale chain does not create a hidden
encoded cleanup intermediate.

## Validation status

The bounded RTX 5070 Ti gate passed on the documented test machine, including:

- three consecutive Denoise Low → Deblur Low → Standard High UHD runs;
- Denoise-only, Deblur-only, combined cleanup-only, and upscale-only paths;
- one Auto-codec output above 4096 using HEVC with `hvc1` tagging;
- a three-video chained batch, cancellation, and manual recovery;
- matching checked frame counts, CFR, durations, audio timing, signaling, and
  metadata; and
- worker exit and VRAM return without an observed OOM or driver reset.

This is not a universal hardware, driver, source-quality, stability, or
compatibility guarantee. The deliberately difficult synthetic pattern showed
visible smoothing and mild halo/ringing after the full three-effect chain, so
combined cleanup remains an advanced opt-in feature. Read the
[bounded RTX 5070 Ti validation report](../validation/rc9-rtx-5070-ti.md) for
the exact scope and limitations.

## Licensing and distribution warning

This release includes a technical compliance audit, not legal advice. It is
not represented as fully license-cleared. In particular:

- detector-weight and PCM-weight rights remain unresolved;
- the Big-LaMa checkpoint and SPyNet checkpoint scope remain unresolved;
- Ultralytics is temporarily present under AGPL-3.0 with its full license and
  source location, but that does not resolve detector-weight rights;
- acknowledgment does not create permission or grant a license; and
- the preassembled FullOffline runtime remains developer-local and is not a
  public release asset.

Review `THIRD_PARTY_NOTICES.md` and `THIRD_PARTY_COMPONENTS.json` inside the
starter ZIP before using optional components. The Web UI, CLI, and Python batch
API enforce the applicable noncommercial, NVIDIA, and unresolved-license
acknowledgments; no CLI acceptance is implicit.

The lean starter excludes the private Python runtime, FFmpeg binary, models,
NVIDIA wheel and DLLs, `user_data`, and PyNvVideoCodec. It preserves the
untouched upstream Apache-2.0 license, linkedlist771 attribution, upstream
citation, independent-fork disclaimer, and FrameMend modification notices.

## Credits

- Original project: linkedlist771's
  [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
- FrameMend Portable development and release engineering: Andrei Pemberton,
  with AI collaborator Coda Lilitari (credited by name; no GitHub account)
