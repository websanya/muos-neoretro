#!/usr/bin/env python3
"""Real ImageMagick pixel-level centering & bounds tests for v1.3.0 v3 right-pane cards."""

from __future__ import annotations

import contextlib
import io
import json
import os
import shutil
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "companion"))
sys.path.insert(0, str(REPO_ROOT / "tools"))
import bulk_game_framer as bgf  # noqa: E402
from layout_spec import SPECS  # noqa: E402

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = None  # type: ignore[assignment]
    ImageDraw = None  # type: ignore[assignment]


class PixelGeometryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.magick_bin = shutil.which("magick") or shutil.which("convert")
        if not cls.magick_bin or Image is None:
            if os.environ.get("REQUIRE_PIXEL_TESTS") == "1":
                raise AssertionError(
                    f"REQUIRE_PIXEL_TESTS=1 but missing dependencies: magick={cls.magick_bin!r}, PIL={Image!r}"
                )
            raise unittest.SkipTest("ImageMagick (magick/convert) or Pillow not installed locally")

    def _write_v3_template(self, root: Path) -> tuple[Path, dict]:
        cm = SPECS["640x480"].card_metrics()
        cm["card_version"] = "v3"
        cm["themes"] = {
            "dark": {"ink": "#FFFFFF", "muted": "#AAAAAA", "hdr_bg": "#2D264C"},
            "light": {"ink": "#241D2E", "muted": "#5C526E", "hdr_bg": "#EAE2D3"},
        }
        tdir = root / "templates" / "640x480"
        tdir.mkdir(parents=True, exist_ok=True)
        for mode in ("dark", "light"):
            shell = Image.new("RGBA", (cm["card_w"], cm["card_h"]), (0, 0, 0, 0))
            ImageDraw.Draw(shell, "RGBA").rounded_rectangle(
                cm["card"], radius=cm["radius"], fill=(24, 20, 40, 250) if mode == "dark" else (255, 255, 255, 252)
            )
            shell.save(tdir / f"shell_{mode}.png")
        (tdir / "metrics.json").write_text(json.dumps(cm), encoding="utf-8")
        return tdir, cm

    def test_framed_covers_are_centered_and_bounded_for_three_aspect_ratios(self) -> None:
        marker_rgb = (255, 0, 255)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _tdir, cm = self._write_v3_template(root)
            stage = cm["stage"]
            sw, sh = cm["stage_w"], cm["stage_h"]
            pad = max(10, round(12 * cm["scale_min"]))
            inner_x0, inner_y0 = stage[0] + pad, stage[1] + pad
            inner_x1, inner_y1 = inner_x0 + (sw - 2 * pad) - 1, inner_y0 + (sh - 2 * pad) - 1
            fonts_dir = REPO_ROOT / "fonts"

            for label, size in (
                ("square_300x300", (300, 300)),
                ("tall_200x320", (200, 320)),
                ("wide_360x180", (360, 180)),
            ):
                with self.subTest(case=label, size=size):
                    raw_p = root / f"{label}.png"
                    out_p = root / f"{label}_framed.png"
                    cover = Image.new("RGBA", size, (*marker_rgb, 255))
                    px_c = cover.load()
                    w_c, h_c = size
                    for x in range(w_c):
                        px_c[x, 0] = (20, 20, 20, 255)
                        px_c[x, h_c - 1] = (20, 20, 20, 255)
                    for y in range(h_c):
                        px_c[0, y] = (20, 20, 20, 255)
                        px_c[w_c - 1, y] = (20, 20, 20, 255)
                    cover.save(raw_p)

                    with (
                        mock.patch.object(bgf, "MAGICK", self.magick_bin),
                        mock.patch.object(bgf, "TPL_ROOT", root / "templates"),
                        mock.patch.object(bgf, "FONTS_DIR", fonts_dir),
                    ):
                        ok = bgf.frame_one(raw_p, "Test System", "dark", "640x480", out_p)

                    self.assertTrue(ok, f"frame_one failed for {label}")
                    with Image.open(out_p).convert("RGBA") as img:
                        self.assertEqual(img.size, (cm["card_w"], cm["card_h"]))
                        px = img.load()
                        xs: list[int] = []
                        ys: list[int] = []
                        for y in range(img.height):
                            for x in range(img.width):
                                r, g, b, a = px[x, y]
                                if a > 200 and r > 220 and g < 35 and b > 220:
                                    xs.append(x)
                                    ys.append(y)

                    self.assertTrue(xs and ys, f"No cover pixels found for {label}")
                    min_x, max_x = min(xs), max(xs)
                    min_y, max_y = min(ys), max(ys)

                    self.assertGreaterEqual(min_x, inner_x0 - 1)
                    self.assertLessEqual(max_x, inner_x1 + 1)
                    self.assertGreaterEqual(min_y, inner_y0 - 1)
                    self.assertLessEqual(max_y, inner_y1 + 1)
                    self.assertLessEqual(abs((min_x - inner_x0) - (inner_x1 - max_x)), 2)
                    self.assertLessEqual(abs((min_y - inner_y0) - (inner_y1 - max_y)), 2)

    def test_real_imagemagick_v3_idempotent_untagged_and_migrate_legacy(self) -> None:
        fonts_dir = REPO_ROOT / "fonts"
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _tdir, cm = self._write_v3_template(root)
            st = cm["stage"]
            expected_tag = f"v3;stage={st[0]},{st[1]},{cm['stage_w']},{cm['stage_h']}"

            cat = root / "catalogue"
            box = cat / "Atari Lynx" / "box"
            box.mkdir(parents=True)
            bk_root = root / "backup"
            cover_p = box / "S.T.U.N. Runner.png"

            raw_img = Image.new("RGBA", (240, 240), (220, 40, 120, 255))
            raw_img.save(cover_p)
            raw_bytes = cover_p.read_bytes()

            active_theme = root / "active"
            active_theme.write_text("NeoRetro-Light\n", encoding="utf-8")
            sw_file = root / "screen_w"
            sh_file = root / "screen_h"
            sw_file.write_text("640\n", encoding="utf-8")
            sh_file.write_text("480\n", encoding="utf-8")

            def _run_main(*argv: str) -> str:
                buf = io.StringIO()
                bgf._FRAMED_CACHE.clear()
                with (
                    mock.patch.object(bgf, "MAGICK", self.magick_bin),
                    mock.patch.object(bgf, "TPL_ROOT", root / "templates"),
                    mock.patch.object(bgf, "FONTS_DIR", fonts_dir),
                    mock.patch.object(bgf, "CAT_ROOT", cat),
                    mock.patch.object(bgf, "BACKUP_ROOT", bk_root),
                    mock.patch.object(bgf, "SCREEN_W", sw_file),
                    mock.patch.object(bgf, "SCREEN_H", sh_file),
                    mock.patch.object(bgf.nrv_state, "THEME_ACTIVE_DEFAULT", active_theme),
                    mock.patch.object(bgf.nrv_state, "BK_DIR", root / "nrv_bk"),
                    mock.patch.object(
                        bgf.nrv_state, "inhibit_idle_sleep", side_effect=lambda: contextlib.nullcontext()
                    ),
                    mock.patch.object(sys, "argv", ["bulk_game_framer.py", *argv]),
                    contextlib.redirect_stdout(buf),
                ):
                    bgf.main()
                return buf.getvalue()

            # Run 1: frames raw cover to v3 (300x372) and backs up raw cover
            _run_main("--system", "Atari Lynx")
            first_bytes = cover_p.read_bytes()
            self.assertNotEqual(first_bytes, raw_bytes)
            self.assertEqual(bgf.read_nrv_tag(cover_p), expected_tag)
            with Image.open(cover_p) as cim:
                self.assertEqual(cim.size, (300, 372))
            bk_file = bk_root / "Atari Lynx" / "S.T.U.N. Runner.png"
            self.assertEqual(bk_file.read_bytes(), raw_bytes)
            self.assertEqual(_run_main("--list").strip(), "")

            # Run 2: idempotent
            _run_main("--system", "Atari Lynx")
            self.assertEqual(cover_p.read_bytes(), first_bytes)

            # Run 3: delete backup -> still untouched, backup NOT seeded
            bk_file.unlink()
            self.assertEqual(_run_main("--list").strip(), "")
            _run_main("--system", "Atari Lynx")
            self.assertEqual(cover_p.read_bytes(), first_bytes)
            self.assertFalse(bk_file.exists())

            # Strip tEXt/zTXt chunks -> untagged v3 structural probe detects it
            stripped = root / "stripped_v3.png"
            out_chunks = [b"\x89PNG\r\n\x1a\n"]
            pos = 8
            while pos + 8 <= len(first_bytes):
                clen, ctype = struct.unpack(">I4s", first_bytes[pos : pos + 8])
                end = pos + 12 + clen
                if ctype not in (b"tEXt", b"zTXt"):
                    out_chunks.append(first_bytes[pos:end])
                pos = end
                if ctype == b"IEND":
                    break
            stripped.write_bytes(b"".join(out_chunks))
            self.assertIsNone(bgf.read_nrv_tag(stripped))

            # Raw 300x372 cover & raw 640x480 Scrappy-like white cover must return False
            raw_card_sz = root / "raw_300x372.png"
            Image.new("RGBA", (300, 372), (240, 240, 240, 255)).save(raw_card_sz)
            scrappy_white = root / "scrappy_white.png"
            sw_img = Image.new("RGBA", (640, 480), (0, 0, 0, 0))
            for y in range(40, 440):
                for x in range(320, 630):
                    sw_img.putpixel((x, y), (255, 255, 255, 255))
            sw_img.save(scrappy_white)

            with (
                mock.patch.object(bgf, "MAGICK", self.magick_bin),
                mock.patch.object(bgf, "TPL_ROOT", root / "templates"),
            ):
                self.assertTrue(bgf.is_right_pane_vitrine_card(stripped))
                self.assertFalse(bgf.is_right_pane_vitrine_card(raw_card_sz))
                self.assertFalse(bgf.is_fullscreen_vitrine_card(scrappy_white))

            # --migrate-legacy upgrades a tagged v2 640x480 card from clean raw backup to v3 (300x372)
            leg_dir = cat / "LegacySys" / "box"
            leg_dir.mkdir(parents=True)
            leg_bk = bk_root / "LegacySys"
            leg_bk.mkdir(parents=True)
            leg_card = leg_dir / "Game.png"
            Image.new("RGBA", (640, 480), (0, 0, 0, 0)).save(leg_card)
            bgf.nrv_state.inject_png_text(leg_card, "NRV_Card", "v2;stage=332,91,287,262")
            raw_img.save(leg_bk / "Game.png")

            mig_out = _run_main("--migrate-legacy")
            self.assertIn("migrated 1/1", mig_out)
            self.assertEqual(bgf.read_nrv_tag(leg_card), expected_tag)
            with Image.open(leg_card) as mim:
                self.assertEqual(mim.size, (300, 372))


if __name__ == "__main__":
    unittest.main()
