# 🚀 DiskCleanupAuto v1.6.0 - Windows ディスククリーンアップ自動化ビルダー

**🌐 言語 (Language)**: [🇰🇷 한국어](./README.md) | [🇺🇸 English](./README_EN.md) | **🇯🇵 日本語**

> **公式 GitHub リポジトリ**: [AhBiYout-all/windows-disk-cleanup-builder](https://github.com/AhBiYout-all/windows-disk-cleanup-builder)  
> **開発者**: AhBiYout · **所属**: [(주)청운정보시스템](http://cisnet.co.kr) (`cisnet.co.kr`)  
> **公式ブログ**: [AhBiYoutVibe](https://ahbiyoutvibe.blogspot.com/) · **ライセンス**: [MIT License](./LICENSE)

---

## 📌 概要
**DiskCleanupAuto (`v1.6.0`)** は、Windows 10 / 11 および Windows Server 環境で動作する高速・安全な無人ディスククリーンアップ自動化ツールおよび専用ビルドパッケージです。  
Win32 カーネル同期型の純正 `cleanmgr.exe` 自動実行（レジストリ `VolumeCaches` の `StateFlags0064` 設定）、ごみ箱の一括空化、さらに個人データ保護セーフガード付きの **`Windows.old` 3段階強制消去パイプライン**を備えています。本リポジトリは `node_modules/` や `dist/` 等の不要な中間生成物を排除し、ビルド・パッケージングに必須のコアファイルのみで構成されています。

---

## ✨ 主な機能 (`v1.6.0`)
- **🌐 システム言語自動検出 ＆ リアルタイム切り替え (`ko` / `en` / `ja`)**:
  - Windows OS の UI 言語（`GetUserDefaultUILanguage`）やブラウザの `navigator.language` を自動判別し、実行中のステップ 1〜5 および完了画面を含めいつでも韓国語・英語・日本語を即座に切り替えられます。
- **⚡ カーネル同期 `cleanmgr.exe` 監視 ＆ トレイ残像自動リフレッシュ**:
  - `WaitForSingleObject` と `EnumWindows` によるウィンドウハンドル監視で `cleanmgr.exe` 終了を正確に検知し、通知領域（`ToolbarWindow32`）のゴーストアイコンを自動スイープして解放された `%SystemDrive%` 容量をリアルタイム表示します。
- **🧹 Windows 11 `Windows.old` 3段階強制削除 ＋ 安全セーフガード**:
  - `TrustedInstaller` ロックを `takeown` → `icacls` → `attrib` / `rd /s /q`（`\\?\` 長パス対応フォールバック含む）で解除して完全消去しつつ、削除前に `%SystemDrive%\Windows.old\Users` 内の韓国語・英語・日本語ユーザーフォルダ（`Desktop` / `Documents` / `Downloads` / `Pictures` / `Videos` / `Music` / `OneDrive` 等）を事前スキャンし、個人ファイルが存在する場合は削除を安全にスキップします。
- **🛡️ System32 絶対パス強制 ＆ 6段階クリーン再インストール**:
  - すべてのシステムコマンド（`cleanmgr.exe`, `taskkill.exe`, `takeown.exe`, `icacls.exe`, `attrib.exe`, `cmd.exe`, `netsh.exe`）を明示的な `System32` 絶対パスで呼び出し、Inno Setup インストーラーは旧バージョン（カスタム `/DIR` 経路含む）をアンインストール・完全整理してからクリーンインストールを実行します。
- **🔄 GitHub Releases 自動アップデート通知**:
  - ローカルの SemVer（`v1.6.0`）と GitHub Releases 最新版を比較し、新バージョン公開時にお知らせダイアログを表示します。

---

## 📂 コアファイル構成 (Core Manifest)

| ファイルパス | カテゴリ | 説明 |
| :--- | :--- | :--- |
| `README.md` / `README_EN.md` / `README_JA.md` | ドキュメント | GitHub ルート多言語 README（韓国語・英語・日本語） |
| `disk_cleanup_gui.py` | ソースコード | Tkinter GUI（韓/英/日 自動判別）＆ Win32 カーネル連携ディスククリーンアップエンジン |
| `build_exe.py` | ビルダー | PyInstaller ＆ Inno Setup 連携 Python ネイティブ自動コンパイルスクリプト |
| `build_exe.bat` | ビルダー | Windows ワンクリック一括ビルドバッチ（ポータブル EXE / ZIP / インストーラー） |
| `version_info.txt` | メタデータ | Windows エクスプローラー「詳細」プロパティ PE バージョンリソース（`1.6.0.0`） |
| `installer.iss` | インストーラー | Inno Setup 6.x スクリプト（韓/英/日対応、6段階クリーン再インストール、ファイアウォール登録） |
| `register_scheduler.bat` | スケジューラー | Windows タスクスケジューラ 毎週自動クリーンアップ登録スクリプト |
| `app.ico` / `assets/app.ico` | リソース | マルチ解像度 Windows アプリ / インストーラー / ショートカットアイコン |
| `LICENSE` | ライセンス | MIT License（`Copyright (c) 2026 AhBiYout`） |
| `.github/workflows/release.yml` | CI/CD | Setup EXE・単独 EXE・ポータブル ZIP を自動生成・公開する GitHub Actions ワークフロー |
| `docs/` | ガイド | 詳細多言語ドキュメント（`README_EN.md`, `README_JA.md`, `INSTALL.md`, `BUILD.md`, `PATCH_NOTES.md`, `SECURITY.md`, `ROADMAP.md`） |
| `server.js` / `package.json` | プレビュー | `navigator.language` 自動判別とスクリプトコメント動的生成対応の軽量 Node.js サーバー（ポート 3000） |

---

## ⬇️ ダウンロード ＆ サイレントインストール

[GitHub Releases](https://github.com/AhBiYout-all/windows-disk-cleanup-builder/releases) から以下のパッケージをダウンロードできます：
- `WindowsDiskCleanup_Setup_v1.6.0.exe` — Inno Setup 標準インストーラー（推奨）
- `DiskCleanupAuto_v1.6.0.exe` — インストール不要の単独ポータブル実行ファイル
- `WindowsDiskCleanup_Portable_v1.6.0.zip` — ポータブル ZIP パッケージ（EXE、スケジューラー、ライセンス、多言語ガイド同梱）

```cmd
:: 完全サイレントインストール（PC教室・社内一括展開向け）
WindowsDiskCleanup_Setup_v1.6.0.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART

:: サイレントアンインストール
"C:\Program Files\Windows Disk Cleanup Automation Builder\unins000.exe" /VERYSILENT /SUPPRESSMSGBOXES
```

---

## 🔨 ビルド手順 (Windows)

### 1. ポータブル EXE / ZIP / インストーラー一括ビルド
```cmd
build_exe.bat
```
または Python で直接実行：
```cmd
python build_exe.py
```
- **生成物**:
  - `Release\DiskCleanupAuto_v1.6.0.exe`（インストール不要の単独ポータブル実行ファイル）
  - `Release\WindowsDiskCleanup_Portable_v1.6.0.zip`（ポータブル ZIP パッケージ）
  - `Release\WindowsDiskCleanup_Setup_v1.6.0.exe`（Inno Setup 6 導入環境で自動生成）

### 2. Inno Setup インストーラー単独コンパイル
```cmd
iscc installer.iss
```
- **生成物**: `Output\WindowsDiskCleanup_Setup_v1.6.0.exe`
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
