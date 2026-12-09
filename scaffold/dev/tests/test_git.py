import os
import tempfile
import unittest
import unittest.mock
from pathlib import Path

from firstsession.git import Git, parse_remote


def new_repo(root: Path) -> Git:
    """An empty repository at root with a local identity and no signing."""
    root.mkdir(parents=True, exist_ok=True)
    g = Git(root); g.run("init", "-q")
    for key, value in (("user.name", "Scaffold Tests"), ("user.email", "tests@example.invalid"), ("commit.gpgsign", "false")):
        g.run("config", key, value)
    return g


class Remote(unittest.TestCase):
    def test_parse(self):
        for url in ["https://github.com/octo/demo", "https://github.com/octo/demo.git",
                    "git@github.com:octo/demo.git", "ssh://git@github.com/octo/demo.git"]:
            self.assertEqual(parse_remote(url), ("octo", "demo"), url)
        for url in ["/tmp/somewhere.git", "https://gitlab.com/octo/demo.git", "https://github.com/octo"]:
            self.assertIsNone(parse_remote(url), url)

    def test_origin(self):
        with tempfile.TemporaryDirectory() as d:
            g = new_repo(Path(d))
            self.assertIsNone(g.origin())
            g.run("remote", "add", "origin", "https://github.com/octo/demo.git")
            self.assertEqual(g.origin(), ("octo", "demo"))

    def test_can_push_never_prompts(self):
        with tempfile.TemporaryDirectory() as d:
            bin_dir = Path(d) / "bin"; bin_dir.mkdir(); ssh = bin_dir / "ssh"           # an ssh that reports how it was run
            ssh.write_text('#!/bin/sh\necho "ssh $* prompt=$GIT_TERMINAL_PROMPT" >&2\nexit 255\n'); ssh.chmod(0o755)
            g = new_repo(Path(d) / "repo"); g.run("commit", "-q", "--allow-empty", "-m", "first")
            g.run("remote", "add", "origin", "ssh://git@example.invalid/octo/demo.git")
            env = {k: v for k, v in os.environ.items() if k not in ("GIT_SSH_COMMAND", "GIT_TERMINAL_PROMPT")}
            env["PATH"] = f"{bin_dir}{os.pathsep}{os.environ['PATH']}"
            with unittest.mock.patch.dict(os.environ, env, clear=True):
                ok, message = g.can_push()
        self.assertFalse(ok); self.assertIn("-o BatchMode=yes", message); self.assertIn("prompt=0", message)


if __name__ == "__main__":
    unittest.main()
