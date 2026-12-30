#!/usr/bin/env python3
"""One-command full release builder for NeoRetro (`github.com/websanya/muos-neoretro`).

Builds, validates, and packages:
  1. dist/NeoRetro-Dark.muxthm       (5 resolutions, full MP4s + BGM + 3 accents)
  2. dist/NeoRetro-Light.muxthm      (5 resolutions, full MP4s + BGM + 3 accents)
  3. dist/NeoRetro-Companion.muxzip  (Archive Manager pack: Device Personalizer,
                                      Live Collection Daemon, Smart Folder Matcher,
                                      Circadian Day/Night + Stealth RGB, Collection
                                      Customizer Task, Scrappy XML & Artie Masks)
"""

from __future__ import annotations

import argparse
import shutil
import stat
import subprocess
import sys
import zipfile
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def pack_muxthm(theme_dir: Path, out_muxthm: Path) -> None:
    out_muxthm.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_muxthm, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for p in sorted(theme_dir.rglob("*")):
            if p.is_file() and not p.is_symlink():
                rel = p.relative_to(theme_dir).as_posix()
                zi = zipfile.ZipInfo(rel)
                zi.compress_type = zipfile.ZIP_DEFLATED
                mode = 0o755 if p.suffix == ".sh" else 0o644
                zi.external_attr = (stat.S_IFREG | mode) << 16
                zf.writestr(zi, p.read_bytes())
    sz = out_muxthm.stat().st_size / (1024 * 1024)
    print(f"Packaged {out_muxthm.name}: {sz:.2f} MB", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Build complete NeoRetro public release.")
    ap.add_argument("--no-mp4", action="store_true", help="Skip MP4 loops for fast local checks")
    ap.add_argument("--dump-previews", type=Path, default=None, help="Optional dir for full-res preview PNGs")
    args = ap.parse_args()

    py = sys.executable
    dist_dir = REPO_ROOT / "dist"
    themes_dir = REPO_ROOT / "build/themes"
    tpl_dir = REPO_ROOT / "build/collection-templates"
    fc_dir = REPO_ROOT / "build/folder-cards"
    standalone_fc_dir = REPO_ROOT / "build/standalone-folder-cards"

    # Always regenerate standalone folder cards so geometry/alias/palette edits cannot ship stale
    if standalone_fc_dir.exists():
        shutil.rmtree(standalone_fc_dir)

    # 1. Build NeoRetro Dark & Light across all 5 resolutions
    cmd = [py, str(TOOLS_DIR / "build-theme.py"), "--out-dir", str(themes_dir), "--res", "all"]
    if args.no_mp4:
        cmd.append("--no-mp4")
    if args.dump_previews:
        cmd += ["--dump-previews", str(args.dump_previews)]
    run(cmd)

    # 2. Validate both themes with control-muos-theme (--strict-rgb)
    for tname in ("NeoRetro Dark", "NeoRetro Light"):
        run([str(TOOLS_DIR / "control-muos-theme"), "validate", "--theme", str(themes_dir / tname), "--strict-rgb"])

    # 3. Package .muxthm files (no outer wrapper folder!)
    pack_muxthm(themes_dir / "NeoRetro Dark", dist_dir / "NeoRetro-Dark.muxthm")
    pack_muxthm(themes_dir / "NeoRetro Light", dist_dir / "NeoRetro-Light.muxthm")

    # 4. Build 5-res Variant B collection templates & 5-res timeless Folder cards
    run([py, str(TOOLS_DIR / "build-collection-templates.py"), "--out-dir", str(tpl_dir), "--res", "all"])
    run([py, str(TOOLS_DIR / "compose-catalogue.py"), "--out-dir", str(fc_dir), "--res", "all"])

    # 5. Package both startup layouts from the same assets.
    run([
        py, str(TOOLS_DIR / "build-companion.py"),
        "--out", str(dist_dir / "NeoRetro-Companion.muxzip"),
        "--supernova-out", str(dist_dir / "NeoRetro-Companion-Supernova.muxzip"),
        "--templates", str(tpl_dir),
        "--folder-cards", str(fc_dir),
    ])

    print("\n=== NeoRetro Release Dist ===", flush=True)
    for f in sorted(dist_dir.iterdir()):
        if f.is_file():
            print(f"  {f.name:32} {f.stat().st_size / (1024*1024):6.2f} MB", flush=True)


if __name__ == "__main__":
    main()
