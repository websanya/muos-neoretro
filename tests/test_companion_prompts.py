#!/usr/bin/env python3
"""Tests for TASK_OPTION_MAX = 4 compliance, extracted shell scripts, and pagination in Companion prompts."""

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

SAFE_LAST_OPTIONS = {"Cancel", "Back", "No", "None", "Off", "Done", "Done / Auto Fill"}
SHELLS = tuple(sh for sh in ("sh", "dash") if shutil.which(sh))


def load_companion_scripts() -> dict[str, Path]:
    scripts: dict[str, Path] = {}
    for p in sorted(SCRIPTS_ROOT.rglob("*.sh")):
        scripts[p.relative_to(SCRIPTS_ROOT).as_posix()] = p
    scripts["prompt_pager.sh"] = PROMPT_PAGER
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
        self.assertGreaterEqual(len(scripts), 11)
        for name, path in scripts.items():
            with self.subTest(script=name):
                res = subprocess.run(["sh", "-n", str(path)], capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, f"sh -n failed for {name}: {res.stderr}")

    def test_every_literal_task_prompt_has_at_most_four_options_and_safe_cancel(self) -> None:
        scripts = load_companion_scripts()
        prompt_count = 0
        for name, path in scripts.items():
            if name == "prompt_pager.sh":
                continue
            body = path.read_text(encoding="utf-8")
            for args in extract_task_prompt_calls(body):
                prompt_count += 1
                self.assertGreaterEqual(len(args), 7, f"{name}: malformed TASK_PROMPT {args}")
                options_raw = args[5]
                if "$" in options_raw:
                    self.fail(f"{name}: unpaginated dynamic TASK_PROMPT options: {options_raw!r}")
                opts = options_raw.split("|")
                with self.subTest(script=name, prompt_id=args[1]):
                    self.assertLessEqual(
                        len(opts),
                        4,
                        f"{name} ({args[1]}) has {len(opts)} options (> 4, truncated by TASK_OPTION_MAX): {opts}",
                    )
                    self.assertIn(
                        opts[-1],
                        SAFE_LAST_OPTIONS,
                        f"{name} ({args[1]}) last option {opts[-1]!r} is not safe when user presses B",
                    )
        self.assertGreaterEqual(prompt_count, 18)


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
    # Nav button is always second-to-last on paginated pages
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

                    # Unknown/stale answer not on current page -> safe Cancel!
                    pick_bad, status_bad, _calls_bad = self._run_pager(shell, items, ["RAW:Stale Item"], cancel_label="Cancel")
                    self.assertEqual(pick_bad, "Cancel")
                    self.assertEqual(status_bad, "cancel")

    def test_paginated_lists_show_first_page_on_last_and_validate_membership(self) -> None:
        for shell in SHELLS:
            for count in (4, 5, 8):
                items = [f"Item {i}" for i in range(1, count + 1)]
                total_pages = (count + 1) // 2
                with self.subTest(shell=shell, count=count):
                    actions = ["NEXT"] * total_pages + ["NEXT", "IDX:0"]
                    pick, status, calls = self._run_pager(shell, items, actions, cancel_label="Done / Auto Fill")
                    self.assertEqual(pick, "Item 3")
                    self.assertEqual(status, "ok")
                    self.assertEqual(len(calls), total_pages + 2)
                    for call in calls:
                        opts = call["opts"]
                        self.assertLessEqual(len(opts), 4)
                        self.assertEqual(opts[-1], "Done / Auto Fill")
                    # First page uses "Next", last page uses "First page"
                    self.assertEqual(calls[0]["opts"][-2], "Next")
                    self.assertEqual(calls[total_pages - 1]["opts"][-2], "First page")
                    if count == 5:
                        self.assertEqual(calls[2]["opts"], ["Item 5", "First page", "Done / Auto Fill"])

                    # Stale output from page 1 returned on page 2 -> treated as Cancel!
                    pick_stale, status_stale, _ = self._run_pager(shell, items, ["NEXT", "RAW:Item 1"], cancel_label="Cancel")
                    self.assertEqual(pick_stale, "Cancel")
                    self.assertEqual(status_stale, "cancel")

    def test_collision_when_item_named_next_or_first_page(self) -> None:
        items = ["Next", "Alpha", "Beta", "First page"]
        for shell in SHELLS:
            with self.subTest(shell=shell):
                # Selecting item literally named "Next" works because nav button disambiguates to "Next (1/2)"!
                pick, status, calls = self._run_pager(shell, items, ["IDX:0"], cancel_label="Cancel")
                self.assertEqual(pick, "Next")
                self.assertEqual(status, "ok")
                self.assertEqual(calls[0]["opts"][2], "Next (1/2)")

                # Navigating to page 2 and selecting item literally named "First page" works too!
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
