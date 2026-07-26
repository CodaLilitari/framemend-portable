# SoraWatermarkCleaner — Windows 便携 CUDA + 批处理分支

[English](README.md) | 中文

> 原项目 [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> 由 **linkedlist771** 创建。本分支的 Windows 便携运行时、RTX 50 系 CUDA
> 优化、批处理队列、E2FGVI-HQ、NVENC 与恢复机制由 **Lilitari** 设计并实现。

本项目使用 YOLO 检测移动的 Sora 水印，再对检测区域进行视频修复。请只处理你
拥有或获准修改的视频。

## 本分支的改进

- 双击 `run.bat` 即可启动，不依赖系统 Python、Git、FFmpeg 或 `PATH`
- Python、CUDA 13.2 PyTorch、FFmpeg、模型、缓存和输出都保存在解压目录中
- 原生支持 RTX 50 系显卡的 `sm_120`
- 支持一次选择多个视频，逐个稳定处理，并下载单个结果或完整 ZIP
- 快速 LaMa 与时序 E2FGVI-HQ 两种模式
- NVENC 编码，无法使用时自动回退到 x264
- Python、pip、FFmpeg 及三个模型文件均执行 SHA-256 校验和原子安装
- 音频合并失败时保留已成功清理的视频
- 默认只监听本机 `127.0.0.1`

## CUDA 要求

| 模式 | 要求 | 说明 |
|---|---|---|
| **LaMa（快速）** | 建议 NVIDIA CUDA，但不是强制 | 可使用 CPU，但速度会慢很多 |
| **E2FGVI-HQ（时序质量）** | **必须使用支持 CUDA 的 NVIDIA GPU 和驱动** | 利用相邻帧减少闪烁 |
| **NVENC 输出** | 支持 NVENC 的 NVIDIA GPU/驱动 | 不可用时自动使用 x264 |

便携运行时已经包含 PyTorch 所需的 CUDA 13.2 库，因此不需要另行安装 CUDA
Toolkit。使用 CUDA 模式仍需要较新的 NVIDIA 显卡驱动。

## Windows 一键便携使用

要求：64 位 Windows 10 22H2 或 Windows 11、首次启动可联网、可写入的解压目录。
E2FGVI-HQ 还需要可用的 NVIDIA CUDA GPU。

1. [下载本分支 ZIP](https://github.com/andreipemberton/SoraWatermarkCleaner/archive/refs/heads/codex/rtx-5070ti-e2fgvi-batch.zip)。
2. 完整解压到普通文件夹。
3. 双击 **`run.bat`**。
4. 首次启动时保持窗口打开，等待私有运行时准备完成。
5. 浏览器打开后，可处理单个视频或使用 **Batch Queue**。

首次运行会下载并校验 CPython 嵌入式运行时、完整哈希锁定的官方 PyTorch CUDA 13.2 wheel
和固定版本 FFmpeg。运行时还包含应用目录内的 Microsoft C++ 运行库，因此不依赖系统预装
Visual C++ Redistributable。检测器以及所选修复模型会在第一次使用时下载并校验。准备完成后，
整个目录可以移动到其他目录或磁盘，无需安装全局软件。

可变文件都保存在：

```text
models/       已校验的模型
user_data/    输出、缓存、日志、临时文件与上传文件
python/       私有 Python 和 CUDA 运行时
ffmpeg/       私有 FFmpeg 和 ffprobe
```

维护者可以构建包含完整运行时和模型的 ZIP64 包：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -IncludeModels -RequireCuda
```

构建器会在 `dist/` 下生成 ZIP、`.sha256` 校验文件与
`PORTABLE_BUILD.json`。

## 修复模式

### LaMa

速度较快，并按批次处理水印区域。RTX 5070 Ti 默认使用 FP16 YOLO 批次 16
和 FP32 LaMa 批次 8。也可在 CPU 上运行，但视频处理速度会明显变慢。

### E2FGVI-HQ

使用重叠片段和相邻帧减少逐帧闪烁，必须使用 NVIDIA CUDA。默认 RTX 5070 Ti
配置为 24 帧片段、6 帧重叠、5 帧邻域、最多 3 个参考帧，以及受限的稳定
水印裁剪区域。E2FGVI-HQ 及其权重使用 **CC BY-NC 4.0**，未经另行许可不可
用于商业用途。

## 批量处理

打开 **Batch Queue**，一次选择所有 MP4、MOV、AVI 或 MKV 文件，选择模式后
只需点击一次 **Process All Videos**。视频会逐个运行以保持显存稳定，模型在
整个队列中保持加载。完成后既可单独下载，也可下载总 ZIP。

## 源码安装

Windows 用户建议使用上面的便携启动器。开发者也可以使用
[uv](https://docs.astral.sh/uv/)：

```bash
uv sync
python gradio_app.py
```

基本 Python 用法：

```python
from pathlib import Path

from sorawm.core import SoraWM
from sorawm.schemas import CleanerType

cleaner = SoraWM(cleaner_type=CleanerType.LAMA)
# E2FGVI-HQ（必须使用 NVIDIA CUDA）：
# cleaner = SoraWM(cleaner_type=CleanerType.E2FGVI_HQ)
cleaner.run(Path("input.mp4"), Path("cleaned.mp4"))
```

## 数据集

原作者已将标注数据集发布在
[Hugging Face](https://huggingface.co/datasets/LLinked/sora-watermark-dataset)。

## 许可证

主项目源码仍为 Apache-2.0。运行时组件保留各自许可证，包括 E2FGVI-HQ 的
非商业许可证、Ultralytics 的 AGPL-3.0 以及便携引导程序使用的 GPL FFmpeg
构建。重新分发或商业使用前请阅读
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## 引用

请保留原项目引用：

```bibtex
@misc{sorawatermarkcleaner2025,
  author = {linkedlist771},
  title = {SoraWatermarkCleaner},
  year = {2025},
  url = {https://github.com/linkedlist771/SoraWatermarkCleaner}
}
```

## 致谢

- **linkedlist771**：原始项目与检测器
- **Lilitari**：Windows 便携运行时、RTX 50 系 CUDA 优化、批处理、
  E2FGVI-HQ、NVENC 与可靠性改进
- [IOPaint](https://github.com/Sanster/IOPaint)：LaMa 集成基础
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI)：时序视频修复架构
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics)：目标检测
