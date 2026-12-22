# FrameMend Portable

> **v0.1.1 — アカウント移行のみ:** 正規リポジトリは [CodaLilitari](https://github.com/CodaLilitari)/[framemend-portable](https://github.com/CodaLilitari/framemend-portable) です。
> 管理者の報告によると、両方の GitHub アカウントが制限されています。以下のリンクは予定された配布ファイルを示すもので、公開済みであることや一般からアクセスできることの証明ではありません。
> 既存パッケージはアカウントを自動で切り替えません。検証済み ZIP を新しいフォルダーに展開し、旧環境を残してください。[手動移行](docs/account-migration.md)を参照してください。ローカルで受け取ったパッケージは GitHub の一般公開状態に関係なくインストールできますが、初回のコンポーネント取得にはネットワーク接続が必要です。
> 処理コードと依存関係は変更していません。v0.1.0 の試験結果と RC.14 の画面画像は過去の記録であり、新たな GPU 試験を実施したとは主張しません。
> [FrameMend-Portable-Windows-CUDA-v0.1.1.zip](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip) · [SHA-256](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256)

> **変更通知:** この README は FrameMend Portable フォークによって
> [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> から変更されています。変更履歴は [CHANGELOG.md](CHANGELOG.md) を参照してください。

**Windows 用 Sora ウォーターマーク除去ツール — NVIDIA GeForce RTX GPU、
CUDA アクセラレーション、拡張された時間軸クリーニング向けに最適化した独立ポータブルフォークです。**

> **v0.1.1 安定版識別情報:** リリースタグは
> `windows-cuda-v0.1.1` です。公開バイナリアセットとして認められるのは
> `FrameMend-Portable-Windows-CUDA-v0.1.1.zip` と、その隣にある
> `.zip.sha256` ファイルだけです。公開されている場合は、
> [Releases ページ](https://github.com/CodaLilitari/framemend-portable/releases)
> からその正確な名前のファイルをダウンロードしてください。GitHub が自動生成する
> ソースコードアーカイブをポータブルアプリとして使用しないでください。この文書だけでは
> アセットが現在利用可能であることを証明しません。Releases ページのイミュータブルな
> リリース記録とチェックサムを確認してください。範囲を限定した v0.1.0 の証拠は
> [リリースノート](docs/release-notes/windows-cuda-v0.1.0.md)
> に記録されていますが、あらゆるハードウェア、安定性、互換性、画質を保証するものではありません。
>
> **技術的なライセンス警告:** v0.1.0 の 20 コンポーネントのインベントリでは、
> 9 件が `verified`、11 件が `unverified` です。未検証項目には検出器の重み、
> PCM の重み、現行 E2FGVI/FuseFormer 派生ソースの問題が含まれます。
> これは法的助言ではなく、このビルドが完全にライセンス確認済みであるとは表明しません。
> 警告への同意は確認済みであることを記録するだけで、許可を創設したり、
> ライセンス問題を解消したり、追加の権利を付与したりするものではありません。
>
[English](README.md) | [Русский](README-ru.md) |
[Українська](README-uk.md) | [Deutsch](README-de.md) |
[Chahta Anumpa](README-cho.md) | [简体中文](README-zh.md) |
[繁體中文](README-zh-Hant.md) | **日本語** | [한국어](README-ko.md) |
[Español — Latinoamérica](README-es-419.md) |
[Português — Brasil](README-pt-BR.md) | [Français](README-fr.md) |
[ไทย](README-th.md) | [Tiếng Việt](README-vi.md)

**ドキュメント:** [Windows 完全ユーザーガイド](docs/windows-user-guide.md) ·
[Windows ビジュアルクイックスタート](docs/windows-quick-start.md) ·
[ワンクリック・ポータブル詳細ガイド](one-click-portable.md) ·
[CLI リファレンス](docs/cli-reference.md) ·
[ソース、Python、Web インターフェース](docs/developer-guide.md) ·
[v0.1.0 リリースノート](docs/release-notes/windows-cuda-v0.1.0.md)

> **独立フォークについて:** FrameMend Portable は、**linkedlist771** が作成し
> Apache-2.0 で配布している
> [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> の独立フォークです。linkedlist771、OpenAI、NVIDIA のいずれとも提携しておらず、
> いずれからも承認されていません。
>
> このフォークの Windows ポータビリティ、RTX 50 シリーズ CUDA プロファイル、
> バッチキュー、4 エンジンのクリーニング経路、高度なシーン／トラック境界対応の
> 時間軸クリーニング、オプションの NVIDIA VFX クリーニングと
> Video Super Resolution、NVENC 経路、中断バッチ復旧、ソース保持強化は、
> **Andrei Pemberton**
> ([@andreipemberton](https://github.com/andreipemberton)) と、
> AI コーディング協力者
> **Coda Lilitari** が共同開発しました。FrameMend フォークのリポジトリと
> リリースは Andrei Pemberton が管理・公開しています。

FrameMend Portable は YOLO モデルで移動する Sora ウォーターマークを検出し、
検出領域をインペイントします。所有している動画、または変更する権限がある動画にだけ使用してください。

フォークの開発履歴は [CHANGELOG.md](CHANGELOG.md) に記録されています。

**プロジェクト説明:** FrameMend Portable は、複数ファイルのバッチ処理、
個別のクリーン出力、LaMa、E2FGVI-HQ、ProPainter、実験的な DiffuEraser、
ソース忠実 NVENC と lossless-master 出力プロファイル、同一解像度の
NVIDIA VFX クリーニングとアップスケール、RTX 50 シリーズ向け CUDA 調整、
拡張時間軸クリーニング、手動の中断バッチ復旧、14 の選択可能な Web UI 言語を備えた、
独立した Windows ポータブル Sora ウォーターマーク除去ツールです。
すべての時間軸エンジンと NVIDIA VFX 処理には CUDA が必要です。
LaMa には低速な CPU フォールバックがあります。Andrei Pemberton と
AI 協力者 Coda Lilitari が開発しています。

<table>
  <tr>
    <td width="50%">
      <h3 align="center">ウォーターマーク除去後</h3>
      <video src="https://github.com/user-attachments/assets/8cdc075e-7d15-4d04-8fa2-53dd287e5f4c" width="100%"></video>
    </td>
    <td width="50%">
      <h3 align="center">オリジナル</h3>
      <video src="https://github.com/user-attachments/assets/4f032fc7-97da-471b-9a54-9de2a434fa57" width="100%"></video>
    </td>
  </tr>
</table>

## このフォークで改善された点

- 自己ブートストラップ式で、配置場所に依存しない Windows ランチャー
- アップデーター対応のポータブル構成。v0.1.1 が現在の一度きりの手動クリーン
  インストール境界で、場所は `C:\FM` です。変更不能な RC.12／RC.13 パッケージは、
  リリースパーサーとアーカイブルートの契約に互換性がありません。v0.1.1 より後の
  スキーマ 2 更新は Web 起動時に提示され、イミュータブルな GitHub リリースメタデータ、
  正確な ZIP ダイジェスト、内部の管理対象ファイル一覧、最終 `launcher.dat`
  コミットマーカーがすべて一致した場合にのみ適用されます
- 展開フォルダー内に保持される専用 CPython 3.13.15 ランタイムと FFmpeg
- CUDA 13.0 上の PyTorch 2.13.0 と TorchVision 0.28.0、
  RTX 50 シリーズ（`sm_120`）のネイティブ対応
- pip 26.2.1、Gradio 6.25.0、FastAPI 0.141.1、Starlette 1.6.0、
  Pillow 12.3.0、Requests 2.34.2 への協調的なランタイムセキュリティ更新、
  Diffusers 0.40.0 の分割チェックポイント・パス検証修正。検証済みの
  Transformers 5.14.1 は維持し、FFmpeg は保持期間の長い安定版
  `n8.1.2-34-g9b6c8969e0` に更新
- 下記の範囲限定 DiffuEraser ゲートを Diffusers 0.40.0 で再実行。
  RTX 5070 Ti 上の 22×264×264 合成 CUDA プローブはマスク外画素の完全一致で通過しました。
  これはその限定プローブだけの最終ランタイム証拠であり、代表的な実写動画検証ではありません
- クリック式の複数動画選択、選択の追加、ドラッグ＆ドロップ
- 独立した **ウォーターマークを除去** トグルと、オプションの同一解像度
  NVIDIA Denoise／Deblur、さらにオプションのアップスケール。
  ウォーターマーク除去なしでクリーニングのみ、アップスケールのみ、対応する任意のチェーンを実行でき、
  すべての処理段階が無効なバッチだけを拒否します
- Denoise と Deblur は個別にも同時にも選択できます。高度なチェーンは
  Denoise → Deblur → Upscale の順で実行され、テクスチャ損失、ハロー、
  リンギング、過剰処理の可能性を警告します
- Web UI と同じ `framemend.pipeline` サービスを使用する対応 CLI と Python
  バッチ API。処理、復旧、診断、モデル準備、ライセンス確認、キャンセルに対応
- 英語、ロシア語、ウクライナ語、ドイツ語、現代チョクトー語、簡体字中国語、
  繁体字中国語、ラテンアメリカ向けスペイン語、ブラジル向けポルトガル語、
  フランス語、日本語、韓国語、タイ語、ベトナム語の Web UI を選択可能。
  既定値は常に英語
- 4 つのクリーニングエンジン: 高速フレームバッチ LaMa、E2FGVI-HQ、
  オプション ProPainter、実験的 DiffuEraser
- 自分の動画専用の別エンジンUnblend。測定済みの1つの透かしの下にある映像を計算で復元し、他の透かしは処理しません
- ソース解像度での NVIDIA VFX Denoise／Deblur の一方または両方、
  続けてオプションの Video Super Resolution を順次実行し、最終エンコードは 1 回だけ。
  ネイティブ `*_clean` マスターは既定で保持され、チェーン後の NVIDIA 結果の検証と、
  生成したクリーンファイルが変更されていないことを確認する新たな強い検証の
  両方が成功した場合だけ省略できる表示オプションがあります
- ハードシーンカットとウォーターマーク・トラックのジャンプで時間軸推論を分割し、
  無関係なショットや別のウォーターマーク位置を同一モデルウィンドウに混在させません
- 検証済みのシーン内ボックス平滑化と限定的なギャップ復旧を備える、
  Conservative、Standard、Wider のマスク範囲
- Balanced、高品質 H.264、FFV1 lossless-master 出力プロファイル。
  NVENC アクセラレーションと自動 x264 フォールバック
- ウォーターマークが検出されなかった場合の、再エンコードなしの完全パススルー
- ビット単位互換のオーディオコピー。互換性が必要な場合のみ高品質 AAC にフォールバック
- 編集後の形式が許す範囲で、ソースのフレームレート、カラータグ、
  コンテナメタデータ、チャプターを保持
- Python、pip、FFmpeg、3 つのモデルファイルについて、完全にハッシュ固定された
  Windows 依存関係、SHA-256 検証、アトミックインストール
- アプリローカルの Microsoft C++ ランタイムにより、PyTorch は
  事前インストール済み Visual C++ Redistributable に依存しません
- ローカルのキャッシュ、モデル、一時ファイル、ログ、出力。
  開発者の AppData や Torch キャッシュには依存しません
- 正常にクリーニング済みの映像を保持するオーディオ結合復旧
- アトミックな `batch_state.json` マニフェストと、ローカライズされた手動
  **中断バッチを復旧** パネル。完了ファイルを再検証し、保留中または中断された作業だけを再試行します。
  スキーマ 3 は強いソースダイジェストを追加し、完了出力を破棄せずに復旧可能な
  スキーマ 1／2 マニフェストを読み込めます。限定的な旧 Gradio キャッシュ検査は、
  パス、サイズ、内容変更の拒否を弱めずに、タイムスタンプだけの書き換えを証明できます
- 復旧検証と限定エラーを表示。コントロールとサーバー側の単一実行（single-flight）ロックが
  Resume の重複要求を防止し、Web UI は現在の再開試行で新たに完了した出力だけを公開
- 既定で `127.0.0.1` のみにバインドするローカル Gradio

## CUDA 要件 — 最初にお読みください

| モード | 要件 | 注記 |
|---|---|---|
| **LaMa (Fast)** | NVIDIA CUDA 推奨、必須ではない | 非常に低速な CPU フォールバックあり |
| **E2FGVI-HQ (Temporal Quality)** | **動作する CUDA ドライバーを備えた NVIDIA GPU が必要** | 確立された時間軸オプション。モデルは必要時にダウンロード |
| **ProPainter (High Quality)** | **NVIDIA CUDA が必要** | オプションの約 0.19 GiB 非商用モデルパック |
| **DiffuEraser (Experimental)** | **NVIDIA CUDA が必要** | ProPainter の後に約 8.86 GiB 追加。極めて低速。RTX 5070 Ti 上で限定的な 22×264×264 合成 CUDA プローブを 1 回通過したが、代表的な実写動画検証ではない |
| **Unblend（測定済みの自分の透かし）** | NVIDIA CUDA 推奨、必須ではない | FrameMendに同梱されない非公開の透かしプロファイルが必要 |
| **NVIDIA Denoise/Deblur と Video Super Resolution（オプション）** | **NVIDIA CUDA が必要** | NVIDIA VFX 0.1.0.1 に固定。初回利用時に NVIDIA 条件への同意が必要で、約 468 MiB をダウンロード |
| **高品質出力** | 互換 NVIDIA ドライバー／GPU 推奨 | NVENC P7/CQ16。自動的に x264 へフォールバック |
| **Lossless master** | CPU FFV1 エンコーダーを同梱 | 非常に大きい MKV。保存・編集向け |

ブートストラップはランタイムを **PyTorch 2.13.0+cu130** と
TorchVision 0.28.0+cu130 に固定し、`sm_120` をネイティブ対応します。
CUDA Toolkit、システム Python、Git、FFmpeg のインストールや `PATH` の変更は不要です。
CUDA モードには最新の NVIDIA ディスプレイドライバーが必要です。
オプションバックエンドの上流依存関係定義をこのランタイムへ上書きインストールしないでください。
DiffuEraser の上流は、実証済み RTX 50 シリーズ経路を失わせる古い Torch を固定しています。

更新された専用ランタイムは **CPython 3.13.15** と **pip 26.2.1** を使用します。
Gradio 6.25.0、FastAPI 0.141.1、Starlette 1.6.0、Pillow 12.3.0、
Requests 2.34.2 が以前の Web／ランタイムスタックを置き換えます。
検証済みのランタイム再構築では、ランチャーが有効な既存 Gradio
アップロードキャッシュ・ハッシュシードを保持し、中断バッチ復旧が互換キャッシュの
認証を継続できるようにします。ソース内容検証を弱めるものではありません。

## Windows でのワンクリック・ポータブル利用

### 要件

- 64 ビット Windows 10 22H2 または Windows 11
- 初回起動時のインターネット接続
- 書き込み可能な展開済みフォルダー
- E2FGVI-HQ 用の最新 NVIDIA ドライバー（高速 LaMa／NVENC 処理にも使用）

### 起動

1. Releases ページで v0.1.1 を確認し、
   `FrameMend-Portable-Windows-CUDA-v0.1.1.zip`
   スターターと、その隣の
   `.zip.sha256`
   をダウンロードします。これらのファイル名 だけでは利用可能性を証明しないため、
   使用前にイミュータブルなリリース記録とチェックサムを確認してください。
2. ZIP 全体を展開して、アプリを **`C:\FM`** に置きます。
3. **`C:\FM\run.bat`** をダブルクリックします。
4. 専用ランタイムの準備中は、初回起動ウィンドウを閉じないでください。
5. アプリがブラウザーで開きます。同じキューに 1 本または複数の動画を選択します。

ZIP には短いトップレベルフォルダー `FM` が 1 つだけ入っています。
ZIP 内からアプリを直接実行しないでください。`C:\FM` と、アプリの短く
衝突しないステージング名により、Windows 全体の long-path ポリシーを必要とせず、
既知のサードパーティー製品のパス制限を回避します。新しい自動バッチフォルダーは
`b_YYYYMMDD_HHMMSS_xxxxxx` を使用し、生成される出力／アップロードパスは
ソース動画を改名・変更せずに Windows の 220 UTF-16 単位の上限に収まるよう調整されます。

小容量のスターター ZIP は、数 GiB のランタイムとモデル重みを意図的に含みません。
初回起動時に、検証済みの **CPython 3.13.15** と **pip 26.2.1**、
ハッシュ固定された **PyTorch 2.13.0+cu130** と TorchVision 0.28.0+cu130 の
wheel パッケージ、固定 FFmpeg `n8.1.2-34-g9b6c8969e0` をダウンロードします。
検出器とクリーニングモデルパックは必要時にだけ取得し、正確なサイズと SHA-256 で検証され、
ポータブルフォルダー内に保存されます。NVIDIA VFX も同梱されません。
NVIDIA の別条件への明示的な同意後、後処理を選ぶと、公式 `nvidia-vfx` 0.1.0.1
wheel パッケージ（ダウンロード約 **468 MiB**、`user_data` 内へのインストール約 **793 MiB**）
をダウンロードして検証します。公開軽量 ZIP は NVIDIA の wheel、DLL、モデルを再配布しません。
一度ダウンロードすれば、システム全体へソフトウェアをインストールせずに、
フォルダーを別の場所やドライブへ移動できます。

変更可能なファイルはすべて次の場所に保存されます。

```text
models/       verified model files
user_data/    outputs, caches, logs, temporary files, and Gradio uploads
python/       private Python and CUDA runtime
ffmpeg/       private FFmpeg and ffprobe
```

### ポータブル更新プロンプト

歴史上、RC.12 はアップデーターを初めて搭載したパッケージだったため、RC.11 以前の
インストールは RC.12 を自力で検出できませんでした。その移行では RC.12 の手動
インストールが必要でした。これは歴史的背景であり、現在のインストール手順ではありません。
更新プロンプトの既定値は **No** です。ユーザーが明示的に同意しない限り、
更新 ZIP はダウンロードされず、管理対象のアプリファイルも変更されません。

v0.1.1 が現在の一度きりの手動クリーンインストール境界です。RC.12／RC.13 のチェッカーは、
複数リリースを含む GitHub 応答を正しく列挙できず、更新 ZIP 内にバージョン付き
フォルダーを要求していました。v0.1.1 を `C:\FM` に手動インストールしてください。
v0.1.1 は修正済みのリリースパーサーと、後続の自動更新で使用する恒久的な短いアーカイブルートを引き継ぎます。
実行中のインストールへ上書き展開しないでください。新しいインストールが正常起動するまで
古いフォルダーを残してください。明示的に必要な完了済みユーザー出力や設定だけをコピーし、
モデルパックは再検証または再インストールさせます。古いインストールの `python`、
`ffmpeg`、アップデーター取引、一時／キャッシュファイル、保留中の復旧状態を混在させないでください。

オフライン、タイムアウト、GitHub API 上限、不正な応答、可変リリース、
検証失敗が通常起動を妨げることはありません。FrameMend は限定的なローカル診断を記録し、
インストール済みバージョンを開きます。通常の CLI は更新を促さず、暗黙に導入もしません。

自動適用の対象は `CodaLilitari/framemend-portable` の正確でイミュータブルな
GitHub リリースだけです。選択した ZIP のダイジェストは GitHub のイミュータブルな
アセットメタデータと一致し、`UPDATE_MANIFEST.json` は全管理対象アプリファイルと一致し、
`launcher.dat` はその正確なマニフェストに結び付いていなければなりません。
FrameMend は管理対象ファイルを置換する前にアプリをステージングして検証し、
ロールバックコピーを保持し、アプリを再起動する前にコミットマーカーとして
`launcher.dat` を最後にインストールします。

アップデーターは `user_data/`、`models/`、`python/`、`ffmpeg/` を
所有または削除しません。出力、キャッシュ、ログ、復旧マニフェスト、条件同意マーカー、
ダウンロード済みモデルパック、オプション NVIDIA コンポーネント、専用ランタイムはそのまま残ります。
リリースがイミュータブルかつ内部整合的であると証明できない場合、FrameMend は報告しても
自動適用しません。

同意したアプリ更新後に FrameMend が再起動すると、専用 Python、PyTorch、CUDA より先に
PowerShell のみの契約検査が実行されます。リリースのランタイムスキーマと正確な
依存関係ファイルのダイジェストに加え、固定 Python、pip、PyTorch、TorchVision、
FFmpeg、アプリローカルランタイム識別情報を比較します。一致すれば再利用し、
古ければ新リリースのハッシュ固定依存関係から先に再構築します。その間、最後にコミットされた
`python/` フォルダーは固定 `.fmold` ロールバックフォルダーへ移動します。
FrameMend は直前のランタイム世代を 1 つだけ保持します。固定 6 文字名により、
検証済み Windows パス予算が決定的になります。昇格後、新しいランタイムマーカーの
コミット前に設定が中断された場合、次回起動で検証済み `.fmold` 世代を復元します。
これにより、後続リリースは数 GiB の専用ランタイムを軽量アップデーター ZIP に同梱したり
直接上書きしたりせずに PyTorch を更新できます。ポータブルリリースの依存関係固定が正本です。
独自バージョンは、ポータブル専用ランタイムの変更ではなく、別管理環境のソースインストールで対応します。

### クラッシュ診断

ブートストラップと事前検査後、アプリサーバー起動ごとに
`user_data/logs/runs/<run-id>/` 以下へローカル実行フォルダーを書き込みます。
`console.log`（コンソール出力のミラー）、`gpu.csv`（定期 GPU テレメトリ）、
`faults.log`（Python 障害診断）、`activity.json`（バッチ／モデル／動画フェーズマーカー）
が含まれます。実行中は `status.running.json` が存在し、通常終了時には
`status.completed.json` または `status.failed.json` に置き換わります。

これらのファイルはローカルに留まり、アップロードされません。実行フォルダーは
手動で削除するまで残るため、不要なものは定期的に削除してください。ログには動画ファイル名や
完全なファイルシステムパスが含まれる場合があるため、共有前に確認してください。
強制再起動、ドライバーリセット、システムクラッシュでは `status.running.json` が残ることがあります。
これはアプリが正常終了を記録できなかったことだけを示し、クラッシュ原因だったとは限りません。

### 公開スターターまたは開発者ローカル FullOffline アーカイブの作成

メンテナービルダーは既定で小容量の初回実行スターターを作成します。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

ローカル開発専用として、明示的な FullOffline モードでコアランタイム、
FFmpeg、3 つのコアモデルファイルを事前構築できます。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

ビルダーは `dist/` 以下に ZIP64 アーカイブ、`.sha256` チェックサム、
スキーマ 6 `PORTABLE_BUILD.json`、正確な `UPDATE_MANIFEST.json`
管理対象ファイル一覧、マニフェスト連結済み `launcher.dat` コミットマーカーを生成します。
メンテナーの既存環境を丸ごと梱包せず、明示的なアプリ許可リストをコピーします。
リリースビルドは未コミット変更のあるソースツリーを拒否します。`-AllowDirty` は未圧縮の
`-DEVELOPMENT-LOCAL-ONLY` スターターステージだけを生成し、ZIP、チェックサム、
更新マニフェスト、`launcher.dat` を意図的に生成しません。公開してはいけません。

**FullOffline は開発者ローカルのツールに限られます。** CI とリリーススクリプトは
アップロードしてはいけません。FFmpeg 対応ソースの扱い、ランタイム SBOM、
Microsoft DLL 再配布権、すべてのモデルライセンス項目が解決するまで、
v0.1.1 で意図する公開範囲は軽量スターター ZIP と SHA-256 ファイルだけです。

## クリーニングモード

### LaMa — 高速

LaMa は検出されたウォーターマーク切り抜きを GPU バッチで処理します。
RTX 5070 Ti の自動プロファイルでは FP16 YOLO 検出バッチ 16 と、
安全な FP32 LaMa バッチ 8 を使用します。LaMa は CPU でも動作しますが、
動画処理は大幅に低速になります。

### E2FGVI-HQ — 時間軸品質

E2FGVI-HQ は時間的文脈を利用してフレーム間のちらつきを抑えるため、
順序付きフレームを重複クリップで処理します。RTX 5070 Ti プロファイルの既定値:

- 24 フレームのクリップ、6 フレーム重複
- 近傍半径 5 フレーム、参照フレーム最大 3
- 安定切り抜きマージン 128 ピクセル
- バックエンドのマスク余白 4 ピクセルに、選択した範囲プリセットを追加
- 余白込み切り抜き上限 125 万ピクセル
- BF16 推論と、小規模な FP32 deformable-convolution セクション

上流 E2FGVI-HQ プロジェクトとチェックポイントは **CC BY-NC 4.0** の対象として扱われ、
別途許可を得ない限り非商用利用です。現行 FrameMend アダプテーションには、
比較対象リビジョンでライセンスを公開していない FuseFormer 派生ソースも含まれます。
したがって統合 E2FGVI-HQ コンポーネントは `unverified` であり、
非商用条件への同意に加えて未解決ライセンスへの確認が必要です。確認は許可ではありません。

すべての時間軸モードは、検出されたハードシーンカットとウォーターマーク・トラック境界で
参照ウィンドウを停止します。これにより、無関係なショットや別のウォーターマーク角を
同一の時間軸推論ウィンドウへ渡すことで起きやすい、裂けやゴースト状再構築を避けます。

### ProPainter — オプション高品質

ProPainter は、難しい動きやテクスチャに伝播と Transformer ベースの
動画インペイントを使用します。検証済みオンデマンドパックは約 **0.19 GiB** で、
スターター ZIP には含まれません。インストール前に S-Lab License 1.0 の
非商用条件を確認し、同意してください。

```powershell
.\python\python.exe -m framemend.model_packs install propainter --accept-noncommercial
```

### DiffuEraser — 実験的

DiffuEraser は ProPainter の事前結果に拡散リファインメントを追加します。
単体の検証済みパックは約 **8.86 GiB**、ProPainter 依存関係を含む
オプションダウンロード総量は約 **9.05 GiB** です。ポータブルアダプターは
ネイティブ PyTorch SDPA、制限付きネイティブ解像度切り抜き、ブロック単位の CPU
オフロードを使用し、16 GB GPU でも実行可能な経路を用意しますが、
オフロードのため極めて低速です。

```powershell
.\python\python.exe -m framemend.model_packs install diffueraser --accept-noncommercial
```

**検証状況:** モデルマニフェスト、再開可能ダウンロード、依存関係隔離、
アダプター import、クリップ境界、CPU／オフロード接続は自動テストされています。
Diffusers 0.40.0 で、バックエンドが対応する 256 ピクセル超の最小切り抜きにおいて、
RTX 5070 Ti 上で限定的な合成 CUDA 推論を通過しました。22 フレーム、
264×264、2-step PCM です。モデル読み込みは 24.643 秒、推論は 19.186 秒でした。
マスク外画素は完全に一致しました。PyTorch のピーク割り当て／予約メモリは
**5,716,349,440/5,989,466,112 bytes** で、解体後は両カウンターとも
33,554,432 bytes に戻りました。ドライバー報告の総使用量はプローブ前 5,093 MiB、
終了後 4,969 MiB でした。これは最小要件を満たす合成プローブであり、
実写動画の画質、長さ、安定性を代表する検証ではありません。DiffuEraser は依然として
実験的で極めて低速です。安定した作業には E2FGVI-HQ または ProPainter を使用してください。

### Unblend — 自分の透かしの下の映像を正確に復元

Unblendは透かしの領域を描き直しません。半透明の透かしを差し引き、動画エンコーダーが透かしの縁に加えた変化を修復し、透かし以外の画素は一切変更しません。対応するのは1つのアカウントの透かしだけで、`models/unblend` にその透かしの非公開の測定済みプロファイルが必要です。FrameMendはプロファイルを同梱せず、ダウンロードもしません。プロファイルがない場合、Web UIにこのエンジンは表示されません。

Unblendは最初に透かしのアカウント名を読み取ります。別のアカウントの透かしが入った動画は拒否して変更せず、透かしのない動画は再エンコードせずにそのまま通します。対応するのは30 fpsの1280×704または704×1280の元ファイルで、長さは約15秒までです。検出器もモデルパックも読み込まないため、ライセンスの確認は不要です。マスク範囲の設定は影響しません。

真の映像が分かっている測定（1,184フレーム）では、透かし部分の画素の精度は44.1 dB PSNRで、ProPainterは24.8 dB、DiffuEraserは24.2 dBでした。これは1つのアカウントの透かしに対する結果であり、一般的なベンチマークではありません。

## マスク範囲と時間軸安定化

Web UI には全クリーニングエンジン共通の **Mask coverage** 選択があります。

- **Conservative** は追加のプリセット余白なしで検証済み検出を安定化します。
  ソース画像を最も多く保持しますが、薄いウォーターマーク端が残ることがあります。
- **Standard** は既定かつ推奨設定です。堅牢なシーン内ボックス平滑化を適用し、
  サポートされた短い検出ギャップだけを復旧し、解像度に応じた控えめな余白を加えます。
- **Wider** は長めの時間窓を使い、やや長いサポート済みギャップをつなぎ、
  消えにくいユーザー名や半透明の縁に対してマスクをさらに広げます。
  クリーナーに実画像領域をより多く再構築させます。

すべてのプリセットは、単発検出がショット全体のトラックを生成することを防ぎ、
ハードシーンカットとウォーターマーク位置ジャンプで停止し、
長い未対応ギャップを埋めません。Wider は YOLO の検出再現率を改善するものではなく、
限定的な時間軸復旧と保持検出周囲のマスク拡張を変更します。

## オプションの NVIDIA クリーニングとアップスケール（RC.9）

RC.9 は NVIDIA Denoise、Deblur、アップスケールを独立したコントロールに分離しました。
この PyTorch／Gradio ポータブルアプリ内で動作し、**ComfyUI は不要です**。
すべての NVIDIA ステージには、64 ビット Windows、同梱 CPython 3.13.15 ランタイム、
動作する CUDA 対応 NVIDIA GeForce RTX GPU、互換性のある最新 NVIDIA ドライバーが必要です。
Studio と Game Ready のどちらのドライバーも動作し得ます。長時間のクリエイター用途には
Studio を保守的に推奨しますが、ドライバーブランチだけで安定性を保証するものではありません。

- **Denoise:** 既定は Off。有効にすると Low（既定）、Medium、High、Ultra を個別選択
- **Deblur:** 独立して既定は Off。Low（既定）、Medium、High、Ultra を個別選択
- 2 つのクリーニングエフェクトは同時に有効化可能。UI はテクスチャ損失、ハロー、
  リンギング、過剰処理に関する高度な警告を表示
- **Upscale:** 既定は Off
- **Target:** 既定は UHD。縦横比を保持する FHD、QHD、UHD、1.5x／2x／3x／4x。
  対象を満たすためにソースを変形または縮小しません
- **Upscale model:** 既定は **Standard High**。Standard Ultra、
  Clean-source High、Clean-source Ultra も選択可能。Standard は一般的な圧縮動画向け、
  clean-source モードは既にクリーンな高ビットレート入力向け
- **Codec:** 既定は Auto。出力の縦横がともに 4096 ピクセル以下なら H.264、
  いずれかが 4096 を超えれば HEVC を自動選択。範囲外の明示 H.264 は案内付きで拒否し、
  いずれかの寸法が 8192 を超える場合も拒否

クリーニングまたはアップスケールを選ぶと NVIDIA 条件コントロールが表示されます。
初回利用時には
[NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/)、
[AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/)、
[Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)
への明示的な同意が必要です。その後、固定された公式
[`nvidia-vfx` 0.1.0.1](https://pypi.org/project/nvidia-vfx/) wheel を
ダウンロードして検証します。約 468 MiB のダウンロードは `user_data` 以下で
約 793 MiB に展開されます。公開軽量 ZIP は NVIDIA の wheel、DLL、モデルを再配布しません。

処理の選択と出力名:

| 処理 | 出力 |
| --- | --- |
| ウォーターマーク除去のみ | `*_clean` |
| 直接 Denoise／Deblur | `*_dn` / `*_db` |
| 直接 Denoise + Deblur | `*_dn_db` |
| 直接アップスケール | `*_up` |
| 直接クリーニング + アップスケール | `*_dn_up` / `*_db_up` |
| 直接 Denoise + Deblur + upscale | `*_dn_db_up` |
| ウォーターマーク + クリーニング | `*_clean_dn` / `*_clean_db` |
| ウォーターマーク + Denoise + Deblur | `*_clean_dn_db` |
| ウォーターマーク + アップスケール | `*_clean_up` |
| ウォーターマーク + 1 つのクリーニング + アップスケール | `*_clean_dn_up` / `*_clean_db_up` |
| ウォーターマーク + 両クリーニング + アップスケール | `*_clean_dn_db_up` |

短いサフィックストークンは `_clean`（ウォーターマーク除去）、
`_dn`（Denoise）、`_db`（Deblur）、`_up`（Upscale）で、
常に処理順に並びます。既存の復旧マニフェストは、記録済みの従来ファイル名をそのまま使用します。

ウォーターマーク除去を無効にし、Denoise のみ、Deblur のみ、両クリーニング、
アップスケールのみ、または対応するクリーニング＋アップスケールのチェーンを実行できます。
ウォーターマーク除去、両クリーニングエフェクト、アップスケールのすべてが無効なバッチだけを拒否します。
元ファイルは変更されません。

ウォーターマーク除去が有効な場合、すべての動画を順次クリーニングします。
既定では、各ネイティブ `*_clean` マスターを先に公開します。
**Keep watermark-removed master** をオフにすると、NVIDIA 派生物の検証後に
生成した `_clean` が変更されていないことを確認する新たな強い検証も成功した場合だけ、
その生成ファイルを省略できます。ユーザーが置換または編集したファイルは削除しません。
検出器とクリーナーを完全に解放してから、
隔離された NVIDIA ワーカーを 1 つ起動します。各フレームは厳密に次の順で処理されます。

```text
decode → optional Denoise → optional Deblur → optional Upscale → one download/final encode
```

Denoise → Deblur → Upscale は FrameMend の工学的推論です。NVIDIA は Denoise と
Deblur を同一解像度操作とし、Deblur が super resolution 前に有用だと説明していますが、
2 つのクリーニングエフェクトの順序を指定していません。ノイズの多い素材を Deblur すると
アーティファクトを増幅し得るため、2 段クリーニングの結果を注意深く確認してください。

クリーニングはアップスケールより先ですが、アップスケールが続く場合は NVIDIA クリーニングのみの
中間ファイルを保存しません。ネイティブ `*_clean` マスターは既定で保持されます。
保持オプションをオフにした場合も、NVIDIA 派生物の検証と、生成した `*_clean` が変更されて
いないことを確認する新たな強い検証の両方が成功した後にのみ、その生成ファイルを削除します。
ユーザーが置換または編集したファイルは削除しません。失敗、キャンセル、または NVIDIA の
致命的なセットアップ失敗時には、検証済みクリーン出力を保持したフォールバックとして明示し、
復旧可能なままにします。ウォーターマーク除去のみのジョブは
必ず唯一の出力を保持します。ウォーターマーク除去が無効なら、ワーカーは元ソースを直接受け取ります。

H.264 出力は事前検査成功時に NVENC を使用します。HEVC は対応する HEVC NVENC
エンコーダーと、MP4 互換性のための `hvc1` タグを使用します。
NVENC 事前検査に失敗した場合、コンソールとログに対応する x264 または x265
ソフトウェアフォールバックを明示します。コンテナが MKV でも NVIDIA 派生物は
**非可逆**です。出力コンテナが許す範囲で、互換オーディオ、メタデータ、
チャプター、補助ストリームを保持します。

Video Super Resolution はもっともらしい細部を再構築する場合がありますが、
ソースに存在しなかった情報を復元できません。NVIDIA Python API はフレームごとに適用されるため、
この統合は時間軸認識を主張しません。オリジナルと、ウォーターマーク除去を行う場合は
ネイティブ `*_clean` マスターを保存・編集用ソースとして保管してください。
顔、文字、細線、高速移動、過度の平滑化、リンギングを確認してください。
アップスケールは表示品質を改善するもので、ウォーターマーク除去精度を上げるものではありません。

初期 NVIDIA 経路は、固定フレームレート、回転なし、正方ピクセル、SDR 8-bit 入力に対応します。
HDR／10-bit、可変フレームレート、回転、アナモルフィックのソースは、黙って変換・変形せずに
スキップします。受理した入力では、RGB pipe が FFmpeg の暗黙既定値ではなく、
ソースに応じた明示的な色範囲と変換行列を使用します。基盤 API とフィルター制約は NVIDIA の
[Python API](https://docs.nvidia.com/maxine/vfx-python/latest/api.html) と
[Video Super Resolution documentation](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
を参照してください。

以前の 2 エフェクトのクリーニング＋アップスケール実装は、2026-08-03 に RTX 5070 Ti 上で
限定的な rc.8 ゲートを通過しました。RC.9 の新しい 3 エフェクト
Denoise → Deblur → Upscale チェーンも同日、同じ GPU で
[限定 RTX 5070 Ti マトリクス](docs/validation/rc9-rtx-5070-ti.md)
を別途通過しました。3 回連続の全チェーン、クリーニングのみ、4096 超の HEVC、
キャンセルと復旧、オーディオ／フレーム周期検査、ワーカー終了、VRAM 復帰が、
OOM やドライバーリセットなしで完了しました。合成素材の目視では full chain 後に
エッジ平滑化と軽度のハロー／リンギングが確認されたため、統合経路は一般的な品質推奨ではなく、
ソース依存の高度なオプションです。

## 出力品質とソース保持

Web UI の既定は **High quality — recommended** です。CUDA システムでは
NVENC P7、CQ16、フル解像度 multipass 解析を使用し、ソースビットレート由来の上限を設けません。
H.264 なので非可逆ですが、ウォーターマーク除去エンコード中にリサイズやアップスケールは行いません。
オプション NVIDIA クリーニング／アップスケールは独自の最終エンコードを 1 回だけ行います。
balanced ウォーターマーク除去プロファイルは、小さく高速な P6/CQ18 動作を維持します。

**Lossless master** はクリーニング済み BGR フレームを FFV1 level 3 の MKV として保存します。
追加の非可逆映像世代は発生しませんが、ファイルは非常に大きくなり、
標準 Windows／ブラウザー再生対応は限定的です。VLC、mpv、FFmpeg、
または FFV1 対応エディターを推奨します。

デコードした全フレームで検出器がウォーターマークを見つけなければ、通常出力は
再デコード／再エンコードせず、同じコンテナの `_clean` 名へビット単位でコピーされます。
lossless-master MKV を選択した場合、元ストリームを再エンコードせず MKV へ可逆リマックスします。
編集された動画では互換ソースオーディオを再エンコードせずストリームコピーし、
出力コンテナが元オーディオコーデックを受け入れられない場合だけ AAC 変換します。

## 動画のバッチ処理

**Browse and add videos** で Windows の複数ファイル選択を開きます。
Ctrl または Shift で複数選択し、再度ボタンを押して別の選択を追加するか、
複数の MP4、MOV、AVI、MKV をリストへドラッグします。
バッチをクリーニングするには **Remove watermarks** を有効のままにし、
直接 NVIDIA クリーニング、アップスケール、または両方だけを行う場合は無効にします。
その後、**Process selected videos** を 1 回押します。

恒久出力フォルダーは Web UI に表示されます。ポータブルバッチの保存先:

```text
<portable-folder>\user_data\gradio_outputs\
b_YYYYMMDD_HHMMSS_xxxxxx\
```

ソース実行 Web UI の既定は
`<repository>\gradio_outputs\b_YYYYMMDD_HHMMSS_xxxxxx\` です。
`FRAMEMEND_DATA_DIR` を設定した場合は、その下の同じパスを使います。
対応 CLI の既定は `user_data\cli_outputs\b_<timestamp>_<id>\` です。
`--output-dir` はバッチディレクトリを選び、`--output` は解決済み入力を
厳密に 1 つだけ要求します。

除去を有効にすると、クリーニング段階で検出器と選択クリーナーをロードしたまま、
GPU メモリを安定させるため動画を順次処理します。直接 NVIDIA モードではどちらもロードせず、
元入力を隔離 NVIDIA ワーカーへ渡します。ワーカーは選択エフェクトをキューごとに一度だけロードし、
完了後に終了します。

動画が完了するとすぐに completed-files リストへ表示され、表示中の出力フォルダーに残ります。
通常のクリーン出力は `name_clean.mp4`、`name_clean.mov` のようにソースコンテナ拡張子を維持し、
lossless master は `name_clean.mkv` を使用します。数値サフィックスは衝突時だけ追加されます。
Web UI は統合結果 ZIP を待たず、作成もしません。

ウォーターマーク除去と NVIDIA ステージのいずれかを有効にすると、
アプリはネイティブクリーン出力を作成し、除去モデルをアンロードしてから、
成功した全項目を 1 つの NVIDIA フェーズで処理します。マスターは既定で保持されます。
保持チェックボックスをオフにすると、生成した `_clean` が変更されていないことを
新たな強い検証でも確認した場合だけ、検証済み NVIDIA 派生物だけを残します。
正確なサフィックスは上の表に従い、NVIDIA クリーニングのみの中間は保存しません。

ウォーターマーク除去を無効にすると、元入力が選択 NVIDIA ステージへ直接渡されます。
`name_clean.*` 中間はなく、すべてのオリジナルが変更されずに残ります。

GPU キューの後ろで待たずキャンセルを要求するには **Stop current batch** を使用します。
NVIDIA 処理中は監督プロセスがその信号を確認し、ワーカーのプロセスツリーを安全に終了します。
完了済み出力、ネイティブクリーンマスター、元入力はすべて残ります。
クリーナーまたは検証済みダウンロードが実行中なら、次の安全地点で協調的に停止します。

### 中断バッチ復旧

共有 Web UI／CLI パイプラインは、セットアップ後および各項目／ステージの検証後に、
スキーマ 3 `batch_state.json` をアトミックに書き込みます。正確な設定、
ソースフィンガープリント、予定出力、完了検証、失敗、キャンセル、保留作業を記録します。
後の起動で復旧可能なマニフェストが存在する場合だけ、ローカライズされた
**Recover interrupted batch** パネルを表示します。

復旧は常に手動です。**Resume** は保存済みの正確な設定を復元し、既存出力を再検証し、
有効な完了ファイルを保持して、保留中または中断作業だけを再試行します。
**Dismiss** はソース、出力、ログ、マニフェストを削除せず、バッチを abandoned と記録します。
後続項目が失敗しても、先に検証済みの結果は削除しません。新規マニフェストは全ソースの
強い SHA-256 識別子を保存します。タイムスタンプだけの書き換えは、内容がその識別子と
一致する場合だけ受理します。RC.11 の旧 Web 互換経路は、設定済み Gradio
content-addressed upload cache に限定され、その seed digest を検証します。
任意パス、およびパス、サイズ、内容の変更は拒否されたままです。復旧可能な
スキーマ 1／2 マニフェストは読み込み可能で、次回書き込み時にスキーマ 3 へアトミック更新します。
CLI ユーザーは `framemend recover` を実行します。

復旧中は Resume、Dismiss、選択欄を無効にし、サーバー側の単一実行（single-flight）ロックが重複を拒否します。
検証と限定的失敗の詳細を状態欄に表示します。現在の試行で新たに完了したファイルだけを
Web UI に公開し、過去の検証済み出力は再ハッシュせず表示済みフォルダーに残します。

既定／Web バッチフォルダーはメディアの隣に `batch_state.json` を置きます。
再利用される CLI `--output-dir` または `--output` の保存先では、
衝突しない復旧記録を `.fm-b\<batch-id>.json` に置きます。
`framemend recover --root <output-folder>` で一覧表示できます。
従来の `processed_*\batch_state.json` と
`.framemend-batches\<batch-id>\batch_state.json` もその場で読み込み可能で、
復旧は検証済み出力を改名しません。

## 対応コマンドラインと Python パイプライン

ポータブル利用者は **`framemend-cli.bat`** を実行します。
ソースまたはインストール済みパッケージの利用者は `framemend` または
`python -m framemend` を実行します。対応コマンド:

- `framemend process`
- `framemend recover`
- `framemend doctor`
- `framemend models status|install`
- `framemend licenses [--json]`
- `framemend web [--open-browser]`

`process` は複数のファイルまたはディレクトリを受け入れます。
`--recursive` がなければディレクトリを再帰検索しません。
ウォーターマーク除去、片方または両方のクリーニングエフェクト、アップスケール、
対応する全チェーンをサポートします。CLI はコンポーネント条件へ暗黙同意しません。
フラグ、出力規則、例、復旧、終了コードは
[完全 CLI リファレンス](docs/cli-reference.md) を参照してください。

Web UI、CLI、対応 Python バッチ API は `framemend.pipeline` のアダプターです。
RC.9 は名前空間を完全に切り替えており、`sorawm` の import shim、
`SoraWM` の alias、`SORAWM_*` 環境変数の fallback はありません。
既存の復旧可能バッチデータはデータ保持のために移行されるのであり、
API 互換性のためではありません。[開発者ガイド](docs/developer-guide.md) を参照してください。

## Web UI の言語

ローカルページ上部の選択欄で選べる言語:

- English (`en`、既定)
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

アプリ内で選択できるロケールはこの 14 言語です。英語が既定です。
中国語の簡体字／繁体字を含め、各言語はブラウザーや OS のロケールから推測せず、
ユーザーが明示的に選択します。

OpenAI の [Sora 2 公開ページ](https://openai.com/index/sora-2/) は、
米国／カナダでの初期展開を説明していますが、国別の人気統計は公開していません。
[過去の Android 版公開を扱った独立報道](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/)
では、対象として米国、カナダ、日本、韓国、台湾、タイ、ベトナムを挙げています。
これは現在のサービス提供状況を示すものではありません。
追加した 7 つの対象言語は、OpenAI 自身が Sora 2 の情報を
[日本語](https://openai.com/ja-JP/index/sora-2/)、
[韓国語](https://openai.com/ko-KR/index/sora-2/)、
[ラテンアメリカ向けスペイン語](https://openai.com/es-419/index/sora-2/)、
[ブラジル向けポルトガル語](https://openai.com/pt-BR/index/sora-2/)、
[フランス語](https://openai.com/fr-FR/index/sora-2/)、
[タイ語](https://openai.com/th-TH/index/sora-2/)、
[ベトナム語](https://openai.com/vi-VN/index/sora-2/)で公開していたことを理由に
選びました。これらのローカライズは、人気、利用可能性、承認、国別展開の証拠ではありません。
この言語構成は、提供開始地域とより広い読者への対応を目的とし、
検証済みの人気順位を示すものではありません。
これらの OpenAI ローカライズページには現在、元の Sora 体験が 2026 年 4 月 26 日に
終了したと記載されており、現在の製品提供状況を示すものではありません。

Choctaw ローカライズは、文書化された対応語がある場合は現代 Choctaw Nation
正書法を使用し、標準化されたソフトウェア用語を確認できない場合は明瞭な英語技術用語を残しています。
コミュニティによる確認を歓迎します。

## ソースからのインストール

Windows ユーザーには上記ポータブルランチャーを推奨します。
開発者は代わりに [uv](https://docs.astral.sh/uv/) でソースからインストールできます。

```bash
uv sync
```

再現可能なソース基準は CPython 3.13.15 です。対応 Windows／Linux x86-64
システムでは PyTorch 2.13.0 と CUDA 13.0 を選択します。
手動ソース環境では FFmpeg をインストールするか `ffmpeg/` に配置してください。

ブラウザーを開かず、対応 Web コマンドを実行:

```bash
python -m framemend web
```

必要な場合だけ `--open-browser` を追加してください。
ポータブル `run.bat` はブラウザー指向ランチャーのままです。

対応 Python バッチ利用例:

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

## 高度なオーバーライド

ポータブル既定値は RTX 5070 Ti 向けです。オプション環境変数:

- `FRAMEMEND_DETECTION_BATCH_SIZE`
- `FRAMEMEND_INPAINT_BATCH_SIZE`
- `FRAMEMEND_UNBLEND_BATCH_SIZE`
- `FRAMEMEND_USE_NVENC=0` — software x264 を強制
- `FRAMEMEND_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
- `FRAMEMEND_MASK_COVERAGE=conservative|standard|wider`
- `FRAMEMEND_NVENC_PRESET`、`FRAMEMEND_NVENC_CQ`、`FRAMEMEND_NVENC_MULTIPASS`
- `FRAMEMEND_GRADIO_PORT` — 固定ローカルポートを要求
- `FRAMEMEND_E2FGVI_CLIP_LENGTH`
- `FRAMEMEND_E2FGVI_OVERLAP`
- `FRAMEMEND_E2FGVI_NEIGHBOR_STRIDE`
- `FRAMEMEND_E2FGVI_MAX_REFS`
- `FRAMEMEND_E2FGVI_ROI_MARGIN`
- `FRAMEMEND_E2FGVI_MASK_PADDING`
- `FRAMEMEND_E2FGVI_MAX_ROI_PIXELS`
- `FRAMEMEND_E2FGVI_BF16`
- `FRAMEMEND_E2FGVI_COMPILE`

## データセット

原作者はラベル付き検出器データセットを
[Hugging Face](https://huggingface.co/datasets/LLinked/sora-watermark-dataset)
で公開しています。

## ライセンスと通知

> **技術的コンプライアンス監査であり、法的助言ではありません。**
> 未解決項目は未解決のままです。FrameMend Portable v0.1.1 は
> 完全にライセンス確認済みとは表明しません。条件への同意や警告の確認は許可を付与せず、
> 予定する利用・再配布に対する権利確認の代わりにはなりません。

FrameMend Portable は linkedlist771 による SoraWatermarkCleaner の
Apache-2.0 フォークです。ルート [LICENSE](LICENSE) を保持しています。
FrameMend Portable は独立しており、linkedlist771、OpenAI、NVIDIA のいずれとも
提携せず、承認されていません。オプション／ランタイムコンポーネントは、
それぞれのライセンスと未解決状態を保持します。

- Ultralytics は完全な AGPL テキストとソース場所を含め、
  暫定的に AGPL-3.0 で配布されます。検出器重みの権利は未解決であり、
  AGPL 配布姿勢で解決するものではありません。
- 上流 E2FGVI-HQ プロジェクト／チェックポイントと ProPainter には非商用条件があります。
  FrameMend の E2FGVI アダプテーションには、比較対象リビジョンでライセンスを公開していない
  FuseFormer 派生ソースが含まれます。変更済み vendored ProPainter／RAFT と
  DiffuEraser のソース対応付けも完全には固定されていません。これらは
  `unverified` のままです。Stable Diffusion コンポーネントには独自 OpenRAIL 条件があり、
  NVIDIA VFX には別の NVIDIA 条件が必要です。
- LaMa／Big-LaMa と SpyNet／OpenMMLab のコードと重みの来歴は別々に記録します。
  コードライセンスがモデル重みのライセンスになるとは限りません。
  重みの権利を独立に確認できない項目は `unverified` のままです。
- 固定 PCM 重みリポジトリはライセンスを宣言していません。
  状態は未解決であり、Apache-2.0 ではありません。
- ポータブル FFmpeg ビルドは GPL です。FullOffline は開発者ローカルツールであり、
  公開リリースアセットではありません。

利用、再配布、商用展開の前に、
[LICENSE_SCOPE.md](LICENSE_SCOPE.md) のソースライセンス境界、
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)、
機械可読 [THIRD_PARTY_COMPONENTS.json](THIRD_PARTY_COMPONENTS.json)、
[v0.1.0 技術ライセンス監査](docs/license-audit/windows-cuda-v0.1.0.md)
を確認してください。

## 引用

原プロジェクトの引用を保持してください。

```bibtex
@misc{sorawatermarkcleaner2025,
  author = {linkedlist771},
  title = {SoraWatermarkCleaner},
  year = {2025},
  url = {https://github.com/linkedlist771/SoraWatermarkCleaner}
}
```

## 謝辞

- 元の SoraWatermarkCleaner プロジェクトと検出器を作成した **linkedlist771**
- **Andrei Pemberton**
  ([@andreipemberton](https://github.com/andreipemberton)) と **Coda Lilitari**
  （AI コーディング協力者）—
  このフォークの Windows ポータブルランタイム、CUDA／RTX 50 シリーズ最適化、
  ストリーミングバッチキュー、14 の選択可能な Web UI ロケール、
  4 エンジン統合、シーン／トラック時間軸安全性、検証済みオプションモデルパック、
  順次 NVIDIA VFX クリーニング／アップスケール、中断バッチ復旧、ソース保持出力プロファイル、
  NVENC 経路、信頼性向上
- LaMa 統合の基盤となる集中ランタイム経路を提供した
  [IOPaint](https://github.com/Sanster/IOPaint)
- 時間軸インペイントアーキテクチャを提供した
  [E2FGVI](https://github.com/MCG-NKU/E2FGVI)
- オプションの動画インペイントアーキテクチャを提供した
  [ProPainter](https://github.com/sczhou/ProPainter) と
  [DiffuEraser](https://github.com/lixiaowen-xw/DiffuEraser)
- 別途ライセンスされるオプション Video Super Resolution ランタイムを提供した
  [NVIDIA Video Effects](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)。
  本プロジェクトは NVIDIA から承認されておらず、提携もしていません
- 物体検出を提供した [Ultralytics YOLO](https://github.com/ultralytics/ultralytics)
