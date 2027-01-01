# NeoRetro Dark & Light themes for muOS Andromeda and Supernova

> Dark and Light themes for all 5 native muOS screen sizes across 2601.0 Jacaranda, 2606.0 Andromeda, and 2612 Supernova, built for MustardOS (muOS). The standalone .muxthm archives ship all 82 platform folder cards as 119 short ROM folder aliases (v1.4.0: 22 aliases for 19 platforms; next release / main: all 82), 1,094 custom icons, and opaque in-game HUDs with no background scripts. The optional no-SSH Companion packs add matching for arbitrary and long ROM folder names via core.cfg, generic fallback cards, the Explore carousel and Hybrid view, 32-board device art, Day/Night switching, box art framing, and RetroArch themes.

- Canonical page: https://websanya.github.io/muos-neoretro/
- GitHub: https://github.com/websanya/muos-neoretro
- Release `v1.4.0`: https://github.com/websanya/muos-neoretro/releases/tag/v1.4.0 (2026-12-30)
- Markdown mirror (RU): https://websanya.github.io/muos-neoretro/ru/index.md
- `llms.txt`: https://websanya.github.io/muos-neoretro/llms.txt

## Install on muOS Andromeda or Supernova in 4 steps

Both .muxthm themes work standalone in Classic List view with all 82 platform folder cards as 119 short ROM folder aliases (v1.4.0: 22 aliases for 19 platforms; next release / main: all 82) and 1,094 custom icons. NeoRetro-Companion-Supernova.muxzip covers 2612 and NeoRetro-Companion.muxzip covers 2601 and 2606 only; both are optional and add matching for arbitrary and long folder names, generic fallback cards, Explore view modes, safe right pane cover geometry, RetroArch themes, and Day/Night switching.

1. Check the muOS version and download. Open Information -> System Details to confirm 2601, 2606, or 2612. Download the .muxthm archives from GitHub Releases, because the Theme Download catalog can lag behind. For Companion, pick NeoRetro-Companion-Supernova.muxzip on 2612 Supernova or NeoRetro-Companion.muxzip on 2601 and 2606 only.
2. Copy archives to ARCHIVE/. Copy the unopened archives straight into SD1/ARCHIVE/ or SD2/ARCHIVE/ with no nested folders. When upgrading to 2612 with Companion, point Configuration -> Storage -> User Hook Scripts at the card that still holds your old MUOS/init/ folder. The As in Screenshots preset enables User Hook Scripts automatically for background tasks; enable Configuration -> General Settings -> Advanced -> User Hook Scripts manually if needed.
3. Install in Archive Manager. Open Applications -> Archive Manager, press A on each archive, wait for Extraction complete, then press B. Pick NeoRetro in Theme Picker: on 2612 open Configuration -> Customisation and press Left/Right to Theme -> Theme Picker, on 2601 and 2606 open Configuration -> Customisation -> Theme Picker.
4. Run Companion setup (optional). Open Applications -> Task Toolkit -> NeoRetro Tasks -> 1. NeoRetro - Setup & Menu and choose As in Screenshots (Recommended), Gentle (No Global Settings), or Customize…. Run 3. NeoRetro - Uninstall & Restore before deleting NeoRetro or switching permanently to another theme.

NeoRetro targets muOS 2601, 2606, and 2612 only, and standalone .muxthm themes never touch RetroArch configs, box art settings, or Pickles. Companion's RetroArch sync is opt-in and keeps your driver and core overrides intact. The safe right pane geometry keeps raw covers inside the right column instead of stretching them fullscreen, legacy 640x480 cards with the cover in the right half are cropped losslessly inside box/ and box_* dirs with atomic backups, and Uninstall & Restore reverts your originals and all 33 managed RetroArch keys.

- `NeoRetro-Dark.muxthm`: https://github.com/websanya/muos-neoretro/releases/download/v1.4.0/NeoRetro-Dark.muxthm
- `NeoRetro-Light.muxthm`: https://github.com/websanya/muos-neoretro/releases/download/v1.4.0/NeoRetro-Light.muxthm
- `NeoRetro-Companion-Supernova.muxzip`: https://github.com/websanya/muos-neoretro/releases/download/v1.4.0/NeoRetro-Companion-Supernova.muxzip
- `NeoRetro-Companion.muxzip`: https://github.com/websanya/muos-neoretro/releases/download/v1.4.0/NeoRetro-Companion.muxzip

## Three Explore layouts you can switch on the handheld

Standalone .muxthm themes open Content Explorer in Classic List view right away with all 82 official muOS platforms as 119 short ROM folder aliases (v1.4.0: 22 aliases for 19 platforms; next release / main: all 82) across all 5 resolutions. The optional Companion pack still adds matching for arbitrary and long folder names, generic fallback cards, and the Hybrid and Full Carousel views, plus 32-board device art, Day/Night switching, and RetroArch sync.

### Dual-column list with a recessed cover stage (`Theme only`)
Default layout for standalone .muxthm themes with no Companion scripts required. Raw covers of any aspect ratio sit cleanly on a soft borderless recessed stage baked into the wallpaper, no box inside a box.
- Fast scrolling through large ROM folders with 8 to 11 visible rows depending on screen height.
- Ships all 82 official muOS platforms as 119 short ROM folder aliases across all 5 resolutions (v1.4.0: 22 aliases for 19 platforms; next release / main: all 82) and omits default.png, so your own .jpg cards for other folders stay visible. Built-in aliases take priority over MUOS/info/catalogue/Folder/box/ on standalone installs until Companion backs them up and retires them, or you delete <theme>/catalogue/Folder/box/.
- Switch back anytime from Setup & Menu or Uninstall & Restore.

### Console carousel with fast game lists inside (`Consoles carousel + game list`)
Browse consoles horizontally in a 3-slot carousel with release-year badges, then press A to drop into a fast dual-column game list inside each system folder.
- Generates compact side cards and framed center cards with release-year tags for all 82 official muOS platforms.
- Matches the carousel backdrop to Light warm paper or Dark soft radial glow automatically.
- Tracks only NeoRetro folder markers so your own per-folder settings stay untouched.

### Horizontal carousel for both consoles and games (`Carousel everywhere`)
Scroll horizontally through systems and scraped box art in the 3-slot carousel while preserving original NES, DOS, GBA, and PlayStation cover proportions.
- Auto-crops pre-framed NeoRetro cards or uses raw covers from Scrappy, Artie, and Boxart Buddy directly.
- Softens side cards into the Light or Dark backdrop so the centered cover stands out.
- Keeps Dark and Light carousel art in sync whenever you toggle themes.

## Video loops tuned for H700 software decoding

Both loops ship in native-resolution MPEG-4 so the handheld plays them smoothly without upscaling or wasting battery on menus.

### Sized to each screen's native resolution
Each archive bundles MPEG-4 clips matched to every supported display so LVGL renders frames 1-to-1 with zero scaling.

### 21s screensaver with clean fade-outs and dithering
Each of the 7 consoles fades in, holds, and fades out before the next appears so silhouettes never overlap. Stationary 4×4 Bayer dithering removes dark-mode gradient banding.

### Static backgrounds everywhere outside the Main Menu
Only the Main Menu plays the 6-second loop (with a static fallback image). Explore, Collections, Config, and Pickles stay static with zero active video decoders.

## One layout spec across all 5 native muOS resolutions

| Resolution | Aspect | Supported muOS handhelds | Layout geometry |
|---|---|---|---|
| 640×480 | 4:3 | Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX, RG ARC-D, RG300X, MagicX Zero 28, XU Mini M, BatleXP G350, GKD Pixel 2, GKD Bubble, GCS H36S | 12px margin, 8px gutter, 148×95 tiles, 320×40 bar, 8-row lists |
| 720×480 | 3:2 | Anbernic RG34XX, RG34XX SP (and RG SP) | 12px margin, 8px gutter, 168×95 tiles, 320×40 bar, 344/344 split |
| 720×720 | 1:1 | Anbernic RG CubeXX, Powkiddy RGB30 | 12px margin, 8px gutter, 168×168 tiles, 360×44 bar, 11-row lists |
| 1024×768 | 4:3 | TrimUI Brick, Brick Pro, Powkiddy RGB20 Pro | 14px margin, 12px gutter, 240×154 tiles, 512×64 bar, 1.6× HiDPI fonts |
| 1280×720 | 16:9 | TrimUI Smart Pro, Smart Pro S & Mini-HDMI TV output | 14px margin, 12px gutter, 304×150 tiles, 480×60 bar, 620/620 split |

## On-device setup, 82 console cards, and clean uninstall without SSH

Includes 3 ordered Task Toolkit scripts built on muOS's built-in Python and ImageMagick. The UI follows your muOS language (EN or RU) automatically. Presets are As in Screenshots (Recommended), Gentle (No Global Settings), and Customize…

### Plain-English handheld setup (3 Task Toolkit scripts)
Run 1. NeoRetro - Setup & Menu for device artwork and Explore layouts, 2. NeoRetro - Toggle Dark & Light with live progress, or 3. NeoRetro - Uninstall & Restore right on the device.

### 100% official console & device art (82 platforms · 32 boards)
Recognizes 32 Supernova board IDs (12 dedicated Anbernic and TrimUI renders, shared-shell renders for Brick Pro, Smart Pro S, RG35XX 2024 and OG, NeoRetro emblem fallback; V10 480×320 and RG Vita Pro 1920×1080 fall back to 640×480 assets) and covers all 82 official muOS platforms.

### Covers sized to the right column (Safe right-pane cover geometry)
Setup applies the right pane geometry with As in Screenshots, or when you enable the cover geometry module in Customize… (Gentle leaves visual/* untouched). v3 cards render 1:1 inside the right column, and raw covers of any size stay inside it without stretching fullscreen. Legacy 640x480 cards with the cover in the right half are cropped losslessly inside box/ and box_* folders, and every original is backed up first.

### Opt-in RetroArch theme sync (3 RetroArch styles)
Matches Ozone, XMB, or RGUI to your NeoRetro Dark or Light palette and accent pair. Keeps your current RetroArch driver by default and never touches core overrides or remaps.

### Auto collages & Day/Night switch (0% idle CPU · RGB Suite safe)
Rebuilds 1 to 4 tile collection collages only when folders change and pauses during gameplay. Day/Night switching updates themes, box art, and RetroArch while yielding to RGB Suite in External mode.

### One-click reversible uninstall (Backup first)
Every touched file is backed up before any change. Uninstall & Restore stops background tasks, clears managed carousel markers, and puts back your original box art settings and all 33 managed RetroArch keys. Folder cards you replaced stay on the SD card, the previous original stays in the backup folder, and older untracked folder cards may remain.

## Common questions

### Do I need NeoRetro Companion to use the themes?
No. NeoRetro-Dark.muxthm and NeoRetro-Light.muxthm are standalone muOS themes containing only standard theme assets, 1,094 custom glyphs, and stick RGB configs. They open Content Explorer in Classic List view across all 5 resolutions with 6 accents, compact bars, opaque HUD overlays, and all 82 official platforms as 119 short ROM folder aliases (v1.4.0: 22 aliases for 19 platforms; next release / main: all 82).

### Does NeoRetro cover all systems in muOS, including Neo Geo CD and uncommon consoles?
Yes. Standalone themes ship 119 short ROM folder aliases covering all 82 official muOS platforms (v1.4.0: 22 aliases for 19 platforms; next release / main: all 82), and NeoRetro Companion adds hardware spec cards, matching for arbitrary and long folder names via core.cfg, and a generic fallback card, covering 100% of folder.json including Neo Geo CD, WonderSwan, Virtual Boy, PC-FX, Wii, PICO-8, and ScummVM. Companion has covered all 82 since v1.2.1.

### Does NeoRetro theme RetroArch (Ozone, XMB, and RGUI)?
Yes, via the opt-in RetroArch sync in NeoRetro Companion (NeoRetro-Companion-Supernova.muxzip on 2612 or NeoRetro-Companion.muxzip on 2601/2606; Task Toolkit -> NeoRetro Tasks -> 1. NeoRetro - Setup & Menu). It keeps your current menu_driver by default, leaves core overrides and remaps untouched, follows Day/Night switches, and restores the original values of all 33 managed keys on Uninstall & Restore.

### Does NeoRetro work on TrimUI Brick (1024×768), RG CubeXX (720×720), RG34XX (720×480), and TrimUI Smart Pro (1280×720)?
Yes. NeoRetro ships separate per-resolution layouts, margins, grid cells, font scales, and 0..9 HUD overlays for all 5 muOS resolutions instead of stretching 4:3 assets. Live hardware testing on an Anbernic RG 40XX H (640×480) covered both muOS 2606.0 Andromeda and 2612 Supernova, and the other 4 resolution layouts were checked on-device via muOS FAQ #48 resolution switching. Off-native screens such as V10 480×320 and RG Vita Pro 1920×1080 fall back to the 640×480 layout.

### Does NeoRetro work with Pickles in muOS 2606.0 Andromeda and 2612 Supernova?
Yes. Pickles inherits the active theme automatically for Pause menus, lists, and footers. On 2601.0 Jacaranda and 2606.0 Andromeda, NeoRetro's opaque 0..9 HUD overlays render over Pickles and RetroArch. On 2612 Supernova the firmware no longer reads the theme's in-game volume PNG overlays, so those bars come from the firmware, while Theme Lab still reads the boot, reboot, and shutdown palette JSONs and icons render at native size.

### Can I switch between the horizontal Explore carousel and classic game lists?
Yes. Standalone themes default to Classic List view. With NeoRetro Companion installed, open 1. NeoRetro - Setup & Menu in Task Toolkit to pick List, Hybrid (3-slot console carousel on root plus fast game lists inside folders), or Full Carousel. Upgrading from v1.2.0 Hybrid or Full Carousel requires updating both themes and Companion, then re-running Setup & Menu.

### Does NeoRetro work with non-English muOS interface languages?
Yes. The upper Main Menu showcase leaves the title area open for muOS's native Weblate translations instead of baking English headings into the background artwork.

### Will Companion conflict with RGB Suite, Scrappy, Artie, or Boxart Buddy?
No. Night RGB dimming yields to RGB Suite whenever External mode is active. The safe right pane geometry applies with As in Screenshots, or when you enable the cover geometry module in Customize… (Gentle leaves visual/* untouched): v3 cards render 1:1 inside the right column, and raw covers of any size stay inside it without stretching fullscreen. Legacy 640x480 cards with the cover in the right half are cropped losslessly inside box/ and box_* folders, and Uninstall & Restore puts your originals back.

## muos-observer for muOS

Tracks your playtime, sleep battery drain (Battery Lab), and Gaming Wrapped summaries in SQLite, with Home Assistant MQTT, Prometheus, Grafana, and Zabbix exports styled in the same NeoRetro palettes.
- https://websanya.github.io/muos-observer/
- Author: Alexander Goncharov (`websanya`), https://websanya.ru/
