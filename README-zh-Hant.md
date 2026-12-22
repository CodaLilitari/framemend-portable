# FrameMend Portable

> **v0.1.1 — 僅遷移帳號：** 正式儲存庫為 [CodaLilitari/framemend-portable](https://github.com/CodaLilitari/framemend-portable)。
> 維護者回報兩個 GitHub 帳號均受到限制。下方連結標示預定使用的發行檔案，不證明已發佈或可公開存取。
> 舊安裝套件不會自動切換帳號。請將已驗證的 ZIP 解壓縮到新資料夾，並保留舊安裝；參閱[手動遷移說明](docs/account-migration.md)。本機提供的套件不依賴 GitHub 的公開存取狀態，但首次啟動下載元件仍需網路連線。
> 處理程式碼與相依項目不變。v0.1.0 測試證據及 RC.14 螢幕擷取畫面屬於歷史記錄，不表示進行了新的 GPU 測試。
> [FrameMend-Portable-Windows-CUDA-v0.1.1.zip](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip) · [SHA-256](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256)

**面向 Windows 的 Sora 水印移除工具——獨立便攜分支，針對 NVIDIA GeForce RTX
GPU 與 CUDA 加速最佳化，並提供擴充的時序清理功能。**

> **v0.1.1 穩定版本標識：** 發行標籤為 `windows-cuda-v0.1.1`；允許公開的
> 二進位資產僅包括 `FrameMend-Portable-Windows-CUDA-v0.1.1.zip` 與相鄰的
> `.zip.sha256` 檔案。如果資產已釋出，請從
> [Releases 頁面](https://github.com/CodaLilitari/framemend-portable/releases)下載
> 這兩個準確名稱的檔案。
> 本文件本身不能證明這些檔案當前可用；請在 Releases 頁面核對不可變發行記錄和
> 校驗和。請勿使用 GitHub 自動生成的“Source code”壓縮包。
> 已完成驗證的範圍與限制記錄在
> [v0.1.0 發行說明](docs/release-notes/windows-cuda-v0.1.0.md)中；這些結果
> 不構成對所有硬體相容性、穩定性或畫質的普遍保證。
>
> **重要許可證提示：** v0.1.0 技術審計仍列有部分權重權利與再分發條件未解決。
> 這不是法律意見，本建置也不宣稱已獲得完整法律許可。明確確認警告只表示你已閱讀
> 該警告，並不會授予許可、授權或其他權利。
>
> **修改宣告：** 本 README 由 FrameMend Portable 分支基於
> [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> 修改；詳細變更請參閱 [CHANGELOG.md](CHANGELOG.md)。

[English](README.md) | [Русский](README-ru.md) |
[Українська](README-uk.md) | [Deutsch](README-de.md) |
[Chahta Anumpa](README-cho.md) | [简体中文](README-zh.md) |
**繁體中文** | [日本語](README-ja.md) |
[한국어](README-ko.md) | [Español — Latinoamérica](README-es-419.md) |
[Português — Brasil](README-pt-BR.md) | [Français](README-fr.md) |
[ไทย](README-th.md) | [Tiếng Việt](README-vi.md)

**文件：**[完整 Windows 使用者指南](docs/windows-user-guide.md) ·
[Windows 圖解快速入門](docs/windows-quick-start.md) ·
[詳細的一鍵便攜指南](one-click-portable.md) · [CLI 參考](docs/cli-reference.md) ·
[原始碼、Python 與 Web 介面](docs/developer-guide.md) ·
[v0.1.0 發行說明](docs/release-notes/windows-cuda-v0.1.0.md)

> **獨立分支宣告：** FrameMend Portable 是
> [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> 的獨立分支。原專案由 **linkedlist771** 建立，並採用 Apache-2.0 許可證。
> 本專案與 linkedlist771、OpenAI 或 NVIDIA 均無隸屬關係，也未獲得其認可或背書。
>
> 本分支的 Windows 便攜執行時、RTX 50 系 CUDA 最佳化、流式批處理佇列、四種
> 修復引擎、擴充的場景/軌跡安全時序清理、可選 NVIDIA VFX 同解析度清理與
> 放大、NVENC 和中斷批次恢復機制由 **Andrei Pemberton**
> ([@andreipemberton](https://github.com/andreipemberton)) 與專案的 AI 合作者
> **Coda Lilitari** 共同開發。GitHub 帳號：[CodaLilitari](https://github.com/CodaLilitari)。

本專案使用 YOLO 檢測移動的 Sora 水印，再對檢測區域進行影片修復。請只處理你
擁有或獲准修改的影片。

分支開發歷史記錄在 [CHANGELOG.md](CHANGELOG.md) 中。

**專案說明：** FrameMend Portable 是獨立的 Windows 便攜 Sora 水印移除工具，
支援多檔案批處理、逐項清理輸出、LaMa、E2FGVI-HQ、ProPainter、實驗性
DiffuEraser、忠實保留源特徵的 NVENC 與無損母版輸出、可選的同解析度 NVIDIA VFX
清理和放大、RTX 50 系 CUDA 調校、擴充的時序清理、手動恢復中斷批次，以及十四種
可選 Web 介面語言。所有時序引擎和 NVIDIA VFX 處理均需要 CUDA；LaMa 另有較慢的
CPU 回退路徑。由 Andrei Pemberton 與 AI 合作者 Coda Lilitari 開發。

<table>
  <tr>
    <td width="50%">
      <h3 align="center">Watermark removed</h3>
      <video src="https://github.com/user-attachments/assets/8cdc075e-7d15-4d04-8fa2-53dd287e5f4c" width="100%"></video>
    </td>
    <td width="50%">
      <h3 align="center">Original</h3>
      <video src="https://github.com/user-attachments/assets/4f032fc7-97da-471b-9a54-9de2a434fa57" width="100%"></video>
    </td>
  </tr>
</table>

## 本分支的改進

- 雙擊 `run.bat` 即可啟動，不依賴系統 Python、Git、FFmpeg 或 `PATH`
- CPython 3.13.15、PyTorch 2.13.0、TorchVision 0.28.0、CUDA 13.0、FFmpeg、
  模型、快取和輸出都儲存在解壓目錄中
- 原生支援 RTX 50 系顯示卡的 `sm_120`
- 執行時安全更新同時固定 pip 26.2.1、Gradio 6.25.0、FastAPI 0.141.1、
  Starlette 1.6.0、Pillow 12.3.0 和 Requests 2.34.2，並升級到包含分片檢查點
  索引路徑驗證的 Diffusers 0.40.0；Transformers 5.14.1 保持經過驗證的整合版本；
  FFmpeg 使用長期保留的穩定版
  `n8.1.2-34-g9b6c8969e0`
- 下文所述的有界 DiffuEraser 測試已在 Diffusers 0.40.0 下重跑：RTX 5070 Ti
  透過了 22×264×264 合成 CUDA 探針，且遮罩外畫素完全一致。這僅驗證了最終執行時
  下的該有界探針，並不代表真實影片驗證
- 支援點擊瀏覽多選、重複追加選擇和拖放多個影片
- 水印移除、NVIDIA 同解析度降噪、去模糊和 NVIDIA 放大均為獨立選項；只有所有
  處理步驟都關閉時才會拒絕批次
- NVIDIA 降噪與去模糊可分別開啟，也可同時開啟；同時開啟時按
  降噪 → 去模糊 → 放大執行，並顯示可能過度處理的警告
- 提供正式支援的命令列介面，與網頁介面共用同一管線，可進行批處理、恢復、
  診斷、模型準備和許可證檢查
- Web 介面提供十四種可選語言，預設英語
- 四種引擎：快速 LaMa、E2FGVI-HQ、可選 ProPainter 和實驗性 DiffuEraser
- Unblend 是用於你自己影片的獨立引擎：透過計算還原一個已測量水印下方的畫面，並拒絕其他任何水印
- 可選 NVIDIA VFX 同解析度降噪或去模糊，之後可繼續執行 Video Super
  Resolution，並只進行一次最終編碼；原生 `*_clean` 母版預設保留，也可透過
  明確選項省略：只有 NVIDIA 衍生結果驗證成功，且新的強校驗確認程式生成的母版
  未被更改時，才會刪除該母版；使用者替換或編輯過的母版始終保留
- 在硬切鏡頭和水印軌跡跳變處拆分時序視窗，避免一個推理片段混入不同鏡頭或角落
- 可選均衡、高品質 H.264 和 FFV1/MKV 無損母版；NVENC 不可用時改用 x264
- 未檢測到水印時直接複製原始檔，不重新編碼；相容音訊也會逐位元複製
- Python、pip、FFmpeg 及三個模型檔案均執行 SHA-256 校驗和原子安裝
- 音訊合併失敗時保留已成功清理的影片
- 原子寫入 `batch_state.json`，並提供手動、本地化的中斷批次恢復面板；架構 3
  會在下次寫入時升級可恢復的架構 1 和架構 2 清單，不丟失已完成結果
- 預設只監聽本機 `127.0.0.1`

## CUDA 要求

| 模式 | 要求 | 說明 |
|---|---|---|
| **LaMa（快速）** | 建議 NVIDIA CUDA，但不是強制 | 可使用 CPU，但速度會慢很多 |
| **E2FGVI-HQ（時序品質）** | **必須使用支援 CUDA 的 NVIDIA GPU 和驅動** | 已建立的時序方案；模型按需下載 |
| **ProPainter（高品質）** | **必須使用 NVIDIA CUDA** | 可選非商業模型包約 0.19 GiB |
| **DiffuEraser（實驗性）** | **必須使用 NVIDIA CUDA** | 在 ProPainter 之外再增加約 8.86 GiB；極慢；RTX 5070 Ti 已透過一次有界的 22×264×264 合成 CUDA 測試，但不代表真實影片驗證 |
| **Unblend（你自己的已測量水印）** | 建議 NVIDIA CUDA，但不是強制 | 需要 FrameMend 不附帶的私有水印設定檔 |
| **NVIDIA 降噪/去模糊與 Video Super Resolution（可選）** | **必須使用 NVIDIA CUDA** | NVIDIA VFX 0.1.0.1；接受 NVIDIA 條款後首次下載約 468 MiB |
| **高品質輸出** | 建議支援 NVENC 的 NVIDIA GPU/驅動 | P7/CQ16；不可用時自動使用 x264 |
| **無損母版** | 內建 CPU FFV1 編碼器 | MKV 檔案非常大，適合歸檔或後期編輯 |

載入程式將執行時固定為 **PyTorch 2.13.0+cu130** 與 TorchVision
0.28.0+cu130，並保留 `sm_120` 支援，因此不需要另行安裝 CUDA Toolkit。
不要覆蓋安裝 DiffuEraser 上游 `requirements.txt`；其中固定的舊版 Torch 會破壞
已驗證的 RTX 50 系執行路徑。

更新後的私有執行時使用 **CPython 3.13.15** 與 **pip 26.2.1**。在經過驗證的
執行時重建中，啟動程式會保留現有且有效的 Gradio 上傳快取雜湊種子，使中斷批次
恢復仍能驗證相容的快取檔案，同時不會放寬原始檔內容校驗。

## Windows 一鍵便攜使用

### 要求

要求：64 位 Windows 10 22H2 或 Windows 11、首次啟動可聯網、可寫入的解壓目錄。
E2FGVI-HQ 還需要可用的 NVIDIA CUDA GPU。

### 開始使用

1. 請先在 Releases 頁面驗證該穩定版本，然後下載指定的精簡版 Windows CUDA 啟動 ZIP，
   並下載對應的 SHA-256 檔案。
   這些檔名本身不能證明檔案可用；使用前請確認不可變發行記錄並核對校驗和。
2. 完整解壓到普通資料夾。
3. 雙擊 **`C:\FM\run.bat`**。
4. 首次啟動時保持視窗開啟，等待私有執行時準備完成。
5. 瀏覽器開啟後，可在同一個佇列中選擇單個影片或一批影片。

ZIP 檔名保留版本號，但內部只有 `FM` 資料夾。請將它解壓為
`C:\FM`，不要直接在 ZIP 內執行程式。

短根目錄配合應用生成的短暫存名稱，可避開已知的第三方路徑限制，無需啟用
Windows 全域性長路徑策略。新的自動批次目錄使用 `b_YYYYMMDD_HHMMSS_xxxxxx`；
生成的輸出與上傳路徑會壓縮到 220 個 UTF-16 單元的 Windows 預算以內，但不會
重新命名或修改源影片。

小型啟動 ZIP 有意不包含數 GiB 的執行時和模型。首次執行會下載並校驗嵌入式
**CPython 3.13.15** 與 **pip 26.2.1**、雜湊鎖定的 **PyTorch
2.13.0+cu130** 和 TorchVision 0.28.0+cu130 wheel，以及固定版本 FFmpeg
`n8.1.2-34-g9b6c8969e0`。
檢測器與模型包按需下載，並按精確大小和 SHA-256 校驗。準備完成後，整個目錄可以
移動到其他目錄或磁碟，無需安裝全域性軟體。
NVIDIA VFX 也不包含在啟動 ZIP 中。明確接受 NVIDIA 的單獨條款後，應用會下載並
校驗官方固定版本 `nvidia-vfx` 0.1.0.1 wheel：下載約 **468 MiB**，安裝到
`user_data` 後約 **793 MiB**。公開發布物只有精簡啟動 ZIP；其中不包含 NVIDIA
wheel、DLL、模型或本地 FullOffline 構建。

可變檔案都儲存在：

```text
models/       verified model files
user_data/    outputs, caches, logs, temporary files, and Gradio uploads
python/       private Python and CUDA runtime
ffmpeg/       private FFmpeg and ffprobe
```

### 便攜版更新

RC.12 是第一個支援更新的版本。RC.11 及更早版本不含更新程式，因此需要先從
Releases 頁面手動下載並完整解壓一次 RC.12。完成這次過渡後，`run.bat` 在啟動
網頁介面前每天至多檢查一次是否有符合條件的新版本。更新提示是可選的，並預設選擇
**否**；只有使用者明確同意後才會開始下載和安裝。普通 CLI 命令永遠不會顯示此提示，
也不會隱式安裝更新。

> **v0.1.1 一次性全新安裝邊界：** RC.12 和 RC.13 的更新程式無法正確處理 GitHub
> 返回的多個發行版，並且要求舊的帶版本號 ZIP 根目錄。因此請將 v0.1.1 手動全新安裝到
> `C:\FM`，並保留原資料夾以便回退。只複製已完成的輸出和所需設定；不要合併
> `python`、`ffmpeg`、更新交易、快取或待處理的恢復狀態。

自動更新只允許使用 `CodaLilitari/framemend-portable` 中唯一確定、版本更新且
不可變的發行版。GitHub API 必須驗證指定 ZIP 的 SHA-256；內部
`UPDATE_MANIFEST.json` 必須驗證每個受管理檔案的大小與 SHA-256，且
`launcher.dat` 必須繫結同一份清單。更新成功後 FrameMend 會重新開啟。如果裝置
離線、使用者拒絕，或下載與驗證的任何步驟失敗，程式都會直接啟動當前已安裝版本，
不會阻塞使用。

更新只替換受管理的應用檔案。`models/`、`python/`、`ffmpeg/` 與 `user_data/`
目錄均會保留，其中包括輸出、日誌和中斷批次的恢復資料。

使用者接受應用更新後，啟動器會在匯入 Python 或 PyTorch、以及初始化 CUDA 之前，
檢查私有執行時的精確契約，包括架構版本、元件版本和新發行版雜湊鎖定依賴檔案的
SHA-256。完全匹配的執行時會直接複用；過期或不匹配的執行時會依據新發行版的鎖定
檔案重新構建，並先把最後一個已確認的 `python/` 目錄移入固定回滾目錄 `.fmold`。
FrameMend 只保留一個緊鄰的上一代執行時；固定的六字元目錄名可使已驗證的 Windows
路徑長度預算保持確定。如果安裝在切換執行時之後、提交新執行時標記之前中斷，下次
啟動會恢復已驗證的 `.fmold`。便攜版發行包固定的依賴版本具有最終優先順序；如需使用
自定義依賴版本，請採用原始碼安裝並自行管理環境。

### 崩潰診斷

引導安裝和啟動前檢查完成後，每次應用伺服器啟動都會在
`user_data/logs/runs/<run-id>/` 下建立一個本地執行目錄。其中包含
`console.log`（控制檯輸出副本）、`gpu.csv`（定期 GPU 遙測）、
`faults.log`（Python 故障診斷）和 `activity.json`（批處理、模型和影片階段標記）。
執行期間會有 `status.running.json`；正常結束時，它通常會被
`status.completed.json` 或 `status.failed.json` 替換。

這些檔案僅儲存在本機，不會上傳。執行目錄會一直保留到您手動刪除，因此請定期清理
不再需要的目錄。日誌可能包含影片檔名和完整檔案路徑，請在分享前先檢查內容。
強制重啟、驅動重置或系統崩潰可能會留下 `status.running.json`；這隻說明程式沒有
記錄正常結束，並不能證明是程式導致了崩潰。

### 構建公開啟動包或本地開發用 FullOffline 歸檔

維護者直接執行構建器時，預設生成小型啟動包：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

本地開發時，如需預裝核心執行時、FFmpeg 與三個核心模型的完整離線包：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

構建器會在 `dist/` 下生成 ZIP64、`.sha256` 校驗檔案、架構 6 的
`PORTABLE_BUILD.json`、準確的受管理檔案清單 `UPDATE_MANIFEST.json`，以及繫結該
清單的提交標記 `launcher.dat`。它只複製明確允許的應用檔案，不會打包維護者現有的
環境。正式釋出構建會拒絕有未提交改動的原始碼樹。`-AllowDirty` 只會生成未打包的
`-DEVELOPMENT-LOCAL-ONLY` 暫存目錄，不生成 ZIP、校驗檔案、更新清單或
`launcher.dat`，不得釋出。

**FullOffline 僅供開發者在本機使用。** 釋出指令碼與 CI 不得把它作為公共資產
上傳。在解決 FFmpeg 對應原始碼、執行時 SBOM、Microsoft DLL 權利與所有模型許可
之前，v0.1.1 的公開範圍僅限精簡啟動 ZIP 及其 SHA-256。

## 修復模式

### LaMa

速度較快，並按批次處理水印區域。RTX 5070 Ti 預設使用 FP16 YOLO 批次 16
和 FP32 LaMa 批次 8。也可在 CPU 上執行，但影片處理速度會明顯變慢。

### E2FGVI-HQ

使用重疊片段和相鄰幀減少逐幀閃爍，必須使用 NVIDIA CUDA。預設 RTX 5070 Ti
配置為 24 幀片段、6 幀重疊、5 幀鄰域、最多 3 個參考幀，以及受限的穩定
水印裁剪區域。上游 E2FGVI-HQ 專案及其權重按 **CC BY-NC 4.0** 處理，未經
另行許可不可用於商業用途。FrameMend 當前適配還包含源自 FuseFormer 的程式碼，
而所比對修訂版並未釋出許可證。因此組合後的 E2FGVI-HQ 元件標為 `unverified`，
除接受非商業條款外還必須確認未解決許可證警告；確認並不等於獲得許可。

所有時序模式現在都會在硬切鏡頭和水印軌跡邊界處停止參考視窗，避免無關畫面被
送入同一次推理。這能減少常見的撕裂和殘影。

### ProPainter

ProPainter 的已校驗模型包約 **0.19 GiB**，按需下載且不包含在啟動 ZIP 中。
安裝前必須審閱並接受 S-Lab License 1.0 的非商業條款：

```powershell
.\python\python.exe -m framemend.model_packs install propainter --accept-noncommercial
```

### DiffuEraser（實驗性）

DiffuEraser 在 ProPainter 先驗結果上進行擴散細化。它自身再增加約
**8.86 GiB**，連同 ProPainter 共約 **9.05 GiB**。為了給 16 GB GPU 提供可行
路徑，介面卡採用原生解析度受限 ROI、PyTorch SDPA 與分塊 CPU 卸載；卸載會使
處理速度極慢。

```powershell
.\python\python.exe -m framemend.model_packs install diffueraser --accept-noncommercial
```

**驗證狀態：**清單、可續傳下載、依賴隔離、片段邊界與卸載流程有自動化測試。
在 Diffusers 0.40.0 下，RTX 5070 Ti 已在後端支援的最小 `>256` 裁剪尺寸上透過一次
有界合成 CUDA 推理：22 幀、264×264、兩步 PCM。模型載入耗時 24.643 秒，推理耗時
19.186 秒。遮罩外畫素完全一致；PyTorch 峰值分配/保留視訊記憶體為
**5,716,349,440/5,989,466,112 位元組**，拆卸後兩個計數器均回到 33,554,432 位元組。
驅動報告的總佔用在探針前為 5,093 MiB，結束後為 4,969 MiB。這只是滿足最小輸入
條件的合成探針，並不代表真實影片畫質、時長或穩定性的驗證。DiffuEraser
仍屬實驗性功能，且速度極慢；如需可靠工作流程，請使用 E2FGVI-HQ 或 ProPainter。

### Unblend（精確還原你自己水印下的畫面）

Unblend 不會在水印區域重新繪製畫面，而是減去半透明水印，修復影片編碼器在水印邊緣造成的改變，並且從不更動水印以外的像素。它只適用於一個帳號的水印，並需要 `models/unblend` 中該水印的私有測量設定檔；FrameMend 既不附帶也不下載此類檔案。沒有設定檔時，網頁介面不會列出該引擎。

Unblend 會先讀取水印中的帳號名稱。帶有其他帳號水印的影片會被拒絕並保持原樣；沒有水印的影片會直接通過，不重新編碼。它接受 30 fps 的 1280×704 和 704×1280 原始檔案，最長約 15 秒。它不載入檢測器或模型套件，因此無需確認許可證；遮罩覆蓋範圍對它沒有影響。

在一次已知真實畫面的測量中（1,184 幀），水印像素上的精度為 44.1 dB PSNR，ProPainter 為 24.8 dB，DiffuEraser 為 24.2 dB。該結果只針對一個帳號的水印，並非通用基準測試。

## 遮罩覆蓋範圍與時序穩定

Web 介面為每種清理引擎提供**遮罩覆蓋範圍**選項：

- **保守：** 穩定已經驗證的檢測結果，不增加預設填充；儘量保留源畫面，但可能留下
  較淡的水印邊緣。
- **標準：** 預設且推薦；在單個場景內穩健平滑檢測框，只恢復有檢測證據支援的短缺口，
  並按解析度增加適度邊距。
- **更寬：** 使用更長的時序視窗，跨越稍長但仍有依據的缺口，併為持續出現的使用者名稱或
  半透明邊緣進一步擴大遮罩；這會要求清理引擎重建更大範圍的來源影像。

所有預設都會避免讓一次孤立偵測擴展為整段軌跡，並會在硬切鏡頭和水印位置跳變處
停止，也不會填補沒有依據的長缺口。更寬模式不會提高 YOLO 本身的召回率；它只會改變
有界的時序恢復並擴大保留檢測周圍的遮罩。

## 可選 NVIDIA 清理與放大（rc.9）

rc.9 將 NVIDIA 降噪、去模糊與放大拆分為獨立控制元件。所有步驟均直接在便攜
PyTorch/Gradio 應用中執行，**不需要 ComfyUI**。每個 NVIDIA 步驟都需要
64 位 Windows、內建 CPython 3.13.15、支援 CUDA 的 NVIDIA GeForce RTX GPU 與
相容的當前 NVIDIA 驅動。Studio 和 Game Ready 均可能正常工作；長時間創作
任務更保守地建議使用 Studio 驅動。

- **降噪：** 預設關閉；開啟後有獨立強度，預設低，另有中、高、超高。
- **去模糊：** 獨立且預設關閉；同樣可選低、中、高、超高強度。
- 兩者可同時啟用；介面會提示紋理損失、光暈與過度處理風險。
- **放大：** 預設關閉。
- **目標：** 預設 UHD；另有保持寬高比的 FHD、QHD、UHD 與
  1.5x/2x/3x/4x。
- **放大模型：** 預設 **Standard High**；另有 Standard Ultra、
  Clean-source High 與 Clean-source Ultra。
- **編碼器：** 預設自動。輸出兩邊均不超過 4096 畫素時選擇 H.264；任一邊
  超過 4096 時選擇 HEVC。顯式 H.264 超過 4096 或任一邊超過 8192 會被拒絕。

選擇清理或放大後會顯示 NVIDIA 條款接受控制元件。首次下載前必須明確接受
[NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/)、
[AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/)
和 [Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)。
之後應用只把官方 [`nvidia-vfx` 0.1.0.1](https://pypi.org/project/nvidia-vfx/)
下載並校驗到 `user_data`；便攜 ZIP 不分發 NVIDIA wheel、DLL 或模型。

| 處理方式 | 輸出 |
| --- | --- |
| 僅移除水印 | `*_clean` |
| 直接降噪 / 去模糊 | `*_dn` / `*_db` |
| 同時直接降噪和去模糊 | `*_dn_db` |
| 直接放大 | `*_up` |
| 直接清理 + 放大 | `*_dn_up` / `*_db_up` |
| 兩種直接清理 + 放大 | `*_dn_db_up` |
| 水印 + 清理 | `*_clean_dn` / `*_clean_db` |
| 水印 + 兩種清理 | `*_clean_dn_db` |
| 水印 + 放大 | `*_clean_up` |
| 水印 + 一種清理 + 放大 | `*_clean_dn_up` / `*_clean_db_up` |
| 四個步驟全部啟用 | `*_clean_dn_db_up` |

短階段標記依次為 `clean`（移除水印）、`dn`（降噪）、`db`（去模糊）和
`up`（放大）；對應的緊湊字尾為 `_clean`、`_dn`、`_db` 與 `_up`，始終按處理
順序排列。現有恢復清單繼續使用其中已經記錄的舊檔名。

啟用水印移除時，會先逐個清理全部影片。預設先發布每個原生 `*_clean` 母版。
取消勾選**保留去水印母版**後，只有 NVIDIA 衍生結果驗證成功，且新的強校驗確認
這個生成的清理檔案未被更改時，才會省略它。使用者替換或編輯過的清理檔案會保留。隨後
完全卸載偵測器和修復模型，再啟動一個隔離的 NVIDIA 工作程序。每幀
嚴格按以下順序：

```text
decode → optional Denoise → optional Deblur → optional Upscale → one download/final encode
```

**降噪 → 去模糊 → 放大** 是 FrameMend 的工程判斷：NVIDIA 說明兩種清理均保持
解析度不變，並指出去模糊可用於 super resolution 之前，但沒有規定兩種清理的
具體先後順序。對有噪聲素材進行去模糊可能放大偽影；同時開啟兩者時請格外檢查結果。

因此 NVIDIA 清理後繼續放大時不會儲存清理專用中間檔案。原生 `*_clean` 母版
預設保留。若取消保留選項，FrameMend 僅在 NVIDIA 衍生結果驗證成功後刪除這個
生成檔案，而且刪除前還會重新執行強校驗，確認該清理檔案自生成後未被更改。使用者
替換或編輯過的清理檔案會保留。取消處理或 NVIDIA 致命初始化失敗時，介面與恢復
清單會明確列出仍然保留、已經驗證的清理回退檔案，使其繼續可恢復。僅移除水印的任務
始終保留其唯一輸出。
關閉移除時，工作程序直接接收未改動的源影片。只有水印移除、NVIDIA 清理和放大
全部關閉時才拒絕任務。

透過預檢後會使用匹配的 H.264 或 HEVC NVENC；HEVC MP4 帶 `hvc1` 標籤。
NVENC 預檢失敗時，控制檯和日誌會明確報告 x264 或 x265 回退。NVIDIA 衍生影片
即使封裝為 MKV 也仍是**有損**的；在容器允許時保留相容音訊、後設資料、章節和
附加流。

Video Super Resolution 可能生成合理但非原始的細節，無法找回源影片中不存在的
資訊。API 逐幀呼叫，本整合不宣稱時序感知。請保留原影片以及啟用移除時的原生
`*_clean`，並檢查人臉、文字、細線、快速運動、過度平滑和振鈴。

當前首先支援恆定幀率、無旋轉、方形畫素的 8 位 SDR；HDR/10 位、VFR、帶旋轉及
非方形畫素源會被跳過，而不是被靜默改變。
對於可接受的輸入，RGB 管線會依據原始檔明確設定色彩範圍與轉換矩陣，而不是使用
FFmpeg 的隱式預設值。底層 API 和濾鏡限制請參閱
[NVIDIA VFX Python API](https://docs.nvidia.com/maxine/vfx-python/latest/api.html) 與
[Video Super Resolution 文件](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)。

舊的雙效果清理加放大鏈路已於 2026-08-03 透過 rc.8 有界硬體驗證。RTX 5070 Ti 連續三次
執行均無 OOM 或驅動重置；雙效果載入後，驅動報告仍有 14.62 GiB 可用視訊記憶體。
Denoise Low 會明顯柔化高頻棋盤測試紋理，因此清理仍預設關閉，建議逐一檢查輸出。
rc.9 新三效果鏈也單獨透過了
[RTX 5070 Ti 有界驗證](docs/validation/rc9-rtx-5070-ti.md)：三次連續完整鏈路、
僅清理模式、4096 以上 HEVC、取消與恢復、音訊同步、工作程序退出及視訊記憶體回收均在
無 OOM 或驅動重置的情況下完成。完整鏈路在合成素材上出現了可見的邊緣平滑和輕微
光暈/振鈴，因此該組合仍是依賴源素材的高階選項。

## 輸出品質

網頁介面預設使用高品質模式：在 CUDA 系統上採用 NVENC P7、CQ16 和全解析度
多遍分析，不設定由原始碼率推導的上限。清理母版編碼本身不會縮放或放大畫面；
可選 NVIDIA VFX 處理使用一次獨立的最終 H.264/HEVC 編碼。水印移除的高品質
模式仍是有損 H.264。均衡模式保留體積更小、速度更快的 P6/CQ18。

無損母版使用 FFV1 level 3 和 MKV 儲存清理後的 BGR 幀，不再引入一次有損影片
編碼，但檔案會非常大，建議使用 VLC、mpv、FFmpeg 或支援 FFV1 的編輯器。
未檢測到水印的影片不會重新編碼：普通模式在相同容器下直接複製，選擇無損
MKV 時則無損重封裝。已編輯影片會優先複製原音訊，僅在容器不相容時回退到
高品質 AAC。

## 批次處理

點擊 **Browse and add videos** 開啟 Windows 多檔案選擇器；按住 Ctrl 或
Shift 可選擇多個檔案，也可以再次點擊來追加檔案，或把多個 MP4、MOV、AVI、
MKV 檔案拖入列表。保留 **移除水印** 開啟即可清理；關閉後可直接執行 NVIDIA
清理、放大或兩者。然後只需點擊一次 **處理所選影片**。

網頁介面會顯示永久輸出目錄。便攜版批次儲存在：

```text
<portable-folder>\user_data\gradio_outputs\
b_YYYYMMDD_HHMMSS_xxxxxx\
```

原始碼執行的網頁介面預設使用
`<repository>\gradio_outputs\b_YYYYMMDD_HHMMSS_xxxxxx\`；設定
`FRAMEMEND_DATA_DIR` 時使用其下方同一路徑。正式支援的 CLI 預設寫入
`user_data\cli_outputs\b_<timestamp>_<id>\`；`--output-dir` 指定批次
目錄，`--output` 僅用於一個輸入對應一個明確輸出檔案。

開啟水印移除時，影片會逐個執行以保持視訊記憶體穩定；檢測器和所選清理模型只在清理
階段保持載入。直接 NVIDIA 模式不會載入這兩者：原始輸入會交給隔離的 NVIDIA
工作程序，該程序為整批任務載入一次所選效果，並在完成後退出。每個影片完成後會立即出現
在結果列表中，並儲存在介面顯示的輸出資料夾裡。普通清理輸出保留源容器副檔名，
例如 `name_clean.mp4` 或 `name_clean.mov`；無損母版使用 `name_clean.mkv`。
重名時自動新增數字。網頁介面不再為處理結果建立總 ZIP。

同時開啟移除和任一 NVIDIA 步驟時，程式先生成原生清理結果，再卸載移除模型，
並對全部成功檔案執行一次 NVIDIA 階段。預設保留這些母版；取消保留核取方塊則僅
在衍生結果驗證成功，且新的強校驗確認程式生成的 `_clean` 檔案未被更改後，省略
該清理檔案。使用者替換或編輯過的檔案會保留。失敗、取消或 NVIDIA 致命設定錯誤時，
已驗證的清理備援檔案仍會顯示並保持可恢復。準確字尾見上表，且不會儲存 NVIDIA
清理專用中間檔案。

關閉移除時，所選 NVIDIA 步驟直接接收原始輸入。不會建立中間
`name_clean.*`，每個原始檔案都保持不變。

點擊隨介面語言本地化的 **Stop current batch** 可直接發出取消訊號，無需排在 GPU
佇列後面。NVIDIA 處理期間，監督器會安全終止工作程序樹；已經完成的輸出、原生
母版和所有原始輸入都會保留。清理器或經過校驗的下載會在下一個安全點協作停止。

### 恢復中斷批次

網頁介面與 CLI 的共用管線會在初始化以及每個已驗證檔案或階段後原子寫入架構 3
的 `batch_state.json`。其中記錄準確設定、原始檔指紋、預期輸出、驗證結果、
失敗、取消和待處理工作。下次啟動時，只有發現可恢復清單才顯示 **恢復中斷批次**。

預設執行和網頁介面會為每個批次建立唯一目錄，因此 `batch_state.json` 與輸出檔案
位於同一目錄。CLI 使用可重複利用的 `--output-dir` 或 `--output` 時，清單會單獨
存放在 `.fm-b\<batch-id>.json`，避免後續執行覆蓋先前的恢復資料。使用
`framemend recover --root <output-folder>` 可列出這些清單。舊的
`processed_*\batch_state.json` 與
`.framemend-batches\<batch-id>\batch_state.json` 仍可原地讀取；恢復不會重新命名
其中已經驗證的輸出。

恢復始終需要手動選擇：**繼續** 會還原準確設定、重新驗證現有輸出，只重試待處理
或中斷工作；**忽略** 只把批次標記為已放棄，不會刪除原始檔、輸出、日誌或清單。
可用的架構 1 和架構 2 清單仍可讀取，並會在下次寫入時原子升級為架構 3，保留已完成輸出。CLI
使用 `framemend recover`。

## 正式支援的命令列與 Python 管線

便攜版使用者執行 **`framemend-cli.bat`**；原始碼安裝使用者可使用 `framemend` 或
`python -m framemend`。正式支援的命令包括 `process`、`recover`、
`doctor`、`models`、`licenses` 與 `web`：

- `framemend process`
- `framemend recover`
- `framemend doctor`
- `framemend models status|install`
- `framemend licenses [--json]`
- `framemend web [--open-browser]`

這些命令均使用規範的 `framemend` 名稱空間。rc.9 是一次明確的
名稱空間切換，不再提供舊 `sorawm` 包、`SoraWM` 類或 `SORAWM_*` 環境變數。

`framemend process` 可接收多個檔案或目錄；目錄預設不遞迴，指定
`--recursive` 後才遞迴。水印移除預設開啟；降噪（`--denoise`）、去模糊
（`--deblur`）與放大（`--upscale`）可獨立啟用。CLI 不會預設為使用者接受任何
許可證條件；選擇相應元件時必須明確提供條款接受和未解決許可證警告確認引數。

所有組合、輸出路徑、退出碼和示例見
[CLI 參考文件](docs/cli-reference.md)。
Web 介面、CLI 與正式支援的 Python 批處理 API 都只是 `framemend.pipeline` 上的
適配層。資料恢復遷移用於保留現有輸出，不表示舊 API 繼續相容。更多資訊請參閱
[開發者指南](docs/developer-guide.md)。

## 網頁介面語言

頁面頂部的選擇器提供：

- 英語（`en`，預設）
- 俄語 / Русский（`ru`）
- 烏克蘭語 / Українська（`uk`）
- 德語 / Deutsch（`de`）
- 現代喬克託語 / Chahta Anumpa（`cho`）
- 簡體中文（`zh-Hans`）
- 繁體中文（`zh-Hant`）
- 日語 / 日本語（`ja-JP`）
- 韓語 / 한국어（`ko-KR`）
- 拉丁美洲西班牙語 / Español — Latinoamérica（`es-419`）
- 巴西葡萄牙語 / Português — Brasil（`pt-BR`）
- 法語 / Français（`fr-FR`）
- 泰語 / ไทย（`th-TH`）
- 越南語 / Tiếng Việt（`vi-VN`）

這是十四種可選擇的應用內語言。英語仍是預設語言；兩個中文變體分別由使用者
明確選擇，不會根據瀏覽器或作業系統語言自動推斷。

OpenAI 的 [Sora 2 釋出頁面](https://openai.com/index/sora-2/)記錄了最初在美國和
加拿大的上線，但沒有釋出各國流行度資料。一篇當時的
[TechCrunch 報道](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/)
記錄了歷史上的 Android 上線市場，包括美國、加拿大、日本、韓國、臺灣、泰國和
越南。OpenAI 還曾以
[日語](https://openai.com/ja-JP/index/sora-2/)、
[韓語](https://openai.com/ko-KR/index/sora-2/)、
[拉丁美洲西班牙語](https://openai.com/es-419/index/sora-2/)、
[巴西葡萄牙語](https://openai.com/pt-BR/index/sora-2/)、
[法語](https://openai.com/fr-FR/index/sora-2/)、
[泰語](https://openai.com/th-TH/index/sora-2/)和
[越南語](https://openai.com/vi-VN/index/sora-2/)釋出 Sora 2 官方資訊。這組語言用於
覆蓋上線市場及更廣泛的受眾，並非經過驗證的流行度排名，也不證明特定國家的可用性、
背書或上線情況。這些 OpenAI 本地化頁面現在註明，原版 Sora 體驗已於 2026 年 4 月
26 日停止服務，因此不能用來證明產品目前可用。喬克託語翻譯在有可靠資料時採用當代正字法；未能確認標準軟體術語
時保留清晰的英語技術詞，歡迎社群審校。

## 原始碼安裝

Windows 使用者建議使用上面的便攜啟動器。開發者也可以使用
[uv](https://docs.astral.sh/uv/)：

```bash
uv sync
```

可復現的原始碼基線為 CPython 3.13.15。受支援的 Windows/Linux x86-64 系統使用
PyTorch 2.13.0 與 CUDA 13.0。手動原始碼環境還必須安裝 FFmpeg，或將其放入
`ffmpeg/`。

執行正式支援且不自動開啟瀏覽器的 Web 命令：

```bash
python -m framemend web
```

該命令只列印本地網址，不自動開啟瀏覽器；需要自動開啟時請加
`--open-browser`。便攜版 `run.bat` 仍按面向瀏覽器的方式啟動。

正式支援的 Python 批處理用法：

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

## 高階覆蓋選項

便攜版預設設定適合 RTX 5070 Ti。可選環境變數包括：

- `FRAMEMEND_DETECTION_BATCH_SIZE`
- `FRAMEMEND_INPAINT_BATCH_SIZE`
- `FRAMEMEND_UNBLEND_BATCH_SIZE`
- `FRAMEMEND_USE_NVENC=0`：強制使用軟體 x264
- `FRAMEMEND_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
- `FRAMEMEND_MASK_COVERAGE=conservative|standard|wider`
- `FRAMEMEND_NVENC_PRESET`、`FRAMEMEND_NVENC_CQ` 與 `FRAMEMEND_NVENC_MULTIPASS`
- `FRAMEMEND_GRADIO_PORT`：指定固定本地埠
- `FRAMEMEND_E2FGVI_CLIP_LENGTH`
- `FRAMEMEND_E2FGVI_OVERLAP`
- `FRAMEMEND_E2FGVI_NEIGHBOR_STRIDE`
- `FRAMEMEND_E2FGVI_MAX_REFS`
- `FRAMEMEND_E2FGVI_ROI_MARGIN`
- `FRAMEMEND_E2FGVI_MASK_PADDING`
- `FRAMEMEND_E2FGVI_MAX_ROI_PIXELS`
- `FRAMEMEND_E2FGVI_BF16`
- `FRAMEMEND_E2FGVI_COMPILE`

## 資料集

原作者已將標註資料集釋出在
[Hugging Face](https://huggingface.co/datasets/LLinked/sora-watermark-dataset)。

## 許可證

> **技術合規審計，不是法律意見。** 未解決專案仍然未解決；FrameMend Portable
> v0.1.1 不宣稱已經完整獲得法律許可。接受條款或確認警告不會授予權利，也不能替代
> 針對預期使用與再分發場景的權利審查。

FrameMend Portable 仍是 linkedlist771 的 SoraWatermarkCleaner 的 Apache-2.0
分支，並保留根目錄 [LICENSE](LICENSE)。本專案獨立於 linkedlist771、OpenAI 和
NVIDIA，也未獲得其認可或背書。
執行時元件保留各自許可證，具體包括：

- 暫時保留的 Ultralytics 包採用 AGPL-3.0；分發中包含完整 AGPL-3.0 文字與原始碼
  地址，但當前檢測器權重的權利仍標記為未解決。
- 上游 E2FGVI-HQ 專案/權重與 ProPainter 有非商業條款。FrameMend 的 E2FGVI
  適配包含源自 FuseFormer 的程式碼，而所比對修訂版未釋出許可證；修改後內建的
  ProPainter/RAFT 與 DiffuEraser 原始碼對映也未完全固定。這些元件仍為
  `unverified`。Stable Diffusion 元件採用各自 OpenRAIL 條款；NVIDIA VFX 需要
  單獨接受 NVIDIA 條款。
- LaMa/Big-LaMa 與 SpyNet/OpenMMLab 的程式碼和權重來源分別記錄；不能把程式碼許可
  自動推定為權重許可。權重權利未獲得獨立驗證時，相應條目仍為
  `unverified`/未解決。
- 固定的 PCM 權重儲存庫沒有宣告許可證，因此標記為未解決，而不是 Apache-2.0。
- 便攜 FFmpeg 構建採用 GPL。FullOffline 僅為本地開發工具，不是公共釋出資產。

重新分發或商業使用前，請閱讀 [LICENSE_SCOPE.md](LICENSE_SCOPE.md) 中的原始碼許可
邊界、完整的 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)、記錄版本、原始碼
修訂、雜湊、許可證檔案、再分發狀態、接受要求及 `verified`/`unverified` 狀態
的機器可讀 [THIRD_PARTY_COMPONENTS.json](THIRD_PARTY_COMPONENTS.json)，以及
[v0.1.0 技術許可證審計](docs/license-audit/windows-cuda-v0.1.0.md)。

## 引用

請保留原專案引用：

```bibtex
@misc{sorawatermarkcleaner2025,
  author = {linkedlist771},
  title = {SoraWatermarkCleaner},
  year = {2025},
  url = {https://github.com/linkedlist771/SoraWatermarkCleaner}
}
```

## 致謝

- **linkedlist771**：原始專案與檢測器
- **Andrei Pemberton**
  ([@andreipemberton](https://github.com/andreipemberton)) 與 **Coda Lilitari**
  （專案 AI 合作者）：Windows 便攜執行時、
  RTX 50 系 CUDA 最佳化、流式批處理、
  十四種可選網頁介面語言、四引擎整合、場景/軌跡邊界保護、按需校驗模型包、
  順序 NVIDIA VFX 清理/放大、中斷批次恢復、NVENC 與可靠性改進
- [IOPaint](https://github.com/Sanster/IOPaint)：LaMa 整合基礎
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI)：時序影片修復架構
- [ProPainter](https://github.com/sczhou/ProPainter) 與
  [DiffuEraser](https://github.com/lixiaowen-xw/DiffuEraser)：可選影片修復架構
- [NVIDIA Video Effects](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)：
  可選且單獨許可的 Video Super Resolution 執行時。本專案不隸屬於 NVIDIA，
  也未獲 NVIDIA 背書。
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics)：目標檢測
