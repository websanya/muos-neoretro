#!/usr/bin/env python3
"""Unit tests for companion/bulk_game_framer.py: centering, v1 -> v2 re-framing, and the
issue #10 regression (NRV_Card chunks written by ImageMagick AFTER IDAT must be detected)."""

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


def _make_png_with_tag(
    tag_value: str | None = None, size: tuple[int, int] = (2, 2), color_type: int = 2
) -> bytes:
    def chunk(ctype: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", size[0], size[1], 8, color_type, 0, 0, 0)
    raw = zlib.compress(b"\x00\x10\x20\x30\x10\x20\x30\x00\x10\x20\x30\x10\x20\x30")
    out = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
    if tag_value is not None:
        out += chunk(b"tEXt", b"NRV_Card\x00" + tag_value.encode("utf-8"))
    out += chunk(b"IDAT", raw) + chunk(b"IEND", b"")
    return out


def _chunk(ctype: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)


def _make_png_with_tag_after_idat(
    tag_value: str = "", kind: bytes = b"tEXt", ztxt_payload: bytes | None = None
) -> bytes:
    """PNG laid out like ImageMagick writes it: the NRV_Card text chunk AFTER IDAT."""
    ihdr = struct.pack(">IIBBBBB", 2, 2, 8, 2, 0, 0, 0)
    raw = zlib.compress(b"\x00\x10\x20\x30\x10\x20\x30\x00\x10\x20\x30\x10\x20\x30")
    if kind == b"zTXt":
        if ztxt_payload is None:
            # PNG-spec zTXt: keyword, NUL, compression method 0 (deflate), zlib stream.
            ztxt_payload = b"NRV_Card\x00\x00" + zlib.compress(tag_value.encode("utf-8"))
        payload = ztxt_payload
    else:
        payload = b"NRV_Card\x00" + tag_value.encode("utf-8")
    out = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
    out += _chunk(b"IDAT", raw)
    out += _chunk(kind, payload)
    out += _chunk(b"IEND", b"")
    return out


class BulkGameFramerTest(unittest.TestCase):
    def setUp(self) -> None:
        bgf._FRAMED_CACHE.clear()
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

    # --- issue #10 regression: ImageMagick writes -set text chunks AFTER IDAT ---

    def _templates_640x480(self, root: Path) -> None:
        tdir = root / "templates" / "640x480"
        tdir.mkdir(parents=True, exist_ok=True)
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
                    "themes": {
                        "dark": {"ink": "#FFFFFF", "muted": "#AAAAAA"},
                        "light": {"ink": "#241D2E", "muted": "#6E63A6"},
                    },
                }
            ),
            encoding="utf-8",
        )

    def test_read_nrv_tag_finds_text_and_ztxt_after_idat(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            t = root / "after_idat_tex.png"
            t.write_bytes(_make_png_with_tag_after_idat("v2;stage=336,80,288,260"))
            self.assertEqual(bgf.read_nrv_tag(t), "v2;stage=336,80,288,260")

            z = root / "after_idat_ztxt.png"
            z.write_bytes(_make_png_with_tag_after_idat("v2;stage=336,80,288,260", kind=b"zTXt"))
            self.assertEqual(bgf.read_nrv_tag(z), "v2;stage=336,80,288,260")

    def test_needs_framing_after_idat_v1_v2_with_and_without_backup(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            p_v1 = root / "v1.png"
            p_v1.write_bytes(_make_png_with_tag_after_idat("v1;stage=10,10,200,200"))
            p_v2 = root / "p_v2.png"
            p_v2.write_bytes(_make_png_with_tag_after_idat("v2;stage=336,80,288,260"))
            bk_raw = root / "bk_raw.png"
            bk_raw.write_bytes(_make_png_with_tag(None))
            bk_framed = root / "bk_framed.png"
            bk_framed.write_bytes(_make_png_with_tag_after_idat("v2;stage=336,80,288,260"))
            missing = root / "missing.png"

            # v2 after-IDAT cards never need re-framing, with or without a backup.
            self.assertFalse(bgf.needs_framing(p_v2, bk_raw))
            self.assertFalse(bgf.needs_framing(p_v2, missing))
            # v1 after-IDAT cards upgrade only from a true raw backup.
            self.assertFalse(bgf.needs_framing(p_v1, missing))
            self.assertFalse(bgf.needs_framing(p_v1, bk_framed))
            self.assertTrue(bgf.needs_framing(p_v1, bk_raw))

    def test_frame_one_refuses_framed_input_and_injects_tag_after_ihdr(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._templates_640x480(root)
            captured: list[list[str]] = []

            def fake_run(cmd: list[str], **kwargs: object) -> None:
                captured.append(cmd)
                # Simulate an ImageMagick build writing the -set chunk AFTER IDAT.
                Path(cmd[-1].removeprefix("png:")).write_bytes(
                    _make_png_with_tag_after_idat("v2;stage=336,80,288,260")
                )

            raw = root / "raw.png"
            raw.write_bytes(_make_png_with_tag(None))
            framed = root / "framed.png"
            framed.write_bytes(_make_png_with_tag_after_idat("v2;stage=336,80,288,260"))
            out = root / "out.png"

            with mock.patch.object(bgf, "TPL_ROOT", root / "templates"), mock.patch.object(
                bgf.subprocess, "run", side_effect=fake_run
            ):
                # 1) An already-framed input is refused without invoking magick.
                self.assertFalse(
                    bgf.frame_one(framed, "NEC PC Engine", "dark", "640x480", root / "out_framed.png")
                )
                self.assertEqual(captured, [])
                self.assertFalse((root / "out_framed.png").exists())

                # 2) A raw input is framed and the tag lands right after IHDR.
                self.assertTrue(bgf.frame_one(raw, "NEC PC Engine", "dark", "640x480", out))

            self.assertEqual(len(captured), 1)
            data = out.read_bytes()
            order: list[bytes] = []
            pos = 8
            while pos + 8 <= len(data):
                length, ctype = struct.unpack(">I4s", data[pos : pos + 8])
                order.append(ctype)
                pos += 12 + length
            self.assertEqual(order[:2], [b"IHDR", b"tEXt"])
            self.assertEqual(order[-1], b"IEND")
            self.assertEqual(bgf.read_nrv_tag(out), "v2;stage=336,80,288,260")

    def test_main_backup_guard_never_copies_framed_and_skips_framed_backup(self) -> None:
        import contextlib
        import io

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cat = root / "catalogue"
            sysd = cat / "TestSys"
            box = sysd / "box"
            box.mkdir(parents=True)
            bk_sys = root / "backup" / "TestSys"
            bk_sys.mkdir(parents=True)
            self._templates_640x480(root)

            framed_png = _make_png_with_tag_after_idat("v2;stage=336,80,288,260")
            raw_png = _make_png_with_tag(None)

            # Framed card with NO backup: must never be copied into the backup dir.
            (box / "framed.png").write_bytes(framed_png)
            # Raw cover whose backup was corrupted by rc7 (backup already framed).
            (box / "raw.png").write_bytes(raw_png)
            (bk_sys / "raw.png").write_bytes(framed_png)
            # Plain raw cover, no backup: the happy path must still frame.
            (box / "raw2.png").write_bytes(raw_png)

            captured: list[list[str]] = []

            def fake_run(cmd: list[str], **kwargs: object) -> None:
                captured.append(cmd)
                Path(cmd[-1].removeprefix("png:")).write_bytes(
                    _make_png_with_tag_after_idat("v2;stage=336,80,288,260")
                )

            buf = io.StringIO()
            with mock.patch.object(bgf, "CAT_ROOT", cat), mock.patch.object(
                bgf, "BACKUP_ROOT", root / "backup"
            ), mock.patch.object(bgf, "TPL_ROOT", root / "templates"), mock.patch.object(
                bgf.subprocess, "run", side_effect=fake_run
            ), mock.patch.object(
                bgf.nrv_state, "active_is_light", return_value=False
            ), mock.patch.object(
                bgf.nrv_state, "inhibit_idle_sleep", side_effect=lambda: contextlib.nullcontext()
            ), mock.patch.object(
                sys, "argv", ["bulk_game_framer.py", "--system", "TestSys"]
            ), mock.patch.object(
                bgf, "SCREEN_W", root / "screen_w"
            ), mock.patch.object(
                bgf, "SCREEN_H", root / "screen_h"
            ):
                with contextlib.redirect_stdout(buf):
                    bgf.main()

            stdout = buf.getvalue()
            # 1) The already-framed card never reached the backup dir.
            self.assertFalse((bk_sys / "framed.png").exists())
            # 2) The corrupted (already-framed) backup was skipped: no magick, box art untouched.
            self.assertEqual((box / "raw.png").read_bytes(), raw_png)
            self.assertEqual((bk_sys / "raw.png").read_bytes(), framed_png)
            self.assertIn("Skip raw.png", stdout)
            # 3) The happy path still framed raw2.png from its fresh raw backup.
            self.assertEqual((bk_sys / "raw2.png").read_bytes(), raw_png)
            self.assertEqual(bgf.read_nrv_tag(box / "raw2.png"), "v2;stage=336,80,288,260")
            self.assertEqual(len(captured), 2)  # dark + light for raw2.png only

    def test_read_png_text_ztxt_size_cap_and_corruption(self) -> None:
        """The 65536-byte decompressed cap: at-cap zTXt reads, oversized/corrupt ignored."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            at_cap = root / "at_cap.png"
            at_cap.write_bytes(_make_png_with_tag_after_idat("x" * 65536, kind=b"zTXt"))
            self.assertEqual(bgf.read_nrv_tag(at_cap), "x" * 65536)

            over_cap = root / "over_cap.png"
            over_cap.write_bytes(_make_png_with_tag_after_idat("x" * 65537, kind=b"zTXt"))
            self.assertIsNone(bgf.read_nrv_tag(over_cap))

            corrupt = root / "corrupt.png"
            corrupt.write_bytes(
                _make_png_with_tag_after_idat(
                    "", kind=b"zTXt", ztxt_payload=b"NRV_Card\x00\x00\xde\xad\xbe\xef"
                )
            )
            self.assertIsNone(bgf.read_nrv_tag(corrupt))

            # Truncated zlib stream (missing adler32 trailer / EOF) must be rejected.
            truncated = root / "truncated.png"
            full_zlib = zlib.compress(b"v2;stage=336,80,288,260")
            truncated.write_bytes(
                _make_png_with_tag_after_idat(
                    "", kind=b"zTXt", ztxt_payload=b"NRV_Card\x00\x00" + full_zlib[:-5]
                )
            )
            self.assertIsNone(bgf.read_nrv_tag(truncated))

    def test_is_fullscreen_vitrine_card_structural_probe(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._templates_640x480(root)
            canvas_rgba = root / "canvas_rgba.png"
            canvas_rgba.write_bytes(_make_png_with_tag(None, size=(640, 480), color_type=6))
            canvas_rgb = root / "canvas_rgb.png"
            canvas_rgb.write_bytes(_make_png_with_tag(None, size=(640, 480), color_type=2))
            small = root / "small.png"
            small.write_bytes(_make_png_with_tag(None, size=(100, 100), color_type=6))

            calls: list[list[str]] = []
            # Format: hdr_a hdr_sd hr hg hb left_a
            # Default: flat opaque NeoRetro Dark hdr_bg (#2D264C = 45,38,76) + transparent left
            reply = [b"1.0 0.001 45 38 76 0.004\n"]

            def fake_check_output(cmd: list[str], **kwargs: object) -> bytes:
                calls.append(cmd)
                return reply[0]

            with mock.patch.object(bgf, "TPL_ROOT", root / "templates"), mock.patch.object(
                bgf.subprocess, "check_output", side_effect=fake_check_output
            ):
                # 1) NeoRetro RGBA card matches (left transparent + flat Dark hdr_bg rect).
                self.assertTrue(bgf.is_fullscreen_vitrine_card(canvas_rgba))
                # 2) Opaque RGB 640x480 and 100x100 are filtered out without spawning magick.
                self.assertFalse(bgf.is_fullscreen_vitrine_card(canvas_rgb))
                self.assertFalse(bgf.is_fullscreen_vitrine_card(small))
                # 3) Raw Scrappy 640x480 RGBA cover with transparent left + pure white art must NOT match.
                reply[0] = b"1.0 0.000 255 255 255 0.000\n"
                self.assertFalse(bgf.is_fullscreen_vitrine_card(canvas_rgba))
                # 4) Noisy/high-stddev artwork that averages to Dark hdr_bg must NOT match.
                reply[0] = b"1.0 0.120 45 38 76 0.000\n"
                self.assertFalse(bgf.is_fullscreen_vitrine_card(canvas_rgba))
                # 5) Opaque left strip also returns False.
                reply[0] = b"1.0 0.001 45 38 76 0.500\n"
                self.assertFalse(bgf.is_fullscreen_vitrine_card(canvas_rgba))
            with mock.patch.object(bgf, "TPL_ROOT", root / "templates"), mock.patch.object(
                bgf.subprocess, "check_output", side_effect=OSError("boom")
            ):
                self.assertFalse(bgf.is_fullscreen_vitrine_card(canvas_rgba))

            self.assertEqual(len(calls), 4)  # RGB 640x480 and 100x100 never spawned magick
            self.assertIn("png:-", calls[0])  # stdin avoids ImageMagick '[!]' filename parsing
            crops = [calls[0][i + 1] for i, tok in enumerate(calls[0]) if tok == "-crop"]
            self.assertEqual(crops[-1], "213x288+32+96")

    def test_needs_framing_structural_vitrine_without_raw_backup_and_lazy_bk(self) -> None:
        """Untagged NeoRetro card needs raw backup; plain raw cover never probes backup."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._templates_640x480(root)
            vitrine = root / "vitrine.png"
            vitrine.write_bytes(_make_png_with_tag(None, size=(640, 480), color_type=6))
            raw_small = root / "raw_small.png"
            raw_small.write_bytes(_make_png_with_tag(None, size=(200, 200), color_type=2))
            raw_bk = root / "raw_bk.png"
            raw_bk.write_bytes(_make_png_with_tag(None, size=(640, 480), color_type=6))
            v1 = root / "v1.png"
            v1.write_bytes(_make_png_with_tag_after_idat("v1;stage=336,80,288,260"))
            missing = root / "missing.png"

            # Plain raw_small cover must NOT probe raw_bk at all (0 check_output calls).
            with mock.patch.object(bgf, "TPL_ROOT", root / "templates"), mock.patch.object(
                bgf.subprocess, "check_output"
            ) as mprobe:
                self.assertTrue(bgf.needs_framing(raw_small, raw_bk))
                mprobe.assert_not_called()

            # Flat opaque NeoRetro Light hdr_bg (#EAE2D3 = 234,226,211) + transparent left.
            with mock.patch.object(bgf, "TPL_ROOT", root / "templates"), mock.patch.object(
                bgf.subprocess, "check_output", return_value=b"1.0 0.001 234 226 211 0.0\n"
            ):
                self.assertFalse(bgf.needs_framing(vitrine, missing))
                self.assertFalse(bgf.needs_framing(v1, vitrine))
            bgf._FRAMED_CACHE.clear()
            raw_bk_rgb = root / "raw_bk_rgb.png"
            raw_bk_rgb.write_bytes(_make_png_with_tag(None, size=(200, 200), color_type=2))
            with mock.patch.object(bgf, "TPL_ROOT", root / "templates"), mock.patch.object(
                bgf.subprocess, "check_output", return_value=b"1.0 0.001 234 226 211 0.0\n"
            ):
                self.assertTrue(bgf.needs_framing(vitrine, raw_bk_rgb))

    def test_frame_one_cleans_up_temp_file_when_inject_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._templates_640x480(root)
            raw = root / "raw.png"
            raw.write_bytes(_make_png_with_tag(None))
            out_dir = root / "out"
            out_dir.mkdir()
            out = out_dir / "game.png"

            def fake_run(cmd: list[str], **kwargs: object) -> None:
                Path(cmd[-1].removeprefix("png:")).write_bytes(_make_png_with_tag(None))

            with mock.patch.object(bgf, "TPL_ROOT", root / "templates"), mock.patch.object(
                bgf.subprocess, "run", side_effect=fake_run
            ), mock.patch.object(
                bgf.nrv_state, "inject_png_text", side_effect=struct.error("malformed")
            ):
                self.assertFalse(bgf.frame_one(raw, "Atari Lynx", "light", "640x480", out))

            self.assertFalse(out.exists())
            self.assertEqual(list(out_dir.glob(".nrvg_*")), [])

    def test_main_copy_guard_blocks_framed_card_even_if_listed(self) -> None:
        """Defense in depth: even if an already-framed card reaches the worklist
        (e.g. its backup raced away after listing), main() must never copy it into
        the backup dir and must never invoke magick on it."""
        import contextlib
        import io

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cat = root / "catalogue"
            box = cat / "TestSys" / "box"
            box.mkdir(parents=True)
            bk_sys = root / "backup" / "TestSys"
            bk_sys.mkdir(parents=True)
            (box / "framed.png").write_bytes(
                _make_png_with_tag_after_idat("v2;stage=336,80,288,260")
            )

            buf = io.StringIO()
            with mock.patch.object(bgf, "CAT_ROOT", cat), mock.patch.object(
                bgf, "BACKUP_ROOT", root / "backup"
            ), mock.patch.object(
                bgf, "needs_framing", return_value=True
            ), mock.patch.object(bgf.subprocess, "run") as mrun, mock.patch.object(
                bgf.nrv_state, "active_is_light", return_value=False
            ), mock.patch.object(
                bgf.nrv_state, "inhibit_idle_sleep", side_effect=lambda: contextlib.nullcontext()
            ), mock.patch.object(
                sys, "argv", ["bulk_game_framer.py", "--system", "TestSys"]
            ):
                with contextlib.redirect_stdout(buf):
                    bgf.main()

            self.assertFalse((bk_sys / "framed.png").exists())
            mrun.assert_not_called()
            self.assertIn("Skip framed.png", buf.getvalue())

    def test_main_frame_all_frames_multiple_systems_and_is_idempotent(self) -> None:
        import contextlib
        import io

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cat = root / "catalogue"
            for sname, fname in (("NEC PC Engine", "Blazing Lazers.png"), ("NEC PC Engine CD", "Ys.png")):
                box = cat / sname / "box"
                box.mkdir(parents=True)
                (box / fname).write_bytes(_make_png_with_tag(None))
            self._templates_640x480(root)

            calls: list[list[str]] = []

            def fake_run(cmd: list[str], **kwargs: object) -> None:
                calls.append(cmd)
                Path(cmd[-1].removeprefix("png:")).write_bytes(
                    _make_png_with_tag_after_idat("v2;stage=336,80,288,260")
                )

            def run_args(*argv: str) -> tuple[str, mock.MagicMock]:
                buf = io.StringIO()
                bgf._FRAMED_CACHE.clear()
                inhibit_mock = mock.MagicMock(side_effect=lambda: contextlib.nullcontext())
                with (
                    mock.patch.object(bgf, "CAT_ROOT", cat),
                    mock.patch.object(bgf, "BACKUP_ROOT", root / "backup"),
                    mock.patch.object(bgf, "TPL_ROOT", root / "templates"),
                    mock.patch.object(bgf.subprocess, "run", side_effect=fake_run),
                    mock.patch.object(bgf.nrv_state, "active_is_light", return_value=False),
                    mock.patch.object(bgf.nrv_state, "inhibit_idle_sleep", inhibit_mock),
                    mock.patch.object(sys, "argv", ["bulk_game_framer.py", *argv]),
                    mock.patch.object(bgf, "SCREEN_W", root / "screen_w"),
                    mock.patch.object(bgf, "SCREEN_H", root / "screen_h"),
                    contextlib.redirect_stdout(buf),
                ):
                    bgf.main()
                return buf.getvalue(), inhibit_mock

            out1, inh1 = run_args("--all")
            self.assertIn("across 2 systems", out1)
            self.assertEqual(len(calls), 4)  # 2 systems * (dark + light)
            inh1.assert_called_once()  # Single sleep inhibit across all systems
            list_out, _ = run_args("--list")
            self.assertEqual(list_out.strip(), "")

            # Second --all run must be a no-op with 0 magick calls.
            out2, inh2 = run_args("--all")
            self.assertIn("no unframed covers", out2)
            self.assertEqual(len(calls), 4)
            inh2.assert_not_called()

    def test_frame_boxart_task_numbers_options_and_prepends_frame_all(self) -> None:
        import subprocess as sp

        task_sh = REPO_ROOT / "companion/scripts/tasks/NeoRetro - Frame System Boxart.sh"
        pager_sh = REPO_ROOT / "companion/prompt_pager.sh"
        src = task_sh.read_text(encoding="utf-8")
        self.assertIn("neoretro_format_frame_list", src)
        self.assertIn("neoretro_parse_frame_pick", src)
        self.assertIn("--all", src)

        # Verify sh -n and execute the ACTUAL functions from prompt_pager.sh (no copied awk/sed!).
        for p in (task_sh, pager_sh):
            res_syn = sp.run(["sh", "-n", str(p)], capture_output=True, text=True)
            self.assertEqual(res_syn.returncode, 0, res_syn.stderr)

        driver = f"""
set -eu
. "{pager_sh}"
LIST=$(printf 'NEC PC Engine|28\\nNEC PC Engine CD|8\\n3DO (USA) v1.0|5\\n1. Weird (99)|3\\nA%%sB|2\\n' | neoretro_format_frame_list)
printf '%s\\n' "$LIST"
SINGLE=$(printf 'Atari Lynx|12\\n' | neoretro_format_frame_list)
printf '%s\\n' "$SINGLE"
# Simulate selecting item 2 via real neoretro_prompt_page() + neoretro_parse_frame_pick()
TASK_PROMPT() {{
    _opts="$5"
    # Page 1 has: Frame All Systems (46) | 1. NEC PC Engine (28) | Next | Cancel
    # Page 2 has: 2. NEC PC Engine CD (8) | 3. 3DO (USA) v1.0 (5) | Next | Cancel
    case "$1" in
        *_p1) printf '%s' "Next" ;;
        *_p2) printf '%s' "2. NEC PC Engine CD (8)" ;;
        *) printf '%s' "Cancel" ;;
    esac
}}
neoretro_prompt_page "nrv_f_sys" "Select System" "Choose:" "$LIST" "Cancel"
printf '%s\\n' "$(neoretro_parse_frame_pick "$NRV_PROMPT_PICK")"
printf '%s\\n' "$(neoretro_parse_frame_pick "3. 3DO (USA) v1.0 (5)")"
printf '%s\\n' "$(neoretro_parse_frame_pick "4. 1. Weird (99) (3)")"
printf '%s\\n' "$(neoretro_parse_frame_pick "5. A%sB (2)")"
"""
        res = sp.run(["sh", "-c", driver], check=True, capture_output=True, text=True)
        lines = res.stdout.strip().splitlines()
        self.assertEqual(
            lines[0],
            "Frame All Systems (46)|1. NEC PC Engine (28)|2. NEC PC Engine CD (8)|3. 3DO (USA) v1.0 (5)|4. 1. Weird (99) (3)|5. A%sB (2)",
        )
        self.assertEqual(lines[1], "1. Atari Lynx (12)")
        self.assertEqual(lines[2], "NEC PC Engine CD")
        self.assertEqual(lines[3], "3DO (USA) v1.0")
        self.assertEqual(lines[4], "1. Weird (99)")
        self.assertEqual(lines[5], "A%sB")


if __name__ == "__main__":
    unittest.main()
