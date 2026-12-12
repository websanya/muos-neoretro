#!/usr/bin/env python3
"""Unit tests for companion/boxart_geometry.py against muOS 2606.0 box art placement."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "companion"))
sys.path.insert(0, str(REPO_ROOT / "tools"))

import boxart_geometry as bg  # noqa: E402
from layout_spec import SPECS  # noqa: E402

# config/visual defaults in MustardOS/internal at tag 2606.0_Andromeda
STOCK = {"boxart": 1, "boxartalign": 6, "boxartscale": 0, "boxartpadding": 15}
STOCK_PAD_DIV_INDEX = 3
PAD_DIVS = (50, 100, 200, 400, 600, 800)
# common/config/config.c fallbacks when a config/visual file is missing
FALLBACK = {"boxart": 0, "boxartalign": 0, "boxartscale": 100, "boxartpadding": 15}
# boxart values muOS 2606.0 hides box art for: the menu's Disabled (4), hand edits, and the 8
# that module/muxplore.c, muxcollect.c, muxhistory.c, muxsearch.c, and muxactivity.c still check
OFF_MODES = (4, 5, 8, 99)


def box_art_shown(layout: dict[str, int | None]) -> bool:
    """Mirror the `config.visual.box_art < 4` gate muOS 2606.0 puts on every box art refresh."""
    mode = layout.get("boxart")
    return (FALLBACK["boxart"] if mode is None else mode) < 4


def place_image(spec, img_w: int, img_h: int, layout: dict[str, int | None], pad_div_index: int) -> tuple[int, int, int, int]:
    """Return (x, y, width, height) of box art as muOS 2606.0 draws it on screen.

    Mirrors adjust_box_art(), resolve_box_art_geometry(), and resolve_box_art_padding() in
    module/muxshare.c, update_image_inner() in common/ui/image.c, and LVGL 8 alignment of the
    padded LV_SIZE_CONTENT image inside ui_pnl_box. NeoRetro sets IMAGE_LIST_PAD_* to 0, so only
    the user padding applies.
    """
    cfg = {key: FALLBACK[key] if layout.get(key) is None else layout[key] for key in FALLBACK}
    fullscreen = cfg["boxart"] in (bg.MODE_FULLSCREEN_BEHIND, bg.MODE_FULLSCREEN_FRONT)
    panel_y = 0 if fullscreen else spec.hdr_h + 2
    box_h = spec.h if fullscreen else spec.h - spec.hdr_h - spec.ftr_h - 4
    max_w = spec.w * cfg["boxartscale"] // 100 if cfg["boxartscale"] > 0 else 0
    padding = cfg["boxartpadding"]
    pad = box_h * padding // PAD_DIVS[pad_div_index] if padding > 0 else 0

    if max_w > 0:
        zoom = min(max_w / img_w, box_h / img_h)
        img_w, img_h = int(img_w * zoom), int(img_h * zoom)

    obj_w, obj_h = img_w + 2 * pad, img_h + 2 * pad
    mid_x, right_x = spec.w // 2 - obj_w // 2, spec.w - obj_w
    mid_y, bottom_y = box_h // 2 - obj_h // 2, box_h - obj_h
    obj_x, obj_y = {
        0: (0, 0),
        1: (0, 0),
        2: (mid_x, 0),
        3: (right_x, 0),
        4: (0, bottom_y),
        5: (mid_x, bottom_y),
        6: (right_x, bottom_y),
        7: (0, mid_y),
        8: (right_x, mid_y),
        9: (mid_x, mid_y),
    }[cfg["boxartalign"]]
    return obj_x + pad, panel_y + obj_y + pad, img_w, img_h


def with_plan(layout: dict[str, int | None]) -> dict[str, int | None]:
    return {**layout, **bg.plan_changes(layout)}


class MuosPlacementTest(unittest.TestCase):
    def test_stock_layout_shifts_cards_like_issue_2(self) -> None:
        spec = SPECS["640x480"]
        self.assertEqual(place_image(spec, spec.w, spec.h, STOCK, STOCK_PAD_DIV_INDEX), (-15, -53, 640, 480))

    def test_planned_layout_draws_cards_one_to_one(self) -> None:
        user_layouts = [
            dict(STOCK),
            {"boxart": 0, "boxartalign": 3, "boxartscale": 45, "boxartpadding": 30},
            {"boxart": 1, "boxartalign": 8, "boxartscale": 100, "boxartpadding": 15},
            {"boxart": 3, "boxartalign": 1, "boxartscale": 0, "boxartpadding": 0},
            {"boxart": 2, "boxartalign": 9, "boxartscale": 75, "boxartpadding": 100},
            {"boxart": None, "boxartalign": None, "boxartscale": None, "boxartpadding": None},
        ]
        for spec in SPECS.values():
            for layout in user_layouts:
                final = with_plan(layout)
                for pad_div_index in range(len(PAD_DIVS)):
                    with self.subTest(res=spec.name, layout=layout, div=pad_div_index):
                        self.assertEqual(
                            place_image(spec, spec.w, spec.h, final, pad_div_index), (0, 0, spec.w, spec.h)
                        )

    def test_unframed_cover_stays_right_of_the_list(self) -> None:
        spec = SPECS["640x480"]
        x, y, w, h = place_image(spec, 300, 400, with_plan(dict(STOCK)), STOCK_PAD_DIV_INDEX)
        self.assertGreaterEqual(x, spec.w // 2)
        self.assertLessEqual(x + w, spec.w)
        self.assertGreaterEqual(y, spec.hdr_h)
        self.assertLessEqual(y + h, spec.h - spec.ftr_h)

    def test_plan_never_turns_box_art_on_or_off(self) -> None:
        for mode in (None, 0, 1, 2, 3, *OFF_MODES):
            layout = {**STOCK, "boxart": mode}
            with self.subTest(boxart=mode):
                self.assertEqual(box_art_shown(with_plan(layout)), box_art_shown(layout))


class PlanChangesTest(unittest.TestCase):
    def test_stock_layout_plan(self) -> None:
        self.assertEqual(bg.plan_changes(dict(STOCK)), {"boxart": 2, "boxartalign": 8, "boxartpadding": 0})

    def test_disabled_and_compatible_layouts_stay(self) -> None:
        self.assertEqual(bg.plan_changes({**STOCK, "boxart": 4}), {})
        self.assertEqual(bg.plan_changes({"boxart": 3, "boxartalign": 9, "boxartscale": 0, "boxartpadding": 15}), {})
        self.assertEqual(bg.plan_changes({"boxart": 2, "boxartalign": 6, "boxartscale": 100, "boxartpadding": 0}), {})

    def test_every_off_value_stays(self) -> None:
        for mode in OFF_MODES:
            with self.subTest(boxart=mode):
                self.assertTrue(bg.box_art_off(mode))
                self.assertEqual(bg.plan_changes({**STOCK, "boxart": mode, "boxartscale": 45}), {})
        for mode in (None, 0, 1, 2, 3):
            with self.subTest(boxart=mode):
                self.assertFalse(bg.box_art_off(mode))

    def test_downscaling_is_lifted_to_fit(self) -> None:
        layout = {"boxart": 2, "boxartalign": 9, "boxartscale": 45, "boxartpadding": 15}
        self.assertEqual(bg.plan_changes(layout), {"boxartscale": 100})


class ApplyTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.visual = Path(tmp.name) / "visual"
        self.backup = Path(tmp.name) / "backup"
        self.visual.mkdir()
        for key, value in STOCK.items():
            (self.visual / key).write_text(str(value), encoding="utf-8")

    def read(self, path: Path) -> str:
        return path.read_text(encoding="utf-8")

    def test_apply_keeps_first_backup_for_uninstall(self) -> None:
        self.assertEqual(bg.apply(self.visual, self.backup), {"boxart": 2, "boxartalign": 8, "boxartpadding": 0})
        for key, value in (("boxart", "2"), ("boxartalign", "8"), ("boxartpadding", "0"), ("boxartscale", "0")):
            self.assertEqual(self.read(self.visual / key), value)
        for key, value in (("boxart", "1"), ("boxartalign", "6"), ("boxartpadding", "15")):
            self.assertEqual(self.read(self.backup / f"{key}.orig"), value)
        self.assertFalse((self.backup / "boxartscale.orig").exists())

        (self.visual / "boxartpadding").write_text("20", encoding="utf-8")
        self.assertEqual(bg.apply(self.visual, self.backup), {"boxartpadding": 0})
        self.assertEqual(self.read(self.backup / "boxartpadding.orig"), "15")

    def test_apply_leaves_box_art_off(self) -> None:
        (self.visual / "boxart").write_text("8", encoding="utf-8")

        self.assertEqual(bg.apply(self.visual, self.backup), {})
        self.assertEqual(self.read(self.visual / "boxart"), "8")
        self.assertEqual(self.read(self.visual / "boxartpadding"), "15")
        self.assertFalse(self.backup.exists())

    def test_apply_never_writes_through_symlinks(self) -> None:
        outside = self.visual.parent / "outside"
        outside.write_text("15", encoding="utf-8")
        (self.visual / "boxartpadding").unlink()
        (self.visual / "boxartpadding").symlink_to(outside)

        self.assertEqual(bg.apply(self.visual, self.backup), {"boxart": 2, "boxartalign": 8})
        self.assertEqual(self.read(outside), "15")


if __name__ == "__main__":
    unittest.main()
