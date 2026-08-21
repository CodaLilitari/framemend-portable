# FrameMend Portable Windows CUDA v0.1.0-rc.13

FrameMend Portable is an independent Windows-portable **Sora watermark
remover** fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. It adds a shared Web UI and CLI batch pipeline plus optional
NVIDIA RTX Denoise, Deblur, and Video Super Resolution stages.

FrameMend is not affiliated with or endorsed by linkedlist771, OpenAI, or
NVIDIA.

## Candidate status and intended release identity

This document describes the locally validated RC.13 source candidate dated
2026-08-20. It does **not** claim that the tag or assets have been published.
Publication remains conditional on a clean exact-commit build, archive audit,
checksum verification, public re-download, immutable GitHub release state, and
maintainer approval.

The intended release identity is:

- tag: `windows-cuda-v0.1.0-rc.13`
- lean starter: `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.13.zip`
- checksum: `FrameMend-Portable-Windows-CUDA-v0.1.0-rc.13.zip.sha256`

If this candidate is published, use only those two named assets from the
[FrameMend Portable releases page](https://github.com/andreipemberton/framemend-portable/releases).
GitHub's automatically generated **Source code** archives are not the portable
application.

The documentation URLs below are deliberately pinned to the intended RC.13
tag. They become authoritative only if that exact tag is published:

- [README](https://github.com/andreipemberton/framemend-portable/blob/windows-cuda-v0.1.0-rc.13/README.md)
- [Windows user guide](https://github.com/andreipemberton/framemend-portable/blob/windows-cuda-v0.1.0-rc.13/docs/windows-user-guide.md)
- [Windows quick start](https://github.com/andreipemberton/framemend-portable/blob/windows-cuda-v0.1.0-rc.13/docs/windows-quick-start.md)
- [CLI reference](https://github.com/andreipemberton/framemend-portable/blob/windows-cuda-v0.1.0-rc.13/docs/cli-reference.md)
- [Developer guide](https://github.com/andreipemberton/framemend-portable/blob/windows-cuda-v0.1.0-rc.13/docs/developer-guide.md)

## Secure private-runtime refresh

RC.13 advances the hash-locked portable runtime as one coordinated update:

- official CPython 3.13.15 Windows AMD64 embeddable archive;
- pip 26.2.1;
- PyTorch 2.13.0+cu130 and TorchVision 0.28.0+cu130 from the official CUDA
  13.0 wheel index, retaining native RTX 50-series `sm_120` code;
- Gradio 6.25.0, FastAPI 0.141.1, Starlette 1.6.0, Pillow 12.3.0, and Requests
  2.34.2;
- retained tested Diffusers 0.39.0, Transformers 5.14.1, and NVIDIA VFX
  0.1.0.1 integrations; and
- pinned FFmpeg stable build `n8.1.2-34-g9b6c8969e0-20260731` from retained
  month-end release `autobuild-2026-07-31-14-10`.

The generated Windows AMD64/CPython 3.13.15 portable dependency lock contains
91 distributions and exactly matches the corresponding `uv.lock` export after
PEP 508 marker evaluation. `requirements-portable-windows.txt` is 135,799
bytes with SHA-256
`a7a3e1ea3447433a1f955acda0b03c9276e869fa8f7e5ae55fcfd7790fa4c09a`.
The official `python-3.13.15-embed-amd64.zip` is 11,009,825 bytes with
SHA-256
`d1f04d990aee1253d8569e8e5104e30fa9f5fa830899f14843448872d936a2cf`.

The exact 91-package lock produced no known-vulnerability finding in the
candidate `pip-audit`. PyTorch and TorchVision use local CUDA build suffixes,
which `pip-audit` skipped; their pinned official wheel identities were checked
separately. This result is a bounded dependency scan, not a guarantee that no
security defect exists.

## Transactional runtime, path, and upload-cache behavior

Runtime schema 9 binds the exact Python, pip, dependency-lock, PyTorch,
TorchVision, CUDA-index, FFmpeg, embedded-path, and app-local runtime identities.
A stale private runtime is rebuilt beside the active runtime and validated
before promotion; it is not modified in place.

The staging directory is `.fm-py`, and `.fmold` is the fixed immediate rollback
directory. FrameMend retains at most one preceding committed Python runtime
generation. If promotion is interrupted before the new atomic runtime marker
is committed, the next launch can restore the validated `.fmold` generation.
The updater and archive audits protect both names and reject unbounded legacy
rollback creation.

The complete pinned Torch inventory was measured against classic Windows path
limits. Setup now rejects portable roots longer than 52 characters before it
creates caches or downloads files, and directs the user to move the complete
folder beneath a drive root. FrameMend does not enable the Windows long-path
policy or create a `SUBST` drive.

During a verified private-runtime rebuild, FrameMend preserves a valid existing
Gradio upload-cache hash seed. That narrow compatibility step lets interrupted
batches continue to authenticate compatible content-addressed uploads after
the Gradio 6 migration. A missing, malformed, linked, or otherwise unsafe seed
is not adopted. Source path, size, digest, settings, and completed-output
validation remain mandatory; this change does not weaken recovery checks.

Pip-generated Windows console launchers are rebound from the equal-length
staging interpreter path to the final `python` path before promotion. The
repair accepts only the exact expected nonlinked launcher structure, rejects
duplicates or remaining staging bytes, leaves native executables untouched,
and smoke-tests `gradio.exe --help` before committing the runtime marker.

## Bounded candidate evidence

The final local source suite completed with **403 passed, 1 skipped, and 415
subtests**. The skip is retained and reported rather than hidden. Candidate
checks also covered UTF-8 documentation, local links, component-manifest
integrity, fork provenance, version consistency, portable allowlists, runtime
contracts, archive exclusions, and updater safety.

Fresh runtime preflight on the validation machine reported:

- Windows private CPython 3.13.15;
- PyTorch 2.13.0+cu130 and TorchVision 0.28.0+cu130;
- CUDA 13.0, NVIDIA driver 610.62;
- NVIDIA GeForce RTX 5070 Ti, compute capability 12.0, native `sm_120` code.

Short, locally generated synthetic probes passed for YOLO, LaMa at 256×256,
E2FGVI-HQ at 4 frames/128 pixels, ProPainter at 2 frames/128 pixels, and
DiffuEraser at its upstream-valid 22-frame/264-pixel shape. A 128-pixel
DiffuEraser probe was correctly rejected by the upstream `>256` input
precondition rather than being counted as a backend failure. Real H.264 and
HEVC NVENC encode probes also passed.

The isolated NVIDIA VFX 0.1.0.1 worker ran Denoise Low → Deblur Low → Standard
High UHD on a two-frame 960×540 synthetic input and produced a 3840×2160
output with one encode while preserving the probe's audio and metadata. VRAM
returned to the measured baseline after teardown, and no worker process
remained.

A manual two-item cancel/recover rehearsal preserved the first validated
output and processed only the pending second item after resume. It did not
overwrite the completed item. This is direct evidence for the tested recovery
case, not a promise that every interruption or storage failure is recoverable.

These are bounded synthetic, transport, teardown, and recovery checks on one
RTX 5070 Ti system. They do not establish broad real-video visual quality,
universal GPU compatibility, long-duration stability, or freedom from texture
loss, halos, ringing, tearing, or other model artifacts. RC.9's separate
real-workflow validation remains historical context rather than a substitute
for broader RC.13 visual testing.

## Updating from an earlier portable release

RC.12 was the first updater-enabled FrameMend Portable prerelease. RC.11 and
earlier cannot add the updater to an existing folder, so those users must first
install an updater-aware release manually. An eligible RC.12 installation may
offer a published RC.13 at Web startup only after the immutable release,
canonical asset, digest, managed-file inventory, and `launcher.dat` commit
marker all agree. The prompt defaults to **No**, and normal CLI commands never
prompt for or implicitly install an update.

Do not extract RC.13 over a running older installation. For a manual candidate
test, stop FrameMend and fully extract it to a new short path such as
`C:\FrameMend-Portable-Windows-CUDA-v0.1.0-rc.13\`. Preserve the prior folder
until a representative local workflow succeeds. Original videos and existing
outputs must not be overwritten.

## License and distribution boundary

This is a technical compliance audit, not legal advice. Detector-weight and
PCM-weight rights remain unresolved. E2FGVI-HQ and ProPainter retain
non-commercial terms; Stable Diffusion components, NVIDIA VFX, FFmpeg,
Microsoft runtime files, and every other component retain their own terms.
Acknowledging a warning records review but does not create permission or cure
an unresolved license.

If RC.13 is published, its public boundary is the lean starter ZIP and adjacent
SHA-256 file only. NVIDIA wheels, DLLs, models, `user_data`, and private runtime
payloads remain excluded and are prepared only after their applicable gates.
FullOffline remains developer-local tooling: release scripts and CI must not
upload it until the documented corresponding-source, SBOM, redistribution, and
model-rights questions are resolved. RC.13 is not represented as fully
license-cleared.

Review the tag-pinned
[third-party notices](https://github.com/andreipemberton/framemend-portable/blob/windows-cuda-v0.1.0-rc.13/THIRD_PARTY_NOTICES.md)
and
[machine-readable component manifest](https://github.com/andreipemberton/framemend-portable/blob/windows-cuda-v0.1.0-rc.13/THIRD_PARTY_COMPONENTS.json)
before use, redistribution, or commercial deployment.
