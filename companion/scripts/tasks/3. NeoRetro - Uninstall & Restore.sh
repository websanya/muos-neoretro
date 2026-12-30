#!/bin/sh
# HELP: Uninstall NeoRetro Companion & Restore All Backups Cleanly
# ICON: backup
# EXECUTION_MODE: progress
# CAN_CANCEL: 1
# PROTOCOL_VERSION: 1
# shellcheck disable=SC1091

umask 022

. /opt/muos/script/var/theme.sh 2>/dev/null || true
. /opt/muos/script/var/ui.sh 2>/dev/null || true

COMP_DIR="/run/muos/storage/init/neoretro-companion"
[ ! -L "$COMP_DIR" ] && [ ! -L "${COMP_DIR%/*}" ] && [ ! -L "${COMP_DIR%/*/*}" ] || exit 1
BK_DIR="/run/muos/storage/init/neoretro-companion-backup"
RUN_DIR="/run/neoretro-companion"
[ ! -L "$BK_DIR" ] && [ ! -L "${BK_DIR%/*}" ] || exit 1
[ -f "$COMP_DIR/nrv_task.sh" ] && [ ! -L "$COMP_DIR/nrv_task.sh" ] && . "$COMP_DIR/nrv_task.sh"
[ -f "$COMP_DIR/i18n.sh" ] && [ ! -L "$COMP_DIR/i18n.sh" ] && . "$COMP_DIR/i18n.sh"

# Fail closed if helper files are missing so confirmation can never evaluate empty==empty (H4).
if [ ! -d "$COMP_DIR" ] || ! command -v nrv_tr >/dev/null 2>&1 || ! command -v nrv_cleanup_legacy_tasks >/dev/null 2>&1; then
    TASK_BEGIN "neoretro_uninst_err" "NeoRetro"
    TASK_ERROR "missing_companion" "NeoRetro Companion is not installed."
    TASK_COMPLETE "NeoRetro Companion is not installed."
    exit 1
fi

_NRV_TASK_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
nrv_cleanup_legacy_tasks "$_NRV_TASK_DIR"

TASK_BEGIN "neoretro_uninstall" "$(nrv_tr uninst_title)"

_l_uninst=$(nrv_tr opt_uninst)
_l_cancel=$(nrv_tr opt_cancel)
if [ -z "$_l_uninst" ] || [ -z "$_l_cancel" ] || [ "$_l_uninst" = "$_l_cancel" ]; then
    TASK_ERROR "invalid_confirm" "Confirmation labels unavailable."
    TASK_COMPLETE "$(nrv_tr cancelled)"
    exit 1
fi
ANS=$(TASK_PROMPT "nrv_uninst" "confirm" "$(nrv_tr uninst_title)" "$(nrv_tr uninst_msg)" "${_l_uninst}|${_l_cancel}" "$_l_cancel") || ANS="$_l_cancel"
if [ "$ANS" != "$_l_uninst" ]; then
    TASK_COMPLETE "$(nrv_tr cancelled)"
    exit 0
fi

if ! nrv_prepare_backups; then
    TASK_ERROR "backup_import_failed" "Cannot safely prepare backup data."
    TASK_COMPLETE "Cannot safely prepare backup data."
    exit 1
fi

RA_SKIPPED=0
if [ -f "$BK_DIR/retroarch_orig.json" ]; then
    TASK_STATUS "$(nrv_tr uninst_ra_rest)"
    RA_ERR=""
    if [ ! -f "$COMP_DIR/retroarch_theme_sync.py" ] || [ -L "$COMP_DIR/retroarch_theme_sync.py" ] || ! command -v python3 >/dev/null 2>&1; then
        RA_ERR=$(nrv_tr uninst_ra_need_py)
    else
        MSG=$(python3 "$COMP_DIR/retroarch_theme_sync.py" --restore 2>&1)
        RC=$?
        if [ "$RC" -ne 0 ]; then
            RA_ERR="$MSG"
        else
            [ -n "$MSG" ] && TASK_STATUS "$MSG"
        fi
    fi

    if [ -n "$RA_ERR" ]; then
        TASK_STATUS "$RA_ERR"
        _l_skip=$(nrv_tr opt_uninst_skip_ra)
        SKIP_PICK=$(TASK_PROMPT "nrv_ra_skip" "choice" "$(nrv_tr uninst_ra_fail)" "$RA_ERR" "${_l_skip}|${_l_cancel}" "$_l_cancel") || SKIP_PICK="$_l_cancel"
        if [ "$SKIP_PICK" != "$_l_skip" ]; then
            TASK_ERROR "retroarch_restore_failed" "$RA_ERR"
            TASK_COMPLETE "$(nrv_tr uninst_ra_cancel)"
            exit 1
        fi
        RA_SKIPPED=1
        TASK_STATUS "$(nrv_tr uninst_ra_skip)"
    fi
fi

TASK_STATUS "$(nrv_tr uninst_stop)"
nrv_stop_coll_daemon
rm -f -- "$RUN_DIR/coll-watch.log"
if [ -d "$RUN_DIR" ] && [ ! -L "$RUN_DIR" ]; then
    rmdir "$RUN_DIR" 2>/dev/null || true
fi

restore_failed() {
    _msg=$(nrv_tr uninst_restore_failed)
    TASK_ERROR "restore_failed" "$_msg"
    TASK_COMPLETE "$_msg"
    exit 1
}

# A failed copy must leave the current artwork and the retry task intact.
restore_artwork() {
    [ ! -L "$1" ] && [ ! -L "$2" ] || restore_failed
    for _src in "$1"/*; do
        [ -f "$_src" ] && [ ! -L "$_src" ] || continue
        _dst="$2/${_src##*/}"
        [ ! -L "$_dst" ] && [ ! -d "$_dst" ] || restore_failed
        case "${1##*/}/${_src##*/}" in
            static_muxlaunch/explore.png|grid_muxlaunch/explore.png)
            [ ! -L "$1/.explore.sha256" ] || restore_failed
            [ -f "$1/.explore.sha256" ] || continue
            [ -f "$_dst" ] || continue
            _live=$(sha256sum <"$_dst") || restore_failed
            _expected=$(cat "$1/.explore.sha256") || restore_failed
            [ "${_live%% *}" = "$_expected" ] || continue
            ;;
        esac
        _tmp=$(mktemp "$2/.nrv-restore.XXXXXX") || restore_failed
        if ! cp -- "$_src" "$_tmp" || ! mv -f -- "$_tmp" "$_dst"; then
            rm -f -- "$_tmp"
            restore_failed
        fi
    done
}

TASK_STATUS "$(nrv_tr uninst_restore)"
if [ -e "$BK_DIR/.generated-art" ] || [ -L "$BK_DIR/.generated-art" ]; then
    [ -f "$COMP_DIR/nrv_state.py" ] && [ ! -L "$COMP_DIR/nrv_state.py" ] && command -v python3 >/dev/null 2>&1 || restore_failed
    python3 "$COMP_DIR/nrv_state.py" cleanup-generated || restore_failed
fi
if [ -e "$BK_DIR/game-box" ] || [ -L "$BK_DIR/game-box" ]; then
    [ -f "$COMP_DIR/nrv_state.py" ] && [ ! -L "$COMP_DIR/nrv_state.py" ] && command -v python3 >/dev/null 2>&1 || restore_failed
    python3 "$COMP_DIR/nrv_state.py" protect-legacy-art || restore_failed
fi
if [ -d "$BK_DIR/themes" ] && [ ! -L "$BK_DIR/themes" ]; then
    for TD in "$BK_DIR/themes"/*; do
        [ -d "$TD" ] && [ ! -L "$TD" ] || continue
        TNAME=$(basename "$TD")
        case "$TNAME" in "NeoRetro Dark"|"NeoRetro-Dark"|"NeoRetro Light"|"NeoRetro-Light") ;; *) continue ;; esac
        [ ! -L "/run/muos/storage/theme/$TNAME" ] || continue
        # Restore retired built-in theme catalogue/Folder/box/<res> aliases (H1) & personalized ports.png
        if [ -d "$TD/catalogue/Folder/box" ] && [ ! -L "$TD/catalogue/Folder/box" ] && [ -d "/run/muos/storage/theme/$TNAME" ] && [ ! -L "/run/muos/storage/theme/$TNAME" ]; then
            for CRD in "$TD/catalogue/Folder/box"/*; do
                [ -d "$CRD" ] && [ ! -L "$CRD" ] || continue
                CRNAME=$(basename "$CRD")
                case "$CRNAME" in ""|"."|".."|*/*) continue ;; esac
                CDST="/run/muos/storage/theme/$TNAME/catalogue/Folder/box/$CRNAME"
                if [ ! -L "$CDST" ] && [ ! -L "/run/muos/storage/theme/$TNAME/catalogue" ]; then
                    mkdir -p -- "$CDST" || restore_failed
                    restore_artwork "$CRD" "$CDST"
                fi
            done
        fi
        for RD in "$TD"/*; do
            [ -d "$RD" ] && [ ! -L "$RD" ] || continue
            RNAME=$(basename "$RD")
            case "$RNAME" in ""|"."|".."|*/*|"catalogue") continue ;; esac
            DST="/run/muos/storage/theme/$TNAME/$RNAME/image"
            if [ -d "$DST" ] && [ ! -L "$DST" ]; then
                restore_artwork "$RD" "$DST"
                if [ -d "$RD/wall" ] && [ ! -L "$RD/wall" ] && [ -d "$DST/wall" ] && [ ! -L "$DST/wall" ]; then
                    restore_artwork "$RD/wall" "$DST/wall"
                fi
                if [ -d "$RD/static_muxlaunch" ] && [ ! -L "$RD/static_muxlaunch" ] && [ -d "$DST/static/muxlaunch" ] && [ ! -L "$DST/static/muxlaunch" ]; then
                    restore_artwork "$RD/static_muxlaunch" "$DST/static/muxlaunch"
                fi
                if [ -d "$RD/grid_muxlaunch" ] && [ ! -L "$RD/grid_muxlaunch" ] && [ -d "$DST/grid/muxlaunch" ] && [ ! -L "$DST/grid/muxlaunch" ]; then
                    restore_artwork "$RD/grid_muxlaunch" "$DST/grid/muxlaunch"
                fi
            fi
        done
    done
fi

if [ -d "$BK_DIR/Folder" ] && [ ! -L "$BK_DIR/Folder" ]; then
    for BD in "$BK_DIR/Folder"/*; do
        [ -d "$BD" ] && [ ! -L "$BD" ] || continue
        BNAME=$(basename "$BD")
        case "$BNAME" in ""|"."|".."|*/*|"grid") continue ;; esac
        DST="/run/muos/storage/info/catalogue/Folder/$BNAME"
        if [ ! -L "$DST" ]; then
            mkdir -p -- "$DST" || restore_failed
            restore_artwork "$BD" "$DST"
        fi
    done
fi

if [ -d "$BK_DIR/game-box" ] && [ ! -L "$BK_DIR/game-box" ]; then
    for SD in "$BK_DIR/game-box"/*; do
        [ -d "$SD" ] && [ ! -L "$SD" ] || continue
        SNAME=$(basename "$SD")
        case "$SNAME" in ""|"."|".."|*/*) continue ;; esac
        DST="/run/muos/storage/info/catalogue/$SNAME/box"
        if [ -d "$DST" ] && [ ! -L "$DST" ]; then
            restore_artwork "$SD" "$DST"
        fi
        for SUB in box_dark box_light box_midnight box_daylight; do
            SD_SUB="$SD/$SUB"
            DST_SUB="/run/muos/storage/info/catalogue/$SNAME/$SUB"
            [ -d "$SD_SUB" ] && [ ! -L "$SD_SUB" ] && [ -d "$DST_SUB" ] && [ ! -L "$DST_SUB" ] || continue
            restore_artwork "$SD_SUB" "$DST_SUB"
        done
    done
fi

if [ -f "$COMP_DIR/carousel_grid_builder.py" ] && [ ! -L "$COMP_DIR/carousel_grid_builder.py" ] && command -v python3 >/dev/null 2>&1; then
    RG_OUT=$(python3 "$COMP_DIR/carousel_grid_builder.py" --restore-grids 2>&1) || restore_failed
    [ -n "$RG_OUT" ] && TASK_STATUS "$RG_OUT"
    NG_OUT=$(python3 "$COMP_DIR/carousel_grid_builder.py" --clean-nogrid 2>&1) || restore_failed
    [ -n "$NG_OUT" ] && TASK_STATUS "$NG_OUT"
    python3 "$COMP_DIR/carousel_grid_builder.py" --wall-only list 2>/dev/null || true
else
    # POSIX shell fallback for list wallpaper/scheme restoration when python3 is absent (L12).
    for _tname in "NeoRetro Dark" "NeoRetro-Dark" "NeoRetro Light" "NeoRetro-Light"; do
        _troot="/run/muos/storage/theme/$_tname"
        [ -d "$_troot" ] && [ ! -L "$_troot" ] || continue
        for _rdir in "$_troot"/*; do
            [ -d "$_rdir" ] && [ ! -L "$_rdir" ] || continue
            [ -f "$_rdir/scheme/muxplore_list.ini" ] && [ ! -L "$_rdir/scheme/muxplore.ini" ] && cp -- "$_rdir/scheme/muxplore_list.ini" "$_rdir/scheme/muxplore.ini" 2>/dev/null || true
            [ -f "$_rdir/image/wall/muxplore_list.png" ] && [ ! -L "$_rdir/image/wall/muxplore.png" ] && cp -- "$_rdir/image/wall/muxplore_list.png" "$_rdir/image/wall/muxplore.png" 2>/dev/null || true
        done
    done
fi

if [ -f "$COMP_DIR/boxart_geometry.py" ] && [ ! -L "$COMP_DIR/boxart_geometry.py" ] && command -v python3 >/dev/null 2>&1; then
    BG_OUT=$(python3 "$COMP_DIR/boxart_geometry.py" --restore 2>&1) || restore_failed
    [ -n "$BG_OUT" ] && TASK_STATUS "$BG_OUT"
else
    # POSIX shell fallback for visual/*.orig and *.absent when python3 is absent (L12).
    for _vk in boxart boxartalign boxartscale boxartpadding boxarthide boxartplaceholder gridmodecontent boxarttransition savescreenshot; do
        _dst="/opt/muos/config/visual/$_vk"
        [ -L "$_dst" ] && continue
        if [ -f "$BK_DIR/$_vk.orig" ] && [ ! -L "$BK_DIR/$_vk.orig" ]; then
            _val=$(cat "$BK_DIR/$_vk.orig" 2>/dev/null || echo "")
            case "$_val" in
                ""|*[!0-9]*) ;;
                *)
                    SET_VAR "config" "visual/$_vk" "$_val" 2>/dev/null || cp -- "$BK_DIR/$_vk.orig" "$_dst" 2>/dev/null || restore_failed
                    ;;
            esac
        elif [ -f "$BK_DIR/$_vk.absent" ] && [ ! -L "$BK_DIR/$_vk.absent" ]; then
            rm -f -- "$_dst" 2>/dev/null || restore_failed
        fi
    done
fi

# Observer shares user_init with Companion. Keep the current switch if it still needs it.
OBSERVER="${COMP_DIR%/*}/muos-observer-push.sh"
if [ -f "$BK_DIR/user_init.orig" ] && [ ! -L "$BK_DIR/user_init.orig" ]; then
    VAL=$(cat "$BK_DIR/user_init.orig")
    case "$VAL" in
        0|1)
            if [ "$VAL" = 1 ] || [ -L "$OBSERVER" ] || [ ! -f "$OBSERVER" ] || [ ! -s "$OBSERVER" ]; then
                SET_VAR "config" "settings/advanced/user_init" "$VAL" 2>/dev/null || { [ ! -L /opt/muos/config/settings/advanced/user_init ] && cp -- "$BK_DIR/user_init.orig" "/opt/muos/config/settings/advanced/user_init" 2>/dev/null || restore_failed; }
            fi
            ;;
    esac
fi

if [ -d "$BK_DIR/rgb-settings" ] && [ ! -L "$BK_DIR/rgb-settings" ]; then
    for RK in bright bright_theme bright_l bright_r bright_f1 bright_f2 bright_m; do
        RF="$BK_DIR/rgb-settings/$RK"
        [ -f "$RF" ] && [ ! -L "$RF" ] || continue
        VAL=$(cat "$RF")
        case "$VAL" in
            ""|*[!0-9]*) ;;
            *)
                SET_VAR "config" "settings/rgb/$RK" "$VAL" 2>/dev/null || { [ ! -L "/opt/muos/config/settings/rgb/$RK" ] && cp -- "$RF" "/opt/muos/config/settings/rgb/$RK" 2>/dev/null || restore_failed; }
                ;;
        esac
    done
    RGB_BIN="${MUOS_RGB_BIN:-/opt/muos/frontend/murgb}"
    case "$RGB_BIN" in
        /opt/muos/*) ;;
        *) RGB_BIN="/opt/muos/frontend/murgb" ;;
    esac
    if [ -x "$RGB_BIN" ]; then
        "$RGB_BIN" restore 2>/dev/null || true
    fi
fi

if command -v UPDATE_BOOTLOGO >/dev/null 2>&1; then
    UPDATE_BOOTLOGO 2>/dev/null || true
fi
if ! nrv_retire_backups; then
    _msg=$(nrv_tr uninst_save_failed)
    TASK_ERROR "backup_archive_failed" "$_msg"
    TASK_COMPLETE "$_msg"
    exit 1
fi
[ -z "$NRV_SAVED_DIR" ] || TASK_STATUS "$(nrv_tr uninst_saved "$NRV_SAVED_DIR")"
rm -f -- /run/muos/storage/init/neoretro-daynight.sh /run/muos/storage/init/neoretro-coll-watch.sh
nrv_mark_frontend_reload
_done_msg=""
if [ "$RA_SKIPPED" = "1" ]; then
    _done_msg=$(nrv_tr uninst_done_skip)
else
    _done_msg=$(nrv_tr uninst_done)
fi
if [ "$COMP_DIR" = "/run/muos/storage/init/neoretro-companion" ] && [ ! -L "$COMP_DIR" ]; then
    rm -rf -- "$COMP_DIR"
fi
nrv_cleanup_hub_tasks "$_NRV_TASK_DIR"
sync
TASK_COMPLETE "$_done_msg"
exit 0
