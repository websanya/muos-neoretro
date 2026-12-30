#!/usr/bin/env python3
"""Unit tests for companion/carousel_grid_builder.py and companion/nrv_state.py (Pure Stdlib)."""

from __future__ import annotations

import errno
import json
import os
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "companion"))
sys.path.insert(0, str(REPO_ROOT / "tools"))

import carousel_grid_builder as cgb  # noqa: E402
import nrv_state  # noqa: E402
from layout_spec import SPECS  # noqa: E402

LIST_INI = "[grid]\nCOLUMN_COUNT = 0\nROW_COUNT = 0\n"
CAROUSEL_INI = "[grid]\nNAVIGATION_TYPE = 0\nCOLUMN_COUNT = 3\nROW_COUNT = 1\n"
LIST_WALL = b"list-wall"
CAROUSEL_WALL = b"carousel-wall"


def _png_chunk(ctype: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(data, zlib.crc32(ctype)) & 0xFFFFFFFF
    return struct.pack(">I4s", len(data), ctype) + data + struct.pack(">I", crc)


def make_png(w: int = 32, h: int = 32, text_chunks: dict[str, str] | None = None) -> bytes:
    """Create a valid minimal RGBA PNG in pure stdlib."""
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    row = b"\x00" + (b"\x10\x20\x30\xff" * w)
    idat = zlib.compress(row * h)
    parts = [nrv_state.PNG_SIG, _png_chunk(b"IHDR", ihdr)]
    for k, v in (text_chunks or {}).items():
        parts.append(_png_chunk(b"tEXt", k.encode("latin-1") + b"\x00" + v.encode("latin-1")))
    parts.append(_png_chunk(b"IDAT", idat))
    parts.append(_png_chunk(b"IEND", b""))
    return b"".join(parts)


def make_res_dir(theme_root: Path, theme: str, res: str = "640x480", with_sources: bool = True) -> Path:
    res_dir = theme_root / theme / res
    (res_dir / "scheme").mkdir(parents=True)
    (res_dir / "image/wall").mkdir(parents=True)
    (res_dir / "scheme/muxplore.ini").write_text(LIST_INI, encoding="utf-8")
    (res_dir / "image/wall/muxplore.png").write_bytes(LIST_WALL)
    if with_sources:
        (res_dir / "scheme/muxplore_list.ini").write_text(LIST_INI, encoding="utf-8")
        (res_dir / "scheme/muxplore_carousel.ini").write_text(CAROUSEL_INI, encoding="utf-8")
        (res_dir / "image/wall/muxplore_list.png").write_bytes(LIST_WALL)
        (res_dir / "image/wall/muxplore_carousel.png").write_bytes(CAROUSEL_WALL)
    return res_dir


class NrvStateTest(unittest.TestCase):
    def test_scan_after_cold_upgrade_keeps_profile_mode(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            cfg = root / "config.env"
            state = root / "backup"
            cfg.write_text("EXPLORE_MODE='hybrid'\n", encoding="utf-8")
            with mock.patch.object(nrv_state, "CONFIG_FILE", cfg, create=True):
                nrv_state.update_state_fields(state, scan_cache={"counts": {}})
                self.assertEqual(nrv_state.load_state(state)["explore_mode"], "hybrid")
                nrv_state.update_state_fields(state, explore_mode="list")
                self.assertEqual(nrv_state.load_state(state)["explore_mode"], "list")
                for data in ("{}", "invalid", '{"explore_mode": []}'):
                    (state / "state.json").write_text(data, encoding="utf-8")
                    self.assertEqual(nrv_state.load_state(state)["explore_mode"], "hybrid")
                cfg.write_text("EXPLORE_MODE=$(echo carousel)\n", encoding="utf-8")
                self.assertEqual(nrv_state.load_state(state)["explore_mode"], "list")
                target = root / "other"
                target.write_text("EXPLORE_MODE=carousel\n", encoding="utf-8")
                cfg.unlink()
                cfg.symlink_to(target)
                self.assertEqual(nrv_state.load_state(state)["explore_mode"], "list")

    def test_png_text_roundtrip_and_dimensions(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            p = Path(raw) / "tile.png"
            p.write_bytes(make_png(640, 480, {"NRV_Card": "v1;stage=338,100,276,250"}))
            self.assertEqual(nrv_state.read_png_dimensions(p), (640, 480))
            self.assertEqual(nrv_state.read_png_text(p, "NRV_Card"), "v1;stage=338,100,276,250")
            self.assertFalse(nrv_state.has_png_text(p, "NRV_Grid"))

            nrv_state.inject_png_text(p, "NRV_Grid", "1")
            self.assertEqual(nrv_state.read_png_text(p, "NRV_Grid"), "1")
            self.assertEqual(nrv_state.read_png_text(p, "NRV_Card"), "v1;stage=338,100,276,250")
            self.assertEqual(nrv_state.read_png_dimensions(p), (640, 480))

    def test_exact_theme_helpers_reject_substrings(self) -> None:
        self.assertTrue(nrv_state.is_neoretro_theme("NeoRetro Dark"))
        self.assertTrue(nrv_state.is_neoretro_theme("NeoRetro Light"))
        self.assertEqual(nrv_state.neoretro_theme_mode("  neoretro light  "), "light")
        for foreign in ("Moonlight", "Twilight", "Daylight", "DarkMode", "NeoRetro Custom", "", None):
            self.assertFalse(nrv_state.is_neoretro_theme(foreign))
            self.assertIsNone(nrv_state.neoretro_theme_mode(foreign))

    def test_companion_lock_reentrant_release(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            lp = Path(raw) / ".companion.lock"
            with nrv_state.companion_lock(lp) as held:
                self.assertTrue(held)
            with nrv_state.companion_lock(lp) as held2:
                self.assertTrue(held2)


class ExploreCarouselTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.theme_root = self.tmp / "theme"
        self.theme_active = self.tmp / "config/theme/active"
        self.theme_active.parent.mkdir(parents=True)
        self.theme_active.write_text("NeoRetro Dark", encoding="utf-8")

        self.cat_root = self.tmp / "catalogue"
        self.cat_root.mkdir(parents=True)
        self.content_info = self.tmp / "content_info"
        self.content_info.mkdir(parents=True)
        self.rom_sd1 = self.tmp / "mmc/ROMS"
        self.rom_sd2 = self.tmp / "sdcard/ROMS"
        self.rom_sd1.mkdir(parents=True)

        self.carousel_root = self.tmp / "carousel_assets"
        for res in ("640x480", "1280x720"):
            rdir = self.carousel_root / res
            rdir.mkdir(parents=True)
            (rdir / "metrics.json").write_text(json.dumps(SPECS[res].carousel_metrics()), encoding="utf-8")
            (rdir / "pedestal_dark.png").write_bytes(make_png(200, 260))
            (rdir / "pedestal_light.png").write_bytes(make_png(200, 260))

        self.consoles_root = self.tmp / "consoles"
        self.consoles_root.mkdir(parents=True)
        for aid in ("fc", "gba", "dc", "lynx"):
            (self.consoles_root / f"{aid}.png").write_bytes(make_png(128, 128))

        self.grid_cfg = self.tmp / "config/visual/gridmodecontent"
        self.boxarthide_cfg = self.tmp / "config/visual/boxarthide"
        self.placeholder_cfg = self.tmp / "config/visual/boxartplaceholder"
        self.grid_cfg.parent.mkdir(parents=True)
        self.grid_cfg.write_text("0", encoding="utf-8")
        self.boxarthide_cfg.write_text("0", encoding="utf-8")
        self.placeholder_cfg.write_text("1", encoding="utf-8")
        self.bk_dir = self.tmp / "backup"

        cgb._METRICS_CACHE.clear()
        for name, value in (
            ("THEME_ROOT", self.theme_root),
            ("THEME_ACTIVE_PATH", self.theme_active),
            ("CAT_ROOT", self.cat_root),
            ("CONTENT_INFO", self.content_info),
            ("ROM_ROOTS", (self.rom_sd1, self.rom_sd2)),
            ("CAROUSEL_ROOT", self.carousel_root),
            ("CONSOLES_ROOT", self.consoles_root),
            ("GRID_CFG", self.grid_cfg),
            ("BOXARTHIDE_CFG", self.boxarthide_cfg),
            ("BOXARTPLACEHOLDER_CFG", self.placeholder_cfg),
            ("BK_DIR", self.bk_dir),
            ("NOGRID_MANIFEST", self.bk_dir / "nogrid_manifest.txt"),
        ):
            patcher = mock.patch.object(cgb, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def _fake_atomic_magick(self, cmd: list[str], out_png: Path, tag_grid: bool = True) -> bool:
        out_png.parent.mkdir(parents=True, exist_ok=True)
        out_png.write_bytes(make_png(200, 260))
        if tag_grid:
            nrv_state.inject_png_text(out_png, cgb.NRV_GRID_KEY, cgb.NRV_GRID_VAL)
        return True

    def assert_layout(self, res_dir: Path, scheme: str, wall: bytes) -> None:
        self.assertEqual((res_dir / "scheme/muxplore.ini").read_text(encoding="utf-8"), scheme)
        self.assertEqual((res_dir / "image/wall/muxplore.png").read_bytes(), wall)

    def test_console_tags_accurate_for_lynx_and_dreamcast(self) -> None:
        self.assertEqual(cgb.CONSOLE_TAGS["lynx"], "ATARI LYNX")
        self.assertEqual(cgb.CONSOLE_TAGS["dc"], "SEGA DREAMCAST")

    def test_user_replaced_grid_tiles_survive_rebuild_and_restore(self) -> None:
        generated = self.tmp / "rendered.png"
        generated.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        edited = make_png(33, 33, {"NRV_Grid": "1"})
        managed: dict = {}
        paths = [self.cat_root / "GBA" / sub / "game.png" for sub in ("grid", "grid_dark", "grid_light")]
        for path in paths:
            self.assertTrue(cgb._install_grid_tile(generated, path, "GBA", managed))
        cgb._save_grid_managed(managed)
        for path in paths:
            path.write_bytes(edited)
        loaded = cgb._load_grid_managed()
        for path in paths:
            cgb._install_grid_tile(generated, path, "GBA", loaded)
        cgb._save_grid_managed(loaded)
        cgb.restore_grids()
        for path in paths:
            self.assertTrue(path.is_file(), str(path))
            self.assertEqual(path.read_bytes(), edited, str(path))

    def test_preexisting_side_grid_art_is_never_overwritten(self) -> None:
        generated = self.tmp / "rendered.png"
        generated.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        side = self.cat_root / "GBA/grid_dark/game.png"
        side.parent.mkdir(parents=True)
        original = make_png(33, 33)
        side.write_bytes(original)
        managed: dict = {}
        cgb._install_grid_tile(generated, side, "GBA", managed)
        cgb._save_grid_managed(managed)
        cgb.restore_grids()
        self.assertEqual(side.read_bytes(), original)

    def test_user_edit_survives_backed_up_active_restore(self) -> None:
        generated = self.tmp / "rendered.png"
        generated.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        target = self.cat_root / "GBA/grid/game.png"
        target.parent.mkdir(parents=True)
        original = make_png(34, 34)
        edited = make_png(35, 35, {"NRV_Grid": "1"})
        target.write_bytes(original)
        managed: dict = {}
        self.assertTrue(cgb._install_grid_tile(generated, target, "GBA", managed))
        cgb._save_grid_managed(managed)
        target.write_bytes(edited)
        cgb.restore_grids()
        self.assertEqual(target.read_bytes(), edited)
        self.assertEqual((self.bk_dir / "grid-orig/GBA/game.png").read_bytes(), original)

    def test_palette_switch_preserves_user_changes_and_switches_owned_tiles(self) -> None:
        dark_src = self.tmp / "dark.png"
        light_src = self.tmp / "light.png"
        dark_src.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        light_src.write_bytes(make_png(33, 33, {"NRV_Grid": "1"}))
        grid = self.cat_root / "GBA/grid/game.png"
        dark = self.cat_root / "GBA/grid_dark/game.png"
        light = self.cat_root / "GBA/grid_light/game.png"
        managed: dict = {}
        for src, dst in ((dark_src, dark), (light_src, light), (dark_src, grid)):
            self.assertTrue(cgb._install_grid_tile(src, dst, "GBA", managed))
        cgb._save_grid_managed(managed)
        cgb.sync_grid_palette("light")
        self.assertEqual(grid.read_bytes(), light_src.read_bytes())
        changed = make_png(34, 34, {"NRV_Grid": "1"})
        grid.write_bytes(changed)
        cgb.sync_grid_palette("dark")
        self.assertEqual(grid.read_bytes(), changed)
        light.write_bytes(make_png(35, 35, {"NRV_Grid": "1"}))
        grid.write_bytes(dark_src.read_bytes())
        cgb.sync_grid_palette("light")
        self.assertEqual(grid.read_bytes(), dark_src.read_bytes())
        cgb.restore_grids()
        self.assertTrue(light.is_file())

    def test_legacy_adoption_requires_identical_fresh_render(self) -> None:
        src = self.tmp / "rendered.png"
        fresh = make_png(32, 32, {"NRV_Grid": "1"})
        edited = make_png(33, 33, {"NRV_Grid": "1"})
        src.write_bytes(fresh)
        same = self.cat_root / "GBA/grid_dark/same.png"
        changed = self.cat_root / "GBA/grid_light/changed.png"
        for path, data in ((same, fresh), (changed, edited)):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        managed = {"GBA/grid_dark/same.png": "created", "GBA/grid_light/changed.png": "created"}
        cgb._save_grid_managed(managed)
        loaded = cgb._load_grid_managed()
        self.assertTrue(cgb._install_grid_tile(src, same, "GBA", loaded))
        self.assertFalse(cgb._install_grid_tile(src, changed, "GBA", loaded))
        self.assertIsNotNone(cgb._grid_record("GBA/grid_dark/same.png"))
        self.assertIsNone(cgb._grid_record("GBA/grid_light/changed.png"))
        cgb.restore_grids()
        self.assertFalse(same.exists())
        self.assertEqual(changed.read_bytes(), edited)

    def test_regenerated_legacy_pair_can_switch_and_restore(self) -> None:
        dark_src = self.tmp / "dark.png"
        light_src = self.tmp / "light.png"
        dark_src.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        light_src.write_bytes(make_png(33, 33, {"NRV_Grid": "1"}))
        dark = self.cat_root / "GBA/grid_dark/game.png"
        light = self.cat_root / "GBA/grid_light/game.png"
        active = self.cat_root / "GBA/grid/game.png"
        managed = {}
        for path, src in ((dark, dark_src), (light, light_src), (active, dark_src)):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(src.read_bytes())
            managed[f"GBA/{path.parent.name}/{path.name}"] = "created"
        cgb._save_grid_managed(managed)
        managed = cgb._load_grid_managed()
        for path, src in ((dark, dark_src), (light, light_src), (active, dark_src)):
            self.assertTrue(cgb._install_grid_tile(src, path, "GBA", managed))
        cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), light_src.read_bytes())
        cgb.restore_grids()
        self.assertFalse(any(path.exists() for path in (dark, light, active)))

    def test_legacy_backed_up_tile_needs_its_original_for_adoption(self) -> None:
        src = self.tmp / "rendered.png"
        fresh = make_png(32, 32, {"NRV_Grid": "1"})
        src.write_bytes(fresh)
        target = self.cat_root / "GBA/grid/game.png"
        target.parent.mkdir(parents=True)
        target.write_bytes(fresh)
        managed = {"GBA/grid/game.png": "backed_up"}
        self.assertFalse(cgb._install_grid_tile(src, target, "GBA", managed))
        backup = self.bk_dir / "grid-orig/GBA/game.png"
        backup.parent.mkdir(parents=True)
        original = make_png(20, 20)
        backup.write_bytes(original)
        self.assertTrue(cgb._install_grid_tile(src, target, "GBA", managed))
        cgb.restore_grids()
        self.assertEqual(target.read_bytes(), original)

    def test_legacy_grid_tiles_and_changed_active_original_are_preserved(self) -> None:
        generated = make_png(32, 32, {"NRV_Grid": "1"})
        edited = make_png(33, 33, {"NRV_Grid": "1"})
        side = self.cat_root / "GBA/grid_light/game.png"
        active = self.cat_root / "GBA/grid/game.png"
        original = self.bk_dir / "grid-orig/GBA/game.png"
        for path, data in ((side, generated), (active, edited), (original, make_png(34, 34))):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        self.bk_dir.mkdir(exist_ok=True)
        (self.bk_dir / "grid_managed.json").write_text(json.dumps({"version": 1, "files": {
            "GBA/grid_light/game.png": "created", "GBA/grid/game.png": "backed_up"}}))
        cgb.sync_grid_palette("light")
        cgb.restore_grids()
        self.assertEqual(side.read_bytes(), generated)
        self.assertEqual(active.read_bytes(), edited)
        self.assertTrue(original.is_file())

    def test_game_rebuild_preserves_replaced_palette_file(self) -> None:
        (self.rom_sd1 / "GBA").mkdir()
        cover = self.cat_root / "GBA/box/game.png"
        cover.parent.mkdir(parents=True)
        cover.write_bytes(make_png(100, 100))
        with mock.patch.object(cgb, "atomic_magick", side_effect=self._fake_atomic_magick):
            cgb.build_game_grids("640x480")
            dark = self.cat_root / "GBA/grid_dark/game.png"
            edited = make_png(33, 33, {"NRV_Grid": "1"})
            dark.write_bytes(edited)
            cgb.build_game_grids("640x480", force=True)
        self.assertEqual(dark.read_bytes(), edited)
        cgb.restore_grids()
        self.assertEqual(dark.read_bytes(), edited)

    def test_daynight_grid_dispatch_preserves_user_replacement(self) -> None:
        storage = self.tmp / "storage"
        cat = storage / "info/catalogue"
        bk = storage / "init/neoretro-companion-backup"
        comp = storage / "init/neoretro-companion"
        comp.mkdir(parents=True)
        state_source = (REPO_ROOT / "companion/nrv_state.py").read_text()
        state_source = state_source.replace('STORAGE = Path("/run/muos/storage")', f'STORAGE = Path({str(storage)!r})')
        state_source = state_source.replace('Path("/opt/muos/config/theme/active")', f'Path({str(self.theme_active)!r})')
        (comp / "nrv_state.py").write_text(state_source)
        (comp / "carousel_grid_builder.py").write_bytes((REPO_ROOT / "companion/carousel_grid_builder.py").read_bytes())
        src = self.tmp / "tile.png"
        src.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        active = cat / "GBA/grid/game.png"
        light = cat / "GBA/grid_light/game.png"
        with mock.patch.object(cgb, "CAT_ROOT", cat), mock.patch.object(cgb, "BK_DIR", bk):
            cgb._install_grid_tile(src, light, "GBA", {})
            cgb._install_grid_tile(src, active, "GBA", {})
        edited = make_png(33, 33, {"NRV_Grid": "1"})
        active.write_bytes(edited)
        script = (REPO_ROOT / "companion/scripts/init/neoretro-daynight.sh").read_text()
        start = script.index("    # Also sync Direction A carousel")
        end = script.index('    if [ "$_NR_ART_OK"', start)
        env = dict(os.environ, COMP_DIR=str(comp), TARGET_MODE="light", NRV_TASK_ROOTS=str(self.tmp))
        result = subprocess.run(["sh", "-c", '_NR_ART_OK=1\n' + script[start:end] + '\nprintf "%s" "$_NR_ART_OK"'],
                                env=env, capture_output=True, text=True, timeout=10, check=True)
        self.assertEqual(result.stdout, "1")
        self.assertEqual(active.read_bytes(), edited)
        self.assertEqual(light.read_bytes(), src.read_bytes())

    def test_legacy_palette_only_copies_to_missing_active_file(self) -> None:
        side = self.cat_root / "GBA/grid_light/game.png"
        side.parent.mkdir(parents=True)
        legacy = make_png(32, 32, {"NRV_Grid": "1"})
        side.write_bytes(legacy)
        active = self.cat_root / "GBA/grid/game.png"
        cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), legacy)
        changed = make_png(33, 33)
        active.write_bytes(changed)
        cgb.sync_grid_palette("light")
        cgb.restore_grids()
        self.assertEqual(active.read_bytes(), changed)
        self.assertEqual(side.read_bytes(), legacy)

    def test_interrupted_rebuild_keeps_previous_ownership_for_retry(self) -> None:
        src = self.tmp / "rendered.png"
        old = make_png(32, 32, {"NRV_Grid": "1"})
        new = make_png(33, 33, {"NRV_Grid": "1"})
        src.write_bytes(old)
        target = self.cat_root / "GBA/grid_dark/game.png"
        managed: dict = {}
        self.assertTrue(cgb._install_grid_tile(src, target, "GBA", managed))
        src.write_bytes(new)
        original_write = nrv_state.atomic_write_bytes
        def fail_target(path: Path, data: bytes, **kwargs: object) -> None:
            if path == target:
                raise OSError("disk error")
            original_write(path, data, **kwargs)
        with mock.patch.object(nrv_state, "atomic_write_bytes", side_effect=fail_target):
            with self.assertRaises(OSError):
                cgb._install_grid_tile(src, target, "GBA", managed)
        self.assertEqual(target.read_bytes(), old)
        self.assertTrue(cgb._install_grid_tile(src, target, "GBA", managed))
        self.assertEqual(target.read_bytes(), new)

    def test_grid_restore_refuses_symlink_and_keeps_external_file(self) -> None:
        src = self.tmp / "rendered.png"
        src.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        target = self.cat_root / "GBA/grid_dark/game.png"
        self.assertTrue(cgb._install_grid_tile(src, target, "GBA", {}))
        target.unlink()
        outside = self.tmp / "outside.png"
        outside.write_bytes(b"user")
        target.symlink_to(outside)
        result = cgb.restore_grids()
        self.assertFalse(result["ok"])
        self.assertTrue(target.is_symlink())
        self.assertEqual(outside.read_bytes(), b"user")

    def test_corrupt_grid_record_stops_restore_before_deletion(self) -> None:
        src = self.tmp / "rendered.png"
        src.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        first = self.cat_root / "GBA/grid_dark/first.png"
        second = self.cat_root / "GBA/grid_dark/second.png"
        for target in (first, second):
            self.assertTrue(cgb._install_grid_tile(src, target, "GBA", {}))
        cgb._grid_record_path("GBA/grid_dark/second.png").write_text("{")
        result = cgb.restore_grids()
        self.assertFalse(result["ok"])
        self.assertTrue(first.exists())
        self.assertTrue(second.exists())

    def test_restore_ignores_only_regular_incomplete_atomic_records(self) -> None:
        src = self.tmp / "rendered.png"
        src.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        target = self.cat_root / "GBA/grid_dark/game.png"
        self.assertTrue(cgb._install_grid_tile(src, target, "GBA", {}))
        record = cgb._grid_record_path("GBA/grid_dark/game.png")
        leftover = record.parent / ("." + record.name + ".abcdefgh")
        leftover.write_bytes(b"incomplete")
        self.assertTrue(cgb.restore_grids()["ok"])
        self.assertFalse(target.exists())
        self.assertTrue(leftover.exists())

    def test_restore_refuses_temporary_record_symlinks(self) -> None:
        src = self.tmp / "rendered.png"
        src.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        target = self.cat_root / "GBA/grid_dark/game.png"
        self.assertTrue(cgb._install_grid_tile(src, target, "GBA", {}))
        record = cgb._grid_record_path("GBA/grid_dark/game.png")
        (record.parent / ("." + record.name + ".abcdefgh")).symlink_to(src)
        self.assertFalse(cgb.restore_grids()["ok"])
        self.assertTrue(target.exists())

    def test_legacy_palette_first_sync_adopts_only_matching_regenerated_tiles(self) -> None:
        dark_bytes = make_png(32, 32, {"NRV_Grid": "1", "Mode": "dark"})
        light_bytes = make_png(33, 33, {"NRV_Grid": "1", "Mode": "light"})
        date = _png_chunk(b"tEXt", b"date:timestamp\x002026-01-01")
        dated_dark = dark_bytes[:-12] + date + dark_bytes[-12:]
        dated_light = light_bytes[:-12] + date + light_bytes[-12:]
        (self.rom_sd1 / "GBA").mkdir()
        cover = self.cat_root / "GBA/box/game.png"
        dark = self.cat_root / "GBA/grid_dark/game.png"
        light = self.cat_root / "GBA/grid_light/game.png"
        active = self.cat_root / "GBA/grid/game.png"
        for path, data in ((cover, make_png(40, 40)), (dark, dated_dark),
                           (light, dated_light), (active, dated_dark)):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        files = {f"GBA/{path.parent.name}/{path.name}": "created" for path in (dark, light, active)}
        cgb._save_grid_managed(files)
        def render(art: Path, tag: str, mode: str, res: str, focused: bool, is_game: bool, output: Path) -> bool:
            output.write_bytes(light_bytes if mode == "light" else dark_bytes)
            return True
        with mock.patch.object(cgb, "render_tile", side_effect=render), mock.patch.object(cgb, "_magick_available", return_value=True):
            cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), dated_light)
        for path in (light, active):
            self.assertIsNotNone(cgb._grid_record(f"GBA/{path.parent.name}/{path.name}"))
        self.assertEqual(dark.read_bytes(), dated_dark)

    def test_legacy_console_pair_adopts_while_personal_tile_is_preserved(self) -> None:
        (self.rom_sd1 / "NES").mkdir()
        dark_bytes = make_png(32, 32, {"NRV_Grid": "1", "Mode": "dark"})
        light_bytes = make_png(33, 33, {"NRV_Grid": "1", "Mode": "light"})
        user = make_png(34, 34, {"NRV_Grid": "1", "Comment": "mine"})
        dark = self.cat_root / "Folder/grid_dark/NES.png"
        light = self.cat_root / "Folder/grid_light/NES.png"
        active = self.cat_root / "Folder/grid/NES.png"
        personal = self.cat_root / "Folder/grid_light/NES_focused.png"
        for path, data in ((dark, dark_bytes), (light, light_bytes), (active, dark_bytes), (personal, user)):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        managed = {f"Folder/{p.parent.name}/{p.name}": "created" for p in (dark, light, active, personal)}
        cgb._save_grid_managed(managed)
        def render(art: Path, tag: str, mode: str, res: str, focused: bool, is_game: bool, out: Path) -> bool:
            out.write_bytes(light_bytes if mode == "light" else dark_bytes)
            return True
        with mock.patch.object(cgb, "render_tile", side_effect=render), mock.patch.object(cgb, "_magick_available", return_value=True):
            cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), light_bytes)
        self.assertEqual(personal.read_bytes(), user)
        self.assertIsNone(cgb._grid_record("Folder/grid_light/NES_focused.png"))

    def _old_folder_pair(self, folder: str = "Folder") -> tuple[Path, Path, Path]:
        (self.rom_sd1 / "NES").mkdir(exist_ok=True)
        dark, light, active = (self.cat_root / folder / group / "NES_focused.png"
                               for group in ("grid_dark", "grid_light", "grid"))
        for path in (dark, light, active):
            path.parent.mkdir(parents=True, exist_ok=True)
        dark.write_bytes(make_png(32, 32, {"NRV_Grid": "1", "Mode": "dark"}))
        light.write_bytes(make_png(32, 32, {"NRV_Grid": "1", "Mode": "light"}))
        active.write_bytes(dark.read_bytes())
        cgb._save_grid_managed({p.relative_to(self.cat_root).as_posix(): "created" for p in (dark, light, active)})
        return dark, light, active

    def test_legacy_folder_duplicate_follows_old_palette_without_claiming_sources(self) -> None:
        dark, light, active = self._old_folder_pair()
        originals = [p.read_bytes() for p in (dark, light)]
        fresh = make_png(40, 40, {"NRV_Grid": "1"})
        with mock.patch.object(cgb, "_legacy_grid_render", return_value=fresh):
            for mode, source in (("light", light), ("dark", dark), ("light", light)):
                cgb.sync_grid_palette(mode)
                self.assertEqual(active.read_bytes(), source.read_bytes())
            self.assertEqual(cgb._grid_record("Folder/grid/NES_focused.png")["kind"], "copied")
            for path in (dark, light):
                self.assertIsNone(cgb._grid_record(path.relative_to(self.cat_root).as_posix()))
            edited = make_png(32, 32, {"NRV_Grid": "1", "Comment": "mine"})
            active.write_bytes(edited)
            cgb.sync_grid_palette("dark")
            self.assertTrue(cgb.restore_grids()["ok"])
            self.assertEqual(active.read_bytes(), edited)
            self.assertEqual([p.read_bytes() for p in (dark, light)], originals)

    def test_legacy_folder_keeps_both_originals_and_prior_record_after_restore(self) -> None:
        dark, light, active = self._old_folder_pair()
        key = active.relative_to(self.cat_root).as_posix()
        record = cgb._grid_record_path(key)
        record.parent.mkdir(parents=True, exist_ok=True)
        entry = {"path": key, "sha256": cgb._grid_hash(active), "kind": "created", "note": "prior"}
        record.write_text(json.dumps(entry))
        archive = self.bk_dir / "legacy-grid-copies"
        originals = {archive / p.parent.name / p.name: p.read_bytes() for p in (dark, light, active, record)}
        with mock.patch.object(cgb, "_legacy_grid_render", return_value=None):
            cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), light.read_bytes())
        dark.unlink()
        light.unlink()
        self.assertTrue(cgb.restore_grids()["ok"])
        for path, data in originals.items():
            self.assertEqual(path.read_bytes(), data)

    def test_legacy_folder_fails_closed_on_full_storage_or_conflicting_snapshot(self) -> None:
        dark, light, active = self._old_folder_pair()
        archive = self.bk_dir / "legacy-grid-copies"
        snapshot = archive / light.parent.name / light.name
        write = nrv_state.atomic_write_bytes

        def full(path: Path, data: bytes, mode: int = 0o644, *, verify: bool = False) -> None:
            if path == snapshot:
                raise OSError(errno.ENOSPC, "full")
            write(path, data, mode, verify=verify)

        def refused() -> None:
            with self.assertRaises(OSError):
                cgb.sync_grid_palette("light")
            self.assertEqual(active.read_bytes(), dark.read_bytes())
            self.assertIsNone(cgb._grid_record(active.relative_to(self.cat_root).as_posix()))

        with mock.patch.object(cgb, "_legacy_grid_render", return_value=None):
            with mock.patch.object(nrv_state, "atomic_write_bytes", side_effect=full):
                refused()
            snapshot.parent.mkdir(parents=True, exist_ok=True)
            snapshot.write_bytes(b"unrelated")
            refused()
            self.assertEqual(snapshot.read_bytes(), b"unrelated")
            snapshot.unlink()
            snapshot.symlink_to(light)
            refused()
            snapshot.unlink()
            other = self.tmp / "other.png"
            other.write_bytes(light.read_bytes())
            os.link(other, snapshot)
            refused()
            snapshot.unlink()
            cgb.sync_grid_palette("light")
            self.assertEqual(active.read_bytes(), light.read_bytes())

    def test_legacy_folder_retains_edit_during_snapshot(self) -> None:
        _, _, active = self._old_folder_pair()
        edit = make_png(33, 33, {"Comment": "replacement"})
        snapshot = cgb._snapshot_legacy_folder

        def replace(path: Path, record: dict[str, str] | None) -> None:
            snapshot(path, record)
            active.write_bytes(edit)

        with mock.patch.object(cgb, "_legacy_grid_render", return_value=None), \
                mock.patch.object(cgb, "_snapshot_legacy_folder", side_effect=replace), self.assertRaises(OSError):
            cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), edit)
        self.assertIsNone(cgb._grid_record(active.relative_to(self.cat_root).as_posix()))

    def test_legacy_folder_duplicate_requires_provenance_and_retained_copy(self) -> None:
        dark, light, active = self._old_folder_pair()
        files = dict(cgb._load_grid_managed())
        ambiguous = {**files, "folder/grid_dark/NES_focused.png": "created"}
        incomplete = {k: v for k, v in files.items() if "/grid_dark/" not in k}
        backup = {**files, "Folder/grid/NES_focused.png": "backed_up"}
        with mock.patch.object(cgb, "_legacy_grid_render", return_value=None):
            def unchanged() -> None:
                saved = active.read_bytes()
                cgb.sync_grid_palette("light")
                self.assertEqual(active.read_bytes(), saved)
                self.assertIsNone(cgb._grid_record("Folder/grid/NES_focused.png"))

            for manifest in (incomplete, ambiguous, backup):
                cgb._save_grid_managed(manifest)
                unchanged()
            cgb._save_grid_managed(files)
            active.write_bytes(make_png(32, 32, {"NRV_Grid": "1", "Comment": "mine"}))
            unchanged()
            active.write_bytes(dark.read_bytes())
            original = light.read_bytes()
            light.write_bytes(make_png(32, 32))
            unchanged()
            light.write_bytes(original[:-1])
            unchanged()
            light.write_bytes(original)
            dark.unlink()
            unchanged()
            os.link(active, dark)
            unchanged()
            dark.unlink()
            dark.symlink_to(active)
            unchanged()

    def test_legacy_folder_duplicate_one_verified_palette_side(self) -> None:
        for verified in ("dark", "light"):
            with self.subTest(verified=verified):
                dark, light, active = self._old_folder_pair()
                original = {mode: path.read_bytes() for mode, path in (("dark", dark), ("light", light))}
                def render(_system: Path, _name: str, mode: str, *_args: object) -> bytes | None:
                    return original.get(mode) if mode == verified else None
                with mock.patch.object(cgb, "_legacy_grid_render", side_effect=render):
                    cgb.sync_grid_palette("light")
                    self.assertEqual(active.read_bytes(), original["light"])
                    cgb.sync_grid_palette("dark")
                    self.assertEqual(active.read_bytes(), original["dark"])
                self.assertEqual(dark.read_bytes(), original["dark"])
                self.assertEqual(light.read_bytes(), original["light"])
                for p in (dark, light, active):
                    cgb._grid_record_path(p.relative_to(self.cat_root).as_posix()).unlink(missing_ok=True)

    def test_legacy_folder_duplicate_refuses_edited_recorded_side(self) -> None:
        dark, light, active = self._old_folder_pair()
        key = light.relative_to(self.cat_root).as_posix()
        entry = {"path": key, "sha256": cgb._grid_hash(light), "kind": "created"}
        record = cgb._grid_record_path(key)
        record.parent.mkdir(parents=True, exist_ok=True)
        record.write_text(json.dumps(entry))
        light.write_bytes(make_png(32, 32, {"NRV_Grid": "1", "Comment": "mine"}))
        with mock.patch.object(cgb, "_legacy_grid_render", return_value=None):
            cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), dark.read_bytes())
        self.assertIsNone(cgb._grid_record("Folder/grid/NES_focused.png"))

    def test_folder_palette_fallback_does_not_touch_game_grids(self) -> None:
        dark, _, active = self._old_folder_pair("GB")
        with mock.patch.object(cgb, "_legacy_grid_render", return_value=None):
            cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), dark.read_bytes())
        self.assertIsNone(cgb._grid_record("GB/grid/NES_focused.png"))

    def test_legacy_png_comparison_ignores_only_valid_date_chunks(self) -> None:
        src = self.tmp / "generated.png"
        dest = self.tmp / "old.png"
        common = make_png(32, 32, {"NRV_Grid": "1"})
        def with_chunks(base: bytes, chunks: bytes) -> bytes:
            return base[:-12] + chunks + base[-12:]
        dates = b"".join(_png_chunk(b"tEXt", key + b"\0" + b"2026-01-01")
                         for key in (b"date:create", b"date:modify", b"date:timestamp"))
        src.write_bytes(with_chunks(common, dates))
        dest.write_bytes(with_chunks(common, _png_chunk(b"tIME", b"\x07\xea\x01\x01\x00\x00\x00")))
        self.assertTrue(cgb._equivalent_generated_png(src, dest))
        invalid_crc = bytearray(with_chunks(common, _png_chunk(b"tEXt", b"date:timestamp\x00old")))
        invalid_crc[-13] ^= 1
        dest.write_bytes(invalid_crc)
        self.assertFalse(cgb._equivalent_generated_png(src, dest))
        dest.write_bytes(with_chunks(common, _png_chunk(b"tEXt", b"Comment\x00user edit")))
        self.assertFalse(cgb._equivalent_generated_png(src, dest))
        dest.write_bytes(with_chunks(common, _png_chunk(b"tIME", b"\x07\xea\x01\x01\x00\x00\x00"))[:-1])
        self.assertFalse(cgb._equivalent_generated_png(src, dest))

    def test_user_palette_copies_switch_without_claiming_sources(self) -> None:
        dark = self.cat_root / "GBA/grid_dark/game.png"
        light = self.cat_root / "GBA/grid_light/game.png"
        active = self.cat_root / "GBA/grid/game.png"
        for path, data in ((dark, b"user-dark"), (light, b"user-light")):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), b"user-light")
        cgb.sync_grid_palette("dark")
        self.assertEqual(active.read_bytes(), b"user-dark")
        active.write_bytes(b"user-edited")
        cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), b"user-edited")
        cgb.restore_grids()
        self.assertEqual(dark.read_bytes(), b"user-dark")
        self.assertEqual(light.read_bytes(), b"user-light")
        self.assertEqual(active.read_bytes(), b"user-edited")

    def test_unverified_legacy_restore_retains_manifest_and_original(self) -> None:
        active = self.cat_root / "GBA/grid/game.png"
        backup = self.bk_dir / "grid-orig/GBA/game.png"
        for path, data in ((active, b"current-user"), (backup, b"old-original")):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        manifest = self.bk_dir / "grid_managed.json"
        cgb._save_grid_managed({"GBA/grid/game.png": "backed_up"})
        self.assertTrue(cgb.restore_grids()["ok"])
        self.assertEqual(active.read_bytes(), b"current-user")
        self.assertEqual(backup.read_bytes(), b"old-original")
        self.assertTrue(manifest.exists())

    def test_first_backed_up_install_retries_enospc_but_respects_later_user_restore(self) -> None:
        src = self.tmp / "rendered.png"
        src.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        target = self.cat_root / "GBA/grid/game.png"
        target.parent.mkdir(parents=True)
        original = make_png(33, 33)
        target.write_bytes(original)
        real_write = nrv_state.atomic_write_bytes
        def fail_target(path: Path, data: bytes, **kwargs: object) -> None:
            if path == target:
                raise OSError(28, "No space left")
            real_write(path, data, **kwargs)
        managed: dict = {}
        with mock.patch.object(nrv_state, "atomic_write_bytes", side_effect=fail_target):
            with self.assertRaises(OSError):
                cgb._install_grid_tile(src, target, "GBA", managed)
        self.assertEqual(target.read_bytes(), original)
        self.assertTrue(cgb._install_grid_tile(src, target, "GBA", managed))
        self.assertEqual(target.read_bytes(), src.read_bytes())
        target.write_bytes(original)
        self.assertFalse(cgb._install_grid_tile(src, target, "GBA", managed))
        self.assertEqual(target.read_bytes(), original)

    def test_palette_sync_reports_write_errors_and_keeps_user_skips_nonfatal(self) -> None:
        src = self.tmp / "rendered.png"
        src.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        light = self.cat_root / "GBA/grid_light/game.png"
        active = self.cat_root / "GBA/grid/game.png"
        managed: dict = {}
        self.assertTrue(cgb._install_grid_tile(src, light, "GBA", managed))
        self.assertTrue(cgb._install_grid_tile(src, active, "GBA", managed))
        changed_src = make_png(33, 33, {"NRV_Grid": "1"})
        src.write_bytes(changed_src)
        self.assertTrue(cgb._install_grid_tile(src, light, "GBA", managed))
        cgb._save_grid_managed(managed)
        real_write = nrv_state.atomic_write_bytes
        def fail_target(path: Path, data: bytes, **kwargs: object) -> None:
            if path == active:
                raise OSError(28, "No space left")
            real_write(path, data, **kwargs)
        with mock.patch.object(nrv_state, "atomic_write_bytes", side_effect=fail_target):
            with self.assertRaises(OSError):
                cgb.sync_grid_palette("light")
        self.assertNotEqual(active.read_bytes(), changed_src)
        active.write_bytes(b"user edit")
        cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), b"user edit")

    def test_pending_intent_retries_failure_before_backup_and_record(self) -> None:
        src = self.tmp / "rendered.png"
        src.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        target = self.cat_root / "GBA/grid/game.png"
        target.parent.mkdir(parents=True)
        original = make_png(33, 33)
        target.write_bytes(original)
        record = cgb._grid_record_path("GBA/grid/game.png")
        backup = self.bk_dir / "grid-orig/GBA/game.png"
        real_write = nrv_state.atomic_write_bytes
        def fail_record(path: Path, data: bytes, **kwargs: object) -> None:
            if path == record:
                raise OSError(28, "No space left")
            real_write(path, data, **kwargs)
        with mock.patch.object(nrv_state, "atomic_write_bytes", side_effect=fail_record):
            with self.assertRaises(OSError):
                cgb._install_grid_tile(src, target, "GBA", {})
        self.assertEqual(target.read_bytes(), original)
        self.assertFalse(backup.exists())
        def fail_backup(path: Path, data: bytes, **kwargs: object) -> None:
            if path == backup:
                raise OSError(28, "No space left")
            real_write(path, data, **kwargs)
        with mock.patch.object(nrv_state, "atomic_write_bytes", side_effect=fail_backup):
            with self.assertRaises(OSError):
                cgb._install_grid_tile(src, target, "GBA", {})
        self.assertEqual(target.read_bytes(), original)
        self.assertIsNotNone(cgb._grid_record("GBA/grid/game.png"))
        self.assertTrue(cgb._install_grid_tile(src, target, "GBA", {}))
        self.assertEqual(backup.read_bytes(), original)

    def test_two_failed_generated_writes_keep_verified_previous_content(self) -> None:
        src = self.tmp / "rendered.png"
        old = make_png(32, 32, {"NRV_Grid": "1"})
        src.write_bytes(old)
        target = self.cat_root / "GBA/grid_dark/game.png"
        managed: dict = {}
        self.assertTrue(cgb._install_grid_tile(src, target, "GBA", managed))
        real_write = nrv_state.atomic_write_bytes
        def fail_target(path: Path, data: bytes, **kwargs: object) -> None:
            if path == target:
                raise OSError(28, "No space left")
            real_write(path, data, **kwargs)
        with mock.patch.object(nrv_state, "atomic_write_bytes", side_effect=fail_target):
            for size in (33, 34):
                src.write_bytes(make_png(size, size, {"NRV_Grid": "1"}))
                with self.assertRaises(OSError):
                    cgb._install_grid_tile(src, target, "GBA", managed)
        self.assertEqual(target.read_bytes(), old)
        self.assertTrue(cgb._install_grid_tile(src, target, "GBA", managed))
        self.assertEqual(target.read_bytes(), src.read_bytes())

    def test_two_failed_personal_copy_writes_keep_verified_previous_content(self) -> None:
        dark = self.cat_root / "GBA/grid_dark/game.png"
        light = self.cat_root / "GBA/grid_light/game.png"
        active = self.cat_root / "GBA/grid/game.png"
        for path, data in ((dark, b"dark"), (light, b"light")):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        cgb.sync_grid_palette("light")
        real_write = nrv_state.atomic_write_bytes
        def fail_target(path: Path, data: bytes, **kwargs: object) -> None:
            if path == active:
                raise OSError(28, "No space left")
            real_write(path, data, **kwargs)
        with mock.patch.object(nrv_state, "atomic_write_bytes", side_effect=fail_target):
            for value in (b"dark-1", b"dark-2"):
                dark.write_bytes(value)
                with self.assertRaises(OSError):
                    cgb.sync_grid_palette("dark")
        self.assertEqual(active.read_bytes(), b"light")
        cgb.sync_grid_palette("dark")
        self.assertEqual(active.read_bytes(), b"dark-2")

    def test_all_personal_console_tiles_do_not_block_hybrid(self) -> None:
        (self.rom_sd1 / "NES").mkdir()
        managed: dict[str, str] = {}
        expected: dict[Path, bytes] = {}
        for sub in ("grid", "grid_dark", "grid_light"):
            for name in ("NES.png", "NES_focused.png", "default.png", "default_focused.png"):
                path = self.cat_root / "Folder" / sub / name
                path.parent.mkdir(parents=True, exist_ok=True)
                data = make_png(31, 31, {"Comment": sub + name})
                path.write_bytes(data)
                expected[path] = data
                managed[f"Folder/{sub}/{name}"] = "created"
        cgb._save_grid_managed(managed)
        with (mock.patch.object(cgb, "_magick_available", return_value=True),
              mock.patch.object(cgb, "atomic_magick", side_effect=self._fake_atomic_magick)):
            cgb.apply_mode("hybrid")
        self.assertEqual(self.grid_cfg.read_text(), "1")
        for path, data in expected.items():
            self.assertEqual(path.read_bytes(), data, str(path))

    def test_directory_creation_io_error_is_not_a_user_skip(self) -> None:
        src = self.tmp / "rendered.png"
        src.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        target = self.cat_root / "GBA/grid_dark/game.png"
        with mock.patch.object(nrv_state, "_safe_art_path", side_effect=OSError(28, "No space left")):
            with self.assertRaises(OSError):
                cgb._install_grid_tile(src, target, "GBA", {})
        self.assertFalse(target.exists())

    def test_moved_source_after_initial_personal_copy_stays_as_only_copy(self) -> None:
        dark = self.cat_root / "GBA/grid_dark/game.png"
        light = self.cat_root / "GBA/grid_light/game.png"
        active = self.cat_root / "GBA/grid/game.png"
        for path, data in ((dark, b"user-dark"), (light, b"user-light")):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        cgb.sync_grid_palette("dark")
        self.assertEqual(active.read_bytes(), b"user-dark")
        dark.replace(active)
        cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), b"user-dark")
        self.assertFalse(dark.exists())
        self.assertEqual(light.read_bytes(), b"user-light")

    def test_moved_personal_grid_is_not_replaced_after_successful_switch(self) -> None:
        dark = self.cat_root / "GBA/grid_dark/game.png"
        light = self.cat_root / "GBA/grid_light/game.png"
        active = self.cat_root / "GBA/grid/game.png"
        for path, data in ((dark, b"user-dark"), (light, b"user-light")):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        cgb.sync_grid_palette("dark")
        cgb.sync_grid_palette("light")
        self.assertNotIn("previous_sha256", cgb._grid_record("GBA/grid/game.png") or {})
        dark.replace(active)
        cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), b"user-dark")
        self.assertFalse(dark.exists())

    def test_moved_owned_sibling_is_not_replaced_during_palette_sync(self) -> None:
        dark_src, light_src = self.tmp / "dark.png", self.tmp / "light.png"
        dark_src.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        light_src.write_bytes(make_png(33, 33, {"NRV_Grid": "1"}))
        dark = self.cat_root / "GBA/grid_dark/game.png"
        light = self.cat_root / "GBA/grid_light/game.png"
        active = self.cat_root / "GBA/grid/game.png"
        managed: dict = {}
        for src, dst in ((dark_src, dark), (light_src, light), (dark_src, active)):
            self.assertTrue(cgb._install_grid_tile(src, dst, "GBA", managed))
        cgb._save_grid_managed(managed)
        cgb.sync_grid_palette("light")
        self.assertNotIn("previous_sha256", cgb._grid_record("GBA/grid/game.png") or {})
        dark.replace(active)
        cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), dark_src.read_bytes())
        self.assertFalse(dark.exists())

    def test_palette_walk_error_is_reported_after_other_systems(self) -> None:
        for system in ("GBA", "NES"):
            (self.cat_root / system / "grid_light").mkdir(parents=True)
        (self.cat_root / "NES/grid_light/game.png").write_bytes(b"personal")
        real_walk = os.walk
        def broken_walk(top: Path, **kwargs: object):
            if Path(top).parent.name == "GBA":
                callback = kwargs["onerror"]
                callback(OSError(5, "I/O error"))
                return iter(())
            return real_walk(top, **kwargs)
        with mock.patch.object(cgb.os, "walk", side_effect=broken_walk):
            with self.assertRaises(OSError):
                cgb.sync_grid_palette("light")
        self.assertEqual((self.cat_root / "NES/grid/game.png").read_bytes(), b"personal")

    def test_restore_verifies_active_before_removing_verified_sibling(self) -> None:
        dark_src, light_src = self.tmp / "dark.png", self.tmp / "light.png"
        dark_src.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        light_src.write_bytes(make_png(33, 33, {"NRV_Grid": "1"}))
        light = self.cat_root / "GBA/grid_light/game.png"
        active = self.cat_root / "GBA/grid/game.png"
        self.assertTrue(cgb._install_grid_tile(light_src, light, "GBA", {}))
        self.assertTrue(cgb._install_grid_tile(dark_src, active, "GBA", {}))
        active.write_bytes(light_src.read_bytes())
        records = self.bk_dir / ".grid-owned"
        real_iterdir = Path.iterdir
        def ordered(path: Path):
            if path == records:
                return iter([cgb._grid_record_path("GBA/grid_light/game.png"),
                             cgb._grid_record_path("GBA/grid/game.png")])
            return real_iterdir(path)
        with mock.patch.object(Path, "iterdir", ordered):
            self.assertTrue(cgb.restore_grids()["ok"])
        self.assertFalse(light.exists())
        self.assertFalse(active.exists())

    def test_mixed_personal_and_generated_palettes_switch_only_untouched_copy(self) -> None:
        dark = self.cat_root / "GBA/grid_dark/game.png"
        light = self.cat_root / "GBA/grid_light/game.png"
        active = self.cat_root / "GBA/grid/game.png"
        dark.parent.mkdir(parents=True)
        dark.write_bytes(b"personal dark")
        generated = self.tmp / "generated.png"
        generated.write_bytes(make_png(33, 33, {"NRV_Grid": "1"}))
        self.assertTrue(cgb._install_grid_tile(generated, light, "GBA", {}))
        cgb.sync_grid_palette("dark")
        self.assertEqual(active.read_bytes(), b"personal dark")
        cgb.sync_grid_palette("light")
        self.assertEqual(active.read_bytes(), generated.read_bytes())
        self.assertEqual(dark.read_bytes(), b"personal dark")
        self.assertEqual(light.read_bytes(), generated.read_bytes())
        active.write_bytes(b"user changed")
        cgb.sync_grid_palette("dark")
        self.assertEqual(active.read_bytes(), b"user changed")

    def test_personal_copy_noop_settles_record_after_failed_other_palette(self) -> None:
        dark = self.cat_root / "GBA/grid_dark/game.png"
        light = self.cat_root / "GBA/grid_light/game.png"
        active = self.cat_root / "GBA/grid/game.png"
        for path, data in ((dark, b"dark"), (light, b"light")):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        cgb.sync_grid_palette("light")
        real_write = nrv_state.atomic_write_bytes
        def fail_target(path: Path, data: bytes, **kwargs: object) -> None:
            if path == active:
                raise OSError(28, "No space left")
            real_write(path, data, **kwargs)
        with mock.patch.object(nrv_state, "atomic_write_bytes", side_effect=fail_target):
            with self.assertRaises(OSError):
                cgb.sync_grid_palette("dark")
        cgb.sync_grid_palette("light")
        record = cgb._grid_record("GBA/grid/game.png") or {}
        self.assertNotIn("previous_sha256", record)
        self.assertEqual(record.get("sha256"), cgb._grid_hash(active))
        cgb.sync_grid_palette("dark")
        self.assertEqual(active.read_bytes(), b"dark")

    def test_grid_record_survives_interrupted_manifest_write(self) -> None:
        src = self.tmp / "rendered.png"
        src.write_bytes(make_png(32, 32, {"NRV_Grid": "1"}))
        target = self.cat_root / "GBA/grid_dark/game.png"
        self.assertTrue(cgb._install_grid_tile(src, target, "GBA", {}))
        self.assertFalse((self.bk_dir / "grid_managed.json").exists())
        cgb.restore_grids()
        self.assertFalse(target.exists())

    def test_user_console_and_game_grid_art_backed_up_even_with_force_and_restored(self) -> None:
        (self.rom_sd1 / "NES").mkdir()
        # Pre-existing user console grid art (NO NRV_Grid tag)
        user_console_bytes = make_png(180, 220, {"Comment": "my-custom-nes-grid"})
        fg_dir = self.cat_root / "Folder/grid"
        fg_dir.mkdir(parents=True)
        (fg_dir / "NES.png").write_bytes(user_console_bytes)

        # Pre-existing user game grid art + box cover
        gba_box = self.cat_root / "GBA/box"
        gba_grid = self.cat_root / "GBA/grid"
        gba_box.mkdir(parents=True)
        gba_grid.mkdir(parents=True)
        (gba_box / "Metroid.png").write_bytes(make_png(300, 300))
        user_game_bytes = make_png(180, 220, {"Comment": "my-custom-metroid-grid"})
        (gba_grid / "Metroid.png").write_bytes(user_game_bytes)

        with mock.patch.object(cgb, "atomic_magick", side_effect=self._fake_atomic_magick):
            built_c = cgb.build_console_grids("640x480", force=True)
            self.assertGreater(built_c, 0)
            built_g = cgb.build_game_grids("640x480", force=True)
            self.assertEqual(built_g, 1)

        # Both user originals MUST be backed up despite force=True!
        self.assertEqual((self.bk_dir / "grid-orig/Folder/NES.png").read_bytes(), user_console_bytes)
        self.assertEqual((self.bk_dir / "grid-orig/GBA/Metroid.png").read_bytes(), user_game_bytes)
        # Newly created focused files MUST NOT be backed up as user originals
        self.assertFalse((self.bk_dir / "grid-orig/Folder/NES_focused.png").exists())
        self.assertFalse((self.bk_dir / "grid-orig/GBA/Metroid_focused.png").exists())
        # Active tiles are tagged NRV_Grid=1
        self.assertTrue(nrv_state.has_png_text(fg_dir / "NES.png", "NRV_Grid"))
        self.assertTrue(nrv_state.has_png_text(gba_grid / "Metroid.png", "NRV_Grid"))

        # Second build MUST NOT overwrite backups or treat our own NRV_Grid tile as user art!
        with mock.patch.object(cgb, "atomic_magick", side_effect=self._fake_atomic_magick):
            cgb.build_console_grids("640x480", force=True)
        self.assertEqual((self.bk_dir / "grid-orig/Folder/NES.png").read_bytes(), user_console_bytes)
        self.assertFalse((self.bk_dir / "grid-orig/Folder/NES_focused.png").exists())

        # Uninstall restore_grids() restores user originals and deletes ONLY Companion-created files
        rest = cgb.restore_grids()
        self.assertTrue(rest["ok"])
        self.assertEqual((fg_dir / "NES.png").read_bytes(), user_console_bytes)
        self.assertEqual((gba_grid / "Metroid.png").read_bytes(), user_game_bytes)
        self.assertFalse((fg_dir / "NES_focused.png").exists())
        self.assertFalse((gba_grid / "Metroid_focused.png").exists())

    def test_build_art_ops_sets_gravity_northwest_and_metrics_fallback(self) -> None:
        # 1280x720 framed card with NRV_Card tag WITHOUT explicit stage= parameter -> uses 1280x720 metrics.json!
        card_1280 = self.tmp / "card_1280.png"
        card_1280.write_bytes(make_png(1280, 720, {"NRV_Card": "v1"}))

        captured_cmds: list[list[str]] = []

        def _capture(cmd: list[str], out_png: Path, tag_grid: bool = True) -> bool:
            captured_cmds.append(cmd)
            return self._fake_atomic_magick(cmd, out_png, tag_grid=tag_grid)

        with mock.patch.object(cgb, "atomic_magick", side_effect=_capture):
            self.assertTrue(cgb.render_tile(card_1280, "GBA", "dark", "1280x720", True, True, self.tmp / "foc.png"))
            self.assertTrue(cgb.render_tile(card_1280, "GBA", "dark", "1280x720", False, True, self.tmp / "unfoc.png"))

        self.assertEqual(len(captured_cmds), 2)
        expected_stage = SPECS["1280x720"].carousel_metrics()["card_stage"]
        exp_geom = f"{expected_stage[2] - 20}x{expected_stage[3] - 20}+{expected_stage[0] + 10}+{expected_stage[1] + 10}"
        for cmd in captured_cmds:
            crop_idx = cmd.index("-crop")
            self.assertEqual(cmd[crop_idx - 2 : crop_idx], ["-gravity", "NorthWest"])
            self.assertEqual(cmd[crop_idx + 1], exp_geom)
        # Check tag_pt >= 12 on focused cmd
        foc_cmd = captured_cmds[0]
        pt_idx = foc_cmd.index("-pointsize")
        self.assertGreaterEqual(int(foc_cmd[pt_idx + 1]), 12)

    def test_unknown_console_folder_gets_fallback_card(self) -> None:
        (self.rom_sd1 / "MyHomebrew").mkdir()
        matched = cgb.discover_console_folders()
        self.assertIn("MyHomebrew", matched)
        self.assertIsNone(matched["MyHomebrew"])

        with mock.patch.object(cgb, "atomic_magick", side_effect=self._fake_atomic_magick):
            built = cgb.build_console_grids("640x480")
        self.assertGreater(built, 0)
        self.assertTrue((self.cat_root / "Folder/grid/MyHomebrew.png").is_file())
        self.assertTrue((self.cat_root / "Folder/grid/MyHomebrew_focused.png").is_file())

    def test_default_media_monogram_categories(self) -> None:
        # Video/media systems -> VID
        self.assertEqual(cgb._default_media_monogram("External - FFplay"), "VID")
        self.assertEqual(cgb._default_media_monogram("z_Movies"), "VID")
        self.assertEqual(cgb._default_media_monogram("Video"), "VID")
        self.assertEqual(cgb._default_media_monogram("Cinema"), "VID")
        # Audio systems -> AUD
        self.assertEqual(cgb._default_media_monogram("Music"), "AUD")
        self.assertEqual(cgb._default_media_monogram("Radio"), "AUD")
        # Document systems -> DOC
        self.assertEqual(cgb._default_media_monogram("E-Books"), "DOC")
        self.assertEqual(cgb._default_media_monogram("Comics"), "DOC")
        # Unknown names fall back to the folder monogram
        self.assertEqual(cgb._default_media_monogram("MyHomebrew"), "MYHO")
        self.assertEqual(cgb._default_media_monogram(""), "SYS")

    def test_folder_default_tiles_installed_and_restored(self) -> None:
        (self.rom_sd1 / "NES").mkdir()
        fallback_calls: list[tuple[str, str | None, str | None]] = []
        orig_render = cgb.render_unknown_console_tile

        def _spy(folder_name, mode, res, focused, out_png, label_override=None, monogram_override=None):
            fallback_calls.append((folder_name, label_override, monogram_override))
            return orig_render(
                folder_name, mode, res, focused, out_png,
                label_override=label_override, monogram_override=monogram_override,
            )

        with mock.patch.object(cgb, "render_unknown_console_tile", side_effect=_spy), mock.patch.object(
            cgb, "atomic_magick", side_effect=self._fake_atomic_magick
        ):
            built = cgb.build_console_grids("640x480")
        self.assertGreater(built, 0)
        # FOLDER/DIR badge tile rendered with explicit overrides for every palette
        self.assertIn(("Folder", "FOLDER", "DIR"), fallback_calls)

        fg = self.cat_root / "Folder"
        for sub in ("grid", "grid_dark", "grid_light"):
            for fname in ("default.png", "default_focused.png"):
                self.assertTrue((fg / sub / fname).is_file(), f"{sub}/{fname}")
        self.assertTrue(nrv_state.has_png_text(fg / "grid" / "default.png", cgb.NRV_GRID_KEY))

        # restore_grids() removes the fallback tiles cleanly (they are Companion-created)
        rest = cgb.restore_grids()
        self.assertTrue(rest["ok"])
        for sub in ("grid", "grid_dark", "grid_light"):
            for fname in ("default.png", "default_focused.png"):
                self.assertFalse((fg / sub / fname).exists(), f"{sub}/{fname}")

        # A ROM folder literally named 'default' suppresses the fallback tile (no collision)
        (self.rom_sd1 / "default").mkdir()
        fallback_calls.clear()
        with mock.patch.object(cgb, "render_unknown_console_tile", side_effect=_spy), mock.patch.object(
            cgb, "atomic_magick", side_effect=self._fake_atomic_magick
        ):
            cgb.build_console_grids("640x480")
        self.assertNotIn(("Folder", "FOLDER", "DIR"), fallback_calls)

    def test_game_grid_default_tiles_without_box_and_with_console_art(self) -> None:
        # 'External - FFplay': catalogue system with NO box/ at all -> media-monogram fallback tile
        (self.cat_root / "External - FFplay").mkdir()
        gba_box = self.cat_root / "GBA/box"
        gba_box.mkdir(parents=True)
        (gba_box / "Zelda.png").write_bytes(make_png(200, 200))
        # A 'default' stem cover must not collide with the installed fallback tile
        (gba_box / "default.png").write_bytes(make_png(150, 150))

        unk_calls: list[str | None] = []
        orig_unk = cgb.render_unknown_console_tile

        def _spy_unk(folder_name, mode, res, focused, out_png, label_override=None, monogram_override=None):
            unk_calls.append(monogram_override)
            return orig_unk(
                folder_name, mode, res, focused, out_png,
                label_override=label_override, monogram_override=monogram_override,
            )

        tile_calls: list[tuple[str, bool]] = []
        orig_tile = cgb.render_tile

        def _spy_tile(art_png, tag, mode, res, focused, is_game, out_png):
            tile_calls.append((str(art_png), is_game))
            return orig_tile(art_png, tag, mode, res, focused, is_game, out_png)

        with mock.patch.object(cgb, "render_unknown_console_tile", side_effect=_spy_unk), mock.patch.object(
            cgb, "render_tile", side_effect=_spy_tile
        ), mock.patch.object(cgb, "atomic_magick", side_effect=self._fake_atomic_magick):
            built = cgb.build_game_grids("640x480")

        # Zelda only counts as a game tile; fallback tiles are not counted
        self.assertEqual(built, 1)
        # 'External - FFplay' has no console art -> unknown tile with media monogram VID
        self.assertEqual(set(unk_calls), {"VID"})

        ff_sys = self.cat_root / "External - FFplay"
        for sub in ("grid", "grid_dark", "grid_light"):
            for fname in ("default.png", "default_focused.png"):
                self.assertTrue((ff_sys / sub / fname).is_file(), f"{sub}/{fname}")
        self.assertTrue(nrv_state.has_png_text(ff_sys / "grid" / "default.png", cgb.NRV_GRID_KEY))

        # GBA resolves to aid 'gba' -> default tile rendered from console art (is_game=False)
        self.assertIn((str(self.consoles_root / "gba.png"), False), tile_calls)
        gba_grid = self.cat_root / "GBA/grid"
        self.assertTrue((gba_grid / "default.png").is_file())
        self.assertTrue((gba_grid / "default_focused.png").is_file())

        # Fallback tiles are tracked in the game grid cache under the __default__ key
        cache_data = json.loads((self.bk_dir / "game_grid_cache.json").read_text(encoding="utf-8"))
        self.assertIn("External - FFplay|__default__|dark", cache_data["entries"])
        self.assertIn("GBA|__default__|dark", cache_data["entries"])

        rest = cgb.restore_grids()
        self.assertTrue(rest["ok"])
        for sub in ("grid", "grid_dark", "grid_light"):
            self.assertFalse((ff_sys / sub / "default.png").exists(), sub)
            self.assertFalse((self.cat_root / "GBA" / sub / "default.png").exists(), sub)

    def test_default_fallback_guards_case_collision_jpg_sibling_and_combined_builders(self) -> None:
        """Guards from opus-5.5 review:
        1) Combined build_console_grids + build_game_grids on the same CAT_ROOT preserves Folder/grid/default*.
        2) Case-insensitive 'Default' folder/stem does not collide with default.png on FAT/exFAT.
        3) Existing user .jpg grid art prevents installing default.png (which would shadow .jpg in muOS grid.c).
        4) Empty skeleton retro system dir without ROMs or box/ is skipped to keep first-run fast.
        """
        (self.rom_sd1 / "GBA").mkdir(parents=True)
        (self.rom_sd1 / "z_Movies").mkdir(parents=True)
        (self.cat_root / "External - FFplay").mkdir(parents=True)
        (self.cat_root / "Watara Supervision").mkdir(parents=True)  # empty skeleton -> skipped
        jpg_sys = self.cat_root / "Arcade"
        (jpg_sys / "box").mkdir(parents=True)
        (jpg_sys / "box/metal_slug.png").write_bytes(make_png(200, 200))
        (jpg_sys / "grid").mkdir(parents=True)
        (jpg_sys / "grid/metal_slug.jpg").write_bytes(b"\xff\xd8\xff\xe0fake-jpg")

        with mock.patch.object(cgb, "atomic_magick", side_effect=self._fake_atomic_magick):
            cgb.build_console_grids("640x480")
            folder_def_before = (self.cat_root / "Folder/grid/default.png").read_bytes()
            cgb.build_game_grids("640x480")

        # 1) Folder/grid/default.png untouched by build_game_grids
        self.assertEqual((self.cat_root / "Folder/grid/default.png").read_bytes(), folder_def_before)
        # 2) External - FFplay (VID) gets default.png, empty Watara Supervision skeleton skipped
        self.assertTrue((self.cat_root / "External - FFplay/grid/default.png").is_file())
        self.assertFalse((self.cat_root / "Watara Supervision/grid/default.png").exists())
        # 3) Arcade has metal_slug.jpg -> default.png NOT installed (never shadows user .jpg)
        self.assertFalse((jpg_sys / "grid/default.png").exists())

        # 4) Case-insensitive 'Default' folder skips Folder/grid/default.png
        (self.rom_sd1 / "Default").mkdir(parents=True)
        (self.cat_root / "Folder/grid/default.png").unlink()
        with mock.patch.object(cgb, "atomic_magick", side_effect=self._fake_atomic_magick):
            cgb.build_console_grids("640x480")
        self.assertTrue((self.cat_root / "Folder/grid/Default.png").is_file())

    def test_collision_detection_catches_focused_case_and_overlong_names(self) -> None:
        long_name = "A" * 235
        stems = ["Game", "Game_focused", "game", "Safe", long_name]
        accepted, skipped = cgb.detect_grid_name_collisions(stems)
        self.assertEqual(accepted, ["Game", "Safe"])
        self.assertIn("Game_focused", skipped)
        self.assertIn("game", skipped)
        self.assertIn(long_name, skipped)

    def test_apply_mode_safe_ordering_refuses_foreign_theme_missing_magick_and_zero_built(self) -> None:
        res_dir = make_res_dir(self.theme_root, "NeoRetro Dark")
        (self.rom_sd1 / "NES").mkdir()

        # 1. Foreign theme active -> refuses without touching anything
        self.theme_active.write_text("Moonlight", encoding="utf-8")
        with self.assertRaises(RuntimeError):
            cgb.apply_mode("hybrid")
        self.assertEqual(self.grid_cfg.read_text(encoding="utf-8"), "0")
        self.assert_layout(res_dir, LIST_INI, LIST_WALL)

        # 2. Missing magick -> fails before toggling visual/* or muxplore.ini
        self.theme_active.write_text("NeoRetro Dark", encoding="utf-8")
        with mock.patch.object(cgb, "_magick_available", return_value=False):
            with self.assertRaises(RuntimeError):
                cgb.apply_mode("hybrid")
        self.assertEqual(self.grid_cfg.read_text(encoding="utf-8"), "0")
        self.assertEqual(self.boxarthide_cfg.read_text(encoding="utf-8"), "0")
        self.assert_layout(res_dir, LIST_INI, LIST_WALL)

        # 3. Console grid build returns 0 when ROM folders exist -> fails before mutating anything
        with mock.patch.object(cgb, "_magick_available", return_value=True), mock.patch.object(
            cgb, "build_console_grids", return_value=0
        ):
            with self.assertRaises(RuntimeError):
                cgb.apply_mode("hybrid")
        self.assertEqual(self.grid_cfg.read_text(encoding="utf-8"), "0")
        self.assert_layout(res_dir, LIST_INI, LIST_WALL)

        # 4. Success activates visual flags, swaps layout, creates .nogrid
        with mock.patch.object(cgb, "_magick_available", return_value=True), mock.patch.object(
            cgb, "atomic_magick", side_effect=self._fake_atomic_magick
        ):
            cgb.apply_mode("hybrid")
        self.assertEqual(self.grid_cfg.read_text(encoding="utf-8"), "1")
        self.assertEqual(self.boxarthide_cfg.read_text(encoding="utf-8"), "1")
        self.assertEqual(self.placeholder_cfg.read_text(encoding="utf-8"), "0")
        self.assert_layout(res_dir, CAROUSEL_INI, CAROUSEL_WALL)
        self.assertTrue((self.rom_sd1 / "NES/.nogrid").is_file())

        # Switching back to List restores boxartplaceholder and swaps back to List
        cgb.apply_mode("list")
        self.assertEqual(self.grid_cfg.read_text(encoding="utf-8"), "0")
        self.assertEqual(self.placeholder_cfg.read_text(encoding="utf-8"), "1")
        self.assert_layout(res_dir, LIST_INI, LIST_WALL)
        self.assertFalse((self.rom_sd1 / "NES/.nogrid").exists())

    def test_upgrade_refresh_restores_only_stock_explore_pairs(self) -> None:
        dark = make_res_dir(self.theme_root, "NeoRetro Dark")
        light = make_res_dir(self.theme_root, "NeoRetro-Light")
        themes = [(dark.parent, "dark"), (light.parent, "light")]
        cfg = self.tmp / "config.env"

        def refresh() -> int:
            return cgb.refresh_explore_layout(themes, "640x480")

        with (mock.patch.object(nrv_state, "CONFIG_FILE", cfg),
              mock.patch.object(nrv_state, "explore_layout_warning", return_value=None) as warning):
            cfg.write_text("EXPLORE_MODE=hybrid")
            self.assertEqual(refresh(), 0)
            self.grid_cfg.write_text("1")
            warning.return_value = "Custom layout"
            self.assertEqual(refresh(), 0)
            warning.return_value = None
            self.theme_active.write_text("Other")
            self.assertEqual(refresh(), 0)
            self.theme_active.write_text("NeoRetro Dark")
            cfg.write_text("EXPLORE_MODE=list")
            self.assertEqual(refresh(), 0)
            cfg.write_text("EXPLORE_MODE=hybrid")
            (light / "scheme/muxplore.ini").write_text("custom")
            self.assertEqual(refresh(), 2)
            self.assertEqual((dark / "scheme/muxplore.ini").read_text(), CAROUSEL_INI)
            self.assertEqual((dark / "image/wall/muxplore.png").read_bytes(), CAROUSEL_WALL)
            self.assertEqual((light / "scheme/muxplore.ini").read_text(), "custom")
            self.assertEqual((light / "image/wall/muxplore.png").read_bytes(), LIST_WALL)
            self.assertEqual(refresh(), 0)
            cfg.write_text("EXPLORE_MODE=carousel")
            (light / "scheme/muxplore.ini").write_text(CAROUSEL_INI)
            self.assertEqual(refresh(), 1)
            self.assertEqual(refresh(), 0)
            target = dark / "scheme/muxplore_carousel.ini"
            target.unlink()
            target.symlink_to(light / "scheme/muxplore_carousel.ini")
            (dark / "image/wall/muxplore.png").write_bytes(LIST_WALL)
            self.assertEqual(refresh(), 0)

    def test_swap_explore_layout_atomic_advances_mtime_and_skips_identical(self) -> None:
        res_dir = make_res_dir(self.theme_root, "NeoRetro Dark")
        zip_epoch = 315532800
        for rel in (
            "scheme/muxplore.ini",
            "scheme/muxplore_list.ini",
            "scheme/muxplore_carousel.ini",
            "image/wall/muxplore.png",
            "image/wall/muxplore_list.png",
            "image/wall/muxplore_carousel.png",
        ):
            os.utime(res_dir / rel, (zip_epoch, zip_epoch))

        cgb.swap_explore_layout(True)
        m1 = int((res_dir / "scheme/muxplore.ini").stat().st_mtime)
        self.assertGreaterEqual(m1, zip_epoch + 2)

        # Repeat swap with identical content -> skipped, mtime does NOT drift!
        changed = cgb.swap_explore_layout(True)
        self.assertEqual(changed, 0)
        self.assertEqual(int((res_dir / "scheme/muxplore.ini").stat().st_mtime), m1)

        # Swap back to List -> rewrites and advances mtime by >= 2s
        cgb.swap_explore_layout(False)
        m2 = int((res_dir / "scheme/muxplore.ini").stat().st_mtime)
        self.assertGreaterEqual(m2, m1 + 2)

    def test_user_replaced_managed_marker_survives_mode_switch(self) -> None:
        system = self.rom_sd1 / "GBA"
        system.mkdir()
        cgb.manage_nogrid(True)
        marker = system / ".nogrid"
        marker.write_bytes(b"")
        cgb.manage_nogrid(False)
        self.assertTrue(marker.is_file())
        self.assertNotIn(str(marker), cgb._read_nogrid_manifest())

    def test_manage_nogrid_nested_subdirs_user_marker_and_unmounted_sd2(self) -> None:
        self.rom_sd2.mkdir(parents=True)
        (self.rom_sd1 / "PS/RPG/Disc1").mkdir(parents=True)
        (self.rom_sd1 / "PS/.git").mkdir(parents=True)
        (self.rom_sd1 / "GBA").mkdir()
        # User pre-existing .nogrid in GBA
        (self.rom_sd1 / "GBA/.nogrid").write_text("user-owned\n", encoding="utf-8")
        (self.rom_sd2 / "SNES").mkdir()

        res = cgb.manage_nogrid(True)
        self.assertEqual(res["created"], 4)  # PS, PS/RPG, PS/RPG/Disc1, SNES
        self.assertEqual((self.rom_sd1 / "PS/.nogrid").read_text(encoding="utf-8"), cgb.NOGRID_MARKER)
        self.assertEqual((self.rom_sd1 / "PS/RPG/.nogrid").read_text(encoding="utf-8"), cgb.NOGRID_MARKER)
        self.assertEqual((self.rom_sd1 / "PS/RPG/Disc1/.nogrid").read_text(encoding="utf-8"), cgb.NOGRID_MARKER)
        self.assertFalse((self.rom_sd1 / "PS/.git/.nogrid").exists())
        # User's .nogrid was NOT overwritten
        self.assertEqual((self.rom_sd1 / "GBA/.nogrid").read_text(encoding="utf-8"), "user-owned\n")

        # Simulate SD2 unmounted before switching to Full Carousel (manage_nogrid(False))
        sd2_backup = self.tmp / "sdcard_unmounted"
        self.rom_sd2.rename(sd2_backup)

        res_off = cgb.manage_nogrid(False)
        self.assertEqual(res_off["removed"], 3)
        self.assertEqual(res_off["preserved_unmounted"], 1)
        # Manifest STILL remembers SD2's SNES/.nogrid!
        manifest_lines = (self.bk_dir / "nogrid_manifest.txt").read_text(encoding="utf-8").splitlines()
        self.assertIn(str(self.rom_sd2 / "SNES/.nogrid"), manifest_lines)
        # User's GBA/.nogrid untouched
        self.assertTrue((self.rom_sd1 / "GBA/.nogrid").is_file())

        # Remount SD2 -> manage_nogrid(False) cleans up the remembered SD2 marker!
        sd2_backup.rename(self.rom_sd2)
        res_off2 = cgb.manage_nogrid(False)
        self.assertEqual(res_off2["removed"], 1)
        self.assertFalse((self.rom_sd2 / "SNES/.nogrid").exists())
        self.assertFalse((self.bk_dir / "nogrid_manifest.txt").exists())

        # Status & repair report unknown user .nogrid without deleting unless requested
        st = cgb.status_report()
        self.assertEqual(st["unknown_nogrid_count"], 1)
        rep1 = cgb.repair_explore(clean_unknown_nogrid=False)
        self.assertEqual(rep1["removed_unknown_nogrid"], 0)
        self.assertTrue((self.rom_sd1 / "GBA/.nogrid").is_file())
        rep2 = cgb.repair_explore(clean_unknown_nogrid=True)
        self.assertEqual(rep2["removed_unknown_nogrid"], 1)
        self.assertFalse((self.rom_sd1 / "GBA/.nogrid").exists())

    def test_game_grid_cache_invalidation_rescrape_and_active_only(self) -> None:
        gba_box = self.cat_root / "GBA/box"
        gba_box.mkdir(parents=True)
        cover = gba_box / "Zelda.png"
        cover.write_bytes(make_png(200, 200))

        render_calls: list[tuple[str, str, bool]] = []

        def _spy_render(art_png, tag, mode, res, focused, is_game, out_png):
            render_calls.append((str(art_png), mode, focused))
            return self._fake_atomic_magick([], out_png, tag_grid=True)

        with mock.patch.object(cgb, "render_tile", side_effect=_spy_render):
            # Active-only renders ONLY dark palette (2 calls each: <default> fallback tile + Zelda game tile)
            n1 = cgb.build_game_grids("640x480", active_only=True)
            self.assertEqual(n1, 1)
            self.assertEqual(len(render_calls), 4)
            self.assertTrue(all(m == "dark" for _s, m, _f in render_calls))

            # Repeat without change -> cache HIT (0 new renders!)
            n2 = cgb.build_game_grids("640x480", active_only=True)
            self.assertEqual(n2, 1)
            self.assertEqual(len(render_calls), 4)

            # Resolution change -> cache MISS (default + Zelda re-rendered)
            n3 = cgb.build_game_grids("1280x720", active_only=True)
            self.assertEqual(n3, 1)
            self.assertEqual(len(render_calls), 8)

            # Freshly re-scraped cover in box/ newer than old raw backup in game-box/ -> uses box/ cover!
            raw_bk = self.bk_dir / "game-box/GBA/Zelda.png"
            raw_bk.parent.mkdir(parents=True)
            raw_bk.write_bytes(make_png(100, 100))
            os.utime(raw_bk, (1000, 1000))
            cover.write_bytes(make_png(250, 250))
            os.utime(cover, (2000, 2000))

            n4 = cgb.build_game_grids("1280x720", active_only=True)
            self.assertEqual(n4, 1)
            self.assertEqual(len(render_calls), 10)
            self.assertEqual(render_calls[-1][0], str(cover))

    def test_neocd_aliases_resolve_in_carousel_and_matcher(self) -> None:
        import smart_folder_matcher as sfm

        for name in ("neo cd", "NEOCD", "NEO CD", "Neo Geo CD", "SNK Neo Geo CD", "neogeocd", "NGCD"):
            self.assertEqual(cgb.resolve_aid(name), "neocd", name)
            self.assertEqual(sfm.resolve_aid(name), "neocd", name)
        self.assertIn("neocd", cgb.CONSOLE_TAGS)

    def test_inhibit_idle_sleep_zeros_and_restores_on_normal_and_error_exit(self) -> None:
        pdir = self.bk_dir.parent / "power"
        pdir.mkdir()
        (pdir / "idle_display").write_text("120", encoding="utf-8")
        (pdir / "idle_sleep").write_text("300", encoding="utf-8")
        (pdir / "shutdown").write_text("600", encoding="utf-8")
        bp = self.bk_dir / nrv_state.SLEEP_BACKUP_NAME

        with nrv_state.inhibit_idle_sleep(pdir, bp) as active:
            self.assertTrue(active)
            self.assertTrue(bp.is_file())
            self.assertEqual((pdir / "idle_display").read_text(encoding="utf-8"), "0")
            self.assertEqual((pdir / "idle_sleep").read_text(encoding="utf-8"), "0")
            self.assertEqual((pdir / "shutdown").read_text(encoding="utf-8"), "0")

        self.assertFalse(bp.exists())
        self.assertEqual((pdir / "idle_display").read_text(encoding="utf-8"), "120")
        self.assertEqual((pdir / "idle_sleep").read_text(encoding="utf-8"), "300")
        self.assertEqual((pdir / "shutdown").read_text(encoding="utf-8"), "600")

        with self.assertRaises(RuntimeError):
            with nrv_state.inhibit_idle_sleep(pdir, bp) as active:
                self.assertTrue(active)
                self.assertEqual((pdir / "idle_sleep").read_text(encoding="utf-8"), "0")
                raise RuntimeError("simulated cancel")

        self.assertFalse(bp.exists())
        self.assertEqual((pdir / "idle_sleep").read_text(encoding="utf-8"), "300")

    def test_inhibit_idle_sleep_recovers_after_crash_and_preserves_original_backup(self) -> None:
        pdir = self.bk_dir.parent / "power_crash"
        pdir.mkdir()
        (pdir / "idle_display").write_text("0", encoding="utf-8")
        (pdir / "idle_sleep").write_text("0", encoding="utf-8")
        (pdir / "shutdown").write_text("0", encoding="utf-8")
        self.bk_dir.mkdir(parents=True, exist_ok=True)
        bp = self.bk_dir / "crash_sleep_backup.json"
        bp.write_text('{"idle_display": "120", "idle_sleep": "300", "shutdown": "600"}\n', encoding="utf-8")

        with nrv_state.inhibit_idle_sleep(pdir, bp) as active:
            self.assertTrue(active)
            self.assertEqual((pdir / "idle_sleep").read_text(encoding="utf-8"), "0")

        self.assertFalse(bp.exists())
        self.assertEqual((pdir / "idle_display").read_text(encoding="utf-8"), "120")
        self.assertEqual((pdir / "idle_sleep").read_text(encoding="utf-8"), "300")
        self.assertEqual((pdir / "shutdown").read_text(encoding="utf-8"), "600")

        # Direct restore_idle_sleep recovery (e.g. on next boot or --status)
        (pdir / "idle_sleep").write_text("0", encoding="utf-8")
        bp.write_text('{"idle_sleep": "300"}\n', encoding="utf-8")
        self.assertTrue(nrv_state.restore_idle_sleep(pdir, bp))
        self.assertFalse(bp.exists())
        self.assertEqual((pdir / "idle_sleep").read_text(encoding="utf-8"), "300")

    def test_inhibit_idle_sleep_skips_when_already_zero_or_symlink(self) -> None:
        pdir = self.bk_dir.parent / "power_zero"
        pdir.mkdir()
        (pdir / "idle_display").write_text("0", encoding="utf-8")
        (pdir / "idle_sleep").write_text("0", encoding="utf-8")
        bp = self.bk_dir / "zero_sleep_backup.json"
        with nrv_state.inhibit_idle_sleep(pdir, bp) as active:
            self.assertFalse(active)
            self.assertFalse(bp.exists())

        sym_dir = self.bk_dir.parent / "power_sym"
        sym_dir.symlink_to(pdir)
        with nrv_state.inhibit_idle_sleep(sym_dir, bp) as active:
            self.assertFalse(active)
            self.assertFalse(bp.exists())

    def test_hyphenated_muxthm_theme_names_recognized(self) -> None:
        # Installing NeoRetro-Dark.muxthm / NeoRetro-Light.muxthm sets hyphenated names in muOS.
        for name, expected in (
            ("NeoRetro Dark", "dark"),
            ("NeoRetro-Dark", "dark"),
            ("NeoRetro Light", "light"),
            ("NeoRetro-Light", "light"),
            ("neoretro-light", "light"),
        ):
            self.assertTrue(nrv_state.is_neoretro_theme(name))
            self.assertEqual(nrv_state.neoretro_theme_mode(name), expected)
        for foreign in ("muOS Default", "NeoRetro Custom", "", None):
            self.assertFalse(nrv_state.is_neoretro_theme(foreign))
            self.assertIsNone(nrv_state.neoretro_theme_mode(foreign))


if __name__ == "__main__":
    unittest.main()
