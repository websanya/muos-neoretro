# Engineering & QA Rules (`muos-neoretro`)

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
