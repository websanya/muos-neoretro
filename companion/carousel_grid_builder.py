#!/usr/bin/env python3
"""NeoRetro Direction A v3 Horizontal Explore Carousel Builder & Mode Switcher (On-Device, Pure Stdlib + ImageMagick).

Supports all 3 Explore View Modes cleanly and reversibly:
  - list:     Classic 2-panel List + right Boxart Vitrine (gridmodecontent=0, muxplore_list wall + scheme)
  - hybrid:   Horizontal Console Carousel on root + fast Games List inside systems via .nogrid
  - carousel: Full Horizontal Carousel for both Consoles and Games (true-aspect boxart + paired _focused.png)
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
import time
from pathlib import Path

STORAGE = Path("/run/muos/storage")
CAT_ROOT = STORAGE / "info/catalogue"
THEME_ROOT = STORAGE / "theme"
BK_DIR = STORAGE / "backup/neoretro-companion"
NOGRID_MANIFEST = BK_DIR / "nogrid_manifest.txt"
GRID_CFG = Path("/opt/muos/config/visual/gridmodecontent")
BOXARTHIDE_CFG = Path("/opt/muos/config/visual/boxarthide")
BOXARTPLACEHOLDER_CFG = Path("/opt/muos/config/visual/boxartplaceholder")
CONTENT_INFO = Path("/opt/muos/share/info/content")
SCREEN_W = Path("/opt/muos/device/config/screen/width")
SCREEN_H = Path("/opt/muos/device/config/screen/height")

SCRIPT_DIR = Path(__file__).resolve().parent
CAROUSEL_ROOT = SCRIPT_DIR / "carousel"
CONSOLES_ROOT = SCRIPT_DIR / "consoles"
FONTS_DIR = SCRIPT_DIR / "fonts"
MAGICK = shutil.which("magick") or "/usr/bin/magick"

# Canonical folder/catalogue alias -> console art_id (`aid`)
ALIAS_TO_AID: dict[str, str] = {
    "fc": "fc", "nes": "fc", "famicom": "fc", "nintendonesfamicom": "fc", "nintendones": "fc",
    "sfc": "sfc", "snes": "sfc", "superfamicom": "sfc", "nintendosnessfc": "sfc", "supernintendo": "sfc",
    "gb": "gb", "gameboy": "gb", "nintendogameboy": "gb",
    "gbc": "gbc", "gameboycolor": "gbc", "nintendogameboycolor": "gbc",
    "gba": "gba", "gameboyadvance": "gba", "nintendogameboyadvance": "gba",
    "n64": "n64", "nintendo64": "n64", "nintendon64": "n64",
    "nds": "nds", "ds": "nds", "nintendods": "nds",
    "vb": "vb", "virtualboy": "vb", "nintendovirtualboy": "vb",
    "md": "md", "megadrive": "md", "genesis": "md", "segamegadrivegenesis": "md", "segagenesis": "md",
    "sms": "sms", "mastersystem": "sms", "segamastersystem": "sms",
    "gg": "gg", "gamegear": "gg", "segagamegear": "gg",
    "mdcd": "mdcd", "segacd": "mdcd", "megacd": "mdcd", "segamegacdsegacd": "mdcd",
    "sega32x": "sega32x", "32x": "sega32x",
    "saturn": "saturn", "segasaturn": "saturn",
    "dc": "dc", "dreamcast": "dc", "segadreamcast": "dc",
    "ps": "ps", "psx": "ps", "ps1": "ps", "playstation": "ps", "sonyplaystation": "ps",
    "psp": "psp", "sonyplaystationportable": "psp",
    "arcade": "arcade", "mame": "arcade", "cps1": "arcade", "cps2": "arcade", "cps3": "arcade",
    "fbneo": "fbneo", "fba": "fbneo", "finalburnneo": "fbneo",
    "neogeo": "neogeo", "snkneogeo": "neogeo",
    "ngp": "ngp", "ngpc": "ngp", "snkneogeopocketcolor": "ngp",
    "pce": "pce", "tg16": "pce", "pcengine": "pce", "necpcengine": "pce",
    "pcecd": "pcecd", "necpcenginecd": "pcecd",
    "wsc": "wsc", "ws": "wsc", "wonderswan": "wsc", "bandaiwonderswancolor": "wsc",
    "atari2600": "atari2600", "atari": "atari2600", "2600": "atari2600",
    "lynx": "lynx", "atarilynx": "lynx",
    "amiga": "amiga", "commodoreamiga": "amiga",
    "c64": "c64", "commodore64": "c64", "commodorec64": "c64",
    "doom": "doom", "prboom": "doom",
    "dos": "dos", "msdos": "dos", "dosbox": "dos",
    "scummvm": "scummvm",
    "pico8": "pico8",
    "ports": "ports", "portmaster": "ports", "externalports": "ports",
}

# Direction A v3 top pedestal tags: Generation/Bit + Release Year (zero name duplication!)
CONSOLE_TAGS: dict[str, str] = {
    "fc": "8-BIT  •  1983",
    "sfc": "16-BIT  •  1990",
    "gb": "8-BIT  •  1989",
    "gbc": "8-BIT  •  1998",
    "gba": "32-BIT  •  2001",
    "n64": "64-BIT  •  1996",
    "nds": "32-BIT  •  2004",
    "vb": "32-BIT  •  1995",
    "md": "16-BIT  •  1988",
    "sms": "8-BIT  •  1985",
    "gg": "8-BIT  •  1990",
    "mdcd": "16-BIT CD  •  1991",
    "sega32x": "32-BIT  •  1994",
    "saturn": "32-BIT  •  1994",
    "dc": "128-BIT  •  1998",
    "ps": "32-BIT  •  1994",
    "psp": "32-BIT  •  2004",
    "arcade": "ARCADE  •  COIN-OP",
    "fbneo": "ARCADE  •  FBNEO",
    "neogeo": "16-BIT  •  1990",
    "ngp": "16-BIT  •  1999",
    "pce": "8-BIT  •  1987",
    "pcecd": "CD-ROM  •  1988",
    "wsc": "16-BIT  •  2000",
    "atari2600": "8-BIT  •  1977",
    "lynx": "16-BIT  •  1989",
    "amiga": "16-BIT  •  1985",
    "c64": "8-BIT  •  1982",
    "doom": "ID TECH 1  •  1993",
    "dos": "IBM PC  •  DOS",
    "scummvm": "POINT & CLICK",
    "pico8": "FANTASY  •  2015",
    "ports": "NATIVE  •  PORTS",
}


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


def norm(s: str) -> str:
    s = re.sub(r"^\d+[_\-\s.]+", "", s.strip())
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def resolve_aid(folder_name: str, catalogue_sys: str = "") -> str | None:
    for raw in (catalogue_sys, folder_name):
        if not raw:
            continue
        k = norm(raw)
        if k in ALIAS_TO_AID:
            return ALIAS_TO_AID[k]
    return None


def detect_res() -> str:
    try:
        cand = f"{SCREEN_W.read_text().strip()}x{SCREEN_H.read_text().strip()}"
        if (CAROUSEL_ROOT / cand).is_dir():
            return cand
    except OSError:
        return "640x480"
    return "640x480"


def active_is_light() -> bool:
    try:
        return "light" in Path("/opt/muos/config/theme/active").read_text(encoding="utf-8").lower()
    except OSError:
        return False


def read_nrv_stage(p: Path) -> tuple[int, int, int, int] | None:
    """If `p` is a NeoRetro framed card (`NRV_Card` PNG tEXt chunk), return its (x, y, w, h) art stage."""
    if p.is_symlink() or not p.is_file():
        return None
    try:
        with p.open("rb") as fp:
            if fp.read(8) != b"\x89PNG\r\n\x1a\n":
                return None
            while True:
                hdr = fp.read(8)
                if len(hdr) < 8:
                    break
                length, ctype = struct.unpack(">I4s", hdr)
                if ctype == b"tEXt" and length <= 4096:
                    data = fp.read(length)
                    fp.read(4)
                    if data.startswith(b"NRV_Card\x00"):
                        txt = data.split(b"\x00", 1)[1].decode("utf-8", errors="ignore")
                        m = re.search(r"stage=(\d+),(\d+),(\d+),(\d+)", txt)
                        if m:
                            return tuple(int(v) for v in m.groups())
                        return (338, 100, 276, 250)
                elif ctype in (b"IDAT", b"IEND"):
                    break
                else:
                    fp.seek(length + 4, 1)
    except (OSError, struct.error):
        return None
    return None


def has_nrv_tag(p: Path) -> bool:
    return read_nrv_stage(p) is not None


def esc(s: str) -> str:
    s = re.sub(r"[\x00-\x1f\x7f]+", " ", s)
    if s.startswith("@"):
        s = " " + s
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("%", "%%")


def atomic_magick(cmd: list[str], out_png: Path) -> bool:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".nrvcar_", suffix=".png", dir=str(out_png.parent))
    os.close(fd)
    tmp_p = Path(tmp)
    try:
        subprocess.run(cmd + [f"png:{tmp_p}"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        os.replace(tmp_p, out_png)
        return True
    except subprocess.CalledProcessError:
        tmp_p.unlink(missing_ok=True)
        return False


def render_tile(
    art_png: Path,
    tag: str,
    mode: str,
    res: str,
    focused: bool,
    is_game: bool,
    out_png: Path,
) -> bool:
    """Render one Direction A v3 tile (<name>.png or <name>_focused.png) via ImageMagick."""
    if not is_valid_png(art_png):
        return False
    cdir = CAROUSEL_ROOT / res
    cm = json.loads((cdir / "metrics.json").read_text(encoding="utf-8"))
    cw, ch = int(cm["cell_w"]), int(cm["cell_h"])
    pw, ph = int(cm["ped_w"]), int(cm["ped_h"])
    pm = int(cm["ped_margin"])
    sc = float(cm["scale_min"])
    is_light = (mode == "light")
    mono_f = str(FONTS_DIR / "JetBrainsMono-Bold.ttf")
    accent = "#A63D36" if is_light else "#E27996"

    nrv_stage = read_nrv_stage(art_png) if is_game else None

    if focused:
        ped_png = cdir / f"pedestal_{mode}.png"
        art_w = round(pw * (0.80 if is_game else 0.84))
        art_h = round(ph * (0.70 if is_game else 0.66))
        art_dy = round(8 * sc)
        tag_y = pm + max(13, round(15 * sc))
        tag_pt = max(10, round(11 * sc))

        art_ops = [f"png:{art_png}"]
        if nrv_stage:
            sx, sy, sw, sh = nrv_stage
            inset = 10
            art_ops += ["-crop", f"{max(16, sw - 2 * inset)}x{max(16, sh - 2 * inset)}+{sx + inset}+{sy + inset}", "+repage"]
        if is_game:
            art_ops += ["-fuzz", "8%", "-trim", "+repage"]
        art_ops += ["-filter", "Lanczos", "-resize", f"{art_w}x{art_h}"]

        cmd = [
            MAGICK, f"png:{ped_png}",
            "-font", mono_f, "-pointsize", str(tag_pt), "-fill", accent,
            "-gravity", "North", "-annotate", f"+0+{tag_y}", esc(tag[:24]),
            "(", *art_ops,
            "(", "+clone", "-background", "#272038" if is_light else "#000000",
            "-shadow", f"{'30x4+2+4' if is_light else '65x7+0+6'}", ")",
            "+swap", "-background", "none", "-layers", "merge", "+repage", ")",
            "-gravity", "Center", "-geometry", f"+0+{art_dy}", "-composite",
            "-define", "png:compression-level=3",
        ]
    else:
        # Unfocused side neighbor: ~35% smaller, pastel-lifted on Light / 0.56-dimmed on Dark!
        art_w = round(cw * (0.58 if is_game else 0.62))
        art_h = round(ch * (0.50 if is_game else 0.48))
        art_ops = [f"png:{art_png}"]
        if nrv_stage:
            sx, sy, sw, sh = nrv_stage
            inset = 10
            art_ops += ["-crop", f"{max(16, sw - 2 * inset)}x{max(16, sh - 2 * inset)}+{sx + inset}+{sy + inset}", "+repage"]
        if is_game:
            art_ops += ["-fuzz", "8%", "-trim", "+repage"]
        art_ops += ["-filter", "Lanczos", "-resize", f"{art_w}x{art_h}"]
        if is_light:
            # High-key pastel lift toward warm archival paper #FCF8F0 (zero murky brown!)
            art_ops += [
                "-modulate", "100,78,100",
                "-fill", "#FCF8F0", "-colorize", "40%",
                "-channel", "A", "-evaluate", "multiply", "0.90", "+channel",
            ]
        else:
            art_ops += ["-channel", "A", "-evaluate", "multiply", "0.56", "+channel"]

        cmd = [
            MAGICK, "-size", f"{cw}x{ch}", "xc:none",
            "(", *art_ops, ")",
            "-gravity", "Center", "-composite",
            "-define", "png:compression-level=3",
        ]

    return atomic_magick(cmd, out_png)


def discover_console_folders() -> dict[str, str]:
    """Return mapping of ROM/catalogue folder name -> aid."""
    matched: dict[str, str] = {}
    if CONTENT_INFO.is_dir():
        for d in CONTENT_INFO.iterdir():
            if d.is_symlink() or not d.is_dir() or not is_safe_name(d.name):
                continue
            cfg = d / "core.cfg"
            if cfg.is_file() and not cfg.is_symlink():
                lines = [ln.strip() for ln in cfg.read_text(encoding="utf-8", errors="ignore").splitlines()]
                cat_sys = lines[1] if len(lines) >= 2 else ""
                aid = resolve_aid(d.name, cat_sys)
                if aid:
                    matched[d.name] = aid
                    if cat_sys and is_safe_name(cat_sys):
                        matched[cat_sys] = aid
    for rom_root in (Path("/mnt/mmc/ROMS"), Path("/mnt/sdcard/ROMS")):
        if not rom_root.is_dir():
            continue
        for d in rom_root.iterdir():
            if d.is_symlink() or not d.is_dir() or not is_safe_name(d.name):
                continue
            aid = resolve_aid(d.name)
            if aid and d.name not in matched:
                matched[d.name] = aid
    return matched


def build_console_grids(res: str, force: bool = False) -> int:
    matched = discover_console_folders()
    if not matched:
        return 0
    folder_cat = CAT_ROOT / "Folder"
    is_light = active_is_light()
    built = 0

    # Render once per unique aid, then copy to every matching folder name (fast!)
    unique_aids = sorted(set(matched.values()))
    cache: dict[tuple[str, str, bool], Path] = {}

    with tempfile.TemporaryDirectory(prefix="nrv_cgrid_") as td:
        td_p = Path(td)
        for idx, aid in enumerate(unique_aids, 1):
            src = CONSOLES_ROOT / f"{aid}.png"
            if not is_valid_png(src):
                continue
            tag = CONSOLE_TAGS.get(aid, aid.upper())
            for mode in ("dark", "light"):
                for foc in (False, True):
                    suf = "_focused" if foc else ""
                    out_tmp = td_p / f"{aid}_{mode}{suf}.png"
                    if render_tile(src, tag, mode, res, foc, False, out_tmp):
                        cache[(aid, mode, foc)] = out_tmp
            if idx == 1 or idx % 3 == 0 or idx == len(unique_aids):
                print(f"Building console carousel art: {idx}/{len(unique_aids)}", flush=True)

        for mode, sub in (("dark", "grid_dark"), ("light", "grid_light")):
            dst_dirs = [folder_cat / sub]
            if (mode == "light" and is_light) or (mode == "dark" and not is_light):
                dst_dirs.append(folder_cat / "grid")
            for dd in dst_dirs:
                dd.mkdir(parents=True, exist_ok=True)
                dd_resolved = dd.resolve()
                for fname, aid in matched.items():
                    if not is_safe_name(fname):
                        continue
                    for foc in (False, True):
                        src_tmp = cache.get((aid, mode, foc))
                        if not src_tmp:
                            continue
                        suf = "_focused" if foc else ""
                        dst = dd / f"{fname}{suf}.png"
                        if dst.is_symlink() or not dst.resolve().is_relative_to(dd_resolved):
                            continue
                        if dst.exists() and not force and dd.name == "grid":
                            # Back up pre-existing user grid art once
                            bk = BK_DIR / "Folder/grid" / dst.name
                            if not bk.exists() and not bk.is_symlink():
                                bk.parent.mkdir(parents=True, exist_ok=True)
                                shutil.copy2(dst, bk)
                        shutil.copy2(src_tmp, dst)
                        built += 1
    return built


def build_game_grids(res: str, target_sys: str | None = None, force: bool = False) -> int:
    if not CAT_ROOT.is_dir():
        return 0
    if target_sys is not None and not is_safe_name(target_sys):
        return 0
    is_light = active_is_light()
    systems = []
    for d in sorted(CAT_ROOT.iterdir()):
        if (
            d.is_symlink()
            or not d.is_dir()
            or not is_safe_name(d.name)
            or d.name in ("Folder", "Collection", "Application", "Archive")
        ):
            continue
        if target_sys and d.name != target_sys:
            continue
        box = d / "box"
        if box.is_dir() and not box.is_symlink():
            systems.append(d)

    total_built = 0
    for sdir in systems:
        sname = sdir.name
        box_dir = sdir / "box"
        bk_raw_dir = BK_DIR / "game-box" / sname
        # Prefer raw unframed backup covers if the user previously ran Frame System Boxart!
        raw_sources: list[Path] = []
        for bp in sorted(box_dir.glob("*.png")):
            if bp.name.startswith(".") or not is_valid_png(bp):
                continue
            raw_cand = bk_raw_dir / bp.name
            if is_valid_png(raw_cand):
                raw_sources.append(raw_cand)
            else:
                raw_sources.append(bp)
        if not raw_sources:
            continue

        aid = resolve_aid(sname) or ""
        short_tag = (aid.upper() if aid else sname.upper())[:20]
        gd_dir = sdir / "grid_dark"
        gl_dir = sdir / "grid_light"
        act_dir = sdir / "grid"
        for d_out in (gd_dir, gl_dir, act_dir):
            d_out.mkdir(parents=True, exist_ok=True)

        print(f"Building {sname} carousel ({len(raw_sources)} games)...", flush=True)
        for idx, src in enumerate(raw_sources, 1):
            stem = src.stem
            if not is_safe_name(stem):
                continue
            for mode, out_dir in (("dark", gd_dir), ("light", gl_dir)):
                p_norm = out_dir / f"{stem}.png"
                p_foc = out_dir / f"{stem}_focused.png"
                if (force or not p_norm.is_file()) and not p_norm.is_symlink():
                    render_tile(src, short_tag, mode, res, False, True, p_norm)
                if (force or not p_foc.is_file()) and not p_foc.is_symlink():
                    render_tile(src, short_tag, mode, res, True, True, p_foc)
            src_act = gl_dir if is_light else gd_dir
            for suf in ("", "_focused"):
                sp = src_act / f"{stem}{suf}.png"
                dst_act = act_dir / sp.name
                if sp.is_file() and not sp.is_symlink() and not dst_act.is_symlink():
                    shutil.copy2(sp, dst_act)
            total_built += 1
            if idx == 1 or idx % 5 == 0 or idx == len(raw_sources):
                print(f"{sname}: {idx}/{len(raw_sources)}", flush=True)
    return total_built


# (folder inside <theme>/<res>, active file, List source, Carousel source)
EXPLORE_LAYOUT_FILES = (
    ("image/wall", "muxplore.png", "muxplore_list.png", "muxplore_carousel.png"),
    ("scheme", "muxplore.ini", "muxplore_list.ini", "muxplore_carousel.ini"),
)


def swap_explore_layout(carousel: bool) -> None:
    """Copy the List or Carousel Explore wall and scheme over the active muxplore files.

    The themes ship muxplore.ini as a List, so the carousel [grid] only turns on here,
    together with its wall. Older themes without muxplore_*.ini keep their scheme as is.
    """
    for tname in ("NeoRetro Dark", "NeoRetro Light", "active"):
        tdir = THEME_ROOT / tname
        if not tdir.is_dir():
            continue
        for res_dir in tdir.iterdir():
            if res_dir.is_symlink() or not res_dir.is_dir():
                continue
            for sub, active_name, list_name, carousel_name in EXPLORE_LAYOUT_FILES:
                sub_dir = res_dir / sub
                if sub_dir.is_symlink() or not sub_dir.is_dir():
                    continue
                src = sub_dir / (carousel_name if carousel else list_name)
                dst = sub_dir / active_name
                if src.is_file() and not src.is_symlink() and not dst.is_symlink():
                    # muOS 2606.0 theme_cache_load() caches parsed .ini files by st_mtime
                    # (common/display/theme.c:981). Archive members share a fixed 1980 mtime
                    # and exFAT rounds mtime to 2s, so copyfile + strictly advance mtime by >=2s.
                    try:
                        prev_mtime = int(dst.stat().st_mtime) if dst.exists() else 0
                    except OSError:
                        prev_mtime = 0
                    shutil.copyfile(src, dst)
                    new_mtime = max(int(time.time()), prev_mtime + 2)
                    try:
                        os.utime(dst, (new_mtime, new_mtime))
                    except OSError:
                        pass


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".nrvtmp_", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fp:
            fp.write(text)
        os.replace(tmp, path)
    except OSError:
        Path(tmp).unlink(missing_ok=True)
        raise


def manage_nogrid(enable_hybrid: bool) -> None:
    BK_DIR.mkdir(parents=True, exist_ok=True)
    allowed_roots = {Path("/mnt/mmc/ROMS").resolve(), Path("/mnt/sdcard/ROMS").resolve()}
    # Remove any NeoRetro-managed .nogrid markers first (strict containment + no-symlink)
    if NOGRID_MANIFEST.is_file() and not NOGRID_MANIFEST.is_symlink():
        for ln in NOGRID_MANIFEST.read_text(encoding="utf-8", errors="ignore").splitlines():
            raw = ln.strip()
            if not raw:
                continue
            p = Path(raw)
            if p.name != ".nogrid" or p.is_symlink() or p.parent.is_symlink():
                continue
            try:
                parent_res = p.parent.resolve()
                if parent_res.parent not in allowed_roots:
                    continue
                if p.is_file():
                    p.unlink()
            except OSError as exc:
                print(f"Skipping .nogrid removal for {p}: {exc}", file=sys.stderr)
        NOGRID_MANIFEST.unlink(missing_ok=True)

    if not enable_hybrid:
        return

    created: list[str] = []
    for rom_root in (Path("/mnt/mmc/ROMS"), Path("/mnt/sdcard/ROMS")):
        if rom_root.is_symlink() or not rom_root.is_dir():
            continue
        for d in sorted(rom_root.iterdir()):
            if d.is_symlink() or not d.is_dir() or not is_safe_name(d.name):
                continue
            ng = d / ".nogrid"
            if not ng.exists() and not ng.is_symlink():
                try:
                    ng.write_text("", encoding="utf-8")
                    created.append(str(ng))
                except OSError as exc:
                    print(f"Skipping .nogrid create in {d}: {exc}", file=sys.stderr)
    if created:
        _atomic_write_text(NOGRID_MANIFEST, "\n".join(created) + "\n")


def apply_mode(mode: str, skip_games: bool = False, force: bool = False) -> None:
    BK_DIR.mkdir(parents=True, exist_ok=True)
    if GRID_CFG.is_file() and not GRID_CFG.is_symlink() and not (BK_DIR / "gridmodecontent.orig").is_file():
        shutil.copy2(GRID_CFG, BK_DIR / "gridmodecontent.orig")

    if mode in ("hybrid", "carousel"):
        # muOS 2606.0 draws Folder box art over the carousel unless visual/boxarthide == 1 (muxshare.c:1571),
        # and when boxarthide == 1 + boxartplaceholder == 1, apply_box_blank_or_fallback() draws
        # image/none_box.png over the carousel after returning from a system list (muxplore.c:922, muxshare.c:1184).
        for cfg_path, bk_name, target_val in (
            (BOXARTHIDE_CFG, "boxarthide.orig", "1"),
            (BOXARTPLACEHOLDER_CFG, "boxartplaceholder.orig", "0"),
        ):
            bk_file = BK_DIR / bk_name
            if (
                cfg_path.is_file()
                and not cfg_path.is_symlink()
                and not bk_file.exists()
                and not bk_file.is_symlink()
            ):
                shutil.copy2(cfg_path, bk_file)
            if not cfg_path.is_symlink() and cfg_path.parent.is_dir():
                _atomic_write_text(cfg_path, target_val)

    res = detect_res()
    if mode == "list":
        if not GRID_CFG.is_symlink() and GRID_CFG.parent.is_dir():
            _atomic_write_text(GRID_CFG, "0")
        bk_ph = BK_DIR / "boxartplaceholder.orig"
        if bk_ph.is_file() and not bk_ph.is_symlink() and not BOXARTPLACEHOLDER_CFG.is_symlink() and BOXARTPLACEHOLDER_CFG.parent.is_dir():
            orig_ph = bk_ph.read_text(encoding="utf-8", errors="ignore").strip()
            if orig_ph.isdigit():
                _atomic_write_text(BOXARTPLACEHOLDER_CFG, orig_ph)
                bk_ph.unlink(missing_ok=True)
        manage_nogrid(False)
        swap_explore_layout(False)
        print("Explore View Mode: List (Classic Dual-Pane)", flush=True)
    elif mode == "hybrid":
        if not GRID_CFG.is_symlink() and GRID_CFG.parent.is_dir():
            _atomic_write_text(GRID_CFG, "1")
        swap_explore_layout(True)
        manage_nogrid(True)
        build_console_grids(res, force=force)
        print("Explore View Mode: Hybrid (Consoles Carousel + Games List)", flush=True)
    elif mode == "carousel":
        if not GRID_CFG.is_symlink() and GRID_CFG.parent.is_dir():
            _atomic_write_text(GRID_CFG, "1")
        swap_explore_layout(True)
        manage_nogrid(False)
        build_console_grids(res, force=force)
        if not skip_games:
            build_game_grids(res, force=force)
        print("Explore View Mode: Full Carousel (Consoles + Games)", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="NeoRetro Direction A v3 Explore Carousel Builder")
    ap.add_argument("--mode", choices=["list", "hybrid", "carousel"], default=None)
    ap.add_argument("--consoles-only", action="store_true")
    ap.add_argument("--games", action="store_true")
    ap.add_argument("--system", default=None)
    ap.add_argument(
        "--wall-only", choices=["list", "carousel"], default=None, help="swap the Explore wall and scheme only"
    )
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if args.wall_only:
        swap_explore_layout(args.wall_only == "carousel")
        return

    res = detect_res()
    if args.mode:
        apply_mode(args.mode, skip_games=args.consoles_only, force=args.force)
    elif args.games:
        build_game_grids(res, target_sys=args.system, force=args.force)
    elif args.consoles_only:
        build_console_grids(res, force=args.force)


if __name__ == "__main__":
    main()
