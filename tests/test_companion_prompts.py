#!/usr/bin/env python3
"""Tests for TASK_OPTION_MAX = 4 compliance, RU/EN i18n, legacy cleanup, and pagination."""

from __future__ import annotations

import json
import re
import shlex
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_ROOT = REPO_ROOT / "companion" / "scripts"
PROMPT_PAGER = REPO_ROOT / "companion" / "prompt_pager.sh"
I18N_SH = REPO_ROOT / "companion" / "i18n.sh"
NRV_TASK_SH = REPO_ROOT / "companion" / "nrv_task.sh"

SAFE_LAST_OPTIONS = {
    "Cancel",
    "Back",
    "No",
    "None",
    "Off",
    "Done",
    "Done / Auto Fill",
    "Exit",
    "Keep Clean Raw Covers",
    "Отмена",
    "Назад",
    "Нет",
    "Выход",
    "Оставить обычные обложки",
    "ОК",
    "OK",
    "Позже",
    "Skip for Now",
}
SHELLS = tuple(sh for sh in ("sh", "dash") if shutil.which(sh))


def load_companion_scripts() -> dict[str, Path]:
    scripts: dict[str, Path] = {}
    for p in sorted(SCRIPTS_ROOT.rglob("*.sh")):
        scripts[p.relative_to(SCRIPTS_ROOT).as_posix()] = p
    scripts["prompt_pager.sh"] = PROMPT_PAGER
    scripts["i18n.sh"] = I18N_SH
    scripts["nrv_task.sh"] = NRV_TASK_SH
    return scripts


def extract_task_prompt_calls(script: str) -> list[list[str]]:
    calls: list[list[str]] = []
    for line in script.splitlines():
        stripped = line.strip()
        if stripped.startswith("#") or "TASK_PROMPT " not in stripped:
            continue
        m = re.search(r"TASK_PROMPT\s+.*", stripped)
        if not m:
            continue
        fragment = m.group(0)
        fragment = re.split(r"\)\s*(?:\|\||&&|;|$)", fragment, maxsplit=1)[0]
        tokens = shlex.split(fragment)
        if tokens and tokens[0] == "TASK_PROMPT":
            calls.append(tokens)
    return calls


class CompanionPromptStaticTest(unittest.TestCase):
    def test_all_companion_shell_scripts_pass_sh_syntax_check(self) -> None:
        scripts = load_companion_scripts()
        self.assertGreaterEqual(len(scripts), 8)
        for name, path in scripts.items():
            with self.subTest(script=name):
                res = subprocess.run(["sh", "-n", str(path)], capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, f"sh -n failed for {name}: {res.stderr}")

    def test_three_hub_task_scripts_exist(self) -> None:
        tasks = sorted(p.name for p in (SCRIPTS_ROOT / "tasks").glob("*.sh"))
        self.assertEqual(
            tasks,
            [
                "1. NeoRetro Setup & Menu.sh",
                "2. NeoRetro - Toggle Dark & Light.sh",
                "3. NeoRetro - Uninstall & Restore.sh",
            ],
        )

    def test_i18n_russian_typography_and_no_pipe_delimiters(self) -> None:
        text = I18N_SH.read_text(encoding="utf-8")
        # Exclude comments when checking typography
        code_lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("#")]
        body = "\n".join(code_lines)
        self.assertNotIn("ё", body)
        self.assertNotIn("Ё", body)
        self.assertNotIn("—", body)
        self.assertNotIn("\u202f", body)
        # Every printf string value inside nrv_tr must contain zero '|' characters
        for m in re.finditer(r'printf\s+"([^"]*)"', body):
            val = m.group(1)
            self.assertNotIn("|", val, f"Pipe delimiter inside i18n string breaks TASK_PROMPT: {val!r}")

    def test_every_task_prompt_has_at_most_four_options_in_en_and_ru(self) -> None:
        scripts = load_companion_scripts()
        prompt_count = 0
        for name, path in scripts.items():
            if name in ("prompt_pager.sh", "i18n.sh", "nrv_task.sh"):
                continue
            body = path.read_text(encoding="utf-8")
            for args in extract_task_prompt_calls(body):
                prompt_count += 1
                self.assertGreaterEqual(len(args), 7, f"{name}: malformed TASK_PROMPT {args}")
                options_raw = args[5]
                opts = options_raw.split("|")
                with self.subTest(script=name, prompt_id=args[1]):
                    self.assertLessEqual(
                        len(opts),
                        4,
                        f"{name} ({args[1]}) has {len(opts)} options (> 4, truncated by TASK_OPTION_MAX): {opts}",
                    )
                    if "$" not in opts[-1]:
                        self.assertIn(opts[-1], SAFE_LAST_OPTIONS)
                    elif opts[-1] not in (
                        "$_l_back", "${_l_back}",
                        "$_l_ex", "${_l_ex}",
                        "$_l_keep", "${_l_keep}",
                        "$_l_cancel", "${_l_cancel}",
                        "$_l_ok", "${_l_ok}",
                        "$_l_sk", "${_l_sk}",
                        "$_opts",
                    ):
                        self.fail(f"{name} ({args[1]}) dynamic last option {opts[-1]!r} is not an approved safe token")
        self.assertGreaterEqual(prompt_count, 10)

        # Verify resolved labels in both EN and RU end in a safe option and stay unique per prompt
        for lang_val, expected_exit, expected_back, expected_keep in (
            ("English", "Exit", "Back", "Keep Clean Raw Covers"),
            ("Russian", "Выход", "Назад", "Оставить обычные обложки"),
        ):
            with tempfile.TemporaryDirectory() as td:
                lf = Path(td) / "language"
                lf.write_text(f"{lang_val}\n", encoding="utf-8")
                res = subprocess.run(
                    [
                        "sh",
                        "-c",
                        f'MUOS_LANG_FILE="{lf}" . "{I18N_SH}"; '
                        'printf "%s|%s|%s|%s\\n" "$(nrv_tr opt_exit)" "$(nrv_tr opt_back)" "$(nrv_tr opt_keep_raw)" "$(nrv_tr opt_uninst)"',
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                ex, bk, kr, _un = res.stdout.strip().split("|")
                self.assertEqual(ex, expected_exit)
                self.assertEqual(bk, expected_back)
                self.assertEqual(kr, expected_keep)

    def test_cleanup_legacy_tasks_removes_old_files_and_skips_symlinks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            tdir = root / "NeoRetro Tasks"
            tdir.mkdir()
            outside = root / "outside.sh"
            outside.write_text("keep\n", encoding="utf-8")

            old_file = tdir / "NeoRetro - Setup & Personalize.sh"
            old_file.write_text("#!/bin/sh\n", encoding="utf-8")
            sym_file = tdir / "NeoRetro - Explore View Mode.sh"
            sym_file.symlink_to(outside)
            hub_file = tdir / "1. NeoRetro Setup & Menu.sh"
            hub_file.write_text("#!/bin/sh\n", encoding="utf-8")

            # Run the actual cleanup function pointed at our temp dir
            src = NRV_TASK_SH.read_text(encoding="utf-8").replace(
                '"/run/muos/storage/task/NeoRetro Tasks"', f'"{tdir}"'
            ).replace('"/mnt/mmc/MUOS/task/NeoRetro Tasks"', '"/nonexistent-nrv-1"').replace(
                '"/mnt/sdcard/MUOS/task/NeoRetro Tasks"', '"/nonexistent-nrv-2"'
            )
            patched = root / "nrv_task_test.sh"
            patched.write_text(src, encoding="utf-8")
            subprocess.run(["sh", "-c", f'. "{patched}"; nrv_cleanup_legacy_tasks'], check=True)

            self.assertFalse(old_file.exists())
            self.assertTrue(sym_file.is_symlink())
            self.assertEqual(outside.read_text(encoding="utf-8"), "keep\n")
            self.assertTrue(hub_file.exists())


class PromptPagerRuntimeTest(unittest.TestCase):
    def _run_pager(
        self,
        shell: str,
        items: list[str],
        actions: list[str],
        cancel_label: str = "Cancel",
    ) -> tuple[str, str, list[dict[str, object]]]:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            act_file = td / "actions.txt"
            log_file = td / "calls.jsonl"
            out_file = td / "pick.txt"
            st_file = td / "status.txt"
            act_file.write_text("\n".join(actions) + ("\n" if actions else ""), encoding="utf-8")
            items_arg = "|".join(items)

            driver = f"""
set -eu
. "{PROMPT_PAGER}"

ACT_FILE="{act_file}"
LOG_FILE="{log_file}"
STEP_FILE="{td}/step.txt"
printf "0" > "$STEP_FILE"

TASK_PROMPT() {{
    _id="$1"
    _type="$2"
    _title="$3"
    _msg="$4"
    _opts="$5"
    _fb="$6"

    _step=$(cat "$STEP_FILE")
    _step=$((_step + 1))
    printf "%s" "$_step" > "$STEP_FILE"

    _act=$(sed -n "${{_step}}p" "$ACT_FILE")
    python3 - "$LOG_FILE" "$_id" "$_title" "$_opts" "$_fb" "$_act" <<'PY'
import json, sys
log_path, pid, title, opts_raw, fb, act = sys.argv[1:7]
opts = opts_raw.split("|")
assert len(opts) <= 4, f"TASK_OPTION_MAX exceeded: {{opts}}"
with open(log_path, "a", encoding="utf-8") as fp:
    fp.write(json.dumps({{"id": pid, "title": title, "opts": opts, "fallback": fb}}) + "\\n")

if act == "B":
    print(opts[-1])
elif act == "NEXT":
    print(opts[-2])
elif act.startswith("IDX:"):
    idx = int(act.split(":", 1)[1])
    print(opts[idx])
elif act.startswith("RAW:"):
    print(act.split(":", 1)[1])
else:
    raise AssertionError(f"Unknown test action: {{act}}")
PY
}}

neoretro_prompt_page "test_id" "Pick One" "Choose:" "$1" "$2"
printf "%s" "$NRV_PROMPT_PICK" > "{out_file}"
printf "%s" "$NRV_PROMPT_STATUS" > "{st_file}"
"""
            subprocess.run([shell, "-c", driver, "pager-test", items_arg, cancel_label], check=True)
            calls = [json.loads(ln) for ln in log_file.read_text(encoding="utf-8").splitlines() if ln.strip()] if log_file.is_file() else []
            pick = out_file.read_text(encoding="utf-8")
            status = st_file.read_text(encoding="utf-8")
            return pick, status, calls

    def test_empty_list_returns_cancel_without_prompt(self) -> None:
        for shell in SHELLS:
            with self.subTest(shell=shell):
                pick, status, calls = self._run_pager(shell, [], [], cancel_label="Cancel")
                self.assertEqual(pick, "Cancel")
                self.assertEqual(status, "cancel")
                self.assertEqual(calls, [])

    def test_small_lists_fit_without_pagination_and_reject_stale_output(self) -> None:
        for shell in SHELLS:
            for count in (1, 2, 3):
                items = [f"Item {i}" for i in range(1, count + 1)]
                with self.subTest(shell=shell, count=count):
                    pick, status, calls = self._run_pager(shell, items, [f"IDX:{count - 1}"], cancel_label="Cancel")
                    self.assertEqual(pick, f"Item {count}")
                    self.assertEqual(status, "ok")
                    self.assertEqual(calls[0]["opts"], items + ["Cancel"])

                    pick_b, status_b, _calls_b = self._run_pager(shell, items, ["B"], cancel_label="Cancel")
                    self.assertEqual(pick_b, "Cancel")
                    self.assertEqual(status_b, "cancel")

                    pick_bad, status_bad, _calls_bad = self._run_pager(shell, items, ["RAW:Stale Item"], cancel_label="Cancel")
                    self.assertEqual(pick_bad, "Cancel")
                    self.assertEqual(status_bad, "cancel")

    def test_uninstall_fails_closed_when_companion_helpers_missing(self) -> None:
        uninst = SCRIPTS_ROOT / "tasks" / "3. NeoRetro - Uninstall & Restore.sh"
        with tempfile.TemporaryDirectory() as td:
            driver = f"""
set -eu
TASK_BEGIN() {{ :; }}
TASK_ERROR() {{ printf "ERR:%s\\n" "$1"; }}
TASK_COMPLETE() {{ printf "DONE:%s\\n" "$1"; }}
TASK_PROMPT() {{ printf "PROMPT_CALLED\\n"; return 0; }}
COMP_DIR="{td}/missing"
"""
            src = uninst.read_text(encoding="utf-8").replace(
                'COMP_DIR="/run/muos/storage/init/neoretro-companion"', f'COMP_DIR="{td}/missing"'
            ).replace(". /opt/muos/script/var/theme.sh 2>/dev/null || true", "").replace(
                ". /opt/muos/script/var/ui.sh 2>/dev/null || true", ""
            )
            res = subprocess.run(["sh", "-c", driver + src], capture_output=True, text=True)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("ERR:missing_companion", res.stdout)
            self.assertNotIn("PROMPT_CALLED", res.stdout)

    def test_daynight_accent_back_does_not_apply_changes(self) -> None:
        hub_src = (SCRIPTS_ROOT / "tasks" / "1. NeoRetro Setup & Menu.sh").read_text(encoding="utf-8")
        self.assertIn(') || return 0', hub_src)
        self.assertNotIn('|| _apick="$_l_rose"', hub_src)
        self.assertIn('"$_l_back"|*) return 0 ;;', hub_src)

    def test_large_list_paginates_wraps_and_uses_safe_labels(self) -> None:
        items = [f"Sys {i}" for i in range(1, 6)]
        for shell in SHELLS:
            with self.subTest(shell=shell):
                pick, status, calls = self._run_pager(shell, items, ["NEXT", "NEXT", "IDX:0"], cancel_label="Cancel")
                self.assertEqual(pick, "Sys 5")
                self.assertEqual(status, "ok")
                self.assertEqual(calls[0]["opts"], ["Sys 1", "Sys 2", "Next", "Cancel"])
                self.assertEqual(calls[1]["opts"], ["Sys 3", "Sys 4", "Next", "Cancel"])
                self.assertEqual(calls[2]["opts"], ["Sys 5", "First page", "Cancel"])

    def test_collision_when_item_named_next_or_first_page(self) -> None:
        items = ["Next", "Alpha", "Beta", "First page"]
        for shell in SHELLS:
            with self.subTest(shell=shell):
                pick, status, calls = self._run_pager(shell, items, ["IDX:0"], cancel_label="Cancel")
                self.assertEqual(pick, "Next")
                self.assertEqual(status, "ok")
                self.assertEqual(calls[0]["opts"][2], "Next (1/2)")

                pick2, status2, calls2 = self._run_pager(shell, items, ["NEXT", "IDX:1"], cancel_label="Cancel")
                self.assertEqual(pick2, "First page")
                self.assertEqual(status2, "ok")
                self.assertEqual(calls2[1]["opts"][2], "First page (1/2)")

    def test_special_characters_not_globbed_or_word_split(self) -> None:
        special = ["Super Mario [USA] *", "Link's Awakening (DX)", "01 - Favorites", "Co-op & Arcade"]
        for shell in SHELLS:
            with self.subTest(shell=shell):
                pick, status, calls = self._run_pager(shell, special, ["NEXT", "IDX:1"], cancel_label="Cancel")
                self.assertEqual(pick, "Co-op & Arcade")
                self.assertEqual(status, "ok")
                self.assertEqual(calls[0]["opts"], ["Super Mario [USA] *", "Link's Awakening (DX)", "Next", "Cancel"])


if __name__ == "__main__":
    unittest.main()
