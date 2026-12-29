#!/bin/sh
# Shared POSIX helpers for NeoRetro Companion v1.3.0 Task Toolkit scripts.
# shellcheck disable=SC1091,SC2034

NRV_COMP_DIR="/run/muos/storage/init/neoretro-companion"
NRV_BK_DIR="/run/muos/storage/init/neoretro-companion-backup"
NRV_RUN_DIR="/run/neoretro-companion"
NRV_CFG="$NRV_COMP_DIR/config.env"
# A legacy archive can leave a stale init tree after a failed move on 2612.
case "$NRV_COMP_DIR" in
    */init/neoretro-companion)
        case "$(cat /opt/muos/config/system/version 2>/dev/null)" in 2612*) return 1 ;; esac ;;
esac
NRV_RELOAD_NEEDED=0
NRV_SAVED_DIR=""
NRV_LEGACY_CLEANED=0

nrv_active_theme() {
    _nrv_theme_file="/opt/muos/config/theme/active"
    [ -f "$_nrv_theme_file" ] && [ ! -L "$_nrv_theme_file" ] || return 1
    _nrv_active=$(cat "$_nrv_theme_file") || return 1
    case "$_nrv_active" in
        "NeoRetro Dark"|"NeoRetro-Dark"|"NeoRetro Light"|"NeoRetro-Light") printf "%s" "$_nrv_active" ;;
        *) return 1 ;;
    esac
}

nrv_prepare_backups() {
    [ -f "$NRV_COMP_DIR/nrv_state.py" ] && [ ! -L "$NRV_COMP_DIR/nrv_state.py" ] || return 1
    python3 -I "$NRV_COMP_DIR/nrv_state.py" migrate-backups
}

nrv_prepare_config() {
    nrv_prepare_backups || return 1
    [ ! -L "$NRV_CFG" ] || return 1
    [ ! -e "$NRV_CFG" ] || { [ -f "$NRV_CFG" ] && return 0; return 1; }
    case "$NRV_COMP_DIR" in
        */hook/startup/neoretro-companion)
            [ -f "$NRV_COMP_DIR/nrv_state.py" ] && [ ! -L "$NRV_COMP_DIR/nrv_state.py" ] || return 1
            python3 -I "$NRV_COMP_DIR/nrv_state.py" migrate-config ;;
    esac
}

# Keep originals, including skipped restores, out of the next installation.
nrv_retire_backups() {
    [ ! -L "$NRV_BK_DIR" ] && [ ! -L "${NRV_BK_DIR%/*}" ] || return 1
    [ -e "$NRV_BK_DIR" ] || return 0
    [ -d "$NRV_BK_DIR" ] || return 1
    _nrv_archive=$(mktemp -d "${NRV_BK_DIR}.XXXXXX") || return 1
    mv -- "$NRV_BK_DIR" "$_nrv_archive/data" || return 1
    NRV_SAVED_DIR="$_nrv_archive"
}

nrv_run_with_status() {
    _nrv_rc_tmp=$(mktemp /tmp/.nrv_rc.XXXXXX)
    {
        "$@"
        printf "%s" "$?" > "$_nrv_rc_tmp"
    } 2>&1 | while IFS= read -r _nrv_line; do
        [ -n "$_nrv_line" ] && TASK_STATUS "$_nrv_line"
    done
    _nrv_rc=$(cat "$_nrv_rc_tmp" 2>/dev/null || echo 1)
    rm -f -- "$_nrv_rc_tmp"
    case "$_nrv_rc" in
        ""|*[!0-9]*) return 1 ;;
        *) return "$_nrv_rc" ;;
    esac
}

nrv_stop_coll_daemon() {
    for _pdir in /proc/[0-9]*; do
        [ -r "$_pdir/cmdline" ] || continue
        _pid=${_pdir#/proc/}
        case "$_pid" in
            ""|*[!0-9]*|0|1) continue ;;
        esac
        if tr '\0' ' ' < "$_pdir/cmdline" 2>/dev/null | grep -Fq "$NRV_COMP_DIR/neoretro_coll_daemon.py"; then
            kill "$_pid" 2>/dev/null || true
        fi
    done
    rm -f -- "$NRV_RUN_DIR/coll-watch.pid" /tmp/neoretro-coll-watch.pid
}

# A task root may itself be a symlink (muOS mount roots), but a symlinked
# 'NeoRetro Tasks' subfolder is never traversed.
nrv_visit_task_sub() {
    [ -d "$2" ] && [ ! -L "$2" ] || return 0
    "$1" sub "$2"
}

nrv_visit_task_root() {
    [ -n "$2" ] && [ -d "$2" ] || return 0
    "$1" root "$2"
    nrv_visit_task_sub "$1" "$2/NeoRetro Tasks"
}

# Call `$1 root|sub DIR` for every task directory. $2 is an optional extra dir.
# A non-empty NRV_TASK_ROOTS (':' separated) replaces the default roots.
nrv_for_each_task_dir() {
    _nrv_cb="$1"
    _nrv_extra="${2:-}"
    if [ -n "${NRV_TASK_ROOTS:-}" ]; then
        _nrv_rest="$NRV_TASK_ROOTS:"
        while [ -n "$_nrv_rest" ]; do
            _nrv_item=${_nrv_rest%%:*}
            _nrv_rest=${_nrv_rest#*:}
            nrv_visit_task_root "$_nrv_cb" "$_nrv_item"
        done
    else
        for _nrv_item in \
            "${MUOS_SHARE_DIR:-/opt/muos/share}/task" \
            "/opt/muos/share/task" \
            "${MUOS_STORE_DIR:-/run/muos/storage}/task" \
            "/run/muos/storage/task" \
            "/mnt/mmc/MUOS/task" \
            "/mnt/sdcard/MUOS/task" \
            "/mnt/usb/MUOS/task"; do
            nrv_visit_task_root "$_nrv_cb" "$_nrv_item"
        done
    fi
    [ -n "$_nrv_extra" ] || return 0
    # A trailing slash would make the symlink test follow the link.
    while :; do
        case "$_nrv_extra" in
            ?*/) _nrv_extra=${_nrv_extra%/} ;;
            *) break ;;
        esac
    done
    if [ "$(basename -- "$_nrv_extra")" = "NeoRetro Tasks" ]; then
        nrv_visit_task_sub "$_nrv_cb" "$_nrv_extra"
        nrv_visit_task_root "$_nrv_cb" "$(dirname -- "$_nrv_extra")"
    else
        nrv_visit_task_root "$_nrv_cb" "$_nrv_extra"
    fi
}

nrv_unlink_legacy() {
    _fp="$1"
    [ -f "$_fp" ] && [ ! -L "$_fp" ] || return 0
    if rm -f -- "$_fp" 2>/dev/null && [ ! -e "$_fp" ]; then
        NRV_LEGACY_CLEANED=$((NRV_LEGACY_CLEANED + 1))
    fi
}

nrv_purge_legacy_dir() {
    for _old in \
        "NeoRetro - Setup & Personalize.sh" \
        "NeoRetro - Explore View Mode.sh" \
        "NeoRetro - Frame System Boxart.sh" \
        "NeoRetro - RetroArch Theme.sh" \
        "NeoRetro - Customize Collection.sh" \
        "NeoRetro - Status & Repair.sh" \
        "NeoRetro - Toggle Dark & Light.sh" \
        "NeoRetro - Uninstall & Restore.sh"; do
        nrv_unlink_legacy "$2/$_old"
    done
    [ "$1" = "sub" ] || return 0
    _nrv_old_setup="$2/1. NeoRetro Setup & Menu.sh"
    _nrv_new_setup="$2/1. NeoRetro - Setup & Menu.sh"
    if [ -f "$_nrv_old_setup" ] && [ ! -L "$_nrv_old_setup" ] &&
       [ -f "$_nrv_new_setup" ] && [ ! -L "$_nrv_new_setup" ] &&
       [ "$(wc -c < "$_nrv_new_setup")" -le 262144 ] &&
       IFS= read -r _nrv_shebang < "$_nrv_new_setup" && [ "$_nrv_shebang" = '#!/bin/sh' ] &&
       grep -Fq '# HELP: NeoRetro Setup,' "$_nrv_new_setup" &&
       grep -Fq '# PROTOCOL_VERSION: 1' "$_nrv_new_setup" &&
       grep -Fq 'nrv_prepare_config' "$_nrv_new_setup" && sh -n "$_nrv_new_setup" 2>/dev/null; then
        nrv_unlink_legacy "$_nrv_old_setup"
    fi
    # Unnumbered pre-v1.3 entries; the numbered Hub scripts never match.
    for _old in "$2"/NeoRetro\ -\ *.sh; do
        nrv_unlink_legacy "$_old"
    done
}

# Remove legacy v1.0.x-v1.2.x Task Toolkit scripts on upgrade so Archive Manager
# extraction never leaves duplicate entries alongside the 3-entry Hub.
nrv_cleanup_legacy_tasks() {
    _nrv_extra_dir="${1:-}"
    NRV_LEGACY_CLEANED=0
    nrv_for_each_task_dir nrv_purge_legacy_dir "$_nrv_extra_dir"
}

# Run nrv_reconcile.py keeping stdout JSON strictly separate from stderr progress lines.
# Exports: NRV_REC_RC, NRV_REC_OK, NRV_REC_WARN_CNT, NRV_REC_WARN_LINE, NRV_REC_UNFRAMED, NRV_REC_RA, NRV_REC_ERR.
nrv_apply_reconcile() {
    NRV_REC_RC=1
    NRV_REC_OK=0
    NRV_REC_WARN_CNT=0
    NRV_REC_WARN_LINE=""
    NRV_REC_UNFRAMED=0
    NRV_REC_RA=""
    NRV_REC_ERR=""
    if ! command -v python3 >/dev/null 2>&1; then
        NRV_REC_ERR="Python 3 runtime not found on this muOS build"
        TASK_STATUS "$NRV_REC_ERR"
        return 1
    fi
    _nrv_out_tmp=$(mktemp /tmp/.nrv_rec_out.XXXXXX)
    _nrv_rc_tmp=$(mktemp /tmp/.nrv_rec_rc.XXXXXX)
    {
        python3 -u "$NRV_COMP_DIR/nrv_reconcile.py" "$@" > "$_nrv_out_tmp"
        printf "%s" "$?" > "$_nrv_rc_tmp"
    } 2>&1 | while IFS= read -r _nrv_line; do
        [ -n "$_nrv_line" ] && TASK_STATUS "$_nrv_line"
    done
    NRV_REC_RC=$(cat "$_nrv_rc_tmp" 2>/dev/null || echo 1)
    rm -f -- "$_nrv_rc_tmp"
    case "$NRV_REC_RC" in ""|*[!0-9]*) NRV_REC_RC=1 ;; esac
    if [ -s "$_nrv_out_tmp" ]; then
        _parsed=$(python3 - "$_nrv_out_tmp" <<'PY' 2>/dev/null || true
import json, sys
from pathlib import Path
try:
    d = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
except Exception:
    raise SystemExit(1)
w = d.get("warnings") or []
first_w = str(w[0]).replace("\n", " ").replace("\t", " ")[:120] if w else ""
print(1 if d.get("ok") else 0)
print(len(w))
print(first_w)
print(int(d.get("unframed_covers") or 0))
print(str(d.get("ra_summary") or ""))
print(str(d.get("error") or ""))
PY
        )
        if [ -n "$_parsed" ]; then
            NRV_REC_OK=$(printf "%s\n" "$_parsed" | sed -n '1p')
            NRV_REC_WARN_CNT=$(printf "%s\n" "$_parsed" | sed -n '2p')
            NRV_REC_WARN_LINE=$(printf "%s\n" "$_parsed" | sed -n '3p')
            NRV_REC_UNFRAMED=$(printf "%s\n" "$_parsed" | sed -n '4p')
            NRV_REC_RA=$(printf "%s\n" "$_parsed" | sed -n '5p')
            NRV_REC_ERR=$(printf "%s\n" "$_parsed" | sed -n '6p')
        fi
    fi
    rm -f -- "$_nrv_out_tmp"
    [ "$NRV_REC_RC" -eq 0 ] && [ "$NRV_REC_OK" = "1" ]
}

nrv_purge_hub_dir() {
    [ "$1" = "sub" ] || return 0
    for _cur in \
        "1. NeoRetro Setup & Menu.sh" \
        "1. NeoRetro - Setup & Menu.sh" \
        "2. NeoRetro - Toggle Dark & Light.sh" \
        "3. NeoRetro - Uninstall & Restore.sh"; do
        _fp="$2/$_cur"
        if [ -f "$_fp" ] && [ ! -L "$_fp" ]; then
            rm -f -- "$_fp" 2>/dev/null || true
        fi
    done
    rmdir "$2" 2>/dev/null || true
}

# Remove all 3 v1.3.0 Hub scripts (and empty NeoRetro Tasks folder) during Uninstall.
nrv_cleanup_hub_tasks() {
    _nrv_extra_dir="${1:-}"
    nrv_cleanup_legacy_tasks "$_nrv_extra_dir"
    nrv_for_each_task_dir nrv_purge_hub_dir "$_nrv_extra_dir"
}

# On muOS < 2612 (e.g. 2606.0 Andromeda, lacking PR #411), request a clean
# frontend respawn via /run/muos/safe_quit so exiting Task Toolkit refreshes caches.
nrv_mark_frontend_reload() {
    if [ -f "$NRV_COMP_DIR/nrv_reconcile.py" ] && [ ! -L "$NRV_COMP_DIR/nrv_reconcile.py" ] && command -v python3 >/dev/null 2>&1; then
        python3 "$NRV_COMP_DIR/nrv_reconcile.py" --mark-reload >/dev/null 2>&1 && return 0
    fi
    _ver_file="${MUOS_VERSION_FILE:-/opt/muos/config/system/version}"
    _sq_file="${MUOS_SAFE_QUIT_FILE:-/run/muos/safe_quit}"
    if [ -f "$_ver_file" ] && [ ! -L "$_ver_file" ]; then
        _ver=$(cat "$_ver_file" 2>/dev/null || echo "")
        case "$_ver" in
            2606*)
                if [ ! -L "$_sq_file" ]; then
                    printf "0" > "$_sq_file" 2>/dev/null || true
                fi
                ;;
        esac
    fi
}
