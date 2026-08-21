# FrameMend Portable

**面向 Windows 的 Sora 水印移除工具——独立便携分支，针对 NVIDIA GeForce RTX
GPU 与 CUDA 加速优化，并提供扩展的时序清理功能。**

> **RC.14 预发行版本标识：** v0.1.0-rc.14 是 FrameMend Portable 的 Windows
> CUDA 预发行版本。允许公开的二进制文件仅包括指定的启动 ZIP 及其 SHA-256 文件。
> 本文档本身不能证明这些文件当前可用；请在 Releases 页面核对不可变发行记录和
> 校验和。请勿使用 GitHub 自动生成的“Source code”压缩包。
> 已完成验证的范围与限制记录在
> [RC.14 发行说明](docs/release-notes/windows-cuda-v0.1.0-rc.14.md)中；这些结果
> 不构成对所有硬件兼容性、稳定性或画质的普遍保证。
>
> **重要许可证提示：** rc.14 技术审计仍列有部分权重权利与再分发条件未解决。
> 这不是法律意见，本构建也不宣称已获得完整法律许可。明确确认警告只表示你已阅读
> 该警告，并不会授予许可、授权或其他权利。
>
> **修改声明：** 本 README 由 FrameMend Portable 分支基于
> [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> 修改；详细变更请参阅 [CHANGELOG.md](CHANGELOG.md)。

[English](README.md) | [Русский](README-ru.md) |
[Українська](README-uk.md) | [Deutsch](README-de.md) |
[Chahta Anumpa](README-cho.md) | **中文**

> **独立分支声明：** FrameMend Portable 是
> [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> 的独立分支。原项目由 **linkedlist771** 创建，并采用 Apache-2.0 许可证。
> 本项目与 linkedlist771、OpenAI 或 NVIDIA 均无隶属关系，也未获得其认可或背书。
>
> 本分支的 Windows 便携运行时、RTX 50 系 CUDA 优化、流式批处理队列、四种
> 修复引擎、扩展的场景/轨迹安全时序清理、可选 NVIDIA VFX 同分辨率清理与
> 放大、NVENC 和中断批次恢复机制由 **Andrei Pemberton**
> ([@andreipemberton](https://github.com/andreipemberton)) 与项目的 AI 合作者
> **Lilitari** 共同开发。Lilitari 仅以名称署名，并非 GitHub 账号或仓库所有者。

本项目使用 YOLO 检测移动的 Sora 水印，再对检测区域进行视频修复。请只处理你
拥有或获准修改的视频。

## 本分支的改进

- 双击 `run.bat` 即可启动，不依赖系统 Python、Git、FFmpeg 或 `PATH`
- CPython 3.13.15、PyTorch 2.13.0、TorchVision 0.28.0、CUDA 13.0、FFmpeg、
  模型、缓存和输出都保存在解压目录中
- 原生支持 RTX 50 系显卡的 `sm_120`
- 运行时安全更新同时固定 pip 26.2.1、Gradio 6.25.0、FastAPI 0.141.1、
  Starlette 1.6.0、Pillow 12.3.0 和 Requests 2.34.2，并升级到包含分片检查点
  索引路径验证的 Diffusers 0.40.0；Transformers 5.14.1 保持经过验证的集成版本；
  FFmpeg 使用长期保留的稳定版
  `n8.1.2-34-g9b6c8969e0`
- 下文所述的有界 DiffuEraser 测试已在 Diffusers 0.40.0 下重跑：RTX 5070 Ti
  通过了 22×264×264 合成 CUDA 探针，且遮罩外像素完全一致。这仅验证了最终运行时
  下的该有界探针，并不代表真实视频验证
- 支持点击浏览多选、重复追加选择和拖放多个视频
- 水印移除、NVIDIA 同分辨率降噪、去模糊和 NVIDIA 放大均为独立选项；只有所有
  处理步骤都关闭时才会拒绝批次
- NVIDIA 降噪与去模糊可分别开启，也可同时开启；同时开启时按
  降噪 → 去模糊 → 放大执行，并显示可能过度处理的警告
- 提供正式支持的命令行界面，与网页界面共用同一管线，可进行批处理、恢复、
  诊断、模型准备和许可证检查
- 网页界面可选择英语、俄语、乌克兰语、德语和现代乔克托语，默认英语
- 四种引擎：快速 LaMa、E2FGVI-HQ、可选 ProPainter 和实验性 DiffuEraser
- 可选 NVIDIA VFX 同分辨率降噪或去模糊，之后可继续执行 Video Super
  Resolution，并只进行一次最终编码；启用水印移除时始终保留原生 `*_clean`
- 在硬切镜头和水印轨迹跳变处拆分时序窗口，避免一个推理片段混入不同镜头或角落
- 可选均衡、高质量 H.264 和 FFV1/MKV 无损母版；NVENC 不可用时回退到 x264
- 未检测到水印时直接复制源文件，不重新编码；兼容音频也会逐比特复制
- Python、pip、FFmpeg 及三个模型文件均执行 SHA-256 校验和原子安装
- 音频合并失败时保留已成功清理的视频
- 原子写入 `batch_state.json`，并提供手动、本地化的中断批次恢复面板；架构 3
  会在下次写入时升级可恢复的架构 1 和架构 2 清单，不丢失已完成结果
- 默认只监听本机 `127.0.0.1`

## CUDA 要求

| 模式 | 要求 | 说明 |
|---|---|---|
| **LaMa（快速）** | 建议 NVIDIA CUDA，但不是强制 | 可使用 CPU，但速度会慢很多 |
| **E2FGVI-HQ（时序质量）** | **必须使用支持 CUDA 的 NVIDIA GPU 和驱动** | 已建立的时序方案；模型按需下载 |
| **ProPainter（高质量）** | **必须使用 NVIDIA CUDA** | 可选非商业模型包约 0.19 GiB |
| **DiffuEraser（实验性）** | **必须使用 NVIDIA CUDA** | 在 ProPainter 之外再增加约 8.86 GiB；极慢；RTX 5070 Ti 已通过一次有界的 22×264×264 合成 CUDA 测试，但不代表真实视频验证 |
| **NVIDIA 降噪/去模糊与 Video Super Resolution（可选）** | **必须使用 NVIDIA CUDA** | NVIDIA VFX 0.1.0.1；接受 NVIDIA 条款后首次下载约 468 MiB |
| **高质量输出** | 建议支持 NVENC 的 NVIDIA GPU/驱动 | P7/CQ16；不可用时自动使用 x264 |
| **无损母版** | 内置 CPU FFV1 编码器 | MKV 文件非常大，适合归档或后期编辑 |

引导程序将运行时固定为 **PyTorch 2.13.0+cu130** 与 TorchVision
0.28.0+cu130，并保留 `sm_120` 支持，因此不需要另行安装 CUDA Toolkit。
不要覆盖安装 DiffuEraser 上游 `requirements.txt`；其中固定的旧版 Torch 会破坏
已验证的 RTX 50 系运行路径。

更新后的私有运行时使用 **CPython 3.13.15** 与 **pip 26.2.1**。在经过验证的
运行时重建中，启动程序会保留现有且有效的 Gradio 上传缓存哈希种子，使中断批次
恢复仍能验证兼容的缓存文件，同时不会放宽源文件内容校验。

## Windows 一键便携使用

要求：64 位 Windows 10 22H2 或 Windows 11、首次启动可联网、可写入的解压目录。
E2FGVI-HQ 还需要可用的 NVIDIA CUDA GPU。

1. 请先在 Releases 页面验证该预发行版本，然后[下载指定的精简版 Windows CUDA 启动 ZIP](https://github.com/andreipemberton/framemend-portable/releases/download/windows-cuda-v0.1.0-rc.14/FrameMend-Portable-Windows-CUDA-v0.1.0-rc.14.zip)，
   并下载[对应的 SHA-256 文件](https://github.com/andreipemberton/framemend-portable/releases/download/windows-cuda-v0.1.0-rc.14/FrameMend-Portable-Windows-CUDA-v0.1.0-rc.14.zip.sha256)。
   这些指定网址本身不能证明文件可用；使用前请确认不可变发行记录并核对校验和。
2. 完整解压到普通文件夹。
3. 双击 **`run.bat`**。
4. 首次启动时保持窗口打开，等待私有运行时准备完成。
5. 浏览器打开后，可在同一个队列中选择单个视频或一批视频。

ZIP 文件名保留版本号，但内部只有 `FrameMend` 文件夹。请将它解压为
`C:\FrameMend`，不要直接在 ZIP 内运行程序。

小型启动 ZIP 有意不包含数 GiB 的运行时和模型。首次运行会下载并校验嵌入式
**CPython 3.13.15** 与 **pip 26.2.1**、哈希锁定的 **PyTorch
2.13.0+cu130** 和 TorchVision 0.28.0+cu130 wheel，以及固定版本 FFmpeg
`n8.1.2-34-g9b6c8969e0`。
检测器与模型包按需下载，并按精确大小和 SHA-256 校验。准备完成后，整个目录可以
移动到其他目录或磁盘，无需安装全局软件。
NVIDIA VFX 也不包含在启动 ZIP 中。明确接受 NVIDIA 的单独条款后，应用会下载并
校验官方固定版本 `nvidia-vfx` 0.1.0.1 wheel：下载约 **468 MiB**，安装到
`user_data` 后约 **793 MiB**。公开发布物只有精简启动 ZIP；其中不包含 NVIDIA
wheel、DLL、模型或本地 FullOffline 构建。

可变文件都保存在：

```text
models/       已校验的模型
user_data/    输出、缓存、日志、临时文件与上传文件
python/       私有 Python 和 CUDA 运行时
ffmpeg/       私有 FFmpeg 和 ffprobe
```

### 便携版更新

RC.12 是第一个支持更新的版本。RC.11 及更早版本不含更新程序，因此需要先从
Releases 页面手动下载并完整解压一次 RC.12。完成这次过渡后，`run.bat` 在启动
网页界面前每天至多检查一次是否有符合条件的新版本。更新提示是可选的，并默认选择
**否**；只有用户明确同意后才会开始下载和安装。普通 CLI 命令永远不会显示此提示，
也不会隐式安装更新。

> **RC.14 一次性全新安装边界：** RC.12 和 RC.13 的更新程序无法正确处理 GitHub
> 返回的多个发行版，并且要求旧的带版本号 ZIP 根目录。因此请将 RC.14 手动全新安装到
> `C:\FrameMend`，并保留原文件夹以便回退。只复制已完成的输出和所需设置；不要合并
> `python/`、`ffmpeg/`、更新事务、缓存或待处理的恢复状态。

自动更新只允许使用 `andreipemberton/framemend-portable` 中唯一确定、版本更新且
不可变的发行版。GitHub API 必须验证指定 ZIP 的 SHA-256；内部
`UPDATE_MANIFEST.json` 必须验证每个受管理文件的大小与 SHA-256，且
`launcher.dat` 必须绑定同一份清单。更新成功后 FrameMend 会重新打开。如果设备
离线、用户拒绝，或下载与验证的任何步骤失败，程序都会直接启动当前已安装版本，
不会阻塞使用。

更新只替换受管理的应用文件。`models/`、`python/`、`ffmpeg/` 与 `user_data/`
目录均会保留，其中包括输出、日志和中断批次的恢复数据。

用户接受应用更新后，启动器会在导入 Python 或 PyTorch、以及初始化 CUDA 之前，
检查私有运行时的精确契约，包括架构版本、组件版本和新发行版哈希锁定依赖文件的
SHA-256。完全匹配的运行时会直接复用；过期或不匹配的运行时会依据新发行版的锁定
文件重新构建，并先把最后一个已确认的 `python/` 目录移入固定回滚目录 `.fmold`。
FrameMend 只保留一个紧邻的上一代运行时；固定的六字符目录名可使已验证的 Windows
路径长度预算保持确定。如果安装在切换运行时之后、提交新运行时标记之前中断，下次
启动会恢复已验证的 `.fmold`。便携版发行包固定的依赖版本具有最终优先级；如需使用
自定义依赖版本，请采用源码安装并自行管理环境。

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

本地开发时，如需预装核心运行时、FFmpeg 与三个核心模型的完整离线包：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

构建器会在 `dist/` 下生成 ZIP、`.sha256` 校验文件与
`PORTABLE_BUILD.json`。

**FullOffline 仅供开发者在本机使用。** 发布脚本与 CI 不得把它作为公共资产
上传。在解决 FFmpeg 对应源码、运行时 SBOM、Microsoft DLL 权利与所有模型许可
之前，rc.14 的公开范围仅限精简启动 ZIP 及其 SHA-256。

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
.\python\python.exe -m framemend.model_packs install propainter --accept-noncommercial
```

### DiffuEraser（实验性）

DiffuEraser 在 ProPainter 先验结果上进行扩散细化。它自身再增加约
**8.86 GiB**，连同 ProPainter 共约 **9.05 GiB**。为了给 16 GB GPU 提供可行
路径，适配器采用原生分辨率受限 ROI、PyTorch SDPA 与分块 CPU 卸载；卸载会使
处理速度极慢。

```powershell
.\python\python.exe -m framemend.model_packs install diffueraser --accept-noncommercial
```

**验证状态：**清单、可续传下载、依赖隔离、片段边界与卸载接线有自动化测试。
在 Diffusers 0.40.0 下，RTX 5070 Ti 已在后端支持的最小 `>256` 裁剪尺寸上通过一次
有界合成 CUDA 推理：22 帧、264×264、两步 PCM。模型加载耗时 24.643 秒，推理耗时
19.186 秒。遮罩外像素完全一致；PyTorch 峰值分配/保留显存为
**5,716,349,440/5,989,466,112 字节**，拆卸后两个计数器均回到 33,554,432 字节。
驱动报告的总占用在探针前为 5,093 MiB，结束后为 4,969 MiB。这只是满足最小输入
条件的合成探针，不是对真实视频画质、时长或稳定性的代表性验证。DiffuEraser
仍属实验性功能，且速度极慢；如需可靠工作流程，请使用 E2FGVI-HQ 或 ProPainter。

## 可选 NVIDIA 清理与放大（rc.9）

rc.9 将 NVIDIA 降噪、去模糊与放大拆分为独立控件。所有步骤均直接在便携
PyTorch/Gradio 应用中运行，**不需要 ComfyUI**。每个 NVIDIA 步骤都需要
64 位 Windows、内置 CPython 3.13.15、支持 CUDA 的 NVIDIA GeForce RTX GPU 与
兼容的当前 NVIDIA 驱动。Studio 和 Game Ready 均可能正常工作；长时间创作
任务更保守地建议使用 Studio 驱动。

- **降噪：** 默认关闭；开启后有独立强度，默认低，另有中、高、超高。
- **去模糊：** 独立且默认关闭；同样可选低、中、高、超高强度。
- 两者可同时启用；界面会提示纹理损失、光晕与过度处理风险。
- **放大：** 默认关闭。
- **目标：** 默认 UHD；另有保持宽高比的 FHD、QHD、UHD 与
  1.5x/2x/3x/4x。
- **放大模型：** 默认 **Standard High**；另有 Standard Ultra、
  Clean-source High 与 Clean-source Ultra。
- **编码器：** 默认自动。输出两边均不超过 4096 像素时选择 H.264；任一边
  超过 4096 时选择 HEVC。显式 H.264 超过 4096 或任一边超过 8192 会被拒绝。

选择清理或放大后会显示 NVIDIA 条款接受控件。首次下载前必须明确接受
[NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/)、
[AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/)
和 [Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)。
之后应用只把官方 [`nvidia-vfx` 0.1.0.1](https://pypi.org/project/nvidia-vfx/)
下载并校验到 `user_data`；便携 ZIP 不分发 NVIDIA wheel、DLL 或模型。

| 处理方式 | 输出 |
| --- | --- |
| 仅移除水印 | `*_clean` |
| 直接降噪 / 去模糊 | `*_denoised` / `*_deblurred` |
| 同时直接降噪和去模糊 | `*_denoised_deblurred` |
| 直接放大 | `*_upscaled` |
| 直接清理 + 放大 | `*_denoised_upscaled` / `*_deblurred_upscaled` |
| 两种直接清理 + 放大 | `*_denoised_deblurred_upscaled` |
| 水印 + 清理 | `*_clean_denoised` / `*_clean_deblurred` |
| 水印 + 两种清理 | `*_clean_denoised_deblurred` |
| 水印 + 放大 | `*_clean_upscaled` |
| 水印 + 一种清理 + 放大 | `*_clean_denoised_upscaled` / `*_clean_deblurred_upscaled` |
| 四个步骤全部启用 | `*_clean_denoised_deblurred_upscaled` |

启用水印移除时，先逐个处理全部视频并立即发布原生 `*_clean` 母版，然后完全
卸载检测器和修复模型，再启动一个隔离的 NVIDIA 工作进程。每帧严格按以下顺序：

```text
解码 → 可选降噪 → 可选去模糊 → 可选放大 → 一次下载/最终编码
```

**降噪 → 去模糊 → 放大** 是 FrameMend 的工程判断：NVIDIA 说明两种清理均保持
分辨率不变，并指出去模糊可用于 super resolution 之前，但没有规定两种清理的
具体先后顺序。对有噪声素材进行去模糊可能放大伪影；同时开启两者时请格外检查结果。

因此清理后继续放大时不会保存清理中间文件。启用水印移除时始终保留原生
`*_clean`。关闭移除时，工作进程直接接收未改动的源视频。只有水印移除、NVIDIA
清理和放大全部关闭时才拒绝任务。

通过预检后会使用匹配的 H.264 或 HEVC NVENC；HEVC MP4 带 `hvc1` 标签。
NVENC 预检失败时，控制台和日志会明确报告 x264 或 x265 回退。NVIDIA 衍生视频
即使封装为 MKV 也仍是**有损**的；在容器允许时保留兼容音频、元数据、章节和
附加流。

Video Super Resolution 可能生成合理但非原始的细节，无法找回源视频中不存在的
信息。API 逐帧调用，本集成不宣称时序感知。请保留原视频以及启用移除时的原生
`*_clean`，并检查人脸、文字、细线、快速运动、过度平滑和振铃。

当前首先支持恒定帧率、无旋转、方形像素的 8 位 SDR；HDR/10 位、VFR、带旋转及
非方形像素源会被跳过，而不是被静默改变。

旧的双效果清理加放大链路已于 2026-08-03 通过 rc.8 有界硬件验证。RTX 5070 Ti 连续三次
运行均无 OOM 或驱动重置；双效果加载后，驱动报告仍有 14.62 GiB 可用显存。
Denoise Low 会明显柔化高频棋盘测试纹理，因此清理仍默认关闭，建议逐一检查输出。
rc.9 新三效果链也单独通过了
[RTX 5070 Ti 有界验证](docs/validation/rc9-rtx-5070-ti.md)：三次连续完整链路、
仅清理模式、4096 以上 HEVC、取消与恢复、音频同步、工作进程退出及显存回收均在
无 OOM 或驱动重置的情况下完成。完整链路在合成素材上出现了可见的边缘平滑和轻微
光晕/振铃，因此该组合仍是依赖源素材的高级选项。

## 输出质量

网页界面默认使用高质量模式：在 CUDA 系统上采用 NVENC P7、CQ16 和全分辨率
多遍分析，不设置由源码率推导的上限。清理母版编码本身不会缩放或放大画面；
可选 NVIDIA VFX 处理使用一次独立的最终 H.264/HEVC 编码。水印移除的高质量
模式仍是有损 H.264。均衡模式保留体积更小、速度更快的 P6/CQ18。

无损母版使用 FFV1 level 3 和 MKV 保存清理后的 BGR 帧，不再引入一次有损视频
编码，但文件会非常大，建议使用 VLC、mpv、FFmpeg 或支持 FFV1 的编辑器。
未检测到水印的视频不会重新编码：普通模式在相同容器下直接复制，选择无损
MKV 时则无损重封装。已编辑视频会优先复制原音频，仅在容器不兼容时回退到
高质量 AAC。

## 批量处理

点击 **Browse and add videos** 打开 Windows 多文件选择器；按住 Ctrl 或
Shift 可选择多个文件，也可以再次点击来追加文件，或把多个 MP4、MOV、AVI、
MKV 文件拖入列表。保留 **移除水印** 开启即可清理；关闭后可直接执行 NVIDIA
清理、放大或两者。然后只需点击一次 **处理所选视频**。

网页界面会显示永久输出目录。便携版批次保存在：

```text
<便携版目录>\user_data\gradio_outputs\
processed_YYYYMMDD_HHMMSS_xxxxxx\
```

源码运行的网页界面默认使用
`<仓库>\gradio_outputs\processed_YYYYMMDD_HHMMSS_xxxxxx\`；设置
`FRAMEMEND_DATA_DIR` 时使用其下方同一路径。正式支持的 CLI 默认写入
`user_data\cli_outputs\processed_<timestamp>_<id>\`；`--output-dir` 指定批次
目录，`--output` 仅用于一个输入对应一个明确输出文件。

开启水印移除时，视频会逐个运行以保持显存稳定；检测器和所选清理模型只在清理
阶段保持加载。直接 NVIDIA 模式不会加载这两者：原始输入会交给隔离的 NVIDIA
工作进程，该进程为整批任务加载一次所选效果，并在完成后退出。每个视频完成后会立即出现
在结果列表中，并保存在界面显示的输出文件夹里。普通清理输出保留源容器扩展名，
例如 `name_clean.mp4` 或 `name_clean.mov`；无损母版使用 `name_clean.mkv`。
重名时自动添加数字。网页界面不再为处理结果创建总 ZIP。

同时开启移除和任一 NVIDIA 步骤时，程序先生成原生清理结果，再卸载移除模型，
并对全部成功文件执行一次 NVIDIA 阶段。准确后缀见上表。清理后继续放大时只编码
最终衍生文件。

关闭移除时，所选 NVIDIA 步骤直接接收原始输入。不会创建中间
`name_clean.*`，每个原始文件都保持不变。

点击随界面语言本地化的 **Stop current batch** 可直接发出取消信号，无需排在 GPU
队列后面。NVIDIA 处理期间，监督器会安全终止工作进程树；已经完成的输出、原生
母版和所有原始输入都会保留。清理器或经过校验的下载会在下一个安全点协作停止。

### 恢复中断批次

网页界面与 CLI 的共用管线会在初始化以及每个已验证文件或阶段后原子写入架构 3
的 `batch_state.json`。其中记录准确设置、源文件指纹、预期输出、验证结果、
失败、取消和待处理工作。下次启动时，只有发现可恢复清单才显示 **恢复中断批次**。

默认运行和网页界面会为每个批次创建唯一目录，因此 `batch_state.json` 与输出文件
位于同一目录。CLI 使用可重复利用的 `--output-dir` 或 `--output` 时，清单会单独
存放在
`<输出目录>\.framemend-batches\<batch-id>\batch_state.json`，避免后续运行覆盖
先前的恢复数据。使用 `framemend recover --root <输出目录>` 可列出这些清单。

恢复始终需要手动选择：**继续** 会还原准确设置、重新验证现有输出，只重试待处理
或中断工作；**忽略** 只把批次标记为已放弃，不会删除源文件、输出、日志或清单。
可用的架构 1 和架构 2 清单仍可读取，并会在下次写入时原子升级为架构 3，保留已完成输出。CLI
使用 `framemend recover`。

## 正式支持的命令行界面

便携版用户运行 **`framemend-cli.bat`**；源码安装用户可使用 `framemend` 或
`python -m framemend`。`process`、`recover`、`doctor`、
`models status|install`、`licenses [--json]` 与
`web [--open-browser]` 均使用规范的 `framemend` 命名空间。rc.9 是一次明确的
命名空间切换，不再提供旧 `sorawm` 包、`SoraWM` 类或 `SORAWM_*` 环境变量。

`framemend process` 可接收多个文件或目录；目录默认不递归，指定
`--recursive` 后才递归。水印移除默认开启；降噪（`--denoise`）、去模糊
（`--deblur`）与放大（`--upscale`）可独立启用。CLI 不会默认为用户接受任何
许可证条件；选择相应组件时必须明确提供条款接受和未解决许可证警告确认参数。

所有组合、输出路径、退出码和示例见
[CLI 参考文档](docs/cli-reference.md)。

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
framemend web
```

`framemend web` 只打印本地网址，不自动打开浏览器；需要自动打开时请加
`--open-browser`。便携版 `run.bat` 仍按面向浏览器的方式启动。

基本 Python 用法：

```python
from pathlib import Path

from framemend.core import FrameMend
from framemend.schemas import CleanerType

cleaner = FrameMend(cleaner_type=CleanerType.LAMA)
# E2FGVI-HQ（必须使用 NVIDIA CUDA）：
# cleaner = FrameMend(cleaner_type=CleanerType.E2FGVI_HQ)
cleaner.run(Path("input.mp4"), Path("cleaned.mp4"))
```

## 数据集

原作者已将标注数据集发布在
[Hugging Face](https://huggingface.co/datasets/LLinked/sora-watermark-dataset)。

## 许可证

> **技术合规审计，不是法律意见。** 未解决项目仍然未解决；FrameMend Portable
> rc.14 不宣称已经完整获得法律许可。接受条款或确认警告不会授予权限，也不能替代
> 针对预期使用与再分发场景的权利审查。

FrameMend Portable 仍是 linkedlist771 的 SoraWatermarkCleaner 的 Apache-2.0
分支，并保留根目录 [LICENSE](LICENSE)。本项目独立于 linkedlist771、OpenAI 和
NVIDIA，也未获得其认可或背书。
运行时组件保留各自许可证，具体包括：

- 暂时保留的 Ultralytics 包采用 AGPL-3.0；分发中包含完整 AGPL-3.0 文本与源码
  地址，但当前检测器权重的权利仍标记为未解决。
- E2FGVI-HQ 与 ProPainter 有非商业条款；Stable Diffusion 组件采用各自
  OpenRAIL 条款；NVIDIA VFX 需要单独接受 NVIDIA 条款。
- LaMa/Big-LaMa 与 SpyNet/OpenMMLab 的代码和权重来源分别记录；不能把代码许可
  自动推定为权重许可。权重权利未获得独立验证时，相应条目仍为
  `unverified`/未解决。
- 固定的 PCM 权重仓库没有声明许可证，因此标记为未解决，而不是 Apache-2.0。
- 便携 FFmpeg 构建采用 GPL。FullOffline 仅为本地开发工具，不是公共发布资产。

机器可读文件 [THIRD_PARTY_COMPONENTS.json](THIRD_PARTY_COMPONENTS.json)
记录版本、源码修订、哈希、许可证文件、再分发状态、接受要求和
`verified`/`unverified` 状态。重新分发或商业使用前，请阅读
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) 与该清单。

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
- **Andrei Pemberton**
  ([@andreipemberton](https://github.com/andreipemberton)) 与 **Lilitari**
  （项目 AI 合作者，仅以名称署名，并非 GitHub 账号）：Windows 便携运行时、
  RTX 50 系 CUDA 优化、流式批处理、
  五种可选网页界面语言、四引擎集成、场景/轨迹边界保护、按需校验模型包、
  顺序 NVIDIA VFX 清理/放大、中断批次恢复、NVENC 与可靠性改进
- [IOPaint](https://github.com/Sanster/IOPaint)：LaMa 集成基础
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI)：时序视频修复架构
- [NVIDIA Video Effects](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)：
  可选且单独许可的 Video Super Resolution 运行时。本项目不隶属于 NVIDIA，
  也未获 NVIDIA 背书。
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics)：目标检测
