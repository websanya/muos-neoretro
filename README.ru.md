# NeoRetro для muOS

[English](README.md) | **Русский** · [Интерактивное Live-демо и лендинг](https://websanya.github.io/muos-neoretro/?lang=ru) · [Телеметрия muos-observer](https://websanya.github.io/muos-observer/?lang=ru)

![NeoRetro Dark & Light для muOS Andromeda](assets/previews/social-preview-1280x640.png)

**NeoRetro** (`v1.1.0`) — парная **темная и светлая** тема для **muOS 2606.0 Andromeda+** с опциональным пакетом **Companion** для настройки прямо на консоли.

Обе темы построены на единой параметрической целочисленной сетке под **все 5 родных разрешений muOS** (без растянутых `4:3` заглушек), со шрифтами *IBM Plex Sans* и *JetBrains Mono*, 6 встроенными цветовыми акцентами с синхронной подсветкой стиков RGB, компактным баром громкости в меню, непрозрачными 10-шаговыми HUD-индикаторами поверх **Pickles** и **RetroArch** и встроенным режимом горизонтальной карусели **Explore**.

---

## Основные темы (автономные `.muxthm`)

- **Два самостоятельных архива (`NeoRetro-Dark.muxthm` и `NeoRetro-Light.muxthm`):**
  - Содержат только стандартные файлы темы muOS и штатные конфиги подсветки `rgb/` (`rgbconf.sh`). Скрипты Companion и фоновые процессы в них не входят и не требуются.
  - **NeoRetro Dark:** глубокий темный фон (`#141122`), панели `#201B36`, трехслойные рамки и 3 акцента на выбор — розовый, бирюзовый или янтарный.
  - **NeoRetro Light:** теплая бумага (`#F4EDE0`), панели `#FFFDF7`, мягкие песочно-каменные рамки и 3 акцента — терракота, нефрит или кобальт для комфортной читаемости днем.
- **6 встроенных альтернативных палитр:** `Dark`, `Dark_Cyan`, `Dark_Amber` и `Light`, `Light_Jade`, `Light_Cobalt` в `alternate/`, каждая со своим `rgbconf.sh` для подсветки стиков.
- **Поддержка Pickles и встроенная рамка под бокс-арт:**
  - **Pickles** автоматически наследует активную тему (на карточке `Explore Content` указано `Pickles • RA • Standalone`).
  - На экранах `Explore`, `Collection` и `History` правая рамка витрины встроена прямо в обои (`wall/muxplore.png`), поэтому обычные обложки из **Scrappy**, **Artie**, **Boxart Buddy** или **Skraper** выглядят оформленными без дополнительной обработки.
- **Непрозрачные 10-шаговые HUD-оверлеи и компактный бар в меню:**
  - Полные наборы `0..9` (`alpha = 255`) в `<W>x<H>/overlay/{volume,bright,battery}/` для Dark (плотный обсидиан) и Light (теплый камень с тонким 1px контуром) во всех 5 разрешениях — игра сзади не просвечивает.
  - Компактная центрированная полоса громкости и яркости `[bar]` (`BAR_WIDTH` / `BAR_HEIGHT`) в системных меню.
- **Горизонтальная карусель в `Explore` (`v1.1.0`):**
  - `muxplore.ini` поддерживает и классический двухколоночный список, и 3-слотовую горизонтальную карусель (`ROW_COUNT = 1`, `COLUMN_COUNT = 3`, `NAVIGATION_TYPE = 4`) с отдельными фонами `wall/muxplore_carousel.png` (светлая бумага со световым пятном в Light, студийное свечение в Dark) и заглушками `default` / `default_focused`.
- **Медиа и экономия CPU:**
  - `muxlaunch.mp4` — легкий 6-секундный цикл `10fps MPEG-4 ASP` (~49 КБ в `640×480`) для минимальной нагрузки на CPU при софт-декодировании, со статическим fallback `muxlaunch.png`. На остальных экранах `ANIMATED_BACKGROUND = 0`.
  - В комплекте 21-секундный `screensaver.mp4` (галерея из 7 консолей с чистыми `out-in` переходами и fallback `screensaver.png`), короткие WAV-клики интерфейса и спокойный фоновый трек `music/neoretro_studio.ogg`.

![Нативные раскладки NeoRetro под 5 разрешений](assets/previews/multi-res-gallery.png)

### Живые скриншоты с железа (Anbernic RG 40XX H, `640×480`)

![Живые скриншоты NeoRetro на Anbernic RG 40XX H](assets/previews/live-rg40xxh-overview.png)

![Pickles, HUD-оверлей и визард Companion на Anbernic RG 40XX H](assets/previews/pickles-and-overlays-live.png)

![Горизонтальная карусель Explore v1.1.0 и компактный бар меню на RG 40XX H](assets/previews/v1.1-carousel-and-bar-live.png)

> **Проверка на железе:** протестировано вживую на Anbernic RG 40XX H (`640×480`), включая меню паузы Pickles в Dark и Light, 10-шаговые HUD-оверлеи поверх игр, визард `Lite / Full / Custom`, горизонтальную карусель `Explore` и проверку всех 5 разрешений методом из muOS FAQ #48. Скриншоты с реальных устройств `720×480`, `720×720`, `1024×768` и `1280×720` приветствуются.

---

## Поддерживаемые устройства и разрешения

| Разрешение | Соотношение | Поддерживаемые консоли на muOS | Геометрия раскладки |
| :--- | :---: | :--- | :--- |
| **`640×480`** | `4:3` | Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX | Поля `12px`, отступ `8px`, плитки `148×95`, 8 строк в списке |
| **`720×480`** | `3:2` | Anbernic RG34XX, RG34XX SP (и RG SP) | Поля `12px`, отступ `8px`, плитки `168×95`, колонки `344/344` |
| **`720×720`** | `1:1` | Anbernic RG CubeXX | Поля `12px`, отступ `8px`, квадратные плитки `168×168`, 11 строк |
| **`1024×768`** | `4:3` | TrimUI Brick | Поля `14px`, отступ `12px`, плитки `240×154`, HiDPI-шрифты `1.6×` |
| **`1280×720`** | `16:9` | TrimUI Smart Pro и вывод по Mini-HDMI на ТВ | Поля `14px`, отступ `12px`, плитки `304×150`, колонки `620/620` |

---

## Установка

### 1. Основные темы (автономно, рекомендуемый старт)

**Вариант A: с [GitHub Releases](https://github.com/websanya/muos-neoretro/releases)**
1. Скачай `NeoRetro-Dark.muxthm` и/или `NeoRetro-Light.muxthm`.
2. Скопируй в `SD1/ARCHIVE/` (или `SD2/ARCHIVE/`).
3. На консоли открой **Applications -> Archive Manager** и установи архив.
4. Выбери тему в **Configuration -> Customisation -> Theme Picker** (дополнительные акценты — в **Alternative Theme**).

**Вариант B: на консоли через Theme Download** *(после добавления в каталог `theme.muos.dev`)*
1. Открой **Configuration -> Customisation -> Theme Picker -> Theme Download**.
2. Скачай **NeoRetro Dark** и/или **NeoRetro Light**.

---

### 2. Опционально: `NeoRetro Companion` (`NeoRetro-Companion.muxzip`)

Написан на POSIX `#!/bin/sh` и встроенном в muOS Python 3.11 (только стандартная библиотека: без pip, сторонних бинарников и SSH). Работает через нативный **Task Toolkit** (`TASK_PROMPT`) и встроенный ImageMagick (`/usr/bin/magick`). Перед изменением любых файлов создается резервная копия.

**Установка:**
1. Скачай `NeoRetro-Companion.muxzip` с [GitHub Releases](https://github.com/websanya/muos-neoretro/releases) и положи в `ARCHIVE/`.
2. Установи через **Applications -> Archive Manager**, затем запусти **Applications -> Task Toolkit -> `NeoRetro - Setup & Personalize`**.

#### Интерактивный визард `Lite / Full / Custom`

`NeoRetro - Setup & Personalize` предлагает 3 профиля и может перезапускаться в любой момент:
- **`Lite (Art Only, No Daemons)`:** ставит только статическую персонализацию под модель консоли и 33 карточки папок консолей; не трогает `user_init` (или возвращает исходный из бэкапа) и останавливает фоновые процессы.
- **`Full (All Modules)`:** включает все модули ниже.
- **`Custom (Pick Modules)`:** выбор каждого модуля вручную — расписание День/Ночь (`07:00-20:00`, `06:00-19:00`, `08:00-21:00`, `Manual Only` или `Off`), пара акцентов (`Rose/Terracotta`, `Cyan/Jade`, `Amber/Cobalt`), ночная подсветка стиков (`Dim 7% Glow`, `Turn LEDs Off`, `Keep Theme / External RGB`), синхронизация теплоты экрана, визуальные пресеты, шаблоны скраперов и режим отображения `Explore`.

#### Модули Companion

| Модуль / Задача | Что делает |
| :--- | :--- |
| **Device Personalizer** | Читает `/opt/muos/device/config/` и подбирает `bootlogo`, экран зарядки, заставки переходов, `screensaver.png`, иконку `Explore Content` и карточку `PortMaster` под 12 моделей Anbernic и TrimUI (для остальных плат — универсальный вариант). |
| **Smart Folder Art** | По `core.cfg` и папкам ROM на SD1/SD2 подбирает 33 карточки консолей с характеристиками (`CPU`, `Video`, `Audio`, `Year`) под любые названия папок (`FC`, `NES`, `01_Nintendo` и т.д.), предварительно сохраняя бэкап `Folder/box*`. |
| **Explore View Mode (`v1.1.0`)** | Задача `NeoRetro - Explore View Mode` переключает 3 режима: **Список** (классический двухколоночный), **Гибрид** (горизонтальная карусель консолей на верхнем уровне + быстрый список игр внутри через `.nogrid`) и **Полная карусель** (консоли и игры). Генерирует парные карточки `<name>.png` и `<name>_focused.png` с годом выпуска (`16-BIT • 1990`) и честными пропорциями обложек игр; автоматически синхронизируется при смене Dark/Light. |
| **Live Collection Daemon (`inotify`)** | Спит на `0%` CPU через системный `inotify` + `select()`, ставится на паузу во время игр в **Pickles**, **RetroArch** и standalone-эмуляторах, и за ~1–1.5 сек пересобирает обложки-коллажи коллекций (`1–4` игры) при изменениях. Работает как с оформленными карточками NeoRetro, так и с сырыми обложками **Scrappy / Artie / Boxart Buddy**. |
| **Collection Customizer** | Редактор в `Task Toolkit` (`NeoRetro - Customize Collection`): позволяет задать акцент, сетку `1..4`, закрепленные игры и подпись отдельно для каждой коллекции через `.neoretro.json`. |
| **Day/Night Switcher & Night RGB** | Переключает Dark и Light (вместе с каталогами `box_*`, `grid_*` и обоями `muxplore`) по расписанию или вручную через `NeoRetro - Toggle Dark & Light`. Сохраняет выбранную пару акцентов в `active.txt`, подстраивает цвет стиков, ночью (`23:00–07:00`) приглушает или выключает LED и автоматически уступает управление **RGB Suite** в режиме `Lights Mode = External`. |
| **Visual Polish & Scraper Templates** | Опционально ставит `boxarttransition = 13` (убирает мигание обложек при быстрой прокрутке) и `savescreenshot = 0`, раскладывает XML-шаблоны **Scrappy** и маски **Artie** под 5 разрешений, а задача `NeoRetro - Frame System Boxart` оформляет сырые обложки по системам с живым счетчиком прогресса. |

> **Безопасное удаление и откат:** повторный запуск Setup в режиме `Lite` останавливает фоновый процесс и возвращает исходный `user_init`. Задача **Applications -> Task Toolkit -> `NeoRetro - Uninstall & Restore`** останавливает демоны, удаляет файлы Companion, убирает созданные `.nogrid` маркеры и восстанавливает из бэкапа заставки, обложки, настройки RGB, `gridmodecontent` и визуальные параметры. Конфиги RetroArch и Pickles Companion не трогает.

---

## Сборка из исходников

[![Validate](https://github.com/websanya/muos-neoretro/actions/workflows/validate.yml/badge.svg)](https://github.com/websanya/muos-neoretro/actions/workflows/validate.yml)

Требуется Python 3.10+, Pillow (`pip install pillow`), `rsvg-convert` (`librsvg2-bin` / `librsvg`) и `ffmpeg` (опционально, для `.mp4` циклов и `.ogg` музыки).

```bash
# Полная сборка 5 разрешений, строгая валидация (--strict-rgb) и упаковка dist/*.muxthm + dist/*.muxzip
python3 tools/build-release.py

# Быстрая сборка без перекодирования MP4
python3 tools/build-release.py --no-mp4
```

Подробности архитектуры и добавления новых устройств — в [CONTRIBUTING.md](CONTRIBUTING.md), история версий — в [CHANGELOG.md](CHANGELOG.md).

---

## Автор и лицензии

- **Дизайн и разработка:** Александр Гончаров ([Websanya](https://github.com/websanya))
- **Шрифты:** [IBM Plex Sans](https://github.com/IBM/plex) (IBM Corp.) и [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) (JetBrains s.r.o.), лицензия **SIL Open Font License 1.1** (`fonts/OFL.txt`).
- **Лицензия:** [MIT License](LICENSE) *(релизные пакеты `.muxthm` распространяются под двойной лицензией MIT / GPL-3.0 для совместимости с [MustardOS/theme](https://github.com/MustardOS/theme))*.
