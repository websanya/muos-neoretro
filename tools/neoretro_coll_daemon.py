#!/usr/bin/env python3
"""NeoRetro Live Collection Artwork Daemon for muOS 2606.0 Andromeda+.

Zero external Python dependencies (pure Python 3.11 stdlib + Linux ctypes inotify
+ on-device ImageMagick `/usr/bin/magick`).

Features:
  - 0.0% idle CPU via blocking kernel inotify + select() watching MUOS/info/collection
  - Multi-resolution aware: auto-reads screen size from /opt/muos/device/config/screen/
    (supports 640x480, 720x480, 720x720, 1024x768, 1280x720)
  - Variant B layout: 270px collage stage aligned 1-to-1 with game cards + clean
    2-line footer + right-aligned game count pill badge
  - Respects optional `<Collection>.neoretro.json` customizations (`title`, `subtitle`,
    `accent`, `layout`, `pinned_games[]`) created by `1. NeoRetro - Setup & Menu`
  - 2-stage smart cover detection (PNG tEXt `NRV_Card` chunk + structural alpha probe)
    so raw Scrappy / Artie / Boxart Buddy covers AND full NeoRetro cards both render crisply
  - Safe single-theme (Dark-only / Light-only) and dual-theme Day/Night awareness
  - Pauses automatically while RetroArch / Pickles / emulators are running
"""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import os
import re
import select
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

STORAGE = Path("/run/muos/storage")
COLL_DIR = STORAGE / "info/collection"
CAT_ROOT = STORAGE / "info/catalogue"
CONTENT_INFO = Path("/opt/muos/share/info/content")
THEME_ACTIVE_FILE = Path("/opt/muos/config/theme/active")
SCREEN_W_FILE = Path("/opt/muos/device/config/screen/width")
SCREEN_H_FILE = Path("/opt/muos/device/config/screen/height")

SCRIPT_DIR = Path(__file__).resolve().parent
TPL_ROOT = SCRIPT_DIR / "templates"
FONTS_DIR = SCRIPT_DIR / "fonts"
CONFIG_FILE = SCRIPT_DIR / "config.env"
STATE_FILE = SCRIPT_DIR / "state.json"
MAGICK = shutil.which("magick") or "/usr/bin/magick"

KNOWN_CANVASES = {(640, 480), (720, 480), (720, 720), (1024, 768), (1280, 720)}
KNOWN_CARD_CANVASES: dict[tuple[int, int], str] = {
    (300, 372): "640x480",
    (338, 372): "720x480",
    (338, 580): "720x720",
    (481, 598): "1024x768",
    (601, 570): "1280x720",
}
SUPPORTED_RES = ("640x480", "720x480", "720x720", "1024x768", "1280x720")

FALLBACK_SYS_CAT = {
    "FC": "Nintendo NES - Famicom",
    "NES": "Nintendo NES - Famicom",
    "SFC": "Nintendo SNES - SFC",
    "SNES": "Nintendo SNES - SFC",
    "GB": "Nintendo Game Boy",
    "GBC": "Nintendo Game Boy Color",
    "GBA": "Nintendo Game Boy Advance",
    "N64": "Nintendo N64",
    "NDS": "Nintendo DS",
    "VB": "Nintendo Virtual Boy",
    "MD": "Sega Mega Drive - Genesis",
    "GENESIS": "Sega Mega Drive - Genesis",
    "SMS": "Sega Master System",
    "GG": "Sega Game Gear",
    "MDCD": "Sega Mega CD - Sega CD",
    "SEGA32X": "Sega 32X",
    "SATURN": "Sega Saturn",
    "DC": "Sega Dreamcast",
    "PS": "Sony PlayStation",
    "PSX": "Sony PlayStation",
    "PSP": "Sony PlayStation Portable",
    "ARCADE": "Arcade",
    "FBNEO": "Arcade",
    "NEOGEO": "SNK Neo Geo",
    "NEOCD": "SNK Neo Geo CD",
    "NEO CD": "SNK Neo Geo CD",
    "NEOGEOCD": "SNK Neo Geo CD",
    "NGP": "SNK Neo Geo Pocket - Color",
    "NGPC": "SNK Neo Geo Pocket - Color",
    "PCE": "NEC PC Engine",
    "PCECD": "NEC PC Engine CD",
    "WSC": "Bandai WonderSwan - Color",
    "DOOM": "DOOM",
    "DOS": "DOS",
    "PORTS": "External - Ports",
    "PICO8": "PICO-8",
    "SCUMMVM": "ScummVM",
    "ATARI2600": "Atari 2600",
    "A2600": "Atari 2600",
    "A5200": "Atari 5200",
    "A7800": "Atari 7800",
    "A800": "Atari 8-bit Family",
    "LYNX": "Atari Lynx",
    "AMIGA": "Commodore Amiga",
    "C64": "Commodore C64",
    "FDS": "Nintendo Famicom Disk System",
    "GW": "Nintendo Game & Watch",
    "POKEMINI": "Nintendo Pokemon Mini",
    "SG1000": "SEGA SG-1000",
    "NAOMI": "SEGA Naomi",
    "ATOMISWAVE": "Atomiswave",
    "3DO": "Panasonic 3DO",
    "INTV": "Mattel Intellivision",
    "COLECO": "ColecoVision",
    "VECTREX": "GCE Vectrex",
    "MSX": "MSX Computer",
    "MSX2": "MSX2 Computer",
    "SPECTRUM": "ZX Spectrum",
    "CPC": "Amstrad CPC",
    "X68000": "Sharp X68000",
    "TIC80": "TIC-80 Tiny Computer",
    "J2ME": "Java J2ME-Platform",
    "OPENBOR": "OpenBOR",
    "EASYRPG": "EasyRPG",
    "JAGUAR": "Atari Jaguar",
    "CDI": "Philips CD-i",
    "CHANNELF": "Fairchild ChannelF",
    "ODYSSEY2": "Magnavox Odyssey - Videopac",
    "SCV": "Epoch Super Cassette Vision",
    "SUPERVISION": "Watara Supervision",
    "MEGADUCK": "Mega Duck / Cougar Boy",
    "TIGER": "Tiger Electronics Handheld",
    "GC": "Nintendo Gamecube",
    "WII": "Nintendo Wii",
    "MACINTOSH": "Apple Macintosh",
    "MINIVMAC": "Apple Macintosh",
    "PLUS4": "Commodore Plus/4",
    "BK": "Elektronika BK",
    "ENTERPRISE": "Enterprise 128",
    "EP128": "Enterprise 128",
    "X1": "Sharp X1",
    "THOMSON": "Thomson MO/TO",
    "THEODORE": "Thomson MO/TO",
    "PALM": "Palm OS",
    "PALMOS": "Palm OS",
    "2048": "2048",
    "CANNONBALL": "Cannonball",
    "OUTRUN": "Cannonball",
    "GAMEMUSIC": "Game Music",
    "CHIPTUNE": "Game Music",
    "GME": "Game Music",
    "IPTV": "Internet TV/Radio",
    "LOWRESNX": "LowRes NX",
    "MICROW8": "MicroW8",
    "UW8": "MicroW8",
    "OPENLARA": "OpenLara",
    "TOMBRAIDER": "OpenLara",
    "PUZZLESCRIPT": "PuzzleScript",
    "SUPERMARIOWAR": "Super Mario War",
    "SUPERBROSWAR": "Super Mario War",
    "WASM4": "WASM-4",
    "ZELDACLASSIC": "Zelda Classic",
    "ZELDAC": "Zelda Classic",
}

SYS_BADGE = {
    "Nintendo NES - Famicom": "FC",
    "Nintendo SNES - SFC": "SFC",
    "Nintendo Game Boy": "GB",
    "Nintendo Game Boy Color": "GBC",
    "Nintendo Game Boy Advance": "GBA",
    "Nintendo N64": "N64",
    "Nintendo DS": "NDS",
    "Sega Mega Drive - Genesis": "MD",
    "Sega Master System": "SMS",
    "Sega Game Gear": "GG",
    "Sega Dreamcast": "DC",
    "Sony PlayStation": "PS1",
    "Sony PlayStation Portable": "PSP",
    "Arcade": "ARC",
    "SNK Neo Geo": "NEO",
    "SNK Neo Geo CD": "NEOCD",
    "NEC PC Engine": "PCE",
    "External - Ports": "PORTS",
    "PICO-8": "PICO-8",
    "Nintendo Famicom Disk System": "FDS",
    "Nintendo Game & Watch": "G&W",
    "Nintendo Pokemon Mini": "MINI",
    "SEGA SG-1000": "SG",
    "SEGA Naomi": "NAOMI",
    "Atomiswave": "AW",
    "Panasonic 3DO": "3DO",
    "Mattel Intellivision": "INTV",
    "ColecoVision": "CV",
    "GCE Vectrex": "VEC",
    "MSX Computer": "MSX",
    "MSX2 Computer": "MSX2",
    "ZX Spectrum": "ZX",
    "Amstrad CPC": "CPC",
    "Sharp X68000": "X68K",
    "TIC-80 Tiny Computer": "TIC80",
    "Java J2ME-Platform": "J2ME",
    "OpenBOR": "BOR",
    "EasyRPG": "RPG",
    "Atari Jaguar": "JAG",
    "Philips CD-i": "CDI",
    "Fairchild ChannelF": "CHF",
    "Magnavox Odyssey - Videopac": "O2",
    "Epoch Super Cassette Vision": "SCV",
    "Watara Supervision": "SV",
    "Mega Duck / Cougar Boy": "DUCK",
    "Tiger Electronics Handheld": "LCD",
    "Nintendo Gamecube": "GC",
    "Nintendo Wii": "WII",
    "Apple Macintosh": "MAC",
    "Commodore Plus/4": "P4",
    "Elektronika BK": "BK",
    "Enterprise 128": "EP128",
    "Sharp X1": "X1",
    "Thomson MO/TO": "MOTO",
    "Palm OS": "PALM",
    "2048": "2048",
    "Cannonball": "OUTRN",
    "Game Music": "GME",
    "Internet TV/Radio": "IPTV",
    "LowRes NX": "LRNX",
    "MicroW8": "UW8",
    "OpenLara": "LARA",
    "PuzzleScript": "PZSC",
    "Super Mario War": "SMW",
    "WASM-4": "WASM4",
    "Zelda Classic": "ZC",
}

IN_CREATE = 0x00000100
IN_DELETE = 0x00000200
IN_DELETE_SELF = 0x00000400
IN_MOVE_SELF = 0x00000800
IN_CLOSE_WRITE = 0x00000008
IN_MOVED_FROM = 0x00000040
IN_MOVED_TO = 0x00000080
IN_IGNORED = 0x00008000
IN_ISDIR = 0x40000000
WATCH_MASK = (
    IN_CREATE
    | IN_DELETE
    | IN_DELETE_SELF
    | IN_MOVE_SELF
    | IN_CLOSE_WRITE
    | IN_MOVED_FROM
    | IN_MOVED_TO
)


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


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".nrvstate_", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fp:
            fp.write(text)
        os.replace(tmp, path)
    except OSError:
        Path(tmp).unlink(missing_ok=True)
        raise


def log(msg: str) -> None:
    ts = time.strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)


def detect_resolution() -> str:
    env_res = os.environ.get("NEORETRO_RES", "").strip()
    if env_res in SUPPORTED_RES:
        return env_res
    try:
        w = int(SCREEN_W_FILE.read_text(encoding="utf-8").strip())
        h = int(SCREEN_H_FILE.read_text(encoding="utf-8").strip())
        cand = f"{w}x{h}"
        if cand in SUPPORTED_RES:
            return cand
    except (OSError, ValueError):
        pass
    fbset_bin = shutil.which("fbset") or "/sbin/fbset"
    if Path(fbset_bin).is_file():
        try:
            out = subprocess.check_output([fbset_bin], text=True, stderr=subprocess.DEVNULL)
            m = re.search(r"geometry\s+(\d+)\s+(\d+)", out)
            if m:
                cand = f"{m.group(1)}x{m.group(2)}"
                if cand in SUPPORTED_RES:
                    return cand
        except (OSError, subprocess.SubprocessError):
            pass
    return "640x480"


def load_config_env() -> dict[str, str]:
    cfg: dict[str, str] = {}
    if CONFIG_FILE.is_file() and not CONFIG_FILE.is_symlink():
        for ln in CONFIG_FILE.read_text(encoding="utf-8", errors="ignore").splitlines():
            ln = ln.strip()
            if ln and not ln.startswith("#") and "=" in ln:
                k, v = ln.split("=", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
    return cfg


def active_theme_mode() -> str:
    try:
        raw_name = THEME_ACTIVE_FILE.read_text(encoding="utf-8").strip()
        name = raw_name.lower()
        if is_safe_name(raw_name):
            marker = STORAGE / "theme" / raw_name / ".neoretro.json"
            if marker.is_file() and not marker.is_symlink():
                data = json.loads(marker.read_text(encoding="utf-8"))
                v = data.get("variant", "") if isinstance(data, dict) else ""
                if v in ("dark", "light"):
                    return v
        if "light" in name or "daylight" in name:
            return "light"
    except (OSError, ValueError, json.JSONDecodeError):
        return "dark"
    return "dark"


def installed_modes() -> list[str]:
    cfg = load_config_env()
    m = cfg.get("THEME_MODES", "").strip().lower()
    if m == "dark":
        return ["dark"]
    if m == "light":
        return ["light"]
    # Auto-probe theme directory for NeoRetro variants
    found: set[str] = set()
    theme_root = STORAGE / "theme"
    if theme_root.is_dir():
        for d in theme_root.iterdir():
            if d.is_symlink() or not d.is_dir():
                continue
            mk = d / ".neoretro.json"
            if mk.is_file() and not mk.is_symlink():
                try:
                    data = json.loads(mk.read_text(encoding="utf-8"))
                    v = data.get("variant") if isinstance(data, dict) else None
                    if v in ("dark", "light"):
                        found.add(v)
                except (OSError, ValueError, json.JSONDecodeError):
                    continue
    if found:
        act = active_theme_mode()
        return sorted(found, key=lambda x: 0 if x == act else 1)
    act = active_theme_mode()
    return [act, "light" if act == "dark" else "dark"]


def is_game_running() -> bool:
    procs = {"retroarch", "muxretro", "ppsspp", "drastic", "flycast", "scummvm", "pico8_64", "love"}
    proc_root = Path("/proc")
    if not proc_root.is_dir():
        return False
    for entry in proc_root.iterdir():
        if not entry.name.isdigit():
            continue
        try:
            comm = (entry / "comm").read_text(encoding="utf-8", errors="ignore").strip()
            if comm in procs:
                return True
        except OSError:
            continue
    return False


def wait_until_idle(max_wait: int = 120) -> None:
    waited = 0
    while is_game_running() and waited < max_wait:
        time.sleep(2)
        waited += 2


def resolve_font(kind: str) -> str:
    cands = (
        [FONTS_DIR / "IBMPlexSans-Bold.ttf", STORAGE / "theme/NeoRetro Dark/font/muxlaunch.ttf"]
        if kind == "sans"
        else [FONTS_DIR / "JetBrainsMono-Bold.ttf", FONTS_DIR / "IBMPlexSans-Bold.ttf"]
    )
    for c in cands:
        if c.exists():
            return str(c)
    return "DejaVu-Sans-Bold"


def load_sys_catalogue_map() -> dict[str, str]:
    mapping = dict(FALLBACK_SYS_CAT)
    if CONTENT_INFO.is_dir():
        for d in CONTENT_INFO.iterdir():
            if d.is_symlink() or not d.is_dir() or not is_safe_name(d.name):
                continue
            cfg = d / "core.cfg"
            if cfg.is_file() and not cfg.is_symlink():
                lines = [ln.strip() for ln in cfg.read_text(encoding="utf-8", errors="ignore").splitlines()]
                if len(lines) >= 2 and lines[1] and is_safe_name(lines[1]):
                    mapping[d.name] = lines[1]
                    mapping[d.name.upper()] = lines[1]
    return mapping


def parse_collection_entries(coll_dir: Path, sys_map: dict[str, str]) -> list[dict]:
    entries: list[dict] = []
    if coll_dir.is_symlink() or not coll_dir.is_dir():
        return entries
    for f in sorted(coll_dir.iterdir()):
        if f.is_symlink() or not f.is_file() or f.name.startswith(".") or f.name.endswith(".neoretro.json"):
            continue
        lines = [ln.strip() for ln in f.read_text(encoding="utf-8", errors="ignore").splitlines()]
        if len(lines) < 2:
            continue
        if lines[0].startswith("/"):
            # muOS 2606.0 Andromeda format:
            #   line 0: /mnt/sdcard/ROMS/FC/Castlevania (USA).nes
            #   line 1: FC
            #   line 2: Castlevania (USA)
            rom_path = Path(lines[0])
            rom_file = rom_path.name
            stem = rom_path.stem
            sys_folder = (
                lines[1]
                if (len(lines) >= 2 and lines[1] and not lines[1].startswith("/"))
                else rom_path.parent.name
            )
        else:
            # Legacy muOS format: line 0 = rom filename, line 1 = dir path, line 2 = system
            rom_file = lines[0]
            if not rom_file:
                continue
            stem = Path(rom_file).stem
            sys_folder = lines[2] if len(lines) >= 3 else Path(lines[1]).name
        if not stem or not sys_folder or not is_safe_name(sys_folder):
            continue
        cat_sys = sys_map.get(sys_folder) or sys_map.get(sys_folder.upper()) or sys_folder
        if not is_safe_name(cat_sys):
            continue
        entries.append(
            {
                "id": f.name,
                "rom": rom_file,
                "stem": stem,
                "sys": sys_folder,
                "cat_sys": cat_sys,
                "badge": SYS_BADGE.get(cat_sys, sys_folder.upper()[:6]),
            }
        )
    return entries


def read_custom_override(coll_dir: Path) -> dict:
    """Read optional `<Collection>/.neoretro.json` or `<Collection>.neoretro.json` user customization."""
    for p in (coll_dir / ".neoretro.json", coll_dir.parent / f"{coll_dir.name}.neoretro.json"):
        if p.is_file() and not p.is_symlink():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    return data
            except (OSError, ValueError, json.JSONDecodeError):
                continue
    return {}


def find_game_cover(cat_sys: str, stem: str, mode: str) -> Path | None:
    if not is_safe_name(cat_sys) or not is_safe_name(stem):
        return None
    cat_resolved = CAT_ROOT.resolve()
    base = CAT_ROOT / cat_sys
    if base.is_symlink() or not base.resolve().is_relative_to(cat_resolved):
        return None
    box_dirs = (
        [base / "box_light", base / "box_daylight", base / "box"]
        if mode == "light"
        else [base / "box_dark", base / "box_midnight", base / "box"]
    )
    for bd in box_dirs:
        if bd.is_symlink() or not bd.is_dir():
            continue
        p = bd / f"{stem}.png"
        if is_valid_png(p) and p.resolve().is_relative_to(cat_resolved):
            return p
    # Normalized alphanumeric fallback
    norm_t = re.sub(r"[^a-z0-9]+", "", re.sub(r"\([^)]*\)|\[[^\]]*\]", "", stem).lower())
    for bd in box_dirs:
        if bd.is_symlink() or not bd.is_dir():
            continue
        for cand in bd.glob("*.png"):
            if not is_valid_png(cand) or not cand.resolve().is_relative_to(cat_resolved):
                continue
            nc = re.sub(r"[^a-z0-9]+", "", re.sub(r"\([^)]*\)|\[[^\]]*\]", "", cand.stem).lower())
            if nc == norm_t and norm_t:
                return cand
    return None


def inspect_png_cover(png_path: Path) -> tuple[str, tuple[int, int, int, int] | None]:
    """2-Stage deterministic cover detector:
    1) Reads PNG IHDR & `tEXt` chunk (`NRV_Card=v1;stage=x,y,w,h`) in <0.1ms (pure stdlib).
    2) If no `NRV_Card` tag and dimensions match a muOS fullscreen canvas, probes left-half
       alpha via ImageMagick to distinguish legacy fullscreen Vitrine cards from raw Scrappy/Artie covers.
    Returns ("vitrine", (x, y, w, h)) or ("raw", None).
    """
    if not is_valid_png(png_path):
        return ("raw", None)
    w = h = 0
    try:
        with png_path.open("rb") as fp:
            sig = fp.read(8)
            if sig != b"\x89PNG\r\n\x1a\n":
                return ("raw", None)
            while True:
                hdr = fp.read(8)
                if len(hdr) < 8:
                    break
                length, ctype = struct.unpack(">I4s", hdr)
                if ctype == b"IHDR" and length >= 8:
                    data = fp.read(length)
                    w, h = struct.unpack(">II", data[:8])
                    fp.read(4)
                elif ctype == b"tEXt" and length <= 4096:
                    data = fp.read(length)
                    fp.read(4)
                    if data.startswith(b"NRV_Card\x00"):
                        val = data.split(b"\x00", 1)[1].decode("ascii", errors="ignore")
                        m = re.search(r"stage=(\d+),(\d+),(\d+),(\d+)", val)
                        if m:
                            return ("vitrine", (int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))))
                elif ctype == b"IEND":
                    break
                else:
                    fp.seek(length + 4, 1)
    except (OSError, struct.error):
        return ("raw", None)

    if (w, h) in KNOWN_CARD_CANVASES:
        # Untagged v3 right-pane card check (pure stdlib first, ImageMagick fallback)
        corner_ok = False
        try:
            import nrv_state as _nrv_st  # type: ignore
            corner_ok = _nrv_st.png_corners_transparent(png_path)
        except Exception:
            try:
                out = subprocess.check_output(
                    [MAGICK, f"png:{png_path}", "-crop", "2x2+0+0", "+repage", "-format", "%[fx:mean.a]", "info:"],
                    text=True,
                    stderr=subprocess.DEVNULL,
                ).strip()
                corner_ok = float(out) < 0.05
            except (OSError, ValueError, subprocess.SubprocessError):
                corner_ok = False
        if corner_ok:
            try:
                res_name = KNOWN_CARD_CANVASES[(w, h)]
                mp = TPL_ROOT / res_name / "metrics.json"
                if mp.is_file():
                    cm = json.loads(mp.read_text(encoding="utf-8"))
                    st = cm.get("stage")
                    if isinstance(st, list) and len(st) == 4:
                        return ("vitrine", (int(st[0]), int(st[1]), int(cm["stage_w"]), int(cm["stage_h"])))
            except (OSError, ValueError, KeyError, json.JSONDecodeError):
                return ("raw", None)

    if (w, h) in KNOWN_CANVASES:
        # Probe left-half alpha: NeoRetro/fullscreen-right cards have alpha==0 on left side
        try:
            out = subprocess.check_output(
                [MAGICK, f"png:{png_path}", "-crop", f"32x32+{max(8, w // 20)}+{h // 2}", "+repage", "-format", "%[fx:mean.a]", "info:"],
                text=True,
                stderr=subprocess.DEVNULL,
            ).strip()
            if float(out) < 0.05:
                # Proportional right vitrine stage crop
                sx = round(w * 0.525)
                sy = round(h * 0.19)
                sw = round(w * 0.442)
                sh = round(h * 0.546)
                return ("vitrine", (sx, sy, sw, sh))
        except (OSError, ValueError, subprocess.SubprocessError):
            return ("raw", None)
    return ("raw", None)


def pick_diverse_covers(entries: list[dict], mode: str, pinned_games: list[str], limit: int = 4) -> list[Path]:
    chosen: list[Path] = []
    seen_stems: set[str] = set()

    # 1. User-pinned games first (exact stem or substring match)
    for pin in pinned_games:
        pl = pin.strip().lower()
        if not pl:
            continue
        for e in entries:
            if e["stem"] in seen_stems:
                continue
            if e["stem"].lower() == pl or pl in e["stem"].lower():
                cov = find_game_cover(e["cat_sys"], e["stem"], mode)
                if cov:
                    chosen.append(cov)
                    seen_stems.add(e["stem"])
                    break
        if len(chosen) >= limit:
            return chosen[:limit]

    # 2. Round-robin across systems for visual diversity
    by_sys: dict[str, list[dict]] = {}
    for e in entries:
        if e["stem"] not in seen_stems:
            by_sys.setdefault(e["cat_sys"], []).append(e)
    order = sorted(by_sys.keys())
    idx = 0
    while len(chosen) < limit:
        added = False
        for k in order:
            if idx < len(by_sys[k]):
                e = by_sys[k][idx]
                cov = find_game_cover(e["cat_sys"], e["stem"], mode)
                if cov:
                    chosen.append(cov)
                    seen_stems.add(e["stem"])
                    added = True
                    if len(chosen) >= limit:
                        break
        if not added:
            break
        idx += 1
    return chosen[:limit]


def tile_geometry(count: int, st: list[int], pad: int) -> list[tuple[int, int, int, int]]:
    sx0, sy0, sx1, sy1 = st
    ix0, iy0, ix1, iy1 = sx0 + pad, sy0 + pad, sx1 - pad, sy1 - pad
    iw, ih = ix1 - ix0, iy1 - iy0
    g = max(6, pad)
    if count == 1:
        return [(ix0, iy0, iw, ih)]
    if count == 2:
        tw = (iw - g) // 2
        return [(ix0, iy0, tw, ih), (ix0 + tw + g, iy0, iw - tw - g, ih)]
    if count == 3:
        lw = int(iw * 0.56)
        rw = iw - lw - g
        rh = (ih - g) // 2
        return [
            (ix0, iy0, lw, ih),
            (ix0 + lw + g, iy0, rw, rh),
            (ix0 + lw + g, iy0 + rh + g, rw, ih - rh - g),
        ]
    tw = (iw - g) // 2
    th = (ih - g) // 2
    return [
        (ix0, iy0, tw, th),
        (ix0 + tw + g, iy0, iw - tw - g, th),
        (ix0, iy0 + th + g, tw, ih - th - g),
        (ix0 + tw + g, iy0 + th + g, iw - tw - g, ih - th - g),
    ]


def escape_im(s: str) -> str:
    s = re.sub(r"[\x00-\x1f\x7f]+", " ", s)
    if s.startswith("@"):
        s = " " + s
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("%", "%%")


def render_collection_card(
    coll_name: str,
    entries: list[dict],
    override: dict,
    mode: str,
    res: str,
    out_png: Path,
) -> bool:
    tdir = TPL_ROOT / res
    metrics_p = tdir / "metrics.json"
    shell_p = tdir / f"shell_{mode}.png"
    chest_p = tdir / "chest.png"
    if not metrics_p.is_file() or not shell_p.is_file():
        log(f"Missing templates for {res} ({mode}) in {tdir}")
        return False

    cm = json.loads(metrics_p.read_text(encoding="utf-8"))
    card_ver = str(cm.get("card_version") or ("v3" if "card_h" in cm else "v2"))
    exp_cw = int(cm.get("card_w") or cm.get("w") or 0)
    exp_ch = int(cm.get("card_h") or cm.get("h") or 0)
    try:
        with shell_p.open("rb") as _sfp:
            _shdr = _sfp.read(24)
        if exp_cw > 0 and exp_ch > 0 and len(_shdr) == 24 and _shdr[:8] == b"\x89PNG\r\n\x1a\n":
            _sw, _sh = struct.unpack(">II", _shdr[16:24])
            if (_sw, _sh) != (exp_cw, exp_ch):
                log(f"Shell size {_sw}x{_sh} != expected {exp_cw}x{exp_ch} for {res} ({mode})")
                return False
    except (OSError, struct.error):
        pass
    th = cm["themes"][mode]
    accents = th["accents"]

    # Unified Monolithic Header + Primary Theme Accent Stripe (user override optionally tints stripe!)
    hdr_bg = th.get("hdr_bg", "#2D264C" if mode == "dark" else "#EAE2D3")
    hdr_fg = th.get("hdr_fg", "#F6F1E6" if mode == "dark" else "#241D2E")
    stage_bd = th.get("stage_bd_hex", "#6E63A6" if mode == "dark" else "#8C7D68")
    acc_ov = str(override.get("accent", "")).strip()
    if re.fullmatch(r"#?[0-9A-Fa-f]{6}", acc_ov):
        stripe_acc = "#" + acc_ov.lstrip("#")
    elif acc_ov.isdigit() and 0 <= int(acc_ov) < len(accents):
        stripe_acc = accents[int(acc_ov)]
    else:
        stripe_acc = th.get("accent", "#E27996" if mode == "dark" else "#8F3B33")

    # Layout limit
    lay = str(override.get("layout", "auto")).lower()
    max_tiles = int(lay) if lay in ("1", "2", "3", "4") else 4
    raw_pinned = override.get("pinned_games")
    pinned: list[str] = [str(x) for x in raw_pinned] if isinstance(raw_pinned, list) else []
    covers = pick_diverse_covers(entries, mode, pinned, limit=max_tiles)

    display_title = str(override.get("title") or coll_name).strip()
    subtitle = str(override.get("subtitle") or "").strip()

    # Header bar text
    hdr_txt = f"COLLECTION  •  {display_title.upper()}"
    if len(hdr_txt) > 30:
        hdr_txt = hdr_txt[:29] + "…"

    # Variant B Clean 2-line Footer (ZERO duplicate title / ZERO MUOS path!)
    n_titles = len(entries)
    count_pill = f"{n_titles:02d} GAMES" if n_titles != 1 else "01 GAME"
    if n_titles == 0:
        count_pill = "EMPTY"

    # Line 1 left: custom subtitle if set, else clean display_title
    line1 = subtitle if subtitle else display_title
    if len(line1) > 22:
        line1 = line1[:21] + "…"

    # Line 2 left: clean platform badges list
    badges = sorted({e["badge"] for e in entries})
    line2 = "  •  ".join(badges[:6]) if badges else "Add titles with [Y] in Explore"
    if len(badges) > 6:
        line2 += f"  +{len(badges) - 6}"

    sans_f = resolve_font("sans")
    mono_f = resolve_font("mono")
    hb = cm["hdr_bar"]
    st = cm["stage"]
    sc = float(cm["scale_min"])

    cmd: list[str] = [MAGICK, f"png:{shell_p}"]
    stripe_w = max(4, round(4 * sc))
    hdr_mid_dy = ((hb[1] + hb[3]) // 2) - (int(cm["h"]) // 2)
    # Unified Monolithic Header Bar + exact 0.0px vertically centered title via -gravity West
    cmd += [
        "-fill", hdr_bg, "-stroke", "none",
        "-draw", f"roundrectangle {hb[0]},{hb[1]} {hb[2]},{hb[3]} {cm['hdr_bar_r']},{cm['hdr_bar_r']}",
        "-fill", stripe_acc,
        "-draw", f"roundrectangle {hb[0]},{hb[1]} {hb[0] + stripe_w},{hb[3]} 3,3",
        "-font", mono_f, "-pointsize", str(cm["font_hdr"]), "-fill", hdr_fg,
        "-gravity", "West",
        "-annotate", f"+{hb[0] + stripe_w + max(8, round(9 * sc))}{hdr_mid_dy:+d}",
        escape_im(hdr_txt),
    ]

    # Quiet architectural stage outline
    cmd += [
        "-gravity", "NorthWest",
        "-fill", "none", "-stroke", stage_bd, "-strokewidth", "2",
        "-draw", f"roundrectangle {st[0]},{st[1]} {st[2]},{st[3]} {cm['stage_r']},{cm['stage_r']}",
        "-stroke", "none",
    ]

    # Stage contents (empty chest OR 1..4 smart-cropped tiles)
    if not covers:
        if chest_p.is_file():
            cx = st[0] + (cm["stage_w"] - cm["chest_w"]) // 2
            cy = st[1] + (cm["stage_h"] - cm["chest_h"]) // 2
            cmd += [f"png:{chest_p}", "-geometry", f"+{cx}+{cy}", "-composite"]
    else:
        rects = tile_geometry(len(covers), st, max(7, round(8 * sc)))
        tile_bdr = "#6E63A6" if mode == "dark" else "#8C7D68"
        for cov_p, (tx, ty, tw, th_px) in zip(covers, rects, strict=False):
            kind, crop_rect = inspect_png_cover(cov_p)
            sub: list[str] = ["(", f"png:{cov_p}"]
            if kind == "vitrine" and crop_rect:
                cx0, cy0, cw0, ch0 = crop_rect
                sub += ["-crop", f"{cw0}x{ch0}+{cx0}+{cy0}", "+repage"]
            else:
                sub += ["-trim", "+repage"]
            sub += [
                "-filter", "Triangle",
                "-resize", f"{tw}x{th_px}^",
                "-gravity", "Center",
                "-extent", f"{tw}x{th_px}",
                ")",
                "-gravity", "NorthWest", "-geometry", f"+{tx}+{ty}", "-composite",
                "-fill", "none", "-stroke", tile_bdr, "-strokewidth", "1.5",
                "-draw", f"roundrectangle {tx},{ty} {tx + tw},{ty + th_px} 5,5",
                "-stroke", "none",
            ]
            cmd += sub

    # Variant B 2-Line Footer + Right-Aligned Counter Pill Badge
    tx = cm["text_x"]
    rx = cm["text_right_x"]
    y1 = cm["line1_y"]
    y2 = cm["line2_y"]

    pill_h = max(18, round(20 * sc))
    txt_w = round(len(count_pill) * cm["font_badge"] * 0.60)
    pill_w = max(54, txt_w + round(18 * sc))
    px0 = rx - pill_w
    py0 = y1 - max(1, round(1 * sc))
    # Pixel-aware truncation guard so wide uppercase titles never collide with the counter pill
    avail_px = max(80, px0 - tx - round(12 * sc))
    est_char_px = max(6.0, cm["font_title"] * (0.68 if line1.isupper() else 0.56))
    max_l1 = max(12, int(avail_px / est_char_px))
    if len(line1) > max_l1:
        line1 = line1[: max_l1 - 1].rstrip() + "…"
    pill_cx_dx = ((px0 + rx) // 2) - (int(cm.get("card_w", cm["w"])) // 2)
    pill_cy_dy = (py0 + pill_h // 2) - (int(cm.get("card_h", cm["h"])) // 2)
    cmd += [
        "-gravity", "NorthWest",
        "-fill", th["pill_bg"], "-stroke", th["pill_bd"], "-strokewidth", "1",
        "-draw", f"roundrectangle {px0},{py0} {rx},{py0 + pill_h} {pill_h // 2},{pill_h // 2}",
        "-stroke", "none",
        "-font", mono_f, "-pointsize", str(cm["font_badge"]), "-fill", th["pill_fg"],
        "-gravity", "Center",
        "-annotate", f"{pill_cx_dx:+d}{pill_cy_dy:+d}",
        escape_im(count_pill),
        # Line 1 left (bold title / custom subtitle)
        "-gravity", "NorthWest",
        "-font", sans_f, "-pointsize", str(cm["font_title"]), "-fill", th["ink"],
        "-annotate", f"+{tx}+{y1}", escape_im(line1),
        # Line 2 left (platforms mono)
        "-font", mono_f, "-pointsize", str(cm["font_mono"]), "-fill", th["muted"],
        "-annotate", f"+{tx}+{y2}", escape_im(line2),
        # Embed deterministic NRV_Card PNG metadata tag
        "-set", "NRV_Card", f"{card_ver};stage={st[0]},{st[1]},{cm['stage_w']},{cm['stage_h']}",
        "-define", "png:compression-level=2",
    ]

    out_png.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".nrv_", suffix=".png", dir=str(out_png.parent))
    os.close(fd)
    tmp_p = Path(tmp_name)
    try:
        subprocess.run(cmd + [f"png:{tmp_p}"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        os.replace(tmp_p, out_png)
        return True
    except subprocess.CalledProcessError as exc:
        log(f"magick failed for '{coll_name}' ({mode}): {exc.stderr.decode(errors='ignore').strip()}")
        tmp_p.unlink(missing_ok=True)
        return False


def output_box_dirs(mode: str) -> list[Path]:
    """Resolve target box directories cleanly for single-theme OR dual-theme Day/Night swaps."""
    base = CAT_ROOT / "Collection"
    act = active_theme_mode()
    modes = installed_modes()
    if len(modes) == 1:
        return [base / "box"]
    # Dual-theme active: always keep canonical `box_dark`/`box_light` mirror in sync
    # AND update live `box/` when rendering the currently active theme.
    mirror = base / ("box_light" if mode == "light" else "box_dark")
    if mode == act:
        return [base / "box", mirror]
    return [mirror]


def collection_signature(coll_dir: Path, entries: list[dict], override: dict, res: str) -> str:
    payload = {
        "res": res,
        "items": [(e["sys"], e["stem"]) for e in entries],
        "override": override,
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def sync_all(force: bool = False, target_name: str | None = None) -> None:
    if not COLL_DIR.is_dir():
        return
    if target_name is not None and not is_safe_name(target_name):
        log(f"Refusing unsafe collection name: {target_name}")
        return
    if not Path(MAGICK).exists() and not shutil.which("magick"):
        log("ImageMagick (/usr/bin/magick) not found — skipping collection sync.")
        return

    res = detect_resolution()
    sys_map = load_sys_catalogue_map()
    modes = installed_modes()
    state: dict[str, str] = {}
    if STATE_FILE.is_file() and not STATE_FILE.is_symlink() and not force:
        try:
            loaded = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            state = loaded if isinstance(loaded, dict) else {}
        except (OSError, ValueError, json.JSONDecodeError):
            state = {}

    live_names: set[str] = set()
    for d in sorted(COLL_DIR.iterdir()):
        if d.is_symlink() or not d.is_dir() or not is_safe_name(d.name):
            continue
        live_names.add(d.name)
        if target_name and d.name != target_name:
            continue
        entries = parse_collection_entries(d, sys_map)
        override = read_custom_override(d)
        sig = collection_signature(d, entries, override, res)
        if not force and state.get(d.name) == sig:
            continue
        t0 = time.monotonic()
        ok_all = True
        for m in modes:
            out_dirs = output_box_dirs(m)
            first_out = out_dirs[0] / f"{d.name}.png"
            if first_out.is_symlink():
                ok_all = False
                continue
            ok = render_collection_card(d.name, entries, override, m, res, first_out)
            ok_all = ok_all and ok
            if ok:
                for extra_dir in out_dirs[1:]:
                    extra_dir.mkdir(parents=True, exist_ok=True)
                    extra_dst = extra_dir / f"{d.name}.png"
                    if not extra_dst.is_symlink():
                        shutil.copy2(first_out, extra_dst)
        if ok_all:
            state[d.name] = sig
            log(f"Rendered '{d.name}' ({len(entries)} games, {res}, {'+'.join(modes)}) in {time.monotonic() - t0:.2f}s")

    # Clean orphan collection PNGs (never touch default.png!)
    if not target_name:
        for bdir in (CAT_ROOT / "Collection/box", CAT_ROOT / "Collection/box_dark", CAT_ROOT / "Collection/box_light"):
            if bdir.is_symlink() or not bdir.is_dir():
                continue
            for png in bdir.glob("*.png"):
                if png.is_symlink() or png.stem.lower() == "default":
                    continue
                if png.stem not in live_names:
                    png.unlink(missing_ok=True)
                    state.pop(png.stem, None)
                    log(f"Removed orphan art {png}")

    _atomic_write_text(STATE_FILE, json.dumps(state, indent=2) + "\n")


def watch_loop() -> None:
    libc = ctypes.CDLL("libc.so.6", use_errno=True)
    fd = libc.inotify_init1(0x800)  # O_NONBLOCK
    if fd < 0:
        log("inotify_init1 failed — running single sync and exiting.")
        sync_all()
        return

    wd_map: dict[int, Path] = {}

    def add_watch_tree(root: Path) -> None:
        if root.is_symlink() or not root.is_dir():
            return
        # Prune stale descriptors whose path no longer exists
        for stale_wd in [w for w, p in list(wd_map.items()) if not p.is_dir()]:
            wd_map.pop(stale_wd, None)
        # inotify_add_watch is O(1) idempotent on existing inodes and seamlessly
        # registers fresh inodes when a same-name collection is deleted & recreated.
        dirs = [root] + [d for d in root.iterdir() if not d.is_symlink() and d.is_dir() and is_safe_name(d.name)]
        for p in dirs:
            wd = libc.inotify_add_watch(fd, str(p).encode("utf-8"), ctypes.c_uint32(WATCH_MASK))
            if wd >= 0:
                wd_map[wd] = p

    try:
        add_watch_tree(COLL_DIR)
        sync_all()
        log(f"Watching {COLL_DIR} ({len(wd_map)} watches, res={detect_resolution()}, idle 0% CPU)")

        pending_ts: float | None = None
        while True:
            timeout = 0.65 if pending_ts is not None else None
            r, _, _ = select.select([fd], [], [], timeout)
            if r:
                try:
                    buf = os.read(fd, 8192)
                except BlockingIOError:
                    buf = b""
                off = 0
                need_rewatch = False
                while off + 16 <= len(buf):
                    wd, mask, _cookie, name_len = struct.unpack_from("iIII", buf, off)
                    off += 16 + name_len
                    if mask & IN_IGNORED:
                        wd_map.pop(wd, None)
                        need_rewatch = True
                    elif mask & (IN_ISDIR | IN_DELETE_SELF | IN_MOVE_SELF):
                        need_rewatch = True
                    pending_ts = time.monotonic()
                if need_rewatch:
                    add_watch_tree(COLL_DIR)
            elif pending_ts is not None and (time.monotonic() - pending_ts) >= 0.60:
                pending_ts = None
                wait_until_idle()
                add_watch_tree(COLL_DIR)
                sync_all()
    finally:
        os.close(fd)


def main() -> None:
    ap = argparse.ArgumentParser(description="NeoRetro Live Collection Artwork Daemon")
    ap.add_argument("--watch", action="store_true", help="Run continuously via kernel inotify")
    ap.add_argument("--once", action="store_true", help="Sync changed collections once and exit")
    ap.add_argument("--force", action="store_true", help="Force re-render all collections")
    ap.add_argument("--collection", default=None, help="Re-render a single named collection")
    args = ap.parse_args()

    if args.watch:
        watch_loop()
    else:
        sync_all(force=args.force or bool(args.collection), target_name=args.collection)


if __name__ == "__main__":
    main()
