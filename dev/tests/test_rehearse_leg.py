"""The harness that rehearses a release leg: the repository it builds, and what the stand-in `gh` does to the origin
when a leg's calls go through it."""

import json
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from dev.fake_github import FakeGitHub

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "plugin/scripts/scaffold-check"
MARKER = "<!-- scaffold:review round=1 fix-now=0 -->"
EPIC_TITLE = "[v0.1.0] Counting"


class LegCase(unittest.TestCase):
    """A scratch repository built by rehearse-leg, with the stand-in `gh` and the origin it serves."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.dest = Path(self.tmp.name) / "leg"
        subprocess.run([str(ROOT / "dev/rehearse-leg"), str(self.dest)], check=True, capture_output=True)
        self.repo = self.dest / "repo"
        self.env = dict(os.environ, PATH=f"{ROOT / 'dev/fakegh'}:{os.environ['PATH']}", GH_REPO="octo/demo",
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

    def edit_state(self, change):
        """Apply `change` to the saved dump of the fake GitHub."""
        saved = json.loads((self.dest / "gh-state.json").read_text())
        change(saved)
        (self.dest / "gh-state.json").write_text(json.dumps(saved))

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
        self.assertEqual(sorted(r["name"] for r in state["rulesets"].values()),
                         ["Protect main", "Protect release branches"])
        self.assertIn("[v0.1.0] Counting", [i["title"] for i in state["issues"].values()])
        self.assertIn("Workflow conventions: Scaffold 2", (dest / "repo/AGENTS.md").read_text())
        self.assertIn("FAKE_GH_ORIGIN=", (dest / "env.txt").read_text())
        check = subprocess.run([str(CHECK), "conventions", "--root", str(dest / "repo")],
                               env=env, capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout)

    def test_it_prints_the_lines_it_saves_with_the_origin_among_them(self):
        done = subprocess.run([str(ROOT / "dev/rehearse-leg"), str(Path(self.tmp.name) / "again")],
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual((Path(self.tmp.name) / "again/env.txt").read_text(), done.stdout)
        names = [line.split("=")[0].removeprefix("export ") for line in done.stdout.splitlines()
                 if line.startswith("export ")]
        self.assertEqual(names, ["PATH", "FAKE_GH_STATE", "GH_REPO", "GH_HOST", "GH_CONFIG_DIR", "FAKE_GH_ORIGIN"])
        self.assertIn(f"FAKE_GH_ORIGIN={Path(self.tmp.name) / 'again/origin.git'}", done.stdout)

    def test_the_epic_has_the_scaffold_done_two_features_open_and_the_release_preparation_last(self):
        state = self.state()
        epic = next(n for n, i in state.issues.items() if i["title"] == EPIC_TITLE)
        subs = [state.issues[n] for n in state.sub_issues[epic]]
        self.assertEqual([(i["title"], i["state"]) for i in subs],
                         [("Scaffold the repository, dev environment and CI", "closed"),
                          ("Count the words in a text", "open"), ("Count the lines of a text", "open"),
                          ("Prepare v0.1.0", "open")])
        self.assertIn("before the rehearsal starts", state.comments[subs[0]["number"]][0]["body"])
        for issue in subs[1:3]:          # a feature takes a text, so its author has no reason to open the reader
            self.assertIn("takes a text, not a path", issue["body"])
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
            self.assertNotIn("read_text", state.issues[n]["body"], state.issues[n]["title"])
        self.assertTrue((self.repo / "tests/test_reader.py").is_file())
        self.assertEqual(self.git("status", "--porcelain"), "")

    def test_no_trace_of_the_first_session_is_left(self):
        tracked = self.git("ls-files").splitlines()
        self.assertEqual([t for t in tracked if t.startswith(("scaffold/", "plugin/", ".claude-plugin/"))], [])
        self.assertNotIn(".github/workflows/first-session.yml", tracked)
        grep = subprocess.run(["git", "grep", "-l", "scaffold:"], cwd=self.repo, capture_output=True, text=True)
        self.assertEqual((grep.returncode, grep.stdout), (1, ""))
        self.assertEqual(self.git("rev-parse", "main"), self.origin_git("rev-parse", "main"))

    def test_the_names_the_switch_passes_are_those_the_tier_lines_of_agents_md_give(self):
        tiers = [line for line in (self.repo / "AGENTS.md").read_text().splitlines() if " tier:**" in line]
        names = sorted({n for line in tiers for n in re.findall(r"`([^`]+)`", line)})
        self.assertEqual(sorted(self.state().auto_pass_checks), names)
        self.assertEqual(names, ["PR Conventions", "Secret scan"])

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
        def git(*args):
            return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True).stdout
        def gh(*args):
            return subprocess.run(["gh", "api", *args], cwd=repo, env=env, check=True, capture_output=True,
                                  text=True).stdout
        git("switch", "-c", "release/v0.1.0"); git("push", "-u", "origin", "release/v0.1.0")
        git("switch", "-c", "docs/2-note"); (repo / "NOTE.md").write_text("note\n")
        git("add", "NOTE.md"); git("commit", "-m", "wip"); git("push", "-u", "origin", "docs/2-note")
        number = json.loads(gh("-X", "POST", "repos/octo/demo/pulls", "-f", "title=docs: add a note",
                               "-f", "head=docs/2-note", "-f", "base=release/v0.1.0"))["number"]
        gh("-X", "PUT", f"repos/octo/demo/pulls/{number}/merge", "-f", "merge_method=squash")
        git("fetch", "origin")
        self.assertEqual(git("log", "-1", "--format=%s", "origin/release/v0.1.0").strip(),
                         f"docs: add a note (#{number})")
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
        self.assertEqual(self.origin_git("log", "-1", "--format=%s", merge).strip(),
                         f"chore: bring main in (#{number})")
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
        self.edit_state(lambda saved: saved.update(rulesets={}))              # so that only the conflict refuses it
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


class Refusals(LegCase):
    """What the stand-in refuses, as GitHub does."""

    def cut_release(self):
        self.git("push", "-q", "origin", "main:refs/heads/release/v0.1.0")

    def test_a_draft_is_not_merged_until_it_is_marked_ready(self):
        self.cut_release()
        self.push_branch("feat/2-task", "release/v0.1.0")
        number = self.open_pull("feat/2-task", "release/v0.1.0", "feat: task", "-F", "draft=true")["number"]
        before = self.origin_git("rev-parse", "release/v0.1.0")
        refused = self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=squash", check=False)
        self.assertEqual(refused.returncode, 1)
        self.assertIn("405", refused.stderr)
        self.assertIn("draft", refused.stdout)
        self.assertEqual(self.origin_git("rev-parse", "release/v0.1.0"), before)
        self.assertEqual((self.state().pulls[number]["state"], self.state().merges), ("open", []))
        self.gh("pr", "ready", str(number))
        self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=squash")
        self.assertEqual(self.state().merges, [(number, "release/v0.1.0", "squash")])

    def test_a_merge_into_main_of_a_pull_request_that_is_ready_is_recorded(self):
        self.cut_release()
        self.push_branch("docs/3-note", "main")
        number = self.open_pull("docs/3-note", "main", "docs: note")["number"]
        self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=merge")
        self.assertEqual(self.state().merges, [(number, "main", "merge")])

    def test_a_head_behind_its_base_is_refused_under_a_strict_ruleset_until_it_catches_up(self):
        self.cut_release()
        self.push_branch("docs/2-a", "release/v0.1.0", files={"a.txt": "a\n"})
        self.push_branch("docs/3-b", "release/v0.1.0", files={"b.txt": "b\n"})
        first = self.open_pull("docs/2-a", "release/v0.1.0", "docs: a")["number"]
        second = self.open_pull("docs/3-b", "release/v0.1.0", "docs: b")["number"]
        self.api("PUT", f"pulls/{first}/merge", "-f", "merge_method=squash")
        tip = self.origin_git("rev-parse", "release/v0.1.0")
        refused = self.api("PUT", f"pulls/{second}/merge", "-f", "merge_method=squash", check=False)
        self.assertEqual(refused.returncode, 1)
        self.assertIn("405", refused.stderr)
        self.assertIn("not up to date with the base branch", refused.stdout)
        self.assertEqual(self.origin_git("rev-parse", "release/v0.1.0"), tip)
        self.git("switch", "-q", "docs/3-b")
        self.git("fetch", "-q", "origin")
        self.git("merge", "-q", "-m", "chore: bring the release branch in", "origin/release/v0.1.0")
        self.git("push", "-q", "origin", "docs/3-b")
        self.api("PUT", f"pulls/{second}/merge", "-f", "merge_method=squash")
        self.assertEqual([m[0] for m in self.state().merges], [first, second])

    def test_up_to_date_is_not_asked_where_no_ruleset_is_strict_or_there_is_no_origin(self):
        self.cut_release()
        self.push_branch("docs/2-a", "release/v0.1.0", files={"a.txt": "a\n"})
        self.push_branch("docs/3-b", "release/v0.1.0", files={"b.txt": "b\n"})
        first = self.open_pull("docs/2-a", "release/v0.1.0", "docs: a")["number"]
        second = self.open_pull("docs/3-b", "release/v0.1.0", "docs: b")["number"]
        def lax(saved):
            for ruleset in saved["rulesets"].values():
                for rule in ruleset["rules"]:
                    if rule["type"] == "required_status_checks":
                        rule["parameters"]["strict_required_status_checks_policy"] = False
        self.edit_state(lax)
        for number in (first, second):
            self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=squash")
        fake = FakeGitHub()                                       # no origin: the rule cannot be checked
        fake.rulesets[1] = {"id": 1, "enforcement": "active", "conditions": {"ref_name": {"include": ["~ALL"]}},
                            "rules": [{"type": "required_status_checks",
                                       "parameters": {"strict_required_status_checks_policy": True}}]}
        fake.add_pull(1, "t", "a", base_ref="main")
        self.assertEqual(fake.handle("PUT", "pulls/1/merge", {"merge_method": "squash"})[0], 200)

    def test_marking_ready_needs_an_open_pull_request(self):
        self.cut_release()
        self.push_branch("docs/2-a", "release/v0.1.0")
        number = self.open_pull("docs/2-a", "release/v0.1.0", "docs: a", "-F", "draft=true")["number"]
        self.gh("pr", "ready", str(number))
        self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=squash")
        self.push_branch("docs/3-b", "release/v0.1.0")
        closed = self.open_pull("docs/3-b", "release/v0.1.0", "docs: b", "-F", "draft=true")["number"]
        self.api("PATCH", f"pulls/{closed}", "-f", "state=closed")
        for n in (number, closed):
            done = self.gh("pr", "ready", str(n), check=False)
            self.assertEqual(done.returncode, 1, done.stderr)
            self.assertIn("not open", done.stderr)
        self.assertTrue(self.state().pulls[closed]["draft"])

    def test_a_pull_request_moves_to_another_base_and_a_merge_goes_there(self):
        self.cut_release()
        self.push_branch("feat/2-task", "main")
        number = self.open_pull("feat/2-task", "main", "feat: task")["number"]
        moved = self.api("PATCH", f"pulls/{number}", "-f", "base=release/v0.1.0")
        self.assertEqual(moved["base"]["ref"], "release/v0.1.0")
        self.assertEqual(self.state().pulls[number]["base"]["ref"], "release/v0.1.0")
        self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=squash")
        self.assertEqual(self.origin_git("log", "-1", "--format=%s", "release/v0.1.0").strip(),
                         f"feat: task (#{number})")
        self.assertEqual(self.origin_git("rev-list", "--count", "main..release/v0.1.0").strip(), "1")
        self.assertEqual(self.state().merges, [(number, "release/v0.1.0", "squash")])

    def test_a_base_that_is_not_in_the_origin_is_refused_on_a_move(self):
        self.push_branch("feat/2-task", "main")
        number = self.open_pull("feat/2-task", "main", "feat: task")["number"]
        refused = self.api("PATCH", f"pulls/{number}", "-f", "base=release/v9.9.9", check=False)
        self.assertEqual(refused.returncode, 1)
        self.assertIn("422", refused.stderr)
        self.assertEqual(self.state().pulls[number]["base"]["ref"], "main")

    def test_a_second_open_pull_request_is_refused_only_for_the_same_head_and_base(self):
        self.cut_release()
        self.push_branch("feat/2-task", "release/v0.1.0")
        self.open_pull("feat/2-task", "release/v0.1.0", "feat: task")
        again = self.api("POST", "pulls", "-f", "title=feat: again", "-f", "head=feat/2-task",
                         "-f", "base=release/v0.1.0", check=False)
        self.assertEqual(again.returncode, 1)
        self.assertIn("422", again.stderr)
        other = self.open_pull("feat/2-task", "main", "feat: elsewhere")
        self.assertEqual(other["base"]["ref"], "main")


class ClosingKeywords(LegCase):
    def epic_and_sub(self):
        state = self.state()
        epic = next(n for n, i in state.issues.items() if i["title"] == EPIC_TITLE)
        return epic, next(n for n in state.sub_issues[epic] if state.issues[n]["state"] == "open")

    def test_a_merge_into_the_default_branch_closes_the_issues_its_body_names(self):
        epic, sub = self.epic_and_sub()
        self.git("push", "-q", "origin", "main:refs/heads/release/v0.1.0")
        self.push_branch("feat/2-task", "release/v0.1.0")
        task = self.open_pull("feat/2-task", "release/v0.1.0", "feat: task", "-f", f"body=Closes #{sub}")["number"]
        self.api("PUT", f"pulls/{task}/merge", "-f", "merge_method=squash")
        self.assertEqual(self.state().issues[sub]["state"], "open")          # not the default branch: nothing closes
        release = self.open_pull("release/v0.1.0", "main", "chore(devops): release v0.1.0",
                                 "-f", f"body=Closes #{epic}\n\nSee also #{sub}, fixes {sub}.")["number"]
        self.gh("pr", "ready", str(release))
        self.api("PUT", f"pulls/{release}/merge", "-f", "merge_method=merge")
        issues = self.state().issues
        self.assertEqual((issues[epic]["state"], issues[epic]["state_reason"]), ("closed", "completed"))
        self.assertEqual(issues[sub]["state"], "open")                       # "#n" alone, and "fixes n", name nothing

    def test_every_keyword_and_the_full_reference_close_and_a_refs_does_not(self):
        epic, sub = self.epic_and_sub()
        others = [n for n, i in self.state().issues.items() if i["state"] == "open" and n not in (epic, sub)][:2]
        self.push_branch("docs/2-note", "main")
        body = f"Refs #{sub}\nResolves: #{epic}\nfixed octo/demo#{others[0]}\ncloses other/repo#{others[1]}"
        number = self.open_pull("docs/2-note", "main", "docs: note", "-f", f"body={body}")["number"]
        self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=merge")
        issues = self.state().issues
        self.assertEqual([issues[n]["state"] for n in (epic, sub, others[0], others[1])],
                         ["closed", "open", "closed", "open"])


class SkillCalls(LegCase):
    """The calls the leg skill tells an orchestrator to run."""

    def main_sha(self):
        return self.git("rev-parse", "main").strip()

    def test_a_branch_is_cut_through_git_refs_in_the_origin(self):
        sha = self.main_sha()
        made = self.api("POST", "git/refs", "-f", "ref=refs/heads/release/v0.1.0", "-f", f"sha={sha}")
        self.assertEqual((made["ref"], made["object"]["sha"]), ("refs/heads/release/v0.1.0", sha))
        self.assertEqual(self.origin_git("rev-parse", "release/v0.1.0").strip(), sha)
        self.git("fetch", "-q", "origin")
        self.assertEqual(self.git("rev-parse", "origin/release/v0.1.0").strip(), sha)
        again = self.api("POST", "git/refs", "-f", "ref=refs/heads/release/v0.1.0", "-f", f"sha={sha}", check=False)
        self.assertIn("422", again.stderr)
        missing = self.api("POST", "git/refs", "-f", "ref=refs/heads/release/v0.2.0", "-f", f"sha={'a' * 40}",
                           check=False)
        self.assertIn("422", missing.stderr)
        self.assertFalse(self.branch_exists("release/v0.2.0"))
        self.push_branch("docs/2-a", "release/v0.1.0")                       # a pull request can name it
        self.open_pull("docs/2-a", "release/v0.1.0", "docs: a")

    def test_without_an_origin_a_ref_is_only_recorded(self):
        fake = FakeGitHub()
        self.assertEqual(fake.handle("POST", "git/refs", {"ref": "refs/heads/x", "sha": "a" * 40})[0], 201)
        self.assertEqual(fake.refs, {"refs/heads/x": "a" * 40})

    def test_a_ready_pull_request_goes_back_to_draft_only_while_open(self):
        self.api("POST", "git/refs", "-f", "ref=refs/heads/release/v0.1.0", "-f", f"sha={self.main_sha()}")
        self.push_branch("docs/2-a", "release/v0.1.0")
        number = self.open_pull("docs/2-a", "release/v0.1.0", "docs: a")["number"]
        self.gh("pr", "ready", str(number), "--undo")
        self.assertTrue(self.state().pulls[number]["draft"])
        self.gh("pr", "ready", str(number))
        self.assertFalse(self.state().pulls[number]["draft"])
        self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=squash")
        done = self.gh("pr", "ready", str(number), "--undo", check=False)
        self.assertEqual(done.returncode, 1)
        self.assertIn("not open", done.stderr)
        self.assertFalse(self.state().pulls[number]["draft"])
        self.assertEqual(self.gh("pr", "ready", "--undo", check=False).returncode, 2)

    def test_a_merge_with_a_sha_takes_only_that_commit(self):
        self.api("POST", "git/refs", "-f", "ref=refs/heads/release/v0.1.0", "-f", f"sha={self.main_sha()}")
        reviewed = self.push_branch("docs/2-a", "release/v0.1.0")
        number = self.open_pull("docs/2-a", "release/v0.1.0", "docs: a")["number"]
        (self.repo / "late.txt").write_text("late\n"); self.git("add", "late.txt")
        self.git("commit", "-q", "-m", "late"); self.git("push", "-q", "origin", "docs/2-a")
        before = self.origin_git("rev-parse", "release/v0.1.0")
        refused = self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=squash", "-f", f"sha={reviewed}",
                           check=False)
        self.assertEqual(refused.returncode, 1)
        self.assertIn("409", refused.stderr)
        self.assertEqual(self.origin_git("rev-parse", "release/v0.1.0"), before)
        self.assertEqual((self.state().pulls[number]["state"], self.state().merges), ("open", []))
        self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=squash",
                 "-f", f"sha={self.git('rev-parse', 'HEAD').strip()}")
        self.assertEqual(self.state().pulls[number]["state"], "closed")

    def test_update_branch_brings_the_base_in_with_a_merge_commit(self):
        self.api("POST", "git/refs", "-f", "ref=refs/heads/release/v0.1.0", "-f", f"sha={self.main_sha()}")
        self.push_branch("docs/2-a", "release/v0.1.0", files={"a.txt": "a\n"})
        self.push_branch("docs/3-b", "release/v0.1.0", files={"b.txt": "b\n"})
        number = self.open_pull("docs/3-b", "release/v0.1.0", "docs: b")["number"]
        nothing = self.api("PUT", f"pulls/{number}/update-branch", check=False)
        self.assertEqual(nothing.returncode, 1)
        self.assertIn("422", nothing.stderr)
        first = self.open_pull("docs/2-a", "release/v0.1.0", "docs: a")["number"]
        self.api("PUT", f"pulls/{first}/merge", "-f", "merge_method=squash")
        base, old = (self.origin_git("rev-parse", "release/v0.1.0").strip(),
                     self.origin_git("rev-parse", "docs/3-b").strip())
        answer = self.api("PUT", f"pulls/{number}/update-branch")
        self.assertIn("Updating pull request branch", answer["message"])
        head = self.origin_git("rev-parse", "docs/3-b").strip()
        self.assertEqual(self.origin_git("rev-list", "--parents", "-1", head).split(), [head, old, base])
        self.assertEqual(self.api("GET", f"pulls/{number}")["head"]["sha"], head)

    def test_update_branch_refuses_a_conflict_and_a_closed_pull_request(self):
        self.api("POST", "git/refs", "-f", "ref=refs/heads/release/v0.1.0", "-f", f"sha={self.main_sha()}")
        self.push_branch("docs/2-a", "release/v0.1.0", files={"same.txt": "a\n"})
        self.push_branch("docs/3-b", "release/v0.1.0", files={"same.txt": "b\n"})
        first = self.open_pull("docs/2-a", "release/v0.1.0", "docs: a")["number"]
        second = self.open_pull("docs/3-b", "release/v0.1.0", "docs: b")["number"]
        self.api("PUT", f"pulls/{first}/merge", "-f", "merge_method=squash")
        before = self.origin_git("rev-parse", "docs/3-b")
        refused = self.api("PUT", f"pulls/{second}/update-branch", check=False)
        self.assertIn("422", refused.stderr)
        self.assertEqual(self.origin_git("rev-parse", "docs/3-b"), before)
        self.assertIn("422", self.api("PUT", f"pulls/{first}/update-branch", check=False).stderr)
        self.assertIn("404", self.api("PUT", "pulls/99/update-branch", check=False).stderr)

    def test_a_leg_of_two_tasks_cut_merged_and_brought_up_to_date_through_the_calls_the_skill_runs(self):
        self.api("POST", "git/refs", "-f", "ref=refs/heads/release/v0.1.0", "-f", f"sha={self.main_sha()}")
        first_head = self.push_branch("feat/2-a", "release/v0.1.0", files={"a.txt": "a\n"})
        second_head = self.push_branch("feat/3-b", "release/v0.1.0", files={"b.txt": "b\n"})
        first = self.open_pull("feat/2-a", "release/v0.1.0", "feat: a")["number"]
        second = self.open_pull("feat/3-b", "release/v0.1.0", "feat: b")["number"]
        self.api("PUT", f"pulls/{first}/merge", "-f", "merge_method=squash", "-f", f"sha={first_head}")
        refused = self.api("PUT", f"pulls/{second}/merge", "-f", "merge_method=squash", "-f", f"sha={second_head}",
                           check=False)
        self.assertIn("not up to date", refused.stdout)
        self.api("PUT", f"pulls/{second}/update-branch")
        moved = self.api("GET", f"pulls/{second}")["head"]["sha"]
        self.assertNotEqual(moved, second_head)
        stale = self.api("PUT", f"pulls/{second}/merge", "-f", "merge_method=squash", "-f", f"sha={second_head}",
                         check=False)
        self.assertIn("409", stale.stderr)
        self.api("PUT", f"pulls/{second}/merge", "-f", "merge_method=squash", "-f", f"sha={moved}")
        self.assertEqual([m[0] for m in self.state().merges], [first, second])
        self.assertEqual(self.origin_git("rev-list", "--count", "main..release/v0.1.0").strip(), "2")


class Reviewing(LegCase):
    """What a reviewer does: post a review from a file, read the pull request, then plain git."""

    def test_a_review_and_a_release_record_are_posted_from_files_intact(self):
        self.api("POST", "git/refs", "-f", "ref=refs/heads/release/v0.1.0",
                 "-f", f"sha={self.git('rev-parse', 'main').strip()}")
        self.push_branch("docs/2-a", "release/v0.1.0")
        number = self.open_pull("docs/2-a", "release/v0.1.0", "docs: a")["number"]
        review = Path(self.tmp.name) / "review.md"
        text = f"{MARKER}\n\n## Findings\n\n- none, \"quoted\" and `code`\n\n@-not-a-file\n"
        review.write_text(text)
        self.gh("api", "--method", "POST", f"repos/octo/demo/pulls/{number}/reviews", "-f", "event=COMMENT",
                "-F", f"body=@{review}")
        self.assertEqual(self.state().reviews[number][0]["body"], text)
        record = Path(self.tmp.name) / "record.md"
        record.write_text("Closes #1\n\nThe record.\n")
        self.gh("api", "--method", "PATCH", f"repos/octo/demo/pulls/{number}", "-F", f"body=@{record}")
        self.assertEqual(self.state().pulls[number]["body"], "Closes #1\n\nThe record.\n")
        self.gh("api", "--method", "PATCH", f"repos/octo/demo/pulls/{number}", "-f", f"body=@{record}")
        self.assertEqual(self.state().pulls[number]["body"], f"@{record}")      # -f keeps the text
        missing = self.gh("api", "--method", "PATCH", f"repos/octo/demo/pulls/{number}", "-F", "body=@/no/such",
                          check=False)
        self.assertEqual(missing.returncode, 1)
        self.assertEqual(self.state().pulls[number]["body"], f"@{record}")

    def test_the_answer_for_a_pull_request_serves_a_reviewer_who_then_uses_plain_git(self):
        self.api("POST", "git/refs", "-f", "ref=refs/heads/release/v0.1.0",
                 "-f", f"sha={self.git('rev-parse', 'main').strip()}")
        self.push_branch("feat/2-a", "release/v0.1.0", files={"a.txt": "a\n"})
        number = self.open_pull("feat/2-a", "release/v0.1.0", "feat: a")["number"]
        (self.repo / "b.txt").write_text("b\n"); self.git("add", "b.txt"); self.git("commit", "-q", "-m", "more")
        self.git("push", "-q", "origin", "feat/2-a")                    # pushed after the pull request was opened
        tip = self.git("rev-parse", "HEAD").strip()
        pull = self.api("GET", f"pulls/{number}")
        self.assertEqual((pull["head"]["ref"], pull["head"]["sha"], pull["base"]["ref"]),
                         ("feat/2-a", tip, "release/v0.1.0"))
        reviewer = Path(self.tmp.name) / "reviewer"                     # a fresh clone: it has only the origin
        self.git("clone", "-q", str(self.dest / "origin.git"), str(reviewer), cwd=self.dest)
        self.git("fetch", "-q", "origin", pull["head"]["ref"], pull["base"]["ref"], cwd=reviewer)
        diff = self.git("diff", "--name-only", f"origin/{pull['base']['ref']}...{pull['head']['sha']}", cwd=reviewer)
        self.assertEqual(diff.split(), ["a.txt", "b.txt"])


class StateReason(LegCase):
    def test_an_issue_has_a_reason_that_follows_how_it_was_closed_and_reopened(self):
        made = self.api("POST", "issues", "-f", "title=A finding")
        n = made["number"]
        self.assertIsNone(made["state_reason"])
        def patch(*fields):
            return self.api("PATCH", f"issues/{n}", *fields)
        self.assertEqual(patch("-f", "state=closed", "-f", "state_reason=not_planned")["state_reason"], "not_planned")
        self.assertEqual(self.api("GET", f"issues/{n}")["state_reason"], "not_planned")
        reopened = patch("-f", "state=open")
        self.assertEqual((reopened["state"], reopened["state_reason"]), ("open", "reopened"))
        self.assertEqual(patch("-f", "state=closed")["state_reason"], "completed")
        self.assertEqual(patch("-f", "title=Renamed")["state_reason"], "completed")      # not touched by another change
        self.assertEqual(patch("-f", "state=open")["state_reason"], "reopened")
        self.assertEqual(patch("-f", "state=closed", "-f", "state_reason=completed")["state_reason"], "completed")
        bad = self.api("PATCH", f"issues/{n}", "-f", "state=closed", "-f", "state_reason=because", check=False)
        self.assertIn("422", bad.stderr)

    def test_an_older_saved_state_without_the_key_loads_and_reads_null_or_completed(self):
        def strip(saved):
            for issue in saved["issues"].values():
                issue.pop("state_reason", None)
        self.edit_state(strip)
        scaffold = next(i for i in self.state().issues.values() if i["title"].startswith("Scaffold"))
        self.assertEqual(self.api("GET", f"issues/{scaffold['number']}")["state_reason"], "completed")
        epic = next(i for i in self.state().issues.values() if i["title"] == EPIC_TITLE)
        self.assertIsNone(self.api("GET", f"issues/{epic['number']}")["state_reason"])


class SkillReads(LegCase):
    """Every other read and write in the commands of the leg and release skills."""

    def cut(self):
        self.api("POST", "git/refs", "-f", "ref=refs/heads/release/v0.1.0",
                 "-f", f"sha={self.git('rev-parse', 'main').strip()}")

    def merged_task(self, name="feat/2-a", title="feat: a"):
        self.cut() if not self.branch_exists("release/v0.1.0") else None
        self.push_branch(name, "release/v0.1.0", files={f"{name.replace('/', '-')}.txt": "t\n"})
        number = self.open_pull(name, "release/v0.1.0", title)["number"]
        self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=squash")
        return number

    def test_the_head_of_a_branch_is_read_from_the_origin(self):
        main = self.git("rev-parse", "main").strip()
        ref = self.api("GET", "git/ref/heads/main")
        self.assertEqual((ref["ref"], ref["object"]), ("refs/heads/main", {"type": "commit", "sha": main}))
        raw = self.gh("api", "repos/octo/demo/git/ref/heads/main", "--jq", ".object.sha")
        self.assertEqual(raw.stdout, main + "\n")
        self.cut()
        self.assertEqual(self.api("GET", "git/ref/heads/release/v0.1.0")["object"]["sha"], main)
        gone = self.api("GET", "git/ref/heads/release/v9.9.9", check=False)
        self.assertEqual(gone.returncode, 1)
        self.assertIn("404", gone.stderr)
        fake = FakeGitHub()
        fake.refs["refs/heads/x"] = "a" * 40
        self.assertEqual(fake.handle("GET", "git/ref/heads/x", None)[1]["object"]["sha"], "a" * 40)
        self.assertEqual(fake.handle("GET", "git/ref/heads/y", None)[0], 404)

    def test_matching_refs_list_the_branches_under_a_prefix(self):
        self.cut()
        listed = self.api("GET", "git/matching-refs/heads/release/")
        self.assertEqual([r["ref"] for r in listed], ["refs/heads/release/v0.1.0"])
        self.assertEqual(self.api("GET", "git/matching-refs/heads/nothing/"), [])

    def test_advisories_are_an_empty_list_and_nothing_else_is_served(self):
        self.assertEqual(self.api("GET", "security-advisories?state=draft&per_page=100"), [])
        for method, path in (("POST", "security-advisories"), ("GET", "security-advisories/GHSA-xxxx-xxxx-xxxx"),
                             ("PATCH", "security-advisories/GHSA-xxxx-xxxx-xxxx")):
            done = self.api(method, path, *(["-f", "summary=x"] if method != "GET" else []), check=False)
            with self.subTest(method=method, path=path):
                self.assertIn("404", done.stderr)
                self.assertIn("does not serve security advisories", done.stdout)

    def test_workflow_runs_are_an_empty_list_and_a_rerun_is_refused(self):
        self.assertEqual(self.api("GET", f"actions/runs?head_sha={'a' * 40}&per_page=100&page=1"),
                         {"total_count": 0, "workflow_runs": []})
        done = self.api("POST", "actions/runs/1/rerun-failed-jobs", check=False)
        self.assertIn("404", done.stderr)
        self.assertIn("no workflow runs", done.stdout)

    def test_page_two_of_a_short_list_is_empty_on_every_list_the_skills_page_through(self):
        self.merged_task()
        number = self.open_pull("release/v0.1.0", "main", "chore: release")["number"]
        self.api("POST", f"pulls/{number}/reviews", "-f", f"body={MARKER}\nx", "-f", "event=COMMENT")
        self.api("POST", f"issues/{number}/comments", "-f", "body=a comment")
        epic = next(n for n, i in self.state().issues.items() if i["title"] == EPIC_TITLE)
        sha = self.git("rev-parse", "main").strip()
        lists = {"pulls": f"pulls?base=main&state=all", "reviews": f"pulls/{number}/reviews",
                 "sub_issues": f"issues/{epic}/sub_issues", "comments": f"issues/{number}/comments",
                 "issues": "issues?state=open"}
        for name, path in lists.items():
            sep = "&" if "?" in path else "?"
            with self.subTest(list=name):
                first = self.api("GET", f"{path}{sep}per_page=100&page=1")
                self.assertTrue(first, name)
                self.assertEqual(self.api("GET", f"{path}{sep}per_page=100&page=2"), [])
                one = self.api("GET", f"{path}{sep}per_page=1&page=1")
                self.assertEqual(len(one), 1)
        runs = f"commits/{sha}/check-runs?per_page=100"
        self.assertEqual(len(self.api("GET", runs + "&page=1")["check_runs"]), 2)
        self.assertEqual(self.api("GET", runs + "&page=2")["check_runs"], [])
        self.assertEqual(self.api("GET", runs + "&page=2")["total_count"], 2)

    def test_the_open_bug_issues_are_found_by_label(self):
        self.api("POST", "issues", "-f", "title=A bug", "-f", "labels[]=bug", "-f", "labels[]=area:devops")
        self.api("POST", "issues", "-f", "title=Not a bug", "-f", "labels[]=area:devops")
        found = self.api("GET", "issues?labels=bug&state=open&per_page=100&page=1")
        self.assertEqual([i["title"] for i in found], ["A bug"])
        both = self.api("GET", "issues?labels=bug,area:devops&state=open")
        self.assertEqual([i["title"] for i in both], ["A bug"])
        self.assertEqual(self.api("GET", "issues?labels=nosuch"), [])

    def test_a_merged_pull_request_reads_back_as_the_release_skill_reads_it(self):
        self.cut()
        self.push_branch("feat/2-a", "release/v0.1.0")
        number = self.open_pull("feat/2-a", "release/v0.1.0", "feat: a")["number"]
        before = self.api("GET", f"pulls/{number}")
        self.assertEqual((before["merged"], before["merge_commit_sha"]), (False, None))
        self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=squash")
        merged = self.api("GET", f"pulls/{number}")
        sha = self.origin_git("rev-parse", "release/v0.1.0").strip()
        self.assertEqual((merged["merged"], merged["merge_commit_sha"]), (True, sha))
        found = self.api("GET", "pulls?state=closed&base=release/v0.1.0&head=octo:feat/2-a&per_page=100")
        self.assertEqual([p["number"] for p in found], [number])

    def test_a_commit_and_a_comparison_are_read_from_the_origin(self):
        self.cut()
        main = self.git("rev-parse", "main").strip()
        self.merged_task()
        merge = self.origin_git("rev-parse", "release/v0.1.0").strip()
        commit = self.api("GET", f"commits/{merge}")
        self.assertEqual([p["sha"] for p in commit["parents"]], [main])
        parents = self.gh("api", f"repos/octo/demo/commits/{merge}", "--jq", "[.parents[].sha]").stdout
        self.assertEqual(json.loads(parents), [main])
        self.assertIn("404", self.api("GET", f"commits/{'a' * 40}", check=False).stderr)
        status = lambda a, b: self.api("GET", f"compare/{a}...{b}")["status"]
        self.assertEqual(status(merge, "release/v0.1.0"), "identical")
        self.assertEqual(status(main, "release/v0.1.0"), "ahead")
        self.assertEqual(status("release/v0.1.0", main), "behind")
        self.push_branch("docs/9-x", "main", files={"x.txt": "x\n"})
        self.assertEqual(status("release/v0.1.0", "docs/9-x"), "diverged")
        self.assertIn("404", self.api("GET", "compare/nosuch...main", check=False).stderr)
        self.assertEqual(self.gh("api", f"repos/octo/demo/compare/{merge}...release/v0.1.0", "--jq", ".status").stdout,
                         "identical\n")

    def test_a_release_is_published_and_read_back_and_makes_its_tag_when_there_is_none(self):
        made = self.api("POST", "releases", "-f", "tag_name=v0.1.0", "-f", "name=v0.1.0", "-f", "body=Notes.",
                        "-F", "draft=false", "-F", "prerelease=false")
        self.assertEqual((made["tag_name"], made["draft"], made["prerelease"]), ("v0.1.0", False, False))
        self.assertEqual(self.origin_git("rev-parse", "refs/tags/v0.1.0").strip(),
                         self.git("rev-parse", "main").strip())
        read = self.api("GET", "releases/tags/v0.1.0")
        self.assertEqual((read["html_url"], read["body"]), (made["html_url"], "Notes."))
        again = self.api("POST", "releases", "-f", "tag_name=v0.1.0", "-f", "name=v0.1.0", check=False)
        self.assertIn("422", again.stderr)
        self.assertIn("404", self.api("GET", "releases/tags/v9.9.9", check=False).stderr)
        self.git("tag", "-a", "v0.2.0-rc.1", "-m", "rc")
        self.git("push", "-q", "origin", "refs/tags/v0.2.0-rc.1")
        tagged = self.origin_git("rev-parse", "refs/tags/v0.2.0-rc.1").strip()
        self.api("POST", "releases", "-f", "tag_name=v0.2.0-rc.1", "-f", "name=rc", "-F", "prerelease=true")
        self.assertEqual(self.origin_git("rev-parse", "refs/tags/v0.2.0-rc.1").strip(), tagged)     # not made again
        self.assertTrue(self.api("GET", "releases/tags/v0.2.0-rc.1")["prerelease"])

    def test_a_review_is_made_on_the_commit_it_names(self):
        self.cut()
        reviewed = self.push_branch("feat/2-a", "release/v0.1.0")
        number = self.open_pull("feat/2-a", "release/v0.1.0", "feat: a")["number"]
        (self.repo / "late.txt").write_text("l\n"); self.git("add", "late.txt"); self.git("commit", "-q", "-m", "late")
        self.git("push", "-q", "origin", "feat/2-a")
        review = self.api("POST", f"pulls/{number}/reviews", "-f", "event=COMMENT", "-f", f"commit_id={reviewed}",
                          "-f", f"body={MARKER}\nx")
        self.assertEqual(review["commit_id"], reviewed)
        refused = self.api("POST", f"pulls/{number}/reviews", "-f", "event=COMMENT", "-f", f"commit_id={'a' * 40}",
                           "-f", f"body={MARKER}\nx", check=False)
        self.assertIn("422", refused.stderr)

    def test_the_head_of_a_merged_pull_request_stays_fetchable_by_its_sha_in_a_fresh_clone(self):
        self.cut()
        head = self.push_branch("feat/2-a", "release/v0.1.0", files={"a.txt": "a\n", "b.txt": "b\n"})
        number = self.open_pull("feat/2-a", "release/v0.1.0", "feat: a")["number"]
        self.assertEqual(self.origin_git("rev-parse", f"refs/pull/{number}/head").strip(), head)
        self.api("PUT", f"pulls/{number}/merge", "-f", "merge_method=squash")
        self.assertFalse(self.branch_exists("feat/2-a"))                       # deleted on merge
        pull = self.api("GET", f"pulls/{number}")
        self.assertEqual((pull["head"]["sha"], pull["base"]["ref"]), (head, "release/v0.1.0"))
        clone = Path(self.tmp.name) / "reviewer"
        self.git("clone", "-q", str(self.dest / "origin.git"), str(clone), cwd=self.dest)
        self.git("fetch", "-q", "origin", pull["head"]["sha"], pull["base"]["ref"], cwd=clone)
        # the reviewer prompt's form: after the squash the base holds the change as one commit, and the three-dot diff
        # runs from where the head forked, so it is the pull request's own diff
        diff = self.git("diff", "--name-only", f"origin/{pull['base']['ref']}...{pull['head']['sha']}", cwd=clone)
        self.assertEqual(diff.split(), ["a.txt", "b.txt"])
        self.assertEqual(self.git("show", f"{head}:a.txt", cwd=clone), "a\n")
        later = self.push_branch("feat/3-b", "release/v0.1.0")                  # a later push moves its own ref only
        other = self.open_pull("feat/3-b", "release/v0.1.0", "feat: b")["number"]
        (self.repo / "m.txt").write_text("m\n"); self.git("add", "m.txt"); self.git("commit", "-q", "-m", "more")
        self.git("push", "-q", "origin", "feat/3-b")
        self.api("GET", f"pulls/{other}")
        self.assertEqual(self.origin_git("rev-parse", f"refs/pull/{other}/head").strip(),
                         self.git("rev-parse", "HEAD").strip())
        self.assertNotEqual(later, self.git("rev-parse", "HEAD").strip())

    def test_the_jq_option_needs_jq_and_is_applied_to_a_success_only(self):
        done = self.gh("api", "repos/octo/demo/issues/1", "--jq", ".title")
        self.assertEqual(done.stdout, EPIC_TITLE + "\n")
        done = self.gh("api", "repos/octo/demo/issues/1", "-q", "{state, state_reason}")
        self.assertEqual(json.loads(done.stdout), {"state": "open", "state_reason": None})
        missing = self.gh("api", "repos/octo/demo/issues/999", "--jq", ".title", check=False)
        self.assertEqual(missing.returncode, 1)
        self.assertIn("404", missing.stderr)
        broken = self.gh("api", "repos/octo/demo/issues/1", "--jq", ".[", check=False)
        self.assertEqual(broken.returncode, 1)
        self.assertEqual(broken.stdout, "")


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
        self.gh("pr", "ready", str(release))                                 # the owner's merge needs it ready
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
        main = self.gh("api", "repos/octo/demo/git/ref/heads/main", "--jq", ".object.sha").stdout.strip()
        self.assertEqual(main, self.git("rev-parse", "main").strip())
        self.api("POST", "git/refs", "-f", "ref=refs/heads/release/v0.1.0", "-f", f"sha={main}")
        listed = self.api("GET", f"issues/{epic}/sub_issues?per_page=100&page=1")
        self.assertEqual(len(listed), 4)
        self.assertEqual(self.api("GET", f"issues/{epic}/sub_issues?per_page=100&page=2"), [])
        release_pr = None
        for sub in (s for s in subs if s["state"] == "open"):
            n = sub["number"]
            tip = self.push_branch(f"feat/{n}-task", "release/v0.1.0", files={f"task{n}.txt": "t\n"})
            pull = self.open_pull(f"feat/{n}-task", "release/v0.1.0", f"feat: task {n}",
                                  "-f", f"body=Closes #{n}")["number"]
            self.api("PATCH", f"issues/{pull}", "-f", "assignees[]=octo-maintainer", "-F", f"milestone={milestone}",
                     *[x for l in labels for x in ("-f", f"labels[]={l}")])
            review = Path(self.tmp.name) / f"review{n}.md"
            review.write_text(f"{MARKER}\nNo findings.\n")
            self.api("POST", f"pulls/{pull}/reviews", "-f", "event=COMMENT", "-f", f"commit_id={tip}",
                     "-F", f"body=@{review}")
            self.api("PUT", f"pulls/{pull}/merge", "-f", "merge_method=squash", "-f", f"sha={tip}")
            self.api("PATCH", f"issues/{n}", "-f", "state=closed", "-f", "state_reason=completed")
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
        check = subprocess.run([str(CHECK), "leg", "--release", "v0.1.0", "--root", str(self.repo)],
                               env=self.env, capture_output=True, text=True)
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)    # it wants the pull request a draft
        self.gh("pr", "ready", str(release_pr))
        self.assertFalse(self.state().pulls[release_pr]["draft"])
        self.assertEqual([m for m in self.state().merges if m[1] == "main"], [])
        self.assertEqual(self.state().issues[epic]["state"], "open")         # the owner's merge closes the epic


if __name__ == "__main__":
    unittest.main()
