#!/usr/bin/env python3
"""Release artifact contract tests for dist/NeoRetro-{Dark,Light}.muxthm and NeoRetro-Companion.muxzip."""

from __future__ import annotations

import ast
import configparser
import hashlib
import io
import json
import os
import struct
import subprocess
import sys
import tempfile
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
    "1. NeoRetro - Setup & Menu.sh",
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


def _extract_compose_standalone_folder_aliases() -> list[str]:
    """Parse the STANDALONE_FOLDER_ALIASES keys from tools/compose-catalogue.py without importing Pillow."""
    src = (REPO_ROOT / "tools/compose-catalogue.py").read_text(encoding="utf-8")
    tree = ast.parse(src, filename="compose-catalogue.py")
    for node in tree.body:
        targets: list[ast.expr] = []
        if isinstance(node, ast.AnnAssign):
            targets = [node.target]
        elif isinstance(node, ast.Assign):
            targets = list(node.targets)
        for tgt in targets:
            if isinstance(tgt, ast.Name) and tgt.id == "STANDALONE_FOLDER_ALIASES" and node.value is not None:
                value = ast.literal_eval(node.value)
                if isinstance(value, dict):
                    return list(value)
    raise AssertionError("STANDALONE_FOLDER_ALIASES not found in tools/compose-catalogue.py")


class ReleaseArtifactsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.dark_zip = DIST_DIR / "NeoRetro-Dark.muxthm"
        cls.light_zip = DIST_DIR / "NeoRetro-Light.muxthm"
        cls.comp_zip = DIST_DIR / "NeoRetro-Companion.muxzip"
        cls.supernova_zip = DIST_DIR / "NeoRetro-Companion-Supernova.muxzip"
        missing = [p for p in (cls.dark_zip, cls.light_zip, cls.comp_zip, cls.supernova_zip) if not p.is_file()]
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

    def test_splash_metadata(self) -> None:
        for path in (self.dark_zip, self.light_zip):
            with zipfile.ZipFile(path) as archive:
                palettes = {Path(p).stem for p in archive.namelist()
                            if p.startswith("alternate/") and p.endswith(".ini")}
                expected = ({"Dark", "Dark_Cyan", "Dark_Amber"} if path == self.dark_zip
                            else {"Light", "Light_Jade", "Light_Cobalt"})
                self.assertEqual(palettes, expected)
                self.assertIn(archive.read("active.txt").decode().strip(), palettes)
                for palette in palettes:
                    ini = configparser.ConfigParser(interpolation=None)
                    ini.read_string(archive.read(f"alternate/{palette}.ini").decode())
                    for role in ("bootlogo", "reboot", "shutdown", "charge", "load", "reset"):
                        with self.subTest(palette=palette, role=role):
                            meta = json.loads(archive.read(f"alternate/{palette}_{role}.json"))
                            if role != "reset":
                                self.assertEqual(meta["background_colour"], ini["background"]["BACKGROUND"])
                                self.assertEqual(meta["background_gradient_colour"], ini["background"]["BACKGROUND_GRADIENT_COLOR"])
                            for key in ("background_colour", "background_gradient_colour", "png_recolour"):
                                self.assertRegex(meta[key], r"^[0-9a-fA-F]{6}$")
                            self.assertEqual(meta["png_recolour_alpha"], 0)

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
                marker = json.loads(zf.read(".neoretro.json"))
                for res in EXPECTED_RESOLUTIONS:
                    for kind, field in (("static", "explore_sha256"), ("grid", "explore_grid_sha256")):
                        banner = zf.read(f"{res}/image/{kind}/muxlaunch/explore.png")
                        self.assertEqual(hashlib.sha256(banner).hexdigest(), marker[field][res])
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
                    expected_aliases = _extract_compose_standalone_folder_aliases()
                    self.assertEqual({n[len(prefix):-4] for n in alias_entries}, set(expected_aliases))
                    for required in ("j2me", "java", "portmaster"):
                        self.assertIn(f"{prefix}{required}.png", name_set, f"{arch.name} missing {required}.png")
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
                # The version in the picker must match the installed launcher banner.
                banner = Image.open(io.BytesIO(zf.read(prefix + "image/static/muxlaunch/explore.png")))
                version_box = (114, 33, 161, 41)
                expected = banner.convert("RGB").resize((288, 216), Image.Resampling.LANCZOS).crop(version_box)

                def check_version(frame: Image.Image) -> None:
                    # A single stale digit can disappear into a whole-label average.
                    delta = ImageChops.difference(frame.crop(version_box), expected).convert("L")
                    self.assertFalse(any(delta.histogram()[32:]), archive.name)

                home = Image.open(io.BytesIO(zf.read(prefix + "preview.png"))).convert("RGB")
                check_version(home)
                stale = home.copy()
                stale.paste((0, 0, 0), version_box)
                with self.assertRaises(AssertionError):
                    check_version(stale)
                # The volume capsule obscures the version. Everything below it should match Home.
                body = (16, 54, 275, 201)
                bar = Image.open(io.BytesIO(zf.read(prefix + "preview.2.png"))).convert("RGB")
                self.assertLess(mean_abs_diff(home.crop(body), bar.crop(body)), 1)
                for name in ("preview.png", "preview.0.png", "preview.2.png"):
                    self.assertEqual(zf.read(name), zf.read(prefix + name))
                with Image.open(io.BytesIO(zf.read(prefix + "preview.gif"))) as gif:
                    self.assertEqual(gif.size, (288, 216))
                    self.assertEqual(gif.n_frames, 4)
                    self.assertEqual(gif.info.get("loop"), 0)
                    for index in range(gif.n_frames):
                        gif.seek(index)
                        if index == 0:
                            check_version(gif.convert("RGB"))
                        elif index == 2:
                            self.assertLess(mean_abs_diff(gif.convert("RGB"), bar), 5)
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

    def test_home_grid_uses_native_pngs_on_new_and_legacy_firmware(self) -> None:
        icons = ("apps", "collection", "config", "explore", "history", "info", "reboot", "shutdown")
        for path in (self.dark_zip, self.light_zip):
            with zipfile.ZipFile(path) as archive:
                for res in EXPECTED_RESOLUTIONS:
                    scheme = configparser.ConfigParser(interpolation=None)
                    scheme.read_string(archive.read(f"{res}/scheme/muxlaunch.ini").decode())
                    self.assertEqual(scheme.getint("glyph", "grid", fallback=0), -1, res)
                    size = SPECS[res].grid_icon_px
                    for icon in icons:
                        key = f"{res}/image/grid/muxlaunch/{icon}.png"
                        dimensions, _ = _png_size_and_text(archive.read(key))
                        self.assertEqual(dimensions, (size, size), key)

    def test_explore_carousel_keeps_native_glyph_and_1x3_slots(self) -> None:
        for path in (self.dark_zip, self.light_zip):
            with zipfile.ZipFile(path) as archive:
                for res in EXPECTED_RESOLUTIONS:
                    scheme = configparser.ConfigParser(interpolation=None)
                    scheme.read_string(archive.read(f"{res}/scheme/muxplore_carousel.ini").decode())
                    self.assertEqual(scheme.getint("glyph", "grid", fallback=0), -1, res)
                    grid = scheme["grid"]
                    self.assertEqual(grid.getint("row_count"), 1, res)
                    self.assertEqual(grid.getint("column_count"), 3, res)
                    self.assertEqual(grid.getint("navigation_type"), 0, res)
                    listing = configparser.ConfigParser(interpolation=None)
                    listing.read_string(archive.read(f"{res}/scheme/muxplore_list.ini").decode())
                    self.assertFalse(listing.has_option("glyph", "grid"), res)

    def test_supernova_launch_gradient_keeps_legacy_video_transparent(self) -> None:
        for path in (self.dark_zip, self.light_zip):
            with zipfile.ZipFile(path) as archive:
                overrides = json.loads(archive.read("theme.json"))
                self.assertEqual(overrides, {
                    "modules": {"muxlaunch": {"scheme": {"background": {"BACKGROUND_ALPHA": 255}}}}
                })
                for res in EXPECTED_RESOLUTIONS:
                    ini = configparser.ConfigParser(interpolation=None)
                    ini.read_string(archive.read(f"{res}/scheme/muxlaunch.ini").decode())
                    self.assertEqual(ini.getint("background", "BACKGROUND_ALPHA"), 0)
                    self.assertEqual(ini.getint("misc", "STATIC_ALIGNMENT"), 3)
                    self.assertEqual(ini.getint("grid", "CURRENT_ITEM_LABEL_TEXT_ALPHA"), 255)

    def test_legacy_archive_refuses_to_edit_a_stale_init_tree_on_supernova(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(self.comp_zip) as archive:
            root = Path(tmp)
            version = root / "version"
            helper = root / "nrv_task.sh"
            body = archive.read("init/neoretro-companion/nrv_task.sh")
            helper.write_bytes(body.replace(b"/opt/muos/config/system/version", bytes(version)))
            self.assertNotIn("init/neoretro-companion/config.env", archive.namelist())
            for code, expected in (("2601", 0), ("2606", 0), ("2612_SUPERNOVA", 1)):
                version.write_text(code)
                result = subprocess.run(["sh", "-c", '. "$1" && command -v nrv_active_theme',
                                         "test", str(helper)], capture_output=True)
                self.assertEqual(result.returncode, expected)

    def test_packaged_setup_replaces_only_the_old_numbered_name(self) -> None:
        for path, prefix in ((self.comp_zip, "init"), (self.supernova_zip, "hook/startup")):
            with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(path) as archive:
                root = Path(tmp)
                tasks = root / "task/NeoRetro Tasks"
                tasks.mkdir(parents=True)
                helper = archive.extract(f"{prefix}/neoretro-companion/nrv_task.sh", root)
                old = tasks / "1. NeoRetro Setup & Menu.sh"
                old.write_bytes(archive.read("task/NeoRetro Tasks/1. NeoRetro - Setup & Menu.sh"))
                for item in EXPECTED_TASKS:
                    archive.extract(f"task/NeoRetro Tasks/{item}", root)
                for _ in range(2):
                    subprocess.run(
                        ["sh", "-c", '. "$1" && nrv_cleanup_legacy_tasks', "test", helper],
                        env={**os.environ, "NRV_TASK_ROOTS": str(tasks.parent)}, check=True,
                    )
                    self.assertEqual({p.name for p in tasks.iterdir()}, EXPECTED_TASKS)

    def test_supernova_reinstall_keeps_user_config_and_backups(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(self.supernova_zip) as archive:
            root = Path(tmp)
            store = root / "storage"
            active = root / "active"
            active.write_text("NeoRetro Dark")
            store.mkdir()
            (store / "mount_ready").touch()
            card = root / "mnt/mmc/MUOS"
            (card / "hook").mkdir(parents=True)
            (store / "bindmap").write_text(f"hook|ROM|{card}/hook\n")
            old = card / "init/neoretro-companion/config.env"
            old.parent.mkdir(parents=True)
            old.write_text("DAY_START=9\n")
            comp = store / "hook/startup/neoretro-companion"
            cfg = comp / "config.env"
            backup = store / "hook/neoretro-companion-backup/game-box/user.png"
            backup.parent.mkdir(parents=True)
            backup.write_bytes(b"custom cover")
            for attempt in range(2):
                for name in archive.namelist():
                    dest = (root / "share" if name.startswith("task/") else store) / name
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    data = archive.read(name)
                    if name.endswith((".sh", ".py")):
                        data = data.replace(b"/run/muos/storage", bytes(store))
                        data = data.replace(b"/opt/muos/config/theme/active", bytes(active))
                        data = data.replace(b'Path("/mnt")', f'Path("{root}/mnt")'.encode())
                    dest.write_bytes(data)
                subprocess.run(
                    ["sh", "-c", '. "$1" && nrv_active_theme >/dev/null && nrv_prepare_config',
                     "test", str(comp / "nrv_task.sh")], check=True, timeout=15,
                )
                self.assertEqual(cfg.read_text(), "DAY_START=9\n" if attempt == 0 else "DAY_START=10\n")
                cfg.write_text("DAY_START=10\n")
                self.assertEqual(backup.read_bytes(), b"custom cover")
                self.assertEqual(old.read_text(), "DAY_START=9\n")
                self.assertTrue((root / "share/task/NeoRetro Tasks/1. NeoRetro - Setup & Menu.sh").is_file())

    def test_supernova_archive_installs_directly_into_startup(self) -> None:
        names = self._assert_clean_zip(self.supernova_zip)
        legacy = self._assert_clean_zip(self.comp_zip)
        self.assertEqual(sorted(names), sorted(n.replace("init/", "hook/startup/", 1) for n in legacy))
        self.assertNotIn("hook/startup/neoretro-companion/config.env", names)
        with zipfile.ZipFile(self.supernova_zip) as archive:
            for name in names:
                if name.endswith(".sh"):
                    body = archive.read(name)
                    self.assertNotIn(b"/run/muos/storage/init/", body, name)
                    self.assertNotIn(b"/run/muos/storage/backup/neoretro-companion", body, name)
                    if name.endswith(("nrv_task.sh", "Restore.sh", "neoretro-daynight.sh")):
                        self.assertIn(b"/run/muos/storage/hook/neoretro-companion-backup", body, name)
                    if name.startswith("task/") or name.count("/") == 2:
                        self.assertIn(b"/run/muos/storage/hook/startup/neoretro-companion", body, name)

    def test_packaged_support_saves_qr_for_each_startup_layout(self) -> None:
        for path, prefix in ((self.comp_zip, "init"), (self.supernova_zip, "hook/startup")):
            with self.subTest(archive=path.name), tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(path) as archive:
                root = Path(tmp)
                comp = root / prefix / "neoretro-companion"
                comp.mkdir(parents=True)
                for name in ("support-qr.png", "i18n.sh"):
                    (comp / name).write_bytes(archive.read(f"{prefix}/neoretro-companion/{name}"))
                task = archive.read("task/NeoRetro Tasks/1. NeoRetro - Setup & Menu.sh").decode()
                function = task[task.index("menu_support() {"):task.index("menu_extras() {")]
                shots = root / "screenshots"
                function = function.replace("/run/muos/storage/screenshot", str(shots))
                script = f'''
COMP_DIR="$1"
. "$COMP_DIR/i18n.sh"
{function}
TASK_PROMPT() {{ [ "$1" != nrv_support ] || nrv_tr support_save; }}
menu_support
'''
                subprocess.run(["sh", "-c", script, "test", str(comp)], check=True)
                files = list(shots.glob("*.png"))
                self.assertEqual(len(files), 1)
                self.assertEqual(files[0].read_bytes(), (comp / "support-qr.png").read_bytes())

    def test_companion_archive_contains_three_hub_tasks_and_helpers(self) -> None:
        names = self._assert_clean_zip(self.comp_zip)
        for path, prefix in ((self.comp_zip, "init"), (self.supernova_zip, "hook/startup")):
            with zipfile.ZipFile(path) as zf:
                qr = zf.read(f"{prefix}/neoretro-companion/support-qr.png")
                self.assertIn(f"{prefix}/neoretro-companion/devices/neoretro_emblem.png", zf.namelist())
                task = zf.read("task/NeoRetro Tasks/1. NeoRetro - Setup & Menu.sh")
            self.assertEqual(hashlib.sha256(qr).hexdigest(), "69a2191f5cb0e57c38e1ebf97f377d2ae7e2db8a9c846b96143034de67e80264")
            self.assertIn(f'COMP_DIR="/run/muos/storage/{prefix}/neoretro-companion"'.encode(), task)
            self.assertIn(b'cat "$COMP_DIR/support-qr.png"', task)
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
