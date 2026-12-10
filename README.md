# 🚀 DiskCleanupAuto v1.7.0 - Windows 디스크 정리 자동화 빌더

**🌐 언어 (Language)**: **🇰🇷 한국어** | [🇺🇸 English](./README_EN.md) | [🇯🇵 日本語](./README_JA.md)

> **공식 GitHub 저장소**: [AhBiYout-all/windows-disk-cleanup-builder](https://github.com/AhBiYout-all/windows-disk-cleanup-builder)  
> **개발자**: AhBiYout · **소속회사**: [(주)청운정보시스템](http://cisnet.co.kr) (`cisnet.co.kr`)  
> **공식 블로그**: [AhBiYoutVibe](https://ahbiyoutvibe.blogspot.com/) · **라이선스**: [MIT License](./LICENSE)

---

## 📌 개요
**DiskCleanupAuto (`v1.7.0`)**는 Windows 10/11 및 Windows Server 환경에서 동작하는 경량·고신뢰성 무인 디스크 정리 자동화 도구 및 단독 빌드 패키지입니다.  
Win32 커널 동기화 `cleanmgr.exe`(`VolumeCaches` 레지스트리 `StateFlags0064`), **Windows 11 Storage Sense 및 DISM `/StartComponentCleanup`**, **멀티 드라이브 사전 용량 미리보기 & 휴지통 일괄 비우기**, 개인 파일 목록 확인이 가능한 **`Windows.old` 안전 가드레일(Safe-Guard)**을 결합했으며, **포터블(무설치 안전 자동 실행)**과 **인스톨(환경설정 + 통합 작업 스케줄러)** 듀얼 모드를 지원합니다.

---

## ✨ 주요 기능 (`v1.7.0`)
- **🔀 포터블 안전 자동 모드 vs 설치(Installed) 환경설정 듀얼 모드**:
  - **포터블 모드**: 설정 파일을 기록하지 않는 Zero-Footprint 구조로, 안전성이 검증된 기본 프리셋(VolumeCaches, 멀티 드라이브 휴지통, DISM 컴포넌트 정리, Storage Sense, `Windows.old` Safe-Guard 건너뛰기)을 자동 진행합니다.
  - **설치(Installed) 모드**: 설치 마커(`installed.marker`)를 자동 감지하여 저장된 `%ProgramData%\DiskCleanupAuto\config.json` 설정으로 즉시 또는 설정된 지연 시간(`즉시`/`10초`/`30초`/`1분`) 후 자동 실행하며, 한/영/일 완전 현지화된 3탭 `⚙ 환경설정` 창 및 `--settings` 단독 바로가기로 **정리 항목 15종·드라이브 범위·시작 지연·작업 스케줄러(매일/매주/매월)**를 통합 관리합니다.
- **🧼 Windows 11 Storage Sense & DISM `/StartComponentCleanup` 강화**:
  - System32 `Dism.exe /Online /Cleanup-Image /StartComponentCleanup /Quiet`로 WinSxS 구버전 컴포넌트 캐시를 정리하고, Windows 11 Storage Sense(`SilentCleanup`) 및 배달 최적화·임시 캐시를 함께 비웁니다.
- **💽 멀티 드라이브 지원 & 정리 전 예상 용량 미리보기**:
  - `DRIVE_FIXED` 전체 고정 드라이브(`C:`, `D:` 등)를 열거해 드라이브별 휴지통(`SHQueryRecycleBinW`), 임시 캐시 및 `Windows.old` 예상 확보 용량(GB)을 사전 스캔·표시한 뒤 선택한 모든 드라이브를 일괄 정리합니다.
- **🔍 `Windows.old` 개인 파일 목록 표시 + 안전 가드레일(건너뛰기 유지)**:
  - 한국어·영어·일본어 개인 폴더(`바탕 화면`/`Desktop`, `문서`/`Documents`, `다운로드`/`Downloads`, `사진`, `동영상`, `음악`, `OneDrive` 등)에서 개인 파일이 감지되면 안전 건너뛰기를 100% 유지하면서, 모달 창(`🔍 감지된 파일 목록 보기`)으로 감지된 파일 경로 샘플(최대 15건)을 직접 확인할 수 있습니다.
- **🌐 한/영/일 다국어 실시간 전환 · 스케줄러 제거 연동 · SHA256 무결성 검증**:
  - Windows UI 언어 자동 감지 및 실행 중 실시간 언어 전환, 다국어 `register_scheduler.bat`(`ko`/`en`/`ja`, `/DELETE`), 인스톨러 제거 시 예약 작업(`DiskCleanupAuto`) 자동 삭제, CI 자동 `unittest` 및 `SHA256SUMS.txt` 체크섬 검증을 제공합니다.
- **🔄 사용자 확인 후 셀프 업데이트 (`SHA256SUMS.txt` 자동 검증) · 실행 제어**:
  - GitHub Releases에 새 버전이 출시되면 안내 대화상자에서 사용자가 직접 **`⚡ 확인 및 자동 업데이트`**를 승인한 경우에만 공식 GitHub 도메인에서 바이너리를 내려받고 `SHA256SUMS.txt` 무결성 검증을 통과한 뒤 설치형(무인 Setup 업그레이드) 또는 포터블형(EXE 교체 후 자동 재실행) 셀프 업데이트를 진행합니다(진행률·취소 제어 지원).
  - 메인 실행 화면에서 **`⏸ 일시중지` / `▶ 계속 진행` / `⏹ 중지`** 버튼으로 정리 작업 및 자동 종료 카운트다운을 언제든 실시간으로 제어할 수 있습니다.

---

## 📂 핵심 파일 구성 (Core Manifest)

| 파일 경로 | 카테고리 | 설명 |
| :--- | :--- | :--- |
| `README.md` / `README_EN.md` / `README_JA.md` | 문서 | GitHub 루트 다국어 리드미 (한국어 · English · 日本語) |
| `disk_cleanup_gui.py` | 소스 코드 | Tkinter GUI(듀얼 모드·환경설정·PRE-SCAN·한/영/일) 및 Win32/DISM/Storage Sense 엔진 |
| `build_exe.py` | 빌더 | PyInstaller, Inno Setup 및 `SHA256SUMS.txt` 생성 파이썬 네이티브 빌더 |
| `build_exe.bat` | 빌더 | Windows 1-클릭 단일 포터블 EXE · ZIP · 인스톨러 · SHA256 자동 빌드 배치 |
| `version_info.txt` | 메타데이터 | Windows 탐색기 속성 '자세히' 탭 PE 리소스 정의 (`1.7.0.0`) |
| `installer.iss` | 인스톨러 | Inno Setup 6.x (`installed.marker`·설정 바로가기·언인스톨 시 스케줄러 자동 삭제) |
| `register_scheduler.bat` | 스케줄러 | 한/영/일 자동 감지 Windows 작업 스케줄러(`Daily`/`Weekly`/`Monthly`) 등록·삭제 스크립트 |
| `tests/test_disk_cleanup.py` | 테스트 | SemVer·다국어 키 일치·설정 저장·가드레일·드라이브/용량·빌더 무결성 자동 `unittest` |
| `app.ico` / `assets/app.ico` | 리소스 | 멀티 해상도 Windows 앱/인스톨러/바로가기 아이콘 |
| `LICENSE` | 라이선스 | MIT License (`Copyright (c) 2026 AhBiYout`) |
| `.github/workflows/release.yml` | CI/CD | 자동 `unittest` 게이트 + 3종 패키지 + `SHA256SUMS.txt` GitHub Actions 워크플로 |
| `docs/` | 가이드 | 상세 다국어 문서(`README.md`, `README_EN.md`, `README_JA.md`), 설치/빌드/보안/패치노트/로드맵 |
| `server.js` / `package.json` | 프리뷰 | `navigator.language` 자동 감지 및 동적 스크립트 주석 미리보기 경량 Node.js 서버 (포트 3000) |

---

## ⬇️ 다운로드 & 무인 설치

[GitHub Releases](https://github.com/AhBiYout-all/windows-disk-cleanup-builder/releases)에서 최신 배포 패키지와 무결성 체크섬을 내려받을 수 있습니다:
- `WindowsDiskCleanup_Setup_v1.7.0.exe` — Inno Setup 표준 설치 프로그램 (환경설정·스케줄러 통합 지원, 권장)
- `DiskCleanupAuto_v1.7.0.exe` — 설치 없이 안전 프리셋으로 자동 실행되는 단독 포터블 실행 파일
- `WindowsDiskCleanup_Portable_v1.7.0.zip` — 무설치 포터블 ZIP 패키지 (EXE · 다국어 스케줄러 · 라이선스 · 다국어 가이드 포함)
- `SHA256SUMS.txt` — 모든 배포 아티팩트의 SHA-256 무결성 검증 체크섬 파일

```cmd
:: 완전 무인 설치 (PC실/기업 일괄 배포용)
WindowsDiskCleanup_Setup_v1.7.0.exe /VERYSILENT /SUPPRESSMSGBOXES /NORESTART

:: 무인 제거 (방화벽 규칙 및 등록된 DiskCleanupAuto 예약 작업 자동 삭제)
"C:\Program Files\Windows Disk Cleanup Automation Builder\unins000.exe" /VERYSILENT /SUPPRESSMSGBOXES

:: SHA-256 무결성 검증 (PowerShell)
Get-FileHash .\WindowsDiskCleanup_Setup_v1.7.0.exe -Algorithm SHA256
```

---

## 🔨 빌드 방법 (Windows)

### 1. 단위 테스트 실행 (선택 사항)
```cmd
python -m unittest discover -s tests -v
```

### 2. 단일 실행 파일 (Portable EXE), 포터블 ZIP, 인스톨러 및 SHA256SUMS 일괄 빌드
```cmd
build_exe.bat
```
또는 Python 직접 실행:
```cmd
python build_exe.py
```
- 결과물:
  - `Release\DiskCleanupAuto_v1.7.0.exe` (무설치 단독 포터블 실행 파일)
  - `Release\WindowsDiskCleanup_Portable_v1.7.0.zip` (무설치 포터블 ZIP 패키지)
  - `Release\WindowsDiskCleanup_Setup_v1.7.0.exe` (Inno Setup 6 설치 환경에서 자동 생성)
  - `Release\SHA256SUMS.txt` (SHA-256 체크섬 파일)

### 3. Inno Setup 설치 프로그램 단독 패키징
Inno Setup 컴파일러(`ISCC.exe`)로 `installer.iss`를 직접 컴파일합니다:
```cmd
iscc installer.iss
```
- 결과물: `Output\WindowsDiskCleanup_Setup_v1.7.0.exe`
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
