import contextlib
import io
import os
import shutil
import subprocess
import tempfile
import unittest
import unittest.mock
from pathlib import Path

from dev.fake_github import NO_CODE_SCANNING, NO_SECRET_SCANNING, RULESETS_NEED_A_PLAN, FakeGitHub
from dev.tests import helpers
from dev.tests.helpers import make_instance
from firstsession.cli import main
from firstsession.git import PUSH_CHECK_TIMED_OUT, Git, GitError
from firstsession.lifecycle import _put_back, finish, init
from firstsession.markers import BANNER_BEGIN, BANNER_END
from firstsession.paths import Paths
from firstsession.state import RepoIdentity, load_repo, save_repo, save_unavailable

IDENTITY = (("user.name", "Scaffold Tests"), ("user.email", "tests@example.invalid"), ("commit.gpgsign", "false"))


@contextlib.contextmanager
def captured():
    """Captures stdout and stderr, so that the test's output stays clean; yields (stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        yield out, err


UNDER_WAY = ("a first session is already under way on origin/docs/first-session; resume it there "
             "(git switch docs/first-session), or start your own branch from its head, then run check. To start over "
             "instead, the owner deletes that branch on GitHub")
NOT_HELD = ("a first session is already under way on origin/docs/first-session, and this local docs/first-session "
            "does not hold it; put this branch on it (git switch -C docs/first-session origin/docs/first-session), "
            "then run check. To start over instead, the owner deletes that branch on GitHub")
OWN_COMMITS = ("a first session is already under way on origin/docs/first-session, and this local docs/first-session "
               "has commits of its own that origin's lacks; start your own branch from origin's head "
               "(git switch -c <a-new-branch-name> origin/docs/first-session), then run check. To start over "
               "instead, the owner deletes that branch on GitHub")


class Init(unittest.TestCase):
    """init in a repository that is a new project: its main holds what GitHub or the template put there."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name) / "repo"; shutil.copytree(helpers.TEMPLATE, root)
        self.p = Paths(root); self.git = Git(root)
        self.bare = Path(self.tmp.name) / "origin.git"
        Git(Path(self.tmp.name)).run("init", "-q", "--bare", str(self.bare))
        self.git.run("init", "-q", "-b", "main")
        for key, value in IDENTITY:
            self.git.run("config", key, value); Git(self.bare).run("config", key, value)
        self.git.run("remote", "add", "origin", str(self.bare))
        self.commit_all("Initial commit"); self.git.run("push", "-q", "origin", "main")
        self.git.run("switch", "-q", "-c", "docs/first-session")

    def commit_all(self, subject="chore: change"):
        self.git.run("add", "-A"); self.git.run("commit", "-qm", subject)

    def push(self):
        """Commit to main, push it, and come back to the session's branch."""
        self.git.run("switch", "-q", "main"); self.commit_all(); self.git.run("push", "-q", "origin", "main")
        self.git.run("switch", "-q", "docs/first-session")

    def init(self, fake=None, env=None, paths=None):
        with captured() as (out, err):
            code = init(paths or self.p, (fake or FakeGitHub()).runner,
                        {"GH_REPO": "octo/demo"} if env is None else env)
        self.stdout, self.stderr = out.getvalue(), err.getvalue()
        return code

    def out(self): return self.stdout

    def tracked_or_written(self):
        return self.git.run("ls-files", "-z", "--cached", "--others", "--exclude-standard").stdout.split("\0")

    def test_init_deletes_nothing_and_installs_the_three_skeletons(self):
        before = set(self.git.ls_files())
        self.assertEqual(self.init(), 0)
        self.assertLessEqual(before - {"AGENTS.md", "CLAUDE.md"}, set(self.tracked_or_written()))
        self.assertIn("<!-- scaffold:banner -->", (self.p.root / "AGENTS.md").read_text())
        self.assertIn("`scaffold:first-session`", (self.p.root / "AGENTS.md").read_text())
        self.assertEqual((self.p.root / "CLAUDE.md").read_text().strip(), "@AGENTS.md")
        self.assertTrue((self.p.root / ".github/copilot-instructions.md").is_file())

    def test_init_says_which_files_it_replaced(self):
        self.assertEqual(self.init(), 0)
        self.assertIn("Replaced: AGENTS.md (the earlier text is on main)", self.out())
        self.assertIn("Installed: AGENTS.md, CLAUDE.md, .github/copilot-instructions.md", self.out())
        self.assertNotIn("Replaced: .github/copilot-instructions.md", self.out())

    def test_a_file_whose_text_is_the_same_is_installed_without_a_replaced_line(self):
        self.assertEqual((self.p.root / "CLAUDE.md").read_text(), (self.p.templates / "project/CLAUDE.md").read_text())
        self.assertEqual(self.init(), 0)
        self.assertIn("Installed: AGENTS.md, CLAUDE.md, .github/copilot-instructions.md", self.out())
        self.assertNotIn("Replaced: CLAUDE.md", self.out())
        self.assertIn("Replaced: AGENTS.md (the earlier text is on main)", self.out())

    def test_the_banner_is_the_one_the_brief_gives(self):
        self.init()
        agents = (self.p.root / "AGENTS.md").read_text()
        banner = agents[agents.index(BANNER_BEGIN):agents.index(BANNER_END) + len(BANNER_END)]
        self.assertEqual(banner, "\n".join([
            "<!-- scaffold:banner -->", "# First session under way", "",
            "This repository's first session has started and is not finished. Nothing here describes a product yet.",
            "",
            "- **To continue it:** load the `scaffold:first-session` skill of the `scaffold` plugin and follow it "
            "from the "
            "stage it points you to. Do not write product code during the first session.",
            "- **If the skill is not available:** stop and tell the owner that the `scaffold` plugin must be installed "
            "and turned on.", "<!-- scaffold:banner-end -->"]))

    def test_a_second_init_leaves_a_half_written_agents_md_alone(self):
        self.init()
        agents = self.p.root / "AGENTS.md"
        agents.write_text(agents.read_text() + "\n## Commands\nmake test\n")
        self.assertEqual(self.init(), 0)
        self.assertIn("make test", agents.read_text())
        self.assertNotIn("Installed:", self.out())

    def test_success_records_the_repository_and_says_what_comes_next(self):
        self.assertEqual(self.init(), 0)
        self.assertTrue(self.p.session.is_dir())
        self.assertEqual(load_repo(self.p), RepoIdentity("octo", "demo", False, "main"))
        self.assertIn("octo/demo", self.out()); self.assertIn("public", self.out())
        self.assertTrue(self.out().rstrip().endswith("Next: follow Stage 1 of the scaffold:first-session skill."))
        self.assertNotIn("GitHub Free", self.out())
        self.assertEqual(Git(self.bare).run("for-each-ref", "--format=%(refname)").stdout.split(), ["refs/heads/main"])
        self.assertEqual(self.init(), 0)                                                    # harmless twice

    def test_init_refuses_a_repository_whose_main_has_no_commit(self):
        empty = Path(self.tmp.name) / "empty.git"; Git(self.p.root).run("init", "-q", "--bare", str(empty))
        self.git.run("remote", "set-url", "origin", str(empty))
        self.assertEqual(self.init(), 2)
        self.assertIn('the default branch "main" has no commit yet; the repository\'s owner gives it its first commit '
                      "(adding a README on GitHub is enough), then run init again", self.stderr)
        self.assertFalse(self.p.repo.exists())

    def test_init_refuses_a_repository_that_is_not_a_new_project(self):
        (self.p.root / "src").mkdir(); (self.p.root / "src/app.py").write_text("print()\n"); self.push()
        before = (self.p.root / "AGENTS.md").read_bytes()
        self.assertEqual(self.init(), 2)
        self.assertIn("this repository is not a new project: it already holds src/app.py; bringing an existing project "
                      "to the conventions is not part of the first session", self.stderr)
        self.assertFalse(self.p.repo.exists()); self.assertEqual((self.p.root / "AGENTS.md").read_bytes(), before)

    def test_the_refusal_names_at_most_ten_paths(self):
        for n in range(12):
            (self.p.root / f"f{n:02}.py").write_text("x\n")
        self.push()
        self.assertEqual(self.init(), 2)
        self.assertIn("f09.py", self.stderr)
        self.assertNotIn("f10.py", self.stderr)
        self.assertIn("2 more", self.stderr)

    def test_init_accepts_a_readme_a_licence_and_a_gitignore_from_github(self):
        for path in self.git.ls_files():
            self.git.run("rm", "-rfq", path)
        for name in ("README.md", "LICENSE", ".gitignore"):
            (self.p.root / name).write_text("x\n")
        self.push()
        self.assertEqual(self.init(), 0)

    def test_init_refuses_the_plugin_s_own_repository(self):
        plugin = Paths(self.p.root, home=self.p.root / "plugin")
        self.assertEqual(self.init(paths=plugin), 2)
        self.assertIn("this is the scaffold plugin's own repository; run the first session in the project's repository",
                      self.stderr)
        self.assertFalse(plugin.repo.exists())
        self.assertFalse((self.p.root / ".github/copilot-instructions.md").exists())

    def test_a_failed_fetch_is_not_a_branch_with_no_commit(self):
        self.git.run("remote", "set-url", "origin", str(Path(self.tmp.name) / "gone.git"))
        with unittest.mock.patch.object(Git, "can_push", return_value=(True, "")):
            self.assertEqual(self.init(), 2)
        self.assertIn('could not read "main" from origin: ', self.stderr)
        self.assertIn("; check the network and that this agent can read the repository, then run init again",
                      self.stderr)
        self.assertNotIn("no commit yet", self.stderr); self.assertFalse(self.p.repo.exists())

    def test_init_refuses_over_uncommitted_changes_to_a_skeleton_and_names_each(self):
        agents = self.p.root / "AGENTS.md"; agents.write_text("my own notes\n")
        (self.p.root / ".github/copilot-instructions.md").write_text("mine\n")
        self.assertEqual(self.init(), 2)
        self.assertIn("AGENTS.md has uncommitted changes; commit or discard them, then run init again", self.stderr)
        self.assertIn(".github/copilot-instructions.md has uncommitted changes; commit or discard them", self.stderr)
        self.assertNotIn("CLAUDE.md has", self.stderr)
        self.assertEqual(agents.read_text(), "my own notes\n"); self.assertFalse(self.p.repo.exists())

    def test_an_untracked_skeleton_counts_as_uncommitted(self):
        self.git.run("rm", "-q", "CLAUDE.md"); self.git.run("commit", "-qm", "drop it")
        (self.p.root / "CLAUDE.md").write_text("mine\n")
        self.assertEqual(self.init(), 2); self.assertIn("CLAUDE.md has uncommitted changes", self.stderr)

    def test_replaced_says_where_the_earlier_text_really_is(self):
        (self.p.root / ".github/copilot-instructions.md").write_text("added on the session's branch\n")
        self.commit_all()
        self.assertEqual(self.init(), 0)
        self.assertIn("Replaced: AGENTS.md (the earlier text is on main)", self.out())
        self.assertIn("Replaced: .github/copilot-instructions.md (the earlier text is in this branch's history)",
                      self.out())

    def test_init_refuses_on_the_default_branch(self):
        self.git.run("switch", "-q", "main")
        self.assertEqual(self.init(), 2)
        self.assertIn('you are on "main"; create the session\'s branch first, for example: '
                      'git switch -c docs/first-session',
                      self.stderr)
        self.assertFalse(self.p.repo.exists())
        self.assertNotIn("scaffold:banner", (self.p.root / "AGENTS.md").read_text())

    def checkout_without_a_commit(self, origin: Path) -> Path:
        """A real clone of `origin` in which nothing is committed, on an unborn `docs/first-session`."""
        root = Path(self.tmp.name) / "fresh"; shutil.rmtree(root, ignore_errors=True)
        subprocess.run(["git", "clone", "-q", str(origin), str(root)], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(root), "symbolic-ref", "HEAD", "refs/heads/docs/first-session"], check=True)
        return root

    def test_a_clone_of_an_empty_repository_is_refused_for_its_missing_commit_not_for_push_access(self):
        empty = Path(self.tmp.name) / "empty.git"; Git(self.p.root).run("init", "-q", "--bare", str(empty))
        fresh = Paths(self.checkout_without_a_commit(empty))
        before = Git(fresh.root).run("status", "--porcelain").stdout
        self.assertEqual(self.init(paths=fresh), 2)
        self.assertIn('the default branch "main" has no commit yet; the repository\'s owner gives it its first commit '
                      "(adding a README on GitHub is enough), then run init again", self.stderr)
        self.assertNotIn("cannot push", self.stderr)
        self.assertFalse(fresh.repo.exists())
        self.assertEqual(Git(fresh.root).run("status", "--porcelain").stdout, before)

    def test_a_checkout_with_no_commit_whose_origin_has_main_is_refused_with_the_fix(self):
        fresh = Paths(self.checkout_without_a_commit(self.bare))      # self.bare holds main with commits
        self.assertEqual(self.init(paths=fresh), 2)
        self.assertIn('this checkout has no commit, but "main" on origin has; cut the session\'s branch from it, for '
                      "example: git switch -c docs/first-session origin/main", self.stderr)
        self.assertFalse(fresh.repo.exists()); self.assertFalse((fresh.root / "AGENTS.md").exists())
        self.assertFalse((fresh.root / ".github").exists())

    def test_the_fix_the_refusal_names_works_on_an_unborn_branch_of_either_name(self):
        for unborn in ("docs/first-session", "main"):
            with self.subTest(unborn=unborn):
                fresh = self.checkout_without_a_commit(self.bare)
                subprocess.run(["git", "-C", str(fresh), "symbolic-ref", "HEAD", f"refs/heads/{unborn}"], check=True)
                self.assertIsNotNone(Git(fresh).branch_files("main"))
                done = subprocess.run(["git", "-C", str(fresh), "switch", "-c", "docs/first-session", "origin/main"],
                                      capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertTrue(Git(fresh).has_commit())

    def test_the_push_check_is_still_made_where_the_checkout_has_commits(self):
        with unittest.mock.patch.object(Git, "can_push", return_value=(False, "denied")) as push:
            self.assertEqual(self.init(), 2)
        push.assert_called_once(); self.assertIn("this agent cannot push to the repository: denied", self.stderr)

    def test_a_template_repository_is_no_longer_refused(self):
        self.assertEqual(self.init(FakeGitHub(is_template=True)), 0)

    def test_a_refused_init_changes_nothing(self):
        self.assertEqual(self.init(FakeGitHub(has_issues=False)), 2)
        self.assertEqual(self.git.run("status", "--porcelain").stdout, ""); self.assertFalse(self.p.repo.exists())

    def test_a_private_repository_hears_what_github_free_offers_only_to_public_ones(self):
        self.assertEqual(self.init(FakeGitHub(private=True)), 0)
        text = " ".join(self.out().split())
        self.assertIn("Repository: octo/demo (private)", text)
        for phrase in ("GitHub Free plan", "rulesets, secret scanning and push protection, and code scanning",
                       "only to public repositories", "records it as not available"):
            self.assertIn(phrase, text)

    def test_reports_every_problem_and_changes_nothing(self):
        self.git.run("remote", "set-url", "origin", "/nonexistent/remote.git")
        self.assertEqual(self.init(FakeGitHub(default_branch="trunk", has_issues=False)), 2)
        for expected in ['the default branch is "trunk"', "issues are turned off", "cannot push"]:
            self.assertIn(expected, self.stderr)
        self.assertFalse(self.p.repo.exists())

    def test_unreadable_repository(self):
        fake = FakeGitHub(); fake.refuse.add(("GET", ""))
        self.assertEqual(self.init(fake), 2)
        self.assertIn("gh cannot read octo/demo", self.stderr)

    def test_no_repository_known(self):
        self.git.run("remote", "set-url", "origin", "/tmp/x.git")
        self.assertEqual(self.init(env={}), 2)
        self.assertIn("set GH_REPO=owner/name", self.stderr)

    def test_without_gh_repo_the_origin_names_the_repository(self):
        self.git.run("remote", "set-url", "origin", "https://github.com/acme/widget.git")
        # Pushes go to the local bare repository, not to GitHub.
        self.git.run("remote", "set-url", "--push", "origin", str(self.bare))
        with unittest.mock.patch.object(Git, "branch_files", return_value=["README.md"]), \
                unittest.mock.patch.object(Git, "origin_branch_holds", return_value=None):  # github.com is unreachable
            self.assertEqual(self.init(FakeGitHub("acme", "widget"), env={}), 0, self.stderr)
        self.assertEqual(load_repo(self.p), RepoIdentity("acme", "widget", False, "main"))

    def test_refuses_a_gh_repo_that_is_not_the_origin(self):
        self.git.run("remote", "set-url", "origin", "https://github.com/acme/widget.git")
        self.git.run("remote", "set-url", "--push", "origin", str(self.bare))
        fake = FakeGitHub()
        self.assertEqual(self.init(fake), 2)
        self.assertIn("GH_REPO names octo/demo, but origin is acme/widget on GitHub", self.stderr)
        self.assertEqual(fake.calls, []); self.assertFalse(self.p.repo.exists())
        with unittest.mock.patch.object(Git, "branch_files", return_value=["README.md"]), \
                unittest.mock.patch.object(Git, "origin_branch_holds", return_value=None):
            self.assertEqual(self.init(FakeGitHub("Acme", "Widget"), env={"GH_REPO": "Acme/Widget"}), 0, self.stderr)

    def test_a_push_check_that_times_out_says_to_check_the_network(self):
        timed_out = f"{PUSH_CHECK_TIMED_OUT} after 60 seconds"
        with unittest.mock.patch.object(Git, "can_push", return_value=(False, timed_out)):
            self.assertEqual(self.init(), 2)
        self.assertIn(f"{timed_out}; check the network and that `origin` is reachable, then run init again",
                      self.stderr)
        self.assertNotIn("write access", self.stderr)

    def test_gh_missing(self):
        def gh_missing(argv, stdin):
            raise FileNotFoundError("gh")
        with captured() as (_, err):
            self.assertEqual(init(self.p, gh_missing, {"GH_REPO": "octo/demo"}), 2)
        self.assertIn("the GitHub CLI (gh) is not installed", err.getvalue())

    def test_a_checkout_with_no_origin_remote_is_refused_for_that_and_not_for_main(self):
        self.git.run("remote", "remove", "origin")
        before = self.git.run("status", "--porcelain").stdout
        self.assertEqual(self.init(), 2)
        self.assertEqual(self.stderr, "first-session: this directory is not a checkout of octo/demo: it has no origin "
                                      "remote; run init in a clone of the repository\n")
        self.assertFalse(self.p.repo.exists()); self.assertEqual(self.git.run("status", "--porcelain").stdout, before)

    def test_a_checkout_with_no_origin_remote_and_no_gh_repo_is_refused_for_that_alone(self):
        self.git.run("remote", "remove", "origin")
        self.assertEqual(self.init(env={}), 2)
        self.assertEqual(self.stderr, "first-session: this directory is not a checkout of a GitHub repository: it has "
                                      "no origin remote; run init in a clone of the repository\n")
        self.assertNotIn("GH_REPO", self.stderr); self.assertFalse(self.p.repo.exists())

    def test_a_malformed_gh_repo_does_not_hide_the_missing_origin(self):
        self.git.run("remote", "remove", "origin")
        self.assertEqual(self.init(env={"GH_REPO": "demo"}), 2)
        self.assertIn("it has no origin remote; run init in a clone of the repository", self.stderr)
        self.assertNotIn("GH_REPO", self.stderr)

    def test_init_refuses_where_no_branch_is_checked_out(self):
        self.git.run("checkout", "-q", "--detach", "main")
        self.assertEqual(self.init(), 2)
        self.assertIn("no branch is checked out (HEAD is detached); create the session's branch first, for example: "
                      "git switch -c docs/first-session", self.stderr)
        self.assertFalse(self.p.repo.exists())
        self.assertNotIn("scaffold:banner", (self.p.root / "AGENTS.md").read_text())

    def test_replaced_says_on_main_only_where_the_text_replaced_is_main_s(self):
        (self.p.root / "AGENTS.md").write_text("the session's branch's own guide\n"); self.commit_all()
        self.assertEqual(self.init(), 0)
        self.assertIn("Replaced: AGENTS.md (the earlier text is in this branch's history)", self.out())
        self.assertNotIn("Replaced: AGENTS.md (the earlier text is on main)", self.out())

    def test_files_that_were_already_on_main_are_not_judged_by_f_paths(self):
        from firstsession.check_files import Status, check_files
        from firstsession.state import Lock
        for rel in ("README", ".github/workflows/ci.yml", ".github/SECURITY.md"):
            (self.p.root / rel).parent.mkdir(parents=True, exist_ok=True); (self.p.root / rel).write_text("x\n")
        self.push(); self.git.run("merge", "-q", "--ff-only", "main")       # the session's branch is cut from main
        self.assertEqual(self.init(), 0)
        def paths_item():
            self.git.run("add", "-A")
            return [r for r in check_files(self.p, None, load_repo(self.p), Lock(), {}, self.git.ls_files())
                    if r.id == "F-PATHS"][0]
        self.assertEqual((paths_item().status, paths_item().detail), (Status.PASS, ""))
        (self.p.root / "Makefile").write_text("all:\n")
        r = paths_item()
        self.assertEqual((r.status, r.detail), (Status.FAIL, "outside the allowed paths: Makefile"))
        self.git.run("commit", "-qm", "chore: the session's work")
        self.git.run("checkout", "-q", "--orphan", "other"); self.git.run("commit", "-qm", "unrelated")
        r = paths_item()
        self.assertEqual(r.status, Status.UNVERIFIED)
        self.assertEqual(r.detail, "this branch shares no history with main, or this clone is shallow and lacks the "
                                   "commits they share; git rev-parse --is-shallow-repository tells which: where it "
                                   "prints true, run git fetch --unshallow origin first, and where it prints false, "
                                   "cut the session's branch from main")

    def session_on_origin(self) -> None:
        """Run init on docs/first-session, commit its work and push the branch to origin."""
        self.assertEqual(self.init(), 0)
        self.commit_all("chore: start the first session"); self.git.run("push", "-q", "origin", "docs/first-session")

    def clone(self, *switch: str) -> Paths:
        """A fresh clone of origin, switched with `git switch <switch>`."""
        root = Path(self.tmp.name) / "clone"; shutil.rmtree(root, ignore_errors=True)
        subprocess.run(["git", "clone", "-q", str(self.bare), str(root)], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(root), "switch", "-q", *switch], check=True, capture_output=True)
        return Paths(root)

    def test_init_refuses_to_start_a_second_session_beside_one_under_way_on_origin(self):
        self.session_on_origin()
        fresh = self.clone("-c", "claude/a-new-session", "origin/main")
        before = Git(fresh.root).run("status", "--porcelain").stdout
        self.assertEqual(self.init(paths=fresh), 2)
        self.assertIn(UNDER_WAY, self.stderr)
        self.assertFalse(fresh.repo.exists())
        self.assertEqual(Git(fresh.root).run("status", "--porcelain").stdout, before)
        self.assertNotIn("scaffold:banner", (fresh.root / "AGENTS.md").read_text())

    def test_init_on_the_session_s_own_branch_or_one_cut_from_its_head_is_not_refused(self):
        self.session_on_origin()
        self.assertEqual(self.init(), 0)                                  # the session's own branch, a second time
        self.assertEqual(self.init(paths=self.clone("docs/first-session")), 0, self.stderr)
        resumed = self.clone("-c", "claude/resumed", "origin/docs/first-session")
        self.assertEqual(self.init(paths=resumed), 0, self.stderr)

    def test_init_is_not_refused_where_origin_has_no_session_branch(self):
        fresh = self.clone("-c", "claude/a-new-session", "origin/main")
        self.assertEqual(self.init(paths=fresh), 0, self.stderr)

    def switch(self, paths: Paths, *args: str) -> None:
        subprocess.run(["git", "-C", str(paths.root), *args], check=True, capture_output=True)

    def test_a_fresh_clone_on_main_is_told_the_remedy_that_works_not_to_cut_a_branch_from_main(self):
        self.session_on_origin()
        fresh = self.clone("main")
        self.assertEqual(self.init(paths=fresh), 2)
        self.assertEqual(self.stderr, f"first-session: {UNDER_WAY}\n")
        self.assertNotIn("create the session's branch first", self.stderr)
        self.switch(fresh, "switch", "-q", "docs/first-session")             # the remedy, as given
        self.assertEqual(self.init(paths=fresh), 0, self.stderr)

    def test_a_detached_head_is_told_the_same(self):
        self.session_on_origin()
        fresh = self.clone("--detach", "origin/main")
        self.assertEqual(self.init(paths=fresh), 2)
        self.assertEqual(self.stderr, f"first-session: {UNDER_WAY}\n")

    def test_a_branch_cut_from_main_by_the_old_advice_is_told_how_to_put_it_on_the_session(self):
        self.session_on_origin()
        fresh = self.clone("main")
        self.switch(fresh, "switch", "-q", "-c", "docs/first-session")       # what the old refusal told the agent to run
        self.assertEqual(self.init(paths=fresh), 2)
        self.assertEqual(self.stderr, f"first-session: {NOT_HELD}\n")
        self.assertFalse(fresh.repo.exists())
        self.switch(fresh, "switch", "-q", "-C", "docs/first-session", "origin/docs/first-session")   # the remedy
        self.assertEqual(self.init(paths=fresh), 0, self.stderr)
        self.assertEqual(Git(fresh.root).current_branch(), "docs/first-session")

    def test_a_local_session_branch_with_commits_of_its_own_is_not_offered_the_reset(self):
        self.session_on_origin()
        fresh = self.clone("main")
        self.switch(fresh, "switch", "-q", "-c", "docs/first-session")
        (fresh.root / "notes.md").write_text("mine\n")
        self.switch(fresh, "add", "-A")
        self.switch(fresh, "-c", "user.name=T", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                    "commit", "-qm", "docs: my own")
        self.assertEqual(self.init(paths=fresh), 2)
        self.assertEqual(self.stderr, f"first-session: {OWN_COMMITS}\n")
        self.assertNotIn("-C", self.stderr)

    def test_a_checkout_that_descends_from_the_session_s_head_without_holding_its_state_is_not_refused(self):
        self.session_on_origin()
        fresh = self.clone("-c", "claude/harness-branch", "origin/docs/first-session")
        self.switch(fresh, "rm", "-q", fresh.repo.relative_to(fresh.root).as_posix())
        self.switch(fresh, "-c", "user.name=T", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                    "commit", "-qm", "chore: drop the state")
        self.assertFalse(fresh.repo.exists())
        self.assertEqual(self.init(paths=fresh), 0, self.stderr)       # only the descent from origin's head lets it pass

    def test_a_harness_branch_started_from_the_session_s_head_with_work_on_top_is_not_refused(self):
        self.session_on_origin()
        fresh = self.clone("-c", "claude/harness-branch", "origin/docs/first-session")
        (fresh.root / "docs").mkdir(exist_ok=True); (fresh.root / "docs/PRODUCT.md").write_text("# Product\n")
        self.switch(fresh, "add", "-A")
        self.switch(fresh, "-c", "user.name=T", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                    "commit", "-qm", "docs: product")
        self.assertEqual(self.init(paths=fresh), 0, self.stderr)

    def test_origin_that_cannot_be_read_for_the_session_branch_is_not_a_session_that_is_not_under_way(self):
        fresh = self.clone("-c", "claude/a-new-session", "origin/main")
        real = Git._network
        def network(git, *args):
            if "refs/heads/docs/first-session" in args:
                return subprocess.CompletedProcess(args, 128, "", "fatal: unable to access origin")
            return real(git, *args)
        with unittest.mock.patch.object(Git, "_network", network):
            self.assertEqual(self.init(paths=fresh), 2)
        self.assertEqual(self.stderr, 'first-session: could not read "docs/first-session" from origin: fatal: unable '
                                      'to access origin; check the network and that this agent can read the repository, '
                                      'then run init again\n')
        self.assertNotIn("under way", self.stderr)


class BranchFiles(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "repo"; self.root.mkdir(); self.git = Git(self.root)
        self.git.run("init", "-q", "-b", "main")
        for key, value in IDENTITY:
            self.git.run("config", key, value)

    def commit(self, name):
        (self.root / name).parent.mkdir(exist_ok=True); (self.root / name).write_text("x\n")
        self.git.run("add", "-A"); self.git.run("commit", "-qm", f"add {name}")

    def test_the_local_branch_where_there_is_no_origin(self):
        self.commit("README.md"); self.commit("docs/a.md")
        self.assertEqual(sorted(self.git.branch_files("main")), ["README.md", "docs/a.md"])

    def test_a_branch_with_no_commit_has_none(self):
        self.assertIsNone(self.git.branch_files("main"))
        self.commit("README.md")
        self.assertIsNone(self.git.branch_files("trunk"))

    def test_origin_is_fetched_and_the_local_branch_is_not_read(self):
        bare = Path(self.tmp.name) / "origin.git"; Git(self.root).run("init", "-q", "--bare", str(bare))
        self.commit("README.md")
        self.git.run("remote", "add", "origin", str(bare))
        self.git.run("push", "-q", "origin", "main")
        self.commit("local-only.md")                                                        # not pushed
        self.assertEqual(self.git.branch_files("main"), ["README.md"])
        self.assertEqual(self.git.run("rev-parse", "--verify", "-q", "refs/remotes/origin/main").returncode, 0)

    def test_an_unreadable_origin_raises_instead_of_answering_none(self):
        self.commit("README.md"); self.git.run("remote", "add", "origin", str(Path(self.tmp.name) / "gone.git"))
        with self.assertRaises(GitError):
            self.git.branch_files("main")

    def test_an_origin_without_the_branch_has_none(self):
        bare = Path(self.tmp.name) / "origin.git"; Git(self.root).run("init", "-q", "--bare", str(bare))
        self.commit("README.md"); self.git.run("remote", "add", "origin", str(bare))
        self.assertIsNone(self.git.branch_files("main"))


class Finish(helpers.AppliedInstance, unittest.TestCase):
    def setUp(self):
        super().setUp()
        with captured():
            main(["record", "gate", "1", "--text", "Approved."], paths=self.p)
            main(["record", "pr", "7"], paths=self.p)
        g = Git(self.p.root); g.run("add", "-A"); g.run("commit", "-qm", "docs: establish product spec and roadmap")

    def head(self) -> str:
        return Git(self.p.root).run("rev-parse", "HEAD").stdout

    def finish(self):
        with captured() as (out, err):
            code = finish(self.p, self.fake.runner)
        self.stdout, self.stderr = out.getvalue(), err.getvalue()
        return code

    def out(self): return self.stdout

    def commit_all(self):
        g = Git(self.p.root); g.run("add", "-A"); g.run("commit", "-qm", "docs: add notes")

    def commit_count(self) -> int:
        return int(Git(self.p.root).run("rev-list", "--count", "HEAD").stdout)

    def last_subject(self) -> str:
        return Git(self.p.root).run("log", "-1", "--format=%s").stdout.strip()

    def assert_unchanged(self, head: str):
        """The repository is as finish found it: same HEAD, clean tree, Scaffold still there."""
        self.assertEqual(self.head(), head); self.assertTrue(Git(self.p.root).is_clean())
        self.assertTrue(self.p.manifest.is_file())

    def test_finish_removes_the_session_and_the_banner_in_one_commit_and_nothing_else(self):
        (self.p.root / "scaffold/notes.md").write_text("the project's own\n"); self.commit_all()
        cache = self.p.session / "tmp/leftover.cache"                               # ignored, so the tree is clean
        cache.parent.mkdir(); cache.write_bytes(b"")
        count = self.commit_count()
        self.assertEqual(self.finish(), 0)
        self.assertEqual(self.commit_count(), count + 1)
        self.assertEqual(self.last_subject(), "chore: remove the first session's state")
        self.assertFalse(self.p.session.exists())
        self.assertTrue((self.p.root / "scaffold/notes.md").is_file())
        self.assertNotIn("scaffold:banner", (self.p.root / "AGENTS.md").read_text())
        self.assertIn("Lendwell", (self.p.root / "AGENTS.md").read_text())
        tracked = Git(self.p.root).ls_files()
        self.assertEqual([t for t in tracked if t.startswith("scaffold/")], ["scaffold/notes.md"])
        self.assertIn(".github/workflows/pr-conventions.yml", tracked)                      # finish removes no workflow
        self.assertIn("### First-session readiness", self.out())
        self.assertIn("The first session's state is removed in one commit. Push it, then update the pull request body "
                      "with the report above.", self.out())
        self.assertNotIn("git reset", self.out())

    def test_finish_leaves_no_empty_scaffold_directory_where_it_held_only_the_session(self):
        self.assertEqual(self.finish(), 0)
        self.assertFalse(self.p.scaffold.exists())

    def test_refuses_a_dirty_tree(self):
        head = self.head(); (self.p.root / "README.md").write_text("changed")
        with captured() as (_, err):
            self.assertEqual(finish(self.p, self.fake.runner), 1)
        self.assertEqual(self.head(), head); self.assertTrue(self.p.manifest.is_file())
        self.assertIn("commit or discard your changes first", err.getvalue())

    def test_refuses_while_an_item_fails(self):
        head = self.head(); self.fake.labels.pop("epic")
        with captured() as (_, err):
            self.assertEqual(finish(self.p, self.fake.runner), 1)
        self.assert_unchanged(head)
        self.assertIn("FAIL  G-LABELS  ", err.getvalue())
        self.assertIn("finish refused: nothing was removed", err.getvalue())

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
        g = Git(self.p.root)
        g.run("rm", "-q", ".github/workflows/codeql.yml")
        g.run("add", "-A")
        g.run("commit", "-qm", "ci: drop codeql")
        with captured():
            self.assertEqual(finish(self.p, self.fake.runner), 0)

    def test_what_github_declines_on_a_private_repository_does_not_block(self):
        """A credential without admin rights on a private repository on GitHub Free: apply hands the settings to the
        owner, GitHub tells the owner the plan does not offer three features, and the agent records its answers."""
        self.fake.private, self.fake.admin = True, False
        self.fake.rulesets.clear(); self.fake.private_vulnerability_reporting = False
        self.fake.refuse |= {("POST", "rulesets"), ("PATCH", ""), ("PUT", "vulnerability-alerts"),
                             ("PUT", "automated-security-fixes"), ("GET", "code-scanning")}
        save_repo(self.p, RepoIdentity("octo", "demo", True, "main"))
        declined = {"G-RULESET": RULESETS_NEED_A_PLAN, "G-RULESET-RELEASE": RULESETS_NEED_A_PLAN,
                    "G-SECRET-SCANNING": NO_SECRET_SCANNING,
                    "G-PUSH-PROTECTION": NO_SECRET_SCANNING, "F-CODEQL": NO_CODE_SCANNING}
        with captured() as (out, _):
            self.assertEqual(main(["apply"], paths=self.p, runner=self.fake.runner), 0)
            for id, text in declined.items():
                self.assertEqual(main(["record", "unavailable", id, "--text", text], paths=self.p), 0)
            for id in ("G-MERGE-SETTINGS", "G-DEPENDABOT-UPDATES"):
                self.assertEqual(main(["record", "confirm", id, "--text", "It is on."], paths=self.p), 0)
            self.assertEqual(main(["apply"], paths=self.p, runner=self.fake.runner), 0)         # the records stay
        self.assertIn("- F-CODEQL: reading code scanning was refused", out.getvalue())
        self.assertIn("remove .github/workflows/codeql.yml as the scaffold:first-session skill says", out.getvalue())
        g = Git(self.p.root); g.run("rm", "-q", ".github/workflows/codeql.yml"); g.run("add", "-A")
        g.run("commit", "-qm", "ci: remove CodeQL, code scanning is not available")
        with captured() as (out, _):
            self.assertEqual(finish(self.p, self.fake.runner), 0)
        for id, text in declined.items():
            self.assertIn(f"| NOT AVAILABLE | `{id}` |", out.getvalue())
            self.assertIn(text, out.getvalue())

    def test_a_banner_that_survives_aborts(self):
        agents = self.p.root / "AGENTS.md"
        agents.write_text("".join(line for line in agents.read_text().splitlines(keepends=True)
                                  if line.strip() != BANNER_END))
        Git(self.p.root).run("commit", "-qam", "docs: lose the banner's end"); head = self.head()
        with captured() as (_, err):
            self.assertEqual(finish(self.p, self.fake.runner), 1)
        self.assertIn(f"AGENTS.md:1: {BANNER_BEGIN}", err.getvalue())
        self.assert_unchanged(head); self.assertIn(BANNER_BEGIN, agents.read_text())

    def test_a_commit_git_refuses_puts_everything_back(self):
        g = Git(self.p.root); head = self.head()
        g.run("config", "--unset", "user.name")
        g.run("config", "--unset", "user.email")
        g.run("config", "user.useConfigOnly", "true")
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("GIT_AUTHOR_", "GIT_COMMITTER_")) and k != "EMAIL"}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")   # no identity anywhere, as on a bare runner
        with unittest.mock.patch.dict(os.environ, env, clear=True), captured() as (_, err):
            self.assertEqual(finish(self.p, self.fake.runner), 1)
        self.assertIn("Author identity unknown", err.getvalue()); self.assert_unchanged(head)

    def test_a_hook_that_refuses_the_commit_puts_everything_back(self):
        g = Git(self.p.root); head = self.head(); hooks = self.p.root / ".git/hooks"
        hook = hooks / "commit-msg"; hook.write_text("#!/bin/sh\nif head -n1 \"$1\" | grep -q '^chore:'; then\n"
                                                     "  echo 'no chore commits here' >&2; exit 1\nfi\n")
        hook.chmod(0o755); g.run("config", "core.hooksPath", str(hooks))
        with captured() as (_, err):
            self.assertEqual(finish(self.p, self.fake.runner), 1)
        self.assertIn("no chore commits here", err.getvalue()); self.assert_unchanged(head)

    def test_an_exception_during_removal_puts_everything_back(self):
        head = self.head(); agents = self.p.root / "AGENTS.md"; before = agents.read_bytes(); seen = []
        def fail(text):
            seen.append(agents.read_bytes()); raise OSError("disk full")
        with unittest.mock.patch("firstsession.lifecycle.strip_banner", side_effect=fail), captured() as (_, err):
            self.assertEqual(finish(self.p, self.fake.runner), 1)
        self.assertEqual(seen, [before])                                   # AGENTS.md is not truncated before the strip
        self.assertIn("OSError: disk full", err.getvalue()); self.assert_unchanged(head)
        with unittest.mock.patch("firstsession.lifecycle.strip_banner", side_effect=KeyboardInterrupt), captured():
            with self.assertRaises(KeyboardInterrupt):
                finish(self.p, self.fake.runner)
        self.assert_unchanged(head)

    def test_agents_md_is_kept_byte_for_byte(self):
        agents = self.p.root / "AGENTS.md"
        body = agents.read_bytes()[agents.read_bytes().index(b"# Lendwell"):]
        agents.write_bytes(agents.read_bytes() + b"Caf\xe9 is not UTF-8.\r\n")             # one Latin-1 byte, one CRLF
        Git(self.p.root).run("commit", "-qam", "docs: a stray byte")
        with captured():
            self.assertEqual(finish(self.p, self.fake.runner), 0)
        self.assertEqual(agents.read_bytes(), body + b"Caf\xe9 is not UTF-8.\r\n")

    def test_put_back_resets_before_it_prints(self):
        class Broken(io.StringIO):
            def write(self, s): raise OSError("stderr is gone")
        head = self.head(); Git(self.p.root).run("rm", "-r", "-q", "scaffold")              # half-way through a finish
        with contextlib.redirect_stderr(Broken()), self.assertRaises(OSError):
            _put_back(Git(self.p.root), head.strip(), "boom")
        self.assert_unchanged(head)

    def test_put_back_says_so_when_git_cannot_reset(self):
        with captured() as (_, err):
            self.assertEqual(_put_back(Git(self.p.root), "f" * 40, "boom"), 1)
        self.assertIn(f"could not restore the repository; run: git reset --hard {'f' * 40}", err.getvalue())
        self.assertNotIn("nothing was removed", err.getvalue())


if __name__ == "__main__":
    unittest.main()
