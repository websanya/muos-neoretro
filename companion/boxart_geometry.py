#!/usr/bin/env python3
"""Line up muOS box art settings with NeoRetro v1.3.0 right-pane cards (On-Device, Pure Stdlib).

NeoRetro v1.3.0 Folder, Collection, none_box, and framed game cards are self-framed PNGs sized
to the right pane (`card_w = (w * 47) // 100`, `card_h = content_h - 2 * stock_pad`).

Using `boxart = 0` (`Behind`, clipped inside the content area below the header and above the
footer), `boxartalign = 8` (`Middle Right`), `boxartscale = 47`, and `boxartpadding = 12`:
  - NeoRetro v3 right-pane cards render 1:1 unscaled on the right side.
  - Raw unframed covers of any size (160x144 to 640x480 / 600x900) stay cleanly inside the
    right pane and NEVER stretch fullscreen behind the ROM list.
  - Box art that is off (>= 4) stays off.

  boxart_geometry.py --check    print current states/values, legacy fullscreen flag & planned changes
  boxart_geometry.py --apply    back up and change only the values needed for right-pane layout
  boxart_geometry.py --restore  3-way restore backed-up values (preserves later user edits)
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import nrv_state  # noqa: E402

VISUAL_DIR = Path("/opt/muos/config/visual")
ADV_DIR = Path("/opt/muos/config/settings/advanced")
BK_DIR = nrv_state.BK_DIR
MUOS_VERSION_FILE = nrv_state.MUOS_VERSION_DEFAULT

# Stored values follow the muOS 2606.0 Content > Box Art option order (module/muxcustom.c).
MODE_BEHIND = 0
MODE_FULLSCREEN_BEHIND = 2
MODE_FULLSCREEN_FRONT = 3
MODE_DISABLED = 4
ALIGN_MIDDLE_RIGHT = 8
ALIGN_MIDDLE_CENTRE = 9
PADDING_RIGHT_PANE = 12
SCALE_RIGHT_PANE = 47
PAD_DIV_KEY = "boxartpaddiv"
PAD_DIV_MAP: tuple[int, ...] = (50, 100, 200, 400, 600, 800)
DEFAULT_PAD_DIV = 400
# Kept for backwards compatibility with legacy helpers/tests inspecting fullscreen constants
PADDING_OFF = 0
SCALE_FIT = 100

KEYS: tuple[str, ...] = ("boxart", "boxartalign", "boxartscale", "boxartpadding")
ALL_VISUAL_KEYS = nrv_state.ALL_VISUAL_KEYS
UNKNOWN_STATES = ("symlink", "unreadable", "invalid")


def read_value_state(visual_dir: Path, key: str) -> tuple[str, int | None]:
    """Read a muOS visual integer setting, distinguishing missing vs symlink/unreadable/invalid."""
    path = visual_dir / key
    try:
        if path.is_symlink():
            return ("symlink", None)
        if not path.exists():
            return ("missing", None)
        if not path.is_file():
            return ("unreadable", None)
        raw = path.read_text(encoding="utf-8").strip()
    except UnicodeError:
        return ("invalid", None)
    except OSError:
        return ("unreadable", None)
    if not raw:
        return ("invalid", None)
    try:
        return ("ok", int(raw))
    except ValueError:
        return ("invalid", None)


def read_value(visual_dir: Path, key: str) -> int | None:
    state, val = read_value_state(visual_dir, key)
    return val if state == "ok" else None


def box_art_off(mode: int | None) -> bool:
    """Return True when muOS 2606.0 hides box art for this boxart value.

    muOS draws box art only while boxart < 4 (module/muxshare.c, module/muxplore.c). The menu
    stores Disabled as 4, and older configs or hand edits can hold larger values (the frontend
    still checks for 8 in five modules). All of them leave box art off.
    """
    return mode is not None and mode >= MODE_DISABLED


def is_legacy_fullscreen_state(current: dict[str, int | None]) -> bool:
    """Return True when muOS holds the legacy v1.2.1 fullscreen box art preset that stretches raw covers."""
    mode = current.get("boxart")
    if mode not in (MODE_FULLSCREEN_BEHIND, MODE_FULLSCREEN_FRONT):
        return False
    return current.get("boxartscale") in (None, 0, SCALE_FIT) or current.get("boxartpadding") == PADDING_OFF


def is_legacy_2601_build(version_file: Path | None = None) -> bool:
    """True when the device muOS release code predates 2606 (e.g. 2601.x Jacaranda)."""
    code = nrv_state.read_muos_version_code(version_file or MUOS_VERSION_FILE)
    return code is not None and code < 2606


def read_pad_div(adv_dir: Path = ADV_DIR) -> int:
    """Return active muOS boxart padding divisor (`{50,100,200,400,600,800}`), default 400."""
    state, idx = read_value_state(adv_dir, PAD_DIV_KEY)
    if state == "ok" and idx is not None and 0 <= idx < len(PAD_DIV_MAP):
        return PAD_DIV_MAP[idx]
    return DEFAULT_PAD_DIV


def padding_for_div(pad_div: int = DEFAULT_PAD_DIV) -> int:
    """Scale Companion's `pad=12` (at divisor 400) for any `settings/advanced/boxartpaddiv` value."""
    div = pad_div if pad_div in PAD_DIV_MAP else DEFAULT_PAD_DIV
    return max(1, min(100, (PADDING_RIGHT_PANE * div) // DEFAULT_PAD_DIV))


def plan_changes(
    current: dict[str, int | None],
    pad_div: int = DEFAULT_PAD_DIV,
    *,
    legacy_2601: bool = False,
) -> dict[str, int]:
    """Return {key: value} changes to reach safe right-pane geometry (0, 8, 47, pad_for_div).

    muOS 2601.x Jacaranda has no `boxartscale`/`boxartpadding` visual keys, so with
    `legacy_2601=True` only `boxart` and `boxartalign` are ever planned.
    """
    mode = current.get("boxart")
    if box_art_off(mode):
        return {}

    target_pad = padding_for_div(pad_div)
    changes: dict[str, int] = {}
    if mode != MODE_BEHIND:
        changes["boxart"] = MODE_BEHIND
    if current.get("boxartalign") != ALIGN_MIDDLE_RIGHT:
        changes["boxartalign"] = ALIGN_MIDDLE_RIGHT
    if legacy_2601:
        return changes
    if current.get("boxartscale") != SCALE_RIGHT_PANE:
        changes["boxartscale"] = SCALE_RIGHT_PANE
    if current.get("boxartpadding") != target_pad:
        changes["boxartpadding"] = target_pad
    return changes


def _backup_visual_key(target: Path, state: str, val: int | None, bk_dir: Path, key: str) -> bool:
    """Ensure original state (value or absence) is safely backed up once before writing target.

    Returns False if backup path is a symlink or cannot be safely written (caller MUST NOT modify target).
    """
    orig_file = bk_dir / f"{key}.orig"
    absent_file = bk_dir / f"{key}.absent"
    if orig_file.is_symlink() or absent_file.is_symlink() or bk_dir.is_symlink():
        return False
    if orig_file.exists() or absent_file.exists():
        return True
    try:
        bk_dir.mkdir(parents=True, exist_ok=True)
        if state == "ok" and target.is_file() and not target.is_symlink():
            shutil.copy2(target, orig_file)
            return True
        if state == "missing":
            nrv_state.atomic_write_text(absent_file, "absent\n")
            return True
        return False
    except OSError:
        return False


def apply_detailed(
    visual_dir: Path = VISUAL_DIR,
    bk_dir: Path = BK_DIR,
    adv_dir: Path = ADV_DIR,
    version_file: Path | None = None,
) -> dict[str, Any]:
    """Inspect visual settings, back up safely, and apply needed boxart geometry changes."""
    legacy = is_legacy_2601_build(version_file)
    if visual_dir.is_symlink() or not visual_dir.is_dir():
        return {
            "ok": False,
            "status": "missing_dir",
            "applied": {},
            "skipped": {},
            "states": {},
            "legacy_2601": legacy,
        }

    pad_div = read_pad_div(adv_dir)
    states = {key: read_value_state(visual_dir, key) for key in KEYS}
    boxart_state, boxart_val = states["boxart"]
    if boxart_state in UNKNOWN_STATES:
        return {
            "ok": False,
            "status": "unknown_boxart",
            "reason": f"visual/boxart is {boxart_state}; settings left unchanged",
            "applied": {},
            "skipped": {"boxart": boxart_state},
            "states": {k: st for k, (st, _v) in states.items()},
            "pad_div": pad_div,
            "target_padding": padding_for_div(pad_div),
            "legacy_2601": legacy,
        }

    current = {key: (val if st == "ok" else None) for key, (st, val) in states.items()}
    if box_art_off(boxart_val):
        return {
            "ok": True,
            "status": "boxart_off",
            "applied": {},
            "skipped": {},
            "states": {k: st for k, (st, _v) in states.items()},
            "pad_div": pad_div,
            "target_padding": padding_for_div(pad_div),
            "legacy_2601": legacy,
        }

    planned = plan_changes(current, pad_div=pad_div, legacy_2601=legacy)
    if not planned:
        return {
            "ok": True,
            "status": "already_fits",
            "applied": {},
            "skipped": {},
            "states": {k: st for k, (st, _v) in states.items()},
            "pad_div": pad_div,
            "target_padding": padding_for_div(pad_div),
            "legacy_2601": legacy,
        }

    if bk_dir.is_symlink():
        return {
            "ok": False,
            "status": "unsafe_backup_dir",
            "reason": f"Refusing to use symlinked backup dir: {bk_dir}",
            "applied": {},
            "skipped": {k: "unsafe_backup_dir" for k in planned},
            "states": {k: st for k, (st, _v) in states.items()},
            "pad_div": pad_div,
            "target_padding": padding_for_div(pad_div),
            "legacy_2601": legacy,
        }

    applied: dict[str, int] = {}
    skipped: dict[str, str] = {}
    with nrv_state.companion_lock(bk_dir / nrv_state.LOCK_NAME):
        # Re-read under lock to avoid TOCTOU races with concurrent Companion tasks
        pad_div = read_pad_div(adv_dir)
        states = {key: read_value_state(visual_dir, key) for key in KEYS}
        boxart_state, boxart_val = states["boxart"]
        if boxart_state in UNKNOWN_STATES:
            return {
                "ok": False,
                "status": "unknown_boxart",
                "reason": f"visual/boxart is {boxart_state}; settings left unchanged",
                "applied": {},
                "skipped": {"boxart": boxart_state},
                "states": {k: st for k, (st, _v) in states.items()},
                "pad_div": pad_div,
                "target_padding": padding_for_div(pad_div),
                "legacy_2601": legacy,
            }
        current = {key: (val if st == "ok" else None) for key, (st, val) in states.items()}
        planned = plan_changes(current, pad_div=pad_div, legacy_2601=legacy)

        for key, value in planned.items():
            st, orig_val = states[key]
            target = visual_dir / key
            if st in ("symlink", "unreadable") or target.is_symlink():
                skipped[key] = st
                continue
            if not _backup_visual_key(target, st, orig_val, bk_dir, key):
                skipped[key] = "backup_failed"
                continue
            try:
                nrv_state.atomic_write_text(target, str(value))
            except OSError as exc:
                skipped[key] = f"write_failed:{exc}"
                continue
            orig_marker: int | str = orig_val if (st == "ok" and orig_val is not None) else nrv_state.ABSENT_SENTINEL
            nrv_state.record_visual_override(bk_dir, key, orig_marker, value)
            applied[key] = value

    status = "applied" if applied else ("skipped" if skipped else "already_fits")
    return {
        "ok": len(skipped) == 0,
        "status": status,
        "applied": applied,
        "skipped": skipped,
        "states": {k: st for k, (st, _v) in states.items()},
        "pad_div": pad_div,
        "target_padding": padding_for_div(pad_div),
        "legacy_2601": legacy,
    }


def apply(visual_dir: Path = VISUAL_DIR, bk_dir: Path = BK_DIR, adv_dir: Path = ADV_DIR) -> dict[str, int]:
    """Back up and apply needed boxart geometry changes; returns `{key: applied_value}`."""
    res = apply_detailed(visual_dir, bk_dir, adv_dir=adv_dir)
    return dict(res.get("applied", {}))


def restore(
    visual_dir: Path = VISUAL_DIR,
    bk_dir: Path = BK_DIR,
    keys: tuple[str, ...] = ALL_VISUAL_KEYS,
    force: bool = False,
) -> dict[str, Any]:
    """3-way restore of Companion visual overrides.

    For each key recorded in `state.json` (`visual_overrides`):
      - If current value still equals `applied` (or missing, or `force=True`):
        restore `orig` (or delete target if `orig == "__ABSENT__"`).
      - If user edited the value after Companion applied it: preserve user's edit.
    Also falls back cleanly to legacy `<key>.orig` / `<key>.absent` files when `state.json`
    does not contain an entry for that key.
    """
    if visual_dir.is_symlink() or not visual_dir.is_dir():
        return {"ok": False, "reason": f"visual dir unavailable: {visual_dir}", "restored": {}, "removed": [], "preserved": {}, "errors": {}}
    if bk_dir.is_symlink() or not bk_dir.is_dir():
        return {"ok": True, "restored": {}, "removed": [], "preserved": {}, "errors": {}}

    restored: dict[str, int] = {}
    removed: list[str] = []
    preserved: dict[str, int | str] = {}
    errors: dict[str, str] = {}

    with nrv_state.companion_lock(bk_dir / nrv_state.LOCK_NAME):
        state = nrv_state.load_state(bk_dir)
        overrides = state.get("visual_overrides", {})

        for key in keys:
            entry = overrides.get(key) if isinstance(overrides, dict) else None
            orig_file = bk_dir / f"{key}.orig"
            absent_file = bk_dir / f"{key}.absent"
            has_legacy_orig = orig_file.is_file() and not orig_file.is_symlink()
            has_legacy_absent = absent_file.is_file() and not absent_file.is_symlink()

            if entry is None and not has_legacy_orig and not has_legacy_absent:
                continue

            target = visual_dir / key
            cur_state, cur_val = read_value_state(visual_dir, key)
            if cur_state == "symlink" or target.is_symlink():
                errors[key] = "target_symlink"
                continue

            # Determine original value and applied value (if tracked in state.json)
            orig_val: int | str | None = None
            applied_val: int | None = None
            if isinstance(entry, dict) and "orig" in entry:
                orig_val = entry["orig"]
                if "applied" in entry:
                    try:
                        applied_val = int(entry["applied"])
                    except (TypeError, ValueError):
                        applied_val = None
            elif has_legacy_orig:
                try:
                    orig_val = int(orig_file.read_text(encoding="utf-8").strip())
                except (OSError, ValueError):
                    errors[key] = "invalid_backup"
                    continue
            elif has_legacy_absent:
                orig_val = nrv_state.ABSENT_SENTINEL

            if orig_val is None:
                continue

            if key in nrv_state.EXPLORE_FOLDER_OPTIONS:
                if cur_state == "unreadable":
                    errors[key] = "unreadable"
                    continue
                if cur_state in ("missing", "invalid") or applied_val is None:
                    preserved[key] = cur_state
                    nrv_state.clear_visual_override(bk_dir, key)
                    continue

            # 3-way check: preserve user's manual edit if current != applied
            if not force and applied_val is not None and cur_state == "ok" and cur_val != applied_val:
                assert cur_val is not None
                preserved[key] = cur_val
                nrv_state.clear_visual_override(bk_dir, key)
                if has_legacy_orig:
                    orig_file.unlink(missing_ok=True)
                if has_legacy_absent:
                    absent_file.unlink(missing_ok=True)
                continue

            try:
                if orig_val == nrv_state.ABSENT_SENTINEL:
                    target.unlink(missing_ok=True)
                    removed.append(key)
                else:
                    if key in nrv_state.EXPLORE_FOLDER_OPTIONS:
                        nrv_state.write_folder_option(visual_dir, key, int(orig_val))
                    else:
                        nrv_state.atomic_write_text(target, str(int(orig_val)))
                    restored[key] = int(orig_val)
            except (OSError, ValueError) as exc:
                errors[key] = str(exc)
                continue

            nrv_state.clear_visual_override(bk_dir, key)
            if has_legacy_orig:
                orig_file.unlink(missing_ok=True)
            if has_legacy_absent:
                absent_file.unlink(missing_ok=True)

    return {
        "ok": len(errors) == 0,
        "restored": restored,
        "removed": removed,
        "preserved": preserved,
        "errors": errors,
    }


def main(argv: list[str] | None = None) -> int:
    nrv_state.cleanup_legacy_tasks()
    ap = argparse.ArgumentParser(description="Line up muOS box art settings with NeoRetro full-screen cards")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="print current values and planned changes")
    mode.add_argument("--apply", action="store_true", help="back up and change values that misplace the cards")
    mode.add_argument("--restore", action="store_true", help="3-way restore backed-up visual settings")
    ap.add_argument("--force-restore", action="store_true", help="restore even if user modified setting afterward")
    ap.add_argument("--json", action="store_true", help="emit JSON output")
    ap.add_argument("--version-file", type=Path, default=None, help="muOS version file for legacy 2601.x detection")
    args = ap.parse_args(argv)

    if args.check:
        pad_div = read_pad_div(ADV_DIR)
        states = {key: read_value_state(VISUAL_DIR, key) for key in KEYS}
        current = {key: (val if st == "ok" else None) for key, (st, val) in states.items()}
        legacy = is_legacy_2601_build(args.version_file)
        planned = (
            {}
            if states["boxart"][0] in UNKNOWN_STATES
            else plan_changes(current, pad_div=pad_div, legacy_2601=legacy)
        )
        print(
            json.dumps(
                {
                    "states": {k: st for k, (st, _v) in states.items()},
                    "current": current,
                    "planned": planned,
                    "pad_div": pad_div,
                    "target_padding": padding_for_div(pad_div),
                    "legacy_fullscreen": is_legacy_fullscreen_state(current),
                    "legacy_2601": legacy,
                },
                sort_keys=True,
            )
        )
        return 0

    if args.restore:
        res = restore(VISUAL_DIR, BK_DIR, force=args.force_restore)
        if args.json:
            print(json.dumps(res, sort_keys=True))
            return 0 if res["ok"] else 1
        parts: list[str] = []
        if res["restored"]:
            parts.append("restored " + ", ".join(f"{k}={v}" for k, v in sorted(res["restored"].items())))
        if res["removed"]:
            parts.append("removed newly created " + ", ".join(sorted(res["removed"])))
        if res["preserved"]:
            parts.append("kept user edits " + ", ".join(f"{k}={v}" for k, v in sorted(res["preserved"].items())))
        if res["errors"]:
            parts.append("errors " + ", ".join(f"{k}:{v}" for k, v in sorted(res["errors"].items())))
        if parts:
            print("Visual settings: " + "; ".join(parts), flush=True)
        else:
            print("Visual settings: nothing to restore", flush=True)
        return 0 if res["ok"] else 1

    res = apply_detailed(VISUAL_DIR, BK_DIR, version_file=args.version_file)
    if args.json:
        print(json.dumps(res, sort_keys=True))
        return 0 if res["ok"] else 1
    status = res["status"]
    if status == "applied":
        applied = res["applied"]
        msg = "Box art set for NeoRetro cards: " + ", ".join(f"{k}={v}" for k, v in applied.items())
        if res["skipped"]:
            msg += " (skipped: " + ", ".join(f"{k}={v}" for k, v in res["skipped"].items()) + ")"
        print(msg, flush=True)
    elif status == "boxart_off":
        print("Box art is off, settings left as they are", flush=True)
    elif status == "already_fits":
        print("Box art already fits NeoRetro cards", flush=True)
    elif status == "unknown_boxart":
        print(f"Box art check skipped: {res.get('reason', 'unknown visual/boxart state')}", flush=True)
    else:
        print(f"Box art geometry not applied ({status}): {res.get('reason') or res.get('skipped')}", flush=True)
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
