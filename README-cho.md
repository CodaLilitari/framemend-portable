# FrameMend Portable

> **English technical migration notice (v0.1.1):**
> **v0.1.1 — account migration only:** the canonical repository is [CodaLilitari/framemend-portable](https://github.com/CodaLilitari/framemend-portable).
> The maintainer reports restrictions on both GitHub accounts. The links below identify intended release assets; they do not prove publication or public access.
> Existing packages do not switch accounts automatically. Use a verified ZIP in a fresh folder and retain the old installation; see [manual migration](docs/account-migration.md). A locally supplied package can be installed without public GitHub access, but first-launch component downloads still need network access.
> Processing code and dependencies are unchanged. The v0.1.0 test evidence and RC.14 screenshots are historical; no new GPU test is claimed.
> [FrameMend-Portable-Windows-CUDA-v0.1.1.zip](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip) · [SHA-256](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256)

> **Modification notice:** Holisso ilʋppa yʋt FrameMend Portable fork hosh
> [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> isht inla ikbi tuk; [CHANGELOG.md](CHANGELOG.md) a̱ pisa.

**Sora watermark remover for Windows — independent portable fork, NVIDIA
GeForce RTX GPU micha CUDA acceleration isht optimized, micha expanded temporal
cleanup eshi.**

> **v0.1.1 stable release identity:** release tag yʋt
> `windows-cuda-v0.1.1`; public binary asset a̱lhpisa tuk yʋt
> `FrameMend-Portable-Windows-CUDA-v0.1.1.zip` micha adjacent
> `.zip.sha256` file bano. Available ma̱, exact file mʋt
> [Releases page](https://github.com/CodaLilitari/framemend-portable/releases)
> anuka download. Holisso ilʋppa haknip hosh file available hosh ik
> anumpulo kiyo; immutable release record micha checksum yʋt Releases page
> anu̱ka pisa. GitHub im automatic source-code
> archive a̱ ik ishi kiyo. Bounded evidence micha limitation yʋt
> [v0.1.0 release notes](docs/release-notes/windows-cuda-v0.1.0.md)
> anu̱ka a̱sha; hardware, stability, ki̱ma visual quality moma im guarantee kiyo.
>
> **License warning / A̱lhpisa ikbi anumpa:** v0.1.0 im 20-component inventory
> yʋt 9 `verified` micha 11 `unverified` entry kanchi; detector weight, PCM
> weight, micha active E2FGVI/FuseFormer-derived-source finding a̱ ishi.
> Ilʋppʋt legal advice kiyo, micha build yʋt fully legally cleared hosh ik
> anumpulo kiyo. Warning a̱ acknowledge ma̱ ish read tuk bano hʋshi̱ kanchi;
> permission, license, ki̱ma right inla a̱ ik abini kiyo.
>
[English](README.md) | [Русский](README-ru.md) |
[Українська](README-uk.md) | [Deutsch](README-de.md) |
**Chahta Anumpa** | [简体中文](README-zh.md) |
[繁體中文](README-zh-Hant.md) | [日本語](README-ja.md) |
[한국어](README-ko.md) | [Español — Latinoamérica](README-es-419.md) |
[Português — Brasil](README-pt-BR.md) | [Français](README-fr.md) |
[ไทย](README-th.md) | [Tiếng Việt](README-vi.md)

**Documentation:** [Complete Windows user guide](docs/windows-user-guide.md) ·
[Visual Windows quick start](docs/windows-quick-start.md) ·
[Detailed one-click portable guide](one-click-portable.md) ·
[CLI reference](docs/cli-reference.md) ·
[Source, Python, and Web interfaces](docs/developer-guide.md) ·
[v0.1.0 release notes](docs/release-notes/windows-cuda-v0.1.0.md)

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
> interrupted-batch recovery, micha source-preservation yʋt **Andrei
> Pemberton** ([@andreipemberton](https://github.com/andreipemberton)) micha
> project im AI collaborator **Coda Lilitari** ikbi tuk. GitHub: [CodaLilitari](https://github.com/CodaLilitari). FrameMend fork repository micha release yʋt
> Andrei Pemberton hosh maintain micha publish.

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
upscale, manual interrupted-batch recovery, micha 14 selectable Web UI
locales. Temporal engine ki̱ma NVIDIA VFX isht toksʋli ma̱ CUDA yʋt poiyulla;
LaMa yʋt CPU fallback eshi, amba sʋlaha. Andrei Pemberton micha AI
collaborator Coda Lilitari yʋt achukmʋlichi tuk.

<table>
  <tr>
    <td width="50%">
      <h3 align="center">Watermark a̱ kashoffi tuk</h3>
      <video src="https://github.com/user-attachments/assets/8cdc075e-7d15-4d04-8fa2-53dd287e5f4c" width="100%"></video>
    </td>
    <td width="50%">
      <h3 align="center">Original</h3>
      <video src="https://github.com/user-attachments/assets/4f032fc7-97da-471b-9a54-9de2a434fa57" width="100%"></video>
    </td>
  </tr>
</table>

Video chimmi, ki̱ma ish permission eshi, mʋt bano a̱ isht toksʋli.

Fork development history yʋt [CHANGELOG.md](CHANGELOG.md) anu̱ka a̱sha.

## Fork ilʋppa im achukmʋlichi — Improvements

- Windows launcher yʋt ilet bootstrap micha folder katimma ho̱kia isht
  toksʋli.
- Portable layout yʋt updater-aware. v0.1.1 yʋt current one-time manual clean
  install boundary `C:\FM` ma̱: immutable RC.12/RC.13 package yʋt incompatible
  release parser micha archive-root contract a̱ ishi. v0.1.1 okla schema-2 update
  yʋt Web startup ma̱ offer, micha immutable GitHub release
  metadata, exact ZIP digest, managed-file inventory, micha final
  `launcher.dat` commit marker ittʋla match tuk bano apply.
- Private CPython 3.13.15 runtime micha FFmpeg yʋt extracted folder anu̱ka
  a̱sha.
- PyTorch 2.13.0 micha TorchVision 0.28.0 yʋt CUDA 13.0 micha RTX 50-series
  `sm_120` a̱ isht toksʋli.
- Runtime ilʋppa a̱ achukmʋlichi hosh pip 26.2.1, Gradio 6.25.0, FastAPI
  0.141.1, Starlette 1.6.0, Pillow 12.3.0, micha Requests 2.34.2 version moma
  yʋt exact isht ʋlhpisa. Diffusers 0.40.0 yʋt sharded-checkpoint path
  validation security fix a̱ ishi; Transformers 5.14.1 yʋt tested integration
  hosh ik inlʋcho kiyo; FFmpeg yʋt retained stable build
  `n8.1.2-34-g9b6c8969e0` a̱ ishi.
- DiffuEraser bounded 22×264×264 synthetic CUDA probe yʋt Diffusers 0.40.0
  micha RTX 5070 Ti pakna pass tuk; mask im outside pixel moma exact match.
  Ilʋppʋt bounded final-runtime evidence bano, real-video validation kiyo.
- **Browse and add videos** yʋt Windows multi-file picker a̱ tiwwi;
  Ctrl/Shift isht video lawa a̱ atokoli, button a̱ falamʋt click hosh file
  inla a̱ ibani, ki̱ma drag-and-drop isht ibani.
- GPU memory yʋt stable a̱sha ka, video yʋt achʋffa hosh queue anu̱ka
  toksʋli.
- **Watermark a̱ kashuffi**, NVIDIA same-resolution Denoise/Deblur, micha
  NVIDIA Upscale yʋt independent control. Processing moma off ma̱ bano batch
  yʋt reject.
- NVIDIA Denoise micha Deblur yʋt separately ki̱ma ittʋla on a̱ ikbi hinla.
  Tuklo on ma̱ order yʋt Denoise → Deblur → Upscale; overprocessing warning
  yʋt haiyaka.
- Supported CLI micha Python batch API yʋt Web UI im same
  `framemend.pipeline` a̱ ishi: processing, recovery, doctor diagnostics,
  model preparation, license inspection, micha cancellation.
- Web UI anumpa yʋt English, Russian, Ukrainian, German, Chahta Anumpa,
  Simplified Chinese, Traditional Chinese, Japanese, Korean, Latin American
  Spanish, Brazilian Portuguese, French, Thai, micha Vietnamese anu̱ka
  atokoli ahinla; **English yʋt default**.
- Cleaning engine ushta: LaMa yʋt pʋlhki, E2FGVI-HQ, optional ProPainter,
  micha experimental DiffuEraser.
- Unblend yʋt chi̱ clip bano a̱ kashuffi: measured watermark achʋffa im picture a̱
  falamichi, micha watermark inla moma a̱ refuse
- Optional NVIDIA VFX Denoise micha Deblur, separately ki̱ma ittʋla, mihmak optional Video Super
  Resolution, one final encode. Watermark removal on ma̱ native `*_clean`
  master yʋt default ma̱ kanchi; validated NVIDIA derivative **micha** fresh
  strong validation hosh generated clean file unchanged confirm tuk falama bano
  visible option isht omit ahinla.
- Hard scene cut micha watermark track jump yʋt temporal window a̱
  ibbak foka; scene ki̱ma corner inla a̱ ik ibbak pisa kiyo.
- Conservative, Standard, micha Wider mask coverage yʋt atokoli ahinla;
  scene-local box smoothing micha bounded gap recovery yʋt validate tuk.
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
  batch** panel. Schema 3 yʋt recoverable schema-1/schema-2 manifest a̱ in-place migrate
  micha completed output a̱ ik kancho kiyo.
- Recovery validation micha bounded error yʋt haiyaka; control micha
  server-side single-flight lock yʋt duplicate Resume a̱ bʋnna, micha Web UI
  yʋt current resume attempt hosh newly completed output bano publish.
- Gradio yʋt default hosh local `127.0.0.1` bano a̱ bind.

## CUDA poiyulla — Ʋmmona a̱ pisa

| Mode | Requirement | Notes |
|---|---|---|
| **LaMa (Pʋlhki / Fast)** | NVIDIA CUDA yʋt achukma, amba poiyulla kiyo — **NVIDIA CUDA recommended, not mandatory** | CPU fallback eshi, amba sʋlaha fehna |
| **E2FGVI-HQ (Temporal achukma / Quality)** | **NVIDIA GPU micha working CUDA driver yʋt poiyulla — required** | Temporal option; model yʋt need ma̱ download |
| **ProPainter (High quality)** | **NVIDIA CUDA yʋt poiyulla** | Optional non-commercial model pack ~0.19 GiB |
| **DiffuEraser (Experimental)** | **NVIDIA CUDA yʋt poiyulla** | ProPainter okla̱ ~8.86 GiB inla; sʋlaha fehna; bounded synthetic CUDA probe 22×264×264 yʋt RTX 5070 Ti pakna pass tuk, real-video validation kiyo |
| **Unblend (chi̱ watermark bano / your own mark)** | NVIDIA CUDA yʋt achukma, amba poiyulla kiyo — **NVIDIA CUDA recommended, not mandatory** | Private watermark profile yʋt poiyulla; FrameMend yʋt profile a̱ ship kiyo |
| **NVIDIA Denoise/Deblur micha Video Super Resolution (Optional)** | **NVIDIA CUDA yʋt poiyulla** | NVIDIA VFX 0.1.0.1; terms accept tukosh ~468 MiB download |
| **High-quality output** | Compatible NVIDIA driver/GPU yʋt achukma | NVENC P7/CQ16; NVENC toksʋli kiyo ma̱ x264 a̱ ilet atokoli |
| **Lossless master** | CPU FFV1 encoder yʋt portable runtime anu̱ka a̱sha | MKV file yʋt holisso fehna; archive micha editing isht ikbi |

Bootstrap yʋt **PyTorch 2.13.0+cu130** micha TorchVision 0.28.0+cu130
`sm_120` isht ʋlhpisa. User yʋt CUDA Toolkit, system Python, Git, FFmpeg
install, ki̱ma `PATH` inlʋchi a̱ poiyulla kiyo. DiffuEraser upstream
`requirements.txt` a̱ ik install kiyo; Torch sipokni a̱ atokoli hosh RTX
50-series path a̱ tibʋlli hinla.

Private runtime ilʋppa yʋt **CPython 3.13.15** micha **pip 26.2.1** a̱ ishi.
Runtime a̱ verified rebuild ma̱ launcher yʋt valid Gradio upload-cache hash
seed sipokni a̱ kanchi; interrupted-batch recovery yʋt compatible cached file
a̱ ʋlhpisa, source content validation a̱ ik shali kiyo.

## Windows one-click portable isht toksʋli

### Nana ʋt poiyulla — Requirements

- 64-bit Windows 10 22H2 ki̱ma Windows 11
- Ʋmmona ishtia ma̱ internet access
- Extracted folder yʋt writable a̱sha
- E2FGVI-HQ micha pʋlhki LaMa/NVENC ka, current NVIDIA driver

### Ishtia — Start

1. Releases page anu̱ka stable release a̱ verify tuklo, canonical Windows CUDA portable starter ZIP a̱ ishi
   micha SHA-256 file a̱ ishi.
   File hochefo ilʋppa yʋt file available hosh ilap ik anumpulo kiyo;
   ishi biniili hopaki immutable release record micha checksum a̱ confirm.
2. ZIP moma a̱ extract hosh app yʋt **`C:\FM`** anu̱ka a̱sha.
3. **`C:\FM\run.bat`** a̱ double-click.
4. Ʋmmona launch window a̱ ik akʋmmo; private runtime yʋt atahli achi̱.
5. App yʋt browser anu̱ka tiwa; video achʋffa ki̱ma video lawa a̱ queue
   achʋffa anu̱ka atokoli.

ZIP hochefo yʋt version a̱ ishi, yɔmmakosh anu̱ka `FM` folder bano
a̱sha. App yʋt `C:\FM` anu̱ka a̱sha hosh extract; ZIP anu̱ka direct
app a̱ ishtia iksho. Short root micha collision-safe staging hochefo yʋt
third-party path limit a̱ bʋnna, system-wide Windows long-path policy a̱
poiyulla kiyo. New automatic batch folder yʋt
`b_YYYYMMDD_HHMMSS_xxxxxx`; generated output/upload path yʋt 220 UTF-16-unit
Windows budget anu̱ka fit, source video hochefo micha content ik inlʋcho kiyo.

Starter ZIP iskitini yʋt runtime micha model holisso lawa a̱ ik ishi kiyo.
Ʋmmona launch yʋt verified **CPython 3.13.15** micha **pip 26.2.1** artifact,
**PyTorch 2.13.0+cu130** micha TorchVision 0.28.0+cu130 hash-locked wheels,
micha pinned FFmpeg
`n8.1.2-34-g9b6c8969e0` Windows build a̱ download. Detector micha cleaning
model pack yʋt need ma̱ download micha exact size/SHA-256 isht ʋlhpisa.
NVIDIA VFX yʋt starter ZIP anu̱ka iksho. NVIDIA terms a̱ accept tukosh app yʋt
official pinned `nvidia-vfx` 0.1.0.1 wheel **~468 MiB** a̱ download micha
**~793 MiB** user_data anu̱ka install. Public release yʋt lean starter ZIP bano;
NVIDIA wheel, DLL, model, micha local FullOffline build yʋt anu̱ka iksho.
Download yʋmma taha ma̱, folder a̱ hina inla ki̱ma drive inla pila hosh
system-wide software install kiyo hosh isht toksʋli ahinla.

Mutable file moma yʋt ilʋppa anu̱ka bano a̱sha:

Folder hochefo `python` micha `ffmpeg` yʋt fixed; checksum file yʋt `.sha256`
suffix a̱ ishi (full release hochefo yʋt `.zip.sha256` hosh taha).

```text
models/       verified model files
user_data/    outputs, caches, logs, temporary files, and Gradio uploads
python/       private Python and CUDA runtime
ffmpeg/       private FFmpeg and ffprobe
```

### Portable update

History ma̱ RC.12 yʋt first updater-aware release, yohmi hosh RC.11 micha
version sipokni yʋt RC.12 a̱ abeka ik banno kiyo. Yʋmmak transition imisht
manual RC.12 install hosh needed. Yʋt historical context, current install
instruction kiyo. Update prompt yʋt default **No**; user yʋt clear hosh agree
pimmo keyu ma̱ update ZIP a̱ ik download kiyo micha managed app file a̱ ik
ilaiyachi kiyo. Normal CLI command moma yʋt update prompt a̱ ik show kiyo
micha update a̱ hidden hosh ik install kiyo.

> **v0.1.1 current one-time clean install:** RC.12 micha RC.13 updater yʋt GitHub
> multi-release response a̱ correctly ik handle kiyo, micha old versioned ZIP
> root a̱ require. v0.1.1 a̱ manual hosh `C:\FM` anu̱ka clean install,
> micha previous folder a̱ rollback iksho hosh keep. Finished output micha
> setting bano a̱ copy; `python/`, `ffmpeg/`, updater transaction, cache, ki̱ma
> pending recovery state a̱ ik merge kiyo.

Automatic apply yʋt `CodaLilitari/framemend-portable` illi exact newer
immutable release bano. GitHub API yʋt exact ZIP im SHA-256 a̱ verify poiyulla;
internal `UPDATE_MANIFEST.json` yʋt managed file moma im size micha SHA-256 a̱
verify, micha `launcher.dat` yʋt manifest yʋmma a̱ bind poiyulla. Update taha
ma̱ FrameMend yʋt open bohli. Internet iksho, user yʋt No pimmo, ki̱ma
download/verification error a̱sha ma̱, installed version yʋt block iksho hosh
ishtia.

Update yʋt managed application file bano a̱ replace. `models/`, `python/`,
`ffmpeg/`, micha `user_data/` — outputs, logs, micha interrupted-batch recovery
data ho̱ moma — yʋt bano a̱sha.

Accepted app update taha ma̱, launcher yʋt Python ki̱ma PyTorch a̱ import bʋnna
ʋpa micha CUDA a̱ initialize bʋnna ʋpa exact private-runtime contract — schema,
version moma, micha new release im hash-locked dependency file im SHA-256 — a̱
check. Runtime yʋt exact match ma̱ reuse; stale ki̱ma mismatch ma̱ new release
lock illi rebuild. Last committed `python/` folder yʋt fixed rollback folder
`.fmold` ma̱ ʋpa ilatoba. FrameMend yʋt immediate previous runtime achʋffa
akaniohmi; six-character hochefo yʋt Windows path budget a̱ ikhana. Setup yʋt
promotion ilappa taha, new marker a̱ commit bʋnna ʋpa interrupted ma̱, next launch
yʋt verified `.fmold` a̱ restore. Portable release im dependency pins yʋt
authoritative. Custom dependency environment bʋnna ma̱ source installation isht
toksʋli poiyulla.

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

### Starter ki̱ma local full/offline portable ZIP ikbi

Builder yʋt default hosh starter package iskitini a̱ ikbi:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

Local development ka core runtime, FFmpeg, micha core model tuchina
preassembled full/offline ikbi hinla:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

Builder yʋt ZIP64 archive, `.zip.sha256` checksum, schema-6
`PORTABLE_BUILD.json`, exact managed-file `UPDATE_MANIFEST.json`, micha
manifest-bound `launcher.dat` commit marker yʋt `dist/` anu̱ka ikbi. Maintainer
im existing environment a̱ package kiyo; explicit application allowlist bano
a̱ copy. Release build yʋt dirty source tree a̱ ik isht toksʋlo. `-AllowDirty`
yʋt unpacked `-DEVELOPMENT-LOCAL-ONLY` stage bano ikbi; ZIP, checksum, update
manifest, micha `launcher.dat` ik ikbi kiyo. Yʋt publish iksho.

**FullOffline yʋt developer-local tooling bano.** Release script micha CI yʋt
public asset hosh a̱ ik upload kiyo. FFmpeg corresponding source, runtime SBOM,
Microsoft DLL rights, micha model license moma ik lushomo keyu, v0.1.1 public
boundary yʋt lean starter ZIP micha im SHA-256 bano a̱ ishi.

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

> **License warning:** Upstream E2FGVI-HQ micha checkpoint yʋt **CC BY-NC
> 4.0** hosh treat; commercial use yʋt ik ʋlhpeso, separate permission eshi
> kiyo hoke. Active FrameMend adaptation yʋt FuseFormer-derived source eshi;
> compared revision yʋt license ik publish kiyo. Component yʋt `unverified`
> micha noncommercial terms plus unresolved-license acknowledgment eshi;
> acknowledgment yʋt permission kiyo.

Temporal mode moma yʋt hard scene cut micha watermark-track boundary ma̱
reference window a̱ isht akʋmmichi. Scene ik ibbak a̱lhpiso ki̱ma watermark
corner inla yʋt clip achʋffa anu̱ka ik ibbak pisa kiyo; ilʋppʋt tearing micha
ghost a̱ iskitinichi.

### ProPainter — optional high quality

ProPainter verified pack yʋt **~0.19 GiB**, need ma̱ download, micha starter ZIP
anu̱ka iksho. S-Lab License 1.0 non-commercial terms a̱ pisa micha accept:

```powershell
.\python\python.exe -m framemend.model_packs install propainter --accept-noncommercial
```

### DiffuEraser — experimental

DiffuEraser yʋt ProPainter prior isht diffusion refinement a̱ ikbi. Im pack yʋt
**~8.86 GiB** inla; ProPainter falama ka **~9.05 GiB** total. 16 GB GPU ka,
native-resolution ROI, PyTorch SDPA, micha block CPU offload a̱ ishtia; CPU
offload yʋt sʋlaha fehna.

```powershell
.\python\python.exe -m framemend.model_packs install diffueraser --accept-noncommercial
```

> **Validation / Ʋlhpisa:** Manifest, resumable download, dependency isolation,
> clip boundary, micha offload wiring yʋt automated test eshi. Diffusers 0.40.0
> micha RTX 5070 Ti pakna bounded synthetic CUDA inference yʋt backend im
> minimum supported crop 256 pixel a̱ bilika — 22 frames, 264×264, micha
> two-step PCM — isht pass tuk. Model load yʋt 24.643 seconds, inference yʋt
> 19.186 seconds. Mask im outside pixel moma yʋt exact match; peak PyTorch
> allocation/reservation yʋt **5,716,349,440/5,989,466,112 bytes**. Teardown
> ilappat counter yamma 33,554,432 bytes ma̱ falama. Driver total use yʋt probe
> aiimma 5,093 MiB, probe ilappat 4,969 MiB. Ilʋppʋt minimum-compliant synthetic
> probe bano; representative real-video quality, duration, ki̱ma stability
> validation kiyo. DiffuEraser yʋt experimental micha sʋlaha fehna bano a̱sha;
> dependable work ka E2FGVI-HQ ki̱ma ProPainter a̱ ishi.

### Unblend — recovery, chi̱ watermark bano

Unblend yʋt watermark area a̱ repaint kiyo. Translucent watermark a̱ subtract, codec
change a̱ repair, micha watermark im outside pixel moma yʋt change kiyo. Account achʋffa
i̱ watermark bano isht toksʋli; private measured profile yʋt `models/unblend` anu̱ka
poiyulla. FrameMend yʋt profile a̱ ship kiyo micha download kiyo. Profile iksho ka, Web
UI yʋt engine a̱ list kiyo.

Unblend yʋt watermark im account name a̱ ʋmmona pisa. Account inla i̱ watermark eshi ka,
clip a̱ refuse micha change kiyo. Watermark iksho ka, clip yʋt re-encode kiyo hosh pass
through. Original 1280×704 micha 704×1280 file, 30 fps, 15 seconds a̱ bilika bano.
Detector micha model pack a̱ load kiyo; license acknowledgment yʋt poiyulla kiyo. Mask
coverage yʋt Unblend a̱ change kiyo.

Measured test, true picture ithana, 1,184 frames ka: watermark pixel accuracy yʋt
Unblend 44.1 dB PSNR, ProPainter 24.8 dB, DiffuEraser 24.2 dB. Ilʋppʋt account achʋffa
i̱ watermark bano; general benchmark kiyo.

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

## Optional NVIDIA cleanup micha upscale (rc.9)

Rc.9 yʋt NVIDIA Denoise, Deblur, micha Upscale controls a̱ independent ikbi. Portable
PyTorch/Gradio app ilʋppa anu̱ka isht toksʋli; **ComfyUI a̱ poiyulla kiyo**.
NVIDIA stage moma ka Windows x64, bundled CPython 3.13.15, working CUDA eshi
NVIDIA GeForce RTX GPU, micha current compatible NVIDIA driver yʋt poiyulla.
Studio micha Game Ready driver tuklo a̱ toksʋli hinla; long creator workload
isht Studio yʋt conservative recommendation, amba driver branch haknip hosh
stability guarantee kiyo.

- **Denoise:** default Off; on ma̱ own Strength default Low, ki̱ma Medium,
  High, Ultra.
- **Deblur:** independent micha default Off; own Strength Low, Medium, High,
  ki̱ma Ultra.
- Tuklo moma on a̱ ikbi hinla. UI yʋt texture loss, halo, micha
  overprocessing warning a̱ haiyaka.
- **Upscale:** default Off.
- **Target:** default UHD; FHD, QHD, UHD, micha 1.5x/2x/3x/4x; aspect ratio a̱
  kanchi. Target a̱ isht source ik warp kiyo micha ik downscale kiyo.
- **Upscale model:** default Standard High; Standard Ultra, Clean-source High,
  micha Clean-source Ultra. Standard mode yʋt typical compressed video ka;
  clean-source mode yʋt clean, high-bitrate input ka.
- **Codec:** default Auto. Output side tuklo 4096 px keyu ho̱ nihi ma̱ H.264;
  side achʋffa 4096 taha ma̱ HEVC. Explicit H.264 4096 taha ki̱ma side 8192
  taha ma̱ reject.

Cleanup ki̱ma upscale a̱ atokoli ma̱ NVIDIA terms control yʋt haiyaka.
Ʋmmona download tikba,
[NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/),
[AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/),
micha [Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)
a̱ accept. Mihmak official [`nvidia-vfx` 0.1.0.1](https://pypi.org/project/nvidia-vfx/)
yʋt `user_data` ʋlla download micha verify; ~468 MiB download yʋt ~793 MiB
installed. Lean public ZIP yʋt NVIDIA wheel, DLL, ki̱ma model a̱ ik
redistribute kiyo.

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
| Watermark + cleanup achʋffa + upscale | `*_clean_dn_up` / `*_clean_db_up` |
| Stage ushta moma | `*_clean_dn_db_up` |

Short suffix token yʋt `_clean` (watermark removal), `_dn` (Denoise), `_db`
(Deblur), micha `_up` (Upscale), processing order ma̱ a̱sha. Old recovery
manifest yʋt im recorded legacy filename a̱ kanchi.

Watermark removal yʋt off ikbi hinla hosh Denoise-only, Deblur-only, cleanup
tuklo, Upscale-only, ki̱ma supported cleanup-plus-upscale chain a̱ toksʋli.
Watermark removal, cleanup tuklo, micha Upscale moma off ma̱ bano batch yʋt
reject. Original file moma yʋt ik inlʋcho kiyo.

Watermark removal on ma̱ video moma yʋt achʋffa hosh clean. Default ma̱ native
`*_clean` master yʋt mihmak haiyaka. **Watermark-kashoffi master a̱ kanchi**
checkbox a̱ off ma̱, generated file yʋt validated NVIDIA derivative **micha**
fresh strong validation hosh generated `_clean` unchanged confirm tuk falama
bano omit. User yʋt file replace ki̱ma edit tuk ma̱ ik delete kiyo. Detector
micha cleaner yʋt unload, mihmak
isolated NVIDIA worker a̱ ishtia. Frame achʋffa hosh order ilʋppa:

```text
decode → optional Denoise → optional Deblur → optional Upscale → one download/final encode
```

**Denoise → Deblur → Upscale** yʋt FrameMend engineering inference. NVIDIA yʋt
cleanup tuklo moma same-resolution micha Deblur yʋt super resolution tikba
achukma hosh anumpuli, amba cleanup tuklo im exact order a̱ ik specify kiyo.
Noisy material a̱ Deblur ma̱ artifact a̱ chito ikbi hinla; tuklo atokoli ma̱
output a̱ pisa achukma.

Cleanup falama upscale ma̱ cleanup intermediate ik ikbo kiyo. Native
`*_clean` master yʋt default ma̱ kanchi. Checkbox off ma̱ generated file bano
validated derivative **micha** fresh strong validation hosh generated `_clean`
file unchanged hʋshi̱ confirm tuk falama kashoffi. User yʋt file a̱ replace
ki̱ma edit tuk ma̱ FrameMend yʋt ik delete kiyo. Failure, cancellation, ki̱ma
fatal NVIDIA setup ma̱ validated clean fallback yʋt retained hosh clear haiyaka
micha recoverable bano kanchi. Watermark-only job yʋt output achʋffa a̱ kanchi. Removal off ma̱
untouched source yʋt worker ʋlla direct ishi. Processing moma off ma̱ bano
batch yʋt reject.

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
> rotated, micha anamorphic source a̱ skip. Accepted input ka RGB pipe yʋt
> source-aware color range micha conversion matrix a̱ explicit ishi; FFmpeg
> implicit default a̱ ik ishi kiyo. API micha filter limit yʋt NVIDIA
> [Python API](https://docs.nvidia.com/maxine/vfx-python/latest/api.html) micha
> [Video Super Resolution documentation](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
> anu̱ka a̱sha.

Old two-effect cleanup-plus-upscale yʋt rc.8 hardware gate 2026-08-03 pass tuk. RTX
5070 Ti invocation tuchina yʋt OOM ki̱ma driver reset iksho hosh taha, micha
effect moma load tuk keyu 14.62 GiB free VRAM kanchi tuk. Denoise Low yʋt
high-frequency checker texture a̱ soft ikbi tuk; Cleanup yʋt default Off a̱sha
micha output pisa achukma. Ilʋppʋt rc.8 historical result bano. Rc.9 im new
Denoise → Deblur → Upscale chain yʋt separate
[bounded RTX 5070 Ti test](docs/validation/rc9-rtx-5070-ti.md) pass tuk:
full-chain invocation tuchina, cleanup-only, HEVC above 4096, cancellation
micha recovery, audio sync, worker exit, micha VRAM return yʋt OOM ki̱ma driver
reset iksho hosh taha tuk. Synthetic pattern ma̱ edge smoothing micha mild
halo/ringing pisa tuk; chain yʋt advanced source-dependent option a̱sha.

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
b_YYYYMMDD_HHMMSS_xxxxxx\
```

Source-run Web UI yʋt default
`<repository>\gradio_outputs\b_YYYYMMDD_HHMMSS_xxxxxx\`, ki̱ma
`FRAMEMEND_DATA_DIR` set ma̱ path yamma taloha. Supported CLI yʋt default hosh
`user_data\cli_outputs\b_<timestamp>_<id>\` a̱ ishi; `--output-dir`
yʋt batch folder a̱ atokoli micha `--output` yʋt input achʋffa ka output file
achʋffa a̱ atokoli.
Automatic output micha upload path yʋt processing hoponi ma̱ conservative 220
UTF-16-unit Windows budget a̱ fit; source file yʋt ik rename kiyo micha ik
change kiyo.

Removal on ma̱ GPU memory yʋt stable a̱sha ka, video yʋt achʋffa hosh
toksʋli; detector micha cleaner yʋt cleaning phase ʋlla bano loaded hosh
a̱sha. Direct NVIDIA mode ma̱ yʋt ik load kiyo: original input yʋt isolated
NVIDIA worker ʋlla ishi; worker yʋt selected effect batch ʋlla load micha
falama exit. Video achʋffa yʋt lushoma ma̱, mihmak completed-files list anu̱ka
haiyaka micha displayed output folder anu̱ka ilatoba.

Normal output yʋt source container suffix a̱ ihollo; lossless master yʋt
`_clean.mkv`. Example yʋt `name_clean.mp4`, `name_clean.mov`, micha
`name_clean.mkv`; hochefo collision ma̱ numeric suffix bano a̱ ibani.

**Result ZIP iksho.** Web UI yʋt batch moma taha a̱ ik hoyo; ZIP a̱ ik ikbo.
Individual video lushoma achʋffa moma yʋt mihmak output folder anu̱ka
ilatoba micha UI anu̱ka haiyaka.

Removal micha NVIDIA stage achʋffa on ma̱, native cleaning output yʋt ʋmmona
ikbi. Mihmak remover a̱ unload micha successful output moma yʋt NVIDIA phase
anu̱ka toksʋli. Master moma yʋt default ma̱ kanchi; checkbox off ma̱ validated
NVIDIA derivative **micha** fresh strong validation hosh generated `_clean`
unchanged confirm tuk falama bano derivative a̱ kanchi. Suffix yʋt table taloha
a̱lhpisa. NVIDIA cleanup falama
upscale ma̱ final derivative bano encode.

Removal off ma̱ selected NVIDIA stage yʋt original input a̱ direct ishi;
intermediate `name_clean.*` iksho micha original yʋt untouched a̱sha.

**Batch yʋt isht kobafa** a̱ click ma̱ cancel signal yʋt GPU queue okla̱
outside hosh bínni. NVIDIA processing ma̱ supervisor yʋt worker process tree
a̱ safe kobafa; completed output, native master, micha original input moma yʋt
kanchi. Cleaner ki̱ma verified download yʋt running ma̱, next safe point ma̱
cooperative stop.

### Interrupted batch a̱ recover

Web UI micha CLI im shared pipeline yʋt setup falama micha validated item/stage
achʋffa falama schema-3 `batch_state.json` a̱ atomic sʋ bhi̱li. Exact setting,
source fingerprint, intended
output, completed validation, failure, cancellation, micha pending work yʋt
kanchi. Launch falama recoverable manifest eshi ma̱ bano **Recover interrupted
batch** panel yʋt haiyaka.

Default run micha Web UI ka, batch achʋffa yʋt unique folder a̱ ishi; yʋmmak
`batch_state.json` yʋt output folder yʋmmak a̱sha. CLI yʋt reused `--output-dir`
ki̱ma `--output` ishi ma̱, later run yʋt old recovery data a̱ ik overwrite
kiyo hosh manifest yʋt output folder im `.fm-b\<batch-id>.json` ʋlla isolated
a̱ ishi. Manifest yʋmma pisa hinla hosh
`framemend recover --root <output-folder>` a̱ ishi. Old
`processed_*\batch_state.json` micha
`.framemend-batches\<batch-id>\batch_state.json` yʋt im place ma̱ read ahinla;
verified output a̱ ik rename kiyo.

Resume yʋt manual bano: exact setting a̱ fala̱ma, existing output a̱ verify,
micha pending/interrupted work bano retry. Dismiss yʋt batch a̱ abandoned
mark, amba source, output, log, ki̱ma manifest a̱ ik delete kiyo. Recoverable
schema-1/schema-2 manifest haiyaka ma̱ schema 3 ʋlla atomic in-place migration ikbi;
completed output a̱ ik kancho kiyo. CLI ka `framemend recover` a̱ ishi.

## Supported command line micha Python pipeline

Portable user yʋt **`framemend-cli.bat`** a̱ ishi. Source ki̱ma installed
package user yʋt `framemend` ki̱ma `python -m framemend` a̱ ishi. Supported
command yʋt:

- `framemend process`
- `framemend recover`
- `framemend doctor`
- `framemend models status|install`
- `framemend licenses [--json]`
- `framemend web [--open-browser]`

`process` yʋt file lawa ki̱ma folder lawa a̱ ishi. Folder yʋt default
non-recursive; `--recursive` ma̱ recursion a̱ ishi. Watermark removal, cleanup
achʋffa ki̱ma tuklo, Upscale, micha supported chain moma a̱ ishi. CLI yʋt
component term a̱ silently ik accept kiyo. Flag, output rule, example, recovery,
micha exit code ka [complete CLI reference](docs/cli-reference.md) a̱ pisa.

Web UI, CLI, micha supported Python batch API yʋt `framemend.pipeline` im
adapter. Rc.9 yʋt clean namespace break: `sorawm` import shim iksho, `SoraWM`
alias iksho, micha `SORAWM_*` environment-variable fallback iksho. Recoverable
batch data yʋt data preservation ka migrate, API compatibility ka kiyo.
[Developer guide](docs/developer-guide.md) a̱ pisa.

## Web UI anumpa

Local page pakna selector yʋt:

- English (`en`) — **default**
- Russian / Русский (`ru`)
- Ukrainian / Українська (`uk`)
- German / Deutsch (`de`)
- Chahta Anumpa (`cho`)
- Simplified Chinese / 简体中文 (`zh-Hans`)
- Traditional Chinese / 繁體中文 (`zh-Hant`)
- Japanese / 日本語 (`ja-JP`)
- Korean / 한국어 (`ko-KR`)
- Latin American Spanish / Español — Latinoamérica (`es-419`)
- Brazilian Portuguese / Português — Brasil (`pt-BR`)
- French / Français (`fr-FR`)
- Thai / ไทย (`th-TH`)
- Vietnamese / Tiếng Việt (`vi-VN`)

Ilʋppa yʋt in-app locale 14 hosh atokoli ahinla. Simplified
Chinese micha Traditional Chinese yʋt selector a̱ separately atokoli; browser
ono operating system im anumpa a̱ automatically ishi kiyo.

OpenAI im [Sora 2 launch page](https://openai.com/index/sora-2/) yʋt United
States micha Canada initial rollout a̱ holissochi, amba country moma popularity
number a̱ publish kiyo. [Historical Android launch im independent report](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/)
yʋt United States, Canada, Japan, South Korea, Taiwan, Thailand, micha Vietnam
a̱ anumpuli. Ilʋppʋt current service availability im claim kiyo. Audience anumpa 7 yʋt OpenAI im official
[Japanese](https://openai.com/ja-JP/index/sora-2/),
[Korean](https://openai.com/ko-KR/index/sora-2/),
[Latin American Spanish](https://openai.com/es-419/index/sora-2/),
[Brazilian Portuguese](https://openai.com/pt-BR/index/sora-2/),
[French](https://openai.com/fr-FR/index/sora-2/),
[Thai](https://openai.com/th-TH/index/sora-2/), micha
[Vietnamese](https://openai.com/vi-VN/index/sora-2/) Sora 2 localizations
isht atokoli. Popularity, availability, endorsement, ki̱ma country rollout
im proof kiyo.
Anumpa ilʋppa yʋt launch-market micha broader audience coverage bano;
verified popularity ranking kiyo.
OpenAI localized page moma yʋt original Sora experience April 26, 2026
discontinued a̱ now hosh ia; current product availability im proof kiyo.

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

Source installation im reproducible baseline yʋt CPython 3.13.15. Supported
Windows/Linux x86-64 system anu̱ka project yʋt PyTorch 2.13.0 micha CUDA 13.0
a̱ atokoli. Manual source environment ka, FFmpeg a̱ install ki̱ma `ffmpeg/`
anu̱ka talali.

Supported web command a̱ ishtia; browser yʋt automatic ik tiwa kiyo:

```bash
python -m framemend web
```

Browser automatic tiwa bʋnna ma̱ `--open-browser` a̱ ibani. Portable `run.bat`
yʋt browser-oriented launcher bano kanchi.

Supported Python batch isht toksʋli:

```python
from pathlib import Path

from framemend import BatchRequest, BatchSettings, process_batch

result = process_batch(
    BatchRequest(
        inputs=(Path("input.mp4"),),
        output_dir=Path("outputs"),
        settings=BatchSettings(
            watermark=True,
            cleaner="lama",
            preserve_clean_master=True,
            accept_unresolved_licenses=True,
        ),
    )
)

for output in result.outputs:
    print(output)
```

## Advanced overrides

Portable default yʋt RTX 5070 Ti isht ʋlhpisa. Environment variable ilʋppa
yʋt optional:

- `FRAMEMEND_DETECTION_BATCH_SIZE`
- `FRAMEMEND_INPAINT_BATCH_SIZE`
- `FRAMEMEND_UNBLEND_BATCH_SIZE`
- `FRAMEMEND_USE_NVENC=0` — software x264 a̱ force
- `FRAMEMEND_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
- `FRAMEMEND_MASK_COVERAGE=conservative|standard|wider`
- `FRAMEMEND_NVENC_PRESET`, `FRAMEMEND_NVENC_CQ`, micha `FRAMEMEND_NVENC_MULTIPASS`
- `FRAMEMEND_GRADIO_PORT` — fixed local port
- `FRAMEMEND_E2FGVI_CLIP_LENGTH`
- `FRAMEMEND_E2FGVI_OVERLAP`
- `FRAMEMEND_E2FGVI_NEIGHBOR_STRIDE`
- `FRAMEMEND_E2FGVI_MAX_REFS`
- `FRAMEMEND_E2FGVI_ROI_MARGIN`
- `FRAMEMEND_E2FGVI_MASK_PADDING`
- `FRAMEMEND_E2FGVI_MAX_ROI_PIXELS`
- `FRAMEMEND_E2FGVI_BF16`
- `FRAMEMEND_E2FGVI_COMPILE`

## Dataset

Original author yʋt labelled detector dataset a̱
[Hugging Face](https://huggingface.co/datasets/LLinked/sora-watermark-dataset)
pakna publish tuk.

## License micha notices

> **Technical compliance audit bano; legal advice kiyo.** Unresolved entry yʋt
> unresolved bano kanchi. FrameMend Portable v0.1.1 yʋt fully legally cleared
> hosh ik anumpulo kiyo. Terms accept ki̱ma warning acknowledge ma̱ permission
> a̱ ik abini kiyo, micha intended use/redistribution rights review a̱ ik
> taloa kiyo.

FrameMend Portable yʋt linkedlist771 im SoraWatermarkCleaner im Apache-2.0
fork; root [LICENSE](LICENSE) yʋt kanchi. Project ilʋppa yʋt independent micha
linkedlist771, OpenAI, ki̱ma NVIDIA okla̱ ik ittibapishi kiyo micha ik endorse
kiyo.
Optional/runtime component yʋt im license eshi:

- Upstream E2FGVI-HQ/checkpoint — **CC BY-NC 4.0**, non-commercial; active
  adaptation yʋt FuseFormer-derived source no-license compared revision eshi,
  yʋt component `unverified` bano
- ProPainter — **S-Lab License 1.0**, non-commercial
- Modified vendored ProPainter/RAFT micha DiffuEraser source mapping yʋt
  complete kiyo; entry yʋt `unverified`
- Stable Diffusion components — **CreativeML Open RAIL-M**
- NVIDIA VFX 0.1.0.1 — **proprietary, separate NVIDIA terms**
- Ultralytics package — AGPL-3.0 full text micha source location included;
  detector weight rights yʋt unresolved
- LaMa/Big-LaMa micha SpyNet/OpenMMLab — code micha weight provenance yʋt
  separately record; code license yʋt weight license hosh ik assume kiyo.
  Weight rights independently verified kiyo ma̱ entry yʋt
  `unverified`/unresolved bano
- PCM pinned weights — repository yʋt license ik declare kiyo; **unresolved**,
  Apache-2.0 kiyo
- Portable bootstrap im FFmpeg build — GPL
- FullOffline — developer-local bano; public upload asset kiyo

Use, redistribution, ki̱ma commercial deployment tikba,
[LICENSE_SCOPE.md](LICENSE_SCOPE.md) im source-license boundary, full
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), machine-readable
[THIRD_PARTY_COMPONENTS.json](THIRD_PARTY_COMPONENTS.json), micha dated
[v0.1.0 technical license audit](docs/license-audit/windows-cuda-v0.1.0.md)
a̱ pisa. Manifest yʋt version, source revision, hash, license file,
redistribution status, acceptance requirement, micha
`verified`/`unverified` status a̱ kanchi.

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
- **Andrei Pemberton**
  ([@andreipemberton](https://github.com/andreipemberton)) micha **Coda Lilitari**
  (project im AI collaborator) —
  portable Windows runtime, CUDA/RTX 50-series optimization,
  streaming batch queue, 14 selectable Web UI locales, engine ushta integration,
  scene/track boundary safety, verified on-demand packs, sequential NVIDIA VFX
  cleanup/upscale, interrupted-batch recovery, NVENC path, micha reliability
  improvements
- [IOPaint](https://github.com/Sanster/IOPaint) — focused LaMa runtime path im
  foundation
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI) — temporal inpainting
  architecture
- [ProPainter](https://github.com/sczhou/ProPainter) micha
  [DiffuEraser](https://github.com/lixiaowen-xw/DiffuEraser) — optional
  video-inpainting architecture
- [NVIDIA Video Effects](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
  — optional separately licensed Video Super Resolution runtime. Project
  ilʋppa yʋt NVIDIA okla̱ ik ittibapishi kiyo micha ik endorse kiyo.
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) — object
  detection

Yakoke, Chahta anumpa speaker micha community reviewer moma.
