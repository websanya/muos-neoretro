#!/usr/bin/env python3
"""Real ImageMagick pixel-level centering & bounds tests for bulk_game_framer.py.

Renders three synthetic game covers (300x300 Skraper square, 200x320 tall box,
360x180 wide cover) through real ImageMagick and asserts that the rendered cover
pixels are centered within +/-2 px of the inner stage box with zero overflow.

Set REQUIRE_PIXEL_TESTS=1 in CI to fail if ImageMagick or Pillow is unavailable.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "companion"))
import bulk_game_framer as bgf  # noqa: E402

try:
    from PIL import Image
except ImportError:
    Image = None  # type: ignore[assignment]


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

    def test_framed_covers_are_centered_and_bounded_for_three_aspect_ratios(self) -> None:
        # Bright magenta marker color that cannot appear in shell or stage border.
        marker_rgb = (255, 0, 255)
        stage = [336, 80, 623, 339]  # inclusive x0, y0, x1, y1 -> 288x260
        sw, sh = 288, 260
        pad = 12  # max(10, round(12 * 1.0))
        inner_x0, inner_y0 = stage[0] + pad, stage[1] + pad
        inner_x1, inner_y1 = inner_x0 + (sw - 2 * pad) - 1, inner_y0 + (sh - 2 * pad) - 1

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            tdir = root / "templates" / "640x480"
            tdir.mkdir(parents=True)
            # Transparent 640x480 shell
            Image.new("RGBA", (640, 480), (0, 0, 0, 0)).save(tdir / "shell_dark.png")
            (tdir / "metrics.json").write_text(
                json.dumps(
                    {
                        "h": 480,
                        "scale_min": 1.0,
                        "hdr_bar": [336, 48, 623, 72],
                        "hdr_bar_r": 4,
                        "stage": stage,
                        "stage_w": sw,
                        "stage_h": sh,
                        "stage_r": 6,
                        "font_hdr": 12,
                        "font_title": 16,
                        "font_mono": 11,
                        "text_x": 344,
                        "line1_y": 370,
                        "line2_y": 392,
                        "themes": {"dark": {"ink": "#FFFFFF", "muted": "#AAAAAA"}},
                    }
                ),
                encoding="utf-8",
            )

            fonts_dir = REPO_ROOT / "fonts"
            self.assertTrue(
                (fonts_dir / "IBMPlexSans-Bold.ttf").is_file(),
                f"Expected bundled fonts in {fonts_dir}",
            )

            for label, size in (
                ("square_300x300", (300, 300)),
                ("tall_200x320", (200, 320)),
                ("wide_360x180", (360, 180)),
            ):
                with self.subTest(case=label, size=size):
                    raw_p = root / f"{label}.png"
                    out_p = root / f"{label}_framed.png"
                    # Add a 2px distinct border around the magenta fill so ImageMagick -trim
                    # preserves the exact cover aspect ratio (a 100% uniform image trims to 1x1).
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

                    # Zero overflow outside the inner padded stage box.
                    self.assertGreaterEqual(min_x, inner_x0 - 1, f"{label} overflowed left edge")
                    self.assertLessEqual(max_x, inner_x1 + 1, f"{label} overflowed right edge")
                    self.assertGreaterEqual(min_y, inner_y0 - 1, f"{label} overflowed top edge")
                    self.assertLessEqual(max_y, inner_y1 + 1, f"{label} overflowed bottom edge")

                    # Symmetric horizontal and vertical centering inside inner stage (+/-2 px tolerance).
                    left_gap = min_x - inner_x0
                    right_gap = inner_x1 - max_x
                    top_gap = min_y - inner_y0
                    bottom_gap = inner_y1 - max_y
                    self.assertLessEqual(
                        abs(left_gap - right_gap),
                        2,
                        f"{label} horizontally off-center: left_gap={left_gap}, right_gap={right_gap}",
                    )
                    self.assertLessEqual(
                        abs(top_gap - bottom_gap),
                        2,
                        f"{label} vertically off-center: top_gap={top_gap}, bottom_gap={bottom_gap}",
                    )


if __name__ == "__main__":
    unittest.main()
