"""Static splash-screen indicator tests (NeoRetro muOS theme).

RED on origin/main: the old renderer draws fake segmented progress bars and
a fake 5/5 battery bar inside the lower indicator band, so one scanline
carries multiple accent-colored runs and/or a single run far wider than a
status dot. On the patched tree every splash is static: at most ONE calm
status pill (one narrow accent dot per scanline) or the bootlogo accent
diamond, the pill is genuinely drawn, centered and wide enough, and the
packaged .muxthm archives (when present) carry the same calm art.

Imports ONLY project symbols that exist on origin/main:
  - render_transition_screen, PALETTES  (tools/build-theme.py)
  - ALL_RESOLUTIONS, SPECS              (tools/layout_spec.py)
Stdlib + PIL are used only to decode packaged PNG bytes from .muxthm zips.
No mocks, no hand-crafted images.
"""

from __future__ import annotations

import ast
import importlib.util
import io
import math
import os
import sys
import unittest
import zipfile
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "tools"


def _load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules.setdefault(name, mod)
    spec.loader.exec_module(mod)
    return mod


# layout_spec registered first so build-theme.py's own `import layout_spec`
# resolves to the same module object.
sys.path.insert(0, str(TOOLS_DIR))
_layout_spec = _load_module("layout_spec", TOOLS_DIR / "layout_spec.py")
_build_theme = _load_module("build_theme", TOOLS_DIR / "build-theme.py")

ALL_RESOLUTIONS = _layout_spec.ALL_RESOLUTIONS
SPECS = _layout_spec.SPECS
PALETTES = _build_theme.PALETTES
LAUNCH_ITEMS = _build_theme.LAUNCH_ITEMS
render_transition_screen = _build_theme.render_transition_screen

ALL_KINDS = ("bootlogo", "charge", "reboot", "shutdown", "load", "kiosk", "reset", "warn")
KINDS = ("bootlogo", "charge", "reboot", "shutdown", "load", "kiosk")
CARD_KINDS = ("charge", "reboot", "shutdown", "load", "kiosk")
PALETTES_TO_TEST = ("Dark", "Light")


def _hex_rgb(hex_str: str) -> tuple[int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _rgb_dist(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b, strict=True)))


def _accent_candidates(pal: str) -> list[tuple[int, int, int]]:
    p = PALETTES[pal]
    return [
        _hex_rgb(p["accent"]),
        _hex_rgb(p["accent2"]),
        _hex_rgb("56D4CA"),
        _hex_rgb("26756A"),
    ]


def _card_indicator_band(spec: Any) -> range:
    """Lower indicator band of a card splash, mirroring _render_splash_card geometry."""
    sc = spec.scale_min
    card_h = min(spec.h - round(64 * sc), round(396 * sc))
    y0 = (spec.h - card_h) // 2
    pad = round(16 * sc)
    hdr_h = round(32 * sc)
    stage_top = y0 + pad + hdr_h + round(12 * sc)
    stage_h = round(card_h * 0.415)
    stage_bot = stage_top + stage_h
    band_start = max(0, stage_bot + round(82 * sc))
    band_end = min(spec.h, stage_bot + round(126 * sc))
    return range(band_start, band_end)


def _bootlogo_indicator_band(spec: Any) -> range:
    return range(max(0, int(spec.h * 0.78)), min(spec.h, int(spec.h * 0.85)))


def _card_x_interior(spec: Any) -> range:
    """X range strictly INSIDE the card interior (no border, no outer background)."""
    sc = spec.scale_min
    card_w = min(spec.w - round(84 * sc), round(472 * sc))
    x0 = (spec.w // 2) - card_w // 2
    pad = round(16 * sc)
    return range(x0 + pad + 4, x0 + card_w - pad - 4)


def _indicator_geometry(kind: str, spec: Any) -> tuple[range, range]:
    """(y band, x scan range) for the indicator area of a given splash kind."""
    if kind == "bootlogo":
        return _bootlogo_indicator_band(spec), range(spec.w)
    return _card_indicator_band(spec), _card_x_interior(spec)


def _run_width_cap(kind: str, sc: Any) -> int:
    """Max allowed width of a single accent run: 14px dot, 16px bootlogo diamond."""
    base = 16 if kind == "bootlogo" else 14
    return max(base, round(base * sc))


def _scan_accent_runs(
    img: Any, band: range, x_range: range, candidates: list[tuple[int, int, int]]
) -> tuple[int, int]:
    """Return (max accent runs >= 4px on any scanline, widest such run)."""
    px = img.load()
    worst_runs = 0
    worst_width = 0
    for y in band:
        runs = 0
        run_len = 0
        for x in x_range:
            if any(_rgb_dist(px[x, y], c) < 48 for c in candidates):
                run_len += 1
            else:
                if run_len >= 4:
                    runs += 1
                    worst_width = max(worst_width, run_len)
                run_len = 0
        if run_len >= 4:
            runs += 1
            worst_width = max(worst_width, run_len)
        worst_runs = max(worst_runs, runs)
    return worst_runs, worst_width


def _indicator_bbox(
    img: Any, band: range, x_range: range, bg_colors: list[tuple[int, int, int]]
) -> tuple[int, int | None, int | None]:
    """Count + horizontal bbox of pixels farther than 18 from every bg color."""
    px = img.load()
    count = 0
    min_x: int | None = None
    max_x: int | None = None
    for y in band:
        for x in x_range:
            if all(_rgb_dist(px[x, y], c) > 18 for c in bg_colors):
                count += 1
                if min_x is None or x < min_x:
                    min_x = x
                if max_x is None or x > max_x:
                    max_x = x
    return count, min_x, max_x


def _srgb_channel(value: int) -> float:
    c = value / 255.0
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def _relative_luminance(rgb: tuple[int, int, int]) -> float:
    r, g, b = (_srgb_channel(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast_ratio(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    """WCAG 2.1 relative-luminance contrast ratio."""
    l_fg = _relative_luminance(fg)
    l_bg = _relative_luminance(bg)
    lighter, darker = max(l_fg, l_bg), min(l_fg, l_bg)
    return (lighter + 0.05) / (darker + 0.05)


def _dot_hex(pal: str, kind: str) -> str:
    p = PALETTES[pal]
    if kind in ("charge", "reboot"):
        return str(p["accent2"])
    if kind in ("shutdown", "load"):
        return str(p["accent"])
    return "56D4CA" if pal == "Dark" else "26756A"


class TestSplashScreens(unittest.TestCase):
    images: dict[tuple[str, str, str], Any]

    @classmethod
    def setUpClass(cls) -> None:
        # Render once per (palette, resolution, kind), 80 images total.
        cls.images = {}
        for pal in PALETTES_TO_TEST:
            for res in ALL_RESOLUTIONS:
                spec = SPECS[res]
                for kind in ALL_KINDS:
                    cls.images[(pal, res, kind)] = render_transition_screen(pal, kind, spec)

    def test_01_mode_and_size(self) -> None:
        for pal in PALETTES_TO_TEST:
            for res in ALL_RESOLUTIONS:
                spec = SPECS[res]
                for kind in ALL_KINDS:
                    with self.subTest(pal=pal, res=res, kind=kind):
                        img = self.images[(pal, res, kind)]
                        self.assertEqual(img.mode, "RGB")
                        self.assertEqual(img.size, (spec.w, spec.h))

    def test_02_max_one_accent_run_and_width_cap(self) -> None:
        for pal in PALETTES_TO_TEST:
            candidates = _accent_candidates(pal)
            for res in ALL_RESOLUTIONS:
                spec = SPECS[res]
                sc = spec.scale_min
                for kind in KINDS:
                    with self.subTest(pal=pal, res=res, kind=kind):
                        img = self.images[(pal, res, kind)]
                        band, x_range = _indicator_geometry(kind, spec)
                        cap = _run_width_cap(kind, sc)
                        runs, run_width = _scan_accent_runs(img, band, x_range, candidates)
                        self.assertLessEqual(
                            runs,
                            1,
                            f"{pal} {res} {kind}: {runs} accent runs on one scanline "
                            "(fake segmented progress bar? at most one calm dot allowed)",
                        )
                        self.assertLessEqual(
                            run_width,
                            cap,
                            f"{pal} {res} {kind}: accent run width {run_width} > {cap} "
                            "(fake full-width progress bar? single dot must stay narrow)",
                        )

    def test_03_indicator_band_present_centered_and_min_width(self) -> None:
        for pal in PALETTES_TO_TEST:
            p = PALETTES[pal]
            panel = _hex_rgb(p["panel"])
            bg = _hex_rgb(p["bg"])
            bg2 = _hex_rgb(p["bg2"])
            for res in ALL_RESOLUTIONS:
                spec = SPECS[res]
                sc = spec.scale_min
                min_width = round(100 * sc)
                for kind in KINDS:
                    with self.subTest(pal=pal, res=res, kind=kind):
                        img = self.images[(pal, res, kind)]
                        band, x_range = _indicator_geometry(kind, spec)
                        if kind == "bootlogo":
                            bg_colors = [bg, bg2]
                        else:
                            bg_colors = [panel]
                        count, min_x, max_x = _indicator_bbox(img, band, x_range, bg_colors)
                        self.assertGreater(
                            count, 0, f"{pal} {res} {kind}: no indicator pixels in scan area"
                        )
                        assert min_x is not None and max_x is not None
                        self.assertGreaterEqual(
                            max_x - min_x,
                            min_width,
                            f"{pal} {res} {kind}: indicator span {max_x - min_x} < {min_width} "
                            "(pill/divider not genuinely drawn?)",
                        )
                        self.assertLessEqual(
                            abs(min_x - (spec.w - 1 - max_x)),
                            4,
                            f"{pal} {res} {kind}: indicator not centered "
                            f"(min_x={min_x}, max_x={max_x}, w={spec.w})",
                        )

    def test_04_status_pill_wcag_contrast(self) -> None:
        for pal in PALETTES_TO_TEST:
            p = PALETTES[pal]
            pill_bg_hex = p["recess"] if pal == "Dark" else p["panel2"]
            pill_bg = _hex_rgb(pill_bg_hex)
            ink = _hex_rgb(p["ink"])
            ink_ratio = _contrast_ratio(ink, pill_bg)
            with self.subTest(pal=pal, pair="ink-on-pill"):
                self.assertGreaterEqual(
                    ink_ratio,
                    4.5,
                    f"{pal}: ink {p['ink']} on pill {pill_bg_hex} is {ink_ratio:.2f}:1 (< 4.5)",
                )
            for kind in CARD_KINDS:
                dot_hex = _dot_hex(pal, kind)
                dot = _hex_rgb(dot_hex)
                dot_ratio = _contrast_ratio(dot, pill_bg)
                with self.subTest(pal=pal, kind=kind, pair="dot-on-pill"):
                    self.assertGreaterEqual(
                        dot_ratio,
                        3.0,
                        f"{pal} {kind}: dot {dot_hex} on pill {pill_bg_hex} "
                        f"is {dot_ratio:.2f}:1 (< 3.0)",
                    )

    def test_05_packaged_muxthm_splashes_when_present(self) -> None:
        archives = {pal: ROOT / "dist" / f"NeoRetro-{pal}.muxthm" for pal in PALETTES_TO_TEST}
        missing = [str(path) for path in archives.values() if not path.exists()]
        if missing:
            if os.environ.get("REQUIRE_RELEASE_ARTIFACTS") == "1":
                self.fail(
                    "REQUIRE_RELEASE_ARTIFACTS=1 but missing packaged archives: "
                    + ", ".join(missing)
                )
            self.skipTest("packaged .muxthm archives absent; build the theme first")

        for pal in PALETTES_TO_TEST:
            p = PALETTES[pal]
            candidates = _accent_candidates(pal)
            panel = _hex_rgb(p["panel"])
            bg = _hex_rgb(p["bg"])
            bg2 = _hex_rgb(p["bg2"])
            with zipfile.ZipFile(archives[pal]) as zf:
                for res in ALL_RESOLUTIONS:
                    spec = SPECS[res]
                    sc = spec.scale_min
                    min_width = round(100 * sc)
                    for kind in KINDS:
                        name = f"{res}/image/{kind}.png"
                        with self.subTest(pal=pal, res=res, kind=kind):
                            with Image.open(io.BytesIO(zf.read(name))) as raw_img:
                                img = raw_img.convert("RGB")
                            band, x_range = _indicator_geometry(kind, spec)
                            cap = _run_width_cap(kind, sc)

                            runs, run_width = _scan_accent_runs(img, band, x_range, candidates)
                            self.assertLessEqual(
                                runs,
                                1,
                                f"packaged {pal} {res} {kind}: {runs} accent runs on one "
                                "scanline (fake segmented progress bar?)",
                            )
                            self.assertLessEqual(
                                run_width,
                                cap,
                                f"packaged {pal} {res} {kind}: accent run width {run_width} "
                                f"> {cap} (fake full-width progress bar?)",
                            )

                            if kind == "bootlogo":
                                bg_colors = [bg, bg2]
                            else:
                                bg_colors = [panel]
                            count, min_x, max_x = _indicator_bbox(
                                img, band, x_range, bg_colors
                            )
                            self.assertGreater(
                                count, 0, f"packaged {pal} {res} {kind}: no indicator pixels"
                            )
                            assert min_x is not None and max_x is not None
                            self.assertGreaterEqual(
                                max_x - min_x,
                                min_width,
                                f"packaged {pal} {res} {kind}: indicator span "
                                f"{max_x - min_x} < {min_width} (pill not genuinely drawn?)",
                            )
                            self.assertLessEqual(
                                abs(min_x - (spec.w - 1 - max_x)),
                                4,
                                f"packaged {pal} {res} {kind}: indicator not centered "
                                f"(min_x={min_x}, max_x={max_x}, w={spec.w})",
                            )

    def test_06_no_hardcoded_os_codename_or_companion_fake_boot_bar(self) -> None:
        banned = ("andromeda", "2606")

        def _flatten(value: Any) -> list[str]:
            if isinstance(value, str):
                return [value]
            out: list[str] = []
            for part in value:
                out.extend(_flatten(part))
            return out

        for item in LAUNCH_ITEMS:
            for field in ("path", "weblate_tags", "specs"):
                blob = " ".join(_flatten(item[field])).lower()
                for token in banned:
                    self.assertNotIn(
                        token,
                        blob,
                        f"LAUNCH_ITEMS '{item['id']}' field '{field}' hardcodes {token!r}",
                    )

        def _string_literals(node: ast.AST) -> list[str]:
            return [
                n.value.lower()
                for n in ast.walk(node)
                if isinstance(n, ast.Constant) and isinstance(n.value, str)
            ]

        def _function(tree: ast.Module, name: str) -> ast.FunctionDef:
            return next(
                n
                for n in ast.walk(tree)
                if isinstance(n, ast.FunctionDef) and n.name == name
            )

        build_tree = ast.parse((ROOT / "tools" / "build-theme.py").read_text(encoding="utf-8"))
        render_fn = _function(build_tree, "render_transition_screen")
        for lit in _string_literals(render_fn):
            for token in ("andromeda", "2606.0"):
                self.assertNotIn(
                    token, lit, f"render_transition_screen literal contains {token!r}"
                )

        personalizer_path = ROOT / "companion" / "device_personalizer.py"
        personalizer_src = personalizer_path.read_text(encoding="utf-8")
        personalizer_tree = ast.parse(personalizer_src)
        for lit in _string_literals(personalizer_tree):
            for token in ("andromeda", "2606.0"):
                self.assertNotIn(
                    token, lit, f"device_personalizer literal contains {token!r}"
                )

        self.assertNotIn(
            "rw*0.78",
            personalizer_src,
            "fake 78%-fill bootlogo progress bar still present in device_personalizer.py",
        )
        self.assertNotIn(
            "# Progress rail",
            personalizer_src,
            "bootlogo progress rail comment/block still present in device_personalizer.py",
        )


if __name__ == "__main__":
    unittest.main()
