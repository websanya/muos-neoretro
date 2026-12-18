#!/usr/bin/env python3
"""NeoRetro Optional On-Device Bulk Game Card Framer (Per-System, Pure Stdlib + ImageMagick).

Frames existing raw Scrappy / Artie / Boxart Buddy game covers inside a chosen system's
`MUOS/info/catalogue/<System>/box/` into crisp NeoRetro Dark & Light game cards.
Skips PNGs that are already framed (`NRV_Card` tag or structural fullscreen-card probe),
and backs up raw covers before framing — never a card inside a card (issue #10).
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
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import nrv_state  # noqa: E402

TPL_ROOT = SCRIPT_DIR / "templates"
FONTS_DIR = SCRIPT_DIR / "fonts"
MAGICK = shutil.which("magick") or "/usr/bin/magick"


def is_safe_name(name: str) -> bool:
    return (
        bool(name)
        and name not in (".", "..")
        and not name.startswith((".", "-"))
        and "/" not in name
        and "\\" not in name
        and "\x00" not in name
        and "|" not in name
        and "\n" not in name
        and "\r" not in name
    )


def is_valid_png(p: Path) -> bool:
    if p.is_symlink() or not p.is_file():
        return False
    try:
        with p.open("rb") as fp:
            return fp.read(8) == b"\x89PNG\r\n\x1a\n"
    except OSError:
        return False


def detect_res() -> str:
    try:
        cand = f"{SCREEN_W.read_text().strip()}x{SCREEN_H.read_text().strip()}"
        if (TPL_ROOT / cand).is_dir():
            return cand
    except OSError:
        return "640x480"
    return "640x480"


def read_nrv_tag(p: Path) -> str | None:
    return nrv_state.read_png_text(p, "NRV_Card")


def has_nrv_tag(p: Path) -> bool:
    return read_nrv_tag(p) is not None


# Fullscreen card canvases shipped by the NeoRetro templates (w, h) in pixels.
KNOWN_CANVASES = {(640, 480), (720, 480), (720, 720), (1024, 768), (1280, 720)}
# Exact NeoRetro card header-bar background RGBs (Dark & Light across v1.2.0 and v1.2.1;
# intentionally excludes near-white so pure white artwork cannot false-positive).
_NEORETRO_HDR_BGS: tuple[tuple[int, int, int], ...] = (
    (0x2D, 0x26, 0x4C),  # Dark hdr_bg
    (0xEA, 0xE2, 0xD3),  # Light v1.2.0 hdr_bg
    (0xE6, 0xDD, 0xCE),  # Light v1.2.1 hdr_bar
)
_FRAMED_CACHE: dict[tuple[int, int, int, int], bool] = {}


def _hex_to_rgb(hx: str) -> tuple[int, int, int] | None:
    s = hx.strip().lstrip("#")
    if len(s) != 6:
        return None
    try:
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    except ValueError:
        return None


def _template_hdr_probe(
    w: int, h: int
) -> tuple[tuple[int, int, int, int], tuple[tuple[int, int, int], ...]]:
    """Return ((rx, ry, rw, rh), expected_hdr_rgb_list) for the right flat strip of `hdr_bar`."""
    colors: list[tuple[int, int, int]] = list(_NEORETRO_HDR_BGS)
    tdir = TPL_ROOT / f"{w}x{h}"
    mp = tdir / "metrics.json"
    rx, ry, rw, rh = round(w * 0.80), round(h * 0.11), max(16, round(w * 0.14)), max(8, round(h * 0.03))
    try:
        cm = json.loads(mp.read_text(encoding="utf-8"))
        hb = cm.get("hdr_bar")
        hr = int(cm.get("hdr_bar_r", 4))
        if isinstance(hb, list) and len(hb) == 4:
            x0, y0, x1, y1 = int(hb[0]), int(hb[1]), int(hb[2]), int(hb[3])
            inset = hr + 2
            rx = max(x0 + inset, x1 - max(24, (x1 - x0) // 4) - inset)
            rw = max(8, (x1 - inset) - rx)
            ry = min(y1 - 2, y0 + 2)
            rh = max(4, (y1 - 2) - ry)
        for th in (cm.get("themes") or {}).values():
            if isinstance(th, dict) and isinstance(th.get("hdr_bg"), str):
                rgb = _hex_to_rgb(th["hdr_bg"])
                if rgb and rgb not in colors:
                    colors.append(rgb)
    except (OSError, ValueError, TypeError):
        pass
    return ((rx, ry, rw, rh), tuple(colors))


def is_fullscreen_vitrine_card(p: Path) -> bool:
    """Template-specific structural fallback for NeoRetro cards that lost their `NRV_Card` tag.

    Requires BOTH:
    1) A known fullscreen canvas with alpha channel AND near-zero alpha on the left third, AND
    2) A flat, opaque rectangle inside the template `hdr_bar` (mean.a >= 0.98, stddev <= 0.015)
       matching an exact NeoRetro Dark/Light `hdr_bg` colour within +/-6 RGB (avoiding false
       positives on raw Scrappy/Artie fullscreen covers, including white/off-white art).
    """
    dim = nrv_state.read_png_dimensions(p)
    if dim is None or dim not in KNOWN_CANVASES:
        return False
    if not nrv_state.png_has_alpha(p):
        return False
    w, h = dim
    x = max(8, w // 20)
    y = h // 5
    cw = max(1, w // 3)
    ch = max(1, h * 3 // 5)
    (rx, ry, rw, rh), expected_bgs = _template_hdr_probe(w, h)
    try:
        raw_bytes = p.read_bytes()
        out = subprocess.check_output(
            [
                MAGICK,
                "png:-",
                "(",
                "+clone",
                "-crop",
                f"{rw}x{rh}+{rx}+{ry}",
                "+repage",
                "-format",
                (
                    "%[fx:mean.a] %[fx:standard_deviation] "
                    "%[fx:round(255*mean.r)] %[fx:round(255*mean.g)] %[fx:round(255*mean.b)] "
                ),
                "-write",
                "info:",
                "+delete",
                ")",
                "-crop",
                f"{cw}x{ch}+{x}+{y}",
                "+repage",
                "-format",
                "%[fx:mean.a]",
                "info:",
            ],
            input=raw_bytes,
            stderr=subprocess.DEVNULL,
            timeout=15,
        )
        parts = out.decode("ascii", errors="ignore").split()
        if len(parts) < 6:
            return False
        hdr_a = float(parts[0])
        hdr_sd = float(parts[1])
        hr = int(round(float(parts[2])))
        hg = int(round(float(parts[3])))
        hb_c = int(round(float(parts[4])))
        left_a = float(parts[5])
        if left_a >= 0.02 or hdr_a < 0.98 or hdr_sd > 0.015:
            return False
        return any(
            max(abs(hr - er), abs(hg - eg), abs(hb_c - eb)) <= 6
            for er, eg, eb in expected_bgs
        )
    except (OSError, ValueError, subprocess.SubprocessError):
        return False


def is_already_framed(p: Path) -> bool:
    """True when `p` carries an `NRV_Card` tag or matches the NeoRetro card fingerprint."""
    try:
        st = p.stat()
    except OSError:
        return False
    key = (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns)
    cached = _FRAMED_CACHE.get(key)
    if cached is not None:
        return cached
    res = read_nrv_tag(p) is not None or is_fullscreen_vitrine_card(p)
    _FRAMED_CACHE[key] = res
    return res


def needs_framing(p: Path, bk: Path) -> bool:
    tag = read_nrv_tag(p)
    if tag is not None:
        # Upgrade legacy v1 (NorthWest-aligned) cards only when a true raw backup exists.
        if not tag.startswith("v1;"):
            return False
        return is_valid_png(bk) and not is_already_framed(bk)
    if is_fullscreen_vitrine_card(p):
        # Untagged but structurally a NeoRetro card: reframe only from a true raw backup.
        return is_valid_png(bk) and not is_already_framed(bk)
    return True


def esc(s: str) -> str:
    s = re.sub(r"[\x00-\x1f\x7f]+", " ", s)
    if s.startswith("@"):
        s = " " + s
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("%", "%%")


def clean_title(stem: str) -> str:
    t = re.sub(r"\s*[\(\[][^\)\]]*[\)\]]", "", stem).strip()
    return t or stem


def frame_one(raw_png: Path, sys_name: str, mode: str, res: str, out_png: Path) -> bool:
    if not is_valid_png(raw_png):
        return False
    if is_already_framed(raw_png):
        # Never frame a card inside a card (issue #10): the input must be a raw cover.
        return False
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
    hdr_bg = th.get("hdr_bg", "#2D264C" if mode == "dark" else "#EAE2D3")
    hdr_fg = th.get("hdr_fg", "#F6F1E6" if mode == "dark" else "#241D2E")
    stripe_acc = th.get("accent", "#E27996" if mode == "dark" else "#8F3B33")
    stage_bd = th.get("stage_bd_hex", "#6E63A6" if mode == "dark" else "#8C7D68")
    stripe_w = max(4, round(4 * sc))
    hdr_mid_dy = ((hb[1] + hb[3]) // 2) - (int(cm["h"]) // 2)
    sans_f = str(FONTS_DIR / "IBMPlexSans-Bold.ttf")
    mono_f = str(FONTS_DIR / "JetBrainsMono-Bold.ttf")
    title = clean_title(raw_png.stem)[:28]

    tag_val = f"v2;stage={st[0]},{st[1]},{sw},{sh}"
    cmd = [
        MAGICK, f"png:{shell_p}",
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
        "(",
        f"png:{raw_png}",
        "-trim",
        "+repage",
        "-filter",
        "Triangle",
        "-resize",
        f"{cw}x{ch}",
        "-background",
        "none",
        "-gravity",
        "Center",
        "-extent",
        f"{cw}x{ch}",
        ")",
        "-gravity", "NorthWest",
        "-geometry", f"+{st[0] + pad}+{st[1] + pad}",
        "-composite",
        "-font", sans_f, "-pointsize", str(cm["font_title"]), "-fill", th["ink"],
        "-annotate", f"+{cm['text_x']}+{cm['line1_y']}", esc(title),
        "-font", mono_f, "-pointsize", str(cm["font_mono"]), "-fill", th["muted"],
        "-annotate", f"+{cm['text_x']}+{cm['line2_y']}", esc(sys_name[:32]),
        "-set", "NRV_Card", tag_val,
        "-define", "png:compression-level=2",
    ]
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".nrvg_", suffix=".png", dir=str(out_png.parent))
    os.close(fd)
    tmp_p = Path(tmp)
    try:
        subprocess.run(cmd + [f"png:{tmp_p}"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        # Guarantee the `NRV_Card` chunk right after IHDR regardless of the ImageMagick
        # version: some builds write `-set` text chunks after IDAT, where tag readers miss them.
        nrv_state.inject_png_text(tmp_p, "NRV_Card", tag_val)
        os.replace(tmp_p, out_png)
        return True
    except (subprocess.CalledProcessError, OSError, ValueError, struct.error, IndexError):
        return False
    finally:
        tmp_p.unlink(missing_ok=True)


def list_systems_to_frame() -> list[tuple[str, int]]:
    """Return sorted [(system_name, unframed_count), ...] for catalogue systems needing framing."""
    out: list[tuple[str, int]] = []
    if not CAT_ROOT.is_dir():
        return out
    for d in sorted(CAT_ROOT.iterdir()):
        if (
            d.is_symlink()
            or not d.is_dir()
            or not is_safe_name(d.name)
            or d.name in ("Folder", "Collection", "Application", "Archive")
        ):
            continue
        box = d / "box"
        if box.is_dir() and not box.is_symlink():
            bk_sys = BACKUP_ROOT / d.name
            cnt = sum(
                1
                for p in box.glob("*.png")
                if not p.name.startswith(".") and is_valid_png(p) and needs_framing(p, bk_sys / p.name)
            )
            if cnt > 0:
                out.append((d.name, cnt))
    return out


def frame_system(sys_name: str, res: str, is_light: bool, prefix: str = "") -> tuple[int, int]:
    """Frame all unframed covers for `sys_name`; returns (done_count, total_count)."""
    if not is_safe_name(sys_name) or sys_name in ("Folder", "Collection", "Application", "Archive"):
        raise ValueError(f"Invalid system name: {sys_name}")

    cat_resolved = CAT_ROOT.resolve()
    sys_dir = CAT_ROOT / sys_name
    if sys_dir.is_symlink() or not sys_dir.resolve().is_relative_to(cat_resolved):
        raise ValueError(f"Refusing unsafe system directory: {sys_dir}")
    box_dir = sys_dir / "box"
    if box_dir.is_symlink() or not box_dir.is_dir():
        raise ValueError(f"Missing box directory: {box_dir}")

    bk_dir = BACKUP_ROOT / sys_name
    if bk_dir.is_symlink() or not bk_dir.resolve().is_relative_to(BACKUP_ROOT.resolve()):
        raise ValueError(f"Refusing unsafe backup directory: {bk_dir}")
    bk_dir.mkdir(parents=True, exist_ok=True)

    raws = [
        p
        for p in sorted(box_dir.glob("*.png"))
        if not p.name.startswith(".") and is_valid_png(p) and needs_framing(p, bk_dir / p.name)
    ]
    print(f"{prefix}Framing {len(raws)} covers in {sys_name} ({res})...", flush=True)

    done = 0
    for idx, raw_p in enumerate(raws, 1):
        bk = bk_dir / raw_p.name
        if bk.is_symlink() or raw_p.is_symlink():
            continue
        if not bk.exists():
            # Never seed the backup with an already-framed card (rc7 corruption guard).
            if not is_already_framed(raw_p):
                shutil.copy2(raw_p, bk)
        if not is_valid_png(bk) or is_already_framed(bk):
            # Backup missing or corrupted by rc7 (already framed): skip, never double-frame.
            print(f"Skip {raw_p.name}: backup missing or already framed", flush=True)
            continue
        ok_d = frame_one(bk, sys_name, "dark", res, (sys_dir / "box_dark") / raw_p.name)
        ok_l = frame_one(bk, sys_name, "light", res, (sys_dir / "box_light") / raw_p.name)
        active_src = (sys_dir / ("box_light" if is_light else "box_dark")) / raw_p.name
        if active_src.is_file() and not active_src.is_symlink():
            shutil.copy2(active_src, raw_p)
        if ok_d or ok_l:
            done += 1
        if idx == 1 or idx % 5 == 0 or idx == len(raws):
            print(f"{prefix}Framing {sys_name}: {idx}/{len(raws)}", flush=True)
    return (done, len(raws))


def main() -> None:
    ap = argparse.ArgumentParser(description="NeoRetro Per-System Bulk Game Card Framer")
    ap.add_argument("--list", action="store_true", help="List catalogue systems containing raw PNGs")
    ap.add_argument("--system", default=None, help="Catalogue system folder name to frame")
    ap.add_argument("--all", action="store_true", dest="frame_all", help="Frame all listed systems in one pass")
    args = ap.parse_args()

    if args.list:
        for sys_name, cnt in list_systems_to_frame():
            print(f"{sys_name}|{cnt}")
        return

    if args.frame_all:
        systems = list_systems_to_frame()
        if not systems:
            print("Done: no unframed covers found.", flush=True)
            return
        res = detect_res()
        is_light = nrv_state.active_is_light()
        total_done = 0
        total_raws = 0
        with nrv_state.inhibit_idle_sleep():
            for sidx, (sys_name, _cnt) in enumerate(systems, 1):
                prefix = f"[{sidx}/{len(systems)}] "
                try:
                    d, t = frame_system(sys_name, res, is_light, prefix=prefix)
                    total_done += d
                    total_raws += t
                except ValueError as exc:
                    print(f"{prefix}Skipping {sys_name}: {exc}", file=sys.stderr, flush=True)
        print(f"Done: framed {total_done}/{total_raws} covers across {len(systems)} systems.", flush=True)
        return

    if not args.system:
        sys.exit(0)

    res = detect_res()
    is_light = nrv_state.active_is_light()
    try:
        with nrv_state.inhibit_idle_sleep():
            done, total = frame_system(args.system, res, is_light)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
    print(f"Done: framed {done}/{total} covers for {args.system}.", flush=True)


if __name__ == "__main__":
    main()
