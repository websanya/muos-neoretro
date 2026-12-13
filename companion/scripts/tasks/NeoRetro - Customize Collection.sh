#!/bin/sh
# HELP: Customize a Collection Cover (Accent, Layout, Pinned Tile Games & Tag)
# ICON: collection
# EXECUTION_MODE: progress
# CAN_CANCEL: 1
# PROTOCOL_VERSION: 1
# shellcheck disable=SC1091

umask 022

. /opt/muos/script/var/config.sh 2>/dev/null || true
. /opt/muos/script/var/ui.sh 2>/dev/null || true

COMP_DIR="/run/muos/storage/init/neoretro-companion"
COLL_ROOT="/run/muos/storage/info/collection"

TASK_BEGIN "neoretro_customize_coll" "NeoRetro Collection Customizer"

if [ ! -f "$COMP_DIR/prompt_pager.sh" ] || [ -L "$COMP_DIR/prompt_pager.sh" ]; then
    TASK_ERROR "missing_helper" "prompt_pager.sh not found in $COMP_DIR."
    TASK_COMPLETE "Aborted."
    exit 1
fi
. "$COMP_DIR/prompt_pager.sh"

COLL_LIST=$(python3 - <<'PY'
from pathlib import Path
root = Path("/run/muos/storage/info/collection")
names = []
if root.is_dir():
    for d in sorted(root.iterdir()):
        n = d.name
        if (
            not d.is_symlink()
            and d.is_dir()
            and n not in (".", "..")
            and not n.startswith((".", "-"))
            and not any(ch in n for ch in ("|", "/", "\\", "\n", "\r", "\x00"))
        ):
            names.append(n)
print("|".join(names))
PY
)

if [ -z "$COLL_LIST" ]; then
    TASK_COMPLETE "No collections found in MUOS/info/collection."
    exit 0
fi

neoretro_prompt_page "nrv_c_pick" "Select Collection" "Choose a collection to customize:" "$COLL_LIST" "Cancel"
PICK="$NRV_PROMPT_PICK"
if [ "$NRV_PROMPT_STATUS" != "ok" ]; then
    TASK_COMPLETE "Cancelled"
    exit 0
fi
case "$PICK" in
    ""|"Cancel"|"."|".."|*/*|*"|"*)
        TASK_COMPLETE "Cancelled"
        exit 0
        ;;
esac

neoretro_prompt_page "nrv_c_acc" "Accent Color" "Choose header & border accent for $PICK:" "Auto (Deterministic)|Ruby Rose|Ocean Blue|Studio Teal|Royal Indigo|Warm Amber|Forest Jade" "Cancel"
ACC="$NRV_PROMPT_PICK"
if [ "$NRV_PROMPT_STATUS" != "ok" ] || [ "$ACC" = "Cancel" ] || [ -z "$ACC" ]; then
    TASK_COMPLETE "Cancelled"
    exit 0
fi

neoretro_prompt_page "nrv_c_lay" "Tile Layout" "Choose cover mosaic layout for $PICK:" "Auto (Up to 4)|1 Hero Cover|2 Split Covers|3 Asymmetric Triad|4 Full Mosaic" "Cancel"
LAY="$NRV_PROMPT_PICK"
if [ "$NRV_PROMPT_STATUS" != "ok" ] || [ "$LAY" = "Cancel" ] || [ -z "$LAY" ]; then
    TASK_COMPLETE "Cancelled"
    exit 0
fi

neoretro_prompt_page "nrv_c_tag" "Footer Tag" "Choose footer subtitle label for $PICK:" "Use Collection Name|Curated Set|All-Time Favorites|Co-op Picks|Hidden Gems|Completed|Short Sessions|Weekend Rotation" "Cancel"
TAG="$NRV_PROMPT_PICK"
if [ "$NRV_PROMPT_STATUS" != "ok" ] || [ "$TAG" = "Cancel" ] || [ -z "$TAG" ]; then
    TASK_COMPLETE "Cancelled"
    exit 0
fi

PIN_JSON="[]"
ANS_PIN=$(TASK_PROMPT "nrv_c_pin" "confirm" "Pin Specific Games" "Manually pick specific games from $PICK for the cover tiles?" "Yes|No" "No") || ANS_PIN="No"
if [ "$ANS_PIN" = "Yes" ]; then
    MAX_P=4
    case "$LAY" in
        "1 Hero Cover") MAX_P=1 ;;
        "2 Split Covers") MAX_P=2 ;;
        "3 Asymmetric Triad") MAX_P=3 ;;
    esac
    GAMES_PIPE=$(python3 - "$COLL_ROOT/$PICK" <<'PY'
import sys
from pathlib import Path
root = Path("/run/muos/storage/info/collection").resolve()
d = Path(sys.argv[1])
stems = []
if not d.is_symlink() and d.is_dir() and d.resolve().parent == root:
    for f in sorted(d.iterdir()):
        if not f.is_symlink() and f.is_file() and not f.name.startswith(".") and not f.name.endswith(".json"):
            lines = f.read_text(encoding="utf-8", errors="ignore").splitlines()
            if lines:
                stem = Path(lines[0].strip()).stem
                if stem and "|" not in stem and "\n" not in stem:
                    stems.append(stem)
print("|".join(stems[:24]))
PY
    )
    PINNED=""
    if [ -n "$GAMES_PIPE" ]; then
        I=1
        while [ "$I" -le "$MAX_P" ]; do
            neoretro_prompt_page "nrv_c_g$I" "Tile #$I Game" "Select game for tile #$I:" "$GAMES_PIPE" "Done / Auto Fill"
            GP="$NRV_PROMPT_PICK"
            if [ "$NRV_PROMPT_STATUS" != "ok" ] || [ "$GP" = "Done / Auto Fill" ] || [ -z "$GP" ]; then
                break
            fi
            PINNED="${PINNED}${GP}
"
            I=$((I + 1))
        done
    fi
    PIN_JSON=$(printf "%s" "$PINNED" | python3 -c "import sys,json; print(json.dumps([l.strip() for l in sys.stdin if l.strip()]))")
fi

TASK_STATUS "Saving .neoretro.json & regenerating $PICK..."
python3 - "$COLL_ROOT/$PICK" "$ACC" "$LAY" "$TAG" "$PIN_JSON" <<'PY'
import json, os, sys, tempfile
from pathlib import Path

root = Path("/run/muos/storage/info/collection").resolve()
cdir, acc, lay, tag, pin_raw = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
if cdir.is_symlink() or not cdir.is_dir() or cdir.resolve().parent != root:
    sys.exit(1)

acc_map = {
    "Ruby Rose": "0", "Ocean Blue": "1", "Studio Teal": "2",
    "Royal Indigo": "3", "Warm Amber": "4", "Forest Jade": "5",
}
lay_map = {
    "1 Hero Cover": "1", "2 Split Covers": "2",
    "3 Asymmetric Triad": "3", "4 Full Mosaic": "4",
}
ov = {}
ov_file = cdir / ".neoretro.json"
if ov_file.is_file() and not ov_file.is_symlink():
    try:
        loaded = json.loads(ov_file.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            ov = loaded
    except (OSError, ValueError, json.JSONDecodeError):
        ov = {}

if acc in acc_map:
    ov["accent"] = acc_map[acc]
else:
    ov.pop("accent", None)

if lay in lay_map:
    ov["layout"] = lay_map[lay]
else:
    ov["layout"] = "auto"

if tag == "Use Collection Name":
    ov.pop("subtitle", None)
else:
    ov["subtitle"] = tag

pins = json.loads(pin_raw)
if isinstance(pins, list) and pins:
    ov["pinned_games"] = pins
else:
    ov.pop("pinned_games", None)

if not ov_file.is_symlink():
    fd, tmp = tempfile.mkstemp(prefix=".nrvov_", dir=str(cdir))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fp:
            fp.write(json.dumps(ov, indent=2) + "\n")
        os.replace(tmp, ov_file)
    except OSError:
        Path(tmp).unlink(missing_ok=True)
        raise
PY

python3 "$COMP_DIR/neoretro_coll_daemon.py" --collection="$PICK"
sync
TASK_COMPLETE "Updated $PICK cover art!"
exit 0
