"""A whole first session through the real entry point, against the fake GitHub on PATH, in a scratch instance
built by scaffold/dev/rehearse."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from dev.fake_github import FakeGitHub
from dev.tests.helpers import FIXTURES, write_valid_docs
from firstsession.paths import Paths

DEV = Path(__file__).resolve().parents[1]


def child_env() -> dict[str, str]:
    """The environment for a child process: no job summary to append to, and no git configuration but the
    repository's own, so that neither a GitHub Actions run nor a developer's git setup changes the result."""
    env = {name: value for name, value in os.environ.items() if name != "GITHUB_STEP_SUMMARY"}
    return {**env, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}


def rehearse(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([str(DEV / "rehearse"), *args], env=child_env(), capture_output=True, text=True)


class EndToEnd(unittest.TestCase):
    def test_a_whole_first_session(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d)
            built = rehearse(str(dest))
            self.assertEqual(built.returncode, 0, built.stderr)
            self.assertEqual((dest / "env.txt").read_text(), built.stdout)
            self.assertEqual([line.split("=")[0] for line in built.stdout.splitlines()],
                             ["export PATH", "export FAKE_GH_STATE", "export GH_REPO"])
            repo = dest / "repo"
            env = {**child_env(), "PATH": f"{DEV / 'fakegh'}{os.pathsep}{os.environ['PATH']}",
                   "FAKE_GH_STATE": str(dest / "gh-state.json"), "GH_REPO": "octo/demo"}

            def run(*argv: str) -> subprocess.CompletedProcess:
                return subprocess.run(argv, cwd=repo, env=env, capture_output=True, text=True)

            def tool(*args: str) -> subprocess.CompletedProcess:
                return run(str(repo / "scaffold/first-session"), *args)

            def expect(code: int, *args: str) -> subprocess.CompletedProcess:
                done = tool(*args)
                self.assertEqual(done.returncode, code, f"first-session {' '.join(args)}\n{done.stdout}{done.stderr}")
                return done

            def commit(message: str) -> None:
                for argv in (["git", "add", "-A"], ["git", "commit", "-qm", message]):
                    done = run(*argv)
                    self.assertEqual(done.returncode, 0, done.stderr)

            local = run("git", "config", "--local", "--list").stdout
            for setting in ("user.name=", "user.email=", "commit.gpgsign=false"):
                self.assertIn(setting, local)

            expect(0, "init")
            self.assertFalse((repo / "scaffold/dev").exists())
            expect(1, "check")                                                  # nothing delivered yet
            shutil.copy(FIXTURES / "manifest.toml", repo / "scaffold/session/manifest.toml")
            expect(0, "render")
            write_valid_docs(Paths(repo))
            expect(0, "record", "gate", "1", "--text", "Approved.")
            expect(2, "apply")                                                  # Gate 2 not recorded
            self.assertIn("create  issue", expect(0, "plan").stdout)
            expect(0, "record", "gate", "2", "--text", "Approved.")
            expect(0, "apply")
            expect(0, "render")
            state = FakeGitHub.load(json.loads((dest / "gh-state.json").read_text()))
            state.add_pull(6, "docs: establish product spec and roadmap", "docs/first-session")
            (dest / "gh-state.json").write_text(json.dumps(state.dump()))
            expect(0, "record", "pr", "6")
            commit("docs: establish product spec and roadmap")
            self.assertIn("35 passed, 0 failed", expect(0, "check").stdout)
            expect(0, "finish")
            tracked = run("git", "ls-files").stdout.split()
            self.assertFalse([t for t in tracked if t.startswith("scaffold/") or t.endswith("first-session.yml")])
            self.assertEqual(run("git", "grep", "-l", "scaffold:").stdout, "")

    def test_rehearse_refuses_a_destination_inside_the_checkout(self):
        self.assertNotEqual(rehearse(str(DEV / "x")).returncode, 0)
        self.assertFalse((DEV / "x").exists())

    def test_rehearse_refuses_a_destination_that_is_not_empty(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "notes.md").write_text("mine")
            self.assertNotEqual(rehearse(d).returncode, 0)
            self.assertEqual([p.name for p in Path(d).iterdir()], ["notes.md"])

    def test_rehearse_with_a_brief_for_a_private_repository(self):
        with tempfile.TemporaryDirectory() as d:
            brief = Path(d) / "brief.md"
            brief.write_text("# Habits\n\nI want to make a habit tracking app.\n")
            dest = Path(d) / "scratch"
            built = rehearse(str(dest), "--private", "--brief", str(brief))
            self.assertEqual(built.returncode, 0, built.stderr)
            self.assertEqual((dest / "repo/README.md").read_text(), brief.read_text())
            self.assertTrue(json.loads((dest / "gh-state.json").read_text())["private"])
            clean = subprocess.run(["git", "status", "--porcelain"], cwd=dest / "repo", env=child_env(),
                                   capture_output=True, text=True)
            self.assertEqual((clean.returncode, clean.stdout), (0, ""))


if __name__ == "__main__":
    unittest.main()
