# FrameMend Portable — One-Click Windows | Windows 一键便携版

> **v0.1.1 — account migration only:** the canonical repository is [CodaLilitari/framemend-portable](https://github.com/CodaLilitari/framemend-portable).
> The maintainer reports restrictions on both GitHub accounts. The links below identify intended release assets; they do not prove publication or public access.
> Existing packages do not switch accounts automatically. Use a verified ZIP in a fresh folder and retain the old installation; see [manual migration](docs/account-migration.md). A locally supplied package can be installed without public GitHub access, but first-launch component downloads still need network access.
> Processing code and dependencies are unchanged. The v0.1.0 test evidence and RC.14 screenshots are historical; no new GPU test is claimed.
> [FrameMend-Portable-Windows-CUDA-v0.1.1.zip](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip) · [SHA-256](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256)
>
> **v0.1.1 — 仅迁移账号：** 正式仓库为 [CodaLilitari/framemend-portable](https://github.com/CodaLilitari/framemend-portable)。
> 维护者报告两个 GitHub 账号均受到限制。下方链接标识计划使用的发行文件，不证明已发布或可公开访问。
> 旧安装包不会自动切换账号。请将已验证的 ZIP 解压到新文件夹，并保留旧安装；参阅[手动迁移说明](docs/account-migration.md)。本地提供的安装包不依赖 GitHub 的公开访问状态，但首次启动下载组件仍需网络连接。
> 处理代码与依赖不变。v0.1.0 测试证据及 RC.14 截图属于历史记录，不表示进行了新的 GPU 测试。

> **Modification notice:** This guide was modified from
> [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> by the FrameMend Portable fork; see [CHANGELOG.md](CHANGELOG.md).
>
> **v0.1.1 stable release identity / v0.1.1 稳定版本标识:** the release tag is
> `windows-cuda-v0.1.1`, with
> `FrameMend-Portable-Windows-CUDA-v0.1.1.zip` and its adjacent
> `.zip.sha256` as the only eligible public binary assets. This guide does not
> by itself prove current availability; verify the immutable release record and
> checksum on the Releases page. The bounded
> evidence and its limits are in the
> [v0.1.0 release notes](docs/release-notes/windows-cuda-v0.1.0.md).
> 稳定版标签为 `windows-cuda-v0.1.1`，允许公开的二进制文件仅包括
> `FrameMend-Portable-Windows-CUDA-v0.1.1.zip` 及相邻的
> `.zip.sha256`。本指南本身不能证明文件当前可用；请在 Releases 页面核对不可变
> 发行记录与校验和。验证范围与限制记录在
> [v0.1.0 发行说明](docs/release-notes/windows-cuda-v0.1.0.md)中。
>
> **Technical license warning / 技术许可证警告:** the audit contains 11
> unverified entries, including E2FGVI/FuseFormer provenance and unresolved
> detector- and PCM-weight rights. This is not legal advice, and v0.1.1 is not
> represented as fully license-cleared. Acknowledgment is not permission or a
> license grant. 审计中有 11 个未验证条目，包括 E2FGVI/FuseFormer 来源以及
> 尚未解决的检测器和 PCM 权重权利；这不是法律意见，也不表示 v0.1.1 已获得完整
> 法律许可。确认警告不会授予许可或权限。

**Languages:** [English](README.md) · [Русский](README-ru.md) ·
[Українська](README-uk.md) · [Deutsch](README-de.md) ·
[Chahta Anumpa](README-cho.md) · [简体中文](README-zh.md) ·
[繁體中文](README-zh-Hant.md) · [日本語](README-ja.md) ·
[한국어](README-ko.md) · [Español — Latinoamérica](README-es-419.md) ·
[Português — Brasil](README-pt-BR.md) · [Français](README-fr.md) ·
[ไทย](README-th.md) · [Tiếng Việt](README-vi.md)

**More documentation:** [Windows quick start](docs/windows-quick-start.md) ·
[CLI reference](docs/cli-reference.md) ·
[Developer guide](docs/developer-guide.md) ·
[v0.1.0 release notes](docs/release-notes/windows-cuda-v0.1.0.md)

FrameMend Portable is an independent Windows-portable Sora watermark remover
fork of
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
by linkedlist771. It is optimized for NVIDIA GeForce RTX GPUs with CUDA
acceleration and expanded temporal cleanup. It is not affiliated with or
endorsed by linkedlist771, OpenAI, or NVIDIA. The original project attribution
and Apache-2.0 license are preserved, and this fork's enhancements are credited
to Andrei Pemberton and the project's AI collaborator Coda Lilitari. The source publication account is now [CodaLilitari](https://github.com/CodaLilitari).
v0.1.1 changes the package/account identity only; see the
[manual migration note](docs/account-migration.md). Original credit is unchanged.

This fork has its own self-bootstrapping Windows launcher. The old upstream
Google Drive and Baidu packages are historical and do not contain this fork's
streaming batch queue, fourteen selectable Web UI locales, four cleaning engines,
scene/track-safe temporal processing, optional NVIDIA VFX same-resolution
cleanup and upscaling, interrupted-batch recovery, RTX 50-series runtime,
source-preserving output profiles, or portability hardening developed by
Andrei Pemberton with AI collaborator Coda Lilitari.

FrameMend Portable 是 linkedlist771 创建的
[SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
的独立 Windows 便携 Sora 水印移除分支，针对 NVIDIA GeForce RTX GPU 与 CUDA
加速进行了优化，并提供扩展的时序清理功能。本项目与 linkedlist771、OpenAI 或
NVIDIA 均无隶属关系，也未获得其认可或背书。项目保留原作者署名和 Apache-2.0
许可证；分支增强功能由 Andrei Pemberton 与 AI 合作者 Coda Lilitari 共同开发。FrameMend
的正式仓库账号为 [CodaLilitari](https://github.com/CodaLilitari)，原作者与协作署名保持不变。
账号受限与发行文件可用性须分别核实；v0.1.1 仅迁移包与账号标识，详见[手动迁移说明](docs/account-migration.md)。

本分支提供独立的 Windows 自举启动器。旧版 Google Drive 和百度网盘压缩包不包含本分支的
流式批处理、十四种可选网页界面语言、四种修复引擎、场景/轨迹安全时序处理、可选 NVIDIA VFX
后处理、RTX 50 系显卡运行时和便携性修复，
因此不再推荐。

## Download | 下载

Verify the stable release on the Releases page, then use the canonical
`FrameMend-Portable-Windows-CUDA-v0.1.1.zip`
and adjacent
`.zip.sha256`.
Those URLs do not by themselves prove that the files are available. Do not use
GitHub's automatically generated source archives.

请先在
[FrameMend Portable Releases 页面](https://github.com/CodaLilitari/framemend-portable/releases)
验证稳定发行记录，再下载 v0.1.1 启动文件
`FrameMend-Portable-Windows-CUDA-v0.1.1.zip` 及相邻的 `.zip.sha256`。
上述链接本身不能证明文件可用；请核对不可变发行记录和校验和。不要使用 GitHub 自动生成的源码压缩包。

The recommended **starter ZIP** contains only the application and its verified
bootstrap metadata. On first launch, `run.bat` downloads and installs verified
**CPython 3.13.15** and **pip 26.2.1**, the pinned **PyTorch 2.13.0+cu130** and
TorchVision 0.28.0+cu130 private runtime, and retained stable FFmpeg
`n8.1.2-34-g9b6c8969e0` inside the extracted folder.
Detector and cleaning-model weights download only when first needed.
The optional NVIDIA VFX runtime downloads only after explicit acceptance of
NVIDIA's separate terms. Nothing is installed system-wide, and Windows PowerShell
5.1 is sufficient.

The refreshed runtime also pins Gradio 6.25.0, FastAPI 0.141.1, Starlette
1.6.0, Pillow 12.3.0, Requests 2.34.2, and security-updated Diffusers 0.40.0.
Transformers 5.14.1 remains at the tested integration version. FFmpeg uses the
retained month-end stable build `n8.1.2-34-g9b6c8969e0`. If an application
update requires a private-runtime rebuild, the launcher preserves a valid
existing Gradio upload-cache hash seed so compatible interrupted-batch recovery
records remain verifiable; source-content checks are not relaxed.

推荐使用的**启动版 ZIP**只包含应用程序和经过验证的自举元数据。首次运行时，
`run.bat` 会在解压目录内下载并安装经过验证的 **CPython 3.13.15** 与 **pip
26.2.1**、固定的 **PyTorch 2.13.0+cu130** 和 TorchVision 0.28.0+cu130 私有
运行时，以及保留的稳定版 FFmpeg `n8.1.2-34-g9b6c8969e0`。
检测器和清理模型权重仅在首次需要时下载。不会在系统范围内安装任何内容。
可选 NVIDIA VFX 仅在明确接受 NVIDIA 条款后下载约 468 MiB。
Windows PowerShell 5.1 即可使用。

更新后的运行时还固定 Gradio 6.25.0、FastAPI 0.141.1、Starlette 1.6.0、
Pillow 12.3.0、Requests 2.34.2 和包含安全修复的 Diffusers 0.40.0；Transformers
5.14.1 保持经过验证的集成版本；FFmpeg 使用保留的月末稳定版 `n8.1.2-34-g9b6c8969e0`。
如果应用更新需要重建私有运行时，启动程序会保留
现有且有效的 Gradio 上传缓存哈希种子，使兼容的中断批次恢复记录继续可验证，同时
不会放宽源文件内容校验。

## Portable updates | 便携版更新

Historically, RC.12 was the first updater-enabled release. RC.11 and earlier
lacked the update checker, so that transition required a manual RC.12
installation. This is historical context, not the current installation
instruction. Normal CLI commands never show an update prompt and never apply
one implicitly.

RC.14 introduced the one-time manual clean-install boundary. The RC.12/RC.13
Windows PowerShell 5.1 checker mishandled GitHub responses containing multiple
releases and required the old versioned ZIP root. Install v0.1.1 at `C:\FM` and
keep the prior folder as rollback. Copy only finished user-owned outputs or
settings; do not merge `python`, `ffmpeg`, updater transactions, caches, or
pending recovery state. v0.1.1 retains RC.14's updater schema 2 and supports the fixed
`FM` root for later eligible automatic updates. After that clean installation,
`run.bat` can check before opening the Web UI; the prompt defaults to **No**,
and nothing is downloaded or installed without explicit agreement.

Offline use remains supported after the required components are installed. A
network timeout, API limit, malformed response, mutable GitHub release, digest
mismatch, or invalid archive does not block startup: FrameMend opens the
installed version and keeps a bounded local diagnostic. Automatic apply is
allowed only for an exact immutable release from the FrameMend fork whose
GitHub asset digest, internal `UPDATE_MANIFEST.json` inventory, and final
`launcher.dat` commit marker all agree.

Updates replace only managed application files. They do not delete or replace
`user_data/`, `models/`, `python/`, or `ffmpeg/`; completed outputs, pending
recovery manifests, logs, caches, downloaded models, optional NVIDIA runtime,
and the private Python/FFmpeg runtime remain in the extracted folder. The new
payload is staged and validated first, rollback copies are retained, and
`launcher.dat` is installed last before FrameMend reopens.

After an accepted application update, the launcher checks the exact private
runtime contract before importing Python or PyTorch or initializing CUDA. That
contract includes its schema, component versions, and the SHA-256 of the new
release's hash-locked dependency file. An exact match is reused. A stale or
different runtime is rebuilt from the new release lock, with the last committed
`python/` folder first moved to the fixed `.fmold` rollback folder. Exactly one
immediate previous generation is retained. The deterministic six-character
name preserves the verified Windows path budget, and an interrupted promotion
restores the committed `.fmold` generation on the next launch. Portable release
pins are authoritative; custom dependency environments belong to source
installations.

从历史上看，RC.12 是首个支持更新提示的版本；RC.11 及更早版本不含更新检查器，因此
当时的过渡需要手动安装 RC.12。这只是历史背景，不是当前的安装说明。普通 CLI 命令不会
弹出更新提示，也不会隐式安装更新。离线、超时、API 限制或验证失败都不会阻止当前版本
启动。更新仅替换受管理的应用文件，并保留 `user_data/`、`models/`、`python/`、`ffmpeg/`
以及输出、恢复记录、模型和私有运行时。只有不可变 GitHub 发行版、资产摘要、内部清单和
最终 `launcher.dat` 标记全部一致时，FrameMend 才会自动应用更新。

RC.14 引入了一次性手动全新安装边界。RC.12/RC.13 的 Windows PowerShell 5.1
检查器无法正确处理包含多个发行版的 GitHub 响应，并且只接受旧的带版本号 ZIP 根目录。
请把 v0.1.1 全新安装到 `C:\FM`，并保留旧目录作为回退。只复制明确需要的已完成
输出或设置；不要合并 `python`、`ffmpeg`、更新事务、缓存或待恢复批次状态。v0.1.1 保留 RC.14 的
更新器架构 2 会在后续符合条件的自动更新中使用固定的 `FM` 根目录。完成这次全新安装后，
`run.bat` 才会在打开网页界面前检查新版本；提示默认选择 **No（否）**，未经明确同意不会
下载或安装任何内容。

用户接受应用更新后，启动器会在导入 Python 或 PyTorch、以及初始化 CUDA 之前，检查
私有运行时的精确契约，其中包括架构版本、组件版本和新发行版哈希锁定依赖文件的
SHA-256。完全匹配的运行时会直接复用；过期或不匹配的运行时会根据新发行版锁定文件
重新构建，并先把最后一个已确认的 `python/` 目录移入固定回滚目录 `.fmold`。
FrameMend 只保留一个紧邻的上一代运行时；固定的六字符目录名可使已验证的 Windows
路径长度预算保持确定。如果切换运行时后、提交新标记前发生中断，下次启动会恢复已确认
的 `.fmold`。便携版发行包固定的依赖版本具有最终优先级；自定义依赖环境应通过源码安装
自行管理。

## Requirements | 要求

- 64-bit Windows 10 22H2 or Windows 11
- Internet access during the first launch
- A writable extracted folder
- A current NVIDIA driver for all temporal modes, CUDA-accelerated LaMa, and NVENC

LaMa has a slower CPU fallback. E2FGVI-HQ, ProPainter, and DiffuEraser require
a working NVIDIA CUDA GPU. Every NVIDIA VFX stage—same-resolution cleanup and
Video Super Resolution—also requires CUDA and Windows x64 with the bundled
CPython 3.13.15 runtime. It is configured for the fixed RTX 50-series portable
runtime. The CUDA Toolkit is not required. Do not install DiffuEraser's
upstream requirements over that runtime.

LaMa 可以使用较慢的 CPU 回退模式；三种时序引擎必须使用可用的 NVIDIA CUDA GPU。
所有 NVIDIA VFX 步骤（同分辨率清理与 Video Super Resolution）同样必须使用
CUDA、64 位 Windows 和内置 CPython 3.13.15。
私有运行时已经包含支持 CUDA 的 PyTorch，无需另行安装 CUDA Toolkit，也不要覆盖安装
DiffuEraser 上游固定的旧版 Torch。

## Usage | 使用方法

1. Extract the ZIP so the app is at **`C:\FM`**. The archive contains
   that one short top-level folder. Do not run it inside the ZIP.
2. Double-click **`C:\FM\run.bat`**.
3. Leave the first-launch window open while the verified private runtime,
   and FFmpeg are prepared. The selected detector and cleaning model are
   downloaded and verified when first used.
4. Select one or many videos in the local browser page. The **Browse and add
   videos** button supports Windows multi-select with Ctrl/Shift, repeated
   add-more selections, and drag-and-drop.
5. Leave **Remove watermarks** on to choose a cleaner, mask coverage, and
   output profile. Independently choose optional NVIDIA same-resolution
   **Denoise**, **Deblur**, or both, and independently enable upscaling.
   Watermark removal may be off for cleanup-only, upscale-only, or chained processing.
   A batch is rejected only when all processing is disabled.
6. If an NVIDIA stage is selected, choose each cleanup strength, the upscale
   target and model where applicable, and the output codec. When both cleanup
   effects are selected, FrameMend runs Denoise → Deblur → Upscale and warns
   about possible overprocessing. Accept NVIDIA's separate terms before first use.
7. Results appear one by one in the listed permanent output folder. Native
   `*_clean` masters are published and retained by default when watermark
   removal is enabled. Clear **Keep watermark-removed master** to remove only
   that generated file after the NVIDIA derivative validates and a fresh
   strong validation confirms the generated clean file is unchanged. A
   user-replaced or edited file is not deleted. Failure, cancellation, or fatal
   NVIDIA setup surfaces the retained validated clean fallback and keeps it
   recoverable; watermark-only jobs always keep their output. No combined
   results ZIP is created, and originals are never modified. 默认会同时保留原生
   `*_clean` 母版和 NVIDIA 衍生文件；取消 **保留去水印母版** 后，也只有在
   NVIDIA 衍生文件验证成功且一次新的强校验确认所生成的 `_clean` 文件未被更改时
   才会删除它。用户替换或编辑过的文件不会被删除。失败、取消或 NVIDIA 设置严重
   失败时，界面会明确显示已保留的已验证清理结果，并保持其可恢复状态。

Portable Web UI batches are stored under:

```text
<portable-folder>\user_data\gradio_outputs\
    b_YYYYMMDD_HHMMSS_xxxxxx\
```

The exact folder for the current batch is displayed in the page. 源码运行的
Web UI 默认使用 `<repository>\gradio_outputs\b_...\`，便携版则使用
`<portable-folder>\user_data\gradio_outputs\b_...\`。

Automatic output and upload paths are fitted to a conservative 220-UTF-16-unit
Windows budget before processing; source files are never renamed or modified.
自动生成的输出与上传路径会在处理前适配保守的 Windows 220 个 UTF-16 单位预算；
源文件不会被重命名或修改。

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
.\python\python.exe -m framemend.model_packs install propainter --accept-noncommercial
.\python\python.exe -m framemend.model_packs install diffueraser --accept-noncommercial
```

- **快速 — LaMa：**默认吞吐模式，可使用较慢的 CPU 回退。
- **时序质量 — E2FGVI-HQ：**使用相邻帧并需要 CUDA。
- **高质量 — ProPainter：**按需下载约 0.19 GiB 的非商业模型包。
- **实验性 — DiffuEraser：**在 ProPainter 之外增加约 8.86 GiB；16 GB GPU
  使用 CPU 分块卸载，速度极慢。本机尚未验证实际 CUDA 输出。

## Optional NVIDIA cleanup and upscaling | 可选 NVIDIA 清理与放大

RC.9 gives **Denoise**, **Deblur**, and **Upscale** independent controls.
Denoise and Deblur are each Off by default and each has its own Low (default),
Medium, High, or Ultra strength. They may be enabled separately or together.
Selecting both shows an advanced warning about texture loss, halos, ringing,
and overprocessing. Upscale is independently Off by default. Its target
defaults to UHD and also offers FHD, QHD, UHD, and 1.5x/2x/3x/4x without
warping the aspect ratio. The upscale model defaults to **Standard High**, with
Standard Ultra, Clean-source High, and Clean-source Ultra choices.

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
`user_data`. The public lean ZIP does not redistribute NVIDIA's wheel, DLLs,
or models.

| Processing | Output |
| --- | --- |
| Watermark only | `*_clean` |
| Direct Denoise / Deblur | `*_dn` / `*_db` |
| Direct Denoise + Deblur | `*_dn_db` |
| Direct upscale | `*_up` |
| Direct cleanup + upscale | `*_dn_up` / `*_db_up` |
| Direct Denoise + Deblur + upscale | `*_dn_db_up` |
| Watermark + cleanup | `*_clean_dn` / `*_clean_db` |
| Watermark + Denoise + Deblur | `*_clean_dn_db` |
| Watermark + upscale | `*_clean_up` |
| Watermark + one cleanup + upscale | `*_clean_dn_up` / `*_clean_db_up` |
| All four | `*_clean_dn_db_up` |

The compact suffix tokens are `_clean`, `_dn` (Denoise), `_db` (Deblur), and
`_up` (Upscale), always in processing order. 短后缀 `_clean`、`_dn`、`_db`
和 `_up` 依次表示去水印、降噪、去模糊和放大；旧恢复清单继续使用其中已经记录的
旧文件名。

With watermark removal on, native `*_clean` masters are published first and
retained by default. The visible retention option can omit only that generated
file after a validated NVIDIA derivative and a fresh strong validation confirms
it is unchanged. User-replaced or edited files are not deleted. Failure,
cancellation, or fatal NVIDIA setup surfaces the retained validated clean
fallback and keeps it recoverable; watermark-only jobs always keep their
output. 开启去水印时，只有在 NVIDIA 衍生文件验证成功且新的强校验确认生成的
`_clean` 文件未被更改后，才可按该选项删除它；用户替换或编辑过的文件不会被删除。
The remover is then
unloaded before one isolated NVIDIA worker starts. Each frame follows:

```text
decode → optional Denoise → optional Deblur → optional Upscale → one download/final encode
```

Denoise → Deblur → Upscale is a FrameMend engineering inference. NVIDIA
documents both cleanup effects as same-resolution operations and identifies
Deblur as useful before super resolution, but it does not prescribe the order
of the two cleanup effects. Deblurring noisy input may amplify artifacts.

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

The earlier two-effect implementation passed a bounded rc.8 hardware gate.
RC.9's new three-effect Denoise → Deblur → Upscale path separately passed its
[bounded RTX 5070 Ti matrix](docs/validation/rc9-rtx-5070-ti.md) on
2026-08-03. Three consecutive full-chain runs, cleanup-only modes, HEVC above
4096, cancellation and recovery, audio/cadence checks, worker exit, and VRAM
return completed without OOM or driver reset. Synthetic visual inspection
found visible edge smoothing and mild halo/ringing after the full chain, so it
remains an advanced, source-dependent option.

rc.9 将 NVIDIA 降噪、去模糊和放大拆分为独立控件。降噪与去模糊均默认关闭，
各自可选低（默认）、中、高、超高强度，也可以同时启用；同时启用时会提示纹理
损失、光晕、振铃和过度处理风险。放大也默认关闭，目标默认 UHD，另有 FHD、
QHD、UHD 和 1.5x/2x/3x/4x；放大模型默认 Standard High，另有 Standard
Ultra、Clean-source High 和 Clean-source Ultra。

编码器默认自动：输出两边都不超过 4096 时使用 H.264，任一边超过 4096 时使用
HEVC，任一边超过 8192 则拒绝。处理顺序为“解码→可选降噪→可选去模糊→
可选放大→一次最终编码”，不保存清理中间文件。此顺序是 FrameMend 的工程判断，
并非 NVIDIA 指定的双清理顺序。启用水印移除时始终先发布并保留原生
`*_clean`。NVIDIA 衍生视频即使封装为 MKV 也仍为有损视频。

选择任一 NVIDIA 步骤都会显示首次条款接受控件；官方固定运行时只下载到
`user_data`，不会包含在公共精简 ZIP 中。旧双效果实现曾通过 rc.8 有界硬件测试，
rc.9 新的“降噪→去模糊→放大”三效果路径也于 2026-08-03 单独通过
[RTX 5070 Ti 有界验证](docs/validation/rc9-rtx-5070-ti.md)。三次连续完整链路、
仅清理模式、4096 以上 HEVC、取消与恢复、音频/帧率检查、工作进程退出及显存回收
均在无 OOM 或驱动重置的情况下完成。完整链路在合成素材上出现了可见的边缘平滑
和轻微光晕/振铃，因此该组合仍是依赖源素材的高级选项。

## Interrupted-batch recovery | 中断批次恢复

The shared Web UI/CLI pipeline writes schema-3 `batch_state.json` atomically
after setup and each validated item or stage. It records exact settings, source
fingerprints, intended outputs, validations, failures, cancellation, and
pending work. On a later launch, **Recover interrupted batch** appears only
when a recoverable manifest exists. Resume is manual: it restores exact
settings, revalidates outputs, and retries only pending/interrupted work.
Dismiss marks the batch abandoned without deleting sources, outputs, logs, or
the manifest. Recoverable schema-1 and schema-2 manifests remain loadable and
upgrade atomically to schema 3 on the next write without losing completed
outputs. CLI users run
`framemend recover`.

Default/Web batch folders keep `batch_state.json` beside the outputs. Reused
CLI output destinations keep isolated records under
`.fm-b\<batch-id>.json`; list them with
`framemend recover --root <output-folder>`. Legacy
`processed_*\batch_state.json` and
`.framemend-batches\<batch-id>\batch_state.json` records remain readable in
place. 默认批次仍把 `batch_state.json` 放在输出旁；复用输出目录时，新恢复记录位于
`.fm-b\<batch-id>.json`，旧布局仍可原地读取。

New manifests bind every source to SHA-256. For older Web batches,
timestamp-only Gradio cache rewrites are accepted only after FrameMend proves
Gradio's persisted seeded content identity; arbitrary legacy paths, path or
size changes, and changed bytes remain rejected. The Web UI reports validation
and bounded errors, blocks duplicate Resume requests, and publishes only files
newly completed by that attempt.

网页界面与 CLI 的共用管线会原子写入架构 3 的 `batch_state.json`。下次启动时
仅在存在可恢复清单时显示 **恢复中断批次**；手动继续会恢复准确设置并只重试
未完成工作，忽略则只标记放弃，不会删除源文件、结果、日志或清单。可恢复的
架构 1 和架构 2 清单仍可读取，并会在下次写入时原子升级到架构 3，不丢失已完成输出。

## Supported CLI and Python pipeline | 支持的 CLI 与 Python 管线

Portable users run `framemend-cli.bat`; source users run `framemend` or
`python -m framemend`. The Web UI, CLI, and Python batch API all use
`framemend.pipeline`. CLI commands cover processing, recovery, diagnostics,
model status/install, license inspection, and the Web server. CLI help does not
load models, initialize CUDA, start Gradio, download files, or open a browser.
CLI batches default to
`user_data\cli_outputs\b_<timestamp>_<id>\`; `--output-dir` selects a
batch directory and `--output` requires exactly one resolved input.

便携版使用 `framemend-cli.bat`；源码版使用 `framemend` 或
`python -m framemend`。网页界面、CLI 与 Python 批处理 API 均使用
`framemend.pipeline`。rc.9 是一次干净的命名空间切换：不再提供旧 `sorawm`
导入兼容层、`SoraWM` 别名或 `SORAWM_*` 环境变量回退。

See the [complete CLI reference](docs/cli-reference.md) and
[developer guide](docs/developer-guide.md).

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
Ukrainian, German, modern Choctaw (Chahta Anumpa), Simplified Chinese,
Traditional Chinese, Japanese, Korean, Latin American Spanish, Brazilian
Portuguese, French, Thai, and Vietnamese. These are the fourteen selectable in-app locales; the
two Chinese variants are selected explicitly rather than inferred from the
browser. OpenAI's [Sora 2 launch page](https://openai.com/index/sora-2/)
documents the initial United States/Canada rollout but does not publish
country-by-country popularity figures.
[Independent reporting on the historical Android launch](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/)
names the United States, Canada, Japan, South Korea, Taiwan, Thailand, and
Vietnam; this is not a statement of current service availability. OpenAI
publishes official Sora 2
information in
[Japanese](https://openai.com/ja-JP/index/sora-2/),
[Korean](https://openai.com/ko-KR/index/sora-2/),
[Latin American Spanish](https://openai.com/es-419/index/sora-2/),
[Brazilian Portuguese](https://openai.com/pt-BR/index/sora-2/),
[French](https://openai.com/fr-FR/index/sora-2/),
[Thai](https://openai.com/th-TH/index/sora-2/), and
[Vietnamese](https://openai.com/vi-VN/index/sora-2/). This locale set serves
launch-market and broader audience coverage; it is not a verified popularity
ranking or evidence of availability, endorsement, or country rollout. Those
localized OpenAI pages now state that the original Sora experience was
discontinued on April 26, 2026, so they do not establish current product
availability.

语言选择器默认使用英语，并提供俄语、乌克兰语、德语、现代乔克托语、简体中文、
繁体中文、日语、韩语、拉丁美洲西班牙语、巴西葡萄牙语、法语、泰语和越南语，
共十四种应用内语言。
两个中文变体由用户明确选择，不会根据浏览器自动推断。OpenAI 未发布按国家划分的
Sora 2 流行度数据；其
[Sora 2 发布页面](https://openai.com/index/sora-2/)仅说明初期在美国和加拿大推出。
[关于历史 Android 版发布的独立报道](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/)
列出美国、加拿大、日本、韩国、台湾、泰国和越南；这并不表示服务当前仍在这些地区可用。
OpenAI 还发布了
[日语](https://openai.com/ja-JP/index/sora-2/)、
[韩语](https://openai.com/ko-KR/index/sora-2/)、
[拉丁美洲西班牙语](https://openai.com/es-419/index/sora-2/)、
[巴西葡萄牙语](https://openai.com/pt-BR/index/sora-2/)、
[法语](https://openai.com/fr-FR/index/sora-2/)、
[泰语](https://openai.com/th-TH/index/sora-2/)和
[越南语](https://openai.com/vi-VN/index/sora-2/)的 Sora 2 本地化信息。此语言集合
用于覆盖发布市场及更广泛的受众，并非经验证的流行度排名，也不是可用性、认可或
特定国家发布的证据。这些 OpenAI 本地化页面现在注明，原版 Sora 体验已于 2026 年
4 月 26 日停止服务，因此不能用来证明产品目前可用。

## Maintainer builds | 维护者构建

The builder now creates the small first-run **starter** package by default:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

For v0.1.1 the clean starter stage also receives schema-6
`PORTABLE_BUILD.json`, strict `UPDATE_MANIFEST.json` file hashes/sizes, and the
manifest-bound `launcher.dat` commit marker. The archive creator recomputes
that inventory and refuses a missing updater script, private runtime/model
payload, extra or changed managed file, or inconsistent version/tag/source
identity.

For local developer testing only, the explicit **FullOffline** mode can
preassemble the private runtime, FFmpeg, and three core model files. Optional
ProPainter/DiffuEraser packs remain on demand. NVIDIA VFX remains a
user-accepted first-use download:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

**FullOffline is developer-local tooling only and must not be uploaded by
release scripts or CI.** The v0.1.1 public boundary is only the lean starter ZIP
and its SHA-256 file, pending FFmpeg corresponding-source handling, a runtime
SBOM, Microsoft DLL redistribution rights, and resolution of all model-license
entries.

构建脚本默认创建体积较小、首次运行时自举的**启动版**。仅在本地开发测试时，
可使用 `-FullOffline -RequireCuda` 创建包含私有运行时、FFmpeg 和三个核心模型
文件的完整离线版。**FullOffline 仅是开发者本地工具，发布脚本和 CI 不得上传。**
v0.1.1 的公开范围仅为精简启动 ZIP 及其 SHA-256。

## License audit boundary | 许可证审计边界

This is a technical compliance audit, not legal advice. The inventory contains
9 verified and 11 unverified entries. The upstream E2FGVI-HQ project/checkpoint
is treated under CC BY-NC 4.0, but the active adaptation includes
FuseFormer-derived source whose compared revision publishes no license.
Detector-weight rights remain unresolved. Ultralytics remains temporarily distributed under
AGPL-3.0 with its complete text and source location, but that does not resolve
the detector-weight rights. The pinned PCM weight repository declares no
license. LaMa/Big-LaMa and SpyNet/OpenMMLab code and weight provenance are
tracked separately; a code license is not automatically a weight license.
Acknowledging these warnings is not permission.

这是技术合规审计，不是法律意见。清单包含 9 个已验证和 11 个未验证条目。上游
E2FGVI-HQ 项目/权重按 CC BY-NC 4.0 处理，但当前适配包含来自 FuseFormer 的
代码，而所比对修订未发布许可证。检测器权重权利仍未解决。Ultralytics 暂按
AGPL-3.0 分发并附完整许可证文本和源码位置，但这不能解决检测器权重权利。固定的
PCM 权重仓库没有声明许可证。LaMa/Big-LaMa 与 SpyNet/OpenMMLab 的代码和权重
来源分别记录；代码许可证不能自动视为权重许可证。确认这些警告并不授予权限。

Review [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and
[THIRD_PARTY_COMPONENTS.json](THIRD_PARTY_COMPONENTS.json).
