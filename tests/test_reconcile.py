#!/usr/bin/env python3
"""Unit tests for companion/nrv_reconcile.py declarative profile & reconcile engine."""

from __future__ import annotations

import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "companion"))

import nrv_reconcile as rec  # noqa: E402
import nrv_state  # noqa: E402


def _make_png(w: int, h: int, rgba: bool = False, tag: str | None = None, alpha: int = 0) -> bytes:
    def chunk(ctype: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)

    ctype_b = 6 if rgba else 2
    ihdr = struct.pack(">IIBBBBB", w, h, 8, ctype_b, 0, 0, 0)
    out = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
    if tag is not None:
        out += chunk(b"tEXt", b"NRV_Card\x00" + tag.encode("utf-8"))
    px = bytes((0, 0, 0, alpha)) if rgba else b"\x00\x00\x00"
    raw = b"\x00" + px * w
    out += chunk(b"IDAT", zlib.compress(raw * h))
    out += chunk(b"IEND", b"")
    return out


class ReconcileEngineTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.comp = self.root / "comp"
        self.comp.mkdir()
        self.bk = self.root / "bk"
        self.visual = self.root / "visual"
        self.visual.mkdir()
        self.adv = self.root / "adv"
        self.adv.mkdir()
        (self.adv / "boxartpaddiv").write_text("3", encoding="utf-8")
        self.themes = self.root / "themes"
        (self.themes / "NeoRetro Dark").mkdir(parents=True)
        (self.themes / "NeoRetro Light").mkdir(parents=True)
        self.cat = self.root / "catalogue"
        (self.cat / "Folder" / "box").mkdir(parents=True)
        (self.cat / "GBA" / "box").mkdir(parents=True)
        self.active = self.root / "active"
        self.active.write_text("NeoRetro Dark\n", encoding="utf-8")
        self.user_init = self.root / "user_init"
        self.user_init.write_text("0", encoding="utf-8")
        self.version = self.root / "version"
        self.version.write_text("2606.0_ANDROMEDA\n", encoding="utf-8")
        self.safe_quit = self.root / "safe_quit"

        for k, v in (("boxart", "1"), ("boxartalign", "6"), ("boxartscale", "0"), ("boxartpadding", "15")):
            (self.visual / k).write_text(v, encoding="utf-8")

        self.patches = [
            mock.patch.object(rec, "COMP_DIR", self.comp),
            mock.patch.object(rec, "CFG_FILE", self.comp / "config.env"),
            mock.patch.object(rec, "CFG_DEFAULT_FILE", self.comp / "config.env.default"),
            mock.patch.object(rec, "BK_DIR", self.bk),
            mock.patch.object(rec, "CAT_ROOT", self.cat),
            mock.patch.object(rec, "THEME_ROOT", self.themes),
            mock.patch.object(rec, "VISUAL_DIR", self.visual),
            mock.patch.object(rec, "ADV_DIR", self.adv),
            mock.patch.object(rec, "USER_INIT_FILE", self.user_init),
            mock.patch.object(rec, "THEME_ACTIVE_FILE", self.active),
            mock.patch.object(rec, "MUOS_VERSION_FILE", self.version),
            mock.patch.object(rec, "SAFE_QUIT_FILE", self.safe_quit),
            mock.patch.object(rec, "APP_BASES", ()),
            mock.patch.object(rec, "INIT_DIR", self.root / "init"),
        ]
        for p in self.patches:
            p.start()
            self.addCleanup(p.stop)

    def test_observer_keeps_shared_autostart_on_preset_change(self) -> None:
        rec.INIT_DIR.mkdir()
        observer = rec.INIT_DIR / "muos-observer-push.sh"
        self.assertIsNone(rec._sync_user_init(True))
        observer.write_text("#!/bin/sh\nexit 1\n")
        self.assertIsNone(rec._sync_user_init(False))
        self.assertEqual(self.user_init.read_text(), "1")
        self.user_init.write_text("0")
        self.assertIsNone(rec._sync_user_init(False))
        self.assertEqual(self.user_init.read_text(), "0")
        self.user_init.write_text("1")
        observer.unlink()
        observer.symlink_to(self.user_init)
        self.assertIsNone(rec._sync_user_init(False))
        self.assertEqual(self.user_init.read_text(), "0")
        observer.unlink()
        observer.touch()
        self.user_init.write_text("1")
        self.assertIsNone(rec._sync_user_init(False))
        self.assertEqual(self.user_init.read_text(), "0")
        observer.write_text("#!/bin/sh\nexit 1\n")
        (self.bk / "user_init.orig").write_text("1")
        self.user_init.write_text("0")
        self.assertIsNone(rec._sync_user_init(False))
        self.assertEqual(self.user_init.read_text(), "1")
        (self.bk / "user_init.orig").write_text("0")
        observer.unlink()
        self.user_init.write_text("1")
        self.assertIsNone(rec._sync_user_init(False))
        self.assertEqual(self.user_init.read_text(), "0")

    def test_merge_write_env_preserves_comments_and_unknown_keys(self) -> None:
        cfg = self.comp / "config.env"
        cfg.write_text('# user comment\nCUSTOM_FLAG="keep-me"\nEXPLORE_MODE="list"\n\nSTEALTH_BRI=22\n', encoding="utf-8")
        rec.merge_write_env(cfg, {"EXPLORE_MODE": "hybrid", "PRESET": "screenshots"})
        raw = cfg.read_text(encoding="utf-8")
        self.assertIn("# user comment", raw)
        self.assertIn('CUSTOM_FLAG="keep-me"', raw)
        self.assertIn("STEALTH_BRI=22", raw)
        parsed = rec.parse_env(cfg)
        self.assertEqual(parsed["EXPLORE_MODE"], "hybrid")
        self.assertEqual(parsed["PRESET"], "screenshots")
        self.assertEqual(parsed["CUSTOM_FLAG"], "keep-me")

    def test_non_neoretro_theme_blocks_all_presets_including_gentle(self) -> None:
        self.active.write_text("DefaultStock\n", encoding="utf-8")
        for preset in ("screenshots", "gentle"):
            with self.subTest(preset=preset):
                plan = rec.build_plan(preset=preset)
                self.assertEqual(plan["blocked_reason"], "non_neoretro_theme")
                res = rec.apply_plan(preset=preset)
                self.assertFalse(res["ok"])
                self.assertEqual(res["error"], "non_neoretro_theme")
        self.assertEqual((self.visual / "boxart").read_text(encoding="utf-8"), "1")
        self.assertEqual(self.user_init.read_text(encoding="utf-8"), "0")

    def test_gentle_does_not_touch_visual_or_user_init_and_preserves_explore_mode(self) -> None:
        rec.merge_write_env(self.comp / "config.env", {"PRESET": "gentle", "EXPLORE_MODE": "list"})
        res = rec.apply_plan(preset="gentle")
        self.assertTrue(res["ok"])
        self.assertEqual((self.visual / "boxart").read_text(encoding="utf-8"), "1")
        self.assertEqual((self.visual / "boxartscale").read_text(encoding="utf-8"), "0")
        self.assertEqual(self.user_init.read_text(encoding="utf-8"), "0")
        self.assertEqual(rec.parse_env(self.comp / "config.env")["EXPLORE_MODE"], "list")

    def test_supernova_layout_preserves_config_and_skips_conflicting_preset_step(self) -> None:
        self.version.write_text("2612_SUPERNOVA")
        layout = self.root / "info/layout/global.json"
        layout.parent.mkdir(parents=True)
        layout.write_text('{"explore":{"style":3}}')
        cfg = self.comp / "config.env"
        cfg.write_text("EXPLORE_MODE=list\n")
        (self.comp / "carousel_grid_builder.py").touch()
        runner = mock.Mock()
        with mock.patch.object(rec, "STORAGE", self.root):
            result = rec.apply_plan(only="explore", overrides={"EXPLORE_MODE": "carousel"}, runner=runner)
            self.assertEqual(result["error"], "explore_layout_override")
            self.assertEqual(cfg.read_text(), "EXPLORE_MODE=list\n")
            result = rec.apply_plan(preset="screenshots", runner=runner)
            self.assertTrue(result["ok"])
            self.assertIn("Theme Default", " ".join(result["warnings"]))
            self.assertEqual(rec.parse_env(cfg)["EXPLORE_MODE"], "list")
            runner.assert_not_called()
            self.assertEqual(layout.read_text(), '{"explore":{"style":3}}')

    def test_only_scope_preserves_gentle_preset_and_skips_global_writes(self) -> None:
        rec.merge_write_env(self.comp / "config.env", {"PRESET": "gentle", "EXPLORE_MODE": "list", "ENABLE_RA_THEME": 0})
        res = rec.apply_plan(preset=None, overrides={"EXPLORE_MODE": "carousel"}, only="explore")
        self.assertTrue(res["ok"])
        cfg = rec.parse_env(self.comp / "config.env")
        self.assertEqual(cfg["PRESET"], "gentle")
        self.assertEqual(cfg["EXPLORE_MODE"], "carousel")
        self.assertEqual((self.visual / "boxart").read_text(encoding="utf-8"), "1")
        self.assertEqual(self.user_init.read_text(encoding="utf-8"), "0")

    def test_retire_theme_folder_aliases_skips_active_and_requires_folder_art(self) -> None:
        alias_p = self.themes / "NeoRetro Dark" / "catalogue/Folder/box/640x480/gba.png"
        alias_p.parent.mkdir(parents=True)
        alias_p.write_bytes(_make_png(300, 372, rgba=True, tag="v3;stage=8,47,282,202"))
        act_dir = self.themes / "active"
        (act_dir / "catalogue/Folder/box/640x480").mkdir(parents=True)
        (act_dir / "name.txt").write_text("NeoRetro Dark\n", encoding="utf-8")
        act_alias = act_dir / "catalogue/Folder/box/640x480/nes.png"
        act_alias.write_bytes(_make_png(300, 372, rgba=True, tag="v3;stage=8,47,282,202"))

        # ENABLE_FOLDERS=0 with empty Folder/box must NOT retire standalone aliases (N2)
        rec.merge_write_env(self.comp / "config.env", {"PRESET": "custom", "ENABLE_FOLDERS": 0, "ENABLE_PERSONALIZE": 0})
        rec.apply_plan(preset="custom")
        self.assertTrue(alias_p.exists())
        self.assertTrue(act_alias.exists())

        # Direct retire retires named NeoRetro themes and SKIPS system dir theme/active (N3)
        retired = nrv_state.retire_theme_folder_aliases(self.themes, self.bk)
        self.assertEqual(retired, 1)
        self.assertFalse(alias_p.exists())
        self.assertTrue(act_alias.exists())
        self.assertTrue((self.bk / "themes/NeoRetro Dark/catalogue/Folder/box/640x480/gba.png").is_file())
        self.assertFalse((self.bk / "themes/active").exists())

    def test_shared_classifier_avoids_false_legacy_and_double_framing_scrappy(self) -> None:
        # Untagged 640x480 RGBA without backup -> raw (NOT legacy!)
        raw_mix = self.cat / "GBA" / "box" / "skraper_mix.png"
        raw_mix.write_bytes(_make_png(640, 480, rgba=True, alpha=255))
        self.assertEqual(nrv_state.classify_png_card(raw_mix), "raw")

        # Untagged (300, 372) transparent corners (Scrappy template output) -> v3!
        scrappy_card = self.cat / "GBA" / "box" / "scrappy_v3.png"
        scrappy_card.write_bytes(_make_png(300, 372, rgba=True, alpha=0))
        self.assertEqual(nrv_state.classify_png_card(scrappy_card), "v3")

        # Tagged v2 without raw backup -> legacy_unbacked (informational, NOT fixable!)
        unbacked = self.cat / "GBA" / "box" / "old_no_bk.png"
        unbacked.write_bytes(_make_png(640, 480, rgba=True, tag="v2;stage=332,91,287,262"))
        self.assertEqual(nrv_state.classify_png_card(unbacked, backup_path=self.bk / "game-box/GBA/old_no_bk.png"), "legacy_unbacked")

        counts = rec.scan_catalogue_counts(self.cat, self.bk, use_cache=False)
        self.assertEqual(counts["unframed_covers"], 1)
        self.assertEqual(counts["legacy_framed_covers"], 0)
        self.assertEqual(counts["legacy_unbacked_covers"], 1)

    def test_v121_upgrade_detection_and_folder_collection_legacy_scan(self) -> None:
        (self.comp / "config.env").write_text("ENABLE_DAYNIGHT=1\n", encoding="utf-8")
        (self.cat / "Folder" / "box" / "GBA.png").write_bytes(_make_png(640, 480, rgba=True, tag="v1;stage=332,91,287,262"))
        (self.cat / "Collection" / "box").mkdir(parents=True)
        (self.cat / "Collection" / "box" / "Favs.png").write_bytes(_make_png(640, 480, rgba=True, tag="v2;stage=332,91,287,262"))
        h = rec.check_health()
        self.assertTrue(h["needs_v13_upgrade"])
        self.assertEqual(h["legacy_folder_cards"], 1)
        self.assertEqual(h["legacy_collection_cards"], 1)
        codes = {i["code"] for i in h["issues"]}
        self.assertIn("legacy_folder_cards", codes)
        self.assertIn("legacy_collection_cards", codes)

    def test_set_rejects_shell_injection_values(self) -> None:
        for bad in (
            "DARK_ALT=$(id)",
            "DARK_ALT=`id`",
            "DARK_ALT=a'b",
            'DARK_ALT=a"b',
            "DARK_ALT=a;b",
            "ENABLE_X=1 reboot",
        ):
            with self.subTest(bad=bad):
                self.assertEqual(rec.main(["--plan", "--set", bad]), 2)

    def test_scan_cache_invalidates_on_inplace_overwrite_and_matches_framer(self) -> None:
        import bulk_game_framer as bgf

        self.bk.mkdir(parents=True, exist_ok=True)
        cov = self.cat / "GBA" / "box" / "g1.png"
        cov.write_bytes(_make_png(240, 240))
        c1 = rec.scan_catalogue_counts(self.cat, self.bk, use_cache=True)
        self.assertEqual(c1["unframed_covers"], 1)
        self.assertEqual(c1["legacy_framed_covers"], 0)

        # Overwrite file in place with framed v2 card + raw backup (different size -> cache invalidates!)
        cov.write_bytes(_make_png(640, 480, rgba=True, tag="v2;stage=332,91,287,262"))
        bk_p = self.bk / "game-box" / "GBA" / "g1.png"
        bk_p.parent.mkdir(parents=True, exist_ok=True)
        bk_p.write_bytes(_make_png(240, 240))

        c2 = rec.scan_catalogue_counts(self.cat, self.bk, use_cache=True)
        self.assertEqual(c2["legacy_framed_covers"], 1)
        self.assertEqual(c2["unframed_covers"], 0)

        with mock.patch.object(bgf, "CAT_ROOT", self.cat), mock.patch.object(bgf, "BACKUP_ROOT", self.bk / "game-box"):
            listed = sum(cnt for _s, cnt in bgf.list_legacy_systems_to_migrate())
        self.assertEqual(listed, c2["legacy_framed_covers"])

        # Already-framed backup must NOT be counted as legacy_migratable
        bk_p.write_bytes(_make_png(300, 372, rgba=True, tag="v3;stage=8,47,282,202"))
        c3 = rec.scan_catalogue_counts(self.cat, self.bk, use_cache=True)
        self.assertEqual(c3["legacy_framed_covers"], 0)
        self.assertEqual(c3["legacy_unbacked_covers"], 1)

    def test_png_corners_transparent_handles_all_row0_filters_and_real_shell(self) -> None:
        def make_filtered_rgba(w: int, h: int, filt: int, alpha: int) -> bytes:
            def chunk(ctype: bytes, data: bytes) -> bytes:
                return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)

            ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
            unf = bytes((0, 0, 0, alpha)) * w
            bpp = 4
            enc = bytearray(len(unf))
            for i in range(len(unf)):
                left = unf[i - bpp] if i >= bpp else 0
                if filt in (0, 2):
                    enc[i] = unf[i]
                elif filt in (1, 4):
                    enc[i] = (unf[i] - left) & 0xFF
                else:
                    enc[i] = (unf[i] - (left >> 1)) & 0xFF
            row = bytes((filt,)) + bytes(enc)
            return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(row * h)) + chunk(b"IEND", b"")

        for filt in (0, 1, 2, 3, 4):
            with self.subTest(filt=filt):
                p_tr = self.root / f"tr_{filt}.png"
                p_op = self.root / f"op_{filt}.png"
                p_tr.write_bytes(make_filtered_rgba(300, 372, filt, alpha=0))
                p_op.write_bytes(make_filtered_rgba(300, 372, filt, alpha=255))
                self.assertTrue(nrv_state.png_corners_transparent(p_tr))
                self.assertFalse(nrv_state.png_corners_transparent(p_op))

        real_shell = REPO_ROOT / "build/collection-templates/640x480/shell_dark.png"
        if real_shell.is_file():
            self.assertTrue(nrv_state.png_corners_transparent(real_shell))

    def test_screenshots_applies_safe_right_pane_geometry_and_hybrid_mode(self) -> None:
        (self.cat / "GBA" / "box" / "game.png").write_bytes(_make_png(240, 240))
        res = rec.apply_plan(preset="screenshots")
        self.assertTrue(res["ok"])
        self.assertEqual(res["explore_mode"], "hybrid")
        self.assertEqual(res["unframed_covers"], 1)
        self.assertTrue(res["frontend_reload_needed"])
        self.assertEqual((self.visual / "boxart").read_text(encoding="utf-8"), "0")
        self.assertEqual((self.visual / "boxartalign").read_text(encoding="utf-8"), "8")
        self.assertEqual((self.visual / "boxartscale").read_text(encoding="utf-8"), "47")
        self.assertEqual((self.visual / "boxartpadding").read_text(encoding="utf-8"), "12")
        self.assertEqual(self.user_init.read_text(encoding="utf-8"), "1")

    def test_supernova_folder_options_apply_once_and_restore(self) -> None:
        self.version.write_text("2612_SUPERNOVA")
        empty, count = self.visual / "folderempty", self.visual / "folderitemcount"
        empty.write_text("1")
        count.write_text("0")
        self.assertTrue(rec.apply_plan(preset="screenshots")["ok"])
        self.assertEqual((empty.read_text(), count.read_text()), ("0", "1"))
        self.assertEqual(nrv_state.get_visual_override(self.bk, "folderempty"), {"orig": 1, "applied": 0})

        count.write_text("0")
        rec.apply_plan(preset="screenshots")
        self.assertEqual(count.read_text(), "0")
        result = rec.boxart_geometry.restore(self.visual, self.bk)
        self.assertEqual(result["preserved"]["folderitemcount"], 0)
        self.assertEqual((empty.read_text(), count.read_text()), ("1", "0"))

    def test_supernova_folder_options_require_explicit_preset_and_supported_keys(self) -> None:
        empty, count = self.visual / "folderempty", self.visual / "folderitemcount"
        empty.write_text("1")
        for firmware in ("2601", "2606", "unknown"):
            self.version.write_text(firmware)
            rec.apply_plan(preset="screenshots")
            self.assertEqual(empty.read_text(), "1")
        self.version.write_text("2612_SUPERNOVA")
        rec.apply_plan(only="explore")
        rec.apply_plan()
        rec.apply_plan(preset="gentle")
        self.assertEqual(empty.read_text(), "1")
        self.assertIsNone(nrv_state.get_visual_override(self.bk, "folderempty"))
        empty.unlink()
        empty.symlink_to(self.user_init)
        rec.apply_plan(preset="screenshots")
        self.assertTrue(empty.is_symlink())
        self.assertIsNone(nrv_state.get_visual_override(self.bk, "folderempty"))
        self.assertFalse(count.exists())

    def test_supernova_folder_options_require_a_backup_before_writing(self) -> None:
        self.version.write_text("2612_SUPERNOVA")
        empty = self.visual / "folderempty"
        empty.write_text("1")
        with mock.patch.object(nrv_state, "record_visual_override", side_effect=OSError("read-only")), \
                mock.patch.object(nrv_state, "clear_visual_override") as cleanup:
            self.assertTrue(rec._apply_explore_folder_options())
            cleanup.assert_not_called()
        self.assertEqual(empty.read_text(), "1")
        (self.bk / "folderempty.orig").symlink_to(self.root / "missing")
        rec._apply_explore_folder_options()
        self.assertEqual(empty.read_text(), "1")

    def test_supernova_folder_options_can_retry_after_write_failure(self) -> None:
        self.version.write_text("2612_SUPERNOVA")
        count = self.visual / "folderitemcount"
        count.write_text("0")
        with mock.patch.object(nrv_state, "write_folder_option", side_effect=OSError("read-only")):
            self.assertTrue(rec._apply_explore_folder_options())
        self.assertEqual(nrv_state.get_visual_override(self.bk, "folderitemcount"),
                         {"orig": 0, "applied": 1, "pending": True})
        self.assertEqual(count.read_text(), "0")
        self.assertFalse(rec._apply_explore_folder_options())
        self.assertEqual(count.read_text(), "1")
        self.assertEqual(nrv_state.get_visual_override(self.bk, "folderitemcount"), {"orig": 0, "applied": 1})

    def test_supernova_folder_options_finish_interrupted_write_without_reapplying(self) -> None:
        self.version.write_text("2612_SUPERNOVA")
        count = self.visual / "folderitemcount"
        count.write_text("1")
        nrv_state.record_visual_override(self.bk, "folderitemcount", 0, 1, pending=True)
        with mock.patch.object(nrv_state, "write_folder_option") as write:
            self.assertFalse(rec._apply_explore_folder_options())
            write.assert_not_called()
        self.assertEqual(nrv_state.get_visual_override(self.bk, "folderitemcount"), {"orig": 0, "applied": 1})

    def test_supernova_folder_options_uninstall_preserves_missing_and_invalid_keys(self) -> None:
        self.version.write_text("2612_SUPERNOVA")
        empty, count = self.visual / "folderempty", self.visual / "folderitemcount"
        empty.write_text("1")
        count.write_text("0")
        rec._apply_explore_folder_options()
        empty.unlink()
        count.write_text("custom")
        result = rec.boxart_geometry.restore(self.visual, self.bk)
        self.assertTrue(result["ok"])
        self.assertEqual(result["preserved"], {"folderempty": "missing", "folderitemcount": "invalid"})
        self.assertFalse(empty.exists())
        self.assertEqual(count.read_text(), "custom")

    def test_jacaranda_2601_minimal_boxart_and_clean_uninstall_restore(self) -> None:
        bg = rec.boxart_geometry

        # Simulate real 2601.1 Funky Jacaranda visual dir (lacks 2606+ boxartscale/boxartpadding)
        (self.visual / "boxartscale").unlink()
        (self.visual / "boxartpadding").unlink()
        (self.comp / "config.env").write_text("PRESET=custom\nENABLE_VISUAL=1\n", encoding="utf-8")
        self.version.write_text("2601.1_FUNKY_JACARANDA\n", encoding="utf-8")
        res = rec.apply_plan(preset="custom")
        health = rec.check_health()
        boxart_issue_codes = {i["code"] for i in health["issues"]}
        self.assertNotIn("legacy_fullscreen_boxart", boxart_issue_codes)
        self.assertNotIn("boxart_geometry_drift", boxart_issue_codes)
        self.assertNotIn("gentle_boxart_scale_warning", boxart_issue_codes)
        self.assertTrue(res["ok"])
        self.assertEqual((self.visual / "boxart").read_text(encoding="utf-8"), "0")
        self.assertEqual((self.visual / "boxartalign").read_text(encoding="utf-8"), "8")
        # 2606-only visual keys must never be created on 2601.x
        for key in ("boxartscale", "boxartpadding", "boxarttransition", "savescreenshot"):
            self.assertFalse((self.visual / key).exists(), key)

        # Uninstall: 3-way restore puts the original stock values back
        rest = bg.restore(self.visual, self.bk)
        self.assertTrue(rest["ok"])
        self.assertEqual((self.visual / "boxart").read_text(encoding="utf-8"), "1")
        self.assertEqual((self.visual / "boxartalign").read_text(encoding="utf-8"), "6")

    def test_check_and_repair_detects_legacy_v121_fullscreen_and_v2_cards(self) -> None:
        (self.visual / "boxart").write_text("2", encoding="utf-8")
        (self.visual / "boxartscale").write_text("100", encoding="utf-8")
        (self.visual / "boxartpadding").write_text("0", encoding="utf-8")
        (self.cat / "GBA" / "box" / "legacy.png").write_bytes(_make_png(640, 480, rgba=True, tag="v2;stage=332,91,287,262"))
        bk_cov = self.bk / "game-box" / "GBA" / "legacy.png"
        bk_cov.parent.mkdir(parents=True)
        bk_cov.write_bytes(_make_png(240, 240))

        health = rec.check_health()
        codes = {i["code"] for i in health["issues"]}
        self.assertIn("legacy_fullscreen_boxart", codes)
        self.assertIn("legacy_v1_v2_covers", codes)
        self.assertFalse(health["ok"])

        rep = rec.repair_health()
        self.assertTrue(rep["ok"])
        self.assertEqual((self.visual / "boxart").read_text(encoding="utf-8"), "0")
        self.assertEqual((self.visual / "boxartscale").read_text(encoding="utf-8"), "47")
        self.assertEqual((self.visual / "boxartpadding").read_text(encoding="utf-8"), "12")

    def test_reload_frontend_version_gate_and_symlink_safety(self) -> None:
        self.assertTrue(rec.should_reload_frontend(self.version))
        self.assertTrue(rec.mark_frontend_reload(self.version, self.safe_quit))
        self.assertEqual(self.safe_quit.read_text(encoding="utf-8"), "0")

        self.safe_quit.unlink()
        self.version.write_text("2612_SUPERNOVA\n", encoding="utf-8")
        self.assertFalse(rec.should_reload_frontend(self.version))
        self.assertFalse(rec.mark_frontend_reload(self.version, self.safe_quit))
        self.assertFalse(self.safe_quit.exists())

        outside = self.root / "outside_sq"
        outside.write_text("keep", encoding="utf-8")
        self.safe_quit.symlink_to(outside)
        self.version.write_text("2606.0_ANDROMEDA\n", encoding="utf-8")
        self.assertFalse(nrv_state.is_safe_target(self.safe_quit))
        self.assertFalse(rec.mark_frontend_reload(self.version, self.safe_quit))
        self.assertEqual(outside.read_text(encoding="utf-8"), "keep")

    def test_find_theme_dirs_prefers_higher_version_and_active_style(self) -> None:
        spaced_dark = self.themes / "NeoRetro Dark"
        spaced_light = self.themes / "NeoRetro Light"
        hyphen_dark = self.themes / "NeoRetro-Dark"
        hyphen_light = self.themes / "NeoRetro-Light"
        for d in (spaced_dark, spaced_light, hyphen_dark, hyphen_light):
            d.mkdir(parents=True, exist_ok=True)

        (spaced_dark / ".neoretro.json").write_text('{"version":"1.2.1"}', encoding="utf-8")
        (spaced_light / ".neoretro.json").write_text('{"version":"1.2.1"}', encoding="utf-8")
        (hyphen_dark / ".neoretro.json").write_text('{"version":"1.3.0"}', encoding="utf-8")
        (hyphen_light / ".neoretro.json").write_text('{"version":"1.3.0"}', encoding="utf-8")

        self.assertEqual(
            rec.find_theme_dirs(self.themes, active_theme="NeoRetro Dark"),
            ("NeoRetro-Dark", "NeoRetro-Light", True),
        )

        # On a version tie, keep the active theme's naming style.
        (spaced_dark / ".neoretro.json").write_text('{"version":"1.3.0"}', encoding="utf-8")
        (spaced_light / ".neoretro.json").write_text('{"version":"1.3.0"}', encoding="utf-8")
        self.assertEqual(
            rec.find_theme_dirs(self.themes, active_theme="NeoRetro Dark"),
            ("NeoRetro Dark", "NeoRetro Light", True),
        )
        self.assertEqual(
            rec.find_theme_dirs(self.themes, active_theme="NeoRetro-Dark"),
            ("NeoRetro-Dark", "NeoRetro-Light", True),
        )

    def test_device_personalizer_imports_nrv_state_and_runs_portmaster_cards(self) -> None:
        import device_personalizer as dp

        self.assertIs(dp.nrv_state, nrv_state)
        self.assertEqual(dp.nrv_state.neoretro_theme_mode("NeoRetro-Dark"), "dark")
        # Exercise personalize_portmaster_cards with a mock render dir so line 607 executes cleanly.
        orig_cat = dp.CAT_ROOT
        orig_dev = dp.DEVICES_DIR
        orig_tpl = dp.TPL_ROOT
        try:
            dp.CAT_ROOT = self.cat
            dp.DEVICES_DIR = self.root / "devices"
            dp.TPL_ROOT = self.root / "templates"
            (dp.DEVICES_DIR / "rg40xx-h").mkdir(parents=True, exist_ok=True)
            (dp.DEVICES_DIR / "rg40xx-h" / "device.png").write_bytes(_make_png(100, 60, rgba=True))
            shell_dir = dp.TPL_ROOT / "640x480"
            shell_dir.mkdir(parents=True, exist_ok=True)
            (shell_dir / "shell_dark.png").write_bytes(_make_png(300, 372, rgba=True))
            hw = {"board": "rg40xx-h", "display": "ANBERNIC RG 40XX H", "res": "640x480", "soc": "H700", "cpu": "A53", "screen": "4.0"}
            with mock.patch.object(dp.subprocess, "run") as m_run:
                m_run.return_value = mock.Mock(returncode=0)
                dp.personalize_portmaster_cards(hw, themes=[])
        finally:
            dp.CAT_ROOT = orig_cat
            dp.DEVICES_DIR = orig_dev
            dp.TPL_ROOT = orig_tpl

    # --- right-half crop candidates: pure-stdlib scan, checked cache, health & triggers ---

    def test_scan_right_half_candidates_pure_stdlib_and_checked_cache(self) -> None:
        import json
        import os

        import bulk_game_framer as bgf

        gba = self.cat / "GBA"
        (gba / "box_dark").mkdir()
        (gba / "box_light").mkdir()
        rh = _make_png(640, 480, rgba=True, alpha=0)
        (gba / "box" / "rh.png").write_bytes(rh)
        (gba / "box_dark" / "rh.png").write_bytes(rh)
        (gba / "box_light" / "rh.png").write_bytes(rh)
        wide = gba / "box" / "wide.png"
        wide.write_bytes(rh)
        # v3-tagged card and legacy-migratable card are not right-half candidates.
        (gba / "box" / "v3.png").write_bytes(_make_png(310, 390, rgba=True, tag="v3;cropped_from=640x480"))
        (gba / "box" / "leg.png").write_bytes(_make_png(640, 480, rgba=True, tag="v2;stage=332,91,287,262"))
        (self.bk / "game-box" / "GBA").mkdir(parents=True)
        (self.bk / "game-box" / "GBA" / "leg.png").write_bytes(_make_png(240, 240))

        with mock.patch.object(rec.subprocess, "run") as m_run, mock.patch.object(rec.subprocess, "check_output") as m_probe:
            counts = rec.scan_catalogue_counts(self.cat, self.bk, use_cache=False)
            m_run.assert_not_called()
            m_probe.assert_not_called()
        self.assertEqual(counts["legacy_right_half_candidates"], 4)
        self.assertEqual(counts["legacy_framed_covers"], 1)
        self.assertEqual(counts["unframed_covers"], 2)  # rh.png + wide.png stay raw

        # Checking wide.png in the framer's cache removes it from the candidate count.
        st_wide = wide.stat()
        cache_p = self.bk / "game-box" / bgf.RIGHT_HALF_CACHE_NAME
        cache_p.parent.mkdir(parents=True, exist_ok=True)
        cache_p.write_text(
            json.dumps({"GBA/box/wide.png": [st_wide.st_size, st_wide.st_mtime_ns]}),
            encoding="utf-8",
        )
        counts = rec.scan_catalogue_counts(self.cat, self.bk, use_cache=False)
        self.assertEqual(counts["legacy_right_half_candidates"], 3)

        # The scan cache must invalidate when the checked cache file appears/changes.
        self.bk.mkdir(parents=True, exist_ok=True)
        c1 = rec.scan_catalogue_counts(self.cat, self.bk, use_cache=True)
        self.assertEqual(c1["legacy_right_half_candidates"], 3)
        st_old = cache_p.stat()
        os.utime(cache_p, ns=(st_old.st_atime_ns + 1, st_old.st_mtime_ns + 1_000_000))
        c2 = rec.scan_catalogue_counts(self.cat, self.bk, use_cache=True)
        self.assertEqual(c2["legacy_right_half_candidates"], 3)
        # Rewrite the cache without wide.png -> the candidate is back (size/mtime invalidation).
        cache_p.write_text(json.dumps({"GBA/box/other.png": [1, 2]}), encoding="utf-8")
        c3 = rec.scan_catalogue_counts(self.cat, self.bk, use_cache=True)
        self.assertEqual(c3["legacy_right_half_candidates"], 4)

    def test_check_health_right_half_candidates_fixable_and_migrate_triggers(self) -> None:
        import json

        # Right-pane target geometry -> no boxart drift issues in this test.
        for k, v in (("boxart", "0"), ("boxartalign", "8"), ("boxartscale", "47"), ("boxartpadding", "12")):
            (self.visual / k).write_text(v, encoding="utf-8")
        gba_box = self.cat / "GBA" / "box"
        rh = _make_png(640, 480, rgba=True, alpha=0)
        (gba_box / "rh.png").write_bytes(rh)
        (gba_box / "old_v2.png").write_bytes(_make_png(640, 480, rgba=True, tag="v2;stage=332,91,287,262"))
        (gba_box / "wide.png").write_bytes(rh)
        (self.comp / "bulk_game_framer.py").write_text("# framer stand-in\n", encoding="utf-8")

        h = rec.check_health()
        codes = {i["code"]: i for i in h["issues"]}
        self.assertIn("legacy_right_half_candidates", codes)
        self.assertTrue(codes["legacy_right_half_candidates"]["fixable"])
        # Unbacked v2 cover is still an unchecked right-half candidate -> not double-reported.
        self.assertNotIn("legacy_unbacked_covers", codes)
        self.assertFalse(h["ok"])
        self.assertGreater(h["legacy_right_half_candidates"], 0)

        calls: list[list[str]] = []

        def fake_runner(cmd: list[str], **kwargs: object) -> mock.Mock:
            calls.append(cmd)
            return mock.Mock(returncode=0, stdout="", stderr="")

        # apply_plan / repair_health invoke --migrate-legacy while candidates remain.
        res = rec.apply_plan(preset="screenshots", runner=fake_runner)
        self.assertTrue(res["ok"])
        migrate_cmds = [c for c in calls if "--migrate-legacy" in c]
        self.assertEqual(len(migrate_cmds), 1)

        calls.clear()
        rep = rec.repair_health(runner=fake_runner)
        self.assertTrue(rep["ok"])
        self.assertEqual(len([c for c in calls if "--migrate-legacy" in c]), 1)

        # Simulate the crop pass: right-half covers become v3 cards, wide.png gets checked.
        cropped = _make_png(310, 390, rgba=True, tag="v3;cropped_from=640x480")
        (gba_box / "rh.png").write_bytes(cropped)
        (gba_box / "old_v2.png").write_bytes(cropped)
        st_wide = (gba_box / "wide.png").stat()
        cache_p = self.bk / "game-box" / "right_half_checked.json"
        cache_p.parent.mkdir(parents=True, exist_ok=True)
        cache_p.write_text(
            json.dumps({"GBA/box/wide.png": [st_wide.st_size, st_wide.st_mtime_ns]}),
            encoding="utf-8",
        )
        h2 = rec.check_health()
        codes2 = {i["code"] for i in h2["issues"]}
        self.assertNotIn("legacy_right_half_candidates", codes2)
        self.assertEqual(h2["legacy_right_half_candidates"], 0)
        self.assertTrue(h2["ok"])
        self.assertFalse(h2["needs_v13_upgrade"])

        # needs_v13_upgrade flips with the candidate count once PRESET exists.
        rec.merge_write_env(self.comp / "config.env", {"PRESET": "screenshots"})
        self.assertTrue(
            rec.needs_v13_upgrade(
                self.comp / "config.env",
                counts={"legacy_right_half_candidates": 2},
                legacy_fs=False,
            )
        )
        self.assertFalse(
            rec.needs_v13_upgrade(
                self.comp / "config.env",
                counts={"legacy_right_half_candidates": 0},
                legacy_fs=False,
            )
        )

        # After the crop+check simulation, no need to re-run the migrator.
        calls.clear()
        res2 = rec.apply_plan(preset="screenshots", runner=fake_runner)
        self.assertTrue(res2["ok"])
        self.assertFalse([c for c in calls if "--migrate-legacy" in c])
        calls.clear()
        rep2 = rec.repair_health(runner=fake_runner)
        self.assertTrue(rep2["ok"])
        self.assertFalse([c for c in calls if "--migrate-legacy" in c])


if __name__ == "__main__":
    unittest.main()
