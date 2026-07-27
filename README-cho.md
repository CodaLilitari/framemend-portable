# SoraWatermarkCleaner — Portable CUDA + Streaming Batch Fork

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

> Original [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> yʋt **linkedlist771** ikbi tuk. Fork ilʋppa im portable Windows runtime,
> RTX 50-series CUDA profile, batch queue, E2FGVI-HQ integration, NVENC path,
> micha recovery hardening yʋt **Lilitari** ikbi tuk.

Ilʋppʋt Sora video watermark a̱ pisa micha kashuffi. Video achʋffa micha
video lawa a̱ kashuffi. Video achʋffa moma yʋt lushoma ma̱, mihmak haiyaka
micha output folder anu̱ka source container isht
`<original-name>_clean.<source-suffix>`, ki̱ma lossless master ka
`<original-name>_clean.mkv`, hochefo hosh ilatoba.

**Project description:** Windows-portable Sora watermark cleaner; multi-file
batch, individual clean outputs, LaMa, E2FGVI-HQ, NVENC, source-faithful micha
lossless-master output profile, RTX 50-series CUDA tuning, micha five-language
web UI. E2FGVI-HQ isht toksʋli ma̱ CUDA yʋt poiyulla; LaMa yʋt CPU fallback
eshi, amba sʋlaha. Lilitari yʋt achukmʋlichi tuk.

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
- Video lushoma achʋffa moma yʋt mihmak web UI anu̱ka haiyaka micha listed
  output folder anu̱ka source container isht individual `*_clean`, ki̱ma
  lossless master ka `*_clean.mkv`, hosh ilatoba.
- Web UI anumpa yʋt English, Russian, Ukrainian, German, micha Chahta
  Anumpa anu̱ka atokoli ahinla; **English yʋt default**.
- LaMa yʋt frame batch isht pʋlhki hosh toksʋli; E2FGVI-HQ yʋt temporal
  context isht toksʋli.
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
- Gradio yʋt default hosh local `127.0.0.1` bano a̱ bind.

## CUDA poiyulla — Ʋmmona a̱ pisa

| Mode | Requirement | Notes |
|---|---|---|
| **LaMa (Pʋlhki / Fast)** | NVIDIA CUDA yʋt achukma, amba poiyulla kiyo — **NVIDIA CUDA recommended, not mandatory** | CPU fallback eshi, amba sʋlaha fehna |
| **E2FGVI-HQ (Temporal achukma / Quality)** | **NVIDIA GPU micha working CUDA driver yʋt poiyulla — required** | Neighboring frames isht flicker a̱ iskitinichi |
| **High-quality output** | Compatible NVIDIA driver/GPU yʋt achukma | NVENC P7/CQ16; NVENC toksʋli kiyo ma̱ x264 a̱ ilet atokoli |
| **Lossless master** | CPU FFV1 encoder yʋt portable runtime anu̱ka a̱sha | MKV file yʋt holisso fehna; archive micha editing isht ikbi |

Portable runtime anu̱ka PyTorch CUDA 13.2 library moma a̱sha. User yʋt CUDA
Toolkit, system Python, Git, FFmpeg install, ki̱ma `PATH` inlʋchi a̱ poiyulla
kiyo. CUDA mode isht toksʋli ka, current NVIDIA display driver yʋt
poiyulla. RTX 50-series GPU user yʋt GPU im current driver a̱ install la
chi̱.

## Windows one-click portable isht toksʋli

### Nana ʋt poiyulla — Requirements

- 64-bit Windows 10 22H2 ki̱ma Windows 11
- Ʋmmona ishtia ma̱ internet access
- Extracted folder yʋt writable a̱sha
- E2FGVI-HQ micha pʋlhki LaMa/NVENC ka, current NVIDIA driver

### Ishtia — Start

1. [Branch ilʋppa ZIP a̱ ishi](https://github.com/andreipemberton/SoraWatermarkCleaner/archive/refs/heads/codex/rtx-5070ti-e2fgvi-batch.zip).
2. ZIP moma a̱ normal writable folder anu̱ka extract.
3. **`run.bat`** a̱ double-click.
4. Ʋmmona launch window a̱ ik akʋmmo; private runtime yʋt atahli achi̱.
5. App yʋt browser anu̱ka tiwa; video achʋffa ki̱ma video lawa a̱ queue
   achʋffa anu̱ka atokoli.

Ʋmmona launch yʋt verified CPython embedded runtime, official PyTorch CUDA
13.2 wheels, complete hash lock, micha pinned FFmpeg
`N-125773-g7002e01c19` Windows build a̱ download. Detector micha cleaning
model atokoli yʋt ʋmmona use ma̱ download micha SHA-256 isht ʋlhpisa.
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

### Preassembled portable ZIP ikbi

Maintainer yʋt clean staging folder anu̱ka complete runtime a̱ ikbi micha
ʋlhpisa hinla. `-IncludeModels` isht ikbi ma̱ result yʋt mihmak offline isht
toksʋli; omit ma̱ model yʋt ʋmmona use ma̱ verified download.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -IncludeModels -RequireCuda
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
- 4-pixel removal-mask padding
- 1.25-million-pixel padded crop cap
- BF16 inference micha FP32 deformable-convolution section iskitini

> **License warning:** E2FGVI-HQ micha checkpoint yʋt **CC BY-NC 4.0**.
> Commercial use yʋt ik ʋlhpeso, separate permission eshi kiyo hoke.

## Output quality micha source preservation

Web UI yʋt **High quality — recommended** isht default. CUDA system anu̱ka
profile ilʋppa yʋt NVENC P7, CQ16, full-resolution multipass analysis, micha
source bitrate ceiling iksho hosh isht toksʋli. H.264 yʋt lossy moma; amba
video a̱ ik resize kiyo micha ik upscale kiyo. Balanced profile yʋt P6/CQ18
isht file iskitini micha pʋlhki hosh ikbi.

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
anu̱ka drag-and-drop. Cleaning mode achʋffa a̱ atokoli, mihmak **Clean
selected videos** a̱ achʋffa click.

GPU memory yʋt stable a̱sha ka, video yʋt achʋffa hosh toksʋli; detector
micha cleaner yʋt loaded hosh a̱sha. Video achʋffa yʋt lushoma ma̱, mihmak
completed-files list anu̱ka haiyaka micha displayed output folder anu̱ka
ilatoba.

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

## Web UI anumpa

Local page pakna selector yʋt:

- English (`en`) — **default**
- Russian / Русский (`ru`)
- Ukrainian / Українська (`uk`)
- German / Deutsch (`de`)
- Chahta Anumpa (`cho`)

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
from sorawm.schemas import CleanerType, OutputQuality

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
)
```

## Advanced overrides

Portable default yʋt RTX 5070 Ti isht ʋlhpisa. Environment variable ilʋppa
yʋt optional:

- `SORAWM_DETECTION_BATCH_SIZE`
- `SORAWM_INPAINT_BATCH_SIZE`
- `SORAWM_USE_NVENC=0` — software x264 a̱ force
- `SORAWM_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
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

SoraWatermarkCleaner main source yʋt Apache-2.0. Optional/runtime component
yʋt im license eshi:

- E2FGVI-HQ — **CC BY-NC 4.0**, non-commercial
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
  streaming batch queue, five-language web UI, E2FGVI-HQ integration, NVENC
  path, micha reliability improvements
- [IOPaint](https://github.com/Sanster/IOPaint) — focused LaMa runtime path im
  foundation
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI) — temporal inpainting
  architecture
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) — object
  detection

Yakoke, Chahta anumpa speaker micha community reviewer moma.
