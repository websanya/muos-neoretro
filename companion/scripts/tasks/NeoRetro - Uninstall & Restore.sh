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
BK_DIR="/run/muos/storage/backup/neoretro-companion"
RUN_DIR="/run/neoretro-companion"

TASK_BEGIN "neoretro_uninstall" "NeoRetro Companion Uninstall"

ANS=$(TASK_PROMPT "nrv_uninst" "confirm" "Uninstall Companion" "Restore your original artwork and settings, and remove NeoRetro Companion?" "Uninstall|Cancel" "Cancel") || ANS="Cancel"
if [ "$ANS" != "Uninstall" ]; then
    TASK_COMPLETE "Cancelled."
    exit 0
fi

RA_SKIPPED=0
if [ -f "$BK_DIR/retroarch_orig.json" ]; then
    TASK_STATUS "Restoring original RetroArch theme settings..."
    RA_ERR=""
    if [ ! -f "$COMP_DIR/retroarch_theme_sync.py" ] || [ -L "$COMP_DIR/retroarch_theme_sync.py" ] || ! command -v python3 >/dev/null 2>&1; then
        RA_ERR="RetroArch restore needs Python and the Companion sync script. Backup kept."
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
        TASK_STATUS "RetroArch restore issue: $RA_ERR"
        SKIP_PICK=$(TASK_PROMPT "nrv_ra_skip" "choice" "RetroArch Restore Failed" "$RA_ERR" "Skip RetroArch & Continue|Cancel" "Cancel") || SKIP_PICK="Cancel"
        if [ "$SKIP_PICK" != "Skip RetroArch & Continue" ]; then
            TASK_ERROR "retroarch_restore_failed" "$RA_ERR"
            TASK_COMPLETE "Uninstall cancelled. RetroArch backup kept."
            exit 1
        fi
        RA_SKIPPED=1
        TASK_STATUS "Skipping RetroArch restore (backup kept); continuing Uninstall..."
    fi
fi

TASK_STATUS "Stopping background daemons..."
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
rm -f -- "$RUN_DIR/coll-watch.pid" "$RUN_DIR/coll-watch.log" /tmp/neoretro-coll-watch.pid \
    /run/muos/storage/init/neoretro-daynight.sh /run/muos/storage/init/neoretro-coll-watch.sh
if [ -d "$RUN_DIR" ] && [ ! -L "$RUN_DIR" ]; then
    rmdir "$RUN_DIR" 2>/dev/null || true
fi

TASK_STATUS "Restoring backed-up theme splashes, Folder art, grid art & settings..."
if [ -d "$BK_DIR/themes" ] && [ ! -L "$BK_DIR/themes" ]; then
    for TD in "$BK_DIR/themes"/*; do
        [ -d "$TD" ] && [ ! -L "$TD" ] || continue
        TNAME=$(basename "$TD")
        case "$TNAME" in ""|"."|".."|*/*) continue ;; esac
        for RD in "$TD"/*; do
            [ -d "$RD" ] && [ ! -L "$RD" ] || continue
            RNAME=$(basename "$RD")
            case "$RNAME" in ""|"."|".."|*/*) continue ;; esac
            DST="/run/muos/storage/theme/$TNAME/$RNAME/image"
            if [ -d "$DST" ] && [ ! -L "$DST" ]; then
                for F in "$RD"/*; do
                    if [ -f "$F" ] && [ ! -L "$F" ]; then
                        cp -- "$F" "$DST/" 2>/dev/null || true
                    fi
                done
                if [ -d "$RD/wall" ] && [ ! -L "$RD/wall" ] && [ -d "$DST/wall" ] && [ ! -L "$DST/wall" ]; then
                    cp -- "$RD/wall"/* "$DST/wall/" 2>/dev/null || true
                fi
                if [ -d "$RD/static_muxlaunch" ] && [ ! -L "$RD/static_muxlaunch" ] && [ -d "$DST/static/muxlaunch" ] && [ ! -L "$DST/static/muxlaunch" ]; then
                    cp -- "$RD/static_muxlaunch"/* "$DST/static/muxlaunch/" 2>/dev/null || true
                fi
                if [ -d "$RD/grid_muxlaunch" ] && [ ! -L "$RD/grid_muxlaunch" ] && [ -d "$DST/grid/muxlaunch" ] && [ ! -L "$DST/grid/muxlaunch" ]; then
                    cp -- "$RD/grid_muxlaunch"/* "$DST/grid/muxlaunch/" 2>/dev/null || true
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
            mkdir -p -- "$DST"
            cp -- "$BD"/* "$DST/" 2>/dev/null || true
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
            cp -- "$SD"/* "$DST/" 2>/dev/null || true
        fi
    done
fi

# Restore user console & game grid art and remove Companion-created grid tiles
if [ -f "$COMP_DIR/carousel_grid_builder.py" ] && [ ! -L "$COMP_DIR/carousel_grid_builder.py" ] && command -v python3 >/dev/null 2>&1; then
    RG_OUT=$(python3 "$COMP_DIR/carousel_grid_builder.py" --restore-grids 2>&1) || true
    [ -n "$RG_OUT" ] && TASK_STATUS "$RG_OUT"
    NG_OUT=$(python3 "$COMP_DIR/carousel_grid_builder.py" --clean-nogrid 2>&1) || true
    [ -n "$NG_OUT" ] && TASK_STATUS "$NG_OUT"
    python3 "$COMP_DIR/carousel_grid_builder.py" --wall-only list 2>/dev/null || true
else
    if [ -d "$BK_DIR/Folder/grid" ] && [ ! -L "$BK_DIR/Folder/grid" ]; then
        DST="/run/muos/storage/info/catalogue/Folder/grid"
        if [ ! -L "$DST" ]; then
            mkdir -p -- "$DST"
            cp -- "$BK_DIR/Folder/grid"/* "$DST/" 2>/dev/null || true
        fi
    fi
    for TN in "NeoRetro Dark" "NeoRetro-Dark" "NeoRetro Light" "NeoRetro-Light" "active"; do
        for RD in "/run/muos/storage/theme/$TN"/*; do
            if [ -f "$RD/image/wall/muxplore_list.png" ] && [ ! -L "$RD/image/wall/muxplore.png" ]; then
                cp -- "$RD/image/wall/muxplore_list.png" "$RD/image/wall/muxplore.png" 2>/dev/null || true
            fi
            if [ -f "$RD/scheme/muxplore_list.ini" ] && [ ! -L "$RD/scheme/muxplore.ini" ]; then
                cp -- "$RD/scheme/muxplore_list.ini" "$RD/scheme/muxplore.ini" 2>/dev/null || true
            fi
        done
    done
fi

# 3-way restore of visual settings (deletes originally absent files, preserves manual user edits)
if [ -f "$COMP_DIR/boxart_geometry.py" ] && [ ! -L "$COMP_DIR/boxart_geometry.py" ] && command -v python3 >/dev/null 2>&1; then
    BG_OUT=$(python3 "$COMP_DIR/boxart_geometry.py" --restore 2>&1) || true
    [ -n "$BG_OUT" ] && TASK_STATUS "$BG_OUT"
else
    for K in boxarttransition savescreenshot gridmodecontent boxart boxartalign boxartscale boxartpadding boxarthide boxartplaceholder; do
        if [ -f "$BK_DIR/$K.orig" ] && [ ! -L "$BK_DIR/$K.orig" ]; then
            VAL=$(cat "$BK_DIR/$K.orig")
            case "$VAL" in
                ""|*[!0-9]*) ;;
                *)
                    if SET_VAR "config" "visual/$K" "$VAL" 2>/dev/null; then
                        rm -f -- "$BK_DIR/$K.orig"
                    elif [ ! -L "/opt/muos/config/visual/$K" ] && cp -f -- "$BK_DIR/$K.orig" "/opt/muos/config/visual/$K" 2>/dev/null; then
                        rm -f -- "$BK_DIR/$K.orig"
                    fi
                    ;;
            esac
        elif [ -f "$BK_DIR/$K.absent" ] && [ ! -L "$BK_DIR/$K.absent" ]; then
            if [ ! -L "/opt/muos/config/visual/$K" ]; then
                rm -f -- "/opt/muos/config/visual/$K" 2>/dev/null || true
            fi
            rm -f -- "$BK_DIR/$K.absent"
        fi
    done
fi

if [ -f "$BK_DIR/user_init.orig" ] && [ ! -L "$BK_DIR/user_init.orig" ]; then
    VAL=$(cat "$BK_DIR/user_init.orig")
    case "$VAL" in
        0|1)
            SET_VAR "config" "settings/advanced/user_init" "$VAL" 2>/dev/null || { [ ! -L /opt/muos/config/settings/advanced/user_init ] && cp -- "$BK_DIR/user_init.orig" "/opt/muos/config/settings/advanced/user_init" 2>/dev/null || true; }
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
                SET_VAR "config" "settings/rgb/$RK" "$VAL" 2>/dev/null || { [ ! -L "/opt/muos/config/settings/rgb/$RK" ] && cp -- "$RF" "/opt/muos/config/settings/rgb/$RK" 2>/dev/null || true; }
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
if [ "$COMP_DIR" = "/run/muos/storage/init/neoretro-companion" ] && [ ! -L "$COMP_DIR" ]; then
    rm -rf -- "$COMP_DIR"
fi
sync
if [ "$RA_SKIPPED" = "1" ]; then
    TASK_COMPLETE "NeoRetro Companion uninstalled (RetroArch restore skipped; backup kept)."
else
    TASK_COMPLETE "NeoRetro Companion uninstalled & backups restored."
fi
exit 0
