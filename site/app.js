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

  const CODE_SNIPPETS = {
    buildCmd: "git clone https://github.com/websanya/muos-neoretro.git\ncd muos-neoretro\npython3 tools/build-release.py"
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
      meta: {
        title: "NeoRetro for muOS | Dark & Light theme pair for 5 native resolutions",
        description: "Paired Dark & Light muOS 2606.0 Andromeda+ themes across all 5 native resolutions, with a 3-slot Horizontal Explore Carousel, opaque Pickles and RetroArch HUD overlays, and an optional Python Companion Pack."
      },
      ecosystemStrip: {
        label: "Companion telemetry",
        linkText: "muos-observer for muOS",
        releaseBadge: "v1.1.0",
        licenseBadge: "MIT / GPL-3.0",
        resBadge: "5 native resolutions"
      },
      nav: {
        links: { demo: "Live Demo", explore: "Explore", efficiency: "Efficiency", install: "Install" },
        langOptions: { en: "EN", ru: "RU" },
        themeOptions: { system: "System", light: "Light", dark: "Dark" },
        githubLabel: "GitHub"
      },
      hero: {
        kicker: "muOS 2606.0 Andromeda+, 5 native resolutions",
        headline: "Dark & Light themes tailored to all 5 native muOS screens.",
        subhead: "Two standalone .muxthm themes for muOS 2606.0 Andromeda+. Exact pixel layouts from 640×480 to 1280×720, opaque in-game HUDs over Pickles and RetroArch, a Horizontal Explore Carousel, and an optional Python Companion Pack.",
        facts: ["6 accents + stick RGB", "-85% video decode CPU", "Zero-SSH Companion"],
        ctaPrimary: "Download v1.1.0",
        ctaSecondary: "Motion & Benchmarks",
        ctaRepo: "View on GitHub",
        buildLabel: "Build all 5 resolutions and validate locally from source",
        copyButton: "Copy",
        copiedButton: "Copied",
        buildNote: "Outputs dist/NeoRetro-Dark.muxthm, dist/NeoRetro-Light.muxthm, and dist/NeoRetro-Companion.muxzip verified with --strict-rgb."
      },
      demo: {
        eyebrow: "Interactive preview",
        title: "Test NeoRetro screens directly in your browser",
        subhead: "Browse 8 real views, flip the Horizontal Carousel, switch all 6 accents with RGB stick rings, play the 21s screensaver loop, and test the compact menu bar and opaque 0..9 in-game HUDs.",
        screenLabel: "Screen",
        accentLabel: "Accent & Stick RGB",
        screens: {
          carousel: "Carousel",
          main: "Main Menu",
          list: "Explore List",
          collection: "Collections",
          pickles: "Pickles",
          wizard: "Setup",
          hud: "In-Game HUD",
          screensaver: "Screensaver"
        },
        accents: {
          primary: "Rose / Terracotta",
          cool: "Cyan / Jade",
          warm: "Amber / Cobalt"
        },
        hudKinds: {
          volume: "Volume",
          bright: "Brightness",
          battery: "Battery"
        },
        hudStepFmt: "step {step}/9 • alpha=255",
        hint: "Use the D-Pad, A/B/X/Y, Menu (M), and top Vol−/Vol+ rocker just like on the RG 40XX H. In Carousel, alternate accents update the stick LEDs, footer (A), and compact bar while baked pedestals keep primary Rose/Terracotta.",
        hintMain: "All 6 built-in accents update the focused tile, footer (A), compact volume bar, and RGB stick LEDs live. Press A to enter Carousel or Vol−/Vol+ on the top edge.",
        hintHud: "In-game HUD colors are semantic (Volume = Rose/Terracotta, Brightness = Amber, Battery = Teal/Amber/Rose) while Accent & Stick RGB controls the stick LEDs. Press Vol−/Vol+ to step 0..9 or M for Pickles Pause.",
        hintStatic: "Accent updates the RGB stick rings and compact menu bar on this hardware capture. Switch to Main Menu to preview all 6 focused accent palettes live."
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
              "Generates paired <name>.png (compact side cards) and <name>_focused.png (framed pedestal + BIT • YEAR badge).",
              "Sunlit archival paper backdrop on Light, radial studio glow on Dark.",
              "Tracks only NeoRetro-created .nogrid markers so user-defined folders stay untouched."
            ],
            shotsDark: [
              { src: "assets/screens/dark_carousel.png", cap: "1. Root: Console Carousel" },
              { src: "assets/screens/dark_hybrid.png", cap: "2. Inside System: Fast List" }
            ],
            shotsLight: [
              { src: "assets/screens/light_carousel.png", cap: "1. Root: Console Carousel" },
              { src: "assets/screens/light_list.png", cap: "2. Inside System: Fast List" }
            ]
          },
          carousel: {
            audience: "Visual browsing",
            tag: "gridmodecontent=1 (All folders)",
            title: "Full Horizontal Carousel for Consoles & Games",
            summary: "Flip horizontally through both systems and scraped game boxes with true NES, DOS, GBA, and PS1 aspect ratios inside the centered Vitrine Pedestal.",
            bullets: [
              "Auto-crops pre-framed NeoRetro cards or uses raw Scrappy / Artie / Boxart Buddy covers directly.",
              "Softens side neighbors against Light paper and Dark studio backdrops so the centered card stays dominant.",
              "Automatically syncs grid_dark and grid_light whenever Dark/Light switches."
            ],
            shotsDark: [
              { src: "assets/screens/dark_games_carousel.png", cap: "Full Carousel: Games (Dark)" }
            ],
            shotsLight: [
              { src: "assets/screens/light_games_carousel.png", cap: "Full Carousel: Games (Light)" }
            ]
          },
          list: {
            audience: "Standalone default",
            tag: "gridmodecontent=0",
            title: "Classic Dual-Column List + Built-In Boxart Frame",
            summary: "Works completely standalone out of the box with zero Companion scripts. Standard scraped box art fits directly inside the right-hand wallpaper frame.",
            bullets: [
              "Instant scrolling across hundreds of ROMs per console with 8 to 11 visible rows.",
              "Compatible with raw Scrappy, Artie, Boxart Buddy, and Skraper covers as well as NeoRetro framed cards.",
              "Switches back in 1 click from Explore View Mode or Uninstall & Restore."
            ],
            shotsDark: [
              { src: "assets/screens/dark_list.png", cap: "Classic Dual-Column List (Dark)" }
            ],
            shotsLight: [
              { src: "assets/screens/light_list.png", cap: "Classic Dual-Column List (Light)" }
            ]
          }
        }
      },
      efficiency: {
        eyebrow: "Measured on RG 40XX H via muos-observer",
        title: "Motion tuned for H700 software decode, not desktop GPUs",
        subhead: "We profiled live idle CPU and SoC thermals on an Anbernic RG 40XX H with muos-observer, then switched NeoRetro loops from H.264 High @ 24fps to native-resolution MPEG-4 ASP.",
        widgetEyebrow: "Hardware telemetry & live clips",
        metrics: [
          { label: "video_decode CPU" },
          { label: "muxfrontend CPU", delta: "from 59.6%" },
          { label: "Idle SoC Temp" },
          { label: "muxlaunch.mp4" }
        ],
        points: [
          {
            title: "-85% video decode CPU and -5°C idle SoC",
            body: "Native-resolution MPEG-4 ASP (-bf 0, aligned GOP, BT.601 limited range) avoids LVGL upscaling and cuts video_decode from 33.8% down to 5.0%, dropping total muxfrontend CPU from 59.6% to 21.6%."
          },
          {
            title: "21s out-in screensaver with Bayer dithering",
            body: "Each of the 7 consoles enters, holds, and exits before the next appears, eliminating silhouette ghosting. Stationary 4×4 Bayer dithering removes dark-mode MPEG-4 contour banding."
          },
          {
            title: "ANIMATED_BACKGROUND = 0 everywhere else",
            body: "Only muxlaunch.mp4 (~49 KB at 640×480) animates, with a static muxlaunch.png fallback. Explore, Collections, Config, and Pickles run zero background video decoders."
          }
        ],
        clips: {
          screensaver: "21s Screensaver",
          ambient: "6s Ambient Menu",
          walkthrough: "60s Live RG 40XX H"
        },
        clipCaptions: {
          screensaver: "21-second 7-console gallery reel with out-in transitions and 4×4 Bayer dithering (web H.264 preview; theme ships native MPEG-4 ASP for H700).",
          ambient: "6-second 10fps architectural background loop for Main Menu (~49 KB MPEG-4 ASP on device, static muxlaunch.png fallback).",
          walkthrough: "Unedited 60-second recording captured on an Anbernic RG 40XX H running muOS 2606.0 Andromeda (Dark & Light navigation, Pickles, and overlays)."
        }
      },
      resolutions: {
        eyebrow: "Per-resolution pixel layouts",
        title: "One layout spec across all 5 native muOS resolutions",
        subhead: "Each resolution gets dedicated pixel margins, grid cells, compact bars, font sizes, and HUD overlays with zero 4:3 stretching.",
        cols: { res: "Resolution", aspect: "Aspect", devices: "Supported muOS Handhelds", geometry: "Layout Geometry" },
        rows: [
          ["640×480", "4:3", "Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX", "12px margin, 8px gutter, 148×95 tiles, 320×40 bar, 8-row lists"],
          ["720×480", "3:2", "Anbernic RG34XX, RG34XX SP (and RG SP)", "12px margin, 8px gutter, 168×95 tiles, 320×40 bar, 344/344 split"],
          ["720×720", "1:1", "Anbernic RG CubeXX", "12px margin, 8px gutter, 168×168 tiles, 360×44 bar, 11-row lists"],
          ["1024×768", "4:3", "TrimUI Brick", "14px margin, 12px gutter, 240×154 tiles, 512×64 bar, 1.6× HiDPI fonts"],
          ["1280×720", "16:9", "TrimUI Smart Pro & Mini-HDMI TV output", "14px margin, 12px gutter, 304×150 tiles, 480×60 bar, 620/620 split"]
        ],
        galleryTitle: "All 5 Native Resolution Layouts"
      },
      captures: {
        eyebrow: "Verified on Anbernic RG 40XX H",
        title: "Real hardware captures across Dark and Light",
        subhead: "Toggle Light or Dark in the header to inspect the matching 640×480 screenshots captured on muOS 2606.0 Andromeda.",
        items: [
          {
            badge: "v1.1.0",
            title: "Horizontal Console Carousel",
            desc: "3-slot Vitrine Pedestal stage with BIT • YEAR header tag and centered title.",
            dark: "assets/screens/dark_carousel.png",
            light: "assets/screens/light_carousel.png"
          },
          {
            badge: "320×40 bar",
            title: "Compact Frontend Bar",
            desc: "Centered BAR_WIDTH widget in menus instead of a stretched full-width overlay.",
            dark: "assets/screens/dark_bar.png",
            light: "assets/screens/light_bar.png"
          },
          {
            badge: "Andromeda",
            title: "Native Pickles Pause Menu",
            desc: "Pickles inherits NeoRetro surfaces, borders, typography, and footer hints natively.",
            dark: "assets/screens/dark_pickles.png",
            light: "assets/screens/light_pickles.png"
          },
          {
            badge: "alpha = 255",
            title: "Opaque In-Game HUD Overlay",
            desc: "Solid obsidian (Dark) and warm stone + 1px hairline (Light) prevent gameplay bleed-through.",
            dark: "assets/screens/dark_hud_gameplay.png",
            light: "assets/screens/light_hud_gameplay.png"
          },
          {
            badge: "0% idle CPU",
            title: "Live Collection Collage",
            desc: "inotify daemon rebuilds 1-4 tile collages in ~1-1.5s whenever collections change.",
            dark: "assets/screens/dark_collection.png",
            light: "assets/screens/light_collection.png"
          },
          {
            badge: "Task Toolkit",
            title: "Lite / Full / Custom Setup",
            desc: "Choose art-only Lite with zero daemons, Full, or per-module Custom setup on-device.",
            dark: "assets/screens/dark_wizard.png",
            light: "assets/screens/wizard.png"
          }
        ]
      },
      companion: {
        eyebrow: "Optional NeoRetro-Companion.muxzip",
        title: "Zero-SSH handheld personalization, live collages, and reversible uninstall",
        subhead: "Built strictly with POSIX sh, muOS's built-in Python 3.11 stdlib, and ImageMagick. Choose Lite (art only, zero daemons), Full, or Custom per module.",
        cards: [
          { tag: "Lite / Full / Custom", title: "Interactive Setup Wizard", body: "Runs directly in muOS Task Toolkit. Pick Lite for static art with zero background processes, Full for everything, or toggle each module individually." },
          { tag: "12 Handhelds", title: "Device Personalizer", body: "Reads /opt/muos/device/config/ and tailors bootlogo, charging screen, transition splashes, Explore icon, and PortMaster card to your exact console." },
          { tag: "33 Consoles", title: "Smart Folder Art & Carousel", body: "Matches 33 hardware-spec cards and Vitrine Pedestal carousel tiles to any ROM folder naming scheme via core.cfg." },
          { tag: "0% idle CPU", title: "Live Collection Daemon", body: "Sleeps on blocking Linux inotify + select(), pauses automatically during Pickles/RetroArch gameplay, and rebuilds 1-4 tile collages in ~1-1.5s." },
          { tag: "RGB Suite safe", title: "Day/Night & Night RGB", body: "Switches Dark & Light themes, catalogue boxes/grids, and accent pairs on schedule or manually. Automatically yields to RGB Suite External mode." },
          { tag: "1-click restore", title: "Backup-First Uninstall", body: "Backs up every touched file before modifying it. Uninstall & Restore stops daemons, removes managed .nogrid markers, and restores all originals." }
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
        dlDarkNote: "(5 res, Dark + Cyan + Amber)",
        dlLightNote: "(5 res, Light + Jade + Cobalt)",
        dlCompNote: "(optional Task Toolkit pack)",
        dlCta: "Open GitHub Release v1.1.0",
        safetyNote: "NeoRetro never edits RetroArch configs, core overrides, or Pickles settings. Uninstall & Restore puts back every backed-up file and restores original muOS visual settings."
      },
      faq: {
        title: "Common questions",
        items: [
          { q: "Do I need NeoRetro Companion to use the themes?", a: "No. NeoRetro-Dark.muxthm and NeoRetro-Light.muxthm are standalone muOS themes containing only standard theme files and rgbconf.sh. They include all 5 resolutions, 6 accents, compact bars, opaque HUD overlays, and built-in boxart frames." },
          { q: "Does it work with Pickles in muOS 2606.0 Andromeda?", a: "Yes. Pickles inherits the active theme natively (Pause menus, lists, and footers), and NeoRetro's 10-step opaque HUD overlays render over both Pickles and RetroArch without gameplay bleed-through." },
          { q: "Will Companion conflict with RGB Suite, Scrappy, Artie, or Boxart Buddy?", a: "No. Night RGB dimming checks RGB_EXTERNAL and automatically yields to RGB Suite in External mode. Explore's right-hand frame works directly with raw covers from Scrappy, Artie, Boxart Buddy, and Skraper." },
          { q: "What about CPU & battery impact from muxlaunch.mp4?", a: "muxlaunch.mp4 is a 6-second 10fps MPEG-4 ASP loop (~49 KB at 640×480) measured at 5.0% video_decode CPU on H700 (down 85% from H.264 High, lowering idle SoC temperature by ~5°C), with a static muxlaunch.png fallback. ANIMATED_BACKGROUND is kept off on all other screens." }
        ]
      },
      footer: {
        ecosystemCard: {
          kicker: "Companion project",
          title: "muos-observer for muOS",
          body: "Track every hour you play and every percent your battery loses in S3 sleep. Self-hosted Gaming Wrapped cards, SQLite history, and Prometheus/Grafana/Zabbix telemetry styled to match NeoRetro — the same tool we used to verify NeoRetro's -85% decode CPU drop.",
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
      meta: {
        title: "NeoRetro для muOS | Парная темная и светлая тема под 5 разрешений",
        description: "Парная темная и светлая тема для muOS 2606.0 Andromeda+ под все 5 родных разрешений: горизонтальная карусель в Explore, непрозрачные HUD поверх Pickles и RetroArch, опциональный пакет Companion."
      },
      ecosystemStrip: {
        label: "Телеметрия для muOS",
        linkText: "muos-observer для muOS",
        releaseBadge: "v1.1.0",
        licenseBadge: "MIT / GPL-3.0",
        resBadge: "5 разрешений"
      },
      nav: {
        links: { demo: "Демо", explore: "Режимы", efficiency: "Эффективность", install: "Установка" },
        langOptions: { en: "EN", ru: "RU" },
        themeOptions: { system: "Система", light: "Светлая", dark: "Темная" },
        githubLabel: "GitHub"
      },
      hero: {
        kicker: "muOS 2606.0 Andromeda+, 5 родных разрешений",
        headline: "Темная и светлая темы для всех 5 экранов muOS.",
        subhead: "Два автономных файла .muxthm для muOS 2606.0 Andromeda+. Точные пиксельные раскладки от 640×480 до 1280×720, непрозрачные HUD поверх Pickles и RetroArch, горизонтальная карусель Explore и опциональный пакет Companion на Python.",
        facts: ["6 акцентов + RGB стиков", "-85% CPU декодера видео", "Companion без SSH"],
        ctaPrimary: "Скачать v1.1.0",
        ctaSecondary: "Видео и замеры",
        ctaRepo: "Открыть на GitHub",
        buildLabel: "Собрать все 5 разрешений и проверить локально из исходников",
        copyButton: "Копировать",
        copiedButton: "Скопировано",
        buildNote: "Собирает dist/NeoRetro-Dark.muxthm, dist/NeoRetro-Light.muxthm и dist/NeoRetro-Companion.muxzip со строгой проверкой --strict-rgb."
      },
      demo: {
        eyebrow: "Интерактивное превью",
        title: "Проверьте экраны NeoRetro прямо в браузере",
        subhead: "Переключайте 8 экранов, листайте карусель консолей, проверяйте 6 акцентов с подсветкой стиков RGB, смотрите 21-секундную заставку, компактный бар в меню и реальные непрозрачные HUD 0..9 в игре.",
        screenLabel: "Экран",
        accentLabel: "Акцент и RGB стиков",
        screens: {
          carousel: "Карусель",
          main: "Меню",
          list: "Список",
          collection: "Коллекции",
          pickles: "Pickles",
          wizard: "Настройка",
          hud: "HUD в игре",
          screensaver: "Заставка"
        },
        accents: {
          primary: "Роза / Терракота",
          cool: "Циан / Нефрит",
          warm: "Янтарь / Кобальт"
        },
        hudKinds: {
          volume: "Громкость",
          bright: "Яркость",
          battery: "Батарея"
        },
        hudStepFmt: "шаг {step}/9 • alpha=255",
        hint: "Работают крестовина, A/B/X/Y, кнопка M и верхняя качелька Vol−/Vol+ как на RG 40XX H. В карусели акцент меняет RGB стиков, кнопку (A) и бар, а рамка витрины остается фирменной Розой/Терракотой.",
        hintMain: "Все 6 встроенных акцентов вживую меняют активную плитку, кнопку (A), компактный бар громкости и RGB-кольца стиков. Нажмите A для входа в карусель или Vol−/Vol+ сверху.",
        hintHud: "Цвета HUD в игре семантические (Громкость = Роза/Терракота, Яркость = Янтарь, Батарея = Бирюза/Янтарь/Роза), а переключатель акцента управляет RGB стиков. Vol−/Vol+ меняет шаги 0..9, M открывает паузу Pickles.",
        hintStatic: "На этом кадре с консоли акцент меняет RGB-кольца стиков и компактный бар. Откройте «Меню», чтобы посмотреть все 6 палитр фокуса вживую."
      },
      exploreModes: {
        eyebrow: "Новое в v1.1.0",
        title: "Три режима Explore с переключением прямо на консоли",
        subhead: "Запустите NeoRetro - Explore View Mode в Task Toolkit в любой момент: классический список, гибрид (консоли каруселью, игры списком) или полная карусель.",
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
            summary: "Листайте консоли горизонтально в 3-слотовой витрине с годом выпуска, а по нажатию A переходите в быстрый двухколоночный список игр через отслеживаемые маркеры .nogrid.",
            bullets: [
              "Парные карточки <name>.png (компактные боковые) и <name>_focused.png (карточка витрины с тегом разрядности и года).",
              "Светлый бумажный фон с мягким акцентом в центре в Light и студийное свечение в Dark.",
              "Учитываются только маркеры .nogrid, созданные NeoRetro: ваши собственные настройки папок не затрагиваются."
            ],
            shotsDark: [
              { src: "assets/screens/dark_carousel.png", cap: "1. Корень: карусель консолей" },
              { src: "assets/screens/dark_hybrid.png", cap: "2. Внутри системы: быстрый список" }
            ],
            shotsLight: [
              { src: "assets/screens/light_carousel.png", cap: "1. Корень: карусель консолей" },
              { src: "assets/screens/light_list.png", cap: "2. Внутри системы: быстрый список" }
            ]
          },
          carousel: {
            audience: "Визуальный обзор",
            tag: "gridmodecontent=1 (все папки)",
            title: "Горизонтальная карусель для консолей и игр",
            summary: "Просматривайте и консоли, и обложки игр в витрине с сохранением реальных пропорций коробок NES, DOS, GBA и PlayStation.",
            bullets: [
              "Автоматически обрезает уже оформленные карточки NeoRetro или берет обычные обложки из Scrappy, Artie и Boxart Buddy.",
              "Мягко приглушает боковые карточки на светлом бумажном и темном студийном фоне, оставляя центр в фокусе.",
              "Автоматически синхронизирует grid_dark и grid_light при смене темы День/Ночь."
            ],
            shotsDark: [
              { src: "assets/screens/dark_games_carousel.png", cap: "Полная карусель: игры (Dark)" }
            ],
            shotsLight: [
              { src: "assets/screens/light_games_carousel.png", cap: "Полная карусель: игры (Light)" }
            ]
          },
          list: {
            audience: "По умолчанию",
            tag: "gridmodecontent=0",
            title: "Двухколоночный список + встроенная рамка бокс-арта",
            summary: "Работает полностью автономно сразу после установки .muxthm без Companion. Обычные обложки из скраперов точно ложатся в правую рамку на обоях.",
            bullets: [
              "Мгновенная прокрутка больших библиотек ROM: от 8 до 11 строк на экране.",
              "Совместимо с обычными обложками Scrappy, Artie, Boxart Buddy и Skraper.",
              "Возвращается в 1 клик через Explore View Mode или Uninstall & Restore."
            ],
            shotsDark: [
              { src: "assets/screens/dark_list.png", cap: "Классический список (Dark)" }
            ],
            shotsLight: [
              { src: "assets/screens/light_list.png", cap: "Классический список (Light)" }
            ]
          }
        }
      },
      efficiency: {
        eyebrow: "Замерено на RG 40XX H через muos-observer",
        title: "Анимация под софт-декодер H700, а не под настольный GPU",
        subhead: "Мы замерили нагрузку на CPU и температуру SoC на Anbernic RG 40XX H через muos-observer и перевели видеоциклы NeoRetro с H.264 High 24fps на нативный MPEG-4 ASP.",
        widgetEyebrow: "Замеры на железе и видео",
        metrics: [
          { label: "CPU video_decode" },
          { label: "CPU muxfrontend", delta: "было 59.6%" },
          { label: "Температура SoC" },
          { label: "muxlaunch.mp4" }
        ],
        points: [
          {
            title: "-85% нагрузки на декодер видео и -5°C в простое",
            body: "MPEG-4 ASP в родном разрешении (-bf 0, выровненный GOP, BT.601) убирает масштабирование в LVGL и снижает video_decode с 33.8% до 5.0%, а общую нагрузку muxfrontend с 59.6% до 21.6%."
          },
          {
            title: "Заставка 21 сек с переходами out-in и дизерингом Bayer",
            body: "Каждая из 7 консолей появляется, удерживается и уходит до появления следующей без наложений силуэтов. Стационарный дизеринг 4×4 Bayer убирает ступеньки градиента в темной теме."
          },
          {
            title: "ANIMATED_BACKGROUND = 0 на всех остальных экранах",
            body: "Анимирован только muxlaunch.mp4 (~49 КБ в 640×480) со статическим fallback muxlaunch.png. В Explore, Коллекциях, Настройках и Pickles декодер видео не запускается."
          }
        ],
        clips: {
          screensaver: "Заставка 21с",
          ambient: "Фон меню 6с",
          walkthrough: "Запись с RG 40XX H (60с)"
        },
        clipCaptions: {
          screensaver: "21-секундная галерея 7 консолей с переходами out-in и дизерингом 4×4 Bayer (веб-превью в H.264; в самой теме используется нативный MPEG-4 ASP под H700).",
          ambient: "6-секундный цикл 10fps для главного меню (~49 КБ MPEG-4 ASP на консоли, есть статический fallback muxlaunch.png).",
          walkthrough: "Живая 60-секундная запись с Anbernic RG 40XX H под muOS 2606.0 Andromeda: темная и светлая темы, Pickles и оверлеи."
        }
      },
      resolutions: {
        eyebrow: "Попиксельные раскладки",
        title: "Единая спецификация под все 5 родных разрешений muOS",
        subhead: "Для каждого экрана рассчитаны собственные поля, ячейки сетки, компактные бары, кегли шрифтов и оверлеи без растягивания 4:3.",
        cols: { res: "Разрешение", aspect: "Формат", devices: "Поддерживаемые консоли muOS", geometry: "Геометрия" },
        rows: [
          ["640×480", "4:3", "Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX", "Поля 12px, отступ 8px, плитки 148×95, бар 320×40, 8 строк"],
          ["720×480", "3:2", "Anbernic RG34XX, RG34XX SP (и RG SP)", "Поля 12px, отступ 8px, плитки 168×95, бар 320×40, колонки 344/344"],
          ["720×720", "1:1", "Anbernic RG CubeXX", "Поля 12px, отступ 8px, плитки 168×168, бар 360×44, 11 строк"],
          ["1024×768", "4:3", "TrimUI Brick", "Поля 14px, отступ 12px, плитки 240×154, бар 512×64, HiDPI 1.6×"],
          ["1280×720", "16:9", "TrimUI Smart Pro и вывод Mini-HDMI на ТВ", "Поля 14px, отступ 12px, плитки 304×150, бар 480×60, колонки 620/620"]
        ],
        galleryTitle: "Все 5 родных раскладок по разрешениям"
      },
      captures: {
        eyebrow: "Проверено на Anbernic RG 40XX H",
        title: "Скриншоты с реальной консоли в темной и светлой темах",
        subhead: "Переключите Светлую или Темную тему в шапке, чтобы посмотреть соответствующие кадры 640×480 с muOS 2606.0 Andromeda.",
        items: [
          {
            badge: "v1.1.0",
            title: "Горизонтальная карусель консолей",
            desc: "3-слотовая витрина с тегом разрядности и года выпуска и подписью по центру.",
            dark: "assets/screens/dark_carousel.png",
            light: "assets/screens/light_carousel.png"
          },
          {
            badge: "бар 320×40",
            title: "Компактный бар в меню",
            desc: "Центрированный виджет BAR_WIDTH вместо растянутой на всю ширину полосы.",
            dark: "assets/screens/dark_bar.png",
            light: "assets/screens/light_bar.png"
          },
          {
            badge: "Andromeda",
            title: "Меню паузы Pickles",
            desc: "Pickles нативно наследует поверхности, рамки, шрифты и подсказки подвала NeoRetro.",
            dark: "assets/screens/dark_pickles.png",
            light: "assets/screens/light_pickles.png"
          },
          {
            badge: "alpha = 255",
            title: "Непрозрачный HUD поверх игры",
            desc: "Плотный обсидиан (Dark) и теплый камень с контуром 1px (Light) не просвечивают на фоне игры.",
            dark: "assets/screens/dark_hud_gameplay.png",
            light: "assets/screens/light_hud_gameplay.png"
          },
          {
            badge: "0% CPU в простое",
            title: "Живые коллажи коллекций",
            desc: "Демон на inotify пересобирает коллажи 1-4 игр за ~1-1.5 сек при изменении коллекции.",
            dark: "assets/screens/dark_collection.png",
            light: "assets/screens/light_collection.png"
          },
          {
            badge: "Task Toolkit",
            title: "Мастер Lite / Full / Custom",
            desc: "Выбор профиля Lite без фоновых процессов, Full или ручная настройка по модулям на консоли.",
            dark: "assets/screens/dark_wizard.png",
            light: "assets/screens/wizard.png"
          }
        ]
      },
      companion: {
        eyebrow: "Опциональный NeoRetro-Companion.muxzip",
        title: "Настройка консоли без SSH, живые коллажи и обратимое удаление",
        subhead: "Написан на POSIX sh, встроенном Python 3.11 (только stdlib) и ImageMagick. Выбирайте профиль Lite (только графика, без демонов), Full или Custom.",
        cards: [
          { tag: "Lite / Full / Custom", title: "Интерактивный мастер настройки", body: "Работает прямо в muOS Task Toolkit. Профиль Lite ставит только графику без фоновых процессов, Full включает все модули, Custom дает выбор по пунктам." },
          { tag: "12 консолей", title: "Device Personalizer", body: "Читает /opt/muos/device/config/ и подбирает bootlogo, заставки зарядки и выключения, иконку Explore и карточку PortMaster под вашу модель." },
          { tag: "33 системы", title: "Smart Folder Art и карусель", body: "Привязывает 33 карточки консолей и плитки витринной карусели к любым названиям папок ROM через core.cfg." },
          { tag: "0% CPU в простое", title: "Демон живых коллекций", body: "Не нагружает CPU в простое (ожидание через inotify + select()), ставится на паузу во время игр в Pickles/RetroArch и собирает коллажи 1-4 игр за ~1-1.5 сек." },
          { tag: "Совместим с RGB Suite", title: "День/Ночь и ночной RGB", body: "Переключает Dark и Light вместе с каталогами box/grid и акцентами по расписанию или вручную. Автоматически уступает управление RGB Suite в режиме External." },
          { tag: "Откат в 1 клик", title: "Удаление с резервной копией", body: "Сохраняет резервную копию до любых правок. Uninstall & Restore останавливает демоны, убирает созданные .nogrid и возвращает исходные файлы и настройки." }
        ]
      },
      install: {
        title: "Установка на любую консоль с muOS Andromeda за 3 шага",
        subhead: "Оба файла .muxthm работают полностью автономно. NeoRetro-Companion.muxzip нужен только для персонализации, генератора карусели или переключения День/Ночь.",
        steps: [
          { num: "01", title: "Скопируйте архивы в ARCHIVE/", body: "Скачайте NeoRetro-Dark.muxthm и/или NeoRetro-Light.muxthm (и опционально NeoRetro-Companion.muxzip) в SD1/ARCHIVE/ или SD2/ARCHIVE/." },
          { num: "02", title: "Установите через Archive Manager", body: "Откройте Applications -> Archive Manager на консоли, установите архивы и выберите тему в Configuration -> Customisation -> Theme Picker." },
          { num: "03", title: "Опционально: Setup и Explore Mode", body: "Если ставили Companion, запустите Applications -> Task Toolkit -> NeoRetro - Setup & Personalize (а режим Explore меняйте в NeoRetro - Explore View Mode)." }
        ],
        dlTitle: "Файлы релиза",
        dlDarkNote: "(5 разрешений, Dark + Cyan + Amber)",
        dlLightNote: "(5 разрешений, Light + Jade + Cobalt)",
        dlCompNote: "(опциональный пакет Task Toolkit)",
        dlCta: "Открыть GitHub Release v1.1.0",
        safetyNote: "NeoRetro никогда не трогает конфиги RetroArch, переопределения ядер и настройки Pickles. Uninstall & Restore возвращает все файлы и параметры из резервной копии."
      },
      faq: {
        title: "Частые вопросы",
        items: [
          { q: "Нужен ли NeoRetro Companion для работы самих тем?", a: "Нет. NeoRetro-Dark.muxthm и NeoRetro-Light.muxthm полностью автономны: содержат только стандартные файлы темы и rgbconf.sh, все 5 разрешений, 6 акцентов, компактный бар, непрозрачные HUD-оверлеи и встроенную рамку под бокс-арт." },
          { q: "Тема поддерживает Pickles в muOS 2606.0 Andromeda?", a: "Да. Pickles нативно наследует цвета, шрифты и списки активной темы, а 10-шаговые непрозрачные HUD-оверлеи NeoRetro отображаются поверх Pickles и RetroArch без просвечивания игры." },
          { q: "Companion не конфликтует с RGB Suite, Scrappy, Artie и Boxart Buddy?", a: "Нет. Ночной RGB-диммер проверяет RGB_EXTERNAL и автоматически уступает управление RGB Suite в режиме External. Рамка в Explore напрямую совместима с обычными обложками Scrappy, Artie, Boxart Buddy и Skraper." },
          { q: "Нагружает ли muxlaunch.mp4 процессор и батарею?", a: "muxlaunch.mp4 — это 6-секундный цикл 10fps MPEG-4 ASP (~49 КБ в 640×480), дающий 5.0% загрузки video_decode на H700 (-85% по сравнению с H.264 High и -5°C к температуре SoC в простое). Есть статический fallback muxlaunch.png, а на всех остальных экранах ANIMATED_BACKGROUND выключен." }
        ]
      },
      footer: {
        ecosystemCard: {
          kicker: "Соседний проект",
          title: "muos-observer для muOS",
          body: "Учет времени в играх, карточки Gaming Wrapped и телеметрия разряда батареи в S3-сне для портативок на muOS Andromeda. Self-hosted SQLite, Prometheus/Grafana/Zabbix в едином стиле NeoRetro — именно им мы замерили снижение CPU на 85%.",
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
  let currentHudKind = "volume";
  let currentVideoClip = "screensaver";
  let consoleIdx = 1; // Start on Super Famicom
  let volStep = 6;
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

  function clearUrlParam(key) {
    try {
      const url = new URL(window.location.href);
      if (url.searchParams.has(key)) {
        url.searchParams.delete(key);
        window.history.replaceState({}, "", url.pathname + url.search + url.hash);
      }
    } catch (e) {}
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
      clearUrlParam("theme");
    }
    renderHandheldScreen();
    renderExploreTab();
    renderShowcaseVideo();
    renderCapturesGrid();
  }

  function applyLang(lang, persist) {
    currentLang = lang === "ru" ? "ru" : "en";
    document.documentElement.setAttribute("lang", currentLang);
    const dict = I18N[currentLang];
    if (dict.meta) {
      document.title = dict.meta.title;
      const md = document.querySelector('meta[name="description"]');
      if (md) md.setAttribute("content", dict.meta.description);
    }
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const val = getNested(dict, el.getAttribute("data-i18n"));
      if (typeof val === "string") el.textContent = val;
    });
    document.querySelectorAll("[data-lang-btn]").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.getAttribute("data-lang-btn") === currentLang));
    });
    const mergedLinks = Object.assign({}, ECOSYSTEM_LINKS, LOCALIZED_DOC_LINKS[currentLang]);
    document.querySelectorAll("[data-eco-link]").forEach((a) => {
      const k = a.getAttribute("data-eco-link");
      if (mergedLinks[k]) a.setAttribute("href", mergedLinks[k]);
    });
    if (persist) {
      try { localStorage.setItem("muos-neoretro-lang", currentLang); } catch (e) {}
      clearUrlParam("lang");
    }
    renderExploreTab();
    renderShowcaseVideo();
    renderResTable();
    renderCapturesGrid();
    renderCompanionCards();
    renderInstallSteps();
    renderFaq();
    renderHandheldScreen();
  }

  function hdrBluetoothSvg(color) {
    return (
      '<svg class="sim-hdr-svg" viewBox="0 0 64 64" fill="none" aria-hidden="true">' +
        '<path d="M26 20L48 42L36 54V10L48 22L26 44" stroke="' + color + '" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.5"/>' +
      '</svg>'
    );
  }

  function hdrWifiSvg(color) {
    return (
      '<svg class="sim-hdr-svg" viewBox="0 0 50 64" fill="none" aria-hidden="true">' +
        '<path d="M3 26C14 16 32 16 43 26" stroke="' + color + '" stroke-width="4.2" stroke-linecap="round"/>' +
        '<path d="M10 34.5C17 28 29 28 36 34.5" stroke="' + color + '" stroke-width="4.2" stroke-linecap="round"/>' +
        '<path d="M16.5 42C20 38.8 26 38.8 29.5 42" stroke="' + color + '" stroke-width="4.2" stroke-linecap="round"/>' +
        '<circle cx="23" cy="48.5" r="3.2" fill="' + color + '"/>' +
      '</svg>'
    );
  }

  function hdrBattery80Svg(color) {
    return (
      '<svg class="sim-hdr-bat" viewBox="0 0 64 64" fill="none" aria-hidden="true">' +
        '<rect x="6" y="18" width="46" height="28" rx="6" stroke="' + color + '" stroke-width="4"/>' +
        '<rect x="54" y="26" width="6" height="12" rx="2.5" fill="' + color + '"/>' +
        '<rect x="12" y="24" width="27" height="16" rx="2.5" fill="' + color + '"/>' +
      '</svg>'
    );
  }

  function ftrCircleSvg(letter, color) {
    const inner = letter === "A"
      ? '<path d="M14.3 40.8L21.5 22.2L28.7 40.8M16.9 35H26.1" stroke="' + color + '" stroke-width="3.9" stroke-linecap="round" stroke-linejoin="round"/>'
      : (letter === "B"
        ? '<path d="M15.3 22.2V41.8H23.5C26.8 41.8 28.8 39.8 28.8 36.7C28.8 34.2 27.1 32.4 24.3 32C26.5 31.4 27.9 29.7 27.9 27.2C27.9 24.2 25.9 22.2 22.9 22.2H15.3Z" stroke="' + color + '" stroke-width="3.9" stroke-linejoin="round"/><line x1="15.3" y1="32" x2="23.9" y2="32" stroke="' + color + '" stroke-width="3.9" stroke-linecap="round"/>'
        : '<path d="M14.3 23.2L28.7 40.8M28.7 23.2L14.3 40.8" stroke="' + color + '" stroke-width="3.9" stroke-linecap="round"/>');
    return (
      '<svg class="sim-ftr-svg" viewBox="0 0 46 64" fill="none" aria-hidden="true">' +
        '<circle cx="21.5" cy="32" r="19.5" stroke="' + color + '" stroke-width="4"/>' +
        inner +
      '</svg>'
    );
  }

  function ftrMenuPillSvg(color) {
    return (
      '<svg class="sim-ftr-svg" viewBox="0 0 54 64" fill="none" aria-hidden="true">' +
        '<rect x="3" y="19" width="48" height="26" rx="13" stroke="' + color + '" stroke-width="4"/>' +
        '<path d="M17 27H37M17 32H37M17 37H37" stroke="' + color + '" stroke-width="3.8" stroke-linecap="round"/>' +
      '</svg>'
    );
  }

  function pedestalBracketsSvg(color) {
    /* Exact 4 solid L-shaped corner brackets from build-companion.py (196x274 pedestal, inset=11, arm=11) */
    return (
      '<svg class="sim-ped-brackets" viewBox="0 0 196 274" preserveAspectRatio="none" fill="none" aria-hidden="true">' +
        '<path d="M11 22V11H22M174 11H185V22M11 252V263H22M174 263H185V252" stroke="' + color + '" stroke-width="2" stroke-linecap="square"/>' +
      '</svg>'
    );
  }

  function barSpeakerSvg(step, color) {
    const level = step === 0 ? 0 : (step <= 3 ? 1 : (step <= 6 ? 2 : 3));
    const spk = '<path d="M10 25H20L33 14V50L20 39H10V25Z" stroke="' + color + '" stroke-width="4" stroke-linejoin="round" fill="' + color + '"/>';
    let waves = "";
    if (level === 0) {
      waves = '<path d="M42 24L54 40M54 24L42 40" stroke="' + color + '" stroke-width="4.5" stroke-linecap="round"/>';
    } else {
      if (level >= 1) waves += '<path d="M41 25C44.5 28.5 44.5 35.5 41 39" stroke="' + color + '" stroke-width="4" stroke-linecap="round"/>';
      if (level >= 2) waves += '<path d="M47 19C53 25 53 39 47 45" stroke="' + color + '" stroke-width="4" stroke-linecap="round"/>';
      if (level >= 3) waves += '<path d="M53 14C60.5 22 60.5 42 53 50" stroke="' + color + '" stroke-width="4" stroke-linecap="round"/>';
    }
    return '<svg class="hh-vol-icon" viewBox="0 0 64 64" fill="none" aria-hidden="true">' + spk + waves + '</svg>';
  }

  function updateDemoHint() {
    const hint = document.getElementById("demo-hint");
    if (!hint) return;
    const d = I18N[currentLang].demo;
    if (currentScreen === "carousel") hint.textContent = d.hint;
    else if (currentScreen === "main") hint.textContent = d.hintMain;
    else if (currentScreen === "hud") hint.textContent = d.hintHud;
    else hint.textContent = d.hintStatic;
  }

  function setScreen(scr) {
    currentScreen = scr;
    document.querySelectorAll("[data-demo-screen]").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-demo-screen") === scr));
    });
    renderHandheldScreen();
  }

  function renderHandheldScreen() {
    const host = document.getElementById("hh-screen");
    const shell = document.getElementById("handheld-shell");
    const hudBar = document.getElementById("hud-subbar");
    const volOverlay = document.getElementById("hh-vol-overlay");
    if (!host || !shell) return;
    shell.setAttribute("data-accent", currentAccent);
    const mode = getResolvedTheme();
    const isLight = (mode === "light");

    if (hudBar) hudBar.hidden = (currentScreen !== "hud");
    if (volOverlay && (currentScreen === "hud" || currentScreen === "screensaver")) {
      volOverlay.hidden = true;
    }

    if (currentScreen === "carousel") {
      const n = CONSOLES.length;
      const prev = CONSOLES[(consoleIdx - 1 + n) % n];
      const cur = CONSOLES[consoleIdx];
      const next = CONSOLES[(consoleIdx + 1) % n];
      const btCol = isLight ? "#786d84" : "#7c89a6";
      const netCol = isLight ? "#26756a" : "#56d4ca";
      const mutedNav = isLight ? "#6c6076" : "#aca3ce";
      const bracketCol = isLight ? "rgba(166, 61, 54, 0.73)" : "rgba(226, 121, 150, 0.69)";
      host.innerHTML =
        '<div class="sim-carousel">' +
          '<div class="sim-hdr">' +
            '<span>09:20 PM</span>' +
            '<span class="sim-hdr-title">Explore</span>' +
            '<span class="sim-hdr-right">' +
              hdrBluetoothSvg(btCol) +
              hdrWifiSvg(netCol) +
              '<span class="sim-hdr-pct">82%</span>' +
              hdrBattery80Svg(netCol) +
            '</span>' +
          '</div>' +
          '<div class="sim-stage">' +
            '<button type="button" class="sim-neighbor" data-step="-1" aria-label="' + prev.name + '"><img src="' + prev.img + '" alt="' + prev.name + '"></button>' +
            '<div class="sim-pedestal">' +
              pedestalBracketsSvg(bracketCol) +
              '<span class="sim-ped-tag">' + cur.tag + '</span>' +
              '<img src="' + cur.img + '" alt="' + cur.name + '">' +
            '</div>' +
            '<button type="button" class="sim-neighbor" data-step="1" aria-label="' + next.name + '"><img src="' + next.img + '" alt="' + next.name + '"></button>' +
          '</div>' +
          '<div class="sim-label">' + cur.name + '</div>' +
          '<div class="sim-ftr">' +
            '<span class="sim-ftr-item">' + ftrCircleSvg("A", "var(--hh-accent)") + '<span>Open</span></span>' +
            '<span class="sim-ftr-item">' + ftrCircleSvg("B", mutedNav) + '<span>Back</span></span>' +
            '<span class="sim-ftr-item">' + ftrCircleSvg("X", mutedNav) + '<span>Options</span></span>' +
            '<span class="sim-ftr-item">' + ftrMenuPillSvg(mutedNav) + '<span>More</span></span>' +
          '</div>' +
        '</div>';
      host.querySelectorAll("[data-step]").forEach((b) => {
        b.addEventListener("click", () => stepConsole(Number(b.getAttribute("data-step"))));
      });
      updateDemoHint();
      return;
    }

    if (currentScreen === "hud") {
      const spriteSrc = "assets/hud/" + mode + "/" + currentHudKind + "_" + volStep + ".png";
      host.innerHTML =
        '<img class="hh-real-shot" src="assets/screens/gameplay_bg.png" alt="Retro gameplay backdrop">' +
        '<img class="hh-hud-sprite" src="' + spriteSrc + '" alt="NeoRetro opaque ' + currentHudKind + ' overlay step ' + volStep + '">';
      const ro = document.getElementById("hud-step-readout");
      if (ro) {
        ro.textContent = I18N[currentLang].demo.hudStepFmt.replace("{step}", String(volStep));
      }
      document.querySelectorAll("[data-hud-kind]").forEach((b) => {
        b.setAttribute("aria-pressed", String(b.getAttribute("data-hud-kind") === currentHudKind));
      });
      updateDemoHint();
      return;
    }

    if (currentScreen === "screensaver") {
      const vidSrc = mode === "dark" ? "assets/video/screensaver_dark.mp4" : "assets/video/screensaver_light.mp4";
      host.innerHTML =
        '<video class="hh-real-video" autoplay muted loop playsinline>' +
          '<source src="' + vidSrc + '" type="video/mp4">' +
        '</video>';
      updateDemoHint();
      return;
    }

    if (currentScreen === "main") {
      const suffix = currentAccent === "primary" ? "" : ("_" + currentAccent);
      const src = "assets/screens/" + mode + "_main" + suffix + ".png";
      host.innerHTML = '<img class="hh-real-shot" src="' + src + '" alt="NeoRetro Main Menu ' + mode + ' ' + currentAccent + '">';
      updateDemoHint();
      return;
    }

    const map = {
      list: mode === "dark" ? "assets/screens/dark_list.png" : "assets/screens/light_list.png",
      collection: mode === "dark" ? "assets/screens/dark_collection.png" : "assets/screens/light_collection.png",
      pickles: mode === "dark" ? "assets/screens/dark_pickles.png" : "assets/screens/light_pickles.png",
      wizard: mode === "dark" ? "assets/screens/dark_wizard.png" : "assets/screens/wizard.png"
    };
    const src = map[currentScreen] || map.list;
    host.innerHTML = '<img class="hh-real-shot" src="' + src + '" alt="NeoRetro ' + currentScreen + ' hardware capture">';
    updateDemoHint();
  }

  function stepConsole(delta) {
    if (currentScreen === "hud") {
      const kinds = ["volume", "bright", "battery"];
      const idx = (kinds.indexOf(currentHudKind) + delta + kinds.length) % kinds.length;
      currentHudKind = kinds[idx];
      renderHandheldScreen();
      return;
    }
    if (currentScreen !== "carousel") {
      const order = ["carousel", "main", "list", "collection", "pickles", "wizard", "hud", "screensaver"];
      const idx = (order.indexOf(currentScreen) + delta + order.length) % order.length;
      setScreen(order[idx]);
      return;
    }
    consoleIdx = (consoleIdx + delta + CONSOLES.length) % CONSOLES.length;
    renderHandheldScreen();
  }

  function triggerVolume(delta) {
    volStep = Math.max(0, Math.min(9, volStep + delta));
    if (currentScreen === "hud") {
      renderHandheldScreen();
      return;
    }
    const ov = document.getElementById("hh-vol-overlay");
    if (!ov) return;
    const pct = Math.round((volStep / 9) * 100);
    const iconCol = getResolvedTheme() === "light" ? "#241d2e" : "#f6f1e6";
    ov.innerHTML =
      barSpeakerSvg(volStep, iconCol) +
      '<div class="hh-vol-track"><div class="hh-vol-fill" style="width:' + pct + '%"></div></div>';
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
    ul.innerHTML = "";
    p.bullets.forEach((b) => {
      const li = document.createElement("li");
      li.textContent = b;
      ul.appendChild(li);
    });

    const stage = document.getElementById("exp-shot-stage");
    if (stage) {
      const shots = mode === "dark" ? p.shotsDark : p.shotsLight;
      stage.classList.toggle("dual", shots.length > 1);
      stage.innerHTML = shots.map((s) =>
        '<figure class="explore-shot-card">' +
          '<img src="' + s.src + '" alt="' + s.cap + '" loading="lazy">' +
          '<figcaption class="explore-shot-cap">' + s.cap + '</figcaption>' +
        '</figure>'
      ).join("");
    }
    document.querySelectorAll("[data-explore-tab]").forEach((t) => {
      const sel = t.getAttribute("data-explore-tab") === currentExploreTab;
      t.setAttribute("aria-selected", String(sel));
      t.setAttribute("tabindex", sel ? "0" : "-1");
    });
  }

  function renderShowcaseVideo() {
    const vid = document.getElementById("showcase-video");
    const srcEl = document.getElementById("showcase-video-src");
    const capEl = document.getElementById("video-caption");
    if (!vid || !srcEl) return;
    const mode = getResolvedTheme();
    const map = {
      screensaver: {
        src: mode === "dark" ? "assets/video/screensaver_dark.mp4" : "assets/video/screensaver_light.mp4",
        poster: mode === "dark" ? "assets/screens/dark_carousel.png" : "assets/screens/light_carousel.png",
        loop: true,
        autoplay: true,
        preload: "metadata"
      },
      ambient: {
        src: mode === "dark" ? "assets/video/muxlaunch_dark.mp4" : "assets/video/muxlaunch_light.mp4",
        poster: mode === "dark" ? "assets/screens/dark_main.png" : "assets/screens/light_main.png",
        loop: true,
        autoplay: true,
        preload: "metadata"
      },
      walkthrough: {
        src: "assets/video/rg40xxh_live_walkthrough.mp4",
        poster: mode === "dark" ? "assets/screens/dark_main.png" : "assets/screens/light_main.png",
        loop: false,
        autoplay: false,
        preload: "none"
      }
    };
    const cfg = map[currentVideoClip] || map.screensaver;
    if (srcEl.getAttribute("src") !== cfg.src) {
      vid.loop = cfg.loop;
      vid.preload = cfg.preload;
      vid.poster = cfg.poster;
      srcEl.setAttribute("src", cfg.src);
      vid.load();
      if (cfg.autoplay) {
        vid.play().catch(() => {});
      }
    }
    if (capEl) {
      capEl.textContent = I18N[currentLang].efficiency.clipCaptions[currentVideoClip] || "";
    }
    document.querySelectorAll("[data-video-clip]").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-video-clip") === currentVideoClip));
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

  function renderCapturesGrid() {
    const grid = document.getElementById("captures-grid");
    if (!grid) return;
    const mode = getResolvedTheme();
    const items = I18N[currentLang].captures.items;
    grid.innerHTML = items.map((it) => {
      const src = mode === "dark" ? it.dark : it.light;
      return (
        '<figure class="capture-card">' +
          '<div class="capture-img-wrap"><img src="' + src + '" alt="' + it.title + '" loading="lazy"></div>' +
          '<figcaption class="capture-meta">' +
            '<div class="capture-top"><h3>' + it.title + '</h3><span class="mono-pill">' + it.badge + '</span></div>' +
            '<p>' + it.desc + '</p>' +
          '</figcaption>' +
        '</figure>'
      );
    }).join("");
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
      '<details class="faq-item">' +
        '<summary><span>' + it.q + '</span><span class="faq-toggle-icon" aria-hidden="true"></span></summary>' +
        '<p class="faq-answer">' + it.a + '</p>' +
      '</details>'
    ).join("");
  }

  function fallbackCopy(text) {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.left = "-9999px";
    document.body.appendChild(ta);
    ta.select();
    let ok = false;
    try { ok = document.execCommand("copy"); } catch (e) {}
    document.body.removeChild(ta);
    return ok;
  }

  function handleCopy(btn) {
    const key = btn.getAttribute("data-copy-key");
    const codeEl = document.getElementById("code-" + key);
    const text = CODE_SNIPPETS[key] || (codeEl ? codeEl.textContent.trim() : "");
    if (!text) return;

    const markCopied = () => {
      btn.classList.add("copied");
      const lbl = btn.querySelector(".copy-label");
      if (lbl) lbl.textContent = I18N[currentLang].hero.copiedButton;
      setTimeout(() => {
        btn.classList.remove("copied");
        if (lbl) lbl.textContent = I18N[currentLang].hero.copyButton;
      }, 1600);
    };

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(markCopied).catch(() => {
        if (fallbackCopy(text)) markCopied();
      });
    } else if (fallbackCopy(text)) {
      markCopied();
    }
  }

  function preloadDemoScreens() {
    const urls = [
      "assets/screens/dark_main.png", "assets/screens/dark_main_cool.png", "assets/screens/dark_main_warm.png",
      "assets/screens/light_main.png", "assets/screens/light_main_cool.png", "assets/screens/light_main_warm.png",
      "assets/screens/dark_list.png", "assets/screens/light_list.png",
      "assets/screens/dark_collection.png", "assets/screens/light_collection.png",
      "assets/screens/dark_pickles.png", "assets/screens/light_pickles.png",
      "assets/screens/wizard.png", "assets/screens/dark_wizard.png", "assets/screens/gameplay_bg.png",
      "assets/hud/dark/volume_6.png", "assets/hud/light/volume_6.png"
    ];
    const run = () => {
      urls.forEach((u) => {
        const im = new Image();
        im.src = u;
      });
    };
    if ("requestIdleCallback" in window) {
      window.requestIdleCallback(run);
    } else {
      setTimeout(run, 400);
    }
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
    document.querySelectorAll("[data-hud-kind]").forEach((btn) => {
      btn.addEventListener("click", () => {
        currentHudKind = btn.getAttribute("data-hud-kind");
        renderHandheldScreen();
      });
    });
    document.querySelectorAll("[data-explore-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        currentExploreTab = btn.getAttribute("data-explore-tab");
        renderExploreTab();
      });
    });
    document.querySelectorAll("[data-video-clip]").forEach((btn) => {
      btn.addEventListener("click", () => {
        currentVideoClip = btn.getAttribute("data-video-clip");
        renderShowcaseVideo();
      });
    });

    const prevBtn = document.getElementById("btn-prev-console");
    const nextBtn = document.getElementById("btn-next-console");
    const upBtn = document.getElementById("btn-dpad-up");
    const downBtn = document.getElementById("btn-dpad-down");
    const vuBtn = document.getElementById("btn-vol-up");
    const vdBtn = document.getElementById("btn-vol-down");
    const aBtn = document.getElementById("btn-a");
    const bBtn = document.getElementById("btn-b");
    const xBtn = document.getElementById("btn-x");
    const yBtn = document.getElementById("btn-y");
    const mBtn = document.getElementById("btn-menu");

    if (prevBtn) prevBtn.addEventListener("click", () => stepConsole(-1));
    if (nextBtn) nextBtn.addEventListener("click", () => stepConsole(1));
    if (upBtn) upBtn.addEventListener("click", () => triggerVolume(1));
    if (downBtn) downBtn.addEventListener("click", () => triggerVolume(-1));
    if (vuBtn) vuBtn.addEventListener("click", () => triggerVolume(1));
    if (vdBtn) vdBtn.addEventListener("click", () => triggerVolume(-1));
    if (aBtn) aBtn.addEventListener("click", () => {
      const flow = { main: "carousel", carousel: "list", list: "hud", collection: "hud", pickles: "hud", wizard: "main", screensaver: "main", hud: "pickles" };
      setScreen(flow[currentScreen] || "carousel");
    });
    if (bBtn) bBtn.addEventListener("click", () => {
      const back = { hud: "list", pickles: "hud", list: "carousel", carousel: "main", collection: "main", wizard: "main", screensaver: "main", main: "carousel" };
      setScreen(back[currentScreen] || "main");
    });
    if (xBtn) xBtn.addEventListener("click", () => {
      if (currentScreen === "hud") {
        stepConsole(1);
      } else {
        setScreen(currentScreen === "collection" ? "wizard" : "collection");
      }
    });
    if (yBtn) yBtn.addEventListener("click", () => {
      setScreen(currentScreen === "screensaver" ? "carousel" : "screensaver");
    });
    if (mBtn) mBtn.addEventListener("click", () => {
      setScreen(currentScreen === "hud" ? "pickles" : "main");
    });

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
      btn.addEventListener("click", () => handleCopy(btn));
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
    preloadDemoScreens();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
