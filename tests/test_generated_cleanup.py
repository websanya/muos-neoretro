"""Generated artwork is removed only when its recorded content is unchanged."""
from __future__ import annotations

import json
import subprocess
import struct
import zlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "companion"))
import bulk_game_framer as framer  # noqa: E402
import smart_folder_matcher as folders  # noqa: E402
import nrv_state as state  # noqa: E402


def raw_png(color: int) -> bytes:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", 2, 2, 8, 2, 0, 0, 0)
    row = b"\0" + bytes([color, 32, 48]) * 2
    return state.PNG_SIG + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(row * 2)) + chunk(b"IEND", b"")


class GeneratedCleanupTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.cat = self.root / "catalogue"
        self.bk = self.root / "backup"
        self.src = self.root / "generated.png"
        self.src.write_bytes(b"dark-card")

    def install(self, dst: Path, src: Path | None = None) -> bool:
        return state.install_generated_art(src or self.src, dst, self.cat, self.bk)

    def test_transparent_untagged_cover_is_not_owned_by_geometry(self) -> None:
        cover = self.cat / "GB/box/game.png"
        backup = self.bk / "game-box/GB/game.png"
        cover.parent.mkdir(parents=True)
        backup.parent.mkdir(parents=True)
        backup.write_bytes(raw_png(25))
        row = b"\0" + b"\0\0\0\0" + b"\x80\xff\0\xff" * 638 + b"\0\0\0\0"
        header = struct.pack(">IIBBBBB", 640, 480, 8, 6, 0, 0, 0)
        cover.write_bytes(state.PNG_SIG + state._make_png_chunk(b"IHDR", header)
                          + state._make_png_chunk(b"IDAT", zlib.compress(row * 480))
                          + state._make_png_chunk(b"IEND", b""))
        self.assertEqual(state.classify_png_card(cover, backup), "legacy_migratable")
        self.assertFalse(framer.is_legacy_card(cover, backup))
        state.protect_legacy_art(self.cat, self.bk)
        self.assertFalse(backup.exists())
        self.assertEqual((self.bk / ".preserved-originals/game-box/GB/game.png").read_bytes(), raw_png(25))

    def test_repeat_and_theme_switch_remove_only_generated(self) -> None:
        box = self.cat / "Folder/box/GB.png"
        dark = self.cat / "Folder/box_dark/GB.png"
        light = self.cat / "Folder/box_light/GB.png"
        bright = self.root / "light.png"
        bright.write_bytes(b"light-card")
        for dst, src in ((dark, self.src), (box, self.src), (light, bright)):
            self.assertTrue(self.install(dst, src))
        self.assertTrue(self.install(dark))
        box.write_bytes(bright.read_bytes())
        state.cleanup_generated_art(self.cat, self.bk)
        self.assertFalse(any(path.exists() for path in (box, dark, light)))
        self.assertFalse((self.bk / "Folder/box_dark/GB.png").exists())

    def test_preexisting_and_user_edited_art_are_preserved(self) -> None:
        original = self.cat / "GB/box_dark/game.png"
        original.parent.mkdir(parents=True)
        original.write_bytes(b"user original")
        edited = self.cat / "GB/box_light/game.png"
        self.assertTrue(self.install(original))
        self.assertTrue(self.install(edited))
        edited.write_bytes(b"user edited")
        self.assertFalse(self.install(edited))
        state.cleanup_generated_art(self.cat, self.bk)
        self.assertEqual(edited.read_bytes(), b"user edited")
        self.assertEqual((self.bk / "game-box/GB/box_dark/game.png").read_bytes(), b"user original")

    def test_case_alias_reuses_same_journal_and_destination(self) -> None:
        dest = self.cat / "Folder/box/GB.png"
        self.assertTrue(self.install(dest))
        alias = self.cat / "Folder/box/gb.PNG"
        if alias.exists():
            self.assertTrue(self.install(alias))
        else:
            alias.write_bytes(b"separate user image")
            with self.assertRaises(OSError):
                self.install(alias)
            self.assertEqual(alias.read_bytes(), b"separate user image")
        self.assertEqual(len(list((self.bk / state.GENERATED_ART_NAME).iterdir())), 1)
        state.cleanup_generated_art(self.cat, self.bk)
        self.assertFalse(dest.exists())

    def test_modified_original_keeps_user_edit_and_saves_old_original(self) -> None:
        dest = self.cat / "GB/box_dark/game.png"
        dest.parent.mkdir(parents=True)
        dest.write_bytes(b"old original")
        self.assertTrue(self.install(dest))
        dest.write_bytes(b"edited by user")
        state.cleanup_generated_art(self.cat, self.bk)
        self.assertEqual(dest.read_bytes(), b"edited by user")
        self.assertEqual((self.bk / ".preserved-originals/game-box/GB/box_dark/game.png").read_bytes(),
                         b"old original")
        self.assertFalse((self.bk / "game-box/GB/box_dark/game.png").exists())

    def test_symlink_is_preserved_and_journal_traversal_is_rejected(self) -> None:
        dest = self.cat / "Folder/box/GB.png"
        self.assertTrue(self.install(dest))
        outside = self.root / "outside.png"
        outside.write_bytes(b"keep")
        dest.unlink()
        dest.symlink_to(outside)
        state.cleanup_generated_art(self.cat, self.bk)
        self.assertTrue(dest.is_symlink())
        self.assertEqual(outside.read_bytes(), b"keep")
        journal_entry = next((self.bk / state.GENERATED_ART_NAME).iterdir())
        data = json.loads(journal_entry.read_text())
        data["name"] = "../box/outside.png"
        journal_entry.write_text(json.dumps(data))
        with self.assertRaises(OSError):
            state.cleanup_generated_art(self.cat, self.bk)
        self.assertEqual(outside.read_bytes(), b"keep")

    def test_failed_journal_write_never_overwrites_artwork(self) -> None:
        dest = self.cat / "Folder/box/GB.png"
        dest.parent.mkdir(parents=True)
        dest.write_bytes(b"user original")
        with mock.patch.object(state, "atomic_write_text", side_effect=OSError("disk error")):
            with self.assertRaises(OSError):
                self.install(dest)
        self.assertEqual(dest.read_bytes(), b"user original")
        self.assertEqual((self.bk / "Folder/box/GB.png").read_bytes(), b"user original")

    def test_unlink_error_is_reported_for_retry(self) -> None:
        dest = self.cat / "Folder/box/GB.png"
        self.assertTrue(self.install(dest))
        with mock.patch.object(Path, "unlink", side_effect=PermissionError("blocked")):
            with self.assertRaises(PermissionError):
                state.cleanup_generated_art(self.cat, self.bk)
        self.assertTrue(dest.exists())

    def test_framer_backs_up_user_variant_and_tracks_new_variant(self) -> None:
        cover = self.cat / "GB/box/game.png"
        dark = self.cat / "GB/box_dark/game.png"
        light = self.cat / "GB/box_light/game.png"
        cover.parent.mkdir(parents=True)
        dark.parent.mkdir(parents=True)
        cover.write_bytes(state.PNG_SIG + b"original")
        dark.write_bytes(b"user dark")

        def render(raw: Path, system: str, mode: str, res: str, dest: Path) -> bool:
            dest.write_bytes(mode.encode())
            return True

        with (mock.patch.object(framer, "CAT_ROOT", self.cat),
              mock.patch.object(framer, "BACKUP_ROOT", self.bk / "game-box"),
              mock.patch.object(framer, "frame_one", side_effect=render),
              mock.patch.object(framer, "needs_framing", return_value=True),
              mock.patch.object(framer, "is_already_framed", return_value=False)):
            self.assertEqual(framer.frame_system("GB", "640x480", False), (1, 1))
        self.assertEqual((self.bk / "game-box/GB/box_dark/game.png").read_bytes(), b"user dark")
        self.assertEqual((self.bk / "game-box/GB/game.png").read_bytes(), state.PNG_SIG + b"original")
        state.cleanup_generated_art(self.cat, self.bk)
        self.assertFalse(light.exists())
        self.assertTrue(dark.exists())

    def test_legacy_uninstall_keeps_new_raw_cover_and_old_backup(self) -> None:
        cover = self.cat / "GB/box/game.png"
        backup = self.bk / "game-box/GB/game.png"
        cover.parent.mkdir(parents=True)
        backup.parent.mkdir(parents=True)
        cover.write_bytes(raw_png(2))
        backup.write_bytes(raw_png(1))
        state.protect_legacy_art(self.cat, self.bk)
        self.assertEqual(cover.read_bytes(), raw_png(2))
        self.assertFalse(backup.exists())
        self.assertEqual((self.bk / ".preserved-originals/game-box/GB/game.png").read_bytes(), raw_png(1))
        state.protect_legacy_art(self.cat, self.bk)

    def test_preserving_backup_is_retryable_with_existing_saved_original(self) -> None:
        backup = self.bk / "game-box/GB/game.png"
        backup.parent.mkdir(parents=True)
        backup.write_bytes(raw_png(1))
        state.preserve_legacy_backup(self.bk, backup)
        backup.write_bytes(raw_png(1))
        state.preserve_legacy_backup(self.bk, backup)
        backup.write_bytes(raw_png(2))
        state.preserve_legacy_backup(self.bk, backup)
        saved = self.bk / ".preserved-originals/game-box/GB"
        self.assertEqual((saved / "game.png").read_bytes(), raw_png(1))
        versions = list((saved / ".versions").glob("*.png"))
        self.assertEqual(len(versions), 1)
        self.assertEqual(versions[0].read_bytes(), raw_png(2))

    def test_legacy_framer_uses_new_raw_and_preserves_old_original(self) -> None:
        cover = self.cat / "GB/box/game.png"
        backup = self.bk / "game-box/GB/game.png"
        cover.parent.mkdir(parents=True)
        backup.parent.mkdir(parents=True)
        cover.write_bytes(raw_png(2))
        backup.write_bytes(raw_png(1))
        rendered = []
        def render(raw: Path, system: str, mode: str, res: str, dest: Path) -> bool:
            rendered.append(raw.read_bytes())
            dest.write_bytes(raw_png(3))
            return True
        with (mock.patch.object(framer, "CAT_ROOT", self.cat),
              mock.patch.object(framer, "BACKUP_ROOT", self.bk / "game-box"),
              mock.patch.object(framer, "frame_one", side_effect=render),
              mock.patch.object(framer, "is_already_framed", return_value=False)):
            framer.frame_system("GB", "640x480", False)
        self.assertEqual(rendered, [raw_png(2), raw_png(2)])
        self.assertEqual(backup.read_bytes(), raw_png(2))
        self.assertEqual((self.bk / ".preserved-originals/game-box/GB/game.png").read_bytes(), raw_png(1))

    def test_legacy_switch_preserves_raw_cover_and_does_not_mirror(self) -> None:
        cover = self.cat / "GB/box/game.png"
        light = self.cat / "GB/box_light/game.png"
        cover.parent.mkdir(parents=True)
        light.parent.mkdir(parents=True)
        cover.write_bytes(raw_png(2))
        light.write_bytes(raw_png(3))
        state.sync_generated_art(self.cat, self.bk, "light")
        self.assertEqual(cover.read_bytes(), raw_png(2))
        self.assertFalse((self.cat / "GB/box_dark/game.png").exists())

    def test_theme_switch_preserves_user_edits_and_untracked_pairs(self) -> None:
        bright = self.root / "light.png"
        bright.write_bytes(b"light-card")
        for system in ("Folder", "GB"):
            name = "GB.png" if system == "Folder" else "game.png"
            box = self.cat / system / "box" / name
            dark = self.cat / system / "box_dark" / name
            light = self.cat / system / "box_light" / name
            if system != "Folder":
                box.parent.mkdir(parents=True, exist_ok=True)
                box.write_bytes(b"original")
            state.install_generated_art(self.src, dark, self.cat, self.bk)
            state.install_generated_art(bright, light, self.cat, self.bk)
            state.install_generated_art(self.src, box, self.cat, self.bk)
            box.write_bytes(b"user edit")
        legacy = self.cat / "Legacy/box_light/cover.png"
        legacy.parent.mkdir(parents=True)
        legacy.write_bytes(b"legacy light")
        state.sync_generated_art(self.cat, self.bk, "light")
        self.assertEqual((self.cat / "Folder/box/GB.png").read_bytes(), b"user edit")
        self.assertEqual((self.cat / "GB/box/game.png").read_bytes(), b"user edit")
        self.assertEqual((self.cat / "Legacy/box/cover.png").read_bytes(), b"legacy light")

    def test_daynight_dispatch_preserves_modified_artwork(self) -> None:
        storage = self.root / "storage"
        cat = storage / "info/catalogue"
        bk = storage / "init/neoretro-companion-backup"
        comp = storage / "init/neoretro-companion"
        comp.mkdir(parents=True)
        box = cat / "Folder/box/GB.png"
        light = cat / "Folder/box_light/GB.png"
        state.install_generated_art(self.src, box, cat, bk)
        state.install_generated_art(self.src, light, cat, bk)
        box.write_bytes(b"my edit")
        root = Path(__file__).resolve().parents[1] / "companion"
        nrv = (root / "nrv_state.py").read_text().replace(
            'STORAGE = Path("/run/muos/storage")', f'STORAGE = Path({str(storage)!r})')
        (comp / "nrv_state.py").write_text(nrv)
        daynight = (root / "scripts/init/neoretro-daynight.sh").read_text()
        begin = daynight.index('    CAT_ROOT="/run/muos/storage/info/catalogue"')
        end = daynight.index('    # Also sync Direction A', begin)
        snippet = daynight[begin:end].replace("/run/muos/storage", str(storage))
        env = dict(__import__("os").environ, COMP_DIR=str(comp), NRV_BK_DIR=str(bk), TARGET_MODE="light")
        subprocess.run(["sh", "-c", snippet], env=env, check=True, timeout=10)
        self.assertEqual(box.read_bytes(), b"my edit")

    def test_theme_switch_copies_matching_managed_variant(self) -> None:
        box = self.cat / "Folder/box/GB.png"
        dark = self.cat / "Folder/box_dark/GB.png"
        light = self.cat / "Folder/box_light/GB.png"
        bright = self.root / "light.png"
        bright.write_bytes(b"light-card")
        for target, source in ((dark, self.src), (box, self.src), (light, bright)):
            self.install(target, source)
        state.sync_generated_art(self.cat, self.bk, "light")
        self.assertEqual(box.read_bytes(), b"light-card")
        state.cleanup_generated_art(self.cat, self.bk)
        self.assertFalse(box.exists())

    def test_theme_switch_does_not_mirror_user_edit_into_missing_alternate(self) -> None:
        box = self.cat / "Folder/box/GB.png"
        light = self.cat / "Folder/box_light/GB.png"
        self.install(box)
        self.install(light)
        box.write_bytes(b"user edit")
        state.sync_generated_art(self.cat, self.bk, "light")
        self.assertEqual(box.read_bytes(), b"user edit")
        self.assertFalse((self.cat / "Folder/box_dark/GB.png").exists())

    def test_theme_switch_does_not_copy_untracked_sibling_over_managed_card(self) -> None:
        box = self.cat / "Folder/box/GB.png"
        self.install(box)
        light = self.cat / "Folder/box_light/GB.png"
        light.parent.mkdir(parents=True)
        light.write_bytes(b"untracked user image")
        state.sync_generated_art(self.cat, self.bk, "light")
        self.assertEqual(box.read_bytes(), b"dark-card")
        self.assertEqual(light.read_bytes(), b"untracked user image")

    def test_theme_switch_never_copies_modified_owned_sibling(self) -> None:
        box = self.cat / "Folder/box/GB.png"
        dark = self.cat / "Folder/box_dark/GB.png"
        light = self.cat / "Folder/box_light/GB.png"
        for target in (dark, light, box):
            self.install(target)
        light.write_bytes(b"user modified sibling")
        state.sync_generated_art(self.cat, self.bk, "light")
        self.assertEqual(box.read_bytes(), b"dark-card")
        self.assertEqual(light.read_bytes(), b"user modified sibling")

    def test_real_uninstall_restores_original_and_removes_generated_variants(self) -> None:
        storage = self.root / "storage"
        cat = storage / "info/catalogue"
        bk = storage / "init/neoretro-companion-backup"
        comp = storage / "init/neoretro-companion"
        comp.mkdir(parents=True)
        folder = cat / "Folder/box/GB.png"
        game = cat / "Nintendo Game Boy/box/Sample.png"
        dark = cat / "Nintendo Game Boy/box_dark/Sample.png"
        light = cat / "Nintendo Game Boy/box_light/Sample.png"
        game.parent.mkdir(parents=True)
        game.write_bytes(b"original cover")
        light.parent.mkdir(parents=True)
        light.write_bytes(b"existing light cover")
        state.install_generated_art(self.src, folder, cat, bk)
        state.install_generated_art(self.src, dark, cat, bk)
        state.install_generated_art(self.src, light, cat, bk)
        state.install_generated_art(self.src, game, cat, bk)
        legacy_cover = cat / "Legacy/box/new.png"
        legacy_backup = bk / "game-box/Legacy/new.png"
        legacy_cover.parent.mkdir(parents=True)
        legacy_backup.parent.mkdir(parents=True)
        legacy_cover.write_bytes(raw_png(2))
        legacy_backup.write_bytes(raw_png(1))
        source = Path(__file__).resolve().parents[1] / "companion"
        nrv = (source / "nrv_state.py").read_text().replace(
            'STORAGE = Path("/run/muos/storage")', f'STORAGE = Path({str(storage)!r})')
        (comp / "nrv_state.py").write_text(nrv)
        helper = (source / "nrv_task.sh").read_text().replace("/run/muos/storage", str(storage))
        helper += """
nrv_cleanup_legacy_tasks() { :; }
nrv_prepare_backups() { :; }
nrv_stop_coll_daemon() { :; }
nrv_mark_frontend_reload() { :; }
nrv_cleanup_hub_tasks() { :; }
"""
        (comp / "nrv_task.sh").write_text(helper)
        (comp / "i18n.sh").write_bytes((source / "i18n.sh").read_bytes())
        script = next((source / "scripts/tasks").glob("3.*")).read_text()
        script = "\n".join(line for line in script.splitlines() if not line.startswith(". /opt/"))
        script = script.replace("/run/muos/storage", str(storage)).replace(
            "/run/neoretro-companion", str(self.root / "run")).replace("/opt/muos/config", str(self.root / "config"))
        driver = """
TASK_BEGIN() { :; }
TASK_STATUS() { :; }
TASK_ERROR() { echo "$1" >&2; }
TASK_COMPLETE() { :; }
TASK_PROMPT() { nrv_tr opt_uninst; }
sync() { :; }
"""
        subprocess.run(["sh", "-c", driver + script], check=True, capture_output=True, timeout=10)
        self.assertEqual(game.read_bytes(), b"original cover")
        self.assertEqual(light.read_bytes(), b"existing light cover")
        self.assertFalse(dark.exists())
        self.assertFalse(folder.exists())
        self.assertEqual(legacy_cover.read_bytes(), raw_png(2))
        saved = list((storage / "init").glob("neoretro-companion-backup.*/data/.preserved-originals/game-box/Legacy/new.png"))
        self.assertEqual([path.read_bytes() for path in saved], [raw_png(1)])

    def test_folder_matcher_repeated_does_not_backup_generated(self) -> None:
        cards = self.root / "cards/640x480"
        for mode in ("dark", "light"):
            (cards / mode).mkdir(parents=True)
            (cards / mode / "gb.png").write_bytes(mode.encode())
        with (mock.patch.object(folders, "CAT_FOLDER", self.cat / "Folder"),
              mock.patch.object(folders, "BK_DIR", self.bk),
              mock.patch.object(folders, "BACKUP_DIR", self.bk / "Folder"),
              mock.patch.object(folders, "CARDS_ROOT", cards.parent),
              mock.patch.object(folders, "CONTENT_INFO", self.root / "none"),
              mock.patch.object(folders, "ROM_ROOTS", ()),
              mock.patch.object(folders, "detect_res", return_value="640x480"),
              mock.patch.object(folders, "active_is_light", return_value=False),
              mock.patch.object(state, "read_active_theme_name", return_value=None)):
            folders.match_and_install()
            folders.match_and_install()
        self.assertFalse((self.bk / "Folder/box/GB.png").exists())
        state.cleanup_generated_art(self.cat, self.bk)
        self.assertFalse((self.cat / "Folder/box/GB.png").exists())


if __name__ == "__main__":
    unittest.main()
