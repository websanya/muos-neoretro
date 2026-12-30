#!/usr/bin/env python3
"""Unit tests for companion/bulk_game_framer.py: centering, v1 -> v2 re-framing, and the
issue #10 regression (NRV_Card chunks written by ImageMagick AFTER IDAT must be detected)."""

from __future__ import annotations

import json
import struct
import subprocess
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
    tag_value: str | None = None,
    size: tuple[int, int] = (2, 2),
    color_type: int = 2,
    corner_alpha: int = 0,
) -> bytes:
    def chunk(ctype: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + ctype + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", size[0], size[1], 8, color_type, 0, 0, 0)
    if color_type == 6:
        row0 = b"\x00" + (bytes([16, 32, 48, corner_alpha]) * size[0])
        raw = zlib.compress(row0)
    else:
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
    @unittest.skipUnless(sys.platform.startswith(("linux", "darwin")), "requires POSIX file limits")
    def test_interrupted_legacy_theme_switch_keeps_active_art(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cover = root / "GB/box/game.png"
            light = root / "GB/box_light/game.png"
            for path in (cover, light):
                path.parent.mkdir(parents=True)
            (root / "GB/box_dark").mkdir()
            cover.write_bytes(_make_png_with_tag("v3;dark"))
            light.write_bytes(_make_png_with_tag("v3;light"))
            script = """
import errno, resource, signal, sys
from pathlib import Path
import nrv_state
root = Path(sys.argv[1])
signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
resource.setrlimit(resource.RLIMIT_FSIZE, (24, 24))
try:
    nrv_state.sync_generated_art(root, root / "backup", "light")
except OSError as exc:
    if exc.errno != errno.EFBIG:
        raise
else:
    raise AssertionError("Cover write unexpectedly succeeded")
"""
            subprocess.run([sys.executable, "-B", "-c", script, str(root)], cwd=REPO_ROOT / "companion",
                           capture_output=True, check=True, timeout=15)
            self.assertEqual(cover.read_bytes(), _make_png_with_tag("v3;dark"))

    def test_missing_portmaster_case_alias_does_not_break_install(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cat = root / "catalogue"
            src = root / "source.png"
            src.write_bytes(_make_png_with_tag())
            first = cat / "Folder/box/PORTS.png"
            alias = first.with_name("Ports.png")
            install = bgf.nrv_state.install_generated_art
            self.assertTrue(install(src, first, cat, root / "backup"))
            self.assertEqual(install(src, alias, cat, root / "backup"), alias.exists())
            self.assertEqual(first.read_bytes(), src.read_bytes())

    def test_failed_install_keeps_original_retryable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cat = root / "catalogue"
            src = root / "source.png"
            src.write_bytes(_make_png_with_tag("framed"))
            dst = cat / "Folder/box/GB.png"
            dst.parent.mkdir(parents=True)
            dst.write_bytes(_make_png_with_tag())
            state = bgf.nrv_state
            replace = state.os.replace

            def fail_destination(temp: str, dest: Path) -> None:
                if dest == dst:
                    raise OSError("Interrupted replacement")
                replace(temp, dest)

            with mock.patch.object(state.os, "replace", side_effect=fail_destination), self.assertRaises(OSError):
                state.install_generated_art(src, dst, cat, root / "backup")
            self.assertEqual(dst.read_bytes(), _make_png_with_tag())
            self.assertTrue(state.install_generated_art(src, dst, cat, root / "backup"))
            self.assertEqual(dst.read_bytes(), src.read_bytes())

    @unittest.skipUnless(sys.platform.startswith(("linux", "darwin")), "requires POSIX file limits")
    def test_interrupted_game_backup_never_publishes_a_partial_original(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cover = root / "catalogue/GB/box/game.png"
            cover.parent.mkdir(parents=True)
            cover.write_bytes(_make_png_with_tag())
            # A subprocess keeps the file-size limit away from the test runner.
            script = """
import errno, resource, signal, sys
from pathlib import Path
import bulk_game_framer as framer
root = Path(sys.argv[1])
framer.CAT_ROOT = root / "catalogue"
framer.BACKUP_ROOT = root / "backup/game-box"
signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
resource.setrlimit(resource.RLIMIT_FSIZE, (24, 24))
try:
    framer.frame_system("GB", "640x480", False)
except OSError as exc:
    if exc.errno != errno.EFBIG:
        raise
else:
    raise AssertionError("Backup write unexpectedly succeeded")
"""
            subprocess.run([sys.executable, "-B", "-c", script, str(root)], cwd=REPO_ROOT / "companion",
                           capture_output=True, check=True, timeout=15)
            self.assertFalse((root / "backup/game-box/GB/game.png").exists())
            self.assertEqual(cover.read_bytes(), _make_png_with_tag())

    def test_interrupted_journal_write_does_not_block_recovery(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "backup" / bgf.nrv_state.GENERATED_ART_NAME
            folder.mkdir(parents=True)
            scratch = folder / ("." + "a" * 64 + ".json.5hj_7tp9")
            scratch.write_bytes(b"{")
            bgf.nrv_state.cleanup_generated_art(root / "catalogue", root / "backup")
            self.assertTrue(scratch.exists())
            (folder / ("a" * 64 + ".json")).write_bytes(b"{")
            with self.assertRaises(OSError):
                bgf.nrv_state.cleanup_generated_art(root / "catalogue", root / "backup")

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
            v3 = root / "v3.png"
            v3.write_bytes(_make_png_with_tag("v3;stage=8,39,282,248"))
            bk.write_bytes(_make_png_with_tag(None))

            self.assertTrue(bgf.needs_framing(raw, missing_bk))
            self.assertTrue(bgf.needs_framing(v1, bk))
            self.assertTrue(bgf.needs_framing(v2, bk))
            self.assertFalse(bgf.needs_framing(v1, missing_bk))
            self.assertFalse(bgf.needs_framing(v2, missing_bk))
            self.assertFalse(bgf.needs_framing(v3, bk))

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
                        "card_version": "v3",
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
            self.assertIn("v3;stage=336,80,288,260", cmd)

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
                    "card_version": "v3",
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

            # v3 after-IDAT cards never need re-framing, with or without a backup.
            p_v3 = root / "p_v3.png"
            p_v3.write_bytes(_make_png_with_tag_after_idat("v3;stage=8,39,282,248"))
            self.assertFalse(bgf.needs_framing(p_v3, bk_raw))
            self.assertFalse(bgf.needs_framing(p_v3, missing))
            # v1 and v2 after-IDAT cards upgrade only from a true raw backup.
            self.assertFalse(bgf.needs_framing(p_v2, missing))
            self.assertFalse(bgf.needs_framing(p_v2, bk_framed))
            self.assertTrue(bgf.needs_framing(p_v2, bk_raw))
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
            self.assertEqual(bgf.read_nrv_tag(out), "v3;stage=336,80,288,260")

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
            self.assertEqual(bgf.read_nrv_tag(box / "raw2.png"), "v3;stage=336,80,288,260")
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
            canvas_opaque = root / "canvas_opaque.png"
            canvas_opaque.write_bytes(_make_png_with_tag(None, size=(640, 480), color_type=6, corner_alpha=255))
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
                # 2) Opaque RGB 640x480, opaque-corner RGBA 640x480, and 100x100 are filtered out without spawning magick.
                self.assertFalse(bgf.is_fullscreen_vitrine_card(canvas_rgb))
                self.assertFalse(bgf.is_fullscreen_vitrine_card(canvas_opaque))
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

        task_sh = REPO_ROOT / "companion/scripts/tasks/1. NeoRetro - Setup & Menu.sh"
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

    def test_list_systems_to_frame_is_pure_stdlib_zero_magick(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cat = root / "cat"
            bk = root / "bk"
            gba_box = cat / "Nintendo Game Boy Advance" / "box"
            gba_box.mkdir(parents=True)
            bk.mkdir(parents=True)

            # Raw 640x480 RGBA cover with transparent corners (Scrappy/Artie style) -> counted, 0 magick calls
            (gba_box / "raw_640.png").write_bytes(
                _make_png_with_tag(None, size=(640, 480), color_type=6, corner_alpha=0)
            )
            # Tagged v3 card -> skipped
            (gba_box / "tagged_v3.png").write_bytes(
                _make_png_with_tag("v3;stage=8,48,281,203", size=(300, 372), color_type=6, corner_alpha=0)
            )
            # Untagged 300x372 RGBA with transparent corners -> classified v3, skipped
            (gba_box / "untagged_v3.png").write_bytes(
                _make_png_with_tag(None, size=(300, 372), color_type=6, corner_alpha=0)
            )
            # Legacy v2 without backup -> legacy_unbacked, skipped
            (gba_box / "legacy_unbacked.png").write_bytes(
                _make_png_with_tag("v2;stage=332,91,287,262", size=(640, 480), color_type=6, corner_alpha=0)
            )
            # Legacy v2 with raw backup -> legacy_migratable, counted
            (gba_box / "legacy_backed.png").write_bytes(
                _make_png_with_tag("v2;stage=332,91,287,262", size=(640, 480), color_type=6, corner_alpha=0)
            )
            bk_gba = bk / "Nintendo Game Boy Advance"
            bk_gba.mkdir(parents=True)
            (bk_gba / "legacy_backed.png").write_bytes(
                _make_png_with_tag(None, size=(200, 200), color_type=2)
            )

            with mock.patch.object(bgf, "CAT_ROOT", cat), mock.patch.object(
                bgf, "BACKUP_ROOT", bk
            ), mock.patch.object(bgf.subprocess, "check_output") as m_magick:
                res = bgf.list_systems_to_frame()
                m_magick.assert_not_called()

            self.assertEqual(res, [("Nintendo Game Boy Advance", 2)])

    # --- right-half crop pass: legacy 640x480 / LEGACY_CANVASES -> v3 right-pane cards ---

    def test_is_right_half_bbox_and_parse_trim_bbox(self) -> None:
        # Right-half art on a 640x480 legacy canvas: strictly right of the midline.
        self.assertTrue(bgf.is_right_half_bbox(640, 480, 310, 390, 324, 47))
        # Full-width legacy art must never match (starts left of 45% and is too wide).
        self.assertFalse(bgf.is_right_half_bbox(640, 480, 480, 480, 160, 0))
        self.assertFalse(bgf.is_right_half_bbox(640, 480, 522, 480, 118, 0))
        # Strict boundary behaviour of the four inequalities.
        self.assertTrue(bgf.is_right_half_bbox(640, 480, 358, 300, 288, 200))   # bw max, bx min
        self.assertFalse(bgf.is_right_half_bbox(640, 480, 359, 300, 288, 200))  # bw > 56%
        self.assertFalse(bgf.is_right_half_bbox(640, 480, 300, 191, 300, 200))  # bh < 40%
        self.assertFalse(bgf.is_right_half_bbox(640, 480, 300, 300, 287, 200))  # bx < 45%
        self.assertTrue(bgf.is_right_half_bbox(640, 480, 256, 300, 288, 200))   # bx+bw == 85%
        self.assertFalse(bgf.is_right_half_bbox(640, 480, 255, 300, 288, 200))  # bx+bw < 85%
        # Standard and ImageMagick 7 double-plus '%@' geometries.
        self.assertEqual(bgf.parse_trim_bbox("310x390+324+47"), (310, 390, 324, 47))
        self.assertEqual(bgf.parse_trim_bbox("310x390++324++47"), (310, 390, 324, 47))
        self.assertEqual(bgf.parse_trim_bbox("480x480+160+0"), (480, 480, 160, 0))
        self.assertIsNone(bgf.parse_trim_bbox("garbage"))
        self.assertIsNone(bgf.parse_trim_bbox("310x390"))

    def test_crop_right_half_cards_backup_crop_siblings_and_checked_cache(self) -> None:
        import contextlib
        import io
        import os

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cat = root / "cat"
            bk = root / "bk"
            sysd = cat / "TestSys"
            box = sysd / "box"
            box_dark = sysd / "box_dark"
            box_light = sysd / "box_light"
            for d in (box, box_dark, box_light):
                d.mkdir(parents=True)

            rh_bytes = _make_png_with_tag(None, size=(640, 480), color_type=6, corner_alpha=0)
            wide_bytes = _make_png_with_tag(None, size=(640, 480), color_type=6, corner_alpha=8)
            v2_rh_bytes = _make_png_with_tag(
                "v2;stage=332,91,287,262", size=(640, 480), color_type=6, corner_alpha=0
            )
            (box / "rh [!].png").write_bytes(rh_bytes)
            (box / "wide.png").write_bytes(wide_bytes)
            (box / "old_v2.png").write_bytes(v2_rh_bytes)
            (box / "kept_bk.png").write_bytes(rh_bytes)
            (box_dark / "rh [!].png").write_bytes(rh_bytes)
            (box_light / "rh [!].png").write_bytes(rh_bytes)
            # A pre-existing VALID raw backup must never be overwritten by the crop pass.
            sentinel_bk = _make_png_with_tag(None, size=(64, 64), color_type=2)
            (bk / "TestSys").mkdir(parents=True)
            (bk / "TestSys" / "kept_bk.png").write_bytes(sentinel_bk)

            identify_calls: list[list[str]] = []
            crop_calls: list[list[str]] = []
            crop_inputs: list[bytes] = []

            def fake_run(cmd: list[str], **kwargs: object) -> mock.Mock:
                if len(cmd) > 1 and cmd[1] == "identify":
                    identify_calls.append(cmd)
                    lines = []
                    for arg in cmd[4:]:
                        target = Path(os.readlink(arg)).name
                        # IM7-on-muOS doubled plus for right-half art; full-width for wide.png
                        bbox = "480x480+160+0" if target == "wide.png" else "310x390++324++47"
                        lines.append(f"{Path(arg).name}|640x480|{bbox}")
                    return mock.Mock(returncode=0, stdout=("\n".join(lines) + "\n").encode(), stderr=b"")
                crop_calls.append(cmd)
                crop_inputs.append(kwargs["input"])
                # Crop output now flows over stdout ('png:-') — zero temp file paths.
                return mock.Mock(
                    returncode=0,
                    stdout=_make_png_with_tag(
                        "v3;cropped_from=640x480", size=(310, 390), color_type=6, corner_alpha=0
                    ),
                    stderr=b"",
                )

            buf = io.StringIO()
            with mock.patch.object(bgf, "CAT_ROOT", cat), mock.patch.object(
                bgf, "BACKUP_ROOT", bk
            ), mock.patch.object(bgf.subprocess, "run", side_effect=fake_run), contextlib.redirect_stdout(buf):
                cropped, checked_n, errors = bgf.crop_right_half_cards()

            self.assertEqual((cropped, checked_n, errors), (5, 1, 0))
            self.assertEqual(len(identify_calls), 1)  # 6 candidates -> a single batched probe
            self.assertEqual(len(crop_calls), 5)
            # Symlink batch: identify sees 000.png..005.png, never the '[!]' real names.
            id_names = {Path(a).name for a in identify_calls[0][4:]}
            self.assertEqual(id_names, {"000.png", "001.png", "002.png", "003.png", "004.png", "005.png"})
            self.assertIn("png:-", crop_calls[0])
            self.assertTrue(crop_inputs and all(data in (rh_bytes, v2_rh_bytes) for data in crop_inputs))
            # Cropped cards carry the v3 tag and the right-pane canvas.
            for rel in (
                "box/rh [!].png",
                "box/old_v2.png",
                "box/kept_bk.png",
                "box_dark/rh [!].png",
                "box_light/rh [!].png",
            ):
                card = sysd / rel
                self.assertEqual(bgf.nrv_state.read_png_dimensions(card), (310, 390))
                self.assertEqual(bgf.read_nrv_tag(card), "v3;cropped_from=640x480")
                self.assertEqual(bgf.nrv_state.classify_png_card(card), "v3")
            # Raw backups: box/ -> <sys>/<name>, siblings -> <sys>/<subdir>/<name>, once.
            self.assertEqual((bk / "TestSys" / "rh [!].png").read_bytes(), rh_bytes)
            self.assertEqual((bk / "TestSys" / "box_dark" / "rh [!].png").read_bytes(), rh_bytes)
            self.assertEqual((bk / "TestSys" / "box_light" / "rh [!].png").read_bytes(), rh_bytes)
            self.assertEqual((bk / "TestSys" / "kept_bk.png").read_bytes(), sentinel_bk)
            # wide.png untouched + recorded in the checked cache with its live stat.
            self.assertEqual((box / "wide.png").read_bytes(), wide_bytes)
            st_wide = (box / "wide.png").stat()
            cache_p = bk / bgf.RIGHT_HALF_CACHE_NAME
            checked = json.loads(cache_p.read_text(encoding="utf-8"))
            self.assertEqual(checked["TestSys/box/wide.png"], [st_wide.st_size, st_wide.st_mtime_ns])
            self.assertIn("Cropping right-half cards (TestSys)", buf.getvalue())

            # Second run: everything is v3-tagged or checked -> 0 magick calls, 0 work.
            n_id, n_crop = len(identify_calls), len(crop_calls)
            with mock.patch.object(bgf, "CAT_ROOT", cat), mock.patch.object(
                bgf, "BACKUP_ROOT", bk
            ), mock.patch.object(bgf.subprocess, "run", side_effect=fake_run):
                again = bgf.crop_right_half_cards()
            self.assertEqual(again, (0, 0, 0))
            self.assertEqual(len(identify_calls), n_id)
            self.assertEqual(len(crop_calls), n_crop)

            # An in-place mtime bump invalidates the checked entry -> wide.png re-probed.
            os.utime(box / "wide.png", ns=(st_wide.st_atime_ns + 1, st_wide.st_mtime_ns + 1_000_000))
            with mock.patch.object(bgf, "CAT_ROOT", cat), mock.patch.object(
                bgf, "BACKUP_ROOT", bk
            ), mock.patch.object(bgf.subprocess, "run", side_effect=fake_run):
                again2 = bgf.crop_right_half_cards()
            self.assertEqual(again2, (0, 1, 0))
            self.assertEqual(len(identify_calls), n_id + 1)

    def test_crop_right_half_cards_stdin_fallback_when_symlinks_fail(self) -> None:
        import os

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cat = root / "cat"
            bk = root / "bk"
            box = cat / "TestSys" / "box"
            box.mkdir(parents=True)
            rh_bytes = _make_png_with_tag(None, size=(640, 480), color_type=6, corner_alpha=0)
            (box / "rh [!].png").write_bytes(rh_bytes)

            calls: list[tuple[list[str], bytes | None]] = []

            def fake_run(cmd: list[str], **kwargs: object) -> mock.Mock:
                calls.append((cmd, kwargs.get("input")))
                if len(cmd) > 1 and cmd[1] == "identify":
                    return mock.Mock(returncode=0, stdout=b"640x480|310x390++324++47\n", stderr=b"")
                # Crop output now flows over stdout ('png:-') — zero temp file paths.
                return mock.Mock(
                    returncode=0,
                    stdout=_make_png_with_tag(
                        "v3;cropped_from=640x480", size=(310, 390), color_type=6, corner_alpha=0
                    ),
                    stderr=b"",
                )

            def failing_symlink(src: object, dst: object, **kw: object) -> None:
                raise OSError("symlinks refused")

            with mock.patch.object(bgf, "CAT_ROOT", cat), mock.patch.object(
                bgf, "BACKUP_ROOT", bk
            ), mock.patch.object(bgf.subprocess, "run", side_effect=fake_run), mock.patch.object(
                os, "symlink", side_effect=failing_symlink
            ):
                cropped, checked_n, errors = bgf.crop_right_half_cards()

            self.assertEqual((cropped, checked_n, errors), (1, 0, 0))
            # One per-file stdin identify ('png:-') with the raw bytes as input.
            id_calls = [(cmd, data) for cmd, data in calls if len(cmd) > 1 and cmd[1] == "identify"]
            self.assertEqual(len(id_calls), 1)
            self.assertEqual(id_calls[0][0], [bgf.MAGICK, "identify", "-format", "%wx%h|%@\n", "png:-"])
            self.assertEqual(id_calls[0][1], rh_bytes)
            self.assertEqual(bgf.read_nrv_tag(box / "rh [!].png"), "v3;cropped_from=640x480")

    # --- Opus review hardening: fail-closed crop pass (failed probes, TOCTOU, stdout PNG) ---

    def test_crop_right_half_failed_probe_counts_error_and_writes_no_cache(self) -> None:
        """HIGH #1: a failed probe (bbox None) increments errors and never touches the cache."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cat = root / "cat"
            bk = root / "bk"
            box = cat / "TestSys" / "box"
            box.mkdir(parents=True)
            rh_bytes = _make_png_with_tag(None, size=(640, 480), color_type=6, corner_alpha=0)
            (box / "cover.png").write_bytes(rh_bytes)

            def fake_probe(paths: list[Path]) -> dict[Path, tuple[int, int, int, int] | None]:
                return {p: None for p in paths}

            with mock.patch.object(bgf, "CAT_ROOT", cat), mock.patch.object(
                bgf, "BACKUP_ROOT", bk
            ), mock.patch.object(
                bgf, "_probe_trim_bboxes", side_effect=fake_probe
            ):
                cropped, checked_n, errors = bgf.crop_right_half_cards()

            self.assertEqual((cropped, checked_n, errors), (0, 0, 1))
            # A failed probe is never cached: right_half_checked.json must not exist.
            self.assertFalse((bk / bgf.RIGHT_HALF_CACHE_NAME).exists())
            self.assertEqual((box / "cover.png").read_bytes(), rh_bytes)

    def test_crop_one_right_half_dangling_symlink_backup_fails_closed(self) -> None:
        """HIGH #2: a symlinked backup path fails closed; p and the symlink stay untouched."""
        import os

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            p = root / "cover.png"
            rh_bytes = _make_png_with_tag(None, size=(640, 480), color_type=6, corner_alpha=0)
            p.write_bytes(rh_bytes)
            st = p.stat()
            bk = root / "bk.png"
            os.symlink(str(root / "missing.png"), bk)

            def exploding_run(cmd: list[str], **kwargs: object) -> mock.Mock:
                raise AssertionError("magick must not run on an unsafe backup path")

            with mock.patch.object(bgf.subprocess, "run", side_effect=exploding_run):
                ok = bgf._crop_one_right_half(
                    p, bk, 640, 480, 310, 390, 324, 47, st.st_size, st.st_mtime_ns
                )

            self.assertFalse(ok)
            self.assertEqual(p.read_bytes(), rh_bytes)
            self.assertTrue(bk.is_symlink())

    def test_crop_right_half_toctou_stat_mismatch_skips_without_touching_p(self) -> None:
        """HIGH #2: a (size, mtime) race between probe and crop skips the crop safely."""
        import contextlib
        import io
        import os

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            cat = root / "cat"
            bk = root / "bk"
            box = cat / "TestSys" / "box"
            box.mkdir(parents=True)
            rh_bytes = _make_png_with_tag(None, size=(640, 480), color_type=6, corner_alpha=0)
            p = box / "cover.png"
            p.write_bytes(rh_bytes)
            st = p.stat()
            bk_p = bk / "TestSys" / "cover.png"

            # 1) Direct call with a stale (raced) expected size fails closed before any read.
            with mock.patch.object(bgf.subprocess, "run") as mrun:
                ok = bgf._crop_one_right_half(
                    p, bk_p, 640, 480, 310, 390, 324, 47, st.st_size + 1, st.st_mtime_ns
                )
            self.assertFalse(ok)
            mrun.assert_not_called()
            self.assertEqual(p.read_bytes(), rh_bytes)
            self.assertFalse(bk_p.exists())

            # 2) End-to-end: the probe returns a right-half bbox, then the file's mtime is
            #    bumped (a replacement raced in between), so the crop pass must skip it.
            def race_probe(paths: list[Path]) -> dict[Path, tuple[int, int, int, int] | None]:
                for pth in paths:
                    cur = pth.stat()
                    os.utime(pth, ns=(cur.st_atime_ns, cur.st_mtime_ns + 1_000_000))
                return {pth: (310, 390, 324, 47) for pth in paths}

            buf = io.StringIO()
            with mock.patch.object(bgf, "CAT_ROOT", cat), mock.patch.object(
                bgf, "BACKUP_ROOT", bk
            ), mock.patch.object(
                bgf, "_probe_trim_bboxes", side_effect=race_probe
            ), contextlib.redirect_stdout(buf):
                cropped, checked_n, errors = bgf.crop_right_half_cards()

            self.assertEqual((cropped, checked_n, errors), (0, 0, 1))
            self.assertEqual(p.read_bytes(), rh_bytes)
            self.assertFalse(bk_p.exists())
            self.assertFalse((bk / bgf.RIGHT_HALF_CACHE_NAME).exists())

    def test_crop_one_right_half_wrong_dimension_stdout_fails_closed(self) -> None:
        """HIGH #2: magick stdout with wrong IHDR dimensions (or non-PNG) never replaces p."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            p = root / "cover.png"
            rh_bytes = _make_png_with_tag(None, size=(640, 480), color_type=6, corner_alpha=0)
            p.write_bytes(rh_bytes)
            st = p.stat()
            bk = root / "bk.png"

            def wrong_dim_run(cmd: list[str], **kwargs: object) -> mock.Mock:
                return mock.Mock(
                    returncode=0,
                    stdout=_make_png_with_tag(None, size=(200, 200), color_type=2),
                    stderr=b"",
                )

            with mock.patch.object(bgf.subprocess, "run", side_effect=wrong_dim_run):
                ok = bgf._crop_one_right_half(
                    p, bk, 640, 480, 310, 390, 324, 47, st.st_size, st.st_mtime_ns
                )
            self.assertFalse(ok)
            # The raw backup was still made (harmless); p itself was never replaced.
            self.assertEqual(p.read_bytes(), rh_bytes)
            self.assertEqual(bk.read_bytes(), rh_bytes)

            # Non-PNG stdout bytes also fail closed.
            def junk_run(cmd: list[str], **kwargs: object) -> mock.Mock:
                return mock.Mock(returncode=0, stdout=b"GARBAGE-not-a-png", stderr=b"")

            with mock.patch.object(bgf.subprocess, "run", side_effect=junk_run):
                ok = bgf._crop_one_right_half(
                    p, bk, 640, 480, 310, 390, 324, 47, st.st_size, st.st_mtime_ns
                )
            self.assertFalse(ok)
            self.assertEqual(p.read_bytes(), rh_bytes)


if __name__ == "__main__":
    unittest.main()