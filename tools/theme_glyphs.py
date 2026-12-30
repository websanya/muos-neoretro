#!/usr/bin/env python3
"""NeoRetro Monochrome SVG Glyph Generator for muOS 2606.0 Andromeda+ (PlutoSVG-safe).

Covers 100% of the official MustardOS glyph manifest (1,070 paths across 81 modules)
plus Andromeda 2606.0 missing upstream slots, Task Toolkit fallbacks, and popular
third-party app glyphs in a unified 4px monochrome outline aesthetic.

Key optical alignment invariants:
  - Header battery shifted cleanly right (x=6..61 in 64px viewBox) so right terminal
    aligns pixel-for-pixel with the outer card margin (x=W-margin) while hugging the % text.
  - Footer button SVGs use compact trimmed viewBox (46x64 for flush-left A, 82x64 with
    +36u lead-in for B/C/X/Y/Z and 88x64 pills for Menu/L1/R1/Start) so each button tightly
    binds to its own label while maintaining crisp separation from the previous action.
"""

from __future__ import annotations

import io
import shutil
import subprocess  # nosec B404
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

C = "#F6F1E6"
MANIFEST_PATH = Path(__file__).resolve().parent / "muos_glyph_manifest.txt"

# Extra glyphs missing from upstream MustardOS 2606.0 or needed by Companion / third-party tasks & apps
EXTRA_GLYPHS: tuple[str, ...] = (
    # Task Toolkit fallback (muxtask.c default when # ICON: is omitted) + legacy/custom names
    "muxtask/task.svg",
    "muxtask/custom.svg",
    "muxtask/collection.svg",
    "muxtask/info.svg",
    # Missing upstream Andromeda 2606.0 ui_muxshare.h slots
    "muxbackup/hook.svg",
    "muxstorage/hook.svg",
    "muxdanger/onlinecores.svg",
    "muxtweakadv/rumble_strength.svg",
    "muxcolour/gradient_red.svg",
    "muxcolour/gradient_green.svg",
    "muxcolour/gradient_blue.svg",
    "muxcolour/gradient_light.svg",
    "muxwebserv/spare.svg",
    "muxwebserv/spare_extra.svg",
    "muxwebserv/spare_final.svg",
    "muxwebserv/spare_more.svg",
    "muxwebserv/spare_last.svg",
    # History fallback (muxhistory.c)
    "muxhistory/unknown.svg",
    # Popular third-party muOS apps (fallback if app bundle lacks glyph)
    "muxapp/scrappy.svg",
    "muxapp/artie.svg",
    "muxapp/syncthing.svg",
    "muxapp/observer.svg",
)


def wrap_svg(body: str, width: int = 64, height: int = 64) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" fill="none">\n'
        f"  {body}\n"
        f"</svg>\n"
    )


def battery_svg(level: int, charging: bool = False) -> str:
    # Shifted cleanly right (body x=6..52, terminal x=54..60) so right edge aligns
    # flush with the outer content vertical (W - margin) when [status] PADDING_RIGHT=4..7.
    parts = [
        f'<rect x="6" y="18" width="46" height="28" rx="6" stroke="{C}" stroke-width="4"/>',
        f'<rect x="54" y="26" width="6" height="12" rx="2.5" fill="{C}"/>',
    ]
    if charging:
        parts.append(f'<polygon points="32,22 21,34 29,34 26,42 38,30 30,30" fill="{C}"/>')
    else:
        if level > 0:
            fw = max(4, int(34 * min(100, level) / 100))
            parts.append(f'<rect x="12" y="24" width="{fw}" height="16" rx="2.5" fill="{C}"/>')
        else:
            parts.append(f'<line x1="29" y1="24" x2="29" y2="33" stroke="{C}" stroke-width="4" stroke-linecap="round"/>')
            parts.append(f'<circle cx="29" cy="39" r="2.2" fill="{C}"/>')
    return wrap_svg("\n  ".join(parts))


def footer_button_svg(letter_paths: str, lead_in: int = 0) -> str:
    cx = 21.5 + lead_in
    w = 46 + lead_in
    return wrap_svg(
        f'<circle cx="{cx}" cy="32" r="19.5" stroke="{C}" stroke-width="4.0"/>\n  {letter_paths}',
        width=w,
        height=64,
    )


def footer_pill_svg(inner_paths: str, lead_in: int = 36) -> str:
    rx = 2 + lead_in
    w = 52 + lead_in
    return wrap_svg(
        f'<rect x="{rx}" y="19" width="48" height="26" rx="13" stroke="{C}" stroke-width="4.0"/>\n  {inner_paths}',
        width=w,
        height=64,
    )


def build_semantic_icons() -> dict[str, str]:
    """Return ~85 crisp 64x64 PlutoSVG-safe monochrome outline SVG primitives."""
    w = wrap_svg
    icons: dict[str, str] = {
        # --- Core browsing & system ---
        "folder": w(
            f'<path d="M8 20C8 16.7 10.7 14 14 14H26L31 20H50C53.3 20 56 22.7 56 26V46C56 49.3 53.3 52 50 52H14C10.7 52 8 49.3 8 46V20Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<line x1="8" y1="28" x2="56" y2="28" stroke="{C}" stroke-width="3.5"/>'
        ),
        "rom": w(
            f'<rect x="14" y="10" width="36" height="44" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<rect x="21" y="17" width="22" height="16" rx="2" stroke="{C}" stroke-width="3.5"/>\n  '
            f'<path d="M22 41H42M26 47H38" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>'
        ),
        "star": w(
            f'<polygon points="32,10 38.5,24 54,26 42.5,36.8 45.5,52 32,44.5 18.5,52 21.5,36.8 10,26 25.5,24" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>'
        ),
        "clock": w(
            f'<circle cx="32" cy="32" r="22" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M32 20V33L41 38" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "gear": w(
            f'<circle cx="32" cy="32" r="9" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M32 10V16M32 48V54M10 32H16M48 32H54M16.5 16.5L21 21M43 43L47.5 47.5M47.5 16.5L43 21M21 43L16.5 47.5" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>'
        ),
        "custom_display": w(
            f'<rect x="10" y="12" width="44" height="30" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M22 52H42M32 42V52" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
            f'<circle cx="24" cy="27" r="4" fill="{C}"/>\n  <circle cx="40" cy="27" r="4" fill="{C}"/>'
        ),
        "palette": w(
            f'<circle cx="32" cy="32" r="22" stroke="{C}" stroke-width="4"/>\n  '
            f'<circle cx="24" cy="24" r="3.5" fill="{C}"/><circle cx="38" cy="22" r="3.5" fill="{C}"/>\n  '
            f'<circle cx="43" cy="34" r="3.5" fill="{C}"/><circle cx="23" cy="37" r="3.5" fill="{C}"/>'
        ),
        "wifi": w(
            f'<path d="M10 25C22 14 42 14 54 25" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>\n  '
            f'<path d="M18 34C26 27 38 27 46 34" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>\n  '
            f'<path d="M25 42C29 38.5 35 38.5 39 42" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>\n  '
            f'<circle cx="32" cy="50" r="3.5" fill="{C}"/>'
        ),
        "bluetooth": w(
            f'<path d="M22 20L44 42L32 54V10L44 22L22 44" stroke="{C}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "ethernet": w(
            f'<rect x="10" y="12" width="44" height="40" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M22 12V24M32 12V24M42 12V24" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>\n  '
            f'<path d="M22 42H42V52H22V42Z" stroke="{C}" stroke-width="3.5" stroke-linejoin="round"/>'
        ),
        "power": w(
            f'<path d="M32 12V30" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>\n  '
            f'<path d="M20 19C14.5 23 12 29.5 13.5 36.5C15.5 45.5 23 51 32 51C41 51 48.5 45.5 50.5 36.5C52 29.5 49.5 23 44 19" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>'
        ),
        "sdcard": w(
            f'<path d="M16 10H38L48 20V54H16V10Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<path d="M24 18V26M30 18V26M36 18V26" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>\n  '
            f'<rect x="23" y="36" width="18" height="10" rx="2" stroke="{C}" stroke-width="3"/>'
        ),
        "backup": w(
            f'<rect x="12" y="12" width="40" height="40" rx="6" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M22 12V26H42V12" stroke="{C}" stroke-width="3.5"/>\n  '
            f'<rect x="22" y="34" width="20" height="18" rx="2" stroke="{C}" stroke-width="3.5"/>'
        ),
        "colour": w(
            f'<circle cx="32" cy="32" r="20" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M32 12A20 20 0 0 1 32 52Z" fill="{C}"/>'
        ),
        "chip": w(
            f'<rect x="18" y="18" width="28" height="28" rx="4" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M24 10V18M32 10V18M40 10V18M24 46V54M32 46V54M40 46V54M10 24H18M10 32H18M10 40H18M46 24H54M46 32H54M46 40H54" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>'
        ),
        "access": w(
            f'<circle cx="32" cy="16" r="5" fill="{C}"/>\n  '
            f'<path d="M14 26H50M32 26V40M32 40L22 54M32 40L42 54" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "interface": w(
            f'<rect x="10" y="14" width="44" height="36" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<line x1="10" y1="24" x2="54" y2="24" stroke="{C}" stroke-width="3.5"/>\n  '
            f'<line x1="28" y1="24" x2="28" y2="50" stroke="{C}" stroke-width="3.5"/>'
        ),
        "gamepad": w(
            f'<rect x="8" y="18" width="48" height="28" rx="14" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M22 26V38M16 32H28" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
            f'<circle cx="42" cy="29" r="3" fill="{C}"/><circle cx="48" cy="35" r="3" fill="{C}"/>'
        ),
        "apps": w(
            f'<rect x="12" y="12" width="16" height="16" rx="4" stroke="{C}" stroke-width="4"/>\n  '
            f'<rect x="36" y="12" width="16" height="16" rx="4" stroke="{C}" stroke-width="4"/>\n  '
            f'<rect x="12" y="36" width="16" height="16" rx="4" stroke="{C}" stroke-width="4"/>\n  '
            f'<rect x="36" y="36" width="16" height="16" rx="4" stroke="{C}" stroke-width="4"/>'
        ),
        "info": w(
            f'<circle cx="32" cy="32" r="22" stroke="{C}" stroke-width="4"/>\n  '
            f'<circle cx="32" cy="21" r="3" fill="{C}"/>\n  '
            f'<line x1="32" y1="29" x2="32" y2="44" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>'
        ),
        "reboot": w(
            f'<path d="M48 24A18 18 0 1 0 50 35" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>\n  '
            f'<polygon points="52,14 52,28 38,26" fill="{C}"/>'
        ),
        # --- Controls, Sliders, Tools, Tasks ---
        "sliders": w(
            f'<path d="M12 20H52M12 32H52M12 44H52" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
            f'<circle cx="24" cy="20" r="5" fill="{C}"/><circle cx="42" cy="32" r="5" fill="{C}"/><circle cx="28" cy="44" r="5" fill="{C}"/>'
        ),
        "wrench": w(
            f'<path d="M46 18C42 14 35 14 31 18C28 21 27 25 28 29L14 43C12 45 12 48 14 50C16 52 19 52 21 50L35 36C39 37 43 36 46 33C50 29 50 22 46 18Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<circle cx="41" cy="23" r="2.5" fill="{C}"/>'
        ),
        "diagnostic": w(
            f'<rect x="10" y="14" width="44" height="36" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M16 34H24L29 22L36 42L41 34H48" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "trash": w(
            f'<path d="M14 18H50M24 18V12H40V18M19 18L21 52H43L45 18" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>\n  '
            f'<path d="M27 27V44M37 27V44" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>'
        ),
        "broom": w(
            f'<path d="M42 12L28 30M18 32L36 40L26 52L12 44L18 32Z" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>\n  '
            f'<path d="M46 28H54M50 24V32" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>'
        ),
        "task": w(
            f'<rect x="14" y="12" width="36" height="42" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M24 12V9H40V12" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<path d="M22 27L26 31L34 23M22 41H42" stroke="{C}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "archive": w(
            f'<rect x="10" y="14" width="44" height="12" rx="3" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M14 26V48C14 50.2 15.8 52 18 52H46C48.2 52 50 50.2 50 48V26" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M26 36H38" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        ),
        "retroarch": w(
            f'<path d="M14 38L20 22H44L50 38H44L41 32H23L20 38H14Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<path d="M22 14L26 22M42 14L38 22M20 44H28M36 44H44" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
            f'<circle cx="27" cy="27" r="2.2" fill="{C}"/><circle cx="37" cy="27" r="2.2" fill="{C}"/>'
        ),
        "terminal": w(
            f'<rect x="10" y="14" width="44" height="36" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M19 25L27 32L19 39M32 39H45" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "code": w(
            f'<path d="M22 20L10 32L22 44M42 20L54 32L42 44M36 16L28 48" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "portmaster": w(
            f'<circle cx="32" cy="32" r="18" stroke="{C}" stroke-width="4"/>\n  '
            f'<circle cx="32" cy="32" r="5" fill="{C}"/>\n  '
            f'<path d="M32 8V18M32 46V56M8 32H18M46 32H56M15 15L22 22M42 42L49 49M49 15L42 22M22 42L15 49" stroke="{C}" stroke-width="3.8" stroke-linecap="round"/>'
        ),
        # --- Search, Sort, Filter, Tags ---
        "search": w(
            f'<circle cx="28" cy="28" r="16" stroke="{C}" stroke-width="4"/>\n  '
            f'<line x1="40" y1="40" x2="53" y2="53" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>'
        ),
        "filter": w(
            f'<polygon points="10,14 54,14 37,33 37,50 27,46 27,33" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>'
        ),
        "sort": w(
            f'<path d="M20 14V50M20 50L13 43M20 50L27 43M44 50V14M44 14L37 21M44 14L51 21" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "tag": w(
            f'<path d="M12 30V12H30L52 34L34 52L12 30Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<circle cx="23" cy="23" r="3" fill="{C}"/>'
        ),
        "bookmark": w(
            f'<path d="M18 12H46V52L32 42L18 52V12Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>'
        ),
        "flag": w(
            f'<path d="M18 12V54M18 14H48L42 25L48 36H18" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        # --- Media, Audio, Video, Display ---
        "play": w(
            f'<polygon points="20,14 50,32 20,50" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>'
        ),
        "pause": w(
            f'<rect x="17" y="14" width="10" height="36" rx="2.5" stroke="{C}" stroke-width="4"/>\n  '
            f'<rect x="37" y="14" width="10" height="36" rx="2.5" stroke="{C}" stroke-width="4"/>'
        ),
        "fastforward": w(
            f'<polygon points="10,16 32,32 10,48" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<polygon points="32,16 54,32 32,48" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>'
        ),
        "slowmo": w(
            f'<circle cx="32" cy="32" r="20" stroke="{C}" stroke-width="4" stroke-dasharray="6 5"/>\n  '
            f'<polygon points="27,22 42,32 27,42" fill="{C}"/>'
        ),
        "eject": w(
            f'<polygon points="32,14 50,36 14,36" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<rect x="14" y="44" width="36" height="6" rx="2" fill="{C}"/>'
        ),
        "disc": w(
            f'<circle cx="32" cy="32" r="22" stroke="{C}" stroke-width="4"/>\n  '
            f'<circle cx="32" cy="32" r="7" stroke="{C}" stroke-width="4"/>\n  '
            f'<circle cx="32" cy="32" r="2" fill="{C}"/>'
        ),
        "speaker": w(
            f'<path d="M12 25H21L34 14V50L21 39H12V25Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<path d="M43 24C47 28 47 36 43 40M49 18C56 25 56 39 49 46" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        ),
        "mute": w(
            f'<path d="M12 25H21L34 14V50L21 39H12V25Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<path d="M43 24L55 40M55 24L43 40" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        ),
        "music": w(
            f'<path d="M24 44V18L50 13V39" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>\n  '
            f'<circle cx="19" cy="45" r="5.5" stroke="{C}" stroke-width="4"/>\n  '
            f'<circle cx="45" cy="40" r="5.5" stroke="{C}" stroke-width="4"/>'
        ),
        "video": w(
            f'<rect x="10" y="16" width="32" height="32" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<polygon points="42,26 55,19 55,45 42,38" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>'
        ),
        "monitor": w(
            f'<rect x="10" y="12" width="44" height="32" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M22 52H42M32 44V52" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        ),
        "hdmi": w(
            f'<path d="M14 20H50V36L44 44H20L14 36V20Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<line x1="22" y1="31" x2="42" y2="31" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        ),
        "camera": w(
            f'<path d="M10 22H19L23 15H41L45 22H54V48H10V22Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<circle cx="32" cy="35" r="8" stroke="{C}" stroke-width="4"/>'
        ),
        "image": w(
            f'<rect x="10" y="14" width="44" height="36" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<circle cx="22" cy="25" r="3.5" fill="{C}"/>\n  '
            f'<path d="M12 44L25 32L35 41L42 35L52 44" stroke="{C}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "sun": w(
            f'<circle cx="32" cy="32" r="10" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M32 8V15M32 49V56M8 32H15M49 32H56M15 15L20 20M44 44L49 49M49 15L44 20M20 44L15 49" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        ),
        "moon": w(
            f'<path d="M44 39A17 17 0 1 1 25 14A14 14 0 0 0 44 39Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>'
        ),
        "sparkles": w(
            f'<path d="M32 10L36 26L52 30L36 34L32 50L28 34L12 30L28 26L32 10Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<path d="M48 12V20M44 16H52" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>'
        ),
        "layers": w(
            f'<polygon points="32,12 54,23 32,34 10,23" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<path d="M10 34L32 45L54 34M10 44L32 55L54 44" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "crop": w(
            f'<path d="M20 10V44H54M10 20H44V54" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "zoom": w(
            f'<circle cx="28" cy="28" r="15" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M28 21V35M21 28H35M40 40L53 53" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        ),
        "rotate": w(
            f'<path d="M48 32A16 16 0 1 1 43 20" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
            f'<path d="M44 10V22H32" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        # --- Battery, Thermal, Performance, Hardware ---
        "battery": w(
            f'<rect x="8" y="18" width="42" height="28" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<rect x="52" y="26" width="5" height="12" rx="2" fill="{C}"/>\n  '
            f'<rect x="15" y="25" width="22" height="14" rx="2" fill="{C}"/>'
        ),
        "bolt": w(
            f'<polygon points="36,10 16,35 30,35 26,54 48,29 34,29" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>'
        ),
        "speedometer": w(
            f'<path d="M12 44A22 22 0 1 1 52 44" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
            f'<path d="M32 38L44 24" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
            f'<circle cx="32" cy="40" r="4" fill="{C}"/>'
        ),
        "thermometer": w(
            f'<path d="M27 14A5 5 0 0 1 37 14V36A10 10 0 1 1 27 36V14Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<circle cx="32" cy="44" r="4" fill="{C}"/>\n  '
            f'<line x1="32" y1="26" x2="32" y2="40" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>'
        ),
        "fan": w(
            f'<circle cx="32" cy="32" r="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M32 27C30 16 40 10 44 17C46 21 41 27 37 29M37 32C48 30 54 40 47 44C43 46 37 41 35 37M32 37C34 48 24 54 20 47C18 43 23 37 27 35M27 32C16 34 10 24 17 20C21 18 27 23 29 27" stroke="{C}" stroke-width="3.5" stroke-linejoin="round"/>'
        ),
        "flame": w(
            f'<path d="M33 10C39 20 48 25 48 36C48 45 41 52 32 52C23 52 16 45 16 36C16 28 21 22 25 18C24 24 28 27 30 27C28 20 30 14 33 10Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>'
        ),
        "led": w(
            f'<path d="M22 36C18 32 17 26 20 20C23 14 29 12 35 13C42 14 47 21 46 28C45 32 43 34 40 37V43H24V37L22 36Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<path d="M26 50H38" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        ),
        "rumble": w(
            f'<rect x="20" y="16" width="24" height="32" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M12 22L8 27L12 32L8 37L12 42M52 22L56 27L52 32L56 37L52 42" stroke="{C}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "usb": w(
            f'<path d="M32 12V46M32 12L26 19M32 12L38 19M32 36L20 28V22M32 32L44 25V20" stroke="{C}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>\n  '
            f'<circle cx="32" cy="50" r="4" fill="{C}"/><circle cx="20" cy="20" r="3" fill="{C}"/><rect x="41" y="16" width="6" height="6" fill="{C}"/>'
        ),
        # --- Security, Visibility, Network, Web ---
        "lock": w(
            f'<rect x="14" y="28" width="36" height="24" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M22 28V20C22 14.5 26.5 10 32 10C37.5 10 42 14.5 42 20V28" stroke="{C}" stroke-width="4"/>\n  '
            f'<circle cx="32" cy="40" r="3" fill="{C}"/>'
        ),
        "key": w(
            f'<circle cx="22" cy="28" r="10" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M31 32L53 46M43 40L40 46M49 44L46 50" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "shield": w(
            f'<path d="M32 10L50 17V32C50 43 42 50 32 54C22 50 14 43 14 32V17L32 10Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<path d="M24 32L30 38L41 26" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "eye": w(
            f'<path d="M8 32C14 21 22 16 32 16C42 16 50 21 56 32C50 43 42 48 32 48C22 48 14 43 8 32Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<circle cx="32" cy="32" r="7" stroke="{C}" stroke-width="4"/>'
        ),
        "globe": w(
            f'<circle cx="32" cy="32" r="21" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M12 32H52M32 11C38 17 41 24 41 32C41 40 38 47 32 53C26 47 23 40 23 32C23 24 26 17 32 11Z" stroke="{C}" stroke-width="3.5"/>'
        ),
        "link": w(
            f'<path d="M26 38L38 26M22 28L16 34C12 38 12 44 16 48C20 52 26 52 30 48L36 42M42 36L48 30C52 26 52 20 48 16C44 12 38 12 34 16L28 22" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        ),
        "server": w(
            f'<rect x="12" y="12" width="40" height="16" rx="4" stroke="{C}" stroke-width="4"/>\n  '
            f'<rect x="12" y="36" width="40" height="16" rx="4" stroke="{C}" stroke-width="4"/>\n  '
            f'<circle cx="21" cy="20" r="2.5" fill="{C}"/><circle cx="21" cy="44" r="2.5" fill="{C}"/>\n  '
            f'<path d="M30 20H44M30 44H44" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>'
        ),
        # --- Transfer, Sync, Files, Text, Reader ---
        "download": w(
            f'<path d="M32 12V40M32 40L21 29M32 40L43 29M12 46V52H52V46" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "upload": w(
            f'<path d="M32 42V14M32 14L21 25M32 14L43 25M12 46V52H52V46" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "sync": w(
            f'<path d="M16 26A17 17 0 0 1 46 21M48 38A17 17 0 0 1 18 43" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
            f'<path d="M47 13V23H37M17 51V41H27" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "book": w(
            f'<path d="M10 16H26C29.3 16 32 18.7 32 22V50C32 47.5 29.5 46 26 46H10V16Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<path d="M54 16H38C34.7 16 32 18.7 32 22V50C32 47.5 34.5 46 38 46H54V16Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>'
        ),
        "document": w(
            f'<path d="M16 10H38L48 20V54H16V10Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<path d="M24 30H40M24 38H40M24 46H34" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>'
        ),
        "font": w(
            f'<path d="M16 48L28 16L40 48M20 38H36M44 28H54M49 28V48" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "keyboard": w(
            f'<rect x="8" y="18" width="48" height="28" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M16 26H20M26 26H30M36 26H40M46 26H48M16 33H20M26 33H30M36 33H40M46 33H48M22 40H42" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>'
        ),
        # --- Status, Metrics, People, Misc ---
        "calendar": w(
            f'<rect x="10" y="16" width="44" height="38" rx="5" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M22 10V20M42 10V20M10 27H54" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
            f'<circle cx="24" cy="38" r="2.8" fill="{C}"/><circle cx="34" cy="38" r="2.8" fill="{C}"/><circle cx="44" cy="38" r="2.8" fill="{C}"/>'
        ),
        "bell": w(
            f'<path d="M18 38V26C18 18.3 24.3 12 32 12C39.7 12 46 18.3 46 26V38L51 44H13L18 38Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<path d="M27 49C28.2 52 30 53 32 53C34 53 35.8 52 37 49" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        ),
        "trophy": w(
            f'<path d="M20 14H44V26C44 33 38.6 38 32 38C25.4 38 20 33 20 26V14Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<path d="M20 18H12V24C12 28 15 31 20 31M44 18H52V24C52 28 49 31 44 31M32 38V48M22 50H42" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "chart": w(
            f'<path d="M12 50H52M18 44V30M32 44V16M46 44V24" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>'
        ),
        "user": w(
            f'<circle cx="32" cy="21" r="9" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M14 52C14 42 22 36 32 36C42 36 50 42 50 52" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        ),
        "home": w(
            f'<path d="M10 30L32 12L54 30M17 26V52H47V26" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>\n  '
            f'<rect x="27" y="38" width="10" height="14" stroke="{C}" stroke-width="3.5"/>'
        ),
        "check": w(
            f'<circle cx="32" cy="32" r="21" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M21 32L29 40L44 24" stroke="{C}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "cross": w(
            f'<circle cx="32" cy="32" r="21" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M23 23L41 41M41 23L23 41" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>'
        ),
        "warning": w(
            f'<polygon points="32,10 54,50 10,50" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<line x1="32" y1="24" x2="32" y2="37" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
            f'<circle cx="32" cy="44" r="2.5" fill="{C}"/>'
        ),
        "skull": w(
            f'<path d="M16 32C16 21 23 13 32 13C41 13 48 21 48 32C48 38 45 42 42 44V51H22V44C19 42 16 38 16 32Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
            f'<circle cx="25" cy="31" r="3.2" fill="{C}"/><circle cx="39" cy="31" r="3.2" fill="{C}"/>\n  '
            f'<path d="M28 46V51M36 46V51" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>'
        ),
        "heart": w(
            f'<path d="M32 51L14 33C9 28 9 20 14 15C19 10 26 11 32 18C38 11 45 10 50 15C55 20 55 28 50 33L32 51Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>'
        ),
        "hash": w(
            f'<path d="M24 12L18 52M46 12L40 52M12 24H52M10 40H50" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        ),
        "list": w(
            f'<path d="M22 18H52M22 32H52M22 46H52" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
            f'<circle cx="13" cy="18" r="2.8" fill="{C}"/><circle cx="13" cy="32" r="2.8" fill="{C}"/><circle cx="13" cy="46" r="2.8" fill="{C}"/>'
        ),
        "swap": w(
            f'<path d="M14 23H48M48 23L40 15M48 23L40 31M50 41H16M16 41L24 33M16 41L24 49" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "shuffle": w(
            f'<path d="M12 20H22L40 44H52M12 44H22L40 20H52M46 14L52 20L46 26M46 38L52 44L46 50" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "grid": w(
            f'<rect x="11" y="11" width="17" height="17" rx="3" stroke="{C}" stroke-width="4"/>\n  '
            f'<rect x="36" y="11" width="17" height="17" rx="3" stroke="{C}" stroke-width="4"/>\n  '
            f'<rect x="11" y="36" width="17" height="17" rx="3" stroke="{C}" stroke-width="4"/>\n  '
            f'<rect x="36" y="36" width="17" height="17" rx="3" stroke="{C}" stroke-width="4"/>'
        ),
        "news": w(
            f'<rect x="10" y="14" width="44" height="36" rx="4" stroke="{C}" stroke-width="4"/>\n  '
            f'<rect x="17" y="21" width="14" height="12" rx="1.5" stroke="{C}" stroke-width="3"/>\n  '
            f'<path d="M37 23H47M37 31H47M17 41H47" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>'
        ),
        "language": w(
            f'<circle cx="32" cy="32" r="21" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M12 24H52M12 40H52M32 11C25 18 25 46 32 53C39 46 39 18 32 11Z" stroke="{C}" stroke-width="3.2"/>'
        ),
        "hook": w(
            f'<path d="M36 12V36C36 43 30 49 23 49C16 49 12 44 12 37C12 33 14 30 17 28" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
            f'<circle cx="36" cy="12" r="4" stroke="{C}" stroke-width="3.5"/>\n  '
            f'<path d="M44 26L52 34L44 42" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
        ),
        "question": w(
            f'<circle cx="32" cy="32" r="21" stroke="{C}" stroke-width="4"/>\n  '
            f'<path d="M25 25C25 20.5 28.2 18 32.2 18C36.4 18 39 20.5 39 24.2C39 28 35.5 29.5 32 32V36" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
            f'<circle cx="32" cy="44" r="2.6" fill="{C}"/>'
        ),
    }
    return icons


def _tester_circle(inner: str) -> str:
    return wrap_svg(f'<circle cx="32" cy="32" r="22" stroke="{C}" stroke-width="4"/>\n  {inner}')


def _tester_pill(inner: str) -> str:
    return wrap_svg(f'<rect x="8" y="18" width="48" height="28" rx="14" stroke="{C}" stroke-width="4"/>\n  {inner}')


def _tester_dpad(arrow_path: str) -> str:
    return wrap_svg(
        f'<path d="M24 10H40V24H54V40H40V54H24V40H10V24H24V10Z" stroke="{C}" stroke-width="3.5" stroke-linejoin="round"/>\n  {arrow_path}'
    )


def _tester_stick(letter: str, arrow_path: str) -> str:
    l_path = (
        f'<path d="M28 26V38H37" stroke="{C}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'
        if letter == "L"
        else f'<path d="M27 38V26H34C36.5 26 38 27.5 38 29.8C38 31.8 36.5 33 34 33H27M33 33L38 38" stroke="{C}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    return wrap_svg(
        f'<circle cx="32" cy="32" r="15" stroke="{C}" stroke-width="3.8"/>\n  {l_path}\n  {arrow_path}'
    )


def build_muxtester_glyphs() -> dict[str, str]:
    """Dedicated crisp vector glyphs for all 29 Input Tester (muxtester) items."""
    out: dict[str, str] = {}
    out["muxtester/btn_a.svg"] = _tester_circle(
        f'<path d="M24 41L32 22L40 41M27 35H37" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    out["muxtester/btn_b.svg"] = _tester_circle(
        f'<path d="M25 22V42H34C37.5 42 39.5 40 39.5 37C39.5 34.4 37.8 32.5 35 32C37.2 31.3 38.6 29.6 38.6 27.1C38.6 24 36.6 22 33.4 22H25Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>'
        f'<line x1="25" y1="32" x2="34.5" y2="32" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
    )
    out["muxtester/btn_c.svg"] = _tester_circle(
        f'<path d="M39 26C37.4 23.4 35 22 32 22C27 22 23.8 26.2 23.8 32C23.8 37.8 27 42 32 42C35 42 37.4 40.6 39 38" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
    )
    out["muxtester/btn_x.svg"] = _tester_circle(
        f'<path d="M24 23L40 41M40 23L24 41" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
    )
    out["muxtester/btn_y.svg"] = _tester_circle(
        f'<path d="M24 22L32 33L40 22M32 33V42" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    out["muxtester/btn_z.svg"] = _tester_circle(
        f'<path d="M24 23H40L24 41H40" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    # Shoulder / trigger / stick click buttons
    digit_paths = {
        "1": f'<path d="M36 27L40 24V40" stroke="{C}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>',
        "2": f'<path d="M35 28C35 25.5 37 24 39.5 24C42 24 43.5 25.5 43.5 27.8C43.5 30.5 41 32 35 39H44" stroke="{C}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>',
        "3": f'<path d="M35 26.5C36 24.8 37.5 24 39.5 24C42 24 43.5 25.5 43.5 27.6C43.5 29.8 42 31.2 39 31.5C42.2 31.8 44 33.4 44 35.8C44 38.2 42 40 39.3 40C37.2 40 35.6 39.2 34.8 37.8" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>',
    }
    l_glyph = f'<path d="M20 24V40H29" stroke="{C}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>'
    r_glyph = f'<path d="M20 40V24H27.5C30 24 31.5 25.5 31.5 28C31.5 30.2 30 31.8 27.5 32H20M26.5 32L31.5 40" stroke="{C}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
    for n, dpath in digit_paths.items():
        out[f"muxtester/btn_l{n}.svg"] = _tester_pill(f"{l_glyph}\n  {dpath}")
        out[f"muxtester/btn_r{n}.svg"] = _tester_pill(f"{r_glyph}\n  {dpath}")
    out["muxtester/btn_menu.svg"] = _tester_pill(
        f'<path d="M22 27H42M22 32H42M22 37H42" stroke="{C}" stroke-width="3.8" stroke-linecap="round"/>'
    )
    out["muxtester/btn_select.svg"] = _tester_pill(
        f'<rect x="20" y="28" width="24" height="8" rx="4" fill="{C}"/>'
    )
    out["muxtester/btn_start.svg"] = _tester_pill(
        f'<polygon points="26,24 42,32 26,40" fill="{C}"/>'
    )
    # D-Pad directions
    out["muxtester/dpad_up.svg"] = _tester_dpad(f'<polygon points="32,14 38,22 26,22" fill="{C}"/>')
    out["muxtester/dpad_down.svg"] = _tester_dpad(f'<polygon points="32,50 38,42 26,42" fill="{C}"/>')
    out["muxtester/dpad_left.svg"] = _tester_dpad(f'<polygon points="14,32 22,26 22,38" fill="{C}"/>')
    out["muxtester/dpad_right.svg"] = _tester_dpad(f'<polygon points="50,32 42,26 42,38" fill="{C}"/>')
    # Analog stick directions
    for side, letter in (("ls", "L"), ("rs", "R")):
        out[f"muxtester/{side}_up.svg"] = _tester_stick(letter, f'<polygon points="32,4 39,13 25,13" fill="{C}"/>')
        out[f"muxtester/{side}_down.svg"] = _tester_stick(letter, f'<polygon points="32,60 39,51 25,51" fill="{C}"/>')
        out[f"muxtester/{side}_left.svg"] = _tester_stick(letter, f'<polygon points="4,32 13,25 13,39" fill="{C}"/>')
        out[f"muxtester/{side}_right.svg"] = _tester_stick(letter, f'<polygon points="60,32 51,25 51,39" fill="{C}"/>')
    # Volume up/down
    out["muxtester/vol_up.svg"] = wrap_svg(
        f'<path d="M10 25H19L31 15V49L19 39H10V25Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
        f'<path d="M40 32H54M47 25V39" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
    )
    out["muxtester/vol_down.svg"] = wrap_svg(
        f'<path d="M10 25H19L31 15V49L19 39H10V25Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
        f'<path d="M40 32H54" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
    )
    return out


# Exact stem -> semantic icon overrides (checked before keyword fallback rules)
EXACT_STEM_ICON: dict[str, str] = {
    # Navigation / generic
    "folder": "folder",
    "folders": "folder",
    "rom": "rom",
    "content": "rom",
    "collection": "star",
    "star": "star",
    "history": "clock",
    "clock": "clock",
    "time": "clock",
    "playtime": "clock",
    "play_time": "clock",
    "last_played": "clock",
    "chrony": "clock",
    "timezone": "globe",
    "general": "gear",
    "settings": "gear",
    "config": "gear",
    "option": "sliders",
    "custom": "sliders",
    "advanced": "sliders",
    "theme": "palette",
    "themeopt": "palette",
    "theme_down": "download",
    "colour": "colour",
    "customcolour": "colour",
    "connect": "wifi",
    "network": "wifi",
    "netadv": "wifi",
    "wifi": "wifi",
    "ssid": "wifi",
    "signal": "wifi",
    "bluetooth": "bluetooth",
    "btscan": "bluetooth",
    "ethernet": "ethernet",
    "power": "power",
    "shutdown": "power",
    "quit": "power",
    "exit": "power",
    "reboot": "reboot",
    "restart": "reboot",
    "reload": "reboot",
    "refresh": "reboot",
    "reset": "reboot",
    "restore": "backup",
    "backup": "backup",
    "save": "backup",
    "quicksave": "backup",
    "autosave": "backup",
    "sram": "backup",
    "storage": "sdcard",
    "sdcard": "sdcard",
    "primary": "sdcard",
    "secondary": "sdcard",
    "external": "usb",
    "emmc": "chip",
    "core": "chip",
    "cores": "chip",
    "cpu": "chip",
    "gpu": "chip",
    "arch": "chip",
    "kernel": "chip",
    "bios": "chip",
    "memory": "chip",
    "swap": "swap",
    "swapfile": "swap",
    "zramfile": "swap",
    "access": "access",
    "accessibility": "access",
    "interface": "interface",
    "layout": "interface",
    "explore": "gamepad",
    "control": "gamepad",
    "controller": "gamepad",
    "controlleroptions": "gamepad",
    "buttonmapping": "gamepad",
    "input": "gamepad",
    "inputremap": "gamepad",
    "inputsettings": "gamepad",
    "inputreset": "gamepad",
    "hotkeys": "keyboard",
    "hkdpad": "gamepad",
    "hkshot": "camera",
    "dpadswap": "swap",
    "sticknav": "gamepad",
    "tester": "gamepad",
    "apps": "apps",
    "app": "apps",
    "application": "apps",
    "archive": "archive",
    "package": "archive",
    "installed": "check",
    "install": "download",
    "download": "download",
    "downloaded": "check",
    "portmaster": "portmaster",
    "retroarch": "retroarch",
    "retro": "retroarch",
    "task": "task",
    "tasks": "task",
    "diagnostic": "diagnostic",
    "activity": "chart",
    "detail": "info",
    "info": "info",
    "third": "info",
    "credit": "heart",
    "news": "news",
    "space": "sdcard",
    "screenshot": "camera",
    "savescreenshot": "camera",
    "clear": "trash",
    "junk": "broom",
    "purge_all": "trash",
    "forget": "trash",
    "remconfig": "trash",
    "delete": "trash",
    "search": "search",
    "lookup": "search",
    "filter": "filter",
    "colfilter": "filter",
    "sort": "sort",
    "sortorder": "sort",
    "order": "sort",
    "tag": "tag",
    "tagorder": "tag",
    "bookmark": "bookmark",
    "launch": "play",
    "start": "play",
    "resume": "play",
    "play": "play",
    "pause": "pause",
    "fastforward": "fastforward",
    "ffglyph": "fastforward",
    "ffspeed": "fastforward",
    "slowmotion": "slowmo",
    "slowmoglyph": "slowmo",
    "slowmospeed": "slowmo",
    "eject": "eject",
    "disc": "disc",
    "cd": "disc",
    "music": "music",
    "musicvolume": "music",
    "chime": "music",
    "soundfont": "music",
    "video": "video",
    "videopreview": "video",
    "videowallpaper": "video",
    "videosettings": "video",
    "audio": "speaker",
    "sound": "speaker",
    "soundvolume": "speaker",
    "soundsettings": "speaker",
    "volume": "speaker",
    "audiosink": "speaker",
    "idle_mute": "mute",
    "brightness": "sun",
    "bright": "sun",
    "light": "sun",
    "sunrisetemp": "sun",
    "sunrisetime": "sun",
    "sunsettemp": "moon",
    "sunsettime": "moon",
    "idle_sleep": "moon",
    "sleep_mode": "moon",
    "moonlight": "moon",
    "hdmi": "hdmi",
    "display": "monitor",
    "displaytemp": "thermometer",
    "temp": "thermometer",
    "thermal": "thermometer",
    "fan": "fan",
    "governor": "speedometer",
    "gov_default": "speedometer",
    "gov_idle": "speedometer",
    "gpugovernor": "speedometer",
    "speed": "speedometer",
    "speedrange": "speedometer",
    "gpuspeed": "speedometer",
    "gpuspeedrange": "speedometer",
    "performance": "speedometer",
    "turbo": "bolt",
    "extreme": "flame",
    "overclock": "flame",
    "gpuoverclock": "flame",
    "overdrive": "bolt",
    "maxgpu": "bolt",
    "powersave": "battery",
    "efficient": "battery",
    "conservative": "battery",
    "balanced": "sliders",
    "ondemand": "speedometer",
    "schedutil": "speedometer",
    "interactive": "speedometer",
    "responsive": "bolt",
    "userspace": "user",
    "automatic": "sparkles",
    "battery": "battery",
    "capacity": "battery",
    "voltage": "bolt",
    "charger": "bolt",
    "health": "heart",
    "lock": "lock",
    "passcode": "lock",
    "password": "key",
    "authentication": "key",
    "safety": "shield",
    "security": "shield",
    "trustmodify": "shield",
    "trustpower": "shield",
    "trustremove": "shield",
    "hidden": "eye",
    "visible": "eye",
    "terminal": "terminal",
    "sshd": "terminal",
    "ttyd": "terminal",
    "sftp": "server",
    "service": "server",
    "web_port": "globe",
    "webcode": "code",
    "mdns": "globe",
    "dns": "globe",
    "ip": "globe",
    "gateway": "globe",
    "hostname": "server",
    "net_proxy": "globe",
    "link": "link",
    "sync_all": "sync",
    "migrate_all": "sync",
    "merge": "sync",
    "syncthing": "sync",
    "manual": "book",
    "reader": "book",
    "contents": "list",
    "page": "document",
    "font": "font",
    "fontname": "font",
    "fontsize": "font",
    "fonthinting": "font",
    "textsize": "font",
    "textscale": "font",
    "legiblefont": "font",
    "boldfocus": "font",
    "language": "language",
    "translated": "language",
    "picklesachievement": "trophy",
    "singlefolder": "folder",
    "connectivity": "wifi",
    "contentfeatures": "gamepad",
    "cookbook": "book",
    "corecount": "chip",
    "interfacefeatures": "interface",
    "servicefeatures": "server",
    "visualfeatures": "palette",
    "hwscaler": "crop",
    "trophy": "trophy",
    "leaderboard": "trophy",
    "achievementhash": "trophy",
    "cheat": "sparkles",
    "shader": "sparkles",
    "overlay": "layers",
    "stageoverlay": "layers",
    "overlayimage": "layers",
    "overlayopacity": "layers",
    "overlaypattern": "layers",
    "overlaytransparency": "layers",
    "border": "layers",
    "boxart": "image",
    "splash": "image",
    "logo": "image",
    "paintings": "image",
    "scrappy": "image",
    "artie": "palette",
    "observer": "diagnostic",
    "dingux": "folder",
    "scummvm": "gamepad",
    "ppsspp": "gamepad",
    "flip": "clock",
    "rgb": "led",
    "rgbcontroller": "led",
    "led": "led",
    "rumble": "rumble",
    "rumble_strength": "rumble",
    "hook": "hook",
    "onlinecores": "download",
    "pmf": "shield",
    "optimised": "bolt",
    "unknown": "question",
    "true": "check",
    "false": "cross",
    "enabled": "check",
    "enable": "check",
    "valid": "check",
    "loaded": "check",
    "missing": "warning",
    "cursed": "skull",
    "abandoned": "trash",
    "completed": "check",
    "complected": "check",
    "inprogress": "clock",
    "backlog": "list",
    "replay": "reboot",
    "patched": "wrench",
    "romhack": "code",
    "homebrew": "sparkles",
    "experimental": "warning",
    "alternate": "swap",
    "none": "cross",
    "default": "gear",
    "system": "chip",
    "device": "monitor",
    "user": "user",
    "username": "user",
    "profile": "user",
    "visitors": "user",
    "home": "home",
    "landing": "home",
    "grid": "grid",
    "gridmodecontent": "grid",
    "shuffle": "shuffle",
    "randomtheme": "shuffle",
    "crop": "crop",
    "trim": "crop",
    "zoom": "zoom",
    "rotate": "rotate",
    "mirror": "swap",
    "mirrored": "swap",
    "contrast": "colour",
    "highcontrast": "colour",
    "gamma": "sun",
    "hue": "palette",
    "saturation": "palette",
    "sharpness": "sparkles",
    "notifytime": "bell",
    "tracknotice": "bell",
    "message": "bell",
    "calendar": "calendar",
    "date": "calendar",
    "day": "calendar",
    "month": "calendar",
    "year": "calendar",
    "hour": "clock",
    "minute": "clock",
    "schedule": "calendar",
    "timer": "clock",
    "hash": "hash",
    "serial": "hash",
    "mac": "hash",
    "port": "ethernet",
    "version": "info",
    "build": "wrench",
    "manifest": "document",
    "extension": "document",
    "init": "terminal",
    "userinit": "terminal",
    "systemscripts": "code",
    "debuglog": "terminal",
    "verbose": "terminal",
    "perfcounters": "chart",
    "fps": "speedometer",
    "fpscounter": "speedometer",
    "fpslimit": "speedometer",
    "state": "backup",
    "quickload": "upload",
    "timeline": "clock",
    "target": "sdcard",
    "catalogue": "folder",
    "name": "document",
    "override": "sliders",
    "pickles": "gamepad",
    "wasabi": "video",
    "chutney": "book",
    "lab": "wrench",
    "track": "chart",
    "modern": "sparkles",
    "oem": "chip",
    "child": "user",
    "spare": "sliders",
    "spare_extra": "sliders",
    "spare_final": "sliders",
    "spare_more": "sliders",
    "spare_last": "sliders",
}


def resolve_icon_key(module: str, stem: str) -> str:
    """Choose the clearest NeoRetro semantic outline icon for any (module, stem) slot."""
    if stem in EXACT_STEM_ICON:
        return EXACT_STEM_ICON[stem]

    # Prefix / substring semantic rules for compound Andromeda names
    s = stem.lower()
    if any(k in s for k in ("battery", "charge", "capacity", "power", "volt")):
        return "battery"
    if any(k in s for k in ("bright", "sun", "gamma", "light")):
        return "sun"
    if any(k in s for k in ("vol", "audio", "sound", "mute", "sample", "rate")):
        return "mute" if "mute" in s or "suspend" in s else "speaker"
    if any(k in s for k in ("wifi", "net", "ssid", "dns", "proxy", "traffic", "online")):
        return "wifi"
    if "bt" in s or "blue" in s:
        return "bluetooth" if ("bt" in s or "tooth" in s) else "palette"
    if any(k in s for k in ("colour", "color", "red", "green", "gradient", "hue", "sat", "scheme")):
        return "palette"
    if any(k in s for k in ("lock", "pass", "auth", "key", "secret")):
        return "lock"
    if any(k in s for k in ("shield", "trust", "integrity", "safety", "provenance")):
        return "shield"
    if any(k in s for k in ("time", "clock", "hour", "min", "boot", "uptime", "delay", "wait", "repeat", "last", "first", "day", "longest", "average", "total")):
        return "clock"
    if any(k in s for k in ("crop", "viewport", "aspect", "scale", "scaling", "width", "height", "size", "margin", "padding", "align", "fit", "pos", "anchor", "resolution")):
        return "crop"
    if any(k in s for k in ("stick", "dpad", "btn", "port", "pad", "macro", "control", "deck", "remap")):
        return "gamepad"
    if any(k in s for k in ("collect", "fav", "star")):
        return "star"
    if any(k in s for k in ("hist", "recent")):
        return "clock"
    if any(k in s for k in ("folder", "dir", "cat", "root", "drive")):
        return "folder"
    if any(k in s for k in ("core", "cpu", "gpu", "chip", "ram", "cache", "buffer", "disk", "part", "fs", "file", "card")):
        return "chip"
    if any(k in s for k in ("usb", "mount", "eject")):
        return "usb"
    if any(k in s for k in ("save", "state", "backup", "restore")):
        return "backup"
    if any(k in s for k in ("load", "down", "fetch", "install")):
        return "download"
    if any(k in s for k in ("sync", "swap", "switch", "toggle", "flip", "turn", "auto")):
        return "sync"
    if any(k in s for k in ("boxart", "image", "shot", "wall", "screen", "disp", "render", "shadow", "fade", "anim", "trans", "peek", "alpha", "opac", "overlay", "shader", "filter")):
        return "layers"
    if any(k in s for k in ("font", "text", "label", "title", "name", "scroll", "dash", "spacing")):
        return "font"
    if any(k in s for k in ("menu", "header", "footer", "panel", "list", "glyph", "count", "group", "section", "page")):
        return "interface"
    if any(k in s for k in ("play", "launch", "run", "start", "resume")):
        return "play"
    if any(k in s for k in ("clear", "clean", "purge", "remove", "del", "trash")):
        return "trash"
    if any(k in s for k in ("temp", "therm", "heat")):
        return "thermometer"
    if any(k in s for k in ("fps", "speed", "accel", "turbo", "over", "tune", "perf", "stat", "io", "dirty")):
        return "speedometer"
    if any(k in s for k in ("hash", "id", "mac", "serial")):
        return "hash"
    if any(k in s for k in ("user", "profile", "account", "friend")):
        return "user"
    if any(k in s for k in ("search", "find", "lookup")):
        return "search"
    if any(k in s for k in ("book", "read", "man", "doc")):
        return "book"
    if any(k in s for k in ("rgb", "zone", "led")):
        return "led"
    if any(k in s for k in ("rumble", "vib")):
        return "rumble"
    if any(k in s for k in ("video", "movie", "film", "seek")):
        return "video"
    if any(k in s for k in ("music", "track", "song")):
        return "music"
    if any(k in s for k in ("web", "http", "host", "ip", "url")):
        return "globe"
    if any(k in s for k in ("log", "debug", "term", "cmd")):
        return "terminal"
    if any(k in s for k in ("info", "help", "about", "detail", "status", "mode", "type", "quality", "model", "manuf")):
        return "info"

    # Module-level sensible fallbacks
    mod_defaults = {
        "muxactivity": "chart",
        "muxadjust": "sliders",
        "muxapp": "apps",
        "muxappcon": "gamepad",
        "muxbackup": "backup",
        "muxcolour": "palette",
        "muxconnect": "wifi",
        "muxcustom": "interface",
        "muxdanger": "warning",
        "muxdetail": "info",
        "muxdevice": "chip",
        "muxdistemp": "sun",
        "muxgov": "speedometer",
        "muxhdmi": "hdmi",
        "muxinfo": "info",
        "muxkiosk": "lock",
        "muxlink": "link",
        "muxmedia": "video",
        "muxmenuadjust": "interface",
        "muxnetadv": "wifi",
        "muxnetprofile": "wifi",
        "muxnetproxy": "globe",
        "muxnetwork": "wifi",
        "muxoption": "sliders",
        "muxorder": "sort",
        "muxoverlay": "layers",
        "muxpasscfg": "lock",
        "muxpicker": "folder",
        "muxpower": "power",
        "muxprofile": "user",
        "muxreader": "book",
        "muxretro": "retroarch",
        "muxrgb": "led",
        "muxrgbzone": "led",
        "muxrtc": "clock",
        "muxsaver": "sparkles",
        "muxsearch": "search",
        "muxsort": "sort",
        "muxspace": "sdcard",
        "muxstorage": "sdcard",
        "muxtag": "tag",
        "muxtask": "task",
        "muxterm": "terminal",
        "muxtheme": "palette",
        "muxthemefilter": "filter",
        "muxtweakadv": "sliders",
        "muxtweakgen": "gear",
        "muxwebserv": "server",
    }
    return mod_defaults.get(module, "gear")


def load_manifest_paths() -> list[str]:
    """Return sorted official MustardOS glyph paths (normalized to .svg) plus Andromeda extra slots."""
    paths: set[str] = set(EXTRA_GLYPHS)
    if MANIFEST_PATH.is_file():
        for raw in MANIFEST_PATH.read_text(encoding="utf-8").splitlines():
            p = raw.strip()
            if p.endswith(".svg"):
                paths.add(p)
            elif p.endswith(".png"):
                paths.add(p[:-4] + ".svg")
    return sorted(paths)


def build_all_glyphs(glyph_root: Path) -> int:
    """Write complete NeoRetro monochrome SVG glyph set into `glyph_root`. Returns file count."""
    icons = build_semantic_icons()
    files: dict[str, str] = {}

    # 1. Footer button glyphs (A flush-left; B/C/X/Y/Z/Menu/L1/R1/Start shifted +36u for crisp Gestalt separation)
    files["footer/a.svg"] = footer_button_svg(
        f'<path d="M14.3 40.8L21.5 22.2L28.7 40.8M16.9 35H26.1" stroke="{C}" stroke-width="3.9" stroke-linecap="round" stroke-linejoin="round"/>',
        lead_in=0,
    )
    files["footer/b.svg"] = footer_button_svg(
        f'<path d="M51.3 22.2V41.8H59.5C62.8 41.8 64.8 39.8 64.8 36.7C64.8 34.2 63.1 32.4 60.3 32C62.5 31.4 63.9 29.7 63.9 27.2C63.9 24.2 61.9 22.2 58.9 22.2H51.3Z" stroke="{C}" stroke-width="3.9" stroke-linejoin="round"/>'
        f'<line x1="51.3" y1="32" x2="59.9" y2="32" stroke="{C}" stroke-width="3.9" stroke-linecap="round"/>',
        lead_in=36,
    )
    files["footer/x.svg"] = footer_button_svg(
        f'<path d="M50.3 23.2L64.7 40.8M64.7 23.2L50.3 40.8" stroke="{C}" stroke-width="3.9" stroke-linecap="round"/>',
        lead_in=36,
    )
    files["footer/y.svg"] = footer_button_svg(
        f'<path d="M49.7 22.2L57.5 33L65.3 22.2M57.5 33V41.8" stroke="{C}" stroke-width="3.9" stroke-linecap="round" stroke-linejoin="round"/>',
        lead_in=36,
    )
    files["footer/c.svg"] = footer_button_svg(
        f'<path d="M64.1 25.9C62.6 23.5 60.3 22.2 57.5 22.2C52.7 22.2 49.6 26.3 49.6 32C49.6 37.7 52.7 41.8 57.5 41.8C60.3 41.8 62.6 40.5 64.1 38.1" stroke="{C}" stroke-width="3.9" stroke-linecap="round"/>',
        lead_in=36,
    )
    files["footer/z.svg"] = footer_button_svg(
        f'<path d="M50.3 23.2H64.7L50.3 40.8H64.7" stroke="{C}" stroke-width="3.9" stroke-linecap="round" stroke-linejoin="round"/>',
        lead_in=36,
    )
    files["footer/menu.svg"] = footer_pill_svg(
        f'<path d="M52 27H72M52 32H72M52 37H72" stroke="{C}" stroke-width="3.8" stroke-linecap="round"/>',
        lead_in=36,
    )
    files["footer/l1.svg"] = footer_pill_svg(
        f'<path d="M51 25V39H59M66 27.5L69.5 25V39" stroke="{C}" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>',
        lead_in=36,
    )
    files["footer/r1.svg"] = footer_pill_svg(
        f'<path d="M50 39V25H56C58.2 25 59.5 26.3 59.5 28.4C59.5 30.3 58.2 31.6 56 31.8H50M55.5 32L59.5 39M66 27.5L69.5 25V39" stroke="{C}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>',
        lead_in=36,
    )
    files["footer/start.svg"] = footer_pill_svg(
        f'<polygon points="56,25 70,32 56,39" fill="{C}"/>',
        lead_in=36,
    )
    files["footer/lr.svg"] = footer_pill_svg(
        f'<path d="M20 25.5L13.5 32L20 38.5M32 25.5L38.5 32L32 38.5" stroke="{C}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>',
        lead_in=0,
    )
    files["footer/ud.svg"] = footer_pill_svg(
        f'<path d="M19 29L26 23L33 29M19 35L26 41L33 35" stroke="{C}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>',
        lead_in=0,
    )

    # 2. Header status glyphs ([BT]--[Wi-Fi]   [XX%]-[BAT] clear visual grouping)
    files["header/network_active.svg"] = wrap_svg(
        f'<path d="M3 26C14 16 32 16 43 26" stroke="{C}" stroke-width="4.2" stroke-linecap="round"/>\n  '
        f'<path d="M10 34.5C17 28 29 28 36 34.5" stroke="{C}" stroke-width="4.2" stroke-linecap="round"/>\n  '
        f'<path d="M16.5 42C20 38.8 26 38.8 29.5 42" stroke="{C}" stroke-width="4.2" stroke-linecap="round"/>\n  '
        f'<circle cx="23" cy="48.5" r="3.2" fill="{C}"/>'
    )
    files["header/network_normal.svg"] = wrap_svg(
        f'<path d="M3 26C14 16 32 16 43 26" stroke="{C}" stroke-width="4.2" stroke-linecap="round" opacity="0.45"/>\n  '
        f'<path d="M10 34.5C17 28 29 28 36 34.5" stroke="{C}" stroke-width="4.2" stroke-linecap="round" opacity="0.45"/>\n  '
        f'<circle cx="23" cy="48.5" r="3.2" fill="{C}" opacity="0.55"/>\n  '
        f'<line x1="7" y1="18" x2="39" y2="48" stroke="{C}" stroke-width="4.2" stroke-linecap="round"/>'
    )
    files["header/bluetooth_active.svg"] = wrap_svg(
        f'<path d="M26 20L48 42L36 54V10L48 22L26 44" stroke="{C}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    files["header/bluetooth_normal.svg"] = wrap_svg(
        f'<path d="M26 20L48 42L36 54V10L48 22L26 44" stroke="{C}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.45"/>'
    )
    for lvl in range(0, 101, 10):
        files[f"header/capacity_{lvl}.svg"] = battery_svg(lvl, charging=False)
        files[f"header/capacity_charging_{lvl}.svg"] = battery_svg(lvl, charging=True)

    # 3. OSD Volume & Brightness bar glyphs
    for b in range(4):
        rays = ""
        if b >= 1:
            rays += f'<path d="M32 8V14M32 50V56M8 32H14M50 32H56" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        if b >= 2:
            rays += f'<path d="M15 15L19.5 19.5M44.5 44.5L49 49M49 15L44.5 19.5M19.5 44.5L15 49" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        fill_c = C if b >= 3 else "none"
        files[f"bar/bright_{b}.svg"] = wrap_svg(
            f'<circle cx="32" cy="32" r="11" stroke="{C}" stroke-width="4" fill="{fill_c}"/>\n  {rays}'
        )
    for v in range(4):
        spk = f'<path d="M10 25H20L33 14V50L20 39H10V25Z" stroke="{C}" stroke-width="4" stroke-linejoin="round" fill="{C}"/>'
        waves = ""
        if v == 0:
            waves = f'<path d="M42 24L54 40M54 24L42 40" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>'
        else:
            if v >= 1:
                waves += f'<path d="M41 25C44.5 28.5 44.5 35.5 41 39" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
            if v >= 2:
                waves += f'<path d="M47 19C53 25 53 39 47 45" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
            if v >= 3:
                waves += f'<path d="M53 14C60.5 22 60.5 42 53 50" stroke="{C}" stroke-width="4" stroke-linecap="round"/>'
        files[f"bar/volume_{v}.svg"] = wrap_svg(f"{spk}\n  {waves}")

    # 4. Section chevrons & dedicated Input Tester (muxtester) glyphs
    files["section/left.svg"] = wrap_svg(
        f'<path d="M40 14L22 32L40 50" stroke="{C}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    files["section/right.svg"] = wrap_svg(
        f'<path d="M24 14L42 32L24 50" stroke="{C}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    files.update(build_muxtester_glyphs())

    # 5. Core bespoke screens (preserve exact NeoRetro v1.0 optical choices)
    files["muxconfig/custom.svg"] = icons["custom_display"]
    files["muxlaunch/config.svg"] = icons["gear"]
    files["muxlaunch/shutdown.svg"] = icons["power"]

    # 6. Populate 100% of official MustardOS manifest + Andromeda extra slots
    for rel in load_manifest_paths():
        if rel in files:
            continue
        module, fname = rel.split("/", 1)
        stem = fname[:-4]
        icon_key = resolve_icon_key(module, stem)
        files[rel] = icons[icon_key]

    for rel, content in files.items():
        p = glyph_root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    return len(files)


_PNG_CACHE: dict[tuple[str, int], bytes] = {}


def _rasterize_glyph_png(rsvg_bin: str, svg_text: str, target_h: int) -> bytes:
    """Rasterize one SVG to an optimized RGBA PNG at `target_h`, memoized by (svg_text, target_h)."""
    key = (svg_text, target_h)
    hit = _PNG_CACHE.get(key)
    if hit is not None:
        return hit
    proc = subprocess.run(  # nosec B603
        [rsvg_bin, "-h", str(target_h)],
        input=svg_text.encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    img = Image.open(io.BytesIO(proc.stdout)).convert("RGBA")
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    data = buf.getvalue()
    _PNG_CACHE[key] = data
    return data


def build_png_glyph_fallbacks(
    theme_dir: Path,
    resolutions: tuple[str, ...] = ("640x480", "720x480", "720x720", "1024x768", "1280x720"),
) -> int:
    """Build muOS 2601.x Jacaranda 1:1 PNG glyph fallback trees; returns the number of PNGs written.

    muOS 2601.x loads ONLY `.png` glyphs at 1:1 native pixel size, while muOS 2606.0+ loops
    extensions in the outer loop (`svg` before `png`) and always resolves the root
    `glyph/<mod>/<name>.svg`. Three PNG trees mirror upstream MustardOS 2601.1 (root 1x shared
    by 640x480/720x480/720x720, plus 1024x768 and 1280x720 when requested), and every
    `muxadjust`/`muxmenuadjust` stem is aliased into `muxcustom` (PNG only, never SVG).
    """
    rsvg_bin = shutil.which("rsvg-convert")
    if not rsvg_bin:
        raise RuntimeError("rsvg-convert (librsvg) is required to build Jacaranda PNG glyph fallbacks")

    glyph_root = theme_dir / "glyph"
    trees: list[tuple[Path, dict[str, int]]] = [(glyph_root, {"footer": 24, "header": 24, "default": 26})]
    if "1024x768" in resolutions:
        trees.append((theme_dir / "1024x768" / "glyph", {"footer": 36, "header": 37, "default": 46}))
    if "1280x720" in resolutions:
        trees.append((theme_dir / "1280x720" / "glyph", {"footer": 32, "header": 36, "default": 34}))

    entries: list[tuple[Path, str]] = []
    for svg_p in sorted(glyph_root.rglob("*.svg")):
        entries.append((svg_p.relative_to(glyph_root), svg_p.read_text(encoding="utf-8")))

    jobs: list[tuple[Path, str, int]] = []
    todo: set[tuple[str, int]] = set()
    for tree, heights in trees:
        for rel, svg_text in entries:
            module = rel.parts[0] if rel.parts else ""
            target_h = heights.get(module, heights["default"])
            jobs.append((tree / rel.with_suffix(".png"), svg_text, target_h))
            key = (svg_text, target_h)
            if key not in _PNG_CACHE:
                todo.add(key)

    if todo:
        with ThreadPoolExecutor(max_workers=8) as pool:
            futures = [pool.submit(_rasterize_glyph_png, rsvg_bin, svg_text, target_h) for svg_text, target_h in todo]
            for future in futures:
                future.result()

    written = 0
    for dest, svg_text, target_h in jobs:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(_PNG_CACHE[(svg_text, target_h)])
        written += 1

    # Legacy 2601.x module rename: muxcustom existed before 2606.0 split muxadjust/muxmenuadjust.
    for tree, _heights in trees:
        custom_dir = tree / "muxcustom"
        custom_dir.mkdir(parents=True, exist_ok=True)
        for legacy_mod in ("muxadjust", "muxmenuadjust"):
            mod_dir = tree / legacy_mod
            if not mod_dir.is_dir():
                continue
            for png in sorted(mod_dir.glob("*.png")):
                alias = custom_dir / png.name
                if not alias.exists():
                    alias.write_bytes(png.read_bytes())
                    written += 1

    return written
