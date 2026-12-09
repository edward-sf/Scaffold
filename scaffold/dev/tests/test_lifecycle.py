import contextlib
import io
import os
import shutil
import tempfile
import unittest
import unittest.mock
from pathlib import Path

from dev.fake_github import FakeGitHub
from dev.tests import helpers
from dev.tests.helpers import make_instance
from firstsession.cli import main
from firstsession.git import Git
from firstsession.lifecycle import finish, init
from firstsession.markers import BANNER_BEGIN, BANNER_END
from firstsession.state import RepoIdentity, load_repo, save_repo, save_unavailable

IDENTITY = (("user.name", "Scaffold Tests"), ("user.email", "tests@example.invalid"), ("commit.gpgsign", "false"))


@contextlib.contextmanager
def captured():
    """Captures stdout and stderr, so that the test's output stays clean; yields (stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        yield out, err


class Init(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); root = Path(self.tmp.name) / "repo"; root.mkdir()
        self.p = make_instance(root); shutil.rmtree(self.p.session)
        self.p.dev.mkdir(); (self.p.dev / "README.md").write_text("dev")
        self.bare = Path(self.tmp.name) / "origin.git"; Git(Path(self.tmp.name)).run("init", "-q", "--bare", str(self.bare))
        for key, value in IDENTITY:
            Git(self.bare).run("config", key, value)
        g = Git(root); g.run("add", "-A"); g.run("commit", "-qm", "dev files"); g.run("remote", "add", "origin", str(self.bare))
    def tearDown(self): self.tmp.cleanup()

    def test_success(self):
        with captured() as (out, _):
            self.assertEqual(init(self.p, FakeGitHub().runner, {"GH_REPO": "octo/demo"}), 0)
        self.assertFalse(self.p.dev.exists()); self.assertTrue(self.p.session.is_dir())
        self.assertEqual(load_repo(self.p), RepoIdentity("octo", "demo", False, "main"))
        self.assertIn("octo/demo", out.getvalue()); self.assertIn("public", out.getvalue())
        self.assertIn("Next: read Stage 1 in scaffold/PLAYBOOK.md.", out.getvalue())
        self.assertEqual(Git(self.bare).run("for-each-ref").stdout, "")                      # the access check pushed nothing
        with captured():
            self.assertEqual(init(self.p, FakeGitHub().runner, {"GH_REPO": "octo/demo"}), 0)     # harmless twice

    def test_refuses_the_template_itself(self):
        with captured() as (_, err):
            self.assertEqual(init(self.p, FakeGitHub(is_template=True).runner, {"GH_REPO": "octo/demo"}), 2)
        self.assertTrue(self.p.dev.exists()); self.assertFalse(self.p.repo.exists())
        self.assertIn("this is the Scaffold template itself", err.getvalue())

    def test_reports_every_problem_and_changes_nothing(self):
        Git(self.p.root).run("remote", "set-url", "origin", "/nonexistent/remote.git")
        fake = FakeGitHub(default_branch="trunk", has_issues=False)
        with captured() as (_, err):
            self.assertEqual(init(self.p, fake.runner, {"GH_REPO": "octo/demo"}), 2)
        for expected in ['the default branch is "trunk"', "issues are turned off", "cannot push"]:
            self.assertIn(expected, err.getvalue())
        self.assertTrue(self.p.dev.exists()); self.assertFalse(self.p.repo.exists())

    def test_unreadable_repository(self):
        fake = FakeGitHub(); fake.refuse.add(("GET", ""))
        with captured() as (_, err):
            self.assertEqual(init(self.p, fake.runner, {"GH_REPO": "octo/demo"}), 2)
        self.assertIn("gh cannot read octo/demo", err.getvalue()); self.assertTrue(self.p.dev.exists())

    def test_no_repository_known(self):
        Git(self.p.root).run("remote", "set-url", "origin", "/tmp/x.git")
        with captured() as (_, err):
            self.assertEqual(init(self.p, FakeGitHub().runner, {}), 2)
        self.assertIn("set GH_REPO=owner/name", err.getvalue())


class Finish(helpers.AppliedInstance, unittest.TestCase):
    def setUp(self):
        super().setUp()
        with captured():
            main(["record", "gate", "1", "--text", "Approved."], paths=self.p); main(["record", "pr", "6"], paths=self.p)
        g = Git(self.p.root); g.run("add", "-A"); g.run("commit", "-qm", "docs: establish product spec and roadmap")

    def test_success_removes_scaffold_in_two_commits(self):
        with captured() as (out, _):
            self.assertEqual(finish(self.p, self.fake.runner), 0)
        g = Git(self.p.root)
        self.assertEqual(g.run("log", "-2", "--format=%s").stdout.split("\n")[:2],
                         ["ci: remove first-session workflow", "chore: remove first-session scaffold"])
        tracked = g.ls_files()
        self.assertFalse([t for t in tracked if t.startswith("scaffold/")])
        self.assertNotIn(".github/workflows/first-session.yml", tracked)
        agents = (self.p.root / "AGENTS.md").read_text()
        self.assertNotIn("scaffold:", agents); self.assertIn("Lendwell", agents)
        self.assertEqual(g.run("grep", "-l", "scaffold:", "--", ".").stdout, "")
        self.assertIn("### First-session readiness", out.getvalue()); self.assertIn("git reset --hard HEAD~1", out.getvalue())

    def test_refuses_a_dirty_tree(self):
        (self.p.root / "README.md").write_text("changed")
        with captured() as (_, err):
            self.assertEqual(finish(self.p, self.fake.runner), 1)
        self.assertTrue(self.p.scaffold.exists()); self.assertIn("commit or discard your changes first", err.getvalue())

    def test_refuses_while_an_item_fails(self):
        self.fake.labels.pop("epic")
        with captured() as (_, err):
            self.assertEqual(finish(self.p, self.fake.runner), 1)
        self.assertTrue(self.p.scaffold.exists())
        self.assertIn("FAIL  G-LABELS  ", err.getvalue()); self.assertIn("finish refused: nothing was removed", err.getvalue())

    def test_refuses_while_an_item_is_unverified_then_accepts_confirmation(self):
        self.fake.refuse.add(("GET", "vulnerability-alerts"))
        with captured() as (_, err):
            self.assertEqual(finish(self.p, self.fake.runner), 1)
        self.assertTrue(self.p.scaffold.exists()); self.assertIn("UNVERIFIED  G-DEPENDABOT-ALERTS  ", err.getvalue())
        with captured():
            main(["record", "confirm", "G-DEPENDABOT-ALERTS", "--text", "It is on."], paths=self.p)
        Git(self.p.root).run("commit", "-qam", "docs: record owner confirmation")
        with captured():
            self.assertEqual(finish(self.p, self.fake.runner), 0)

    def test_not_available_does_not_block(self):
        self.fake.private = True; self.fake.private_vulnerability_reporting = False
        save_repo(self.p, RepoIdentity("octo", "demo", True, "main"))
        save_unavailable(self.p, {"F-CODEQL": "Code Security must be enabled"})
        g = Git(self.p.root); g.run("rm", "-q", ".github/workflows/codeql.yml"); g.run("add", "-A"); g.run("commit", "-qm", "ci: drop codeql")
        with captured():
            self.assertEqual(finish(self.p, self.fake.runner), 0)

    def test_a_banner_that_survives_aborts(self):
        agents = self.p.root / "AGENTS.md"
        agents.write_text("".join(line for line in agents.read_text().splitlines(keepends=True) if line.strip() != BANNER_END))
        g = Git(self.p.root); g.run("commit", "-qam", "docs: lose the banner's end"); head = g.run("rev-parse", "HEAD").stdout
        with captured() as (_, err):
            self.assertEqual(finish(self.p, self.fake.runner), 1)
        self.assertIn(f"AGENTS.md:1: {BANNER_BEGIN}", err.getvalue())
        self.assertEqual(g.run("rev-parse", "HEAD").stdout, head); self.assertTrue(g.is_clean())
        self.assertTrue((self.p.scaffold / "first-session").is_file()); self.assertIn(BANNER_BEGIN, agents.read_text())

    def test_a_commit_git_refuses_puts_everything_back(self):
        g = Git(self.p.root); head = g.run("rev-parse", "HEAD").stdout
        g.run("config", "--unset", "user.name"); g.run("config", "--unset", "user.email"); g.run("config", "user.useConfigOnly", "true")
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_AUTHOR_", "GIT_COMMITTER_")) and k != "EMAIL"}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")       # no identity anywhere, as on a bare runner
        with unittest.mock.patch.dict(os.environ, env, clear=True), captured() as (_, err):
            self.assertEqual(finish(self.p, self.fake.runner), 1)
        self.assertIn("Author identity unknown", err.getvalue())
        self.assertEqual(g.run("rev-parse", "HEAD").stdout, head); self.assertTrue(g.is_clean())
        self.assertTrue((self.p.scaffold / "first-session").is_file())


if __name__ == "__main__":
    unittest.main()
