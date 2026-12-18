#!/usr/bin/env python3
"""Unit tests for the tools/control-muos-theme --theme default."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import io
import sys
import tarfile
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


class DeviceDeployTest(unittest.TestCase):
    def test_safe_remote_theme_dir_name_preserves_spaces_and_rejects_unsafe(self) -> None:
        self.assertEqual(CLI.safe_remote_theme_dir_name("NeoRetro Dark\n"), "NeoRetro Dark")
        self.assertEqual(CLI.safe_remote_theme_dir_name("muOS - Concise (v2)"), "muOS - Concise (v2)")
        for bad in ("", ".", "..", ".hidden", "-flag", "foo/bar", "a;rm -rf /", "a\\b"):
            with self.subTest(name=bad):
                self.assertIsNone(CLI.safe_remote_theme_dir_name(bad))

    def test_device_deploy_streams_uncompressed_tar_without_z_flag(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            theme = Path(td) / "NeoRetro Dark"
            theme.mkdir()
            (theme / "name.txt").write_text("NeoRetro Dark\n", encoding="utf-8")
            (theme / "version.txt").write_text("2606.0_ANDROMEDA\n", encoding="utf-8")

            captured: dict[str, object] = {}

            def fake_run(cmd: list[str], **kwargs: object) -> mock.MagicMock:
                captured["cmd"] = cmd
                captured["input"] = kwargs.get("input")
                res = mock.MagicMock()
                res.returncode = 0
                res.stderr = b""
                return res

            args = CLI.build_parser().parse_args(
                ["device", "deploy", "--host", "192.0.2.10", "--theme", str(theme)]
            )
            with (
                mock.patch.object(CLI.shutil, "which", return_value="/usr/bin/ssh"),
                mock.patch.object(CLI, "validate_theme", return_value={"ok": True, "errors": []}),
                mock.patch.object(CLI, "ssh_probe_dir", return_value=("/run/muos/storage/theme", "")),
                mock.patch.object(CLI.subprocess, "run", side_effect=fake_run),
            ):
                rc = CLI.cmd_device(args)

            self.assertEqual(rc, 0)
            remote_cmd = str(captured["cmd"][-1])  # type: ignore[index]
            self.assertIn("'/run/muos/storage/theme/NeoRetro Dark'", remote_cmd)
            self.assertIn("tar -xf - -C", remote_cmd)
            self.assertNotIn("tar -xzf", remote_cmd)

            raw_tar = captured["input"]
            self.assertIsInstance(raw_tar, bytes)
            with tarfile.open(fileobj=io.BytesIO(raw_tar), mode="r:") as tf:  # type: ignore[arg-type]
                self.assertEqual(sorted(tf.getnames()), ["name.txt", "version.txt"])

    def test_device_screenshot_uses_busybox_safe_mktemp_template(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            captured: dict[str, object] = {}

            def fake_run(cmd: list[str], **kwargs: object) -> mock.MagicMock:
                captured["cmd"] = cmd
                res = mock.MagicMock()
                res.returncode = 0
                res.stdout = b"\x89PNG\r\n\x1a\nfake"
                res.stderr = b""
                return res

            args = CLI.build_parser().parse_args(["device", "screenshot", "--host", "192.0.2.10", "--out", td])
            fake_img = mock.MagicMock()
            fake_img.__enter__.return_value = mock.MagicMock(width=640, height=480)
            with (
                mock.patch.object(CLI.shutil, "which", return_value="/usr/bin/ssh"),
                mock.patch.object(CLI.subprocess, "run", side_effect=fake_run),
                mock.patch.object(CLI.Image, "open", return_value=fake_img),
            ):
                rc = CLI.cmd_device(args)

            self.assertEqual(rc, 0)
            remote_cmd = str(captured["cmd"][-1])  # type: ignore[index]
            self.assertIn("mktemp /tmp/muos-verify-XXXXXX)", remote_cmd)
            self.assertNotIn("XXXXXX.png", remote_cmd)


if __name__ == "__main__":
    unittest.main()
