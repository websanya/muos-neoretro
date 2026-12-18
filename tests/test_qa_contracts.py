#!/usr/bin/env python3
"""QA contract meta-tests enforcing engineering invariants from AGENTS.md."""

from __future__ import annotations

import ast
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "companion"))
import device_personalizer as dp  # noqa: E402
import nrv_state  # noqa: E402


class QAContractsTest(unittest.TestCase):
    def test_pixel_geometry_test_never_mocks_subprocess(self) -> None:
        """Real ImageMagick tests must never patch subprocess.run or subprocess.check_output."""
        src = (REPO_ROOT / "tests" / "test_pixel_geometry.py").read_text(encoding="utf-8")
        self.assertNotIn("subprocess.run", src)
        self.assertNotIn("subprocess.check_output", src)
        self.assertNotIn('patch.object(bgf.subprocess', src)

    def test_every_companion_python_entrypoint_has_tests(self) -> None:
        """Every executable Companion Python helper must be imported and tested under tests/."""
        test_corpus = "\n".join(
            p.read_text(encoding="utf-8") for p in sorted((REPO_ROOT / "tests").glob("test_*.py"))
        )
        for py_file in sorted((REPO_ROOT / "companion").glob("*.py")):
            mod = py_file.stem
            if mod == "nrv_state":
                continue
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            has_main = any(
                isinstance(node, ast.FunctionDef) and node.name == "main" for node in tree.body
            )
            if not has_main:
                continue
            self.assertIn(
                mod,
                test_corpus,
                f"Companion entrypoint companion/{py_file.name} is not referenced in tests/test_*.py",
            )

    def test_neoretro_theme_name_matrix_and_foreign_fail_closed(self) -> None:
        """Both archive-installed hyphenated and dev space-separated theme names resolve cleanly."""
        for name, expected in (
            ("NeoRetro Dark", "dark"),
            ("NeoRetro-Dark", "dark"),
            ("neoretro-dark", "dark"),
            ("NeoRetro Light", "light"),
            ("NeoRetro-Light", "light"),
            ("neoretro light", "light"),
            ("muOS", None),
            ("Moonlight", None),
            ("Twilight", None),
            ("NeoRetro Custom", None),
            ("", None),
            (None, None),
        ):
            self.assertEqual(nrv_state.neoretro_theme_mode(name), expected, f"theme={name!r}")

    def test_device_personalizer_finds_only_neoretro_themes_and_escapes_text(self) -> None:
        """device_personalizer.find_neoretro_themes() uses .neoretro.json markers and ignores foreign/corrupt themes."""
        with tempfile.TemporaryDirectory() as td:
            theme_root = Path(td)
            for dname, marker in (
                ("NeoRetro-Dark", '{"variant": "dark"}'),
                ("NeoRetro Light", '{"variant": "light"}'),
                ("CorruptTheme", "{bad-json"),
                ("muOS", None),
                ("Moonlight", None),
            ):
                d = theme_root / dname
                d.mkdir()
                if marker is not None:
                    (d / ".neoretro.json").write_text(marker, encoding="utf-8")
            with mock.patch.object(dp, "THEME_ROOT", theme_root):
                found = dp.find_neoretro_themes()
            found_map = {p.name: mode for p, mode in found}
            self.assertEqual(found_map, {"NeoRetro-Dark": "dark", "NeoRetro Light": "light"})
            self.assertEqual(dp.esc("@100%'"), " @100%%\\'")


if __name__ == "__main__":
    unittest.main()
