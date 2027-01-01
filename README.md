# NeoRetro for muOS

**English** | [Русский](README.ru.md) · [Live Demo & Landing](https://websanya.github.io/muos-neoretro/) · [Playtime tracker (muos-observer)](https://websanya.github.io/muos-observer/)

[![Validate](https://github.com/websanya/muos-neoretro/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/websanya/muos-neoretro/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/websanya/muos-neoretro)](https://github.com/websanya/muos-neoretro/releases/latest)
[![muOS: 2601 | 2606 | 2612](https://img.shields.io/badge/muOS-2601_%7C_2606_%7C_2612-6753AD)](#supported-devices--native-resolutions)

![NeoRetro Dark and Light themes for muOS Andromeda and Supernova](assets/previews/social-preview-1280x640.png)

NeoRetro (`v1.4.0`) is a Dark and Light theme pair for MustardOS (muOS) on 2601 Jacaranda, 2606 Andromeda, and 2612 Supernova, and for those releases only. It is not for GarlicOS, OnionOS, Knulli, or older muOS releases. The standalone archives `NeoRetro-Dark.muxthm` and `NeoRetro-Light.muxthm` ship dedicated layouts for all 5 native muOS resolutions (`640×480` to `1280×720`) with *IBM Plex Sans* and *JetBrains Mono* fonts, all 82 platform folder cards as 119 short ROM folder aliases in `main` / the next release (v1.4.0: 22 aliases for 19 platforms), 1,094 custom monochrome icons, and 6 accent variants with matching stick RGB configs. Neither archive bundles Companion scripts or background daemons.

Companion is an optional add-on that runs in Task Toolkit without SSH or extra packages. In v1.4.0, Companion supplies the full set of 82 platform cards; starting in the next release / `main` they ship inside the standalone themes. Companion also adds matching for arbitrary and long ROM folder names via `core.cfg` plus `smart_folder_matcher.py`, generic fallback cards for everything else, the Explore carousel and hybrid view, framed game covers, RetroArch theme sync, and a Day/Night switcher. Both themes are also listed on [theme.muos.dev](https://theme.muos.dev/?search=NeoRetro) through the on-device `Theme Download` catalog.

---

## Installation

### 1. Install a theme

1. Check your muOS version in `Information -> System Details` and download the `v1.4.0` files from [GitHub Releases](https://github.com/websanya/muos-neoretro/releases/tag/v1.4.0). Pick `NeoRetro-Dark.muxthm`, `NeoRetro-Light.muxthm`, or both.
2. Copy the unopened archives directly into `SD1/ARCHIVE/` or `SD2/ARCHIVE/`. Archive Manager skips files inside nested folders.
3. Open `Applications -> Archive Manager`, press **A** on each archive, wait for `Extraction complete`, press **B**, and select NeoRetro in `Theme Picker`.

- On 2612 open `Configuration -> Customisation`, press left or right to reach `Theme -> Theme Picker`, while on 2601 and 2606 open `Theme Picker` directly from `Customisation`.
- **X** deletes the archive in Archive Manager and removes the installed theme in Theme Picker.
- The pair covers 6 accent variants: `Dark`, `Dark_Cyan`, `Dark_Amber`, `Light`, `Light_Jade`, and `Light_Cobalt`. Every variant carries a matching `rgbconf.sh` stick config, so switching accents overwrites your stick colors while active. Consoles without stick LEDs ignore `rgbconf.sh`.
- To browse the [muOS catalog](https://theme.muos.dev/?search=NeoRetro), open `Theme Download` in Theme Picker. For an installed theme, **A** offers to remove it. The on-device `Theme Download` catalog may temporarily lag behind GitHub Releases.
- On standalone installs, keep `Box Art Scale` at `Default (0)` or `47%` so `v3` cards render 1:1.

---

### 2. Optional Companion

Companion runs in Task Toolkit with the Python 3 and ImageMagick tools included in muOS. It needs no SSH connection or extra packages. Choose one archive for your firmware and copy it to `ARCHIVE/`.

| muOS | Companion archive |
| --- | --- |
| 2612 Supernova | [`NeoRetro-Companion-Supernova.muxzip`](https://github.com/websanya/muos-neoretro/releases/tag/v1.4.0) |
| 2601 Jacaranda or 2606 Andromeda | [`NeoRetro-Companion.muxzip`](https://github.com/websanya/muos-neoretro/releases/tag/v1.4.0) |

If you installed the legacy archive on 2612, reinstall `NeoRetro-Companion-Supernova.muxzip`.

When upgrading to 2612 Supernova, open `Configuration -> Storage -> User Hook Scripts` before installing and set the card that holds your old `MUOS/init/` folder. The `As in Screenshots` preset enables `settings/advanced/user_init` automatically so background tasks run. You can also turn on `User Hook Scripts` under `Configuration -> General Settings -> Advanced` manually.

1. Select NeoRetro Dark or Light in Theme Picker.
2. Press **A** on the matching archive in `Applications -> Archive Manager`.
3. Open `Applications -> Task Toolkit -> NeoRetro Tasks -> 1. NeoRetro - Setup & Menu` and choose a preset: `As in Screenshots (Recommended)`, `Gentle (No Global Settings)`, or `Customize…`.

Releases before v1.4.0 call the first entry `1. NeoRetro Setup & Menu`. Starting in v1.4.0, the hyphen is included.

On Supernova, Archive Manager keeps the check mark after you uninstall a package. Look for `Task Toolkit -> NeoRetro Tasks` instead. After an upgrade you may see two Setup entries or older tasks without numbers. Open `1. NeoRetro - Setup & Menu` (the one with the hyphen), exit Setup, and reopen Task Toolkit to refresh the list.

Run `3. NeoRetro - Uninstall & Restore` before deleting NeoRetro or switching permanently to another theme. Companion removes only the folder cards it created and can verify. If you replaced an image, your edit stays on the SD card. Companion keeps the previous original in `.preserved-originals/` inside the retired backup, and cards from older versions with no creation record may remain.

#### Three Task Toolkit entries (auto RU/EN)

Companion v1.3.0 collapsed the old 8 flat scripts into 3 ordered entries (legacy filenames are cleaned up automatically on first run) and switches between Russian and English automatically based on `/opt/muos/config/settings/general/language`:

- `1. NeoRetro - Setup & Menu` opens a looping hub with `As in Screenshots (Recommended)`, `Gentle (No Global Settings)`, and `Customize…`, plus `Check & Repair`, Explore style switching, optional game cover wrapping, Day/Night accents, RetroArch sync, and Collection layouts. Both presets require NeoRetro Dark or Light active; `Gentle` installs Folder cards and Explore `.nogrid` markers while leaving global `visual/*`, `user_init`, and RetroArch settings untouched.
- `2. NeoRetro - Toggle Dark & Light` swaps Dark and Light themes in one tap, with catalogue and RetroArch sync.
- `3. NeoRetro - Uninstall & Restore` stops daemons and restores all backups (including 3-way visual settings, RetroArch keys, and built-in theme `ports.png` backups).

<details>
<summary>Migration, backups, and advanced Companion notes</summary>

- When moving from 2601/2606 to 2612, set `Configuration -> Storage -> User Hook Scripts` to the card with your old `MUOS/init/` folder before installing. On first use, Companion copies `MUOS/init/neoretro-companion/config.env` from that card if the new profile does not exist. On a fresh Supernova install, choose `As in Screenshots` after import to enable Hybrid and background tasks. Reinstalling keeps your edits.
- On 2612, Companion keeps backups in `MUOS/hook/neoretro-companion-backup/`, carries over your original artwork, and puts the previous firmware's settings in `.legacy-settings/`. Uninstall restores the settings Supernova used before you applied the profile. On 2601 and 2606, backups stay in `MUOS/init/neoretro-companion-backup/`.
- Some older system tiles stayed dark in Light mode. If one of these tiles exactly matches a saved variant, Companion saves the active tile and both variants in `legacy-grid-copies/` inside the backup folder before switching. If the backup fails, the tile stays in place. After Uninstall, look for `neoretro-companion-backup.*/data/legacy-grid-copies/` next to the old backup folder.
- After an upgrade, Companion leaves the Content banner and icon in place if it cannot verify who last changed them, including older installations without a render hash. After Uninstall, the original images are in `neoretro-companion-backup.*/data/themes/`. To restore stock artwork, save any personal images and reinstall both theme archives.
- To let Companion control Explore, choose `Layout Style -> Theme Default`; a folder can still have its own layout. For a motionless background, choose `Video Wallpaper -> Static`. On Supernova, choose `Configuration -> Power -> Screensaver Type -> Video Wallpaper` for the 21-second console gallery; `DVD Bounce` moves a single console icon around the screen. The screensaver setting is independent of the menu background.
- On `muOS 2606.0`, exiting Task Toolkit after changing wallpapers, schemes, or catalogue artwork triggers a clean frontend respawn via `/run/muos/safe_quit`, so changes show up immediately.
- Switching to `Gentle`, disabling all Companion background tasks, or uninstalling Companion normally restores the previous `user_init` setting. If it was originally off and `muos-observer-push.sh` is still in the startup folder, Companion leaves the switch as it is. Keep it on for Observer to start after a reboot; if you later remove Observer and the startup folder is empty, you can turn it off.

</details>

---

## Supported devices & native resolutions

| Resolution | Aspect | Supported muOS handhelds | Layout geometry |
| :--- | :---: | :--- | :--- |
| **`640×480`** | `4:3` | Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX, RG ARC-D, RG300X, MagicX Zero 28, XU Mini M, BatleXP G350, GKD Pixel 2, GKD Bubble, GCS H36S | `12px` margin, `8px` gutter, `148×95` tiles, `320×40` bar, 8-row lists |
| **`720×480`** | `3:2` | Anbernic RG34XX, RG34XX SP (and RG SP) | `12px` margin, `8px` gutter, `168×95` tiles, `320×40` bar, `344/344` split |
| **`720×720`** | `1:1` | Anbernic RG CubeXX, Powkiddy RGB30 | `12px` margin, `8px` gutter, `168×168` tiles, `360×44` bar, 11-row lists |
| **`1024×768`** | `4:3` | TrimUI Brick, Brick Pro, Powkiddy RGB20 Pro | `14px` margin, `12px` gutter, `240×154` tiles, `512×64` bar, `1.6×` HiDPI fonts |
| **`1280×720`** | `16:9` | TrimUI Smart Pro, Smart Pro S & Mini-HDMI TV output | `14px` margin, `12px` gutter, `304×150` tiles, `480×60` bar, `620/620` split |

Verified live on Anbernic RG 40XX H (`640×480`) across both `2606.0 Andromeda` and `2612 Supernova`. The other 4 native resolution layouts were checked on-device via muOS FAQ #48 folder switching. Off-native screens (`V10` `480×320`, `RG Vita Pro` `1920×1080`) fall back to `640×480` theme assets. Real-device screenshots are welcome in Issues or PRs.

---

## Core themes (standalone)

`NeoRetro-Dark.muxthm` and `NeoRetro-Light.muxthm` contain standard muOS theme files and `rgb/` (`rgbconf.sh`) stick lighting configs only. Neither archive bundles Companion scripts or background daemons.

- `NeoRetro Dark` pairs a `#141122` dark plum background, `#201B36` panels, and 3-layer borders with rose, cyan, or amber accents (`Dark`, `Dark_Cyan`, `Dark_Amber`). `NeoRetro Light` pairs a `#F4EDE0` off-white paper background, `#FFFDF7` panels, and muted taupe borders with terracotta, jade, or cobalt accents (`Light`, `Light_Jade`, `Light_Cobalt`) for daylight use. Every variant under `alternate/` includes a matching `rgbconf.sh` stick config.
- 1,094 custom monochrome outline SVG icons cover 100% of the official muOS `glyph/` manifest across Settings, Apps, Archive Manager, Task Toolkit, Pickles, and Tools, so no menu falls back to blank or mismatched stock icons.
- Pickles inherits the active muOS theme automatically. `Explore`, `Collection`, and `History` use a soft borderless recessed right-hand stage on `wall/muxplore.png`, so standard scraped covers from Scrappy, Artie, Boxart Buddy, or Skraper sit cleanly in the right pane without double borders.
- Standalone `.muxthm` packages bundle right-pane `v3` console folder cards: 119 lowercase short ROM folder aliases covering all 82 official muOS platforms, such as `gb`, `gbc`, `gba`, `nes`, `fc`, `snes`, `sfc`, `n64`, `nds`, `md`, `genesis`, `psx`, `psp`, `dc`, `arcade`, `fbneo`, `neogeo`, `pce`, `j2me`/`java`, `3do`, `saturn`, `dos`, `doom`, `amiga`, `scummvm`, `openbor`, `tic80`, `ports`/`portmaster`, and `pico8` under `catalogue/Folder/box/<res>/`. Starting in the next release / `main`, all 82 platforms ship standalone; v1.4.0 carries 22 aliases for 19 platforms. Built-in `default.png` is omitted so user `.jpg` cards for non-aliased folders are not shadowed under muOS 2606.0 extension-outer lookup. For those short names, built-in theme aliases take priority over `MUOS/info/catalogue/Folder/box/` on standalone installs until Companion runs (which backs them up and retires them once `Folder/box` is populated) or you delete `<theme>/catalogue/Folder/box/`. Unrecognized folders fall back to the self-framed `none_box.png`.
- Weblate-friendly Main Menu showcase: the upper `muxlaunch` banner leaves the title slot open for the live translated item label (`CURRENT_ITEM_LABEL`) and keeps zero hardcoded English text. Pass `--showcase-style en-specs` to `build-theme.py` if you prefer the legacy English 2×2 spec card.
- `<W>x<H>/overlay/{volume,bright,battery}/` ships solid opaque (`alpha = 255`) `0..9` PNG HUD indicator sets across all 5 resolutions, so gameplay never bleeds through over Pickles or RetroArch (`#161224` on Dark, `#EAE0D0` with a 1px outer hairline on Light). Brightness and battery HUDs render on all supported firmwares; on `2612 Supernova` the theme's in-game volume PNG overlays are no longer used (`2601` and `2606` still show them). In frontend menus, the centered `[bar]` widget uses Andromeda's per-resolution `BAR_WIDTH` and `BAR_HEIGHT` keys for volume and brightness adjustments.
- `Explore` opens as a classic dual-column list. The 3-slot horizontal carousel from `v1.1.0` (`ROW_COUNT = 1`, `COLUMN_COUNT = 3`, `NAVIGATION_TYPE = 0`) ships as `scheme/muxplore_carousel.ini` with its own `wall/muxplore_carousel.png` backdrop (warm cream on Light, soft radial glow on Dark). Companion's Explore View Mode switches it on, since the carousel needs console art that only Companion renders (muOS 2606.0 shows a theme grid on the ROMS root even with Grid Mode off).
- `muxlaunch.mp4` is a six-second native-resolution MPEG-4 loop at 10 fps (about 49 KB at `640×480`). The theme includes `muxlaunch.png` as a static fallback and leaves animated backgrounds off on every other screen.
- Both themes bundle a 21-second 12fps MPEG-4 7-console `screensaver.mp4` reel with `out-in` transitions and stationary `4×4` Bayer dithering (removing dark-mode banding, with a `screensaver.png` fallback), short WAV UI clicks, and a background track (`music/neoretro_studio.ogg`).

![NeoRetro Native 5-Resolution Layouts](assets/previews/multi-res-gallery.png)

### Screenshots from Anbernic RG 40XX H (640×480)

![NeoRetro Live Captures on Anbernic RG 40XX H](assets/previews/live-rg40xxh-overview.png)

![Pickles pause menu, compact HUD and Companion tasks on Anbernic RG 40XX H](assets/previews/pickles-and-overlays-live.png)

![NeoRetro v1.2.0 RetroArch Theme Sync (Ozone, XMB, and RGUI in Dark & Light) on RG 40XX H](assets/previews/v1.2-retroarch-themes-live.png)

> I tested NeoRetro live on an Anbernic RG 40XX H (`640×480`) across both `2606.0 Andromeda` and `2612 Supernova`, covering Dark and Light Pickles pause menus, the horizontal `Explore` carousel, opaque `0..9` HUD overlays over gameplay (volume overlays apply on `2601` and `2606`), all 6 RetroArch theme modes (`Ozone`, `XMB`, and `RGUI` in Dark and Light) with exact 33-key rollback, the Companion Task Toolkit hub (`1. NeoRetro - Setup & Menu`, `2. NeoRetro - Toggle Dark & Light`, `3. NeoRetro - Uninstall & Restore`), 1,094 custom menu glyphs, and all 5 resolution layouts via muOS FAQ #48 folder switching. Real-device screenshots from `720×480`, `720×720`, `1024×768`, and `1280×720` owners are welcome in Issues or PRs.

---

## Companion capabilities

Companion modules live inside `1. NeoRetro - Setup & Menu`.

#### Safe right-pane card geometry (`NRV_Card=v3`)

All Folder, Collection, `none_box.png`, and framed game cards use self-framed right-pane canvases (`card_w = (w * 47) // 100`, `300×372` at `640×480`) instead of fullscreen overlays. `As in Screenshots` or the cover geometry option in `Customize…` sets `boxart = 0` (`Behind`), `boxartalign = 8` (`Middle Right`), `boxartscale = 47`, and `boxartpadding = 12`, while `Gentle` leaves `visual/*` untouched. The script `boxart_geometry.py` scales the padding to the active `boxartpaddiv`, so `v3` cards render 1:1 and raw unframed covers of any size stay inside the right column without stretching fullscreen. On standalone installs without Companion, `v3` cards render 1:1 when `Box Art Scale` is `Default (0)` or `47%`. Legacy `v1`/`v2` fullscreen cards are detected and upgraded from clean raw backups via `bulk_game_framer.py --migrate-legacy`.

| Module / Feature | What it does |
| :--- | :--- |
| Device Personalizer | Reads `/opt/muos/device/config/` and tailors `bootlogo`, charging screen, transition splashes, `screensaver.png`, the Main Menu `Explore Content` icon, and `PortMaster` cards in `MUOS/info/catalogue/Folder/box*` (and any unretired `<theme>/catalogue/Folder/box/<res>/ports.png`) for 32 board IDs across Anbernic, TrimUI, MagicX, Powkiddy, GKD, BatleXP, GCS, and L35, with a generic fallback for other boards. 12 Anbernic and TrimUI models have dedicated renders, Brick Pro, Smart Pro S, RG35XX 2024 and RG35XX OG use shared-shell renders, and the rest get the NeoRetro emblem. Boards outside the 5 native theme resolutions (`480×320` on Powkiddy V10, `1920×1080` on RG Vita Pro) fall back to `640×480` theme assets. |
| Smart Folder Art (82 platforms) | Reads `core.cfg` mappings and ROM directories on SD1/SD2 to match right-pane `v3` console cards (`CPU`, `Video`, `Audio`, `Year`) across all 82 official muOS platforms plus a generic fallback card, backing up existing `Folder/box*` PNGs first. |
| Explore View Mode | Switches between List (two columns), Hybrid (3-slot horizontal console carousel on root plus fast game lists via tracked `.nogrid` markers; enabled by default in `As in Screenshots`), and Full Carousel. |
| Live Collection Daemon (`inotify`) | Idles at `0%` CPU via blocking Linux `inotify` + `select()`, pauses while Pickles, RetroArch, or standalone emulators run, and rebuilds `1-4` tile right-pane `v3` collage cards when collections change. |
| Collection Customizer | Sets per-collection `1..4` tile layout and accent color in `<Collection>/.neoretro.json` from the hub (also honors optional `pinned_games` and `subtitle` fields in JSON). |
| Day/Night Switcher & Night RGB | Switches Dark and Light themes, `box_dark`/`box_light`, `grid_dark`/`grid_light`, walls, schemes, and RetroArch palettes on schedule or via `2. NeoRetro - Toggle Dark & Light`, keeping your accent pair and dimming or turning off stick LEDs between `23:00` and `07:00` (yields to RGB Suite `External` mode). |
| RetroArch Theme Sync | Opt-in sync across `Ozone`, `XMB`, and `RGUI` in Dark and Light with exact 33-key rollback (`retroarch_orig.json`), preserving `menu_driver` by default without touching core overrides or remaps. |
| Declarative Reconcile (`nrv_reconcile.py`) | Keeps desired state in `config.env` without dropping comments or unknown keys, refuses global writes over non-NeoRetro themes, detects legacy `v1.2.1` fullscreen stretched-cover settings, and repairs drift from `Check & Repair`. |

> `Applications -> Task Toolkit -> NeoRetro Tasks -> 3. NeoRetro - Uninstall & Restore` stops Companion, removes its files, tasks, and generated `.nogrid` markers, and restores the original splashes, folder aliases, artwork, RGB, and visual settings. If you enabled RetroArch sync, it restores the 33 managed keys from `retroarch_orig.json`. Sync keeps `menu_driver` by default and leaves core overrides, remaps, and Pickles alone. The standalone themes leave RetroArch and Pickles unchanged.

---

## Building from source

Use Python 3.11+ and `rsvg-convert` (`librsvg2-bin` / `librsvg`). Install `ffmpeg` for `.mp4` loops and `.ogg` music.

The build uses Pillow source with the [fix for CVE-2026-137940](https://github.com/python-pillow/Pillow/commit/f1d7ae17507a9131ee5f7599dd045a6ef4d40e08). Install a C/C++ compiler, Python headers, and the development files for zlib, JPEG, FreeType, and WebP. In a virtual environment, run the following commands.

```bash
python3 -m pip install -r requirements-build.txt

# Build all 5 resolutions, validate (--strict-rgb), and package dist/*.muxthm + dist/*.muxzip
python3 tools/build-release.py

# Fast iteration build without MP4 encoding
python3 tools/build-release.py --no-mp4
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for layout architecture and adding new handhelds, and [CHANGELOG.md](CHANGELOG.md) for release history.

---

## Related muOS projects

A few related projects from the same author.

| Project | What it does |
| :--- | :--- |
| [muos-neoretro](https://github.com/websanya/muos-neoretro) | Dark and light themes for all 5 muOS resolutions |
| [muos-observer](https://github.com/websanya/muos-observer) | Self-hosted playtime, Wrapped cards, and Battery Lab sleep telemetry |
| [muos-theme-lint](https://github.com/websanya/muos-theme-lint) | Static linter for unpacked muOS themes (no handheld needed) |
| [muos-device-lab](https://github.com/websanya/muos-device-lab) | Live UI automation, input injection, and screenshot harness over SSH |
| [muos-sd-doctor](https://github.com/websanya/muos-sd-doctor) | Offline SD card layout and archive diagnostics (design phase) |

---

## Support

Support on [Boosty](https://boosty.to/websanya) helps me test both themes on handhelds with different screen sizes.

Inside Companion, open `Presets & Extras` and go to the next page for `About & Support`. To scan the Boosty link with your phone, choose `Save QR to Screenshots`. In `Information -> Screenshots`, select the saved image and press **A**. You can delete the image afterwards.

---

## Credits & licensing

- Design and engineering by Alexander Goncharov ([Websanya](https://github.com/websanya)).
- Bundled fonts: [IBM Plex Sans](https://github.com/IBM/plex) (IBM Corp.) and [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) (JetBrains s.r.o.), redistributed under SIL Open Font License 1.1 (`fonts/OFL.txt`).
- Source code is under the [MIT License](LICENSE); released `.muxthm` packages are dual-licensed MIT / GPL-3.0 for compatibility with [MustardOS/theme](https://github.com/MustardOS/theme).
