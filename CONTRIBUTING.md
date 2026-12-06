# Contributing to NeoRetro

Contributions to **NeoRetro** are welcome. Keep PRs focused and validate themes before opening one.

## Repository Layout

```text
muos-neoretro/
├── assets/
│   ├── consoles/       # 33 console illustrations (transparent RGBA PNG)
│   ├── devices/        # Universal NeoRetro/PortMaster emblems + 12 handheld renders
│   ├── icons/          # 8 main-menu icons
│   └── previews/       # README & Social Preview renders
├── companion/          # On-device Python modules (stdlib only, run on the console's built-in Python)
├── fonts/              # IBM Plex Sans + JetBrains Mono + SIL OFL 1.1 (OFL.txt)
├── tools/
│   ├── layout_spec.py  # Single source of truth for all 5 resolution geometries
│   ├── theme_glyphs.py # PlutoSVG-safe monochrome vector glyphs
│   ├── build-theme.py  # Multi-resolution NeoRetro Dark & Light generator
│   ├── compose-catalogue.py
│   ├── build-collection-templates.py
│   ├── neoretro_coll_daemon.py
│   ├── build-companion.py
│   ├── build-release.py
│   ├── render-social-preview.py
│   └── control-muos-theme
├── CHANGELOG.md
├── LICENSE
└── README.md
```

## Local Build & Validation

Requirements: **Python 3.10+**, **Pillow (`pip install pillow`)**, **`rsvg-convert` (`librsvg2-bin` / `librsvg`)**, and **`ffmpeg`** (optional, for `.mp4` loops and `.ogg` BGM).

```bash
# Fast no-MP4 iteration build
python3 tools/build-release.py --no-mp4

# Full release build (all 5 resolutions + MP4s + validation + Companion)
python3 tools/build-release.py
```

Before opening a pull request:
1. Run `./tools/control-muos-theme validate --theme "build/themes/NeoRetro Dark" --strict-rgb` and the same for `NeoRetro Light` (checks INI files, SVGs, fonts, RGB configs, and complete `0..9` overlay indicator sets).
2. Verify all shell scripts in Companion pass `sh -n` syntax checks (`#!/bin/sh`, BusyBox-compatible).
3. On-device code in `companion/` and `tools/neoretro_coll_daemon.py` runs on the Python that ships with muOS (3.11.8 on Andromeda 2606.0), so use only the standard library and nothing newer than Python 3.11 (plus `/usr/bin/magick` for image compositing). Target `/run/muos/storage/...` rather than hardcoded `/mnt/mmc` or `/mnt/sdcard`. Build tools in `tools/` run on your computer and only need Python 3.10+.
4. Never commit copyrighted scraped game box art or personal RetroArch/device configs.

## Adding a New Handheld to Device Personalizer

1. Add the device's `/opt/muos/device/config/board/name` entry to `DEVICE_DB` in `companion/device_personalizer.py`.
2. Add a transparent RGBA render (`<= 512×512`) as `assets/devices/<board-id>.png`.
3. If the handheld introduces a new muOS screen resolution, add a `ResolutionSpec` entry to `tools/layout_spec.py` and run `python3 tools/layout_spec.py` so all grid and dual-column assertions in `verify_all_specs()` pass.
