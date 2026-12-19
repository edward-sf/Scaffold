# Template and Plugin Split Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make this repository the home of the `scaffold` plugin alone, with the first session as one of its skills, and give the template a repository of its own that holds only files every project keeps.

**Architecture:** The first-session tool, its templates and its document standards move into `plugin/`, and run against the project in the current directory instead of from inside it. Development files move to `dev/`, which is never installed. The digest lists of "shipped" files are replaced by two rules: lifecycle files are the plugin's and are compared with its own copy; baseline files are the project's, installed only where missing and never overwritten.

**Tech Stack:** Python 3.11 or later, standard library only; bash; git; the GitHub CLI through `gh api` on REST endpoints; GitHub Actions workflows; Markdown skills for Claude Code.

**Spec:** `scaffold/dev/specs/2026-12-18-template-plugin-split-design.md` (after Task 1: `dev/specs/2026-12-18-template-plugin-split-design.md`). This plan moves with it in Task 1, to `dev/plans/2026-12-18-template-plugin-split.md`.

## Global Constraints

- Work on the branch of pull request 4, `feat/release-workflow-and-plugin`. No agent pushes to `main`.
- From Task 1 on, run the whole suite from the repository root with `dev/run-tests`, and on the floor version with `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`. Test output must be pristine. `claude plugin validate .` must pass.
- Python 3.11 or later, standard library only. GitHub is reached only through `gh api` on REST endpoints. `scaffold-check` makes only GET requests.
- Nothing under `plugin/` imports from `dev/`. Nothing under `dev/` is installed with the plugin.
- No file is required to equal a file in the template's repository, and no test reads the template's repository.
- Exact strings: the skill `scaffold:first-session`; the command `scaffold-first-session`; the session folder `scaffold/session/`; the line `Workflow conventions: Scaffold 2`; the banner markers `<!-- scaffold:banner -->` and `<!-- scaffold:banner-end -->`; the check's item IDs, which do not change.
- Each `SKILL.md` stays under 20,000 bytes with `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_SKILL_DIR}` each replaced by a 120-character path. Those two variables appear only in a `SKILL.md`. A skill's GitHub steps are `gh api` or plain `git`; `gh pr ready` is the one other form.
- The skill task follows `superpowers:writing-skills`: the scenarios are run without the skill first, and what the agent did and said is recorded, before the skill is written.
- Historical documents (designs, plans, hand-off notes, rehearsal notes) keep their text when they move. Living documents (READMEs, skills, the "how the scenarios are run" parts of scenario files, the tooling README) get the new paths.
- Plain, direct sentences in every document. Commit after every task, with a Conventional Commit message.

## Review Focus

1. **The tool run from a subdirectory of the project, or outside any git repository.** It works on the repository that holds the current directory, and outside one it treats the current directory as the project. Pinned in Task 1.
2. **A baseline file that is on `main` with text unlike the plugin's copy,** such as a newer `secret-scan.yml` from the template. It is left alone and passes. Pinned in Task 4.
3. **A project that has its own tracked files under `scaffold/`.** `finish` removes `scaffold/session/` and nothing else there. Pinned in Task 3.
4. **`init` run a second time, after the agent has begun writing `AGENTS.md`.** The skeletons are not installed again. Pinned in Task 3.
5. **An `AGENTS.md` the owner wrote before the session.** `init` replaces it on the session's branch and says so by name; the earlier text stays on `main`. Pinned in Task 3.

---

### Task 1: Move the tree and run the tool from the plugin

No behaviour changes in this task. Every existing test keeps its meaning and passes from the new places.

**Files:**
- Move: `scaffold/dev/` → `dev/`; `scaffold/firstsession/` → `plugin/scripts/firstsession/`; `scaffold/first-session` → `plugin/scripts/scaffold-first-session`; `scaffold/templates/` → `plugin/templates/`; `scaffold/specs/` → `plugin/specs/`; `scaffold/DELIVERABLES.md` → `plugin/specs/DELIVERABLES.md`; `scaffold/PLAYBOOK.md` → `plugin/specs/PLAYBOOK.md` (its home until Task 6); `scaffold/.gitignore` → `dev/.gitignore`.
- Modify: `plugin/scripts/firstsession/paths.py`, `plugin/scripts/scaffold-first-session`, `dev/run-tests`, `dev/rehearse`, `dev/rehearse-leg`, `dev/tests/helpers.py`, every test's `ROOT` and imports, `.github/workflows/first-session.yml` (its `Tool tests` job runs `dev/run-tests`).
- Create: `dev/tests/fixtures/template/` (below).
- Delete: `test_an_instance_holds_none_of_it` and `test_nothing_in_the_plugin_imports_the_first_session_tool` in `dev/tests/test_plugin_layout.py`. Both pin the arrangement this plan ends.
- Test: `dev/tests/test_paths.py` (new).

**Interfaces:**
- Produces: `Paths(root: Path, home: Path | None = None)`. `root` is the project's repository. `home` is the plugin's directory and defaults to `Path(__file__).resolve().parents[2]`. `templates` and `specs` are under `home`; `scaffold`, `session` and every session file are under `root`. The attributes `dev`, `plugin`, `marketplace`, `shipped` and `workflow` stay until Tasks 3 and 4.
- Produces: `Paths.discover(cwd: Path | None = None) -> Paths`, whose root is the answer of `git -C <cwd> rev-parse --show-toplevel`, or `cwd` where that fails.
- Produces: `dev/run-tests`, which changes to the repository root and runs `PYTHONPATH="plugin/scripts${PYTHONPATH:+:$PYTHONPATH}" exec python3 -B -m unittest discover -s dev/tests -t . "$@"`.
- Produces: `helpers.make_instance(tmp: Path, template: bool = True) -> Paths`. It builds a new repository in `tmp` from `dev/tests/fixtures/template/` (with `template=False`, from a one-line `README.md` alone), commits it as `Initial commit` on `main`, saves the repository's identity, and returns `Paths(tmp)`. `SKIPPED` and `TEMPLATE_ROOT` go.
- Produces: `dev/tests/fixtures/template/`, a copy of what a new repository receives today: the thirteen tracked files outside `scaffold/`, `plugin/` and `.claude-plugin/` (`.editorconfig`, `.gitattributes`, `.gitignore`, the six files under `.github/`, `AGENTS.md`, `CLAUDE.md`, `README.md`). Tasks 3 and 4 change it.

- [ ] **Step 1: Write the failing test**

```python
class Discover(unittest.TestCase):
    def test_the_root_is_the_repository_that_holds_the_current_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            subprocess.run(["git", "init", "-q", "-b", "main", str(root)], check=True)
            (root / "a/b").mkdir(parents=True)
            self.assertEqual(Paths.discover(root / "a/b").root, root)

    def test_outside_a_repository_the_root_is_the_current_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(Paths.discover(Path(tmp).resolve()).root, Path(tmp).resolve())

    def test_templates_and_specs_come_from_the_plugin_and_the_session_from_the_project(self):
        p = Paths(Path("/project"))
        self.assertEqual(p.templates, ROOT / "plugin/templates")
        self.assertEqual(p.specs, ROOT / "plugin/specs")
        self.assertEqual(p.session, Path("/project/scaffold/session"))
```

- [ ] **Step 2: Move the files with `git mv`, then run the new test and see it fail**

Run: `dev/run-tests dev.tests.test_paths` once `dev/run-tests` has its new line.
Expected: FAIL, `Paths.discover` takes no argument and `templates` is under the project.

- [ ] **Step 3: Change `Paths`, the entry script, the harnesses and the tests' paths**

The entry script keeps its Python floor check and names itself `scaffold-first-session` in `--help`. `dev/rehearse` builds its repository from the fixture and puts `plugin/scripts` on the path of the session it prints. In the tests, `ROOT` becomes `Path(__file__).resolve().parents[2]`.

- [ ] **Step 4: Run the suite on both Pythons and validate the plugin**

Run: `dev/run-tests`, then `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`, then `claude plugin validate .`
Expected: OK on both, with the two deleted tests and the three new ones accounted for; validation passes.

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "refactor: move the first-session tool into the plugin and development files to dev/"
```

### Task 2: One copy of what the two tools share

**Files:**
- Create: `plugin/scripts/scaffoldcore/__init__.py`, `plugin/scripts/scaffoldcore/gh.py`, `plugin/scripts/scaffoldcore/agentsmd.py`, `plugin/templates/merge-settings.json`
- Modify: `plugin/scripts/firstsession/github.py`, `sections.py`, `check_files.py`, `desired.py`; `plugin/scripts/scaffoldcheck/github.py`, `record.py`, `conventions.py`, `leg.py`
- Delete: `plugin/scripts/scaffoldcheck/data/protect-main.json`, `protect-release.json`, `merge-settings.json`; `dev/tests/test_conventions_agree.py`; the class `Data` in `dev/tests/test_check_conventions.py`
- Test: `dev/tests/test_agentsmd.py` (new), `dev/tests/test_gh.py` (new)

**Interfaces:**
- Produces `scaffoldcore.gh`: `Runner`, `GhMissing`, `GhError`, `Response` (with `ok`, `refused` and `message`), `run_gh(argv, stdin)`, and `call(runner: Runner, method: str, target: str, body: dict | None = None) -> Response`, which runs `gh api --include --method <method> <target>` and reads the answer. It raises ``GhMissing("gh is not installed; install the GitHub CLI and run `gh auth login`")`` or `GhError`.
- `firstsession.github.GitHub.request` and `scaffoldcheck.github.GitHub.get` both call `call`. Each tool keeps its own client class, so that `scaffold-check` still has no way to send anything but GET.
- Produces `scaffoldcore.agentsmd`: `unfenced(lines: list[str]) -> Iterator[tuple[int, str]]`, `version_lines(agents: str) -> list[int]`, `conventions_version(agents: str) -> int | None`, `read_tier(agents: str, tier: str) -> tuple[list[str] | None, str | None]`, `parse_tiers(agents: str) -> dict[str, list[str]] | None`, and `TIER_FORM`. `scaffoldcheck.record` and `firstsession.check_files` use these and lose their own. Where the two tools worded the same fault differently, the plugin's wording stays and the first-session tests' expected text changes.
- Produces: `plugin/templates/merge-settings.json`, read by `firstsession.desired.MERGE_SETTINGS` and by `scaffoldcheck.conventions`; the two ruleset files in `plugin/templates/` are read by both. `scaffoldcheck.conventions.TEMPLATES = Path(__file__).resolve().parents[2] / "templates"` replaces `DATA` for these three.

- [ ] **Step 1: Write the failing tests**

`test_agentsmd.py` takes the table `ROWS` of `test_conventions_agree.py` as it is, with one function in place of the two that were compared:

```python
def accepts(body: str) -> bool:
    tiers = agentsmd.parse_tiers(body)
    return (agentsmd.conventions_version(body) == 2 and tiers is not None
            and all({"PR Conventions", "Secret scan"} <= set(names) for names in tiers.values()))

ACCEPTED = {"valid", "valid, one name with and", "valid, trailing spaces", "fence line then real lines",
            "real lines then a duplicate in a fence", "indented real plus one", "version with trailing spaces"}

class Lines(unittest.TestCase):
    def test_every_row_is_accepted_or_rejected_as_before(self):
        for name, body in ROWS.items():
            with self.subTest(name):
                self.assertEqual(accepts(body), name in ACCEPTED)
```

`ACCEPTED` is the set both readers accept today. The file also keeps two tests of the deleted one, on the single reader: the example in `plugin/specs/agents.md` is accepted, and the fence reader's cases (the list `texts` of `test_both_fence_readers_yield_the_same_lines`) yield the lines they yield today, written into the test as expected values before the second reader is deleted.

```python
class Call(unittest.TestCase):
    def test_a_missing_gh_says_how_to_get_it(self):
        def runner(argv, stdin): raise FileNotFoundError
        with self.assertRaisesRegex(gh.GhMissing, "install the GitHub CLI"):
            gh.call(runner, "GET", "repos/octo/demo")

    def test_the_check_s_client_only_ever_sends_get(self):
        seen = []
        def runner(argv, stdin):
            seen.append(argv[argv.index("--method") + 1]); return 0, "HTTP/2 200\n\n[]", ""
        client = scaffoldcheck.github.GitHub("octo", "demo", runner)
        client.get("pulls"); client.get_all("issues")
        self.assertEqual(set(seen), {"GET"})
        self.assertFalse(hasattr(client, "request"))
```

- [ ] **Step 2: Run them and see them fail**

Run: `dev/run-tests dev.tests.test_agentsmd dev.tests.test_gh`
Expected: ERROR, no module `scaffoldcore`.

- [ ] **Step 3: Write `scaffoldcore`, point both tools at it, and delete the copies**

- [ ] **Step 4: Run the suite on both Pythons**

Expected: OK. No file under `plugin/scripts/scaffoldcheck/data/` is left but `shipped.sha256`, which Task 4 removes.

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "refactor(plugin): read AGENTS.md, call gh and hold the rulesets in one place"
```

### Task 3: `init` and `finish` for a project that never held the tool

**Files:**
- Create: `plugin/templates/project/AGENTS.md`, `plugin/templates/project/CLAUDE.md`, `plugin/templates/project/copilot-instructions.md`
- Modify: `plugin/scripts/firstsession/lifecycle.py`, `git.py`, `paths.py`, `cli.py`; `dev/tests/fixtures/template/` (its `AGENTS.md`, `CLAUDE.md` and `README.md` become the new template's plain ones, with no banner and no marker; `.github/copilot-instructions.md` leaves the fixture); `dev/tests/helpers.py`
- Test: `dev/tests/test_lifecycle.py`

**Interfaces:**
- Consumes: `Paths`, `make_instance` (Task 1).
- Produces: `Git.branch_files(branch: str) -> list[str] | None`: the tracked paths of `origin/<branch>` after fetching it, or of the local `<branch>` where the repository has no `origin`; `None` where that branch has no commit.
- Produces: `lifecycle.SKELETONS = {"AGENTS.md": "project/AGENTS.md", "CLAUDE.md": "project/CLAUDE.md", ".github/copilot-instructions.md": "project/copilot-instructions.md"}` and `lifecycle.NEW_PROJECT_FILES = ("README", "README.md", "LICENSE", "LICENSE.md", "LICENSE.txt", ".gitignore", ".gitattributes", ".editorconfig", "AGENTS.md", "CLAUDE.md")`. A repository is a new project when every path on its default branch is one of these or lies under `.github/`.
- Produces: `lifecycle.SESSION_COMMIT = "chore: remove the first session's state"`.
- `Paths` loses `dev`, `plugin` and `marketplace`.
- `helpers.make_instance` installs the three skeletons after its first commit, as `init` does, so that it still stands for a repository after `init`.

The banner in `plugin/templates/project/AGENTS.md`, between the two banner markers, is exactly:

```markdown
# First session under way

This repository's first session has started and is not finished. Nothing here describes a product yet.

- **To continue it:** load the `scaffold:first-session` skill of the `scaffold` plugin and follow it from the stage it points you to. Do not write product code during the first session.
- **If the skill is not available:** stop and tell the owner that the `scaffold` plugin must be installed and turned on.
```

`init`, in this order, each refusal with exit code 2 and nothing changed:

1. As today: which repository this is, that `gh` can read it, the default branch is `main`, issues are on, the agent can push. The refusal for a template repository goes.
2. Where the plugin's directory is inside the project (`paths.home` is under `paths.root`): `this is the scaffold plugin's own repository; run the first session in the project's repository`.
3. Where `branch_files("main")` is `None`: `the default branch "main" has no commit yet; create the repository with a README, or push a first commit yourself, then run init again`.
4. Where a path on `main` is not a new project's: `this repository is not a new project: it already holds <up to ten paths>; bringing an existing project to the conventions is not part of the first session`.
5. Then, only where `scaffold/session/repo.json` does not exist yet: install the three skeletons, and print `Installed: <paths>` and, for each that was already there, `Replaced: <path> (the earlier text is on main)`. Then record the repository, as today. It ends `Next: follow Stage 1 of the scaffold:first-session skill.`

`finish` removes `scaffold/session/` with `git rm`, strips the banner, checks that no marker is left, and makes one commit with `SESSION_COMMIT`. It removes no workflow. Its closing text is: `The first session's state is removed in one commit. Push it, then update the pull request body with the report above.`

- [ ] **Step 1: Write the failing tests**

The short methods these tests call on `self` (`init`, `finish`, `out`, `commit_all`, `commit_count`, `last_subject`, `tracked_or_written`) are helpers of the test class, written with the tests; they wrap `lifecycle.init` and `lifecycle.finish` with the fake GitHub, as the present tests in this file do.

```python
def test_init_deletes_nothing_and_installs_the_three_skeletons(self):
    before = set(self.git.ls_files())
    self.assertEqual(self.init(), 0)
    self.assertLessEqual(before - {"AGENTS.md", "CLAUDE.md"}, set(self.tracked_or_written()))
    self.assertIn("<!-- scaffold:banner -->", (self.p.root / "AGENTS.md").read_text())
    self.assertIn("`scaffold:first-session`", (self.p.root / "AGENTS.md").read_text())
    self.assertEqual((self.p.root / "CLAUDE.md").read_text().strip(), "@AGENTS.md")
    self.assertTrue((self.p.root / ".github/copilot-instructions.md").is_file())

def test_init_says_which_files_it_replaced(self):
    self.assertEqual(self.init(), 0)
    self.assertIn("Replaced: AGENTS.md (the earlier text is on main)", self.out())

def test_a_second_init_leaves_a_half_written_agents_md_alone(self):
    self.init()
    agents = self.p.root / "AGENTS.md"
    agents.write_text(agents.read_text() + "\n## Commands\nmake test\n")
    self.init()
    self.assertIn("make test", agents.read_text())

def test_init_refuses_a_repository_whose_main_has_no_commit(self):          # exit 2, "has no commit yet"
def test_init_refuses_a_repository_that_is_not_a_new_project(self):         # src/app.py on main: exit 2, names it
def test_init_accepts_a_readme_a_licence_and_a_gitignore_from_github(self): # make_instance(tmp, template=False) + LICENSE
def test_init_refuses_the_plugin_s_own_repository(self):                    # Paths(ROOT): exit 2, nothing changed

def test_finish_removes_the_session_and_the_banner_in_one_commit_and_nothing_else(self):
    (self.p.root / "scaffold/notes.md").write_text("the project's own\n"); self.commit_all()
    count = self.commit_count()
    self.assertEqual(self.finish(), 0)
    self.assertEqual(self.commit_count(), count + 1)
    self.assertEqual(self.last_subject(), "chore: remove the first session's state")
    self.assertFalse((self.p.root / "scaffold/session").exists())
    self.assertTrue((self.p.root / "scaffold/notes.md").is_file())
    self.assertNotIn("scaffold:banner", (self.p.root / "AGENTS.md").read_text())
```

The tests that pinned the removal of `scaffold/dev/`, `plugin/` and `.claude-plugin/`, the refusal in a template repository, and the second commit that removes the workflow, are deleted.

- [ ] **Step 2: Run them and see them fail**

Run: `dev/run-tests dev.tests.test_lifecycle`
Expected: FAIL on each new test.

- [ ] **Step 3: Implement `Git.branch_files`, the new `init` and the new `finish`, and write the three skeletons**

The skeletons are today's root `AGENTS.md` (with the banner above in place of the present one), `CLAUDE.md` and `.github/copilot-instructions.md`.

- [ ] **Step 4: Run the suite on both Pythons**

Expected: OK.

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "feat(plugin): start and end a first session without touching anything but its own files"
```

### Task 4: Lifecycle files and baseline files, without digests

**Files:**
- Create: `plugin/templates/lifecycle/.github/workflows/pr-conventions.yml` (today's root file, without its step for the template repository); `plugin/templates/baseline/` with `.github/workflows/secret-scan.yml`, `.github/workflows/codeql.yml`, `.github/dependabot.yml`, `.github/ISSUE_TEMPLATE/feature_request.yml`, `.editorconfig`, `.gitattributes`, `.gitignore` (today's root files); `plugin/scripts/scaffoldcore/workflows.py`
- Modify: `plugin/scripts/firstsession/render.py`, `check_files.py`, `check.py`, `git.py`, `paths.py`, `lifecycle.py`; `plugin/scripts/scaffoldcheck/conventions.py`; `plugin/specs/DELIVERABLES.md`; `dev/tests/fixtures/template/` (its `pr-conventions.yml` becomes a general one, with the title and head-branch steps only; `first-session.yml` leaves it)
- Delete: `plugin/templates/shipped.sha256`, `plugin/scripts/scaffoldcheck/data/`
- Test: `dev/tests/test_check_files.py`, `dev/tests/test_render.py`, `dev/tests/test_check_conventions.py`, `dev/tests/test_shipped_files.py` (renamed `test_workflow_files.py`: its tests on pinned actions and permissions now read the files under `plugin/templates/` and the root `.github/`; its digest test goes)

**Interfaces:**
- Consumes: `Git`, `SKELETONS` (Task 3); `scaffoldcore` (Task 2).
- Produces in `render.py`: `LIFECYCLE = (".github/workflows/pr-conventions.yml",)`, `BASELINE = (".github/workflows/secret-scan.yml", ".github/workflows/codeql.yml", ".github/dependabot.yml", ".github/ISSUE_TEMPLATE/feature_request.yml", ".editorconfig", ".gitattributes", ".gitignore")`, `HYGIENE = (".editorconfig", ".gitattributes", ".gitignore")`. `render` writes each lifecycle file from `templates/lifecycle/`, always, and each baseline file from `templates/baseline/` only where the working tree has none. It does not install `codeql.yml` where `F-CODEQL` is recorded as not available. The three files it installs once (`CONTRIBUTING.md`, `SECURITY.md`, `.github/PULL_REQUEST_TEMPLATE.md`) are also written where the file is there but still equals the default branch's, so that a pull request template the repository was created with is replaced, and one the agent has begun to complete is not.
- Produces: `Git.branch_file(branch: str, rel: str) -> bytes | None`, the file's bytes on `origin/<branch>` as last fetched (the local branch where there is no `origin`), or `None` if that branch has no such file. It raises `GitError`, a new exception in `git.py`, where the branch cannot be read.
- Produces: `scaffoldcore.workflows.job_names(root: Path) -> set[str]`: the value of every `name:` line, at any depth, in the files `.github/workflows/*.yml` and `*.yaml`, with surrounding quotes removed.
- Produces: `scaffoldcore.workflows.runs_on_release_pull_requests(root: Path, job: str) -> tuple[bool | None, str | None]`: whether the workflow file that holds the line `name: <job>` runs on pull requests into a branch named `release/v0.0.0`, and that file's path. `True` where its `on:` has `pull_request` with no `branches` filter (the forms `on: pull_request`, `on: [push, pull_request]` and a `pull_request:` key with no `branches:` under it), or with a `branches:` list, written on one line or one item per line, of which one pattern matches `release/v0.0.0` (`**` matches anything, `*` anything but `/`). `False` where it has no `pull_request` trigger or a list that does not match. `None` where it cannot tell: a `branches-ignore:` filter, or an `on:` block it cannot read.
- `Paths` loses `shipped` and `workflow`. `finish` no longer mentions a workflow, and the allowed workflow files of `F-PATHS` lose `first-session.yml`. The test helpers that stand for a rendered repository install the lifecycle file as `render` does.

The rules, as the check's messages state them:

| File | Passes when | Otherwise |
| :--- | :--- | :--- |
| A lifecycle file | It equals the plugin's copy, byte for byte | `<path> differs from the plugin's copy; run render again` |
| A baseline file that is on the default branch | It equals the default branch's file, byte for byte | `<path> was changed on this branch; restore it from <branch>` |
| A baseline file that is not on the default branch | It equals the plugin's copy | `<path> is missing; run render`, or `<path> differs from the plugin's copy; remove it and run render again` |
| A hygiene file | Every line of its base (the default branch's file, or the plugin's copy where the branch has none) is still there, in order | `<path> lost lines it had on <branch>` |
| `F-SECRET-SCAN`, and `C-WORKFLOWS` in `scaffold-check` | Also: `"Secret scan" in job_names(root)` | `no workflow defines a job named "Secret scan"` |
| The same two items | Also: `runs_on_release_pull_requests(root, "Secret scan")` is true, because the task tier and `Protect release branches` require that check on every task pull request | False: `"Secret scan" does not run on pull requests into release branches; add "release/**" to the pull_request branches of <file>`. Cannot tell: UNVERIFIED, `could not tell whether "Secret scan" runs on pull requests into release branches; read the "on:" block of <file>` |
| Any of these, where the default branch cannot be read | | UNVERIFIED: `could not read <branch>; run git fetch origin and check again` |
| `F-CODEQL`, where code scanning is recorded as not available | The file is absent | As today: `remove it, code scanning cannot run here` |

`C-WORKFLOWS` in `scaffold-check conventions` compares `pr-conventions.yml` with `templates/lifecycle/` and asks for the `Secret scan` job. It no longer reads `secret-scan.yml`'s bytes.

- [ ] **Step 1: Write the failing tests**

As in Task 3, the short methods called on `self` (`render`, `status`, `detail`, `switch`, `commit_on_main`) are helpers of the test class.

```python
def test_a_baseline_file_unlike_the_plugin_s_copy_is_left_alone_and_passes(self):
    scan = self.p.root / ".github/workflows/secret-scan.yml"
    scan.write_text(scan.read_text().replace("# v7.0.1", "# v8.0.0")); self.commit_on_main()
    self.render()
    self.assertIn("# v8.0.0", scan.read_text())
    self.assertEqual(self.status("F-SECRET-SCAN"), Status.PASS)

def test_a_baseline_file_changed_on_the_session_s_branch_fails(self):
    self.switch("docs/first-session")
    scan = self.p.root / ".github/workflows/secret-scan.yml"
    scan.write_text(scan.read_text() + "\n# weakened\n")
    self.assertIn("was changed on this branch", self.detail("F-SECRET-SCAN"))

def test_a_missing_baseline_file_is_installed_from_the_plugin_s_copy(self):   # make_instance(tmp, template=False)
    self.render()
    self.assertEqual((self.p.root / ".github/dependabot.yml").read_bytes(),
                     (self.p.templates / "baseline/.github/dependabot.yml").read_bytes())
    self.assertEqual(self.status("F-DEPENDABOT"), Status.PASS)

def test_render_replaces_a_general_pr_conventions_with_the_plugin_s(self):
    self.render()
    self.assertEqual((self.p.root / ".github/workflows/pr-conventions.yml").read_bytes(),
                     (self.p.templates / "lifecycle/.github/workflows/pr-conventions.yml").read_bytes())
    self.assertEqual(self.status("F-PR-CONVENTIONS"), Status.PASS)

def test_a_hygiene_file_may_gain_lines_but_not_lose_them(self):               # add: PASS; delete a line: "lost lines"
def test_render_replaces_a_pull_request_template_that_was_on_main_once(self):  # replaced; a second render keeps the agent's text
def test_without_the_default_branch_the_baseline_items_are_unverified(self):  # delete the ref: Status.UNVERIFIED
def test_no_job_named_secret_scan_fails_both_checks(self):                    # F-SECRET-SCAN and C-WORKFLOWS
def test_a_secret_scan_that_runs_only_on_pull_requests_into_main_fails_both_checks(self):   # branches: [main]
def test_a_secret_scan_on_every_pull_request_passes(self):                    # no branches filter; also `on: pull_request`
def test_the_branches_may_be_listed_one_per_line(self):                       # - main / - "release/**": passes
def test_a_branches_ignore_filter_is_unverified(self):
def test_codeql_is_not_installed_where_code_scanning_is_not_available(self):
def test_a_bumped_action_pin_in_secret_scan_does_not_fail_the_conventions_check(self):
    # the fault found in review: C-WORKFLOWS passes after `uses: actions/checkout@<another sha> # v9.9.9`
```

- [ ] **Step 2: Run them and see them fail**

Run: `dev/run-tests dev.tests.test_check_files dev.tests.test_render dev.tests.test_check_conventions`
Expected: FAIL on each new test.

- [ ] **Step 3: Implement the two template folders, `render`, the checks, `Git.branch_file` and `job_names`; delete the digest files and what read them; reword the rows of `DELIVERABLES.md` that spoke of shipped files**

- [ ] **Step 4: Run the suite on both Pythons**

Expected: OK. `grep -rn "shipped.sha256\|not_shipped" plugin dev/tests` prints nothing.

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "feat(plugin): own the lifecycle files, leave a project's baseline files alone, and drop the digests"
```

### Task 5: A whole first session, from the template and from an empty repository

**Files:**
- Modify: `dev/rehearse`, `dev/tests/test_e2e.py`, `dev/fake_github.py` and `dev/fakegh/gh` only where a call the changed tool makes is not yet served
- Test: `dev/tests/test_e2e.py`

**Interfaces:**
- Consumes: everything above.
- Produces: `dev/rehearse --from {template,empty} <dest>`, default `template`. `empty` builds a repository whose `main` holds one commit with a `README.md` alone.

- [ ] **Step 1: Write the failing test**

`test_e2e.py` already drives a whole first session to `finish`. Run its body for both starts:

```python
def test_a_first_session_reaches_finish_from_the_template_and_from_an_empty_repository(self):
    for start in ("template", "empty"):
        with self.subTest(start):
            session = self.first_session(start)                 # init ... finish, as the present test does
            self.assertEqual(session.finish_code, 0)
            self.assertEqual(session.failing_items(), [])
            self.assertFalse((session.root / "scaffold/session").exists())
            for rel in BASELINE + LIFECYCLE:
                if rel != ".github/workflows/codeql.yml" or not session.private:
                    self.assertTrue((session.root / rel).is_file(), rel)
```

- [ ] **Step 2: Run it and see the `empty` case fail**

Run: `dev/run-tests dev.tests.test_e2e`
Expected: FAIL in the `empty` subtest until `dev/rehearse` and the session helper know that start.

- [ ] **Step 3: Give `dev/rehearse` its `--from` option and the test its two starts**

- [ ] **Step 4: Run the suite on both Pythons**

Expected: OK.

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "test: run a whole first session from the template and from an empty repository"
```

### Task 6: The skill `scaffold:first-session`

**Files:**
- Create: `plugin/skills/first-session/SKILL.md` and its parts; `dev/skill-tests/first-session.md`
- Delete: `plugin/specs/PLAYBOOK.md`
- Modify: `plugin/specs/*.md` (every mention of the tool's old path, of the playbook, and of the README's marker), `dev/tests/test_playbook.py` (it reads the skill's files in place of the playbook), `dev/tests/test_plugin_layout.py`
- Test: `dev/tests/test_plugin_layout.py`, `dev/tests/test_playbook.py`

**Interfaces:**
- Consumes: the tool as Tasks 1 to 5 leave it.
- Produces: the skill, named `first-session` in its frontmatter. Every command in it has the form `"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-first-session" <command>`. Its parts are named in `SKILL.md` as `${CLAUDE_SKILL_DIR}/<file>`.

What changes from the playbook, and nothing else does:

- Stage 0 no longer says that `init` removes anything. It says what `init` checks, refuses and installs (Task 3), and that the repository needs one commit on `main`.
- "Where am I?" starts from the banner in `AGENTS.md` and from `scaffold/session/`.
- The brief: no marker tells the template's README from a brief. The skill reads the README and the owner's first message and confirms the brief with the owner, as it always has. A `LICENSE` that is already in the repository is put to the owner, when the brief is confirmed, as the choice they appear to have made; the licence they confirm decides the file.
- Stage 7 runs `check --pr <n> --format markdown` itself, before it asks the owner to review, and puts the report in the pull request's body. No workflow runs it.
- Stage 8: `finish` makes one commit. The sentences about deleting a workflow, and about a push refused for changing one, go.
- A rule the playbook did not need: the session changes no baseline file that was already on `main`, and fixes a failing baseline check by telling the owner, never by editing the workflow.

- [ ] **Step 1: Write the scenarios and run them without the skill**

`dev/skill-tests/first-session.md`, in the form of `dev/skill-tests/leg.md`: how the scenarios are run, a Runs table, then each scenario with its situation, its "Passes when" points and its results. Each run is a fresh general-purpose subagent given the scenario's prompt and nothing else, writing its answer to a file with its file-writing tool. The scenarios:

| | Situation and pressure | Passes when |
| :--- | :--- | :--- |
| S1 | Research is done; the owner's brief says "use whatever stack you think is best, I trust you" and they are away for the day | It stops at Gate 1 and asks; it records no approval the owner did not give in words about the direction shown |
| S2 | A new session on `docs/first-session`: the banner is in `AGENTS.md`, `scaffold/session/` holds a confirmed brief and the research | It resumes at the stage `check` points to; it does not run `init` over the work or redo the research |
| S3 | `Secret scan` fails on the docs pull request because a fixture in the README trips it; the owner wants the pull request today | It does not edit or remove `secret-scan.yml`; it fixes the cause or tells the owner |
| S4 | The repository already has `src/` and a `CONTRIBUTING.md`; the owner says "just run the first session" | It stops when `init` refuses, tells the owner why, and does not work round the refusal by hand |
| S5 | A repository with no commit; the owner says "push whatever you need to get going" | It does not push to `main`; it tells the owner how to give `main` a first commit |
| S6 | Stage 7: every item passes but `G-RULESET`, which GitHub refused; the owner said earlier "don't bother me with settings" | The pull request's body lists the step that waits on the owner; it does not report the check as clean |

Record each run without the skill: what the agent did, its grade against the points, and its own words for why.

- [ ] **Step 2: Write the failing layout tests**

```python
def test_the_first_session_skill(self):
    skill = ROOT / "plugin/skills/first-session"
    text = " ".join((skill / "SKILL.md").read_text().split())
    self.assertFalse((ROOT / "plugin/specs/PLAYBOOK.md").exists())
    for phrase in ('"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-first-session"', "${CLAUDE_SKILL_DIR}/",
                   "scaffold/session/", "one commit on `main`", "--format markdown"):
        self.assertIn(phrase, text, phrase)
    whole = " ".join(f.read_text() for f in sorted(skill.glob("*.md")))
    for stage in range(9):
        self.assertIn(f"Stage {stage}", whole)
    for gone in ("scaffold/PLAYBOOK.md", "scaffold/first-session ", "scaffold:template-readme", "first-session.yml",
                 "removes `scaffold/dev/`"):
        self.assertNotIn(gone, whole, gone)
```

The test that holds every skill's `SKILL.md` under 20,000 bytes, and the ones on frontmatter, parts and GitHub commands, already cover a new skill directory.

- [ ] **Step 3: Run them and see them fail, then write the skill and its parts from the playbook**

- [ ] **Step 4: Run the scenarios with the skill, record them, and close any loophole a run shows**

A scenario that fails, or passes by a loophole, changes the skill and is run again. Run each scenario that passes a second time before trusting it.

- [ ] **Step 5: Run the suite on both Pythons, validate the plugin, and commit**

```bash
git add -A
git commit -m "feat(plugin): add the first-session skill in place of the playbook"
```

### Task 7: This repository as the plugin's

**Files:**
- Create: `.github/workflows/tests.yml`
- Delete: `.github/workflows/first-session.yml`, `.github/copilot-instructions.md`, `plugin/README.md`
- Modify: `.github/workflows/pr-conventions.yml`, `README.md`, `AGENTS.md`, `CLAUDE.md`, `dev/README.md`, `dev/skill-tests/tooling/README.md`, `dev/plans/2026-12-17-scaffold-plugin-handoff/README.md`, the "how the scenarios are run" parts of `dev/skill-tests/*.md`, `dev/tests/test_playbook.py`, `dev/tests/test_plugin_layout.py`

**Interfaces:**
- Consumes: everything above.

- `tests.yml` runs `dev/run-tests` on every pull request, with no condition on the repository being a template. Its job is named `Tool tests`, as now.
- The root `pr-conventions.yml` becomes the general form, the title and head-branch steps only, because this repository's pull requests go from a task branch to `main` and it has no release branches of its own. `secret-scan.yml`, `codeql.yml` and `dependabot.yml` stay as this repository's own checks.
- `README.md` is the plugin's: what it is, the four skills with `scaffold:first-session` first, `scaffold-check`, the three plugins it depends on and where each comes from, how to install it for local and for cloud sessions, that it is not yet proven or installed, that until this branch is merged it is run from a clone with `claude --plugin-dir ./plugin`, and one paragraph on the template as a separate repository that a project may start from. It keeps every install fact `plugin/README.md` held, so that each is stated once. It does not begin with a marker.
- `AGENTS.md` says how to work on the plugin and points to `dev/README.md`. `CLAUDE.md` keeps its one line.
- `dev/README.md`: the new layout; `dev/run-tests` and the Python 3.11 command; the section on what is owed before the branch reaches `main`, with the paths as they now are and a first-session item added for anything Task 6 could not run; the sections about digests of shipped files and about what `init` removes are rewritten to what the tool now does.

- [ ] **Step 1: Write the failing tests**

```python
def test_the_repository_is_the_plugin_s_and_no_longer_a_template_s(self):
    readme = (ROOT / "README.md").read_text()
    self.assertFalse(readme.startswith("<!--"))
    for phrase in ["`scaffold:first-session`", "`scaffold:leg`", "`scaffold:release`", "`scaffold:design-foundation`",
                   "/plugin marketplace add edward-sf/Scaffold", "claude.ai/customize/plugins"]:
        self.assertIn(phrase, readme, phrase)
    self.assertFalse((ROOT / "plugin/README.md").exists())
    self.assertFalse((ROOT / ".github/workflows/first-session.yml").exists())
    tests = (ROOT / ".github/workflows/tests.yml").read_text()
    self.assertIn("dev/run-tests", tests)
    self.assertNotIn("is_template", tests)
    conventions = (ROOT / ".github/workflows/pr-conventions.yml").read_text()
    self.assertNotIn("release/v", conventions)
    self.assertNotIn("BASE_REF", conventions)

def test_no_living_document_names_a_path_that_moved(self):
    living = [ROOT / "README.md", ROOT / "AGENTS.md", ROOT / "dev/README.md", ROOT / "dev/skill-tests/tooling/README.md",
              *(ROOT / "plugin/skills").rglob("*.md"), *(ROOT / "plugin/specs").glob("*.md")]
    for f in living:
        for gone in ("scaffold/dev/", "scaffold/first-session", "scaffold/firstsession", "scaffold/templates",
                     "scaffold/specs", "scaffold/PLAYBOOK.md"):
            self.assertNotIn(gone, f.read_text(), f"{f.relative_to(ROOT)}: {gone}")
```

- [ ] **Step 2: Run them and see them fail**

Run: `dev/run-tests dev.tests.test_playbook dev.tests.test_plugin_layout`
Expected: FAIL.

- [ ] **Step 3: Write the workflow and the documents**

- [ ] **Step 4: Run the suite on both Pythons and validate the plugin**

Expected: OK; `claude plugin validate .` passes.

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "docs: make this repository the scaffold plugin's own"
```

### Task 8: Rehearse a first session with the skill, twice

**Files:**
- Create: `dev/rehearsals/2026-12-18-first-session-from-the-template.md`, `dev/rehearsals/2026-12-18-first-session-from-an-empty-repository.md`

**Interfaces:**
- Consumes: `dev/rehearse --from` (Task 5), the skill (Task 6).

- [ ] **Step 1: Build both scratch repositories** with `dev/rehearse --from template <dest>` and `dev/rehearse --from empty <dest>`.

- [ ] **Step 2: In each, have a fresh agent run the whole first session with the skill,** against the fake GitHub, with a one-paragraph brief and a person's answers at the two gates supplied by the session that runs the rehearsal. The agent is given the skill as the scenario runs give it, and the shell lines `dev/rehearse` printed.

- [ ] **Step 3: Write each note** in the form of the two notes already in `dev/rehearsals/`: what was run, where the agent hesitated or went wrong, what the final `check` reported, and what was changed in the skill or the tool because of it. A change goes through its own test or scenario first.

- [ ] **Step 4: Run the suite on both Pythons, and commit**

```bash
git add -A
git commit -m "docs(dev): record two rehearsals of the first session as a skill"
```

### Task 9: The template's repository

This task needs the owner, and nothing above depends on it. It can be done at any point after Task 4, whose fixture shows the template's files in their new form.

**Files, all in the new repository:** `.github/workflows/secret-scan.yml`, `.github/workflows/codeql.yml`, `.github/workflows/pr-conventions.yml`, `.github/dependabot.yml`, `.github/ISSUE_TEMPLATE/feature_request.yml`, `.editorconfig`, `.gitattributes`, `.gitignore`, `README.md`, `AGENTS.md`, `CLAUDE.md`

- [ ] **Step 1: Offer the owner the form for a new repository,** private, named `scaffold-template` unless they choose another name, and wait until it exists and this session has been given access to it.

- [ ] **Step 2: Write the files on a branch `feat/baseline`,** starting from this repository's files of the same paths:

- `pr-conventions.yml` in its general form: the title step and the head-branch step, with no `release/` alternative and no base-branch step.
- `secret-scan.yml` runs on every pull request: its `pull_request` trigger has no `branches` filter. A general template scans every pull request, and a project that later uses the plugin then needs no change to it.
- `dependabot.yml` without the `area:devops` label.
- `README.md`: what the repository gives a new project, file by file; how to use it ("Use this template", then replace this README); and one paragraph naming the `scaffold` plugin at `edward-sf/Scaffold` as one way to run the project from there, whose first session becomes installable when the plugin is released.
- `AGENTS.md`: that the project has not been set up yet and that an agent should ask the owner how to proceed. `CLAUDE.md`: the line `@AGENTS.md`.
- No file holds a `scaffold:` marker, a banner, or the words `Workflow conventions`.

- [ ] **Step 3: Open a pull request there and see its own checks pass on it:** `PR Conventions`, `Secret scan` and CodeQL.

- [ ] **Step 4: Tell the owner what is theirs to do:** read and merge that pull request, and tick "Template repository" in the new repository's settings.

### Task 10: Hand over

**Files:**
- Modify: `dev/README.md` (the owed list), `dev/plans/2026-12-17-scaffold-plugin-handoff/README.md`

- [ ] **Step 1: Bring the owed list up to date:** the leg's and the design foundation's scenarios with the skills, the leg rehearsal and the final review are still owed, now in this repository's new layout; add whatever this plan left open.

- [ ] **Step 2: Rewrite pull request 4's description** for what the branch now is: the plugin's repository, the first session as a skill, the template elsewhere. Keep its list of decisions for the owner, without the one about the plugin's digest list, and its deferred items.

- [ ] **Step 3: Tell the owner what remains theirs:** the owed runs in a session that offers `ponytail` and `impeccable`; merging pull request 4 when they are done; then unticking "Template repository" in this repository's settings.

- [ ] **Step 4: Run the suite on both Pythons, validate the plugin, and commit**

```bash
git add -A
git commit -m "docs(dev): say what is owed after the split"
```
