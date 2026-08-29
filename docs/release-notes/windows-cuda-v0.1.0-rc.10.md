# FrameMend Portable Windows CUDA v0.1.0-rc.10

FrameMend Portable is an independent Windows-portable **Sora watermark
remover** fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. It adds a shared Web UI and CLI batch pipeline plus optional
NVIDIA RTX Denoise, Deblur, and Video Super Resolution stages.

FrameMend is not affiliated with or endorsed by linkedlist771, OpenAI, or
NVIDIA.

## Download

RC.10 supersedes RC.9 without moving or replacing its published tag. Download
both attached files:

- `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.10.zip`
- `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.10.zip.sha256`

Verify the ZIP against the adjacent SHA-256 file. GitHub's automatically
generated **Source code** archives are not the portable application.

Fully extract the starter beneath a short drive-root path such as
`C:\FrameMend-Portable-Windows-CUDA-v0.1.0-rc.10\`, then run `run.bat`.

## Corrective fix

RC.9 could incorrectly report a ProPainter/DiffuEraser runtime as stale on the
second launch. Its extraction validator knew only the pristine source bytes,
while FrameMend's audited FP16 loader transformation intentionally changed one
allowlisted file after extraction.

RC.10 binds runtime reuse to the size- and SHA-256-pinned source ZIP and
accepts only:

- the pristine allowlisted loader;
- FrameMend's exact canonical LF overlay; or
- RC.9's exact legacy Windows CRLF overlay with the matching marker.

Altered archives, forged extraction manifests, partial overlays, missing
markers, and arbitrary source changes remain rejected.

The focused regression matrix covers repeated reuse in one process and a fresh
process, the legacy Windows overlay, source tampering, forged manifests,
altered archives, and missing markers. The complete automated suite passed
with 281 tests plus 163 subtests.

## FrameMend workflow retained

- Four watermark cleaners: LaMa, E2FGVI-HQ, ProPainter, and DiffuEraser.
- Multiple inputs with collision-safe individual outputs.
- Shared Web UI, CLI, and Python batch pipeline.
- Independent NVIDIA Denoise and Deblur controls.
- Optional NVIDIA Video Super Resolution with automatic H.264/HEVC selection.
- Cleanup-only, upscale-only, watermark-only, and sequential combined flows.
- Native `*_clean` master retention when watermark removal is enabled.
- Atomic interrupted-batch manifests and manual recovery.
- Five selectable Web UI languages and six maintained README languages.

The bounded RTX 5070 Ti processing gate remains the RC.9 validation baseline.
Combined cleanup can soften texture or introduce halos and ringing, so all
NVIDIA stages remain opt-in.

## Recovery validation boundary

RC.9's genuine live CUDA recovery gate resumed one item. Its two-input recovery
coverage used a mocked cleaner. An earlier RC.8 hardware gate resumed a
three-item batch, but RC.10 does not present that earlier result as a new live
multi-item recovery run.

## Licensing and distribution warning

This release includes a technical compliance audit, not legal advice, and is
not represented as fully license-cleared. Detector-weight, PCM-weight,
Big-LaMa checkpoint, and SPyNet checkpoint-scope questions remain unresolved;
Ultralytics is temporarily present under AGPL-3.0. Acknowledging an unresolved
entry does not create permission or grant a license.

The public asset remains a lean starter. It excludes the private Python
runtime, FFmpeg binary, models, NVIDIA wheel and DLLs, `user_data`, and
PyNvVideoCodec. The FullOffline package remains developer-local and is not a
public release asset.

## Credits

- Original project: linkedlist771's
  [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
- FrameMend Portable development and release engineering: Andrei Pemberton,
  with AI collaborator Coda Lilitari (credited by name; no GitHub account)
