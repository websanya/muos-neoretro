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
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

STORAGE = Path("/run/muos/storage")
CAT_ROOT = STORAGE / "info/catalogue"
SCREEN_W = Path("/opt/muos/device/config/screen/width")
SCREEN_H = Path("/opt/muos/device/config/screen/height")

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import nrv_state  # noqa: E402

BACKUP_ROOT = nrv_state.BK_DIR / "game-box"
TPL_ROOT = SCRIPT_DIR / "templates"
FONTS_DIR = SCRIPT_DIR / "fonts"
MAGICK = shutil.which("magick") or "/usr/bin/magick"
SIBLING_BOX_DIRS = ("box_dark", "box_light", "box_midnight", "box_daylight")
RIGHT_HALF_CACHE_NAME = "right_half_checked.json"
PROBE_BATCH_SIZE = 32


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


# Fullscreen legacy card canvases (v1/v2) and right-pane card canvases (v3) in pixels.
KNOWN_CANVASES = set(nrv_state.LEGACY_CANVASES)
KNOWN_CARD_CANVASES: dict[tuple[int, int], str] = dict(nrv_state.KNOWN_CARD_CANVASES)
# Exact NeoRetro card header-bar background RGBs (Dark & Light across v1.2.0 and v1.2.1+;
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
    w: int, h: int, res_name: str | None = None
) -> tuple[tuple[int, int, int, int], tuple[tuple[int, int, int], ...]]:
    """Return ((rx, ry, rw, rh), expected_hdr_rgb_list) for the right flat strip of `hdr_bar`."""
    colors: list[tuple[int, int, int]] = list(_NEORETRO_HDR_BGS)
    tdir = TPL_ROOT / (res_name or f"{w}x{h}")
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
    if not nrv_state.png_corners_transparent(p):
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


def is_right_pane_vitrine_card(p: Path) -> bool:
    """Structural fallback for untagged v3 right-pane NeoRetro cards (e.g. after PNG optimizer strips tEXt).

    Requires:
    1) Dimensions matching a known v3 right-pane canvas with an alpha channel,
    2) Transparent rounded top-left corner (`2x2+0+0` mean.a < 0.05), AND
    3) Flat, opaque strip inside the template local `hdr_bar` matching NeoRetro Dark/Light `hdr_bg`.
    """
    dim = nrv_state.read_png_dimensions(p)
    if dim is None or dim not in KNOWN_CARD_CANVASES:
        return False
    if not nrv_state.png_has_alpha(p):
        return False
    if not nrv_state.png_corners_transparent(p):
        return False
    w, h = dim
    res_name = KNOWN_CARD_CANVASES[dim]
    (rx, ry, rw, rh), expected_bgs = _template_hdr_probe(w, h, res_name=res_name)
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
                "2x2+0+0",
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
        corner_a = float(parts[5])
        if corner_a >= 0.05 or hdr_a < 0.98 or hdr_sd > 0.015:
            return False
        return any(
            max(abs(hr - er), abs(hg - eg), abs(hb_c - eb)) <= 6
            for er, eg, eb in expected_bgs
        )
    except (OSError, ValueError, subprocess.SubprocessError):
        return False


def is_already_framed(p: Path) -> bool:
    """True when `p` carries an `NRV_Card` tag or matches a v3 or legacy NeoRetro card fingerprint."""
    try:
        st = p.stat()
    except OSError:
        return False
    key = (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns)
    cached = _FRAMED_CACHE.get(key)
    if cached is not None:
        return cached
    res = (
        read_nrv_tag(p) is not None
        or nrv_state.classify_png_card(p) == "v3"
        or is_right_pane_vitrine_card(p)
        or is_fullscreen_vitrine_card(p)
    )
    _FRAMED_CACHE[key] = res
    return res


def is_legacy_card(p: Path, bk: Path | None = None) -> bool:
    """True when `p` is an older v1/v2 fullscreen NeoRetro card that can be migrated to v3."""
    if bk is not None:
        return read_nrv_tag(p) is not None and nrv_state.classify_png_card(p, backup_path=bk) == "legacy_migratable"
    tag = read_nrv_tag(p)
    if tag is not None:
        return tag.startswith("v1;") or tag.startswith("v2;") or tag in ("v1", "v2")
    return is_fullscreen_vitrine_card(p)


def needs_framing(p: Path, bk: Path) -> bool:
    tag = read_nrv_tag(p)
    if tag is not None:
        # Already on current v3 right-pane card format
        if tag.startswith("v3;") or tag == "v3":
            return False
        # Upgrade legacy v1/v2 fullscreen cards only when a true raw backup exists.
        return is_valid_png(bk) and not is_already_framed(bk)
    if nrv_state.classify_png_card(p) == "v3" or is_right_pane_vitrine_card(p):
        # Untagged but structurally a current v3 right-pane card (incl. Scrappy/Artie template output).
        return False
    if is_fullscreen_vitrine_card(p):
        # Untagged but structurally a legacy fullscreen NeoRetro card: reframe only from a true raw backup.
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
    card_ver = str(cm.get("card_version") or ("v3" if "card_h" in cm else "v2"))
    exp_cw = int(cm.get("card_w") or cm.get("w") or 0)
    exp_ch = int(cm.get("card_h") or cm.get("h") or 0)
    shell_dim = nrv_state.read_png_dimensions(shell_p)
    if exp_cw > 0 and exp_ch > 0 and shell_dim is not None and shell_dim != (exp_cw, exp_ch):
        return False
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
    hdr_mid_dy = ((hb[1] + hb[3]) // 2) - (int(cm["card_h"] if "card_h" in cm else cm["h"]) // 2)
    sans_f = str(FONTS_DIR / "IBMPlexSans-Bold.ttf")
    mono_f = str(FONTS_DIR / "JetBrainsMono-Bold.ttf")
    title = clean_title(raw_png.stem)[:28]

    tag_val = f"{card_ver};stage={st[0]},{st[1]},{sw},{sh}"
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



def _frame_variant(raw: Path, sys_name: str, mode: str, res: str, dest: Path) -> bool:
    with tempfile.TemporaryDirectory(prefix="nrv-frame-") as temp:
        generated = Path(temp) / "card.png"
        if not frame_one(raw, sys_name, mode, res, generated):
            return False
        return nrv_state.install_generated_art(generated, dest, CAT_ROOT, BACKUP_ROOT.parent)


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
                if not p.name.startswith(".")
                and not p.is_symlink()
                and nrv_state.classify_png_card(p, backup_path=bk_sys / p.name) in ("raw", "legacy_migratable")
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
        if bk.is_file() and nrv_state.is_untagged_png(raw_p) and is_already_framed(raw_p):
            continue
        if (bk.is_file() and nrv_state.is_untagged_png(bk) and nrv_state.is_untagged_png(raw_p)
                and nrv_state._art_hash(raw_p) != nrv_state._art_hash(bk)):
            nrv_state.preserve_legacy_backup(BACKUP_ROOT.parent, bk)
        if not bk.exists():
            # Never seed the backup with an already-framed card (rc7 corruption guard).
            if not is_already_framed(raw_p):
                with os.fdopen(os.open(raw_p, os.O_RDONLY | os.O_NOFOLLOW), "rb") as src:
                    nrv_state.atomic_write_bytes(bk, src.read(), verify=True)
        if not is_valid_png(bk) or is_already_framed(bk):
            # Backup missing or corrupted by rc7 (already framed): skip, never double-frame.
            print(f"Skip {raw_p.name}: backup missing or already framed", flush=True)
            continue
        ok_d = _frame_variant(bk, sys_name, "dark", res, (sys_dir / "box_dark") / raw_p.name)
        ok_l = _frame_variant(bk, sys_name, "light", res, (sys_dir / "box_light") / raw_p.name)
        active_src = (sys_dir / ("box_light" if is_light else "box_dark")) / raw_p.name
        if (ok_l if is_light else ok_d) and active_src.is_file() and not active_src.is_symlink():
            nrv_state.install_generated_art(active_src, raw_p, CAT_ROOT, BACKUP_ROOT.parent)
        if ok_d or ok_l:
            done += 1
        if idx == 1 or idx % 5 == 0 or idx == len(raws):
            print(f"{prefix}Framing {sys_name}: {idx}/{len(raws)}", flush=True)
    return (done, len(raws))


def list_legacy_systems_to_migrate() -> list[tuple[str, int]]:
    """Return sorted [(system_name, legacy_count), ...] for systems with v1/v2 cards that have raw backups."""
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
        if not (box.is_dir() and not box.is_symlink()):
            continue
        bk_sys = BACKUP_ROOT / d.name
        cnt = sum(
            1
            for p in box.glob("*.png")
            if not p.name.startswith(".")
            and is_valid_png(p)
            and is_legacy_card(p, bk_sys / p.name)
            and is_valid_png(bk_sys / p.name)
            and not is_already_framed(bk_sys / p.name)
        )
        if cnt > 0:
            out.append((d.name, cnt))
    return out


def migrate_legacy_system(sys_name: str, res: str, is_light: bool, prefix: str = "") -> tuple[int, int]:
    """Re-render ONLY legacy v1/v2 fullscreen NeoRetro cards from clean raw backups into v3 cards."""
    if not is_safe_name(sys_name) or sys_name in ("Folder", "Collection", "Application", "Archive"):
        raise ValueError(f"Invalid system name: {sys_name}")
    sys_dir = CAT_ROOT / sys_name
    box_dir = sys_dir / "box"
    bk_dir = BACKUP_ROOT / sys_name
    if sys_dir.is_symlink() or box_dir.is_symlink() or not box_dir.is_dir() or not bk_dir.is_dir():
        return (0, 0)
    targets = [
        p
        for p in sorted(box_dir.glob("*.png"))
        if not p.name.startswith(".")
        and is_valid_png(p)
        and is_legacy_card(p, bk_dir / p.name)
        and is_valid_png(bk_dir / p.name)
        and not is_already_framed(bk_dir / p.name)
    ]
    done = 0
    for idx, p in enumerate(targets, 1):
        bk = bk_dir / p.name
        ok_d = _frame_variant(bk, sys_name, "dark", res, (sys_dir / "box_dark") / p.name)
        ok_l = _frame_variant(bk, sys_name, "light", res, (sys_dir / "box_light") / p.name)
        active_ok = ok_l if is_light else ok_d
        active_src = (sys_dir / ("box_light" if is_light else "box_dark")) / p.name
        if active_ok and active_src.is_file() and not active_src.is_symlink():
            nrv_state.install_generated_art(active_src, p, CAT_ROOT, BACKUP_ROOT.parent)
        if ok_d or ok_l:
            done += 1
        if idx == 1 or idx % 5 == 0 or idx == len(targets):
            print(f"{prefix}Migrating {sys_name}: {idx}/{len(targets)}", flush=True)
    return (done, len(targets))


# --- right-half crop pass: legacy 640x480 / LEGACY_CANVASES -> v3 right-pane cards ---

_TRIM_BBOX_RE = re.compile(r"^(\d+)x(\d+)(.*)$")
_TRIM_NUM_RE = re.compile(r"[+-]?\d+")


def parse_trim_bbox(raw: str) -> tuple[int, int, int, int] | None:
    """Parse an ImageMagick `%@` trim geometry ('WxH+X+Y') into (w, h, x, y).

    ImageMagick 7 on muOS sometimes emits doubled separators ('310x390++324++47'),
    so offsets are collected with a signed-number scan instead of a strict split.
    Returns None for anything malformed.
    """
    m = _TRIM_BBOX_RE.match(raw.strip())
    if m is None:
        return None
    nums = _TRIM_NUM_RE.findall(m.group(3))
    if len(nums) != 2:
        return None
    return (int(m.group(1)), int(m.group(2)), int(nums[0]), int(nums[1]))


def is_right_half_bbox(w: int, h: int, bw: int, bh: int, bx: int, by: int) -> bool:
    """True only when a `%@` trim bbox sits strictly in the right half of a `w x h` canvas.

    Distinguishes covers whose art lives only in the right pane (losslessly croppable
    into a v3 right-pane card) from full-width legacy art (e.g. 480x480+160+0 or
    522x480+118+0 on a 640x480 canvas, which must stay untouched).
    """
    return (
        bx >= int(0.45 * w)
        and int(0.25 * w) <= bw <= int(0.56 * w)
        and bh >= int(0.40 * h)
        and bx + bw >= int(0.85 * w)
    )


def _is_right_half_candidate(p: Path) -> tuple[int, int] | None:
    """Return (w, h) for non-symlink, non-dot legacy-canvas PNGs that may hold right-half art.

    Requires LEGACY_CANVASES dimensions, an alpha channel, transparent top corners, and
    no `NRV_Card` v3 tag yet — already-cropped cards are never re-processed.
    """
    if p.is_symlink() or not p.is_file() or p.name.startswith("."):
        return None
    dim = nrv_state.read_png_dimensions(p)
    if dim is None or dim not in nrv_state.LEGACY_CANVASES:
        return None
    if not nrv_state.png_has_alpha(p) or not nrv_state.png_corners_transparent(p):
        return None
    tag = nrv_state.read_png_text(p, "NRV_Card")
    if tag is not None and (tag.startswith("v3;") or tag == "v3"):
        return None
    return dim


def load_right_half_checked(bk_root: Path | None = None) -> dict[str, list[int]]:
    """Load the checked cache: '<sys>/<subdir>/<name>' -> [st_size, st_mtime_ns]."""
    cache_p = (bk_root or BACKUP_ROOT) / RIGHT_HALF_CACHE_NAME
    if cache_p.is_symlink() or not cache_p.is_file():
        return {}
    try:
        data = json.loads(cache_p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    out: dict[str, list[int]] = {}
    if isinstance(data, dict):
        for key, rec in data.items():
            if isinstance(key, str) and isinstance(rec, list) and len(rec) == 2:
                try:
                    out[key] = [int(rec[0]), int(rec[1])]
                except (TypeError, ValueError):
                    continue
    return out


def save_right_half_checked(data: dict[str, list[int]], bk_root: Path | None = None) -> None:
    """Atomically persist the checked cache (a lost cache only re-probes; never raises)."""
    try:
        nrv_state.atomic_write_text(
            (bk_root or BACKUP_ROOT) / RIGHT_HALF_CACHE_NAME,
            json.dumps(data, indent=2, sort_keys=True) + "\n",
        )
    except OSError:
        pass


def _probe_trim_bbox_stdin(p: Path) -> tuple[int, int, int, int] | None:
    """Single-file `%@` probe over stdin ('png:-') — fallback when symlinks are refused."""
    try:
        res = subprocess.run(
            [MAGICK, "identify", "-format", "%wx%h|%@\n", "png:-"],
            input=p.read_bytes(),
            capture_output=True,
            timeout=60,
            check=False,
        )
        if res.returncode != 0:
            return None
        lines = res.stdout.decode("utf-8", errors="ignore").splitlines()
        if not lines:
            return None
        return parse_trim_bbox(lines[0].rsplit("|", 1)[-1].strip())
    except (OSError, subprocess.SubprocessError):
        return None


def _probe_trim_bboxes(paths: list[Path]) -> dict[Path, tuple[int, int, int, int] | None]:
    """Batch-probe `%f|%wx%h|%@` trim bboxes for `paths`, PROBE_BATCH_SIZE files per magick call.

    Sequential symlinks ('000.png'.. -> resolved targets) sidestep ImageMagick `[!]`/`@`/
    space filename parsing bugs; on symlink or subprocess failure the batch falls back to
    per-file stdin ('png:-') probing. ~600 process startups on H700 drop to ~19.
    """
    out: dict[Path, tuple[int, int, int, int] | None] = {}
    for i in range(0, len(paths), PROBE_BATCH_SIZE):
        batch = paths[i : i + PROBE_BATCH_SIZE]
        try:
            with tempfile.TemporaryDirectory(prefix="nrv_rh_") as tmpdir:
                troot = Path(tmpdir)
                links: list[Path] = []
                for idx, p in enumerate(batch):
                    link = troot / f"{idx:03d}.png"
                    os.symlink(str(p.resolve()), link)
                    links.append(link)
                res = subprocess.run(
                    [MAGICK, "identify", "-format", "%f|%wx%h|%@\n", *(str(link) for link in links)],
                    capture_output=True,
                    timeout=120,
                    check=False,
                )
                if res.returncode != 0:
                    raise subprocess.SubprocessError(f"magick identify rc={res.returncode}")
                by_name: dict[str, tuple[int, int, int, int] | None] = {}
                for raw_line in res.stdout.decode("utf-8", errors="ignore").splitlines():
                    parts = raw_line.split("|", 2)
                    if len(parts) == 3:
                        by_name[parts[0].strip()] = parse_trim_bbox(parts[2])
                for idx, p in enumerate(batch):
                    out[p] = by_name.get(f"{idx:03d}.png")
        except (OSError, subprocess.SubprocessError):
            for p in batch:
                out[p] = _probe_trim_bbox_stdin(p)
    return out


def _png_ihdr_size(data: bytes) -> tuple[int, int] | None:
    """Return (width, height) from a PNG byte string's IHDR chunk, or None when malformed."""
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", data[16:24])


def _crop_one_right_half(
    p: Path,
    bk: Path,
    w: int,
    h: int,
    bw: int,
    bh: int,
    bx: int,
    by: int,
    expected_size: int,
    expected_mtime_ns: int,
) -> bool:
    """Losslessly crop `p` to its right-half trim bbox, tag it v3, and swap it in atomically.

    Backs `p` up to `bk` once (a valid existing backup is never overwritten), re-stats `p`
    against the probe-time (size, mtime) so a raced replacement is never cropped, and runs
    magick fully over stdin/stdout ('png:-' in, 'png:-' out — zero temp paths through
    ImageMagick's `[!]` filename parser). The cropped bytes are IHDR-validated against
    (bw, bh) before atomically replacing `p` with fsync. No JPEG/resize.
    """
    try:
        if not nrv_state.is_safe_target(p) or not nrv_state.is_safe_target(bk):
            return False
        # TOCTOU guard: crop only the exact bytes the probe inspected.
        st = p.stat()
        if (st.st_size, st.st_mtime_ns) != (expected_size, expected_mtime_ns):
            return False
        raw_bytes = p.read_bytes()
        if not bk.exists() or not is_valid_png(bk):
            bk.parent.mkdir(parents=True, exist_ok=True)
            nrv_state.atomic_write_bytes(bk, raw_bytes)
        if not is_valid_png(bk):
            return False
        res = subprocess.run(
            [
                MAGICK,
                "png:-",
                "-crop",
                f"{bw}x{bh}+{bx}+{by}",
                "+repage",
                "-set",
                "NRV_Card",
                f"v3;cropped_from={w}x{h}",
                "png:-",
            ],
            input=raw_bytes,
            capture_output=True,
            timeout=120,
            check=False,
        )
        if res.returncode != 0:
            return False
        out_bytes = res.stdout
        if not out_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
            return False
        if _png_ihdr_size(out_bytes) != (bw, bh):
            return False
        nrv_state.atomic_write_bytes(p, out_bytes)
        return True
    except (OSError, ValueError, struct.error, subprocess.SubprocessError):
        return False


def crop_right_half_cards(
    cat_root: Path | None = None,
    bk_root: Path | None = None,
) -> tuple[int, int, int]:
    """Crop right-half Scrappy/Artie legacy-canvas covers into crisp v3 right-pane cards.

    Probes candidates in batches of PROBE_BATCH_SIZE with `magick identify %@`, losslessly
    crops the right-half ones (one-time raw backup + `NRV_Card=v3;cropped_from=WxH` tag),
    and records every probed non-right-half cover in right_half_checked.json so later runs
    and reconcile scans skip them with zero ImageMagick calls. Box backups land in
    `<bk>/<sys>/<name>`, sibling-dir backups in `<bk>/<sys>/<subdir>/<name>`.
    Returns (cropped, checked_non_right, errors).
    """
    root = cat_root or CAT_ROOT
    broot = bk_root or BACKUP_ROOT
    checked = load_right_half_checked(broot)
    cropped = 0
    checked_non_right = 0
    errors = 0
    dirty = False
    if not root.is_dir() or root.is_symlink():
        return (0, 0, 0)
    for d in sorted(root.iterdir()):
        if (
            d.is_symlink()
            or not d.is_dir()
            or not is_safe_name(d.name)
            or d.name in ("Folder", "Collection", "Application", "Archive")
        ):
            continue
        work: list[tuple[Path, str, str, tuple[int, int], int, int]] = []
        for sub in ("box",) + SIBLING_BOX_DIRS:
            bd = d / sub
            if bd.is_symlink() or not bd.is_dir():
                continue
            for p in sorted(bd.glob("*.png")):
                dim = _is_right_half_candidate(p)
                if dim is None or not nrv_state.is_safe_target(p):
                    continue
                key = f"{d.name}/{sub}/{p.name}"
                try:
                    st = p.stat()
                except OSError:
                    continue
                rec = checked.get(key)
                if (
                    isinstance(rec, list)
                    and len(rec) == 2
                    and rec[0] == st.st_size
                    and rec[1] == st.st_mtime_ns
                ):
                    continue
                work.append((p, sub, key, dim, st.st_size, st.st_mtime_ns))
        if not work:
            continue
        bboxes = _probe_trim_bboxes([item[0] for item in work])
        crop_jobs: list[tuple[Path, Path, tuple[int, int], tuple[int, int, int, int], int, int]] = []
        for (p, sub, key, dim, st_size, st_mtime) in work:
            bbox = bboxes.get(p)
            if bbox is None:
                # Failed probe (missing magick, timeout, error, or missing output line):
                # never cache a failure — count it and re-probe on the next run.
                errors += 1
                continue
            if is_right_half_bbox(dim[0], dim[1], *bbox):
                bk = broot / d.name / p.name if sub == "box" else broot / d.name / sub / p.name
                crop_jobs.append((p, bk, dim, bbox, st_size, st_mtime))
                continue
            checked[key] = [st_size, st_mtime]
            checked_non_right += 1
            dirty = True
        if not crop_jobs:
            continue
        n_jobs = len(crop_jobs)
        sys_done = 0
        print(f"Cropping right-half cards ({d.name}): 0/{n_jobs}", flush=True)
        with ThreadPoolExecutor(max_workers=min(4, os.cpu_count() or 2)) as ex:
            futures = [
                ex.submit(_crop_one_right_half, p, bk, dim[0], dim[1], *bbox, st_size, st_mtime)
                for (p, bk, dim, bbox, st_size, st_mtime) in crop_jobs
            ]
            for fut in as_completed(futures):
                if fut.result():
                    cropped += 1
                else:
                    errors += 1
                sys_done += 1
                print(f"Cropping right-half cards ({d.name}): {sys_done}/{n_jobs}", flush=True)
    if dirty:
        save_right_half_checked(checked, broot)
    return (cropped, checked_non_right, errors)


def main() -> None:
    nrv_state.cleanup_legacy_tasks()
    ap = argparse.ArgumentParser(description="NeoRetro Per-System Bulk Game Card Framer")
    ap.add_argument("--list", action="store_true", help="List catalogue systems containing raw PNGs")
    ap.add_argument("--system", default=None, help="Catalogue system folder name to frame")
    ap.add_argument("--all", action="store_true", dest="frame_all", help="Frame all listed systems in one pass")
    ap.add_argument(
        "--migrate-legacy",
        action="store_true",
        help="Upgrade legacy v1/v2 fullscreen cards to v3 right-pane cards from raw backups only",
    )
    args = ap.parse_args()

    if args.list:
        for sys_name, cnt in list_systems_to_frame():
            print(f"{sys_name}|{cnt}")
        return

    if args.migrate_legacy:
        systems = list_legacy_systems_to_migrate()
        res = detect_res()
        is_light = nrv_state.active_is_light()
        total_done = 0
        total_targets = 0
        rh_cropped = 0
        rh_checked_n = 0
        rh_errors = 0
        with nrv_state.inhibit_idle_sleep():
            # Serialize --migrate-legacy against concurrent Companion operations (M4).
            with nrv_state.companion_lock(nrv_state.BK_DIR / nrv_state.LOCK_NAME):
                for sidx, (sys_name, _cnt) in enumerate(systems, 1):
                    prefix = f"[{sidx}/{len(systems)}] "
                    try:
                        d, t = migrate_legacy_system(sys_name, res, is_light, prefix=prefix)
                        total_done += d
                        total_targets += t
                    except ValueError as exc:
                        print(f"{prefix}Skipping {sys_name}: {exc}", file=sys.stderr, flush=True)
                rh_cropped, rh_checked_n, rh_errors = crop_right_half_cards()
        print(
            f"Done: migrated {total_done}/{total_targets} legacy cards across {len(systems)} systems; "
            f"cropped {rh_cropped} right-half card(s), checked {rh_checked_n} non-right-half, "
            f"{rh_errors} error(s).",
            flush=True,
        )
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
