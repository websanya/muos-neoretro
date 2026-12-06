# NeoRetro for muOS

**English** | [Русский](README.ru.md) · [Interactive Live Demo & Landing](https://websanya.github.io/muos-neoretro/) · [muos-observer Telemetry](https://websanya.github.io/muos-observer/)

![NeoRetro Dark & Light for muOS Andromeda](assets/previews/social-preview-1280x640.png)

**NeoRetro** (`v1.1.0`) is a paired **Dark & Light** theme for **muOS 2606.0 Andromeda+**, with an optional on-device **Companion Pack**.

Both themes share exact per-resolution pixel layouts across **all 5 muOS screens** (no stretched `4:3` fallbacks), paired with *IBM Plex Sans* and *JetBrains Mono* typography, 6 palette alternates with matching stick RGB configs, compact frontend volume/brightness bars, 100% opaque 10-step in-game overlay HUDs over **Pickles** and **RetroArch**, and a 3-slot **Horizontal Explore Carousel**.

---

## Core Themes (Standalone)

- **Two standalone `.muxthm` packages (`NeoRetro-Dark.muxthm` & `NeoRetro-Light.muxthm`):**
  - Contain standard muOS theme files and `rgb/` (`rgbconf.sh`) configs only. No Companion scripts or background daemons are bundled or required.
  - **NeoRetro Dark:** Deep plum-charcoal canvas (`#141122`), `#201B36` panels, 3-layer borders, and rose, cyan, or amber accents.
  - **NeoRetro Light:** Warm off-white paper canvas (`#F4EDE0`), `#FFFDF7` panels, muted taupe borders, and terracotta, jade, or cobalt accents tuned for daytime readability.
- **6 Built-In Palette Alternates:** `Dark`, `Dark_Cyan`, `Dark_Amber` and `Light`, `Light_Jade`, `Light_Cobalt` under `alternate/`, each paired with matching `rgbconf.sh` stick lighting configs.
- **Native Pickles Support & Built-In Box-Art Frame:**
  - **Pickles** inherits the active muOS theme natively (`Explore Content` lists `Pickles • RA • Standalone`).
  - `Explore`, `Collection`, and `History` include a built-in right-hand box-art frame on `wall/muxplore.png`, so standard scraped covers from **Scrappy**, **Artie**, **Boxart Buddy**, or **Skraper** sit inside a consistent frame alongside pre-framed NeoRetro cards.
- **Opaque 10-Step Overlay HUDs & Compact Menu Bar:**
  - Complete `0..9` solid opaque (`alpha = 255`) PNG indicator sets under `<W>x<H>/overlay/{volume,bright,battery}/` for both Dark (solid obsidian) and Light (warm stone with a 1px outer hairline) across all 5 resolutions, blocking gameplay bleed-through over **Pickles** and **RetroArch**.
  - Compact centered `[bar]` widget (`BAR_WIDTH` / `BAR_HEIGHT`, scaled per resolution) for frontend volume and brightness adjustments.
- **Horizontal Explore Carousel (`v1.1.0`):**
  - `muxplore.ini` ships ready for both classic dual-column **List Mode** and a 3-slot **Horizontal Explore Carousel** (`ROW_COUNT = 1`, `COLUMN_COUNT = 3`, `NAVIGATION_TYPE = 4`) with dedicated `wall/muxplore_carousel.png` backdrops (sunlit paper on Light, radial studio glow on Dark) and fallback `default` / `default_focused` tiles.
- **Low-CPU Media Loops (Measured on RG 40XX H via [`muos-observer`](https://websanya.github.io/muos-observer/)):**
  - `muxlaunch.mp4` is a 6-second 10fps native-resolution `MPEG-4 ASP` ambient loop (`48–49 KB` at `640×480`) with a static `muxlaunch.png` fallback. Switching from `H.264 High @ 24fps` to native `MPEG-4 ASP` (`-bf 0`, BT.601 limited range) cut `video_decode` CPU on H700 by **~85%** (`33.8% -> 5.0%`), dropped total `muxfrontend` CPU from `59.6%` to `21.6%`, and lowered idle SoC temperature by **~5°C**. `ANIMATED_BACKGROUND = 0` stays off on all other screens.
  - Includes a 21-second 12fps `MPEG-4 ASP` 7-console `screensaver.mp4` reel with `out-in` transitions and stationary `4×4` Bayer dithering (removing dark-mode banding, with a `screensaver.png` fallback), short WAV UI clicks, and a calm OGG background track (`music/neoretro_studio.ogg`).

![NeoRetro Native 5-Resolution Layouts](assets/previews/multi-res-gallery.png)

### Hardware Captures (Anbernic RG 40XX H, `640×480`)

![NeoRetro Live Captures on Anbernic RG 40XX H](assets/previews/live-rg40xxh-overview.png)

![Pickles, Opaque HUD Overlay & Companion Setup on Anbernic RG 40XX H](assets/previews/pickles-and-overlays-live.png)

![NeoRetro v1.1.0 Horizontal Explore Carousel & Compact Menu Bar on RG 40XX H](assets/previews/v1.1-carousel-and-bar-live.png)

> **Hardware testing:** Verified live on an Anbernic RG 40XX H (`640×480`), including Pickles Pause menus in Dark and Light, opaque 10-step volume HUD overlays over gameplay, the `Lite / Full / Custom` Companion setup wizard, `muos-observer` CPU/thermal profiling, and all 5 resolution layouts checked on-device via muOS FAQ #48 folder switching (real-device screenshots from `720×480`, `720×720`, `1024×768`, and `1280×720` owners are welcome).

---

## Supported Devices & Native Resolutions

| Resolution | Aspect | Supported muOS Handhelds | Layout Geometry |
| :--- | :---: | :--- | :--- |
| **`640×480`** | `4:3` | Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX | `12px` margin, `8px` gutter, `148×95` tiles, `320×40` bar, 8-row lists |
| **`720×480`** | `3:2` | Anbernic RG34XX, RG34XX SP (and RG SP) | `12px` margin, `8px` gutter, `168×95` tiles, `320×40` bar, `344/344` split |
| **`720×720`** | `1:1` | Anbernic RG CubeXX | `12px` margin, `8px` gutter, `168×168` tiles, `360×44` bar, 11-row lists |
| **`1024×768`** | `4:3` | TrimUI Brick | `14px` margin, `12px` gutter, `240×154` tiles, `512×64` bar, `1.6×` HiDPI fonts |
| **`1280×720`** | `16:9` | TrimUI Smart Pro & Mini-HDMI TV output | `14px` margin, `12px` gutter, `304×150` tiles, `480×60` bar, `620/620` split |

---

## Installation

### 1. Core Themes (Standalone, Recommended Starting Point)

**Option A: Install from [GitHub Releases](https://github.com/websanya/muos-neoretro/releases)**
1. Download `NeoRetro-Dark.muxthm` and/or `NeoRetro-Light.muxthm`.
2. Copy to `SD1/ARCHIVE/` (or `SD2/ARCHIVE/`).
3. On your handheld, open **Applications -> Archive Manager** and install.
4. Select the theme under **Configuration -> Customisation -> Theme Picker** (accent variants are under **Alternative Theme**).

**Option B: On-device via Theme Download** *(pending `theme.muos.dev` catalog approval)*
1. Open **Configuration -> Customisation -> Theme Picker -> Theme Download**.
2. Download **NeoRetro Dark** and/or **NeoRetro Light**.

---

### 2. Optional: `NeoRetro Companion` (`NeoRetro-Companion.muxzip`)

Built with POSIX `#!/bin/sh` scripts and the Python 3.11 that ships with muOS Andromeda, standard library only: no pip packages, no compiled binaries, no SSH. It uses muOS's native **Task Toolkit** (`TASK_PROMPT`) and on-device ImageMagick (`/usr/bin/magick`). Every modified file gets a one-time backup first.

**Install:**
1. Download `NeoRetro-Companion.muxzip` from [GitHub Releases](https://github.com/websanya/muos-neoretro/releases) and copy to `ARCHIVE/`.
2. Install via **Applications -> Archive Manager**, then run **Applications -> Task Toolkit -> `NeoRetro - Setup & Personalize`**.

#### Interactive `Lite / Full / Custom` Setup Wizard

`NeoRetro - Setup & Personalize` offers three profiles and can be re-run anytime to change options:
- **`Lite (Art Only, No Daemons)`:** Installs static hardware personalization and 33 console folder cards only, leaves `user_init` untouched (or restores your backed-up `user_init`), and stops any running collection watcher.
- **`Full (All Modules)`:** Enables all modules below.
- **`Custom (Pick Modules)`:** Individual ON/OFF toggles per module, plus Day/Night schedule selection (`07:00-20:00`, `06:00-19:00`, `08:00-21:00`, `Manual Only`, or `Off`), Dark/Light accent pair selection (`Rose/Terracotta`, `Cyan/Jade`, `Amber/Cobalt`), night stick LED mode (`Dim 7% Glow`, `Turn LEDs Off`, or `Keep Theme / External RGB`), optional night screen warmth sync, Explore view mode, and Visual Polish / scraper template choices.

#### Companion Modules

| Module / Task | What It Does |
| :--- | :--- |
| **Device Personalizer** | Reads `/opt/muos/device/config/` and tailors `bootlogo`, charging screen, transition splashes, `screensaver.png`, the Main Menu `Explore Content` hero/grid icon, and the `PortMaster` folder card for 12 Anbernic & TrimUI handhelds (with a generic fallback for other boards). |
| **Smart Folder Art** | Reads `core.cfg` mappings and ROM directories on SD1/SD2 to match 33 console spec cards (`CPU`, `Video`, `Audio`, `Year`) to any folder naming convention (`FC`, `NES`, `01_Nintendo`, etc.), backing up existing `Folder/box*` PNGs first. |
| **Explore View Mode (`v1.1.0`)** | Dedicated `NeoRetro - Explore View Mode` task (and Setup option) switches between **List** (classic dual-pane), **Hybrid** (horizontal Console Carousel on root + fast Games List inside systems via tracked `.nogrid` markers), and **Full Carousel** (both consoles and games). Renders paired `<name>.png` + `<name>_focused.png` Vitrine Pedestal cards with release years (`16-BIT • 1990`) and true-aspect game covers, synced automatically on Dark/Light switches. |
| **Live Collection Daemon (`inotify`)** | Sleeps at `0%` idle CPU via blocking Linux `inotify` + `select()`, pauses automatically while **Pickles**, **RetroArch**, or standalone emulators run, and renders `1-4` tile collage cards in `~1-1.5s` when collections change. Works with both pre-framed NeoRetro cards and standard **Scrappy / Artie / Boxart Buddy** box art. |
| **Collection Customizer** | Native `Task Toolkit` editor (`NeoRetro - Customize Collection`): override accent color, `1..4` tile layout, pinned games, and subtitle text per collection via `.neoretro.json`. |
| **Day/Night Switcher & Night RGB** | Switches between Dark and Light themes (and swaps `box_dark` / `box_light` and `grid_dark` / `grid_light` catalogue folders) on schedule or via `NeoRetro - Toggle Dark & Light` for offline/no-RTC handhelds. Preserves your accent pair (`Rose/Terracotta`, `Cyan/Jade`, `Amber/Cobalt`) in `active.txt` and tints stick LEDs to match. During quiet night hours (`23:00-07:00`), dims or turns off stick LEDs, automatically yielding to **RGB Suite** when `Lights Mode = External`. |
| **Visual Polish & Scraper Templates** | Optionally sets `boxarttransition = 13` (removes blanking during fast scrolling) and `savescreenshot = 0`, installs 5-resolution **Scrappy** XML templates and **Artie** PNG masks (also compatible with **Boxart Buddy**), and provides `NeoRetro - Frame System Boxart` with a live `TASK_STATUS` progress counter to frame standard covers per system. |

> **Safe Teardown & Uninstall:** Re-running Setup to switch to `Lite` or disable daemons stops the watcher and restores original `user_init`. Running **Applications -> Task Toolkit -> `NeoRetro - Uninstall & Restore`** stops all daemons, removes Companion files and managed `.nogrid` markers, and restores all backed-up splashes, folder art, box art, RGB settings, and visual settings. Companion never modifies RetroArch configs, core overrides, or Pickles settings.

---

## Building From Source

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

## Credits & Licensing

- **Design & Engineering:** Alexander Goncharov ([Websanya](https://github.com/websanya))
- **Fonts:** [IBM Plex Sans](https://github.com/IBM/plex) (IBM Corp.) and [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) (JetBrains s.r.o.), redistributed under **SIL Open Font License 1.1** (`fonts/OFL.txt`).
- **License:** [MIT License](LICENSE) *(released `.muxthm` packages are dual-licensed MIT / GPL-3.0 for compatibility with [MustardOS/theme](https://github.com/MustardOS/theme))*.
