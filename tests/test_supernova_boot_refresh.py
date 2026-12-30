import os
import subprocess
import tempfile
import unittest
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[1] / "companion/scripts/init/neoretro-daynight.sh"


class BootThemeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.store = root / "storage"
        self.opt = root / "opt/muos"
        (self.opt / "script/var").mkdir(parents=True)
        (self.opt / "script/var/func.sh").write_text('''
mktemp() {
    _tmp=$(command mktemp "$@") || return 1
    [ -z "${CHANGE_AT_MKTEMP:-}" ] || printf %s "$CHANGE_AT_MKTEMP" > "$ACTIVE"
    printf '%s\\n' "$_tmp"
}
mv() {
    [ "$1" != -f ] || shift
    printf %s "$1" > "$TEMP_LOG"
    cat "$ACTIVE" > "$BEFORE_MV"
    command mv "$@"
}
''')
        self.comp = self.store / "hook/startup/neoretro-companion"
        self.comp.mkdir(parents=True)
        backup = self.store / "hook/neoretro-companion-backup"
        backup.mkdir()
        (backup / "state.json").write_text("{}")
        (backup.parent / ".neoretro-companion-backup-imported").write_text("1\n")
        (self.comp / "config.env.default").write_text('ENABLE_DAYNIGHT=0\nDAY_START=7\nNIGHT_START=20\n')
        (self.comp / "config.env").write_text("ENABLE_DAYNIGHT=1\n")
        for theme in ("NeoRetro-Light", "NeoRetro-Dark"):
            (self.store / "theme" / theme).mkdir(parents=True)
        (self.opt / "config/theme").mkdir(parents=True)
        (self.opt / "config/system").mkdir(parents=True)
        (self.opt / "config/system/version").write_text("2612\n")
        self.active = self.opt / "config/theme/active"
        self.active.write_text("NeoRetro-Light")
        (self.comp / "nrv_task.sh").write_text('''
nrv_active_theme() { case "$(cat "$ACTIVE")" in NeoRetro-Light|NeoRetro-Dark) cat "$ACTIVE" ;; *) return 1 ;; esac; }
nrv_prepare_config() {
    cat "$ACTIVE" > "$PREPARE_SAW"
    [ -z "${CHANGE_THEME:-}" ] || printf %s "$CHANGE_THEME" > "$ACTIVE"
    [ -z "${CHANGE_CONFIG:-}" ] || printf '%s\n' "$CHANGE_CONFIG" > "$CONFIG"
    [ -z "${CHANGE_DEFAULT:-}" ] || printf '%s\n' "$CHANGE_DEFAULT" > "$DEFAULT_CONFIG"
    return "${PREPARE_RC:-0}"
}
nrv_cleanup_legacy_tasks() { :; }
''')
        source = SOURCE.read_text().replace("/run/muos/storage/init/neoretro-companion-backup", "/run/muos/storage/hook/neoretro-companion-backup")
        source = source.replace("/run/muos/storage/init/", "/run/muos/storage/hook/startup/")
        source = source.replace("/opt/muos/frontend/murgb", "/opt/muos/frontend/tool/murgb")
        source = source.replace("/run/muos/storage", str(self.store)).replace("/opt/muos", str(self.opt))
        source = source.replace('HOUR=$(date +%H | sed \'s/^0//\')', 'HOUR=22')
        source = source.replace('# Sync catalogue boxart whenever theme OR tracked catalogue mode differs',
                                'printf "%s" "$CUR_THEME" > "$ORIGINAL"\nexit 0\n# Sync catalogue boxart whenever theme OR tracked catalogue mode differs')
        self.script = root / "daynight.sh"
        self.script.write_text(source)
        self.env = dict(os.environ, MUOS_HOOK_EVENT="startup", ACTIVE=str(self.active),
                        PREPARE_SAW=str(root / "prepare-saw"), ORIGINAL=str(root / "original"),
                        CONFIG=str(self.comp / "config.env"), DEFAULT_CONFIG=str(self.comp / "config.env.default"),
                        TEMP_LOG=str(root / "temp-log"), BEFORE_MV=str(root / "before-mv"))

    def run_script(self, *args):
        return subprocess.run(["sh", str(self.script), *args], env=self.env, capture_output=True)

    def test_existing_profile_switches_before_prepare_and_preserves_original(self):
        self.assertEqual(self.run_script().returncode, 0)
        self.assertEqual(self.active.read_text(), "NeoRetro-Dark")
        self.assertEqual(Path(self.env["PREPARE_SAW"]).read_text(), "NeoRetro-Dark")
        self.assertEqual(Path(self.env["ORIGINAL"]).read_text(), "NeoRetro-Light")

    def test_theme_write_uses_same_directory_atomic_replacement(self):
        self.assertEqual(self.run_script().returncode, 0)
        temp = Path(self.env["TEMP_LOG"]).read_text()
        self.assertEqual(Path(temp).parent, self.active.parent)
        self.assertEqual(Path(self.env["BEFORE_MV"]).read_text(), "NeoRetro-Light")
        self.assertEqual(self.active.stat().st_mode & 0o777, 0o644)
        self.assertFalse(Path(temp).exists())

    def test_change_during_temp_creation_is_not_overwritten(self):
        self.env["CHANGE_AT_MKTEMP"] = "NeoRetro-Dark-External"
        self.assertNotEqual(self.run_script().returncode, 0)
        self.assertEqual(self.active.read_text(), "NeoRetro-Dark-External")
        self.assertFalse(Path(self.env["TEMP_LOG"]).exists())
        self.assertEqual(list(self.active.parent.glob("active.*")), [])

    def test_failed_prepare_stops_later_changes(self):
        self.env["PREPARE_RC"] = "1"
        self.assertNotEqual(self.run_script().returncode, 0)
        self.assertEqual(self.active.read_text(), "NeoRetro-Dark")
        self.assertFalse(Path(self.env["ORIGINAL"]).exists())

    def test_intervening_user_change_stops_without_overwriting(self):
        for field, value in (("CHANGE_THEME", "NeoRetro-Light"),
                             ("CHANGE_CONFIG", "ENABLE_DAYNIGHT=0"),
                             ("CHANGE_DEFAULT", "ENABLE_DAYNIGHT=0")):
            with self.subTest(field=field):
                self.active.write_text("NeoRetro-Light")
                (self.comp / "config.env").write_text("ENABLE_DAYNIGHT=1\n")
                (self.comp / "config.env.default").write_text("ENABLE_DAYNIGHT=0\nDAY_START=7\nNIGHT_START=20\n")
                self.env[field] = value
                self.assertNotEqual(self.run_script().returncode, 0)
                self.assertEqual(self.active.read_text(), "NeoRetro-Light" if field == "CHANGE_THEME" else "NeoRetro-Dark")
                self.assertFalse(Path(self.env["ORIGINAL"]).exists())
                del self.env[field]

    def test_missing_import_or_manual_call_prepares_first(self):
        (self.store / "hook/.neoretro-companion-backup-imported").unlink()
        self.assertEqual(self.run_script().returncode, 0)
        self.assertEqual(Path(self.env["PREPARE_SAW"]).read_text(), "NeoRetro-Light")

    def test_disabled_schedule_does_not_change_theme(self):
        (self.comp / "config.env").write_text("ENABLE_DAYNIGHT=0\n")
        self.assertEqual(self.run_script().returncode, 0)
        self.assertEqual(self.active.read_text(), "NeoRetro-Light")

    def test_invalid_schedule_and_other_version_prepare_before_change(self):
        (self.comp / "config.env").write_text("ENABLE_DAYNIGHT=1\nNIGHT_START=invalid\n")
        self.assertEqual(self.run_script().returncode, 0)
        self.assertEqual(Path(self.env["PREPARE_SAW"]).read_text(), "NeoRetro-Light")
        self.active.write_text("NeoRetro-Light")
        (self.comp / "config.env").write_text("ENABLE_DAYNIGHT=1\n")
        (self.opt / "config/system/version").write_text("2606\n")
        self.assertEqual(self.run_script().returncode, 0)
        self.assertEqual(Path(self.env["PREPARE_SAW"]).read_text(), "NeoRetro-Light")

    def test_manual_call_prepares_first(self):
        self.assertEqual(self.run_script("dark").returncode, 0)
        self.assertEqual(Path(self.env["PREPARE_SAW"]).read_text(), "NeoRetro-Light")

    def test_missing_theme_and_non_neoretro_are_untouched(self):
        (self.store / "theme/NeoRetro-Dark").rmdir()
        self.assertEqual(self.run_script().returncode, 0)
        self.assertEqual(self.active.read_text(), "NeoRetro-Light")
        self.active.write_text("MustardOS")
        self.assertEqual(self.run_script().returncode, 0)
        self.assertEqual(self.active.read_text(), "MustardOS")

    def test_symlink_config_uses_existing_preparation_path(self):
        cfg = self.comp / "config.env"
        cfg.unlink()
        cfg.symlink_to(self.comp / "config.env.default")
        self.env["PREPARE_RC"] = "1"
        self.assertNotEqual(self.run_script().returncode, 0)
        self.assertEqual(self.active.read_text(), "NeoRetro-Light")


if __name__ == "__main__":
    unittest.main()
