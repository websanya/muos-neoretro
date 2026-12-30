#!/bin/sh
# NeoRetro Companion v1.3.0 RU/EN auto-localization (POSIX sh).
# All Russian strings use `е`/`Е` only (zero `ё`/`Ё`, zero em-dashes, zero U+202F).
# shellcheck disable=SC2034

nrv_detect_lang() {
    _nrv_lang_file="${MUOS_LANG_FILE:-/opt/muos/config/settings/general/language}"
    _nrv_raw=""
    if [ -f "$_nrv_lang_file" ] && [ ! -L "$_nrv_lang_file" ]; then
        _nrv_raw=$(cat "$_nrv_lang_file" 2>/dev/null || echo "")
    fi
    case "$_nrv_raw" in
        *Russian*|*russian*|*Русский*|*русский*|ru|ru_*|RU*)
            NRV_LANG="ru"
            ;;
        *)
            NRV_LANG="en"
            ;;
    esac
}

nrv_tr() {
    _k="$1"
    if [ "$NRV_LANG" = "ru" ]; then
        case "$_k" in
            app_title)          printf "NeoRetro" ;;
            first_msg)          printf "Консоль %s (%s). Выберите режим настройки:" "$2" "$3" ;;
            hub_msg)            printf "Тема %s, Explore %s. Что сделать?" "$2" "$3" ;;
            opt_screenshots)    printf "Как на скриншотах (рекомендуется)" ;;
            opt_gentle)         printf "Бережно (без системных настроек)" ;;
            opt_customize)      printf "Выбрать вручную…" ;;
            opt_change_look)    printf "Изменить вид…" ;;
            opt_check_repair)   printf "Проверить и починить" ;;
            opt_support)        printf "Об авторе и поддержка" ;;
            support_msg)        printf "Я @websanya. Помогите мне тестировать темы на консолях. https://boosty.to/websanya" ;;
            support_save)       printf "Сохранить QR-код" ;;
            support_saved)      printf "Файл %s сохранен. Откройте «Информация» > «Снимки», выберите его и нажмите A." "$2" ;;
            support_failed)     printf "Не удалось сохранить QR-код. https://boosty.to/websanya" ;;
            opt_extras)         printf "Пресеты и доп. опции…" ;;
            opt_exit)           printf "Выход" ;;
            opt_back)           printf "Назад" ;;
            opt_cancel)         printf "Отмена" ;;
            opt_continue)       printf "Продолжить" ;;
            opt_yes)            printf "Да" ;;
            opt_no)             printf "Нет" ;;
            plan_title)         printf "План настройки" ;;
            plan_screenshots_2612) printf "Включить карусель, карточки папок, заставки %s, обложки справа, мозаики и синхронизацию RetroArch? При первой настройке скроем пустые папки и покажем число элементов." "$2" ;;
            plan_screenshots)   printf "Будет: карусель консолей, карточки папок, заставки под %s, безопасное выравнивание обложек справа (без растяжения), автообложки коллекций и RetroArch. Продолжить?" "$2" ;;
            plan_gentle)        printf "Будет: карусель консолей, карточки папок и заставки под %s. Глобальные настройки muOS, автозапуск и RetroArch не меняются. Продолжить?" "$2" ;;
            activate_first)     printf "Сначала включите NeoRetro Dark или Light в Theme Picker." ;;
            config_failed)      printf "Не удалось открыть настройки Companion. Проверьте config.env." ;;
            upgrade_failed)     printf "Восстановление темы прервано. Проверьте карту и снова откройте настройки NeoRetro." ;;
            layout_original)    printf "Сначала выберите Theme Default в Explore → Layout Style в настройках muOS." ;;
            layout_invalid)     printf "Не удалось прочитать настройки Explore. Проверьте info/layout/global.json." ;;
            plan_non_nr)        printf "Активна тема %s, а не NeoRetro. Сначала включите NeoRetro Dark или Light в Theme Picker." "$2" ;;
            look_title)         printf "Изменить вид" ;;
            look_msg)           printf "Выберите раздел оформления:" ;;
            opt_explore)        printf "Стиль Explore" ;;
            opt_covers)         printf "Обложки игр" ;;
            opt_daynight)       printf "День / Ночь и акценты" ;;
            opt_retroarch)      printf "Меню RetroArch" ;;
            opt_collections)    printf "Коллекции" ;;
            opt_switch_preset)  printf "Сменить пресет" ;;
            exp_title)          printf "Стиль Explore" ;;
            exp_msg)            printf "Как показывать консоли и игры:" ;;
            opt_exp_list)       printf "Список (две колонки)" ;;
            opt_exp_hybrid)     printf "Карусель консолей + список игр" ;;
            opt_exp_carousel)   printf "Полная карусель (дольше на больших базах)" ;;
            cov_title)          printf "Обложки игр" ;;
            cov_msg)            printf "Найдено необрамленных обложек: %s. Оформить их в карточки NeoRetro? (Оригиналы сохраняются в копию.)" "$2" ;;
            opt_wrap_all)       printf "Оформить все (%s)" "$2" ;;
            opt_wrap_pick)      printf "Выбрать систему…" ;;
            opt_keep_raw)       printf "Оставить обычные обложки" ;;
            cov_none)           printf "Необрамленных обложек игр не найдено." ;;
            dn_title)           printf "День / Ночь" ;;
            dn_msg)             printf "Выберите расписание автопереключения тем:" ;;
            opt_dn_std)         printf "Авто (07:00-20:00)" ;;
            opt_dn_manual)      printf "Только вручную" ;;
            opt_dn_off)         printf "Выключить" ;;
            acc_title)          printf "Цвета акцентов" ;;
            acc_msg)            printf "Выберите пару акцентов для Dark / Light:" ;;
            opt_acc_rose)       printf "Rose / Terracotta" ;;
            opt_acc_cyan)       printf "Cyan / Jade" ;;
            opt_acc_amber)      printf "Amber / Cobalt" ;;
            ra_title)           printf "Меню RetroArch" ;;
            ra_msg)             printf "Оформить меню RetroArch в стиле NeoRetro:" ;;
            opt_ra_keep)        printf "Под текущий стиль (%s)" "$2" ;;
            opt_ra_pick)        printf "Выбрать стиль…" ;;
            opt_ra_off)         printf "Вернуть стандартный RetroArch" ;;
            repair_title)       printf "Проверка и починка" ;;
            repair_ok)          printf "Все в порядке. Тема %s, режим %s." "$2" "$3" ;;
            repair_fix)         printf "Найдены замечания (%s). Починить сейчас?" "$2" ;;
            opt_fix_now)        printf "Починить" ;;
            opt_clean_ng)       printf "Убрать лишние .nogrid (%s)" "$2" ;;
            done_reload)        printf "Готово. Меню обновится при выходе." ;;
            done_warn)          printf "Готово с предупреждениями (%s). Подробности в Проверить и починить." "$2" ;;
            done_ok)            printf "Готово." ;;
            cancelled)          printf "Отменено." ;;
            toggle_title)       printf "Переключение Dark / Light" ;;
            toggle_switching)   printf "Переключаю на %s…" "$2" ;;
            toggle_done)        printf "Включена %s. Меню обновится при выходе." "$2" ;;
            scanning_covers)    printf "Проверка обложек игр..." ;;
            uninst_title)       printf "Удаление NeoRetro Companion" ;;
            uninst_msg)         printf "Вернуть исходные обложки и настройки, и удалить NeoRetro Companion?" ;;
            opt_uninst)         printf "Удалить и вернуть копии" ;;
            uninst_restore_failed) printf "Ошибка восстановления. Копии сохранены. Проверьте карту и повторите удаление." ;;
            uninst_saved)       printf "Старые копии сохранены в %s/data" "$2" ;;
            uninst_save_failed) printf "Не удалось перенести резервные копии. Освободите место и повторите удаление." ;;
            uninst_done)        printf "Companion удален, резервные копии восстановлены." ;;
            missing_deps)       printf "На этой сборке muOS не найден python3 или magick." ;;
            applying)           printf "Применяю настройки…" ;;
            checking)           printf "Проверяю состояние…" ;;
            repairing)          printf "Исправляю настройки…" ;;
            wrapping)           printf "Оформляю обложки (не усыпляйте консоль)…" ;;
            upg_title)          printf "Обновление до NeoRetro v1.3" ;;
            upg_msg)            printf "Найдена настройка v1.2. Обновить рамки и выравнивание обложек до v1.3?" ;;
            opt_upg_now)        printf "Обновить до v1.3 (рекомендуется)" ;;
            opt_upg_skip)       printf "Позже" ;;
            opt_fix_scale)      printf "Выровнять обложки справа (47%%)" ;;
            warn_title)         printf "Предупреждение" ;;
            err_title)          printf "Ошибка" ;;
            opt_ok)             printf "ОК" ;;
            pager_next)         printf "Далее" ;;
            pager_first)        printf "В начало" ;;
            frame_all_lbl)      printf "Оформить все (%s)" "$2" ;;
            ra_postponed)       printf "RetroArch сейчас запущен. Закройте игру и примените настройку снова." ;;
            coll_lay_title)     printf "Макет коллекции" ;;
            coll_acc_title)     printf "Акцент коллекции" ;;
            opt_acc_auto)       printf "Как в теме" ;;
            step_failed)        printf "Шаг завершился с ошибкой (код %s)." "$2" ;;
            toggle_missing)     printf "Не найден скрипт neoretro-daynight.sh." ;;
            toggle_failed)      printf "Не удалось переключить тему (код %s)." "$2" ;;
            uninst_ra_rest)     printf "Восстанавливаю настройки RetroArch…" ;;
            uninst_ra_fail)     printf "Ошибка восстановления RetroArch" ;;
            uninst_ra_need_py)  printf "Для восстановления RetroArch нужен python3 и скрипт Companion. Копия сохранена." ;;
            opt_uninst_skip_ra) printf "Пропустить RetroArch и продолжить" ;;
            uninst_ra_skip)     printf "Пропускаю RetroArch (копия сохранена), продолжаю удаление…" ;;
            uninst_stop)        printf "Останавливаю фоновые службы…" ;;
            uninst_restore)     printf "Восстанавливаю заставки, карточки, сетки и настройки…" ;;
            uninst_done_skip)   printf "Companion удален (восстановление RetroArch пропущено, копия сохранена)." ;;
            uninst_ra_cancel)   printf "Удаление отменено. Копия RetroArch сохранена." ;;
            last_warns)         printf "Последние предупреждения (%s): %s" "$2" "$3" ;;
            legacy_cleaned)     printf "Удалены старые пункты задач (%s). Список обновится при выходе из папки." "$2" ;;
            *)                  printf "%s" "$_k" ;;
        esac
    else
        case "$_k" in
            app_title)          printf "NeoRetro" ;;
            first_msg)          printf "Detected %s (%s). Choose a setup option:" "$2" "$3" ;;
            hub_msg)            printf "Theme: %s, Explore: %s. Choose an action:" "$2" "$3" ;;
            opt_screenshots)    printf "As in Screenshots (Recommended)" ;;
            opt_gentle)         printf "Gentle (No Global Settings)" ;;
            opt_customize)      printf "Customize…" ;;
            opt_change_look)    printf "Change Look…" ;;
            opt_check_repair)   printf "Check & Repair" ;;
            opt_support)        printf "About & Support" ;;
            support_msg)        printf "Help @websanya test themes on handhelds. https://boosty.to/websanya" ;;
            support_save)       printf "Save QR to Screenshots" ;;
            support_saved)      printf "Saved %s. Open Information > Screenshots, select the file and press A for fullscreen." "$2" ;;
            support_failed)     printf "Could not save the QR code. https://boosty.to/websanya" ;;
            opt_extras)         printf "Presets & Extras…" ;;
            opt_exit)           printf "Exit" ;;
            opt_back)           printf "Back" ;;
            opt_cancel)         printf "Cancel" ;;
            opt_continue)       printf "Continue" ;;
            opt_yes)            printf "Yes" ;;
            opt_no)             printf "No" ;;
            plan_title)         printf "Setup Plan" ;;
            plan_screenshots_2612) printf "Enable the carousel, folder cards, %s splashes, right-pane art, mosaics and RetroArch sync? Initial setup hides empty folders and shows item counts." "$2" ;;
            plan_screenshots)   printf "Will set up console carousel, folder cards, %s splashes, safe right-pane box art (no stretching), collection mosaics, and RetroArch sync. Continue?" "$2" ;;
            plan_gentle)        printf "Will set up console carousel, folder cards, and %s splashes. Global muOS settings, autostart, and RetroArch stay untouched. Continue?" "$2" ;;
            activate_first)     printf "Select NeoRetro Dark or Light in Theme Picker first." ;;
            config_failed)      printf "Could not load Companion settings. Check config.env." ;;
            upgrade_failed)     printf "Theme restore stopped. Check the card and reopen NeoRetro Setup." ;;
            layout_original)    printf "Set Explore Layout Style to Theme Default in muOS before changing it in NeoRetro." ;;
            layout_invalid)     printf "Cannot read the muOS Explore layout. Check info/layout/global.json." ;;
            plan_non_nr)        printf "Active theme is %s, not NeoRetro. Switch to NeoRetro Dark or Light in Theme Picker first." "$2" ;;
            look_title)         printf "Change Look" ;;
            look_msg)           printf "Choose what to adjust:" ;;
            opt_explore)        printf "Explore Style" ;;
            opt_covers)         printf "Game Covers" ;;
            opt_daynight)       printf "Day / Night & Accents" ;;
            opt_retroarch)      printf "RetroArch Menu" ;;
            opt_collections)    printf "Collections" ;;
            opt_switch_preset)  printf "Switch Preset" ;;
            exp_title)          printf "Explore Style" ;;
            exp_msg)            printf "Choose how Explore shows consoles and games:" ;;
            opt_exp_list)       printf "List (Two Columns)" ;;
            opt_exp_hybrid)     printf "Console Carousel + Game List" ;;
            opt_exp_carousel)   printf "Full Carousel (Slower on big libraries)" ;;
            cov_title)          printf "Game Covers" ;;
            cov_msg)            printf "Found %s raw game cover(s). Wrap them into NeoRetro cards? (Originals are backed up first.)" "$2" ;;
            opt_wrap_all)       printf "Wrap All (%s)" "$2" ;;
            opt_wrap_pick)      printf "Pick System…" ;;
            opt_keep_raw)       printf "Keep Clean Raw Covers" ;;
            cov_none)           printf "No unframed game covers found." ;;
            dn_title)           printf "Day / Night" ;;
            dn_msg)             printf "Choose automatic Day / Night schedule:" ;;
            opt_dn_std)         printf "Auto (07:00-20:00)" ;;
            opt_dn_manual)      printf "Manual Only" ;;
            opt_dn_off)         printf "Off" ;;
            acc_title)          printf "Accent Pair" ;;
            acc_msg)            printf "Choose Dark / Light accent pair:" ;;
            opt_acc_rose)       printf "Rose / Terracotta" ;;
            opt_acc_cyan)       printf "Cyan / Jade" ;;
            opt_acc_amber)      printf "Amber / Cobalt" ;;
            ra_title)           printf "RetroArch Menu" ;;
            ra_msg)             printf "Style RetroArch menus to match NeoRetro:" ;;
            opt_ra_keep)        printf "Keep Current (%s)" "$2" ;;
            opt_ra_pick)        printf "Pick Style…" ;;
            opt_ra_off)         printf "Restore Stock RetroArch" ;;
            repair_title)       printf "Check & Repair" ;;
            repair_ok)          printf "All good. Theme: %s, Explore: %s." "$2" "$3" ;;
            repair_fix)         printf "Found %s issue(s). Repair now?" "$2" ;;
            opt_fix_now)        printf "Repair Now" ;;
            opt_clean_ng)       printf "Clean Extra .nogrid (%s)" "$2" ;;
            done_reload)        printf "Done. Menu refreshes on exit." ;;
            done_warn)          printf "Finished with %s warning(s). Open Check & Repair for details." "$2" ;;
            done_ok)            printf "Done." ;;
            cancelled)          printf "Cancelled." ;;
            toggle_title)       printf "Toggle Dark / Light" ;;
            toggle_switching)   printf "Switching to %s…" "$2" ;;
            toggle_done)        printf "Switched to %s. Menu refreshes on exit." "$2" ;;
            scanning_covers)    printf "Scanning game covers..." ;;
            uninst_title)       printf "Uninstall Companion" ;;
            uninst_msg)         printf "Restore your original artwork and settings, and remove NeoRetro Companion?" ;;
            opt_uninst)         printf "Uninstall & Restore" ;;
            uninst_restore_failed) printf "Restore failed. Backups are intact. Check the card and retry uninstall." ;;
            uninst_saved)       printf "Previous backups saved in %s/data" "$2" ;;
            uninst_save_failed) printf "Could not move backups. Check card space and retry uninstall." ;;
            uninst_done)        printf "NeoRetro Companion uninstalled and backups restored." ;;
            missing_deps)       printf "python3 or ImageMagick (magick) not found on this muOS build." ;;
            applying)           printf "Applying settings…" ;;
            checking)           printf "Checking health…" ;;
            repairing)          printf "Repairing settings…" ;;
            wrapping)           printf "Wrapping game covers (keep device awake)…" ;;
            upg_title)          printf "Upgrade to NeoRetro v1.3" ;;
            upg_msg)            printf "Found a v1.2 setup. Upgrade card frames and safe right-pane box art to v1.3?" ;;
            opt_upg_now)        printf "Upgrade to v1.3 (Recommended)" ;;
            opt_upg_skip)       printf "Skip for Now" ;;
            opt_fix_scale)      printf "Fix Right-Pane Box Art Layout" ;;
            warn_title)         printf "Warning" ;;
            err_title)          printf "Error" ;;
            opt_ok)             printf "OK" ;;
            pager_next)         printf "Next" ;;
            pager_first)        printf "First page" ;;
            frame_all_lbl)      printf "Frame All Systems (%s)" "$2" ;;
            ra_postponed)       printf "RetroArch is running. Close the game and try again." ;;
            coll_lay_title)     printf "Collection Layout" ;;
            coll_acc_title)     printf "Collection Accent" ;;
            opt_acc_auto)       printf "Theme Default" ;;
            step_failed)        printf "Step failed (exit %s)." "$2" ;;
            toggle_missing)     printf "neoretro-daynight.sh script not found." ;;
            toggle_failed)      printf "Failed to switch theme (exit %s)." "$2" ;;
            uninst_ra_rest)     printf "Restoring original RetroArch theme settings…" ;;
            uninst_ra_fail)     printf "RetroArch Restore Failed" ;;
            uninst_ra_need_py)  printf "RetroArch restore needs Python and the Companion sync script. Backup kept." ;;
            opt_uninst_skip_ra) printf "Skip RetroArch & Continue" ;;
            uninst_ra_skip)     printf "Skipping RetroArch restore (backup kept); continuing Uninstall…" ;;
            uninst_stop)        printf "Stopping background daemons…" ;;
            uninst_restore)     printf "Restoring backed-up splashes, Folder art, grid art & settings…" ;;
            uninst_done_skip)   printf "NeoRetro Companion uninstalled (RetroArch restore skipped; backup kept)." ;;
            uninst_ra_cancel)   printf "Uninstall cancelled. RetroArch backup kept." ;;
            last_warns)         printf "Last warnings (%s): %s" "$2" "$3" ;;
            legacy_cleaned)     printf "Removed %s legacy task entries (re-open folder to refresh list)." "$2" ;;
            *)                  printf "%s" "$_k" ;;
        esac
    fi
}

nrv_detect_lang
