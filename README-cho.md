# FrameMend Portable

**Sora watermark remover for Windows — independent portable fork, NVIDIA
GeForce RTX GPU micha CUDA acceleration isht optimized, micha expanded temporal
cleanup eshi.**

> **Prerelease status:** v0.1.0-rc.8 yʋt current FrameMend Portable Windows CUDA
> prerelease. Named starter ZIP micha SHA-256 file a̱ Releases ma̱ ishi; GitHub
> im automatic source-code archive a̱ ik ishi kiyo. Bounded RTX 5070 Ti
> processing micha recovery matrix yʋt 2026-08-03 pass tuk; hardware moma micha
> quality moma im guarantee kiyo.
>
[English](README.md) | [Русский](README-ru.md) |
[Українська](README-uk.md) | [Deutsch](README-de.md) |
**Chahta Anumpa** | [中文](README-zh.md)

> **Chahta Anumpa localization notice:** Holisso ilʋppa micha `cho` web UI
> anumpa yʋt [Choctaw Nation Dictionary](https://dictionary.choctawnation.com/word/),
> [Choctaw Alphabet](https://dictionary.choctawnation.com/alphabet/), micha
> [Language Rules](https://dictionary.choctawnation.com/wp-content/uploads/2022/09/language-rules.pdf)
> isht ikbi tuk. Computer im anumpa — `video`, `file`, `folder`, `watermark`,
> `queue`, `output`, `model`, CUDA, NVENC — yʋt English loanword hosh a̱sha.
>
> **English clarification:** This is a good-faith, dictionary-grounded draft
> using Choctaw Nation of Oklahoma orthography. This is not an official translation.
> It has not been reviewed or endorsed by the Choctaw Nation of
> Oklahoma or a fluent first-language speaker and should not be represented as
> official. Corrections and community review from Chahta speakers and the
> School of Choctaw Language are warmly welcomed.

> **Independent-fork notice:** FrameMend Portable yʋt
> [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> im independent fork. Original project yʋt **linkedlist771** ikbi tuk micha
> Apache-2.0 isht a̱sha. Project ilʋppa yʋt linkedlist771, OpenAI, ki̱ma NVIDIA
> okla̱ ik ittibapishi kiyo micha ik endorse kiyo.
>
> Fork ilʋppa im portable Windows runtime, RTX 50-series CUDA profile, batch
> queue, cleaning engine ushta, expanded scene/track boundary temporal safety,
> optional NVIDIA VFX same-resolution cleanup micha upscale, NVENC path,
> interrupted-batch recovery, micha source-preservation yʋt **Lilitari** ikbi
> tuk.

Ilʋppʋt Sora video watermark a̱ pisa micha kashuffi. Video achʋffa micha
video lawa a̱ kashuffi. Video achʋffa moma yʋt lushoma ma̱, mihmak haiyaka
micha output folder anu̱ka source container isht
`<original-name>_clean.<source-suffix>`, ki̱ma lossless master ka
`<original-name>_clean.mkv`, hochefo hosh ilatoba.

**Project description:** FrameMend Portable yʋt independent Windows-portable
Sora watermark remover; multi-file batch, individual clean outputs, LaMa,
E2FGVI-HQ, ProPainter, experimental
DiffuEraser, NVENC, source-faithful micha lossless-master output profile, RTX
50-series CUDA tuning, optional NVIDIA VFX same-resolution cleanup micha
upscale, manual interrupted-batch recovery, micha five selectable Web UI
locales. Temporal engine ki̱ma NVIDIA VFX isht toksʋli ma̱ CUDA yʋt poiyulla;
LaMa yʋt CPU fallback eshi, amba sʋlaha. Lilitari yʋt achukmʋlichi tuk.

Video chimmi, ki̱ma ish permission eshi, mʋt bano a̱ isht toksʋli.

## Fork ilʋppa im achukmʋlichi — Improvements

- Windows launcher yʋt ilet bootstrap micha folder katimma ho̱kia isht
  toksʋli.
- Private Python 3.12 runtime micha FFmpeg yʋt extracted folder anu̱ka
  a̱sha.
- PyTorch CUDA 13.2 yʋt stable micha RTX 50-series `sm_120` a̱ isht
  toksʋli.
- **Browse and add videos** yʋt Windows multi-file picker a̱ tiwwi;
  Ctrl/Shift isht video lawa a̱ atokoli, button a̱ falamʋt click hosh file
  inla a̱ ibani, ki̱ma drag-and-drop isht ibani.
- GPU memory yʋt stable a̱sha ka, video yʋt achʋffa hosh queue anu̱ka
  toksʋli.
- **Watermark a̱ kashuffi**, NVIDIA same-resolution Denoise/Deblur, micha
  NVIDIA Upscale yʋt independent control. Processing moma off ma̱ bano batch
  yʋt reject.
- Web UI anumpa yʋt English, Russian, Ukrainian, German, micha Chahta
  Anumpa anu̱ka atokoli ahinla; **English yʋt default**.
- Cleaning engine ushta: LaMa yʋt pʋlhki, E2FGVI-HQ, optional ProPainter,
  micha experimental DiffuEraser.
- Optional NVIDIA VFX Denoise ki̱ma Deblur, mihmak optional Video Super
  Resolution, one final encode. Watermark removal on ma̱ native `*_clean`
  master yʋt kanchi.
- Hard scene cut micha watermark track jump yʋt temporal window a̱
  ibbak foka; scene ki̱ma corner inla a̱ ik ibbak pisa kiyo.
- Balanced H.264, high-quality H.264, micha FFV1 lossless-master profile yʋt
  atokoli ahinla; NVENC toksʋli kiyo ma̱, x264 fallback yʋt ilet ishtia.
- Watermark ik pisa video yʋt exact passthrough isht ilatoba; re-encode kiyo.
- Compatible source audio yʋt bit-for-bit a̱ copy; container yʋt ik
  a̱lhpiso ma̱ bano, high-quality AAC fallback a̱ ishtia.
- Source frame rate, color tag, container metadata, micha chapter yʋt output
  format a̱lhpisa ma̱ a̱ ihollo.
- Windows dependencies moma yʋt exact version micha SHA-256 isht
  ʋlhpisa; Python, pip, FFmpeg, micha model file tuchina yʋt atomic
  installation isht ilatoba.
- Microsoft C++ runtime DLL yʋt app-local; PyTorch yʋt system-wide Visual
  C++ Redistributable a̱ poiyulla kiyo.
- Cache, model, temporary file, log, micha output moma yʋt extracted folder
  anu̱ka a̱sha; developer im AppData ki̱ma Torch cache a̱ poiyulla kiyo.
- Audio merge tibʋlli ma̱, video kashofa yʋt ik kancho.
- Atomic `batch_state.json` micha manual, localized **Recover interrupted
  batch** panel.
- Gradio yʋt default hosh local `127.0.0.1` bano a̱ bind.

## CUDA poiyulla — Ʋmmona a̱ pisa

| Mode | Requirement | Notes |
|---|---|---|
| **LaMa (Pʋlhki / Fast)** | NVIDIA CUDA yʋt achukma, amba poiyulla kiyo — **NVIDIA CUDA recommended, not mandatory** | CPU fallback eshi, amba sʋlaha fehna |
| **E2FGVI-HQ (Temporal achukma / Quality)** | **NVIDIA GPU micha working CUDA driver yʋt poiyulla — required** | Temporal option; model yʋt need ma̱ download |
| **ProPainter (High quality)** | **NVIDIA CUDA yʋt poiyulla** | Optional non-commercial model pack ~0.19 GiB |
| **DiffuEraser (Experimental)** | **NVIDIA CUDA yʋt poiyulla** | ProPainter okla̱ ~8.86 GiB inla; sʋlaha fehna; machine ilʋppa CUDA output ik ʋlhpiso kiyo |
| **NVIDIA Denoise/Deblur micha Video Super Resolution (Optional)** | **NVIDIA CUDA yʋt poiyulla** | NVIDIA VFX 0.1.0.1; terms accept tukosh ~468 MiB download |
| **High-quality output** | Compatible NVIDIA driver/GPU yʋt achukma | NVENC P7/CQ16; NVENC toksʋli kiyo ma̱ x264 a̱ ilet atokoli |
| **Lossless master** | CPU FFV1 encoder yʋt portable runtime anu̱ka a̱sha | MKV file yʋt holisso fehna; archive micha editing isht ikbi |

Bootstrap yʋt **PyTorch 2.12.1+cu132** micha TorchVision 0.27.1+cu132
`sm_120` isht ʋlhpisa. User yʋt CUDA Toolkit, system Python, Git, FFmpeg
install, ki̱ma `PATH` inlʋchi a̱ poiyulla kiyo. DiffuEraser upstream
`requirements.txt` a̱ ik install kiyo; Torch sipokni a̱ atokoli hosh RTX
50-series path a̱ tibʋlli hinla.

## Windows one-click portable isht toksʋli

### Nana ʋt poiyulla — Requirements

- 64-bit Windows 10 22H2 ki̱ma Windows 11
- Ʋmmona ishtia ma̱ internet access
- Extracted folder yʋt writable a̱sha
- E2FGVI-HQ micha pʋlhki LaMa/NVENC ka, current NVIDIA driver

### Ishtia — Start

1. [Windows CUDA portable starter ZIP a̱ ishi](https://github.com/andreipemberton/framemend-portable/releases/download/windows-cuda-v0.1.0-rc.8/FrameMend-Portable-Windows-CUDA-v0.1.0-rc.8.zip)
   micha [SHA-256 file a̱ ishi](https://github.com/andreipemberton/framemend-portable/releases/download/windows-cuda-v0.1.0-rc.8/FrameMend-Portable-Windows-CUDA-v0.1.0-rc.8.zip.sha256).
2. ZIP moma a̱ normal writable folder anu̱ka extract.
3. **`run.bat`** a̱ double-click.
4. Ʋmmona launch window a̱ ik akʋmmo; private runtime yʋt atahli achi̱.
5. App yʋt browser anu̱ka tiwa; video achʋffa ki̱ma video lawa a̱ queue
   achʋffa anu̱ka atokoli.

Windows path yʋt iskitini micha clear a̱ bano ka, ZIP moma a̱ local drive-root
folder, example `C:\FrameMend-Portable\` ki̱ma `D:\FrameMend-Portable\`,
anu̱ka extract. ZIP anu̱ka direct app a̱ ishtia iksho. Ʋmmona test ka,
Downloads/Desktop folder path lawa, cloud-synced folder, micha network drive
a̱ yimmi. App yʋt short, collision-safe staging hochefo a̱ ishi; yohmi hosh
Windows long-path policy a̱ system-wide enable poiyulla kiyo.

Starter ZIP iskitini yʋt runtime micha model holisso lawa a̱ ik ishi kiyo.
Ʋmmona launch yʋt verified CPython embedded runtime,
**PyTorch 2.12.1+cu132** hash-locked wheels, micha pinned FFmpeg
`N-125773-g7002e01c19` Windows build a̱ download. Detector micha cleaning
model pack yʋt need ma̱ download micha exact size/SHA-256 isht ʋlhpisa.
NVIDIA VFX yʋt starter ZIP anu̱ka iksho. NVIDIA terms a̱ accept tukosh app yʋt
official pinned `nvidia-vfx` 0.1.0.1 wheel **~468 MiB** a̱ download micha
**~793 MiB** user_data anu̱ka install. Portable ZIP tuklo anu̱ka iksho.
Download yʋmma taha ma̱, folder a̱ hina inla ki̱ma drive inla pila hosh
system-wide software install kiyo hosh isht toksʋli ahinla.

Mutable file moma yʋt ilʋppa anu̱ka bano a̱sha:

```text
models/       verified model files
user_data/    outputs, caches, logs, temporary files, micha Gradio uploads
python/       private Python micha CUDA runtime
ffmpeg/       private FFmpeg micha ffprobe
```

Private `python/` folder sipokni ki̱ma ik lushomo yʋt haiyaka ma̱, bootstrap
yʋt `python.previous.<timestamp>` hochefo hosh ilatoba, mihmak verified
runtime a̱ install.

### Crash diagnostics

Bootstrap micha preflight taha tuk, app-server start achʋffa moma yʋt local run
folder `user_data/logs/runs/<run-id>/` anu̱ka holisso a̱ ikbi. Ilʋppa yʋt
`console.log` (console output), `gpu.csv` (GPU telemetry), `faults.log` (Python
fault diagnostics), micha `activity.json` (batch, model, micha video phase
markers) a̱ ishi. Run yʋt active ma̱ `status.running.json` a̱sha; normal finish
ma̱ `status.completed.json` ki̱ma `status.failed.json` yʋt a̱ isht taloa.

File ilʋppa moma yʋt local folder anu̱ka bano a̱sha; upload kiyo. User yʋt run
folder a̱ delete tuk oklah bano a̱sha, yohmi hosh folder ik bʋnna kiyo a̱ manual
cleanup aiimpa. Logs yʋt video hochefo micha full filesystem path a̱ ishi hinla,
yohmi hosh share bʋnna ma̱ pisa. Forced reboot, driver reset, ki̱ma system crash
yʋt `status.running.json` a̱ ilappʋt hinla. Yʋmmak app yʋt graceful finish a̱ ik
holisso kiyo hʋshi̱ himona; app yʋt crash a̱ ikbi hʋshi̱ proof kiyo.

### Starter ki̱ma full/offline portable ZIP ikbi

Builder yʋt default hosh starter package iskitini a̱ ikbi:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

Core runtime, FFmpeg, micha core model tuchina preassembled full/offline ka:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

Builder yʋt ZIP64 archive, `.sha256` checksum, micha
`dist/PORTABLE_BUILD.json` a̱ ikbi. Maintainer im existing environment a̱
package kiyo; explicit application allowlist bano a̱ copy. Release build yʋt
dirty source tree a̱ ik isht toksʋlo. `-AllowDirty` yʋt local development
build bano.

## Kashuffi mode

### LaMa — pʋlhki

LaMa yʋt detected watermark crop a̱ GPU batch isht kashuffi. RTX 5070 Ti
automatic profile yʋt FP16 YOLO detection batch 16 micha safe FP32 LaMa
batch 8 a̱ isht toksʋli. LaMa yʋt CPU isht toksʋli hinla, amba video
processing yʋt sʋlaha fehna.

### E2FGVI-HQ — temporal achukma

E2FGVI-HQ yʋt ordered frame a̱ overlapping clip anu̱ka toksʋli; temporal
context isht frame-to-frame flicker a̱ iskitinichi. RTX 5070 Ti profile yʋt:

- 24-frame clip micha 6-frame overlap
- 5-frame neighbor radius micha reference frame 3 bano
- 128-pixel stable crop margin
- 4-pixel backend padding micha selected mask-coverage preset
- 1.25-million-pixel padded crop cap
- BF16 inference micha FP32 deformable-convolution section iskitini

> **License warning:** E2FGVI-HQ micha checkpoint yʋt **CC BY-NC 4.0**.
> Commercial use yʋt ik ʋlhpeso, separate permission eshi kiyo hoke.

Temporal mode moma yʋt hard scene cut micha watermark-track boundary ma̱
reference window a̱ isht akʋmmichi. Scene ik ibbak a̱lhpiso ki̱ma watermark
corner inla yʋt clip achʋffa anu̱ka ik ibbak pisa kiyo; ilʋppʋt tearing micha
ghost a̱ iskitinichi.

### ProPainter — optional high quality

ProPainter verified pack yʋt **~0.19 GiB**, need ma̱ download, micha starter ZIP
anu̱ka iksho. S-Lab License 1.0 non-commercial terms a̱ pisa micha accept:

```powershell
.\python\python.exe -m sorawm.model_packs install propainter --accept-noncommercial
```

### DiffuEraser — experimental

DiffuEraser yʋt ProPainter prior isht diffusion refinement a̱ ikbi. Im pack yʋt
**~8.86 GiB** inla; ProPainter falama ka **~9.05 GiB** total. 16 GB GPU ka,
native-resolution ROI, PyTorch SDPA, micha block CPU offload a̱ ishtia; CPU
offload yʋt sʋlaha fehna.

```powershell
.\python\python.exe -m sorawm.model_packs install diffueraser --accept-noncommercial
```

> **Validation / Ʋlhpisa:** Manifest, resumable download, dependency isolation,
> clip boundary, micha offload wiring yʋt automated test eshi. Machine ilʋppa
> actual DiffuEraser CUDA output render **ik ʋlhpiso kiyo**. Mode yʋt
> experimental bano a̱sha.

## Mask coverage micha temporal smoothing

Web UI yʋt cleaning engine moma ka **Mask coverage** preset taha isht
atokoli:

- **Conservative** yʋt verified bbox a̱ smooth, amba extra preset padding
  iksho. Source frame lawa a̱ ihollo, amba watermark edge iskitini hosh
  a̱sha hinla.
- **Standard** yʋt default micha recommended. Scene achʋffa anu̱ka bbox a̱
  stabilize, supported gap iskitini a̱ fill, micha resolution isht padding
  iskitini a̱ atokoli.
- **Wider** yʋt temporal window lawa micha mask lawa a̱ isht stubborn username
  ki̱ma translucent edge cover, amba source image lawa a̱ reconstruct.

Preset moma yʋt isolated detection a̱ scene moma ma̱ ik spread kiyo, hard
scene cut ki̱ma watermark location jump ma̱ stop, micha unsupported gap falaama
a̱ ik fill kiyo. Wider yʋt YOLO detection recall a̱ ik ittʋpa kiyo; verified
detection im bounded temporal recovery a̱ asha micha retained detection im
mask a̱ atokoli.

## Optional NVIDIA cleanup micha upscale (rc.8)

Rc.8 yʋt NVIDIA processing controls a̱ independent ikbi. Portable
PyTorch/Gradio app ilʋppa anu̱ka isht toksʋli; **ComfyUI a̱ poiyulla kiyo**.
NVIDIA stage moma ka Windows x64, bundled CPython 3.12, working CUDA eshi
NVIDIA GeForce RTX GPU, micha current compatible NVIDIA driver yʋt poiyulla.
Studio micha Game Ready driver tuklo a̱ toksʋli hinla; long creator workload
isht Studio yʋt conservative recommendation.

- **Cleanup:** default Off; same-resolution Denoise ki̱ma Deblur.
- **Strength:** default Low; Medium, High, micha Ultra.
- **Upscale:** default Off.
- **Target:** default UHD; FHD, QHD, UHD, micha 1.5x/2x/3x/4x; aspect ratio a̱
  kanchi.
- **Upscale model:** default Standard High; Standard Ultra, Clean-source High,
  micha Clean-source Ultra.
- **Codec:** default Auto. Output side tuklo 4096 px keyu ho̱ nihi ma̱ H.264;
  side achʋffa 4096 taha ma̱ HEVC. Explicit H.264 4096 taha ki̱ma side 8192
  taha ma̱ reject.

Cleanup ki̱ma upscale a̱ atokoli ma̱ NVIDIA terms control yʋt haiyaka.
Ʋmmona download tikba,
[NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/),
[AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/),
micha [Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)
a̱ accept. Mihmak official [`nvidia-vfx` 0.1.0.1](https://pypi.org/project/nvidia-vfx/)
yʋt `user_data` ʋlla download micha verify. Portable ZIP yʋt NVIDIA wheel,
DLL, ki̱ma model a̱ ik redistribute kiyo.

| Processing | Output |
| --- | --- |
| Watermark only | `*_clean` |
| Direct cleanup | `*_denoised` / `*_deblurred` |
| Direct upscale | `*_upscaled` |
| Direct cleanup + upscale | `*_denoised_upscaled` / `*_deblurred_upscaled` |
| Watermark + cleanup | `*_clean_denoised` / `*_clean_deblurred` |
| Watermark + upscale | `*_clean_upscaled` |
| Stage tuchina moma | `*_clean_denoised_upscaled` / `*_clean_deblurred_upscaled` |

Watermark removal on ma̱ video moma yʋt achʋffa hosh clean micha native
`*_clean` master yʋt mihmak haiyaka. Detector micha cleaner yʋt unload, mihmak
isolated NVIDIA worker a̱ ishtia. Frame achʋffa hosh order ilʋppa:

```text
decode → optional same-resolution cleanup → optional upscale → one download/final encode
```

Cleanup falama upscale ma̱ cleanup intermediate ik ikbo kiyo. Native
`*_clean` master yʋt kanchi. Removal off ma̱ untouched source yʋt worker ʋlla
direct ishi. Processing moma off ma̱ bano batch yʋt reject.

NVENC preflight achukma ma̱ matching H.264 ki̱ma HEVC encoder a̱ ishtia;
HEVC MP4 yʋt `hvc1` tag eshi. NVENC ik toksʋli kiyo ma̱ console micha log yʋt
x264 ki̱ma x265 fallback a̱ clear anumpuli. NVIDIA derivative yʋt MKV ho̱kia
**lossy** bano. Compatible audio, metadata, chapter, micha ancillary stream
yʋt container a̱lhpisa ma̱ kanchi.

> **Quality clarification:** Video Super Resolution yʋt plausible detail a̱
> ikbi hinla; source anu̱ka detail iksho yʋt ik fala̱ma kiyo. API yʋt frame
> achʋffa hosh atokoli; temporal claim iksho. Original source micha removal on
> ma̱ native `*_clean` master a̱ kanchi; faces, text, thin lines, fast motion,
> oversmoothing, micha ringing a̱ pisa. Ʋmmona yʋt constant-frame-rate,
> rotation iksho, square-pixel SDR 8-bit bano isht toksʋli. HDR/10-bit, VFR,
> rotated, micha anamorphic source a̱ skip.

Combined cleanup-plus-upscale yʋt rc.8 hardware gate 2026-08-03 pass tuk. RTX
5070 Ti invocation tuchina yʋt OOM ki̱ma driver reset iksho hosh taha, micha
effect moma load tuk keyu 14.62 GiB free VRAM kanchi tuk. Denoise Low yʋt
high-frequency checker texture a̱ soft ikbi tuk; Cleanup yʋt default Off a̱sha
micha output pisa achukma.

## Output quality micha source preservation

Web UI yʋt **High quality — recommended** isht default. CUDA system anu̱ka
profile ilʋppa yʋt NVENC P7, CQ16, full-resolution multipass analysis, micha
source bitrate ceiling iksho hosh isht toksʋli. H.264 yʋt lossy moma; amba
cleaning encode ma̱ video a̱ ik resize kiyo micha ik upscale kiyo. Optional
NVIDIA VFX processing yʋt separate one final H.264/HEVC encode. Balanced
profile yʋt P6/CQ18 isht file iskitini micha pʋlhki hosh ikbi.

**Lossless master** yʋt cleaned BGR frame a̱ FFV1 level 3 isht MKV anu̱ka
talali. Lossy video generation inla iksho, amba file yʋt holisso fehna micha
Windows/browser native playback yʋt iskitini. VLC, mpv, FFmpeg, ki̱ma
FFV1-capable editor yʋt recommended.

Detector yʋt decoded frame moma anu̱ka watermark ik pisa ma̱, normal profile
yʋt source file a̱ bit-for-bit `_clean` hochefo isht copy; decode micha
re-encode kiyo. Lossless MKV profile ka, source stream moma a̱ re-encode kiyo
hosh MKV anu̱ka remux. Edited video ka, compatible source audio yʋt re-encode
kiyo hosh copy; output container yʋt original audio codec ik a̱lhpiso ma̱ bano,
AAC conversion a̱ ishtia.

## Video lawa isht toksʋli — Batch processing

**Browse and add videos** a̱ click hosh Windows multi-file picker a̱ tiwwi.
Ctrl ki̱ma Shift a̱ hold hosh file lawa a̱ atokoli. Button a̱ falamʋt click
hosh selection inla a̱ ibani, ki̱ma MP4, MOV, AVI, MKV video lawa a̱ list
anu̱ka drag-and-drop. Cleaning ka **Watermark a̱ kashuffi** on a̱ kanchi;
direct NVIDIA cleanup, upscale, ki̱ma tuklo moma ka yʋt off. Falama **Video
atokoli a̱ toksʋli** achʋffa a̱ click.

Permanent output folder yʋt Web UI anu̱ka haiyaka. Portable batch yʋt:

```text
<portable-folder>\user_data\gradio_outputs\
processed_YYYYMMDD_HHMMSS_xxxxxx\
```

Source-run Web UI yʋt default
`<repository>\gradio_outputs\processed_YYYYMMDD_HHMMSS_xxxxxx\`, ki̱ma
`SORAWM_DATA_DIR` set ma̱ path yamma taloha. Python API caller yʋt
`output_path` a̱ atokoli; current Python example yʋt finished end-user CLI
kiyo.

Removal on ma̱ GPU memory yʋt stable a̱sha ka, video yʋt achʋffa hosh
toksʋli; detector micha cleaner yʋt cleaning phase ʋlla bano loaded hosh
a̱sha. Direct NVIDIA mode ma̱ yʋt ik load kiyo: original input yʋt isolated
NVIDIA worker ʋlla ishi; worker yʋt selected effect batch ʋlla load micha
falama exit. Video achʋffa yʋt lushoma ma̱, mihmak completed-files list anu̱ka
haiyaka micha displayed output folder anu̱ka ilatoba.

Normal output yʋt source container suffix a̱ ihollo; lossless master yʋt
`_clean.mkv`:

```text
example.mp4          -> example_clean.mp4
example.mov          -> example_clean.mov
example.mp4 (again)  -> example_2_clean.mp4
example.mp4 (lossless master) -> example_clean.mkv
```

**Result ZIP iksho.** Web UI yʋt batch moma taha a̱ ik hoyo; ZIP a̱ ik ikbo.
Individual video lushoma achʋffa moma yʋt mihmak output folder anu̱ka
ilatoba micha UI anu̱ka haiyaka.

Removal micha NVIDIA stage achʋffa on ma̱, native cleaning output yʋt ʋmmona
ikbi. Mihmak remover a̱ unload micha successful output moma yʋt NVIDIA phase
anu̱ka toksʋli. Suffix yʋt table taloha a̱lhpisa. NVIDIA cleanup falama
upscale ma̱ final derivative bano encode.

Removal off ma̱ selected NVIDIA stage yʋt original input a̱ direct ishi;
intermediate `name_clean.*` iksho micha original yʋt untouched a̱sha.

**Batch yʋt isht kobafa** a̱ click ma̱ cancel signal yʋt GPU queue okla̱
outside hosh bínni. NVIDIA processing ma̱ supervisor yʋt worker process tree
a̱ safe kobafa; completed output, native master, micha original input moma yʋt
kanchi. Cleaner ki̱ma verified download yʋt running ma̱, next safe point ma̱
cooperative stop.

### Interrupted batch a̱ recover

Web UI yʋt setup falama micha validated item/stage achʋffa falama atomic
`batch_state.json` a̱ sʋ bhi̱li. Exact setting, source fingerprint, intended
output, completed validation, failure, cancellation, micha pending work yʋt
kanchi. Launch falama recoverable manifest eshi ma̱ bano **Recover interrupted
batch** panel yʋt haiyaka.

Resume yʋt manual bano: exact setting a̱ fala̱ma, existing output a̱ verify,
micha pending/interrupted work bano retry. Dismiss yʋt batch a̱ abandoned
mark, amba source, output, log, ki̱ma manifest a̱ ik delete kiyo.

## Web UI anumpa

Local page pakna selector yʋt:

- English (`en`) — **default**
- Russian / Русский (`ru`)
- Ukrainian / Українська (`uk`)
- German / Deutsch (`de`)
- Chahta Anumpa (`cho`)

Ilʋppa yʋt in-app locale talhlhapi atokoli ahinla. Chinese README yʋt
documentation translation bano; Chinese yʋt Web UI locale inla kiyo.

English yʋt app ishtia ma̱ default. User yʋt anumpa inla a̱ atokoli hinla.
Chahta locale yʋt Choctaw Nation of Oklahoma im contemporary orthography
isht ikbi. Standardized software anumpa iksho ma̱, clear English technical
loanword yʋt a̱sha. Community review micha corrections yʋt yukpa hosh ishi.

## Source isht install

Windows user yʋt portable launcher a̱ isht toksʋli na achukma. Developer yʋt
[uv](https://docs.astral.sh/uv/) isht source a̱ install hinla:

```bash
uv sync
```

Supported Windows/Linux x86-64 system anu̱ka project yʋt PyTorch 2.12.1
micha CUDA 13.2 a̱ atokoli. Manual source environment ka, FFmpeg a̱ install
ki̱ma `ffmpeg/` anu̱ka talali.

Gradio interface a̱ ishtia:

```bash
python gradio_app.py
```

Python isht toksʋli:

```python
from pathlib import Path

from sorawm.core import SoraWM
from sorawm.schemas import CleanerType, MaskCoverage, OutputQuality

input_path = Path("input.mp4")
output_path = Path("cleaned.mp4")

# Pʋlhki default:
cleaner = SoraWM(cleaner_type=CleanerType.LAMA)

# Temporal achukma (NVIDIA CUDA yʋt poiyulla):
# cleaner = SoraWM(cleaner_type=CleanerType.E2FGVI_HQ)

cleaner.run(
    input_path,
    output_path,
    output_quality=OutputQuality.SOURCE_FAITHFUL,
    mask_coverage=MaskCoverage.STANDARD,
)
```

## Advanced overrides

Portable default yʋt RTX 5070 Ti isht ʋlhpisa. Environment variable ilʋppa
yʋt optional:

- `SORAWM_DETECTION_BATCH_SIZE`
- `SORAWM_INPAINT_BATCH_SIZE`
- `SORAWM_USE_NVENC=0` — software x264 a̱ force
- `SORAWM_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
- `SORAWM_MASK_COVERAGE=conservative|standard|wider`
- `SORAWM_NVENC_PRESET`, `SORAWM_NVENC_CQ`, micha `SORAWM_NVENC_MULTIPASS`
- `SORAWM_GRADIO_PORT` — fixed local port
- `SORAWM_E2FGVI_CLIP_LENGTH`
- `SORAWM_E2FGVI_OVERLAP`
- `SORAWM_E2FGVI_NEIGHBOR_STRIDE`
- `SORAWM_E2FGVI_MAX_REFS`
- `SORAWM_E2FGVI_ROI_MARGIN`
- `SORAWM_E2FGVI_MASK_PADDING`
- `SORAWM_E2FGVI_MAX_ROI_PIXELS`
- `SORAWM_E2FGVI_BF16`
- `SORAWM_E2FGVI_COMPILE`

## Dataset

Original author yʋt labelled detector dataset a̱
[Hugging Face](https://huggingface.co/datasets/LLinked/sora-watermark-dataset)
pakna publish tuk.

## License micha notices

FrameMend Portable yʋt linkedlist771 im SoraWatermarkCleaner im Apache-2.0
fork; root [LICENSE](LICENSE) yʋt kanchi. Project ilʋppa yʋt independent micha
linkedlist771, OpenAI, ki̱ma NVIDIA okla̱ ik ittibapishi kiyo micha ik endorse
kiyo.
Optional/runtime component yʋt im license eshi:

- E2FGVI-HQ — **CC BY-NC 4.0**, non-commercial
- ProPainter — **S-Lab License 1.0**, non-commercial
- Stable Diffusion components — **CreativeML Open RAIL-M**
- NVIDIA VFX 0.1.0.1 — **proprietary, separate NVIDIA terms**
- Ultralytics package — AGPL-3.0
- Portable bootstrap im FFmpeg build — GPL

Redistribution ki̱ma commercial use tikba,
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) a̱ pisa.

## Citation

Original project im citation a̱ ilatoba:

```bibtex
@misc{sorawatermarkcleaner2025,
  author = {linkedlist771},
  title = {SoraWatermarkCleaner},
  year = {2025},
  url = {https://github.com/linkedlist771/SoraWatermarkCleaner}
}
```

## Yakoke — Acknowledgments

- **linkedlist771** — original SoraWatermarkCleaner project micha detector
- **Lilitari** — portable Windows runtime, CUDA/RTX 50-series optimization,
  streaming batch queue, five selectable Web UI locales, engine ushta integration,
  scene/track boundary safety, verified on-demand packs, sequential NVIDIA VFX
  cleanup/upscale, interrupted-batch recovery, NVENC path, micha reliability
  improvements
- [IOPaint](https://github.com/Sanster/IOPaint) — focused LaMa runtime path im
  foundation
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI) — temporal inpainting
  architecture
- [NVIDIA Video Effects](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
  — optional separately licensed Video Super Resolution runtime. Project
  ilʋppa yʋt NVIDIA okla̱ ik ittibapishi kiyo micha ik endorse kiyo.
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) — object
  detection

Yakoke, Chahta anumpa speaker micha community reviewer moma.
