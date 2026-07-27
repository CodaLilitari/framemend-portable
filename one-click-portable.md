# One-Click Portable Windows Version | Windows 一键便携版

This fork has its own self-bootstrapping Windows launcher. The old upstream
Google Drive and Baidu packages are historical and do not contain this fork's
streaming batch queue, five-language web UI, E2FGVI-HQ integration, RTX
50-series runtime, source-preserving output profiles, or portability hardening.

本分支提供独立的 Windows 自举启动器。旧版 Google Drive 和百度网盘压缩包不包含本分支的
流式批处理、五语言网页界面、E2FGVI-HQ、RTX 50 系显卡运行时和便携性修复，
因此不再推荐。

## Download | 下载

[Download this branch as a ZIP](https://github.com/andreipemberton/SoraWatermarkCleaner/archive/refs/heads/codex/rtx-5070ti-e2fgvi-batch.zip)

[下载本分支 ZIP](https://github.com/andreipemberton/SoraWatermarkCleaner/archive/refs/heads/codex/rtx-5070ti-e2fgvi-batch.zip)

## Requirements | 要求

- 64-bit Windows 10 22H2 or Windows 11
- Internet access during the first launch
- A writable extracted folder
- A current NVIDIA driver for E2FGVI-HQ, CUDA-accelerated LaMa, and NVENC

LaMa has a slower CPU fallback. E2FGVI-HQ requires a working NVIDIA CUDA GPU.
The private runtime includes CUDA-enabled PyTorch; the CUDA Toolkit is not
required.

LaMa 可以使用较慢的 CPU 回退模式；E2FGVI-HQ 必须使用可用的 NVIDIA CUDA GPU。
私有运行时已经包含支持 CUDA 的 PyTorch，无需另行安装 CUDA Toolkit。

## Usage | 使用方法

1. Download and fully extract the branch ZIP.
2. Double-click `run.bat`.
3. Leave the first-launch window open while the verified private runtime,
   FFmpeg, and selected models are prepared.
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

The selected model is reused while videos run sequentially through the batch
queue.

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
