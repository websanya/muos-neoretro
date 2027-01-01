# NeoRetro для muOS

[English](README.md) | **Русский** · [Интерактивное демо и сайт](https://websanya.github.io/muos-neoretro/ru/) · [Трекер времени в играх (muos-observer)](https://websanya.github.io/muos-observer/ru/)

[![Validate](https://github.com/websanya/muos-neoretro/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/websanya/muos-neoretro/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/websanya/muos-neoretro)](https://github.com/websanya/muos-neoretro/releases/latest)
[![muOS: 2601 | 2606 | 2612](https://img.shields.io/badge/muOS-2601_%7C_2606_%7C_2612-6753AD)](#поддерживаемые-устройства-и-разрешения)

![Темы NeoRetro Dark и Light для muOS Andromeda и Supernova](assets/previews/social-preview-1280x640-ru.png)

В NeoRetro `v1.4.0` входят темы Dark и Light для MustardOS (muOS) на 2601 Jacaranda, 2606 Andromeda и 2612 Supernova, и только для них. Для GarlicOS, OnionOS, Knulli и старых выпусков muOS темы не подходят. Автономные архивы `NeoRetro-Dark.muxthm` и `NeoRetro-Light.muxthm` дают верстку для всех 5 родных разрешений muOS от `640×480` до `1280×720`, шрифты *IBM Plex Sans* и *JetBrains Mono*, карточки всех 82 платформ как 119 коротких алиасов ROM-папок в `main` / следующем релизе (в v1.4.0: 22 алиаса на 19 платформ), 1 094 свои монохромные иконки и 6 акцентов, у каждого свой `rgbconf.sh` для стиков. Скрипты Companion и фоновые службы в архивы тем не входят.

Companion ставится по желанию и работает через Task Toolkit без SSH и сторонних пакетов. В v1.4.0 полный набор карточек на 82 платформы дает Companion, а начиная со следующего релиза / `main` они входят в сами темы. Еще Companion добавляет подбор любых и длинных имен ROM-папок через `core.cfg` и `smart_folder_matcher.py`, запасную карточку для остальных папок, карусель и гибридный режим Explore, обрамление обложек игр, синхронизацию тем RetroArch и переключение День/Ночь. Обе темы есть и в каталоге [theme.muos.dev](https://theme.muos.dev/?search=NeoRetro) через встроенный `Theme Download` на консоли.

---

## Установка

### 1. Установка темы

1. Проверьте версию muOS в `Information -> System Details` и скачайте файлы `v1.4.0` из [GitHub Releases](https://github.com/websanya/muos-neoretro/releases/tag/v1.4.0). Выберите `NeoRetro-Dark.muxthm`, `NeoRetro-Light.muxthm` или оба файла.
2. Скопируйте архивы без распаковки прямо в `SD1/ARCHIVE/` или `SD2/ARCHIVE/`. Archive Manager пропускает файлы во вложенных папках.
3. Откройте `Applications -> Archive Manager`, нажмите **A** на каждом архиве, дождитесь `Extraction complete` и нажмите **B**. Затем выберите NeoRetro в `Theme Picker`.

- На 2612 откройте `Configuration -> Customisation`, кнопки влево и вправо выводят на `Theme -> Theme Picker`, а на 2601 и 2606 открывайте `Theme Picker` прямо из `Customisation`.
- **X** в Archive Manager удаляет архив, а в Theme Picker удаляет установленную тему.
- Пара покрывает 6 акцентов: `Dark`, `Dark_Cyan`, `Dark_Amber`, `Light`, `Light_Jade` и `Light_Cobalt`. У каждого варианта свой `rgbconf.sh`, и смена акцента перезаписывает цвета стиков, пока вариант активен. Консоли без подсветки стиков игнорируют `rgbconf.sh`.
- Чтобы открыть [каталог muOS](https://theme.muos.dev/?search=NeoRetro) на консоли, выберите `Theme Download` в Theme Picker. Каталог на консоли может временно отставать от GitHub Releases. Для установленной темы кнопка **A** предлагает удалить ее.
- На автономной установке держите `Box Art Scale` в `Default (0)` или `47%`, чтобы карточки `v3` рисовались 1:1.

---

### 2. Установка Companion по желанию

Companion работает через Task Toolkit и использует встроенные в muOS Python 3 и ImageMagick. SSH и дополнительные пакеты не нужны. Выберите один архив для своей прошивки и скопируйте его в `ARCHIVE/`.

| muOS | Архив Companion |
| --- | --- |
| 2612 Supernova | [`NeoRetro-Companion-Supernova.muxzip`](https://github.com/websanya/muos-neoretro/releases/tag/v1.4.0) |
| 2601 Jacaranda или 2606 Andromeda | [`NeoRetro-Companion.muxzip`](https://github.com/websanya/muos-neoretro/releases/tag/v1.4.0) |

Если на 2612 попал старый архив, переустановите `NeoRetro-Companion-Supernova.muxzip`.

При переходе на 2612 Supernova до установки Companion откройте `Configuration -> Storage -> User Hook Scripts` и выберите карту со старой папкой `MUOS/init/`. Пресет «Как на скриншотах» сам включает `settings/advanced/user_init` для фоновых задач. Вручную `User Hook Scripts` включается в `Configuration -> General Settings -> Advanced`.

1. Включите NeoRetro Dark или Light в Theme Picker.
2. Нажмите **A** на подходящем архиве в `Applications -> Archive Manager`.
3. Откройте `Applications -> Task Toolkit -> NeoRetro Tasks -> 1. NeoRetro - Setup & Menu` и выберите режим: «Как на скриншотах (рекомендуется)» (As in Screenshots), «Бережно (без системных настроек)» (Gentle) или «Выбрать вручную…» (Customize…).

В релизах до v1.4.0 первый пункт называется `1. NeoRetro Setup & Menu`. Начиная с v1.4.0 после NeoRetro стоит дефис.

На Supernova галочка в Archive Manager остается даже после удаления пакета. Смотрите `Task Toolkit -> NeoRetro Tasks`. После обновления могут появиться два пункта Setup или старые задачи без номеров. Откройте `1. NeoRetro - Setup & Menu` (тот, что с дефисом), выйдите из Setup и заново откройте Task Toolkit, чтобы обновить список.

Перед удалением NeoRetro или переходом на другую тему навсегда запустите `3. NeoRetro - Uninstall & Restore`. Companion удаляет только те карточки папок, которые создал сам и может подтвердить. Если вы заменили картинку, ваша версия остается на SD-карте. Прежний оригинал Companion сохраняет в `.preserved-originals/` внутри резервной копии, а старые карточки без записи о создании могут остаться.

#### Три пункта в Task Toolkit (автовыбор RU/EN)

Companion v1.3.0 свернул 8 разрозненных скриптов в 3 упорядоченных пункта (старые файлы задач удаляются автоматически при первом запуске). Язык меню переключается между русским и английским по `/opt/muos/config/settings/general/language`:

- `1. NeoRetro - Setup & Menu` открывает хаб с режимами «Как на скриншотах (рекомендуется)», «Бережно (без системных настроек)» и «Выбрать вручную…», а также «Проверить и починить» (Check & Repair), переключением вида Explore, оформлением обложек игр, День/Ночь, RetroArch и коллекциями. Оба пресета требуют активной NeoRetro Dark или Light; «Бережно» ставит карточки папок и метки `.nogrid`, не трогая глобальные `visual/*`, `user_init` и настройки RetroArch.
- `2. NeoRetro - Toggle Dark & Light` переключает Dark и Light в один клик вместе с каталогом и RetroArch.
- `3. NeoRetro - Uninstall & Restore` останавливает фоновые задачи и возвращает все резервные копии, включая визуальные настройки с трехсторонней сверкой, ключи RetroArch и встроенный `ports.png` темы.

<details>
<summary>Перенос, резервные копии и продвинутые заметки Companion</summary>

- При переносе с 2601/2606 на 2612 до установки Companion выберите в `Configuration -> Storage -> User Hook Scripts` карту со старой папкой `MUOS/init/`. При первом запуске Companion скопирует `MUOS/init/neoretro-companion/config.env` с выбранной карты, если нового профиля еще нет. На чистой Supernova после переноса выберите «Как на скриншотах», чтобы включить Hybrid и фоновые задачи. Повторная установка сохранит ваши правки.
- На 2612 Companion хранит резервные копии в `MUOS/hook/neoretro-companion-backup/`, переносит исходные обложки, а настройки прежней прошивки складывает в `.legacy-settings/`. Удаление возвращает настройки, которые действовали в Supernova до применения профиля. На 2601 и 2606 копии остаются в `MUOS/init/neoretro-companion-backup/`.
- Часть старых карточек систем могла оставаться темной в Light. Если такая карточка точно совпадает с сохраненным вариантом, Companion перед заменой копирует активную карточку и оба варианта в `legacy-grid-copies/` внутри папки резервных копий. Если копию записать не удалось, карточка останется на месте. После удаления ищите эти файлы в `neoretro-companion-backup.*/data/legacy-grid-copies/` рядом с прежней папкой резервных копий.
- После обновления Companion сохраняет баннер и значок Content, если не может подтвердить, что сам создал их. Это касается и старых установок без контрольной суммы. После удаления исходные картинки лежат в `neoretro-companion-backup.*/data/themes/`. Чтобы вернуть стандартные картинки, сохраните свои копии и переустановите оба архива тем.
- Чтобы Companion управлял видом Explore, выберите `Layout Style -> Theme Default`. У отдельных папок могут остаться свои настройки. Для неподвижного фона выберите `Video Wallpaper -> Static`. На Supernova для 21-секундной галереи консолей выберите `Configuration -> Power -> Screensaver Type -> Video Wallpaper`; `DVD Bounce` перемещает по экрану одну иконку консоли. Настройки заставки и фона меню независимы.
- На `muOS 2606.0` выход из Task Toolkit после смены обоев, схем или карточек меню запускает чистый перезапуск интерфейса через `/run/muos/safe_quit`, поэтому изменения видны сразу.
- Переход в «Бережно», отключение всех фоновых задач или удаление Companion обычно возвращают прежнее значение `user_init`. Если автозапуск изначально был выключен, а в папке автозапуска остался `muos-observer-push.sh`, Companion оставляет переключатель как есть. Чтобы Observer запускался после перезагрузки, оставьте автозапуск включенным. Если потом удалите Observer и папка опустеет, автозапуск можно выключить.

</details>

---

## Поддерживаемые устройства и разрешения

| Разрешение | Соотношение | Поддерживаемые консоли на muOS | Геометрия раскладки |
| :--- | :---: | :--- | :--- |
| **`640×480`** | `4:3` | Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX, RG ARC-D, RG300X, MagicX Zero 28, XU Mini M, BatleXP G350, GKD Pixel 2, GKD Bubble, GCS H36S | Поля `12px`, отступ `8px`, плитки `148×95`, шкала `320×40`, 8 строк |
| **`720×480`** | `3:2` | Anbernic RG34XX, RG34XX SP (и RG SP) | Поля `12px`, отступ `8px`, плитки `168×95`, шкала `320×40`, колонки `344/344` |
| **`720×720`** | `1:1` | Anbernic RG CubeXX, Powkiddy RGB30 | Поля `12px`, отступ `8px`, плитки `168×168`, шкала `360×44`, 11 строк |
| **`1024×768`** | `4:3` | TrimUI Brick, Brick Pro, Powkiddy RGB20 Pro | Поля `14px`, отступ `12px`, плитки `240×154`, шкала `512×64`, HiDPI `1.6×` |
| **`1280×720`** | `16:9` | TrimUI Smart Pro, Smart Pro S и вывод по Mini-HDMI на ТВ | Поля `14px`, отступ `12px`, плитки `304×150`, шкала `480×60`, колонки `620/620` |

Проверено вживую на Anbernic RG 40XX H (`640×480`) сразу на `2606.0 Andromeda` и `2612 Supernova`. Остальные 4 родных разрешения проверены на устройстве через переключение папок из muOS FAQ #48. Экраны вне 5 родных разрешений (`V10` `480×320`, `RG Vita Pro` `1920×1080`) используют ассеты темы `640×480`. Скриншоты с реальных консолей присылайте в Issues или PR.

---

## Основные темы (самостоятельные `.muxthm`)

Архивы `NeoRetro-Dark.muxthm` и `NeoRetro-Light.muxthm` содержат только стандартные файлы темы muOS и конфиги подсветки стиков `rgb/` (`rgbconf.sh`). Скрипты Companion и фоновые службы в них не входят.

- В `NeoRetro Dark` темный фон `#141122`, панели `#201B36`, трехслойные рамки и акценты розовый, циан или янтарь (`Dark`, `Dark_Cyan`, `Dark_Amber`). В `NeoRetro Light` светлый бумажный фон `#F4EDE0`, панели `#FFFDF7`, мягкие серо-коричневые рамки и акценты терракота, нефрит или кобальт (`Light`, `Light_Jade`, `Light_Cobalt`) для дневного света. У каждого варианта в `alternate/` есть свой `rgbconf.sh` для стиков.
- 1 094 свои монохромные контурные иконки закрывают 100% официального каталога `glyph/` muOS в Settings, Apps, Archive Manager, Task Toolkit, Pickles и Tools, поэтому в меню нет пустых мест и чужих системных значков.
- Pickles автоматически наследует активную тему muOS. В `Explore`, `Collection` и `History` правая половина `wall/muxplore.png` сделана мягкой подложкой без жесткой рамки, поэтому обычные обложки из Scrappy, Artie, Boxart Buddy или Skraper сидят ровно и без двойных контуров.
- Автономные `.muxthm` пакеты вшивают карточки систем `v3` для правой панели: 119 коротких алиасов ROM-папок на все 82 официальные платформы muOS, например `gb`, `gbc`, `gba`, `nes`, `fc`, `snes`, `sfc`, `n64`, `nds`, `md`, `genesis`, `psx`, `psp`, `dc`, `arcade`, `fbneo`, `neogeo`, `pce`, `j2me`/`java`, `3do`, `saturn`, `dos`, `doom`, `amiga`, `scummvm`, `openbor`, `tic80`, `ports`/`portmaster` и `pico8` в `catalogue/Folder/box/<res>/`. Все 82 платформы идут начиная со следующего релиза / `main`, а в v1.4.0 было 22 алиаса на 19 платформ. Встроенный `default.png` намеренно убран, чтобы пользовательские `.jpg` карточки папок без алиаса не перекрывались, потому что muOS 2606.0 сначала перебирает расширения файлов, а затем имена. Для этих коротких имен встроенные алиасы темы имеют приоритет над `MUOS/info/catalogue/Folder/box/` на автономной установке, пока Companion не отработает (он убирает их в резервную копию, когда `Folder/box` наполнится) или вы не удалите `<theme>/catalogue/Folder/box/`. Папки без алиаса получают `none_box.png` с готовой рамкой.
- Витрина главного меню дружит с Weblate: верхний баннер `muxlaunch` оставляет слот заголовка под живой перевод `CURRENT_ITEM_LABEL`, и в витрине нет запеченного английского текста. Флаг `--showcase-style en-specs` в `build-theme.py` возвращает старую английскую карточку 2×2.
- В `<W>x<H>/overlay/{volume,bright,battery}/` лежат сплошные непрозрачные (`alpha = 255`) наборы `0..9` для всех 5 разрешений, поэтому игра сзади не просвечивает через Pickles и RetroArch (`#161224` в Dark, `#EAE0D0` с контуром `1px` в Light). Шкалы яркости и батареи работают на всех поддерживаемых прошивках, а на `2612 Supernova` внутриигровые PNG-оверлеи громкости из темы больше не используются (`2601` и `2606` продолжают их показывать). В меню работает центрированная шкала `[bar]` с ключами `BAR_WIDTH` и `BAR_HEIGHT` под каждое разрешение.
- `Explore` открывается классическим двухколоночным списком. Горизонтальная карусель на 3 карточки из `v1.1.0` (`ROW_COUNT = 1`, `COLUMN_COUNT = 3`, `NAVIGATION_TYPE = 0`) лежит в `scheme/muxplore_carousel.ini` вместе с отдельным фоном `wall/muxplore_carousel.png`. Включает ее задача Companion `Explore View Mode`, потому что карусели нужны картинки консолей, а их рисует только Companion (в корне ROMS muOS 2606.0 показывает сетку темы даже при выключенном Grid Mode).
- Фоновый ролик `muxlaunch.mp4` длится 6 секунд (MPEG-4, 10 кадров/с в родном разрешении, около 49 КБ при `640×480`). Статичный кадр `muxlaunch.png` работает как запасной вариант, а на остальных экранах анимация фона выключена.
- В обеих темах лежит 21-секундная заставка `screensaver.mp4` (MPEG-4, `12fps`, 7 консолей, переходы `out-in`, стационарный дизеринг `4×4 Bayer` против цветовых полос в темной теме) с запасной картинкой `screensaver.png`, короткие WAV-клики меню и фоновый трек `music/neoretro_studio.ogg`.

![Раскладки NeoRetro под все 5 родных разрешений](assets/previews/multi-res-gallery.png)

### Скриншоты с Anbernic RG 40XX H (`640×480`)

![Скриншоты NeoRetro на Anbernic RG 40XX H](assets/previews/live-rg40xxh-overview.png)

![Меню паузы Pickles, компактная шкала и задачи Companion на Anbernic RG 40XX H](assets/previews/pickles-and-overlays-live.png)

![Синхронизация тем RetroArch v1.2.0 (Ozone, XMB и RGUI в Dark и Light) на RG 40XX H](assets/previews/v1.2-retroarch-themes-live.png)

> Я проверил NeoRetro вживую на Anbernic RG 40XX H (`640×480`) сразу на `2606.0 Andromeda` и `2612 Supernova`: меню паузы Pickles в Dark и Light, карусель `Explore`, непрозрачные HUD-оверлеи `0..9` поверх игр (оверлеи громкости работают на `2601` и `2606`), все 6 режимов RetroArch (`Ozone`, `XMB` и `RGUI` в темной и светлой палитре) с точным откатом всех 33 ключей, хаб Companion (`1. NeoRetro - Setup & Menu`, `2. NeoRetro - Toggle Dark & Light`, `3. NeoRetro - Uninstall & Restore`), 1 094 иконки меню и все 5 разрешений через переключение папок из muOS FAQ #48. Скриншоты владельцев `720×480`, `720×720`, `1024×768` и `1280×720` присылайте в Issues или PR.

---

## Возможности Companion

Модули Companion живут внутри `1. NeoRetro - Setup & Menu`.

#### Карточки в размер правой панели (`NRV_Card=v3`)

Все карточки папок, коллекций, `none_box.png` и обрамленные обложки игр рисуются в размер правой колонки с собственной рамкой (`card_w = (w * 47) // 100`, `300×372` на `640×480`) вместо полноэкранных слоев. Режим «Как на скриншотах» или параметр геометрии обложек в «Выбрать вручную…» выставляет `boxart = 0` (`Behind`), `boxartalign = 8` (`Middle Right`), `boxartscale = 47` и `boxartpadding = 12`, а «Бережно» оставляет `visual/*` без изменений. Скрипт `boxart_geometry.py` масштабирует отступ под текущий `boxartpaddiv`, поэтому карточки `v3` рисуются 1:1, а обычные обложки любого размера остаются в правой колонке и не растягиваются на весь экран. На автономной установке без Companion карточки `v3` рисуются 1:1 при `Box Art Scale` в `Default (0)` или `47%`. Старые полноэкранные карточки `v1`/`v2` распознаются и обновляются из чистых исходных копий через `bulk_game_framer.py --migrate-legacy`.

| Модуль / Функция | Что делает |
| :--- | :--- |
| Device Personalizer | Читает `/opt/muos/device/config/` и подбирает под консоль `bootlogo`, экран зарядки, заставки переходов, `screensaver.png`, иконку `Explore Content` в главном меню и карточки `PortMaster` в `MUOS/info/catalogue/Folder/box*` (а также в неубранных `<theme>/catalogue/Folder/box/<res>/ports.png`) для 32 идентификаторов плат Anbernic, TrimUI, MagicX, Powkiddy, GKD, BatleXP, GCS и L35, с универсальным запасным вариантом для остальных плат. У 12 моделей Anbernic и TrimUI отдельные рендеры, у Brick Pro, Smart Pro S, RG35XX 2024 и RG35XX OG общие корпуса, а остальным достается эмблема NeoRetro. Платы вне 5 родных разрешений темы (`480×320` у Powkiddy V10 и `1920×1080` у RG Vita Pro) используют ассеты темы `640×480`. |
| Smart Folder Art (82 платформы) | Читает сопоставления `core.cfg` и папки ROM на SD1/SD2 и привязывает карточки `v3` консолей с характеристиками (`CPU`, `Video`, `Audio`, `Year`) для всех 82 официальных платформ muOS плюс универсальную запасную карточку, сначала копируя существующие PNG в `Folder/box*`. |
| Explore View Mode | Переключает Список (две колонки), Гибрид (карусель консолей из 3 карточек в корне плюс быстрые списки игр через отслеживаемые метки `.nogrid`; включен по умолчанию в «Как на скриншотах») и Полную карусель. |
| Live Collection Daemon (`inotify`) | Простаивает на `0%` CPU через блокирующие `inotify` и `select()` Linux, замирает на время Pickles, RetroArch или автономных эмуляторов и пересобирает коллаж-карточки `v3` с `1-4` плитками в правой панели при изменении коллекций. |
| Collection Customizer | Задает из хаба раскладку `1..4` и цвет акцента отдельно для каждой коллекции в `<Collection>/.neoretro.json` (также понимает необязательные поля `pinned_games` и `subtitle`). |
| Day/Night Switcher & Night RGB | Переключает темы Dark и Light, каталоги `box_dark`/`box_light`, `grid_dark`/`grid_light`, фоны, схемы и палитры RetroArch по расписанию или через `2. NeoRetro - Toggle Dark & Light`, сохраняя вашу пару акцентов и приглушая или выключая подсветку стиков с `23:00` до `07:00` (уступает режиму `External` у RGB Suite). |
| RetroArch Theme Sync | Необязательная синхронизация `Ozone`, `XMB` и `RGUI` в Dark и Light с точным откатом 33 ключей (`retroarch_orig.json`); по умолчанию сохраняет `menu_driver` и не трогает настройки ядер и remap-раскладку. |
| Декларативная синхронизация (`nrv_reconcile.py`) | Хранит желаемое состояние в `config.env` без потери комментариев и неизвестных ключей, блокирует глобальные записи поверх сторонних тем, находит старые полноэкранные растянутые настройки `v1.2.1` и чинит расхождения через «Проверить и починить». |

> `Applications -> Task Toolkit -> NeoRetro Tasks -> 3. NeoRetro - Uninstall & Restore` останавливает Companion, удаляет его файлы, задачи и созданные им метки `.nogrid` и возвращает исходные заставки, алиасы папок, обложки, RGB и визуальные настройки. Если включали синхронизацию с RetroArch, восстанавливаются 33 управляемых ключа из `retroarch_orig.json`. Синхронизация по умолчанию сохраняет `menu_driver`, а настройки ядер, remap-раскладки и Pickles не трогает. Автономные темы оставляют RetroArch и Pickles без изменений.

---

## Сборка из исходников

Понадобятся Python 3.11+ и `rsvg-convert` (`librsvg2-bin` / `librsvg`). Для роликов `.mp4` и музыки `.ogg` установите `ffmpeg`.

Сборка использует Pillow из исходников с [исправлением CVE-2026-137940](https://github.com/python-pillow/Pillow/commit/f1d7ae17507a9131ee5f7599dd045a6ef4d40e08). Установите компилятор C/C++, заголовочные файлы Python и dev-файлы zlib, JPEG, FreeType и WebP. Выполните команды в виртуальном окружении.

```bash
python3 -m pip install -r requirements-build.txt

# Сборка всех 5 разрешений, строгая проверка (--strict-rgb) и упаковка dist/*.muxthm + dist/*.muxzip
python3 tools/build-release.py

# Быстрая сборка без кодирования MP4
python3 tools/build-release.py --no-mp4
```

Архитектуру раскладок и добавление новых консолей смотрите в [CONTRIBUTING.md](CONTRIBUTING.md), историю версий смотрите в [CHANGELOG.md](CHANGELOG.md).

---

## Другие проекты для muOS

Еще проекты того же автора.

| Проект | Что делает |
| :--- | :--- |
| [muos-neoretro](https://github.com/websanya/muos-neoretro) | Темные и светлые темы для всех 5 разрешений muOS |
| [muos-observer](https://github.com/websanya/muos-observer) | Локальный сервис учета времени в играх, карточек Wrapped и разряда во сне (Battery Lab) |
| [muos-theme-lint](https://github.com/websanya/muos-theme-lint) | Статический линтер для распакованных тем muOS (консоль не нужна) |
| [muos-device-lab](https://github.com/websanya/muos-device-lab) | Живая автоматизация UI, ввод и снимки экрана по SSH |
| [muos-sd-doctor](https://github.com/websanya/muos-sd-doctor) | Офлайн-диагностика раскладки SD и архивов (стадия проектирования) |

---

## Поддержка

Поддержка на [Boosty](https://boosty.to/websanya) помогает мне проверять обе темы на консолях с разными экранами.

В Companion откройте «Пресеты и доп. опции» и на следующей странице выберите «Об авторе и поддержка». Чтобы отсканировать ссылку Boosty с телефона, нажмите «Сохранить QR-код». В разделе «Информация» -> «Снимки» выберите файл и нажмите **A**. После сканирования снимок можно удалить.

---

## Автор и лицензии

- Дизайном и разработкой занимался Александр Гончаров ([Websanya](https://github.com/websanya)).
- В архивы вшиты шрифты [IBM Plex Sans](https://github.com/IBM/plex) (IBM Corp.) и [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) (JetBrains s.r.o.) по лицензии SIL Open Font License 1.1 (`fonts/OFL.txt`).
- Исходный код открыт по [MIT License](LICENSE), а готовые архивы `.muxthm` выходят под двойной лицензией MIT / GPL-3.0 для совместимости с [MustardOS/theme](https://github.com/MustardOS/theme).
