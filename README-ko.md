# FrameMend Portable

> **v0.1.1 — 계정 이전 전용:** 공식 저장소는 [CodaLilitari](https://github.com/CodaLilitari)/[framemend-portable](https://github.com/CodaLilitari/framemend-portable)입니다.
> 관리자에 따르면 두 GitHub 계정 모두 제한된 상태입니다. 아래 링크는 예정된 릴리스 파일을 가리키며, 게시 완료나 공개 접근 가능성을 증명하지 않습니다.
> 기존 패키지는 계정을 자동으로 전환하지 않습니다. 검증된 ZIP을 새 폴더에 풀고 기존 설치를 보존하십시오. [수동 이전 안내](docs/account-migration.md)를 참조하십시오. 로컬로 전달받은 패키지는 GitHub 공개 접근 없이 설치할 수 있지만, 첫 실행의 구성 요소 다운로드에는 네트워크 연결이 필요합니다.
> 처리 코드와 의존성은 변경되지 않았습니다. v0.1.0 테스트 결과와 RC.14 화면 이미지는 과거 기록이며, 새로운 GPU 테스트를 수행했다는 의미가 아닙니다.
> [FrameMend-Portable-Windows-CUDA-v0.1.1.zip](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip) · [SHA-256](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256)

> **수정 고지:** 이 README는 FrameMend Portable 포크가
> [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> 에서 수정한 문서입니다. [CHANGELOG.md](CHANGELOG.md)를 참조하십시오.

**Windows용 Sora 워터마크 제거기 — NVIDIA GeForce RTX GPU, CUDA 가속,
확장된 시간적 클린업에 최적화된 독립 포터블 포크입니다.**

> **v0.1.1 안정 릴리스 식별 정보:** 릴리스 태그는
> `windows-cuda-v0.1.1`입니다. 공개 바이너리 자산으로 허용되는 파일은
> `FrameMend-Portable-Windows-CUDA-v0.1.1.zip`과 그 옆의
> `.zip.sha256`뿐입니다. 공개되어 있다면
> [Releases 페이지](https://github.com/CodaLilitari/framemend-portable/releases)
> 에서 정확히 그 이름의 파일을 다운로드하십시오. GitHub가 자동 생성하는 소스 코드
> 아카이브를 포터블 앱으로 사용하지 마십시오. 이 문서만으로는 자산이 현재 제공된다는
> 사실이 입증되지 않습니다. Releases 페이지의 변경 불가능한 릴리스 기록과 체크섬을
> 확인하십시오. 범위가 제한된 v0.1.0 증거는
> [릴리스 노트](docs/release-notes/windows-cuda-v0.1.0.md)에 기록되어
> 있으며, 모든 하드웨어, 안정성, 호환성, 화질을 보장하지 않습니다.
>
> **기술적 라이선스 경고:** v0.1.0의 20개 구성 요소 인벤토리에는
> `verified` 9개와 `unverified` 11개가 기록되어 있습니다. 미검증 항목에는
> 감지기 가중치, PCM 가중치, 현재 E2FGVI/FuseFormer 파생 소스 문제가 포함됩니다.
> 이는 법률 자문이 아니며, 이 빌드가 라이선스 문제를 완전히 해결했다고 주장하지 않습니다.
> 경고 확인은 검토 사실만 기록합니다. 허가를 만들거나 라이선스 문제를 해소하거나
> 추가 권리를 부여하지 않습니다.
>
[English](README.md) | [Русский](README-ru.md) |
[Українська](README-uk.md) | [Deutsch](README-de.md) |
[Chahta Anumpa](README-cho.md) | [简体中文](README-zh.md) |
[繁體中文](README-zh-Hant.md) | [日本語](README-ja.md) | **한국어** |
[Español — Latinoamérica](README-es-419.md) |
[Português — Brasil](README-pt-BR.md) | [Français](README-fr.md) |
[ไทย](README-th.md) | [Tiếng Việt](README-vi.md)

**문서:** [Windows 전체 사용자 가이드](docs/windows-user-guide.md) ·
[Windows 시각적 빠른 시작](docs/windows-quick-start.md) ·
[원클릭 포터블 상세 가이드](one-click-portable.md) ·
[CLI 참조](docs/cli-reference.md) ·
[소스, Python 및 Web 인터페이스](docs/developer-guide.md) ·
[v0.1.0 릴리스 노트](docs/release-notes/windows-cuda-v0.1.0.md)

> **독립 포크 고지:** FrameMend Portable은 **linkedlist771**이 만들고
> Apache-2.0으로 배포한
> [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> 의 독립 포크입니다. linkedlist771, OpenAI 또는 NVIDIA와 제휴하지 않았으며
> 이들의 보증을 받지 않았습니다.
>
> 이 포크의 Windows 포터블 환경, RTX 50 시리즈 CUDA 프로필, 배치 큐,
> 4개 엔진 클리닝 경로, 고급 장면/트랙 경계 안전 시간적 클린업,
> 선택적 NVIDIA VFX 클린업과 Video Super Resolution, NVENC 경로,
> 중단 배치 복구 및 소스 보존 강화는 **Andrei Pemberton**
> ([@andreipemberton](https://github.com/andreipemberton))과
> AI 코딩 협업자 **Coda Lilitari**가
> 함께 개발했습니다. FrameMend 포크 저장소와 릴리스는 Andrei Pemberton이
> 관리하고 게시합니다.

FrameMend Portable은 YOLO 모델로 움직이는 Sora 워터마크를 감지하고 감지된 영역을
인페인팅합니다. 소유한 동영상이나 수정 권한이 있는 동영상에만 사용하십시오.

포크 개발 이력은 [CHANGELOG.md](CHANGELOG.md)에 기록됩니다.

**프로젝트 설명:** FrameMend Portable은 다중 파일 배치 처리, 개별 클린 출력,
LaMa, E2FGVI-HQ, ProPainter, 실험적 DiffuEraser, 소스 충실 NVENC 및
lossless-master 출력 프로필, 선택적 동일 해상도 NVIDIA VFX 클린업과 업스케일,
RTX 50 시리즈 CUDA 조정, 확장된 시간적 클린업, 수동 중단 배치 복구,
선택 가능한 14개 Web UI 언어를 갖춘 독립 Windows 포터블 Sora 워터마크 제거기입니다.
모든 시간적 엔진과 NVIDIA VFX 처리에는 CUDA가 필요합니다.
LaMa에는 더 느린 CPU 폴백이 있습니다. Andrei Pemberton과 AI 협업자 Coda Lilitari가
개발했습니다.

<table>
  <tr>
    <td width="50%">
      <h3 align="center">워터마크 제거 후</h3>
      <video src="https://github.com/user-attachments/assets/8cdc075e-7d15-4d04-8fa2-53dd287e5f4c" width="100%"></video>
    </td>
    <td width="50%">
      <h3 align="center">원본</h3>
      <video src="https://github.com/user-attachments/assets/4f032fc7-97da-471b-9a54-9de2a434fa57" width="100%"></video>
    </td>
  </tr>
</table>

## 이 포크의 개선 사항

- 자체 부트스트랩 방식이며 위치에 종속되지 않는 Windows 런처
- 업데이터를 인식하는 포터블 레이아웃. v0.1.1이 현재의 일회성 수동 새 설치
  경계이며 위치는 `C:\FM`입니다. 변경 불가능한 RC.12/RC.13 패키지는 릴리스
  파서와 아카이브 루트 계약이 호환되지 않습니다. v0.1.1 이후 스키마 2 업데이트는
  Web 시작 시 제안되며 변경 불가능한 GitHub 릴리스 메타데이터,
  정확한 ZIP 다이제스트, 내부 관리 파일 인벤토리, 최종 `launcher.dat`
  커밋 마커가 모두 일치할 때만 적용됩니다
- 압축을 푼 폴더 안에 유지되는 전용 CPython 3.13.15 런타임과 FFmpeg
- CUDA 13.0의 PyTorch 2.13.0과 TorchVision 0.28.0,
  RTX 50 시리즈(`sm_120`) 네이티브 지원
- pip 26.2.1, Gradio 6.25.0, FastAPI 0.141.1, Starlette 1.6.0,
  Pillow 12.3.0, Requests 2.34.2로 조정된 런타임 보안 갱신,
  Diffusers 0.40.0의 분할 체크포인트 경로 검증 수정. 검증된
  Transformers 5.14.1은 유지하고 FFmpeg는 보존 기간이 긴 안정 빌드
  `n8.1.2-34-g9b6c8969e0`으로 이동
- 아래의 제한적 DiffuEraser 게이트를 Diffusers 0.40.0에서 반복 실행.
  RTX 5070 Ti에서 22×264×264 합성 CUDA 프로브가 마스크 밖 픽셀의 완전 일치로 통과했습니다.
  이는 해당 제한 프로브에 대한 최종 런타임 증거일 뿐, 대표적인 실제 동영상 검증이 아닙니다
- 클릭으로 찾는 다중 동영상 선택, 반복 추가 선택, 끌어다 놓기
- 독립적인 **워터마크 제거** 토글과 선택적 동일 해상도 NVIDIA Denoise/Deblur,
  선택적 업스케일. 워터마크 제거 없이 클린업만, 업스케일만 또는 지원되는
  모든 체인을 실행할 수 있으며 모든 처리 단계가 꺼진 배치만 거부합니다
- Denoise와 Deblur를 각각 또는 함께 선택할 수 있습니다. 고급 체인은
  Denoise → Deblur → Upscale 순서로 실행되며 질감 손실, 헤일로,
  링잉 및 과도한 처리 가능성을 경고합니다
- Web UI와 같은 `framemend.pipeline` 서비스를 사용하는 지원 CLI와 Python
  배치 API. 처리, 복구, 진단, 모델 준비, 라이선스 검사, 취소를 포함합니다
- 영어, 러시아어, 우크라이나어, 독일어, 현대 촉토어, 중국어 간체와 번체,
  라틴 아메리카 스페인어, 브라질 포르투갈어, 프랑스어, 일본어,
  한국어, 태국어, 베트남어 Web UI를 선택 가능. 기본값은 항상 영어
- 4개 클리닝 엔진: 빠른 프레임 배치 LaMa, E2FGVI-HQ,
  선택적 ProPainter, 실험적 DiffuEraser
- 본인 영상을 위한 별도 엔진 Unblend: 측정된 하나의 워터마크 아래 영상을 계산으로 복원하고 다른 워터마크는 모두 거부
- 소스 해상도의 NVIDIA VFX Denoise 및/또는 Deblur를 수행한 뒤
  선택적 Video Super Resolution을 순차 실행하며 최종 인코딩은 한 번만 수행.
  네이티브 `*_clean` 마스터는 기본적으로 유지되며 체인된 NVIDIA 결과 검증과
  생성된 클린 파일이 변경되지 않았음을 확인하는 새로운 강한 검증이 모두 성공한
  경우에만 생략할 수 있는 표시 옵션이 있습니다
- 하드 장면 전환과 워터마크 트랙 점프에서 시간적 추론을 분리하여,
  관련 없는 샷이나 다른 워터마크 위치가 하나의 모델 창에 섞이지 않게 함
- 검증된 장면별 상자 평활화와 제한적 간격 복구를 갖춘
  Conservative, Standard, Wider 마스크 범위
- balanced, 고품질 H.264, FFV1 lossless-master 출력 프로필,
  NVENC 가속과 자동 x264 폴백
- 워터마크가 감지되지 않을 때 재인코딩하지 않는 정확한 패스스루
- 비트 단위 호환 오디오 복사, 호환성을 위해 필요한 경우에만 고품질 AAC 폴백
- 편집 출력 형식이 허용하는 범위에서 소스 프레임률, 색상 태그,
  컨테이너 메타데이터, 챕터 보존
- Python, pip, FFmpeg 및 세 모델 파일을 위한 완전 해시 고정 Windows 종속성,
  SHA-256 검증 및 원자적 설치
- 앱 로컬 Microsoft C++ 런타임 파일로 PyTorch가 사전 설치된
  Visual C++ Redistributable에 의존하지 않음
- 로컬 캐시, 모델, 임시 파일, 로그, 출력.
  개발자의 AppData나 Torch 캐시에 의존하지 않음
- 성공적으로 클리닝된 영상을 보존하는 오디오 병합 복구
- 원자적 `batch_state.json` 매니페스트와 현지화된 수동
  **중단 배치 복구** 패널. 완료 파일을 재검증하고 보류 또는 중단된 작업만 재시도합니다.
  스키마 3은 강한 소스 다이제스트를 추가하고, 완료 출력을 버리지 않은 채
  복구 가능한 스키마 1/2 매니페스트를 읽습니다. 좁게 제한된 기존 Gradio 캐시 검사는
  경로, 크기, 변경 콘텐츠 거부를 약화하지 않고 타임스탬프만 바뀐 쓰기를 증명할 수 있습니다
- 복구 검증과 제한 오류를 표시. 컨트롤과 서버 측 단일 실행(single-flight) 잠금이
  중복 Resume 요청을 방지하고, Web UI는 현재 재개 시도에서 새로 완료된 출력만 게시
- 기본적으로 `127.0.0.1`에만 바인딩되는 로컬 Gradio

## CUDA 요구 사항 — 먼저 읽으십시오

| 모드 | 요구 사항 | 참고 |
|---|---|---|
| **LaMa (Fast)** | NVIDIA CUDA 권장, 필수 아님 | 훨씬 느린 CPU 폴백 있음 |
| **E2FGVI-HQ (Temporal Quality)** | **정상 작동하는 CUDA 드라이버가 있는 NVIDIA GPU 필요** | 검증된 시간적 옵션. 모델은 필요할 때 다운로드 |
| **ProPainter (High Quality)** | **NVIDIA CUDA 필요** | 선택적 약 0.19 GiB 비상업 모델 팩 |
| **DiffuEraser (Experimental)** | **NVIDIA CUDA 필요** | ProPainter 이후 약 8.86 GiB 추가. 매우 느림. RTX 5070 Ti에서 제한적인 22×264×264 합성 CUDA 프로브 한 번 통과, 대표적인 실제 동영상 검증은 아님 |
| **Unblend(측정된 본인 워터마크)** | NVIDIA CUDA 권장, 필수 아님 | FrameMend에 포함되지 않는 비공개 워터마크 프로필 필요 |
| **NVIDIA Denoise/Deblur 및 Video Super Resolution(선택)** | **NVIDIA CUDA 필요** | NVIDIA VFX 0.1.0.1 고정. 최초 사용 시 NVIDIA 약관 동의 및 약 468 MiB 다운로드 필요 |
| **고품질 출력** | 호환 NVIDIA 드라이버/GPU 권장 | NVENC P7/CQ16. 자동 x264 폴백 |
| **Lossless master** | CPU FFV1 인코더 포함 | 매우 큰 MKV. 보관/편집용 |

부트스트랩은 런타임을 **PyTorch 2.13.0+cu130**과
TorchVision 0.28.0+cu130으로 고정하고 `sm_120`을 네이티브 지원합니다.
CUDA Toolkit, 시스템 Python, Git, FFmpeg를 설치하거나 `PATH`를 수정할 필요가 없습니다.
CUDA 모드에는 최신 NVIDIA 디스플레이 드라이버가 필요합니다.
선택 백엔드의 상위 종속성 정의를 이 런타임 위에 설치하지 마십시오.
DiffuEraser 상위 버전은 입증된 RTX 50 시리즈 경로를 제거할 오래된 Torch 빌드를 고정합니다.

갱신된 전용 런타임은 **CPython 3.13.15**와 **pip 26.2.1**을 사용합니다.
Gradio 6.25.0, FastAPI 0.141.1, Starlette 1.6.0, Pillow 12.3.0,
Requests 2.34.2가 이전 Web/런타임 스택을 대체합니다.
검증된 런타임 재구축 중 런처는 유효한 기존 Gradio 업로드 캐시 해시 시드를 보존하여
중단 배치 복구가 호환 캐시를 계속 인증할 수 있게 합니다. 소스 콘텐츠 검증을 약화하지 않습니다.

## Windows 원클릭 포터블 사용

### 요구 사항

- 64비트 Windows 10 22H2 또는 Windows 11
- 최초 실행 시 인터넷 연결
- 쓰기 가능한 압축 해제 폴더
- E2FGVI-HQ용 최신 NVIDIA 드라이버(빠른 LaMa/NVENC 처리에도 사용)

### 시작

1. Releases 페이지에서 v0.1.1을 확인한 뒤
   `FrameMend-Portable-Windows-CUDA-v0.1.1.zip`
   스타터와 그 옆의
   `.zip.sha256`
   를 다운로드합니다. 이 파일 이름만으로는 제공 여부가 입증되지 않으므로
   사용 전에 변경 불가능한 릴리스 기록과 체크섬을 확인하십시오.
2. 전체 ZIP의 압축을 풀어 앱을 **`C:\FM`**에 둡니다.
3. **`C:\FM\run.bat`**를 두 번 클릭합니다.
4. 전용 런타임을 준비하는 동안 최초 실행 창을 닫지 마십시오.
5. 앱이 브라우저에서 열립니다. 같은 큐에 동영상 하나 또는 전체 배치를 선택합니다.

ZIP에는 짧은 최상위 폴더 `FM` 하나만 있습니다. ZIP 안에서 앱을 직접 실행하지 마십시오.
`C:\FM`과 앱의 짧고 충돌 안전한 스테이징 이름은 시스템 전체 Windows long-path
정책 없이 알려진 타사 경로 제한을 피합니다. 새 자동 배치 폴더는
`b_YYYYMMDD_HHMMSS_xxxxxx`를 사용하고, 생성되는 출력/업로드 경로는
소스 동영상을 이름 변경하거나 수정하지 않은 채 Windows의 220 UTF-16 단위 예산에 맞춰집니다.

작은 스타터 ZIP은 수 GiB 런타임과 모델 가중치를 의도적으로 제외합니다.
최초 실행 시 검증된 **CPython 3.13.15**와 **pip 26.2.1**,
해시 고정 **PyTorch 2.13.0+cu130** 및 TorchVision 0.28.0+cu130 wheel 패키지,
고정 FFmpeg `n8.1.2-34-g9b6c8969e0`을 다운로드합니다.
감지기와 클리닝 모델 팩은 필요할 때만 받아 정확한 크기와 SHA-256으로 검증하고
포터블 폴더 안에 보관합니다. NVIDIA VFX도 제외됩니다.
NVIDIA의 별도 약관에 명시적으로 동의한 뒤 후처리를 선택하면 공식
`nvidia-vfx` 0.1.0.1 wheel 패키지(다운로드 약 **468 MiB**, `user_data` 아래
설치 약 **793 MiB**)을 다운로드하고 검증합니다. 공개 경량 ZIP은
NVIDIA wheel, DLL 또는 모델을 재배포하지 않습니다. 한 번 다운로드한 뒤에는
시스템 전체 소프트웨어를 설치하지 않고도 폴더를 다른 위치나 드라이브로 옮길 수 있습니다.

변경 가능한 파일은 모두 다음 위치에 남습니다.

```text
models/       verified model files
user_data/    outputs, caches, logs, temporary files, and Gradio uploads
python/       private Python and CUDA runtime
ffmpeg/       private FFmpeg and ffprobe
```

### 포터블 업데이트 알림

역사적으로 RC.12는 업데이터를 처음 지원한 패키지였기 때문에 RC.11 이하 설치는
스스로 RC.12를 발견할 수 없었습니다. 그 전환에는 RC.12 수동 설치가 필요했습니다.
이는 과거 배경일 뿐 현재 설치 지침이 아닙니다. 업데이트 알림의 기본값은
**No**입니다. 사용자가 명시적으로 동의하지 않으면 업데이트 ZIP을 다운로드하지
않고 관리 앱 파일도 변경하지 않습니다.

v0.1.1이 현재의 일회성 수동 새 설치 경계입니다. RC.12/RC.13 검사기는 여러 릴리스가
포함된 GitHub 응답을 올바르게 열거하지 못했고, 업데이트 ZIP 안에 버전이 붙은 폴더를
요구했습니다. v0.1.1을 `C:\FM`에 수동 설치하십시오. v0.1.1은 수정된 릴리스 파서와
후속 자동 업데이트에 쓰일 영구적인 짧은 아카이브 루트를 채택합니다.
실행 중인 설치 위에 압축을 풀지 마십시오. 새 설치가 정상 실행될 때까지 이전 폴더를
보관하십시오. 명시적으로 필요한 완료된 사용자 출력이나 설정만 복사하고,
모델 팩은 재검증 또는 재설치하게 두십시오. 이전 설치의 `python`, `ffmpeg`,
업데이터 트랜잭션, 임시/캐시 파일, 보류 복구 상태를 합치지 마십시오.

오프라인 컴퓨터, 시간 초과, GitHub API 제한, 잘못된 응답, 변경 가능한 릴리스,
검증 실패는 정상 시작을 막지 않습니다. FrameMend는 제한된 로컬 진단을 기록하고
설치된 버전을 엽니다. 일반 CLI는 업데이트를 묻거나 암시적으로 설치하지 않습니다.

자동 적용은 `CodaLilitari/framemend-portable`의 정확하고 변경 불가능한
GitHub 릴리스로 제한됩니다. 선택한 ZIP 다이제스트가 GitHub의 변경 불가능한
자산 메타데이터와 일치하고, `UPDATE_MANIFEST.json`이 모든 관리 앱 파일과 일치하며,
`launcher.dat`가 그 정확한 매니페스트에 바인딩되어야 합니다.
FrameMend는 관리 파일을 교체하기 전에 앱을 스테이징하고 검증하며,
롤백 사본을 보존하고, 앱을 다시 열기 전에 커밋 마커인 `launcher.dat`를 마지막에 설치합니다.

업데이터는 `user_data/`, `models/`, `python/`, `ffmpeg/`를 소유하거나 삭제하지 않습니다.
출력, 캐시, 로그, 복구 매니페스트, 약관 동의 마커, 다운로드 모델 팩,
선택 NVIDIA 구성 요소, 전용 런타임은 그대로 유지됩니다.
릴리스가 변경 불가능하고 내부적으로 일관됨을 입증할 수 없으면 FrameMend는
이를 보고할 수는 있어도 자동 적용하지 않습니다.

동의한 앱 업데이트 후 FrameMend가 다시 열리면 전용 Python, PyTorch, CUDA보다 먼저
PowerShell 전용 계약 검사를 실행합니다. 릴리스의 런타임 스키마와 정확한 종속성 파일
다이제스트, 고정 Python, pip, PyTorch, TorchVision, FFmpeg 및 앱 로컬 런타임
식별 정보를 비교합니다. 일치하는 런타임은 재사용합니다. 오래된 런타임은 새 릴리스의
해시 고정 종속성에서 먼저 재구축하고, 마지막으로 커밋된 `python/` 폴더를
고정 `.fmold` 롤백 폴더로 이동합니다. FrameMend는 직전 런타임 세대 하나만 유지합니다.
고정 6자 이름은 검증된 Windows 경로 예산을 결정적으로 유지합니다.
승격 후 새 런타임 마커가 커밋되기 전에 설정이 중단되면 다음 실행에서 검증된
`.fmold` 세대를 복원합니다. 이 방식으로 이후 릴리스는 수 GiB 전용 런타임을
경량 업데이터 ZIP에 넣거나 직접 덮어쓰지 않고 PyTorch를 갱신할 수 있습니다.
포터블 릴리스의 종속성 핀이 기준입니다. 사용자 지정 버전은 포터블 전용 런타임을
수정하지 말고 별도 관리 환경의 소스 설치에서 사용하십시오.

### 충돌 진단

부트스트랩과 사전 검사가 끝난 뒤 앱 서버가 시작될 때마다
`user_data/logs/runs/<run-id>/` 아래에 로컬 실행 폴더를 씁니다.
`console.log`(콘솔 출력 미러), `gpu.csv`(주기적 GPU 텔레메트리),
`faults.log`(Python 장애 진단), `activity.json`(배치/모델/동영상 단계 마커)이
포함됩니다. 실행 중에는 `status.running.json`이 존재하고 정상 종료하면 보통
`status.completed.json` 또는 `status.failed.json`으로 대체됩니다.

이 파일은 로컬에만 남고 업로드되지 않습니다. 실행 폴더는 직접 삭제할 때까지 남으므로
불필요한 폴더는 가끔 수동으로 삭제하십시오. 로그에는 동영상 파일명과 전체 파일 시스템
경로가 포함될 수 있으므로 공유 전에 검토하십시오. 강제 재부팅, 드라이버 리셋,
시스템 충돌은 `status.running.json`을 남길 수 있습니다. 이는 앱이 정상 종료를
기록하지 못했다는 뜻일 뿐, 앱이 충돌을 일으켰다는 뜻은 아닙니다.

### 공개 스타터 또는 로컬 개발자 FullOffline 아카이브 빌드

유지 관리자 빌더는 기본적으로 작은 최초 실행 스타터를 만듭니다.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

로컬 개발 전용으로 명시적 FullOffline 모드가 코어 런타임, FFmpeg,
세 코어 모델 파일을 미리 조립할 수 있습니다.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

빌더는 `dist/` 아래에 ZIP64 아카이브, `.sha256` 체크섬,
스키마 6 `PORTABLE_BUILD.json`, 정확한 `UPDATE_MANIFEST.json`
관리 파일 인벤토리, 매니페스트 바인딩 `launcher.dat` 커밋 마커를 생성합니다.
유지 관리자의 기존 환경을 포장하지 않고 명시적 앱 허용 목록을 복사합니다.
릴리스 빌드는 커밋되지 않은 변경이 있는 소스 트리를 거부합니다. `-AllowDirty`는 압축하지 않은
`-DEVELOPMENT-LOCAL-ONLY` 스타터 스테이지만 만들며 ZIP, 체크섬,
업데이트 매니페스트, `launcher.dat`를 의도적으로 만들지 않습니다. 게시하면 안 됩니다.

**FullOffline은 로컬 개발자 도구 전용입니다.** CI와 릴리스 스크립트는 업로드하면 안 됩니다.
FFmpeg 대응 소스 처리, 런타임 SBOM, Microsoft DLL 재배포 권리,
모든 모델 라이선스 항목이 해결될 때까지 v0.1.1의 공개 범위는 경량 스타터 ZIP과
SHA-256 파일뿐입니다.

## 클리닝 모드

### LaMa — 빠름

LaMa는 감지된 워터마크 크롭을 GPU 배치로 처리합니다. RTX 5070 Ti 자동 프로필은
FP16 YOLO 감지 배치 16과 안전한 FP32 LaMa 배치 8을 사용합니다.
LaMa는 CPU에서도 실행되지만 동영상 처리가 훨씬 느립니다.

### E2FGVI-HQ — 시간적 품질

E2FGVI-HQ는 시간적 문맥을 사용하고 프레임 간 깜빡임을 줄이기 위해
순서가 있는 프레임을 겹치는 클립으로 처리합니다. RTX 5070 Ti 프로필 기본값:

- 24프레임 클립, 6프레임 겹침
- 이웃 반경 5프레임, 참조 프레임 최대 3개
- 안정 크롭 여백 128픽셀
- 백엔드 마스크 패딩 4픽셀과 선택 범위 프리셋
- 패딩 포함 크롭 상한 125만 픽셀
- BF16 추론과 작은 FP32 deformable-convolution 구간

상위 E2FGVI-HQ 프로젝트와 체크포인트는 **CC BY-NC 4.0**의 적용 대상으로
취급되며 별도 허가가 없으면 비상업용입니다. 현재 FrameMend 어댑테이션에는
비교한 리비전에서 라이선스를 게시하지 않은 FuseFormer 파생 소스도 포함됩니다.
따라서 통합 E2FGVI-HQ 구성 요소는 `unverified`이며 비상업 약관 동의와 함께
미해결 라이선스 확인이 필요합니다. 확인은 허가가 아닙니다.

모든 시간적 모드는 감지된 하드 장면 전환과 워터마크 트랙 경계에서 참조 창을 멈춥니다.
서로 관련 없는 샷이나 다른 워터마크 모서리를 한 시간적 추론 창에 넣어 발생하는
찢김과 고스트 재구성을 명확히 방지합니다.

### ProPainter — 선택적 고품질

ProPainter는 더 어려운 동작과 질감에 전파 및 Transformer 기반 동영상 인페인팅을 사용합니다.
검증된 온디맨드 팩은 약 **0.19 GiB**이며 스타터 ZIP에 포함되지 않습니다.
설치하기 전에 S-Lab License 1.0 비상업 약관을 검토하고 동의하십시오.

```powershell
.\python\python.exe -m framemend.model_packs install propainter --accept-noncommercial
```

### DiffuEraser — 실험적

DiffuEraser는 ProPainter 사전 결과 위에 확산 리파인먼트를 추가합니다.
자체 검증 팩은 약 **8.86 GiB**를 추가하며 ProPainter 종속성을 포함한
선택 다운로드 총량은 약 **9.05 GiB**입니다. 포터블 어댑터는 네이티브 PyTorch SDPA,
제한된 네이티브 해상도 크롭, 블록 수준 CPU 오프로드를 사용하여
16 GB GPU에서 가능한 경로를 제공하지만 오프로드 때문에 매우 느립니다.

```powershell
.\python\python.exe -m framemend.model_packs install diffueraser --accept-noncommercial
```

**검증 상태:** 모델 매니페스트, 재개 가능 다운로드, 종속성 격리, 어댑터 import,
클립 경계 및 CPU/오프로드 연결에는 자동 테스트가 있습니다.
Diffusers 0.40.0에서 백엔드가 지원하는 256픽셀 초과 최소 크롭으로
RTX 5070 Ti의 제한적 합성 CUDA 추론이 통과했습니다. 22프레임, 264×264,
2-step PCM입니다. 모델 로드는 24.643초, 추론은 19.186초였습니다.
마스크 밖 픽셀은 완전히 일치했습니다. PyTorch 최고 할당/예약 메모리는
**5,716,349,440/5,989,466,112 bytes**였고 해제 후 두 카운터 모두
33,554,432 bytes로 돌아왔습니다. 드라이버 보고 총 사용량은 프로브 전 5,093 MiB,
종료 후 4,969 MiB였습니다. 이는 최소 요건을 충족하는 합성 프로브일 뿐
실제 동영상 화질, 길이, 안정성을 대표하는 검증이 아닙니다.
DiffuEraser는 여전히 실험적이며 매우 느립니다. 안정적인 작업에는
E2FGVI-HQ 또는 ProPainter를 사용하십시오.

### Unblend — 본인 워터마크 아래의 영상을 정확히 복원

Unblend는 워터마크 영역을 다시 그리지 않습니다. 반투명 워터마크를 빼고, 비디오 인코더가 워터마크 가장자리에 남긴 변화를 복구하며, 워터마크 밖의
픽셀은 절대 바꾸지 않습니다. 한 계정의 워터마크에만 작동하며 `models/unblend`에 해당 워터마크의 비공개 측정 프로필이 필요합니다.
FrameMend는 프로필을 제공하거나 다운로드하지 않습니다. 프로필이 없으면 Web UI에 이 엔진이 표시되지 않습니다.

Unblend는 먼저 워터마크의 계정 이름을 읽습니다. 다른 계정의 워터마크가 있는 영상은 거부하고 그대로 두며, 워터마크가 없는 영상은 다시 인코딩하지 않고
통과시킵니다. 30 fps의 1280×704 및 704×1280 원본 파일을 약 15초까지 지원합니다. 검출기나 모델 팩을 불러오지 않으므로 라이선스 확인이
필요 없으며, 마스크 범위 설정은 영향을 주지 않습니다.

실제 영상을 알고 있는 측정(1,184프레임)에서 워터마크 픽셀의 정확도는 44.1 dB PSNR이었고, ProPainter는 24.8 dB,
DiffuEraser는 24.2 dB였습니다. 이는 한 계정의 워터마크에 대한 결과이며 일반적인 벤치마크가 아닙니다.

## 마스크 범위와 시간적 안정화

Web UI는 모든 클리닝 엔진에 하나의 **Mask coverage** 선택을 제공합니다.

- **Conservative**는 추가 프리셋 여백 없이 검증된 감지를 안정화합니다.
  소스 이미지를 가장 많이 보존하지만 희미한 워터마크 가장자리가 남을 수 있습니다.
- **Standard**는 기본이며 권장되는 설정입니다. 견고한 장면별 상자 평활화를 적용하고,
  지원되는 짧은 감지 간격만 복구하며 해상도에 맞춘 적당한 여백을 더합니다.
- **Wider**는 더 긴 시간 창을 사용하고 약간 더 긴 지원 간격을 연결하며,
  지우기 어려운 사용자명이나 반투명 가장자리를 위해 마스크를 더 넓힙니다.
  클리너가 실제 이미지 영역을 더 많이 재구성하게 합니다.

모든 프리셋은 단일 감지가 샷 전체 트랙을 생성하지 못하게 하고,
하드 장면 전환과 워터마크 위치 점프에서 멈추며 긴 미지원 간격을 채우지 않습니다.
Wider는 YOLO의 감지 재현율을 높이지 않습니다. 제한된 시간적 복구와
보존된 감지 주변 마스크 확장을 변경합니다.

## 선택적 NVIDIA 클린업과 업스케일(RC.9)

RC.9는 NVIDIA Denoise, Deblur 및 업스케일을 독립 컨트롤로 분리합니다.
이 PyTorch/Gradio 포터블 앱 안에서 실행되며 **ComfyUI가 필요하지 않습니다**.
모든 NVIDIA 단계에는 64비트 Windows, 번들 CPython 3.13.15 런타임,
정상 작동하는 CUDA를 지원하는 NVIDIA GeForce RTX GPU,
호환 최신 NVIDIA 드라이버가 필요합니다. Studio와 Game Ready 드라이버 모두
작동할 수 있습니다. 긴 크리에이터 작업에는 Studio를 보수적으로 권장하지만
드라이버 브랜치만으로 안정성이 보장되지는 않습니다.

- **Denoise:** 기본 Off. 활성화하면 독립적인 Low(기본), Medium, High, Ultra 강도
- **Deblur:** 독립적으로 기본 Off. 독립적인 Low(기본), Medium, High, Ultra 강도
- 두 클린업 효과를 함께 활성화할 수 있으며 UI가 질감 손실, 헤일로,
  링잉, 과도한 처리에 관한 고급 경고를 표시
- **Upscale:** 기본 Off
- **Target:** 기본 UHD. 종횡비를 보존하는 FHD, QHD, UHD,
  1.5x/2x/3x/4x. 대상을 맞추기 위해 소스를 왜곡하거나 축소하지 않음
- **Upscale model:** 기본 **Standard High**. Standard Ultra,
  Clean-source High, Clean-source Ultra도 제공. Standard 모드는 일반 압축 동영상,
  clean-source 모드는 이미 깨끗한 고비트레이트 입력용
- **Codec:** 기본 Auto. 출력 두 치수가 모두 4096픽셀 이하이면 H.264,
  어느 하나가 4096을 넘으면 HEVC. 해당 범위를 넘는 명시적 H.264는 안내와 함께 거부하고,
  어느 치수든 8192를 넘으면 거부

클린업 또는 업스케일을 선택하면 NVIDIA 약관 컨트롤이 나타납니다.
최초 사용 시
[NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/),
[AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/),
[Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)
에 명시적으로 동의해야 합니다. 앱은 고정된 공식
[`nvidia-vfx` 0.1.0.1](https://pypi.org/project/nvidia-vfx/) wheel을
다운로드하고 검증합니다. 약 468 MiB 다운로드가 `user_data` 아래에서
약 793 MiB로 확장됩니다. 공개 경량 ZIP은 NVIDIA wheel, DLL 또는 모델을 재배포하지 않습니다.

처리 선택과 출력 이름:

| 처리 | 출력 |
| --- | --- |
| 워터마크 제거만 | `*_clean` |
| 직접 Denoise / Deblur | `*_dn` / `*_db` |
| 직접 Denoise + Deblur | `*_dn_db` |
| 직접 업스케일 | `*_up` |
| 직접 클린업 + 업스케일 | `*_dn_up` / `*_db_up` |
| 직접 Denoise + Deblur + upscale | `*_dn_db_up` |
| 워터마크 + 클린업 | `*_clean_dn` / `*_clean_db` |
| 워터마크 + Denoise + Deblur | `*_clean_dn_db` |
| 워터마크 + 업스케일 | `*_clean_up` |
| 워터마크 + 한 클린업 + 업스케일 | `*_clean_dn_up` / `*_clean_db_up` |
| 워터마크 + 두 클린업 + 업스케일 | `*_clean_dn_db_up` |

짧은 접미사 토큰은 `_clean`(워터마크 제거), `_dn`(Denoise),
`_db`(Deblur), `_up`(Upscale)이며 항상 처리 순서로 배열됩니다.
기존 복구 매니페스트는 기록된 기존 파일명을 그대로 사용합니다.

워터마크 제거를 끄고 Denoise만, Deblur만, 두 클린업,
업스케일만 또는 지원되는 클린업+업스케일 체인을 실행할 수 있습니다.
워터마크 제거, 두 클린업 효과, 업스케일이 모두 꺼진 배치만 거부합니다.
원본은 절대 수정하지 않습니다.

워터마크 제거가 켜져 있으면 모든 동영상을 순차 클리닝합니다.
기본적으로 각 네이티브 `*_clean` 마스터를 먼저 게시합니다.
**Keep watermark-removed master**를 해제하면 NVIDIA 파생 파일이 검증된 뒤
생성된 `_clean` 파일이 변경되지 않았음을 확인하는 새로운 강한 검증도 성공한 경우에만
그 생성 파일을 생략합니다. 사용자가 교체하거나 편집한 파일은 삭제하지 않습니다.
그 다음 감지기와 클리너를 완전히 해제하고
격리 NVIDIA 작업자 하나를 시작합니다. 각 프레임은 엄격히 다음 순서로 실행됩니다.

```text
decode → optional Denoise → optional Deblur → optional Upscale → one download/final encode
```

Denoise → Deblur → Upscale 순서는 FrameMend의 공학적 추론입니다.
NVIDIA는 Denoise와 Deblur를 동일 해상도 작업으로 문서화하고
Deblur가 super resolution 전에 유용하다고 설명하지만 두 클린업 효과의 순서를
지정하지 않습니다. 노이즈가 많은 자료를 Deblur하면 아티팩트가 증폭될 수 있으므로
두 단계 클린업 결과를 주의 깊게 검사하십시오.

클린업은 업스케일 전에 실행하지만 뒤에 업스케일이 오면 NVIDIA 클린업 전용
중간 파일을 저장하지 않습니다. 네이티브 `*_clean` 마스터는 기본적으로 유지됩니다.
보존 옵션을 해제해도 NVIDIA 파생 파일 검증과 생성된 `*_clean` 파일이 변경되지
않았음을 확인하는 새로운 강한 검증이 모두 성공한 뒤에만 그 생성 파일을 제거합니다.
사용자가 교체하거나 편집한 파일은 삭제하지 않습니다. 실패, 취소 또는 치명적인 NVIDIA
설정 실패 시 검증된 클린 출력은 보존된 폴백으로 명확히 표시되며 복구 가능한 상태로
남습니다. 워터마크만 제거하는 작업은
항상 유일한 출력을 유지합니다. 워터마크 제거가 꺼져 있으면 작업자가 원본 소스를 직접 받습니다.

H.264 출력은 사전 검사 성공 시 NVENC를 사용합니다. HEVC는 대응 HEVC NVENC 인코더와
MP4 호환성을 위한 `hvc1` 태그를 사용합니다. NVENC 사전 검사가 실패하면 콘솔과 로그에
대응 x264 또는 x265 소프트웨어 폴백을 명확히 보고합니다.
컨테이너가 MKV여도 NVIDIA 파생 파일은 **손실 압축**입니다.
출력 컨테이너가 허용하는 범위에서 호환 오디오, 메타데이터, 챕터, 보조 스트림을 보존합니다.

Video Super Resolution은 그럴듯한 세부를 재구성할 수 있지만 소스에 없던 정보를
복원할 수는 없습니다. NVIDIA Python API는 프레임별로 적용되므로 이 통합은
시간적 인식을 주장하지 않습니다. 원본과, 워터마크 제거가 켜진 경우 네이티브
`*_clean` 마스터를 보관/편집 소스로 유지하십시오. 얼굴, 텍스트, 가는 선,
빠른 움직임, 과도한 평활화, 링잉을 검사하십시오. 업스케일은 표시 품질을 개선할 뿐
워터마크 제거 정확도를 높이지 않습니다.

초기 NVIDIA 경로는 고정 프레임률, 회전 없음, 정사각 픽셀, SDR 8-bit 입력을 지원합니다.
HDR/10-bit, 가변 프레임률, 회전, 아나모픽 소스는 조용히 변환하거나 왜곡하지 않고 건너뜁니다.
허용된 입력의 RGB pipe는 FFmpeg의 암시적 기본값 대신 소스 인식 색상 범위와
변환 행렬을 명시적으로 사용합니다. 기반 API와 필터 제약은 NVIDIA
[Python API](https://docs.nvidia.com/maxine/vfx-python/latest/api.html)와
[Video Super Resolution 문서](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
를 참조하십시오.

이전 2개 효과 클린업+업스케일 구현은 2026-08-03 RTX 5070 Ti에서
범위가 제한된 rc.8 게이트를 통과했습니다. RC.9의 새 3개 효과
Denoise → Deblur → Upscale 체인도 같은 날 같은 GPU에서
[제한 RTX 5070 Ti 매트릭스](docs/validation/rc9-rtx-5070-ti.md)를
별도로 통과했습니다. 3회 연속 전체 체인, 클린업 전용 모드, 4096 초과 HEVC,
취소와 복구, 오디오/프레임 주기 검사, 작업자 종료, VRAM 복귀가 OOM 또는
드라이버 리셋 없이 모두 완료되었습니다. 합성 자료의 육안 검사에서는 full chain 후
가장자리 평활화와 약한 헤일로/링잉이 나타났으므로 결합 경로는 보편적 화질 권장이 아니라
소스에 따라 선택하는 고급 옵션입니다.

## 출력 품질과 소스 보존

Web UI 기본값은 **High quality — recommended**입니다. CUDA 시스템에서는
NVENC P7, CQ16, 전체 해상도 multipass 분석을 사용하며 소스 비트레이트 기반 상한이 없습니다.
여전히 H.264이므로 손실 압축이지만 워터마크 제거 인코딩 중 리사이즈나 업스케일을 하지 않습니다.
선택 NVIDIA 클린업/업스케일은 자체 최종 인코딩을 한 번만 수행합니다.
balanced 워터마크 제거 프로필은 더 작고 빠른 P6/CQ18 동작을 유지합니다.

**Lossless master**는 클리닝된 BGR 프레임을 FFV1 level 3 MKV로 저장합니다.
추가 손실 동영상 세대를 만들지 않지만 파일이 매우 크고 기본 Windows/브라우저 재생 지원이
제한적입니다. VLC, mpv, FFmpeg 또는 FFV1 지원 편집기를 권장합니다.

디코딩된 모든 프레임에서 감지기가 워터마크를 찾지 못하면 일반 출력은 다시 디코딩/인코딩하지 않고
같은 컨테이너의 `_clean` 이름으로 비트 단위 복사됩니다. lossless-master MKV를 선택하면
원본 스트림을 재인코딩하지 않고 MKV로 무손실 리먹스합니다. 편집된 동영상은 호환 소스
오디오를 재인코딩 없이 스트림 복사하고, 출력 컨테이너가 원본 오디오 코덱을 받을 수 없을 때만
AAC로 변환합니다.

## 동영상 배치 처리

**Browse and add videos**를 사용해 Windows 다중 파일 선택기를 엽니다.
Ctrl 또는 Shift를 눌러 여러 파일을 선택하고 버튼을 다시 눌러 선택을 추가하거나,
여러 MP4, MOV, AVI, MKV 파일을 목록으로 끌어 놓습니다.
배치를 클리닝하려면 **Remove watermarks**를 켜 둡니다.
직접 NVIDIA 클린업, 업스케일 또는 둘 다 수행하려면 끕니다.
그 다음 **Process selected videos**를 한 번 누릅니다.

영구 폴더가 Web UI에 표시됩니다. 포터블 배치 저장 위치:

```text
<portable-folder>\user_data\gradio_outputs\
b_YYYYMMDD_HHMMSS_xxxxxx\
```

소스 실행 Web UI 기본값은
`<repository>\gradio_outputs\b_YYYYMMDD_HHMMSS_xxxxxx\`이며,
`FRAMEMEND_DATA_DIR`가 설정되면 그 아래의 같은 경로를 사용합니다.
지원 CLI 기본값은 `user_data\cli_outputs\b_<timestamp>_<id>\`입니다.
`--output-dir`은 배치 디렉터리를 지정하고 `--output`은 해결된 입력 하나만 요구합니다.

제거가 켜져 있으면 클리닝 단계 동안 감지기와 선택 클리너를 로드한 채 GPU 메모리를
안정적으로 유지하도록 동영상을 순차 처리합니다. 직접 NVIDIA 모드에서는 둘 다 로드하지 않고
원본 입력을 격리 NVIDIA 작업자로 보냅니다. 작업자는 선택 효과를 큐당 한 번 로드하고
완료 후 종료합니다.

동영상이 완료되는 즉시 completed-files 목록에 나타나고 표시된 출력 폴더에 남습니다.
일반 클린 출력은 `name_clean.mp4`, `name_clean.mov`처럼 소스 컨테이너 확장자를 유지하고,
lossless master는 `name_clean.mkv`를 사용합니다. 숫자 접미사는 충돌할 때만 추가됩니다.
Web UI는 결합 결과 ZIP을 기다리거나 만들지 않습니다.

워터마크 제거와 어느 NVIDIA 단계든 함께 켜면 앱이 네이티브 클린 출력을 만들고
제거기를 언로드한 뒤 성공 항목 전체를 하나의 NVIDIA 단계에서 처리합니다.
마스터는 기본 유지됩니다. 보존 체크박스를 해제하면 검증된 NVIDIA 파생 파일만 남깁니다.
이때 생성된 `_clean` 파일이 변경되지 않았음을 새로운 강한 검증으로도 확인해야 합니다.
정확한 접미사는 위 표를 따르며 NVIDIA 클린업 전용 중간 파일은 저장하지 않습니다.

워터마크 제거가 꺼져 있으면 원본 입력이 선택 NVIDIA 단계로 직접 이동합니다.
`name_clean.*` 중간 파일이 없고 모든 원본은 그대로 유지됩니다.

GPU 큐 뒤에서 기다리지 않고 취소를 요청하려면 **Stop current batch**를 사용하십시오.
NVIDIA 처리 중 감독 프로세스가 신호를 확인하고 작업자 프로세스 트리를 안전하게 종료합니다.
완료 출력, 네이티브 클린 마스터, 원본 입력은 모두 유지됩니다.
클리너 또는 검증 다운로드가 실행 중이면 다음 안전 지점에서 협조적으로 멈춥니다.

### 중단 배치 복구

공유 Web UI/CLI 파이프라인은 설정 후와 각 항목/단계 검증 후에
스키마 3 `batch_state.json`을 원자적으로 씁니다. 정확한 설정, 소스 지문,
예정 출력, 완료 검증, 실패, 취소, 보류 작업을 기록합니다.
후속 실행에서 복구 가능한 매니페스트가 있을 때만 현지화된
**Recover interrupted batch** 패널을 표시합니다.

복구는 항상 수동입니다. **Resume**은 저장된 정확한 설정을 복원하고 기존 출력을 재검증하며
유효한 완료 파일을 유지하고 보류 또는 중단 작업만 재시도합니다.
**Dismiss**는 소스, 출력, 로그 또는 매니페스트를 삭제하지 않고 배치를 abandoned로 표시합니다.
후속 항목이 실패해도 이전 검증 결과를 제거하지 않습니다. 새 매니페스트는 모든 소스의
강한 SHA-256 식별 정보를 저장합니다. 타임스탬프만 바뀐 쓰기는 바이트가 해당 식별 정보와
여전히 일치할 때만 허용합니다. RC.11의 기존 Web 호환 경로는 구성된 Gradio
content-addressed upload cache로 제한되며 seed digest를 검증합니다.
임의 경로 및 경로, 크기, 콘텐츠 변경은 계속 거부됩니다. 복구 가능한 스키마 1/2
매니페스트는 로드할 수 있고 다음 쓰기에서 스키마 3으로 원자적 갱신됩니다.
CLI 사용자는 `framemend recover`를 실행합니다.

복구 중에는 Resume, Dismiss, 선택기가 비활성화되고 서버 측 단일 실행(single-flight) 잠금이
중복을 거부합니다. 검증과 제한 실패 세부 정보가 상태 영역에 표시됩니다.
현재 시도에서 새로 완료된 파일만 Web UI에 게시하며 이전 검증 출력은 다시 해시하지 않고
표시된 폴더에 남습니다.

기본/Web 배치 폴더는 미디어 옆에 `batch_state.json`을 둡니다.
재사용되는 CLI `--output-dir` 또는 `--output` 대상에는 충돌 안전 복구 기록을
`.fm-b\<batch-id>.json`에 둡니다.
`framemend recover --root <output-folder>`로 목록을 표시할 수 있습니다.
기존 `processed_*\batch_state.json` 및
`.framemend-batches\<batch-id>\batch_state.json` 기록도 제자리에서 읽을 수 있고
복구가 검증 출력을 이름 변경하지 않습니다.

## 지원 명령줄과 Python 파이프라인

포터블 사용자는 **`framemend-cli.bat`**를 실행합니다.
소스 또는 설치 패키지 사용자는 `framemend` 또는 `python -m framemend`를 실행합니다.
지원 명령:

- `framemend process`
- `framemend recover`
- `framemend doctor`
- `framemend models status|install`
- `framemend licenses [--json]`
- `framemend web [--open-browser]`

`process`는 여러 파일이나 디렉터리를 받습니다. `--recursive`가 없으면
디렉터리를 재귀 검색하지 않습니다. 워터마크 제거, 한쪽 또는 두 클린업 효과,
업스케일 및 지원되는 모든 체인을 제공합니다. CLI는 구성 요소 약관을 암시적으로 동의하지 않습니다.
플래그, 출력 규칙, 예, 복구, 종료 코드는
[전체 CLI 참조](docs/cli-reference.md)를 확인하십시오.

Web UI, CLI, 지원 Python 배치 API는 `framemend.pipeline`의 어댑터입니다.
RC.9는 이름 공간을 완전히 전환했으므로 `sorawm` import shim,
`SoraWM` alias, `SORAWM_*` 환경 변수 fallback이 없습니다.
기존 복구 가능 배치 데이터는 데이터 보존을 위해 이관하는 것이며 API 호환성을 위한 것이 아닙니다.
[개발자 가이드](docs/developer-guide.md)를 참조하십시오.

## Web UI 언어

로컬 페이지 위쪽 선택기에서 제공하는 언어:

- English (`en`, 기본)
- Russian / Русский (`ru`)
- Ukrainian / Українська (`uk`)
- German / Deutsch (`de`)
- Modern Choctaw / Chahta Anumpa (`cho`)
- Simplified Chinese / 简体中文 (`zh-Hans`)
- Traditional Chinese / 繁體中文 (`zh-Hant`)
- Japanese / 日本語 (`ja-JP`)
- Korean / 한국어 (`ko-KR`)
- Latin American Spanish / Español — Latinoamérica (`es-419`)
- Brazilian Portuguese / Português — Brasil (`pt-BR`)
- French / Français (`fr-FR`)
- Thai / ไทย (`th-TH`)
- Vietnamese / Tiếng Việt (`vi-VN`)

앱에서 선택할 수 있는 로케일은 이 14개입니다. 영어가 기본값입니다.
중국어 간체/번체를 포함한 각 언어는 브라우저나 운영 체제 로케일에서 추론하지 않고
사용자가 명시적으로 선택합니다.

OpenAI의 [Sora 2 공개 페이지](https://openai.com/index/sora-2/)는
미국/캐나다 초기 배포를 설명하지만 국가별 인기 통계를 공개하지 않습니다.
[과거 Android 출시를 다룬 독립 보도](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/)는
미국, 캐나다, 일본, 대한민국, 대만, 태국, 베트남을 대상 지역으로 전했습니다.
이는 현재 서비스 이용 가능 여부에 관한 주장이 아닙니다.
추가한 7개 대상 언어는 OpenAI 자체가 Sora 2 정보를
[일본어](https://openai.com/ja-JP/index/sora-2/),
[한국어](https://openai.com/ko-KR/index/sora-2/),
[라틴 아메리카 스페인어](https://openai.com/es-419/index/sora-2/),
[브라질 포르투갈어](https://openai.com/pt-BR/index/sora-2/),
[프랑스어](https://openai.com/fr-FR/index/sora-2/),
[태국어](https://openai.com/th-TH/index/sora-2/),
[베트남어](https://openai.com/vi-VN/index/sora-2/)로 게시했다는 근거로 선택했습니다.
이 현지화는 인기, 제공 여부, 보증 또는 국가별 배포의 증거가 아닙니다.
이 언어 구성은 출시 시장과 더 넓은 독자층을 지원하기 위한 것이며,
검증된 인기 순위를 뜻하지 않습니다.
이 OpenAI 현지화 페이지에는 현재 기존 Sora 경험이 2026년 4월 26일에 종료되었다고
명시되어 있으므로 현재 제품 제공 여부를 입증하지 않습니다.

Choctaw 현지화는 문서화된 대응 표현이 있을 때 현대 Choctaw Nation 표기법을 사용하고,
표준화된 소프트웨어 용어를 검증할 수 없을 때 명확한 영어 기술 용어를 유지합니다.
커뮤니티 검토를 환영합니다.

## 소스 설치

Windows 사용자에게는 위 포터블 런처를 권장합니다.
개발자는 대신 [uv](https://docs.astral.sh/uv/)로 소스에서 설치할 수 있습니다.

```bash
uv sync
```

재현 가능한 소스 기준은 CPython 3.13.15입니다. 지원 Windows/Linux x86-64
시스템에서는 PyTorch 2.13.0과 CUDA 13.0을 선택합니다.
수동 소스 환경에는 FFmpeg를 설치하거나 `ffmpeg/`에 두어야 합니다.

브라우저를 열지 않고 지원 Web 명령 실행:

```bash
python -m framemend web
```

원할 때만 `--open-browser`를 추가하십시오.
포터블 `run.bat`는 브라우저용 런처로 유지됩니다.

지원 Python 배치 사용 예:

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

## 고급 재정의

포터블 기본값은 RTX 5070 Ti에 적합합니다. 선택 환경 변수:

- `FRAMEMEND_DETECTION_BATCH_SIZE`
- `FRAMEMEND_INPAINT_BATCH_SIZE`
- `FRAMEMEND_UNBLEND_BATCH_SIZE`
- `FRAMEMEND_USE_NVENC=0` — software x264 강제
- `FRAMEMEND_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
- `FRAMEMEND_MASK_COVERAGE=conservative|standard|wider`
- `FRAMEMEND_NVENC_PRESET`, `FRAMEMEND_NVENC_CQ`, `FRAMEMEND_NVENC_MULTIPASS`
- `FRAMEMEND_GRADIO_PORT` — 고정 로컬 포트 요청
- `FRAMEMEND_E2FGVI_CLIP_LENGTH`
- `FRAMEMEND_E2FGVI_OVERLAP`
- `FRAMEMEND_E2FGVI_NEIGHBOR_STRIDE`
- `FRAMEMEND_E2FGVI_MAX_REFS`
- `FRAMEMEND_E2FGVI_ROI_MARGIN`
- `FRAMEMEND_E2FGVI_MASK_PADDING`
- `FRAMEMEND_E2FGVI_MAX_ROI_PIXELS`
- `FRAMEMEND_E2FGVI_BF16`
- `FRAMEMEND_E2FGVI_COMPILE`

## 데이터세트

원작자는 라벨이 붙은 감지기 데이터세트를
[Hugging Face](https://huggingface.co/datasets/LLinked/sora-watermark-dataset)에 공개했습니다.

## 라이선스와 고지

> **기술적 준수 감사이며 법률 자문이 아닙니다.**
> 미해결 항목은 미해결 상태로 남습니다. FrameMend Portable v0.1.1은
> 라이선스 문제를 완전히 해결했다고 주장하지 않습니다.
> 약관 동의나 경고 확인은 허가를 부여하지 않으며,
> 예정된 사용 및 재배포에 대한 권리 검토를 대신하지 않습니다.

FrameMend Portable은 linkedlist771의 SoraWatermarkCleaner를 기반으로 한
Apache-2.0 포크입니다. 루트 [LICENSE](LICENSE)를 보존합니다.
FrameMend Portable은 독립적이며 linkedlist771, OpenAI 또는 NVIDIA와 제휴하지 않았고
이들의 보증을 받지 않았습니다. 선택/런타임 구성 요소는 각각의 라이선스와 미해결 상태를 유지합니다.

- Ultralytics는 전체 AGPL 텍스트와 소스 위치를 포함해 임시로 AGPL-3.0에 따라 배포됩니다.
  감지기 가중치 권리는 미해결이며 AGPL 배포 상태로 해결되지 않습니다.
- 상위 E2FGVI-HQ 프로젝트/체크포인트와 ProPainter에는 비상업 약관이 있습니다.
  FrameMend의 E2FGVI 어댑테이션은 비교한 리비전에서 라이선스를 게시하지 않은
  FuseFormer 파생 소스를 포함합니다. 수정된 vendored ProPainter/RAFT 및
  DiffuEraser 소스 매핑도 완전히 고정되지 않았습니다. 이 구성 요소는
  `unverified`로 남습니다. Stable Diffusion 구성 요소에는 자체 OpenRAIL 약관이 있고
  NVIDIA VFX에는 별도 NVIDIA 약관이 필요합니다.
- LaMa/Big-LaMa 및 SpyNet/OpenMMLab 코드와 가중치 출처는 별도로 기록합니다.
  코드 라이선스가 모델 가중치 라이선스가 되는 것은 아닙니다.
  가중치 권리가 독립적으로 입증되지 않은 항목은 `unverified`로 남습니다.
- 고정 PCM 가중치 저장소는 라이선스를 선언하지 않습니다.
  상태는 미해결이며 Apache-2.0이 아닙니다.
- 포터블 FFmpeg 빌드는 GPL입니다. FullOffline은 로컬 개발자 도구이며
  공개 릴리스 자산이 아닙니다.

사용, 재배포 또는 상업 배포 전에
[LICENSE_SCOPE.md](LICENSE_SCOPE.md)의 소스 라이선스 경계,
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md),
기계 판독 [THIRD_PARTY_COMPONENTS.json](THIRD_PARTY_COMPONENTS.json),
[v0.1.0 기술 라이선스 감사](docs/license-audit/windows-cuda-v0.1.0.md)를
검토하십시오.

## 인용

원본 프로젝트의 인용을 보존해 주십시오.

```bibtex
@misc{sorawatermarkcleaner2025,
  author = {linkedlist771},
  title = {SoraWatermarkCleaner},
  year = {2025},
  url = {https://github.com/linkedlist771/SoraWatermarkCleaner}
}
```

## 감사의 말

- 원본 SoraWatermarkCleaner 프로젝트와 감지기를 만든 **linkedlist771**
- **Andrei Pemberton**
  ([@andreipemberton](https://github.com/andreipemberton))과 **Coda Lilitari**
  (AI 코딩 협업자) —
  이 포크의 Windows 포터블 런타임, CUDA/RTX 50 시리즈 최적화,
  스트리밍 배치 큐, 선택 가능한 14개 Web UI 로케일, 4엔진 통합,
  장면/트랙 시간적 안전, 검증된 선택 모델 팩, 순차 NVIDIA VFX 클린업/업스케일,
  중단 배치 복구, 소스 보존 출력 프로필, NVENC 경로, 안정성 개선
- LaMa 통합의 기반이 된 집중 런타임 경로를 제공한
  [IOPaint](https://github.com/Sanster/IOPaint)
- 시간적 인페인팅 아키텍처를 제공한
  [E2FGVI](https://github.com/MCG-NKU/E2FGVI)
- 선택 동영상 인페인팅 아키텍처를 제공한
  [ProPainter](https://github.com/sczhou/ProPainter)와
  [DiffuEraser](https://github.com/lixiaowen-xw/DiffuEraser)
- 별도 라이선스의 선택 Video Super Resolution 런타임을 제공한
  [NVIDIA Video Effects](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html).
  이 프로젝트는 NVIDIA의 보증을 받거나 NVIDIA와 제휴하지 않았습니다
- 객체 감지를 제공한 [Ultralytics YOLO](https://github.com/ultralytics/ultralytics)
