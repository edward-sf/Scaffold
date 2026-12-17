import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

from dev.tests.helpers import AppliedInstance

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "plugin/scripts"))
from scaffoldcheck import cli, conventions  # noqa: E402
from scaffoldcheck.github import GitHub  # noqa: E402
from scaffoldcheck.report import Result, Status, exit_code, render  # noqa: E402
from firstsession.desired import MERGE_SETTINGS  # noqa: E402


class Conventions(AppliedInstance, unittest.TestCase):
    def res(self, gh="default"):
        gh = GitHub("octo", "demo", self.fake.runner) if gh == "default" else gh
        return {r.id: r for r in conventions.check(gh, self.p.root)}

    def ruleset(self, name):
        return next(r for r in self.fake.rulesets.values() if r["name"] == name)

    def test_a_repository_from_the_first_session_passes(self):
        results = self.res()
        self.assertEqual(list(results), ["C-VERSION", "C-TIERS", "C-WORKFLOWS", "C-RULESET-MAIN",
                                         "C-RULESET-RELEASE", "C-MERGE-SETTINGS"])
        self.assertEqual([r for r in results.values() if r.status is not Status.PASS], [])

    def test_each_difference_is_named(self):
        agents = self.p.root / "AGENTS.md"; text = agents.read_text()
        agents.write_text(text.replace("Scaffold 2", "Scaffold 1"))
        self.assertIn("states version 1, and this plugin works with 2", self.res()["C-VERSION"].detail)
        agents.write_text(text)
        wf = self.p.root / ".github/workflows/pr-conventions.yml"; wf.write_text(wf.read_text() + "\n# edited\n")
        self.assertEqual(self.res()["C-WORKFLOWS"].status, Status.FAIL)
        main = next(r for r in self.fake.rulesets.values() if r["name"] == "Protect main")
        main["rules"].append({"type": "required_linear_history"})
        self.assertIn("required_linear_history", self.res()["C-RULESET-MAIN"].detail)
        self.fake.repo_settings["allow_rebase_merge"] = True
        self.assertIn("allow_rebase_merge", self.res()["C-MERGE-SETTINGS"].detail)

    def test_rulesets_must_require_the_tiers_agents_md_names(self):
        agents = self.p.root / "AGENTS.md"
        agents.write_text(agents.read_text().replace("- **Task tier:** `PR Conventions`, `Secret scan`",
                                                     "- **Task tier:** `PR Conventions`, `Secret scan`, `Test`"))
        self.assertIn('does not require "Test"', self.res()["C-RULESET-RELEASE"].detail)
        self.assertEqual(self.res()["C-RULESET-MAIN"].status, Status.PASS)

    def test_extra_required_checks_and_any_approval_count_are_allowed(self):
        for name in ("Protect main", "Protect release branches"):
            for rule in self.ruleset(name)["rules"]:
                if rule["type"] == "pull_request":
                    rule["parameters"]["required_approving_review_count"] = 2
                if rule["type"] == "required_status_checks":
                    rule["parameters"]["required_status_checks"].append({"context": "Test"})
        self.assertEqual({self.res()[i].status for i in ("C-RULESET-MAIN", "C-RULESET-RELEASE")}, {Status.PASS})

    def test_a_rule_or_parameter_that_differs_is_named(self):
        main = self.ruleset("Protect main")
        main["rules"] = [r for r in main["rules"] if r["type"] != "non_fast_forward"]
        for rule in main["rules"]:
            if rule["type"] == "pull_request":
                rule["parameters"]["allowed_merge_methods"] = ["merge", "squash"]
        detail = self.res()["C-RULESET-MAIN"].detail
        self.assertEqual(self.res()["C-RULESET-MAIN"].status, Status.FAIL)
        self.assertIn("non_fast_forward", detail)
        self.assertIn("allowed_merge_methods", detail)

    def test_a_merge_method_list_is_compared_as_a_set(self):
        for rule in self.ruleset("Protect release branches")["rules"]:
            if rule["type"] == "pull_request":
                rule["parameters"]["allowed_merge_methods"] = ["merge", "squash"]
        self.assertEqual(self.res()["C-RULESET-RELEASE"].status, Status.PASS)

    def test_a_deletion_rule_on_the_release_ruleset_is_a_difference(self):
        self.ruleset("Protect release branches")["rules"].append({"type": "deletion"})
        r = self.res()["C-RULESET-RELEASE"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("deletion", r.detail)

    def test_other_rules_the_data_file_lacks_are_not_a_difference(self):
        self.ruleset("Protect main")["rules"].append({"type": "creation"})
        self.ruleset("Protect release branches")["rules"].append({"type": "required_linear_history"})
        self.assertEqual({self.res()[i].status for i in ("C-RULESET-MAIN", "C-RULESET-RELEASE")}, {Status.PASS})

    def test_a_missing_ruleset_fails_on_a_public_repository(self):
        release = next(k for k, r in self.fake.rulesets.items() if r["name"] == "Protect release branches")
        del self.fake.rulesets[release]
        self.assertEqual(self.res()["C-RULESET-RELEASE"].status, Status.FAIL)
        self.fake.private = True
        r = self.res()["C-RULESET-RELEASE"]      # the other ruleset exists, so GitHub offers rulesets here
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn('no ruleset "Protect release branches"', r.detail)

    def test_with_neither_ruleset_a_private_repository_is_unverified_and_a_public_one_fails(self):
        self.fake.rulesets.clear()
        self.assertEqual({self.res()[i].status for i in ("C-RULESET-MAIN", "C-RULESET-RELEASE")}, {Status.FAIL})
        self.fake.private = True
        r = self.res()["C-RULESET-RELEASE"]
        self.assertEqual(r.status, Status.UNVERIFIED)
        self.assertIn("ask the owner whether GitHub offers rulesets", r.detail)
        self.assertIn('no ruleset "Protect release branches"; ask the owner whether GitHub offers rulesets '
                      "to this private repository", r.detail)

    def test_nothing_passes_when_github_cannot_be_read(self):
        def no_gh(argv, stdin): raise FileNotFoundError("gh")
        results = self.res(gh=GitHub("octo", "demo", no_gh)).values()
        github_items = [r for r in results if r.id in ("C-RULESET-MAIN", "C-RULESET-RELEASE", "C-MERGE-SETTINGS")]
        self.assertEqual({r.status for r in github_items}, {Status.UNVERIFIED})
        self.assertEqual(exit_code(list(results)), 1)

    def test_a_failed_request_is_unverified_too(self):
        def broken(argv, stdin): return 1, "", "network is down"
        results = self.res(gh=GitHub("octo", "demo", broken))
        self.assertEqual({results[i].status for i in ("C-RULESET-MAIN", "C-RULESET-RELEASE", "C-MERGE-SETTINGS")},
                         {Status.UNVERIFIED})
        self.assertIn("network is down", results["C-MERGE-SETTINGS"].detail)

    def test_a_setting_github_does_not_return_is_unverified(self):
        self.fake.admin = False        # the fake then returns the merge settings as null
        r = self.res()["C-MERGE-SETTINGS"]
        self.assertEqual(r.status, Status.UNVERIFIED)
        self.assertIn("allow_squash_merge", r.detail)

    def test_a_failure_outranks_an_unread_setting(self):
        self.fake.repo_settings["allow_rebase_merge"] = True
        self.fake.repo_settings["delete_branch_on_merge"] = None
        r = self.res()["C-MERGE-SETTINGS"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("allow_rebase_merge", r.detail)
        self.assertIn("delete_branch_on_merge", r.detail)

    def test_a_missing_agents_md_fails_the_two_items_that_read_it(self):
        (self.p.root / "AGENTS.md").unlink()
        results = self.res()
        self.assertEqual((results["C-VERSION"].status, results["C-TIERS"].status), (Status.FAIL, Status.FAIL))
        self.assertIn("AGENTS.md", results["C-VERSION"].detail)

    def test_a_missing_tier_line_is_named(self):
        agents = self.p.root / "AGENTS.md"
        agents.write_text(agents.read_text().replace("- **Release tier:**", "- Release tier:"))
        r = self.res()["C-TIERS"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("release tier", r.detail)

    def test_a_missing_workflow_is_named(self):
        (self.p.root / ".github/workflows/secret-scan.yml").unlink()
        r = self.res()["C-WORKFLOWS"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn(".github/workflows/secret-scan.yml", r.detail)


class Cli(AppliedInstance, unittest.TestCase):
    def run_cli(self, *argv):
        import contextlib
        import io
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = cli.main(list(argv), self.fake.runner)
            except SystemExit as e:
                code = e.code
        return code, out.getvalue(), err.getvalue()

    def test_conventions_prints_one_line_per_item_and_exits_0_when_all_pass(self):
        code, out, _ = self.run_cli("conventions", "--repo", "octo/demo", "--root", str(self.p.root))
        self.assertEqual(code, 0)
        for item in ("C-VERSION", "C-TIERS", "C-WORKFLOWS", "C-RULESET-MAIN", "C-RULESET-RELEASE", "C-MERGE-SETTINGS"):
            self.assertIn(item, out)

    def test_it_exits_1_when_an_item_fails_and_can_write_markdown(self):
        self.fake.repo_settings["allow_rebase_merge"] = True
        code, out, _ = self.run_cli("conventions", "--repo", "octo/demo", "--root", str(self.p.root),
                                    "--format", "markdown")
        self.assertEqual(code, 1)
        self.assertIn("| FAIL |", out)

    def test_the_repository_comes_from_the_origin_remote(self):
        subprocess.run(["git", "remote", "add", "origin", "https://github.com/octo/demo.git"],
                       cwd=self.p.root, check=True)
        code, _, _ = self.run_cli("conventions", "--root", str(self.p.root))
        self.assertEqual(code, 0)

    def test_usage_errors_exit_2(self):
        self.assertEqual(self.run_cli()[0], 2)
        self.assertEqual(self.run_cli("conventions", "--repo", "nonsense", "--root", str(self.p.root))[0], 2)
        self.assertEqual(self.run_cli("conventions", "--format", "html")[0], 2)
        code, _, err = self.run_cli("conventions", "--root", str(self.p.root))     # no origin remote
        self.assertEqual(code, 2)
        self.assertIn("--repo", err)

    def test_the_script_runs_and_prints_its_help(self):
        script = ROOT / "plugin/scripts/scaffold-check"
        self.assertTrue(os.access(script, os.X_OK))
        done = subprocess.run([str(script), "--help"], capture_output=True, text=True,
                              env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("conventions", done.stdout)


class Report(unittest.TestCase):
    def test_only_pass_and_not_available_exit_0(self):
        ok = [Result("A", Status.PASS, ""), Result("B", Status.NOT_AVAILABLE, "x")]
        self.assertEqual(exit_code(ok), 0)
        for bad in (Status.FAIL, Status.UNVERIFIED):
            self.assertEqual(exit_code(ok + [Result("C", bad, "y")]), 1)

    def test_text_and_markdown_name_every_item_and_a_summary(self):
        rows = [Result("C-ONE", Status.PASS, ""), Result("C-TWO", Status.FAIL, "a | b")]
        text = render(rows, "text")
        self.assertIn("C-TWO", text)
        self.assertIn("1 passed, 1 failed", text)
        self.assertIn("a \\| b", render(rows, "markdown"))


class Data(unittest.TestCase):
    def test_the_plugin_carries_the_templates_rulesets_and_digests(self):
        data, templates = ROOT / "plugin/scripts/scaffoldcheck/data", ROOT / "scaffold/templates"
        for name in ("protect-main.json", "protect-release.json"):
            self.assertEqual(json.loads((data / name).read_text()), json.loads((templates / name).read_text()))
        shipped = (templates / "shipped.sha256").read_text().splitlines()
        wanted = [l for l in shipped if l.endswith(("pr-conventions.yml", "secret-scan.yml"))]
        self.assertEqual((data / "shipped.sha256").read_text().splitlines(), wanted)

    def test_the_plugin_carries_the_merge_settings(self):
        data = ROOT / "plugin/scripts/scaffoldcheck/data"
        self.assertEqual(json.loads((data / "merge-settings.json").read_text()), MERGE_SETTINGS)


if __name__ == "__main__":
    unittest.main()
