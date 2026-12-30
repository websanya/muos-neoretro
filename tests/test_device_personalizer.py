"""Board detection and artwork tests for companion/device_personalizer.py."""

from __future__ import annotations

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
    "rk-g350-v": ("BATLEXP G350", 640, 480),
    "rk-l35": ("GENERIC L35", 640, 480),
    "rk-pixel-2": ("GKD PIXEL 2", 640, 480),
    "rk-bubble": ("GKD BUBBLE", 640, 480),
    "gcs-h36s": ("GCS H36S", 640, 480),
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
    "gameconsole-l35": "GENERIC L35",
}

UNRELATED_BOARDS: Final[tuple[str, ...]] = ("foo-l35-bar", "custom-v10", "qemu-x86_64", "rg350m", "anbernic-rg350p")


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
        self.assertEqual(len(CANONICAL_BOARDS), 32)
        for board, (expected_display, width, height) in CANONICAL_BOARDS.items():
            with self.subTest(board=board):
                self.assert_database_device(detect(board, width, height), expected_display)

    def test_fuzzy_aliases_are_not_shadowed(self) -> None:
        for board, expected_display in FUZZY_ALIASES.items():
            with self.subTest(board=board):
                self.assert_database_device(detect(board), expected_display)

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


if __name__ == "__main__":
    unittest.main()
