import copy
import dataclasses
import unittest

from dev.fake_github import NOT_FOUND
from dev.tests.helpers import AppliedInstance, client
from firstsession.check import run
from firstsession.check_files import Status
from firstsession.check_github import check_github
from firstsession.state import RepoIdentity


class CheckGitHub(AppliedInstance, unittest.TestCase):
    def res(self, **kw):
        return {r.id: r for r in check_github(kw.get("gh", client(self.fake)), kw.get("m", self.m), self.repo,
                                               kw.get("lock", self.lock), kw.get("unavailable", {}), kw.get("pr", 7),
                                               adr_path=kw.get("adr_path", "docs/adr/0001-stack.md"))}

    def answer(self, path_prefix, status, data):
        """Make the fake answer GETs whose path starts with `path_prefix` with (status, data)."""
        handle = self.fake.handle
        self.fake.handle = lambda m, p, b: ((status, data) if m == "GET" and p.startswith(path_prefix)
                                            else handle(m, p, b))

    def test_fully_applied_repo_passes(self):
        self.assertEqual([r for r in self.res().values() if r.status is not Status.PASS], [])

    def test_no_github(self):
        self.assertEqual({r.status for r in self.res(gh=None).values()}, {Status.UNVERIFIED})

    def test_drift_is_a_failure(self):
        self.fake.issues[3]["body"] = "edited"; self.assertEqual(self.res()["G-SUB-ISSUES"].status, Status.FAIL)
        self.fake.labels["area:booking"]["description"] = "x"
        self.assertEqual(self.res()["G-LABELS"].status, Status.FAIL)

    def test_milestone_drift(self):
        self.fake.milestones[1]["description"] = "edited"
        r = self.res()["G-MILESTONE"]; self.assertEqual(r.status, Status.FAIL); self.assertIn("description", r.detail)

    def test_epic_naming_another_adr_fails(self):
        adr = self.p.root / "docs/adr/0001-stack.md"; adr.rename(adr.with_name("0001-other.md"))
        r = {x.id: x for x in run(self.p, client(self.fake))}["G-EPICS"]
        self.assertEqual(r.status, Status.FAIL); self.assertIn("#1 has a different body", r.detail)
        self.assertEqual(self.res(adr_path=None)["G-EPICS"].detail,
                         "no docs/adr/0001-*.md to compare epic bodies against")

    def test_a_failed_read_keeps_the_failures_found(self):
        self.fake.issues[3]["body"] = "edited"; self.fake.refuse.add(("GET", "issues/6"))
        r = self.res()["G-SUB-ISSUES"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("#3 has a different body", r.detail)
        self.assertIn("#6", r.detail)
        self.fake.refuse.add(("GET", "issues/"))
        lock = dataclasses.replace(self.lock, issues={k: v for k, v in self.lock.issues.items() if k != "v1.0.0"})
        r = self.res(lock=lock)["G-EPICS"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("not created yet: v1.0.0", r.detail)
        self.assertIn("HTTP 403", r.detail)

    def test_a_later_gh_error_affects_only_its_item(self):
        self.fake.fail_after[("GET", "issues/")] = 0
        r = {id: x for id, x in self.res().items() if x.status is not Status.PASS}
        self.assertEqual(sorted(r), ["G-EPICS", "G-SCAFFOLD-ISSUE", "G-SUB-ISSUES"])
        for x in r.values():
            self.assertEqual(x.status, Status.UNVERIFIED); self.assertIn("GitHub could not be reached", x.detail)

    def test_local_verdicts_need_no_github(self):
        self.repo = RepoIdentity("octo", "demo", True, "main")
        lock = dataclasses.replace(self.lock, issues={k: v for k, v in self.lock.issues.items() if k != "v1.0.0"})
        r = self.res(gh=None, pr=None, lock=lock)
        self.assertEqual({id: x.status for id, x in r.items() if x.status is not Status.UNVERIFIED},
                         {"G-EPICS": Status.FAIL, "G-SUB-ISSUES": Status.FAIL,
                          "G-VULN-REPORTING": Status.NOT_AVAILABLE, "G-PR": Status.FAIL})
        self.assertIn("GitHub could not be reached", r["G-LABELS"].detail)
        r = self.res(gh=None, m=None)
        self.assertEqual({id for id, x in r.items() if x.detail == "the roadmap manifest is missing or invalid; "
                                                                   "run scaffold-first-session plan to see why"},
                         {"G-LABELS", "G-MILESTONE", "G-EPICS", "G-SUB-ISSUES", "G-RULESET", "G-RULESET-RELEASE"})

    def test_unreadable_repository(self):
        self.fake.refuse.add(("GET", ""))
        r = self.res()
        self.assertEqual({x.status for x in r.values()}, {Status.UNVERIFIED})
        self.assertIn("HTTP 403", r["G-LABELS"].detail)

    def test_unlinked_sub_issue(self):
        self.fake.sub_issues[1].remove(2)
        self.assertEqual((self.res()["G-SUB-ISSUES"].status, self.res()["G-SCAFFOLD-ISSUE"].status),
                         (Status.FAIL, Status.FAIL))

    def test_ruleset_detail_names_what_is_missing(self):
        self.fake.rulesets[1]["rules"] = [r for r in self.fake.rulesets[1]["rules"] if r["type"] != "non_fast_forward"]
        r = self.res()["G-RULESET"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("non_fast_forward", r.detail)

    def release(self): return next(r for r in self.fake.rulesets.values() if r["name"] == "Protect release branches")

    def main_rs(self): return next(r for r in self.fake.rulesets.values() if r["name"] == "Protect main")

    def test_the_release_ruleset_is_checked(self):
        self.assertEqual(self.res()["G-RULESET-RELEASE"].status, Status.PASS)
        cases = {
            "no non_fast_forward rule": lambda r: r["rules"].pop(0),
            "has a deletion rule": lambda r: r["rules"].append({"type": "deletion"}),
            "does not include refs/heads/release/*":
                lambda r: r["conditions"]["ref_name"].update(include=["~DEFAULT_BRANCH"]),
            "allows the merge methods": lambda r: r["rules"][1]["parameters"].update(allowed_merge_methods=["rebase"]),
            "requires conversation resolution":
                lambda r: r["rules"][1]["parameters"].update(required_review_thread_resolution=True),
            "enforced when the branch is created":
                lambda r: r["rules"][2]["parameters"].update(do_not_enforce_on_create=False),
            "excludes refs/heads/release/*":
                lambda r: r["conditions"]["ref_name"].update(exclude=["refs/heads/release/*"]),
        }
        for expected, edit in cases.items():
            with self.subTest(expected):
                saved = copy.deepcopy(self.release()); edit(self.release())
                r = self.res()["G-RULESET-RELEASE"]
                self.assertEqual(r.status, Status.FAIL); self.assertIn(expected, r.detail)
                self.fake.rulesets[saved["id"]] = saved

    def test_main_takes_merge_commits_only_and_no_linear_history(self):
        self.assertEqual(self.res()["G-RULESET"].status, Status.PASS)
        pull = next(r for r in self.main_rs()["rules"] if r["type"] == "pull_request")
        pull["parameters"]["allowed_merge_methods"] = ["squash", "merge"]
        self.assertIn("allows the merge methods", self.res()["G-RULESET"].detail)

    def test_a_release_ruleset_not_available_does_not_fail(self):
        del self.fake.rulesets[self.release()["id"]]; del self.fake.rulesets[self.main_rs()["id"]]
        r = self.res(unavailable={"G-RULESET-RELEASE": "Upgrade to GitHub Pro"})["G-RULESET-RELEASE"]
        self.assertEqual((r.status, r.detail), (Status.NOT_AVAILABLE, "Upgrade to GitHub Pro"))

    def test_one_ruleset_found_means_the_other_is_offered(self):
        self.repo = RepoIdentity("octo", "demo", True, "main"); self.fake.private = True
        declined = {i: "Upgrade to GitHub Pro or make this repository public to enable this feature."
                    for i in ("G-RULESET", "G-RULESET-RELEASE")}
        release = self.fake.rulesets.pop(self.release()["id"])
        r = self.res(unavailable=declined)
        self.assertEqual((r["G-RULESET"].status, r["G-RULESET-RELEASE"].status), (Status.PASS, Status.FAIL))
        self.assertIn('no ruleset named "Protect release branches"', r["G-RULESET-RELEASE"].detail)
        self.fake.rulesets[release["id"]] = release; self.fake.rulesets.pop(self.main_rs()["id"])
        r = self.res(unavailable=declined)
        self.assertEqual((r["G-RULESET"].status, r["G-RULESET-RELEASE"].status), (Status.FAIL, Status.PASS))
        self.assertIn('no ruleset named "Protect main"', r["G-RULESET"].detail)

    def test_an_assignee_differing_only_in_letter_case_passes(self):
        for issue in self.fake.issues.values():
            issue["assignees"] = [{"login": "Octo-Maintainer"}]
        self.assertEqual(self.res()["G-SUB-ISSUES"].status, Status.PASS)

    def test_an_unassigned_issue_fails(self):
        self.fake.issues[3]["assignees"] = []
        r = self.res()["G-SUB-ISSUES"]
        self.assertEqual(r.status, Status.FAIL); self.assertIn("#3 is not assigned to octo-maintainer", r.detail)

    def test_the_docs_branch_is_exactly_docs_first_session(self):
        self.fake.pulls[7]["head"]["ref"] = "docs/roadmap"
        self.assertEqual(self.res(pr=7)["G-PR"].status, Status.FAIL)

    def test_ruleset_excluding_the_default_branch_fails(self):
        self.fake.rulesets[1]["conditions"]["ref_name"]["exclude"] = ["refs/heads/main"]
        r = self.res()["G-RULESET"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("excludes the default branch", r.detail)

    def test_refused_read_is_unverified(self):
        self.fake.refuse.add(("GET", "vulnerability-alerts"))
        self.assertEqual(self.res()["G-DEPENDABOT-ALERTS"].status, Status.UNVERIFIED)

    def test_404_depends_on_admin_read(self):
        self.fake.vulnerability_alerts = False
        self.assertEqual(self.res()["G-DEPENDABOT-ALERTS"].status, Status.FAIL)
        self.fake.admin = False
        r = self.res()
        self.assertEqual(r["G-DEPENDABOT-ALERTS"].status, Status.UNVERIFIED)
        self.assertEqual(r["G-MERGE-SETTINGS"].status, Status.UNVERIFIED)
        self.assertEqual(r["G-SECRET-SCANNING"].status, Status.UNVERIFIED)
        self.assertEqual(r["G-RULESET"].status, Status.PASS)

    def test_admin_read_needs_the_admin_permission(self):
        self.fake.vulnerability_alerts = False
        handle = self.fake.handle
        def no_admin(method, path, body):
            status, data = handle(method, path, body)
            if (method, path) == ("GET", ""): data["permissions"]["admin"] = False
            return status, data
        self.fake.handle = no_admin
        self.assertEqual(self.res()["G-DEPENDABOT-ALERTS"].status, Status.UNVERIFIED)

    def test_404_is_off_only_for_dependabot_alerts(self):
        self.answer("rulesets", *NOT_FOUND); self.answer("private-vulnerability-reporting", *NOT_FOUND)
        r = self.res()
        self.assertEqual((r["G-RULESET"].status, r["G-VULN-REPORTING"].status), (Status.UNVERIFIED, Status.UNVERIFIED))
        self.answer("rulesets", 200, []); self.answer("private-vulnerability-reporting", 200, {"enabled": False})
        r = self.res()
        self.assertEqual((r["G-RULESET"].status, r["G-VULN-REPORTING"].status), (Status.FAIL, Status.FAIL))

    def test_security_feature_not_returned_is_unverified(self):
        self.fake.repo_settings["security_and_analysis"].pop("secret_scanning_push_protection")
        self.assertEqual(self.res()["G-PUSH-PROTECTION"].status, Status.UNVERIFIED)

    def test_unavailable_features(self):
        self.repo = RepoIdentity("octo", "demo", True, "main"); self.fake.private = True
        self.fake.repo_settings["security_and_analysis"]["secret_scanning"]["status"] = "disabled"
        r = self.res(unavailable={"G-SECRET-SCANNING": "Secret scanning is not available for this repository."})
        self.assertEqual(r["G-SECRET-SCANNING"].status, Status.NOT_AVAILABLE)
        self.assertEqual(r["G-VULN-REPORTING"].status, Status.NOT_AVAILABLE)

    def test_a_ruleset_not_available_reads_so_only_while_absent_or_unreadable(self):
        self.repo = RepoIdentity("octo", "demo", True, "main"); self.fake.private = True
        declined = {"G-RULESET": "Upgrade to GitHub Pro or make this repository public to enable this feature."}
        ruleset = self.fake.rulesets.pop(1); self.fake.rulesets.pop(self.release()["id"])
        r = self.res(unavailable=declined)["G-RULESET"]
        self.assertEqual((r.status, r.detail), (Status.NOT_AVAILABLE, declined["G-RULESET"]))
        self.fake.refuse.add(("GET", "rulesets"))
        self.assertEqual(self.res(unavailable=declined)["G-RULESET"].status, Status.NOT_AVAILABLE)
        self.fake.refuse.clear(); self.fake.rulesets[1] = {**ruleset, "enforcement": "disabled"}
        r = self.res(unavailable=declined)["G-RULESET"]
        self.assertEqual(r.status, Status.FAIL); self.assertIn('not active (enforcement is "disabled")', r.detail)
        self.fake.refuse.add(("GET", "rulesets/1"))
        self.assertEqual(self.res(unavailable=declined)["G-RULESET"].status, Status.NOT_AVAILABLE)

    def test_merge_settings_read_as_different_stay_a_failure(self):
        quoted = {"G-MERGE-SETTINGS": "quoted from GitHub"}
        self.fake.repo_settings["allow_rebase_merge"] = True
        self.assertEqual(self.res(unavailable=quoted)["G-MERGE-SETTINGS"].status, Status.FAIL)
        self.fake.admin = False
        self.assertEqual(self.res(unavailable=quoted)["G-MERGE-SETTINGS"].status, Status.NOT_AVAILABLE)

    def test_pr_rules(self):
        self.assertEqual(self.res(pr=None)["G-PR"].status, Status.FAIL)
        self.fake.pulls[7]["head"]["ref"] = "claude/focused-goodall-ubvycr"
        r = self.res()["G-PR"]; self.assertEqual(r.status, Status.FAIL)
        self.assertIn("git/refs", r.detail); self.assertIn(self.fake.pulls[7]["head"]["sha"], r.detail)
        self.fake.pulls[7]["head"]["ref"] = "docs/first-session"; self.fake.pulls[7]["title"] = "Add docs"
        self.assertEqual(self.res()["G-PR"].status, Status.FAIL)

    def test_the_pr_targets_the_default_branch(self):
        self.fake.pulls[7]["base"]["ref"] = "develop"
        r = self.res()["G-PR"]
        self.assertEqual((r.status, r.detail),
                         (Status.FAIL, 'the base branch is "develop", not the default branch "main"'))
        del self.fake.pulls[7]["base"]
        self.assertEqual(self.res()["G-PR"].status, Status.FAIL)
        self.repo = RepoIdentity("octo", "demo", False, "develop"); self.fake.pulls[7]["base"] = {"ref": "develop"}
        self.assertEqual(self.res()["G-PR"].status, Status.PASS)

    def test_pr_details(self):
        self.fake.pulls[7]["state"] = "closed"
        r = self.res()["G-PR"]; self.assertEqual(r.status, Status.FAIL); self.assertIn("#7 is closed", r.detail)
        self.fake.pulls[7]["head"]["ref"] = "claude/x"
        detail = self.res()["G-PR"].detail
        self.assertIn("gh api -X POST repos/octo/demo/git/refs", detail)
        self.assertIn("scaffold-first-session record pr <number>", detail)
        del self.fake.pulls[7]["head"]["sha"]
        detail = self.res()["G-PR"].detail; self.assertNotIn("sha=None", detail); self.assertIn("head commit", detail)


if __name__ == "__main__":
    unittest.main()
