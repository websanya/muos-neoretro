#!/usr/bin/env bash
# Isolated renderer regression. This does not test the Companion UI or Uninstall.
# DEVICE_HOST=<handheld-host> bash tests/e2e/rc_regression.sh
# bash tests/e2e/rc_regression.sh --archive dist/NeoRetro-Companion-Supernova.muxzip
set -euo pipefail

if [[ "${1:-}" == "--archive" && "$#" == 2 ]]; then
    runner=(python3 -IB - "$2")
elif [[ "$#" == 0 ]]; then
    DEVICE_HOST="${DEVICE_HOST:?Set DEVICE_HOST (handheld SSH IP/host)}"
    DEVICE_USER="${DEVICE_USER:-root}"
    runner=(ssh -o BatchMode=yes -o ConnectTimeout=8 "${DEVICE_USER}@${DEVICE_HOST}" 'python3 -IB -')
else
    echo "Usage: $0 [--archive companion.muxzip]" >&2
    exit 2
fi

"${runner[@]}" <<'PY'
import contextlib
import hashlib
import importlib
import io
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def extract_companion(archive, target):
    prefixes = ("hook/startup/neoretro-companion/", "init/neoretro-companion/")
    with zipfile.ZipFile(archive) as zf:
        names = zf.namelist()
        found = [prefix for prefix in prefixes if prefix + "bulk_game_framer.py" in names]
        require(len(found) == 1, "Archive must contain exactly one Companion installation")
        prefix = found[0]
        seen = set()
        for entry in zf.infolist():
            if not entry.filename.startswith(prefix) or entry.is_dir():
                continue
            relative = PurePosixPath(entry.filename[len(prefix):])
            require(not relative.is_absolute() and "\\" not in str(relative) and relative.parts
                    and all(part not in ("", ".", "..") for part in relative.parts),
                    "Unsafe archive path")
            require(not stat.S_ISLNK(entry.external_attr >> 16), "Archive contains a link")
            require(str(relative).casefold() not in seen, "Duplicate archive path")
            seen.add(str(relative).casefold())
            dest = target.joinpath(*relative.parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(entry) as src, dest.open("xb") as out:
                shutil.copyfileobj(src, out)
    return target


def run():
    magick = shutil.which("magick") or shutil.which("convert")
    require(magick is not None, "ImageMagick is required")
    with tempfile.TemporaryDirectory(prefix="nrv-renderer-test-") as temp:
        root = Path(temp)
        if len(sys.argv) == 2:
            comp = extract_companion(sys.argv[1], root / "companion")
        else:
            version = Path("/opt/muos/config/system/version").read_text().strip()
            if version.startswith("2612"):
                location = "hook/startup"
            elif version.startswith(("2601", "2606")):
                location = "init"
            else:
                raise RuntimeError("Unsupported firmware")
            comp = Path("/run/muos/storage") / location / "neoretro-companion"
        require((comp / "bulk_game_framer.py").is_file(), "Companion renderer is missing")
        sys.path.insert(0, str(comp))
        framer = importlib.import_module("bulk_game_framer")
        state = framer.nrv_state
        framer.CAT_ROOT = root / "catalogue"
        state.BK_DIR = root / "backup"
        framer.BACKUP_ROOT = state.BK_DIR / "game-box"
        framer.SCREEN_W, framer.SCREEN_H = root / "width", root / "height"
        framer.SCREEN_W.write_text("640")
        framer.SCREEN_H.write_text("480")
        framer.MAGICK = magick
        state.POWER_SETTINGS_DIR = root / "power"
        state.POWER_SETTINGS_DIR.mkdir()
        for key, value in zip(state.SLEEP_KEYS, ("120", "300", "600")):
            (state.POWER_SETTINGS_DIR / key).write_text(value)
        theme = root / "active-theme"
        theme.write_text("NeoRetro Dark")
        active_is_light = state.active_is_light
        state.active_is_light = lambda: active_is_light(theme)
        state.cleanup_legacy_tasks = lambda: 0

        cover = framer.CAT_ROOT / "Fixture/box/cover.png"
        cover.parent.mkdir(parents=True)
        subprocess.run([magick, "-size", "300x300", "xc:#4387c9", "-fill", "#e8c542",
                        "-draw", "rectangle 20,20 279,279", str(cover)], check=True)
        backup = framer.BACKUP_ROOT / "Fixture/cover.png"
        original = cover.read_bytes()
        original_hash = hashlib.sha256(original).digest()
        require(not framer.has_nrv_tag(cover), "Fixture is already framed")

        def cli(*args):
            # Each real CLI invocation starts with a fresh process cache.
            framer._FRAMED_CACHE.clear()
            stdout = io.StringIO()
            old_argv = sys.argv
            try:
                sys.argv = [str(comp / "bulk_game_framer.py"), *args]
                with contextlib.redirect_stdout(stdout):
                    try:
                        framer.main()
                    except SystemExit as exc:
                        require(exc.code in (None, 0), "Renderer exited with an error")
            finally:
                sys.argv = old_argv
            return stdout.getvalue()

        require("Fixture|1" in cli("--list").splitlines(), "Raw fixture missing from list")
        cli("--system=Fixture")
        framed = cover.read_bytes()
        require(hashlib.sha256(framed).digest() != original_hash, "First run did not frame fixture")
        require(framer.has_nrv_tag(cover), "Framed fixture has no NRV_Card marker")
        require(backup.is_file() and backup.read_bytes() == original, "Original backup is missing or changed")
        require(not any(line.startswith("Fixture|") for line in cli("--list").splitlines()),
                "Framed fixture remains in list")
        cli("--system=Fixture")
        require(cover.read_bytes() == framed, "Second run changed the framed fixture")
        backup.unlink()
        cli("--system=Fixture")
        require(cover.read_bytes() == framed, "Missing backup caused double framing")
        require(not backup.exists(), "Framed fixture was saved as an original")
        backup.write_bytes(original)
        variants = [cover.parent.parent / variant / cover.name for variant in ("box_dark", "box_light")]
        require(all(p.is_file() for p in variants), "Missing rendered cover variant")
        state.cleanup_generated_art(framer.CAT_ROOT, state.BK_DIR)
        require(not any(p.exists() for p in variants), "Generated cover variant remained after cleanup")
        require(backup.read_bytes() == original, "Cleanup damaged the original backup")
        for key, value in zip(state.SLEEP_KEYS, ("120", "300", "600")):
            require((state.POWER_SETTINGS_DIR / key).read_text().strip() == value, "Fixture timers changed")
    print("PASS: isolated renderer regression")


try:
    run()
except (OSError, RuntimeError, ValueError, zipfile.BadZipFile, subprocess.SubprocessError) as exc:
    print(f"FAIL: {exc}", file=sys.stderr)
    sys.exit(1)
PY
