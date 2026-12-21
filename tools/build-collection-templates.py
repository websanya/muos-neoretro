#!/usr/bin/env python3
"""Pre-render multi-resolution Variant B collection shells, empty chests & metrics JSON
for the on-device NeoRetro Live Collection Art Daemon (`neoretro_coll_daemon.py`).

Variant B layout aligns the collection collage stage height 1-to-1 with game cards
(270px on 640x480) and pairs it with a crisp 2-line footer + right-aligned count pill.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
sys.path.insert(0, str(TOOLS_DIR))

from layout_spec import ALL_RESOLUTIONS, SPECS, ResolutionSpec

CHEST_SRC = REPO_ROOT / "assets/icons/icon_collection.png"

THEMES = {
    "dark": {
        "chassis": (24, 20, 40, 250),
        "border": (10, 8, 20, 255),
        "hi": (110, 99, 166, 175),
        "shadow": (0, 0, 0, 128),
        "stage_bg": (18, 14, 32, 255),
        "stage_dot": (255, 255, 255, 11),
        "stage_bd": (110, 99, 166, 235),
        "hdr_bg": "#2D264C",
        "hdr_fg": "#F6F1E6",
        "accent": "#E27996",
        "stage_bd_hex": "#6E63A6",
        "ink": "#F6F1E6",
        "muted": "#ACA3CE",
        "pill_bg": "#2D264C",
        "pill_bd": "#463D72",
        "pill_fg": "#F6F1E6",
        "accents": ["#E27996", "#56D4CA", "#DFC07A", "#8B7BFF", "#E27996", "#56D4CA"],
    },
    "light": {
        "chassis": (255, 255, 255, 252),
        "border": (140, 125, 104, 255),       # Warm stone-taupe (#8C7D68)
        "hi": (255, 253, 249, 230),
        "shadow": (92, 76, 56, 36),           # Gentle sepia contact shadow
        "stage_bg": (242, 236, 224, 255),
        "stage_dot": (92, 76, 56, 12),
        "stage_bd": (140, 125, 104, 255),
        "hdr_bg": "#EAE2D3",
        "hdr_fg": "#241D2E",
        "accent": "#8F3B33",
        "stage_bd_hex": "#8C7D68",
        "ink": "#241D2E",
        "muted": "#6C6076",
        "pill_bg": "#EAE2D3",
        "pill_bd": "#8C7D68",
        "pill_fg": "#241D2E",
        "accents": ["#8F3B33", "#1B5A51", "#996116", "#5C5278", "#8F3B33", "#1B5A51"],
    },
}


def build_shell(spec: ResolutionSpec, mode: str) -> Image.Image:
    th = THEMES[mode]
    cm = spec.card_metrics()
    x0, y0, x1, y1 = cm["card"]
    sx0, sy0, sx1, sy1 = cm["stage"]
    sw, sh = sx1 - sx0, sy1 - sy0
    r = cm["radius"]
    sh_off = int(cm.get("shadow_off", 2))

    canvas = Image.new("RGBA", (cm["card_w"], cm["card_h"]), (0, 0, 0, 0))
    body = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(body, "RGBA")
    if sh_off > 0:
        bd.rounded_rectangle(
            [x0 + sh_off, y0 + sh_off, x1 + sh_off, y1 + sh_off],
            radius=r,
            fill=th["shadow"],
        )
    bd.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=th["chassis"], outline=th["border"], width=2)
    bd.rounded_rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], radius=max(4, r - 2), outline=th["hi"], width=1)
    canvas.alpha_composite(body)

    # Recessed Variant B stage well (pre-blended on RGB so semi-transparent dots never overwrite alpha!)
    stage_rgb = Image.new("RGB", (sw, sh), th["stage_bg"][:3])
    sd = ImageDraw.Draw(stage_rgb, "RGBA")
    step = max(10, round(10 * spec.scale_min))
    for dy in range(step // 2, sh, step):
        off = ((dy // step) % 2) * (step // 2)
        for dx in range(step // 2 + off, sw, step):
            sd.rectangle([dx, dy, dx + 1, dy + 1], fill=th["stage_dot"])
    stage = stage_rgb.convert("RGBA")
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=cm["stage_r"], fill=255)
    stage.putalpha(mask)
    canvas.alpha_composite(stage, (sx0, sy0))
    return canvas


def build_chest(spec: ResolutionSpec) -> Image.Image:
    cm = spec.card_metrics()
    sw, sh = cm["stage_w"], cm["stage_h"]
    sz = int(min(sw, sh) * 0.56)
    im = Image.open(CHEST_SRC).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    sc = min(sz / im.width, sz / im.height)
    nw, nh = max(1, round(im.width * sc)), max(1, round(im.height * sc))
    return im.resize((nw, nh), Image.Resampling.LANCZOS)


def generate_templates(out_dir: Path, resolutions: tuple[str, ...] = ALL_RESOLUTIONS) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for rname in resolutions:
        spec = SPECS[rname]
        rdir = out_dir / rname
        rdir.mkdir(parents=True, exist_ok=True)
        for mode in ("dark", "light"):
            build_shell(spec, mode).save(rdir / f"shell_{mode}.png", optimize=True)
        chest = build_chest(spec)
        chest.save(rdir / "chest.png", optimize=True)

        cm = spec.card_metrics()
        sc = spec.scale_min
        inset = max(10, round(12 * sc))
        bay_s = (spec.banner_h - 1) - 2 * inset + 1
        cm["banner_bay"] = [spec.stage_x0 + inset, spec.stage_y0 + inset, bay_s, max(8, round(10 * sc))]
        cm["grid_icon_px"] = spec.grid_icon_px
        cm["chest_w"] = chest.width
        cm["chest_h"] = chest.height
        cm["card_version"] = "v3"
        cm["themes"] = {
            m: {k: v for k, v in THEMES[m].items() if isinstance(v, (str, list))}
            for m in ("dark", "light")
        }
        (rdir / "metrics.json").write_text(json.dumps(cm, indent=2) + "\n", encoding="utf-8")
    print(f"Built Variant B collection templates for {len(resolutions)} resolutions -> {out_dir}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build multi-resolution NeoRetro Variant B collection templates.")
    ap.add_argument("--out-dir", type=Path, default=REPO_ROOT / "build/collection-templates")
    ap.add_argument("--res", default="all")
    args = ap.parse_args()
    res_list = ALL_RESOLUTIONS if args.res == "all" else tuple(r.strip() for r in args.res.split(",") if r.strip())
    generate_templates(args.out_dir, res_list)


if __name__ == "__main__":
    main()
