# NeoRetro for muOS

**English** | [Русский](README.ru.md) · [Live Demo & Landing](https://websanya.github.io/muos-neoretro/) · [muos-observer Telemetry](https://websanya.github.io/muos-observer/)

![NeoRetro Dark & Light for muOS Andromeda](assets/previews/social-preview-1280x640.png)

NeoRetro (`v1.2.1`) is a Dark and Light theme pair for muOS 2606.0 Andromeda+, with an optional on-device Companion pack.

Both themes ship dedicated layouts for all 5 native muOS resolutions (`640×480` to `1280×720`) with *IBM Plex Sans* and *JetBrains Mono* fonts. Together, both themes include 6 color alternates with matching stick RGB configs, 1,094 custom monochrome menu glyphs, compact volume and brightness bars, opaque `0..9` in-game HUDs over Pickles and RetroArch, and classic List Explore out of the box (with a 3-slot horizontal Explore carousel enabled via Companion's `Explore View Mode`).

---

## Core themes (standalone)

`NeoRetro-Dark.muxthm` and `NeoRetro-Light.muxthm` contain standard muOS theme files and `rgb/` (`rgbconf.sh`) stick lighting configs only. Neither archive bundles Companion scripts or background daemons.

- `NeoRetro Dark` pairs a `#141122` dark plum background, `#201B36` panels, and 3-layer borders with rose, cyan, or amber accents (`Dark`, `Dark_Cyan`, `Dark_Amber`). `NeoRetro Light` pairs a `#F4EDE0` off-white paper background, `#FFFDF7` panels, and muted taupe borders with terracotta, jade, or cobalt accents (`Light`, `Light_Jade`, `Light_Cobalt`) for daylight use. Every variant under `alternate/` includes a matching `rgbconf.sh` stick config.
- 1,094 custom monochrome outline SVG icons cover 100% of the official muOS `glyph/` manifest across Settings, Apps, Archive Manager, Task Toolkit, Pickles, and Tools, so no menu falls back to blank or mismatched stock icons.
- Pickles inherits the active muOS theme automatically. `Explore`, `Collection`, and `History` bake a right-hand box-art frame into `wall/muxplore.png`, so standard scraped covers from Scrappy, Artie, Boxart Buddy, or Skraper sit inside a matching frame next to pre-framed NeoRetro cards.
- Weblate-friendly Main Menu showcase: upper `muxlaunch` banner leaves the title slot open for LVGL's live translated `CURRENT_ITEM_LABEL` and keeps zero hardcoded English text (pass `--showcase-style en-specs` to `build-theme.py` if you prefer the legacy English 2×2 spec card).
- `<W>x<H>/overlay/{volume,bright,battery}/` ships solid opaque (`alpha = 255`) `0..9` PNG HUD indicator sets across all 5 resolutions, so gameplay never bleeds through over Pickles or RetroArch (`#161224` on Dark, `#EAE0D0` with a 1px outer hairline on Light). In frontend menus, the centered `[bar]` widget uses Andromeda's per-resolution `BAR_WIDTH` and `BAR_HEIGHT` keys for volume and brightness adjustments.
- Explore opens as a classic dual-column list. The 3-slot horizontal carousel from `v1.1.0` (`ROW_COUNT = 1`, `COLUMN_COUNT = 3`, `NAVIGATION_TYPE = 0`) ships as `scheme/muxplore_carousel.ini` with its own `wall/muxplore_carousel.png` backdrop (warm cream on Light, soft radial glow on Dark). Companion's Explore View Mode switches it on, since the carousel needs console art that only Companion renders (muOS 2606.0 shows a theme grid on the ROMS root even with Grid Mode off).
- `muxlaunch.mp4` is a six-second native-resolution MPEG-4 loop at 10 fps (about 49 KB at `640×480`). The theme includes `muxlaunch.png` as a static fallback and leaves animated backgrounds off on every other screen.
- Both themes bundle a 21-second 12fps `MPEG-4` 7-console `screensaver.mp4` reel with `out-in` transitions and stationary `4×4` Bayer dithering (removing dark-mode banding, with a `screensaver.png` fallback), short WAV UI clicks, and a background track (`music/neoretro_studio.ogg`).

![NeoRetro Native 5-Resolution Layouts](assets/previews/multi-res-gallery.png)

### Screenshots from Anbernic RG 40XX H (`640×480`)

![NeoRetro Live Captures on Anbernic RG 40XX H](assets/previews/live-rg40xxh-overview.png)

![Pickles, Opaque HUD Overlay & Companion Setup on Anbernic RG 40XX H](assets/previews/pickles-and-overlays-live.png)

![NeoRetro v1.1.0 Horizontal Explore Carousel & Compact Menu Bar on RG 40XX H](assets/previews/v1.1-carousel-and-bar-live.png)

![NeoRetro v1.2.0 RetroArch Theme Sync (Ozone, XMB, and RGUI in Dark & Light) on RG 40XX H](assets/previews/v1.2-retroarch-themes-live.png)

> I tested NeoRetro live on an Anbernic RG 40XX H (`640×480`), covering Dark and Light Pickles pause menus, the horizontal `Explore` carousel, opaque `0..9` volume HUD overlays over gameplay, all 6 RetroArch theme modes (`Ozone`, `XMB`, and `RGUI` in Dark and Light) with exact 33-key rollback, all 8 Companion Task Toolkit scripts (`Art Only / Full Setup / Custom Setup`), 1,094 custom menu glyphs, and all 5 resolution layouts via muOS FAQ #48 folder switching. Real-device screenshots from `720×480`, `720×720`, `1024×768`, and `1280×720` owners are welcome in Issues or PRs.

---

## Supported devices & native resolutions

| Resolution | Aspect | Supported muOS handhelds | Layout geometry |
| :--- | :---: | :--- | :--- |
| **`640×480`** | `4:3` | Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX | `12px` margin, `8px` gutter, `148×95` tiles, `320×40` bar, 8-row lists |
| **`720×480`** | `3:2` | Anbernic RG34XX, RG34XX SP (and RG SP) | `12px` margin, `8px` gutter, `168×95` tiles, `320×40` bar, `344/344` split |
| **`720×720`** | `1:1` | Anbernic RG CubeXX | `12px` margin, `8px` gutter, `168×168` tiles, `360×44` bar, 11-row lists |
| **`1024×768`** | `4:3` | TrimUI Brick | `14px` margin, `12px` gutter, `240×154` tiles, `512×64` bar, `1.6×` HiDPI fonts |
| **`1280×720`** | `16:9` | TrimUI Smart Pro & Mini-HDMI TV output | `14px` margin, `12px` gutter, `304×150` tiles, `480×60` bar, `620/620` split |

---

## Installation

### 1. Core themes (standalone)

#### Option A: install from [GitHub Releases](https://github.com/websanya/muos-neoretro/releases)
1. Download `NeoRetro-Dark.muxthm`, `NeoRetro-Light.muxthm`, or both.
2. Copy the file(s) to `SD1/ARCHIVE/` or `SD2/ARCHIVE/`.
3. On your handheld, open **Applications -> Archive Manager** and install the theme files.
4. Select the theme under **Configuration -> Customisation -> Theme Picker** (accent variants are under **Alternative Theme**).

#### Option B: on-device via Theme Download *(pending `theme.muos.dev` catalog approval)*
1. Open **Configuration -> Customisation -> Theme Picker -> Theme Download**.
2. Download **NeoRetro Dark**, **NeoRetro Light**, or both.

---

### 2. Optional: `NeoRetro Companion` (`NeoRetro-Companion.muxzip`)

Companion uses POSIX `#!/bin/sh` scripts, the Python 3.11 standard library built into muOS Andromeda, and on-device ImageMagick (`/usr/bin/magick`). Companion needs no pip packages, compiled binaries, or SSH. Every task runs inside muOS's `Task Toolkit` (`TASK_PROMPT`) and backs up any existing file before making changes.

#### Installing Companion
1. Download `NeoRetro-Companion.muxzip` from [GitHub Releases](https://github.com/websanya/muos-neoretro/releases) and copy it to `ARCHIVE/`.
2. Install via **Applications -> Archive Manager**, then run **Applications -> Task Toolkit -> `NeoRetro - Setup & Personalize`**.

#### `Art Only / Full Setup / Custom Setup` menu

You can re-run `NeoRetro - Setup & Personalize` anytime to change profiles or options:
- `Art Only (No Background Tasks)`: Installs static hardware artwork and console folder cards across all 82 official muOS platforms only. Leaves `user_init` untouched (or restores your backed-up `user_init`) and stops any running collection watcher.
- `Full Setup (Recommended)`: Turns on every module below.
- `Custom Setup`: Lets you toggle each module on or off and set the Day/Night schedule (`07:00-20:00`, `06:00-19:00`, `08:00-21:00`, `Manual Only`, or `Off`), Dark/Light accent pair (`Rose/Terracotta`, `Cyan/Jade`, `Amber/Cobalt`), night stick LED mode (`Dim 7% Glow`, `Turn LEDs Off`, or `Keep Theme / External RGB`), optional night screen warmth sync, Explore view mode, optional RetroArch theme sync (`Ozone`, `XMB`, `RGUI`), and visual/scraper options.

#### Companion modules (8 Task Toolkit scripts)

| Module / Task | What it does |
| :--- | :--- |
| **Device Personalizer** | Reads `/opt/muos/device/config/` and tailors `bootlogo`, charging screen, transition splashes, `screensaver.png`, the Main Menu `Explore Content` hero/grid icon, and the `PortMaster` folder card for 12 Anbernic & TrimUI handhelds (with a generic fallback for other boards). |
| **Smart Folder Art (82 platforms)** | Reads `core.cfg` mappings and ROM directories on SD1/SD2 to match console spec cards (`CPU`, `Video`, `Audio`, `Year`) across all 82 official muOS platforms (100% of `folder.json`, from Famicom and Neo Geo CD to Wii and PICO-8) plus a generic NeoRetro fallback card for custom folders, backing up existing `Folder/box*` PNGs first. The cards are full-screen overlays, so when your box art settings would shift them, Setup switches to `Fullscreen + Behind`, `Middle Right`, and `Box Art Padding` off (`boxart_geometry.py`). Uninstall restores your values. |
| **Explore View Mode** | Run `NeoRetro - Explore View Mode` to switch between List (classic dual-pane), Hybrid (horizontal console carousel on root + fast game lists inside systems via tracked `.nogrid` markers), and Full Carousel (both consoles and games). Renders paired `<name>.png` side cards and `<name>_focused.png` framed center cards with release years (`16-BIT • 1990`) and true-aspect game covers, and keeps those card sets synced when switching Dark/Light. |
| **Live Collection Daemon (`inotify`)** | Idles at `0%` CPU via blocking Linux `inotify` + `select()`, pauses while Pickles, RetroArch, or standalone emulators run, and rebuilds `1-4` tile collage cards in `~1-1.5s` when collections change. Works with pre-framed NeoRetro cards and standard Scrappy / Artie / Boxart Buddy box art. |
| **Collection Customizer** | `Task Toolkit` editor (`NeoRetro - Customize Collection`): override accent color, `1..4` tile layout, pinned games, and subtitle text per collection via `.neoretro.json`. |
| **Day/Night Switcher & Night RGB** | Switches Dark and Light themes (and swaps `box_dark` / `box_light`, `grid_dark` / `grid_light`, `wall/muxplore.png`, `scheme/muxplore.ini`, and RetroArch themes when enabled) on schedule or via `NeoRetro - Toggle Dark & Light` with live step-by-step progress for offline/no-RTC handhelds. Preserves your accent pair (`Rose/Terracotta`, `Cyan/Jade`, `Amber/Cobalt`) in `active.txt` and tints stick LEDs to match. Between `23:00` and `07:00`, dims or turns off stick LEDs, yielding to RGB Suite when `Lights Mode = External`. |
| **RetroArch Theme Sync** | Opt-in task (`NeoRetro - RetroArch Theme`) and Setup option in `Custom Setup` (enabled in `Full Setup`, off in `Art Only`) styling `Ozone`, `XMB`, and `RGUI` in Dark and Light across all 3 accent pairs, preserving your active `menu_driver` by default without touching core overrides or remaps. Bundles `IBMPlexSans-SemiBold.ttf`, 6 `RGUI` `.cfg` presets (split header/cursor accents, 1-tile border, light letterpress shadows), 30 native-res `XMB` silk-wave wallpapers with PSP `1.5x` handheld scale and `automatic` line-art icons, and runtime-probed `Ozone` themes (built-in `Dracula` / `Nord` / `Gruvbox Dark` / warm `Solarized Light` on RetroArch 1.22.2, or experimental `ozone_omarchy.cfg` when explicitly opted in). |
| **Visual Polish & Scraper Templates** | Optionally sets `boxarttransition = 13` (stops blanking during fast scrolling) and `savescreenshot = 0`, installs 5-resolution Scrappy XML templates and Artie PNG masks (also compatible with Boxart Buddy), and provides `NeoRetro - Frame System Boxart` with a live `TASK_STATUS` progress counter to frame raw covers per system and align muOS box art settings via `boxart_geometry.py`. |
| **Status & Repair (`v1.2.1`)** | `NeoRetro - Status & Repair` checks active theme, Explore view mode, managed vs custom `.nogrid` markers, unmounted SD entries, box art alignment, and RetroArch sync health, with one-click repair and confirmed cleanup. |

> Re-running Setup to switch to `Art Only` or disable background tasks stops the watcher and restores your original `user_init`. Running **Applications -> Task Toolkit -> `NeoRetro - Uninstall & Restore`** stops all background tasks, deletes Companion files and NeoRetro-created `.nogrid` markers, and restores all backed-up splashes, folder art, box art, RGB settings, visual settings, and any managed RetroArch theme keys (`retroarch_orig.json`). Standalone `.muxthm` themes never touch RetroArch, core overrides, or Pickles; Companion's RetroArch sync is opt-in, leaves `menu_driver` untouched by default (along with core overrides, remaps, and Pickles), and restores all 33 managed keys.

---

## Building from source

[![Validate](https://github.com/websanya/muos-neoretro/actions/workflows/validate.yml/badge.svg)](https://github.com/websanya/muos-neoretro/actions/workflows/validate.yml)

Requires Python 3.10+, Pillow (`pip install pillow`), `rsvg-convert` (`librsvg2-bin` / `librsvg`), and `ffmpeg` (optional, for `.mp4` loops and `.ogg` BGM).

```bash
# Build all 5 resolutions, validate (--strict-rgb), and package dist/*.muxthm + dist/*.muxzip
python3 tools/build-release.py

# Fast iteration build without MP4 encoding
python3 tools/build-release.py --no-mp4
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for layout architecture and adding new handhelds, and [CHANGELOG.md](CHANGELOG.md) for release history.

---

## Credits & licensing

- Design and engineering by Alexander Goncharov ([Websanya](https://github.com/websanya)).
- Bundled fonts: [IBM Plex Sans](https://github.com/IBM/plex) (IBM Corp.) and [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) (JetBrains s.r.o.), redistributed under SIL Open Font License 1.1 (`fonts/OFL.txt`).
- Source code is under the [MIT License](LICENSE); released `.muxthm` packages are dual-licensed MIT / GPL-3.0 for compatibility with [MustardOS/theme](https://github.com/MustardOS/theme).
