import importlib.metadata
import json
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PINNED_SHA256 = "6a4f50e6c7f4bcfa68a6583cab1a78c93c2e1b22a423916deaba0ea4aec9b57a"


class PillowBuildTest(unittest.TestCase):
    def test_installed_pillow_matches_patched_archive_and_lock(self) -> None:
        requirement = next(
            line.strip() for line in (ROOT / "requirements-build.txt").read_text("utf-8").splitlines() if line.strip().startswith("pillow")
        )
        self.assertIn(PINNED_SHA256, requirement)
        with open(ROOT / "pylock.toml", "rb") as lock_file:
            lock = tomllib.load(lock_file)
        package = next(p for p in lock["packages"] if p["name"] == "pillow")
        url = package["archive"]["url"]
        digest = package["archive"]["hashes"]["sha256"]
        self.assertEqual(requirement, f"pillow @ {url} --hash=sha256:{digest}")
        dist = importlib.metadata.distribution("pillow")
        self.assertEqual(dist.version, package["version"])
        direct_url = json.loads(dist.read_text("direct_url.json") or "{}")
        self.assertEqual(direct_url["url"], url)
        self.assertEqual(direct_url["archive_info"]["hashes"]["sha256"], digest)
