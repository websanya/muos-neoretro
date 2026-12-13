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
    "NeoRetro Light") NEXT="dark" ;;
    *) NEXT="light" ;;
esac

TASK_STATUS "Switching to NeoRetro ($NEXT)..."
sh /run/muos/storage/init/neoretro-daynight.sh "$NEXT"
sync
TASK_COMPLETE "Switched to NeoRetro ($NEXT)! Return to Main Menu to refresh."
exit 0
