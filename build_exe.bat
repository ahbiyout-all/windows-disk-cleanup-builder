@echo off
setlocal

cd /d "%~dp0"
set "SCRIPT_DIR=%~dp0"
set "RELEASE_DIR=%SCRIPT_DIR%Release"
set "DIST_DIR=%SCRIPT_DIR%dist"
set "BUILD_DIR=%SCRIPT_DIR%build"
set "SPEC_DIR=%SCRIPT_DIR%"

title [AhBiYout] Python to Portable Single EXE Auto Builder (v1.7.0)
color 0B

echo ===============================================================================
echo   [AhBiYout] DiskCleanupAuto EXE ^& Inno Setup Installer Builder (v1.7.0)
echo   Targets: DiskCleanupAuto_v1.7.0.exe, Portable ZIP ^& Setup EXE
echo   Folder : %SCRIPT_DIR%
echo ===============================================================================
echo.

REM -------------------------------------------------------------------------------
REM Check if Python-native builder build_exe.py exists
REM -------------------------------------------------------------------------------
if exist "%SCRIPT_DIR%build_exe.py" goto :RUN_PY_BUILDER

:AFTER_PY_CHECK
REM -------------------------------------------------------------------------------
REM [1/7] Find Python Interpreter
REM -------------------------------------------------------------------------------
echo [1/7] Searching for Python interpreter...
set "PY_CMD="

call python -V >nul 2>&1
if %errorlevel% equ 0 set "PY_CMD=python"
if defined PY_CMD goto :FOUND_PYTHON

call py -V >nul 2>&1
if %errorlevel% equ 0 set "PY_CMD=py"
if defined PY_CMD goto :FOUND_PYTHON

if exist "%LocalAppData%\Programs\Python\Python314\python.exe" set "PY_CMD=%LocalAppData%\Programs\Python\Python314\python.exe"
if defined PY_CMD goto :FOUND_PYTHON

if exist "%LocalAppData%\Programs\Python\Python313\python.exe" set "PY_CMD=%LocalAppData%\Programs\Python\Python313\python.exe"
if defined PY_CMD goto :FOUND_PYTHON

if exist "%LocalAppData%\Programs\Python\Python312\python.exe" set "PY_CMD=%LocalAppData%\Programs\Python\Python312\python.exe"
if defined PY_CMD goto :FOUND_PYTHON

if exist "%LocalAppData%\Programs\Python\Python311\python.exe" set "PY_CMD=%LocalAppData%\Programs\Python\Python311\python.exe"
if defined PY_CMD goto :FOUND_PYTHON

if exist "%LocalAppData%\Programs\Python\Python310\python.exe" set "PY_CMD=%LocalAppData%\Programs\Python\Python310\python.exe"
if defined PY_CMD goto :FOUND_PYTHON

if exist "C:\Program Files\Python314\python.exe" set "PY_CMD=C:\Program Files\Python314\python.exe"
if defined PY_CMD goto :FOUND_PYTHON

if exist "C:\Program Files\Python313\python.exe" set "PY_CMD=C:\Program Files\Python313\python.exe"
if defined PY_CMD goto :FOUND_PYTHON

if exist "C:\Program Files\Python312\python.exe" set "PY_CMD=C:\Program Files\Python312\python.exe"
if defined PY_CMD goto :FOUND_PYTHON

if exist "C:\Program Files\Python311\python.exe" set "PY_CMD=C:\Program Files\Python311\python.exe"
if defined PY_CMD goto :FOUND_PYTHON

if exist "C:\Python314\python.exe" set "PY_CMD=C:\Python314\python.exe"
if defined PY_CMD goto :FOUND_PYTHON

if exist "C:\Python313\python.exe" set "PY_CMD=C:\Python313\python.exe"
if defined PY_CMD goto :FOUND_PYTHON

if exist "C:\Python312\python.exe" set "PY_CMD=C:\Python312\python.exe"
if defined PY_CMD goto :FOUND_PYTHON

if exist "C:\Python311\python.exe" set "PY_CMD=C:\Python311\python.exe"
if defined PY_CMD goto :FOUND_PYTHON

color 0C
echo.
echo ===============================================================================
echo [ERROR] Python is not installed or not found on this computer!
echo ===============================================================================
echo 1. Download and install Python from: https://www.python.org/downloads/
echo 2. Make sure [Add python.exe to PATH] is checked during installation!
echo ===============================================================================
echo.
pause
exit /b 1

:FOUND_PYTHON
echo [OK] Python found: %PY_CMD%
call %PY_CMD% --version
echo.

REM -------------------------------------------------------------------------------
REM [2/7] Check / Install PyInstaller
REM -------------------------------------------------------------------------------
echo [2/7] Checking PyInstaller...
call %PY_CMD% -m pyinstaller --version >nul 2>&1
if %errorlevel% equ 0 goto :PYINSTALLER_OK

call pyinstaller --version >nul 2>&1
if %errorlevel% equ 0 goto :PYINSTALLER_OK

echo [*] PyInstaller not found. Installing via pip...
call %PY_CMD% -m pip install --upgrade pip
call %PY_CMD% -m pip install pyinstaller
if %errorlevel% neq 0 goto :ERR_PIP

:PYINSTALLER_OK
echo [OK] PyInstaller is ready.
echo.

REM -------------------------------------------------------------------------------
REM [3/7] Check Target Python Source File
REM -------------------------------------------------------------------------------
echo [3/7] Finding Python source file...
set "TARGET_PY="
set "TARGET_NAME="

if exist "%SCRIPT_DIR%disk_cleanup_gui.py" set "TARGET_PY=%SCRIPT_DIR%disk_cleanup_gui.py"
if exist "%SCRIPT_DIR%disk_cleanup_gui.py" set "TARGET_NAME=disk_cleanup_gui.py"
if defined TARGET_PY goto :FOUND_SOURCE

if exist "%SCRIPT_DIR%disk_cleanup.py" set "TARGET_PY=%SCRIPT_DIR%disk_cleanup.py"
if exist "%SCRIPT_DIR%disk_cleanup.py" set "TARGET_NAME=disk_cleanup.py"
if defined TARGET_PY goto :FOUND_SOURCE

if exist "%SCRIPT_DIR%disk_cleanup_deep.py" set "TARGET_PY=%SCRIPT_DIR%disk_cleanup_deep.py"
if exist "%SCRIPT_DIR%disk_cleanup_deep.py" set "TARGET_NAME=disk_cleanup_deep.py"
if defined TARGET_PY goto :FOUND_SOURCE

if exist "%SCRIPT_DIR%disk_cleanup_cli.py" set "TARGET_PY=%SCRIPT_DIR%disk_cleanup_cli.py"
if exist "%SCRIPT_DIR%disk_cleanup_cli.py" set "TARGET_NAME=disk_cleanup_cli.py"
if defined TARGET_PY goto :FOUND_SOURCE

if exist "%SCRIPT_DIR%main.py" set "TARGET_PY=%SCRIPT_DIR%main.py"
if exist "%SCRIPT_DIR%main.py" set "TARGET_NAME=main.py"
if defined TARGET_PY goto :FOUND_SOURCE

color 0C
echo.
echo ===============================================================================
echo [ERROR] Python source file (disk_cleanup_gui.py) not found!
echo Target folder: %SCRIPT_DIR%
echo ===============================================================================
echo.
pause
exit /b 1

:FOUND_SOURCE
echo [OK] Target script: %TARGET_NAME%
echo.

REM -------------------------------------------------------------------------------
REM [4/7] Compile to Single Standalone Portable EXE
REM -------------------------------------------------------------------------------
echo [4/7] Building portable EXE (DiskCleanupAuto_v1.7.0.exe)...
echo Please wait 15-30 seconds...
echo -------------------------------------------------------------------------------

if exist "%DIST_DIR%" rd /s /q "%DIST_DIR%" >nul 2>&1
if exist "%BUILD_DIR%" rd /s /q "%BUILD_DIR%" >nul 2>&1

set "ICON_PARAM="
set "ICON_DATA_PARAM="
if exist "%SCRIPT_DIR%app.ico" set ICON_PARAM=--icon="%SCRIPT_DIR%app.ico"
if exist "%SCRIPT_DIR%app.ico" set ICON_DATA_PARAM=--add-data="%SCRIPT_DIR%app.ico;assets"

set "VERSION_PARAM="
if exist "%SCRIPT_DIR%version_info.txt" set VERSION_PARAM=--version-file="%SCRIPT_DIR%version_info.txt"

call %PY_CMD% -m pyinstaller --onefile --clean --name=DiskCleanupAuto_v1.7.0 --noconsole --uac-admin %ICON_PARAM% %ICON_DATA_PARAM% %VERSION_PARAM% --distpath "%DIST_DIR%" --workpath "%BUILD_DIR%" --specpath "%SPEC_DIR%" "%TARGET_PY%"
if %errorlevel% equ 0 goto :BUILD_OK

echo [*] Retrying with pyinstaller CLI...
call pyinstaller --onefile --clean --name=DiskCleanupAuto_v1.7.0 --noconsole --uac-admin %ICON_PARAM% %ICON_DATA_PARAM% %VERSION_PARAM% --distpath "%DIST_DIR%" --workpath "%BUILD_DIR%" --specpath "%SPEC_DIR%" "%TARGET_PY%"
if %errorlevel% neq 0 goto :ERR_BUILD

:BUILD_OK
echo.
echo [OK] PyInstaller compilation completed.
echo.

REM -------------------------------------------------------------------------------
REM [5/7] Move EXE to Release Folder
REM -------------------------------------------------------------------------------
echo [5/7] Copying executable to Release folder...
if not exist "%RELEASE_DIR%" mkdir "%RELEASE_DIR%"

taskkill /F /IM DiskCleanupAuto_v1.7.0.exe >nul 2>&1
if exist "%RELEASE_DIR%\DiskCleanupAuto_v1.7.0.exe" attrib -r "%RELEASE_DIR%\DiskCleanupAuto_v1.7.0.exe" >nul 2>&1

if exist "%DIST_DIR%\DiskCleanupAuto_v1.7.0.exe" move /y "%DIST_DIR%\DiskCleanupAuto_v1.7.0.exe" "%RELEASE_DIR%\DiskCleanupAuto_v1.7.0.exe" >nul 2>&1
if not exist "%RELEASE_DIR%\DiskCleanupAuto_v1.7.0.exe" goto :SKIP_PORTABLE_ZIP

echo [OK] Output file: "%RELEASE_DIR%\DiskCleanupAuto_v1.7.0.exe"
set "PORTABLE_STAGE=%SCRIPT_DIR%portable_staging"
if exist "%PORTABLE_STAGE%" rd /s /q "%PORTABLE_STAGE%" >nul 2>&1
mkdir "%PORTABLE_STAGE%\assets" >nul 2>&1
mkdir "%PORTABLE_STAGE%\docs" >nul 2>&1
copy /y "%RELEASE_DIR%\DiskCleanupAuto_v1.7.0.exe" "%PORTABLE_STAGE%\" >nul 2>&1
if exist "%SCRIPT_DIR%register_scheduler.bat" copy /y "%SCRIPT_DIR%register_scheduler.bat" "%PORTABLE_STAGE%\" >nul 2>&1
if exist "%SCRIPT_DIR%LICENSE" copy /y "%SCRIPT_DIR%LICENSE" "%PORTABLE_STAGE%\" >nul 2>&1
if exist "%SCRIPT_DIR%LICENSE_KO.txt" copy /y "%SCRIPT_DIR%LICENSE_KO.txt" "%PORTABLE_STAGE%\" >nul 2>&1
if exist "%SCRIPT_DIR%README.md" copy /y "%SCRIPT_DIR%README.md" "%PORTABLE_STAGE%\" >nul 2>&1
if exist "%SCRIPT_DIR%README_EN.md" copy /y "%SCRIPT_DIR%README_EN.md" "%PORTABLE_STAGE%\" >nul 2>&1
if exist "%SCRIPT_DIR%README_JA.md" copy /y "%SCRIPT_DIR%README_JA.md" "%PORTABLE_STAGE%\" >nul 2>&1
if exist "%SCRIPT_DIR%docs\*.md" copy /y "%SCRIPT_DIR%docs\*.md" "%PORTABLE_STAGE%\docs\" >nul 2>&1
if exist "%SCRIPT_DIR%assets\app.ico" (
    copy /y "%SCRIPT_DIR%assets\app.ico" "%PORTABLE_STAGE%\assets\app.ico" >nul 2>&1
) else if exist "%SCRIPT_DIR%app.ico" (
    copy /y "%SCRIPT_DIR%app.ico" "%PORTABLE_STAGE%\assets\app.ico" >nul 2>&1
)
powershell -NoProfile -Command "Compress-Archive -Path (Join-Path $env:PORTABLE_STAGE '*') -DestinationPath (Join-Path $env:RELEASE_DIR 'WindowsDiskCleanup_Portable_v1.7.0.zip') -Force" >nul 2>&1
if exist "%RELEASE_DIR%\WindowsDiskCleanup_Portable_v1.7.0.zip" echo [OK] Portable ZIP: "%RELEASE_DIR%\WindowsDiskCleanup_Portable_v1.7.0.zip"
if exist "%PORTABLE_STAGE%" rd /s /q "%PORTABLE_STAGE%" >nul 2>&1

:SKIP_PORTABLE_ZIP
echo.

REM -------------------------------------------------------------------------------
REM [6/7] Build Inno Setup Installer (if installer.iss exists)
REM -------------------------------------------------------------------------------
echo [6/7] Checking Inno Setup Compiler for installer packaging...
set "ISCC_EXE="
if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" set "ISCC_EXE=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if not defined ISCC_EXE if exist "C:\Program Files\Inno Setup 6\ISCC.exe" set "ISCC_EXE=C:\Program Files\Inno Setup 6\ISCC.exe"
if not defined ISCC_EXE if exist "C:\Inno Setup 6\ISCC.exe" set "ISCC_EXE=C:\Inno Setup 6\ISCC.exe"
if not defined ISCC_EXE (
    where iscc >nul 2>&1
    if %errorlevel% equ 0 set "ISCC_EXE=iscc"
)

if not defined ISCC_EXE goto :NO_ISCC
if not exist "%SCRIPT_DIR%installer.iss" goto :NO_ISCC
echo [*] Inno Setup compiler found: "%ISCC_EXE%"
echo [*] Compiling WindowsDiskCleanup_Setup_v1.7.0.exe...
if not exist "%SCRIPT_DIR%Output" mkdir "%SCRIPT_DIR%Output"
call "%ISCC_EXE%" "%SCRIPT_DIR%installer.iss"
if %errorlevel% neq 0 (
    echo [WARN] Inno Setup compilation returned error code %errorlevel%.
    goto :AFTER_ISCC
)
echo [OK] Installer compilation successful!
if exist "%SCRIPT_DIR%Output\WindowsDiskCleanup_Setup_v1.7.0.exe" (
    if exist "%RELEASE_DIR%\WindowsDiskCleanup_Setup_v1.7.0.exe" attrib -r "%RELEASE_DIR%\WindowsDiskCleanup_Setup_v1.7.0.exe" >nul 2>&1
    copy /y "%SCRIPT_DIR%Output\WindowsDiskCleanup_Setup_v1.7.0.exe" "%RELEASE_DIR%\" >nul 2>&1
    echo [OK] Installer copied to Release folder: "%RELEASE_DIR%\WindowsDiskCleanup_Setup_v1.7.0.exe"
)
goto :AFTER_ISCC

:NO_ISCC
echo [INFO] Inno Setup (ISCC.exe) not found on system or installer.iss missing. Skipping installer packaging.
echo        (Download Inno Setup from: https://jrsoftware.org/isdl.php)

:AFTER_ISCC
echo.

echo [7/7] Generating SHA256SUMS.txt & cleaning temporary build artifacts...
powershell -NoProfile -Command "$items = Get-ChildItem -Path $env:RELEASE_DIR -File | Where-Object { $_.Extension -in '.exe','.zip' } | Sort-Object Name; if ($items) { $lines = $items | ForEach-Object { '{0}  {1}' -f (Get-FileHash -Path $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant(), $_.Name }; Set-Content -Path (Join-Path $env:RELEASE_DIR 'SHA256SUMS.txt') -Value $lines -Encoding UTF8 }" >nul 2>&1
if exist "%BUILD_DIR%" rd /s /q "%BUILD_DIR%" >nul 2>&1
if exist "%DIST_DIR%" rd /s /q "%DIST_DIR%" >nul 2>&1
if exist "%SPEC_DIR%DiskCleanupAuto_v1.7.0.spec" del /f /q "%SPEC_DIR%DiskCleanupAuto_v1.7.0.spec" >nul 2>&1
if exist "%SCRIPT_DIR%__pycache__" rd /s /q "%SCRIPT_DIR%__pycache__" >nul 2>&1
echo [OK] Temporary artifacts cleaned.

color 0A
echo.
echo ===============================================================================
echo   [SUCCESS] Build completed successfully!
echo ===============================================================================
echo   [1] Portable EXE : %RELEASE_DIR%\DiskCleanupAuto_v1.7.0.exe
if exist "%RELEASE_DIR%\WindowsDiskCleanup_Portable_v1.7.0.zip" echo   [2] Portable ZIP : %RELEASE_DIR%\WindowsDiskCleanup_Portable_v1.7.0.zip
if exist "%RELEASE_DIR%\WindowsDiskCleanup_Setup_v1.7.0.exe" echo   [3] Setup EXE    : %RELEASE_DIR%\WindowsDiskCleanup_Setup_v1.7.0.exe
if exist "%RELEASE_DIR%\SHA256SUMS.txt" echo   [4] SHA256 Sums  : %RELEASE_DIR%\SHA256SUMS.txt
echo ===============================================================================
echo.

if exist "%RELEASE_DIR%\DiskCleanupAuto_v1.7.0.exe" start "" explorer.exe "%RELEASE_DIR%"

echo Press any key to exit...
pause >nul
exit /b 0

:ERR_PIP
color 0C
echo.
echo ===============================================================================
echo [ERROR] Failed to install PyInstaller via pip!
echo Please check your internet connection and try running:
echo   pip install pyinstaller
echo ===============================================================================
echo.
pause
exit /b 1

:ERR_BUILD
color 0C
echo.
echo ===============================================================================
echo [ERROR] Build failed! Check the log messages above.
echo ===============================================================================
echo.
pause
exit /b 1

:RUN_PY_BUILDER
echo [INFO] Launching Python-native builder (build_exe.py)...
echo.
where python >nul 2>&1
if %errorlevel% equ 0 (
    call python "%SCRIPT_DIR%build_exe.py"
) else (
    where py >nul 2>&1
    if %errorlevel% equ 0 (
        call py "%SCRIPT_DIR%build_exe.py"
    ) else (
        echo [WARN] python / py not on PATH. Falling back to batch search...
        goto :FALLBACK_BATCH_BUILD
    )
)
if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Python builder exited with code %errorlevel%.
    pause
    exit /b %errorlevel%
)
exit /b 0

:FALLBACK_BATCH_BUILD
echo [*] Running pure-batch fallback pipeline...
goto :AFTER_PY_CHECK
