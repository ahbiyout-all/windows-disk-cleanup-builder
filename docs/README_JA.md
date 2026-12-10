# 📚 Windows ディスククリーンアップ自動化ビルダー - ドキュメント (Japanese)

**🌐 言語 (Language)**: [🇰🇷 한국어](./README.md) | [🇺🇸 English](./README_EN.md) | **🇯🇵 日本語** · ([リポジトリ ルート README](../README_JA.md))

**Windows Disk Cleanup Automation Builder (`v1.7.0`)** の公式日本語ドキュメントへようこそ。本ツールは、純正 `cleanmgr.exe`（`VolumeCaches`）、**Windows 11 ストレージセンサー ＆ DISM `/StartComponentCleanup`**、マルチドライブ事前容量プレビュー、および個人データ保護セーフガード付き `Windows.old` 削除を備えた、ポータブル / インストール版デュアルモード対応の自動化ツールです。

---

## 🌐 多言語 ＆ デュアルモード設計 (`v1.7.0`)

**v1.5.0〜v1.6.0** の多言語対応に加え、**v1.7.0** では**ポータブル安全自動モード vs インストール版設定モード**、**Windows 11 ストレージセンサー＋DISM**、**マルチドライブ事前スキャン**、**検出ファイル一覧モーダル**を導入しました：
- **デスクトップ GUI (`disk_cleanup_gui.py`)**: `GetUserDefaultUILanguage()` で言語を自動判別し、**ポータブル版**では Zero-Footprint で安全プリセットを自動実行、**インストール版**では**起動時の開始タイミング設定**（`即時` / `10秒` / `30秒` / `1分`）および韓/英/日完全ローカライズ済みの 3タブ `⚙ 環境設定`（`--settings` 単体言語切替対応）＆ タスクスケジューラ管理を提供します。
- **Inno Setup インストーラー (`installer.iss`)**: 韓/英/日対応、`installed.marker` 配置、`--settings` スタートメニュー作成、6段階クリーン再インストール、アンインストール時の予約タスク自動削除（`DelSchTask`）に対応しています。
- **Web プレビューサーバー (`server.js`)**: ブラウザの `navigator.language` を自動検出し、UI や生成される `.bat` / `.ps1` スクリプト内のコメントを動的に日本語化します。

---

## ⚡ クイックスタート (Quick Start)

### 1. インストール・サイレント導入
[GitHub Releases](https://github.com/AhBiYout-all/windows-disk-cleanup-builder/releases) から `WindowsDiskCleanup_Setup_v1.7.0.exe`、`DiskCleanupAuto_v1.7.0.exe`、`WindowsDiskCleanup_Portable_v1.7.0.zip`、`SHA256SUMS.txt` をダウンロードしてください。

```cmd
:: 完全サイレントインストール（PC教室・社内一括展開向け）
WindowsDiskCleanup_Setup_v1.7.0.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART

:: サイレントアンインストール（ファイアウォール規則と DiskCleanupAuto 予約タスクを自動削除）
"C:\Program Files\Windows Disk Cleanup Automation Builder\unins000.exe" /VERYSILENT /SUPPRESSMSGBOXES
```

### 2. 安全ガードレール・リアルタイム実行制御・クリーンアップ手順
1. **マルチドライブ容量事前プレビュー**: すべての固定ドライブ（`DRIVE_FIXED`）・ごみ箱（`SHQueryRecycleBinW`）・キャッシュ・`Windows.old` をスキャンして解放見込み容量（GB）を事前表示します。
2. **VolumeCaches ＆ DISM ＋ ストレージセンサー**: 選択項目（`StateFlags0064`）設定後、System32 `Dism.exe /StartComponentCleanup /Quiet` と Windows 11 ストレージセンサー（`SilentCleanup`）を実行します。
3. **カーネル同期監視 ＆ 一時停止/停止制御**: `cleanmgr.exe` 終了を正確に検知してトレイ残像を整理・全ドライブごみ箱を空化しつつ、メイン画面の **`⏸ 一時停止` / `▶ 再開` / `⏹ 停止`** ボタンで処理をいつでも安全に停止・再開できます。
4. **Windows.old 安全スキップ ＆ 確認後セルフアップデート**: 個人データ検出時は安全スキップと「🔍 検出ファイル一覧を見る」モーダルを提供し、GitHub Releases 更新時はユーザー承認と `SHA256SUMS.txt` 検証後のセルフ更新に対応します。

### 3. ローカルビルド手順 (Windows)
```cmd
:: ポータブル EXE・ポータブル ZIP・Inno Setup インストーラーを Release\ へ一括生成
build_exe.bat
```

---

## 📂 ドキュメント目次

1. **[インストール・無人セットアップガイド](./INSTALL.md)** — Inno Setup 構造、サイレントスイッチ、ファイアウォール規則自動登録。
2. **[ビルド・パッケージングガイド](./BUILD.md)** — ローカルバッチビルド、PyInstaller + ISCC、GitHub Actions CI/CD ワークフロー。
3. **[パッチノート・変更履歴](./PATCH_NOTES.md)** — `v1.0.0` 〜 `v1.7.0` の詳細な更新履歴。
4. **[セキュリティ・プライバシーポリシー](./SECURITY.md)** — UAC 権限モデル、`.gitignore` 除外、SHA-256 検証、個人データ保護ガードレール。
5. **[開発ロードマップ](./ROADMAP.md)** — Phase 1〜30 の実装状況と今後の計画。
6. **[公式ブログ記事テンプレート](./BLOG_POST.md)** — Google Blogger 等の技術ブログ用マークダウン原稿テンプレート。

---

## 🛠️ プロジェクトメタデータ

- **アプリケーション名**: Windows Disk Cleanup Automation Builder (`DiskCleanupAuto`)
- **バージョン**: `v1.7.0`
- **開発者**: `AhBiYout` (GitHub: `AhBiYout-all`)
- **所属会社**: [(주)청운정보시스템](http://cisnet.co.kr) (`cisnet.co.kr`)
- **公式ブログ**: [https://ahbiyoutvibe.blogspot.com/](https://ahbiyoutvibe.blogspot.com/)
- **ライセンス**: MIT License ([`LICENSE`](../LICENSE))
- **リポジトリ**: `https://github.com/AhBiYout-all/windows-disk-cleanup-builder`
