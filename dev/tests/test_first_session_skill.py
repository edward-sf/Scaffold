import re
import unittest
from pathlib import Path

from firstsession.deliverables import by_id

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "plugin/skills/first-session"
SPECS = ROOT / "plugin/specs"


class FirstSessionSkill(unittest.TestCase):
    """The skill `scaffold:first-session`: SKILL.md holds the rules and "Where am I?", and its parts the stages."""

    def setUp(self):
        self.skill = (SKILL / "SKILL.md").read_text()
        self.text = "\n".join(f.read_text() for f in sorted(SKILL.glob("*.md")))

    def cards(self):
        parts = re.split(r"(?m)^## (Stage \d: .+)$", self.text)[1:]
        return {parts[i]: parts[i + 1].split("\n## ")[0] for i in range(0, len(parts), 2)}

    def section(self, heading):
        return self.text.split(f"## {heading}\n")[1].split("\n## ")[0]

    def test_nine_stage_cards_with_the_five_labels(self):
        cards = self.cards()
        self.assertEqual(sorted(c.split(":")[0] for c in cards), [f"Stage {n}" for n in range(9)])
        for name, body in cards.items():
            for label in ["**Inputs:**", "**Read:**", "**Do:**", "**Output:**", "**Exit:**"]:
                self.assertIn(label, body, name)

    def test_skill_md_names_each_stage_and_the_part_that_holds_it(self):
        for n in range(9):
            line = next((l for l in self.skill.splitlines() if f"Stage {n}" in l and "${CLAUDE_SKILL_DIR}/" in l), None)
            self.assertIsNotNone(line, f"Stage {n}")
            part = re.search(r"\$\{CLAUDE_SKILL_DIR\}/([a-z0-9-]+\.md)", line).group(1)
            self.assertIn(f"## Stage {n}:", (SKILL / part).read_text(), part)

    def test_the_commits_that_change_a_workflow_file_are_named_and_made_on_their_own(self):
        refused = " ".join(self.section("When a step is refused").split())
        for phrase in ["the workflow commit of Stage 4", "a commit that restores a baseline workflow",
                       "the CodeQL removal at the end of Stage 6",
                       "Never drop, edit or leave out a workflow file", "git reset --hard HEAD~1"]:
            self.assertIn(phrase, refused)
        self.assertNotIn("The one such commit", refused)
        self.assertIn("removes the changed workflow file, runs `scaffold-first-session render`", refused)
        self.assertIn("make no commit and do not run `render` again", refused)
        self.assertLess(refused.index("make no commit and do not run `render` again"),
                        refused.index("run `git pull --ff-only origin <the branch they changed>`"))
        pull = refused.index("run `git pull --ff-only origin <the branch they changed>`")
        for phrase in ["does not descend from", "what the pull printed",
                       "make their change again on top of the pushed head",
                       "never force"]:
            self.assertIn(phrase, refused[pull:], phrase)
        stage4 = " ".join(self.cards()["Stage 4: Roadmap"].split())
        self.assertIn("ci: install the pull request conventions workflow and the baseline checks", stage4)

    def test_each_stage_reads_an_existing_spec(self):
        for ref in re.findall(r"`(specs/[a-zA-Z]+\.md)`", self.text):
            self.assertTrue((SPECS.parent / ref).exists(), ref)
        self.assertEqual(len(set(re.findall(r"`specs/([a-z]+)\.md`", self.text))), 8)

    def test_every_command_is_named(self):
        for cmd in ["init", "plan", "apply", "render", "check", "finish", "record gate 1", "record gate 2",
                    "record confirm", "record unavailable", "record pr"]:
            self.assertIn(f"scaffold-first-session {cmd}", self.text, cmd)
        self.assertIn('"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-first-session" <command>', self.skill)

    def test_what_github_does_not_offer_is_recorded_as_not_available(self):
        text = " ".join(self.section("When a feature is not available").split())
        for phrase in ["rulesets", "GitHub Free", "scaffold-first-session record unavailable <ID> --text",
                       "private repository", "upgrade", "make the repository public", "`F-CODEQL`",
                       "`G-SECRET-SCANNING` and `G-PUSH-PROTECTION`", "never for a refusal of your own credential"]:
            self.assertIn(phrase, text)
        refused = " ".join(self.section("When a step is refused").split())
        self.assertIn('If any `G-` item is unverified with "GitHub could not be reached"', refused)
        self.assertIn("When a feature is not available", refused)

    def test_a_codeql_workflow_waiting_for_removal_resumes_at_stage_6(self):
        resume = self.section("Where am I?")
        self.assertIn('| `F-CODEQL` failing with "remove it, code scanning cannot run here" | Stage 6, step 6 |',
                      resume)
        self.assertLess(resume.index("`F-CODEQL` failing"), resume.index("any other `F-` item"))
        stage_6 = self.cards()["Stage 6: GitHub setup"]
        self.assertIn("6. Last, and only if code scanning is not available, remove `codeql.yml`", stage_6)
        exit_text = " ".join(stage_6.split("**Exit:**")[1].split())
        self.assertIn("except deleting `codeql.yml`", exit_text)

    def test_where_am_i_starts_from_the_banner_and_the_session_folder(self):
        resume = " ".join(self.section("Where am I?").split())
        for phrase in ["banner", "`AGENTS.md`", "`scaffold/session/`", "git fetch origin"]:
            self.assertIn(phrase, resume, phrase)

    def test_stage_0_says_what_init_checks_and_removes_nothing(self):
        stage_0 = " ".join(self.cards()["Stage 0: Start"].split())
        self.assertNotRegex(stage_0, r"\bremoves\b")
        for phrase in ["one commit on `main`", "git switch -c docs/first-session", "not a new project",
                       "uncommitted changes", "Replaced:"]:
            self.assertIn(phrase, stage_0, phrase)

    def test_stage_0_prints_replaced_only_for_a_file_that_was_there_with_other_text(self):
        stage_0 = " ".join(self.cards()["Stage 0: Start"].split())
        self.assertIn("for each of them that was already there with other text prints `Replaced:`", stage_0)

    def test_the_baseline_rule_says_the_pull_request_conventions_workflow_is_not_a_baseline_file(self):
        rule = next(" ".join(l.split()) for l in self.skill.splitlines()
                    if l.startswith("- **Change no baseline file that was already on `main`.**"))
        self.assertIn("The pull request conventions workflow, `.github/workflows/pr-conventions.yml`, is not a "
                      "baseline file: `render` writes the plugin's copy of it at Stage 4, and until then "
                      "`F-PR-CONVENTIONS` fails "
                      "on any other copy, which is expected.", rule)

    def test_the_brief_has_no_marker_and_an_existing_licence_is_put_to_the_owner(self):
        stage_1 = " ".join(self.cards()["Stage 1: Brief"].split())
        self.assertNotIn("template-readme", stage_1)
        self.assertIn("`LICENSE`", stage_1)

    def test_stage_7_runs_the_check_itself_and_no_workflow_does(self):
        stage_7 = " ".join(self.cards()["Stage 7: Docs PR"].split())
        self.assertIn("check --pr <number> --format markdown", stage_7)
        self.assertLess(stage_7.index("--format markdown"), stage_7.index("ask the owner to review"))
        self.assertNotIn("First-session readiness` job", self.text)

    def test_stage_8_makes_one_commit(self):
        stage_8 = " ".join(self.cards()["Stage 8: Finish"].split())
        self.assertIn("one commit", stage_8)
        self.assertIn("chore: remove the first session's state", stage_8)
        self.assertNotIn("HEAD~1", stage_8)
        for gone in ["second commit", "first-session.yml"]:
            self.assertNotIn(gone, self.text, gone)

    def test_the_session_changes_no_baseline_file_that_was_on_main(self):
        rules = " ".join(self.skill.split())
        for phrase in ["baseline file", "never edit or remove the workflow", "tell the owner", "force-push",
                       "push to `main`"]:
            self.assertIn(phrase, rules, phrase)

    def test_stage_5_keeps_fixed_text_apart_from_the_rename_exception(self):
        self.assertIn("apart from the rename exception", self.cards()["Stage 5: Documents"])

    def test_stage_6_puts_the_real_issue_numbers_in_the_branch_examples(self):
        stage_6 = " ".join(self.cards()["Stage 6: GitHub setup"].split())
        for phrase in ["branch examples in `CONTRIBUTING.md`", "real issue numbers", "`docs/ROADMAP.md`"]:
            self.assertIn(phrase, stage_6)

    def test_stage_7_opens_with_a_draft_body_then_sets_the_final_one(self):
        stage_7 = " ".join(self.cards()["Stage 7: Docs PR"].split())
        self.assertIn("with a draft body", stage_7)
        self.assertLess(stage_7.index("record pr <number>"), stage_7.index("Then write the body"))

    def test_rules_are_present(self):
        for phrase in ["product code", "never approve or merge", "could not verify", "weaken"]:
            self.assertIn(phrase, self.skill.lower())

    def test_stage_1_exits_only_on_the_owners_recorded_confirmation(self):
        card = self.cards()["Stage 1: Brief"]
        do, exit_text = card.split("**Do:**")[1].split("**Output:**")[0], card.split("**Exit:**")[1]
        for phrase in ["verbatim", "`## Confirmation`", "`scaffold/session/brief.md`",
                       "Only once you have the owner's words"]:
            self.assertIn(phrase, do)
        for phrase in ["`## Confirmation`", "wait"]:
            self.assertIn(phrase, exit_text)
        resume = self.section("Where am I?")
        for phrase in ["`## Confirmation` heading", "written only with the owner's words"]:
            self.assertIn(phrase, resume)

    def test_stage_2_and_stage_7_name_the_pains_and_the_decisions_waiting_on_the_owner(self):
        cards = self.cards()
        for phrase in ["pains its users report", "issues, release notes or documentation"]:
            self.assertIn(phrase, cards["Stage 2: Research"])
        self.assertIn("every decision waiting on the owner", cards["Stage 7: Docs PR"])

    def test_exit_conditions_name_real_items(self):
        for id in re.findall(r"`([PFG]-[A-Z0-9-]+)`", self.text):
            by_id(id)

    def test_the_skill_follows_conventions_version_2(self):
        for phrase in ["maintainer", "user interface", "`Protect release branches`", "`G-RULESET-RELEASE`",
                       "merge commit", "`scaffold:leg`"]:
            self.assertIn(phrase, self.text, phrase)
        self.assertNotIn("seven settings items", self.text)
        self.assertIn("the maintainer's GitHub login", self.cards()["Stage 1: Brief"])


class Readmes(unittest.TestCase):
    def test_the_repository_is_the_plugin_s_and_no_longer_a_template_s(self):
        readme = (ROOT / "README.md").read_text()
        self.assertFalse(readme.startswith("<!--"))
        for phrase in ["`scaffold:first-session`", "`scaffold:leg`", "`scaffold:release`",
                       "`scaffold:design-foundation`",
                       "/plugin marketplace add edward-sf/Scaffold", "claude.ai/customize/plugins"]:
            self.assertIn(phrase, readme, phrase)
        self.assertFalse((ROOT / "plugin/README.md").exists())
        self.assertFalse((ROOT / ".github/workflows/first-session.yml").exists())
        self.assertFalse((ROOT / ".github/copilot-instructions.md").exists())
        tests = (ROOT / ".github/workflows/tests.yml").read_text()
        self.assertIn("dev/run-tests", tests)
        self.assertIn("name: Tool tests", tests)
        self.assertNotIn("is_template", tests)
        conventions = (ROOT / ".github/workflows/pr-conventions.yml").read_text()
        for step in ("Validate PR title (Conventional Commits)", "Validate head branch naming convention"):
            self.assertIn(f"- name: {step}", conventions)
        self.assertNotIn("release/", conventions)
        self.assertNotIn("Validate base branch", conventions); self.assertNotIn("BASE_REF", conventions)

    def test_no_living_document_names_a_path_that_moved(self):
        moved = ("scaffold/dev/", "scaffold/first-session", "scaffold/firstsession", "scaffold/templates",
                 "scaffold/specs", "scaffold/PLAYBOOK.md", "plugin/README.md")
        documents = [ROOT / "README.md", ROOT / "AGENTS.md", ROOT / "dev/README.md",
                     ROOT / "dev/skill-tests/tooling/README.md",
                     *(ROOT / "plugin/skills").rglob("*.md"), *(ROOT / "plugin/specs").glob("*.md")]
        for f in documents:
            for gone in (*moved, "PLAYBOOK", "the playbook", "test_playbook"):
                self.assertNotIn(gone, f.read_text(), f"{f.relative_to(ROOT)}: {gone}")
        # The scenario files and the hand-off note keep the records of past runs, which say what was then true; only
        # the parts that say where things are must name the paths as they are now.
        for f in [*(ROOT / "dev/skill-tests").glob("*.md"),
                  ROOT / "dev/plans/2026-12-17-scaffold-plugin-handoff/README.md"]:
            text = f.read_text().split("\n### Runs\n")[0]
            for gone in moved:
                self.assertNotIn(gone, text, f"{f.relative_to(ROOT)}: {gone}")

    def test_the_readme_says_what_the_plugin_is_in_what_state_and_how_to_get_it(self):
        text = " ".join((ROOT / "README.md").read_text().split())
        for phrase in ["`scaffold:first-session`", "`scaffold-check`", "Workflow conventions: Scaffold 2",
                       "superpowers", "ponytail", "impeccable", "claude-plugins-official", "DietrichGebert/ponytail",
                       "pbakaus/impeccable", "/plugin install scaffold@scaffold", "/reload-plugins",
                       "extraKnownMarketplaces", "claude --plugin-dir <clone>/plugin", "Python 3.11",
                       "written but not yet proven", "has not yet been installed from this repository",
                       "has not yet run a release from start to finish",
                       "Until the branch that adds it is merged",
                       "edward-sf/scaffold-template",
                       "does not need the plugin, and the plugin does not need the template",
                       "[`dev/README.md`](dev/README.md)"]:
            self.assertIn(phrase, text, phrase)
        self.assertLess(text.index("`scaffold:first-session`"), text.index("`scaffold:leg`"))
        self.assertIn("`scaffold:adopt`", text)
        for phrase in ["any step its credential is refused for", "a new repository that holds only a README",
                       "/plugin marketplace add edward-sf/Scaffold` and `/plugin install scaffold@scaffold` commands "
                       "work only once",
                       "one whole first session was run with it against a fake GitHub in a rehearsal",
                       "stopped at Gate 1", "Neither rehearsal has run against live GitHub"]:
            self.assertIn(phrase, text, phrase)
        self.assertEqual(text.count("claude --plugin-dir <clone>/plugin"), 1)
        self.assertNotIn("has been rehearsed", text)
        self.assertNotIn("is still to come", text)
        self.assertNotIn("`scaffold:adopt`, which will", text)
        for checkpoint in ["confirm its playback of your brief", "approve the direction (Gate 1)",
                           "approve the roadmap (Gate 2)", "satisfied with the pull request"]:
            self.assertIn(checkpoint, text)
        requirements = text.split("## What the first session needs")[1].split("## ")[0]
        for phrase in ["private repository", "GitHub Free", "rulesets", "secret scanning", "code scanning",
                       "not available", "`SECURITY.md`"]:
            self.assertIn(phrase, requirements)

    def test_dev_readme_lists_what_live_github_has_not_confirmed_and_the_known_limits(self):
        text = (ROOT / "dev/README.md").read_text()
        unverified = " ".join(text.split("## Not yet verified against live GitHub\n")[1].split("\n## ")[0].split())
        for phrase in ["protect-main.json", "squash_merge_commit_message=COMMIT_MESSAGES", "sub-issue endpoints",
                       "already has a parent", "`replace_parent: true`", "colours exactly as sent",
                       "secondary rate limit", "`new_name`", "Rulesets on a private repository", "\"upgrade\"",
                       "Code scanning", "all four workflows ran", "`allowed_merge_methods`",
                       "`do_not_enforce_on_create`", "`refs/heads/release/*`", "a release branch can be created",
                       "cannot be assigned",
                       "only the plugin's directory into a user's plugin cache",
                       "asking for the first session in plain words",
                       "which permission a credential needs before GitHub accepts a push that changes a workflow file",
                       "the `workflow` scope for a personal access token and the Workflows permission for a "
                       "fine-grained token or a GitHub App",
                       "whether GitHub deletes a release branch after its release pull request merges",
                       "whether a merge commit then takes its title and message from the pull request",
                       "the exact labels GitHub's settings page gives the default commit message options"]:
            self.assertIn(phrase, unverified)
        limits = " ".join(text.split("## Known limitations\n")[1].split("\n## ")[0].split())
        for phrase in ["Organisation-owned repositories", "`record --by`", "`/security/advisories/new`",
                       "private repository", "Dependabot", "what the session's branch started from",
                       "`plugin/templates/baseline/`", "`handle_shortcode`"]:
            self.assertIn(phrase, limits)

    def test_the_documents_say_how_to_get_and_work_on_the_plugin(self):
        readme, dev = (ROOT / "README.md").read_text(), (ROOT / "dev/README.md").read_text()
        for phrase in ["`scaffold:leg`", "`scaffold:release`", "`scaffold:design-foundation`", "marketplace"]:
            self.assertIn(phrase, readme, phrase)
        for phrase in ["plugin/scripts", "skill-tests", "rehearse-leg", "scaffold-check", "dev/run-tests",
                       "PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .",
                       "PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.<module>",
                       "--from {template,empty}", "dev/tests/fixtures/template/", "copied again by hand",
                       "`init` deletes nothing", "lifecycle file", "baseline file"]:
            self.assertIn(phrase, dev, phrase)
        self.assertNotIn("scaffold/", dev.replace("scaffold/session/", "").replace("`scaffold/`", ""))
        section = " ".join(dev.split("## Not yet verified against live GitHub\n")[1].split("\n## ")[0].split())
        for unverified in ["a session merging a task pull request", "marking a pull request ready",
                           "publishing an advisory", "Dependabot", "a private repository's rulesets when read"]:
            self.assertIn(unverified, section, unverified)

    def test_the_dev_readme_lists_what_is_owed_before_the_branch_reaches_main(self):
        dev = (ROOT / "dev/README.md").read_text()
        owed = " ".join(dev.split("## Owed before this branch reaches `main`\n")[1].split("\n## ")[0].split())
        for phrase in ["`dev/plans/2026-12-17-scaffold-plugin-handoff/`", "L1", "L9", "D1", "D6", "`ponytail`",
                       "`impeccable`", "rehearsal", "final review", "`scaffold:first-session`",
                       "The owner's word on the decisions made while building"]:
            self.assertIn(phrase, owed, phrase)

    def test_rehearsal_notes_record_their_re_runs(self):
        notes = {"2026-12-09-baas-seed.md": ["rerun-baas", "#33", "Convoy, Formance Payments, Svix and Hyperswitch"],
                 "2026-12-09-one-line-prompt.md": ["rerun-habit", "#30", "exactly six questions"]}
        for name, facts in notes.items():
            rerun = " ".join((ROOT / "dev/rehearsals" / name).read_text().split("\n## Re-run\n")[1].split())
            self.assertNotIn("Pending", rerun, name)
            for phrase in ["`a9c9c0d`", "Stage 8", "35 passed, 0 failed, 0 not available, 0 unverified, 0 confirmed",
                           "`## Confirmation`", *facts]:
                self.assertIn(phrase, rerun, name)
        readme = " ".join((ROOT / "dev/README.md").read_text().split())
        self.assertNotIn("four rehearsals", readme)
        self.assertIn("both re-runs reached `finish`", readme)

    def test_the_design_records_the_rulings_and_the_plan_defers_to_it(self):
        design = " ".join((ROOT / "dev/specs/2026-12-09-first-session-design.md").read_text().split())
        for phrase in ["fast-forward", "-f sha=<head>", "the rename exception", "`replace_parent: true`",
                       "record unavailable <ID>", "Only the seven repository settings can",
                       "`github.event.pull_request.base.repo.is_template`", "pull requests to `main` only",
                       "the `Protect main` ruleset, secret scanning with push protection, and code scanning",
                       "a ruleset or merge setting that is there and readable but set up wrong fails"]:
            self.assertIn(phrase, design)
        plan = (ROOT / "dev/plans/2026-12-09-first-session.md").read_text().split("\n## ")[0]
        self.assertIn("rulings made while executing this plan changed some details", plan)
        self.assertIn("is the current reference", plan)


if __name__ == "__main__":
    unittest.main()
