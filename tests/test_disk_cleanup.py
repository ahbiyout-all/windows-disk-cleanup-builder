import ast
import os
import re
import tempfile
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

import sys
import types

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    import tkinter  # noqa: F401
except ImportError:
    _tk_stub = types.ModuleType("tkinter")
    _tk_stub.Tk = object
    _tk_stub.Toplevel = object
    _ttk_stub = types.ModuleType("tkinter.ttk")
    _tk_stub.ttk = _ttk_stub
    sys.modules["tkinter"] = _tk_stub
    sys.modules["tkinter.ttk"] = _ttk_stub

import disk_cleanup_gui as gui


class TestSemVerAndLocale(unittest.TestCase):
    def test_parse_semver(self):
        self.assertEqual(gui.parse_semver("v1.7.0"), (1, 7, 0))
        self.assertEqual(gui.parse_semver("1.6.2-beta"), (1, 6, 2))
        self.assertEqual(gui.parse_semver("V2.0"), (2, 0, 0))
        self.assertEqual(gui.parse_semver("invalid"), (0, 0, 0))
        self.assertTrue(gui.parse_semver("v1.7.0") > gui.parse_semver("v1.6.0"))

    def test_translations_parity_and_placeholders(self):
        self.assertEqual(set(gui.TRANSLATIONS.keys()), {"ko", "en", "ja"})
        ko_keys = set(gui.TRANSLATIONS["ko"].keys())
        ph_pattern = re.compile(r"\{[a-zA-Z0-9_:.]+\}")
        for lang in ("en", "ja"):
            self.assertEqual(set(gui.TRANSLATIONS[lang].keys()), ko_keys, f"Key mismatch in {lang}")
        for k in ko_keys:
            ko_ph = set(ph_pattern.findall(gui.TRANSLATIONS["ko"][k]))
            for lang in ("en", "ja"):
                lang_ph = set(ph_pattern.findall(gui.TRANSLATIONS[lang][k]))
                self.assertEqual(lang_ph, ko_ph, f"Placeholder mismatch for '{k}' in '{lang}'")


class TestRuntimeModesAndConfig(unittest.TestCase):
    def test_portable_vs_installed_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            # No marker -> portable
            res_port = gui.detect_runtime_mode(argv=[], base_dir=tmp)
            self.assertEqual(res_port["mode"], "portable")
            self.assertFalse(res_port["open_settings"])

            # Marker file -> installed
            marker = Path(tmp) / gui.INSTALLED_MARKER_FILE
            marker.write_text("installed=1\n", encoding="utf-8")
            res_inst = gui.detect_runtime_mode(argv=[], base_dir=tmp)
            self.assertEqual(res_inst["mode"], "installed")

            # Explicit --portable overrides marker
            res_force_port = gui.detect_runtime_mode(argv=["--portable"], base_dir=tmp)
            self.assertEqual(res_force_port["mode"], "portable")

            # --settings forces installed & opens settings dialog
            res_settings = gui.detect_runtime_mode(argv=["--settings"], base_dir=tmp)
            self.assertEqual(res_settings["mode"], "installed")
            self.assertTrue(res_settings["open_settings"])

    def test_installed_config_roundtrip_and_sanitization(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg_path = os.path.join(tmp, "config.json")
            dirty = {
                "enabled_volume_items": ["Temporary Files", "NonExistentItem", "Recycle Bin"],
                "enable_dism_cleanup": False,
                "enable_storage_sense_cache": True,
                "drive_scope": "system_only",
                "auto_close_sec": 999,
                "schedule": {
                    "enabled": True,
                    "frequency": "monthly",
                    "weekday": "INVALID",
                    "monthday": 45,
                    "time": "04:30",
                },
            }
            ok = gui.save_installed_config(dirty, config_path=cfg_path)
            self.assertTrue(ok)
            loaded = gui.load_installed_config(config_path=cfg_path)
            self.assertEqual(loaded["enabled_volume_items"], ["Temporary Files", "Recycle Bin"])
            self.assertFalse(loaded["enable_dism_cleanup"])
            self.assertEqual(loaded["drive_scope"], "system_only")
            self.assertEqual(loaded["auto_close_sec"], 30)
            self.assertEqual(loaded["schedule"]["weekday"], "SUN")
            self.assertEqual(loaded["schedule"]["monthday"], 28)
            self.assertEqual(loaded["schedule"]["time"], "04:30")

    def test_portable_safe_profile_defaults(self):
        prof = gui.get_portable_safe_profile()
        self.assertEqual(prof["enabled_volume_items"], gui.CLEANUP_ITEMS)
        self.assertTrue(prof["enable_recycle_bin"])
        self.assertTrue(prof["enable_dism_cleanup"])
        self.assertTrue(prof["enable_storage_sense_cache"])
        self.assertTrue(prof["enable_windows_old_cleanup"])
        self.assertFalse(prof["schedule"]["enabled"])


class TestSchedulerAndSafeGuard(unittest.TestCase):
    def test_build_schtasks_args(self):
        weekly_args = gui.build_schtasks_create_args(
            {"frequency": "weekly", "weekday": "FRI", "time": "02:15"},
            r"C:\Program Files\App\DiskCleanupAuto.exe",
        )
        self.assertIn("/sc", weekly_args)
        self.assertIn("WEEKLY", weekly_args)
        self.assertIn("FRI", weekly_args)
        self.assertIn("02:15", weekly_args)
        self.assertIn('"C:\\Program Files\\App\\DiskCleanupAuto.exe" --installed', weekly_args)

        daily_args = gui.build_schtasks_create_args(
            {"frequency": "daily", "time": "01:00"},
            r"C:\App\DiskCleanupAuto.exe",
        )
        self.assertIn("DAILY", daily_args)

        monthly_args = gui.build_schtasks_create_args(
            {"frequency": "monthly", "monthday": 15, "time": "04:00"},
            r"C:\App\DiskCleanupAuto.exe",
        )
        self.assertIn("MONTHLY", monthly_args)
        self.assertIn("15", monthly_args)

    def test_windows_old_safeguard_ko_en_ja_and_sample_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            old_dir = Path(tmp) / "Windows.old"
            # System-only junk should not trigger Safe-Guard
            (old_dir / "Users" / "Kim" / "Desktop").mkdir(parents=True)
            (old_dir / "Users" / "Kim" / "Desktop" / "desktop.ini").write_text("sys", encoding="utf-8")
            (old_dir / "Users" / "Public" / "Desktop").mkdir(parents=True)
            (old_dir / "Users" / "Public" / "Desktop" / "public.txt").write_text("pub", encoding="utf-8")

            has_data, count, samples = gui.scan_windows_old_safety(windows_old_dir=str(old_dir))
            self.assertFalse(has_data)
            self.assertEqual(count, 0)
            self.assertEqual(samples, [])

            # Add real Korean/English/Japanese personal files
            (old_dir / "Users" / "Kim" / "바탕 화면").mkdir(parents=True)
            (old_dir / "Users" / "Kim" / "바탕 화면" / "report.docx").write_text("data1", encoding="utf-8")
            (old_dir / "Users" / "Sato" / "デスクトップ").mkdir(parents=True)
            (old_dir / "Users" / "Sato" / "デスクトップ" / "notes.txt").write_text("data2", encoding="utf-8")
            (old_dir / "Users" / "Kim" / "OneDrive").mkdir(parents=True)
            (old_dir / "Users" / "Kim" / "OneDrive" / "photo.jpg").write_bytes(b"12345")

            has_data, count, samples = gui.scan_windows_old_safety(windows_old_dir=str(old_dir))
            self.assertTrue(has_data)
            self.assertEqual(count, 3)
            self.assertEqual(len(samples), 3)
            joined = "\n".join(samples)
            self.assertIn("report.docx", joined)
            self.assertIn("notes.txt", joined)
            self.assertIn("photo.jpg", joined)

    def test_estimate_reclaimable_space(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache_dir = Path(tmp) / "cache"
            cache_dir.mkdir()
            (cache_dir / "a.tmp").write_bytes(b"x" * 2048)
            win_old = Path(tmp) / "Windows.old"
            win_old.mkdir()
            (win_old / "file.bin").write_bytes(b"y" * 4096)

            prof = gui.get_portable_safe_profile()
            rep = gui.estimate_reclaimable_space(
                ["/"] if os.name != "nt" else gui.get_fixed_drives(),
                prof,
                scan_paths_override=[str(cache_dir)],
                windows_old_dir=str(win_old),
            )
            self.assertEqual(rep["cache_bytes"], 2048)
            self.assertEqual(rep["windows_old_bytes"], 4096)
            self.assertGreaterEqual(rep["total_bytes"], 6144)


class TestSelfUpdate(unittest.TestCase):
    def test_trusted_github_asset_url(self):
        self.assertTrue(gui.is_trusted_github_asset_url("https://github.com/AhBiYout-all/windows-disk-cleanup-builder/releases/download/v1.7.0/DiskCleanupAuto_v1.7.0.exe"))
        self.assertTrue(gui.is_trusted_github_asset_url("https://objects.githubusercontent.com/github-production-release-asset-2e65be/example.exe"))
        self.assertFalse(gui.is_trusted_github_asset_url("http://github.com/evil.exe"))
        self.assertFalse(gui.is_trusted_github_asset_url("https://evil.example.com/DiskCleanupAuto.exe"))
        self.assertFalse(gui.is_trusted_github_asset_url(""))

    def test_select_release_update_assets_installed_vs_portable(self):
        sample_assets = [
            {
                "name": "WindowsDiskCleanup_Setup_v1.8.0.exe",
                "browser_download_url": "https://github.com/AhBiYout-all/windows-disk-cleanup-builder/releases/download/v1.8.0/WindowsDiskCleanup_Setup_v1.8.0.exe",
                "size": 31000000,
            },
            {
                "name": "DiskCleanupAuto_v1.8.0.exe",
                "browser_download_url": "https://github.com/AhBiYout-all/windows-disk-cleanup-builder/releases/download/v1.8.0/DiskCleanupAuto_v1.8.0.exe",
                "size": 28000000,
            },
            {
                "name": "SHA256SUMS.txt",
                "browser_download_url": "https://github.com/AhBiYout-all/windows-disk-cleanup-builder/releases/download/v1.8.0/SHA256SUMS.txt",
                "size": 512,
            },
            {
                "name": "Malicious_Setup_v1.8.0.exe",
                "browser_download_url": "https://attacker.invalid/setup.exe",
                "size": 100,
            },
        ]
        inst = gui.select_release_update_assets(sample_assets, is_installed_mode=True)
        self.assertEqual(inst["kind"], "installer")
        self.assertEqual(inst["asset_name"], "WindowsDiskCleanup_Setup_v1.8.0.exe")
        self.assertTrue(inst["sha256sums_url"].endswith("SHA256SUMS.txt"))

        port = gui.select_release_update_assets(sample_assets, is_installed_mode=False)
        self.assertEqual(port["kind"], "portable")
        self.assertEqual(port["asset_name"], "DiskCleanupAuto_v1.8.0.exe")
        self.assertEqual(gui.can_self_update(port, is_frozen=True), (True, ""))
        self.assertEqual(gui.can_self_update(port, is_frozen=False), (False, "upd_reason_unfrozen"))
        self.assertEqual(gui.can_self_update(inst, is_frozen=False), (True, ""))

    def test_parse_and_verify_sha256sums(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            fp = Path(tmp) / "DiskCleanupAuto_v1.8.0.exe"
            payload = b"self-update-verified-binary"
            fp.write_bytes(payload)
            digest = hashlib.sha256(payload).hexdigest()
            sums_txt = f"\ufeff{digest.upper()} *DiskCleanupAuto_v1.8.0.exe\r\n{'0'*64}  WindowsDiskCleanup_Setup_v1.8.0.exe\r\n"
            parsed = gui.parse_sha256sums_text(sums_txt)
            self.assertEqual(parsed.get("diskcleanupauto_v1.8.0.exe"), digest)
            self.assertTrue(gui.verify_downloaded_sha256(str(fp), parsed["diskcleanupauto_v1.8.0.exe"]))
            self.assertFalse(gui.verify_downloaded_sha256(str(fp), "a" * 64))

    def test_build_self_update_batch_script(self):
        script = gui.build_self_update_batch_script(
            r"C:\Temp\Upd\DiskCleanupAuto_v1.8.0.exe",
            r"D:\Portable\DiskCleanupAuto_v1.7.0.exe",
            r"C:\Temp\Upd",
            parent_pid=4242,
        )
        self.assertIn("\r\n", script)
        self.assertIn("4242", script)
        self.assertIn('copy /Y "%SRC_EXE%" "%DST_EXE%"', script)
        self.assertIn('start "" "%DST_EXE%"', script)
        self.assertIn('del /f /q "%~f0"', script)
        with self.assertRaises(ValueError):
            gui.build_self_update_batch_script(r"C:\Temp\bad&path.exe", r"D:\ok.exe", r"C:\Temp", 100)


class TestBuilderParity(unittest.TestCase):
    def test_embedded_builder_source_matches_gui(self):
        gui_src = (ROOT_DIR / "disk_cleanup_gui.py").read_text(encoding="utf-8").strip()
        builder_src = (ROOT_DIR / "build_exe.py").read_text(encoding="utf-8")
        tree = ast.parse(builder_src)
        embedded = None
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for t in node.targets:
                    if isinstance(t, ast.Name) and t.id == "DEFAULT_GUI_SOURCE":
                        embedded = ast.literal_eval(node.value).strip()
        self.assertIsNotNone(embedded)
        self.assertEqual(embedded, gui_src)


if __name__ == "__main__":
    unittest.main()
