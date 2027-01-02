# Changelog

All notable changes to NeoRetro (`NeoRetro Dark`, `NeoRetro Light`, and `NeoRetro Companion`) are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Added dedicated 3/4 handheld renders for Powkiddy V20, Powkiddy V90S, Powkiddy X55, GKD Bubble, BatleXP G350, Generic L35, and GCS H36S, replacing `neoretro_emblem.png` in `DEVICE_DB` for `pwk-v20`, `pwk-v90s`, `rk-bubble`, `rk-g350-v`, `rk-l35`, and `gcs-h36s`, plus `DEVICE_DB` support and detection aliases for the new `pwk-x55` board. This removes the emblem fallback across all 35 physical muOS 2612 Supernova boards (31 unique handheld renders plus 3 shared-shell families). Update Companion, then rerun Setup to refresh personalized artwork.
- Added dedicated 3/4 handheld renders for Powkiddy RGB30, Powkiddy RGB20 Pro, and Powkiddy V10, replacing `neoretro_emblem.png` in `DEVICE_DB` for `pwk-rgb30`, `pwk-rgb20pro`, and `pwk-v10`. Update Companion, then rerun Setup to refresh personalized artwork.
- Added dedicated 3/4 renders for Miyoo A30, Miyoo Flip, MagicX Zero 28, MagicX XU Mini M, and GKD Pixel 2, plus `DEVICE_DB` support for `miyoo-a30` and `miyoo-flip`. Update Companion, then rerun Setup to refresh personalized artwork.
- Added dedicated 3/4 handheld renders for Anbernic RG35XX Pro, RG ARC-D, RG Vita Pro, and RG300X. Update Companion, then rerun Setup to refresh personalized artwork.
- Expanded standalone `.muxthm` `catalogue/Folder/box/<res>/` artwork from 22 to 119 lowercase short ROM folder aliases covering all 82 official platforms (`j2me`/`java`, `3do`, `saturn`, `dos`, `doom`, `amiga`, `scummvm`, `openbor`, `tic80`, `ports`/`portmaster`, and others) across all 5 resolutions. `default.png` stays omitted, so custom `.jpg` cards for non-aliased folders remain visible. Built-in cards now take priority over `MUOS/info/catalogue/Folder/box/` for all 119 alias names (previously 22) until Companion retires them or you delete `<theme>/catalogue/Folder/box/`.

### Changed
- `tools/build-companion.py` now quantizes packaged `devices/*.png` renders to 256-color indexed PNG with alpha (`LIBIMAGEQUANT` with `FASTOCTREE` fallback), cutting packaged device artwork by 69% with `LIBIMAGEQUANT` (about 44 KB per handheld).
- Redrew `assets/devices/tui-spoon.png` (16:9 TrimUI Smart Pro / Smart Pro S), `assets/devices/tui-brick.png` (TrimUI Brick / Brick Pro), and `assets/devices/rg35xx-plus.png` (Anbernic RG35XX Plus / 2024 / OG) to match the unified 3/4 angle of the other handhelds. Rerun Companion Setup to update existing personalized artwork.
- Updated `companion/device_personalizer.py` to keep `portmaster.png` alongside `ports.png` synced atomically with the device-personalized PortMaster card (and backed up once, skipping symlinks) when built-in theme aliases remain active.

### Fixed
- Fixed a loop-variable shadowing bug in `companion/device_personalizer.py` (`tdir` overwritten inside `personalize_portmaster_cards()`) that skipped generating Light PortMaster cards when theme syncing ran.
- Fixed `personalize_theme()` sizing its canvas from raw native panel dimensions (`1920×1080` on RG Vita Pro, `480×320` on Powkiddy V10) instead of the resolved fallback `res` (`640×480`), so bootlogo, charge, and splash footer draws stay on-canvas.

## [1.4.0] - 2026-12-30

### Added
- Added optional author and support information to Companion, with an offline QR saved to Screenshots on request. Both themes include the support address in their credits.
- Theme Lab now opens the boot, reboot and shutdown screens with the colors of the selected NeoRetro palette.
- Added a Companion archive for muOS 2612 Supernova. It runs from `hook/startup/` and imports the schedule and cover backups from older installations. Jacaranda and Andromeda still use the original `init/` archive ([#21](https://github.com/websanya/muos-neoretro/pull/21)).
- Added Restart, Trophy and Extension glyphs to both themes.
- Device Personalizer now recognizes 32 board IDs from muOS 2612 Supernova, including TrimUI Smart Pro S and Brick Pro, MagicX Zero 28 and XU Mini M, Powkiddy RGB30 and RGB20 Pro, Anbernic RG ARC-D, RG Vita Pro, RG300X and RG35XX 2024/Pro, BatleXP G350, GKD Pixel 2 and Bubble, and GCS H36S. Boards without a dedicated or shared-shell render use `neoretro_emblem.png`, and screens outside the 5 native theme resolutions (`480×320` on V10 and `1920×1080` on RG Vita Pro) fall back to `640×480` theme assets. Tested live on RG40XX H ([#12](https://github.com/websanya/muos-neoretro/issues/12)).

### Fixed
- Theme Picker now shows the current Home and volume bar previews for both palettes at 640×480 ([#21](https://github.com/websanya/muos-neoretro/pull/21)).
- Removing Companion or disabling its background tasks keeps startup enabled when muOS Observer still uses it.
- When an update replaces your handheld on the Content card or grid, open Setup & Menu to restore it. Setup keeps custom images.
- Setup now restores the Explore background and layout after a theme update resets Hybrid or Carousel to List. It keeps custom layouts.
- Restored the larger center tile in the Explore carousel. On Supernova, choosing As in Screenshots for the first time hides empty folders and shows item counts. Later runs keep your changes.
- Kept the Home icons inside their cards and aligned the names of all three Task Toolkit entries.
- Updated the version on the personalized Content banner after theme upgrades. Setup and Uninstall now leave manually replaced Content artwork in place.
- Applied the scheduled palette earlier during startup. Preserved manually edited artwork, folder layouts and disabled sleep timers during setup and removal ([#12](https://github.com/websanya/muos-neoretro/issues/12)).

## [1.3.2] - 2026-12-26

### Fixed
- Expanded legacy Companion task cleanup from v1.0.x-v1.1.x to scan `/opt/muos/share/task` (the directory extracted by muOS and read by `muxtask.c`), `/mnt/usb/MUOS/task`, and root `task/` directories ([#18](https://github.com/websanya/muos-neoretro/pull/18)).
- Kept cleanup symlink-safe by allowing symlinked task mount roots while refusing symlinked `NeoRetro Tasks` subfolders and symlinked files, and leaving third-party root tasks and numbered `1..3` Hub scripts untouched ([#18](https://github.com/websanya/muos-neoretro/pull/18)).
- Added silent cleanup via `nrv_state.cleanup_legacy_tasks()` across all 7 Companion Python CLI entrypoints, the boot init script `neoretro-coll-watch.sh`, and `prompt_pager.sh` so even launching an older v1.2.x task removes duplicates without polluting JSON output on stdout ([#18](https://github.com/websanya/muos-neoretro/pull/18)).
- Added a bilingual `legacy_cleaned` status message in `1. NeoRetro Setup & Menu.sh` and marked a frontend reload when obsolete entries are deleted ([#18](https://github.com/websanya/muos-neoretro/pull/18)).
- Added shell and Python unit tests covering `NRV_TASK_ROOTS`, root and subfolder cleanup, symlink guards, and Hub uninstall cleanup ([#18](https://github.com/websanya/muos-neoretro/pull/18)).

## [1.3.1] - 2026-12-26

### Added
- Lowered the `version.txt` floor to `2601.0_JACARANDA` for muOS 2601.0 Jacaranda and 2601.1 Funky Jacaranda compatibility ([#15](https://github.com/websanya/muos-neoretro/issues/15)).
- Generated 1:1 PNG glyph fallback trees with `theme_glyphs.build_png_glyph_fallbacks()` ([#15](https://github.com/websanya/muos-neoretro/issues/15)).
- Added `nrv_state.read_muos_version_code()` ([#15](https://github.com/websanya/muos-neoretro/issues/15)).
- `companion/boxart_geometry.py` skips missing `boxartscale` and `boxartpadding` keys on builds below 2606 ([#15](https://github.com/websanya/muos-neoretro/issues/15)).
- `companion/nrv_reconcile.py` skips missing `boxarttransition` and `savescreenshot` keys on builds below 2606 ([#15](https://github.com/websanya/muos-neoretro/issues/15)).
- `companion/nrv_reconcile.py` skips gentle `boxartscale` warnings on builds below 2606 ([#15](https://github.com/websanya/muos-neoretro/issues/15)).
- Added a missing-python3 guard to `companion/nrv_task.sh` ([#15](https://github.com/websanya/muos-neoretro/issues/15)).

### Changed
- Refreshed RG 40XX H live captures.
- Expanded theme previews to 4 slides across all 5 resolutions (including the standalone list view).
- Updated landing page preview assets.

### Fixed
- Replaced static fake progress and battery bars on charge, reboot, shutdown, load, and kiosk splash screens with centered status pills (circular accent dot and high-contrast monospace text) ([#17](https://github.com/websanya/muos-neoretro/pull/17)).
- Replaced the bootlogo progress bar (both built-in and in `companion/device_personalizer.py`) with a centered accent diamond divider ([#17](https://github.com/websanya/muos-neoretro/pull/17)).
- Removed hardcoded Andromeda and 2606.0 labels from bootlogo (`MULTI-RESOLUTION MUOS THEME`), muxlaunch system banners (info, config, reboot, shutdown), and `companion/device_personalizer.py` (MUOS fallback) ([#17](https://github.com/websanya/muos-neoretro/pull/17)).
- Added `tests/test_splash_screens.py` covering all 5 resolutions, WCAG 2.1 contrast, and packaged `.muxthm` archives ([#17](https://github.com/websanya/muos-neoretro/pull/17)).

## [1.3.0] - 2026-12-21

### Added
- Added lossless right-half auto-crop in `companion/bulk_game_framer.py --migrate-legacy` across `box/` and sibling `box_*` directories, with atomic fsync backups (restored on Uninstall), TOCTOU re-stat and PNG IHDR dimension checks, `NRV_Card=v3;cropped_from=WxH` tagging, `companion_lock` serialization, and `right_half_checked.json` caching.
- Replaced per-file ImageMagick probing in `bulk_game_framer.py --list` with pure-stdlib `nrv_state.classify_png_card()` scanning (under 1s on 600+ covers) and updated `find_theme_dirs()` in `companion/nrv_reconcile.py` to select the highest `.neoretro.json` semver with `active_theme` tiebreaking.
- Standalone `.muxthm` packages now bundle built-in 128-color console folder artwork under `catalogue/Folder/box/<res>/` across all 5 native resolutions (22 universal short ROM folder aliases: `gb`, `gbc`, `gba`, `nes`, `fc`, `snes`, `sfc`, `n64`, `nds`, `md`, `genesis`, `sms`, `gg`, `psx`, `psp`, `dc`, `arcade`, `fbneo`, `neogeo`, `pce`, `ports`, and `pico8`). `default.png` is omitted so user `.jpg` cards for non-aliased folders are not shadowed under muOS 2606.0 extension-outer lookup; for those 22 short names, built-in theme aliases take priority on standalone installs until Companion backs them up and retires them (or `<theme>/catalogue/Folder/box/` is removed). Unrecognized folders fall back to the self-framed `none_box.png`.
- Replaced the rigid double-bordered right-hand frame on `wall/muxplore.png` with a soft, borderless recessed stage so raw unframed game covers of any aspect ratio sit cleanly on standalone installs, and self-framed `v3` NeoRetro cards never render a box inside a box.
- Added a declarative reconcile engine (`companion/nrv_reconcile.py`) managing `config.env` with safe single-quoting and allowlist validation without clobbering comments or unknown keys, scoped `--only {explore,daynight,ra}` updates preserving `PRESET`, an active-theme guard blocking cross-theme writes, `state.json` `scan_cache` and `last_warnings`, live stderr streaming, and `v1.2.1` upgrade detection (`needs_v13_upgrade`).
- Reorganized Companion Task Toolkit entries from 8 flat alphabetical scripts into 3 ordered scripts (`1. NeoRetro Setup & Menu.sh`, `2. NeoRetro - Toggle Dark & Light.sh`, `3. NeoRetro - Uninstall & Restore.sh`) backed by shared helpers (`companion/nrv_task.sh`), fail-closed helper checks, shell fallbacks when `python3` is absent, automatic cleanup of legacy `v1.2.x` task filenames on upgrade, and clean removal of the 3 hub scripts on Uninstall.
- Added automatic Russian and English Companion UI localization (`companion/i18n.sh`) reading `/opt/muos/config/settings/general/language`, keeping every prompt within `TASK_OPTION_MAX = 4` with safe `Back` / `Exit` button `B` handling.
- Added automatic frontend cache refresh on `muOS < 2612` (`2606.0 Andromeda`) by writing `0` to `/run/muos/safe_quit` when exiting Task Toolkit after layout, wallpaper, or catalogue changes.
- Added a unified pure-stdlib `v3` card classifier (`nrv_state.classify_png_card`) shared across reconcile, framer, and collection daemon (preventing double-framing of Companion Scrappy outputs and false legacy positives), plus `--migrate-legacy` in `companion/bulk_game_framer.py` to upgrade `v1`/`v2` fullscreen cards directly from clean raw backups.
- Added `nrv_state.retire_theme_folder_aliases()` to back up once and retire built-in `<theme>/catalogue/Folder/box/<res>/*.png` aliases (including real `theme/active/` directories) when Companion manages `MUOS/info/catalogue/Folder/box/`, restoring them cleanly on Uninstall.
- Added `UNEXPECTED_THEME_DEFAULT_FOLDER_CARD`, `MISSING_STANDALONE_FOLDER_CARD`, `FOLDER_CARD_SIZE_MISMATCH`, `FOLDER_CARD_TAG_MISMATCH`, and `NONE_BOX_SIZE_MISMATCH` checks in `tools/control-muos-theme`.
- Added `boxartpaddiv` awareness in `companion/boxart_geometry.py` (`read_pad_div`, `padding_for_div`), scaling right-pane padding across all 6 muOS divisors (`50..800`).
- Added initial right/top/bottom `IMAGE_LIST_PAD_*` values in `muxplore.ini` so `none_box.png` aligns inside the right pane before the first box art refresh.
- Restored per-collection accent color editing alongside `1..4` layout inside `1. NeoRetro Setup & Menu`, writing atomically to canonical `<Collection>/.neoretro.json` (migrating legacy sibling files).

### Changed
- Migrated all Folder, Collection, `none_box.png`, Scrappy/Artie, and framed game cards from fullscreen overlays to self-framed right-pane `v3` canvases (`card_w = (w * 47) // 100`, `card_h = content_h - 2 * stock_pad`, `300x372` at `640x480`) with their own 1x contact shadow inside the canvas.
- Updated `companion/boxart_geometry.py` from `Fullscreen + Behind (2)` / `scale = 100` / `padding = 0` to safe right-pane geometry (`boxart = 0`, `boxartalign = 8`, `boxartscale = 47`, `boxartpadding = 12` at divisor `400`). Raw unframed covers of any resolution now stay inside the right column without stretching fullscreen behind the ROM list, while `v3` cards render 1:1.
- Updated the recommended Companion preset (`As in Screenshots`) to enable `Hybrid` Explore mode (3-slot horizontal console carousel + game lists) by default, show a single-screen plan confirmation, and keep game cover framing as an explicit optional prompt defaulting to raw covers so setup finishes quickly.
- Removed dead `+ 0.7152 * 0` term in `tools/compose-catalogue.py` `_srgb_lum()` (refactor cleanup) and keyed `build/standalone-folder-cards` freshness on a SHA-256 `.stamp` hash (always regenerated in `build-release.py`).

### Fixed
- Fixed a missing `import nrv_state` in `companion/device_personalizer.py` and shortened `done_reload` and `toggle_done` status messages in `companion/i18n.sh` so 640x480 Task Toolkit dialogs fit cleanly without truncation.
- Fixed raw game covers stretching fullscreen after running Companion Setup on `v1.2.1` when unframed covers remained under `boxart = 2` and `boxartscale = 100`.
- Centered `pill_cx_dx`/`pill_cy_dy` and `hdr_mid_dy` against `card_w`/`card_h` for `v3` cards, and aligned `render_full_preview()` with muOS `Middle Right` + `pad=12` coordinates.

## [1.2.1] - 2026-12-18

### Added
- Added **Frame All Systems** (`--all` in `companion/bulk_game_framer.py` with a single sleep-inhibit lock) and numbered `Select System` menu labels (`1. NEC PC Engine (28)`) in `NeoRetro - Frame System Boxart` to prevent muOS `TASK_PROMPT` prefix/duplicate-label glitches ([#10](https://github.com/websanya/muos-neoretro/issues/10)).
- Added default carousel placeholder cards (`Folder/grid/default*.png` and `<System>/grid/default*.png`) in `companion/carousel_grid_builder.py` for non-ROM folders (e.g. video subfolders and files) and unscraped games, using console artwork for known systems or `DIR` / `VID` / `AUD` / `DOC` badges, while preserving user `.jpg`/`.svg` art, guarding case-insensitively against `Default` collisions on FAT/exFAT, and cleaning up cleanly on Uninstall ([#10](https://github.com/websanya/muos-neoretro/issues/10)).
- Expanded NeoRetro's monochrome outline SVG glyph set (`tools/theme_glyphs.py`) from 70 to 1,094 PlutoSVG-safe glyphs covering 100% of the official MustardOS `glyph/` manifest (81 modules including `muxtask`, `muxapp`, `muxinfo`, `muxoption`, `muxcustom`, `muxstorage`, `muxbackup`, `muxtweakgen`, `muxtweakadv`, `muxtester`, `section`, and `footer/{l1,r1,start}`), plus missing upstream Andromeda 2606.0 slots (`hook`, `onlinecores`, `pmf`, `rumble_strength`, `optimised`, `gradient_*`, `muxtask/task`) and an automated glyph coverage test (`tests/test_glyph_coverage.py`).
- Fixed `# ICON:` headers across all Companion Task Toolkit scripts (`companion/scripts/tasks/*.sh`) to use valid official `muxtask/` icon names (`star`, `folder`, `sdcard`, `retroarch`, `theme`, `diagnostic`, `backup`) so every NeoRetro task renders an icon on both NeoRetro and stock muOS themes.
- Expanded console artwork from 33 to 82 dedicated systems with 100% coverage of all 127 official MustardOS `folder.json` entries (5 resolutions, Dark and Light folder cards, carousel pedestals, and Companion folder aliases), adding SNK Neo Geo CD (`neo cd`, `neocd`), Nintendo Famicom Disk System, Game & Watch, Pokemon Mini, GameCube, Wii, SEGA SG-1000, NAOMI, Sammy Atomiswave, Panasonic 3DO, Philips CD-i, Atari 5200 / 8-bit, 7800, Jaguar, Fairchild Channel F, Magnavox Odyssey 2 / Videopac, Epoch Super Cassette Vision, Mattel Intellivision, ColecoVision, GCE Vectrex, Watara Supervision, Mega Duck, Tiger Handheld, Apple Macintosh, Commodore Plus/4, Elektronika BK, Enterprise 128, MSX / MSX2, Sinclair ZX Spectrum, Amstrad CPC, Sharp X1, Sharp X68000, Thomson MO/TO, Palm OS, Java J2ME, OpenBOR, EasyRPG, TIC-80, WASM-4, LowRes NX, MicroW8, PuzzleScript, 2048, Cannonball, Game Music, IPTV, OpenLara, Super Mario War, and Zelda Classic, plus missing official muOS aliases (`turbografx`, `tgcd`, `supergrafx`, `a2600`, `ms`, `nomad`, `sufami`), a generic NeoRetro fallback card (`generic.png`) for any custom ROM folder in list view, and an automated 100% coverage test against official MustardOS `folder.json`.
- Shared pure-stdlib state, locking, atomic I/O, exact active-theme checks, and PNG `tEXt`/IHDR metadata helper (`companion/nrv_state.py`) with unified `state.json` and `flock` serialization across Companion tasks and init scripts.
- New `NeoRetro - Status & Repair` Task Toolkit script (`<= 4` options) reporting active theme, Explore mode, managed vs unknown `.nogrid` markers, unmounted SD entries, visual drift, and RetroArch sync status, with opt-in repair and confirmed cleanup of unknown `.nogrid` files.
- Extracted all Companion Task Toolkit and boot init shell scripts from `tools/build-companion.py` into standalone lintable `.sh` files under `companion/scripts/`, plus pure-stdlib unit tests covering `nrv_state`, `boxart_geometry`, `retroarch_theme_sync`, `carousel_grid_builder`, `prompt_pager.sh`, and 5-resolution layout invariants.

### Fixed
- Fixed double-framing ("frame-in-a-frame") in `companion/bulk_game_framer.py` and `tools/neoretro_coll_daemon.py` by scanning PNG `NRV_Card` `tEXt`/`zTXt` chunks past `IDAT` up to `IEND` (matching ImageMagick's `-set` chunk placement), injecting `NRV_Card` directly after `IHDR`, and refusing to back up or re-frame already-framed cards ([#10](https://github.com/websanya/muos-neoretro/issues/10)).
- Fixed `AttributeError: module 'nrv_state' has no attribute 'active_is_light'` when launching `NeoRetro - Frame System Boxart` (`companion/bulk_game_framer.py`) or `companion/smart_folder_matcher.py` by adding `nrv_state.active_is_light()` and a cross-module `hasattr` regression test across all `companion/*.py` helpers ([#10](https://github.com/websanya/muos-neoretro/issues/10)).
- Centered framed game box art inside the right-hand preview stage (`companion/bulk_game_framer.py`) using `-background none -gravity Center -extent` and bumped the card tag to `v2` so previously framed `v1` cards auto-upgrade from raw backups ([#10](https://github.com/websanya/muos-neoretro/issues/10)).
- Aligned NeoRetro Light and NeoRetro Dark palettes to WCAG 2.1 AA/AAA contrast targets across themes, alternates, HUD overlays, templates, Companion helpers, RetroArch palettes, and site: Light moves to warm ivory `#F8F4EC` with `#FFFFFF` cards, `#8C7D68` stone borders (`3.65:1` / `4.00:1`), softened focus rims (`#B5584F` / `#338075` / `#4D729E`), and deep editorial accent text (`#8F3B33` / `#1B5A51` / `#2C4D75`); Dark preserves `#141122` / `#201B36` with calmer focus rims (`#C86A86` / `#3FA8A0` / `#C9A14A`) and `#6E63A6` outer container highlights.
- Hardened RetroArch Theme Sync (`companion/retroarch_theme_sync.py`):
  - Fails closed on corrupt/invalid `retroarch_orig.json` or orphaned legacy `retroarch.cfg.orig` instead of silently overwriting original backups with themed settings.
  - Stops copying full `retroarch.cfg` (which may hold `cheevos_password`, `cheevos_token`, or netplay secrets) into `retroarch.cfg.orig` and removes any legacy copy on restore.
  - Tracks actually modified keys (`applied_keys`) and `ozone_omarchy_modified` (snapshot v2) for 3-way restore, leaving untouched keys (such as `menu_driver` under `--driver keep`), later user edits, and unmodified `ozone_omarchy.cfg` intact.
  - Splits restore and cleanup stages so backup unlink errors emit a cleanup warning instead of reporting restore failure, and treats an absent `retroarch.cfg` on restore as nothing to restore so Uninstall cannot deadlock (with an explicit `Skip RetroArch & Continue` / `Cancel` prompt if RetroArch restore fails).
  - Uses byte-safe `surrogateescape` + `\n` splitting with last-wins duplicate-key preservation, blocks edits while `retroarch` is running (exit code `2`), gates experimental `ozone_omarchy.cfg` behind `--allow-omarchy`, caches the binary probe by `(path, size, mtime_ns)`, and matches exact `NeoRetro Dark` / `NeoRetro Light` theme names.
- Hardened Explore Carousel & Box Art Companion helpers (`carousel_grid_builder.py`, `boxart_geometry.py`, and Task Toolkit scripts):
  - Tags generated grid PNGs with pure-stdlib `NRV_Grid=1` `tEXt` metadata and tracks Companion-created tiles in `grid_managed.json`; backs up pre-existing user console and game grid art to `grid-orig/` regardless of `--force`, and restores originals while removing only Companion-created tiles via `--restore-grids`.
  - Sets `-gravity NorthWest` explicitly before `-crop` in `_build_art_ops()`, derives per-resolution `NRV_Card` fallback stages from `metrics.json` with PNG IHDR bounds validation, raises pedestal tag minimum to `12pt`, corrects `ATARI LYNX` and `SEGA DREAMCAST` tags, renders monogram fallback cards for unknown ROM folders, and detects case-insensitive / `_focused` / >240-byte filename collisions.
  - Validates active NeoRetro theme, `magick`, `metrics.json`, and non-zero console grid output before mutating `visual/*`, `muxplore.ini`, or `.nogrid`; preserves Python exit codes across BusyBox shell pipes and surfaces RetroArch sync status honestly in Setup.
  - Walks nested ROM subdirectories for Hybrid `.nogrid` (`# neoretro-managed`), writes `nogrid_manifest.txt` atomically before creation, preserves unmounted SD2 entries on removal, syncs diffs on repeat Hybrid and Day/Night, and adds a metadata-keyed `game_grid_cache.json` with active-palette-first builds and re-scrape detection.
  - Distinguishes `ok`, `missing`, `symlink`, `unreadable`, and `invalid` in `boxart_geometry.py`, refuses to mutate settings when `boxart` state is unknown or backup fails, clamps `boxartscale > 100` to `100`, and adds 3-way `--restore` that deletes originally absent visual files while preserving later user edits.
- Made `Left` and `Right` step through every system in the Explore carousel on muOS 2606.0 Andromeda. With `[grid] NAVIGATION_TYPE = 4` (two even rows), muOS swaps the D-pad axes and wraps inside a 3-item row, so `Left` and `Right` only cycled the first three systems. The carousel now uses `NAVIGATION_TYPE = 0`, and `control-muos-theme validate` rejects type `4` on single-row and single-column grids ([#3](https://github.com/websanya/muos-neoretro/issues/3)).
- Content Explorer no longer opens blank on standalone installs. muOS 2606.0 uses a theme `[grid]` for folders that hold only subfolders (the ROMS root) even with Grid Mode off, and without Companion there was no carousel art, so Explore showed only the background and the system name. Both standalone themes now ship `muxplore.ini` as a list. The carousel moved to `scheme/muxplore_carousel.ini`, and Companion's Explore View Mode, Day/Night switcher, and Uninstall swap it together with the Explore wall. `control-muos-theme validate` now fails when Explore enables a grid with hidden labels and no `catalogue/Folder/grid` fallback ([#4](https://github.com/websanya/muos-neoretro/issues/4)). If you use Hybrid or Full Carousel, update Companion together with the themes and run `NeoRetro - Explore View Mode` again.
- NeoRetro cards now sit inside the Explore, Collection, and History frames on stock muOS settings. The cards are full-screen overlays, and the stock 2606.0 box art layout (`Front`, `Bottom Right`, 15% padding) drew them 15px left and 53px up at `640×480`. When the current values shift the cards, Companion Setup, `NeoRetro - Explore View Mode`, and `NeoRetro - Frame System Boxart` now switch box art to `Fullscreen + Behind`, `Middle Right`, and `Box Art Padding` off, and clamp scales outside `0`/`100` to `100` (`boxart_geometry.py`). Unframed covers stay on the right side, and `Uninstall & Restore` puts your previous values back ([#2](https://github.com/websanya/muos-neoretro/issues/2)).
- Folder box art and the `none_box.png` placeholder no longer draw over the Explore carousel, and switching between List and Carousel updates the Explore layout immediately. In muOS 2606.0 (`muxshare.c:1184, 1571`, `muxplore.c:922, 981`), `boxarthide = 0` draws `Folder/box/<system>.png` on the first D-pad move, `boxarthide = 1` with `boxartplaceholder = 1` draws `image/none_box.png` (`ARCHIVE CARTRIDGE`) after exiting a system list back to the carousel, and `theme_cache_load()` (`theme.c:974`) caches parsed `.ini` files by `st_mtime` so `shutil.copy2` from fixed-mtime archives served stale layouts on exFAT. `carousel_grid_builder.py` now writes swapped `muxplore.ini`/`muxplore.png` atomically with a `+2s` mtime bump (skipping identical files to avoid mtime drift), sets `boxarthide = 1` and `boxartplaceholder = 0` in Hybrid/Carousel modes (restoring `boxartplaceholder` in List mode), and notes that LVGL caches the background wall by path so the Explore wallpaper refreshes after a theme reload or reboot.
- Companion `TASK_PROMPT` menus no longer lose options, trigger actions on button `B`, or accept stale output. muOS 2606.0 sets `TASK_OPTION_MAX = 4` (`common/runtime/task_protocol.h`), drops option 5+ silently, and maps `B` to the last option (`common/ui/task_prompt.c`). Fixed menus in Setup, `RetroArch Theme`, and `Status & Repair` keep every prompt at `<= 4` options with a safe cancel/done choice last, and `companion/prompt_pager.sh` paginates dynamic lists 2 items per page (`Next` / `First page`) with page-membership validation and collision-safe navigation labels.

## [1.2.0] - 2026-12-09

### Added
- Optional RetroArch Theme Sync module inside `NeoRetro-Companion.muxzip` (`companion/retroarch_theme_sync.py` and `task/NeoRetro Tasks/NeoRetro - RetroArch Theme.sh`) covering all 3 RetroArch menu drivers (`Ozone`, `XMB`, and `RGUI`) in Dark and Light across all 3 accent pairs (`Rose/Terracotta`, `Cyan/Jade`, `Amber/Cobalt`), while preserving your active `menu_driver` by default and each driver's native UI structure:
  - `Ozone`: pairs bundled `IBMPlexSans-SemiBold.ttf` with compact handheld font scaling (`ozone_font_scale = "2"`, `1.12x` footer and sublabels, `1.08x` clock on 480p and `720x720` screens). Probes the installed RetroArch binary at runtime to write exact 8-key `ozone_omarchy.cfg` palettes where supported, or falls back to built-in `Dracula`, `Nord`, `Gruvbox Dark`, and warm `Solarized Light` themes on RetroArch 1.22.2.
  - `XMB`: enables handheld PSP-scale layout (`xmb_layout = "2"`, `1.5x` scale on compact screens; `0` on `1024×768` and `1280×720`), switches solid monochrome icons to `automatic` (`9`) and `automatic_inverted` (`10`) line-art with `menu_xmb_vertical_fade_factor = "45"`, and bundles 30 native-resolution silk-wave XMB wallpapers (5 resolutions × 6 palettes) dithered with stationary `4×4` Bayer matrices.
  - `RGUI`: bundles 6 NeoRetro `.cfg` presets separating the header (`rgui_title_color`, complementary accent) from the active cursor (`rgui_entry_hover_color`, primary accent), using a 1-tile border (`rgui_border_filler_thickness_enable = "false"`), extended ASCII, and soft letterpress shadows on Light.
- RetroArch Theme Sync in `NeoRetro - Setup & Personalize` (auto-enabled in `Full`, step `7/7` in `Custom`, disabled in `Lite`), automatic RetroArch re-sync inside `neoretro-daynight.sh` on schedule or manual `Toggle Dark & Light`, and exact per-key rollback of all 33 managed `retroarch.cfg` keys (plus `ozone_omarchy.cfg`) via `retroarch_orig.json` in both `NeoRetro - RetroArch Theme` (`Disable & Restore Original RetroArch`) and `NeoRetro - Uninstall & Restore`.
- Unit tests (`tests/test_retroarch_theme_sync.py`) covering runtime tier detection, WCAG contrast checks across all 6 RGUI and Ozone palettes, symlink refusal, `#include` preservation, and exact rollback, integrated into `.github/workflows/validate.yml`.

### Changed
- Updated `README.md`, `README.ru.md`, `site/`, and `1280x640` EN/RU social previews for `v1.2.0` with live RG 40XX H captures of all 6 RetroArch modes (`Ozone`, `XMB`, and `RGUI` in Dark and Light), and clarified that standalone `.muxthm` themes never touch RetroArch configs while Companion's RetroArch sync is opt-in and reversible.

### Fixed
- Calibrated RG 40XX H interactive chassis button hit-zones and added `img { height: auto; }` in `site/styles.css` so Explore Hybrid comparison screenshots and chassis overlays render without aspect distortion.

## [1.1.1] - 2026-12-08

### Changed
- Made the upper `muxlaunch` Main Menu showcase Weblate-friendly by default across all 5 resolutions: removed baked English headings and spec tables from `image/static/muxlaunch/*.png`, moved the 8-pill active indicator to the top row, enabled live translated LVGL `CURRENT_ITEM_LABEL` (`LV_ALIGN_TOP_LEFT`) in `scheme/muxlaunch.ini`, and paired it with universal system paths and language-neutral technical chips (`--showcase-style en-specs` keeps the legacy English 2x2 spec card when building from source).
- Rebuilt the GitHub Pages browser preview (`site/`) with a full-width RG 40XX H stage above the fold, Theater Fullscreen (`F` / `Esc`) with `RG 40XX H` vs `Screen 4:3` switching, mobile touch controls, click-to-zoom screenshot lightbox, live `muxlaunch.mp4` playback, and muOS Andromeda's directional `4px` (`230ms`) selection shake animation matching `MustardOS/frontend/common/ui/nav.c`.
- Updated the `1280x640` EN and RU social preview cards (`social-preview-1280x640*.png`, `site/og-image*.png`) with live RG 40XX H carousel and compact-bar captures, and added `site/ru/` with Russian Open Graph metadata and redirect to `/?lang=ru`.

### Fixed
- Hardened Companion shell scripts, Python build/runtime helpers, landing page CSP (zero `innerHTML`, zero inline scripts), and GitHub Actions workflows (pinned action SHAs, least-privilege permissions, SBOM + build provenance attestation).
- Split `.github/workflows/pages.yml` into separate `build` and `deploy` jobs to prevent GitHub Pages artifact-indexing race failures on push.

## [1.1.0] - 2026-12-06

### Added
- Configured the horizontal Explore carousel in `muxplore.ini` `[grid]` (`ROW_COUNT = 1`, `COLUMN_COUNT = 3`, `NAVIGATION_TYPE = 4`) across all 5 resolutions, with dedicated `wall/muxplore_carousel.png` backdrops (warm cream on Light, soft radial glow on Dark), `wall/muxplore_list.png` backups, and `image/grid/muxplore/default{,_focused}.png` fallbacks.
- Added the Companion Explore mode switcher (`NeoRetro - Explore View Mode.sh` and `carousel_grid_builder.py`) to switch on-device between List (classic dual-pane), Hybrid (horizontal console carousel on root + fast game lists inside system folders via tracked `.nogrid` markers), and Full Carousel (both consoles and games). The switcher renders paired `<name>.png` side cards (softened for Light/Dark) and `<name>_focused.png` framed center cards with generation + release-year tags and true-aspect box art, synced automatically by `neoretro-daynight.sh` and reverted by `Uninstall & Restore`.
- Added [README.ru.md](README.ru.md) with an `English | Русский` switcher and a bilingual (`EN`/`RU`, `System`/`Light`/`Dark`) GitHub Pages preview site under `site/`.

### Fixed
- Replaced ignored `BAR_PANEL_WIDTH` / `BAR_PANEL_HEIGHT` keys in `[bar]` with Andromeda's native `BAR_WIDTH` and `BAR_HEIGHT` keys scaled per resolution (`320×40` at `640×480`), fixing the full-width stretched volume/brightness bar in Main Menu and frontend lists.
- Rendered solid opaque (`alpha = 255`) `0..9` in-game overlay HUD capsules under `<W>x<H>/overlay/{volume,bright,battery}/*.png` (dark `#161224` on Dark; warm beige `#EAE0D0` with a `1px #5C526E` hairline border and `#DDD2BE` empty notches on Light), leaving only the outer drop shadow semi-transparent so gameplay never bleeds through.

## [1.0.2] - 2026-12-06

### Changed
- Replaced the overlapping cross-dissolve in `render_screensaver_mp4` (`screensaver.mp4`) with a 21-second, 12fps `out-in` reel (`in -> hold -> out -> gap`, `3.0s` per console across all 7 consoles and 5 resolutions). The background and 2px even-aligned corner brackets stay on screen while morphing accent colors between consoles, and each console, contact shadow, radial halo, sparkle set, and text block exits before the next appears so silhouettes and captions never overlap.
- Switched `muxlaunch.mp4` and `screensaver.mp4` from H.264 High to native-resolution MPEG-4 with no B-frames and BT.601 limited range. The 10 fps main-menu loop is about 49 KB at `640×480`.
- Applied stationary 4×4 Bayer ordered dithering to the screensaver radial halo to remove dark-mode `mpeg4` gradient banding, and switched RGBA sprite/text fades to tight-bbox RGB+mask compositing to avoid dark fringes from Pillow transparent buffers.

## [1.0.1] - 2026-12-04

### Added
- Generated native 10-step (`0..9`) Andromeda overlay HUD PNG sets under `<W>x<H>/overlay/{volume,bright,battery}/{volume,bright,battery}_0..9.png` for both `NeoRetro Dark` and `NeoRetro Light` across all 5 resolutions (`640×480`, `720×480`, `720×720`, `1024×768`, `1280×720`), working natively over both Pickles and RetroArch.
- Added `Lite / Full / Custom` profile selection to `NeoRetro - Setup & Personalize` (`Task Toolkit`):
  - `Lite`: installs Device Personalizer and 33 Smart Folder cards only, leaving `user_init` untouched (or restoring the backup) with no background daemons.
  - `Full`: turns on all Companion modules.
  - `Custom`: lets you toggle each module ON/OFF and set Day/Night schedule hours (`07:00-20:00`, `06:00-19:00`, `08:00-21:00`, `Manual Only`, `Off`), Dark/Light accent pair, night RGB stick mode, optional screen warmth sync, and Visual Polish / scraper toggles.
- Added overlay validation in `control-muos-theme` verifying that every `<res>/overlay/{volume,bright,battery}` directory includes the complete `0..9` PNG sequence.

### Changed
- Verified native theme inheritance in Pickles (Dark & Light Pause menus and volume bar on RG 40XX H) and updated the Main Menu `Explore Content` runner spec line to `Pickles • RA • Standalone`.
- Adjusted `[navigation] SPACING` and flush-left `footer/lr.svg` + `footer/ud.svg` glyphs so screens with `LR` hints (such as Wi-Fi Network) keep clean separation before `(A)`, and matched HUD overlay PNG padding (~6px transparent margin) to stock Andromeda 2606.0 overlays.
- Removed 18 unused `alternate/*_*.json` transition stubs (`png_recolour_alpha = 0`) flagged as warnings by `muos.dev/tools/theme-validator`.
- Updated `neoretro-daynight.sh` to save the chosen Dark/Light accent pair (`Rose/Terracotta`, `Cyan/Jade`, `Amber/Cobalt`) in `active.txt`, tint stick LEDs to match, and yield to RGB Suite when `Lights Mode = External` (`RGB_EXTERNAL`).
- Stopped any running `neoretro_coll_daemon.py` watcher and restored the backed-up `user_init` when re-running Setup to switch to `Lite` or disable daemons.
- Updated `NeoRetro - Frame System Boxart` to run `bulk_game_framer.py` unbuffered and stream live per-system progress (`<idx>/<total>`) directly to `TASK_STATUS`.

## [1.0.0] - 2026-12-04

### Added
- Paired standalone themes (`NeoRetro-Dark.muxthm` and `NeoRetro-Light.muxthm`) built natively for muOS 2606.0 Andromeda+ with standard theme assets and `rgb/` configs only (no companion scripts bundled).
- Per-resolution layout engine (`tools/layout_spec.py`) across all 5 native resolutions:
  - `640×480` (`4:3`): Anbernic RG40XX H/V, RG35XX Plus/H/SP/2024/Pro, RG28XX
  - `720×480` (`3:2`): Anbernic RG34XX, RG34XX SP (and RG SP)
  - `720×720` (`1:1`): Anbernic RG CubeXX
  - `1024×768` (`4:3` HiDPI): TrimUI Brick
  - `1280×720` (`16:9`): TrimUI Smart Pro & Mini-HDMI output
- Unified 3-layer panel framing across the upper main-menu info card, 4×2 grid tiles, dual-column `Explore` / `Collection` / `History` views, and full-width `Config` / `Apps` / `Info` screens. `NeoRetro Light` uses `#F4EDE0` paper surfaces with muted taupe borders for daytime readability.
- Six palette alternates (`alternate/*.ini`): `Dark`, `Dark_Cyan`, `Dark_Amber` and `Light`, `Light_Jade`, `Light_Cobalt`, each with matching `rgbconf.sh` configs and transition JSONs.
- Aligned header/footer and universal box-art frame: clock and status glyphs sit flush with outer content margins, footer SVGs are trimmed, and `wall/muxplore.png` bakes in a right-hand box-art frame compatible with raw Scrappy / Artie / Boxart Buddy / Skraper covers as well as framed NeoRetro cards.
- Native media and generic splashes: 6-second 24fps `muxlaunch.mp4` ambient loop (~54 KB at `640×480`) with `muxlaunch.png` fallback (`ANIMATED_BACKGROUND = 0` on all other screens), 14-second 7-console `screensaver.mp4` reel, synthesized WAV UI SFX, `music/neoretro_studio.ogg` BGM, and generic `bootlogo` / `charge` / transition splashes.
- Optional `NeoRetro Companion` (`NeoRetro-Companion.muxzip`) Archive Manager pack using POSIX `#!/bin/sh`, muOS's built-in Python 3.11 stdlib, and `/usr/bin/magick`:
  - Device personalizer reads `/opt/muos/device/config/` to tailor `bootlogo`, splashes, `Explore Content` hero/grid icons, and `PortMaster` folder cards for 12 Anbernic and TrimUI handhelds.
  - Live collection art daemon (`inotify`) idles at `0%` CPU, pauses during active games, and generates 1 to 4 tile collage cards in ~1-1.5s with 2-stage raw/framed cover detection (NeoRetro PNG metadata chunk + left-alpha check).
  - On-device collection customizer (`TASK_PROMPT`) overrides accent color, tile layout, pinned games, and subtitle tag per collection via `.neoretro.json`.
  - Smart folder art matcher maps 33 hardware-spec console cards (`CPU`, `Video`, `Audio`, `Year`) to any ROM folder naming scheme via `core.cfg` and SD1/SD2 scans, with automatic backups.
  - Day/Night switcher swaps themes and catalogue `box/` folders on schedule or manually via `NeoRetro - Toggle Dark & Light`, with optional night stick LED dimming/off (`23:00-07:00`) and screen warmth sync.
  - Visual polish and scraper templates add opt-in `boxarttransition = 13` and `savescreenshot = 0`, 5-resolution Scrappy XML templates, Artie PNG masks, and the per-system `NeoRetro - Frame System Boxart` task.
  - `NeoRetro - Uninstall & Restore` stops daemons, removes Companion files, and restores all backed-up artwork, RGB settings, and visual config values.
- `fonts/OFL.txt` (SIL OFL 1.1 for IBM Plex Sans and JetBrains Mono), MIT license for repo source, and dual MIT / GPL-3.0 licensing on `.muxthm` packages for `MustardOS/theme` compatibility.
