#!/usr/bin/env python3
"""Unit tests for companion/bulk_game_framer.py centering and v1 -> v2 re-framing."""

from __future__ import annotations

import json
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "companion"))
import bulk_game_framer as bgf  # noqa: E402


def _make_png_with_tag(tag_value: str | None = None) -> bytes:
    def chunk(ctype: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", 2, 2, 8, 2, 0, 0, 0)
    raw = zlib.compress(b"\x00\x10\x20\x30\x10\x20\x30\x00\x10\x20\x30\x10\x20\x30")
    out = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
    if tag_value is not None:
        out += chunk(b"tEXt", b"NRV_Card\x00" + tag_value.encode("utf-8"))
    out += chunk(b"IDAT", raw) + chunk(b"IEND", b"")
    return out


class BulkGameFramerTest(unittest.TestCase):
    def test_needs_framing_upgrades_v1_with_backup_and_skips_v2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            raw = root / "raw.png"
            v1 = root / "v1.png"
            v2 = root / "v2.png"
            bk = root / "bk.png"
            missing_bk = root / "missing.png"

            raw.write_bytes(_make_png_with_tag(None))
            v1.write_bytes(_make_png_with_tag("v1;stage=10,10,200,200"))
            v2.write_bytes(_make_png_with_tag("v2;stage=10,10,200,200"))
            bk.write_bytes(_make_png_with_tag(None))

            self.assertTrue(bgf.needs_framing(raw, missing_bk))
            self.assertTrue(bgf.needs_framing(v1, bk))
            self.assertFalse(bgf.needs_framing(v1, missing_bk))
            self.assertFalse(bgf.needs_framing(v2, bk))

    def test_frame_one_centers_resized_cover_with_extent_and_tags_v2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            tdir = root / "templates" / "640x480"
            tdir.mkdir(parents=True)
            (tdir / "shell_dark.png").write_bytes(_make_png_with_tag(None))
            (tdir / "metrics.json").write_text(
                json.dumps(
                    {
                        "h": 480,
                        "scale_min": 1.0,
                        "hdr_bar": [336, 48, 624, 72],
                        "hdr_bar_r": 4,
                        "stage": [336, 80, 624, 340],
                        "stage_w": 288,
                        "stage_h": 260,
                        "stage_r": 6,
                        "font_hdr": 12,
                        "font_title": 16,
                        "font_mono": 11,
                        "text_x": 344,
                        "line1_y": 370,
                        "line2_y": 392,
                        "themes": {"dark": {"ink": "#FFFFFF", "muted": "#AAAAAA"}},
                    }
                ),
                encoding="utf-8",
            )
            raw = root / "Blazing Lazers (USA).png"
            raw.write_bytes(_make_png_with_tag(None))
            out = root / "out.png"

            captured: list[list[str]] = []

            def fake_run(cmd: list[str], **kwargs: object) -> None:
                captured.append(cmd)
                Path(cmd[-1].removeprefix("png:")).write_bytes(_make_png_with_tag("v2;stage=336,80,288,260"))

            with mock.patch.object(bgf, "TPL_ROOT", root / "templates"), mock.patch.object(
                bgf.subprocess, "run", side_effect=fake_run
            ):
                ok = bgf.frame_one(raw, "NEC PC Engine", "dark", "640x480", out)

            self.assertTrue(ok)
            self.assertEqual(len(captured), 1)
            cmd = captured[0]
            self.assertIn("-background", cmd)
            self.assertIn("Center", cmd)
            self.assertIn("-extent", cmd)
            idx = cmd.index("-extent")
            self.assertEqual(cmd[idx + 1], "264x236")
            self.assertIn("v2;stage=336,80,288,260", cmd)

    def test_nrv_state_active_is_light_and_all_companion_refs_exist(self) -> None:
        import re
        import nrv_state

        with tempfile.TemporaryDirectory() as td:
            active_f = Path(td) / "active"
            for name, expected in (
                ("NeoRetro Light", True),
                ("NeoRetro-Light", True),
                ("NeoRetro Dark", False),
                ("NeoRetro-Dark", False),
                ("Some Other Theme", False),
            ):
                active_f.write_text(name + "\n", encoding="utf-8")
                self.assertEqual(nrv_state.active_is_light(active_f), expected, name)

        for py_path in sorted((REPO_ROOT / "companion").glob("*.py")):
            txt = py_path.read_text(encoding="utf-8")
            for attr in sorted(set(re.findall(r"nrv_state\.([A-Za-z0-9_]+)", txt))):
                self.assertTrue(
                    hasattr(nrv_state, attr),
                    f"{py_path.name} references missing nrv_state.{attr}",
                )


if __name__ == "__main__":
    unittest.main()
