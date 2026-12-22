#!/usr/bin/env python3
"""Unit tests for companion/boxart_geometry.py against muOS 2606.0 box art placement."""

from __future__ import annotations

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "companion"))
sys.path.insert(0, str(REPO_ROOT / "tools"))

import boxart_geometry as bg  # noqa: E402
import nrv_state  # noqa: E402
from layout_spec import SPECS  # noqa: E402

# config/visual defaults in MustardOS/internal at tag 2606.0_Andromeda
STOCK = {"boxart": 1, "boxartalign": 6, "boxartscale": 0, "boxartpadding": 15}
STOCK_PAD_DIV_INDEX = 3
PAD_DIVS = (50, 100, 200, 400, 600, 800)
# common/config/config.c fallbacks when a config/visual file is missing
FALLBACK = {"boxart": 0, "boxartalign": 0, "boxartscale": 100, "boxartpadding": 15}
OFF_MODES = (4, 5, 8, 99)
RIGHT_PANE_TARGET = {"boxart": 0, "boxartalign": 8, "boxartscale": 47, "boxartpadding": 12}


def box_art_shown(layout: dict[str, int | None]) -> bool:
    """Mirror the `config.visual.box_art < 4` gate muOS 2606.0 puts on every box art refresh."""
    mode = layout.get("boxart")
    return (FALLBACK["boxart"] if mode is None else mode) < 4


def place_image(
    spec, img_w: int, img_h: int, layout: dict[str, int | None], pad_div_index: int
) -> tuple[int, int, int, int, float]:
    """Return (x, y, width, height, zoom) of box art as muOS 2606.0 draws it on screen."""
    cfg = {key: FALLBACK[key] if layout.get(key) is None else layout[key] for key in FALLBACK}
    fullscreen = cfg["boxart"] in (bg.MODE_FULLSCREEN_BEHIND, bg.MODE_FULLSCREEN_FRONT)
    panel_y = 0 if fullscreen else spec.hdr_h + 2
    box_h = spec.h if fullscreen else spec.h - spec.hdr_h - spec.ftr_h - 4
    max_w = spec.w * cfg["boxartscale"] // 100 if cfg["boxartscale"] > 0 else 0
    padding = cfg["boxartpadding"]
    pad = box_h * padding // PAD_DIVS[pad_div_index] if padding > 0 else 0

    zoom = 1.0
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
    return obj_x + pad, panel_y + obj_y + pad, img_w, img_h, zoom


def with_plan(layout: dict[str, int | None]) -> dict[str, int | None]:
    return {**layout, **bg.plan_changes(layout)}


class MuosPlacementTest(unittest.TestCase):
    def test_v3_cards_render_one_to_one_and_clear_list_on_all_five_resolutions(self) -> None:
        for spec in SPECS.values():
            left_x1 = spec.left_box[2]
            for label, layout in (
                ("stock_standalone", dict(STOCK)),
                ("companion_planned", with_plan(dict(STOCK))),
            ):
                with self.subTest(res=spec.name, mode=label):
                    x, y, w, h, zoom = place_image(spec, spec.card_w, spec.card_h, layout, STOCK_PAD_DIV_INDEX)
                    self.assertAlmostEqual(zoom, 1.0, places=3)
                    self.assertEqual((w, h), (spec.card_w, spec.card_h))
                    self.assertGreater(x, left_x1)
                    self.assertLessEqual(x + w, spec.w)
                    self.assertGreaterEqual(y, spec.hdr_h)
                    self.assertLessEqual(y + h, spec.h - spec.ftr_h)

    def test_raw_covers_never_stretch_fullscreen_across_scales_and_sizes(self) -> None:
        cover_sizes = ((160, 144), (240, 240), (320, 240), (500, 700), (640, 480))
        init_scales = (0, 45, 47, 50, 100, None)
        for spec in SPECS.values():
            left_x1 = spec.left_box[2]
            for init_scale in init_scales:
                layout = {"boxart": 2, "boxartalign": 9, "boxartscale": init_scale, "boxartpadding": 0}
                planned = with_plan(layout)
                self.assertEqual(planned, RIGHT_PANE_TARGET)
                for cw, ch in cover_sizes:
                    with self.subTest(res=spec.name, init_scale=init_scale, cover=(cw, ch)):
                        x, y, w, h, _z = place_image(spec, cw, ch, planned, STOCK_PAD_DIV_INDEX)
                        # Must stay strictly in right pane and clear of header/footer
                        self.assertGreater(x, left_x1)
                        self.assertLessEqual(x + w, spec.w)
                        self.assertGreaterEqual(y, spec.hdr_h)
                        self.assertLessEqual(y + h, spec.h - spec.ftr_h)
                        self.assertLessEqual(w, spec.card_w)

    def test_v3_cards_clear_list_across_all_pad_divs_and_resolutions(self) -> None:
        for spec in SPECS.values():
            left_x1 = spec.left_box[2]
            for pad_div_idx, pad_div in enumerate(PAD_DIVS):
                planned = {**STOCK, **bg.plan_changes(dict(STOCK), pad_div=pad_div)}
                with self.subTest(res=spec.name, pad_div=pad_div):
                    self.assertEqual(planned["boxartpadding"], bg.padding_for_div(pad_div))
                    x, y, w, h, zoom = place_image(spec, spec.card_w, spec.card_h, planned, pad_div_idx)
                    self.assertAlmostEqual(zoom, 1.0, places=3)
                    self.assertEqual((w, h), (spec.card_w, spec.card_h))
                    self.assertGreater(x, left_x1)
                    self.assertLessEqual(x + w, spec.w)
                    self.assertGreaterEqual(y, spec.hdr_h)
                    self.assertLessEqual(y + h, spec.h - spec.ftr_h)

    def test_plan_never_turns_box_art_on_or_off(self) -> None:
        for mode in (None, 0, 1, 2, 3, *OFF_MODES):
            layout = {**STOCK, "boxart": mode}
            with self.subTest(boxart=mode):
                self.assertEqual(box_art_shown(with_plan(layout)), box_art_shown(layout))


class PlanChangesTest(unittest.TestCase):
    def test_stock_and_legacy_fullscreen_plan_to_right_pane_target(self) -> None:
        self.assertEqual(
            bg.plan_changes(dict(STOCK)),
            {"boxart": 0, "boxartalign": 8, "boxartscale": 47, "boxartpadding": 12},
        )
        legacy = {"boxart": 2, "boxartalign": 8, "boxartscale": 100, "boxartpadding": 0}
        self.assertTrue(bg.is_legacy_fullscreen_state(legacy))
        self.assertEqual(bg.plan_changes(legacy), {"boxart": 0, "boxartscale": 47, "boxartpadding": 12})
        self.assertEqual(bg.plan_changes(dict(RIGHT_PANE_TARGET)), {})
        self.assertFalse(bg.is_legacy_fullscreen_state(dict(RIGHT_PANE_TARGET)))

    def test_is_legacy_fullscreen_state_cases(self) -> None:
        self.assertTrue(bg.is_legacy_fullscreen_state({"boxart": 2, "boxartalign": 8, "boxartscale": 0, "boxartpadding": 0}))
        self.assertTrue(bg.is_legacy_fullscreen_state({"boxart": 3, "boxartalign": 8, "boxartscale": None, "boxartpadding": 15}))
        self.assertFalse(bg.is_legacy_fullscreen_state({"boxart": 0, "boxartalign": 8, "boxartscale": 47, "boxartpadding": 12}))
        self.assertFalse(bg.is_legacy_fullscreen_state({"boxart": 1, "boxartalign": 6, "boxartscale": 0, "boxartpadding": 15}))

    def test_every_off_value_stays(self) -> None:
        for mode in OFF_MODES:
            with self.subTest(boxart=mode):
                self.assertTrue(bg.box_art_off(mode))
                self.assertEqual(bg.plan_changes({**STOCK, "boxart": mode, "boxartscale": 45}), {})
        for mode in (None, 0, 1, 2, 3):
            with self.subTest(boxart=mode):
                self.assertFalse(bg.box_art_off(mode))


class StateAndApplyRestoreTest(unittest.TestCase):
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

    def test_read_value_state_distinguishes_all_five_states(self) -> None:
        self.assertEqual(bg.read_value_state(self.visual, "boxart"), ("ok", 1))
        self.assertEqual(bg.read_value_state(self.visual, "nonexistent"), ("missing", None))

        (self.visual / "bad").write_text("not-an-int", encoding="utf-8")
        self.assertEqual(bg.read_value_state(self.visual, "bad"), ("invalid", None))

        (self.visual / "empty").write_text("  \n", encoding="utf-8")
        self.assertEqual(bg.read_value_state(self.visual, "empty"), ("invalid", None))

        outside = self.visual.parent / "outside"
        outside.write_text("1", encoding="utf-8")
        (self.visual / "sym").symlink_to(outside)
        self.assertEqual(bg.read_value_state(self.visual, "sym"), ("symlink", None))

        (self.visual / "adir").mkdir()
        self.assertEqual(bg.read_value_state(self.visual, "adir"), ("unreadable", None))

    def test_unknown_boxart_state_refuses_to_modify_and_never_claims_fits(self) -> None:
        for kind in ("invalid", "symlink", "unreadable"):
            with self.subTest(kind=kind):
                for p in list(self.visual.iterdir()):
                    if p.is_symlink() or p.is_file():
                        p.unlink()
                    else:
                        p.rmdir()
                for key, value in STOCK.items():
                    (self.visual / key).write_text(str(value), encoding="utf-8")

                boxart_p = self.visual / "boxart"
                boxart_p.unlink()
                if kind == "invalid":
                    boxart_p.write_text("corrupt", encoding="utf-8")
                elif kind == "symlink":
                    ext = self.visual.parent / f"ext_{kind}"
                    ext.write_text("1", encoding="utf-8")
                    boxart_p.symlink_to(ext)
                elif kind == "unreadable":
                    boxart_p.mkdir()

                res = bg.apply_detailed(self.visual, self.backup)
                self.assertFalse(res["ok"])
                self.assertEqual(res["status"], "unknown_boxart")
                self.assertEqual(res["applied"], {})
                self.assertEqual(self.read(self.visual / "boxartpadding"), "15")

                buf = io.StringIO()
                with mock.patch.object(bg, "VISUAL_DIR", self.visual), mock.patch.object(bg, "BK_DIR", self.backup):
                    with redirect_stdout(buf):
                        rc = bg.main(["--apply"])
                self.assertEqual(rc, 1)
                self.assertNotIn("already fits", buf.getvalue().lower())
                self.assertIn("skipped", buf.getvalue().lower())

    def test_apply_refuses_target_write_when_backup_is_symlink(self) -> None:
        self.backup.mkdir(parents=True)
        outside = self.visual.parent / "outside_bk"
        outside.write_text("evil", encoding="utf-8")
        (self.backup / "boxartpadding.orig").symlink_to(outside)

        res = bg.apply_detailed(self.visual, self.backup)
        self.assertFalse(res["ok"])
        self.assertEqual(res["skipped"].get("boxartpadding"), "backup_failed")
        self.assertEqual(self.read(self.visual / "boxartpadding"), "15")
        self.assertEqual(self.read(outside), "evil")

    def test_apply_keeps_first_backup_for_uninstall(self) -> None:
        self.assertEqual(
            bg.apply(self.visual, self.backup),
            {"boxart": 0, "boxartalign": 8, "boxartscale": 47, "boxartpadding": 12},
        )
        for key, value in (("boxart", "0"), ("boxartalign", "8"), ("boxartscale", "47"), ("boxartpadding", "12")):
            self.assertEqual(self.read(self.visual / key), value)
        for key, value in (("boxart", "1"), ("boxartalign", "6"), ("boxartscale", "0"), ("boxartpadding", "15")):
            self.assertEqual(self.read(self.backup / f"{key}.orig"), value)

        (self.visual / "boxartpadding").write_text("20", encoding="utf-8")
        self.assertEqual(bg.apply(self.visual, self.backup), {"boxartpadding": 12})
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

        self.assertEqual(bg.apply(self.visual, self.backup), {"boxart": 0, "boxartalign": 8, "boxartscale": 47})
        self.assertEqual(self.read(outside), "15")

    def test_three_way_restore_deletes_absent_and_preserves_user_edits(self) -> None:
        (self.visual / "boxartalign").unlink()

        applied = bg.apply(self.visual, self.backup)
        self.assertEqual(applied, {"boxart": 0, "boxartalign": 8, "boxartscale": 47, "boxartpadding": 12})
        self.assertTrue((self.backup / "boxartalign.absent").is_file())
        ov = nrv_state.get_visual_override(self.backup, "boxartalign")
        self.assertEqual(ov, {"orig": nrv_state.ABSENT_SENTINEL, "applied": 8})

        (self.visual / "boxartpadding").write_text("5", encoding="utf-8")

        rest = bg.restore(self.visual, self.backup)
        self.assertTrue(rest["ok"])
        self.assertEqual(self.read(self.visual / "boxart"), "1")
        self.assertEqual(self.read(self.visual / "boxartscale"), "0")
        self.assertFalse((self.visual / "boxartalign").exists())
        self.assertEqual(rest["removed"], ["boxartalign"])
        self.assertEqual(self.read(self.visual / "boxartpadding"), "5")
        self.assertEqual(rest["preserved"], {"boxartpadding": 5})

    def test_restore_handles_legacy_orig_without_state_json(self) -> None:
        self.backup.mkdir(parents=True)
        (self.backup / "boxart.orig").write_text("1", encoding="utf-8")
        (self.visual / "boxart").write_text("2", encoding="utf-8")

        rest = bg.restore(self.visual, self.backup)
        self.assertTrue(rest["ok"])
        self.assertEqual(self.read(self.visual / "boxart"), "1")
        self.assertFalse((self.backup / "boxart.orig").exists())

    def test_v121_to_v130_upgrade_preserves_pre_neoretro_orig_on_restore(self) -> None:
        # Simulate user originally having boxart=1, upgraded to v1.2.1 (boxart=2), then v1.3.0 (boxart=0)
        nrv_state.record_visual_override(self.backup, "boxart", orig=1, applied=2)
        (self.visual / "boxart").write_text("2", encoding="utf-8")
        res = bg.apply_detailed(self.visual, self.backup)
        self.assertTrue(res["ok"])
        self.assertEqual(self.read(self.visual / "boxart"), "0")
        self.assertEqual(nrv_state.get_visual_override(self.backup, "boxart"), {"orig": 1, "applied": 0})
        rest = bg.restore(self.visual, self.backup)
        self.assertTrue(rest["ok"])
        self.assertEqual(self.read(self.visual / "boxart"), "1")


class Jacaranda2601CompatTest(unittest.TestCase):
    """muOS 2601.x Jacaranda has no boxartscale/boxartpadding — only boxart + boxartalign."""

    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.visual = self.root / "visual"
        self.visual.mkdir()
        self.backup = self.root / "backup"
        self.version = self.root / "version"

    def test_is_legacy_2601_build_reads_release_code(self) -> None:
        self.version.write_text("2601.0_JACARANDA\n", encoding="utf-8")
        self.assertTrue(bg.is_legacy_2601_build(self.version))
        self.version.write_text("2601.1_FUNKY_JACARANDA\n", encoding="utf-8")
        self.assertTrue(bg.is_legacy_2601_build(self.version))
        self.version.write_text("2606.0_ANDROMEDA\n", encoding="utf-8")
        self.assertFalse(bg.is_legacy_2601_build(self.version))
        self.version.write_text("2612_SUPERNOVA\n", encoding="utf-8")
        self.assertFalse(bg.is_legacy_2601_build(self.version))
        self.version.write_text("2612_SUPERNOVA-2025\n", encoding="utf-8")
        self.assertFalse(bg.is_legacy_2601_build(self.version))
        self.assertEqual(nrv_state.read_muos_version_code(self.version), 2612)
        self.version.write_text("muOS 2601.1_FUNKY_JACARANDA-dev\n", encoding="utf-8")
        self.assertTrue(bg.is_legacy_2601_build(self.version))
        self.assertEqual(nrv_state.read_muos_version_code(self.version), 2601)
        self.assertFalse(bg.is_legacy_2601_build(self.root / "missing"))

    def test_plan_changes_legacy_2601_writes_only_boxart_and_align(self) -> None:
        current = {"boxart": 2, "boxartalign": 6, "boxartscale": 100, "boxartpadding": 0}
        self.assertEqual(bg.plan_changes(current, legacy_2601=True), {"boxart": 0, "boxartalign": 8})
        self.assertEqual(bg.plan_changes({**current, "boxart": 0, "boxartalign": 8}, legacy_2601=True), {})

    def test_apply_detailed_2601_variants_never_create_2606_keys(self) -> None:
        for idx, text in enumerate(("2601.0_JACARANDA\n", "2601.1_FUNKY_JACARANDA\n")):
            with self.subTest(version=text.strip()):
                self.version.write_text(text, encoding="utf-8")
                vis = self.root / f"visual_{idx}"
                vis.mkdir()
                (vis / "boxart").write_text("2", encoding="utf-8")
                (vis / "boxartalign").write_text("6", encoding="utf-8")
                res = bg.apply_detailed(vis, self.root / f"bk_{idx}", version_file=self.version)
                self.assertTrue(res["ok"])
                self.assertTrue(res["legacy_2601"])
                self.assertEqual(res["applied"], {"boxart": 0, "boxartalign": 8})
                self.assertEqual((vis / "boxart").read_text(encoding="utf-8"), "0")
                self.assertEqual((vis / "boxartalign").read_text(encoding="utf-8"), "8")
                self.assertFalse((vis / "boxartscale").exists())
                self.assertFalse((vis / "boxartpadding").exists())

    def test_andromeda_and_missing_version_keep_four_key_behavior(self) -> None:
        self.version.write_text("2606.0_ANDROMEDA\n", encoding="utf-8")
        self.assertFalse(bg.is_legacy_2601_build(self.version))
        vis = self.root / "visual_andromeda"
        vis.mkdir()
        for key, value in STOCK.items():
            (vis / key).write_text(str(value), encoding="utf-8")
        res = bg.apply_detailed(vis, self.root / "bk_andromeda", version_file=self.version)
        self.assertTrue(res["ok"])
        self.assertFalse(res["legacy_2601"])
        self.assertEqual(
            res["applied"],
            {"boxart": 0, "boxartalign": 8, "boxartscale": 47, "boxartpadding": 12},
        )

    def test_upgrade_from_2601_to_2606_on_same_sd_restores_all_four_keys(self) -> None:
        self.version.write_text("2601.1_FUNKY_JACARANDA\n", encoding="utf-8")
        (self.visual / "boxart").write_text("1", encoding="utf-8")
        (self.visual / "boxartalign").write_text("6", encoding="utf-8")

        res = bg.apply_detailed(self.visual, self.backup, version_file=self.version)
        self.assertTrue(res["ok"])
        self.assertTrue(res["legacy_2601"])
        self.assertEqual(res["applied"], {"boxart": 0, "boxartalign": 8})

        # Simulate OS upgrade to 2606.0: stock visual gains boxartscale/boxartpadding.
        self.version.write_text("2606.0_ANDROMEDA\n", encoding="utf-8")
        (self.visual / "boxartscale").write_text("0", encoding="utf-8")
        (self.visual / "boxartpadding").write_text("15", encoding="utf-8")

        res = bg.apply_detailed(self.visual, self.backup, version_file=self.version)
        self.assertTrue(res["ok"])
        self.assertFalse(res["legacy_2601"])
        self.assertEqual(res["applied"], {"boxartscale": 47, "boxartpadding": 12})

        rest = bg.restore(self.visual, self.backup)
        self.assertTrue(rest["ok"])
        self.assertEqual((self.visual / "boxart").read_text(encoding="utf-8"), "1")
        self.assertEqual((self.visual / "boxartalign").read_text(encoding="utf-8"), "6")
        self.assertEqual((self.visual / "boxartscale").read_text(encoding="utf-8"), "0")
        self.assertEqual((self.visual / "boxartpadding").read_text(encoding="utf-8"), "15")


if __name__ == "__main__":
    unittest.main()
