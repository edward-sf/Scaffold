import subprocess
import tempfile
import unittest
from pathlib import Path

from firstsession.paths import Paths

ROOT = Path(__file__).resolve().parents[2]


class Discover(unittest.TestCase):
    def test_the_root_is_the_repository_that_holds_the_current_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            subprocess.run(["git", "init", "-q", "-b", "main", str(root)], check=True)
            (root / "a/b").mkdir(parents=True)
            self.assertEqual(Paths.discover(root / "a/b").root, root)

    def test_outside_a_repository_the_root_is_the_current_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(Paths.discover(Path(tmp).resolve()).root, Path(tmp).resolve())

    def test_templates_and_specs_come_from_the_plugin_and_the_session_from_the_project(self):
        p = Paths(Path("/project"))
        self.assertEqual(p.templates, ROOT / "plugin/templates")
        self.assertEqual(p.specs, ROOT / "plugin/specs")
        self.assertEqual(p.session, Path("/project/scaffold/session"))


if __name__ == "__main__":
    unittest.main()
