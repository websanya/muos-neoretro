#!/usr/bin/env python3
"""Release artifact contract tests for dist/NeoRetro-{Dark,Light}.muxthm and NeoRetro-Companion.muxzip.

Skips cleanly during unit-only runs when dist/ has not been built yet, unless
REQUIRE_RELEASE_ARTIFACTS=1 is set (enforced in CI after build-release.py).
"""

from __future__ import annotations

import os
import sys
import unittest
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DIST_DIR = REPO_ROOT / "dist"
sys.path.insert(0, str(REPO_ROOT / "companion"))
import nrv_state  # noqa: E402

EXPECTED_RESOLUTIONS = ("640x480", "720x480", "720x720", "1024x768", "1280x720")
FORBIDDEN_FRAGMENTS = ("__MACOSX/", ".DS_Store", "Thumbs.db", ".pyc")
EXPECTED_TASKS = {
    "NeoRetro - Setup & Personalize.sh",
    "NeoRetro - Explore View Mode.sh",
    "NeoRetro - Frame System Boxart.sh",
    "NeoRetro - RetroArch Theme.sh",
    "NeoRetro - Toggle Dark & Light.sh",
    "NeoRetro - Customize Collection.sh",
    "NeoRetro - Status & Repair.sh",
    "NeoRetro - Uninstall & Restore.sh",
}


class ReleaseArtifactsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.dark_zip = DIST_DIR / "NeoRetro-Dark.muxthm"
        cls.light_zip = DIST_DIR / "NeoRetro-Light.muxthm"
        cls.comp_zip = DIST_DIR / "NeoRetro-Companion.muxzip"
        missing = [p for p in (cls.dark_zip, cls.light_zip, cls.comp_zip) if not p.is_file()]
        if missing:
            if os.environ.get("REQUIRE_RELEASE_ARTIFACTS") == "1":
                raise AssertionError(f"Required release artifacts missing: {missing}")
            raise unittest.SkipTest("dist/ release archives not built locally; skipping artifact contract tests")

    def _assert_clean_zip(self, path: Path) -> list[str]:
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
        for name in names:
            for bad in FORBIDDEN_FRAGMENTS:
                self.assertNotIn(bad, name, f"Forbidden junk entry {name!r} in {path.name}")
        return names

    def test_theme_archives_have_all_five_resolutions_and_standalone_list_default(self) -> None:
        for arch, expected_mode in ((self.dark_zip, "dark"), (self.light_zip, "light")):
            # Verify Companion recognizes the exact .muxthm stem muOS writes to config/theme/active.
            self.assertTrue(
                nrv_state.is_neoretro_theme(arch.stem),
                f"Companion failed to recognize release archive stem {arch.stem!r}",
            )
            self.assertEqual(nrv_state.neoretro_theme_mode(arch.stem), expected_mode)

            names = self._assert_clean_zip(arch)
            name_set = set(names)
            for meta in ("name.txt", "version.txt", "credits.txt"):
                self.assertIn(meta, name_set, f"{arch.name} missing {meta}")

            with zipfile.ZipFile(arch) as zf:
                for res in EXPECTED_RESOLUTIONS:
                    plore_ini = f"{res}/scheme/muxplore.ini"
                    plore_list = f"{res}/scheme/muxplore_list.ini"
                    self.assertIn(plore_ini, name_set, f"{arch.name} missing {plore_ini}")
                    self.assertIn(plore_list, name_set, f"{arch.name} missing {plore_list}")
                    # Standalone default must match List layout so Explore is never blank without Companion.
                    self.assertEqual(
                        zf.read(plore_ini),
                        zf.read(plore_list),
                        f"{arch.name} {plore_ini} does not default to List mode",
                    )

    def test_companion_archive_contains_all_eight_tasks_and_helpers(self) -> None:
        names = self._assert_clean_zip(self.comp_zip)
        found_tasks = {Path(n).name for n in names if n.startswith("task/") and n.endswith(".sh")}
        self.assertEqual(found_tasks, EXPECTED_TASKS)
        for helper in (
            "init/neoretro-companion/nrv_state.py",
            "init/neoretro-companion/carousel_grid_builder.py",
            "init/neoretro-companion/bulk_game_framer.py",
            "init/neoretro-companion/boxart_geometry.py",
            "init/neoretro-companion/smart_folder_matcher.py",
            "init/neoretro-companion/retroarch_theme_sync.py",
            "init/neoretro-daynight.sh",
        ):
            self.assertIn(helper, names, f"NeoRetro-Companion.muxzip missing {helper}")


if __name__ == "__main__":
    unittest.main()
