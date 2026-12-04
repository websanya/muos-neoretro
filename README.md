# NeoRetro for muOS

![NeoRetro Dark & Light for muOS Andromeda](assets/previews/social-preview-1280x640.png)

**NeoRetro** is a paired **Dark & Light** showcase theme and optional on-device **Companion Pack** built natively for **muOS 2606.0 Andromeda+**.

Designed around a strict integer architectural grid, unified 3-layer tactile containers, high-legibility typography (*IBM Plex Sans* & *JetBrains Mono*), and native layouts across **all 5 major muOS screen resolutions** — with zero stretched 4:3 fallbacks.

---

## Highlights

- **Paired Themes (`NeoRetro Dark` & `NeoRetro Light`):**
  - **NeoRetro Dark:** Deep plum-charcoal canvas, crisp rose-quartz / cyan / amber accent alternates, and tactile elevated borders across every panel and grid tile.
  - **NeoRetro Light:** Warm archival paper palette with soft stone-taupe borders and toasted-linen focus states — tuned for daytime and outdoor readability without harsh black/blue patches.
  - **6 Built-In Palette Alternates** (`Dark`, `Dark_Cyan`, `Dark_Amber` and `Light`, `Light_Jade`, `Light_Cobalt`) with unified RGB stick lighting configs (`rgbconf.sh` + native Andromeda `rgb/` descriptors).
- **Works Out of the Box With Any Box Art:**
  - `Explore`, `Collection`, and `History` include a built-in universal right showcase frame, so standard raw box art from **Scrappy**, **Artie**, **Boxart Buddy**, or **Skraper** looks framed immediately — while full NeoRetro cards align 1-to-1 over the same frame.
- **Full Native Media Across All 5 Resolutions:**
  - Native looping ambient wallpaper (`muxlaunch.mp4`), 14-second 7-console gallery screensaver (`screensaver.mp4`), warm FM-marimba UI micro-clicks, and calm studio BGM.
- **100% Standalone Core Themes:**
  - Both `.muxthm` packages require **zero scripts** and work directly from on-device **Theme Download** (`theme.muos.dev`).

![NeoRetro Native 5-Resolution Architectural Grid](assets/previews/multi-res-gallery.png)

### Live Hardware Showcase (Anbernic RG 40XX H • `640×480`)

![NeoRetro Live Captures on Anbernic RG 40XX H](assets/previews/live-rg40xxh-overview.png)

---

## Supported Devices & Native Resolutions

| Resolution | Aspect | Supported muOS Handhelds | Layout Notes |
| :--- | :---: | :--- | :--- |
| **`640×480`** | `4:3` | Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX | Unified `12px` outer rail, `8px` gutters, `148×95` grid |
| **`720×480`** | `3:2` | **Anbernic RG SP**, RG34XX SP, RG34XX | Unified `12px` outer rail, `168×95` tiles, `344/344` split |
| **`720×720`** | `1:1` | **Anbernic RG CubeXX** | Square `168×168` grid tiles, 11-row lists |
| **`1024×768`** | `4:3` | **TrimUI Brick** | Native `1.6×` HiDPI typography & sharp icons |
| **`1280×720`** | `16:9` | **TrimUI Smart Pro** & Mini-HDMI TV output | True native widescreen `304×150` grid & `620/620` split |

---

## Installation

### 1. Core Themes (Recommended — No Companion Required)

**Option A — Install from [GitHub Releases](https://github.com/websanya/muos-neoretro/releases) (Available Now):**
1. Download `NeoRetro-Dark.muxthm` and/or `NeoRetro-Light.muxthm`.
2. Copy to `SD1/ARCHIVE/` (or `SD2/ARCHIVE/`).
3. On your handheld, open **Applications → Archive Manager** and install.
4. Select the theme under **Configuration → Customisation → Theme Picker** *(pick accent variants under **Alternative Theme**)*.

**Option B — On-device via Theme Download** *(coming soon — pending `theme.muos.dev` catalog submission)*:
1. Open **Configuration → Customisation → Theme Picker → Theme Download**.
2. Download **`NeoRetro Dark`** and/or **`NeoRetro Light`**.

---

### 2. Optional: `NeoRetro Companion` (`NeoRetro-Companion.muxzip`)

Zero-SSH, zero compiled ARM64 binaries, 100% native muOS **Task Toolkit** (`TASK_PROMPT`) wizard, and **100% reversible** with automatic backups before changing a single file.

**Install in 2 taps:**
1. Download `NeoRetro-Companion.muxzip` from [GitHub Releases](https://github.com/websanya/muos-neoretro/releases) and copy to `ARCHIVE/`.
2. Install via **Applications → Archive Manager**, then run **Applications → Task Toolkit → `NeoRetro - Setup & Personalize`**.

#### What Companion Adds (All Features Opt-In)

| Feature | What It Does |
| :--- | :--- |
| **Hardware-Aware Device Personalizer** | Reads `/opt/muos/device/config/` and personalizes `bootlogo`, charging screen, splash footers, screensaver, the **Main Menu `Explore Content` hero & grid icon**, and the **`PortMaster`** folder card with a studio render & real hardware specs of **your exact handheld** (12+ popular Anbernic & TrimUI models supported). |
| **Live Collection Art Daemon (`inotify`)** | Sleeps at `0.0%` idle CPU via Linux kernel `inotify` and automatically generates Variant B mosaic collage covers (`0 / 1 / 2 / 3 / 4+` titles) in ~1–1.5s whenever you add or remove a game — works with both NeoRetro cards and raw **Scrappy / Artie / Boxart Buddy** box art. |
| **On-Device Collection Customizer** | Native `Task Toolkit` workflow (`NeoRetro - Customize Collection`): choose accent color, `1..4` tile layout, pin specific games to tiles, and pick a footer tag (saved in `.neoretro.json`, preserved across auto-updates). |
| **Smart Folder Art Auto-Matcher** | Reads your actual `core.cfg` system mappings and matches 33+ timeless hardware-spec console cards (`CPU • Video • Audio • Year`) to **any** ROM folder naming convention (`FC`, `NES`, `01_Nintendo`, etc.) — backing up existing art first. |
| **Circadian Day/Night + Night Stealth RGB** | Instant `<5ms` Dark/Light switching on schedule + manual 1-click toggle Task (`NeoRetro - Toggle Dark & Light`) for offline/no-RTC devices. On RGB-stick devices, automatically dims or turns off LEDs during quiet night hours (`23:00–07:00`) and optionally syncs muOS night warmth. |
| **1-Click Visual Polish Preset** | Sets `boxarttransition = 13` (eliminates the 350ms blank-screen flicker during fast scrolling) and `savescreenshot = 0` (keeps History clean) — backed up and restored cleanly on uninstall. |
| **Scrappy XML, Artie Masks & Per-System Framer** | Installs matching 5-resolution XML templates for **Scrappy** and PNG masks for **Artie**, plus an optional `NeoRetro - Frame System Boxart` Task to frame existing raw covers per system. |

> **Safe Uninstall:** Run **Applications → Task Toolkit → `NeoRetro - Uninstall & Restore`** at any time to stop all background daemons, restore all backed-up original artwork/splashes/visual settings, and remove Companion files cleanly. Companion **never** modifies RetroArch configs, core overrides, or Pickles settings.

---

## Building From Source

[![Validate](https://github.com/websanya/muos-neoretro/actions/workflows/validate.yml/badge.svg)](https://github.com/websanya/muos-neoretro/actions/workflows/validate.yml)

Requires Python 3.10+, Pillow (`pip install pillow`), `rsvg-convert` (`librsvg2-bin` / `librsvg`), and `ffmpeg` (optional for `.mp4` loops & `.ogg` BGM).

```bash
# Build all 5 resolutions, validate (--strict-rgb), and package dist/*.muxthm + dist/*.muxzip
python3 tools/build-release.py

# Fast iteration build without MP4 encoding
python3 tools/build-release.py --no-mp4
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for layout architecture details and adding new handhelds, and [CHANGELOG.md](CHANGELOG.md) for release history.

---

## Credits & Licensing

- **Design & Engineering:** Alexander Goncharov ([Websanya](https://github.com/websanya))
- **Fonts:** [IBM Plex Sans](https://github.com/IBM/plex) (IBM Corp.) and [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) (JetBrains s.r.o.), redistributed under **SIL Open Font License 1.1** (`fonts/OFL.txt`).
- **License:** [MIT License](LICENSE) *(released `.muxthm` packages are dual-licensed MIT / GPL-3.0 for compatibility with [MustardOS/theme](https://github.com/MustardOS/theme))*.
