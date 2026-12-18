#!/usr/bin/env python3
"""Fake-rootfs 3-profile + foreign-theme fail-closed simulation tests for Companion."""

from __future__ import annotations

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "companion"))
import boxart_geometry as bg  # noqa: E402
import carousel_grid_builder as cgb  # noqa: E402
import nrv_state  # noqa: E402


def _tree_digest(root: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and not p.is_symlink():
            out[str(p.relative_to(root))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


class ProfileSimulationTest(unittest.TestCase):
    def test_companion_install_idempotent_and_uninstall_byte_exact(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            visual_dir = root / "visual"
            bk_dir = root / "backup"
            visual_dir.mkdir()
            (visual_dir / "boxart").write_text("0", encoding="utf-8")
            (visual_dir / "boxartalign").write_text("2", encoding="utf-8")
            (visual_dir / "boxartpadding").write_text("15", encoding="utf-8")

            before = _tree_digest(visual_dir)

            # First apply mutates stock geometry to 1:1 NeoRetro settings.
            changed1 = bg.apply(visual_dir, bk_dir)
            self.assertTrue(changed1)
            after_first = _tree_digest(visual_dir)

            # Second apply must be a clean no-op (idempotent).
            changed2 = bg.apply(visual_dir, bk_dir)
            self.assertEqual(changed2, {})
            self.assertEqual(_tree_digest(visual_dir), after_first)

            # Uninstall 3-way restore must return visual_dir bit-for-bit to original state.
            bg.restore(visual_dir, bk_dir)
            self.assertEqual(_tree_digest(visual_dir), before)

    def test_foreign_theme_is_untouched_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            theme_root = root / "theme"
            foreign_active = theme_root / "active" / "640x480" / "scheme"
            foreign_active.mkdir(parents=True)
            (foreign_active / "muxplore.ini").write_text("[list]\nFOREIGN=1\n", encoding="utf-8")
            (foreign_active / "muxplore_list.ini").write_text("[list]\nLIST=1\n", encoding="utf-8")
            (foreign_active / "muxplore_carousel.ini").write_text("[grid]\nCAROUSEL=1\n", encoding="utf-8")

            before = _tree_digest(theme_root)
            with (
                mock.patch.object(cgb, "THEME_ROOT", theme_root),
                mock.patch.object(cgb, "active_theme_name", return_value="muOS Default"),
            ):
                changed = cgb.swap_explore_layout(carousel=True)

            self.assertEqual(changed, 0)
            self.assertEqual(_tree_digest(theme_root), before)

    def test_hyphenated_muxthm_active_theme_updates_active_layout(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            theme_root = root / "theme"
            for tdir in ("NeoRetro-Light", "active"):
                sch = theme_root / tdir / "640x480" / "scheme"
                sch.mkdir(parents=True)
                (sch / "muxplore.ini").write_text("[list]\nMODE=list\n", encoding="utf-8")
                (sch / "muxplore_list.ini").write_text("[list]\nMODE=list\n", encoding="utf-8")
                (sch / "muxplore_carousel.ini").write_text("[grid]\nMODE=carousel\n", encoding="utf-8")

            with (
                mock.patch.object(cgb, "THEME_ROOT", theme_root),
                mock.patch.object(cgb, "active_theme_name", return_value="NeoRetro-Light"),
            ):
                self.assertTrue(nrv_state.is_neoretro_theme("NeoRetro-Light"))
                changed = cgb.swap_explore_layout(carousel=True)

            self.assertEqual(changed, 2)
            self.assertIn(
                "MODE=carousel",
                (theme_root / "NeoRetro-Light" / "640x480" / "scheme" / "muxplore.ini").read_text(encoding="utf-8"),
            )
            self.assertIn(
                "MODE=carousel",
                (theme_root / "active" / "640x480" / "scheme" / "muxplore.ini").read_text(encoding="utf-8"),
            )


if __name__ == "__main__":
    unittest.main()
