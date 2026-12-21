#!/usr/bin/env python3
"""Pure-stdlib geometric & packaging sanity checks across all 5 NeoRetro resolutions."""

from __future__ import annotations

import ast
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "tools"))
sys.path.insert(0, str(REPO_ROOT / "companion"))

import nrv_state  # noqa: E402
from layout_spec import ALL_RESOLUTIONS, SPECS, verify_all_specs  # noqa: E402


class LayoutAndPackagingSanityTest(unittest.TestCase):
    def test_all_five_resolutions_satisfy_layout_invariants(self) -> None:
        verify_all_specs()
        self.assertEqual(len(ALL_RESOLUTIONS), 5)
        for rname in ALL_RESOLUTIONS:
            spec = SPECS[rname]
            with self.subTest(res=rname):
                self.assertLess(spec.hdr_h, spec.stage_y0)
                self.assertLess(spec.stage_y1, spec.y_ftr_div)
                self.assertEqual(spec.y_ftr_div + 1 + spec.ftr_h, spec.h)

                cm = spec.carousel_metrics()
                # 3-column horizontal carousel fits inside screen width and between header/footer
                self.assertGreaterEqual(cm["loc_x"], 0)
                self.assertLessEqual(cm["loc_x"] + 3 * cm["col_w"], spec.w)
                self.assertGreaterEqual(cm["loc_y"], spec.stage_y0)
                self.assertLess(cm["loc_y"] + cm["row_h"], spec.y_ftr_div)
                self.assertGreater(cm["ped_w"], 0)
                self.assertGreater(cm["ped_h"], 0)

                # Per-resolution card_stage lies strictly inside local right-pane card canvas (v3)
                sx, sy, sw, sh = cm["card_stage"]
                cw, ch = spec.card_w, spec.card_h
                self.assertGreaterEqual(sx, 0)
                self.assertGreaterEqual(sy, 0)
                self.assertLessEqual(sx + sw, cw)
                self.assertLessEqual(sy + sh, ch)
                self.assertGreater(sw, 64)
                self.assertGreater(sh, 64)

    def test_known_card_canvases_match_layout_spec(self) -> None:
        expected = {(s.card_w, s.card_h): name for name, s in SPECS.items()}
        self.assertEqual(nrv_state.KNOWN_CARD_CANVASES, expected)

    def test_build_companion_script_manifests_match_companion_scripts_dir(self) -> None:
        bc_path = REPO_ROOT / "tools/build-companion.py"
        tree = ast.parse(bc_path.read_text(encoding="utf-8"), filename=str(bc_path))
        consts: dict[str, tuple[str, ...]] = {}
        for node in tree.body:
            if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
                if node.target.id in ("TASK_SCRIPT_NAMES", "INIT_SCRIPT_NAMES", "COMPANION_PY_FILES"):
                    consts[node.target.id] = ast.literal_eval(node.value)

        tasks_disk = sorted(p.name for p in (REPO_ROOT / "companion/scripts/tasks").glob("*.sh"))
        inits_disk = sorted(p.name for p in (REPO_ROOT / "companion/scripts/init").glob("*.sh"))
        self.assertEqual(sorted(consts["TASK_SCRIPT_NAMES"]), tasks_disk)
        self.assertEqual(sorted(consts["INIT_SCRIPT_NAMES"]), inits_disk)
        self.assertIn("nrv_state.py", consts["COMPANION_PY_FILES"])
        for pyf in consts["COMPANION_PY_FILES"]:
            self.assertTrue((REPO_ROOT / "companion" / pyf).is_file(), f"Missing {pyf}")


if __name__ == "__main__":
    unittest.main()
