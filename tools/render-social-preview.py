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
    pad_bot: int = 28,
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

    # Subtle engraved hardware badge below screen
    d = ImageDraw.Draw(out, "RGBA")
    d.text((margin + fw // 2, margin + pad_top + sh + (pad_bot // 2) + 2), label, font=load_font(FONT_MONO_BOLD, 12), fill=label_fg, anchor="mm")
    return out


def render_social_preview(qa_dir: Path, out_path: Path) -> None:
    W, H = 1280, 640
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
    # Left dark side: NEORETRO logo + subtitle
    d.text((54, 42), "NEORETRO", font=load_font(FONT_SANS_BOLD, 54), fill=(246, 241, 230, 255))
    d.text((56, 108), "Dark & Light Theme + Smart Companion", font=load_font(FONT_SANS_SEMI, 20), fill=(195, 186, 224, 255))
    d.text((56, 138), "for muOS 2606.0 Andromeda+", font=load_font(FONT_MONO_BOLD, 15), fill=(226, 121, 150, 255))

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
    d.text((W - 54, 108), "5 Native Screens  •  Live Collection Art  •  Device Personalizer", font=load_font(FONT_SANS_SEMI, 17), fill=(82, 72, 92, 255), anchor="ra")
    d.text((W - 54, 138), "github.com/websanya/muos-neoretro", font=load_font(FONT_MONO_BOLD, 14), fill=(168, 75, 66, 255), anchor="ra")

    # Hero Device 1 (Left — Anbernic RG 40XX H 4:3 in NeoRetro Dark)
    dark_main = Image.open(qa_dir / "dark_640x480_main.png")
    dev1 = make_framed_screen(
        dark_main,
        target_h=348,
        chassis_fill=(32, 30, 44, 255),
        chassis_border=(74, 68, 102, 255),
        bezel_col=(10, 9, 16, 255),
        label="NEORETRO DARK  •  4:3 (640×480)",
        label_fg=(186, 178, 214, 255),
    )
    bg.alpha_composite(dev1, (36, 174))

    # Hero Device 2 (Right — Anbernic RG SP 3:2 in NeoRetro Light)
    light_exp = Image.open(qa_dir / "light_720x480_explore.png")
    dev2 = make_framed_screen(
        light_exp,
        target_h=348,
        chassis_fill=(228, 224, 218, 255),
        chassis_border=(168, 158, 144, 255),
        bezel_col=(24, 22, 28, 255),
        label="NEORETRO LIGHT  •  3:2 RG SP (720×480)",
        label_fg=(72, 64, 80, 255),
    )
    bg.alpha_composite(dev2, (W - dev2.width - 36, 174))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(out_path, optimize=True)
    print(f"Rendered Social Preview -> {out_path} ({W}x{H})")


def render_multi_res_strip(qa_dir: Path, out_path: Path) -> None:
    """Render a clean 1400x420 multi-resolution gallery strip for README.md (CubeXX 1:1 + Brick 4:3 + TSP 16:9)."""
    W, H = 1400, 420
    bg = Image.new("RGBA", (W, H), (22, 18, 36, 255))
    d = ImageDraw.Draw(bg, "RGBA")
    d.text((40, 26), "NATIVE 5-RESOLUTION ARCHITECTURAL GRID", font=load_font(FONT_MONO_BOLD, 15), fill=(226, 121, 150, 255))
    d.text((W - 40, 26), "ZERO STRETCHING  •  EXACT INTEGER GUTTERS", font=load_font(FONT_MONO_BOLD, 14), fill=(172, 163, 206, 255), anchor="ra")

    items = [
        ("light_720x720_main.png", "RG CubeXX  •  720×720 (1:1)", (230, 224, 216, 255), (168, 158, 144, 255), (64, 58, 72, 255)),
        ("dark_1024x768_main.png", "TrimUI Brick  •  1024×768 (4:3)", (34, 31, 46, 255), (76, 70, 104, 255), (186, 178, 214, 255)),
        ("dark_1280x720_explore.png", "TrimUI Smart Pro / HDMI  •  1280×720 (16:9)", (34, 31, 46, 255), (76, 70, 104, 255), (186, 178, 214, 255)),
    ]
    cards = [
        make_framed_screen(Image.open(qa_dir / fn), 258, cf, cb, (10, 9, 16, 255), lbl, lfg, pad_x=14, pad_top=12, pad_bot=24)
        for fn, lbl, cf, cb, lfg in items
    ]
    total_w = sum(c.width for c in cards) - 36 * (len(cards) - 1)
    cur_x = (W - total_w) // 2
    for c in cards:
        bg.alpha_composite(c, (cur_x, 56))
        cur_x += c.width - 36

    out_path.parent.mkdir(parents=True, exist_ok=True)
    bg.convert("RGB").save(out_path, optimize=True)
    print(f"Rendered Multi-Res Gallery -> {out_path} ({W}x{H})")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--qa-dir", required=True, type=Path)
    ap.add_argument("--out-dir", type=Path, default=REPO_ROOT / "assets/previews")
    args = ap.parse_args()
    render_social_preview(args.qa_dir, args.out_dir / "social-preview-1280x640.png")
    render_multi_res_strip(args.qa_dir, args.out_dir / "multi-res-gallery.png")


if __name__ == "__main__":
    main()
