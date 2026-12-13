#!/usr/bin/env python3
"""Unit tests for companion/retroarch_theme_sync.py (Ozone, XMB, RGUI + atomic rollback)."""

from __future__ import annotations

import json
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
                # Body text must hit AAA (>= 7:1) on both bg and bg2
                self.assertGreaterEqual(_contrast(pal["ink"], pal["bg"]), 10.0)
                self.assertGreaterEqual(_contrast(pal["ink"], pal["bg2"]), 10.0)
                # RGUI hover text must hit AA+ (>= 5.5:1)
                self.assertGreaterEqual(_contrast(pal["rgui_hover"], pal["bg"]), 5.5)
                self.assertGreaterEqual(_contrast(pal["rgui_hover"], pal["bg2"]), 5.0)
                # Accent title & RGUI distinct header must hit AA (>= 4.5:1) and differ from hover
                self.assertGreaterEqual(_contrast(pal["accent"], pal["bg"]), 4.5)
                self.assertGreaterEqual(_contrast(pal["rgui_title"], pal["bg"]), 4.5)
                self.assertNotEqual(pal["rgui_title"], pal["rgui_hover"])

    def test_apply_legacy_ozone_xmb_rgui_dark_and_light(self) -> None:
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

            vals = ra.read_cfg_values(cfg)
            self.assertEqual(vals["menu_driver"], "ozone")
            self.assertEqual(vals["ozone_menu_color_theme"], "7")
            self.assertEqual(vals["ozone_font_scale"], "2")
            self.assertEqual(vals["ozone_font_scale_factor_footer"], "1.120000")
            self.assertEqual(vals["xmb_theme"], "9")
            self.assertEqual(vals["xmb_layout"], "2")
            self.assertEqual(vals["xmb_menu_color_theme"], "10")
            self.assertEqual(vals["menu_xmb_vertical_fade_factor"], "45")
            self.assertEqual(vals["menu_shader_pipeline"], "0")
            self.assertEqual(vals["menu_wallpaper_opacity"], "1.000000")
            self.assertEqual((vals["menu_font_color_red"], vals["menu_font_color_green"], vals["menu_font_color_blue"]), ("246", "241", "230"))
            self.assertEqual(vals["rgui_menu_color_theme"], "0")
            self.assertTrue(vals["rgui_menu_theme_preset"].endswith("neoretro_dark_rose.cfg"))
            self.assertEqual(vals["rgui_border_filler_enable"], "true")
            self.assertEqual(vals["rgui_border_filler_thickness_enable"], "false")
            self.assertEqual(vals["rgui_extended_ascii"], "true")
            self.assertEqual(vals["rgui_internal_upscale_level"], "0")
            self.assertEqual(vals["menu_rgui_shadows"], "true")
            self.assertTrue(vals["ozone_font"].endswith("IBMPlexSans-SemiBold.ttf"))
            self.assertTrue(vals["xmb_font"].endswith("IBMPlexSans-SemiBold.ttf"))
            self.assertTrue(vals["video_font_path"].endswith("IBMPlexSans-SemiBold.ttf"))
            self.assertEqual(vals["savestate_auto_save"], "true")

            # Verify #include lines stayed at the end
            lines = cfg.read_text(encoding="utf-8").splitlines()
            self.assertEqual(lines[-2], '#include "/opt/muos/device/control/retroarch.device.cfg"')
            self.assertEqual(lines[-1], '#include "/opt/muos/device/control/retroarch.resolution.cfg"')

            # Switch to Light Terracotta and switch driver to XMB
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
            self.assertEqual(vals2["xmb_shadows_enable"], "false")
            self.assertEqual(vals2["menu_rgui_shadows"], "true")
            self.assertIn("/1280x720/neoretro_light_terracotta.png", vals2["menu_wallpaper"])
            self.assertEqual((vals2["menu_font_color_red"], vals2["menu_font_color_green"], vals2["menu_font_color_blue"]), ("36", "29", "46"))

    def test_apply_omarchy_exact_and_full_restore_preserves_user_edits(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            cfg, bk, assets, ra_bin = self._make_env(td, with_omarchy=True)

            res = ra.apply_theme(
                cfg, bk, assets, mode="dark", accent="Dark_Cyan", driver="rgui",
                res_override="640x480", ra_bin_override=ra_bin,
            )
            self.assertEqual(res["ozone_tier"], "omarchy_exact")
            self.assertEqual(res["ozone_theme"], "omarchy")
            omarchy = cfg.parent / "ozone_omarchy.cfg"
            self.assertTrue(omarchy.is_file())
            om_vals = ra.read_cfg_values(omarchy)
            self.assertEqual(om_vals["ozone_background"], "0x141122")
            self.assertEqual(om_vals["ozone_accent"], "0x56D4CA")
            self.assertEqual(om_vals["ozone_text"], "0xF6F1E6")

            # Simulate user changing an unrelated gameplay setting AFTER Companion installed
            ra.update_cfg_atomic(cfg, {"video_vsync": "false", "rewind_enable": "true"})

            # Restore should revert ONLY managed theme keys + remove created ozone_omarchy.cfg
            rest = ra.restore_theme(cfg, bk)
            self.assertTrue(rest["ok"] and rest["restored"])
            self.assertFalse(omarchy.exists())
            self.assertFalse((bk / "retroarch_orig.json").exists())

            vals = ra.read_cfg_values(cfg)
            self.assertEqual(vals["menu_driver"], "ozone")
            self.assertEqual(vals["ozone_menu_color_theme"], "1")
            self.assertEqual(vals["xmb_theme"], "0")
            self.assertEqual(vals["xmb_menu_color_theme"], "4")
            self.assertEqual(vals["menu_wallpaper"], "")
            self.assertEqual(vals["rgui_menu_color_theme"], "3")
            self.assertEqual(vals["rgui_menu_theme_preset"], "")
            self.assertEqual(vals["video_message_color"], "ffff00")
            # Post-install gameplay edits survive restore!
            self.assertEqual(vals["video_vsync"], "false")
            self.assertEqual(vals["rewind_enable"], "true")

    def test_string_ozone_fallback_without_omarchy(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            str_cfg = SAMPLE_MUOS_CFG.replace('ozone_menu_color_theme = "1"', 'ozone_menu_color_theme = "dark"')
            cfg, bk, assets, ra_bin = self._make_env(td, cfg_text=str_cfg, with_omarchy=False)

            res = ra.apply_theme(
                cfg, bk, assets, mode="dark", accent="warm", driver="keep",
                res_override="640x480", ra_bin_override=ra_bin,
            )
            self.assertEqual(res["ozone_tier"], "builtin_str")
            self.assertEqual(res["ozone_theme"], "gruvbox_dark")

    def test_auto_detect_mode_and_accent(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            cfg, bk, assets, ra_bin = self._make_env(td, with_omarchy=False)
            theme_active = td / "theme_active"
            theme_active.write_text("NeoRetro Light", encoding="utf-8")
            theme_root = td / "themes"
            (theme_root / "NeoRetro Light").mkdir(parents=True)
            (theme_root / "NeoRetro Light/active.txt").write_text("Light_Jade\n", encoding="utf-8")

            res = ra.apply_theme(
                cfg, bk, assets, mode="auto", accent="auto", driver="keep",
                res_override="640x480", ra_bin_override=ra_bin,
                theme_active_path=theme_active, theme_root=theme_root,
            )
            self.assertEqual(res["mode"], "light")
            self.assertEqual(res["accent"], "cool")
            self.assertEqual(res["ozone_theme"], "9")
            vals = ra.read_cfg_values(cfg)
            self.assertTrue(vals["rgui_menu_theme_preset"].endswith("neoretro_light_jade.cfg"))

    def test_symlink_refusal_and_missing_config_graceful_skip(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            cfg, bk, assets, ra_bin = self._make_env(td, with_omarchy=False)

            # Missing config -> graceful skip
            missing = td / "nope/retroarch.cfg"
            res_skip = ra.apply_theme(missing, bk, assets, mode="dark", accent="primary", driver="keep")
            self.assertTrue(res_skip["skipped"])

            # Symlink target -> refused
            sym = td / "symlink.cfg"
            sym.symlink_to(cfg)
            with self.assertRaises(OSError):
                ra.apply_theme(sym, bk, assets, mode="dark", accent="primary", driver="keep")

    def test_restore_keeps_backups_when_config_is_missing_and_can_retry(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            cfg, bk, assets, ra_bin = self._make_env(Path(raw), with_omarchy=True)
            omarchy = cfg.parent / "ozone_omarchy.cfg"
            original_omarchy = 'ozone_background = "0x112233"\n'
            omarchy.write_text(original_omarchy, encoding="utf-8")
            ra.apply_theme(cfg, bk, assets, mode="light", accent="primary", driver="keep", ra_bin_override=ra_bin)
            snapshot = bk / "retroarch_orig.json"
            palette_backup = bk / "ozone_omarchy.cfg.orig"
            saved_snapshot = snapshot.read_bytes()
            applied_omarchy = omarchy.read_bytes()
            moved = cfg.with_suffix(".moved")
            cfg.rename(moved)

            result = ra.restore_theme(cfg, bk)

            self.assertFalse(result["ok"])
            self.assertFalse(result["restored"])
            self.assertEqual(snapshot.read_bytes(), saved_snapshot)
            self.assertEqual(palette_backup.read_text(encoding="utf-8"), original_omarchy)
            self.assertEqual(omarchy.read_bytes(), applied_omarchy)

            moved.rename(cfg)
            result = ra.restore_theme(cfg, bk)
            self.assertTrue(result["restored"])
            self.assertEqual(ra.read_cfg_values(cfg)["ozone_menu_color_theme"], "1")
            self.assertEqual(omarchy.read_text(encoding="utf-8"), original_omarchy)
            self.assertFalse(snapshot.exists())

    def test_existing_omarchy_file_is_backed_up_and_restored(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            cfg, bk, assets, ra_bin = self._make_env(td, with_omarchy=True)
            omarchy = cfg.parent / "ozone_omarchy.cfg"
            orig_text = 'ozone_background = "0x112233"\n'
            omarchy.write_text(orig_text, encoding="utf-8")

            ra.apply_theme(cfg, bk, assets, mode="light", accent="primary", driver="keep", ra_bin_override=ra_bin)
            self.assertIn("0xF4EDE0", omarchy.read_text(encoding="utf-8"))

            ra.restore_theme(cfg, bk)
            self.assertEqual(omarchy.read_text(encoding="utf-8"), orig_text)
            snap = bk / "retroarch_orig.json"
            self.assertFalse(snap.exists())

    def test_restore_reports_error_when_backup_unlink_fails(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            cfg, bk, assets, ra_bin = self._make_env(Path(raw), with_omarchy=True)
            ra.apply_theme(cfg, bk, assets, mode="dark", accent="primary", driver="keep", ra_bin_override=ra_bin)
            snapshot = bk / "retroarch_orig.json"
            orig_unlink = Path.unlink

            def _fail_backup_unlink(path_self: Path, missing_ok: bool = False) -> None:
                if path_self == snapshot:
                    raise OSError("read-only")
                orig_unlink(path_self, missing_ok=missing_ok)

            with mock.patch.object(Path, "unlink", autospec=True, side_effect=_fail_backup_unlink):
                result = ra.restore_theme(cfg, bk)

            self.assertFalse(result["ok"])
            self.assertFalse(result["restored"])
            self.assertIn("read-only", result["reason"])
            self.assertTrue(snapshot.is_file())


if __name__ == "__main__":
    unittest.main()
