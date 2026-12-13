#!/usr/bin/env python3
"""Tests for TASK_OPTION_MAX = 4 compliance and pagination in Companion prompts."""

from __future__ import annotations

import ast
import json
import re
import shlex
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BUILD_COMPANION = REPO_ROOT / "tools" / "build-companion.py"
PROMPT_PAGER = REPO_ROOT / "companion" / "prompt_pager.sh"

SAFE_LAST_OPTIONS = {"Cancel", "Back", "No", "None", "Off", "Done / Auto Fill"}
SHELLS = tuple(sh for sh in ("sh", "dash") if shutil.which(sh))


def load_embedded_scripts() -> dict[str, str]:
    tree = ast.parse(BUILD_COMPANION.read_text(encoding="utf-8"), filename=str(BUILD_COMPANION))
    scripts: dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name.endswith("_SH") and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                if "#!/bin/sh" in node.value.value:
                    scripts[name] = node.value.value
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
        # Trim trailing shell glue (`) || ...`)
        fragment = re.split(r"\)\s*(?:\|\||&&|;|$)", fragment, maxsplit=1)[0]
        tokens = shlex.split(fragment)
        if tokens and tokens[0] == "TASK_PROMPT":
            calls.append(tokens)
    return calls


class CompanionPromptStaticTest(unittest.TestCase):
    def test_every_literal_task_prompt_has_at_most_four_options_and_safe_cancel(self) -> None:
        scripts = load_embedded_scripts()
        self.assertGreaterEqual(len(scripts), 9)
        for name, body in scripts.items():
            for args in extract_task_prompt_calls(body):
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


class PromptPagerRuntimeTest(unittest.TestCase):
    def _run_pager(
        self,
        shell: str,
        items: list[str],
        actions: list[str],
        cancel_label: str = "Cancel",
    ) -> tuple[str, list[dict[str, object]]]:
        with tempfile.TemporaryDirectory() as raw:
            td = Path(raw)
            act_file = td / "actions.txt"
            log_file = td / "calls.jsonl"
            out_file = td / "pick.txt"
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
    # Mirrors task_prompt_handle_b(): safe_default(NULL) returns options[option_count - 1]
    print(opts[-1])
elif act.startswith("NEXT"):
    nxt = [o for o in opts if o.startswith("Next (")]
    assert nxt, f"No Next option on {{opts}}"
    print(nxt[0])
elif act.startswith("IDX:"):
    idx = int(act.split(":", 1)[1])
    print(opts[idx])
else:
    raise AssertionError(f"Unknown test action: {{act}}")
PY
}}

neoretro_prompt_page "test_id" "Pick One" "Choose:" "$1" "$2"
printf "%s" "$NRV_PROMPT_PICK" > "{out_file}"
"""
            subprocess.run([shell, "-c", driver, "pager-test", items_arg, cancel_label], check=True)
            calls = [json.loads(ln) for ln in log_file.read_text(encoding="utf-8").splitlines() if ln.strip()] if log_file.is_file() else []
            pick = out_file.read_text(encoding="utf-8")
            return pick, calls

    def test_empty_list_returns_cancel_without_prompt(self) -> None:
        for shell in SHELLS:
            with self.subTest(shell=shell):
                pick, calls = self._run_pager(shell, [], [], cancel_label="Cancel")
                self.assertEqual(pick, "Cancel")
                self.assertEqual(calls, [])

    def test_small_lists_fit_without_pagination(self) -> None:
        for shell in SHELLS:
            for count in (1, 2, 3):
                items = [f"Item {i}" for i in range(1, count + 1)]
                with self.subTest(shell=shell, count=count):
                    pick, calls = self._run_pager(shell, items, [f"IDX:{count - 1}"], cancel_label="Cancel")
                    self.assertEqual(pick, f"Item {count}")
                    self.assertEqual(len(calls), 1)
                    self.assertEqual(calls[0]["opts"], items + ["Cancel"])
                    self.assertLessEqual(len(calls[0]["opts"]), 4)

                    pick_b, calls_b = self._run_pager(shell, items, ["B"], cancel_label="Cancel")
                    self.assertEqual(pick_b, "Cancel")
                    self.assertEqual(calls_b[0]["opts"][-1], "Cancel")

    def test_paginated_lists_navigate_wrap_select_and_cancel_on_b(self) -> None:
        for shell in SHELLS:
            for count in (4, 5, 8):
                items = [f"Item {i}" for i in range(1, count + 1)]
                total_pages = (count + 1) // 2
                with self.subTest(shell=shell, count=count):
                    # Walk through every page, wrap back to page 1, advance to page 2, select first item there
                    actions = ["NEXT"] * total_pages + ["NEXT", "IDX:0"]
                    pick, calls = self._run_pager(shell, items, actions, cancel_label="Done / Auto Fill")
                    self.assertEqual(pick, "Item 3")
                    self.assertEqual(len(calls), total_pages + 2)
                    for idx, call in enumerate(calls):
                        opts = call["opts"]
                        self.assertLessEqual(len(opts), 4)
                        self.assertEqual(opts[-1], "Done / Auto Fill")
                    # Last page on 5-item list has 1 item + Next (3/3) + cancel = 3 options
                    if count == 5:
                        self.assertEqual(calls[2]["opts"], ["Item 5", "Next (3/3)", "Done / Auto Fill"])

                    # Pressing B on page 2 returns cancel_label cleanly
                    pick_b, calls_b = self._run_pager(shell, items, ["NEXT", "B"], cancel_label="Done / Auto Fill")
                    self.assertEqual(pick_b, "Done / Auto Fill")
                    self.assertEqual(len(calls_b), 2)

    def test_special_characters_not_globbed_or_word_split(self) -> None:
        special = ["Super Mario [USA] *", "Link's Awakening (DX)", "01 - Favorites", "Co-op & Arcade"]
        for shell in SHELLS:
            with self.subTest(shell=shell):
                pick, calls = self._run_pager(shell, special, ["NEXT", "IDX:1"], cancel_label="Cancel")
                self.assertEqual(pick, "Co-op & Arcade")
                self.assertEqual(calls[0]["opts"], ["Super Mario [USA] *", "Link's Awakening (DX)", "Next (1/2)", "Cancel"])


if __name__ == "__main__":
    unittest.main()
