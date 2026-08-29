# FrameMend Portable Windows CUDA v0.1.0 technical license audit

Audit date: **2026-08-29**

This stable-release audit carries forward the complete RC.14 component
inventory without adding a dependency, model, runtime, or redistribution
path. It is a technical provenance, notice, gating, and archive-boundary
audit. It is not legal advice, does not determine fair use, and does not grant
rights that an upstream author or rights holder has not granted.

## Release decision

| Deliverable | Classification | Decision |
|---|---|---|
| Lean starter ZIP | `PASS_WITH_UNRESOLVED_WARNINGS` | Eligible to publish with the notices, manifest, terms gates, and exclusions below |
| FullOffline package | `FAIL_CLOSED_DO_NOT_PUBLISH` | Developer-local staging only; the builder must refuse to create a public archive |
| Downloaded model/runtime packs | `USER_INITIATED_GATED_INSTALL` | Not included in the starter; exact artifacts are downloaded only after applicable acceptance and verification |

Free-of-charge distribution does not waive license conditions, convert
non-commercial terms into unrestricted terms, satisfy copyleft obligations by
itself, or resolve unknown model-weight rights.

## Inventory result

The machine-readable inventory contains **20 components: 9 verified and 11
unverified**. Here, `verified` means the technical record has a pinned source,
license expression/text where applicable, artifact identity, redistribution
classification, and visible acceptance requirement. It is not a legal opinion.

| Component | Audit status | Recorded license | Release treatment |
|---|---|---|---|
| SoraWatermarkCleaner upstream source | verified | Apache-2.0 | Source retained with unchanged root license, attribution, provenance, and citation |
| E2FGVI-HQ source/checkpoint | **unverified** | CC-BY-NC-4.0 plus nested Clear BSD, MIT, and composite BSD notices; FuseFormer `NOASSERTION` | Non-commercial and unresolved gates; shipped source contains unresolved FuseFormer-derived provenance |
| ProPainter source/weights | **unverified** | S-Lab 1.0 non-commercial, RAFT BSD-3-Clause, flow visualization MIT | Non-commercial and unresolved gates; exact modified vendored-source mapping incomplete; downloaded pack, not in starter |
| DiffuEraser source/primary weights | **unverified** | Apache-2.0 upstream source | Model-repository revision was previously conflated with source revision; vendored code only partially matches compared upstream source |
| ComfyUI_DiffuEraser adapter allowlist | verified | MIT wrapper | Exact adapter archive/root license pinned; nested source terms and unresolved provenance are separate entries |
| Stable Diffusion 1.5 components | verified | CreativeML OpenRAIL-M | Subject to use-based terms; downloaded, not in starter |
| Stable Diffusion VAE ft-MSE | verified | MIT | Downloaded, not in starter |
| LaMa inference source | verified | Apache-2.0 | Source license does not establish checkpoint rights |
| BtbN FFmpeg build | verified | GPL-3.0-or-later | Local bootstrap only; absent from starter |
| NVIDIA VFX | verified | NVIDIA proprietary terms | Explicit NVIDIA gate; absent from starter |
| CPython embeddable runtime | verified | PSF-2.0 | Local bootstrap only; absent from starter |
| pip bootstrap wheel | verified | MIT | Local bootstrap only; absent from starter |
| PCM SD1.5 LoRA weight | **unverified** | `NOASSERTION` | No license declaration found; unresolved gate; absent from starter |
| Big-LaMa checkpoint | **unverified** | `NOASSERTION` | Current host lacks checkpoint-specific terms; unresolved gate; absent from starter |
| OpenMMLab SPyNet source/checkpoint | **unverified** | Apache-2.0 source | Historical revision/checkpoint license scope not independently established; unresolved gate |
| Sora detector weight | **unverified** | `NOASSERTION` | Training provenance and weight-specific terms unpublished; unresolved gate; absent from starter |
| Ultralytics runtime | **unverified** | AGPL-3.0-only | Copyleft/service posture not established; unresolved gate; local bootstrap only |
| ultralytics-thop | **unverified** | AGPL-3.0-only | Copyleft posture not established; unresolved gate; local bootstrap only |
| Portable Python dependency lock | **unverified** | `NOASSERTION` aggregate | 91 hash-pinned distributions; legally reviewed redistributable runtime SBOM incomplete |
| Microsoft app-local runtime | **unverified** | Microsoft redistributable terms | Public redistribution from the wheel-extraction path not established |

The exact component records, versions/revisions, URLs, artifact sizes,
SHA-256 values, license-file hashes, warnings, and acceptance keys are in
[`THIRD_PARTY_COMPONENTS.json`](../../THIRD_PARTY_COMPONENTS.json). Unknown
entries are intentionally visible rather than silently assigned a license.

## Source and attribution checks

- The original Apache-2.0 root `LICENSE` remains byte-pinned in the component
  manifest.
- linkedlist771, the original repository, the original citation, fork status,
  and non-endorsement statements remain in public documentation.
- E2FGVI-derived active source files retain their CC-BY-NC-4.0 SPDX and
  adaptation headers. The nested T2T-ViT, Focal Transformer,
  CycleGAN/pix2pix, and optical-flow license texts are bundled; FuseFormer has
  no license at the compared revision and remains unresolved.
- Complete bundled texts are retained for Apache-2.0, E2FGVI CC BY-NC 4.0,
  T2T-ViT Clear BSD, Focal Transformer MIT, CycleGAN/pix2pix composite BSD,
  ProPainter S-Lab 1.0, RAFT BSD-3-Clause, optical-flow visualization MIT,
  Stable Diffusion OpenRAIL-M, the VAE MIT license, ComfyUI_DiffuEraser MIT,
  Ultralytics AGPL-3.0, and FFmpeg GPL-3.0.

## Starter archive boundary

The release builder must include this report, `LICENSE_SCOPE.md`, the unchanged
root license, third-party notices, component manifest, asset provenance, and
complete bundled license texts. Archive audit must verify the starter excludes:

- all model weights and optional model-pack runtime/source extractions;
- `python`, FFmpeg executables/DLLs, NVIDIA packages/models, and Microsoft
  app-local runtime binaries;
- `user_data`, caches, logs, pending/recovery state, and user media;
- developer-local FullOffline payloads and updater transaction remnants.

The deterministic archive, checksum sidecar, clean source commit, and public
re-download hash are release evidence. They do not change the unresolved
component classifications.

## Terms and fail-closed controls

Web, CLI, and Python processing paths must enforce the same applicable gates:

- `noncommercial` for E2FGVI-HQ and ProPainter-based processing;
- `nvidia-terms` for NVIDIA VFX;
- `unresolved-license` for components whose rights are not established.

The FullOffline build mode remains developer-local, is marked ineligible for
release, and must not generate a publishable archive. Any future change that
adds runtime/model binaries to a public asset requires a fresh component-level
review, corresponding-source analysis where applicable, regenerated hashes,
and an updated audit classification.

## Residual risk

The eleven unverified entries are unresolved, not approved. In particular,
E2FGVI's FuseFormer-derived source provenance, the modified vendored
ProPainter/RAFT and DiffuEraser source mapping, AGPL runtime posture,
detector-weight rights, PCM and Big-LaMa checkpoint rights, historical SPyNet
checkpoint scope, complete redistributable Python runtime SBOM, and Microsoft
runtime redistribution path remain open. Notices and acknowledgment make
those facts visible but do not cure them.
