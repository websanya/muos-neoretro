# Contributing to NeoRetro

Pull requests and bug reports are welcome. Keep PRs focused on one change and validate the themes before opening a PR.

## Repository layout

```text
muos-neoretro/
├── .github/
│   ├── PULL_REQUEST_TEMPLATE.md
│   ├── dependabot.yml              # Weekly grouped pip + GitHub Actions updates
│   └── workflows/
│       ├── validate.yml            # actionlint, JS/Python lint, 5-res build, strict RGB, ShellCheck & tag releases
│       ├── security.yml            # BetterLeaks, Bandit, CodeQL (Python/JS/Actions), OSV-Scanner
│       └── pages.yml               # GitHub Pages deployment for site/
├── assets/
│   ├── consoles/                   # 33 console illustrations (transparent RGBA PNG)
│   ├── devices/                    # Universal NeoRetro/PortMaster emblems + 12 handheld renders
│   ├── icons/                      # 8 main-menu icons
│   └── previews/                   # README & Social Preview renders
├── companion/                      # On-device Python 3.11 stdlib modules (no pip deps)
│   ├── bulk_game_framer.py         # Per-system box-art framing task
│   ├── carousel_grid_builder.py    # 3-mode Explore view switcher & carousel tile builder
│   ├── device_personalizer.py      # 12-handheld bootlogo/splash/Explore personalizer
│   └── smart_folder_matcher.py     # core.cfg ROM folder to 33-console card matcher
├── fonts/                          # IBM Plex Sans + JetBrains Mono + SIL OFL 1.1 (OFL.txt)
├── site/                           # Bilingual (EN/RU) GitHub Pages landing & preview site
│   ├── index.html
│   ├── theme-init.js
│   ├── styles.css
│   ├── app.js
│   ├── og-image.png
│   └── assets/                     # Console sprites, live captures, 0..9 HUD PNGs, web H.264 clips
├── tools/
│   ├── layout_spec.py              # Single source of truth for all 5 resolution geometries
│   ├── theme_glyphs.py             # PlutoSVG-safe monochrome vector glyphs
│   ├── build-theme.py              # Multi-resolution NeoRetro Dark & Light generator
│   ├── compose-catalogue.py
│   ├── build-collection-templates.py
│   ├── neoretro_coll_daemon.py
│   ├── build-companion.py
│   ├── build-release.py
│   ├── render-social-preview.py
│   └── control-muos-theme
├── requirements-build.txt          # Pinned desktop Pillow build dependency
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── README.md
├── README.ru.md
├── SECURITY.md
└── SECURITY.ru.md
```

## Local build & validation

Requires Python 3.11+, Pillow (`pip install -r requirements-build.txt`), `rsvg-convert` (`librsvg2-bin` / `librsvg`), and `ffmpeg` (optional, for `.mp4` loops and `.ogg` BGM).

```bash
# Fast no-MP4 iteration build
python3 tools/build-release.py --no-mp4

# Full release build (all 5 resolutions + MP4s + validation + Companion)
python3 tools/build-release.py
```

Before opening a pull request:
1. Run `./tools/control-muos-theme validate --theme "build/themes/NeoRetro Dark" --strict-rgb` and the same for `NeoRetro Light` to check INI files, SVGs, fonts, RGB configs, and complete `0..9` overlay indicator sets. Without `--theme`, every `control-muos-theme` command uses `build/themes/NeoRetro Dark`.
2. Check that every Companion shell script and `rgbconf.sh` passes `sh -n` and `shellcheck -S warning` (`#!/bin/sh`, BusyBox-compatible).
3. Keep on-device code in `companion/` and `tools/neoretro_coll_daemon.py` restricted to the Python 3.11.8 standard library shipped with muOS Andromeda 2606.0 (plus `/usr/bin/magick` for image compositing), and pass `bandit -r companion tools tools/control-muos-theme -ll`. Target `/run/muos/storage/...` instead of hardcoding `/mnt/mmc` or `/mnt/sdcard`.
4. Do not commit copyrighted scraped game box art or personal RetroArch/device configs.
5. If you edit `site/` or theme palettes, run `node --check site/app.js && node --check site/theme-init.js`, keep `site/` free of `innerHTML`, verify `EN` / `RU` and `Light` / `Dark` in a browser with zero CSP/console errors, and keep shared visual design tokens aligned with [`muos-observer`](https://github.com/websanya/muos-observer).

## Adding a new handheld to Device Personalizer

1. Add the device's `/opt/muos/device/config/board/name` entry to `DEVICE_DB` in `companion/device_personalizer.py`.
2. Add a transparent RGBA render (`<= 512×512`) as `assets/devices/<board-id>.png`.
3. If the handheld introduces a new muOS screen resolution, add a `ResolutionSpec` entry to `tools/layout_spec.py` and run `python3 tools/layout_spec.py` so every assertion in `verify_all_specs()` passes.
