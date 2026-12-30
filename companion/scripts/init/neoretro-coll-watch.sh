#!/bin/sh
# NeoRetro Live Collection Artwork Watcher (0.0% idle CPU via kernel inotify)
# Safe by default: does nothing unless ENABLE_COLL_DAEMON=1 in config.env.
# shellcheck disable=SC1091

umask 022

COMP_DIR="/run/muos/storage/init/neoretro-companion"
[ ! -L "$COMP_DIR" ] && [ ! -L "${COMP_DIR%/*}" ] && [ ! -L "${COMP_DIR%/*/*}" ] || exit 1
CFG="$COMP_DIR/config.env"
RUN_DIR="/run/neoretro-companion"
PID_FILE="$RUN_DIR/coll-watch.pid"
LOG_FILE="$RUN_DIR/coll-watch.log"

[ -f "$COMP_DIR/nrv_task.sh" ] && [ ! -L "$COMP_DIR/nrv_task.sh" ] || exit 1
. "$COMP_DIR/nrv_task.sh" || exit 1
nrv_active_theme >/dev/null || exit 0
nrv_prepare_config || exit 1
nrv_cleanup_legacy_tasks

ENABLE_COLL_DAEMON=0
load_cfg() {
    [ -f "$1" ] && [ ! -L "$1" ] || return 0
    while IFS='=' read -r _k _v; do
        case "$_k" in ""|\#*) continue ;; esac
        _v=${_v%\"}; _v=${_v#\"}; _v=${_v%\'}; _v=${_v#\'}
        if [ "$_k" = "ENABLE_COLL_DAEMON" ]; then
            case "$_v" in 0|1) ENABLE_COLL_DAEMON="$_v" ;; esac
        fi
    done < "$1"
}

load_cfg "$COMP_DIR/config.env.default"
load_cfg "$CFG"
[ "$ENABLE_COLL_DAEMON" = "1" ] || exit 0

command -v python3 >/dev/null 2>&1 || exit 0
command -v magick >/dev/null 2>&1 || exit 0

# Avoid boot race with daynight-theme.sh
sleep 2

mkdir -p -- "$RUN_DIR"
chmod 700 "$RUN_DIR" 2>/dev/null || true

# Stop any previous watcher cleanly (pure /proc scan; validates PID >= 2 and exact command)
if [ -f "$PID_FILE" ] && [ ! -L "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE" 2>/dev/null || true)
    case "$OLD_PID" in
        ""|*[!0-9]*|0|1) ;;
        *)
            if [ -r "/proc/$OLD_PID/cmdline" ] && tr '\0' ' ' < "/proc/$OLD_PID/cmdline" 2>/dev/null | grep -Fq "neoretro_coll_daemon.py"; then
                kill "$OLD_PID" 2>/dev/null || true
            fi
            ;;
    esac
fi
for _pdir in /proc/[0-9]*; do
    [ -r "$_pdir/cmdline" ] || continue
    _pid=${_pdir#/proc/}
    case "$_pid" in
        ""|*[!0-9]*|0|1) continue ;;
    esac
    if tr '\0' ' ' < "$_pdir/cmdline" 2>/dev/null | grep -Fq "$COMP_DIR/neoretro_coll_daemon.py"; then
        kill "$_pid" 2>/dev/null || true
    fi
done
rm -f -- "$PID_FILE" /tmp/neoretro-coll-watch.pid

if [ ! -L "$LOG_FILE" ] && [ ! -L "$PID_FILE" ]; then
    nohup python3 "$COMP_DIR/neoretro_coll_daemon.py" --watch >"$LOG_FILE" 2>&1 &
    printf "%s\n" "$!" > "$PID_FILE"
fi
