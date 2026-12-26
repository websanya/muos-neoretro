#!/usr/bin/env python3
"""NeoRetro RetroArch Theme Sync (On-Device, Pure Python 3 Stdlib, Reversible).

Harmonizes all three RetroArch menu drivers (`ozone`, `xmb`, `rgui`) plus in-game
OSD typography with NeoRetro Dark / Light and all 6 accent variants while keeping
each driver's native RetroArch look intact (not mimicking Pickles):

  - RGUI:  100% exact NeoRetro custom `.cfg` presets (`rgui_menu_color_theme = "0"`)
           with architectural border framing and mode-tuned shadows.
  - XMB:   Native-resolution NeoRetro silk-wave wallpaper (`menu_shader_pipeline = "0"`),
           exact RGB text color (`menu_font_color_*`), native line-art icons (`9`/`10`),
           and `IBMPlexSans-SemiBold.ttf`.
  - Ozone: Harmonic built-in Ozone themes (Dracula/Nord/Gruvbox Dark on Dark,
           Solarized Light on Light) using integer or string format matching the installed
           RetroArch build, paired with `IBMPlexSans-SemiBold.ttf` via `ozone_font`.
           Experimental runtime `ozone_omarchy.cfg` requires explicit `--allow-omarchy`.

Safety guarantees:
  - Never follows symlinks on target config, backup, or palette files.
  - Refuses to edit while `retroarch` is running (exit code 2) unless `--ignore-running`.
  - Fails closed if `retroarch_orig.json` is corrupt/invalid or an orphaned legacy
    `retroarch.cfg.orig` exists without a valid JSON snapshot.
  - Byte-safe editing (`surrogateescape`, `split("\\n")`) preserving `#include`, inline
    comments, unrelated settings, and last-wins duplicate-key semantics.
  - Never copies full `retroarch.cfg` (secrets like cheevos/netplay passwords) to backup.
  - 3-way restore reverts only keys Companion actually modified whose current value still
    matches the last applied value, preserving later user edits.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import nrv_state  # noqa: E402

STORAGE = nrv_state.STORAGE
COMP_DIR = STORAGE / "init/neoretro-companion"
BK_DIR = nrv_state.BK_DIR
RA_CONF_DEFAULT = Path("/opt/muos/share/info/config/retroarch.cfg")
THEME_ACTIVE_DEFAULT = nrv_state.THEME_ACTIVE_DEFAULT
THEME_ROOT_DEFAULT = STORAGE / "theme"
SCREEN_W = Path("/opt/muos/device/config/screen/width")
SCREEN_H = Path("/opt/muos/device/config/screen/height")
PROC_ROOT = Path("/proc")

VALID_MODES = ("auto", "dark", "light")
VALID_DRIVERS = ("keep", "ozone", "xmb", "rgui")
VALID_RESOLUTIONS = ("640x480", "720x480", "720x720", "1024x768", "1280x720")

EXIT_RUNNING = 2

# Keys managed by NeoRetro RetroArch Theme Sync. Original values are backed up
# once in retroarch_orig.json and restored cleanly via 3-way restore on `--restore`.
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
        "entries_border": "6E63A6",
        "msg_bg": "201B36",
        "border_dark": "221C38",
        "border_light": "30284E",
        "ink": "F6F1E6",
        "muted": "ACA3CE",
        "accent": "E27996",
        "rgui_title": "56D4CA",
        "rgui_hover": "FF82A4",
        "shadow": "0A0814",
        "particle": "30284E",
        "osd_color": "e27996",
        "font_rgb": (246, 241, 230),
        "xmb_theme": "9",
        "xmb_alpha": "90",
        "xmb_shadows": "true",
        "rgui_shadows": "true",
        "ozone_int": "7",
        "ozone_str": "dracula",
    },
    ("dark", "cool"): {
        "slug": "neoretro_dark_cyan",
        "label": "NeoRetro Dark (Cyan)",
        "bg": "141122",
        "bg2": "171A2B",
        "sidebar": "0C0918",
        "selection": "26444E",
        "entries_border": "427E85",
        "msg_bg": "1B2536",
        "border_dark": "1D2E38",
        "border_light": "2B4350",
        "ink": "F6F1E6",
        "muted": "ACA3CE",
        "accent": "56D4CA",
        "rgui_title": "E27996",
        "rgui_hover": "6DE8DE",
        "shadow": "0A0814",
        "particle": "2B4350",
        "osd_color": "56d4ca",
        "font_rgb": (246, 241, 230),
        "xmb_theme": "9",
        "xmb_alpha": "90",
        "xmb_shadows": "true",
        "rgui_shadows": "true",
        "ozone_int": "2",
        "ozone_str": "nord",
    },
    ("dark", "warm"): {
        "slug": "neoretro_dark_amber",
        "label": "NeoRetro Dark (Amber)",
        "bg": "141122",
        "bg2": "1D1829",
        "sidebar": "0C0918",
        "selection": "463925",
        "entries_border": "7E6B46",
        "msg_bg": "262030",
        "border_dark": "2D251E",
        "border_light": "3F3328",
        "ink": "F6F1E6",
        "muted": "ACA3CE",
        "accent": "DFC07A",
        "rgui_title": "56D4CA",
        "rgui_hover": "F2D28B",
        "shadow": "0A0814",
        "particle": "3F3328",
        "osd_color": "dfc07a",
        "font_rgb": (246, 241, 230),
        "xmb_theme": "9",
        "xmb_alpha": "90",
        "xmb_shadows": "true",
        "rgui_shadows": "true",
        "ozone_int": "3",
        "ozone_str": "gruvbox_dark",
    },
    ("light", "primary"): {
        "slug": "neoretro_light_terracotta",
        "label": "NeoRetro Light (Terracotta)",
        "bg": "F8F4EC",
        "bg2": "EFE8DC",
        "sidebar": "EFE8DC",
        "selection": "EAE2D3",
        "entries_border": "8C7D68",
        "msg_bg": "FFFFFF",
        "border_dark": "8C7D68",
        "border_light": "CFC4B2",
        "ink": "241D2E",
        "muted": "6C6076",
        "accent": "8F3B33",
        "rgui_title": "1B5A51",
        "rgui_hover": "9E3229",
        "shadow": "E4D9C6",
        "particle": "D8CCB8",
        "osd_color": "f6f1e6",
        "font_rgb": (36, 29, 46),
        "xmb_theme": "10",
        "xmb_alpha": "88",
        "xmb_shadows": "false",
        "rgui_shadows": "true",
        "ozone_int": "9",
        "ozone_str": "solarized_light",
    },
    ("light", "cool"): {
        "slug": "neoretro_light_jade",
        "label": "NeoRetro Light (Jade)",
        "bg": "F8F4EC",
        "bg2": "EFE8DC",
        "sidebar": "EFE8DC",
        "selection": "D6E5DE",
        "entries_border": "8C7D68",
        "msg_bg": "FFFFFF",
        "border_dark": "8C7D68",
        "border_light": "CAD8D1",
        "ink": "1D2B27",
        "muted": "5A6B66",
        "accent": "1B5A51",
        "rgui_title": "8F3B33",
        "rgui_hover": "0E443D",
        "shadow": "DCE5E0",
        "particle": "CAD8D1",
        "osd_color": "56d4ca",
        "font_rgb": (29, 43, 39),
        "xmb_theme": "10",
        "xmb_alpha": "88",
        "xmb_shadows": "false",
        "rgui_shadows": "true",
        "ozone_int": "9",
        "ozone_str": "solarized_light",
    },
    ("light", "warm"): {
        "slug": "neoretro_light_cobalt",
        "label": "NeoRetro Light (Cobalt)",
        "bg": "F8F4EC",
        "bg2": "EFE8DC",
        "sidebar": "EFE8DC",
        "selection": "D9E2EC",
        "entries_border": "8C7D68",
        "msg_bg": "FFFFFF",
        "border_dark": "8C7D68",
        "border_light": "CAD3DE",
        "ink": "1E2734",
        "muted": "5A6576",
        "accent": "2C4D75",
        "rgui_title": "1B5A51",
        "rgui_hover": "1A365C",
        "shadow": "DCE2EA",
        "particle": "CAD3DE",
        "osd_color": "8eb8ff",
        "font_rgb": (30, 39, 52),
        "xmb_theme": "10",
        "xmb_alpha": "88",
        "xmb_shadows": "false",
        "rgui_shadows": "true",
        "ozone_int": "9",
        "ozone_str": "solarized_light",
    },
}

CFG_LINE_RE = re.compile(r'^\s*([A-Za-z0-9_]+)\s*=\s*"([^"]*)"(?:\s*#.*)?\s*$')
CFG_UNQUOTED_RE = re.compile(r'^\s*([A-Za-z0-9_]+)\s*=\s*([^\s#]+)(?:\s*#.*)?\s*$')


class CorruptBackupError(RuntimeError):
    """Raised when the RetroArch backup snapshot is corrupt, invalid, or inconsistent."""


def _is_safe_target(p: Path) -> bool:
    return nrv_state.is_safe_target(p)


def _atomic_write_text(
    dest: Path,
    text: str,
    mode: int = 0o644,
    encoding: str = "utf-8",
    errors: str = "strict",
) -> None:
    nrv_state.atomic_write_text(dest, text, mode=mode, encoding=encoding, errors=errors)


def is_retroarch_running(proc_root: Path = PROC_ROOT) -> bool:
    """Return True if a `retroarch` process is currently running (pure stdlib /proc scan)."""
    if not proc_root.is_dir():
        return False
    try:
        entries = list(proc_root.iterdir())
    except OSError:
        return False
    for entry in entries:
        if not entry.name.isdigit():
            continue
        comm_p = entry / "comm"
        try:
            if comm_p.is_file() and comm_p.read_text(encoding="utf-8", errors="ignore").strip() == "retroarch":
                return True
        except OSError:
            pass
        cmd_p = entry / "cmdline"
        try:
            raw = cmd_p.read_bytes()
            if raw:
                argv0 = raw.split(b"\x00", 1)[0].decode("utf-8", errors="ignore")
                if Path(argv0).name == "retroarch":
                    return True
        except OSError:
            pass
    return False


def parse_cfg_line(line: str) -> tuple[str, str] | None:
    clean = line.rstrip("\r")
    stripped = clean.strip()
    if not stripped or stripped.startswith("#"):
        return None
    m = CFG_LINE_RE.match(clean)
    if m:
        return m.group(1), m.group(2)
    m2 = CFG_UNQUOTED_RE.match(clean)
    if m2:
        return m2.group(1), m2.group(2)
    return None


def _split_cfg_lines(text: str) -> list[str]:
    """Split config text strictly on LF (`\\n`) so vertical tabs/form feeds/U+2028 are untouched."""
    if not text:
        return []
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


def read_cfg_values(cfg_path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not cfg_path.is_file() or cfg_path.is_symlink():
        return values
    text = cfg_path.read_text(encoding="utf-8", errors="surrogateescape")
    for line in _split_cfg_lines(text):
        parsed = parse_cfg_line(line)
        if parsed:
            values[parsed[0]] = parsed[1]
    return values


def update_cfg_atomic(cfg_path: Path, updates: dict[str, str | None]) -> None:
    """Atomically apply key updates (`str` -> set value, `None` -> delete key)
    preserving raw bytes (`surrogateescape`), `#include` lines, inline comments on
    untouched lines, and RetroArch last-wins duplicate-key semantics."""
    if not _is_safe_target(cfg_path):
        raise OSError(f"Refusing to edit symlinked config: {cfg_path}")
    if not cfg_path.is_file():
        raise FileNotFoundError(f"RetroArch config not found: {cfg_path}")

    raw_text = cfg_path.read_text(encoding="utf-8", errors="surrogateescape")
    raw_lines = _split_cfg_lines(raw_text)

    # Keep trailing `#include` directives (and any blank lines between/after them) at the end
    idx = len(raw_lines)
    while idx > 0:
        cur = raw_lines[idx - 1].lstrip()
        if cur.startswith("#include"):
            idx -= 1
        elif cur == "" and idx < len(raw_lines):
            idx -= 1
        else:
            break
    # Trim any leading blank lines out of include_tail if no #include was actually captured
    if not any(ln.lstrip().startswith("#include") for ln in raw_lines[idx:]):
        idx = len(raw_lines)
    body_lines = raw_lines[:idx]
    include_tail = raw_lines[idx:]

    # Track the LAST occurrence index for each key in body_lines (last-wins semantics)
    last_occurrence: dict[str, int] = {}
    for pos, line in enumerate(body_lines):
        parsed = parse_cfg_line(line)
        if parsed and parsed[0] in updates:
            last_occurrence[parsed[0]] = pos

    out_lines: list[str] = []
    updated_keys: set[str] = set()
    for pos, line in enumerate(body_lines):
        parsed = parse_cfg_line(line)
        if parsed and parsed[0] in updates:
            key = parsed[0]
            val = updates[key]
            if val is None:
                # Removing a key deletes all occurrences so it becomes truly absent
                updated_keys.add(key)
                continue
            if pos == last_occurrence[key]:
                out_lines.append(f'{key} = "{val}"')
                updated_keys.add(key)
            else:
                # Preserve earlier duplicate lines intact so last-wins semantics & order never shift
                out_lines.append(line)
        else:
            out_lines.append(line)

    # Append any newly introduced keys BEFORE trailing `#include` lines
    for key, val in updates.items():
        if key not in updated_keys and val is not None:
            out_lines.append(f'{key} = "{val}"')

    out_lines.extend(include_tail)
    _atomic_write_text(cfg_path, "\n".join(out_lines) + "\n", encoding="utf-8", errors="surrogateescape")


def normalize_accent(raw: str, mode: str) -> str:
    del mode
    v = (raw or "").strip().lower()
    if v in ("cool", "cyan", "jade", "dark_cyan", "light_jade"):
        return "cool"
    if v in ("warm", "amber", "cobalt", "dark_amber", "light_cobalt"):
        return "warm"
    if v in ("primary", "rose", "terracotta", "dark", "light", "default"):
        return "primary"
    return "primary"


def detect_mode(theme_active_path: Path) -> str | None:
    """Return 'dark' or 'light' only for exact NeoRetro Dark / NeoRetro Light, else None."""
    active_name = nrv_state.read_active_theme_name(theme_active_path)
    return nrv_state.neoretro_theme_mode(active_name)


def read_simple_env(env_path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not env_path.is_file() or env_path.is_symlink():
        return out
    for line in _split_cfg_lines(env_path.read_text(encoding="utf-8", errors="ignore")):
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
    candidates = nrv_state.NEORETRO_THEME_NAMES.get(mode, ("NeoRetro Dark", "NeoRetro-Dark"))
    for theme_name in (*candidates, "active"):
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


def _scan_binary_for_omarchy(ra_bin: Path) -> bool:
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


def supports_ozone_omarchy(ra_bin: Path | None, cache_dir: Path | None = None) -> bool:
    """Streaming check for mainline RetroArch runtime `ozone_omarchy.cfg` loader, cached by (path, size, mtime_ns)."""
    if ra_bin is None or not ra_bin.is_file():
        return False
    try:
        st = ra_bin.stat()
    except OSError:
        return False

    cache_path = (cache_dir / "ra_probe_cache.json") if cache_dir is not None else None
    if cache_path is not None and cache_path.is_file() and not cache_path.is_symlink():
        try:
            cached = json.loads(cache_path.read_text(encoding="utf-8"))
            if (
                isinstance(cached, dict)
                and cached.get("path") == str(ra_bin)
                and cached.get("size") == st.st_size
                and cached.get("mtime_ns") == st.st_mtime_ns
                and isinstance(cached.get("supports_omarchy"), bool)
            ):
                return cached["supports_omarchy"]
        except (OSError, ValueError, json.JSONDecodeError):
            pass

    result = _scan_binary_for_omarchy(ra_bin)
    if cache_path is not None and _is_safe_target(cache_path):
        try:
            payload = {
                "path": str(ra_bin),
                "size": st.st_size,
                "mtime_ns": st.st_mtime_ns,
                "supports_omarchy": result,
            }
            _atomic_write_text(cache_path, json.dumps(payload, indent=2, sort_keys=True) + "\n")
        except OSError:
            pass
    return result


def render_rgui_preset_text(pal: dict[str, Any]) -> str:
    return (
        f"# {pal['label']} - RetroArch RGUI Custom Theme Preset\n"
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
        f"# {pal['label']} - RetroArch Ozone Runtime Palette (NeoRetro Companion)\n"
        f'ozone_background = "0x{pal["bg"]}"\n'
        f'ozone_sidebar = "0x{pal["sidebar"]}"\n'
        f'ozone_accent = "0x{pal["accent"]}"\n'
        f'ozone_text = "0x{pal["ink"]}"\n'
        f'ozone_text_sublabel = "0x{pal["muted"]}"\n'
        f'ozone_selection = "0x{pal["selection"]}"\n'
        f'ozone_entries_border = "0x{pal["entries_border"]}"\n'
        f'ozone_message_background = "0x{pal["msg_bg"]}"\n'
    )


def _validate_snapshot(loaded: Any, backup_json: Path) -> dict[str, Any]:
    if not isinstance(loaded, dict):
        raise CorruptBackupError(f"Invalid RetroArch backup snapshot (not a JSON object): {backup_json}")
    version = loaded.get("version")
    if version not in (1, 2):
        raise CorruptBackupError(f"Unsupported RetroArch backup snapshot version {version!r}: {backup_json}")
    keys = loaded.get("keys")
    if not isinstance(keys, dict) or not keys:
        raise CorruptBackupError(f"Invalid or empty 'keys' in RetroArch backup snapshot: {backup_json}")
    if version == 2:
        applied = loaded.get("applied_keys")
        if applied is not None and not isinstance(applied, dict):
            raise CorruptBackupError(f"Invalid 'applied_keys' in RetroArch backup snapshot: {backup_json}")
    return loaded


def ensure_backup(cfg_path: Path, backup_dir: Path, cur_values: dict[str, str]) -> dict[str, Any]:
    """Snapshot original managed RetroArch keys once before the first edit.

    Fails closed (`CorruptBackupError`) if an existing snapshot is corrupt/invalid or if
    a legacy `retroarch.cfg.orig` exists without a valid `retroarch_orig.json`.
    Never copies full `retroarch.cfg` (which may contain cheevos/netplay passwords).
    """
    backup_json = backup_dir / "retroarch_orig.json"
    legacy_raw = backup_dir / "retroarch.cfg.orig"

    if backup_json.is_symlink():
        raise CorruptBackupError(f"Refusing symlinked RetroArch backup snapshot: {backup_json}")

    if backup_json.exists():
        try:
            loaded = json.loads(backup_json.read_text(encoding="utf-8"))
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            raise CorruptBackupError(f"Corrupt RetroArch backup snapshot {backup_json}: {exc}") from exc
        return _validate_snapshot(loaded, backup_json)

    if legacy_raw.exists() or legacy_raw.is_symlink():
        raise CorruptBackupError(
            f"Legacy {legacy_raw.name} exists without {backup_json.name}; "
            "refusing to create a fresh snapshot from potentially themed retroarch.cfg."
        )

    backup_dir.mkdir(parents=True, exist_ok=True)
    omarchy_path = cfg_path.parent / "ozone_omarchy.cfg"
    omarchy_existed = omarchy_path.is_file() and not omarchy_path.is_symlink()

    snapshot: dict[str, Any] = {
        "version": 2,
        "config_path": str(cfg_path),
        "keys": {k: cur_values.get(k, None) for k in MANAGED_KEYS},
        "applied_keys": {},
        "ozone_omarchy_existed": omarchy_existed,
        "ozone_omarchy_modified": False,
    }
    _atomic_write_text(backup_json, json.dumps(snapshot, indent=2, sort_keys=True) + "\n")
    return snapshot


def _persist_snapshot(backup_dir: Path, snapshot: dict[str, Any]) -> None:
    backup_json = backup_dir / "retroarch_orig.json"
    _atomic_write_text(backup_json, json.dumps(snapshot, indent=2, sort_keys=True) + "\n")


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
    allow_omarchy: bool = False,
    ignore_running: bool = False,
) -> dict[str, Any]:
    if mode not in VALID_MODES:
        raise ValueError(f"Invalid mode: {mode}")
    if driver not in VALID_DRIVERS:
        raise ValueError(f"Invalid driver: {driver}")

    if not cfg_path.is_file():
        return {"ok": False, "skipped": True, "reason": f"retroarch.cfg not found at {cfg_path}"}
    if cfg_path.is_symlink():
        raise OSError(f"Refusing to modify symlinked retroarch.cfg: {cfg_path}")

    if not ignore_running and is_retroarch_running():
        return {
            "ok": False,
            "running": True,
            "reason": "RetroArch is currently running; close game first so RetroArch does not overwrite config on exit.",
        }

    if mode == "auto":
        resolved_mode = detect_mode(theme_active_path)
        if resolved_mode is None:
            active_name = nrv_state.read_active_theme_name(theme_active_path) or "none"
            return {
                "ok": False,
                "skipped": True,
                "reason": f"Active theme is not NeoRetro ({active_name}); RetroArch sync paused.",
            }
    else:
        resolved_mode = mode

    comp_cfg_path = companion_cfg or (assets_root / "config.env")
    resolved_accent = (
        detect_accent(resolved_mode, theme_root, comp_cfg_path)
        if accent == "auto"
        else normalize_accent(accent, resolved_mode)
    )
    pal = RA_PALETTES[(resolved_mode, resolved_accent)]

    with nrv_state.companion_lock(backup_dir / nrv_state.LOCK_NAME):
        cur_values = read_cfg_values(cfg_path)
        try:
            snapshot = ensure_backup(cfg_path, backup_dir, cur_values)
        except CorruptBackupError as exc:
            return {"ok": False, "corrupt_backup": True, "reason": str(exc)}

        # Upgrade v1 snapshot in memory to v2 tracking while preserving original `keys`
        if snapshot.get("version", 1) < 2:
            snapshot["version"] = 2
            snapshot.setdefault("applied_keys", {})
            snapshot.setdefault("ozone_omarchy_modified", False)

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

        # 3. Determine Ozone palette tier (omarchy_exact gated behind explicit --allow-omarchy)
        ra_bin = find_retroarch_binary(ra_bin_override)
        has_omarchy = allow_omarchy and supports_ozone_omarchy(ra_bin, cache_dir=backup_dir)
        omarchy_path = cfg_path.parent / "ozone_omarchy.cfg"
        if has_omarchy:
            if not _is_safe_target(omarchy_path):
                raise OSError(f"Refusing to modify symlinked Ozone palette: {omarchy_path}")
            omarchy_bk = backup_dir / "ozone_omarchy.cfg.orig"
            if (
                not snapshot.get("ozone_omarchy_modified")
                and omarchy_path.is_file()
                and not omarchy_path.is_symlink()
                and not omarchy_bk.exists()
                and not omarchy_bk.is_symlink()
            ):
                nrv_state.atomic_write_bytes(omarchy_bk, omarchy_path.read_bytes())
                snapshot["ozone_omarchy_existed"] = True
            _atomic_write_text(omarchy_path, render_ozone_omarchy_text(pal))
            snapshot["ozone_omarchy_modified"] = True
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

        applied_keys = snapshot.setdefault("applied_keys", {})
        for k, v in updates.items():
            if v is not None:
                applied_keys[k] = v
        _persist_snapshot(backup_dir, snapshot)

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


def restore_theme(
    cfg_path: Path,
    backup_dir: Path,
    force_restore: bool = False,
    ignore_running: bool = False,
) -> dict[str, Any]:
    """2-stage 3-way restore of RetroArch theme settings.

    Stage 1 (RESTORE): validate snapshot, check running RA, restore only keys Companion
    modified (preserving later user edits unless `force_restore=True`) and `ozone_omarchy.cfg`
    only if Companion modified it. If `retroarch.cfg` is absent, returns `ok: True, restored: False`
    so Uninstall never deadlocks.
    Stage 2 (CLEANUP): remove snapshot, omarchy backup, and any legacy `retroarch.cfg.orig`.
    Cleanup failures emit `cleanup_warning` while keeping `ok: True, restored: True`.
    """
    if not ignore_running and is_retroarch_running():
        return {
            "ok": False,
            "running": True,
            "restored": False,
            "reason": "RetroArch is currently running; close game first so RetroArch does not overwrite config on exit.",
        }

    backup_json = backup_dir / "retroarch_orig.json"
    if backup_json.is_symlink():
        return {"ok": False, "restored": False, "reason": f"unsafe symlinked backup snapshot: {backup_json}"}
    if not backup_json.exists():
        return {"ok": True, "restored": False, "reason": "no backup snapshot found"}
    if not backup_json.is_file():
        return {"ok": False, "restored": False, "reason": f"backup snapshot is not a file: {backup_json}"}

    with nrv_state.companion_lock(backup_dir / nrv_state.LOCK_NAME):
        try:
            loaded = json.loads(backup_json.read_text(encoding="utf-8"))
            snapshot = _validate_snapshot(loaded, backup_json)
        except (OSError, ValueError, json.JSONDecodeError, CorruptBackupError) as exc:
            return {"ok": False, "restored": False, "reason": f"cannot read backup snapshot: {exc}"}

        if cfg_path.is_symlink():
            return {"ok": False, "restored": False, "reason": f"unsafe symlinked config: {cfg_path}"}
        if not cfg_path.exists():
            return {"ok": True, "restored": False, "reason": "retroarch.cfg absent; nothing to restore"}
        if not cfg_path.is_file():
            return {"ok": False, "restored": False, "reason": f"retroarch.cfg is not a regular file: {cfg_path}"}

        orig_keys: dict[str, Any] = snapshot["keys"]
        version = snapshot.get("version", 1)
        applied_keys: dict[str, Any] | None = snapshot.get("applied_keys") if version >= 2 else None
        cur_values = read_cfg_values(cfg_path)

        restore_map: dict[str, str | None] = {}
        preserved_keys: list[str] = []
        for k in MANAGED_KEYS:
            if k not in orig_keys:
                continue
            if applied_keys is not None:
                if k not in applied_keys:
                    # Companion never modified this key (e.g. menu_driver with --driver keep)
                    continue
                if not force_restore and k in cur_values and cur_values[k] != str(applied_keys[k]):
                    preserved_keys.append(k)
                    continue
            v = orig_keys[k]
            restore_map[k] = str(v) if v is not None else None

        omarchy_path = cfg_path.parent / "ozone_omarchy.cfg"
        omarchy_bk = backup_dir / "ozone_omarchy.cfg.orig"
        omarchy_existed = bool(snapshot.get("ozone_omarchy_existed"))
        if version >= 2:
            touch_omarchy = bool(snapshot.get("ozone_omarchy_modified"))
        else:
            # v1 backward compat: touch only if we backed up an original or the file carries our NeoRetro header
            if omarchy_existed:
                touch_omarchy = omarchy_bk.is_file() and not omarchy_bk.is_symlink()
            else:
                touch_omarchy = (
                    omarchy_path.is_file()
                    and not omarchy_path.is_symlink()
                    and "NeoRetro Companion" in omarchy_path.read_text(encoding="utf-8", errors="ignore")
                )

        if touch_omarchy:
            if not _is_safe_target(omarchy_path) or (omarchy_path.exists() and not omarchy_path.is_file()):
                return {"ok": False, "restored": False, "reason": f"unsafe Ozone config path: {omarchy_path}"}
            if omarchy_existed and (not omarchy_bk.is_file() or omarchy_bk.is_symlink()):
                return {"ok": False, "restored": False, "reason": f"Ozone backup unavailable: {omarchy_bk}"}

        # STAGE 1: RESTORE
        try:
            if restore_map:
                update_cfg_atomic(cfg_path, restore_map)
            if touch_omarchy:
                if omarchy_existed:
                    nrv_state.atomic_write_bytes(omarchy_path, omarchy_bk.read_bytes())
                else:
                    omarchy_path.unlink(missing_ok=True)
        except OSError as exc:
            return {"ok": False, "restored": False, "reason": str(exc)}

        # STAGE 2: CLEANUP (never turns a successful restore into a failure)
        cleanup_warnings: list[str] = []
        legacy_raw = backup_dir / "retroarch.cfg.orig"
        for stale in (backup_json, omarchy_bk, legacy_raw):
            try:
                if stale.is_symlink():
                    cleanup_warnings.append(f"skipped symlink cleanup: {stale.name}")
                elif stale.exists():
                    stale.unlink()
            except OSError as exc:
                cleanup_warnings.append(f"could not remove {stale.name}: {exc}")

    res: dict[str, Any] = {
        "ok": True,
        "restored": True,
        "keys_restored": len(restore_map),
        "preserved_keys": preserved_keys,
    }
    if cleanup_warnings:
        res["cleanup_warning"] = "; ".join(cleanup_warnings)
    return res


def status_info(cfg_path: Path, backup_dir: Path, ra_bin_override: Path | None = None) -> dict[str, Any]:
    cur = read_cfg_values(cfg_path)
    ra_bin = find_retroarch_binary(ra_bin_override)
    return {
        "config_exists": cfg_path.is_file(),
        "backup_exists": (backup_dir / "retroarch_orig.json").is_file(),
        "retroarch_running": is_retroarch_running(),
        "menu_driver": cur.get("menu_driver", "unknown"),
        "ozone_menu_color_theme": cur.get("ozone_menu_color_theme", ""),
        "rgui_menu_theme_preset": cur.get("rgui_menu_theme_preset", ""),
        "menu_wallpaper": cur.get("menu_wallpaper", ""),
        "supports_ozone_omarchy": supports_ozone_omarchy(ra_bin, cache_dir=backup_dir if backup_dir.is_dir() else None),
    }


def main(argv: list[str] | None = None) -> int:
    nrv_state.cleanup_legacy_tasks()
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
    ap.add_argument("--allow-omarchy", action="store_true", help="Enable experimental ozone_omarchy.cfg tier")
    ap.add_argument("--force-restore", action="store_true", help="Restore all modified keys even if user edited them")
    ap.add_argument("--ignore-running", action="store_true", help="Proceed even if RetroArch is running")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args(argv)

    if args.status:
        res = status_info(args.config, args.backup_dir, ra_bin_override=args.retroarch_bin)
        print(json.dumps(res, indent=2))
        return 0

    if args.restore:
        res = restore_theme(
            args.config,
            args.backup_dir,
            force_restore=args.force_restore,
            ignore_running=args.ignore_running,
        )
        if args.json:
            print(json.dumps(res, indent=2))
        elif res.get("running"):
            print(f"RetroArch restore postponed: {res['reason']}")
        elif not res["ok"]:
            print(f"RetroArch restore failed: {res['reason']}. Backup kept.")
        elif res.get("restored"):
            msg = f"Restored {res['keys_restored']} original RetroArch theme keys."
            if res.get("preserved_keys"):
                msg += f" Kept user edits: {', '.join(res['preserved_keys'])}."
            if res.get("cleanup_warning"):
                msg += f" Cleanup warning: {res['cleanup_warning']}."
            print(msg)
        else:
            print(f"RetroArch restore: {res.get('reason', 'nothing to restore')}.")
        if res.get("running"):
            return EXIT_RUNNING
        return 0 if res.get("ok") else 1

    try:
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
            allow_omarchy=args.allow_omarchy,
            ignore_running=args.ignore_running,
        )
    except OSError as exc:
        if args.json:
            print(json.dumps({"ok": False, "reason": str(exc)}, indent=2))
        else:
            print(f"RetroArch sync failed: {exc}")
        return 1

    if args.json:
        print(json.dumps(res, indent=2))
    elif res.get("ok"):
        print(f"RetroArch synced: {res['palette']} (driver={res['driver']}, ozone={res['ozone_tier']})")
    elif res.get("running"):
        print(f"RetroArch sync postponed: {res['reason']}")
    elif res.get("skipped"):
        print(f"RetroArch sync skipped: {res.get('reason', 'unknown')}")
    else:
        print(f"RetroArch sync failed: {res.get('reason', 'unknown')}")
    if res.get("running"):
        return EXIT_RUNNING
    return 0 if res.get("ok") or res.get("skipped") else 1


if __name__ == "__main__":
    sys.exit(main())
