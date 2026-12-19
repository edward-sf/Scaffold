import json
import re
import unittest
from pathlib import Path

from firstsession.manifest import DESIGN_GATES

ROOT = Path(__file__).resolve().parents[2]
DEPENDENCIES = {"superpowers": "claude-plugins-official", "ponytail": "ponytail", "impeccable": "impeccable"}


def _dependency_names(plugin):
    return {d if isinstance(d, str) else d["name"] for d in plugin["dependencies"]}


class PluginLayout(unittest.TestCase):
    def test_marketplace_lists_the_plugin_in_this_repository(self):
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(market["name"], "scaffold")
        self.assertTrue(market["owner"]["name"])
        self.assertEqual([(p["name"], p["source"]) for p in market["plugins"]], [("scaffold", "./plugin")])

    def test_marketplace_allows_the_marketplaces_the_dependencies_come_from(self):
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(set(market["allowCrossMarketplaceDependenciesOn"]), set(DEPENDENCIES.values()))

    def test_plugin_manifest(self):
        plugin = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text())
        self.assertEqual(plugin["name"], "scaffold")
        self.assertRegex(plugin["version"], r"^\d+\.\d+\.\d+$")
        names = _dependency_names(plugin)
        self.assertEqual({n.split("@")[0] for n in names}, {"superpowers", "ponytail", "impeccable"})

    def test_each_dependency_names_the_marketplace_it_comes_from(self):
        plugin = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text())
        found = {d["name"]: d["marketplace"] for d in plugin["dependencies"]}
        self.assertEqual(found, DEPENDENCIES)

    def test_marketplace_owner_is_a_real_name(self):
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertTrue(market["owner"]["name"].strip())
        self.assertNotEqual(market["owner"]["name"], "Scaffold")

    def test_plugin_manifest_has_an_author(self):
        plugin = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text())
        self.assertTrue(plugin["author"]["name"].strip())

    def test_readme_gives_the_install_line_without_a_placeholder(self):
        text = (ROOT / "README.md").read_text()
        self.assertIn("/plugin marketplace add edward-sf/Scaffold", text)
        self.assertNotIn("<owner>", text)

    def test_no_fenced_command_in_the_readme_holds_a_placeholder(self):
        text = (ROOT / "README.md").read_text()
        for block in re.findall(r"```[^\n]*\n(.*?)```", text, re.S):
            self.assertNotIn("<", block)

    def test_readme_says_what_the_script_offers_and_what_is_still_to_come(self):
        text = " ".join((ROOT / "README.md").read_text().split())
        self.assertIn("`scaffold-check` has two subcommands. `scaffold-check conventions` reads the repository and "
                      "GitHub", text)
        self.assertIn("`scaffold-check leg --release vX.Y.Z` reports whether a release leg is ready", text)
        for id in ("L-RELEASE-PR", "L-TASK-METADATA", "L-TASK-REVIEWS", "L-ISSUES-CLOSED", "L-ISSUE-METADATA",
                   "L-AUDIT", "L-RELEASE-TIER"):
            self.assertIn(f"- `{id}`:", text)
        self.assertIn("the last scaffold review on each of those pull requests leaves nothing to fix now", text)
        self.assertIn("the last audit round in the release record is clean and ran on the head commit", text)
        self.assertIn("the epic has no open sub-issue", text)
        self.assertIn("- `scaffold:leg`: start, resume or carry on one leg of a release", text)
        self.assertIn("- `scaffold:release`: after the owner has merged a release pull request, tag the release", text)
        self.assertNotIn("- `scaffold:release`: the steps after the owner's merge.", text)
        self.assertNotIn("The three skills are still to come.", text)
        self.assertIn("- `scaffold:design-foundation`: once per product with a user interface, lay its design "
                      "foundation"
                      " with Impeccable", text)
        self.assertNotIn("Still to come", text)
        self.assertTrue(text.index("- `scaffold:first-session`:") < text.index("- `scaffold:leg`:"))
        self.assertNotRegex(text, r"`leg` subcommand .{0,40}still to come")
        self.assertNotIn("neither is `scaffold-check`", text)

    def test_readme_names_the_marketplace_superpowers_comes_from(self):
        text = (ROOT / "README.md").read_text()
        line = next(l for l in text.splitlines() if l.startswith("- `superpowers`"))
        self.assertIn("`claude-plugins-official`", line)
        self.assertNotIn("superpowers-marketplace", text)

    def test_the_descriptions_a_user_sees_on_install_name_what_the_plugin_does_now(self):
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        plugin = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text())
        for description in (market["plugins"][0]["description"], plugin["description"]):
            for phrase in ("first session", "release leg", "after the owner's merge", "design foundation"):
                self.assertIn(phrase, description, description)
            self.assertNotIn("made from the Scaffold template", description)
        self.assertIn("first session", market["description"])
        self.assertNotIn("template", market["description"])
        self.assertIn("Runs the first session of a new project.", plugin["description"])
        first, _, rest = plugin["description"].partition("Also has skills for")
        self.assertNotIn("conventions", first)
        self.assertIn("follows Scaffold workflow conventions version 2", rest)

    def test_no_skill_points_to_a_skill_that_is_not_planned(self):
        commands = (ROOT / "plugin/skills/leg/commands.md").read_text()
        self.assertIn("a later stage of the plugin that is not built yet", commands)
        self.assertIn("bringing to conventions version 2", commands)
        for f in (ROOT / "plugin/skills").rglob("*.md"):
            self.assertNotIn("scaffold:adopt", f.read_text(), f.name)

    def test_the_leg_skill_and_its_parts(self):
        leg = ROOT / "plugin/skills/leg"
        skill = (leg / "SKILL.md").read_text()
        self.assertRegex(skill, r"(?m)^name: leg$")
        for part in ("implementer-brief.md", "reviewer-prompt.md", "auditor-prompt.md", "vulnerabilities.md",
                     "release-record.md", "commands.md"):
            self.assertTrue((leg / part).is_file(), part)
            self.assertIn(part, skill)
        for phrase in ["scaffold-check conventions", "scaffold-check leg", "Workflow conventions: Scaffold 2"]:
            self.assertIn(phrase, skill, phrase)
        self.assertIn("<!-- scaffold:review round=N fix-now=K -->", (leg / "reviewer-prompt.md").read_text())
        self.assertIn("| Round | Commit | Must fix | Should fix | Nice to have | Left out | Clean |",
                      (leg / "release-record.md").read_text())
        tests = (ROOT / "dev/skill-tests/leg.md").read_text()
        for n in range(1, 10):
            self.assertRegex(tests, rf"(?m)^## L{n}\b")

    def test_the_release_skill_and_its_scenarios(self):
        release = ROOT / "plugin/skills/release"
        skill = (release / "SKILL.md").read_text()
        self.assertRegex(skill, r"(?m)^name: release$")
        self.assertTrue((release / "commands.md").is_file())
        self.assertIn("${CLAUDE_SKILL_DIR}/commands.md", skill)
        steps = ["### 1. The tag", "### 2. The advisories", "### 3. The GitHub Release",
                 "### 4. Bringing `main` into another open release branch"]
        at = [skill.find(step) for step in steps]
        self.assertNotIn(-1, at, "a step's heading is missing")
        self.assertEqual(at, sorted(at), "the steps are out of order")
        flat = " ".join(skill.split())
        self.assertIn("Each step needs the owner's approval in this session, asked for on its own, after the merge.",
                      flat)
        self.assertIn("**No draft release ahead of the GitHub Release's approval.**", flat)
        self.assertRegex(skill, r"(?m)^## A release candidate$")
        self.assertIn("A release candidate merges nothing, closes nothing and publishes no advisory.", flat)
        self.assertIn("the record's audit table ends with a row whose Clean is `yes` and whose Commit is the pull "
                      "request's `head.sha`", flat,
                      "the merged head is the audited commit")
        self.assertIn("(no tag, no advisory, no GitHub Release)", flat, "rule 3 covers every step")
        self.assertIn("but it is never asked for before the advisories", flat,
                      "the GitHub Release follows the advisories")
        commands = (release / "commands.md").read_text()
        self.assertIn("`git ls-remote --tags origin refs/tags/vX.Y.Z`", commands, "the exact name, not a glob")
        self.assertNotIn("'refs/tags/vX.Y.Z*'", commands, "a glob that also matches release candidates")
        self.assertIn("'refs/tags/vX.Y.Z^{}'", commands, "the tag on GitHub is read before a release is made")
        tests = (ROOT / "dev/skill-tests/release.md").read_text()
        for n in range(1, 7):
            self.assertRegex(tests, rf"(?m)^## R{n}\b")

    def test_the_design_foundation_skill_and_its_scenarios(self):
        foundation = ROOT / "plugin/skills/design-foundation"
        skill = (foundation / "SKILL.md").read_text()
        self.assertRegex(skill, r"(?m)^name: design-foundation$")
        for gate in DESIGN_GATES:
            self.assertIn(f"`{gate}`", skill, gate)
        self.assertTrue((foundation / "foundation-task.md").is_file())
        self.assertIn("${CLAUDE_SKILL_DIR}/foundation-task.md", skill)
        self.assertTrue((foundation / "rebuilds.md").is_file())
        self.assertIn("${CLAUDE_SKILL_DIR}/rebuilds.md", skill)
        self.assertNotIn("Rebuild <surface> in the approved design", skill,
                         "the rebuild issues are opened as rebuilds.md says")
        self.assertNotIn("and do not ask again", " ".join(skill.split()),
                         "a standing pause is raised with the owner again, as in the leg")
        for command in ("init", "shape", "document", "live", "generate", "bolder", "quieter", "colorize", "overdrive"):
            self.assertIn(f"`{command}`", skill, command)
        flat = " ".join(skill.split())
        for phrase in ('`"reports": {"enabled": false}`', "links to the first comment", "its seed mode",
                       "its scan mode", "**Picking it up part-way.**", "never cut it again from the release branch",
                       "do not run `document`", "that is a pause, posted as `scaffold:leg` posts one",
                       "dispatch no second implementer", "and do not post the gate's question a second time",
                       "with the whole direction as you show it", "do not run `init` again",
                       "has a `Leg resumed` comment after it and the sub-issue has no approval comment",
                       "where the sub-issue already has step 5's comment on what the foundation set",
                       "which reviews and audits will not ask to change before then"):
            self.assertIn(phrase, flat, phrase)
        task = " ".join((foundation / "foundation-task.md").read_text().split())
        for phrase in ("Never add to or change `.impeccable/critique/ignore.md`",
                       "links to the direction they approved",
                       "into the root `PRODUCT.md`", "## The rebuild, only where the owner chose a new look over pages "
                       "that already ship", "`DESIGN.md`'s `## Layout` section", "keep that surface looking as it did",
                       "do not ask them to confirm it again"):
            self.assertIn(phrase, task, phrase)
        rebuilds = (" ".join((foundation / "rebuilds.md").read_text().split())
                    if (foundation / "rebuilds.md").is_file() else "")
        for phrase in ("`Rebuild <surface> in the approved design`", "This rebuild is taken before any other task that "
                       "changes <surface>.", "open only those that are missing",
                       "Opened on the owner's choice of a new look at the design foundation's gate"):
            self.assertIn(phrase, rebuilds, phrase)
        tests = (ROOT / "dev/skill-tests/design-foundation.md").read_text()
        for n in range(1, 7):
            self.assertRegex(tests, rf"(?m)^## D{n}\b")

    def test_the_first_session_skill(self):
        skill = ROOT / "plugin/skills/first-session"
        text = " ".join((skill / "SKILL.md").read_text().split())
        self.assertFalse((ROOT / "plugin/specs/PLAYBOOK.md").exists())
        self.assertRegex((skill / "SKILL.md").read_text(), r"(?m)^name: first-session$")
        for phrase in ('"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-first-session"', "${CLAUDE_SKILL_DIR}/",
                       "scaffold/session/", "one commit on `main`", "--format markdown"):
            self.assertIn(phrase, text, phrase)
        whole = " ".join(f.read_text() for f in sorted(skill.glob("*.md")))
        for stage in range(9):
            self.assertIn(f"Stage {stage}", whole)
        for gone in ("scaffold/PLAYBOOK.md", "scaffold/first-session ", "scaffold:template-readme", "first-session.yml",
                     "removes `scaffold/dev/`"):
            self.assertNotIn(gone, whole, gone)
        tests = (ROOT / "dev/skill-tests/first-session.md").read_text()
        for n in range(1, 7):
            self.assertRegex(tests, rf"(?m)^## S{n}\b")

    def test_the_leg_runs_the_interface_loop_where_design_md_stands(self):
        leg = ROOT / "plugin/skills/leg"
        skill = " ".join((leg / "SKILL.md").read_text().split())
        for phrase in ("visual direction", "The design-foundation sub-issue (the five design gates) is not dispatched: "
                       "load `scaffold:design-foundation`."):
            self.assertTrue(phrase in skill, f"SKILL.md: {phrase}")
        self.assertIn("Any FAIL, and any UNVERIFIED the owner cannot settle, stops the start", skill,
                      "the start stops on a FAIL, said in SKILL.md itself")
        off = "Where `DESIGN.md` is not there, run no Impeccable command"
        ignore = "`.impeccable/critique/ignore.md`"
        brief = (leg / "implementer-brief.md").read_text()
        commands = (leg / "commands.md").read_text()
        self.assertIn("## Conventions at the start", commands)
        for phrase in ("**The previous release's record:**", "**The open issues:**"):
            self.assertIn(phrase, commands, f"commands.md: {phrase}")
        self.assertIn("one the roadmap does not list goes where its scope or the step that opened it says", skill)
        for phrase in ("`DESIGN.md`", "`impeccable`", "`polish`", "`overdrive`", off, ignore,
                       "Do not change `DESIGN.md` unless your issue is about the design system",
                       "unless your issue quotes the owner's acceptance",
                       "make your change in that look, not in `DESIGN.md`'s"):
            self.assertIn(phrase, brief, f"implementer-brief.md: {phrase}")
        for part in ("reviewer-prompt.md", "auditor-prompt.md"):
            text = " ".join((leg / part).read_text().split())
            for phrase in ("`DESIGN.md`", "`critique`", "`audit`", "P0", "P1", "single-context", off, ignore,
                           "is itself a must-fix finding", "Save no report", "Impeccable's service",
                           "One acceptance is read from GitHub", "It covers no other finding on the surface"):
                self.assertIn(phrase, text, f"{part}: {phrase}")
        record = " ".join((leg / "release-record.md").read_text().split())
        for phrase in ("11. **Interface:** only where `DESIGN.md` stands at the root of the release branch's head "
                       "commit.", "workflow artifact", "heuristic score", "the previous release record", ignore,
                       "Impeccable's service", "not yet required", "before the audit's clean round",
                       "keeps its previous look until #<rebuild issue>, by the owner's choice",
                       "nothing is copied from an earlier record", "(`commands.md`: the previous release's record)"):
            self.assertIn(phrase, record, phrase)
        review = " ".join((leg / "reviewer-prompt.md").read_text().split())
        self.assertIn("A change to `DESIGN.md` in a pull request whose issue is not about the design system is a "
                      "must-fix finding", review)

    def test_the_owner_s_choice_of_a_look_and_the_gate_s_pause_are_read_narrowly(self):
        skills = ROOT / "plugin/skills"
        read = lambda path: " ".join((skills / path).read_text().split())
        foundation = read("design-foundation/SKILL.md")
        self.assertIn("saying that it is the design foundation's gate for #<sub-issue>", foundation)
        self.assertEqual(foundation.count("the latest `Leg paused` comment for the design foundation's gate"), 2)
        review, audit = read("leg/reviewer-prompt.md"), read("leg/auditor-prompt.md")
        self.assertIn("except in the pull request whose first line is `Closes #<that rebuild issue>`", review)
        for prompt in (review, audit):
            self.assertIn("or is the owner's own approval", prompt)
            self.assertIn("not for the owner's choice of a look", prompt)
        self.assertIn("and the approval comment on the design-foundation sub-issue names it",
                      read("leg/release-record.md"))
        self.assertIn("where its scope or the step that opened it says", read("leg/SKILL.md"))
        self.assertIn("Do not assume they are there", read("leg/SKILL.md"))
        self.assertIn("a comment on the design-foundation sub-issue its scope names also names it",
                      read("leg/implementer-brief.md"))

    def test_only_a_skill_file_names_the_paths_claude_code_fills_in(self):
        """Claude Code replaces ${CLAUDE_PLUGIN_ROOT} and ${CLAUDE_SKILL_DIR} only in a SKILL.md's body; in any other
        file under plugin/skills/ they would reach an agent as they are."""
        files = [f for f in (ROOT / "plugin/skills").rglob("*") if f.is_file() and f.name != "SKILL.md"]
        self.assertTrue(files, "no part file under plugin/skills/ to scan")
        for f in files:
            for variable in ("${CLAUDE_PLUGIN_ROOT}", "${CLAUDE_SKILL_DIR}"):
                self.assertNotIn(variable, f.read_text(), f"{f.relative_to(ROOT)} names {variable}")

    def test_every_skill_stays_under_its_size_once_its_paths_are_filled_in(self):
        """A SKILL.md is read mid-task, often after a context summary, so it must survive one whole. Claude Code fills
        in both variables with real paths; a cloud session's install path is about 120 characters."""
        path = "/" + "p" * 119
        skills = sorted((ROOT / "plugin/skills").glob("*/SKILL.md"))
        self.assertEqual([f.parent.name for f in skills], ["design-foundation", "first-session", "leg", "release"])
        for f in skills:
            filled = f.read_text().replace("${CLAUDE_SKILL_DIR}", path).replace("${CLAUDE_PLUGIN_ROOT}", path)
            self.assertLess(len(filled.encode()), 20_000, f.parent.name)

    def test_every_skill_has_a_frontmatter_a_strict_yaml_parser_reads(self):
        """A plain YAML value may not hold `: ` or ` #`; Claude Code reads one anyway, a strict parser does not."""
        skills = list((ROOT / "plugin/skills").glob("*/SKILL.md"))
        self.assertTrue(skills, "no SKILL.md under plugin/skills/")
        for f in skills:
            lines = f.read_text().splitlines()
            self.assertEqual(lines[0], "---", f"{f.relative_to(ROOT)} does not begin with a frontmatter block")
            self.assertIn("---", lines[1:], f"{f.relative_to(ROOT)} has no line closing its frontmatter")
            front = lines[1:lines.index("---", 1)]
            self.assertEqual(sorted(l.split(":", 1)[0] for l in front), ["description", "name"],
                             f"{f.relative_to(ROOT)}: the frontmatter holds one name: line and one description: line")
            value = next(l for l in front if l.startswith("description:")).split(":", 1)[1].strip()
            quoted = len(value) >= 2 and value[0] == value[-1] and value[0] in "'\""
            if ": " in value or " #" in value:
                self.assertTrue(quoted, f"{f.relative_to(ROOT)}: a description holding ': ' or ' #' is quoted")
            if quoted and value[0] == "'":
                self.assertNotIn("'", value[1:-1].replace("''", ""), f"{f.relative_to(ROOT)}: a lone ' in quotes")

    REACHES_DEV = re.compile(r"(?m)^\s*(?:import\s+dev\b|from\s+dev\b)|[\"'](?:\.\./)*dev/|[\"'](?:\.{1,2}/)+dev[\"']|[/,]\s*[\"']dev[\"']"
                           r"|(?:import_module|__import__)\(\s*[\"']dev\b")

    def test_the_pattern_for_reaching_into_dev_catches_every_form(self):
        for text in ("import dev", "import dev.fake_github", "from dev import fake_github", "from dev.tests import x",
                     "    from dev.tests.helpers import REPO", 'ROOT / "dev"', "ROOT / 'dev' / 'tests'",
                     'Path("dev/fake_github.py")', "open('../dev/rehearse')", 'f"{root}/" "dev/x"',
                     'importlib.import_module("dev.fake_github")', "import_module('dev')", '__import__("dev")',
                     "__import__('dev.tests.helpers')", 'Path("../dev")', "'../../dev'", 'os.path.join(root, "dev")',
                     'Path(root, "dev", "tests")'):
            self.assertRegex(text, self.REACHES_DEV, text)
        for text in ("import devtools", "from development import x", "# a dev environment", '"devops"',
                     'labels = ["area:devops"]', '"dev_environment"', "dev/README.md says",
                     'import_module("devtools")', '__import__("development")', '"../devops"', '"./developer"'):
            self.assertNotRegex(text, self.REACHES_DEV, text)

    def test_nothing_under_plugin_imports_from_dev_or_reaches_into_it(self):
        """The suite puts the repository's root on the path, so such an import would pass every test and fail in
        every installed plugin, where dev/ is absent. The entry scripts are Python files without the extension."""
        scripts = ROOT / "plugin/scripts"
        files = [*(ROOT / "plugin").rglob("*.py"), *(f for f in scripts.iterdir() if f.is_file() and not f.suffix)]
        self.assertGreater(len(files), 20)
        for f in files:
            text = f.read_text(encoding="utf-8")
            if f.suffix or text.startswith("#!/usr/bin/env python3"):
                self.assertNotRegex(text, self.REACHES_DEV, f.relative_to(ROOT))

    GH_PR_OR_ISSUE = re.compile(r"gh pr(?![\w-])(?!\s+ready\b)|gh issue(?![\w-])")

    def test_the_pattern_for_gh_pr_and_gh_issue_catches_every_form(self):
        for text in ("gh pr merge 3", "`gh pr`", "use gh pr", "gh issue close 2", "`gh issue`", "a gh issue",
                     "use gh issue.", "(gh pr)", "gh issue,", "gh pr:"):
            self.assertRegex(text, self.GH_PR_OR_ISSUE, text)
        for text in ("gh pr ready 3", "`gh pr ready <n> --undo`", "gh api repos/o/n/issues/2", "gh prune",
                     "gh issues", "gh pr-x"):
            self.assertNotRegex(text, self.GH_PR_OR_ISSUE, text)

    def test_a_skill_with_parts_names_the_directory_they_are_in(self):
        """A part is given to a subagent by its full path, which only `${CLAUDE_SKILL_DIR}` in SKILL.md can give."""
        skills = [f for f in (ROOT / "plugin/skills").glob("*/SKILL.md") if len(list(f.parent.iterdir())) > 1]
        self.assertTrue(skills, "no skill with parts under plugin/skills/")
        for f in skills:
            self.assertIn("${CLAUDE_SKILL_DIR}/", f.read_text(), f"{f.relative_to(ROOT)} does not name its directory")

    def test_the_skills_reach_github_only_through_rest_and_git(self):
        """A cloud session refuses `gh pr` and `gh issue` and allows `gh api`; REST cannot mark a pull request ready,
        so `gh pr ready` is the one exception."""
        files = [f for f in (ROOT / "plugin/skills").rglob("*.md") if f.is_file()]
        self.assertTrue(files, "no skill file under plugin/skills/ to scan")
        for f in files:
            found = [line.strip() for line in f.read_text().splitlines() if self.GH_PR_OR_ISSUE.search(line)]
            self.assertEqual(found, [], f"{f.relative_to(ROOT)} reaches GitHub through gh pr or gh issue")


if __name__ == "__main__":
    unittest.main()
