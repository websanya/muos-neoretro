# NeoRetro для muOS

[English](README.md) | **Русский** · [Интерактивное демо и сайт](https://websanya.github.io/muos-neoretro/?lang=ru) · [Телеметрия muos-observer](https://websanya.github.io/muos-observer/?lang=ru)

![NeoRetro Dark & Light для muOS Andromeda](assets/previews/social-preview-1280x640.png)

В **NeoRetro** (`v1.1.0`) входят **темная и светлая** темы для **muOS 2606.0 Andromeda+**. Дополнительно можно поставить пакет **Companion**, чтобы настроить графику и режимы прямо на консоли.

Для каждого из **5 родных разрешений muOS** собрана своя верстка без растягивания из `4:3`. В архивах лежат шрифты *IBM Plex Sans* и *JetBrains Mono*, 6 палитр с синхронной RGB-подсветкой стиков, компактная шкала громкости и яркости в меню, непрозрачные 10-шаговые HUD-оверлеи поверх **Pickles** и **RetroArch** и горизонтальная карусель на 3 карточки в **Explore**.

---

## Основные темы (самостоятельные `.muxthm`)

Архивы `NeoRetro-Dark.muxthm` и `NeoRetro-Light.muxthm` работают сами по себе. Внутри лежат только стандартные файлы темы muOS и штатные конфиги подсветки `rgb/rgbconf.sh`, без скриптов Companion и фоновых служб.

- **Две темы и 6 акцентов:** в `NeoRetro Dark` темный фон `#141122`, панели `#201B36`, трехслойные рамки и 3 акцента (`Dark`, `Dark_Cyan`, `Dark_Amber`: розовый, циан, янтарь). В `NeoRetro Light` светлый бумажный фон `#F4EDE0`, панели `#FFFDF7`, мягкие рамки и 3 акцента для дневного света (`Light`, `Light_Jade`, `Light_Cobalt`: терракота, нефрит, кобальт). Каждый вариант в `alternate/` меняет и цвет стиков через свой `rgbconf.sh`.
- **Pickles и встроенная рамка под обложки:** **Pickles** сам подхватывает цвета и шрифты активной темы, а на карточке `Explore Content` указано `Pickles • RA • Standalone`. В `Explore`, `Collection` и `History` рамка справа уже встроена в обои `wall/muxplore.png`, поэтому обычные обложки из **Scrappy**, **Artie**, **Boxart Buddy** или **Skraper** сразу сидят ровно и сочетаются с карточками NeoRetro.
- **Непрозрачные HUD-оверлеи `0..9` и компактная шкала:** в каталогах `<W>x<H>/overlay/{volume,bright,battery}/` лежат полные наборы `0..9` с `alpha = 255` для всех 5 разрешений. В Dark подложка сплошная темная `#161224`, в Light светло-бежевая `#EAE0D0` с контуром `1px`, поэтому игра сзади не просвечивает. В меню работает центрированная шкала громкости и яркости `[bar]` с отдельными размерами `BAR_WIDTH` и `BAR_HEIGHT` под каждый экран.
- **Горизонтальная карусель в `Explore` (`v1.1.0`):** `muxplore.ini` работает и как классический двухколоночный список, и как карусель на 3 карточки (`ROW_COUNT = 1`, `COLUMN_COUNT = 3`, `NAVIGATION_TYPE = 4`). Для карусели есть отдельные фоны `wall/muxplore_carousel.png` и запасные плитки `default` и `default_focused`.
- **Легкие зацикленные ролики и звук:** фоновый цикл главного меню `muxlaunch.mp4` длится 6 секунд (`10fps`, `MPEG-4 ASP` в родном разрешении, `48–49 КБ` для `640×480`), а без видео сработает статичная картинка `muxlaunch.png`. Я замерил работу на Anbernic RG 40XX H через [`muos-observer`](https://websanya.github.io/muos-observer/?lang=ru): переход с `H.264 High 24fps` на `MPEG-4 ASP` (`-bf 0`, BT.601) снизил нагрузку `video_decode` на H700 на **~85%** (`33.8% -> 5.0%`), общую загрузку `muxfrontend` с `59.6%` до `21.6%`, а температуру SoC в простое примерно на **5°C**. На остальных экранах фоновая анимация отключена (`ANIMATED_BACKGROUND = 0`).
- **Заставка и аудио:** в комплекте 21-секундная заставка `screensaver.mp4` (`12fps`, 7 консолей с переходами `out-in`, стационарный дизеринг `4×4 Bayer` против цветовых полос в темной теме и запасная картинка `screensaver.png`), короткие WAV-клики меню и спокойная фоновая музыка `music/neoretro_studio.ogg`.

![Раскладки NeoRetro под все 5 родных разрешений](assets/previews/multi-res-gallery.png)

### Скриншоты с Anbernic RG 40XX H (`640×480`)

![Скриншоты NeoRetro на Anbernic RG 40XX H](assets/previews/live-rg40xxh-overview.png)

![Pickles, непрозрачный HUD-оверлей и мастер настройки Companion на Anbernic RG 40XX H](assets/previews/pickles-and-overlays-live.png)

![Горизонтальная карусель Explore v1.1.0 и компактная шкала громкости на RG 40XX H](assets/previews/v1.1-carousel-and-bar-live.png)

> **Проверка на железе:** я проверил тему вживую на Anbernic RG 40XX H (`640×480`): меню паузы Pickles в Dark и Light, непрозрачные HUD-оверлеи `0..9` поверх игр, мастер `Lite / Full / Custom`, горизонтальную карусель `Explore` и все 5 разрешений методом из muOS FAQ #48, а также снял замеры CPU и температуры через `muos-observer`. Если у вас консоль на `720×480`, `720×720`, `1024×768` или `1280×720`, присылайте скриншоты в Issues или PR.

---

## Поддерживаемые устройства и разрешения

| Разрешение | Соотношение | Поддерживаемые консоли на muOS | Геометрия раскладки |
| :--- | :---: | :--- | :--- |
| **`640×480`** | `4:3` | Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX | Поля `12px`, отступ `8px`, плитки `148×95`, шкала `320×40`, 8 строк |
| **`720×480`** | `3:2` | Anbernic RG34XX, RG34XX SP (и RG SP) | Поля `12px`, отступ `8px`, плитки `168×95`, шкала `320×40`, колонки `344/344` |
| **`720×720`** | `1:1` | Anbernic RG CubeXX | Поля `12px`, отступ `8px`, плитки `168×168`, шкала `360×44`, 11 строк |
| **`1024×768`** | `4:3` | TrimUI Brick | Поля `14px`, отступ `12px`, плитки `240×154`, шкала `512×64`, HiDPI `1.6×` |
| **`1280×720`** | `16:9` | TrimUI Smart Pro и вывод по Mini-HDMI на ТВ | Поля `14px`, отступ `12px`, плитки `304×150`, шкала `480×60`, колонки `620/620` |

---

## Установка

### 1. Основные темы (самостоятельные, с них лучше начать)

**Вариант A: с [GitHub Releases](https://github.com/websanya/muos-neoretro/releases)**
1. Скачайте `NeoRetro-Dark.muxthm`, `NeoRetro-Light.muxthm` или оба архива.
2. Скопируйте файлы в `SD1/ARCHIVE/` или `SD2/ARCHIVE/`.
3. Откройте на консоли **Applications -> Archive Manager** и установите архивы.
4. Выберите тему в **Configuration -> Customisation -> Theme Picker** (дополнительные акценты лежат в **Alternative Theme**).

**Вариант B: прямо на консоли через Theme Download** *(после добавления в каталог `theme.muos.dev`)*
1. Откройте **Configuration -> Customisation -> Theme Picker -> Theme Download**.
2. Скачайте **NeoRetro Dark**, **NeoRetro Light** или обе темы.

---

### 2. Дополнительно: `NeoRetro Companion` (`NeoRetro-Companion.muxzip`)

Скрипты написаны на POSIX `#!/bin/sh` и встроенном в muOS Python 3.11 со стандартной библиотекой, без pip, сторонних бинарников и SSH. Все задачи запускаются через штатный **Task Toolkit** (`TASK_PROMPT`) и используют встроенный ImageMagick (`/usr/bin/magick`). Перед правкой любого файла скрипт сохраняет резервную копию.

**Установка:**
1. Скачайте `NeoRetro-Companion.muxzip` с [GitHub Releases](https://github.com/websanya/muos-neoretro/releases) и скопируйте в `ARCHIVE/`.
2. Установите через **Applications -> Archive Manager**, затем запустите **Applications -> Task Toolkit -> `NeoRetro - Setup & Personalize`**.

#### Мастер настройки `Lite / Full / Custom`

`NeoRetro - Setup & Personalize` предлагает 3 профиля и запускается повторно в любой момент:
- `Lite (Art Only, No Daemons)`: ставит только статичную графику под модель консоли и 33 карточки папок, оставляет `user_init` нетронутым (или возвращает его из копии) и останавливает фоновые процессы.
- `Full (All Modules)`: включает все модули ниже.
- `Custom (Pick Modules)`: дает включить каждый модуль отдельно, задать расписание День/Ночь (`07:00-20:00`, `06:00-19:00`, `08:00-21:00`, `Manual Only` или `Off`), выбрать пару акцентов (`Rose/Terracotta`, `Cyan/Jade`, `Amber/Cobalt`), ночной режим стиков (`Dim 7% Glow`, `Turn LEDs Off`, `Keep Theme / External RGB`), теплоту экрана, режим `Explore`, визуальные настройки и шаблоны скраперов.

#### Модули Companion

| Модуль / Задача | Что делает |
| :--- | :--- |
| **Device Personalizer** | Читает `/opt/muos/device/config/` и подбирает под вашу консоль `bootlogo`, экран зарядки, заставки переходов, `screensaver.png`, иконку `Explore Content` и карточку `PortMaster` для 12 моделей Anbernic и TrimUI. Для остальных плат ставит универсальный набор. |
| **Smart Folder Art** | Просматривает `core.cfg` и папки с ROM на SD1/SD2, привязывает 33 карточки консолей с характеристиками (`CPU`, `Video`, `Audio`, `Year`) к любым именам папок (`FC`, `NES`, `01_Nintendo` и т. д.) и сначала копирует исходные `Folder/box*`. |
| **Explore View Mode (`v1.1.0`)** | Задача `NeoRetro - Explore View Mode` переключает 3 вида: **Список** (двухколоночный), **Гибрид** (карусель консолей в корне и быстрый список игр внутри папок через служебные `.nogrid`, не трогая ваши ручные настройки) и **Полная карусель** для консолей и игр. Строит пары `<name>.png` и `<name>_focused.png` с годом выхода (`16-BIT • 1990`), сохраняет родные пропорции обложек и сам обновляет наборы при смене Dark/Light. |
| **Live Collection Daemon (`inotify`)** | Не тратит CPU в простое благодаря блокирующему `inotify` + `select()`, замирает на время игр в **Pickles**, **RetroArch** и отдельных эмуляторах, а когда список меняется, за `~1–1.5` сек пересобирает коллаж из `1–4` обложек. Работает с карточками NeoRetro и обычными обложками **Scrappy / Artie / Boxart Buddy**. |
| **Collection Customizer** | Редактор в `Task Toolkit` (`NeoRetro - Customize Collection`): задает акцентный цвет, сетку `1..4`, закрепленные игры и подпись отдельно для каждой коллекции в `.neoretro.json`. |
| **Day/Night Switcher & Night RGB** | Переключает Dark и Light вместе с каталогами `box_*`, `grid_*` и обоями `muxplore` по расписанию или вручную через `NeoRetro - Toggle Dark & Light`. Сохраняет выбранную пару акцентов в `active.txt`, подстраивает стики, а с `23:00` до `07:00` приглушает или выключает LED. Если в **RGB Suite** включен режим `Lights Mode = External`, скрипт не трогает подсветку. |
| **Visual Polish & Scraper Templates** | По желанию ставит `boxarttransition = 13` (убирает мигание обложек при быстрой прокрутке) и `savescreenshot = 0`, кладет XML-шаблоны **Scrappy** и маски **Artie** (подходят и для **Boxart Buddy**) для всех 5 разрешений. Отдельная задача `NeoRetro - Frame System Boxart` оформляет обычные обложки по системам и выводит прогресс в `TASK_STATUS`. |

> **Безопасный откат и удаление:** повторный запуск Setup в профиле `Lite` останавливает фоновую службу и возвращает исходный `user_init`. Задача **Applications -> Task Toolkit -> `NeoRetro - Uninstall & Restore`** останавливает все демоны, удаляет файлы Companion и созданные им метки `.nogrid`, после чего возвращает из копий заставки, обложки, настройки RGB, `gridmodecontent` и визуальные параметры. Companion не трогает конфиги RetroArch, переопределения ядер и настройки Pickles.

---

## Сборка из исходников

[![Validate](https://github.com/websanya/muos-neoretro/actions/workflows/validate.yml/badge.svg)](https://github.com/websanya/muos-neoretro/actions/workflows/validate.yml)

Понадобятся Python 3.10+, Pillow (`pip install pillow`), `rsvg-convert` (`librsvg2-bin` / `librsvg`) и `ffmpeg` (если нужны `.mp4` ролики и `.ogg` музыка).

```bash
# Сборка под все 5 разрешений, строгая проверка (--strict-rgb) и упаковка dist/*.muxthm + dist/*.muxzip
python3 tools/build-release.py

# Быстрая сборка без перекодирования MP4
python3 tools/build-release.py --no-mp4
```

Как устроен проект и как добавить новую консоль, читайте в [CONTRIBUTING.md](CONTRIBUTING.md), историю версий смотрите в [CHANGELOG.md](CHANGELOG.md).

---

## Автор и лицензии

- **Дизайн и разработка:** Александр Гончаров ([Websanya](https://github.com/websanya))
- **Шрифты:** [IBM Plex Sans](https://github.com/IBM/plex) (IBM Corp.) и [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) (JetBrains s.r.o.) по лицензии **SIL Open Font License 1.1** (`fonts/OFL.txt`).
- **Лицензия:** [MIT License](LICENSE) *(готовые архивы `.muxthm` выходят под двойной лицензией MIT / GPL-3.0 для совместимости с [MustardOS/theme](https://github.com/MustardOS/theme))*.
