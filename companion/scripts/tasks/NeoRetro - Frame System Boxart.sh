#!/bin/sh
# HELP: Frame Raw Game Covers into NeoRetro Cards (Per System, Reversible)
# ICON: sdcard
# EXECUTION_MODE: progress
# CAN_CANCEL: 1
# PROTOCOL_VERSION: 1
# shellcheck disable=SC1091

umask 022

. /opt/muos/script/var/ui.sh 2>/dev/null || true

COMP_DIR="/run/muos/storage/init/neoretro-companion"
RC_TMP=""
cleanup_tmp() {
    [ -n "$RC_TMP" ] && rm -f -- "$RC_TMP"
}
trap cleanup_tmp EXIT INT TERM

run_with_status() {
    RC_TMP=$(mktemp /tmp/.nrv_rc.XXXXXX)
    {
        "$@"
        printf "%s" "$?" > "$RC_TMP"
    } 2>&1 | while IFS= read -r _line; do
        [ -n "$_line" ] && TASK_STATUS "$_line"
    done
    _rc=$(cat "$RC_TMP" 2>/dev/null || echo 1)
    rm -f -- "$RC_TMP"
    RC_TMP=""
    case "$_rc" in
        ""|*[!0-9]*) return 1 ;;
        *) return "$_rc" ;;
    esac
}

TASK_BEGIN "neoretro_frame_games" "NeoRetro System Boxart Framer"

if [ ! -f "$COMP_DIR/prompt_pager.sh" ] || [ -L "$COMP_DIR/prompt_pager.sh" ]; then
    TASK_ERROR "missing_helper" "prompt_pager.sh not found in $COMP_DIR."
    TASK_COMPLETE "Aborted."
    exit 1
fi
. "$COMP_DIR/prompt_pager.sh"

SYS_LIST=$(python3 "$COMP_DIR/bulk_game_framer.py" --list | neoretro_format_frame_list)

if [ -z "$SYS_LIST" ]; then
    TASK_COMPLETE "No unframed game covers found."
    exit 0
fi

neoretro_prompt_page "nrv_f_sys" "Select System" "Choose a system to frame (originals are backed up first):" "$SYS_LIST" "Cancel"
PICK="$NRV_PROMPT_PICK"
if [ "$NRV_PROMPT_STATUS" != "ok" ] || [ "$PICK" = "Cancel" ] || [ -z "$PICK" ]; then
    TASK_COMPLETE "Cancelled"
    exit 0
fi

case "$PICK" in
    "Frame All Systems ("*)
        TASK_STATUS "Framing all systems (keep device awake)..."
        if ! run_with_status python3 -u "$COMP_DIR/bulk_game_framer.py" --all; then
            TASK_ERROR "frame_games_failed" "Boxart framing failed while framing all systems."
            TASK_COMPLETE "Framing failed."
            exit 1
        fi
        TARGET_LABEL="all systems"
        ;;
    *)
        SYS_NAME=$(neoretro_parse_frame_pick "$PICK")
        case "$SYS_NAME" in
            ""|"."|".."|-*|*/*|*\\*)
                TASK_COMPLETE "Cancelled"
                exit 0
                ;;
        esac
        TASK_STATUS "Framing $SYS_NAME (keep device awake)..."
        if ! run_with_status python3 -u "$COMP_DIR/bulk_game_framer.py" --system="$SYS_NAME"; then
            TASK_ERROR "frame_games_failed" "Boxart framing failed for $SYS_NAME."
            TASK_COMPLETE "Framing failed."
            exit 1
        fi
        TARGET_LABEL="$SYS_NAME"
        ;;
esac
if [ -f "$COMP_DIR/boxart_geometry.py" ]; then
    run_with_status python3 -u "$COMP_DIR/boxart_geometry.py" --apply || TASK_STATUS "Warning: Box art geometry check skipped or incomplete."
fi
sync
TASK_COMPLETE "Finished framing $TARGET_LABEL!"
exit 0
