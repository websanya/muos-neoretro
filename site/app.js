/* ==========================================================================
   NeoRetro for muOS — GitHub Pages Interactive Client
   Synced 1:1 with muos-observer design system (EN / RU, System / Light / Dark)
   ========================================================================== */

(function () {
  "use strict";

  const ECOSYSTEM_LINKS = {
    observerUrl: "https://websanya.github.io/muos-observer/",
    repoUrl: "https://github.com/websanya/muos-neoretro",
    releaseUrl: "https://github.com/websanya/muos-neoretro/releases/tag/v1.1.0",
    darkUrl: "https://github.com/websanya/muos-neoretro/releases/download/v1.1.0/NeoRetro-Dark.muxthm",
    lightUrl: "https://github.com/websanya/muos-neoretro/releases/download/v1.1.0/NeoRetro-Light.muxthm",
    companionUrl: "https://github.com/websanya/muos-neoretro/releases/download/v1.1.0/NeoRetro-Companion.muxzip",
    docsReadmeUrl: "https://github.com/websanya/muos-neoretro/blob/main/README.md",
    docsChangelogUrl: "https://github.com/websanya/muos-neoretro/blob/main/CHANGELOG.md",
    docsContribUrl: "https://github.com/websanya/muos-neoretro/blob/main/CONTRIBUTING.md",
    licenseUrl: "https://github.com/websanya/muos-neoretro/blob/main/LICENSE"
  };

  const LOCALIZED_DOC_LINKS = {
    en: {
      docsReadmeUrl: "https://github.com/websanya/muos-neoretro/blob/main/README.md"
    },
    ru: {
      docsReadmeUrl: "https://github.com/websanya/muos-neoretro/blob/main/README.ru.md"
    }
  };

  const CONSOLES = [
    { id: "fc", name: "Nintendo Famicom (74)", tag: "8-BIT  •  1983", img: "assets/consoles/fc.png" },
    { id: "sfc", name: "Nintendo Super Famicom (64)", tag: "16-BIT  •  1990", img: "assets/consoles/sfc.png" },
    { id: "gba", name: "Nintendo Game Boy Advance (42)", tag: "32-BIT  •  2001", img: "assets/consoles/gba.png" },
    { id: "md", name: "Sega Mega Drive (36)", tag: "16-BIT  •  1988", img: "assets/consoles/md.png" },
    { id: "ps", name: "Sony PlayStation (18)", tag: "32-BIT  •  1994", img: "assets/consoles/ps.png" },
    { id: "n64", name: "Nintendo 64 (12)", tag: "64-BIT  •  1996", img: "assets/consoles/n64.png" },
    { id: "dos", name: "DOS (5)", tag: "IBM PC  •  DOS", img: "assets/consoles/dos.png" },
    { id: "doom", name: "DOOM (8)", tag: "ID TECH 1  •  1993", img: "assets/consoles/doom.png" }
  ];

  const I18N = {
    en: {
      ecosystemStrip: {
        label: "Companion telemetry",
        linkText: "muos-observer for muOS",
        releaseBadge: "v1.1.0",
        licenseBadge: "MIT / GPL-3.0",
        resBadge: "5 native resolutions"
      },
      nav: {
        links: { demo: "Live Demo", explore: "Explore Modes", companion: "Companion", install: "Install" },
        langOptions: { en: "EN", ru: "RU" },
        themeOptions: { system: "System", light: "Light", dark: "Dark" },
        githubLabel: "GitHub"
      },
      hero: {
        kicker: "muOS 2606.0 Andromeda+, 5 native resolutions",
        headline: "Paired Dark & Light themes engineered for every muOS screen.",
        subhead: "NeoRetro ships two standalone .muxthm themes built from one parametric integer layout engine across 640×480 to 1280×720, paired with opaque Pickles & RetroArch HUD overlays, a 3-slot Horizontal Explore Carousel, and an optional zero-SSH Companion Pack.",
        facts: ["5 native resolutions", "6 accents + stick RGB", "Opaque Pickles & RA HUDs"],
        ctaPrimary: "Download v1.1.0",
        ctaSecondary: "Explore View Modes",
        ctaRepo: "View on GitHub",
        buildLabel: "Build all 5 resolutions and validate locally from source",
        copyButton: "Copy",
        copiedButton: "Copied",
        buildNote: "Outputs dist/NeoRetro-Dark.muxthm, dist/NeoRetro-Light.muxthm, and dist/NeoRetro-Companion.muxzip verified with --strict-rgb."
      },
      demo: {
        eyebrow: "Interactive live preview",
        title: "Click through NeoRetro right in your browser",
        subhead: "Switch screens, scroll the live Horizontal Carousel with arrows or buttons, test all 6 accents with matching stick RGB LEDs, and trigger the compact volume bar or opaque in-game HUD.",
        screenLabel: "Screen",
        accentLabel: "Accent & Stick RGB",
        screens: {
          carousel: "Carousel",
          main: "Main Menu",
          list: "Explore List",
          collection: "Collections",
          pickles: "Pickles"
        },
        accents: {
          primary: "Rose / Terracotta",
          cool: "Cyan / Jade",
          warm: "Amber / Cobalt"
        },
        hint: "Use ← / → buttons or keyboard arrows in Carousel mode, and Vol+/Vol− to preview the opaque HUD indicator."
      },
      exploreModes: {
        eyebrow: "New in v1.1.0",
        title: "Three Explore layouts, switchable right on the handheld",
        subhead: "Run NeoRetro - Explore View Mode in Task Toolkit anytime to swap between classic dual-column lists, a console-only carousel with fast game lists, or full carousel browsing.",
        tabs: [
          { audience: "Recommended", label: "Hybrid Mode" },
          { audience: "Visual browsing", label: "Full Carousel" },
          { audience: "Standalone default", label: "Classic List" }
        ],
        panels: {
          hybrid: {
            audience: "Recommended",
            tag: "gridmodecontent=1 + .nogrid",
            title: "Consoles Carousel + Fast Games List",
            summary: "Browse consoles horizontally through a 3-slot Vitrine Pedestal carousel with release-year badges, then press A to drop into the fast dual-column game list via tracked .nogrid markers.",
            bullets: [
              "Generates paired <name>.png (35% smaller side neighbors) and <name>_focused.png (Vitrine Pedestal + BIT • YEAR tag).",
              "Sunlit archival ivory backdrop on Light, layered radial studio glow on Dark.",
              "Tracks only NeoRetro-created .nogrid markers so user-defined folders stay untouched."
            ],
            shotDark: "assets/screens/dark_carousel.png",
            shotLight: "assets/screens/light_carousel.png"
          },
          carousel: {
            audience: "Visual browsing",
            tag: "gridmodecontent=1 (All folders)",
            title: "Full Horizontal Carousel for Consoles & Games",
            summary: "Flip horizontally through both systems and scraped game boxes with true NES, GBA, and PS1 aspect ratios inside the Vitrine Pedestal.",
            bullets: [
              "Auto-crops pre-framed NRV_Card boxart or uses raw Scrappy / Artie / Boxart Buddy covers cleanly.",
              "High-key pastel lifting on Light and 0.56 dimming on Dark keep side neighbors crisp without muddy smears.",
              "Automatically syncs grid_dark and grid_light whenever Dark/Light switches."
            ],
            shotDark: "assets/screens/dark_hybrid.png",
            shotLight: "assets/screens/light_carousel.png"
          },
          list: {
            audience: "Standalone default",
            tag: "gridmodecontent=0",
            title: "Classic Dual-Column List + Built-In Boxart Frame",
            summary: "Works completely standalone out of the box with zero Companion scripts. Standard scraped box art sits cleanly inside the right-hand wallpaper frame.",
            bullets: [
              "Instant scrolling across hundreds of ROMs per console with 8 to 11 visible rows.",
              "Compatible with raw Scrappy, Artie, Boxart Buddy, and Skraper covers as well as NeoRetro framed cards.",
              "Reverts cleanly in 1 click from Explore View Mode or Uninstall & Restore."
            ],
            shotDark: "assets/screens/dark_list.png",
            shotLight: "assets/screens/light_list.png"
          }
        }
      },
      resolutions: {
        eyebrow: "Parametric layout engine",
        title: "One integer layout spec across all 5 muOS resolutions",
        subhead: "Every resolution has its own mathematically verified margins, grid cell sizes, font scales, and overlay HUD dimensions — no stretched 4:3 fallbacks.",
        cols: { res: "Resolution", aspect: "Aspect", devices: "Supported muOS Handhelds", geometry: "Layout Geometry" },
        rows: [
          ["640×480", "4:3", "Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX", "12px margin, 8px gutter, 148×95 grid tiles, 320×40 bar, 8-row lists"],
          ["720×480", "3:2", "Anbernic RG34XX, RG34XX SP (and RG SP)", "12px margin, 8px gutter, 168×95 grid tiles, 344/344 dual-column split"],
          ["720×720", "1:1", "Anbernic RG CubeXX", "12px margin, 8px gutter, 168×168 square tiles, 11-row lists"],
          ["1024×768", "4:3", "TrimUI Brick", "14px margin, 12px gutter, 240×154 grid tiles, 1.6× HiDPI typography"],
          ["1280×720", "16:9", "TrimUI Smart Pro & Mini-HDMI TV output", "14px margin, 12px gutter, 304×150 grid tiles, 620/620 dual-column split"]
        ],
        gallery1Title: "Live RG 40XX H Captures — v1.1.0 Carousel & Compact Bar",
        gallery2Title: "Live RG 40XX H Captures — Pickles Pause, HUD Overlays & Companion Wizard",
        gallery3Title: "All 5 Native Resolution Layouts"
      },
      companion: {
        eyebrow: "Optional NeoRetro-Companion.muxzip",
        title: "Zero-SSH handheld personalization, live collages & clean uninstall",
        subhead: "Built strictly with POSIX sh, muOS's built-in Python 3.11 stdlib, and ImageMagick. Choose Lite (art only, zero daemons), Full, or Custom per module.",
        cards: [
          { tag: "Lite / Full / Custom", title: "Interactive Setup Wizard", body: "Runs directly in muOS Task Toolkit. Pick Lite for static art with zero background processes, Full for everything, or toggle each module individually." },
          { tag: "12 Handhelds", title: "Device Personalizer", body: "Reads /opt/muos/device/config/ and tailors bootlogo, charging screen, transition splashes, Explore icon, and PortMaster card to your exact console." },
          { tag: "33 Consoles", title: "Smart Folder Art & Carousel", body: "Matches 33 hardware-spec cards and Direction A v3 Vitrine Pedestal carousel tiles to any ROM folder naming scheme via core.cfg." },
          { tag: "0% idle CPU", title: "Live Collection Daemon", body: "Sleeps on blocking Linux inotify + select(), pauses automatically during Pickles/RetroArch gameplay, and rebuilds 1-4 tile collages in ~1.2s." },
          { tag: "RGB Suite safe", title: "Day/Night & Night RGB", body: "Switches Dark & Light themes, catalogue boxes/grids, and accent pairs on schedule or manually. Automatically yields to RGB Suite External mode." },
          { tag: "1-click restore", title: "Backup-First Uninstall", body: "Backs up every touched file before modifying it. Uninstall & Restore stops daemons, cleans managed .nogrid markers, and puts back all originals." }
        ]
      },
      install: {
        title: "Install on any muOS Andromeda handheld in 3 steps",
        subhead: "Both .muxthm themes work completely standalone. Add NeoRetro-Companion.muxzip only if you want device personalization, carousel generators, or Day/Night automation.",
        steps: [
          { num: "01", title: "Copy archives to ARCHIVE/", body: "Download NeoRetro-Dark.muxthm and/or NeoRetro-Light.muxthm (plus optionally NeoRetro-Companion.muxzip) into SD1/ARCHIVE/ or SD2/ARCHIVE/." },
          { num: "02", title: "Install via Archive Manager", body: "Open Applications -> Archive Manager on your handheld and install the theme files, then pick NeoRetro in Configuration -> Customisation -> Theme Picker." },
          { num: "03", title: "Optional: Run Setup & Explore Mode", body: "If you installed Companion, open Applications -> Task Toolkit -> NeoRetro - Setup & Personalize (and switch layouts anytime via NeoRetro - Explore View Mode)." }
        ],
        dlTitle: "Release Archives",
        dlCta: "Open GitHub Release v1.1.0",
        safetyNote: "NeoRetro never edits RetroArch configs, core overrides, or Pickles settings. Uninstall & Restore puts back every backed-up file and restores original muOS visual settings."
      },
      faq: {
        title: "Common questions",
        items: [
          { q: "Do I need NeoRetro Companion to use the themes?", a: "No. NeoRetro-Dark.muxthm and NeoRetro-Light.muxthm are standalone muOS themes containing only standard theme files and rgbconf.sh. They include all 5 resolutions, 6 accents, compact bars, opaque HUD overlays, and built-in boxart frames." },
          { q: "Does it work with Pickles in muOS 2606.0 Andromeda?", a: "Yes. Pickles inherits the active theme natively (Pause menus, lists, and footers), and NeoRetro's 10-step opaque HUD overlays render cleanly on top of both Pickles and RetroArch." },
          { q: "Will Companion conflict with RGB Suite, Scrappy, Artie, or Boxart Buddy?", a: "No. Night RGB dimming checks RGB_EXTERNAL and automatically yields to RGB Suite in External mode. Explore's right-hand frame works directly with raw covers from Scrappy, Artie, Boxart Buddy, and Skraper." },
          { q: "What about CPU & battery impact from muxlaunch.mp4?", a: "muxlaunch.mp4 is a 6-second 10fps MPEG-4 ASP loop (~49 KB at 640×480) tuned for ~5% decode CPU on H700 with a static muxlaunch.png fallback. ANIMATED_BACKGROUND is kept off on all other screens." }
        ]
      },
      footer: {
        ecosystemCard: {
          kicker: "Companion project",
          title: "muos-observer for muOS",
          body: "Track every hour you play and every percent your battery loses in S3 sleep. Self-hosted Gaming Wrapped cards, SQLite history, and Prometheus/Grafana/Zabbix telemetry styled to match NeoRetro.",
          cta: "Explore muos-observer"
        },
        repoTitle: "NeoRetro v1.1.0",
        repoBody: "Open source under MIT / GPL-3.0. Built with IBM Plex Sans and JetBrains Mono (SIL OFL 1.1) for muOS 2606.0 Andromeda+.",
        links: {
          github: "GitHub repository",
          release: "Release v1.1.0",
          readme: "Documentation",
          changelog: "Changelog",
          contributing: "Contributing",
          license: "MIT license"
        },
        bottomNote: "NeoRetro for muOS Andromeda 2606.0+. Standalone themes + optional zero-SSH Companion."
      }
    },
    ru: {
      ecosystemStrip: {
        label: "Телеметрия для muOS",
        linkText: "muos-observer для muOS",
        releaseBadge: "v1.1.0",
        licenseBadge: "MIT / GPL-3.0",
        resBadge: "5 разрешений"
      },
      nav: {
        links: { demo: "Live-демо", explore: "Режимы Explore", companion: "Companion", install: "Установка" },
        langOptions: { en: "EN", ru: "RU" },
        themeOptions: { system: "Система", light: "Светлая", dark: "Темная" },
        githubLabel: "GitHub"
      },
      hero: {
        kicker: "muOS 2606.0 Andromeda+, 5 родных разрешений",
        headline: "Парная темная и светлая тема для любого экрана на muOS.",
        subhead: "Два автономных .muxthm на единой параметрической сетке от 640×480 до 1280×720, непрозрачные HUD-оверлеи поверх Pickles и RetroArch, горизонтальная карусель консолей в Explore и опциональный пакет Companion без SSH.",
        facts: ["5 родных разрешений", "6 акцентов + LED стиков", "Непрозрачные HUD поверх игр"],
        ctaPrimary: "Скачать v1.1.0",
        ctaSecondary: "Режимы Explore",
        ctaRepo: "Открыть на GitHub",
        buildLabel: "Собрать все 5 разрешений и проверить локально из исходников",
        copyButton: "Копировать",
        copiedButton: "Скопировано",
        buildNote: "Собирает dist/NeoRetro-Dark.muxthm, dist/NeoRetro-Light.muxthm и dist/NeoRetro-Companion.muxzip со строгой проверкой --strict-rgb."
      },
      demo: {
        eyebrow: "Интерактивное превью",
        title: "Покликай NeoRetro прямо в браузере",
        subhead: "Переключай экраны, листай живую карусель консолей кнопками или стрелками клавиатуры, проверяй 6 акцентов с подсветкой стиков RGB и компактный бар / HUD громкости.",
        screenLabel: "Экран",
        accentLabel: "Акцент и RGB стиков",
        screens: {
          carousel: "Карусель",
          main: "Главное меню",
          list: "Список Explore",
          collection: "Коллекции",
          pickles: "Pickles"
        },
        accents: {
          primary: "Роза / Терракота",
          cool: "Бирюза / Нефрит",
          warm: "Янтарь / Кобальт"
        },
        hint: "Листай карусель кнопками ← / → или стрелками клавиатуры, а Vol+/Vol− показывают непрозрачный индикатор громкости."
      },
      exploreModes: {
        eyebrow: "Новое в v1.1.0",
        title: "Три режима Explore с переключением прямо на консоли",
        subhead: "Запусти NeoRetro - Explore View Mode в Task Toolkit в любой момент: классический список, гибрид (консоли каруселью, игры списком) или полная карусель.",
        tabs: [
          { audience: "Рекомендуется", label: "Гибрид" },
          { audience: "Визуальный обзор", label: "Полная карусель" },
          { audience: "По умолчанию", label: "Классический список" }
        ],
        panels: {
          hybrid: {
            audience: "Рекомендуется",
            tag: "gridmodecontent=1 + .nogrid",
            title: "Карусель консолей + быстрый список игр",
            summary: "Листай консоли горизонтально в 3-слотовой витрине с годом выпуска, а по нажатию A переходи в быстрый двухколоночный список игр через отслеживаемые маркеры .nogrid.",
            bullets: [
              "Парные карточки <name>.png (соседи на 35% компактнее) и <name>_focused.png (витрина с тегом разрядности и года).",
              "Светлый бумажный фон со световым пятном в Light и мягкое студийное свечение в Dark.",
              "Учитываются только маркеры .nogrid, созданные NeoRetro — твои собственные настройки папок не затираются."
            ],
            shotDark: "assets/screens/dark_carousel.png",
            shotLight: "assets/screens/light_carousel.png"
          },
          carousel: {
            audience: "Визуальный обзор",
            tag: "gridmodecontent=1 (все папки)",
            title: "Горизонтальная карусель для консолей и игр",
            summary: "Просматривай и консоли, и обложки игр в витрине с сохранением реальных пропорций коробок NES, GBA и PlayStation.",
            bullets: [
              "Автоматически вырезает чистую обложку даже из уже оформленных карточек NRV_Card или берет сырые обложки Scrappy / Artie / Boxart Buddy.",
              "Светлое пастельное осветление соседей в Light и приглушение 0.56 в Dark без грязных пятен.",
              "Автоматически синхронизирует grid_dark и grid_light при смене темы День/Ночь."
            ],
            shotDark: "assets/screens/dark_hybrid.png",
            shotLight: "assets/screens/light_carousel.png"
          },
          list: {
            audience: "По умолчанию",
            tag: "gridmodecontent=0",
            title: "Двухколоночный список + встроенная рамка бокс-арта",
            summary: "Работает полностью автономно сразу после установки .muxthm без Companion. Обычные обложки из скраперов ложатся в правую рамку на обоях.",
            bullets: [
              "Мгновенная прокрутка больших библиотек ROM — от 8 до 11 строк на экране.",
              "Совместимо с сырыми обложками Scrappy, Artie, Boxart Buddy и Skraper.",
              "Возвращается в 1 клик через Explore View Mode или Uninstall & Restore."
            ],
            shotDark: "assets/screens/dark_list.png",
            shotLight: "assets/screens/light_list.png"
          }
        }
      },
      resolutions: {
        eyebrow: "Параметрическая сетка",
        title: "Единая целочисленная раскладка на все 5 разрешений muOS",
        subhead: "У каждого экрана свои точные поля, размеры ячеек сетки, кегли шрифтов и размеры оверлеев — без растянутых заглушек 4:3.",
        cols: { res: "Разрешение", aspect: "Формат", devices: "Поддерживаемые консоли muOS", geometry: "Геометрия" },
        rows: [
          ["640×480", "4:3", "Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX", "Поля 12px, отступ 8px, плитки 148×95, бар 320×40, 8 строк"],
          ["720×480", "3:2", "Anbernic RG34XX, RG34XX SP (и RG SP)", "Поля 12px, отступ 8px, плитки 168×95, колонки 344/344"],
          ["720×720", "1:1", "Anbernic RG CubeXX", "Поля 12px, отступ 8px, квадратные плитки 168×168, 11 строк"],
          ["1024×768", "4:3", "TrimUI Brick", "Поля 14px, отступ 12px, плитки 240×154, HiDPI-шрифты 1.6×"],
          ["1280×720", "16:9", "TrimUI Smart Pro и Mini-HDMI на ТВ", "Поля 14px, отступ 12px, плитки 304×150, колонки 620/620"]
        ],
        gallery1Title: "Живые скрины с RG 40XX H — карусель v1.1.0 и компактный бар",
        gallery2Title: "Живые скрины с RG 40XX H — меню паузы Pickles, HUD и визард Companion",
        gallery3Title: "Все 5 родных раскладок по разрешениям"
      },
      companion: {
        eyebrow: "Опциональный NeoRetro-Companion.muxzip",
        title: "Настройка консоли без SSH, живые коллажи и чистый откат",
        subhead: "Написан на POSIX sh, встроенном Python 3.11 (только stdlib) и ImageMagick. Выбирай профиль Lite (только графика, без демонов), Full или Custom.",
        cards: [
          { tag: "Lite / Full / Custom", title: "Интерактивный визард Setup", body: "Работает прямо в muOS Task Toolkit. Профиль Lite ставит только графику без фоновых процессов, Full включает все, Custom дает выбор по модулям." },
          { tag: "12 консолей", title: "Device Personalizer", body: "Читает /opt/muos/device/config/ и подбирает bootlogo, заставки зарядки/выключения, иконку Explore и карточку PortMaster под твою модель." },
          { tag: "33 системы", title: "Smart Folder Art и карусель", body: "Привязывает 33 карточки консолей и плитки карусели Direction A v3 к любым названиям ROM-папок через core.cfg." },
          { tag: "0% CPU в простое", title: "Демон живых коллекций", body: "Спит на системном inotify + select(), ставится на паузу во время игр в Pickles/RetroArch и собирает коллажи 1-4 игр за ~1.2с." },
          { tag: "Дружит с RGB Suite", title: "День/Ночь и ночной RGB", body: "Переключает Dark и Light вместе с каталогами box/grid и акцентами по расписанию или вручную. Уступает управление RGB Suite в режиме External." },
          { tag: "Откат в 1 клик", title: "Безопасное удаление", body: "Сохраняет резервные копии до правок. Uninstall & Restore останавливает демоны, чистит .nogrid и возвращает исходные файлы и настройки." }
        ]
      },
      install: {
        title: "Установка на любую консоль с muOS Andromeda за 3 шага",
        subhead: "Оба файла .muxthm работают полностью автономно. NeoRetro-Companion.muxzip нужен только для персонализации, генератора карусели или переключения День/Ночь.",
        steps: [
          { num: "01", title: "Скопируй архивы в ARCHIVE/", body: "Скачай NeoRetro-Dark.muxthm и/или NeoRetro-Light.muxthm (и опционально NeoRetro-Companion.muxzip) в SD1/ARCHIVE/ или SD2/ARCHIVE/." },
          { num: "02", title: "Установи через Archive Manager", body: "Открой Applications -> Archive Manager на консоли, установи архивы и выбери тему в Configuration -> Customisation -> Theme Picker." },
          { num: "03", title: "Опционально: Setup и Explore Mode", body: "Если ставил Companion, запусти Applications -> Task Toolkit -> NeoRetro - Setup & Personalize (а режим Explore меняй в NeoRetro - Explore View Mode)." }
        ],
        dlTitle: "Файлы релиза",
        dlCta: "Открыть GitHub Release v1.1.0",
        safetyNote: "NeoRetro никогда не трогает конфиги RetroArch, переопределения ядер и настройки Pickles. Uninstall & Restore возвращает все файлы и параметры из бэкапа."
      },
      faq: {
        title: "Частые вопросы",
        items: [
          { q: "Нужен ли NeoRetro Companion для работы самих тем?", a: "Нет. NeoRetro-Dark.muxthm и NeoRetro-Light.muxthm полностью автономны: содержат только стандартные файлы темы и rgbconf.sh, все 5 разрешений, 6 акцентов, компактный бар, непрозрачные HUD-оверлеи и встроенную рамку под бокс-арт." },
          { q: "Тема поддерживает Pickles в muOS 2606.0 Andromeda?", a: "Да. Pickles нативно наследует цвета, шрифты и списки активной темы, а 10-шаговые непрозрачные HUD-оверлеи NeoRetro рисуются поверх и Pickles, и RetroArch." },
          { q: "Companion не конфликтует с RGB Suite, Scrappy, Artie и Boxart Buddy?", a: "Нет. Ночной RGB-диммер проверяет RGB_EXTERNAL и автоматически уступает управление RGB Suite в режиме External. Рамка в Explore напрямую совместима с сырыми обложками Scrappy, Artie, Boxart Buddy и Skraper." },
          { q: "Нагружает ли muxlaunch.mp4 процессор и батарею?", a: "muxlaunch.mp4 — это 6-секундный цикл 10fps MPEG-4 ASP (~49 КБ в 640×480), дающий ~5% загрузки декодера на H700 со статическим fallback muxlaunch.png. На всех остальных экранах ANIMATED_BACKGROUND выключен." }
        ]
      },
      footer: {
        ecosystemCard: {
          kicker: "Соседний проект",
          title: "muos-observer для muOS",
          body: "Учет времени в играх, карточки Gaming Wrapped и телеметрия разряда батареи в S3-сне для портативок на muOS Andromeda. Self-hosted SQLite, Prometheus/Grafana/Zabbix в едином стиле NeoRetro.",
          cta: "Открыть muos-observer"
        },
        repoTitle: "NeoRetro v1.1.0",
        repoBody: "Открытый исходный код под MIT / GPL-3.0. Шрифты IBM Plex Sans и JetBrains Mono (SIL OFL 1.1) для muOS 2606.0 Andromeda+.",
        links: {
          github: "Репозиторий на GitHub",
          release: "Релиз v1.1.0",
          readme: "Документация (RU)",
          changelog: "История изменений",
          contributing: "Участие в разработке",
          license: "Лицензия MIT"
        },
        bottomNote: "NeoRetro для muOS Andromeda 2606.0+. Автономные темы + опциональный Companion без SSH."
      }
    }
  };

  let currentLang = "en";
  let currentThemePref = document.documentElement.getAttribute("data-theme-pref") || "system";
  let currentScreen = "carousel";
  let currentAccent = "primary";
  let currentExploreTab = "hybrid";
  let consoleIdx = 1; // Start on Super Famicom
  let volStep = 5;
  let volTimer = null;

  function resolveTheme(pref) {
    if (pref === "dark" || pref === "light") return pref;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function getResolvedTheme() {
    return document.documentElement.getAttribute("data-theme") || "light";
  }

  function getNested(obj, path) {
    return path.split(".").reduce((acc, k) => (acc && acc[k] !== undefined ? acc[k] : undefined), obj);
  }

  function applyTheme(pref, persist) {
    currentThemePref = pref;
    const resolved = resolveTheme(pref);
    document.documentElement.setAttribute("data-theme", resolved);
    document.documentElement.setAttribute("data-theme-pref", pref);
    const meta = document.getElementById("meta-theme-color");
    if (meta) meta.setAttribute("content", resolved === "dark" ? "#141122" : "#f4ede0");
    document.querySelectorAll("[data-theme-btn]").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.getAttribute("data-theme-btn") === pref));
    });
    if (persist) {
      try { localStorage.setItem("muos-neoretro-theme", pref); } catch (e) {}
    }
    renderHandheldScreen();
    renderExploreTab();
  }

  function applyLang(lang, persist) {
    currentLang = lang === "ru" ? "ru" : "en";
    document.documentElement.setAttribute("lang", currentLang);
    const dict = I18N[currentLang];
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const val = getNested(dict, el.getAttribute("data-i18n"));
      if (typeof val === "string") el.textContent = val;
    });
    document.querySelectorAll("[data-lang-btn]").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.getAttribute("data-lang-btn") === currentLang));
    });
    // Sync centralized & localized links
    const mergedLinks = Object.assign({}, ECOSYSTEM_LINKS, LOCALIZED_DOC_LINKS[currentLang]);
    document.querySelectorAll("[data-eco-link]").forEach((a) => {
      const k = a.getAttribute("data-eco-link");
      if (mergedLinks[k]) a.setAttribute("href", mergedLinks[k]);
    });
    if (persist) {
      try { localStorage.setItem("muos-neoretro-lang", currentLang); } catch (e) {}
    }
    renderExploreTab();
    renderResTable();
    renderCompanionCards();
    renderInstallSteps();
    renderFaq();
    renderHandheldScreen();
  }

  function renderHandheldScreen() {
    const host = document.getElementById("hh-screen");
    const shell = document.getElementById("handheld-shell");
    if (!host || !shell) return;
    shell.setAttribute("data-accent", currentAccent);
    const mode = getResolvedTheme();

    if (currentScreen === "carousel") {
      const n = CONSOLES.length;
      const prev = CONSOLES[(consoleIdx - 1 + n) % n];
      const cur = CONSOLES[consoleIdx];
      const next = CONSOLES[(consoleIdx + 1) % n];
      host.innerHTML =
        '<div class="sim-carousel">' +
          '<div class="sim-hdr"><span>09:20 PM</span><span>Explore</span><span>82%</span></div>' +
          '<div class="sim-stage">' +
            '<button type="button" class="sim-neighbor" data-step="-1" aria-label="' + prev.name + '"><img src="' + prev.img + '" alt="' + prev.name + '"></button>' +
            '<div class="sim-pedestal"><span class="sim-ped-tag">' + cur.tag + '</span><img src="' + cur.img + '" alt="' + cur.name + '"></div>' +
            '<button type="button" class="sim-neighbor" data-step="1" aria-label="' + next.name + '"><img src="' + next.img + '" alt="' + next.name + '"></button>' +
          '</div>' +
          '<div class="sim-label">' + cur.name + '</div>' +
          '<div class="sim-ftr"><span>(A) Open</span><span>(B) Back</span><span>(X) Options</span></div>' +
        '</div>';
      host.querySelectorAll("[data-step]").forEach((b) => {
        b.addEventListener("click", () => stepConsole(Number(b.getAttribute("data-step"))));
      });
      return;
    }

    const map = {
      main: mode === "dark" ? "assets/screens/dark_main.png" : "assets/screens/light_main.png",
      list: mode === "dark" ? "assets/screens/dark_list.png" : "assets/screens/light_list.png",
      collection: mode === "dark" ? "assets/screens/dark_collection.png" : "assets/screens/light_collection.png",
      pickles: mode === "dark" ? "assets/screens/dark_pickles.png" : "assets/screens/light_pickles.png"
    };
    const src = map[currentScreen] || map.main;
    host.innerHTML = '<img class="hh-real-shot" src="' + src + '" alt="NeoRetro ' + currentScreen + ' live capture">';
  }

  function stepConsole(delta) {
    if (currentScreen !== "carousel") {
      currentScreen = "carousel";
      document.querySelectorAll("[data-demo-screen]").forEach((b) => {
        b.setAttribute("aria-pressed", String(b.getAttribute("data-demo-screen") === "carousel"));
      });
    }
    consoleIdx = (consoleIdx + delta + CONSOLES.length) % CONSOLES.length;
    renderHandheldScreen();
  }

  function triggerVolume(delta) {
    volStep = Math.max(0, Math.min(9, volStep + delta));
    const ov = document.getElementById("hh-vol-overlay");
    if (!ov) return;
    let ticks = "";
    for (let i = 1; i <= 9; i++) {
      ticks += '<span class="hh-vol-tick' + (i <= volStep ? " lit" : "") + '"></span>';
    }
    ov.innerHTML =
      '<span style="font-family:var(--font-mono);font-size:11px;font-weight:700;">' + (volStep === 0 ? "MUTE" : "VOL") + '</span>' +
      '<div class="hh-vol-ticks">' + ticks + '</div>';
    ov.hidden = false;
    if (volTimer) clearTimeout(volTimer);
    volTimer = setTimeout(() => { ov.hidden = true; }, 1900);
  }

  function renderExploreTab() {
    const dict = I18N[currentLang].exploreModes;
    const p = dict.panels[currentExploreTab];
    const mode = getResolvedTheme();
    document.getElementById("exp-audience").textContent = p.audience;
    document.getElementById("exp-tag").textContent = p.tag;
    document.getElementById("exp-title").textContent = p.title;
    document.getElementById("exp-summary").textContent = p.summary;
    const ul = document.getElementById("exp-bullets");
    ul.innerHTML = p.bullets.map((b) => "<li>" + b + "</li>").join("");
    const img = document.getElementById("exp-shot-img");
    if (img) img.src = mode === "dark" ? p.shotDark : p.shotLight;
    document.querySelectorAll("[data-explore-tab]").forEach((t) => {
      const sel = t.getAttribute("data-explore-tab") === currentExploreTab;
      t.setAttribute("aria-selected", String(sel));
      t.setAttribute("tabindex", sel ? "0" : "-1");
    });
  }

  function renderResTable() {
    const tbody = document.getElementById("res-tbody");
    if (!tbody) return;
    const rows = I18N[currentLang].resolutions.rows;
    tbody.innerHTML = rows.map((r) =>
      "<tr><td><strong>" + r[0] + "</strong></td><td><code>" + r[1] + "</code></td><td>" + r[2] + "</td><td>" + r[3] + "</td></tr>"
    ).join("");
  }

  function renderCompanionCards() {
    const grid = document.getElementById("companion-grid");
    if (!grid) return;
    const cards = I18N[currentLang].companion.cards;
    grid.innerHTML = cards.map((c) =>
      '<article class="panel-card eng-card"><span class="mono-pill">' + c.tag + '</span><h3>' + c.title + '</h3><p>' + c.body + '</p></article>'
    ).join("");
  }

  function renderInstallSteps() {
    const ol = document.getElementById("install-steps");
    if (!ol) return;
    const steps = I18N[currentLang].install.steps;
    ol.innerHTML = steps.map((s) =>
      '<li class="step-item"><span class="step-num">' + s.num + '</span><div><h4>' + s.title + '</h4><p>' + s.body + '</p></div></li>'
    ).join("");
  }

  function renderFaq() {
    const list = document.getElementById("faq-list");
    if (!list) return;
    const items = I18N[currentLang].faq.items;
    list.innerHTML = items.map((it) =>
      '<details class="faq-item"><summary class="faq-q">' + it.q + '</summary><p class="faq-a">' + it.a + '</p></details>'
    ).join("");
  }

  function bindEvents() {
    document.querySelectorAll("[data-lang-btn]").forEach((btn) => {
      btn.addEventListener("click", () => applyLang(btn.getAttribute("data-lang-btn"), true));
    });
    document.querySelectorAll("[data-theme-btn]").forEach((btn) => {
      btn.addEventListener("click", () => applyTheme(btn.getAttribute("data-theme-btn"), true));
    });
    document.querySelectorAll("[data-demo-screen]").forEach((btn) => {
      btn.addEventListener("click", () => {
        currentScreen = btn.getAttribute("data-demo-screen");
        document.querySelectorAll("[data-demo-screen]").forEach((b) => {
          b.setAttribute("aria-pressed", String(b === btn));
        });
        renderHandheldScreen();
      });
    });
    document.querySelectorAll("[data-demo-accent]").forEach((btn) => {
      btn.addEventListener("click", () => {
        currentAccent = btn.getAttribute("data-demo-accent");
        document.querySelectorAll("[data-demo-accent]").forEach((b) => {
          b.setAttribute("aria-pressed", String(b === btn));
        });
        renderHandheldScreen();
      });
    });
    document.querySelectorAll("[data-explore-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        currentExploreTab = btn.getAttribute("data-explore-tab");
        renderExploreTab();
      });
    });

    const prevBtn = document.getElementById("btn-prev-console");
    const nextBtn = document.getElementById("btn-next-console");
    const vuBtn = document.getElementById("btn-vol-up");
    const vdBtn = document.getElementById("btn-vol-down");
    if (prevBtn) prevBtn.addEventListener("click", () => stepConsole(-1));
    if (nextBtn) nextBtn.addEventListener("click", () => stepConsole(1));
    if (vuBtn) vuBtn.addEventListener("click", () => triggerVolume(1));
    if (vdBtn) vdBtn.addEventListener("click", () => triggerVolume(-1));

    const screen = document.getElementById("hh-screen");
    if (screen) {
      screen.addEventListener("keydown", (e) => {
        if (e.key === "ArrowLeft") { e.preventDefault(); stepConsole(-1); }
        else if (e.key === "ArrowRight") { e.preventDefault(); stepConsole(1); }
        else if (e.key === "ArrowUp") { e.preventDefault(); triggerVolume(1); }
        else if (e.key === "ArrowDown") { e.preventDefault(); triggerVolume(-1); }
      });
    }

    document.querySelectorAll(".btn-copy").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.getAttribute("data-copy-key");
        const codeEl = document.getElementById("code-" + key);
        if (!codeEl || !navigator.clipboard) return;
        navigator.clipboard.writeText(codeEl.textContent.trim()).then(() => {
          const lbl = btn.querySelector(".copy-label");
          if (lbl) {
            lbl.textContent = I18N[currentLang].hero.copiedButton;
            setTimeout(() => { lbl.textContent = I18N[currentLang].hero.copyButton; }, 1600);
          }
        });
      });
    });

    if (window.matchMedia) {
      window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
        if (currentThemePref === "system") applyTheme("system", false);
      });
    }
  }

  function init() {
    const params = new URLSearchParams(window.location.search);
    const urlLang = params.get("lang");
    let storedLang = null;
    try { storedLang = localStorage.getItem("muos-neoretro-lang"); } catch (e) {}
    const browserRu = (navigator.language || "").toLowerCase().startsWith("ru");
    const initialLang = (urlLang === "ru" || urlLang === "en") ? urlLang : (storedLang === "ru" || storedLang === "en" ? storedLang : (browserRu ? "ru" : "en"));

    bindEvents();
    applyTheme(currentThemePref, false);
    applyLang(initialLang, false);
  }

  document.addEventListener("DOMContentLoaded", init);
})();
