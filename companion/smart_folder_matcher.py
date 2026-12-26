#!/usr/bin/env python3
"""NeoRetro Smart Folder Art Auto-Matcher (On-Device, Pure Stdlib).

Reads `/opt/muos/share/info/content/*/core.cfg` AND scans user ROM folders on SD1/SD2
so our 33+ timeless console Folder cards match ANY folder name the user chose
(e.g. `FC`, `NES`, `01_Nintendo`, `Nintendo - NES`, `SFC`, `SNES`, `PORTS`, etc.).

Always backs up pre-existing Folder/box/*.png files to `/run/muos/storage/backup/neoretro-companion/`
before copying so Uninstall restores the exact original state.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import nrv_state  # noqa: E402

STORAGE = Path("/run/muos/storage")
CAT_FOLDER = STORAGE / "info/catalogue/Folder"
BK_DIR = nrv_state.BK_DIR
BACKUP_DIR = BK_DIR / "Folder"
CONTENT_INFO = Path("/opt/muos/share/info/content")
ROM_ROOTS = (Path("/mnt/mmc/ROMS"), Path("/mnt/sdcard/ROMS"))
SCREEN_W = Path("/opt/muos/device/config/screen/width")
SCREEN_H = Path("/opt/muos/device/config/screen/height")

CARDS_ROOT = SCRIPT_DIR / "folder-cards"

# Canonical catalogue system name or folder alias -> art_id (`aid`)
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


def norm(s: str) -> str:
    s = re.sub(r"^\d+[_\-\s.]+", "", s.strip())  # Strip leading numeric prefixes like "01_NES"
    return re.sub(r"[^a-z0-9]+", "", s.lower())


def detect_res() -> str:
    try:
        w = SCREEN_W.read_text(encoding="utf-8").strip()
        h = SCREEN_H.read_text(encoding="utf-8").strip()
        cand = f"{w}x{h}"
        if (CARDS_ROOT / cand).is_dir():
            return cand
    except OSError:
        return "640x480"
    return "640x480"


def resolve_aid(folder_name: str, catalogue_sys: str = "") -> str | None:
    for raw in (catalogue_sys, folder_name):
        if not raw:
            continue
        k = norm(raw)
        if k in ALIAS_TO_AID:
            return ALIAS_TO_AID[k]
    return None


def backup_once(dst: Path, bucket: str) -> None:
    if not dst.exists() or dst.is_symlink():
        return
    bk = BACKUP_DIR / bucket / dst.name
    if bk.exists() or bk.is_symlink():
        return
    bk.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(dst, bk)


def active_is_light() -> bool:
    try:
        import nrv_state

        return nrv_state.active_is_light()
    except Exception:
        try:
            name = Path("/opt/muos/config/theme/active").read_text(encoding="utf-8").strip().lower()
            return name in ("neoretro light", "neoretro-light")
        except OSError:
            return False


def match_and_install() -> int:
    res = detect_res()
    matched: dict[str, str] = {}  # folder_stem -> aid
    unknown_folders: list[str] = []

    # 1. Read authoritative core.cfg assignments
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
                else:
                    unknown_folders.append(d.name)
                    if cat_sys and is_safe_name(cat_sys):
                        unknown_folders.append(cat_sys)

    # 2. Also scan live ROM directories on SD1 & SD2 for unassigned folders
    for rom_root in ROM_ROOTS:
        if not rom_root.is_dir():
            continue
        for d in rom_root.iterdir():
            if d.is_symlink() or not d.is_dir() or not is_safe_name(d.name):
                continue
            aid = resolve_aid(d.name)
            if aid:
                matched.setdefault(d.name, aid)
            elif d.name not in matched:
                unknown_folders.append(d.name)

    # 3. Also seed default standard names so newly created folders look great right away
    for std_name, aid in (
        ("FC", "fc"), ("NES", "fc"), ("FDS", "fds"), ("SFC", "sfc"), ("SNES", "sfc"),
        ("GB", "gb"), ("GBC", "gbc"), ("GBA", "gba"), ("MD", "md"), ("SMS", "sms"),
        ("PS", "ps"), ("PSP", "psp"), ("N64", "n64"), ("NDS", "nds"), ("3DO", "3do"),
        ("DC", "dc"), ("NAOMI", "naomi"), ("ATOMISWAVE", "atomiswave"),
        ("ARCADE", "arcade"), ("NEOGEO", "neogeo"),
        ("NEOCD", "neocd"), ("NEO CD", "neocd"), ("SNK Neo Geo CD", "neocd"),
        ("MSX", "msx"), ("MSX2", "msx"), ("SPECTRUM", "spectrum"), ("CPC", "cpc"),
        ("A7800", "a7800"), ("A5200", "a5200"), ("SG1000", "sg1000"),
        ("GW", "gw"), ("POKEMINI", "pokemini"), ("INTV", "intv"), ("COLECO", "coleco"),
        ("VECTREX", "vectrex"), ("X68000", "x68000"), ("J2ME", "j2me"),
        ("OPENBOR", "openbor"), ("EASYRPG", "easyrpg"), ("TIC80", "tic80"),
        ("PORTS", "ports"), ("PortMaster", "ports"), ("PICO8", "pico8"),
    ):
        matched.setdefault(std_name, aid)

    # 4. Any live unknown ROM folder gets the generic NeoRetro fallback card so Explore is never blank
    for uname in sorted(set(unknown_folders)):
        if uname not in matched and is_safe_name(uname):
            matched[uname] = "generic"

    is_light = active_is_light()
    count = 0
    for mode, box_sub in (("dark", "box_dark"), ("light", "box_light")):
        src_dir = CARDS_ROOT / res / mode
        if not src_dir.is_dir():
            continue
        target_dirs = [CAT_FOLDER / box_sub]
        if (mode == "light" and is_light) or (mode == "dark" and not is_light):
            target_dirs.append(CAT_FOLDER / "box")
        for td in target_dirs:
            td.mkdir(parents=True, exist_ok=True)
            td_resolved = td.resolve()
            for fname, aid in matched.items():
                if not is_safe_name(fname):
                    continue
                src = src_dir / f"{aid}.png"
                if not src.is_file() or src.is_symlink():
                    continue
                dst = td / f"{fname}.png"
                if dst.is_symlink() or not dst.resolve().is_relative_to(td_resolved):
                    continue
                backup_once(dst, td.name)
                shutil.copy2(src, dst)
                count += 1
    if nrv_state.neoretro_theme_mode(nrv_state.read_active_theme_name()) is not None:
        retired = nrv_state.retire_theme_folder_aliases(STORAGE / "theme", BK_DIR)
        if retired:
            print(f"Smart Folder Matcher: retired {retired} built-in theme alias PNG(s) (backed up for restore).")
    print(f"Smart Folder Matcher: mapped {len(matched)} folder names ({res}, {count} PNGs installed with backup).")
    return len(matched)


def main() -> None:
    nrv_state.cleanup_legacy_tasks()
    ap = argparse.ArgumentParser(description="NeoRetro Smart Folder Art Auto-Matcher")
    ap.parse_args()
    match_and_install()


if __name__ == "__main__":
    main()
