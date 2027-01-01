#!/usr/bin/env python3
"""Build & package `NeoRetro-Companion.muxzip` (Archive Manager Ready, Zero-SSH).

Packages safely staged Companion Pack components:
  - task/NeoRetro Tasks/1. NeoRetro - Setup & Menu.sh          (bilingual RU/EN hub, start here)
  - task/NeoRetro Tasks/2. NeoRetro - Toggle Dark & Light.sh   (1-tap manual theme/catalogue swap)
  - task/NeoRetro Tasks/3. NeoRetro - Uninstall & Restore.sh   (full backup restoration & cleanup)
  - init/neoretro-daynight.sh                                  (disabled until enabled via Setup)
  - init/neoretro-coll-watch.sh                                (disabled until enabled via Setup)
  - init/neoretro-companion/                                   (shared nrv_state, nrv_reconcile, i18n, nrv_task,
                                                                daemons, personalizer, RetroArch sync,
                                                                12 device renders, 5-res v3 templates & folder cards,
                                                                Scrappy/Artie, fonts + OFL)
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import stat
import sys
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
sys.path.insert(0, str(TOOLS_DIR))

from layout_spec import ALL_RESOLUTIONS, SPECS

COMP_SRC = REPO_ROOT / "companion"
SCRIPTS_SRC = COMP_SRC / "scripts"
TASKS_SRC = SCRIPTS_SRC / "tasks"
INIT_SRC = SCRIPTS_SRC / "init"
DEVICES_SRC = REPO_ROOT / "assets/devices"
CONSOLES_SRC = REPO_ROOT / "assets/consoles"
FONTS_SRC = REPO_ROOT / "fonts"

TASK_SCRIPT_NAMES: tuple[str, ...] = (
    "1. NeoRetro - Setup & Menu.sh",
    "2. NeoRetro - Toggle Dark & Light.sh",
    "3. NeoRetro - Uninstall & Restore.sh",
)

INIT_SCRIPT_NAMES: tuple[str, ...] = (
    "neoretro-daynight.sh",
    "neoretro-coll-watch.sh",
)

COMPANION_PY_FILES: tuple[str, ...] = (
    "nrv_state.py",
    "nrv_reconcile.py",
    "device_personalizer.py",
    "smart_folder_matcher.py",
    "bulk_game_framer.py",
    "carousel_grid_builder.py",
    "retroarch_theme_sync.py",
    "boxart_geometry.py",
)

COMPANION_SH_HELPERS: tuple[str, ...] = (
    "prompt_pager.sh",
    "i18n.sh",
    "nrv_task.sh",
)


def write_scrappy_and_artie_assets(stage_comp: Path) -> None:
    """Generate Scrappy XML mix templates & Artie PNG frame masks across all 5 resolutions."""
    for rname in ALL_RESOLUTIONS:
        spec = SPECS[rname]
        cm = spec.card_metrics()
        st = cm["stage"]
        sw, sh = cm["stage_w"], cm["stage_h"]
        pad = max(8, round(10 * spec.scale_min))
        inner_w, inner_h = sw - 2 * pad, sh - 2 * pad

        sdir = stage_comp / "scrappy" / rname
        adir = stage_comp / "artie" / rname
        sdir.mkdir(parents=True, exist_ok=True)
        adir.mkdir(parents=True, exist_ok=True)

        cw = cm["card_w"]
        ch = cm["card_h"]
        for mode in ("dark", "light"):
            shell_src = stage_comp / "templates" / rname / f"shell_{mode}.png"
            if shell_src.is_file():
                mask_im = Image.open(shell_src).convert("RGBA")
                md = ImageDraw.Draw(mask_im, "RGBA")
                md.rounded_rectangle(
                    [st[0] + pad, st[1] + pad, st[2] - pad, st[3] - pad],
                    radius=max(4, cm["stage_r"] - 2),
                    fill=(0, 0, 0, 0),
                )
                mask_im.save(adir / f"NeoRetro-{rname}-{mode.title()}.png", optimize=True)

            xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!-- NeoRetro {mode.title()} ({rname}) Scrappy / Skyscraper Right-Pane Artwork Template -->
<artwork>
  <output type="cover" width="{cw}" height="{ch}">
    <layer resource="screenshot" x="{st[0]}" y="{st[1]}" width="{sw}" height="{sh}" aspect="keep" align="center" valign="middle" opacity="35">
      <blur softness="3"/>
    </layer>
    <layer resource="cover" x="{st[0] + pad}" y="{st[1] + pad}" width="{inner_w}" height="{inner_h}" aspect="keep" align="center" valign="middle">
      <rounded radius="6"/>
      <shadow distance="4" softness="5" opacity="65"/>
    </layer>
  </output>
</artwork>
"""
            (sdir / f"NeoRetro-{rname}-{mode.title()}.xml").write_text(xml, encoding="utf-8")


def write_carousel_assets(stage_comp: Path) -> None:
    """Generate Direction A v3 Vitrine Pedestal templates + metrics for all 5 resolutions & 33 console PNGs."""
    c_out = stage_comp / "consoles"
    c_out.mkdir(parents=True, exist_ok=True)
    for png in sorted(CONSOLES_SRC.glob("console_*.png")):
        aid = png.stem.replace("console_", "", 1)
        im = Image.open(png).convert("RGBA")
        im.thumbnail((280, 280), Image.Resampling.LANCZOS)
        im.save(c_out / f"{aid}.png", optimize=True)

    for rname in ALL_RESOLUTIONS:
        spec = SPECS[rname]
        cm = spec.carousel_metrics()
        cw, ch = cm["cell_w"], cm["cell_h"]
        m = cm["ped_margin"]
        rad = cm["ped_r"]
        sc = spec.scale_min
        x0, y0, x1, y1 = m, m, cw - m - 1, ch - m - 1
        pw, ph = x1 - x0 + 1, y1 - y0 + 1

        rdir = stage_comp / "carousel" / rname
        rdir.mkdir(parents=True, exist_ok=True)
        (rdir / "metrics.json").write_text(json.dumps(cm, indent=2) + "\n", encoding="utf-8")

        for mode in ("dark", "light"):
            is_light = (mode == "light")
            accent = (166, 61, 54) if is_light else (226, 121, 150)
            canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

            sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
            if is_light:
                ox, oy = max(2, round(2 * sc)), max(3, round(3 * sc))
                ImageDraw.Draw(sh).rounded_rectangle([x0 + ox, y0 + oy, x1 + ox, y1 + oy], radius=rad, fill=(39, 32, 56, 34))
                canvas = Image.alpha_composite(canvas, sh.filter(ImageFilter.GaussianBlur(max(2.0, 2.5 * sc))))
            else:
                ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + max(3, round(4 * sc)), x1, y1 + max(4, round(5 * sc))], radius=rad, fill=(0, 0, 0, 145))
                canvas = Image.alpha_composite(canvas, sh.filter(ImageFilter.GaussianBlur(max(3.5, 4.5 * sc))))

            card_fill = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
            cfd = ImageDraw.Draw(card_fill)
            if is_light:
                for y in range(ph):
                    t = max(0.0, (y / max(1, ph - 1) - 0.72) / 0.28)
                    c = (
                        int(255 * (1 - t) + 250 * t),
                        int(253 * (1 - t) + 244 * t),
                        int(247 * (1 - t) + 232 * t),
                    )
                    cfd.line([(0, y), (pw, y)], fill=(*c, 255))
            else:
                c1, c2 = (33, 27, 56), (24, 19, 43)
                for y in range(ph):
                    t = y / max(1, ph - 1)
                    c = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
                    cfd.line([(0, y), (pw, y)], fill=(*c, 255))
                ig = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
                ImageDraw.Draw(ig).ellipse([round(pw * 0.08), round(ph * 0.16), round(pw * 0.92), round(ph * 0.88)], fill=(*accent, 48))
                card_fill = Image.alpha_composite(card_fill, ig.filter(ImageFilter.GaussianBlur(max(16, round(28 * sc)))))

            mask = Image.new("L", (pw, ph), 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=rad, fill=255)
            rounded = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
            rounded.paste(card_fill, (0, 0), mask)
            canvas.alpha_composite(rounded, (x0, y0))

            ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            bw = max(2, round(2 * sc))
            d.rounded_rectangle([x0, y0, x1, y1], radius=rad, outline=(*accent, 255), width=bw)
            hi_c = (255, 255, 255, 240) if is_light else (75, 65, 120, 175)
            d.rounded_rectangle([x0 + bw, y0 + bw, x1 - bw, y1 - bw], radius=max(4, rad - bw), outline=hi_c, width=1)
            bm = max(10, round(11 * sc))
            bl = max(10, round(11 * sc))
            bc = (*accent, 185 if is_light else 175)
            for (px, py, dx, dy) in [
                (x0 + bm, y0 + bm, bl, bl),
                (x1 - bm, y0 + bm, -bl, bl),
                (x0 + bm, y1 - bm, bl, -bl),
                (x1 - bm, y1 - bm, -bl, -bl),
            ]:
                d.line([(px, py), (px + dx, py)], fill=bc, width=bw)
                d.line([(px, py), (px, py + dy)], fill=bc, width=bw)
            canvas = Image.alpha_composite(canvas, ov)
            canvas.save(rdir / f"pedestal_{mode}.png", optimize=True)


def _hex_rgb(h: str) -> tuple[int, int, int]:
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


_BAYER_4X4 = (
    (0, 8, 2, 10),
    (12, 4, 14, 6),
    (3, 11, 1, 9),
    (15, 7, 13, 5),
)


def _render_xmb_wallpaper(w: int, h: int, sc: float, mode: str, pal: dict) -> Image.Image:
    """Generate a full-bleed, velvety, zero-banding RetroArch XMB silk-wave backdrop."""
    del sc
    is_light = (mode == "light")
    bg_raw = _hex_rgb(pal["bg"])
    if is_light:
        bg_top = tuple(int(bg_raw[i] * 0.65 + (255, 253, 247)[i] * 0.35) for i in range(3))
        bg_bot = _hex_rgb(pal["selection"])
    else:
        bg_top = bg_raw
        bg_bot = _hex_rgb(pal["sidebar"])
    acc = _hex_rgb(pal["accent"])
    hi_col = (255, 253, 247)

    sw, sh = max(160, w // 2), max(120, h // 2)
    buf = bytearray(sw * sh * 3)
    pos = 0
    for sy in range(sh):
        ny = sy / max(1, sh - 1)
        by_row = _BAYER_4X4[sy & 3]
        base_r = bg_top[0] * (1.0 - ny) + bg_bot[0] * ny
        base_g = bg_top[1] * (1.0 - ny) + bg_bot[1] * ny
        base_b = bg_top[2] * (1.0 - ny) + bg_bot[2] * ny
        for sx in range(sw):
            nx = sx / max(1, sw - 1)
            dx = (nx - 0.28) / 0.56
            dy = (ny - 0.46) / 0.52
            glow = math.exp(-(dx * dx + dy * dy))

            wave1 = 0.50 + 0.085 * math.sin(nx * 4.2 + 0.35)
            wave2 = 0.57 + 0.065 * math.sin(nx * 3.0 + 2.25)
            dw1 = (ny - wave1) / 0.12
            dw2 = (ny - wave2) / 0.17
            rib1 = math.exp(-dw1 * dw1)
            rib2 = math.exp(-dw2 * dw2)
            ribbon = rib1 * 0.68 + rib2 * 0.42
            crest = math.exp(-((ny - (wave1 - 0.025)) / 0.045) ** 2)

            if is_light:
                g_mix = 0.28 * glow
                a_mix = 0.145 * ribbon
                c_mix = 0.26 * crest
                r = base_r * (1.0 - g_mix) + hi_col[0] * g_mix
                g = base_g * (1.0 - g_mix) + hi_col[1] * g_mix
                b = base_b * (1.0 - g_mix) + hi_col[2] * g_mix
                r = r * (1.0 - a_mix) + acc[0] * a_mix
                g = g * (1.0 - a_mix) + acc[1] * a_mix
                b = b * (1.0 - a_mix) + acc[2] * a_mix
                r = r * (1.0 - c_mix) + hi_col[0] * c_mix
                g = g * (1.0 - c_mix) + hi_col[1] * c_mix
                b = b * (1.0 - c_mix) + hi_col[2] * c_mix
                vx = (nx - 0.5) * 1.4
                vy = (ny - 0.5) * 1.4
                vig = max(0.935, 1.0 - 0.065 * (vx * vx + vy * vy))
                r *= vig
                g *= vig
                b *= vig
            else:
                a_mix = 0.115 * glow + 0.105 * ribbon
                c_mix = 0.045 * crest
                r = base_r * (1.0 - a_mix) + acc[0] * a_mix
                g = base_g * (1.0 - a_mix) + acc[1] * a_mix
                b = base_b * (1.0 - a_mix) + acc[2] * a_mix
                r = r * (1.0 - c_mix) + hi_col[0] * c_mix
                g = g * (1.0 - c_mix) + hi_col[1] * c_mix
                b = b * (1.0 - c_mix) + hi_col[2] * c_mix
                vx = (nx - 0.5) * 1.4
                vy = (ny - 0.5) * 1.4
                vig = max(0.82, 1.0 - 0.16 * (vx * vx + vy * vy))
                r *= vig
                g *= vig
                b *= vig

            dith = (by_row[sx & 3] / 16.0 - 0.46875) * 0.9
            buf[pos] = max(0, min(255, int(r + 0.5 + dith)))
            buf[pos + 1] = max(0, min(255, int(g + 0.5 + dith)))
            buf[pos + 2] = max(0, min(255, int(b + 0.5 + dith)))
            pos += 3

    return Image.frombytes("RGB", (sw, sh), bytes(buf)).resize((w, h), Image.Resampling.BICUBIC)


def write_retroarch_assets(stage_comp: Path) -> None:
    """Generate RetroArch RGUI custom .cfg presets & 5-res XMB wallpapers for all 6 NeoRetro palettes."""
    sys.path.insert(0, str(COMP_SRC))
    from retroarch_theme_sync import RA_PALETTES, render_rgui_preset_text

    rgui_dir = stage_comp / "retroarch/rgui"
    rgui_dir.mkdir(parents=True, exist_ok=True)
    for (_mode, _accent), pal in RA_PALETTES.items():
        (rgui_dir / f"{pal['slug']}.cfg").write_text(render_rgui_preset_text(pal), encoding="utf-8")

    for rname in ALL_RESOLUTIONS:
        spec = SPECS[rname]
        xmb_rdir = stage_comp / "retroarch/xmb" / rname
        xmb_rdir.mkdir(parents=True, exist_ok=True)
        for (mode, _accent), pal in RA_PALETTES.items():
            im = _render_xmb_wallpaper(spec.w, spec.h, spec.scale_min, mode, pal)
            im.save(xmb_rdir / f"{pal['slug']}.png", optimize=True)


def build_companion_muxzip(out_muxzip: Path, templates_dir: Path, folder_cards_dir: Path,
                            supernova_out: Path | None = None) -> Path:
    stage = REPO_ROOT / "build/companion-stage"
    if stage.exists():
        shutil.rmtree(stage)

    task_dir = stage / "task/NeoRetro Tasks"
    init_dir = stage / "init"
    comp_dir = init_dir / "neoretro-companion"
    for d in (task_dir, comp_dir / "devices", comp_dir / "fonts"):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Task Toolkit scripts (read directly from companion/scripts/tasks/*.sh)
    for name in TASK_SCRIPT_NAMES:
        src = TASKS_SRC / name
        if not src.is_file():
            raise FileNotFoundError(f"Missing Companion task script: {src}")
        dst = task_dir / name
        shutil.copy2(src, dst)
        dst.chmod(0o755)

    # 2. Boot init launchers (read directly from companion/scripts/init/*.sh)
    for name in INIT_SCRIPT_NAMES:
        src = INIT_SRC / name
        if not src.is_file():
            raise FileNotFoundError(f"Missing Companion init script: {src}")
        dst = init_dir / name
        shutil.copy2(src, dst)
        dst.chmod(0o755)

    # 3. Companion Python & helper scripts
    shutil.copy2(COMP_SRC / "support-qr.png", comp_dir / "support-qr.png")
    shutil.copy2(TOOLS_DIR / "neoretro_coll_daemon.py", comp_dir / "neoretro_coll_daemon.py")
    for fname in COMPANION_PY_FILES:
        shutil.copy2(COMP_SRC / fname, comp_dir / fname)
    for sh_helper in COMPANION_SH_HELPERS:
        shutil.copy2(COMP_SRC / sh_helper, comp_dir / sh_helper)
        (comp_dir / sh_helper).chmod(0o755)
    for pyf in comp_dir.glob("*.py"):
        pyf.chmod(0o755)

    # 4. Studio handheld renders (quantized cleanly to ~35-55 KB each)
    dev_count = 0
    quant_used = ""
    for png in sorted(DEVICES_SRC.glob("*.png")):
        im = Image.open(png).convert("RGBA")
        im.thumbnail((384, 384), Image.Resampling.LANCZOS)
        try:
            q = im.quantize(colors=256, method=Image.Quantize.LIBIMAGEQUANT)
            quant_used = "LIBIMAGEQUANT"
        except ValueError:
            q = im.quantize(colors=256, method=Image.Quantize.FASTOCTREE)
            quant_used = "FASTOCTREE"
        q.save(comp_dir / "devices" / png.name, optimize=True)
        dev_count += 1
    print(f"  Quantized {dev_count} device renders via {quant_used}")

    # 5. Fonts + OFL.txt
    for fn in ("IBMPlexSans-Bold.ttf", "IBMPlexSans-SemiBold.ttf", "JetBrainsMono-Bold.ttf", "OFL.txt"):
        shutil.copy2(FONTS_SRC / fn, comp_dir / "fonts" / fn)

    # 6. Multi-res Variant B collection templates & folder cards
    shutil.copytree(templates_dir, comp_dir / "templates")
    shutil.copytree(folder_cards_dir, comp_dir / "folder-cards")

    # 7. Scrappy XML, Artie masks, Direction A v3 Carousel pedestals/consoles & RetroArch presets/wallpapers
    write_scrappy_and_artie_assets(comp_dir)
    write_carousel_assets(comp_dir)
    write_retroarch_assets(comp_dir)

    # 8. Default disabled config.env.default (never overwrites an existing user config.env on upgrades)
    (comp_dir / "config.env.default").write_text(
        "ENABLE_COLL_DAEMON=0\nENABLE_DAYNIGHT=0\nDAY_START=7\nNIGHT_START=20\n"
        "STEALTH_START=23\nSTEALTH_END=7\nNIGHT_RGB_MODE=\"stealth\"\n"
        "STEALTH_BRI=18\nDARK_BRI=45\nLIGHT_BRI=95\nWARMTH_SYNC=0\n"
        "THEME_DARK=\"NeoRetro Dark\"\nTHEME_LIGHT=\"NeoRetro Light\"\n"
        "DARK_ALT=\"Dark\"\nLIGHT_ALT=\"Light\"\nEXPLORE_MODE=\"list\"\n"
        "ENABLE_RA_THEME=0\n",
        encoding="utf-8",
    )

    pack_companion(stage, out_muxzip, supernova=False)
    if supernova_out is not None:
        pack_companion(stage, supernova_out, supernova=True)
    return out_muxzip


def pack_companion(stage: Path, out_muxzip: Path, *, supernova: bool) -> None:
    """Archive Manager unpacks either init or hook directly at the storage root."""
    out_muxzip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_muxzip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p in sorted(stage.rglob("*")):
            if p.is_file() and not p.is_symlink():
                rel = p.relative_to(stage).as_posix()
                data = p.read_bytes()
                if supernova:
                    if rel.startswith("init/"):
                        rel = "hook/startup/" + rel.removeprefix("init/")
                    if p.suffix == ".sh":
                        data = data.replace(b"/run/muos/storage/init/neoretro-companion-backup",
                                            b"/run/muos/storage/hook/neoretro-companion-backup")
                        data = data.replace(b"/run/muos/storage/init/", b"/run/muos/storage/hook/startup/")
                        data = data.replace(b"/opt/muos/frontend/murgb", b"/opt/muos/frontend/tool/murgb")
                zi = zipfile.ZipInfo(rel)
                zi.compress_type = zipfile.ZIP_DEFLATED
                mode = 0o755 if (p.suffix in (".sh", ".py")) else 0o644
                zi.external_attr = (stat.S_IFREG | mode) << 16
                zf.writestr(zi, data)

    sz_mb = out_muxzip.stat().st_size / (1024 * 1024)
    print(f"Packaged {out_muxzip} ({sz_mb:.2f} MB)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build NeoRetro-Companion.muxzip")
    ap.add_argument("--out", type=Path, default=REPO_ROOT / "dist/NeoRetro-Companion.muxzip")
    ap.add_argument("--supernova-out", type=Path, help="Also write a native muOS 2612 hook archive")
    ap.add_argument("--templates", type=Path, default=REPO_ROOT / "build/collection-templates")
    ap.add_argument("--folder-cards", type=Path, default=REPO_ROOT / "build/folder-cards")
    args = ap.parse_args()
    if args.supernova_out and args.supernova_out.resolve() == args.out.resolve():
        ap.error("Choose different output paths for init and hook archives")
    build_companion_muxzip(args.out, args.templates, args.folder_cards, args.supernova_out)


if __name__ == "__main__":
    main()
