# 🚀 DiskCleanupAuto v1.7.0 - Windows Disk Cleanup Automation Builder

**🌐 Language**: [🇰🇷 한국어](./README.md) | **🇺🇸 English** | [🇯🇵 日本語](./README_JA.md)

> **Official GitHub Repository**: [AhBiYout-all/windows-disk-cleanup-builder](https://github.com/AhBiYout-all/windows-disk-cleanup-builder)  
> **Developer**: AhBiYout · **Affiliation**: [(주)청운정보시스템](http://cisnet.co.kr) (`cisnet.co.kr`)  
> **Official Blog**: [AhBiYoutVibe](https://ahbiyoutvibe.blogspot.com/) · **License**: [MIT License](./LICENSE)

---

## 📌 Overview
**DiskCleanupAuto (`v1.7.0`)** is a lightweight, high-reliability Windows 10/11 & Windows Server unattended disk cleanup automation tool and standalone build package.  
It combines Win32 kernel-synchronized `cleanmgr.exe` (`VolumeCaches` `StateFlags0064`), **Windows 11 Storage Sense & DISM `/StartComponentCleanup`**, **multi-drive pre-cleanup capacity preview & Recycle Bin emptying**, a **personal-file preview `Windows.old` Safe-Guard**, and **Dual Runtime Mode** (Zero-Footprint Portable auto mode vs. Installed configurable mode with integrated Task Scheduler).

---

## ✨ Key Features (`v1.7.0`)
- **🔀 Dual Runtime Mode (Portable Safe Auto vs. Installed Configurable Mode)**:
  - **Portable Mode**: Runs Zero-Footprint without writing config files, automatically executing a validated safe preset (`VolumeCaches`, multi-drive Recycle Bin, DISM component cleanup, Storage Sense, and `Windows.old` Safe-Guard skip).
  - **Installed Mode**: Automatically detects `installed.marker`, runs immediately or after a configurable **launch delay** (`Immediate`, `10s`, `30s`, `1m`) using `%ProgramData%\DiskCleanupAuto\config.json`, and exposes a fully KO/EN/JA-localized 3-tab `⚙ Settings` dialog (with standalone `--settings` language switching) to manage **15 VolumeCaches items, drive scope, startup/auto-close behavior, and Task Scheduler cadence (`Daily`/`Weekly`/`Monthly`)**.
- **🧼 Windows 11 Storage Sense & DISM `/StartComponentCleanup`**:
  - Invokes System32 `Dism.exe /Online /Cleanup-Image /StartComponentCleanup /Quiet` to shrink the WinSxS component store alongside Windows 11 Storage Sense (`SilentCleanup`) and Delivery Optimization/Temp cache cleanup.
- **💽 Multi-Drive Support & Pre-Cleanup Reclaimable Space Preview**:
  - Enumerates all `DRIVE_FIXED` drives (`C:`, `D:`, etc.), calculates per-drive Recycle Bin (`SHQueryRecycleBinW`), temp cache, and `Windows.old` estimates prior to cleanup, and empties/reports space across all selected drives.
- **🔍 `Windows.old` Detected File List + Safe-Guard Skip**:
  - Pre-scans Korean, English, and Japanese user profile directories inside `Windows.old\Users`; strictly preserves automatic skip when personal files are detected while providing a `"🔍 View Detected Files"` modal listing up to 15 sample paths.
- **🌐 KO/EN/JA Localization, Uninstall Task Removal, CI Tests & `SHA256SUMS.txt`**:
  - Features automatic OS/browser locale detection, multilingual `register_scheduler.bat` (`/LANG:`, `/DELETE`), automatic scheduled task removal on Inno Setup uninstall (`DelSchTask`), automated `unittest` CI gates, and `SHA256SUMS.txt` integrity checksums.
- **🔄 User-Confirmed Self-Update (`SHA256SUMS.txt`) & Live Execution Controls**:
  - When a newer GitHub Release is found, the app prompts for explicit confirmation before downloading over trusted GitHub HTTPS domains, verifies the `SHA256SUMS.txt` digest, shows live download progress with cancellation, and seamlessly runs either the Installer upgrade (Installed mode) or an atomic EXE swap + relaunch (Portable mode).
  - Main window **`⏸ Pause` / `▶ Resume` / `⏹ Stop`** controls allow halting or pausing cleanup stages and the auto-close countdown at any moment.

---

## 📂 Core File Manifest

| File Path | Category | Description |
| :--- | :--- | :--- |
| `README.md` / `README_EN.md` / `README_JA.md` | Documentation | Multilingual GitHub root READMEs (Korean, English, Japanese) |
| `disk_cleanup_gui.py` | Source Code | Tkinter GUI (Dual Mode, Settings, Pre-Scan, KO/EN/JA) & Win32/DISM/Storage Sense engine |
| `build_exe.py` | Builder | Python-native PyInstaller, Inno Setup & `SHA256SUMS.txt` automated compiler script |
| `build_exe.bat` | Builder | Windows 1-click sequential build script (Portable EXE/ZIP, Setup EXE & `SHA256SUMS.txt`) |
| `version_info.txt` | Metadata | Windows Explorer File Properties (`Details`) PE version resource (`1.7.0.0`) |
| `installer.iss` | Installer | Inno Setup 6.x script (`installed.marker`, Settings shortcut, uninstall task cleanup) |
| `register_scheduler.bat` | Scheduler | Multilingual (`ko`/`en`/`ja`) Windows Task Scheduler register & delete script |
| `tests/test_disk_cleanup.py` | Tests | Automated `unittest` suite covering SemVer, KO/EN/JA parity, config, guardrail & builder sync |
| `app.ico` / `assets/app.ico` | Assets | Multi-resolution Windows app, installer, and shortcut icon |
| `LICENSE` | License | MIT License (`Copyright (c) 2026 AhBiYout`) |
| `.github/workflows/release.yml` | CI/CD | GitHub Actions workflow running `unittest`, 3-package build & `SHA256SUMS.txt` release |
| `docs/` | Guides | Detailed multilingual guides (`README_EN.md`, `README_JA.md`, `INSTALL.md`, `BUILD.md`, `PATCH_NOTES.md`, `SECURITY.md`, `ROADMAP.md`) |
| `server.js` / `package.json` | Preview | Lightweight Node.js preview server (Port 3000) with `navigator.language` script comment generation |

---

## ⬇️ Download & Silent Installation

Download the latest release packages and checksums from [GitHub Releases](https://github.com/AhBiYout-all/windows-disk-cleanup-builder/releases):
- `WindowsDiskCleanup_Setup_v1.7.0.exe` — Standard Inno Setup installer (with configurable Settings & Scheduler, recommended)
- `DiskCleanupAuto_v1.7.0.exe` — Standalone portable executable (runs Zero-Footprint safe preset automatically)
- `WindowsDiskCleanup_Portable_v1.7.0.zip` — Portable ZIP bundle (EXE, multilingual scheduler, license, multilingual docs)
- `SHA256SUMS.txt` — SHA-256 integrity checksums for all release artifacts

```cmd
:: Silent unattended installation (PC labs / enterprise rollout)
WindowsDiskCleanup_Setup_v1.7.0.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART

:: Silent uninstall (automatically cleans up firewall rules and DiskCleanupAuto scheduled task)
"C:\Program Files\Windows Disk Cleanup Automation Builder\unins000.exe" /VERYSILENT /SUPPRESSMSGBOXES

:: Verify SHA-256 checksum (PowerShell)
Get-FileHash .\WindowsDiskCleanup_Setup_v1.7.0.exe -Algorithm SHA256
```

---

## 🔨 How to Build (Windows)

### 1. Run Unit Tests (Optional)
```cmd
python -m unittest discover -s tests -v
```

### 2. All-in-One Build (Portable EXE, Portable ZIP, Installer & `SHA256SUMS.txt`)
```cmd
build_exe.bat
```
Or run directly with Python:
```cmd
python build_exe.py
```
- **Outputs**:
  - `Release\DiskCleanupAuto_v1.7.0.exe` (Standalone portable executable)
  - `Release\WindowsDiskCleanup_Portable_v1.7.0.zip` (Portable ZIP archive)
  - `Release\WindowsDiskCleanup_Setup_v1.7.0.exe` (Inno Setup installer, generated automatically if Inno Setup 6 is installed)
  - `Release\SHA256SUMS.txt` (SHA-256 verification checksums)

### 3. Compile Inno Setup Installer Directly
```cmd
iscc installer.iss
```
- **Output**: `Output\WindowsDiskCleanup_Setup_v1.7.0.exe`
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
