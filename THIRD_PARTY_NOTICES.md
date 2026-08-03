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

The portable archive carries the applicable complete texts under `licenses/`;
the complete Apache License 2.0 text is also present as the root `LICENSE`.
When an optional model pack is installed, its verification marker also tracks
copies placed in that pack's own `licenses/` directory.

## Original SoraWatermarkCleaner

- Project: [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
- Original author: linkedlist771
- License: Apache License 2.0
- Independent fork: [andreipemberton/framemend-portable](https://github.com/andreipemberton/framemend-portable)

This fork preserves the original attribution and license. Its portable Windows
runtime, RTX 50-series CUDA optimization, batch processing, four-engine
integration, advanced scene/track-safe temporal cleanup, verified on-demand
packs, sequential NVIDIA VFX cleanup/upscaling, NVENC, and interrupted-batch
recovery enhancements are credited to Lilitari.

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
  [Apache-2.0](https://github.com/lixiaowen-xw/DiffuEraser/blob/master/LICENSE)
- Portable adapter source:
  [smthemex/ComfyUI_DiffuEraser](https://github.com/smthemex/ComfyUI_DiffuEraser),
  pinned at commit `c8461876ad092206ccb1f951bb2ef5820ad7028f`;
  [MIT](https://github.com/smthemex/ComfyUI_DiffuEraser/blob/c8461876ad092206ccb1f951bb2ef5820ad7028f/LICENSE)
- Stable Diffusion 1.5 components:
  [CreativeML Open RAIL-M](https://github.com/CompVis/stable-diffusion/blob/main/LICENSE)
- Stable Diffusion VAE:
  [MIT](https://huggingface.co/stabilityai/sd-vae-ft-mse)
- Phased Consistency Model component:
  [Apache-2.0](https://github.com/G-U-N/Phased-Consistency-Model/blob/master/LICENSE)
- Additional DiffuEraser download: approximately 8.86 GiB; approximately
  9.05 GiB total with its required ProPainter pack

DiffuEraser uses ProPainter as its temporal prior, so the ProPainter
non-commercial restriction applies to the combined path even though the
DiffuEraser components themselves use other licenses. Model files are omitted
from the starter ZIP, downloaded only after explicit acceptance, and verified
by exact size and SHA-256. The adapter remains experimental and requires
broader content validation; inclusion of notices is not a quality
certification.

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

Neither the lean starter ZIP nor the FullOffline ZIP redistributes the NVIDIA
wheel, DLLs, or models. A user-initiated first-use installer downloads the
pinned official wheel into `user_data`, verifies its exact size and SHA-256,
and preserves the package's embedded `.dist-info/licenses` files. Distributors
must not add those NVIDIA artifacts to a release without independently
satisfying NVIDIA's redistribution requirements.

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

- IOPaint project: [Sanster/IOPaint](https://github.com/Sanster/IOPaint)
- Big LaMa model host: [Sanster/models](https://github.com/Sanster/models)

The focused LaMa runtime path is based on the LaMa integration previously
vendored from IOPaint. Upstream notices and model terms continue to apply.

## Ultralytics

- Project: [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics)
- Python package used by the detector: `ultralytics`
- Open-source license: AGPL-3.0
- Alternative commercial terms: available from Ultralytics

The detector runtime depends on the Ultralytics package. Users and distributors
are responsible for complying with the applicable AGPL-3.0 terms or obtaining
appropriate commercial terms from Ultralytics. The private runtime preserves
the license file installed with the Ultralytics package.

## FFmpeg Windows build

- FFmpeg: [ffmpeg.org](https://ffmpeg.org/)
- Binary build project: [BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds)
- Portable asset: `ffmpeg-N-125773-g7002e01c19-win64-gpl.zip`
- Build license class: GPLv3

The bootstrap pins the dated `autobuild-2026-07-26-13-28` release, verifies its
committed SHA-256 and exact size, and requires the included FFmpeg license file.
A preassembled portable redistribution must also preserve the corresponding
license and source-availability information.

## CPython

- Project: [Python](https://www.python.org/)
- Portable asset: official CPython 3.12.10 Windows embeddable package
- License: Python Software Foundation License

## Microsoft Visual C++ runtime

The private Python folder contains app-local `msvcp140.dll` and `vcomp140.dll`
copied from the pinned scikit-learn Windows wheel after exact size and SHA-256
verification. This avoids a dependency on a system-installed Visual C++
Redistributable. Microsoft documents app-local deployment as a supported
deployment option; the Microsoft runtime files remain subject to Microsoft's
redistribution and license terms. The scikit-learn wheel's installed license
notices are preserved in its `.dist-info` directory.

## PyTorch and TorchVision

- Project: [PyTorch](https://pytorch.org/)
- Portable wheels: PyTorch **2.12.1+cu132** and TorchVision
  **0.27.1+cu132** from the official CUDA 13.2 wheel index
- License: BSD-style licenses; see the packages' included license files

The optional engines do not install their upstream Torch pins. They reuse this
fixed runtime to preserve native RTX 50-series (`sm_120`) support.

## Gradio and other Python packages

The private runtime also contains Gradio and its transitive dependencies, plus
OpenCV, NumPy, pandas, scikit-learn, ruptures, ffmpeg-python, requests, Loguru,
and tqdm. Their metadata and license files are installed alongside the packages
under `python/Lib/site-packages`.
