# One-Click Portable Windows Version | Windows 一键便携版

This fork has its own self-bootstrapping Windows launcher. The old upstream
Google Drive and Baidu packages are historical and do not contain this fork's
streaming batch queue, five selectable Web UI locales, four cleaning engines,
scene/track-safe temporal processing, optional NVIDIA VFX post-processing, RTX
50-series runtime, source-preserving output profiles, or portability hardening
by Lilitari.

本分支提供独立的 Windows 自举启动器。旧版 Google Drive 和百度网盘压缩包不包含本分支的
流式批处理、五种可选网页界面语言、四种修复引擎、场景/轨迹安全时序处理、可选 NVIDIA VFX
后处理、RTX 50 系显卡运行时和便携性修复，
因此不再推荐。

## Download | 下载

[Download the lean Windows CUDA rc.7 starter ZIP](https://github.com/andreipemberton/SoraWatermarkCleaner/releases/download/windows-cuda-v0.1.0-rc.7/SoraWatermarkCleaner-Windows-CUDA-v0.1.0-rc.7.zip)

[下载精简版 Windows CUDA rc.7 启动 ZIP](https://github.com/andreipemberton/SoraWatermarkCleaner/releases/download/windows-cuda-v0.1.0-rc.7/SoraWatermarkCleaner-Windows-CUDA-v0.1.0-rc.7.zip)

The recommended **starter ZIP** contains only the application and its verified
bootstrap metadata. On first launch, `run.bat` downloads and installs the
pinned **PyTorch 2.12.1+cu132** private runtime and FFmpeg inside the extracted
folder. Detector and cleaning-model weights download only when first needed.
The optional NVIDIA VFX runtime downloads only after explicit acceptance of
NVIDIA's separate terms. Nothing is installed system-wide, and Windows PowerShell
5.1 is sufficient.

推荐使用的**启动版 ZIP**只包含应用程序和经过验证的自举元数据。首次运行时，
`run.bat` 会在解压目录内下载并安装固定的 **PyTorch 2.12.1+cu132** 私有运行时和 FFmpeg。
检测器和清理模型权重仅在首次需要时下载。不会在系统范围内安装任何内容。
可选 NVIDIA VFX 仅在明确接受 NVIDIA 条款后下载约 468 MiB。
Windows PowerShell 5.1 即可使用。

## Requirements | 要求

- 64-bit Windows 10 22H2 or Windows 11
- Internet access during the first launch
- A writable extracted folder
- A current NVIDIA driver for all temporal modes, CUDA-accelerated LaMa, and NVENC

LaMa has a slower CPU fallback. E2FGVI-HQ, ProPainter, and DiffuEraser require
a working NVIDIA CUDA GPU. NVIDIA Video Super Resolution also requires CUDA and
Windows x64 with the bundled CPython 3.12 runtime. It is configured for
the fixed RTX 50-series portable runtime. The CUDA Toolkit is not required.
Do not install DiffuEraser's upstream requirements over that runtime.

LaMa 可以使用较慢的 CPU 回退模式；三种时序引擎必须使用可用的 NVIDIA CUDA GPU。
NVIDIA Video Super Resolution 同样必须使用 CUDA、64 位 Windows 和内置 CPython 3.12。
私有运行时已经包含支持 CUDA 的 PyTorch，无需另行安装 CUDA Toolkit，也不要覆盖安装
DiffuEraser 上游固定的旧版 Torch。

## Usage | 使用方法

1. Download and fully extract the release starter ZIP.
2. Double-click `run.bat`.
3. Leave the first-launch window open while the verified private runtime,
   and FFmpeg are prepared. The selected detector and cleaning model are
   downloaded and verified when first used.
4. Select one or many videos in the local browser page. The **Browse and add
   videos** button supports Windows multi-select with Ctrl/Shift, repeated
   add-more selections, and drag-and-drop.
5. Leave **Remove watermarks** on (the default) to choose a cleaner, mask
   coverage, and output profile. Turn it off to skip detection and cleaning and
   send the selected source videos directly to NVIDIA Video Super Resolution.
   Choose the NVIDIA target and quality, and accept NVIDIA's terms when first
   required.
6. With removal on and NVIDIA off, each result is
   `<original-name>_clean.<source-format>` (or `.mkv` for a lossless master).
   With both on, the app also creates `*_clean_upscaled`. With removal off,
   NVIDIA is forced on and only `<original-name>_upscaled.mp4` is created, or
   `<original-name>_upscaled.mkv` for an MKV source. All original inputs remain
   untouched. The page lists the permanent output folder; no combined results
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

**Mask coverage** is independent of the cleaning engine. Standard is
recommended. Conservative reconstructs less source area but can leave faint
edges; Wider uses a larger stabilized mask for stubborn remnants and may
reconstruct more genuine image detail. Every preset prevents an isolated
detection from spreading across a shot and refuses to bridge unsupported long
gaps or scene changes.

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

## Optional NVIDIA Video Super Resolution | 可选 NVIDIA 视频超分辨率

NVIDIA Video Super Resolution is an upscaler, not a watermark-removal engine.
It can run after cleaning or directly from the selected source videos when the
default-on **Remove watermarks** toggle is disabled. It runs inside this
portable PyTorch/Gradio app; **ComfyUI is not required**. Both modes require
NVIDIA CUDA and pass through the same first-use terms gate. The initial
integration supports
constant-frame-rate, unrotated, square-pixel SDR 8-bit input. HDR/10-bit, VFR,
rotated, and anamorphic sources are skipped rather than silently converted or
warped. Accepted inputs use an explicit source-aware color range and conversion
matrix through the RGB pipeline.

Before first use, the user must explicitly accept the
[NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/),
[AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/),
and [Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/).
The app then downloads and verifies the pinned official
[`nvidia-vfx` 0.1.0.1](https://pypi.org/project/nvidia-vfx/) wheel: about
468 MiB downloaded and 793 MiB installed under `user_data`. Neither portable
ZIP redistributes NVIDIA's wheel, DLLs, or models.

Choose an aspect-preserving FHD, QHD, or UHD envelope, or 1.5x, 2x, 3x, or 4x.
UHD is the default; 4x is the maximum. Clean High is the recommended default
for clean video, Clean Ultra favors detail, and Compressed enables artifact
suppression. If a target envelope would downscale, the input is left untouched
and the derivative is skipped.

The mode matrix is:

| Remove watermarks | NVIDIA VSR | Files created |
| --- | --- | --- |
| On (default) | None | `*_clean` |
| On (default) | Enabled | `*_clean` plus `*_clean_upscaled` |
| Off | Automatically enabled | `*_upscaled` only, from the untouched source |

With removal on, the batch runs in two phases: every video is cleaned
sequentially and each `*_clean` master appears immediately; then the detector
and cleaner are fully unloaded and one isolated NVIDIA VFX subprocess produces
the `*_clean_upscaled` derivatives. With removal off, detection and cleaning
are skipped entirely, any model cached by a prior batch is released, and the
same isolated worker receives the original inputs and produces only
`*_upscaled` derivatives. Periodic elapsed-time updates keep long items visibly
active between progress events. Process exit releases the NVIDIA CUDA context.

Neither clean masters nor original sources are replaced. They remain available
if the upscale is skipped, cancelled, or fails. The app makes a best-effort
attempt to remux compatible audio, subtitle/data streams, chapters, and
metadata where the output container permits; unsupported streams can be
omitted with a warning.

**Stop current batch** sends its cancellation signal outside the GPU queue.
During NVIDIA upscaling, the supervisor checks it about every 0.25 seconds and
terminates the worker process tree while retaining completed outputs and all
original inputs. A currently running cleaner or verified download stops
cooperatively at its next safe point.

Video Super Resolution can invent plausible texture but cannot recover detail absent from the
source. The derivative also uses a high-quality **lossy H.264** encode. Retain
the original source and, when removal is enabled, `*_clean`—preferably an FFV1
lossless master when storage allows—for archive/editing. Inspect faces, text,
thin lines, and fast motion. This option improves presentation, not
watermark-removal accuracy. An upscaled `.mkv` derivative still contains lossy
H.264 video; MKV does not make it lossless.

The NVIDIA Python API is called per frame, so this integration does not claim
temporal awareness. See the official
[Python API](https://docs.nvidia.com/maxine/vfx-python/latest/api.html) and
[filter documentation](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html).

NVIDIA Video Super Resolution 是放大器，并不是水印移除引擎。它既可在清理后
运行，也可在关闭默认开启的 **移除水印** 开关后直接处理所选源视频。它直接在
便携 PyTorch/Gradio 应用中运行，不需要 ComfyUI。两种模式都需要 NVIDIA CUDA，
并使用相同的首次条款门槛；接受上述 NVIDIA 条款后，约 468 MiB 的官方固定
wheel 会下载到 `user_data`（安装后约 793 MiB）。

可选择保持宽高比的 FHD、QHD、UHD 或 1.5x、2x、3x、4x；默认 UHD，最高 4x。
Clean High 为干净视频的推荐默认值；Clean Ultra 偏重细节；Compressed 抑制压缩
伪影。移除开启而 NVIDIA 关闭时只生成 `*_clean`；两者都开启时还生成
`*_clean_upscaled`。移除关闭时会自动启用 NVIDIA，完全跳过检测和清理，并只从
未改动的源文件生成 `*_upscaled`。应用在 NVIDIA 阶段前会卸载之前缓存的模型，
再由一个隔离的 NVIDIA VFX 子进程处理。页面会定期显示已用时间，避免看起来像
卡死；子进程退出即释放其 CUDA 上下文。

原始文件和清理母版都不会被覆盖。放大被跳过、取消或失败时，它们仍会保留；
在输出容器允许的范围内，应用会尽力重封装兼容的音频、字幕/数据流、章节和
元数据，不兼容的流可能会在警告后省略。

随界面语言本地化的 **Stop current batch** 会从 GPU 队列之外直接发送取消信号。
NVIDIA 放大期间，监督器约每 0.25 秒检查一次并终止整个工作进程树，同时保留已经
完成的输出和所有原始输入。当前正在运行的清理器或经过校验的下载会在下一个
安全点协作停止。

Video Super Resolution 只能推测看似合理的细节，无法找回源视频中不存在的信息；
衍生视频也使用高质量但**有损的 H.264** 编码。请始终保留原始源文件；开启移除时
还应保留 `*_clean`（存储允许时最好选择 FFV1 无损母版）用于归档和编辑，并检查
人脸、文字、细线和快速运动。该选项改善观感，不会提高水印移除本身的准确度。
`*_clean_upscaled.mkv` 和 `*_upscaled.mkv` 中的 MKV 都只是容器，并不代表放大
衍生视频是无损的。

## Output quality | 输出质量

- **High quality — recommended:** NVENC P7/CQ16 with full-resolution encoder
  analysis and no upscale during the cleaning encode. NVIDIA VFX is a separate
  optional post-process. H.264 remains lossy; x264 is used if NVENC is
  unavailable.
- **Balanced:** smaller/faster P6/CQ18 output.
- **Lossless master:** FFV1/MKV without another lossy video generation. Files
  are very large and require an FFV1-capable player or editor.
- If no watermark is detected, the source is copied without re-encoding.
  Compatible source audio is also copied bit-for-bit; AAC is only a fallback.

- **高质量（推荐）：** 使用 NVENC P7/CQ16 和全分辨率编码分析，清理编码本身不会
  放大视频；NVIDIA VFX 是独立的可选后处理。H.264 仍为有损编码，NVENC 不可用时
  回退到 x264。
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
ProPainter/DiffuEraser packs remain on demand. The NVIDIA VFX runtime is never
redistributed in either portable archive and remains a user-accepted first-use
download:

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
**完整离线版**；ProPainter 与 DiffuEraser 仍按需下载。NVIDIA VFX 不会在任一
portable ZIP 中重新分发，必须由用户接受条款后首次下载。完整离线版有数 GB，
可能超过 GitHub 的单文件上传限制。
