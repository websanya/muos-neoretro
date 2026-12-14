#!/bin/sh
# HELP: Check NeoRetro Companion Status & Fix Layout Issues
# ICON: diagnostic
# EXECUTION_MODE: progress
# CAN_CANCEL: 1
# PROTOCOL_VERSION: 1
# shellcheck disable=SC1091

umask 022

. /opt/muos/script/var/ui.sh 2>/dev/null || true

COMP_DIR="/run/muos/storage/init/neoretro-companion"

TASK_BEGIN "neoretro_status_repair" "NeoRetro Status & Repair"

if ! command -v python3 >/dev/null 2>&1; then
    TASK_ERROR "missing_deps" "python3 not found on this muOS build."
    TASK_COMPLETE "Aborted."
    exit 1
fi

while :; do
    EXP_JSON=$(python3 "$COMP_DIR/carousel_grid_builder.py" --status --json 2>/dev/null || echo "{}")
    RA_JSON=$(python3 "$COMP_DIR/retroarch_theme_sync.py" --status 2>/dev/null || echo "{}")

    SUMMARY=$(python3 - "$EXP_JSON" "$RA_JSON" <<'PY'
import json, sys
exp = json.loads(sys.argv[1]) if sys.argv[1].strip() else {}
ra = json.loads(sys.argv[2]) if sys.argv[2].strip() else {}
theme = exp.get("active_theme", "Unknown")
mode_map = {"list": "List", "hybrid": "Hybrid", "carousel": "Full Carousel"}
mode = mode_map.get(exp.get("explore_mode", "list"), exp.get("explore_mode", "List"))
u_ng = int(exp.get("unknown_nogrid_count", 0) or 0)
drift = exp.get("drift") or []
ra_drv = str(ra.get("menu_driver", "ozone")).upper() if ra.get("menu_driver") in ("xmb", "rgui") else str(ra.get("menu_driver", "ozone")).title()
ra_state = f"{ra_drv} (themed)" if ra.get("backup_exists") else f"{ra_drv} (stock)"
health = "Layout needs repair." if drift else "Layout looks good."
extra = f" Extra folder overrides: {u_ng}." if u_ng else ""
print(f"Theme: {theme} | Explore: {mode} | RetroArch: {ra_state}. {health}{extra}")
PY
    )
    UNK_CNT=$(printf "%s" "$EXP_JSON" | python3 -c "import sys,json; print(json.load(sys.stdin).get('unknown_nogrid_count', 0))" 2>/dev/null || echo 0)

    TASK_STATUS "$SUMMARY"

    ACTION=$(TASK_PROMPT "nrv_stat_act" "choice" "NeoRetro Status & Repair" "$SUMMARY" "Fix Layout & Folders|Clear Extra Overrides|Refresh|Done" "Done") || { TASK_COMPLETE "Done."; exit 0; }

    case "$ACTION" in
        "Fix Layout & Folders")
            TASK_STATUS "Fixing Explore layout and folder settings..."
            OUT=$(python3 "$COMP_DIR/carousel_grid_builder.py" --repair 2>&1)
            RC=$?
            if [ "$RC" -ne 0 ]; then
                TASK_ERROR "repair_failed" "$OUT"
            else
                TASK_STATUS "$OUT"
            fi
            sync
            ;;
        "Clear Extra Overrides")
            if [ "${UNK_CNT:-0}" -eq 0 ]; then
                TASK_STATUS "No extra folder overrides found."
            else
                CONFIRM=$(TASK_PROMPT "nrv_clean_ng" "confirm" "Clear Extra Overrides" "Found $UNK_CNT custom folder override(s) not made by NeoRetro. Remove them?" "Remove|Cancel" "Cancel") || CONFIRM="Cancel"
                if [ "$CONFIRM" = "Remove" ]; then
                    OUT=$(python3 "$COMP_DIR/carousel_grid_builder.py" --repair --clean-unknown-nogrid 2>&1)
                    RC=$?
                    if [ "$RC" -ne 0 ]; then
                        TASK_ERROR "repair_failed" "$OUT"
                    else
                        TASK_STATUS "$OUT"
                    fi
                    sync
                fi
            fi
            ;;
        "Refresh")
            continue
            ;;
        *)
            TASK_COMPLETE "Status check finished."
            exit 0
            ;;
    esac
done
