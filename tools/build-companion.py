#!/usr/bin/env python3
"""Build & package `NeoRetro-Companion.muxzip` (Archive Manager Ready, Zero-SSH).

Packages safely staged Companion Pack components:
  - task/NeoRetro - Setup & Personalize.sh      (TASK_PROMPT interactive wizard)
  - task/NeoRetro - Explore View Mode.sh        (List / Hybrid / Full Carousel switcher)
  - task/NeoRetro - RetroArch Theme.sh          (Ozone + XMB + RGUI NeoRetro theme sync)
  - task/NeoRetro - Customize Collection.sh     (v1.0 on-device Collection Editor)
  - task/NeoRetro - Toggle Dark & Light.sh      (1-click manual theme/catalogue swap)
  - task/NeoRetro - Frame System Boxart.sh      (optional per-system raw cover framer)
  - task/NeoRetro - Uninstall & Restore.sh      (full backup restoration & cleanup)
  - init/neoretro-daynight.sh                   (disabled until enabled via Setup)
  - init/neoretro-coll-watch.sh                 (disabled until enabled via Setup)
  - init/neoretro-companion/                    (daemons, personalizer, RetroArch sync,
                                                 12 device renders, 5-res templates,
                                                 5-res folder cards, Scrappy/Artie, fonts + OFL)
"""

from __future__ import annotations

import argparse
import json
import shutil
import stat
import sys
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
sys.path.insert(0, str(TOOLS_DIR))

from layout_spec import ALL_RESOLUTIONS, SPECS

COMP_SRC = REPO_ROOT / "companion"
DEVICES_SRC = REPO_ROOT / "assets/devices"
CONSOLES_SRC = REPO_ROOT / "assets/consoles"
FONTS_SRC = REPO_ROOT / "fonts"


# ---------------------------------------------------------------------------
# Shell Scripts Bundled Inside NeoRetro-Companion.muxzip
# ---------------------------------------------------------------------------
DAYNIGHT_SH = r'''#!/bin/sh
# NeoRetro Circadian Day/Night + Night Stealth RGB + Andromeda Warmth Sync
# Safe by default: does nothing unless ENABLE_DAYNIGHT=1 in config.env or called with --force-mode.
# shellcheck disable=SC1091

umask 022

. /opt/muos/script/var/func.sh 2>/dev/null || true

COMP_DIR="/run/muos/storage/init/neoretro-companion"
CFG="$COMP_DIR/config.env"

ENABLE_DAYNIGHT=0
DAY_START=7
NIGHT_START=20
STEALTH_START=23
STEALTH_END=7
NIGHT_RGB_MODE="stealth"
STEALTH_BRI=18
DARK_BRI=45
LIGHT_BRI=95
WARMTH_SYNC=0
NIGHT_COLOUR_TEMP=-24
THEME_DARK="NeoRetro Dark"
THEME_LIGHT="NeoRetro Light"
DARK_ALT="Dark"
LIGHT_ALT="Light"
EXPLORE_MODE="list"
ENABLE_RA_THEME=0

load_cfg() {
    [ -f "$1" ] && [ ! -L "$1" ] || return 0
    while IFS='=' read -r _k _v; do
        case "$_k" in ""|\#*) continue ;; esac
        _v=${_v%\"}; _v=${_v#\"}; _v=${_v%\'}; _v=${_v#\'}
        case "$_k" in
            ENABLE_DAYNIGHT)   case "$_v" in 0|1) ENABLE_DAYNIGHT="$_v" ;; esac ;;
            DAY_START)         case "$_v" in ""|*[!0-9]*) ;; *) DAY_START="$_v" ;; esac ;;
            NIGHT_START)       case "$_v" in ""|*[!0-9]*) ;; *) NIGHT_START="$_v" ;; esac ;;
            STEALTH_START)     case "$_v" in ""|*[!0-9]*) ;; *) STEALTH_START="$_v" ;; esac ;;
            STEALTH_END)       case "$_v" in ""|*[!0-9]*) ;; *) STEALTH_END="$_v" ;; esac ;;
            NIGHT_RGB_MODE)    case "$_v" in stealth|off|theme) NIGHT_RGB_MODE="$_v" ;; esac ;;
            STEALTH_BRI)       case "$_v" in ""|*[!0-9]*) ;; *) STEALTH_BRI="$_v" ;; esac ;;
            DARK_BRI)          case "$_v" in ""|*[!0-9]*) ;; *) DARK_BRI="$_v" ;; esac ;;
            LIGHT_BRI)         case "$_v" in ""|*[!0-9]*) ;; *) LIGHT_BRI="$_v" ;; esac ;;
            WARMTH_SYNC)       case "$_v" in 0|1) WARMTH_SYNC="$_v" ;; esac ;;
            NIGHT_COLOUR_TEMP) case "$_v" in -[0-9]*|[0-9]*) case "${_v#-}" in ""|*[!0-9]*) ;; *) NIGHT_COLOUR_TEMP="$_v" ;; esac ;; esac ;;
            THEME_DARK)        case "$_v" in ""|*/*|*..*|*[!A-Za-z0-9._\ -]*) ;; *) THEME_DARK="$_v" ;; esac ;;
            THEME_LIGHT)       case "$_v" in ""|*/*|*..*|*[!A-Za-z0-9._\ -]*) ;; *) THEME_LIGHT="$_v" ;; esac ;;
            DARK_ALT)          case "$_v" in ""|*/*|*..*|*[!A-Za-z0-9_-]*) ;; *) DARK_ALT="$_v" ;; esac ;;
            LIGHT_ALT)         case "$_v" in ""|*/*|*..*|*[!A-Za-z0-9_-]*) ;; *) LIGHT_ALT="$_v" ;; esac ;;
            EXPLORE_MODE)      case "$_v" in list|hybrid|carousel) EXPLORE_MODE="$_v" ;; esac ;;
            ENABLE_RA_THEME)   case "$_v" in 0|1) ENABLE_RA_THEME="$_v" ;; esac ;;
        esac
    done < "$1"
}

load_cfg "$COMP_DIR/config.env.default"
load_cfg "$CFG"

FORCE_MODE="${1:-}"
if [ -z "$FORCE_MODE" ] && [ "$ENABLE_DAYNIGHT" != "1" ]; then
    exit 0
fi

THEME_DIR="/run/muos/storage/theme"
DARK_NAME="$THEME_DARK"
LIGHT_NAME="$THEME_LIGHT"

if [ ! -d "$THEME_DIR/$DARK_NAME" ] || [ ! -d "$THEME_DIR/$LIGHT_NAME" ]; then
    exit 0
fi

HOUR=$(date +%H | sed 's/^0//')
[ -z "$HOUR" ] && HOUR=12

if [ "$FORCE_MODE" = "light" ]; then
    TARGET_MODE="light"
elif [ "$FORCE_MODE" = "dark" ]; then
    TARGET_MODE="dark"
elif [ "$HOUR" -ge "$DAY_START" ] && [ "$HOUR" -lt "$NIGHT_START" ]; then
    TARGET_MODE="light"
else
    TARGET_MODE="dark"
fi

if [ "$TARGET_MODE" = "light" ]; then
    TARGET_THEME="$LIGHT_NAME"
    TARGET_ALT="$LIGHT_ALT"
    SRC_BOX="box_light"
    SRC_LEGACY="box_daylight"
    ALT_BOX="box_dark"
    ALT_LEGACY="box_midnight"
    SRC_GRID="grid_light"
else
    TARGET_THEME="$DARK_NAME"
    TARGET_ALT="$DARK_ALT"
    SRC_BOX="box_dark"
    SRC_LEGACY="box_midnight"
    ALT_BOX="box_light"
    ALT_LEGACY="box_daylight"
    SRC_GRID="grid_dark"
fi

# Preserve chosen accent variant (e.g. Dark_Cyan / Light_Jade) inside theme active.txt
if [ -f "$THEME_DIR/$TARGET_THEME/alternate/$TARGET_ALT.ini" ] && [ ! -L "$THEME_DIR/$TARGET_THEME/active.txt" ]; then
    printf "%s\n" "$TARGET_ALT" > "$THEME_DIR/$TARGET_THEME/active.txt" 2>/dev/null || true
fi

CUR_THEME=$(cat /opt/muos/config/theme/active 2>/dev/null || true)
CAT_STAMP="$COMP_DIR/.cat_mode"
LAST_CAT=$(cat "$CAT_STAMP" 2>/dev/null || true)

if [ "$CUR_THEME" != "$TARGET_THEME" ] && [ ! -L /opt/muos/config/theme/active ]; then
    printf "%s" "$TARGET_THEME" > /opt/muos/config/theme/active
fi

# Sync catalogue boxart whenever theme OR tracked catalogue mode differs
# (supports standard box_dark/box_light AND legacy box_midnight/box_daylight, non-destructively!)
if [ "$CUR_THEME" != "$TARGET_THEME" ] || [ "$LAST_CAT" != "$TARGET_MODE" ]; then
    CAT_ROOT="/run/muos/storage/info/catalogue"
    for SYS_D in "$CAT_ROOT"/*; do
        [ -d "$SYS_D" ] && [ ! -L "$SYS_D" ] || continue
        SRC_DIR=""
        if [ -d "$SYS_D/$SRC_BOX" ] && [ ! -L "$SYS_D/$SRC_BOX" ]; then
            SRC_DIR="$SYS_D/$SRC_BOX"
        elif [ -d "$SYS_D/$SRC_LEGACY" ] && [ ! -L "$SYS_D/$SRC_LEGACY" ]; then
            SRC_DIR="$SYS_D/$SRC_LEGACY"
        else
            continue
        fi
        # Preserve current active box/ into ALT_BOX once if no mirror exists yet
        if [ -d "$SYS_D/box" ] && [ ! -L "$SYS_D/box" ] && [ ! -d "$SYS_D/$ALT_BOX" ] && [ ! -d "$SYS_D/$ALT_LEGACY" ]; then
            mkdir -p -- "$SYS_D/$ALT_BOX" 2>/dev/null || true
            cp -rf -- "$SYS_D/box/." "$SYS_D/$ALT_BOX/" 2>/dev/null || true
        fi
        mkdir -p -- "$SYS_D/box" 2>/dev/null || true
        # Non-destructive overlay preserves any freshly scraped raw covers not yet mirrored
        cp -rf -- "$SRC_DIR/." "$SYS_D/box/" 2>/dev/null || true
    done
    # Also sync Direction A v3 carousel grid art (grid_dark / grid_light -> grid)
    for SYS_D in "$CAT_ROOT"/*; do
        [ -d "$SYS_D/$SRC_GRID" ] && [ ! -L "$SYS_D/$SRC_GRID" ] || continue
        mkdir -p -- "$SYS_D/grid" 2>/dev/null || true
        cp -rf -- "$SYS_D/$SRC_GRID/." "$SYS_D/grid/" 2>/dev/null || true
    done
    if [ ! -L "$CAT_STAMP" ]; then
        printf "%s" "$TARGET_MODE" > "$CAT_STAMP" 2>/dev/null || true
    fi
fi

# Keep muxplore wallpaper and scheme aligned with active EXPLORE_MODE (list / hybrid / carousel)
case "$EXPLORE_MODE" in
    hybrid|carousel) _NR_LAYOUT="carousel" ;;
    *)               _NR_LAYOUT="list" ;;
esac
if [ -f "$COMP_DIR/carousel_grid_builder.py" ] && [ ! -L "$COMP_DIR/carousel_grid_builder.py" ] && command -v python3 >/dev/null 2>&1; then
    python3 "$COMP_DIR/carousel_grid_builder.py" --wall-only "$_NR_LAYOUT" 2>/dev/null || true
else
    for _RES_D in "$THEME_DIR/$TARGET_THEME"/*; do
        if [ -f "$_RES_D/image/wall/muxplore_${_NR_LAYOUT}.png" ] && [ ! -L "$_RES_D/image/wall/muxplore.png" ]; then
            cp -- "$_RES_D/image/wall/muxplore_${_NR_LAYOUT}.png" "$_RES_D/image/wall/muxplore.png" 2>/dev/null || true
            touch -- "$_RES_D/image/wall/muxplore.png" 2>/dev/null || true
        fi
        if [ -f "$_RES_D/scheme/muxplore_${_NR_LAYOUT}.ini" ] && [ ! -L "$_RES_D/scheme/muxplore.ini" ]; then
            cp -- "$_RES_D/scheme/muxplore_${_NR_LAYOUT}.ini" "$_RES_D/scheme/muxplore.ini" 2>/dev/null || true
            touch -- "$_RES_D/scheme/muxplore.ini" 2>/dev/null || true
        fi
    done
fi

# Night Stealth & Day/Night Persistent RGB
# Only runs on devices with RGB LEDs; respects user Off (mode=0) and External RGB modes!
LED_CAP=$(GET_VAR "device" "led/rgb" 2>/dev/null || cat /opt/muos/device/config/led/rgb 2>/dev/null || echo 0)
RGB_MODE=$(GET_VAR "config" "settings/rgb/mode" 2>/dev/null || cat /opt/muos/config/settings/rgb/mode 2>/dev/null || echo 1)
RGB_BIN="${MUOS_RGB_BIN:-/opt/muos/frontend/murgb}"
case "$RGB_BIN" in
    /opt/muos/*) ;;
    *) RGB_BIN="/opt/muos/frontend/murgb" ;;
esac
if [ "${LED_CAP:-0}" = "1" ] && [ "${RGB_MODE:-1}" != "0" ] && ! RGB_EXTERNAL 2>/dev/null && [ -x "$RGB_BIN" ]; then
    IN_STEALTH=0
    if [ "$STEALTH_START" -gt "$STEALTH_END" ]; then
        if [ "$HOUR" -ge "$STEALTH_START" ] || [ "$HOUR" -lt "$STEALTH_END" ]; then
            IN_STEALTH=1
        fi
    else
        if [ "$HOUR" -ge "$STEALTH_START" ] && [ "$HOUR" -lt "$STEALTH_END" ]; then
            IN_STEALTH=1
        fi
    fi

    if [ "$TARGET_MODE" = "dark" ] && [ "$IN_STEALTH" = "1" ] && [ "$NIGHT_RGB_MODE" != "theme" ]; then
        if [ "$NIGHT_RGB_MODE" = "off" ]; then
            TARGET_BRI=0
        else
            TARGET_BRI="$STEALTH_BRI"
        fi
    elif [ "$TARGET_MODE" = "dark" ]; then
        TARGET_BRI="$DARK_BRI"
    else
        TARGET_BRI="$LIGHT_BRI"
    fi

    # Back up user's original persistent RGB brightness settings once for clean Uninstall
    RGB_BK="/run/muos/storage/backup/neoretro-companion/rgb-settings"
    if [ ! -d "$RGB_BK" ] && [ -d /opt/muos/config/settings/rgb ]; then
        mkdir -p -- "$RGB_BK" 2>/dev/null || true
        for RK in bright bright_theme bright_l bright_r bright_f1 bright_f2 bright_m; do
            if [ -f "/opt/muos/config/settings/rgb/$RK" ] && [ ! -L "/opt/muos/config/settings/rgb/$RK" ]; then
                cp -- "/opt/muos/config/settings/rgb/$RK" "$RGB_BK/$RK" 2>/dev/null || true
            fi
        done
    fi

    # Persist brightness into muOS varstore + settings/rgb so `murgb restore` (on game exit / wake / frontend restart)
    # NEVER resets sticks back to blinding 255 during night hours!
    for RK in bright bright_theme bright_l bright_r bright_f1 bright_f2 bright_m; do
        if [ -f "/opt/muos/config/settings/rgb/$RK" ]; then
            SET_VAR "config" "settings/rgb/$RK" "$TARGET_BRI" 2>/dev/null || true
        fi
    done
    if [ -d "$THEME_DIR/$TARGET_THEME/rgb" ] && [ ! -L "$THEME_DIR/$TARGET_THEME/rgb/bright" ]; then
        printf "%s" "$TARGET_BRI" > "$THEME_DIR/$TARGET_THEME/rgb/bright" 2>/dev/null || true
    fi

    # Match RGB tint to the selected accent variant
    case "$TARGET_ALT" in
        Dark_Cyan)    RGB_R=72;  RGB_G=220; RGB_B=205 ;;
        Dark_Amber)   RGB_R=240; RGB_G=185; RGB_B=88  ;;
        Light_Jade)   RGB_R=70;  RGB_G=198; RGB_B=168 ;;
        Light_Cobalt) RGB_R=100; RGB_G=155; RGB_B=225 ;;
        Light*)       RGB_R=255; RGB_G=176; RGB_B=79  ;;
        *)            RGB_R=255; RGB_G=92;  RGB_B=130 ;;
    esac

    # Apply immediately to hardware LEDs
    if [ "$TARGET_BRI" = "0" ]; then
        "$RGB_BIN" off 2>/dev/null || "$RGB_BIN" -b AUTO 1 0 0 0 0 0 0 0 2>/dev/null || true
    else
        "$RGB_BIN" -b AUTO 1 "$TARGET_BRI" "$RGB_R" "$RGB_G" "$RGB_B" "$RGB_R" "$RGB_G" "$RGB_B" 2>/dev/null || true
    fi
fi

# Optional muOS Andromeda Day/Night Screen Warmth Sync
if [ "$WARMTH_SYNC" = "1" ]; then
    DN_CFG="/opt/muos/config/settings/general/colour"
    if [ -f "$DN_CFG" ] && [ ! -L "$DN_CFG" ]; then
        if [ "$TARGET_MODE" = "dark" ]; then
            printf "%s" "$NIGHT_COLOUR_TEMP" > "$DN_CFG" 2>/dev/null || true
        else
            printf "0" > "$DN_CFG" 2>/dev/null || true
        fi
    fi
fi

# Optional RetroArch Theme Sync (Ozone + XMB + RGUI) matching active mode & accent
if [ "$ENABLE_RA_THEME" = "1" ] && [ -f "$COMP_DIR/retroarch_theme_sync.py" ] && command -v python3 >/dev/null 2>&1; then
    python3 "$COMP_DIR/retroarch_theme_sync.py" --apply --mode "$TARGET_MODE" --accent "$TARGET_ALT" --driver keep >/dev/null 2>&1 || true
fi
'''

COLL_WATCH_SH = r'''#!/bin/sh
# NeoRetro Live Collection Artwork Watcher (0.0% idle CPU via kernel inotify)
# Safe by default: does nothing unless ENABLE_COLL_DAEMON=1 in config.env.

umask 022

COMP_DIR="/run/muos/storage/init/neoretro-companion"
CFG="$COMP_DIR/config.env"
RUN_DIR="/run/neoretro-companion"
PID_FILE="$RUN_DIR/coll-watch.pid"
LOG_FILE="$RUN_DIR/coll-watch.log"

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
'''

TASK_SETUP_SH = r'''#!/bin/sh
# HELP: NeoRetro Companion Setup, Hardware Personalizer & Options
# ICON: custom
# EXECUTION_MODE: progress
# CAN_CANCEL: 1
# PROTOCOL_VERSION: 1
# shellcheck disable=SC1091

umask 022

. /opt/muos/script/var/config.sh 2>/dev/null || true
. /opt/muos/script/var/theme.sh 2>/dev/null || true
. /opt/muos/script/var/ui.sh 2>/dev/null || true

COMP_DIR="/run/muos/storage/init/neoretro-companion"
CFG="$COMP_DIR/config.env"
BK_DIR="/run/muos/storage/backup/neoretro-companion"
RUN_DIR="/run/neoretro-companion"
mkdir -p -- "$BK_DIR"

CFG_TMP=""
cleanup_tmp() {
    [ -n "$CFG_TMP" ] && rm -f -- "$CFG_TMP"
}
trap cleanup_tmp EXIT INT TERM

stop_coll_daemon() {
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
    rm -f -- "$RUN_DIR/coll-watch.pid" /tmp/neoretro-coll-watch.pid
}

TASK_BEGIN "neoretro_setup" "NeoRetro Companion Setup"

if ! command -v python3 >/dev/null 2>&1 || ! command -v magick >/dev/null 2>&1; then
    TASK_ERROR "missing_deps" "python3 or ImageMagick (magick) not found on this muOS build."
    TASK_COMPLETE "Setup aborted"
    exit 1
fi

HW_JSON=$(python3 "$COMP_DIR/device_personalizer.py" --probe 2>/dev/null)
DEV_NAME=$(printf "%s" "$HW_JSON" | python3 -c "import sys,json; print(json.load(sys.stdin).get('display','muOS Handheld'))" 2>/dev/null || echo "muOS Handheld")
HAS_RGB=$(printf "%s" "$HW_JSON" | python3 -c "import sys,json; print(1 if json.load(sys.stdin).get('has_rgb') else 0)" 2>/dev/null || echo 0)
RES_STR=$(printf "%s" "$HW_JSON" | python3 -c "import sys,json; print(json.load(sys.stdin).get('res','640x480'))" 2>/dev/null || echo "640x480")

TASK_STATUS "Detected: $DEV_NAME ($RES_STR)"

DAY_START=7
NIGHT_START=20
NIGHT_RGB_MODE="stealth"
WARMTH_SYNC=0
DARK_ALT="Dark"
LIGHT_ALT="Light"
EXPLORE_MODE="list"
ENABLE_RA_THEME=0

load_cfg() {
    [ -f "$1" ] && [ ! -L "$1" ] || return 0
    while IFS='=' read -r _k _v; do
        case "$_k" in ""|\#*) continue ;; esac
        _v=${_v%\"}; _v=${_v#\"}; _v=${_v%\'}; _v=${_v#\'}
        case "$_k" in
            DAY_START)       case "$_v" in ""|*[!0-9]*) ;; *) DAY_START="$_v" ;; esac ;;
            NIGHT_START)     case "$_v" in ""|*[!0-9]*) ;; *) NIGHT_START="$_v" ;; esac ;;
            NIGHT_RGB_MODE)  case "$_v" in stealth|off|theme) NIGHT_RGB_MODE="$_v" ;; esac ;;
            WARMTH_SYNC)     case "$_v" in 0|1) WARMTH_SYNC="$_v" ;; esac ;;
            DARK_ALT)        case "$_v" in ""|*/*|*..*|*[!A-Za-z0-9_-]*) ;; *) DARK_ALT="$_v" ;; esac ;;
            LIGHT_ALT)       case "$_v" in ""|*/*|*..*|*[!A-Za-z0-9_-]*) ;; *) LIGHT_ALT="$_v" ;; esac ;;
            EXPLORE_MODE)    case "$_v" in list|hybrid|carousel) EXPLORE_MODE="$_v" ;; esac ;;
            ENABLE_RA_THEME) case "$_v" in 0|1) ENABLE_RA_THEME="$_v" ;; esac ;;
        esac
    done < "$1"
}

# Load any previous Companion configuration as baseline
load_cfg "$COMP_DIR/config.env.default"
load_cfg "$CFG"

DO_PERSONALIZE=0
DO_FOLDERS=0
DO_COLL=0
DO_DAYNIGHT=0
DO_VISUAL=0
DO_SCRAPPY=0
DO_RA_THEME="$ENABLE_RA_THEME"
RA_DRIVER="keep"

HAS_BOTH_THEMES=0
if [ -d "/run/muos/storage/theme/NeoRetro Dark" ] && [ -d "/run/muos/storage/theme/NeoRetro Light" ]; then
    HAS_BOTH_THEMES=1
fi

MODE_PICK=$(TASK_PROMPT "nrv_mode" "choice" "NeoRetro Companion Profile" "Detected $DEV_NAME ($RES_STR). Choose setup profile (re-run anytime to change):" "Lite (Art Only, No Daemons)|Full (All Modules)|Custom (Pick Modules)|Cancel" "Full (All Modules)") || { TASK_COMPLETE "Cancelled"; exit 0; }

case "$MODE_PICK" in
    "Cancel"|"")
        TASK_COMPLETE "Cancelled"
        exit 0
        ;;
    "Lite (Art Only, No Daemons)")
        DO_PERSONALIZE=1
        DO_FOLDERS=1
        DO_COLL=0
        DO_DAYNIGHT=0
        DO_VISUAL=0
        DO_SCRAPPY=0
        DO_RA_THEME=0
        ;;
    "Full (All Modules)")
        DO_PERSONALIZE=1
        DO_FOLDERS=1
        DO_COLL=1
        DO_DAYNIGHT="$HAS_BOTH_THEMES"
        DO_VISUAL=1
        DO_SCRAPPY=1
        DO_RA_THEME=1
        RA_DRIVER="keep"
        ;;
    "Custom (Pick Modules)")
        ANS=$(TASK_PROMPT "nrv_pers" "confirm" "1/7 Device Personalizer" "Personalize bootlogo, splashes, Explore icon & PortMaster card for $DEV_NAME?" "Yes|No" "Yes") || { TASK_COMPLETE "Cancelled"; exit 0; }
        [ "$ANS" = "Yes" ] && DO_PERSONALIZE=1

        ANS=$(TASK_PROMPT "nrv_fold" "confirm" "2/7 Smart Folder Art" "Install 33+ NeoRetro console cards matched to your ROM folders via core.cfg (with backup)?" "Yes|No" "Yes") || { TASK_COMPLETE "Cancelled"; exit 0; }
        [ "$ANS" = "Yes" ] && DO_FOLDERS=1

        ANS=$(TASK_PROMPT "nrv_coll" "confirm" "3/7 Live Collection Daemon" "Enable kernel inotify watcher to auto-build 1-4 tile Collection covers (0% idle CPU, pauses in-game)?" "Yes|No" "Yes") || { TASK_COMPLETE "Cancelled"; exit 0; }
        [ "$ANS" = "Yes" ] && DO_COLL=1

        if [ "$HAS_BOTH_THEMES" = "1" ]; then
            while :; do
                SCHED_PICK=$(TASK_PROMPT "nrv_dn" "choice" "4/7 Day & Night Switching" "Choose Day/Night schedule (or Manual Only to keep Toggle task with no boot script):" "Standard (07:00-20:00)|More Schedules...|Manual Only (No Daemon)|Off" "Standard (07:00-20:00)") || { TASK_COMPLETE "Cancelled"; exit 0; }
                case "$SCHED_PICK" in
                    "Standard (07:00-20:00)") DO_DAYNIGHT=1; DAY_START=7; NIGHT_START=20; break ;;
                    "More Schedules...")
                        SUB_SCHED=$(TASK_PROMPT "nrv_dn_more" "choice" "4/7 Day & Night Schedule" "Choose Day/Night hours:" "Early (06:00-19:00)|Late (08:00-21:00)|Standard (07:00-20:00)|Back" "Early (06:00-19:00)") || SUB_SCHED="Back"
                        case "$SUB_SCHED" in
                            "Early (06:00-19:00)")    DO_DAYNIGHT=1; DAY_START=6; NIGHT_START=19; break ;;
                            "Late (08:00-21:00)")     DO_DAYNIGHT=1; DAY_START=8; NIGHT_START=21; break ;;
                            "Standard (07:00-20:00)") DO_DAYNIGHT=1; DAY_START=7; NIGHT_START=20; break ;;
                            *) continue ;;
                        esac
                        ;;
                    "Manual Only (No Daemon)") DO_DAYNIGHT=0; break ;;
                    *) SCHED_PICK="Off"; DO_DAYNIGHT=0; break ;;
                esac
            done

            if [ "$SCHED_PICK" != "Off" ]; then
                ALT_PICK=$(TASK_PROMPT "nrv_alt" "choice" "Accent Pair" "Choose Dark / Light accent pair used when switching:" "Rose / Terracotta (Default)|Cyan / Jade|Amber / Cobalt|Cancel" "Rose / Terracotta (Default)") || { TASK_COMPLETE "Cancelled"; exit 0; }
                case "$ALT_PICK" in
                    "Cancel"|"")      TASK_COMPLETE "Cancelled"; exit 0 ;;
                    "Cyan / Jade")    DARK_ALT="Dark_Cyan";  LIGHT_ALT="Light_Jade" ;;
                    "Amber / Cobalt") DARK_ALT="Dark_Amber"; LIGHT_ALT="Light_Cobalt" ;;
                    *)                DARK_ALT="Dark";       LIGHT_ALT="Light" ;;
                esac

                if [ "$HAS_RGB" = "1" ]; then
                    RGB_PICK=$(TASK_PROMPT "nrv_rgb" "choice" "Night Stick LEDs" "RGB stick brightness during quiet night hours (23:00-07:00). Automatically yields to RGB Suite External mode:" "Dim 7% Glow|Turn LEDs Off|Keep Theme / External RGB|Cancel" "Dim 7% Glow") || { TASK_COMPLETE "Cancelled"; exit 0; }
                    case "$RGB_PICK" in
                        "Cancel"|"")                 TASK_COMPLETE "Cancelled"; exit 0 ;;
                        "Turn LEDs Off")             NIGHT_RGB_MODE="off" ;;
                        "Keep Theme / External RGB") NIGHT_RGB_MODE="theme" ;;
                        *)                           NIGHT_RGB_MODE="stealth" ;;
                    esac
                fi

                if [ "$DO_DAYNIGHT" = "1" ]; then
                    ANS=$(TASK_PROMPT "nrv_warm" "confirm" "Night Screen Warmth" "Sync muOS screen colour warmth filter automatically at night?" "Yes|No" "No") || ANS="No"
                    if [ "$ANS" = "Yes" ]; then WARMTH_SYNC=1; else WARMTH_SYNC=0; fi
                fi
            fi
        fi

        EXTRA_PICK=$(TASK_PROMPT "nrv_ext" "choice" "5/7 Visual Polish & Templates" "Apply instant boxart transitions (13) / clean History, and stage Scrappy XML + Artie masks?" "Both (Polish + Templates)|Visual Polish Only|Scraper Templates Only|None" "Both (Polish + Templates)") || { TASK_COMPLETE "Cancelled"; exit 0; }
        case "$EXTRA_PICK" in
            "Both (Polish + Templates)") DO_VISUAL=1; DO_SCRAPPY=1 ;;
            "Visual Polish Only")        DO_VISUAL=1; DO_SCRAPPY=0 ;;
            "Scraper Templates Only")    DO_VISUAL=0; DO_SCRAPPY=1 ;;
            *)                           DO_VISUAL=0; DO_SCRAPPY=0 ;;
        esac

        EXP_PICK=$(TASK_PROMPT "nrv_exp" "choice" "6/7 Explore View Mode" "Choose how Explore displays consoles & games (changeable anytime via Explore View Mode task):" "List (Classic Dual-Pane)|Hybrid (Consoles Carousel + Games List)|Full Carousel (Consoles + Games)|Cancel" "List (Classic Dual-Pane)") || { TASK_COMPLETE "Cancelled"; exit 0; }
        case "$EXP_PICK" in
            "Cancel"|"")                             TASK_COMPLETE "Cancelled"; exit 0 ;;
            "Hybrid (Consoles Carousel + Games List)") EXPLORE_MODE="hybrid" ;;
            "Full Carousel (Consoles + Games)")        EXPLORE_MODE="carousel" ;;
            *)                                         EXPLORE_MODE="list" ;;
        esac

        while :; do
            RA_PICK=$(TASK_PROMPT "nrv_ra" "choice" "7/7 RetroArch Theme Sync" "Style RetroArch (Ozone + XMB + RGUI) in NeoRetro Dark/Light & IBM Plex Sans (reversible):" "All 3 Drivers (Keep Current)|Choose Specific Driver...|Off" "All 3 Drivers (Keep Current)") || { DO_RA_THEME=0; RA_DRIVER="keep"; break; }
            case "$RA_PICK" in
                "All 3 Drivers (Keep Current)") DO_RA_THEME=1; RA_DRIVER="keep"; break ;;
                "Choose Specific Driver...")
                    RA_DRV_PICK=$(TASK_PROMPT "nrv_ra_drv" "choice" "7/7 RetroArch Driver" "Switch RetroArch menu_driver and apply NeoRetro theme:" "Ozone|XMB|RGUI|Back" "Ozone") || RA_DRV_PICK="Back"
                    case "$RA_DRV_PICK" in
                        "Ozone") DO_RA_THEME=1; RA_DRIVER="ozone"; break ;;
                        "XMB")   DO_RA_THEME=1; RA_DRIVER="xmb";   break ;;
                        "RGUI")  DO_RA_THEME=1; RA_DRIVER="rgui";  break ;;
                        *) continue ;;
                    esac
                    ;;
                *) DO_RA_THEME=0; RA_DRIVER="keep"; break ;;
            esac
        done
        ;;
esac

if [ ! -L "$CFG" ]; then
    CFG_TMP=$(mktemp "$COMP_DIR/.config.env.XXXXXX")
    cat > "$CFG_TMP" <<EOF
ENABLE_COLL_DAEMON=$DO_COLL
ENABLE_DAYNIGHT=$DO_DAYNIGHT
DAY_START=$DAY_START
NIGHT_START=$NIGHT_START
STEALTH_START=23
STEALTH_END=7
NIGHT_RGB_MODE="$NIGHT_RGB_MODE"
STEALTH_BRI=18
DARK_BRI=45
LIGHT_BRI=95
WARMTH_SYNC=$WARMTH_SYNC
THEME_DARK="NeoRetro Dark"
THEME_LIGHT="NeoRetro Light"
DARK_ALT="$DARK_ALT"
LIGHT_ALT="$LIGHT_ALT"
EXPLORE_MODE="$EXPLORE_MODE"
ENABLE_RA_THEME=$DO_RA_THEME
EOF
    mv -f -- "$CFG_TMP" "$CFG"
    CFG_TMP=""
fi

UI_FILE="/opt/muos/config/settings/advanced/user_init"
if [ "$DO_COLL" = "1" ] || [ "$DO_DAYNIGHT" = "1" ]; then
    if [ -f "$UI_FILE" ] && [ ! -L "$UI_FILE" ]; then
        if [ ! -f "$BK_DIR/user_init.orig" ]; then
            cp -- "$UI_FILE" "$BK_DIR/user_init.orig"
        fi
        SET_VAR "config" "settings/advanced/user_init" "1" 2>/dev/null || printf "1" > "$UI_FILE"
    fi
else
    # Switching to Lite / no-daemon mode: stop watcher and restore original user_init if backed up
    stop_coll_daemon
    if [ -f "$BK_DIR/user_init.orig" ] && [ ! -L "$BK_DIR/user_init.orig" ]; then
        ORIG_UI=$(cat "$BK_DIR/user_init.orig")
        case "$ORIG_UI" in
            0|1)
                SET_VAR "config" "settings/advanced/user_init" "$ORIG_UI" 2>/dev/null || { [ ! -L "$UI_FILE" ] && cp -- "$BK_DIR/user_init.orig" "$UI_FILE" 2>/dev/null || true; }
                ;;
        esac
    fi
fi

if [ "$DO_COLL" = "0" ]; then
    stop_coll_daemon
fi

if [ "$DO_FOLDERS" = "1" ]; then
    TASK_STATUS "Matching console Folder art to your ROM folders..."
    python3 "$COMP_DIR/smart_folder_matcher.py"
fi

# NeoRetro cards are full-screen overlays; stock muOS box art (Front, Bottom Right,
# 15% padding) draws them 15px left and 53px up, so line the settings up once
if [ "$DO_FOLDERS" = "1" ] || [ "$DO_COLL" = "1" ] || [ "$DO_SCRAPPY" = "1" ]; then
    TASK_STATUS "Lining up box art with NeoRetro cards..."
    if [ -f "$COMP_DIR/boxart_geometry.py" ]; then
        python3 -u "$COMP_DIR/boxart_geometry.py" --apply | while IFS= read -r LINE; do
            [ -n "$LINE" ] && TASK_STATUS "$LINE"
        done
    fi
fi

if [ "$EXPLORE_MODE" != "list" ] || [ -f "$BK_DIR/gridmodecontent.orig" ]; then
    TASK_STATUS "Applying Explore View Mode ($EXPLORE_MODE)..."
    python3 -u "$COMP_DIR/carousel_grid_builder.py" --mode "$EXPLORE_MODE" | while IFS= read -r LINE; do
        [ -n "$LINE" ] && TASK_STATUS "$LINE"
    done
fi

if [ "$DO_PERSONALIZE" = "1" ]; then
    TASK_STATUS "Personalizing splashes, Explore icon & PortMaster for $DEV_NAME..."
    python3 "$COMP_DIR/device_personalizer.py" --apply
    if command -v UPDATE_BOOTLOGO >/dev/null 2>&1; then
        UPDATE_BOOTLOGO 2>/dev/null || true
    fi
fi

if [ "$DO_VISUAL" = "1" ]; then
    TASK_STATUS "Applying instant boxart & clean History preset..."
    for K in boxarttransition savescreenshot; do
        P="/opt/muos/config/visual/$K"
        if [ -f "$P" ] && [ ! -L "$P" ] && [ ! -f "$BK_DIR/$K.orig" ]; then
            cp -- "$P" "$BK_DIR/$K.orig"
        fi
    done
    if [ ! -L /opt/muos/config/visual/boxarttransition ]; then
        printf "13" > /opt/muos/config/visual/boxarttransition 2>/dev/null || true
    fi
    if [ ! -L /opt/muos/config/visual/savescreenshot ]; then
        printf "0" > /opt/muos/config/visual/savescreenshot 2>/dev/null || true
    fi
fi

if [ "$DO_SCRAPPY" = "1" ]; then
    TASK_STATUS "Staging Scrappy XML & Artie masks..."
    for APP_BASE in /run/muos/storage/application /mnt/sdcard/MUOS/application /mnt/mmc/MUOS/application; do
        if [ -d "$APP_BASE/Scrappy/templates" ] && [ ! -L "$APP_BASE/Scrappy/templates" ]; then
            cp -- "$COMP_DIR/scrappy/$RES_STR"/*.xml "$APP_BASE/Scrappy/templates/" 2>/dev/null || true
        fi
        if [ -d "$APP_BASE/Artie" ] && [ ! -L "$APP_BASE/Artie" ]; then
            mkdir -p -- "$APP_BASE/Artie/masks/neoretro"
            cp -- "$COMP_DIR/artie/$RES_STR"/*.png "$APP_BASE/Artie/masks/neoretro/" 2>/dev/null || true
        fi
    done
fi

if [ "$DO_DAYNIGHT" = "1" ]; then
    TASK_STATUS "Applying Day/Night schedule..."
    sh /run/muos/storage/init/neoretro-daynight.sh
fi

if [ "$DO_RA_THEME" = "1" ] && [ -f "$COMP_DIR/retroarch_theme_sync.py" ]; then
    TASK_STATUS "Syncing RetroArch themes (Ozone, XMB, RGUI)..."
    python3 "$COMP_DIR/retroarch_theme_sync.py" --apply --mode auto --accent auto --driver "$RA_DRIVER" 2>/dev/null || true
elif [ "$DO_RA_THEME" = "0" ] && [ -f "$BK_DIR/retroarch_orig.json" ] && [ -f "$COMP_DIR/retroarch_theme_sync.py" ]; then
    TASK_STATUS "Restoring original RetroArch theme settings..."
    if ! MSG=$(python3 "$COMP_DIR/retroarch_theme_sync.py" --restore 2>&1); then
        TASK_ERROR "retroarch_restore_failed" "$MSG"
        TASK_COMPLETE "RetroArch restore failed."
        exit 1
    fi
fi

if [ "$DO_COLL" = "1" ]; then
    TASK_STATUS "Rendering live Collection artwork & starting watcher..."
    python3 "$COMP_DIR/neoretro_coll_daemon.py" --force
    sh /run/muos/storage/init/neoretro-coll-watch.sh
fi

sync
TASK_COMPLETE "NeoRetro Companion ready for $DEV_NAME!"
exit 0
'''

TASK_CUSTOMIZE_COLL_SH = r'''#!/bin/sh
# HELP: Customize a Collection Cover (Accent, Layout, Pinned Tile Games & Tag)
# ICON: collection
# EXECUTION_MODE: progress
# CAN_CANCEL: 1
# PROTOCOL_VERSION: 1
# shellcheck disable=SC1091

umask 022

. /opt/muos/script/var/config.sh 2>/dev/null || true
. /opt/muos/script/var/ui.sh 2>/dev/null || true

COMP_DIR="/run/muos/storage/init/neoretro-companion"
COLL_ROOT="/run/muos/storage/info/collection"

TASK_BEGIN "neoretro_customize_coll" "NeoRetro Collection Customizer"

if [ ! -f "$COMP_DIR/prompt_pager.sh" ] || [ -L "$COMP_DIR/prompt_pager.sh" ]; then
    TASK_ERROR "missing_helper" "prompt_pager.sh not found in $COMP_DIR."
    TASK_COMPLETE "Aborted."
    exit 1
fi
. "$COMP_DIR/prompt_pager.sh"

COLL_LIST=$(python3 - <<'PY'
from pathlib import Path
root = Path("/run/muos/storage/info/collection")
names = []
if root.is_dir():
    for d in sorted(root.iterdir()):
        n = d.name
        if (
            not d.is_symlink()
            and d.is_dir()
            and n not in (".", "..")
            and not n.startswith((".", "-"))
            and not any(ch in n for ch in ("|", "/", "\\", "\n", "\r", "\x00"))
        ):
            names.append(n)
print("|".join(names))
PY
)

if [ -z "$COLL_LIST" ]; then
    TASK_COMPLETE "No collections found in MUOS/info/collection."
    exit 0
fi

neoretro_prompt_page "nrv_c_pick" "Select Collection" "Choose a collection to customize:" "$COLL_LIST" "Cancel"
PICK="$NRV_PROMPT_PICK"
case "$PICK" in
    ""|"Cancel"|"."|".."|*/*|*"|"*)
        TASK_COMPLETE "Cancelled"
        exit 0
        ;;
esac

neoretro_prompt_page "nrv_c_acc" "Accent Color" "Choose header & border accent for $PICK:" "Auto (Deterministic)|Ruby Rose|Ocean Blue|Studio Teal|Royal Indigo|Warm Amber|Forest Jade" "Cancel"
ACC="$NRV_PROMPT_PICK"
if [ "$ACC" = "Cancel" ] || [ -z "$ACC" ]; then
    TASK_COMPLETE "Cancelled"
    exit 0
fi

neoretro_prompt_page "nrv_c_lay" "Tile Layout" "Choose cover mosaic layout for $PICK:" "Auto (Up to 4)|1 Hero Cover|2 Split Covers|3 Asymmetric Triad|4 Full Mosaic" "Cancel"
LAY="$NRV_PROMPT_PICK"
if [ "$LAY" = "Cancel" ] || [ -z "$LAY" ]; then
    TASK_COMPLETE "Cancelled"
    exit 0
fi

neoretro_prompt_page "nrv_c_tag" "Footer Tag" "Choose footer subtitle label for $PICK:" "Use Collection Name|Curated Set|All-Time Favorites|Co-op Picks|Hidden Gems|Completed|Short Sessions|Weekend Rotation" "Cancel"
TAG="$NRV_PROMPT_PICK"
if [ "$TAG" = "Cancel" ] || [ -z "$TAG" ]; then
    TASK_COMPLETE "Cancelled"
    exit 0
fi

PIN_JSON="[]"
ANS_PIN=$(TASK_PROMPT "nrv_c_pin" "confirm" "Pin Specific Games" "Manually pick specific games from $PICK for the cover tiles?" "Yes|No" "No") || ANS_PIN="No"
if [ "$ANS_PIN" = "Yes" ]; then
    MAX_P=4
    case "$LAY" in
        "1 Hero Cover") MAX_P=1 ;;
        "2 Split Covers") MAX_P=2 ;;
        "3 Asymmetric Triad") MAX_P=3 ;;
    esac
    GAMES_PIPE=$(python3 - "$COLL_ROOT/$PICK" <<'PY'
import sys
from pathlib import Path
root = Path("/run/muos/storage/info/collection").resolve()
d = Path(sys.argv[1])
stems = []
if not d.is_symlink() and d.is_dir() and d.resolve().parent == root:
    for f in sorted(d.iterdir()):
        if not f.is_symlink() and f.is_file() and not f.name.startswith(".") and not f.name.endswith(".json"):
            lines = f.read_text(encoding="utf-8", errors="ignore").splitlines()
            if lines:
                stem = Path(lines[0].strip()).stem
                if stem and "|" not in stem and "\n" not in stem:
                    stems.append(stem)
print("|".join(stems[:24]))
PY
    )
    PINNED=""
    if [ -n "$GAMES_PIPE" ]; then
        I=1
        while [ "$I" -le "$MAX_P" ]; do
            neoretro_prompt_page "nrv_c_g$I" "Tile #$I Game" "Select game for tile #$I:" "$GAMES_PIPE" "Done / Auto Fill"
            GP="$NRV_PROMPT_PICK"
            if [ "$GP" = "Done / Auto Fill" ] || [ -z "$GP" ]; then
                break
            fi
            PINNED="${PINNED}${GP}
"
            I=$((I + 1))
        done
    fi
    PIN_JSON=$(printf "%s" "$PINNED" | python3 -c "import sys,json; print(json.dumps([l.strip() for l in sys.stdin if l.strip()]))")
fi

TASK_STATUS "Saving .neoretro.json & regenerating $PICK..."
python3 - "$COLL_ROOT/$PICK" "$ACC" "$LAY" "$TAG" "$PIN_JSON" <<'PY'
import json, os, sys, tempfile
from pathlib import Path

root = Path("/run/muos/storage/info/collection").resolve()
cdir, acc, lay, tag, pin_raw = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
if cdir.is_symlink() or not cdir.is_dir() or cdir.resolve().parent != root:
    sys.exit(1)

acc_map = {
    "Ruby Rose": "0", "Ocean Blue": "1", "Studio Teal": "2",
    "Royal Indigo": "3", "Warm Amber": "4", "Forest Jade": "5",
}
lay_map = {
    "1 Hero Cover": "1", "2 Split Covers": "2",
    "3 Asymmetric Triad": "3", "4 Full Mosaic": "4",
}
ov = {}
ov_file = cdir / ".neoretro.json"
if ov_file.is_file() and not ov_file.is_symlink():
    try:
        loaded = json.loads(ov_file.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            ov = loaded
    except (OSError, ValueError, json.JSONDecodeError):
        ov = {}

if acc in acc_map:
    ov["accent"] = acc_map[acc]
else:
    ov.pop("accent", None)

if lay in lay_map:
    ov["layout"] = lay_map[lay]
else:
    ov["layout"] = "auto"

if tag == "Use Collection Name":
    ov.pop("subtitle", None)
else:
    ov["subtitle"] = tag

pins = json.loads(pin_raw)
if isinstance(pins, list) and pins:
    ov["pinned_games"] = pins
else:
    ov.pop("pinned_games", None)

if not ov_file.is_symlink():
    fd, tmp = tempfile.mkstemp(prefix=".nrvov_", dir=str(cdir))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fp:
            fp.write(json.dumps(ov, indent=2) + "\n")
        os.replace(tmp, ov_file)
    except OSError:
        Path(tmp).unlink(missing_ok=True)
        raise
PY

python3 "$COMP_DIR/neoretro_coll_daemon.py" --collection="$PICK"
sync
TASK_COMPLETE "Updated $PICK cover art!"
exit 0
'''

TASK_TOGGLE_DN_SH = r'''#!/bin/sh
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
    *Light*|*light*) NEXT="dark" ;;
    *) NEXT="light" ;;
esac

TASK_STATUS "Switching to NeoRetro ($NEXT)..."
sh /run/muos/storage/init/neoretro-daynight.sh "$NEXT"
sync
TASK_COMPLETE "Switched to NeoRetro ($NEXT)! Return to Main Menu to refresh."
exit 0
'''

TASK_FRAME_GAMES_SH = r'''#!/bin/sh
# HELP: Frame Raw Game Covers into NeoRetro Cards (Per System, Reversible)
# ICON: custom
# EXECUTION_MODE: progress
# CAN_CANCEL: 1
# PROTOCOL_VERSION: 1
# shellcheck disable=SC1091

umask 022

. /opt/muos/script/var/ui.sh 2>/dev/null || true

COMP_DIR="/run/muos/storage/init/neoretro-companion"
TASK_BEGIN "neoretro_frame_games" "NeoRetro System Boxart Framer"

if [ ! -f "$COMP_DIR/prompt_pager.sh" ] || [ -L "$COMP_DIR/prompt_pager.sh" ]; then
    TASK_ERROR "missing_helper" "prompt_pager.sh not found in $COMP_DIR."
    TASK_COMPLETE "Aborted."
    exit 1
fi
. "$COMP_DIR/prompt_pager.sh"

SYS_LIST=$(python3 "$COMP_DIR/bulk_game_framer.py" --list | awk -F'|' 'NF>=2{if(n++)printf "|"; printf "%s (%s raw)",$1,$2}')

if [ -z "$SYS_LIST" ]; then
    TASK_COMPLETE "No unframed raw game covers found."
    exit 0
fi

neoretro_prompt_page "nrv_f_sys" "Select System" "Choose system to frame (raw covers are backed up first):" "$SYS_LIST" "Cancel"
PICK="$NRV_PROMPT_PICK"
if [ "$PICK" = "Cancel" ] || [ -z "$PICK" ]; then
    TASK_COMPLETE "Cancelled"
    exit 0
fi

SYS_NAME=$(printf "%s" "$PICK" | sed 's/ ([0-9]* raw)$//')
case "$SYS_NAME" in
    ""|"."|".."|-*|*/*|*\\*)
        TASK_COMPLETE "Cancelled"
        exit 0
        ;;
esac

TASK_STATUS "Framing $SYS_NAME (keep device awake)..."
python3 -u "$COMP_DIR/bulk_game_framer.py" --system="$SYS_NAME" | while IFS= read -r LINE; do
    [ -n "$LINE" ] && TASK_STATUS "$LINE"
done
if [ -f "$COMP_DIR/boxart_geometry.py" ]; then
    python3 -u "$COMP_DIR/boxart_geometry.py" --apply | while IFS= read -r LINE; do
        [ -n "$LINE" ] && TASK_STATUS "$LINE"
    done
fi
sync
TASK_COMPLETE "Finished framing $SYS_NAME!"
exit 0
'''

TASK_EXPLORE_MODE_SH = r'''#!/bin/sh
# HELP: Switch Explore View Mode (List / Hybrid Console Carousel / Full Carousel)
# ICON: custom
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
cleanup_tmp() {
    [ -n "$CFG_TMP" ] && rm -f -- "$CFG_TMP"
}
trap cleanup_tmp EXIT INT TERM

TASK_BEGIN "neoretro_explore_mode" "NeoRetro Explore View Mode"

if ! command -v python3 >/dev/null 2>&1 || ! command -v magick >/dev/null 2>&1; then
    TASK_ERROR "missing_deps" "python3 or ImageMagick (magick) not found."
    TASK_COMPLETE "Aborted."
    exit 1
fi

PICK=$(TASK_PROMPT "nrv_expm" "choice" "Explore View Mode" "Choose how Explore displays consoles and games:" "List (Classic Dual-Pane)|Hybrid (Consoles Carousel + Games List)|Full Carousel (Consoles + Games)|Cancel" "Hybrid (Consoles Carousel + Games List)") || { TASK_COMPLETE "Cancelled"; exit 0; }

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

TASK_STATUS "Applying Explore mode: $TARGET..."
python3 -u "$COMP_DIR/carousel_grid_builder.py" --mode "$TARGET" | while IFS= read -r LINE; do
    [ -n "$LINE" ] && TASK_STATUS "$LINE"
done
if [ -f "$COMP_DIR/boxart_geometry.py" ]; then
    python3 -u "$COMP_DIR/boxart_geometry.py" --apply | while IFS= read -r LINE; do
        [ -n "$LINE" ] && TASK_STATUS "$LINE"
    done
fi
sync
TASK_COMPLETE "Explore View Mode set to $TARGET!"
exit 0
'''

TASK_RETROARCH_THEME_SH = r'''#!/bin/sh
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
            update_cfg_flag 0
            if ! MSG=$(python3 "$COMP_DIR/retroarch_theme_sync.py" --restore 2>&1); then
                TASK_ERROR "retroarch_restore_failed" "$MSG"
                TASK_COMPLETE "RetroArch restore failed."
                exit 1
            fi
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

update_cfg_flag 1
TASK_STATUS "Applying NeoRetro theme across Ozone, XMB & RGUI..."
MSG=$(python3 "$COMP_DIR/retroarch_theme_sync.py" --apply --mode auto --accent auto --driver "$TARGET_DRV" 2>&1 || true)
sync
TASK_COMPLETE "${MSG:-RetroArch theme synced!}"
exit 0
'''

TASK_UNINSTALL_SH = r'''#!/bin/sh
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

ANS=$(TASK_PROMPT "nrv_uninst" "confirm" "Uninstall Companion" "Stop NeoRetro daemons, restore all backed-up original artwork/settings, and remove Companion?" "Uninstall|Cancel" "Cancel") || ANS="Cancel"
if [ "$ANS" != "Uninstall" ]; then
    TASK_COMPLETE "Cancelled."
    exit 0
fi

if [ -f "$BK_DIR/retroarch_orig.json" ]; then
    TASK_STATUS "Restoring original RetroArch theme settings..."
    if [ ! -f "$COMP_DIR/retroarch_theme_sync.py" ] || [ -L "$COMP_DIR/retroarch_theme_sync.py" ] || ! command -v python3 >/dev/null 2>&1; then
        TASK_ERROR "retroarch_restore_failed" "RetroArch restore needs Python and the Companion sync script. Backup kept."
        TASK_COMPLETE "Uninstall aborted."
        exit 1
    fi
    if ! MSG=$(python3 "$COMP_DIR/retroarch_theme_sync.py" --restore 2>&1); then
        TASK_ERROR "retroarch_restore_failed" "$MSG"
        TASK_COMPLETE "Uninstall aborted."
        exit 1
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

TASK_STATUS "Restoring backed-up theme splashes, Folder art & settings..."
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
        case "$BNAME" in ""|"."|".."|*/*) continue ;; esac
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
    fi
done

# Strict containment + no-symlink check before removing tracked .nogrid markers
if [ -f "$BK_DIR/nogrid_manifest.txt" ] && [ ! -L "$BK_DIR/nogrid_manifest.txt" ]; then
    while IFS= read -r NG; do
        [ -n "$NG" ] || continue
        [ "$(basename "$NG")" = ".nogrid" ] || continue
        case "$NG" in *..*) continue ;; esac
        _PDIR=$(dirname "$NG")
        _RDIR=$(dirname "$_PDIR")
        case "$_RDIR" in
            /mnt/mmc/ROMS|/mnt/sdcard/ROMS) ;;
            *) continue ;;
        esac
        if [ ! -L "$_RDIR" ] && [ ! -L "$_PDIR" ] && [ ! -L "$NG" ] && [ -f "$NG" ]; then
            rm -f -- "$NG" 2>/dev/null || true
        fi
    done < "$BK_DIR/nogrid_manifest.txt"
    rm -f -- "$BK_DIR/nogrid_manifest.txt"
fi

for TN in "NeoRetro Dark" "NeoRetro Light" "active"; do
    for RD in "/run/muos/storage/theme/$TN"/*; do
        if [ -f "$RD/image/wall/muxplore_list.png" ] && [ ! -L "$RD/image/wall/muxplore.png" ]; then
            cp -- "$RD/image/wall/muxplore_list.png" "$RD/image/wall/muxplore.png" 2>/dev/null || true
        fi
        if [ -f "$RD/scheme/muxplore_list.ini" ] && [ ! -L "$RD/scheme/muxplore.ini" ]; then
            cp -- "$RD/scheme/muxplore_list.ini" "$RD/scheme/muxplore.ini" 2>/dev/null || true
        fi
    done
done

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
TASK_COMPLETE "NeoRetro Companion uninstalled & backups restored."
exit 0
'''


def write_scrappy_and_artie_assets(stage_comp: Path) -> None:
    """Generate Scrappy XML mix templates & Artie PNG frame masks across all 5 resolutions."""
    for rname in ALL_RESOLUTIONS:
        spec = SPECS[rname]
        cm = spec.card_metrics()
        st = cm["stage"]
        sw, sh = cm["stage_w"], cm["stage_h"]
        pad = max(8, round(10 * spec.scale_min))
        inner_w, inner_h = sw - 2 * pad, sh - 2 * pad

        sdir = stage_comp / "scrappy" / rname
        adir = stage_comp / "artie" / rname
        sdir.mkdir(parents=True, exist_ok=True)
        adir.mkdir(parents=True, exist_ok=True)

        for mode in ("dark", "light"):
            shell_src = stage_comp / "templates" / rname / f"shell_{mode}.png"
            # Artie PNG mask (transparent cutout inside right stage so cover peeks through cleanly!)
            if shell_src.is_file():
                mask_im = Image.open(shell_src).convert("RGBA")
                md = ImageDraw.Draw(mask_im, "RGBA")
                # Punch transparent window inside stage bay for Artie overlay mode
                md.rounded_rectangle(
                    [st[0] + pad, st[1] + pad, st[2] - pad, st[3] - pad],
                    radius=max(4, cm["stage_r"] - 2),
                    fill=(0, 0, 0, 0),
                )
                mask_im.save(adir / f"NeoRetro-{rname}-{mode.title()}.png", optimize=True)

            xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!-- NeoRetro {mode.title()} ({rname}) Scrappy / Skyscraper Artwork Template -->
<artwork>
  <output type="cover" width="{spec.w}" height="{spec.h}">
    <layer resource="screenshot" x="{st[0]}" y="{st[1]}" width="{sw}" height="{sh}" aspect="keep" align="center" valign="middle" opacity="35">
      <blur softness="3"/>
    </layer>
    <layer resource="cover" x="{st[0] + pad}" y="{st[1] + pad}" width="{inner_w}" height="{inner_h}" aspect="keep" align="center" valign="middle">
      <rounded radius="6"/>
      <shadow distance="4" softness="5" opacity="65"/>
    </layer>
  </output>
</artwork>
"""
            (sdir / f"NeoRetro-{rname}-{mode.title()}.xml").write_text(xml, encoding="utf-8")


def write_carousel_assets(stage_comp: Path) -> None:
    """Generate Direction A v3 Vitrine Pedestal templates + metrics for all 5 resolutions & 33 console PNGs."""
    # 1. Quantized/resized 33 isometric console renders (max 280x280 -> crisp even on 1280x720, ~1.8 MB total)
    c_out = stage_comp / "consoles"
    c_out.mkdir(parents=True, exist_ok=True)
    for png in sorted(CONSOLES_SRC.glob("console_*.png")):
        aid = png.stem.replace("console_", "", 1)
        im = Image.open(png).convert("RGBA")
        im.thumbnail((280, 280), Image.Resampling.LANCZOS)
        im.save(c_out / f"{aid}.png", optimize=True)

    # 2. Direction A v3 Vitrine Pedestals (Dark = layered glow, Light = pure sunlit #FFFDF7 + 2px crisp shadow)
    for rname in ALL_RESOLUTIONS:
        spec = SPECS[rname]
        cm = spec.carousel_metrics()
        cw, ch = cm["cell_w"], cm["cell_h"]
        m = cm["ped_margin"]
        rad = cm["ped_r"]
        sc = spec.scale_min
        x0, y0, x1, y1 = m, m, cw - m - 1, ch - m - 1
        pw, ph = x1 - x0 + 1, y1 - y0 + 1

        rdir = stage_comp / "carousel" / rname
        rdir.mkdir(parents=True, exist_ok=True)
        (rdir / "metrics.json").write_text(json.dumps(cm, indent=2) + "\n", encoding="utf-8")

        for mode in ("dark", "light"):
            is_light = (mode == "light")
            accent = (166, 61, 54) if is_light else (226, 121, 150)
            canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))

            # Shadow
            sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
            if is_light:
                ox, oy = max(2, round(2 * sc)), max(3, round(3 * sc))
                ImageDraw.Draw(sh).rounded_rectangle([x0 + ox, y0 + oy, x1 + ox, y1 + oy], radius=rad, fill=(39, 32, 56, 34))
                canvas = Image.alpha_composite(canvas, sh.filter(ImageFilter.GaussianBlur(max(2.0, 2.5 * sc))))
            else:
                ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + max(3, round(4 * sc)), x1, y1 + max(4, round(5 * sc))], radius=rad, fill=(0, 0, 0, 145))
                canvas = Image.alpha_composite(canvas, sh.filter(ImageFilter.GaussianBlur(max(3.5, 4.5 * sc))))

            # Opaque card interior
            card_fill = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
            cfd = ImageDraw.Draw(card_fill)
            if is_light:
                for y in range(ph):
                    t = max(0.0, (y / max(1, ph - 1) - 0.72) / 0.28)
                    c = (
                        int(255 * (1 - t) + 250 * t),
                        int(253 * (1 - t) + 244 * t),
                        int(247 * (1 - t) + 232 * t),
                    )
                    cfd.line([(0, y), (pw, y)], fill=(*c, 255))
            else:
                c1, c2 = (33, 27, 56), (24, 19, 43)
                for y in range(ph):
                    t = y / max(1, ph - 1)
                    c = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
                    cfd.line([(0, y), (pw, y)], fill=(*c, 255))
                ig = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
                ImageDraw.Draw(ig).ellipse([round(pw * 0.08), round(ph * 0.16), round(pw * 0.92), round(ph * 0.88)], fill=(*accent, 48))
                card_fill = Image.alpha_composite(card_fill, ig.filter(ImageFilter.GaussianBlur(max(16, round(28 * sc)))))

            mask = Image.new("L", (pw, ph), 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=rad, fill=255)
            rounded = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
            rounded.paste(card_fill, (0, 0), mask)
            canvas.alpha_composite(rounded, (x0, y0))

            # Crisp 3-layer rim + inner corner brackets
            ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            bw = max(2, round(2 * sc))
            d.rounded_rectangle([x0, y0, x1, y1], radius=rad, outline=(*accent, 255), width=bw)
            hi_c = (255, 255, 255, 240) if is_light else (75, 65, 120, 175)
            d.rounded_rectangle([x0 + bw, y0 + bw, x1 - bw, y1 - bw], radius=max(4, rad - bw), outline=hi_c, width=1)
            bm = max(10, round(11 * sc))
            bl = max(10, round(11 * sc))
            bc = (*accent, 185 if is_light else 175)
            for (px, py, dx, dy) in [
                (x0 + bm, y0 + bm, bl, bl),
                (x1 - bm, y0 + bm, -bl, bl),
                (x0 + bm, y1 - bm, bl, -bl),
                (x1 - bm, y1 - bm, -bl, -bl),
            ]:
                d.line([(px, py), (px + dx, py)], fill=bc, width=bw)
                d.line([(px, py), (px, py + dy)], fill=bc, width=bw)
            canvas = Image.alpha_composite(canvas, ov)
            canvas.save(rdir / f"pedestal_{mode}.png", optimize=True)


def _hex_rgb(h: str) -> tuple[int, int, int]:
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


_BAYER_4X4 = (
    (0, 8, 2, 10),
    (12, 4, 14, 6),
    (3, 11, 1, 9),
    (15, 7, 13, 5),
)


def _render_xmb_wallpaper(w: int, h: int, sc: float, mode: str, pal: dict) -> Image.Image:
    """Generate a full-bleed, velvety, zero-banding RetroArch XMB silk-wave backdrop.

    Deliberately avoids top/bottom bezel stripes and Pickles boxes so XMB reads as pure
    Sony-style handheld XMB in NeoRetro Dark (midnight plum) and Light (warm archival paper).
    """
    import math

    del sc  # full-bleed resolution-independent analytical wave
    is_light = (mode == "light")
    bg_raw = _hex_rgb(pal["bg"])
    if is_light:
        bg_top = tuple(int(bg_raw[i] * 0.65 + (255, 253, 247)[i] * 0.35) for i in range(3))
        bg_bot = _hex_rgb(pal["selection"])
    else:
        bg_top = bg_raw
        bg_bot = _hex_rgb(pal["sidebar"])
    acc = _hex_rgb(pal["accent"])
    hi_col = (255, 253, 247)

    # Smooth float field at half resolution + bicubic upscale + 4x4 Bayer dithering -> zero banding
    sw, sh = max(160, w // 2), max(120, h // 2)
    buf = bytearray(sw * sh * 3)
    pos = 0
    for sy in range(sh):
        ny = sy / max(1, sh - 1)
        by_row = _BAYER_4X4[sy & 3]
        base_r = bg_top[0] * (1.0 - ny) + bg_bot[0] * ny
        base_g = bg_top[1] * (1.0 - ny) + bg_bot[1] * ny
        base_b = bg_top[2] * (1.0 - ny) + bg_bot[2] * ny
        for sx in range(sw):
            nx = sx / max(1, sw - 1)
            # Soft ambient studio lift behind XMB active column
            dx = (nx - 0.28) / 0.56
            dy = (ny - 0.46) / 0.52
            glow = math.exp(-(dx * dx + dy * dy))

            # Iconic XMB dual crossing horizontal silk ribbons
            wave1 = 0.50 + 0.085 * math.sin(nx * 4.2 + 0.35)
            wave2 = 0.57 + 0.065 * math.sin(nx * 3.0 + 2.25)
            dw1 = (ny - wave1) / 0.12
            dw2 = (ny - wave2) / 0.17
            rib1 = math.exp(-dw1 * dw1)
            rib2 = math.exp(-dw2 * dw2)
            ribbon = rib1 * 0.68 + rib2 * 0.42
            crest = math.exp(-((ny - (wave1 - 0.025)) / 0.045) ** 2)

            if is_light:
                # Warm sunlit paper highlight + clearly visible silk ribbon & cream sheen crest
                g_mix = 0.28 * glow
                a_mix = 0.145 * ribbon
                c_mix = 0.26 * crest
                r = base_r * (1.0 - g_mix) + hi_col[0] * g_mix
                g = base_g * (1.0 - g_mix) + hi_col[1] * g_mix
                b = base_b * (1.0 - g_mix) + hi_col[2] * g_mix
                r = r * (1.0 - a_mix) + acc[0] * a_mix
                g = g * (1.0 - a_mix) + acc[1] * a_mix
                b = b * (1.0 - a_mix) + acc[2] * a_mix
                r = r * (1.0 - c_mix) + hi_col[0] * c_mix
                g = g * (1.0 - c_mix) + hi_col[1] * c_mix
                b = b * (1.0 - c_mix) + hi_col[2] * c_mix
                vx = (nx - 0.5) * 1.4
                vy = (ny - 0.5) * 1.4
                vig = max(0.935, 1.0 - 0.065 * (vx * vx + vy * vy))
                r *= vig
                g *= vig
                b *= vig
            else:
                # Deep midnight plum with refined accent glow + calm flowing XMB silk wave
                a_mix = 0.115 * glow + 0.105 * ribbon
                c_mix = 0.045 * crest
                r = base_r * (1.0 - a_mix) + acc[0] * a_mix
                g = base_g * (1.0 - a_mix) + acc[1] * a_mix
                b = base_b * (1.0 - a_mix) + acc[2] * a_mix
                r = r * (1.0 - c_mix) + hi_col[0] * c_mix
                g = g * (1.0 - c_mix) + hi_col[1] * c_mix
                b = b * (1.0 - c_mix) + hi_col[2] * c_mix
                vx = (nx - 0.5) * 1.4
                vy = (ny - 0.5) * 1.4
                vig = max(0.82, 1.0 - 0.16 * (vx * vx + vy * vy))
                r *= vig
                g *= vig
                b *= vig

            # Stationary 4x4 Bayer ordered dither (+-0.45 LSB) eliminates 8-bit banding cleanly
            dith = (by_row[sx & 3] / 16.0 - 0.46875) * 0.9
            buf[pos] = max(0, min(255, int(r + 0.5 + dith)))
            buf[pos + 1] = max(0, min(255, int(g + 0.5 + dith)))
            buf[pos + 2] = max(0, min(255, int(b + 0.5 + dith)))
            pos += 3

    return Image.frombytes("RGB", (sw, sh), bytes(buf)).resize((w, h), Image.Resampling.BICUBIC)


def write_retroarch_assets(stage_comp: Path) -> None:
    """Generate RetroArch RGUI custom .cfg presets & 5-res XMB wallpapers for all 6 NeoRetro palettes."""
    sys.path.insert(0, str(COMP_SRC))
    from retroarch_theme_sync import RA_PALETTES, render_rgui_preset_text

    rgui_dir = stage_comp / "retroarch/rgui"
    rgui_dir.mkdir(parents=True, exist_ok=True)
    for (_mode, _accent), pal in RA_PALETTES.items():
        (rgui_dir / f"{pal['slug']}.cfg").write_text(render_rgui_preset_text(pal), encoding="utf-8")

    for rname in ALL_RESOLUTIONS:
        spec = SPECS[rname]
        xmb_rdir = stage_comp / "retroarch/xmb" / rname
        xmb_rdir.mkdir(parents=True, exist_ok=True)
        for (mode, _accent), pal in RA_PALETTES.items():
            im = _render_xmb_wallpaper(spec.w, spec.h, spec.scale_min, mode, pal)
            im.save(xmb_rdir / f"{pal['slug']}.png", optimize=True)


def build_companion_muxzip(out_muxzip: Path, templates_dir: Path, folder_cards_dir: Path) -> Path:
    stage = REPO_ROOT / "build/companion-stage"
    if stage.exists():
        shutil.rmtree(stage)

    task_dir = stage / "task/NeoRetro Tasks"
    init_dir = stage / "init"
    comp_dir = init_dir / "neoretro-companion"
    for d in (task_dir, comp_dir / "devices", comp_dir / "fonts"):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Task Toolkit scripts (executable)
    tasks = {
        "NeoRetro - Setup & Personalize.sh": TASK_SETUP_SH,
        "NeoRetro - Explore View Mode.sh": TASK_EXPLORE_MODE_SH,
        "NeoRetro - RetroArch Theme.sh": TASK_RETROARCH_THEME_SH,
        "NeoRetro - Customize Collection.sh": TASK_CUSTOMIZE_COLL_SH,
        "NeoRetro - Toggle Dark & Light.sh": TASK_TOGGLE_DN_SH,
        "NeoRetro - Frame System Boxart.sh": TASK_FRAME_GAMES_SH,
        "NeoRetro - Uninstall & Restore.sh": TASK_UNINSTALL_SH,
    }
    for name, body in tasks.items():
        p = task_dir / name
        p.write_text(body.lstrip("\n"), encoding="utf-8")
        p.chmod(0o755)

    # 2. Boot init launchers (no-op until user enables in Setup!)
    for name, body in (
        ("neoretro-daynight.sh", DAYNIGHT_SH),
        ("neoretro-coll-watch.sh", COLL_WATCH_SH),
    ):
        p = init_dir / name
        p.write_text(body.lstrip("\n"), encoding="utf-8")
        p.chmod(0o755)

    # 3. Companion Python scripts
    shutil.copy2(TOOLS_DIR / "neoretro_coll_daemon.py", comp_dir / "neoretro_coll_daemon.py")
    shutil.copy2(COMP_SRC / "device_personalizer.py", comp_dir / "device_personalizer.py")
    shutil.copy2(COMP_SRC / "smart_folder_matcher.py", comp_dir / "smart_folder_matcher.py")
    shutil.copy2(COMP_SRC / "bulk_game_framer.py", comp_dir / "bulk_game_framer.py")
    shutil.copy2(COMP_SRC / "carousel_grid_builder.py", comp_dir / "carousel_grid_builder.py")
    shutil.copy2(COMP_SRC / "retroarch_theme_sync.py", comp_dir / "retroarch_theme_sync.py")
    shutil.copy2(COMP_SRC / "boxart_geometry.py", comp_dir / "boxart_geometry.py")
    shutil.copy2(COMP_SRC / "prompt_pager.sh", comp_dir / "prompt_pager.sh")
    for pyf in comp_dir.glob("*.py"):
        pyf.chmod(0o755)
    (comp_dir / "prompt_pager.sh").chmod(0o755)

    # 4. Studio handheld renders (quantized cleanly to ~35-55 KB each -> ~550 KB total!)
    for png in sorted(DEVICES_SRC.glob("*.png")):
        im = Image.open(png).convert("RGBA")
        # Resize to crisp 384x384 max (plenty sharp even on 1280x720, saves ~45% zip size!)
        im.thumbnail((384, 384), Image.Resampling.LANCZOS)
        im.save(comp_dir / "devices" / png.name, optimize=True)

    # 5. Fonts + OFL.txt
    for fn in ("IBMPlexSans-Bold.ttf", "IBMPlexSans-SemiBold.ttf", "JetBrainsMono-Bold.ttf", "OFL.txt"):
        shutil.copy2(FONTS_SRC / fn, comp_dir / "fonts" / fn)

    # 6. Multi-res Variant B collection templates & folder cards
    shutil.copytree(templates_dir, comp_dir / "templates")
    shutil.copytree(folder_cards_dir, comp_dir / "folder-cards")

    # 7. Scrappy XML, Artie masks, Direction A v3 Carousel pedestals/consoles & RetroArch presets/wallpapers
    write_scrappy_and_artie_assets(comp_dir)
    write_carousel_assets(comp_dir)
    write_retroarch_assets(comp_dir)

    # 8. Default disabled config.env.default (never overwrites an existing user config.env on upgrades!)
    (comp_dir / "config.env.default").write_text(
        "ENABLE_COLL_DAEMON=0\nENABLE_DAYNIGHT=0\nDAY_START=7\nNIGHT_START=20\n"
        "STEALTH_START=23\nSTEALTH_END=7\nNIGHT_RGB_MODE=\"stealth\"\n"
        "STEALTH_BRI=18\nDARK_BRI=45\nLIGHT_BRI=95\nWARMTH_SYNC=0\n"
        "THEME_DARK=\"NeoRetro Dark\"\nTHEME_LIGHT=\"NeoRetro Light\"\n"
        "DARK_ALT=\"Dark\"\nLIGHT_ALT=\"Light\"\nEXPLORE_MODE=\"list\"\n"
        "ENABLE_RA_THEME=0\n",
        encoding="utf-8",
    )

    # 9. Pack as Archive Manager .muxzip (no outer wrapping folder!)
    out_muxzip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_muxzip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p in sorted(stage.rglob("*")):
            if p.is_file() and not p.is_symlink():
                rel = p.relative_to(stage).as_posix()
                zi = zipfile.ZipInfo(rel)
                zi.compress_type = zipfile.ZIP_DEFLATED
                mode = 0o755 if (p.suffix in (".sh", ".py")) else 0o644
                zi.external_attr = (stat.S_IFREG | mode) << 16
                zf.writestr(zi, p.read_bytes())

    sz_mb = out_muxzip.stat().st_size / (1024 * 1024)
    print(f"Packaged {out_muxzip} ({sz_mb:.2f} MB)")
    return out_muxzip


def main() -> None:
    ap = argparse.ArgumentParser(description="Build NeoRetro-Companion.muxzip")
    ap.add_argument("--out", type=Path, default=REPO_ROOT / "dist/NeoRetro-Companion.muxzip")
    ap.add_argument("--templates", type=Path, default=REPO_ROOT / "build/collection-templates")
    ap.add_argument("--folder-cards", type=Path, default=REPO_ROOT / "build/folder-cards")
    args = ap.parse_args()
    build_companion_muxzip(args.out, args.templates, args.folder_cards)


if __name__ == "__main__":
    main()
