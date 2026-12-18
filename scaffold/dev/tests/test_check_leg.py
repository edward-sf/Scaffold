import sys
import unittest
from pathlib import Path

from dev.tests.helpers import AppliedInstance

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "plugin/scripts"))
from scaffoldcheck import cli, leg  # noqa: E402
from scaffoldcheck.github import GitHub  # noqa: E402
from scaffoldcheck.report import Status, exit_code  # noqa: E402

HEAD = "c" * 40
RECORD = f"""Closes #1

## Audit

| Round | Commit | Must fix | Should fix | Nice to have | Left out | Clean |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | {"a" * 40} | 2 | 1 | 0 | 0 | no |
| 2 | {HEAD} | 0 | 1 | 2 | 0 | yes |
"""
REVIEWED = "<!-- scaffold:review round=1 fix-now=0 -->\nNothing to fix now."
META = dict(assignees=["octo-maintainer"], labels=["area:devops"], milestone=1)
IDS = ["L-RELEASE-PR", "L-TASK-METADATA", "L-TASK-REVIEWS", "L-ISSUES-CLOSED", "L-ISSUE-METADATA", "L-AUDIT",
       "L-RELEASE-TIER"]


class Leg(AppliedInstance, unittest.TestCase):
    """Epic #1 with sub-issues #2, #3 and #4, all merged into release/v0.1.0 and closed; release pull request #20."""

    def setUp(self):
        super().setUp()
        f = self.fake
        for issue, pull in ((2, 11), (3, 12), (4, 13)):
            f.issues[issue]["state"] = "closed"
            f.add_pull(pull, "feat: x", f"feat/{issue}-x", base_ref="release/v0.1.0", state="closed", merged=True,
                       body=f"Closes #{issue}", **META)
            f.add_review(pull, REVIEWED)
        f.add_pull(20, "chore(devops): release v0.1.0", "release/v0.1.0", body=RECORD, draft=True, sha=HEAD, **META)
        for name in ("PR Conventions", "Secret scan"):
            f.add_check_run(HEAD, name)

    def res(self, runner=None):
        gh = GitHub("octo", "demo", runner or self.fake.runner)
        return {r.id: r for r in leg.check(gh, self.p.root, "v0.1.0")}

    def test_a_finished_leg_passes(self):
        results = self.res()
        self.assertEqual(list(results), IDS)
        self.assertEqual([r for r in results.values() if r.status is not Status.PASS], [])

    def test_an_unreviewed_task_fails_by_number(self):
        del self.fake.reviews[12]
        detail = self.res()["L-TASK-REVIEWS"].detail
        self.assertIn("#12 has no scaffold review", detail)
        self.assertIn("run a review round on its head commit 01234567 now", detail)
        self.assertIn("under the current epic", detail)
        self.fake.add_review(12, "<!-- scaffold:review round=2 fix-now=1 -->")
        detail = self.res()["L-TASK-REVIEWS"].detail
        self.assertIn("#12's last review leaves 1 finding to fix now; run a review round", detail)
        self.assertNotIn("and #12 has merged", detail)
        self.assertIn("run a review round on its head commit 01234567 now", detail)
        self.assertNotIn("fix it and post a new review", detail)
        self.assertEqual(self.res()["L-TASK-REVIEWS"].status, Status.FAIL)

    def test_a_later_clean_review_replaces_an_earlier_one(self):
        self.fake.add_review(12, "<!-- scaffold:review round=2 fix-now=1 -->")
        self.assertEqual(self.res()["L-TASK-REVIEWS"].status, Status.FAIL)
        self.fake.add_review(12, "<!-- scaffold:review round=3 fix-now=0 -->")
        self.assertEqual(self.res()["L-TASK-REVIEWS"].status, Status.PASS)

    def test_a_merge_after_the_clean_round_fails(self):
        self.fake.pulls[20]["head"]["sha"] = "d" * 40
        r = self.res()["L-AUDIT"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("the last clean round ran on cccccccc", r.detail)
        self.fake.pulls[20]["body"] = "Closes #1\n"
        self.assertIn("no audit round is recorded", self.res()["L-AUDIT"].detail)

    def test_the_last_round_must_be_clean_and_the_record_must_parse(self):
        self.fake.pulls[20]["body"] = RECORD + f"| 3 | {HEAD} | 1 | 0 | 0 | 0 | no |\n"
        self.assertIn("round 3 is not clean", self.res()["L-AUDIT"].detail)
        self.fake.pulls[20]["body"] = RECORD + "| 3 | abc | 1 | 0 | 0 | 0 | no |\n"
        r = self.res()["L-AUDIT"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("| 3 | abc |", r.detail)

    def test_the_release_tier_must_have_run_and_finished(self):
        self.fake.check_runs[HEAD] = [c for c in self.fake.check_runs[HEAD] if c["name"] != "Secret scan"]
        self.assertIn("`Secret scan` has not run on", self.res()["L-RELEASE-TIER"].detail)
        self.fake.add_check_run(HEAD, "Secret scan", conclusion=None, status="in_progress")
        self.assertIn("`Secret scan` is still running", self.res()["L-RELEASE-TIER"].detail)
        self.assertEqual(self.res()["L-RELEASE-TIER"].status, Status.FAIL)
        self.fake.add_check_run(HEAD, "Secret scan", conclusion="failure")
        self.assertIn("`Secret scan` finished with `failure`", self.res()["L-RELEASE-TIER"].detail)
        self.fake.add_check_run(HEAD, "Secret scan")
        self.assertEqual(self.res()["L-RELEASE-TIER"].status, Status.PASS)

    def test_pull_requests_that_are_not_ordinary_tasks(self):
        f = self.fake
        f.add_pull(14, "chore: sync", "chore/sync-main-v0.1.0", base_ref="release/v0.1.0", state="closed", merged=True,
                   **META)
        f.add_pull(15, "docs: note", "docs/3-note", base_ref="release/v0.1.0", state="closed", merged=True,
                   body="Refs #3", **META)
        f.add_review(15, REVIEWED)
        self.assertEqual(self.res()["L-TASK-REVIEWS"].status, Status.PASS)       # the sync needs no review
        f.issues[3]["state"] = "open"; f.pulls[12]["body"] = "Refs #3"
        detail = self.res()["L-ISSUES-CLOSED"].detail
        self.assertIn("epic #1 has an open sub-issue: #3; do it as a task in this leg and close it; only the owner "
                      "moves an issue out of the epic", detail)
        self.assertNotIn("take it out of the epic", detail)
        f.issues[3]["state"] = "closed"; f.pulls[12]["body"] = "Closes #3 and closes #2"; f.issues[2]["state"] = "open"
        self.assertIn("#2 is open, and #12 closes it", self.res()["L-ISSUES-CLOSED"].detail)

    def test_a_closed_pull_request_that_did_not_merge_is_not_a_task(self):
        self.fake.add_pull(16, "feat: dropped", "feat/9-x", base_ref="release/v0.1.0", state="closed", **META)
        self.assertEqual(self.res()["L-TASK-REVIEWS"].status, Status.PASS)

    def test_metadata_and_the_release_pull_request(self):
        self.fake.pulls[11]["milestone"] = None; self.fake.issues[4]["assignees"] = []
        self.assertIn("#11 has no milestone", self.res()["L-TASK-METADATA"].detail)
        self.assertIn("#4 has no assignee", self.res()["L-ISSUE-METADATA"].detail)
        self.fake.pulls[20]["draft"] = False
        self.assertIn("is not a draft", self.res()["L-RELEASE-PR"].detail)
        del self.fake.pulls[20]
        self.assertIn("no open pull request from release/v0.1.0", self.res()["L-RELEASE-PR"].detail)

    def test_without_a_release_pull_request_the_items_that_need_it_fail(self):
        del self.fake.pulls[20]
        results = self.res()
        for id in ("L-RELEASE-PR", "L-ISSUES-CLOSED", "L-ISSUE-METADATA", "L-AUDIT", "L-RELEASE-TIER"):
            self.assertEqual(results[id].status, Status.FAIL, id)
            self.assertIn("no open pull request from release/v0.1.0", results[id].detail)
        self.assertEqual(results["L-TASK-METADATA"].status, Status.PASS)

    def test_a_release_pull_request_without_its_epic_or_labels_fails(self):
        self.fake.pulls[20].update(body="Intro\n" + RECORD, labels=[], assignees=[])
        r = self.res()
        self.assertIn("does not begin with `Closes #", r["L-RELEASE-PR"].detail)
        self.assertIn("#20 has no assignee", r["L-RELEASE-PR"].detail)
        self.assertIn("#20 has no label", r["L-RELEASE-PR"].detail)
        self.assertEqual(r["L-ISSUES-CLOSED"].status, Status.FAIL)
        self.assertIn("#20", r["L-ISSUES-CLOSED"].detail)

    def test_a_sub_issue_needs_an_area_label(self):
        self.fake.issues[3]["labels"] = [{"name": "bug"}]
        self.assertIn("#3 has no `area:` label", self.res()["L-ISSUE-METADATA"].detail)

    def test_a_leg_with_no_merged_task_fails(self):
        for n in (11, 12, 13):
            del self.fake.pulls[n]
        self.assertIn("no pull request has merged into release/v0.1.0", self.res()["L-TASK-METADATA"].detail)

    def test_nothing_passes_when_github_cannot_be_read(self):
        def no_gh(argv, stdin):
            raise FileNotFoundError("gh")
        results = self.res(no_gh)
        self.assertEqual({r.status for r in results.values()}, {Status.UNVERIFIED})
        self.assertEqual(exit_code(list(results.values())), 1)

    def test_an_answer_that_cannot_be_read_is_unverified_not_a_traceback(self):
        real = self.fake.runner

        def runner(argv, stdin):
            if argv[-1].endswith("/pulls/12/reviews") or "/pulls/12/reviews?" in argv[-1]:
                return 0, "HTTP/2.0 200 OK\r\n\r\n{}", ""            # an object where a list is expected
            if "/commits/" in argv[-1]:
                return 0, "HTTP/2.0 200 OK\r\n\r\n", ""              # a 2xx with an empty body
            return real(argv, stdin)
        results = self.res(runner)
        self.assertEqual(results["L-TASK-REVIEWS"].status, Status.UNVERIFIED)
        self.assertIn("#12", results["L-TASK-REVIEWS"].detail)
        self.assertEqual(results["L-RELEASE-TIER"].status, Status.UNVERIFIED)
        self.assertEqual(results["L-AUDIT"].status, Status.PASS)

    def test_an_item_missing_its_field_is_unverified(self):
        del self.fake.pulls[11]["assignees"]
        r = self.res()["L-TASK-METADATA"]
        self.assertEqual(r.status, Status.UNVERIFIED)
        self.assertIn("#11", r.detail)

    def test_a_failure_is_not_hidden_by_something_unread(self):
        del self.fake.pulls[11]["assignees"]; self.fake.pulls[12]["milestone"] = None
        r = self.res()["L-TASK-METADATA"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("#12 has no milestone", r.detail)
        self.assertIn("#11", r.detail)

    def test_a_missing_agents_file_fails_and_one_that_cannot_be_read_is_unverified(self):
        agents = self.p.root / "AGENTS.md"; agents.unlink()
        r = self.res()["L-RELEASE-TIER"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("no AGENTS.md", r.detail)
        agents.write_bytes(b"\xff\xfe\x00bad")
        r = self.res()["L-RELEASE-TIER"]
        self.assertEqual(r.status, Status.UNVERIFIED)
        self.assertIn("AGENTS.md is not UTF-8 text", r.detail)
        agents.unlink(); agents.mkdir()
        r = self.res()["L-RELEASE-TIER"]
        self.assertEqual(r.status, Status.UNVERIFIED)
        self.assertIn("AGENTS.md cannot be read", r.detail)
        self.assertNotIn("UTF-8", r.detail)

    def test_a_malformed_tier_line_fails_the_release_tier(self):
        agents = self.p.root / "AGENTS.md"
        agents.write_text(agents.read_text().replace("- **Release tier:** `PR Conventions`, `Secret scan`",
                                                     "- **Release tier:** PR Conventions"))
        r = self.res()["L-RELEASE-TIER"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("release tier line is malformed", r.detail)

    def test_only_get_requests_are_made(self):
        self.fake.calls.clear()
        self.res()
        self.assertTrue(self.fake.calls)
        self.assertEqual({m for m, _, _ in self.fake.calls}, {"GET"})


    def test_a_round_after_a_blank_line_fails_the_audit_with_the_parsers_message(self):
        self.fake.pulls[20]["body"] = RECORD + f"\n| 3 | {HEAD} | 0 | 0 | 0 | 0 | yes |\n"
        r = self.res()["L-AUDIT"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("one table", r.detail)

    def test_a_merged_pull_request_without_merged_at_is_unreadable(self):
        del self.fake.pulls[12]["merged_at"]
        results = self.res()
        for id in ("L-TASK-METADATA", "L-TASK-REVIEWS", "L-ISSUES-CLOSED"):
            self.assertEqual(results[id].status, Status.UNVERIFIED, id)
            self.assertIn("#12", results[id].detail)
        self.fake.pulls[12]["merged_at"] = 5
        self.assertEqual(self.res()["L-TASK-REVIEWS"].status, Status.UNVERIFIED)

    def test_an_epic_without_sub_issues_fails(self):
        self.fake.sub_issues[1] = []
        results = self.res()
        for id in ("L-ISSUES-CLOSED", "L-ISSUE-METADATA"):
            self.assertEqual(results[id].status, Status.FAIL, id)
            self.assertIn("epic #1 has no sub-issue", results[id].detail)
            self.assertIn("first line", results[id].detail)

    def test_the_epic_has_its_metadata_checked_too(self):
        self.fake.issues[1]["milestone"] = None
        r = self.res()["L-ISSUE-METADATA"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("#1 has no milestone", r.detail)

    def test_only_a_standing_review_counts_and_the_last_by_id_wins(self):
        base = dict(self.fake.reviews[12][0])
        self.fake.add_review(12, "<!-- scaffold:review round=2 fix-now=1 -->")
        dismissed = dict(base, id=900, state="DISMISSED", body="<!-- scaffold:review round=3 fix-now=0 -->")
        self.fake.reviews[12].append(dismissed)
        self.assertIn("#12's last review leaves 1 finding", self.res()["L-TASK-REVIEWS"].detail)
        self.fake.reviews[12][-1] = dict(dismissed, state="PENDING")
        self.assertEqual(self.res()["L-TASK-REVIEWS"].status, Status.FAIL)
        self.fake.reviews[12] = [dict(base, id=7, body="<!-- scaffold:review round=2 fix-now=1 -->"),
                                 dict(base, id=3, body="<!-- scaffold:review round=1 fix-now=0 -->")]
        self.assertIn("leaves 1 finding", self.res()["L-TASK-REVIEWS"].detail)
        del self.fake.reviews[12][0]["state"]
        self.assertEqual(self.res()["L-TASK-REVIEWS"].status, Status.UNVERIFIED)

    def test_a_review_not_made_on_the_head_commit_fails_by_number_and_commits(self):
        self.fake.reviews[12] = []
        self.fake.add_review(12, REVIEWED, commit_id="a" * 40)
        r = self.res()["L-TASK-REVIEWS"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("#12", r.detail)
        self.assertIn("aaaaaaaa", r.detail)
        self.assertIn("01234567", r.detail)                                   # the pull request's head commit
        self.assertIn("run a review round on its head commit 01234567 now", r.detail)
        self.assertIn("under the current epic", r.detail)
        self.assertNotIn("tell the owner", r.detail)
        self.assertNotIn("Could not check", r.detail)
        self.fake.add_review(12, "<!-- scaffold:review round=2 fix-now=0 -->")   # a new round, on the head
        self.assertEqual(self.res()["L-TASK-REVIEWS"].status, Status.PASS)

    def test_only_the_latest_marked_review_needs_the_head_commit(self):
        self.fake.add_review(12, "A comment with no marker.", commit_id="b" * 40)
        self.assertEqual(self.res()["L-TASK-REVIEWS"].status, Status.PASS)
        self.fake.reviews[12].insert(0, dict(self.fake.reviews[12][0], id=0, commit_id="a" * 40))
        self.assertEqual(self.res()["L-TASK-REVIEWS"].status, Status.PASS)

    def test_a_review_whose_commit_cannot_be_read_is_unverified(self):
        for value in (None, 7):
            with self.subTest(commit_id=value):
                self.fake.reviews[12][-1]["commit_id"] = value
                r = self.res()["L-TASK-REVIEWS"]
                self.assertEqual(r.status, Status.UNVERIFIED)
                self.assertIn("#12", r.detail)
        del self.fake.reviews[12][-1]["commit_id"]
        self.assertEqual(self.res()["L-TASK-REVIEWS"].status, Status.UNVERIFIED)

    def test_findings_left_to_fix_now_fail_whatever_the_reviews_commit(self):
        self.fake.add_review(12, "<!-- scaffold:review round=2 fix-now=2 -->")
        for value in (None, "", "a" * 40):
            with self.subTest(commit_id=value):
                self.fake.reviews[12][-1]["commit_id"] = value
                r = self.res()["L-TASK-REVIEWS"]
                self.assertEqual(r.status, Status.FAIL)
                self.assertIn("#12's last review leaves 2 findings to fix now", r.detail)
                self.assertNotIn("made on", r.detail)

    def test_a_commit_that_is_not_a_full_sha_is_unread(self):
        for value in ("", "abc", "A" * 40, "g" * 40, "a" * 41):
            with self.subTest(commit_id=value):
                self.fake.reviews[12][-1]["commit_id"] = value
                r = self.res()["L-TASK-REVIEWS"]
                self.assertEqual(r.status, Status.UNVERIFIED)
                self.assertIn("#12", r.detail)

    def test_a_task_whose_head_commit_cannot_be_read_is_unverified(self):
        del self.fake.pulls[12]["head"]["sha"]
        r = self.res()["L-TASK-REVIEWS"]
        self.assertEqual(r.status, Status.UNVERIFIED)
        self.assertIn("#12", r.detail)

    def test_a_pull_request_that_brings_main_in_needs_no_review_on_any_commit(self):
        self.fake.add_pull(14, "chore(devops): bring main into release/v0.1.0", "chore/sync-main-v0.1.0",
                           base_ref="release/v0.1.0", state="closed", merged=True, **META)
        self.fake.add_review(14, REVIEWED, commit_id="a" * 40)
        self.assertEqual(self.res()["L-TASK-REVIEWS"].status, Status.PASS)

    def test_closing_keywords_naming_other_forms_and_repositories(self):
        self.fake.pulls[12]["body"] = "Closes octo/demo#3 and fixes https://github.com/octo/demo/issues/2"
        self.fake.issues[2]["state"] = "open"
        self.assertIn("#2 is open, and #12 closes it", self.res()["L-ISSUES-CLOSED"].detail)
        self.fake.issues[2]["state"] = "closed"
        self.assertEqual(self.res()["L-ISSUES-CLOSED"].status, Status.PASS)
        self.fake.pulls[12]["body"] = "Closes other/repo#9"
        r = self.res()["L-ISSUES-CLOSED"]
        self.assertEqual(r.status, Status.UNVERIFIED)
        self.assertIn("#12 closes other/repo#9", r.detail)
        self.assertIn("by hand", r.detail)

    def test_an_assignee_that_is_not_an_object_is_unreadable(self):
        self.fake.pulls[11]["assignees"] = ["octo-maintainer"]
        r = self.res()["L-TASK-METADATA"]
        self.assertEqual(r.status, Status.UNVERIFIED)
        self.assertIn("#11", r.detail)

    def test_a_later_page_that_fails_leaves_the_items_unverified(self):
        from unittest import mock
        from scaffoldcheck import github
        real = self.fake.runner

        def failing(part):
            def runner(argv, stdin):
                return (1, "", "connection reset") if "page=2" in argv[-1] and part in argv[-1] else real(argv, stdin)
            return runner
        self.fake.add_review(12, REVIEWED); self.fake.add_review(12, REVIEWED)       # three reviews: two pages
        with mock.patch.object(github, "PER_PAGE", 2):
            tasks = self.res(failing("pulls?state=closed"))                           # three merged pulls: two pages
            reviews = self.res(failing("/pulls/12/reviews"))
        for id in ("L-TASK-METADATA", "L-TASK-REVIEWS", "L-ISSUES-CLOSED"):
            self.assertEqual(tasks[id].status, Status.UNVERIFIED, id)
            self.assertIn("connection reset", tasks[id].detail)
        self.assertEqual(tasks["L-AUDIT"].status, Status.PASS)
        self.assertEqual(reviews["L-TASK-REVIEWS"].status, Status.UNVERIFIED)
        self.assertIn("#12", reviews["L-TASK-REVIEWS"].detail)
        self.assertEqual(reviews["L-TASK-METADATA"].status, Status.PASS)

    def test_what_could_not_be_read_says_what_to_do(self):
        def no_net(argv, stdin):
            return 1, "", "no route"
        for r in self.res(no_net).values():
            self.assertIn("gh auth status", r.detail, r.id)
            self.assertIn("run the check again", r.detail, r.id)

    def test_each_kind_of_unread_thing_gets_the_one_remedy_that_fits(self):
        missing, network, shape = ("gh auth login", "gh auth status", "expected form")

        def only(detail, wanted):
            for phrase in (missing, network, shape, "confirm by hand"):
                (self.assertIn if phrase == wanted else self.assertNotIn)(phrase, detail, detail)

        def no_gh(argv, stdin):
            raise FileNotFoundError("gh")
        for r in self.res(no_gh).values():
            only(r.detail, missing)
        def no_net(argv, stdin):
            return 1, "", "no route"
        for r in self.res(no_net).values():
            only(r.detail, network)
        def http_error(argv, stdin):
            return 0, "HTTP/2.0 500 Server Error\r\n\r\n{}", ""
        only(self.res(http_error)["L-TASK-METADATA"].detail, network)
        self.fake.pulls[11]["assignees"] = ["octo-maintainer"]
        only(self.res()["L-TASK-METADATA"].detail, shape)
        self.fake.pulls[12]["body"] = "Closes other/repo#9"
        only(self.res()["L-ISSUES-CLOSED"].detail, "confirm by hand")

    def test_the_label_remedy_covers_a_pull_request_with_no_issue(self):
        self.fake.pulls[11]["labels"] = []
        self.assertIn("title's scope names", self.res()["L-TASK-METADATA"].detail)


class LegCommand(AppliedInstance, unittest.TestCase):
    def run_cli(self, *argv):
        import contextlib, io
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main(list(argv), self.fake.runner, {})
        return code, out.getvalue(), err.getvalue()

    def test_the_command_reports_every_item_and_exits_1_when_one_fails(self):
        code, out, _ = self.run_cli("leg", "--release", "v0.1.0", "--repo", "octo/demo", "--root", str(self.p.root))
        self.assertEqual(code, 1)
        for id in IDS:
            self.assertIn(id, out)
        self.assertIn("FAIL", out)

    def test_the_version_is_required_and_must_look_like_one(self):
        self.assertEqual(self.run_cli("leg", "--repo", "octo/demo", "--root", str(self.p.root))[0], 2)
        code, _, err = self.run_cli("leg", "--release", "0.1", "--repo", "octo/demo", "--root", str(self.p.root))
        self.assertEqual(code, 2)
        self.assertIn("vX.Y.Z", err)

    def test_it_takes_the_options_of_conventions(self):
        code, out, _ = self.run_cli("leg", "--release", "v0.1.0", "--repo", "octo/demo", "--root", str(self.p.root),
                                    "--format", "markdown")
        self.assertIn("| Result | ID | Detail |", out)


if __name__ == "__main__":
    unittest.main()
