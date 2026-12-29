#!/usr/bin/env python3
"""NeoRetro Direction A v3 Horizontal Explore Carousel Builder & Mode Switcher (On-Device, Pure Stdlib + ImageMagick).

Supports all 3 Explore View Modes cleanly and reversibly:
  - list:     Classic 2-panel List + right Boxart Vitrine (gridmodecontent=0, muxplore_list wall + scheme)
  - hybrid:   Horizontal Console Carousel on root + fast Games List inside systems via .nogrid
  - carousel: Full Horizontal Carousel for both Consoles and Games (true-aspect boxart + paired _focused.png)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import struct
import sys
import tempfile
import time
import zlib
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import nrv_state  # noqa: E402

STORAGE = nrv_state.STORAGE
CAT_ROOT = STORAGE / "info/catalogue"
THEME_ROOT = STORAGE / "theme"
THEME_ACTIVE_PATH = nrv_state.THEME_ACTIVE_DEFAULT
BK_DIR = nrv_state.BK_DIR
NOGRID_MANIFEST = BK_DIR / "nogrid_manifest.txt"
GRID_CFG = Path("/opt/muos/config/visual/gridmodecontent")
BOXARTHIDE_CFG = Path("/opt/muos/config/visual/boxarthide")
BOXARTPLACEHOLDER_CFG = Path("/opt/muos/config/visual/boxartplaceholder")
CONTENT_INFO = Path("/opt/muos/share/info/content")
SCREEN_W = Path("/opt/muos/device/config/screen/width")
SCREEN_H = Path("/opt/muos/device/config/screen/height")
ROM_ROOTS: tuple[Path, ...] = (Path("/mnt/mmc/ROMS"), Path("/mnt/sdcard/ROMS"))

CAROUSEL_ROOT = SCRIPT_DIR / "carousel"
TEMPLATES_ROOT = SCRIPT_DIR / "templates"
CONSOLES_ROOT = SCRIPT_DIR / "consoles"
FONTS_DIR = SCRIPT_DIR / "fonts"
MAGICK = shutil.which("magick") or "/usr/bin/magick"

NRV_GRID_KEY = "NRV_Grid"
NRV_GRID_VAL = "1"
NOGRID_MARKER = "# neoretro-managed\n"
RENDERER_VERSION = 2
MAX_FILENAME_BYTES = 240

SKIP_DIR_NAMES = {
    ".git",
    ".syncthing",
    "System Volume Information",
    "$RECYCLE.BIN",
    ".Spotlight-V100",
    ".Trashes",
}

# Canonical folder/catalogue alias -> console art_id (`aid`)
ALIAS_TO_AID: dict[str, str] = {
    "fc": "fc", "nes": "fc", "famicom": "fc", "nintendonesfamicom": "fc", "nintendones": "fc",
    "fds": "fds", "famicomdisksystem": "fds", "nintendofamicomdisksystem": "fds",
    "sfc": "sfc", "snes": "sfc", "superfamicom": "sfc", "nintendosnessfc": "sfc", "supernintendo": "sfc", "sufami": "sfc", "sufamiturbo": "sfc",
    "gb": "gb", "gameboy": "gb", "nintendogameboy": "gb",
    "gbc": "gbc", "gameboycolor": "gbc", "nintendogameboycolor": "gbc",
    "gba": "gba", "gameboyadvance": "gba", "nintendogameboyadvance": "gba",
    "n64": "n64", "nintendo64": "n64", "nintendon64": "n64",
    "nds": "nds", "ds": "nds", "nintendods": "nds",
    "vb": "vb", "virtualboy": "vb", "nintendovirtualboy": "vb",
    "gw": "gw", "gameandwatch": "gw", "gamewatch": "gw", "nintendogamewatch": "gw", "nintendogameandwatch": "gw",
    "pokemini": "pokemini", "poke": "pokemini", "pokemonmini": "pokemini", "nintendopokemonmini": "pokemini",
    "sg1000": "sg1000", "segasg1000": "sg1000",
    "md": "md", "megadrive": "md", "genesis": "md", "segamegadrivegenesis": "md", "segagenesis": "md", "segamegadrive": "md", "nomad": "md", "seganomad": "md",
    "sms": "sms", "ms": "sms", "mastersystem": "sms", "segamastersystem": "sms",
    "gg": "gg", "gamegear": "gg", "segagamegear": "gg",
    "mdcd": "mdcd", "segacd": "mdcd", "megacd": "mdcd", "segamegacdsegacd": "mdcd", "segamegacd": "mdcd",
    "sega32x": "sega32x", "32x": "sega32x",
    "saturn": "saturn", "segasaturn": "saturn",
    "dc": "dc", "dreamcast": "dc", "segadreamcast": "dc",
    "naomi": "naomi", "seganaomi": "naomi",
    "atomiswave": "atomiswave", "sammyatomiswave": "atomiswave",
    "ps": "ps", "psx": "ps", "ps1": "ps", "playstation": "ps", "sonyplaystation": "ps",
    "psp": "psp", "sonyplaystationportable": "psp",
    "3do": "3do", "panasonic3do": "3do",
    "arcade": "arcade", "mame": "arcade", "cps1": "arcade", "cps2": "arcade", "cps3": "arcade",
    "fbneo": "fbneo", "fba": "fbneo", "finalburnneo": "fbneo",
    "neogeo": "neogeo", "snkneogeo": "neogeo",
    "neocd": "neocd", "neogeocd": "neocd", "snkneogeocd": "neocd", "ngcd": "neocd",
    "ngp": "ngp", "ngpc": "ngp", "neogeopocket": "ngp", "neogeopocketcolor": "ngp", "snkneogeopocketcolor": "ngp",
    "pce": "pce", "tg16": "pce", "pcengine": "pce", "necpcengine": "pce", "turbografx": "pce", "turbografx16": "pce", "supergrafx": "pce", "pcenginesupergrafx": "pce", "sgx": "pce",
    "pcecd": "pcecd", "necpcenginecd": "pcecd", "tgcd": "pcecd", "turbografxcd": "pcecd",
    "wsc": "wsc", "ws": "wsc", "wonderswan": "wsc", "bandaiwonderswancolor": "wsc",
    "atari2600": "atari2600", "a2600": "atari2600", "atari": "atari2600", "2600": "atari2600",
    "a5200": "a5200", "atari5200": "a5200", "5200": "a5200", "a800": "a5200", "atari800": "a5200", "atari8bitfamily": "a5200",
    "a7800": "a7800", "atari7800": "a7800", "7800": "a7800",
    "lynx": "lynx", "atarilynx": "lynx",
    "intv": "intv", "intellivision": "intv", "mattelintellivision": "intv",
    "coleco": "coleco", "colecovision": "coleco",
    "vectrex": "vectrex", "gcevectrex": "vectrex",
    "amiga": "amiga", "commodoreamiga": "amiga",
    "c64": "c64", "commodore64": "c64", "commodorec64": "c64",
    "msx": "msx", "msx2": "msx", "msxmsx2": "msx", "msxcomputer": "msx", "msx2computer": "msx",
    "spectrum": "spectrum", "zxspectrum": "spectrum", "sinclairzxspectrum": "spectrum", "zx": "spectrum", "zx81": "spectrum", "sinclairzx81": "spectrum",
    "cpc": "cpc", "amstradcpc": "cpc", "amstradgx4000": "cpc", "gx4000": "cpc",
    "x68000": "x68000", "x68k": "x68000", "sharpx68000": "x68000",
    "doom": "doom", "prboom": "doom",
    "dos": "dos", "msdos": "dos", "dosbox": "dos",
    "scummvm": "scummvm",
    "pico8": "pico8",
    "tic80": "tic80", "tic80tinycomputer": "tic80",
    "j2me": "j2me", "java": "j2me", "javaj2meplatform": "j2me",
    "openbor": "openbor",
    "easyrpg": "easyrpg",
    "jaguar": "jaguar", "atarijaguar": "jaguar",
    "cdi": "cdi", "philipscdi": "cdi",
    "channelf": "channelf", "fairchildchannelf": "channelf",
    "odyssey2": "odyssey2", "magnavoxodysseyvideopac": "odyssey2", "videopac": "odyssey2",
    "scv": "scv", "supercassettevision": "scv", "epochsupercassettevision": "scv",
    "supervision": "supervision", "watarasupervision": "supervision",
    "megaduck": "megaduck", "megaduckcougarboy": "megaduck", "cougarboy": "megaduck",
    "tiger": "tiger", "tigerelectronicshandheld": "tiger",
    "gc": "gc", "gamecube": "gc", "nintendogamecube": "gc",
    "wii": "wii", "nintendowii": "wii",
    "macintosh": "macintosh", "applemacintosh": "macintosh", "minivmac": "macintosh",
    "plus4": "plus4", "commodoreplus4": "plus4",
    "bk": "bk", "elektronika": "bk", "elektronikabk": "bk",
    "enterprise": "enterprise", "enterprise128": "enterprise", "ep128": "enterprise",
    "x1": "x1", "sharpx1": "x1",
    "thomson": "thomson", "theodore": "thomson", "thomsonmoto": "thomson",
    "palm": "palm", "palmos": "palm",
    "2048": "2048",
    "cannonball": "cannonball", "outrun": "cannonball",
    "gamemusic": "gamemusic", "chiptune": "gamemusic", "gme": "gamemusic",
    "iptv": "iptv", "internettvradio": "iptv",
    "lowresnx": "lowresnx",
    "microw8": "microw8", "uw8": "microw8",
    "openlara": "openlara", "tombraider": "openlara",
    "puzzlescript": "puzzlescript",
    "supermariowar": "supermariowar", "superbroswar": "supermariowar",
    "wasm4": "wasm4",
    "zeldaclassic": "zeldaclassic", "zeldac": "zeldaclassic",
    "ports": "ports", "portmaster": "ports", "externalports": "ports",
}

# Direction A v3 top pedestal tags (accurate hardware labels + release year)
CONSOLE_TAGS: dict[str, str] = {
    "fc": "8-BIT  •  1983",
    "fds": "DISK  •  1986",
    "sfc": "16-BIT  •  1990",
    "gb": "8-BIT  •  1989",
    "gbc": "8-BIT  •  1998",
    "gba": "32-BIT  •  2001",
    "n64": "64-BIT  •  1996",
    "nds": "32-BIT  •  2004",
    "vb": "32-BIT  •  1995",
    "gw": "LCD  •  1980",
    "pokemini": "8-BIT  •  2001",
    "sg1000": "8-BIT  •  1983",
    "md": "16-BIT  •  1988",
    "sms": "8-BIT  •  1985",
    "gg": "8-BIT  •  1990",
    "mdcd": "16-BIT CD  •  1991",
    "sega32x": "32-BIT  •  1994",
    "saturn": "32-BIT  •  1994",
    "dc": "SEGA DREAMCAST",
    "naomi": "ARCADE  •  1998",
    "atomiswave": "ARCADE  •  2003",
    "ps": "32-BIT  •  1994",
    "psp": "32-BIT  •  2004",
    "3do": "32-BIT CD  •  1993",
    "arcade": "ARCADE  •  COIN-OP",
    "fbneo": "ARCADE  •  FBNEO",
    "neogeo": "16-BIT  •  1990",
    "neocd": "16-BIT CD  •  1994",
    "ngp": "16-BIT  •  1999",
    "pce": "8-BIT  •  1987",
    "pcecd": "CD-ROM  •  1988",
    "wsc": "16-BIT  •  2000",
    "atari2600": "8-BIT  •  1977",
    "a5200": "8-BIT  •  1982",
    "a7800": "8-BIT  •  1986",
    "lynx": "ATARI LYNX",
    "intv": "16-BIT  •  1979",
    "coleco": "8-BIT  •  1982",
    "vectrex": "VECTOR  •  1982",
    "amiga": "16-BIT  •  1985",
    "c64": "8-BIT  •  1982",
    "msx": "8-BIT  •  1985",
    "spectrum": "8-BIT  •  1982",
    "cpc": "8-BIT  •  1984",
    "x68000": "16-BIT  •  1987",
    "doom": "ID TECH 1  •  1993",
    "dos": "IBM PC  •  DOS",
    "scummvm": "POINT & CLICK",
    "pico8": "FANTASY  •  2015",
    "tic80": "FANTASY  •  2017",
    "j2me": "MOBILE  •  2000s",
    "openbor": "ENGINE  •  2004",
    "easyrpg": "RPG  •  ENGINE",
    "jaguar": "64-BIT  •  1993",
    "cdi": "CD-I  •  1994",
    "channelf": "8-BIT  •  1976",
    "odyssey2": "8-BIT  •  1978",
    "scv": "8-BIT  •  1984",
    "supervision": "8-BIT  •  1992",
    "megaduck": "8-BIT  •  1993",
    "tiger": "LCD  •  1990",
    "gc": "128-BIT  •  2001",
    "wii": "MOTION  •  2006",
    "macintosh": "16-BIT  •  1984",
    "plus4": "8-BIT  •  1984",
    "bk": "16-BIT  •  1985",
    "enterprise": "8-BIT  •  1985",
    "x1": "8-BIT  •  1982",
    "thomson": "8-BIT  •  1984",
    "palm": "PDA  •  1998",
    "2048": "PUZZLE  •  4X4",
    "cannonball": "ARCADE  •  1986",
    "gamemusic": "CHIPTUNE  •  GME",
    "iptv": "LIVE  •  STREAM",
    "lowresnx": "FANTASY  •  2018",
    "microw8": "FANTASY  •  2021",
    "openlara": "3D ENGINE  •  1996",
    "puzzlescript": "PUZZLE  •  2013",
    "supermariowar": "ARENA  •  2004",
    "wasm4": "FANTASY  •  2021",
    "zeldaclassic": "QUEST  •  ENGINE",
    "ports": "NATIVE  •  PORTS",
}

_METRICS_CACHE: dict[tuple[Path, str], dict[str, Any]] = {}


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
    return nrv_state.read_png_dimensions(p) is not None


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


def active_theme_name() -> str | None:
    return nrv_state.read_active_theme_name(THEME_ACTIVE_PATH)


def active_is_light() -> bool:
    return nrv_state.neoretro_theme_mode(active_theme_name()) == "light"


def _ensure_neoretro_active() -> None:
    """Refuse to mutate global Explore settings or theme/active when a non-NeoRetro theme is active."""
    active_name = active_theme_name()
    if active_name is not None and not nrv_state.is_neoretro_theme(active_name):
        raise RuntimeError(
            f"Active theme is {active_name!r}, not NeoRetro Dark/Light; refusing to modify Explore layout."
        )


def _load_metrics(res: str) -> dict[str, Any]:
    key = (CAROUSEL_ROOT, res)
    if key in _METRICS_CACHE:
        return _METRICS_CACHE[key]
    mpath = CAROUSEL_ROOT / res / "metrics.json"
    if mpath.is_symlink() or not mpath.is_file():
        raise FileNotFoundError(f"Carousel metrics not found: {mpath}")
    cm = json.loads(mpath.read_text(encoding="utf-8"))
    if not isinstance(cm, dict):
        raise ValueError(f"Invalid carousel metrics JSON: {mpath}")
    _METRICS_CACHE[key] = cm
    return cm


def _stage_fallback_from_metrics(cm: dict[str, Any], res: str) -> tuple[int, int, int, int]:
    """Derive per-resolution NRV_Card art stage fallback from metrics.json (never hardcoded 640x480)."""
    cs = cm.get("card_stage")
    if isinstance(cs, (list, tuple)) and len(cs) == 4:
        return (int(cs[0]), int(cs[1]), int(cs[2]), int(cs[3]))

    tpl_metrics = TEMPLATES_ROOT / res / "metrics.json"
    if tpl_metrics.is_file() and not tpl_metrics.is_symlink():
        try:
            tm = json.loads(tpl_metrics.read_text(encoding="utf-8"))
            st = tm.get("stage")
            if isinstance(st, (list, tuple)) and len(st) == 4:
                return (int(st[0]), int(st[1]), int(tm.get("stage_w", st[2] - st[0])), int(tm.get("stage_h", st[3] - st[1])))
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            pass

    w = int(cm.get("w", 640))
    h = int(cm.get("h", 480))
    sx = w / 640.0
    sy = h / 480.0
    return (round(338 * sx), round(100 * sy), round(276 * sx), round(250 * sy))


def read_nrv_stage(p: Path, stage_fallback: tuple[int, int, int, int] | None = None) -> tuple[int, int, int, int] | None:
    """If `p` is a NeoRetro framed card (`NRV_Card` PNG tEXt chunk), return its (x, y, w, h) art stage."""
    txt = nrv_state.read_png_text(p, "NRV_Card")
    if txt is None:
        return None
    m = re.search(r"stage=(\d+),(\d+),(\d+),(\d+)", txt)
    if m:
        return (int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)))
    return stage_fallback


def has_nrv_tag(p: Path) -> bool:
    return nrv_state.has_png_text(p, "NRV_Card")


def esc(s: str) -> str:
    s = re.sub(r"[\x00-\x1f\x7f]+", " ", s)
    if s.startswith("@"):
        s = " " + s
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("%", "%%")


def _magick_available() -> bool:
    return bool(shutil.which(MAGICK) or (Path(MAGICK).is_file() and os.access(MAGICK, os.X_OK)))


def atomic_magick(cmd: list[str], out_png: Path, tag_grid: bool = True) -> bool:
    """Run ImageMagick into a sibling temp file, inject `NRV_Grid=1` tEXt tag, and atomically replace."""
    if not nrv_state.is_safe_target(out_png):
        return False
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".nrvcar_", suffix=".png", dir=str(out_png.parent))
    os.close(fd)
    tmp_p = Path(tmp)
    try:
        subprocess.run(cmd + [f"png:{tmp_p}"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        if tag_grid:
            nrv_state.inject_png_text(tmp_p, NRV_GRID_KEY, NRV_GRID_VAL)
        os.chmod(tmp_p, 0o644)
        os.replace(tmp_p, out_png)
        return True
    except subprocess.CalledProcessError as exc:
        err_lines = [ln.strip() for ln in (exc.stderr or b"").decode("utf-8", errors="replace").splitlines() if ln.strip()]
        summary = err_lines[-1][:160] if err_lines else f"exit {exc.returncode}"
        print(f"ImageMagick failed for {out_png.name}: {summary}", file=sys.stderr)
        tmp_p.unlink(missing_ok=True)
        return False
    except BaseException as exc:
        tmp_p.unlink(missing_ok=True)
        if isinstance(exc, (OSError, ValueError)):
            print(f"Grid render failed for {out_png.name}: {exc}", file=sys.stderr)
            return False
        raise


def _build_art_ops(
    art_png: Path,
    nrv_stage: tuple[int, int, int, int] | None,
    is_game: bool,
    art_w: int,
    art_h: int,
    stage_fallback: tuple[int, int, int, int] | None = None,
) -> list[str]:
    """Build ImageMagick art operations shared by focused and unfocused tiles.

    Always sets `-gravity NorthWest` immediately before `-crop` so outer `-gravity North`
    never shifts NRV_Card coordinates, and validates crop bounds against PNG IHDR dimensions.
    """
    art_ops: list[str] = [f"png:{art_png}"]
    stage = nrv_stage if nrv_stage is not None else (stage_fallback if (is_game and has_nrv_tag(art_png)) else None)
    if stage is not None:
        sx, sy, sw, sh = stage
        inset = 10
        cx = sx + inset
        cy = sy + inset
        cw = max(16, sw - 2 * inset)
        ch = max(16, sh - 2 * inset)
        dims = nrv_state.read_png_dimensions(art_png)
        if dims is not None:
            img_w, img_h = dims
            if 0 <= cx < img_w and 0 <= cy < img_h:
                cw = min(cw, img_w - cx)
                ch = min(ch, img_h - cy)
                if cw >= 16 and ch >= 16:
                    art_ops += ["-gravity", "NorthWest", "-crop", f"{cw}x{ch}+{cx}+{cy}", "+repage"]
        else:
            art_ops += ["-gravity", "NorthWest", "-crop", f"{cw}x{ch}+{cx}+{cy}", "+repage"]
    if is_game:
        art_ops += ["-fuzz", "8%", "-trim", "+repage"]
    art_ops += ["-filter", "Lanczos", "-resize", f"{art_w}x{art_h}"]
    return art_ops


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
    cm = _load_metrics(res)
    cdir = CAROUSEL_ROOT / res
    cw, ch = int(cm["cell_w"]), int(cm["cell_h"])
    pw, ph = int(cm["ped_w"]), int(cm["ped_h"])
    pm = int(cm["ped_margin"])
    sc = float(cm["scale_min"])
    is_light = (mode == "light")
    mono_f = str(FONTS_DIR / "JetBrainsMono-Bold.ttf")
    accent = "#8F3B33" if is_light else "#E27996"

    stage_fallback = _stage_fallback_from_metrics(cm, res)
    nrv_stage = read_nrv_stage(art_png, stage_fallback=stage_fallback) if is_game else None

    if focused:
        ped_png = cdir / f"pedestal_{mode}.png"
        art_w = round(pw * (0.80 if is_game else 0.84))
        art_h = round(ph * (0.70 if is_game else 0.66))
        art_dy = round(8 * sc)
        tag_y = pm + max(13, round(15 * sc))
        tag_pt = max(12, round(12.5 * sc))

        art_ops = _build_art_ops(art_png, nrv_stage, is_game, art_w, art_h, stage_fallback=stage_fallback)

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
        # Unfocused side neighbor: ~35% smaller, pastel-lifted on Light / 0.56-dimmed on Dark
        art_w = round(cw * (0.58 if is_game else 0.62))
        art_h = round(ch * (0.50 if is_game else 0.48))
        art_ops = _build_art_ops(art_png, nrv_stage, is_game, art_w, art_h, stage_fallback=stage_fallback)
        if is_light:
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


def _folder_monogram(folder_name: str) -> str:
    cleaned = re.sub(r"^\d+[_\-\s.]+", "", folder_name.strip())
    alnum = re.sub(r"[^A-Za-z0-9]+", "", cleaned).upper()
    if not alnum:
        return "SYS"
    return alnum[:4]


def _has_non_png_grid_art(grid_dir: Path) -> bool:
    """Return True if `grid_dir` contains user non-PNG grid art (.jpg/.jpeg/.svg/.apng).

    In muOS grid.c, extensions are probed outer-loop (svg, png, apng, jpg...), so
    installing a `default.png` in a dir with `.jpg` art would shadow the user's `.jpg` files.
    """
    if not grid_dir.is_dir() or grid_dir.is_symlink():
        return False
    try:
        for p in grid_dir.iterdir():
            if p.is_file() and not p.is_symlink() and p.suffix.lower() in (".jpg", ".jpeg", ".svg", ".apng"):
                return True
    except OSError:
        return False
    return False


def _default_media_monogram(sys_name: str) -> str:
    """Media-category monogram for <System>/grid/default*.png fallback tiles (muOS grid.c fallback)."""
    low = sys_name.lower()
    if any(k in low for k in ("video", "movie", "ffplay", "mpv", "media", "cinema", "film")):
        return "VID"
    if any(k in low for k in ("music", "audio", "mp3", "flac", "radio")):
        return "AUD"
    if any(k in low for k in ("book", "pdf", "comic", "ebook", "reader")):
        return "DOC"
    return _folder_monogram(sys_name)


def render_unknown_console_tile(
    folder_name: str,
    mode: str,
    res: str,
    focused: bool,
    out_png: Path,
    label_override: str | None = None,
    monogram_override: str | None = None,
) -> bool:
    """Render a clean fallback pedestal/badge tile for an unrecognized console folder."""
    cm = _load_metrics(res)
    cdir = CAROUSEL_ROOT / res
    cw, ch = int(cm["cell_w"]), int(cm["cell_h"])
    pw, ph = int(cm["ped_w"]), int(cm["ped_h"])
    pm = int(cm["ped_margin"])
    sc = float(cm["scale_min"])
    is_light = (mode == "light")
    mono_f = str(FONTS_DIR / "JetBrainsMono-Bold.ttf")
    sans_f = str(FONTS_DIR / "IBMPlexSans-Bold.ttf")
    if not Path(sans_f).is_file():
        sans_f = mono_f

    accent = "#8F3B33" if is_light else "#E27996"
    ink = "#241D2E" if is_light else "#F6F1E6"
    badge_bg = "#EFE8DC" if is_light else "#262040"
    badge_stroke = "#8C7D68" if is_light else "#6E63A6"
    monogram = _folder_monogram(folder_name) if monogram_override is None else monogram_override
    label = folder_name.strip()[:18].upper() if label_override is None else label_override

    if focused:
        ped_png = cdir / f"pedestal_{mode}.png"
        tag_y = pm + max(13, round(15 * sc))
        tag_pt = max(12, round(12.5 * sc))
        badge_w = round(pw * 0.62)
        badge_h = round(ph * 0.36)
        badge_r = max(10, round(12 * sc))
        bx0 = (cw - badge_w) // 2
        by0 = (ch - badge_h) // 2 + round(6 * sc)
        bx1 = bx0 + badge_w
        by1 = by0 + badge_h
        mono_pt = max(20, round(24 * sc))
        cmd = [
            MAGICK, f"png:{ped_png}",
            "-font", mono_f, "-pointsize", str(tag_pt), "-fill", accent,
            "-gravity", "North", "-annotate", f"+0+{tag_y}", esc(label),
            "-fill", badge_bg, "-stroke", badge_stroke, "-strokewidth", str(max(2, round(2 * sc))),
            "-draw", f"roundrectangle {bx0},{by0} {bx1},{by1} {badge_r},{badge_r}",
            "-stroke", "none", "-font", sans_f, "-pointsize", str(mono_pt), "-fill", ink,
            "-gravity", "Center", "-annotate", f"+0+{round(6 * sc)}", esc(monogram),
            "-define", "png:compression-level=3",
        ]
    else:
        badge_w = round(cw * 0.56)
        badge_h = round(ch * 0.34)
        badge_r = max(8, round(10 * sc))
        bx0 = (cw - badge_w) // 2
        by0 = (ch - badge_h) // 2
        bx1 = bx0 + badge_w
        by1 = by0 + badge_h
        mono_pt = max(16, round(19 * sc))
        alpha_mult = "0.75" if is_light else "0.56"
        cmd = [
            MAGICK, "-size", f"{cw}x{ch}", "xc:none",
            "-fill", badge_bg, "-stroke", badge_stroke, "-strokewidth", str(max(2, round(2 * sc))),
            "-draw", f"roundrectangle {bx0},{by0} {bx1},{by1} {badge_r},{badge_r}",
            "-stroke", "none", "-font", sans_f, "-pointsize", str(mono_pt), "-fill", ink,
            "-gravity", "Center", "-annotate", "+0+0", esc(monogram),
            "-channel", "A", "-evaluate", "multiply", alpha_mult, "+channel",
            "-define", "png:compression-level=3",
        ]

    return atomic_magick(cmd, out_png)


def detect_grid_name_collisions(stems: list[str]) -> tuple[list[str], list[str]]:
    """Filter stems that collide case-insensitively (e.g. Game vs Game_focused) or exceed 240 bytes."""
    accepted: list[str] = []
    skipped: list[str] = []
    claimed_lower: dict[str, str] = {}
    for stem in stems:
        if not is_safe_name(stem):
            skipped.append(stem)
            continue
        norm_name = f"{stem}.png"
        foc_name = f"{stem}_focused.png"
        if len(foc_name.encode("utf-8")) > MAX_FILENAME_BYTES:
            print(f"Skipping overlong grid filename (> {MAX_FILENAME_BYTES}B): {stem}", file=sys.stderr)
            skipped.append(stem)
            continue
        k_norm = norm_name.lower()
        k_foc = foc_name.lower()
        if k_norm in claimed_lower or k_foc in claimed_lower:
            owner = claimed_lower.get(k_norm) or claimed_lower.get(k_foc)
            print(f"Skipping colliding grid name {stem!r} (conflicts with {owner!r})", file=sys.stderr)
            skipped.append(stem)
            continue
        claimed_lower[k_norm] = stem
        claimed_lower[k_foc] = stem
        accepted.append(stem)
    return accepted, skipped


def discover_console_folders() -> dict[str, str | None]:
    """Return mapping of ROM/catalogue folder name -> aid (or None for unrecognized systems)."""
    matched: dict[str, str | None] = {}
    if CONTENT_INFO.is_dir():
        for d in sorted(CONTENT_INFO.iterdir()):
            if d.is_symlink() or not d.is_dir() or not is_safe_name(d.name) or d.name in SKIP_DIR_NAMES:
                continue
            cfg = d / "core.cfg"
            if cfg.is_file() and not cfg.is_symlink():
                lines = [ln.strip() for ln in cfg.read_text(encoding="utf-8", errors="ignore").splitlines()]
                cat_sys = lines[1] if len(lines) >= 2 else ""
                aid = resolve_aid(d.name, cat_sys)
                matched[d.name] = aid
                if aid and cat_sys and is_safe_name(cat_sys):
                    matched[cat_sys] = aid
    for rom_root in ROM_ROOTS:
        if rom_root.is_symlink() or not rom_root.is_dir():
            continue
        for d in sorted(rom_root.iterdir()):
            if d.is_symlink() or not d.is_dir() or not is_safe_name(d.name) or d.name in SKIP_DIR_NAMES:
                continue
            if d.name not in matched:
                matched[d.name] = resolve_aid(d.name)
    return matched


class _GridManaged(dict[str, str]):
    def __init__(self, values: dict[str, str] | None = None) -> None:
        super().__init__(values or {})
        self.folded: dict[str, str | None] = {}
        for key in self:
            folded = key.casefold()
            self.folded[folded] = key if folded not in self.folded else None

    def __setitem__(self, key: str, value: str) -> None:
        super().__setitem__(key, value)
        folded = key.casefold()
        if folded not in self.folded:
            self.folded[folded] = key
        elif self.folded[folded] != key:
            self.folded[folded] = None


def _load_grid_managed() -> dict[str, str]:
    manifest = BK_DIR / "grid_managed.json"
    if manifest.is_symlink() or not manifest.is_file():
        return _GridManaged()
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
        files = data.get("files") if isinstance(data, dict) else None
        if isinstance(files, dict):
            return _GridManaged({str(k): str(v) for k, v in files.items()})
    except (OSError, ValueError, json.JSONDecodeError):
        pass
    return _GridManaged()


def _save_grid_managed(files: dict[str, str]) -> None:
    manifest = BK_DIR / "grid_managed.json"
    payload = {"version": 1, "files": files}
    nrv_state.atomic_write_text(manifest, json.dumps(payload, indent=2, sort_keys=True) + "\n")


def _canonical_grid_png(path: Path) -> bytes:
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError("Unsafe PNG")
    data = path.read_bytes()
    if not data.startswith(nrv_state.PNG_SIG):
        raise ValueError("Invalid PNG signature")
    parts = [nrv_state.PNG_SIG]
    offset = len(nrv_state.PNG_SIG)
    seen_header = seen_idat = False
    while offset + 12 <= len(data):
        length, kind = struct.unpack(">I4s", data[offset:offset + 8])
        end = offset + length + 12
        if end > len(data):
            raise ValueError("Truncated PNG chunk")
        payload = data[offset + 8:end - 4]
        crc, = struct.unpack(">I", data[end - 4:end])
        if zlib.crc32(kind + payload) & 0xFFFFFFFF != crc:
            raise ValueError("Invalid PNG CRC")
        if not seen_header:
            if kind != b"IHDR" or length != 13:
                raise ValueError("Invalid PNG header")
            seen_header = True
        elif kind == b"IHDR":
            raise ValueError("Duplicate PNG header")
        if kind == b"IDAT":
            seen_idat = True
        volatile = kind == b"tIME" and length == 7
        if kind == b"tIME" and not volatile:
            raise ValueError("Invalid PNG time")
        if kind == b"tEXt":
            key, separator, value = payload.partition(b"\0")
            if not separator:
                raise ValueError("Invalid PNG text")
            if key in (b"date:create", b"date:modify", b"date:timestamp"):
                if not value:
                    raise ValueError("Invalid PNG date")
                volatile = True
        if not volatile:
            parts.append(data[offset:end])
        if kind == b"IEND":
            if length != 0 or not seen_idat or end != len(data):
                raise ValueError("Invalid PNG end")
            return b"".join(parts)
        offset = end
    raise ValueError("Incomplete PNG")


def _equivalent_generated_png(first: Path, second: Path) -> bool:
    """Compare complete PNG chunks, excluding only volatile ImageMagick dates."""
    try:
        return _canonical_grid_png(first) == _canonical_grid_png(second)
    except (OSError, ValueError, struct.error):
        return False


def _grid_record_path(rel_key: str) -> Path:
    return BK_DIR / ".grid-owned" / (hashlib.sha256(rel_key.casefold().encode("utf-8")).hexdigest() + ".json")


def _grid_record(rel_key: str) -> dict[str, str] | None:
    path = _grid_record_path(rel_key)
    if BK_DIR.is_symlink() or BK_DIR.parent.is_symlink() or path.parent.is_symlink() or path.is_symlink():
        raise OSError("Unsafe grid ownership record")
    if not path.exists():
        return None
    try:
        item = json.loads(path.read_text(encoding="utf-8"))
        if (not isinstance(item, dict) or not isinstance(item.get("path"), str)
                or item["path"].casefold() != rel_key.casefold()
                or item.get("kind") not in ("created", "backed_up", "copied")
                or not isinstance(item.get("sha256"), str)
                or re.fullmatch(r"[0-9a-f]{64}", item["sha256"]) is None
                or ("previous_sha256" in item and (not isinstance(item["previous_sha256"], str)
                    or re.fullmatch(r"[0-9a-f]{64}", item["previous_sha256"]) is None))
                or ("pending_original_sha256" in item and (item["kind"] != "backed_up"
                    or not isinstance(item["pending_original_sha256"], str)
                    or re.fullmatch(r"[0-9a-f]{64}", item["pending_original_sha256"]) is None))):
            raise ValueError("Invalid grid ownership")
        return item
    except (ValueError, UnicodeError) as exc:
        raise OSError("Invalid grid ownership record") from exc


def _grid_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as fp:
        for chunk in iter(lambda: fp.read(131072), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _grid_owned(path: Path, rel_key: str, *, paired: bool = False) -> bool:
    if path.is_symlink() or not path.is_file():
        return False
    item = _grid_record(rel_key)
    if item is None:
        return False
    recorded = CAT_ROOT.joinpath(*item["path"].split("/"))
    if path != recorded and (not recorded.exists() or not os.path.samefile(path, recorded)):
        return False
    actual = _grid_hash(path)
    hashes = [item["sha256"]]
    if "previous_sha256" in item:
        hashes.append(item["previous_sha256"])
    parts = rel_key.split("/")
    if paired and len(parts) == 3 and parts[1] == "grid":
        for variant in ("grid_dark", "grid_light"):
            sibling_key = f"{parts[0]}/{variant}/{parts[2]}"
            sibling_path = CAT_ROOT / parts[0] / variant / parts[2]
            nrv_state._safe_art_path(CAT_ROOT, sibling_path)
            if _grid_owned(sibling_path, sibling_key):
                hashes.append(_grid_hash(sibling_path))
    return actual in hashes


def _install_grid_tile(
    src_file: Path,
    dst: Path,
    cat_name: str,
    managed: dict[str, str],
) -> bool:
    """Install a tile only when its destination is new or still owned."""
    if not src_file.is_file() or src_file.is_symlink():
        return False
    try:
        nrv_state._safe_art_path(CAT_ROOT, dst, create_parent=True)
    except OSError as exc:
        if exc.errno is not None:
            raise
        return False
    rel_key = f"{cat_name}/{dst.parent.name}/{dst.name}"
    parts = rel_key.split("/")
    if (len(parts) != 3 or not all(is_safe_name(part) for part in parts)
            or parts[1] not in ("grid", "grid_dark", "grid_light")
            or dst != CAT_ROOT / parts[0] / parts[1] / parts[2]):
        return False
    entry = _grid_record(rel_key)
    if entry and entry["path"] != rel_key:
        recorded = CAT_ROOT.joinpath(*entry["path"].split("/"))
        if dst.exists():
            if not recorded.exists() or not os.path.samefile(dst, recorded):
                return False
        elif recorded.exists():
            return False
    if entry and entry["kind"] == "copied":
        return False
    pending = entry.get("pending_original_sha256") if entry else None
    backup: Path | None = None
    pending_retry = False
    original_bytes: bytes | None = None
    if pending:
        backup = BK_DIR / "grid-orig" / cat_name / dst.name
        nrv_state._safe_art_path(BK_DIR, backup, create_parent=True)
        if not dst.is_file():
            return False
        current = _grid_hash(dst)
        if current == pending:
            if backup.exists():
                if _grid_hash(backup) != pending:
                    raise OSError("Conflicting pending grid backup")
            else:
                original_bytes = dst.read_bytes()
                if hashlib.sha256(original_bytes).hexdigest() != pending:
                    return False
            pending_retry = True
        elif _grid_owned(dst, rel_key, paired=True):
            if not backup.is_file() or _grid_hash(backup) != pending:
                raise OSError("Missing pending grid backup")
        else:
            return False
    if dst.exists() and entry and not pending_retry and not _grid_owned(dst, rel_key, paired=True):
        return False
    if dst.exists() and entry is None:
        # Adopt legacy tiles only after an independent byte-for-byte regeneration.
        if isinstance(managed, _GridManaged):
            old_key = managed.folded.get(rel_key.casefold())
            had_legacy = rel_key.casefold() in managed.folded
        else:
            matches = [key for key in managed if key.casefold() == rel_key.casefold()]
            old_key = matches[0] if len(matches) == 1 else None
            had_legacy = bool(matches)
        if had_legacy:
            if old_key is None or managed[old_key] not in ("created", "backed_up"):
                return False
            old_parts = old_key.split("/")
            if len(old_parts) != 3 or not all(is_safe_name(part) for part in old_parts):
                return False
            old_path = CAT_ROOT.joinpath(*old_parts)
            if old_path != dst and (not old_path.exists() or not os.path.samefile(old_path, dst)):
                return False
            kind = managed[old_key]
            if kind == "backed_up":
                old_backup = BK_DIR / "grid-orig" / cat_name / dst.name
                nrv_state._safe_art_path(BK_DIR, old_backup)
                if not old_backup.is_file():
                    return False
            if not _equivalent_generated_png(dst, src_file):
                return False
            record = {"path": rel_key, "kind": kind, "sha256": _grid_hash(dst)}
            path = _grid_record_path(rel_key)
            nrv_state._safe_art_path(BK_DIR, path, create_parent=True)
            nrv_state.atomic_write_bytes(path, (json.dumps(record, sort_keys=True) + "\n").encode("utf-8"), verify=True)
            return True
        if dst.parent.name != "grid":
            return False
        backup = BK_DIR / "grid-orig" / cat_name / dst.name
        nrv_state._safe_art_path(BK_DIR, backup, create_parent=True)
        if backup.exists():
            return False
        original_bytes = dst.read_bytes()
        pending = hashlib.sha256(original_bytes).hexdigest()
        pending_retry = True
        kind = "backed_up"
    else:
        kind = entry["kind"] if entry else "created"
    src_bytes = src_file.read_bytes()
    digest = hashlib.sha256(src_bytes).hexdigest()
    path = _grid_record_path(rel_key)
    nrv_state._safe_art_path(BK_DIR, path, create_parent=True)
    if entry and not pending_retry and dst.is_file() and entry["sha256"] == digest and _grid_hash(dst) == digest:
        if pending or "previous_sha256" in entry:
            settled = {key: value for key, value in entry.items()
                       if key not in ("pending_original_sha256", "previous_sha256")}
            nrv_state.atomic_write_bytes(path, (json.dumps(settled, sort_keys=True) + "\n").encode("utf-8"), verify=True)
        managed[rel_key] = kind
        return True
    record = {"path": rel_key, "kind": kind, "sha256": digest}
    if entry and dst.is_file() and not pending_retry:
        current_hash = _grid_hash(dst)
        if current_hash != digest:
            record["previous_sha256"] = current_hash
    if pending_retry and pending:
        record["pending_original_sha256"] = pending
    nrv_state.atomic_write_bytes(path, (json.dumps(record, sort_keys=True) + "\n").encode("utf-8"), verify=True)
    if original_bytes is not None and backup is not None:
        nrv_state.atomic_write_bytes(backup, original_bytes, verify=True)
    nrv_state.atomic_write_bytes(dst, src_bytes, verify=True)
    if "pending_original_sha256" in record or "previous_sha256" in record:
        record.pop("pending_original_sha256", None)
        record.pop("previous_sha256", None)
        nrv_state.atomic_write_bytes(path, (json.dumps(record, sort_keys=True) + "\n").encode("utf-8"), verify=True)
    managed[rel_key] = kind
    return True



def _render_grid_into(render: Any, args: tuple[Any, ...], dst: Path, cat_name: str,
                      managed: dict[str, str], **kwargs: Any) -> bool:
    with tempfile.TemporaryDirectory(prefix="nrv-grid-render-") as temp:
        staged = Path(temp) / "tile.png"
        return bool(render(*args, staged, **kwargs) and _install_grid_tile(staged, dst, cat_name, managed))


def build_console_grids(res: str, force: bool = False) -> int:
    del force  # Backups are unconditional for non-NRV_Grid art; console renders are fast & fresh
    matched = discover_console_folders()
    if not matched:
        return 0
    safe_names, _skipped = detect_grid_name_collisions(sorted(matched.keys()))
    if not safe_names:
        return 0

    folder_cat = CAT_ROOT / "Folder"
    is_light = active_is_light()
    built = 0
    managed = _load_grid_managed()

    unique_aids = sorted({v for n in safe_names if (v := matched[n]) is not None})
    unknown_names = [n for n in safe_names if matched[n] is None]
    cache: dict[tuple[str, str, bool], Path] = {}
    unknown_cache: dict[tuple[str, str, bool], Path] = {}

    with tempfile.TemporaryDirectory(prefix="nrv_cgrid_") as td:
        td_p = Path(td)
        total_items = len(unique_aids) + len(unknown_names)
        done_items = 0

        for aid in unique_aids:
            assert aid is not None
            src = CONSOLES_ROOT / f"{aid}.png"
            if not is_valid_png(src):
                done_items += 1
                continue
            tag = CONSOLE_TAGS.get(aid) or aid.upper()
            for mode in ("dark", "light"):
                for foc in (False, True):
                    suf = "_focused" if foc else ""
                    out_tmp = td_p / f"{aid}_{mode}{suf}.png"
                    if render_tile(src, tag, mode, res, foc, False, out_tmp):
                        cache[(aid, mode, foc)] = out_tmp
            done_items += 1
            if done_items == 1 or done_items % 3 == 0 or done_items == total_items:
                print(f"Building console carousel art: {done_items}/{total_items}", flush=True)

        for uname in unknown_names:
            for mode in ("dark", "light"):
                for foc in (False, True):
                    suf = "_focused" if foc else ""
                    out_tmp = td_p / f"unk_{done_items}_{mode}{suf}.png"
                    if render_unknown_console_tile(uname, mode, res, foc, out_tmp):
                        unknown_cache[(uname, mode, foc)] = out_tmp
            done_items += 1
            if done_items == 1 or done_items % 3 == 0 or done_items == total_items:
                print(f"Building console carousel art: {done_items}/{total_items}", flush=True)

        # muOS grid.c fallback for non-ROM subfolders (e.g. z_Movies): Folder/grid/default*.png.
        # Guard case-insensitively (FAT/exFAT SD) against folders named default/default_focused,
        # and skip if Folder/grid/ already contains user non-PNG art (.jpg/.svg/.apng).
        has_default_collision = bool({n.casefold() for n in safe_names} & {"default", "default_focused"})
        install_folder_default = (not has_default_collision) and (not _has_non_png_grid_art(folder_cat / "grid"))
        folder_default_cache: dict[tuple[str, bool], Path] = {}
        if install_folder_default:
            for mode in ("dark", "light"):
                for foc in (False, True):
                    suf = "_focused" if foc else ""
                    out_tmp = td_p / f"folder_default_{mode}{suf}.png"
                    if render_unknown_console_tile(
                        "Folder", mode, res, foc, out_tmp,
                        label_override="FOLDER", monogram_override="DIR",
                    ):
                        folder_default_cache[(mode, foc)] = out_tmp

        for mode, sub in (("dark", "grid_dark"), ("light", "grid_light")):
            dst_dirs = [folder_cat / sub]
            if (mode == "light" and is_light) or (mode == "dark" and not is_light):
                dst_dirs.append(folder_cat / "grid")
            for dd in dst_dirs:
                dd.mkdir(parents=True, exist_ok=True)
                for fname in safe_names:
                    aid = matched[fname]
                    for foc in (False, True):
                        if aid is not None:
                            src_tmp = cache.get((aid, mode, foc))
                        else:
                            src_tmp = unknown_cache.get((fname, mode, foc))
                        if not src_tmp:
                            continue
                        suf = "_focused" if foc else ""
                        dst = dd / f"{fname}{suf}.png"
                        if _install_grid_tile(src_tmp, dst, "Folder", managed):
                            built += 1
                if install_folder_default:
                    for foc in (False, True):
                        src_tmp = folder_default_cache.get((mode, foc))
                        if not src_tmp:
                            continue
                        suf = "_focused" if foc else ""
                        dst = dd / f"default{suf}.png"
                        if _install_grid_tile(src_tmp, dst, "Folder", managed):
                            built += 1

    if managed:
        _save_grid_managed(managed)
    return built


def _load_game_cache() -> dict[str, dict[str, Any]]:
    cache_path = BK_DIR / "game_grid_cache.json"
    if cache_path.is_symlink() or not cache_path.is_file():
        return {}
    try:
        loaded = json.loads(cache_path.read_text(encoding="utf-8"))
        entries = loaded.get("entries") if isinstance(loaded, dict) else None
        if isinstance(entries, dict):
            return entries
    except (OSError, ValueError, json.JSONDecodeError):
        pass
    return {}


def _save_game_cache(entries: dict[str, dict[str, Any]]) -> None:
    cache_path = BK_DIR / "game_grid_cache.json"
    nrv_state.atomic_write_text(
        cache_path,
        json.dumps({"version": 1, "renderer_version": RENDERER_VERSION, "entries": entries}, indent=2, sort_keys=True)
        + "\n",
    )


def _select_game_cover_source(bp: Path, bk_raw_dir: Path) -> Path:
    """Prefer raw backup over framed card, UNLESS `bp` is a newer unframed re-scraped cover."""
    raw_cand = bk_raw_dir / bp.name
    if is_valid_png(raw_cand):
        try:
            if not has_nrv_tag(bp) and bp.stat().st_mtime_ns > raw_cand.stat().st_mtime_ns:
                return bp
        except OSError:
            pass
        return raw_cand
    return bp


def build_game_grids(
    res: str,
    target_sys: str | None = None,
    force: bool = False,
    active_only: bool = False,
) -> int:
    if not CAT_ROOT.is_dir():
        return 0
    if target_sys is not None and not is_safe_name(target_sys):
        return 0
    is_light = active_is_light()
    # Discover active ROM folders so we don't waste time rendering defaults for 70+ empty
    # muOS skeleton system dirs the user doesn't use, while always covering systems with
    # box/ art, matching ROM folders, or media/video/audio/book catalogue dirs.
    rom_folders = discover_console_folders()
    rom_aids = {v for v in rom_folders.values() if v}
    rom_names_cf = {k.casefold() for k in rom_folders}

    systems: list[Path] = []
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
        box_d = d / "box"
        has_box = box_d.is_dir() and not box_d.is_symlink() and any(
            not p.name.startswith(".") and p.suffix.lower() == ".png" for p in box_d.iterdir()
        )
        aid_d = resolve_aid(d.name)
        is_media = _default_media_monogram(d.name) in ("VID", "AUD", "DOC")
        if target_sys or has_box or is_media or (aid_d and aid_d in rom_aids) or (d.name.casefold() in rom_names_cf):
            systems.append(d)

    managed = _load_grid_managed()
    cache = _load_game_cache()
    active_mode = "light" if is_light else "dark"
    palettes = [("light", "grid_light"), ("dark", "grid_dark")] if is_light else [("dark", "grid_dark"), ("light", "grid_light")]
    if active_only:
        palettes = palettes[:1]

    total_built = 0
    total_failed = 0
    for sdir in systems:
        sname = sdir.name
        box_dir = sdir / "box"
        bk_raw_dir = BK_DIR / "game-box" / sname

        cand_by_stem: dict[str, Path] = {}
        ordered_stems: list[str] = []
        if box_dir.is_dir() and not box_dir.is_symlink():
            for bp in sorted(box_dir.glob("*.png")):
                if bp.name.startswith(".") or not is_valid_png(bp):
                    continue
                src = _select_game_cover_source(bp, bk_raw_dir)
                stem = bp.stem
                if stem not in cand_by_stem:
                    cand_by_stem[stem] = src
                    ordered_stems.append(stem)

        safe_stems, _skipped = detect_grid_name_collisions(ordered_stems)
        # Case-insensitive (FAT/exFAT) filter so a game stem named default/Default/default_focused
        # never collides with the fallback default*.png tiles installed below.
        safe_stems = [s for s in safe_stems if s.casefold() not in ("default", "default_focused")]

        aid = resolve_aid(sname) or ""
        short_tag = (aid.upper() if aid else sname.upper())[:20]
        act_dir = sdir / "grid"
        act_dir.mkdir(parents=True, exist_ok=True)
        for _mode, sub in palettes:
            (sdir / sub).mkdir(parents=True, exist_ok=True)

        # <System>/grid/default*.png fallback (muOS grid.c): console art when the system's
        # console PNG exists, otherwise a media-monogram badge tile (video/music/books/etc.).
        install_sys_default = not _has_non_png_grid_art(act_dir)
        console_src: Path | None = None
        if aid:
            cand_console = CONSOLES_ROOT / f"{aid}.png"
            if is_valid_png(cand_console):
                console_src = cand_console
        default_sig: dict[str, Any] = {
            "src_path": "",
            "src_size": 0,
            "src_mtime_ns": 0,
            "res": res,
            "renderer_version": RENDERER_VERSION,
        }
        if console_src is not None:
            try:
                cst = console_src.stat()
                default_sig = {
                    "src_path": str(console_src),
                    "src_size": cst.st_size,
                    "src_mtime_ns": cst.st_mtime_ns,
                    "res": res,
                    "renderer_version": RENDERER_VERSION,
                }
            except OSError:
                pass

        unk_label = sname.strip()[:18].upper()
        unk_mono = _default_media_monogram(sname)
        for mode, sub in palettes if install_sys_default else []:
            out_dir = sdir / sub
            p_norm = out_dir / "default.png"
            p_foc = out_dir / "default_focused.png"
            cache_key = f"{sname}|__default__|{mode}"
            cached_hit = (
                not force
                and p_norm.is_file()
                and not p_norm.is_symlink()
                and p_foc.is_file()
                and not p_foc.is_symlink()
                and cache.get(cache_key) == default_sig
                and _grid_owned(p_norm, f"{sname}/{sub}/{p_norm.name}")
                and _grid_owned(p_foc, f"{sname}/{sub}/{p_foc.name}")
            )
            if cached_hit:
                ok_norm, ok_foc = True, True
            elif console_src is not None:
                ok_norm = _render_grid_into(render_tile, (console_src, short_tag, mode, res, False, False), p_norm, sname, managed)
                ok_foc = _render_grid_into(render_tile, (console_src, short_tag, mode, res, True, False), p_foc, sname, managed)
            else:
                ok_norm = _render_grid_into(render_unknown_console_tile, (sname, mode, res, False), p_norm, sname, managed,
                                            label_override=unk_label, monogram_override=unk_mono)
                ok_foc = _render_grid_into(render_unknown_console_tile, (sname, mode, res, True), p_foc, sname, managed,
                                           label_override=unk_label, monogram_override=unk_mono)
            if ok_norm and ok_foc:
                cache[cache_key] = default_sig

            if mode == active_mode and ok_norm and ok_foc:
                _install_grid_tile(p_norm, act_dir / "default.png", sname, managed)
                _install_grid_tile(p_foc, act_dir / "default_focused.png", sname, managed)

        if safe_stems:
            print(f"Building {sname} carousel ({len(safe_stems)} games)...", flush=True)
        for idx, stem in enumerate(safe_stems, 1):
            src = cand_by_stem[stem]
            try:
                st = src.stat()
                src_sig = {
                    "src_path": str(src),
                    "src_size": st.st_size,
                    "src_mtime_ns": st.st_mtime_ns,
                    "res": res,
                    "renderer_version": RENDERER_VERSION,
                }
            except OSError:
                total_failed += 1
                continue

            active_ok = False
            for mode, sub in palettes:
                out_dir = sdir / sub
                p_norm = out_dir / f"{stem}.png"
                p_foc = out_dir / f"{stem}_focused.png"
                cache_key = f"{sname}|{stem}|{mode}"
                cached_hit = (
                    not force
                    and p_norm.is_file()
                    and not p_norm.is_symlink()
                    and p_foc.is_file()
                    and not p_foc.is_symlink()
                    and cache.get(cache_key) == src_sig
                    and _grid_owned(p_norm, f"{sname}/{sub}/{p_norm.name}")
                    and _grid_owned(p_foc, f"{sname}/{sub}/{p_foc.name}")
                )

                if cached_hit:
                    ok_norm, ok_foc = True, True
                else:
                    ok_norm = _render_grid_into(render_tile, (src, short_tag, mode, res, False, True), p_norm, sname, managed)
                    ok_foc = _render_grid_into(render_tile, (src, short_tag, mode, res, True, True), p_foc, sname, managed)
                    if ok_norm and ok_foc:
                        cache[cache_key] = src_sig

                if mode == active_mode:
                    if ok_norm and ok_foc:
                        cp1 = _install_grid_tile(p_norm, act_dir / p_norm.name, sname, managed)
                        cp2 = _install_grid_tile(p_foc, act_dir / p_foc.name, sname, managed)
                        active_ok = cp1 and cp2
                    else:
                        active_ok = False

            if active_ok:
                total_built += 1
            else:
                total_failed += 1

            if idx == 1 or idx % 5 == 0 or idx == len(safe_stems):
                print(f"{sname}: {idx}/{len(safe_stems)}", flush=True)

    if managed:
        _save_grid_managed(managed)
    if cache:
        _save_game_cache(cache)
    if total_failed:
        print(f"Warning: {total_failed} game carousel tile(s) failed to render.", file=sys.stderr)
    return total_built


def _legacy_grid_render(system: Path, name: str, mode: str, res: str,
                        folders: dict[str, str | None]) -> bytes | None:
    """Regenerate only a standard legacy tile from the current source artwork."""
    if not name.endswith(".png") or not _magick_available():
        return None
    stem = name[:-4]
    focused = stem.endswith("_focused")
    base = stem[:-8] if focused else stem
    if not is_safe_name(base):
        return None
    render: Any = render_tile
    args: tuple[Any, ...]
    kwargs: dict[str, Any] = {}
    if system.name == "Folder":
        if base in folders:
            aid = folders[base]
            if aid is not None:
                image = CONSOLES_ROOT / f"{aid}.png"
                if not is_valid_png(image):
                    return None
                args = (image, CONSOLE_TAGS.get(aid) or aid.upper(), mode, res, focused, False)
            else:
                render = render_unknown_console_tile
                args = (base, mode, res, focused)
        elif base == "default" and "default" not in {name.casefold() for name in folders}:
            render = render_unknown_console_tile
            args = ("Folder", mode, res, focused)
            kwargs = {"label_override": "FOLDER", "monogram_override": "DIR"}
        else:
            return None
    else:
        aid = resolve_aid(system.name)
        tag = (aid.upper() if aid else system.name.upper())[:20]
        if base == "default":
            image = CONSOLES_ROOT / f"{aid}.png" if aid else None
            if image is not None and is_valid_png(image):
                args = (image, tag, mode, res, focused, False)
            else:
                render = render_unknown_console_tile
                args = (system.name, mode, res, focused)
                kwargs = {"label_override": system.name.strip()[:18].upper(),
                          "monogram_override": _default_media_monogram(system.name)}
        else:
            box = system / "box"
            if box.is_symlink() or not box.is_dir():
                return None
            cover = box / f"{base}.png"
            # A game can itself have a name ending in _focused.
            if focused and not cover.is_file():
                cover = box / f"{stem}.png"
                focused = False
            if cover.is_symlink() or not is_valid_png(cover):
                return None
            image = _select_game_cover_source(cover, BK_DIR / "game-box" / system.name)
            args = (image, tag, mode, res, focused, True)
    try:
        with tempfile.TemporaryDirectory(prefix="nrv-grid-legacy-") as temp:
            output = Path(temp) / "tile.png"
            if not render(*args, output, **kwargs):
                raise OSError("Legacy grid render failed")
            return output.read_bytes()
    except (ValueError, TypeError, KeyError):
        return None


def _adopt_legacy_grid(path: Path, managed: dict[str, str], modes: tuple[str, ...], res: str,
                       folders: dict[str, str | None], cache: dict[tuple[str, str, str], bytes | None]) -> bool:
    if path.is_symlink() or not path.is_file() or not path.name.endswith(".png"):
        return False
    system = path.parent.parent
    rel_key = f"{system.name}/{path.parent.name}/{path.name}"
    folded = managed.folded if isinstance(managed, _GridManaged) else {key.casefold() for key in managed}
    if rel_key.casefold() not in folded or _grid_record(rel_key) is not None:
        return False
    for mode in modes:
        key = (system.name, path.name, mode)
        if key not in cache:
            cache[key] = _legacy_grid_render(system, path.name, mode, res, folders)
        fresh = cache[key]
        if fresh is None:
            continue
        with tempfile.TemporaryDirectory(prefix="nrv-grid-compare-") as temp:
            output = Path(temp) / "tile.png"
            output.write_bytes(fresh)
            if _equivalent_generated_png(path, output) and _install_grid_tile(output, path, system.name, managed):
                return True
    return False


def _legacy_folder_copy(src: Path, dst: Path, managed: dict[str, str]) -> bool:
    """An old renderer can produce different pixels. Only reuse a retained copy."""
    if dst.parent != CAT_ROOT / "Folder/grid" or not dst.name.endswith(".png"):
        return False
    if not isinstance(managed, _GridManaged) or src.parent.name not in ("grid_dark", "grid_light"):
        return False
    other = dst.parent.parent / ("grid_light" if src.parent.name == "grid_dark" else "grid_dark") / dst.name
    paths = (dst, src, other)
    for path in paths:
        key = path.relative_to(CAT_ROOT).as_posix()
        if managed.get(key) != "created" or managed.folded.get(key.casefold()) != key:
            return False
        if path.is_symlink() or not path.is_file():
            return False
        nrv_state._safe_art_path(CAT_ROOT, path)
        record = _grid_record(key)
        if record is not None and (
            record["kind"] != "created" or record["path"] != key
            or "previous_sha256" in record or "pending_original_sha256" in record
            or record["sha256"] != _grid_hash(path)
        ):
            return False
        if path.stat().st_nlink != 1 or nrv_state.read_png_text(path, NRV_GRID_KEY) != NRV_GRID_VAL:
            return False
        try:
            _canonical_grid_png(path)
        except (ValueError, struct.error):
            return False
    return _grid_hash(dst) == _grid_hash(other) != _grid_hash(src)


def _snapshot_legacy_folder(dst: Path, record: dict[str, str] | None) -> None:
    """Keep the original files outside the generated-tile and restore manifests."""
    paths = [dst.parent.parent / group / dst.name for group in ("grid", "grid_dark", "grid_light")]
    key = dst.relative_to(CAT_ROOT).as_posix()
    if record is not None:
        paths.append(_grid_record_path(key))
    for path in paths:
        nrv_state._safe_art_path(BK_DIR if path.is_relative_to(BK_DIR) else CAT_ROOT, path)
        if path.stat().st_nlink != 1:
            raise OSError("Unsafe legacy tile source")
        backup = BK_DIR / "legacy-grid-copies" / path.parent.name / path.name
        nrv_state._safe_art_path(BK_DIR, backup, create_parent=True)
        if not backup.exists():
            nrv_state.atomic_write_bytes(backup, path.read_bytes(), verify=True)
        if backup.stat().st_nlink != 1 or _grid_hash(backup) != _grid_hash(path):
            raise OSError("Conflicting legacy tile backup")
    if _grid_record(key) != record:
        raise OSError("Legacy tile record changed during backup")


def _copy_personal_grid(src: Path, dst: Path, cat_name: str, record: dict[str, str] | None,
                        *, legacy: bool = False) -> bool:
    """Track an untouched active copy without claiming the user's source image."""
    rel_key = f"{cat_name}/grid/{dst.name}"
    data = src.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    item = {"path": rel_key, "kind": "copied", "sha256": digest}
    path = _grid_record_path(rel_key)
    if legacy and not dst.is_file():
        return False
    if dst.is_file():
        if not legacy and (record is None or record["kind"] != "copied"):
            return False
        current_hash = _grid_hash(dst)
        if current_hash == digest:
            if record and ("previous_sha256" in record or record["sha256"] != digest):
                settled = {key: value for key, value in record.items() if key != "previous_sha256"}
                settled["sha256"] = digest
                nrv_state._safe_art_path(BK_DIR, path, create_parent=True)
                nrv_state.atomic_write_bytes(path, (json.dumps(settled, sort_keys=True) + "\n").encode("utf-8"), verify=True)
            return True
        source_preserved = False
        for variant in ("grid_dark", "grid_light"):
            sibling = CAT_ROOT / cat_name / variant / dst.name
            if sibling.is_symlink() or not sibling.is_file():
                continue
            nrv_state._safe_art_path(CAT_ROOT, sibling)
            if _grid_hash(sibling) == current_hash:
                source_preserved = True
                break
        if not source_preserved:
            return False
        if legacy:
            _snapshot_legacy_folder(dst, record)
            if _grid_hash(dst) != current_hash or _grid_hash(src) != digest:
                raise OSError("Legacy tile changed during backup")
        item["previous_sha256"] = current_hash
    nrv_state._safe_art_path(BK_DIR, path, create_parent=True)
    nrv_state.atomic_write_bytes(path, (json.dumps(item, sort_keys=True) + "\n").encode("utf-8"), verify=True)
    nrv_state._safe_art_path(CAT_ROOT, dst, create_parent=True)
    if (_grid_hash(dst) if dst.exists() else None) != item.get("previous_sha256"):
        raise OSError("Active tile changed during palette switch")
    nrv_state.atomic_write_bytes(dst, data, verify=True)
    if "previous_sha256" in item:
        del item["previous_sha256"]
        nrv_state.atomic_write_bytes(path, (json.dumps(item, sort_keys=True) + "\n").encode("utf-8"), verify=True)
    return True


def sync_grid_palette(mode: str) -> None:
    """Overlay verified tiles and untouched copies, preserving user artwork."""
    if mode not in ("dark", "light"):
        raise ValueError("Invalid grid palette")
    if not nrv_state.is_neoretro_theme(active_theme_name()):
        raise RuntimeError("Refusing grid sync without an active NeoRetro theme")
    if CAT_ROOT.is_symlink() or CAT_ROOT.parent.is_symlink():
        raise OSError("Unsafe catalogue")
    if not CAT_ROOT.is_dir():
        return
    with nrv_state.companion_lock(BK_DIR / nrv_state.LOCK_NAME) as locked:
        if not locked:
            raise OSError("Cannot lock grid palette")
        managed = _load_grid_managed()
        folders: dict[str, str | None] | None = None
        res: str | None = None
        skipped = 0
        io_errors: list[str] = []

        def on_walk_error(exc: OSError) -> None:
            io_errors.append(str(exc))
            print(f"Grid palette traversal failed: {exc}", file=sys.stderr)

        for system in CAT_ROOT.iterdir():
            if system.is_symlink() or not system.is_dir() or not is_safe_name(system.name):
                continue
            source = system / ("grid_" + mode)
            if source.is_symlink() or not source.is_dir():
                continue
            for directory, subdirs, files in os.walk(source, followlinks=False, onerror=on_walk_error):
                current = Path(directory)
                subdirs[:] = [name for name in subdirs if not (current / name).is_symlink()]
                for name in files:
                    src = current / name
                    dst = system / "grid" / src.relative_to(source)
                    if src.is_symlink() or not src.is_file() or dst.is_symlink():
                        continue
                    try:
                        nrv_state._safe_art_path(CAT_ROOT, src)
                        nrv_state._safe_art_path(CAT_ROOT, dst)
                        if current == source and is_safe_name(name):
                            src_key = f"{system.name}/{source.name}/{name}"
                            dst_key = f"{system.name}/grid/{name}"
                            needs_adoption = any(
                                _grid_record(key) is None and key.casefold() in (
                                    managed.folded if isinstance(managed, _GridManaged)
                                    else {item.casefold() for item in managed}
                                )
                                for key in (src_key, dst_key)
                            )
                            if needs_adoption:
                                if folders is None:
                                    folders = discover_console_folders()
                                    res = detect_res()
                                assert res is not None
                                cache: dict[tuple[str, str, str], bytes | None] = {}
                                _adopt_legacy_grid(src, managed, (mode,), res, folders, cache)
                                _adopt_legacy_grid(dst, managed, (mode, "dark" if mode == "light" else "light"),
                                                   res, folders, cache)
                            source_owned = _grid_owned(src, src_key)
                            target_record = _grid_record(dst_key)
                            if (needs_adoption and (not source_owned or target_record is None)
                                    and _legacy_folder_copy(src, dst, managed)):
                                if not _copy_personal_grid(src, dst, system.name, target_record, legacy=True):
                                    skipped += 1
                            elif source_owned:
                                if target_record and target_record["kind"] == "copied":
                                    if not dst.exists() or _grid_owned(dst, dst_key):
                                        if not _copy_personal_grid(src, dst, system.name, target_record):
                                            skipped += 1
                                    else:
                                        skipped += 1
                                elif dst.exists() and target_record is None:
                                    skipped += 1
                                elif not _install_grid_tile(src, dst, system.name, managed):
                                    skipped += 1
                            elif target_record and target_record["kind"] == "copied":
                                if not dst.exists() or _grid_owned(dst, dst_key):
                                    if not _copy_personal_grid(src, dst, system.name, target_record):
                                        skipped += 1
                                else:
                                    skipped += 1
                            elif not dst.exists() and target_record is None:
                                _copy_personal_grid(src, dst, system.name, None)
                            else:
                                skipped += 1
                        elif not dst.exists():
                            nrv_state._safe_art_path(CAT_ROOT, dst, create_parent=True)
                            nrv_state.atomic_write_bytes(dst, src.read_bytes(), verify=True)
                    except (OSError, ValueError) as exc:
                        io_errors.append(f"{system.name}/{name}: {exc}")
                        print(f"Grid palette failed {system.name}/{name}: {exc}", file=sys.stderr)
        if managed:
            _save_grid_managed(managed)
        if skipped:
            print(f"Grid palette kept {skipped} unverified or user-modified file(s).", file=sys.stderr)
        if io_errors:
            raise OSError(f"Grid palette sync failed for {len(io_errors)} file(s)")


def restore_grids() -> dict[str, Any]:
    """Restore originals and remove generated tiles only with content proof."""
    restored = 0
    removed = 0
    errors: list[str] = []
    unresolved = False
    with nrv_state.companion_lock(BK_DIR / nrv_state.LOCK_NAME):
        records = BK_DIR / ".grid-owned"
        owned: dict[str, dict[str, str]] = {}
        if records.is_symlink() or (records.exists() and not records.is_dir()):
            return {"ok": False, "restored": 0, "removed": 0, "errors": ["unsafe grid ownership directory"]}
        if records.is_dir():
            try:
                for path in records.iterdir():
                    if (not path.is_symlink() and path.is_file()
                            and re.fullmatch(r"\.[0-9a-f]{64}\.json\.[a-z0-9_]{8}", path.name)):
                        continue
                    if path.is_symlink() or not path.is_file() or re.fullmatch(r"[0-9a-f]{64}\.json", path.name) is None:
                        raise OSError("Invalid grid ownership entry")
                    raw = json.loads(path.read_text(encoding="utf-8"))
                    if not isinstance(raw, dict) or not isinstance(raw.get("path"), str):
                        raise ValueError("Invalid grid ownership entry")
                    key = raw["path"]
                    parts = key.split("/")
                    if (len(parts) != 3 or not all(is_safe_name(part) for part in parts)
                            or parts[1] not in ("grid", "grid_dark", "grid_light")
                            or _grid_record_path(key) != path or key.casefold() in owned):
                        raise ValueError("Invalid grid ownership path")
                    entry = _grid_record(key)
                    if entry is None:
                        raise ValueError("Missing grid ownership entry")
                    owned[key.casefold()] = entry
            except (OSError, ValueError, UnicodeError) as exc:
                return {"ok": False, "restored": 0, "removed": 0, "errors": [str(exc)]}
        # Verify the complete set before removing a sibling that proves active ownership.
        verified: dict[str, str] = {}
        for entry in owned.values():
            if entry["kind"] not in ("created", "backed_up"):
                continue
            key = entry["path"]
            target = CAT_ROOT.joinpath(*key.split("/"))
            try:
                nrv_state._safe_art_path(CAT_ROOT, target)
                if target.is_file() and _grid_owned(target, key, paired=True):
                    verified[key.casefold()] = _grid_hash(target)
            except OSError as exc:
                errors.append(f"verify {key}: {exc}")

        for entry in owned.values():
            if entry["kind"] != "created":
                continue
            key = entry["path"]
            expected = verified.get(key.casefold())
            if expected is None:
                continue
            target = CAT_ROOT.joinpath(*key.split("/"))
            try:
                nrv_state._safe_art_path(CAT_ROOT, target)
                if target.is_file() and _grid_hash(target) == expected:
                    target.unlink()
                    removed += 1
            except OSError as exc:
                errors.append(f"remove {key}: {exc}")

        def restore_one(bk_file: Path, cat_name: str) -> None:
            nonlocal restored, unresolved
            dst = CAT_ROOT / cat_name / "grid" / bk_file.name
            key = f"{cat_name}/grid/{bk_file.name}"
            try:
                nrv_state._safe_art_path(CAT_ROOT, dst, create_parent=True)
                if dst.exists():
                    expected = verified.get(key.casefold())
                    if expected is None or _grid_hash(dst) != expected:
                        unresolved = True
                        return
                nrv_state.atomic_write_bytes(dst, bk_file.read_bytes(), verify=True)
                restored += 1
            except OSError as exc:
                errors.append(f"restore {key}: {exc}")

        grid_orig_root = BK_DIR / "grid-orig"
        if grid_orig_root.is_dir() and not grid_orig_root.is_symlink():
            for cat_dir in sorted(grid_orig_root.iterdir()):
                if cat_dir.is_symlink() or not cat_dir.is_dir() or not is_safe_name(cat_dir.name):
                    continue
                for bk_file in sorted(cat_dir.iterdir()):
                    if not bk_file.is_symlink() and bk_file.is_file() and is_safe_name(bk_file.name):
                        restore_one(bk_file, cat_dir.name)
        legacy = BK_DIR / "Folder/grid"
        if legacy.is_dir() and not legacy.is_symlink():
            for bk_file in sorted(legacy.iterdir()):
                if not bk_file.is_symlink() and bk_file.is_file() and is_safe_name(bk_file.name):
                    restore_one(bk_file, "Folder")
        for key in _load_grid_managed():
            parts = key.split("/")
            if (len(parts) != 3 or not all(is_safe_name(part) for part in parts)
                    or parts[1] not in ("grid", "grid_dark", "grid_light")):
                unresolved = True
                continue
            if key.casefold() not in owned:
                target = CAT_ROOT.joinpath(*parts)
                if target.exists() or target.is_symlink():
                    unresolved = True
        if not errors and not unresolved:
            for stale in (BK_DIR / "grid_managed.json", BK_DIR / "game_grid_cache.json"):
                if stale.is_file() and not stale.is_symlink():
                    stale.unlink(missing_ok=True)
    return {"ok": len(errors) == 0, "restored": restored, "removed": removed, "errors": errors}


# (folder inside <theme>/<res>, active file, List source, Carousel source)
EXPLORE_LAYOUT_FILES = (
    ("image/wall", "muxplore.png", "muxplore_list.png", "muxplore_carousel.png"),
    ("scheme", "muxplore.ini", "muxplore_list.ini", "muxplore_carousel.ini"),
)


def _atomic_copy_with_mtime_bump(src: Path, dst: Path) -> bool:
    """Atomically copy `src` to `dst` with >=+2s mtime bump, skipping if bytes already match."""
    if not nrv_state.is_safe_target(dst) or not src.is_file() or src.is_symlink():
        return False
    src_bytes = src.read_bytes()
    if dst.is_file() and not dst.is_symlink():
        try:
            if dst.read_bytes() == src_bytes:
                return False
        except OSError:
            pass

    try:
        prev_mtime = int(dst.stat().st_mtime) if dst.exists() else 0
    except OSError:
        prev_mtime = 0

    fd, tmp_path = tempfile.mkstemp(prefix=f".{dst.name}.", dir=str(dst.parent))
    try:
        with os.fdopen(fd, "wb") as fp:
            fp.write(src_bytes)
            fp.flush()
            os.fsync(fp.fileno())
        os.chmod(tmp_path, 0o644)
        new_mtime = max(int(time.time()), prev_mtime + 2)
        try:
            os.utime(tmp_path, (new_mtime, new_mtime))
        except OSError as exc:
            print(f"Warning: could not bump mtime on {dst}: {exc}", file=sys.stderr)
        os.replace(tmp_path, dst)
        return True
    except BaseException:
        Path(tmp_path).unlink(missing_ok=True)
        raise


def refresh_explore_layout(themes: list[tuple[Path, str]], res: str) -> int:
    """Restore a saved carousel after Archive Manager installs standalone List assets."""
    if not nrv_state.is_neoretro_theme(active_theme_name()) or nrv_state.explore_layout_warning(STORAGE):
        return 0
    mode = nrv_state.parse_env(nrv_state.CONFIG_FILE).get("EXPLORE_MODE")
    if mode not in ("hybrid", "carousel") or nrv_state.load_state(BK_DIR).get("explore_mode") != mode:
        return 0
    if GRID_CFG.is_symlink() or not GRID_CFG.is_file() or GRID_CFG.read_bytes().strip() != b"1":
        return 0

    changed = 0
    for theme, variant in themes:
        if theme.parent != THEME_ROOT or theme.is_symlink() or nrv_state.neoretro_theme_mode(theme.name) != variant:
            continue
        # A custom or incomplete pair is left intact. A partial copy can resume on the next run.
        pair = []
        for sub, active, plain, carousel in EXPLORE_LAYOUT_FILES:
            folder = theme / res / sub
            live, stock, target = (folder / name for name in (active, plain, carousel))
            if any(not p.is_file() or p.resolve() != theme.resolve() / p.relative_to(theme)
                   for p in (live, stock, target)):
                break
            current = live.read_bytes()
            if current == target.read_bytes():
                continue
            if current != stock.read_bytes():
                break
            pair.append((target, live))
        else:
            for src, dst in pair:
                changed += int(_atomic_copy_with_mtime_bump(src, dst))
    return changed


def swap_explore_layout(carousel: bool) -> int:
    """Atomically swap List or Carousel Explore wall and scheme over active muxplore files.

    Skips rewriting files whose bytes already match (prevents mtime drift on repeat runs),
    and only touches `theme/active` when the active theme is NeoRetro Dark/Light.
    """
    active_name = active_theme_name()
    themes_to_touch = list(nrv_state.ALL_NEORETRO_THEME_DIRS)
    if active_name is None or nrv_state.is_neoretro_theme(active_name):
        themes_to_touch.append("active")

    changed = 0
    for tname in themes_to_touch:
        tdir = THEME_ROOT / tname
        if not tdir.is_dir():
            continue
        for res_dir in tdir.iterdir():
            if res_dir.is_symlink() or not res_dir.is_dir():
                continue
            for sub, active_name_f, list_name, carousel_name in EXPLORE_LAYOUT_FILES:
                sub_dir = res_dir / sub
                if sub_dir.is_symlink() or not sub_dir.is_dir():
                    continue
                src = sub_dir / (carousel_name if carousel else list_name)
                dst = sub_dir / active_name_f
                if src.is_file() and not src.is_symlink() and not dst.is_symlink():
                    if _atomic_copy_with_mtime_bump(src, dst):
                        changed += 1
    return changed


def _is_under_any_root(path: Path, roots: tuple[Path, ...]) -> Path | None:
    """Return matching ROM root if `path` is strictly nested inside one of `roots` (without resolving missing mounts)."""
    p_parts = path.parts
    for r in roots:
        r_parts = r.parts
        if len(p_parts) > len(r_parts) + 1 and p_parts[: len(r_parts)] == r_parts:
            return r
    return None


def _read_nogrid_manifest() -> list[str]:
    if NOGRID_MANIFEST.is_symlink() or not NOGRID_MANIFEST.is_file():
        return []
    out: list[str] = []
    seen: set[str] = set()
    for ln in NOGRID_MANIFEST.read_text(encoding="utf-8", errors="ignore").splitlines():
        raw = ln.strip()
        if raw and raw not in seen:
            seen.add(raw)
            out.append(raw)
    return out


def _write_nogrid_manifest(paths: list[str]) -> None:
    if paths:
        nrv_state.atomic_write_text(NOGRID_MANIFEST, "\n".join(paths) + "\n")
    elif NOGRID_MANIFEST.exists() and not NOGRID_MANIFEST.is_symlink():
        NOGRID_MANIFEST.unlink(missing_ok=True)


def _iter_rom_subdirs(rom_root: Path) -> list[Path]:
    """Return all safe system folders AND nested subdirectories under `rom_root` (non-symlink, non-hidden)."""
    dirs: list[Path] = []
    if rom_root.is_symlink() or not rom_root.is_dir():
        return dirs
    stack: list[Path] = []
    try:
        for child in sorted(rom_root.iterdir()):
            if child.is_symlink() or not child.is_dir():
                continue
            if not is_safe_name(child.name) or child.name in SKIP_DIR_NAMES:
                continue
            stack.append(child)
    except OSError:
        return dirs

    while stack:
        cur = stack.pop(0)
        dirs.append(cur)
        try:
            for sub in sorted(cur.iterdir()):
                if sub.is_symlink() or not sub.is_dir():
                    continue
                if not is_safe_name(sub.name) or sub.name in SKIP_DIR_NAMES:
                    continue
                stack.append(sub)
        except OSError:
            continue
    return dirs


def _is_neoretro_nogrid(path: Path) -> bool:
    root = _is_under_any_root(path, ROM_ROOTS)
    if root is None or ".." in path.parts or path.is_symlink():
        return False
    for parent in path.parents:
        if parent.is_symlink():
            return False
        if parent == root:
            break
    if not path.is_file():
        return False
    try:
        with path.open("rb") as f:
            return f.read(len(NOGRID_MARKER) + 1) == NOGRID_MARKER.encode("ascii")
    except OSError:
        return False


def manage_nogrid(enable_hybrid: bool) -> dict[str, Any]:
    """Manage `.nogrid` markers across ROM system folders and nested subdirs safely.

    - Walks direct system folders AND nested subdirectories (muOS `grid.c:415` is non-recursive).
    - Writes self-identifying `# neoretro-managed\\n` marker content; never overwrites user `.nogrid`.
    - Persists `NOGRID_MANIFEST` atomically before/during creation.
    - On removal, preserves manifest entries belonging to unmounted SD roots or failed unlinks.
    - On repeat Hybrid, syncs diff without deleting and recreating existing markers.
    """
    BK_DIR.mkdir(parents=True, exist_ok=True)
    existing_manifest = _read_nogrid_manifest()
    created_count = 0
    removed_count = 0
    preserved_unmounted: list[str] = []
    failed_paths: list[str] = []

    if not enable_hybrid:
        remaining: list[str] = []
        for raw in existing_manifest:
            p = Path(raw)
            if p.name != ".nogrid" or ".." in p.parts:
                continue
            root = _is_under_any_root(p, ROM_ROOTS)
            if root is None:
                continue
            if not root.is_dir() or root.is_symlink():
                # SD card / mount root is not currently mounted -> preserve entry for later cleanup!
                remaining.append(raw)
                preserved_unmounted.append(raw)
                continue
            if not _is_neoretro_nogrid(p):
                continue
            try:
                p.unlink()
                removed_count += 1
            except OSError as exc:
                print(f"Skipping .nogrid removal for {p}: {exc}", file=sys.stderr)
                remaining.append(raw)
                failed_paths.append(raw)
        _write_nogrid_manifest(remaining)
        return {
            "created": 0,
            "removed": removed_count,
            "managed": len(remaining),
            "preserved_unmounted": len(preserved_unmounted),
            "failed": len(failed_paths),
        }

    # Hybrid mode: compute desired set across all mounted ROM roots and diff-sync
    desired_dirs: list[Path] = []
    mounted_roots: set[Path] = set()
    for rom_root in ROM_ROOTS:
        if rom_root.is_dir() and not rom_root.is_symlink():
            mounted_roots.add(rom_root)
            desired_dirs.extend(_iter_rom_subdirs(rom_root))

    desired_paths = {str(d / ".nogrid") for d in desired_dirs}
    tracked: list[str] = []
    tracked_set: set[str] = set()

    # Keep valid existing manifest entries + entries on unmounted roots; prune gone dirs on mounted roots
    for raw in existing_manifest:
        p = Path(raw)
        if p.name != ".nogrid" or ".." in p.parts:
            continue
        root = _is_under_any_root(p, ROM_ROOTS)
        if root is None:
            continue
        if root not in mounted_roots:
            tracked.append(raw)
            tracked_set.add(raw)
            preserved_unmounted.append(raw)
            continue
        if not _is_neoretro_nogrid(p):
            continue
        if raw in desired_paths:
            tracked.append(raw)
            tracked_set.add(raw)
        else:
            try:
                p.unlink()
                removed_count += 1
            except OSError as exc:
                print(f"Skipping stale .nogrid removal for {p}: {exc}", file=sys.stderr)
                tracked.append(raw)
                tracked_set.add(raw)
                failed_paths.append(raw)

    # Identify new markers to create (never overwrite pre-existing user .nogrid)
    to_create: list[Path] = []
    for d in desired_dirs:
        ng = d / ".nogrid"
        s_ng = str(ng)
        if ng.is_symlink():
            continue
        if ng.exists():
            # Already exists: adopt ONLY if it carries our self-identifying marker
            if s_ng not in tracked_set and _is_neoretro_nogrid(ng):
                tracked.append(s_ng)
                tracked_set.add(s_ng)
            continue
        to_create.append(ng)

    # Persist intended manifest atomically BEFORE writing files so crash never creates orphans
    if to_create:
        planned_manifest = list(tracked) + [str(ng) for ng in to_create]
        _write_nogrid_manifest(planned_manifest)
        actual_created: list[str] = []
        for ng in to_create:
            try:
                nrv_state.atomic_write_text(ng, NOGRID_MARKER)
                actual_created.append(str(ng))
                created_count += 1
            except OSError as exc:
                print(f"Skipping .nogrid create in {ng.parent}: {exc}", file=sys.stderr)
                failed_paths.append(str(ng))
        final_manifest = list(tracked) + actual_created
        _write_nogrid_manifest(final_manifest)
    else:
        _write_nogrid_manifest(tracked)

    return {
        "created": created_count,
        "removed": removed_count,
        "managed": len(tracked) + created_count,
        "preserved_unmounted": len(preserved_unmounted),
        "failed": len(failed_paths),
    }


def _set_visual_setting(cfg_path: Path, key: str, target_val: int) -> None:
    """Safely back up original value/absence and write visual setting + 3-way state entry."""
    if cfg_path.is_symlink():
        raise OSError(f"Refusing to modify symlinked visual setting: {cfg_path}")
    if not cfg_path.parent.is_dir():
        return
    orig_file = BK_DIR / f"{key}.orig"
    absent_file = BK_DIR / f"{key}.absent"
    if orig_file.is_symlink() or absent_file.is_symlink():
        raise OSError(f"Refusing symlinked backup path for {key}")

    BK_DIR.mkdir(parents=True, exist_ok=True)
    orig_marker: int | str
    if cfg_path.is_file():
        raw = cfg_path.read_text(encoding="utf-8", errors="ignore").strip()
        orig_marker = int(raw) if raw.isdigit() else nrv_state.ABSENT_SENTINEL
        if not orig_file.exists() and not absent_file.exists():
            shutil.copy2(cfg_path, orig_file)
    else:
        orig_marker = nrv_state.ABSENT_SENTINEL
        if not orig_file.exists() and not absent_file.exists():
            nrv_state.atomic_write_text(absent_file, "absent\n")

    nrv_state.atomic_write_text(cfg_path, str(target_val))
    nrv_state.record_visual_override(BK_DIR, key, orig_marker, target_val)


def _restore_visual_setting(cfg_path: Path, key: str) -> None:
    """3-way restore for a single visual setting (e.g. boxartplaceholder when switching back to List)."""
    if cfg_path.is_symlink() or not cfg_path.parent.is_dir():
        return
    entry = nrv_state.get_visual_override(BK_DIR, key)
    orig_file = BK_DIR / f"{key}.orig"
    absent_file = BK_DIR / f"{key}.absent"

    if entry is not None:
        orig_val = entry["orig"]
        applied_val = entry["applied"]
        cur_val: int | None = None
        if cfg_path.is_file():
            raw = cfg_path.read_text(encoding="utf-8", errors="ignore").strip()
            if raw.isdigit():
                cur_val = int(raw)
        if cur_val is None or cur_val == applied_val:
            if orig_val == nrv_state.ABSENT_SENTINEL:
                cfg_path.unlink(missing_ok=True)
            else:
                nrv_state.atomic_write_text(cfg_path, str(int(orig_val)))
        nrv_state.clear_visual_override(BK_DIR, key)
        if orig_file.is_file() and not orig_file.is_symlink():
            orig_file.unlink(missing_ok=True)
        if absent_file.is_file() and not absent_file.is_symlink():
            absent_file.unlink(missing_ok=True)
        return

    if orig_file.is_file() and not orig_file.is_symlink():
        orig_raw = orig_file.read_text(encoding="utf-8", errors="ignore").strip()
        if orig_raw.isdigit():
            nrv_state.atomic_write_text(cfg_path, orig_raw)
            orig_file.unlink(missing_ok=True)
    elif absent_file.is_file() and not absent_file.is_symlink():
        cfg_path.unlink(missing_ok=True)
        absent_file.unlink(missing_ok=True)


def _require_theme_layout() -> None:
    warning = nrv_state.explore_layout_warning(STORAGE)
    if warning:
        raise ValueError(warning)


def _existing_console_art_available(matched: dict[str, str | None]) -> bool:
    """Allow an all-personal set of visible console art without claiming ownership."""
    names, _ = detect_grid_name_collisions(sorted(matched))
    root = CAT_ROOT / "Folder/grid"
    if not names or root.is_symlink() or not root.is_dir():
        return False
    for name in names:
        found = False
        for suffix in (".png", ".jpg", ".jpeg", ".svg", ".apng"):
            path = root / (name + suffix)
            try:
                nrv_state._safe_art_path(CAT_ROOT, path)
                if path.is_file():
                    found = True
                    break
            except OSError:
                continue
        if not found:
            return False
    return True


def apply_mode(
    mode: str,
    skip_games: bool = False,
    force: bool = False,
    active_only: bool = False,
) -> None:
    """Switch Explore View Mode with safe ordering: validate and render art BEFORE mutating config/scheme."""
    _ensure_neoretro_active()
    _require_theme_layout()
    BK_DIR.mkdir(parents=True, exist_ok=True)
    res = detect_res()

    with nrv_state.companion_lock(BK_DIR / nrv_state.LOCK_NAME):
        if mode == "list":
            _set_visual_setting(GRID_CFG, "gridmodecontent", 0)
            _restore_visual_setting(BOXARTPLACEHOLDER_CFG, "boxartplaceholder")
            manage_nogrid(False)
            swap_explore_layout(False)
            nrv_state.update_state_fields(BK_DIR, explore_mode="list")
            print("Explore View Mode: List (Classic Dual-Pane)", flush=True)
            print("Explore layout switched immediately. Background wall refreshes after theme reload or reboot.", flush=True)
            return

        # Hybrid / Full Carousel: preflight dependencies + render console art BEFORE toggling any setting!
        if not _magick_available():
            raise RuntimeError(f"ImageMagick not found ({MAGICK}); Explore settings left unchanged.")
        _load_metrics(res)

        matched = discover_console_folders()
        built_consoles = build_console_grids(res, force=force)
        if matched and built_consoles == 0 and not _existing_console_art_available(matched):
            raise RuntimeError("Console carousel art build produced 0 tiles; Explore settings left unchanged.")

        # Art is verified on disk -> now safely activate visual flags, layout scheme/wall, and .nogrid
        _set_visual_setting(GRID_CFG, "gridmodecontent", 1)
        _set_visual_setting(BOXARTHIDE_CFG, "boxarthide", 1)
        _set_visual_setting(BOXARTPLACEHOLDER_CFG, "boxartplaceholder", 0)
        swap_explore_layout(True)
        manage_nogrid(mode == "hybrid")
        nrv_state.update_state_fields(BK_DIR, explore_mode=mode)

        if mode == "hybrid":
            print("Explore View Mode: Hybrid (Consoles Carousel + Games List)", flush=True)
        elif mode == "carousel":
            if not skip_games:
                build_game_grids(res, force=force, active_only=active_only)
            print("Explore View Mode: Full Carousel (Consoles + Games)", flush=True)
        print("Explore layout switched immediately. Background wall refreshes after theme reload or reboot.", flush=True)


def status_report() -> dict[str, Any]:
    """Inspect active theme, Explore mode, `.nogrid` ownership, unmounted SD entries, and drift."""
    active_name = active_theme_name()
    state = nrv_state.load_state(BK_DIR)
    explore_mode = str(state.get("explore_mode", "list"))

    def _read_int(p: Path) -> int | None:
        if p.is_symlink() or not p.is_file():
            return None
        try:
            return int(p.read_text(encoding="utf-8").strip())
        except (OSError, ValueError):
            return None

    grid_val = _read_int(GRID_CFG)
    boxarthide_val = _read_int(BOXARTHIDE_CFG)
    placeholder_val = _read_int(BOXARTPLACEHOLDER_CFG)

    manifest_entries = set(_read_nogrid_manifest())
    managed_present: list[str] = []
    unknown_present: list[str] = []
    unmounted_manifest: list[str] = []

    mounted_roots: set[Path] = set()
    for rom_root in ROM_ROOTS:
        if rom_root.is_dir() and not rom_root.is_symlink():
            mounted_roots.add(rom_root)
            for d in _iter_rom_subdirs(rom_root):
                ng = d / ".nogrid"
                if ng.is_file() and not ng.is_symlink():
                    s_ng = str(ng)
                    if _is_neoretro_nogrid(ng):
                        managed_present.append(s_ng)
                    else:
                        unknown_present.append(s_ng)

    for raw in sorted(manifest_entries):
        root = _is_under_any_root(Path(raw), ROM_ROOTS)
        if root is not None and root not in mounted_roots:
            unmounted_manifest.append(raw)

    drift: list[str] = []
    warning = nrv_state.explore_layout_warning(STORAGE)
    if warning:
        drift.append(warning)
    elif explore_mode in ("hybrid", "carousel"):
        if grid_val != 1:
            drift.append(f"gridmodecontent={grid_val} (expected 1)")
        if boxarthide_val != 1:
            drift.append(f"boxarthide={boxarthide_val} (expected 1)")
        if placeholder_val != 0:
            drift.append(f"boxartplaceholder={placeholder_val} (expected 0)")
    elif explore_mode == "list":
        if grid_val == 1:
            drift.append("gridmodecontent=1 (expected 0)")

    return {
        "active_theme": active_name or "unknown",
        "is_neoretro_theme": nrv_state.is_neoretro_theme(active_name),
        "explore_mode": explore_mode,
        "gridmodecontent": grid_val,
        "boxarthide": boxarthide_val,
        "boxartplaceholder": placeholder_val,
        "managed_nogrid_count": len(managed_present),
        "unknown_nogrid_count": len(unknown_present),
        "unknown_nogrid_paths": unknown_present,
        "unmounted_manifest_count": len(unmounted_manifest),
        "drift": drift,
    }


def repair_explore(clean_unknown_nogrid: bool = False) -> dict[str, Any]:
    """Repair Explore mode drift and optionally remove unknown `.nogrid` markers when explicitly requested."""
    _require_theme_layout()
    rep = status_report()
    removed_unknown = 0
    repaired_drift = False

    with nrv_state.companion_lock(BK_DIR / nrv_state.LOCK_NAME):
        if clean_unknown_nogrid:
            for raw in rep["unknown_nogrid_paths"]:
                p = Path(raw)
                if p.name == ".nogrid" and not p.is_symlink() and not p.parent.is_symlink() and p.is_file():
                    try:
                        p.unlink()
                        removed_unknown += 1
                    except OSError as exc:
                        print(f"Could not remove {p}: {exc}", file=sys.stderr)

        mode = rep["explore_mode"]
        if rep["is_neoretro_theme"]:
            if mode == "hybrid":
                manage_nogrid(True)
                swap_explore_layout(True)
                if rep["drift"]:
                    _set_visual_setting(GRID_CFG, "gridmodecontent", 1)
                    _set_visual_setting(BOXARTHIDE_CFG, "boxarthide", 1)
                    _set_visual_setting(BOXARTPLACEHOLDER_CFG, "boxartplaceholder", 0)
                    repaired_drift = True
            elif mode == "carousel":
                manage_nogrid(False)
                swap_explore_layout(True)
                if rep["drift"]:
                    _set_visual_setting(GRID_CFG, "gridmodecontent", 1)
                    _set_visual_setting(BOXARTHIDE_CFG, "boxarthide", 1)
                    _set_visual_setting(BOXARTPLACEHOLDER_CFG, "boxartplaceholder", 0)
                    repaired_drift = True
            else:
                manage_nogrid(False)
                swap_explore_layout(False)
                if rep["drift"]:
                    _set_visual_setting(GRID_CFG, "gridmodecontent", 0)
                    repaired_drift = True

    return {
        "ok": True,
        "explore_mode": rep["explore_mode"],
        "repaired_drift": repaired_drift,
        "removed_unknown_nogrid": removed_unknown,
    }


def main(argv: list[str] | None = None) -> int:
    nrv_state.cleanup_legacy_tasks()
    ap = argparse.ArgumentParser(description="NeoRetro Direction A v3 Explore Carousel Builder")
    ap.add_argument("--mode", choices=["list", "hybrid", "carousel"], default=None)
    ap.add_argument("--consoles-only", action="store_true")
    ap.add_argument("--games", action="store_true")
    ap.add_argument("--system", default=None)
    ap.add_argument(
        "--wall-only", choices=["list", "carousel"], default=None, help="swap the Explore wall and scheme only"
    )
    ap.add_argument("--sync-nogrid", action="store_true", help="sync Hybrid .nogrid markers with current ROM folders")
    ap.add_argument("--clean-nogrid", action="store_true", help="remove all NeoRetro-managed .nogrid markers")
    ap.add_argument("--restore-grids", action="store_true", help="restore user grid art and remove Companion grid tiles")
    ap.add_argument("--status", action="store_true", help="show Explore mode, .nogrid, and drift status")
    ap.add_argument("--sync-grid", choices=["dark", "light"], help="safely sync a grid palette")
    ap.add_argument("--repair", action="store_true", help="repair Explore mode drift and .nogrid markers")
    ap.add_argument("--clean-unknown-nogrid", action="store_true", help="with --repair, also remove unknown .nogrid files")
    ap.add_argument("--active-only", action="store_true", help="render only the active palette for game grids")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    try:
        if args.sync_grid:
            sync_grid_palette(args.sync_grid)
            return 0
        if args.status:
            nrv_state.restore_idle_sleep()
            rep = status_report()
            if args.json:
                print(json.dumps(rep, indent=2, sort_keys=True))
            else:
                drift_txt = ", ".join(rep["drift"]) if rep["drift"] else "none"
                print(
                    f"Theme: {rep['active_theme']} | Explore: {rep['explore_mode']} | "
                    f"Managed .nogrid: {rep['managed_nogrid_count']} | "
                    f"Unknown .nogrid: {rep['unknown_nogrid_count']} | "
                    f"Unmounted SD markers: {rep['unmounted_manifest_count']} | "
                    f"Drift: {drift_txt}",
                    flush=True,
                )
            return 0

        if args.repair or args.mode or args.wall_only or args.sync_nogrid:
            _require_theme_layout()

        if args.repair:
            nrv_state.restore_idle_sleep()
            res_rep = repair_explore(clean_unknown_nogrid=args.clean_unknown_nogrid)
            if args.json:
                print(json.dumps(res_rep, indent=2, sort_keys=True))
            else:
                print(
                    f"Repair complete (mode={res_rep['explore_mode']}, "
                    f"drift_fixed={res_rep['repaired_drift']}, "
                    f"unknown_removed={res_rep['removed_unknown_nogrid']}).",
                    flush=True,
                )
            return 0

        if args.restore_grids:
            res_rg = restore_grids()
            if args.json:
                print(json.dumps(res_rg, indent=2, sort_keys=True))
            else:
                print(
                    f"Grid art restored: {res_rg['restored']} user originals restored, "
                    f"{res_rg['removed']} Companion tiles removed.",
                    flush=True,
                )
            return 0 if res_rg["ok"] else 1

        if args.clean_nogrid:
            with nrv_state.companion_lock(BK_DIR / nrv_state.LOCK_NAME):
                res_ng = manage_nogrid(False)
            if args.json:
                print(json.dumps(res_ng, indent=2, sort_keys=True))
            else:
                msg = f"Removed {res_ng['removed']} managed .nogrid marker(s)."
                if res_ng["preserved_unmounted"]:
                    msg += f" Kept {res_ng['preserved_unmounted']} unmounted SD entry(s) for later cleanup."
                print(msg, flush=True)
            return 0

        if args.sync_nogrid:
            st = nrv_state.load_state(BK_DIR)
            is_hybrid = st.get("explore_mode") == "hybrid"
            with nrv_state.companion_lock(BK_DIR / nrv_state.LOCK_NAME):
                res_ng = manage_nogrid(is_hybrid)
            if args.json:
                print(json.dumps(res_ng, indent=2, sort_keys=True))
            else:
                print(
                    f"Synced .nogrid (hybrid={is_hybrid}): created={res_ng['created']}, "
                    f"removed={res_ng['removed']}, managed={res_ng['managed']}.",
                    flush=True,
                )
            return 0

        if args.wall_only:
            with nrv_state.companion_lock(BK_DIR / nrv_state.LOCK_NAME):
                swap_explore_layout(args.wall_only == "carousel")
            return 0

        res = detect_res()
        if args.mode:
            if args.mode in ("hybrid", "carousel"):
                with nrv_state.inhibit_idle_sleep():
                    apply_mode(args.mode, skip_games=args.consoles_only, force=args.force, active_only=args.active_only)
            else:
                nrv_state.restore_idle_sleep()
                apply_mode(args.mode, skip_games=args.consoles_only, force=args.force, active_only=args.active_only)
        elif args.games:
            with nrv_state.inhibit_idle_sleep():
                build_game_grids(res, target_sys=args.system, force=args.force, active_only=args.active_only)
        elif args.consoles_only:
            with nrv_state.inhibit_idle_sleep():
                build_console_grids(res, force=args.force)
        return 0
    except Exception as exc:
        print(f"Explore carousel error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
