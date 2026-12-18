#!/usr/bin/env python3
"""Verify NeoRetro console artwork, alias parity, and official MustardOS folder.json coverage (Pure Stdlib)."""

from __future__ import annotations

import ast
import json
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "companion"))

import carousel_grid_builder as cgb  # noqa: E402
import smart_folder_matcher as sfm  # noqa: E402


def _extract_compose_platform_aids() -> list[str]:
    """Parse PLATFORMS tuples from tools/compose-catalogue.py without importing Pillow."""
    src = (REPO_ROOT / "tools/compose-catalogue.py").read_text(encoding="utf-8")
    tree = ast.parse(src, filename="compose-catalogue.py")
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name) and tgt.id == "PLATFORMS":
                    val = ast.literal_eval(node.value)
                    return [row[0] for row in val]
    raise AssertionError("PLATFORMS list not found in tools/compose-catalogue.py")


class ConsoleCoverageTest(unittest.TestCase):
    def test_every_platform_has_sprite_tag_and_matching_aliases(self) -> None:
        aids = _extract_compose_platform_aids()
        self.assertGreaterEqual(len(aids), 82)
        self.assertEqual(cgb.ALIAS_TO_AID, sfm.ALIAS_TO_AID)

        consoles_dir = REPO_ROOT / "assets/consoles"
        for aid in aids:
            sprite = consoles_dir / f"console_{aid}.png"
            self.assertTrue(sprite.is_file(), f"Missing console sprite: {sprite}")
            self.assertIn(aid, cgb.CONSOLE_TAGS, f"Missing CONSOLE_TAGS entry for {aid}")
            self.assertIn(aid, cgb.ALIAS_TO_AID.values(), f"No alias maps to {aid}")

    def test_official_muos_folder_json_all_127_entries_resolve(self) -> None:
        fixture = REPO_ROOT / "tests/fixtures/muos_folder.json"
        data = json.loads(fixture.read_text(encoding="utf-8"))
        aids = set(_extract_compose_platform_aids())

        # Every single one of the 127 official muOS folder.json keys must resolve cleanly!
        missing: list[str] = []
        for key, display in sorted(data.items()):
            aid_cgb = cgb.resolve_aid(key)
            aid_sfm = sfm.resolve_aid(key)
            if not aid_cgb or aid_cgb != aid_sfm or aid_cgb not in aids:
                missing.append(f"{key} ({display}) -> cgb={aid_cgb}, sfm={aid_sfm}")
            self.assertEqual(cgb.resolve_aid(key, display), aid_cgb, f"display mismatch for {key}")
        self.assertEqual(missing, [], f"Unresolved official muOS folder.json keys: {missing}")

        # Spot-check key user-reported and popular mappings
        self.assertEqual(sfm.resolve_aid("neocd"), "neocd")
        self.assertEqual(sfm.resolve_aid("neo cd"), "neocd")
        self.assertEqual(sfm.resolve_aid("turbografx"), "pce")
        self.assertEqual(sfm.resolve_aid("tgcd"), "pcecd")
        self.assertEqual(sfm.resolve_aid("bk"), "bk")
        self.assertEqual(sfm.resolve_aid("jaguar"), "jaguar")
        self.assertEqual(sfm.resolve_aid("gc"), "gc")
        self.assertEqual(sfm.resolve_aid("wii"), "wii")
        self.assertEqual(sfm.resolve_aid("wasm4"), "wasm4")

    def test_smart_folder_matcher_assigns_generic_fallback_to_unknown_folders(self) -> None:
        import tempfile
        from unittest import mock

        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            roms = td / "ROMS"
            (roms / "MyHomebrew").mkdir(parents=True)
            (roms / "neo cd").mkdir(parents=True)
            cards = td / "folder-cards/640x480"
            for mode in ("dark", "light"):
                (cards / mode).mkdir(parents=True)
                (cards / mode / "neocd.png").write_bytes(b"\x89PNG\r\n\x1a\nneocd")
                (cards / mode / "generic.png").write_bytes(b"\x89PNG\r\n\x1a\ngeneric")

            cat_folder = td / "catalogue/Folder"
            bk = td / "backup/Folder"
            with (
                mock.patch.object(sfm, "CARDS_ROOT", td / "folder-cards"),
                mock.patch.object(sfm, "CAT_FOLDER", cat_folder),
                mock.patch.object(sfm, "BACKUP_DIR", bk),
                mock.patch.object(sfm, "CONTENT_INFO", td / "no-content-info"),
                mock.patch.object(sfm, "ROM_ROOTS", (roms,)),
                mock.patch.object(sfm, "detect_res", return_value="640x480"),
                mock.patch.object(sfm, "active_is_light", return_value=False),
            ):
                sfm.match_and_install()

            self.assertEqual((cat_folder / "box/neo cd.png").read_bytes(), b"\x89PNG\r\n\x1a\nneocd")
            self.assertEqual((cat_folder / "box/MyHomebrew.png").read_bytes(), b"\x89PNG\r\n\x1a\ngeneric")
            self.assertEqual((cat_folder / "box_light/MyHomebrew.png").read_bytes(), b"\x89PNG\r\n\x1a\ngeneric")


if __name__ == "__main__":
    unittest.main()
