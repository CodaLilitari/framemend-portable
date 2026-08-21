# FrameMend Portable third-party notices

FrameMend Portable is an independent Windows portable fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. Its main source is distributed under Apache-2.0. FrameMend
Portable is not affiliated with or endorsed by linkedlist771, OpenAI, or
NVIDIA.

The portable bootstrap downloads independent runtime components that retain
their own licenses. This notice is a convenience summary, not legal advice or
a replacement for the corresponding license texts.

Any release archive that contains third-party source or model files must also
carry the corresponding complete license texts. The links below identify the
upstream terms; a notice or SPDX identifier alone is not a substitute where a
license requires its text to accompany redistribution.

The public portable asset is the lean starter ZIP. It carries the applicable
complete texts under `licenses/`; the complete Apache License 2.0 text is also
present as the root `LICENSE`. A machine-readable technical inventory is
included as [`THIRD_PARTY_COMPONENTS.json`](THIRD_PARTY_COMPONENTS.json), and
retained documentation assets are recorded in
[`ASSET_PROVENANCE.json`](ASSET_PROVENANCE.json). When an optional model pack
is installed, its verification marker also tracks copies placed in that pack's
own `licenses/` directory.

Several entries below are deliberately marked **unresolved**. A warning or
acknowledgment makes that uncertainty visible; it does not create a license or
grant permission. The release must not be described as legally cleared.

## Original SoraWatermarkCleaner

- Project: [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
- Original author: linkedlist771
- License: Apache License 2.0
- Independent fork: [andreipemberton/framemend-portable](https://github.com/andreipemberton/framemend-portable)

This fork preserves the original attribution and license. Its portable Windows
runtime, RTX 50-series CUDA optimization, batch processing, four-engine
integration, advanced scene/track-safe temporal cleanup, verified on-demand
packs, sequential NVIDIA VFX cleanup/upscaling, NVENC, and interrupted-batch
recovery enhancements are credited to Andrei Pemberton and AI collaborator
Lilitari. The FrameMend fork repository and releases are maintained and
published by Andrei; Lilitari is credited by name and is not a GitHub account.

## E2FGVI-HQ

The optional `e2fgvi_hq` temporal cleaner contains an inference adaptation of
the E2FGVI-HQ architecture:

- Project: [MCG-NKU/E2FGVI](https://github.com/MCG-NKU/E2FGVI)
- Paper: *Towards An End-to-End Framework for Flow-Guided Video Inpainting*
  (CVPR 2022)
- Authors: Zhen Li, Cheng-Ze Lu, Jianhua Qin, Chun-Le Guo, and Ming-Ming Cheng
- License: [Creative Commons Attribution-NonCommercial 4.0 International](https://creativecommons.org/licenses/by-nc/4.0/)
- Complete license text:
  [`licenses/E2FGVI-CC-BY-NC-4.0.md`](licenses/E2FGVI-CC-BY-NC-4.0.md)
- Pinned upstream license:
  [MCG-NKU/E2FGVI `LICENSE` at commit `709cbe3`](https://github.com/MCG-NKU/E2FGVI/blob/709cbe319edc21b8a365a28e14cba595a93d62cf/LICENSE)

The E2FGVI-HQ checkpoint is treated as subject to the upstream non-commercial
license. Commercial use requires separate permission from the relevant rights
holders. This fork removes the obsolete MMCV runtime dependency, uses
TorchVision's deformable-convolution operator, and adds bounded temporal
windows and stable watermark-region crops; those adaptations do not change the
upstream license.

## ProPainter

The optional ProPainter cleaner uses the upstream architecture and three
on-demand weight files:

- Project: [sczhou/ProPainter](https://github.com/sczhou/ProPainter)
- Paper: *ProPainter: Improving Propagation and Transformer for Video
  Inpainting* (ICCV 2023)
- License:
  [S-Lab License 1.0](https://github.com/sczhou/ProPainter/blob/main/LICENSE),
  non-commercial
- Complete license text:
  [`licenses/ProPainter-S-Lab-1.0.txt`](licenses/ProPainter-S-Lab-1.0.txt)
- Optional download: approximately 0.19 GiB, including the pinned portable
  adapter source

ProPainter code and weights may be used only for non-commercial purposes under
the upstream terms unless the authors grant separate permission. The installer
requires explicit non-commercial acceptance before downloading this pack.

## DiffuEraser and diffusion components

The experimental DiffuEraser path uses a pinned adapter source and
content-addressed model artifacts:

- Project: [lixiaowen-xw/DiffuEraser](https://github.com/lixiaowen-xw/DiffuEraser)
- DiffuEraser code and primary weights:
  [Apache-2.0 at pinned revision `ad510dc`](https://github.com/lixiaowen-xw/DiffuEraser/blob/ad510dca07fa8e155d4bd8d002085bb8ec8f60e5/LICENSE);
  complete Apache-2.0 text is the root [`LICENSE`](LICENSE)
- Portable adapter source:
  [smthemex/ComfyUI_DiffuEraser](https://github.com/smthemex/ComfyUI_DiffuEraser),
  pinned at commit `c8461876ad092206ccb1f951bb2ef5820ad7028f`;
  [MIT](https://github.com/smthemex/ComfyUI_DiffuEraser/blob/c8461876ad092206ccb1f951bb2ef5820ad7028f/LICENSE)
- Stable Diffusion 1.5 components:
  [CreativeML Open RAIL-M](https://github.com/CompVis/stable-diffusion/blob/main/LICENSE);
  complete text:
  [`licenses/Stable-Diffusion-CreativeML-OpenRAIL-M.txt`](licenses/Stable-Diffusion-CreativeML-OpenRAIL-M.txt)
- Stable Diffusion VAE:
  [MIT](https://huggingface.co/stabilityai/sd-vae-ft-mse);
  complete text:
  [`licenses/SD-VAE-ft-MSE-MIT.txt`](licenses/SD-VAE-ft-MSE-MIT.txt)
- PCM SD1.5 two-step LoRA weight:
  **unresolved**. The exact pinned
  [`wangfuyun/PCM_Weights` revision](https://huggingface.co/wangfuyun/PCM_Weights/tree/39560fead4ce00f94db3cb8e93dd8fba90ec0be6)
  publishes no license declaration. The Apache-2.0 license of the separate
  Phased-Consistency-Model source repository must not be represented as the
  license of this downloaded weight.
- Additional DiffuEraser download: approximately 8.86 GiB; approximately
  9.05 GiB total with its required ProPainter pack

DiffuEraser uses ProPainter as its temporal prior, so the ProPainter
non-commercial restriction applies to the combined path. Model files are
omitted from the starter ZIP, downloaded only after explicit non-commercial
acceptance **and** acknowledgment of the unresolved PCM-weight entry, and
verified by exact size and SHA-256. The acknowledgment is not a permission
grant. FrameMend extracts an exact inference-file allowlist from the verified
adapter archive rather than installing its ComfyUI nodes, examples, demos,
training files, or media.

## NVIDIA Video Effects cleanup and Video Super Resolution

The optional processing path uses same-resolution Denoise/Deblur and Video
Super Resolution effects from the proprietary `nvidia-vfx` package:

- Package: [`nvidia-vfx` 0.1.0.1](https://pypi.org/project/nvidia-vfx/)
- API:
  [NVIDIA VFX Python API](https://docs.nvidia.com/maxine/vfx-python/latest/api.html)
- Filter:
  [Video Super Resolution](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
- License:
  [NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/)
- Additional terms:
  [AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/)
  and
  [NVIDIA Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)
- Pinned wheel download: approximately 468 MiB; installed size approximately
  793 MiB

NVIDIA VFX is **not** Apache-2.0 and is not covered by this repository's
license. It is separate proprietary software subject to NVIDIA's terms. The app
requires explicit, non-default acceptance of the current NVIDIA terms before
the first download or use and records the accepted package and terms versions
under `user_data`. A changed package or terms version requires acceptance
again.

The lean starter ZIP does not redistribute the NVIDIA wheel, DLLs, or models.
A user-initiated first-use installer downloads the pinned official wheel into
`user_data`, verifies its exact size and SHA-256, and preserves the package's
embedded `.dist-info/licenses` files. FullOffline is a developer-local staging
mode and cannot create a release archive. Distributors must not add NVIDIA
artifacts to a release without independently satisfying NVIDIA's
redistribution requirements.

Cleanup and upscaling are independent, optional controls. NVIDIA cleanup is
same-resolution and executes before optional upscaling. When both are selected,
the worker performs one final lossy encode and does not save a cleanup-only
intermediate. When watermark removal is enabled, the native `*_clean` master
is always published and retained before NVIDIA processing; NVIDIA derivatives
never replace it.

| Processing | Output |
| --- | --- |
| Direct cleanup | `*_denoised` / `*_deblurred` |
| Direct upscale | `*_upscaled` |
| Direct cleanup + upscale | `*_denoised_upscaled` / `*_deblurred_upscaled` |
| Watermark + cleanup | `*_clean_denoised` / `*_clean_deblurred` |
| Watermark + upscale | `*_clean_upscaled` |
| All three | `*_clean_denoised_upscaled` / `*_clean_deblurred_upscaled` |

These derivatives remain lossy H.264 or HEVC even when their container is MKV.
Auto codec selection uses H.264 when both dimensions are at most 4096 and HEVC
when either dimension exceeds 4096; any dimension above 8192 is rejected. A
matching x264/x265 software fallback is reported visibly if NVENC preflight
fails. The current integration supports SDR 8-bit input and rejects HDR/10-bit
sources. The underlying Python API is invoked per frame, so this project does
not represent the integration as temporally aware.

NVIDIA does not sponsor, endorse, or maintain this project. NVIDIA and related
marks are trademarks of NVIDIA Corporation and are used only to identify the
optional compatible runtime.

## LaMa / IOPaint model integration

- LaMa source: [advimman/lama](https://github.com/advimman/lama),
  Apache-2.0; complete text: root [`LICENSE`](LICENSE)
- IOPaint project: [Sanster/IOPaint](https://github.com/Sanster/IOPaint)
- Big LaMa model host: [Sanster/models](https://github.com/Sanster/models)

The focused LaMa runtime path is based on the LaMa integration previously
vendored from IOPaint. The LaMa architecture source is Apache-2.0. The current
`big-lama.pt` host does not provide a model-specific license, so checkpoint
rights are **unresolved** and require explicit acknowledgment before use. The
Apache-declared `smartywu/big-lama` mirror is only a future replacement
candidate until byte-level or regression equivalence is established.

## OpenMMLab/MMEditing SPyNet

E2FGVI-HQ uses a focused SPyNet implementation and the official
`spynet_20210409-c6c1bd09.pth` checkpoint hosted by OpenMMLab:

- Project: [open-mmlab/mmagic](https://github.com/open-mmlab/mmagic)
- Source license: Apache-2.0; complete text: root [`LICENSE`](LICENSE)
- Checkpoint:
  [OpenMMLab BasicVSR model host](https://download.openmmlab.com/mmediting/restorers/basicvsr/spynet_20210409-c6c1bd09.pth)

The historical source revision has not been pinned independently and the audit
has not confirmed that the repository license expressly covers the hosted
checkpoint. Its checkpoint redistribution status is therefore **unresolved**.

## Ultralytics runtime packages

- Detector runtime: `ultralytics` **8.3.213**, from
  [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics)
- Profiling dependency: `ultralytics-thop` **2.1.6**, from
  [ultralytics/thop](https://github.com/ultralytics/thop)
- Installed package metadata declares AGPL-3.0 for both distributions
- Complete AGPL-3.0 text:
  [`licenses/Ultralytics-AGPL-3.0.txt`](licenses/Ultralytics-AGPL-3.0.txt)
- Alternative commercial terms: available from Ultralytics

The detector runtime depends on both Ultralytics distributions. FrameMend has
not established that its distribution and service behavior satisfies
AGPL-3.0 and has not established that commercial terms were obtained. This
remains **unresolved**; an acknowledgment is not a substitute for compliance.

## Sora watermark detector weight

The pinned `best.pt` comes from the original project's V0.0.1 release and is
verified by exact size and SHA-256. That release does not publish detector
training provenance or weight-specific terms. The weight's rights are
**unresolved** and separate from the Ultralytics runtime license. The lean
starter does not redistribute the weight.

## FFmpeg Windows build

- FFmpeg: [ffmpeg.org](https://ffmpeg.org/)
- Binary build project: [BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds)
- Retained release: [`autobuild-2026-07-31-14-10`](https://github.com/BtbN/FFmpeg-Builds/releases/tag/autobuild-2026-07-31-14-10)
- Portable asset: `ffmpeg-n8.1.2-34-g9b6c8969e0-win64-gpl-8.1.zip`
- FFmpeg source revision: [`9b6c8969e05b4f0b29f0f85cd501be6b3e582e6b`](https://github.com/FFmpeg/FFmpeg/commit/9b6c8969e05b4f0b29f0f85cd501be6b3e582e6b)
- Exact size: 167,405,723 bytes
- SHA-256: `cc4156d51387566ea8ba653fc3a04897bdf812fddf652428d9030bbf7ae24835`
- Build license class: GPLv3-or-later (`ffmpeg -L` reports version 3 or, at
  the user's option, any later version)
- Complete GPLv3 text:
  [`licenses/FFmpeg-GPL-3.0.txt`](licenses/FFmpeg-GPL-3.0.txt)

The bootstrap pins BtbN's last build of July 2026 rather than a short-retention
daily build or the mutable `latest` URL. BtbN's published retention policy keeps
the last build of each month for two years while retaining only the most recent
14 daily builds. FrameMend verifies the exact size and SHA-256 published both in
the GitHub asset metadata and the release's `checksums.sha256`, then preserves
the included FFmpeg license file. The inspected static build reports
`n8.1.2-34-g9b6c8969e0-20260731`, `--enable-gpl --enable-version3`, CUDA
hardware acceleration, and H.264, HEVC, and AV1 NVENC encoders. The public
starter does not include the binaries. A preassembled redistribution would also
need to satisfy corresponding-source obligations; FullOffline therefore
remains a local stage and emits no ZIP.

## CPython

- Project: [Python](https://www.python.org/)
- Portable asset: official CPython 3.13.15 Windows embeddable package
- Artifact: `python-3.13.15-embed-amd64.zip` (11,009,825 bytes)
- SHA-256: `d1f04d990aee1253d8569e8e5104e30fa9f5fa830899f14843448872d936a2cf`
- License: Python Software Foundation License

The bootstrap also installs pip 26.2.1 from a separately pinned and verified
wheel. pip is licensed under the MIT License; its installed metadata and
license file remain in the private runtime.

## Microsoft Visual C++ runtime

The private Python folder contains app-local `msvcp140.dll` and `vcomp140.dll`
copied from the pinned scikit-learn Windows wheel after exact size and SHA-256
verification. This avoids a dependency on a system-installed Visual C++
Redistributable. Microsoft documents app-local deployment as a supported
deployment option; the Microsoft runtime files remain subject to Microsoft's
redistribution and license terms. The scikit-learn wheel's installed license
notices are preserved in its `.dist-info` directory. The current audit does
not establish public redistribution rights from this wheel-extraction path,
which is another reason a preassembled FullOffline runtime is not released.

## PyTorch and TorchVision

- PyTorch **2.13.0+cu130**: official source
  [pytorch/pytorch](https://github.com/pytorch/pytorch); the installed wheel's
  `METADATA` declares `License-Expression: Apache-2.0 AND Apache-2.0 WITH
  LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND MIT`.
- TorchVision **0.28.0+cu130**: official source
  [pytorch/vision](https://github.com/pytorch/vision); the installed wheel's
  `METADATA` declares `License: BSD`.
- Both portable wheels come from PyTorch's official CUDA 13.0 wheel index.

These are the exact declarations of the installed distributions, not one
blanket license for all bundled source or transitive components. Their included
license and notice files remain installed in the private runtime and define the
detailed component boundaries.

The optional engines do not install their upstream Torch pins. They reuse this
fixed runtime to preserve native RTX 50-series (`sm_120`) support.

## Gradio and other Python packages

The refreshed private runtime pins Gradio 6.25.0, FastAPI 0.141.1, Starlette
1.6.0, Pillow 12.3.0, Requests 2.34.2, and Diffusers 0.40.0. Diffusers 0.40.0
includes upstream validation against path traversal and arbitrary
out-of-directory reads through malicious sharded-checkpoint index entries; see
the [0.40.0 release notes](https://github.com/huggingface/diffusers/releases/tag/v0.40.0)
and [upstream fix PR #14182](https://github.com/huggingface/diffusers/pull/14182).
Transformers 5.14.1 remains at the tested integration version. The runtime also contains their
transitive dependencies plus OpenCV, NumPy, pandas, scikit-learn, ruptures,
ffmpeg-python, Loguru, and tqdm. Their metadata and license files are installed
alongside the packages under `python/Lib/site-packages`.

FrameMend's model packs restrict downloads to exact revision-pinned,
size-checked, and SHA-256-checked artifacts. That controlled boundary reduces
exposure to untrusted checkpoint indexes but does not replace upstream security
fixes. Accelerate 1.14.0 remains the newest published Accelerate release. Its
generic arbitrary sharded-checkpoint loading helpers have a reported path-
validation issue, but FrameMend does not call those helpers and does not accept
arbitrary checkpoint folders. The project will monitor
[Accelerate issue #4067](https://github.com/huggingface/accelerate/issues/4067)
for an official patched release rather than adopting an unmerged patch during
the RC.13 freeze. This bounded reachability assessment is not a claim that an
automated dependency audit can detect every advisory.

The hash lock currently pins 91 distributions. `framemend.compliance`
inventories every locked installed distribution and reports ambiguous or
absent metadata without guessing. A legally reviewed redistributable runtime
SBOM is not complete; only the lean starter is a public release asset.

Fresh `pip-audit` 2.10.1 against this lock reported no known vulnerabilities
among auditable packages. The scanner skipped the CUDA-local
`torch==2.13.0+cu130` and `torchvision==0.28.0+cu130` versions because they are
not represented on PyPI; their official wheel identities and published
advisories were reviewed separately. This technical scan does not establish
legal clearance or prove that every vulnerability database maps every package.
