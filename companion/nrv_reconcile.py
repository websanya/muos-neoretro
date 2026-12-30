#!/usr/bin/env python3
"""Declarative profile & reconcile engine for NeoRetro Companion v1.3.0 (Pure Python 3.11 Stdlib).

Keeps desired state in `config.env` (preserving comments and unknown keys) and applies
safe, idempotent updates without mutating global settings when:
  - preset is `gentle`, OR
  - the active muOS theme is not NeoRetro (unless `--force` is passed).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import boxart_geometry  # noqa: E402
import bulk_game_framer  # noqa: E402
import nrv_state  # noqa: E402

COMP_DIR = SCRIPT_DIR
CFG_FILE = nrv_state.CONFIG_FILE
parse_env = nrv_state.parse_env
CFG_DEFAULT_FILE = COMP_DIR / "config.env.default"
BK_DIR = nrv_state.BK_DIR
RUN_DIR = Path("/run/neoretro-companion")
STORAGE = nrv_state.STORAGE
CAT_ROOT = STORAGE / "info/catalogue"
THEME_ROOT = STORAGE / "theme"
VISUAL_DIR = Path("/opt/muos/config/visual")
ADV_DIR = Path("/opt/muos/config/settings/advanced")
USER_INIT_FILE = ADV_DIR / "user_init"
THEME_ACTIVE_FILE = nrv_state.THEME_ACTIVE_DEFAULT
MUOS_VERSION_FILE = Path("/opt/muos/config/system/version")
SAFE_QUIT_FILE = Path("/run/muos/safe_quit")
SCREEN_W_FILE = Path("/opt/muos/device/config/screen/width")
SCREEN_H_FILE = Path("/opt/muos/device/config/screen/height")
INIT_DIR = COMP_DIR.parent
APP_BASES = (
    STORAGE / "application",
    Path("/mnt/sdcard/MUOS/application"),
    Path("/mnt/mmc/MUOS/application"),
)

EXCLUDED_SYSTEMS = frozenset({"Folder", "Collection", "Application", "Archive"})
LEGACY_CANVASES = nrv_state.LEGACY_CANVASES
# Theme-variant sibling box dirs scanned for right-half crop candidates alongside `box/`.
SIBLING_BOX_DIRS: tuple[str, ...] = ("box_dark", "box_light", "box_midnight", "box_daylight")
# bulk_game_framer's checked cache: '<sys>/<subdir>/<name>' -> [st_size, st_mtime_ns]
# for legacy-canvas covers already probed and confirmed NOT right-half.
RIGHT_HALF_CACHE_FILE = BK_DIR / "game-box" / "right_half_checked.json"
VALID_PRESETS = ("screenshots", "gentle", "custom")
VALID_EXPLORE_MODES = nrv_state.VALID_EXPLORE_MODES
VALID_ONLY_SCOPES = ("explore", "daynight", "ra")
VALID_DAYNIGHT_MODES = ("auto", "manual", "off")
STRING_KEYS = frozenset({
    "PRESET",
    "NIGHT_RGB_MODE",
    "THEME_DARK",
    "THEME_LIGHT",
    "DARK_ALT",
    "LIGHT_ALT",
    "EXPLORE_MODE",
    "DAYNIGHT_MODE",
})

_ENV_LINE_RE = nrv_state.ENV_LINE_RE
_ENV_KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_ENV_STR_VAL_RE = re.compile(r"^[A-Za-z0-9_ ./:-]*$")
_ENV_BARE_VAL_RE = re.compile(r"^[A-Za-z0-9_./:-]+$")
_VER_RE = re.compile(r"(\d{4})")


def _validate_env_pair(key: str, val: str | int) -> str:
    if not _ENV_KEY_RE.match(key):
        raise ValueError(f"Unsafe config key: {key!r}")
    text = str(val)
    pat = _ENV_STR_VAL_RE if key in STRING_KEYS else _ENV_BARE_VAL_RE
    if not pat.match(text):
        raise ValueError(f"Unsafe config value for {key}: {text!r}")
    return text


def _format_env_val(key: str, val: str | int) -> str:
    text = _validate_env_pair(key, val)
    if key in STRING_KEYS:
        return f"'{text}'"
    if text.isdigit():
        return text
    return f"'{text}'"


def merge_write_env(
    path: Path,
    updates: dict[str, str | int],
    default_path: Path | None = None,
) -> None:
    """Merge `updates` into `path`, preserving comments, blank lines, and unknown keys."""
    if not nrv_state.is_safe_target(path):
        raise OSError(f"Refusing to write symlinked config: {path}")

    base_lines: list[str] = []
    source = path if path.is_file() and not path.is_symlink() else default_path
    if source is not None and source.is_file() and not source.is_symlink():
        try:
            base_lines = source.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            base_lines = []

    seen: set[str] = set()
    new_lines: list[str] = []
    for raw in base_lines:
        m = _ENV_LINE_RE.match(raw.strip())
        if m and m.group(1) in updates:
            k = m.group(1)
            new_lines.append(f"{k}={_format_env_val(k, updates[k])}")
            seen.add(k)
        else:
            new_lines.append(raw)

    for k, v in updates.items():
        if k not in seen:
            new_lines.append(f"{k}={_format_env_val(k, v)}")

    nrv_state.atomic_write_text(path, "\n".join(new_lines) + "\n")


def detect_active_theme(theme_active_file: Path | None = None) -> tuple[str, bool]:
    path = theme_active_file or THEME_ACTIVE_FILE
    try:
        if path.is_symlink() or not path.is_file():
            return ("", False)
        name = path.read_text(encoding="utf-8", errors="ignore").strip()
    except OSError:
        return ("", False)
    return (name, name.lower() in nrv_state.NEORETRO_THEMES_LOWER)


def _theme_semver(theme_dir: Path) -> tuple[int, int, int]:
    meta_p = theme_dir / ".neoretro.json"
    try:
        data = json.loads(meta_p.read_text(encoding="utf-8"))
        raw = str(data.get("version") or "").strip()
    except (OSError, ValueError, TypeError):
        return (0, 0, 0)
    parts: list[int] = []
    for tok in raw.split(".")[:3]:
        m = re.match(r"(\d+)", tok.strip())
        parts.append(int(m.group(1)) if m else 0)
    while len(parts) < 3:
        parts.append(0)
    return (parts[0], parts[1], parts[2])


def find_theme_dirs(theme_root: Path | None = None, active_theme: str | None = None) -> tuple[str, str, bool]:
    root = theme_root or THEME_ROOT
    prefer_hyphen = bool(active_theme and "-" in active_theme)

    def _pick(candidates: tuple[str, str]) -> tuple[str, bool]:
        present = [name for name in candidates if (root / name).is_dir()]
        if not present:
            return (candidates[0], False)
        best = max(
            present,
            key=lambda name: (
                _theme_semver(root / name),
                int(bool(active_theme and name == active_theme)),
                int(("-" in name) == prefer_hyphen),
            ),
        )
        return (best, True)

    dark, has_dark = _pick(("NeoRetro Dark", "NeoRetro-Dark"))
    light, has_light = _pick(("NeoRetro Light", "NeoRetro-Light"))
    return (dark, light, has_dark and has_light)


def detect_res(screen_w: Path | None = None, screen_h: Path | None = None, comp_dir: Path | None = None) -> str:
    sw = screen_w or SCREEN_W_FILE
    sh = screen_h or SCREEN_H_FILE
    cd = comp_dir or COMP_DIR
    try:
        cand = f"{sw.read_text(encoding='utf-8').strip()}x{sh.read_text(encoding='utf-8').strip()}"
        if (cd / "templates" / cand).is_dir() or cand in ("640x480", "720x480", "720x720", "1024x768", "1280x720"):
            return cand
    except OSError:
        pass
    return "640x480"


def detect_preset_config(
    preset: str,
    has_both_themes: bool,
    existing: dict[str, str] | None = None,
) -> dict[str, str | int]:
    cur = existing or {}
    cur_explore = cur.get("EXPLORE_MODE")
    kept_explore = cur_explore if cur_explore in VALID_EXPLORE_MODES else "hybrid"
    if preset == "screenshots":
        return {
            "PRESET": "screenshots",
            "ENABLE_PERSONALIZE": 1,
            "ENABLE_FOLDERS": 1,
            "ENABLE_COLL_DAEMON": 1,
            "ENABLE_DAYNIGHT": 1 if has_both_themes else 0,
            "DAYNIGHT_MODE": "auto" if has_both_themes else "off",
            "ENABLE_VISUAL": 1,
            "ENABLE_SCRAPPY": 1,
            "ENABLE_RA_THEME": 1,
            "EXPLORE_MODE": kept_explore if cur.get("PRESET") == "screenshots" else "hybrid",
        }
    if preset == "gentle":
        return {
            "PRESET": "gentle",
            "ENABLE_PERSONALIZE": 1,
            "ENABLE_FOLDERS": 1,
            "ENABLE_COLL_DAEMON": 0,
            "ENABLE_DAYNIGHT": 0,
            "DAYNIGHT_MODE": "off",
            "ENABLE_VISUAL": 0,
            "ENABLE_SCRAPPY": 0,
            "ENABLE_RA_THEME": 0,
            "EXPLORE_MODE": kept_explore,
        }
    out: dict[str, str | int] = {"PRESET": "custom"}
    for key in (
        "ENABLE_PERSONALIZE",
        "ENABLE_FOLDERS",
        "ENABLE_COLL_DAEMON",
        "ENABLE_DAYNIGHT",
        "ENABLE_VISUAL",
        "ENABLE_SCRAPPY",
        "ENABLE_RA_THEME",
    ):
        raw = cur.get(key)
        if raw in ("0", "1"):
            out[key] = int(raw)
    if cur.get("DAYNIGHT_MODE") in VALID_DAYNIGHT_MODES:
        out["DAYNIGHT_MODE"] = cur["DAYNIGHT_MODE"]
    out["EXPLORE_MODE"] = kept_explore
    return out


def _catalogue_cache_signature(root: Path, bk_dir: Path | None = None) -> list[list[Any]]:
    sig: list[list[Any]] = []
    try:
        sig.append([".", root.stat().st_mtime_ns, 0, 0, 0])
    except OSError:
        return sig
    for d in sorted(root.iterdir()):
        if d.is_symlink() or not d.is_dir() or d.name.startswith("."):
            continue
        subs = ("box",) + SIBLING_BOX_DIRS
        for sub in subs:
            bd = d / sub
            if bd.is_symlink() or not bd.is_dir():
                continue
            try:
                f_cnt = 0
                max_mt = 0
                tot_sz = 0
                for p in bd.glob("*.png"):
                    if p.name.startswith(".") or p.is_symlink():
                        continue
                    try:
                        st = p.stat()
                    except OSError:
                        continue
                    f_cnt += 1
                    tot_sz += st.st_size
                    if st.st_mtime_ns > max_mt:
                        max_mt = st.st_mtime_ns
                sig.append([f"{d.name}/{sub}", bd.stat().st_mtime_ns, f_cnt, max_mt, tot_sz])
            except OSError:
                continue
    if bk_dir is not None:
        gb = bk_dir / "game-box"
        if gb.is_dir() and not gb.is_symlink():
            for sd in sorted(gb.iterdir()):
                if sd.is_symlink() or not sd.is_dir() or sd.name.startswith("."):
                    continue
                try:
                    bf_cnt = 0
                    bmax_mt = 0
                    btot_sz = 0
                    for p in sd.glob("*.png"):
                        if p.name.startswith(".") or p.is_symlink():
                            continue
                        try:
                            st = p.stat()
                        except OSError:
                            continue
                        bf_cnt += 1
                        btot_sz += st.st_size
                        if st.st_mtime_ns > bmax_mt:
                            bmax_mt = st.st_mtime_ns
                    sig.append([f"@bk/{sd.name}", sd.stat().st_mtime_ns, bf_cnt, bmax_mt, btot_sz])
                except OSError:
                    continue
        rh_cache = gb / RIGHT_HALF_CACHE_FILE.name
        if rh_cache.is_file() and not rh_cache.is_symlink():
            try:
                rst = rh_cache.stat()
                sig.append(["@rh_checked", rst.st_mtime_ns, rst.st_size, rst.st_mtime_ns, rst.st_size])
            except OSError:
                pass
    return sig


def _scan_special_legacy_cards(cat_root: Path, group_name: str) -> int:
    legacy_cnt = 0
    gdir = cat_root / group_name
    if gdir.is_symlink() or not gdir.is_dir():
        return 0
    for sub in ("box", "box_dark", "box_light"):
        bd = gdir / sub
        if bd.is_symlink() or not bd.is_dir():
            continue
        for p in bd.glob("*.png"):
            if p.name.startswith(".") or p.is_symlink() or not p.is_file():
                continue
            tag = nrv_state.read_png_text(p, "NRV_Card")
            if tag is not None:
                if tag.startswith("v1;") or tag.startswith("v2;") or tag in ("v1", "v2"):
                    legacy_cnt += 1
                continue
            dim = nrv_state.read_png_dimensions(p)
            if dim in LEGACY_CANVASES and nrv_state.png_has_alpha(p) and nrv_state.png_corners_transparent(p):
                legacy_cnt += 1
    return legacy_cnt


def _load_right_half_checked(bk_dir: Path | None = None) -> dict[str, list[int]]:
    """Read bulk_game_framer's right-half checked cache ('<sys>/<sub>/<name>' -> [size, mtime_ns])."""
    return bulk_game_framer.load_right_half_checked((bk_dir or BK_DIR) / "game-box")


def _invalidate_scan_cache(bk_dir: Path | None = None) -> None:
    broot = bk_dir or BK_DIR
    try:
        st = nrv_state.load_state(broot)
        if "scan_cache" in st:
            st.pop("scan_cache", None)
            nrv_state.save_state(st, broot)
    except OSError:
        pass


def scan_catalogue_counts(
    cat_root: Path | None = None,
    bk_dir: Path | None = None,
    use_cache: bool = True,
) -> dict[str, Any]:
    """Pure-stdlib PNG header/NRV_Card scan with directory mtime caching (zero ImageMagick calls)."""
    root = cat_root or CAT_ROOT
    broot = bk_dir or BK_DIR
    empty = {
        "unframed_covers": 0,
        "legacy_framed_covers": 0,
        "legacy_unbacked_covers": 0,
        "legacy_right_half_candidates": 0,
        "legacy_folder_cards": 0,
        "legacy_collection_cards": 0,
        "systems_with_unframed": {},
        "folder_cards_count": 0,
    }
    if not root.is_dir() or root.is_symlink():
        return empty

    sig: list[list[Any]] | None = None
    if use_cache and broot.is_dir() and not broot.is_symlink():
        sig = _catalogue_cache_signature(root, bk_dir=broot)
        try:
            cached = nrv_state.load_state(broot).get("scan_cache")
            if isinstance(cached, dict) and cached.get("root") == str(root) and cached.get("sig") == sig:
                counts = cached.get("counts")
                if isinstance(counts, dict) and all(k in counts for k in empty):
                    return dict(counts)
        except OSError:
            pass

    unframed = 0
    legacy_migratable = 0
    legacy_unbacked = 0
    per_sys: dict[str, int] = {}
    folder_cards = 0

    fbox = root / "Folder" / "box"
    if fbox.is_dir() and not fbox.is_symlink():
        folder_cards = sum(1 for p in fbox.glob("*.png") if p.is_file() and not p.is_symlink() and not p.name.startswith("."))

    legacy_folders = _scan_special_legacy_cards(root, "Folder")
    legacy_colls = _scan_special_legacy_cards(root, "Collection")
    rh_checked = _load_right_half_checked(broot)
    rh_candidates = 0

    for d in sorted(root.iterdir()):
        if (
            d.is_symlink()
            or not d.is_dir()
            or d.name in EXCLUDED_SYSTEMS
            or d.name.startswith(".")
            or not bulk_game_framer.is_safe_name(d.name)
        ):
            continue
        box = d / "box"
        sys_unframed = 0
        framed_keys: set[str] = set()
        if box.is_dir() and not box.is_symlink():
            for p in box.glob("*.png"):
                if p.name.startswith(".") or p.is_symlink() or not p.is_file():
                    continue
                bk_p = broot / "game-box" / d.name / p.name
                cls = nrv_state.classify_png_card(p, backup_path=bk_p)
                if cls == "v3":
                    continue
                if cls == "legacy_migratable":
                    legacy_migratable += 1
                    framed_keys.add(f"{d.name}/box/{p.name}")
                    continue
                if cls == "legacy_unbacked":
                    legacy_unbacked += 1
                    continue
                if cls == "raw":
                    unframed += 1
                    sys_unframed += 1
        if sys_unframed > 0:
            per_sys[d.name] = sys_unframed
        # Right-half crop candidates: legacy canvases with transparent corners whose art
        # Scrappy/Artie may have rendered into the right pane only (croppable into v3).
        for sub in ("box",) + SIBLING_BOX_DIRS:
            bd = d / sub
            if bd.is_symlink() or not bd.is_dir():
                continue
            for p in bd.glob("*.png"):
                if bulk_game_framer._is_right_half_candidate(p) is None:
                    continue
                key = f"{d.name}/{sub}/{p.name}"
                if key in framed_keys:
                    continue
                try:
                    st = p.stat()
                except OSError:
                    continue
                rec = rh_checked.get(key)
                if (
                    isinstance(rec, list)
                    and len(rec) == 2
                    and rec[0] == st.st_size
                    and rec[1] == st.st_mtime_ns
                ):
                    continue
                rh_candidates += 1

    result = {
        "unframed_covers": unframed,
        "legacy_framed_covers": legacy_migratable,
        "legacy_unbacked_covers": legacy_unbacked,
        "legacy_right_half_candidates": rh_candidates,
        "legacy_folder_cards": legacy_folders,
        "legacy_collection_cards": legacy_colls,
        "systems_with_unframed": per_sys,
        "folder_cards_count": folder_cards,
    }
    if use_cache and sig is not None and broot.is_dir() and not broot.is_symlink():
        try:
            nrv_state.update_state_fields(broot, scan_cache={"root": str(root), "sig": sig, "counts": result})
        except OSError:
            pass
    return result


def needs_v13_upgrade(
    cfg_file: Path | None = None,
    counts: dict[str, Any] | None = None,
    legacy_fs: bool | None = None,
) -> bool:
    """Return True for v1.2.1 installs (config.env exists without PRESET) or legacy v1/v2 layouts."""
    cf = cfg_file or CFG_FILE
    if not cf.is_file() or cf.is_symlink():
        return False
    cfg = parse_env(cf)
    if "PRESET" not in cfg:
        return True
    if legacy_fs is None:
        _st, cur_box = _read_boxart_state()
        legacy_fs = boxart_geometry.is_legacy_fullscreen_state(cur_box)
    if legacy_fs:
        return True
    if counts:
        if (
            int(counts.get("legacy_folder_cards", 0)) > 0
            or int(counts.get("legacy_collection_cards", 0)) > 0
            or int(counts.get("legacy_right_half_candidates", 0)) > 0
        ):
            return True
    return False


def _is_pre_2606(version_file: Path | None = None) -> bool:
    """True when the device muOS release code predates 2606 (e.g. 2601.x Jacaranda)."""
    code = nrv_state.read_muos_version_code(version_file or MUOS_VERSION_FILE)
    return code is not None and code < 2606


def should_reload_frontend(version_file: Path | None = None) -> bool:
    """Return True on muOS builds older than 2612 (e.g. 2606.0 Andromeda) lacking PR #411."""
    vf = version_file or MUOS_VERSION_FILE
    try:
        if vf.is_symlink() or not vf.is_file():
            return False
        raw = vf.read_text(encoding="utf-8", errors="ignore").strip()
    except OSError:
        return False
    if raw.startswith("2606"):
        return True
    m = _VER_RE.search(raw)
    if not m:
        return False
    try:
        return int(m.group(1)) < 2612
    except ValueError:
        return False


def mark_frontend_reload(
    version_file: Path | None = None,
    safe_quit_file: Path | None = None,
) -> bool:
    """Write `0` to `/run/muos/safe_quit` on muOS < 2612 so exiting Task Toolkit refreshes caches."""
    if not should_reload_frontend(version_file):
        return False
    sq = safe_quit_file or SAFE_QUIT_FILE
    try:
        if not nrv_state.is_safe_target(sq):
            return False
        nrv_state.atomic_write_text(sq, "0")
        return True
    except OSError:
        return False


def _read_boxart_state(visual_dir: Path | None = None) -> tuple[dict[str, str], dict[str, int | None]]:
    vd = visual_dir or VISUAL_DIR
    states = {k: boxart_geometry.read_value_state(vd, k) for k in boxart_geometry.KEYS}
    return (
        {k: st for k, (st, _v) in states.items()},
        {k: (v if st == "ok" else None) for k, (st, v) in states.items()},
    )


def build_plan(
    preset: str | None = None,
    force: bool = False,
) -> dict[str, Any]:
    active_theme, is_neoretro = detect_active_theme()
    dark_name, light_name, has_both = find_theme_dirs(active_theme=active_theme)
    existing = parse_env(CFG_DEFAULT_FILE)
    existing.update(parse_env(CFG_FILE))

    eff_preset = preset or existing.get("PRESET") or "screenshots"
    if eff_preset not in VALID_PRESETS:
        eff_preset = "screenshots"

    cfg_updates = detect_preset_config(eff_preset, has_both, existing)
    merged_cfg = dict(existing)
    merged_cfg.update({k: str(v) for k, v in cfg_updates.items()})
    merged_cfg.setdefault("THEME_DARK", dark_name)
    merged_cfg.setdefault("THEME_LIGHT", light_name)

    pad_div = boxart_geometry.read_pad_div(ADV_DIR)
    _states, cur_box = _read_boxart_state()
    legacy_fs = boxart_geometry.is_legacy_fullscreen_state(cur_box)
    # Cross-theme guard (M11): even Gentle writes shared MUOS/info/catalogue/Folder/box
    # and ROM .nogrid markers, so require NeoRetro active unless --force is passed.
    blocked = (not is_neoretro) and (not force)
    planned_box = (
        {}
        if (eff_preset == "gentle" or blocked)
        else boxart_geometry.plan_changes(cur_box, pad_div=pad_div, legacy_2601=_is_pre_2606())
    )
    counts = scan_catalogue_counts()

    return {
        "ok": True,
        "preset": eff_preset,
        "active_theme": active_theme,
        "is_neoretro_active": is_neoretro,
        "blocked_reason": "non_neoretro_theme" if blocked else None,
        "config": merged_cfg,
        "boxart_current": cur_box,
        "boxart_planned": planned_box,
        "pad_div": pad_div,
        "target_padding": boxart_geometry.padding_for_div(pad_div),
        "legacy_fullscreen_boxart": legacy_fs,
        "needs_v13_upgrade": needs_v13_upgrade(CFG_FILE, counts=counts, legacy_fs=legacy_fs),
        "has_both_themes": has_both,
        "will_reload_frontend": should_reload_frontend(),
        **counts,
    }


def _stop_coll_daemon() -> None:
    proc_root = Path("/proc")
    if proc_root.is_dir():
        target = str(COMP_DIR / "neoretro_coll_daemon.py")
        for pdir in proc_root.iterdir():
            if not pdir.name.isdigit() or pdir.name in ("0", "1"):
                continue
            try:
                cmdline = (pdir / "cmdline").read_bytes().replace(b"\x00", b" ").decode("utf-8", errors="ignore")
                if target in cmdline:
                    os.kill(int(pdir.name), 15)
            except OSError:
                continue
    legacy_pid = Path("/tmp/neoretro-coll-watch.pid")  # nosec B108 - unlink-only cleanup of legacy v1.2 PID file
    for pid_p in (RUN_DIR / "coll-watch.pid", legacy_pid):
        try:
            pid_p.unlink(missing_ok=True)
        except OSError:
            pass


def _write_muos_var(section_rel: str, val: str, target: Path) -> None:
    """Prefer muOS `SET_VAR` helper when available, falling back to safe atomic write."""
    if shutil.which("SET_VAR"):
        try:
            res = subprocess.run(
                ["SET_VAR", "config", section_rel, val],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if res.returncode == 0:
                return
        except (OSError, subprocess.SubprocessError):
            pass
    nrv_state.atomic_write_text(target, val)


def _sync_user_init(enable: bool) -> str | None:
    bk_ui = BK_DIR / "user_init.orig"
    if enable:
        if USER_INIT_FILE.is_file() and not USER_INIT_FILE.is_symlink():
            if not bk_ui.exists() and not bk_ui.is_symlink():
                BK_DIR.mkdir(parents=True, exist_ok=True)
                shutil.copy2(USER_INIT_FILE, bk_ui)
            try:
                _write_muos_var("settings/advanced/user_init", "1", USER_INIT_FILE)
            except OSError as exc:
                return f"user_init enable failed: {exc}"
    else:
        if bk_ui.is_file() and not bk_ui.is_symlink() and not USER_INIT_FILE.is_symlink():
            try:
                orig = bk_ui.read_text(encoding="utf-8", errors="ignore").strip()
                observer = INIT_DIR / "muos-observer-push.sh"
                if orig == "0" and not observer.is_symlink() and observer.is_file() and observer.stat().st_size:
                    return None
                if orig in ("0", "1"):
                    _write_muos_var("settings/advanced/user_init", orig, USER_INIT_FILE)
            except OSError as exc:
                return f"user_init restore failed: {exc}"
    return None


def _apply_visual_polish() -> list[str]:
    if _is_pre_2606():
        # muOS 2601.x Jacaranda has no boxarttransition/savescreenshot visual keys.
        return []

    warnings: list[str] = []
    BK_DIR.mkdir(parents=True, exist_ok=True)
    for key, val in (("boxarttransition", "13"), ("savescreenshot", "0")):
        dst = VISUAL_DIR / key
        bk_orig = BK_DIR / f"{key}.orig"
        bk_abs = BK_DIR / f"{key}.absent"
        if dst.is_symlink() or bk_orig.is_symlink() or bk_abs.is_symlink():
            warnings.append(f"Skipped symlinked visual key: {key}")
            continue
        try:
            if dst.is_file() and not bk_orig.exists() and not bk_abs.exists():
                shutil.copy2(dst, bk_orig)
            elif not dst.exists() and not bk_orig.exists() and not bk_abs.exists():
                nrv_state.atomic_write_text(bk_abs, "absent\n")
            if dst.parent.is_dir():
                _write_muos_var(f"visual/{key}", val, dst)
        except OSError as exc:
            warnings.append(f"Visual key {key} update failed: {exc}")
    return warnings


def _stage_scraper_templates(res: str) -> list[str]:
    warnings: list[str] = []
    for base in APP_BASES:
        scr_dst = base / "Scrappy/templates"
        scr_src = COMP_DIR / "scrappy" / res
        if scr_dst.is_dir() and not scr_dst.is_symlink() and scr_src.is_dir():
            for xml in scr_src.glob("*.xml"):
                if xml.is_file() and not xml.is_symlink():
                    try:
                        shutil.copy2(xml, scr_dst / xml.name)
                    except OSError as exc:
                        warnings.append(f"Scrappy template copy failed ({xml.name}): {exc}")
        art_base = base / "Artie"
        art_src = COMP_DIR / "artie" / res
        if art_base.is_dir() and not art_base.is_symlink() and art_src.is_dir():
            art_dst = art_base / "masks/neoretro"
            try:
                art_dst.mkdir(parents=True, exist_ok=True)
                for png in art_src.glob("*.png"):
                    if png.is_file() and not png.is_symlink():
                        shutil.copy2(png, art_dst / png.name)
            except OSError as exc:
                warnings.append(f"Artie mask copy failed: {exc}")
    return warnings


def _persist_last_warnings(warnings: list[str]) -> None:
    if BK_DIR.is_symlink():
        return
    try:
        BK_DIR.mkdir(parents=True, exist_ok=True)
        nrv_state.update_state_fields(BK_DIR, last_warnings=[str(w)[:180] for w in warnings[:10]])
    except OSError:
        pass


def _run_step(
    cmd: list[str],
    label: str,
    runner: Callable[..., Any],
    warnings: list[str],
    actions: list[str],
) -> int:
    try:
        if runner is subprocess.run:
            last_line = ""
            with subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            ) as proc:
                assert proc.stdout is not None
                for raw_line in proc.stdout:
                    line = raw_line.rstrip("\r\n")
                    if line:
                        last_line = line
                        # Stream progress to stderr so stdout stays pure JSON for Task Toolkit
                        print(line, file=sys.stderr, flush=True)
                rc = int(proc.wait())
            if rc == 0:
                actions.append(label)
            else:
                msg = f"{label} returned {rc}"
                if last_line:
                    msg = f"{msg}: {last_line[:140]}"
                warnings.append(msg)
            return rc

        res = runner(cmd, capture_output=True, text=True)
        rc = int(getattr(res, "returncode", 0))
        if rc == 0:
            actions.append(label)
        else:
            stderr = (getattr(res, "stderr", "") or getattr(res, "stdout", "") or "").strip()
            msg = f"{label} returned {rc}"
            if stderr:
                msg = f"{msg}: {stderr.splitlines()[-1][:140]}"
            warnings.append(msg)
        return rc
    except (OSError, subprocess.SubprocessError) as exc:
        warnings.append(f"{label} failed: {exc}")
        return 1


def _apply_explore_folder_options() -> list[str]:
    """Set Supernova's folder defaults once. Later edits belong to the user."""
    if nrv_state.read_muos_version_code(MUOS_VERSION_FILE) != 2612 or VISUAL_DIR.is_symlink():
        return []
    warnings: list[str] = []
    with nrv_state.companion_lock(BK_DIR / nrv_state.LOCK_NAME) as locked:
        if not locked:
            return ["Could not lock the Explore settings backup"]
        for key, value in nrv_state.EXPLORE_FOLDER_OPTIONS.items():
            entry = nrv_state.get_visual_override(BK_DIR, key)
            if entry is not None and not entry.get("pending"):
                continue
            if any(os.path.lexists(BK_DIR / f"{key}.{suffix}") for suffix in ("orig", "absent")):
                continue
            status, current = boxart_geometry.read_value_state(VISUAL_DIR, key)
            if status != "ok" or current not in (0, 1):
                continue
            try:
                if current != value:
                    # Save the original first. Only interrupted setup may retry a write.
                    if entry is None:
                        nrv_state.record_visual_override(BK_DIR, key, current, value, pending=True)
                    nrv_state.write_folder_option(VISUAL_DIR, key, value)
                nrv_state.record_visual_override(BK_DIR, key, current, value)
            except OSError as exc:
                warnings.append(f"Could not set {key}: {exc}")
    return warnings


def apply_plan(
    preset: str | None = None,
    overrides: dict[str, str | int] | None = None,
    force: bool = False,
    ra_driver: str = "keep",
    only: str | None = None,
    runner: Callable[..., Any] = subprocess.run,
) -> dict[str, Any]:
    plan = build_plan(preset=preset, force=force)
    eff_preset = plan["preset"]
    if plan["blocked_reason"] == "non_neoretro_theme":
        return {
            "ok": False,
            "error": "non_neoretro_theme",
            "preset": eff_preset,
            "active_theme": plan["active_theme"],
            "warnings": [f"Active theme '{plan['active_theme'] or 'unknown'}' is not NeoRetro."],
            "actions": [],
            "explore_mode": plan["config"].get("EXPLORE_MODE", "hybrid"),
            "ra_summary": "skipped",
            "frontend_reload_needed": False,
            "unframed_covers": plan["unframed_covers"],
        }

    dark_name, light_name, _has_both = find_theme_dirs(active_theme=plan["active_theme"])
    existing = parse_env(CFG_DEFAULT_FILE)
    existing.update(parse_env(CFG_FILE))

    if only and preset is None:
        # Narrow submenu edit: keep current PRESET and all unrelated ENABLE_* flags intact.
        updates: dict[str, str | int] = {"THEME_DARK": dark_name, "THEME_LIGHT": light_name}
        if "PRESET" not in existing:
            updates["PRESET"] = "custom"
    else:
        updates = dict(detect_preset_config(eff_preset, plan["has_both_themes"], plan["config"]))
        updates["THEME_DARK"] = dark_name
        updates["THEME_LIGHT"] = light_name

    if overrides:
        for k, v in overrides.items():
            updates[k] = v

    layout_warning = nrv_state.explore_layout_warning(STORAGE, MUOS_VERSION_FILE)
    if layout_warning and (only == "explore" or (overrides and "EXPLORE_MODE" in overrides)):
        return {
            "ok": False, "error": "explore_layout_override", "preset": eff_preset,
            "warnings": [layout_warning], "actions": [], "frontend_reload_needed": False,
            "explore_mode": existing.get("EXPLORE_MODE", "list"), "ra_summary": "skipped",
            "unframed_covers": plan["unframed_covers"],
        }
    if layout_warning:
        updates.pop("EXPLORE_MODE", None)

    if "EXPLORE_MODE" in updates and str(updates["EXPLORE_MODE"]) not in VALID_EXPLORE_MODES:
        updates["EXPLORE_MODE"] = "hybrid"
    if "DAYNIGHT_MODE" in updates and str(updates["DAYNIGHT_MODE"]) not in VALID_DAYNIGHT_MODES:
        updates["DAYNIGHT_MODE"] = "off"

    merge_write_env(CFG_FILE, updates, default_path=CFG_DEFAULT_FILE)

    cfg = parse_env(CFG_FILE)
    eff_preset = cfg.get("PRESET", eff_preset)
    explore_mode = cfg.get("EXPLORE_MODE", "hybrid")
    if explore_mode not in VALID_EXPLORE_MODES:
        explore_mode = "hybrid"
    warnings: list[str] = []
    actions: list[str] = []
    ra_summary = "off"
    py = sys.executable or "python3"
    res_str = detect_res()

    def _apply_explore() -> None:
        if layout_warning:
            warnings.insert(0, layout_warning)
        elif (COMP_DIR / "carousel_grid_builder.py").is_file():
            _run_step([py, "-u", str(COMP_DIR / "carousel_grid_builder.py"), "--mode", explore_mode],
                      "explore", runner, warnings, actions)

    def _run_ra() -> str:
        do_ra_local = cfg.get("ENABLE_RA_THEME", "0") == "1"
        ra_script = COMP_DIR / "retroarch_theme_sync.py"
        if do_ra_local and ra_script.is_file():
            ra_rc = _run_step(
                [py, str(ra_script), "--apply", "--mode", "auto", "--accent", "auto", "--driver", ra_driver],
                "retroarch_sync",
                runner,
                warnings,
                actions,
            )
            if ra_rc == 0:
                return "synced"
            if ra_rc == 2:
                return "postponed_running"
            return "failed"
        if not do_ra_local and (BK_DIR / "retroarch_orig.json").is_file() and ra_script.is_file():
            ra_rc = _run_step([py, str(ra_script), "--restore"], "retroarch_restore", runner, warnings, actions)
            return "restored" if ra_rc == 0 else "restore_failed"
        return "off"

    if only == "explore":
        _apply_explore()
    elif only == "daynight":
        do_dn = cfg.get("ENABLE_DAYNIGHT", "0") == "1"
        do_coll = cfg.get("ENABLE_COLL_DAEMON", "0") == "1"
        ui_warn = _sync_user_init(do_dn or do_coll)
        if ui_warn:
            warnings.append(ui_warn)
        dn_mode = cfg.get("DAYNIGHT_MODE", "auto" if do_dn else "off")
        dn_script = INIT_DIR / "neoretro-daynight.sh"
        if dn_script.is_file() and dn_mode != "off":
            cmd = ["sh", str(dn_script)]
            if dn_mode == "manual":
                act_mode = nrv_state.neoretro_theme_mode(plan["active_theme"]) or "dark"
                cmd.append(act_mode)
            _run_step(cmd, "daynight", runner, warnings, actions)
        else:
            actions.append("daynight_config")
    elif only == "ra":
        ra_summary = _run_ra()
    elif eff_preset == "gentle":
        _stop_coll_daemon()
        ui_warn = _sync_user_init(False)
        if ui_warn:
            warnings.append(ui_warn)
        actions.append("gentle_mode")
        folders_ok = False
        if (COMP_DIR / "smart_folder_matcher.py").is_file():
            folders_ok = _run_step([py, "-u", str(COMP_DIR / "smart_folder_matcher.py")], "folders", runner, warnings, actions) == 0
        if folders_ok or nrv_state.folder_box_has_art(CAT_ROOT):
            nrv_state.retire_theme_folder_aliases(THEME_ROOT, BK_DIR)
        _apply_explore()
        if (COMP_DIR / "device_personalizer.py").is_file():
            _run_step([py, "-u", str(COMP_DIR / "device_personalizer.py"), "--apply"], "personalize", runner, warnings, actions)
    else:
        do_coll = cfg.get("ENABLE_COLL_DAEMON", "0") == "1"
        do_dn = cfg.get("ENABLE_DAYNIGHT", "0") == "1"
        do_folders = cfg.get("ENABLE_FOLDERS", "1") == "1"
        do_pers = cfg.get("ENABLE_PERSONALIZE", "1") == "1"
        do_vis = cfg.get("ENABLE_VISUAL", "0") == "1"
        do_scrappy = cfg.get("ENABLE_SCRAPPY", "0") == "1"
        legacy_folders = int(plan.get("legacy_folder_cards", 0)) > 0
        legacy_colls = int(plan.get("legacy_collection_cards", 0)) > 0
        migrating_fs = bool(plan.get("legacy_fullscreen_boxart"))

        ui_warn = _sync_user_init(do_coll or do_dn)
        if ui_warn:
            warnings.append(ui_warn)
        if not do_coll:
            _stop_coll_daemon()

        folders_ok = False
        if (do_folders or legacy_folders or migrating_fs) and (COMP_DIR / "smart_folder_matcher.py").is_file():
            folders_ok = _run_step([py, "-u", str(COMP_DIR / "smart_folder_matcher.py")], "folders", runner, warnings, actions) == 0
        if folders_ok or nrv_state.folder_box_has_art(CAT_ROOT):
            nrv_state.retire_theme_folder_aliases(THEME_ROOT, BK_DIR)

        bg_res = boxart_geometry.apply_detailed(VISUAL_DIR, BK_DIR, adv_dir=ADV_DIR, version_file=MUOS_VERSION_FILE)
        if bg_res.get("ok"):
            if bg_res.get("applied"):
                actions.append("boxart_geometry")
        else:
            warnings.append(f"boxart_geometry: {bg_res.get('status') or bg_res.get('skipped')}")

        if (
            plan["legacy_framed_covers"] > 0 or plan["legacy_right_half_candidates"] > 0
        ) and (COMP_DIR / "bulk_game_framer.py").is_file():
            _run_step([py, "-u", str(COMP_DIR / "bulk_game_framer.py"), "--migrate-legacy"], "migrate_legacy_cards", runner, warnings, actions)

        _apply_explore()

        if (do_pers or legacy_folders or migrating_fs) and (COMP_DIR / "device_personalizer.py").is_file():
            _run_step([py, "-u", str(COMP_DIR / "device_personalizer.py"), "--apply"], "personalize", runner, warnings, actions)
            if shutil.which("UPDATE_BOOTLOGO"):
                _run_step(["UPDATE_BOOTLOGO"], "bootlogo", runner, warnings, actions)

        if do_vis:
            warnings.extend(_apply_visual_polish())
            actions.append("visual_polish")
            if preset == "screenshots" and eff_preset == "screenshots" and only is None:
                warnings.extend(_apply_explore_folder_options())

        if do_scrappy:
            warnings.extend(_stage_scraper_templates(res_str))
            actions.append("scraper_templates")

        if do_dn and (INIT_DIR / "neoretro-daynight.sh").is_file():
            _run_step(["sh", str(INIT_DIR / "neoretro-daynight.sh")], "daynight", runner, warnings, actions)

        ra_summary = _run_ra()

        if (do_coll or legacy_colls) and (COMP_DIR / "neoretro_coll_daemon.py").is_file():
            _run_step([py, "-u", str(COMP_DIR / "neoretro_coll_daemon.py"), "--force"], "collections", runner, warnings, actions)
            if do_coll and (INIT_DIR / "neoretro-coll-watch.sh").is_file():
                _run_step(["sh", str(INIT_DIR / "neoretro-coll-watch.sh")], "coll_watch", runner, warnings, actions)

    _invalidate_scan_cache(BK_DIR)
    _persist_last_warnings(warnings)
    reload_needed = should_reload_frontend()
    return {
        "ok": True,
        "preset": eff_preset,
        "only": only,
        "warnings": warnings,
        "actions": actions,
        "explore_mode": explore_mode,
        "ra_summary": ra_summary,
        "frontend_reload_needed": reload_needed,
        "unframed_covers": plan["unframed_covers"],
    }


def check_health() -> dict[str, Any]:
    active_theme, is_neoretro = detect_active_theme()
    cfg = parse_env(CFG_FILE)
    preset = cfg.get("PRESET", "custom")
    pad_div = boxart_geometry.read_pad_div(ADV_DIR)
    _states, cur_box = _read_boxart_state()
    counts = scan_catalogue_counts()
    issues: list[dict[str, Any]] = []
    legacy_fs = boxart_geometry.is_legacy_fullscreen_state(cur_box)

    if not is_neoretro:
        issues.append({
            "code": "non_neoretro_theme",
            "message": f"Active theme is '{active_theme or 'unknown'}' (not NeoRetro).",
            "fixable": False,
        })

    if preset == "gentle":
        if not _is_pre_2606() and (
            legacy_fs or cur_box.get("boxartscale") not in (None, 0, boxart_geometry.SCALE_RIGHT_PANE)
        ):
            issues.append({
                "code": "gentle_boxart_scale_warning",
                "message": "Global box art scale/mode differs from NeoRetro v3 (0 or 47%).",
                "fixable": False,
                "optional_global_fix": True,
            })
    elif legacy_fs:
        issues.append({
            "code": "legacy_fullscreen_boxart",
            "message": "Legacy fullscreen box art settings detected (can stretch raw game covers).",
            "fixable": True,
        })
    elif not boxart_geometry.box_art_off(cur_box.get("boxart")):
        drift = boxart_geometry.plan_changes(cur_box, pad_div=pad_div, legacy_2601=_is_pre_2606())
        if drift:
            issues.append({
                "code": "boxart_geometry_drift",
                "message": f"Box art settings differ from NeoRetro right-pane target: {drift}",
                "fixable": True,
            })

    rh_candidates = int(counts.get("legacy_right_half_candidates", 0))
    if counts["legacy_framed_covers"] > 0:
        issues.append({
            "code": "legacy_v1_v2_covers",
            "message": f"{counts['legacy_framed_covers']} legacy fullscreen framed cover(s) can be upgraded to v3.",
            "fixable": True,
        })
    if rh_candidates > 0:
        issues.append({
            "code": "legacy_right_half_candidates",
            "message": (
                f"{rh_candidates} legacy-canvas cover(s) may hold right-half art; "
                "--migrate-legacy crops them losslessly into v3 right-pane cards."
            ),
            "fixable": True,
        })
    # Unbacked covers stay informational ONLY once the right-half crop pass has checked
    # them; while unchecked candidates remain they may still be croppable (fixable).
    if counts["legacy_unbacked_covers"] > 0 and rh_candidates == 0:
        issues.append({
            "code": "legacy_unbacked_covers",
            "message": f"{counts['legacy_unbacked_covers']} legacy cover(s) have no raw backup and cannot be auto-upgraded.",
            "fixable": False,
        })
    if counts["legacy_folder_cards"] > 0:
        issues.append({
            "code": "legacy_folder_cards",
            "message": f"{counts['legacy_folder_cards']} legacy fullscreen Folder card(s) can be upgraded to v3.",
            "fixable": True,
        })
    if counts["legacy_collection_cards"] > 0:
        issues.append({
            "code": "legacy_collection_cards",
            "message": f"{counts['legacy_collection_cards']} legacy fullscreen Collection card(s) can be upgraded to v3.",
            "fixable": True,
        })

    last_warnings: list[str] = []
    try:
        raw_lw = nrv_state.load_state(BK_DIR).get("last_warnings")
        if isinstance(raw_lw, list):
            last_warnings = [str(x) for x in raw_lw[:10]]
    except OSError:
        pass

    ra_backup = (BK_DIR / "retroarch_orig.json").is_file()
    return {
        "ok": len([i for i in issues if i["fixable"]]) == 0,
        "active_theme": active_theme,
        "is_neoretro_active": is_neoretro,
        "preset": preset,
        "explore_mode": cfg.get("EXPLORE_MODE", "list"),
        "boxart_current": cur_box,
        "pad_div": pad_div,
        "target_padding": boxart_geometry.padding_for_div(pad_div),
        "needs_v13_upgrade": needs_v13_upgrade(CFG_FILE, counts=counts, legacy_fs=legacy_fs),
        "retroarch_themed": ra_backup,
        "last_warnings": last_warnings,
        "issues": issues,
        **counts,
    }


def repair_health(
    force: bool = False,
    fix_boxart: bool = False,
    runner: Callable[..., Any] = subprocess.run,
) -> dict[str, Any]:
    health = check_health()
    if not health["is_neoretro_active"] and not force:
        return {
            "ok": False,
            "error": "non_neoretro_theme",
            "actions": [],
            "warnings": ["Active theme is not NeoRetro; repair aborted."],
        }
    warnings: list[str] = []
    actions: list[str] = []
    py = sys.executable or "python3"

    if health["preset"] != "gentle" or fix_boxart:
        bg = boxart_geometry.apply_detailed(VISUAL_DIR, BK_DIR, adv_dir=ADV_DIR, version_file=MUOS_VERSION_FILE)
        if bg.get("ok"):
            if bg.get("applied"):
                actions.append("boxart_geometry")
        else:
            warnings.append(f"boxart_geometry: {bg.get('status') or bg.get('skipped')}")

    if (
        health["legacy_framed_covers"] > 0 or health["legacy_right_half_candidates"] > 0
    ) and (COMP_DIR / "bulk_game_framer.py").is_file():
        _run_step([py, "-u", str(COMP_DIR / "bulk_game_framer.py"), "--migrate-legacy"], "migrate_legacy_cards", runner, warnings, actions)

    if health["legacy_folder_cards"] > 0:
        if (COMP_DIR / "smart_folder_matcher.py").is_file():
            _run_step([py, "-u", str(COMP_DIR / "smart_folder_matcher.py")], "folders_upgrade", runner, warnings, actions)
        if (COMP_DIR / "device_personalizer.py").is_file():
            _run_step([py, "-u", str(COMP_DIR / "device_personalizer.py"), "--apply"], "personalize_upgrade", runner, warnings, actions)

    if nrv_state.folder_box_has_art(CAT_ROOT):
        nrv_state.retire_theme_folder_aliases(THEME_ROOT, BK_DIR)

    if health["legacy_collection_cards"] > 0 and (COMP_DIR / "neoretro_coll_daemon.py").is_file():
        _run_step([py, "-u", str(COMP_DIR / "neoretro_coll_daemon.py"), "--force"], "collections_upgrade", runner, warnings, actions)

    layout_warning = nrv_state.explore_layout_warning(STORAGE, MUOS_VERSION_FILE)
    if layout_warning:
        warnings.insert(0, layout_warning)
    elif (COMP_DIR / "carousel_grid_builder.py").is_file():
        _run_step([py, "-u", str(COMP_DIR / "carousel_grid_builder.py"), "--repair"], "explore_repair", runner, warnings, actions)

    _invalidate_scan_cache(BK_DIR)
    _persist_last_warnings(warnings)
    return {
        "ok": len(warnings) == 0,
        "actions": actions,
        "warnings": warnings,
        "frontend_reload_needed": should_reload_frontend(),
    }


def main(argv: list[str] | None = None) -> int:
    nrv_state.cleanup_legacy_tasks()
    ap = argparse.ArgumentParser(description="NeoRetro Companion Declarative Reconcile Engine")
    act = ap.add_mutually_exclusive_group(required=True)
    act.add_argument("--plan", action="store_true", help="Inspect active state and print reconcile plan")
    act.add_argument("--apply", action="store_true", help="Apply desired preset/config declaratively")
    act.add_argument("--check", action="store_true", help="Run health & legacy drift check")
    act.add_argument("--repair", action="store_true", help="Repair box art geometry, legacy cards & Explore")
    act.add_argument("--mark-reload", action="store_true", help="Request muOS < 2612 safe_quit cache refresh")
    ap.add_argument("--preset", choices=VALID_PRESETS, default=None)
    ap.add_argument("--only", choices=VALID_ONLY_SCOPES, default=None, help="Reconcile only a single subsystem")
    ap.add_argument("--fix-boxart", action="store_true", help="Allow --repair to fix global boxart scale in Gentle mode")
    ap.add_argument("--explore-mode", choices=VALID_EXPLORE_MODES, default=None)
    ap.add_argument("--ra-driver", choices=("keep", "ozone", "xmb", "rgui"), default="keep")
    ap.add_argument("--set", dest="set_pairs", action="append", default=[], help="Override KEY=VAL in config.env")
    ap.add_argument("--force", action="store_true", help="Allow global changes even if active theme is not NeoRetro")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args(argv)

    overrides: dict[str, str | int] = {}
    if args.explore_mode:
        overrides["EXPLORE_MODE"] = args.explore_mode
    for item in args.set_pairs:
        if "=" not in item:
            print(f"Invalid --set argument (expected KEY=VAL): {item!r}", file=sys.stderr)
            return 2
        k, v = item.split("=", 1)
        k = k.strip()
        v = v.strip()
        try:
            _validate_env_pair(k, v)
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        overrides[k] = int(v) if (v.isdigit() and k not in STRING_KEYS) else v

    if args.mark_reload:
        did = mark_frontend_reload()
        if args.json:
            print(json.dumps({"reloaded": did}))
        else:
            print("reload_requested" if did else "no_reload_needed")
        return 0

    if args.plan:
        res = build_plan(preset=args.preset, force=args.force)
        print(json.dumps(res, indent=2, sort_keys=True) if args.json else json.dumps(res, sort_keys=True))
        return 0

    if args.apply:
        try:
            res = apply_plan(
                preset=args.preset,
                overrides=overrides or None,
                force=args.force,
                ra_driver=args.ra_driver,
                only=args.only,
            )
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 2
        print(json.dumps(res, indent=2, sort_keys=True) if args.json else json.dumps(res, sort_keys=True))
        return 0 if res.get("ok") else 1

    if args.check:
        res = check_health()
        print(json.dumps(res, indent=2, sort_keys=True) if args.json else json.dumps(res, sort_keys=True))
        return 0

    if args.repair:
        res = repair_health(force=args.force, fix_boxart=args.fix_boxart)
        print(json.dumps(res, indent=2, sort_keys=True) if args.json else json.dumps(res, sort_keys=True))
        return 0 if res.get("ok") else 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
