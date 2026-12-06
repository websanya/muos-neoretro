# Changelog

All notable changes to **NeoRetro** (`NeoRetro Dark`, `NeoRetro Light`, and `NeoRetro Companion`) are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-06

### Added
- **Horizontal Explore carousel:** Configured `muxplore.ini` `[grid]` (`ROW_COUNT = 1`, `COLUMN_COUNT = 3`, `NAVIGATION_TYPE = 4`) across all 5 resolutions, with dedicated `wall/muxplore_carousel.png` backdrops (warm cream on Light, soft radial glow on Dark), `wall/muxplore_list.png` backups, and `image/grid/muxplore/default{,_focused}.png` fallbacks.
- **Companion Explore mode switcher (`NeoRetro - Explore View Mode.sh` and `carousel_grid_builder.py`):** Switch on-device between **List** (classic dual-pane), **Hybrid** (horizontal console carousel on root + fast game lists inside system folders via tracked `.nogrid` markers), and **Full Carousel** (both consoles and games). Renders paired `<name>.png` side cards (softened for Light/Dark) and `<name>_focused.png` framed center cards with generation + release-year tags and true-aspect box art, synced automatically by `neoretro-daynight.sh` and reverted by `Uninstall & Restore`.
- **Russian docs and GitHub Pages site:** Added [README.ru.md](README.ru.md) with an `English | Русский` switcher and a bilingual (`EN`/`RU`, `System`/`Light`/`Dark`) preview site under `site/`.

### Fixed
- **Compact frontend volume/brightness bar (`[bar]`):** Replaced ignored `BAR_PANEL_WIDTH` / `BAR_PANEL_HEIGHT` keys with Andromeda's native `BAR_WIDTH` and `BAR_HEIGHT` keys scaled per resolution (`320×40` at `640×480`), fixing the full-width stretched bar in Main Menu and frontend lists.
- **Opaque `0..9` in-game overlay HUDs (`alpha = 255`):** Rendered solid capsules under `<W>x<H>/overlay/{volume,bright,battery}/*.png` (dark `#161224` on Dark; warm beige `#EAE0D0` with a `1px #5C526E` hairline border and `#DDD2BE` empty notches on Light), leaving only the outer drop shadow semi-transparent so gameplay never bleeds through.

## [1.0.2] - 2026-12-06

### Changed
- **Clean `out-in` transitions in `screensaver.mp4`:** Replaced the overlapping cross-dissolve in `render_screensaver_mp4` with a 21-second, 12fps `in -> hold -> out -> gap` reel (`3.0s` per console across all 7 consoles and 5 resolutions). The background and 2px even-aligned corner brackets stay on screen while morphing accent colors between consoles, and each console, contact shadow, radial halo, sparkle set, and text block exits before the next appears so silhouettes and captions never overlap.
- **CPU-friendly MPEG-4 ASP encoding (`muxlaunch.mp4` and `screensaver.mp4`):** Switched `encode_mp4_loop` from `H.264 High @ 24fps` to native-resolution `MPEG-4 ASP` (`-c:v mpeg4 -bf 0` with aligned GOP `-g 60` / `-g 36`, encoder-only `-mbd rd -trellis 1`, and explicit BT.601 limited-range scaling matching LVGL's `sws_scale`). Skipping LVGL CPU upscaling cut `muxlaunch` `video_decode` CPU usage by ~85% (`33.8% -> 5.0%` on Anbernic RG 40XX H), dropped total `muxfrontend` CPU from `59.6%` to `21.6%`, lowered idle SoC temperature by ~5°C, and shrank `640×480` `muxlaunch.mp4` to `48-49 KB`.
- **Dark-mode halo dithering and alpha compositing:** Applied stationary 4×4 Bayer ordered dithering to the screensaver radial halo to remove dark-mode `mpeg4` gradient banding, and switched RGBA sprite/text fades to tight-bbox RGB+mask compositing to avoid dark fringes from Pillow transparent buffers.

## [1.0.1] - 2026-12-04

### Added
- **Native 10-step Andromeda overlay HUDs:** Generated `0..9` PNG sets under `<W>x<H>/overlay/{volume,bright,battery}/{volume,bright,battery}_0..9.png` for both `NeoRetro Dark` and `NeoRetro Light` across all 5 resolutions (`640×480`, `720×480`, `720×720`, `1024×768`, `1280×720`), working natively over both **Pickles** and **RetroArch**.
- **`Lite / Full / Custom` setup menu:** Added profile selection to `NeoRetro - Setup & Personalize` (`Task Toolkit`):
  - `Lite`: installs Device Personalizer and 33 Smart Folder cards only, leaving `user_init` untouched (or restoring the backup) with no background daemons.
  - `Full`: turns on all Companion modules.
  - `Custom`: per-module ON/OFF toggles, Day/Night schedule hours (`07:00-20:00`, `06:00-19:00`, `08:00-21:00`, `Manual Only`, `Off`), Dark/Light accent pair selection, night RGB stick mode, optional screen warmth sync, and Visual Polish / scraper toggles.
- **Overlay validation in `control-muos-theme`:** Added check verifying that every `<res>/overlay/{volume,bright,battery}` directory includes the complete `0..9` PNG sequence.

### Changed
- **Pickles integration:** Verified native theme inheritance in Pickles (Dark & Light Pause menus and volume bar on RG 40XX H) and updated the Main Menu `Explore Content` runner spec line to `Pickles • RA • Standalone`.
- **Footer glyph spacing and overlay margins:** Adjusted `[navigation] SPACING` and flush-left `footer/lr.svg` + `footer/ud.svg` glyphs so screens with `LR` hints (such as Wi-Fi Network) keep clean separation before `(A)`. Matched HUD overlay PNG padding (~6px transparent margin) to stock Andromeda 2606.0 overlays.
- **Theme validator cleanup:** Removed 18 unused `alternate/*_*.json` transition stubs (`png_recolour_alpha = 0`) flagged as warnings by `muos.dev/tools/theme-validator`.
- **Accent pair and RGB preservation:** `neoretro-daynight.sh` now saves the chosen Dark/Light accent pair (`Rose/Terracotta`, `Cyan/Jade`, `Amber/Cobalt`) in `active.txt`, tints stick LEDs to match, and yields to **RGB Suite** when `Lights Mode = External` (`RGB_EXTERNAL`).
- **Daemon teardown on Setup re-run:** Re-running Setup to switch to `Lite` or disable daemons stops any running `neoretro_coll_daemon.py` watcher and restores the backed-up `user_init`.
- **Live progress in `NeoRetro - Frame System Boxart`:** Runs `bulk_game_framer.py` unbuffered and streams per-system progress (`<idx>/<total>`) directly to `TASK_STATUS`.

## [1.0.0] - 2026-12-04

### Added
- **Paired standalone themes (`NeoRetro-Dark.muxthm` and `NeoRetro-Light.muxthm`):** Built natively for **muOS 2606.0 Andromeda+** with standard theme assets and `rgb/` configs only (no companion scripts bundled).
- **Per-resolution layout engine (`tools/layout_spec.py`):**
  - `640×480` (`4:3`): Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX
  - `720×480` (`3:2`): Anbernic RG34XX, RG34XX SP (and RG SP)
  - `720×720` (`1:1`): Anbernic RG CubeXX
  - `1024×768` (`4:3` HiDPI): TrimUI Brick
  - `1280×720` (`16:9`): TrimUI Smart Pro & Mini-HDMI output
- **Unified 3-layer panel style and Light/Dark palettes:** Consistent panel framing across the upper main-menu info card, 4×2 grid tiles, dual-column `Explore` / `Collection` / `History` views, and full-width `Config` / `Apps` / `Info` screens. `NeoRetro Light` uses `#F4EDE0` paper surfaces with muted taupe borders for daytime readability.
- **6 palette alternates (`alternate/*.ini`):** `Dark`, `Dark_Cyan`, `Dark_Amber` and `Light`, `Light_Jade`, `Light_Cobalt`, each with matching `rgbconf.sh` configs and transition JSONs.
- **Aligned header/footer and universal box-art frame:** Clock and status glyphs aligned flush with outer content margins, trimmed footer SVGs, and a built-in right-hand box-art frame on `wall/muxplore.png` compatible with raw Scrappy / Artie / Boxart Buddy / Skraper covers as well as framed NeoRetro cards.
- **Native media and generic splashes:** 6-second 24fps `muxlaunch.mp4` ambient loop (~54 KB at `640×480`) with `muxlaunch.png` fallback (`ANIMATED_BACKGROUND = 0` on all other screens), 14-second 7-console `screensaver.mp4` reel, synthesized WAV UI SFX, `music/neoretro_studio.ogg` BGM, and generic `bootlogo` / `charge` / transition splashes.
- **Optional `NeoRetro Companion` (`NeoRetro-Companion.muxzip`):** Archive Manager pack using POSIX `#!/bin/sh`, muOS's built-in Python 3.11 stdlib, and `/usr/bin/magick`:
  - **Device personalizer:** Reads `/opt/muos/device/config/` to tailor `bootlogo`, splashes, `Explore Content` hero/grid icons, and `PortMaster` folder cards for 12 Anbernic and TrimUI handhelds.
  - **Live collection art daemon (`inotify`):** Idles at `0%` CPU, pauses during active games, and generates 1 to 4 tile collage cards in ~1-1.5s with 2-stage raw/framed cover detection (NeoRetro PNG metadata chunk + left-alpha check).
  - **On-device collection customizer (`TASK_PROMPT`):** Override accent color, tile layout, pinned games, and subtitle tag per collection via `.neoretro.json`.
  - **Smart folder art matcher:** Maps 33 hardware-spec console cards (`CPU`, `Video`, `Audio`, `Year`) to any ROM folder naming scheme via `core.cfg` and SD1/SD2 scans, with automatic backups.
  - **Day/Night switcher and night RGB:** Time-based and manual (`NeoRetro - Toggle Dark & Light`) theme + catalogue `box/` switcher, with optional night stick LED dimming/off (`23:00-07:00`) and screen warmth sync.
  - **Visual polish and scraper templates:** Opt-in `boxarttransition = 13` and `savescreenshot = 0`, 5-resolution Scrappy XML templates, Artie PNG masks, and per-system `NeoRetro - Frame System Boxart` task.
  - **Safe uninstall (`NeoRetro - Uninstall & Restore`):** Stops daemons, removes Companion files, and restores all backed-up artwork, RGB settings, and visual config values.
- **Licensing and font attribution:** `fonts/OFL.txt` (SIL OFL 1.1 for IBM Plex Sans and JetBrains Mono), MIT license for repo source, and dual MIT / GPL-3.0 licensing on `.muxthm` packages for `MustardOS/theme` compatibility.
