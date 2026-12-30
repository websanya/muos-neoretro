#!/bin/sh
# HELP: Switch Between NeoRetro Dark and NeoRetro Light in One Tap
# ICON: theme
# EXECUTION_MODE: progress
# CAN_CANCEL: 0
# PROTOCOL_VERSION: 1
# shellcheck disable=SC1091

umask 022

. /opt/muos/script/var/ui.sh 2>/dev/null || true

COMP_DIR="/run/muos/storage/init/neoretro-companion"
[ ! -L "$COMP_DIR" ] && [ ! -L "${COMP_DIR%/*}" ] && [ ! -L "${COMP_DIR%/*/*}" ] || exit 1
DN_SCRIPT="/run/muos/storage/init/neoretro-daynight.sh"
[ -f "$COMP_DIR/nrv_task.sh" ] && [ ! -L "$COMP_DIR/nrv_task.sh" ] && . "$COMP_DIR/nrv_task.sh"
[ -f "$COMP_DIR/i18n.sh" ] && [ ! -L "$COMP_DIR/i18n.sh" ] && . "$COMP_DIR/i18n.sh"

# Fail closed if Companion was uninstalled or helper files are missing (H4).
if [ ! -d "$COMP_DIR" ] || ! command -v nrv_tr >/dev/null 2>&1 || ! command -v nrv_cleanup_legacy_tasks >/dev/null 2>&1; then
    TASK_BEGIN "neoretro_toggle_err" "NeoRetro"
    TASK_ERROR "missing_companion" "NeoRetro Companion is not installed."
    TASK_COMPLETE "NeoRetro Companion is not installed."
    exit 1
fi

if ! CUR=$(nrv_active_theme); then
    TASK_BEGIN "neoretro_inactive" "NeoRetro"
    _msg=$(nrv_tr activate_first)
    TASK_ERROR "non_neoretro_theme" "$_msg"
    TASK_COMPLETE "$_msg"
    exit 1
fi
if ! nrv_prepare_config; then
    TASK_BEGIN "neoretro_config" "NeoRetro"
    _msg=$(nrv_tr config_failed)
    TASK_ERROR "config_unavailable" "$_msg"
    TASK_COMPLETE "$_msg"
    exit 1
fi

_NRV_TASK_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
nrv_cleanup_legacy_tasks "$_NRV_TASK_DIR"

TASK_BEGIN "neoretro_toggle_dn" "$(nrv_tr toggle_title)"
if [ ! -f "$DN_SCRIPT" ] || [ -L "$DN_SCRIPT" ]; then
    _msg=$(nrv_tr toggle_missing)
    TASK_ERROR "missing_daynight" "$_msg"
    TASK_COMPLETE "$_msg"
    exit 1
fi

case "$CUR" in
    "NeoRetro Light"|"NeoRetro-Light") NEXT="dark"; LABEL="Dark" ;;
    "NeoRetro Dark"|"NeoRetro-Dark") NEXT="light"; LABEL="Light" ;;
esac

TASK_STATUS "$(nrv_tr toggle_switching "$LABEL")"
nrv_run_with_status env NRV_PROGRESS=1 sh "$DN_SCRIPT" "$NEXT"
_rc=$?
if [ "$_rc" -ne 0 ]; then
    _msg=$(nrv_tr toggle_failed "$_rc")
    TASK_ERROR "toggle_failed" "$_msg"
    TASK_COMPLETE "$_msg"
    exit 1
fi
sync
nrv_mark_frontend_reload
TASK_COMPLETE "$(nrv_tr toggle_done "$LABEL")"
exit 0
