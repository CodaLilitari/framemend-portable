# Third-party notices

## E2FGVI-HQ

The optional `e2fgvi_hq` temporal cleaner contains an inference adaptation of
the E2FGVI-HQ architecture:

- Project: [MCG-NKU/E2FGVI](https://github.com/MCG-NKU/E2FGVI)
- Paper: *Towards An End-to-End Framework for Flow-Guided Video Inpainting*
  (CVPR 2022)
- Authors: Zhen Li, Cheng-Ze Lu, Jianhua Qin, Chun-Le Guo, and Ming-Ming Cheng
- License: [Creative Commons Attribution-NonCommercial 4.0 International](https://creativecommons.org/licenses/by-nc/4.0/)

The E2FGVI-HQ checkpoint downloaded from the SoraWatermarkCleaner V0.0.1
release is treated as subject to the upstream E2FGVI non-commercial license.
Commercial use requires separate permission from the E2FGVI rights holders.

This local adaptation removes the obsolete MMCV runtime dependency, uses
TorchVision's deformable-convolution operator, and adds bounded temporal
windows and stable watermark-region crops for modern CUDA GPUs. These
adaptations do not change the upstream license.
