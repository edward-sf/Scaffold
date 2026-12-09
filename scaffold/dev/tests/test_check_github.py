import unittest

from dev.tests.helpers import AppliedInstance, client
from firstsession.check import run
from firstsession.check_files import Status
from firstsession.check_github import check_github
from firstsession.state import RepoIdentity


class CheckGitHub(AppliedInstance, unittest.TestCase):
    def res(self, **kw):
        return {r.id: r for r in check_github(kw.get("gh", client(self.fake)), self.m, self.repo, self.lock, kw.get("unavailable", {}), kw.get("pr", 6),
                                               adr_path=kw.get("adr_path", "docs/adr/0001-stack.md"))}

    def test_fully_applied_repo_passes(self):
        self.assertEqual([r for r in self.res().values() if r.status is not Status.PASS], [])

    def test_no_github(self):
        self.assertEqual({r.status for r in self.res(gh=None).values()}, {Status.UNVERIFIED})

    def test_drift_is_a_failure(self):
        self.fake.issues[3]["body"] = "edited"; self.assertEqual(self.res()["G-SUB-ISSUES"].status, Status.FAIL)
        self.fake.labels["area:booking"]["description"] = "x"; self.assertEqual(self.res()["G-LABELS"].status, Status.FAIL)

    def test_epic_naming_another_adr_fails(self):
        adr = self.p.root / "docs/adr/0001-stack.md"; adr.rename(adr.with_name("0001-other.md"))
        r = {x.id: x for x in run(self.p, client(self.fake))}["G-EPICS"]
        self.assertEqual(r.status, Status.FAIL); self.assertIn("#1 has a different body", r.detail)
        self.assertEqual(self.res(adr_path=None)["G-EPICS"].detail, "no docs/adr/0001-*.md to compare epic bodies against")

    def test_a_later_gh_error_affects_only_its_item(self):
        self.fake.fail_after[("GET", "issues/")] = 0
        r = self.res()
        self.assertEqual({id: (x.status, x.detail) for id, x in r.items() if x.status is not Status.PASS},
                         {id: (Status.UNVERIFIED, "GitHub could not be reached") for id in ("G-EPICS", "G-SUB-ISSUES", "G-SCAFFOLD-ISSUE")})

    def test_unlinked_sub_issue(self):
        self.fake.sub_issues[1].remove(2)
        self.assertEqual((self.res()["G-SUB-ISSUES"].status, self.res()["G-SCAFFOLD-ISSUE"].status), (Status.FAIL, Status.FAIL))

    def test_ruleset_detail_names_what_is_missing(self):
        self.fake.rulesets[1]["rules"] = [r for r in self.fake.rulesets[1]["rules"] if r["type"] != "required_linear_history"]
        r = self.res()["G-RULESET"]; self.assertEqual(r.status, Status.FAIL); self.assertIn("required_linear_history", r.detail)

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

    def test_unavailable_features(self):
        self.repo = RepoIdentity("octo", "demo", True, "main"); self.fake.private = True
        self.fake.repo_settings["security_and_analysis"]["secret_scanning"]["status"] = "disabled"
        r = self.res(unavailable={"G-SECRET-SCANNING": "Secret scanning is not available for this repository."})
        self.assertEqual(r["G-SECRET-SCANNING"].status, Status.NOT_AVAILABLE)
        self.assertEqual(r["G-VULN-REPORTING"].status, Status.NOT_AVAILABLE)

    def test_pr_rules(self):
        self.assertEqual(self.res(pr=None)["G-PR"].status, Status.FAIL)
        self.fake.pulls[6]["head"]["ref"] = "claude/focused-goodall-ubvycr"
        r = self.res()["G-PR"]; self.assertEqual(r.status, Status.FAIL)
        self.assertIn("git/refs", r.detail); self.assertIn(self.fake.pulls[6]["head"]["sha"], r.detail)
        self.fake.pulls[6]["head"]["ref"] = "docs/first-session"; self.fake.pulls[6]["title"] = "Add docs"
        self.assertEqual(self.res()["G-PR"].status, Status.FAIL)


if __name__ == "__main__":
    unittest.main()
