"""Contract checks for the isolated renderer hardware script."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).parent / "e2e/rc_regression.sh"

FAKE_RENDERER = '''
import os
import sys
from pathlib import Path
from types import SimpleNamespace
CAT_ROOT = Path("/never-used")
BACKUP_ROOT = Path("/never-used")
SCREEN_W = SCREEN_H = None
MAGICK = None
_FRAMED_CACHE = {}
state = SimpleNamespace(BK_DIR=None, POWER_SETTINGS_DIR=None, SLEEP_KEYS=("idle_display", "idle_sleep", "shutdown"),
                        active_is_light=lambda path: False, cleanup_legacy_tasks=lambda: 0)
nrv_state = state
def cleanup_generated_art(root, backup):
    if os.environ.get("FAKE_FAILURE") != "stale_variant":
        for variant in ("box_dark", "box_light"):
            (root / "Fixture" / variant / "cover.png").unlink()
state.cleanup_generated_art = cleanup_generated_art
def has_nrv_tag(path):
    return path.read_bytes().startswith(b"framed:")
def main():
    if _FRAMED_CACHE:
        raise RuntimeError("cache persisted across invocations")
    _FRAMED_CACHE["seen"] = True
    cover = CAT_ROOT / "Fixture/box/cover.png"
    backup = BACKUP_ROOT / "Fixture/cover.png"
    if "--list" in sys.argv:
        if not has_nrv_tag(cover):
            print("Fixture|1")
        return
    if os.environ.get("FAKE_FAILURE") == "unchanged":
        return
    if has_nrv_tag(cover):
        if os.environ.get("FAKE_FAILURE") == "bad_backup" and not backup.exists():
            backup.parent.mkdir(parents=True, exist_ok=True)
            backup.write_bytes(cover.read_bytes())
        return
    backup.parent.mkdir(parents=True, exist_ok=True)
    backup.write_bytes(cover.read_bytes())
    cover.write_bytes(b"framed:" + cover.read_bytes())
    for variant in ("box_dark", "box_light"):
        dest = CAT_ROOT / "Fixture" / variant / "cover.png"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(cover.read_bytes())
'''


class RendererScriptTest(unittest.TestCase):
    def run_fixture(self, failure: str = "") -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "fixture.muxzip"
            with zipfile.ZipFile(archive, "w") as zf:
                zf.writestr("hook/startup/neoretro-companion/bulk_game_framer.py", FAKE_RENDERER)
            magick = root / "magick"
            magick.write_text('#!/bin/sh\nfor last do :; done\nprintf synthetic > "$last"\n')
            magick.chmod(0o755)
            env = dict(os.environ, PATH=str(root) + os.pathsep + os.environ.get("PATH", ""),
                       FAKE_FAILURE=failure)
            return subprocess.run(["bash", str(SCRIPT), "--archive", str(archive)], env=env,
                                  text=True, capture_output=True, timeout=30)

    def test_isolated_flow_detects_first_run_that_did_nothing(self) -> None:
        result = self.run_fixture("unchanged")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("First run did not frame fixture", result.stderr)

    def test_isolated_flow_detects_framed_backup(self) -> None:
        result = self.run_fixture("bad_backup")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Framed fixture was saved as an original", result.stderr)

    def test_isolated_flow_completes(self) -> None:
        result = self.run_fixture()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_isolated_flow_detects_leftover_images(self) -> None:
        result = self.run_fixture("stale_variant")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Generated cover variant remained", result.stderr)


if __name__ == "__main__":
    unittest.main()
