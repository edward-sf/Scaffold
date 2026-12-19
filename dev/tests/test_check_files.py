import dataclasses
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from dev.tests.helpers import (FIXTURES, LOCK, REPO, commit_on_main, fixture_manifest, make_instance,
                               write_valid_docs)
from firstsession.check_files import Status, check_files
from firstsession.deliverables import DELIVERABLES
from firstsession.git import Git
from firstsession.paths import Paths
from firstsession.render import fill, render_all
from firstsession.state import Lock


class CheckFiles(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); self.p = make_instance(Path(tmp.name))
        self.m = fixture_manifest(); self.lock = LOCK; self.unavailable = {}
        shutil.copy(FIXTURES / "manifest.toml", self.p.manifest)
        render_all(self.m, REPO, self.lock, self.p); write_valid_docs(self.p)
        Git(self.p.root).run("add", "-A")

    def status(self, id): return {r.id: r for r in self.results()}[id].status

    def results(self):
        return check_files(self.p, self.m, REPO, self.lock, self.unavailable, Git(self.p.root).ls_files())

    def test_a_valid_instance_passes_every_file_item(self):
        self.assertEqual([r for r in self.results() if r.status is not Status.PASS], [])
        self.assertEqual([r.id for r in self.results()], [d.id for d in DELIVERABLES if d.group == "files"])

    def test_missing_section_names_it(self):
        path = self.p.root / "docs/PRODUCT.md"
        path.write_text(re.sub(r"(?ms)^## Non-Goals.*?(?=^## |\Z)", "", path.read_text()))
        r = {x.id: x for x in self.results()}["F-PRODUCT"]
        self.assertEqual(r.status, Status.FAIL); self.assertIn("non-goals", r.detail)

    def test_marker_fails_the_file_and_is_located(self):
        (self.p.root / "SECURITY.md").write_text("x\n<!-- scaffold:write documents.md#security-intro -->\n")
        self.assertEqual(self.status("F-SECURITY"), Status.FAIL)
        self.assertIn("SECURITY.md:2", {x.id: x for x in self.results()}["F-MARKERS"].detail)

    def test_a_marker_in_the_projects_own_file_under_scaffold_fails_but_the_session_folder_is_skipped(self):
        marker = "x\n<!-- scaffold:write documents.md#security-intro -->\n"
        (self.p.session / "notes.md").write_text(marker); (self.p.root / "scaffold/notes.md").write_text(marker)
        Git(self.p.root).run("add", "-A")
        detail = {x.id: x for x in self.results()}["F-MARKERS"].detail
        self.assertIn("scaffold/notes.md:2", detail); self.assertNotIn("scaffold/session/", detail)

    def test_write_section_left_empty_fails(self):
        path = self.p.root / "SECURITY.md"
        valid = path.read_text()
        template = (self.p.templates / "SECURITY.md").read_text()
        path.write_text(fill(re.sub(r"(?m)^<!-- scaffold:write .*\n", "", template), self.m, REPO))
        r = {x.id: x for x in self.results()}["F-SECURITY"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("SECURITY.md", r.detail); self.assertIn("## Core Security Invariants in Scope", r.detail)
        head, _, tail = valid.rpartition("Written for the test.")
        path.write_text(head + "### Invariants" + tail)                          # a heading alone is not written text
        r = {x.id: x for x in self.results()}["F-SECURITY"]
        self.assertEqual(r.status, Status.FAIL); self.assertIn("## Core Security Invariants in Scope", r.detail)
        self.assertNotIn('"# Security Policy"', r.detail)

    def test_edited_fixed_text_fails(self):
        path = self.p.root / "CONTRIBUTING.md"; path.write_text(path.read_text().replace("`feat`", "`feature`"))
        self.assertEqual(self.status("F-CONTRIBUTING"), Status.FAIL)

    def test_renaming_the_product_passes_once_the_filled_in_name_is_replaced(self):
        old, new, items = self.m.project.name, "Toolwell", ("F-CONTRIBUTING", "F-SECURITY")
        self.m = dataclasses.replace(self.m, project=dataclasses.replace(self.m.project, name=new))
        self.assertEqual(render_all(self.m, REPO, self.lock, self.p).count("CONTRIBUTING.md"), 0)   # installed once
        self.assertEqual([self.status(i) for i in items], [Status.FAIL, Status.FAIL])
        for rel in ("CONTRIBUTING.md", "SECURITY.md"):
            path = self.p.root / rel; path.write_text(path.read_text().replace(old, new))
        self.assertEqual([self.status(i) for i in items], [Status.PASS, Status.PASS])

    def test_each_remaining_item_fails_on_what_it_checks(self):
        def write(rel, text): (self.p.root / rel).write_text(text)
        def append(rel, text): write(rel, (self.p.root / rel).read_text() + text)
        def remove(rel): (self.p.root / rel).unlink()
        def edit_fixed(rel):
            write(rel, (self.p.root / rel).read_text().replace("## Type of Change", "## Kind of Change"))
        cases = [
            ("F-CLAUDE", "CLAUDE.md", lambda: write("CLAUDE.md", "Read AGENTS.md first.\n"),
             "no line that is exactly @AGENTS.md"),
            ("F-CLAUDE", "CLAUDE.md", lambda: remove("CLAUDE.md"), "CLAUDE.md is missing"),
            ("F-COPILOT", ".github/copilot-instructions.md",
             lambda: write(".github/copilot-instructions.md", "Follow the guide.\n\nBe careful.\n\nTest everything.\n"),
             "does not mention AGENTS.md"),
            ("F-COPILOT", ".github/copilot-instructions.md",
             lambda: write(".github/copilot-instructions.md", "See AGENTS.md.\n"), "fewer than three non-blank lines"),
            ("F-CODEOWNERS", ".github/CODEOWNERS", lambda: append(".github/CODEOWNERS", "/docs/ @someone\n"),
             "is not what the tool renders"),
            ("F-ISSUE-TEMPLATES", ".github/ISSUE_TEMPLATE/config.yml",
             lambda: append(".github/ISSUE_TEMPLATE/config.yml", "# edited\n"),
             "config.yml is not what the tool renders"),
            ("F-ISSUE-TEMPLATES", ".github/ISSUE_TEMPLATE/feature_request.yml",
             lambda: append(".github/ISSUE_TEMPLATE/feature_request.yml", "# edited\n"),
             "feature_request.yml was changed on this branch; remove it and run render again"),
            ("F-PR-TEMPLATE", ".github/PULL_REQUEST_TEMPLATE.md",
             lambda: edit_fixed(".github/PULL_REQUEST_TEMPLATE.md"),
             "the template's fixed text was changed or moved"),
            ("F-SECRET-SCAN", ".github/workflows/secret-scan.yml",
             lambda: append(".github/workflows/secret-scan.yml", "# edit\n"),
             "secret-scan.yml was changed on this branch; remove it and run render again"),
            ("F-DEPENDABOT", ".github/dependabot.yml", lambda: append(".github/dependabot.yml", "# edit\n"),
             "dependabot.yml was changed on this branch; remove it and run render again"),
            ("F-HYGIENE", ".gitattributes", lambda: remove(".gitattributes"), "missing: .gitattributes"),
        ]
        for id, rel, change, detail in cases:
            with self.subTest(id=id, detail=detail):
                path = self.p.root / rel; before = path.read_bytes()
                self.assertEqual(self.status(id), Status.PASS)
                change()
                r = {x.id: x for x in self.results()}[id]
                self.assertEqual(r.status, Status.FAIL); self.assertIn(detail, r.detail)
                path.write_bytes(before)

    def test_a_modified_lifecycle_file_fails(self):
        with (self.p.root / ".github/workflows/pr-conventions.yml").open("a") as f: f.write("# edit\n")
        r = {x.id: x for x in self.results()}["F-PR-CONVENTIONS"]
        self.assertEqual(r.status, Status.FAIL)
        self.assertEqual(".github/workflows/pr-conventions.yml differs from the plugin's copy; run render", r.detail)

    def test_paths(self):
        for bad in ["src/main.py", ".github/workflows/ci.yml", ".github/workflows/first-session.yml", "Makefile",
                    "package.json"]:
            with self.subTest(bad):
                r = [x for x in check_files(self.p, self.m, REPO, self.lock, {}, Git(self.p.root).ls_files() + [bad])
                     if x.id == "F-PATHS"][0]
                self.assertEqual(r.status, Status.FAIL); self.assertIn(bad, r.detail)
        ok = check_files(self.p, self.m, REPO, self.lock, {},
                         Git(self.p.root).ls_files() + ["docs/img/arch.png", "LICENSE.txt"])
        self.assertEqual([x for x in ok if x.id == "F-PATHS"][0].status, Status.PASS)

    def test_the_template_fixture_is_within_the_allowed_paths(self):
        """What a repository made from the template holds is within the paths a project may hold."""
        fixture = Path(__file__).resolve().parent / "fixtures/template"
        root = Path(tempfile.mkdtemp()); self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        shutil.copytree(fixture, root, dirs_exist_ok=True)
        for args in (("init", "-q", "-b", "main"), ("add", "-A"),
                     ("-c", "user.name=T", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                      "commit", "-qm", "Initial commit")):
            subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)
        tracked = sorted(str(f.relative_to(fixture)) for f in fixture.rglob("*") if f.is_file())
        self.assertEqual(len(tracked), 11)
        r = [x for x in check_files(Paths(root), None, REPO, Lock(), {}, tracked) if x.id == "F-PATHS"][0]
        self.assertEqual(r.status, Status.PASS, r.detail)

    def test_license_may_be_absent_for_a_proprietary_project(self):
        (self.p.root / "LICENSE").unlink(); self.assertEqual(self.status("F-LICENSE"), Status.FAIL)
        self.m = dataclasses.replace(self.m, project=dataclasses.replace(self.m.project, license="proprietary"))
        self.assertEqual(self.status("F-LICENSE"), Status.PASS)

    def test_adr_rules(self):
        adr = self.p.root / "docs/adr/0001-stack.md"; original = adr.read_text()
        adr.write_text(original.replace("Status", "State")); self.assertEqual(self.status("F-ADR"), Status.FAIL)
        adr.write_text(re.sub(r"(?m)^\|.*https?://.*\|\n", "", original, count=1))
        self.assertEqual(self.status("F-ADR"), Status.FAIL)
        adr.write_text(original); (self.p.root / "docs/adr/0001-other.md").write_text(original)
        self.assertEqual(self.status("F-ADR"), Status.FAIL)

    def test_roadmap_must_match_and_issues_must_exist(self):
        (self.p.root / "docs/ROADMAP.md").write_text("stale"); self.assertEqual(self.status("F-ROADMAP"), Status.FAIL)
        self.lock = Lock()
        render_all(self.m, REPO, self.lock, self.p)
        self.assertEqual(self.status("F-ROADMAP"), Status.FAIL)

    def test_codeql_when_code_scanning_is_unavailable(self):
        self.unavailable = {"F-CODEQL": "Code Security must be enabled"}
        self.assertEqual(self.status("F-CODEQL"), Status.FAIL)
        (self.p.root / ".github/workflows/codeql.yml").unlink()
        r = {x.id: x for x in self.results()}["F-CODEQL"]
        self.assertEqual((r.status, r.detail), (Status.NOT_AVAILABLE, "Code Security must be enabled"))

    def test_no_manifest_yet(self):
        self.m = None; self.assertEqual(self.status("F-ROADMAP"), Status.FAIL)

    def test_banner_alone_is_not_an_agent_guide(self):
        skeleton = Path(__file__).resolve().parents[2] / "plugin/templates/project/AGENTS.md"
        (self.p.root / "AGENTS.md").write_text(skeleton.read_text())
        self.assertEqual(self.status("F-AGENTS"), Status.FAIL)


    def test_agents_states_the_conventions_and_the_tiers(self):
        agents = self.p.root / "AGENTS.md"; text = agents.read_text()
        for line in ("Workflow conventions: Scaffold 2\n",
                     "- **Task tier:** `PR Conventions`, `Secret scan`\n",
                     "- **Release tier:** `PR Conventions`, `Secret scan`\n"):
            with self.subTest(line):
                agents.write_text(text.replace(line, ""))
                self.assertEqual(self.status("F-AGENTS"), Status.FAIL)
        agents.write_text(text.replace(", `Secret scan`\n", "\n", 1))        # the task tier no longer names it
        self.assertIn("the task tier does not name `Secret scan`", {x.id: x for x in self.results()}["F-AGENTS"].detail)

    def detail_after(self, old, new):
        agents = self.p.root / "AGENTS.md"
        text = agents.read_text()
        self.assertIn(old, text)
        agents.write_text(text.replace(old, new))
        return {x.id: x for x in self.results()}["F-AGENTS"]

    def test_a_tier_line_has_one_exact_form(self):
        line = "- **Release tier:** `PR Conventions`, `Secret scan`"
        r = self.detail_after(line, line + "; `Test`")
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn(f'the release tier line is malformed: "{line}; `Test`"', r.detail)
        self.assertIn("one list of backticked names after the label, with nothing else on the line", r.detail)
        self.assertIn("any explanation in a separate paragraph below the two tier lines", r.detail)
        self.assertEqual(self.detail_after(line + "; `Test`", line + " and `Test`").status, Status.PASS)

    def test_there_is_exactly_one_of_each_conventions_line(self):
        task = "- **Task tier:** `PR Conventions`, `Secret scan`\n"
        self.assertIn("2 task tier lines", self.detail_after(task, task + task).detail)
        agents = self.p.root / "AGENTS.md"
        agents.write_text(agents.read_text().replace(task + task, task))
        line = "Workflow conventions: Scaffold 2\n"
        r = self.detail_after(line, "Workflow conventions: Scaffold 1\n" + line)
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn("2 lines", r.detail)


    def test_conventions_lines_are_read_with_the_one_fence_parser(self):
        agents = self.p.root / "AGENTS.md"; text = agents.read_text()
        lines = "Workflow conventions: Scaffold 2\n\n- **Task tier:** `PR Conventions`, `Secret scan`\n" \
                "- **Release tier:** `PR Conventions`, `Secret scan`\n"
        self.assertIn(lines, text)
        agents.write_text(text.replace(lines, "```x``` rest\n\n" + lines))        # not a fence: its info has a backtick
        self.assertEqual(self.status("F-AGENTS"), Status.PASS)
        agents.write_text(text.replace(lines, "```\n```not a close\n" + lines + "```\n"))   # still fenced at the lines
        self.assertEqual(self.status("F-AGENTS"), Status.FAIL)
        agents.write_text(text.replace(lines, "```\n" + lines + "```\n"))
        self.assertEqual(self.status("F-AGENTS"), Status.FAIL)


SHALLOW = ("this branch shares no history with main, or this clone is shallow and lacks the commits they share; git "
           "rev-parse --is-shallow-repository tells which: where it prints true, run git fetch --unshallow origin "
           "first, and where it prints false, cut the session's branch from main")
SCAN = ".github/workflows/secret-scan.yml"
LIFECYCLE = ".github/workflows/pr-conventions.yml"


class LifecycleAndBaselineFiles(unittest.TestCase):
    """The plugin's files are compared with its own copy; the project's are left alone and checked for what the
    plugin needs. The repository has `main` with the fixture's files, and the session's branch checked out."""

    def setUp(self, template=True):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        self.p = make_instance(Path(tmp.name), template=template)
        self.m = fixture_manifest(); self.unavailable = {}
        shutil.copy(FIXTURES / "manifest.toml", self.p.manifest)

    def render(self):
        render_all(self.m, REPO, LOCK, self.p); write_valid_docs(self.p); Git(self.p.root).run("add", "-A")

    def result(self, id):
        return {r.id: r for r in check_files(self.p, self.m, REPO, LOCK, self.unavailable,
                                             Git(self.p.root).ls_files())}[id]

    def status(self, id): return self.result(id).status
    def detail(self, id): return self.result(id).detail
    def switch(self, branch): Git(self.p.root).run("switch", "-q", branch)
    def commit_on_main(self, *rels, merge=False): commit_on_main(self.p, *rels, merge=merge)
    def path(self, rel): return self.p.root / rel

    def test_a_baseline_file_unlike_the_plugin_s_copy_is_left_alone_and_passes(self):
        scan = self.path(SCAN)
        scan.write_text(scan.read_text().replace("# v7.0.1", "# v8.0.0")); self.commit_on_main(SCAN, merge=True)
        self.render()
        self.assertIn("# v8.0.0", scan.read_text())
        self.assertEqual(self.status("F-SECRET-SCAN"), Status.PASS)

    def test_a_baseline_file_changed_on_the_session_s_branch_fails(self):
        self.render(); self.switch("docs/first-session")
        scan = self.path(SCAN)
        scan.write_text(scan.read_text() + "\n# weakened\n")
        self.assertIn("was changed on this branch; remove it and run render again", self.detail("F-SECRET-SCAN"))

    def test_the_remedy_works_where_main_has_moved_since_the_branch_was_cut(self):
        self.render(); scan = self.path(SCAN); before = scan.read_bytes()
        scan.write_text(before.decode().replace("# v7.0.1", "# v8.0.0")); self.commit_on_main(SCAN)
        scan.write_text(before.decode() + "\n# weakened\n")
        self.assertIn("remove it and run render again", self.detail("F-SECRET-SCAN"))
        scan.unlink(); render_all(self.m, REPO, LOCK, self.p)
        self.assertEqual(scan.read_bytes(), before)
        self.assertEqual(self.status("F-SECRET-SCAN"), Status.PASS)

    def test_an_install_once_file_is_judged_against_where_the_branch_started(self):
        template = ".github/PULL_REQUEST_TEMPLATE.md"
        self.path(template).write_text("## What changed\n"); self.commit_on_main(template)    # main only, after the cut
        render_all(self.m, REPO, LOCK, self.p)
        self.assertEqual(self.path(template).read_text(), "## What changed\n")       # not the branch's start: kept

    def test_a_baseline_file_deleted_on_the_session_s_branch_fails_and_render_restores_the_branch_s_bytes(self):
        self.render(); scan = self.path(SCAN); held = scan.read_bytes()
        scan.unlink()
        self.assertIn("was changed on this branch; remove it and run render again", self.detail("F-SECRET-SCAN"))
        render_all(self.m, REPO, LOCK, self.p)
        self.assertEqual(scan.read_bytes(), held)
        self.assertEqual(self.status("F-SECRET-SCAN"), Status.PASS)

    def test_render_restores_a_deleted_baseline_file_from_where_the_branch_started_not_from_the_plugin(self):
        scan = self.path(SCAN)
        scan.write_text(scan.read_text().replace("# v7.0.1", "# v8.0.0")); self.commit_on_main(SCAN, merge=True)
        self.render(); scan.unlink()
        render_all(self.m, REPO, LOCK, self.p)
        self.assertIn("# v8.0.0", scan.read_text())
        self.assertEqual(self.status("F-SECRET-SCAN"), Status.PASS)

    def test_a_baseline_file_that_changes_on_main_after_the_branch_was_cut_still_passes(self):
        self.render(); scan = self.path(SCAN); before = scan.read_bytes()
        scan.write_text(before.decode().replace("# v7.0.1", "# v8.0.0"))
        self.commit_on_main(SCAN)   # a bump reaches main
        scan.write_bytes(before)
        self.assertEqual(self.status("F-SECRET-SCAN"), Status.PASS)
        self.assertEqual(self.status("F-HYGIENE"), Status.PASS)
        scan.write_text(before.decode() + "\n# weakened\n")
        self.assertIn("was changed on this branch", self.detail("F-SECRET-SCAN"))

    def own_workflow(self, rel=".github/workflows/ci.yml") -> Path:
        """The owner's own workflow: on `main`, and so in the branch where the session's branch started."""
        path = self.path(rel); path.write_text("name: ci\non: push\njobs: {}\n")
        self.commit_on_main(rel, merge=True); self.render()
        return path

    def test_a_workflow_the_project_already_had_must_be_unchanged_on_the_branch(self):
        ci = self.own_workflow(); before = ci.read_bytes()
        self.assertEqual((self.status("F-PATHS"), self.detail("F-PATHS")), (Status.PASS, ""))
        ci.write_bytes(before + b"# made to pass\n")
        r = self.result("F-PATHS")
        self.assertEqual(r.status, Status.FAIL)
        self.assertIn(".github/workflows/ci.yml was in the project where this branch started and is not as it was "
                      "there", r.detail)
        self.assertIn("restore it with: git checkout ", r.detail)
        self.assertNotIn("outside the allowed paths", r.detail)

    def test_a_workflow_the_project_already_had_that_the_branch_deleted_is_named(self):
        ci = self.own_workflow(); ci.unlink(); Git(self.p.root).run("add", "-A")
        r = self.result("F-PATHS")
        self.assertEqual(r.status, Status.FAIL); self.assertIn(".github/workflows/ci.yml", r.detail)

    def test_the_restore_command_the_item_gives_works(self):
        ci = self.own_workflow(); before = ci.read_bytes(); ci.write_bytes(b"changed\n")
        self.path(".github/workflows/lint.yml").write_text("x\n"); self.commit_on_main(".github/workflows/lint.yml",
                                                                                         merge=True)
        self.path(".github/workflows/lint.yml").unlink(); Git(self.p.root).run("add", "-A")
        detail = self.detail("F-PATHS")
        command = detail.partition("with: ")[2]
        self.assertTrue(command.startswith("git checkout "), detail)
        done = subprocess.run(command, shell=True, cwd=self.p.root, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(ci.read_bytes(), before); Git(self.p.root).run("add", "-A")
        self.assertEqual((self.status("F-PATHS"), self.detail("F-PATHS")), (Status.PASS, ""))

    def test_the_workflows_the_plugin_owns_keep_their_own_items_and_are_not_judged_twice_by_the_path_check(self):
        self.render()
        self.path(SCAN).write_text("# weakened\n"); self.path(".github/workflows/codeql.yml").unlink()
        with (self.p.root / LIFECYCLE).open("a") as f: f.write("# edit\n")
        Git(self.p.root).run("add", "-A")
        self.assertEqual((self.status("F-PATHS"), self.detail("F-PATHS")), (Status.PASS, ""))
        self.assertEqual(self.status("F-SECRET-SCAN"), Status.FAIL)
        self.assertEqual(self.status("F-PR-CONVENTIONS"), Status.FAIL)

    def test_a_workflow_the_project_had_is_unverified_where_the_start_cannot_be_read(self):
        self.own_workflow()
        git = Git(self.p.root)
        git.run("checkout", "-q", "--orphan", "other"); git.run("commit", "-q", "-m", "unrelated", "--allow-empty")
        r = self.result("F-PATHS")
        self.assertEqual(r.status, Status.UNVERIFIED); self.assertIn("shares no history with main", r.detail)

    def test_without_a_merge_base_the_default_branch_is_unreadable(self):
        self.render()
        git = Git(self.p.root)
        git.run("checkout", "-q", "--orphan", "other"); git.run("commit", "-q", "-m", "unrelated", "--allow-empty")
        self.assertEqual(self.status("F-SECRET-SCAN"), Status.UNVERIFIED)
        self.assertIn(SHALLOW, self.detail("F-SECRET-SCAN"))
        self.assertNotIn("git fetch origin", self.detail("F-SECRET-SCAN"))
        self.assertIn("this branch shares no history with main", self.detail("F-HYGIENE"))

    def test_a_missing_baseline_file_is_installed_from_the_plugin_s_copy(self):
        self.setUp(template=False)
        self.render()
        self.assertEqual(self.path(".github/dependabot.yml").read_bytes(),
                         (self.p.templates / "baseline/.github/dependabot.yml").read_bytes())
        self.assertEqual(self.status("F-DEPENDABOT"), Status.PASS)
        self.assertEqual(self.status("F-SECRET-SCAN"), Status.PASS)

    def test_a_baseline_file_not_on_main_must_equal_the_plugin_s_copy(self):
        self.setUp(template=False); self.render()
        self.assertEqual(self.status("F-DEPENDABOT"), Status.PASS)
        dependabot = self.path(".github/dependabot.yml"); dependabot.write_text(dependabot.read_text() + "# mine\n")
        self.assertIn("differs from the plugin's copy; remove it and run render again", self.detail("F-DEPENDABOT"))
        dependabot.unlink()
        self.assertIn(".github/dependabot.yml is missing; run render", self.detail("F-DEPENDABOT"))

    def test_render_replaces_a_general_pr_conventions_with_the_plugin_s(self):
        self.assertNotEqual(self.path(LIFECYCLE).read_bytes(),
                            (self.p.templates / "lifecycle" / LIFECYCLE).read_bytes())
        self.assertEqual(self.status("F-PR-CONVENTIONS"), Status.FAIL)
        self.render()
        self.assertEqual(self.path(LIFECYCLE).read_bytes(), (self.p.templates / "lifecycle" / LIFECYCLE).read_bytes())
        self.assertEqual(self.status("F-PR-CONVENTIONS"), Status.PASS)

    def test_a_hygiene_file_may_gain_lines_but_not_lose_them(self):
        self.render()
        ignore = self.path(".gitignore"); before = ignore.read_text()
        ignore.write_text(before + "build/\n")
        self.assertEqual(self.status("F-HYGIENE"), Status.PASS)
        lines = before.splitlines(keepends=True)
        ignore.write_text("".join(lines[:1] + lines[2:]))
        self.assertIn(".gitignore lost lines it had where this branch started", self.detail("F-HYGIENE"))
        ignore.write_text("".join(reversed(lines)))                    # the lines are there, but not in order
        self.assertEqual(self.status("F-HYGIENE"), Status.FAIL)

    def test_a_hygiene_file_not_on_main_is_compared_with_the_plugin_s_copy(self):
        self.setUp(template=False); self.render()
        self.assertEqual(self.status("F-HYGIENE"), Status.PASS)
        editorconfig = self.path(".editorconfig"); lines = editorconfig.read_text().splitlines(keepends=True)
        editorconfig.write_text("".join(lines[1:]))
        self.assertIn(".editorconfig lost lines it had in the plugin's copy", self.detail("F-HYGIENE"))

    def test_render_replaces_a_pull_request_template_that_was_on_main_once(self):
        template = ".github/PULL_REQUEST_TEMPLATE.md"
        self.path(template).write_text("## What changed\n"); self.commit_on_main(template, merge=True)
        self.render()
        self.assertNotEqual(self.path(template).read_text(), "## What changed\n")
        self.assertEqual(self.path(template).read_bytes().count(b"scaffold:write"), 0)   # write_valid_docs completed it
        self.path(template).write_text("The agent's text.\n")
        render_all(self.m, REPO, LOCK, self.p)
        self.assertEqual(self.path(template).read_text(), "The agent's text.\n")

    def test_render_keeps_a_template_that_is_not_on_main(self):
        template = ".github/PULL_REQUEST_TEMPLATE.md"
        self.path(template).parent.mkdir(parents=True, exist_ok=True); self.path(template).write_text("Mine.\n")
        render_all(self.m, REPO, LOCK, self.p)
        self.assertEqual(self.path(template).read_text(), "Mine.\n")

    def test_without_the_default_branch_the_baseline_items_are_unverified(self):
        self.render(); self.assertEqual(self.status("F-SECRET-SCAN"), Status.PASS)
        Git(self.p.root).run("branch", "-q", "-D", "main")
        for id in ("F-SECRET-SCAN", "F-CODEQL", "F-DEPENDABOT", "F-HYGIENE", "F-ISSUE-TEMPLATES"):
            with self.subTest(id):
                self.assertEqual(self.status(id), Status.UNVERIFIED)
                self.assertIn("could not read main; run git fetch origin and check again", self.detail(id))
        self.assertEqual(self.status("F-PR-CONVENTIONS"), Status.PASS)       # the plugin's own file needs no branch

    def test_codeql_is_not_installed_where_code_scanning_is_not_available(self):
        from firstsession.state import save_unavailable
        self.setUp(template=False); save_unavailable(self.p, {"F-CODEQL": "Code Security must be enabled"})
        self.unavailable = {"F-CODEQL": "Code Security must be enabled"}
        self.render()
        self.assertFalse(self.path(".github/workflows/codeql.yml").exists())
        self.assertEqual(self.status("F-CODEQL"), Status.NOT_AVAILABLE)
        self.assertTrue(self.path(".github/workflows/secret-scan.yml").exists())


if __name__ == "__main__":
    unittest.main()
