# 📝 패치 노트 & 버전 변경 이력 (Patch Notes & Changelog)

모든 버전 변경 사항은 Semantic Versioning(MAJOR.MINOR.PATCH) 원칙에 따라 분류 및 기록됩니다.

---

## 🚀 [v1.7.0] - 2026-12-05 (MINOR Release)

### 🔀 포터블 안전 자동 / 설치 환경설정 듀얼 모드 · Win11 DISM & Storage Sense · 멀티 드라이브 · CI 검증 (`Phase 26` ~ `Phase 30`)
- **버전 마이너 승격 · 사용자 확인 후 셀프 업데이트 · 전체 파이프라인 동기화 (`Phase 30`)**:
  - 듀얼 런타임 모드·Windows 11 DISM/Storage Sense·멀티 드라이브 사전 용량 미리보기·`Windows.old` 감지 파일 목록 Safe-Guard·CI 단위 테스트 & `SHA256SUMS.txt` 무결성 체크섬을 공식 마이너 릴리스 **`v1.7.0` (`1.7.0.0`)**으로 승격하고, **사용자 확인 후 셀프 업데이트 구조**를 탑재했습니다.
  - 업데이트 모달에서 사용자가 **`⚡ 확인 및 자동 업데이트`**를 명시적으로 승인하면 신뢰할 수 있는 GitHub HTTPS 도메인 검증 → 실시간 진행률/취소 제어 다운로드 → `SHA256SUMS.txt` 해시 검증을 거쳐 **설치 모드(무인 Inno Setup 업그레이드)** 또는 **포터블 모드(분리형 배치 스왑 후 새 EXE 자동 재실행)**로 안전하게 업데이트됩니다.
  - 메인 실행 화면에 **`⏸ 일시중지` / `▶ 계속 진행` / `⏹ 중지`** 실행 제어 버튼을 추가해 `CleanupControl` 기반 단계별 일시정지, `cleanmgr.exe`/`Dism.exe` 즉시 중단 및 자동 종료 카운트다운 일시정지를 실시간으로 지원합니다.
  - **v1.7.0 심층 감사(Self-Reflection & Deep Audit) 수정 사항**:
    - 활성 자식 프로세스 트리(`_active_child_procs` + `taskkill /PID ... /T`) 추적 종료를 도입해 중지·설정 전환·창 닫기 시 `cleanmgr.exe`/`Dism.exe` 및 `Windows.old` 정리 도구(`takeown`/`icacls`/`rd`)가 잔류하지 않도록 수정했습니다.
    - `run_storage_sense_cleanup` 및 `force_purge_windows_old` 내부 루프·외부 도구 단계를 중단/일시중지 가능(`stop_check_cb`/`pause_wait_cb`)하게 전환했습니다.
    - 5단계 완료 카운트다운 중 `⏸ 일시중지` 상태에서 마우스 호버(`on_mouse_action`)로 창이 즉시 닫히던 UX 버그를 차단하고, `auto_close_sec=0` 설정 시 완료 배너 표시를 보장했습니다.
    - 포터블 셀프 업데이트 배치 스크립트에 `chcp 65001 >nul 2>&1`을 추가해 한글·일본어 사용자 폴더 경로 복사 실패를 방지하고, 설정 저장 시 사전 스캔 배너 실시간 갱신 및 `TestVersionConsistency` 자동 검증을 추가했습니다.
    - 환경설정 모달의 VolumeCaches 정리 항목 15종·작업 스케줄러 요일(`SUN`~`SAT`)을 한국어·영어·일본어로 완전 현지화하고, `--settings` 단독 실행 시에도 설정 창 상단에서 언어를 실시간 전환할 수 있도록 개선했습니다.
    - 환경설정(`드라이브 · 동작` 탭)에 **앱 실행 시 정리 시작 방식(`즉시 시작`, `10초 후 시작`, `30초 후 시작`, `1분 후 시작`)** 옵션을 추가했습니다. 지연 시간(`10·30·60초`)이 설정된 상태에서 앱이 시작되면 최상단 **자동 정리 시작 대기 팝업창**을 띄워 실시간 카운트다운·진행률 바·사전 용량 스캔 요약을 안내하며, 사용자가 `✖ 자동 실행 취소`(또는 `Esc`/닫기), `⏸ 일시중지`, `▶ 지금 바로 시작`, `⚙ 환경설정`으로 즉시 제어할 수 있습니다.
    - **최종 심층 감사 추가 수정**:
      - 사전 용량 스캔 중 일시중지/중지 클릭 시 중복 워커 실행 방지(`work_started` 선제 플래그화 및 스캔 직후 중단점 추가).
      - 설정 창 `저장 후 지금 실행` 시 모달 `grab_release()`·`destroy()` 완료 후 정리 워커를 시작하도록 순서 정규화 및 `auto_close_sec=0` 완료 배너 렌더링 보장.
      - 지연 시작 카운트다운 중 `⏸ 일시중지` 시 프로그레스바 위치 보존, 즉시 시작 시 언어 전환 문구 오표시 수정, `H:MM` 단일 자릿수 시간 포맷(`4:30` → `04:30`) 지원 및 업데이터 닫힘 시 백그라운드 스레드 예외 차단.
  - 배포 산출물: `WindowsDiskCleanup_Setup_v1.7.0.exe`, `DiskCleanupAuto_v1.7.0.exe`, `WindowsDiskCleanup_Portable_v1.7.0.zip`, `SHA256SUMS.txt`

- **다국어 스케줄러 · 제거 시 예약 작업 자동 삭제 · CI 단위 테스트 & SHA256 (`Phase 29`)**:
  - `register_scheduler.bat`를 한국어·영어·일본어 OS 로케일 자동 감지형으로 재설계하고 `/LANG:ko|en|ja`, `/DELETE`, `/SILENT`, 대화형 주기 선택(매일/매주/매월) 및 `--installed` 마커 인식을 추가했습니다.
  - `installer.iss` `[UninstallRun]` 섹션에 `DelSchTask` (`{sys}\schtasks.exe /delete /tn "DiskCleanupAuto" /f`) 및 `[UninstallDelete]` `installed.marker` 정리를 추가해 프로그램 제거 시 예약 작업이 고아 상태로 남지 않도록 개선했습니다.
  - `tests/test_disk_cleanup.py` 자동 단위 테스트 스위트를 신설해 CI(`.github/workflows/release.yml`) 빌드 전 품질 게이트로 연동하고, 로컬 빌더(`build_exe.py`, `build_exe.bat`) 및 GitHub Actions에서 `SHA256SUMS.txt` 해시 파일을 자동 생성합니다.

- **포터블 안전 자동 모드 vs 설치(Installed) 환경설정 + 스케줄러 통합 (`Phase 28`)**:
  - **포터블 모드 (Zero-Footprint)**: 설정 파일을 기록하지 않고 안전성이 검증된 기본 프리셋(VolumeCaches, 멀티 드라이브 휴지통, DISM 컴포넌트 정리, Storage Sense, `Windows.old` Safe-Guard 건너뛰기)을 자동으로 진행합니다.
  - **설치(Installed) 모드**: `{app}\installed.marker`, `unins000.exe` 또는 `--installed`/`--settings` 인자를 자동 감지해 `%ProgramData%\DiskCleanupAuto\config.json`(`%LOCALAPPDATA%` 폴백)에 저장된 설정으로 즉시 자동 실행하며, 헤더 `⚙ 환경설정` 버튼 및 시작 메뉴 `환경설정` 바로가기를 제공합니다.
  - 3탭 환경설정 창(`정리 항목`, `드라이브 & 동작`, `예약 스케줄러`)에서 VolumeCaches 개별 체크, 휴지통/DISM/Storage Sense/`Windows.old` 온오프, 드라이브 범위(`전체 고정 드라이브` / `시스템 드라이브만`), 자동 닫기 대기 시간(`0~30초`), 알림음/업데이트 확인 및 `schtasks` 기반 매일·매주·매월 예약 작업을 원클릭으로 관리합니다.

- **`Windows.old` 개인 파일 감지 목록 UI 추가 & 안전 건너뛰기 유지 (`Phase 27`)**:
  - `scan_windows_old_safety()`를 `(has_user_data, total_count, sample_paths)` 구조로 확장해 개인 파일 발견 시 **자동 건너뛰기를 100% 유지**하면서, 화면에 `"🔍 감지된 파일 목록 보기 ({count}건)"` 버튼과 스크롤 모달 창(`show_safeguard_files_dialog()`, 최대 15건 샘플 경로 표시 + 카운트다운 유예 보호)을 추가했습니다.

- **Windows 11 Storage Sense / DISM `/StartComponentCleanup` & 멀티 드라이브 사전 용량 미리보기 (`Phase 26`)**:
  - System32 `Dism.exe /Online /Cleanup-Image /StartComponentCleanup /Quiet`로 WinSxS 구버전 컴포넌트 캐시를 정리하고, Windows 11 Storage Sense `SilentCleanup` 예약 작업 및 배달 최적화(`DeliveryOptimization\Cache`)·시스템 임시 캐시를 추가 정리합니다.
  - Win32 `GetLogicalDrives` + `GetDriveTypeW`(`DRIVE_FIXED`) 및 `SHQueryRecycleBinW`를 결합하여 정리 시작 전 드라이브별(예: `C:`, `D:`) 예상 확보 용량(GB)을 사전 스캔·표시하고, 선택한 고정 드라이브 전체에서 휴지통 비우기 및 전후 여유 공간 합산을 수행합니다.

---

## 🚀 [v1.6.0] - 2026-11-24 (MINOR Release)

### 🌐 다국어 실시간 전환 · 6단계 클린 재설치 · System32 보안/UX 고도화 (`Phase 18` ~ `Phase 25`)
- **버전 마이너 승격 및 전체 파이프라인 동기화 (`Phase 25`)**:
  - 누적된 다국어 지원·포터블 ZIP 배포·Inno Setup 6단계 클린 재설치·5차 심층 감사 보안/UX 개선을 공식 마이너 릴리스 **`v1.6.0` (`1.6.0.0`)**으로 승격하여 GitHub Releases 자동 업데이트 비교(`parse_semver`) 및 PE 파일 속성/제어판 버전을 완벽히 일치시켰습니다.
  - 배포 산출물: `WindowsDiskCleanup_Setup_v1.6.0.exe`, `DiskCleanupAuto_v1.6.0.exe`, `WindowsDiskCleanup_Portable_v1.6.0.zip`

- **5차 기능·보안·UX 심층 감사 및 오류 수정 (`Phase 24`)**:
  - **System32 절대 경로 강제 실행(`_sys32_exe` / `{sys}\netsh.exe`)**: CWD 바이너리 하이재킹(Binary Planting)을 원천 차단하기 위해 `cleanmgr.exe`, `taskkill.exe`, `takeown.exe`, `icacls.exe`, `attrib.exe`, `cmd.exe` 및 Inno Setup 방화벽 등록 `netsh.exe`를 System32 절대 경로로 호출하도록 강화하고, `[UninstallRun]`에 고유 `RunOnceId`(`DelFwBase`, `DelFwVer`) 및 `RemoveQuotes(InstallLocation)` 정규화를 적용했습니다.
  - **창 최소화 시 모달 오프스크린 클램핑 방어**: `show_update_dialog()`가 부모 창 최소화 상태(`-32000, -32000`)에서 화면 밖으로 이탈하지 않도록 `root.state() == "iconic"` 감지 및 `winfo_vrootwidth`/`winfo_vrootheight` 경계 클램핑을 적용했습니다.
  - **콤보박스 드롭다운(`popdown`) 및 1.2초 오클릭 유예 보호**: 작업 완료 후 언어 콤보박스 목록(`ttk::combobox::PopdownWindow`) 클릭 또는 언어 전환 직후 1.2초(`_last_ui_interaction`) 내에는 자동 종료 제스처가 오작동하지 않도록 보호했습니다.
  - **포터블 ZIP POSIX 아카이브 경로 및 웹 프리뷰 클립보드 안정화**: `build_exe.py` ZIP 엔트리 경로의 POSIX 구분자 정규화 및 `server.js` `document.execCommand("copy")` 반환값 검증을 추가했습니다.

- **4차 기능·인스톨러·배치 심층 감사 및 오류 수정 (`Phase 23`)**:
  - **Inno Setup 강제 종료/언인스톨러 파싱/커스텀 경로 완전 정리**: 기존 앱 종료 대상에 `DiskCleanupAuto*.exe` 와일드카드 및 포터블 프로세스를 포함하고, `ExtractUninstExePath()`로 `UninstallString` 인자를 정밀 분리하며, 커스텀 `/DIR` 설치 경로까지 `ForceVerifiedDir` 로직으로 잔여 파일 없이 제거합니다.
  - **`Windows.old` 한/영/일 안전 가드레일 확장**: `scan_windows_old_safety()` 검사 대상 폴더에 한국어·영어·일본어 표준 사용자 폴더(`Desktop`/`바탕 화면`/`デスクトップ`, `Documents`/`문서`, `Downloads`/`다운로드`, `Pictures`/`사진`, `Videos`/`동영상`, `Music`/`음악`, `OneDrive`, `Favorites`/`즐겨찾기` 등)를 포괄 반영했습니다.
  - **GitHub JSON Null 안전 처리 & 웹/배치 견고성 강화**: 업데이트 API의 `null` 필드(`tag_name`, `html_url`, `body`) 안전 처리, `header_frame`/`footer_frame`/구분선 인터랙티브 보호 확장, `build_exe.bat` PowerShell `$env:PORTABLE_STAGE`/`$env:RELEASE_DIR` 안전 인자 전달을 구현했습니다.

- **3차 기능 심층 감사 & UI/프로세스 보강 (`Phase 22`)**:
  - **업데이트 모달 레이아웃 및 단축키 수정**: `btn_frame`을 `side="bottom"`으로 우선 배치해 릴리스 노트 길이에 따른 버튼 잘림(Clipping)을 해결하고, 140자 노트 요약 제한, `<Escape>` 닫기 및 화면 중앙 정렬을 적용했습니다.
  - **Win32 `EnumWindows` 콜백 캐싱 & 서브프로세스 보안 강화**: `_WNDENUMPROC` 모듈 단위 캐싱으로 장시간 감시 시 콜백 객체 누수를 차단하고, `WM_CLOSE` 후 `proc.wait(timeout=0.5)` 유예 및 `subprocess.list2cmdline`, `taskkill` 5초 타임아웃, `shell=False`(`["cmd.exe", "/c", "rd", "/s", "/q", target_dir]`) 전환을 완료했습니다.
  - **정리 진행 1~4단계 실시간 언어 전환**: 작업 진행 중(`active_ui_state` / `update_ui_keyed`) 언어를 바꿔도 단계별 상태·메모리/용량 문구가 즉시 선택한 언어로 갱신됩니다.

- **2차 인스톨러·배치·빌더 심층 감사 수정 (`Phase 21`)**:
  - **Inno Setup `unins000.exe` 자식 언인스톨러 대기**: `_iu14D2N.tmp` 등 언인스톨러 자식 프로세스 종료까지 최대 30초 폴링 대기하여 파일 잠금 충돌을 방지했습니다.
  - **`build_exe.bat` 7단계 오탈자·오류 처리 & GUI 완료 상태 재렌더링**: `[6/7]` `errorlevel` 분기 오류 및 읽기 전용 속성 덮어쓰기 실패를 수정하고, 정리 완료 화면에서 언어 변경 시 결과 배너와 카운트다운 문구가 실시간 재렌더링되도록 개선했습니다.

- **1차 기능 심층 감사 & 런타임 안전성/UX 수정 (`Phase 20`)**:
  - **`cleanmgr` 조기 종료 리셋 & 안전 경로 처리**: `cleanmgr.exe` 실행 실패 시 상태 리셋을 보장하고, 하드코딩된 `C:\` 대신 동적 `SystemDrive` 참조 및 `\\?\` 260자 초과(MAX_PATH) 경로 삭제 지원을 추가했습니다.
  - **업데이트 팝업·링크/콤보박스 자동 종료 보호 & 클립보드 폴백**: 업데이트 팝업 열림 중이거나 링크/콤보박스 조작 시 완료 화면 자동 종료가 중단되도록 보호하고, 웹 UI HTTPS/HTTP 환경 클립보드 복사 폴백을 보강했습니다.

- **포터블 ZIP 추가 & 빌더/인스톨러 레이스 수정 (`Phase 19`)**:
  - `WindowsDiskCleanup_Portable_v1.6.0.zip` 자동 패키징 체계를 구축하고, `build_exe.bat` 지연 확장(`!VAR!`) 버그 및 `build_exe.py`·`installer.iss`·GUI Win32 초기화 레이스 컨디션을 수정했습니다.

- **시스템 로케일 자동 감지 & 한/영/일 다국어 지원 (`Phase 18`)**:
  - Windows `GetUserDefaultUILanguage` 및 브라우저 `navigator.language` 기반 자동 로케일 감지와 런타임 한/영/일(`ko`/`en`/`ja`) 실시간 전환, 다국어 문서(`README_EN.md`, `README_JA.md`) 및 인스톨러 다국어(`[Languages]`) 체계를 완성했습니다.

---

## 🚀 [v1.5.0] - 2026-11-23 (MINOR Release)

### 🚀 Added & Architectural Breakthrough (Windows 11 24H2/26H1 Windows.old 강제 권한 탈취 및 완전 소거 루틴)
- **Windows 11 최신 업데이트 C:\Windows.old 미삭제 버그 완벽 해결**:
  - Windows 11 24H2 / 26H1 및 체크포인트 누적 업데이트(Checkpoint Cumulative Update) 환경에서 마이크로소프트의 cleanmgr.exe 공식 기능 중단(Deprecated)과 8.63GB 캐시 표시 버그, TrustedInstaller 및 SYSTEM 계정의 독점 핸들 락으로 인해 기존 cleanmgr 및 이전 설치 정리 기능으로 C:\Windows.old가 지워지지 않던 문제를 완벽 해결.
- **3단계 NTFS 권한 탈취 & 잠금 해제 강제 소거 파이프라인 탑재**:
  - **1단계: `takeown` 강제 소거권 획득**: `takeown /F "C:\Windows.old" /A /R /D Y` 명령으로 TrustedInstaller에 묶여 있던 디렉터리 및 하위 트리의 모든 NTFS 소유권을 로컬 관리자(Administrators) 그룹으로 강제 양도.
  - **2단계: `icacls` 완전 제어권 상속 주입**: `icacls "C:\Windows.old" /grant *S-1-5-32-544:F /T /C /Q` 명령을 통해 Administrators 그룹에 모든 파일/디렉터리에 대한 Full Control(F) 권한을 상속 주입하여 접근 거부(Access Denied) 및 WinError 5 원천 차단.
  - **3단계: 파일 속성 해제 및 완전 소거**: `attrib -r -a -s -h`로 읽기 전용/시스템 잠금을 해제하고 `rd /s /q` 및 파이썬 `shutil.rmtree`를 연쇄 호출하여 C:\Windows.old를 100% 영구 삭제 (15~40GB 이상의 대규모 C: 여유 공간 즉시 확보).
- **데이터 유실 방지: 사용자 개인 문서 안전 가드레일 (Safe-Guard)**:
  - 사용자가 업그레이드 전 바탕 화면, 다운로드, 내 문서 등에 미처 백업하지 못한 중요한 개인 파일이 `C:\Windows.old\Users` 경로에 남아있는지 사전 스캔(`scan_windows_old_safety`).
  - 개인 파일이 발견되면 사용자 동의 없는 일방적 삭제를 안전하게 건너뛰고 안내를 출력하는 안전 보호막 기능 기본 내장 (자동 스캔 가드레일).
- **VolumeCaches `Previous Installations` (이전 Windows 설치) 공식 항목 추가**:
  - `disk_cleanup_gui.py`의 `CLEANUP_ITEMS` 목록 최상단에 `Previous Installations` 항목을 정식 등록하여 자동 정리 대상에 포함.
- **순수 데스크톱 저장소 정비 및 핵심 파일 관리 체계 확립 (`Phase 13`)**:
  - **불필요한 프론트엔드 부산물 제거**: 웹 빌드 아티팩트(`node_modules/`, `dist/` 등) 및 중복 스테이징 폴더를 정리하고, 실제 컴파일 및 Inno Setup 패키징에 필요한 핵심 파일만 저장소 루트에서 직접 관리.
  - **`.gitignore` 기반 보안 배제**: 로컬 전용 스크립트(`git_push.bat`, `*.ps1`), `.env*`, 빌드 임시 산출물(`Release/`, `Output/`, `release_artifacts/`, `__pycache__/`)을 원격 추적에서 원천 제외.
- **GitHub Actions 워크플로 트리거 개편 및 단일 통합 릴리스 (`Phase 14` & `Phase 15`)**:
  - **멀티 트리거 탑재**: `push.branches: [main, master]`, `push.tags: ['v*.*.*']`, `workflow_dispatch`를 모두 지원하여 일반 커밋 푸시, 태그 푸시, 수동 실행 시 즉시 빌드 검증.
  - **단일 통합 Windows 파이프라인 (`build-and-release`)**: `windows-latest` 러너에서 PyInstaller(`--onefile` & `--onedir`) 및 Inno Setup(`ISCC.exe`)을 순차 실행하고 `--onefile` 결과물을 사전에 분리하여 패키징 충돌을 방지.
  - **표준 인스톨러 + 포터블 EXE + 포터블 ZIP 동시 배포**: GitHub Releases에 `WindowsDiskCleanup_Setup_v1.5.0.exe`, `DiskCleanupAuto_v1.5.0.exe`, `WindowsDiskCleanup_Portable_v1.5.0.zip`(스케줄러/라이선스/다국어 문서 동봉)을 함께 첨부.
  - **MIT 라이선스 및 단독 저작권 표준화**: 루트 `LICENSE` 파일(MIT License) 생성 및 모든 소스/리소스/문서의 저작권을 `Copyright (c) 2026 AhBiYout. All rights reserved.`로 통일.


- **고화질 앱/인스톨러/바로가기 전용 아이콘(app.ico) 시스템 전면 도입 (Phase 16)**:
  - **Windows 표준 멀티 해상도 아이콘 구축**: 1024x1024 마스터 그래픽 자산(icon.png)을 기반으로 고해상도 무손실 app.ico 및 assets/app.ico 자동 생성 및 번들링.
  - **PyInstaller 바이너리 임베드**: 단독 포터블 실행 파일(DiskCleanupAuto_v1.5.0.exe) 및 Onedir 패키지 자체의 PE 리소스 아이콘으로 공식 임베드.
  - **Tkinter GUI 및 트레이/작업표시줄 런타임 연동**: 앱 실행 시 화면 상단 윈도우 및 작업표시줄에 해당 아이콘이 선명하게 표시되도록 root.iconbitmap 동적 로더 탑재.
  - **Inno Setup 인스톨러 패키징 연동**: 설치 파일(SetupIconFile), 제어판 등록 아이콘(UninstallDisplayIcon), 시작 메뉴 및 바탕화면 바로가기(IconFilename)에 모두 고화질 아이콘 경로를 명시하여 윈도우 기본 아이콘으로 대체되는 현상 원천 해결.

- **원클릭 인스톨러 자동 컴파일 및 제어판 정식 등록 체계 고도화 (Phase 17)**:
  - **build_exe.bat 원클릭 인스톨러 생성기 통합**: 로컬 환경에 설치된 Inno Setup 6 컴파일러(ISCC.exe)를 자동 감지하여, 단독 실행 파일 빌드 직후 WindowsDiskCleanup_Setup_v1.5.0.exe 인스톨러까지 Release 폴더에 일괄 자동 생성.
  - **인스톨러 소스 코드 누출 방지 슬림화**: 설치 대상 PC의 Program Files 폴더에 불필요한 개발용 파이썬 원본 소스(disk_cleanup_gui.py) 및 버전 텍스트(version_info.txt)를 배포 목록에서 영구 제외하여 보안 및 무결성 강화.
  - **Inno Setup 구문 안정성 및 등록 정보 정규화**: [Files] 섹션 선언 누락 버그 및 역슬래시 에스케이프 결함 해결, Windows 프로그램 추가/제거 및 설치된 앱에 정식 제품명과 고화질 아이콘으로 정상 등록되도록 구성 완비.
  - **PE 메타데이터 등록 상표(LegalTrademarks) 표준화**: 파일 속성 자세히 탭의 등록 상표 항목을 AhBiYout으로 통일 적용.

---

## 🚀 [v1.4.0] - 2026-09-07 (MINOR Release)

### 🚀 Added & Architectural Overhaul (정밀 Wait-For-Completion 모니터링 엔진 & 무인 컴퓨터실 자동화 파이프라인)
- **Win32 커널 동기화 기반 `cleanmgr.exe` 정밀 감시 엔진 (`WaitForSingleObject`)**:
  - 기존 0.2~0.3초 단순 폴링(`proc.poll()`) 방식을 전면 개편하여, `kernel32.OpenProcess(SYNCHRONIZE)`로 프로세스 핸들을 획득하고 `WaitForSingleObject`를 통한 커널 이벤트 동기화 체계 구축.
  - CPU 점유율 0%를 유지하면서 cleanmgr 프로세스가 종료되는 순간 나노초 단위로 즉각 반응.
- **cleanmgr 소유 창 핸들(HWND) 라이프사이클 실시간 후킹 (`EnumWindows`)**:
  - `user32.EnumWindows` 콜백을 통해 cleanmgr 프로세스에 속한 윈도우 창 핸들(HWND) 목록을 실시간 열거 및 감시.
  - `user32.IsWindowVisible(hwnd)`를 후킹하여 정리 다이얼로그가 화면에 떠 있다가 작업 완료로 닫히는(Window Destroyed / Invisible) 순간을 정밀하게 포착.
- **작업 완료 후 백그라운드 지연 잔류(Hang) 방어 및 즉각적 자원 해제**:
  - 창이 닫혔음에도 Windows COM/OLE 언로드 대기 등으로 프로세스가 2.5초 이상 지연 잔류할 때, 유휴 창에 `WM_CLOSE(0x0010)`를 전송하고 프로세스를 즉각 정상 해제(`proc.terminate()`).
  - `kernel32.CloseHandle(h_process)`로 OS 레벨의 커널 핸들을 안전하게 반환하여 핸들 누수 원천 차단.
- **컴퓨터실 및 대량 무인 실행(Unattended Multi-PC) 최적화 파이프라인**:
  - **주기적 쉘 새로고침 워커 (`start_periodic_shell_refresher`)**: 사용자가 마우스를 움직이지 못하는 컴퓨터실 원격 일괄 배포 환경에서도 2초 주기로 백그라운드 데몬 스레드가 Windows Shell과 데스크톱을 자동 갱신.
  - **가상 트레이 스위프 (`sweep_tray_ghost_icons`)**: Windows 작업 표시줄 알림 영역(`ToolbarWindow32`) 및 보조 트레이의 모든 툴바 좌표에 가상 마우스 이동(`WM_MOUSEMOVE`) 신호를 전송하여, 마우스 접촉 없이도 Explorer가 스스로 죽은 트레이 아이콘과 고스트 창을 폐기하도록 유도.
  - **집중 3연속 스위프 & 100% 무인 자동 종료**: 작업 종료 즉시 0.3초 간격으로 3회 연속 쉘/트레이 스위프를 발사하여 잔상을 완전 소멸시키고, 5초 카운트다운 후 마우스 조작이 없어도 `os._exit(0)`로 안전하게 자동 종료.
- **인터랙티브 UX & 디스크 공간 실시간 분석 탑재**:
  - **C: 드라이브 여유 공간 실시간 계산 및 확보량 안내**: 정리 전/후 `kernel32.GetDiskFreeSpaceExW` API로 여유 용량을 정밀 측정하여 `💾 여유 공간 +X.XX GB 확보` 메시지 표시.
  - **마우스 호버 즉시 닫기 제스처**: 정리 완료 후 마우스 커서를 창 위로 슥 올리거나 클릭 시 X 버튼 조준 없이 즉시 창 닫기 및 프로세스 완전 정리.
  - **시스템 완료 알림음**: `winsound.MessageBeep`을 통한 정리 완료 알림.
- **Windows PE 파일 속성 [자세히] 메타데이터 리소스(`version_info.txt`) 버전 연동 자동 업데이트 엔진**:
  - `VS_VERSIONINFO` 구조체(`filevers`, `prodvers`, `FileVersion`, `ProductVersion`, `OriginalFilename`)를 `CURRENT_VERSION`에 연동하여 단일 소스 기반으로 자동 계산.
  - `build_exe.py` 및 빌드 스크립트 실행 시 기존 `version_info.txt`가 없거나 버전이 일치하지 않을 경우 최신 버전(`v1.4.0` / `1.4.0.0`)으로 자동 갱신(Auto-Sync)하도록 구현.
  - 웹 UI 설정 패널(ConfigPanel) 및 파일 속성 미리보기 박스에서도 버전 및 원본 파일 이름이 반응형으로 자동 동기화되도록 연계.

---

## 🛠️ [v1.3.4] - 2026-08-29 (PATCH Release)

### 🚀 Added & Improved (.bat 자동 빌드 스크립트 순차 파이프라인 및 Windows CRLF 포맷 완벽 지원)
- **Windows (CRLF) 개행 형식 강제 보장**:
  - 배치 파일(`.bat`) 및 스크립트 다운로드/복사 시 Unix LF(`\n`)로 인한 `cmd.exe` 구문 파싱 충돌을 방지하도록 Windows 표준 CRLF(`\r\n`) 변환을 적용.
- **순차 실행 방식(Sequential Pipeline) 기반 경로 고정 (경로 꼬임 방지)**:
  - 배치 파일 시작 즉시 `setlocal EnableExtensions EnableDelayedExpansion` 및 `cd /d "%~dp0"`를 실행하여 UAC 관리자 권한 상승이나 외부 디렉토리 호출 시 작업 디렉토리가 `C:\Windows\System32` 등으로 변경되는 현상 원천 차단.
  - `%SCRIPT_DIR%`, `%RELEASE_DIR%`, `%DIST_DIR%`, `%BUILD_DIR%` 등 모든 작업 경로를 스크립트 절대 위치 기반으로 격리.
  - `[1/6]` Python 환경 탐색 → `[2/6]` PyInstaller 준비 → `[3/6]` 소스 파일 탐색 → `[4/6]` EXE 컴파일 → `[5/6]` Release 폴더 안전 배치 → `[6/6]` 캐시 정리 및 완료 보고의 6단계 순차 실행 체계 구축.
  - 각 단계별 실패 시 즉시 에러 보고 및 안전 종료(`pause && exit /b 1`) 처리.
- **프로젝트 루트 `build_exe.bat` 파일 기본 탑재**:
  - 저장소를 로컬로 받거나 ZIP 압축 해제 시 더블 클릭만으로 즉시 순차 빌드가 가능한 `build_exe.bat`을 CRLF 형식으로 생성.

### 🐛 Fixed (화면 해상도별 윈도우 작업창 겹침 방지 및 앱 창 상단 배치 개선)
- **앱 실행 창 위치 상단 최적화 (Top 22% Golden Ratio)**:
  - 기존 기하학적 정중앙(`(ScreenHeight - Height) // 2`) 배치로 인해 저해상도 모니터나 노트북, 작업 중인 다른 윈도우 창 및 하단 작업표시줄에 앱 화면이 가려지던 현상 해결.
  - 모니터 해상도에 맞춰 화면 수평 중앙(`X`), 상단 약 22% 지점(`Y = max(40, (screen_h - win_h) * 0.22)`)으로 실행 위치를 상향 조정하여 작업창 간섭을 완벽 차단.
- **실행 즉시 전면 활성화 (Topmost & Lift)**:
  - 앱 구동 시 다른 작업창 뒤로 숨겨지지 않도록 `root.lift()` 및 초기 포커스 강제 활성화 적용.

---

## 🛠️ [v1.3.3] - 2026-08-29 (PATCH Release)

### 🐛 Fixed (대용량 윈도우 업데이트 정리 조기 종료 및 작업 취소 버그 수정)
- **Windows 업데이트 정리(`Update Cleanup`) 조기 프로세스 종료 결함 해결**:
  - 기존 25초 인위적 컷오프 타임아웃을 제거하고, `cleanmgr.exe`와 Windows 서비스 스택(`DismHost.exe`, `TiWorker.exe`)이 대용량 컴포넌트 저장소(WinSxS) 패키지 압축 및 삭제 작업을 완전히 끝낼 때까지(`proc.poll()`) 안전하게 대기하도록 전면 개선.
  - 디스크 정리 도중 프로세스가 조기 강제 종료되어 후속 볼륨 캐시 항목(임시 파일, 휴지통 등)이 연쇄 취소되던 문제를 완벽 차단.
- **실시간 사실 기반 진행 안내 및 분/초 단위 타이머 포맷 지원**:
  - 임의의 시간 추측성 문구를 배제하고, 실제 선택된 항목 개수와 Windows cleanmgr.exe 백그라운드 엔진의 실제 동작 상태를 사실 그대로 안내하도록 개선.
  - 소요 시간 표시 시 60초 이상일 경우 `X분 X.X초` 형태로 가독성 있게 자동 변환.
- **안전 최대 상한선 1800초(30분) 설정**:
  - Windows 시스템 서비스 데드락 등 극단적인 예외 상황을 방어하기 위한 안전 타임아웃 상한선을 30분으로 현실화.

---

## 🛠️ [v1.3.2] - 2026-08-19 (PATCH Release)

### 🐛 Fixed (오류 수정 및 안정성 개선)
- **Python 3.12/3.13 `SyntaxWarning: invalid escape sequence` 오류 패치**:
  - 생성되는 모든 파이썬 스크립트내 레지스트리 경로 문자열을 raw string (`r"..."`, `r"""..."""`) 처리하여 최신 파이썬 3.12+ 컴파일 시 가스 및 이스케이프 경고 방지.
- **PyInstaller 자동 빌드 스크립트 `액세스가 거부되었습니다` (Access Denied) 예외 처리**:
  - `Release\` 폴더로 파일 이동 시 이전 EXE 프로세스가 실행 중이거나 파일이 잠겨 있을 때 발생하는 `move` 명령 오류를 예방하도록 잔류 프로세스 종료(`taskkill`), 파일 속성 해제(`attrib -r`), 복사(`copy /y`) 및 폴백 메커니즘 구축.

---

## 🛠️ [v1.3.1] - 2026-08-19 (PATCH Release)

### 🚀 Added & Improved (자동 빌드 스크립트 결과물 버저닝 추가)
- **PyInstaller 자동 빌드 스크립트(`build_exe.bat`) EXE 출력 파일명 버저닝 연동**:
  - `build_exe.bat` 실행 시 생성되는 최종 포터블 EXE 파일명 끝에 현재 패치 노트 버전이 자동으로 접미사로 결합되도록 개선 (`DiskCleanupAuto_v1.3.1.exe`).
  - `src/version.ts` 단일 모듈을 통한 전역 시맨틱 버저닝 동기화 체계 구축.

---

## 🚀 [v1.3.0] - 2026-08-19 (MINOR Release)

### ⚡ Performance & Fixed (성능 개선 및 완료 시점 감지 감도 향상)
- **`cleanmgr.exe` 완료 시점 초고속 감지 알고리즘 (0.2초 반응속도)**:
  - 기존 180초 대기 방식에서 `0.2초` 간격의 비동기 상태 폴링(`proc.poll()`) 루프로 개편하여 `cleanmgr.exe` 종료 즉시 0.2초 이내에 완료 단계로 진입.
  - 디스크 정리 작업이 실제로 끝난 후 유휴 RPC/COM 상태로 방치되는 문제를 해결하기 위해 25초 유휴 타임아웃 컷오프 세이프가드 적용.

### 🚀 Added (새로운 기능)
- **작업 진행 시간 및 총 소요 시간 실시간 표시**:
  - Tkinter GUI 화면에서 작업 2단계 진행 시 `⏱️ XX.X초 경과`를 실시간(초 단위)으로 동적 표시.
  - 작업 완료 시 전체 소요 시간(`총 소요 시간: XX.X초`)을 집계하여 안내 메세지 및 로그에 명시.
  - CLI, Silent, Deep 스크립트 모드에서도 진행 시간 로그 실시간 출력 기능 추가.

---

## 🚀 [v1.2.0] - 2026-08-19 (MINOR Release)

### 🚀 Added (새로운 기능)
- **개발자 공식 브랜딩 지원**:
  - 개발자명(`AhBiYout`), 공식 Google 블로그(`https://ahbiyoutvibe.blogspot.com/`), GitHub 저장소(`https://github.com/AhBiYout-all/windows-disk-cleanup-builder`) 정보 추가.
  - Tkinter GUI 상단 서명 배지 및 하단 클릭 가능한 웹 브라우저 바로가기 버튼 탑재.
- **백그라운드 프로세스 완벽 강제 종료 메커니즘**:
  - `kill_lingering_cleanmgr()` 함수 구현 (`taskkill /F /IM cleanmgr.exe /T` 내장).
  - 작업 완료 및 카운트다운 후 파이썬 프로세스를 즉시 탈출시키는 `os._exit(0)` 추가.
  - Tkinter 창 닫기(`WM_DELETE_WINDOW`) 프로토콜 이벤트에 강제 프로세스 정리 연동.

### 🐛 Fixed (버그 수정)
- **`cleanmgr.exe` 잔류 및 앱 자동종료 불가능 현상 해결**:
  - Windows 디스크 공간 정리 관리자가 작업을 마친 후에도 유휴 RPC/COM 상태로 백그라운드에 남아 앱이 자동 종료되지 않던 현상을 완벽 수정.
  - `subprocess.run` 블로킹 방식에서 `subprocess.Popen` + `proc.wait(timeout=180)` 비동기 타임아웃 모니터링 방식으로 개편.

---

## 🛠️ [v1.1.1] - 2026-08-19 (PATCH Release)

### 🐛 Fixed (버그 수정)
- **`build_exe.bat` 실행 시 1, 2단계 창 즉시 닫힘 현상 수정**:
  - Windows Batch 문법에서 `if (...)` 블록 내부 괄호 중첩 및 `pip`, `pyinstaller` 직접 호출 시 배치 스크립트 프로세스가 중단되는 문제 수정.
  - 외부 명령어 호출 시 `call` 키워드 필수 적용 및 `GOTO` 라벨 기반 제어 흐름으로 배치 파일 구조 재작성.
- **PyInstaller 패키지명 대소문자 모듈 로딩 수정**:
  - `python -m PyInstaller` 호출 시 일부 환경에서 발생하던 `No module named PyInstaller` 오류를 수습하기 위해 `pyinstaller` CLI 및 `python -m pyinstaller` 폴백 로직 내장.
- **배치 파일 인코딩 및 UTF-8 BOM 호환성 개선**:
  - Windows CMD 환경에서 한글 깨짐 및 실행 오류 방지를 위해 `chcp 65001` 적용 및 구문 정제.

---

## 🌟 [v1.1.0] - 2026-08-19 (MINOR Release)

### 🚀 Added (새로운 기능)
- **PyInstaller 자동 포터블 단일 EXE 빌더 (`build_exe.bat`) 추가**:
  - 파이썬 환경 검사, PyInstaller 자동 설치, ICON 자동 연결, UPX 압축 및 단일 독립 실행 파일(`DiskCleanupAuto.exe`) 생성 파이프라인 탑재.
- **Tkinter 기반 GUI 스크립트 모드 (`python_gui`) 추가**:
  - 프로그레스바, 단계별 상태 메시지, 자동 카운트다운 및 예외 처리 GUI 구현.
- **실행 모드 다변화**:
  - GUI 모드, CLI 모드, Silent 스케줄러 모드, Deep Clean 모드, PowerShell 모드, Batch 모드 생성 기능 추가.

---

## 🎉 [v1.0.0] - 2026-08-19 (MAJOR Initial Release)

### 🚀 Added (초기 릴리스)
- **Windows `cleanmgr` & `winreg` 자동화 코어 엔진**:
  - `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\VolumeCaches` 레지스트리 키 제어.
  - `StateFlags0001` (SAGESET/SAGERUN) 자동 등록 로직 구현.
  - UAC 관리자 권한 자동 승격 (`IsUserAnAdmin`, `ShellExecuteW("runas")`) 내장.
  - 웹 기반 스크립트 빌더 UI, 미리보기 및 동작 시뮬레이터(Simulator Modal) 탑재.
