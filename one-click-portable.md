# One-Click Portable Windows Version | Windows 一键便携版

This fork has its own self-bootstrapping Windows launcher. The old upstream
Google Drive and Baidu packages are historical and do not contain this fork's
batch queue, E2FGVI-HQ integration, RTX 50-series runtime, or portability
hardening.

本分支提供独立的 Windows 自举启动器。旧版 Google Drive 和百度网盘压缩包不包含本分支的
批处理、E2FGVI-HQ、RTX 50 系显卡运行时和便携性修复，因此不再推荐。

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
4. Use **One Video** or **Batch Queue** in the local browser page.

首次准备完成后，Python、CUDA 库、FFmpeg、模型、缓存和输出都保存在解压目录内。
整个文件夹可以移动到其他目录或磁盘，无需安装系统 Python、Git、FFmpeg 或 CUDA Toolkit。

## Cleaning modes

- **Fast — LaMa** is the default and is best for throughput.
- **Temporal Quality — E2FGVI-HQ** uses neighboring frames to reduce flicker
  and requires CUDA.

The selected model is reused while videos run sequentially through the batch
queue.
