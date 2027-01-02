"""Board detection and artwork tests for companion/device_personalizer.py."""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from collections.abc import Mapping
from pathlib import Path
from typing import Final, cast
from unittest import mock

ROOT: Final[Path] = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "companion"))

import device_personalizer as dp  # noqa: E402

ASSETS: Final[Path] = ROOT / "assets" / "devices"
FALLBACK_SOC: Final[str] = "ARM64 LINUX"
FALLBACK_ART: Final[str] = "neoretro_emblem.png"

CANONICAL_BOARDS: Final[dict[str, tuple[str, int, int]]] = {
    "rg40xx-h": ("ANBERNIC RG 40XX H", 640, 480),
    "rg40xx-v": ("ANBERNIC RG 40XX V", 640, 480),
    "rgsp": ("ANBERNIC RG SP", 640, 480),
    "rg34xx-sp": ("ANBERNIC RG34XX SP", 720, 480),
    "rg35xx-sp": ("ANBERNIC RG35XX SP", 640, 480),
    "rg34xx-h": ("ANBERNIC RG34XX", 720, 480),
    "rgcubexx-h": ("ANBERNIC RG CUBEXX", 720, 720),
    "rg35xx-h": ("ANBERNIC RG35XX H", 640, 480),
    "rg35xx-plus": ("ANBERNIC RG35XX PLUS", 640, 480),
    "rg28xx-h": ("ANBERNIC RG28XX", 640, 480),
    "tui-brick": ("TRIMUI BRICK", 1024, 768),
    "tui-spoon": ("TRIMUI SMART PRO", 1280, 720),
    "tui-smpro-s": ("TRIMUI SMART PRO S", 1280, 720),
    "tui-brick-pro": ("TRIMUI BRICK PRO", 1024, 768),
    "rg35xx-2024": ("ANBERNIC RG35XX 2024", 640, 480),
    "rg35xx-pro": ("ANBERNIC RG35XX PRO", 640, 480),
    "rg35xx-og": ("ANBERNIC RG35XX", 640, 480),
    "rg-arc-d": ("ANBERNIC RG ARC-D", 640, 480),
    "rg-vita-pro": ("ANBERNIC RG VITA PRO", 1920, 1080),
    "rg300x": ("ANBERNIC RG300X", 640, 480),
    "mgx-zero28": ("MAGICX ZERO 28", 640, 480),
    "rk-xu-mini-m": ("MAGICX XU MINI M", 640, 480),
    "pwk-rgb30": ("POWKIDDY RGB30", 720, 720),
    "pwk-rgb20pro": ("POWKIDDY RGB20 PRO", 1024, 768),
    "pwk-v10": ("POWKIDDY V10", 640, 480),
    "pwk-v20": ("POWKIDDY V20", 640, 480),
    "pwk-v90s": ("POWKIDDY V90S", 640, 480),
    "pwk-x55": ("POWKIDDY X55", 1280, 720),
    "rk-g350-v": ("BATLEXP G350", 640, 480),
    "rk-l35": ("GENERIC L35", 640, 480),
    "rk-pixel-2": ("GKD PIXEL 2", 640, 480),
    "rk-bubble": ("GKD BUBBLE", 640, 480),
    "gcs-h36s": ("GCS H36S", 640, 480),
    "miyoo-a30": ("MIYOO A30", 640, 480),
    "miyoo-flip": ("MIYOO FLIP", 640, 480),
}

FUZZY_ALIASES: Final[dict[str, str]] = {
    "trimui-brick-pro": "TRIMUI BRICK PRO",
    "trimui-smart-pro-s": "TRIMUI SMART PRO S",
    "rg35xx-2024-rev": "ANBERNIC RG35XX 2024",
    "rg35xx-pro-rev": "ANBERNIC RG35XX PRO",
    "rg35xx-og-rev": "ANBERNIC RG35XX",
    "powkiddy-rgb20pro": "POWKIDDY RGB20 PRO",
    "powkiddy-v10": "POWKIDDY V10",
    "powkiddy-v20": "POWKIDDY V20",
    "powkiddy-v90s": "POWKIDDY V90S",
    "powkiddy-x55": "POWKIDDY X55",
    "x55": "POWKIDDY X55",
    "gameconsole-l35": "GENERIC L35",
    "miyoo-a30-v2": "MIYOO A30",
    "miyoo-flip-v2": "MIYOO FLIP",
}

UNRELATED_BOARDS: Final[tuple[str, ...]] = ("foo-l35-bar", "custom-v10", "custom-x55", "qemu-x86_64", "rg350m", "anbernic-rg350p", "miyoo-mini-flip")


def device_db() -> Mapping[str, Mapping[str, object]]:
    return cast("Mapping[str, Mapping[str, object]]", dp.DEVICE_DB)


def detect(board: str, width: int = 640, height: int = 480) -> Mapping[str, object]:
    """Run detection against a temporary device configuration tree."""
    with tempfile.TemporaryDirectory() as tmp:
        config = Path(tmp)
        for relative, value in (
            ("board/name", board),
            ("screen/width", str(width)),
            ("screen/height", str(height)),
        ):
            target = config / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(f"{value}\n", encoding="utf-8")

        with mock.patch.object(dp, "DEV_CFG", type(dp.DEV_CFG)(tmp)):
            return cast("Mapping[str, object]", dp.detect_hardware())


class DevicePersonalizerTests(unittest.TestCase):
    def assert_database_device(self, result: Mapping[str, object], expected_display: str) -> None:
        self.assertEqual(result["display"], expected_display)
        self.assertNotEqual(result["soc"], FALLBACK_SOC)

        entries = [entry for entry in device_db().values() if entry["display"] == expected_display]
        self.assertTrue(entries, f"No DEVICE_DB entry named {expected_display!r}")
        self.assertIn(
            (result["art"], result.get("ports_art")),
            [(entry["art"], entry.get("ports_art")) for entry in entries],
        )

    def test_all_canonical_boards(self) -> None:
        self.assertEqual(len(CANONICAL_BOARDS), 35)
        for board, (expected_display, width, height) in CANONICAL_BOARDS.items():
            with self.subTest(board=board):
                self.assert_database_device(detect(board, width, height), expected_display)

    def test_fuzzy_aliases_are_not_shadowed(self) -> None:
        for board, expected_display in FUZZY_ALIASES.items():
            with self.subTest(board=board):
                self.assert_database_device(detect(board), expected_display)

    def test_every_db_entry_uses_dedicated_handheld_render(self) -> None:
        shared_allowlist: dict[str, set[str]] = {
            "rg35xx-plus.png": {"rg35xx-plus", "rg35xx-2024", "rg35xx-og"},
            "tui-brick.png": {"tui-brick", "tui-brick-pro"},
            "tui-spoon.png": {"tui-spoon", "tui-smpro-s"},
        }
        self.assertEqual(len(device_db()), len(CANONICAL_BOARDS))
        by_art: dict[str, set[str]] = {}
        for board, entry in device_db().items():
            art = str(entry["art"])
            by_art.setdefault(art, set()).add(board)
            with self.subTest(board=board):
                self.assertNotEqual(art, FALLBACK_ART)
                self.assertTrue((ASSETS / art).is_file(), f"Missing asset: {art}")
                result = detect(board)
                self.assertEqual(result["art"], art)
        actual_shared = {art: boards for art, boards in by_art.items() if len(boards) > 1}
        self.assertEqual(actual_shared, shared_allowlist)

    def test_unrelated_boards_use_generic_fallback(self) -> None:
        for board in UNRELATED_BOARDS:
            with self.subTest(board=board):
                result = detect(board)
                self.assertEqual(result["soc"], FALLBACK_SOC)
                self.assertEqual(result["art"], FALLBACK_ART)

    def test_database_artwork_exists(self) -> None:
        self.assertTrue(device_db(), "DEVICE_DB must not be empty")
        for key, entry in device_db().items():
            for field in ("art", "ports_art"):
                if field == "ports_art" and field not in entry:
                    continue
                with self.subTest(device=key, field=field):
                    filename = entry.get(field)
                    self.assertIsInstance(filename, str)
                    self.assertTrue(filename, f"{field} must not be empty")
                    self.assertTrue((ASSETS / str(filename)).is_file(), f"Missing asset: {filename}")

    def test_fallback_artwork_exists(self) -> None:
        self.assertTrue((ASSETS / FALLBACK_ART).is_file())

    def test_personalize_theme_uses_resolved_res_dimensions_for_fallback_panels(self) -> None:
        for board, panel_w, panel_h in (("rg-vita-pro", 1920, 1080), ("pwk-v10", 480, 320)):
            with self.subTest(board=board), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                theme_dir = root / "NeoRetro Dark"
                img_dir = theme_dir / "640x480" / "image"
                img_dir.mkdir(parents=True)
                (img_dir / "bootlogo.png").write_bytes(b"boot")
                devices = root / "devices"
                devices.mkdir()
                (devices / FALLBACK_ART).write_bytes(b"art")

                hw: dict[str, object] = {
                    "res": "640x480",
                    "w": panel_w,
                    "h": panel_h,
                    "art": FALLBACK_ART,
                    "display": board.upper(),
                    "soc": "ARM64 LINUX",
                    "cpu": "ARM64 Quad-Core Linux",
                    "screen": "640x480 IPS",
                    "muos_ver": "MUOS 2612",
                    "storage_label": "SD1 Storage",
                }
                magick = mock.MagicMock(return_value=True)
                with (
                    mock.patch.object(dp, "DEVICES_DIR", devices),
                    mock.patch.object(dp, "BACKUP_ROOT", root / "backup"),
                    mock.patch.object(dp, "TPL_ROOT", root / "templates"),
                    mock.patch.object(dp, "resolve_font", return_value="mono.ttf"),
                    mock.patch.object(dp, "shadow_sublayer", return_value=([], 0, 0)),
                    mock.patch.object(dp, "backup_once"),
                    mock.patch.object(dp, "atomic_magick", magick),
                ):
                    dp.personalize_theme(theme_dir, "dark", hw)

                first = magick.call_args_list[0]
                joined = " ".join(str(part) for part in first.args[0])
                self.assertIn("640x480", joined)
                self.assertNotIn(f"{panel_w}x{panel_h}", joined)

    def test_ports_theme_shadow_guard_syncs_ports_and_portmaster_only_non_symlink(self) -> None:
        res = "640x480"
        hw: dict = {
            "res": res,
            "art": FALLBACK_ART,
            "display": "ANBERNIC RG 40XX H",
            "cpu": "Quad A53 1.5GHz",
            "screen": '4.0" 640x480 4:3 IPS',
            "storage_label": "SD1 + SD2",
        }

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tpl_root = root / "templates"

            tpl = tpl_root / res
            tpl.mkdir(parents=True)
            metrics: Mapping[str, object] = {
                "scale_min": 1.0,
                "w": 300,
                "h": 360,
                "card": [6, 6, 294, 354],
                "folder_hdr_bar": [12, 12, 288, 44],
                "folder_hdr_r": 4,
                "folder_stage": [12, 52, 288, 236],
                "folder_stage_w": 276,
                "folder_stage_h": 184,
                "stage_r": 6,
                "text_x": 12,
                "font_hdr": 14,
                "font_sub": 10,
                "font_mono": 9,
                "themes": {
                    "dark": {"ink": "#F6F1E6", "muted": "#ACA3CE"},
                    "light": {"ink": "#241D2E", "muted": "#6C6076"},
                },
            }
            (tpl / "metrics.json").write_text(json.dumps(metrics), encoding="utf-8")
            for mode in ("dark", "light"):
                (tpl / f"shell_{mode}.png").write_bytes(b"shell")

            devices = root / "devices"
            devices.mkdir()
            (devices / FALLBACK_ART).write_bytes(b"art")

            cat_root = root / "catalogue"
            backup_root = root / "backup"

            synced = root / "themes" / "NeoRetro Dark Sync"
            linked = root / "themes" / "NeoRetro Dark Link"
            light = root / "themes" / "NeoRetro Light Sync"
            box_synced = synced / "catalogue" / "Folder" / "box" / res
            box_linked = linked / "catalogue" / "Folder" / "box" / res
            box_light = light / "catalogue" / "Folder" / "box" / res
            box_synced.mkdir(parents=True)
            box_linked.mkdir(parents=True)
            box_light.mkdir(parents=True)
            sentinel = root / "sentinel-ports.png"
            sentinel.write_bytes(b"sentinel")
            for name in ("ports.png", "portmaster.png"):
                (box_synced / name).write_bytes(b"synced-" + name.encode())
                (box_light / name).write_bytes(b"light-" + name.encode())
            (box_linked / "ports.png").symlink_to(sentinel)
            (box_linked / "portmaster.png").write_bytes(b"linked-portmaster")

            installed: list[Path] = []

            def fake_install(src: Path, dst: Path, _cat: Path, _bk: Path) -> None:
                installed.append(dst)
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)

            def fake_magick(_cmd: list[str], out_path: Path, _out_prefix: str = "") -> bool:
                out_path.parent.mkdir(parents=True, exist_ok=True)
                mode = "light" if "light" in out_path.name else "dark"
                out_path.write_bytes(b"card-" + mode.encode())
                return True

            def fake_theme_mode(name: str) -> str:
                return "light" if "Light" in name else "dark"

            state = mock.MagicMock()
            state.neoretro_theme_mode.side_effect = fake_theme_mode
            state.read_png_dimensions.return_value = None
            state.install_generated_art.side_effect = fake_install

            with (
                mock.patch.object(dp, "TPL_ROOT", tpl_root),
                mock.patch.object(dp, "DEVICES_DIR", devices),
                mock.patch.object(dp, "CAT_ROOT", cat_root),
                mock.patch.object(dp, "BACKUP_ROOT", backup_root),
                mock.patch.object(dp, "atomic_magick", side_effect=fake_magick),
                mock.patch.object(dp, "nrv_state", state),
                mock.patch.object(dp, "_read_txt", return_value="NeoRetro Dark"),
            ):
                themes = [(synced, "dark"), (linked, "dark"), (light, "light")]
                dp.personalize_portmaster_cards(hw, themes=themes)
                # A second pass must not overwrite the already-saved clean backups.
                dp.personalize_portmaster_cards(hw, themes=themes)

            for box in (box_synced, box_linked):
                self.assertEqual((box / "portmaster.png").read_bytes(), b"card-dark")
            self.assertEqual((box_synced / "ports.png").read_bytes(), b"card-dark")
            self.assertTrue((box_linked / "ports.png").is_symlink())
            self.assertEqual(sentinel.read_bytes(), b"sentinel")
            self.assertEqual((box_light / "ports.png").read_bytes(), b"card-light")
            self.assertEqual((box_light / "portmaster.png").read_bytes(), b"card-light")

            synced_bkt = backup_root / f"themes/{synced.name}/catalogue/Folder/box/{res}"
            linked_bkt = backup_root / f"themes/{linked.name}/catalogue/Folder/box/{res}"
            light_bkt = backup_root / f"themes/{light.name}/catalogue/Folder/box/{res}"
            self.assertEqual(sorted(p.name for p in synced_bkt.iterdir()), ["portmaster.png", "ports.png"])
            self.assertEqual((synced_bkt / "ports.png").read_bytes(), b"synced-ports.png")
            self.assertEqual((synced_bkt / "portmaster.png").read_bytes(), b"synced-portmaster.png")
            self.assertEqual(sorted(p.name for p in light_bkt.iterdir()), ["portmaster.png", "ports.png"])
            self.assertEqual((light_bkt / "ports.png").read_bytes(), b"light-ports.png")
            self.assertEqual((light_bkt / "portmaster.png").read_bytes(), b"light-portmaster.png")
            self.assertEqual((linked_bkt / "portmaster.png").read_bytes(), b"linked-portmaster")
            self.assertFalse((linked_bkt / "ports.png").exists())

            self.assertEqual(len(installed), 24)
            self.assertTrue(all(p.is_file() for p in installed))
            self.assertTrue(all(p.is_relative_to(cat_root) for p in installed))
            self.assertEqual(
                {p.name for p in installed},
                {"PORTS.png", "PortMaster.png", "External - Ports.png", "Ports.png"},
            )


if __name__ == "__main__":
    unittest.main()
