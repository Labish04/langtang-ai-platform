import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class WorkspaceTests(unittest.TestCase):
    def test_environment(self):
        self.assertGreaterEqual(sys.version_info[:2], (3, 12))
        self.assertEqual(Path(sys.prefix).resolve(), (ROOT / ".venv").resolve())

    def test_config(self):
        config = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertEqual(config["project"]["name"], "langtang-ai-platform")

    def test_layout(self):
        for name in ("frontend/src", "backend/app", "data-platform", "shared",
                     "infrastructure", "notebooks", "configs", "docs", "data/raw",
                     "data/interim", "data/processed", "data/features"):
            self.assertTrue((ROOT / name).is_dir(), name)
        for domain in ("atmosphere", "cryosphere", "geosphere", "hydrosphere"):
            self.assertTrue((ROOT / "ml-platform" / domain).is_dir(), domain)
