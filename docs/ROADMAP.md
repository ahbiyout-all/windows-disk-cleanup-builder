# 📋 개발 로드맵 및 구현 현황 (Roadmap & Status)

본 문서는 **Windows Disk Cleanup Automation Builder**의 기능별 개발 로드맵, 구현 상태 및 향후 계획을 추적합니다.

---

## 🎯 전체 개발 로드맵 진행 현황

| 단계 | 항목 | 상태 | 완료 버전 | 설명 |
| :--- | :--- | :---: | :---: | :--- |
| **Phase 1** | Windows cleanmgr 코어 엔진 | ✅ 완료 | `v1.0.0` | SAGESET/SAGERUN 레지스트리 조작 및 기본 자동화 |
| **Phase 2** | 멀티 스크립트 & GUI 빌더 | ✅ 완료 | `v1.1.0` | Tkinter GUI, CLI, Silent, PowerShell, Batch 지원 |
| **Phase 3** | 프로세스 잔류 방어 및 브랜딩 | ✅ 완료 | `v1.2.0` | taskkill + os._exit(0), 공식 브랜딩 연동 |
| **Phase 4** | 초고속 완료 감지 & 타이머 | ✅ 완료 | `v1.3.0` | 0.2초 반응 루프, 분/초 실시간 타이머 |
| **Phase 5** | 자동 빌드 스크립트 버저닝 연동 | ✅ 완료 | `v1.3.1` | `build_exe.bat` 결과물 파일명 버전 접미사 결합 |
| **Phase 6** | 경로 격리 및 화면 상단 배치 | ✅ 완료 | `v1.3.4` | Top 22% 골든 레이시오 배치, CRLF 개행 강제 |
| **Phase 7** | Win32 커널 동기화 & 트레이 스위프 | ✅ 완료 | `v1.4.0` | WaitForSingleObject, HWND 후킹, 무인 트레이 스위프 |
| **Phase 8** | Windows 11 Windows.old 강제 소거 | ✅ 완료 | `v1.5.0` | takeown + icacls + rmtree, Users 가드레일 |
| **Phase 9** | Inno Setup 안전 설치 & 클린 재설치 | ✅ 완료 | `v1.5.0` | 강제종료→기존 앱 완전 제거 후 설치→라이선스→바탕화면 체크→앱 실행, 방화벽 등록 |
| **Phase 10** | GitHub Actions CI/CD 최신화 | ✅ 완료 | `v1.5.0` | `node24` 러너 강제 적용 및 단일 통합 빌드 워크플로 구축 |
| **Phase 11** | `.gitignore` 기반 민감정보 배제 | ✅ 완료 | `v1.5.0` | 로컬 푸시 스크립트(`git_push.bat`), `.env*`, 빌드 임시 산출물 원천 제외 |
| **Phase 12** | GitHub Releases 실시간 업데이트 감지 | ✅ 완료 | `v1.5.0` | 클라이언트 자동 업데이트 감지 팝업 연동 |
| **Phase 13** | 순수 데스크톱 핵심 저장소 정리 | ✅ 완료 | `v1.5.0` | 불필요한 웹 프론트엔드/중복 스테이징 폴더 제거 및 MIT `LICENSE` 정비 |
| **Phase 14** | Actions 멀티 트리거 & 태그 갱신 | ✅ 완료 | `v1.5.0` | 브랜치 푸시(`main`/`master`), 태그, 수동 실행(`workflow_dispatch`) 완벽 지원 |
| **Phase 15** | Windows 인스톨러 + 포터블 3종 배포 | ✅ 완료 | `v1.5.0` | `Setup_v1.5.0.exe`, `DiskCleanupAuto_v1.5.0.exe`, `Portable_v1.5.0.zip` 동시 배포 |
| **Phase 16** | 고화질 멀티 해상도 아이콘 임베드 | ✅ 완료 | `v1.5.0` | `app.ico` PE 리소스, Tkinter `_MEIPASS` 런타임, 제어판/바로가기 일괄 적용 |
| **Phase 17** | AhBiYout 단독 저작권 & 안정성 정비 | ✅ 완료 | `v1.5.0` | `Copyright (c) 2026 AhBiYout`, Tkinter 스레드 안전성 및 Inno Setup `AppId` 버그 수정 |
| **Phase 18** | 시스템 로케일 자동 감지 & 한/영/일 다국어 지원 | ✅ 완료 | `v1.6.0` | Win32 `GetUserDefaultUILanguage`/`navigator.language` 자동 감지, GUI·인스톨러·문서(`README_EN`/`README_JA`) 한/영/일 완전 지원 |
| **Phase 19** | 포터블 ZIP 추가 & 심층 감사/오류 수정 | ✅ 완료 | `v1.6.0` | `Portable ZIP` 릴리스 아카이브, `build_exe.bat` 배치 확장 버그 및 `build_exe.py`·`installer.iss`·GUI Win32 초기화 레이스 수정 |
| **Phase 20** | 기능 심층 감사 & 런타임 안전성/UX 수정 | ✅ 완료 | `v1.6.0` | `cleanmgr` 조기 종료 리셋, 업데이트 팝업·링크/콤보박스 자동종료 보호, 동적 `SystemDrive`·`\\?\` 260자 돌파, 클립보드 폴백 수정 |
| **Phase 21** | 인스톨러·배치·빌더 2차 심층 감사 수정 | ✅ 완료 | `v1.6.0` | Inno `unins000` 자식 프로세스 종료 대기, `build_exe.bat` `[6/7]` `%errorlevel%` 분기 및 읽기 전용 덮어쓰기·완료 상태 실시간 언어 재렌더링 |
| **Phase 22** | 기능 3차 심층 감사 & UI/프로세스 보강 | ✅ 완료 | `v1.6.0` | 업데이트 모달 버튼 클리핑·Esc/중앙 정렬, `_WNDENUMPROC` 캐싱·`WM_CLOSE` 유예, `list2cmdline`/`taskkill` 타임아웃/`shell=False`, 1~4단계 실시간 언어 전환 |
| **Phase 23** | 기능·인스톨러·배치 4차 심층 감사 수정 | ✅ 완료 | `v1.6.0` | Inno `DiskCleanupAuto*.exe` 종료·`UninstallString` 파서·커스텀 경로 정리, 한/영/일 가드레일 확장, GitHub JSON `null` 방어, 배치 `$env:` ZIP 경로 수정 |
| **Phase 24** | 기능·보안·UX 5차 심층 감사 수정 | ✅ 완료 | `v1.6.0` | System32 절대 경로(`_sys32_exe`·`{sys}\netsh.exe`)·`RunOnceId`, 최소화 시 모달 오프스크린 클램핑, 콤보박스 `popdown`·1.2초 오클릭 유예 보호 |
| **Phase 25** | `v1.6.0` 마이너 정식 릴리스 승격 | ✅ 완료 | `v1.6.0` | 코드·PE 리소스(`1.6.0.0`)·Inno Setup·배치·스케줄러·CI/CD·웹 프리뷰·다국어 문서 전체 `v1.6.0` 일괄 동기화 |
| **Phase 26** | Win11 DISM/Storage Sense & 멀티 드라이브 사전 스캔 | ✅ 완료 | `v1.7.0` | `Dism.exe /StartComponentCleanup`, Windows 11 `SilentCleanup`/배달 최적화 정리, `DRIVE_FIXED` 열거·휴지통(`SHQueryRecycleBinW`) 및 정리 전 예상 확보 용량(GB) 미리보기 |
| **Phase 27** | `Windows.old` 감지 파일 목록 Safe-Guard UI | ✅ 완료 | `v1.7.0` | 개인 파일 안전 건너뛰기 유지 및 감지 파일 경로 샘플(최대 15건) 스크롤 모달(`show_safeguard_files_dialog`) + 카운트다운 보호 |
| **Phase 28** | 포터블 안전 자동 vs 설치 환경설정 듀얼 모드 | ✅ 완료 | `v1.7.0` | Zero-Footprint 포터블 자동 실행 vs `installed.marker` 기반 즉시/지연 실행(`즉시`·`10초`·`30초`·`1분`) + 한/영/일 완전 현지화 3탭 `⚙ 환경설정`(항목 15종·드라이브·동작·스케줄러 통합 제어) |
| **Phase 29** | 다국어 스케줄러·제거 시 작업 삭제·CI 테스트 & SHA256 | ✅ 완료 | `v1.7.0` | 한/영/일 `register_scheduler.bat`(`Daily`/`Weekly`/`Monthly`/`/DELETE`), Inno `[UninstallRun]` `DelSchTask`, `tests/test_disk_cleanup.py` CI 게이트, `SHA256SUMS.txt` |
| **Phase 30** | 셀프 업데이트 · 일시중지/중지 제어 · 시작 대기 팝업 · 심층 감사 | ✅ 완료 | `v1.7.0` | GitHub HTTPS + `SHA256SUMS.txt` 셀프 업데이트, `⏸ 일시중지`/`▶ 계속 진행`/`⏹ 중지` 제어, 시작 지연(`10·30·60초`) 취소/즉시실행 팝업, 워커/모달 레이스 수정 및 전체 소스/문서 `v1.7.0`(`1.7.0.0`) 동기화 검증 |

---

## 🔮 차기 릴리스 계획 (Future Work)

1. **오프라인 스크립트 내보내기 프리셋 확장**:
   - GUI 환경설정 창 내 원클릭 `.bat` / `.ps1` 다국어 주석 스크립트 파일 저장 기능 추가
2. **기업 환경 GPO / JSON 정책 배포 프로파일 지원**:
   - 중앙 네트워크 공유 경로의 읽기 전용 `policy.json` 프리셋 자동 로드 기능 지원
