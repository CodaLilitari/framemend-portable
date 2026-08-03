# FrameMend Portable — One-Click Windows | Windows 一键便携版

> **Modification notice:** This guide was modified from
> [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> by the FrameMend Portable fork; see [CHANGELOG.md](CHANGELOG.md).
>
> **Prerelease / 预发布版:** v0.1.0-rc.8 is the current FrameMend Portable
> Windows CUDA prerelease. Download the named starter ZIP and its SHA-256 file
> from Releases; do not use GitHub's automatically generated source-code
> archives. The bounded RTX 5070 Ti processing and recovery matrix passed on
> 2026-08-03; this is not a universal hardware or quality guarantee.
> v0.1.0-rc.8 是 FrameMend Portable 当前的 Windows CUDA 预发布版。请从
> Releases 下载指定的启动 ZIP 及其 SHA-256 文件；不要使用 GitHub 自动生成的
> “Source code”压缩包。RTX 5070 Ti 有界处理与恢复验证已于 2026-08-03 通过；
> 这并不代表对所有硬件兼容性或输出质量的普遍保证。

FrameMend Portable is an independent Windows-portable Sora watermark remover
fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. It is optimized for NVIDIA GeForce RTX GPUs with CUDA
acceleration and expanded temporal cleanup. It is not affiliated with or
endorsed by linkedlist771, OpenAI, or NVIDIA. The original project attribution
and Apache-2.0 license are preserved, and this fork's enhancements are credited
to Lilitari.

This fork has its own self-bootstrapping Windows launcher. The old upstream
Google Drive and Baidu packages are historical and do not contain this fork's
streaming batch queue, five selectable Web UI locales, four cleaning engines,
scene/track-safe temporal processing, optional NVIDIA VFX same-resolution
cleanup and upscaling, interrupted-batch recovery, RTX 50-series runtime,
source-preserving output profiles, or portability hardening by Lilitari.

FrameMend Portable 是 linkedlist771 创建的
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
的独立 Windows 便携 Sora 水印移除分支，针对 NVIDIA GeForce RTX GPU 与 CUDA
加速进行了优化，并提供扩展的时序清理功能。本项目与 linkedlist771、OpenAI 或
NVIDIA 均无隶属关系，也未获得其认可或背书。项目保留原作者署名和 Apache-2.0
许可证，分支增强功能归功于 Lilitari。

本分支提供独立的 Windows 自举启动器。旧版 Google Drive 和百度网盘压缩包不包含本分支的
流式批处理、五种可选网页界面语言、四种修复引擎、场景/轨迹安全时序处理、可选 NVIDIA VFX
后处理、RTX 50 系显卡运行时和便携性修复，
因此不再推荐。

## Download | 下载

[Download the lean Windows CUDA rc.8 starter ZIP](https://github.com/andreipemberton/framemend-portable/releases/download/windows-cuda-v0.1.0-rc.8/FrameMend-Portable-Windows-CUDA-v0.1.0-rc.8.zip)
· [SHA-256](https://github.com/andreipemberton/framemend-portable/releases/download/windows-cuda-v0.1.0-rc.8/FrameMend-Portable-Windows-CUDA-v0.1.0-rc.8.zip.sha256)

[下载精简版 Windows CUDA rc.8 启动 ZIP](https://github.com/andreipemberton/framemend-portable/releases/download/windows-cuda-v0.1.0-rc.8/FrameMend-Portable-Windows-CUDA-v0.1.0-rc.8.zip)
· [SHA-256](https://github.com/andreipemberton/framemend-portable/releases/download/windows-cuda-v0.1.0-rc.8/FrameMend-Portable-Windows-CUDA-v0.1.0-rc.8.zip.sha256)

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
a working NVIDIA CUDA GPU. Every NVIDIA VFX stage—same-resolution cleanup and
Video Super Resolution—also requires CUDA and Windows x64 with the bundled
CPython 3.12 runtime. It is configured for the fixed RTX 50-series portable
runtime. The CUDA Toolkit is not required. Do not install DiffuEraser's
upstream requirements over that runtime.

LaMa 可以使用较慢的 CPU 回退模式；三种时序引擎必须使用可用的 NVIDIA CUDA GPU。
所有 NVIDIA VFX 步骤（同分辨率清理与 Video Super Resolution）同样必须使用
CUDA、64 位 Windows 和内置 CPython 3.12。
私有运行时已经包含支持 CUDA 的 PyTorch，无需另行安装 CUDA Toolkit，也不要覆盖安装
DiffuEraser 上游固定的旧版 Torch。

## Usage | 使用方法

1. Download and fully extract the release starter ZIP. For the shortest paths,
   use a drive-root folder such as `C:\FrameMend-Portable\` or
   `D:\FrameMend-Portable\`. Do not run it inside the ZIP; a short local path
   avoids third-party cache/path problems without requiring the system-wide
   Windows long-path policy.
2. Double-click `run.bat`.
3. Leave the first-launch window open while the verified private runtime,
   and FFmpeg are prepared. The selected detector and cleaning model are
   downloaded and verified when first used.
4. Select one or many videos in the local browser page. The **Browse and add
   videos** button supports Windows multi-select with Ctrl/Shift, repeated
   add-more selections, and drag-and-drop.
5. Leave **Remove watermarks** on to choose a cleaner, mask coverage, and
   output profile. Independently choose optional NVIDIA same-resolution
   **Denoise** or **Deblur**, and independently enable upscaling. Watermark
   removal may be off for cleanup-only, upscale-only, or chained processing.
   A batch is rejected only when all processing is disabled.
6. If an NVIDIA stage is selected, choose cleanup strength, upscale target and
   model where applicable, and output codec. Accept NVIDIA's separate terms
   before the first use.
7. Results appear one by one in the listed permanent output folder. Native
   `*_clean` masters are always published and retained when watermark removal
   is enabled. No combined results ZIP is created, and originals are never
   modified.

Portable Web UI batches are stored under:

```text
<portable-folder>\user_data\gradio_outputs\
    processed_YYYYMMDD_HHMMSS_xxxxxx\
```

The exact folder for the current batch is displayed in the page. 源码运行的
Web UI 默认使用 `<repository>\gradio_outputs\processed_...\`，便携版则使用
`<portable-folder>\user_data\gradio_outputs\processed_...\`。

首次准备完成后，Python、CUDA 库、FFmpeg、模型、缓存和输出都保存在解压目录内。
整个文件夹可以移动到其他目录或磁盘，无需安装系统 Python、Git、FFmpeg 或 CUDA Toolkit。

## Cleaning modes

- **Fast — LaMa** is the default and is intended for throughput.
- **Temporal Quality — E2FGVI-HQ** uses neighboring frames to reduce flicker
  and requires CUDA.
- **High Quality — ProPainter** is an optional on-demand ~0.19 GiB
  non-commercial model pack.
- **Experimental — DiffuEraser** uses ProPainter as a prior and adds ~8.86 GiB
  (~9.05 GiB total). It uses CPU block offload on a 16 GB GPU and is extremely
  slow.

The selected model is reused while videos run sequentially through the batch
queue. Hard scene cuts and watermark-track jumps split temporal windows to
avoid cross-shot tearing. The DiffuEraser adapter remains experimental and
requires broader content validation.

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

## Optional NVIDIA cleanup and upscaling | 可选 NVIDIA 清理与放大

RC.8 has independent NVIDIA controls. **Cleanup** is Off by
default and offers same-resolution Denoise or Deblur; **Strength** defaults to
Low and also offers Medium, High, and Ultra. **Upscale** is independently Off
by default. Its target defaults to UHD and also offers FHD, QHD, UHD, and
1.5x/2x/3x/4x without warping the aspect ratio. The upscale model defaults to
**Standard High**, with Standard Ultra, Clean-source High, and Clean-source
Ultra choices.

**Codec** defaults to Auto: H.264 when both output dimensions are at most
4096, and HEVC when either dimension is above 4096. Explicit H.264 above 4096
is rejected with guidance, and any dimension above 8192 is rejected. A
successful NVENC preflight uses the matching H.264/HEVC encoder; otherwise the
console and log visibly report the matching x264/x265 fallback.

Every NVIDIA stage requires a working CUDA-capable NVIDIA GeForce RTX GPU and
compatible current driver. It runs inside this portable PyTorch/Gradio app;
**ComfyUI is not required**. Selecting cleanup or upscaling shows the
first-use terms gate. The user must explicitly accept the
[NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/),
[AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/),
and [Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/).
The app then downloads and verifies the pinned official
[`nvidia-vfx` 0.1.0.1](https://pypi.org/project/nvidia-vfx/) wheel under
`user_data`. Neither portable ZIP redistributes NVIDIA's wheel, DLLs, or
models.

| Processing | Output |
| --- | --- |
| Watermark only | `*_clean` |
| Direct Denoise / Deblur | `*_denoised` / `*_deblurred` |
| Direct upscale | `*_upscaled` |
| Direct cleanup + upscale | `*_denoised_upscaled` / `*_deblurred_upscaled` |
| Watermark + cleanup | `*_clean_denoised` / `*_clean_deblurred` |
| Watermark + upscale | `*_clean_upscaled` |
| All three | `*_clean_denoised_upscaled` / `*_clean_deblurred_upscaled` |

With watermark removal on, native `*_clean` masters are published first and
always retained. The remover is then unloaded before one isolated NVIDIA
worker starts. Each frame follows:

```text
decode → optional same-resolution cleanup → optional upscale → one download/final encode
```

No cleanup intermediate is saved when upscaling follows it. With watermark
removal off, the unchanged source goes directly to the selected NVIDIA stage
or stages. Only a batch with every processing stage disabled is rejected.
Completed outputs and native masters remain if later work is cancelled or
fails. NVIDIA derivatives are **lossy** even in MKV; compatible audio,
metadata, chapters, and ancillary streams are preserved where possible.

The initial integration supports constant-frame-rate, unrotated, square-pixel
SDR 8-bit input. HDR/10-bit, VFR, rotated, and anamorphic sources are skipped
rather than silently changed. The API is called per frame and is not described
as temporally aware. Video Super Resolution may invent plausible detail; keep
the original and any native `*_clean` master, and inspect faces, text, thin
lines, fast motion, oversmoothing, and ringing.

Combined cleanup-plus-upscale passed the bounded rc.8 hardware gate on
2026-08-03. Three consecutive RTX 5070 Ti invocations completed without OOM or
driver reset and reported 14.62 GiB free VRAM after both effects loaded. The
cleanup-only, upscale-only, chained, Auto HEVC above 4096, three-video batch,
cancellation, recovery, media-preservation, worker-exit, and VRAM-release
checks also passed. Denoise Low softened a high-frequency checker fixture, so
Cleanup remains Off by default and users should inspect cleanup derivatives.

rc.8 将 NVIDIA 清理与放大拆分为独立控件。清理默认关闭，可选同分辨率降噪或
去模糊；强度默认低，另有中、高、超高。放大也默认关闭，目标默认 UHD，另有
FHD、QHD、UHD 和 1.5x/2x/3x/4x；放大模型默认 Standard High，另有 Standard
Ultra、Clean-source High 和 Clean-source Ultra。

编码器默认自动：输出两边都不超过 4096 时使用 H.264，任一边超过 4096 时使用
HEVC，任一边超过 8192 则拒绝。清理后继续放大时按“解码→同分辨率清理→放大→
一次最终编码”执行，不保存清理中间文件。启用水印移除时始终先发布并保留原生
`*_clean`。NVIDIA 衍生视频即使封装为 MKV 也仍为有损视频。

选择任一 NVIDIA 步骤都会显示首次条款接受控件；官方固定运行时只下载到
`user_data`，不会包含在便携 ZIP 中。清理加放大组合已于 2026-08-03 通过 rc.8
有界验证：RTX 5070 Ti 连续三次运行均无 OOM/驱动重置，双效果加载后仍有
14.62 GiB 驱动报告可用显存。低强度降噪会柔化高频棋盘纹理，因此清理仍默认关闭，
建议逐一检查清理后的输出。

## Interrupted-batch recovery | 中断批次恢复

The Web UI writes `batch_state.json` atomically after setup and each validated
item or stage. It records exact settings, source fingerprints, intended
outputs, validations, failures, cancellation, and pending work. On a later
launch, **Recover interrupted batch** appears only when a recoverable manifest
exists. Resume is manual: it restores exact settings, revalidates outputs, and
retries only pending/interrupted work. Dismiss marks the batch abandoned
without deleting sources, outputs, logs, or the manifest.

网页界面会原子写入 `batch_state.json`。下次启动时仅在存在可恢复清单时显示
**恢复中断批次**；手动继续会恢复准确设置并只重试未完成工作，忽略则只标记放弃，
不会删除源文件、结果、日志或清单。

## Output quality | 输出质量

- **High quality — recommended:** NVENC P7/CQ16 with full-resolution encoder
  analysis and no upscale during the watermark-removal encode. Optional NVIDIA
  processing uses one separate final H.264/HEVC encode. The
  watermark-removal H.264 profile remains lossy; x264 is used if its NVENC
  preflight fails.
- **Balanced:** smaller/faster P6/CQ18 output.
- **Lossless master:** FFV1/MKV without another lossy video generation. Files
  are very large and require an FFV1-capable player or editor.
- If no watermark is detected, the source is copied without re-encoding.
  Compatible source audio is also copied bit-for-bit; AAC is only a fallback.

- **高质量（推荐）：** 使用 NVENC P7/CQ16 和全分辨率编码分析；水印移除编码
  本身不会放大视频。可选 NVIDIA 处理使用一次独立的最终 H.264/HEVC 编码。
  水印移除的 H.264 仍为有损编码，其 NVENC 预检失败时回退到 x264。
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
