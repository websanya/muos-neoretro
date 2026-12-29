# Pre-Release Hardware QA Checklist (`muos-neoretro`)

Run this checklist on a real muOS handheld (RG 40XX H or RG 40XX V) before cutting any `vX.Y.Z` final release, using the **exact release archives** from `dist/` (`NeoRetro-Dark.muxthm`, `NeoRetro-Light.muxthm`, `NeoRetro-Companion.muxzip`).

## 1. Automated CI Gates (Must Be Green First)

- `Validate` workflow: `actionlint`, `vnu`, `build-site.py --check`, all `tests/` unit tests, real `dist/*.muxthm` & `dist/*.muxzip` artifact contract tests (`test_release_artifacts.py`), ImageMagick 3-aspect-ratio pixel centering tests (`test_pixel_geometry.py`), fake-rootfs 3-profile + foreign-theme no-op simulation (`test_profile_simulation.py`), `websanya/muos-theme-lint` (`strict: true`) on both Dark and Light builds, and `sh -n` + `shellcheck -S warning` on every embedded script.
- `Security` workflow: `CodeQL` + `Trivy`.

## 2. Clean-Room Hardware Regression (`muos-device-lab`)

```bash
export MUOS_LAB_HOST=<handheld-lan-ip>
muos-device-lab doctor --profile rg40xx-h
```

1. **Standalone Dark & Light (`.muxthm` only, before Companion):**
   - Install `NeoRetro-Dark.muxthm` and `NeoRetro-Light.muxthm` via muOS Theme Picker / Archive Manager (verify active theme name is `NeoRetro-Dark` / `NeoRetro-Light`).
   - Run `muos-device-lab run tests/e2e/neoretro-standalone-smoke.json --profile rg40xx-h --json`.
   - Confirm Explore Content defaults to readable List mode (never blank, #4) and Applications icons are crisp.
2. **Companion Full Matrix (`.muxzip` on top of `.muxthm`):**
   - Install `NeoRetro-Companion.muxzip` via Archive Manager.
   - Verify stock power timers (`120 / 300 / 600`) stay active and idle-sleep inhibitor pauses/restores cleanly during long renders.
   - Run **Explore View Mode**: switch `List -> Hybrid -> Carousel -> List` under both `NeoRetro-Dark` and `NeoRetro-Light` (#3, #8).
   - Run **Frame System Boxart** on a system with 300x300 mix-images: confirm covers are horizontally & vertically centered in both Collections and Content Explorer (#10).
   - Run `muos-device-lab run tests/e2e/neoretro-companion-regression.json --profile rg40xx-h --json`.
   - Run [the support QR scenario](../tests/e2e/support-qr-manual.md) on muOS 2601 and 2606 in English and Russian. Record the scan result for [PR #20](https://github.com/websanya/muos-neoretro/pull/20).
3. **Uninstall & Restore:**
   - Run **NeoRetro - Uninstall & Restore** and verify visual settings, boxart backups, and RetroArch config return to pre-install state.
