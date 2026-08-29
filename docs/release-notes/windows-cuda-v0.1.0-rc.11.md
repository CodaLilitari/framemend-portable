# FrameMend Portable Windows CUDA v0.1.0-rc.11

FrameMend Portable is an independent Windows-portable **Sora watermark
remover** fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. It adds a shared Web UI and CLI batch pipeline plus optional
NVIDIA RTX Denoise, Deblur, and Video Super Resolution stages.

FrameMend is not affiliated with or endorsed by linkedlist771, OpenAI, or
NVIDIA.

## Release status and download target

RC.11 is a recovery hotfix candidate. Do not describe it as published or as
having completed the full release or GPU validation gates until those checks
finish against the exact clean tagged commit.

The intended release tag and public files are:

- `windows-cuda-v0.1.0-rc.11`
- `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.11.zip`
- `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.11.zip.sha256`

Once published, download and verify both attached files. GitHub's automatically
generated **Source code** archives are not the portable application. Fully
extract the starter beneath a short drive-root path such as
`C:\FrameMend-Portable-Windows-CUDA-v0.1.0-rc.11\`, then run `run.bat`.

## Recovery hotfix

RC.9 and RC.10 could reject an otherwise unchanged Gradio upload after only
its filesystem modification timestamp changed. Large resumes could then appear
idle because the remaining sources were rejected before model work, failure
details were not surfaced promptly, and the Web UI tried to republish every
previously completed output.

RC.11 addresses that failure without weakening source identity checks:

- New recovery manifests store a neutral SHA-256 digest for every source.
  Timestamp-only drift is accepted only after the current bytes match that
  persisted digest. Path or size changes are still rejected.
- Legacy RC.9/RC.10 Web manifests receive a narrow Gradio-cache compatibility
  path. FrameMend requires a file directly beneath the configured Gradio cache,
  validates the persisted seeded Gradio content digest encoded in that cache
  directory, and then upgrades the item to the neutral SHA-256 identity. It
  does not trust timestamps or relax validation for arbitrary legacy paths.
- Recovery now reports that manifest validation finished and surfaces bounded,
  actionable failure details instead of leaving the Web UI apparently idle.
- Resume and Dismiss controls are disabled during an active recovery, backed
  by a server-side single-flight lock that rejects a duplicate Resume request.
- A Web recovery streams only outputs newly completed during that attempt. It
  no longer republishes and rehashes every previously validated output.
- Multi-item regression coverage exercises accepted timestamp-only rewrites,
  changed-content rejection, new-output-only publication, and duplicate-resume
  protection.

These protections retain completed outputs and retry only unfinished work. A
legacy source that cannot prove its Gradio cache identity remains rejected.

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
RC.11 does not claim a new completed GPU or full release validation yet.
Combined cleanup can soften texture or introduce halos and ringing, so all
NVIDIA stages remain opt-in.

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
