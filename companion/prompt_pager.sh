#!/bin/sh
# Paginated TASK_PROMPT helper respecting muOS 2606.0 TASK_OPTION_MAX = 4.
# shellcheck disable=SC2034

NRV_PROMPT_PICK=""

neoretro_prompt_page() {
    _nrv_id="$1"
    _nrv_title="$2"
    _nrv_msg="$3"
    _nrv_raw="$4"
    _nrv_cancel="$5"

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
        NRV_PROMPT_PICK="$_nrv_cancel"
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
        [ -n "$_nrv_ans" ] || _nrv_ans="$_nrv_cancel"
        NRV_PROMPT_PICK="$_nrv_ans"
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
        _nrv_next="Next ($_nrv_page/$_nrv_pages)"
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
        fi
        [ -n "$_nrv_ans" ] || _nrv_ans="$_nrv_cancel"
        NRV_PROMPT_PICK="$_nrv_ans"
        return 0
    done
}
