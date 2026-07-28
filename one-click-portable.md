# One-Click Portable Windows Version | Windows 一键便携版

This fork has its own self-bootstrapping Windows launcher. The old upstream
Google Drive and Baidu packages are historical and do not contain this fork's
streaming batch queue, five selectable Web UI locales, four cleaning engines,
scene/track-safe temporal processing, RTX 50-series runtime, source-preserving
output profiles, or portability hardening by Lilitari.

本分支提供独立的 Windows 自举启动器。旧版 Google Drive 和百度网盘压缩包不包含本分支的
流式批处理、五种可选网页界面语言、四种修复引擎、场景/轨迹安全时序处理、RTX 50 系显卡运行时和便携性修复，
因此不再推荐。

## Download | 下载

[Download this branch as a ZIP](https://github.com/andreipemberton/SoraWatermarkCleaner/archive/refs/heads/codex/slim-diffueraser-rework.zip)

[下载本分支 ZIP](https://github.com/andreipemberton/SoraWatermarkCleaner/archive/refs/heads/codex/slim-diffueraser-rework.zip)

The recommended **starter ZIP** contains only the application and its verified
bootstrap metadata. On first launch, `run.bat` downloads and installs the
pinned **PyTorch 2.12.1+cu132** private runtime and FFmpeg inside the extracted
folder. Detector and cleaning-model weights download only when first needed.
Nothing is installed system-wide, and Windows PowerShell 5.1 is sufficient.

推荐使用的**启动版 ZIP**只包含应用程序和经过验证的自举元数据。首次运行时，
`run.bat` 会在解压目录内下载并安装固定的 **PyTorch 2.12.1+cu132** 私有运行时和 FFmpeg。
检测器和清理模型权重仅在首次需要时下载。不会在系统范围内安装任何内容，
Windows PowerShell 5.1 即可使用。

## Requirements | 要求

- 64-bit Windows 10 22H2 or Windows 11
- Internet access during the first launch
- A writable extracted folder
- A current NVIDIA driver for all temporal modes, CUDA-accelerated LaMa, and NVENC

LaMa has a slower CPU fallback. E2FGVI-HQ, ProPainter, and DiffuEraser require
a working NVIDIA CUDA GPU. The CUDA Toolkit is not required. Do not install
DiffuEraser's upstream requirements over the fixed RTX 50-series runtime.

LaMa 可以使用较慢的 CPU 回退模式；三种时序引擎必须使用可用的 NVIDIA CUDA GPU。
私有运行时已经包含支持 CUDA 的 PyTorch，无需另行安装 CUDA Toolkit，也不要覆盖安装
DiffuEraser 上游固定的旧版 Torch。

## Usage | 使用方法

1. Download and fully extract the branch ZIP.
2. Double-click `run.bat`.
3. Leave the first-launch window open while the verified private runtime,
   and FFmpeg are prepared. The selected detector and cleaning model are
   downloaded and verified when first used.
4. Select one or many videos in the local browser page. The **Browse and add
   videos** button supports Windows multi-select with Ctrl/Shift, repeated
   add-more selections, and drag-and-drop.
5. Choose balanced, high-quality (default), or FFV1 lossless-master output.
6. Each completed result appears immediately as an individual
   `<original-name>_clean.<source-format>` file, or `.mkv` for a lossless
   master. The page lists the permanent output folder; no combined results
   ZIP is created.

首次准备完成后，Python、CUDA 库、FFmpeg、模型、缓存和输出都保存在解压目录内。
整个文件夹可以移动到其他目录或磁盘，无需安装系统 Python、Git、FFmpeg 或 CUDA Toolkit。

## Cleaning modes

- **Fast — LaMa** is the default and is best for throughput.
- **Temporal Quality — E2FGVI-HQ** uses neighboring frames to reduce flicker
  and requires CUDA.
- **High Quality — ProPainter** is an optional on-demand ~0.19 GiB
  non-commercial model pack.
- **Experimental — DiffuEraser** uses ProPainter as a prior and adds ~8.86 GiB
  (~9.05 GiB total). It uses CPU block offload on a 16 GB GPU and is extremely
  slow.

The selected model is reused while videos run sequentially through the batch
queue. Hard scene cuts and watermark-track jumps split temporal windows to
avoid cross-shot tearing. Actual DiffuEraser CUDA output has **not** been
validated on this machine; the adapter remains experimental.

Optional packs are downloaded only after reviewing and accepting their
non-commercial terms:

```powershell
.\python\python.exe -m sorawm.model_packs install propainter --accept-noncommercial
.\python\python.exe -m sorawm.model_packs install diffueraser --accept-noncommercial
```

- **快速 — LaMa：**默认吞吐模式，可使用较慢的 CPU 回退。
- **时序质量 — E2FGVI-HQ：**使用相邻帧并需要 CUDA。
- **高质量 — ProPainter：**按需下载约 0.19 GiB 的非商业模型包。
- **实验性 — DiffuEraser：**在 ProPainter 之外增加约 8.86 GiB；16 GB GPU
  使用 CPU 分块卸载，速度极慢。本机尚未验证实际 CUDA 输出。

## Output quality | 输出质量

- **High quality — recommended:** NVENC P7/CQ16 with full-resolution encoder
  analysis and no upscale. It remains lossy H.264; x264 is used if NVENC is
  unavailable.
- **Balanced:** smaller/faster P6/CQ18 output.
- **Lossless master:** FFV1/MKV without another lossy video generation. Files
  are very large and require an FFV1-capable player or editor.
- If no watermark is detected, the source is copied without re-encoding.
  Compatible source audio is also copied bit-for-bit; AAC is only a fallback.

- **高质量（推荐）：** 使用 NVENC P7/CQ16 和全分辨率编码分析，不会放大视频；
  仍为有损 H.264，NVENC 不可用时回退到 x264。
- **均衡：** 使用体积更小、速度更快的 P6/CQ18。
- **无损母版：** 使用 FFV1/MKV，不再进行一次有损视频编码；文件会非常大，
  需要支持 FFV1 的播放器或编辑器。
- 未检测到水印时会直接复制源文件而不重新编码；兼容的源音频也会逐比特复制，
  仅在不兼容时回退到 AAC。

The language selector defaults to English and also provides Russian,
Ukrainian, German, and modern Choctaw (Chahta Anumpa).

Those are the five selectable in-app locales. Chinese on this page is
documentation only and is not currently a sixth Web UI locale.

以上是应用内可选择的五种界面语言。本页中文仅为文档翻译；中文目前不是
第六种网页界面语言。

## Maintainer builds | 维护者构建

The builder now creates the small first-run **starter** package by default:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

For a preassembled package containing the private runtime, FFmpeg, and the
three core model files, use the explicit **full/offline** mode. Optional
ProPainter/DiffuEraser packs remain on demand:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

The full/offline artifact is several gigabytes and may exceed GitHub's
per-asset upload limit. `-IncludeModels` remains a compatibility alias for
`-FullOffline`; new build commands should use `-FullOffline`.

构建脚本现在默认创建体积较小、首次运行时自举的**启动版**。使用
`-FullOffline -RequireCuda` 可创建包含私有运行时、FFmpeg 和三个核心模型文件的
**完整离线版**；ProPainter 与 DiffuEraser 仍按需下载。完整离线版有数 GB，
可能超过 GitHub 的单文件上传限制。
