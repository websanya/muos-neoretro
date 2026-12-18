#!/bin/sh
# HELP: Switch Explore View Mode (List / Hybrid Console Carousel / Full Carousel)
# ICON: folder
# EXECUTION_MODE: progress
# CAN_CANCEL: 1
# PROTOCOL_VERSION: 1
# shellcheck disable=SC1091

umask 022

. /opt/muos/script/var/config.sh 2>/dev/null || true
. /opt/muos/script/var/ui.sh 2>/dev/null || true

COMP_DIR="/run/muos/storage/init/neoretro-companion"
CFG="$COMP_DIR/config.env"

CFG_TMP=""
RC_TMP=""
cleanup_tmp() {
    [ -n "$CFG_TMP" ] && rm -f -- "$CFG_TMP"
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

TASK_BEGIN "neoretro_explore_mode" "NeoRetro Explore View Mode"

if ! command -v python3 >/dev/null 2>&1 || ! command -v magick >/dev/null 2>&1; then
    TASK_ERROR "missing_deps" "python3 or ImageMagick (magick) not found."
    TASK_COMPLETE "Aborted."
    exit 1
fi

PICK=$(TASK_PROMPT "nrv_expm" "choice" "Explore View Mode" "Choose how Explore shows consoles & games (Full Carousel takes a few minutes on big libraries):" "List (Classic Dual-Pane)|Hybrid (Consoles Carousel + Games List)|Full Carousel (Consoles + Games)|Cancel" "Hybrid (Consoles Carousel + Games List)") || { TASK_COMPLETE "Cancelled"; exit 0; }

case "$PICK" in
    "List (Classic Dual-Pane)")
        TARGET="list"
        ;;
    "Hybrid (Consoles Carousel + Games List)")
        TARGET="hybrid"
        ;;
    "Full Carousel (Consoles + Games)")
        TARGET="carousel"
        ;;
    *)
        TASK_COMPLETE "Cancelled"
        exit 0
        ;;
esac

TASK_STATUS "Applying Explore mode: $TARGET..."
if ! run_with_status python3 -u "$COMP_DIR/carousel_grid_builder.py" --mode "$TARGET"; then
    TASK_ERROR "explore_mode_failed" "Failed to switch Explore View Mode to $TARGET. Previous layout kept."
    TASK_COMPLETE "Explore View Mode unchanged."
    exit 1
fi

# Persist EXPLORE_MODE only AFTER mode switch succeeds
if [ ! -L "$CFG" ]; then
    CFG_TMP=$(mktemp "$COMP_DIR/.config.env.XXXXXX")
    if [ -f "$CFG" ]; then
        if grep -q '^EXPLORE_MODE=' "$CFG" 2>/dev/null; then
            sed "s/^EXPLORE_MODE=.*/EXPLORE_MODE=\"$TARGET\"/" "$CFG" > "$CFG_TMP"
        else
            cat "$CFG" > "$CFG_TMP"
            printf 'EXPLORE_MODE="%s"\n' "$TARGET" >> "$CFG_TMP"
        fi
    else
        if [ -f "$COMP_DIR/config.env.default" ] && [ ! -L "$COMP_DIR/config.env.default" ]; then
            cat "$COMP_DIR/config.env.default" > "$CFG_TMP"
        fi
        printf 'EXPLORE_MODE="%s"\n' "$TARGET" >> "$CFG_TMP"
    fi
    mv -f -- "$CFG_TMP" "$CFG"
    CFG_TMP=""
fi

if [ -f "$COMP_DIR/boxart_geometry.py" ]; then
    run_with_status python3 -u "$COMP_DIR/boxart_geometry.py" --apply || TASK_STATUS "Warning: Box art geometry check skipped or incomplete."
fi
sync
TASK_COMPLETE "Explore set to $TARGET. Re-apply theme or reboot to refresh wall."
exit 0
