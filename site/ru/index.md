# Темы NeoRetro Dark и Light для muOS Andromeda.

> Две самостоятельные темы .muxthm для muOS (MustardOS) 2606.0 Andromeda+ с отдельной версткой под все 5 разрешений от 640×480 до 1280×720 (Anbernic RG40XX, RG35XX, RG34XX, RG CubeXX, TrimUI Brick и Smart Pro). Сами темы открывают Explore классическим списком и дают непрозрачные оверлеи поверх Pickles и RetroArch, а дополнительный пакет Companion без SSH включает карусель Explore и синхронизацию тем RetroArch по желанию (Ozone, XMB, RGUI).

- Canonical page: https://websanya.github.io/muos-neoretro/ru/
- GitHub: https://github.com/websanya/muos-neoretro
- Release `v1.2.0`: https://github.com/websanya/muos-neoretro/releases/tag/v1.2.0
- `llms.txt`: https://websanya.github.io/muos-neoretro/llms.txt

## Три режима Explore: меняйте вид прямо на консоли

Самостоятельные темы .muxthm открывают Content Explorer классическим двухколоночным списком (muxplore.ini). С пакетом Companion задача NeoRetro - Explore View Mode переключает гибридный режим и горизонтальную карусель на 3 карточки (NAVIGATION_TYPE = 0). Если вы уже пользуетесь Hybrid или Full Carousel из v1.2.0, обновите обе темы и Companion, затем снова запустите Explore View Mode.

### Карусель консолей + быстрый список игр (`gridmodecontent=1 + .nogrid`)
Листайте консоли по горизонтали на витрине из 3 карточек с годом выхода, а кнопкой A открывайте двухколоночный список игр. Внутри папок вид переключают служебные файлы .nogrid.
- Для каждой системы создается пара картинок: компактная боковая <name>.png и центральная <name>_focused.png с разрядностью и годом выпуска.
- Переключает scheme/muxplore.ini на раскладку карусели с NAVIGATION_TYPE = 0 и ставит светлый фон или приглушенное темное свечение.
- NeoRetro трогает только свои файлы .nogrid и не меняет папки, которые вы настроили вручную.

### Горизонтальная карусель для консолей и игр (`gridmodecontent=1 (все папки)`)
Листайте в одной карусели и консоли, и игры. Центральная карточка сохраняет родные пропорции коробок NES, DOS, GBA и PlayStation.
- Скрипт аккуратно обрезает готовые карточки NeoRetro или берет обычные обложки из Scrappy, Artie и Boxart Buddy.
- Боковые карточки приглушены, чтобы центральная игра сразу выделялась.
- Когда вы меняете темную и светлую тему, каталоги grid_dark и grid_light переключаются сами.

### Двухколоночный список и рамка под обложки (`gridmodecontent=0`)
Режим по умолчанию для самостоятельных архивов .muxthm (scheme/muxplore.ini), работает без Companion. Обычные обложки из скраперов ровно вписываются в рамку в правой части экрана.
- Большие библиотеки ROM прокручиваются мгновенно: на экране помещается от 8 до 11 строк.
- Подходят и обычные обложки из Scrappy, Artie, Boxart Buddy и Skraper, и оформленные карточки NeoRetro.
- В любой момент можно вернуться сюда через Explore View Mode или Uninstall & Restore.

## Анимация настроена под программный декодер H700

Я перевел фон главного меню с H.264 High при 24 кадрах/с на MPEG-4 в родном разрешении при 10 кадрах/с.

### Ролики в родном разрешении экрана
В архиве есть ролик под каждое разрешение, поэтому LVGL может вывести его без масштабирования.

### Заставка 21 сек: переходы out-in и дизеринг Bayer
Каждая из 7 консолей появляется, задерживается и исчезает до старта следующей, поэтому силуэты не накладываются друг на друга. Стационарный дизеринг 4×4 Bayer убирает полосы на темном фоне.

### ANIMATED_BACKGROUND = 0 на всех остальных экранах
Анимация крутится только на главном экране: ролик muxlaunch.mp4 (~49 КБ для 640×480) с запасной картинкой muxlaunch.png. В Explore, коллекциях, настройках и Pickles видеодекодер не запускается.

## Единая схема верстки под все 5 родных разрешений muOS

| Разрешение | Формат | Поддерживаемые консоли muOS | Геометрия |
|---|---|---|---|
| 640×480 | 4:3 | Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX | Поля 12px, отступ 8px, плитки 148×95, шкала 320×40, 8 строк |
| 720×480 | 3:2 | Anbernic RG34XX, RG34XX SP (и RG SP) | Поля 12px, отступ 8px, плитки 168×95, шкала 320×40, колонки 344/344 |
| 720×720 | 1:1 | Anbernic RG CubeXX | Поля 12px, отступ 8px, плитки 168×168, шкала 360×44, 11 строк |
| 1024×768 | 4:3 | TrimUI Brick | Поля 14px, отступ 12px, плитки 240×154, шкала 512×64, HiDPI 1.6× |
| 1280×720 | 16:9 | TrimUI Smart Pro и вывод по Mini-HDMI на ТВ | Поля 14px, отступ 12px, плитки 304×150, шкала 480×60, колонки 620/620 |

## Настройка на консоли, темы RetroArch и безопасный откат без SSH

Работает на POSIX sh, встроенном Python 3.11 (только стандартная библиотека) и ImageMagick. Выбирайте профиль Lite (только графика), Full или Custom.

### Интерактивный мастер настройки (Lite / Full / Custom)
Запускается прямо в muOS Task Toolkit. Профиль Lite ставит только графику без фоновых служб, Full включает все модули, а в Custom вы отмечаете нужное вручную.

### Синхронизация тем RetroArch (v1.2.0 · 3 движка)
Темы Dark и Light для Ozone, XMB и RGUI во всех 3 парах акцентов. Синхронизация включается по желанию, по умолчанию сохраняет menu_driver и не трогает переопределения ядер и ремапы.

### Графика консоли, карточки и box art (12 консолей · 33 системы)
Подбирает bootlogo и заставки по /opt/muos/device/config/ и привязывает 33 карточки систем через core.cfg. Setup и Frame System Boxart выравнивают настройки box art (Fullscreen + Behind, Middle Right, без отступов), не включая отключенные обложки.

### Служба коллажей (inotify) (0% CPU в простое)
Спит без нагрузки на процессор (inotify + select()), замирает на время игры в Pickles и RetroArch и собирает коллаж из 1–4 обложек за ~1–1.5 сек.

### Смена День/Ночь и ночной RGB (Совместим с RGB Suite)
Переключает темную и светлую темы вместе с каталогами обложек, обоями и схемой muxplore, акцентами и RetroArch (если включен) по расписанию или вручную. В режиме External не трогает RGB Suite.

### Удаление с возвратом копий (Откат в 1 запуск)
Companion перед любой правкой сохраняет резервную копию. Uninstall & Restore останавливает службы, удаляет созданные NeoRetro метки .nogrid и возвращает исходные настройки box art, копии файлов и все 33 управляемых ключа RetroArch.

## Установка на muOS Andromeda за 3 шага

Обе темы .muxthm работают сами по себе и открывают Explore списком. Пакет NeoRetro-Companion.muxzip ставьте по желанию, если нужна графика под вашу модель, карусель Explore, выравнивание box art, темы RetroArch или смена День/Ночь.

1. Скопируйте архивы в ARCHIVE/. Скачайте NeoRetro-Dark.muxthm и/или NeoRetro-Light.muxthm (а при желании и NeoRetro-Companion.muxzip) в папку SD1/ARCHIVE/ или SD2/ARCHIVE/.
2. Установите через Archive Manager. Откройте Applications -> Archive Manager на консоли, установите архивы и выберите тему в Configuration -> Customisation -> Theme Picker.
3. По желанию: мастер, Explore и RetroArch. Если ставили Companion, откройте Applications -> Task Toolkit -> NeoRetro - Setup & Personalize. Позже вид можно менять через Explore View Mode и RetroArch Theme.

- `NeoRetro-Dark.muxthm`: https://github.com/websanya/muos-neoretro/releases/download/v1.2.0/NeoRetro-Dark.muxthm
- `NeoRetro-Light.muxthm`: https://github.com/websanya/muos-neoretro/releases/download/v1.2.0/NeoRetro-Light.muxthm
- `NeoRetro-Companion.muxzip`: https://github.com/websanya/muos-neoretro/releases/download/v1.2.0/NeoRetro-Companion.muxzip

## Частые вопросы

### Нужен ли NeoRetro Companion для работы самих тем?
Нет. Архивы NeoRetro-Dark.muxthm и NeoRetro-Light.muxthm работают полностью самостоятельно: они открывают Content Explorer классическим списком во всех 5 разрешениях, включают 6 акцентов, компактную шкалу громкости, непрозрачные HUD-оверлеи, рамку под обложки и штатные скрипты rgbconf.sh.

### Поддерживает ли NeoRetro оформление самого RetroArch (Ozone, XMB и RGUI)?
Да, через отдельный модуль в NeoRetro-Companion.muxzip (Task Toolkit -> NeoRetro - RetroArch Theme или шаг 7/7 в режиме Custom). Каждый движок сохраняет свою родную компоновку, текущий menu_driver по умолчанию сохраняется, переопределения ядер не трогаются, темы переключаются вместе с Днем/Ночью, а Disable & Restore Original RetroArch или Uninstall & Restore возвращают исходные значения всех 33 ключей.

### Подходит ли NeoRetro для TrimUI Brick (1024×768), RG CubeXX (720×720), RG34XX (720×480) и TrimUI Smart Pro (1280×720)?
Да. Для каждого из 5 родных разрешений muOS собраны свои поля, сетки, размеры шрифтов и оверлеи 0..9 без растягивания макета 4:3. На живом железе тема проверена на Anbernic RG 40XX H (640×480), а все 5 разрешений проверены переключением экрана по инструкции muOS FAQ #48.

### Работает ли тема с Pickles в muOS 2606.0 Andromeda?
Да. Pickles автоматически подхватывает цвета, шрифты и списки активной темы, а 10-шаговые непрозрачные оверлеи NeoRetro рисуются поверх игр и в Pickles, и в RetroArch.

### Можно ли переключаться между горизонтальной каруселью Explore и обычными списками игр?
Да. Самостоятельные темы по умолчанию открывают список (muxplore.ini). При установке пакета NeoRetro Companion задача NeoRetro - Explore View Mode в Task Toolkit переключает список, гибридный режим (карусель консолей с NAVIGATION_TYPE = 0 в корне и быстрые списки игр внутри папок) и полную карусель. При обновлении с v1.2.0 Hybrid или Full Carousel обновите темы вместе с Companion и запустите Explore View Mode заново.

### Поддерживает ли тема русский и другие языки интерфейса muOS?
Да. Начиная с v1.1.1, верхний баннер главного меню оставляет место под штатный перевод CURRENT_ITEM_LABEL из Weblate, не запекая английские заголовки в фоновую картинку.

### Не конфликтует ли Companion с RGB Suite, Scrappy, Artie и Boxart Buddy?
Нет. Ночное затемнение подсветки проверяет параметр RGB_EXTERNAL и в режиме External оставляет стики за RGB Suite. Setup и Frame System Boxart выравнивают настройки box art под Fullscreen + Behind и Middle Right без отступов (не трогая отключенный box art), поэтому полноэкранные карточки точно попадают в рамку, обычные обложки остаются справа, а Uninstall & Restore возвращает прежние значения.

### В каком формате анимация главного меню?
Ролик muxlaunch.mp4 длится 6 секунд (MPEG-4 в родном разрешении, 10 кадров/с, около 49 КБ при 640×480). В комплекте есть статичный кадр muxlaunch.png. На остальных экранах фон статичный.

## muos-observer для muOS

Считает часы в играх, собирает карточки Gaming Wrapped и записывает разряд батареи во сне. Хранит данные в SQLite и экспортирует метрики для Prometheus, Grafana и Zabbix в том же стиле, что и NeoRetro. В интерфейсе и на карточках используются палитры NeoRetro.
- https://websanya.github.io/muos-observer/ru/
- Author: Александр Гончаров (`websanya`), https://websanya.ru/
