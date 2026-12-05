# 🚀 DiskCleanupAuto v1.6.0 - Windows 디스크 정리 자동화 빌더

**🌐 언어 (Language)**: **🇰🇷 한국어** | [🇺🇸 English](./README_EN.md) | [🇯🇵 日本語](./README_JA.md)

> **공식 GitHub 저장소**: [AhBiYout-all/windows-disk-cleanup-builder](https://github.com/AhBiYout-all/windows-disk-cleanup-builder)  
> **개발자**: AhBiYout · **소속회사**: [(주)청운정보시스템](http://cisnet.co.kr) (`cisnet.co.kr`)  
> **공식 블로그**: [AhBiYoutVibe](https://ahbiyoutvibe.blogspot.com/) · **라이선스**: [MIT License](./LICENSE)

---

## 📌 개요
**DiskCleanupAuto (`v1.6.0`)**는 Windows 10/11 및 Windows Server 환경에서 동작하는 경량·고신뢰성 무인 디스크 정리 자동화 도구 및 단독 빌드 패키지입니다.  
Win32 커널 동기화 기반 `cleanmgr.exe` 자동화(`VolumeCaches` 레지스트리 `StateFlags0064`), 휴지통 자동 비우기, 개인 파일 안전 가드레일(Safe-Guard)이 적용된 **3단계 `Windows.old` 강제 소거 파이프라인**을 결합했습니다. 본 저장소는 `node_modules/`, `dist/` 등 불필요한 임시 부산물을 제외하고 실제 컴파일·패키징·배포에 필요한 핵심 파일만 관리합니다.

---

## ✨ 주요 기능 (`v1.6.0`)
- **🌐 OS 언어 자동 감지 및 실시간 전환 (`ko` / `en` / `ja`)**:
  - Windows UI 언어(`GetUserDefaultUILanguage`)와 브라우저 로케일(`navigator.language`)을 자동 감지하며, 작업 진행(`1~5단계`) 및 완료 화면 중 언제든 한국어·영어·일본어를 실시간으로 전환할 수 있습니다.
- **⚡ 커널 동기화 `cleanmgr.exe` & 트레이 고스트 스위프**:
  - Win32 `WaitForSingleObject` 및 `EnumWindows` HWND 후킹으로 `cleanmgr.exe` 종료를 정밀 추적하고, 작업 표시줄 잔상 아이콘(`ToolbarWindow32`)을 자동 정리하며 확보된 `%SystemDrive%` 여유 공간을 실시간 표시합니다.
- **🧹 Windows 11 `Windows.old` 3단계 강제 삭제 + 안전 가드레일**:
  - `TrustedInstaller` 잠금을 `takeown` → `icacls` → `attrib` 및 `rd /s /q`(`\\?\` 260자 초과 경로 폴백 포함)로 해제하면서, 삭제 전 `%SystemDrive%\Windows.old\Users` 내 한국어·영어·일본어 개인 폴더(`바탕 화면`/`Desktop`, `문서`/`Documents`, `다운로드`/`Downloads`, `사진`, `동영상`, `음악`, `OneDrive` 등)를 사전 스캔해 개인 파일이 있으면 삭제를 안전하게 건너뜁니다.
- **🛡️ System32 절대 경로 보안 & 6단계 클린 재설치**:
  - 모든 시스템 실행 파일(`cleanmgr.exe`, `taskkill.exe`, `takeown.exe`, `icacls.exe`, `attrib.exe`, `cmd.exe`, `netsh.exe`)을 명시적 `System32` 절대 경로로 호출하며, Inno Setup 인스톨러는 실행 중인 프로세스를 종료하고 기존 버전(커스텀 `/DIR` 경로 포함)을 완전 제거한 뒤 클린 설치를 진행합니다.
- **🔄 GitHub Releases 자동 업데이트 알림**:
  - 로컬 SemVer(`v1.6.0`)와 최신 GitHub Release를 비교하여 새 버전이 있을 때 대화형 업데이트 안내 팝업을 표시합니다.

---

## 📂 핵심 파일 구성 (Core Manifest)

| 파일 경로 | 카테고리 | 설명 |
| :--- | :--- | :--- |
| `README.md` / `README_EN.md` / `README_JA.md` | 문서 | GitHub 루트 다국어 리드미 (한국어 · English · 日本語) |
| `disk_cleanup_gui.py` | 소스 코드 | Tkinter GUI(한/영/일 자동 감지) 및 Win32 커널 연동 Windows 디스크 정리 엔진 |
| `build_exe.py` | 빌더 | PyInstaller & Inno Setup 연동 파이썬 네이티브 컴파일 스크립트 |
| `build_exe.bat` | 빌더 | Windows 1-클릭 단일 포터블 EXE · ZIP · 인스톨러 자동 빌드 배치 |
| `version_info.txt` | 메타데이터 | Windows 탐색기 속성 '자세히' 탭 PE 리소스 정의 (`1.6.0.0`) |
| `installer.iss` | 인스톨러 | Inno Setup 6.x 언팩 개별 설치(한/영/일 지원, 6단계 클린 재설치, 방화벽 규칙 자동 등록) |
| `register_scheduler.bat` | 스케줄러 | Windows 작업 스케줄러 주간 자동 정리 등록 스크립트 |
| `app.ico` / `assets/app.ico` | 리소스 | 멀티 해상도 Windows 앱/인스톨러/바로가기 아이콘 |
| `LICENSE` | 라이선스 | MIT License (`Copyright (c) 2026 AhBiYout`) |
| `.github/workflows/release.yml` | CI/CD | GitHub Actions Windows Setup EXE · 단독 EXE · 포터블 ZIP 통합 자동 배포 워크플로 |
| `docs/` | 가이드 | 상세 다국어 문서(`README.md`, `README_EN.md`, `README_JA.md`), 설치/빌드/보안/패치노트/로드맵 |
| `server.js` / `package.json` | 프리뷰 | `navigator.language` 자동 감지 및 동적 스크립트 주석 미리보기 경량 Node.js 서버 (포트 3000) |

---

## ⬇️ 다운로드 & 무인 설치

[GitHub Releases](https://github.com/AhBiYout-all/windows-disk-cleanup-builder/releases)에서 최신 배포 패키지를 내려받을 수 있습니다:
- `WindowsDiskCleanup_Setup_v1.6.0.exe` — Inno Setup 표준 설치 프로그램 (권장)
- `DiskCleanupAuto_v1.6.0.exe` — 설치 없이 바로 실행 가능한 단독 포터블 실행 파일
- `WindowsDiskCleanup_Portable_v1.6.0.zip` — 무설치 포터블 ZIP 패키지 (EXE · 스케줄러 · 라이선스 · 다국어 가이드 포함)

```cmd
:: 완전 무인 설치 (PC실/기업 일괄 배포용)
WindowsDiskCleanup_Setup_v1.6.0.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART

:: 무인 제거
"C:\Program Files\Windows Disk Cleanup Automation Builder\unins000.exe" /VERYSILENT /SUPPRESSMSGBOXES
```

---

## 🔨 빌드 방법 (Windows)

### 1. 단일 실행 파일 (Portable EXE), 포터블 ZIP 및 설치 파일 일괄 빌드
```cmd
build_exe.bat
```
또는 Python 직접 실행:
```cmd
python build_exe.py
```
- 결과물:
  - `Release\DiskCleanupAuto_v1.6.0.exe` (무설치 단독 포터블 실행 파일)
  - `Release\WindowsDiskCleanup_Portable_v1.6.0.zip` (무설치 포터블 ZIP 패키지)
  - `Release\WindowsDiskCleanup_Setup_v1.6.0.exe` (Inno Setup 6 설치 환경에서 자동 생성)

### 2. Inno Setup 설치 프로그램 단독 패키징
Inno Setup 컴파일러(`ISCC.exe`)로 `installer.iss`를 직접 컴파일합니다:
```cmd
iscc installer.iss
```
- 결과물: `Output\WindowsDiskCleanup_Setup_v1.6.0.exe`
- 지원 옵션: 대화형 설치, 기존 버전 완전 제거 후 클린 설치, 무인 설치(`/VERYSILENT /SUPPRESSMSGBOXES`)

---

## 📚 상세 문서 바로가기 (`docs/`)
- **[한국어 문서 허브](./docs/README.md)** · **[English Documentation Hub](./docs/README_EN.md)** · **[日本語ドキュメント](./docs/README_JA.md)**
- **[설치 가이드](./docs/INSTALL.md)** | **[빌드 및 CI/CD 가이드](./docs/BUILD.md)** | **[패치 노트](./docs/PATCH_NOTES.md)** | **[보안 정책](./docs/SECURITY.md)** | **[로드맵](./docs/ROADMAP.md)**

---

## 🛡️ 라이선스 & 보안 정책
- **라이선스**: MIT License (`Copyright (c) 2026 AhBiYout. All rights reserved.`) — 자세한 내용은 [`LICENSE`](./LICENSE)를 참고하세요.
- **개인정보 보호**: 모든 커밋은 공식 No-Reply 이메일(`AhBiYout-all@users.noreply.github.com`)을 사용하며, `.gitignore`를 통해 로컬 유틸리티(`git_push.bat`), `.env*`, 빌드 임시 산출물(`dist/`, `build/`, `Release/`, `Output/`)을 저장소에서 자동 배제합니다.
- **소속회사**: [(주)청운정보시스템](http://cisnet.co.kr) (`cisnet.co.kr`)
