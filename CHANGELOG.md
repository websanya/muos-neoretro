# Changelog

All notable changes to **NeoRetro** (`NeoRetro Dark`, `NeoRetro Light`, and `NeoRetro Companion`) will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-04

### Added
- **Paired Themes (`NeoRetro-Dark.muxthm` & `NeoRetro-Light.muxthm`)** built natively for **muOS 2606.0 Andromeda+**.
- **Native 5-Resolution Architectural Grid** driven by a single parametric engine (`tools/layout_spec.py`):
  - `640×480` (4:3) — Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX
  - `720×480` (3:2) — Anbernic RG SP, RG34XX SP, RG34XX
  - `720×720` (1:1) — Anbernic RG CubeXX
  - `1024×768` (4:3 HiDPI) — TrimUI Brick
  - `1280×720` (16:9) — TrimUI Smart Pro & Mini-HDMI output
- **Unified 3-Layer Elevated Container Style** across upper showcase banner, all 8 main-menu grid tiles, dual-panel Explore/Collection/History views, and Config/Apps/Info screens.
- **Soft Editorial `NeoRetro Light` Palette** with warm archival paper surfaces, toasted-linen focus states, stone-taupe borders, and calm journal-print accents.
- **6 Built-In Palette Alternates (`alternate/*.ini`)** with matching unified RGB stick configs (`Dark`, `Dark_Cyan`, `Dark_Amber` and `Light`, `Light_Jade`, `Light_Cobalt`).
- **Optical Header & Footer Alignment**: clock & battery flush with outer content margins, trimmed footer button SVGs, and clean 1:5 Gestalt action-group spacing.
- **Built-In Universal Right Showcase Frame** on `wall/muxplore.png` so stock Scrappy / Artie / Skraper box art looks framed out of the box while full NeoRetro cards align 1-to-1 seamlessly.
- **Full-Quality Native Media** across all 5 resolutions: looping `muxlaunch.mp4` ambient studio wallpaper, 14-second 7-console `screensaver.mp4` gallery reel, FM-marimba tactile SFX, and calm studio BGM.
- **Device-Agnostic Core Splashes** (`bootlogo`, `charge`, `muxcharge`, `reboot`, `shutdown`, `load`, `reset`, `kiosk`) featuring the universal `NeoRetro` studio emblem.
- **NeoRetro Companion (`NeoRetro-Companion.muxzip`)** — zero-SSH, Archive Manager installable, 100% reversible Task Toolkit suite:
  - **Hardware-Aware Device Personalizer:** reads `/opt/muos/device/config/` to personalize splashes, bootlogo, the Main Menu `Explore Content` hero & grid icon, and `PortMaster` folder cards with studio renders and real specs for 12+ popular muOS handhelds.
  - **Live Collection Art Daemon (`inotify`):** 0.0% idle CPU background watcher generating Variant B mosaic collage cards (0/1/2/3/4+ titles) in ~1–1.5s on-device with 2-stage raw/framed cover detection.
  - **On-Device Collection Customizer (`TASK_PROMPT`):** customize accent color, tile layout, pinned games, and subtitle tags per collection via `.neoretro.json`.
  - **Smart Folder Art Auto-Matcher:** maps 33+ timeless hardware-spec console cards to any user ROM folder name via `core.cfg`, with automatic backup.
  - **Circadian Day/Night + Night Stealth RGB + Optional Warmth Sync:** instant `<5ms` Dark/Light switching, quiet night-hour stick LED dimming/off, and 1-click manual toggle Task.
  - **1-Click Visual Polish Preset:** opt-in `boxarttransition=13` (zero-blanking fast scroll) and `savescreenshot=0` (clean History), fully restored on uninstall.
  - **Scrappy XML Templates, Artie Masks & Optional Per-System Game Card Framer** across all 5 resolutions.
- **SIL OFL 1.1 Font Attribution (`fonts/OFL.txt`)** for IBM Plex Sans & JetBrains Mono, MIT license + GPL-3.0 catalog compatibility.
