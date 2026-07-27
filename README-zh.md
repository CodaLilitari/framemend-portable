# SoraWatermarkCleaner — Windows 便携 CUDA + 流式批处理分支

[English](README.md) | [Русский](README-ru.md) |
[Українська](README-uk.md) | [Deutsch](README-de.md) |
[Chahta Anumpa](README-cho.md) | **中文**

> 原项目 [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> 由 **linkedlist771** 创建。本分支的 Windows 便携运行时、RTX 50 系 CUDA
> 优化、流式批处理队列、多语言界面、E2FGVI-HQ、NVENC 与恢复机制由
> **Lilitari** 设计并实现。

本项目使用 YOLO 检测移动的 Sora 水印，再对检测区域进行视频修复。请只处理你
拥有或获准修改的视频。

## 本分支的改进

- 双击 `run.bat` 即可启动，不依赖系统 Python、Git、FFmpeg 或 `PATH`
- Python、CUDA 13.2 PyTorch、FFmpeg、模型、缓存和输出都保存在解压目录中
- 原生支持 RTX 50 系显卡的 `sm_120`
- 支持点击浏览多选、重复追加选择和拖放多个视频
- 视频逐个稳定处理；每完成一个，就立即显示独立的 `*_clean` 结果，并
  保存在界面列出的输出文件夹中
- 网页界面可选择英语、俄语、乌克兰语、德语和现代乔克托语，默认英语
- 快速 LaMa 与时序 E2FGVI-HQ 两种模式
- 可选均衡、高质量 H.264 和 FFV1/MKV 无损母版；NVENC 不可用时回退到 x264
- 未检测到水印时直接复制源文件，不重新编码；兼容音频也会逐比特复制
- Python、pip、FFmpeg 及三个模型文件均执行 SHA-256 校验和原子安装
- 音频合并失败时保留已成功清理的视频
- 默认只监听本机 `127.0.0.1`

## CUDA 要求

| 模式 | 要求 | 说明 |
|---|---|---|
| **LaMa（快速）** | 建议 NVIDIA CUDA，但不是强制 | 可使用 CPU，但速度会慢很多 |
| **E2FGVI-HQ（时序质量）** | **必须使用支持 CUDA 的 NVIDIA GPU 和驱动** | 利用相邻帧减少闪烁 |
| **高质量输出** | 建议支持 NVENC 的 NVIDIA GPU/驱动 | P7/CQ16；不可用时自动使用 x264 |
| **无损母版** | 内置 CPU FFV1 编码器 | MKV 文件非常大，适合归档或后期编辑 |

便携运行时已经包含 PyTorch 所需的 CUDA 13.2 库，因此不需要另行安装 CUDA
Toolkit。使用 CUDA 模式仍需要较新的 NVIDIA 显卡驱动。

## Windows 一键便携使用

要求：64 位 Windows 10 22H2 或 Windows 11、首次启动可联网、可写入的解压目录。
E2FGVI-HQ 还需要可用的 NVIDIA CUDA GPU。

1. [下载本分支 ZIP](https://github.com/andreipemberton/SoraWatermarkCleaner/archive/refs/heads/codex/rtx-5070ti-e2fgvi-batch.zip)。
2. 完整解压到普通文件夹。
3. 双击 **`run.bat`**。
4. 首次启动时保持窗口打开，等待私有运行时准备完成。
5. 浏览器打开后，可在同一个队列中选择单个视频或一批视频。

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

## 输出质量

网页界面默认使用高质量模式：在 CUDA 系统上采用 NVENC P7、CQ16 和全分辨率
多遍分析，不设置由源码率推导的上限，也不会缩放或放大画面。它仍是有损
H.264。均衡模式保留体积更小、速度更快的 P6/CQ18。

无损母版使用 FFV1 level 3 和 MKV 保存清理后的 BGR 帧，不再引入一次有损视频
编码，但文件会非常大，建议使用 VLC、mpv、FFmpeg 或支持 FFV1 的编辑器。
未检测到水印的视频不会重新编码：普通模式在相同容器下直接复制，选择无损
MKV 时则无损重封装。已编辑视频会优先复制原音频，仅在容器不兼容时回退到
高质量 AAC。

## 批量处理

点击 **Browse and add videos** 打开 Windows 多文件选择器；按住 Ctrl 或
Shift 可选择多个文件，也可以再次点击来追加文件，或把多个 MP4、MOV、AVI、
MKV 文件拖入列表。选择模式后，只需点击一次 **Clean selected videos**。

视频会逐个运行以保持显存稳定，模型在整个队列中保持加载。每个视频完成后会
立即出现在结果列表中，并保存在界面显示的输出文件夹里。普通输出保留源容器
扩展名，例如 `name_clean.mp4` 或 `name_clean.mov`；无损母版使用
`name_clean.mkv`。重名时自动添加数字。网页界面不再为处理结果创建总 ZIP。

## 网页界面语言

页面顶部可选择英语（默认）、俄语、乌克兰语、德语和现代乔克托语
（Chahta Anumpa）。乔克托语翻译在有可靠资料时采用当代正字法；未能确认标准
软件术语时保留清晰的英语技术词，欢迎社区审校。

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
- **Lilitari**：Windows 便携运行时、RTX 50 系 CUDA 优化、流式批处理、
  五语言网页界面、E2FGVI-HQ、NVENC 与可靠性改进
- [IOPaint](https://github.com/Sanster/IOPaint)：LaMa 集成基础
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI)：时序视频修复架构
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics)：目标检测
