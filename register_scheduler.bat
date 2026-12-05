@echo off
setlocal EnableExtensions
chcp 65001 >nul 2>&1

:: ===============================================================================
:: Windows Disk Cleanup Auto Scheduler Registration Script (v1.7.0)
:: Multilingual (KO / EN / JA) + Interactive / Silent / Delete Modes
:: Developer: AhBiYout | Copyright (c) 2026 AhBiYout. All rights reserved.
:: Official Blog: https://ahbiyoutvibe.blogspot.com/
:: ===============================================================================

set "TASK_NAME=DiskCleanupAuto"
set "APP_DIR=%~dp0"
set "UI_LANG="
set "ACTION_MODE="
set "SILENT_MODE=0"

for %%A in (%*) do (
    if /i "%%~A"=="/SILENT" set "SILENT_MODE=1"
    if /i "%%~A"=="/DELETE" set "ACTION_MODE=DELETE"
    if /i "%%~A"=="/LANG:ko" set "UI_LANG=ko"
    if /i "%%~A"=="/LANG:en" set "UI_LANG=en"
    if /i "%%~A"=="/LANG:ja" set "UI_LANG=ja"
)

:: Auto-detect OS Locale (KO / JA / EN) if /LANG was not explicitly provided
if not defined UI_LANG (
    for /f "tokens=3" %%L in ('reg query "HKCU\Control Panel\International" /v LocaleName 2^>nul ^| findstr /i "LocaleName"') do (
        set "LOC_VAL=%%L"
    )
)
if not defined UI_LANG if defined LOC_VAL (
    echo %LOC_VAL% | findstr /i "^ko" >nul && set "UI_LANG=ko"
    if not defined UI_LANG (echo %LOC_VAL% | findstr /i "^ja" >nul && set "UI_LANG=ja")
)
if not defined UI_LANG (
    for /f "tokens=3" %%L in ('reg query "HKLM\SYSTEM\CurrentControlSet\Control\Nls\Language" /v InstallLanguage 2^>nul ^| findstr /i "InstallLanguage"') do (
        if /i "%%L"=="0412" set "UI_LANG=ko"
        if /i "%%L"=="0411" set "UI_LANG=ja"
    )
)
if not defined UI_LANG set "UI_LANG=en"

if "%UI_LANG%"=="ko" title [AhBiYout] 디스크 클린 오토 작업 스케줄러 관리 (v1.7.0)
if "%UI_LANG%"=="ja" title [AhBiYout] ディスククリーンオート タスクスケジューラ管理 (v1.7.0)
if "%UI_LANG%"=="en" title [AhBiYout] Disk Cleanup Auto Scheduler Manager (v1.7.0)

:: Check Administrator Privileges
"%SystemRoot%\System32\net.exe" session >nul 2>&1
if %errorlevel% neq 0 (
    if "%UI_LANG%"=="ko" (
        echo [오류] 관리자 권한이 필요합니다.
        echo 이 스크립트를 마우스 오른쪽 버튼으로 클릭하여 '관리자 권한으로 실행'해 주세요.
    ) else if "%UI_LANG%"=="ja" (
        echo [エラー] 管理者権限が必要です。
        echo 右クリックして「管理者として実行」を選択してください。
    ) else (
        echo [ERROR] Administrator privileges are required.
        echo Please right-click this script and select 'Run as administrator'.
    )
    if "%SILENT_MODE%"=="0" pause
    exit /b 1
)

:: Delete-only mode (/DELETE)
if /i "%ACTION_MODE%"=="DELETE" goto :DO_DELETE

:: Locate executable
set "EXE_PATH=%APP_DIR%DiskCleanupAuto.exe"
if not exist "%EXE_PATH%" (
    if exist "%APP_DIR%DiskCleanupAuto_v1.7.0.exe" (
        set "EXE_PATH=%APP_DIR%DiskCleanupAuto_v1.7.0.exe"
    ) else if exist "%APP_DIR%Release\DiskCleanupAuto_v1.7.0.exe" (
        set "EXE_PATH=%APP_DIR%Release\DiskCleanupAuto_v1.7.0.exe"
    ) else if exist "%APP_DIR%dist\DiskCleanupAuto.exe" (
        set "EXE_PATH=%APP_DIR%dist\DiskCleanupAuto.exe"
    )
)

if not exist "%EXE_PATH%" (
    if "%UI_LANG%"=="ko" (
        echo [오류] DiskCleanupAuto 실행 파일을 찾을 수 없습니다!
        echo 확인한 경로: "%APP_DIR%DiskCleanupAuto.exe"
    ) else if "%UI_LANG%"=="ja" (
        echo [エラー] DiskCleanupAuto 実行ファイルが見つかりません！
        echo 確認先: "%APP_DIR%DiskCleanupAuto.exe"
    ) else (
        echo [ERROR] DiskCleanupAuto executable not found!
        echo Checked: "%APP_DIR%DiskCleanupAuto.exe"
    )
    if "%SILENT_MODE%"=="0" pause
    exit /b 1
)

:: Pass --installed when installed.marker exists so saved Preferences apply
set "EXE_ARGS="
if exist "%APP_DIR%installed.marker" set "EXE_ARGS=--installed"

set "SCHED_CHOICE=1"
if "%SILENT_MODE%"=="1" goto :APPLY_CHOICE

echo ===============================================================================
if "%UI_LANG%"=="ko" (
    echo   Windows 작업 스케줄러 자동 정리 관리 ^(v1.7.0^)
    echo   대상 실행 파일 : "%EXE_PATH%" %EXE_ARGS%
    echo ===============================================================================
    echo   [1] 매주 일요일 03:00 자동 실행 등록 ^(기본값^)
    echo   [2] 매일 03:00 자동 실행 등록
    echo   [3] 매월 1일 03:00 자동 실행 등록
    echo   [4] 기존 예약 작업 삭제 ^(제거^)
    echo ===============================================================================
    set /p "SCHED_CHOICE=번호를 선택하세요 [1-4, 엔터=1]: "
) else if "%UI_LANG%"=="ja" (
    echo   Windows タスクスケジューラ自動クリーンアップ管理 ^(v1.7.0^)
    echo   対象実行ファイル : "%EXE_PATH%" %EXE_ARGS%
    echo ===============================================================================
    echo   [1] 毎週日曜日 03:00 自動実行を登録 ^(既定^)
    echo   [2] 毎日 03:00 自動実行を登録
    echo   [3] 毎月1日 03:00 自動実行を登録
    echo   [4] 登録済みスケジュールタスクを削除
    echo ===============================================================================
    set /p "SCHED_CHOICE=番号を選択してください [1-4, Enter=1]: "
) else (
    echo   Windows Task Scheduler Auto Cleanup Manager ^(v1.7.0^)
    echo   Target Binary : "%EXE_PATH%" %EXE_ARGS%
    echo ===============================================================================
    echo   [1] Register Weekly ^(Every Sunday at 03:00 AM, Default^)
    echo   [2] Register Daily ^(Every Day at 03:00 AM^)
    echo   [3] Register Monthly ^(1st of Month at 03:00 AM^)
    echo   [4] Remove Existing Scheduled Task
    echo ===============================================================================
    set /p "SCHED_CHOICE=Select an option [1-4, Enter=1]: "
)

:APPLY_CHOICE
if "%SCHED_CHOICE%"=="4" goto :DO_DELETE

set "SCHED_CMD=/sc weekly /d SUN /st 03:00"
if "%SCHED_CHOICE%"=="2" set "SCHED_CMD=/sc daily /st 03:00"
if "%SCHED_CHOICE%"=="3" set "SCHED_CMD=/sc monthly /d 1 /st 03:00"

"%SystemRoot%\System32\schtasks.exe" /query /tn "%TASK_NAME%" >nul 2>&1
if %errorlevel% equ 0 (
    "%SystemRoot%\System32\schtasks.exe" /delete /tn "%TASK_NAME%" /f >nul 2>&1
)

if defined EXE_ARGS (
    "%SystemRoot%\System32\schtasks.exe" /create /tn "%TASK_NAME%" /tr "\"%EXE_PATH%\" %EXE_ARGS%" %SCHED_CMD% /rl HIGHEST /f
) else (
    "%SystemRoot%\System32\schtasks.exe" /create /tn "%TASK_NAME%" /tr "\"%EXE_PATH%\"" %SCHED_CMD% /rl HIGHEST /f
)

if %errorlevel% equ 0 (
    echo.
    if "%UI_LANG%"=="ko" echo [성공] 작업 스케줄러('%TASK_NAME%') 등록이 완료되었습니다!
    if "%UI_LANG%"=="ja" echo [成功] スケジュールタスク('%TASK_NAME%')の登録が完了しました！
    if "%UI_LANG%"=="en" echo [SUCCESS] Scheduled task '%TASK_NAME%' registered successfully!
) else (
    echo.
    if "%UI_LANG%"=="ko" echo [경고] 작업 스케줄러 등록 실패 ^(오류 코드: %errorlevel%^)
    if "%UI_LANG%"=="ja" echo [警告] スケジュールタスク登録に失敗しました ^(エラーコード: %errorlevel%^)
    if "%UI_LANG%"=="en" echo [WARNING] Failed to register scheduled task. Error code: %errorlevel%
)
if "%SILENT_MODE%"=="0" pause
exit /b 0

:DO_DELETE
"%SystemRoot%\System32\schtasks.exe" /query /tn "%TASK_NAME%" >nul 2>&1
if %errorlevel% equ 0 (
    "%SystemRoot%\System32\schtasks.exe" /delete /tn "%TASK_NAME%" /f >nul 2>&1
    if "%UI_LANG%"=="ko" echo [완료] 기존 작업 스케줄('%TASK_NAME%')을 완전히 삭제했습니다.
    if "%UI_LANG%"=="ja" echo [完了] 既存のスケジュールタスク('%TASK_NAME%')を削除しました。
    if "%UI_LANG%"=="en" echo [DONE] Removed scheduled task '%TASK_NAME%' successfully.
) else (
    if "%UI_LANG%"=="ko" echo [안내] 등록된 '%TASK_NAME%' 작업이 없습니다.
    if "%UI_LANG%"=="ja" echo [案内] 登録されている '%TASK_NAME%' タスクはありません。
    if "%UI_LANG%"=="en" echo [INFO] No scheduled task '%TASK_NAME%' was found.
)
if "%SILENT_MODE%"=="0" pause
exit /b 0
