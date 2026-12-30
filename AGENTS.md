# Engineering & QA Rules (`muos-neoretro`)

## Supernova development builds

On 2612, Power → Screensaver Type controls the gallery independently of the menu wallpaper. DVD Bounce (1) uses the personalized PNG. Video Wallpaper (12) plays the resolution-specific `image/screensaver.mp4`. RG40XX H played the Dark reel and kept the setting across a reboot into Light. Leave the firmware preference under manual control.

`tools/build-release.py` builds shared Dark and Light themes and two Companion archives. On muOS 2612 use `NeoRetro-Companion-Supernova.muxzip` with `hook/startup/` and persistent backups under `hook/`. Versions 2601 and 2606 use `NeoRetro-Companion.muxzip` and keep backups in `init/neoretro-companion-backup/`. Supernova hardware acceptance on RG 40XX H passed in `v1.4.0` ([#12](https://github.com/websanya/muos-neoretro/issues/12)).

On RG 40XX H, 2612 loads both themes from SD2 and runs the startup hooks after reboot. Task Toolkit refreshes the theme on exit. When importing from `init/`, preserve the profile, Explore mode and artwork. Keep old firmware snapshots in `.legacy-settings/` so Uninstall restores the new system's original values. Both `state.json` and the fallback `.orig` files must agree.

On 2612, the startup hook and frontend can run concurrently. A cold boot showed Light on Home with Dark already saved. For an imported profile, Day/Night now selects the palette before preparing backups. With Light saved and Dark scheduled, Home showed Dark after a normal reboot and dismissal of the screensaver. On RG40XX H build `d6fe7afd8`, the first visible Home screen after a full shutdown was Light on schedule with Dark saved. Automatic suspend and wake returned to Light without a reboot, and the original disabled sleep timer was restored. Avoid forcing an asynchronous screen reload after input starts.

In 1.4.0-rc.5, generate Home and volume bar previews from the current assets. On a spare RG40XX H card, importing a 2606 profile preserved the original files. After removing Companion, Observer sent fresh data on the next boot. Keep the shared startup switch enabled if the Observer script is present. The 2601 and 2606 archive scripts ran in isolation. Their on-device menus still need verification.

In 1.4.0-rc.6, `device_personalizer.py` recognizes 32 upstream Supernova board IDs (`MustardOS/internal/device/`, excluding `qemu-x86_64`). Live hardware acceptance for `v1.4.0` passed on RG40XX H with `2612_SUPERNOVA` build `d6fe7afd8`: the `NeoRetro-Companion-Supernova.muxzip` upgrade, Theme Picker 640×480 live previews, Hybrid carousel/list E2E, and `muos-observer v1.5.1` startup hook coexistence all checked out. On-device menu checks on 2601 and 2606 hardware remain isolated-script verified.

The theme marker records separate stock hashes for the Content card and grid tile at each resolution. On upgrade Setup restores a personalized image only if the archive replaced it with a known stock image. An original digest used to protect a manual edit does not establish a previous render. Keep the last render digest next to each original in `static_muxlaunch` and `grid_muxlaunch`. Uninstall skips both images when that digest is missing or differs. The archive of previous banner originals belongs outside the theme restore tree.

Keep the original display, sleep and shutdown values across renders. A zero sleep timer can be intentional. In Explore, respect per-folder layouts and user-edited tiles. Treat a legacy manifest as a hint only. Compare older tiles with a fresh render and ignore only the ImageMagick timestamps.

On RG 40XX H, some older system tiles still showed Dark in Light mode. When a render differs, only a marked, unambiguous `Folder/grid` duplicate with both palette sources can follow the palette as a copy. Preserve the active PNG, both variants and any previous ownership record in `legacy-grid-copies/` before replacement. Uninstall retains these files under `data/` in the retired backup. Never extend this fallback to game artwork.

Set `[glyph] GRID = -1` in each resolution's `muxlaunch.ini` and `muxplore_carousel.ini`. Home uses PNGs sized by `grid_icon_px`. Companion renders the side tiles and focused tile at the carousel cell size. Supernova's automatic scaling shrinks the focused frame on a 640×480 display from 196×274 to 150×208. Leave the global grid size and the List scheme alone. Keep the existing PNG fallbacks for Jacaranda.

On 2612, the first explicit As in Screenshots setup hides empty folders and enables folder item counts in Explore. Keep subsequent manual changes across setup and uninstall. The count includes visible subfolders. Leave these preferences alone on older firmware.

The Archive Manager extracts files over existing tasks. On upgrade, launch `1. NeoRetro - Setup & Menu` and reopen Task Toolkit. Both archives should retire the previous numbered Setup only when its replacement is available. The archive check mark on 2612 survives Uninstall. Inspect Task Toolkit and the startup folder to see what is installed.

Keep the full-screen launcher artwork behind the localized title with `STATIC_ALIGNMENT = 3` in Weblate mode. On 2606, foreground art hides the title. When the saved Explore mode is missing, read `EXPLORE_MODE` from the installed profile before caching a scan. Preserve unsigned `.nogrid` files on mode changes.

## Core Testing Rule (No Test, No Merge)

1. **Bug fixes:** Every bug fix must ship with a regression test that fails before the fix and passes after.
2. **New features:** Every feature must ship with a contract test at the cheapest deterministic layer:
   `unit -> release artifact (.muxthm/.muxzip) -> pixel geometry -> fake-rootfs profile simulation -> muos-device-lab E2E`.
3. **Hardware-only checks:** When a behavior can only be verified on real hardware (for example idle sleep timers or real LVGL/PlutoSVG rendering), add a scenario step in `tests/e2e/` (`muos-device-lab`) and an entry in `docs/RELEASE_CHECKLIST.md` referencing the issue number.
4. **Systemic theme bugs:** If a bug represents a general muOS theme failure class (INI spelling, contrast, PlutoSVG compatibility, blank grids), add a rule with paired `good` and `bad` fixtures to `websanya/muos-theme-lint`.

## Release & Regression Cadence

- **Every PR:** All CI gates (`pyright`, `ruff`, `tests/`, `muos-theme-lint` pinned by commit SHA, real `dist/*.muxthm`/`dist/*.muxzip` artifact contract checks, real ImageMagick pixel-centering + run-twice/missing-backup checks, fake-rootfs profile simulation, `vnu`, `actionlint`, `shellcheck`). PRs labeled `fix` also run `tools/prove-red.sh` to verify regression tests fail before the fix.
- **AI Review Gate (`opus-5.5`):** Every bug fix review must explicitly answer: *"What is mocked or hand-crafted at the exact boundary where this bug lives?"* Any answer other than *"nothing"* blocks merge.
- **Every `rc` tag:** `make release-gate` must pass locally/CI AND `tests/e2e/rc_regression.sh` + full hardware regression on RG 40XX H using real `dist/` `.muxthm` and `.muxzip` archives (`docs/RELEASE_CHECKLIST.md` + `muos-device-lab`) must exit 0. Batch fixes before cutting a new `rc`.
- **Final `vX.Y.Z` tag:** Diff from the last verified `rc` is documentation/metadata only. Any code change requires a new `rc`.
- **New muOS upstream release:** Run a full hardware regression out-of-band before declaring compatibility.

## Companion Architecture Boundary

- Companion must fail closed (safe no-op, zero modified files) when a foreign theme is active.
- Keep theme-agnostic helpers modular so they do not hardcode NeoRetro paths unless required by NeoRetro card geometry.
