#!/bin/sh
# HELP: NeoRetro Setup, Explore Style, Game Covers, Check & Repair (Start Here)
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
[ ! -L "$COMP_DIR" ] && [ ! -L "${COMP_DIR%/*}" ] && [ ! -L "${COMP_DIR%/*/*}" ] || exit 1
[ -f "$COMP_DIR/nrv_task.sh" ] && [ ! -L "$COMP_DIR/nrv_task.sh" ] && . "$COMP_DIR/nrv_task.sh"
[ -f "$COMP_DIR/i18n.sh" ] && [ ! -L "$COMP_DIR/i18n.sh" ] && . "$COMP_DIR/i18n.sh"

# Fail closed if Companion was uninstalled or helper files are missing (H4).
if [ ! -d "$COMP_DIR" ] || ! command -v nrv_tr >/dev/null 2>&1 || ! command -v nrv_cleanup_legacy_tasks >/dev/null 2>&1; then
    TASK_BEGIN "neoretro_err" "NeoRetro"
    TASK_ERROR "missing_companion" "NeoRetro Companion is not installed."
    TASK_COMPLETE "NeoRetro Companion is not installed."
    exit 1
fi

if ! nrv_active_theme >/dev/null; then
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
[ -f "$COMP_DIR/prompt_pager.sh" ] && [ ! -L "$COMP_DIR/prompt_pager.sh" ] && . "$COMP_DIR/prompt_pager.sh"

# Remove legacy v1.2.x flat scripts on upgrade.
_NRV_TASK_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
# Keep the count from the self-clean done while sourcing prompt_pager.sh.
_nrv_pre_cleaned=${NRV_LEGACY_CLEANED:-0}
nrv_cleanup_legacy_tasks "$_NRV_TASK_DIR"
NRV_LEGACY_CLEANED=$((${NRV_LEGACY_CLEANED:-0} + _nrv_pre_cleaned))

TASK_BEGIN "neoretro_hub" "$(nrv_tr app_title)"
if [ "${NRV_LEGACY_CLEANED:-0}" -gt 0 ]; then
    NRV_RELOAD_NEEDED=1
    TASK_STATUS "$(nrv_tr legacy_cleaned "$NRV_LEGACY_CLEANED")"
fi

if ! command -v python3 >/dev/null 2>&1 || ! command -v magick >/dev/null 2>&1; then
    TASK_ERROR "missing_deps" "$(nrv_tr missing_deps)"
    TASK_COMPLETE "$(nrv_tr missing_deps)"
    exit 1
fi

if ! _upgrade=$(python3 "$COMP_DIR/device_personalizer.py" --refresh-upgrade); then
    _msg=$(nrv_tr upgrade_failed)
    TASK_ERROR "upgrade_failed" "$_msg"
    TASK_COMPLETE "$_msg"
    exit 1
fi
if [ "$_upgrade" = "refreshed" ]; then
    NRV_RELOAD_NEEDED=1
fi
HW_JSON=$(python3 "$COMP_DIR/device_personalizer.py" --probe 2>/dev/null || echo "{}")
DEV_NAME=$(printf "%s" "$HW_JSON" | python3 -c "import sys,json; print(json.load(sys.stdin).get('display','muOS Handheld'))" 2>/dev/null || echo "muOS Handheld")
RES_STR=$(printf "%s" "$HW_JSON" | python3 -c "import sys,json; print(json.load(sys.stdin).get('res','640x480'))" 2>/dev/null || echo "640x480")
COLL_ROOT="/run/muos/storage/info/collection"

show_reconcile_notice() {
    _l_ok=$(nrv_tr opt_ok)
    case "$NRV_REC_WARN_LINE" in
        "Set Explore Layout Style to Theme Default"*) NRV_REC_WARN_LINE=$(nrv_tr layout_original) ;;
        "Cannot read the muOS Explore layout"*) NRV_REC_WARN_LINE=$(nrv_tr layout_invalid) ;;
    esac
    if [ "$NRV_REC_RC" -ne 0 ] || [ "$NRV_REC_OK" != "1" ]; then
        _err_txt="$NRV_REC_WARN_LINE"
        if [ "$NRV_REC_ERR" = "non_neoretro_theme" ]; then
            _err_txt=$(nrv_tr plan_non_nr "${_act_theme:-unknown}")
        elif [ -z "$_err_txt" ]; then
            _err_txt=$(nrv_tr step_failed "$NRV_REC_RC")
        fi
        TASK_ERROR "reconcile_failed" "$_err_txt"
        TASK_PROMPT "nrv_rec_err" "choice" "$(nrv_tr err_title)" "$_err_txt" "$_l_ok" "$_l_ok" >/dev/null 2>&1 || true
        return 1
    fi
    if [ "$NRV_REC_RA" = "postponed_running" ]; then
        TASK_PROMPT "nrv_ra_post" "choice" "$(nrv_tr warn_title)" "$(nrv_tr ra_postponed)" "$_l_ok" "$_l_ok" >/dev/null 2>&1 || true
        return 0
    fi
    if [ "${NRV_REC_WARN_CNT:-0}" -gt 0 ]; then
        _w_msg=$(nrv_tr done_warn "$NRV_REC_WARN_CNT")
        [ -n "$NRV_REC_WARN_LINE" ] && _w_msg="${_w_msg} ${NRV_REC_WARN_LINE}"
        TASK_PROMPT "nrv_rec_warn" "choice" "$(nrv_tr warn_title)" "$_w_msg" "$_l_ok" "$_l_ok" >/dev/null 2>&1 || true
    fi
    return 0
}

prompt_wrap_covers() {
    TASK_STATUS "$(nrv_tr scanning_covers)"
    _raw_list=$(python3 "$COMP_DIR/bulk_game_framer.py" --list 2>/dev/null)
    _list_rc=$?
    if [ "$_list_rc" -ne 0 ]; then
        _l_ok=$(nrv_tr opt_ok)
        _err=$(nrv_tr step_failed "$_list_rc")
        TASK_PROMPT "nrv_cov_err" "choice" "$(nrv_tr err_title)" "$_err" "$_l_ok" "$_l_ok" >/dev/null 2>&1 || true
        return 1
    fi
    _sys_list=$(printf "%s\n" "$_raw_list" | neoretro_format_frame_list)
    if [ -z "$_sys_list" ]; then
        TASK_STATUS "$(nrv_tr cov_none)"
        return 0
    fi
    _total_cnt=$(printf "%s\n" "$_raw_list" | awk -F'|' 'NF>=2{s+=$2} END{print s+0}')
    _l_all=$(nrv_tr opt_wrap_all "$_total_cnt")
    _l_frame_all=$(nrv_tr frame_all_lbl "$_total_cnt")
    _l_pick=$(nrv_tr opt_wrap_pick)
    _l_keep=$(nrv_tr opt_keep_raw)
    _ans=$(TASK_PROMPT "nrv_cov_act" "choice" "$(nrv_tr cov_title)" "$(nrv_tr cov_msg "$_total_cnt")" "${_l_all}|${_l_pick}|${_l_keep}" "$_l_keep") || return 0
    _wrap_rc=0
    if [ "$_ans" = "$_l_all" ]; then
        TASK_STATUS "$(nrv_tr wrapping)"
        nrv_run_with_status python3 -u "$COMP_DIR/bulk_game_framer.py" --all
        _wrap_rc=$?
        NRV_RELOAD_NEEDED=1
        sync
    elif [ "$_ans" = "$_l_pick" ]; then
        _l_cancel=$(nrv_tr opt_back)
        neoretro_prompt_page "nrv_f_sys" "$(nrv_tr cov_title)" "$(nrv_tr cov_msg "$_total_cnt")" "$_sys_list" "$_l_cancel"
        if [ "$NRV_PROMPT_STATUS" = "ok" ] && [ -n "$NRV_PROMPT_PICK" ]; then
            case "$NRV_PROMPT_PICK" in
                "$_l_frame_all"|"Frame All Systems ("*)
                    TASK_STATUS "$(nrv_tr wrapping)"
                    nrv_run_with_status python3 -u "$COMP_DIR/bulk_game_framer.py" --all
                    _wrap_rc=$?
                    ;;
                *)
                    _sys_name=$(neoretro_parse_frame_pick "$NRV_PROMPT_PICK")
                    case "$_sys_name" in
                        ""|"."|".."|-*|*/*|*\\*) return 0 ;;
                    esac
                    TASK_STATUS "$(nrv_tr wrapping)"
                    nrv_run_with_status python3 -u "$COMP_DIR/bulk_game_framer.py" --system="$_sys_name"
                    _wrap_rc=$?
                    ;;
            esac
            NRV_RELOAD_NEEDED=1
            sync
        fi
    fi
    if [ "$_wrap_rc" -ne 0 ]; then
        _l_ok=$(nrv_tr opt_ok)
        _err=$(nrv_tr step_failed "$_wrap_rc")
        TASK_ERROR "wrap_failed" "$_err"
        TASK_PROMPT "nrv_wrap_err" "choice" "$(nrv_tr err_title)" "$_err" "$_l_ok" "$_l_ok" >/dev/null 2>&1 || true
        return 1
    fi
    return 0
}

run_preset() {
    _preset="$1"
    _plan_json=$(python3 "$COMP_DIR/nrv_reconcile.py" --plan --preset "$_preset" --json 2>/dev/null || echo "{}")
    _blocked=$(printf "%s" "$_plan_json" | python3 -c "import sys,json; print(json.load(sys.stdin).get('blocked_reason') or '')" 2>/dev/null || echo "")
    _act_theme=$(printf "%s" "$_plan_json" | python3 -c "import sys,json; print(json.load(sys.stdin).get('active_theme') or 'unknown')" 2>/dev/null || echo "unknown")

    if [ "$_blocked" = "non_neoretro_theme" ]; then
        _l_ok=$(nrv_tr opt_ok)
        _msg=$(nrv_tr plan_non_nr "$_act_theme")
        TASK_STATUS "$_msg"
        TASK_PROMPT "nrv_non_nr" "choice" "$(nrv_tr warn_title)" "$_msg" "$_l_ok" "$_l_ok" >/dev/null 2>&1 || true
        return 1
    fi

    if [ "$_preset" = "gentle" ]; then
        _p_msg=$(nrv_tr plan_gentle "$DEV_NAME")
    else
        case "$(cat /opt/muos/config/system/version 2>/dev/null)" in
            2612*) _p_msg=$(nrv_tr plan_screenshots_2612 "$DEV_NAME") ;;
            *) _p_msg=$(nrv_tr plan_screenshots "$DEV_NAME") ;;
        esac
    fi
    _l_cont=$(nrv_tr opt_continue)
    _l_back=$(nrv_tr opt_back)
    _ok=$(TASK_PROMPT "nrv_plan_ok" "confirm" "$(nrv_tr plan_title)" "$_p_msg" "${_l_cont}|${_l_back}" "$_l_back") || return 0
    [ "$_ok" = "$_l_cont" ] || return 0

    TASK_STATUS "$(nrv_tr applying)"
    nrv_apply_reconcile --apply --preset "$_preset" --json
    NRV_RELOAD_NEEDED=1
    sync
    if ! show_reconcile_notice; then
        return 1
    fi
    if [ "$_preset" = "screenshots" ] && [ "${NRV_REC_UNFRAMED:-0}" -gt 0 ]; then
        prompt_wrap_covers
    fi
    return 0
}

menu_explore() {
    _l_list=$(nrv_tr opt_exp_list)
    _l_hyb=$(nrv_tr opt_exp_hybrid)
    _l_car=$(nrv_tr opt_exp_carousel)
    _l_back=$(nrv_tr opt_back)
    _pick=$(TASK_PROMPT "nrv_exp" "choice" "$(nrv_tr exp_title)" "$(nrv_tr exp_msg)" "${_l_hyb}|${_l_list}|${_l_car}|${_l_back}" "$_l_back") || return 0
    case "$_pick" in
        "$_l_list") _mode="list" ;;
        "$_l_hyb")  _mode="hybrid" ;;
        "$_l_car")  _mode="carousel" ;;
        *) return 0 ;;
    esac
    TASK_STATUS "$(nrv_tr applying)"
    nrv_apply_reconcile --apply --only explore --explore-mode "$_mode" --json
    NRV_RELOAD_NEEDED=1
    sync
    show_reconcile_notice
}

menu_daynight() {
    _l_std=$(nrv_tr opt_dn_std)
    _l_man=$(nrv_tr opt_dn_manual)
    _l_off=$(nrv_tr opt_dn_off)
    _l_back=$(nrv_tr opt_back)
    _pick=$(TASK_PROMPT "nrv_dn" "choice" "$(nrv_tr dn_title)" "$(nrv_tr dn_msg)" "${_l_std}|${_l_man}|${_l_off}|${_l_back}" "$_l_back") || return 0
    case "$_pick" in
        "$_l_std") _en=1; _dnm="auto" ;;
        "$_l_man") _en=0; _dnm="manual" ;;
        "$_l_off")
            TASK_STATUS "$(nrv_tr applying)"
            nrv_apply_reconcile --apply --only daynight --set "ENABLE_DAYNIGHT=0" --set "DAYNIGHT_MODE=off" --json
            NRV_RELOAD_NEEDED=1
            sync
            show_reconcile_notice
            return 0
            ;;
        *) return 0 ;;
    esac
    _l_rose=$(nrv_tr opt_acc_rose)
    _l_cyan=$(nrv_tr opt_acc_cyan)
    _l_amber=$(nrv_tr opt_acc_amber)
    _apick=$(TASK_PROMPT "nrv_acc" "choice" "$(nrv_tr acc_title)" "$(nrv_tr acc_msg)" "${_l_rose}|${_l_cyan}|${_l_amber}|${_l_back}" "$_l_back") || return 0
    case "$_apick" in
        "$_l_rose")  _da="Dark";       _la="Light" ;;
        "$_l_cyan")  _da="Dark_Cyan";  _la="Light_Jade" ;;
        "$_l_amber") _da="Dark_Amber"; _la="Light_Cobalt" ;;
        "$_l_back"|*) return 0 ;;
    esac
    TASK_STATUS "$(nrv_tr applying)"
    nrv_apply_reconcile --apply --only daynight --set "ENABLE_DAYNIGHT=$_en" --set "DAYNIGHT_MODE=$_dnm" --set "DARK_ALT=$_da" --set "LIGHT_ALT=$_la" --json
    NRV_RELOAD_NEEDED=1
    sync
    show_reconcile_notice
}

menu_retroarch() {
    _cur_drv=$(python3 "$COMP_DIR/retroarch_theme_sync.py" --status 2>/dev/null | python3 -c "import sys,json; print(json.load(sys.stdin).get('menu_driver','ozone'))" 2>/dev/null || echo "ozone")
    _l_keep=$(nrv_tr opt_ra_keep "$_cur_drv")
    _l_pick=$(nrv_tr opt_ra_pick)
    _l_off=$(nrv_tr opt_ra_off)
    _l_back=$(nrv_tr opt_back)
    _pick=$(TASK_PROMPT "nrv_ra" "choice" "$(nrv_tr ra_title)" "$(nrv_tr ra_msg)" "${_l_keep}|${_l_pick}|${_l_off}|${_l_back}" "$_l_back") || return 0
    if [ "$_pick" = "$_l_keep" ]; then
        TASK_STATUS "$(nrv_tr applying)"
        nrv_apply_reconcile --apply --only ra --set "ENABLE_RA_THEME=1" --ra-driver keep --json
        sync
        show_reconcile_notice
    elif [ "$_pick" = "$_l_pick" ]; then
        _dp=$(TASK_PROMPT "nrv_ra_drv" "choice" "$(nrv_tr ra_title)" "$(nrv_tr ra_msg)" "Ozone|XMB|RGUI|${_l_back}" "$_l_back") || return 0
        case "$_dp" in
            Ozone) _drv="ozone" ;;
            XMB)   _drv="xmb" ;;
            RGUI)  _drv="rgui" ;;
            *) return 0 ;;
        esac
        TASK_STATUS "$(nrv_tr applying)"
        nrv_apply_reconcile --apply --only ra --set "ENABLE_RA_THEME=1" --ra-driver "$_drv" --json
        sync
        show_reconcile_notice
    elif [ "$_pick" = "$_l_off" ]; then
        TASK_STATUS "$(nrv_tr applying)"
        nrv_apply_reconcile --apply --only ra --set "ENABLE_RA_THEME=0" --json
        sync
        show_reconcile_notice
    fi
}

menu_collections() {
    _colls=$(python3 - <<'PY'
from pathlib import Path
root = Path("/run/muos/storage/info/collection")
names = []
if root.is_dir() and not root.is_symlink():
    for d in sorted(root.iterdir()):
        n = d.name
        if not d.is_symlink() and d.is_dir() and not n.startswith((".", "-")) and "|" not in n and "/" not in n:
            names.append(n)
print("|".join(names))
PY
    )
    [ -n "$_colls" ] || return 0
    _l_back=$(nrv_tr opt_back)
    neoretro_prompt_page "nrv_c_pick" "$(nrv_tr opt_collections)" "$(nrv_tr opt_collections)" "$_colls" "$_l_back"
    [ "$NRV_PROMPT_STATUS" = "ok" ] && [ -n "$NRV_PROMPT_PICK" ] || return 0
    _cname="$NRV_PROMPT_PICK"
    neoretro_prompt_page "nrv_c_lay" "$(nrv_tr coll_lay_title)" "$_cname" "Auto (1-4)|1 Hero|2 Split|3 Tiles|4 Mosaic" "$_l_back"
    [ "$NRV_PROMPT_STATUS" = "ok" ] || return 0
    _lay_code="auto"
    case "$NRV_PROMPT_PICK" in
        "1 Hero")   _lay_code="1" ;;
        "2 Split")  _lay_code="2" ;;
        "3 Tiles")  _lay_code="3" ;;
        "4 Mosaic") _lay_code="4" ;;
    esac
    _l_acc_auto=$(nrv_tr opt_acc_auto)
    _l_rose=$(nrv_tr opt_acc_rose)
    _l_cyan=$(nrv_tr opt_acc_cyan)
    _l_amber=$(nrv_tr opt_acc_amber)
    neoretro_prompt_page "nrv_c_acc" "$(nrv_tr coll_acc_title)" "$_cname" "${_l_acc_auto}|${_l_rose}|${_l_cyan}|${_l_amber}" "$_l_back"
    [ "$NRV_PROMPT_STATUS" = "ok" ] || return 0
    _acc_hex=""
    case "$NRV_PROMPT_PICK" in
        "$_l_rose")  _acc_hex="0" ;;
        "$_l_cyan")  _acc_hex="1" ;;
        "$_l_amber") _acc_hex="2" ;;
    esac
    python3 - "$COLL_ROOT" "$_cname" "$_lay_code" "$_acc_hex" <<'PY'
import json, os, sys, tempfile
from pathlib import Path

root = Path(sys.argv[1]).resolve()
cname = sys.argv[2]
lay_code = sys.argv[3]
acc_hex = sys.argv[4]

coll_dir = root / cname
if coll_dir.is_symlink() or not coll_dir.is_dir() or coll_dir.resolve().parent != root:
    raise SystemExit(1)

canon = coll_dir / ".neoretro.json"
legacy = root / f"{cname}.neoretro.json"
if canon.is_symlink():
    raise SystemExit(1)

data = {}
for src in (legacy, canon):
    if src.is_file() and not src.is_symlink():
        try:
            loaded = json.loads(src.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                data.update(loaded)
        except (OSError, ValueError):
            pass

data["layout"] = lay_code
if acc_hex:
    data["accent"] = acc_hex
else:
    data.pop("accent", None)

fd, tmp = tempfile.mkstemp(prefix=".neoretro.", dir=str(coll_dir))
try:
    with os.fdopen(fd, "w", encoding="utf-8") as fp:
        fp.write(json.dumps(data, indent=2) + "\n")
        fp.flush()
        os.fsync(fp.fileno())
    os.chmod(tmp, 0o644)
    os.replace(tmp, canon)
except BaseException:
    Path(tmp).unlink(missing_ok=True)
    raise

if legacy.is_file() and not legacy.is_symlink():
    try:
        legacy.unlink()
    except OSError:
        pass
PY
    _wr_rc=$?
    if [ "$_wr_rc" -ne 0 ]; then
        _l_ok=$(nrv_tr opt_ok)
        _err=$(nrv_tr step_failed "$_wr_rc")
        TASK_PROMPT "nrv_c_err" "choice" "$(nrv_tr err_title)" "$_err" "$_l_ok" "$_l_ok" >/dev/null 2>&1 || true
        return 1
    fi
    nrv_run_with_status python3 -u "$COMP_DIR/neoretro_coll_daemon.py" --force --collection="$_cname"
    _c_rc=$?
    NRV_RELOAD_NEEDED=1
    sync
    if [ "$_c_rc" -ne 0 ]; then
        _l_ok=$(nrv_tr opt_ok)
        _err=$(nrv_tr step_failed "$_c_rc")
        TASK_ERROR "coll_failed" "$_err"
        TASK_PROMPT "nrv_c_err2" "choice" "$(nrv_tr err_title)" "$_err" "$_l_ok" "$_l_ok" >/dev/null 2>&1 || true
        return 1
    fi
    return 0
}

menu_repair() {
    TASK_STATUS "$(nrv_tr checking)"
    _h_json=$(python3 "$COMP_DIR/nrv_reconcile.py" --check --json 2>/dev/null || echo "{}")
    _exp_json=$(python3 "$COMP_DIR/carousel_grid_builder.py" --status --json 2>/dev/null || echo "{}")
    _parsed=$(printf "%s" "$_h_json" | python3 -c '
import sys, json
d = json.load(sys.stdin)
issues = d.get("issues") or []
fix_cnt = len([i for i in issues if i.get("fixable")])
opt_fix = 1 if any(i.get("optional_global_fix") for i in issues) else 0
lw = d.get("last_warnings") or []
lw_first = str(lw[0]).replace("\n", " ").replace("|", "/")[:90] if lw else ""
print(d.get("active_theme") or "unknown")
print(d.get("explore_mode") or "list")
print(fix_cnt)
print(opt_fix)
print(len(lw))
print(lw_first)
' 2>/dev/null || printf "unknown\nlist\n0\n0\n0\n\n")
    _theme=$(printf "%s\n" "$_parsed" | sed -n '1p')
    _emode=$(printf "%s\n" "$_parsed" | sed -n '2p')
    _iss_cnt=$(printf "%s\n" "$_parsed" | sed -n '3p')
    _opt_fix=$(printf "%s\n" "$_parsed" | sed -n '4p')
    _lw_cnt=$(printf "%s\n" "$_parsed" | sed -n '5p')
    _lw_first=$(printf "%s\n" "$_parsed" | sed -n '6p')
    _unk_ng=$(printf "%s" "$_exp_json" | python3 -c "import sys,json; print(int(json.load(sys.stdin).get('unknown_nogrid_count') or 0))" 2>/dev/null || echo 0)

    _warn_note=""
    if [ "${_lw_cnt:-0}" -gt 0 ]; then
        _warn_note=" $(nrv_tr last_warns "$_lw_cnt" "$_lw_first")"
    fi

    _l_back=$(nrv_tr opt_back)
    if [ "${_iss_cnt:-0}" -eq 0 ] && [ "${_unk_ng:-0}" -eq 0 ] && [ "${_opt_fix:-0}" -eq 0 ]; then
        TASK_PROMPT "nrv_rep_ok" "choice" "$(nrv_tr repair_title)" "$(nrv_tr repair_ok "$_theme" "$_emode")${_warn_note}" "${_l_back}" "$_l_back" >/dev/null 2>&1 || true
        return 0
    fi
    _l_fix=$(nrv_tr opt_fix_now)
    _l_scale=$(nrv_tr opt_fix_scale)
    _l_cl=$(nrv_tr opt_clean_ng "$_unk_ng")
    _opts=""
    [ "${_iss_cnt:-0}" -gt 0 ] && _opts="$_l_fix"
    if [ "${_opt_fix:-0}" -eq 1 ]; then
        _opts="${_opts:+${_opts}|}${_l_scale}"
    fi
    if [ "${_unk_ng:-0}" -gt 0 ]; then
        _opts="${_opts:+${_opts}|}${_l_cl}"
    fi
    _opts="${_opts:+${_opts}|}${_l_back}"
    _show_cnt=$(( ${_iss_cnt:-0} + ${_opt_fix:-0} ))
    [ "$_show_cnt" -eq 0 ] && _show_cnt="${_unk_ng:-0}"
    _pick=$(TASK_PROMPT "nrv_rep_act" "choice" "$(nrv_tr repair_title)" "$(nrv_tr repair_fix "$_show_cnt")${_warn_note}" "$_opts" "$_l_back") || return 0
    _rep_rc=0
    if [ "${_unk_ng:-0}" -gt 0 ] && [ "$_pick" = "$_l_cl" ]; then
        nrv_run_with_status python3 "$COMP_DIR/carousel_grid_builder.py" --repair --clean-unknown-nogrid
        _rep_rc=$?
        NRV_RELOAD_NEEDED=1
        sync
    elif [ "${_opt_fix:-0}" -eq 1 ] && [ "$_pick" = "$_l_scale" ]; then
        TASK_STATUS "$(nrv_tr repairing)"
        nrv_apply_reconcile --repair --fix-boxart --json
        NRV_RELOAD_NEEDED=1
        sync
        show_reconcile_notice
        return $?
    elif [ "$_pick" = "$_l_fix" ]; then
        TASK_STATUS "$(nrv_tr repairing)"
        nrv_apply_reconcile --repair --json
        NRV_RELOAD_NEEDED=1
        sync
        show_reconcile_notice
        return $?
    fi
    if [ "$_rep_rc" -ne 0 ]; then
        _l_ok=$(nrv_tr opt_ok)
        _err=$(nrv_tr step_failed "$_rep_rc")
        TASK_ERROR "repair_failed" "$_err"
        TASK_PROMPT "nrv_rep_err" "choice" "$(nrv_tr err_title)" "$_err" "$_l_ok" "$_l_ok" >/dev/null 2>&1 || true
        return 1
    fi
    return 0
}

menu_change_look() {
    while :; do
        _l_exp=$(nrv_tr opt_explore)
        _l_cov=$(nrv_tr opt_covers)
        _l_dn=$(nrv_tr opt_daynight)
        _l_back=$(nrv_tr opt_back)
        _pick=$(TASK_PROMPT "nrv_look" "choice" "$(nrv_tr look_title)" "$(nrv_tr look_msg)" "${_l_exp}|${_l_cov}|${_l_dn}|${_l_back}" "$_l_back") || return 0
        case "$_pick" in
            "$_l_exp") menu_explore ;;
            "$_l_cov") prompt_wrap_covers ;;
            "$_l_dn")  menu_daynight ;;
            *)         return 0 ;;
        esac
    done
}

menu_support() {
    _l_back=$(nrv_tr opt_back)
    _l_save=$(nrv_tr support_save)
    _pick=$(TASK_PROMPT "nrv_support" "choice" "$(nrv_tr opt_support)" "$(nrv_tr support_msg)" "${_l_save}|${_l_back}" "$_l_back") || return 0
    [ "$_pick" = "$_l_save" ] || return 0
    _shot_name="muOS_$(date +%Y%m%d_%H%M)_$(date +%S)$$.png"
    _shot_dir="/run/muos/storage/screenshot"
    if [ -f "$COMP_DIR/support-qr.png" ] && mkdir -p "$_shot_dir" && (set -C; { cat "$COMP_DIR/support-qr.png" || { rm -f -- "$_shot_dir/$_shot_name"; exit 1; }; } > "$_shot_dir/$_shot_name") 2>/dev/null; then
        _msg=$(nrv_tr support_saved "$_shot_name")
    else
        _msg=$(nrv_tr support_failed)
    fi
    TASK_PROMPT "nrv_support_result" "choice" "$(nrv_tr opt_support)" "$_msg" "$_l_back" "$_l_back" >/dev/null 2>&1 || true
}

menu_extras() {
    while :; do
        _l_pre=$(nrv_tr opt_switch_preset)
        _l_ra=$(nrv_tr opt_retroarch)
        _l_col=$(nrv_tr opt_collections)
        _l_sup=$(nrv_tr opt_support)
        _l_back=$(nrv_tr opt_back)
        neoretro_prompt_page "nrv_ext" "$(nrv_tr opt_extras)" "$(nrv_tr look_msg)" "${_l_pre}|${_l_ra}|${_l_col}|${_l_sup}" "$_l_back" || return 0
        [ "$NRV_PROMPT_STATUS" = "ok" ] || return 0
        _pick=$NRV_PROMPT_PICK
        case "$_pick" in
            "$_l_pre")
                _l_sc=$(nrv_tr opt_screenshots)
                _l_ge=$(nrv_tr opt_gentle)
                _pp=$(TASK_PROMPT "nrv_sw_p" "choice" "$(nrv_tr opt_switch_preset)" "$(nrv_tr first_msg "$DEV_NAME" "$RES_STR")" "${_l_sc}|${_l_ge}|${_l_back}" "$_l_back") || continue
                case "$_pp" in
                    "$_l_sc") run_preset screenshots ;;
                    "$_l_ge") run_preset gentle ;;
                esac
                ;;
            "$_l_ra")  menu_retroarch ;;
            "$_l_col") menu_collections ;;
            "$_l_sup") menu_support ;;
            *)         return 0 ;;
        esac
    done
}

if [ ! -f "$NRV_CFG" ]; then
    _l_sc=$(nrv_tr opt_screenshots)
    _l_ge=$(nrv_tr opt_gentle)
    _l_cu=$(nrv_tr opt_customize)
    _l_ex=$(nrv_tr opt_exit)
    _first=$(TASK_PROMPT "nrv_first" "choice" "$(nrv_tr app_title)" "$(nrv_tr first_msg "$DEV_NAME" "$RES_STR")" "${_l_sc}|${_l_ge}|${_l_cu}|${_l_ex}" "$_l_ex") || _first="$_l_ex"
    case "$_first" in
        "$_l_sc") run_preset screenshots ;;
        "$_l_ge") run_preset gentle ;;
        "$_l_cu") menu_change_look ;;
        *)        TASK_COMPLETE "$(nrv_tr cancelled)"; exit 0 ;;
    esac
elif ! grep -q '^PRESET=' "$NRV_CFG" 2>/dev/null; then
    _l_un=$(nrv_tr opt_upg_now)
    _l_ge=$(nrv_tr opt_gentle)
    _l_sk=$(nrv_tr opt_upg_skip)
    _upg=$(TASK_PROMPT "nrv_upg" "choice" "$(nrv_tr upg_title)" "$(nrv_tr upg_msg)" "${_l_un}|${_l_ge}|${_l_sk}" "$_l_sk") || _upg="$_l_sk"
    case "$_upg" in
        "$_l_un") run_preset screenshots ;;
        "$_l_ge") run_preset gentle ;;
    esac
fi

while :; do
    _h_json=$(python3 "$COMP_DIR/nrv_reconcile.py" --check --json 2>/dev/null || echo "{}")
    _theme=$(printf "%s" "$_h_json" | python3 -c "import sys,json; print(json.load(sys.stdin).get('active_theme') or 'unknown')" 2>/dev/null || echo "unknown")
    _emode=$(printf "%s" "$_h_json" | python3 -c "import sys,json; print(json.load(sys.stdin).get('explore_mode') or 'list')" 2>/dev/null || echo "list")

    _l_look=$(nrv_tr opt_change_look)
    _l_rep=$(nrv_tr opt_check_repair)
    _l_ext=$(nrv_tr opt_extras)
    _l_ex=$(nrv_tr opt_exit)
    _hub=$(TASK_PROMPT "nrv_hub" "choice" "$(nrv_tr app_title)" "$(nrv_tr hub_msg "$_theme" "$_emode")" "${_l_look}|${_l_rep}|${_l_ext}|${_l_ex}" "$_l_ex") || break
    case "$_hub" in
        "$_l_look") menu_change_look ;;
        "$_l_rep")  menu_repair ;;
        "$_l_ext")  menu_extras ;;
        *)          break ;;
    esac
done

if [ "$NRV_RELOAD_NEEDED" = "1" ]; then
    nrv_mark_frontend_reload
    TASK_COMPLETE "$(nrv_tr done_reload)"
else
    TASK_COMPLETE "$(nrv_tr done_ok)"
fi
exit 0
