#!/bin/sh
# HELP: NeoRetro Companion Setup, Hardware Personalizer & Options
# ICON: theme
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
RC_TMP=""
cleanup_tmp() {
    [ -n "$CFG_TMP" ] && rm -f -- "$CFG_TMP"
    [ -n "$RC_TMP" ] && rm -f -- "$RC_TMP"
}
trap cleanup_tmp EXIT INT TERM

# Preserve Python exit codes across BusyBox sh pipes (no pipefail in POSIX sh)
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

THEME_DARK_NAME="NeoRetro Dark"
[ ! -d "/run/muos/storage/theme/$THEME_DARK_NAME" ] && [ -d "/run/muos/storage/theme/NeoRetro-Dark" ] && THEME_DARK_NAME="NeoRetro-Dark"
THEME_LIGHT_NAME="NeoRetro Light"
[ ! -d "/run/muos/storage/theme/$THEME_LIGHT_NAME" ] && [ -d "/run/muos/storage/theme/NeoRetro-Light" ] && THEME_LIGHT_NAME="NeoRetro-Light"

HAS_BOTH_THEMES=0
if [ -d "/run/muos/storage/theme/$THEME_DARK_NAME" ] && [ -d "/run/muos/storage/theme/$THEME_LIGHT_NAME" ]; then
    HAS_BOTH_THEMES=1
fi

MODE_PICK=$(TASK_PROMPT "nrv_mode" "choice" "NeoRetro Companion Setup" "Detected $DEV_NAME ($RES_STR). Choose a setup option (you can re-run this anytime):" "Art Only (No Background Tasks)|Full Setup (Recommended)|Custom Setup|Cancel" "Full Setup (Recommended)") || { TASK_COMPLETE "Cancelled"; exit 0; }

case "$MODE_PICK" in
    "Cancel"|"")
        TASK_COMPLETE "Cancelled"
        exit 0
        ;;
    "Art Only (No Background Tasks)")
        DO_PERSONALIZE=1
        DO_FOLDERS=1
        DO_COLL=0
        DO_DAYNIGHT=0
        DO_VISUAL=0
        DO_SCRAPPY=0
        DO_RA_THEME=0
        ;;
    "Full Setup (Recommended)")
        DO_PERSONALIZE=1
        DO_FOLDERS=1
        DO_COLL=1
        DO_DAYNIGHT="$HAS_BOTH_THEMES"
        DO_VISUAL=1
        DO_SCRAPPY=1
        DO_RA_THEME=1
        RA_DRIVER="keep"
        ;;
    "Custom Setup")
        ANS=$(TASK_PROMPT "nrv_pers" "confirm" "1/7 Device Personalizer" "Personalize boot logo, splash screens, Explore icon & PortMaster card for $DEV_NAME?" "Yes|No" "Yes") || { TASK_COMPLETE "Cancelled"; exit 0; }
        [ "$ANS" = "Yes" ] && DO_PERSONALIZE=1

        ANS=$(TASK_PROMPT "nrv_fold" "confirm" "2/7 System Folder Artwork" "Install NeoRetro console cards for your ROM folders (originals backed up first)?" "Yes|No" "Yes") || { TASK_COMPLETE "Cancelled"; exit 0; }
        [ "$ANS" = "Yes" ] && DO_FOLDERS=1

        ANS=$(TASK_PROMPT "nrv_coll" "confirm" "3/7 Auto Collection Covers" "Automatically build cover mosaics when you add or remove games in Collections?" "Yes|No" "Yes") || { TASK_COMPLETE "Cancelled"; exit 0; }
        [ "$ANS" = "Yes" ] && DO_COLL=1

        if [ "$HAS_BOTH_THEMES" = "1" ]; then
            while :; do
                SCHED_PICK=$(TASK_PROMPT "nrv_dn" "choice" "4/7 Day & Night Switching" "Choose automatic Day/Night schedule (or Manual Only to switch yourself):" "Standard (07:00-20:00)|More Schedules...|Manual Only|Off" "Standard (07:00-20:00)") || { TASK_COMPLETE "Cancelled"; exit 0; }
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
                    "Manual Only") DO_DAYNIGHT=0; break ;;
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

        EXTRA_PICK=$(TASK_PROMPT "nrv_ext" "choice" "5/7 Visual Polish & Scrapers" "Turn on instant box art & clean History, and add NeoRetro templates for Scrappy and Artie?" "Both (Polish + Templates)|Visual Polish Only|Scraper Templates Only|None" "Both (Polish + Templates)") || { TASK_COMPLETE "Cancelled"; exit 0; }
        case "$EXTRA_PICK" in
            "Both (Polish + Templates)") DO_VISUAL=1; DO_SCRAPPY=1 ;;
            "Visual Polish Only")        DO_VISUAL=1; DO_SCRAPPY=0 ;;
            "Scraper Templates Only")    DO_VISUAL=0; DO_SCRAPPY=1 ;;
            *)                           DO_VISUAL=0; DO_SCRAPPY=0 ;;
        esac

        EXP_PICK=$(TASK_PROMPT "nrv_exp" "choice" "6/7 Explore View Mode" "Choose how Explore shows consoles & games (Full Carousel takes a few minutes on big libraries):" "List (Classic Dual-Pane)|Hybrid (Consoles Carousel + Games List)|Full Carousel (Consoles + Games)|Cancel" "List (Classic Dual-Pane)") || { TASK_COMPLETE "Cancelled"; exit 0; }
        case "$EXP_PICK" in
            "Cancel"|"")                             TASK_COMPLETE "Cancelled"; exit 0 ;;
            "Hybrid (Consoles Carousel + Games List)") EXPLORE_MODE="hybrid" ;;
            "Full Carousel (Consoles + Games)")        EXPLORE_MODE="carousel" ;;
            *)                                         EXPLORE_MODE="list" ;;
        esac

        while :; do
            RA_PICK=$(TASK_PROMPT "nrv_ra" "choice" "7/7 RetroArch Theme Sync" "Style RetroArch menus (Ozone, XMB, RGUI) to match NeoRetro Dark & Light (reversible):" "Match Current Menu|Pick Menu Style...|Off" "Match Current Menu") || { DO_RA_THEME=0; RA_DRIVER="keep"; break; }
            case "$RA_PICK" in
                "Match Current Menu") DO_RA_THEME=1; RA_DRIVER="keep"; break ;;
                "Pick Menu Style...")
                    RA_DRV_PICK=$(TASK_PROMPT "nrv_ra_drv" "choice" "7/7 RetroArch Menu Style" "Choose RetroArch menu style and apply NeoRetro theme:" "Ozone|XMB|RGUI|Back" "Ozone") || RA_DRV_PICK="Back"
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
THEME_DARK="$THEME_DARK_NAME"
THEME_LIGHT="$THEME_LIGHT_NAME"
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
    run_with_status python3 -u "$COMP_DIR/smart_folder_matcher.py" || TASK_STATUS "Warning: Smart Folder Matcher reported an error."
fi

# NeoRetro cards are full-screen overlays; line up muOS box art geometry once
if [ "$DO_FOLDERS" = "1" ] || [ "$DO_COLL" = "1" ] || [ "$DO_SCRAPPY" = "1" ]; then
    TASK_STATUS "Lining up box art with NeoRetro cards..."
    if [ -f "$COMP_DIR/boxart_geometry.py" ]; then
        run_with_status python3 -u "$COMP_DIR/boxart_geometry.py" --apply || TASK_STATUS "Warning: Box art geometry check skipped or incomplete."
    fi
fi

EXPLORE_SUMMARY="Explore: $EXPLORE_MODE"
if [ "$EXPLORE_MODE" != "list" ] || [ -f "$BK_DIR/gridmodecontent.orig" ]; then
    TASK_STATUS "Applying Explore View Mode ($EXPLORE_MODE)..."
    if ! run_with_status python3 -u "$COMP_DIR/carousel_grid_builder.py" --mode "$EXPLORE_MODE"; then
        EXPLORE_SUMMARY="Explore: Failed (previous layout kept)"
        TASK_STATUS "Explore mode switch failed; previous layout preserved."
    fi
fi

if [ "$DO_PERSONALIZE" = "1" ]; then
    TASK_STATUS "Personalizing splashes, Explore icon & PortMaster for $DEV_NAME..."
    run_with_status python3 -u "$COMP_DIR/device_personalizer.py" --apply || TASK_STATUS "Warning: Device personalizer reported an error."
    if command -v UPDATE_BOOTLOGO >/dev/null 2>&1; then
        UPDATE_BOOTLOGO 2>/dev/null || true
    fi
fi

if [ "$DO_VISUAL" = "1" ]; then
    TASK_STATUS "Applying instant boxart & clean History preset..."
    for K in boxarttransition savescreenshot; do
        P="/opt/muos/config/visual/$K"
        if [ -L "$P" ] || [ -L "$BK_DIR/$K.orig" ] || [ -L "$BK_DIR/$K.absent" ]; then
            continue
        fi
        if [ -f "$P" ] && [ ! -f "$BK_DIR/$K.orig" ] && [ ! -f "$BK_DIR/$K.absent" ]; then
            cp -- "$P" "$BK_DIR/$K.orig"
        elif [ ! -e "$P" ] && [ ! -f "$BK_DIR/$K.orig" ] && [ ! -f "$BK_DIR/$K.absent" ]; then
            printf "absent\n" > "$BK_DIR/$K.absent" 2>/dev/null || true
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

RA_SUMMARY="RetroArch: Off"
if [ "$DO_RA_THEME" = "1" ] && [ -f "$COMP_DIR/retroarch_theme_sync.py" ]; then
    TASK_STATUS "Syncing RetroArch themes (Ozone, XMB, RGUI)..."
    RA_OUT=$(python3 "$COMP_DIR/retroarch_theme_sync.py" --apply --mode auto --accent auto --driver "$RA_DRIVER" 2>&1)
    RA_RC=$?
    if [ "$RA_RC" -eq 0 ]; then
        RA_SUMMARY="RetroArch: Synced"
        [ -n "$RA_OUT" ] && TASK_STATUS "$RA_OUT"
    elif [ "$RA_RC" -eq 2 ]; then
        RA_SUMMARY="RetroArch: Postponed (running)"
        TASK_STATUS "RetroArch is running; close game and re-run RetroArch Theme task."
    else
        RA_SUMMARY="RetroArch: Failed (see above)"
        TASK_STATUS "RetroArch sync failed: $RA_OUT"
    fi
elif [ "$DO_RA_THEME" = "0" ] && [ -f "$BK_DIR/retroarch_orig.json" ] && [ -f "$COMP_DIR/retroarch_theme_sync.py" ]; then
    TASK_STATUS "Restoring original RetroArch theme settings..."
    if ! MSG=$(python3 "$COMP_DIR/retroarch_theme_sync.py" --restore 2>&1); then
        TASK_ERROR "retroarch_restore_failed" "$MSG"
        TASK_COMPLETE "RetroArch restore failed."
        exit 1
    fi
    RA_SUMMARY="RetroArch: Restored"
fi

if [ "$DO_COLL" = "1" ]; then
    TASK_STATUS "Rendering live Collection artwork & starting watcher..."
    run_with_status python3 -u "$COMP_DIR/neoretro_coll_daemon.py" --force || TASK_STATUS "Warning: Collection renderer reported an error."
    sh /run/muos/storage/init/neoretro-coll-watch.sh
fi

sync
TASK_COMPLETE "NeoRetro ready ($DEV_NAME | $EXPLORE_SUMMARY | $RA_SUMMARY)"
exit 0
