"""A whole first session through the real entry point, against the fake GitHub on PATH, in a scratch instance
built by dev/rehearse."""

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
from firstsession.render import BASELINE, LIFECYCLE

DEV = Path(__file__).resolve().parents[1]
TOOL = DEV.parent / "plugin/scripts/scaffold-first-session"
TITLE = "docs: establish product spec and roadmap"
SUMMARY = "Summary: 36 passed, 0 failed, 0 not available, 0 unverified, 0 confirmed by owner"
PRIVATE_SUMMARY = "Summary: 30 passed, 0 failed, 6 not available, 0 unverified, 0 confirmed by owner"
TOKENS = ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN")
NO_GIT_CONFIG = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"}


def sourced_env(dest: Path) -> dict[str, str]:
    """The environment after `. ./env.txt` in dest, as a rehearsing agent's shell has it, starting from this one
    with a token of each kind set."""
    done = subprocess.run(["sh", "-c", ". ./env.txt && env -0"], cwd=dest, capture_output=True, check=True,
                          env={**os.environ, **{token: "not-a-token" for token in TOKENS}})
    return dict(item.split("=", 1) for item in done.stdout.decode().split("\0") if item)


def child_env(base: dict[str, str], dest: Path) -> dict[str, str]:
    """base for the tool and git: nothing that would let a real gh authenticate or find GitHub, and no git
    configuration but the repository's own."""
    env = {name: value for name, value in base.items() if name not in TOKENS}
    return {**env, "GH_HOST": "fake.invalid", "GH_CONFIG_DIR": str(dest / "gh-config"), **NO_GIT_CONFIG}


def rehearse(*args: str, script: Path = DEV / "rehearse") -> subprocess.CompletedProcess:
    return subprocess.run([str(script), *args], capture_output=True, text=True)


def copy_of_scaffold(root: Path) -> Path:
    """A copy of dev/ and plugin/ under root; its rehearse script."""
    for folder in ("dev", "plugin"):
        shutil.copytree(DEV.parent / folder, root / folder, ignore=shutil.ignore_patterns("__pycache__"))
    return root / "dev/rehearse"


class EndToEnd(unittest.TestCase):
    def tempdir(self) -> Path:
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        return Path(tmp.name).resolve()

    def test_a_first_session_reaches_finish_from_the_template_and_from_an_empty_repository(self):
        for start in ("template", "empty"):
            with self.subTest(start):
                self.first_session(start, private=False)

    def test_a_whole_first_session_on_a_private_repository_without_a_paid_plan(self):
        self.first_session("template", private=True)

    def test_a_first_session_on_a_private_repository_from_an_empty_repository(self):
        self.first_session("empty", private=True)

    def first_session(self, start: str, *, private: bool) -> None:
        """Run a whole first session, init to finish, from the template's files or a README alone, on a public or a
        private repository on GitHub's Free plan."""
        dest = self.tempdir()
        built = rehearse(str(dest), "--from", start, *(["--private"] if private else []))
        self.assertEqual(built.returncode, 0, built.stderr)
        self.assertEqual((dest / "env.txt").read_text(), built.stdout)
        sourced = sourced_env(dest)
        self.assertEqual([sourced["PATH"].split(os.pathsep)[0], sourced["FAKE_GH_STATE"], sourced["GH_REPO"],
                          sourced["GH_HOST"], sourced["GH_CONFIG_DIR"]],
                         [str(DEV / "fakegh"), str(dest / "gh-state.json"), "octo/demo", "fake.invalid",
                          str(dest / "gh-config")])
        self.assertEqual(list((dest / "gh-config").iterdir()), [])
        self.assertEqual([token for token in TOKENS if token in sourced], [])
        env = child_env(sourced, dest)
        gh = shutil.which("gh", path=env["PATH"])
        self.assertEqual(gh, str(DEV / "fakegh/gh"))                           # never the real gh
        repo = dest / "repo"

        def run(*argv: str, cwd: Path = repo) -> subprocess.CompletedProcess:
            return subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True)

        def tool(*args: str, cwd: Path = repo) -> subprocess.CompletedProcess:
            return run(str(TOOL), *args, cwd=cwd)

        def expect(code: int, *args: str, cwd: Path = repo) -> subprocess.CompletedProcess:
            done = tool(*args, cwd=cwd)
            self.assertEqual(done.returncode, code, f"first-session {' '.join(args)}\n{done.stdout}{done.stderr}")
            return done

        def commit(message: str) -> None:
            for argv in (["git", "add", "-A"], ["git", "commit", "-qm", message]):
                done = run(*argv)
                self.assertEqual(done.returncode, 0, done.stderr)

        local = run("git", "config", "--local", "--list").stdout
        for setting in ("user.name=", "user.email=", "commit.gpgsign=false"):
            self.assertIn(setting, local)

        if start == "empty":
            self.assertEqual(sorted(p.name for p in repo.iterdir() if p.name != ".git"), ["README.md"])
        self.assertEqual(run("git", "switch", "-q", "-c", "docs/first-session").returncode, 0)   # init refuses on main
        expect(0, "init")
        expect(1, "check")                                                      # nothing delivered yet
        shutil.copy(FIXTURES / "manifest.toml", repo / "scaffold/session/manifest.toml")
        expect(0, "render")
        write_valid_docs(Paths(repo))
        expect(0, "record", "gate", "1", "--text", "Approved.")
        expect(2, "apply")                                                      # Gate 2 not recorded
        self.assertIn("create  issue", expect(0, "plan").stdout)
        expect(0, "record", "gate", "2", "--text", "Approved.")
        expect(0, "apply")
        subdirectory = repo / ".github/workflows"                              # a command run from below the root
        roadmap = (repo / "docs/ROADMAP.md").read_text()
        self.assertIn("docs/ROADMAP.md", expect(0, "render", cwd=subdirectory).stdout)
        self.assertNotEqual((repo / "docs/ROADMAP.md").read_text(), roadmap)    # now with the issues' links
        self.assertEqual(sorted(p.name for p in subdirectory.iterdir()),
                         ["codeql.yml", "pr-conventions.yml", "secret-scan.yml"])
        body = dest / "pr-body.md"                                              # outside the repository
        body.write_text("Establishes the product's direction.\n")
        opened = run(gh, "api", "-X", "POST", "repos/octo/demo/pulls", "-f", f"title={TITLE}",
                     "-f", "head=docs/first-session", "-f", "base=main", "-F", f"body=@{body}")
        self.assertEqual(opened.returncode, 0, opened.stderr)
        number = json.loads(opened.stdout)["number"]
        expect(0, "record", "pr", str(number))
        if private:                       # code scanning cannot run there, so the check asks for its workflow to go
            expect(1, "check")
            (repo / ".github/workflows/codeql.yml").unlink()
        commit(TITLE)
        fetched = run("git", "fetch", "-q", "origin")                           # as a session does before `check`
        self.assertEqual(fetched.returncode, 0, fetched.stderr)
        checked = expect(0, "check").stdout
        gh_state = FakeGitHub.load(json.loads((dest / "gh-state.json").read_text()))
        self.assertTrue(gh_state.issues)
        for issue in gh_state.issues.values():
            self.assertEqual([a["login"] for a in issue["assignees"]], ["octo-maintainer"], issue["title"])
        for name in ("protect-main.json", "protect-release.json"):
            self.assertTrue((repo / "scaffold/session" / name).is_file(), name)
        if private:                       # GitHub offers no ruleset on a private repository on the Free plan
            self.assertEqual(gh_state.rulesets, {})
            self.assertRegex(checked, r"\n  NOT AVAILABLE\s+G-RULESET  ")
            self.assertRegex(checked, r"\n  NOT AVAILABLE\s+G-RULESET-RELEASE  ")
            self.assertNotRegex(checked, r"\n  FAIL ")
            self.assertEqual(checked.splitlines()[-1], PRIVATE_SUMMARY)
        else:
            self.assertEqual(sorted(r["name"] for r in gh_state.rulesets.values()),
                             ["Protect main", "Protect release branches"])
            self.assertRegex(checked, r"\n  PASS\s+G-RULESET-RELEASE  ")
            self.assertEqual(checked.splitlines()[-1], SUMMARY)
        body.write_text(expect(0, "check", "--format", "markdown").stdout)
        updated = run(gh, "api", "-X", "PATCH", f"repos/octo/demo/pulls/{number}", "-F", f"body=@{body}")
        self.assertEqual(updated.returncode, 0, updated.stderr)
        state = FakeGitHub.load(json.loads((dest / "gh-state.json").read_text()))
        self.assertEqual(state.pulls[number]["body"], body.read_text())
        finished = expect(0, "finish")
        self.assertEqual(finished.returncode, 0)
        for rel in (*BASELINE, *LIFECYCLE):
            if not (private and rel == ".github/workflows/codeql.yml"):
                self.assertTrue((repo / rel).is_file(), rel)
        self.assertFalse((repo / "scaffold/session").exists())

        listed = run("git", "ls-files")
        self.assertEqual(listed.returncode, 0, listed.stderr)
        self.assertEqual([t for t in listed.stdout.splitlines()
                          if t.startswith("scaffold/")], [])
        grep = run("git", "grep", "-l", "scaffold:")
        self.assertEqual((grep.returncode, grep.stdout), (1, ""), grep.stderr)  # 1: no match, not an error
        status = run("git", "status", "--porcelain", "--untracked-files=all")
        self.assertEqual((status.returncode, status.stdout), (0, ""), status.stderr)
        self.assertFalse((repo / "scaffold").exists())
        log = run("git", "log", "-1", "--format=%s")
        self.assertEqual(log.stdout.splitlines(), ["chore: remove the first session's state"])

    def refused(self, *args: str, script: Path = DEV / "rehearse", why: str) -> None:
        done = rehearse(*args, script=script)
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(len(done.stderr.splitlines()), 1, done.stderr)
        self.assertTrue(done.stderr.startswith("rehearse: "), done.stderr)
        self.assertIn(why, done.stderr)

    def test_rehearse_refuses_a_destination_inside_the_checkout(self):
        self.addCleanup(shutil.rmtree, DEV / "x", ignore_errors=True)
        self.refused(str(DEV / "x"), why="inside the Scaffold checkout")
        self.assertFalse((DEV / "x").exists())

    def test_rehearse_refuses_a_destination_that_is_not_empty(self):
        d = self.tempdir(); (d / "notes.md").write_text("mine")
        self.refused(str(d), why="not empty")
        self.assertEqual([p.name for p in d.iterdir()], ["notes.md"])

    def test_rehearse_refuses_a_destination_inside_a_git_work_tree(self):
        d = self.tempdir()
        subprocess.run(["git", "init", "-q", str(d)], env={**os.environ, **NO_GIT_CONFIG}, check=True)
        self.refused(str(d / "sub/dest"), why="git work tree")
        self.assertFalse((d / "sub").exists())

    def test_rehearse_refuses_while_the_stand_in_gh_is_not_executable(self):
        d = self.tempdir(); script = copy_of_scaffold(d / "copy")
        (d / "copy/dev/fakegh/gh").chmod(0o644)
        self.refused(str(d / "dest"), script=script, why="not executable")
        self.assertFalse((d / "dest").exists())

    def test_rehearse_removes_what_it_made_when_the_build_fails(self):
        d = self.tempdir(); script = copy_of_scaffold(d / "copy")
        shutil.rmtree(d / "copy/dev/tests/fixtures/template")                  # nothing to build the repository from
        (d / "empty").mkdir()
        for dest in (d / "new/dest", d / "empty"):
            with self.subTest(dest=dest):
                done = rehearse(str(dest), script=script)
                self.assertEqual(done.returncode, 1, done.stderr)
                self.assertEqual(len(done.stderr.splitlines()), 1, done.stderr)
                self.assertTrue(done.stderr.startswith("rehearse: "), done.stderr)
        self.assertFalse((d / "new").exists())                                 # made by rehearse, so removed
        self.assertEqual(list((d / "empty").iterdir()), [])                     # there before, so kept, empty

    def test_rehearse_with_a_brief_for_a_private_repository(self):
        d = self.tempdir()
        brief = d / "brief.md"
        brief.write_text("# Habits\n\nI want to make a habit tracking app.\n")
        dest = d / "scratch"
        built = rehearse(str(dest), "--private", "--brief", str(brief))
        self.assertEqual(built.returncode, 0, built.stderr)
        self.assertEqual((dest / "repo/README.md").read_text(), brief.read_text())
        self.assertTrue(json.loads((dest / "gh-state.json").read_text())["private"])
        def git(*args: str) -> subprocess.CompletedProcess:
            return subprocess.run(["git", *args], cwd=dest / "repo", env={**os.environ, **NO_GIT_CONFIG},
                                  capture_output=True, text=True)

        clean = git("status", "--porcelain")
        self.assertEqual((clean.returncode, clean.stdout), (0, ""))
        head = git("rev-parse", "main")
        remote = git("ls-remote", "origin", "main")                           # the docs pull request's base
        self.assertEqual(remote.returncode, 0, remote.stderr)
        self.assertEqual(remote.stdout, f"{head.stdout.strip()}\trefs/heads/main\n")


if __name__ == "__main__":
    unittest.main()
