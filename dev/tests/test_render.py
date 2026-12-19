import contextlib
import dataclasses
import io
import shutil
import tempfile
import unittest
from pathlib import Path

from firstsession.git import Git
from dev.tests.helpers import FIXTURES, LOCK, REPO, commit_on_main, fixture_manifest, make_instance
from firstsession.cli import main
from firstsession.manifest import Area
from firstsession.render import (BASELINE, DERIVED, HYGIENE, INSTALL_ONCE, LIFECYCLE, TemplateError, fill, render_all,
                                 roadmap)
from firstsession.state import Lock, RepoIdentity, save_lock


class TemplateFolders(unittest.TestCase):
    T = Path(__file__).resolve().parents[2] / "plugin/templates"

    def test_the_constants_name_the_files_the_two_folders_hold(self):
        self.assertEqual(LIFECYCLE, (".github/workflows/pr-conventions.yml",))
        self.assertEqual(BASELINE, (".github/workflows/secret-scan.yml", ".github/workflows/codeql.yml",
                                    ".github/dependabot.yml", ".github/ISSUE_TEMPLATE/feature_request.yml",
                                    ".editorconfig", ".gitattributes", ".gitignore"))
        self.assertEqual(HYGIENE, (".editorconfig", ".gitattributes", ".gitignore"))
        held = lambda folder: sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file())
        self.assertEqual(held(self.T / "lifecycle"), sorted(LIFECYCLE))
        self.assertEqual(held(self.T / "baseline"), sorted(BASELINE))

    def test_the_lifecycle_copy_checks_the_base_branch_and_knows_nothing_of_a_template_repository(self):
        """The plugin's copy is the release-conventions form: title, head branch and base branch. This repository's own
        pr-conventions.yml is the general form and is not the source of it."""
        copy = (self.T / "lifecycle/.github/workflows/pr-conventions.yml").read_text()
        self.assertNotIn("IS_TEMPLATE", copy); self.assertNotIn("template itself", copy)
        for step in ("Validate PR title", "Validate head branch naming convention", "Validate base branch"):
            self.assertIn(f"- name: {step}", copy)
        self.assertIn("r\"|release/v\\d+\\.\\d+\\.\\d+\"", copy)

    def test_the_old_digests_are_gone(self):
        self.assertEqual(list(self.T.glob("*.sha256")), [])
        self.assertFalse((self.T.parent / "scripts/scaffoldcheck/data").exists())


class Render(unittest.TestCase):
    def test_roadmap_matches_the_golden_file(self):
        self.assertEqual(roadmap(fixture_manifest(), REPO, LOCK), (FIXTURES / "roadmap.golden.md").read_text())

    def test_codeowners_names_the_maintainer_not_the_owner(self):
        org = RepoIdentity("octo-org", "demo", False, "main")
        text = fill((Path(__file__).resolve().parents[2] / "plugin/templates/CODEOWNERS").read_text(),
                    fixture_manifest(), org)
        self.assertIn("* @octo-maintainer", text)
        self.assertNotIn("octo-org", text)

    def test_preview_has_no_issue_references(self):
        text = roadmap(fixture_manifest(), REPO, Lock())
        self.assertNotRegex(text, r"#\d")
        self.assertNotIn("https://github.com/octo/demo", text)
        self.assertIn('M1["v0.1.0\\nFoundation"]', text); self.assertIn("- Reserve a tool\n", text)

    def test_three_phases_chain(self):
        m = fixture_manifest()
        mid = dataclasses.replace(m.phases[1], version="v0.2.0", name="Returns",
                                  issues=(dataclasses.replace(m.phases[1].issues[0], key="returns",
                                                              title="Return a tool"),))
        text = roadmap(dataclasses.replace(m, phases=(m.phases[0], mid, m.phases[1])), REPO, Lock())
        self.assertIn('    M2 --> M3["v1.0.0\\nRelease"]', text); self.assertIn("**3 vertical phases**", text)

    def test_special_characters_are_kept(self):
        m = fixture_manifest(); title = 'Reserve a `tool` "now" | é'
        issue = dataclasses.replace(m.phases[0].issues[1], title=title)
        m = dataclasses.replace(m, phases=(dataclasses.replace(m.phases[0], issues=(m.phases[0].issues[0], issue)),
                                           m.phases[1]))
        self.assertIn(f"— {title}\n", roadmap(m, REPO, LOCK))

    def test_chart_labels_escape_quotes_and_entities(self):
        m = fixture_manifest(); name = 'The "core" loop #amp;'
        m = dataclasses.replace(m, phases=(dataclasses.replace(m.phases[0], name=name), m.phases[1]))
        text = roadmap(m, REPO, LOCK)
        self.assertIn('M1["v0.1.0 (#1)\\nThe #quot;core#quot; loop #35;amp;"]', text)
        self.assertIn(f"## Phase 1 — `v0.1.0`: {name} ([#1]", text)

    def test_bug_report_description_takes_any_project_name(self):
        m = fixture_manifest(); name = "Lendwell: tools #2"
        m = dataclasses.replace(m, project=dataclasses.replace(m.project, name=name))
        template = Path(__file__).resolve().parents[2] / "plugin/templates/ISSUE_TEMPLATE/bug_report.yml"
        text = fill(template.read_text(), m, REPO)
        self.assertIn(f"\ndescription: >-\n  Report a bug in {name}\nlabels:", text)

    def test_render_all(self):
        m = fixture_manifest(); m = dataclasses.replace(m, areas=(*m.areas, Area("cafe", "Café ☕ and 🔧 repairs")))
        with tempfile.TemporaryDirectory() as d:
            p = make_instance(Path(d)); written = render_all(m, REPO, LOCK, p)
            # The baseline files are on main, so none is written.
            self.assertEqual(sorted(written), sorted([*DERIVED, *LIFECYCLE, *INSTALL_ONCE]))
            self.assertEqual((p.root / ".github/CODEOWNERS").read_text().splitlines()[-1], "* @octo-maintainer")
            bug_report = (p.root / ".github/ISSUE_TEMPLATE/bug_report.yml").read_text(encoding="utf-8")
            self.assertIn('        - "booking: Catalogue, reservations and returns"', bug_report)
            self.assertIn('        - "cafe: Café ☕ and 🔧 repairs"', bug_report)
            self.assertIn("https://github.com/octo/demo/security/advisories/new",
                          (p.root / ".github/ISSUE_TEMPLATE/config.yml").read_text())
            self.assertIn("Lendwell", (p.root / "CONTRIBUTING.md").read_text())
            self.assertNotIn("{{", (p.root / "SECURITY.md").read_text())

    def test_install_once_keeps_the_agents_work(self):
        with tempfile.TemporaryDirectory() as d:
            p = make_instance(Path(d)); render_all(fixture_manifest(), REPO, LOCK, p)
            (p.root / "CONTRIBUTING.md").write_text("edited"); (p.root / ".github/CODEOWNERS").write_text("edited")
            written = render_all(fixture_manifest(), REPO, LOCK, p)
            self.assertEqual((p.root / "CONTRIBUTING.md").read_text(), "edited")
            self.assertNotIn("CONTRIBUTING.md", written)
            self.assertNotEqual((p.root / ".github/CODEOWNERS").read_text(), "edited")

    def test_unknown_token_is_an_error(self):
        with self.assertRaisesRegex(TemplateError, "nope"): fill("x {{nope}} y", fixture_manifest(), REPO)


SHALLOW = ("this branch shares no history with main, or this clone is shallow and lacks the commits they share; git "
           "rev-parse --is-shallow-repository tells which: where it prints true, run git fetch --unshallow origin "
           "first, and where it prints false, cut the session's branch from main")


class RenderCommand(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.p = make_instance(Path(self.tmp.name))
        self.out, self.err = io.StringIO(), io.StringIO()
        self.quiet = contextlib.ExitStack()
        self.quiet.enter_context(contextlib.redirect_stdout(self.out))
        self.quiet.enter_context(contextlib.redirect_stderr(self.err))
    def tearDown(self): self.quiet.close(); self.tmp.cleanup()

    def render(self) -> list[str]:
        self.out.seek(0); self.out.truncate()
        self.assertEqual(main(["render"], paths=self.p), 0)
        return self.out.getvalue().splitlines()

    def test_prints_written_paths_then_keeps_the_install_once_files(self):
        shutil.copy(FIXTURES / "manifest.toml", self.p.manifest)
        replaced = "Replaced: .github/workflows/pr-conventions.yml (the earlier text is in this branch's history)"
        self.assertEqual(self.render(), [*DERIVED, *LIFECYCLE, *INSTALL_ONCE, replaced,
                                         *(f"kept  {dest}" for dest in BASELINE)])
        self.assertEqual(self.render(), [*DERIVED, *LIFECYCLE, *(f"kept  {dest}" for dest in INSTALL_ONCE),
                                         *(f"kept  {dest}" for dest in BASELINE)])

    def test_says_which_of_the_repository_s_own_files_it_replaced_the_first_time_only(self):
        shutil.copy(FIXTURES / "manifest.toml", self.p.manifest)
        lifecycle = self.p.root / LIFECYCLE[0]
        self.assertNotEqual(lifecycle.read_bytes(), (self.p.templates / "lifecycle" / LIFECYCLE[0]).read_bytes())
        own = (".github/CODEOWNERS", ".github/PULL_REQUEST_TEMPLATE.md")
        for rel in own:
            (self.p.root / rel).write_text("The repository's own.\n")
        commit_on_main(self.p, *own, merge=True)                   # on main where the session's branch started
        (self.p.root / ".github/ISSUE_TEMPLATE/config.yml").write_text("Written on this branch.\n")
        printed = self.render()
        self.assertEqual([line for line in printed if line.startswith("Replaced: ")],
                         [f"Replaced: {rel} (the earlier text is in this branch's history)" for rel in (own[0], LIFECYCLE[0], own[1])])
        self.assertNotEqual((self.p.root / ".github/CODEOWNERS").read_text(), "The repository's own.\n")
        self.assertEqual([line for line in self.render() if line.startswith("Replaced: ")], [])

    def test_the_baseline_files_are_written_where_the_working_tree_has_none(self):
        shutil.copy(FIXTURES / "manifest.toml", self.p.manifest)
        (self.p.root / ".github/dependabot.yml").unlink()
        self.assertEqual(self.render(), [*DERIVED, *LIFECYCLE, *INSTALL_ONCE, ".github/dependabot.yml",
                                         "Replaced: .github/workflows/pr-conventions.yml (the earlier text is in this branch's history)",
                                         *(f"kept  {dest}" for dest in BASELINE if dest != ".github/dependabot.yml")])
        self.assertEqual((self.p.root / ".github/dependabot.yml").read_bytes(),
                         (FIXTURES / "template/.github/dependabot.yml").read_bytes())      # the branch's start has it

    def test_a_missing_baseline_file_is_left_missing_where_the_branch_s_start_cannot_be_read(self):
        shutil.copy(FIXTURES / "manifest.toml", self.p.manifest)
        git = Git(self.p.root); dependabot = self.p.root / ".github/dependabot.yml"
        dependabot.unlink(); (self.p.root / ".gitignore").unlink()
        git.run("checkout", "-q", "--orphan", "other"); git.run("commit", "-q", "-m", "unrelated", "--allow-empty")
        self.render()                                                                  # main and HEAD share no history
        self.assertFalse(dependabot.exists()); self.assertFalse((self.p.root / ".gitignore").exists())
        self.assertIn(SHALLOW, self.err.getvalue())
        self.assertIn("render cannot tell which of the files it replaces were the repository's own, so it names none "
                      "with Replaced:", self.err.getvalue())
        self.assertEqual(self.err.getvalue().count("this branch shares"), 1)           # said once, not once per file
        git.run("branch", "-q", "-D", "main")
        self.err.seek(0); self.err.truncate()
        written = self.render()
        self.assertNotIn(".github/dependabot.yml", written); self.assertFalse(dependabot.exists())
        self.assertIn("could not read main; run git fetch origin and render again", self.err.getvalue())

    def test_the_note_for_an_unreadable_start_is_said_once_where_only_files_it_replaces_are_in_question(self):
        shutil.copy(FIXTURES / "manifest.toml", self.p.manifest)
        git = Git(self.p.root)
        git.run("checkout", "-q", "--orphan", "other"); git.run("commit", "-q", "-m", "unrelated", "--allow-empty")
        self.render()                                          # every baseline file is there: only `Replaced:` is in question
        self.assertEqual([line for line in self.out.getvalue().splitlines() if line.startswith("Replaced: ")], [])
        self.assertEqual(self.err.getvalue().count("this branch shares"), 1)
        self.assertIn("render cannot tell which of the files it replaces were the repository's own, so it names none "
                      "with Replaced:", self.err.getvalue())

    def test_uses_the_current_lock(self):
        shutil.copy(FIXTURES / "manifest.toml", self.p.manifest); save_lock(self.p, LOCK)
        self.render()
        self.assertEqual((self.p.root / "docs/ROADMAP.md").read_text(), (FIXTURES / "roadmap.golden.md").read_text())

    def test_needs_repo_json_and_a_valid_manifest(self):
        self.assertEqual(main(["render"], paths=self.p), 2)
        self.assertIn("manifest", self.err.getvalue())
        self.p.manifest.write_text('[project]\nname = "Lendwell"\n')
        self.assertEqual(main(["render"], paths=self.p), 2)
        self.assertIn("phases", self.err.getvalue())
        shutil.copy(FIXTURES / "manifest.toml", self.p.manifest); self.p.repo.unlink()
        self.assertEqual(main(["render"], paths=self.p), 2)
        self.assertIn("init", self.err.getvalue())
        self.assertFalse((self.p.root / "docs/ROADMAP.md").exists())
        self.assertEqual(self.out.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
