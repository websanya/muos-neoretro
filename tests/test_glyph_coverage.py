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
        self.assertGreaterEqual(len(scripts), 3)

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

    def test_i18n_characters_covered_by_bundled_ui_font(self) -> None:
        import struct

        ttf = REPO_ROOT / "fonts/IBMPlexSans-SemiBold.ttf"
        self.assertTrue(ttf.is_file())
        data = ttf.read_bytes()
        num_tables = struct.unpack(">H", data[4:6])[0]
        cmap_off = None
        for i in range(num_tables):
            tag, _csum, off, _length = struct.unpack(">4sIII", data[12 + i * 16 : 28 + i * 16])
            if tag == b"cmap":
                cmap_off = off
                break
        self.assertIsNotNone(cmap_off)
        _ver, nsub = struct.unpack(">HH", data[cmap_off : cmap_off + 4])
        sub_off = None
        fmt = None
        for target_pair in ((3, 10), (0, 4), (3, 1), (0, 3)):
            for i in range(nsub):
                pid, eid, soff = struct.unpack(">HHI", data[cmap_off + 4 + i * 8 : cmap_off + 12 + i * 8])
                if (pid, eid) == target_pair:
                    sub_off = cmap_off + soff
                    fmt = struct.unpack(">H", data[sub_off : sub_off + 2])[0]
                    break
            if sub_off is not None:
                break
        self.assertIn(fmt, (4, 12))
        cps: set[int] = set()
        if fmt == 4:
            seg_count = struct.unpack(">H", data[sub_off + 6 : sub_off + 8])[0] // 2
            end_pos = sub_off + 14
            ends = struct.unpack(f">{seg_count}H", data[end_pos : end_pos + seg_count * 2])
            starts_pos = end_pos + seg_count * 2 + 2
            starts = struct.unpack(f">{seg_count}H", data[starts_pos : starts_pos + seg_count * 2])
            deltas_pos = starts_pos + seg_count * 2
            deltas = struct.unpack(f">{seg_count}h", data[deltas_pos : deltas_pos + seg_count * 2])
            ro_pos = deltas_pos + seg_count * 2
            ros = struct.unpack(f">{seg_count}H", data[ro_pos : ro_pos + seg_count * 2])
            for idx, (s, e, d, ro) in enumerate(zip(starts, ends, deltas, ros, strict=True)):
                if s == 0xFFFF:
                    continue
                for cp in range(s, e + 1):
                    if ro == 0:
                        if (cp + d) & 0xFFFF:
                            cps.add(cp)
                    else:
                        gpos = ro_pos + idx * 2 + ro + (cp - s) * 2
                        if gpos + 2 <= len(data):
                            gid = struct.unpack(">H", data[gpos : gpos + 2])[0]
                            if gid != 0:
                                cps.add(cp)
        else:
            ngroups = struct.unpack(">I", data[sub_off + 12 : sub_off + 16])[0]
            for i in range(ngroups):
                sc, ec, gid = struct.unpack(">III", data[sub_off + 16 + i * 12 : sub_off + 28 + i * 12])
                if gid > 0:
                    cps.update(range(sc, ec + 1))

        i18n_txt = (REPO_ROOT / "companion/i18n.sh").read_text(encoding="utf-8")
        needed = {ch for ln in i18n_txt.splitlines() if "printf" in ln for ch in ln if ord(ch) > 127}
        needed.update({"…", "«", "»"})
        missing = sorted(ch for ch in needed if ord(ch) not in cps)
        self.assertEqual(missing, [], f"IBMPlexSans-SemiBold.ttf missing i18n glyphs: {missing}")


if __name__ == "__main__":
    unittest.main()
