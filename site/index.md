# NeoRetro Dark & Light themes for muOS Andromeda.

> Two standalone .muxthm themes built natively across all 5 muOS (MustardOS) resolutions from 640×480 to 1280×720 for Anbernic RG40XX, RG35XX, RG34XX, RG CubeXX, and TrimUI Brick and Smart Pro. Both open Explore as a classic list with opaque Pickles and RetroArch HUDs, while the optional no-SSH Companion pack adds the 3-slot Explore carousel and opt-in RetroArch Ozone, XMB, and RGUI theme sync.

- Canonical page: https://websanya.github.io/muos-neoretro/
- GitHub: https://github.com/websanya/muos-neoretro
- Release `v1.2.0`: https://github.com/websanya/muos-neoretro/releases/tag/v1.2.0
- `llms.txt`: https://websanya.github.io/muos-neoretro/llms.txt

## Three Explore layouts you can switch on the handheld

Standalone .muxthm themes open Content Explorer as a classic dual-column list (muxplore.ini). With optional Companion, run NeoRetro - Explore View Mode to switch to Hybrid or the 3-slot horizontal carousel (NAVIGATION_TYPE = 0). If you already run v1.2.0 Hybrid or Full Carousel, update both themes and Companion and run NeoRetro - Explore View Mode again.

### Console carousel + fast game lists (`gridmodecontent=1 + .nogrid`)
Browse consoles horizontally in a 3-slot carousel with release-year tags, then press A to drop into a dual-column game list using tracked .nogrid markers.
- Builds compact side cards (<name>.png) and framed center cards (<name>_focused.png) with BIT • YEAR tags.
- Swaps scheme/muxplore.ini to the NAVIGATION_TYPE = 0 carousel layout alongside a warm cream backdrop on Light or soft radial glow on Dark.
- Tracks only NeoRetro-created .nogrid markers so your own folder settings stay untouched.

### Horizontal carousel for consoles and games (`gridmodecontent=1 (All folders)`)
Scroll horizontally through both systems and scraped box art in the 3-slot carousel while keeping true NES, DOS, GBA, and PS1 cover proportions.
- Auto-crops pre-framed NeoRetro cards or uses raw covers from Scrappy, Artie, and Boxart Buddy directly.
- Fades side cards into the Light or Dark backdrop so the center card stands out.
- Keeps grid_dark and grid_light in sync whenever you switch between Dark and Light.

### Dual-column list with a built-in cover frame (`gridmodecontent=0`)
Default layout for standalone .muxthm themes (scheme/muxplore.ini), with no Companion scripts required. Standard scraped box art sits inside the right-hand frame baked into the wallpaper.
- Fast scrolling through large ROM folders with 8 to 11 visible rows depending on screen height.
- Works with raw Scrappy, Artie, Boxart Buddy, and Skraper covers as well as NeoRetro framed cards.
- Switch back anytime from Explore View Mode or Uninstall & Restore.

## Video loops tuned for H700 software decoding

I switched the main-menu loop from H.264 High at 24 fps to native-resolution MPEG-4 at 10 fps.

### Video at the screen’s native resolution
Each archive includes MPEG-4 video sized for each screen, so LVGL can display it without upscaling.

### 21s screensaver with fade-outs and dithering
Each of the 7 consoles fades in, holds, and fades out before the next appears so silhouettes never ghost. Stationary 4×4 Bayer dithering removes dark-mode MPEG-4 gradient banding.

### No background video on other screens
Animated backgrounds stay off (ANIMATED_BACKGROUND = 0) everywhere except the Main Menu (muxlaunch.mp4, ~49 KB at 640×480, with a static muxlaunch.png fallback). Explore, Collections, Config, and Pickles run zero video decoders.

## One layout spec across all 5 native muOS resolutions

| Resolution | Aspect | Supported muOS handhelds | Layout geometry |
|---|---|---|---|
| 640×480 | 4:3 | Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX | 12px margin, 8px gutter, 148×95 tiles, 320×40 bar, 8-row lists |
| 720×480 | 3:2 | Anbernic RG34XX, RG34XX SP (and RG SP) | 12px margin, 8px gutter, 168×95 tiles, 320×40 bar, 344/344 split |
| 720×720 | 1:1 | Anbernic RG CubeXX | 12px margin, 8px gutter, 168×168 tiles, 360×44 bar, 11-row lists |
| 1024×768 | 4:3 | TrimUI Brick | 14px margin, 12px gutter, 240×154 tiles, 512×64 bar, 1.6× HiDPI fonts |
| 1280×720 | 16:9 | TrimUI Smart Pro & Mini-HDMI TV output | 14px margin, 12px gutter, 304×150 tiles, 480×60 bar, 620/620 split |

## On-device setup, RetroArch theme sync, and clean uninstall without SSH

Written in POSIX sh and muOS's built-in Python 3.11 stdlib with ImageMagick. Choose Lite (art only, no daemons), Full, or Custom.

### On-device setup menu (Lite / Full / Custom)
Runs inside muOS Task Toolkit. Pick Lite for static art with no background scripts, Full for everything, or toggle each module on its own.

### RetroArch theme sync (v1.2.0 · 3 drivers)
Opt-in Dark and Light themes for Ozone, XMB, and RGUI across all 3 accent pairs. Keeps your active menu_driver by default and leaves core overrides and remaps untouched.

### Device, console & box art (12 handhelds · 33 systems)
Reads /opt/muos/device/config/ for boot logos and splashes and matches 33 console cards via core.cfg. Setup and Frame System Boxart align box art (Fullscreen + Behind, Middle Right, padding off) while keeping disabled box art off.

### Live collection watcher (0% idle CPU)
Sleeps on blocking Linux inotify + select(), pauses during Pickles or RetroArch gameplay, and rebuilds 1 to 4 tile collages in ~1-1.5s.

### Day/Night & stick RGB (RGB Suite safe)
Switches Dark and Light themes, boxart/grid folders, muxplore walls and schemes, accent pairs, and RetroArch (when enabled) on schedule or manually. Yields to RGB Suite in External mode.

### Reversible uninstall (Backup first)
Companion backs up every touched file before making changes. Uninstall & Restore stops daemons, deletes managed .nogrid markers, and restores original box art settings, backed-up files, and all 33 managed RetroArch keys.

## Install on muOS Andromeda in 3 steps

Both .muxthm themes work standalone in classic List Explore. Add NeoRetro-Companion.muxzip if you want device artwork, the 3-slot Explore carousel, box art alignment, RetroArch theme sync, or Day/Night switching.

1. Copy archives to ARCHIVE/. Download NeoRetro-Dark.muxthm and/or NeoRetro-Light.muxthm (and optionally NeoRetro-Companion.muxzip) to SD1/ARCHIVE/ or SD2/ARCHIVE/.
2. Install in Archive Manager. Open Applications -> Archive Manager on your handheld to install the theme files, then select NeoRetro under Configuration -> Customisation -> Theme Picker.
3. Optional: run Companion setup. If you installed Companion, open Applications -> Task Toolkit -> NeoRetro - Setup & Personalize. Adjust layouts anytime via Explore View Mode or RetroArch Theme.

- `NeoRetro-Dark.muxthm`: https://github.com/websanya/muos-neoretro/releases/download/v1.2.0/NeoRetro-Dark.muxthm
- `NeoRetro-Light.muxthm`: https://github.com/websanya/muos-neoretro/releases/download/v1.2.0/NeoRetro-Light.muxthm
- `NeoRetro-Companion.muxzip`: https://github.com/websanya/muos-neoretro/releases/download/v1.2.0/NeoRetro-Companion.muxzip

## Common questions

### Do I need NeoRetro Companion to use the themes?
No. NeoRetro-Dark.muxthm and NeoRetro-Light.muxthm are standalone muOS themes containing only standard theme files and rgbconf.sh. They open Content Explorer as a classic List across all 5 resolutions, with 6 accents, compact bars, opaque HUD overlays, and built-in boxart frames.

### Does NeoRetro theme RetroArch (Ozone, XMB, and RGUI)?
Yes, via the opt-in RetroArch Theme Sync module inside NeoRetro-Companion.muxzip (Task Toolkit -> NeoRetro - RetroArch Theme, or Custom setup step 7/7). It keeps each driver's native RetroArch layout, keeps your current menu_driver by default (with optional driver switching) and never touches core overrides, follows Day/Night switches, and restores the original values of all 33 managed keys via Disable & Restore Original RetroArch or Uninstall & Restore.

### Does NeoRetro work on TrimUI Brick (1024×768), RG CubeXX (720×720), RG34XX (720×480), and TrimUI Smart Pro (1280×720)?
Yes. NeoRetro ships separate per-resolution layouts, margins, grid cells, font scales, and 0..9 HUD overlays for all 5 muOS resolutions instead of stretching 4:3 assets. Live hardware testing ran on an Anbernic RG 40XX H (640×480); all 5 resolution layouts were checked via muOS FAQ #48 resolution switching.

### Does NeoRetro work with Pickles in muOS 2606.0 Andromeda?
Yes. Pickles inherits the active theme automatically for Pause menus, lists, and footers, and NeoRetro's opaque 0..9 HUD overlays render cleanly over both Pickles and RetroArch.

### Can I switch between the horizontal Explore carousel and classic game lists?
Yes. Standalone themes default to List view (muxplore.ini). With NeoRetro Companion installed, run NeoRetro - Explore View Mode in Task Toolkit to pick List, Hybrid (3-slot NAVIGATION_TYPE = 0 console carousel on root plus fast game lists inside folders), or Full Carousel. Upgrading from v1.2.0 Hybrid or Full Carousel requires updating both themes and Companion, then re-running Explore View Mode.

### Does NeoRetro work with non-English muOS interface languages?
Yes. Since v1.1.1, the upper Main Menu showcase leaves the title area open for LVGL's translated CURRENT_ITEM_LABEL from Weblate instead of baking English headings into the background PNG.

### Will Companion conflict with RGB Suite, Scrappy, Artie, or Boxart Buddy?
No. Night RGB dimming checks RGB_EXTERNAL and yields to RGB Suite in External mode. Companion Setup and Frame System Boxart align muOS box art to Fullscreen + Behind, Middle Right, padding off (leaving disabled box art off) so full-screen cards sit inside the frame while raw covers stay on the right, and Uninstall & Restore puts your originals back.

### What format is the main-menu animation?
muxlaunch.mp4 is a six-second native-resolution MPEG-4 loop at 10 fps, about 49 KB at 640×480. A static muxlaunch.png fallback is included. Other screens use static backgrounds.

## muos-observer for muOS

muos-observer tracks your playtime and sleep battery drain in SQLite, builds Gaming Wrapped summaries, and exports Prometheus, Grafana, and Zabbix metrics in the same NeoRetro style. The dashboard and summary cards use the same NeoRetro palettes.
- https://websanya.github.io/muos-observer/
- Author: Alexander Goncharov (`websanya`), https://websanya.ru/
