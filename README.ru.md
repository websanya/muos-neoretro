# NeoRetro для muOS

[English](README.md) | **Русский** · [Интерактивное демо и сайт](https://websanya.github.io/muos-neoretro/ru/) · [Телеметрия muos-observer](https://websanya.github.io/muos-observer/ru/)

[![Validate](https://github.com/websanya/muos-neoretro/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/websanya/muos-neoretro/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/websanya/muos-neoretro)](https://github.com/websanya/muos-neoretro/releases/latest)
[![muOS: 2601.0+](https://img.shields.io/badge/muOS-2601.0%2B-6753AD)](#поддерживаемые-устройства-и-разрешения)

![NeoRetro Dark & Light для muOS Andromeda](assets/previews/social-preview-1280x640-ru.png)

В NeoRetro `v1.4.0` входят темная и светлая темы для muOS 2601 Jacaranda, 2606 Andromeda и 2612 Supernova, а также отдельные пакеты Companion под старый и новый формат автозапуска. Обе темы доступны в официальном каталоге [theme.muos.dev](https://theme.muos.dev/?search=NeoRetro) (встроенный `Theme Download` на консоли).

Для каждого из 5 родных разрешений muOS собрана своя верстка без растягивания из `4:3`. В архивах лежат шрифты *IBM Plex Sans* и *JetBrains Mono*, 6 палитр с синхронной RGB-подсветкой стиков, 1 094 свои монохромные иконки меню, компактная шкала громкости и яркости и непрозрачные 10-шаговые HUD-оверлеи поверх Pickles и RetroArch. Без Companion `Explore` открывается классическим списком, а горизонтальная карусель на 3 карточки включается через `1. NeoRetro - Setup & Menu`.

---

В Companion откройте «Пресеты и доп. опции». На следующей странице выберите «Об авторе и поддержка». Чтобы открыть Boosty с телефона, нажмите «Сохранить QR-код». В разделе «Информация» → «Снимки» выберите файл и нажмите A. После сканирования снимок можно удалить.

## Основные темы (самостоятельные `.muxthm`)

Архивы `NeoRetro-Dark.muxthm` и `NeoRetro-Light.muxthm` работают сами по себе. Внутри лежат только стандартные файлы темы muOS и штатные конфиги подсветки `rgb/rgbconf.sh`, без скриптов Companion и фоновых служб.

- В `NeoRetro Dark` темный фон `#141122`, панели `#201B36`, трехслойные рамки и 3 акцента (`Dark`, `Dark_Cyan`, `Dark_Amber`: розовый, циан, янтарь). В `NeoRetro Light` светлый бумажный фон `#F4EDE0`, панели `#FFFDF7`, мягкие рамки и 3 акцента для дневного света (`Light`, `Light_Jade`, `Light_Cobalt`: терракота, нефрит, кобальт). Каждый вариант в `alternate/` меняет и цвет стиков через свой `rgbconf.sh`.
- В обе темы встроены 1 094 собственные векторные иконки, закрывающие 100% официального каталога `glyph/` в muOS (Settings, Apps, Archive Manager, Task Toolkit, Pickles и Tools), без пустых мест и чужих системных значков.
- Pickles сам подхватывает цвета и шрифты активной темы. В `Explore`, `Collection` и `History` правая половина `wall/muxplore.png` сделана мягкой подложкой без жесткой рамки, поэтому обычные обложки из Scrappy, Artie, Boxart Buddy или Skraper сидят ровно и без двойных контуров. В базовых `.muxthm` вшиты 22 коротких алиаса карточек систем (`gb`, `gbc`, `gba`, `nes`, `fc`, `snes`, `sfc`, `n64`, `nds`, `md`, `genesis`, `psx`, `psp`, `dc`, `arcade`, `fbneo`, `neogeo`, `pce`, `ports`, `pico8` и др.) без `default.png`, чтобы не перекрывать пользовательские `.jpg` карточки для остальных папок. На standalone-установке эти 22 встроенных алиаса имеют приоритет над `MUOS/info/catalogue/Folder/box/`, пока Companion не уберет их в резервную копию (или вы не удалите `<theme>/catalogue/Folder/box/`). Для вывода `v3` карточек 1:1 без Companion держите **Box Art Scale** в `Default (0)` или `47%`.
- Верхняя витрина главного меню (`muxlaunch`) сделана Weblate-дружелюбной: в графике нет запеченного английского текста, а заголовок рисует сам LVGL через `CURRENT_ITEM_LABEL` на текущем языке muOS (при сборке из исходников доступен флаг `--showcase-style en-specs` для старой английской карточки 2×2).
- В каталогах `<W>x<H>/overlay/{volume,bright,battery}/` лежат полные непрозрачные (`alpha = 255`) наборы `0..9` для всех 5 разрешений. В Dark подложка сплошная темная `#161224`, в Light светло-бежевая `#EAE0D0` с контуром `1px`, поэтому игра сзади не просвечивает. В меню работает центрированная шкала громкости и яркости `[bar]` с отдельными размерами `BAR_WIDTH` и `BAR_HEIGHT` под каждый экран.
- `Explore` открывается классическим двухколоночным списком. Горизонтальная карусель на 3 карточки из `v1.1.0` (`ROW_COUNT = 1`, `COLUMN_COUNT = 3`, `NAVIGATION_TYPE = 0`) лежит в `scheme/muxplore_carousel.ini` вместе с отдельным фоном `wall/muxplore_carousel.png`. Включает ее задача Companion `Explore View Mode`, потому что карусели нужны картинки консолей, а их рисует только Companion (в корне ROMS muOS 2606.0 показывает сетку темы даже при выключенном Grid Mode).
- Фоновый ролик главного меню `muxlaunch.mp4` длится 6 секунд (MPEG-4, 10 кадров/с в родном разрешении, около 49 КБ при `640×480`). Без видео работает статичный кадр `muxlaunch.png`. На остальных экранах анимация фона отключена.
- В комплекте идут 21-секундная заставка `screensaver.mp4` (`12fps`, 7 консолей с переходами `out-in`, стационарный дизеринг `4×4 Bayer` против цветовых полос в темной теме и запасная картинка `screensaver.png`), короткие WAV-клики меню и фоновая музыка `music/neoretro_studio.ogg`.

![Раскладки NeoRetro под все 5 родных разрешений](assets/previews/multi-res-gallery.png)

### Скриншоты с Anbernic RG 40XX H (`640×480`)

![Скриншоты NeoRetro на Anbernic RG 40XX H](assets/previews/live-rg40xxh-overview.png)

![Меню паузы Pickles, компактная шкала и задачи Companion на Anbernic RG 40XX H](assets/previews/pickles-and-overlays-live.png)

![Синхронизация тем RetroArch v1.2.0 (Ozone, XMB и RGUI в Dark и Light) на RG 40XX H](assets/previews/v1.2-retroarch-themes-live.png)

> Я проверил тему вживую на Anbernic RG 40XX H (`640×480`): меню паузы Pickles в Dark и Light, непрозрачные HUD-оверлеи `0..9` поверх игр, все 6 режимов RetroArch (`Ozone`, `XMB` и `RGUI` в темной и светлой палитре) с точным поключевым откатом всех 33 ключей, единый хаб Companion (`1. NeoRetro - Setup & Menu`, `2. NeoRetro - Toggle Dark & Light`, `3. NeoRetro - Uninstall & Restore`), 1 094 иконки меню, горизонтальную карусель `Explore` и все 5 разрешений методом из muOS FAQ #48. Если у вас консоль на `720×480`, `720×720`, `1024×768` или `1280×720`, присылайте скриншоты в Issues или PR.

---

Поддержка на [Boosty](https://boosty.to/websanya) помогает мне проверять обе темы на консолях с разными экранами.

## Поддерживаемые устройства и разрешения

| Разрешение | Соотношение | Поддерживаемые консоли на muOS | Геометрия раскладки |
| :--- | :---: | :--- | :--- |
| **`640×480`** | `4:3` | Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX, RG ARC-D, RG300X, MagicX Zero 28, XU Mini M, BatleXP G350, GKD Pixel 2, GKD Bubble, GCS H36S | Поля `12px`, отступ `8px`, плитки `148×95`, шкала `320×40`, 8 строк |
| **`720×480`** | `3:2` | Anbernic RG34XX, RG34XX SP (и RG SP) | Поля `12px`, отступ `8px`, плитки `168×95`, шкала `320×40`, колонки `344/344` |
| **`720×720`** | `1:1` | Anbernic RG CubeXX, Powkiddy RGB30 | Поля `12px`, отступ `8px`, плитки `168×168`, шкала `360×44`, 11 строк |
| **`1024×768`** | `4:3` | TrimUI Brick, Brick Pro, Powkiddy RGB20 Pro | Поля `14px`, отступ `12px`, плитки `240×154`, шкала `512×64`, HiDPI `1.6×` |
| **`1280×720`** | `16:9` | TrimUI Smart Pro, Smart Pro S и вывод по Mini-HDMI на ТВ | Поля `14px`, отступ `12px`, плитки `304×150`, шкала `480×60`, колонки `620/620` |

---

## Установка

### 1. Установка темы

Файлы `v1.4.0` скачивайте в [GitHub Releases](https://github.com/websanya/muos-neoretro/releases/tag/v1.4.0). В каталоге Theme Download может временно оставаться более ранняя версия.

1. Выберите `NeoRetro-Dark.muxthm`, `NeoRetro-Light.muxthm` или оба файла.
2. Скопируйте архивы без распаковки прямо в `SD1/ARCHIVE/` или `SD2/ARCHIVE/`. Если скопировать папку комплекта целиком, Archive Manager не увидит файлы внутри нее.
3. Откройте **Applications → Archive Manager**. На каждом архиве нажмите **A** (Extract), дождитесь **Extraction complete** и закройте окно кнопкой **B**.
4. На 2612 откройте **Configuration → Customisation**. Кнопками влево и вправо выберите раздел **Theme**, затем откройте **Theme Picker**. На 2601 и 2606 переходите к **Theme Picker** прямо из **Customisation**. Выберите NeoRetro и нажмите **A**.

В Archive Manager кнопка **X** удаляет архив, а в Theme Picker удаляет установленную тему. Для загрузки из [каталога muOS](https://theme.muos.dev/?search=NeoRetro) откройте **Theme Download** в Theme Picker. Если тема уже установлена, кнопка **A** в каталоге предлагает удалить ее.

---

### 2. Установка Companion по желанию

Companion работает через Task Toolkit и использует встроенные в muOS Python 3 и ImageMagick. SSH и дополнительные пакеты не нужны.

Выберите один архив для своей прошивки и скопируйте его в `ARCHIVE/`.

| muOS | Архив Companion |
| --- | --- |
| 2601 Jacaranda или 2606 Andromeda | [`NeoRetro-Companion.muxzip`](https://github.com/websanya/muos-neoretro/releases/tag/v1.4.0) |
| 2612 Supernova | [`NeoRetro-Companion-Supernova.muxzip`](https://github.com/websanya/muos-neoretro/releases/tag/v1.4.0) |

Если переносите настройки с прежней прошивки на Supernova, до установки Companion откройте **Configuration → Storage**. Для **User Hook Scripts** выберите карту со старой папкой `MUOS/init/`.

Включите NeoRetro Dark или Light в Theme Picker. Установите выбранный архив кнопкой **A** в **Applications → Archive Manager**. Затем откройте **Applications → Task Toolkit → NeoRetro Tasks → 1. NeoRetro - Setup & Menu** и выберите режим.

В релизах до v1.4.0 первый пункт называется **1. NeoRetro Setup & Menu**. Начиная с v1.4.0 после NeoRetro стоит дефис.

На Supernova галочка в Archive Manager остается даже после удаления. Откройте **Task Toolkit → NeoRetro Tasks**. Если после обновления видны два пункта Setup или старые задачи без номеров, запустите **1. NeoRetro - Setup & Menu** с дефисом. Выйдите из Setup и заново откройте Task Toolkit.

При первом запуске на 2612 Companion скопирует `MUOS/init/neoretro-companion/config.env` с выбранной карты, если нового профиля еще нет. Чтобы включить Hybrid и фоновые задачи на чистой Supernova, после переноса выберите **As in Screenshots** («Как на скриншотах»). Повторная установка сохранит ваши правки.

На 2612 Companion хранит резервные копии в `MUOS/hook/neoretro-companion-backup/`. Он переносит исходные обложки, а настройки прежней прошивки складывает отдельно в `.legacy-settings/`. При удалении Companion вернет настройки, которые действовали в Supernova до применения профиля. На 2601 и 2606 копии остаются в `MUOS/init/neoretro-companion-backup/`.

Companion запоминает, какие карточки создал сам. При удалении он убирает их, если вы не меняли картинки. Если вы заменили картинку, ваша версия остается на карте. Копия исходника сохраняется в `.preserved-originals/` внутри папки резервных копий. Старые карточки без записи в журнале могут остаться после удаления.

При смене палитры часть старых карточек систем могла оставаться темной в Light. Если такая карточка точно совпадает с сохраненным вариантом, Companion перед заменой копирует ее и обе палитры в `legacy-grid-copies/` внутри папки резервных копий. Если копию записать не удалось, карточка останется на месте. После удаления Companion ищите эти файлы в `neoretro-companion-backup.*/data/legacy-grid-copies/` рядом с прежней папкой резервных копий.

После обновления Companion сохраняет баннер и значок Content, если не может подтвердить, что сам создал их. Это касается и старых установок без контрольной суммы. После удаления Companion исходные картинки лежат в `neoretro-companion-backup.*/data/themes/`. Чтобы вернуть стандартные картинки, сохраните свои копии и переустановите оба архива тем.

Если на 2612 попал старый архив, установите архив Supernova повторно.

Чтобы управлять видом Explore через Companion, выберите **Layout Style → Theme Default**. У отдельных папок могут остаться свои настройки. Для неподвижного фона выберите **Video Wallpaper → Static**.

Чтобы включить 21-секундную галерею консолей в Supernova, выберите **Configuration → Power → Screensaver Type → Video Wallpaper**. В режиме **DVD Bounce** по экрану движется одна иконка консоли. Фон меню настраивается отдельно.

#### Три пункта в Task Toolkit (автовыбор RU/EN)

В `v1.3.0` вместо 8 разрозненных скриптов остались 3 понятных пункта (старые файлы задач удаляются автоматически при первом запуске). Язык меню переключается автоматически по `/opt/muos/config/settings/general/language`:
- `1. NeoRetro - Setup & Menu` запускает единый хаб с режимами «Как на скриншотах (рекомендуется)», «Бережно (без системных настроек)» и ручной настройкой, плюс «Проверить и починить», переключение режима Explore, оформление обложек игр, День/Ночь, RetroArch и коллекции. Оба пресета требуют активной темы NeoRetro Dark или Light; режим «Бережно» ставит карточки папок и метки `.nogrid`, не трогая глобальные `visual/*`, `user_init` и RetroArch.
- `2. NeoRetro - Toggle Dark & Light` переключает темную и светлую темы в один клик вместе с каталогом и RetroArch.
- `3. NeoRetro - Uninstall & Restore` останавливает фоновые задачи и возвращает все резервные копии (включая настройки обложек, RetroArch и встроенный `ports.png` темы).

На `muOS 2606.0` при выходе из Task Toolkit после смены обоев, схем или карточек меню перезапускается автоматически через `/run/muos/safe_quit`, поэтому результат виден сразу без ручной перезагрузки.

#### Карточки в размер правой панели (`NRV_Card=v3`)

Все карточки папок, коллекций, `none_box.png` и обрамленные обложки игр теперь рендерятся ровно в размер правой колонки (`card_w = (w * 47) // 100`, `300×372` на `640×480`) вместо полноэкранных прозрачных слоев. В базовых `.muxthm` сразу вшиты 22 коротких алиаса систем (`gb`, `gbc`, `gba`, `nes`, `fc`, `snes`, `sfc`, `n64`, `nds`, `md`, `genesis`, `psx`, `psp`, `dc`, `arcade`, `fbneo`, `neogeo`, `pce`, `ports`, `pico8` и др.) под `catalogue/Folder/box/<res>/`, а `default.png` намеренно убран, чтобы не перекрывать пользовательские `.jpg` паки в muOS 2606.0. Когда Companion управляет `MUOS/info/catalogue/Folder/box/`, он сохраняет в копию и временно убирает встроенные алиасы темы, чтобы они не перекрывали ваши карточки (и возвращает их при удалении). Companion выставляет безопасную геометрию `boxart = 0`, `boxartalign = 8`, `boxartscale = 47` и `boxartpadding = 12` с пересчетом под текущий `boxartpaddiv` (`boxart_geometry.py`), поэтому карточки `v3` рисуются 1:1, а обычные обложки любого размера остаются справа и не растягиваются на весь экран. На standalone-установке без Companion держите **Box Art Scale** в `Default (0)` или `47%`.

#### Возможности Companion (внутри `1. NeoRetro - Setup & Menu`)

| Модуль / Функция | Что делает |
| :--- | :--- |
| Device Personalizer | Читает `/opt/muos/device/config/` и подбирает под консоль `bootlogo`, экран зарядки, заставки переходов, `screensaver.png`, иконку `Explore Content` и карточку `PortMaster` в `MUOS/info/catalogue/Folder/box*` (а также в неубранном `<theme>/catalogue/Folder/box/<res>/ports.png`) для 32 идентификаторов плат из muOS 2612 Supernova. У 12 моделей Anbernic и TrimUI отдельные рендеры, у Brick Pro, Smart Pro S, RG35XX 2024 и OG общие корпуса, у остальных эмблема NeoRetro. Экраны вне 5 родных разрешений темы (`480×320` у Powkiddy V10 и `1920×1080` у RG Vita Pro) используют оформление `640×480`. |
| Smart Folder Art (82 системы) | Привязывает карточки `v3` с характеристиками (`CPU`, `Video`, `Audio`, `Year`) для всех 82 официальных платформ muOS плюс универсальную карточку для пользовательских папок. |
| Explore View Mode | Переключает Список, Карусель консолей + список игр (включена по умолчанию в «Как на скриншотах») и Полную карусель. |
| Live Collection Daemon (`inotify`) | Не тратит CPU в простое, замирает на время игр и пересобирает коллаж `1-4` обложек в формате `v3` при изменении коллекций. |
| Collection Customizer | Задает из хаба раскладку `1..4` и цвет акцента отдельно для каждой коллекции в `<Collection>/.neoretro.json` (в JSON также поддерживаются `pinned_games` и `subtitle`). |
| Day/Night Switcher & Night RGB | Переключает Dark и Light вместе с каталогами, стенами, схемами и RetroArch по расписанию или вручную, приглушает стики с `23:00` до `07:00` и не мешает RGB Suite в режиме `Lights Mode = External`. |
| RetroArch Theme Sync | Необязательное оформление `Ozone`, `XMB` и `RGUI` в Dark и Light с точным откатом 33 управляемых ключей (`retroarch_orig.json`). |
| Декларативная синхронизация (`nrv_reconcile.py`) | Хранит профиль в `config.env` без потери комментариев и чужих ключей, блокирует глобальные правки поверх сторонних тем, находит старые полноэкранные настройки `v1.2.1` и чинит расхождения через «Проверить и починить». |

> Переход в режим «Бережно», отключение всех фоновых задач Companion или его удаление обычно возвращают прежнее значение `user_init`. Если до установки автозапуск был выключен, а в папке автозапуска остался `muos-observer-push.sh`, Companion сохраняет текущее положение переключателя. Чтобы Observer запускался после перезагрузки, оставьте автозапуск включенным. Если потом удалите Observer и папка опустеет, автозапуск можно выключить.
>
> **Applications -> Task Toolkit -> `NeoRetro Tasks` -> `3. NeoRetro - Uninstall & Restore`** останавливает Companion, удаляет его файлы, задачи и созданные им метки `.nogrid`. Из резервных копий возвращаются заставки, псевдонимы папок, обложки, настройки RGB и оформления. Если вы включали синхронизацию с RetroArch, Companion восстановит 33 ключа из `retroarch_orig.json`. По умолчанию синхронизация сохраняет `menu_driver`, а настройки ядер, раскладки кнопок и Pickles не трогает. Обе темы без Companion оставляют RetroArch и Pickles без изменений.

---

## Сборка из исходников

Понадобятся Python 3.11+ и `rsvg-convert` (`librsvg2-bin` / `librsvg`). Для роликов `.mp4` и музыки `.ogg` установите `ffmpeg`.

Pillow собирается из исходников с [исправлением CVE-2026-137940](https://github.com/python-pillow/Pillow/commit/f1d7ae17507a9131ee5f7599dd045a6ef4d40e08). Установите компилятор C/C++ и заголовочные файлы Python, zlib, JPEG, FreeType и WebP. Выполните команды в виртуальном окружении.

```bash
python3 -m pip install -r requirements-build.txt

# Сборка под все 5 разрешений, строгая проверка (--strict-rgb) и упаковка dist/*.muxthm + dist/*.muxzip
python3 tools/build-release.py

# Быстрая сборка без перекодирования MP4
python3 tools/build-release.py --no-mp4
```

Как устроен проект и как добавить новую консоль, читайте в [CONTRIBUTING.md](CONTRIBUTING.md), историю версий смотрите в [CHANGELOG.md](CHANGELOG.md).

---

## Автор и лицензии

- Дизайн и разработка: Александр Гончаров ([Websanya](https://github.com/websanya)).
- Шрифты: [IBM Plex Sans](https://github.com/IBM/plex) (IBM Corp.) и [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) (JetBrains s.r.o.) по лицензии SIL Open Font License 1.1 (`fonts/OFL.txt`).
- Исходный код открыт по [MIT License](LICENSE), а готовые архивы `.muxthm` выходят под двойной лицензией MIT / GPL-3.0 для совместимости с [MustardOS/theme](https://github.com/MustardOS/theme).
