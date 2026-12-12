#!/usr/bin/env python3
"""Line up muOS box art settings with NeoRetro full-screen cards (On-Device, Pure Stdlib).

NeoRetro Folder, Collection, and framed game cards are transparent full-screen PNGs with the
card drawn exactly over the vitrine frame baked into the Explore wall. muOS 2606.0 draws them
1:1 only with Fullscreen box art at native or fitted size, and only when the box art padding is
off or the alignment is Centre. The stock layout (Front, Bottom Right, 15% padding) moves
every card 15px left and 53px up at 640x480.

When the current values misplace the cards, Companion switches to Fullscreen + Behind, Middle
Right, and padding off. Cards then land 1:1, and unframed covers stay on the right, clear of the
header and footer (Centre would put them behind the list). Box art that is off stays off.

  boxart_geometry.py --check   print the current values and the planned changes
  boxart_geometry.py --apply   back up and change only the values that misplace the cards

Uninstall & Restore puts the backed-up values (BK_DIR/<key>.orig) back.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import tempfile
from pathlib import Path

VISUAL_DIR = Path("/opt/muos/config/visual")
BK_DIR = Path("/run/muos/storage/backup/neoretro-companion")

# Stored values follow the muOS 2606.0 Content > Box Art option order (module/muxcustom.c).
MODE_FULLSCREEN_BEHIND = 2
MODE_FULLSCREEN_FRONT = 3
MODE_DISABLED = 4
ALIGN_MIDDLE_RIGHT = 8
ALIGN_MIDDLE_CENTRE = 9
PADDING_OFF = 0
SCALE_FIT = 100

KEYS = ("boxart", "boxartalign", "boxartscale", "boxartpadding")


def read_value(visual_dir: Path, key: str) -> int | None:
    path = visual_dir / key
    if path.is_symlink() or not path.is_file():
        return None
    try:
        return int(path.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return None


def box_art_off(mode: int | None) -> bool:
    """Return True when muOS 2606.0 hides box art for this boxart value.

    muOS draws box art only while boxart < 4 (module/muxshare.c, module/muxplore.c). The menu
    stores Disabled as 4, and older configs or hand edits can hold larger values (the frontend
    still checks for 8 in five modules). All of them leave box art off.
    """
    return mode is not None and mode >= MODE_DISABLED


def plan_changes(current: dict[str, int | None]) -> dict[str, int]:
    """Return the {key: value} changes full-screen cards need, keeping compatible setups as is."""
    mode = current.get("boxart")
    if box_art_off(mode):
        return {}

    changes: dict[str, int] = {}
    scale = current.get("boxartscale")
    if scale is not None and 0 < scale < SCALE_FIT:
        # 0 (Disabled) draws at native size and 100 fits the screen; both keep cards at 1:1
        changes["boxartscale"] = SCALE_FIT

    fullscreen = mode in (MODE_FULLSCREEN_BEHIND, MODE_FULLSCREEN_FRONT)
    padding = current.get("boxartpadding")
    if fullscreen and (padding == PADDING_OFF or current.get("boxartalign") == ALIGN_MIDDLE_CENTRE):
        return changes

    if not fullscreen:
        # Behind keeps the header, footer, and list on top of the art
        changes["boxart"] = MODE_FULLSCREEN_BEHIND
    if current.get("boxartalign") != ALIGN_MIDDLE_RIGHT:
        changes["boxartalign"] = ALIGN_MIDDLE_RIGHT
    if padding != PADDING_OFF:
        changes["boxartpadding"] = PADDING_OFF
    return changes


def _atomic_write(path: Path, text: str) -> None:
    fd, tmp = tempfile.mkstemp(prefix=".nrvtmp_", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fp:
            fp.write(text)
        os.replace(tmp, path)
    except OSError:
        Path(tmp).unlink(missing_ok=True)
        raise


def apply(visual_dir: Path = VISUAL_DIR, bk_dir: Path = BK_DIR) -> dict[str, int]:
    if visual_dir.is_symlink() or not visual_dir.is_dir():
        return {}
    current = {key: read_value(visual_dir, key) for key in KEYS}
    applied: dict[str, int] = {}
    for key, value in plan_changes(current).items():
        target = visual_dir / key
        if target.is_symlink():
            continue
        backup = bk_dir / f"{key}.orig"
        if target.is_file() and not backup.exists() and not backup.is_symlink():
            bk_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(target, backup)
        _atomic_write(target, str(value))
        applied[key] = value
    return applied


def main() -> None:
    ap = argparse.ArgumentParser(description="Line up muOS box art settings with NeoRetro full-screen cards")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="print current values and planned changes")
    mode.add_argument("--apply", action="store_true", help="back up and change values that misplace the cards")
    args = ap.parse_args()

    if args.check:
        current = {key: read_value(VISUAL_DIR, key) for key in KEYS}
        print(json.dumps({"current": current, "planned": plan_changes(current)}, sort_keys=True))
        return

    applied = apply()
    if applied:
        print("Box art set for NeoRetro cards: " + ", ".join(f"{k}={v}" for k, v in applied.items()), flush=True)
    elif box_art_off(read_value(VISUAL_DIR, "boxart")):
        print("Box art is off, settings left as they are", flush=True)
    else:
        print("Box art already fits NeoRetro cards", flush=True)


if __name__ == "__main__":
    main()
