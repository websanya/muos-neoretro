# NeoRetro Dark & Light themes for muOS Andromeda.

> Dark and Light themes built for all 5 muOS Andromeda screen sizes, with 82 console cards, 1,094 custom icons, and opaque in-game HUDs. Both work standalone out of the box, or add the no-SSH Companion pack for carousel view, box art framing, and RetroArch themes.

- Canonical page: https://websanya.github.io/muos-neoretro/
- GitHub: https://github.com/websanya/muos-neoretro
- Release `v1.3.2`: https://github.com/websanya/muos-neoretro/releases/tag/v1.3.2
- `llms.txt`: https://websanya.github.io/muos-neoretro/llms.txt

## Three Explore layouts you can switch on the handheld

Standalone .muxthm themes open Content Explorer in Classic List view right away, now with 22 built-in console folder cards. Add the optional Companion pack and pick List, Hybrid, or Full Carousel inside the Setup & Menu script.

### Dual-column list with a recessed cover stage (`Theme only`)
Default layout for standalone .muxthm themes with no Companion scripts required. Raw covers of any aspect ratio sit cleanly on a soft borderless recessed stage baked into the wallpaper, no box inside a box.
- Fast scrolling through large ROM folders with 8 to 11 visible rows depending on screen height.
- Ships 22 built-in console folder cards across all 5 resolutions and omits default.png so your own .jpg cards are never shadowed.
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
| 640×480 | 4:3 | Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX | 12px margin, 8px gutter, 148×95 tiles, 320×40 bar, 8-row lists |
| 720×480 | 3:2 | Anbernic RG34XX, RG34XX SP (and RG SP) | 12px margin, 8px gutter, 168×95 tiles, 320×40 bar, 344/344 split |
| 720×720 | 1:1 | Anbernic RG CubeXX | 12px margin, 8px gutter, 168×168 tiles, 360×44 bar, 11-row lists |
| 1024×768 | 4:3 | TrimUI Brick | 14px margin, 12px gutter, 240×154 tiles, 512×64 bar, 1.6× HiDPI fonts |
| 1280×720 | 16:9 | TrimUI Smart Pro & Mini-HDMI TV output | 14px margin, 12px gutter, 304×150 tiles, 480×60 bar, 620/620 split |

## On-device setup, 82 console cards, and clean uninstall without SSH

Includes 3 ordered Task Toolkit scripts built on muOS's built-in Python and ImageMagick. The UI follows your muOS language (EN or RU) automatically. Choose Art Only (no background tasks), Full Setup, or Custom.

### Plain-English handheld setup (3 Task Toolkit scripts)
Run 1. NeoRetro - Setup & Menu for device artwork and Explore layouts, 2. NeoRetro - Toggle Dark & Light with live progress, or 3. NeoRetro - Uninstall & Restore right on the device.

### 100% official console & device art (82 platforms · 12 handhelds)
Matches boot logos and splashes to your exact handheld and covers all 82 official muOS platforms (from Famicom and Neo Geo CD to Wii and PICO-8) with covers that sit cleanly on the recessed stage.

### Consistent monochrome menu glyphs (1,094 custom icons)
Every Settings menu, Task Toolkit script, Archive Manager entry, and Apps list item uses custom vector-drawn NeoRetro glyphs instead of blank or mismatched stock icons.

### Opt-in RetroArch theme sync (3 RetroArch styles)
Matches Ozone, XMB, or RGUI to your NeoRetro Dark or Light palette and accent pair. Keeps your current RetroArch driver by default and never touches core overrides or remaps.

### Auto collages & Day/Night switch (0% idle CPU · RGB Suite safe)
Rebuilds 1 to 4 tile collection collages only when folders change and pauses during gameplay. Day/Night switching updates themes, box art, and RetroArch while yielding to RGB Suite in External mode.

### One-click reversible uninstall (Backup first)
Every touched file is backed up before any change. Uninstall & Restore stops background tasks, clears managed carousel markers, and puts back your original box art settings and all 33 managed RetroArch keys.

## Install on muOS Andromeda in 3 steps

Both .muxthm themes work standalone in Classic List view. Add NeoRetro-Companion.muxzip if you want device artwork, all 82 console cards, Explore view modes, a safe right pane cover layout, RetroArch themes, or Day/Night switching.

1. Copy archives to ARCHIVE/. Download NeoRetro-Dark.muxthm and/or NeoRetro-Light.muxthm (plus optional NeoRetro-Companion.muxzip) into SD1/ARCHIVE/ or SD2/ARCHIVE/.
2. Install in Archive Manager. Open Applications -> Archive Manager on your handheld to install the archives, then pick NeoRetro under Configuration -> Customisation -> Theme Picker.
3. Run Companion setup (optional). If you added Companion, open Applications -> Task Toolkit -> NeoRetro Tasks -> 1. NeoRetro - Setup & Menu. Switch Explore layouts or RetroArch styles anytime from Task Toolkit.

Standalone .muxthm themes never touch RetroArch configs, box art settings, or Pickles. Companion's RetroArch sync is opt-in and keeps your driver and core overrides intact, the safe right pane geometry keeps raw covers inside the pane instead of stretching them fullscreen, legacy 640x480 cards are cropped losslessly inside box/ and box_* dirs with atomic backups, and Uninstall & Restore reverts your originals and all 33 managed RetroArch keys.

- `NeoRetro-Dark.muxthm`: https://github.com/websanya/muos-neoretro/releases/download/v1.3.2/NeoRetro-Dark.muxthm
- `NeoRetro-Light.muxthm`: https://github.com/websanya/muos-neoretro/releases/download/v1.3.2/NeoRetro-Light.muxthm
- `NeoRetro-Companion.muxzip`: https://github.com/websanya/muos-neoretro/releases/download/v1.3.2/NeoRetro-Companion.muxzip

## Common questions

### Do I need NeoRetro Companion to use the themes?
No. NeoRetro-Dark.muxthm and NeoRetro-Light.muxthm are standalone muOS themes containing only standard theme assets, 1,094 custom glyphs, and stick RGB configs. They open Content Explorer in Classic List view across all 5 resolutions with 6 accents, compact bars, opaque HUD overlays, and 22 built-in console folder cards.

### Does NeoRetro cover all systems in muOS, including Neo Geo CD and uncommon consoles?
Yes. Starting in v1.2.1, NeoRetro Companion ships custom artwork and hardware spec cards for all 82 official muOS platforms (100% of folder.json), including Neo Geo CD, WonderSwan, Virtual Boy, PC-FX, Wii, PICO-8, and ScummVM.

### Does NeoRetro theme RetroArch (Ozone, XMB, and RGUI)?
Yes, via the opt-in RetroArch sync in NeoRetro-Companion.muxzip (Task Toolkit -> NeoRetro Tasks -> 1. NeoRetro - Setup & Menu). It keeps your current menu_driver by default, leaves core overrides and remaps untouched, follows Day/Night switches, and restores the original values of all 33 managed keys on Uninstall & Restore.

### Does NeoRetro work on TrimUI Brick (1024×768), RG CubeXX (720×720), RG34XX (720×480), and TrimUI Smart Pro (1280×720)?
Yes. NeoRetro ships separate per-resolution layouts, margins, grid cells, font scales, and 0..9 HUD overlays for all 5 muOS resolutions instead of stretching 4:3 assets. Live hardware testing ran on an Anbernic RG 40XX H (640×480); all 5 resolution layouts were checked on-device via muOS FAQ #48 resolution switching.

### Does NeoRetro work with Pickles in muOS 2606.0 Andromeda?
Yes. Pickles inherits the active theme automatically for Pause menus, lists, and footers, and NeoRetro's opaque 0..9 HUD overlays render cleanly over both Pickles and RetroArch.

### Can I switch between the horizontal Explore carousel and classic game lists?
Yes. Standalone themes default to Classic List view. With NeoRetro Companion installed, open 1. NeoRetro - Setup & Menu in Task Toolkit to pick List, Hybrid (3-slot console carousel on root plus fast game lists inside folders), or Full Carousel. Upgrading from v1.2.0 Hybrid or Full Carousel requires updating both themes and Companion, then re-running Setup & Menu.

### Does NeoRetro work with non-English muOS interface languages?
Yes. The upper Main Menu showcase leaves the title area open for muOS's native Weblate translations instead of baking English headings into the background artwork.

### Will Companion conflict with RGB Suite, Scrappy, Artie, or Boxart Buddy?
No. Night RGB dimming yields to RGB Suite whenever External mode is active. Setup applies a safe right pane geometry (boxart = 0, boxartalign = 8, boxartscale = 47, boxartpadding = 12 at divisor 400) that keeps raw covers inside the right pane without stretching them fullscreen, legacy 640x480 right-half cards are cropped losslessly inside box/ and box_* folders, and Uninstall & Restore puts your originals back.

## muos-observer for muOS

Tracks your playtime, sleep battery drain (Battery Lab), and Gaming Wrapped summaries in SQLite, with Home Assistant MQTT, Prometheus, Grafana, and Zabbix exports styled in the same NeoRetro palettes.
- https://websanya.github.io/muos-observer/
- Author: Alexander Goncharov (`websanya`), https://websanya.ru/
