# 🚀 DiskCleanupAuto v1.7.0 - Windows ディスククリーンアップ自動化ビルダー

**🌐 言語 (Language)**: [🇰🇷 한국어](./README.md) | [🇺🇸 English](./README_EN.md) | **🇯🇵 日本語**

> **公式 GitHub リポジトリ**: [AhBiYout-all/windows-disk-cleanup-builder](https://github.com/AhBiYout-all/windows-disk-cleanup-builder)  
> **開発者**: AhBiYout · **所属**: [(주)청운정보시스템](http://cisnet.co.kr) (`cisnet.co.kr`)  
> **公式ブログ**: [AhBiYoutVibe](https://ahbiyoutvibe.blogspot.com/) · **ライセンス**: [MIT License](./LICENSE)

---

## 📌 概要
**DiskCleanupAuto (`v1.7.0`)** は、Windows 10 / 11 および Windows Server 環境で動作する高速・安全な無人ディスククリーンアップ自動化ツールおよび専用ビルドパッケージです。  
Win32 カーネル同期 `cleanmgr.exe`（`VolumeCaches` `StateFlags0064`）、**Windows 11 ストレージセンサー ＆ DISM `/StartComponentCleanup`**、**マルチドライブ事前容量プレビュー ＆ ごみ箱一括空化**、**検出ファイル一覧確認付きの `Windows.old` 安全セーフガード**を備え、**ポータブル（設定ファイル不要の安全自動実行）**と**インストール版（環境設定＋統合タスクスケジューラ）**のデュアルモードに対応しています。

---

## ✨ 主な機能 (`v1.7.0`)
- **🔀 ポータブル安全自動モード vs インストール版設定モードのデュアル動作**:
  - **ポータブルモード**: 設定ファイルを書き込まない Zero-Footprint 構成で、安全性が確認された基本プリセット（VolumeCaches・全ドライブごみ箱・DISM コンポーネント整理・ストレージセンサー・`Windows.old` Safe-Guard スキップ）を自動実行します。
  - **インストール版モード**: `installed.marker` を自動検出し、保存済み `%ProgramData%\DiskCleanupAuto\config.json` の設定で即時または指定遅延時間（`即時`・`10秒`・`30秒`・`1分`）後に自動実行しながら、韓/英/日完全ローカライズ済みの 3タブ `⚙ 環境設定`（単体 `--settings` 言語切替対応）から**整理項目 15種・対象ドライブ・開始タイミング・Windows タスクスケジューラ（毎日/毎週/毎月）**を一元管理できます。
- **🧼 Windows 11 ストレージセンサー ＆ DISM `/StartComponentCleanup` 強化**:
  - System32 `Dism.exe /Online /Cleanup-Image /StartComponentCleanup /Quiet` による WinSxS コンポーネント整理に加え、Windows 11 ストレージセンサー（`SilentCleanup`）や配信の最適化・一時キャッシュを整理します。
- **💽 マルチドライブ対応 ＆ クリーンアップ前・見込み容量プレビュー**:
  - `DRIVE_FIXED` 全固定ドライブ（`C:`, `D:` 等）を列挙し、ドライブ別ごみ箱（`SHQueryRecycleBinW`）・キャッシュ・`Windows.old` の解放見込み容量（GB）を事前表示した上で選択ドライブを一括クリーンアップします。
- **🔍 `Windows.old` 検出ファイル一覧表示 ＋ 安全スキップ維持**:
  - 韓/英/日ユーザーフォルダ内に個人ファイルが検出された場合、自動スキップを厳守しつつ「🔍 検出ファイル一覧を見る」モーダルで最大 15 件のファイルパスサンプルを確認できます。
- **🌐 多言語スケジューラ・アンインストール連動削除・CI 自動テスト・`SHA256SUMS.txt`**:
  - 韓/英/日自動判別の `register_scheduler.bat`（`/LANG:`, `/DELETE`）、アンインストール時の予約タスク自動削除（`DelSchTask`）、CI `unittest` 検証、およびリリース成果物の `SHA256SUMS.txt` チェックサム生成に対応しています。
- **🔄 ユーザー確認後のセルフアップデート（`SHA256SUMS.txt` 整合性検証付き）＆ 実行制御**:
  - GitHub Releases の新バージョン検知時、ダイアログでユーザーが **`⚡ 確認して自動更新`** をクリックした場合のみ公式 HTTPS ドメインからダウンロードを開始し、`SHA256SUMS.txt` 検証後にインストール版（サイレント Setup 更新）またはポータブル版（EXE 自動置換・再起動）のセルフアップデートを実行します（進捗表示・キャンセル対応）。
  - メイン画面の **`⏸ 一時停止` / `▶ 再開` / `⏹ 停止`** ボタンにより、クリーンアップ処理や自動終了カウントダウンをリアルタイムに一時停止・中断できます。

---

## 📂 コアファイル構成 (Core Manifest)

| ファイルパス | カテゴリ | 説明 |
| :--- | :--- | :--- |
| `README.md` / `README_EN.md` / `README_JA.md` | ドキュメント | GitHub ルート多言語 README（韓国語・英語・日本語） |
| `disk_cleanup_gui.py` | ソースコード | Tkinter GUI（デュアルモード・設定・事前スキャン・韓/英/日）＆ Win32/DISM/ストレージセンサーエンジン |
| `build_exe.py` | ビルダー | PyInstaller・Inno Setup ＆ `SHA256SUMS.txt` 生成 Python 自動ビルドスクリプト |
| `build_exe.bat` | ビルダー | Windows ワンクリック一括ビルドバッチ（ポータブル EXE/ZIP・インストーラー・`SHA256SUMS.txt`） |
| `version_info.txt` | メタデータ | Windows エクスプローラー「詳細」プロパティ PE バージョンリソース（`1.7.0.0`） |
| `installer.iss` | インストーラー | Inno Setup 6.x スクリプト（`installed.marker`・設定ショートカット・アンインストール時タスク自動削除） |
| `register_scheduler.bat` | スケジューラー | 韓/英/日自動判別 Windows タスクスケジューラ（毎日/毎週/毎月）登録・削除スクリプト |
| `tests/test_disk_cleanup.py` | テスト | SemVer・多言語キー整合性・設定永続化・ガードレール・ビルダー同期 `unittest` |
| `app.ico` / `assets/app.ico` | リソース | マルチ解像度 Windows アプリ / インストーラー / ショートカットアイコン |
| `LICENSE` | ライセンス | MIT License（`Copyright (c) 2026 AhBiYout`） |
| `.github/workflows/release.yml` | CI/CD | 自動 `unittest` ＋ 3種パッケージ ＋ `SHA256SUMS.txt` 公開 GitHub Actions ワークフロー |
| `docs/` | ガイド | 詳細多言語ドキュメント（`README_EN.md`, `README_JA.md`, `INSTALL.md`, `BUILD.md`, `PATCH_NOTES.md`, `SECURITY.md`, `ROADMAP.md`） |
| `server.js` / `package.json` | プレビュー | `navigator.language` 自動判別とスクリプトコメント動的生成対応の軽量 Node.js サーバー（ポート 3000） |

---

## ⬇️ ダウンロード ＆ サイレントインストール

[GitHub Releases](https://github.com/AhBiYout-all/windows-disk-cleanup-builder/releases) から以下のパッケージとチェックサムをダウンロードできます：
- `WindowsDiskCleanup_Setup_v1.7.0.exe` — Inno Setup 標準インストーラー（設定UI・統合スケジューラ対応、推奨）
- `DiskCleanupAuto_v1.7.0.exe` — インストール不要・安全プリセット自動実行の単独ポータブル実行ファイル
- `WindowsDiskCleanup_Portable_v1.7.0.zip` — ポータブル ZIP パッケージ（EXE、多言語スケジューラー、ライセンス、多言語ガイド同梱）
- `SHA256SUMS.txt` — 全配布成果物の SHA-256 整合性検証チェックサムファイル

```cmd
:: 完全サイレントインストール（PC教室・社内一括展開向け）
WindowsDiskCleanup_Setup_v1.7.0.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART

:: サイレントアンインストール（ファイアウォール規則および DiskCleanupAuto 予約タスクを自動削除）
"C:\Program Files\Windows Disk Cleanup Automation Builder\unins000.exe" /VERYSILENT /SUPPRESSMSGBOXES

:: SHA-256 整合性確認 (PowerShell)
Get-FileHash .\WindowsDiskCleanup_Setup_v1.7.0.exe -Algorithm SHA256
```

---

## 🔨 ビルド手順 (Windows)

### 1. 単体テストの実行（任意）
```cmd
python -m unittest discover -s tests -v
```

### 2. ポータブル EXE / ZIP / インストーラー / `SHA256SUMS.txt` 一括ビルド
```cmd
build_exe.bat
```
または Python で直接実行：
```cmd
python build_exe.py
```
- **生成物**:
  - `Release\DiskCleanupAuto_v1.7.0.exe`（インストール不要の単独ポータブル実行ファイル）
  - `Release\WindowsDiskCleanup_Portable_v1.7.0.zip`（ポータブル ZIP パッケージ）
  - `Release\WindowsDiskCleanup_Setup_v1.7.0.exe`（Inno Setup 6 導入環境で自動生成）
  - `Release\SHA256SUMS.txt`（SHA-256 検証用チェックサム）

### 3. Inno Setup インストーラー単独コンパイル
```cmd
iscc installer.iss
```
- **生成物**: `Output\WindowsDiskCleanup_Setup_v1.7.0.exe`
- **対応モード**: 対話型インストール、旧バージョンの完全削除後クリーン再インストール、サイレント展開（`/VERYSILENT /SUPPRESSMSGBOXES`）。

---

## 📚 詳細ドキュメント (`docs/`)
- **[日本語ドキュメントハブ](./docs/README_JA.md)** · **[English Documentation Hub](./docs/README_EN.md)** · **[한국어 문서 허브](./docs/README.md)**
- **[インストールガイド](./docs/INSTALL.md)** | **[ビルド＆CI/CDガイド](./docs/BUILD.md)** | **[パッチノート](./docs/PATCH_NOTES.md)** | **[セキュリティポリシー](./docs/SECURITY.md)** | **[ロードマップ](./docs/ROADMAP.md)**

---

## 🛡️ ライセンス ＆ セキュリティポリシー
- **ライセンス**: MIT License (`Copyright (c) 2026 AhBiYout. All rights reserved.`) — 詳細は [`LICENSE`](./LICENSE) をご確認ください。
- **プライバシー保護**: すべてのコミットに公式 No-Reply メールアドレス（`AhBiYout-all@users.noreply.github.com`）を使用し、`.gitignore` によってローカル専用スクリプト（`git_push.bat`）、`.env*`、ビルド一時生成物（`dist/`, `build/`, `Release/`, `Output/`）をリポジトリから自動的に除外しています。
- **所属企業**: [(주)청운정보시스템](http://cisnet.co.kr) (`cisnet.co.kr`)
