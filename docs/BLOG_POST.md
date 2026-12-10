# [공식 배포] Windows 디스크 클린 오토 (DiskCleanupAuto v1.7.0)

---

### 1. 제목
[추천] Windows 11/10 무인 디스크 정리 도구 - AhBiYout Windows 디스크 클린 오토 (DiskCleanupAuto v1.7.0)

---

### 2. 본문
Windows PC를 장기간 사용하다 보면 C: 드라이브는 물론 보조 고정 드라이브의 용량이 부족해지고 각종 업데이트 캐시(WinSxS), 임시 파일, 그리고 대규모 기능 업데이트 후 남겨진 `Windows.old` 폴더로 인해 수십 GB의 디스크 공간이 낭비되곤 합니다.

**AhBiYout Windows 디스크 클린 오토 (DiskCleanupAuto v1.7.0)**는 Windows 내장 정품 엔진인 `cleanmgr.exe`와 **Windows 11 Storage Sense · DISM `/StartComponentCleanup`**, **멀티 드라이브 사전 용량 미리보기**를 결합한 데스크톱 전용 시스템 정리 유틸리티입니다. 특히 **무설치 포터블 버전(안전 프리셋 자동 실행)**과 **설치 버전(환경설정 UI · 작업 스케줄러 통합 제어)** 듀얼 모드를 완벽하게 지원합니다.

#### 💡 핵심 특징
- **Windows 정품 엔진 활용**: 서드파티 레지스트리 클리너와 달리 OS 공식 디스크 정리 엔진을 사용하여 시스템 손상 위험 0%.
- **대규모 용량 즉시 확보**: 일반 캐시뿐만 아니라 수십 GB에 달하는 Windows 업데이트 찌꺼기와 이전 윈도우 백업(`Windows.old`)을 안전하게 정리.
- **초경량 무인 자동화**: 직관적인 모니터링 UI 제공, 정리 완료 시 확보된 여유 공간을 실시간으로 표시하고 자동 종료.

---

### 3. 업데이트
- **포터블(무설치) vs 설치(Installed) 듀얼 모드 & 시작 지연/환경설정 완전 다국어**: 포터블 버전은 설정 흔적을 남기지 않고 안전성이 검증된 기본 작업을 자동 실행하며, 설치 버전은 저장된 환경설정으로 즉시 실행되거나 **앱 실행 시 정리 시작 지연(`즉시 시작`, `10초`, `30초`, `1분`)**을 선택할 수 있습니다. 또한 헤더 `⚙ 환경설정` 및 시작 메뉴 `--settings` 창은 정리 항목 15종·스케줄 요일·언어 전환까지 한국어·영어·일본어로 100% 현지화되어 있습니다.
- **Windows 11 Storage Sense & DISM `/StartComponentCleanup` 강화**: System32 `Dism.exe` 기반 WinSxS 컴포넌트 정리와 Windows 11 Storage Sense(`SilentCleanup`) 및 배달 최적화 캐시 정리까지 일괄 자동화했습니다.
- **멀티 드라이브 지원 & 정리 전 예상 용량 미리보기**: 모든 고정 드라이브(`C:`, `D:` 등)의 휴지통(`SHQueryRecycleBinW`)과 캐시·`Windows.old` 크기를 사전 스캔해 총 확보 예상 용량(GB)을 먼저 안내하고 선택한 모든 드라이브를 함께 정리합니다.
- **`Windows.old` 감지된 파일 목록 모달 & 안전 건너뛰기 유지**: 개인 폴더(`바탕 화면`/`문서`/`다운로드`/OneDrive 등)에 파일이 남아 있으면 안전 건너뛰기를 유지하면서, `"🔍 감지된 파일 목록 보기"` 버튼으로 감지된 경로 목록을 즉시 확인할 수 있습니다.
- **언인스톨 시 스케줄러 자동 정리 & `SHA256SUMS.txt` 무결성 보장**: 프로그램 제거 시 등록된 예약 작업(`DiskCleanupAuto`)까지 깨끗하게 자동 삭제되며, GitHub CI 자동 테스트 통과 후 모든 배포 파일의 `SHA256SUMS.txt`를 함께 제공합니다.
- **사용자 확인 후 셀프 업데이트(SHA-256 자동 검증) · 일시중지/중지 제어**: 새 버전이 출시되면 사용자가 업데이트 창에서 승인한 경우에만 신뢰할 수 있는 GitHub HTTPS 경로에서 내려받아 `SHA256SUMS.txt` 검증 후 설치/포터블 버전별 자동 업그레이드 및 재시작을 지원하며, 실행 중 **`⏸ 일시중지` / `▶ 계속 진행` / `⏹ 중지`** 버튼으로 언제든 작업을 정지하거나 재개할 수 있습니다.

---

### 4. 앱 그림
```text
+-----------------------------------------------------------------------+
|  AhBiYout Windows 디스크 클린 오토 (v1.7.0) [⚙ 설정] [한국어]  [-] [X]  |
+-----------------------------------------------------------------------+
|  [● 작업 진행 중 · 설치 모드]                                         |
|                                                                       |
|  상태: 3단계: DISM · Storage Sense · cleanmgr 실행 중... (⏱️ 00:18)    |
|  상세: WinSxS 컴포넌트와 멀티 드라이브 임시 파일을 정리하고 있습니다. |
|                                                                       |
|  [========================================] 75%                      |
|           [ ⏸ 일시중지 ]      [ ⏹ 중지 ]                             |
|                                                                       |
|  🔎 정리 전 예상 확보: ~12.40 GB | 💾 C:, D: 여유 공간 실시간 측정 중  |
+-----------------------------------------------------------------------+
|  개발자: AhBiYout | 공식 블로그: AhBiYoutVibe                        |
|  소속회사: (주)청운정보시스템 ( cisnet.co.kr )                         |
+-----------------------------------------------------------------------+
```

---

### 5. 다운로드
최신 릴리스 패키지는 GitHub 공식 저장소의 Releases 페이지에서 안전하게 다운로드하실 수 있습니다.

- **공식 릴리스 다운로드 페이지**:  
  👉 [https://github.com/AhBiYout-all/windows-disk-cleanup-builder/releases](https://github.com/AhBiYout-all/windows-disk-cleanup-builder/releases)
- **제공 파일 형식**:
  - `WindowsDiskCleanup_Setup_v1.7.0.exe` (표준 Windows 설치형 프로그램 — 환경설정 & 스케줄러 통합)
  - `DiskCleanupAuto_v1.7.0.exe` (무설치 단독 포터블 실행 파일 — 안전 프리셋 자동 실행)
  - `WindowsDiskCleanup_Portable_v1.7.0.zip` (무설치 포터블 ZIP 패키지 — EXE·다국어 스케줄러·라이선스·다국어 가이드 포함)
  - `SHA256SUMS.txt` (SHA-256 무결성 검증 해시 파일)

---

### 6. 버전정보
- **소프트웨어 버전**: `v1.7.0` (빌드 번호: `1.7.0.0`)
- **릴리스 상태**: Stable Production
- **파일 설명 (FileDescription)**: Windows 디스크 클린 오토
- **제품 이름 (ProductName)**: Windows 디스크 클린 오토 (DiskCleanupAuto)
- **등록 상표 (LegalTrademarks)**: AhBiYout
- **저작권 (Copyright)**: Copyright (c) 2026 AhBiYout. All rights reserved. (MIT License)

---

### 7. 시스템 요구 사항
- **운영체제**: Microsoft Windows 11 / Windows 10 (32-bit & 64-bit 모든 에디션)
- **권한 요구사항**: 관리자 권한 (UAC 승인 필요 - 디스크 정리 엔진 실행용)
- **런타임 의존성**: **추가 설치 필요 없음** (Python 또는 추가 프레임워크 불필요, 자체 독립 실행)
- **디스크 공간**: 약 30MB 이상의 여유 공간

---

### 8. 제작자 및 공식 채널 안내
- **제작자 (개발자)**: AhBiYout
- **소속회사**: [(주)청운정보시스템](http://cisnet.co.kr) (`cisnet.co.kr`)
- **공식 깃허브 저장소**: [https://github.com/AhBiYout-all/windows-disk-cleanup-builder](https://github.com/AhBiYout-all/windows-disk-cleanup-builder)
- **공식 구글 블로그**: [https://ahbiyoutvibe.blogspot.com/](https://ahbiyoutvibe.blogspot.com/) (AhBiYoutVibe)

---

### 9. 전체 업데이트(이전 기록 모두)

| 버전 | 일자 | 구분 | 주요 변경 내역 요약 |
| :---: | :---: | :---: | :--- |
| **`v1.7.0`** | 2026-12-05 | **MINOR** | • 포터블(Zero-Footprint 안전 자동 실행) vs 설치(환경설정·통합 작업 스케줄러·`--settings` 단독 실행) 듀얼 모드 도입<br>• Windows 11 Storage Sense(`SilentCleanup`) & System32 DISM `/StartComponentCleanup` 강화<br>• 멀티 고정 드라이브(`DRIVE_FIXED`) 지원, 정리 전 예상 용량 미리보기(`SHQueryRecycleBinW`) & 전체 휴지통 비우기<br>• `Windows.old` 개인 파일 감지 목록 모달(`🔍 감지된 파일 목록 보기`) 추가 및 안전 건너뛰기 유지<br>• 실시간 `⏸ 일시중지`/`▶ 계속 진행`/`⏹ 중지` 제어 및 사용자 확인 후 `SHA256SUMS.txt` 검증 셀프 업데이트 지원<br>• 한/영/일 `register_scheduler.bat`, 언인스톨 시 예약 작업 자동 삭제, CI `unittest` 게이트 & `SHA256SUMS.txt` 추가 |
| **`v1.6.0`** | 2026-11-24 | **MINOR** | • OS/브라우저 언어 자동 감지 및 1~5단계 전 구간 한/영/일 실시간 언어 전환(영어 `README_EN`/일본어 `README_JA`/인스톨러 `Japanese.isl` 완비)<br>• Inno Setup 6단계 클린 재설치(와일드카드 강제 종료, `unins000` 완료 대기, 커스텀 `/DIR` 잔여 정리, MIT 라이선스, 바탕화면 바로가기, 자동 실행) 및 포터블 ZIP 3종 배포<br>• 동적 `%SystemDrive%` 인식, `\\?\` 260자 돌파, 한/영/일 확장 `Windows.old` 안전 가드레일(동영상·음악·OneDrive 등)<br>• System32 절대 경로(`_sys32_exe`, `{sys}\netsh.exe`) 보안 강화, 최소화 시 모달 클램핑 및 완료 카운트다운 오클릭 방지 |
| **`v1.5.0`** | 2026-11-23 | **MINOR** | • Windows 11 `Windows.old` 권한 탈취 및 100% 완전 삭제 (`takeown` + `icacls` + `rmtree`) 및 `Previous Installations` 추가<br>• `Windows.old\Users` 개인 문서 보존 안전 가드레일 탑재<br>• 고화질 멀티 해상도 `app.ico` 적용, 제어판 정식 등록, MIT 라이선스 및 AhBiYout 단독 저작권 표준화<br>• GitHub Actions 단일 통합 빌드, 휴지통 직접 비우기 API(`SHEmptyRecycleBinW`) 연동 및 방화벽 인바운드 규칙 등록 |
| **`v1.4.0`** | 2026-09-07 | **MINOR** | • Win32 커널 동기화(`WaitForSingleObject`) 및 HWND 창 라이프사이클 실시간 후킹 (CPU 0%)<br>• 컴퓨터실/전산실 무인 대량 배포용 2초 주기 쉘 새로고침 및 트레이 가상 스위프<br>• C: 드라이브 여유 공간 실시간 계산 및 확보 용량 안내 (`GetDiskFreeSpaceExW`)<br>• 마우스 호버 즉시 닫기 제스처 & 5초 자동 카운트다운 종료 |
| **`v1.3.4`** | 2026-08-29 | **PATCH** | • 화면 상단(Top 22% Golden Ratio) 최적 배치로 작업표시줄 겹침 방지<br>• 실행 즉시 전면 윈도우 활성화 (`lift` & `wm_attributes`) |
| **`v1.3.3`** | 2026-08-29 | **PATCH** | • 대용량 Windows 업데이트 정리(WinSxS) 25초 타임아웃 제거 후 100% 완주 보장<br>• 실제 백그라운드 엔진 단계와 일치하는 상태 안내 및 실시간 타이머 |
| **`v1.3.2`** | 2026-08-19 | **PATCH** | • Python 3.12+ `SyntaxWarning` 예방 및 Release 폴더 파일 잠금 방어 |
| **`v1.3.1`** | 2026-08-19 | **PATCH** | • PyInstaller 빌드 결과물 EXE 파일명에 버전 자동 접미사 부여 |
| **`v1.3.0`** | 2026-08-19 | **MINOR** | • 0.2초 초고속 완료 감지 루프 및 진행 시간/소요 시간 실시간 타이머 |
| **`v1.2.0`** | 2026-08-19 | **MINOR** | • `cleanmgr.exe` 잔류 세션 및 OLE/COM 고착 강제 해제 (`taskkill` + `os._exit(0)`)<br>• 개발자(AhBiYout) 공식 브랜딩 및 블로그 링크 연동 |
| **`v1.1.0`** | 2026-08-19 | **MINOR** | • Tkinter GUI 모드 및 다중 실행 모드 탑재, 단일 포터블 EXE 빌더 지원 |
| **`v1.0.0`** | 2026-08-19 | **MAJOR** | • Windows `VolumeCaches` 레지스트리 기반 자동화 코어 엔진 최초 릴리즈 |

---

### 10. 추천 태그
> **구글 블로그(Blogger) 우측 라벨 입력란용 (15개 / 153자, 한글+영어 포함)**

```text
디스크정리, cleanmgr, Windows11, Windows10, C드라이브용량확보, 디스크클린오토, DiskCleanupAuto, 컴퓨터최적화, WindowsUpdate, WindowsOld, 무인정리, InnoSetup, AhBiYout, MIT라이선스, 트레이잔상제거
```
