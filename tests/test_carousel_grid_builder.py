#!/usr/bin/env python3
"""Unit tests for the Explore View Mode layout swap in companion/carousel_grid_builder.py."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "companion"))

import carousel_grid_builder as cgb  # noqa: E402

LIST_INI = "[grid]\nCOLUMN_COUNT = 0\nROW_COUNT = 0\n"
CAROUSEL_INI = "[grid]\nNAVIGATION_TYPE = 0\nCOLUMN_COUNT = 3\nROW_COUNT = 1\n"
LIST_WALL = b"list-wall"
CAROUSEL_WALL = b"carousel-wall"


def make_res_dir(theme_root: Path, theme: str, res: str = "640x480", with_sources: bool = True) -> Path:
    """Lay out <theme>/<res> the way the .muxthm installs it: List files active by default."""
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


class ExploreLayoutSwapTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.theme_root = self.tmp / "theme"
        self.grid_cfg = self.tmp / "config/visual/gridmodecontent"
        self.boxarthide_cfg = self.tmp / "config/visual/boxarthide"
        self.placeholder_cfg = self.tmp / "config/visual/boxartplaceholder"
        self.grid_cfg.parent.mkdir(parents=True)
        self.grid_cfg.write_text("0", encoding="utf-8")
        self.boxarthide_cfg.write_text("0", encoding="utf-8")
        self.placeholder_cfg.write_text("1", encoding="utf-8")
        self.bk_dir = self.tmp / "backup"
        for name, value in (
            ("THEME_ROOT", self.theme_root),
            ("GRID_CFG", self.grid_cfg),
            ("BOXARTHIDE_CFG", self.boxarthide_cfg),
            ("BOXARTPLACEHOLDER_CFG", self.placeholder_cfg),
            ("BK_DIR", self.bk_dir),
            ("NOGRID_MANIFEST", self.bk_dir / "nogrid_manifest.txt"),
        ):
            patcher = mock.patch.object(cgb, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def assert_layout(self, res_dir: Path, scheme: str, wall: bytes) -> None:
        self.assertEqual((res_dir / "scheme/muxplore.ini").read_text(encoding="utf-8"), scheme)
        self.assertEqual((res_dir / "image/wall/muxplore.png").read_bytes(), wall)

    def test_carousel_and_list_swap_scheme_with_wall_in_every_theme(self) -> None:
        dark = make_res_dir(self.theme_root, "NeoRetro Dark")
        light = make_res_dir(self.theme_root, "NeoRetro Light", res="1280x720")

        cgb.swap_explore_layout(True)
        for res_dir in (dark, light):
            self.assert_layout(res_dir, CAROUSEL_INI, CAROUSEL_WALL)

        cgb.swap_explore_layout(False)
        for res_dir in (dark, light):
            self.assert_layout(res_dir, LIST_INI, LIST_WALL)

    def test_apply_mode_switches_grid_scheme_and_grid_config(self) -> None:
        res_dir = make_res_dir(self.theme_root, "NeoRetro Dark")
        with mock.patch.object(cgb, "build_console_grids", return_value=0), mock.patch.object(
            cgb, "build_game_grids", return_value=0
        ):
            cgb.apply_mode("carousel")
            self.assert_layout(res_dir, CAROUSEL_INI, CAROUSEL_WALL)
            self.assertEqual(self.grid_cfg.read_text(encoding="utf-8"), "1")

            cgb.apply_mode("list")
            self.assert_layout(res_dir, LIST_INI, LIST_WALL)
            self.assertEqual(self.grid_cfg.read_text(encoding="utf-8"), "0")

    def test_boxarthide_backed_up_and_enabled_in_carousel_modes_only(self) -> None:
        make_res_dir(self.theme_root, "NeoRetro Dark")
        with mock.patch.object(cgb, "build_console_grids", return_value=0), mock.patch.object(
            cgb, "build_game_grids", return_value=0
        ):
            # List mode leaves boxarthide untouched and creates no backup
            cgb.apply_mode("list")
            self.assertEqual(self.boxarthide_cfg.read_text(encoding="utf-8"), "0")
            self.assertFalse((self.bk_dir / "boxarthide.orig").exists())

            # Hybrid backs up existing boxarthide once and forces "1"
            cgb.apply_mode("hybrid")
            self.assertEqual(self.boxarthide_cfg.read_text(encoding="utf-8"), "1")
            self.assertEqual((self.bk_dir / "boxarthide.orig").read_text(encoding="utf-8"), "0")

            # Carousel preserves the original backup even if boxarthide changed meanwhile
            self.boxarthide_cfg.write_text("0", encoding="utf-8")
            cgb.apply_mode("carousel")
            self.assertEqual(self.boxarthide_cfg.read_text(encoding="utf-8"), "1")
            self.assertEqual((self.bk_dir / "boxarthide.orig").read_text(encoding="utf-8"), "0")

            # Switching back to List keeps boxarthide as is
            self.boxarthide_cfg.write_text("0", encoding="utf-8")
            cgb.apply_mode("list")
            self.assertEqual(self.boxarthide_cfg.read_text(encoding="utf-8"), "0")

    def test_boxartplaceholder_disabled_in_carousel_and_restored_in_list(self) -> None:
        make_res_dir(self.theme_root, "NeoRetro Dark")
        with mock.patch.object(cgb, "build_console_grids", return_value=0), mock.patch.object(
            cgb, "build_game_grids", return_value=0
        ):
            cgb.apply_mode("hybrid")
            self.assertEqual(self.placeholder_cfg.read_text(encoding="utf-8"), "0")
            self.assertEqual((self.bk_dir / "boxartplaceholder.orig").read_text(encoding="utf-8"), "1")

            cgb.apply_mode("list")
            self.assertEqual(self.placeholder_cfg.read_text(encoding="utf-8"), "1")
            self.assertFalse((self.bk_dir / "boxartplaceholder.orig").exists())

    def test_swap_explore_layout_advances_mtime_for_muos_ini_cache(self) -> None:
        res_dir = make_res_dir(self.theme_root, "NeoRetro Dark")
        zip_epoch = 315532800  # 1980-01-01 fixed archive mtime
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

        cgb.swap_explore_layout(False)
        m2 = int((res_dir / "scheme/muxplore.ini").stat().st_mtime)
        self.assertGreaterEqual(m2, m1 + 2)

    def test_theme_without_scheme_sources_keeps_its_scheme(self) -> None:
        res_dir = make_res_dir(self.theme_root, "NeoRetro Dark", with_sources=False)
        cgb.swap_explore_layout(True)
        self.assert_layout(res_dir, LIST_INI, LIST_WALL)

    def test_symlinked_scheme_is_never_written_through(self) -> None:
        res_dir = make_res_dir(self.theme_root, "NeoRetro Dark")
        outside = self.tmp / "outside.ini"
        outside.write_text("untouched", encoding="utf-8")
        (res_dir / "scheme/muxplore.ini").unlink()
        (res_dir / "scheme/muxplore.ini").symlink_to(outside)

        cgb.swap_explore_layout(True)

        self.assertEqual(outside.read_text(encoding="utf-8"), "untouched")
        self.assertEqual((res_dir / "image/wall/muxplore.png").read_bytes(), CAROUSEL_WALL)


if __name__ == "__main__":
    unittest.main()
