#!/bin/sh
# NeoRetro Circadian Day/Night + Night Stealth RGB + Andromeda Warmth Sync
# Safe by default: does nothing unless ENABLE_DAYNIGHT=1 in config.env or called with --force-mode.
# shellcheck disable=SC1091

umask 022

. /opt/muos/script/var/func.sh 2>/dev/null || true

COMP_DIR="/run/muos/storage/init/neoretro-companion"
CFG="$COMP_DIR/config.env"

if [ -f "$COMP_DIR/nrv_task.sh" ] && [ ! -L "$COMP_DIR/nrv_task.sh" ]; then
    . "$COMP_DIR/nrv_task.sh"
    nrv_cleanup_legacy_tasks
fi

# Recover power sleep timers if a previous long render was interrupted by hard power-off
_SLEEP_BK="/run/muos/storage/backup/neoretro-companion/power_sleep_backup.json"
if [ -f "$_SLEEP_BK" ] && [ ! -L "$_SLEEP_BK" ] && command -v python3 >/dev/null 2>&1; then
    python3 -c 'import sys; sys.path.insert(0, "/run/muos/storage/init/neoretro-companion"); import nrv_state; nrv_state.restore_idle_sleep()' 2>/dev/null || true
fi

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
if [ ! -d "$THEME_DIR/$DARK_NAME" ] && [ -d "$THEME_DIR/NeoRetro-Dark" ]; then
    DARK_NAME="NeoRetro-Dark"
fi
if [ ! -d "$THEME_DIR/$LIGHT_NAME" ] && [ -d "$THEME_DIR/NeoRetro-Light" ]; then
    LIGHT_NAME="NeoRetro-Light"
fi

if [ ! -d "$THEME_DIR/$DARK_NAME" ] || [ ! -d "$THEME_DIR/$LIGHT_NAME" ]; then
    exit 0
fi

# Exact active-theme check: pause automatically when user switched to a foreign theme
CUR_THEME=$(cat /opt/muos/config/theme/active 2>/dev/null || true)
if [ -z "$FORCE_MODE" ]; then
    case "$CUR_THEME" in
        "$DARK_NAME"|"$LIGHT_NAME"|"NeoRetro Dark"|"NeoRetro-Dark"|"NeoRetro Light"|"NeoRetro-Light") ;;
        *) exit 0 ;;
    esac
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

CAT_STAMP="$COMP_DIR/.cat_mode"
LAST_CAT=$(cat "$CAT_STAMP" 2>/dev/null || true)

if [ "$CUR_THEME" != "$TARGET_THEME" ] && [ ! -L /opt/muos/config/theme/active ]; then
    printf "%s" "$TARGET_THEME" > /opt/muos/config/theme/active
fi

# Sync catalogue boxart whenever theme OR tracked catalogue mode differs
# (supports standard box_dark/box_light AND legacy box_midnight/box_daylight, non-destructively)
if [ "$CUR_THEME" != "$TARGET_THEME" ] || [ "$LAST_CAT" != "$TARGET_MODE" ]; then
    [ "${NRV_PROGRESS:-0}" = "1" ] && printf "Updating folder and game artwork...\n"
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

# Keep muxplore wallpaper, scheme, and Hybrid .nogrid markers aligned with active EXPLORE_MODE
case "$EXPLORE_MODE" in
    hybrid|carousel) _NR_LAYOUT="carousel" ;;
    *)               _NR_LAYOUT="list" ;;
esac
if [ -f "$COMP_DIR/carousel_grid_builder.py" ] && [ ! -L "$COMP_DIR/carousel_grid_builder.py" ] && command -v python3 >/dev/null 2>&1; then
    [ "${NRV_PROGRESS:-0}" = "1" ] && printf "Updating Explore layout...\n"
    python3 "$COMP_DIR/carousel_grid_builder.py" --wall-only "$_NR_LAYOUT" >/dev/null 2>&1 || true
    if [ "$EXPLORE_MODE" = "hybrid" ]; then
        python3 "$COMP_DIR/carousel_grid_builder.py" --sync-nogrid >/dev/null 2>&1 || true
    fi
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
# Only runs on devices with RGB LEDs; respects user Off (mode=0) and External RGB modes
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

    for RK in bright bright_theme bright_l bright_r bright_f1 bright_f2 bright_m; do
        if [ -f "/opt/muos/config/settings/rgb/$RK" ]; then
            SET_VAR "config" "settings/rgb/$RK" "$TARGET_BRI" 2>/dev/null || true
        fi
    done
    if [ -d "$THEME_DIR/$TARGET_THEME/rgb" ] && [ ! -L "$THEME_DIR/$TARGET_THEME/rgb/bright" ]; then
        printf "%s" "$TARGET_BRI" > "$THEME_DIR/$TARGET_THEME/rgb/bright" 2>/dev/null || true
    fi

    case "$TARGET_ALT" in
        Dark_Cyan)    RGB_R=72;  RGB_G=220; RGB_B=205 ;;
        Dark_Amber)   RGB_R=240; RGB_G=185; RGB_B=88  ;;
        Light_Jade)   RGB_R=70;  RGB_G=198; RGB_B=168 ;;
        Light_Cobalt) RGB_R=100; RGB_G=155; RGB_B=225 ;;
        Light*)       RGB_R=255; RGB_G=176; RGB_B=79  ;;
        *)            RGB_R=255; RGB_G=92;  RGB_B=130 ;;
    esac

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

# Optional RetroArch Theme Sync (Ozone + XMB + RGUI); automatically skips while RetroArch is running
if [ "$ENABLE_RA_THEME" = "1" ] && [ -f "$COMP_DIR/retroarch_theme_sync.py" ] && command -v python3 >/dev/null 2>&1; then
    [ "${NRV_PROGRESS:-0}" = "1" ] && printf "Syncing RetroArch theme...\n"
    _RA_MSG=$(python3 "$COMP_DIR/retroarch_theme_sync.py" --apply --mode "$TARGET_MODE" --accent "$TARGET_ALT" --driver keep 2>&1)
    _RA_RC=$?
    if [ "$_RA_RC" -eq 2 ] && command -v logger >/dev/null 2>&1; then
        logger -t neoretro-daynight "Skipped RetroArch sync: RetroArch is running." 2>/dev/null || true
    elif [ "$_RA_RC" -ne 0 ] && command -v logger >/dev/null 2>&1; then
        logger -t neoretro-daynight "RetroArch sync note (rc=$_RA_RC): $_RA_MSG" 2>/dev/null || true
    fi
fi

# Retire any re-extracted built-in theme aliases when Folder/box already holds art (N1)
if command -v python3 >/dev/null 2>&1 && [ -f "$COMP_DIR/nrv_state.py" ] && [ ! -L "$COMP_DIR/nrv_state.py" ]; then
    python3 -c 'import sys; sys.path.insert(0, "/run/muos/storage/init/neoretro-companion"); import nrv_state; nrv_state.folder_box_has_art(nrv_state.STORAGE / "info/catalogue") and nrv_state.retire_theme_folder_aliases()' 2>/dev/null || true
fi
