#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[AhBiYout] Python to Portable Single EXE Auto Builder (v1.7.0)
Robust Python-native compiler runner that never crashes or closes silently.
Self-contained: auto-generates disk_cleanup_gui.py if missing.
"""

import sys
import os
import subprocess
import shutil
import time
import zipfile
import hashlib

DEFAULT_GUI_SOURCE = r'''"""
=============================================================================
 Windows Disk Cleanup Automated Runner (GUI Edition v1.7.0)
 Auto-configured Registry VolumeCaches, cleanmgr.exe, DISM/Storage Sense,
 Multi-Drive Pre-Scan, Dual Portable/Installed Mode & Settings Scheduler
 ----------------------------------------------------------------------------
 * 개발자: AhBiYout
 * Copyright (c) 2026 AhBiYout. All rights reserved.
 * 공식 Google 블로그: https://ahbiyoutvibe.blogspot.com/
=============================================================================
"""

import os
import sys
import time
import json
import copy
import locale
import warnings
import shutil
import hashlib
import tempfile
import urllib.request
import urllib.parse
import ctypes
from ctypes import wintypes
import subprocess
import threading
import webbrowser
import tkinter as tk
from tkinter import ttk

try:
    import winreg
except ImportError:
    winreg = None

_win32_types_initialized = False


class SHQUERYRBINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("i64Size", ctypes.c_longlong),
        ("i64NumItems", ctypes.c_longlong),
    ]


def _init_win32_types():
    """64비트 Windows에서 HANDLE/HWND 포인터 절단 방지를 위한 ctypes 시그니처 초기화"""
    global _win32_types_initialized
    if _win32_types_initialized or os.name != "nt":
        return
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        shell32 = ctypes.windll.shell32

        user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
        user32.FindWindowW.restype = wintypes.HWND
        user32.FindWindowExW.argtypes = [wintypes.HWND, wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR]
        user32.FindWindowExW.restype = wintypes.HWND
        user32.IsWindow.argtypes = [wintypes.HWND]
        user32.IsWindow.restype = wintypes.BOOL
        user32.IsWindowVisible.argtypes = [wintypes.HWND]
        user32.IsWindowVisible.restype = wintypes.BOOL
        user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        user32.GetWindowThreadProcessId.restype = wintypes.DWORD
        user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        user32.GetClientRect.restype = wintypes.BOOL
        user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        user32.PostMessageW.restype = wintypes.BOOL
        user32.RedrawWindow.argtypes = [wintypes.HWND, ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]
        user32.RedrawWindow.restype = wintypes.BOOL
        user32.EnumWindows.restype = wintypes.BOOL

        kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        kernel32.WaitForSingleObject.restype = wintypes.DWORD
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel32.CloseHandle.restype = wintypes.BOOL
        kernel32.GetLogicalDrives.argtypes = []
        kernel32.GetLogicalDrives.restype = wintypes.DWORD
        kernel32.GetDriveTypeW.argtypes = [wintypes.LPCWSTR]
        kernel32.GetDriveTypeW.restype = wintypes.UINT
        kernel32.GetDiskFreeSpaceExW.argtypes = [
            wintypes.LPCWSTR,
            ctypes.POINTER(ctypes.c_ulonglong),
            ctypes.POINTER(ctypes.c_ulonglong),
            ctypes.POINTER(ctypes.c_ulonglong),
        ]
        kernel32.GetDiskFreeSpaceExW.restype = wintypes.BOOL

        shell32.SHEmptyRecycleBinW.argtypes = [wintypes.HWND, wintypes.LPCWSTR, wintypes.DWORD]
        shell32.SHEmptyRecycleBinW.restype = ctypes.c_long
        shell32.SHQueryRecycleBinW.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(SHQUERYRBINFO)]
        shell32.SHQueryRecycleBinW.restype = ctypes.c_long
        _win32_types_initialized = True
    except Exception:
        pass


# =============================================================================
# 1. 관리자 권한 (UAC Elevation) 자동 확인 및 승격
# =============================================================================
def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def _sys32_exe(exe_name):
    """Windows System32 정식 실행 파일 경로를 반환하여 CWD 하이재킹을 방지합니다."""
    if os.name == "nt":
        sys32_path = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", exe_name)
        if os.path.exists(sys32_path):
            return sys32_path
    return exe_name


def elevate_admin():
    """관리자 권한이 없으면 UAC 승격 창을 띄워 다시 실행합니다."""
    if os.name != "nt":
        return
    if not is_admin():
        params = subprocess.list2cmdline(sys.argv[1:]) if sys.argv[1:] else ""
        if getattr(sys, "frozen", False):
            arg_str = params
        else:
            script = os.path.abspath(sys.argv[0])
            arg_str = f"{subprocess.list2cmdline([script])} {params}".strip()
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, arg_str, None, 1
        )
        os._exit(0)


# =============================================================================
# 2. 프로그램 정보, 실행 모드(포터블/인스톨) & 다국어 설정
# =============================================================================
CURRENT_VERSION = "v1.7.0"
APP_NAME = "Windows Disk Cleanup Automation Builder"
FLAG_NAME = "StateFlags0064"
SAGESET_ID = 64
SCHEDULE_TASK_NAME = "DiskCleanupAuto"
INSTALLED_MARKER_FILE = "installed.marker"
COMPANY_NAME = "AhBiYout"
DEVELOPER_NAME = "AhBiYout"
GITHUB_USER = "AhBiYout-all"
GITHUB_REPO = "windows-disk-cleanup-builder"
GITHUB_REPO_URL = f"https://github.com/{GITHUB_USER}/{GITHUB_REPO}"
GITHUB_RELEASES_URL = f"{GITHUB_REPO_URL}/releases"
GITHUB_API_LATEST = f"https://api.github.com/repos/{GITHUB_USER}/{GITHUB_REPO}/releases/latest"
BLOG_URL = "https://ahbiyoutvibe.blogspot.com/"
AFFILIATION_URL = "http://cisnet.co.kr"
AUTO_CLOSE_SEC = 5
SYSTEM_DRIVE = os.environ.get("SystemDrive", "C:").rstrip("\\/") or "C:"
SYSTEM_DRIVE_ROOT = f"{SYSTEM_DRIVE}\\"
WINDOWS_OLD_DIR = os.path.join(SYSTEM_DRIVE_ROOT, "Windows.old")

CLEANUP_ITEMS = [
    "Previous Installations",
    "Update Cleanup",
    "Delivery Optimization Files",
    "Temporary Files",
    "Recycle Bin",
    "Temporary Setup Files",
    "Setup Log Files",
    "Downloaded Program Files",
    "Internet Cache Files",
    "Old Chkdsk Files",
    "Thumbnail Cache",
    "Device Driver Packages",
    "DirectX Shader Cache",
    "System error memory dump files",
    "System error minidump files",
]

VALID_WEEKDAYS = ("SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT")

CLEANUP_ITEM_LABELS = {
    "ko": {
        "Previous Installations": "이전 Windows 설치",
        "Update Cleanup": "Windows 업데이트 정리",
        "Delivery Optimization Files": "배달 최적화 파일",
        "Temporary Files": "임시 파일",
        "Recycle Bin": "휴지통",
        "Temporary Setup Files": "임시 설치 파일",
        "Setup Log Files": "설치 로그 파일",
        "Downloaded Program Files": "다운로드한 프로그램 파일",
        "Internet Cache Files": "인터넷 임시 파일",
        "Old Chkdsk Files": "오래된 Chkdsk 파일",
        "Thumbnail Cache": "미리 보기 사진 (썸네일 캐시)",
        "Device Driver Packages": "장치 드라이버 패키지",
        "DirectX Shader Cache": "DirectX 셰이더 캐시",
        "System error memory dump files": "시스템 오류 메모리 덤프 파일",
        "System error minidump files": "시스템 오류 미니덤프 파일",
    },
    "en": {
        "Previous Installations": "Previous Windows Installations",
        "Update Cleanup": "Windows Update Cleanup",
        "Delivery Optimization Files": "Delivery Optimization Files",
        "Temporary Files": "Temporary Files",
        "Recycle Bin": "Recycle Bin",
        "Temporary Setup Files": "Temporary Setup Files",
        "Setup Log Files": "Setup Log Files",
        "Downloaded Program Files": "Downloaded Program Files",
        "Internet Cache Files": "Temporary Internet Files",
        "Old Chkdsk Files": "Old Chkdsk Files",
        "Thumbnail Cache": "Thumbnails (Thumbnail Cache)",
        "Device Driver Packages": "Device Driver Packages",
        "DirectX Shader Cache": "DirectX Shader Cache",
        "System error memory dump files": "System error memory dump files",
        "System error minidump files": "System error minidump files",
    },
    "ja": {
        "Previous Installations": "以前の Windows のインストール",
        "Update Cleanup": "Windows Update のクリーンアップ",
        "Delivery Optimization Files": "配信の最適化ファイル",
        "Temporary Files": "一時ファイル",
        "Recycle Bin": "ごみ箱",
        "Temporary Setup Files": "一時セットアップ ファイル",
        "Setup Log Files": "セットアップ ログ ファイル",
        "Downloaded Program Files": "ダウンロードされたプログラム ファイル",
        "Internet Cache Files": "インターネット一時ファイル",
        "Old Chkdsk Files": "古い Chkdsk ファイル",
        "Thumbnail Cache": "縮小表示 (サムネイル キャッシュ)",
        "Device Driver Packages": "デバイス ドライバー パッケージ",
        "DirectX Shader Cache": "DirectX シェーダー キャッシュ",
        "System error memory dump files": "システム エラー メモリ ダンプ ファイル",
        "System error minidump files": "システム エラー ミニダンプ ファイル",
    },
}

WEEKDAY_LABELS = {
    "ko": {
        "SUN": "일요일 (SUN)",
        "MON": "월요일 (MON)",
        "TUE": "화요일 (TUE)",
        "WED": "수요일 (WED)",
        "THU": "목요일 (THU)",
        "FRI": "금요일 (FRI)",
        "SAT": "토요일 (SAT)",
    },
    "en": {
        "SUN": "Sunday (SUN)",
        "MON": "Monday (MON)",
        "TUE": "Tuesday (TUE)",
        "WED": "Wednesday (WED)",
        "THU": "Thursday (THU)",
        "FRI": "Friday (FRI)",
        "SAT": "Saturday (SAT)",
    },
    "ja": {
        "SUN": "日曜日 (SUN)",
        "MON": "月曜日 (MON)",
        "TUE": "火曜日 (TUE)",
        "WED": "水曜日 (WED)",
        "THU": "木曜日 (THU)",
        "FRI": "金曜日 (FRI)",
        "SAT": "土曜日 (SAT)",
    },
}

VALID_STARTUP_DELAYS = (0, 10, 30, 60)

STARTUP_DELAY_LABELS = {
    "ko": {
        0: "즉시 시작",
        10: "10초 후 시작",
        30: "30초 후 시작",
        60: "1분 후 시작",
    },
    "en": {
        0: "Start Immediately",
        10: "Start in 10 seconds",
        30: "Start in 30 seconds",
        60: "Start in 1 minute",
    },
    "ja": {
        0: "すぐに開始",
        10: "10秒後に開始",
        30: "30秒後に開始",
        60: "1分後に開始",
    },
}


def _match_lang_code(loc_str):
    if not loc_str:
        return None
    lc = str(loc_str).lower()
    if lc.startswith("ja") or "japanese" in lc or "jpn" in lc:
        return "ja"
    if lc.startswith("en") or "english" in lc:
        return "en"
    if lc.startswith("ko") or "korean" in lc or "kor" in lc:
        return "ko"
    return None


def detect_system_lang():
    try:
        if os.name == "nt":
            try:
                lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
                primary = lang_id & 0x3FF
                if primary == 0x11:
                    return "ja"
                elif primary == 0x09:
                    return "en"
                elif primary == 0x12:
                    return "ko"
            except Exception:
                pass

        for env_key in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE"):
            env_val = os.environ.get(env_key)
            if env_val and env_val.upper() not in ("C", "POSIX", "C.UTF-8"):
                matched = _match_lang_code(env_val)
                if matched:
                    return matched

        try:
            loc, _ = locale.getlocale()
            matched = _match_lang_code(loc)
            if matched:
                return matched
        except Exception:
            pass

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            if hasattr(locale, "getdefaultlocale"):
                loc, _ = locale.getdefaultlocale()
                matched = _match_lang_code(loc)
                if matched:
                    return matched
    except Exception:
        pass
    return "ko"


LANG_LABELS = {
    "ko": "한국어 (KO)",
    "en": "English (EN)",
    "ja": "日本語 (JA)",
}

TRANSLATIONS = {
    "ko": {
        "title": f"AhBiYout Windows 디스크 클린 오토 ({CURRENT_VERSION})",
        "mode_portable": "포터블 안전 자동 모드 (무설정)",
        "mode_installed": "설치 프로필 모드 (맞춤 설정)",
        "btn_settings": "⚙ 환경설정",
        "prescan_loading": "드라이브 및 정리 예상 용량 스캔 중...",
        "prescan_summary": "💾 대상 드라이브: {drives} · 예상 확보: ~{est:.2f} GB (여유 {free:.1f} GB)",
        "preparing": "디스크 정리 작업을 준비하는 중...",
        "init_detail": "설정 플래그: {flag} ({count}개 항목)",
        "settings_idle_title": "⚙ 환경설정 모드 (메인 정리 실행 안 함)",
        "settings_idle_detail": "설정을 저장하면 메인 정리 작업 없이 설정만 반영됩니다. 실행하려면 '지금 실행'을 누르세요.",
        "autostart_wait_title": "⏳ 저장된 설정으로 자동 정리를 곧 시작합니다...",
        "autostart_countdown_title": "⏳ {sec}초 후 저장된 설정으로 자동 정리를 시작합니다...",
        "autostart_wait_detail": "상단 '⚙ 환경설정'을 클릭하면 메인 실행을 취소하고 설정만 저장할 수 있습니다.",
        "autostart_dlg_title": "⏳ 디스크 자동 정리 시작 대기",
        "autostart_dlg_header": "잠시 후 저장된 설정으로 디스크 정리를 시작합니다",
        "autostart_dlg_countdown": "{sec}초 후 자동으로 정리가 시작됩니다 (총 대기: {total}초)",
        "autostart_dlg_paused": "⏸ 카운트다운이 일시중지되었습니다 ({sec}초 남음)",
        "autostart_dlg_desc": "원하지 않으시면 아래 '자동 실행 취소' 버튼을 눌러 정리를 중단할 수 있습니다.",
        "autostart_dlg_btn_cancel": "✖ 자동 실행 취소",
        "autostart_dlg_btn_run": "▶ 지금 바로 시작",
        "autostart_dlg_btn_settings": "⚙ 환경설정",
        "btn_run_now": "▶ 지금 정리 실행",
        "btn_pause": "⏸ 일시중지",
        "btn_resume": "▶ 계속 진행",
        "btn_stop": "⏹ 중지",
        "paused_title": "⏸ 디스크 정리가 일시중지되었습니다",
        "paused_detail": "'▶ 계속 진행'을 누르면 이어서 진행하고, '⏹ 중지'를 누르면 취소합니다.",
        "stopped_title": "⏹ 사용자가 디스크 정리 작업을 중지했습니다",
        "stopped_detail": "진행 중인 정리 작업이 중단되었습니다. 다시 시작하려면 '▶ 지금 정리 실행'을 누르세요.",
        "step1": "1단계: 관리자 권한 및 실행 환경 확인 완료",
        "step1_detail": "선택된 프로필과 대상 드라이브({drives}) 구성을 준비 중입니다...",
        "step2_start": "2단계: 레지스트리 정리 항목 ({count}개) 활성화 시작...",
        "step2_detail": "대상 플래그: {flag}",
        "step2_reg": "2단계: 레지스트리 항목 등록 중... [{idx}/{total}]",
        "step2_done": "2단계 완료: 총 {configured}/{total}개 항목 활성화 완료",
        "step2_done_detail": "다음 단계인 Windows 디스크 정리 엔진(cleanmgr.exe)을 호출합니다...",
        "recycle_title": "멀티 드라이브 휴지통 비우기 실행 중...",
        "recycle_detail": "SHEmptyRecycleBinW API로 {drives} 드라이브의 휴지통을 비웁니다.",
        "sec_fmt": "{secs:.1f}초",
        "min_sec_fmt": "{mins}분 {rem:.1f}초",
        "step3_closed": "3단계: cleanmgr 작업 완료 감지 (⏱️ {time} 경과)",
        "step3_closed_detail": "디스크 정리 창 닫힘 감지됨 · 프로세스 핸들 및 잔여 세션 즉시 해제 중...",
        "step3_visible": "3단계: Windows 디스크 정리 실행 중... (⏱️ {time} 경과)",
        "step3_visible_detail": "cleanmgr UI/진행 다이얼로그 실시간 후킹 중 (총 {configured}개 항목 직렬 정리)",
        "step3_running": "3단계: Windows 디스크 정리 순차 실행 중... (⏱️ {time} 경과)",
        "step3_running_update_detail": "cleanmgr 엔진이 {configured}개 등록 항목을 순서대로(직렬) 정리하고 있습니다.\n(※ 'Windows 업데이트 정리' 등 대용량 항목 처리 시 수 분 소요 가능)",
        "step3_running_detail": "cleanmgr 엔진이 {configured}개 등록 항목을 순서대로(직렬) 정리하고 있습니다.",
        "storage_sense_title": "3-2단계: Windows 11 Storage Sense · 배달 최적화 캐시 정리 중...",
        "storage_sense_detail": "임시 캐시, 배달 최적화 잔여 파일 및 SilentCleanup 저장 공간 정리를 실행합니다.",
        "dism_title": "3-3단계: Windows DISM WinSxS 컴포넌트 저장소 정리 중... (⏱️ {time} 경과)",
        "dism_detail": "Dism.exe /StartComponentCleanup 실행 중 (대체된 업데이트 구성 요소 안전 압축/삭제)...",
        "step4": "4단계: 백그라운드 프로세스 및 윈도우 잔상 갱신 중...",
        "step4_detail": "cleanmgr/DISM 유휴 프로세스 정리 및 고스트 창(DWM 잔상) 즉시 소거 완료",
        "winold_not_found": "{path} 폴더가 존재하지 않거나 이미 정리되었습니다.",
        "winold_scan": "안전 점검: Windows.old 사용자 파일 가드레일 검사 중...",
        "winold_scan_detail": "{path}\\Users 내 개인 파일 잔여 여부를 점검합니다.",
        "winold_guard_title": "⚠️ [안전 가드레일] Windows.old 개인 파일 {count}건 발견 · 삭제 건너뜀",
        "winold_guard_detail": "보호된 파일 감지됨({samples}) — 데이터 보호를 위해 삭제를 건너뛰었습니다.",
        "winold_guard_btn": "🔍 감지된 파일 목록 보기 ({count}건)",
        "winold_guard_dlg_title": "⚠️ Windows.old 개인 파일 감지 목록 (안전 건너뜀)",
        "winold_guard_dlg_desc": "데이터 유실 방지를 위해 Windows.old 자동 삭제를 건너뛰었습니다.\n아래 경로에서 필요한 파일을 백업한 뒤 정리하세요 (총 {count}건 탐지):",
        "winold_p1": "Windows.old 강제 정리 [1/3]: NTFS 소유권 탈취 중 (takeown)...",
        "winold_p1_detail": "{path} 및 하위 트리 전체의 관리자(Administrators) 소유권을 확보합니다.",
        "winold_p2": "Windows.old 강제 정리 [2/3]: ACL 모든 권한 부여 중 (icacls)...",
        "winold_p2_detail": "Administrators 그룹에 모든 파일/디렉터리 F(Full Control) 권한을 상속 주입합니다.",
        "winold_p3": "Windows.old 강제 정리 [3/3]: 디렉터리 트리 완전 소거 중 (rd /s /q)...",
        "winold_p3_detail": "읽기 전용/시스템 속성 해제 및 Windows.old 폴더 영구 삭제를 진행합니다.",
        "winold_ok": "✨ Windows.old 완전 소거 성공!",
        "winold_ok_detail": "{path} 폴더가 100% 영구 삭제되었습니다.",
        "winold_ok_ret": "{path} 폴더가 100% 완전 소거되었습니다.",
        "winold_partial": "Windows.old 정리 완료",
        "winold_partial_detail": "일부 백그라운드 락 파일을 제외한 대다수 기가바이트 데이터가 정리되었습니다.",
        "winold_partial_ret": "일부 잠긴 파일 제외 대부분 삭제됨",
        "freed_fmt": " · 💾 전체 확보 +{diff:.2f} GB",
        "free_fmt": " · 💾 {drives} 여유 {free:.1f} GB",
        "mouse_close_title": "✨ 디스크 정리 완료!",
        "mouse_close_detail": "마우스 감지: 창을 즉시 닫습니다...",
        "step5_status": "5단계: ✨ 모든 디스크 정리 완료! (소요: {time}{freed})",
        "step5_detail": "⏱️ {sec}초 후 자동 종료 (💡 마우스를 창 위로 올리면 즉시 닫힙니다)",
        "step5_wait_dialog": "⏸️ 환경설정 또는 안내 창이 닫히면 자동으로 종료됩니다.",
        "error_title": "❌ 오류 발생",
        "releases": "📦 최신 릴리스",
        "blog": "📝 AhBiYoutVibe 블로그",
        "github": "🐙 GitHub",
        "affiliation": "소속회사: (주)청운정보시스템 ( cisnet.co.kr )",
        "comment_prefix": "자동 생성된 디스크 정리 스크립트 (AhBiYout Windows Disk Cleanup Auto)",
        "upd_win_title": "🚀 새로운 업데이트 알림 (GitHub Releases)",
        "upd_header": "새로운 버전({latest})이 출시되었습니다!",
        "upd_sub": "현재 버전: {current}  ->  최신 배포 버전: {latest}",
        "upd_body": "자동 업데이트를 진행하기 전에 아래 내용을 확인해 주세요.\n\n• 저장소: {repo}\n• 릴리스: {url}\n• 패치 요약: {notes}",
        "upd_default_notes": "Windows 11 DISM/Storage Sense 정리 및 멀티 드라이브 지원 개선",
        "upd_mode_installer": "📦 업데이트 방식: 설치형 인스톨러 자동 업그레이드 ({asset}, {mb:.1f} MB)",
        "upd_mode_portable": "⚡ 업데이트 방식: 포터블 EXE 셀프 교체 후 재시작 ({asset}, {mb:.1f} MB)",
        "upd_mode_browser": "🌐 업데이트 방식: GitHub 릴리스 페이지 수동 다운로드 ({reason})",
        "upd_reason_unfrozen": "Python 원본 스크립트(.py) 실행 환경",
        "upd_reason_no_asset": "직접 다운로드 가능한 실행 파일 없음",
        "upd_sha_badge": "🔒 SHA256SUMS.txt 무결성 해시 자동 검증 적용",
        "upd_btn_dl": "⚡ 확인 및 자동 업데이트",
        "upd_btn_web": "🌐 GitHub 열기",
        "upd_btn_cancel_dl": "다운로드 취소",
        "upd_btn_close": "나중에",
        "upd_prog_dl": "⬇️ 다운로드 중... {pct}% ({done_mb:.1f} / {total_mb:.1f} MB)",
        "upd_prog_sha": "🔒 SHA-256 무결성 해시 검증 중...",
        "upd_prog_apply": "🚀 검증 완료! 새 버전을 적용하고 재시작합니다...",
        "upd_err_msg": "❌ 업데이트 실패: {err}",
        "upd_err_sha_mismatch": "SHA-256 해시 불일치로 보안상 중단되었습니다.",
        "upd_err_untrusted": "신뢰할 수 없는 다운로드 경로가 차단되었습니다.",
        "upd_cancelled": "⚪ 사용자가 업데이트 다운로드를 취소했습니다.",
        "set_win_title": "⚙ 환경설정 및 예약 스케줄 관리 (인스톨 모드)",
        "set_lang_label": "표시 언어:",
        "set_tab_items": "정리 항목",
        "set_tab_behavior": "드라이브 · 동작",
        "set_tab_schedule": "자동 스케줄",
        "set_select_all": "전체 선택",
        "set_deselect_all": "전체 해제",
        "set_opt_recycle": "휴지통 직접 비우기 (SHEmptyRecycleBinW)",
        "set_opt_dism": "Windows 11 DISM 컴포넌트 정리 (/StartComponentCleanup)",
        "set_opt_storage_sense": "Windows 11 Storage Sense · 배달 최적화 캐시 정리",
        "set_open_storagesense": "🪟 Windows 11 스토리지 센스(저장 공간) 시스템 설정 열기",
        "set_opt_winold": "Windows.old 안전 가드레일 검사 및 강제 정리",
        "set_drive_label": "대상 드라이브 범위:",
        "set_drive_all": "모든 로컬 고정 드라이브 (C:, D: 등 전체)",
        "set_drive_sys": "시스템 드라이브만 ({drive} 전용)",
        "set_startup_delay_label": "앱 실행 시 정리 시작 방식:",
        "set_autoclose_label": "완료 후 자동 종료 대기 시간(초):",
        "set_opt_sound": "완료 시 시스템 알림음 재생",
        "set_opt_updates": "GitHub Releases 새 버전 자동 확인",
        "set_sched_enable": "Windows 작업 스케줄러 자동 정리 활성화",
        "set_sched_freq": "실행 주기:",
        "set_freq_daily": "매일 (Daily)",
        "set_freq_weekly": "매주 (Weekly)",
        "set_freq_monthly": "매월 (Monthly)",
        "set_sched_weekday": "요일 (매주 선택 시):",
        "set_sched_monthday": "실행 일자 (매월 1~28일):",
        "set_sched_time": "실행 시각 (HH:MM, 24시간):",
        "set_sched_status_on": "현재 작업 스케줄러 상태: ✅ 등록됨 ({task})",
        "set_sched_status_off": "현재 작업 스케줄러 상태: ⚪ 미등록",
        "set_btn_reset": "기본값 복원",
        "set_btn_save": "저장",
        "set_btn_save_run": "저장 후 지금 실행",
        "set_btn_close": "닫기",
        "set_saved_msg": "✅ 설정 및 스케줄러가 저장되었습니다.",
        "set_sched_err": "⚠️ 설정은 저장되었으나 작업 스케줄러 반영에 실패했습니다: {err}",
    },
    "en": {
        "title": f"AhBiYout Windows Disk Cleanup Auto ({CURRENT_VERSION})",
        "mode_portable": "Portable Safe Auto Mode (Stateless)",
        "mode_installed": "Installed Profile Mode (Configurable)",
        "btn_settings": "⚙ Settings",
        "prescan_loading": "Scanning fixed drives and reclaimable space...",
        "prescan_summary": "💾 Drives: {drives} · Est. Reclaimable: ~{est:.2f} GB ({free:.1f} GB free)",
        "preparing": "Preparing disk cleanup tasks...",
        "init_detail": "Target Flag: {flag} ({count} items)",
        "settings_idle_title": "⚙ Settings Mode (Main Cleanup Paused)",
        "settings_idle_detail": "Save settings without running cleanup, or click 'Run Cleanup Now' when ready.",
        "autostart_wait_title": "⏳ Auto-starting cleanup with saved preferences...",
        "autostart_countdown_title": "⏳ Auto-starting cleanup in {sec}s with saved preferences...",
        "autostart_wait_detail": "Click '⚙ Settings' above to cancel cleanup and configure settings only.",
        "autostart_dlg_title": "⏳ Scheduled Cleanup Starting Soon",
        "autostart_dlg_header": "Disk cleanup will start shortly with saved preferences",
        "autostart_dlg_countdown": "Starting automatically in {sec}s (Wait time: {total}s)",
        "autostart_dlg_paused": "⏸ Countdown paused ({sec}s remaining)",
        "autostart_dlg_desc": "Click 'Cancel Cleanup' below if you wish to abort this run.",
        "autostart_dlg_btn_cancel": "✖ Cancel Cleanup",
        "autostart_dlg_btn_run": "▶ Start Now",
        "autostart_dlg_btn_settings": "⚙ Settings",
        "btn_run_now": "▶ Run Cleanup Now",
        "btn_pause": "⏸ Pause",
        "btn_resume": "▶ Resume",
        "btn_stop": "⏹ Stop",
        "paused_title": "⏸ Disk cleanup is paused",
        "paused_detail": "Click '▶ Resume' to continue or '⏹ Stop' to cancel cleanup.",
        "stopped_title": "⏹ Disk cleanup stopped by user",
        "stopped_detail": "Cleanup execution was halted. Click '▶ Run Cleanup Now' to start again.",
        "step1": "Step 1: Admin privileges and environment confirmed",
        "step1_detail": "Preparing selected profile and drives ({drives})...",
        "step2_start": "Step 2: Activating registry cleanup items ({count} items)...",
        "step2_detail": "Target Flag: {flag}",
        "step2_reg": "Step 2: Registering registry items... [{idx}/{total}]",
        "step2_done": "Step 2 Done: {configured}/{total} cleanup items activated",
        "step2_done_detail": "Launching Windows Disk Cleanup engine (cleanmgr.exe)...",
        "recycle_title": "Emptying Multi-Drive Recycle Bin...",
        "recycle_detail": "Emptying Recycle Bin across {drives} via SHEmptyRecycleBinW API.",
        "sec_fmt": "{secs:.1f}s",
        "min_sec_fmt": "{mins}m {rem:.1f}s",
        "step3_closed": "Step 3: cleanmgr completion detected (⏱️ {time} elapsed)",
        "step3_closed_detail": "Cleanup dialog closed · Releasing process handles & leftover sessions...",
        "step3_visible": "Step 3: Running Windows Disk Cleanup... (⏱️ {time} elapsed)",
        "step3_visible_detail": "Hooking cleanmgr progress dialog in real time ({configured} items sequential)",
        "step3_running": "Step 3: Running Windows Disk Cleanup sequentially... (⏱️ {time} elapsed)",
        "step3_running_update_detail": "cleanmgr engine is sequentially cleaning {configured} registered items.\n(Note: Large items like Windows Update Cleanup may take several minutes)",
        "step3_running_detail": "cleanmgr engine is sequentially cleaning {configured} registered items.",
        "storage_sense_title": "Step 3-2: Cleaning Windows 11 Storage Sense & Delivery Optimization...",
        "storage_sense_detail": "Purging temp caches, Delivery Optimization files, and SilentCleanup storage cache.",
        "dism_title": "Step 3-3: Running Windows DISM WinSxS Component Cleanup... (⏱️ {time} elapsed)",
        "dism_detail": "Executing Dism.exe /StartComponentCleanup to safely clean superseded components...",
        "step4": "Step 4: Cleaning background processes & refreshing shell...",
        "step4_detail": "Terminated residual cleanmgr/DISM processes & cleared DWM ghost icons",
        "winold_not_found": "{path} does not exist or has already been cleaned.",
        "winold_scan": "Safety Check: Scanning Windows.old user files guardrail...",
        "winold_scan_detail": "Checking {path}\\Users for unbacked personal files.",
        "winold_guard_title": "⚠️ [Safe-Guard] {count} personal files found in Windows.old · Skipped",
        "winold_guard_detail": "Detected ({samples}) — Deletion skipped safely to protect your data.",
        "winold_guard_btn": "🔍 View Detected Files ({count})",
        "winold_guard_dlg_title": "⚠️ Windows.old Personal Files Detected (Safe-Guard Skip)",
        "winold_guard_dlg_desc": "Automatic deletion of Windows.old was skipped to prevent data loss.\nPlease back up any needed files from the paths below ({count} detected):",
        "winold_p1": "Windows.old Force Purge [1/3]: Taking NTFS ownership (takeown)...",
        "winold_p1_detail": "Acquiring Administrators ownership across {path} tree.",
        "winold_p2": "Windows.old Force Purge [2/3]: Granting ACL Full Control (icacls)...",
        "winold_p2_detail": "Granting Full Control (F) permissions to Administrators recursively.",
        "winold_p3": "Windows.old Force Purge [3/3]: Removing directory tree (rd /s /q)...",
        "winold_p3_detail": "Clearing read-only/system attributes and permanently deleting Windows.old.",
        "winold_ok": "✨ Windows.old purged completely!",
        "winold_ok_detail": "{path} has been 100% permanently deleted.",
        "winold_ok_ret": "{path} was 100% completely deleted.",
        "winold_partial": "Windows.old cleanup completed",
        "winold_partial_detail": "Most gigabytes were freed except a few files locked in background.",
        "winold_partial_ret": "Deleted most files except locked entries",
        "freed_fmt": " · 💾 Freed +{diff:.2f} GB total",
        "free_fmt": " · 💾 {drives} Free {free:.1f} GB",
        "mouse_close_title": "✨ Disk Cleanup Complete!",
        "mouse_close_detail": "Mouse detected: Closing window immediately...",
        "step5_status": "Step 5: ✨ All disk cleanup tasks completed! (Time: {time}{freed})",
        "step5_detail": "⏱️ Auto-closing in {sec}s (💡 Hover mouse over window to close immediately)",
        "step5_wait_dialog": "⏸️ Window will auto-close once Settings or Info dialogs are closed.",
        "error_title": "❌ Error Occurred",
        "releases": "📦 Latest Releases",
        "blog": "📝 AhBiYoutVibe Blog",
        "github": "🐙 GitHub",
        "affiliation": "Affiliation: (주)청운정보시스템 ( cisnet.co.kr )",
        "comment_prefix": "Auto-generated Disk Cleanup Script (AhBiYout Windows Disk Cleanup Auto)",
        "upd_win_title": "🚀 New Update Available (GitHub Releases)",
        "upd_header": "A new version ({latest}) is available!",
        "upd_sub": "Current: {current}  ->  Latest: {latest}",
        "upd_body": "Please confirm before starting the self-update process.\n\n• Repo: {repo}\n• Release: {url}\n• Notes: {notes}",
        "upd_default_notes": "Windows 11 DISM/Storage Sense cleanup & multi-drive improvements",
        "upd_mode_installer": "📦 Update Method: Installer Auto-Upgrade ({asset}, {mb:.1f} MB)",
        "upd_mode_portable": "⚡ Update Method: Portable EXE Self-Replace & Relaunch ({asset}, {mb:.1f} MB)",
        "upd_mode_browser": "🌐 Update Method: Manual Download via GitHub ({reason})",
        "upd_reason_unfrozen": "Running from Python source (.py)",
        "upd_reason_no_asset": "No compatible binary asset found",
        "upd_sha_badge": "🔒 SHA256SUMS.txt integrity verification enabled",
        "upd_btn_dl": "⚡ Confirm & Self-Update",
        "upd_btn_web": "🌐 Open GitHub",
        "upd_btn_cancel_dl": "Cancel Download",
        "upd_btn_close": "Later",
        "upd_prog_dl": "⬇️ Downloading... {pct}% ({done_mb:.1f} / {total_mb:.1f} MB)",
        "upd_prog_sha": "🔒 Verifying SHA-256 checksum...",
        "upd_prog_apply": "🚀 Verified! Applying update and relaunching...",
        "upd_err_msg": "❌ Self-update failed: {err}",
        "upd_err_sha_mismatch": "Aborted due to SHA-256 checksum mismatch.",
        "upd_err_untrusted": "Untrusted download URL was blocked.",
        "upd_cancelled": "⚪ Update download cancelled by user.",
        "set_win_title": "⚙ Preferences & Task Scheduler (Installed Mode)",
        "set_lang_label": "Language:",
        "set_tab_items": "Cleanup Items",
        "set_tab_behavior": "Drives & Behavior",
        "set_tab_schedule": "Scheduler",
        "set_select_all": "Select All",
        "set_deselect_all": "Clear All",
        "set_opt_recycle": "Empty Recycle Bin directly (SHEmptyRecycleBinW)",
        "set_opt_dism": "Windows 11 DISM Component Cleanup (/StartComponentCleanup)",
        "set_opt_storage_sense": "Windows 11 Storage Sense & Delivery Optimization cache",
        "set_open_storagesense": "🪟 Open Windows 11 Storage Sense System Settings",
        "set_opt_winold": "Windows.old Safe-Guard scan & forced purge",
        "set_drive_label": "Target Drive Scope:",
        "set_drive_all": "All Local Fixed Drives (C:, D:, etc.)",
        "set_drive_sys": "System Drive Only ({drive} only)",
        "set_startup_delay_label": "Cleanup start delay on launch:",
        "set_autoclose_label": "Auto-close countdown after completion (sec):",
        "set_opt_sound": "Play completion sound notification",
        "set_opt_updates": "Check GitHub Releases for updates automatically",
        "set_sched_enable": "Enable Windows Task Scheduler auto-cleanup",
        "set_sched_freq": "Frequency:",
        "set_freq_daily": "Daily",
        "set_freq_weekly": "Weekly",
        "set_freq_monthly": "Monthly",
        "set_sched_weekday": "Weekday (for Weekly):",
        "set_sched_monthday": "Day of Month (1–28, for Monthly):",
        "set_sched_time": "Run Time (HH:MM, 24h):",
        "set_sched_status_on": "Task Scheduler Status: ✅ Registered ({task})",
        "set_sched_status_off": "Task Scheduler Status: ⚪ Not Registered",
        "set_btn_reset": "Reset Defaults",
        "set_btn_save": "Save",
        "set_btn_save_run": "Save & Run Now",
        "set_btn_close": "Close",
        "set_saved_msg": "✅ Preferences & schedule saved successfully.",
        "set_sched_err": "⚠️ Settings saved, but failed to update Task Scheduler: {err}",
    },
    "ja": {
        "title": f"AhBiYout Windows ディスククリーンオート ({CURRENT_VERSION})",
        "mode_portable": "ポータブル安全自動モード (設定レス)",
        "mode_installed": "インストール構成モード (環境設定対応)",
        "btn_settings": "⚙ 環境設定",
        "prescan_loading": "固定ドライブと削減見込容量をスキャン中...",
        "prescan_summary": "💾 対象ドライブ: {drives} · 削減見込: 約 {est:.2f} GB (空き {free:.1f} GB)",
        "preparing": "ディスククリーンアップの準備中...",
        "init_detail": "設定フラグ: {flag} ({count} 項目)",
        "settings_idle_title": "⚙ 環境設定モード (メイン処理は実行しません)",
        "settings_idle_detail": "クリーンアップを実行せずに設定のみ保存できます。実行する場合は「今すぐ実行」を押してください。",
        "autostart_wait_title": "⏳ 保存済みの設定で自動クリーンアップを開始します...",
        "autostart_countdown_title": "⏳ {sec}秒後に保存済みの設定で自動クリーンアップを開始します...",
        "autostart_wait_detail": "上部の「⚙ 環境設定」をクリックすると処理を中止し設定のみ保存できます。",
        "autostart_dlg_title": "⏳ 自動クリーンアップ開始待機",
        "autostart_dlg_header": "間もなく保存済みの設定でクリーンアップを開始します",
        "autostart_dlg_countdown": "{sec}秒後に自動的にクリーンアップを開始します (待機: {total}秒)",
        "autostart_dlg_paused": "⏸ カウントダウンを一時停止しました (残り {sec}秒)",
        "autostart_dlg_desc": "実行を取り消す場合は下の「自動実行をキャンセル」をクリックしてください。",
        "autostart_dlg_btn_cancel": "✖ 自動実行をキャンセル",
        "autostart_dlg_btn_run": "▶ 今すぐ開始",
        "autostart_dlg_btn_settings": "⚙ 環境設定",
        "btn_run_now": "▶ 今すぐ実行",
        "btn_pause": "⏸ 一時停止",
        "btn_resume": "▶ 再開",
        "btn_stop": "⏹ 停止",
        "paused_title": "⏸ ディスククリーンアップを一時停止しました",
        "paused_detail": "「▶ 再開」で続行、または「⏹ 停止」で中止します。",
        "stopped_title": "⏹ ユーザーによりクリーンアップが停止されました",
        "stopped_detail": "処理が中断されました。やり直す場合は「▶ 今すぐ実行」をクリックしてください。",
        "step1": "ステップ1: 管理者権限と実行環境の確認完了",
        "step1_detail": "選択されたプロファイルと対象ドライブ ({drives}) を準備しています...",
        "step2_start": "ステップ2: レジストリクリーンアップ項目 ({count}件) の有効化を開始...",
        "step2_detail": "対象フラグ: {flag}",
        "step2_reg": "ステップ2: レジストリ項目を登録中... [{idx}/{total}]",
        "step2_done": "ステップ2完了: 合計 {configured}/{total} 件の項目を有効化しました",
        "step2_done_detail": "次のステップとして Windows ディスククリーンアップ (cleanmgr.exe) を起動します...",
        "recycle_title": "マルチドライブのごみ箱を空にしています...",
        "recycle_detail": "SHEmptyRecycleBinW API で {drives} のごみ箱を空にします。",
        "sec_fmt": "{secs:.1f}秒",
        "min_sec_fmt": "{mins}分 {rem:.1f}秒",
        "step3_closed": "ステップ3: cleanmgr 完了を検知 (⏱️ {time} 経過)",
        "step3_closed_detail": "クリーンアップウィンドウ終了を検知 · ハンドルと残留セッションを解放中...",
        "step3_visible": "ステップ3: Windows ディスククリーンアップ実行中... (⏱️ {time} 経過)",
        "step3_visible_detail": "cleanmgr 進行ダイアログをリアルタイム監視中 (計 {configured} 項目順次実行)",
        "step3_running": "ステップ3: Windows ディスククリーンアップを順次実行中... (⏱️ {time} 経過)",
        "step3_running_update_detail": "cleanmgr エンジンが登録済みの {configured} 項目を順次クリーンアップしています。\n(※ Windows Update のクリーンアップ等は数分かかる場合があります)",
        "step3_running_detail": "cleanmgr エンジンが登録済みの {configured} 項目を順次クリーンアップしています。",
        "storage_sense_title": "ステップ3-2: Windows 11 ストレージセンサー・配信の最適化キャッシュ整理中...",
        "storage_sense_detail": "一時ファイル、配信の最適化キャッシュ、SilentCleanup を実行しています。",
        "dism_title": "ステップ3-3: Windows DISM WinSxS コンポーネント整理中... (⏱️ {time} 経過)",
        "dism_detail": "Dism.exe /StartComponentCleanup により不要な古いコンポーネントを安全に整理しています...",
        "step4": "ステップ4: バックグラウンドプロセスの整理とシェル更新中...",
        "step4_detail": "cleanmgr/DISM プロセス整理およびゴースト残像(DWM)の消去完了",
        "winold_not_found": "{path} フォルダは存在しないか、すでに削除されています。",
        "winold_scan": "安全確認: Windows.old ユーザーファイルガードレール検査中...",
        "winold_scan_detail": "{path}\\Users 内の個人ファイル残存を確認しています。",
        "winold_guard_title": "⚠️ [安全ガードレール] Windows.old に個人ファイル {count}件検出 · スキップ",
        "winold_guard_detail": "個人ファイル検出 ({samples}) — データ保護のため削除を安全にスキップしました。",
        "winold_guard_btn": "🔍 検出ファイル一覧を表示 ({count}件)",
        "winold_guard_dlg_title": "⚠️ Windows.old 個人ファイル検出一覧 (安全スキップ)",
        "winold_guard_dlg_desc": "データ損失を防ぐため Windows.old の自動削除をスキップしました。\n以下のパスから必要なファイルをバックアップしてください（計 {count}件検出）:",
        "winold_p1": "Windows.old 強制削除 [1/3]: NTFS 所有権を取得中 (takeown)...",
        "winold_p1_detail": "{path} 配下全体の Administrators 所有権を取得します。",
        "winold_p2": "Windows.old 強制削除 [2/3]: ACL フルコントロール付与中 (icacls)...",
        "winold_p2_detail": "Administrators グループへ全ファイル・フォルダのフルコントロール権限を付与します。",
        "winold_p3": "Windows.old 強制削除 [3/3]: ディレクトリツリー完全削除中 (rd /s /q)...",
        "winold_p3_detail": "読み取り専用/システム属性を解除し Windows.old を完全に削除しています。",
        "winold_ok": "✨ Windows.old の完全削除に成功しました！",
        "winold_ok_detail": "{path} フォルダが 100% 完全に削除されました。",
        "winold_ok_ret": "{path} フォルダが 100% 完全に消去されました。",
        "winold_partial": "Windows.old クリーンアップ完了",
        "winold_partial_detail": "ロック中の一部ファイルを除く大半のデータが解放されました。",
        "winold_partial_ret": "一部ロックされたファイルを除き大半を削除済み",
        "freed_fmt": " · 💾 合計 +{diff:.2f} GB 確保",
        "free_fmt": " · 💾 {drives} 空き {free:.1f} GB",
        "mouse_close_title": "✨ クリーンアップ完了！",
        "mouse_close_detail": "マウス操作を検知: ウィンドウを即座に閉じます...",
        "step5_status": "ステップ5: ✨ すべてのディスククリーンアップが完了しました！ (所要: {time}{freed})",
        "step5_detail": "⏱️ {sec}秒後に自動終了 (💡 ウィンドウにマウスを合わせると即時に閉じます)",
        "step5_wait_dialog": "⏸️ 環境設定または案内ダイアログが閉じられると自動終了します。",
        "error_title": "❌ エラー発生",
        "releases": "📦 最新リリース",
        "blog": "📝 AhBiYoutVibe ブログ",
        "github": "🐙 GitHub",
        "affiliation": "所属会社: (주)청운정보시스템 ( cisnet.co.kr )",
        "comment_prefix": "自動生成されたディスククリーンアップスクリプト (AhBiYout Windows Disk Cleanup Auto)",
        "upd_win_title": "🚀 新しいアップデートのお知らせ (GitHub Releases)",
        "upd_header": "新しいバージョン ({latest}) がリリースされました！",
        "upd_sub": "現在のバージョン: {current}  ->  最新バージョン: {latest}",
        "upd_body": "セルフアップデートを実行する前に以下の内容をご確認ください。\n\n• リポジトリ: {repo}\n• リリース: {url}\n• 更新内容: {notes}",
        "upd_default_notes": "Windows 11 DISM/ストレージセンサー整理とマルチドライブ対応強化",
        "upd_mode_installer": "📦 更新方式: インストーラー自動アップグレード ({asset}, {mb:.1f} MB)",
        "upd_mode_portable": "⚡ 更新方式: ポータブル EXE 直接置換＆再起動 ({asset}, {mb:.1f} MB)",
        "upd_mode_browser": "🌐 更新方式: GitHub リリースから手動ダウンロード ({reason})",
        "upd_reason_unfrozen": "Python スクリプト (.py) 実行環境",
        "upd_reason_no_asset": "直接ダウンロード可能な実行ファイルなし",
        "upd_sha_badge": "🔒 SHA256SUMS.txt 整合性ハッシュ検証対応",
        "upd_btn_dl": "⚡ 確認して自動更新",
        "upd_btn_web": "🌐 GitHub を開く",
        "upd_btn_cancel_dl": "ダウンロード中止",
        "upd_btn_close": "後で",
        "upd_prog_dl": "⬇️ ダウンロード中... {pct}% ({done_mb:.1f} / {total_mb:.1f} MB)",
        "upd_prog_sha": "🔒 SHA-256 整合性ハッシュを検証中...",
        "upd_prog_apply": "🚀 検証完了！新バージョンを適用して再起動します...",
        "upd_err_msg": "❌ セルフアップデート失敗: {err}",
        "upd_err_sha_mismatch": "SHA-256 ハッシュ不一致のため安全上中止しました。",
        "upd_err_untrusted": "信頼できないダウンロード URL がブロックされました。",
        "upd_cancelled": "⚪ ユーザーによりアップデートが中止されました。",
        "set_win_title": "⚙ 環境設定・タスクスケジューラ管理 (インストール版)",
        "set_lang_label": "表示言語:",
        "set_tab_items": "クリーンアップ項目",
        "set_tab_behavior": "ドライブ・動作",
        "set_tab_schedule": "自動スケジュール",
        "set_select_all": "すべて選択",
        "set_deselect_all": "すべて解除",
        "set_opt_recycle": "ごみ箱を直接空にする (SHEmptyRecycleBinW)",
        "set_opt_dism": "Windows 11 DISM コンポーネント整理 (/StartComponentCleanup)",
        "set_opt_storage_sense": "Windows 11 ストレージセンサー・配信最適化キャッシュ整理",
        "set_open_storagesense": "🪟 Windows 11 ストレージセンサー設定を開く",
        "set_opt_winold": "Windows.old 安全ガードレール検査・強制削除",
        "set_drive_label": "対象ドライブ範囲:",
        "set_drive_all": "すべてのローカル固定ドライブ (C:, D: 等)",
        "set_drive_sys": "システムドライブのみ ({drive} 専用)",
        "set_startup_delay_label": "アプリ起動時の開始タイミング:",
        "set_autoclose_label": "完了後の自動終了待機時間(秒):",
        "set_opt_sound": "完了時にシステム通知音を再生",
        "set_opt_updates": "GitHub Releases 新バージョンを自動確認",
        "set_sched_enable": "Windows タスクスケジューラ自動実行を有効化",
        "set_sched_freq": "実行頻度:",
        "set_freq_daily": "毎日 (Daily)",
        "set_freq_weekly": "毎週 (Weekly)",
        "set_freq_monthly": "毎月 (Monthly)",
        "set_sched_weekday": "曜日 (毎週選択時):",
        "set_sched_monthday": "実行日 (毎月 1〜28日):",
        "set_sched_time": "実行時刻 (HH:MM, 24時間):",
        "set_sched_status_on": "現在のスケジューラ状態: ✅ 登録済み ({task})",
        "set_sched_status_off": "現在のスケジューラ状態: ⚪ 未登録",
        "set_btn_reset": "初期設定に戻す",
        "set_btn_save": "保存",
        "set_btn_save_run": "保存して今すぐ実行",
        "set_btn_close": "閉じる",
        "set_saved_msg": "✅ 設定およびスケジュールを保存しました。",
        "set_sched_err": "⚠️ 設定は保存されましたが、タスクスケジューラ更新に失敗しました: {err}",
    },
}
current_lang = [detect_system_lang()]


def tr(key, **kwargs):
    lang_dict = TRANSLATIONS.get(current_lang[0], TRANSLATIONS["ko"])
    text = lang_dict.get(key, TRANSLATIONS["ko"].get(key, key))
    if kwargs:
        try:
            return text.format(**kwargs)
        except Exception:
            return text
    return text


def get_cleanup_item_label(item, lang=None):
    """VolumeCaches 정규 키에 대응하는 다국어 UI 표시 이름을 반환합니다."""
    use_lang = lang or current_lang[0]
    lang_map = CLEANUP_ITEM_LABELS.get(use_lang, CLEANUP_ITEM_LABELS["ko"])
    return lang_map.get(item, CLEANUP_ITEM_LABELS["ko"].get(item, item))


def get_weekday_label(code, lang=None):
    """schtasks 요일 코드(SUN~SAT)에 대응하는 다국어 표시 이름을 반환합니다."""
    use_lang = lang or current_lang[0]
    norm = str(code or "SUN").strip().upper()
    lang_map = WEEKDAY_LABELS.get(use_lang, WEEKDAY_LABELS["ko"])
    return lang_map.get(norm, WEEKDAY_LABELS["ko"].get(norm, norm))


def get_startup_delay_label(delay_sec, lang=None):
    """앱 실행 시 정리 시작 지연 옵션(0, 10, 30, 60초)의 다국어 표시 이름을 반환합니다."""
    use_lang = lang or current_lang[0]
    try:
        norm = int(delay_sec)
    except Exception:
        norm = 0
    if norm not in VALID_STARTUP_DELAYS:
        norm = 0
    lang_map = STARTUP_DELAY_LABELS.get(use_lang, STARTUP_DELAY_LABELS["ko"])
    return lang_map.get(norm, STARTUP_DELAY_LABELS["ko"][0])


def get_portable_safe_profile():
    """포터블 모드용 무흔적(Stateless) 안전 기본 작업 프리셋 반환"""
    return {
        "enabled_volume_items": list(CLEANUP_ITEMS),
        "enable_recycle_bin": True,
        "enable_dism_cleanup": True,
        "enable_storage_sense_cache": True,
        "enable_windows_old_cleanup": True,
        "drive_scope": "all_fixed",
        "startup_delay_sec": 10,
        "auto_close_sec": AUTO_CLOSE_SEC,
        "play_sound": True,
        "check_updates": True,
        "schedule": {
            "enabled": False,
            "frequency": "weekly",
            "weekday": "SUN",
            "monthday": 1,
            "time": "03:00",
        },
    }


def normalize_profile_config(raw_cfg):
    """사용자 설정 JSON을 안전하게 검증 및 정규화"""
    base = get_portable_safe_profile()
    if not isinstance(raw_cfg, dict):
        return base

    raw_items = raw_cfg.get("enabled_volume_items")
    if isinstance(raw_items, list):
        valid_set = set(CLEANUP_ITEMS)
        base["enabled_volume_items"] = [it for it in CLEANUP_ITEMS if it in set(raw_items) and it in valid_set]

    for bkey in ("enable_recycle_bin", "enable_dism_cleanup", "enable_storage_sense_cache", "enable_windows_old_cleanup", "play_sound", "check_updates"):
        if isinstance(raw_cfg.get(bkey), bool):
            base[bkey] = raw_cfg[bkey]

    scope = raw_cfg.get("drive_scope")
    if scope in ("all_fixed", "system_only"):
        base["drive_scope"] = scope

    try:
        sd = int(raw_cfg.get("startup_delay_sec", 0))
        if sd in VALID_STARTUP_DELAYS:
            base["startup_delay_sec"] = sd
    except Exception:
        pass

    try:
        ac = int(raw_cfg.get("auto_close_sec", AUTO_CLOSE_SEC))
        base["auto_close_sec"] = max(0, min(30, ac))
    except Exception:
        pass

    raw_sched = raw_cfg.get("schedule")
    if isinstance(raw_sched, dict):
        sched = copy.deepcopy(base["schedule"])
        if isinstance(raw_sched.get("enabled"), bool):
            sched["enabled"] = raw_sched["enabled"]
        freq = raw_sched.get("frequency")
        if freq in ("daily", "weekly", "monthly"):
            sched["frequency"] = freq
        wd = str(raw_sched.get("weekday", "SUN")).upper()
        if wd in VALID_WEEKDAYS:
            sched["weekday"] = wd
        try:
            md = int(raw_sched.get("monthday", 1))
            sched["monthday"] = max(1, min(28, md))
        except Exception:
            pass
        t_val = str(raw_sched.get("time", "03:00")).strip()
        t_parts = t_val.split(":")
        if len(t_parts) == 2 and t_parts[0].isdigit() and t_parts[1].isdigit() and 1 <= len(t_parts[0]) <= 2 and len(t_parts[1]) == 2:
            hh, mm = int(t_parts[0]), int(t_parts[1])
            if 0 <= hh <= 23 and 0 <= mm <= 59:
                sched["time"] = f"{hh:02d}:{mm:02d}"
        base["schedule"] = sched

    return base


def get_app_base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(sys.argv[0]))


def parse_cli_args(argv=None):
    args = list(argv if argv is not None else sys.argv[1:])
    flags = {
        "force_portable": "--portable" in args,
        "force_installed": "--installed" in args,
        "open_settings": "--settings" in args,
    }
    return flags


def detect_runtime_mode(argv=None, base_dir=None):
    """포터블 모드와 인스톨 모드를 자동 판별합니다."""
    flags = parse_cli_args(argv)
    bdir = base_dir or get_app_base_dir()

    if flags["force_portable"]:
        return {"mode": "portable", "open_settings": False, "base_dir": bdir}
    if flags["force_installed"] or flags["open_settings"]:
        return {"mode": "installed", "open_settings": flags["open_settings"], "base_dir": bdir}

    marker_path = os.path.join(bdir, INSTALLED_MARKER_FILE)
    uninst_path = os.path.join(bdir, "unins000.exe")
    if os.path.exists(marker_path) or os.path.exists(uninst_path):
        return {"mode": "installed", "open_settings": False, "base_dir": bdir}

    if os.name == "nt" and winreg is not None:
        reg_keys = [
            r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\{E1D4A760-936B-4D12-9F89-A2BB5B30DE8C}_is1",
            rf"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\{APP_NAME}_is1",
        ]
        norm_base = os.path.normcase(os.path.normpath(bdir))
        for rk in reg_keys:
            for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
                try:
                    with winreg.OpenKey(hive, rk, 0, winreg.KEY_READ) as k:
                        inst_loc, _ = winreg.QueryValueEx(k, "InstallLocation")
                        if inst_loc and os.path.normcase(os.path.normpath(str(inst_loc).strip('"'))) == norm_base:
                            return {"mode": "installed", "open_settings": False, "base_dir": bdir}
                except Exception:
                    pass

    return {"mode": "portable", "open_settings": False, "base_dir": bdir}


def resolve_launch_action(runtime_ctx):
    """감지된 런타임 컨텍스트에 따라 초기 실행 흐름을 결정합니다."""
    if isinstance(runtime_ctx, dict) and runtime_ctx.get("open_settings"):
        return "standalone_settings"
    if isinstance(runtime_ctx, dict) and runtime_ctx.get("mode") == "installed":
        return "installed_autostart"
    return "portable_autostart"


def should_show_autostart_popup(runtime_ctx, profile):
    """설치 및 포터블 자동 실행 시 대기시간 안내·취소 팝업 표시 여부와 대기 시간(초)을 반환합니다."""
    action = resolve_launch_action(runtime_ctx)
    if action not in ("installed_autostart", "portable_autostart"):
        return (False, 0)
    try:
        delay_sec = int((profile or {}).get("startup_delay_sec", 0))
    except Exception:
        delay_sec = 0
    if delay_sec not in VALID_STARTUP_DELAYS or delay_sec <= 0:
        return (False, 0)
    return (True, delay_sec)


def get_installed_config_path():
    if os.name == "nt":
        root_dir = os.environ.get("ProgramData") or os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    else:
        root_dir = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(root_dir, "DiskCleanupAuto", "config.json")


def load_installed_config(config_path=None):
    path = config_path or get_installed_config_path()
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return normalize_profile_config(data)
    except Exception:
        pass
    return get_portable_safe_profile()


def save_installed_config(cfg, config_path=None):
    path = config_path or get_installed_config_path()
    norm = normalize_profile_config(cfg)
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(norm, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False


def build_schtasks_create_args(schedule_cfg, exe_path):
    """환경설정 스케줄 데이터를 Windows schtasks 인자 리스트로 변환"""
    freq = str(schedule_cfg.get("frequency", "weekly")).lower()
    time_str = str(schedule_cfg.get("time", "03:00")).strip()
    cmd = [
        _sys32_exe("schtasks.exe"),
        "/create",
        "/tn", SCHEDULE_TASK_NAME,
        "/tr", f'"{exe_path}" --installed',
        "/st", time_str,
        "/rl", "HIGHEST",
        "/f",
    ]
    if freq == "daily":
        cmd.extend(["/sc", "DAILY"])
    elif freq == "monthly":
        md = max(1, min(28, int(schedule_cfg.get("monthday", 1))))
        cmd.extend(["/sc", "MONTHLY", "/d", str(md)])
    else:
        wd = str(schedule_cfg.get("weekday", "SUN")).upper()
        if wd not in VALID_WEEKDAYS:
            wd = "SUN"
        cmd.extend(["/sc", "WEEKLY", "/d", wd])
    return cmd


def query_windows_scheduler_status():
    if os.name != "nt":
        return False
    try:
        res = subprocess.run(
            [_sys32_exe("schtasks.exe"), "/query", "/tn", SCHEDULE_TASK_NAME],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=0x08000000,
            timeout=5,
        )
        return res.returncode == 0
    except Exception:
        return False


def sync_windows_scheduler(schedule_cfg, exe_path=None):
    """인스톨 모드 환경설정의 스케줄 항목을 Windows 작업 스케줄러에 즉시 반영"""
    if os.name != "nt":
        return (True, "")
    target_exe = exe_path or (sys.executable if getattr(sys, "frozen", False) else os.path.abspath(sys.argv[0]))
    creation_flags = 0x08000000
    try:
        if not schedule_cfg.get("enabled"):
            subprocess.run(
                [_sys32_exe("schtasks.exe"), "/delete", "/tn", SCHEDULE_TASK_NAME, "/f"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=creation_flags,
                timeout=8,
            )
            return (True, "")
        args = build_schtasks_create_args(schedule_cfg, target_exe)
        res = subprocess.run(
            args,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=creation_flags,
            timeout=10,
        )
        if res.returncode == 0:
            return (True, "")
        err_txt = (res.stderr or res.stdout or f"Exit {res.returncode}").strip()
        return (False, err_txt)
    except Exception as exc:
        return (False, str(exc))


# =============================================================================
# 3. 멀티 드라이브 열거 & 정리 전 예상 확보 용량 스캐너
# =============================================================================
def get_fixed_drives():
    """로컬 고정 드라이브(DRIVE_FIXED) 목록을 열거합니다."""
    if os.name != "nt":
        return ["/"]
    drives = []
    try:
        _init_win32_types()
        kernel32 = ctypes.windll.kernel32
        bitmask = kernel32.GetLogicalDrives()
        DRIVE_FIXED = 3
        for idx in range(26):
            if bitmask & (1 << idx):
                root = f"{chr(65 + idx)}:\\"
                if kernel32.GetDriveTypeW(root) == DRIVE_FIXED:
                    drives.append(root)
    except Exception:
        pass
    if SYSTEM_DRIVE_ROOT not in drives:
        drives.insert(0, SYSTEM_DRIVE_ROOT)
    else:
        drives.sort(key=lambda d: (0 if d.upper() == SYSTEM_DRIVE_ROOT.upper() else 1, d.upper()))
    return drives


def resolve_target_drives(profile):
    if profile and profile.get("drive_scope") == "system_only":
        return [SYSTEM_DRIVE_ROOT] if os.name == "nt" else ["/"]
    return get_fixed_drives()


def get_drive_free_gb(drive_root=None):
    target = drive_root or (SYSTEM_DRIVE_ROOT if os.name == "nt" else "/")
    try:
        if os.name == "nt":
            _init_win32_types()
            free_bytes = ctypes.c_ulonglong(0)
            total_bytes = ctypes.c_ulonglong(0)
            total_free = ctypes.c_ulonglong(0)
            ret = ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                ctypes.c_wchar_p(target),
                ctypes.byref(free_bytes),
                ctypes.byref(total_bytes),
                ctypes.byref(total_free),
            )
            if ret:
                return round(free_bytes.value / (1024 ** 3), 2)
        else:
            st = os.statvfs(target)
            return round((st.f_bavail * st.f_frsize) / (1024 ** 3), 2)
    except Exception:
        pass
    return None


def get_c_drive_free_gb():
    """시스템 드라이브(SystemDrive)의 현재 여유 디스크 공간(GB)을 측정합니다."""
    return get_drive_free_gb(SYSTEM_DRIVE_ROOT)


def get_drives_free_map(drives):
    free_map = {}
    for drv in drives:
        val = get_drive_free_gb(drv)
        if val is not None:
            free_map[drv] = val
    return free_map


def _bounded_dir_size(path, max_files=2500, max_depth=4):
    """성능 보호 상한을 두고 폴더 크기(bytes)를 빠르게 추정합니다."""
    if not path or not os.path.isdir(path):
        return 0
    total = 0
    seen_files = 0
    base_depth = path.rstrip("\\/").count(os.sep)
    try:
        for root_p, dirs, files in os.walk(path):
            cur_depth = root_p.rstrip("\\/").count(os.sep) - base_depth
            if cur_depth >= max_depth:
                dirs[:] = []
            for fname in files:
                seen_files += 1
                try:
                    total += os.path.getsize(os.path.join(root_p, fname))
                except OSError:
                    pass
                if seen_files >= max_files:
                    return total
    except Exception:
        pass
    return total


def estimate_reclaimable_space(target_drives, profile, scan_paths_override=None, windows_old_dir=None):
    """정리 실행 전 드라이브별/카테고리별 예상 확보 용량을 빠르게 추정합니다."""
    recycle_bytes = 0
    cache_bytes = 0
    windows_old_bytes = 0

    if profile.get("enable_recycle_bin", True) and os.name == "nt":
        try:
            _init_win32_types()
            shell32 = ctypes.windll.shell32
            for drv in target_drives:
                info = SHQUERYRBINFO()
                info.cbSize = ctypes.sizeof(SHQUERYRBINFO)
                hr = shell32.SHQueryRecycleBinW(drv, ctypes.byref(info))
                if hr == 0 and info.i64Size > 0:
                    recycle_bytes += int(info.i64Size)
        except Exception:
            pass

    if scan_paths_override is not None:
        cache_dirs = list(scan_paths_override)
    else:
        win_dir = os.environ.get("SystemRoot", r"C:\Windows")
        cache_dirs = [
            os.environ.get("TEMP", ""),
            os.path.join(win_dir, "Temp"),
            os.path.join(win_dir, "SoftwareDistribution", "Download"),
            os.path.join(win_dir, "ServiceProfiles", "NetworkService", "AppData", "Local", "Microsoft", "Windows", "DeliveryOptimization", "Cache"),
        ]

    if profile.get("enable_storage_sense_cache", True) or profile.get("enabled_volume_items"):
        seen_paths = set()
        for cd in cache_dirs:
            if not cd:
                continue
            norm_cd = os.path.normcase(os.path.normpath(cd))
            if norm_cd in seen_paths:
                continue
            seen_paths.add(norm_cd)
            cache_bytes += _bounded_dir_size(cd, max_files=1800, max_depth=3)

    winold_target = windows_old_dir if windows_old_dir is not None else WINDOWS_OLD_DIR
    if profile.get("enable_windows_old_cleanup", True) and os.path.isdir(winold_target):
        windows_old_bytes = _bounded_dir_size(winold_target, max_files=2500, max_depth=3)

    total_bytes = recycle_bytes + cache_bytes + windows_old_bytes
    free_map = get_drives_free_map(target_drives)
    return {
        "recycle_bytes": recycle_bytes,
        "cache_bytes": cache_bytes,
        "windows_old_bytes": windows_old_bytes,
        "total_bytes": total_bytes,
        "total_gb": round(total_bytes / (1024 ** 3), 2),
        "free_map": free_map,
        "total_free_gb": round(sum(free_map.values()), 1) if free_map else 0.0,
    }


# =============================================================================
# 4. 레지스트리 VolumeCaches StateFlags 설정 함수
# =============================================================================
def configure_registry(log_callback=None, selected_items=None):
    r"""
    HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\VolumeCaches
    선택된 하위 항목에 StateFlags0064를 DWORD 2로 활성화하고,
    미선택 항목은 플래그를 0으로 정리합니다.
    """
    if winreg is None:
        return 0
    base_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\VolumeCaches"
    items_to_enable = set(selected_items) if selected_items is not None else set(CLEANUP_ITEMS)
    success_count = 0
    total_items = len(items_to_enable)
    access_flags = winreg.KEY_SET_VALUE | winreg.KEY_WOW64_64KEY

    enabled_idx = 0
    for item in CLEANUP_ITEMS:
        key_path = f"{base_path}\\{item}"
        enable_flag = 2 if item in items_to_enable else 0
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path, 0, access_flags) as key:
                winreg.SetValueEx(key, FLAG_NAME, 0, winreg.REG_DWORD, enable_flag)
                if enable_flag == 2:
                    enabled_idx += 1
                    success_count += 1
                    if log_callback:
                        log_callback(enabled_idx, max(1, total_items), item, "OK")
        except FileNotFoundError:
            if enable_flag == 2 and log_callback:
                enabled_idx += 1
                log_callback(enabled_idx, max(1, total_items), item, "SKIPPED")
        except PermissionError:
            if enable_flag == 2 and log_callback:
                enabled_idx += 1
                log_callback(enabled_idx, max(1, total_items), item, "PERM_ERROR")
        except Exception as e:
            if enable_flag == 2 and log_callback:
                enabled_idx += 1
                log_callback(enabled_idx, max(1, total_items), item, f"ERROR: {e}")

    return success_count


# =============================================================================
# 5. 디스크 정리 실행 워커, DISM/Storage Sense 및 프로세스 관리
# =============================================================================
def sweep_tray_ghost_icons():
    try:
        _init_win32_types()
        user32 = ctypes.windll.user32
        tray_targets = [
            ("Shell_TrayWnd", "TrayNotifyWnd", "SysPager", "ToolbarWindow32"),
            ("Shell_SecondaryTrayWnd", "TrayNotifyWnd", "SysPager", "ToolbarWindow32"),
            ("NotifyIconOverflowWindow", None, None, "ToolbarWindow32"),
        ]
        toolbars = []
        for root_cls, c1, c2, target_cls in tray_targets:
            hwnd = user32.FindWindowW(root_cls, None)
            if not hwnd:
                continue
            if c1:
                hwnd = user32.FindWindowExW(hwnd, None, c1, None)
            if c2 and hwnd:
                hwnd = user32.FindWindowExW(hwnd, None, c2, None)
            if target_cls and hwnd:
                tb = user32.FindWindowExW(hwnd, None, target_cls, None)
                if tb:
                    toolbars.append(tb)

        WM_MOUSEMOVE = 0x0200
        for tb in toolbars:
            rect = wintypes.RECT()
            if user32.GetClientRect(tb, ctypes.byref(rect)):
                w = max(1, rect.right - rect.left)
                h = max(1, rect.bottom - rect.top)
                mid_y = h // 2
                for x in range(0, w, 15):
                    lparam = (mid_y << 16) | (x & 0xFFFF)
                    user32.PostMessageW(tb, WM_MOUSEMOVE, 0, lparam)
    except Exception:
        pass


def refresh_windows_shell():
    try:
        _init_win32_types()
        user32 = ctypes.windll.user32
        tray_hwnd = user32.FindWindowW("Shell_TrayWnd", None)
        if tray_hwnd:
            user32.RedrawWindow(tray_hwnd, None, None, 0x0185)
        sec_tray = user32.FindWindowW("Shell_SecondaryTrayWnd", None)
        if sec_tray:
            user32.RedrawWindow(sec_tray, None, None, 0x0185)
        user32.RedrawWindow(None, None, None, 0x0185)
        sweep_tray_ghost_icons()
    except Exception:
        pass


_periodic_refresh_flag = [True]


def start_periodic_shell_refresher(interval_sec=2.0):
    _periodic_refresh_flag[0] = True

    def _worker():
        while _periodic_refresh_flag[0]:
            try:
                refresh_windows_shell()
            except Exception:
                pass
            time.sleep(interval_sec)

    t = threading.Thread(target=_worker, daemon=True)
    t.start()
    return t


def stop_periodic_shell_refresher():
    _periodic_refresh_flag[0] = False
    for _ in range(3):
        try:
            refresh_windows_shell()
        except Exception:
            pass
        time.sleep(0.3)


def play_completion_sound():
    try:
        import winsound
        winsound.MessageBeep(winsound.MB_ICONASTERISK)
    except Exception:
        pass


_WNDENUMPROC = [None]


def get_cleanmgr_hwnds(target_pid):
    hwnds = []
    try:
        _init_win32_types()
        user32 = ctypes.windll.user32

        if _WNDENUMPROC[0] is None:
            _WNDENUMPROC[0] = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def enum_cb(hwnd, extra):
            try:
                if user32.IsWindow(hwnd):
                    w_pid = wintypes.DWORD()
                    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(w_pid))
                    if w_pid.value == target_pid:
                        hwnds.append(hwnd)
            except Exception:
                pass
            return True

        cb_ref = _WNDENUMPROC[0](enum_cb)
        user32.EnumWindows(cb_ref, 0)
    except Exception:
        pass
    return hwnds


def monitor_and_wait_cleanmgr(proc, update_status_cb, max_timeout_sec=1800, stop_check_cb=None):
    _init_win32_types()
    start_time = time.time()
    pid = proc.pid
    kernel32 = ctypes.windll.kernel32
    user32 = ctypes.windll.user32

    SYNCHRONIZE = 0x00100000
    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    h_process = None
    try:
        h_process = kernel32.OpenProcess(SYNCHRONIZE | PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    except Exception:
        h_process = None

    saw_visible_window = False
    window_closed_detected = False
    window_closed_time = None

    try:
        while True:
            if stop_check_cb and stop_check_cb():
                try:
                    proc.terminate()
                except Exception:
                    pass
                break
            elapsed = time.time() - start_time
            if elapsed >= max_timeout_sec:
                try:
                    proc.kill()
                except Exception:
                    pass
                break

            if h_process:
                wait_res = kernel32.WaitForSingleObject(h_process, 250)
                if wait_res == 0:
                    break
                if wait_res == 0xFFFFFFFF:
                    if proc.poll() is not None:
                        break
                    time.sleep(0.25)
            else:
                if proc.poll() is not None:
                    break
                time.sleep(0.25)

            try:
                hwnds = get_cleanmgr_hwnds(pid)
                has_visible = False
                for hwnd in hwnds:
                    if user32.IsWindow(hwnd) and user32.IsWindowVisible(hwnd):
                        has_visible = True
                        saw_visible_window = True
                        break

                if has_visible:
                    window_closed_detected = False
                    window_closed_time = None
                elif saw_visible_window and not window_closed_detected:
                    window_closed_detected = True
                    window_closed_time = time.time()

                if window_closed_detected and window_closed_time is not None and (time.time() - window_closed_time >= 4.0):
                    for hwnd in hwnds:
                        if user32.IsWindow(hwnd):
                            user32.PostMessageW(hwnd, 0x0010, 0, 0)
                    try:
                        proc.wait(timeout=0.5)
                    except Exception:
                        pass
                    break
            except Exception:
                pass

            if update_status_cb:
                update_status_cb(elapsed, saw_visible_window, window_closed_detected)
    finally:
        if h_process:
            try:
                kernel32.CloseHandle(h_process)
            except Exception:
                pass
        try:
            if proc.poll() is None:
                proc.terminate()
        except Exception:
            pass
        refresh_windows_shell()


_active_child_procs = set()
_active_child_procs_lock = threading.Lock()


def _register_child_proc(proc):
    if proc is not None:
        with _active_child_procs_lock:
            _active_child_procs.add(proc)


def _unregister_child_proc(proc):
    if proc is not None:
        with _active_child_procs_lock:
            _active_child_procs.discard(proc)


def _run_interruptible_tool(cmd, timeout_sec=60, stop_check_cb=None):
    """외부 Windows 시스템 도구를 추적 가능·중단 가능하게 실행합니다."""
    if os.name != "nt":
        return False
    creation_flags = 0x08000000
    start_t = time.time()
    proc = None
    try:
        proc = subprocess.Popen(
            cmd,
            shell=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creation_flags,
        )
        _register_child_proc(proc)
        while proc.poll() is None:
            if stop_check_cb and stop_check_cb():
                try:
                    proc.terminate()
                except Exception:
                    pass
                return False
            if (time.time() - start_t) >= timeout_sec:
                try:
                    proc.terminate()
                except Exception:
                    pass
                return False
            time.sleep(0.25)
        return proc.returncode == 0
    except Exception:
        return False
    finally:
        _unregister_child_proc(proc)


def kill_lingering_cleanmgr():
    creation_flags = 0x08000000 if os.name == "nt" else 0
    with _active_child_procs_lock:
        active_snapshot = list(_active_child_procs)
    for p in active_snapshot:
        try:
            if p.poll() is None:
                if os.name == "nt" and getattr(p, "pid", None):
                    subprocess.run(
                        [_sys32_exe("taskkill.exe"), "/F", "/PID", str(p.pid), "/T"],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        creationflags=creation_flags,
                        timeout=4,
                    )
                p.terminate()
        except Exception:
            pass
    try:
        for target_proc in ("cleanmgr.exe",):
            subprocess.run(
                [_sys32_exe("taskkill.exe"), "/F", "/IM", target_proc, "/T"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=creation_flags,
                timeout=5,
            )
    except Exception:
        pass
    refresh_windows_shell()


def run_storage_sense_cleanup(keyed_ui_cb=None, stop_check_cb=None, pause_wait_cb=None):
    """Windows 11 Storage Sense SilentCleanup 및 배달 최적화/임시 캐시를 안전하게 정리합니다."""
    if keyed_ui_cb:
        keyed_ui_cb("storage_sense_title", None, "storage_sense_detail", None)
    if os.name != "nt":
        return
    # 1) Windows 내장 Storage Sense SilentCleanup 예약 작업 실행 (있을 경우)
    _run_interruptible_tool(
        [_sys32_exe("schtasks.exe"), "/run", "/tn", r"\Microsoft\Windows\DiskCleanup\SilentCleanup"],
        timeout_sec=15,
        stop_check_cb=stop_check_cb,
    )
    if stop_check_cb and stop_check_cb():
        return
    if pause_wait_cb and pause_wait_cb():
        return

    # 2) Delivery Optimization 캐시 및 시스템 임시 디렉터리 안전 정리 (잠긴 파일은 건너뜀)
    win_dir = os.environ.get("SystemRoot", r"C:\Windows")
    temp_targets = [
        os.environ.get("TEMP", ""),
        os.path.join(win_dir, "Temp"),
        os.path.join(win_dir, "ServiceProfiles", "NetworkService", "AppData", "Local", "Microsoft", "Windows", "DeliveryOptimization", "Cache"),
    ]
    for td in temp_targets:
        if stop_check_cb and stop_check_cb():
            return
        if pause_wait_cb and pause_wait_cb():
            return
        if not td or not os.path.isdir(td):
            continue
        try:
            for entry in os.scandir(td):
                if stop_check_cb and stop_check_cb():
                    return
                if pause_wait_cb and pause_wait_cb():
                    return
                try:
                    if entry.is_dir(follow_symlinks=False):
                        shutil.rmtree(entry.path, ignore_errors=True)
                    else:
                        os.remove(entry.path)
                except OSError:
                    pass
        except Exception:
            pass


def run_dism_component_cleanup(keyed_ui_cb=None, max_timeout_sec=900, stop_check_cb=None):
    """Windows 11 WinSxS 컴포넌트 저장소 안전 정리 (Dism.exe /StartComponentCleanup)"""
    if os.name != "nt":
        return False
    dism_exe = _sys32_exe("Dism.exe")
    creation_flags = 0x08000000
    start_t = time.time()
    proc = None
    try:
        proc = subprocess.Popen(
            [dism_exe, "/Online", "/Cleanup-Image", "/StartComponentCleanup", "/Quiet"],
            shell=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creation_flags,
        )
        _register_child_proc(proc)
        while proc.poll() is None:
            if stop_check_cb and stop_check_cb():
                try:
                    proc.terminate()
                except Exception:
                    pass
                return False
            elapsed = time.time() - start_t
            if elapsed >= max_timeout_sec:
                try:
                    proc.terminate()
                except Exception:
                    pass
                break
            if keyed_ui_cb:
                keyed_ui_cb("dism_title", {"time": _format_duration_str(elapsed)}, "dism_detail", None)
            time.sleep(0.5)
        return proc.returncode == 0
    except Exception:
        return False
    finally:
        _unregister_child_proc(proc)


_exit_started = [False]
_update_dialog_open = [False]
_settings_dialog_open = [False]
_safeguard_dialog_open = [False]
_autostart_dialog_open = [False]
_last_ui_interaction = [0.0]


def _any_modal_open():
    return (
        _update_dialog_open[0]
        or _settings_dialog_open[0]
        or _safeguard_dialog_open[0]
        or _autostart_dialog_open[0]
    )


def force_cleanup_and_exit(root):
    if _exit_started[0]:
        return
    _exit_started[0] = True
    _periodic_refresh_flag[0] = False
    kill_lingering_cleanmgr()
    refresh_windows_shell()
    try:
        root.quit()
    except Exception:
        pass
    try:
        root.destroy()
    except Exception:
        pass
    os._exit(0)


# =============================================================================
# 6. Windows.old 개인 파일 안전 가드레일 (목록 노출 + 안전 건너뛰기 유지) & 강제 소거
# =============================================================================
def scan_windows_old_safety(windows_old_dir=None, max_samples=15, count_cap=500):
    r"""
    Windows.old\Users 내 한/영/일 개인 문서 폴더를 스캔하여
    개인 파일 존재 여부, 총 탐지 건수, 대표 상대 경로 목록(최대 max_samples개)을 반환합니다.
    반환값: (has_user_data: bool, file_count: int, sample_paths: list)
    """
    base_old = windows_old_dir if windows_old_dir is not None else WINDOWS_OLD_DIR
    target_users = os.path.join(base_old, "Users")
    if not os.path.exists(target_users):
        return (False, 0, [])

    important_dirs = [
        "Desktop", "Documents", "Downloads", "Pictures", "Videos", "Music", "OneDrive", "Favorites",
        "바탕 화면", "내 문서", "문서", "다운로드", "사진", "동영상", "음악", "즐겨찾기",
        "デスクトップ", "ドキュメント", "ダウンロード", "ピクチャ", "ビデオ", "ミュージック",
    ]
    sample_paths = []
    total_count = 0

    try:
        for user_folder in sorted(os.listdir(target_users)):
            user_path = os.path.join(target_users, user_folder)
            if not os.path.isdir(user_path) or user_folder.lower() in ["public", "default", "default user", "all users"]:
                continue
            for imp in important_dirs:
                check_dir = os.path.join(user_path, imp)
                if os.path.exists(check_dir):
                    for r, _, fs in os.walk(check_dir):
                        for f in sorted(fs):
                            if not f.lower().endswith((".ini", ".lnk", ".tmp")):
                                total_count += 1
                                if len(sample_paths) < max_samples:
                                    rel = os.path.relpath(os.path.join(r, f), base_old)
                                    sample_paths.append(rel)
                                if total_count >= count_cap:
                                    return (True, total_count, sample_paths)
    except Exception:
        pass

    return (total_count > 0, total_count, sample_paths)


def force_purge_windows_old(update_ui_cb=None, keyed_ui_cb=None, stop_check_cb=None, pause_wait_cb=None):
    def _emit(s_key, d_key, s_kw=None, d_kw=None):
        if keyed_ui_cb:
            keyed_ui_cb(s_key, s_kw, d_key, d_kw)
        elif update_ui_cb:
            update_ui_cb(tr(s_key, **(s_kw or {})), tr(d_key, **(d_kw or {})))

    def _aborted():
        if stop_check_cb and stop_check_cb():
            return True
        if pause_wait_cb and pause_wait_cb():
            return True
        return False

    target_dir = WINDOWS_OLD_DIR
    if not os.path.exists(target_dir):
        return (True, tr("winold_not_found", path=target_dir))

    if _aborted():
        return (False, tr("stopped_title"))

    _emit("winold_p1", "winold_p1_detail", d_kw={"path": target_dir})
    _run_interruptible_tool(
        [_sys32_exe("takeown.exe"), "/F", target_dir, "/A", "/R", "/D", "Y"],
        timeout_sec=180,
        stop_check_cb=stop_check_cb,
    )
    if _aborted():
        return (False, tr("stopped_title"))

    _emit("winold_p2", "winold_p2_detail")
    _run_interruptible_tool(
        [_sys32_exe("icacls.exe"), target_dir, "/grant", "*S-1-5-32-544:F", "/T", "/C", "/Q"],
        timeout_sec=240,
        stop_check_cb=stop_check_cb,
    )
    if _aborted():
        return (False, tr("stopped_title"))

    _emit("winold_p3", "winold_p3_detail")

    attrib_exe = _sys32_exe("attrib.exe")
    for attrib_cmd in (
        [attrib_exe, "-r", "-a", "-s", "-h", target_dir],
        [attrib_exe, "-r", "-a", "-s", "-h", f"{target_dir}\\*.*", "/s", "/d"],
    ):
        _run_interruptible_tool(attrib_cmd, timeout_sec=60, stop_check_cb=stop_check_cb)
        if _aborted():
            return (False, tr("stopped_title"))

    _run_interruptible_tool(
        [_sys32_exe("cmd.exe"), "/c", "rd", "/s", "/q", target_dir],
        timeout_sec=180,
        stop_check_cb=stop_check_cb,
    )
    if _aborted():
        return (False, tr("stopped_title"))

    if os.path.exists(target_dir):
        try:
            ext_target = f"\\\\?\\{os.path.abspath(target_dir)}" if os.name == "nt" else target_dir

            def _on_rm_error(func, path_arg, _exc_info=None):
                try:
                    os.chmod(path_arg, 0o777)
                    func(path_arg)
                except Exception:
                    pass

            if sys.version_info >= (3, 12):
                shutil.rmtree(ext_target, onexc=_on_rm_error)
            else:
                shutil.rmtree(ext_target, onerror=_on_rm_error)
        except Exception:
            pass

    if not os.path.exists(target_dir):
        _emit("winold_ok", "winold_ok_detail", d_kw={"path": target_dir})
        return (True, tr("winold_ok_ret", path=target_dir))
    else:
        _emit("winold_partial", "winold_partial_detail")
        return (False, tr("winold_partial_ret"))


def _format_duration_str(secs):
    if secs < 60:
        return tr("sec_fmt", secs=secs)
    mins = int(secs // 60)
    rem_secs = secs % 60
    return tr("min_sec_fmt", mins=mins, rem=rem_secs)


def _format_step5_texts(step5_info):
    time_str = _format_duration_str(step5_info["elapsed_sec"])
    freed_diff = step5_info.get("freed_diff")
    final_free = step5_info.get("final_free")
    drives_str = step5_info.get("drives_str", SYSTEM_DRIVE)
    freed_str = ""
    if freed_diff is not None and final_free is not None:
        if freed_diff > 0:
            freed_str = tr("freed_fmt", diff=freed_diff)
        else:
            freed_str = tr("free_fmt", drives=drives_str, free=final_free)
    status_text = tr("step5_status", time=time_str, freed=freed_str)
    if step5_info.get("waiting_dialog"):
        detail_text = tr("step5_wait_dialog")
    else:
        detail_text = tr("step5_detail", sec=step5_info.get("remaining", 0))
    return status_text, detail_text


def _clamp_modal_geometry(root, dialog, dlg_w, dlg_h):
    dialog.update_idletasks()
    scr_w = dialog.winfo_screenwidth()
    scr_h = dialog.winfo_screenheight()
    try:
        is_minimized = root is None or root.state() in ("iconic", "withdrawn") or root.winfo_rootx() < -1000
    except Exception:
        is_minimized = True
    if is_minimized:
        rx = max(0, (scr_w - dlg_w) // 2)
        ry = max(40, int((scr_h - dlg_h) * 0.22))
    else:
        rx = max(0, min(root.winfo_rootx() + (root.winfo_width() - dlg_w) // 2, max(0, scr_w - dlg_w)))
        ry = max(0, min(root.winfo_rooty() + (root.winfo_height() - dlg_h) // 2, max(0, scr_h - dlg_h)))
    dialog.geometry(f"{dlg_w}x{dlg_h}+{rx}+{ry}")


def show_safeguard_files_dialog(root, sample_paths, total_count):
    """Windows.old 안전 가드레일로 감지된 개인 파일 경로 목록을 상세 창으로 표시"""
    if _exit_started[0]:
        return
    try:
        _last_ui_interaction[0] = time.time()
        _safeguard_dialog_open[0] = True
        dialog = tk.Toplevel(root)
        dialog.title(tr("winold_guard_dlg_title"))
        dialog.resizable(False, False)
        dialog.configure(bg="#fffbeb")
        dialog.attributes("-topmost", True)
        dialog.transient(root)
        dialog.grab_set()

        def close_dlg():
            _safeguard_dialog_open[0] = False
            _last_ui_interaction[0] = time.time()
            try:
                dialog.grab_release()
            except Exception:
                pass
            try:
                dialog.destroy()
            except Exception:
                pass

        def on_destroy(event):
            if event.widget is dialog:
                _safeguard_dialog_open[0] = False

        dialog.protocol("WM_DELETE_WINDOW", close_dlg)
        dialog.bind("<Escape>", lambda e: close_dlg())
        dialog.bind("<Destroy>", on_destroy)

        hdr = tk.Frame(dialog, bg="#b45309", padx=14, pady=10)
        hdr.pack(fill="x")
        tk.Label(
            hdr,
            text=tr("winold_guard_dlg_title"),
            font=("Segoe UI", 10, "bold"),
            fg="#ffffff",
            bg="#b45309",
        ).pack(anchor="w")

        body = tk.Frame(dialog, bg="#fffbeb", padx=14, pady=10)
        body.pack(fill="both", expand=True)

        btn_row = tk.Frame(body, bg="#fffbeb")
        btn_row.pack(fill="x", side="bottom", pady=(8, 0))

        tk.Label(
            body,
            text=tr("winold_guard_dlg_desc", count=total_count),
            font=("Segoe UI", 9),
            fg="#78350f",
            bg="#fffbeb",
            justify="left",
            wraplength=460,
        ).pack(anchor="w", pady=(0, 8))

        list_frame = tk.Frame(body, bg="#ffffff", bd=1, relief="solid")
        list_frame.pack(fill="both", expand=True)
        sb = ttk.Scrollbar(list_frame, orient="vertical")
        txt = tk.Text(
            list_frame,
            height=9,
            font=("Consolas", 8),
            bg="#ffffff",
            fg="#1e293b",
            relief="flat",
            yscrollcommand=sb.set,
        )
        sb.config(command=txt.yview)
        sb.pack(side="right", fill="y")
        txt.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        for p in sample_paths:
            txt.insert("end", f"• {os.path.join(WINDOWS_OLD_DIR, p)}\n")
        txt.config(state="disabled")

        tk.Button(
            btn_row,
            text=tr("upd_btn_close"),
            font=("Segoe UI", 9, "bold"),
            bg="#d97706",
            fg="white",
            relief="flat",
            padx=14,
            pady=5,
            command=close_dlg,
            cursor="hand2",
        ).pack(side="right")

        _clamp_modal_geometry(root, dialog, 500, 320)
    except Exception:
        _safeguard_dialog_open[0] = False


class CleanupControl:
    """실행 중인 디스크 정리 파이프라인의 일시중지(Pause/Resume) 및 중지(Stop) 상태 제어기"""

    def __init__(self):
        self._cond = threading.Condition()
        self._paused = False
        self._stopped = False

    def is_paused(self):
        with self._cond:
            return self._paused and not self._stopped

    def is_stopped(self):
        with self._cond:
            return self._stopped

    def request_pause(self):
        with self._cond:
            if not self._stopped:
                self._paused = True
                self._cond.notify_all()

    def request_resume(self):
        with self._cond:
            self._paused = False
            self._cond.notify_all()

    def toggle_pause(self):
        with self._cond:
            if self._stopped:
                return False
            self._paused = not self._paused
            self._cond.notify_all()
            return self._paused

    def request_stop(self):
        with self._cond:
            self._stopped = True
            self._paused = False
            self._cond.notify_all()

    def reset(self):
        with self._cond:
            self._stopped = False
            self._paused = False
            self._cond.notify_all()

    def wait_if_paused(self, poll_interval=0.15, extra_stop_fn=None):
        """일시중지 동안 대기하며, 중지 요청 또는 stale 조건 시 True를 반환합니다."""
        with self._cond:
            while self._paused and not self._stopped:
                if extra_stop_fn and extra_stop_fn():
                    return True
                self._cond.wait(timeout=poll_interval)
            if self._stopped:
                return True
            if extra_stop_fn and extra_stop_fn():
                return True
            return False


# =============================================================================
# 7. 메인 정리 실행 파이프라인
# =============================================================================
def perform_cleanup(
    status_label,
    progress_bar,
    detail_label,
    root,
    work_started_flag=None,
    interactive_widgets=None,
    step5_info=None,
    active_ui_state=None,
    profile=None,
    pre_scan_cb=None,
    safeguard_cb=None,
    run_generation=None,
    my_gen=0,
    control=None,
):
    prof = normalize_profile_config(profile) if profile is not None else get_portable_safe_profile()
    target_drives = resolve_target_drives(prof)
    drives_str = ", ".join(d.rstrip("\\") for d in target_drives)

    def _stale():
        gen_mismatch = run_generation is not None and run_generation[0] != my_gen
        ctrl_stopped = control is not None and control.is_stopped()
        return gen_mismatch or ctrl_stopped

    def _wait_paused_or_stopped():
        if _stale():
            return True
        if control is not None:
            return control.wait_if_paused(extra_stop_fn=_stale)
        return False

    def update_ui(status_text, detail_text=""):
        if _stale() or (control is not None and control.is_paused()):
            return

        def _apply():
            if _stale() or (control is not None and control.is_paused()):
                return
            try:
                status_label.config(text=status_text)
                if detail_text:
                    detail_label.config(text=detail_text)
            except Exception:
                pass

        try:
            root.after(0, _apply)
        except Exception:
            pass

    def update_ui_keyed(status_key, status_kw=None, detail_key=None, detail_kw=None, raw_detail=""):
        if _stale():
            return
        s_kw = dict(status_kw or {})
        d_kw = dict(detail_kw or {})

        def _render():
            s_txt = tr(status_key, **s_kw)
            d_txt = tr(detail_key, **d_kw) if detail_key else raw_detail
            return s_txt, d_txt

        if active_ui_state is not None:
            active_ui_state["render_fn"] = _render
        s_txt, d_txt = _render()
        update_ui(s_txt, d_txt)

    def registry_log(idx, total, item, status):
        if _wait_paused_or_stopped():
            return
        detail_text = f"HKLM VolumeCaches\\{item} ({FLAG_NAME}=2) [{status}]"
        update_ui_keyed("step2_reg", {"idx": idx, "total": total}, raw_detail=detail_text)
        time.sleep(0.02)

    _init_win32_types()
    start_total_time = time.time()

    if work_started_flag is not None:
        work_started_flag[0] = True

    if _wait_paused_or_stopped():
        return

    # 사전 멀티 드라이브 용량 추정 & 초기 여유 공간 기록
    pre_scan = estimate_reclaimable_space(target_drives, prof)
    if _wait_paused_or_stopped():
        return
    initial_free_map = pre_scan.get("free_map") or get_drives_free_map(target_drives)
    initial_total_free_gb = round(sum(initial_free_map.values()), 2) if initial_free_map else None
    if pre_scan_cb and not _stale():
        try:
            root.after(0, lambda ps=pre_scan: pre_scan_cb(ps))
        except Exception:
            pass

    is_closing = [False]
    try:

        # [1단계] 관리자 권한 및 실행 환경 확인
        time.sleep(0.2)
        update_ui_keyed("step1", detail_key="step1_detail", detail_kw={"drives": drives_str})
        time.sleep(0.35)
        if _wait_paused_or_stopped():
            return

        # [2단계] 레지스트리 VolumeCaches StateFlags 항목 등록
        sel_items = prof.get("enabled_volume_items", CLEANUP_ITEMS)
        update_ui_keyed(
            "step2_start", {"count": len(sel_items)},
            "step2_detail", {"flag": FLAG_NAME},
        )
        time.sleep(0.2)
        configured = configure_registry(registry_log, selected_items=sel_items)
        update_ui_keyed(
            "step2_done", {"configured": configured, "total": len(sel_items)},
            "step2_done_detail",
        )
        time.sleep(0.5)
        if _wait_paused_or_stopped():
            return

        # [3단계] 멀티 드라이브 휴지통 + cleanmgr + Storage Sense + DISM 순차 실행
        start_periodic_shell_refresher(interval_sec=2.0)
        try:
            root.after(0, lambda: [
                progress_bar.config(mode="indeterminate"),
                progress_bar.start(12),
            ])
        except Exception:
            pass

        if prof.get("enable_recycle_bin", True) and os.name == "nt":
            try:
                update_ui_keyed("recycle_title", detail_key="recycle_detail", detail_kw={"drives": drives_str})
                for drv in target_drives:
                    if _wait_paused_or_stopped():
                        stop_periodic_shell_refresher()
                        return
                    try:
                        ctypes.windll.shell32.SHEmptyRecycleBinW(None, drv, 7)
                    except Exception:
                        pass
                time.sleep(0.4)
            except Exception as e:
                print(f"SHEmptyRecycleBinW error: {e}")

        if _wait_paused_or_stopped():
            stop_periodic_shell_refresher()
            return

        if configured > 0 and os.name == "nt" and not _stale():
            cleanmgr_cmd = [_sys32_exe("cleanmgr.exe"), f"/sagerun:{SAGESET_ID}"]
            has_update_cleanup = "Update Cleanup" in sel_items

            def on_cleanmgr_progress(elapsed, saw_visible, win_closed):
                if _stale():
                    return

                def _render():
                    time_str = _format_duration_str(elapsed)
                    if win_closed:
                        return tr("step3_closed", time=time_str), tr("step3_closed_detail")
                    elif saw_visible:
                        return tr("step3_visible", time=time_str), tr("step3_visible_detail", configured=configured)
                    else:
                        detail_key = "step3_running_update_detail" if has_update_cleanup else "step3_running_detail"
                        return tr("step3_running", time=time_str), tr(detail_key, configured=configured)

                if active_ui_state is not None:
                    active_ui_state["render_fn"] = _render
                status_msg, detail_msg = _render()
                update_ui(status_msg, detail_msg)

            try:
                proc = subprocess.Popen(
                    cleanmgr_cmd,
                    shell=False,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                _register_child_proc(proc)
                try:
                    monitor_and_wait_cleanmgr(proc, on_cleanmgr_progress, max_timeout_sec=1800, stop_check_cb=_stale)
                finally:
                    _unregister_child_proc(proc)
            except Exception as e:
                print(f"cleanmgr error: {e}")

        if _wait_paused_or_stopped():
            stop_periodic_shell_refresher()
            return

        if prof.get("enable_storage_sense_cache", True) and not _stale():
            run_storage_sense_cleanup(keyed_ui_cb=update_ui_keyed, stop_check_cb=_stale, pause_wait_cb=_wait_paused_or_stopped)
            time.sleep(0.25)

        if _wait_paused_or_stopped():
            stop_periodic_shell_refresher()
            return

        if prof.get("enable_dism_cleanup", True) and not _stale():
            run_dism_component_cleanup(keyed_ui_cb=update_ui_keyed, max_timeout_sec=900, stop_check_cb=_stale)
            time.sleep(0.25)

        if _wait_paused_or_stopped():
            stop_periodic_shell_refresher()
            return

        # [4단계] 백그라운드 잔류 프로세스 점검 및 Windows Shell 잔상 강제 소거
        update_ui_keyed("step4", detail_key="step4_detail")
        kill_lingering_cleanmgr()
        stop_periodic_shell_refresher()
        time.sleep(0.3)
        if _wait_paused_or_stopped():
            return

        # Windows.old 개인 파일 안전 가드레일(목록 표시 + 안전 건너뛰기) & 강제 정리
        if prof.get("enable_windows_old_cleanup", True) and os.path.exists(WINDOWS_OLD_DIR):
            update_ui_keyed("winold_scan", detail_key="winold_scan_detail", detail_kw={"path": WINDOWS_OLD_DIR})
            has_user_files, u_count, u_samples = scan_windows_old_safety()
            if _wait_paused_or_stopped():
                return
            if has_user_files:
                preview_names = ", ".join(os.path.basename(p) for p in u_samples[:2])
                if len(u_samples) > 2 or u_count > 2:
                    preview_names += ", ..."
                update_ui_keyed(
                    "winold_guard_title",
                    {"count": u_count},
                    "winold_guard_detail",
                    {"samples": preview_names or WINDOWS_OLD_DIR},
                )
                if safeguard_cb:
                    try:
                        root.after(0, lambda sp=list(u_samples), cnt=u_count: safeguard_cb(sp, cnt))
                    except Exception:
                        pass
                time.sleep(1.5)
            else:
                force_purge_windows_old(
                    keyed_ui_cb=update_ui_keyed,
                    stop_check_cb=_stale,
                    pause_wait_cb=_wait_paused_or_stopped,
                )
                time.sleep(0.5)

        if _wait_paused_or_stopped():
            return

        # [5단계] 디스크 정리 완료 및 자동 종료
        total_elapsed = round(time.time() - start_total_time, 1)
        final_free_map = get_drives_free_map(target_drives)
        final_total_free_gb = round(sum(final_free_map.values()), 2) if final_free_map else None
        freed_diff = None
        if initial_total_free_gb is not None and final_total_free_gb is not None:
            freed_diff = round(final_total_free_gb - initial_total_free_gb, 2)

        auto_close_wait = int(prof.get("auto_close_sec", AUTO_CLOSE_SEC))
        if step5_info is not None:
            step5_info["elapsed_sec"] = total_elapsed
            step5_info["freed_diff"] = freed_diff
            step5_info["final_free"] = final_total_free_gb
            step5_info["drives_str"] = drives_str
            step5_info["waiting_dialog"] = False
            step5_info["remaining"] = auto_close_wait
            step5_info["done"] = True
        local_step5 = step5_info if step5_info is not None else {
            "done": True,
            "elapsed_sec": total_elapsed,
            "freed_diff": freed_diff,
            "final_free": final_total_free_gb,
            "drives_str": drives_str,
            "remaining": auto_close_wait,
            "waiting_dialog": False,
        }

        if prof.get("play_sound", True):
            play_completion_sound()

        try:
            root.after(0, lambda: [
                progress_bar.stop(),
                progress_bar.config(mode="determinate", value=100),
            ])
        except Exception:
            pass

        s_t_init, d_t_init = _format_step5_texts(local_step5)
        update_ui(s_t_init, d_t_init)

        protected_widgets = set(interactive_widgets or ())

        def on_mouse_action(event=None):
            if _stale() or _any_modal_open() or (control is not None and control.is_paused()):
                return
            if event is not None:
                is_enter = getattr(event, "type", None) == tk.EventType.Enter or str(getattr(event, "type", "")) == "7"
                if is_enter and (time.time() - _last_ui_interaction[0] < 1.2):
                    return
                if getattr(event, "widget", None) is not None:
                    w = event.widget
                    w_name = str(w).lower()
                    if w in protected_widgets or "combobox" in w_name or "popdown" in w_name:
                        return
            if not is_closing[0]:
                is_closing[0] = True
                update_ui_keyed("mouse_close_title", detail_key="mouse_close_detail")
                try:
                    root.after(150, lambda: force_cleanup_and_exit(root))
                except Exception:
                    force_cleanup_and_exit(root)

        root.after(0, lambda: [
            root.bind("<Enter>", on_mouse_action),
            root.bind("<Button-1>", on_mouse_action),
        ])

        for remaining in range(auto_close_wait, 0, -1):
            if is_closing[0] or _stale():
                break
            while (_any_modal_open() or (control is not None and control.is_paused())) and not is_closing[0] and not _stale() and not _exit_started[0]:
                if not local_step5.get("waiting_dialog") and not (control is not None and control.is_paused()):
                    local_step5["waiting_dialog"] = True
                    s_t, d_t = _format_step5_texts(local_step5)
                    update_ui(s_t, d_t)
                time.sleep(0.25)
            if _stale() or is_closing[0]:
                break
            local_step5["waiting_dialog"] = False
            local_step5["remaining"] = remaining
            s_t, d_t = _format_step5_texts(local_step5)
            update_ui(s_t, d_t)
            time.sleep(1)

        if auto_close_wait == 0 and not _any_modal_open() and not is_closing[0] and not _stale() and not (control is not None and control.is_paused()):
            time.sleep(0.25)

        if _any_modal_open() and not is_closing[0] and not _stale() and not _exit_started[0]:
            local_step5["waiting_dialog"] = True
            s_t, d_t = _format_step5_texts(local_step5)
            update_ui(s_t, d_t)
        while (_any_modal_open() or (control is not None and control.is_paused())) and not is_closing[0] and not _stale() and not _exit_started[0]:
            time.sleep(0.25)

    except Exception as e:
        _periodic_refresh_flag[0] = False
        try:
            root.after(0, progress_bar.stop)
        except Exception:
            pass
        update_ui(tr("error_title"), str(e))
        time.sleep(3)
    finally:
        _periodic_refresh_flag[0] = False
        if not is_closing[0] and not _stale():
            try:
                root.after(0, lambda: force_cleanup_and_exit(root))
            except Exception:
                kill_lingering_cleanmgr()
                os._exit(0)


# =============================================================================
# 8. 환경설정 & 예약 스케줄 통합 관리 모달 (인스톨 모드 전용)
# =============================================================================
def show_settings_dialog(root, active_profile, on_saved_cb=None, standalone=False, on_lang_sync_cb=None):
    """인스톨 모드 환경설정(정리 항목, 드라이브, 동작, Windows 작업 스케줄러) 모달"""
    if _exit_started[0] or _settings_dialog_open[0]:
        return
    try:
        _last_ui_interaction[0] = time.time()
        _settings_dialog_open[0] = True
        run_now_requested = [False]
        dialog = tk.Toplevel(root)
        dialog.title(tr("set_win_title"))
        dialog.resizable(False, False)
        dialog.configure(bg="#f8fafc")
        dialog.attributes("-topmost", True)
        if not standalone:
            dialog.transient(root)
        else:
            base_dir = get_app_base_dir()
            bundle_dir = getattr(sys, "_MEIPASS", base_dir)
            for ic in (
                os.path.join(bundle_dir, "assets", "app.ico"),
                os.path.join(bundle_dir, "app.ico"),
                os.path.join(base_dir, "assets", "app.ico"),
                os.path.join(base_dir, "app.ico"),
            ):
                if os.path.exists(ic):
                    try:
                        dialog.iconbitmap(ic)
                        break
                    except Exception:
                        pass
        dialog.grab_set()

        def close_dlg():
            _settings_dialog_open[0] = False
            _last_ui_interaction[0] = time.time()
            try:
                dialog.grab_release()
            except Exception:
                pass
            try:
                dialog.destroy()
            except Exception:
                pass
            if standalone and not run_now_requested[0]:
                force_cleanup_and_exit(root)

        def on_destroy(event):
            if event.widget is dialog:
                _settings_dialog_open[0] = False

        dialog.protocol("WM_DELETE_WINDOW", close_dlg)
        dialog.bind("<Escape>", lambda e: close_dlg())
        dialog.bind("<Destroy>", on_destroy)

        # 상단 헤더 바 (설정 창 제목 + 언어 선택기 - 단독 --settings 실행 포함 즉시 전환 지원)
        dlg_header = tk.Frame(dialog, bg="#f1f5f9", padx=12, pady=8, bd=1, relief="flat")
        dlg_header.pack(fill="x", side="top")

        dlg_title_lbl = tk.Label(
            dlg_header,
            text=tr("set_win_title"),
            font=("Segoe UI", 9, "bold"),
            fg="#0f172a",
            bg="#f1f5f9",
            anchor="w",
        )
        dlg_title_lbl.pack(side="left", fill="x", expand=True)

        dlg_lang_var = tk.StringVar(value=LANG_LABELS.get(current_lang[0], LANG_LABELS["ko"]))
        dlg_lang_combo = ttk.Combobox(
            dlg_header,
            textvariable=dlg_lang_var,
            values=list(LANG_LABELS.values()),
            width=13,
            state="readonly",
        )
        dlg_lang_combo.pack(side="right")

        dlg_lang_lbl = tk.Label(
            dlg_header,
            text=tr("set_lang_label"),
            font=("Segoe UI", 8),
            fg="#475569",
            bg="#f1f5f9",
        )
        dlg_lang_lbl.pack(side="right", padx=(8, 4))

        # 하단 버튼 영역 먼저 배치 (클리핑 방지)
        footer_bar = tk.Frame(dialog, bg="#f1f5f9", padx=14, pady=10, bd=1, relief="raised")
        footer_bar.pack(fill="x", side="bottom")

        feedback_lbl = tk.Label(footer_bar, text="", font=("Segoe UI", 8), fg="#059669", bg="#f1f5f9")
        feedback_lbl.pack(anchor="w", pady=(0, 6))
        last_feedback_state = {"kind": None, "err": ""}

        btn_row = tk.Frame(footer_bar, bg="#f1f5f9")
        btn_row.pack(fill="x")

        nb = ttk.Notebook(dialog)
        nb.pack(fill="both", expand=True, padx=12, pady=(8, 6))

        tab1 = tk.Frame(nb, bg="#ffffff", padx=12, pady=10)
        tab2 = tk.Frame(nb, bg="#ffffff", padx=12, pady=10)
        tab3 = tk.Frame(nb, bg="#ffffff", padx=12, pady=10)
        nb.add(tab1, text=tr("set_tab_items"))
        nb.add(tab2, text=tr("set_tab_behavior"))
        nb.add(tab3, text=tr("set_tab_schedule"))

        cfg = normalize_profile_config(active_profile)

        # --- Tab 1: Cleanup Items ---
        top_t1 = tk.Frame(tab1, bg="#ffffff")
        top_t1.pack(fill="x", pady=(0, 6))
        item_vars = {it: tk.BooleanVar(value=(it in cfg["enabled_volume_items"])) for it in CLEANUP_ITEMS}

        def set_all_items(val):
            for v in item_vars.values():
                v.set(val)

        btn_sel_all = tk.Button(top_t1, text=tr("set_select_all"), font=("Segoe UI", 8), bg="#e2e8f0", relief="flat", padx=8, pady=2, command=lambda: set_all_items(True))
        btn_sel_all.pack(side="left", padx=(0, 6))
        btn_desel_all = tk.Button(top_t1, text=tr("set_deselect_all"), font=("Segoe UI", 8), bg="#e2e8f0", relief="flat", padx=8, pady=2, command=lambda: set_all_items(False))
        btn_desel_all.pack(side="left")

        list_wrap = tk.Frame(tab1, bg="#ffffff", bd=1, relief="groove")
        list_wrap.pack(fill="both", expand=True, pady=(0, 8))
        canvas = tk.Canvas(list_wrap, bg="#ffffff", height=150, highlightthickness=0)
        vsb = ttk.Scrollbar(list_wrap, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg="#ffffff")
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        def _on_list_mousewheel(event):
            try:
                delta = int(-1 * (event.delta / 120)) if getattr(event, "delta", 0) else 0
                if delta:
                    canvas.yview_scroll(delta, "units")
            except Exception:
                pass

        canvas.bind("<MouseWheel>", _on_list_mousewheel)
        inner.bind("<MouseWheel>", _on_list_mousewheel)

        item_checks = {}
        for it in CLEANUP_ITEMS:
            cb = tk.Checkbutton(
                inner,
                text=get_cleanup_item_label(it),
                variable=item_vars[it],
                bg="#ffffff",
                anchor="w",
                font=("Segoe UI", 8),
            )
            cb.pack(fill="x", padx=6, pady=1)
            cb.bind("<MouseWheel>", _on_list_mousewheel)
            item_checks[it] = cb

        var_recycle = tk.BooleanVar(value=cfg["enable_recycle_bin"])
        var_dism = tk.BooleanVar(value=cfg["enable_dism_cleanup"])
        var_ss = tk.BooleanVar(value=cfg["enable_storage_sense_cache"])
        var_winold = tk.BooleanVar(value=cfg["enable_windows_old_cleanup"])

        opt_checks = []
        for v_var, t_key in (
            (var_recycle, "set_opt_recycle"),
            (var_dism, "set_opt_dism"),
            (var_ss, "set_opt_storage_sense"),
            (var_winold, "set_opt_winold"),
        ):
            opt_cb = tk.Checkbutton(tab1, text=tr(t_key), variable=v_var, bg="#ffffff", anchor="w", font=("Segoe UI", 8, "bold"))
            opt_cb.pack(fill="x", pady=1)
            opt_checks.append((opt_cb, t_key))

        def _open_windows_storage_sense():
            try:
                os.system("start ms-settings:storagesense")
            except Exception:
                try:
                    subprocess.Popen(["cmd.exe", "/c", "start", "ms-settings:storagesense"], shell=False)
                except Exception:
                    pass

        btn_open_ss = tk.Button(
            tab1,
            text=tr("set_open_storagesense"),
            font=("Segoe UI", 8, "bold"),
            bg="#f0fdf4",
            fg="#166534",
            relief="flat",
            padx=10,
            pady=5,
            command=_open_windows_storage_sense,
            cursor="hand2",
        )
        btn_open_ss.pack(anchor="w", pady=(8, 4))

        # --- Tab 2: Drives & Behavior ---
        def _build_delay_maps():
            d_map = {d: get_startup_delay_label(d) for d in VALID_STARTUP_DELAYS}
            return d_map, {v: k for k, v in d_map.items()}

        def _build_freq_maps():
            f_map = {
                "daily": tr("set_freq_daily"),
                "weekly": tr("set_freq_weekly"),
                "monthly": tr("set_freq_monthly"),
            }
            return f_map, {v: k for k, v in f_map.items()}

        def _build_weekday_maps():
            w_map = {wd: get_weekday_label(wd) for wd in VALID_WEEKDAYS}
            return w_map, {v: k for k, v in w_map.items()}

        sched_maps = {}
        sched_maps["delay_map"], sched_maps["delay_rev"] = _build_delay_maps()
        sched_maps["freq_map"], sched_maps["freq_rev"] = _build_freq_maps()
        sched_maps["weekday_map"], sched_maps["weekday_rev"] = _build_weekday_maps()

        var_scope = tk.StringVar(value=cfg["drive_scope"])
        lbl_drive = tk.Label(tab2, text=tr("set_drive_label"), bg="#ffffff", fg="#0f172a", font=("Segoe UI", 9, "bold"))
        lbl_drive.pack(anchor="w", pady=(2, 4))
        rb_drive_all = tk.Radiobutton(tab2, text=tr("set_drive_all"), variable=var_scope, value="all_fixed", bg="#ffffff", font=("Segoe UI", 8))
        rb_drive_all.pack(anchor="w", padx=10, pady=2)
        rb_drive_sys = tk.Radiobutton(tab2, text=tr("set_drive_sys", drive=SYSTEM_DRIVE), variable=var_scope, value="system_only", bg="#ffffff", font=("Segoe UI", 8))
        rb_drive_sys.pack(anchor="w", padx=10, pady=(2, 8))

        sd_row = tk.Frame(tab2, bg="#ffffff")
        sd_row.pack(fill="x", pady=(4, 6))
        lbl_startup_delay = tk.Label(sd_row, text=tr("set_startup_delay_label"), bg="#ffffff", font=("Segoe UI", 8, "bold"))
        lbl_startup_delay.pack(side="left")
        cur_delay_val = cfg.get("startup_delay_sec", 0)
        var_startup_delay_lbl = tk.StringVar(value=sched_maps["delay_map"].get(cur_delay_val, sched_maps["delay_map"][0]))
        startup_delay_combo = ttk.Combobox(
            sd_row,
            textvariable=var_startup_delay_lbl,
            values=list(sched_maps["delay_map"].values()),
            state="readonly",
            width=20,
        )
        startup_delay_combo.pack(side="right")

        ac_row = tk.Frame(tab2, bg="#ffffff")
        ac_row.pack(fill="x", pady=(4, 10))
        lbl_autoclose = tk.Label(ac_row, text=tr("set_autoclose_label"), bg="#ffffff", font=("Segoe UI", 8, "bold"))
        lbl_autoclose.pack(side="left")
        var_autoclose = tk.IntVar(value=cfg["auto_close_sec"])
        tk.Spinbox(ac_row, from_=0, to=30, textvariable=var_autoclose, width=5).pack(side="right")

        var_sound = tk.BooleanVar(value=cfg["play_sound"])
        var_updates = tk.BooleanVar(value=cfg["check_updates"])
        cb_sound = tk.Checkbutton(tab2, text=tr("set_opt_sound"), variable=var_sound, bg="#ffffff", font=("Segoe UI", 8))
        cb_sound.pack(anchor="w", pady=3)
        cb_updates = tk.Checkbutton(tab2, text=tr("set_opt_updates"), variable=var_updates, bg="#ffffff", font=("Segoe UI", 8))
        cb_updates.pack(anchor="w", pady=3)

        # --- Tab 3: Scheduler ---
        sched = cfg["schedule"]
        var_sched_en = tk.BooleanVar(value=sched["enabled"])
        cb_sched_en = tk.Checkbutton(tab3, text=tr("set_sched_enable"), variable=var_sched_en, bg="#ffffff", font=("Segoe UI", 9, "bold"))
        cb_sched_en.pack(anchor="w", pady=(2, 8))

        var_freq_lbl = tk.StringVar(value=sched_maps["freq_map"].get(sched["frequency"], sched_maps["freq_map"]["weekly"]))
        f_row = tk.Frame(tab3, bg="#ffffff")
        f_row.pack(fill="x", pady=4)
        lbl_freq = tk.Label(f_row, text=tr("set_sched_freq"), bg="#ffffff", font=("Segoe UI", 8))
        lbl_freq.pack(side="left")
        freq_combo = ttk.Combobox(f_row, textvariable=var_freq_lbl, values=list(sched_maps["freq_map"].values()), state="readonly", width=20)
        freq_combo.pack(side="right")

        var_weekday_lbl = tk.StringVar(value=sched_maps["weekday_map"].get(sched["weekday"], sched_maps["weekday_map"]["SUN"]))
        w_row = tk.Frame(tab3, bg="#ffffff")
        w_row.pack(fill="x", pady=4)
        lbl_weekday = tk.Label(w_row, text=tr("set_sched_weekday"), bg="#ffffff", font=("Segoe UI", 8))
        lbl_weekday.pack(side="left")
        weekday_combo = ttk.Combobox(w_row, textvariable=var_weekday_lbl, values=list(sched_maps["weekday_map"].values()), state="readonly", width=20)
        weekday_combo.pack(side="right")

        m_row = tk.Frame(tab3, bg="#ffffff")
        m_row.pack(fill="x", pady=4)
        lbl_monthday = tk.Label(m_row, text=tr("set_sched_monthday"), bg="#ffffff", font=("Segoe UI", 8))
        lbl_monthday.pack(side="left")
        var_monthday = tk.IntVar(value=sched["monthday"])
        tk.Spinbox(m_row, from_=1, to=28, textvariable=var_monthday, width=20).pack(side="right")

        t_row = tk.Frame(tab3, bg="#ffffff")
        t_row.pack(fill="x", pady=4)
        lbl_time = tk.Label(t_row, text=tr("set_sched_time"), bg="#ffffff", font=("Segoe UI", 8))
        lbl_time.pack(side="left")
        var_time = tk.StringVar(value=sched["time"])

        def _on_time_mousewheel(event):
            try:
                delta = 1 if (getattr(event, "delta", 0) > 0 or getattr(event, "num", 0) == 4) else (-1 if (getattr(event, "delta", 0) < 0 or getattr(event, "num", 0) == 5) else 0)
                if not delta:
                    return
                cur_val = var_time.get().strip()
                parts = cur_val.split(":")
                hh, mm = 3, 0
                if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                    hh = max(0, min(23, int(parts[0])))
                    mm = max(0, min(59, int(parts[1])))
                is_shift = (getattr(event, "state", 0) & 0x0001) != 0
                if is_shift:
                    total_mins = (hh * 60 + mm + (delta * 30)) % (24 * 60)
                    hh = total_mins // 60
                    mm = total_mins % 60
                else:
                    hh = (hh + delta) % 24
                var_time.set(f"{hh:02d}:{mm:02d}")
            except Exception:
                pass
            return "break"

        time_entry = tk.Entry(t_row, textvariable=var_time, width=22)
        time_entry.pack(side="right")
        time_entry.bind("<MouseWheel>", _on_time_mousewheel)
        time_entry.bind("<Button-4>", _on_time_mousewheel)
        time_entry.bind("<Button-5>", _on_time_mousewheel)
        t_row.bind("<MouseWheel>", _on_time_mousewheel)
        lbl_time.bind("<MouseWheel>", _on_time_mousewheel)

        is_reg = query_windows_scheduler_status()
        sched_status_state = {"registered": is_reg}
        sched_status_lbl = tk.Label(
            tab3,
            text=tr("set_sched_status_on", task=SCHEDULE_TASK_NAME) if is_reg else tr("set_sched_status_off"),
            bg="#ffffff",
            fg="#059669" if is_reg else "#64748b",
            font=("Segoe UI", 8, "bold"),
        )
        sched_status_lbl.pack(anchor="w", pady=(14, 2))

        def _collect_form():
            try:
                ac_val = int(var_autoclose.get())
            except Exception:
                ac_val = AUTO_CLOSE_SEC
            try:
                md_val = int(var_monthday.get())
            except Exception:
                md_val = 1
            raw = {
                "enabled_volume_items": [it for it in CLEANUP_ITEMS if item_vars[it].get()],
                "enable_recycle_bin": bool(var_recycle.get()),
                "enable_dism_cleanup": bool(var_dism.get()),
                "enable_storage_sense_cache": bool(var_ss.get()),
                "enable_windows_old_cleanup": bool(var_winold.get()),
                "drive_scope": var_scope.get(),
                "startup_delay_sec": sched_maps["delay_rev"].get(var_startup_delay_lbl.get(), 0),
                "auto_close_sec": ac_val,
                "play_sound": bool(var_sound.get()),
                "check_updates": bool(var_updates.get()),
                "schedule": {
                    "enabled": bool(var_sched_en.get()),
                    "frequency": sched_maps["freq_rev"].get(var_freq_lbl.get(), "weekly"),
                    "weekday": sched_maps["weekday_rev"].get(var_weekday_lbl.get(), "SUN"),
                    "monthday": md_val,
                    "time": var_time.get().strip(),
                },
            }
            return normalize_profile_config(raw)

        def _do_reset():
            dflt = get_portable_safe_profile()
            for it, v in item_vars.items():
                v.set(it in dflt["enabled_volume_items"])
            var_recycle.set(dflt["enable_recycle_bin"])
            var_dism.set(dflt["enable_dism_cleanup"])
            var_ss.set(dflt["enable_storage_sense_cache"])
            var_winold.set(dflt["enable_windows_old_cleanup"])
            var_scope.set(dflt["drive_scope"])
            var_startup_delay_lbl.set(sched_maps["delay_map"][dflt["startup_delay_sec"]])
            var_autoclose.set(dflt["auto_close_sec"])
            var_sound.set(dflt["play_sound"])
            var_updates.set(dflt["check_updates"])
            var_sched_en.set(False)
            var_freq_lbl.set(sched_maps["freq_map"]["weekly"])
            var_weekday_lbl.set(sched_maps["weekday_map"]["SUN"])
            var_monthday.set(1)
            var_time.set("03:00")

        def _do_save(run_now=False):
            new_cfg = _collect_form()
            var_autoclose.set(new_cfg["auto_close_sec"])
            var_monthday.set(new_cfg["schedule"]["monthday"])
            var_time.set(new_cfg["schedule"]["time"])
            save_installed_config(new_cfg)
            ok_sched, err_sched = sync_windows_scheduler(new_cfg["schedule"])
            if run_now:
                run_now_requested[0] = True
                close_dlg()
                if on_saved_cb:
                    on_saved_cb(new_cfg, run_now=True)
                return
            now_reg = query_windows_scheduler_status()
            sched_status_state["registered"] = now_reg
            sched_status_lbl.config(
                text=tr("set_sched_status_on", task=SCHEDULE_TASK_NAME) if now_reg else tr("set_sched_status_off"),
                fg="#059669" if now_reg else "#64748b",
            )
            if ok_sched:
                last_feedback_state["kind"] = "saved"
                last_feedback_state["err"] = ""
                feedback_lbl.config(text=tr("set_saved_msg"), fg="#059669")
            else:
                last_feedback_state["kind"] = "err"
                last_feedback_state["err"] = err_sched[:60]
                feedback_lbl.config(text=tr("set_sched_err", err=last_feedback_state["err"]), fg="#d97706")
            if on_saved_cb:
                on_saved_cb(new_cfg, run_now=False)

        btn_reset = tk.Button(btn_row, text=tr("set_btn_reset"), font=("Segoe UI", 8), bg="#e2e8f0", fg="#334155", relief="flat", padx=10, pady=5, command=_do_reset, cursor="hand2")
        btn_reset.pack(side="left")
        btn_close = tk.Button(btn_row, text=tr("set_btn_close"), font=("Segoe UI", 8), bg="#e2e8f0", fg="#475569", relief="flat", padx=10, pady=5, command=close_dlg, cursor="hand2")
        btn_close.pack(side="right", padx=(6, 0))
        btn_save_run = tk.Button(btn_row, text=tr("set_btn_save_run"), font=("Segoe UI", 8, "bold"), bg="#2563eb", fg="white", relief="flat", padx=10, pady=5, command=lambda: _do_save(True), cursor="hand2")
        btn_save_run.pack(side="right", padx=(6, 0))
        btn_save = tk.Button(btn_row, text=tr("set_btn_save"), font=("Segoe UI", 8, "bold"), bg="#059669", fg="white", relief="flat", padx=10, pady=5, command=lambda: _do_save(False), cursor="hand2")
        btn_save.pack(side="right")

        def _on_dlg_lang_change(event=None):
            _last_ui_interaction[0] = time.time()
            cur_delay_code = sched_maps["delay_rev"].get(var_startup_delay_lbl.get(), 0)
            cur_freq_code = sched_maps["freq_rev"].get(var_freq_lbl.get(), "weekly")
            cur_weekday_code = sched_maps["weekday_rev"].get(var_weekday_lbl.get(), "SUN")

            sel = dlg_lang_var.get()
            if "EN" in sel:
                current_lang[0] = "en"
            elif "JA" in sel:
                current_lang[0] = "ja"
            else:
                current_lang[0] = "ko"

            dialog.title(tr("set_win_title"))
            dlg_title_lbl.config(text=tr("set_win_title"))
            dlg_lang_lbl.config(text=tr("set_lang_label"))
            nb.tab(0, text=tr("set_tab_items"))
            nb.tab(1, text=tr("set_tab_behavior"))
            nb.tab(2, text=tr("set_tab_schedule"))

            btn_sel_all.config(text=tr("set_select_all"))
            btn_desel_all.config(text=tr("set_deselect_all"))
            for it, cb_w in item_checks.items():
                cb_w.config(text=get_cleanup_item_label(it))
            for opt_cb, t_key in opt_checks:
                opt_cb.config(text=tr(t_key))
            btn_open_ss.config(text=tr("set_open_storagesense"))

            lbl_drive.config(text=tr("set_drive_label"))
            rb_drive_all.config(text=tr("set_drive_all"))
            rb_drive_sys.config(text=tr("set_drive_sys", drive=SYSTEM_DRIVE))
            lbl_startup_delay.config(text=tr("set_startup_delay_label"))
            lbl_autoclose.config(text=tr("set_autoclose_label"))
            cb_sound.config(text=tr("set_opt_sound"))
            cb_updates.config(text=tr("set_opt_updates"))

            cb_sched_en.config(text=tr("set_sched_enable"))
            lbl_freq.config(text=tr("set_sched_freq"))
            lbl_weekday.config(text=tr("set_sched_weekday"))
            lbl_monthday.config(text=tr("set_sched_monthday"))
            lbl_time.config(text=tr("set_sched_time"))

            sched_maps["delay_map"], sched_maps["delay_rev"] = _build_delay_maps()
            sched_maps["freq_map"], sched_maps["freq_rev"] = _build_freq_maps()
            sched_maps["weekday_map"], sched_maps["weekday_rev"] = _build_weekday_maps()
            startup_delay_combo.config(values=list(sched_maps["delay_map"].values()))
            var_startup_delay_lbl.set(sched_maps["delay_map"].get(cur_delay_code, sched_maps["delay_map"][0]))
            freq_combo.config(values=list(sched_maps["freq_map"].values()))
            var_freq_lbl.set(sched_maps["freq_map"].get(cur_freq_code, sched_maps["freq_map"]["weekly"]))
            weekday_combo.config(values=list(sched_maps["weekday_map"].values()))
            var_weekday_lbl.set(sched_maps["weekday_map"].get(cur_weekday_code, sched_maps["weekday_map"]["SUN"]))

            is_now_reg = sched_status_state["registered"]
            sched_status_lbl.config(
                text=tr("set_sched_status_on", task=SCHEDULE_TASK_NAME) if is_now_reg else tr("set_sched_status_off")
            )

            btn_reset.config(text=tr("set_btn_reset"))
            btn_close.config(text=tr("set_btn_close"))
            btn_save_run.config(text=tr("set_btn_save_run"))
            btn_save.config(text=tr("set_btn_save"))

            if last_feedback_state["kind"] == "saved":
                feedback_lbl.config(text=tr("set_saved_msg"))
            elif last_feedback_state["kind"] == "err":
                feedback_lbl.config(text=tr("set_sched_err", err=last_feedback_state["err"]))

            if on_lang_sync_cb:
                try:
                    on_lang_sync_cb()
                except Exception:
                    pass

        dlg_lang_combo.bind("<<ComboboxSelected>>", _on_dlg_lang_change)
        dlg_lang_combo.bind("<Button-1>", lambda e: _last_ui_interaction.__setitem__(0, time.time()))

        _clamp_modal_geometry(root, dialog, 520, 480)
    except Exception:
        _settings_dialog_open[0] = False


# =============================================================================
# 9. Tkinter GUI 생성 및 메인 진입점
# =============================================================================
def open_url(url):
    _last_ui_interaction[0] = time.time()
    try:
        webbrowser.open_new_tab(url)
    except Exception as e:
        print(f"웹 브라우저 열기 실패: {e}")


def main():
    elevate_admin()
    runtime_ctx = detect_runtime_mode()
    is_installed_mode = runtime_ctx["mode"] == "installed"
    active_profile = load_installed_config() if is_installed_mode else get_portable_safe_profile()

    root = tk.Tk()
    root.title(tr("title"))

    base_dir = get_app_base_dir()
    bundle_dir = getattr(sys, "_MEIPASS", base_dir)
    icon_candidates = [
        os.path.join(bundle_dir, "assets", "app.ico"),
        os.path.join(bundle_dir, "app.ico"),
        os.path.join(base_dir, "assets", "app.ico"),
        os.path.join(base_dir, "app.ico"),
    ]
    for ic in icon_candidates:
        if os.path.exists(ic):
            try:
                root.iconbitmap(ic)
                break
            except Exception:
                pass

    win_w, win_h = 520, 425
    root.geometry(f"{win_w}x{win_h}")
    root.resizable(False, False)

    root.update_idletasks()
    screen_w = root.winfo_screenwidth()
    screen_h = root.winfo_screenheight()
    x = max(0, (screen_w - win_w) // 2)
    y = max(40, int((screen_h - win_h) * 0.22))
    root.geometry(f"{win_w}x{win_h}+{x}+{y}")

    root.lift()
    root.attributes("-topmost", True)
    root.after_idle(root.attributes, "-topmost", False)

    bg_color = "#f8fafc"
    card_color = "#ffffff"
    root.configure(bg=bg_color)

    container = tk.Frame(root, bg=card_color, padx=18, pady=14, relief="groove", bd=1)
    container.pack(fill="both", expand=True, padx=12, pady=12)

    # 프로그램 헤더 프레임 (타이틀 + 설정 버튼(인스톨 모드) + 언어 선택기)
    header_frame = tk.Frame(container, bg=card_color)
    header_frame.pack(fill="x", pady=(0, 4))

    header_label = tk.Label(
        header_frame,
        text=tr("title"),
        font=("Segoe UI", 10, "bold"),
        fg="#0f172a",
        bg=card_color,
        justify="left",
    )
    header_label.pack(side="left", expand=True, anchor="w")

    lang_var = tk.StringVar(value=LANG_LABELS.get(current_lang[0], "한국어 (KO)"))
    lang_combo = ttk.Combobox(
        header_frame,
        textvariable=lang_var,
        values=list(LANG_LABELS.values()),
        width=13,
        state="readonly",
    )
    lang_combo.pack(side="right", padx=(4, 0))

    mode_badge = tk.Label(
        container,
        text=tr("mode_installed") if is_installed_mode else tr("mode_portable"),
        font=("Segoe UI", 8, "bold"),
        fg="#1d4ed8" if is_installed_mode else "#047857",
        bg="#eff6ff" if is_installed_mode else "#ecfdf5",
        padx=8,
        pady=2,
    )
    mode_badge.pack(pady=(0, 4))

    prescan_data = {"report": None}
    prescan_label = tk.Label(
        container,
        text=tr("prescan_loading"),
        font=("Segoe UI", 8),
        fg="#334155",
        bg="#f1f5f9",
        padx=8,
        pady=4,
    )
    prescan_label.pack(fill="x", pady=(0, 6))

    work_started = [False]
    run_generation = [0]
    cleanup_ctrl = CleanupControl()
    stopped_by_user = [False]
    active_ui_state = {"render_fn": None}
    step5_info = {
        "done": False,
        "elapsed_sec": 0.0,
        "freed_diff": None,
        "final_free": None,
        "drives_str": SYSTEM_DRIVE,
        "remaining": AUTO_CLOSE_SEC,
        "waiting_dialog": False,
    }
    safeguard_state = {"samples": [], "count": 0}
    profile_holder = [active_profile]

    dev_label = tk.Label(
        container,
        text=f"Developed by {DEVELOPER_NAME}",
        font=("Segoe UI", 8, "italic"),
        fg="#64748b",
        bg=card_color,
    )
    dev_label.pack(pady=(0, 6))

    launch_action = resolve_launch_action(runtime_ctx)
    is_standalone_settings = launch_action == "standalone_settings"
    if is_standalone_settings:
        root.withdraw()

    show_wait_popup, initial_delay_sec = should_show_autostart_popup(runtime_ctx, profile_holder[0])
    autostart_state = {"active": show_wait_popup, "remaining": initial_delay_sec, "total": initial_delay_sec}
    autostart_dlg_state = {"win": None, "sync_fn": None}

    def _init_status_title():
        if is_standalone_settings:
            return tr("settings_idle_title")
        if autostart_state["active"]:
            return tr("autostart_countdown_title", sec=autostart_state["remaining"])
        return tr("preparing")

    def _init_status_detail():
        if is_standalone_settings:
            return tr("settings_idle_detail")
        if autostart_state["active"]:
            return tr("autostart_wait_detail")
        return tr("init_detail", flag=FLAG_NAME, count=len(profile_holder[0]["enabled_volume_items"]))

    status_label = tk.Label(
        container,
        text=_init_status_title(),
        font=("Segoe UI", 10, "bold"),
        fg="#2563eb",
        bg=card_color,
        wraplength=460,
    )
    status_label.pack(pady=2)

    detail_label = tk.Label(
        container,
        text=_init_status_detail(),
        font=("Segoe UI", 8),
        fg="#64748b",
        bg=card_color,
        wraplength=460,
    )
    detail_label.pack(pady=2)

    guard_btn_holder = [None]
    pending_autostart_id = [None]
    paused_in_settings_mode = [is_standalone_settings]

    def _on_safeguard_detected(samples, count):
        safeguard_state["samples"] = samples
        safeguard_state["count"] = count
        if guard_btn_holder[0] is not None:
            try:
                guard_btn_holder[0].config(text=tr("winold_guard_btn", count=count))
                guard_btn_holder[0].pack(pady=(4, 0))
            except Exception:
                pass

    guard_btn = tk.Button(
        container,
        text="",
        font=("Segoe UI", 8, "bold"),
        bg="#fef3c7",
        fg="#92400e",
        relief="solid",
        bd=1,
        padx=10,
        pady=3,
        cursor="hand2",
        command=lambda: show_safeguard_files_dialog(root, safeguard_state["samples"], safeguard_state["count"]),
    )
    guard_btn_holder[0] = guard_btn

    progress = ttk.Progressbar(
        container,
        length=460,
        mode="determinate" if (is_standalone_settings or autostart_state["active"]) else "indeterminate",
    )
    progress.pack(pady=8)
    if autostart_state["active"]:
        progress.config(maximum=max(1, autostart_state["total"]), value=0)
    elif not is_standalone_settings:
        progress.start(10)

    ctrl_frame = tk.Frame(container, bg=card_color)
    ctrl_frame.pack(pady=(2, 4))

    def _sync_control_buttons(active_pipeline, paused=False, countdown_wait=False):
        try:
            if active_pipeline:
                btn_pause.config(
                    state="normal",
                    text=tr("btn_resume") if paused else tr("btn_pause"),
                    bg="#059669" if paused else "#d97706",
                )
                btn_stop.config(
                    state="normal",
                    text=tr("btn_stop"),
                    bg="#dc2626",
                )
                if countdown_wait:
                    btn_run_now.config(text=tr("btn_run_now"))
                    btn_run_now.pack(side="left")
                else:
                    btn_run_now.pack_forget()
            else:
                btn_pause.config(
                    state="disabled",
                    text=tr("btn_pause"),
                    bg="#94a3b8",
                )
                btn_stop.config(
                    state="disabled",
                    text=tr("btn_stop"),
                    bg="#94a3b8",
                )
                btn_run_now.config(text=tr("btn_run_now"))
                btn_run_now.pack(side="left")
        except Exception:
            pass

    def _render_prescan_banner():
        rep = prescan_data.get("report")
        if rep is None:
            prescan_label.config(text=tr("prescan_loading"))
            return
        drvs = ", ".join(d.rstrip("\\") for d in rep.get("free_map", {}).keys()) or SYSTEM_DRIVE
        prescan_label.config(
            text=tr("prescan_summary", drives=drvs, est=rep.get("total_gb", 0.0), free=rep.get("total_free_gb", 0.0))
        )

    def _close_autostart_popup():
        _autostart_dialog_open[0] = False
        dlg = autostart_dlg_state.get("win")
        autostart_dlg_state["win"] = None
        autostart_dlg_state["sync_fn"] = None
        if dlg is not None:
            try:
                dlg.destroy()
            except Exception:
                pass

    def _sync_autostart_popup():
        sync_fn = autostart_dlg_state.get("sync_fn")
        if sync_fn is not None:
            try:
                sync_fn()
            except Exception:
                pass

    def _on_prescan_ready(rep):
        prescan_data["report"] = rep
        _render_prescan_banner()
        _sync_autostart_popup()

    def _start_cleanup_worker():
        _last_ui_interaction[0] = time.time()
        autostart_state["active"] = False
        _close_autostart_popup()
        if pending_autostart_id[0] is not None:
            try:
                root.after_cancel(pending_autostart_id[0])
            except Exception:
                pass
            pending_autostart_id[0] = None
        cleanup_ctrl.reset()
        stopped_by_user[0] = False
        paused_in_settings_mode[0] = False
        work_started[0] = True
        run_generation[0] += 1
        my_gen = run_generation[0]
        step5_info["done"] = False
        active_ui_state["render_fn"] = None
        safeguard_state["samples"] = []
        safeguard_state["count"] = 0
        try:
            root.unbind("<Enter>")
            root.unbind("<Button-1>")
        except Exception:
            pass
        try:
            guard_btn.pack_forget()
            status_label.config(text=tr("preparing"), fg="#2563eb")
            detail_label.config(text=tr("init_detail", flag=FLAG_NAME, count=len(profile_holder[0]["enabled_volume_items"])))
            progress.config(mode="indeterminate", maximum=100, value=0)
            progress.start(10)
        except Exception:
            pass
        _sync_control_buttons(True, paused=False, countdown_wait=False)
        worker = threading.Thread(
            target=perform_cleanup,
            args=(
                status_label,
                progress,
                detail_label,
                root,
                work_started,
                interactive_widgets,
                step5_info,
                active_ui_state,
                profile_holder[0],
                _on_prescan_ready,
                _on_safeguard_detected,
                run_generation,
                my_gen,
                cleanup_ctrl,
            ),
            daemon=True,
        )
        worker.start()

    def _tick_autostart_countdown():
        pending_autostart_id[0] = None
        if not autostart_state["active"] or stopped_by_user[0] or paused_in_settings_mode[0] or work_started[0]:
            return
        if cleanup_ctrl.is_paused():
            return
        autostart_state["remaining"] -= 1
        rem = autostart_state["remaining"]
        if rem <= 0:
            autostart_state["active"] = False
            _start_cleanup_worker()
            return
        try:
            status_label.config(text=tr("autostart_countdown_title", sec=rem), fg="#2563eb")
            detail_label.config(text=tr("autostart_wait_detail"))
            progress.config(value=max(0, autostart_state["total"] - rem))
        except Exception:
            pass
        _sync_autostart_popup()
        pending_autostart_id[0] = root.after(1000, _tick_autostart_countdown)

    def _toggle_pause():
        _last_ui_interaction[0] = time.time()
        if stopped_by_user[0] or paused_in_settings_mode[0]:
            return
        if autostart_state["active"] and not work_started[0]:
            if not cleanup_ctrl.is_paused():
                if pending_autostart_id[0] is not None:
                    try:
                        root.after_cancel(pending_autostart_id[0])
                    except Exception:
                        pass
                    pending_autostart_id[0] = None
                cleanup_ctrl.request_pause()
                try:
                    status_label.config(text=tr("paused_title"), fg="#d97706")
                    detail_label.config(text=tr("paused_detail"))
                except Exception:
                    pass
                _sync_control_buttons(True, paused=True, countdown_wait=True)
                _sync_autostart_popup()
            else:
                cleanup_ctrl.request_resume()
                try:
                    status_label.config(
                        text=tr("autostart_countdown_title", sec=autostart_state["remaining"]),
                        fg="#2563eb",
                    )
                    detail_label.config(text=tr("autostart_wait_detail"))
                except Exception:
                    pass
                _sync_control_buttons(True, paused=False, countdown_wait=True)
                _sync_autostart_popup()
                pending_autostart_id[0] = root.after(1000, _tick_autostart_countdown)
            return

        now_paused = cleanup_ctrl.toggle_pause()
        if now_paused:
            try:
                progress.stop()
                status_label.config(text=tr("paused_title"), fg="#d97706")
                detail_label.config(text=tr("paused_detail"))
            except Exception:
                pass
            _sync_control_buttons(True, paused=True)
        else:
            _sync_control_buttons(True, paused=False)
            try:
                status_label.config(fg="#2563eb")
                if step5_info["done"]:
                    s_txt, d_txt = _format_step5_texts(step5_info)
                    status_label.config(text=s_txt)
                    detail_label.config(text=d_txt)
                else:
                    progress.start(10)
                    render_fn = active_ui_state.get("render_fn")
                    if render_fn is not None:
                        s_txt, d_txt = render_fn()
                        status_label.config(text=s_txt)
                        if d_txt:
                            detail_label.config(text=d_txt)
                    else:
                        status_label.config(text=tr("preparing"))
                        detail_label.config(text=tr("init_detail", flag=FLAG_NAME, count=len(profile_holder[0]["enabled_volume_items"])))
            except Exception:
                pass

    def _stop_cleanup():
        _last_ui_interaction[0] = time.time()
        autostart_state["active"] = False
        _close_autostart_popup()
        if pending_autostart_id[0] is not None:
            try:
                root.after_cancel(pending_autostart_id[0])
            except Exception:
                pass
            pending_autostart_id[0] = None
        stopped_by_user[0] = True
        paused_in_settings_mode[0] = False
        cleanup_ctrl.request_stop()
        run_generation[0] += 1
        work_started[0] = False
        step5_info["done"] = False
        active_ui_state["render_fn"] = None
        _periodic_refresh_flag[0] = False
        threading.Thread(target=kill_lingering_cleanmgr, daemon=True).start()
        try:
            root.unbind("<Enter>")
            root.unbind("<Button-1>")
        except Exception:
            pass
        try:
            progress.stop()
            progress.config(mode="determinate", value=0)
            status_label.config(text=tr("stopped_title"), fg="#dc2626")
            detail_label.config(text=tr("stopped_detail"))
        except Exception:
            pass
        _sync_control_buttons(False)

    btn_pause = tk.Button(
        ctrl_frame,
        text=tr("btn_pause"),
        font=("Segoe UI", 8, "bold"),
        bg="#d97706",
        fg="white",
        disabledforeground="#f8fafc",
        relief="flat",
        padx=12,
        pady=4,
        cursor="hand2",
        command=_toggle_pause,
    )
    btn_pause.pack(side="left", padx=(0, 6))

    btn_stop = tk.Button(
        ctrl_frame,
        text=tr("btn_stop"),
        font=("Segoe UI", 8, "bold"),
        bg="#dc2626",
        fg="white",
        disabledforeground="#f8fafc",
        relief="flat",
        padx=12,
        pady=4,
        cursor="hand2",
        command=_stop_cleanup,
    )
    btn_stop.pack(side="left", padx=(0, 6))

    btn_run_now = tk.Button(
        ctrl_frame,
        text=tr("btn_run_now"),
        font=("Segoe UI", 8, "bold"),
        bg="#2563eb",
        fg="white",
        relief="flat",
        padx=12,
        pady=4,
        cursor="hand2",
        command=_start_cleanup_worker,
    )
    if is_standalone_settings:
        _sync_control_buttons(False)
    else:
        _sync_control_buttons(True, paused=False, countdown_wait=autostart_state["active"])

    def _halt_cleanup_for_settings():
        autostart_state["active"] = False
        _close_autostart_popup()
        if pending_autostart_id[0] is not None:
            try:
                root.after_cancel(pending_autostart_id[0])
            except Exception:
                pass
            pending_autostart_id[0] = None
        paused_in_settings_mode[0] = True
        stopped_by_user[0] = False
        cleanup_ctrl.request_stop()
        run_generation[0] += 1
        work_started[0] = False
        step5_info["done"] = False
        active_ui_state["render_fn"] = None
        _periodic_refresh_flag[0] = False
        threading.Thread(target=kill_lingering_cleanmgr, daemon=True).start()
        try:
            root.unbind("<Enter>")
            root.unbind("<Button-1>")
        except Exception:
            pass
        try:
            progress.stop()
            progress.config(mode="determinate", value=0)
            guard_btn.pack_forget()
            status_label.config(text=tr("settings_idle_title"), fg="#2563eb")
            detail_label.config(text=tr("settings_idle_detail"))
        except Exception:
            pass
        _sync_control_buttons(False)

    btn_settings = None
    if is_installed_mode:
        def _on_settings_saved(new_cfg, run_now=False):
            profile_holder[0] = new_cfg

            def _refresh_prescan():
                try:
                    drvs = resolve_target_drives(new_cfg)
                    rep = estimate_reclaimable_space(drvs, new_cfg)
                    root.after(0, lambda r=rep: _on_prescan_ready(r))
                except Exception:
                    pass

            threading.Thread(target=_refresh_prescan, daemon=True).start()
            if run_now:
                try:
                    root.deiconify()
                    root.lift()
                except Exception:
                    pass
                _start_cleanup_worker()

        def _sync_lang_from_dialog():
            lang_var.set(LANG_LABELS.get(current_lang[0], LANG_LABELS["ko"]))
            on_lang_change()

        def _open_settings_from_main():
            _halt_cleanup_for_settings()
            show_settings_dialog(
                root,
                profile_holder[0],
                on_saved_cb=_on_settings_saved,
                standalone=False,
                on_lang_sync_cb=_sync_lang_from_dialog,
            )

        btn_settings = tk.Button(
            header_frame,
            text=tr("btn_settings"),
            font=("Segoe UI", 8, "bold"),
            bg="#e0e7ff",
            fg="#3730a3",
            relief="flat",
            padx=8,
            pady=2,
            cursor="hand2",
            command=_open_settings_from_main,
        )
        btn_settings.pack(side="right", padx=(4, 0))

    # 최하단 소속회사 표시
    affiliation_label = tk.Label(
        container,
        text=tr("affiliation"),
        font=("Segoe UI", 8),
        fg="#64748b",
        bg=card_color,
        cursor="hand2",
    )
    affiliation_label.pack(side="bottom", pady=(4, 0))
    affiliation_label.bind("<Button-1>", lambda e: open_url(AFFILIATION_URL))

    footer_frame = tk.Frame(container, bg=card_color)
    footer_frame.pack(fill="x", side="bottom", pady=(6, 0))

    btn_releases = tk.Label(footer_frame, text=tr("releases"), font=("Segoe UI", 8, "underline"), fg="#0284c7", bg=card_color, cursor="hand2")
    btn_releases.pack(side="left", padx=4)
    btn_releases.bind("<Button-1>", lambda e: open_url(GITHUB_RELEASES_URL))

    sep_label = tk.Label(footer_frame, text="|", font=("Segoe UI", 8), fg="#cbd5e1", bg=card_color)
    sep_label.pack(side="left", padx=2)

    btn_blog = tk.Label(footer_frame, text=tr("blog"), font=("Segoe UI", 8, "underline"), fg="#0284c7", bg=card_color, cursor="hand2")
    btn_blog.pack(side="left", padx=4)
    btn_blog.bind("<Button-1>", lambda e: open_url(BLOG_URL))

    sep_label2 = tk.Label(footer_frame, text="|", font=("Segoe UI", 8), fg="#cbd5e1", bg=card_color)
    sep_label2.pack(side="left", padx=2)

    btn_github = tk.Label(footer_frame, text=tr("github"), font=("Segoe UI", 8, "underline"), fg="#0284c7", bg=card_color, cursor="hand2")
    btn_github.pack(side="left", padx=4)
    btn_github.bind("<Button-1>", lambda e: open_url(GITHUB_REPO_URL))

    interactive_widgets = {
        header_frame, lang_combo, prescan_label, mode_badge, guard_btn,
        ctrl_frame, btn_pause, btn_stop, btn_run_now,
        footer_frame, sep_label, sep_label2,
        affiliation_label, btn_releases, btn_blog, btn_github,
    }
    if btn_settings is not None:
        interactive_widgets.add(btn_settings)

    def on_lang_change(event=None):
        _last_ui_interaction[0] = time.time()
        sel = lang_var.get()
        if "EN" in sel:
            current_lang[0] = "en"
        elif "JA" in sel:
            current_lang[0] = "ja"
        else:
            current_lang[0] = "ko"

        root.title(tr("title"))
        header_label.config(text=tr("title"))
        mode_badge.config(text=tr("mode_installed") if is_installed_mode else tr("mode_portable"))
        if btn_settings is not None:
            btn_settings.config(text=tr("btn_settings"))
        if stopped_by_user[0] or paused_in_settings_mode[0]:
            _sync_control_buttons(False)
        else:
            _sync_control_buttons(True, paused=cleanup_ctrl.is_paused(), countdown_wait=autostart_state["active"])
        _render_prescan_banner()
        if safeguard_state["count"] > 0:
            guard_btn.config(text=tr("winold_guard_btn", count=safeguard_state["count"]))

        if cleanup_ctrl.is_paused():
            status_label.config(text=tr("paused_title"))
            detail_label.config(text=tr("paused_detail"))
        elif stopped_by_user[0]:
            status_label.config(text=tr("stopped_title"))
            detail_label.config(text=tr("stopped_detail"))
        elif not work_started[0]:
            if paused_in_settings_mode[0]:
                status_label.config(text=tr("settings_idle_title"))
                detail_label.config(text=tr("settings_idle_detail"))
            elif autostart_state["active"]:
                status_label.config(text=tr("autostart_countdown_title", sec=autostart_state["remaining"]))
                detail_label.config(text=tr("autostart_wait_detail"))
            else:
                status_label.config(text=tr("preparing"))
                detail_label.config(text=tr("init_detail", flag=FLAG_NAME, count=len(profile_holder[0]["enabled_volume_items"])))
        elif step5_info["done"]:
            s_txt, d_txt = _format_step5_texts(step5_info)
            status_label.config(text=s_txt)
            detail_label.config(text=d_txt)
        else:
            render_fn = active_ui_state.get("render_fn")
            if render_fn is not None:
                try:
                    s_txt, d_txt = render_fn()
                    status_label.config(text=s_txt)
                    if d_txt:
                        detail_label.config(text=d_txt)
                except Exception:
                    pass
        btn_releases.config(text=tr("releases"))
        btn_blog.config(text=tr("blog"))
        btn_github.config(text=tr("github"))
        affiliation_label.config(text=tr("affiliation"))
        _sync_autostart_popup()

    lang_combo.bind("<<ComboboxSelected>>", on_lang_change)
    lang_combo.bind("<Button-1>", lambda e: _last_ui_interaction.__setitem__(0, time.time()))

    if profile_holder[0].get("check_updates", True) and not is_standalone_settings:
        check_github_update_realtime(root, is_installed_mode=is_installed_mode)

    def _bg_prescan():
        drvs = resolve_target_drives(profile_holder[0])
        rep = estimate_reclaimable_space(drvs, profile_holder[0])
        try:
            root.after(0, lambda: _on_prescan_ready(rep))
        except Exception:
            pass

    def _sync_main_lang_from_dlg():
        lang_var.set(LANG_LABELS.get(current_lang[0], LANG_LABELS["ko"]))
        on_lang_change()

    def _open_autostart_popup():
        if (
            _exit_started[0]
            or not autostart_state["active"]
            or stopped_by_user[0]
            or paused_in_settings_mode[0]
            or work_started[0]
            or autostart_dlg_state["win"] is not None
        ):
            return
        try:
            _autostart_dialog_open[0] = True
            dlg = tk.Toplevel(root)
            autostart_dlg_state["win"] = dlg
            dlg.title(tr("autostart_dlg_title"))
            dlg.resizable(False, False)
            dlg.configure(bg="#f8fafc")
            dlg.attributes("-topmost", True)
            dlg.transient(root)
            for ic in icon_candidates:
                if os.path.exists(ic):
                    try:
                        dlg.iconbitmap(ic)
                        break
                    except Exception:
                        pass

            def _cancel_from_popup():
                _stop_cleanup()

            def _run_from_popup():
                _start_cleanup_worker()

            def _settings_from_popup():
                if is_installed_mode:
                    _open_settings_from_main()
                else:
                    _close_autostart_popup()

            def _on_popup_destroy(event):
                if event.widget is dlg:
                    _autostart_dialog_open[0] = False
                    autostart_dlg_state["win"] = None
                    autostart_dlg_state["sync_fn"] = None

            dlg.protocol("WM_DELETE_WINDOW", _cancel_from_popup)
            dlg.bind("<Escape>", lambda e: _cancel_from_popup())
            dlg.bind("<Destroy>", _on_popup_destroy)

            hdr = tk.Frame(dlg, bg="#1e3a8a", padx=16, pady=12)
            hdr.pack(fill="x")
            hdr_lbl = tk.Label(
                hdr,
                text=tr("autostart_dlg_header"),
                font=("Segoe UI", 10, "bold"),
                fg="#ffffff",
                bg="#1e3a8a",
                justify="left",
            )
            hdr_lbl.pack(anchor="w")

            body = tk.Frame(dlg, bg="#f8fafc", padx=16, pady=12)
            body.pack(fill="both", expand=True)

            btn_row = tk.Frame(body, bg="#f8fafc")
            btn_row.pack(fill="x", side="bottom", pady=(10, 0))

            dlg_count_lbl = tk.Label(
                body,
                text="",
                font=("Segoe UI", 10, "bold"),
                fg="#1d4ed8",
                bg="#f8fafc",
                justify="left",
                wraplength=480,
            )
            dlg_count_lbl.pack(anchor="w", pady=(0, 6))

            dlg_prog = ttk.Progressbar(
                body,
                mode="determinate",
                maximum=max(1, autostart_state["total"]),
                value=max(0, autostart_state["total"] - autostart_state["remaining"]),
            )
            dlg_prog.pack(fill="x", pady=(0, 8))

            dlg_prescan_lbl = tk.Label(
                body,
                text="",
                font=("Segoe UI", 8),
                fg="#334155",
                bg="#e2e8f0",
                padx=8,
                pady=4,
                justify="left",
                wraplength=475,
            )
            dlg_prescan_lbl.pack(fill="x", pady=(0, 8))

            dlg_desc_lbl = tk.Label(
                body,
                text=tr("autostart_dlg_desc"),
                font=("Segoe UI", 8),
                fg="#475569",
                bg="#f8fafc",
                justify="left",
                wraplength=480,
            )
            dlg_desc_lbl.pack(anchor="w")

            btn_dlg_settings = None
            if is_installed_mode:
                btn_dlg_settings = tk.Button(
                    btn_row,
                    text=tr("autostart_dlg_btn_settings"),
                    font=("Segoe UI", 8, "bold"),
                    bg="#e0e7ff",
                    fg="#3730a3",
                    relief="flat",
                    padx=10,
                    pady=5,
                    cursor="hand2",
                    command=_settings_from_popup,
                )
                btn_dlg_settings.pack(side="left")

            btn_dlg_cancel = tk.Button(
                btn_row,
                text=tr("autostart_dlg_btn_cancel"),
                font=("Segoe UI", 8, "bold"),
                bg="#dc2626",
                fg="white",
                relief="flat",
                padx=10,
                pady=5,
                cursor="hand2",
                command=_cancel_from_popup,
            )
            btn_dlg_cancel.pack(side="right", padx=(6, 0))

            btn_dlg_run = tk.Button(
                btn_row,
                text=tr("autostart_dlg_btn_run"),
                font=("Segoe UI", 8, "bold"),
                bg="#2563eb",
                fg="white",
                relief="flat",
                padx=10,
                pady=5,
                cursor="hand2",
                command=_run_from_popup,
            )
            btn_dlg_run.pack(side="right", padx=(6, 0))

            btn_dlg_pause = tk.Button(
                btn_row,
                text=tr("btn_pause"),
                font=("Segoe UI", 8, "bold"),
                bg="#d97706",
                fg="white",
                relief="flat",
                padx=10,
                pady=5,
                cursor="hand2",
                command=_toggle_pause,
            )
            btn_dlg_pause.pack(side="right")

            def _sync_popup_ui():
                if not dlg.winfo_exists():
                    return
                dlg.title(tr("autostart_dlg_title"))
                hdr_lbl.config(text=tr("autostart_dlg_header"))
                rem_sec = max(0, int(autostart_state["remaining"]))
                tot_sec = max(1, int(autostart_state["total"]))
                is_p = cleanup_ctrl.is_paused()
                if is_p:
                    dlg_count_lbl.config(text=tr("autostart_dlg_paused", sec=rem_sec), fg="#d97706")
                    btn_dlg_pause.config(text=tr("btn_resume"), bg="#059669")
                else:
                    dlg_count_lbl.config(
                        text=tr("autostart_dlg_countdown", sec=rem_sec, total=tot_sec),
                        fg="#1d4ed8",
                    )
                    btn_dlg_pause.config(text=tr("btn_pause"), bg="#d97706")
                dlg_prog.config(maximum=tot_sec, value=max(0, tot_sec - rem_sec))
                rep = prescan_data.get("report")
                if rep is None:
                    dlg_prescan_lbl.config(text=tr("prescan_loading"))
                else:
                    drvs = ", ".join(d.rstrip("\\") for d in rep.get("free_map", {}).keys()) or SYSTEM_DRIVE
                    dlg_prescan_lbl.config(
                        text=tr("prescan_summary", drives=drvs, est=rep.get("total_gb", 0.0), free=rep.get("total_free_gb", 0.0))
                    )
                dlg_desc_lbl.config(text=tr("autostart_dlg_desc"))
                btn_dlg_cancel.config(text=tr("autostart_dlg_btn_cancel"))
                btn_dlg_run.config(text=tr("autostart_dlg_btn_run"))
                if btn_dlg_settings is not None:
                    btn_dlg_settings.config(text=tr("autostart_dlg_btn_settings"))

            autostart_dlg_state["sync_fn"] = _sync_popup_ui
            _sync_popup_ui()
            _clamp_modal_geometry(root, dlg, 520, 270)
        except Exception:
            _autostart_dialog_open[0] = False
            autostart_dlg_state["win"] = None
            autostart_dlg_state["sync_fn"] = None

    if is_standalone_settings:
        # --settings 단독 실행: 메인 앱 창과 자동 정리 실행 없이 설정 창만 즉시 표시하여 저장 가능
        threading.Thread(target=_bg_prescan, daemon=True).start()
        root.after(80, lambda: show_settings_dialog(root, profile_holder[0], on_saved_cb=_on_settings_saved, standalone=True, on_lang_sync_cb=_sync_main_lang_from_dlg))
    elif show_wait_popup:
        # 인스톨 모드 지연 시작(10초 / 30초 / 1분): 사전 스캔 + 취소 가능 대기시간 안내 팝업 표시 후 정리 실행
        threading.Thread(target=_bg_prescan, daemon=True).start()
        root.after(80, _open_autostart_popup)
        pending_autostart_id[0] = root.after(1000, _tick_autostart_countdown)
    else:
        _start_cleanup_worker()

    root.protocol("WM_DELETE_WINDOW", lambda: force_cleanup_and_exit(root))
    root.mainloop()


# =============================================================================
# 10. GitHub Releases 실시간 자동 업데이트 확인 · 무결성 검증 · 셀프 업데이트 엔진
# =============================================================================
_TRUSTED_UPDATE_HOSTS = (
    "github.com",
    "objects.githubusercontent.com",
    "github-releases.githubusercontent.com",
    "release-assets.githubusercontent.com",
)


def is_trusted_github_asset_url(url):
    """GitHub 공식 HTTPS 다운로드 도메인인지 검증합니다."""
    if not url or not isinstance(url, str):
        return False
    try:
        parsed = urllib.parse.urlparse(url.strip())
        if parsed.scheme.lower() != "https":
            return False
        host = (parsed.hostname or "").lower()
        if not host:
            return False
        for allowed in _TRUSTED_UPDATE_HOSTS:
            if host == allowed or host.endswith(f".{allowed}"):
                return True
    except Exception:
        return False
    return False


def parse_sha256sums_text(raw_text):
    """SHA256SUMS.txt 내용을 파싱하여 {lowercase_filename: sha256_hex} 딕셔너리를 반환합니다."""
    result = {}
    if not raw_text:
        return result
    cleaned = str(raw_text).lstrip("\ufeff")
    for line in cleaned.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            continue
        hex_digest, fname = parts[0].strip().lower(), parts[1].strip()
        if len(hex_digest) != 64 or any(c not in "0123456789abcdef" for c in hex_digest):
            continue
        if fname.startswith("*"):
            fname = fname[1:].strip()
        fname_base = os.path.basename(fname.replace("\\", "/")).lower()
        if fname_base:
            result[fname_base] = hex_digest
    return result


def verify_downloaded_sha256(file_path, expected_hex):
    """다운로드된 파일의 SHA-256 해시를 검증합니다."""
    if not file_path or not os.path.isfile(file_path) or not expected_hex:
        return False
    expected_clean = str(expected_hex).strip().lower()
    if len(expected_clean) != 64:
        return False
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        while True:
            chunk = f.read(65536)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest().lower() == expected_clean


def select_release_update_assets(assets, is_installed_mode):
    """
    현재 실행 모드(설치 vs 포터블)에 맞는 GitHub Release 에셋과 SHA256SUMS.txt URL을 선택합니다.
    """
    info = {
        "kind": "none",
        "asset_name": "",
        "download_url": "",
        "size_bytes": 0,
        "sha256sums_url": "",
    }
    if not isinstance(assets, list):
        return info

    installer_cand = None
    portable_cand = None

    for item in assets:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "").strip()
        url = str(item.get("browser_download_url") or "").strip()
        if not name or not is_trusted_github_asset_url(url):
            continue
        lower = name.lower()
        size_val = int(item.get("size") or 0)

        if lower == "sha256sums.txt":
            info["sha256sums_url"] = url
            continue

        if lower.endswith(".exe"):
            if "setup" in lower and installer_cand is None:
                installer_cand = {"name": name, "url": url, "size": size_val}
            elif lower.startswith("diskcleanupauto") and "setup" not in lower and portable_cand is None:
                portable_cand = {"name": name, "url": url, "size": size_val}

    chosen = installer_cand if is_installed_mode else portable_cand
    if chosen:
        info["kind"] = "installer" if is_installed_mode else "portable"
        info["asset_name"] = chosen["name"]
        info["download_url"] = chosen["url"]
        info["size_bytes"] = chosen["size"]

    return info


def can_self_update(asset_info, is_frozen=None):
    """현재 환경에서 인앱 바이너리 셀프 업데이트가 가능한지 판별합니다."""
    if not isinstance(asset_info, dict) or not asset_info.get("download_url"):
        return (False, "upd_reason_no_asset")
    kind = asset_info.get("kind", "none")
    frozen = getattr(sys, "frozen", False) if is_frozen is None else bool(is_frozen)
    if kind == "installer":
        return (True, "")
    if kind == "portable":
        if frozen:
            return (True, "")
        return (False, "upd_reason_unfrozen")
    return (False, "upd_reason_no_asset")


def _sanitize_batch_path(p):
    """배치 파일에 안전하게 넣을 수 있는 경로인지 검증합니다."""
    s = os.path.abspath(str(p))
    if any(ch in s for ch in ('"', "\r", "\n", "&", "|", ">", "<", "^", "%")):
        raise ValueError(f"Unsafe path character for batch updater: {s}")
    return s


def build_self_update_batch_script(source_new_exe, target_exe, staging_dir, parent_pid, extra_args=None):
    """
    포터블 EXE 셀프 교체를 위한 분리형 Windows 배치 스크립트(CRLF)를 생성합니다.
    기존 프로세스 종료 대기 -> 잠금 해제 재시도 복사 -> 새 버전 재실행 -> 임시 폴더/자기 삭제 순서로 동작합니다.
    """
    src_safe = _sanitize_batch_path(source_new_exe)
    dst_safe = _sanitize_batch_path(target_exe)
    stg_safe = _sanitize_batch_path(staging_dir)
    pid_int = max(0, int(parent_pid))
    arg_str = f" {subprocess.list2cmdline(extra_args)}" if extra_args else ""

    lines = [
        "@echo off",
        "chcp 65001 >nul 2>&1",
        "setlocal EnableDelayedExpansion",
        f'set "SRC_EXE={src_safe}"',
        f'set "DST_EXE={dst_safe}"',
        f'set "STG_DIR={stg_safe}"',
        f"set /a WAIT_TRIES=0",
        ":WAIT_EXIT",
        f'tasklist /FI "PID eq {pid_int}" 2>nul | find "{pid_int}" >nul',
        "if errorlevel 1 goto COPY_LOOP",
        "set /a WAIT_TRIES+=1",
        "if !WAIT_TRIES! GEQ 25 goto COPY_LOOP",
        "ping -n 2 127.0.0.1 >nul",
        "goto WAIT_EXIT",
        ":COPY_LOOP",
        "set /a COPY_TRIES=0",
        ":TRY_COPY",
        'copy /Y "%SRC_EXE%" "%DST_EXE%" >nul 2>&1',
        "if not errorlevel 1 goto LAUNCH_NEW",
        "set /a COPY_TRIES+=1",
        "if !COPY_TRIES! GEQ 20 goto CLEANUP_EXIT",
        "ping -n 2 127.0.0.1 >nul",
        "goto TRY_COPY",
        ":LAUNCH_NEW",
        f'start "" "%DST_EXE%"{arg_str}',
        ":CLEANUP_EXIT",
        'del /f /q "%SRC_EXE%" >nul 2>&1',
        'rd /s /q "%STG_DIR%" >nul 2>&1',
        '(goto) 2>nul & del /f /q "%~f0"',
        "",
    ]
    return "\r\n".join(lines)


def launch_self_update_installer(installer_path):
    """검증된 Inno Setup 인스톨러를 무인 업그레이드 모드로 실행합니다."""
    abs_inst = os.path.abspath(installer_path)
    if not os.path.isfile(abs_inst) or not abs_inst.lower().endswith(".exe"):
        raise ValueError("Invalid installer executable path.")
    creation_flags = 0x00000008 if os.name == "nt" else 0
    subprocess.Popen(
        [abs_inst, "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART"],
        shell=False,
        close_fds=True,
        creationflags=creation_flags,
    )


def launch_portable_self_updater(new_exe_path, target_exe_path, staging_dir):
    """포터블 EXE 교체용 배치 업데이터를 분리 프로세스로 실행합니다."""
    script_text = build_self_update_batch_script(
        new_exe_path, target_exe_path, staging_dir, os.getpid()
    )
    bat_fd, bat_path = tempfile.mkstemp(prefix="DiskCleanupAuto_Swap_", suffix=".bat")
    try:
        with os.fdopen(bat_fd, "w", encoding="utf-8", newline="") as f:
            f.write(script_text)
    except Exception:
        try:
            os.remove(bat_path)
        except Exception:
            pass
        raise

    creation_flags = 0x08000008 if os.name == "nt" else 0  # CREATE_NO_WINDOW | DETACHED_PROCESS
    subprocess.Popen(
        [_sys32_exe("cmd.exe"), "/c", bat_path],
        shell=False,
        close_fds=True,
        creationflags=creation_flags,
    )


def show_update_dialog(root, latest_version, release_url, release_notes="", update_assets=None, is_installed_mode=False):
    if _exit_started[0]:
        return
    try:
        _update_dialog_open[0] = True
        asset_info = update_assets if isinstance(update_assets, dict) else {"kind": "none", "asset_name": "", "download_url": "", "size_bytes": 0, "sha256sums_url": ""}
        can_self, deny_reason_key = can_self_update(asset_info)

        dialog = tk.Toplevel(root)
        dialog.title(tr("upd_win_title"))
        dialog.resizable(False, False)
        dialog.configure(bg="#f8fafc")
        dialog.attributes("-topmost", True)
        dialog.transient(root)
        dialog.grab_set()

        cancel_event = threading.Event()
        is_downloading = [False]

        def close_dialog():
            if is_downloading[0]:
                cancel_event.set()
            _update_dialog_open[0] = False
            _last_ui_interaction[0] = time.time()
            try:
                dialog.grab_release()
            except Exception:
                pass
            try:
                dialog.destroy()
            except Exception:
                pass

        def on_dialog_destroy(event):
            if event.widget is dialog:
                cancel_event.set()
                _update_dialog_open[0] = False

        dialog.protocol("WM_DELETE_WINDOW", close_dialog)
        dialog.bind("<Escape>", lambda e: close_dialog())
        dialog.bind("<Destroy>", on_dialog_destroy)

        header = tk.Frame(dialog, bg="#1e293b", padx=16, pady=12)
        header.pack(fill="x")
        tk.Label(header, text=tr("upd_header", latest=latest_version), font=("Segoe UI", 11, "bold"), fg="#38bdf8", bg="#1e293b").pack(anchor="w")
        tk.Label(header, text=tr("upd_sub", current=CURRENT_VERSION, latest=latest_version), font=("Segoe UI", 9), fg="#94a3b8", bg="#1e293b").pack(anchor="w")

        body = tk.Frame(dialog, bg="#f8fafc", padx=16, pady=12)
        body.pack(fill="both", expand=True)

        btn_frame = tk.Frame(body, bg="#f8fafc")
        btn_frame.pack(fill="x", side="bottom", pady=(10, 0))

        notes_clean = (release_notes or "").strip()
        if len(notes_clean) > 130:
            notes_clean = notes_clean[:127] + "..."

        info_text = tr("upd_body", repo=GITHUB_REPO_URL, url=release_url or GITHUB_RELEASES_URL, notes=notes_clean or tr("upd_default_notes"))
        tk.Label(body, text=info_text, font=("Segoe UI", 9), fg="#334155", bg="#f8fafc", justify="left", wraplength=440).pack(anchor="w", fill="x")

        size_mb = max(0.1, float(asset_info.get("size_bytes") or 0) / (1024 * 1024))
        if can_self and asset_info.get("kind") == "installer":
            mode_txt = tr("upd_mode_installer", asset=asset_info["asset_name"], mb=size_mb)
        elif can_self and asset_info.get("kind") == "portable":
            mode_txt = tr("upd_mode_portable", asset=asset_info["asset_name"], mb=size_mb)
        else:
            mode_txt = tr("upd_mode_browser", reason=tr(deny_reason_key or "upd_reason_no_asset"))

        tk.Label(body, text=mode_txt, font=("Segoe UI", 8, "bold"), fg="#0f172a", bg="#f8fafc", justify="left", wraplength=440).pack(anchor="w", pady=(8, 0))

        if can_self and asset_info.get("sha256sums_url"):
            tk.Label(body, text=tr("upd_sha_badge"), font=("Segoe UI", 8), fg="#059669", bg="#f8fafc").pack(anchor="w", pady=(2, 0))

        progress_var = tk.DoubleVar(value=0.0)
        progress_bar = ttk.Progressbar(body, variable=progress_var, maximum=100, mode="determinate")
        progress_lbl = tk.Label(body, text="", font=("Segoe UI", 8), fg="#0369a1", bg="#f8fafc", justify="left", wraplength=440)

        win_h = 345 if can_self else 310
        _clamp_modal_geometry(root, dialog, 480, win_h)

        def open_github_page():
            webbrowser.open_new(release_url or GITHUB_RELEASES_URL)
            close_dialog()

        btn_close = tk.Button(btn_frame, text=tr("upd_btn_close"), font=("Segoe UI", 9), bg="#e2e8f0", fg="#475569", relief="flat", padx=12, pady=6, command=close_dialog, cursor="hand2")
        btn_web = tk.Button(btn_frame, text=tr("upd_btn_web"), font=("Segoe UI", 9), bg="#e0f2fe", fg="#0369a1", relief="flat", padx=10, pady=6, command=open_github_page, cursor="hand2")

        if can_self:
            def start_confirmed_self_update():
                if is_downloading[0]:
                    cancel_event.set()
                    return
                cancel_event.clear()
                is_downloading[0] = True
                btn_self.config(text=tr("upd_btn_cancel_dl"), bg="#dc2626")
                btn_web.config(state="disabled")
                btn_close.config(state="disabled")
                if not progress_bar.winfo_ismapped():
                    progress_bar.pack(fill="x", pady=(8, 2))
                    progress_lbl.pack(anchor="w")
                progress_var.set(0.0)
                progress_lbl.config(text=tr("upd_prog_dl", pct=0, done_mb=0.0, total_mb=size_mb), fg="#0369a1")

                def _safe_dlg_after(fn):
                    try:
                        if dialog.winfo_exists():
                            dialog.after(0, fn)
                    except Exception:
                        pass

                def _dl_worker():
                    staging_dir = tempfile.mkdtemp(prefix="DiskCleanupAuto_Upd_")
                    dl_path = os.path.join(staging_dir, asset_info["asset_name"])
                    try:
                        dl_url = asset_info["download_url"]
                        if not is_trusted_github_asset_url(dl_url):
                            raise ValueError(tr("upd_err_untrusted"))

                        req = urllib.request.Request(dl_url, headers={"User-Agent": f"DiskCleanupAuto-{CURRENT_VERSION}"})
                        with urllib.request.urlopen(req, timeout=20) as resp:
                            if not is_trusted_github_asset_url(resp.geturl()):
                                raise ValueError(tr("upd_err_untrusted"))
                            total_len = int(resp.headers.get("Content-Length") or asset_info.get("size_bytes") or 0)
                            downloaded = 0
                            with open(dl_path, "wb") as out_f:
                                while not cancel_event.is_set():
                                    chunk = resp.read(65536)
                                    if not chunk:
                                        break
                                    out_f.write(chunk)
                                    downloaded += len(chunk)
                                    if total_len > 0:
                                        pct = min(100, int((downloaded * 100) / total_len))
                                        t_mb = total_len / (1024 * 1024)
                                    else:
                                        pct = 50
                                        t_mb = max(0.1, downloaded / (1024 * 1024))
                                    d_mb = downloaded / (1024 * 1024)
                                    _safe_dlg_after(
                                        lambda p=pct, dm=d_mb, tm=t_mb: (
                                            progress_var.set(p),
                                            progress_lbl.config(text=tr("upd_prog_dl", pct=p, done_mb=dm, total_mb=tm)),
                                        ) if not cancel_event.is_set() and dialog.winfo_exists() else None
                                    )

                        if cancel_event.is_set():
                            raise InterruptedError(tr("upd_cancelled"))

                        sha_url = asset_info.get("sha256sums_url")
                        if sha_url and is_trusted_github_asset_url(sha_url):
                            _safe_dlg_after(lambda: progress_lbl.config(text=tr("upd_prog_sha")) if dialog.winfo_exists() else None)
                            sreq = urllib.request.Request(sha_url, headers={"User-Agent": f"DiskCleanupAuto-{CURRENT_VERSION}"})
                            with urllib.request.urlopen(sreq, timeout=10) as sresp:
                                if not is_trusted_github_asset_url(sresp.geturl()):
                                    raise ValueError(tr("upd_err_untrusted"))
                                sha_map = parse_sha256sums_text(sresp.read().decode("utf-8", errors="ignore"))
                            expected_hash = sha_map.get(asset_info["asset_name"].lower())
                            if expected_hash and not verify_downloaded_sha256(dl_path, expected_hash):
                                raise ValueError(tr("upd_err_sha_mismatch"))

                        _safe_dlg_after(
                            lambda: (
                                progress_var.set(100),
                                progress_lbl.config(text=tr("upd_prog_apply"), fg="#059669"),
                            ) if dialog.winfo_exists() else None
                        )

                        if asset_info["kind"] == "installer":
                            launch_self_update_installer(dl_path)
                        else:
                            launch_portable_self_updater(dl_path, sys.executable, staging_dir)

                        try:
                            root.after(300, lambda: force_cleanup_and_exit(root))
                        except Exception:
                            force_cleanup_and_exit(root)
                    except InterruptedError as ce:
                        shutil.rmtree(staging_dir, ignore_errors=True)
                        is_downloading[0] = False
                        _safe_dlg_after(
                            lambda msg=str(ce): (
                                btn_self.config(text=tr("upd_btn_dl"), bg="#0284c7", state="normal"),
                                btn_web.config(state="normal"),
                                btn_close.config(state="normal"),
                                progress_var.set(0),
                                progress_lbl.config(text=msg, fg="#64748b"),
                            ) if dialog.winfo_exists() else None
                        )
                    except Exception as ex:
                        shutil.rmtree(staging_dir, ignore_errors=True)
                        is_downloading[0] = False
                        _safe_dlg_after(
                            lambda err_s=str(ex): (
                                btn_self.config(text=tr("upd_btn_dl"), bg="#0284c7", state="normal"),
                                btn_web.config(state="normal"),
                                btn_close.config(state="normal"),
                                progress_lbl.config(text=tr("upd_err_msg", err=err_s), fg="#dc2626"),
                            ) if dialog.winfo_exists() else None
                        )

                threading.Thread(target=_dl_worker, daemon=True).start()

            btn_self = tk.Button(btn_frame, text=tr("upd_btn_dl"), font=("Segoe UI", 9, "bold"), bg="#0284c7", fg="white", relief="flat", padx=12, pady=6, command=start_confirmed_self_update, cursor="hand2")
            btn_self.pack(side="right", padx=(6, 0))
            btn_web.pack(side="right", padx=(6, 0))
            btn_close.pack(side="right")
        else:
            btn_dl_web = tk.Button(btn_frame, text=tr("upd_btn_web"), font=("Segoe UI", 9, "bold"), bg="#0284c7", fg="white", relief="flat", padx=12, pady=6, command=open_github_page, cursor="hand2")
            btn_dl_web.pack(side="right", padx=(6, 0))
            btn_close.pack(side="right")
    except Exception:
        _update_dialog_open[0] = False


def parse_semver(tag):
    """'v1.7.0' 형태 문자열을 (1, 7, 0) 정수 튜플로 변환"""
    try:
        clean = str(tag).strip().lstrip("vV").split("-")[0]
        parts = [int(p) for p in clean.split(".") if p.isdigit()]
        while len(parts) < 3:
            parts.append(0)
        return tuple(parts[:3])
    except Exception:
        return (0, 0, 0)


def check_github_update_realtime(root, is_installed_mode=False):
    def _worker():
        try:
            req = urllib.request.Request(
                GITHUB_API_LATEST,
                headers={"User-Agent": f"DiskCleanupAuto-{CURRENT_VERSION}"},
            )
            with urllib.request.urlopen(req, timeout=4) as resp:
                if resp.status == 200 and not _exit_started[0]:
                    data = json.loads(resp.read().decode("utf-8"))
                    latest_tag = (data.get("tag_name") or "").strip()
                    html_url = data.get("html_url") or GITHUB_RELEASES_URL
                    body_notes = data.get("name") or data.get("body") or ""
                    update_assets = select_release_update_assets(data.get("assets") or [], is_installed_mode)
                    if latest_tag and parse_semver(latest_tag) > parse_semver(CURRENT_VERSION):
                        root.after(
                            500,
                            lambda lt=latest_tag, hu=html_url, bn=body_notes, ua=update_assets: show_update_dialog(
                                root, lt, hu, bn, update_assets=ua, is_installed_mode=is_installed_mode
                            ),
                        )
        except Exception:
            pass

    threading.Thread(target=_worker, daemon=True).start()


if __name__ == "__main__":
    main()
'''

APP_VERSION = "v1.7.0"
APP_VERSION_TUPLE = (1, 7, 0, 0)
APP_VERSION_STR = "1.7.0.0"
APP_INTERNAL_NAME = "DiskCleanupAuto"
APP_EXE_NAME = f"{APP_INTERNAL_NAME}_{APP_VERSION}"

def generate_version_info_resource(ver_tuple=APP_VERSION_TUPLE, ver_str=APP_VERSION_STR, exe_name=APP_EXE_NAME):
    """
    Windows 파일 속성 [자세히(Details)] 탭에 영구 임베드되는
    VS_VERSIONINFO 리소스 텍스트를 버전업에 맞추어 완전 자동 생성합니다.
    """
    ver_tup_str = f"({ver_tuple[0]}, {ver_tuple[1]}, {ver_tuple[2]}, {ver_tuple[3]})"
    return f'''# UTF-8
# =============================================================================
# Windows PE Version Information Resource File (version_info.txt)
# Automatically synced by build_exe.py for Windows File Properties Details
# =============================================================================

VSVersionInfo(
  ffi=FixedFileInfo(
    filevers={ver_tup_str},
    prodvers={ver_tup_str},
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
        StringTable(
          '041204b0',
          [
            StringStruct('CompanyName', 'AhBiYout'),
            StringStruct('FileDescription', 'Windows 디스크 클린 오토'),
            StringStruct('FileVersion', '{ver_str}'),
            StringStruct('InternalName', '{APP_INTERNAL_NAME}'),
            StringStruct('LegalCopyright', 'Copyright (c) 2026 AhBiYout. All rights reserved.'),
            StringStruct('OriginalFilename', '{exe_name}.exe'),
            StringStruct('ProductName', 'Windows 디스크 클린 오토 ({APP_INTERNAL_NAME})'),
            StringStruct('ProductVersion', '{ver_str}'),
            StringStruct('Comments', 'Windows VolumeCaches 및 cleanmgr.exe 자동화 순차 정리 도구 (개발자: AhBiYout / https://ahbiyoutvibe.blogspot.com/)'),
            StringStruct('LegalTrademarks', 'AhBiYout'),
          ]
        ),
        StringTable(
          '040904b0',
          [
            StringStruct('CompanyName', 'AhBiYout'),
            StringStruct('FileDescription', 'Windows Disk Cleanup Auto Runner'),
            StringStruct('FileVersion', '{ver_str}'),
            StringStruct('InternalName', '{APP_INTERNAL_NAME}'),
            StringStruct('LegalCopyright', 'Copyright (c) 2026 AhBiYout. All rights reserved.'),
            StringStruct('OriginalFilename', '{exe_name}.exe'),
            StringStruct('ProductName', 'Windows Disk Cleanup Auto'),
            StringStruct('ProductVersion', '{ver_str}'),
            StringStruct('Comments', 'Windows VolumeCaches & cleanmgr automated sequential cleaner'),
            StringStruct('LegalTrademarks', 'AhBiYout'),
          ]
        )
      ]
    ),
    VarFileInfo([VarStruct('Translation', [1042, 1200, 1033, 1200])])
  ]
)
'''

def print_header(title):
    print("\n" + "=" * 79)
    print(f"  {title}")
    print("=" * 79 + "\n")

def safe_pause():
    try:
        input("\nPress Enter to exit...")
    except EOFError:
        pass

def run_cmd(cmd_list, description=None):
    if description:
        print(f"[*] {description}...")
    try:
        res = subprocess.run(cmd_list, check=True)
        return res.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"\n[ERROR] Command failed with exit code {e.returncode}: {' '.join(cmd_list)}")
        return False
    except Exception as e:
        print(f"\n[ERROR] Execution error: {e}")
        return False

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)

    print_header("[AhBiYout] Python to Portable EXE Auto Builder (v1.7.0)")
    print(f"Working Directory: {script_dir}")
    print(f"Python Version   : {sys.version.split()[0]} ({sys.executable})")

    # 1. Check / Install PyInstaller
    print_header("[1/5] Checking PyInstaller Compiler")
    try:
        import PyInstaller
        print(f"[OK] PyInstaller is already installed: {PyInstaller.__version__}")
    except ImportError:
        print("[*] PyInstaller not detected. Installing via pip...")
        res = subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pyinstaller"])
        if res.returncode != 0:
            print("\n[ERROR] Failed to install PyInstaller via pip!")
            print("Please check your internet connection or install manually with:")
            print("  pip install pyinstaller")
            safe_pause()
            sys.exit(1)
        print("[OK] PyInstaller installed successfully.")

    # 2. Find Target Python Source
    print_header("[2/5] Detecting Target Python Script")
    candidates = [
        "disk_cleanup_gui.py",
        "disk_cleanup.py",
        "disk_cleanup_deep.py",
        "disk_cleanup_cli.py",
        "main.py"
    ]

    target_file = None
    for cand in candidates:
        full_path = os.path.join(script_dir, cand)
        if os.path.exists(full_path):
            target_file = cand
            break

    if not target_file:
        print("[*] Target python script not found in folder.")
        print("[*] Auto-generating default 'disk_cleanup_gui.py' (v1.7.0)...")
        target_path = os.path.join(script_dir, "disk_cleanup_gui.py")
        try:
            with open(target_path, "w", encoding="utf-8") as f:
                f.write(DEFAULT_GUI_SOURCE.strip() + "\n")
            target_file = "disk_cleanup_gui.py"
            print(f"[OK] Auto-created: {target_path}")
        except Exception as e:
            print(f"[ERROR] Could not auto-generate target file: {e}")
            safe_pause()
            sys.exit(1)

    print(f"[OK] Target script ready: {target_file}")

    # 2-1. Prepare Windows File Properties (Version Info Resource Auto-Update)
    version_file = os.path.join(script_dir, "version_info.txt")
    need_version_write = False
    if not os.path.exists(version_file):
        need_version_write = True
        print(f"[*] Creating Windows Version Resource ({version_file})...")
    else:
        try:
            with open(version_file, "r", encoding="utf-8") as vf:
                v_content = vf.read()
            if APP_VERSION_STR not in v_content or APP_EXE_NAME not in v_content or "cisnet" in v_content.lower():
                need_version_write = True
                print(f"[*] Updating Windows Version Resource to current version ({APP_VERSION_STR})...")
        except Exception:
            need_version_write = True

    if need_version_write:
        try:
            with open(version_file, "w", encoding="utf-8") as f:
                f.write(generate_version_info_resource().strip() + "\n")
            print(f"[OK] File properties metadata auto-updated: {version_file} (v{APP_VERSION_STR})")
        except Exception as e:
            print(f"[WARN] Could not write version_info.txt: {e}")
    else:
        print(f"[OK] Version Info Resource up-to-date: {version_file} (v{APP_VERSION_STR})")

    # 3. Compile EXE with PyInstaller
    print_header("[3/5] Compiling Single Standalone EXE with Windows File Details")
    exe_name = APP_EXE_NAME
    dist_dir = os.path.join(script_dir, "dist")
    build_dir = os.path.join(script_dir, "build")
    release_dir = os.path.join(script_dir, "Release")

    # 이전 빌드 잔류 디렉터리 사전 정리 (Inno Setup 충돌 방지)
    for d in (dist_dir, build_dir):
        if os.path.exists(d):
            shutil.rmtree(d, ignore_errors=True)

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--clean",
        f"--name={exe_name}",
        "--noconsole",
        "--uac-admin",
        f"--distpath={dist_dir}",
        f"--workpath={build_dir}",
        f"--specpath={script_dir}",
    ]

    icon_path = os.path.join(script_dir, "app.ico")
    if not os.path.exists(icon_path):
        icon_path = os.path.join(script_dir, "assets", "app.ico")
    if os.path.exists(icon_path):
        cmd.append(f"--icon={icon_path}")
        cmd.append(f"--add-data={icon_path}{os.pathsep}assets")
        print(f"  - [아이콘 리소스] 앱 및 실행 파일 아이콘 적용: {icon_path}")

    if os.path.exists(version_file):
        cmd.append(f"--version-file={version_file}")
        print("  - [자세히 속성] 파일 설명 : Windows 디스크 클린 오토")
        print(f"  - [자세히 속성] 제품 이름 : Windows 디스크 클린 오토 ({APP_INTERNAL_NAME})")
        print(f"  - [자세히 속성] 파일 버전 : {APP_VERSION_STR}")
        print(f"  - [자세히 속성] 제품 버전 : {APP_VERSION_STR}")
        print(f"  - [자세히 속성] 원본 파일 : {exe_name}.exe")
        print("  - [자세히 속성] 저 작 권  : Copyright (c) 2026 AhBiYout. All rights reserved.")
        print("  - [자세히 속성] 회 사 명  : AhBiYout (https://ahbiyoutvibe.blogspot.com/)")
        print("  - [자세히 속성] 언    어  : 한국어 (대한민국) / Unicode\n")

    cmd.append(target_file)

    print(f"Running command: {' '.join(cmd)}\n")
    build_success = run_cmd(cmd, "PyInstaller Compilation")
    if not build_success:
        print("\n[ERROR] PyInstaller compilation failed!")
        safe_pause()
        sys.exit(1)

    # 4. Move to Release folder (prevent duplicate dist+Release packaging during ISCC)
    print_header("[4/5] Finalizing Executable Deployment")
    os.makedirs(release_dir, exist_ok=True)
    source_exe = os.path.join(dist_dir, f"{exe_name}.exe")
    final_exe = os.path.join(release_dir, f"{exe_name}.exe")

    if os.path.exists(source_exe):
        try:
            if os.name == "nt":
                subprocess.run(
                    ["taskkill", "/F", "/IM", f"{exe_name}.exe"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=0x08000000,
                    timeout=5,
                )
                time.sleep(0.5)
            if os.path.exists(final_exe):
                os.chmod(final_exe, 0o666)
            shutil.move(source_exe, final_exe)
            print(f"[OK] Output binary saved to: {final_exe}")
        except Exception as e:
            print(f"[WARN] Could not move to Release folder ({e}). Exe is located at: {source_exe}")
            final_exe = source_exe

    # 4.5. Create Portable ZIP bundle (WindowsDiskCleanup_Portable_v1.7.0.zip)
    final_portable_zip = None
    if os.path.exists(final_exe):
        portable_zip_path = os.path.join(release_dir, f"WindowsDiskCleanup_Portable_{APP_VERSION}.zip")
        try:
            with zipfile.ZipFile(portable_zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
                zf.write(final_exe, arcname=os.path.basename(final_exe))
                optional_files = [
                    (os.path.join(script_dir, "register_scheduler.bat"), "register_scheduler.bat"),
                    (os.path.join(script_dir, "LICENSE"), "LICENSE"),
                    (os.path.join(script_dir, "LICENSE_KO.txt"), "LICENSE_KO.txt"),
                    (os.path.join(script_dir, "README.md"), "README.md"),
                    (os.path.join(script_dir, "README_EN.md"), "README_EN.md"),
                    (os.path.join(script_dir, "README_JA.md"), "README_JA.md"),
                ]
                docs_dir = os.path.join(script_dir, "docs")
                if os.path.isdir(docs_dir):
                    for doc_name in sorted(os.listdir(docs_dir)):
                        if doc_name.lower().endswith(".md"):
                            optional_files.append((os.path.join(docs_dir, doc_name), f"docs/{doc_name}"))
                ico_src = os.path.join(script_dir, "assets", "app.ico")
                if not os.path.exists(ico_src):
                    ico_src = os.path.join(script_dir, "app.ico")
                if os.path.exists(ico_src):
                    optional_files.append((ico_src, "assets/app.ico"))
                for src_path, arc_name in optional_files:
                    if os.path.exists(src_path):
                        zf.write(src_path, arcname=arc_name)
            final_portable_zip = portable_zip_path
            print(f"[OK] Portable ZIP archive created: {final_portable_zip}")
        except Exception as e:
            print(f"[WARN] Could not create Portable ZIP archive ({e}).")

    # 5. Inno Setup Installer Compilation (if ISCC is available and installer.iss exists)
    installer_iss = os.path.join(script_dir, "installer.iss")
    final_installer = None
    if os.path.exists(installer_iss):
        print_header("[5/5] Inno Setup Installer Packaging")
        iscc_candidates = [
            r"C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
            r"C:\Program Files\Inno Setup 6\ISCC.exe",
            r"C:\Inno Setup 6\ISCC.exe",
            shutil.which("iscc"),
            shutil.which("ISCC"),
        ]
        iscc_path = next((p for p in iscc_candidates if p and os.path.exists(p)), None)
        if iscc_path:
            print(f"[*] Inno Setup Compiler found: {iscc_path}")
            print("[*] Compiling installer (.iss)...")
            os.makedirs(os.path.join(script_dir, "Output"), exist_ok=True)
            res = subprocess.run([iscc_path, installer_iss], cwd=script_dir)
            if res.returncode == 0:
                print("[OK] Installer compiled successfully!")
                output_installer = os.path.join(script_dir, "Output", f"WindowsDiskCleanup_Setup_{APP_VERSION}.exe")
                if os.path.exists(output_installer):
                    final_installer = os.path.join(release_dir, f"WindowsDiskCleanup_Setup_{APP_VERSION}.exe")
                    if os.path.exists(final_installer):
                        os.chmod(final_installer, 0o666)
                    shutil.copy2(output_installer, final_installer)
                    print(f"[OK] Installer copied to Release folder: {final_installer}")
            else:
                print(f"[WARN] Inno Setup compiler exited with code {res.returncode}")
        else:
            print("[INFO] Inno Setup (ISCC.exe) not found on system. Skipping installer packaging.")
            print("       (Download from: https://jrsoftware.org/isdl.php)")

    # 5.5. Generate SHA256SUMS.txt in Release folder
    sha_file = os.path.join(release_dir, "SHA256SUMS.txt")
    try:
        sha_lines = []
        for fname in sorted(os.listdir(release_dir)):
            fpath = os.path.join(release_dir, fname)
            if os.path.isfile(fpath) and fname != "SHA256SUMS.txt" and fname.lower().endswith((".exe", ".zip")):
                h = hashlib.sha256()
                with open(fpath, "rb") as hf:
                    for chunk in iter(lambda: hf.read(65536), b""):
                        h.update(chunk)
                sha_lines.append(f"{h.hexdigest()}  {fname}")
        if sha_lines:
            with open(sha_file, "w", encoding="utf-8") as sf:
                sf.write("\n".join(sha_lines) + "\n")
            print(f"[OK] SHA256 checksum manifest generated: {sha_file}")
    except Exception as e:
        print(f"[WARN] Could not generate SHA256SUMS.txt: {e}")

    # Clean artifacts
    print("[*] Cleaning temporary build artifacts...")
    if os.path.exists(build_dir):
        shutil.rmtree(build_dir, ignore_errors=True)
    if os.path.exists(dist_dir) and final_exe != source_exe:
        shutil.rmtree(dist_dir, ignore_errors=True)
    spec_file = os.path.join(script_dir, f"{exe_name}.spec")
    if os.path.exists(spec_file):
        try:
            os.remove(spec_file)
        except OSError:
            pass

    print_header("[SUCCESS] Build Complete!")
    print(f"  [1] Portable Single EXE : {final_exe}")
    if final_portable_zip and os.path.exists(final_portable_zip):
        print(f"  [2] Portable ZIP Bundle : {final_portable_zip}")
    if final_installer and os.path.exists(final_installer):
        print(f"  [3] Windows Installer   : {final_installer}")
    if os.path.exists(sha_file):
        print(f"  [4] SHA256 Checksums    : {sha_file}")
    print("- Standalone Single EXE, Portable ZIP & Inno Setup Installer")
    print("- Built-in UAC Administrator privileges & Quiet Firewall Registration")
    print("=" * 79)

    if os.name == "nt" and os.path.exists(final_exe):
        try:
            subprocess.Popen(["explorer.exe", f"/select,{final_exe}"])
        except Exception:
            pass

    safe_pause()

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\n[FATAL ERROR] {exc}")
        import traceback
        traceback.print_exc()
        safe_pause()
        sys.exit(1)
