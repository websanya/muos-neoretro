# Contributing to NeoRetro

Thanks for helping improve **NeoRetro** for the muOS community!

## Repository Layout

```text
muos-neoretro/
├── assets/
│   ├── consoles/       # 33 timeless console illustrations (transparent RGBA PNG)
│   ├── devices/        # Universal NeoRetro/PortMaster emblems + 12 handheld studio renders
│   ├── icons/          # 8 main-menu showcase icons
│   └── previews/       # README & Social Preview renders
├── companion/          # On-device Python stdlib modules (zero pip dependencies!)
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
│   └── control-muos-theme
├── CHANGELOG.md
├── LICENSE
└── README.md
```

## Local Build & Validation

Requirements: **Python 3.10+**, **Pillow (`pip install pillow`)**, and **`ffmpeg`** (optional for `.mp4` loops).

```bash
# Fast no-MP4 iteration build
python3 tools/build-release.py --no-mp4

# Full v1.0 release build (all 5 resolutions + MP4s + validation + Companion)
python3 tools/build-release.py
```

Before opening a pull request:
1. Run `./tools/control-muos-theme validate --theme "build/themes/NeoRetro Dark" --strict-rgb` and the same for `NeoRetro Light`.
2. Ensure all on-device scripts in `companion/` and `tools/neoretro_coll_daemon.py` use **Python 3.11 standard library only** and target `/run/muos/storage/...` (never hardcode `/mnt/mmc` or `/mnt/sdcard`).
3. Never commit copyrighted scraped game box art or personal RetroArch/device configs.

## Adding a New Handheld to Device Personalizer

1. Add the device's `/opt/muos/device/config/board/name` entry to `DEVICE_DB` in `companion/device_personalizer.py`.
2. Drop a clean transparent RGBA studio illustration (<= 512×512) into `assets/devices/<board-id>.png`.
3. If the handheld introduces a new muOS screen resolution, add a verified `ResolutionSpec` entry to `tools/layout_spec.py` (all grid & dual-column assertions in `verify_all_specs()` must pass).
