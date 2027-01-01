/* ==========================================================================
   NeoRetro for muOS: GitHub Pages interactive client
   Synced 1:1 with muos-observer design system (EN / RU, System / Light / Dark)
   ========================================================================== */

(function () {
  "use strict";

  /* __SITE_DATA_START__ */
  const RELEASE = {
    version: "1.4.0",
    tag: "v1.4.0",
    date: "2026-12-30",
    published: "2026-12-04"
  };

  const ECOSYSTEM_LINKS = {
    observerUrl: "https://websanya.github.io/muos-observer/",
    repoUrl: "https://github.com/websanya/muos-neoretro",
    releaseUrl: "https://github.com/websanya/muos-neoretro/releases/tag/" + RELEASE.tag,
    darkUrl: "https://github.com/websanya/muos-neoretro/releases/download/" + RELEASE.tag + "/NeoRetro-Dark.muxthm",
    lightUrl: "https://github.com/websanya/muos-neoretro/releases/download/" + RELEASE.tag + "/NeoRetro-Light.muxthm",
    companionUrl: "https://github.com/websanya/muos-neoretro/releases/download/" + RELEASE.tag + "/NeoRetro-Companion.muxzip",
    companionSupernovaUrl: "https://github.com/websanya/muos-neoretro/releases/download/" + RELEASE.tag + "/NeoRetro-Companion-Supernova.muxzip",
    docsReadmeUrl: "https://github.com/websanya/muos-neoretro/blob/main/README.md",
    docsChangelogUrl: "https://github.com/websanya/muos-neoretro/blob/main/CHANGELOG.md",
    docsContribUrl: "https://github.com/websanya/muos-neoretro/blob/main/CONTRIBUTING.md",
    licenseUrl: "https://github.com/websanya/muos-neoretro/blob/main/LICENSE"
  };

  const LOCALIZED_DOC_LINKS = {
    en: {
      observerUrl: "https://websanya.github.io/muos-observer/",
      docsReadmeUrl: "https://github.com/websanya/muos-neoretro/blob/main/README.md"
    },
    ru: {
      observerUrl: "https://websanya.github.io/muos-observer/ru/",
      docsReadmeUrl: "https://github.com/websanya/muos-neoretro/blob/main/README.ru.md"
    }
  };

  const CODE_SNIPPETS = {
    buildCmd: "git clone https://github.com/websanya/muos-neoretro.git\ncd muos-neoretro\npython3 tools/build-release.py"
  };

  const CONSOLES = [
    {
      id: "fc",
      short: "FC",
      name: "Nintendo Famicom (74)",
      official: "NINTENDO FAMICOM",
      code: "HVC-001  •  1983",
      tag: "8-BIT  •  1983",
      barBg: "#a8363b",
      tagFg: "#ebc25e",
      cov1: "#2a1622",
      cov2: "#160d14",
      covAcc: "#e27996",
      cpu: "6502 Ricoh 2A03 @ 1.79 MHz",
      vid: "256x240 PPU • 54 Colors",
      snd: "5-ch APU Mono + Exp Audio",
      img: "assets/consoles/fc.webp",
      games: [
        { id: "fc-mm", title: "Micro Mages", year: "2019", core: "FCEUmm", ext: "NES", genre: "Co-Op Platformer", cov1: "#1a223a", cov2: "#0d1122", covAcc: "#ebc25e" },
        { id: "fc-alwa", title: "Alwa's Awakening 8-Bit", year: "2021", core: "FCEUmm", ext: "NES", genre: "Metroidvania", cov1: "#22183a", cov2: "#120d22", covAcc: "#56d4ca" },
        { id: "fc-liz", title: "Lizard", year: "2018", core: "Nestopia", ext: "NES", genre: "Exploration", cov1: "#1c2b22", cov2: "#0f1713", covAcc: "#78c87a" },
        { id: "fc-bb", title: "Blade Buster", year: "2010", core: "FCEUmm", ext: "NES", genre: "Caravan Shmup", cov1: "#331722", cov2: "#180b12", covAcc: "#e27996" }
      ]
    },
    {
      id: "sfc",
      short: "SFC",
      name: "Nintendo Super Famicom (64)",
      official: "SUPER FAMICOM",
      code: "SHVC-001  •  1990",
      tag: "16-BIT  •  1990",
      barBg: "#5b489c",
      tagFg: "#c7bcff",
      cov1: "#251c3f",
      cov2: "#130e24",
      covAcc: "#9e8cff",
      cpu: "65C816 Ricoh 5A22 @ 3.58 MHz",
      vid: "256x224 Mode 7 • 32K Colors",
      snd: "Sony SPC700 8-ch ADPCM",
      img: "assets/consoles/sfc.webp",
      games: [
        { id: "sfc-sbg", title: "Super Boss Gaiden", year: "2016", core: "Snes9x", ext: "SFC", genre: "Action Arcade", cov1: "#321a2d", cov2: "#170c18", covAcc: "#e27996" },
        { id: "sfc-dot", title: "Dottie Dreads Nought", year: "2021", core: "Snes9x", ext: "SFC", genre: "Platformer", cov1: "#1f2342", cov2: "#101226", covAcc: "#56d4ca" },
        { id: "sfc-syd", title: "Sydney Hunter & Caverns", year: "2017", core: "Snes9x", ext: "SFC", genre: "Action Adventure", cov1: "#302318", cov2: "#17110b", covAcc: "#ebc25e" },
        { id: "sfc-ck", title: "Classic Kong Complete", year: "2013", core: "Snes9x", ext: "SFC", genre: "Arcade", cov1: "#34191e", cov2: "#190c10", covAcc: "#ff8c66" }
      ]
    },
    {
      id: "gba",
      short: "GBA",
      name: "Nintendo Game Boy Advance (42)",
      official: "GAME BOY ADVANCE",
      code: "AGB-001  •  2001",
      tag: "32-BIT  •  2001",
      barBg: "#3d4db8",
      tagFg: "#56d4ca",
      cov1: "#162638",
      cov2: "#0d1522",
      covAcc: "#56d4ca",
      cpu: "32-bit ARM7TDMI @ 16.8 MHz",
      vid: "240x160 3:2 TFT • 32K Colors",
      snd: "Dual 8-bit DAC + GB Stereo",
      img: "assets/consoles/gba.webp",
      games: [
        { id: "gba-apo", title: "Apotris v4.0", year: "2024", core: "mGBA", ext: "GBA", genre: "Block Puzzle", cov1: "#142733", cov2: "#0b161f", covAcc: "#56d4ca" },
        { id: "gba-gbg", title: "Goodboy Galaxy Demo", year: "2023", core: "mGBA", ext: "GBA", genre: "Exploration", cov1: "#211f40", cov2: "#111026", covAcc: "#e27996" },
        { id: "gba-cel", title: "Celeste Classic GBA", year: "2022", core: "mGBA", ext: "GBA", genre: "Precision Platformer", cov1: "#2e1a30", cov2: "#160d19", covAcc: "#ff7a98" },
        { id: "gba-sky", title: "Skyland", year: "2023", core: "mGBA", ext: "GBA", genre: "Tactical Builder", cov1: "#182d38", cov2: "#0c1821", covAcc: "#ebc25e" }
      ]
    },
    {
      id: "md",
      short: "MD",
      name: "Sega Mega Drive (36)",
      official: "SEGA MEGA DRIVE",
      code: "HAA-2510  •  1988",
      tag: "16-BIT  •  1988",
      barBg: "#2c54a8",
      tagFg: "#8eb8ff",
      cov1: "#15213d",
      cov2: "#0b1121",
      covAcc: "#6ea8ff",
      cpu: "Motorola 68000 @ 7.67 MHz",
      vid: "320x224 VDP • 512 Palette",
      snd: "YM2612 6-ch FM + SN76489",
      img: "assets/consoles/md.webp",
      games: [
        { id: "md-tw", title: "Tanglewood", year: "2018", core: "Genesis Plus GX", ext: "MD", genre: "Puzzle Platformer", cov1: "#1a2a2c", cov2: "#0d1618", covAcc: "#56d4ca" },
        { id: "md-xc", title: "Xeno Crisis Demo", year: "2019", core: "Genesis Plus GX", ext: "MD", genre: "Arena Shooter", cov1: "#331720", cov2: "#180b10", covAcc: "#e27996" },
        { id: "md-ot", title: "Old Towers", year: "2019", core: "PicoDrive", ext: "MD", genre: "Action Puzzle", cov1: "#292238", cov2: "#141020", covAcc: "#ebc25e" },
        { id: "md-cs", title: "Cave Story MD", year: "2020", core: "Genesis Plus GX", ext: "MD", genre: "Action Adventure", cov1: "#1c263d", cov2: "#0e1422", covAcc: "#8eb8ff" }
      ]
    },
    {
      id: "ps",
      short: "PS",
      name: "Sony PlayStation (18)",
      official: "SONY PLAYSTATION",
      code: "SCPH-1000  •  1994",
      tag: "32-BIT  •  1994",
      barBg: "#296b85",
      tagFg: "#56d4ca",
      cov1: "#182834",
      cov2: "#0d151c",
      covAcc: "#56d4ca",
      cpu: "MIPS R3000A @ 33.9 MHz",
      vid: "GTE 3D • 320x240 / 640x480",
      snd: "24-ch ADPCM SPU + CD-DA",
      img: "assets/consoles/ps.webp",
      games: [
        { id: "ps-ol", title: "OpenLara PS1", year: "2023", core: "SwanStation", ext: "CHD", genre: "3D Engine Demo", cov1: "#2b231d", cov2: "#15110e", covAcc: "#ebc25e" },
        { id: "ps-rbr", title: "RollBossRush", year: "2022", core: "PCSX ReARMed", ext: "CHD", genre: "Boss Rush", cov1: "#2e1a28", cov2: "#170c14", covAcc: "#e27996" },
        { id: "ps-fro", title: "Fromage", year: "2021", core: "PCSX ReARMed", ext: "CHD", genre: "3D Platformer", cov1: "#2b2718", cov2: "#15130b", covAcc: "#f0c869" },
        { id: "ps-psx", title: "PSX007 Racing", year: "2020", core: "PCSX ReARMed", ext: "CHD", genre: "Retro Racer", cov1: "#1a2838", cov2: "#0d141e", covAcc: "#56d4ca" }
      ]
    },
    {
      id: "n64",
      short: "N64",
      name: "Nintendo 64 (12)",
      official: "NINTENDO 64",
      code: "NUS-001  •  1996",
      tag: "64-BIT  •  1996",
      barBg: "#2b734e",
      tagFg: "#7ee0a8",
      cov1: "#172b24",
      cov2: "#0c1713",
      covAcc: "#58c77b",
      cpu: "64-bit VR4300 @ 93.75 MHz",
      vid: "RCP 62.5 MHz • 320x240 3D",
      snd: "16-bit ADPCM Stereo DSP",
      img: "assets/consoles/n64.webp",
      games: [
        { id: "n64-jam", title: "N64Brew Jam Pack", year: "2023", core: "Mupen64Plus", ext: "Z64", genre: "Homebrew Showcase", cov1: "#1a2e26", cov2: "#0d1814", covAcc: "#58c77b" },
        { id: "n64-py", title: "Pyoro 64", year: "2021", core: "Mupen64Plus", ext: "Z64", genre: "Arcade Action", cov1: "#301d20", cov2: "#170e10", covAcc: "#e27996" },
        { id: "n64-fb", title: "Flappy Bird 64", year: "2020", core: "Mupen64Plus", ext: "Z64", genre: "Endless Arcade", cov1: "#1d2b38", cov2: "#0e161f", covAcc: "#ebc25e" },
        { id: "n64-sp", title: "Spaceways 64", year: "2022", core: "Mupen64Plus", ext: "Z64", genre: "3D Flyer", cov1: "#1f1c38", cov2: "#100e20", covAcc: "#56d4ca" }
      ]
    },
    {
      id: "dos",
      short: "DOS",
      name: "DOS (5)",
      official: "IBM PC / MS-DOS",
      code: "x86 / VGA  •  1980s",
      tag: "IBM PC  •  DOS",
      barBg: "#b55d0a",
      tagFg: "#ebc25e",
      cov1: "#2e2016",
      cov2: "#17100b",
      covAcc: "#e09b5a",
      cpu: "Intel 386 / 486 / Pentium",
      vid: "320x200 Mode 13h VGA",
      snd: "Sound Blaster 16 + AdLib",
      img: "assets/consoles/dos.webp",
      games: [
        { id: "dos-ot", title: "OpenTyrian", year: "1995", core: "DOSBox-Pure", ext: "ZIP", genre: "Vertical Shmup", cov1: "#2f2014", cov2: "#170f0a", covAcc: "#ebc25e" },
        { id: "dos-ck", title: "Commander Keen 1 (SW)", year: "1990", core: "DOSBox-Pure", ext: "ZIP", genre: "Platformer", cov1: "#241d38", cov2: "#120e1e", covAcc: "#56d4ca" },
        { id: "dos-jj", title: "Jazz Jackrabbit (SW)", year: "1994", core: "DOSBox-Pure", ext: "ZIP", genre: "Run & Gun", cov1: "#182c22", cov2: "#0c1712", covAcc: "#58c77b" },
        { id: "dos-omf", title: "One Must Fall 2097", year: "1994", core: "DOSBox-Pure", ext: "ZIP", genre: "Mech Fighter", cov1: "#2e1a24", cov2: "#170c12", covAcc: "#e27996" }
      ]
    },
    {
      id: "doom",
      short: "DOOM",
      name: "DOOM (8)",
      official: "ID SOFTWARE DOOM",
      code: "ID TECH 1  •  1993",
      tag: "ID TECH 1  •  1993",
      barBg: "#c42419",
      tagFg: "#ebc25e",
      cov1: "#331416",
      cov2: "#18090b",
      covAcc: "#e27996",
      cpu: "Binary Space Partition 3D",
      vid: "320x200 256-Color VGA",
      snd: "OPL2 FM / General MIDI",
      img: "assets/consoles/doom.webp",
      games: [
        { id: "doom-p1", title: "Freedoom: Phase 1", year: "2024", core: "PrBoom", ext: "WAD", genre: "Classic FPS", cov1: "#341418", cov2: "#19090c", covAcc: "#e27996" },
        { id: "doom-p2", title: "Freedoom: Phase 2", year: "2024", core: "PrBoom", ext: "WAD", genre: "Classic FPS", cov1: "#301914", cov2: "#180c0a", covAcc: "#ebc25e" },
        { id: "doom-dm", title: "FreeDM Arena", year: "2024", core: "PrBoom", ext: "WAD", genre: "Deathmatch", cov1: "#281628", cov2: "#130b14", covAcc: "#ff7a98" },
        { id: "doom-rek", title: "REKKR (Free TC)", year: "2018", core: "PrBoom", ext: "WAD", genre: "Norse FPS TC", cov1: "#1b2733", cov2: "#0e141b", covAcc: "#56d4ca" }
      ]
    }
  ];

  const MAIN_MENU_ITEMS = [
    {
      id: "explore",
      label: "Content",
      ruLabel: "Контент",
      icon: "assets/icons/icon_explore.webp",
      code: "01 / 08  •  " + RELEASE.tag,
      title: "Explore Content",
      ruTitle: "Обзор контента",
      path: "MUOS/info/catalogue",
      chips: ["640×480", "Pickles • RA", "SD1 / SD2"]
    },
    {
      id: "collection",
      label: "Collection",
      ruLabel: "Коллекции",
      icon: "assets/icons/icon_collection.webp",
      code: "02 / 08  •  " + RELEASE.tag,
      title: "Collection",
      ruTitle: "Коллекции",
      path: "MUOS/info/collection",
      chips: ["2×2 • 2×1 • 1×1", "Auto collage", "PNG"]
    },
    {
      id: "history",
      label: "History",
      ruLabel: "История",
      icon: "assets/icons/icon_history.webp",
      code: "03 / 08  •  " + RELEASE.tag,
      title: "History",
      ruTitle: "История",
      path: "MUOS/info/history",
      chips: ["Pickles • RA", "0..9 HUD", "640×480"]
    },
    {
      id: "apps",
      label: "Apps",
      ruLabel: "Прилож.",
      icon: "assets/icons/icon_apps.webp",
      code: "04 / 08  •  " + RELEASE.tag,
      title: "Applications",
      ruTitle: "Приложения",
      path: "MUOS/application",
      chips: ["3 Tasks", "No SSH", "1,094 icons"]
    },
    {
      id: "info",
      label: "Info",
      ruLabel: "Инфо",
      icon: "assets/icons/icon_info.webp",
      code: "05 / 08  •  " + RELEASE.tag,
      title: "Information",
      ruTitle: "Информация",
      path: "/opt/muos/device",
      chips: ["muOS 2612", "Wi-Fi • BT", "640×480"]
    },
    {
      id: "config",
      label: "Config",
      ruLabel: "Настройки",
      icon: "assets/icons/icon_config.webp",
      code: "06 / 08  •  " + RELEASE.tag,
      title: "Configuration",
      ruTitle: "Конфигурация",
      path: "/opt/muos/config",
      chips: ["6× RGB", "320×40", "2601-2612"]
    },
    {
      id: "reboot",
      label: "Reboot",
      ruLabel: "Перезагр.",
      icon: "assets/icons/icon_reboot.webp",
      code: "07 / 08  •  " + RELEASE.tag,
      title: "Reboot",
      ruTitle: "Перезагрузка",
      path: "/sbin/reboot",
      chips: ["FS SYNC", "muOS 2612", "640×480"]
    },
    {
      id: "shutdown",
      label: "Shutdown",
      ruLabel: "Выкл.",
      icon: "assets/icons/icon_shutdown.webp",
      code: "08 / 08  •  " + RELEASE.tag,
      title: "Shutdown",
      ruTitle: "Выключение",
      path: "/sbin/poweroff",
      chips: ["FS SYNC", "S5", "muOS 2612"]
    }
  ];

  const I18N = {
    en: {
      meta: {
        title: "NeoRetro for muOS | Dark & Light Themes (82 Platform Cards)",
        description: "Dark and Light themes for muOS 2601 to 2612: cards for all 82 platforms on main (19 in v1.4.0, or 82 with Companion), 1,094 icons, and opaque HUDs."
      },
      a11y: {
        skip: "Skip to main content",
        projectMeta: "Project metadata",
        home: "NeoRetro home",
        primaryNav: "Primary navigation",
        language: "Language",
        theme: "Theme",
        github: "GitHub repository",
        keySpecs: "Key highlights",
        demoSection: "Interactive NeoRetro handheld preview",
        displayMode: "Display mode",
        previewTheme: "Preview theme",
        fullscreenTitle: "Toggle fullscreen (F)",
        screenView: "Screen view",
        accentPalette: "Accent palette",
        volumeRocker: "Top-edge volume rocker",
        volDown: "Volume or HUD Down (-)",
        volUp: "Volume or HUD Up (=)",
        dpadUp: "D-Pad Up",
        dpadDown: "D-Pad Down",
        dpadLeft: "D-Pad Left",
        dpadRight: "D-Pad Right",
        btnMenu: "Menu",
        btnX: "Button X",
        btnY: "Button Y",
        btnA: "Button A",
        btnB: "Button B",
        btnSelect: "Select",
        btnStart: "Start",
        onScreenControls: "On-screen handheld controls",
        hudIndicator: "HUD indicator type",
        exploreModes: "Explore view modes",
        videoShowcase: "Video showcase",
        resTable: "Supported native muOS resolutions",
        installBar: "Archive Manager",
        installTag: "No SSH",
        docLinks: "Documentation links",
        lightboxPreview: "Preview",
        prevImage: "Previous image",
        nextImage: "Next image"
      },
      ecosystemStrip: {
        label: "Playtime tracker",
        linkText: "muos-observer for muOS",
        releaseBadge: RELEASE.tag,
        licenseBadge: "MIT / GPL-3.0",
        resBadge: "5 native resolutions"
      },
      nav: {
        links: { demo: "Demo", explore: "Explore", efficiency: "Video", install: "Install" },
        langOptions: { en: "EN", ru: "RU" },
        themeOptions: { system: "System", light: "Light", dark: "Dark" },
        githubLabel: "GitHub"
      },
      hero: {
        kicker: "muOS 2601.0 Jacaranda, 2606.0 Andromeda, and 2612 Supernova • 5 resolutions",
        headline: "NeoRetro Dark & Light themes for muOS Andromeda and Supernova",
        subhead: "Dark and Light themes for all 5 native muOS screen sizes across 2601.0 Jacaranda, 2606.0 Andromeda, and 2612 Supernova, built for MustardOS (muOS). The standalone .muxthm archives ship all 82 platform folder cards as 119 short ROM folder aliases (v1.4.0: 22 aliases for 19 platforms; next release / main: all 82), 1,094 custom icons, and opaque in-game HUDs with no background scripts. The optional no-SSH Companion packs add matching for arbitrary and long ROM folder names via core.cfg, generic fallback cards, the Explore carousel and Hybrid view, 32-board device art, Day/Night switching, box art framing, and RetroArch themes.",
        facts: ["82 platforms (next release / main)", "1,094 menu icons", "6 accents + stick RGB"],
        ctaPrimary: "Download " + RELEASE.tag,
        ctaSecondary: "Watch video",
        ctaRepo: "View on GitHub",
        buildLabel: "Build and validate all 5 resolutions locally",
        copyButton: "Copy",
        copiedButton: "Copied",
        buildNote: "Builds dist/NeoRetro-Dark.muxthm, dist/NeoRetro-Light.muxthm, dist/NeoRetro-Companion.muxzip, and dist/NeoRetro-Companion-Supernova.muxzip, then runs strict archive and RGB validation."
      },
      demo: {
        eyebrow: "Handheld preview",
        title: "Try NeoRetro menus in your browser",
        subhead: "Browse 8 muOS screens, switch all 6 accent and stick RGB pairs, watch the 21s screensaver, and test the volume bar and 0..9 HUDs. This browser preview walks through menus and overlays without running games.",
        screenLabel: "Screen",
        accentLabel: "Accent & Stick RGB",
        views: {
          chassis: "RG 40XX H",
          screen: "Screen 4:3"
        },
        fullscreenEnter: "Fullscreen",
        fullscreenExit: "Exit",
        screens: {
          list: "Explore List",
          carousel: "Carousel",
          main: "Main Menu",
          collection: "Collections",
          pickles: "Pickles",
          wizard: "Setup & Menu",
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
        hudStepFmt: "step {step}/9 • opaque",
        hint: "D-Pad ▲/▼ browses systems with specs • A opens games • X switches to Carousel • B / Backspace returns to Main Menu • F toggles fullscreen. Menu and HUD preview only.",
        hints: {
          list: "D-Pad ▲/▼ browses systems with specs • A opens games • X switches to Carousel • B / Backspace returns to Main Menu • F toggles fullscreen. Menu and HUD preview only.",
          listGames: "D-Pad ▲/▼ picks a title • ◀/▶ jumps systems • A opens the in-game HUD preview • Y toggles Favorites • X switches Pickles / RetroArch • B / Backspace goes back.",
          carousel: "D-Pad ◀/▶ switches systems • A (or center card) opens that system's games • X switches to Explore List • B / Backspace returns to Main Menu • F toggles fullscreen.",
          carouselGames: "Full Carousel games view • D-Pad ◀/▶ browses covers • A opens the in-game HUD preview • X switches to List • B / Backspace returns to Systems • F toggles fullscreen.",
          main: "Animated main menu loop • D-Pad moves across all 8 tiles • A opens item • Config cycles accents • Vol−/Vol+ shows the compact bar • F toggles fullscreen.",
          collection: "D-Pad ▲/▼ browses collections • A opens games • X (or ◀/▶) cycles 2×2 / 2-Tile / 1-Tile collage • Y toggles a sample set • B / Backspace goes back.",
          pickles: "D-Pad ▲/▼ navigates Pickles Pause • A applies (Resume returns to HUD preview, Content Switch opens Explore) • B / Backspace or M resumes.",
          wizard: "Companion setup demo for the v1.4.0 Task Toolkit menu • D-Pad ▲/▼ picks a row • A selects As in Screenshots / Gentle / Customize or toggles modules • ◀/▶ toggles [ON]/[OFF] in Customize • B / Backspace goes back.",
          hud: "Opaque 0..9 in-game HUDs • Vol−/Vol+ or D-Pad ▲/▼ steps 0..9 • ◀/▶ or X cycles Volume / Brightness / Battery • M or A opens Pickles Pause • B / Backspace returns.",
          screensaver: "Playing the 21s NeoRetro screensaver loop. Press any console button or click the screen to wake (Esc exits fullscreen)."
        }
      },
      exploreModes: {
        eyebrow: "Explore layouts",
        title: "Three Explore layouts you can switch on the handheld",
        subhead: "Standalone .muxthm themes open Content Explorer in Classic List view right away with all 82 official muOS platforms as 119 short ROM folder aliases (v1.4.0: 22 aliases for 19 platforms; next release / main: all 82) across all 5 resolutions. The optional Companion pack still adds matching for arbitrary and long folder names, generic fallback cards, and the Hybrid and Full Carousel views, plus 32-board device art, Day/Night switching, and RetroArch sync.",
        tabs: [
          { id: "list", audience: "Standalone default", label: "Classic List" },
          { id: "hybrid", audience: "Requires Companion", label: "Hybrid Mode" },
          { id: "carousel", audience: "Requires Companion", label: "Full Carousel" }
        ],
        panels: {
          list: {
            audience: "Standalone default",
            tag: "Theme only",
            title: "Dual-column list with a recessed cover stage",
            summary: "Default layout for standalone .muxthm themes with no Companion scripts required. Raw covers of any aspect ratio sit cleanly on a soft borderless recessed stage baked into the wallpaper, no box inside a box.",
            bullets: [
              "Fast scrolling through large ROM folders with 8 to 11 visible rows depending on screen height.",
              "Ships all 82 official muOS platforms as 119 short ROM folder aliases across all 5 resolutions (v1.4.0: 22 aliases for 19 platforms; next release / main: all 82) and omits default.png, so your own .jpg cards for other folders stay visible. Built-in aliases take priority over MUOS/info/catalogue/Folder/box/ on standalone installs until Companion backs them up and retires them, or you delete <theme>/catalogue/Folder/box/.",
              "Switch back anytime from Setup & Menu or Uninstall & Restore."
            ],
            shotsDark: [
              { src: "assets/screens/dark_list.webp", cap: "Classic Dual-Column List (Dark)" }
            ],
            shotsLight: [
              { src: "assets/screens/light_list.webp", cap: "Classic Dual-Column List (Light)" }
            ]
          },
          hybrid: {
            audience: "Requires Companion",
            tag: "Consoles carousel + game list",
            title: "Console carousel with fast game lists inside",
            summary: "Browse consoles horizontally in a 3-slot carousel with release-year badges, then press A to drop into a fast dual-column game list inside each system folder.",
            bullets: [
              "Generates compact side cards and framed center cards with release-year tags for all 82 official muOS platforms.",
              "Matches the carousel backdrop to Light warm paper or Dark soft radial glow automatically.",
              "Tracks only NeoRetro folder markers so your own per-folder settings stay untouched."
            ],
            shotsDark: [
              { src: "assets/screens/dark_carousel.webp", cap: "1. Root Console Carousel" },
              { src: "assets/screens/dark_hybrid.webp", cap: "2. Inside System Fast List" }
            ],
            shotsLight: [
              { src: "assets/screens/light_carousel.webp", cap: "1. Root Console Carousel" },
              { src: "assets/screens/light_list.webp", cap: "2. Inside System Fast List" }
            ]
          },
          carousel: {
            audience: "Requires Companion",
            tag: "Carousel everywhere",
            title: "Horizontal carousel for both consoles and games",
            summary: "Scroll horizontally through systems and scraped box art in the 3-slot carousel while preserving original NES, DOS, GBA, and PlayStation cover proportions.",
            bullets: [
              "Auto-crops pre-framed NeoRetro cards or uses raw covers from Scrappy, Artie, and Boxart Buddy directly.",
              "Softens side cards into the Light or Dark backdrop so the centered cover stands out.",
              "Keeps Dark and Light carousel art in sync whenever you toggle themes."
            ],
            shotsDark: [
              { src: "assets/screens/dark_games_carousel.webp", cap: "Full Carousel Games (Dark)" }
            ],
            shotsLight: [
              { src: "assets/screens/light_games_carousel.webp", cap: "Full Carousel Games (Light)" }
            ]
          }
        }
      },
      efficiency: {
        eyebrow: "On Anbernic RG 40XX H",
        title: "Video loops tuned for H700 software decoding",
        subhead: "Both loops ship in native-resolution MPEG-4 so the handheld plays them smoothly without upscaling or wasting battery on menus.",
        widgetEyebrow: "Video clips",
        bench: {
          launchLabel: "Main menu loop (6s)",
          launchVal: "10 fps",
          launchDelta: "~49 KB MPEG-4",
          saverLabel: "Screensaver (21s)",
          saverVal: "12 fps",
          saverDelta: "7 consoles"
        },
        points: [
          {
            title: "Sized to each screen's native resolution",
            body: "Each archive bundles MPEG-4 clips matched to every supported display so LVGL renders frames 1-to-1 with zero scaling."
          },
          {
            title: "21s screensaver with clean fade-outs and dithering",
            body: "Each of the 7 consoles fades in, holds, and fades out before the next appears so silhouettes never overlap. Stationary 4×4 Bayer dithering removes dark-mode gradient banding."
          },
          {
            title: "Static backgrounds everywhere outside the Main Menu",
            body: "Only the Main Menu plays the 6-second loop (with a static fallback image). Explore, Collections, Config, and Pickles stay static with zero active video decoders."
          }
        ],
        clips: {
          screensaver: "21s Screensaver",
          ambient: "6s Main Menu",
          walkthrough: "60s on RG 40XX H"
        },
        clipCaptions: {
          screensaver: "21-second 7-console screensaver with clean fade-outs and 4×4 Bayer dithering (re-encoded to H.264 for browser playback; the theme ships native MPEG-4 for H700).",
          ambient: "6-second 10 fps Main Menu background loop (~49 KB MPEG-4 on device, with a static fallback frame).",
          walkthrough: "Unedited 60-second recording from an Anbernic RG 40XX H running muOS 2606.0 Andromeda (Dark & Light navigation, Pickles, and overlays)."
        }
      },
      resolutions: {
        eyebrow: "Per-resolution layouts",
        title: "One layout spec across all 5 native muOS resolutions",
        subhead: "Every screen size gets its own margins, tile grid, compact bars, font scale, and HUD overlays so nothing stretches across aspect ratios. Live tested on an Anbernic RG 40XX H (640×480) on muOS 2606.0 Andromeda and 2612 Supernova; the other 4 native layouts were checked on-device via muOS FAQ #48. Off-native screens such as V10 (480×320) and RG Vita Pro (1920×1080) fall back to 640×480 assets.",
        cols: { res: "Resolution", aspect: "Aspect", devices: "Supported muOS handhelds", geometry: "Layout geometry" },
        rows: [
          ["640×480", "4:3", "Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX, RG ARC-D, RG300X, MagicX Zero 28, XU Mini M, BatleXP G350, GKD Pixel 2, GKD Bubble, GCS H36S", "12px margin, 8px gutter, 148×95 tiles, 320×40 bar, 8-row lists"],
          ["720×480", "3:2", "Anbernic RG34XX, RG34XX SP (and RG SP)", "12px margin, 8px gutter, 168×95 tiles, 320×40 bar, 344/344 split"],
          ["720×720", "1:1", "Anbernic RG CubeXX, Powkiddy RGB30", "12px margin, 8px gutter, 168×168 tiles, 360×44 bar, 11-row lists"],
          ["1024×768", "4:3", "TrimUI Brick, Brick Pro, Powkiddy RGB20 Pro", "14px margin, 12px gutter, 240×154 tiles, 512×64 bar, 1.6× HiDPI fonts"],
          ["1280×720", "16:9", "TrimUI Smart Pro, Smart Pro S & Mini-HDMI TV output", "14px margin, 12px gutter, 304×150 tiles, 480×60 bar, 620/620 split"]
        ],
        galleryTitle: "All 5 native resolution layouts",
        scrollHint: "Swipe horizontally to see all columns →"
      },
      captures: {
        eyebrow: "Tested on Anbernic RG 40XX H",
        title: "Screenshots from an RG 40XX H in Dark and Light",
        subhead: "Toggle Light or Dark in the header to compare 640×480 screenshots captured on muOS 2606.0 Andromeda.",
        items: [
          {
            badge: "Carousel",
            title: "Horizontal console carousel",
            desc: "3-slot carousel with a framed center card, release-year badge, and centered title.",
            dark: "assets/screens/dark_carousel.webp",
            light: "assets/screens/light_carousel.webp"
          },
          {
            badge: "320×40 bar",
            title: "Compact menu bar",
            desc: "Centered 320×40 volume and brightness bar instead of the full-width stretched strip.",
            dark: "assets/screens/dark_bar.webp",
            light: "assets/screens/light_bar.webp"
          },
          {
            badge: "Andromeda",
            title: "Native Pickles pause menu",
            desc: "Pickles inherits NeoRetro colors, borders, 1,094 custom icons, fonts, and footer hints automatically.",
            dark: "assets/screens/dark_pickles.webp",
            light: "assets/screens/light_pickles.webp"
          },
          {
            badge: "Opaque HUD",
            title: "Solid in-game HUD overlay",
            desc: "Fully opaque dark plum and warm beige capsules block bright gameplay bleed-through.",
            dark: "assets/screens/dark_hud_gameplay.webp",
            light: "assets/screens/light_hud_gameplay.webp"
          },
          {
            badge: "0% idle CPU",
            title: "Auto collection collages",
            desc: "Background watcher rebuilds 1 to 4 tile collages in about a second whenever you edit a collection.",
            dark: "assets/screens/dark_collection.webp",
            light: "assets/screens/light_collection.webp"
          },
          {
            badge: "Task Toolkit",
            title: "NeoRetro - Setup & Menu",
            desc: "The optional Companion adds three tasks for setup, theme switching and restoring the original settings.",
            dark: "assets/screens/dark_wizard.webp",
            light: "assets/screens/wizard.webp"
          },
          {
            badge: "RetroArch",
            title: "RetroArch Ozone",
            desc: "IBM Plex Sans with handheld-friendly footer scaling, Dracula on Dark, and warm Solarized Light paper.",
            dark: "assets/screens/dark_ra_ozone.webp",
            light: "assets/screens/light_ra_ozone.webp"
          },
          {
            badge: "RetroArch",
            title: "RetroArch XMB",
            desc: "PSP 1.5x handheld scale, crisp monochrome line-art icons, and native-res silk-wave wallpapers.",
            dark: "assets/screens/dark_ra_xmb.webp",
            light: "assets/screens/light_ra_xmb.webp"
          },
          {
            badge: "RetroArch",
            title: "RetroArch RGUI",
            desc: "Split header and cursor accents, 1-tile checker border, extended ASCII, and warm letterpress shadows on Light.",
            dark: "assets/screens/dark_ra_rgui.webp",
            light: "assets/screens/light_ra_rgui.webp"
          }
        ]
      },
      companion: {
        eyebrow: "Optional NeoRetro Companion",
        title: "On-device setup, 82 console cards, and clean uninstall without SSH",
        subhead: "Includes 3 ordered Task Toolkit scripts built on muOS's built-in Python and ImageMagick. The UI follows your muOS language (EN or RU) automatically. Presets are As in Screenshots (Recommended), Gentle (No Global Settings), and Customize…",
        cards: [
          { tag: "3 Task Toolkit scripts", title: "Plain-English handheld setup", body: "Run 1. NeoRetro - Setup & Menu for device artwork and Explore layouts, 2. NeoRetro - Toggle Dark & Light with live progress, or 3. NeoRetro - Uninstall & Restore right on the device." },
          { tag: "82 platforms · 32 boards", title: "100% official console & device art", body: "Recognizes 32 Supernova board IDs (12 dedicated Anbernic and TrimUI renders, shared-shell renders for Brick Pro, Smart Pro S, RG35XX 2024 and OG, NeoRetro emblem fallback; V10 480×320 and RG Vita Pro 1920×1080 fall back to 640×480 assets) and covers all 82 official muOS platforms." },
          { tag: "Safe right-pane cover geometry", title: "Covers sized to the right column", body: "Setup applies the right pane geometry with As in Screenshots, or when you enable the cover geometry module in Customize… (Gentle leaves visual/* untouched). v3 cards render 1:1 inside the right column, and raw covers of any size stay inside it without stretching fullscreen. Legacy 640x480 cards with the cover in the right half are cropped losslessly inside box/ and box_* folders, and every original is backed up first." },
          { tag: "3 RetroArch styles", title: "Opt-in RetroArch theme sync", body: "Matches Ozone, XMB, or RGUI to your NeoRetro Dark or Light palette and accent pair. Keeps your current RetroArch driver by default and never touches core overrides or remaps." },
          { tag: "0% idle CPU · RGB Suite safe", title: "Auto collages & Day/Night switch", body: "Rebuilds 1 to 4 tile collection collages only when folders change and pauses during gameplay. Day/Night switching updates themes, box art, and RetroArch while yielding to RGB Suite in External mode." },
          { tag: "Backup first", title: "One-click reversible uninstall", body: "Every touched file is backed up before any change. Uninstall & Restore stops background tasks, clears managed carousel markers, and puts back your original box art settings and all 33 managed RetroArch keys. Folder cards you replaced stay on the SD card, the previous original stays in the backup folder, and older untracked folder cards may remain." }
        ]
      },
      install: {
        title: "Install on muOS Andromeda or Supernova in 4 steps",
        subhead: "Both .muxthm themes work standalone in Classic List view with all 82 platform folder cards as 119 short ROM folder aliases (v1.4.0: 22 aliases for 19 platforms; next release / main: all 82) and 1,094 custom icons. NeoRetro-Companion-Supernova.muxzip covers 2612 and NeoRetro-Companion.muxzip covers 2601 and 2606 only; both are optional and add matching for arbitrary and long folder names, generic fallback cards, Explore view modes, safe right pane cover geometry, RetroArch themes, and Day/Night switching.",
        steps: [
          { num: "01", title: "Check the muOS version and download", body: "Open Information -> System Details to confirm 2601, 2606, or 2612. Download the .muxthm archives from GitHub Releases, because the Theme Download catalog can lag behind. For Companion, pick NeoRetro-Companion-Supernova.muxzip on 2612 Supernova or NeoRetro-Companion.muxzip on 2601 and 2606 only." },
          { num: "02", title: "Copy archives to ARCHIVE/", body: "Copy the unopened archives straight into SD1/ARCHIVE/ or SD2/ARCHIVE/ with no nested folders. When upgrading to 2612 with Companion, point Configuration -> Storage -> User Hook Scripts at the card that still holds your old MUOS/init/ folder. The As in Screenshots preset enables User Hook Scripts automatically for background tasks; enable Configuration -> General Settings -> Advanced -> User Hook Scripts manually if needed." },
          { num: "03", title: "Install in Archive Manager", body: "Open Applications -> Archive Manager, press A on each archive, wait for Extraction complete, then press B. Pick NeoRetro in Theme Picker: on 2612 open Configuration -> Customisation and press Left/Right to Theme -> Theme Picker, on 2601 and 2606 open Configuration -> Customisation -> Theme Picker." },
          { num: "04", title: "Run Companion setup (optional)", body: "Open Applications -> Task Toolkit -> NeoRetro Tasks -> 1. NeoRetro - Setup & Menu and choose As in Screenshots (Recommended), Gentle (No Global Settings), or Customize…. Run 3. NeoRetro - Uninstall & Restore before deleting NeoRetro or switching permanently to another theme." }
        ],
        dlTitle: "Release downloads",
        dlDarkNote: "(5 res, Dark + Cyan + Amber)",
        dlLightNote: "(5 res, Light + Jade + Cobalt)",
        dlCompNote: "(for 2601 and 2606 only, optional)",
        dlCompSupernovaNote: "(for 2612 Supernova, optional)",
        dlCta: "Open " + RELEASE.tag + " release on GitHub",
        safetyNote: "NeoRetro targets muOS 2601, 2606, and 2612 only, and standalone .muxthm themes never touch RetroArch configs, box art settings, or Pickles. Companion's RetroArch sync is opt-in and keeps your driver and core overrides intact. The safe right pane geometry keeps raw covers inside the right column instead of stretching them fullscreen, legacy 640x480 cards with the cover in the right half are cropped losslessly inside box/ and box_* dirs with atomic backups, and Uninstall & Restore reverts your originals and all 33 managed RetroArch keys."
      },
      faq: {
        title: "Common questions",
        items: [
          { q: "Do I need NeoRetro Companion to use the themes?", a: "No. NeoRetro-Dark.muxthm and NeoRetro-Light.muxthm are standalone muOS themes containing only standard theme assets, 1,094 custom glyphs, and stick RGB configs. They open Content Explorer in Classic List view across all 5 resolutions with 6 accents, compact bars, opaque HUD overlays, and all 82 official platforms as 119 short ROM folder aliases (v1.4.0: 22 aliases for 19 platforms; next release / main: all 82)." },
          { q: "Does NeoRetro cover all systems in muOS, including Neo Geo CD and uncommon consoles?", a: "Yes. Standalone themes ship 119 short ROM folder aliases covering all 82 official muOS platforms (v1.4.0: 22 aliases for 19 platforms; next release / main: all 82), and NeoRetro Companion adds hardware spec cards, matching for arbitrary and long folder names via core.cfg, and a generic fallback card, covering 100% of folder.json including Neo Geo CD, WonderSwan, Virtual Boy, PC-FX, Wii, PICO-8, and ScummVM. Companion has covered all 82 since v1.2.1." },
          { q: "Does NeoRetro theme RetroArch (Ozone, XMB, and RGUI)?", a: "Yes, via the opt-in RetroArch sync in NeoRetro Companion (NeoRetro-Companion-Supernova.muxzip on 2612 or NeoRetro-Companion.muxzip on 2601/2606; Task Toolkit -> NeoRetro Tasks -> 1. NeoRetro - Setup & Menu). It keeps your current menu_driver by default, leaves core overrides and remaps untouched, follows Day/Night switches, and restores the original values of all 33 managed keys on Uninstall & Restore." },
          { q: "Does NeoRetro work on TrimUI Brick (1024×768), RG CubeXX (720×720), RG34XX (720×480), and TrimUI Smart Pro (1280×720)?", a: "Yes. NeoRetro ships separate per-resolution layouts, margins, grid cells, font scales, and 0..9 HUD overlays for all 5 muOS resolutions instead of stretching 4:3 assets. Live hardware testing on an Anbernic RG 40XX H (640×480) covered both muOS 2606.0 Andromeda and 2612 Supernova, and the other 4 resolution layouts were checked on-device via muOS FAQ #48 resolution switching. Off-native screens such as V10 480×320 and RG Vita Pro 1920×1080 fall back to the 640×480 layout." },
          { q: "Does NeoRetro work with Pickles in muOS 2606.0 Andromeda and 2612 Supernova?", a: "Yes. Pickles inherits the active theme automatically for Pause menus, lists, and footers. On 2601.0 Jacaranda and 2606.0 Andromeda, NeoRetro's opaque 0..9 HUD overlays render over Pickles and RetroArch. On 2612 Supernova the firmware no longer reads the theme's in-game volume PNG overlays, so those bars come from the firmware, while Theme Lab still reads the boot, reboot, and shutdown palette JSONs and icons render at native size." },
          { q: "Can I switch between the horizontal Explore carousel and classic game lists?", a: "Yes. Standalone themes default to Classic List view. With NeoRetro Companion installed, open 1. NeoRetro - Setup & Menu in Task Toolkit to pick List, Hybrid (3-slot console carousel on root plus fast game lists inside folders), or Full Carousel. Upgrading from v1.2.0 Hybrid or Full Carousel requires updating both themes and Companion, then re-running Setup & Menu." },
          { q: "Does NeoRetro work with non-English muOS interface languages?", a: "Yes. The upper Main Menu showcase leaves the title area open for muOS's native Weblate translations instead of baking English headings into the background artwork." },
          { q: "Will Companion conflict with RGB Suite, Scrappy, Artie, or Boxart Buddy?", a: "No. Night RGB dimming yields to RGB Suite whenever External mode is active. The safe right pane geometry applies with As in Screenshots, or when you enable the cover geometry module in Customize… (Gentle leaves visual/* untouched): v3 cards render 1:1 inside the right column, and raw covers of any size stay inside it without stretching fullscreen. Legacy 640x480 cards with the cover in the right half are cropped losslessly inside box/ and box_* folders, and Uninstall & Restore puts your originals back." }
        ]
      },
      footer: {
        ecosystemCard: {
          kicker: "Related project",
          title: "muos-observer for muOS",
          body: "Tracks your playtime, sleep battery drain (Battery Lab), and Gaming Wrapped summaries in SQLite, with Home Assistant MQTT, Prometheus, Grafana, and Zabbix exports styled in the same NeoRetro palettes.",
          cta: "Open muos-observer"
        },
        repoTitle: "NeoRetro " + RELEASE.tag,
        repoBody: "Open source under MIT / GPL-3.0. Built with IBM Plex Sans and JetBrains Mono (SIL OFL 1.1) for muOS 2601.0 Jacaranda, 2606.0 Andromeda, and 2612 Supernova.",
        links: {
          github: "GitHub repository",
          release: "Release " + RELEASE.tag,
          readme: "Documentation",
          changelog: "Changelog",
          contributing: "Contributing",
          license: "MIT license"
        },
        bottomNote: "NeoRetro for muOS 2601.0 Jacaranda, 2606.0 Andromeda, and 2612 Supernova. Standalone themes and optional no-SSH Companion packs."
      },
      lightbox: {
        close: "Close"
      }
    },
    ru: {
      meta: {
        title: "NeoRetro для muOS, темная и светлая темы (82 платформы)",
        description: "Темная и светлая темы для muOS 2601-2612: все 82 платформы в main (в\u00a0v1.4.0: 19, либо 82 с\u00a0Companion), 1094 иконки и непрозрачные HUD."
      },
      a11y: {
        skip: "Перейти к основному содержимому",
        projectMeta: "Метаданные проекта",
        home: "На главную NeoRetro",
        primaryNav: "Основная навигация",
        language: "Выбор языка",
        theme: "Оформление сайта",
        github: "Репозиторий на GitHub",
        keySpecs: "Ключевые особенности",
        demoSection: "Интерактивное превью темы NeoRetro на консоли",
        displayMode: "Режим отображения",
        previewTheme: "Тема превью",
        fullscreenTitle: "На весь экран (F)",
        screenView: "Выбор экрана",
        accentPalette: "Палитра акцентов",
        volumeRocker: "Качелька громкости на верхнем торце",
        volDown: "Тише или HUD ниже (-)",
        volUp: "Громче или HUD выше (=)",
        dpadUp: "Крестовина вверх",
        dpadDown: "Крестовина вниз",
        dpadLeft: "Крестовина влево",
        dpadRight: "Крестовина вправо",
        btnMenu: "Кнопка меню",
        btnX: "Кнопка X",
        btnY: "Кнопка Y",
        btnA: "Кнопка A",
        btnB: "Кнопка B",
        btnSelect: "Кнопка Select",
        btnStart: "Кнопка Start",
        onScreenControls: "Экранные кнопки консоли",
        hudIndicator: "Тип HUD-индикатора",
        exploreModes: "Режимы просмотра Explore",
        videoShowcase: "Выбор видеоролика",
        resTable: "Поддерживаемые родные разрешения muOS",
        installBar: "Archive Manager",
        installTag: "Без SSH",
        docLinks: "Ссылки на документацию",
        lightboxPreview: "Просмотр",
        prevImage: "Предыдущий снимок",
        nextImage: "Следующий снимок"
      },
      ecosystemStrip: {
        label: "Трекер времени в\u00a0играх",
        linkText: "muos-observer для muOS",
        releaseBadge: RELEASE.tag,
        licenseBadge: "MIT / GPL-3.0",
        resBadge: "5 разрешений"
      },
      nav: {
        links: { demo: "Демо", explore: "Режимы", efficiency: "Видео", install: "Установка" },
        langOptions: { en: "EN", ru: "RU" },
        themeOptions: { system: "Система", light: "Светлая", dark: "Темная" },
        githubLabel: "GitHub"
      },
      hero: {
        kicker: "muOS 2601.0 Jacaranda, 2606.0 Andromeda и\u00a02612 Supernova, 5 родных разрешений",
        headline: "Темы NeoRetro Dark и\u00a0Light для muOS Andromeda и\u00a0Supernova",
        subhead: "Темная и\u00a0светлая темы для всех 5 родных размеров экрана muOS на 2601.0 Jacaranda, 2606.0 Andromeda и\u00a02612 Supernova, собраны под MustardOS (muOS). Самостоятельные архивы .muxthm дают карточки всех 82 платформ как 119 коротких алиасов ROM-папок (в\u00a0v1.4.0: 22 алиаса на\u00a019 платформ; следующий релиз / main: все 82), 1\u00a0094 свои иконки меню и\u00a0непрозрачные оверлеи поверх игр без фоновых служб. Пакеты Companion без SSH по желанию добавляют подбор любых и длинных имен папок через core.cfg, запасные карточки, карусель Explore, гибридный режим, арт для 32 плат, смену День/Ночь, рамки для обложек и\u00a0оформление RetroArch.",
        facts: ["82\u00a0платформы (следующий релиз / main)", "1\u00a0094 иконки меню", "6 акцентов + RGB стиков"],
        ctaPrimary: "Скачать " + RELEASE.tag,
        ctaSecondary: "Смотреть видео",
        ctaRepo: "Открыть на GitHub",
        buildLabel: "Собрать все 5 разрешений из исходников и\u00a0проверить локально",
        copyButton: "Копировать",
        copiedButton: "Скопировано",
        buildNote: "Команда собирает dist/NeoRetro-Dark.muxthm, dist/NeoRetro-Light.muxthm, dist/NeoRetro-Companion.muxzip и\u00a0dist/NeoRetro-Companion-Supernova.muxzip и\u00a0прогоняет проверку архивов и\u00a0RGB."
      },
      demo: {
        eyebrow: "Интерактивное демо",
        title: "Попробуйте меню NeoRetro прямо в\u00a0браузере",
        subhead: "Внутри 8 экранов консоли: списки и\u00a0карусель, 6 акцентов с\u00a0RGB-подсветкой стиков, 21-секундная заставка, компактная шкала громкости и\u00a0непрозрачные оверлеи 0..9. Это превью меню и\u00a0оверлеев без запуска самих игр.",
        screenLabel: "Экран",
        accentLabel: "Акцент и\u00a0RGB стиков",
        views: {
          chassis: "Корпус",
          screen: "Экран 4:3"
        },
        fullscreenEnter: "На весь экран",
        fullscreenExit: "Выйти",
        screens: {
          list: "Список",
          carousel: "Карусель",
          main: "Меню",
          collection: "Коллекции",
          pickles: "Pickles",
          wizard: "Настройка",
          hud: "HUD в\u00a0игре",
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
        hudStepFmt: "шаг {step}/9 • непрозрачный",
        hint: "▲/▼ листает системы с\u00a0характеристиками • A открывает игры • X переводит в\u00a0карусель • B / Backspace возвращает в\u00a0главное меню • F на весь экран. Превью меню и\u00a0HUD без запуска игр.",
        hints: {
          list: "▲/▼ листает системы с\u00a0характеристиками • A открывает игры • X переводит в\u00a0карусель • B / Backspace возвращает в\u00a0главное меню • F на весь экран. Превью меню и\u00a0HUD без запуска игр.",
          listGames: "▲/▼ выбирает игру • ◀/▶ переключает систему • A открывает превью HUD • Y добавляет в\u00a0«Избранное» • X меняет Pickles и\u00a0RetroArch • B / Backspace назад.",
          carousel: "◀/▶ на крестовине листает консоли • A (или карточка в\u00a0центре) открывает игры • X открывает список • B / Backspace возвращает в\u00a0меню • F на весь экран.",
          carouselGames: "Полная карусель игр • ◀/▶ листает обложки • A открывает превью HUD • X переводит в\u00a0список • B / Backspace возвращает к\u00a0системам • F на весь экран.",
          main: "Живой фон главного меню • крестовина двигает фокус по 8 плиткам • A открывает раздел • Config меняет акцент • Vol−/Vol+ вызывает шкалу • F на весь экран.",
          collection: "▲/▼ листает коллекции • A открывает игры • X (или ◀/▶) меняет сетку коллажа (2×2 / 2 плитки / 1 плитка) • Y добавляет или удаляет подборку • B / Backspace назад.",
          pickles: "▲/▼ листает меню паузы Pickles • A применяет (Resume возвращает к\u00a0HUD, Content Switch открывает Explore) • B / Backspace или M закрывает паузу.",
          wizard: "Демо настройки Companion по\u00a0меню Task Toolkit в\u00a0v1.4.0 • ▲/▼ выбирает пункт • A включает «Как на скриншотах» / «Бережно» / «Выбрать вручную» или модуль • ◀/▶ переключает [ON]/[OFF] в\u00a0«Выбрать вручную» • B / Backspace назад.",
          hud: "Непрозрачные оверлеи 0..9 поверх игры • Vol−/Vol+ или ▲/▼ меняет уровень • ◀/▶ или X переключает громкость, яркость и\u00a0батарею • M или A открывает Pickles • B / Backspace назад.",
          screensaver: "Идет 21-секундная заставка NeoRetro. Нажмите любую кнопку консоли или кликните по экрану, чтобы выйти (Esc закрывает фулскрин)."
        }
      },
      exploreModes: {
        eyebrow: "Режимы Explore",
        title: "Три режима списка игр прямо на консоли",
        subhead: "Самостоятельные темы .muxthm сразу открывают Content Explorer классическим списком и\u00a0уже содержат карточки всех 82 платформ как 119 коротких алиасов ROM-папок (в\u00a0v1.4.0: 22 алиаса на\u00a019 платформ; следующий релиз / main: все 82) для всех 5 разрешений. С\u00a0пакетом Companion можно выбрать список, гибридный режим или полную карусель. Он также добавляет подбор длинных и\u00a0нестандартных имен папок, запасную карточку, арт для 32 плат, смену День/Ночь и\u00a0синхронизацию с\u00a0RetroArch.",
        tabs: [
          { id: "list", audience: "Без Companion", label: "Классический список" },
          { id: "hybrid", audience: "Нужен Companion", label: "Гибрид" },
          { id: "carousel", audience: "Нужен Companion", label: "Полная карусель" }
        ],
        panels: {
          list: {
            audience: "Без Companion",
            tag: "Только тема",
            title: "Двухколоночный список и\u00a0ниша под обложки",
            summary: "Режим по умолчанию для самостоятельных архивов .muxthm, работает без Companion. Обложки любого формата ложатся ровно в\u00a0мягкую нишу без рамок в\u00a0правой части экрана, без рамки внутри рамки.",
            bullets: [
              "Большие библиотеки ROM прокручиваются мгновенно: на экране помещается от 8 до 11 строк.",
              "Внутри 119 коротких алиасов ROM-папок на\u00a0все 82 платформы во\u00a0всех 5 разрешениях (в\u00a0v1.4.0: 22 алиаса на\u00a019 платформ; следующий релиз / main: все 82), а\u00a0default.png намеренно отсутствует, поэтому ваши обложки .jpg в\u00a0других папках видны. Встроенные PNG имеют приоритет над MUOS/info/catalogue/Folder/box/ в\u00a0самостоятельной теме, пока Companion не сделает копию и\u00a0не уберет их, либо пока вы не удалите <theme>/catalogue/Folder/box/.",
              "В\u00a0любой момент можно вернуться сюда через Setup & Menu или Uninstall & Restore."
            ],
            shotsDark: [
              { src: "assets/screens/dark_list.webp", cap: "Классический список (Dark)" }
            ],
            shotsLight: [
              { src: "assets/screens/light_list.webp", cap: "Классический список (Light)" }
            ]
          },
          hybrid: {
            audience: "Нужен Companion",
            tag: "Карусель систем + список игр",
            title: "Карусель консолей и\u00a0быстрый список игр внутри",
            summary: "Листайте консоли по горизонтали на витрине из 3 карточек с\u00a0годом выхода, а\u00a0кнопкой A открывайте быстрый двухколоночный список игр внутри каждой системы.",
            bullets: [
              "Готовит компактные боковые карточки и\u00a0центральную рамку с\u00a0годом выпуска для всех 82 официальных систем muOS.",
              "Автоматически подбирает светлый бумажный фон или мягкое темное свечение под текущую тему.",
              "Трогает только служебные метки NeoRetro и\u00a0не сбивает папки, которые вы настроили вручную."
            ],
            shotsDark: [
              { src: "assets/screens/dark_carousel.webp", cap: "1. Корень: карусель консолей" },
              { src: "assets/screens/dark_hybrid.webp", cap: "2. Внутри системы: быстрый список" }
            ],
            shotsLight: [
              { src: "assets/screens/light_carousel.webp", cap: "1. Корень: карусель консолей" },
              { src: "assets/screens/light_list.webp", cap: "2. Внутри системы: быстрый список" }
            ]
          },
          carousel: {
            audience: "Нужен Companion",
            tag: "Карусель везде",
            title: "Горизонтальная карусель для консолей и\u00a0игр",
            summary: "Листайте в\u00a0одной карусели и\u00a0консоли, и\u00a0игры. Центральная карточка сохраняет родные пропорции коробок NES, DOS, GBA и\u00a0PlayStation.",
            bullets: [
              "Скрипт аккуратно обрезает готовые карточки NeoRetro или берет обычные обложки из Scrappy, Artie и\u00a0Boxart Buddy.",
              "Боковые карточки приглушены, чтобы центральная игра сразу выделялась.",
              "При переключении темной и\u00a0светлой тем графика карусели меняется сама."
            ],
            shotsDark: [
              { src: "assets/screens/dark_games_carousel.webp", cap: "Полная карусель игр (Dark)" }
            ],
            shotsLight: [
              { src: "assets/screens/light_games_carousel.webp", cap: "Полная карусель игр (Light)" }
            ]
          }
        }
      },
      efficiency: {
        eyebrow: "На Anbernic RG 40XX H",
        title: "Анимация настроена под программный декодер H700",
        subhead: "Оба ролика собраны в\u00a0MPEG-4 под родное разрешение экрана, чтобы консоль проигрывала их плавно, без растягивания и\u00a0лишней нагрузки на батарею.",
        widgetEyebrow: "Видеоролики",
        bench: {
          launchLabel: "Фон меню (6с)",
          launchVal: "10 fps",
          launchDelta: "~49 КБ MPEG-4",
          saverLabel: "Заставка (21с)",
          saverVal: "12 fps",
          saverDelta: "7 консолей"
        },
        points: [
          {
            title: "Ролики в\u00a0родном разрешении экрана",
            body: "В\u00a0архиве лежит отдельный ролик под каждый экран, поэтому LVGL выводит кадры 1-в-1 без масштабирования."
          },
          {
            title: "Заставка 21 сек с\u00a0плавным затуханием и\u00a0дизерингом",
            body: "Каждая из 7 консолей появляется, задерживается и\u00a0исчезает до старта следующей, поэтому силуэты не накладываются друг на друга. Стационарный дизеринг 4×4 Bayer убирает полосы на темном фоне."
          },
          {
            title: "Статичный фон везде, кроме главного меню",
            body: "Анимация работает только на главном экране (6-секундный цикл с\u00a0запасным статичным кадром). В\u00a0Explore, коллекциях, настройках и\u00a0Pickles видеодекодер не запускается."
          }
        ],
        clips: {
          screensaver: "Заставка 21с",
          ambient: "Фон меню 6с",
          walkthrough: "60с с\u00a0RG 40XX H"
        },
        clipCaptions: {
          screensaver: "21-секундная галерея из 7 консолей с\u00a0плавными переходами и\u00a0дизерингом 4×4 Bayer. Для браузера ролик пережат в\u00a0H.264, а\u00a0в\u00a0теме лежит MPEG-4 под чип H700.",
          ambient: "6-секундный фоновый цикл 10 fps для главного меню (~49 КБ в\u00a0MPEG-4 на консоли, с\u00a0запасным статичным кадром).",
          walkthrough: "Запись без склеек (60 секунд) с\u00a0реальной Anbernic RG 40XX H на muOS 2606.0 Andromeda: навигация в\u00a0обеих темах, Pickles и\u00a0оверлеи."
        }
      },
      resolutions: {
        eyebrow: "Своя верстка под каждый экран",
        title: "Единая схема верстки под все 5 родных разрешений muOS",
        subhead: "Для каждого разрешения просчитаны свои отступы, сетка плиток, шкала громкости, кегль шрифта и\u00a0HUD-оверлеи. Картинка не растягивается из 4:3. Вживую тема проверена на Anbernic RG 40XX H (640×480) под muOS 2606.0 Andromeda и\u00a02612 Supernova, остальные 4 родных макета проверены на консоли через muOS FAQ #48. Экраны вне 5 родных разрешений (V10 480×320, RG Vita Pro 1920×1080) используют оформление 640×480.",
        cols: { res: "Разрешение", aspect: "Формат", devices: "Поддерживаемые консоли muOS", geometry: "Геометрия" },
        rows: [
          ["640×480", "4:3", "Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX, RG ARC-D, RG300X, MagicX Zero 28, XU Mini M, BatleXP G350, GKD Pixel 2, GKD Bubble, GCS H36S", "Поля 12px, отступ 8px, плитки 148×95, шкала 320×40, 8 строк"],
          ["720×480", "3:2", "Anbernic RG34XX, RG34XX SP (и\u00a0RG SP)", "Поля 12px, отступ 8px, плитки 168×95, шкала 320×40, колонки 344/344"],
          ["720×720", "1:1", "Anbernic RG CubeXX, Powkiddy RGB30", "Поля 12px, отступ 8px, плитки 168×168, шкала 360×44, 11 строк"],
          ["1024×768", "4:3", "TrimUI Brick, Brick Pro, Powkiddy RGB20 Pro", "Поля 14px, отступ 12px, плитки 240×154, шкала 512×64, HiDPI 1.6×"],
          ["1280×720", "16:9", "TrimUI Smart Pro, Smart Pro S и\u00a0вывод по Mini-HDMI на ТВ", "Поля 14px, отступ 12px, плитки 304×150, шкала 480×60, колонки 620/620"]
        ],
        galleryTitle: "Макеты под все 5 родных разрешений",
        scrollHint: "Проведите таблицу вбок, чтобы увидеть все столбцы →"
      },
      captures: {
        eyebrow: "Проверено на Anbernic RG 40XX H",
        title: "Скриншоты с\u00a0RG 40XX H в\u00a0темной и\u00a0светлой темах",
        subhead: "Переключите светлую или темную тему в\u00a0шапке сайта, чтобы увидеть снимки 640×480 с\u00a0muOS 2606.0 Andromeda.",
        items: [
          {
            badge: "Карусель",
            title: "Горизонтальная карусель консолей",
            desc: "Витрина на 3 карточки с\u00a0плашкой разрядности, годом выпуска и\u00a0подписью по центру.",
            dark: "assets/screens/dark_carousel.webp",
            light: "assets/screens/light_carousel.webp"
          },
          {
            badge: "шкала 320×40",
            title: "Компактная шкала в\u00a0меню",
            desc: "Аккуратный виджет громкости и\u00a0яркости по центру экрана вместо полосы на всю ширину.",
            dark: "assets/screens/dark_bar.webp",
            light: "assets/screens/light_bar.webp"
          },
          {
            badge: "Andromeda",
            title: "Меню паузы Pickles",
            desc: "Pickles сам подхватывает панели, рамки, 1\u00a0094 иконки темы, шрифты и\u00a0нижние подсказки.",
            dark: "assets/screens/dark_pickles.webp",
            light: "assets/screens/light_pickles.webp"
          },
          {
            badge: "Непрозрачный HUD",
            title: "Сплошной HUD поверх игры",
            desc: "Темная слива в\u00a0Dark и\u00a0теплый беж с\u00a0тонкой рамкой в\u00a0Light полностью перекрывают яркую игру сзади.",
            dark: "assets/screens/dark_hud_gameplay.webp",
            light: "assets/screens/light_hud_gameplay.webp"
          },
          {
            badge: "0% CPU в\u00a0простое",
            title: "Живые коллажи коллекций",
            desc: "Фоновая служба примерно за секунду пересобирает коллаж из 1–4 обложек, как только меняется коллекция.",
            dark: "assets/screens/dark_collection.webp",
            light: "assets/screens/light_collection.webp"
          },
          {
            badge: "Task Toolkit",
            title: "NeoRetro - Setup & Menu",
            desc: "Необязательный Companion добавляет три задачи для настройки, смены темы и восстановления исходных параметров.",
            dark: "assets/screens/dark_wizard.webp",
            light: "assets/screens/wizard.webp"
          },
          {
            badge: "RetroArch",
            title: "RetroArch Ozone",
            desc: "Шрифт IBM Plex Sans, читаемый футер на компактных экранах, Dracula в\u00a0Dark и\u00a0теплый Solarized Light.",
            dark: "assets/screens/dark_ra_ozone.webp",
            light: "assets/screens/light_ra_ozone.webp"
          },
          {
            badge: "RetroArch",
            title: "RetroArch XMB",
            desc: "Портативный масштаб PSP 1.5x, четкие контурные иконки и\u00a0шелковые обои под все 5 разрешений.",
            dark: "assets/screens/dark_ra_xmb.webp",
            light: "assets/screens/light_ra_xmb.webp"
          },
          {
            badge: "RetroArch",
            title: "RetroArch RGUI",
            desc: "Раздельные акценты заголовка и\u00a0курсора, рамка в\u00a01 тайл, расширенный ASCII и\u00a0мягкая печатная тень в\u00a0Light.",
            dark: "assets/screens/dark_ra_rgui.webp",
            light: "assets/screens/light_ra_rgui.webp"
          }
        ]
      },
      companion: {
        eyebrow: "Дополнительный пакет NeoRetro Companion",
        title: "Настройка на консоли, 82 карточки систем и\u00a0откат без SSH",
        subhead: "Внутри 3 упорядоченных сценария Task Toolkit на встроенном Python и\u00a0ImageMagick. Интерфейс сам переключается на EN или RU по языку muOS. Пресеты: «Как на скриншотах (рекомендуется)», «Бережно (без системных настроек)» или «Выбрать вручную…».",
        cards: [
          { tag: "3 сценария Task Toolkit", title: "Понятная настройка на консоли", body: "Прямо в\u00a0Task Toolkit доступны 1. NeoRetro - Setup & Menu с\u00a0графикой и\u00a0видами Explore, 2. NeoRetro - Toggle Dark & Light с\u00a0пошаговым прогрессом и\u00a03. NeoRetro - Uninstall & Restore." },
          { tag: "82 системы · 32 платы", title: "100% официальных систем и\u00a0арта", body: "Распознает 32 идентификатора плат Supernova (12 отдельных рендеров Anbernic и\u00a0TrimUI, общие корпуса для Brick Pro, Smart Pro S, RG35XX 2024 и\u00a0OG, эмблема NeoRetro как запасной вариант; V10 480×320 и\u00a0RG Vita Pro 1920×1080 используют ассеты 640×480) и\u00a0закрывает все 82 официальные платформы muOS." },
          { tag: "Карточки в\u00a0размер правой панели", title: "Обложки ровно по\u00a0правому столбцу", body: "Геометрия правой панели применяется при выборе «Как на скриншотах» или при включении модуля обложек в «Выбрать вручную…» («Бережно» не трогает visual/*). Карточки v3 рисуются 1-в-1 внутри правого столбца, а\u00a0сырые обложки любого размера остаются в\u00a0правом столбце без растяжки на\u00a0весь экран. Старые полноширинные карточки 640×480 с\u00a0обложкой в\u00a0правой половине режутся без потерь в\u00a0папках box/ и\u00a0box_*, а\u00a0оригиналы сначала уходят в\u00a0резервную копию." },
          { tag: "3 стиля RetroArch", title: "Темы RetroArch по желанию", body: "Красит Ozone, XMB или RGUI в\u00a0текущую палитру Dark или Light и\u00a0акцент. По умолчанию сохраняет ваш движок меню и\u00a0не трогает переопределения ядер и\u00a0ремапы." },
          { tag: "0% CPU · совместимо с RGB Suite", title: "Коллажи и\u00a0смена День/Ночь", body: "Пересобирает коллажи коллекций из 1–4 обложек только при изменениях и\u00a0замирает во\u00a0время игры. Смена День/Ночь переключает тему, обложки и\u00a0RetroArch, уступая RGB Suite в\u00a0режиме External." },
          { tag: "Сначала бэкап", title: "Чистый откат в\u00a0один запуск", body: "Перед любой правкой создается резервная копия. Uninstall & Restore останавливает фоновые задачи, убирает метки карусели и\u00a0возвращает исходные настройки обложек и\u00a0все 33 ключа RetroArch. Карточки папок, которые вы заменили, остаются на\u00a0SD-карте, прежний оригинал лежит в\u00a0папке резервных копий, а\u00a0старые карточки без записи о\u00a0создании могут остаться." }
        ]
      },
      install: {
        title: "Установка на muOS Andromeda или Supernova за 4 шага",
        subhead: "Обе темы .muxthm работают сами по себе и\u00a0открывают Explore списком с\u00a0карточками всех 82 платформ как 119 коротких алиасов ROM-папок (в\u00a0v1.4.0: 22 алиаса на\u00a019 платформ; следующий релиз / main: все 82) и\u00a01\u00a0094 иконками. NeoRetro-Companion-Supernova.muxzip рассчитан на 2612, а\u00a0NeoRetro-Companion.muxzip только на 2601 и 2606; оба по желанию и\u00a0добавляют подбор любых и длинных имен папок, запасные карточки, виды Explore, безопасную геометрию правой панели, темы RetroArch и\u00a0смену День/Ночь.",
        steps: [
          { num: "01", title: "Проверьте версию muOS и скачайте архивы", body: "Откройте Information -> System Details и\u00a0убедитесь, что у вас 2601, 2606 или 2612. Архивы .muxthm берите из GitHub Releases, потому что каталог Theme Download иногда отстает. Для Companion выбирайте NeoRetro-Companion-Supernova.muxzip на 2612 Supernova либо NeoRetro-Companion.muxzip только на 2601 и 2606." },
          { num: "02", title: "Скопируйте архивы в\u00a0ARCHIVE/", body: "Скопируйте архивы без распаковки прямо в\u00a0SD1/ARCHIVE/ или SD2/ARCHIVE/ без вложенных папок. При переходе на 2612 с\u00a0Companion в\u00a0Configuration -> Storage -> User Hook Scripts выберите карту, где лежит ваша старая папка MUOS/init/. Пресет «Как на скриншотах» сам включает User Hook Scripts для фоновых задач; при необходимости включите Configuration -> General Settings -> Advanced -> User Hook Scripts вручную." },
          { num: "03", title: "Установите через Archive Manager", body: "Откройте Applications -> Archive Manager, нажмите A на каждом архиве, дождитесь Extraction complete и\u00a0нажмите B. Затем выберите NeoRetro в\u00a0Theme Picker: на 2612 откройте Configuration -> Customisation и\u00a0кнопками Left/Right дойдите до Theme -> Theme Picker, а\u00a0на 2601 и 2606 откройте Configuration -> Customisation -> Theme Picker." },
          { num: "04", title: "Запустите настройку Companion (по желанию)", body: "Откройте Applications -> Task Toolkit -> NeoRetro Tasks -> 1. NeoRetro - Setup & Menu и\u00a0выберите «Как на скриншотах (рекомендуется)», «Бережно (без системных настроек)» или «Выбрать вручную…». Перед удалением NeoRetro или окончательным переходом на другую тему запустите 3. NeoRetro - Uninstall & Restore." }
        ],
        dlTitle: "Файлы релиза",
        dlDarkNote: "(5 разрешений, Dark + Cyan + Amber)",
        dlLightNote: "(5 разрешений, Light + Jade + Cobalt)",
        dlCompNote: "(только для 2601 и 2606, по желанию)",
        dlCompSupernovaNote: "(для 2612 Supernova, по желанию)",
        dlCta: "Открыть релиз " + RELEASE.tag + " на GitHub",
        safetyNote: "NeoRetro рассчитан только на muOS 2601, 2606 и 2612, а\u00a0основные темы .muxthm вообще не трогают RetroArch, настройки обложек и\u00a0Pickles. Синхронизация RetroArch в\u00a0Companion включается по желанию и\u00a0сохраняет ваш движок и\u00a0настройки ядер. Безопасная геометрия правой панели удерживает обычные обложки внутри правого столбца без растяжки на весь экран, старые полноширинные карточки 640×480 с\u00a0обложкой в\u00a0правой половине режутся без потерь в\u00a0папках box/ и\u00a0box_* с\u00a0атомарными резервными копиями, а\u00a0Uninstall & Restore возвращает исходные файлы и\u00a0все 33 ключа RetroArch."
      },
      faq: {
        title: "Частые вопросы",
        items: [
          { q: "Нужен ли NeoRetro Companion для работы самих тем?", a: "Нет. Архивы NeoRetro-Dark.muxthm и\u00a0NeoRetro-Light.muxthm работают полностью самостоятельно: внутри стандартные файлы тем, 1\u00a0094 иконки меню и\u00a0конфиги подсветки стиков. Они открывают Content Explorer классическим списком во\u00a0всех 5 разрешениях, с\u00a06 акцентами, компактной шкалой, непрозрачными оверлеями и\u00a0карточками всех 82 платформ как 119 коротких алиасов ROM-папок (в\u00a0v1.4.0: 22 алиаса на\u00a019 платформ; следующий релиз / main: все 82)." },
          { q: "Есть ли карточки для всех систем muOS, включая Neo Geo CD и\u00a0редкие консоли?", a: "Да. Самостоятельные темы дают 119 коротких алиасов ROM-папок на\u00a0все 82 официальные платформы (в\u00a0v1.4.0: 22 алиаса на\u00a019 платформ; следующий релиз / main: все 82), а\u00a0NeoRetro Companion добавляет карточки характеристик, подбор любых и длинных имен папок через core.cfg и\u00a0запасную карточку, закрывая 100% каталога folder.json, включая Neo Geo CD, WonderSwan, Virtual Boy, PC-FX, Wii, PICO-8 и\u00a0ScummVM. Companion закрывает все 82 платформы начиная с\u00a0v1.2.1." },
          { q: "Поддерживает ли NeoRetro оформление самого RetroArch (Ozone, XMB и\u00a0RGUI)?", a: "Да, через синхронизацию RetroArch по желанию в\u00a0NeoRetro Companion (NeoRetro-Companion-Supernova.muxzip для 2612 или NeoRetro-Companion.muxzip для 2601/2606; Task Toolkit -> NeoRetro Tasks -> 1. NeoRetro - Setup & Menu). По умолчанию сохраняется ваш текущий menu_driver, переопределения ядер и\u00a0ремапы не трогаются, темы переключаются вместе с\u00a0Днем/Ночью, а\u00a0Uninstall & Restore возвращает исходные значения всех 33 ключей." },
          { q: "Подходит ли NeoRetro для TrimUI Brick (1024×768), RG CubeXX (720×720), RG34XX (720×480) и\u00a0TrimUI Smart Pro (1280×720)?", a: "Да. Для каждого из 5 родных разрешений muOS собраны свои поля, сетки, размеры шрифтов и\u00a0оверлеи 0..9 без растягивания макета 4:3. Вживую тема проверена на\u00a0Anbernic RG 40XX H (640×480) под muOS 2606.0 Andromeda и\u00a02612 Supernova, а\u00a0остальные 4 разрешения проверены на\u00a0консоли переключением экрана по muOS FAQ #48. Экраны вне 5 родных разрешений (V10 480×320, RG Vita Pro 1920×1080) используют оформление 640×480." },
          { q: "Работает ли тема с\u00a0Pickles в\u00a0muOS 2606.0 Andromeda и\u00a02612 Supernova?", a: "Да. Pickles автоматически подхватывает цвета, шрифты, иконки и\u00a0списки активной темы. На 2601.0 Jacaranda и\u00a02606.0 Andromeda непрозрачные оверлеи 0..9 NeoRetro рисуются поверх Pickles и\u00a0RetroArch. В\u00a02612 Supernova прошивка больше не читает PNG-оверлеи громкости из темы, поэтому шкала рисуется самой прошивкой, а\u00a0Theme Lab по-прежнему подхватывает JSON-палитры экранов загрузки, перезагрузки и\u00a0выключения, и\u00a0иконки рисуются в\u00a0исходном размере." },
          { q: "Можно ли переключаться между горизонтальной каруселью Explore и\u00a0обычными списками игр?", a: "Да. Самостоятельные темы по умолчанию открывают список. С\u00a0установленным NeoRetro Companion вид выбирается в\u00a0сценарии 1. NeoRetro - Setup & Menu: список, гибридный режим (карусель консолей в\u00a0корне и\u00a0быстрые списки игр внутри папок) или полная карусель. При обновлении с\u00a0v1.2.0 Hybrid или Full Carousel обновите темы вместе с\u00a0Companion и\u00a0запустите Setup & Menu заново." },
          { q: "Поддерживает ли тема русский и\u00a0другие языки интерфейса muOS?", a: "Да. Верхний баннер главного меню оставляет место под штатные переводы интерфейса muOS из Weblate и\u00a0не запекает английские заголовки в\u00a0фоновую картинку." },
          { q: "Не конфликтует ли Companion с\u00a0RGB Suite, Scrappy, Artie и\u00a0Boxart Buddy?", a: "Нет. Ночное затемнение подсветки уступает RGB Suite в\u00a0режиме External. Безопасная геометрия правой панели применяется при выборе «Как на скриншотах» или при включении модуля обложек в «Выбрать вручную…» («Бережно» не трогает visual/*): карточки v3 рисуются 1-в-1 внутри правого столбца, а\u00a0сырые обложки любого размера остаются в\u00a0правом столбце без растяжки на\u00a0весь экран. Старые полноширинные карточки 640×480 с\u00a0обложкой в\u00a0правой половине режутся без потерь в\u00a0папках box/ и\u00a0box_* с\u00a0атомарными копиями, а\u00a0Uninstall & Restore возвращает прежние значения." }
        ]
      },
      footer: {
        ecosystemCard: {
          kicker: "Соседний проект",
          title: "muos-observer для muOS",
          body: "Считает время в\u00a0играх, разряд батареи во\u00a0сне (Battery Lab) и\u00a0собирает карточки Gaming Wrapped в\u00a0SQLite. Отдает данные в\u00a0Home Assistant по MQTT, Prometheus, Grafana и\u00a0Zabbix в\u00a0тех же палитрах NeoRetro.",
          cta: "Открыть muos-observer"
        },
        repoTitle: "NeoRetro " + RELEASE.tag,
        repoBody: "Открытый код под лицензией MIT / GPL-3.0. Сделано для muOS 2601.0 Jacaranda, 2606.0 Andromeda и\u00a02612 Supernova, со шрифтами IBM Plex Sans и\u00a0JetBrains Mono (SIL OFL 1.1).",
        links: {
          github: "Репозиторий на GitHub",
          release: "Релиз " + RELEASE.tag,
          readme: "Документация (RU)",
          changelog: "История изменений",
          contributing: "Разработчикам",
          license: "Лицензия MIT"
        },
        bottomNote: "NeoRetro для muOS 2601.0 Jacaranda, 2606.0 Andromeda и\u00a02612 Supernova. Самостоятельные темы и\u00a0дополнительные пакеты Companion без SSH."
      },
      lightbox: {
        close: "Закрыть"
      }
    }
  };
  /* __SITE_DATA_END__ */
  const ASSET_BASE = document.documentElement.getAttribute("data-asset-base") === "../" ? "../" : "";
  function assetUrl(p) {
    if (!p || typeof p !== "string") return p;
    if (p.indexOf("assets/") === 0) return ASSET_BASE + p;
    return p;
  }
  function prefersReducedMotion() {
    return Boolean(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }
  let currentLang = document.documentElement.lang === "ru" ? "ru" : "en";
  let showcaseVideoObserver = null;
  let currentThemePref = document.documentElement.getAttribute("data-theme-pref") || "system";
  let currentScreen = "list";
  let lastNonSaverScreen = "list";
  let currentAccent = "primary";
  let currentExploreTab = "list";
  let currentHudKind = "volume";
  let currentVideoClip = "screensaver";
  let demoView = "auto"; // "auto" | "chassis" | "screen"
  let demoViewUserChosen = false;
  let isDemoFullscreen = false;
  let carouselMode = "systems"; // "systems" | "games"
  let carouselAnimDir = 0; // -1 prev, +1 next, 0 none
  let pendingShakeDir = null; // "up" | "down" | "left" | "right" | null
  let mountedScreen = null;
  let mountedTheme = null;
  let mountedSubMode = null;
  let saverHintTimer = null;
  let lightboxItems = [];
  let lightboxIdx = 0;
  let lightboxTriggerEl = null;
  let consoleIdx = 1; // Start on Super Famicom
  let mainIdx = 0; // Start on Content
  let listView = "systems"; // "systems" | "games" | "history"
  let gameIdx = 0;
  let returnContext = { screen: "list", listView: "games", carouselMode: "systems", collView: "root" };
  let activeGame = { sysId: "gba", id: "gba-apo", title: "Apotris v4.0", core: "mGBA", ext: "GBA", year: "2024", genre: "Block Puzzle" };
  let historyIds = ["gba-apo", "doom-p1", "fc-mm", "sfc-sbg", "md-tw", "dos-ot"];
  let collections = [
    { id: "favorites", name: "Favorites", gameIds: ["fc-mm", "gba-apo", "sfc-sbg", "doom-p1"] },
    { id: "16bit", name: "16-Bit Classics", gameIds: ["sfc-sbg", "md-tw", "sfc-dot", "md-cs"] },
    { id: "handheld", name: "Handheld Gems", gameIds: ["gba-apo", "fc-mm", "gba-gbg"] },
    { id: "homebrew", name: "DOS & Homebrew", gameIds: ["dos-ot", "doom-p1", "ps-ol", "doom-p2"] }
  ];
  let collIdx = 0;
  let collView = "root"; // "root" | "items"
  let collItemIdx = 0;
  let collLayoutIdx = 0; // 0 -> 4 tiles (2x2), 1 -> 2 tiles, 2 -> 1 tile
  let picklesIdx = 0;
  let picklesSlot = 1;
  let picklesNetplay = false;
  let picklesCheats = false;
  let picklesScale = "Integer";
  let activeRunner = "Pickles";
  let wizardStep = "profile"; // "profile" | "exploreMode" | "custom"
  let wizardIdx = 0; // Default highlight: As in Screenshots (Recommended)
  let wizardProfile = "As in Screenshots";
  let wizardExplorePref = "list";
  let wizardModules = [
    { id: "dev", name: "Device & Folder Art", on: true },
    { id: "car", name: "Explore Carousel", on: true },
    { id: "ra", name: "RetroArch Theme Sync", on: false },
    { id: "col", name: "Auto Collection Collages", on: false },
    { id: "dn", name: "Day/Night Switcher", on: false }
  ];
  let volStep = 6;
  let volTimer = null;
  let toastTimer = null;

  function findGameById(gameId) {
    for (let i = 0; i < CONSOLES.length; i++) {
      const sys = CONSOLES[i];
      for (let j = 0; j < sys.games.length; j++) {
        if (sys.games[j].id === gameId) {
          return Object.assign({
            sysId: sys.id,
            sysShort: sys.short,
            sysImg: sys.img,
            sysOfficial: sys.official,
            barBg: sys.barBg,
            tagFg: sys.tagFg
          }, sys.games[j]);
        }
      }
    }
    return null;
  }

  function isFavorite(gameId) {
    return collections[0].gameIds.indexOf(gameId) !== -1;
  }

  function toggleFavorite(gameId) {
    const fav = collections[0];
    const idx = fav.gameIds.indexOf(gameId);
    const g = findGameById(gameId);
    const title = g ? g.title : "Title";
    if (idx === -1) {
      fav.gameIds.unshift(gameId);
      showToast(currentLang === "ru" ? ("Добавлено в «Избранное»: " + title) : ("Added to Favorites: " + title));
    } else {
      fav.gameIds.splice(idx, 1);
      showToast(currentLang === "ru" ? ("Убрано из «Избранного»: " + title) : ("Removed from Favorites: " + title));
    }
    renderHandheldScreen(true);
  }

  function launchGame(gameObj, sysObj) {
    returnContext = {
      screen: currentScreen === "hud" || currentScreen === "pickles" ? returnContext.screen : currentScreen,
      listView: listView,
      carouselMode: carouselMode,
      collView: collView
    };
    activeGame = {
      sysId: sysObj.id,
      id: gameObj.id,
      title: gameObj.title,
      core: gameObj.core,
      ext: gameObj.ext || sysObj.short,
      year: gameObj.year,
      genre: gameObj.genre
    };
    const hIdx = historyIds.indexOf(gameObj.id);
    if (hIdx !== -1) historyIds.splice(hIdx, 1);
    historyIds.unshift(gameObj.id);
    if (historyIds.length > 8) historyIds.pop();
    setScreen("hud");
    showToast(activeRunner + " • " + gameObj.title);
  }

  function returnFromGame() {
    const ctx = returnContext || { screen: "list", listView: "games", carouselMode: "systems", collView: "root" };
    if (ctx.screen === "carousel") {
      carouselMode = ctx.carouselMode || "games";
      setScreen("carousel");
    } else if (ctx.screen === "collection") {
      collView = ctx.collView || "items";
      setScreen("collection");
    } else {
      listView = ctx.listView || "games";
      setScreen("list");
    }
  }

  function showToast(msg) {
    const node = document.getElementById("hh-toast");
    if (!node) return;
    node.textContent = msg;
    node.classList.add("is-visible");
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { node.classList.remove("is-visible"); }, 1900);
  }

  function flashHit(btnId) {
    const node = document.getElementById(btnId);
    if (!node) return;
    node.classList.add("is-pressed");
    setTimeout(() => node.classList.remove("is-pressed"), 140);
  }

  const VALID_THEMES = { system: true, light: true, dark: true };
  const VALID_VIEWS = { chassis: true, screen: true };
  const VALID_SCREENS = {
    carousel: true,
    main: true,
    list: true,
    collection: true,
    pickles: true,
    wizard: true,
    hud: true,
    screensaver: true
  };
  const VALID_ACCENTS = { primary: true, cool: true, warm: true };
  const VALID_HUD_KINDS = { volume: true, bright: true, battery: true };
  const VALID_EXPLORE_TABS = { hybrid: true, carousel: true, list: true };
  const VALID_VIDEO_CLIPS = { screensaver: true, ambient: true, walkthrough: true };
  const SVG_NS = "http://www.w3.org/2000/svg";

  function hasOwn(obj, key) {
    return Object.prototype.hasOwnProperty.call(obj, key);
  }

  function appendChildSafe(parent, child) {
    if (child === null || child === undefined || child === false) return;
    if (Array.isArray(child)) {
      for (let i = 0; i < child.length; i++) appendChildSafe(parent, child[i]);
    } else if (child instanceof Node) {
      parent.appendChild(child);
    } else {
      parent.appendChild(document.createTextNode(String(child)));
    }
  }

  function el(tag, attrs) {
    const node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach((k) => {
        const v = attrs[k];
        if (v === null || v === undefined || v === false) return;
        if (k === "className") {
          node.className = v;
        } else if (k === "text") {
          node.textContent = String(v);
        } else if (k === "style" && typeof v === "object") {
          Object.keys(v).forEach((sk) => {
            if (sk.indexOf("--") === 0) node.style.setProperty(sk, v[sk]);
            else node.style[sk] = v[sk];
          });
        } else if (v === true) {
          node.setAttribute(k, "");
        } else {
          const valStr = String(v);
          node.setAttribute(k, (k === "src" || k === "poster") ? assetUrl(valStr) : valStr);
        }
      });
    }
    for (let i = 2; i < arguments.length; i++) {
      appendChildSafe(node, arguments[i]);
    }
    return node;
  }

  function svgEl(tag, attrs) {
    const node = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      Object.keys(attrs).forEach((k) => {
        const v = attrs[k];
        if (v !== null && v !== undefined && v !== false) {
          node.setAttribute(k, String(v));
        }
      });
    }
    for (let i = 2; i < arguments.length; i++) {
      appendChildSafe(node, arguments[i]);
    }
    return node;
  }

  function setAccent(acc) {
    if (!hasOwn(VALID_ACCENTS, acc)) return;
    currentAccent = acc;
    document.querySelectorAll("[data-demo-accent]").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-demo-accent") === acc));
    });
    renderHandheldScreen(false);
  }

  function setDemoView(view, userInitiated) {
    if (!hasOwn(VALID_VIEWS, view) && view !== "auto") return;
    demoView = view;
    if (userInitiated) demoViewUserChosen = true;
    const isNarrow = Boolean(window.matchMedia && window.matchMedia("(max-width: 640px)").matches);
    const effective = view === "auto" ? (isNarrow ? "screen" : "chassis") : view;
    const wrap = document.getElementById("handheld-wrap");
    const shell = document.getElementById("handheld-shell");
    if (wrap) wrap.setAttribute("data-view", view);
    if (shell) shell.setAttribute("data-view", view);
    document.querySelectorAll("[data-demo-view]").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.getAttribute("data-demo-view") === effective));
    });
  }

  function updateFullscreenChrome() {
    const btn = document.getElementById("btn-demo-fullscreen");
    const lbl = document.getElementById("demo-fs-label");
    const kbd = document.getElementById("demo-fs-kbd");
    const demoDict = I18N[currentLang].demo;
    if (btn) btn.setAttribute("aria-pressed", String(isDemoFullscreen));
    if (lbl) lbl.textContent = isDemoFullscreen ? demoDict.fullscreenExit : demoDict.fullscreenEnter;
    if (kbd) kbd.textContent = isDemoFullscreen ? "Esc" : "F";
  }

  function setDemoBackgroundInert(flag) {
    document.querySelectorAll(
      ".skip-link, .ecosystem-strip, .site-header, .site-footer, #main-content > section:not(#top), #top > .container > :not(#live-demo)"
    ).forEach((node) => {
      node.inert = flag;
    });
  }

  function setDemoFullscreen(on) {
    const card = document.getElementById("live-demo");
    const shell = document.getElementById("handheld-shell");
    const fsBtn = document.getElementById("btn-demo-fullscreen");
    if (!card) return;
    const next = Boolean(on);
    if (next === isDemoFullscreen) return;
    isDemoFullscreen = next;
    card.classList.toggle("is-fullscreen", isDemoFullscreen);
    document.body.classList.toggle("demo-fs-lock", isDemoFullscreen);
    setDemoBackgroundInert(isDemoFullscreen);
    updateFullscreenChrome();
    if (isDemoFullscreen) {
      if (shell) shell.focus({ preventScroll: true });
    } else if (fsBtn) {
      fsBtn.focus({ preventScroll: true });
    }
  }

  function resolveTheme(pref) {
    if (pref === "dark" || pref === "light") return pref;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function getResolvedTheme() {
    return document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
  }

  function getNested(obj, path) {
    if (!path || typeof path !== "string") return undefined;
    return path.split(".").reduce((acc, k) => (acc && hasOwn(acc, k) ? acc[k] : undefined), obj);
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

  function syncLangLinks() {
    const rawHash = window.location.hash || "";
    const safeHash = /^#[A-Za-z0-9_-]+$/.test(rawHash) ? rawHash : "";
    const themeQuery = currentThemePref === "light"
      ? "?theme=light"
      : (currentThemePref === "dark" ? "?theme=dark" : "");
    document.querySelectorAll("nav.segmented a[hreflang]").forEach((a) => {
      const lang = a.getAttribute("hreflang");
      const base = lang === "ru" ? "ru/" : (lang === "en" ? "../" : "");
      if (base) a.setAttribute("href", base + themeQuery + safeHash);
    });
  }

  function applyTheme(pref, persist) {
    const safePref = hasOwn(VALID_THEMES, pref) ? pref : "system";
    currentThemePref = safePref;
    const resolved = resolveTheme(safePref);
    document.documentElement.setAttribute("data-theme", resolved);
    document.documentElement.setAttribute("data-theme-pref", safePref);
    document.documentElement.style.colorScheme = resolved;
    const meta = document.getElementById("meta-theme-color");
    if (meta) meta.setAttribute("content", resolved === "dark" ? "#141122" : "#f4ede0");
    document.querySelectorAll("[data-theme-btn]").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.getAttribute("data-theme-btn") === safePref));
    });
    document.querySelectorAll("[data-theme-quick]").forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.getAttribute("data-theme-quick") === resolved));
    });
    if (persist) {
      try { localStorage.setItem("muos-neoretro-theme", safePref); } catch (e) {}
      clearUrlParam("theme");
    }
    syncLangLinks();
    renderHandheldScreen(true);
    renderExploreTab();
    renderShowcaseVideo();
    renderCapturesGrid();
  }

  function hdrBluetoothSvg(color) {
    return svgEl("svg", { "class": "sim-hdr-svg", viewBox: "0 0 64 64", fill: "none", "aria-hidden": "true" },
      svgEl("path", { d: "M26 20L48 42L36 54V10L48 22L26 44", stroke: color, "stroke-width": "4.5", "stroke-linecap": "round", "stroke-linejoin": "round", opacity: "0.5" })
    );
  }

  function hdrWifiSvg(color) {
    return svgEl("svg", { "class": "sim-hdr-svg", viewBox: "0 0 50 64", fill: "none", "aria-hidden": "true" },
      svgEl("path", { d: "M3 26C14 16 32 16 43 26", stroke: color, "stroke-width": "4.2", "stroke-linecap": "round" }),
      svgEl("path", { d: "M10 34.5C17 28 29 28 36 34.5", stroke: color, "stroke-width": "4.2", "stroke-linecap": "round" }),
      svgEl("path", { d: "M16.5 42C20 38.8 26 38.8 29.5 42", stroke: color, "stroke-width": "4.2", "stroke-linecap": "round" }),
      svgEl("circle", { cx: "23", cy: "48.5", r: "3.2", fill: color })
    );
  }

  function hdrBattery80Svg(color) {
    return svgEl("svg", { "class": "sim-hdr-bat", viewBox: "0 0 64 64", fill: "none", "aria-hidden": "true" },
      svgEl("rect", { x: "6", y: "18", width: "46", height: "28", rx: "6", stroke: color, "stroke-width": "4" }),
      svgEl("rect", { x: "54", y: "26", width: "6", height: "12", rx: "2.5", fill: color }),
      svgEl("rect", { x: "12", y: "24", width: "27", height: "16", rx: "2.5", fill: color })
    );
  }

  function ftrCircleSvg(letter, color) {
    const inner = [];
    if (letter === "A") {
      inner.push(svgEl("path", { d: "M14.3 40.8L21.5 22.2L28.7 40.8M16.9 35H26.1", stroke: color, "stroke-width": "3.9", "stroke-linecap": "round", "stroke-linejoin": "round" }));
    } else if (letter === "B") {
      inner.push(
        svgEl("path", { d: "M15.3 22.2V41.8H23.5C26.8 41.8 28.8 39.8 28.8 36.7C28.8 34.2 27.1 32.4 24.3 32C26.5 31.4 27.9 29.7 27.9 27.2C27.9 24.2 25.9 22.2 22.9 22.2H15.3Z", stroke: color, "stroke-width": "3.9", "stroke-linejoin": "round" }),
        svgEl("line", { x1: "15.3", y1: "32", x2: "23.9", y2: "32", stroke: color, "stroke-width": "3.9", "stroke-linecap": "round" })
      );
    } else if (letter === "Y") {
      inner.push(svgEl("path", { d: "M14.3 23.2L21.5 32.6L28.7 23.2M21.5 32.6V41.6", stroke: color, "stroke-width": "3.9", "stroke-linecap": "round", "stroke-linejoin": "round" }));
    } else {
      inner.push(svgEl("path", { d: "M14.3 23.2L28.7 40.8M28.7 23.2L14.3 40.8", stroke: color, "stroke-width": "3.9", "stroke-linecap": "round" }));
    }
    return svgEl("svg", { "class": "sim-ftr-svg", viewBox: "0 0 46 64", fill: "none", "aria-hidden": "true" },
      svgEl("circle", { cx: "21.5", cy: "32", r: "19.5", stroke: color, "stroke-width": "4" }),
      inner
    );
  }

  function ftrMenuPillSvg(color) {
    return svgEl("svg", { "class": "sim-ftr-svg", viewBox: "0 0 54 64", fill: "none", "aria-hidden": "true" },
      svgEl("rect", { x: "3", y: "19", width: "48", height: "26", rx: "13", stroke: color, "stroke-width": "4" }),
      svgEl("path", { d: "M17 27H37M17 32H37M17 37H37", stroke: color, "stroke-width": "3.8", "stroke-linecap": "round" })
    );
  }

  function simHeaderEl(title, isLight) {
    const btCol = isLight ? "#786d84" : "#7c89a6";
    const netCol = isLight ? "#26756a" : "#56d4ca";
    return el("div", { className: "sim-hdr" },
      el("span", { text: "09:20 PM" }),
      el("span", { className: "sim-hdr-title", text: title }),
      el("span", { className: "sim-hdr-right" },
        hdrBluetoothSvg(btCol),
        hdrWifiSvg(netCol),
        el("span", { className: "sim-hdr-pct", text: "82%" }),
        hdrBattery80Svg(netCol)
      )
    );
  }

  function simFooterEl(items, isLight) {
    const mutedNav = isLight ? "#6c6076" : "#aca3ce";
    return el("div", { className: "sim-ftr" },
      items.map((it) => {
        const ico = it.key === "M"
          ? ftrMenuPillSvg(mutedNav)
          : ftrCircleSvg(it.key, it.key === "A" ? "var(--hh-accent)" : mutedNav);
        return el("span", { className: "sim-ftr-item" }, ico, el("span", { text: it.label }));
      })
    );
  }

  function rowFolderSvg() {
    return svgEl("svg", { "class": "sim-row-ico", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", "stroke-width": "2", "stroke-linejoin": "round", "aria-hidden": "true" },
      svgEl("path", { d: "M3 6.5A1.5 1.5 0 0 1 4.5 5H9.2L11 7.2H19.5A1.5 1.5 0 0 1 21 8.7V17.5A1.5 1.5 0 0 1 19.5 19H4.5A1.5 1.5 0 0 1 3 17.5V6.5Z" }),
      svgEl("path", { d: "M3 10H21", "stroke-opacity": "0.55" })
    );
  }

  function rowCartSvg() {
    return svgEl("svg", { "class": "sim-row-ico", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", "stroke-width": "2", "stroke-linejoin": "round", "aria-hidden": "true" },
      svgEl("rect", { x: "4", y: "3.5", width: "16", height: "17", rx: "2" }),
      svgEl("rect", { x: "7", y: "6.5", width: "10", height: "6", rx: "1" }),
      svgEl("path", { d: "M7.5 16H16.5" })
    );
  }

  function rowClockSvg() {
    return svgEl("svg", { "class": "sim-row-ico", viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", "stroke-width": "2", "stroke-linecap": "round", "stroke-linejoin": "round", "aria-hidden": "true" },
      svgEl("circle", { cx: "12", cy: "12", r: "8.5" }),
      svgEl("path", { d: "M12 7.5V12L15.2 14" })
    );
  }

  function picklesIconSvg(id) {
    let shapes;
    if (id === "resume") {
      shapes = [svgEl("polygon", { points: "6,4 20,12 6,20", fill: "currentColor" })];
    } else if (id === "state") {
      shapes = [svgEl("path", { d: "M6 3H18M6 21H18M7 3V6.8L12 12L17 6.8V3M7 21V17.2L12 12L17 17.2V21", stroke: "currentColor", "stroke-width": "2.1", "stroke-linejoin": "round", fill: "none" })];
    } else if (id === "netplay") {
      shapes = [
        svgEl("path", { d: "M12 3L14.2 5.2L17.3 4.8L18.2 7.8L21 9.5L20 12.5L21 15.5L18.2 17.2L17.3 20.2L14.2 19.8L12 22L9.8 19.8L6.7 20.2L5.8 17.2L3 15.5L4 12.5L3 9.5L5.8 7.8L6.7 4.8L9.8 5.2Z", fill: "currentColor" }),
        svgEl("path", { d: "M8.8 13.5A4.2 4.2 0 0 1 15.2 13.5M10.5 15.3A2 2 0 0 1 13.5 15.3", stroke: "var(--hh-foc-bg)", "stroke-width": "1.6", "stroke-linecap": "round", fill: "none" }),
        svgEl("circle", { cx: "12", cy: "17.2", r: "1", fill: "var(--hh-foc-bg)" })
      ];
    } else if (id === "cheats") {
      shapes = [
        svgEl("path", { d: "M12 3C7.2 6.4 5.8 10.6 5.8 14.2A6.2 6.2 0 0 0 18.2 14.2C18.2 10.6 16.8 6.4 12 3Z", fill: "currentColor" }),
        svgEl("path", { d: "M12 8.5V19.5M12 12.5L9.5 10.6M12 15.2L14.6 13.2", stroke: "var(--hh-foc-bg)", "stroke-width": "1.6", "stroke-linecap": "round", fill: "none" })
      ];
    } else if (id === "switch") {
      shapes = [
        svgEl("polygon", { points: "3,12 10.5,7.5 10.5,16.5", fill: "currentColor" }),
        svgEl("polygon", { points: "21,12 13.5,7.5 13.5,16.5", fill: "currentColor" })
      ];
    } else if (id === "settings") {
      shapes = [
        svgEl("rect", { x: "3", y: "5", width: "18", height: "14", rx: "2.4", fill: "currentColor" }),
        svgEl("path", { d: "M6.5 9.5H17.5M6.5 14.5H17.5", stroke: "var(--hh-foc-bg)", "stroke-width": "1.8", "stroke-linecap": "round" }),
        svgEl("circle", { cx: "10.2", cy: "9.5", r: "1.9", fill: "var(--hh-foc-bg)" }),
        svgEl("circle", { cx: "14.4", cy: "14.5", r: "1.9", fill: "var(--hh-foc-bg)" })
      ];
    } else if (id === "restart") {
      shapes = [
        svgEl("rect", { x: "3.5", y: "4.5", width: "17", height: "15", rx: "2.2", fill: "currentColor" }),
        svgEl("path", { d: "M3.5 8.5H20.5", stroke: "var(--hh-foc-bg)", "stroke-width": "1.7" }),
        svgEl("path", { d: "M15 14A3.1 3.1 0 1 1 13.6 11.4", stroke: "var(--hh-foc-bg)", "stroke-width": "1.9", "stroke-linecap": "round", fill: "none" }),
        svgEl("polygon", { points: "15.8,9.8 15.8,13 12.6,12.5", fill: "var(--hh-foc-bg)" })
      ];
    } else {
      shapes = [
        svgEl("circle", { cx: "12", cy: "12", r: "9", fill: "currentColor" }),
        svgEl("path", { d: "M12 10.8V16.4", stroke: "var(--hh-foc-bg)", "stroke-width": "2.2", "stroke-linecap": "round" }),
        svgEl("circle", { cx: "12", cy: "7.6", r: "1.2", fill: "var(--hh-foc-bg)" })
      ];
    }
    return svgEl("svg", { "class": "sim-pickles-ico", viewBox: "0 0 24 24", "aria-hidden": "true" }, shapes);
  }

  function mainMenuMotifSvg(itemId, isLight) {
    const col = isLight ? "rgba(168, 75, 66, 0.085)" : "rgba(226, 121, 150, 0.11)";
    const shapes = [];
    if (itemId === "explore") {
      for (let gx = 200; gx <= 420; gx += 24) {
        shapes.push(svgEl("line", { x1: gx, y1: 6, x2: gx, y2: 147, stroke: col, "stroke-width": "1" }));
      }
      for (let gy = 14; gy <= 146; gy += 24) {
        shapes.push(svgEl("line", { x1: 200, y1: gy, x2: 426, y2: gy, stroke: col, "stroke-width": "1" }));
      }
    } else if (itemId === "collection") {
      const cx = 376, cy = 92, ro = 40, ri = 17;
      const pts = [];
      for (let i = 0; i < 10; i++) {
        const ang = -Math.PI / 2 + i * Math.PI / 5;
        const rad = i % 2 === 0 ? ro : ri;
        pts.push((cx + Math.cos(ang) * rad).toFixed(1) + "," + (cy + Math.sin(ang) * rad).toFixed(1));
      }
      shapes.push(svgEl("polygon", { points: pts.join(" "), fill: "none", stroke: col, "stroke-width": "2" }));
    } else if (itemId === "history") {
      [42, 68, 96].forEach((r) => {
        shapes.push(svgEl("circle", { cx: 398, cy: 126, r: r, fill: "none", stroke: col, "stroke-width": "2" }));
      });
    } else if (itemId === "apps") {
      [52, 70, 88].forEach((y) => {
        shapes.push(svgEl("line", { x1: 282, y1: y, x2: 422, y2: y, stroke: col, "stroke-width": "2" }));
        shapes.push(svgEl("circle", { cx: 282, cy: y, r: 3.5, fill: col }));
      });
    } else if (itemId === "info") {
      const pts = [];
      for (let px = 200; px <= 426; px += 6) {
        const u = (px - 200) / 226;
        const py = 94 - Math.sin(u * Math.PI * 6) * 21;
        pts.push(px + "," + py.toFixed(1));
      }
      shapes.push(svgEl("polyline", { points: pts.join(" "), fill: "none", stroke: col, "stroke-width": "2" }));
    } else if (itemId === "config") {
      [[42, 324], [78, 358], [114, 392]].forEach((pair) => {
        shapes.push(svgEl("line", { x1: 286, y1: pair[0], x2: 420, y2: pair[0], stroke: col, "stroke-width": "2" }));
        shapes.push(svgEl("circle", { cx: pair[1], cy: pair[0], r: 5.5, fill: "none", stroke: col, "stroke-width": "2" }));
      });
    } else if (itemId === "reboot") {
      [36, 62].forEach((r) => {
        shapes.push(svgEl("circle", { cx: 374, cy: 86, r: r, fill: "none", stroke: col, "stroke-width": "2", "stroke-dasharray": "130 48" }));
      });
    } else {
      shapes.push(svgEl("path", { d: "M356 54A46 46 0 1 0 392 54", fill: "none", stroke: col, "stroke-width": "3", "stroke-linecap": "round" }));
      shapes.push(svgEl("line", { x1: 374, y1: 34, x2: 374, y2: 86, stroke: col, "stroke-width": "3", "stroke-linecap": "round" }));
    }
    return svgEl("svg", { "class": "sim-hero-motif", viewBox: "0 0 434 153", preserveAspectRatio: "none", "aria-hidden": "true" }, shapes);
  }

  function renderCoverArtCard(gameObj, modeClass) {
    const cov1 = gameObj.cov1 || "#22183a";
    const cov2 = gameObj.cov2 || "#120d22";
    const covAcc = gameObj.covAcc || "#e27996";
    const topLabel = (gameObj.sysShort || "ROM") + " • " + (gameObj.year || "");
    const subLabel = (gameObj.core || "CORE").toUpperCase() + " • " + (gameObj.ext || gameObj.sysShort || "ROM");
    return el("div", {
      className: "sim-cover-art " + modeClass,
      style: { "--cov-bg1": cov1, "--cov-bg2": cov2, "--cov-accent": covAcc }
    },
      el("div", { className: "sim-cover-band", text: topLabel }),
      el("div", { className: "sim-cover-emblem" },
        el("img", { src: gameObj.sysImg, alt: gameObj.title })
      ),
      el("div", { className: "sim-cover-plate" },
        el("div", { className: "sim-cover-name", text: gameObj.title }),
        el("div", { className: "sim-cover-sub", text: subLabel })
      )
    );
  }

  function bayBracketsSvg(color) {
    return svgEl("svg", { "class": "sim-bay-brackets", viewBox: "0 0 120 120", preserveAspectRatio: "none", fill: "none", "aria-hidden": "true" },
      svgEl("path", { d: "M7 16V7H16M104 7H113V16M7 104V113H16M104 113H113V104", stroke: color, "stroke-width": "1.8", "stroke-linecap": "square" })
    );
  }

  function pedestalBracketsSvg(color) {
    /* Exact 4 solid L-shaped corner brackets from build-companion.py (196x274 pedestal, inset=11, arm=11) */
    return svgEl("svg", { "class": "sim-ped-brackets", viewBox: "0 0 196 274", preserveAspectRatio: "none", fill: "none", "aria-hidden": "true" },
      svgEl("path", { d: "M11 22V11H22M174 11H185V22M11 252V263H22M174 263H185V252", stroke: color, "stroke-width": "2", "stroke-linecap": "square" })
    );
  }

  function barSpeakerSvg(step, color) {
    const level = step === 0 ? 0 : (step <= 3 ? 1 : (step <= 6 ? 2 : 3));
    const parts = [
      svgEl("path", { d: "M10 25H20L33 14V50L20 39H10V25Z", stroke: color, "stroke-width": "4", "stroke-linejoin": "round", fill: color })
    ];
    if (level === 0) {
      parts.push(svgEl("path", { d: "M42 24L54 40M54 24L42 40", stroke: color, "stroke-width": "4.5", "stroke-linecap": "round" }));
    } else {
      if (level >= 1) parts.push(svgEl("path", { d: "M41 25C44.5 28.5 44.5 35.5 41 39", stroke: color, "stroke-width": "4", "stroke-linecap": "round" }));
      if (level >= 2) parts.push(svgEl("path", { d: "M47 19C53 25 53 39 47 45", stroke: color, "stroke-width": "4", "stroke-linecap": "round" }));
      if (level >= 3) parts.push(svgEl("path", { d: "M53 14C60.5 22 60.5 42 53 50", stroke: color, "stroke-width": "4", "stroke-linecap": "round" }));
    }
    return svgEl("svg", { "class": "hh-vol-icon", viewBox: "0 0 64 64", fill: "none", "aria-hidden": "true" }, parts);
  }

  function updateDemoReadout() {
    const readout = document.getElementById("demo-readout");
    if (!readout) return;
    const screens = I18N[currentLang].demo.screens;
    const scrName = screens[currentScreen] || currentScreen;
    let detail = "";
    if (currentScreen === "list") {
      if (listView === "systems") {
        detail = CONSOLES[consoleIdx] ? CONSOLES[consoleIdx].name : "";
      } else if (listView === "history") {
        const items = historyIds.map(findGameById).filter(Boolean);
        detail = (currentLang === "ru" ? "История" : "History") + (items[gameIdx] ? " • " + items[gameIdx].title : "");
      } else {
        const sys = CONSOLES[consoleIdx];
        const g = sys && sys.games[gameIdx];
        detail = (sys ? sys.short : "") + (g ? " • " + g.title : "");
      }
    } else if (currentScreen === "carousel") {
      const sys = CONSOLES[consoleIdx];
      if (carouselMode === "games" && sys && sys.games[gameIdx]) {
        detail = sys.short + " • " + sys.games[gameIdx].title;
      } else if (sys) {
        detail = sys.name;
      }
    } else if (currentScreen === "main") {
      detail = mainItemTitle(MAIN_MENU_ITEMS[mainIdx]);
    } else if (currentScreen === "collection") {
      const c = collections[collIdx];
      detail = c ? c.name : "";
    } else if (currentScreen === "pickles") {
      detail = activeGame ? activeGame.title : "";
    } else if (currentScreen === "wizard") {
      detail = getWizardConfig().title;
    } else if (currentScreen === "hud") {
      const kindLbl = I18N[currentLang].demo.hudKinds[currentHudKind] || currentHudKind;
      detail = kindLbl + " " + volStep + "/9";
    } else if (currentScreen === "screensaver") {
      detail = "21s • 7 consoles";
    }
    readout.textContent = detail ? (scrName + " • " + detail) : scrName;
  }

  function updateDemoHint() {
    const hint = document.getElementById("demo-hint");
    if (hint) {
      const hints = I18N[currentLang].demo.hints;
      if (currentScreen === "carousel" && carouselMode === "games") {
        hint.textContent = hints.carouselGames || hints.carousel;
      } else if (currentScreen === "list" && listView !== "systems") {
        hint.textContent = hints.listGames;
      } else {
        hint.textContent = hints[currentScreen] || I18N[currentLang].demo.hint;
      }
    }
    updateDemoReadout();
  }

  const SHAKE_CLASSES = ["sim-shake-up", "sim-shake-down", "sim-shake-left", "sim-shake-right"];

  function consumeShakeDir() {
    const dir = pendingShakeDir;
    pendingShakeDir = null;
    return dir;
  }

  function inferGridDir(fromIdx, toIdx, cols) {
    if (fromIdx === toIdx) return null;
    const fr = Math.floor(fromIdx / cols);
    const tr = Math.floor(toIdx / cols);
    const fc = fromIdx % cols;
    const tc = toIdx % cols;
    if (tr < fr) return "up";
    if (tr > fr) return "down";
    if (tc < fc) return "left";
    if (tc > fc) return "right";
    return null;
  }

  function playNavShake(container, targetEl, dir) {
    if (prefersReducedMotion()) return;
    if (container) {
      container.querySelectorAll(".sim-shake-up, .sim-shake-down, .sim-shake-left, .sim-shake-right").forEach((n) => {
        n.classList.remove("sim-shake-up", "sim-shake-down", "sim-shake-left", "sim-shake-right");
        n.onanimationend = null;
      });
    }
    if (!targetEl || !dir) return;
    const cls = "sim-shake-" + dir;
    if (SHAKE_CLASSES.indexOf(cls) === -1) return;
    void targetEl.offsetWidth;
    targetEl.classList.add(cls);
    targetEl.onanimationend = () => {
      targetEl.classList.remove(cls);
      targetEl.onanimationend = null;
    };
  }

  function setScreen(scr) {
    if (!hasOwn(VALID_SCREENS, scr)) return;
    if (scr !== "screensaver") {
      lastNonSaverScreen = scr;
    }
    pendingShakeDir = null;
    currentScreen = scr;
    document.querySelectorAll("[data-demo-screen]").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-demo-screen") === scr));
    });
    renderHandheldScreen(true);
  }

  function mainItemTitle(item) {
    return currentLang === "ru" && item.ruTitle ? item.ruTitle : item.title;
  }

  function mainItemLabel(item) {
    return currentLang === "ru" && item.ruLabel ? item.ruLabel : item.label;
  }

  function buildHeroChips(item) {
    return (item.chips || []).map((tag) =>
      el("span", { className: "sim-hero-chip" },
        el("span", { className: "sim-hero-chip-dot", "aria-hidden": "true" }),
        el("span", { text: tag })
      )
    );
  }

  function updateMainMenuInPlace(host, isLight) {
    const item = MAIN_MENU_ITEMS[mainIdx];
    const hdrTitle = host.querySelector(".sim-hdr-title");
    if (hdrTitle) hdrTitle.textContent = currentLang === "ru" ? "Главное меню" : "Main Menu";
    const bayImg = host.querySelector(".sim-hero-bay img");
    if (bayImg) {
      bayImg.setAttribute("src", assetUrl(item.icon));
      bayImg.setAttribute("alt", mainItemTitle(item));
    }
    const infoEl = host.querySelector(".sim-hero-info");
    if (infoEl) {
      const oldMotif = infoEl.querySelector(".sim-hero-motif");
      const newMotif = mainMenuMotifSvg(item.id, isLight);
      if (oldMotif) oldMotif.replaceWith(newMotif);
      else infoEl.prepend(newMotif);
    }
    const codeEl = host.querySelector(".sim-hero-code");
    if (codeEl) codeEl.textContent = item.code;
    const titleEl = host.querySelector(".sim-hero-title");
    if (titleEl) titleEl.textContent = mainItemTitle(item);
    const pathEl = host.querySelector(".sim-hero-path");
    if (pathEl) pathEl.textContent = item.path;
    host.querySelectorAll(".sim-hero-dot").forEach((d, idx) => {
      d.classList.toggle("is-active", idx === mainIdx);
    });
    const chipsWrap = host.querySelector(".sim-hero-chips");
    if (chipsWrap) {
      chipsWrap.replaceChildren.apply(chipsWrap, buildHeroChips(item));
    }
    let focusedTile = null;
    host.querySelectorAll(".sim-tile").forEach((t, idx) => {
      const foc = idx === mainIdx;
      t.classList.toggle("is-focused", foc);
      const it = MAIN_MENU_ITEMS[idx];
      if (it) {
        const lbl = t.querySelector(".sim-tile-lbl");
        const im = t.querySelector("img");
        const txt = mainItemLabel(it);
        if (lbl) lbl.textContent = txt;
        if (im) im.setAttribute("alt", txt);
      }
      if (foc) focusedTile = t;
    });
    const ftrLbl = host.querySelector(".sim-ftr-item > span");
    if (ftrLbl) ftrLbl.textContent = currentLang === "ru" ? "Выбрать" : "Select";
    playNavShake(host.querySelector(".sim-tile-grid"), focusedTile, consumeShakeDir());
  }

  function renderMainMenuScreen(host, isLight, forceMount) {
    const mode = isLight ? "light" : "dark";
    if (!forceMount && mountedScreen === "main" && mountedTheme === mode && host.querySelector(".sim-main-os")) {
      updateMainMenuInPlace(host, isLight);
      return;
    }
    pendingShakeDir = null;

    const item = MAIN_MENU_ITEMS[mainIdx];
    const posterSrc = isLight ? "assets/screens/light_main.webp" : "assets/screens/dark_main.webp";
    const vidSrc = isLight ? "assets/video/muxlaunch_light.mp4" : "assets/video/muxlaunch_dark.mp4";
    let bgMedia;
    if (prefersReducedMotion()) {
      bgMedia = el("img", { className: "sim-main-video", src: posterSrc, alt: "" });
    } else {
      bgMedia = el("video", {
        className: "sim-main-video",
        muted: true,
        loop: true,
        playsinline: true,
        poster: posterSrc
      }, el("source", { src: vidSrc, type: "video/mp4" }));
      bgMedia.muted = true;
    }

    const dots = MAIN_MENU_ITEMS.map((_it, idx) =>
      el("span", { className: "sim-hero-dot" + (idx === mainIdx ? " is-active" : "") })
    );
    const tiles = MAIN_MENU_ITEMS.map((it, idx) => {
      const btn = el("button", {
        type: "button",
        className: "sim-tile" + (idx === mainIdx ? " is-focused" : ""),
        "data-main-idx": String(idx)
      },
        el("img", { src: it.icon, alt: mainItemLabel(it) }),
        el("span", { className: "sim-tile-lbl", text: mainItemLabel(it) })
      );
      btn.addEventListener("click", () => {
        if (idx === mainIdx) {
          activateMainMenuItem();
        } else {
          pendingShakeDir = inferGridDir(mainIdx, idx, 4);
          mainIdx = idx;
          renderHandheldScreen(false);
        }
      });
      btn.addEventListener("dblclick", () => {
        mainIdx = idx;
        activateMainMenuItem();
      });
      return el("div", { className: "sim-tile-slot" }, btn);
    });

    const screen = el("div", { className: "sim-os sim-main-os sim-screen-enter" },
      bgMedia,
      simHeaderEl(currentLang === "ru" ? "Главное меню" : "Main Menu", isLight),
      el("div", { className: "sim-hero-card" },
        el("div", { className: "sim-hero-bay" },
          bayBracketsSvg("var(--hh-banner-accent)"),
          el("img", { src: item.icon, alt: mainItemTitle(item) })
        ),
        el("div", { className: "sim-hero-info" },
          mainMenuMotifSvg(item.id, isLight),
          el("div", { className: "sim-hero-top" },
            el("span", { className: "sim-hero-code", text: item.code }),
            el("span", { className: "sim-hero-dots" }, dots)
          ),
          el("div", { className: "sim-hero-title-row" },
            el("span", { className: "sim-hero-title", text: mainItemTitle(item) })
          ),
          el("div", { className: "sim-hero-rule" }),
          el("div", { className: "sim-hero-path", text: item.path }),
          el("div", { className: "sim-hero-chips" }, buildHeroChips(item))
        )
      ),
      el("div", { className: "sim-tile-grid" }, tiles),
      simFooterEl([{ key: "A", label: currentLang === "ru" ? "Выбрать" : "Select" }], isLight)
    );
    host.replaceChildren(screen);
    if (!prefersReducedMotion() && bgMedia.tagName === "VIDEO") {
      bgMedia.play().catch(() => {});
    }
    mountedScreen = "main";
    mountedTheme = mode;
    mountedSubMode = "main";
  }

  function buildGameCardCol(cur) {
    const barStyle = { "--sys-bar-bg": cur.barBg || "#b55d0a", "--sys-tag-fg": cur.tagFg || "#ebc25e" };
    return el("div", { className: "sim-panel-box sim-card-col", style: barStyle },
      el("div", { className: "sim-card-hdr is-game-sys" }, el("span", { text: cur.sysOfficial })),
      el("div", { className: "sim-card-stage is-game-stage" },
        el("img", { src: cur.sysImg, alt: cur.sysOfficial }),
        el("div", { className: "sim-game-plaque" },
          el("div", { className: "sim-game-plaque-title", text: cur.title }),
          el("div", { className: "sim-game-plaque-meta", text: cur.core.toUpperCase() + "  •  " + (cur.ext || cur.sysShort) })
        )
      ),
      el("div", { className: "sim-card-specs" },
        el("div", { className: "sim-game-footer-title", text: cur.title }),
        el("div", { className: "sim-game-footer-sub", text: cur.year + "  •  " + activeRunner + "  •  " + cur.core + (isFavorite(cur.id) ? "  •  ★" : "") })
      )
    );
  }

  function buildSystemCardCol(cur) {
    return el("div", { className: "sim-panel-box sim-card-col" },
      el("div", { className: "sim-card-hdr" }, el("span", { text: cur.official })),
      el("div", { className: "sim-card-stage" }, el("img", { src: cur.img, alt: cur.official })),
      el("div", { className: "sim-card-specs" },
        el("div", { className: "sim-card-tag", text: cur.code }),
        el("div", { className: "sim-card-line is-primary", text: "CPU: " + cur.cpu }),
        el("div", { className: "sim-card-line", text: "VID: " + cur.vid }),
        el("div", { className: "sim-card-line", text: "SND: " + cur.snd })
      )
    );
  }

  function renderExploreListScreen(host, isLight, forceMount) {
    const mode = isLight ? "light" : "dark";
    const subKey = "list:" + listView + ":" + (listView === "games" ? consoleIdx : "all");

    if (listView === "systems") {
      const cur = CONSOLES[consoleIdx];
      if (!forceMount && mountedScreen === "list" && mountedTheme === mode && mountedSubMode === subKey && host.querySelector(".sim-split")) {
        let focusedRow = null;
        host.querySelectorAll(".sim-list-row").forEach((r, idx) => {
          const foc = idx === consoleIdx;
          r.classList.toggle("is-focused", foc);
          if (foc) focusedRow = r;
        });
        const oldCard = host.querySelector(".sim-card-col");
        if (oldCard) oldCard.replaceWith(buildSystemCardCol(cur));
        playNavShake(host.querySelector(".sim-list-col"), focusedRow, consumeShakeDir());
        return;
      }
      pendingShakeDir = null;

      const rows = CONSOLES.map((sys, idx) => {
        const btn = el("button", {
          type: "button",
          className: "sim-list-row" + (idx === consoleIdx ? " is-focused" : ""),
          "data-sys-idx": String(idx)
        },
          rowFolderSvg(),
          el("span", { className: "sim-row-text", text: sys.name })
        );
        btn.addEventListener("click", () => {
          if (idx === consoleIdx) {
            listView = "games";
            gameIdx = 0;
            renderHandheldScreen(true);
          } else {
            pendingShakeDir = idx > consoleIdx ? "down" : "up";
            consoleIdx = idx;
            renderHandheldScreen(false);
          }
        });
        btn.addEventListener("dblclick", () => {
          consoleIdx = idx;
          listView = "games";
          gameIdx = 0;
          renderHandheldScreen(true);
        });
        return btn;
      });

      host.replaceChildren(
        el("div", { className: "sim-os sim-screen-enter" },
          simHeaderEl("Explore", isLight),
          el("div", { className: "sim-split" },
            el("div", { className: "sim-panel-box sim-list-col" }, rows),
            buildSystemCardCol(cur)
          ),
          simFooterEl([
            { key: "A", label: "Open" },
            { key: "B", label: "Back" },
            { key: "X", label: "Options" },
            { key: "M", label: "More" }
          ], isLight)
        )
      );
      mountedScreen = "list";
      mountedTheme = mode;
      mountedSubMode = subKey;
      return;
    }

    const isHistory = (listView === "history");
    const sys = CONSOLES[consoleIdx];
    const items = isHistory
      ? historyIds.map(findGameById).filter(Boolean)
      : sys.games.map((g) => Object.assign({
          sysId: sys.id,
          sysShort: sys.short,
          sysImg: sys.img,
          sysOfficial: sys.official,
          barBg: sys.barBg,
          tagFg: sys.tagFg
        }, g));
    if (gameIdx >= items.length) gameIdx = Math.max(0, items.length - 1);
    const cur = items[gameIdx];
    const hdrTitle = isHistory ? "History" : sys.short;

    if (!forceMount && mountedScreen === "list" && mountedTheme === mode && mountedSubMode === subKey && host.querySelector(".sim-split")) {
      let focusedRow = null;
      host.querySelectorAll(".sim-list-row").forEach((r, idx) => {
        const foc = idx === gameIdx;
        r.classList.toggle("is-focused", foc);
        if (foc) focusedRow = r;
      });
      const oldCard = host.querySelector(".sim-card-col");
      if (oldCard && cur) oldCard.replaceWith(buildGameCardCol(cur));
      playNavShake(host.querySelector(".sim-list-col"), focusedRow, consumeShakeDir());
      return;
    }
    pendingShakeDir = null;

    const rows = items.map((g, idx) => {
      const btn = el("button", {
        type: "button",
        className: "sim-list-row" + (idx === gameIdx ? " is-focused" : ""),
        "data-game-idx": String(idx)
      },
        isHistory ? rowClockSvg() : rowCartSvg(),
        el("span", { className: "sim-row-text", text: g.title }),
        isFavorite(g.id) ? el("span", { className: "sim-row-star", title: "In Favorites", text: "★" }) : null
      );
      btn.addEventListener("click", () => {
        if (idx === gameIdx) {
          const targetSys = CONSOLES.find((c) => c.id === g.sysId) || sys;
          launchGame(g, targetSys);
        } else {
          pendingShakeDir = idx > gameIdx ? "down" : "up";
          gameIdx = idx;
          renderHandheldScreen(false);
        }
      });
      btn.addEventListener("dblclick", () => {
        gameIdx = idx;
        const targetSys = CONSOLES.find((c) => c.id === g.sysId) || sys;
        launchGame(g, targetSys);
      });
      return btn;
    });

    host.replaceChildren(
      el("div", { className: "sim-os sim-screen-enter" },
        simHeaderEl(hdrTitle, isLight),
        el("div", { className: "sim-split" },
          el("div", { className: "sim-panel-box sim-list-col is-compact-list" }, rows),
          buildGameCardCol(cur)
        ),
        simFooterEl([
          { key: "A", label: "Open" },
          { key: "B", label: "Back" },
          { key: "X", label: "Options" },
          { key: "Y", label: "Collect" },
          { key: "M", label: "More" }
        ], isLight)
      )
    );
    mountedScreen = "list";
    mountedTheme = mode;
    mountedSubMode = subKey;
  }

  function buildCollageCardCol(activeColl, resolvedGames) {
    const layoutCounts = [4, 2, 1];
    const desired = layoutCounts[collLayoutIdx % layoutCounts.length];
    const tileCount = Math.max(1, Math.min(desired, resolvedGames.length || 1));
    const layoutClass = tileCount >= 4 ? "layout-4" : (tileCount >= 2 ? "layout-2" : "layout-1");
    const uniqueSystems = Array.from(new Set(resolvedGames.map((g) => g.sysShort))).join("  •  ") || "EMPTY";
    const countLabel = String(resolvedGames.length).padStart(2, "0") + " GAMES";
    const tiles = resolvedGames.slice(0, tileCount).map((g) => renderCoverArtCard(g, "is-tile"));

    const stageEl = el("div", {
      className: "sim-card-stage sim-collage-stage",
      id: "sim-collage-stage",
      title: "Click or press X to cycle collage layout",
      style: { cursor: "pointer" }
    }, el("div", { className: "sim-collage-grid " + layoutClass }, tiles));
    stageEl.addEventListener("click", () => cycleCollageLayout(1));

    return el("div", { className: "sim-panel-box sim-card-col" },
      el("div", { className: "sim-card-hdr" }, el("span", { text: "COLLECTION  •  " + activeColl.name.toUpperCase() })),
      stageEl,
      el("div", { className: "sim-coll-meta" },
        el("div", { style: { minWidth: "0" } },
          el("div", { className: "sim-coll-title", text: activeColl.name }),
          el("div", { className: "sim-coll-systems", text: uniqueSystems })
        ),
        el("span", { className: "sim-coll-pill", text: countLabel })
      )
    );
  }

  function renderCollectionScreen(host, isLight, forceMount) {
    const mode = isLight ? "light" : "dark";
    if (collIdx >= collections.length) collIdx = Math.max(0, collections.length - 1);
    const activeColl = collections[collIdx];
    const resolvedGames = activeColl.gameIds.map(findGameById).filter(Boolean);

    if (collView === "items") {
      if (collItemIdx >= resolvedGames.length) collItemIdx = Math.max(0, resolvedGames.length - 1);
      const cur = resolvedGames[collItemIdx];
      if (!forceMount && mountedScreen === "collection" && mountedTheme === mode && mountedSubMode === "coll:items" && host.querySelector(".sim-split")) {
        let focusedRow = null;
        host.querySelectorAll(".sim-list-row").forEach((r, idx) => {
          const foc = idx === collItemIdx;
          r.classList.toggle("is-focused", foc);
          if (foc) focusedRow = r;
        });
        const oldCard = host.querySelector(".sim-card-col");
        if (oldCard && cur) oldCard.replaceWith(buildGameCardCol(cur));
        playNavShake(host.querySelector(".sim-list-col"), focusedRow, consumeShakeDir());
        return;
      }
      pendingShakeDir = null;

      const rows = resolvedGames.length
        ? resolvedGames.map((g, idx) => {
            const btn = el("button", {
              type: "button",
              className: "sim-list-row" + (idx === collItemIdx ? " is-focused" : ""),
              "data-citem-idx": String(idx)
            },
              rowCartSvg(),
              el("span", { className: "sim-row-text", text: g.title }),
              el("span", { className: "sim-row-star", text: g.sysShort })
            );
            btn.addEventListener("click", () => {
              if (idx === collItemIdx) {
                const targetSys = CONSOLES.find((c) => c.id === g.sysId) || CONSOLES[0];
                launchGame(g, targetSys);
              } else {
                pendingShakeDir = idx > collItemIdx ? "down" : "up";
                collItemIdx = idx;
                renderHandheldScreen(false);
              }
            });
            return btn;
          })
        : [el("div", { className: "sim-card-line", style: { padding: "2cqw" }, text: "Empty collection. Press Y in Explore to add titles." })];

      host.replaceChildren(
        el("div", { className: "sim-os sim-screen-enter" },
          simHeaderEl(activeColl.name, isLight),
          el("div", { className: "sim-split" },
            el("div", { className: "sim-panel-box sim-list-col is-compact-list" }, rows),
            cur ? buildGameCardCol(cur) : el("div", { className: "sim-panel-box sim-card-col" },
              el("div", { className: "sim-card-hdr" }, el("span", { text: activeColl.name.toUpperCase() })),
              el("div", { className: "sim-card-stage" })
            )
          ),
          simFooterEl([
            { key: "A", label: "Open" },
            { key: "B", label: "Back" },
            { key: "Y", label: "Remove" },
            { key: "M", label: "More" }
          ], isLight)
        )
      );
      mountedScreen = "collection";
      mountedTheme = mode;
      mountedSubMode = "coll:items";
      return;
    }

    if (!forceMount && mountedScreen === "collection" && mountedTheme === mode && mountedSubMode === "coll:root" && host.querySelector(".sim-split")) {
      let focusedRow = null;
      host.querySelectorAll(".sim-list-row").forEach((r, idx) => {
        const foc = idx === collIdx;
        r.classList.toggle("is-focused", foc);
        if (foc) focusedRow = r;
      });
      const oldCard = host.querySelector(".sim-card-col");
      if (oldCard) oldCard.replaceWith(buildCollageCardCol(activeColl, resolvedGames));
      playNavShake(host.querySelector(".sim-list-col"), focusedRow, consumeShakeDir());
      return;
    }
    pendingShakeDir = null;

    const rows = collections.map((c, idx) => {
      const btn = el("button", {
        type: "button",
        className: "sim-list-row" + (idx === collIdx ? " is-focused" : ""),
        "data-coll-idx": String(idx)
      },
        rowFolderSvg(),
        el("span", { className: "sim-row-text", text: c.name + " (" + c.gameIds.length + ")" })
      );
      btn.addEventListener("click", () => {
        if (idx === collIdx) {
          collView = "items";
          collItemIdx = 0;
          renderHandheldScreen(true);
        } else {
          pendingShakeDir = idx > collIdx ? "down" : "up";
          collIdx = idx;
          renderHandheldScreen(false);
        }
      });
      return btn;
    });

    host.replaceChildren(
      el("div", { className: "sim-os" + (mountedScreen !== "collection" ? " sim-screen-enter" : "") },
        simHeaderEl("Collection", isLight),
        el("div", { className: "sim-split" },
          el("div", { className: "sim-panel-box sim-list-col is-compact-list" }, rows),
          buildCollageCardCol(activeColl, resolvedGames)
        ),
        simFooterEl([
          { key: "A", label: "Open" },
          { key: "B", label: "Back" },
          { key: "Y", label: "New" },
          { key: "M", label: "More" }
        ], isLight)
      )
    );
    mountedScreen = "collection";
    mountedTheme = mode;
    mountedSubMode = "coll:root";
  }

  function getPicklesItems() {
    return [
      { id: "resume", label: "Resume" },
      { id: "state", label: "Game State" },
      { id: "netplay", label: "Network Play" },
      { id: "cheats", label: "Cheats" },
      { id: "switch", label: "Content Switch" },
      { id: "settings", label: "Settings" },
      { id: "info", label: "Information" },
      { id: "restart", label: "Restart" }
    ];
  }

  function renderPicklesScreen(host, isLight, forceMount) {
    const mode = isLight ? "light" : "dark";
    if (!forceMount && mountedScreen === "pickles" && mountedTheme === mode && host.querySelector(".sim-pickles-list")) {
      let focusedRow = null;
      host.querySelectorAll(".sim-pickles-row").forEach((r, idx) => {
        const foc = idx === picklesIdx;
        r.classList.toggle("is-focused", foc);
        if (foc) focusedRow = r;
      });
      playNavShake(host.querySelector(".sim-pickles-list"), focusedRow, consumeShakeDir());
      return;
    }
    pendingShakeDir = null;

    const items = getPicklesItems();
    const rows = items.map((it, idx) => {
      const btn = el("button", {
        type: "button",
        className: "sim-pickles-row" + (idx === picklesIdx ? " is-focused" : ""),
        "data-pickles-idx": String(idx)
      },
        picklesIconSvg(it.id),
        el("span", { text: it.label })
      );
      btn.addEventListener("click", () => {
        if (idx === picklesIdx) {
          activatePicklesItem();
        } else {
          pendingShakeDir = idx > picklesIdx ? "down" : "up";
          picklesIdx = idx;
          renderHandheldScreen(false);
        }
      });
      btn.addEventListener("dblclick", () => {
        picklesIdx = idx;
        activatePicklesItem();
      });
      return btn;
    });

    host.replaceChildren(
      el("div", { className: "sim-os sim-pickles-os sim-screen-enter" },
        el("img", { className: "sim-pickles-bg", src: "assets/screens/gameplay_bg.webp", alt: "" }),
        simHeaderEl("Pause", isLight),
        el("div", { className: "sim-pickles-list" }, rows),
        simFooterEl([
          { key: "A", label: "Select" },
          { key: "B", label: "Resume" }
        ], isLight)
      )
    );
    mountedScreen = "pickles";
    mountedTheme = mode;
    mountedSubMode = "pickles";
  }

  function getWizardConfig() {
    const ru = currentLang === "ru";
    if (wizardStep === "exploreMode") {
      const profileName = ru
        ? (wizardProfile === "Gentle" ? "Бережно (без системных настроек)"
            : wizardProfile === "Customize" ? "Выбрать вручную…"
            : "Как на скриншотах (рекомендуется)")
        : wizardProfile;
      return {
        title: ru ? "Режим просмотра Explore" : "NeoRetro Explore View Mode",
        sub: ru
          ? "Профиль: " + profileName + ". Выберите, как Explore показывает консоли и игры:"
          : "Profile: " + wizardProfile + ". Pick how Explore displays consoles and games:",
        opts: ru
          ? [
              { id: "list", label: "Список (классические две панели)" },
              { id: "hybrid", label: "Гибрид (карусель консолей + список игр)" },
              { id: "carousel", label: "Полная карусель (консоли + игры)" },
              { id: "back", label: "← Назад к настройке" }
            ]
          : [
              { id: "list", label: "List (Classic Dual-Pane)" },
              { id: "hybrid", label: "Hybrid (Consoles Carousel + Games List)" },
              { id: "carousel", label: "Full Carousel (Consoles + Games)" },
              { id: "back", label: "← Back to Setup" }
            ]
      };
    }
    if (wizardStep === "custom") {
      const moduleNames = {
        dev: ru ? "Графика устройств и\u00a0папок" : "Device & Folder Art",
        car: ru ? "Карусель Explore" : "Explore Carousel",
        ra: ru ? "Синхронизация тем RetroArch" : "RetroArch Theme Sync",
        col: ru ? "Коллажи коллекций" : "Auto Collection Collages",
        dn: ru ? "Смена День/Ночь" : "Day/Night Switcher"
      };
      return {
        title: ru ? "Настройка модулей NeoRetro" : "Customize Setup Modules",
        sub: ru
          ? "Нажмите A или ◀/▶, чтобы переключить модули для RG 40XX H:"
          : "Press A or ◀/▶ to toggle modules for RG 40XX H:",
        isCustom: true,
        opts: wizardModules.map((m) => ({ id: m.id, label: moduleNames[m.id], on: m.on })).concat([
          { id: "continue", label: ru ? "Применить выбранные модули →" : "Apply Selected Modules →" }
        ])
      };
    }
    return {
      title: "NeoRetro - Setup & Menu",
      sub: ru
        ? "Обнаружено устройство ANBERNIC RG 40XX H (640x480). Выберите пресет настройки (запустите снова в любой момент):"
        : "Detected ANBERNIC RG 40XX H (640x480). Choose a setup preset (re-run anytime to change):",
      opts: ru
        ? [
            { id: "screenshots", label: "Как на скриншотах (рекомендуется)" },
            { id: "gentle", label: "Бережно (без системных настроек)" },
            { id: "custom", label: "Выбрать вручную…" },
            { id: "cancel", label: "Выход" }
          ]
        : [
            { id: "screenshots", label: "As in Screenshots (Recommended)" },
            { id: "gentle", label: "Gentle (No Global Settings)" },
            { id: "custom", label: "Customize…" },
            { id: "cancel", label: "Exit" }
          ]
    };
  }

  function renderWizardScreen(host, isLight, forceMount) {
    const mode = isLight ? "light" : "dark";
    const ru = currentLang === "ru";
    const subKey = "wiz:" + wizardStep;
    const cfg = getWizardConfig();
    if (wizardIdx >= cfg.opts.length) wizardIdx = cfg.opts.length - 1;

    if (!forceMount && mountedScreen === "wizard" && mountedTheme === mode && mountedSubMode === subKey && host.querySelector(".sim-wiz-modal")) {
      let focusedOpt = null;
      host.querySelectorAll(".sim-wiz-opt").forEach((b, idx) => {
        const foc = idx === wizardIdx;
        b.classList.toggle("is-focused", foc);
        if (foc) focusedOpt = b;
      });
      playNavShake(host.querySelector(".sim-wiz-opts"), focusedOpt, consumeShakeDir());
      return;
    }
    pendingShakeDir = null;

    const mutedNav = isLight ? "#6c6076" : "#aca3ce";
    const opts = cfg.opts.map((opt, idx) => {
      const foc = idx === wizardIdx ? " is-focused" : "";
      let btn;
      if (cfg.isCustom && opt.id !== "continue") {
        btn = el("button", {
          type: "button",
          className: "sim-wiz-opt is-custom" + foc,
          "data-wiz-idx": String(idx)
        },
          el("span", { text: opt.label }),
          el("span", { className: "sim-wiz-badge", text: opt.on ? (ru ? "ВКЛ" : "ON") : (ru ? "ВЫКЛ" : "OFF") })
        );
      } else {
        btn = el("button", {
          type: "button",
          className: "sim-wiz-opt" + foc,
          "data-wiz-idx": String(idx),
          text: opt.label
        });
      }
      btn.addEventListener("click", () => {
        wizardIdx = idx;
        activateWizardOption();
      });
      return btn;
    });

    const toolkitRows = [
      ["1. NeoRetro - Setup & Menu", true],
      ["2. NeoRetro - Toggle Dark & Light", false],
      ["3. NeoRetro - Uninstall & Restore", false]
    ].map((row) =>
      el("div", { className: "sim-list-row" + (row[1] ? " is-focused" : "") },
        rowFolderSvg(),
        el("span", { className: "sim-row-text", text: row[0] })
      )
    );

    host.replaceChildren(
      el("div", { className: "sim-os" + (mountedScreen !== "wizard" ? " sim-screen-enter" : "") },
        el("div", { className: "sim-wiz-backdrop" },
          simHeaderEl("Task Toolkit", isLight),
          el("div", { className: "sim-split" },
            el("div", { className: "sim-panel-box sim-list-col is-compact-list" }, toolkitRows),
            el("div", { className: "sim-panel-box sim-card-col" },
              el("div", { className: "sim-card-hdr" }, el("span", { text: "NEORETRO COMPANION" })),
              el("div", { className: "sim-card-stage" }, el("img", { src: "assets/icons/icon_apps.webp", alt: "" }))
            )
          )
        ),
        el("div", { className: "sim-wiz-layer" },
          el("div", { className: "sim-wiz-modal" },
            el("div", { className: "sim-wiz-title", text: cfg.title }),
            el("div", { className: "sim-wiz-rule" }),
            el("div", { className: "sim-wiz-sub", text: cfg.sub }),
            el("div", { className: "sim-wiz-rule" }),
            el("div", { className: "sim-wiz-opts" }, opts),
            el("div", { className: "sim-wiz-rule" }),
            el("div", { className: "sim-wiz-ftr" },
              el("span", { className: "sim-ftr-item" }, ftrCircleSvg("A", "var(--hh-accent)"), el("span", { text: cfg.isCustom ? (ru ? "Перекл." : "Toggle") : (ru ? "Выбрать" : "Select") })),
              el("span", { className: "sim-ftr-item" }, ftrCircleSvg("B", mutedNav), el("span", { text: wizardStep === "profile" ? (ru ? "Выход" : "Cancel") : (ru ? "Назад" : "Back") }))
            )
          )
        )
      )
    );
    mountedScreen = "wizard";
    mountedTheme = mode;
    mountedSubMode = subKey;
  }

  function renderCarouselScreen(host, isLight) {
    const mode = isLight ? "light" : "dark";
    const bracketCol = isLight ? "rgba(168, 75, 66, 0.78)" : "rgba(226, 121, 150, 0.74)";
    const animClass = carouselAnimDir > 0 ? " anim-next" : (carouselAnimDir < 0 ? " anim-prev" : "");
    carouselAnimDir = 0;

    let hdrTitle = "Explore";
    let prevNode, centerNode, nextNode, centerLabel, tagText;

    if (carouselMode === "games") {
      const sys = CONSOLES[consoleIdx];
      const games = sys.games.map((g) => Object.assign({
        sysId: sys.id,
        sysShort: sys.short,
        sysImg: sys.img,
        sysOfficial: sys.official
      }, g));
      if (gameIdx >= games.length) gameIdx = 0;
      const n = games.length;
      const prevG = games[(gameIdx - 1 + n) % n];
      const curG = games[gameIdx];
      const nextG = games[(gameIdx + 1) % n];
      hdrTitle = sys.short + " Games";
      tagText = sys.short + "  •  " + curG.year;
      centerLabel = curG.title;

      prevNode = el("button", { type: "button", className: "sim-neighbor", "data-step": "-1", "aria-label": prevG.title },
        renderCoverArtCard(prevG, "is-neighbor")
      );
      prevNode.addEventListener("click", () => {
        carouselAnimDir = -1;
        gameIdx = (gameIdx - 1 + n) % n;
        renderHandheldScreen(false);
      });

      nextNode = el("button", { type: "button", className: "sim-neighbor", "data-step": "1", "aria-label": nextG.title },
        renderCoverArtCard(nextG, "is-neighbor")
      );
      nextNode.addEventListener("click", () => {
        carouselAnimDir = 1;
        gameIdx = (gameIdx + 1) % n;
        renderHandheldScreen(false);
      });

      centerNode = el("button", {
        type: "button",
        className: "sim-pedestal",
        id: "sim-pedestal-btn",
        "aria-label": (currentLang === "ru" ? "Открыть превью HUD для " : "Preview HUD for ") + curG.title
      },
        pedestalBracketsSvg(bracketCol),
        el("span", { className: "sim-ped-tag", text: tagText }),
        renderCoverArtCard(curG, "is-carousel")
      );
      centerNode.addEventListener("click", () => handleInput("a"));
    } else {
      const n = CONSOLES.length;
      const prev = CONSOLES[(consoleIdx - 1 + n) % n];
      const cur = CONSOLES[consoleIdx];
      const next = CONSOLES[(consoleIdx + 1) % n];
      tagText = cur.tag;
      centerLabel = cur.name;

      prevNode = el("button", { type: "button", className: "sim-neighbor", "data-step": "-1", "aria-label": prev.name },
        el("img", { src: prev.img, alt: prev.name })
      );
      prevNode.addEventListener("click", () => {
        carouselAnimDir = -1;
        consoleIdx = (consoleIdx - 1 + n) % n;
        renderHandheldScreen(false);
      });

      nextNode = el("button", { type: "button", className: "sim-neighbor", "data-step": "1", "aria-label": next.name },
        el("img", { src: next.img, alt: next.name })
      );
      nextNode.addEventListener("click", () => {
        carouselAnimDir = 1;
        consoleIdx = (consoleIdx + 1) % n;
        renderHandheldScreen(false);
      });

      centerNode = el("button", {
        type: "button",
        className: "sim-pedestal",
        id: "sim-pedestal-btn",
        "aria-label": (currentLang === "ru" ? "Открыть " : "Open ") + cur.name
      },
        pedestalBracketsSvg(bracketCol),
        el("span", { className: "sim-ped-tag", text: tagText }),
        el("img", { src: cur.img, alt: cur.name })
      );
      centerNode.addEventListener("click", () => handleInput("a"));
    }

    host.replaceChildren(
      el("div", { className: "sim-carousel" + (mountedScreen !== "carousel" ? " sim-screen-enter" : "") },
        simHeaderEl(hdrTitle, isLight),
        el("div", { className: "sim-stage" + animClass }, prevNode, centerNode, nextNode),
        el("div", { className: "sim-label", text: centerLabel }),
        simFooterEl([
          { key: "A", label: "Open" },
          { key: "B", label: "Back" },
          { key: "X", label: "Options" },
          { key: "M", label: "More" }
        ], isLight)
      )
    );
    mountedScreen = "carousel";
    mountedTheme = mode;
    mountedSubMode = "carousel:" + carouselMode;
  }

  function renderHandheldScreen(forceMount) {
    const host = document.getElementById("hh-screen");
    const shell = document.getElementById("handheld-shell");
    const hudBar = document.getElementById("hud-subbar");
    const volOverlay = document.getElementById("hh-vol-overlay");
    if (!host || !shell) return;
    const focusWasInsideScreen = Boolean(document.activeElement && host.contains(document.activeElement));
    const restoreFocusIfLost = () => {
      if (focusWasInsideScreen && (!document.activeElement || !host.contains(document.activeElement))) {
        shell.focus({ preventScroll: true });
      }
    };
    shell.setAttribute("data-accent", currentAccent);
    const mode = getResolvedTheme();
    const isLight = (mode === "light");
    const shouldMount = Boolean(forceMount) || mountedScreen !== currentScreen || mountedTheme !== mode;

    if (hudBar) hudBar.hidden = (currentScreen !== "hud");
    if (volOverlay && (currentScreen === "hud" || currentScreen === "screensaver")) {
      volOverlay.classList.remove("is-visible");
    }
    if (currentScreen !== "screensaver" && saverHintTimer) {
      clearTimeout(saverHintTimer);
      saverHintTimer = null;
    }

    if (currentScreen === "carousel") {
      renderCarouselScreen(host, isLight);
      restoreFocusIfLost();
      updateDemoHint();
      return;
    }

    if (currentScreen === "main") {
      renderMainMenuScreen(host, isLight, shouldMount);
      restoreFocusIfLost();
      updateDemoHint();
      return;
    }

    if (currentScreen === "list") {
      renderExploreListScreen(host, isLight, shouldMount);
      restoreFocusIfLost();
      updateDemoHint();
      return;
    }

    if (currentScreen === "collection") {
      renderCollectionScreen(host, isLight, shouldMount);
      restoreFocusIfLost();
      updateDemoHint();
      return;
    }

    if (currentScreen === "pickles") {
      renderPicklesScreen(host, isLight, shouldMount);
      restoreFocusIfLost();
      updateDemoHint();
      return;
    }

    if (currentScreen === "wizard") {
      renderWizardScreen(host, isLight, shouldMount);
      restoreFocusIfLost();
      updateDemoHint();
      return;
    }

    if (currentScreen === "hud") {
      const safeKind = currentHudKind === "bright" ? "bright" : (currentHudKind === "battery" ? "battery" : "volume");
      const safeStep = Math.max(0, Math.min(9, Math.floor(Number(volStep) || 0)));
      const spriteSrc = "assets/hud/" + mode + "/" + safeKind + "_" + safeStep + ".png";
      const kindLabel = I18N[currentLang].demo.hudKinds[safeKind] || safeKind;
      const spriteAlt = currentLang === "ru"
        ? ("Непрозрачный оверлей NeoRetro: " + kindLabel + ", шаг " + safeStep + " из 9")
        : ("NeoRetro opaque " + kindLabel + " overlay, step " + safeStep + " of 9");
      const existingSprite = host.querySelector(".hh-hud-sprite");
      if (!shouldMount && existingSprite) {
        existingSprite.setAttribute("src", assetUrl(spriteSrc));
        existingSprite.setAttribute("alt", spriteAlt);
      } else {
        host.replaceChildren(
          el("img", { className: "hh-real-shot", src: "assets/screens/gameplay_bg.webp", alt: currentLang === "ru" ? "Фон ретро-игры" : "Retro gameplay backdrop" }),
          el("img", { className: "hh-hud-sprite", src: spriteSrc, alt: spriteAlt })
        );
      }
      mountedScreen = "hud";
      mountedTheme = mode;
      mountedSubMode = "hud";
      const ro = document.getElementById("hud-step-readout");
      if (ro) {
        ro.textContent = I18N[currentLang].demo.hudStepFmt.replace("{step}", String(safeStep));
      }
      document.querySelectorAll("[data-hud-kind]").forEach((b) => {
        b.setAttribute("aria-pressed", String(b.getAttribute("data-hud-kind") === safeKind));
      });
      restoreFocusIfLost();
      updateDemoHint();
      return;
    }

    if (currentScreen === "screensaver") {
      const vidSrc = mode === "dark" ? "assets/video/screensaver_dark.mp4" : "assets/video/screensaver_light.mp4";
      const posterSrc = mode === "dark" ? "assets/screens/dark_carousel.webp" : "assets/screens/light_carousel.webp";
      const wakeLabel = currentLang === "ru" ? "Нажмите любую кнопку" : "Press any button to wake";
      if (!shouldMount && host.querySelector("#sim-saver-wake")) {
        const hintNode = host.querySelector(".sim-screensaver-hint");
        if (hintNode) hintNode.textContent = wakeLabel;
        updateDemoHint();
        return;
      }
      let mediaNode;
      if (prefersReducedMotion()) {
        mediaNode = el("img", {
          className: "hh-real-shot",
          src: posterSrc,
          alt: currentLang === "ru" ? "Статичный кадр заставки NeoRetro" : "NeoRetro screensaver still frame"
        });
      } else {
        mediaNode = el("video", { className: "hh-real-video", muted: true, loop: true, playsinline: true, poster: posterSrc },
          el("source", { src: vidSrc, type: "video/mp4" })
        );
        mediaNode.muted = true;
      }
      const hintEl = el("span", { className: "sim-screensaver-hint", text: wakeLabel });
      const wakeEl = el("div", { className: "sim-screensaver-wrap sim-screen-enter", id: "sim-saver-wake" },
        mediaNode,
        hintEl
      );
      wakeEl.addEventListener("click", () => setScreen(lastNonSaverScreen || "list"));
      host.replaceChildren(wakeEl);
      if (!prefersReducedMotion() && mediaNode.tagName === "VIDEO") {
        mediaNode.play().catch(() => {});
      }
      if (saverHintTimer) clearTimeout(saverHintTimer);
      saverHintTimer = setTimeout(() => { hintEl.classList.add("is-quiet"); }, 2400);
      mountedScreen = "screensaver";
      mountedTheme = mode;
      mountedSubMode = "screensaver";
      restoreFocusIfLost();
      updateDemoHint();
    }
  }

  function activateMainMenuItem() {
    const id = MAIN_MENU_ITEMS[mainIdx].id;
    if (id === "explore") {
      if (wizardExplorePref === "list") {
        listView = "systems";
        setScreen("list");
      } else {
        carouselMode = "systems";
        setScreen("carousel");
      }
    } else if (id === "collection") {
      collView = "root";
      setScreen("collection");
    } else if (id === "history") {
      listView = "history";
      gameIdx = 0;
      setScreen("list");
    } else if (id === "apps") {
      wizardStep = "profile";
      wizardIdx = 0;
      setScreen("wizard");
    } else if (id === "info") {
      showToast("RG 40XX H • muOS 2606.0 • 640×480");
    } else if (id === "config") {
      cycleAccent();
    } else if (id === "reboot") {
      showToast(currentLang === "ru" ? "Фронтенд muOS перезагружен" : "muOS Frontend reloaded");
    } else if (id === "shutdown") {
      setScreen("screensaver");
    }
  }

  function cycleAccent() {
    const order = ["primary", "cool", "warm"];
    const next = order[(order.indexOf(currentAccent) + 1) % order.length];
    const names = getResolvedTheme() === "light"
      ? { primary: "Terracotta", cool: "Jade", warm: "Cobalt" }
      : { primary: "Rose", cool: "Cyan", warm: "Amber" };
    setAccent(next);
    showToast((currentLang === "ru" ? "Акцент: " : "Accent: ") + names[next]);
  }

  function cycleCollageLayout(delta) {
    collLayoutIdx = (collLayoutIdx + delta + 3) % 3;
    const labels = ["2×2 Grid", "2-Tile Split", "1-Tile Hero"];
    renderHandheldScreen(false);
    showToast((currentLang === "ru" ? "Коллаж: " : "Collage: ") + labels[collLayoutIdx]);
  }

  function activatePicklesItem() {
    const items = getPicklesItems();
    const id = items[picklesIdx].id;
    if (id === "resume") {
      setScreen("hud");
      showToast((currentLang === "ru" ? "Игра продолжена: " : "Resumed: ") + activeGame.title);
    } else if (id === "state") {
      showToast((currentLang === "ru" ? "Сохранено • Слот " : "State Saved • Slot ") + picklesSlot);
    } else if (id === "netplay") {
      picklesNetplay = !picklesNetplay;
      showToast("Netplay: " + (picklesNetplay ? "Local Host Ready" : "Off"));
    } else if (id === "cheats") {
      picklesCheats = !picklesCheats;
      showToast("Cheats: " + (picklesCheats ? "1 Enabled" : "0 Active"));
    } else if (id === "switch") {
      listView = "games";
      setScreen("list");
    } else if (id === "settings") {
      picklesScale = picklesScale === "Integer" ? "4:3 Aspect" : "Integer";
      showToast("Scale: " + picklesScale);
    } else if (id === "info") {
      showToast(activeGame.title + " • " + activeGame.core + " • 60.0 FPS");
    } else if (id === "restart") {
      volStep = 6;
      setScreen("hud");
      showToast(currentLang === "ru" ? "Игра перезапущена" : "Game restarted");
    }
  }

  function activateWizardOption() {
    const cfg = getWizardConfig();
    const opt = cfg.opts[wizardIdx];
    if (!opt) return;
    if (wizardStep === "profile") {
      if (opt.id === "cancel") {
        setScreen("main");
        return;
      }
      if (opt.id === "custom") {
        wizardProfile = "Customize";
        wizardStep = "custom";
        wizardIdx = 0;
        renderHandheldScreen(true);
        return;
      }
      wizardProfile = opt.id === "gentle" ? "Gentle" : "As in Screenshots";
      wizardStep = "exploreMode";
      wizardIdx = opt.id === "gentle" ? 0 : 1;
      renderHandheldScreen(true);
      return;
    }
    if (wizardStep === "custom") {
      if (opt.id === "continue") {
        const carMod = wizardModules.find((m) => m.id === "car");
        if (carMod && !carMod.on) {
          wizardExplorePref = "list";
          listView = "systems";
          setScreen("list");
          showToast(currentLang === "ru" ? "Применено: Выбрать вручную + Классический список" : "Customize + Classic List applied");
          return;
        }
        wizardStep = "exploreMode";
        wizardIdx = 1;
        renderHandheldScreen(true);
      } else {
        const mod = wizardModules.find((m) => m.id === opt.id);
        if (mod) {
          mod.on = !mod.on;
          renderHandheldScreen(true);
        }
      }
      return;
    }
    if (wizardStep === "exploreMode") {
      if (opt.id === "back") {
        wizardStep = "profile";
        wizardIdx = 0;
        renderHandheldScreen(true);
        return;
      }
      wizardExplorePref = opt.id;
      const ru = currentLang === "ru";
      const modeName = opt.id === "hybrid" ? "Hybrid" : (opt.id === "carousel" ? "Full Carousel" : "Classic List");
      if (opt.id === "list") {
        listView = "systems";

        setScreen("list");
      } else {
        carouselMode = "systems";
        setScreen("carousel");
      }
      if (ru) {
        const profileName = wizardProfile === "Gentle" ? "Бережно (без системных настроек)"
          : wizardProfile === "Customize" ? "Выбрать вручную…"
          : "Как на скриншотах (рекомендуется)";
        const modeRu = opt.id === "hybrid" ? "Гибрид" : (opt.id === "carousel" ? "Полная карусель" : "Классический список");
        showToast("Применено: " + profileName + " + " + modeRu);
      } else {
        showToast(wizardProfile + " + " + modeName + " applied");
      }
    }
  }

  function stepHudKind(delta) {
    const kinds = ["volume", "bright", "battery"];
    currentHudKind = kinds[(kinds.indexOf(currentHudKind) + delta + kinds.length) % kinds.length];
    renderHandheldScreen(false);
  }

  function handleInput(action) {
    if (currentScreen === "screensaver") {
      setScreen(lastNonSaverScreen || "list");
      return;
    }

    if (action === "se") {
      collView = "root";
      setScreen("collection");
      return;
    }
    if (action === "st") {
      if (currentScreen === "hud") {
        setScreen("pickles");
      } else {
        wizardStep = "profile";
        wizardIdx = 0;
        setScreen("wizard");
      }
      return;
    }
    if (action === "m") {
      if (currentScreen === "hud") {
        setScreen("pickles");
      } else if (currentScreen === "pickles") {
        setScreen("hud");
      } else if (currentScreen === "main") {
        if (wizardExplorePref === "list") {
          listView = "systems";
          setScreen("list");
        } else {
          carouselMode = "systems";
          setScreen("carousel");
        }
      } else {
        setScreen("main");
      }
      return;
    }

    if (currentScreen === "carousel") {
      if (carouselMode === "games") {
        const sys = CONSOLES[consoleIdx];
        const n = sys.games.length;
        if (action === "left") {
          carouselAnimDir = -1;
          gameIdx = (gameIdx - 1 + n) % n;
          renderHandheldScreen(false);
        } else if (action === "right") {
          carouselAnimDir = 1;
          gameIdx = (gameIdx + 1) % n;
          renderHandheldScreen(false);
        } else if (action === "a") {
          launchGame(sys.games[gameIdx], sys);
        } else if (action === "b") {
          carouselMode = "systems";
          renderHandheldScreen(true);
        } else if (action === "x") {
          listView = "games";
          setScreen("list");
        } else if (action === "y") {
          toggleFavorite(sys.games[gameIdx].id);
        }
        return;
      }

      if (action === "left") {
        carouselAnimDir = -1;
        consoleIdx = (consoleIdx - 1 + CONSOLES.length) % CONSOLES.length;
        renderHandheldScreen(false);
      } else if (action === "right") {
        carouselAnimDir = 1;
        consoleIdx = (consoleIdx + 1) % CONSOLES.length;
        renderHandheldScreen(false);
      } else if (action === "up" || action === "down") {
        showToast(currentLang === "ru" ? "Листайте ◀ / ▶ • открыть на A" : "Use ◀ / ▶ to browse • A to open");
      } else if (action === "a") {
        gameIdx = 0;
        if (wizardExplorePref === "carousel") {
          carouselMode = "games";
          renderHandheldScreen(true);
        } else {
          listView = "games";
          setScreen("list");
        }
      } else if (action === "b") {
        setScreen("main");
      } else if (action === "x") {
        listView = "systems";
        setScreen("list");
      } else if (action === "y") {
        setScreen("screensaver");
      }
      return;
    }

    if (currentScreen === "main") {
      if (action === "left") {
        pendingShakeDir = "left";
        mainIdx = (mainIdx - 1 + MAIN_MENU_ITEMS.length) % MAIN_MENU_ITEMS.length;
        renderHandheldScreen(false);
      } else if (action === "right") {
        pendingShakeDir = "right";
        mainIdx = (mainIdx + 1) % MAIN_MENU_ITEMS.length;
        renderHandheldScreen(false);
      } else if (action === "up" || action === "down") {
        pendingShakeDir = action;
        mainIdx = (mainIdx + 4) % MAIN_MENU_ITEMS.length;
        renderHandheldScreen(false);
      } else if (action === "a") {
        activateMainMenuItem();
      } else if (action === "b") {
        if (wizardExplorePref === "list") {
          listView = "systems";
          setScreen("list");
        } else {
          carouselMode = "systems";
          setScreen("carousel");
        }
      } else if (action === "x") {
        if (MAIN_MENU_ITEMS[mainIdx].id === "config") {
          applyTheme(getResolvedTheme() === "dark" ? "light" : "dark", true);
        } else {
          cycleAccent();
        }
      } else if (action === "y") {
        setScreen("screensaver");
      }
      return;
    }

    if (currentScreen === "list") {
      if (listView === "systems") {
        if (action === "up") {
          pendingShakeDir = "up";
          consoleIdx = (consoleIdx - 1 + CONSOLES.length) % CONSOLES.length;
          renderHandheldScreen(false);
        } else if (action === "down") {
          pendingShakeDir = "down";
          consoleIdx = (consoleIdx + 1) % CONSOLES.length;
          renderHandheldScreen(false);
        } else if (action === "left") {
          pendingShakeDir = "up";
          consoleIdx = (consoleIdx - 4 + CONSOLES.length) % CONSOLES.length;
          renderHandheldScreen(false);
        } else if (action === "right") {
          pendingShakeDir = "down";
          consoleIdx = (consoleIdx + 4) % CONSOLES.length;
          renderHandheldScreen(false);
        } else if (action === "a") {
          listView = "games";
          gameIdx = 0;
          renderHandheldScreen(true);
        } else if (action === "b") {
          setScreen("main");
        } else if (action === "x") {
          carouselMode = "systems";
          setScreen("carousel");
        } else if (action === "y") {
          collView = "root";
          setScreen("collection");
        }
      } else {
        const isHistory = (listView === "history");
        const sys = CONSOLES[consoleIdx];
        const items = isHistory ? historyIds.map(findGameById).filter(Boolean) : sys.games;
        if (!items.length) return;
        if (action === "up") {
          pendingShakeDir = "up";
          gameIdx = (gameIdx - 1 + items.length) % items.length;
          renderHandheldScreen(false);
        } else if (action === "down") {
          pendingShakeDir = "down";
          gameIdx = (gameIdx + 1) % items.length;
          renderHandheldScreen(false);
        } else if (action === "left" && !isHistory) {
          consoleIdx = (consoleIdx - 1 + CONSOLES.length) % CONSOLES.length;
          gameIdx = 0;
          renderHandheldScreen(true);
        } else if (action === "right" && !isHistory) {
          consoleIdx = (consoleIdx + 1) % CONSOLES.length;
          gameIdx = 0;
          renderHandheldScreen(true);
        } else if (action === "a") {
          const g = items[gameIdx];
          const targetSys = CONSOLES.find((c) => c.id === (g.sysId || sys.id)) || sys;
          launchGame(g, targetSys);
        } else if (action === "b") {
          if (isHistory) {
            listView = "systems";
            setScreen("main");
          } else if (wizardExplorePref === "hybrid") {
            carouselMode = "systems";
            setScreen("carousel");
          } else {
            listView = "systems";
            renderHandheldScreen(true);
          }
        } else if (action === "x") {
          activeRunner = activeRunner === "Pickles" ? "RetroArch" : "Pickles";
          renderHandheldScreen(false);
          showToast((currentLang === "ru" ? "Запуск через: " : "Runner: ") + activeRunner);
        } else if (action === "y") {
          toggleFavorite(items[gameIdx].id);
        }
      }
      return;
    }

    if (currentScreen === "collection") {
      if (collView === "root") {
        if (action === "up") {
          pendingShakeDir = "up";
          collIdx = (collIdx - 1 + collections.length) % collections.length;
          renderHandheldScreen(false);
        } else if (action === "down") {
          pendingShakeDir = "down";
          collIdx = (collIdx + 1) % collections.length;
          renderHandheldScreen(false);
        } else if (action === "left") {
          cycleCollageLayout(-1);
        } else if (action === "right" || action === "x") {
          cycleCollageLayout(1);
        } else if (action === "a") {
          collView = "items";
          collItemIdx = 0;
          renderHandheldScreen(true);
        } else if (action === "b") {
          setScreen("main");
        } else if (action === "y") {
          const existing = collections.findIndex((c) => c.id === "weekend");
          if (existing === -1) {
            collections.push({ id: "weekend", name: "Weekend Picks", gameIds: ["fc-alwa", "gba-cel", "md-xc", "n64-jam"] });
            collIdx = collections.length - 1;
            renderHandheldScreen(true);
            showToast(currentLang === "ru" ? "Добавлена коллекция Weekend Picks" : "Added Weekend Picks collection");
          } else {
            collections.splice(existing, 1);
            collIdx = Math.min(collIdx, collections.length - 1);
            renderHandheldScreen(true);
            showToast(currentLang === "ru" ? "Удалена коллекция Weekend Picks" : "Removed Weekend Picks");
          }
        }
      } else {
        const activeColl = collections[collIdx];
        const items = activeColl.gameIds.map(findGameById).filter(Boolean);
        if (action === "up" && items.length) {
          pendingShakeDir = "up";
          collItemIdx = (collItemIdx - 1 + items.length) % items.length;
          renderHandheldScreen(false);
        } else if (action === "down" && items.length) {
          pendingShakeDir = "down";
          collItemIdx = (collItemIdx + 1) % items.length;
          renderHandheldScreen(false);
        } else if (action === "a" && items[collItemIdx]) {
          const g = items[collItemIdx];
          const targetSys = CONSOLES.find((c) => c.id === g.sysId) || CONSOLES[0];
          launchGame(g, targetSys);
        } else if (action === "b") {
          collView = "root";
          renderHandheldScreen(true);
        } else if (action === "y" && items[collItemIdx]) {
          const removed = items[collItemIdx];
          activeColl.gameIds.splice(collItemIdx, 1);
          renderHandheldScreen(true);
          showToast((currentLang === "ru" ? "Убрано: " : "Removed: ") + removed.title);
        }
      }
      return;
    }

    if (currentScreen === "pickles") {
      const items = getPicklesItems();
      if (action === "up") {
        pendingShakeDir = "up";
        picklesIdx = (picklesIdx - 1 + items.length) % items.length;
        renderHandheldScreen(false);
      } else if (action === "down") {
        pendingShakeDir = "down";
        picklesIdx = (picklesIdx + 1) % items.length;
        renderHandheldScreen(false);
      } else if (action === "left" || action === "right") {
        const curId = items[picklesIdx].id;
        if (curId === "state") {
          picklesSlot = ((picklesSlot - 1 + (action === "right" ? 1 : -1) + 4) % 4) + 1;
          showToast((currentLang === "ru" ? "Слот сохранения: " : "Save Slot: ") + picklesSlot);
        } else if (curId === "netplay" || curId === "cheats" || curId === "settings") {
          activatePicklesItem();
        }
      } else if (action === "a") {
        activatePicklesItem();
      } else if (action === "b") {
        setScreen("hud");
      } else if (action === "x") {
        showToast((currentLang === "ru" ? "Быстрое сохранение • Слот " : "Quick Saved • Slot ") + picklesSlot);
      } else if (action === "y") {
        showToast((currentLang === "ru" ? "Загружено • Слот " : "Loaded State • Slot ") + picklesSlot);
      }
      return;
    }

    if (currentScreen === "wizard") {
      const cfg = getWizardConfig();
      if (action === "up") {
        pendingShakeDir = "up";
        wizardIdx = (wizardIdx - 1 + cfg.opts.length) % cfg.opts.length;
        renderHandheldScreen(false);
      } else if (action === "down") {
        pendingShakeDir = "down";
        wizardIdx = (wizardIdx + 1) % cfg.opts.length;
        renderHandheldScreen(false);
      } else if ((action === "left" || action === "right") && wizardStep === "custom") {
        const opt = cfg.opts[wizardIdx];
        if (opt && opt.id !== "continue") activateWizardOption();
      } else if (action === "a") {
        activateWizardOption();
      } else if (action === "b") {
        if (wizardStep === "profile") {
          setScreen("main");
        } else {
          wizardStep = "profile";
          wizardIdx = 0;
          renderHandheldScreen(true);
        }
      }
      return;
    }

    if (currentScreen === "hud") {
      if (action === "up") {
        triggerVolume(1);
      } else if (action === "down") {
        triggerVolume(-1);
      } else if (action === "left") {
        stepHudKind(-1);
      } else if (action === "right" || action === "x") {
        stepHudKind(1);
      } else if (action === "a") {
        setScreen("pickles");
      } else if (action === "b") {
        returnFromGame();
      } else if (action === "y") {
        setScreen("screensaver");
      }
    }
  }

  function triggerVolume(delta) {
    if (currentScreen === "screensaver") {
      setScreen(lastNonSaverScreen || "list");
    }
    volStep = Math.max(0, Math.min(9, volStep + delta));
    if (currentScreen === "hud") {
      renderHandheldScreen(false);
      return;
    }
    const ov = document.getElementById("hh-vol-overlay");
    if (!ov) return;
    const pct = Math.round((volStep / 9) * 100);
    const iconCol = getResolvedTheme() === "light" ? "#241d2e" : "#f6f1e6";
    const fillEl = ov.querySelector(".hh-vol-fill");
    const iconEl = ov.querySelector(".hh-vol-icon");
    if (fillEl && iconEl && ov.classList.contains("is-visible")) {
      iconEl.replaceWith(barSpeakerSvg(volStep, iconCol));
      fillEl.style.width = pct + "%";
    } else {
      ov.replaceChildren(
        barSpeakerSvg(volStep, iconCol),
        el("div", { className: "hh-vol-track" },
          el("div", { className: "hh-vol-fill", style: { width: pct + "%" } })
        )
      );
      ov.classList.add("is-visible");
    }
    if (volTimer) clearTimeout(volTimer);
    volTimer = setTimeout(() => { ov.classList.remove("is-visible"); }, 1900);
  }

  function zoomBadgeSvg() {
    return el("span", { className: "zoom-badge", "aria-hidden": "true" },
      svgEl("svg", { "class": "icon-14", viewBox: "0 0 16 16", fill: "none", stroke: "currentColor", "stroke-width": "1.8", "stroke-linecap": "square" },
        svgEl("path", { d: "M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4" })
      )
    );
  }

  function setBackgroundInert(flag) {
    document.querySelectorAll(".ecosystem-strip, .site-header, #main-content, .site-footer").forEach((node) => {
      node.inert = flag;
    });
  }

  function renderLightbox() {
    const slot = document.getElementById("lightbox-img-slot");
    const title = document.getElementById("lightbox-title");
    const counter = document.getElementById("lightbox-counter");
    const caption = document.getElementById("lightbox-caption");
    const prevBtn = document.getElementById("lightbox-prev");
    const nextBtn = document.getElementById("lightbox-next");
    if (!lightboxItems.length || !slot) return;
    const item = lightboxItems[lightboxIdx];
    slot.replaceChildren(el("img", {
      id: "lightbox-img",
      src: item.src,
      alt: item.title || item.caption || ""
    }));
    if (title) title.textContent = item.title || "";
    if (caption) caption.textContent = item.caption || item.title || "";
    const multi = lightboxItems.length > 1;
    if (counter) {
      counter.textContent = multi ? ((lightboxIdx + 1) + " / " + lightboxItems.length) : "";
      counter.hidden = !multi;
    }
    if (prevBtn) prevBtn.hidden = !multi;
    if (nextBtn) nextBtn.hidden = !multi;
  }

  function openLightbox(items, idx, triggerEl) {
    const box = document.getElementById("img-lightbox");
    const closeBtn = document.getElementById("lightbox-close");
    if (!box || !items || !items.length) return;
    lightboxItems = items;
    lightboxIdx = Math.max(0, Math.min(items.length - 1, idx || 0));
    lightboxTriggerEl = triggerEl || null;
    renderLightbox();
    box.hidden = false;
    setBackgroundInert(true);
    document.body.classList.add("lightbox-lock");
    if (closeBtn) closeBtn.focus({ preventScroll: true });
  }

  function closeLightbox() {
    const box = document.getElementById("img-lightbox");
    if (!box || box.hidden) return;
    box.hidden = true;
    setBackgroundInert(false);
    document.body.classList.remove("lightbox-lock");
    if (lightboxTriggerEl && typeof lightboxTriggerEl.focus === "function") {
      lightboxTriggerEl.focus({ preventScroll: true });
    }
    lightboxTriggerEl = null;
  }

  function stepLightbox(delta) {
    if (lightboxItems.length <= 1) return;
    lightboxIdx = (lightboxIdx + delta + lightboxItems.length) % lightboxItems.length;
    renderLightbox();
  }

  function renderExploreTab() {
    const dict = I18N[currentLang].exploreModes;
    const safeTab = hasOwn(VALID_EXPLORE_TABS, currentExploreTab) ? currentExploreTab : "list";
    const mode = getResolvedTheme();

    ["list", "hybrid", "carousel"].forEach((tabKey) => {
      const panelEl = document.getElementById("explore-panel-" + tabKey);
      if (!panelEl) return;
      panelEl.hidden = (tabKey !== safeTab);
      const p = dict.panels[tabKey];
      const stage = panelEl.querySelector(".explore-shot-stage");
      if (stage && p) {
        const shots = mode === "dark" ? p.shotsDark : p.shotsLight;
        const gallery = shots.map((s) => ({ src: s.src, title: p.title, caption: s.cap }));
        stage.replaceChildren.apply(stage, shots.map((s, idx) => {
          const trigger = el("button", { type: "button", className: "lightbox-trigger", "aria-label": s.cap },
            el("img", { src: s.src, alt: s.cap, width: "640", height: "480", loading: "lazy", decoding: "async" }),
            zoomBadgeSvg()
          );
          trigger.addEventListener("click", () => openLightbox(gallery, idx, trigger));
          return el("figure", { className: "explore-shot-card" },
            trigger,
            el("figcaption", { className: "explore-shot-cap", text: s.cap })
          );
        }));
      }
    });

    document.querySelectorAll("[data-explore-tab]").forEach((t) => {
      const sel = t.getAttribute("data-explore-tab") === safeTab;
      t.setAttribute("aria-selected", String(sel));
      t.setAttribute("tabindex", sel ? "0" : "-1");
    });
  }

  function renderShowcaseVideo() {
    const vid = document.getElementById("showcase-video");
    const srcEl = document.getElementById("showcase-video-src");
    const capEl = document.getElementById("video-caption");
    if (!vid || !srcEl) return;
    if (!vid.dataset.pauseTracked) {
      vid.dataset.pauseTracked = "1";
      vid.addEventListener("pause", () => {
        if (vid.dataset.autoPaused === "1") {
          vid.dataset.autoPaused = "0";
        } else if (!vid.ended) {
          vid.dataset.userPaused = "1";
        }
      });
      vid.addEventListener("play", () => {
        vid.dataset.userPaused = "0";
        vid.dataset.autoPaused = "0";
      });
    }
    const mode = getResolvedTheme();
    const safeClip = hasOwn(VALID_VIDEO_CLIPS, currentVideoClip) ? currentVideoClip : "screensaver";
    const map = {
      screensaver: {
        src: assetUrl(mode === "dark" ? "assets/video/screensaver_dark.mp4" : "assets/video/screensaver_light.mp4"),
        poster: assetUrl(mode === "dark" ? "assets/screens/dark_carousel.webp" : "assets/screens/light_carousel.webp"),
        loop: true,
        autoplay: true,
        preload: "none"
      },
      ambient: {
        src: assetUrl(mode === "dark" ? "assets/video/muxlaunch_dark.mp4" : "assets/video/muxlaunch_light.mp4"),
        poster: assetUrl(mode === "dark" ? "assets/screens/dark_main.webp" : "assets/screens/light_main.webp"),
        loop: true,
        autoplay: true,
        preload: "none"
      },
      walkthrough: {
        src: assetUrl("assets/video/rg40xxh_live_walkthrough.mp4"),
        poster: assetUrl(mode === "dark" ? "assets/screens/dark_main.webp" : "assets/screens/light_main.webp"),
        loop: false,
        autoplay: false,
        preload: "none"
      }
    };
    const cfg = map[safeClip] || map.screensaver;
    vid.dataset.autoplayWanted = cfg.autoplay ? "1" : "0";
    if (srcEl.getAttribute("src") !== cfg.src || vid.getAttribute("poster") !== cfg.poster) {
      vid.dataset.userPaused = "0";
      vid.loop = cfg.loop;
      vid.preload = cfg.preload;
      vid.setAttribute("poster", cfg.poster);
      if (srcEl.getAttribute("src") !== cfg.src) {
        srcEl.setAttribute("src", cfg.src);
        vid.load();
      }
      if (cfg.autoplay && !prefersReducedMotion()) {
        const rect = vid.getBoundingClientRect();
        if (rect.top < window.innerHeight && rect.bottom > 0) {
          vid.play().catch(() => {});
        }
      }
    }
    if (!showcaseVideoObserver && "IntersectionObserver" in window) {
      showcaseVideoObserver = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            if (vid.dataset.autoplayWanted === "1" && vid.dataset.userPaused !== "1" && !prefersReducedMotion()) {
              vid.play().catch(() => {});
            }
          } else if (!vid.paused) {
            vid.dataset.autoPaused = "1";
            vid.pause();
          }
        });
      }, { threshold: 0.2 });
      showcaseVideoObserver.observe(vid);
    }
    if (capEl) {
      capEl.textContent = I18N[currentLang].efficiency.clipCaptions[safeClip] || "";
    }
    document.querySelectorAll("[data-video-clip]").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-video-clip") === safeClip));
    });
  }

  function renderResTable() {
    const tbody = document.getElementById("res-tbody");
    if (!tbody) return;
    const rows = I18N[currentLang].resolutions.rows;
    tbody.replaceChildren.apply(tbody, rows.map((r) =>
      el("tr", null,
        el("th", { scope: "row", text: r[0] }),
        el("td", null, el("code", { text: r[1] })),
        el("td", { text: r[2] }),
        el("td", { text: r[3] })
      )
    ));
  }

  function renderCapturesGrid() {
    const grid = document.getElementById("captures-grid");
    if (!grid) return;
    const mode = getResolvedTheme();
    const items = I18N[currentLang].captures.items;
    const gallery = items.map((it) => ({
      src: mode === "dark" ? it.dark : it.light,
      title: it.title + " (" + it.badge + ")",
      caption: it.desc
    }));
    grid.replaceChildren.apply(grid, items.map((it, idx) => {
      const src = mode === "dark" ? it.dark : it.light;
      const trigger = el("button", { type: "button", className: "lightbox-trigger capture-img-wrap", "aria-label": it.title },
        el("img", { src: src, alt: it.title, width: "640", height: "480", loading: "lazy", decoding: "async" }),
        zoomBadgeSvg()
      );
      trigger.addEventListener("click", () => openLightbox(gallery, idx, trigger));
      return el("figure", { className: "capture-card" },
        trigger,
        el("figcaption", { className: "capture-meta" },
          el("div", { className: "capture-top" },
            el("h3", { text: it.title }),
            el("span", { className: "mono-pill", text: it.badge })
          ),
          el("p", { text: it.desc })
        )
      );
    }));
  }

  function renderCompanionCards() {
    const grid = document.getElementById("companion-grid");
    if (!grid) return;
    const cards = I18N[currentLang].companion.cards;
    grid.replaceChildren.apply(grid, cards.map((c) =>
      el("article", { className: "panel-card eng-card" },
        el("span", { className: "mono-pill", text: c.tag }),
        el("h3", { text: c.title }),
        el("p", { text: c.body })
      )
    ));
  }

  function renderInstallSteps() {
    const ol = document.getElementById("install-steps");
    if (!ol) return;
    const steps = I18N[currentLang].install.steps;
    ol.replaceChildren.apply(ol, steps.map((s) =>
      el("li", { className: "step-item" },
        el("span", { className: "step-num", text: s.num }),
        el("div", null,
          el("h3", { text: s.title }),
          el("p", { text: s.body })
        )
      )
    ));
  }

  function renderFaq() {
    const list = document.getElementById("faq-list");
    if (!list) return;
    const items = I18N[currentLang].faq.items;
    list.replaceChildren.apply(list, items.map((it) =>
      el("details", { className: "faq-item" },
        el("summary", null,
          el("span", { text: it.q }),
          el("span", { className: "faq-toggle-icon", "aria-hidden": "true" })
        ),
        el("p", { className: "faq-answer", text: it.a })
      )
    ));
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
    if (!key || !hasOwn(CODE_SNIPPETS, key)) return;
    const text = CODE_SNIPPETS[key];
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
      "assets/icons/icon_explore.webp", "assets/icons/icon_collection.webp",
      "assets/icons/icon_history.webp", "assets/icons/icon_apps.webp",
      "assets/icons/icon_info.webp", "assets/icons/icon_config.webp",
      "assets/icons/icon_reboot.webp", "assets/icons/icon_shutdown.webp",
      "assets/consoles/fc.webp", "assets/consoles/sfc.webp", "assets/consoles/gba.webp", "assets/consoles/md.webp",
      "assets/consoles/ps.webp", "assets/consoles/n64.webp", "assets/consoles/dos.webp", "assets/consoles/doom.webp",
      "assets/screens/gameplay_bg.webp",
      "assets/hud/dark/volume_6.png", "assets/hud/light/volume_6.png"
    ];
    const run = () => {
      urls.forEach((u) => {
        const im = new Image();
        im.src = assetUrl(u);
      });
    };
    if ("requestIdleCallback" in window) {
      window.requestIdleCallback(run);
    } else {
      setTimeout(run, 400);
    }
  }

  function bindEvents() {
    document.querySelectorAll("[data-theme-btn]").forEach((btn) => {
      btn.addEventListener("click", () => applyTheme(btn.getAttribute("data-theme-btn"), true));
    });
    document.querySelectorAll("[data-theme-quick]").forEach((btn) => {
      btn.addEventListener("click", () => applyTheme(btn.getAttribute("data-theme-quick"), true));
    });
    document.querySelectorAll("[data-demo-view]").forEach((btn) => {
      btn.addEventListener("click", () => setDemoView(btn.getAttribute("data-demo-view"), true));
    });
    window.addEventListener("hashchange", syncLangLinks);

    const fsBtn = document.getElementById("btn-demo-fullscreen");
    if (fsBtn) {
      fsBtn.addEventListener("click", () => setDemoFullscreen(!isDemoFullscreen));
    }

    document.querySelectorAll("[data-demo-screen]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const scr = btn.getAttribute("data-demo-screen");
        if (scr === "carousel") carouselMode = "systems";
        if (scr === "list") listView = "systems";
        if (scr === "collection") collView = "root";
        if (scr === "wizard") { wizardStep = "profile"; wizardIdx = 0; }
        setScreen(scr);
      });
    });
    document.querySelectorAll("[data-demo-accent]").forEach((btn) => {
      btn.addEventListener("click", () => setAccent(btn.getAttribute("data-demo-accent")));
    });
    document.querySelectorAll("[data-hud-kind]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const k = btn.getAttribute("data-hud-kind");
        const safeK = k === "volume" ? "volume" : (k === "bright" ? "bright" : (k === "battery" ? "battery" : null));
        if (!safeK) return;
        currentHudKind = safeK;
        renderHandheldScreen(false);
      });
    });
    const exploreTabs = Array.prototype.slice.call(document.querySelectorAll("[data-explore-tab]"));
    exploreTabs.forEach((btn, idx) => {
      btn.addEventListener("click", () => {
        const tab = btn.getAttribute("data-explore-tab");
        if (!hasOwn(VALID_EXPLORE_TABS, tab)) return;
        currentExploreTab = tab;
        renderExploreTab();
      });
      btn.addEventListener("keydown", (ev) => {
        let nextIdx = -1;
        if (ev.key === "ArrowRight") nextIdx = (idx + 1) % exploreTabs.length;
        else if (ev.key === "ArrowLeft") nextIdx = (idx - 1 + exploreTabs.length) % exploreTabs.length;
        else if (ev.key === "Home") nextIdx = 0;
        else if (ev.key === "End") nextIdx = exploreTabs.length - 1;
        if (nextIdx >= 0) {
          ev.preventDefault();
          const targetBtn = exploreTabs[nextIdx];
          const tab = targetBtn.getAttribute("data-explore-tab");
          if (hasOwn(VALID_EXPLORE_TABS, tab)) {
            currentExploreTab = tab;
            renderExploreTab();
            targetBtn.focus();
          }
        }
      });
    });
    document.querySelectorAll("[data-video-clip]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const clip = btn.getAttribute("data-video-clip");
        if (!hasOwn(VALID_VIDEO_CLIPS, clip)) return;
        currentVideoClip = clip;
        renderShowcaseVideo();
      });
    });

    const hwMap = [
      ["btn-prev-console", () => handleInput("left")],
      ["btn-next-console", () => handleInput("right")],
      ["btn-dpad-up", () => handleInput("up")],
      ["btn-dpad-down", () => handleInput("down")],
      ["btn-vol-up", () => triggerVolume(1)],
      ["btn-vol-down", () => triggerVolume(-1)],
      ["btn-a", () => handleInput("a")],
      ["btn-b", () => handleInput("b")],
      ["btn-x", () => handleInput("x")],
      ["btn-y", () => handleInput("y")],
      ["btn-menu", () => handleInput("m")],
      ["btn-select", () => handleInput("se")],
      ["btn-start", () => handleInput("st")]
    ];
    hwMap.forEach((entry) => {
      const node = document.getElementById(entry[0]);
      if (node) node.addEventListener("click", entry[1]);
    });

    document.querySelectorAll("[data-pad-action]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const act = btn.getAttribute("data-pad-action");
        if (act === "vol-up") triggerVolume(1);
        else if (act === "vol-down") triggerVolume(-1);
        else if (act) handleInput(act);
      });
    });

    const multiResTrigger = document.getElementById("multi-res-trigger");
    if (multiResTrigger) {
      multiResTrigger.addEventListener("click", () => {
        openLightbox([{
          src: "assets/multi-res-gallery.webp",
          title: I18N[currentLang].resolutions.galleryTitle,
          caption: "640×480 • 720×480 • 720×720 • 1024×768 • 1280×720"
        }], 0, multiResTrigger);
      });
    }

    const lightboxEl = document.getElementById("img-lightbox");
    const lbClose = document.getElementById("lightbox-close");
    const lbPrev = document.getElementById("lightbox-prev");
    const lbNext = document.getElementById("lightbox-next");
    if (lbClose) lbClose.addEventListener("click", closeLightbox);
    if (lbPrev) lbPrev.addEventListener("click", () => stepLightbox(-1));
    if (lbNext) lbNext.addEventListener("click", () => stepLightbox(1));
    if (lightboxEl) {
      lightboxEl.addEventListener("click", (e) => {
        if (e.target === lightboxEl) closeLightbox();
      });
    }

    document.addEventListener("keydown", (e) => {
      const target = e.target;
      if (target && (target.tagName === "INPUT" || target.tagName === "TEXTAREA")) return;
      const k = e.key;
      const lbOpen = lightboxEl && !lightboxEl.hidden;

      if (lbOpen) {
        if (k === "Escape") { e.preventDefault(); closeLightbox(); }
        else if (k === "ArrowLeft") { e.preventDefault(); stepLightbox(-1); }
        else if (k === "ArrowRight") { e.preventDefault(); stepLightbox(1); }
        return;
      }

      if (k === "Escape" && isDemoFullscreen) {
        e.preventDefault();
        setDemoFullscreen(false);
        return;
      }

      const demoCard = document.getElementById("live-demo");
      const inDemo = isDemoFullscreen || (demoCard && target && demoCard.contains(target));
      if (!inDemo) return;
      if (e.ctrlKey || e.metaKey || e.altKey) return;

      if (k === "f" || k === "F") {
        e.preventDefault();
        setDemoFullscreen(!isDemoFullscreen);
      } else if (k === "ArrowLeft") {
        e.preventDefault(); flashHit("btn-prev-console"); handleInput("left");
      } else if (k === "ArrowRight") {
        e.preventDefault(); flashHit("btn-next-console"); handleInput("right");
      } else if (k === "ArrowUp") {
        e.preventDefault(); flashHit("btn-dpad-up"); handleInput("up");
      } else if (k === "ArrowDown") {
        e.preventDefault(); flashHit("btn-dpad-down"); handleInput("down");
      } else if (k === "Enter" || k === "z" || k === "Z") {
        if (target && target.tagName === "BUTTON" && k === "Enter") return;
        e.preventDefault(); flashHit("btn-a"); handleInput("a");
      } else if (k === "b" || k === "B" || k === "Backspace") {
        e.preventDefault(); flashHit("btn-b"); handleInput("b");
      } else if (k === "x" || k === "X") {
        e.preventDefault(); flashHit("btn-x"); handleInput("x");
      } else if (k === "y" || k === "Y") {
        e.preventDefault(); flashHit("btn-y"); handleInput("y");
      } else if (k === "m" || k === "M") {
        e.preventDefault(); flashHit("btn-menu"); handleInput("m");
      } else if (k === "-" || k === "_") {
        e.preventDefault(); triggerVolume(-1);
      } else if (k === "=" || k === "+") {
        e.preventDefault(); triggerVolume(1);
      }
    });

    document.querySelectorAll(".btn-copy").forEach((btn) => {
      btn.addEventListener("click", () => handleCopy(btn));
    });

    if (window.matchMedia) {
      window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
        if (currentThemePref === "system") applyTheme("system", false);
      });
      const narrowMq = window.matchMedia("(max-width: 640px)");
      narrowMq.addEventListener("change", () => {
        if (!demoViewUserChosen) setDemoView("auto", false);
      });
    }
  }

  function init() {
    const pageLang = document.documentElement.lang === "ru" ? "ru" : "en";
    currentLang = pageLang;
    const params = new URLSearchParams(window.location.search);
    const urlLang = params.get("lang");
    const urlTheme = params.get("theme");
    const themeQ = urlTheme === "light" ? "?theme=light" : (urlTheme === "dark" ? "?theme=dark" : "");
    const rawHash = window.location.hash || "";
    const safeHash = /^#[A-Za-z0-9_-]+$/.test(rawHash) ? rawHash : "";
    if (urlLang === "ru" && pageLang !== "ru") {
      window.location.replace("ru/" + themeQ + safeHash);
      return;
    }
    if (urlLang === "en" && pageLang === "ru") {
      window.location.replace("../" + themeQ + safeHash);
      return;
    }

    setDemoView("auto", false);
    updateFullscreenChrome();
    bindEvents();
    applyTheme(currentThemePref, false);
    preloadDemoScreens();
  }

  document.addEventListener("DOMContentLoaded", init);
})();
