#!/usr/bin/env python3
"""Unit tests for companion/retroarch_theme_sync.py (Ozone, XMB, RGUI + 3-way atomic rollback)."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "companion"))

import retroarch_theme_sync as ra  # noqa: E402

SAMPLE_MUOS_CFG = """# muOS Andromeda sample retroarch.cfg
assets_directory = "/opt/muos/share/emulator/retroarch/assets"
cheevos_username = "demo_player"
netplay_nickname = "demo_nick"
menu_driver = "ozone"
menu_dynamic_wallpaper_enable = "false"
menu_font_color_blue = "255"
menu_font_color_green = "255"
menu_font_color_red = "255"
menu_rgui_shadows = "true"
menu_shader_pipeline = "2"
menu_use_preferred_system_color_theme = "false"
menu_wallpaper = ""
menu_wallpaper_opacity = "0.300000"
menu_xmb_vertical_fade_factor = "100"
ozone_font = ""
ozone_font_scale = "0"
ozone_font_scale_factor_footer = "1.000000"
ozone_font_scale_factor_sublabel = "1.000000"
ozone_font_scale_factor_time = "1.000000"
ozone_menu_color_theme = "1"
rgui_background_filler_thickness_enable = "false"
rgui_border_filler_enable = "false"
rgui_border_filler_thickness_enable = "false"
rgui_extended_ascii = "false"
rgui_internal_upscale_level = "0"
rgui_menu_color_theme = "3"
rgui_menu_theme_preset = ""
rgui_particle_effect = "0"
savestate_auto_save = "true"
video_font_path = ""
video_message_color = "ffff00"
video_vsync = "true"
xmb_alpha_factor = "90"
xmb_font = ""
xmb_layout = "0"
xmb_menu_color_theme = "4"
xmb_shadows_enable = "false"
xmb_theme = "0"
#include "/opt/muos/device/control/retroarch.device.cfg"
#include "/opt/muos/device/control/retroarch.resolution.cfg"
"""


def _rel_lum(hex_rgb: str) -> float:
    ch = [int(hex_rgb[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in ch]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast(h1: str, h2: str) -> float:
    l1, l2 = _rel_lum(h1), _rel_lum(h2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


class TestRetroArchThemeSync(unittest.TestCase):
    def _make_env(self, td: Path, cfg_text: str = SAMPLE_MUOS_CFG, with_omarchy: bool = False):
        cfg = td / "info/config/retroarch.cfg"
        cfg.parent.mkdir(parents=True, exist_ok=True)
        cfg.write_text(cfg_text, encoding="utf-8")

        bk = td / "backup"
        assets = td / "companion"
        (assets / "fonts").mkdir(parents=True, exist_ok=True)
        (assets / "fonts/IBMPlexSans-SemiBold.ttf").write_bytes(b"TTF-STUB")
        (assets / "retroarch/rgui").mkdir(parents=True, exist_ok=True)
        for (_m, _a), pal in ra.RA_PALETTES.items():
            (assets / "retroarch/rgui" / f"{pal['slug']}.cfg").write_text(
                ra.render_rgui_preset_text(pal), encoding="utf-8"
            )
            for res in ("640x480", "1280x720"):
                xdir = assets / "retroarch/xmb" / res
                xdir.mkdir(parents=True, exist_ok=True)
                (xdir / f"{pal['slug']}.png").write_bytes(b"\x89PNG\r\n\x1a\n")

        ra_bin = td / "bin/retroarch"
        ra_bin.parent.mkdir(parents=True, exist_ok=True)
        ra_bin.write_bytes(
            b"\x7fELF...ozone_omarchy.cfg..." if with_omarchy else b"\x7fELF...ozone_theme_dracula..."
        )
        return cfg, bk, assets, ra_bin

    def test_palette_wcag_contrast_all_six_variants(self) -> None:
        for (mode, accent), pal in ra.RA_PALETTES.items():
            with self.subTest(mode=mode, accent=accent):
                self.assertGreaterEqual(_contrast(pal["ink"], pal["bg"]), 10.0)
                self.assertGreaterEqual(_contrast(pal["ink"], pal["bg2"]), 10.0)
                self.assertGreaterEqual(_contrast(pal["rgui_hover"], pal["bg"]), 5.5)
                self.assertGreaterEqual(_contrast(pal["rgui_hover"], pal["bg2"]), 5.0)
                self.assertGreaterEqual(_contrast(pal["accent"], pal["bg"]), 4.5)
                self.assertGreaterEqual(_contrast(pal["rgui_title"], pal["bg"]), 4.5)
                self.assertNotEqual(pal["rgui_title"], pal["rgui_hover"])

    def test_apply_legacy_ozone_xmb_rgui_dark_and_light_no_secret_orig_dump(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            cfg, bk, assets, ra_bin = self._make_env(td, with_omarchy=False)

            res_dark = ra.apply_theme(
                cfg, bk, assets, mode="dark", accent="primary", driver="keep",
                res_override="640x480", ra_bin_override=ra_bin,
            )
            self.assertTrue(res_dark["ok"])
            self.assertEqual(res_dark["ozone_tier"], "builtin_int")
            self.assertEqual(res_dark["ozone_theme"], "7")
            self.assertEqual(res_dark["driver"], "ozone")

            # Must NEVER dump full retroarch.cfg (user credentials/profile keys) into retroarch.cfg.orig!
            self.assertFalse((bk / "retroarch.cfg.orig").exists())
            snap_text = (bk / "retroarch_orig.json").read_text(encoding="utf-8")
            self.assertNotIn("demo_player", snap_text)
            self.assertNotIn("demo_nick", snap_text)

            vals = ra.read_cfg_values(cfg)
            self.assertEqual(vals["menu_driver"], "ozone")
            self.assertEqual(vals["ozone_menu_color_theme"], "7")
            self.assertEqual(vals["xmb_theme"], "9")
            self.assertEqual(vals["xmb_layout"], "2")
            self.assertEqual(vals["rgui_menu_color_theme"], "0")
            self.assertTrue(vals["rgui_menu_theme_preset"].endswith("neoretro_dark_rose.cfg"))
            self.assertEqual(vals["savestate_auto_save"], "true")

            lines = cfg.read_text(encoding="utf-8").split("\n")[:-1]
            self.assertEqual(lines[-2], '#include "/opt/muos/device/control/retroarch.device.cfg"')
            self.assertEqual(lines[-1], '#include "/opt/muos/device/control/retroarch.resolution.cfg"')

            res_light = ra.apply_theme(
                cfg, bk, assets, mode="light", accent="Light", driver="xmb",
                res_override="1280x720", ra_bin_override=ra_bin,
            )
            self.assertTrue(res_light["ok"])
            self.assertEqual(res_light["ozone_theme"], "9")
            vals2 = ra.read_cfg_values(cfg)
            self.assertEqual(vals2["menu_driver"], "xmb")
            self.assertEqual(vals2["xmb_theme"], "10")
            self.assertEqual(vals2["xmb_layout"], "0")

    def test_omarchy_tier_gated_behind_allow_omarchy_flag(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            cfg, bk, assets, ra_bin = self._make_env(td, with_omarchy=True)

            # Default allow_omarchy=False MUST use builtin tier and never touch ozone_omarchy.cfg
            res_default = ra.apply_theme(
                cfg, bk, assets, mode="dark", accent="Dark_Cyan", driver="keep",
                res_override="640x480", ra_bin_override=ra_bin,
            )
            self.assertEqual(res_default["ozone_tier"], "builtin_int")
            self.assertFalse((cfg.parent / "ozone_omarchy.cfg").exists())

            # Explicit allow_omarchy=True enables omarchy_exact
            res_optin = ra.apply_theme(
                cfg, bk, assets, mode="dark", accent="Dark_Cyan", driver="rgui",
                res_override="640x480", ra_bin_override=ra_bin, allow_omarchy=True,
            )
            self.assertEqual(res_optin["ozone_tier"], "omarchy_exact")
            self.assertEqual(res_optin["ozone_theme"], "omarchy")
            omarchy = cfg.parent / "ozone_omarchy.cfg"
            self.assertTrue(omarchy.is_file())
            om_vals = ra.read_cfg_values(omarchy)
            self.assertEqual(om_vals["ozone_background"], "0x141122")
            self.assertEqual(om_vals["ozone_accent"], "0x56D4CA")

            rest = ra.restore_theme(cfg, bk)
            self.assertTrue(rest["ok"] and rest["restored"])
            self.assertFalse(omarchy.exists())
            self.assertFalse((bk / "retroarch_orig.json").exists())

    def test_three_way_restore_preserves_driver_keep_and_later_user_edits(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            cfg, bk, assets, ra_bin = self._make_env(td, with_omarchy=False)

            ra.apply_theme(
                cfg, bk, assets, mode="dark", accent="primary", driver="keep",
                res_override="640x480", ra_bin_override=ra_bin,
            )
            # User switches driver to xmb, tweaks ozone_font_scale, and creates their own ozone_omarchy.cfg!
            ra.update_cfg_atomic(cfg, {"menu_driver": "xmb", "ozone_font_scale": "3", "video_vsync": "false"})
            user_omarchy = cfg.parent / "ozone_omarchy.cfg"
            user_omarchy.write_text('ozone_background = "0x102030"\n', encoding="utf-8")

            rest = ra.restore_theme(cfg, bk)
            self.assertTrue(rest["ok"] and rest["restored"])
            self.assertIn("ozone_font_scale", rest["preserved_keys"])

            vals = ra.read_cfg_values(cfg)
            # menu_driver was never modified by Companion -> user's xmb survives!
            self.assertEqual(vals["menu_driver"], "xmb")
            # ozone_font_scale was manually changed by user after apply -> survives!
            self.assertEqual(vals["ozone_font_scale"], "3")
            # Unrelated edit survives!
            self.assertEqual(vals["video_vsync"], "false")
            # Unmodified Companion keys revert to original values!
            self.assertEqual(vals["ozone_menu_color_theme"], "1")
            self.assertEqual(vals["rgui_menu_color_theme"], "3")
            # User-created ozone_omarchy.cfg was NOT touched or deleted!
            self.assertTrue(user_omarchy.is_file())
            self.assertEqual(user_omarchy.read_text(encoding="utf-8"), 'ozone_background = "0x102030"\n')

    def test_corrupt_snapshot_and_orphaned_legacy_orig_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            cfg, bk, assets, ra_bin = self._make_env(td, with_omarchy=False)
            bk.mkdir(parents=True)

            # Corrupt JSON
            (bk / "retroarch_orig.json").write_text("{not valid json", encoding="utf-8")
            res = ra.apply_theme(cfg, bk, assets, mode="dark", accent="primary", driver="keep", ra_bin_override=ra_bin)
            self.assertFalse(res["ok"])
            self.assertTrue(res.get("corrupt_backup"))
            # Original cfg untouched and corrupt snapshot preserved
            self.assertEqual(ra.read_cfg_values(cfg)["ozone_menu_color_theme"], "1")
            self.assertEqual((bk / "retroarch_orig.json").read_text(encoding="utf-8"), "{not valid json")

            # Empty keys object
            (bk / "retroarch_orig.json").write_text('{"version": 1, "keys": {}}', encoding="utf-8")
            res2 = ra.apply_theme(cfg, bk, assets, mode="dark", accent="primary", driver="keep", ra_bin_override=ra_bin)
            self.assertFalse(res2["ok"])
            self.assertTrue(res2.get("corrupt_backup"))

            # Orphaned legacy retroarch.cfg.orig without JSON
            (bk / "retroarch_orig.json").unlink()
            (bk / "retroarch.cfg.orig").write_text("legacy", encoding="utf-8")
            res3 = ra.apply_theme(cfg, bk, assets, mode="dark", accent="primary", driver="keep", ra_bin_override=ra_bin)
            self.assertFalse(res3["ok"])
            self.assertTrue(res3.get("corrupt_backup"))

    def test_exact_theme_matching_ignores_moonlight_and_twilight(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            cfg, bk, assets, ra_bin = self._make_env(td, with_omarchy=False)
            theme_active = td / "theme_active"

            for foreign in ("Moonlight", "Twilight", "Daylight", "MustardOS"):
                theme_active.write_text(foreign, encoding="utf-8")
                self.assertIsNone(ra.detect_mode(theme_active))
                res = ra.apply_theme(
                    cfg, bk, assets, mode="auto", accent="auto", driver="keep",
                    ra_bin_override=ra_bin, theme_active_path=theme_active,
                )
                self.assertTrue(res.get("skipped"))
                self.assertFalse(res["ok"])
                self.assertFalse((bk / "retroarch_orig.json").exists())

            theme_active.write_text("NeoRetro Light", encoding="utf-8")
            self.assertEqual(ra.detect_mode(theme_active), "light")
            theme_active.write_text("NeoRetro Dark", encoding="utf-8")
            self.assertEqual(ra.detect_mode(theme_active), "dark")

    def test_byte_safe_editing_preserves_non_utf8_control_chars_comments_and_last_wins(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            raw_cfg = (
                b'custom_path = "/roms/\xff\xfe/game.sfc" # raw bytes\n'
                b'weird_val = "a\x0bb\x0cc"\n'
                b'menu_driver = "ozone" # first occurrence\n'
                b'menu_driver = "xmb" # last wins\n'
                b'ozone_menu_color_theme = "1" # inline comment\n'
                b'#include "/opt/muos/device/control/retroarch.device.cfg"\n'
            )
            cfg = td / "retroarch.cfg"
            cfg.write_bytes(raw_cfg)

            vals = ra.read_cfg_values(cfg)
            self.assertEqual(vals["menu_driver"], "xmb")
            self.assertEqual(vals["ozone_menu_color_theme"], "1")

            ra.update_cfg_atomic(cfg, {"menu_driver": "rgui", "ozone_menu_color_theme": "7"})
            out_bytes = cfg.read_bytes()
            # Raw invalid UTF-8 bytes and \x0b / \x0c preserved byte-for-byte!
            self.assertIn(b'custom_path = "/roms/\xff\xfe/game.sfc" # raw bytes\n', out_bytes)
            self.assertIn(b'weird_val = "a\x0bb\x0cc"\n', out_bytes)
            # First duplicate stayed intact, last occurrence updated -> last-wins reads "rgui"
            self.assertIn(b'menu_driver = "ozone" # first occurrence\n', out_bytes)
            self.assertIn(b'menu_driver = "rgui"\n', out_bytes)
            self.assertEqual(ra.read_cfg_values(cfg)["menu_driver"], "rgui")
            self.assertTrue(out_bytes.endswith(b'#include "/opt/muos/device/control/retroarch.device.cfg"\n'))

    def test_running_retroarch_guard_blocks_apply_and_restore(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            cfg, bk, assets, ra_bin = self._make_env(td, with_omarchy=False)
            fake_proc = td / "proc"
            (fake_proc / "1234").mkdir(parents=True)
            (fake_proc / "1234/comm").write_text("retroarch\n", encoding="utf-8")

            self.assertTrue(ra.is_retroarch_running(fake_proc))
            with mock.patch.object(ra, "PROC_ROOT", fake_proc), mock.patch.object(
                ra, "is_retroarch_running", side_effect=lambda: ra.is_retroarch_running.__wrapped__(fake_proc)
                if hasattr(ra.is_retroarch_running, "__wrapped__") else True
            ):
                rc = ra.main([
                    "--apply", "--mode", "dark", "--accent", "primary",
                    "--config", str(cfg), "--backup-dir", str(bk),
                    "--assets-root", str(assets), "--retroarch-bin", str(ra_bin),
                ])
                self.assertEqual(rc, ra.EXIT_RUNNING)
                self.assertFalse((bk / "retroarch_orig.json").exists())

                # --ignore-running bypasses guard cleanly
                rc2 = ra.main([
                    "--apply", "--mode", "dark", "--accent", "primary", "--ignore-running",
                    "--config", str(cfg), "--backup-dir", str(bk),
                    "--assets-root", str(assets), "--retroarch-bin", str(ra_bin),
                ])
                self.assertEqual(rc2, 0)

                # Restore also blocked while running unless --ignore-running
                rc3 = ra.main([
                    "--restore", "--config", str(cfg), "--backup-dir", str(bk),
                ])
                self.assertEqual(rc3, ra.EXIT_RUNNING)

    def test_missing_config_on_restore_succeeds_without_deadlock(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            cfg, bk, assets, ra_bin = self._make_env(Path(raw), with_omarchy=False)
            ra.apply_theme(cfg, bk, assets, mode="light", accent="primary", driver="keep", ra_bin_override=ra_bin)
            moved = cfg.with_suffix(".moved")
            cfg.rename(moved)

            result = ra.restore_theme(cfg, bk)
            self.assertTrue(result["ok"])
            self.assertFalse(result["restored"])
            self.assertIn("absent", result["reason"].lower())
            # Snapshot is kept in case config returns
            self.assertTrue((bk / "retroarch_orig.json").is_file())

            moved.rename(cfg)
            result2 = ra.restore_theme(cfg, bk)
            self.assertTrue(result2["ok"] and result2["restored"])
            self.assertEqual(ra.read_cfg_values(cfg)["ozone_menu_color_theme"], "1")
            self.assertFalse((bk / "retroarch_orig.json").exists())

    def test_cleanup_failure_returns_restored_true_with_warning_and_cleans_legacy_orig(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            cfg, bk, assets, ra_bin = self._make_env(Path(raw), with_omarchy=True)
            ra.apply_theme(
                cfg, bk, assets, mode="dark", accent="primary", driver="keep",
                ra_bin_override=ra_bin, allow_omarchy=True,
            )
            # Simulate legacy retroarch.cfg.orig left over from older version
            legacy = bk / "retroarch.cfg.orig"
            legacy.write_text("legacy-secret", encoding="utf-8")

            snapshot = bk / "retroarch_orig.json"
            orig_unlink = Path.unlink

            def _fail_snapshot_unlink(path_self: Path, missing_ok: bool = False) -> None:
                if path_self == snapshot:
                    raise OSError("read-only")
                orig_unlink(path_self, missing_ok=missing_ok)

            with mock.patch.object(Path, "unlink", autospec=True, side_effect=_fail_snapshot_unlink):
                result = ra.restore_theme(cfg, bk)

            self.assertTrue(result["ok"])
            self.assertTrue(result["restored"])
            self.assertIn("read-only", result.get("cleanup_warning", ""))
            # Legacy secret copy was still cleaned up!
            self.assertFalse(legacy.exists())

    def test_binary_probe_cache_avoids_rescan_until_binary_changes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            _cfg, bk, _assets, ra_bin = self._make_env(td, with_omarchy=True)
            bk.mkdir(parents=True)

            with mock.patch.object(ra, "_scan_binary_for_omarchy", wraps=ra._scan_binary_for_omarchy) as spy:
                self.assertTrue(ra.supports_ozone_omarchy(ra_bin, cache_dir=bk))
                self.assertEqual(spy.call_count, 1)
                # Second call hits ra_probe_cache.json -> zero re-scans!
                self.assertTrue(ra.supports_ozone_omarchy(ra_bin, cache_dir=bk))
                self.assertEqual(spy.call_count, 1)

                # Modifying binary invalidates cache
                ra_bin.write_bytes(b"\x7fELF...no-omarchy-here")
                st = ra_bin.stat()
                os.utime(ra_bin, ns=(st.st_atime_ns, st.st_mtime_ns + 5_000_000_000))
                self.assertFalse(ra.supports_ozone_omarchy(ra_bin, cache_dir=bk))
                self.assertEqual(spy.call_count, 2)

    def test_symlink_refusal_and_missing_config_graceful_skip(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            cfg, bk, assets, _ra_bin = self._make_env(td, with_omarchy=False)

            missing = td / "nope/retroarch.cfg"
            res_skip = ra.apply_theme(missing, bk, assets, mode="dark", accent="primary", driver="keep")
            self.assertTrue(res_skip["skipped"])

            sym = td / "symlink.cfg"
            sym.symlink_to(cfg)
            with self.assertRaises(OSError):
                ra.apply_theme(sym, bk, assets, mode="dark", accent="primary", driver="keep")


if __name__ == "__main__":
    unittest.main()
