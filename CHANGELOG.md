# Changelog

All notable changes to **NeoRetro** (`NeoRetro Dark`, `NeoRetro Light`, and `NeoRetro Companion`) are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-06

### Added
- **Horizontal Explore Carousel (Vitrine Pedestal Stage):** Configured `muxplore.ini` `[grid]` (`ROW_COUNT = 1`, `COLUMN_COUNT = 3`, `NAVIGATION_TYPE = 4`) across all 5 resolutions with dedicated `wall/muxplore_carousel.png` backdrops (sunlit archival ivory on Light, layered studio glow on Dark), `wall/muxplore_list.png` backups, and `image/grid/muxplore/default{,_focused}.png` fallbacks.
- **Companion Explore View Mode Switcher (`NeoRetro - Explore View Mode.sh` & `carousel_grid_builder.py`):** Switch directly on-device between **List** (classic dual-pane), **Hybrid** (horizontal Console Carousel on root + fast Games List inside system folders via tracked `.nogrid` markers), and **Full Carousel** (both consoles and games). Renders paired `<name>.png` (compact side cards softened for Light/Dark) and `<name>_focused.png` (Vitrine Pedestal with generation + release year tag and true-aspect game box art), synced automatically by `neoretro-daynight.sh` and reverted by `Uninstall & Restore`.
- **Multilingual Documentation & Interactive GitHub Pages Landing:** Added Russian documentation ([README.ru.md](README.ru.md)) with an `English | Русский` switcher and a bilingual (`EN`/`RU`, `System`/`Light`/`Dark`) interactive preview site under `site/`.

### Fixed
- **Compact Frontend Volume/Brightness Bar (`[bar]`):** Replaced ignored `BAR_PANEL_WIDTH` / `BAR_PANEL_HEIGHT` keys with the native Andromeda `BAR_WIDTH` and `BAR_HEIGHT` keys scaled per resolution (`320×40` at `640×480`), eliminating the stretched full-width bar in Main Menu and frontend lists.
- **100% Opaque In-Game Overlay HUDs (`alpha = 255`):** Eliminated gameplay bleed-through on `<W>x<H>/overlay/{volume,bright,battery}/*.png` by rendering solid opaque capsules (`Dark`: solid obsidian `#161224`; `Light`: warm archival stone `#EAE0D0` with a crisp `1px #5C526E` outer hairline and `#DDD2BE` empty notches), leaving only the external drop shadow semi-transparent.

## [1.0.2] - 2026-12-06

### Changed
- **Redesigned `screensaver.mp4` with clean `out-in` transitions:** Replaced the overlapping cross-dissolve in `render_screensaver_mp4` with a 21-second, 12fps `in -> hold -> out -> gap` gallery reel (`3.0s` per console across all 7 specimens and all 5 resolutions). The archival canvas and 2px even-aligned corner brackets stay persistent while smoothly morphing accent colors across the gap; each console, contact shadow, radial halo, sparkle set, and staggered typography block exits cleanly before the next appears, eliminating silhouette ghosting and caption overlap.
- **CPU-friendly MPEG-4 ASP video encoding (`muxlaunch.mp4` & `screensaver.mp4`):** Switched `encode_mp4_loop` from `H.264 High @ 24fps` to native-resolution `MPEG-4 ASP` (`-c:v mpeg4 -bf 0` with aligned GOP `-g 60` / `-g 36`, encoder-only `-mbd rd -trellis 1`, and explicit BT.601 limited-range scaling matching LVGL's `sws_scale`). Keeps native resolution to avoid LVGL CPU upscaling while reducing `video_decode` CPU usage in `muxlaunch` by ~85% (`33.8% -> 5.0%` on Anbernic RG 40XX H, cutting total `muxfrontend` CPU from `59.6%` to `21.6%` and lowering idle SoC temperature by ~5°C, with `640×480` `muxlaunch.mp4` shrinking to `48–49 KB`).
- **Dark-mode halo & alpha compositing polish:** Applied stationary 4×4 Bayer ordered dithering to the screensaver radial halo to eliminate dark-mode `mpeg4` contour banding, and switched RGBA sprite/text fades to tight-bbox RGB+mask compositing to avoid Pillow transparent-buffer dark fringes.

## [1.0.1] - 2026-12-04

### Added
- **Native 10-step Andromeda overlay HUD indicators:** Generated `0..9` PNG sets under `<W>x<H>/overlay/{volume,bright,battery}/{volume,bright,battery}_0..9.png` for both `NeoRetro Dark` and `NeoRetro Light` across all 5 resolutions (`640×480`, `720×480`, `720×720`, `1024×768`, `1280×720`), working natively over both **Pickles** and **RetroArch**.
- **Interactive `Lite / Full / Custom` Setup Wizard:** Added profile selection to `NeoRetro - Setup & Personalize` (`Task Toolkit`):
  - `Lite`: runs static Device Personalizer and 33 Smart Folder cards only, with no background daemons and `user_init` left untouched or restored.
  - `Full`: enables all Companion modules.
  - `Custom`: per-module ON/OFF toggles, Day/Night schedule hours (`07:00-20:00`, `06:00-19:00`, `08:00-21:00`, `Manual Only`, `Off`), Dark/Light accent pair selection, night RGB stick mode, optional screen warmth sync, and Visual Polish / scraper template toggles.
- **Overlay validation in `control-muos-theme`:** Added check ensuring every `<res>/overlay/{volume,bright,battery}` directory includes the complete `0..9` PNG sequence.

### Changed
- **Pickles integration:** Verified native theme inheritance in Pickles (Dark & Light Pause menus and volume bar on RG 40XX H) and updated the Main Menu `Explore Content` runner spec line to `Pickles • RA • Standalone`.
- **Footer glyph spacing & overlay margin:** Adjusted `[navigation] SPACING` and flush-left `footer/lr.svg` + `footer/ud.svg` glyphs so screens with `LR` hints (such as Wi-Fi Network) keep clean separation before `(A)`. Matched HUD overlay PNG padding (~6px transparent margin) to stock Andromeda 2606.0 overlays.
- **Official Theme Validator cleanup:** Removed 18 unused `alternate/*_*.json` transition stubs (`png_recolour_alpha = 0`) flagged as warnings by `muos.dev/tools/theme-validator`.
- **Accent pair & RGB preservation:** Day/Night switching (`neoretro-daynight.sh`) now preserves the chosen Dark/Light accent pair (`Rose/Terracotta`, `Cyan/Jade`, `Amber/Cobalt`) in `active.txt`, tints stick LEDs to match, and yields automatically to **RGB Suite** when `Lights Mode = External` (`RGB_EXTERNAL`).
- **Clean daemon teardown on Setup re-run:** Re-running Setup to switch to `Lite` or disable daemons stops any running `neoretro_coll_daemon.py` watcher and restores the backed-up original `user_init`.
- **Live progress in `NeoRetro - Frame System Boxart`:** `bulk_game_framer.py` now runs unbuffered and streams per-system progress (`<idx>/<total>`) directly to `TASK_STATUS`.

## [1.0.0] - 2026-12-04

### Added
- **Paired Standalone Themes (`NeoRetro-Dark.muxthm` & `NeoRetro-Light.muxthm`):** Built natively for **muOS 2606.0 Andromeda+** with standard theme assets and `rgb/` configs only (no companion scripts bundled).
- **Native 5-Resolution Layout Engine (`tools/layout_spec.py`):**
  - `640×480` (`4:3`): Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX
  - `720×480` (`3:2`): Anbernic RG34XX, RG34XX SP (and RG SP)
  - `720×720` (`1:1`): Anbernic RG CubeXX
  - `1024×768` (`4:3` HiDPI): TrimUI Brick
  - `1280×720` (`16:9`): TrimUI Smart Pro & Mini-HDMI output
- **Unified 3-Layer Panel Style & Light/Dark Palettes:** Consistent panel framing across the upper main-menu info card, 4×2 grid tiles, dual-column `Explore` / `Collection` / `History` views, and full-width `Config` / `Apps` / `Info` screens. `NeoRetro Light` uses `#F4EDE0` paper surfaces with muted taupe borders for daytime readability.
- **6 Built-In Palette Alternates (`alternate/*.ini`):** `Dark`, `Dark_Cyan`, `Dark_Amber` and `Light`, `Light_Jade`, `Light_Cobalt`, each with matching `rgbconf.sh` configs and transition JSONs.
- **Aligned Header/Footer & Universal Box-Art Frame:** Clock and status glyphs aligned flush with outer content margins, trimmed footer SVGs, and a built-in right-hand box-art frame on `wall/muxplore.png` compatible with raw Scrappy / Artie / Boxart Buddy / Skraper covers as well as framed NeoRetro cards.
- **Native Media & Generic Splashes:** 6-second 24fps `muxlaunch.mp4` ambient loop (~54 KB at `640×480`) with `muxlaunch.png` fallback (`ANIMATED_BACKGROUND = 0` on all other screens), 14-second 7-console `screensaver.mp4` reel, synthesized WAV UI SFX, `music/neoretro_studio.ogg` BGM, and generic `bootlogo` / `charge` / transition splashes.
- **Optional `NeoRetro Companion` (`NeoRetro-Companion.muxzip`):** Archive Manager pack using POSIX `#!/bin/sh`, the stdlib of muOS's built-in Python, and `/usr/bin/magick`:
  - **Device Personalizer:** Reads `/opt/muos/device/config/` to customize `bootlogo`, splashes, `Explore Content` hero/grid icons, and `PortMaster` folder cards for 12 Anbernic and TrimUI handhelds.
  - **Live Collection Art Daemon (`inotify`):** Sleeps at `0%` idle CPU, pauses during active games, and generates 1-4 tile collage cards in ~1-1.5s with 2-stage raw/framed cover detection (NeoRetro PNG metadata chunk + left-alpha check).
  - **On-Device Collection Customizer (`TASK_PROMPT`):** Override accent color, tile layout, pinned games, and subtitle tag per collection via `.neoretro.json`.
  - **Smart Folder Art Auto-Matcher:** Maps 33 hardware-spec console cards (`CPU`, `Video`, `Audio`, `Year`) to any ROM folder naming scheme via `core.cfg` and SD1/SD2 scans, with automatic backups.
  - **Day/Night Switcher & Night RGB:** Time-based and manual (`NeoRetro - Toggle Dark & Light`) theme + catalogue `box/` switcher, with optional night stick LED dimming/off (`23:00-07:00`) and screen warmth sync.
  - **Visual Polish & Scraper Support:** Opt-in `boxarttransition = 13` and `savescreenshot = 0`, 5-resolution Scrappy XML templates, Artie PNG masks, and per-system `NeoRetro - Frame System Boxart` task.
  - **1-Click Uninstall (`NeoRetro - Uninstall & Restore`):** Stops daemons, removes Companion files, and restores all backed-up artwork, RGB settings, and visual config values.
- **Licensing & Font Attribution:** `fonts/OFL.txt` (SIL OFL 1.1 for IBM Plex Sans and JetBrains Mono), MIT license for repo source, and dual MIT / GPL-3.0 licensing on `.muxthm` packages for `MustardOS/theme` compatibility.
