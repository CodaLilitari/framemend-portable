# SoraWatermarkCleaner — Windows 便携 CUDA + 流式批处理分支

[English](README.md) | [Русский](README-ru.md) |
[Українська](README-uk.md) | [Deutsch](README-de.md) |
[Chahta Anumpa](README-cho.md) | **中文**

> 原项目 [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> 由 **linkedlist771** 创建。本分支的 Windows 便携运行时、RTX 50 系 CUDA
> 优化、流式批处理队列、四种修复引擎、场景/轨迹边界保护、可选 NVIDIA VFX
> 后处理、NVENC 与恢复机制由 **Lilitari** 设计并实现。

本项目使用 YOLO 检测移动的 Sora 水印，再对检测区域进行视频修复。请只处理你
拥有或获准修改的视频。

## 本分支的改进

- 双击 `run.bat` 即可启动，不依赖系统 Python、Git、FFmpeg 或 `PATH`
- Python、CUDA 13.2 PyTorch、FFmpeg、模型、缓存和输出都保存在解压目录中
- 原生支持 RTX 50 系显卡的 `sm_120`
- 支持点击浏览多选、重复追加选择和拖放多个视频
- 默认开启 **移除水印** 开关：开启时逐个输出 `*_clean`；关闭时跳过检测和
  清理，直接把所选源视频作为 NVIDIA 批量放大任务
- 网页界面可选择英语、俄语、乌克兰语、德语和现代乔克托语，默认英语
- 四种引擎：快速 LaMa、E2FGVI-HQ、可选 ProPainter 和实验性 DiffuEraser
- NVIDIA Video Super Resolution 可在清理后运行，也可直接处理未改动的源视频；
  分别生成独立的 `*_clean_upscaled` 或 `*_upscaled` 文件。首次使用时须接受
  条款，并下载、校验运行环境
- 在硬切镜头和水印轨迹跳变处拆分时序窗口，避免一个推理片段混入不同镜头或角落
- 可选均衡、高质量 H.264 和 FFV1/MKV 无损母版；NVENC 不可用时回退到 x264
- 未检测到水印时直接复制源文件，不重新编码；兼容音频也会逐比特复制
- Python、pip、FFmpeg 及三个模型文件均执行 SHA-256 校验和原子安装
- 音频合并失败时保留已成功清理的视频
- 默认只监听本机 `127.0.0.1`

## CUDA 要求

| 模式 | 要求 | 说明 |
|---|---|---|
| **LaMa（快速）** | 建议 NVIDIA CUDA，但不是强制 | 可使用 CPU，但速度会慢很多 |
| **E2FGVI-HQ（时序质量）** | **必须使用支持 CUDA 的 NVIDIA GPU 和驱动** | 已建立的时序方案；模型按需下载 |
| **ProPainter（高质量）** | **必须使用 NVIDIA CUDA** | 可选非商业模型包约 0.19 GiB |
| **DiffuEraser（实验性）** | **必须使用 NVIDIA CUDA** | 在 ProPainter 之外再增加约 8.86 GiB；极慢，尚未在本机验证 CUDA 输出 |
| **NVIDIA Video Super Resolution（可选后处理）** | **必须使用 NVIDIA CUDA** | NVIDIA VFX 0.1.0.1；接受 NVIDIA 条款后首次下载约 468 MiB |
| **高质量输出** | 建议支持 NVENC 的 NVIDIA GPU/驱动 | P7/CQ16；不可用时自动使用 x264 |
| **无损母版** | 内置 CPU FFV1 编码器 | MKV 文件非常大，适合归档或后期编辑 |

引导程序将运行时固定为 **PyTorch 2.12.1+cu132** 与 TorchVision
0.27.1+cu132，并保留 `sm_120` 支持，因此不需要另行安装 CUDA Toolkit。
不要覆盖安装 DiffuEraser 上游 `requirements.txt`；其中固定的旧版 Torch 会破坏
已验证的 RTX 50 系运行路径。

## Windows 一键便携使用

要求：64 位 Windows 10 22H2 或 Windows 11、首次启动可联网、可写入的解压目录。
E2FGVI-HQ 还需要可用的 NVIDIA CUDA GPU。

1. [下载精简版 Windows CUDA 启动 ZIP](https://github.com/andreipemberton/SoraWatermarkCleaner/releases/download/windows-cuda-v0.1.0-rc.7/SoraWatermarkCleaner-Windows-CUDA-v0.1.0-rc.7.zip)。
2. 完整解压到普通文件夹。
3. 双击 **`run.bat`**。
4. 首次启动时保持窗口打开，等待私有运行时准备完成。
5. 浏览器打开后，可在同一个队列中选择单个视频或一批视频。

小型启动 ZIP 有意不包含数 GiB 的运行时和模型。首次运行会下载并校验 CPython
嵌入式运行时、哈希锁定的 **PyTorch 2.12.1+cu132** wheel 和固定版本 FFmpeg。
检测器与模型包按需下载，并按精确大小和 SHA-256 校验。准备完成后，整个目录可以
移动到其他目录或磁盘，无需安装全局软件。
NVIDIA VFX 也不包含在启动 ZIP 中。明确接受 NVIDIA 的单独条款后，应用会下载并
校验官方固定版本 `nvidia-vfx` 0.1.0.1 wheel：下载约 **468 MiB**，安装到
`user_data` 后约 **793 MiB**。启动 ZIP 与 FullOffline ZIP 都不会包含它。

可变文件都保存在：

```text
models/       已校验的模型
user_data/    输出、缓存、日志、临时文件与上传文件
python/       私有 Python 和 CUDA 运行时
ffmpeg/       私有 FFmpeg 和 ffprobe
```

### 崩溃诊断

引导安装和启动前检查完成后，每次应用服务器启动都会在
`user_data/logs/runs/<run-id>/` 下创建一个本地运行目录。其中包含
`console.log`（控制台输出副本）、`gpu.csv`（定期 GPU 遥测）、
`faults.log`（Python 故障诊断）和 `activity.json`（批处理、模型和视频阶段标记）。
运行期间会有 `status.running.json`；正常结束时，它通常会被
`status.completed.json` 或 `status.failed.json` 替换。

这些文件仅保存在本机，不会上传。运行目录会一直保留到您手动删除，因此请定期清理
不再需要的目录。日志可能包含视频文件名和完整文件路径，请在分享前先检查内容。
强制重启、驱动重置或系统崩溃可能会留下 `status.running.json`；这只说明程序没有
记录正常结束，并不能证明是程序导致了崩溃。

维护者直接运行构建器时，默认生成小型启动包：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

如需预装核心运行时、FFmpeg 与三个核心模型的完整离线包：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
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

所有时序模式现在都会在硬切镜头和水印轨迹边界处停止参考窗口，避免无关画面被
送入同一次推理。这能减少常见的撕裂和残影。

### ProPainter

ProPainter 的已校验模型包约 **0.19 GiB**，按需下载且不包含在启动 ZIP 中。
安装前必须审阅并接受 S-Lab License 1.0 的非商业条款：

```powershell
.\python\python.exe -m sorawm.model_packs install propainter --accept-noncommercial
```

### DiffuEraser（实验性）

DiffuEraser 在 ProPainter 先验结果上进行扩散细化。它自身再增加约
**8.86 GiB**，连同 ProPainter 共约 **9.05 GiB**。为了给 16 GB GPU 提供可行
路径，适配器采用原生分辨率受限 ROI、PyTorch SDPA 与分块 CPU 卸载；卸载会使
处理速度极慢。

```powershell
.\python\python.exe -m sorawm.model_packs install diffueraser --accept-noncommercial
```

**验证状态：**清单、可续传下载、依赖隔离、片段边界与卸载接线有自动化测试；
本机尚未实际验证 DiffuEraser 的 CUDA 输出渲染，因此该模式仍是实验性功能。

## 可选 NVIDIA Video Super Resolution 后处理

这是放大器，并不是水印移除引擎。它既可在清理后运行，也可在关闭默认开启的
**移除水印** 开关后直接处理所选源视频。它直接在本便携 PyTorch/Gradio 应用
中运行，**不需要 ComfyUI**。两种模式都需要 64 位 Windows、内置 CPython
3.12、NVIDIA CUDA GPU 与兼容的当前驱动。

| 移除水印 | NVIDIA Video Super Resolution | 生成文件 |
| --- | --- | --- |
| 开启（默认） | 关闭 | `*_clean` |
| 开启（默认） | 开启 | `*_clean` 和 `*_clean_upscaled` |
| 关闭 | 自动开启 | 仅从未改动源视频生成 `*_upscaled` |

关闭水印移除时，检测器和清理模型完全不会运行，也不会生成中间 `*_clean`
副本。所有原始视频始终保持不变。NVIDIA 的输入资格检查和首次许可证接受仍然
适用。

首次下载前必须接受
[NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/)、
[AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/)
和 [Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)。
之后应用只把官方 [`nvidia-vfx` 0.1.0.1](https://pypi.org/project/nvidia-vfx/)
下载到 `user_data`。

可选择保持宽高比的 FHD、QHD 或 UHD，或 1.5x、2x、3x、4x。默认 UHD；4x 是
NVIDIA VFX 上限。Clean High 适合干净视频并作为默认值，Clean Ultra 偏重细节，
Compressed 为明显压缩的源视频启用伪影抑制。

开启水印移除时，批处理明确分为两个 GPU 阶段：

1. 先逐个清理所有视频，每个 `*_clean` 母版完成后立即显示。
2. 完全卸载检测器与清理模型，再启动一个隔离的 NVIDIA VFX 子进程。Video Super Resolution 只
   加载一次，依次处理全部成功结果，并逐个显示独立的
   `*_clean_upscaled.mp4`；任何 MKV 清理母版改为生成
   `*_clean_upscaled.mkv`。
3. 子进程退出时会释放其 CUDA 上下文；下一批任务会按需重新加载清理模型。

关闭水印移除时会完全跳过检测器和清理器。应用先释放上一次任务可能缓存的
模型，再把原始输入交给隔离的 NVIDIA 工作进程，并且只发布
`*_upscaled.mp4`；如果输入是 MKV，则发布 `*_upscaled.mkv`。

单个项目处理时间较长时，页面会定期显示已用时间；即使上游模型暂时没有新的
帧级进度事件，任务也不会看起来像卡死。

无论是原生清理母版还是原始源文件都不会被覆盖。即使放大被跳过、取消或失败，
它们仍会保留。在输出容器允许的范围内，衍生文件会尽力从输入文件重封装兼容的
音频、字幕/数据流、章节和容器元数据；不兼容的流可能会在给出警告后省略。

Video Super Resolution 会重建看似合理的细节，但无法找回源视频中从未存在的信息，因此部分纹理
是模型推测出来的。衍生文件也会进行高质量但**有损的 H.264** 视频编码。这同样
适用于 `*_clean_upscaled.mkv` 和 `*_upscaled.mkv`：MKV 只是容器，并**不**
代表放大衍生视频无损。请始终保留原始源视频；开启移除时还应保留 `*_clean`
（存储允许时最好使用无损母版）作为归档和编辑源。交付前请检查人脸、文字、
细线和快速运动。放大可改善观感，但不会提高水印移除本身的准确度。

该 API 逐帧处理，因此本集成不宣称时序感知。当前首先支持恒定帧率、无旋转、
方形像素的 8 位 SDR；HDR/10 位、VFR、带旋转及非方形像素源会被跳过，而不是
被静默转换或拉伸。对可处理的文件会明确指定色彩范围和转换矩阵。

## 输出质量

网页界面默认使用高质量模式：在 CUDA 系统上采用 NVENC P7、CQ16 和全分辨率
多遍分析，不设置由源码率推导的上限。清理母版编码本身不会缩放或放大画面；
可选 NVIDIA VFX 衍生文件是独立的后处理。高质量模式仍是有损 H.264。均衡模式保留
体积更小、速度更快的 P6/CQ18。

无损母版使用 FFV1 level 3 和 MKV 保存清理后的 BGR 帧，不再引入一次有损视频
编码，但文件会非常大，建议使用 VLC、mpv、FFmpeg 或支持 FFV1 的编辑器。
未检测到水印的视频不会重新编码：普通模式在相同容器下直接复制，选择无损
MKV 时则无损重封装。已编辑视频会优先复制原音频，仅在容器不兼容时回退到
高质量 AAC。

## 批量处理

点击 **Browse and add videos** 打开 Windows 多文件选择器；按住 Ctrl 或
Shift 可选择多个文件，也可以再次点击来追加文件，或把多个 MP4、MOV、AVI、
MKV 文件拖入列表。保留 **移除水印** 开启即可清理；关闭它则运行仅 NVIDIA
放大的队列。然后只需点击一次 **处理所选视频**。

开启水印移除时，视频会逐个运行以保持显存稳定；检测器和所选清理模型只在清理
阶段保持加载。仅放大模式不会加载这两者：原始输入会交给隔离的 NVIDIA 工作
进程，该进程为整批任务加载一次 VSR，并在完成后退出。每个视频完成后会立即出现
在结果列表中，并保存在界面显示的输出文件夹里。普通清理输出保留源容器扩展名，
例如 `name_clean.mp4` 或 `name_clean.mov`；无损母版使用 `name_clean.mkv`。
重名时自动添加数字。网页界面不再为处理结果创建总 ZIP。

同时开启移除和 NVIDIA Video Super Resolution 时，程序会先生成普通清理
结果，再卸载移除模型，并对全部成功文件执行一次放大阶段。放大文件会逐个显示为
`name_clean_upscaled.mp4`；`name_clean.mkv` 则生成包含有损 H.264 视频的
`name_clean_upscaled.mkv`。

关闭移除时，NVIDIA Video Super Resolution 会自动开启，并直接接收原始输入。
只生成 `name_upscaled.mp4`；如果源文件是 MKV，则生成 `name_upscaled.mkv`。
不会创建中间 `name_clean.*`，每个原始文件都保持不变。

点击随界面语言本地化的 **Stop current batch** 可直接发出取消信号，无需排在 GPU
队列后面。NVIDIA 放大期间，监督器约每 0.25 秒检查一次信号并终止整个工作进程树；
已经完成的输出和所有原始输入都会保留。如果当时正在运行清理器或经过校验的
下载，则会在下一个安全点协作停止。

## 网页界面语言

页面顶部可选择英语（默认）、俄语、乌克兰语、德语和现代乔克托语
（Chahta Anumpa）。乔克托语翻译在有可靠资料时采用当代正字法；未能确认标准
软件术语时保留清晰的英语技术词，欢迎社区审校。

以上是应用内可选择的五种界面语言。本中文 README 仅为文档翻译；中文目前
不是第六种网页界面语言。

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

主项目源码仍为 Apache-2.0。运行时组件保留各自许可证，包括 E2FGVI-HQ 与
ProPainter 的非商业条款、Stable Diffusion 组件的 OpenRAIL 条款、
单独许可的专有 NVIDIA VFX 包、Ultralytics 的 AGPL-3.0 以及 GPL FFmpeg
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
  五种可选网页界面语言、四引擎集成、场景/轨迹边界保护、按需校验模型包、
  NVENC、两阶段 NVIDIA VFX 后处理与可靠性改进
- [IOPaint](https://github.com/Sanster/IOPaint)：LaMa 集成基础
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI)：时序视频修复架构
- [NVIDIA Video Effects](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)：
  可选且单独许可的 Video Super Resolution 运行时。本项目不隶属于 NVIDIA，
  也未获 NVIDIA 背书。
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics)：目标检测
