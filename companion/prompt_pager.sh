#!/bin/sh
# Paginated TASK_PROMPT helper respecting muOS 2606.0 TASK_OPTION_MAX = 4.
# shellcheck disable=SC2034

NRV_PROMPT_PICK=""
NRV_PROMPT_STATUS="cancel"

neoretro_prompt_page() {
    _nrv_id="$1"
    _nrv_title="$2"
    _nrv_msg="$3"
    _nrv_raw="$4"
    _nrv_cancel="$5"

    NRV_PROMPT_PICK="$_nrv_cancel"
    NRV_PROMPT_STATUS="cancel"

    case "$-" in
        *f*) _nrv_had_f=1 ;;
        *) _nrv_had_f=0 ;;
    esac
    _nrv_old_ifs="$IFS"
    set -f
    IFS='|'
    # shellcheck disable=SC2086
    set -- $_nrv_raw
    IFS="$_nrv_old_ifs"
    [ "$_nrv_had_f" -eq 1 ] || set +f

    _nrv_total=0
    for _nrv_it in "$@"; do
        [ -n "$_nrv_it" ] && _nrv_total=$((_nrv_total + 1))
    done

    if [ "$_nrv_total" -eq 0 ]; then
        return 0
    fi

    if [ "$_nrv_total" -le 3 ]; then
        _nrv_i1=""
        _nrv_i2=""
        _nrv_i3=""
        _nrv_n=0
        for _nrv_it in "$@"; do
            [ -n "$_nrv_it" ] || continue
            _nrv_n=$((_nrv_n + 1))
            case "$_nrv_n" in
                1) _nrv_i1="$_nrv_it" ;;
                2) _nrv_i2="$_nrv_it" ;;
                3) _nrv_i3="$_nrv_it" ;;
            esac
        done
        _nrv_opts="$_nrv_i1"
        [ -n "$_nrv_i2" ] && _nrv_opts="${_nrv_opts}|${_nrv_i2}"
        [ -n "$_nrv_i3" ] && _nrv_opts="${_nrv_opts}|${_nrv_i3}"
        _nrv_opts="${_nrv_opts}|${_nrv_cancel}"
        _nrv_ans=$(TASK_PROMPT "$_nrv_id" "choice" "$_nrv_title" "$_nrv_msg" "$_nrv_opts" "$_nrv_i1") || _nrv_ans="$_nrv_cancel"
        if [ "$_nrv_ans" = "$_nrv_cancel" ]; then
            NRV_PROMPT_PICK="$_nrv_cancel"
            NRV_PROMPT_STATUS="cancel"
        elif [ "$_nrv_ans" = "$_nrv_i1" ] || { [ -n "$_nrv_i2" ] && [ "$_nrv_ans" = "$_nrv_i2" ]; } || { [ -n "$_nrv_i3" ] && [ "$_nrv_ans" = "$_nrv_i3" ]; }; then
            NRV_PROMPT_PICK="$_nrv_ans"
            NRV_PROMPT_STATUS="ok"
        else
            # Unknown or stale output not belonging to this page -> safe Cancel
            NRV_PROMPT_PICK="$_nrv_cancel"
            NRV_PROMPT_STATUS="cancel"
        fi
        return 0
    fi

    _nrv_pages=$(( (_nrv_total + 1) / 2 ))
    _nrv_page=1
    while :; do
        _nrv_idx1=$(( (_nrv_page - 1) * 2 + 1 ))
        _nrv_idx2=$(( _nrv_idx1 + 1 ))
        _nrv_i1=""
        _nrv_i2=""
        _nrv_n=0
        for _nrv_it in "$@"; do
            [ -n "$_nrv_it" ] || continue
            _nrv_n=$((_nrv_n + 1))
            if [ "$_nrv_n" -eq "$_nrv_idx1" ]; then
                _nrv_i1="$_nrv_it"
            elif [ "$_nrv_n" -eq "$_nrv_idx2" ]; then
                _nrv_i2="$_nrv_it"
                break
            fi
        done

        if [ "$_nrv_page" -eq "$_nrv_pages" ]; then
            if command -v nrv_tr >/dev/null 2>&1; then
                _nrv_next=$(nrv_tr pager_first)
            else
                _nrv_next="First page"
            fi
            if [ "$_nrv_next" = "$_nrv_i1" ] || [ "$_nrv_next" = "$_nrv_i2" ] || [ "$_nrv_next" = "$_nrv_cancel" ]; then
                _nrv_next="${_nrv_next} (1/$_nrv_pages)"
            fi
        else
            if command -v nrv_tr >/dev/null 2>&1; then
                _nrv_next=$(nrv_tr pager_next)
            else
                _nrv_next="Next"
            fi
            if [ "$_nrv_next" = "$_nrv_i1" ] || [ "$_nrv_next" = "$_nrv_i2" ] || [ "$_nrv_next" = "$_nrv_cancel" ]; then
                _nrv_next="${_nrv_next} ($_nrv_page/$_nrv_pages)"
            fi
        fi

        if [ -n "$_nrv_i2" ]; then
            _nrv_opts="${_nrv_i1}|${_nrv_i2}|${_nrv_next}|${_nrv_cancel}"
        else
            _nrv_opts="${_nrv_i1}|${_nrv_next}|${_nrv_cancel}"
        fi
        _nrv_ans=$(TASK_PROMPT "${_nrv_id}_p${_nrv_page}" "choice" "${_nrv_title} (${_nrv_page}/${_nrv_pages})" "$_nrv_msg" "$_nrv_opts" "$_nrv_i1") || _nrv_ans="$_nrv_cancel"

        if [ "$_nrv_ans" = "$_nrv_next" ]; then
            _nrv_page=$((_nrv_page + 1))
            [ "$_nrv_page" -gt "$_nrv_pages" ] && _nrv_page=1
            continue
        elif [ "$_nrv_ans" = "$_nrv_cancel" ]; then
            NRV_PROMPT_PICK="$_nrv_cancel"
            NRV_PROMPT_STATUS="cancel"
            return 0
        elif [ "$_nrv_ans" = "$_nrv_i1" ] || { [ -n "$_nrv_i2" ] && [ "$_nrv_ans" = "$_nrv_i2" ]; }; then
            NRV_PROMPT_PICK="$_nrv_ans"
            NRV_PROMPT_STATUS="ok"
            return 0
        else
            # Unknown or stale output not belonging to this page -> safe Cancel
            NRV_PROMPT_PICK="$_nrv_cancel"
            NRV_PROMPT_STATUS="cancel"
            return 0
        fi
    done
}

# Format `SystemName|Count` lines from `bulk_game_framer.py --list` into numbered
# pipe-separated menu labels ("1. NEC PC Engine (28)") so adjacent TASK_PROMPT buttons
# never share a common prefix in muOS muxtask. Prepends "Frame All Systems (N)" when >1.
neoretro_format_frame_list() {
    _nrv_all_tpl="Frame All Systems (%d)"
    if command -v nrv_tr >/dev/null 2>&1; then
        _nrv_all_tpl=$(nrv_tr frame_all_lbl "%d")
    fi
    awk -F'|' -v all_tpl="$_nrv_all_tpl" '
        NF>=2 {
            idx++
            names[idx] = $1
            counts[idx] = $2 + 0
            total += ($2 + 0)
        }
        END {
            if (idx == 0) exit
            out = ""
            if (idx > 1) {
                out = sprintf(all_tpl, total)
            }
            for (i = 1; i <= idx; i++) {
                item = sprintf("%d. %s (%d)", i, names[i], counts[i])
                out = (out == "") ? item : (out "|" item)
            }
            printf "%s", out
        }
    '
}

# Recover the exact system name from a numbered menu pick ("2. NEC PC Engine CD (8)").
neoretro_parse_frame_pick() {
    printf "%s" "$1" | sed -e 's/^[0-9][0-9]*\. //' -e 's/ ([0-9][0-9]*)$//'
}

# Best-effort self-clean so legacy v1.2.x scripts sourcing this file also
# remove old task entries.
if ! command -v nrv_cleanup_legacy_tasks >/dev/null 2>&1; then
    _nrv_pp_task="/run/muos/storage/init/neoretro-companion/nrv_task.sh"
    if [ -f "$_nrv_pp_task" ] && [ ! -L "$_nrv_pp_task" ]; then
        # shellcheck disable=SC1090,SC1091
        . "$_nrv_pp_task"
    fi
fi
if command -v nrv_cleanup_legacy_tasks >/dev/null 2>&1; then
    nrv_cleanup_legacy_tasks >/dev/null 2>&1 || true
fi
