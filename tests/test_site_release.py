"""The download page follows the latest stable changelog entry."""

import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("build_site", Path(__file__).resolve().parents[1] / "tools/build-site.py")
assert spec and spec.loader
build_site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_site)


class SiteReleaseTests(unittest.TestCase):
    release = {"version": "1.3.2", "date": "2026-12-26"}
    stable = "## [1.3.2] - 2026-12-26\n## [1.3.1] - 2026-12-26"

    def test_candidate_does_not_replace_download(self):
        for prefix in ("", "## [Unreleased]\n", "## [Unreleased]\n## [1.4.0-rc.1] - 2026-12-28\n"):
            with self.subTest(prefix=prefix):
                self.assertEqual(build_site.check_release(self.release, prefix + self.stable), [])

    def test_first_stable_entry_is_required_and_must_match(self):
        for entry in ("## [Unreleased]", "## [1.4.0]", "## [1.3.x] - 2026-12-26",
                      "## [1.3.2] - 2026-12-25", "## [1.4.0] - 2026-12-28"):
            with self.subTest(entry=entry):
                text = entry if entry == "## [Unreleased]" else entry + "\n" + self.stable
                self.assertTrue(build_site.check_release(self.release, text))
