#!/usr/bin/env python3
"""Unit tests for the tools/control-muos-theme --theme default."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
CLI_PATH = REPO_ROOT / "tools" / "control-muos-theme"
BUILT_DARK = REPO_ROOT / "build" / "themes" / "NeoRetro Dark"

# Every subcommand that takes --theme, with the other arguments it requires
THEME_COMMANDS = (
    ["doctor"],
    ["validate"],
    ["render", "--out", "out"],
    ["package", "--out", "out"],
    ["preview-build", "--out", "out"],
    ["preview-start", "--out", "out"],
    ["device", "check"],
)


def load_cli() -> types.ModuleType:
    """Import the extensionless CLI with Pillow stubbed, since CI runs the tests without Pillow."""
    pil = types.ModuleType("PIL")
    for name in ("Image", "ImageDraw", "ImageFilter", "ImageFont"):
        setattr(pil, name, mock.MagicMock(name=f"PIL.{name}"))
    loader = importlib.machinery.SourceFileLoader("control_muos_theme", str(CLI_PATH))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    with mock.patch.dict(sys.modules, {"PIL": pil}):
        loader.exec_module(module)
    return module


CLI = load_cli()


class DefaultThemeTest(unittest.TestCase):
    def test_every_theme_option_defaults_to_the_built_dark_theme(self) -> None:
        self.assertEqual(CLI.DEFAULT_THEME_DIR, BUILT_DARK)
        parser = CLI.build_parser()
        for argv in THEME_COMMANDS:
            with self.subTest(cmd=argv[0]):
                self.assertEqual(Path(parser.parse_args(argv).theme), BUILT_DARK)

    def test_missing_build_says_how_to_make_it(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            themes = Path(td) / "build" / "themes"
            with mock.patch.object(CLI, "BUILD_THEMES_DIR", themes):
                built = CLI.validate_theme(themes / "NeoRetro Dark")
                elsewhere = CLI.validate_theme(Path(td) / "my-theme")

        for report in (built, elsewhere):
            self.assertFalse(report["ok"])
            self.assertEqual([e["code"] for e in report["errors"]], ["MISSING_THEME_DIR"])
        self.assertIn("tools/build-theme.py", built["errors"][0]["message"])
        self.assertNotIn("tools/build-theme.py", elsewhere["errors"][0]["message"])


if __name__ == "__main__":
    unittest.main()
