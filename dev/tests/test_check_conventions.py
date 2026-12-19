import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from dev.tests.helpers import REPO, AppliedInstance, commit_on_main

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "plugin/scripts"))
from firstsession.check_files import check_files  # noqa: E402
from firstsession.git import Git  # noqa: E402
from scaffoldcheck import cli, conventions  # noqa: E402
from scaffoldcheck.github import GitHub  # noqa: E402
from scaffoldcheck.report import Result, Status, exit_code, render  # noqa: E402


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

    def test_an_agents_file_that_is_absent_fails_and_one_that_cannot_be_read_is_unverified(self):
        agents = self.p.root / "AGENTS.md"; agents.unlink()
        results = self.res()
        self.assertEqual((results["C-VERSION"].status, results["C-TIERS"].status), (Status.FAIL, Status.FAIL))
        agents.write_bytes(b"\xff\xfe\x00bad")
        results = self.res()
        for id in ("C-VERSION", "C-TIERS", "C-RULESET-MAIN", "C-RULESET-RELEASE"):
            self.assertEqual(results[id].status, Status.UNVERIFIED, id)
        self.assertIn("AGENTS.md is not UTF-8 text", results["C-VERSION"].detail)
        agents.unlink(); agents.mkdir()
        self.assertEqual(self.res()["C-VERSION"].status, Status.UNVERIFIED)

    def test_an_unread_thing_gets_the_one_remedy_that_fits(self):
        def no_gh(argv, stdin):
            raise FileNotFoundError("gh")
        def no_net(argv, stdin):
            return 1, "", "no route"
        for runner, wanted, other in ((no_gh, "gh auth login", "gh auth status"),
                                      (no_net, "gh auth status", "gh auth login")):
            detail = self.res(GitHub("octo", "demo", runner))["C-MERGE-SETTINGS"].detail
            self.assertIn(wanted, detail); self.assertNotIn(other, detail); self.assertNotIn("expected form", detail)

    def test_each_difference_is_named(self):
        agents = self.p.root / "AGENTS.md"; text = agents.read_text()
        agents.write_text(text.replace("Scaffold 2", "Scaffold 1"))
        self.assertIn("states version 1, and this plugin works with 2; update the repository to conventions 2, "
                      "or use a plugin version that works with 1", self.res()["C-VERSION"].detail)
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

    def test_a_missing_pr_conventions_workflow_is_named(self):
        (self.p.root / ".github/workflows/pr-conventions.yml").unlink()
        r = self.res()["C-WORKFLOWS"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn(".github/workflows/pr-conventions.yml is missing", r.detail)
        self.assertIn("restore it from the plugin's copy at "
                      + str(ROOT / "plugin/templates/lifecycle/.github/workflows/pr-conventions.yml"), r.detail)

    def test_a_changed_pr_conventions_workflow_differs_from_the_plugin_s_copy(self):
        wf = self.p.root / ".github/workflows/pr-conventions.yml"; wf.write_text(wf.read_text() + "\n# edited\n")
        self.assertIn(".github/workflows/pr-conventions.yml differs from the plugin's copy",
                      self.res()["C-WORKFLOWS"].detail)

    # -- the secret scan: asked for by job name and by trigger, never by its bytes ------------------------

    SCAN = ".github/workflows/secret-scan.yml"

    def both(self):
        """The two items that ask for the secret scan: F-SECRET-SCAN of the first-session check, C-WORKFLOWS. Each
        tool has its own Status, so the tests compare their names."""
        files = {r.id: r for r in check_files(self.p, self.m, REPO, self.lock, {}, Git(self.p.root).ls_files())}
        return files["F-SECRET-SCAN"], self.res()["C-WORKFLOWS"]

    def scan_becomes(self, text):
        """The secret scan as the project's own: written, and committed on main, so that only the job is judged."""
        (self.p.root / self.SCAN).write_text(text); commit_on_main(self.p, self.SCAN, merge=True)

    def scan_text(self):
        return (self.p.root / self.SCAN).read_text()

    def test_no_job_named_secret_scan_fails_both_checks(self):
        self.scan_becomes(self.scan_text().replace("name: Secret scan", "name: Scan"))
        for r in self.both():
            self.assertEqual(r.status.name, "FAIL")
            self.assertIn('no workflow defines a job named "Secret scan"', r.detail)

    def test_a_workflow_named_secret_scan_whose_job_was_renamed_fails_both_checks(self):
        self.scan_becomes(self.scan_text().replace("    name: Secret scan", "    name: Gitleaks"))
        self.assertIn("name: Secret scan", self.scan_text())               # the workflow's own name is still there
        for r in self.both():
            self.assertEqual(r.status.name, "FAIL")
            self.assertIn('no workflow defines a job named "Secret scan"', r.detail)

    def test_the_job_may_be_in_any_workflow_file(self):
        text = self.scan_text()
        self.scan_becomes(text.replace("name: Secret scan", "name: Scan"))
        (self.p.root / ".github/workflows/scan.yaml").write_text(text.replace("name: Secret scan",
                                                                              'name: "Secret scan"'))
        self.assertEqual([r.status.name for r in self.both()], ["PASS", "PASS"])

    def test_a_secret_scan_that_runs_only_on_pull_requests_into_main_fails_both_checks(self):
        self.scan_becomes(self.scan_text().replace("  pull_request:\n", "  pull_request:\n    branches: [main]\n"))
        for r in self.both():
            self.assertEqual(r.status.name, "FAIL")
            self.assertIn('"Secret scan" does not run on pull requests into release branches; add "release/**" to '
                          f"the pull_request branches of {self.SCAN}", r.detail)

    def test_a_secret_scan_on_every_pull_request_passes(self):
        for on in ("on: pull_request\n", "on: [push, pull_request]\n",
                   "on:\n  push:\n    branches: [main]\n  pull_request:\n    types: [opened, synchronize]\n"):
            with self.subTest(on):
                text = self.scan_text()
                self.scan_becomes(re.sub(r"(?s)^on:.*?\n\n", on + "\n", text, count=1))
                self.assertEqual([r.status.name for r in self.both()], ["PASS", "PASS"])
                self.scan_becomes(text)

    def test_the_branches_may_be_listed_one_per_line(self):
        text = self.scan_text()
        self.assertIn("  pull_request:\n\n", text)                       # the template's bare trigger
        listed = text.replace("  pull_request:\n\n",
                              '  pull_request:\n    branches:\n      - main\n      - "release/**"\n\n')
        self.assertIn('    branches:\n      - main\n      - "release/**"\n', listed)
        self.scan_becomes(listed)
        self.assertEqual([r.status.name for r in self.both()], ["PASS", "PASS"])
        self.scan_becomes(listed.replace('      - "release/**"\n', ""))             # main alone: release is left out
        self.assertEqual([r.status.name for r in self.both()], ["FAIL", "FAIL"])

    def test_a_branches_ignore_filter_is_unverified(self):
        self.scan_becomes(self.scan_text().replace("  pull_request:\n",
                                                   '  pull_request:\n    branches-ignore: ["docs/**"]\n'))
        for r in self.both():
            self.assertEqual(r.status.name, "UNVERIFIED")
            self.assertIn(f'could not tell whether "Secret scan" runs on pull requests into release branches; '
                          f'read the "on:" block of {self.SCAN}', r.detail)

    def test_a_bumped_action_pin_in_secret_scan_does_not_fail_the_conventions_check(self):
        text = self.scan_text()
        self.assertIn("actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1", text)
        self.scan_becomes(text.replace("actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1",
                                       "actions/checkout@" + "a" * 40 + " # v9.9.9"))
        self.assertEqual(self.res()["C-WORKFLOWS"].status, Status.PASS)

    def agents_edit(self, old, new):
        agents = self.p.root / "AGENTS.md"
        text = agents.read_text()
        self.assertIn(old, text)
        agents.write_text(text.replace(old, new))

    def test_a_check_named_after_the_list_is_not_silently_dropped(self):
        self.agents_edit("- **Release tier:** `PR Conventions`, `Secret scan`",
                         "- **Release tier:** `PR Conventions`, `Secret scan`; `Test`")
        r = self.res()["C-TIERS"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("- **Release tier:** `PR Conventions`, `Secret scan`; `Test`", r.detail)
        self.assertIn("one list of backticked names after the label, with nothing else on the line", r.detail)
        self.assertIn("any explanation in a separate paragraph below the two tier lines", r.detail)
        self.assertNotIn("task tier", r.detail)

    def test_two_tier_lines_are_a_problem(self):
        self.agents_edit("- **Task tier:** `PR Conventions`, `Secret scan`\n",
                         "- **Task tier:** `PR Conventions`, `Secret scan`\n- **Task tier:** `PR Conventions`\n")
        r = self.res()["C-TIERS"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("2 task tier lines", r.detail)
        self.assertIn("keep exactly one", r.detail)

    def test_a_stale_conventions_line_above_the_real_one_is_a_problem(self):
        self.agents_edit("Workflow conventions: Scaffold 2\n",
                         "Workflow conventions: Scaffold 1\nWorkflow conventions: Scaffold 2\n")
        r = self.res()["C-VERSION"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("2 lines", r.detail)
        self.assertIn("keep exactly one", r.detail)

    def test_a_missing_conventions_line_says_what_to_add(self):
        self.agents_edit("Workflow conventions: Scaffold 2\n", "")
        self.assertIn('add it on a line of its own', self.res()["C-VERSION"].detail)

    def test_only_the_missing_tier_is_named(self):
        self.agents_edit("- **Release tier:**", "- Release tier:")
        detail = self.res()["C-TIERS"].detail
        self.assertIn("no release tier line", detail)
        self.assertNotIn("task tier", detail)

    def test_a_malformed_tier_line_does_not_hide_the_other_tiers_names(self):
        self.agents_edit("- **Release tier:** `PR Conventions`, `Secret scan`",
                         "- **Release tier:** `PR Conventions` plus `Secret scan`")
        self.agents_edit("- **Task tier:** `PR Conventions`, `Secret scan`",
                         "- **Task tier:** `PR Conventions`, `Secret scan`, `Test`")
        self.assertIn('does not require "Test"', self.res()["C-RULESET-RELEASE"].detail)

    def test_a_ruleset_that_hides_its_bypass_actors_is_unverified(self):
        del self.ruleset("Protect main")["bypass_actors"]
        r = self.res()["C-RULESET-MAIN"]
        self.assertEqual(r.status, Status.UNVERIFIED)
        self.assertIn("only to someone who can edit the ruleset", r.detail)
        self.assertIn("ask the owner to confirm", r.detail)

    def test_bypass_actors_that_are_empty_pass_and_that_are_not_fail(self):
        self.assertEqual(self.res()["C-RULESET-MAIN"].status, Status.PASS)
        self.ruleset("Protect main")["bypass_actors"] = [{"actor_id": 5, "actor_type": "RepositoryRole",
                                                           "bypass_mode": "always"}]
        r = self.res()["C-RULESET-MAIN"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("bypass_actors", r.detail)

    def test_a_failure_outranks_hidden_bypass_actors(self):
        main = self.ruleset("Protect main")
        del main["bypass_actors"]
        main["rules"].append({"type": "required_linear_history"})
        self.assertEqual(self.res()["C-RULESET-MAIN"].status, Status.FAIL)

    def test_messages_say_what_to_do(self):
        self.ruleset("Protect main")["rules"].append({"type": "required_linear_history"})
        detail = self.res()["C-RULESET-MAIN"].detail
        self.assertIn("remove it", detail)
        self.assertIn("change the ruleset in Settings, Rules, Rulesets to match "
                      + str(ROOT / "plugin/templates/protect-main.json"), detail)
        release = next(k for k, r in self.fake.rulesets.items() if r["name"] == "Protect release branches")
        del self.fake.rulesets[release]
        detail = self.res()["C-RULESET-RELEASE"].detail
        self.assertIn("create it from " + str(ROOT / "plugin/templates/protect-release.json"), detail)
        self.fake.rulesets.clear()
        self.assertIn("create it from " + str(ROOT / "plugin/templates/protect-main.json"),
                      self.res()["C-RULESET-MAIN"].detail)

    def test_a_missing_required_check_gets_its_own_remedy(self):
        self.agents_edit("- **Release tier:** `PR Conventions`, `Secret scan`",
                         "- **Release tier:** `PR Conventions`, `Secret scan`, `Test`")
        detail = self.res()["C-RULESET-MAIN"].detail
        self.assertIn('the required_status_checks rule does not require "Test"', detail)
        self.assertIn('add "Test" to the required status checks of the ruleset "Protect main"', detail)
        self.assertIn("every check the release tier line in AGENTS.md names", detail)
        self.assertNotIn("to match", detail)

    def test_a_check_gap_and_another_gap_get_both_remedies(self):
        self.agents_edit("- **Task tier:** `PR Conventions`, `Secret scan`",
                         "- **Task tier:** `PR Conventions`, `Secret scan`, `Test`")
        self.ruleset("Protect release branches")["enforcement"] = "disabled"
        detail = self.res()["C-RULESET-RELEASE"].detail
        self.assertIn('add "Test" to the required status checks of the ruleset "Protect release branches"', detail)
        self.assertIn("every check the task tier line in AGENTS.md names", detail)
        self.assertIn("to match " + str(ROOT / "plugin/templates/protect-release.json"), detail)


class Cli(AppliedInstance, unittest.TestCase):
    env: dict = {}                  # the environment the script reads: none, unless a test gives it

    def run_cli(self, *argv):
        import contextlib
        import io
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = cli.main(list(argv), self.fake.runner, self.env)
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

    def add_origin(self, url):
        subprocess.run(["git", "remote", "add", "origin", url], cwd=self.p.root, check=True)

    def test_the_repository_comes_from_gh_repo_when_no_repo_is_given(self):
        self.env = {"GH_REPO": "octo/demo"}
        self.add_origin("/a/local/path.git")               # which names no repository
        self.assertEqual(self.run_cli("conventions", "--root", str(self.p.root))[0], 0)
        self.env = {"GH_REPO": "github.example.com/octo/demo"}      # HOST/OWNER/NAME: the last two parts
        self.assertEqual(self.run_cli("conventions", "--root", str(self.p.root))[0], 0)

    def test_the_repo_option_wins_over_gh_repo_and_gh_repo_over_the_origin(self):
        self.add_origin("https://github.com/elsewhere/other.git")
        asked = []
        real = self.fake.runner
        def runner(argv, stdin):
            asked.append(argv[-1].split("/")[1:3])
            return real(argv, stdin)
        def run(*argv, env):
            self.env, asked[:] = env, []
            with __import__("contextlib").redirect_stdout(__import__("io").StringIO()):
                cli.main(["conventions", "--root", str(self.p.root), *argv], runner, env)
            return {tuple(a) for a in asked}
        self.assertEqual(run("--repo", "octo/demo", env={"GH_REPO": "gh/repo"}), {("octo", "demo")})
        self.assertEqual(run(env={"GH_REPO": "gh/repo"}), {("gh", "repo")})
        self.assertEqual(run(env={}), {("elsewhere", "other")})
        self.assertEqual(run(env={"GH_REPO": ""}), {("elsewhere", "other")})        # an empty variable is not set

    def test_a_malformed_gh_repo_is_a_usage_error_that_names_the_variable(self):
        for value in ("nonsense", "a/b/c/d", "octo/", "/demo", "octo/de mo"):
            with self.subTest(value=value):
                self.env = {"GH_REPO": value}
                code, _, err = self.run_cli("conventions", "--root", str(self.p.root))
                self.assertEqual(code, 2)
                self.assertIn("GH_REPO", err)
                self.assertIn(value, err)
        self.env = {"GH_REPO": "nonsense"}
        self.assertEqual(self.run_cli("conventions", "--repo", "octo/demo", "--root", str(self.p.root))[0], 0)

    def test_usage_errors_exit_2(self):
        self.assertEqual(self.run_cli()[0], 2)
        self.assertEqual(self.run_cli("conventions", "--repo", "nonsense", "--root", str(self.p.root))[0], 2)
        self.assertEqual(self.run_cli("conventions", "--format", "html")[0], 2)
        code, _, err = self.run_cli("conventions", "--root", str(self.p.root))     # no origin remote
        self.assertEqual(code, 2)
        self.assertIn("--repo", err)
        self.assertIn("GH_REPO", err)

    def test_the_script_runs_and_prints_its_help(self):
        script = ROOT / "plugin/scripts/scaffold-check"
        self.assertTrue(os.access(script, os.X_OK))
        done = subprocess.run([str(script), "--help"], capture_output=True, text=True,
                              env={k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("conventions", done.stdout)

    def test_the_entry_point_writes_no_bytecode_beside_itself(self):
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "scripts"
            shutil.copytree(ROOT / "plugin/scripts", copy, ignore=shutil.ignore_patterns("__pycache__"))
            env = {k: v for k, v in os.environ.items() if k != "PYTHONDONTWRITEBYTECODE"}
            done = subprocess.run([str(copy / "scaffold-check"), "--help"], capture_output=True, text=True, env=env)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(list(copy.rglob("__pycache__")), [])

    def test_bytecode_is_ignored_by_git(self):
        self.assertIn("__pycache__/", (ROOT / "plugin/.gitignore").read_text().splitlines())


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


if __name__ == "__main__":
    unittest.main()
