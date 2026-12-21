#!/usr/bin/env python3
"""Render flagship 1280x640 GitHub Social Preview & README Showcase Gallery for NeoRetro v1.0.

Uses REAL rendered screenshots from build/themes + clean studio handheld framing:
  - Left hero:  NeoRetro Dark (640x480 4:3 Main Menu) inside a sleek matte-charcoal bezel
  - Right hero: NeoRetro Light (720x480 3:2 Explore) inside a sleek brushed-silver RG SP bezel
  - Center/Top: Crisp NeoRetro typography + 5-resolution badges (4:3 · 3:2 · 1:1 · 16:9)
"""

from __future__ import annotations

import argparse
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
FONTS_DIR = REPO_ROOT / "fonts"
FONT_SANS_BOLD = FONTS_DIR / "IBMPlexSans-Bold.ttf"
FONT_SANS_SEMI = FONTS_DIR / "IBMPlexSans-SemiBold.ttf"
FONT_MONO_BOLD = FONTS_DIR / "JetBrainsMono-Bold.ttf"


def load_font(p: Path, sz: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(p), size=sz)


def make_framed_screen(
    screen_im: Image.Image,
    target_h: int,
    chassis_fill: tuple[int, int, int, int],
    chassis_border: tuple[int, int, int, int],
    bezel_col: tuple[int, int, int, int],
    label: str,
    label_fg: tuple[int, int, int, int],
    pad_x: int = 24,
    pad_top: int = 16,
    pad_bot: int = 30,
) -> Image.Image:
    sc = target_h / screen_im.height
    sw = round(screen_im.width * sc)
    sh = target_h
    scr = screen_im.convert("RGBA").resize((sw, sh), Image.Resampling.LANCZOS)

    fw = sw + pad_x * 2
    fh = sh + pad_top + pad_bot
    margin = 28
    out = Image.new("RGBA", (fw + margin * 2, fh + margin * 2), (0, 0, 0, 0))

    # Soft studio drop shadow
    sh_l = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh_l, "RGBA").rounded_rectangle(
        [margin + 4, margin + 12, margin + fw + 4, margin + fh + 12],
        radius=26,
        fill=(8, 6, 16, 115),
    )
    out.alpha_composite(sh_l.filter(ImageFilter.GaussianBlur(12)))

    # Handheld shell body
    body = Image.new("RGBA", out.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(body, "RGBA")
    bd.rounded_rectangle([margin, margin, margin + fw, margin + fh], radius=24, fill=chassis_fill, outline=chassis_border, width=3)
    bd.rounded_rectangle([margin + 4, margin + 4, margin + fw - 4, margin + fh - 4], radius=21, outline=(255, 255, 255, 40), width=1)
    # Recessed black glass screen bezel
    bx0, by0 = margin + pad_x - 6, margin + pad_top - 6
    bx1, by1 = margin + pad_x + sw + 6, margin + pad_top + sh + 6
    bd.rounded_rectangle([bx0, by0, bx1, by1], radius=10, fill=bezel_col)
    out.alpha_composite(body)

    # Rounded screen inset
    smask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(smask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=6, fill=255)
    scr.putalpha(smask)
    out.alpha_composite(scr, (margin + pad_x, margin + pad_top))

    # Subtle engraved hardware badge centered inside the visible chin below glass bezel
    d = ImageDraw.Draw(out, "RGBA")
    chin_cy = margin + pad_top + sh + 6 + (pad_bot - 6) // 2
    d.text((margin + fw // 2, chin_cy), label, font=load_font(FONT_MONO_BOLD, 13), fill=label_fg, anchor="mm")
    return out


SOCIAL_COPY = {
    "en": {
        "subtitle": "Dark & Light Themes + Companion",
        "version": "v1.3.0  •  muOS 2606.0 Andromeda+",
        "features": "Explore Carousel  •  RetroArch Sync  •  5 Res",
        "url": "websanya.github.io/muos-neoretro",
        "left_live": "NEORETRO DARK  •  CAROUSEL (RG 40XX H)",
        "left_qa": "NEORETRO DARK  •  4:3 (640×480)",
        "right_live": "NEORETRO LIGHT  •  320×40 BAR (RG 40XX H)",
        "right_qa": "NEORETRO LIGHT  •  3:2 RG SP (720×480)",
    },
    "ru": {
        "subtitle": "Темная и светлая темы + Companion",
        "version": "v1.3.0  •  muOS 2606.0 Andromeda+",
        "features": "Карусель Explore  •  RetroArch  •  5 разрешений",
        "url": "websanya.github.io/muos-neoretro/ru/",
        "left_live": "NEORETRO DARK  •  КАРУСЕЛЬ (RG 40XX H)",
        "left_qa": "NEORETRO DARK  •  4:3 (640×480)",
        "right_live": "NEORETRO LIGHT  •  ШКАЛА 320×40 (RG 40XX H)",
        "right_qa": "NEORETRO LIGHT  •  3:2 RG SP (720×480)",
    },
}


def render_social_preview(
    out_path: Path,
    lang: str = "en",
    screens_dir: Path | None = None,
    qa_dir: Path | None = None,
    live_dir: Path | None = None,
) -> None:
    W, H = 1280, 640
    copy = SOCIAL_COPY["ru" if lang == "ru" else "en"]
    # Draw split backdrop on RGB first so RGBA dot grid alpha-blends softly instead of overwriting alpha!
    bg_rgb = Image.new("RGB", (W, H), (20, 17, 34))
    d = ImageDraw.Draw(bg_rgb, "RGBA")
    for y in range(H):
        t = y / H
        c = (int(22 - 8 * t), int(18 - 6 * t), int(38 - 12 * t), 255)
        d.line([(0, y), (W, y)], fill=c)

    poly = [(680, 0), (W, 0), (W, H), (560, H)]
    d.polygon(poly, fill=(244, 237, 224, 255))
    for y in range(12, H, 16):
        for x in range(12, W, 16):
            split_x = 680 - (y / H) * 120
            if x < split_x - 4:
                d.rectangle([x, y, x + 1, y + 1], fill=(255, 255, 255, 18))
            elif x > split_x + 4:
                d.rectangle([x, y, x + 1, y + 1], fill=(92, 76, 56, 20))

    d.line([(680, 0), (560, H)], fill=(226, 121, 150, 210), width=3)
    bg = bg_rgb.convert("RGBA")
    d = ImageDraw.Draw(bg, "RGBA")

    # Top brand header banner spanning cleanly across top
    d.text((54, 40), "NEORETRO", font=load_font(FONT_SANS_BOLD, 54), fill=(246, 241, 230, 255))
    d.text((56, 108), copy["subtitle"], font=load_font(FONT_SANS_SEMI, 20), fill=(195, 186, 224, 255))
    d.text((56, 138), copy["version"], font=load_font(FONT_MONO_BOLD, 15), fill=(226, 121, 150, 255))

    # Right light side: crisp pill badges for all 5 resolutions & headline capabilities
    pills = ["4:3", "3:2 RG SP", "1:1 CubeXX", "HiDPI Brick", "16:9"]
    f_pill = load_font(FONT_MONO_BOLD, 14)
    px = W - 54
    for ptxt in reversed(pills):
        tb = d.textbbox((0, 0), ptxt, font=f_pill)
        pw = (tb[2] - tb[0]) + 22
        px -= pw
        d.rounded_rectangle([px, 46, px + pw, 78], radius=16, fill=(255, 253, 247, 255), outline=(179, 163, 139, 255), width=2)
        d.text((px + pw // 2, 62), ptxt, font=f_pill, fill=(36, 29, 46, 255), anchor="mm")
        px -= 10
    d.text((W - 54, 108), copy["features"], font=load_font(FONT_SANS_SEMI, 17), fill=(82, 72, 92, 255), anchor="ra")
    d.text((W - 54, 138), copy["url"], font=load_font(FONT_MONO_BOLD, 14), fill=(168, 75, 66, 255), anchor="ra")

    # Prefer v1.1.0+ live RG 40XX H captures (dark_carousel + light_bar, WebP or PNG)
    sdir = screens_dir or (REPO_ROOT / "site/assets/screens")
    v11_dark = next((sdir / f"dark_carousel.{ext}" for ext in ("webp", "png") if (sdir / f"dark_carousel.{ext}").is_file()), sdir / "dark_carousel.webp")
    v11_light = next((sdir / f"light_bar.{ext}" for ext in ("webp", "png") if (sdir / f"light_bar.{ext}").is_file()), sdir / "light_bar.webp")
    live_dark = (live_dir / "01-dark-live/01_dark_main_menu.png") if live_dir else None
    live_light = (live_dir / "02-light-live/02_light_explore_systems.png") if live_dir else None

    if v11_dark.is_file() and v11_light.is_file():
        left_src, right_src, use_live = v11_dark, v11_light, True
    elif live_dark and live_dark.is_file() and live_light and live_light.is_file():
        left_src, right_src, use_live = live_dark, live_light, True
    elif qa_dir:
        left_src, right_src, use_live = qa_dir / "dark_640x480_main.png", qa_dir / "light_720x480_explore.png", False
    else:
        raise FileNotFoundError(f"No live or QA screenshots found in {sdir}")

    dev1 = make_framed_screen(
        Image.open(left_src),
        target_h=348,
        chassis_fill=(32, 30, 44, 255),
        chassis_border=(74, 68, 102, 255),
        bezel_col=(10, 9, 16, 255),
        label=copy["left_live"] if use_live else copy["left_qa"],
        label_fg=(218, 210, 240, 255),
    )
    bg.alpha_composite(dev1, (54, 174))

    dev2 = make_framed_screen(
        Image.open(right_src),
        target_h=348,
        chassis_fill=(228, 224, 218, 255),
        chassis_border=(168, 158, 144, 255),
        bezel_col=(24, 22, 28, 255),
        label=copy["right_live"] if use_live else copy["right_qa"],
        label_fg=(58, 50, 66, 255),
    )
    bg.alpha_composite(dev2, (W - dev2.width - 54, 174))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(out_path, optimize=True)
    print(f"Rendered Social Preview [{lang}] -> {out_path} ({W}x{H}, live={use_live})")


def render_multi_res_strip(qa_dir: Path, out_path: Path) -> None:
    """Render a clean 1400x420 multi-resolution gallery strip for README.md (CubeXX 1:1 + Brick 4:3 + TSP 16:9)."""
    W, H = 1400, 420
    bg = Image.new("RGBA", (W, H), (22, 18, 36, 255))
    d = ImageDraw.Draw(bg, "RGBA")
    d.text((40, 26), "ADDITIONAL NATIVE FORM FACTORS  •  1:1  •  4:3 HIDPI  •  16:9", font=load_font(FONT_MONO_BOLD, 15), fill=(226, 121, 150, 255))
    d.text((W - 40, 26), "ZERO STRETCHING  •  EXACT INTEGER GUTTERS", font=load_font(FONT_MONO_BOLD, 14), fill=(196, 188, 226, 255), anchor="ra")

    items = [
        ("light_720x720_main.png", "RG CubeXX  •  720×720 (1:1)", (230, 224, 216, 255), (168, 158, 144, 255), (52, 46, 62, 255)),
        ("dark_1024x768_main.png", "TrimUI Brick  •  1024×768 (4:3 HiDPI)", (36, 33, 50, 255), (86, 78, 118, 255), (224, 216, 246, 255)),
        ("dark_1280x720_explore.png", "TrimUI Smart Pro / HDMI  •  1280×720 (16:9)", (36, 33, 50, 255), (86, 78, 118, 255), (224, 216, 246, 255)),
    ]
    cards = [
        make_framed_screen(Image.open(qa_dir / fn), 254, cf, cb, (10, 9, 16, 255), lbl, lfg, pad_x=14, pad_top=12, pad_bot=30)
        for fn, lbl, cf, cb, lfg in items
    ]
    overlap = 20
    total_w = sum(c.width for c in cards) - overlap * (len(cards) - 1)
    cur_x = (W - total_w) // 2
    for c in cards:
        bg.alpha_composite(c, (cur_x, 54))
        cur_x += c.width - overlap

    out_path.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(out_path, optimize=True)
    print(f"Rendered Multi-Res Gallery -> {out_path} ({W}x{H})")


def render_live_overview(live_dir: Path, out_path: Path) -> None:
    """Render clean 2x4 live hardware RG 40XX H overview sheet with README-legible typography."""
    rows = [
        (
            "NEORETRO DARK",
            "Low-Glare Dusk & Rose  •  Ambient LED Sync",
            (226, 121, 150, 255),
            (246, 241, 230, 255),
            [
                ("01-dark-live/01_dark_main_menu.png", "Main Menu"),
                ("01-dark-live/02_dark_explore_systems.png", "Explore Systems"),
                ("01-dark-live/03_dark_collection_live_collage.png", "Live Collection Collage"),
                ("01-dark-live/05_dark_config.png", "Configuration"),
            ],
        ),
        (
            "NEORETRO LIGHT",
            "Warm Archival Paper & Terracotta  •  Daylight Readable",
            (235, 194, 94, 255),
            (246, 241, 230, 255),
            [
                ("02-light-live/01_light_main_menu.png", "Main Menu"),
                ("02-light-live/02_light_explore_systems.png", "Explore Systems"),
                ("02-light-live/03_light_game_list.png", "Game List"),
                ("02-light-live/05_light_config.png", "Configuration"),
            ],
        ),
    ]

    tile_w, tile_h = 640, 480
    pad_x, gap_x = 40, 24
    header_h = 136
    row_hdr_h = 54
    caption_h = 56
    row_gap = 28
    pad_bot = 24

    W = pad_x * 2 + tile_w * 4 + gap_x * 3
    H = header_h + len(rows) * (row_hdr_h + tile_h + caption_h) + row_gap * (len(rows) - 1) + pad_bot

    # Draw dot texture on RGB first so RGBA alpha-blends softly instead of turning opaque white on convert("RGB")
    bg_rgb = Image.new("RGB", (W, H), (16, 13, 28))
    d_bg = ImageDraw.Draw(bg_rgb, "RGBA")
    for y in range(16, H, 24):
        for x in range(16, W, 24):
            d_bg.rectangle([x, y, x + 1, y + 1], fill=(255, 255, 255, 14))
    bg = bg_rgb.convert("RGBA")
    d = ImageDraw.Draw(bg, "RGBA")

    # Top title banner — sized for crisp readability even when GitHub scales to ~838px
    d.text((pad_x, 28), "NEORETRO v1.3.0  —  LIVE HARDWARE CAPTURE (ANBERNIC RG 40XX H • 640×480)", font=load_font(FONT_SANS_BOLD, 46), fill=(246, 241, 230, 255))
    d.text((pad_x, 86), "Paired Dark & Light Themes  •  Custom System Cards  •  Live Collection Art  •  muOS 2606.0 Andromeda", font=load_font(FONT_SANS_SEMI, 26), fill=(186, 178, 218, 255))

    f_row_title = load_font(FONT_SANS_BOLD, 30)
    f_row_sub = load_font(FONT_SANS_SEMI, 25)
    f_cap = load_font(FONT_SANS_SEMI, 25)

    cur_y = header_h
    for title, subtitle, bar_col, title_col, tiles in rows:
        # Row header with colored accent bar
        d.rounded_rectangle([pad_x, cur_y + 8, pad_x + 10, cur_y + 42], radius=4, fill=bar_col)
        d.text((pad_x + 24, cur_y + 8), title, font=f_row_title, fill=title_col)
        tb = d.textbbox((pad_x + 24, cur_y + 8), title, font=f_row_title)
        d.text((tb[2] + 24, cur_y + 12), f"•  {subtitle}", font=f_row_sub, fill=(184, 176, 216, 255))
        cur_y += row_hdr_h

        for idx, (rel_path, cap) in enumerate(tiles):
            tx = pad_x + idx * (tile_w + gap_x)
            # Subtle 2px outer frame around 1:1 hardware screenshot
            d.rounded_rectangle([tx - 2, cur_y - 2, tx + tile_w + 1, cur_y + tile_h + 1], radius=4, outline=(74, 66, 108, 255), width=2)
            shot = Image.open(live_dir / rel_path).convert("RGBA")
            if shot.size != (tile_w, tile_h):
                shot = shot.resize((tile_w, tile_h), Image.Resampling.LANCZOS)
            bg.alpha_composite(shot, (tx, cur_y))
            d.text((tx + 2, cur_y + tile_h + 12), cap, font=f_cap, fill=(214, 206, 240, 255))

        cur_y += tile_h + caption_h + row_gap

    out_path.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(out_path, optimize=True)
    print(f"Rendered Live Overview -> {out_path} ({W}x{H})")


def render_companion_strip(screens_dir: Path, out_path: Path) -> None:
    """Combine the Pickles pause screen, compact HUD and current Companion entry."""
    shots = (
        ("dark_pickles", "Pickles pause menu"),
        ("light_bar", "Compact Light HUD"),
        ("wizard", "Optional Companion in Task Toolkit"),
    )
    out = Image.new("RGB", (1488, 448), (17, 14, 30))
    d = ImageDraw.Draw(out)
    for i, (name, title) in enumerate(shots):
        x = 24 + i * 488
        with Image.open(screens_dir / f"{name}.webp") as src:
            shot = src.convert("RGB").resize((464, 348), Image.Resampling.LANCZOS)
            out.paste(shot, (x, 24))
        d.text((x, 391), title, font=load_font(FONT_SANS_SEMI, 22), fill=(235, 226, 249))
    out.save(out_path, optimize=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--qa-dir", type=Path, default=None, help="Optional full-res QA preview dir for multi-res gallery")
    ap.add_argument("--screens-dir", type=Path, default=REPO_ROOT / "site/assets/screens", help="Live RG 40XX H screenshots dir")
    ap.add_argument("--live-dir", type=Path, default=None, help="Optional legacy live hardware capture dir")
    ap.add_argument("--out-dir", type=Path, default=REPO_ROOT / "assets/previews")
    ap.add_argument("--site-dir", type=Path, default=REPO_ROOT / "site", help="Landing site dir for og-image.png / og-image-ru.png")
    args = ap.parse_args()

    en_out = args.out_dir / "social-preview-1280x640.png"
    ru_out = args.out_dir / "social-preview-1280x640-ru.png"
    render_social_preview(en_out, lang="en", screens_dir=args.screens_dir, qa_dir=args.qa_dir, live_dir=args.live_dir)
    render_social_preview(ru_out, lang="ru", screens_dir=args.screens_dir, qa_dir=args.qa_dir, live_dir=args.live_dir)

    if args.site_dir and args.site_dir.is_dir():
        import shutil
        shutil.copy2(en_out, args.site_dir / "og-image.png")
        shutil.copy2(ru_out, args.site_dir / "og-image-ru.png")
        print(f"Synced OG images -> {args.site_dir / 'og-image.png'}, {args.site_dir / 'og-image-ru.png'}")

    if args.qa_dir and (args.qa_dir / "light_720x720_main.png").is_file():
        render_multi_res_strip(args.qa_dir, args.out_dir / "multi-res-gallery.png")
        if args.site_dir and (args.site_dir / "assets").is_dir():
            with Image.open(args.out_dir / "multi-res-gallery.png") as im:
                im.save(args.site_dir / "assets/multi-res-gallery.webp", format="WEBP", quality=92, method=6)
    if all((args.screens_dir / f"{name}.webp").is_file() for name in ("dark_pickles", "light_bar", "wizard")):
        render_companion_strip(args.screens_dir, args.out_dir / "pickles-and-overlays-live.png")
    if args.live_dir and (args.live_dir / "01-dark-live/01_dark_main_menu.png").is_file():
        render_live_overview(args.live_dir, args.out_dir / "live-rg40xxh-overview.png")


if __name__ == "__main__":
    main()
