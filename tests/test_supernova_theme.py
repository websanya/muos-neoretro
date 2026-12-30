"""Compatibility contracts for Supernova theme assets."""

import configparser
import importlib.util
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import theme_glyphs  # noqa: E402

spec = importlib.util.spec_from_file_location("supernova_build_theme", ROOT / "tools/build-theme.py")
assert spec and spec.loader
build_theme = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = build_theme
spec.loader.exec_module(build_theme)

GLYPHS = {
    "muxcustom/picklesachievement.svg", "muxcustom/singlefolder.svg",
    "muxdetail/connectivity.svg", "muxdetail/contentfeatures.svg",
    "muxdetail/cookbook.svg", "muxdetail/corecount.svg",
    "muxdetail/interfacefeatures.svg", "muxdetail/servicefeatures.svg",
    "muxdetail/visualfeatures.svg", "muxtweakadv/hwscaler.svg",
    "muxtweakgen/resolution.svg", "muxnetadv/pmf.svg", "muxtweakadv/optimised.svg",
    "muxreader/restart.svg", "muxreader/trophy.svg", "muxtweakadv/extension.svg",
}


def ini(path: Path) -> configparser.ConfigParser:
    parser = configparser.ConfigParser(interpolation=None)
    parser.read(path, encoding="utf-8")
    return parser


class SupernovaThemeTest(unittest.TestCase):
    def test_setup_dialogue_does_not_inherit_black_text_shadows(self):
        with tempfile.TemporaryDirectory() as tmp:
            for palette in ("Light", "Dark"):
                path = Path(tmp) / f"{palette}.ini"
                build_theme.write_global_ini(palette, path)
                dialogue = ini(path)["dialogue"]
                self.assertEqual(dialogue.get("dialogue_shadow_alpha"), "0", palette)
                self.assertEqual(dialogue.get("dialogue_shadow_alpha_focus"), "0", palette)

    def test_launcher_uses_native_icons_with_room_for_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            for palette in ("Dark", "Light"):
                for res in build_theme.SPECS.values():
                    with self.subTest(palette=palette, resolution=res.name):
                        root = Path(tmp) / palette / res.name
                        build_theme.write_res_schemes(palette, res, root)
                        launch = ini(root / "muxlaunch.ini")
                        grid = launch["grid"]
                        self.assertEqual(launch.getint("glyph", "grid", fallback=0), -1)
                        used = (grid.getint("cell_image_padding_top") + res.grid_icon_px
                                + launch.getint("font", "font_list_size")
                                + grid.getint("cell_text_padding_bottom"))
                        self.assertLess(used, grid.getint("cell_height"))
                        self.assertFalse(ini(root / "muxplore.ini").has_option("glyph", "grid"))

    def test_schemes_use_supported_keys_and_keep_launch_grid(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            build_theme.write_global_ini("Dark", root / "global.ini")
            conf = ini(root / "global.ini")
            for section in ("header", "footer"):
                for edge in ("top", "bottom"):
                    self.assertIn(f"font_{section}_pad_{edge}", conf["font"])
                    self.assertNotIn(f"font_{section}_text_pad_{edge}", conf["font"])
            self.assertEqual(conf["dialogue"]["dialogue_radius_selected"], "6")
            self.assertNotIn("dialogue_radius_button", conf["dialogue"])
            self.assertNotIn("counter_enabled", conf["counter"])
            for resolution in build_theme.SPECS.values():
                build_theme.write_res_schemes("Dark", resolution, root / resolution.name)
                launch = ini(root / resolution.name / "muxlaunch.ini")
                self.assertEqual(launch["misc"]["menu_style"], "0")
                self.assertEqual(launch["misc"]["static_alignment"], "3")
                self.assertEqual(launch["grid"]["current_item_label_text_alpha"], "255")
                self.assertEqual((launch["grid"]["column_count"], launch["grid"]["row_count"]), ("4", "2"))

    def test_supernova_glyphs_have_svg_and_png_fallbacks(self):
        self.assertTrue(GLYPHS <= set(theme_glyphs.load_manifest_paths()))
        for module, name, icon in (("muxreader", "restart", "reboot"), ("muxreader", "trophy", "trophy"),
                                   ("muxtweakadv", "extension", "document")):
            self.assertEqual(theme_glyphs.resolve_icon_key(module, name), icon)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            theme_glyphs.build_all_glyphs(root / "glyph")
            for rel in GLYPHS:
                self.assertTrue((root / "glyph" / rel).is_file(), rel)
            if shutil.which("rsvg-convert"):
                theme_glyphs.build_png_glyph_fallbacks(root, ("640x480",))
                for rel in GLYPHS:
                    self.assertTrue((root / "glyph" / rel).with_suffix(".png").is_file(), rel)


if __name__ == "__main__":
    unittest.main()
