#!/bin/sh
# HELP: Sync NeoRetro Dark & Light Themes to RetroArch (Ozone, XMB & RGUI)
# ICON: theme
# EXECUTION_MODE: progress
# CAN_CANCEL: 1
# PROTOCOL_VERSION: 1
# shellcheck disable=SC1091

umask 022

. /opt/muos/script/var/config.sh 2>/dev/null || true
. /opt/muos/script/var/ui.sh 2>/dev/null || true

COMP_DIR="/run/muos/storage/init/neoretro-companion"
CFG="$COMP_DIR/config.env"
RA_CONF="/opt/muos/share/info/config/retroarch.cfg"

CFG_TMP=""
cleanup_tmp() {
    [ -n "$CFG_TMP" ] && rm -f -- "$CFG_TMP" "${CFG_TMP}.2"
}
trap cleanup_tmp EXIT INT TERM

update_cfg_flag() {
    _flag="$1"
    [ ! -L "$CFG" ] || return 0
    CFG_TMP=$(mktemp "$COMP_DIR/.config.env.XXXXXX")
    if [ -f "$CFG" ]; then
        if grep -q '^ENABLE_RA_THEME=' "$CFG" 2>/dev/null; then
            sed "s/^ENABLE_RA_THEME=.*/ENABLE_RA_THEME=$_flag/" "$CFG" > "$CFG_TMP"
        else
            cat "$CFG" > "$CFG_TMP"
            printf 'ENABLE_RA_THEME=%s\n' "$_flag" >> "$CFG_TMP"
        fi
    else
        if [ -f "$COMP_DIR/config.env.default" ] && [ ! -L "$COMP_DIR/config.env.default" ]; then
            cat "$COMP_DIR/config.env.default" > "$CFG_TMP"
        fi
        if grep -q '^ENABLE_RA_THEME=' "$CFG_TMP" 2>/dev/null; then
            sed "s/^ENABLE_RA_THEME=.*/ENABLE_RA_THEME=$_flag/" "$CFG_TMP" > "${CFG_TMP}.2"
            mv -f -- "${CFG_TMP}.2" "$CFG_TMP"
        else
            printf 'ENABLE_RA_THEME=%s\n' "$_flag" >> "$CFG_TMP"
        fi
    fi
    mv -f -- "$CFG_TMP" "$CFG"
    CFG_TMP=""
}

TASK_BEGIN "neoretro_ra_theme" "NeoRetro RetroArch Theme"

if ! command -v python3 >/dev/null 2>&1; then
    TASK_ERROR "missing_deps" "python3 not found on this muOS build."
    TASK_COMPLETE "Aborted."
    exit 1
fi

if [ ! -f "$RA_CONF" ]; then
    TASK_COMPLETE "RetroArch config not found at $RA_CONF. Launch RetroArch once first."
    exit 0
fi

CUR_DRV=$(python3 "$COMP_DIR/retroarch_theme_sync.py" --status 2>/dev/null | python3 -c "import sys,json; print(json.load(sys.stdin).get('menu_driver','ozone'))" 2>/dev/null || echo "ozone")

while :; do
    PICK=$(TASK_PROMPT "nrv_ra_task" "choice" "RetroArch Theme Sync" "Current driver: $CUR_DRV. Apply NeoRetro Dark/Light & IBM Plex Sans across Ozone, XMB and RGUI:" "Sync All 3 Drivers (Keep Current)|Choose Specific Driver...|Disable & Restore Original RetroArch|Cancel" "Sync All 3 Drivers (Keep Current)") || { TASK_COMPLETE "Cancelled"; exit 0; }

    case "$PICK" in
        "Sync All 3 Drivers (Keep Current)")
            TARGET_DRV="keep"
            break
            ;;
        "Choose Specific Driver...")
            DRV_PICK=$(TASK_PROMPT "nrv_ra_drv" "choice" "Select RetroArch Driver" "Switch RetroArch menu_driver and apply NeoRetro theme:" "Ozone (Modern)|XMB (PS3/PSP Bar)|RGUI (Classic Pixel)|Back" "Ozone (Modern)") || DRV_PICK="Back"
            case "$DRV_PICK" in
                "Ozone (Modern)")       TARGET_DRV="ozone"; break ;;
                "XMB (PS3/PSP Bar)")    TARGET_DRV="xmb";   break ;;
                "RGUI (Classic Pixel)") TARGET_DRV="rgui";  break ;;
                *) continue ;;
            esac
            ;;
        "Disable & Restore Original RetroArch")
            TASK_STATUS "Restoring original RetroArch theme settings..."
            MSG=$(python3 "$COMP_DIR/retroarch_theme_sync.py" --restore 2>&1)
            RC=$?
            if [ "$RC" -ne 0 ]; then
                TASK_ERROR "retroarch_restore_failed" "$MSG"
                TASK_COMPLETE "RetroArch restore failed."
                exit "$RC"
            fi
            update_cfg_flag 0
            sync
            TASK_COMPLETE "$MSG"
            exit 0
            ;;
        *)
            TASK_COMPLETE "Cancelled"
            exit 0
            ;;
    esac
done

TASK_STATUS "Applying NeoRetro theme across Ozone, XMB & RGUI..."
MSG=$(python3 "$COMP_DIR/retroarch_theme_sync.py" --apply --mode auto --accent auto --driver "$TARGET_DRV" 2>&1)
RC=$?
if [ "$RC" -eq 2 ]; then
    TASK_ERROR "retroarch_running" "$MSG"
    TASK_COMPLETE "Close RetroArch first, then re-run."
    exit 2
elif [ "$RC" -ne 0 ]; then
    TASK_ERROR "retroarch_apply_failed" "$MSG"
    TASK_COMPLETE "RetroArch theme sync failed."
    exit 1
fi

update_cfg_flag 1
sync
TASK_COMPLETE "${MSG:-RetroArch theme synced!}"
exit 0
