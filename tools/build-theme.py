#!/usr/bin/env python3
"""NeoRetro multi-resolution theme builder for Jacaranda, Andromeda and Supernova.

Generates complete, device-agnostic NeoRetro Dark & NeoRetro Light themes across
all 5 official muOS resolutions:
  - 640x480  (4:3)       Anbernic RG40XX H/V, RG35XX+/H/SP/2024/Pro, RG28XX
  - 720x480  (3:2)       Anbernic RG SP, RG34XX SP, RG34XX
  - 720x720  (1:1)       Anbernic RG CubeXX
  - 1024x768 (4:3 HiDPI) TrimUI Brick
  - 1280x720 (16:9)      TrimUI Smart Pro & Mini-HDMI

Key v1.0 design upgrades:
  - Unified 3-layer tactile outer-container style (shadow + outer casing + inner bevel)
    across upper showcase banner, all 8 bottom grid cells, Explore, and Config.
  - Refined soft editorial NeoRetro Light palette (warm toasted-linen list focus &
    warm stone-taupe borders — zero harsh dark-theme contrast bleed).
  - Exact optical header alignment (clock & battery flush with outer card margin) and
    trimmed footer button SVGs with clear 1:5 Gestalt spacing.
  - Built-in right vitrine frame on wall/muxplore.png so standard Scrappy/Skraper raw
    covers look framed out of the box while full NeoRetro cards overlap 1-to-1.
  - Native previews with RG 40XX H captures for the 640x480 list and settings.
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
sys.path.insert(0, str(TOOLS_DIR))

import theme_glyphs
from layout_spec import ALL_RESOLUTIONS, SPECS, ResolutionSpec

FONTS_DIR = REPO_ROOT / "fonts"
ASSETS_DIR = REPO_ROOT / "assets"
ICONS_DIR = ASSETS_DIR / "icons"
CONSOLES_DIR = ASSETS_DIR / "consoles"
DEVICES_DIR = ASSETS_DIR / "devices"

FONT_SANS_BOLD = FONTS_DIR / "IBMPlexSans-Bold.ttf"
FONT_SANS_SEMI = FONTS_DIR / "IBMPlexSans-SemiBold.ttf"
FONT_MONO_BOLD = FONTS_DIR / "JetBrainsMono-Bold.ttf"

THEME_VERSION = "2601.0_JACARANDA"
RELEASE_SEMVER = "1.4.0-rc.6"
AUTHOR_HANDLE = "Websanya"
REPO_URL = "https://github.com/websanya/muos-neoretro"

# ---------------------------------------------------------------------------
# Color Palettes (WCAG AAA/AA verified, soft editorial Light + tactile Dark)
# ---------------------------------------------------------------------------
PALETTES: dict[str, dict] = {
    "Dark": {
        "mode": "dark",
        "bg": "141122",
        "bg2": "0F0D1B",
        "panel": "201B36",
        "panel2": "2A2447",
        "recess": "17132B",
        "recess_line": (110, 99, 166, 155),
        "border": "0A0814",
        "hi": "6E63A6",
        "sh": (0, 0, 0, 130),
        "ink": "F6F1E6",
        "muted": "ACA3CE",
        "accent": "E27996",             # Refined rose-coral (text/icons >= 6.5:1)
        "accent2": "56D4CA",
        "gold": "EBC25E",
        "list_foc_bg": "362E5C",        # Unified Focus Fill (matches Main Menu grid focus 1-to-1! 10.95:1 w/ F6F1E6)
        "list_foc_fg": "F6F1E6",
        "cell_def_bg": "1D1832",
        "cell_def_bdr": "3A3160",       # Calm inner bevel (keeps >= 3.3:1 focus jump to C86A86; outer hi=6E63A6)
        "cell_def_fg": "E8E2D8",
        "cell_foc_bg": "362E5C",        # Elevated Cosmic Slate (identical to list_foc_bg)
        "cell_foc_bdr": "C86A86",       # Calm Rose focus rim (5.17:1 on #141122)
        "cell_foc_fg": "F6F1E6",
        "hdr_bg": "0C0918",
        "hdr_ink": "F6F1E6",
        "hdr_div": "2B2445",
        "bat_norm": "56D4CA",
        "bat_act": "DFC07A",
        "bat_low": "E27996",
        "net_norm": "7C89A6",
        "net_act": "56D4CA",
        "bt_norm": "7C89A6",
        "bt_act": "56D4CA",
        "nav_a": "E27996",              # Primary accent ONLY on (A); all other controls calm neutral!
        "nav_b": "ACA3CE",
        "nav_x": "ACA3CE",
        "nav_y": "ACA3CE",
        "nav_menu": "ACA3CE",
        "bar_track": "2A2447",
        "dot": (255, 255, 255, 11),
        "foc_text": "141122",
        "rgb_left": (255, 92, 130),     # #FF5C82
        "rgb_right": (255, 92, 130),
        "rgb_bri": 45,                  # Cozy ~18% ambient glow (never blinding in dark rooms!)
        "bay_bg": "120E20",             # Identical to Explore/Collection/PortMaster recessed stage!
    },
    "Light": {
        "mode": "light",
        "bg": "F8F4EC",                 # Warm ivory archival paper
        "bg2": "EFE8DC",
        "panel": "FFFFFF",
        "panel2": "EFE8DC",
        "recess": "F2ECE0",
        "recess_line": (140, 125, 104, 150),
        "border": "8C7D68",             # Warm stone-taupe (3.65:1 on #F8F4EC, 4.00:1 on #FFFFFF)
        "hi": "FFFFFF",                 # Clean paper inner highlight
        "sh": (92, 76, 56, 36),         # Gentle warm sepia contact shadow
        "ink": "241D2E",                # Deep warm espresso ink
        "muted": "6C6076",
        "accent": "8F3B33",             # Deep editorial terracotta (6.74:1 on #F8F4EC)
        "accent2": "1B5A51",            # Deep mineral jade (7.28:1 on #F8F4EC)
        "gold": "996116",               # Warm ochre
        "list_foc_bg": "EAE2D3",        # Warm Toasted Linen (12.65:1 w/ 241D2E)
        "list_foc_fg": "241D2E",
        "cell_def_bg": "FFFFFF",
        "cell_def_bdr": "DFD6C7",       # Gentle inner bevel inside warm stone wall casing
        "cell_def_fg": "3A3147",
        "cell_foc_bg": "EAE2D3",        # Matching warm linen focus keycap
        "cell_foc_bdr": "B5584F",       # Softened terracotta focus rim (4.28:1 on #F8F4EC)
        "cell_foc_fg": "241D2E",
        "hdr_bg": "FCF9F2",
        "hdr_ink": "241D2E",
        "hdr_div": "CFC4B2",
        "bat_norm": "1B5A51",
        "bat_act": "996116",
        "bat_low": "8F3B33",
        "net_norm": "786D84",
        "net_act": "1B5A51",
        "bt_norm": "786D84",
        "bt_act": "1B5A51",
        "nav_a": "8F3B33",              # Primary Terracotta ONLY on (A); all other controls calm neutral!
        "nav_b": "6C6076",
        "nav_x": "6C6076",
        "nav_y": "6C6076",
        "nav_menu": "6C6076",
        "bar_track": "E2D9C9",
        "dot": (92, 76, 56, 12),
        "foc_text": "241D2E",
        "rgb_left": (255, 176, 79),     # #FFB04F warm amber
        "rgb_right": (255, 176, 79),
        "rgb_bri": 95,                  # Crisp ~37% warm daytime glow
        "bay_bg": "F2ECE0",             # Identical to Explore/Collection/PortMaster recessed stage!
    },
}

# Accent alternates (3 Dark + 3 Light) — unified list/grid focus + disciplined 1-accent footer!
PALETTES["Dark_Cyan"] = {
    **PALETTES["Dark"],
    "accent": "56D4CA",
    "accent2": "E27996",
    "gold": "DFC07A",
    "list_foc_bg": "26444E",
    "list_foc_fg": "F6F1E6",
    "cell_foc_bg": "26444E",
    "cell_foc_bdr": "3FA8A0",
    "cell_foc_fg": "F6F1E6",
    "nav_a": "56D4CA",
    "nav_menu": "ACA3CE",
    "rgb_left": (86, 212, 202),
    "rgb_right": (86, 212, 202),
}
PALETTES["Dark_Amber"] = {
    **PALETTES["Dark"],
    "accent": "DFC07A",
    "accent2": "56D4CA",
    "gold": "DFC07A",
    "list_foc_bg": "463925",
    "list_foc_fg": "F6F1E6",
    "cell_foc_bg": "463925",
    "cell_foc_bdr": "C9A14A",
    "cell_foc_fg": "F6F1E6",
    "nav_a": "DFC07A",
    "nav_menu": "ACA3CE",
    "rgb_left": (235, 194, 94),
    "rgb_right": (235, 194, 94),
}
PALETTES["Light_Jade"] = {
    **PALETTES["Light"],
    "accent": "1B5A51",
    "accent2": "8F3B33",
    "gold": "996116",
    "list_foc_bg": "D6E5DE",
    "list_foc_fg": "1D2B27",
    "cell_foc_bg": "D6E5DE",
    "cell_foc_bdr": "338075",
    "cell_foc_fg": "1D2B27",
    "nav_a": "1B5A51",
    "nav_menu": "6C6076",
    "rgb_left": (72, 200, 160),
    "rgb_right": (72, 200, 160),
}
PALETTES["Light_Cobalt"] = {
    **PALETTES["Light"],
    "accent": "2C4D75",
    "accent2": "1B5A51",
    "gold": "996116",
    "list_foc_bg": "D9E2EC",
    "list_foc_fg": "1E2734",
    "cell_foc_bg": "D9E2EC",
    "cell_foc_bdr": "4D729E",
    "cell_foc_fg": "1E2734",
    "nav_a": "2C4D75",
    "nav_menu": "6C6076",
    "rgb_left": (100, 155, 225),
    "rgb_right": (100, 155, 225),
}

# 100% Generic, device-agnostic Main Menu Showcase metadata (personalized on-device by Companion!)
# Default showcase style (`weblate`) renders ZERO baked English prose in Zone B:
# LVGL draws the live Weblate-translated title via CURRENT_ITEM_LABEL, paired with
# universal technical paths and language-neutral telemetry chips below.
LAUNCH_ITEMS = [
    {
        "id": "explore",
        "code": "01 // CONTENT  •  EXPLORE",
        "title": "Explore Content",
        "path": "ROM Library  •  All Assigned Systems",
        "weblate_path": "MUOS/info/catalogue",
        "weblate_tags": ["{res}", "Pickles • RA", "SD1 / SD2"],
        "specs": [
            ("STORAGE", "Unified ROM Library"),
            ("CATALOGUE", "MUOS/info/catalogue"),
            ("RUNNERS", "Pickles • RA • Standalone"),
            ("VIEW MODES", "List • Grid • Boxart"),
        ],
        "keys": "[A] OPEN   [X] CORE   [Y] COLLECT",
        "accentN": "E27996",
        "accentD": "8F3B33",
    },
    {
        "id": "collection",
        "code": "02 // MUXCOLLECT",
        "title": "Collection",
        "path": "MUOS/info/collection  •  Curated Sets",
        "weblate_path": "MUOS/info/collection",
        "weblate_tags": ["2×2 • 2×1 • 1×1", "inotify", "PNG"],
        "specs": [
            ("ADD TITLE", "[Y] in Explore / History"),
            ("STORAGE", "Plaintext Set Lists"),
            ("ARTWORK", "Auto-Collage Ready"),
            ("SCOPE", "Cross-System Playlists"),
        ],
        "keys": "[A] OPEN   [X] SORT   [Y] REMOVE",
        "accentN": "EBC25E",
        "accentD": "996116",
    },
    {
        "id": "history",
        "code": "03 // MUXHISTORY",
        "title": "History",
        "path": "Recent Play Sessions  •  Quick Resume",
        "weblate_path": "MUOS/info/history",
        "weblate_tags": ["Pickles • RA", "0..9 HUD", "{res}"],
        "specs": [
            ("ORDERING", "Most Recently Played"),
            ("RESUME", "Auto Save / Load State"),
            ("TRACKING", "Activity & Playtime Log"),
            ("QUICK ADD", "[Y] Save to Collection"),
        ],
        "keys": "[A] RESUME   [X] CLEAR   [Y] COLLECT",
        "accentN": "56D4CA",
        "accentD": "1B5A51",
    },
    {
        "id": "apps",
        "code": "04 // MUXAPP",
        "title": "Applications",
        "path": "Utilities  •  Task Toolkit  •  Tools",
        "weblate_path": "MUOS/application",
        "weblate_tags": ["PortMaster", "POSIX sh", "Python 3.11"],
        "specs": [
            ("PACKAGES", "Archive Manager (.muxzip)"),
            ("SCRIPTS", "Task Toolkit & Companions"),
            ("RUNTIME", "SDL2 / GLES / Native"),
            ("EXTRAS", "PortMaster • Scrapers"),
        ],
        "keys": "[A] LAUNCH   [X] INFO",
        "accentN": "8B7BFF",
        "accentD": "554A96",
    },
    {
        "id": "info",
        "code": "05 // MUXINFO",
        "title": "Information",
        "path": "System Telemetry  •  Device Status",
        "weblate_path": "/opt/muos/device",
        "weblate_tags": ["Temp • RAM", "Wi-Fi • BT", "{res}"],
        "specs": [
            ("SYSTEM", "MustardOS / Linux"),
            ("THEME", f"NeoRetro v{RELEASE_SEMVER}"),
            ("TELEMETRY", "Battery • Storage • Temp"),
            ("NETWORK", "Wi-Fi • Diagnostics"),
        ],
        "keys": "[A] INSPECT   [B] BACK",
        "accentN": "58C77B",
        "accentD": "267A45",
    },
    {
        "id": "config",
        "code": "06 // MUXCONFIG",
        "title": "Configuration",
        "path": "Display  •  Connectivity  •  Power",
        "weblate_path": "/opt/muos/config",
        "weblate_tags": ["6× RGB", "{bar}", "LVGL"],
        "specs": [
            ("THEME", "Dark & Light + 6 Accents"),
            ("STORAGE", "SD Migration & Backup"),
            ("POWER", "Sleep • Idle • Governor"),
            ("CUSTOM", "Interface • Audio • LED"),
        ],
        "keys": "[A] CONFIGURE   [X] ADVANCED",
        "accentN": "E09B5A",
        "accentD": "9E5A1E",
    },
    {
        "id": "reboot",
        "code": "07 // SYSTEM  •  REBOOT",
        "title": "Reboot System",
        "path": "Warm Restart  •  Sync Storage & Reload",
        "weblate_path": "/sbin/reboot",
        "weblate_tags": ["FS SYNC", "WARM BOOT", "{res}"],
        "specs": [
            ("FILESYSTEM", "Sync & Clean Remount"),
            ("STATE", "Flush Frontend Cache"),
            ("BOOT", "Reload muOS Frontend"),
            ("ACTION", "Safe Instant Restart"),
        ],
        "keys": "[A] CONFIRM REBOOT",
        "accentN": "56D4CA",
        "accentD": "1B5A51",
    },
    {
        "id": "shutdown",
        "code": "08 // SYSTEM  •  POWER",
        "title": "Shutdown",
        "path": "Safe Power Off  •  Flush Saves & Halt",
        "weblate_path": "/sbin/poweroff",
        "weblate_tags": ["FS SYNC", "S5 HALT", "{res}"],
        "specs": [
            ("SAVES", "Commit SRAM & States"),
            ("STORAGE", "Clean Unmount Storage"),
            ("POWER", "Full Low-Drain Halt"),
            ("ACTION", "Safe Power Down"),
        ],
        "keys": "[A] CONFIRM SHUTDOWN",
        "accentN": "E27996",
        "accentD": "8F3B33",
    },
]

SCREENSAVER_REEL = [
    ("gba", "NINTENDO GAME BOY ADVANCE", "AGB-001  •  2001", "6F52E8"),
    ("gb", "NINTENDO GAME BOY", "DMG-01  •  1989", "598229"),
    ("sfc", "NINTENDO SUPER FAMICOM", "SHVC-001  •  1990", "C84A52"),
    ("md", "SEGA MEGA DRIVE", "HAA-2510  •  1988", "3B6CC4"),
    ("ps", "SONY PLAYSTATION", "SCPH-1000  •  1994", "347F9F"),
    ("fc", "NINTENDO FAMICOM", "HVC-001  •  1983", "AE3B48"),
    ("dc", "SEGA DREAMCAST", "HKT-3000  •  1998", "CC6224"),
]


# ---------------------------------------------------------------------------
# Color & Image Helpers
# ---------------------------------------------------------------------------
def h2rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def h2rgba(h: str, a: int = 255) -> tuple[int, int, int, int]:
    r, g, b = h2rgb(h)
    return (r, g, b, a)


def _srgb_lum(rgb: tuple[int, int, int]) -> float:
    def ch(c: int) -> float:
        x = c / 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])


def contrast_ratio(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    l1, l2 = _srgb_lum(c1), _srgb_lum(c2)
    if l1 < l2:
        l1, l2 = l2, l1
    return (l1 + 0.05) / (l2 + 0.05)


def ensure_contrast_against(hex_col: str, bg_rgb: tuple[int, int, int], min_cr: float = 5.05) -> tuple[int, int, int]:
    rgb = h2rgb(hex_col)
    if contrast_ratio(rgb, bg_rgb) >= min_cr:
        return rgb
    target = (24, 18, 32) if _srgb_lum(bg_rgb) > 0.35 else (255, 250, 242)
    r, g, b = rgb
    for step in range(1, 56):
        t = step / 55.0
        cand = (
            int(round(r + (target[0] - r) * t)),
            int(round(g + (target[1] - g) * t)),
            int(round(b + (target[2] - b) * t)),
        )
        if contrast_ratio(cand, bg_rgb) >= min_cr:
            return cand
    return target


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size=max(8, int(round(size))))


def save_png_opt(img: Image.Image, path: Path, quantize_opaque: bool = True) -> None:
    """Save crisp PNG; use Floyd-Steinberg dithered 256-color quantization on opaque walls to prevent gradient banding."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if quantize_opaque and img.mode in ("RGB", "RGBA"):
        has_alpha = img.mode == "RGBA" and img.getchannel("A").histogram()[255] != img.width * img.height
        if not has_alpha:
            rgb = img.convert("RGB")
            q = rgb.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
            q.save(path, optimize=True)
            return
    img.save(path, optimize=True)


def draw_soft_contact_shadow(
    canvas_rgb: Image.Image,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    color_rgba: tuple[int, int, int, int],
    blur_radius: float = 6.0,
) -> Image.Image:
    sh = Image.new("RGBA", canvas_rgb.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=color_rgba)
    sh = sh.filter(ImageFilter.GaussianBlur(radius=blur_radius))
    if canvas_rgb.mode == "RGB":
        return Image.alpha_composite(canvas_rgb.convert("RGBA"), sh).convert("RGB")
    return Image.alpha_composite(canvas_rgb, sh)


def draw_wall_chrome_dividers(img: Image.Image, pal_name: str, spec: ResolutionSpec) -> Image.Image:
    p = PALETTES[pal_name]
    div_col = h2rgba(p["hdr_div"], 255)
    d = ImageDraw.Draw(img, "RGBA")
    d.line([(0, spec.y_hdr_div), (spec.w - 1, spec.y_hdr_div)], fill=div_col, width=1)
    d.line([(0, spec.y_ftr_div), (spec.w - 1, spec.y_ftr_div)], fill=div_col, width=1)
    return img


def draw_dither_bg(w: int, h: int, c1_hex: str, c2_hex: str, dot_rgba: tuple[int, int, int, int]) -> Image.Image:
    c1 = h2rgb(c1_hex)
    c2 = h2rgb(c2_hex)
    # Fast column-strip gradient (10x faster than nested pixel loop for 1280x720!)
    strip = Image.new("RGBA", (1, h))
    spx = strip.load()
    for y in range(h):
        t = y / max(1, h - 1)
        spx[0, y] = (
            int(c1[0] + (c2[0] - c1[0]) * t),
            int(c1[1] + (c2[1] - c1[1]) * t),
            int(c1[2] + (c2[2] - c1[2]) * t),
            255,
        )
    img = strip.resize((w, h), Image.Resampling.NEAREST)
    step = max(8, round(8 * min(w / 640.0, h / 480.0)))
    dots = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    dot_sz = 1 if w <= 720 else 2
    for y in range(step // 2, h, step):
        off = ((y // step) % 2) * (step // 2)
        for x in range(step // 2 + off, w, step):
            dd.rectangle([x, y, x + dot_sz - 1, y + dot_sz - 1], fill=dot_rgba)
    return Image.alpha_composite(img, dots)


def paste_fitted(
    canvas: Image.Image,
    icon: Image.Image,
    cx: int,
    cy: int,
    max_w: int,
    max_h: int,
    bob_y: float = 0.0,
) -> tuple[int, int, int, int]:
    iw, ih = icon.size
    sc = min(max_w / iw, max_h / ih)
    nw, nh = max(1, int(round(iw * sc))), max(1, int(round(ih * sc)))
    rs = icon.resize((nw, nh), Image.Resampling.LANCZOS)
    x0 = int(round(cx - nw / 2))
    y0 = int(round(cy - nh / 2 + bob_y))
    canvas.alpha_composite(rs, (x0, y0))
    return (x0, y0, x0 + nw, y0 + nh)


def paste_fitted_bbox(
    canvas: Image.Image,
    icon: Image.Image,
    cx: int,
    cy: int,
    max_w: int,
    max_h: int,
    bob_y: float = 0.0,
) -> tuple[int, int, int, int]:
    bbox = icon.getbbox()
    cropped = icon.crop(bbox) if bbox else icon
    return paste_fitted(canvas, cropped, cx, cy, max_w, max_h, bob_y=bob_y)


def draw_retro_box(
    canvas: Image.Image,
    x: int,
    y: int,
    w: int,
    h: int,
    fill: tuple[int, int, int, int],
    border: tuple[int, int, int, int],
    hi: tuple[int, int, int, int],
    sh: tuple[int, int, int, int],
    r: int = 10,
    shadow_off: int = 2,
    border_w: int = 2,
) -> None:
    """Signature 3-layer NeoRetro tactile container: drop shadow + outer casing + 1px inner bevel."""
    if shadow_off > 0:
        sh_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh_layer).rounded_rectangle(
            [x + shadow_off, y + shadow_off, x + w + shadow_off, y + h + shadow_off],
            radius=r,
            fill=sh,
        )
        canvas.alpha_composite(sh_layer)
    body = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(body).rounded_rectangle([x, y, x + w, y + h], radius=r, fill=fill)
    canvas.alpha_composite(body)
    if hi[3] > 0:
        hi_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(hi_layer).rounded_rectangle(
            [x + border_w, y + border_w, x + w - border_w, y + h - border_w],
            radius=max(2, r - border_w),
            outline=hi,
            width=1,
        )
        canvas.alpha_composite(hi_layer)
    bd_layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(bd_layer).rounded_rectangle([x, y, x + w, y + h], radius=r, outline=border, width=border_w)
    canvas.alpha_composite(bd_layer)


def draw_muxlaunch_grid_casings(canvas: Image.Image, pal_name: str, spec: ResolutionSpec) -> None:
    """Draw matching 3-layer outer casing + drop shadow behind all 8 muxlaunch grid cells!

    Cells rendered by LVGL sit inset 2px inside each casing (CELL_WIDTH = spec.cell_w - 4)
    so the bottom 4x2 grid matches the upper showcase banner, Explore, and Config identically.
    """
    p = PALETTES[pal_name]
    for row in range(2):
        for col in range(4):
            x0, y0, x1, y1 = spec.grid_cell_rect(col, row)
            draw_retro_box(
                canvas,
                x=x0,
                y=y0,
                w=x1 - x0,
                h=y1 - y0,
                fill=h2rgba(p["cell_def_bg"], 240),
                border=h2rgba(p["border"]),
                hi=h2rgba(p["hi"], 180 if p["mode"] == "dark" else 220),
                sh=p["sh"],
                r=spec.grid_radius,
                shadow_off=spec.shadow_off,
                border_w=2,
            )


# ---------------------------------------------------------------------------
# Architectural Motifs & Main Menu Showcase Banner (Parametric across 5 Res!)
# ---------------------------------------------------------------------------
def draw_motif(
    rgb_canvas: Image.Image,
    item_id: str,
    acc_hex: str,
    is_dark: bool,
    box: tuple[int, int, int, int],
) -> None:
    rx0, ry0, rx1, ry1 = box
    rw, rh = rx1 - rx0, ry1 - ry0
    d = ImageDraw.Draw(rgb_canvas, "RGBA")
    col = h2rgba(acc_hex, 22 if is_dark else 18)
    mx0 = rx0 + int(rw * 0.46)
    step = max(18, round(24 * min(rw / 434.0, rh / 153.0)))

    if item_id == "explore":
        for gx in range(mx0, rx1 - 6, step):
            d.line([(gx, ry0 + 6), (gx, ry1 - 6)], fill=col, width=1)
        for gy in range(ry0 + 6, ry1 - 6, step):
            d.line([(mx0, gy), (rx1 - 6, gy)], fill=col, width=1)
    elif item_id == "collection":
        cx = rx1 - int(rw * 0.13)
        cy = ry0 + int(rh * 0.60)
        ro = max(24, int(min(rw, rh) * 0.27))
        ri = int(ro * 0.42)
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rad = ro if i % 2 == 0 else ri
            pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
        d.polygon(pts, outline=col, width=2)
    elif item_id == "history":
        cx = rx1 - int(rw * 0.08)
        cy = ry1 - int(rh * 0.18)
        for frac in (0.28, 0.46, 0.64):
            r = int(rh * frac)
            d.arc([cx - r, cy - r, cx + r, cy + r], start=180, end=295, fill=col, width=2)
    elif item_id == "apps":
        y_mid = ry0 + int(rh * 0.45)
        for dy in (-18, 0, 18):
            y = y_mid + int(dy * rh / 153.0)
            d.line([(rx1 - int(rw * 0.35), y), (rx1 - 12, y)], fill=col, width=2)
            d.ellipse([rx1 - int(rw * 0.35) - 3, y - 3, rx1 - int(rw * 0.35) + 3, y + 3], fill=col)
    elif item_id == "info":
        pts = []
        base_y = ry0 + int(rh * 0.62)
        for px in range(mx0, rx1 - 8, 4):
            u = (px - mx0) / max(1, (rx1 - 8 - mx0))
            py = base_y - int(math.sin(u * math.pi * 6) * rh * 0.14)
            pts.append((px, py))
        if len(pts) > 1:
            d.line(pts, fill=col, width=2)
    elif item_id == "config":
        for i, frac in enumerate((0.28, 0.52, 0.76)):
            sy = ry0 + int(rh * frac)
            sx0 = rx1 - int(rw * 0.34)
            sx1 = rx1 - 14
            d.line([(sx0, sy), (sx1, sy)], fill=col, width=2)
            kx = sx0 + int((sx1 - sx0) * (0.3 + i * 0.25))
            d.ellipse([kx - 5, sy - 5, kx + 5, sy + 5], outline=col, width=2)
    elif item_id == "reboot":
        cx = rx1 - int(rw * 0.14)
        cy = ry0 + int(rh * 0.55)
        for frac in (0.24, 0.42):
            r = int(rh * frac)
            d.arc([cx - r, cy - r, cx + r, cy + r], start=35, end=310, fill=col, width=2)
    elif item_id == "shutdown":
        cx = rx1 - int(rw * 0.14)
        cy = ry0 + int(rh * 0.55)
        r = int(rh * 0.34)
        d.arc([cx - r, cy - r, cx + r, cy + r], start=-55, end=235, fill=col, width=3)
        d.line([(cx, cy - r - 6), (cx, cy)], fill=col, width=3)


def showcase_banner_metrics(spec: ResolutionSpec) -> dict[str, int | float]:
    """Shared geometry for Zone B of the upper muxlaunch vitrine and LVGL CURRENT_ITEM_LABEL."""
    bx0, by0 = spec.stage_x0, spec.stage_y0
    bw, bh = spec.stage_w - 1, spec.banner_h - 1
    sc = spec.scale_min
    inset = max(10, round(12 * sc))
    bay_s = bh - 2 * inset + 1
    bay_x0 = bx0 + inset
    bay_y0 = by0 + inset
    rx0 = bay_x0 + bay_s + inset
    ry0 = bay_y0
    rx1 = bx0 + bw - inset
    ry1 = bay_y0 + bay_s - 1
    rw = rx1 - rx0
    rh = ry1 - ry0
    tx0 = rx0 + max(12, round(15 * sc))
    tx1 = rx1 - max(12, round(14 * sc))
    ts = min(rw / 434.0, rh / 153.0)
    y_title = ry0 + round(rh * 0.225)
    title_h = max(24, round(spec.font_grid * 1.65))
    return {
        "bx0": bx0,
        "by0": by0,
        "bw": bw,
        "bh": bh,
        "inset": inset,
        "bay_s": bay_s,
        "bay_x0": bay_x0,
        "bay_y0": bay_y0,
        "rx0": rx0,
        "ry0": ry0,
        "rx1": rx1,
        "ry1": ry1,
        "rw": rw,
        "rh": rh,
        "tx0": tx0,
        "tx1": tx1,
        "ts": ts,
        "y_eye": ry0 + round(rh * 0.08),
        "y_title": y_title,
        "title_w": max(120, tx1 - tx0),
        "title_h": title_h,
        "y_rule": ry0 + round(rh * 0.475),
        "y_path": ry0 + round(rh * 0.555),
        "y_chips": ry0 + round(rh * 0.72),
    }


def render_showcase_banner(
    pal_name: str,
    item_idx: int,
    spec: ResolutionSpec,
    icons_cache: dict[str, Image.Image],
    transparent_bg: bool = True,
    showcase_style: str = "weblate",
) -> Image.Image:
    """Render parametric upper muxlaunch Vitrine showcase card for any of the 5 resolutions.

    showcase_style:
      - 'weblate' (default): zero baked English prose; leaves Row 2 open for LVGL's live
        Weblate-translated CURRENT_ITEM_LABEL and shows universal paths + technical chips.
      - 'en-specs': legacy English-baked title + 2x2 spec table.
    """
    p = PALETTES[pal_name]
    is_dark = p["mode"] == "dark"
    item = LAUNCH_ITEMS[item_idx]
    # Disciplined single theme accent across all 8 Main Menu showcase banners (zero rainbow jump!)
    acc_hex = p["accent"]
    sc = spec.scale_min
    bm = showcase_banner_metrics(spec)

    canvas = (
        Image.new("RGBA", (spec.w, spec.h), (0, 0, 0, 0))
        if transparent_bg
        else draw_dither_bg(spec.w, spec.h, p["bg"], p["bg2"], p["dot"])
    )

    bx0, by0 = int(bm["bx0"]), int(bm["by0"])
    bw, bh = int(bm["bw"]), int(bm["bh"])
    draw_retro_box(
        canvas,
        bx0,
        by0,
        bw,
        bh,
        h2rgba(p["panel"]),
        h2rgba(p["border"]),
        h2rgba(p["hi"], 180 if is_dark else 230),
        p["sh"],
        r=spec.card_radius,
        shadow_off=spec.shadow_off,
    )

    bay_s = int(bm["bay_s"])
    bay_x0, bay_y0 = int(bm["bay_x0"]), int(bm["bay_y0"])

    # Zone A: Left Icon Bay (identical stage tone + subtle dot-grid as Explore/Collection cards!)
    bay_rgb = Image.new("RGB", (bay_s, bay_s), h2rgb(p["bay_bg"]))
    bd = ImageDraw.Draw(bay_rgb, "RGBA")
    dot_step = max(10, round(10 * sc))
    for dy in range(dot_step // 2, bay_s, dot_step):
        off = ((dy // dot_step) % 2) * (dot_step // 2)
        for dx in range(dot_step // 2 + off, bay_s, dot_step):
            bd.rectangle([dx, dy, dx + 1, dy + 1], fill=p["dot"])
    acc_r, acc_g, acc_b = h2rgb(acc_hex)
    bcx, bcy = bay_s // 2, bay_s // 2
    max_r = int(bay_s * 0.44)
    for r_step in range(max_r, 6, max(4, max_r // 9)):
        alpha = int((1.0 - r_step / (max_r + 4)) * (16 if is_dark else 10))
        bd.ellipse([bcx - r_step, bcy - r_step, bcx + r_step, bcy + r_step], fill=(acc_r, acc_g, acc_b, alpha))
    bay_rgb = draw_soft_contact_shadow(
        bay_rgb,
        bcx,
        int(bay_s * 0.87),
        int(bay_s * 0.24),
        max(4, round(5 * sc)),
        (0, 0, 0, 120) if is_dark else (92, 76, 56, 40),
        blur_radius=4.5 * sc,
    )
    bd = ImageDraw.Draw(bay_rgb, "RGBA")
    bcol = (acc_r, acc_g, acc_b, 130 if is_dark else 140)
    bk = max(6, round(7 * sc))
    for rx, ry, dx, dy in (
        (bk, bk, 1, 1),
        (bay_s - 1 - bk, bk, -1, 1),
        (bk, bay_s - 1 - bk, 1, -1),
        (bay_s - 1 - bk, bay_s - 1 - bk, -1, -1),
    ):
        bd.line([(rx, ry + dy * bk), (rx, ry), (rx + dx * bk, ry)], fill=bcol, width=2)
    bd.rounded_rectangle([0, 0, bay_s - 1, bay_s - 1], radius=max(8, round(10 * sc)), outline=h2rgba(acc_hex), width=2)

    bay_rgba = bay_rgb.convert("RGBA")
    bay_mask = Image.new("L", (bay_s, bay_s), 0)
    ImageDraw.Draw(bay_mask).rounded_rectangle([0, 0, bay_s - 1, bay_s - 1], radius=max(8, round(10 * sc)), fill=255)
    bay_rgba.putalpha(bay_mask)
    canvas.alpha_composite(bay_rgba, (bay_x0, bay_y0))

    icon_img = icons_cache[item["id"]]
    icon_box = int(bay_s * 0.74)
    paste_fitted(canvas, icon_img, bay_x0 + bcx, bay_y0 + bcy - round(2 * sc), icon_box, icon_box)

    # Zone B: Right Telemetry Panel
    rx0, ry0, rx1, ry1 = int(bm["rx0"]), int(bm["ry0"]), int(bm["rx1"]), int(bm["ry1"])
    rh = int(bm["rh"])
    ts = float(bm["ts"])

    f_eyebrow = load_font(FONT_MONO_BOLD, max(9, round(10 * ts)))
    f_title = load_font(FONT_SANS_BOLD, max(18, round(23 * ts)))
    f_path = load_font(FONT_MONO_BOLD, max(10, round(11 * ts)))
    f_key = load_font(FONT_MONO_BOLD, max(8, round(9 * ts)))
    f_val = load_font(FONT_MONO_BOLD, max(10, round(11 * ts)))

    right_rgb = Image.new("RGB", (spec.w, spec.h), h2rgb(p["recess"]))
    draw_motif(right_rgb, item["id"], acc_hex, is_dark, (rx0, ry0, rx1, ry1))
    rd = ImageDraw.Draw(right_rgb, "RGBA")

    ink = h2rgba(p["ink"])
    muted = h2rgba(p["muted"])
    acc = h2rgba(acc_hex)

    tx0, tx1 = int(bm["tx0"]), int(bm["tx1"])

    if showcase_style == "weblate":
        # Row 1: pure numeric slot index on left + 8-pill active indicator on right
        # (gives Row 2 full width for live Weblate-translated LVGL CURRENT_ITEM_LABEL)
        y_eye = int(bm["y_eye"])
        rd.text((tx0, y_eye), f"{item_idx + 1:02d} / 08  •  v{RELEASE_SEMVER}", font=f_eyebrow, fill=acc)
        px = tx1
        pill_h = max(4, round(5 * ts))
        pill_y = y_eye + max(2, round(3 * ts))
        for d_idx in range(7, -1, -1):
            pw = max(10, round(14 * ts)) if d_idx == item_idx else max(5, round(6 * ts))
            px -= pw
            rd.rounded_rectangle(
                [px, pill_y, px + pw, pill_y + pill_h],
                radius=2,
                fill=acc if d_idx == item_idx else h2rgba(p["panel2"]),
            )
            px -= max(3, round(4 * ts))

        # Row 2 (bm["y_title"]) intentionally left open: LVGL renders localized CURRENT_ITEM_LABEL here!

        # Row 3: Two-tone accent divider rule
        y_rule = int(bm["y_rule"])
        acc_bar_w = max(44, round(56 * ts))
        rd.rectangle([tx0, y_rule, tx0 + acc_bar_w, y_rule + 2], fill=acc)
        rd.rectangle([tx0 + acc_bar_w, y_rule + 1, tx1, y_rule + 2], fill=h2rgba(p["ink"], 34))

        # Row 4: Universal system path (zero English prose)
        y_path = int(bm["y_path"])
        rd.text((tx0, y_path), item["weblate_path"], font=f_path, fill=acc)

        # Row 5: Language-neutral technical chips (proper nouns, numbers, dimensions only)
        y_chips = int(bm["y_chips"])
        chip_h = max(20, round(23 * ts))
        chip_r = max(5, round(6 * ts))
        chip_pad_x = max(8, round(10 * ts))
        chip_gap = max(6, round(8 * ts))
        dot_r = max(2, round(2.5 * ts))
        chip_fill = h2rgba(p["panel"], 230 if is_dark else 245)
        chip_bdr = h2rgba(p["border"], 195 if is_dark else 220)
        cx = tx0
        res_label = f"{spec.w}×{spec.h}"
        bar_label = f"{spec.bar_w}×{spec.bar_h}"
        for raw_tag in item["weblate_tags"]:
            tag = raw_tag.replace("{res}", res_label).replace("{bar}", bar_label)
            tb = rd.textbbox((0, 0), tag, font=f_val)
            tw = tb[2] - tb[0]
            cw = chip_pad_x * 2 + dot_r * 2 + max(5, round(6 * ts)) + tw
            if cx + cw > tx1:
                break
            rd.rounded_rectangle([cx, y_chips, cx + cw, y_chips + chip_h], radius=chip_r, fill=chip_fill, outline=chip_bdr, width=1)
            dot_cx = cx + chip_pad_x + dot_r
            dot_cy = y_chips + chip_h // 2
            rd.ellipse([dot_cx - dot_r, dot_cy - dot_r, dot_cx + dot_r, dot_cy + dot_r], fill=acc)
            rd.text((dot_cx + dot_r + max(5, round(6 * ts)), dot_cy), tag, font=f_val, fill=ink, anchor="lm")
            cx += cw + chip_gap
    else:
        # Legacy English-baked technical spec card
        y_eye = ry0 + round(rh * 0.065)
        rd.text((tx0, y_eye), item["code"], font=f_eyebrow, fill=acc)
        keys_txt = item["keys"]
        kb = rd.textbbox((0, 0), keys_txt, font=f_key)
        if (tx1 - (kb[2] - kb[0])) > tx0 + rd.textbbox((0, 0), item["code"], font=f_eyebrow)[2] + 12:
            rd.text((tx1 - (kb[2] - kb[0]), y_eye + 1), keys_txt, font=f_key, fill=muted)

        y_title = ry0 + round(rh * 0.175)
        rd.text((tx0, y_title), item["title"], font=f_title, fill=ink)
        px = tx1
        pill_h = max(4, round(5 * ts))
        pill_y = y_title + round(13 * ts)
        for d_idx in range(7, -1, -1):
            pw = max(10, round(14 * ts)) if d_idx == item_idx else max(5, round(6 * ts))
            px -= pw
            rd.rounded_rectangle(
                [px, pill_y, px + pw, pill_y + pill_h],
                radius=2,
                fill=acc if d_idx == item_idx else h2rgba(p["panel2"]),
            )
            px -= max(3, round(4 * ts))

        y_rule = ry0 + round(rh * 0.38)
        acc_bar_w = max(42, round(52 * ts))
        rd.rectangle([tx0, y_rule, tx0 + acc_bar_w, y_rule + 2], fill=acc)
        rd.rectangle([tx0 + acc_bar_w, y_rule + 1, tx1, y_rule + 2], fill=h2rgba(p["ink"], 34))

        y_path = ry0 + round(rh * 0.445)
        rd.text((tx0, y_path), item["path"], font=f_path, fill=acc)

        y_spec_top = ry0 + round(rh * 0.595)
        y_spec_mid = ry0 + round(rh * 0.77)
        y_spec_bot = ry1 - max(8, round(9 * ts))
        mid_x = tx0 + (tx1 - tx0) // 2 - round(4 * ts)
        rd.rectangle([tx0, y_spec_mid, tx1, y_spec_mid + 1], fill=h2rgba(p["ink"], 22))
        rd.rectangle([mid_x, y_spec_top, mid_x + 1, y_spec_bot], fill=h2rgba(p["ink"], 24))

        col_w = (tx1 - tx0) // 2 - round(12 * ts)
        for s_idx, (sk, sv) in enumerate(item["specs"]):
            col_i, row_i = s_idx % 2, s_idx // 2
            sx = tx0 if col_i == 0 else mid_x + max(10, round(12 * ts))
            ky = y_spec_top if row_i == 0 else y_spec_mid + max(3, round(4 * ts))
            vy = ky + max(11, round(12 * ts))
            val_txt = sv
            while rd.textbbox((0, 0), val_txt, font=f_val)[2] > col_w and len(val_txt) > 8:
                val_txt = val_txt[:-2] + "…"
            rd.text((sx, ky), sk, font=f_key, fill=muted)
            rd.text((sx, vy), val_txt, font=f_val, fill=ink)

    r_rad = max(7, round(8 * sc))
    rd.rounded_rectangle([rx0, ry0, rx1, ry1], radius=r_rad, outline=p["recess_line"], width=1)
    right_rgba = right_rgb.convert("RGBA")
    rmask = Image.new("L", (spec.w, spec.h), 0)
    ImageDraw.Draw(rmask).rounded_rectangle([rx0, ry0, rx1, ry1], radius=r_rad, fill=255)
    right_rgba.putalpha(rmask)
    canvas.alpha_composite(right_rgba)
    return canvas


# ---------------------------------------------------------------------------
# Ambient Video Wallpaper & Console Gallery Screensaver (All 5 Resolutions!)
# ---------------------------------------------------------------------------
_BAYER_4X4 = (
    (0, 8, 2, 10),
    (12, 4, 14, 6),
    (3, 11, 1, 9),
    (15, 7, 13, 5),
)


def _clamp01(x: float) -> float:
    return 0.0 if x <= 0.0 else (1.0 if x >= 1.0 else x)


def _smoothstep(u: float) -> float:
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _ease_out_cubic(u: float) -> float:
    u = _clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def _ease_in_quad(u: float) -> float:
    u = _clamp01(u)
    return u * u


def _lerp_rgb(c0: tuple[int, int, int], c1: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (
        int(round(c0[0] + (c1[0] - c0[0]) * t)),
        int(round(c0[1] + (c1[1] - c0[1]) * t)),
        int(round(c0[2] + (c1[2] - c0[2]) * t)),
    )


def _paste_faded(
    frame_rgb: Image.Image,
    rgb: Image.Image,
    alpha: Image.Image,
    pos: tuple[int, int],
    factor: float,
) -> None:
    """Composite tight-bbox RGB+Alpha layer onto opaque RGB without dark-fringe premult bugs."""
    if factor <= 0.001:
        return
    if factor >= 0.999:
        frame_rgb.paste(rgb, pos, mask=alpha)
    else:
        lut = [round(i * factor) for i in range(256)]
        frame_rgb.paste(rgb, pos, mask=alpha.point(lut))


def _make_bayer_tiles(size: tuple[int, int], amp: float = 10.0) -> tuple[Image.Image, Image.Image]:
    """Return stationary 4x4 Bayer positive/negative offset L-images tiled to `size`."""
    add4 = Image.new("L", (4, 4), 0)
    sub4 = Image.new("L", (4, 4), 0)
    apx, spx = add4.load(), sub4.load()
    for y in range(4):
        for x in range(4):
            d = int(round(((_BAYER_4X4[y][x] / 15.0) - 0.5) * amp))
            if d > 0:
                apx[x, y] = d
            elif d < 0:
                spx[x, y] = -d
    w, h = size
    add_full = Image.new("L", size, 0)
    sub_full = Image.new("L", size, 0)
    for ty in range(0, h, 4):
        for tx in range(0, w, 4):
            add_full.paste(add4, (tx, ty))
            sub_full.paste(sub4, (tx, ty))
    return add_full, sub_full


def encode_mp4_loop(
    frames_dir: Path,
    out_mp4: Path,
    fps: int = 10,
    q: int = 3,
    gop: int = 60,
) -> None:
    """Encode looping MP4 using lightweight MPEG-4 for CPU-only muOS FFmpeg decode."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg, "-y", "-loglevel", "error",
        "-framerate", str(fps),
        "-i", str(frames_dir / "f_%04d.png"),
        "-vf", (
            "scale=in_range=full:out_color_matrix=bt601:out_range=tv:"
            "flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p"
        ),
        "-c:v", "mpeg4",
        "-q:v", str(q),
        "-bf", "0",
        "-g", str(gop),
        "-mbd", "rd",
        "-trellis", "1",
        "-cmp", "2", "-subcmp", "2",
        "-mpv_flags", "+mv0+cbp_rd",
        "-an",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True)


def render_ambient_wall_frame(
    pal_name: str,
    t_norm: float,
    base_bg: Image.Image,
    spec: ResolutionSpec,
    grid_overlay: Image.Image,
) -> Image.Image:
    p = PALETTES[pal_name]
    is_dark = p["mode"] == "dark"
    img = base_bg.convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")

    breath = 0.5 + 0.5 * math.sin(t_norm * 2.0 * math.pi)
    if is_dark:
        lr, lg, lb = p["rgb_left"]
        rr, rg, rb = p["rgb_right"]
    else:
        # Warm golden-ochre sunlit glow clearly visible on archival cream paper
        lr, lg, lb = (196, 132, 68)
        rr, rg, rb = (168, 92, 74)
    max_r = int(min(spec.w, spec.h) * 0.40)
    step = max(6, max_r // 22)
    ly = int(spec.h * 0.68)
    lx1, lx2 = int(spec.w * 0.14), int(spec.w * 0.86)
    for rad in range(max_r, 14, -step):
        al = int((1.0 - rad / (max_r + 10)) * ((8 + 5 * breath) if is_dark else (7 + 6 * breath)))
        d.ellipse([lx1 - rad, ly - rad, lx1 + rad, ly + rad], fill=(lr, lg, lb, al))
        d.ellipse([lx2 - rad, ly - rad, lx2 + rad, ly + rad], fill=(rr, rg, rb, al))

    drift_x = int(-spec.w * 0.25 + t_norm * spec.w * 1.5)
    bw = int(spec.w * 0.15)
    skew = int(spec.w * 0.11)
    # Identical single gliding sheen geometry on both Dark & Light (true day/night twin!)
    bar_col = (255, 255, 255, 9) if is_dark else (176, 146, 110, 22)
    d.polygon([(drift_x, 0), (drift_x + bw, 0), (drift_x + bw - skew, spec.h), (drift_x - skew, spec.h)], fill=bar_col)

    # Identical twinkling pixel stars nestled inside the architectural gutters on both Dark & Light!
    sc = spec.scale_min
    g_y1 = spec.stage_y0 + spec.banner_h + spec.gutter // 2
    g_y2 = spec.stage_y0 + spec.banner_h + spec.gutter + spec.cell_h + spec.gutter // 2
    col_gx = [
        spec.margin + c * spec.cell_w + (c - 1) * spec.gutter + spec.gutter // 2
        for c in (1, 2, 3)
    ]
    stars = [
        (int(spec.w * 0.13), g_y1, 0.0),
        (int(spec.w * 0.87), g_y1, 0.35),
        (col_gx[0], g_y1, 0.18),
        (col_gx[1], g_y1, 0.85),
        (col_gx[2], g_y1, 0.52),
        (int(spec.w * 0.25), g_y2, 0.20),
        (col_gx[0], g_y2, 0.66),
        (col_gx[1], g_y2, 0.70),
        (col_gx[2], g_y2, 0.31),
        (int(spec.w * 0.75), g_y2, 0.55),
    ]
    sr, sg, sb = h2rgb(p["gold"])
    for sx, sy, ph in stars:
        tw = 0.5 + 0.5 * math.sin((t_norm + ph) * 2.0 * math.pi)
        al = int((35 + 155 * (tw ** 2)) if is_dark else (50 + 165 * (tw ** 2)))
        arm = max(2, round((3 if tw > 0.55 else 2) * sc))
        d.line([(sx - arm, sy), (sx + arm, sy)], fill=(sr, sg, sb, al), width=1)
        d.line([(sx, sy - arm), (sx, sy + arm)], fill=(sr, sg, sb, al), width=1)

    comp = Image.alpha_composite(img.convert("RGBA"), grid_overlay)
    return draw_wall_chrome_dividers(comp, pal_name, spec).convert("RGB")


def render_screensaver_mp4(pal_name: str, spec: ResolutionSpec, out_mp4: Path) -> None:
    """Render native 21s 12fps out-in Console Gallery Reel MP4 for `spec` (MPEG-4)."""
    if not shutil.which("ffmpeg"):
        return
    p = PALETTES[pal_name]
    is_dark = p["mode"] == "dark"
    fps = 12
    in_f = 6
    hold_f = 22
    out_f = 5
    gap_f = 3
    per_slide = in_f + hold_f + out_f + gap_f  # 36 frames = 3.00s per specimen
    t_tr = out_f + gap_f + in_f  # 14 frames for smooth corner-bracket accent morph
    n_slides = len(SCREENSAVER_REEL)
    total = n_slides * per_slide
    sc = spec.scale_min

    f_title = load_font(FONT_SANS_BOLD, max(16, round(17 * sc)))
    f_sub = load_font(FONT_MONO_BOLD, max(10, round(11 * sc)))
    if is_dark:
        base_bg = draw_dither_bg(spec.w, spec.h, "0B0916", "06050D", (255, 255, 255, 8)).convert("RGB")
        bg_ref = (8, 7, 16)
        title_rgb_col = (246, 241, 230)
        spark_rgb = (255, 210, 77)
        sh_rgba = (0, 0, 0, 145)
        bracket_alpha = 145
        halo_peak = 36
    else:
        base_bg = draw_dither_bg(spec.w, spec.h, "F8F4EC", "EFE8DC", (92, 76, 56, 12)).convert("RGB")
        bg_ref = (244, 239, 230)
        title_rgb_col = (36, 29, 46)
        spark_rgb = (176, 108, 24)
        sh_rgba = (92, 76, 56, 42)
        bracket_alpha = 135
        halo_peak = 20

    cx = spec.w // 2
    cy_art = int(spec.h * 0.43)
    max_art_w = int(spec.w * 0.46)
    max_art_h = int(spec.h * 0.46)
    y_title = int(spec.h * 0.775)
    y_rule = int(spec.h * 0.818) & ~1
    y_sub = int(spec.h * 0.855)
    r_thick = max(2, round(2 * sc))

    # Even-aligned corner bracket geometry (avoids 2x2 yuv420p chroma bleed)
    m_off = round(28 * sc) & ~1
    b_len = max(8, round(18 * sc) & ~1)
    b_thick = max(2, round(2 * sc))
    x_right = (spec.w - m_off - b_thick) & ~1
    y_bot = (spec.h - m_off - b_thick) & ~1
    bracket_rects = (
        (m_off, m_off, m_off + b_len - 1, m_off + b_thick - 1),
        (m_off, m_off, m_off + b_thick - 1, m_off + b_len - 1),
        (x_right + b_thick - b_len, m_off, x_right + b_thick - 1, m_off + b_thick - 1),
        (x_right, m_off, x_right + b_thick - 1, m_off + b_len - 1),
        (m_off, y_bot, m_off + b_len - 1, y_bot + b_thick - 1),
        (m_off, y_bot + b_thick - b_len, m_off + b_thick - 1, y_bot + b_thick - 1),
        (x_right + b_thick - b_len, y_bot, x_right + b_thick - 1, y_bot + b_thick - 1),
        (x_right, y_bot + b_thick - b_len, x_right + b_thick - 1, y_bot + b_thick - 1),
    )

    # Pre-build stationary radial halo alpha mask with 4x4 Bayer ordered dither
    halo_r = int(min(spec.w, spec.h) * 0.34)
    halo_pad = max(12, round(halo_r * 0.14))
    halo_sz = (halo_r + halo_pad) * 2
    halo_c = halo_r + halo_pad
    halo_mask_raw = Image.new("L", (halo_sz, halo_sz), 0)
    hd = ImageDraw.Draw(halo_mask_raw)
    for rad in range(halo_r, 8, -max(6, halo_r // 18)):
        al = int(round((1.0 - rad / (halo_r + 8)) * halo_peak))
        hd.ellipse([halo_c - rad, halo_c - rad, halo_c + rad, halo_c + rad], fill=al)
    halo_mask_raw = halo_mask_raw.filter(ImageFilter.GaussianBlur(radius=max(6.0, halo_r / 14.0)))
    bayer_add, bayer_sub = _make_bayer_tiles((halo_sz, halo_sz), amp=10.0 if is_dark else 6.0)
    halo_nonzero = halo_mask_raw.point([0] + [255] * 255)
    halo_dithered = ImageChops.subtract(ImageChops.add(halo_mask_raw, bayer_add), bayer_sub)
    halo_alpha_base = Image.composite(halo_dithered, halo_mask_raw, halo_nonzero)
    hx0, hy0 = cx - halo_c, cy_art - halo_c

    def _text_layer(text: str, font: ImageFont.FreeTypeFont, rgb_col: tuple[int, int, int], y_mid: int):
        mask = Image.new("L", (spec.w, spec.h), 0)
        ImageDraw.Draw(mask).text((cx, y_mid), text, font=font, fill=255, anchor="mm")
        bb = mask.getbbox()
        if not bb:
            empty = Image.new("RGB", (1, 1), rgb_col)
            return empty, Image.new("L", (1, 1), 0), cx, y_mid
        m_crop = mask.crop(bb)
        return Image.new("RGB", m_crop.size, rgb_col), m_crop, bb[0], bb[1]

    slides = []
    accents_rgb: list[tuple[int, int, int]] = []
    for cid, title, sub, acc_hex in SCREENSAVER_REEL:
        acc_rgb = h2rgb(acc_hex)
        accents_rgb.append(acc_rgb)
        ar, ag, ab = acc_rgb
        if is_dark:
            lr = int(round(ar + (246 - ar) * 0.42))
            lg = int(round(ag + (241 - ag) * 0.42))
            lb = int(round(ab + (230 - ab) * 0.42))
            sub_rgb = ensure_contrast_against(f"{lr:02X}{lg:02X}{lb:02X}", bg_ref, min_cr=7.8)
        else:
            sub_rgb = ensure_contrast_against(acc_hex, bg_ref, min_cr=5.4)

        halo_rgb_im = Image.new("RGB", halo_alpha_base.size, acc_rgb)

        art_path = (DEVICES_DIR / "neoretro_emblem.png") if cid == "emblem" else (CONSOLES_DIR / f"console_{cid}.png")
        art = Image.open(art_path).convert("RGBA")
        bbox = art.getbbox()
        if bbox:
            art = art.crop(bbox)
        iw, ih = art.size
        fsc = min(max_art_w / iw, max_art_h / ih)
        nw, nh = max(1, int(round(iw * fsc))), max(1, int(round(ih * fsc)))
        art_r = art.convert("RGBa").resize((nw, nh), Image.Resampling.LANCZOS).convert("RGBA")
        art_rgb = art_r.convert("RGB")
        art_a = art_r.getchannel("A")
        ax0, ay0 = (spec.w - nw) // 2, cy_art - nh // 2

        # Detached contact shadow on tight bbox
        sh_mask = Image.new("L", (spec.w, spec.h), 0)
        sh_rx, sh_ry = int(nw * 0.42), max(6, round(8 * sc))
        sh_cy = ay0 + nh + round(4 * sc)
        ImageDraw.Draw(sh_mask).ellipse([cx - sh_rx, sh_cy - sh_ry, cx + sh_rx, sh_cy + sh_ry], fill=sh_rgba[3])
        sh_mask = sh_mask.filter(ImageFilter.GaussianBlur(radius=7.0 * sc))
        sbb = sh_mask.getbbox() or (0, 0, 1, 1)
        sh_a = sh_mask.crop(sbb)
        sh_rgb_im = Image.new("RGB", sh_a.size, sh_rgba[:3])
        sx0, sy0 = sbb[0], sbb[1]

        t_rgb, t_a, tx0, ty0 = _text_layer(title, f_title, title_rgb_col, y_title)
        u_rgb, u_a, ux0, uy0 = _text_layer(sub, f_sub, sub_rgb, y_sub)

        slides.append({
            "halo_rgb": halo_rgb_im,
            "art_rgb": art_rgb,
            "art_a": art_a,
            "ax0": ax0,
            "ay0": ay0,
            "sh_rgb": sh_rgb_im,
            "sh_a": sh_a,
            "sx0": sx0,
            "sy0": sy0,
            "t_rgb": t_rgb,
            "t_a": t_a,
            "tx0": tx0,
            "ty0": ty0,
            "u_rgb": u_rgb,
            "u_a": u_a,
            "ux0": ux0,
            "uy0": uy0,
            "sub_rgb": sub_rgb,
        })

    sp_pts = (
        (int(spec.w * 0.24), int(spec.h * 0.26), 0.0),
        (int(spec.w * 0.76), int(spec.h * 0.29), 1.8),
        (int(spec.w * 0.27), int(spec.h * 0.59), 3.4),
        (int(spec.w * 0.74), int(spec.h * 0.56), 4.9),
    )

    q = 3 if (spec.w * spec.h <= 720 * 720 or is_dark) else 4
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        for fi in range(total):
            s_idx = fi // per_slide
            local_f = fi % per_slide
            sl = slides[s_idx]

            # Determine lifecycle stage: in -> hold -> out -> gap
            if local_f < in_f:
                k = local_f
                u = (k + 1) / (in_f + 1)
                halo_a = _smoothstep(u)
                art_a_f = _smoothstep(u)
                dy_art = round(12.0 * sc * (1.0 - _ease_out_cubic(u)))
                sh_a_f = art_a_f ** 1.35
                u_txt = k / in_f
                txt_a_f = _smoothstep(u_txt)
                dy_txt = round(6.0 * sc * (1.0 - _ease_out_cubic(u_txt)))
                rule_w_scale = 0.20 + 0.80 * _ease_out_cubic(u_txt)
                sparkle_a_f = _smoothstep(_clamp01((k - 1) / in_f))
                t_idx = out_f + gap_f + k
                p_tr = _smoothstep((t_idx + 1) / (t_tr + 1))
                b_col = _lerp_rgb(accents_rgb[(s_idx - 1) % n_slides], accents_rgb[s_idx], p_tr)
            elif local_f < in_f + hold_f:
                bob_t = (local_f - in_f) / hold_f
                halo_a = 1.0
                art_a_f = 1.0
                dy_art = round(-4.0 * sc * math.sin(2.0 * math.pi * bob_t))
                sh_a_f = 1.0
                txt_a_f = 1.0
                dy_txt = 0
                rule_w_scale = 1.0
                sparkle_a_f = 1.0
                b_col = accents_rgb[s_idx]
            elif local_f < in_f + hold_f + out_f:
                k = local_f - (in_f + hold_f)
                u = (k + 1) / (out_f + 1)
                art_a_f = 1.0 - _smoothstep(u)
                halo_a = art_a_f
                sh_a_f = art_a_f ** 1.35
                sparkle_a_f = art_a_f ** 1.5
                bob_cont = -4.0 * sc * math.sin(2.0 * math.pi * (local_f - in_f) / hold_f)
                dy_art = round(bob_cont * (1.0 - _smoothstep(u)) - 10.0 * sc * _ease_in_quad(u))
                u_txt = _clamp01((k + 1) / out_f)
                txt_a_f = 1.0 - _smoothstep(u_txt)
                dy_txt = round(-6.0 * sc * _ease_in_quad(u_txt))
                rule_w_scale = 1.0 - 0.75 * _ease_in_quad(u_txt)
                p_tr = _smoothstep((k + 1) / (t_tr + 1))
                b_col = _lerp_rgb(accents_rgb[s_idx], accents_rgb[(s_idx + 1) % n_slides], p_tr)
            else:
                k = local_f - (in_f + hold_f + out_f)
                halo_a = art_a_f = sh_a_f = txt_a_f = sparkle_a_f = 0.0
                dy_art = dy_txt = 0
                rule_w_scale = 0.0
                t_idx = out_f + k
                p_tr = _smoothstep((t_idx + 1) / (t_tr + 1))
                b_col = _lerp_rgb(accents_rgb[s_idx], accents_rgb[(s_idx + 1) % n_slides], p_tr)

            frame = base_bg.copy()
            _paste_faded(frame, sl["halo_rgb"], halo_alpha_base, (hx0, hy0), halo_a)
            _paste_faded(frame, sl["sh_rgb"], sl["sh_a"], (sl["sx0"], sl["sy0"]), sh_a_f)
            _paste_faded(frame, sl["art_rgb"], sl["art_a"], (sl["ax0"], sl["ay0"] + dy_art), art_a_f)
            _paste_faded(frame, sl["t_rgb"], sl["t_a"], (sl["tx0"], sl["ty0"] + dy_txt), txt_a_f)
            _paste_faded(frame, sl["u_rgb"], sl["u_a"], (sl["ux0"], sl["uy0"] + dy_txt), txt_a_f)

            d = ImageDraw.Draw(frame, "RGBA")
            if txt_a_f > 0.005:
                half_w = max(2, round(54 * sc * rule_w_scale))
                ry = y_rule + dy_txt
                d.rectangle(
                    [cx - half_w, ry, cx + half_w, ry + r_thick - 1],
                    fill=(*sl["sub_rgb"], int(round(235 * txt_a_f))),
                )

            if sparkle_a_f > 0.005:
                tw_t = (local_f - in_f) / hold_f
                for sx, sy, ph in sp_pts:
                    tw = 0.5 + 0.5 * math.sin(tw_t * 2.0 * math.pi + ph)
                    al = int(round((20 + 145 * (tw ** 2)) * sparkle_a_f))
                    if al > 1:
                        arm = max(2, round((4 if tw > 0.6 else 2) * sc))
                        d.line([(sx - arm, sy), (sx + arm, sy)], fill=(*spark_rgb, al), width=1)
                        d.line([(sx, sy - arm), (sx, sy + arm)], fill=(*spark_rgb, al), width=1)

            b_rgba = (*b_col, bracket_alpha)
            for rect in bracket_rects:
                d.rectangle(rect, fill=b_rgba)

            frame.save(td_p / f"f_{fi:04d}.png")
        encode_mp4_loop(td_p, out_mp4, fps=fps, q=q, gop=per_slide)


# ---------------------------------------------------------------------------
# Generic Transition & Splash Screens (All 5 Resolutions, ZERO RG40XXH text!)
# Static-only splashes: muxsplash.c renders these PNGs 100% statically, with no
# fake segmented progress bars or fake battery telemetry. Calm status pill
# instead. `reset` / `warn` kept verbatim; RELEASE_SEMVER untouched.
# ---------------------------------------------------------------------------
def _render_splash_card(
    pal_name: str,
    spec: ResolutionSpec,
    header_bg_hex: str,
    header_label: str,
    hero_path: Path,
    headline: str,
    subline: str,
    sub_accent_hex: str,
    bar_fill_hex: str,
    halo_hex: str,
    status_pill_text: str = "",
    draw_bios_rings: bool = False,
    draw_crt_horizon: bool = False,
) -> Image.Image:
    p = PALETTES[pal_name]
    is_dark = p["mode"] == "dark"
    sc = spec.scale_min
    f_big = load_font(FONT_SANS_BOLD, max(20, round(24 * sc)))
    f_sub = load_font(FONT_MONO_BOLD, max(10, round(11 * sc)))
    f_tag = load_font(FONT_MONO_BOLD, max(9, round(10 * sc)))

    img = draw_dither_bg(spec.w, spec.h, p["bg"], p["bg2"], p["dot"]).convert("RGBA")
    ar, ag, ab = h2rgb(halo_hex)
    cd = ImageDraw.Draw(img, "RGBA")
    m_off = round(24 * sc)
    b_len = round(18 * sc)
    for x, y, dx, dy in (
        (m_off, m_off, b_len, b_len),
        (spec.w - m_off, m_off, -b_len, b_len),
        (m_off, spec.h - m_off, b_len, -b_len),
        (spec.w - m_off, spec.h - m_off, -b_len, -b_len),
    ):
        cd.line([(x, y), (x + dx, y)], fill=(ar, ag, ab, 155), width=2)
        cd.line([(x, y), (x, y + dy)], fill=(ar, ag, ab, 155), width=2)

    card_w = min(spec.w - round(84 * sc), round(472 * sc))
    card_h = min(spec.h - round(64 * sc), round(396 * sc))
    cx = spec.w // 2
    x0 = cx - card_w // 2
    y0 = (spec.h - card_h) // 2

    draw_retro_box(
        img,
        x0,
        y0,
        card_w,
        card_h,
        h2rgba(p["panel"]),
        h2rgba(p["border"]),
        h2rgba(p["hi"], 180 if is_dark else 230),
        p["sh"],
        r=max(12, round(14 * sc)),
        shadow_off=max(3, round(4 * sc)),
    )

    pad = round(16 * sc)
    hdr_h = round(32 * sc)
    stage_top = y0 + pad + hdr_h + round(12 * sc)
    stage_h = round(card_h * 0.415)
    stage_bot = stage_top + stage_h

    rgb = img.convert("RGB")
    d = ImageDraw.Draw(rgb, "RGBA")
    # Unified monolithic header bar (matches Explore / Collection cards 1-to-1!)
    hdr_bg = h2rgba("2D264C") if is_dark else h2rgba("EAE2D3")
    hdr_fg = h2rgba("F6F1E6") if is_dark else h2rgba("241D2E")
    stripe_col = h2rgba(bar_fill_hex)
    stripe_w = max(4, round(5 * sc))
    d.rounded_rectangle([x0 + pad, y0 + pad, x0 + card_w - pad, y0 + pad + hdr_h], radius=6, fill=hdr_bg)
    d.rounded_rectangle([x0 + pad, y0 + pad, x0 + pad + stripe_w, y0 + pad + hdr_h], radius=3, fill=stripe_col)
    d.text((cx, y0 + pad + hdr_h // 2), header_label, font=f_sub, fill=hdr_fg, anchor="mm")

    d.rounded_rectangle(
        [x0 + pad, stage_top, x0 + card_w - pad, stage_bot],
        radius=9,
        fill=h2rgba(p["recess"]),
        outline=p["recess_line"],
        width=2,
    )
    scy = stage_top + stage_h // 2
    halo_r = int(stage_h * 0.42)
    for rad in range(halo_r, 10, -max(8, halo_r // 8)):
        al = int((1.0 - rad / (halo_r + 6)) * (22 if is_dark else 10))
        d.ellipse([cx - rad, scy - rad, cx + rad, scy + rad], fill=(ar, ag, ab, al))

    if draw_bios_rings:
        # Cleanly contained inside the recessed bay (max radius 0.42 * stage_h < 0.50 * stage_h!)
        for rr in (int(stage_h * 0.34), int(stage_h * 0.42)):
            d.arc([cx - rr, scy - rr, cx + rr, scy + rr], start=20, end=155, fill=(ar, ag, ab, 95), width=2)
            d.arc([cx - rr, scy - rr, cx + rr, scy + rr], start=200, end=335, fill=(ar, ag, ab, 95), width=2)

    rgb = draw_soft_contact_shadow(
        rgb,
        cx,
        stage_bot - round(16 * sc),
        int(card_w * 0.14),
        max(5, round(6 * sc)),
        (0, 0, 0, 120) if is_dark else (92, 76, 56, 40),
        blur_radius=5.5 * sc,
    )
    comp = rgb.convert("RGBA")
    hero = Image.open(hero_path).convert("RGBA")
    paste_fitted_bbox(comp, hero, cx, scy - round(4 * sc), int((card_w - 2 * pad) * 0.56), int(stage_h * 0.80))

    out = comp.convert("RGB")
    d = ImageDraw.Draw(out, "RGBA")
    ink = h2rgba(p["ink"])
    muted = h2rgba(p["muted"])
    sub_col = h2rgba(sub_accent_hex)
    bar_rgb = h2rgb(bar_fill_hex)

    d.text((cx, stage_bot + round(36 * sc)), headline, font=f_big, fill=ink, anchor="mm")
    d.text((cx, stage_bot + round(66 * sc)), subline, font=f_sub, fill=sub_col, anchor="mm")

    # Calm static status pill in the lower slot (replaces fake segmented bar /
    # fake 5/5 battery bar). Verified clear margin >= round(9 * sc) above and
    # below on all 5 resolutions against subline (stage_bot + round(66*sc))
    # and the bottom tag (y0 + card_h - round(24*sc)).
    if status_pill_text:
        pill_cy = stage_bot + round(95 * sc)
        pill_h = max(22, round(24 * sc))
        pill_r = pill_h // 2
        dot_r = max(3, round(3.5 * sc))
        dot_d = 2 * dot_r
        dot_gap = max(6, round(8 * sc))
        pad_x = max(12, round(14 * sc))

        pill_size = max(9, round(10 * sc))
        f_pill = load_font(FONT_MONO_BOLD, pill_size)
        bb = d.textbbox((0, 0), status_pill_text, font=f_pill)
        text_w = bb[2] - bb[0]
        avail_w = card_w - 2 * pad - round(20 * sc)
        while pill_size > 8 and pad_x + dot_d + dot_gap + text_w + pad_x > avail_w:
            pill_size -= 1
            f_pill = load_font(FONT_MONO_BOLD, pill_size)
            bb = d.textbbox((0, 0), status_pill_text, font=f_pill)
            text_w = bb[2] - bb[0]
        pill_w = min(avail_w, pad_x + dot_d + dot_gap + text_w + pad_x)

        # Centered around cx = spec.w // 2 (within 1-2px for inclusive PIL boxes)
        px0 = cx - pill_w // 2
        px1 = px0 + pill_w
        pill_top = pill_cy - pill_h // 2
        pill_bot = pill_cy + pill_h // 2

        pill_bg = h2rgba(p["recess"]) if is_dark else h2rgba(p["panel2"])
        pill_outline_w = 1 if sc < 1.3 else 2
        d.rounded_rectangle(
            [px0, pill_top, px1, pill_bot],
            radius=pill_r,
            fill=pill_bg,
            outline=p["recess_line"],
            width=pill_outline_w,
        )

        dot_cx = px0 + pad_x + dot_r
        d.ellipse(
            [dot_cx - dot_r, pill_cy - dot_r, dot_cx + dot_r, pill_cy + dot_r],
            fill=(*bar_rgb, 255),
        )
        d.text((dot_cx + dot_r + dot_gap, pill_cy), status_pill_text, font=f_pill, fill=ink, anchor="lm")

    d.text((cx, y0 + card_h - round(24 * sc)), f"NEORETRO  •  MUOS  •  {spec.w}x{spec.h}", font=f_tag, fill=muted, anchor="mm")
    return out


def render_transition_screen(pal_name: str, kind: str, spec: ResolutionSpec) -> Image.Image:
    p = PALETTES[pal_name]
    is_dark = p["mode"] == "dark"
    sc = spec.scale_min
    f_big = load_font(FONT_SANS_BOLD, max(22, round(28 * sc)))
    f_sub = load_font(FONT_MONO_BOLD, max(11, round(12 * sc)))
    f_tag = load_font(FONT_MONO_BOLD, max(9, round(10 * sc)))
    cx = spec.w // 2

    if kind == "bootlogo":
        img = draw_dither_bg(spec.w, spec.h, p["bg"], p["bg2"], p["dot"]).convert("RGB")
        d = ImageDraw.Draw(img, "RGBA")
        acc = h2rgba(p["accent"])
        ar, ag, ab = h2rgb(p["accent"])
        ink = h2rgba(p["ink"])
        muted = h2rgba(p["muted"])
        cy_em = int(spec.h * 0.39)
        halo_r = int(min(spec.w, spec.h) * 0.34)
        for rad in range(halo_r, 15, -max(12, halo_r // 10)):
            al = int((1.0 - rad / (halo_r + 6)) * (34 if is_dark else 18))
            d.ellipse([cx - rad, cy_em - rad, cx + rad, cy_em + rad], fill=(ar, ag, ab, al))
        m_off = round(26 * sc)
        b_len = round(20 * sc)
        for x, y, dx, dy in (
            (m_off, m_off, b_len, b_len),
            (spec.w - m_off, m_off, -b_len, b_len),
            (m_off, spec.h - m_off, b_len, -b_len),
            (spec.w - m_off, spec.h - m_off, -b_len, -b_len),
        ):
            d.line([(x, y), (x + dx, y)], fill=(ar, ag, ab, 170), width=2)
            d.line([(x, y), (x, y + dy)], fill=(ar, ag, ab, 170), width=2)

        d.text((cx, round(spec.h * 0.085)), "NEORETRO STUDIO  •  MUOS", font=f_tag, fill=muted, anchor="mm")
        hero = Image.open(DEVICES_DIR / "neoretro_emblem.png").convert("RGBA")
        hb = hero.getbbox()
        if hb:
            hero = hero.crop(hb)
        iw, ih = hero.size
        fsc = min(spec.w * 0.38 / iw, spec.h * 0.42 / ih)
        nw, nh = max(1, int(round(iw * fsc))), max(1, int(round(ih * fsc)))
        hx0, hy0 = cx - nw // 2, cy_em - nh // 2
        img = draw_soft_contact_shadow(
            img, cx, hy0 + nh + round(3 * sc), int(nw * 0.40), max(6, round(8 * sc)),
            (0, 0, 0, 125) if is_dark else (92, 76, 56, 42),
            blur_radius=7.0 * sc,
        )
        img_rgba = img.convert("RGBA")
        img_rgba.alpha_composite(hero.resize((nw, nh), Image.Resampling.LANCZOS), (hx0, hy0))
        img = img_rgba.convert("RGB")
        d = ImageDraw.Draw(img, "RGBA")
        d.text((cx, int(spec.h * 0.675)), "NEORETRO", font=f_big, fill=ink, anchor="mm")
        d.text((cx, int(spec.h * 0.742)), "MULTI-RESOLUTION MUOS THEME", font=f_sub, fill=acc, anchor="mm")

        # Static divider: single accent diamond flanked by muted rules
        # (replaces the 13-segment fake progress bar at int(spec.h * 0.805)).
        cy_div = int(spec.h * 0.812)
        half = max(4, round(5 * sc))
        gap = round(10 * sc)
        span = round(180 * sc)
        rule_col = h2rgba(p["muted"], 110)
        d.line([(cx - span // 2, cy_div), (cx - half - gap, cy_div)], fill=rule_col, width=2)
        d.line([(cx + half + gap, cy_div), (cx + span // 2, cy_div)], fill=rule_col, width=2)
        d.polygon(
            [(cx, cy_div - half), (cx + half, cy_div), (cx, cy_div + half), (cx - half, cy_div)],
            fill=acc,
        )
        d.text((cx, int(spec.h * 0.88)), f"BOOTING FRONTEND  •  {spec.w}x{spec.h} {spec.aspect_label}", font=f_tag, fill=muted, anchor="mm")
        return img

    if kind == "charge":
        return _render_splash_card(
            pal_name, spec,
            header_bg_hex="2D264C" if is_dark else "EAE2D3",
            header_label="BATTERY CHARGING  •  5V USB",
            hero_path=DEVICES_DIR / "neoretro_emblem.png",
            headline="CHARGING BATTERY",
            subline="INITIALIZING CHARGE MONITOR...",
            sub_accent_hex=p["accent2"],
            bar_fill_hex=p["accent2"],
            halo_hex=p["accent2"],
            status_pill_text="USB POWER DETECTED  •  PLEASE WAIT",
        )

    if kind == "reboot":
        return _render_splash_card(
            pal_name, spec,
            header_bg_hex="2D264C" if is_dark else "EAE2D3",
            header_label="SYSTEM CONTROL  •  WARM RESTART",
            hero_path=ICONS_DIR / "icon_reboot.png",
            headline="SYSTEM REBOOT",
            subline="SYNCING FILESYSTEMS  •  RELOADING MUOS",
            sub_accent_hex=p["accent2"],
            bar_fill_hex=p["accent2"],
            halo_hex=p["accent2"],
            draw_bios_rings=False,
            status_pill_text="RESTARTING  •  DO NOT REMOVE SD",
        )

    if kind == "shutdown":
        return _render_splash_card(
            pal_name, spec,
            header_bg_hex="2D264C" if is_dark else "EAE2D3",
            header_label="POWER MANAGEMENT  •  SAFE SHUTDOWN",
            hero_path=ICONS_DIR / "icon_shutdown.png",
            headline="SAFE SHUTDOWN",
            subline="UNMOUNTING STORAGE  •  FLUSHING CACHE",
            sub_accent_hex=p["accent"],
            bar_fill_hex=p["accent"],
            halo_hex=p["accent"],
            draw_crt_horizon=False,
            status_pill_text="POWERING OFF  •  DO NOT REMOVE SD",
        )

    if kind == "load":
        return _render_splash_card(
            pal_name, spec,
            header_bg_hex="2D264C" if is_dark else "EAE2D3",
            header_label="NEORETRO  •  CARTRIDGE LOADER",
            hero_path=ICONS_DIR / "icon_explore.png",
            headline="NOW LOADING...",
            subline="MOUNTING CORE  •  PREPARING DISPLAY",
            sub_accent_hex=p["accent"],
            bar_fill_hex=p["accent"],
            halo_hex=p["accent"],
            status_pill_text="LAUNCHING GAME  •  PLEASE WAIT",
        )

    if kind in ("reset", "warn"):
        is_warn = kind == "warn"
        img = Image.new("RGB", (spec.w, spec.h), (16, 9, 18))
        d = ImageDraw.Draw(img, "RGBA")
        hb = max(20, round(24 * sc))
        for y_bar in (0, spec.h - hb):
            d.rectangle([0, y_bar, spec.w, y_bar + hb], fill=(24, 12, 18, 255))
            for hx in range(-40, spec.w + 40, round(36 * sc)):
                w1 = round(18 * sc)
                sk = round(14 * sc)
                d.polygon([(hx, y_bar), (hx + w1, y_bar), (hx + w1 - sk, y_bar + hb), (hx - sk, y_bar + hb)], fill=(245, 158, 11, 225))
        cy_i = int(spec.h * 0.355)
        hr = round(130 * sc)
        for rad in range(hr, 15, -max(12, hr // 8)):
            al = int((1.0 - rad / (hr + 6)) * 46)
            d.ellipse([cx - rad, cy_i - rad, cx + rad, cy_i + rad], fill=(220, 38, 38, al))
        tri_w = round(62 * sc)
        tri_h = round(54 * sc)
        d.polygon([(cx, cy_i - tri_h), (cx + tri_w, cy_i + tri_h), (cx - tri_w, cy_i + tri_h)], fill=(220, 38, 38, 230), outline=(251, 191, 36, 255), width=4)
        d.rounded_rectangle([cx - round(6 * sc), cy_i - round(24 * sc), cx + round(6 * sc), cy_i + round(14 * sc)], radius=4, fill=(255, 250, 235, 255))
        d.ellipse([cx - round(7 * sc), cy_i + round(22 * sc), cx + round(7 * sc), cy_i + round(36 * sc)], fill=(255, 250, 235, 255))
        title = "SYSTEM RECOVERY" if is_warn else "EMERGENCY RESET"
        sub1 = "INITIALIZING ENVIRONMENT  •  PLEASE WAIT" if is_warn else "RECOVERY MODE  •  RESTORING SAFE STATE"
        sub2 = "DO NOT POWER OFF OR REMOVE STORAGE"
        d.text((cx, int(spec.h * 0.56)), title, font=f_big, fill=(255, 245, 235, 255), anchor="mm")
        d.text((cx, int(spec.h * 0.64)), sub1, font=f_sub, fill=(251, 191, 36, 255), anchor="mm")
        bw_box = min(spec.w - 40, round(400 * sc))
        by_box = int(spec.h * 0.72)
        d.rounded_rectangle([cx - bw_box // 2, by_box, cx + bw_box // 2, by_box + round(40 * sc)], radius=8, fill=(38, 14, 24, 240), outline=(239, 68, 68, 220), width=2)
        d.text((cx, by_box + round(20 * sc)), sub2, font=f_sub, fill=(254, 202, 202, 255), anchor="mm")
        d.text((cx, int(spec.h * 0.87)), f"NEORETRO  •  MUOS  •  {spec.w}x{spec.h}", font=f_tag, fill=(148, 163, 184, 210), anchor="mm")
        return img

    # Kiosk Mode Locked Splash
    return _render_splash_card(
        pal_name, spec,
        header_bg_hex="1F786E",
        header_label="KIOSK PROTECTION  •  SAFE PLAY MODE",
        hero_path=ICONS_DIR / "icon_config.png",
        headline="KIOSK MODE",
        subline="CONFIGURATION & SYSTEM TOOLS LOCKED",
        sub_accent_hex="56D4CA" if is_dark else "26756A",
        bar_fill_hex="56D4CA" if is_dark else "26756A",
        halo_hex=p["accent2"],
        status_pill_text="RESTRICTED ACCESS  •  TOOLS LOCKED",
    )


# ---------------------------------------------------------------------------
# Audio (Warm FM-Marimba UI SFX + Calm NeoRetro Studio BGM)
# ---------------------------------------------------------------------------
def write_wav_tone(path: Path, notes: list[tuple[float, float, float]], sr: int = 22050) -> None:
    samples: list[int] = []
    for freq, dur, amp in notes:
        n = int(sr * dur)
        for i in range(n):
            t = i / sr
            att = min(1.0, t / 0.0025)
            dec = math.exp(-t * (10.5 / max(0.02, dur)))
            env = att * dec
            v = (
                0.72 * math.sin(2.0 * math.pi * freq * t)
                + 0.22 * math.sin(2.0 * math.pi * freq * 2.0 * t)
                + 0.06 * math.sin(2.0 * math.pi * freq * 3.0 * t)
            )
            samples.append(int(max(-32767, min(32767, v * env * amp * 32767))))
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(struct.pack(f"<{len(samples)}h", *samples))


def write_bgm_ogg(out_ogg: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return
    sr = 22050
    chords = [
        [261.63, 329.63, 392.00, 493.88],
        [220.00, 261.63, 329.63, 392.00],
        [174.61, 220.00, 261.63, 329.63],
        [196.00, 246.94, 293.66, 392.00],
    ]
    dur_chord = 3.5
    total_s = dur_chord * len(chords)
    n_tot = int(sr * total_s)
    buf = bytearray(n_tot * 2)
    for i in range(n_tot):
        t = i / sr
        c_idx = int(t // dur_chord) % len(chords)
        lt = t % dur_chord
        ch = chords[c_idx]
        env = math.sin(min(1.0, lt / 0.65) * math.pi / 2.0) * math.sin(min(1.0, (dur_chord - lt) / 0.65) * math.pi / 2.0)
        pad = sum(math.sin(2.0 * math.pi * f * t) for f in ch) * 0.055 * env
        arp_i = int(lt / 0.4375) % len(ch)
        arp_t = lt % 0.4375
        arp_env = min(1.0, arp_t / 0.008) * math.exp(-arp_t * 7.5)
        arp = math.sin(2.0 * math.pi * (ch[arp_i] * 2.0) * t) * 0.036 * arp_env
        s = int(max(-32767, min(32767, (pad + arp) * 32767)))
        struct.pack_into("<h", buf, i * 2, s)
    out_ogg.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        wav_p = Path(td) / "bgm.wav"
        with wave.open(str(wav_p), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(bytes(buf))
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(wav_p), "-c:a", "libvorbis", "-q:a", "3", str(out_ogg)], check=True)


# ---------------------------------------------------------------------------
# Module Wallpapers (Dual-Vitrine with Built-In Right Frame + Fullwidth + Charge)
# ---------------------------------------------------------------------------
def render_dual_vitrine_wall(pal_name: str, base_bg: Image.Image, spec: ResolutionSpec) -> Image.Image:
    """Dual-vitrine wallpaper with EXACT mirror symmetry AND built-in right card frame!

    Standard Scrappy/Skraper raw boxart lands cleanly inside the right framed stage,
    while full NeoRetro Vitrine/Collection cards overlap right_box 1-to-1 seamlessly.
    """
    p = PALETTES[pal_name]
    is_dark = p["mode"] == "dark"
    img = base_bg.copy()
    lx0, ly0, lx1, ly1 = spec.left_box
    rx0, ry0, rx1, ry1 = spec.right_box

    # Left list container (3-layer NeoRetro chassis)
    draw_retro_box(
        img,
        x=lx0, y=ly0, w=lx1 - lx0, h=ly1 - ly0,
        fill=h2rgba(p["recess"], 242),
        border=h2rgba(p["border"]),
        hi=h2rgba(p["hi"], 175 if is_dark else 230),
        sh=p["sh"],
        r=spec.card_radius,
        shadow_off=spec.shadow_off,
    )

    # Right ambient showcase zone (soft borderless recess — raw covers of any aspect ratio float cleanly
    # and self-framed v3 NeoRetro cards carry their own 3-layer frame without a box-inside-a-box).
    cm = spec.card_metrics()
    ov = Image.new("RGBA", (spec.w, spec.h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov, "RGBA")
    d.rounded_rectangle(
        [rx0, ry0, rx1, ry1],
        radius=spec.card_radius,
        fill=h2rgba(p["recess"], 95 if is_dark else 110),
        outline=None,
    )
    dot_step = max(12, round(12 * spec.scale_min))
    dot_col = (255, 255, 255, 9) if is_dark else (92, 76, 56, 11)
    for dy in range(ry0 + dot_step, ry1 - dot_step // 2, dot_step):
        off = (((dy - ry0) // dot_step) % 2) * (dot_step // 2)
        for dx in range(rx0 + dot_step + off, rx1 - dot_step // 2, dot_step):
            d.rectangle([dx, dy, dx + 1, dy + 1], fill=dot_col)
    # Very faint corner ticks so the right stage feels intentional even when empty
    tc = h2rgba(p["accent"], 52 if is_dark else 60)
    tk = max(8, round(10 * spec.scale_min))
    pad = cm["pad"]
    for cx_k, cy_k, dx, dy in (
        (rx0 + pad + 4, ry0 + pad + 4, tk, tk),
        (rx1 - pad - 4, ry0 + pad + 4, -tk, tk),
        (rx0 + pad + 4, ry1 - pad - 4, tk, -tk),
        (rx1 - pad - 4, ry1 - pad - 4, -tk, -tk),
    ):
        d.line([(cx_k, cy_k), (cx_k + dx, cy_k)], fill=tc, width=1)
        d.line([(cx_k, cy_k), (cx_k, cy_k + dy)], fill=tc, width=1)

    out = Image.alpha_composite(img, ov)
    return draw_wall_chrome_dividers(out, pal_name, spec)


def render_fullwidth_vitrine_wall(pal_name: str, base_bg: Image.Image, spec: ResolutionSpec, kind: str = "default") -> Image.Image:
    p = PALETTES[pal_name]
    is_dark = p["mode"] == "dark"
    img = base_bg.copy()
    draw_retro_box(
        img,
        x=spec.stage_x0,
        y=spec.stage_y0,
        w=spec.stage_w - 1,
        h=spec.stage_h - 1,
        fill=h2rgba(p["recess"], 244),
        border=h2rgba(p["border"]),
        hi=h2rgba(p["hi"], 175 if is_dark else 230),
        sh=p["sh"],
        r=spec.card_radius,
        shadow_off=spec.shadow_off,
    )
    if kind in ("muxconfig", "muxapp", "muxinfo"):
        ov = Image.new("RGBA", (spec.w, spec.h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov, "RGBA")
        col = h2rgba(p["accent"] if kind == "muxconfig" else (p["accent2"] if kind == "muxinfo" else p["gold"]), 18 if is_dark else 15)
        sc = spec.scale_min
        if kind == "muxconfig":
            cx, cy = spec.stage_x1 - round(54 * sc), spec.stage_y1 - round(42 * sc)
            for r in (round(42 * sc), round(70 * sc), round(98 * sc)):
                d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=2)
        elif kind == "muxapp":
            st = round(28 * sc)
            for gx in range(spec.stage_x1 - round(154 * sc), spec.stage_x1 - 12, st):
                for gy in range(spec.stage_y1 - round(128 * sc), spec.stage_y1 - 12, st):
                    d.rounded_rectangle([gx, gy, gx + round(16 * sc), gy + round(16 * sc)], radius=3, outline=col, width=1)
        elif kind == "muxinfo":
            pts = []
            bx0 = spec.stage_x1 - round(190 * sc)
            by = spec.stage_y1 - round(48 * sc)
            for dx in range(0, round(176 * sc), 5):
                dy = int(math.sin(dx * 0.08) * 14 * sc)
                pts.append((bx0 + dx, by + dy))
            if len(pts) > 1:
                d.line(pts, fill=col, width=2)
        img = Image.alpha_composite(img, ov)
    return draw_wall_chrome_dividers(img, pal_name, spec)


def render_module_wall(pal_name: str, kind: str, base_bg: Image.Image, spec: ResolutionSpec) -> Image.Image:
    if kind in ("muxconfig", "muxapp", "muxinfo"):
        return render_fullwidth_vitrine_wall(pal_name, base_bg, spec, kind=kind)
    p = PALETTES[pal_name]
    is_dark = p["mode"] == "dark"
    sc = spec.scale_min
    img = base_bg.copy()
    cx = spec.w // 2

    if kind == "muxcharge":
        # Unified 472x396 card geometry + corner brackets matching charge / reboot / shutdown 1-to-1!
        f_sub = load_font(FONT_MONO_BOLD, max(10, round(11 * sc)))
        f_tag = load_font(FONT_MONO_BOLD, max(9, round(10 * sc)))
        ar, ag, ab = h2rgb(p["accent2"])
        m_off = round(24 * sc)
        b_len = round(18 * sc)
        cd = ImageDraw.Draw(img, "RGBA")
        for x, y, dx, dy in (
            (m_off, m_off, b_len, b_len),
            (spec.w - m_off, m_off, -b_len, b_len),
            (m_off, spec.h - m_off, b_len, -b_len),
            (spec.w - m_off, spec.h - m_off, -b_len, -b_len),
        ):
            cd.line([(x, y), (x + dx, y)], fill=(ar, ag, ab, 155), width=2)
            cd.line([(x, y), (x, y + dy)], fill=(ar, ag, ab, 155), width=2)

        cw = min(spec.w - round(84 * sc), round(472 * sc))
        ch = min(spec.h - round(64 * sc), round(396 * sc))
        x0 = cx - cw // 2
        y0 = (spec.h - ch) // 2
        draw_retro_box(
            img, x=x0, y=y0, w=cw, h=ch,
            fill=h2rgba(p["panel"], 255), border=h2rgba(p["border"]),
            hi=h2rgba(p["hi"], 180 if is_dark else 230), sh=p["sh"],
            r=max(12, round(14 * sc)), shadow_off=max(3, round(4 * sc)),
        )
        rgb = img.convert("RGB")
        rd = ImageDraw.Draw(rgb, "RGBA")
        pad = round(16 * sc)
        hdr_h = round(32 * sc)
        hdr_bg = h2rgba("2D264C") if is_dark else h2rgba("EAE2D3")
        hdr_fg = h2rgba("F6F1E6") if is_dark else h2rgba("241D2E")
        stripe_w = max(4, round(5 * sc))
        rd.rounded_rectangle([x0 + pad, y0 + pad, x0 + cw - pad, y0 + pad + hdr_h], radius=6, fill=hdr_bg)
        rd.rounded_rectangle([x0 + pad, y0 + pad, x0 + pad + stripe_w, y0 + pad + hdr_h], radius=3, fill=(ar, ag, ab, 255))
        rd.text((cx, y0 + pad + hdr_h // 2), "BATTERY MONITOR  •  CHARGING", font=f_sub, fill=hdr_fg, anchor="mm")

        # Recessed bay framing muOS CHARGER_Y_POS text cleanly on every resolution
        bay_top = y0 + pad + hdr_h + round(12 * sc)
        bay_bot = max(spec.charger_y_pos + round(44 * sc), bay_top + round(88 * sc))
        rd.rounded_rectangle([x0 + pad, bay_top, x0 + cw - pad, bay_bot], radius=9, fill=h2rgba(p["recess"], 255), outline=p["recess_line"], width=2)

        # Clean lower hero showcase — NO hard circle, only soft Gaussian contact shadow beneath device!
        cy_art = (bay_bot + (y0 + ch - round(34 * sc))) // 2 - round(4 * sc)
        rgb = draw_soft_contact_shadow(
            rgb, cx, cy_art + round(56 * sc), round(68 * sc), max(5, round(6 * sc)),
            (0, 0, 0, 115) if is_dark else (92, 76, 56, 38),
            blur_radius=6.0 * sc,
        )
        comp = rgb.convert("RGBA")
        hero = Image.open(DEVICES_DIR / "neoretro_emblem.png").convert("RGBA")
        paste_fitted_bbox(comp, hero, cx, cy_art, round(176 * sc), round(120 * sc))
        out = comp.convert("RGB")
        ImageDraw.Draw(out, "RGBA").text(
            (cx, y0 + ch - round(24 * sc)), f"NEORETRO  •  MUOS  •  {spec.w}x{spec.h}", font=f_tag, fill=h2rgba(p["muted"]), anchor="mm"
        )
        return out

    # muxmessage
    mw = min(spec.w - round(64 * sc), round(528 * sc))
    mh = min(spec.h - round(120 * sc), round(220 * sc))
    draw_retro_box(
        img, x=cx - mw // 2, y=(spec.h - mh) // 2, w=mw, h=mh,
        fill=h2rgba(p["panel"], 248), border=h2rgba(p["accent"]),
        hi=h2rgba(p["hi"], 170), sh=p["sh"], r=max(10, round(12 * sc)), shadow_off=max(3, round(4 * sc)),
    )
    return draw_wall_chrome_dividers(img, pal_name, spec).convert("RGB")


def render_none_box(pal_name: str, spec: ResolutionSpec, explore_icon: Image.Image) -> Image.Image:
    """Right-pane self-framed fallback card (`card_w x card_h`, `NRV_Card=v3`) for unscraped ROMs."""
    p = PALETTES[pal_name]
    is_dark = p["mode"] == "dark"
    cm = spec.card_metrics()
    canvas_w, canvas_h = cm["card_w"], cm["card_h"]
    sh_off = int(cm["shadow_off"])
    x0, y0, x1, y1 = cm["card"]
    cw, ch = x1 - x0 + 1, y1 - y0 + 1
    sc = spec.scale_min

    nb = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    if sh_off > 0:
        ImageDraw.Draw(nb, "RGBA").rounded_rectangle(
            [x0 + sh_off, y0 + sh_off, x1 + sh_off, y1 + sh_off],
            radius=spec.card_radius,
            fill=p["sh"],
        )

    card_bg = h2rgb(p["panel"])
    card_bd = h2rgb(p["border"])
    hdr_bg = (45, 38, 76) if is_dark else (229, 218, 198)
    hdr_fg = (246, 241, 230) if is_dark else (36, 29, 46)
    stage_bg = h2rgb(p["recess"])
    stage_bd = (65, 56, 107) if is_dark else (201, 186, 159)
    pill_bg = h2rgb(p["panel2"])
    pill_fg = h2rgb(p["muted"])
    title_fg = h2rgb(p["ink"])
    sub_fg = h2rgb(p["muted"])
    ar, ag, ab = h2rgb(p["accent"])

    pad = cm["pad"]
    hdr_h = cm["hdr_bar"][3] - cm["hdr_bar"][1]
    st_top = cm["stage"][1]
    st_bot = cm["stage"][3]
    sw = cw - 2 * pad
    sh = st_bot - st_top

    card_rgb = Image.new("RGB", (cw, ch), card_bg)
    cd = ImageDraw.Draw(card_rgb, "RGBA")
    cd.rounded_rectangle([pad, pad, cw - 1 - pad, pad + hdr_h], radius=cm["hdr_bar_r"], fill=(*hdr_bg, 255))
    cd.rounded_rectangle([pad, pad, pad + max(4, round(4 * sc)), pad + hdr_h], radius=3, fill=(ar, ag, ab, 255))
    cd.text((cw // 2, pad + hdr_h // 2), "ARCHIVE CARTRIDGE", font=load_font(FONT_MONO_BOLD, cm["font_hdr"]), fill=(*hdr_fg, 255), anchor="mm")

    stage_rgb = Image.new("RGB", (sw, sh), stage_bg)
    sd = ImageDraw.Draw(stage_rgb, "RGBA")
    hr = int(min(sw, sh) * 0.38)
    scy = int(sh * 0.44)
    for rad in range(hr, 10, -max(10, hr // 7)):
        al = int((1.0 - rad / (hr + 6)) * (22 if is_dark else 13))
        sd.ellipse([sw // 2 - rad, scy - rad, sw // 2 + rad, scy + rad], fill=(ar, ag, ab, al))
    stage_rgb = draw_soft_contact_shadow(
        stage_rgb, sw // 2, int(sh * 0.67), round(40 * sc), max(5, round(6 * sc)),
        (0, 0, 0, 120) if is_dark else (92, 76, 56, 38),
        blur_radius=5.0 * sc,
    )
    stage_rgba = stage_rgb.convert("RGBA")
    icon_sz = int(min(sw, sh) * 0.42)
    paste_fitted_bbox(stage_rgba, explore_icon, sw // 2, scy, icon_sz, icon_sz)
    sd2 = ImageDraw.Draw(stage_rgba, "RGBA")
    pw = round(140 * sc)
    ph = round(24 * sc)
    py = int(sh * 0.78)
    sd2.rounded_rectangle([sw // 2 - pw // 2, py, sw // 2 + pw // 2, py + ph], radius=ph // 2, fill=(*pill_bg, 255), outline=(*stage_bd, 210), width=1)
    sd2.text((sw // 2, py + ph // 2), "STANDARD EDITION", font=load_font(FONT_MONO_BOLD, cm["font_badge"]), fill=(*pill_fg, 255), anchor="mm")
    sd2.rounded_rectangle([0, 0, sw - 1, sh - 1], radius=cm["stage_r"], outline=(*stage_bd, 255), width=2)
    smask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(smask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=cm["stage_r"], fill=255)
    stage_rgba.putalpha(smask)

    card_rgba = card_rgb.convert("RGBA")
    card_rgba.alpha_composite(stage_rgba, (pad, st_top))
    card_rgb = card_rgba.convert("RGB")
    cd = ImageDraw.Draw(card_rgb, "RGBA")
    cd.text((cw // 2, st_bot + round(24 * spec.scale_y)), "Press [A] to Launch", font=load_font(FONT_SANS_BOLD, cm["font_title"]), fill=(*title_fg, 255), anchor="mm")
    cd.text((cw // 2, st_bot + round(48 * spec.scale_y)), "Cover Art Pending", font=load_font(FONT_MONO_BOLD, cm["font_mono"]), fill=(*sub_fg, 255), anchor="mm")
    cd.rounded_rectangle([0, 0, cw - 1, ch - 1], radius=spec.card_radius, outline=(*card_bd, 255), width=2)

    card_out = card_rgb.convert("RGBA")
    cmask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(cmask).rounded_rectangle([0, 0, cw - 1, ch - 1], radius=spec.card_radius, fill=255)
    card_out.putalpha(cmask)
    nb.alpha_composite(card_out, (x0, y0))
    return nb


# ---------------------------------------------------------------------------
# Realistic Preview Renders (preview.0 / preview.1 per Resolution)
# ---------------------------------------------------------------------------
def render_full_preview(
    pal_name: str,
    kind: str,
    spec: ResolutionSpec,
    muxlaunch_wall: Image.Image,
    explore_overlay: Image.Image,
    dual_wall: Image.Image,
    icons_cache: dict[str, Image.Image],
    showcase_style: str = "weblate",
    full_wall: Image.Image | None = None,
) -> Image.Image:
    p = PALETTES[pal_name]
    is_dark = p["mode"] == "dark"
    sc = spec.scale_min
    f_hdr = load_font(FONT_SANS_BOLD, spec.font_header)
    f_lbl = load_font(FONT_SANS_BOLD, max(12, spec.font_grid))
    f_list = load_font(FONT_SANS_BOLD, max(12, round(spec.font_list * 0.85)))
    f_sub = load_font(FONT_MONO_BOLD, max(10, round(11 * sc)))
    f_foot = load_font(FONT_SANS_SEMI, spec.font_footer)

    if kind in ("main", "bar"):
        img = Image.alpha_composite(muxlaunch_wall.convert("RGBA"), explore_overlay)
        d = ImageDraw.Draw(img, "RGBA")
        if showcase_style == "weblate":
            bm = showcase_banner_metrics(spec)
            f_live_title = load_font(FONT_SANS_BOLD, max(16, round(spec.font_grid * 1.32)))
            d.text((int(bm["tx0"]), int(bm["y_title"])), LAUNCH_ITEMS[0]["title"], font=f_live_title, fill=h2rgba(p["ink"]))
        short_names = {
            "explore": "Content", "collection": "Collection", "history": "History", "apps": "Apps",
            "info": "Info", "config": "Config", "reboot": "Reboot", "shutdown": "Shutdown",
        }
        for idx, it in enumerate(LAUNCH_ITEMS):
            col_i, row_i = idx % 4, idx // 4
            cx0, cy0, cx1, cy1 = spec.grid_cell_rect(col_i, row_i)
            # Inset 2px inside outer casing to mirror exact LVGL rendering
            ix0, iy0, ix1, iy1 = cx0 + 2, cy0 + 2, cx1 - 2, cy1 - 2
            foc = idx == 0
            bg = h2rgba(p["cell_foc_bg"]) if foc else h2rgba(p["cell_def_bg"], 242)
            bd = h2rgba(p["cell_foc_bdr"]) if foc else h2rgba(p["cell_def_bdr"], 220)
            tx = h2rgba(p["cell_foc_fg"]) if foc else h2rgba(p["cell_def_fg"], 240)
            d.rounded_rectangle([ix0, iy0, ix1, iy1], radius=max(6, spec.grid_radius - 2), fill=bg, outline=bd, width=2)
            ic_cy = iy0 + int((iy1 - iy0) * 0.38)
            paste_fitted(img, icons_cache[it["id"]], (ix0 + ix1) // 2, ic_cy, spec.grid_icon_px, spec.grid_icon_px)
            d = ImageDraw.Draw(img, "RGBA")
            d.text(((ix0 + ix1) // 2, iy1 - max(13, round(15 * sc))), short_names[it["id"]], font=f_lbl, fill=tx, anchor="mm")
        title_txt = "Main Menu"
        if kind == "bar":
            # Centered compact [bar] volume capsule matching Andromeda per-resolution BAR_* geometry.
            bw, bh = spec.bar_w, spec.bar_h
            bx0 = (spec.w - bw) // 2
            by0 = spec.bar_y_pos
            draw_retro_box(
                img, bx0, by0, bw, bh,
                h2rgba(p["panel"], 252),
                h2rgba(p["border"]),
                h2rgba(p["hi"], 200),
                p["sh"],
                r=max(6, bh // 2),
                shadow_off=spec.shadow_off,
            )
            d = ImageDraw.Draw(img, "RGBA")
            cy = by0 + bh // 2
            pad = max(10, round(14 * sc))
            ic_cx = bx0 + pad + max(6, round(8 * sc))
            sp = max(5, round(7 * sc))
            d.rounded_rectangle([ic_cx - sp, cy - sp // 2, ic_cx, cy + sp // 2], radius=2, fill=h2rgba(p["ink"]))
            d.polygon(
                [
                    (ic_cx, cy - sp),
                    (ic_cx + sp + max(3, round(4 * sc)), cy - sp - max(3, round(4 * sc))),
                    (ic_cx + sp + max(3, round(4 * sc)), cy + sp + max(3, round(4 * sc))),
                    (ic_cx, cy + sp),
                ],
                fill=h2rgba(p["ink"]),
            )
            tr_x0 = ic_cx + sp + max(10, round(12 * sc))
            tr_x1 = bx0 + bw - pad
            tr_h = max(8, spec.bar_prog_h)
            tr_y0 = cy - tr_h // 2
            d.rounded_rectangle([tr_x0, tr_y0, tr_x1, tr_y0 + tr_h], radius=tr_h // 2, fill=h2rgba(p["recess"]))
            fill_w = round((tr_x1 - tr_x0) * spec.bar_prog_w / bw)
            if fill_w > tr_h:
                d.rounded_rectangle([tr_x0, tr_y0, tr_x0 + fill_w, tr_y0 + tr_h], radius=tr_h // 2, fill=h2rgba(p["accent"]))
    elif kind == "config":
        img = (full_wall if full_wall is not None else muxlaunch_wall).convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        sample_rows = [
            "General", "Customisation", "Connectivity", "Profiles",
            "Cores", "Power", "Storage", "Backup",
        ][: spec.list_item_count]
        lx0 = spec.stage_x0 + spec.list_pad_inner
        lx1 = spec.stage_x1 - spec.list_pad_inner
        ly0 = spec.stage_y0 + spec.list_pad_inner
        ly1 = spec.stage_y1 - spec.list_pad_inner
        row_h = (ly1 - ly0) // len(sample_rows)
        for idx, name in enumerate(sample_rows):
            ry0 = ly0 + idx * row_h
            foc = idx == 0
            fill = h2rgba(p["list_foc_bg"]) if foc else h2rgba(p["panel"], 235)
            ink = h2rgba(p["list_foc_fg"]) if foc else h2rgba(p["ink"], 245)
            d.rounded_rectangle([lx0, ry0, lx1, ry0 + row_h - 3], radius=6, fill=fill)
            if foc:
                d.rounded_rectangle([lx0, ry0, lx0 + max(4, round(4 * sc)), ry0 + row_h - 3], radius=3, fill=h2rgba(p["accent"]))
            d.text((lx0 + round(12 * sc), ry0 + (row_h - 3) // 2), name, font=f_list, fill=ink, anchor="lm")
        title_txt = "Configuration"
    else:
        img = dual_wall.convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        sample_rows = [
            "Game Boy Advance", "Game Boy", "Super Famicom", "Mega Drive",
            "Famicom", "PlayStation", "Game Boy Color", "PortMaster",
            "Dreamcast", "Nintendo DS", "Arcade",
        ][: spec.list_item_count]
        lx0, ly0, lx1, ly1 = spec.left_box
        pad_in = spec.list_pad_inner
        row_h = (ly1 - ly0 - 2 * pad_in) // len(sample_rows)
        for idx, name in enumerate(sample_rows):
            ry0 = ly0 + pad_in + idx * row_h
            foc = idx == 0
            fill = h2rgba(p["list_foc_bg"]) if foc else h2rgba(p["panel"], 235)
            ink = h2rgba(p["list_foc_fg"]) if foc else h2rgba(p["ink"], 245)
            d.rounded_rectangle([lx0 + pad_in, ry0, lx1 - pad_in, ry0 + row_h - 3], radius=6, fill=fill)
            if foc:
                d.rounded_rectangle([lx0 + pad_in, ry0, lx0 + pad_in + max(4, round(4 * sc)), ry0 + row_h - 3], radius=3, fill=h2rgba(p["accent"]))
            d.text((lx0 + pad_in + round(12 * sc), ry0 + (row_h - 3) // 2), name, font=f_list, fill=ink, anchor="lm")

        # Right GBA Vitrine card — match actual muOS Middle Right + pad=12 placement
        cm = spec.card_metrics()
        pad_px = (spec.boxart_content_h * 12) // 400
        ox = spec.w - pad_px - spec.card_w
        oy = spec.hdr_h + 2 + max(0, (spec.boxart_content_h - spec.card_h) // 2)
        c_box = cm["card"]
        draw_retro_box(
            img,
            x=ox + c_box[0], y=oy + c_box[1], w=c_box[2] - c_box[0], h=c_box[3] - c_box[1],
            fill=h2rgba(p["panel"], 255),
            border=h2rgba(p["border"]),
            hi=h2rgba(p["hi"], 175 if is_dark else 230),
            sh=p["sh"],
            r=spec.card_radius,
            shadow_off=cm["shadow_off"],
        )
        d = ImageDraw.Draw(img, "RGBA")
        hdr_bar = [ox + cm["folder_hdr_bar"][0], oy + cm["folder_hdr_bar"][1], ox + cm["folder_hdr_bar"][2], oy + cm["folder_hdr_bar"][3]]
        f_st = [ox + cm["folder_stage"][0], oy + cm["folder_stage"][1], ox + cm["folder_stage"][2], oy + cm["folder_stage"][3]]
        hdr_fill = h2rgba("2D264C") if is_dark else h2rgba("EAE2D3")
        hdr_ink = h2rgba("F6F1E6") if is_dark else h2rgba("241D2E")
        st_outline = h2rgba("6E63A6") if is_dark else h2rgba("8C7D68")
        stripe_w = max(4, round(4 * sc))
        d.rounded_rectangle(hdr_bar, radius=cm["folder_hdr_r"], fill=hdr_fill)
        d.rounded_rectangle([hdr_bar[0], hdr_bar[1], hdr_bar[0] + stripe_w, hdr_bar[3]], radius=3, fill=h2rgba(p["accent"]))
        d.text((hdr_bar[0] + stripe_w + round(9 * sc), (hdr_bar[1] + hdr_bar[3]) // 2), "GAME BOY ADVANCE", font=load_font(FONT_MONO_BOLD, cm["font_hdr"]), fill=hdr_ink, anchor="lm")
        d.rounded_rectangle(f_st, radius=cm["stage_r"], fill=h2rgba(p["recess"]), outline=st_outline, width=2)
        gba_im = Image.open(CONSOLES_DIR / "console_gba.png").convert("RGBA")
        paste_fitted_bbox(
            img, gba_im, (f_st[0] + f_st[2]) // 2, (f_st[1] + f_st[3]) // 2,
            int((f_st[2] - f_st[0]) * 0.84), int((f_st[3] - f_st[1]) * 0.82),
        )
        d = ImageDraw.Draw(img, "RGBA")
        tx = ox + cm["text_x"]
        sy1 = f_st[3]
        f_m = load_font(FONT_MONO_BOLD, cm["font_mono"])
        f_s = load_font(FONT_MONO_BOLD, cm["font_sub"])
        d.text((tx, sy1 + round(12 * spec.scale_y)), "AGB-001  •  NINTENDO  •  2001", font=f_s, fill=h2rgba(p["accent"]))
        d.text((tx, sy1 + round(34 * spec.scale_y)), "CPU: 32-bit ARM7TDMI @ 16.8 MHz", font=f_m, fill=h2rgba(p["ink"]))
        d.text((tx, sy1 + round(54 * spec.scale_y)), "VID: 240x160 3:2 TFT • 32K Colors", font=f_m, fill=h2rgba(p["muted"]))
        d.text((tx, sy1 + round(74 * spec.scale_y)), "SND: Dual 8-bit DAC + GB Stereo", font=f_m, fill=h2rgba(p["muted"]))
        title_txt = "Explore"

    # Top Header & Bottom Footer aligned to exact spec.margin vertical!
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, spec.w, spec.hdr_h], fill=h2rgba(p["hdr_bg"]))
    d.text((spec.margin, spec.hdr_h // 2), "09:42 PM", font=f_foot, fill=h2rgba(p["hdr_ink"], 240), anchor="lm")
    d.text((spec.w // 2, spec.hdr_h // 2), title_txt, font=f_hdr, fill=h2rgba(p["hdr_ink"]), anchor="mm")
    d.text((spec.w - 1 - spec.margin, spec.hdr_h // 2), "84%", font=f_foot, fill=h2rgba(p["bat_norm"]), anchor="rm")

    fy0 = spec.y_ftr_div + 1
    fcy = fy0 + spec.ftr_h // 2
    d.rectangle([0, fy0, spec.w, spec.h], fill=h2rgba(p["hdr_bg"]))
    draw_wall_chrome_dividers(img, pal_name, spec)
    d = ImageDraw.Draw(img, "RGBA")
    br = max(9, round(10 * sc))
    # Flush-left at spec.margin, tight 5px intra-pair, crisp 24px inter-pair!
    ax = spec.margin + br
    d.ellipse([ax - br, fcy - br, ax + br, fcy + br], outline=h2rgba(p["nav_a"]), width=2)
    d.text((ax, fcy), "A", font=f_sub, fill=h2rgba(p["nav_a"]), anchor="mm")
    d.text((ax + br + 5, fcy), "Select" if kind == "config" else "Open", font=f_foot, fill=h2rgba(p["hdr_ink"]), anchor="lm")
    if kind not in ("main", "bar"):
        bx = ax + br + 5 + round(44 * sc) + round(22 * sc) + br
        d.ellipse([bx - br, fcy - br, bx + br, fcy + br], outline=h2rgba(p["nav_b"]), width=2)
        d.text((bx, fcy), "B", font=f_sub, fill=h2rgba(p["nav_b"]), anchor="mm")
        d.text((bx + br + 5, fcy), "Back", font=f_foot, fill=h2rgba(p["hdr_ink"]), anchor="lm")
    return img.convert("RGB")


# ---------------------------------------------------------------------------
# Scheme INI & RGB Writers (Root Global + Per-Resolution Overrides)
# ---------------------------------------------------------------------------
def write_global_ini(pal_name: str, out_path: Path) -> None:
    p = PALETTES[pal_name]
    s = SPECS["640x480"]
    txt = f"""[background]
BACKGROUND = {p['bg']}
BACKGROUND_ALPHA = 255
BACKGROUND_GRADIENT_COLOR = {p['bg2']}
BACKGROUND_GRADIENT_START = 0
BACKGROUND_GRADIENT_STOP = 255
BACKGROUND_GRADIENT_DIRECTION = 1
BACKGROUND_GRADIENT_DITHER = 1
BACKGROUND_GRADIENT_BLUR = 0

[font]
FONT_LIST_SIZE = {s.font_list}
FONT_HEADER_SIZE = {s.font_header}
FONT_FOOTER_SIZE = {s.font_footer}
FONT_PANEL_SIZE = {s.font_panel}
FONT_LIST_PAD_TOP = 0
FONT_LIST_PAD_BOTTOM = 0
FONT_LIST_PAD_LEFT = 10
FONT_LIST_PAD_RIGHT = 6
FONT_HEADER_ICON_PAD_TOP = 0
FONT_HEADER_ICON_PAD_BOTTOM = 0
FONT_HEADER_PAD_TOP = 0
FONT_HEADER_PAD_BOTTOM = 0
FONT_FOOTER_ICON_PAD_TOP = 0
FONT_FOOTER_ICON_PAD_BOTTOM = 0
FONT_FOOTER_PAD_TOP = 0
FONT_FOOTER_PAD_BOTTOM = 0

[header]
HEADER_HEIGHT = {s.hdr_h}
HEADER_BACKGROUND = {p['hdr_bg']}
HEADER_BACKGROUND_ALPHA = 255
HEADER_TEXT = {p['hdr_ink']}
HEADER_TEXT_ALPHA = 255
HEADER_TEXT_ALIGN = 2
PADDING_LEFT = {s.margin}
PADDING_RIGHT = {s.margin}

[footer]
FOOTER_HEIGHT = {s.ftr_h}
FOOTER_BACKGROUND = {p['hdr_bg']}
FOOTER_BACKGROUND_ALPHA = 255
FOOTER_TEXT = {p['hdr_ink']}
FOOTER_TEXT_ALPHA = 240

[status]
ALIGN = 1
PADDING_LEFT = {s.margin}
PADDING_RIGHT = {s.status_pad_right}

[date]
DATETIME_TEXT = {p['hdr_ink']}
DATETIME_ALPHA = 240
DATETIME_ALIGN = 1
PADDING_LEFT = {s.date_pad_left}
PADDING_RIGHT = {s.margin}

[battery]
BATTERY_NORMAL = {p['bat_norm']}
BATTERY_NORMAL_ALPHA = 255
BATTERY_ACTIVE = {p['bat_act']}
BATTERY_ACTIVE_ALPHA = 255
BATTERY_LOW = {p['bat_low']}
BATTERY_LOW_ALPHA = 255

[network]
NETWORK_NORMAL = {p['net_norm']}
NETWORK_NORMAL_ALPHA = 235
NETWORK_ACTIVE = {p['net_act']}
NETWORK_ACTIVE_ALPHA = 255

[bluetooth]
BLUETOOTH_NORMAL = {p['bt_norm']}
BLUETOOTH_NORMAL_ALPHA = 235
BLUETOOTH_ACTIVE = {p['bt_act']}
BLUETOOTH_ACTIVE_ALPHA = 255

[navigation]
ALIGNMENT = 0
SPACING = {s.nav_spacing}
NAV_LR_GLYPH = {p['nav_x']}
NAV_LR_GLYPH_ALPHA = 255
NAV_LR_GLYPH_RECOLOUR_ALPHA = 255
NAV_LR_TEXT = {p['hdr_ink']}
NAV_LR_TEXT_ALPHA = 255
NAV_UD_GLYPH = {p['nav_x']}
NAV_UD_GLYPH_ALPHA = 255
NAV_UD_GLYPH_RECOLOUR_ALPHA = 255
NAV_UD_TEXT = {p['hdr_ink']}
NAV_UD_TEXT_ALPHA = 255
NAV_A_GLYPH = {p['nav_a']}
NAV_A_GLYPH_ALPHA = 255
NAV_A_GLYPH_RECOLOUR_ALPHA = 255
NAV_A_TEXT = {p['hdr_ink']}
NAV_A_TEXT_ALPHA = 255
NAV_B_GLYPH = {p['nav_b']}
NAV_B_GLYPH_ALPHA = 255
NAV_B_GLYPH_RECOLOUR_ALPHA = 255
NAV_B_TEXT = {p['hdr_ink']}
NAV_B_TEXT_ALPHA = 255
NAV_C_GLYPH = {p['nav_x']}
NAV_C_GLYPH_ALPHA = 255
NAV_C_GLYPH_RECOLOUR_ALPHA = 255
NAV_C_TEXT = {p['hdr_ink']}
NAV_C_TEXT_ALPHA = 255
NAV_X_GLYPH = {p['nav_x']}
NAV_X_GLYPH_ALPHA = 255
NAV_X_GLYPH_RECOLOUR_ALPHA = 255
NAV_X_TEXT = {p['hdr_ink']}
NAV_X_TEXT_ALPHA = 255
NAV_Y_GLYPH = {p['nav_y']}
NAV_Y_GLYPH_ALPHA = 255
NAV_Y_GLYPH_RECOLOUR_ALPHA = 255
NAV_Y_TEXT = {p['hdr_ink']}
NAV_Y_TEXT_ALPHA = 255
NAV_Z_GLYPH = {p['nav_y']}
NAV_Z_GLYPH_ALPHA = 255
NAV_Z_GLYPH_RECOLOUR_ALPHA = 255
NAV_Z_TEXT = {p['hdr_ink']}
NAV_Z_TEXT_ALPHA = 255
NAV_MENU_GLYPH = {p['nav_menu']}
NAV_MENU_GLYPH_ALPHA = 255
NAV_MENU_GLYPH_RECOLOUR_ALPHA = 255
NAV_MENU_TEXT = {p['hdr_ink']}
NAV_MENU_TEXT_ALPHA = 255

[list]
LIST_DEFAULT_BACKGROUND = {p['panel']}
LIST_DEFAULT_BACKGROUND_ALPHA = 235
LIST_DEFAULT_RADIUS = 6
LIST_DEFAULT_TEXT = {p['ink']}
LIST_DEFAULT_TEXT_ALPHA = 245
LIST_DEFAULT_GLYPH_PAD_LEFT = 4
LIST_DEFAULT_GLYPH_PAD_RIGHT = 4
LIST_DEFAULT_GLYPH_ALPHA = 255
LIST_DEFAULT_GLYPH_RECOLOUR = {p['ink']}
LIST_DEFAULT_GLYPH_RECOLOUR_ALPHA = 255
LIST_DEFAULT_LABEL_LONG_MODE = 1
LIST_DEFAULT_INDICATOR = {p['panel2']}
LIST_DEFAULT_INDICATOR_ALPHA = 0
LIST_DISABLED_TEXT = {p['muted']}
LIST_DISABLED_TEXT_ALPHA = 180
LIST_FOCUS_BACKGROUND = {p['list_foc_bg']}
LIST_FOCUS_BACKGROUND_ALPHA = 255
LIST_FOCUS_TEXT = {p['list_foc_fg']}
LIST_FOCUS_TEXT_ALPHA = 255
LIST_FOCUS_GLYPH_ALPHA = 255
LIST_FOCUS_GLYPH_RECOLOUR = {p['list_foc_fg']}
LIST_FOCUS_GLYPH_RECOLOUR_ALPHA = 255
LIST_FOCUS_INDICATOR = {p['accent']}
LIST_FOCUS_INDICATOR_ALPHA = 255
LIST_DEFAULT_SHADOW_COLOUR = 000000
LIST_DEFAULT_SHADOW_ALPHA = 0
LIST_DEFAULT_SHADOW_X_OFFSET = 0
LIST_DEFAULT_SHADOW_Y_OFFSET = 0
LIST_FOCUS_SHADOW_COLOUR = 000000
LIST_FOCUS_SHADOW_ALPHA = 0
LIST_FOCUS_SHADOW_X_OFFSET = 0
LIST_FOCUS_SHADOW_Y_OFFSET = 0

[help]
HELP_BACKGROUND = {p['panel']}
HELP_BACKGROUND_ALPHA = 250
HELP_BORDER = {p['cell_foc_bdr']}
HELP_BORDER_ALPHA = 220
HELP_TITLE = {p['accent']}
HELP_CONTENT = {p['ink']}
HELP_RADIUS = 10

[dialogue]
DIALOGUE_BACKGROUND = {p['panel']}
DIALOGUE_BACKGROUND_ALPHA = 250
DIALOGUE_BORDER = {p['cell_foc_bdr']}
DIALOGUE_BORDER_ALPHA = 220
DIALOGUE_TITLE = {p['accent']}
DIALOGUE_CONTENT = {p['ink']}
DIALOGUE_OPTION = {p['panel2']}
DIALOGUE_DIM_ALPHA = 190
DIALOGUE_SELECTION = {p['accent']}
DIALOGUE_SELECTION_ALPHA = 255
DIALOGUE_RADIUS_MAIN = 10
DIALOGUE_RADIUS_SELECTED = 6
DIALOGUE_SHADOW_ALPHA = 0
DIALOGUE_SHADOW_ALPHA_FOCUS = 0

[keyboard]
OSK_BACKGROUND = {p['panel']}
OSK_BACKGROUND_ALPHA = 252
OSK_BORDER = {p['cell_foc_bdr']}
OSK_BORDER_ALPHA = 220
OSK_RADIUS = 10
OSK_TEXT = {p['ink']}
OSK_TEXT_ALPHA = 255
OSK_TEXT_FOCUS = {p['list_foc_fg']}
OSK_TEXT_FOCUS_ALPHA = 255
OSK_ITEM_BACKGROUND = {p['panel2']}
OSK_ITEM_BACKGROUND_ALPHA = 240
OSK_ITEM_BACKGROUND_FOCUS = {p['list_foc_bg']}
OSK_ITEM_BACKGROUND_FOCUS_ALPHA = 255
OSK_ITEM_BORDER = {p['border']}
OSK_ITEM_BORDER_ALPHA = 210
OSK_ITEM_BORDER_FOCUS = {p['cell_foc_bdr']}
OSK_ITEM_BORDER_FOCUS_ALPHA = 255
OSK_ITEM_RADIUS = 6

[bar]
BAR_BACKGROUND = {p['hdr_bg']}
BAR_BACKGROUND_ALPHA = 252
BAR_BORDER = {p['cell_foc_bdr']}
BAR_BORDER_ALPHA = 240
BAR_PROGRESS_BACKGROUND = {p['bar_track']}
BAR_PROGRESS_BACKGROUND_ALPHA = 255
BAR_PROGRESS_ACTIVE_BACKGROUND = {p['accent']}
BAR_PROGRESS_ACTIVE_BACKGROUND_ALPHA = 255
BAR_ICON = {p['hdr_ink']}
BAR_ICON_ALPHA = 255
BAR_RADIUS = 10
BAR_PROGRESS_RADIUS = 6
BAR_WIDTH = 320
BAR_HEIGHT = 40
BAR_PROGRESS_WIDTH = 236
BAR_PROGRESS_HEIGHT = 12
BAR_Y_POS = 48

[roll]
ROLL_TEXT = {p['muted']}
ROLL_TEXT_ALPHA = 230
ROLL_BACKGROUND = {p['recess']}
ROLL_BACKGROUND_ALPHA = 240
ROLL_RADIUS = 8
ROLL_SELECT_TEXT = {p['list_foc_fg']}
ROLL_SELECT_TEXT_ALPHA = 255
ROLL_SELECT_BACKGROUND = {p['list_foc_bg']}
ROLL_SELECT_BACKGROUND_ALPHA = 255
ROLL_SELECT_RADIUS = 6
ROLL_BORDER_COLOUR = {p['cell_foc_bdr']}
ROLL_BORDER_ALPHA = 220
ROLL_BORDER_RADIUS = 8

[notification]
MSG_BACKGROUND = {p['hdr_bg']}
MSG_BACKGROUND_ALPHA = 248
MSG_BORDER = {p['cell_foc_bdr']}
MSG_BORDER_ALPHA = 220
MSG_TEXT = {p['hdr_ink']}
MSG_TEXT_ALPHA = 255
MSG_RADIUS = 8

[counter]
COUNTER_ALIGNMENT = 2
COUNTER_PADDING_AROUND = 6
COUNTER_PADDING_SIDE = 10
COUNTER_PADDING_TOP = 10
COUNTER_BORDER_COLOUR = {p['accent']}
COUNTER_BORDER_ALPHA = 0
COUNTER_BORDER_WIDTH = 0
COUNTER_RADIUS = 6
COUNTER_BACKGROUND = {p['panel']}
COUNTER_BACKGROUND_ALPHA = 0
COUNTER_TEXT = {p['ink']}
COUNTER_TEXT_ALPHA = 0
COUNTER_TEXT_FADE_TIME = 12
COUNTER_TEXT_SEPARATOR = /

[charging]
CHARGER_BACKGROUND = {p['bg']}
CHARGER_BACKGROUND_ALPHA = 0
CHARGER_TEXT = {p['ink']}
CHARGER_TEXT_ALPHA = 255
CHARGER_Y_POS = {s.charger_y_pos}

[verbose]
VERBOSE_BOOT_BACKGROUND = {p['bg']}
VERBOSE_BOOT_BACKGROUND_ALPHA = 240
VERBOSE_BOOT_TEXT = {p['ink']}
VERBOSE_BOOT_TEXT_ALPHA = 255
VERBOSE_BOOT_Y_POS = {s.verbose_y_pos}

[image_list]
IMAGE_LIST_RADIUS = 8
IMAGE_LIST_RECOLOUR = 000000
IMAGE_LIST_RECOLOUR_ALPHA = 0
IMAGE_PREVIEW_RADIUS = 8
IMAGE_PREVIEW_RECOLOUR = 000000
IMAGE_PREVIEW_RECOLOUR_ALPHA = 0

[misc]
STATIC_ALIGNMENT = 2
CONTENT_ITEM_COUNT = {s.full_item_count}
CONTENT_SIZE_TO_CONTENT = 0
CONTENT_ALIGNMENT = 0
CONTENT_PADDING_LEFT = {s.content_pad_left}
CONTENT_PADDING_TOP = {s.content_pad_top}
CONTENT_WIDTH = {s.full_content_w}
CONTENT_HEIGHT = {s.content_h}
ANIMATED_BACKGROUND = 0
RANDOM_BACKGROUND = 0
IMAGE_OVERLAY = 0
NAVIGATION_TYPE = 0
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(txt, encoding="utf-8")


def write_res_schemes(
    pal_name: str,
    spec: ResolutionSpec,
    sch_dir: Path,
    showcase_style: str = "weblate",
) -> None:
    p = PALETTES[pal_name]
    sch_dir.mkdir(parents=True, exist_ok=True)

    # 1. Per-resolution default.ini (sets exact fonts, header/footer heights, alignments, charger Y, content area)
    (sch_dir / "default.ini").write_text(
        f"""[font]
FONT_LIST_SIZE = {spec.font_list}
FONT_HEADER_SIZE = {spec.font_header}
FONT_FOOTER_SIZE = {spec.font_footer}
FONT_PANEL_SIZE = {spec.font_panel}

[header]
HEADER_HEIGHT = {spec.hdr_h}
PADDING_LEFT = {spec.margin}
PADDING_RIGHT = {spec.margin}

[footer]
FOOTER_HEIGHT = {spec.ftr_h}

[status]
PADDING_LEFT = {spec.margin}
PADDING_RIGHT = {spec.status_pad_right}

[date]
PADDING_LEFT = {spec.date_pad_left}
PADDING_RIGHT = {spec.margin}

[navigation]
ALIGNMENT = 0
SPACING = {spec.nav_spacing}

[charging]
CHARGER_Y_POS = {spec.charger_y_pos}

[verbose]
VERBOSE_BOOT_Y_POS = {spec.verbose_y_pos}

[bar]
BAR_WIDTH = {spec.bar_w}
BAR_HEIGHT = {spec.bar_h}
BAR_PROGRESS_WIDTH = {spec.bar_prog_w}
BAR_PROGRESS_HEIGHT = {spec.bar_prog_h}
BAR_Y_POS = {spec.bar_y_pos}

[misc]
CONTENT_ITEM_COUNT = {spec.full_item_count}
CONTENT_PADDING_LEFT = {spec.content_pad_left}
CONTENT_PADDING_TOP = {spec.content_pad_top}
CONTENT_WIDTH = {spec.full_content_w}
CONTENT_HEIGHT = {spec.content_h}
""",
        encoding="utf-8",
    )

    # 2. muxlaunch.ini (inset 2px inside outer 3-layer grid wall casing!)
    cell_w_in = spec.cell_w - 4
    cell_h_in = spec.cell_h - 4
    cell_r_in = max(6, spec.grid_radius - 2)
    img_pad_top = max(6, round(8 * spec.scale_y))
    txt_pad_bot = max(6, round(7 * spec.scale_y))
    bm = showcase_banner_metrics(spec)
    if showcase_style == "weblate":
        cur_lbl_block = f"""CURRENT_ITEM_LABEL_ALIGNMENT = 1
CURRENT_ITEM_LABEL_WIDTH = {int(bm['title_w'])}
CURRENT_ITEM_LABEL_HEIGHT = {int(bm['title_h'])}
CURRENT_ITEM_LABEL_OFFSET_X = {int(bm['tx0'])}
CURRENT_ITEM_LABEL_OFFSET_Y = {int(bm['y_title'])}
CURRENT_ITEM_LABEL_RADIUS = 0
CURRENT_ITEM_LABEL_BORDER_WIDTH = 0
CURRENT_ITEM_LABEL_BACKGROUND = {p['recess']}
CURRENT_ITEM_LABEL_BACKGROUND_ALPHA = 0
CURRENT_ITEM_LABEL_BORDER = {p['accent']}
CURRENT_ITEM_LABEL_BORDER_ALPHA = 0
CURRENT_ITEM_LABEL_SHADOW = 000000
CURRENT_ITEM_LABEL_SHADOW_WIDTH = 0
CURRENT_ITEM_LABEL_SHADOW_X_OFFSET = 0
CURRENT_ITEM_LABEL_SHADOW_Y_OFFSET = 0
CURRENT_ITEM_LABEL_TEXT = {p['ink']}
CURRENT_ITEM_LABEL_TEXT_ALPHA = 255
CURRENT_ITEM_LABEL_TEXT_ALIGNMENT = 1
CURRENT_ITEM_LABEL_TEXT_LINE_SPACING = 0
CURRENT_ITEM_LABEL_TEXT_PADDING_TOP = 0
CURRENT_ITEM_LABEL_TEXT_PADDING_BOTTOM = 0
CURRENT_ITEM_LABEL_TEXT_PADDING_LEFT = 0
CURRENT_ITEM_LABEL_TEXT_PADDING_RIGHT = 0
CURRENT_ITEM_LABEL_LABEL_LONG_MODE = 1"""
    else:
        cur_lbl_block = """CURRENT_ITEM_LABEL_BACKGROUND_ALPHA = 0
CURRENT_ITEM_LABEL_TEXT_ALPHA = 0
CURRENT_ITEM_LABEL_BORDER_ALPHA = 0"""

    # Supernova auto-zooms grid icons into the label area. Keep the native PNG size on Home.
    # Full-screen foreground art hides the localized CURRENT_ITEM_LABEL.
    (sch_dir / "muxlaunch.ini").write_text(
        f"""[background]
BACKGROUND_ALPHA = 0
BACKGROUND_GRADIENT_DIRECTION = 1

[font]
FONT_LIST_SIZE = {spec.font_grid}

[glyph]
GRID = -1

[misc]
STATIC_ALIGNMENT = {3 if showcase_style == "weblate" else 2}
MENU_STYLE = 0

[grid]
NAVIGATION_TYPE = 2
LOCATION_X = {spec.grid_loc_x}
LOCATION_Y = {spec.grid_loc_y}
ALIGNMENT_X_OFFSET = 0
ALIGNMENT_Y_OFFSET = 0
COLUMN_COUNT = 4
ROW_COUNT = 2
COLUMN_WIDTH = {spec.col_pitch}
ROW_HEIGHT = {spec.row_pitch}
COLUMN_PADDING = 0
ROW_PADDING = 0
CELL_COLUMN_ALIGN = 1
CELL_ROW_ALIGN = 1
CELL_WIDTH = {cell_w_in}
CELL_HEIGHT = {cell_h_in}
CELL_RADIUS = {cell_r_in}
CELL_BORDER_WIDTH = 2
CELL_SHADOW_WIDTH = 0
CELL_SHADOW_X_OFFSET = 0
CELL_SHADOW_Y_OFFSET = 0
CELL_IMAGE_PADDING_TOP = {img_pad_top}
CELL_TEXT_PADDING_BOTTOM = {txt_pad_bot}
CELL_TEXT_PADDING_SIDE = 4
CELL_DEFAULT_BACKGROUND = {p['cell_def_bg']}
CELL_DEFAULT_BACKGROUND_ALPHA = 242
CELL_DEFAULT_BORDER = {p['cell_def_bdr']}
CELL_DEFAULT_BORDER_ALPHA = 220
CELL_DEFAULT_TEXT = {p['cell_def_fg']}
CELL_DEFAULT_TEXT_ALPHA = 245
CELL_DEFAULT_IMAGE_ALPHA = 255
CELL_DEFAULT_IMAGE_RECOLOUR = {p['cell_def_fg']}
CELL_DEFAULT_IMAGE_RECOLOUR_ALPHA = 0
CELL_FOCUS_BACKGROUND = {p['cell_foc_bg']}
CELL_FOCUS_BACKGROUND_ALPHA = 255
CELL_FOCUS_BORDER = {p['cell_foc_bdr']}
CELL_FOCUS_BORDER_ALPHA = 255
CELL_FOCUS_TEXT = {p['cell_foc_fg']}
CELL_FOCUS_TEXT_ALPHA = 255
CELL_FOCUS_IMAGE_ALPHA = 255
CELL_FOCUS_IMAGE_RECOLOUR = {p['cell_foc_fg']}
CELL_FOCUS_IMAGE_RECOLOUR_ALPHA = 0
{cur_lbl_block}
""",
        encoding="utf-8",
    )

    # 3. Dual-vitrine content screens (Collection, History, Activity, Start — always List)
    dual_txt = f"""[misc]
CONTENT_ITEM_COUNT = {spec.list_item_count}
CONTENT_PADDING_LEFT = {spec.content_pad_left}
CONTENT_PADDING_TOP = {spec.content_pad_top}
CONTENT_WIDTH = {spec.dual_content_w}
CONTENT_HEIGHT = {spec.content_h}

[image_list]
IMAGE_LIST_ALPHA = 255
IMAGE_LIST_RADIUS = 0
IMAGE_LIST_PAD_LEFT = 0
IMAGE_LIST_PAD_RIGHT = {spec.stock_boxart_pad}
IMAGE_LIST_PAD_TOP = {spec.stock_boxart_pad}
IMAGE_LIST_PAD_BOTTOM = {spec.stock_boxart_pad}
IMAGE_LIST_RECOLOUR = 000000
IMAGE_LIST_RECOLOUR_ALPHA = 0

[grid]
COLUMN_COUNT = 0
ROW_COUNT = 0
CELL_DEFAULT_IMAGE_RECOLOUR_ALPHA = 0
CELL_FOCUS_IMAGE_RECOLOUR_ALPHA = 0
"""
    for scr in ("muxcollect", "muxhistory", "muxactivity", "muxstart"):
        (sch_dir / f"{scr}.ini").write_text(dual_txt, encoding="utf-8")

    # 3b. Explore ships as a List. muOS 2606.0 uses a theme [grid] for folders that hold only
    #     subfolders (the ROMS root) even with Grid Mode off, and standalone installs have no
    #     carousel art, so a grid in muxplore.ini left Content Explorer blank. The List and
    #     Carousel files below are swap sources for Companion's Explore View Mode, which copies
    #     one of them over muxplore.ini together with the matching wall.
    for scr in ("muxplore", "muxplore_list"):
        (sch_dir / f"{scr}.ini").write_text(dual_txt, encoding="utf-8")

    # 3c. Direction A v3 Horizontal Carousel ([grid] ROW_COUNT=1, COLUMN_COUNT=3).
    #     Keep [grid] NAVIGATION_TYPE = 0. muOS 2606.0 swaps the D-pad axes for grid types 1-5,
    #     and type 4 (two even rows) then wraps Left/Right inside the first 3 carousel items.
    cm = spec.carousel_metrics()
    # Companion renders both carousel PNGs at cell size. Supernova scales automatic glyphs to 75%.
    plore_txt = f"""[misc]
CONTENT_ITEM_COUNT = {spec.list_item_count}
CONTENT_PADDING_LEFT = {spec.content_pad_left}
CONTENT_PADDING_TOP = {spec.content_pad_top}
CONTENT_WIDTH = {spec.dual_content_w}
CONTENT_HEIGHT = {spec.content_h}

[glyph]
GRID = -1

[image_list]
IMAGE_LIST_ALPHA = 255
IMAGE_LIST_RADIUS = 0
IMAGE_LIST_PAD_LEFT = 0
IMAGE_LIST_PAD_RIGHT = {spec.stock_boxart_pad}
IMAGE_LIST_PAD_TOP = {spec.stock_boxart_pad}
IMAGE_LIST_PAD_BOTTOM = {spec.stock_boxart_pad}
IMAGE_LIST_RECOLOUR = 000000
IMAGE_LIST_RECOLOUR_ALPHA = 0

[grid]
NAVIGATION_TYPE = 0
LOCATION_X = {cm['loc_x']}
LOCATION_Y = {cm['loc_y']}
ALIGNMENT_X_OFFSET = 0
ALIGNMENT_Y_OFFSET = 0
COLUMN_COUNT = {cm['col_count']}
ROW_COUNT = {cm['row_count']}
COLUMN_WIDTH = {cm['col_w']}
ROW_HEIGHT = {cm['row_h']}
COLUMN_PADDING = 0
ROW_PADDING = 0
CELL_COLUMN_ALIGN = 1
CELL_ROW_ALIGN = 1
CELL_WIDTH = {cm['cell_w']}
CELL_HEIGHT = {cm['cell_h']}
CELL_RADIUS = 0
CELL_BORDER_WIDTH = 0
CELL_SHADOW_WIDTH = 0
CELL_SHADOW_X_OFFSET = 0
CELL_SHADOW_Y_OFFSET = 0
CELL_IMAGE_PADDING_TOP = 0
CELL_TEXT_PADDING_BOTTOM = 0
CELL_TEXT_PADDING_SIDE = 0
CELL_DEFAULT_BACKGROUND = {p['bg']}
CELL_DEFAULT_BACKGROUND_ALPHA = 0
CELL_DEFAULT_BORDER = {p['bg']}
CELL_DEFAULT_BORDER_ALPHA = 0
CELL_DEFAULT_TEXT = {p['ink']}
CELL_DEFAULT_TEXT_ALPHA = 0
CELL_DEFAULT_IMAGE_ALPHA = 255
CELL_DEFAULT_IMAGE_RECOLOUR = {p['ink']}
CELL_DEFAULT_IMAGE_RECOLOUR_ALPHA = 0
CELL_FOCUS_BACKGROUND = {p['bg']}
CELL_FOCUS_BACKGROUND_ALPHA = 0
CELL_FOCUS_BORDER = {p['cell_foc_bdr']}
CELL_FOCUS_BORDER_ALPHA = 0
CELL_FOCUS_TEXT = {p['ink']}
CELL_FOCUS_TEXT_ALPHA = 0
CELL_FOCUS_IMAGE_ALPHA = 255
CELL_FOCUS_IMAGE_RECOLOUR = {p['ink']}
CELL_FOCUS_IMAGE_RECOLOUR_ALPHA = 0
CURRENT_ITEM_LABEL_ALIGNMENT = 5
CURRENT_ITEM_LABEL_WIDTH = {cm['lbl_w']}
CURRENT_ITEM_LABEL_HEIGHT = {cm['lbl_h']}
CURRENT_ITEM_LABEL_OFFSET_X = 0
CURRENT_ITEM_LABEL_OFFSET_Y = {cm['lbl_offset_y']}
CURRENT_ITEM_LABEL_RADIUS = 0
CURRENT_ITEM_LABEL_BORDER_WIDTH = 0
CURRENT_ITEM_LABEL_BACKGROUND = {p['bg']}
CURRENT_ITEM_LABEL_BACKGROUND_ALPHA = 0
CURRENT_ITEM_LABEL_BORDER = {p['accent']}
CURRENT_ITEM_LABEL_BORDER_ALPHA = 0
CURRENT_ITEM_LABEL_SHADOW = 000000
CURRENT_ITEM_LABEL_SHADOW_WIDTH = 0
CURRENT_ITEM_LABEL_SHADOW_X_OFFSET = 0
CURRENT_ITEM_LABEL_SHADOW_Y_OFFSET = 0
CURRENT_ITEM_LABEL_TEXT = {p['ink']}
CURRENT_ITEM_LABEL_TEXT_ALPHA = 255
CURRENT_ITEM_LABEL_TEXT_ALIGNMENT = 2
CURRENT_ITEM_LABEL_TEXT_LINE_SPACING = 0
CURRENT_ITEM_LABEL_TEXT_PADDING_TOP = 6
CURRENT_ITEM_LABEL_TEXT_PADDING_BOTTOM = 4
CURRENT_ITEM_LABEL_TEXT_PADDING_LEFT = 12
CURRENT_ITEM_LABEL_TEXT_PADDING_RIGHT = 12
CURRENT_ITEM_LABEL_LABEL_LONG_MODE = 1
"""
    (sch_dir / "muxplore_carousel.ini").write_text(plore_txt, encoding="utf-8")

    # 4. Theme Picker / Theme Downloader
    rx0 = spec.right_box[0]
    picker_txt = f"""[image_list]
IMAGE_LIST_PAD_LEFT = {rx0 + 6}
IMAGE_LIST_RADIUS = {spec.card_radius}

[misc]
CONTENT_ITEM_COUNT = {spec.list_item_count}
CONTENT_PADDING_LEFT = {spec.content_pad_left}
CONTENT_PADDING_TOP = {spec.content_pad_top}
CONTENT_WIDTH = {spec.dual_content_w}
CONTENT_HEIGHT = {spec.content_h}
"""
    for scr in ("muxpicker", "muxthemedown"):
        (sch_dir / f"{scr}.ini").write_text(picker_txt, encoding="utf-8")


def write_alternate_ini(pal_name: str, out_path: Path) -> None:
    p = PALETTES[pal_name]
    txt = f"""[background]
BACKGROUND = {p['bg']}
BACKGROUND_GRADIENT_COLOR = {p['bg2']}

[header]
HEADER_BACKGROUND = {p['hdr_bg']}
HEADER_TEXT = {p['hdr_ink']}

[footer]
FOOTER_BACKGROUND = {p['hdr_bg']}
FOOTER_TEXT = {p['hdr_ink']}

[date]
DATETIME_TEXT = {p['hdr_ink']}

[battery]
BATTERY_NORMAL = {p['bat_norm']}
BATTERY_ACTIVE = {p['bat_act']}
BATTERY_LOW = {p['bat_low']}

[network]
NETWORK_NORMAL = {p['net_norm']}
NETWORK_ACTIVE = {p['net_act']}

[bluetooth]
BLUETOOTH_NORMAL = {p['bt_norm']}
BLUETOOTH_ACTIVE = {p['bt_act']}

[list]
LIST_DEFAULT_BACKGROUND = {p['panel']}
LIST_DEFAULT_TEXT = {p['ink']}
LIST_DEFAULT_GLYPH_RECOLOUR = {p['ink']}
LIST_DEFAULT_GLYPH_RECOLOUR_ALPHA = 255
LIST_DISABLED_TEXT = {p['muted']}
LIST_FOCUS_BACKGROUND = {p['list_foc_bg']}
LIST_FOCUS_TEXT = {p['list_foc_fg']}
LIST_FOCUS_GLYPH_RECOLOUR = {p['list_foc_fg']}
LIST_FOCUS_GLYPH_RECOLOUR_ALPHA = 255
LIST_FOCUS_INDICATOR = {p['accent']}
LIST_FOCUS_INDICATOR_ALPHA = 255

[grid]
CELL_DEFAULT_BACKGROUND = {p['cell_def_bg']}
CELL_DEFAULT_BORDER = {p['cell_def_bdr']}
CELL_DEFAULT_TEXT = {p['cell_def_fg']}
CELL_FOCUS_BACKGROUND = {p['cell_foc_bg']}
CELL_FOCUS_BORDER = {p['cell_foc_bdr']}
CELL_FOCUS_TEXT = {p['cell_foc_fg']}
CELL_DEFAULT_IMAGE_RECOLOUR_ALPHA = 0
CELL_FOCUS_IMAGE_RECOLOUR_ALPHA = 0
CURRENT_ITEM_LABEL_TEXT = {p['ink']}

[navigation]
NAV_LR_GLYPH = {p['nav_x']}
NAV_UD_GLYPH = {p['nav_x']}
NAV_A_GLYPH = {p['nav_a']}
NAV_B_GLYPH = {p['nav_b']}
NAV_C_GLYPH = {p['nav_x']}
NAV_X_GLYPH = {p['nav_x']}
NAV_Y_GLYPH = {p['nav_y']}
NAV_Z_GLYPH = {p['nav_y']}
NAV_MENU_GLYPH = {p['nav_menu']}

[help]
HELP_BORDER = {p['cell_foc_bdr']}
HELP_TITLE = {p['accent']}

[dialogue]
DIALOGUE_BORDER = {p['cell_foc_bdr']}
DIALOGUE_TITLE = {p['accent']}
DIALOGUE_SELECTION = {p['accent']}

[keyboard]
OSK_BORDER = {p['cell_foc_bdr']}
OSK_TEXT_FOCUS = {p['list_foc_fg']}
OSK_ITEM_BACKGROUND_FOCUS = {p['list_foc_bg']}
OSK_ITEM_BORDER_FOCUS = {p['cell_foc_bdr']}

[bar]
BAR_BACKGROUND = {p['hdr_bg']}
BAR_BORDER = {p['cell_foc_bdr']}
BAR_PROGRESS_BACKGROUND = {p['bar_track']}
BAR_PROGRESS_ACTIVE_BACKGROUND = {p['accent']}
BAR_ICON = {p['hdr_ink']}

[roll]
ROLL_SELECT_TEXT = {p['list_foc_fg']}
ROLL_SELECT_BACKGROUND = {p['list_foc_bg']}
ROLL_BORDER_COLOUR = {p['cell_foc_bdr']}

[notification]
MSG_BACKGROUND = {p['hdr_bg']}
MSG_BORDER = {p['cell_foc_bdr']}
MSG_TEXT = {p['hdr_ink']}
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(txt, encoding="utf-8")


def write_native_rgb_dir(pal_name: str, rgb_dir: Path) -> None:
    p = PALETTES[pal_name]
    lr, lg, lb = p["rgb_left"]
    rr, rg, rb = p["rgb_right"]
    rgb_dir.mkdir(parents=True, exist_ok=True)
    (rgb_dir / "mode").write_text("1", encoding="utf-8")
    (rgb_dir / "bright").write_text(str(p["rgb_bri"]), encoding="utf-8")
    (rgb_dir / "colour_l").write_text(f"{lr:02X}{lg:02X}{lb:02X}", encoding="utf-8")
    (rgb_dir / "colour_r").write_text(f"{rr:02X}{rg:02X}{rb:02X}", encoding="utf-8")


def write_rgbconf(pal_name: str, out_path: Path) -> None:
    p = PALETTES[pal_name]
    lr, lg, lb = p["rgb_left"]
    rr, rg, rb = p["rgb_right"]
    bri = p["rgb_bri"]
    script = (
        "#!/bin/sh\n"
        "# shellcheck disable=SC1091,SC2105,SC2154\n\n"
        ". /opt/muos/script/var/config.sh\n\n"
        "RGB_CAP=$(GET_VAR \"device\" \"led/rgb\" 2>/dev/null || echo 0)\n"
        "[ \"${RGB_CAP:-0}\" = \"0\" ] && return 0\n"
        f"\"$MUOS_RGB_BIN\" -b AUTO 1 {bri} {rr} {rg} {rb} {lr} {lg} {lb}\n"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(script, encoding="utf-8")
    out_path.chmod(out_path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    write_native_rgb_dir(pal_name, out_path.parent)


def write_transition_jsons(pal_name: str, alt_dir: Path) -> None:
    p = PALETTES[pal_name]
    specs = {
        "bootlogo": {"background_colour": p["bg"], "background_gradient_colour": p["bg2"], "png_recolour": "FFFFFF", "png_recolour_alpha": 0},
        "charge": {"background_colour": p["bg"], "background_gradient_colour": p["bg2"], "png_recolour": "FFFFFF", "png_recolour_alpha": 0},
        "reboot": {"background_colour": p["bg"], "background_gradient_colour": p["bg2"], "png_recolour": "FFFFFF", "png_recolour_alpha": 0},
        "shutdown": {"background_colour": p["bg"], "background_gradient_colour": p["bg2"], "png_recolour": "FFFFFF", "png_recolour_alpha": 0},
        "reset": {"background_colour": "100912", "background_gradient_colour": "1A0A14", "png_recolour": "FFFFFF", "png_recolour_alpha": 0},
        "load": {"background_colour": p["bg"], "background_gradient_colour": p["bg2"], "png_recolour": "FFFFFF", "png_recolour_alpha": 0},
    }
    for kind, obj in specs.items():
        (alt_dir / f"{pal_name}_{kind}.json").write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Native Andromeda Overlay HUD Indicators (volume / bright / battery, 0..9)
# ---------------------------------------------------------------------------
def render_overlay_hud_pill(pal_name: str, kind: str, step: int, spec: ResolutionSpec) -> Image.Image:
    """Render one crisp 10-step NeoRetro HUD indicator pill for muOS Overlay System.

    Works natively on top of both Pickles and RetroArch in 2601.0 Jacaranda / 2606.0 Andromeda.
    Drawn at 2x supersampling and downsampled via Lanczos for smooth vector edges.
    """
    p = PALETTES[pal_name]
    is_light = p["mode"] == "light"
    sc = spec.scale_min

    # Even 1x dimensions with ~6px transparent safe margin matching stock 140x50 Andromeda HUDs
    w1 = max(156, round(164 * sc / 2) * 2)
    h1 = max(40, round(42 * sc / 2) * 2)
    W, H = w1 * 2, h1 * 2

    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pad = max(12, round(12 * sc))
    x0, y0, x1, y1 = pad, pad, W - pad, H - pad
    rad = max(14, round(16 * sc))

    # Soft external shadow (ONLY outside the 100% opaque capsule!)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh, "RGBA")
    sh_col = (39, 32, 56, 130) if is_light else (4, 3, 10, 165)
    sd.rounded_rectangle([x0 + 2, y0 + 4, x1 + 2, y1 + 5], radius=rad, fill=sh_col)
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(3, round(3.8 * sc)))))

    # 3-layer NeoRetro tactile capsule — 100% SOLID OPAQUE (alpha=255) so gameplay never bleeds through!
    # Dark = OPT 2 (Solid Obsidian), Light = L1 (Warm Archival Stone + crisp 1px outer hairline)
    d = ImageDraw.Draw(canvas, "RGBA")
    if is_light:
        fill_col = (239, 232, 220, 255)        # #EFE8DC warm ivory stone (matches bg2)
        hairline_col = (92, 82, 110, 255)      # #5C526E crisp 1px outer rim for bright sky/game scenes
        outer_bdr = (140, 125, 104, 255)       # #8C7D68 warm stone structural border
        inner_hi = (255, 255, 255, 255)        # crisp white paper inner highlight
    else:
        fill_col = (22, 18, 36, 255)           # #161224 solid obsidian
        hairline_col = None
        outer_bdr = (8, 6, 16, 255)            # deep dark rim
        inner_hi = (110, 99, 166, 255)         # #6E63A6 calm cosmic inner highlight

    if kind == "battery" and step <= 1:
        # Subtle alert rim when battery is critical (steps 0..1)
        inner_hi = h2rgba(p["accent"], 255)

    bw = max(3, round(3.0 * sc))
    d.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=fill_col, outline=outer_bdr, width=bw)
    if hairline_col is not None:
        # Subtle 1px outer hairline on Light so capsule stays sharp even on bright cream/sky scenes
        d.rounded_rectangle([x0 - 1, y0 - 1, x1 + 1, y1 + 1], radius=rad + 1, outline=hairline_col, width=max(1, round(1.5 * sc)))
    inset = max(3, round(3.0 * sc))
    d.rounded_rectangle(
        [x0 + inset, y0 + inset, x1 - inset, y1 - inset],
        radius=max(6, rad - inset),
        outline=inner_hi,
        width=max(2, round(2.0 * sc)),
    )

    # Semantic accent color per indicator kind & level
    if kind == "volume":
        lit_col = h2rgba(p["accent"], 255)
    elif kind == "bright":
        lit_col = h2rgba(p["gold"], 255)
    else:  # battery
        if step <= 2:
            lit_col = h2rgba(p["accent"], 255)
        elif step <= 4:
            lit_col = h2rgba(p["gold"], 255)
        else:
            lit_col = h2rgba(p["accent2"], 255)

    ink_col = h2rgba(p["ink"], 255)
    muted_col = h2rgba(p["muted"], 255)
    cy = (y0 + y1) // 2

    # Left vector icon zone
    ic_cx = x0 + max(28, round(30 * sc))
    sw_line = max(3, round(3.2 * sc))

    if kind == "volume":
        # Speaker box + cone
        sp_x = ic_cx - round(12 * sc)
        d.rounded_rectangle(
            [sp_x, cy - round(5.5 * sc), sp_x + round(6.5 * sc), cy + round(5.5 * sc)],
            radius=max(2, round(2 * sc)),
            fill=ink_col,
        )
        d.polygon(
            [
                (sp_x + round(5 * sc), cy - round(5.5 * sc)),
                (sp_x + round(14 * sc), cy - round(11.5 * sc)),
                (sp_x + round(14 * sc), cy + round(11.5 * sc)),
                (sp_x + round(5 * sc), cy + round(5.5 * sc)),
            ],
            fill=ink_col,
        )
        if step == 0:
            # Crisp rose mute cross
            mx0 = sp_x + round(17 * sc)
            mx1 = sp_x + round(26 * sc)
            my0 = cy - round(5 * sc)
            my1 = cy + round(5 * sc)
            d.line([(mx0, my0), (mx1, my1)], fill=lit_col, width=sw_line)
            d.line([(mx0, my1), (mx1, my0)], fill=lit_col, width=sw_line)
        else:
            ax = sp_x + round(11 * sc)
            r1 = round(9 * sc)
            d.arc([ax - r1, cy - r1, ax + r1, cy + r1], start=-46, end=46, fill=lit_col, width=sw_line)
            if step >= 5:
                r2 = round(14.5 * sc)
                d.arc([ax - r2, cy - r2, ax + r2, cy + r2], start=-48, end=48, fill=lit_col, width=sw_line)

    elif kind == "bright":
        # Retro sun glyph: center disc + 8 radial rays
        sun_col = muted_col if step == 0 else lit_col
        cr = round((5.5 if step == 0 else 6.2) * sc)
        d.ellipse([ic_cx - cr, cy - cr, ic_cx + cr, cy + cr], fill=sun_col)
        r_in = round(9.5 * sc)
        r_out = round((12.5 + (step / 9.0) * 3.0) * sc)
        for deg in range(0, 360, 45):
            ang = math.radians(deg)
            rx0 = ic_cx + round(math.cos(ang) * r_in)
            ry0 = cy + round(math.sin(ang) * r_in)
            rx1 = ic_cx + round(math.cos(ang) * r_out)
            ry1 = cy + round(math.sin(ang) * r_out)
            d.line([(rx0, ry0), (rx1, ry1)], fill=sun_col, width=max(3, round(3.0 * sc)))

    else:  # battery
        bw_ic = round(26 * sc)
        bh_ic = round(16 * sc)
        bx0 = ic_cx - bw_ic // 2 - round(2 * sc)
        by0 = cy - bh_ic // 2
        bx1 = bx0 + bw_ic
        by1 = by0 + bh_ic
        frame_col = lit_col if step <= 1 else ink_col
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=max(3, round(3.5 * sc)), outline=frame_col, width=sw_line)
        # Positive battery terminal nub
        nub_w = max(3, round(3.5 * sc))
        nub_h = round(7 * sc)
        d.rounded_rectangle(
            [bx1 + 1, cy - nub_h // 2, bx1 + 1 + nub_w, cy + nub_h // 2],
            radius=max(1, round(1.5 * sc)),
            fill=frame_col,
        )
        # Inner charge fill
        if step > 0:
            fi = max(4, round(4.5 * sc))
            max_fw = (bx1 - fi) - (bx0 + fi)
            fw = max(round(3 * sc), round(max_fw * (step / 9.0)))
            d.rounded_rectangle(
                [bx0 + fi, by0 + fi, bx0 + fi + fw, by1 - fi],
                radius=max(1, round(1.5 * sc)),
                fill=lit_col,
            )

    # Right segmented 9-bar meter inside a 100% opaque recessed NeoRetro trough
    tr_x0 = x0 + max(56, round(58 * sc))
    tr_x1 = x1 - max(14, round(15 * sc))
    tr_h = max(24, round(24 * sc))
    tr_y0 = cy - tr_h // 2
    tr_y1 = tr_y0 + tr_h
    trough_bg = (14, 11, 24, 255) if not is_light else (202, 188, 166, 255)
    trough_bdr = (68, 59, 108, 255) if not is_light else (152, 136, 114, 255)
    d.rounded_rectangle(
        [tr_x0, tr_y0, tr_x1, tr_y1],
        radius=max(6, round(7 * sc)),
        fill=trough_bg,
        outline=trough_bdr,
        width=max(2, round(1.8 * sc)),
    )

    n_segs = 9
    seg_pad_x = max(6, round(6 * sc))
    seg_pad_y = max(5, round(5 * sc))
    seg_gap = max(4, round(4 * sc))
    avail_w = (tr_x1 - tr_x0) - 2 * seg_pad_x - seg_gap * (n_segs - 1)
    seg_w = max(8, avail_w // n_segs)
    total_segs_w = seg_w * n_segs + seg_gap * (n_segs - 1)
    sx = tr_x0 + ((tr_x1 - tr_x0) - total_segs_w) // 2
    sy0 = tr_y0 + seg_pad_y
    sy1 = tr_y1 - seg_pad_y
    unlit_col = (48, 41, 78, 255) if not is_light else (221, 210, 190, 255)
    seg_r = max(2, round(2.5 * sc))

    for i in range(1, n_segs + 1):
        col = lit_col if i <= step else unlit_col
        d.rounded_rectangle([sx, sy0, sx + seg_w, sy1], radius=seg_r, fill=col)
        sx += seg_w + seg_gap

    return canvas.resize((w1, h1), Image.Resampling.LANCZOS)


def build_overlay_indicators(pal_name: str, spec: ResolutionSpec, res_dir: Path) -> None:
    """Build complete 10-step (0..9) Andromeda native overlay HUD sets for volume, bright, battery."""
    ov_root = res_dir / "overlay"
    for kind in ("volume", "bright", "battery"):
        kdir = ov_root / kind
        kdir.mkdir(parents=True, exist_ok=True)
        for step in range(10):
            im = render_overlay_hud_pill(pal_name, kind, step, spec)
            im.save(kdir / f"{kind}_{step}.png", optimize=True)


# ---------------------------------------------------------------------------
# Direction A v3 Horizontal Explore Carousel Stage Wall & Fallback Tiles
# ---------------------------------------------------------------------------
def _round_rgba_mask(img: Image.Image, radius: int) -> Image.Image:
    rgba = img.convert("RGBA")
    mask = Image.new("L", rgba.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, rgba.width - 1, rgba.height - 1], radius=radius, fill=255)
    out = Image.new("RGBA", rgba.size, (0, 0, 0, 0))
    out.paste(rgba, (0, 0), mask)
    return out


def render_carousel_stage_wall(pal_name: str, spec: ResolutionSpec) -> Image.Image:
    """Render Direction A v3 Explore Carousel backdrop (Sunlit Ivory on Light, Layered Studio Glow on Dark)."""
    p = PALETTES[pal_name]
    is_light = p["mode"] == "light"
    W, H = spec.w, spec.h
    cm = spec.carousel_metrics()

    if is_light:
        bg_top = (248, 244, 236)   # #F8F4EC warm ivory archival paper
        bg_bot = (239, 232, 220)   # #EFE8DC warm ivory stone (matches bg2)
        accent = (143, 59, 51)     # #8F3B33 deep editorial terracotta
    else:
        bg_top = (20, 17, 34)      # #141122
        bg_bot = (12, 10, 23)      # #0C0A17
        accent = tuple(h2rgb(p["accent"]))

    canvas = Image.new("RGBA", (W, H), (*bg_top, 255))
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    y_top, y_bot = spec.y_hdr_div + 1, spec.y_ftr_div - 1
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / span
        c = tuple(int(bg_top[i] * (1 - t) + bg_bot[i] * t) for i in range(3))
        gd.line([(0, y), (W, y)], fill=(*c, 255))
    canvas = Image.alpha_composite(canvas, grad)

    # Center spotlight (ADD light on both Light & Dark — use RGB-matched alpha=0 to avoid dark blur fringes!)
    cx = W // 2
    cy = cm["loc_y"] + cm["row_h"] // 2
    if is_light:
        glow = Image.new("RGBA", (W, H), (255, 253, 247, 0))
        gdr = ImageDraw.Draw(glow)
        rx = round(250 * spec.scale_x)
        ry = round(210 * spec.scale_y)
        gdr.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(255, 253, 247, 150))
        glow = glow.filter(ImageFilter.GaussianBlur(max(24, round(54 * spec.scale_min))))
    else:
        g1 = Image.new("RGBA", (W, H), (86, 212, 202, 0))
        rx1, ry1 = round(200 * spec.scale_x), round(175 * spec.scale_y)
        ImageDraw.Draw(g1).ellipse([cx - rx1, cy - ry1, cx + rx1, cy + ry1], fill=(86, 212, 202, 26))
        g1 = g1.filter(ImageFilter.GaussianBlur(max(24, round(52 * spec.scale_min))))
        canvas = Image.alpha_composite(canvas, g1)

        glow = Image.new("RGBA", (W, H), (*accent, 0))
        rx2, ry2 = round(160 * spec.scale_x), round(152 * spec.scale_y)
        ImageDraw.Draw(glow).ellipse([cx - rx2, cy - ry2, cx + rx2, cy + ry2], fill=(*accent, 64))
        glow = glow.filter(ImageFilter.GaussianBlur(max(24, round(52 * spec.scale_min))))
    canvas = Image.alpha_composite(canvas, glow)

    return draw_wall_chrome_dividers(canvas, pal_name, spec)


# ---------------------------------------------------------------------------
# Build Resolution Tree & Full Theme Directory
# ---------------------------------------------------------------------------
def build_resolution_tree(
    target_dir: Path,
    default_pal: str,
    spec: ResolutionSpec,
    icons_cache: dict[str, Image.Image],
    with_mp4: bool = True,
    showcase_style: str = "weblate",
) -> tuple[Image.Image, Image.Image]:
    """Render all native schemes, walls, grid icons, splashes, previews & MP4s for `spec`."""
    res_dir = target_dir / spec.name
    img_dir = res_dir / "image"
    wall_dir = img_dir / "wall"
    static_dir = img_dir / "static/muxlaunch"
    grid_dir = img_dir / "grid/muxlaunch"
    sch_dir = res_dir / "scheme"
    for d in (wall_dir, static_dir, grid_dir, sch_dir):
        d.mkdir(parents=True, exist_ok=True)

    # Schemes
    write_res_schemes(default_pal, spec, sch_dir, showcase_style=showcase_style)

    # Grid Icons sized natively to `spec.grid_icon_px`
    for it in LAUNCH_ITEMS:
        ic = icons_cache[it["id"]].resize((spec.grid_icon_px, spec.grid_icon_px), Image.Resampling.LANCZOS)
        ic.save(grid_dir / f"{it['id']}.png", optimize=True)

    # Base dithered backdrop
    p = PALETTES[default_pal]
    base_bg = draw_dither_bg(spec.w, spec.h, p["bg"], p["bg2"], p["dot"])

    # Main Menu wall with unified 3-layer outer casings behind all 8 bottom grid cells!
    grid_overlay = Image.new("RGBA", (spec.w, spec.h), (0, 0, 0, 0))
    draw_muxlaunch_grid_casings(grid_overlay, default_pal, spec)
    muxlaunch_wall = draw_wall_chrome_dividers(
        Image.alpha_composite(base_bg.copy(), grid_overlay), default_pal, spec
    )
    save_png_opt(muxlaunch_wall.convert("RGB"), wall_dir / "muxlaunch.png", quantize_opaque=False)

    # Full-width chassis & dual-vitrine walls (24-bit lossless RGB prevents any gradient banding seam!)
    full_wall = render_fullwidth_vitrine_wall(default_pal, base_bg, spec, kind="default")
    save_png_opt(full_wall.convert("RGB"), wall_dir / "default.png", quantize_opaque=False)

    dual_wall = render_dual_vitrine_wall(default_pal, base_bg, spec)
    dual_rgb = dual_wall.convert("RGB")
    for wname in ("muxplore.png", "muxplore_list.png", "muxcollect.png", "muxhistory.png", "muxactivity.png", "muxstart.png", "muxpicker.png", "muxthemedown.png"):
        save_png_opt(dual_rgb, wall_dir / wname, quantize_opaque=False)

    # Direction A v3 Horizontal Carousel Explore wall (Companion renders catalogue/Folder/grid)
    carousel_wall = render_carousel_stage_wall(default_pal, spec)
    save_png_opt(carousel_wall.convert("RGB"), wall_dir / "muxplore_carousel.png", quantize_opaque=False)

    for mkind in ("muxconfig", "muxapp", "muxinfo", "muxcharge", "muxmessage"):
        mw = render_module_wall(default_pal, mkind, base_bg, spec)
        save_png_opt(mw.convert("RGB"), wall_dir / f"{mkind}.png", quantize_opaque=False)

    # Upper muxlaunch showcase overlays (RGBA transparent bottom so muxlaunch.mp4 animates underneath!)
    explore_overlay = None
    for idx, it in enumerate(LAUNCH_ITEMS):
        ov = render_showcase_banner(
            default_pal, idx, spec, icons_cache, transparent_bg=True, showcase_style=showcase_style
        )
        ov.save(static_dir / f"{it['id']}.png", optimize=True)
        if idx == 0:
            explore_overlay = ov
    if explore_overlay is None:
        raise ValueError("The launch menu requires a first item for its preview")

    # Lightweight native ambient muxlaunch.mp4 (6s 10fps MPEG-4 for low CPU decode on H700)
    if with_mp4 and shutil.which("ffmpeg"):
        fps = 10
        total = 6 * fps
        q = 3 if (spec.w * spec.h <= 720 * 720 or PALETTES[default_pal]["mode"] == "dark") else 4
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            for fi in range(total):
                fr = render_ambient_wall_frame(default_pal, fi / total, base_bg, spec, grid_overlay)
                fr.save(td_p / f"f_{fi:04d}.png")
            encode_mp4_loop(td_p, wall_dir / "muxlaunch.mp4", fps=fps, q=q, gop=total)

    # Full generic Splash Suite (keep full 24-bit RGB for silky banding-free radial halos & gradients!)
    boot = render_transition_screen(default_pal, "bootlogo", spec)
    save_png_opt(boot, img_dir / "bootlogo.png", quantize_opaque=False)
    # bootlogo.bmp is needed on Allwinner H700 4:3/3:2/1:1 boot partitions (keep crisp uncompressed BMP where used)
    if spec.name in ("640x480", "720x480", "720x720"):
        boot.save(img_dir / "bootlogo.bmp")
    for role in ("charge", "reboot", "shutdown", "reset", "load", "kiosk"):
        save_png_opt(render_transition_screen(default_pal, role, spec), img_dir / f"{role}.png", quantize_opaque=False)

    # Fallback unscraped card
    render_none_box(default_pal, spec, icons_cache["explore"]).save(img_dir / "none_box.png", optimize=True)

    # Screensaver PNG + native full-quality 16s Console Gallery Reel MP4
    ss_icon = Image.open(DEVICES_DIR / "neoretro_emblem.png").convert("RGBA")
    sb = ss_icon.getbbox()
    if sb:
        ss_icon = ss_icon.crop(sb)
    ss_sz = max(128, round(128 * spec.scale_min))
    ss_canvas = Image.new("RGBA", (ss_sz, ss_sz), (0, 0, 0, 0))
    paste_fitted(ss_canvas, ss_icon, ss_sz // 2, ss_sz // 2, int(ss_sz * 0.92), int(ss_sz * 0.92))
    ss_canvas.save(img_dir / "screensaver.png", optimize=True)
    if with_mp4 and shutil.which("ffmpeg"):
        render_screensaver_mp4(default_pal, spec, img_dir / "screensaver.mp4")

    # Previews (preview.png + 4 native slides preview.0..3.png on every resolution)
    prev0 = render_full_preview(
        default_pal, "main", spec, muxlaunch_wall, explore_overlay, dual_wall, icons_cache, showcase_style=showcase_style
    )
    prev1 = render_full_preview(
        default_pal, "explore", spec, muxlaunch_wall, explore_overlay, dual_wall, icons_cache, showcase_style=showcase_style
    )
    prev2 = render_full_preview(
        default_pal, "bar", spec, muxlaunch_wall, explore_overlay, dual_wall, icons_cache,
        showcase_style=showcase_style, full_wall=full_wall,
    )
    size = (spec.preview_w, spec.preview_h)
    if spec.name == "640x480":
        # Only the list and settings captures are independent of the launcher version.
        screens = REPO_ROOT / "site/assets/screens"
        with Image.open(screens / f"{default_pal.lower()}_list.webp") as capture:
            prev1 = capture.convert("RGB")
        with Image.open(screens / f"{default_pal.lower()}_config.webp") as capture:
            prev3 = capture.convert("RGB")
    else:
        prev3 = render_full_preview(
            default_pal, "config", spec, muxlaunch_wall, explore_overlay, dual_wall, icons_cache,
            showcase_style=showcase_style, full_wall=full_wall,
        )
    frames = [img.resize(size, Image.Resampling.LANCZOS) for img in (prev0, prev1, prev2, prev3)]
    if spec.name == "640x480":
        frames[0].save(
            res_dir / "preview.gif", save_all=True, append_images=frames[1:],
            duration=1300, loop=0, optimize=True,
        )
    save_png_opt(frames[0], res_dir / "preview.png")
    for idx, frame in enumerate(frames):
        save_png_opt(frame, res_dir / f"preview.{idx}.png")

    # Native Andromeda 10-step HUD Overlays (volume / bright / battery, works over Pickles & RetroArch)
    build_overlay_indicators(default_pal, spec, res_dir)

    print(f"  [{spec.name}] built OK")
    return prev0, prev1


def build_theme_dir(
    target_dir: Path,
    default_pal: str,
    theme_name: str,
    resolutions: tuple[str, ...] = ALL_RESOLUTIONS,
    with_mp4: bool = True,
    showcase_style: str = "weblate",
) -> dict[str, tuple[Image.Image, Image.Image]]:
    print(f"=== Building {theme_name} ({default_pal}) across {len(resolutions)} res -> {target_dir} ===")
    if target_dir.exists():
        shutil.rmtree(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)

    # Metadata & OFL attribution
    (target_dir / "name.txt").write_text(theme_name + "\n", encoding="utf-8")
    (target_dir / "version.txt").write_text(THEME_VERSION + "\n", encoding="utf-8")
    # Supernova hides the gradient during video playback and restores it when disabled.
    # Older firmware reads only muxlaunch.ini, where the video layer needs transparency.
    launch = {"scheme": {"background": {"BACKGROUND_ALPHA": 255}}}
    (target_dir / "theme.json").write_text(
        json.dumps({"modules": {"muxlaunch": launch}}, indent=2) + "\n", encoding="utf-8"
    )
    (target_dir / "credits.txt").write_text(
        f"by: {AUTHOR_HANDLE}\n"
        f"{theme_name} v{RELEASE_SEMVER} ({REPO_URL})\n"
        f"Optional Companion: 82 platforms, Explore carousel, RetroArch sync, and day/night switching.\n"
        f"Support: boosty.to/websanya\n"
        f"Multi-resolution showcase theme for muOS 2601.x Jacaranda, 2606 Andromeda and 2612 Supernova (640x480, 720x480, 720x720, 1024x768, 1280x720).\n"
        f"Fonts: IBM Plex Sans (IBM Corp.) & JetBrains Mono (JetBrains s.r.o.) under SIL OFL 1.1 (see OFL.txt).\n",
        encoding="utf-8",
    )
    shutil.copy2(FONTS_DIR / "OFL.txt", target_dir / "OFL.txt")
    # Shared Fonts (root fallback — saves duplicating 400KB across 5 res!)
    font_root = target_dir / "font"
    font_root.mkdir(parents=True, exist_ok=True)
    shutil.copy2(FONT_SANS_SEMI, font_root / "default.ttf")
    shutil.copy2(FONT_SANS_BOLD, font_root / "muxlaunch.ttf")

    # Shared SVG Glyphs
    g_count = theme_glyphs.build_all_glyphs(target_dir / "glyph")
    print(f"  Generated {g_count} monochrome SVG glyphs")

    # Root global scheme + alternates + RGB
    write_global_ini(default_pal, target_dir / "scheme/global.ini")
    alt_dir = target_dir / "alternate"
    alt_dir.mkdir(parents=True, exist_ok=True)
    palette_family = (
        ("Dark", "Dark_Cyan", "Dark_Amber")
        if default_pal == "Dark"
        else ("Light", "Light_Jade", "Light_Cobalt")
    )
    for pal_k in palette_family:
        write_alternate_ini(pal_k, alt_dir / f"{pal_k}.ini")
        write_transition_jsons(pal_k, alt_dir)
        write_rgbconf(pal_k, alt_dir / "rgb" / pal_k / "rgbconf.sh")
    (target_dir / "active.txt").write_text(default_pal + "\n", encoding="utf-8")
    write_rgbconf(default_pal, target_dir / "rgb/rgbconf.sh")

    # Load clean menu icons once
    icons_cache: dict[str, Image.Image] = {}
    for it in LAUNCH_ITEMS:
        icons_cache[it["id"]] = Image.open(ICONS_DIR / f"icon_{it['id']}.png").convert("RGBA")

    # Build every requested resolution natively
    previews: dict[str, tuple[Image.Image, Image.Image]] = {}
    for rname in resolutions:
        previews[rname] = build_resolution_tree(
            target_dir, default_pal, SPECS[rname], icons_cache, with_mp4=with_mp4, showcase_style=showcase_style
        )

    import hashlib

    (target_dir / ".neoretro.json").write_text(
        json.dumps(
            {
                "brand": "NeoRetro",
                "name": theme_name,
                "variant": "dark" if default_pal == "Dark" else "light",
                "version": RELEASE_SEMVER,
                "muos_target": THEME_VERSION,
                "resolutions": list(resolutions),
                "explore_sha256": {
                    res: hashlib.sha256((target_dir / res / "image/static/muxlaunch/explore.png").read_bytes()).hexdigest()
                    for res in resolutions
                },
                "explore_grid_sha256": {
                    res: hashlib.sha256((target_dir / res / "image/grid/muxlaunch/explore.png").read_bytes()).hexdigest()
                    for res in resolutions
                },
                "author": AUTHOR_HANDLE,
                "repo": REPO_URL,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # Jacaranda 2601.x loads ONLY 1:1 PNG glyphs; build the three PNG fallback trees now
    # that every <res>/ directory and the shared root glyph/ tree already exist.
    png_count = theme_glyphs.build_png_glyph_fallbacks(target_dir, resolutions=resolutions)
    print(f"  Generated {png_count} Jacaranda 1:1 PNG glyph fallbacks")

    # Root fallback preview (640x480) & lightweight shared audio
    anchor = "640x480" if "640x480" in previews else resolutions[0]
    for fn in ("preview.png", "preview.0.png", "preview.1.png", "preview.2.png", "preview.3.png"):
        shutil.copy2(target_dir / anchor / fn, target_dir / fn)

    # Built-in standalone Folder artwork (universal short ROM folder aliases, no default.png
    # so user `.jpg` Folder packs are never shadowed under muOS 2606.0 extension-outer lookup).
    import importlib.util
    import sys
    cc_path = TOOLS_DIR / "compose-catalogue.py"
    cc_spec = importlib.util.spec_from_file_location("compose_catalogue", cc_path)
    if cc_spec and cc_spec.loader:
        cc_mod = importlib.util.module_from_spec(cc_spec)
        sys.modules["compose_catalogue"] = cc_mod
        cc_spec.loader.exec_module(cc_mod)
        mode_key = "dark" if default_pal == "Dark" else "light"
        standalone_src = REPO_ROOT / "build/standalone-folder-cards"
        h = hashlib.sha256()
        for src_p in (TOOLS_DIR / "layout_spec.py", cc_path):
            h.update(src_p.read_bytes())
        h.update(",".join(resolutions).encode("utf-8"))
        stamp_expected = h.hexdigest()
        mode_dir = standalone_src / mode_key
        stamp_file = mode_dir / ".stamp"
        fresh = (
            stamp_file.is_file()
            and stamp_file.read_text(encoding="utf-8").strip() == stamp_expected
            and all((mode_dir / r).is_dir() and any((mode_dir / r).glob("*.png")) for r in resolutions)
        )
        if not fresh:
            if mode_dir.exists():
                shutil.rmtree(mode_dir)
            cc_mod.build_standalone_folder_pack(standalone_src, resolutions=resolutions, modes=(mode_key,))
            mode_dir.mkdir(parents=True, exist_ok=True)
            stamp_file.write_text(stamp_expected + "\n", encoding="utf-8")
        cat_box_root = target_dir / "catalogue/Folder/box"
        if cat_box_root.exists():
            shutil.rmtree(cat_box_root)
        for rname in resolutions:
            src_r = mode_dir / rname
            dst_r = cat_box_root / rname
            dst_r.mkdir(parents=True, exist_ok=True)
            for png in sorted(src_r.glob("*.png")):
                shutil.copy2(png, dst_r / png.name)
        print(f"  Bundled standalone catalogue/Folder/box cards across {len(resolutions)} res ({mode_key})")

    snd_dir = target_dir / "sound"
    write_wav_tone(snd_dir / "navigate.wav", [(740, 0.024, 0.15)])
    write_wav_tone(snd_dir / "confirm.wav", [(587.3, 0.036, 0.19), (880.0, 0.068, 0.20)])
    write_wav_tone(snd_dir / "back.wav", [(523.3, 0.036, 0.17), (392.0, 0.058, 0.15)])
    write_wav_tone(snd_dir / "reboot.wav", [(440.0, 0.06, 0.18), (554.4, 0.06, 0.18), (659.3, 0.10, 0.20)])
    write_wav_tone(snd_dir / "shutdown.wav", [(523.3, 0.07, 0.18), (392.0, 0.08, 0.16), (261.6, 0.13, 0.15)])
    write_bgm_ogg(target_dir / "music/neoretro_studio.ogg")

    return previews


def main() -> None:
    ap = argparse.ArgumentParser(description="Build NeoRetro Dark & Light multi-resolution muOS themes.")
    ap.add_argument("--out-dir", type=Path, default=REPO_ROOT / "build/themes", help="Output parent directory")
    ap.add_argument("--palette", choices=["both", "Dark", "Light"], default="both")
    ap.add_argument("--res", default="all", help="Comma-separated resolutions or 'all'")
    ap.add_argument("--no-mp4", action="store_true", help="Skip MP4 generation for fast iteration")
    ap.add_argument(
        "--showcase-style",
        choices=["weblate", "en-specs"],
        default="weblate",
        help="Upper muxlaunch vitrine mode: 'weblate' (default, zero baked English, live LVGL CURRENT_ITEM_LABEL) or 'en-specs'",
    )
    ap.add_argument("--dump-previews", type=Path, default=None, help="Optional dir to dump full-res PNG previews for QA")
    args = ap.parse_args()

    res_list = ALL_RESOLUTIONS if args.res == "all" else tuple(r.strip() for r in args.res.split(",") if r.strip())
    for r in res_list:
        if r not in SPECS:
            raise SystemExit(f"Unknown resolution '{r}'. Choices: {', '.join(ALL_RESOLUTIONS)}")

    targets = []
    if args.palette in ("both", "Dark"):
        targets.append(("Dark", "NeoRetro Dark"))
    if args.palette in ("both", "Light"):
        targets.append(("Light", "NeoRetro Light"))

    for pal, tname in targets:
        previews = build_theme_dir(
            args.out_dir / tname,
            pal,
            tname,
            resolutions=res_list,
            with_mp4=not args.no_mp4,
            showcase_style=args.showcase_style,
        )
        if args.dump_previews:
            args.dump_previews.mkdir(parents=True, exist_ok=True)
            slug = pal.lower()
            for rname, (p0, p1) in previews.items():
                p0.save(args.dump_previews / f"{slug}_{rname}_main.png")
                p1.save(args.dump_previews / f"{slug}_{rname}_explore.png")


if __name__ == "__main__":
    main()
