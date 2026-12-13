#!/bin/sh
# HELP: Check NeoRetro Companion Status & Repair Explore Layout / .nogrid Drift
# ICON: info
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
theme = exp.get("active_theme", "unknown")
mode = exp.get("explore_mode", "list")
m_ng = exp.get("managed_nogrid_count", 0)
u_ng = exp.get("unknown_nogrid_count", 0)
unm = exp.get("unmounted_manifest_count", 0)
drift = ", ".join(exp.get("drift", [])) or "none"
ra_drv = ra.get("menu_driver", "unknown")
ra_bk = "active" if ra.get("backup_exists") else "off"
print(f"Theme: {theme} | Mode: {mode} | .nogrid: {m_ng} managed, {u_ng} unknown, {unm} unmounted SD | Drift: {drift} | RA: {ra_drv} ({ra_bk})")
PY
    )
    UNK_CNT=$(printf "%s" "$EXP_JSON" | python3 -c "import sys,json; print(json.load(sys.stdin).get('unknown_nogrid_count', 0))" 2>/dev/null || echo 0)

    TASK_STATUS "$SUMMARY"

    ACTION=$(TASK_PROMPT "nrv_stat_act" "choice" "NeoRetro Status & Repair" "$SUMMARY" "Repair Layout & Sync .nogrid|Remove Unknown .nogrid|Re-check Status|Done" "Done") || { TASK_COMPLETE "Done."; exit 0; }

    case "$ACTION" in
        "Repair Layout & Sync .nogrid")
            TASK_STATUS "Repairing Explore layout and syncing .nogrid markers..."
            OUT=$(python3 "$COMP_DIR/carousel_grid_builder.py" --repair 2>&1)
            RC=$?
            if [ "$RC" -ne 0 ]; then
                TASK_ERROR "repair_failed" "$OUT"
            else
                TASK_STATUS "$OUT"
            fi
            sync
            ;;
        "Remove Unknown .nogrid")
            if [ "${UNK_CNT:-0}" -eq 0 ]; then
                TASK_STATUS "No unknown .nogrid files found."
            else
                CONFIRM=$(TASK_PROMPT "nrv_clean_ng" "confirm" "Remove Unknown .nogrid" "Found $UNK_CNT unknown .nogrid file(s) not created by NeoRetro. Remove them?" "Remove|Cancel" "Cancel") || CONFIRM="Cancel"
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
        "Re-check Status")
            continue
            ;;
        *)
            TASK_COMPLETE "Status check finished."
            exit 0
            ;;
    esac
done
