import tempfile
import unittest
from pathlib import Path

from firstsession.git import Git, parse_remote


class Remote(unittest.TestCase):
    def test_parse(self):
        for url in ["https://github.com/octo/demo", "https://github.com/octo/demo.git",
                    "git@github.com:octo/demo.git", "ssh://git@github.com/octo/demo.git"]:
            self.assertEqual(parse_remote(url), ("octo", "demo"), url)
        for url in ["/tmp/somewhere.git", "https://gitlab.com/octo/demo.git", "https://github.com/octo"]:
            self.assertIsNone(parse_remote(url), url)

    def test_origin(self):
        with tempfile.TemporaryDirectory() as d:
            g = Git(Path(d)); g.run("init", "-q")
            for key, value in (("user.name", "Scaffold Tests"), ("user.email", "tests@example.invalid"), ("commit.gpgsign", "false")):
                g.run("config", key, value)
            self.assertIsNone(g.origin())
            g.run("remote", "add", "origin", "https://github.com/octo/demo.git")
            self.assertEqual(g.origin(), ("octo", "demo"))


if __name__ == "__main__":
    unittest.main()
