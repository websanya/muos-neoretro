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
    {
      id: "fc",
      short: "FC",
      name: "Nintendo Famicom (74)",
      official: "NINTENDO FAMICOM",
      code: "HVC-001  •  1983",
      tag: "8-BIT  •  1983",
      cpu: "6502 Ricoh 2A03 @ 1.79 MHz",
      vid: "256x240 PPU • 54 Colors",
      snd: "5-ch APU Mono + Exp Audio",
      img: "assets/consoles/fc.png",
      games: [
        { id: "fc-mm", title: "Micro Mages", year: "2019", core: "FCEUmm", genre: "Co-Op Platformer" },
        { id: "fc-alwa", title: "Alwa's Awakening 8-Bit", year: "2021", core: "FCEUmm", genre: "Metroidvania" },
        { id: "fc-liz", title: "Lizard", year: "2018", core: "Nestopia", genre: "Exploration" },
        { id: "fc-bb", title: "Blade Buster", year: "2010", core: "FCEUmm", genre: "Caravan Shmup" }
      ]
    },
    {
      id: "sfc",
      short: "SFC",
      name: "Nintendo Super Famicom (64)",
      official: "SUPER FAMICOM",
      code: "SHVC-001  •  1990",
      tag: "16-BIT  •  1990",
      cpu: "65C816 Ricoh 5A22 @ 3.58 MHz",
      vid: "256x224 Mode 7 • 32K Colors",
      snd: "Sony SPC700 8-ch ADPCM",
      img: "assets/consoles/sfc.png",
      games: [
        { id: "sfc-sbg", title: "Super Boss Gaiden", year: "2016", core: "Snes9x", genre: "Action Arcade" },
        { id: "sfc-dot", title: "Dottie Dreads Nought", year: "2021", core: "Snes9x", genre: "Platformer" },
        { id: "sfc-syd", title: "Sydney Hunter & Caverns", year: "2017", core: "Snes9x", genre: "Action Adventure" },
        { id: "sfc-ck", title: "Classic Kong Complete", year: "2013", core: "Snes9x", genre: "Arcade" }
      ]
    },
    {
      id: "gba",
      short: "GBA",
      name: "Nintendo Game Boy Advance (42)",
      official: "GAME BOY ADVANCE",
      code: "AGB-001  •  2001",
      tag: "32-BIT  •  2001",
      cpu: "32-bit ARM7TDMI @ 16.8 MHz",
      vid: "240x160 3:2 TFT • 32K Colors",
      snd: "Dual 8-bit DAC + GB Stereo",
      img: "assets/consoles/gba.png",
      games: [
        { id: "gba-apo", title: "Apotris v4.0", year: "2024", core: "mGBA", genre: "Block Puzzle" },
        { id: "gba-gbg", title: "Goodboy Galaxy Demo", year: "2023", core: "mGBA", genre: "Exploration" },
        { id: "gba-cel", title: "Celeste Classic GBA", year: "2022", core: "mGBA", genre: "Precision Platformer" },
        { id: "gba-sky", title: "Skyland", year: "2023", core: "mGBA", genre: "Tactical Builder" }
      ]
    },
    {
      id: "md",
      short: "MD",
      name: "Sega Mega Drive (36)",
      official: "SEGA MEGA DRIVE",
      code: "HAA-2510  •  1988",
      tag: "16-BIT  •  1988",
      cpu: "Motorola 68000 @ 7.67 MHz",
      vid: "320x224 VDP • 512 Palette",
      snd: "YM2612 6-ch FM + SN76489",
      img: "assets/consoles/md.png",
      games: [
        { id: "md-tw", title: "Tanglewood", year: "2018", core: "Genesis Plus GX", genre: "Puzzle Platformer" },
        { id: "md-xc", title: "Xeno Crisis Demo", year: "2019", core: "Genesis Plus GX", genre: "Arena Shooter" },
        { id: "md-ot", title: "Old Towers", year: "2019", core: "PicoDrive", genre: "Action Puzzle" },
        { id: "md-cs", title: "Cave Story MD", year: "2020", core: "Genesis Plus GX", genre: "Action Adventure" }
      ]
    },
    {
      id: "ps",
      short: "PS",
      name: "Sony PlayStation (18)",
      official: "SONY PLAYSTATION",
      code: "SCPH-1000  •  1994",
      tag: "32-BIT  •  1994",
      cpu: "MIPS R3000A @ 33.9 MHz",
      vid: "GTE 3D • 320x240 / 640x480",
      snd: "24-ch ADPCM SPU + CD-DA",
      img: "assets/consoles/ps.png",
      games: [
        { id: "ps-ol", title: "OpenLara PS1", year: "2023", core: "SwanStation", genre: "3D Engine Demo" },
        { id: "ps-rbr", title: "RollBossRush", year: "2022", core: "PCSX ReARMed", genre: "Boss Rush" },
        { id: "ps-fro", title: "Fromage", year: "2021", core: "PCSX ReARMed", genre: "3D Platformer" },
        { id: "ps-psx", title: "PSX007 Racing", year: "2020", core: "PCSX ReARMed", genre: "Retro Racer" }
      ]
    },
    {
      id: "n64",
      short: "N64",
      name: "Nintendo 64 (12)",
      official: "NINTENDO 64",
      code: "NUS-001  •  1996",
      tag: "64-BIT  •  1996",
      cpu: "64-bit VR4300 @ 93.75 MHz",
      vid: "RCP 62.5 MHz • 320x240 3D",
      snd: "16-bit ADPCM Stereo DSP",
      img: "assets/consoles/n64.png",
      games: [
        { id: "n64-jam", title: "N64Brew Jam Pack", year: "2023", core: "Mupen64Plus", genre: "Homebrew Showcase" },
        { id: "n64-py", title: "Pyoro 64", year: "2021", core: "Mupen64Plus", genre: "Arcade Action" },
        { id: "n64-fb", title: "Flappy Bird 64", year: "2020", core: "Mupen64Plus", genre: "Endless Arcade" },
        { id: "n64-sp", title: "Spaceways 64", year: "2022", core: "Mupen64Plus", genre: "3D Flyer" }
      ]
    },
    {
      id: "dos",
      short: "DOS",
      name: "DOS (5)",
      official: "MS-DOS PC",
      code: "x86 / VGA  •  1980s",
      tag: "IBM PC  •  DOS",
      cpu: "Intel 386 / 486 / Pentium",
      vid: "320x200 Mode 13h VGA",
      snd: "Sound Blaster 16 + AdLib",
      img: "assets/consoles/dos.png",
      games: [
        { id: "dos-ot", title: "OpenTyrian", year: "1995", core: "DOSBox Pure", genre: "Vertical Shmup" },
        { id: "dos-ck", title: "Commander Keen 1 (SW)", year: "1990", core: "DOSBox Pure", genre: "Platformer" },
        { id: "dos-jj", title: "Jazz Jackrabbit (SW)", year: "1994", core: "DOSBox Pure", genre: "Run & Gun" },
        { id: "dos-omf", title: "One Must Fall 2097", year: "1994", core: "DOSBox Pure", genre: "Mech Fighter" }
      ]
    },
    {
      id: "doom",
      short: "DOOM",
      name: "DOOM (8)",
      official: "ID SOFTWARE DOOM",
      code: "ID TECH 1  •  1993",
      tag: "ID TECH 1  •  1993",
      cpu: "Binary Space Partition 3D",
      vid: "320x200 256-Color VGA",
      snd: "OPL2 FM / General MIDI",
      img: "assets/consoles/doom.png",
      games: [
        { id: "doom-p1", title: "Freedoom: Phase 1", year: "2024", core: "PrBoom", genre: "Classic FPS" },
        { id: "doom-p2", title: "Freedoom: Phase 2", year: "2024", core: "PrBoom", genre: "Classic FPS" },
        { id: "doom-dm", title: "FreeDM Arena", year: "2024", core: "PrBoom", genre: "Deathmatch" },
        { id: "doom-rek", title: "REKKR (Free TC)", year: "2018", core: "PrBoom", genre: "Norse FPS TC" }
      ]
    }
  ];

  const MAIN_MENU_ITEMS = [
    {
      id: "explore",
      label: "Content",
      icon: "assets/icons/icon_explore.png",
      code: "01 // CONTENT  •  EXPLORE",
      title: "Explore Content",
      path: "ROM Library  •  All Assigned Systems",
      specs: [
        ["STORAGE", "Unified ROM Library"],
        ["CATALOGUE", "MUOS/info/catalogue"],
        ["RUNNERS", "Pickles • RA • Standalone"],
        ["VIEW MODES", "List • Grid • Boxart"]
      ],
      keys: "[A] OPEN   [X] ACCENT   [Y] SAVER"
    },
    {
      id: "collection",
      label: "Collection",
      icon: "assets/icons/icon_collection.png",
      code: "02 // MUXCOLLECT",
      title: "Collection",
      path: "MUOS/info/collection  •  Curated Sets",
      specs: [
        ["ADD TITLE", "[Y] in Explore / History"],
        ["STORAGE", "Plaintext Set Lists"],
        ["ARTWORK", "Auto-Collage Ready"],
        ["SCOPE", "Cross-System Playlists"]
      ],
      keys: "[A] OPEN   [X] ACCENT   [Y] SAVER"
    },
    {
      id: "history",
      label: "History",
      icon: "assets/icons/icon_history.png",
      code: "03 // MUXHISTORY",
      title: "History",
      path: "Recent Play Sessions  •  Quick Resume",
      specs: [
        ["ORDERING", "Most Recently Played"],
        ["RESUME", "Auto Save / Load State"],
        ["TRACKING", "Activity & Playtime Log"],
        ["QUICK ADD", "[Y] Save to Collection"]
      ],
      keys: "[A] RESUME   [X] ACCENT"
    },
    {
      id: "apps",
      label: "Apps",
      icon: "assets/icons/icon_apps.png",
      code: "04 // MUXAPP",
      title: "Applications",
      path: "Utilities  •  Task Toolkit  •  Tools",
      specs: [
        ["PACKAGES", "Archive Manager (.muxzip)"],
        ["SCRIPTS", "Task Toolkit & Companions"],
        ["RUNTIME", "SDL2 / GLES / Native"],
        ["EXTRAS", "PortMaster • Scrapers"]
      ],
      keys: "[A] SETUP   [X] ACCENT"
    },
    {
      id: "info",
      label: "Info",
      icon: "assets/icons/icon_info.png",
      code: "05 // MUXINFO",
      title: "Information",
      path: "System Telemetry  •  muOS Andromeda",
      specs: [
        ["FIRMWARE", "muOS 2606.0 Andromeda"],
        ["THEME", "NeoRetro v1.1.0"],
        ["TELEMETRY", "SoC 49°C • 5.0% Decode"],
        ["NETWORK", "Wi-Fi • muos-observer"]
      ],
      keys: "[A] INSPECT   [Y] SAVER"
    },
    {
      id: "config",
      label: "Config",
      icon: "assets/icons/icon_config.png",
      code: "06 // MUXCONFIG",
      title: "Configuration",
      path: "Display  •  Connectivity  •  Power",
      specs: [
        ["THEME", "Dark & Light + 6 Accents"],
        ["STORAGE", "SD Migration & Backup"],
        ["POWER", "Sleep • Idle • Governor"],
        ["CUSTOM", "Interface • Audio • LED"]
      ],
      keys: "[A] NEXT ACCENT   [X] THEME"
    },
    {
      id: "reboot",
      label: "Reboot",
      icon: "assets/icons/icon_reboot.png",
      code: "07 // SYSTEM  •  REBOOT",
      title: "Reboot System",
      path: "Warm Restart  •  Sync Storage & Reload",
      specs: [
        ["FILESYSTEM", "Sync & Clean Remount"],
        ["STATE", "Flush Frontend Cache"],
        ["BOOT", "Reload muOS Frontend"],
        ["ACTION", "Safe Instant Restart"]
      ],
      keys: "[A] CONFIRM REBOOT"
    },
    {
      id: "shutdown",
      label: "Shutdown",
      icon: "assets/icons/icon_shutdown.png",
      code: "08 // SYSTEM  •  POWER",
      title: "Shutdown",
      path: "Safe Power Off  •  Flush Saves & Halt",
      specs: [
        ["SAVES", "Commit SRAM & States"],
        ["STORAGE", "Clean Unmount Storage"],
        ["POWER", "Full Low-Drain Halt"],
        ["ACTION", "Safe Power Down"]
      ],
      keys: "[A] SLEEP / SAVER"
    }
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
        hint: "D-Pad ◀/▶ flips consoles • A (or center pedestal) opens that system's games • X switches to Explore List • B returns to Main Menu • top Vol−/Vol+ opens the compact bar.",
        hints: {
          carousel: "D-Pad ◀/▶ flips consoles • A (or click center pedestal) opens that system's games • X switches to Explore List • B returns to Main Menu • top Vol−/Vol+ tests the compact bar.",
          main: "D-Pad ▲/▼/◀/▶ navigates all 8 Main Menu tiles and updates the Hero Card live across all 6 accents • A opens the highlighted section • Config cycles accents • top Vol−/Vol+ opens the compact bar.",
          list: "D-Pad ▲/▼ scrolls systems with live hardware specs • A opens that system's games • X switches to Carousel on the same system • B returns to Main Menu • top Vol−/Vol+ tests the compact bar.",
          listGames: "D-Pad ▲/▼ selects a title • D-Pad ◀/▶ jumps systems • A launches into gameplay HUD • Y adds/removes in Favorites • X switches runner (Pickles/RA) • B backs out to Systems.",
          collection: "D-Pad ▲/▼ browses curated collections • A opens titles • X (or ◀/▶) cycles 2×2 / 2-Tile / 1-Tile auto-collage live • Y toggles a custom set • B backs out.",
          pickles: "D-Pad ▲/▼ navigates Pickles Pause • D-Pad ◀/▶ adjusts State Slot, Netplay, or Scale • A activates (Resume returns to game, Content Switch opens Explore) • B or M resumes gameplay.",
          wizard: "Interactive Companion Setup: D-Pad ▲/▼ moves selection • A picks Lite / Full / Custom or toggles modules • ◀/▶ toggles [ON]/[OFF] in Custom • B steps back.",
          hud: "Opaque 0..9 in-game HUDs: Vol−/Vol+ or D-Pad ▲/▼ steps 0..9 • D-Pad ◀/▶ or X cycles Volume / Brightness / Battery • M or A opens Pickles Pause • B exits to Explore.",
          screensaver: "Playing 21s NeoRetro console screensaver loop. Press any button on the RG 40XX H or click the screen to wake."
        }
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
        hint: "Крестовина ◀/▶ листает консоли • A (или клик по витрине) открывает игры этой системы • X переключает на Список • B возвращает в Главное меню • Vol−/Vol+ сверху показывает компактный бар.",
        hints: {
          carousel: "Крестовина ◀/▶ листает консоли • A (или клик по витрине) открывает игры этой системы • X переключает на Список • B возвращает в Главное меню • Vol−/Vol+ сверху показывает компактный бар.",
          main: "Крестовина ▲/▼/◀/▶ перемещается по всем 8 плиткам Меню и обновляет карточку вверху во всех 6 акцентах • A открывает раздел • Config переключает акцент • Vol−/Vol+ сверху вызывает компактный бар.",
          list: "Крестовина ▲/▼ листает системы с реальными характеристиками • A открывает список игр • X переходит в Карусель на ту же систему • B возвращает в Главное меню • Vol−/Vol+ сверху меняет громкость.",
          listGames: "Крестовина ▲/▼ выбирает игру • ◀/▶ переключает систему • A запускает игру с HUD • Y добавляет или убирает игру из Избранного • X меняет ядро (Pickles/RA) • B назад к системам.",
          collection: "Крестовина ▲/▼ листает коллекции • A открывает игры • X (или ◀/▶) меняет сетку коллажа (2×2 / 2 плитки / 1 плитка) • Y создает или убирает подборку • B назад.",
          pickles: "Крестовина ▲/▼ листает меню паузы Pickles • ◀/▶ меняет слот сохранения, Netplay или масштаб • A применяет (Resume возвращает в игру, Content Switch в Explore) • B или M вернуться в игру.",
          wizard: "Интерактивный мастер Companion: ▲/▼ выбор пункта • A выбирает Lite / Full / Custom или переключает модули • ◀/▶ меняет [ON]/[OFF] в Custom • B шаг назад.",
          hud: "Непрозрачные HUD 0..9 в игре: Vol−/Vol+ или ▲/▼ меняет шаг 0..9 • ◀/▶ или X переключает Громкость / Яркость / Батарею • M или A открывает паузу Pickles • B выход в Explore.",
          screensaver: "Воспроизводится 21-секундная заставка NeoRetro. Нажмите любую кнопку на RG 40XX H или кликните по экрану, чтобы выйти."
        }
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
  let lastNonSaverScreen = "carousel";
  let currentAccent = "primary";
  let currentExploreTab = "hybrid";
  let currentHudKind = "volume";
  let currentVideoClip = "screensaver";
  let consoleIdx = 1; // Start on Super Famicom
  let mainIdx = 0; // Start on Content
  let listView = "systems"; // "systems" | "games" | "history"
  let gameIdx = 0;
  let activeGame = { sysId: "gba", id: "gba-apo", title: "Apotris v4.0", core: "mGBA", year: "2024", genre: "Block Puzzle" };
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
  let wizardIdx = 1; // Default highlight: Full (All Modules)
  let wizardProfile = "Full";
  let wizardExplorePref = "hybrid";
  let wizardModules = [
    { id: "dev", name: "Device Personalizer", on: true },
    { id: "art", name: "Smart Folder Art", on: true },
    { id: "car", name: "Explore Carousel", on: true },
    { id: "col", name: "Live Collection Daemon", on: false },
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
          return Object.assign({ sysId: sys.id, sysShort: sys.short, sysImg: sys.img, sysOfficial: sys.official }, sys.games[j]);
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
      showToast(currentLang === "ru" ? ("Добавлено в Избранное: " + title) : ("Added to Favorites: " + title));
    } else {
      fav.gameIds.splice(idx, 1);
      showToast(currentLang === "ru" ? ("Убрано из Избранного: " + title) : ("Removed from Favorites: " + title));
    }
    renderHandheldScreen();
  }

  function launchGame(gameObj, sysObj) {
    activeGame = {
      sysId: sysObj.id,
      id: gameObj.id,
      title: gameObj.title,
      core: gameObj.core,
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

  function showToast(msg) {
    const el = document.getElementById("hh-toast");
    if (!el) return;
    el.textContent = msg;
    el.hidden = false;
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.hidden = true; }, 1900);
  }

  function flashHit(btnId) {
    const el = document.getElementById(btnId);
    if (!el) return;
    el.classList.add("is-pressed");
    setTimeout(() => el.classList.remove("is-pressed"), 140);
  }

  function setAccent(acc) {
    currentAccent = acc;
    document.querySelectorAll("[data-demo-accent]").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-demo-accent") === acc));
    });
    renderHandheldScreen();
  }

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
    let inner = "";
    if (letter === "A") {
      inner = '<path d="M14.3 40.8L21.5 22.2L28.7 40.8M16.9 35H26.1" stroke="' + color + '" stroke-width="3.9" stroke-linecap="round" stroke-linejoin="round"/>';
    } else if (letter === "B") {
      inner = '<path d="M15.3 22.2V41.8H23.5C26.8 41.8 28.8 39.8 28.8 36.7C28.8 34.2 27.1 32.4 24.3 32C26.5 31.4 27.9 29.7 27.9 27.2C27.9 24.2 25.9 22.2 22.9 22.2H15.3Z" stroke="' + color + '" stroke-width="3.9" stroke-linejoin="round"/><line x1="15.3" y1="32" x2="23.9" y2="32" stroke="' + color + '" stroke-width="3.9" stroke-linecap="round"/>';
    } else if (letter === "Y") {
      inner = '<path d="M14.3 23.2L21.5 32.6L28.7 23.2M21.5 32.6V41.6" stroke="' + color + '" stroke-width="3.9" stroke-linecap="round" stroke-linejoin="round"/>';
    } else {
      inner = '<path d="M14.3 23.2L28.7 40.8M28.7 23.2L14.3 40.8" stroke="' + color + '" stroke-width="3.9" stroke-linecap="round"/>';
    }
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

  function simHeaderHtml(title, isLight) {
    const btCol = isLight ? "#786d84" : "#7c89a6";
    const netCol = isLight ? "#26756a" : "#56d4ca";
    return (
      '<div class="sim-hdr">' +
        '<span>09:20 PM</span>' +
        '<span class="sim-hdr-title">' + title + '</span>' +
        '<span class="sim-hdr-right">' +
          hdrBluetoothSvg(btCol) +
          hdrWifiSvg(netCol) +
          '<span class="sim-hdr-pct">82%</span>' +
          hdrBattery80Svg(netCol) +
        '</span>' +
      '</div>'
    );
  }

  function simFooterHtml(items, isLight) {
    const mutedNav = isLight ? "#6c6076" : "#aca3ce";
    return (
      '<div class="sim-ftr">' +
        items.map((it) => {
          const ico = it.key === "M"
            ? ftrMenuPillSvg(mutedNav)
            : ftrCircleSvg(it.key, it.key === "A" ? "var(--hh-accent)" : mutedNav);
          return '<span class="sim-ftr-item">' + ico + '<span>' + it.label + '</span></span>';
        }).join("") +
      '</div>'
    );
  }

  function rowFolderSvg() {
    return (
      '<svg class="sim-row-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true">' +
        '<path d="M3 6.5A1.5 1.5 0 0 1 4.5 5H9.2L11 7.2H19.5A1.5 1.5 0 0 1 21 8.7V17.5A1.5 1.5 0 0 1 19.5 19H4.5A1.5 1.5 0 0 1 3 17.5V6.5Z"/>' +
        '<path d="M3 10H21" stroke-opacity="0.55"/>' +
      '</svg>'
    );
  }

  function rowCartSvg() {
    return (
      '<svg class="sim-row-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true">' +
        '<rect x="4" y="4" width="16" height="16" rx="2"/>' +
        '<rect x="7" y="7" width="10" height="6" rx="1"/>' +
        '<path d="M8 16.5H16"/>' +
      '</svg>'
    );
  }

  function picklesIconSvg(id) {
    const map = {
      resume: '<polygon points="6,4 20,12 6,20" fill="currentColor"/>',
      state: '<path d="M6 3H18M6 21H18M7 3V6.5L12 12L17 6.5V3M7 21V17.5L12 12L17 17.5V21" stroke="currentColor" stroke-width="2" stroke-linejoin="round" fill="none"/>',
      netplay: '<path d="M6.5 18H17.5A3.5 3.5 0 0 0 18 11.1A5 5 0 0 0 8.3 9.2A3.8 3.8 0 0 0 6.5 18Z" fill="currentColor"/>',
      cheats: '<path d="M12 3C7.5 6.5 6 10.5 6 14A6 6 0 0 0 18 14C18 10.5 16.5 6.5 12 3ZM12 9V18" stroke="currentColor" stroke-width="2" stroke-linecap="round" fill="none"/>',
      switch: '<path d="M4 12H10M7.5 8.5L10.5 12L7.5 15.5M20 12H14M16.5 8.5L13.5 12L16.5 15.5" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" fill="none"/>',
      settings: '<rect x="3" y="5" width="18" height="14" rx="2" stroke="currentColor" stroke-width="2" fill="none"/><path d="M7 9.5H17M7 14.5H17" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="10.5" cy="9.5" r="1.8" fill="currentColor"/><circle cx="14.5" cy="14.5" r="1.8" fill="currentColor"/>',
      info: '<circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="2" fill="none"/><path d="M12 10.5V16.5" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><circle cx="12" cy="7.5" r="1.2" fill="currentColor"/>',
      restart: '<rect x="4" y="5" width="16" height="14" rx="2" stroke="currentColor" stroke-width="2" fill="none"/><path d="M4 9H20M15 14A3 3 0 1 1 13.5 11.4" stroke="currentColor" stroke-width="2" stroke-linecap="round" fill="none"/>'
    };
    return '<svg class="sim-pickles-ico" viewBox="0 0 24 24" aria-hidden="true">' + (map[id] || map.info) + '</svg>';
  }

  function bayBracketsSvg(color) {
    return (
      '<svg class="sim-bay-brackets" viewBox="0 0 120 120" preserveAspectRatio="none" fill="none" aria-hidden="true">' +
        '<path d="M7 16V7H16M104 7H113V16M7 104V113H16M104 113H113V104" stroke="' + color + '" stroke-width="1.8" stroke-linecap="square"/>' +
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
    const hints = I18N[currentLang].demo.hints;
    if (currentScreen === "list" && listView !== "systems") {
      hint.textContent = hints.listGames;
    } else {
      hint.textContent = hints[currentScreen] || I18N[currentLang].demo.hint;
    }
  }

  function setScreen(scr) {
    if (scr !== "screensaver") {
      lastNonSaverScreen = scr;
    }
    currentScreen = scr;
    document.querySelectorAll("[data-demo-screen]").forEach((b) => {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-demo-screen") === scr));
    });
    renderHandheldScreen();
  }

  function renderMainMenuScreen(host, isLight) {
    const item = MAIN_MENU_ITEMS[mainIdx];
    const dotsHtml = MAIN_MENU_ITEMS.map((_it, idx) =>
      '<span class="sim-hero-dot' + (idx === mainIdx ? " is-active" : "") + '"></span>'
    ).join("");
    const specsHtml = item.specs.map((sp) =>
      '<div class="sim-spec-item"><span class="sim-spec-k">' + sp[0] + '</span><span class="sim-spec-v">' + sp[1] + '</span></div>'
    ).join("");
    const tilesHtml = MAIN_MENU_ITEMS.map((it, idx) =>
      '<button type="button" class="sim-tile' + (idx === mainIdx ? " is-focused" : "") + '" data-main-idx="' + idx + '">' +
        '<img src="' + it.icon + '" alt="' + it.label + '">' +
        '<span class="sim-tile-lbl">' + it.label + '</span>' +
      '</button>'
    ).join("");
    host.innerHTML =
      '<div class="sim-os">' +
        simHeaderHtml("Main Menu", isLight) +
        '<div class="sim-os-body">' +
          '<div class="sim-hero-card">' +
            '<div class="sim-hero-bay">' +
              bayBracketsSvg("var(--hh-accent)") +
              '<img src="' + item.icon + '" alt="' + item.title + '">' +
            '</div>' +
            '<div class="sim-hero-info">' +
              '<div class="sim-hero-top">' +
                '<span class="sim-hero-code">' + item.code + '</span>' +
                '<span class="sim-hero-keys">' + item.keys + '</span>' +
              '</div>' +
              '<div class="sim-hero-title-row">' +
                '<span class="sim-hero-title">' + item.title + '</span>' +
                '<span class="sim-hero-dots">' + dotsHtml + '</span>' +
              '</div>' +
              '<div class="sim-hero-rule"></div>' +
              '<div class="sim-hero-path">' + item.path + '</div>' +
              '<div class="sim-hero-specs">' + specsHtml + '</div>' +
            '</div>' +
          '</div>' +
          '<div class="sim-tile-grid">' + tilesHtml + '</div>' +
        '</div>' +
        simFooterHtml([
          { key: "A", label: "Select" },
          { key: "X", label: "Accent" },
          { key: "Y", label: "Saver" }
        ], isLight) +
      '</div>';

    host.querySelectorAll("[data-main-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.getAttribute("data-main-idx"));
        if (idx === mainIdx) {
          activateMainMenuItem();
        } else {
          mainIdx = idx;
          renderHandheldScreen();
        }
      });
      btn.addEventListener("dblclick", () => {
        mainIdx = Number(btn.getAttribute("data-main-idx"));
        activateMainMenuItem();
      });
    });
  }

  function renderExploreListScreen(host, isLight) {
    if (listView === "systems") {
      const cur = CONSOLES[consoleIdx];
      const rowsHtml = CONSOLES.map((sys, idx) =>
        '<button type="button" class="sim-list-row' + (idx === consoleIdx ? " is-focused" : "") + '" data-sys-idx="' + idx + '">' +
          rowFolderSvg() +
          '<span class="sim-row-text">' + sys.name + '</span>' +
        '</button>'
      ).join("");
      host.innerHTML =
        '<div class="sim-os">' +
          simHeaderHtml("Explore", isLight) +
          '<div class="sim-split">' +
            '<div class="sim-panel-box sim-list-col">' + rowsHtml + '</div>' +
            '<div class="sim-panel-box sim-card-col">' +
              '<div class="sim-card-hdr"><span>' + cur.official + '</span></div>' +
              '<div class="sim-card-stage"><img src="' + cur.img + '" alt="' + cur.official + '"></div>' +
              '<div class="sim-card-specs">' +
                '<div class="sim-card-tag">' + cur.code + '</div>' +
                '<div class="sim-card-line is-primary">CPU: ' + cur.cpu + '</div>' +
                '<div class="sim-card-line">VID: ' + cur.vid + '</div>' +
                '<div class="sim-card-line">SND: ' + cur.snd + '</div>' +
              '</div>' +
            '</div>' +
          '</div>' +
          simFooterHtml([
            { key: "A", label: "Open" },
            { key: "B", label: "Back" },
            { key: "X", label: "Carousel" },
            { key: "Y", label: "Collect" }
          ], isLight) +
        '</div>';

      host.querySelectorAll("[data-sys-idx]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const idx = Number(btn.getAttribute("data-sys-idx"));
          if (idx === consoleIdx) {
            listView = "games";
            gameIdx = 0;
            renderHandheldScreen();
          } else {
            consoleIdx = idx;
            renderHandheldScreen();
          }
        });
        btn.addEventListener("dblclick", () => {
          consoleIdx = Number(btn.getAttribute("data-sys-idx"));
          listView = "games";
          gameIdx = 0;
          renderHandheldScreen();
        });
      });
      return;
    }

    const isHistory = (listView === "history");
    const sys = CONSOLES[consoleIdx];
    const items = isHistory
      ? historyIds.map(findGameById).filter(Boolean)
      : sys.games.map((g) => Object.assign({ sysId: sys.id, sysShort: sys.short, sysImg: sys.img, sysOfficial: sys.official }, g));
    if (gameIdx >= items.length) gameIdx = Math.max(0, items.length - 1);
    const cur = items[gameIdx];
    const hdrTitle = isHistory ? "History" : sys.short + " Games";

    const rowsHtml = items.map((g, idx) =>
      '<button type="button" class="sim-list-row' + (idx === gameIdx ? " is-focused" : "") + '" data-game-idx="' + idx + '">' +
        rowCartSvg() +
        '<span class="sim-row-text">' + g.title + '</span>' +
        (isFavorite(g.id) ? '<span class="sim-row-star" title="In Favorites">★</span>' : '') +
      '</button>'
    ).join("");

    host.innerHTML =
      '<div class="sim-os">' +
        simHeaderHtml(hdrTitle, isLight) +
        '<div class="sim-split">' +
          '<div class="sim-panel-box sim-list-col">' + rowsHtml + '</div>' +
          '<div class="sim-panel-box sim-card-col">' +
            '<div class="sim-card-hdr"><span>' + cur.title.toUpperCase() + '</span></div>' +
            '<div class="sim-card-stage"><img src="' + cur.sysImg + '" alt="' + cur.sysOfficial + '"></div>' +
            '<div class="sim-card-specs">' +
              '<div class="sim-card-tag">' + cur.sysShort + '  •  ' + cur.year + (isFavorite(cur.id) ? '  •  ★ FAV' : '') + '</div>' +
              '<div class="sim-card-line is-primary">RUNNER: ' + activeRunner + ' (' + cur.core + ')</div>' +
              '<div class="sim-card-line">GENRE: ' + cur.genre + '</div>' +
              '<div class="sim-card-line">SYSTEM: ' + cur.sysOfficial + '</div>' +
            '</div>' +
          '</div>' +
        '</div>' +
        simFooterHtml([
          { key: "A", label: "Play" },
          { key: "B", label: isHistory ? "Menu" : "Systems" },
          { key: "X", label: activeRunner },
          { key: "Y", label: isFavorite(cur.id) ? "Unfav" : "Fav" }
        ], isLight) +
      '</div>';

    host.querySelectorAll("[data-game-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.getAttribute("data-game-idx"));
        if (idx === gameIdx) {
          const g = items[idx];
          const targetSys = CONSOLES.find((c) => c.id === g.sysId) || sys;
          launchGame(g, targetSys);
        } else {
          gameIdx = idx;
          renderHandheldScreen();
        }
      });
      btn.addEventListener("dblclick", () => {
        gameIdx = Number(btn.getAttribute("data-game-idx"));
        const g = items[gameIdx];
        const targetSys = CONSOLES.find((c) => c.id === g.sysId) || sys;
        launchGame(g, targetSys);
      });
    });
  }

  function renderCollectionScreen(host, isLight) {
    if (collIdx >= collections.length) collIdx = Math.max(0, collections.length - 1);
    const activeColl = collections[collIdx];
    const resolvedGames = activeColl.gameIds.map(findGameById).filter(Boolean);

    if (collView === "items") {
      if (collItemIdx >= resolvedGames.length) collItemIdx = Math.max(0, resolvedGames.length - 1);
      const cur = resolvedGames[collItemIdx];
      const rowsHtml = resolvedGames.length
        ? resolvedGames.map((g, idx) =>
            '<button type="button" class="sim-list-row' + (idx === collItemIdx ? " is-focused" : "") + '" data-citem-idx="' + idx + '">' +
              rowCartSvg() +
              '<span class="sim-row-text">' + g.title + '</span>' +
              '<span class="sim-row-star">' + g.sysShort + '</span>' +
            '</button>'
          ).join("")
        : '<div class="sim-card-line" style="padding:2cqw;">Empty collection — press Y in Explore to add titles.</div>';

      host.innerHTML =
        '<div class="sim-os">' +
          simHeaderHtml(activeColl.name, isLight) +
          '<div class="sim-split">' +
            '<div class="sim-panel-box sim-list-col">' + rowsHtml + '</div>' +
            '<div class="sim-panel-box sim-card-col">' +
              '<div class="sim-card-hdr"><span>' + (cur ? cur.title.toUpperCase() : activeColl.name.toUpperCase()) + '</span></div>' +
              '<div class="sim-card-stage">' + (cur ? '<img src="' + cur.sysImg + '" alt="' + cur.sysOfficial + '">' : '') + '</div>' +
              '<div class="sim-card-specs">' +
                '<div class="sim-card-tag">' + (cur ? (cur.sysShort + '  •  ' + cur.year) : '0 GAMES') + '</div>' +
                '<div class="sim-card-line is-primary">' + (cur ? ('CORE: ' + cur.core) : 'Add games with [Y]') + '</div>' +
                '<div class="sim-card-line">' + (cur ? ('GENRE: ' + cur.genre) : 'Collection ready') + '</div>' +
              '</div>' +
            '</div>' +
          '</div>' +
          simFooterHtml([
            { key: "A", label: "Play" },
            { key: "B", label: "Sets" },
            { key: "Y", label: "Remove" }
          ], isLight) +
        '</div>';

      host.querySelectorAll("[data-citem-idx]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const idx = Number(btn.getAttribute("data-citem-idx"));
          if (idx === collItemIdx && resolvedGames[idx]) {
            const g = resolvedGames[idx];
            const targetSys = CONSOLES.find((c) => c.id === g.sysId) || CONSOLES[0];
            launchGame(g, targetSys);
          } else {
            collItemIdx = idx;
            renderHandheldScreen();
          }
        });
      });
      return;
    }

    const layoutCounts = [4, 2, 1];
    const desired = layoutCounts[collLayoutIdx % layoutCounts.length];
    const tileCount = Math.max(1, Math.min(desired, resolvedGames.length || 1));
    const layoutClass = tileCount >= 4 ? "layout-4" : (tileCount >= 2 ? "layout-2" : "layout-1");
    const uniqueSystems = Array.from(new Set(resolvedGames.map((g) => g.sysShort))).join("  •  ") || "EMPTY";
    const countLabel = String(resolvedGames.length).padStart(2, "0") + " GAMES";

    const rowsHtml = collections.map((c, idx) =>
      '<button type="button" class="sim-list-row' + (idx === collIdx ? " is-focused" : "") + '" data-coll-idx="' + idx + '">' +
        rowFolderSvg() +
        '<span class="sim-row-text">' + c.name + ' (' + c.gameIds.length + ')</span>' +
      '</button>'
    ).join("");

    const tilesHtml = resolvedGames.slice(0, tileCount).map((g) =>
      '<div class="sim-collage-tile">' +
        '<img src="' + g.sysImg + '" alt="' + g.sysOfficial + '">' +
        '<span class="sim-collage-badge">' + g.sysShort + '</span>' +
      '</div>'
    ).join("");

    host.innerHTML =
      '<div class="sim-os">' +
        simHeaderHtml("Collection", isLight) +
        '<div class="sim-split">' +
          '<div class="sim-panel-box sim-list-col">' + rowsHtml + '</div>' +
          '<div class="sim-panel-box sim-card-col">' +
            '<div class="sim-card-hdr"><span>COLLECTION  •  ' + activeColl.name.toUpperCase() + '</span></div>' +
            '<div class="sim-card-stage sim-collage-stage" id="sim-collage-stage" title="Click or press X to cycle collage layout">' +
              '<div class="sim-collage-grid ' + layoutClass + '">' + tilesHtml + '</div>' +
            '</div>' +
            '<div class="sim-coll-meta">' +
              '<div style="min-width:0;">' +
                '<div class="sim-coll-title">' + activeColl.name + '</div>' +
                '<div class="sim-coll-systems">' + uniqueSystems + '</div>' +
              '</div>' +
              '<span class="sim-coll-pill">' + countLabel + '</span>' +
            '</div>' +
          '</div>' +
        '</div>' +
        simFooterHtml([
          { key: "A", label: "Open" },
          { key: "B", label: "Back" },
          { key: "X", label: tileCount === 4 ? "2x2" : (tileCount === 2 ? "2-Tile" : "1-Tile") },
          { key: "Y", label: "New" }
        ], isLight) +
      '</div>';

    host.querySelectorAll("[data-coll-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.getAttribute("data-coll-idx"));
        if (idx === collIdx) {
          collView = "items";
          collItemIdx = 0;
          renderHandheldScreen();
        } else {
          collIdx = idx;
          renderHandheldScreen();
        }
      });
    });
    const stageEl = document.getElementById("sim-collage-stage");
    if (stageEl) {
      stageEl.style.cursor = "pointer";
      stageEl.addEventListener("click", () => cycleCollageLayout(1));
    }
  }

  function getPicklesItems() {
    return [
      { id: "resume", label: "Resume", val: activeGame.title },
      { id: "state", label: "Game State", val: "Slot " + picklesSlot },
      { id: "netplay", label: "Network Play", val: picklesNetplay ? "Host Ready" : "Off" },
      { id: "cheats", label: "Cheats", val: picklesCheats ? "1 Enabled" : "0 Active" },
      { id: "switch", label: "Content Switch", val: "Explore" },
      { id: "settings", label: "Settings", val: picklesScale },
      { id: "info", label: "Information", val: activeGame.core },
      { id: "restart", label: "Restart", val: "Reset" }
    ];
  }

  function renderPicklesScreen(host, isLight) {
    const items = getPicklesItems();
    const rowsHtml = items.map((it, idx) =>
      '<button type="button" class="sim-pickles-row' + (idx === picklesIdx ? " is-focused" : "") + '" data-pickles-idx="' + idx + '">' +
        '<span class="sim-pickles-left">' + picklesIconSvg(it.id) + '<span>' + it.label + '</span></span>' +
        '<span class="sim-pickles-val">' + it.val + '</span>' +
      '</button>'
    ).join("");

    host.innerHTML =
      '<div class="sim-os">' +
        '<img class="sim-pickles-bg" src="assets/screens/gameplay_bg.png" alt="">' +
        simHeaderHtml("Pause", isLight) +
        '<div class="sim-pickles-list">' + rowsHtml + '</div>' +
        simFooterHtml([
          { key: "A", label: "Select" },
          { key: "B", label: "Resume" },
          { key: "X", label: "Save" },
          { key: "Y", label: "Load" }
        ], isLight) +
      '</div>';

    host.querySelectorAll("[data-pickles-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.getAttribute("data-pickles-idx"));
        if (idx === picklesIdx) {
          activatePicklesItem();
        } else {
          picklesIdx = idx;
          renderHandheldScreen();
        }
      });
      btn.addEventListener("dblclick", () => {
        picklesIdx = Number(btn.getAttribute("data-pickles-idx"));
        activatePicklesItem();
      });
    });
  }

  function getWizardConfig() {
    if (wizardStep === "exploreMode") {
      return {
        title: "NeoRetro Explore View Mode",
        sub: "Profile: " + wizardProfile + ". Pick how Explore displays consoles and games:",
        opts: [
          { id: "hybrid", label: "Hybrid (Console Carousel + List)" },
          { id: "carousel", label: "Full Carousel (Systems & Games)" },
          { id: "list", label: "Classic Dual-Column List" },
          { id: "back", label: "← Back to Profile" }
        ]
      };
    }
    if (wizardStep === "custom") {
      return {
        title: "Custom Companion Modules",
        sub: "Press A or ◀/▶ to toggle modules for RG 40XX H:",
        isCustom: true,
        opts: wizardModules.map((m) => ({ id: m.id, label: m.name, on: m.on })).concat([
          { id: "continue", label: "Apply & Choose Explore Mode →" }
        ])
      };
    }
    return {
      title: "NeoRetro Companion Profile",
      sub: "Detected ANBERNIC RG 40XX H (640x480). Choose setup profile (re-run anytime to change):",
      opts: [
        { id: "lite", label: "Lite (Art Only, No Daemons)" },
        { id: "full", label: "Full (All Modules)" },
        { id: "custom", label: "Custom (Pick Modules)" },
        { id: "cancel", label: "Cancel" }
      ]
    };
  }

  function renderWizardScreen(host, isLight) {
    const cfg = getWizardConfig();
    if (wizardIdx >= cfg.opts.length) wizardIdx = cfg.opts.length - 1;
    const mutedNav = isLight ? "#6c6076" : "#aca3ce";

    const optsHtml = cfg.opts.map((opt, idx) => {
      const foc = idx === wizardIdx ? " is-focused" : "";
      if (cfg.isCustom && opt.id !== "continue") {
        return (
          '<button type="button" class="sim-wiz-opt is-custom' + foc + '" data-wiz-idx="' + idx + '">' +
            '<span>' + opt.label + '</span>' +
            '<span class="sim-wiz-badge">' + (opt.on ? "ON" : "OFF") + '</span>' +
          '</button>'
        );
      }
      return '<button type="button" class="sim-wiz-opt' + foc + '" data-wiz-idx="' + idx + '">' + opt.label + '</button>';
    }).join("");

    host.innerHTML =
      '<div class="sim-os">' +
        '<div class="sim-wiz-backdrop">' +
          simHeaderHtml("Task Toolkit", isLight) +
          '<div class="sim-split">' +
            '<div class="sim-panel-box sim-list-col">' +
              '<div class="sim-list-row is-focused">' + rowFolderSvg() + '<span class="sim-row-text">NeoRetro - Setup & Personalize</span></div>' +
              '<div class="sim-list-row">' + rowFolderSvg() + '<span class="sim-row-text">NeoRetro - Explore View Mode</span></div>' +
              '<div class="sim-list-row">' + rowFolderSvg() + '<span class="sim-row-text">NeoRetro - Day/Night Switch</span></div>' +
              '<div class="sim-list-row">' + rowFolderSvg() + '<span class="sim-row-text">NeoRetro - Uninstall & Restore</span></div>' +
            '</div>' +
            '<div class="sim-panel-box sim-card-col">' +
              '<div class="sim-card-hdr"><span>NEORETRO COMPANION</span></div>' +
              '<div class="sim-card-stage"><img src="assets/icons/icon_apps.png" alt=""></div>' +
            '</div>' +
          '</div>' +
        '</div>' +
        '<div class="sim-wiz-layer">' +
          '<div class="sim-wiz-modal">' +
            '<div class="sim-wiz-title">' + cfg.title + '</div>' +
            '<div class="sim-wiz-rule"></div>' +
            '<div class="sim-wiz-sub">' + cfg.sub + '</div>' +
            '<div class="sim-wiz-rule"></div>' +
            '<div class="sim-wiz-opts">' + optsHtml + '</div>' +
            '<div class="sim-wiz-rule"></div>' +
            '<div class="sim-wiz-ftr">' +
              '<span class="sim-ftr-item">' + ftrCircleSvg("A", "var(--hh-accent)") + '<span>' + (cfg.isCustom ? "Toggle" : "Select") + '</span></span>' +
              '<span class="sim-ftr-item">' + ftrCircleSvg("B", mutedNav) + '<span>' + (wizardStep === "profile" ? "Cancel" : "Back") + '</span></span>' +
            '</div>' +
          '</div>' +
        '</div>' +
      '</div>';

    host.querySelectorAll("[data-wiz-idx]").forEach((btn) => {
      btn.addEventListener("click", () => {
        wizardIdx = Number(btn.getAttribute("data-wiz-idx"));
        activateWizardOption();
      });
    });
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
      const bracketCol = isLight ? "rgba(166, 61, 54, 0.73)" : "rgba(226, 121, 150, 0.69)";
      host.innerHTML =
        '<div class="sim-carousel">' +
          simHeaderHtml("Explore", isLight) +
          '<div class="sim-stage">' +
            '<button type="button" class="sim-neighbor" data-step="-1" aria-label="' + prev.name + '"><img src="' + prev.img + '" alt="' + prev.name + '"></button>' +
            '<div class="sim-pedestal" id="sim-pedestal-btn" role="button" tabindex="0" aria-label="Open ' + cur.name + '">' +
              pedestalBracketsSvg(bracketCol) +
              '<span class="sim-ped-tag">' + cur.tag + '</span>' +
              '<img src="' + cur.img + '" alt="' + cur.name + '">' +
            '</div>' +
            '<button type="button" class="sim-neighbor" data-step="1" aria-label="' + next.name + '"><img src="' + next.img + '" alt="' + next.name + '"></button>' +
          '</div>' +
          '<div class="sim-label">' + cur.name + '</div>' +
          simFooterHtml([
            { key: "A", label: "Open" },
            { key: "B", label: "Back" },
            { key: "X", label: "List" },
            { key: "M", label: "Menu" }
          ], isLight) +
        '</div>';
      host.querySelectorAll("[data-step]").forEach((b) => {
        b.addEventListener("click", () => {
          consoleIdx = (consoleIdx + Number(b.getAttribute("data-step")) + CONSOLES.length) % CONSOLES.length;
          renderHandheldScreen();
        });
      });
      const ped = document.getElementById("sim-pedestal-btn");
      if (ped) {
        ped.addEventListener("click", () => handleInput("a"));
      }
      updateDemoHint();
      return;
    }

    if (currentScreen === "main") {
      renderMainMenuScreen(host, isLight);
      updateDemoHint();
      return;
    }

    if (currentScreen === "list") {
      renderExploreListScreen(host, isLight);
      updateDemoHint();
      return;
    }

    if (currentScreen === "collection") {
      renderCollectionScreen(host, isLight);
      updateDemoHint();
      return;
    }

    if (currentScreen === "pickles") {
      renderPicklesScreen(host, isLight);
      updateDemoHint();
      return;
    }

    if (currentScreen === "wizard") {
      renderWizardScreen(host, isLight);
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
      const wakeLabel = currentLang === "ru" ? "Нажмите любую кнопку" : "Press any button to wake";
      host.innerHTML =
        '<div class="sim-screensaver-wrap" id="sim-saver-wake">' +
          '<video class="hh-real-video" autoplay muted loop playsinline>' +
            '<source src="' + vidSrc + '" type="video/mp4">' +
          '</video>' +
          '<span class="sim-screensaver-hint">' + wakeLabel + '</span>' +
        '</div>';
      const wakeEl = document.getElementById("sim-saver-wake");
      if (wakeEl) wakeEl.addEventListener("click", () => setScreen(lastNonSaverScreen || "carousel"));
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
      wizardIdx = 1;
      setScreen("wizard");
    } else if (id === "info") {
      showToast("RG 40XX H • muOS 2606.0 • SoC 49°C • 5.0% decode");
    } else if (id === "config") {
      cycleAccent();
    } else if (id === "reboot") {
      showToast(currentLang === "ru" ? "Фронтенд muOS перезагружен (0 ошибок)" : "muOS Frontend reloaded cleanly");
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
    renderHandheldScreen();
    showToast((currentLang === "ru" ? "Коллаж: " : "Collage: ") + labels[collLayoutIdx]);
  }

  function activatePicklesItem() {
    const items = getPicklesItems();
    const id = items[picklesIdx].id;
    if (id === "resume") {
      setScreen("hud");
      showToast((currentLang === "ru" ? "Продолжить: " : "Resumed: ") + activeGame.title);
    } else if (id === "state") {
      showToast((currentLang === "ru" ? "Сохранено • Слот " : "State Saved • Slot ") + picklesSlot);
    } else if (id === "netplay") {
      picklesNetplay = !picklesNetplay;
      renderHandheldScreen();
      showToast("Netplay: " + (picklesNetplay ? "Local Host Ready" : "Off"));
    } else if (id === "cheats") {
      picklesCheats = !picklesCheats;
      renderHandheldScreen();
      showToast("Cheats: " + (picklesCheats ? "1 Enabled" : "0 Active"));
    } else if (id === "switch") {
      listView = "games";
      setScreen("list");
    } else if (id === "settings") {
      picklesScale = picklesScale === "Integer" ? "4:3 Aspect" : "Integer";
      renderHandheldScreen();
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
        wizardProfile = "Custom";
        wizardStep = "custom";
        wizardIdx = 0;
        renderHandheldScreen();
        return;
      }
      wizardProfile = opt.id === "lite" ? "Lite" : "Full";
      wizardStep = "exploreMode";
      wizardIdx = 0;
      renderHandheldScreen();
      return;
    }
    if (wizardStep === "custom") {
      if (opt.id === "continue") {
        wizardStep = "exploreMode";
        wizardIdx = 0;
        renderHandheldScreen();
      } else {
        const mod = wizardModules.find((m) => m.id === opt.id);
        if (mod) {
          mod.on = !mod.on;
          renderHandheldScreen();
        }
      }
      return;
    }
    if (wizardStep === "exploreMode") {
      if (opt.id === "back") {
        wizardStep = "profile";
        wizardIdx = 1;
        renderHandheldScreen();
        return;
      }
      wizardExplorePref = opt.id;
      const modeName = opt.id === "hybrid" ? "Hybrid" : (opt.id === "carousel" ? "Full Carousel" : "Classic List");
      if (opt.id === "list") {
        listView = "systems";
        setScreen("list");
      } else {
        setScreen("carousel");
      }
      showToast(wizardProfile + " + " + modeName + (currentLang === "ru" ? " применено" : " applied"));
    }
  }

  function stepHudKind(delta) {
    const kinds = ["volume", "bright", "battery"];
    currentHudKind = kinds[(kinds.indexOf(currentHudKind) + delta + kinds.length) % kinds.length];
    renderHandheldScreen();
  }

  function handleInput(action) {
    if (currentScreen === "screensaver") {
      setScreen(lastNonSaverScreen || "carousel");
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
        wizardIdx = 1;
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
        setScreen("carousel");
      } else {
        setScreen("main");
      }
      return;
    }

    if (currentScreen === "carousel") {
      if (action === "left") {
        consoleIdx = (consoleIdx - 1 + CONSOLES.length) % CONSOLES.length;
        renderHandheldScreen();
      } else if (action === "right") {
        consoleIdx = (consoleIdx + 1) % CONSOLES.length;
        renderHandheldScreen();
      } else if (action === "up" || action === "down") {
        showToast(currentLang === "ru" ? "Используйте ◀ / ▶ для выбора • A открыть" : "Use ◀ / ▶ to browse • A to open");
      } else if (action === "a") {
        listView = "games";
        gameIdx = 0;
        setScreen("list");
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
        mainIdx = (mainIdx - 1 + MAIN_MENU_ITEMS.length) % MAIN_MENU_ITEMS.length;
        renderHandheldScreen();
      } else if (action === "right") {
        mainIdx = (mainIdx + 1) % MAIN_MENU_ITEMS.length;
        renderHandheldScreen();
      } else if (action === "up" || action === "down") {
        mainIdx = (mainIdx + 4) % MAIN_MENU_ITEMS.length;
        renderHandheldScreen();
      } else if (action === "a") {
        activateMainMenuItem();
      } else if (action === "b") {
        setScreen("carousel");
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
          consoleIdx = (consoleIdx - 1 + CONSOLES.length) % CONSOLES.length;
          renderHandheldScreen();
        } else if (action === "down") {
          consoleIdx = (consoleIdx + 1) % CONSOLES.length;
          renderHandheldScreen();
        } else if (action === "left") {
          consoleIdx = (consoleIdx - 4 + CONSOLES.length) % CONSOLES.length;
          renderHandheldScreen();
        } else if (action === "right") {
          consoleIdx = (consoleIdx + 4) % CONSOLES.length;
          renderHandheldScreen();
        } else if (action === "a") {
          listView = "games";
          gameIdx = 0;
          renderHandheldScreen();
        } else if (action === "b") {
          setScreen("main");
        } else if (action === "x") {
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
          gameIdx = (gameIdx - 1 + items.length) % items.length;
          renderHandheldScreen();
        } else if (action === "down") {
          gameIdx = (gameIdx + 1) % items.length;
          renderHandheldScreen();
        } else if (action === "left" && !isHistory) {
          consoleIdx = (consoleIdx - 1 + CONSOLES.length) % CONSOLES.length;
          gameIdx = 0;
          renderHandheldScreen();
        } else if (action === "right" && !isHistory) {
          consoleIdx = (consoleIdx + 1) % CONSOLES.length;
          gameIdx = 0;
          renderHandheldScreen();
        } else if (action === "a") {
          const g = items[gameIdx];
          const targetSys = CONSOLES.find((c) => c.id === (g.sysId || sys.id)) || sys;
          launchGame(g, targetSys);
        } else if (action === "b") {
          if (isHistory) {
            listView = "systems";
            setScreen("main");
          } else {
            listView = "systems";
            renderHandheldScreen();
          }
        } else if (action === "x") {
          activeRunner = activeRunner === "Pickles" ? "RetroArch" : "Pickles";
          renderHandheldScreen();
          showToast((currentLang === "ru" ? "Раннер: " : "Runner: ") + activeRunner);
        } else if (action === "y") {
          toggleFavorite(items[gameIdx].id);
        }
      }
      return;
    }

    if (currentScreen === "collection") {
      if (collView === "root") {
        if (action === "up") {
          collIdx = (collIdx - 1 + collections.length) % collections.length;
          renderHandheldScreen();
        } else if (action === "down") {
          collIdx = (collIdx + 1) % collections.length;
          renderHandheldScreen();
        } else if (action === "left") {
          cycleCollageLayout(-1);
        } else if (action === "right" || action === "x") {
          cycleCollageLayout(1);
        } else if (action === "a") {
          collView = "items";
          collItemIdx = 0;
          renderHandheldScreen();
        } else if (action === "b") {
          setScreen("main");
        } else if (action === "y") {
          const existing = collections.findIndex((c) => c.id === "weekend");
          if (existing === -1) {
            collections.push({ id: "weekend", name: "Weekend Picks", gameIds: ["fc-alwa", "gba-cel", "md-xc", "n64-jam"] });
            collIdx = collections.length - 1;
            renderHandheldScreen();
            showToast(currentLang === "ru" ? "Создана коллекция Weekend Picks" : "Created Weekend Picks collection");
          } else {
            collections.splice(existing, 1);
            collIdx = Math.min(collIdx, collections.length - 1);
            renderHandheldScreen();
            showToast(currentLang === "ru" ? "Удалена коллекция Weekend Picks" : "Removed Weekend Picks");
          }
        }
      } else {
        const activeColl = collections[collIdx];
        const items = activeColl.gameIds.map(findGameById).filter(Boolean);
        if (action === "up" && items.length) {
          collItemIdx = (collItemIdx - 1 + items.length) % items.length;
          renderHandheldScreen();
        } else if (action === "down" && items.length) {
          collItemIdx = (collItemIdx + 1) % items.length;
          renderHandheldScreen();
        } else if (action === "a" && items[collItemIdx]) {
          const g = items[collItemIdx];
          const targetSys = CONSOLES.find((c) => c.id === g.sysId) || CONSOLES[0];
          launchGame(g, targetSys);
        } else if (action === "b") {
          collView = "root";
          renderHandheldScreen();
        } else if (action === "y" && items[collItemIdx]) {
          const removed = items[collItemIdx];
          activeColl.gameIds.splice(collItemIdx, 1);
          renderHandheldScreen();
          showToast((currentLang === "ru" ? "Убрано: " : "Removed: ") + removed.title);
        }
      }
      return;
    }

    if (currentScreen === "pickles") {
      const items = getPicklesItems();
      if (action === "up") {
        picklesIdx = (picklesIdx - 1 + items.length) % items.length;
        renderHandheldScreen();
      } else if (action === "down") {
        picklesIdx = (picklesIdx + 1) % items.length;
        renderHandheldScreen();
      } else if (action === "left" || action === "right") {
        const curId = items[picklesIdx].id;
        if (curId === "state") {
          picklesSlot = ((picklesSlot - 1 + (action === "right" ? 1 : -1) + 4) % 4) + 1;
          renderHandheldScreen();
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
        wizardIdx = (wizardIdx - 1 + cfg.opts.length) % cfg.opts.length;
        renderHandheldScreen();
      } else if (action === "down") {
        wizardIdx = (wizardIdx + 1) % cfg.opts.length;
        renderHandheldScreen();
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
          wizardIdx = 1;
          renderHandheldScreen();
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
        setScreen("list");
      } else if (action === "y") {
        setScreen("screensaver");
      }
    }
  }

  function triggerVolume(delta) {
    if (currentScreen === "screensaver") {
      setScreen(lastNonSaverScreen || "carousel");
    }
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
      "assets/icons/icon_explore.png", "assets/icons/icon_collection.png",
      "assets/icons/icon_history.png", "assets/icons/icon_apps.png",
      "assets/icons/icon_info.png", "assets/icons/icon_config.png",
      "assets/icons/icon_reboot.png", "assets/icons/icon_shutdown.png",
      "assets/consoles/fc.png", "assets/consoles/sfc.png", "assets/consoles/gba.png", "assets/consoles/md.png",
      "assets/consoles/ps.png", "assets/consoles/n64.png", "assets/consoles/dos.png", "assets/consoles/doom.png",
      "assets/screens/gameplay_bg.png",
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
        const scr = btn.getAttribute("data-demo-screen");
        if (scr === "list") listView = "systems";
        if (scr === "collection") collView = "root";
        if (scr === "wizard") { wizardStep = "profile"; wizardIdx = 1; }
        setScreen(scr);
      });
    });
    document.querySelectorAll("[data-demo-accent]").forEach((btn) => {
      btn.addEventListener("click", () => setAccent(btn.getAttribute("data-demo-accent")));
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
      const el = document.getElementById(entry[0]);
      if (el) el.addEventListener("click", entry[1]);
    });

    const demoCard = document.getElementById("live-demo");
    if (demoCard) {
      demoCard.addEventListener("keydown", (e) => {
        if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA")) return;
        const k = e.key;
        if (k === "ArrowLeft") { e.preventDefault(); flashHit("btn-prev-console"); handleInput("left"); }
        else if (k === "ArrowRight") { e.preventDefault(); flashHit("btn-next-console"); handleInput("right"); }
        else if (k === "ArrowUp") { e.preventDefault(); flashHit("btn-dpad-up"); handleInput("up"); }
        else if (k === "ArrowDown") { e.preventDefault(); flashHit("btn-dpad-down"); handleInput("down"); }
        else if (k === "Enter" || k === "z" || k === "Z") {
          if (e.target && e.target.tagName === "BUTTON" && k === "Enter") return;
          e.preventDefault(); flashHit("btn-a"); handleInput("a");
        }
        else if (k === "Escape" || k === "Backspace") { e.preventDefault(); flashHit("btn-b"); handleInput("b"); }
        else if (k === "x" || k === "X") { e.preventDefault(); flashHit("btn-x"); handleInput("x"); }
        else if (k === "y" || k === "Y") { e.preventDefault(); flashHit("btn-y"); handleInput("y"); }
        else if (k === "m" || k === "M") { e.preventDefault(); flashHit("btn-menu"); handleInput("m"); }
        else if (k === "-" || k === "_") { e.preventDefault(); triggerVolume(-1); }
        else if (k === "=" || k === "+") { e.preventDefault(); triggerVolume(1); }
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
