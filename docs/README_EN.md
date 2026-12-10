# 📚 Windows Disk Cleanup Automation Builder - Documentation (English)

**🌐 Language**: [🇰🇷 한국어](./README.md) | **🇺🇸 English** | [🇯🇵 日本語](./README_JA.md) · ([Repository Root README](../README_EN.md))

Welcome to the official English documentation for **Windows Disk Cleanup Automation Builder (`v1.7.0`)**, a high-performance Windows utility designed to automate `cleanmgr.exe` (`VolumeCaches`), Windows 11 Storage Sense & DISM `/StartComponentCleanup`, multi-drive cleanup, and personal-file-protected `Windows.old` purging across both Portable and Installed modes.

---

## 🌐 Multilingual & Dual-Mode Architecture (`v1.7.0`)

Building on **v1.5.0–v1.6.0** localization, **v1.7.0** introduces **Dual Runtime Modes**, **Windows 11 Storage Sense + DISM**, **Multi-Drive Pre-Scan**, and **Interactive `Windows.old` Detected File Preview**:
- **Desktop GUI (`disk_cleanup_gui.py`)**: Detects the Windows OS UI language via `GetUserDefaultUILanguage()`, runs Zero-Footprint safe auto cleanup in **Portable Mode**, and in **Installed Mode** supports configurable **launch startup delay** (`Immediate`, `10s`, `30s`, `1m`) plus a fully localized KO/EN/JA 3-tab `⚙ Settings` & Task Scheduler dialog (including standalone `--settings` language switching).
- **Inno Setup Installer (`installer.iss`)**: Supports Korean, English, and Japanese, writes `installed.marker`, installs a Start Menu `--settings` shortcut, performs 6-step clean reinstall, registers firewall rules, and automatically removes the `DiskCleanupAuto` scheduled task on uninstall (`DelSchTask`).
- **Web Preview Server (`server.js`)**: Automatically detects `navigator.language` and dynamically translates UI sections and generated `.bat` / `.ps1` script comments.

---

## ⚡ Quick Start

### 1. Installation & Silent Deployment
Download `WindowsDiskCleanup_Setup_v1.7.0.exe`, `DiskCleanupAuto_v1.7.0.exe`, `WindowsDiskCleanup_Portable_v1.7.0.zip`, and `SHA256SUMS.txt` from [GitHub Releases](https://github.com/AhBiYout-all/windows-disk-cleanup-builder/releases).

```cmd
:: Silent unattended installation (ideal for lab/enterprise deployment)
WindowsDiskCleanup_Setup_v1.7.0.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART

:: Silent uninstall (also deletes firewall rules & DiskCleanupAuto scheduled task)
"C:\Program Files\Windows Disk Cleanup Automation Builder\unins000.exe" /VERYSILENT /SUPPRESSMSGBOXES
```

### 2. Core Safety, Live Control & Cleanup Pipeline
1. **Pre-Cleanup Multi-Drive Capacity Preview**: Scans fixed drives (`DRIVE_FIXED`), Recycle Bin (`SHQueryRecycleBinW`), caches, and `Windows.old` to preview reclaimable GB per drive before execution.
2. **Registry, DISM & Storage Sense**: Configures enabled `VolumeCaches` (`StateFlags0064`), invokes System32 `Dism.exe /StartComponentCleanup /Quiet`, and triggers Windows 11 Storage Sense (`SilentCleanup`) + Delivery Optimization cleanup.
3. **Kernel-Synced `cleanmgr.exe` & Live Pause/Stop Controls**: Monitors `cleanmgr.exe` via `WaitForSingleObject` & `EnumWindows`, supports real-time **`⏸ Pause` / `▶ Resume` / `⏹ Stop`** controls (terminating active child trees cleanly), clears tray ghost icons, and empties Recycle Bin across selected fixed drives.
4. **Windows.old Safe-Guard & Self-Update (`SHA256SUMS.txt`)**: Pre-scans `%SystemDrive%\Windows.old\Users` (KO/EN/JA personal folders) with `"🔍 View Detected Files"` preview while strictly keeping Safe-Guard skip, and supports user-confirmed GitHub Release self-update with SHA-256 checksum verification.

### 3. Local Build (Windows)
```cmd
:: Build Portable EXE, Portable ZIP & Inno Setup Installer into Release\
build_exe.bat
```

---

## 📂 Documentation Directory

1. **[Installation Guide](./INSTALL.md)** — Inno Setup unpacked deployment, silent switches, and firewall rules.
2. **[Build & Packaging Guide](./BUILD.md)** — Local batch/Python compilation, PyInstaller + ISCC, and GitHub Actions CI/CD.
3. **[Patch Notes & Changelog](./PATCH_NOTES.md)** — Detailed release history (`v1.0.0` ~ `v1.7.0`).
4. **[Security & Privacy Policy](./SECURITY.md)** — UAC model, `.gitignore` rules, SHA-256 verification, and personal data Safe-Guard.
5. **[Development Roadmap](./ROADMAP.md)** — Completed Phases 1–30 and future enhancements.
6. **[Blog Post Template](./BLOG_POST.md)** — Markdown draft for technical blogs.

---

## 🛠️ Project Metadata

- **Application Name**: Windows Disk Cleanup Automation Builder (`DiskCleanupAuto`)
- **Version**: `v1.7.0`
- **Developer**: `AhBiYout` (GitHub: `AhBiYout-all`)
- **Corporate Affiliation**: [(주)청운정보시스템](http://cisnet.co.kr) (`cisnet.co.kr`)
- **Official Blog**: [https://ahbiyoutvibe.blogspot.com/](https://ahbiyoutvibe.blogspot.com/)
- **License**: MIT License ([`LICENSE`](../LICENSE))
- **Repository**: `https://github.com/AhBiYout-all/windows-disk-cleanup-builder`
