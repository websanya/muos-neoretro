#!/bin/sh
# HELP: Instantly Toggle Between NeoRetro Dark and NeoRetro Light
# ICON: theme
# EXECUTION_MODE: progress
# CAN_CANCEL: 0
# PROTOCOL_VERSION: 1
# shellcheck disable=SC1091

umask 022

. /opt/muos/script/var/ui.sh 2>/dev/null || true

TASK_BEGIN "neoretro_toggle_dn" "Toggle NeoRetro Dark / Light"
CUR=$(cat /opt/muos/config/theme/active 2>/dev/null || echo "")
case "$CUR" in
    "NeoRetro Light"|"NeoRetro-Light") NEXT="dark"; LABEL="Dark" ;;
    *) NEXT="light"; LABEL="Light" ;;
esac

TASK_STATUS "Switching to NeoRetro $LABEL..."
NRV_PROGRESS=1 sh /run/muos/storage/init/neoretro-daynight.sh "$NEXT" 2>&1 | while IFS= read -r _line; do
    [ -n "$_line" ] && TASK_STATUS "$_line"
done
sync
TASK_COMPLETE "Switched to $LABEL. Return to Main Menu."
exit 0
