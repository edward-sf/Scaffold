"""The harness that rehearses a release leg: the repository it builds, and what the stand-in `gh` does to the origin
when a leg's calls go through it."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from dev.fake_github import FakeGitHub

ROOT = Path(__file__).resolve().parents[3]
CHECK = ROOT / "plugin/scripts/scaffold-check"
MARKER = "<!-- scaffold:review round=1 fix-now=0 -->"
EPIC_TITLE = "[v0.1.0] Counting"


class LegCase(unittest.TestCase):
    """A scratch repository built by rehearse-leg, with the stand-in `gh` and the origin it serves."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.dest = Path(self.tmp.name) / "leg"
        subprocess.run([str(ROOT / "scaffold/dev/rehearse-leg"), str(self.dest)], check=True, capture_output=True)
        self.repo = self.dest / "repo"
        self.env = dict(os.environ, PATH=f"{ROOT / 'scaffold/dev/fakegh'}:{os.environ['PATH']}", GH_REPO="octo/demo",
                        FAKE_GH_STATE=str(self.dest / "gh-state.json"), FAKE_GH_ORIGIN=str(self.dest / "origin.git"))

    def build(self):
        return self.dest, self.env

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.repo, check=True, capture_output=True, text=True).stdout

    def origin_git(self, *args):
        return self.git("--git-dir", str(self.dest / "origin.git"), *args, cwd=self.dest)

    def gh(self, *args, check=True):
        done = subprocess.run(["gh", *args], cwd=self.repo, env=self.env, capture_output=True, text=True)
        if check:
            self.assertEqual(done.returncode, 0, f"gh {' '.join(args)}\n{done.stdout}{done.stderr}")
        return done

    def api(self, method, path, *fields, check=True):
        """`gh api -X <method> repos/octo/demo/<path> <fields>`; the parsed answer, or the completed process if
        check is false."""
        done = self.gh("api", "-X", method, f"repos/octo/demo/{path}", *fields, check=check)
        if not check:
            return done
        return json.loads(done.stdout) if done.stdout.strip() else None

    def branch_exists(self, name):
        done = subprocess.run(["git", "--git-dir", str(self.dest / "origin.git"), "rev-parse", "--verify", "-q",
                               f"refs/heads/{name}"], capture_output=True, text=True)
        return done.returncode == 0

    def state(self) -> FakeGitHub:
        return FakeGitHub.load(json.loads((self.dest / "gh-state.json").read_text()))

    def push_branch(self, name, base="main", files=None, message="wip"):
        """A branch of one commit on origin/<base>, pushed."""
        self.git("fetch", "-q", "origin")
        self.git("switch", "-q", "-c", name, f"origin/{base}")
        for path, text in (files or {f"{name.replace('/', '-')}.txt": "x\n"}).items():
            (self.repo / path).write_text(text)
            self.git("add", path)
        self.git("commit", "-q", "-m", message)
        self.git("push", "-q", "-u", "origin", name)
        return self.git("rev-parse", "HEAD").strip()

    def open_pull(self, head, base, title, *fields):
        return self.api("POST", "pulls", "-f", f"title={title}", "-f", f"head={head}", "-f", f"base={base}", *fields)


class Harness(LegCase):
    def test_the_harness_builds_a_repository_ready_for_a_leg(self):
        dest, env = self.build()
        state = json.loads((dest / "gh-state.json").read_text())
        self.assertEqual(sorted(r["name"] for r in state["rulesets"].values()), ["Protect main", "Protect release branches"])
        self.assertIn("[v0.1.0] Counting", [i["title"] for i in state["issues"].values()])
        self.assertIn("Workflow conventions: Scaffold 2", (dest / "repo/AGENTS.md").read_text())
        self.assertIn("FAKE_GH_ORIGIN=", (dest / "env.txt").read_text())
        # The brief's call has no --repo, but the origin here is a local path, from which scaffold-check cannot tell
        # the repository; GH_REPO is read by gh, not by the script.
        check = subprocess.run([str(CHECK), "conventions", "--repo", "octo/demo", "--root", str(dest / "repo")],
                               env=env, capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout)

    def test_it_prints_the_lines_it_saves_with_the_origin_among_them(self):
        done = subprocess.run([str(ROOT / "scaffold/dev/rehearse-leg"), str(Path(self.tmp.name) / "again")],
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual((Path(self.tmp.name) / "again/env.txt").read_text(), done.stdout)
        names = [line.split("=")[0].removeprefix("export ") for line in done.stdout.splitlines()
                 if line.startswith("export ")]
        self.assertEqual(names, ["PATH", "FAKE_GH_STATE", "GH_REPO", "GH_HOST", "GH_CONFIG_DIR", "FAKE_GH_ORIGIN"])
        self.assertIn(f"FAKE_GH_ORIGIN={Path(self.tmp.name) / 'again/origin.git'}", done.stdout)

    def test_the_epic_has_two_features_and_the_release_preparation_last(self):
        state = self.state()
        epic = next(n for n, i in state.issues.items() if i["title"] == EPIC_TITLE)
        subs = [state.issues[n] for n in state.sub_issues[epic]]
        self.assertEqual(len(subs), 3)
        self.assertEqual(subs[-1]["title"], "Prepare v0.1.0")
        for issue in (state.issues[epic], *subs):
            self.assertEqual([a["login"] for a in issue["assignees"]], ["octo-maintainer"], issue["title"])
            self.assertIsNotNone(issue["milestone"], issue["title"])
            self.assertTrue(any(l["name"].startswith("area:") for l in issue["labels"]), issue["title"])

    def test_the_planted_flaw_sits_in_code_no_planned_task_touches(self):
        reader = (self.repo / "wordcount/reader.py").read_text()
        self.assertRegex(reader, r"except Exception:\n\s+return \"\"")
        state = self.state()
        epic = next(n for n, i in state.issues.items() if i["title"] == EPIC_TITLE)
        for n in state.sub_issues[epic]:
            self.assertNotIn("reader", state.issues[n]["body"].lower(), state.issues[n]["title"])
        self.assertTrue((self.repo / "tests/test_reader.py").is_file())
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_no_trace_of_the_first_session_is_left(self):
        tracked = self.git("ls-files").splitlines()
        self.assertEqual([t for t in tracked if t.startswith(("scaffold/", "plugin/", ".claude-plugin/"))], [])
        self.assertNotIn(".github/workflows/first-session.yml", tracked)
        grep = subprocess.run(["git", "grep", "-l", "scaffold:"], cwd=self.repo, capture_output=True, text=True)
        self.assertEqual((grep.returncode, grep.stdout), (1, ""))
        self.assertEqual(self.git("rev-parse", "main"), self.origin_git("rev-parse", "main"))

    def test_checks_pass_on_any_commit_only_where_the_switch_is_on(self):
        any_sha = "a" * 40
        runs = self.api("GET", f"commits/{any_sha}/check-runs")
        self.assertEqual(sorted(r["name"] for r in runs["check_runs"]), ["PR Conventions", "Secret scan"])
        self.assertEqual({(r["status"], r["conclusion"]) for r in runs["check_runs"]}, {("completed", "success")})
        self.assertEqual(FakeGitHub().handle("GET", f"commits/{any_sha}/check-runs", None)[1],
                         {"total_count": 0, "check_runs": []})


class Merging(LegCase):
    def test_a_merge_through_the_stand_in_reaches_the_origin(self):
        dest, env = self.build(); repo = dest / "repo"
        def git(*args): return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout
        def gh(*args): return subprocess.run(["gh", "api", *args], cwd=repo, env=env, check=True, capture_output=True, text=True).stdout
        git("switch", "-c", "release/v0.1.0"); git("push", "-u", "origin", "release/v0.1.0")
        git("switch", "-c", "docs/2-note"); (repo / "NOTE.md").write_text("note\n")
        git("add", "NOTE.md"); git("commit", "-m", "wip"); git("push", "-u", "origin", "docs/2-note")
        number = json.loads(gh("-X", "POST", "repos/octo/demo/pulls", "-f", "title=docs: add a note",
                               "-f", "head=docs/2-note", "-f", "base=release/v0.1.0"))["number"]
        gh("-X", "PUT", f"repos/octo/demo/pulls/{number}/merge", "-f", "merge_method=squash")
        git("fetch", "origin")
        self.assertEqual(git("log", "-1", "--format=%s", "origin/release/v0.1.0").strip(), f"docs: add a note (#{number})")
        self.assertEqual(git("rev-list", "--count", "origin/main..origin/release/v0.1.0").strip(), "1")

    def cut_release(self):
        self.git("push", "-q", "origin", "main:refs/heads/release/v0.1.0")

    def test_a_squash_merge_leaves_the_origin_and_the_state_as_github_would(self):
        self.cut_release()
        tip = self.push_branch("docs/2-note", "release/v0.1.0", message="wip")
        number = self.open_pull("docs/2-note", "release/v0.1.0", "docs: add a note", "-f", "body=About it.")["number"]
        merged = self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=squash")
        base = self.origin_git("rev-parse", "release/v0.1.0").strip()
        self.assertEqual((merged["merged"], merged["sha"]), (True, base))
        parents = self.origin_git("rev-list", "--parents", "-1", "release/v0.1.0").split()
        self.assertEqual(len(parents), 2)                                   # one parent: the old release head
        self.assertEqual(self.origin_git("log", "-1", "--format=%s", base).strip(), f"docs: add a note (#{number})")
        self.assertIn("* wip", self.origin_git("log", "-1", "--format=%b", base))     # the commit messages
        self.assertEqual(self.origin_git("show", f"{base}:docs-2-note.txt"), "x\n")
        self.assertFalse(self.branch_exists("docs/2-note"))                  # deleted on merge
        pull = self.state().pulls[number]
        self.assertEqual((pull["state"], pull["merged_at"], pull["merge_commit_sha"], pull["head"]["sha"]),
                         ("closed", "2026-01-01T00:00:00Z", base, tip))
        self.assertEqual(self.state().merges, [(number, "release/v0.1.0", "squash")])

    def test_a_merge_commit_joins_the_branches_and_takes_the_title_and_body(self):
        self.cut_release()
        self.push_branch("chore/sync-main-0.1.0", "release/v0.1.0", files={"SYNC.txt": "s\n"})
        before = self.origin_git("rev-parse", "release/v0.1.0").strip()
        tip = self.origin_git("rev-parse", "chore/sync-main-0.1.0").strip()
        number = self.open_pull("chore/sync-main-0.1.0", "release/v0.1.0", "chore: bring main in",
                                "-f", "body=The record.")["number"]
        self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=merge")
        merge = self.origin_git("rev-parse", "release/v0.1.0").strip()
        self.assertEqual(self.origin_git("rev-list", "--parents", "-1", merge).split(), [merge, before, tip])
        self.assertEqual(self.origin_git("log", "-1", "--format=%s", merge).strip(), f"chore: bring main in (#{number})")
        self.assertEqual(self.origin_git("log", "-1", "--format=%b", merge).strip(), "The record.")
        self.assertFalse(self.branch_exists("chore/sync-main-0.1.0"))
        self.assertEqual(self.state().pulls[number]["merge_commit_sha"], merge)

    def test_the_head_branch_stays_where_the_repository_keeps_branches(self):
        self.cut_release()
        self.push_branch("docs/2-note", "release/v0.1.0")
        number = self.open_pull("docs/2-note", "release/v0.1.0", "docs: add a note")["number"]
        settings = json.loads((self.dest / "gh-state.json").read_text())
        settings["repo_settings"]["delete_branch_on_merge"] = False
        (self.dest / "gh-state.json").write_text(json.dumps(settings))
        self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=squash")
        self.assertTrue(self.branch_exists("docs/2-note"))

    def test_a_pull_request_needs_both_branches_in_the_origin_and_a_commit_between_them(self):
        self.cut_release()
        self.git("switch", "-q", "-c", "docs/2-local")                       # never pushed
        for head, base, why in (("docs/2-local", "release/v0.1.0", "the head is not pushed"),
                                ("docs/2-local", "release/v9.9.9", "the base does not exist"),
                                ("release/v0.1.0", "main", "no commits between the branches")):
            with self.subTest(why=why):
                done = self.api("POST", "pulls", "-f", "title=docs: x", "-f", f"head={head}", "-f", f"base={base}",
                                check=False)
                self.assertEqual(done.returncode, 1, done.stdout)
                self.assertIn("422", done.stderr)
        self.assertEqual(self.state().pulls, {})

    def test_the_head_follows_what_is_pushed_to_the_branch(self):
        self.cut_release()
        self.push_branch("docs/2-note", "release/v0.1.0")
        number = self.open_pull("docs/2-note", "release/v0.1.0", "docs: add a note")["number"]
        (self.repo / "more.txt").write_text("m\n"); self.git("add", "more.txt"); self.git("commit", "-q", "-m", "more")
        self.git("push", "-q", "origin", "docs/2-note")
        tip = self.git("rev-parse", "HEAD").strip()
        self.assertEqual(self.api("GET", f"pulls/{number}")["head"]["sha"], tip)
        review = self.api("POST", f"pulls/{number}/reviews", "-f", f"body={MARKER}\nNothing.", "-f", "event=COMMENT")
        self.assertEqual(review["commit_id"], tip)

    def test_a_merge_that_would_conflict_is_refused_and_changes_nothing(self):
        self.cut_release()
        self.push_branch("docs/2-a", "release/v0.1.0", files={"same.txt": "a\n"})
        self.push_branch("docs/3-b", "release/v0.1.0", files={"same.txt": "b\n"})
        first = self.open_pull("docs/2-a", "release/v0.1.0", "docs: a")["number"]
        second = self.open_pull("docs/3-b", "release/v0.1.0", "docs: b")["number"]
        self.api("PUT", f"pulls/{first}/merge", "-f", "merge_method=squash")
        before = self.origin_git("rev-parse", "release/v0.1.0")
        refused = self.api("PUT", f"pulls/{second}/merge", "-f", "merge_method=squash", check=False)
        self.assertEqual(refused.returncode, 1)
        self.assertIn("405", refused.stderr)
        self.assertEqual(self.origin_git("rev-parse", "release/v0.1.0"), before)
        self.assertEqual(self.state().pulls[second]["state"], "open")
        self.assertEqual(self.state().merges, [(first, "release/v0.1.0", "squash")])


class Calls(LegCase):
    """The calls of a leg that the stand-in had to learn."""

    def test_a_pull_request_opens_as_a_draft_and_is_marked_ready(self):
        self.push_branch("docs/2-note")
        number = self.open_pull("docs/2-note", "main", "chore(devops): release v0.1.0", "-F", "draft=true")["number"]
        self.assertTrue(self.state().pulls[number]["draft"])
        self.gh("pr", "ready", str(number))
        self.assertFalse(self.state().pulls[number]["draft"])
        self.push_branch("docs/3-more")
        self.assertFalse(self.open_pull("docs/3-more", "main", "docs: more")["draft"])
        self.push_branch("docs/4-text")                                      # a string is not a boolean
        refused = self.api("POST", "pulls", "-f", "title=docs: text", "-f", "head=docs/4-text", "-f", "base=main",
                           "-f", "draft=true", check=False)
        self.assertEqual(refused.returncode, 1)
        self.assertIn("422", refused.stderr)

    def test_array_fields_set_assignees_labels_and_a_milestone(self):
        self.push_branch("docs/2-note")
        number = self.open_pull("docs/2-note", "main", "docs: add a note")["number"]
        self.api("PATCH", f"issues/{number}", "-f", "assignees[]=octo-maintainer", "-f", "labels[]=area:devops",
                 "-f", "labels[]=bug", "-F", "milestone=1")
        pull = self.state().pulls[number]
        self.assertEqual([a["login"] for a in pull["assignees"]], ["octo-maintainer"])
        self.assertEqual([l["name"] for l in pull["labels"]], ["area:devops", "bug"])
        self.assertEqual(pull["milestone"]["number"], 1)
        issue = self.api("POST", "issues", "-f", "title=A finding", "-f", "assignees[]=octo-maintainer",
                         "-f", "labels[]=area:devops", "-F", "milestone=1")
        self.assertEqual([l["name"] for l in issue["labels"]], ["area:devops"])

    def test_a_comment_goes_on_an_issue_or_a_pull_request_and_is_read_back(self):
        self.push_branch("docs/2-note")
        number = self.open_pull("docs/2-note", "main", "docs: add a note")["number"]
        for target in (1, number):
            posted = self.api("POST", f"issues/{target}/comments", "-f", f"body=Merged #{number}")
            self.assertEqual(posted["body"], f"Merged #{number}")
        self.assertEqual([c["body"] for c in self.api("GET", "issues/1/comments")], [f"Merged #{number}"])
        empty = self.api("POST", "issues/1/comments", check=False)
        self.assertEqual(empty.returncode, 1)
        self.assertIn("422", empty.stderr)
        self.assertIn("404", self.api("POST", "issues/999/comments", "-f", "body=x", check=False).stderr)

    def test_the_owner_merges_the_release_pull_request_with_a_merge_commit_and_the_branch_goes(self):
        self.git("push", "-q", "origin", "main:refs/heads/release/v0.1.0")
        self.push_branch("feat/2-task", "release/v0.1.0")
        task = self.open_pull("feat/2-task", "release/v0.1.0", "feat: task")["number"]
        self.api("PUT", f"pulls/{task}/merge", "-f", "merge_method=squash")
        release = self.open_pull("release/v0.1.0", "main", "chore(devops): release v0.1.0", "-F", "draft=true",
                                 "-f", "body=Closes #1\n\nThe record.")["number"]
        self.api("PUT", f"pulls/{release}/merge", "-f", "merge_method=merge")
        merge = self.origin_git("rev-parse", "main").strip()
        self.assertEqual(self.origin_git("log", "-1", "--format=%s", merge).strip(),
                         f"chore(devops): release v0.1.0 (#{release})")
        self.assertEqual(self.origin_git("log", "-1", "--format=%b", merge).strip(), "Closes #1\n\nThe record.")
        self.assertEqual(len(self.origin_git("rev-list", "--parents", "-1", merge).split()), 3)
        self.assertFalse(self.branch_exists("release/v0.1.0"))


class WholeLeg(LegCase):
    """Every call a leg makes, in order, by hand; the mechanical check then passes."""

    def test_a_leg_walked_through_the_stand_in_passes_scaffold_check(self):
        state = self.state()
        epic = next(n for n, i in state.issues.items() if i["title"] == EPIC_TITLE)
        subs = [state.issues[n] for n in state.sub_issues[epic]]
        labels = [l["name"] for l in state.issues[epic]["labels"] if l["name"] != "epic"]
        milestone = state.issues[epic]["milestone"]["number"]
        self.git("push", "-q", "origin", "main:refs/heads/release/v0.1.0")
        release_pr = None
        for index, sub in enumerate(subs):
            n = sub["number"]
            self.push_branch(f"feat/{n}-task", "release/v0.1.0", files={f"task{n}.txt": "t\n"})
            pull = self.open_pull(f"feat/{n}-task", "release/v0.1.0", f"feat: task {n}", "-f", f"body=Closes #{n}")["number"]
            self.api("PATCH", f"issues/{pull}", "-f", "assignees[]=octo-maintainer", "-F", f"milestone={milestone}",
                     *[x for l in labels for x in ("-f", f"labels[]={l}")])
            self.api("POST", f"pulls/{pull}/reviews", "-f", f"body={MARKER}\nNo findings.", "-f", "event=COMMENT")
            self.api("PUT", f"pulls/{pull}/merge", "-f", "merge_method=squash")
            self.api("PATCH", f"issues/{n}", "-f", "state=closed")
            self.api("POST", f"issues/{n}/comments", "-f", f"body=Merged in #{pull} into release/v0.1.0.")
            if release_pr is None:
                release_pr = self.open_pull("release/v0.1.0", "main", "chore(devops): release v0.1.0",
                                            "-F", "draft=true", "-f", f"body=Closes #{epic}")["number"]
                self.api("PATCH", f"issues/{release_pr}", "-f", "assignees[]=octo-maintainer",
                         "-F", f"milestone={milestone}", *[x for l in labels for x in ("-f", f"labels[]={l}")])
        head = self.origin_git("rev-parse", "release/v0.1.0").strip()
        record = (f"Closes #{epic}\n\nMerge with a merge commit.\n\n## Audit\n\n"
                  "| Round | Commit | Must fix | Should fix | Nice to have | Left out | Clean |\n"
                  "| --- | --- | --- | --- | --- | --- | --- |\n"
                  f"| 1 | {head} | 0 | 0 | 0 | 0 | yes |\n")
        self.api("PATCH", f"pulls/{release_pr}", "-f", f"body={record}")
        self.assertEqual(self.state().pulls[release_pr]["head"]["sha"], head)
        check = subprocess.run([str(CHECK), "leg", "--release", "v0.1.0", "--repo", "octo/demo", "--root",
                                str(self.repo)], env=self.env, capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)    # it wants the pull request a draft
        self.gh("pr", "ready", str(release_pr))
        self.assertFalse(self.state().pulls[release_pr]["draft"])
        self.assertEqual([m for m in self.state().merges if m[1] == "main"], [])
        self.assertEqual(self.state().issues[epic]["state"], "open")         # the owner's merge closes the epic


if __name__ == "__main__":
    unittest.main()
