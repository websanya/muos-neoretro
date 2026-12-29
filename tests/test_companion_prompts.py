#!/usr/bin/env python3
"""Tests for TASK_OPTION_MAX = 4 compliance, RU/EN i18n, legacy cleanup, and pagination."""

from __future__ import annotations

import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from companion import nrv_state  # noqa: E402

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

    def test_support_saves_only_on_request_and_never_overwrites(self) -> None:
        task = (SCRIPTS_ROOT / "tasks" / "1. NeoRetro - Setup & Menu.sh").read_text(encoding="utf-8")
        support = task[task.index("menu_support() {"):task.index("menu_extras() {")]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shots = root / "shots"
            source = root / "support-qr.png"
            source.write_bytes(b"first QR")
            support = support.replace('/run/muos/storage/screenshot', str(shots))
            script = f'''
COMP_DIR={shlex.quote(tmp)}
. {shlex.quote(str(I18N_SH))}
{support}
date() {{ case "$1" in +%Y%m%d_%H%M) printf 20261228_1200 ;; +%S) printf 12 ;; esac; }}
TASK_PROMPT() {{ [ "$1" != nrv_support ] || printf '%s' "$(nrv_tr support_save)"; }}
menu_support
printf changed > "$COMP_DIR/support-qr.png"
menu_support
'''
            result = subprocess.run(["sh", "-c", script], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            files = list(shots.iterdir())
            self.assertEqual(len(files), 1)
            self.assertRegex(files[0].name, r"^muOS_[0-9]{8}_[0-9]{4}_[0-9]+\.png$")
            self.assertEqual(files[0].read_bytes(), b"first QR")
            cancelled = script.replace("|| printf '%s' \"$(nrv_tr support_save)\"", "|| printf '%s' \"$(nrv_tr opt_back)\"")
            files[0].unlink()
            result = subprocess.run(["sh", "-c", cancelled], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(list(shots.iterdir()), [])
            failing = script.replace('menu_support\nprintf changed', 'cat() { printf partial; return 1; }\nmenu_support\nprintf changed')
            result = subprocess.run(["sh", "-c", failing], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(list(shots.iterdir()), [])

    def test_extras_pagination_cancel_and_pager_failure(self) -> None:
        task = (SCRIPTS_ROOT / "tasks" / "1. NeoRetro - Setup & Menu.sh").read_text(encoding="utf-8")
        extras = task[task.index("menu_extras() {"):task.index('if [ ! -f "$NRV_CFG" ]; then')]
        with tempfile.TemporaryDirectory() as tmp:
            script = f'''
. {shlex.quote(str(I18N_SH))}
. {shlex.quote(str(PROMPT_PAGER))}
{extras}
TASK_PROMPT() {{
    n=$(cat "$COUNT_FILE" 2>/dev/null || printf 0)
    n=$((n + 1)); printf %s "$n" > "$COUNT_FILE"
    printf '%s\n' "$1" >> "$TRACE_FILE"
    case "$n" in
        1) nrv_tr pager_next ;;
        2) nrv_tr opt_support ;;
        *) nrv_tr opt_back ;;
    esac
}}
menu_support() {{ printf 'support\n' >> "$TRACE_FILE"; }}
menu_extras
menu_extras
NRV_PROMPT_PICK=$(nrv_tr opt_support)
NRV_PROMPT_STATUS=ok
neoretro_prompt_page() {{ return 1; }}
menu_extras
'''
            env = dict(os.environ, COUNT_FILE=str(Path(tmp) / "count"), TRACE_FILE=str(Path(tmp) / "trace"))
            result = subprocess.run(["sh", "-c", script], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((Path(tmp) / "trace").read_text().splitlines(),
                             ["nrv_ext_p1", "nrv_ext_p2", "support", "nrv_ext_p1", "nrv_ext_p1"])
            Path(env["COUNT_FILE"]).unlink()
            Path(env["TRACE_FILE"]).unlink()
            cancelled = script.replace("2) nrv_tr opt_support", "2) nrv_tr opt_back")
            result = subprocess.run(["sh", "-c", cancelled], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((Path(tmp) / "trace").read_text().splitlines(),
                             ["nrv_ext_p1", "nrv_ext_p2", "nrv_ext_p1"])

    def test_three_hub_task_scripts_exist(self) -> None:
        tasks = sorted(p.name for p in (SCRIPTS_ROOT / "tasks").glob("*.sh"))
        self.assertEqual(
            tasks,
            [
                "1. NeoRetro - Setup & Menu.sh",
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

            subprocess.run(
                ["sh", "-c", '. "$1" && nrv_cleanup_legacy_tasks', "cleanup-test", str(NRV_TASK_SH)],
                env={**os.environ, "NRV_TASK_ROOTS": str(root)},
                check=True,
            )

            self.assertFalse(old_file.exists())
            self.assertTrue(sym_file.is_symlink())
            self.assertEqual(outside.read_text(encoding="utf-8"), "keep\n")
            self.assertTrue(hub_file.exists())


_HUB_TASK_FILENAMES = (
    "1. NeoRetro - Setup & Menu.sh",
    "2. NeoRetro - Toggle Dark & Light.sh",
    "3. NeoRetro - Uninstall & Restore.sh",
)


def _cleanup_fixture(base: Path) -> tuple[tuple[Path, ...], tuple[Path, ...], tuple[Path, ...], tuple[Path, ...]]:
    root = base / "opt/muos/share/task"
    sub = root / "NeoRetro Tasks"
    sub.mkdir(parents=True)
    real_root = base / "real-task-root"
    real_root.mkdir()
    linked_root = base / "linked task root"
    linked_root.symlink_to(real_root, target_is_directory=True)
    blocked_root = base / "blocked-task-root"
    blocked_root.mkdir()
    outside = base / "outside"
    outside.mkdir()
    linked_sub = blocked_root / "NeoRetro Tasks"
    linked_sub.symlink_to(outside, target_is_directory=True)

    removed = (
        sub / "NeoRetro - Setup & Personalize.sh",
        root / "NeoRetro - Frame System Boxart.sh",
        sub / "NeoRetro - Unlisted Legacy Action.sh",
        real_root / "NeoRetro - Status & Repair.sh",
    )
    preserved = (
        root / "Other Task.sh",
        root / "NeoRetro - Local Task.sh",
        outside / "NeoRetro - Customize Collection.sh",
        *(sub / name for name in _HUB_TASK_FILENAMES),
    )
    for path in (*removed, *preserved):
        path.write_text("fixture\n", encoding="utf-8")
    linked_flat_file = root / "NeoRetro - Toggle Dark & Light.sh"
    linked_sub_file = sub / "NeoRetro - Linked Legacy Action.sh"
    linked_flat_file.symlink_to(preserved[0])
    linked_sub_file.symlink_to(preserved[2])
    return (root, linked_root, blocked_root), removed, preserved, (linked_flat_file, linked_sub_file, linked_sub)


class TaskCleanupRuntimeTest(unittest.TestCase):
    def _assert_cleanup(
        self, removed: tuple[Path, ...], preserved: tuple[Path, ...], links: tuple[Path, ...]
    ) -> None:
        for path in removed:
            self.assertFalse(path.exists(), str(path))
        for path in preserved:
            self.assertEqual(path.read_text(encoding="utf-8"), "fixture\n", str(path))
        for path in links:
            self.assertTrue(path.is_symlink(), str(path))

    def test_setup_rename_requires_valid_replacement_in_same_real_directory(self) -> None:
        for method in ("shell", "python"):
            for replacement in ("missing", "empty", "invalid", "unrelated", "oversized", "symlink", "directory", "valid"):
                with self.subTest(method=method, replacement=replacement), tempfile.TemporaryDirectory() as td:
                    root = Path(td)
                    sub = root / "NeoRetro Tasks"
                    sub.mkdir()
                    old = sub / "1. NeoRetro Setup & Menu.sh"
                    old.write_text("old setup")
                    new = sub / "1. NeoRetro - Setup & Menu.sh"
                    if replacement == "empty":
                        new.touch()
                    elif replacement == "invalid":
                        new.write_bytes((SCRIPTS_ROOT / "tasks" / new.name).read_bytes() + b"\nif then\n")
                    elif replacement == "unrelated":
                        new.write_text("#!/bin/sh\nexit 0\n")
                    elif replacement == "oversized":
                        new.write_bytes((SCRIPTS_ROOT / "tasks" / new.name).read_bytes() + b"#" * 262145)
                    elif replacement == "symlink":
                        target = root / "target.sh"
                        target.write_bytes((SCRIPTS_ROOT / "tasks" / new.name).read_bytes())
                        new.symlink_to(target)
                    elif replacement == "directory":
                        new.mkdir()
                    elif replacement == "valid":
                        new.write_bytes((SCRIPTS_ROOT / "tasks" / new.name).read_bytes())
                    decoy = root / old.name
                    decoy.write_text("keep")
                    if method == "shell":
                        subprocess.run(["sh", "-c", '. "$1"; nrv_cleanup_legacy_tasks', "test", str(NRV_TASK_SH)],
                                       env={**os.environ, "NRV_TASK_ROOTS": str(root)}, check=True)
                    else:
                        nrv_state.cleanup_legacy_tasks(task_roots=(root,))
                    self.assertEqual(old.exists(), replacement != "valid")
                    self.assertTrue(decoy.exists())

    def test_old_setup_symlink_is_never_unlinked(self) -> None:
        for method in ("shell", "python"):
            with self.subTest(method=method), tempfile.TemporaryDirectory() as td:
                root = Path(td)
                sub = root / "NeoRetro Tasks"
                sub.mkdir()
                target = root / "user.sh"
                target.write_text("user data")
                old = sub / "1. NeoRetro Setup & Menu.sh"
                old.symlink_to(target)
                new = sub / "1. NeoRetro - Setup & Menu.sh"
                new.write_bytes((SCRIPTS_ROOT / "tasks" / new.name).read_bytes())
                if method == "shell":
                    subprocess.run(["sh", "-c", '. "$1"; nrv_cleanup_legacy_tasks', "test", str(NRV_TASK_SH)],
                                   env={**os.environ, "NRV_TASK_ROOTS": str(root)}, check=True)
                else:
                    nrv_state.cleanup_legacy_tasks(task_roots=(root,))
                self.assertTrue(old.is_symlink())
                self.assertEqual(target.read_text(), "user data")

    def test_running_old_setup_does_not_prevent_migration(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            sub = root / "NeoRetro Tasks"
            sub.mkdir()
            old = sub / "1. NeoRetro Setup & Menu.sh"
            new = sub / "1. NeoRetro - Setup & Menu.sh"
            new.write_bytes((SCRIPTS_ROOT / "tasks" / new.name).read_bytes())
            old.write_text('#!/bin/sh\n. "$NRV_HELPER"\nnrv_cleanup_legacy_tasks\necho continued\n')
            result = subprocess.run(["sh", str(old)], env={**os.environ, "NRV_TASK_ROOTS": str(root),
                                    "NRV_HELPER": str(NRV_TASK_SH)}, capture_output=True, text=True, check=True)
            self.assertEqual(result.stdout.strip(), "continued")
            self.assertFalse(old.exists())
            self.assertTrue(new.exists())

    def test_uninstall_removes_both_setup_names(self) -> None:
        for include_new in (False, True):
            with self.subTest(include_new=include_new), tempfile.TemporaryDirectory() as td:
                root = Path(td)
                sub = root / "NeoRetro Tasks"
                sub.mkdir()
                old = sub / "1. NeoRetro Setup & Menu.sh"
                new = sub / "1. NeoRetro - Setup & Menu.sh"
                old.touch()
                if include_new:
                    new.touch()
                subprocess.run(["sh", "-c", '. "$1"; nrv_cleanup_hub_tasks', "test", str(NRV_TASK_SH)],
                               env={**os.environ, "NRV_TASK_ROOTS": str(root)}, check=True)
                self.assertFalse(old.exists())
                self.assertFalse(new.exists())

    def test_shell_legacy_cleanup_uses_task_roots_and_counts_only_unlinked_files(self) -> None:
        for shell in SHELLS:
            with self.subTest(shell=shell), tempfile.TemporaryDirectory() as td:
                roots, removed, preserved, links = _cleanup_fixture(Path(td))
                env_roots = ":".join([*(str(root) for root in roots), str(roots[1])])
                res = subprocess.run(
                    [
                        shell, "-c",
                        '. "$1" && nrv_cleanup_legacy_tasks >/dev/null && '
                        'printf "%s\\n" "$NRV_LEGACY_CLEANED" && nrv_cleanup_legacy_tasks >/dev/null && '
                        'printf "%s\\n" "$NRV_LEGACY_CLEANED"',
                        "cleanup-test", str(NRV_TASK_SH),
                    ],
                    env={**os.environ, "NRV_TASK_ROOTS": env_roots},
                    check=True,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(res.stdout.splitlines(), [str(len(removed)), "0"])
                self._assert_cleanup(removed, preserved, links)

    def test_shell_hub_cleanup_removes_numbered_tasks_and_empty_subdir(self) -> None:
        for shell in SHELLS:
            with self.subTest(shell=shell), tempfile.TemporaryDirectory() as td:
                root = Path(td) / "opt/muos/share/task"
                sub = root / "NeoRetro Tasks"
                sub.mkdir(parents=True)
                removed = (
                    *(sub / name for name in _HUB_TASK_FILENAMES),
                    root / "NeoRetro - Status & Repair.sh",
                    sub / "NeoRetro - RetroArch Theme.sh",
                    sub / "NeoRetro - Leftover Action.sh",
                )
                other = root / "Other Task.sh"
                for path in (*removed, other):
                    path.write_text("fixture\n", encoding="utf-8")
                subprocess.run(
                    [shell, "-c", '. "$1" && nrv_cleanup_hub_tasks', "cleanup-test", str(NRV_TASK_SH)],
                    env={**os.environ, "NRV_TASK_ROOTS": str(root)},
                    check=True,
                )
                self._assert_cleanup(removed, (other,), ())
                self.assertFalse(sub.exists())
                self.assertTrue(root.is_dir())

    def test_python_legacy_cleanup_with_environment_and_explicit_roots(self) -> None:
        for explicit in (False, True):
            with self.subTest(explicit=explicit), tempfile.TemporaryDirectory() as td:
                base = Path(td)
                roots, removed, preserved, links = _cleanup_fixture(base)
                extra_root = base / "extra-root"
                extra_root.mkdir()
                extra_sub = base / "extra-parent" / "NeoRetro Tasks"
                extra_sub.mkdir(parents=True)
                extra_removed = (
                    extra_root / "NeoRetro - Uninstall & Restore.sh",
                    extra_sub / "NeoRetro - Extra Action.sh",
                    extra_sub.parent / "NeoRetro - RetroArch Theme.sh",
                )
                for path in extra_removed:
                    path.touch()
                decoy_root = base / "decoy"
                decoy_root.mkdir()
                decoy = decoy_root / "NeoRetro - Setup & Personalize.sh"
                decoy.write_text("fixture\n", encoding="utf-8")

                env_roots = ":".join(("", *(str(root) for root in roots), str(roots[1]), ""))
                task_roots = (roots[0], str(roots[1]), roots[2], roots[1]) if explicit else None
                extra_dirs = (extra_root, str(extra_sub), links[-1], roots[0] / "NeoRetro Tasks")
                stdout, stderr = io.StringIO(), io.StringIO()
                with (
                    patch.dict(os.environ, {"NRV_TASK_ROOTS": str(decoy_root) if explicit else env_roots}),
                    patch.object(nrv_state, "DEFAULT_TASK_ROOTS", (decoy_root,)),
                    redirect_stdout(stdout),
                    redirect_stderr(stderr),
                ):
                    self.assertEqual(
                        nrv_state.cleanup_legacy_tasks(extra_dirs=extra_dirs, task_roots=task_roots),
                        len(removed) + len(extra_removed),
                    )
                    self.assertEqual(nrv_state.cleanup_legacy_tasks(extra_dirs, task_roots), 0)
                self.assertEqual(stdout.getvalue(), "")
                self.assertEqual(stderr.getvalue(), "")
                self._assert_cleanup(removed + extra_removed, (*preserved, decoy), links)

    def test_python_legacy_cleanup_defaults_and_muos_directory_overrides(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            share, store, default = (base / name for name in ("share", "store", "default-task"))
            roots = (share / "task", store / "task", default)
            tasks = tuple(root / "NeoRetro - Setup & Personalize.sh" for root in roots)
            for path in tasks:
                path.parent.mkdir(parents=True)
                path.touch()
            with (
                patch.dict(os.environ, {"NRV_TASK_ROOTS": "", "MUOS_SHARE_DIR": str(share), "MUOS_STORE_DIR": str(store)}),
                patch.object(nrv_state, "DEFAULT_TASK_ROOTS", (default,)),
            ):
                self.assertEqual(nrv_state.cleanup_legacy_tasks(task_roots=()), 0)
                self.assertTrue(all(path.is_file() for path in tasks))
                self.assertEqual(nrv_state.cleanup_legacy_tasks(), len(tasks))
            self._assert_cleanup(tasks, (), ())

    def test_python_legacy_cleanup_does_not_count_failed_unlinks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            blocked = root / "NeoRetro - Setup & Personalize.sh"
            removable = root / "NeoRetro - Explore View Mode.sh"
            blocked.write_text("fixture\n", encoding="utf-8")
            removable.touch()
            original_unlink = Path.unlink

            def unlink(path: Path) -> None:
                if path == blocked:
                    raise PermissionError("fixture: refused unlink")
                original_unlink(path)

            with patch.object(Path, "unlink", unlink):
                self.assertEqual(nrv_state.cleanup_legacy_tasks(task_roots=(root,)), 1)
            self._assert_cleanup((removable,), (blocked,), ())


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
        hub_src = (SCRIPTS_ROOT / "tasks" / "1. NeoRetro - Setup & Menu.sh").read_text(encoding="utf-8")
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
