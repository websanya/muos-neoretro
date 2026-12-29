# Pre-Release Hardware QA Checklist (`muos-neoretro`)

Run this checklist on a real muOS handheld (RG 40XX H or RG 40XX V) before cutting any `vX.Y.Z` final release, using the **exact release archives** from `dist/` for both themes and the Companion archive for that firmware.

## 1. Automated CI Gates (Must Be Green First)

- `Validate` workflow: `actionlint`, `vnu`, `build-site.py --check`, all `tests/` unit tests, real `dist/*.muxthm` & `dist/*.muxzip` artifact contract tests (`test_release_artifacts.py`), ImageMagick 3-aspect-ratio pixel centering tests (`test_pixel_geometry.py`), fake-rootfs 3-profile + foreign-theme no-op simulation (`test_profile_simulation.py`), `websanya/muos-theme-lint` (`strict: true`) on both Dark and Light builds, and `sh -n` + `shellcheck -S warning` on every embedded script.
- `Security` workflow: `CodeQL` + `Trivy`.

Run `bash tests/e2e/rc_regression.sh --archive FILE` for each locally built Companion archive. The script runs code from the archive, so use trusted builds only. On the handheld use `DEVICE_HOST=your-ssh-alias bash tests/e2e/rc_regression.sh` after installing Companion. It exercises the renderer on a temporary image and leaves the game library alone. Use the actual Uninstall task below to verify recovery.

## 2. Hardware regression with muos-device-lab

For [Supernova #12](https://github.com/websanya/muos-neoretro/issues/12), follow the [installation and upgrade procedure](../tests/e2e/supernova-install.md) on independent test profiles. Prepare the upgrade data before the first extraction. Use the same archives you plan to distribute. Open Explore manually before either JSON scenario. Check that the selected system changes in the screenshots. On RG40XX H use the Supernova profile below for 2612. For 2601 and 2606 set `LAB_PROFILE=rg40xx-h`.

```bash
export MUOS_LAB_HOST=<handheld-lan-ip>
LAB_PROFILE=rg40xx-h-supernova-2612
muos-device-lab doctor --profile "$LAB_PROFILE"
```

1. **Standalone Dark & Light (`.muxthm` only, before Companion):**
   - Install `NeoRetro-Dark.muxthm` and `NeoRetro-Light.muxthm` through Archive Manager, then activate each in Theme Picker. Start in list mode without Companion.
   - On 2601, 2606 and 2612 (#12), use the theme default grid icon size. Move the highlight across both rows on Home. All icons should stay centered inside the cards, clear of the top border and text.
   - Run `muos-device-lab run tests/e2e/neoretro-standalone-smoke.json --profile "$LAB_PROFILE" --json`.
   - Confirm Explore Content defaults to readable List mode (never blank, #4) and Applications icons are crisp.
2. **Companion Full Matrix (`.muxzip` on top of `.muxthm`):**
   - Install only the matching archive via Archive Manager. Use `NeoRetro-Companion.muxzip` on 2601 and 2606, or `NeoRetro-Companion-Supernova.muxzip` on 2612.
   - On [2612 Supernova (#12)](https://github.com/websanya/muos-neoretro/issues/12), check the 4×2 main menu with Animated, Static and Disabled video wallpapers. Check glyphs in Details and the screen resolution menu.
   - On the prepared upgrade profile, open Setup, change the hours, reinstall and reboot. Check that the new hours and a backed-up cover survive. Run the Companion scenario below on the same card.
   - On a disposable profile, start with `gridmodecontent=0` on 2612 and an old backup with `gridmodecontent.orig=1`. Apply Hybrid, reinstall, then uninstall. Expect `0` on 2612 and the old `1` in `.legacy-settings/`. The original artwork and the legacy `init/` folder must stay intact. Look for the retired backup next to the active backup path.
   - Select a custom Explore style. Confirm Companion leaves it alone, then switch to Theme Default. Check a folder with a separate layout. Switch to a different theme and confirm Toggle leaves it active.
   - On 2612 (#12), start a cold boot with the opposite palette saved. Compare the first visible Home screen with the schedule and `theme/active`.
   - Record the display, sleep and shutdown timers. After a long render, expect the original values, including any disabled timers. With USB disconnected and sleep enabled, let the device suspend. Wake it with Power and check that the boot ID and profile are unchanged.
   - Replace a generated PNG in each of `grid`, `grid_dark` and `grid_light`. Switch palettes, rebuild and uninstall. Compare the replacement files with the copies saved before the switch.
   - Run **Explore View Mode**: switch `List -> Hybrid -> Carousel -> List` under both `NeoRetro-Dark` and `NeoRetro-Light` (#3, #8).
   - On 2612, apply As in Screenshots with one empty folder and one containing five games. Expect only the latter with `(5)`. The focused frame on 640×480 should measure 196×274 in both palettes.
   - Run **Frame System Boxart** on a system with 300x300 mix-images: confirm covers are horizontally & vertically centered in both Collections and Content Explorer (#10).
   - Select Hybrid and open the top level of Explore. Run `muos-device-lab run tests/e2e/neoretro-companion-regression.json --profile "$LAB_PROFILE" --json`.
   - Run [the support QR scenario](../tests/e2e/support-qr-manual.md) on muOS 2601, 2606 and 2612 in English and Russian. Record the scan result for [PR #20](https://github.com/websanya/muos-neoretro/pull/20).
3. **Uninstall & Restore:**
   - Run **NeoRetro - Uninstall & Restore** and verify visual settings, boxart backups, and RetroArch config return to pre-install state.
