# VoxLoom Studio 0.2.3（日本語）

オープンソースの歌唱音声合成ワークステーションです。Synthesizer V / VOCALOID の
フル機能セットを目指しています。0.2.3 では SV 風のダークで角ばった UI、マルチトラック
エディタ、`.vlp` プロジェクト形式、Voxell 声元ビルド、MIDI / オーディオ入出力、
`.svp` / `.vpr` の近似読み取りとリファレンス書き出し、チェック式 SUPERPACK
インストーラ、複数セグメント録音 MIDI ツールチェーン、**クロスプラットフォーム対応
（Windows / macOS）**、透明度調整可能なキャラクター背景画像、AI エンジン、
StudioBridge VST3 ブリッジプラグインを提供します。

完全なチュートリアルは `VoxLoom_0.2.3_完全チュートリアル.md` / `.docx` を参照してください。

## 0.2.3 の変更

- **macOS 対応**：メインアプリ、声元インストーラ、SUPERPACK インストーラ、VST3
  プラグインがすべて macOS 向けにビルド可能。現在の CI 成果物は **x86_64**
  （Intel Mac ではネイティブ、Apple Silicon では Rosetta 2 経由で動作）。
  インストール先は Apple の規約に従います（`~/Library/Application Support/VoxLoom`、
  `~/Library/Audio/Plug-Ins/VST3`）。
- **クロスプラットフォーム層** `core/platform_compat.py`：パス、フォント、
  ファイル/フォルダを開く処理、オーディオバックエンド名を統一。Windows は
  Microsoft YaHei、macOS は PingFang SC。macOS では Windows レジストリに書かず、
  声元は `registry.json` で登録。設定の音声タブはプラットフォームに応じた項目
  （Windows Audio / CoreAudio / PulseAudio）を提示します。
- **クロスプラットフォーム再生** `core/audio_playback.py`：macOS で「再生しても
  無音」という重大な不具合を修正。Windows は `winsound`、macOS は標準の `afplay`、
  Linux は `paplay / aplay / ffplay` を順に試します。試聴音、再生、一時停止、停止は
  すべてこの層を経由します。
- **アイコン**：macOS は `.icns` のみ対応。`assets/app.icns` を追加
  （`assets/make_icns.py` が `app.png` から生成）。
- **StudioBridge VST3**：ソケットをクロスプラットフォーム化（Windows Winsock /
  macOS BSD socket）。`moduleinfo.json` はビルドスクリプトが確定的に再生成します。
- **macOS インストーラ** `installer/mac_installer.py`：アプリを `/Applications`
  （権限が無ければ `~/Applications`）へ、声元を
  `~/Library/Application Support/VoxLoom/Voicebanks` へ、VST3 を
  `~/Library/Audio/Plug-Ins/VST3` へ配置します。
- **GitHub Actions** `build-macos.yml`：GitHub ホストの arm64 macOS ランナーは現在
  不安定（キュー後にキャンセル）なため、`macos-15-intel` ランナーで x86_64 パッケージを
  ビルドし、Release に自動添付します。VST3 プラグインは arm64+x86_64 のユニバーサル
  バイナリとしてビルドされます。

> 範囲について：SV / VOCALOID の独自エンジン、AI 声元コンパイル、`.svp` / `.vpr` の
> バイナリレベル互換は、オープンソースプロジェクトが提供できるものではありません。
> VoxLoom は同等のワークフローと拡張可能なインターフェースを実装しており、互換性を
> 主張するものではありません。有料・キャラクター声元のサンプルは、無断でダウンロード、
> 変換、配布しないでください。

## クイックスタート

### インストーラ

`VoxLoomSETUP_SUPERPACK_Ver0.2.3.exe` を実行します。インストーラは GUI のみです（cmd の黒い
ウィンドウは出ません）。

- **VoxLoom Studio をインストール**（必須）
- **同梱声元をインストール**（任意、既定でオン）

インストール先はカスタマイズ可能で、既定は `C:\Program Files\VoxLoom` です。
`VoxLoom` という名前のデスクトップ / スタートメニューのショートカットを作成し、
HKCU レジストリに書き込みます。

### ソースから実行

```bat
python -m pip install -r requirements.txt
python main.py
```

自己診断：`python main.py --selftest`

## 声元を作る（Voxell）

1. 録音 MIDI を生成：`python tools/make_recording.py --name "VoiceName"`
2. 使用権のあるシンセサイザーで 1 本の長い WAV にレンダリングします。
3. Voxell でスライス：WAV と sidecar を選び、波形を合わせ、`.vlsound` をビルドします。
4. インストール：`Install_Voicebank.exe`、または `.vlsound` を `installer/payload/`
   に入れて `python build.py` で再ビルドします。

商用キャラクター声元（初音ミク、重音テト、洛天依など）は著作権で保護されています。
本リポジトリにはそのようなサンプルは含まれていません。ソース音声の使用権を必ず確認してください。

## 入出力

| 形式 | 読み込み | 書き出し |
| --- | --- | --- |
| `.mid` / `.midi` | 歌詞（音素）、ピッチ、タイミング、テンポ | 歌詞付き標準 MIDI |
| `.svp` | 音符、歌詞、ピッチ、グループ（近似） | `Save as SVProject...`（リファレンス JSON） |
| `.vpr` / `.vprx` | 音符、歌詞、ピッチ（近似） | `Save as VOCALOIDProject...`（ZIP+JSON） |
| オーディオ | WAV / FLAC / OGG / MP3 をクリップとして | WAV ミックス |
| `.vlp` / `.vl1` | 直接開く | `.vlp` |

## StudioBridge VST3

`StudioBridge/` に JUCE 製 VST3 ソースがあります。DAW の MIDI 音符とノブを
`127.0.0.1:17321` 経由で VoxLoom にブリッジします。SUPERPACK から任意で
`VoxLoom/VST3/` にインストールされます。プラグインとドキュメントは英語のみです。

## バージョン履歴

- **0.2.1** - チュートリアルリンク修正、「声元を選択」プレースホルダ、タスクバー名
  `VoxLoom`、システムトレイ、システム言語自動検出、英語紹介文。
- **0.1.6** - AI 声元エンジンインターフェース、ローカル MCP 制御、全子音プライマー、
  ツールボタンをピアノロール左上へ、バージョン情報にソース ZIP。
- **0.1.5** - MIDI エンコーディング自動検出、ピッチグライド、子音保持スライス、
  日本語 UI、横方向ゲインスライダー。
- **0.1.4** - トップバーにテンポ / 拍子 / 調号、長音の修正、中国語歌詞、クリックシーク、
  スクロールバー、保存確認。
- **0.1.3** - ダーク角ばりテーマ、Lucide アイコン、無音 / フリーズ修正、ミキサー連動、
  M/S 修正、キャラクター背景画像、バージョン情報ページ。
- **0.1.2** - UI 改修、StudioBridge VST、ドキュメント、AI エンジン入口。
- **0.1.0** - 初回リリース：`.vlp` プロジェクト、メニュー、ミキサー、ピアノロール、Voxell。

## ライセンス

MIT。使用権のあるサンプルのみを使用してください。

著作権 © 2026 mzhzyx
- QQ: 2807043960
- メール: zyx7263@qq.com
- GitHub: https://github.com/mzhzyx
