# Third-party notices

The main SoraWatermarkCleaner source is distributed under Apache-2.0. The
portable bootstrap downloads independent runtime components that retain their
own licenses. This notice is a convenience summary, not legal advice or a
replacement for the corresponding license texts.

## Original SoraWatermarkCleaner

- Project: [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
- Original author: linkedlist771
- License: Apache License 2.0

This fork preserves the original attribution. Portable Windows, RTX 50-series
CUDA, batch, E2FGVI-HQ, NVENC, and recovery enhancements are credited to
Lilitari.

## E2FGVI-HQ

The optional `e2fgvi_hq` temporal cleaner contains an inference adaptation of
the E2FGVI-HQ architecture:

- Project: [MCG-NKU/E2FGVI](https://github.com/MCG-NKU/E2FGVI)
- Paper: *Towards An End-to-End Framework for Flow-Guided Video Inpainting*
  (CVPR 2022)
- Authors: Zhen Li, Cheng-Ze Lu, Jianhua Qin, Chun-Le Guo, and Ming-Ming Cheng
- License: [Creative Commons Attribution-NonCommercial 4.0 International](https://creativecommons.org/licenses/by-nc/4.0/)

The E2FGVI-HQ checkpoint is treated as subject to the upstream non-commercial
license. Commercial use requires separate permission from the relevant rights
holders. This fork removes the obsolete MMCV runtime dependency, uses
TorchVision's deformable-convolution operator, and adds bounded temporal
windows and stable watermark-region crops; those adaptations do not change the
upstream license.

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
- Portable wheels: PyTorch 2.12.1 and TorchVision 0.27.1 from the official CUDA
  13.2 wheel index
- License: BSD-style licenses; see the packages' included license files

## Gradio and other Python packages

The private runtime also contains Gradio and its transitive dependencies, plus
OpenCV, NumPy, pandas, scikit-learn, ruptures, ffmpeg-python, requests, Loguru,
and tqdm. Their metadata and license files are installed alongside the packages
under `python/Lib/site-packages`.
