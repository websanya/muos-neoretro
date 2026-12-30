"""Supernova storage and layout contracts on a disposable card."""

from __future__ import annotations

import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "companion"))

import boxart_geometry as geometry  # noqa: E402
import carousel_grid_builder as grid  # noqa: E402
import nrv_state as state  # noqa: E402


class SupernovaCompanionTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.store = self.root / "storage"
        self.cfg = self.store / "hook/startup/neoretro-companion/config.env"
        self.mounts = self.root / "mnt"
        self.card = self.mounts / "mmc/MUOS"
        self.old = self.card / "init/neoretro-companion/config.env"
        self.cfg.parent.mkdir(parents=True)
        self.old.parent.mkdir(parents=True)
        (self.store / "init").mkdir()
        (self.card / "hook").mkdir()
        (self.store / "mount_ready").touch()
        (self.store / "bindmap").write_text(f"hook|ROM|{self.card}/hook\n")
        self.old.write_text("DAY_START=9\n# custom\n")
        self.version = self.root / "version"
        self.version.write_text("2612_SUPERNOVA")

    def test_backup_survives_reboot_outside_startup(self) -> None:
        for folder, expected in (("init", "init/neoretro-companion-backup"),
                                 ("hook/startup", "hook/neoretro-companion-backup")):
            path = self.store / folder / "neoretro-companion/nrv_state.py"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((ROOT / "companion/nrv_state.py").read_bytes())
            self.assertEqual(runpy.run_path(str(path))["BK_DIR"], state.STORAGE / expected)

    def test_backup_migration_preserves_sources_and_runs_only_once(self) -> None:
        source = self.store / "backup/neoretro-companion"
        dest = self.store / "init/neoretro-companion-backup"
        (source / "rgb-settings").mkdir(parents=True)
        (source / "retroarch_orig.json").write_text("original")
        (source / "rgb-settings/bright_l").write_text("42")
        state.migrate_backups(self.store, self.mounts, hook_install=False)
        self.assertEqual((dest / "retroarch_orig.json").read_text(), "original")
        self.assertEqual((dest / "rgb-settings/bright_l").read_text(), "42")
        self.assertTrue(source.is_dir())
        (dest / "retroarch_orig.json").write_text("new")
        state.migrate_backups(self.store, self.mounts, hook_install=False)
        self.assertEqual((dest / "retroarch_orig.json").read_text(), "new")
        import shutil
        shutil.rmtree(dest)
        state.migrate_backups(self.store, self.mounts, hook_install=False)
        self.assertFalse(dest.exists())

    def test_supernova_imports_only_selected_cards_backups(self) -> None:
        source = self.card / "init/neoretro-companion-backup"
        source.mkdir(parents=True)
        (source / "retroarch_orig.json").write_text("original")
        dest = self.store / "hook/neoretro-companion-backup"
        state.migrate_backups(self.store, self.mounts, hook_install=True)
        self.assertEqual((dest / ".legacy-settings/retroarch_orig.json").read_text(), "original")
        self.assertFalse((dest / "retroarch_orig.json").exists())
        self.assertTrue(source.is_dir())

    def test_supernova_quarantines_old_os_snapshots_only(self) -> None:
        source = self.card / "init/neoretro-companion-backup"
        (source / "rgb-settings").mkdir(parents=True)
        (source / "game-box/GB").mkdir(parents=True)
        original = {"explore_mode": "carousel", "visual_overrides": {"gridmodecontent": {"orig": 1}},
                    "scan_cache": {"root": "old"}, "profile": "keep"}
        (source / "state.json").write_text(json.dumps(original))
        for name in ("GridModeContent.Orig", "boxart.absent", "user_init.orig", "retroarch_orig.json",
                     "retroarch.cfg.orig", "ozone_omarchy.cfg.orig", "power_sleep_backup.json"):
            (source / name).write_text("old")
        (source / "rgb-settings/bright_l").write_text("old")
        (source / "game-box/GB/game.png").write_text("cover")
        (source / "unrelated.orig").write_text("keep")
        state.migrate_backups(self.store, self.mounts, hook_install=True)
        dest = self.store / "hook/neoretro-companion-backup"
        archive = dest / ".legacy-settings"
        self.assertEqual(json.loads((archive / "state.json").read_text()), original)
        self.assertEqual(json.loads((dest / "state.json").read_text()), {"explore_mode": "carousel", "profile": "keep"})
        for name in ("GridModeContent.Orig", "boxart.absent", "user_init.orig", "retroarch_orig.json",
                     "retroarch.cfg.orig", "ozone_omarchy.cfg.orig", "power_sleep_backup.json", "rgb-settings"):
            self.assertTrue((archive / name).exists(), name)
            self.assertFalse((dest / name).exists(), name)
        self.assertEqual((dest / "game-box/GB/game.png").read_text(), "cover")
        self.assertEqual((dest / "unrelated.orig").read_text(), "keep")
        self.assertEqual(json.loads((source / "state.json").read_text()), original)

    def test_supernova_restore_uses_the_new_visual_settings(self) -> None:
        source = self.card / "init/neoretro-companion-backup"
        source.mkdir(parents=True)
        key = "gridmodecontent"
        visual = self.root / "visual"
        visual.mkdir()
        setting = visual / key
        setting.write_text("1")
        with mock.patch.object(grid, "BK_DIR", source):
            grid._set_visual_setting(setting, key, 1)

        setting.write_text("0")
        dest = self.store / "hook/neoretro-companion-backup"
        state.migrate_backups(self.store, self.mounts, hook_install=True)
        with mock.patch.object(grid, "BK_DIR", dest):
            grid._set_visual_setting(setting, key, 1)
        self.assertEqual(setting.read_text(), "1")
        state.migrate_backups(self.store, self.mounts, hook_install=True)
        geometry.restore(visual, dest)
        self.assertEqual(setting.read_text(), "0")
        self.assertEqual((source / f"{key}.orig").read_text(), "1")

    def test_supernova_invalid_state_and_archive_conflicts_fail_closed(self) -> None:
        source = self.card / "init/neoretro-companion-backup"
        source.mkdir(parents=True)
        dest = self.store / "hook/neoretro-companion-backup"
        marker = self.store / "hook/.neoretro-companion-backup-imported"
        for data in ("{", "[]", '{"visual_overrides": []}'):
            (source / "state.json").write_text(data)
            with self.assertRaises((OSError, ValueError)):
                state.migrate_backups(self.store, self.mounts, hook_install=True)
            self.assertFalse(dest.exists())
            self.assertFalse(marker.exists())
            self.assertEqual((source / "state.json").read_text(), data)
        (source / "state.json").unlink()
        (source / ".LEGACY-SETTINGS").mkdir()
        with self.assertRaises(OSError):
            state.migrate_backups(self.store, self.mounts, hook_install=True)
        self.assertFalse(dest.exists())
        self.assertFalse(marker.exists())

    def test_supernova_rejects_backup_links_and_case_collisions(self) -> None:
        source = self.card / "init/neoretro-companion-backup"
        source.mkdir(parents=True)
        marker = self.store / "hook/.neoretro-companion-backup-imported"
        dest = self.store / "hook/neoretro-companion-backup"
        (source / "gridmodecontent.orig").symlink_to(self.old)
        with self.assertRaises(OSError):
            state.migrate_backups(self.store, self.mounts, hook_install=True)
        self.assertFalse(dest.exists())
        self.assertFalse(marker.exists())
        (source / "gridmodecontent.orig").unlink()
        (source / "gridmodecontent.orig").write_text("1")
        if not (source / "GRIDMODECONTENT.ORIG").exists():
            (source / "GRIDMODECONTENT.ORIG").write_text("0")
            with self.assertRaises(OSError):
                state.migrate_backups(self.store, self.mounts, hook_install=True)
            self.assertFalse(dest.exists())
            self.assertFalse(marker.exists())

    def test_existing_hook_backup_is_untouched(self) -> None:
        dest = self.store / "hook/neoretro-companion-backup"
        dest.mkdir()
        (dest / "gridmodecontent.orig").write_text("current")
        state.migrate_backups(self.store, self.mounts, hook_install=True)
        self.assertEqual((dest / "gridmodecontent.orig").read_text(), "current")
        self.assertFalse((dest / ".legacy-settings").exists())

    def test_backup_migration_refuses_symlinks_and_preserves_existing_destination(self) -> None:
        source = self.store / "backup/neoretro-companion"
        source.mkdir(parents=True)
        (source / "evil").symlink_to(self.old)
        dest = self.store / "init/neoretro-companion-backup"
        with self.assertRaises(OSError):
            state.migrate_backups(self.store, self.mounts, hook_install=False)
        self.assertFalse(dest.exists())
        (source / "evil").unlink()
        (source / "original").touch()
        dest.mkdir(parents=True)
        (dest / "keep").write_text("current")
        state.migrate_backups(self.store, self.mounts, hook_install=False)
        self.assertEqual((dest / "keep").read_text(), "current")
        self.assertFalse((dest / "original").exists())

    def test_existing_backup_keeps_volatile_originals_in_separate_archive(self) -> None:
        source = self.store / "backup/neoretro-companion"
        dest = self.store / "init/neoretro-companion-backup"
        source.mkdir(parents=True)
        dest.mkdir(parents=True)
        (source / "retroarch_orig.json").write_text("old")
        (dest / "retroarch_orig.json").write_text("current")
        state.migrate_backups(self.store, self.mounts, hook_install=False)
        archives = list(dest.parent.glob("neoretro-companion-backup.legacy-*/data/retroarch_orig.json"))
        self.assertEqual([p.read_text() for p in archives], ["old"])
        self.assertEqual((dest / "retroarch_orig.json").read_text(), "current")
        state.migrate_backups(self.store, self.mounts, hook_install=False)
        self.assertEqual(len(list(dest.parent.glob("neoretro-companion-backup.legacy-*"))), 1)

    def test_import_never_replaces_colliding_stage_entry(self) -> None:
        source = self.store / "backup/neoretro-companion"
        source.mkdir(parents=True)
        (source / "game.png").write_bytes(b"second")
        target = self.store / "scratch"
        target.mkdir()
        (target / "game.png").write_bytes(b"first")
        with self.assertRaises(FileExistsError):
            state._copy_backup_contents(source, target)
        self.assertEqual((target / "game.png").read_bytes(), b"first")
        self.assertEqual((source / "game.png").read_bytes(), b"second")

    def test_backup_marker_waits_for_durable_files(self) -> None:
        source = self.store / "backup/neoretro-companion"
        source.mkdir(parents=True)
        (source / "save").write_bytes(b"original")
        marker = self.store / "init/.neoretro-companion-backup-imported"
        with mock.patch.object(state.os, "sync", side_effect=OSError("cannot flush")):
            with self.assertRaises(OSError):
                state.migrate_backups(self.store, self.mounts, hook_install=False)
        self.assertFalse(marker.exists())
        self.assertEqual((source / "save").read_bytes(), b"original")

    def test_failed_backup_copy_is_retryable(self) -> None:
        source = self.store / "backup/neoretro-companion"
        source.mkdir(parents=True)
        (source / "retroarch_orig.json").write_text("old")
        dest = self.store / "init/neoretro-companion-backup"
        with mock.patch.object(state.shutil, "copyfileobj", side_effect=OSError("disk error")):
            with self.assertRaises(OSError):
                state.migrate_backups(self.store, self.mounts, hook_install=False)
        self.assertTrue(source.is_dir())
        self.assertFalse(dest.exists())
        state.migrate_backups(self.store, self.mounts, hook_install=False)
        self.assertEqual((dest / "retroarch_orig.json").read_text(), "old")

    def test_supernova_uninstall_does_not_reimport_stale_backups(self) -> None:
        import shutil
        source = self.card / "init/neoretro-companion-backup"
        source.mkdir(parents=True)
        (source / "retroarch_orig.json").write_text("old")
        dest = self.store / "hook/neoretro-companion-backup"
        state.migrate_backups(self.store, self.mounts, hook_install=True)
        shutil.rmtree(dest)
        state.migrate_backups(self.store, self.mounts, hook_install=True)
        self.assertFalse(dest.exists())

    def test_only_settings_migrate_once(self) -> None:
        self.old.with_name("obsolete.sh").touch()
        state.migrate_startup_config(self.store, self.mounts)
        self.assertEqual(self.cfg.read_bytes(), self.old.read_bytes())
        self.assertFalse(self.cfg.with_name("obsolete.sh").exists())
        self.cfg.write_text("DAY_START=11")
        state.migrate_startup_config(self.store, self.mounts)
        self.assertEqual(self.cfg.read_text(), "DAY_START=11")

    def test_legacy_config_on_card_selected_by_hook_bindmap(self) -> None:
        card = self.root / "mnt/sdcard/MUOS"
        (card / "hook").mkdir(parents=True)
        legacy = card / "init/neoretro-companion/config.env"
        legacy.parent.mkdir(parents=True)
        self.old.rename(legacy)
        (self.store / "bindmap").write_text(f"hook|SDCARD|{card}/hook\n")
        state.migrate_startup_config(self.store, self.root / "mnt")
        self.assertEqual(self.cfg.read_bytes(), legacy.read_bytes())

    def test_unready_card_never_creates_settings(self) -> None:
        for path in (self.store / "mount_ready", self.store / "bindmap", self.card / "hook"):
            with self.subTest(path=path):
                path.rename(self.root / "pending")
                with self.assertRaises(OSError):
                    state.migrate_startup_config(self.store, self.mounts)
                self.assertFalse(self.cfg.exists())
                (self.root / "pending").rename(path)
        state.migrate_startup_config(self.store, self.mounts)
        self.assertEqual(self.cfg.read_bytes(), self.old.read_bytes())

    def test_failed_cover_restore_keeps_task_and_backup_for_retry(self) -> None:
        self._retry_uninstall(expected_user_init="0")

    def test_uninstall_preserves_observer_startup(self) -> None:
        observer = self.cfg.parent.parent / "muos-observer-push.sh"
        observer.write_text("#!/bin/sh\nexit 1\n")
        self._retry_uninstall(expected_user_init="1")
        self.assertEqual(observer.read_text(), "#!/bin/sh\nexit 1\n")

    def test_uninstall_restores_enabled_user_init_with_observer(self) -> None:
        observer = self.cfg.parent.parent / "muos-observer-push.sh"
        observer.write_text("#!/bin/sh\nexit 1\n")
        self._retry_uninstall(expected_user_init="1", orig_user_init="1")

    def test_uninstall_ignores_empty_observer(self) -> None:
        (self.cfg.parent.parent / "muos-observer-push.sh").touch()
        self._retry_uninstall(expected_user_init="0")

    def test_uninstall_ignores_linked_observer(self) -> None:
        (self.cfg.parent.parent / "muos-observer-push.sh").symlink_to(self.old)
        self._retry_uninstall(expected_user_init="0")

    def _retry_uninstall(self, expected_user_init: str, orig_user_init: str = "0") -> None:
        comp = self.cfg.parent
        source = ROOT / "companion"
        task = next((source / "scripts/tasks").glob("3.*"))
        backup = self.store / "hook/neoretro-companion-backup/game-box/GB/game.png"
        cover = self.store / "info/catalogue/GB/box/game.png"
        for path, data in ((backup, b"original"), (cover, b"framed")):
            path.parent.mkdir(parents=True)
            path.write_bytes(data)
        launcher = comp.parent / "neoretro-daynight.sh"
        launcher.touch()
        substitutions = (
            ("/run/muos/storage/init/neoretro-companion-backup", str(backup.parents[2])),
            ("/run/muos/storage/init/", str(comp.parent) + "/"),
            ("/run/muos/storage", str(self.store)), ("/run/neoretro-companion", str(self.root / "run")),
            ("/opt/muos/config", str(self.root / "config")),
        )
        script = "\n".join(line for line in task.read_text().splitlines() if not line.startswith(". /opt/"))
        helper = (source / "nrv_task.sh").read_text()
        for original, new in substitutions:
            helper = helper.replace(original, new)
            script = script.replace(original, new)
        (comp / "nrv_task.sh").write_text(helper + """
nrv_cleanup_legacy_tasks() { :; }
nrv_prepare_backups() { :; }
nrv_stop_coll_daemon() { :; }
nrv_mark_frontend_reload() { :; }
nrv_cleanup_hub_tasks() { :; }
""")
        (comp / "i18n.sh").write_bytes((source / "i18n.sh").read_bytes())
        nrv = (source / "nrv_state.py").read_text().replace(
            'STORAGE = Path("/run/muos/storage")', f'STORAGE = Path({str(self.store)!r})')
        (comp / "nrv_state.py").write_text(nrv)
        driver = """
TASK_BEGIN() { :; }
TASK_STATUS() { :; }
TASK_ERROR() { echo "$1"; }
TASK_COMPLETE() { :; }
TASK_PROMPT() { nrv_tr opt_uninst; }
sync() { :; }
"""
        failed = subprocess.run(["sh", "-c", driver + "cp() { return 1; }\n" + script],
                                capture_output=True, text=True, timeout=5)
        self.assertNotEqual(failed.returncode, 0)
        self.assertIn("restore_failed", failed.stdout)
        self.assertEqual(cover.read_bytes(), b"framed")
        self.assertTrue(launcher.exists())
        self.assertTrue(backup.exists())
        user_init = self.root / "config/settings/advanced/user_init"
        user_init.parent.mkdir(parents=True, exist_ok=True)
        user_init.write_text("1")
        (backup.parents[2] / "user_init.orig").write_text(orig_user_init)
        subprocess.run(["sh", "-c", driver + script], check=True, timeout=5)
        self.assertEqual(user_init.read_text(), expected_user_init)
        self.assertEqual(cover.read_bytes(), b"original")
        self.assertFalse(backup.exists())
        self.assertFalse(launcher.exists())

    def test_backup_retirement_preserves_skipped_data_across_installations(self) -> None:
        backup = self.store / "hook/neoretro-companion-backup"
        helper = ROOT / "companion/nrv_task.sh"
        command = ["sh", "-c", '. "$1"; NRV_BK_DIR=$2; nrv_retire_backups', "test", str(helper), str(backup)]
        for old in ("first", "second"):
            backup.mkdir()
            (backup / "retroarch_orig.json").write_text(old)
            subprocess.run(command, check=True)
            self.assertFalse(backup.exists())
        saved = self.store.glob("hook/neoretro-companion-backup.*/data/retroarch_orig.json")
        self.assertEqual(sorted(p.read_text() for p in saved), ["first", "second"])
        backup.symlink_to(self.old.parent)
        self.assertNotEqual(subprocess.run(command).returncode, 0)
        self.assertTrue(self.old.is_file())

    def test_migrated_foreign_target_and_symlink_are_never_activated(self) -> None:
        active = self.root / "active"
        active.write_text("NeoRetro Dark")
        comp = self.store / "init/neoretro-companion"
        comp.mkdir(parents=True)
        helper = (ROOT / "companion/nrv_task.sh").read_text().replace("/opt/muos/config/theme/active", str(active))
        (comp / "nrv_task.sh").write_text(helper + "\nnrv_cleanup_legacy_tasks() { :; }\n")
        theme = self.store / "theme"
        (theme / "NeoRetro Dark").mkdir(parents=True)
        other = theme / "Custom"
        (other / "alternate").mkdir(parents=True)
        (other / "alternate/Light.ini").touch()
        (theme / "NeoRetro Light").symlink_to(other)
        body = (ROOT / "companion/scripts/init/neoretro-daynight.sh").read_text()
        body = body.replace("/run/muos/storage", str(self.store)).replace("/opt/muos/config/theme/active", str(active))
        body = "\n".join(line for line in body.splitlines() if not line.startswith(". /opt/"))
        for target in ("Custom", "NeoRetro Light"):
            (comp / "config.env").write_text(f'THEME_LIGHT="{target}"\n')
            result = subprocess.run(["sh", "-c", body, "daynight", "light"], timeout=4)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(active.read_text(), "NeoRetro Dark")
            self.assertFalse((other / "active.txt").exists())

    def test_refuse_symlinked_config_or_parent(self) -> None:
        outside = self.root / "outside"
        outside.write_text("DAY_START=10")
        for path in (self.cfg, self.old, self.old.parent, self.cfg.parent):
            with self.subTest(path=path):
                saved = path.with_suffix(".original")
                if path.exists():
                    path.rename(saved)
                path.symlink_to(outside if path.suffix else self.root)
                with self.assertRaises(OSError):
                    state.migrate_startup_config(self.store, self.mounts)
                path.unlink()
                if saved.exists():
                    saved.rename(path)
                self.assertFalse(self.cfg.exists())
                self.assertEqual(outside.read_text(), "DAY_START=10")

    def test_explore_override_prevents_writes_and_repair(self) -> None:
        layout = self.store / "info/layout/global.json"
        layout.parent.mkdir(parents=True)
        layout.write_text('{"explore":{"style":2}}')
        with (mock.patch.object(grid, "STORAGE", self.store),
              mock.patch.object(state, "MUOS_VERSION_DEFAULT", self.version),
              mock.patch.object(grid, "_ensure_neoretro_active"),
              mock.patch.object(grid, "BK_DIR", self.root / "bk"),
              mock.patch.object(grid, "_set_visual_setting") as write,
              mock.patch.object(grid, "swap_explore_layout") as swap,
              mock.patch.object(grid, "manage_nogrid") as markers,
              mock.patch.object(grid, "_restore_visual_setting")):
            for action in (lambda: grid.apply_mode("list"), grid.repair_explore):
                with self.assertRaisesRegex(ValueError, "Theme Default"):
                    action()
            write.assert_not_called()
            swap.assert_not_called()
            markers.assert_not_called()
            self.assertFalse(grid.BK_DIR.exists())
        for data in ('{}', '{"history":{"style":1}}', '{"explore":{"style":0}}'):
            layout.write_text(data)
            self.assertFalse(state.explore_layout_warning(self.store, self.version))
        layout.write_text('{"explore":{"style":1}}')
        self.version.write_text("2606.0")
        self.assertFalse(state.explore_layout_warning(self.store, self.version))

    def test_foreign_theme_stops_boot_and_forced_toggle_before_cleanup(self) -> None:
        active = self.root / "active"
        active.write_text("NeoRetro Dark Extra")
        comp = self.store / "init/neoretro-companion"
        comp.mkdir(parents=True)
        helper = (ROOT / "companion/nrv_task.sh").read_text().replace("/opt/muos/config/theme/active", str(active))
        marker = self.root / "called"
        (comp / "nrv_task.sh").write_text(helper + f'\nnrv_cleanup_legacy_tasks() {{ touch "{marker}"; }}\n')
        for script in (ROOT / "companion/scripts/init").glob("*.sh"):
            body = script.read_text().replace("/run/muos/storage", str(self.store))
            body = body.replace("/opt/muos/config/theme/active", str(active))
            body = "\n".join(line for line in body.splitlines() if not line.startswith(". /opt/"))
            result = subprocess.run(["sh", "-c", body, str(script), "light"], timeout=4)
            self.assertEqual(result.returncode, 1 if "daynight" in script.name else 0)
            self.assertFalse(marker.exists())
