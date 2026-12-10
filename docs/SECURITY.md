# 🛡️ 보안 및 개인정보 보호 정책 (Security & Privacy Policy)

본 문서는 **Windows Disk Cleanup Automation Builder (`v1.7.0`)** 프로젝트의 보안 설계, 민감 정보 보호 규정, 권한 모델 및 깃허브 배포 시의 정보 유출 방어책을 규정합니다.

---

## 1. 개인정보 및 민감 데이터 유출 원천 차단 (Privacy Protection)

### 1.1 깃허브 업로드 정책
- **개인 이메일 및 실명 노출 금지**:
  - 개인 개발자의 이메일 주소(예: 개인 Google/Naver 이메일)는 소스 코드, 커밋 기록, 패치 노트, 문서에 일절 기재하지 않습니다.
  - 모든 Git 커밋은 깃허브 공식 보호 계정(`AhBiYout-all@users.noreply.github.com`)과 공식 개발자명(`AhBiYout`)으로 서명됩니다.
- **`.gitignore` 보안 및 아티팩트 배제**:
  - 로컬 환경설정(`.env*`), 개인/민감 파일(`*private*`, `*personal*`, `*.pem`, `*.key`, `credentials.*`, `secrets.*`), 로컬 푸시 유틸리티(`git_push.bat`, `*.ps1`), 빌드 산출물(`Release/`, `Output/`, `dist/`, `build/`, `release_artifacts/`, `__pycache__/`, `*.spec`)은 형상 관리에서 완전 배제됩니다.

---

## 2. 권한 및 실행 보안 모델 (Privilege & Execution Model)

### 2.1 최소 권한 원칙, 투명한 UAC 승격 및 System32 경로 격리
- Windows 디스크 정리는 시스템 전체의 `cleanmgr.exe` 설정(`HKLM\...\VolumeCaches`), DISM 컴포넌트 정리 및 작업 스케줄러를 조작하므로 로컬 관리자 권한(`Administrators`)이 필수적입니다.
- 앱 실행 시 임의의 백도어나 권한 우회 기법을 사용하지 않으며, 표준 Win32 API(`ctypes.windll.shell32.IsUserAnAdmin`)를 통해 사용자에게 Windows UAC 승격 대화상자(`ShellExecuteW "runas"`)를 투명하게 제시합니다.
- 모든 외부 시스템 도구(`cleanmgr.exe`, `Dism.exe`, `schtasks.exe`, `taskkill.exe`, `takeown.exe`, `icacls.exe`, `attrib.exe`, `cmd.exe`, `netsh.exe`)는 `%SystemRoot%\System32` 절대 경로와 `shell=False` 배열 인자로만 호출하여 CWD 바이너리 하이재킹을 원천 방지합니다.

### 2.2 포터블 Zero-Footprint vs 설치 모드 설정 격리
- **포터블 모드**: 로컬 디스크나 레지스트리에 사용자 환경설정(`config.json`)을 남기지 않고 안전성이 검증된 기본 프리셋만 자동 실행합니다.
- **설치(Installed) 모드**: `{app}\installed.marker`가 확인된 환경에서만 `%ProgramData%\DiskCleanupAuto\config.json`(권한 제한 시 `%LOCALAPPDATA%` 폴백)에 사용자 설정을 저장하며, 제거 시 `installed.marker`, 방화벽 규칙 및 예약 작업(`DiskCleanupAuto`)을 함께 삭제합니다.

### 2.3 사용자 데이터 보존 안전 가드레일 & 감지 파일 목록 미리보기
- `%SystemDrive%\Windows.old`를 정리할 때 한/영/일 표준 개인 폴더(`바탕 화면`/`Desktop`, `문서`/`Documents`, `다운로드`/`Downloads`, `사진`, `동영상`, `음악`, `OneDrive`, `즐겨찾기` 등)를 사전 스캔합니다.
- 개인 파일이 발견되면 **자동 건너뛰기(Safe Skip)를 100% 유지**하면서, 사용자가 어느 폴더에 어떤 파일이 남아 있어 건너뛰었는지 명확히 파악할 수 있도록 감지된 경로 샘플(최대 15건)을 모달 창으로 투명하게 표시합니다.

---

## 3. 네트워크, 방화벽 및 배포 무결성(SHA-256) 보안

- **오프라인 로컬 동작**:
  - 디스크 정리, Storage Sense 및 DISM 엔진은 100% 로컬 시스템 내부에서만 동작하며 외부로 사용자 파일이나 사용 패턴을 전송하지 않습니다(GitHub Releases 버전 확인만 선택적 1회 읽기 수행).
- **방화벽 규칙 최소 권한 등록**:
  - Inno Setup 설치 시 등록되는 방화벽 규칙은 해당 실행 파일(`DiskCleanupAuto.exe`)의 정식 경로에 한정되며, 프로그램 제거 시 완전히 삭제됩니다.
- **배포 바이너리 SHA-256 무결성 검증 & 사용자 확인 후 셀프 업데이트**:
  - 모든 릴리스마다 `SHA256SUMS.txt`를 함께 배포하여 사용자가 내려받은 `.exe` / `.zip` 파일의 위변조 여부를 해시로 즉시 검증할 수 있습니다.
  - 인앱 자동 업데이트는 **사용자 명시적 확인(`⚡ 확인 및 자동 업데이트`)** 없이는 절대 실행되지 않으며, 공식 GitHub HTTPS 도메인(`github.com` / `*.githubusercontent.com`, 리다이렉트 최종 URL 재검증 포함)만 허용하고 `SHA256SUMS.txt` 해시 검증 통과 시에만 설치/교체를 수행합니다.
  - 포터블 셀프 교체용 배치 업데이터는 `_sanitize_batch_path`로 메타문자(`&`, `|`, `>`, `<`, `^`, `%`, `"`) 주입을 차단하고 `chcp 65001`로 다국어(한/영/일) 경로 안전성을 보장합니다.
