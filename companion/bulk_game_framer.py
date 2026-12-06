#!/usr/bin/env python3
"""NeoRetro Optional On-Device Bulk Game Card Framer (Per-System, Pure Stdlib + ImageMagick).

Frames existing raw Scrappy / Artie / Boxart Buddy game covers inside a chosen system's
`MUOS/info/catalogue/<System>/box/` into crisp NeoRetro Dark & Light game cards.
Skips any PNG already tagged with `NRV_Card`, and backs up raw covers before framing.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

STORAGE = Path("/run/muos/storage")
CAT_ROOT = STORAGE / "info/catalogue"
BACKUP_ROOT = STORAGE / "backup/neoretro-companion/game-box"
SCREEN_W = Path("/opt/muos/device/config/screen/width")
SCREEN_H = Path("/opt/muos/device/config/screen/height")

SCRIPT_DIR = Path(__file__).resolve().parent
TPL_ROOT = SCRIPT_DIR / "templates"
FONTS_DIR = SCRIPT_DIR / "fonts"
MAGICK = shutil.which("magick") or "/usr/bin/magick"


def detect_res() -> str:
    try:
        cand = f"{SCREEN_W.read_text().strip()}x{SCREEN_H.read_text().strip()}"
        if (TPL_ROOT / cand).is_dir():
            return cand
    except Exception:
        pass
    return "640x480"


def has_nrv_tag(p: Path) -> bool:
    try:
        with p.open("rb") as fp:
            if fp.read(8) != b"\x89PNG\r\n\x1a\n":
                return False
            while True:
                hdr = fp.read(8)
                if len(hdr) < 8:
                    break
                length, ctype = struct.unpack(">I4s", hdr)
                if ctype == b"tEXt" and length <= 4096:
                    data = fp.read(length)
                    fp.read(4)
                    if data.startswith(b"NRV_Card\x00"):
                        return True
                elif ctype in (b"IDAT", b"IEND"):
                    break
                else:
                    fp.seek(length + 4, 1)
    except Exception:
        pass
    return False


def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("%", "%%")


def clean_title(stem: str) -> str:
    t = re.sub(r"\s*[\(\[][^\)\]]*[\)\]]", "", stem).strip()
    return t or stem


def frame_one(raw_png: Path, sys_name: str, mode: str, res: str, out_png: Path) -> bool:
    tdir = TPL_ROOT / res
    cm = json.loads((tdir / "metrics.json").read_text(encoding="utf-8"))
    th = cm["themes"][mode]
    shell_p = tdir / f"shell_{mode}.png"
    sc = float(cm["scale_min"])
    hb = cm["hdr_bar"]
    st = cm["stage"]
    sw, sh = cm["stage_w"], cm["stage_h"]
    pad = max(10, round(12 * sc))
    cw, ch = sw - 2 * pad, sh - 2 * pad
    hdr_bg = th.get("hdr_bg", "#2D264C" if mode == "dark" else "#E5DAC6")
    hdr_fg = th.get("hdr_fg", "#F6F1E6" if mode == "dark" else "#241D2E")
    stripe_acc = th.get("accent", "#E27996" if mode == "dark" else "#A84B42")
    stage_bd = th.get("stage_bd_hex", "#41386B" if mode == "dark" else "#C9BA9F")
    stripe_w = max(4, round(4 * sc))
    hdr_mid_dy = ((hb[1] + hb[3]) // 2) - (int(cm["h"]) // 2)
    sans_f = str(FONTS_DIR / "IBMPlexSans-Bold.ttf")
    mono_f = str(FONTS_DIR / "JetBrainsMono-Bold.ttf")
    title = clean_title(raw_png.stem)[:28]

    cmd = [
        MAGICK, str(shell_p),
        "-fill", hdr_bg, "-stroke", "none",
        "-draw", f"roundrectangle {hb[0]},{hb[1]} {hb[2]},{hb[3]} {cm['hdr_bar_r']},{cm['hdr_bar_r']}",
        "-fill", stripe_acc,
        "-draw", f"roundrectangle {hb[0]},{hb[1]} {hb[0] + stripe_w},{hb[3]} 3,3",
        "-font", mono_f, "-pointsize", str(cm["font_hdr"]), "-fill", hdr_fg,
        "-gravity", "West",
        "-annotate", f"+{hb[0] + stripe_w + max(8, round(9 * sc))}{hdr_mid_dy:+d}",
        esc(sys_name.upper()[:28]),
        "-gravity", "NorthWest",
        "-fill", "none", "-stroke", stage_bd, "-strokewidth", "2",
        "-draw", f"roundrectangle {st[0]},{st[1]} {st[2]},{st[3]} {cm['stage_r']},{cm['stage_r']}",
        "-stroke", "none",
        "(", str(raw_png), "-trim", "+repage", "-filter", "Triangle", "-resize", f"{cw}x{ch}", ")",
        "-gravity", "NorthWest",
        "-geometry", f"+{st[0] + pad}+{st[1] + pad}",
        "-composite",
        "-font", sans_f, "-pointsize", str(cm["font_title"]), "-fill", th["ink"],
        "-annotate", f"+{cm['text_x']}+{cm['line1_y']}", esc(title),
        "-font", mono_f, "-pointsize", str(cm["font_mono"]), "-fill", th["muted"],
        "-annotate", f"+{cm['text_x']}+{cm['line2_y']}", esc(sys_name[:32]),
        "-set", "NRV_Card", f"v1;stage={st[0]},{st[1]},{sw},{sh}",
        "-define", "png:compression-level=2",
    ]
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".nrvg_", suffix=".png", dir=str(out_png.parent))
    os.close(fd)
    tmp_p = Path(tmp)
    try:
        subprocess.run(cmd + [str(tmp_p)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        os.replace(tmp_p, out_png)
        return True
    except subprocess.CalledProcessError:
        tmp_p.unlink(missing_ok=True)
        return False


def main() -> None:
    ap = argparse.ArgumentParser(description="NeoRetro Per-System Bulk Game Card Framer")
    ap.add_argument("--list", action="store_true", help="List catalogue systems containing raw PNGs")
    ap.add_argument("--system", default=None, help="Catalogue system folder name to frame")
    args = ap.parse_args()

    if args.list:
        if CAT_ROOT.is_dir():
            for d in sorted(CAT_ROOT.iterdir()):
                if d.is_dir() and d.name not in ("Folder", "Collection", "Application", "Archive") and (d / "box").is_dir():
                    cnt = sum(1 for p in (d / "box").glob("*.png") if not p.name.startswith(".") and not has_nrv_tag(p))
                    if cnt > 0:
                        print(f"{d.name}|{cnt}")
        return

    if not args.system:
        sys.exit(0)

    sys_dir = CAT_ROOT / args.system
    box_dir = sys_dir / "box"
    if not box_dir.is_dir():
        sys.exit(1)

    res = detect_res()
    is_light = False
    try:
        is_light = "light" in Path("/opt/muos/config/theme/active").read_text().lower()
    except Exception:
        pass

    raws = [p for p in sorted(box_dir.glob("*.png")) if not p.name.startswith(".") and not has_nrv_tag(p)]
    print(f"Framing {len(raws)} covers in {args.system} ({res})...", flush=True)
    bk_dir = BACKUP_ROOT / args.system
    bk_dir.mkdir(parents=True, exist_ok=True)

    done = 0
    for idx, raw_p in enumerate(raws, 1):
        bk = bk_dir / raw_p.name
        if not bk.exists():
            shutil.copy2(raw_p, bk)
        ok_d = frame_one(bk, args.system, "dark", res, (sys_dir / "box_dark") / raw_p.name)
        ok_l = frame_one(bk, args.system, "light", res, (sys_dir / "box_light") / raw_p.name)
        active_src = (sys_dir / ("box_light" if is_light else "box_dark")) / raw_p.name
        if active_src.is_file():
            shutil.copy2(active_src, raw_p)
        if ok_d or ok_l:
            done += 1
        if idx == 1 or idx % 5 == 0 or idx == len(raws):
            print(f"Framing {args.system}: {idx}/{len(raws)}", flush=True)
    print(f"Done: framed {done}/{len(raws)} covers for {args.system}.", flush=True)


if __name__ == "__main__":
    main()
