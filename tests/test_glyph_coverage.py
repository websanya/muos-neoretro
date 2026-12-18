#!/usr/bin/env python3
"""Verify 100% NeoRetro SVG glyph coverage against official MustardOS manifest & Companion tasks (Pure Stdlib)."""

from __future__ import annotations

import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "tools"))

import theme_glyphs as tg  # noqa: E402

FORBIDDEN_PLUTOSVG_TAGS = ("text", "filter", "mask", "clipPath", "linearGradient", "radialGradient", "foreignObject")


class GlyphCoverageTest(unittest.TestCase):
    def test_every_official_and_extra_glyph_is_generated_and_plutosvg_safe(self) -> None:
        manifest_paths = tg.load_manifest_paths()
        self.assertGreaterEqual(len(manifest_paths), 1094)

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            count = tg.build_all_glyphs(root)
            self.assertEqual(count, len(manifest_paths))

            for rel in manifest_paths:
                p = root / rel
                self.assertTrue(p.is_file(), f"Missing generated glyph: {rel}")
                txt = p.read_text(encoding="utf-8")
                elem = ET.fromstring(txt)
                self.assertTrue(elem.tag.endswith("svg"), f"Not an <svg> root: {rel}")
                for bad in FORBIDDEN_PLUTOSVG_TAGS:
                    self.assertNotIn(f"<{bad}", txt, f"PlutoSVG-unsafe tag <{bad}> in {rel}")

            # Verify footer optical alignment widths remain intact
            self.assertIn('width="46"', (root / "footer/a.svg").read_text(encoding="utf-8"))
            self.assertIn('width="82"', (root / "footer/b.svg").read_text(encoding="utf-8"))
            self.assertIn('width="88"', (root / "footer/l1.svg").read_text(encoding="utf-8"))
            self.assertIn('width="88"', (root / "footer/r1.svg").read_text(encoding="utf-8"))
            self.assertIn('width="88"', (root / "footer/start.svg").read_text(encoding="utf-8"))

    def test_every_companion_task_icon_exists_in_official_muos_and_neoretro(self) -> None:
        official = set(tg.MANIFEST_PATH.read_text(encoding="utf-8").splitlines())
        tasks_dir = REPO_ROOT / "companion/scripts/tasks"
        scripts = sorted(tasks_dir.glob("*.sh"))
        self.assertGreaterEqual(len(scripts), 8)

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            tg.build_all_glyphs(root)
            for sh in scripts:
                txt = sh.read_text(encoding="utf-8")
                m = re.search(r"^# ICON:\s*(\S+)", txt, re.M)
                self.assertIsNotNone(m, f"Task script missing # ICON: header: {sh.name}")
                icon = m.group(1)
                rel = f"muxtask/{icon}.svg"
                self.assertIn(rel, official, f"{sh.name} uses # ICON: {icon} which is not in official muOS muxtask/")
                self.assertTrue((root / rel).is_file(), f"NeoRetro missing glyph {rel} for {sh.name}")


if __name__ == "__main__":
    unittest.main()
