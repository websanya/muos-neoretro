#!/usr/bin/env python3
"""NeoRetro Monochrome SVG Glyph Generator for muOS 2606.0 Andromeda+ (PlutoSVG-safe).

Key v1.0 optical alignment fixes:
  - Header battery shifted cleanly right (x=6..61 in 64px viewBox) so right terminal
    aligns pixel-for-pixel with the outer card margin (x=W-margin) while hugging the % text.
  - Footer button SVGs use compact trimmed viewBox (48x64 for circles, 54x64 for pills)
    with minimal right padding (2.5px) so each button tightly binds to its label (~4-5px),
    while [navigation] SPACING creates crisp 22-26px separation between distinct actions
    (1:5 Gestalt proximity ratio instead of 1:1.5) and shifts (A) closer to the left rail.
"""

from __future__ import annotations

from pathlib import Path

C = "#F6F1E6"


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
        parts.append(
            f'<polygon points="32,22 21,34 29,34 26,42 38,30 30,30" fill="{C}"/>'
        )
    else:
        if level > 0:
            fw = max(4, int(34 * min(100, level) / 100))
            parts.append(f'<rect x="12" y="24" width="{fw}" height="16" rx="2.5" fill="{C}"/>')
        else:
            parts.append(f'<line x1="29" y1="24" x2="29" y2="33" stroke="{C}" stroke-width="4" stroke-linecap="round"/>')
            parts.append(f'<circle cx="29" cy="39" r="2.2" fill="{C}"/>')
    return wrap_svg("\n  ".join(parts))


def footer_button_svg(letter_paths: str, lead_in: int = 0) -> str:
    # `a.svg` uses lead_in=0 (flush-left cx=21.5 in 46x64) so with [navigation] SPACING=0
    # the first footer control aligns pixel-flush (x≈10px) with the header clock & outer card frame.
    # Subsequent buttons (b/c/x/y/z) use lead_in=36 (cx=57.5 in 82x64) creating ~22px Gestalt
    # separation from the prior action label while keeping icon<->own-label tight (~6-7px, ~3.5:1 ratio).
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


def build_all_glyphs(glyph_root: Path) -> int:
    """Write complete NeoRetro monochrome SVG glyph set into `glyph_root`. Returns file count."""
    files: dict[str, str] = {}

    # 1. Footer button glyphs (A flush-left; B/C/X/Y/Z/Menu/LR/UD shifted +36u for crisp Gestalt separation)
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
    files["footer/lr.svg"] = footer_pill_svg(
        f'<path d="M56 25.5L49.5 32L56 38.5M68 25.5L74.5 32L68 38.5" stroke="{C}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>',
        lead_in=36,
    )
    files["footer/ud.svg"] = footer_pill_svg(
        f'<path d="M55 29L62 23L69 29M55 35L62 41L69 35" stroke="{C}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>',
        lead_in=36,
    )

    # 2. Header status glyphs ([BT]--[Wi-Fi]   [XX%]-[BAT] clear visual grouping)
    wifi_centered_svg = wrap_svg(
        f'<path d="M10 25C22 14 42 14 54 25" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>\n  '
        f'<path d="M18 34C26 27 38 27 46 34" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>\n  '
        f'<path d="M25 42C29 38.5 35 38.5 39 42" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>\n  '
        f'<circle cx="32" cy="50" r="3.5" fill="{C}"/>'
    )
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

    # 4. Content browsing glyphs
    folder_svg = wrap_svg(
        f'<path d="M8 20C8 16.7 10.7 14 14 14H26L31 20H50C53.3 20 56 22.7 56 26V46C56 49.3 53.3 52 50 52H14C10.7 52 8 49.3 8 46V20Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
        f'<line x1="8" y1="28" x2="56" y2="28" stroke="{C}" stroke-width="3.5"/>'
    )
    rom_svg = wrap_svg(
        f'<rect x="14" y="10" width="36" height="44" rx="5" stroke="{C}" stroke-width="4"/>\n  '
        f'<rect x="21" y="17" width="22" height="16" rx="2" stroke="{C}" stroke-width="3.5"/>\n  '
        f'<path d="M22 41H42M26 47H38" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>'
    )
    star_svg = wrap_svg(
        f'<polygon points="32,10 38.5,24 54,26 42.5,36.8 45.5,52 32,44.5 18.5,52 21.5,36.8 10,26 25.5,24" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>'
    )
    clock_svg = wrap_svg(
        f'<circle cx="32" cy="32" r="22" stroke="{C}" stroke-width="4"/>\n  '
        f'<path d="M32 20V33L41 38" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
    )

    files["muxplore/folder.svg"] = folder_svg
    files["muxplore/rom.svg"] = rom_svg
    files["muxplore/collection.svg"] = star_svg
    files["muxplore/history.svg"] = clock_svg
    files["muxcollect/folder.svg"] = folder_svg
    files["muxcollect/collection.svg"] = star_svg
    files["muxhistory/collection.svg"] = star_svg
    files["muxhistory/history.svg"] = clock_svg

    # 5. Configuration section glyphs
    files["muxconfig/general.svg"] = wrap_svg(
        f'<circle cx="32" cy="32" r="9" stroke="{C}" stroke-width="4"/>\n  '
        f'<path d="M32 10V16M32 48V54M10 32H16M48 32H54M16.5 16.5L21 21M43 43L47.5 47.5M47.5 16.5L43 21M21 43L16.5 47.5" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>'
    )
    files["muxconfig/custom.svg"] = wrap_svg(
        f'<rect x="10" y="12" width="44" height="30" rx="5" stroke="{C}" stroke-width="4"/>\n  '
        f'<path d="M22 52H42M32 42V52" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
        f'<circle cx="24" cy="27" r="4" fill="{C}"/>\n  <circle cx="40" cy="27" r="4" fill="{C}"/>'
    )
    files["muxconfig/theme.svg"] = wrap_svg(
        f'<circle cx="32" cy="32" r="22" stroke="{C}" stroke-width="4"/>\n  '
        f'<circle cx="24" cy="24" r="3.5" fill="{C}"/><circle cx="38" cy="22" r="3.5" fill="{C}"/>\n  '
        f'<circle cx="43" cy="34" r="3.5" fill="{C}"/><circle cx="23" cy="37" r="3.5" fill="{C}"/>'
    )
    files["muxconfig/connect.svg"] = wifi_centered_svg
    files["muxconfig/power.svg"] = wrap_svg(
        f'<path d="M32 12V30" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>\n  '
        f'<path d="M20 19C14.5 23 12 29.5 13.5 36.5C15.5 45.5 23 51 32 51C41 51 48.5 45.5 50.5 36.5C52 29.5 49.5 23 44 19" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>'
    )
    files["muxconfig/storage.svg"] = wrap_svg(
        f'<path d="M16 10H38L48 20V54H16V10Z" stroke="{C}" stroke-width="4" stroke-linejoin="round"/>\n  '
        f'<path d="M24 18V26M30 18V26M36 18V26" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>\n  '
        f'<rect x="23" y="36" width="18" height="10" rx="2" stroke="{C}" stroke-width="3"/>'
    )
    files["muxconfig/backup.svg"] = wrap_svg(
        f'<rect x="12" y="12" width="40" height="40" rx="6" stroke="{C}" stroke-width="4"/>\n  '
        f'<path d="M22 12V26H42V12" stroke="{C}" stroke-width="3.5"/>\n  '
        f'<rect x="22" y="34" width="20" height="18" rx="2" stroke="{C}" stroke-width="3.5"/>'
    )
    files["muxconfig/colour.svg"] = wrap_svg(
        f'<circle cx="32" cy="32" r="20" stroke="{C}" stroke-width="4"/>\n  '
        f'<path d="M32 12A20 20 0 0 1 32 52Z" fill="{C}"/>'
    )
    files["muxconfig/core.svg"] = wrap_svg(
        f'<rect x="18" y="18" width="28" height="28" rx="4" stroke="{C}" stroke-width="4"/>\n  '
        f'<path d="M24 10V18M32 10V18M40 10V18M24 46V54M32 46V54M40 46V54M10 24H18M10 32H18M10 40H18M46 24H54M46 32H54M46 40H54" stroke="{C}" stroke-width="3.5" stroke-linecap="round"/>'
    )
    files["muxconfig/access.svg"] = wrap_svg(
        f'<circle cx="32" cy="16" r="5" fill="{C}"/>\n  '
        f'<path d="M14 26H50M32 26V40M32 40L22 54M32 40L42 54" stroke="{C}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    files["muxconfig/interface.svg"] = wrap_svg(
        f'<rect x="10" y="14" width="44" height="36" rx="5" stroke="{C}" stroke-width="4"/>\n  '
        f'<line x1="10" y1="24" x2="54" y2="24" stroke="{C}" stroke-width="3.5"/>\n  '
        f'<line x1="28" y1="24" x2="28" y2="50" stroke="{C}" stroke-width="3.5"/>'
    )

    # 6. Fallback muxlaunch SVGs
    files["muxlaunch/explore.svg"] = wrap_svg(
        f'<rect x="8" y="18" width="48" height="28" rx="14" stroke="{C}" stroke-width="4"/>\n  '
        f'<path d="M22 26V38M16 32H28" stroke="{C}" stroke-width="4" stroke-linecap="round"/>\n  '
        f'<circle cx="42" cy="29" r="3" fill="{C}"/><circle cx="48" cy="35" r="3" fill="{C}"/>'
    )
    files["muxlaunch/collection.svg"] = star_svg
    files["muxlaunch/history.svg"] = clock_svg
    files["muxlaunch/apps.svg"] = wrap_svg(
        f'<rect x="12" y="12" width="16" height="16" rx="4" stroke="{C}" stroke-width="4"/>\n  '
        f'<rect x="36" y="12" width="16" height="16" rx="4" stroke="{C}" stroke-width="4"/>\n  '
        f'<rect x="12" y="36" width="16" height="16" rx="4" stroke="{C}" stroke-width="4"/>\n  '
        f'<rect x="36" y="36" width="16" height="16" rx="4" stroke="{C}" stroke-width="4"/>'
    )
    files["muxlaunch/info.svg"] = wrap_svg(
        f'<circle cx="32" cy="32" r="22" stroke="{C}" stroke-width="4"/>\n  '
        f'<circle cx="32" cy="21" r="3" fill="{C}"/>\n  '
        f'<line x1="32" y1="29" x2="32" y2="44" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>'
    )
    files["muxlaunch/config.svg"] = files["muxconfig/general.svg"]
    files["muxlaunch/reboot.svg"] = wrap_svg(
        f'<path d="M48 24A18 18 0 1 0 50 35" stroke="{C}" stroke-width="4.5" stroke-linecap="round"/>\n  '
        f'<polygon points="52,14 52,28 38,26" fill="{C}"/>'
    )
    files["muxlaunch/shutdown.svg"] = files["muxconfig/power.svg"]

    for rel, content in files.items():
        p = glyph_root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    return len(files)
