# 🚀 DiskCleanupAuto v1.6.0 - Windows Disk Cleanup Automation Builder

**🌐 Language**: [🇰🇷 한국어](./README.md) | **🇺🇸 English** | [🇯🇵 日本語](./README_JA.md)

> **Official GitHub Repository**: [AhBiYout-all/windows-disk-cleanup-builder](https://github.com/AhBiYout-all/windows-disk-cleanup-builder)  
> **Developer**: AhBiYout · **Affiliation**: [(주)청운정보시스템](http://cisnet.co.kr) (`cisnet.co.kr`)  
> **Official Blog**: [AhBiYoutVibe](https://ahbiyoutvibe.blogspot.com/) · **License**: [MIT License](./LICENSE)

---

## 📌 Overview
**DiskCleanupAuto (`v1.6.0`)** is a lightweight, high-reliability Windows 10/11 & Windows Server unattended disk cleanup automation tool and standalone build package.  
It combines Win32 kernel-synchronized `cleanmgr.exe` automation (`VolumeCaches` registry `StateFlags0064`), automatic Recycle Bin emptying, and a **3-step forced `Windows.old` purge pipeline** protected by a personal-file Safe-Guard. This repository keeps only essential core source, build, and packaging assets—free of unnecessary build artifacts (`node_modules/`, `dist/`, etc.).

---

## ✨ Key Features (`v1.6.0`)
- **🌐 Auto OS Locale Detection & Live Language Switching (`ko` / `en` / `ja`)**:
  - Automatically detects the Windows display language (`GetUserDefaultUILanguage`) and browser locale (`navigator.language`), with instant runtime language switching across every stage (`Steps 1–5`) and completion screen.
- **⚡ Kernel-Synced `cleanmgr.exe` & Ghost Tray Sweep**:
  - Tracks `cleanmgr.exe` via Win32 `WaitForSingleObject` and `EnumWindows` HWND hooking, automatically clears residual tray ghost icons (`ToolbarWindow32`), and measures reclaimed `%SystemDrive%` space in real time.
- **🧹 Windows 11 `Windows.old` 3-Step Purge + Safe-Guard**:
  - Bypasses `TrustedInstaller` locks via `takeown` → `icacls` → `attrib` & `rd /s /q` (with `\\?\` long-path fallback) while pre-scanning `%SystemDrive%\Windows.old\Users` across Korean, English, and Japanese user folders (`Desktop`, `Documents`, `Downloads`, `Pictures`, `Videos`, `Music`, `OneDrive`, etc.) to skip deletion if personal files exist.
- **🛡️ System32 Absolute Path Hardening & Clean Reinstall**:
  - Invokes all system binaries (`cleanmgr.exe`, `taskkill.exe`, `takeown.exe`, `icacls.exe`, `attrib.exe`, `cmd.exe`, `netsh.exe`) via explicit `System32` paths, and provides a 6-step Inno Setup installer that cleanly closes running instances and uninstalls prior versions (including custom `/DIR` paths) before installing.
- **🔄 GitHub Releases Update Notifier**:
  - Compares local SemVer (`v1.6.0`) against the latest GitHub Release and displays an interactive update prompt when a newer version is available.

---

## 📂 Core File Manifest

| File Path | Category | Description |
| :--- | :--- | :--- |
| `README.md` / `README_EN.md` / `README_JA.md` | Documentation | Multilingual GitHub root READMEs (Korean, English, Japanese) |
| `disk_cleanup_gui.py` | Source Code | Tkinter GUI (KO/EN/JA auto-detect) & Win32 kernel-synced disk cleanup engine |
| `build_exe.py` | Builder | Python-native PyInstaller & Inno Setup automated compiler script |
| `build_exe.bat` | Builder | Windows 1-click sequential build script (Standalone EXE, Portable ZIP & Setup) |
| `version_info.txt` | Metadata | Windows Explorer File Properties (`Details`) PE version resource (`1.6.0.0`) |
| `installer.iss` | Installer | Inno Setup 6.x script (KO/EN/JA UI, 6-step clean reinstall, firewall rules) |
| `register_scheduler.bat` | Scheduler | Windows Task Scheduler weekly unattended cleanup registration script |
| `app.ico` / `assets/app.ico` | Assets | Multi-resolution Windows app, installer, and shortcut icon |
| `LICENSE` | License | MIT License (`Copyright (c) 2026 AhBiYout`) |
| `.github/workflows/release.yml` | CI/CD | GitHub Actions workflow building Setup EXE, Standalone EXE, and Portable ZIP |
| `docs/` | Guides | Detailed multilingual guides (`README_EN.md`, `README_JA.md`, `INSTALL.md`, `BUILD.md`, `PATCH_NOTES.md`, `SECURITY.md`, `ROADMAP.md`) |
| `server.js` / `package.json` | Preview | Lightweight Node.js preview server (Port 3000) with `navigator.language` script comment generation |

---

## ⬇️ Download & Silent Installation

Download the latest release packages from [GitHub Releases](https://github.com/AhBiYout-all/windows-disk-cleanup-builder/releases):
- `WindowsDiskCleanup_Setup_v1.6.0.exe` — Standard Inno Setup installer (recommended)
- `DiskCleanupAuto_v1.6.0.exe` — Standalone portable executable (no installation required)
- `WindowsDiskCleanup_Portable_v1.6.0.zip` — Portable ZIP bundle (EXE, scheduler script, license, multilingual docs)

```cmd
:: Silent unattended installation (PC labs / enterprise rollout)
WindowsDiskCleanup_Setup_v1.6.0.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART

:: Silent uninstall
"C:\Program Files\Windows Disk Cleanup Automation Builder\unins000.exe" /VERYSILENT /SUPPRESSMSGBOXES
```

---

## 🔨 How to Build (Windows)

### 1. All-in-One Build (Portable EXE, Portable ZIP & Installer)
```cmd
build_exe.bat
```
Or run directly with Python:
```cmd
python build_exe.py
```
- **Outputs**:
  - `Release\DiskCleanupAuto_v1.6.0.exe` (Standalone portable executable)
  - `Release\WindowsDiskCleanup_Portable_v1.6.0.zip` (Portable ZIP archive)
  - `Release\WindowsDiskCleanup_Setup_v1.6.0.exe` (Inno Setup installer, generated automatically if Inno Setup 6 is installed)

### 2. Compile Inno Setup Installer Directly
```cmd
iscc installer.iss
```
- **Output**: `Output\WindowsDiskCleanup_Setup_v1.6.0.exe`
- **Supported Modes**: Interactive setup, clean uninstall of prior versions before install, and silent deployment (`/VERYSILENT /SUPPRESSMSGBOXES`).

---

## 📚 Detailed Documentation (`docs/`)
- **[English Documentation Hub](./docs/README_EN.md)** · **[한국어 문서 허브](./docs/README.md)** · **[日本語ドキュメント](./docs/README_JA.md)**
- **[Installation Guide](./docs/INSTALL.md)** | **[Build & CI/CD Guide](./docs/BUILD.md)** | **[Patch Notes](./docs/PATCH_NOTES.md)** | **[Security Policy](./docs/SECURITY.md)** | **[Roadmap](./docs/ROADMAP.md)**

---

## 🛡️ License & Security Policy
- **License**: MIT License (`Copyright (c) 2026 AhBiYout. All rights reserved.`) — See [`LICENSE`](./LICENSE) for full terms.
- **Privacy & Repository Hygiene**: All commits use the official GitHub No-Reply address (`AhBiYout-all@users.noreply.github.com`), and `.gitignore` excludes local helper scripts (`git_push.bat`), `.env*`, and build artifacts (`dist/`, `build/`, `Release/`, `Output/`).
- **Affiliation**: [(주)청운정보시스템](http://cisnet.co.kr) (`cisnet.co.kr`)
