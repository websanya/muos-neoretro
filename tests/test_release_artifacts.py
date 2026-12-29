#!/usr/bin/env python3
"""Release artifact contract tests for dist/NeoRetro-{Dark,Light}.muxthm and NeoRetro-Companion.muxzip."""

from __future__ import annotations

import hashlib
import io
import os
import struct
import sys
import unittest
import zipfile
import zlib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DIST_DIR = REPO_ROOT / "dist"
sys.path.insert(0, str(REPO_ROOT / "companion"))
sys.path.insert(0, str(REPO_ROOT / "tools"))
import nrv_state  # noqa: E402
from layout_spec import SPECS  # noqa: E402

EXPECTED_RESOLUTIONS = ("640x480", "720x480", "720x720", "1024x768", "1280x720")
FORBIDDEN_FRAGMENTS = ("__MACOSX/", ".DS_Store", "Thumbs.db", ".pyc")
EXPECTED_TASKS = {
    "1. NeoRetro Setup & Menu.sh",
    "2. NeoRetro - Toggle Dark & Light.sh",
    "3. NeoRetro - Uninstall & Restore.sh",
}


def _png_size_and_text(data: bytes) -> tuple[tuple[int, int], dict[str, str]]:
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise AssertionError("Not a valid PNG")
    pos = 8
    size: tuple[int, int] | None = None
    texts: dict[str, str] = {}
    while pos + 8 <= len(data):
        length, ctype = struct.unpack(">I4s", data[pos : pos + 8])
        payload = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR" and length >= 8:
            size = struct.unpack(">II", payload[:8])
        elif ctype == b"tEXt" and b"\x00" in payload:
            k, v = payload.split(b"\x00", 1)
            texts[k.decode("latin-1", errors="ignore")] = v.decode("utf-8", errors="ignore")
        elif ctype == b"zTXt" and b"\x00" in payload:
            k, rest = payload.split(b"\x00", 1)
            if rest[:1] == b"\x00":
                val = zlib.decompress(rest[1:]).decode("utf-8", errors="ignore")
                texts[k.decode("latin-1", errors="ignore")] = val
        elif ctype == b"IEND":
            break
    if size is None:
        raise AssertionError("PNG missing IHDR")
    return size, texts


class ReleaseArtifactsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.dark_zip = DIST_DIR / "NeoRetro-Dark.muxthm"
        cls.light_zip = DIST_DIR / "NeoRetro-Light.muxthm"
        cls.comp_zip = DIST_DIR / "NeoRetro-Companion.muxzip"
        missing = [p for p in (cls.dark_zip, cls.light_zip, cls.comp_zip) if not p.is_file()]
        if missing:
            if os.environ.get("REQUIRE_RELEASE_ARTIFACTS") == "1":
                raise AssertionError(f"Required release artifacts missing: {missing}")
            raise unittest.SkipTest("dist/ release archives not built locally; skipping artifact contract tests")

    def _assert_clean_zip(self, path: Path) -> list[str]:
        with zipfile.ZipFile(path) as zf:
            names = zf.namelist()
        for name in names:
            for bad in FORBIDDEN_FRAGMENTS:
                self.assertNotIn(bad, name, f"Forbidden junk entry {name!r} in {path.name}")
        return names

    def test_theme_archives_have_all_resolutions_standalone_cards_and_list_default(self) -> None:
        for arch, expected_mode in ((self.dark_zip, "dark"), (self.light_zip, "light")):
            self.assertTrue(nrv_state.is_neoretro_theme(arch.stem))
            self.assertEqual(nrv_state.neoretro_theme_mode(arch.stem), expected_mode)
            names = self._assert_clean_zip(arch)
            name_set = set(names)
            for meta in ("name.txt", "version.txt", "credits.txt"):
                self.assertIn(meta, name_set, f"{arch.name} missing {meta}")

            with zipfile.ZipFile(arch) as zf:
                self.assertEqual(zf.read("version.txt").decode("utf-8").strip(), "2601.0_JACARANDA")
                for res in EXPECTED_RESOLUTIONS:
                    plore_ini = f"{res}/scheme/muxplore.ini"
                    plore_list = f"{res}/scheme/muxplore_list.ini"
                    self.assertIn(plore_ini, name_set)
                    self.assertIn(plore_list, name_set)
                    self.assertEqual(zf.read(plore_ini), zf.read(plore_list))

                    # Standalone built-in Folder/box artwork: NO default.png (shadows .jpg packs!),
                    # and every bundled alias PNG must match (card_w, card_h) + NRV_Card=v3;
                    self.assertNotIn(f"catalogue/Folder/box/{res}/default.png", name_set)
                    prefix = f"catalogue/Folder/box/{res}/"
                    alias_entries = [n for n in name_set if n.startswith(prefix) and n.endswith(".png")]
                    self.assertGreaterEqual(len(alias_entries), 10)
                    sp = SPECS[res]
                    for entry in alias_entries:
                        sz, texts = _png_size_and_text(zf.read(entry))
                        self.assertEqual(sz, (sp.card_w, sp.card_h), f"{arch.name}:{entry} size {sz}")
                        self.assertTrue(
                            texts.get("NRV_Card", "").startswith("v3;"),
                            f"{arch.name}:{entry} missing v3 NRV_Card tag: {texts!r}",
                        )

                    # Right-pane self-framed none_box.png dimensions
                    nb_sz, _nb_texts = _png_size_and_text(zf.read(f"{res}/image/none_box.png"))
                    self.assertEqual(nb_sz, (sp.card_w, sp.card_h))

    def test_jacaranda_png_glyph_fallbacks(self) -> None:
        for arch in (self.dark_zip, self.light_zip):
            names = self._assert_clean_zip(arch)
            name_set = set(names)
            with zipfile.ZipFile(arch) as zf:
                # Root 1x tree shared by 640x480/720x480/720x720 (MustardOS 2601.1 layout)
                foot_sz, _ = _png_size_and_text(zf.read("glyph/footer/a.png"))
                self.assertEqual(foot_sz[1], 24)
                gen_sz, _ = _png_size_and_text(zf.read("glyph/muxconfig/general.png"))
                self.assertEqual(gen_sz, (26, 26))
                # Legacy 2601.x muxcustom alias tree includes PNG aliases for 2606 muxadjust & muxmenuadjust stems
                for prefix in ("glyph", "1024x768/glyph", "1280x720/glyph"):
                    self.assertIn(f"{prefix}/muxcustom/collection.png", name_set)
                    self.assertIn(f"{prefix}/muxcustom/menuarrange.png", name_set)
                self.assertFalse(any(n.startswith("1024x768/glyph/") and n.endswith(".svg") for n in name_set))
                # HiDPI 1:1 trees
                sz_1024, _ = _png_size_and_text(zf.read("1024x768/glyph/muxconfig/general.png"))
                self.assertEqual(sz_1024, (46, 46))
                sz_1280, _ = _png_size_and_text(zf.read("1280x720/glyph/muxconfig/general.png"))
                self.assertEqual(sz_1280, (34, 34))
                # 640x480 reuses the shared root glyph/ tree — no per-resolution duplication
                self.assertFalse(any(n.startswith("640x480/glyph/") for n in name_set))

    def test_rg40xx_h_preview_sequence_and_optional_companion_credits(self) -> None:
        from PIL import Image, ImageChops

        def mean_abs_diff(a: Image.Image, b: Image.Image) -> float:
            diff = ImageChops.difference(a, b).convert("L")
            hist = diff.histogram()
            return sum(i * c for i, c in enumerate(hist)) / (diff.width * diff.height)

        for archive in (self.dark_zip, self.light_zip):
            mode = "dark" if archive.stem.endswith("Dark") else "light"
            with zipfile.ZipFile(archive) as zf:
                names = set(zf.namelist())
                self.assertEqual({name for name in names if name.endswith("/preview.gif")}, {"640x480/preview.gif"})
                prefix = "640x480/"
                with Image.open(io.BytesIO(zf.read(prefix + "preview.gif"))) as gif:
                    self.assertEqual(gif.size, (288, 216))
                    self.assertEqual(gif.n_frames, 4)
                    self.assertEqual(gif.info.get("loop"), 0)
                    for index in range(gif.n_frames):
                        gif.seek(index)
                        self.assertEqual(gif.info.get("duration"), 1300)
                        size, _ = _png_size_and_text(zf.read(f"{prefix}preview.{index}.png"))
                        self.assertEqual(size, gif.size)
                self.assertEqual(zf.read(prefix + "preview.png"), zf.read(prefix + "preview.0.png"))

                # All 5 resolutions ship 4 native preview slides plus the preview.png twin.
                slide1_640: Image.Image | None = None
                for res, sp in SPECS.items():
                    rprefix = f"{res}/"
                    for index in range(4):
                        data = zf.read(f"{rprefix}preview.{index}.png")
                        self.assertEqual(
                            _png_size_and_text(data)[0], (sp.preview_w, sp.preview_h),
                            f"{res}/preview.{index}.png",
                        )
                        if res == "640x480" and index == 1:
                            slide1_640 = Image.open(io.BytesIO(data)).convert("RGB")
                    self.assertEqual(_png_size_and_text(zf.read(rprefix + "preview.png"))[0], (sp.preview_w, sp.preview_h))
                    self.assertEqual(zf.read(rprefix + "preview.png"), zf.read(rprefix + "preview.0.png"))

                # 640x480 preview.1.png is the Explore List capture, not the carousel.
                assert slide1_640 is not None

                def resized_capture(name: str) -> Image.Image:
                    with Image.open(REPO_ROOT / f"site/assets/screens/{name}.webp") as cap:
                        return cap.convert("RGB").resize((288, 216), Image.Resampling.LANCZOS)

                diff_list = mean_abs_diff(slide1_640, resized_capture(f"{mode}_list"))
                self.assertLess(diff_list, 5.0)
                self.assertLess(diff_list * 5.0, mean_abs_diff(slide1_640, resized_capture(f"{mode}_carousel")))

                credits = zf.read("credits.txt").decode("utf-8").splitlines()
                self.assertEqual(credits[0], "by: Websanya")
                self.assertTrue(any("Optional Companion:" in line for line in credits))
                self.assertEqual(credits.count("Support: boosty.to/websanya"), 1)
                self.assertEqual(sum("github.com/websanya/muos-neoretro" in line for line in credits), 1)

    def test_companion_archive_contains_three_hub_tasks_and_helpers(self) -> None:
        names = self._assert_clean_zip(self.comp_zip)
        with zipfile.ZipFile(self.comp_zip) as zf:
            qr = zf.read("init/neoretro-companion/support-qr.png")
        self.assertEqual(hashlib.sha256(qr).hexdigest(), "69a2191f5cb0e57c38e1ebf97f377d2ae7e2db8a9c846b96143034de67e80264")
        found_tasks = {Path(n).name for n in names if n.startswith("task/") and n.endswith(".sh")}
        self.assertEqual(found_tasks, EXPECTED_TASKS)
        for helper in (
            "init/neoretro-companion/nrv_state.py",
            "init/neoretro-companion/nrv_reconcile.py",
            "init/neoretro-companion/carousel_grid_builder.py",
            "init/neoretro-companion/bulk_game_framer.py",
            "init/neoretro-companion/boxart_geometry.py",
            "init/neoretro-companion/smart_folder_matcher.py",
            "init/neoretro-companion/retroarch_theme_sync.py",
            "init/neoretro-companion/i18n.sh",
            "init/neoretro-companion/support-qr.png",
            "init/neoretro-companion/nrv_task.sh",
            "init/neoretro-daynight.sh",
        ):
            self.assertIn(helper, names, f"NeoRetro-Companion.muxzip missing {helper}")


if __name__ == "__main__":
    unittest.main()
