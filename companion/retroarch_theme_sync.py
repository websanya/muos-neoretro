#!/usr/bin/env python3
"""NeoRetro RetroArch Theme Sync (On-Device, Pure Python 3 Stdlib, Reversible).

Harmonizes all three RetroArch menu drivers (`ozone`, `xmb`, `rgui`) plus in-game
OSD typography with NeoRetro Dark / Light and all 6 accent variants while keeping
each driver's native RetroArch look intact (not mimicking Pickles):

  - RGUI:  100% exact NeoRetro custom `.cfg` presets (`rgui_menu_color_theme = "0"`)
           with architectural border framing and mode-tuned shadows.
  - XMB:   Native-resolution NeoRetro dot-grid wallpaper (`menu_shader_pipeline = "0"`),
           exact RGB text color (`menu_font_color_*`), native 845-icon `Monochrome` (Dark)
           or `Monochrome Inverted` (Light), and `IBMPlexSans-SemiBold.ttf`.
  - Ozone: Two-tier styling: if the installed RetroArch binary supports runtime
           `ozone_omarchy.cfg`, writes an exact 8-color NeoRetro palette and selects
           `"omarchy"`; otherwise selects the closest harmonic built-in Ozone theme
           (Dracula/Nord/Gruvbox Dark on Dark, Solarized Light/Basic Light on Light)
           using integer or string format matching the installed RetroArch build,
           paired with `IBMPlexSans-SemiBold.ttf` via `ozone_font`.

Safety guarantees:
  - Never follows symlinks on target config, backup, or palette files.
  - Preserves all `#include` directives, comments, and unrelated user settings.
  - Snapshots original values of ONLY the managed theme keys into `retroarch_orig.json`
    before the first modification; `--restore` reverts only those keys so gameplay
    remaps, shaders, and core settings changed afterward stay intact.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

STORAGE = Path("/run/muos/storage")
COMP_DIR = STORAGE / "init/neoretro-companion"
BK_DIR = STORAGE / "backup/neoretro-companion"
RA_CONF_DEFAULT = Path("/opt/muos/share/info/config/retroarch.cfg")
THEME_ACTIVE_DEFAULT = Path("/opt/muos/config/theme/active")
THEME_ROOT_DEFAULT = STORAGE / "theme"
SCREEN_W = Path("/opt/muos/device/config/screen/width")
SCREEN_H = Path("/opt/muos/device/config/screen/height")

VALID_MODES = ("auto", "dark", "light")
VALID_DRIVERS = ("keep", "ozone", "xmb", "rgui")
VALID_RESOLUTIONS = ("640x480", "720x480", "720x720", "1024x768", "1280x720")

# Keys managed by NeoRetro RetroArch Theme Sync. Original values are backed up
# once in retroarch_orig.json and restored verbatim on `--restore`.
MANAGED_KEYS: tuple[str, ...] = (
    "menu_driver",
    # Ozone
    "ozone_menu_color_theme",
    "ozone_font",
    "ozone_font_scale",
    "ozone_font_scale_factor_footer",
    "ozone_font_scale_factor_sublabel",
    "ozone_font_scale_factor_time",
    "menu_use_preferred_system_color_theme",
    # XMB
    "xmb_theme",
    "xmb_layout",
    "xmb_menu_color_theme",
    "xmb_font",
    "xmb_shadows_enable",
    "xmb_alpha_factor",
    "menu_xmb_vertical_fade_factor",
    "menu_shader_pipeline",
    "menu_wallpaper",
    "menu_wallpaper_opacity",
    "menu_dynamic_wallpaper_enable",
    "menu_font_color_red",
    "menu_font_color_green",
    "menu_font_color_blue",
    # RGUI
    "rgui_menu_color_theme",
    "rgui_menu_theme_preset",
    "menu_rgui_shadows",
    "rgui_border_filler_enable",
    "rgui_border_filler_thickness_enable",
    "rgui_background_filler_thickness_enable",
    "rgui_extended_ascii",
    "rgui_internal_upscale_level",
    "rgui_particle_effect",
    # Shared in-game OSD
    "video_font_path",
    "video_message_color",
)

# Canonical 6 NeoRetro palettes synced 1:1 with tools/build-theme.py
# RGUI separates header (`rgui_title` = complementary accent2) from active focus (`rgui_hover` = primary accent)
# so the eye snaps immediately to the selected item on a 4.0" screen.
RA_PALETTES: dict[tuple[str, str], dict[str, Any]] = {
    ("dark", "primary"): {
        "slug": "neoretro_dark_rose",
        "label": "NeoRetro Dark (Rose)",
        "bg": "141122",
        "bg2": "1A162C",
        "sidebar": "0C0918",
        "selection": "362E5C",
        "entries_border": "3A3160",
        "msg_bg": "201B36",
        "border_dark": "221C38",
        "border_light": "30284E",
        "ink": "F6F1E6",
        "muted": "ACA3CE",
        "accent": "E27996",
        "rgui_title": "56D4CA",   # Calm cyan accent2 header -> zero collision with rose cursor
        "rgui_hover": "FF82A4",   # High-contrast primary rose selection
        "shadow": "0A0814",
        "particle": "30284E",
        "osd_color": "e27996",
        "font_rgb": (246, 241, 230),
        "xmb_theme": "9",         # Automatic (crisp light technical line-art, no solid white stickers)
        "xmb_alpha": "90",
        "xmb_shadows": "true",
        "rgui_shadows": "true",
        "ozone_int": "7",         # Dracula (#282A36 bg + #FF79C6 rose + #F8F8F2 ink)
        "ozone_str": "dracula",
    },
    ("dark", "cool"): {
        "slug": "neoretro_dark_cyan",
        "label": "NeoRetro Dark (Cyan)",
        "bg": "141122",
        "bg2": "171A2B",
        "sidebar": "0C0918",
        "selection": "26444E",
        "entries_border": "2F4C5A",
        "msg_bg": "1B2536",
        "border_dark": "1D2E38",
        "border_light": "2B4350",
        "ink": "F6F1E6",
        "muted": "ACA3CE",
        "accent": "56D4CA",
        "rgui_title": "E27996",   # Rose accent2 header
        "rgui_hover": "6DE8DE",   # High-contrast cyan selection
        "shadow": "0A0814",
        "particle": "2B4350",
        "osd_color": "56d4ca",
        "font_rgb": (246, 241, 230),
        "xmb_theme": "9",
        "xmb_alpha": "90",
        "xmb_shadows": "true",
        "rgui_shadows": "true",
        "ozone_int": "2",         # Nord (#2E3440 slate + cool cyan border)
        "ozone_str": "nord",
    },
    ("dark", "warm"): {
        "slug": "neoretro_dark_amber",
        "label": "NeoRetro Dark (Amber)",
        "bg": "141122",
        "bg2": "1D1829",
        "sidebar": "0C0918",
        "selection": "463925",
        "entries_border": "4C4030",
        "msg_bg": "262030",
        "border_dark": "2D251E",
        "border_light": "3F3328",
        "ink": "F6F1E6",
        "muted": "ACA3CE",
        "accent": "DFC07A",
        "rgui_title": "56D4CA",   # Cyan accent2 header
        "rgui_hover": "F2D28B",   # High-contrast amber selection
        "shadow": "0A0814",
        "particle": "3F3328",
        "osd_color": "dfc07a",
        "font_rgb": (246, 241, 230),
        "xmb_theme": "9",
        "xmb_alpha": "90",
        "xmb_shadows": "true",
        "rgui_shadows": "true",
        "ozone_int": "3",         # Gruvbox Dark (#282828 warm dark + #EBDBB2 ink + amber)
        "ozone_str": "gruvbox_dark",
    },
    ("light", "primary"): {
        "slug": "neoretro_light_terracotta",
        "label": "NeoRetro Light (Terracotta)",
        "bg": "F4EDE0",
        "bg2": "EDE3D1",
        "sidebar": "EAE0D0",
        "selection": "E5DAC6",
        "entries_border": "D5C8B3",
        "msg_bg": "FFFDF7",
        "border_dark": "C7B9A2",
        "border_light": "D8CCB8",
        "ink": "241D2E",
        "muted": "6C6076",
        "accent": "A84B42",
        "rgui_title": "26756A",   # Mineral teal accent2 header (~5.0:1 on #F4EDE0)
        "rgui_hover": "9E3229",   # Punchy deep terracotta selection (~6.7:1)
        "shadow": "E4D9C6",       # Ultra-soft warm paper letterpress shadow
        "particle": "D8CCB8",
        "osd_color": "f6f1e6",    # Crisp warm cream stays readable over dark gameplay frames
        "font_rgb": (36, 29, 46),
        "xmb_theme": "10",        # Automatic Inverted (crisp dark line-art, no solid black blobs)
        "xmb_alpha": "88",
        "xmb_shadows": "false",
        "rgui_shadows": "true",   # Subtle warm sand letterpress depth on archival paper
        "ozone_int": "9",         # Solarized Light (warm cream paper #FDF6E3 + terracotta)
        "ozone_str": "solarized_light",
    },
    ("light", "cool"): {
        "slug": "neoretro_light_jade",
        "label": "NeoRetro Light (Jade)",
        "bg": "F4EDE0",
        "bg2": "E9E7DC",
        "sidebar": "E4E6DC",
        "selection": "D6E5DE",
        "entries_border": "C5D4CC",
        "msg_bg": "FFFDF7",
        "border_dark": "B6C7BF",
        "border_light": "CAD8D1",
        "ink": "1D2B27",
        "muted": "5A6B66",
        "accent": "26756A",
        "rgui_title": "A84B42",   # Terracotta accent2 header
        "rgui_hover": "18574F",   # Deep jade selection
        "shadow": "DCE5E0",
        "particle": "CAD8D1",
        "osd_color": "56d4ca",
        "font_rgb": (29, 43, 39),
        "xmb_theme": "10",
        "xmb_alpha": "88",
        "xmb_shadows": "false",
        "rgui_shadows": "true",
        "ozone_int": "9",         # Solarized Light keeps warm archival paper instead of harsh #FFF
        "ozone_str": "solarized_light",
    },
    ("light", "warm"): {
        "slug": "neoretro_light_cobalt",
        "label": "NeoRetro Light (Cobalt)",
        "bg": "F4EDE0",
        "bg2": "EAE6DC",
        "sidebar": "E4E3DE",
        "selection": "D9E2EC",
        "entries_border": "C4CFDC",
        "msg_bg": "FFFDF7",
        "border_dark": "B6C2D0",
        "border_light": "CAD3DE",
        "ink": "1E2734",
        "muted": "5A6576",
        "accent": "3C628F",
        "rgui_title": "26756A",   # Jade accent2 header
        "rgui_hover": "264973",   # Deep cobalt selection
        "shadow": "DCE2EA",
        "particle": "CAD3DE",
        "osd_color": "8eb8ff",
        "font_rgb": (30, 39, 52),
        "xmb_theme": "10",
        "xmb_alpha": "88",
        "xmb_shadows": "false",
        "rgui_shadows": "true",
        "ozone_int": "9",         # Solarized Light keeps warm archival paper instead of harsh #FFF
        "ozone_str": "solarized_light",
    },
}

CFG_LINE_RE = re.compile(r'^\s*([A-Za-z0-9_]+)\s*=\s*"([^"]*)"\s*$')
CFG_UNQUOTED_RE = re.compile(r'^\s*([A-Za-z0-9_]+)\s*=\s*(\S+)\s*$')


def _is_safe_target(p: Path) -> bool:
    """Return False if target file or its immediate parent is a symlink."""
    try:
        if p.is_symlink():
            return False
        if p.parent.exists() and p.parent.is_symlink():
            return False
        return True
    except OSError:
        return False


def _atomic_write_text(dest: Path, text: str, mode: int = 0o644) -> None:
    if not _is_safe_target(dest):
        raise OSError(f"Refusing to write through symlink: {dest}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=f".{dest.name}.", dir=str(dest.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fp:
            fp.write(text)
            fp.flush()
            os.fsync(fp.fileno())
        os.chmod(tmp_path, mode)
        os.replace(tmp_path, dest)
    except OSError:
        Path(tmp_path).unlink(missing_ok=True)
        raise


def parse_cfg_line(line: str) -> tuple[str, str] | None:
    stripped = line.strip()
    if not stripped or stripped.startswith("#"):
        return None
    m = CFG_LINE_RE.match(line)
    if m:
        return m.group(1), m.group(2)
    m2 = CFG_UNQUOTED_RE.match(line)
    if m2:
        return m2.group(1), m2.group(2)
    return None


def read_cfg_values(cfg_path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not cfg_path.is_file() or cfg_path.is_symlink():
        return values
    for line in cfg_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        parsed = parse_cfg_line(line)
        if parsed:
            values[parsed[0]] = parsed[1]
    return values


def update_cfg_atomic(cfg_path: Path, updates: dict[str, str | None]) -> None:
    """Atomically apply key updates (`str` -> set value, `None` -> delete key)
    while preserving all `#include` lines, comments, and unrelated settings."""
    if not _is_safe_target(cfg_path):
        raise OSError(f"Refusing to edit symlinked config: {cfg_path}")
    if not cfg_path.is_file():
        raise FileNotFoundError(f"RetroArch config not found: {cfg_path}")

    raw_lines = cfg_path.read_text(encoding="utf-8", errors="ignore").splitlines()
    out_lines: list[str] = []
    seen: set[str] = set()

    # Keep `#include` directives at the end if new keys are appended before them
    include_tail: list[str] = []
    body_lines: list[str] = []
    idx = len(raw_lines)
    while idx > 0 and raw_lines[idx - 1].lstrip().startswith("#include"):
        idx -= 1
    body_lines = raw_lines[:idx]
    include_tail = raw_lines[idx:]

    for line in body_lines:
        parsed = parse_cfg_line(line)
        if parsed and parsed[0] in updates:
            key = parsed[0]
            if key in seen:
                # Deduplicate if an earlier edit left duplicates
                continue
            seen.add(key)
            val = updates[key]
            if val is not None:
                out_lines.append(f'{key} = "{val}"')
            # val is None -> omit line cleanly
        else:
            out_lines.append(line)

    # Append any newly introduced keys BEFORE trailing `#include` lines
    for key, val in updates.items():
        if key not in seen and val is not None:
            out_lines.append(f'{key} = "{val}"')

    out_lines.extend(include_tail)
    _atomic_write_text(cfg_path, "\n".join(out_lines) + "\n")


def normalize_accent(raw: str, mode: str) -> str:
    v = (raw or "").strip().lower()
    if v in ("cool", "cyan", "jade", "dark_cyan", "light_jade"):
        return "cool"
    if v in ("warm", "amber", "cobalt", "dark_amber", "light_cobalt"):
        return "warm"
    if v in ("primary", "rose", "terracotta", "dark", "light", "default"):
        return "primary"
    return "primary"


def detect_mode(theme_active_path: Path) -> str:
    try:
        active = theme_active_path.read_text(encoding="utf-8", errors="ignore").strip().lower()
        if "light" in active:
            return "light"
    except OSError:
        pass
    return "dark"


def read_simple_env(env_path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not env_path.is_file() or env_path.is_symlink():
        return out
    for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, v = s.split("=", 1)
        out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def detect_accent(
    mode: str,
    theme_root: Path,
    companion_cfg: Path,
) -> str:
    theme_name = "NeoRetro Light" if mode == "light" else "NeoRetro Dark"
    active_txt = theme_root / theme_name / "active.txt"
    if active_txt.is_file() and not active_txt.is_symlink():
        try:
            alt = active_txt.read_text(encoding="utf-8", errors="ignore").strip()
            if alt:
                return normalize_accent(alt, mode)
        except OSError:
            pass
    env = read_simple_env(companion_cfg)
    key = "LIGHT_ALT" if mode == "light" else "DARK_ALT"
    if key in env:
        return normalize_accent(env[key], mode)
    return "primary"


def detect_res(xmb_root: Path, override: str | None = None) -> str:
    if override and override in VALID_RESOLUTIONS and (xmb_root / override).is_dir():
        return override
    try:
        cand = f"{SCREEN_W.read_text().strip()}x{SCREEN_H.read_text().strip()}"
        if cand in VALID_RESOLUTIONS and (xmb_root / cand).is_dir():
            return cand
    except OSError:
        pass
    return "640x480"


def find_retroarch_binary(override: Path | None = None) -> Path | None:
    if override is not None:
        return override if override.is_file() else None
    for cand in (
        shutil.which("retroarch"),
        "/usr/bin/retroarch",
        "/opt/muos/bin/retroarch",
        "/opt/muos/share/emulator/retroarch/retroarch",
    ):
        if cand:
            p = Path(cand)
            if p.is_file():
                return p
    return None


def supports_ozone_omarchy(ra_bin: Path | None) -> bool:
    """Fast streaming check for mainline RetroArch runtime `ozone_omarchy.cfg` loader."""
    if ra_bin is None or not ra_bin.is_file():
        return False
    needle = b"ozone_omarchy.cfg"
    overlap = len(needle) - 1
    try:
        with ra_bin.open("rb") as fp:
            prev = b""
            while True:
                chunk = fp.read(262144)
                if not chunk:
                    return False
                if needle in (prev + chunk):
                    return True
                prev = chunk[-overlap:] if len(chunk) >= overlap else chunk
    except OSError:
        return False


def render_rgui_preset_text(pal: dict[str, Any]) -> str:
    return (
        f"# {pal['label']} — RetroArch RGUI Custom Theme Preset\n"
        f'rgui_entry_normal_color = "0xFF{pal["ink"]}"\n'
        f'rgui_entry_hover_color = "0xFF{pal["rgui_hover"]}"\n'
        f'rgui_title_color = "0xFF{pal["rgui_title"]}"\n'
        f'rgui_bg_dark_color = "0xFF{pal["bg"]}"\n'
        f'rgui_bg_light_color = "0xFF{pal["bg2"]}"\n'
        f'rgui_border_dark_color = "0xFF{pal["border_dark"]}"\n'
        f'rgui_border_light_color = "0xFF{pal["border_light"]}"\n'
        f'rgui_shadow_color = "0xFF{pal["shadow"]}"\n'
        f'rgui_particle_color = "0xFF{pal["particle"]}"\n'
    )


def render_ozone_omarchy_text(pal: dict[str, Any]) -> str:
    return (
        f"# {pal['label']} — RetroArch Ozone Runtime Palette (NeoRetro Companion)\n"
        f'ozone_background = "0x{pal["bg"]}"\n'
        f'ozone_sidebar = "0x{pal["sidebar"]}"\n'
        f'ozone_accent = "0x{pal["accent"]}"\n'
        f'ozone_text = "0x{pal["ink"]}"\n'
        f'ozone_text_sublabel = "0x{pal["muted"]}"\n'
        f'ozone_selection = "0x{pal["selection"]}"\n'
        f'ozone_entries_border = "0x{pal["entries_border"]}"\n'
        f'ozone_message_background = "0x{pal["msg_bg"]}"\n'
    )


def ensure_backup(cfg_path: Path, backup_dir: Path, cur_values: dict[str, str]) -> dict[str, Any]:
    """Snapshot original managed RetroArch keys once before the first edit."""
    backup_json = backup_dir / "retroarch_orig.json"
    if backup_json.is_file() and not backup_json.is_symlink():
        try:
            loaded = json.loads(backup_json.read_text(encoding="utf-8"))
            if isinstance(loaded, dict) and isinstance(loaded.get("keys"), dict):
                return loaded
        except (OSError, ValueError, json.JSONDecodeError):
            pass

    backup_dir.mkdir(parents=True, exist_ok=True)
    raw_copy = backup_dir / "retroarch.cfg.orig"
    if not raw_copy.exists() and not raw_copy.is_symlink() and cfg_path.is_file():
        _atomic_write_text(raw_copy, cfg_path.read_text(encoding="utf-8", errors="ignore"))

    omarchy_path = cfg_path.parent / "ozone_omarchy.cfg"
    omarchy_existed = omarchy_path.is_file() and not omarchy_path.is_symlink()
    if omarchy_existed:
        omarchy_bk = backup_dir / "ozone_omarchy.cfg.orig"
        if not omarchy_bk.exists() and not omarchy_bk.is_symlink():
            _atomic_write_text(omarchy_bk, omarchy_path.read_text(encoding="utf-8", errors="ignore"))

    snapshot: dict[str, Any] = {
        "version": 1,
        "config_path": str(cfg_path),
        "keys": {k: cur_values.get(k, None) for k in MANAGED_KEYS},
        "ozone_omarchy_existed": omarchy_existed,
    }
    _atomic_write_text(backup_json, json.dumps(snapshot, indent=2, sort_keys=True) + "\n")
    return snapshot


def apply_theme(
    cfg_path: Path,
    backup_dir: Path,
    assets_root: Path,
    mode: str,
    accent: str,
    driver: str,
    res_override: str | None = None,
    ra_bin_override: Path | None = None,
    theme_active_path: Path = THEME_ACTIVE_DEFAULT,
    theme_root: Path = THEME_ROOT_DEFAULT,
    companion_cfg: Path | None = None,
) -> dict[str, Any]:
    if mode not in VALID_MODES:
        raise ValueError(f"Invalid mode: {mode}")
    if driver not in VALID_DRIVERS:
        raise ValueError(f"Invalid driver: {driver}")

    if not cfg_path.is_file():
        return {"ok": False, "skipped": True, "reason": f"retroarch.cfg not found at {cfg_path}"}
    if cfg_path.is_symlink():
        raise OSError(f"Refusing to modify symlinked retroarch.cfg: {cfg_path}")

    resolved_mode = detect_mode(theme_active_path) if mode == "auto" else mode
    comp_cfg_path = companion_cfg or (assets_root / "config.env")
    resolved_accent = (
        detect_accent(resolved_mode, theme_root, comp_cfg_path)
        if accent == "auto"
        else normalize_accent(accent, resolved_mode)
    )
    pal = RA_PALETTES[(resolved_mode, resolved_accent)]

    cur_values = read_cfg_values(cfg_path)
    snapshot = ensure_backup(cfg_path, backup_dir, cur_values)

    ra_root = assets_root / "retroarch"
    rgui_dir = ra_root / "rgui"
    xmb_dir = ra_root / "xmb"
    font_file = assets_root / "fonts" / "IBMPlexSans-SemiBold.ttf"
    if not font_file.is_file():
        font_file = assets_root / "fonts" / "IBMPlexSans-Bold.ttf"
    font_str = str(font_file) if font_file.is_file() else ""

    # 1. Ensure RGUI preset exists (bundled by build-companion.py; fallback-write if missing)
    rgui_preset = rgui_dir / f"{pal['slug']}.cfg"
    if not rgui_preset.is_file() and _is_safe_target(rgui_preset):
        _atomic_write_text(rgui_preset, render_rgui_preset_text(pal))

    # 2. Pick native-resolution XMB wallpaper matching device resolution
    res = detect_res(xmb_dir, override=res_override)
    xmb_wall = xmb_dir / res / f"{pal['slug']}.png"
    if not xmb_wall.is_file():
        xmb_wall = xmb_dir / "640x480" / f"{pal['slug']}.png"
    xmb_wall_str = str(xmb_wall) if xmb_wall.is_file() else ""

    # 3. Determine Ozone palette tier (exact ozone_omarchy.cfg vs built-in harmonic preset)
    ra_bin = find_retroarch_binary(ra_bin_override)
    has_omarchy = supports_ozone_omarchy(ra_bin)
    omarchy_path = cfg_path.parent / "ozone_omarchy.cfg"
    if has_omarchy:
        _atomic_write_text(omarchy_path, render_ozone_omarchy_text(pal))
        ozone_theme_val = "omarchy"
        ozone_tier = "omarchy_exact"
    else:
        orig_ozone = str(snapshot.get("keys", {}).get("ozone_menu_color_theme") or "").strip()
        cur_ozone = cur_values.get("ozone_menu_color_theme", "1").strip()
        probe_val = orig_ozone if orig_ozone else cur_ozone
        use_legacy_int = (probe_val == "" or probe_val.isdigit())
        ozone_theme_val = pal["ozone_int"] if use_legacy_int else pal["ozone_str"]
        ozone_tier = "builtin_int" if use_legacy_int else "builtin_str"

    r_col, g_col, b_col = pal["font_rgb"]
    is_compact_handheld = res in ("640x480", "720x480", "720x720")
    updates: dict[str, str | None] = {
        # Ozone (lift tiny footer/sublabel/clock sizes on 4.0" screens while preserving main list scale)
        "ozone_menu_color_theme": ozone_theme_val,
        "ozone_font_scale": "2",
        "ozone_font_scale_factor_footer": "1.120000" if is_compact_handheld else "1.050000",
        "ozone_font_scale_factor_sublabel": "1.120000" if is_compact_handheld else "1.050000",
        "ozone_font_scale_factor_time": "1.080000" if is_compact_handheld else "1.000000",
        "menu_use_preferred_system_color_theme": "false",
        # XMB (PSP handheld layout gives 1.5x crisp handheld proportions without touching Ozone scale)
        "xmb_theme": pal["xmb_theme"],
        "xmb_layout": "2" if is_compact_handheld else "0",
        "xmb_menu_color_theme": "10" if xmb_wall_str else ("9" if resolved_mode == "light" else "1"),
        "xmb_shadows_enable": pal["xmb_shadows"],
        "xmb_alpha_factor": pal["xmb_alpha"],
        "menu_xmb_vertical_fade_factor": "45",
        "menu_shader_pipeline": "0" if xmb_wall_str else "2",
        "menu_wallpaper": xmb_wall_str,
        "menu_wallpaper_opacity": "1.000000" if xmb_wall_str else "0.300000",
        "menu_dynamic_wallpaper_enable": "false",
        "menu_font_color_red": str(r_col),
        "menu_font_color_green": str(g_col),
        "menu_font_color_blue": str(b_col),
        # RGUI (1-tile calm architectural frame + safe 1x internal resolution on compact screens)
        "rgui_menu_color_theme": "0",
        "rgui_menu_theme_preset": str(rgui_preset),
        "menu_rgui_shadows": pal["rgui_shadows"],
        "rgui_border_filler_enable": "true",
        "rgui_border_filler_thickness_enable": "false",
        "rgui_background_filler_thickness_enable": "false",
        "rgui_extended_ascii": "true",
        "rgui_internal_upscale_level": "0" if is_compact_handheld else "1",
        "rgui_particle_effect": "0",
        # Shared OSD
        "video_message_color": pal["osd_color"],
    }
    if font_str:
        updates["ozone_font"] = font_str
        updates["xmb_font"] = font_str
        updates["video_font_path"] = font_str
    if driver != "keep":
        updates["menu_driver"] = driver

    update_cfg_atomic(cfg_path, updates)

    active_driver = driver if driver != "keep" else cur_values.get("menu_driver", "ozone")
    return {
        "ok": True,
        "mode": resolved_mode,
        "accent": resolved_accent,
        "palette": pal["label"],
        "driver": active_driver,
        "driver_changed": driver != "keep",
        "res": res,
        "ozone_tier": ozone_tier,
        "ozone_theme": ozone_theme_val,
        "rgui_preset": str(rgui_preset),
        "xmb_wallpaper": xmb_wall_str,
    }


def restore_theme(cfg_path: Path, backup_dir: Path) -> dict[str, Any]:
    backup_json = backup_dir / "retroarch_orig.json"
    if not backup_json.is_file() or backup_json.is_symlink():
        return {"ok": True, "restored": False, "reason": "no backup snapshot found"}

    try:
        snapshot = json.loads(backup_json.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {"ok": False, "restored": False, "reason": f"cannot read backup snapshot: {exc}"}
    orig_keys = snapshot.get("keys") if isinstance(snapshot, dict) else None
    if not isinstance(orig_keys, dict):
        return {"ok": False, "restored": False, "reason": "invalid backup snapshot"}

    # Restore ONLY keys from the strict MANAGED_KEYS allowlist
    restore_map: dict[str, str | None] = {}
    for k in MANAGED_KEYS:
        if k in orig_keys:
            v = orig_keys[k]
            restore_map[k] = str(v) if v is not None else None

    omarchy_path = cfg_path.parent / "ozone_omarchy.cfg"
    omarchy_bk = backup_dir / "ozone_omarchy.cfg.orig"
    restore_omarchy = snapshot.get("ozone_omarchy_existed")
    if not _is_safe_target(omarchy_path) or (omarchy_path.exists() and not omarchy_path.is_file()):
        return {"ok": False, "restored": False, "reason": f"unsafe Ozone config path: {omarchy_path}"}
    if restore_omarchy and (not omarchy_bk.is_file() or omarchy_bk.is_symlink()):
        return {"ok": False, "restored": False, "reason": f"Ozone backup unavailable: {omarchy_bk}"}

    try:
        update_cfg_atomic(cfg_path, restore_map)
        if restore_omarchy:
            _atomic_write_text(omarchy_path, omarchy_bk.read_text(encoding="utf-8", errors="ignore"))
        else:
            omarchy_path.unlink(missing_ok=True)
        backup_json.unlink(missing_ok=True)
        omarchy_bk.unlink(missing_ok=True)
    except OSError as exc:
        return {"ok": False, "restored": False, "reason": str(exc)}

    return {"ok": True, "restored": True, "keys_restored": len(restore_map)}


def status_info(cfg_path: Path, backup_dir: Path, ra_bin_override: Path | None = None) -> dict[str, Any]:
    cur = read_cfg_values(cfg_path)
    ra_bin = find_retroarch_binary(ra_bin_override)
    return {
        "config_exists": cfg_path.is_file(),
        "backup_exists": (backup_dir / "retroarch_orig.json").is_file(),
        "menu_driver": cur.get("menu_driver", "unknown"),
        "ozone_menu_color_theme": cur.get("ozone_menu_color_theme", ""),
        "rgui_menu_theme_preset": cur.get("rgui_menu_theme_preset", ""),
        "menu_wallpaper": cur.get("menu_wallpaper", ""),
        "supports_ozone_omarchy": supports_ozone_omarchy(ra_bin),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="NeoRetro RetroArch Theme Sync (Ozone + XMB + RGUI)")
    action = ap.add_mutually_exclusive_group()
    action.add_argument("--apply", action="store_true", help="Apply NeoRetro theme across all 3 RetroArch drivers (default)")
    action.add_argument("--restore", action="store_true", help="Restore backed-up original RetroArch theme keys")
    action.add_argument("--status", action="store_true", help="Print current RetroArch theme sync status as JSON")

    ap.add_argument("--mode", choices=VALID_MODES, default="auto", help="Target palette polarity (auto/dark/light)")
    ap.add_argument("--accent", default="auto", help="Accent variant (auto/primary/cool/warm or Dark_Cyan/Light_Jade/...)")
    ap.add_argument("--driver", choices=VALID_DRIVERS, default="keep", help="RetroArch menu driver (keep/ozone/xmb/rgui)")
    ap.add_argument("--config", type=Path, default=RA_CONF_DEFAULT, help="Path to retroarch.cfg")
    ap.add_argument("--backup-dir", type=Path, default=BK_DIR, help="Path to Companion backup directory")
    ap.add_argument("--assets-root", type=Path, default=COMP_DIR, help="Path to neoretro-companion root")
    ap.add_argument("--retroarch-bin", type=Path, default=None, help="Override path to retroarch binary for probe")
    ap.add_argument("--res", default=None, help="Override display resolution (e.g. 640x480)")
    ap.add_argument("--theme-active", type=Path, default=THEME_ACTIVE_DEFAULT, help="Path to muOS active theme file")
    ap.add_argument("--theme-root", type=Path, default=THEME_ROOT_DEFAULT, help="Path to muOS theme directory")
    ap.add_argument("--companion-cfg", type=Path, default=None, help="Path to Companion config.env")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args(argv)

    if args.status:
        res = status_info(args.config, args.backup_dir, ra_bin_override=args.retroarch_bin)
        print(json.dumps(res, indent=2))
        return 0

    if args.restore:
        res = restore_theme(args.config, args.backup_dir)
        if args.json:
            print(json.dumps(res, indent=2))
        elif not res["ok"]:
            print(f"RetroArch restore failed: {res['reason']}. Backup kept.")
        elif res.get("restored"):
            print(f"Restored {res['keys_restored']} original RetroArch theme keys.")
        else:
            print("No RetroArch backup found; nothing to restore.")
        return 0 if res.get("ok") else 1

    res = apply_theme(
        cfg_path=args.config,
        backup_dir=args.backup_dir,
        assets_root=args.assets_root,
        mode=args.mode,
        accent=args.accent,
        driver=args.driver,
        res_override=args.res,
        ra_bin_override=args.retroarch_bin,
        theme_active_path=args.theme_active,
        theme_root=args.theme_root,
        companion_cfg=args.companion_cfg,
    )
    if args.json:
        print(json.dumps(res, indent=2))
    elif res.get("ok"):
        print(f"RetroArch synced: {res['palette']} (driver={res['driver']}, ozone={res['ozone_tier']})")
    else:
        print(f"RetroArch sync skipped: {res.get('reason', 'unknown')}")
    return 0 if res.get("ok") or res.get("skipped") else 1


if __name__ == "__main__":
    sys.exit(main())
