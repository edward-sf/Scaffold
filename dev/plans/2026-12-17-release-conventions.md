# Release Conventions Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the first session install conventions version 2: release branches with their own ruleset, merge commits into `main`, two CI tiers, metadata on every issue, and a roadmap that plans each release's preparation and, where there is an interface, its design foundation.

**Architecture:** The first-session tool keeps its shape. The manifest gains two project keys and two validated kinds of sub-issue; `apply` and `check` handle a second ruleset, new merge settings and the assignee; the shipped workflows, the fixed-text templates, the specs and the playbook are rewritten to match. Nothing here runs after the first session: the loops are the plugin's, in `2026-12-17-scaffold-plugin.md`.

**Tech Stack:** Python 3.11 or later, standard library only; `unittest`; GitHub through `gh api` on REST endpoints; GitHub Actions YAML.

**Spec:** `scaffold/dev/specs/2026-12-17-release-workflow-design.md`, sections 6 and 9. Read `scaffold/dev/README.md` before starting.

## Global Constraints

- Run every command from the repository root. Run the whole suite with `scaffold/dev/run-tests`; one module with `cd scaffold && python3 -m unittest dev.tests.<module> -v`. Test output must be pristine.
- The tool is Python 3.11 or later, standard library only. It reaches GitHub only through `gh api`, on REST endpoints under `repos/{owner}/{repo}`, and never merges, approves, force-pushes, closes or deletes.
- An item the check cannot verify is never counted as a pass.
- The tests use the fake GitHub in `scaffold/dev/fake_github.py`, never the network.
- When a file shipped verbatim changes, update its line in `scaffold/templates/shipped.sha256` with `sha256sum <path>`.
- Workflows pin every action to a full commit SHA followed by `# vX.Y.Z`, and declare `permissions`.
- Nothing stack-specific enters the template. The root `docs/` directory stays absent.
- Names that must agree everywhere: the jobs `PR Conventions` and `Secret scan`; the rulesets `Protect main` and `Protect release branches`; the milestone `v1.0.0`; the labels `epic` and `area:<name>`; the area `devops`; the line `Workflow conventions: Scaffold 2`.
- Fixed text in the three installed templates keeps every `<!-- scaffold:write ... -->` marker it has today, each on its own line.
- Write prose in plain, direct sentences, as the existing specs do. Lendwell stays the example product.
- Commit after every task, with a Conventional Commit message, on the working branch.
- GitHub API behaviour, action SHAs and anything else from outside are looked up or probed, never recalled. What cannot be probed goes on the "Not yet verified against live GitHub" list in `scaffold/dev/README.md`.

## Review Focus

1. **A repository an organisation owns.** The maintainer is a person and the owner is not. `CODEOWNERS` and every assignee must name the maintainer. Pinned in Tasks 1 and 3.
2. **A private repository on the Free plan.** GitHub declines both rulesets. Each must read as not available, never as a refusal, and `finish` must not be blocked. Pinned in Tasks 3 and 4.
3. **An issue someone edited by hand.** One that is assigned to another person keeps that person and gains the maintainer; a login that differs only in letter case is the same login, so a second `apply` writes nothing. Pinned in Task 3.
4. **A pull request aimed at the wrong base.** A task branch into `main`, a release branch into another release branch, and the same in the template itself, where the rule is off. Pinned in Task 5.
5. **A manifest that gets the new sub-issues wrong in several ways at once.** `ui = true` with no design foundation, one in the wrong place, one where `ui = false`, a phase with no release preparation. Every problem is reported in one run. Pinned in Task 2.

---

### Task 1: The manifest names the maintainer and says whether there is an interface

**Files:**
- Modify: `scaffold/firstsession/manifest.py`, `scaffold/firstsession/render.py`, `scaffold/templates/CODEOWNERS`
- Modify: `scaffold/dev/tests/fixtures/manifest.toml`
- Test: `scaffold/dev/tests/test_manifest.py`, `scaffold/dev/tests/test_render.py`

**Interfaces:**
- Produces: `Project.maintainer: str` and `Project.ui: bool`, after `required_approvals`. The template token `{{maintainer}}`.

- [ ] **Step 1: Add the keys to the fixture**

In `[project]` of `fixtures/manifest.toml`, add `maintainer = "octo-maintainer"` and `ui = false`.

- [ ] **Step 2: Write the failing tests**

```python
# test_manifest.py
def test_maintainer_and_ui(self):
    m = load(FIX)
    self.assertEqual((m.project.maintainer, m.project.ui), ("octo-maintainer", False))
    cases = {
        "project.maintainer: must be a non-empty string": lambda t: t.replace('maintainer = "octo-maintainer"\n', ""),
        "project.maintainer: '-bad' must be a GitHub login": lambda t: t.replace('"octo-maintainer"', '"-bad"'),
        "project.ui: must be true or false": lambda t: t.replace("ui = false\n", ""),
    }
    for expected, edit in cases.items():
        with self.subTest(expected):
            self.assertIn(expected, problems(edit))
    self.assertIn("project.ui: must be true or false", problems(lambda t: t.replace("ui = false", 'ui = "yes"')))

# test_render.py
def test_codeowners_names_the_maintainer_not_the_owner(self):
    org = RepoIdentity("octo-org", "demo", False, "main")
    text = fill((TEMPLATES / "CODEOWNERS").read_text(), fixture_manifest(), org)
    self.assertIn("* @octo-maintainer", text)
    self.assertNotIn("octo-org", text)
```

- [ ] **Step 3: Run them and see them fail**

Run: `cd scaffold && python3 -m unittest dev.tests.test_manifest dev.tests.test_render -v`
Expected: FAIL, `Project` has no attribute `maintainer`.

- [ ] **Step 4: Implement**

In `manifest.py`, `_Validator.project` accepts the keys `maintainer` and `ui`. A GitHub login matches `^[A-Za-z0-9](?:-?[A-Za-z0-9]){0,38}$`. `ui` must be a `bool`; when it is not, report the problem and use `False`. In `render.fill`, add the value `maintainer`. In `templates/CODEOWNERS`, the second line becomes `* @{{maintainer}}`.

- [ ] **Step 5: Run the whole suite, fix what the new required keys broke, commit**

Run: `scaffold/dev/run-tests`
Expected: OK. Any test that builds a manifest by hand needs the two keys.

```bash
git add scaffold/firstsession scaffold/templates/CODEOWNERS scaffold/dev/tests
git commit -m "feat(tool): name the maintainer and the interface in the manifest"
```

### Task 2: The roadmap plans each release's preparation and the design foundation

**Files:**
- Modify: `scaffold/firstsession/manifest.py`
- Modify: `scaffold/dev/tests/fixtures/manifest.toml`, `scaffold/dev/tests/fixtures/roadmap.golden.md`, `scaffold/dev/tests/helpers.py`
- Test: `scaffold/dev/tests/test_manifest.py`

**Interfaces:**
- Consumes: `Project.ui` from Task 1.
- Produces: `DESIGN_GATES = ("product_context", "direction", "design_system", "accessibility", "evidence")`, `DESIGN_KEY = "design-foundation"`, and `prepare_key(version: str) -> str`, which gives `prepare-v0-1-0` for `v0.1.0`. `Issue.gates` holds the five design gates on the design-foundation issue, as it holds the ten on the scaffold issue.

- [ ] **Step 1: Change the fixture**

In `fixtures/manifest.toml`:
- add a last issue to `v0.1.0`: key `prepare-v0-1-0`, title `Prepare v0.1.0`, areas `["devops"]`, scope `Set the version and the README's status for v0.1.0.`, acceptance `["The version reads 0.1.0 wherever the project states it."]`;
- change the `release` issue of `v1.0.0` to key `prepare-v1-0-0`, title `Prepare v1.0.0`, scope `Set the version and the README's status for v1.0.0.`, acceptance `["The version reads 1.0.0 wherever the project states it."]`.

On a fresh fake, `apply` now creates epic #1, scaffold #2, reserve #3, `prepare-v0-1-0` #4, epic #5 and `prepare-v1-0-0` #6. In `helpers.py`, `LOCK` becomes those six keys with ids `1001` to `1006`, and `AppliedInstance` opens the docs pull request as #7.

- [ ] **Step 2: Write the failing tests**

```python
DESIGN_ISSUE = '''
[[phases.issues]]
key = "design-foundation"
title = "Establish the design foundation"
areas = ["booking"]
scope = "Set the product's visual direction."

[phases.issues.gates]
product_context = "PRODUCT.md is derived from docs/PRODUCT.md."
direction = "The owner approves the direction on the booking page."
design_system = "DESIGN.md records the approved direction."
accessibility = "The product meets WCAG 2.2 AA."
evidence = "The release tier keeps screenshots of each surface."
'''
AFTER_SCAFFOLD = 'secrets = "An example environment file exists and no secret is committed."\n'

def with_ui(text, block=DESIGN_ISSUE, after=AFTER_SCAFFOLD):
    return text.replace("ui = false", "ui = true").replace(after, after + block)

def test_every_phase_ends_with_its_release_preparation(self):
    self.assertEqual([p.issues[-1].key for p in load(FIX).phases], ["prepare-v0-1-0", "prepare-v1-0-0"])
    found = problems(lambda t: t.replace('key = "prepare-v0-1-0"', 'key = "ship"'))
    self.assertIn("phases[0].issues[2].key: the last issue of a phase must be 'prepare-v0-1-0'", found)
    found = problems(lambda t: t.replace('key = "prepare-v1-0-0"\ntitle = "Prepare v1.0.0"\nareas = ["devops"]',
                                         'key = "prepare-v1-0-0"\ntitle = "Prepare v1.0.0"\nareas = ["booking"]'))
    self.assertIn("phases[1].issues[0].areas: the release preparation's areas must include 'devops'", found)

def test_design_foundation(self):
    m = load_with(with_ui)
    self.assertEqual(tuple(m.phases[0].issues[1].gates), DESIGN_GATES)
    cases = {
        "phases: a product with a user interface needs one issue with the key 'design-foundation'":
            lambda t: t.replace("ui = false", "ui = true"),
        "phases[0].issues[1].key: 'design-foundation' is only for a product with a user interface":
            lambda t: with_ui(t).replace("ui = true", "ui = false"),
        "phases[0].issues[1].gates: missing gate 'direction'":
            lambda t: with_ui(t).replace('direction = "The owner approves the direction on the booking page."\n', ""),
        "phases[0].issues[2].key: 'design-foundation' must be the first issue of its phase, or the second of "
        "the first phase":
            lambda t: with_ui(t, after='acceptance = ["A reservation for an available tool succeeds.", '
                                       '"An overlapping reservation is rejected."]\n'),
        "phases[0].issues[1].gates: only the scaffold and design-foundation issues may have gates":
            lambda t: t.replace('key = "reserve"', 'key = "reserve"\n[phases.issues.gates]\nlayout = "x"'),
    }
    for expected, edit in cases.items():
        with self.subTest(expected):
            self.assertIn(expected, problems(edit))

def test_several_new_problems_are_reported_at_once(self):
    found = problems(lambda t: t.replace("ui = false", "ui = true").replace('key = "prepare-v0-1-0"', 'key = "ship"'))
    self.assertEqual(len([p for p in found if "design-foundation" in p or "last issue" in p]), 2)
```

The fifth case's TOML places a gates table before the issue's other keys; if that reads as a different problem, move the inserted table to the end of the `reserve` issue instead. The assertion stays.

- [ ] **Step 3: Run them and see them fail**

Run: `cd scaffold && python3 -m unittest dev.tests.test_manifest -v`
Expected: FAIL, `DESIGN_GATES` cannot be imported.

- [ ] **Step 4: Implement in `manifest.py`**

- `gates(value, location, names, owner)` validates against any tuple of gate names; `owner` is the word used in "the `<owner>` issue must have gates".
- An issue has gates only when its key is `scaffold` or `design-foundation`; any other issue with gates gets the problem in the fifth case.
- After the issues of a phase are read, check its last key against `prepare_key(version)` and that its areas include `devops`.
- After all phases are read, apply the three design-foundation rules in the test. The position rule: index 0 of its phase, or index 1 of phase 0.

- [ ] **Step 5: Regenerate the golden roadmap, run the suite, commit**

Regenerate `fixtures/roadmap.golden.md` from `render.roadmap(fixture_manifest(), REPO, LOCK)` and read the diff: it gains the two preparation lines and loses "Publish v1.0.0".

Run: `scaffold/dev/run-tests`
Expected: OK, after updating tests that name issue #4, #5 or pull request #6 to the numbers in Step 1.

```bash
git add scaffold/firstsession/manifest.py scaffold/dev/tests
git commit -m "feat(tool): validate the release preparation and the design foundation"
```

### Task 3: `apply` sets the assignee, both rulesets and the merge settings

**Files:**
- Create: `scaffold/templates/protect-release.json`
- Modify: `scaffold/templates/protect-main.json`, `scaffold/firstsession/desired.py`, `scaffold/firstsession/apply.py`, `scaffold/firstsession/paths.py`, `scaffold/dev/fake_github.py`
- Test: `scaffold/dev/tests/test_apply_settings.py`, `scaffold/dev/tests/test_apply_issues.py`, `scaffold/dev/tests/test_desired.py`

**Interfaces:**
- Consumes: `Project.maintainer`.
- Produces: `desired.RELEASE_RULESET_NAME = "Protect release branches"`; `desired.MERGE_SETTINGS` with the eight values below; `Paths.release_ruleset_out` (`scaffold/session/protect-release.json`); `"G-RULESET-RELEASE"` in `apply.SETTINGS_ITEMS`, straight after `"G-RULESET"`, and in `apply.OWNER_STEPS`.

- [ ] **Step 1: Write the two ruleset templates**

`protect-main.json`: remove the `required_linear_history` rule, and add `"allowed_merge_methods": ["merge"]` to the `pull_request` parameters. Nothing else changes.

`protect-release.json`:

```json
{
  "name": "Protect release branches",
  "target": "branch",
  "enforcement": "active",
  "bypass_actors": [],
  "conditions": {"ref_name": {"include": ["refs/heads/release/*"], "exclude": []}},
  "rules": [
    {"type": "non_fast_forward"},
    {"type": "pull_request", "parameters": {
      "required_approving_review_count": 0,
      "dismiss_stale_reviews_on_push": false,
      "require_code_owner_review": false,
      "require_last_push_approval": false,
      "required_review_thread_resolution": false,
      "allowed_merge_methods": ["squash", "merge"]}},
    {"type": "required_status_checks", "parameters": {
      "strict_required_status_checks_policy": true,
      "do_not_enforce_on_create": true,
      "required_status_checks": [{"context": "PR Conventions"}, {"context": "Secret scan"}]}}
  ]
}
```

- [ ] **Step 2: Write the failing tests**

```python
# test_desired.py
def test_merge_settings(self):
    self.assertEqual(MERGE_SETTINGS, {
        "allow_squash_merge": True, "allow_merge_commit": True, "allow_rebase_merge": False,
        "delete_branch_on_merge": True, "squash_merge_commit_title": "PR_TITLE",
        "squash_merge_commit_message": "COMMIT_MESSAGES", "merge_commit_title": "PR_TITLE",
        "merge_commit_message": "PR_BODY"})

# test_apply_settings.py
def by_name(fake, name): return next(r for r in fake.rulesets.values() if r["name"] == name)
def kinds(ruleset): return [r["type"] for r in ruleset["rules"]]

def test_both_rulesets_are_created(self):
    fake = FakeGitHub(); out = self.go(fake)
    self.assertEqual(out.refusals, [])
    main, release = by_name(fake, "Protect main"), by_name(fake, "Protect release branches")
    self.assertNotIn("required_linear_history", kinds(main))
    self.assertNotIn("deletion", kinds(release))
    self.assertEqual(release["conditions"]["ref_name"]["include"], ["refs/heads/release/*"])
    self.assertEqual(json.loads(self.p.release_ruleset_out.read_text())["name"], "Protect release branches")
    self.assertEqual(self.go(fake).actions, [])                     # the second run writes nothing

def test_a_refused_release_ruleset_names_its_own_file(self):
    fake = FakeGitHub(); fake.refuse.add(("POST", "rulesets")); out = self.go(fake)
    steps = {r.item: r.command for r in out.refusals}
    self.assertIn("--input scaffold/session/protect-release.json", steps["G-RULESET-RELEASE"])
    self.assertIn("--input scaffold/session/protect-main.json", steps["G-RULESET"])

def test_a_private_free_repository_is_offered_neither_ruleset(self):
    self.repo = RepoIdentity("octo", "demo", True, "main")
    out = self.go(FakeGitHub(private=True))
    self.assertLessEqual({"G-RULESET", "G-RULESET-RELEASE"}, set(out.unavailable))
    self.assertFalse([r for r in out.refusals if r.item.startswith("G-RULESET")])

# test_apply_issues.py — `go` is the module's helper that runs reconcile_issues on self.fake
def test_every_issue_is_assigned_to_the_maintainer(self):
    self.go()
    self.assertTrue(all([a["login"] for a in i["assignees"]] == ["octo-maintainer"] for i in self.fake.issues.values()))

def test_other_assignees_are_kept_and_letter_case_is_ignored(self):
    self.go()
    self.fake.issues[3]["assignees"] = [{"login": "someone-else"}]
    self.fake.issues[4]["assignees"] = [{"login": "Octo-Maintainer"}]
    self.fake.calls.clear(); self.go()
    self.assertEqual([a["login"] for a in self.fake.issues[3]["assignees"]], ["someone-else", "octo-maintainer"])
    self.assertEqual([p for m, p, b in self.fake.calls if m != "GET"], ["issues/3"])
```

If `test_apply_issues.py` has no `go` helper of that shape, write one beside its existing set-up; the assertions stay. `fake.refuse` takes `(method, path)` pairs as the existing refusal tests use them.

- [ ] **Step 3: Run them and see them fail**

Run: `cd scaffold && python3 -m unittest dev.tests.test_desired dev.tests.test_apply_settings dev.tests.test_apply_issues -v`
Expected: FAIL on the new tests.

- [ ] **Step 4: Implement**

- `fake_github.py`: an issue carries `assignees`, a list of `{"login": ...}`, empty when created without it, set by `assignees` in a POST or PATCH body. `repo_settings` starts with `merge_commit_title: "MERGE_MESSAGE"` and `merge_commit_message: "PR_TITLE"`, and `MERGE_FIELDS` names both.
- `apply.py`, issues: a created issue is sent `assignees: [maintainer]`. `_changes` adds `assignees` only when no assignee equals the maintainer ignoring case, and then sends the present logins followed by the maintainer.
- `apply.py`, settings: `sync_ruleset(item, name, desired, session_file)` serves both rulesets. The owner step for a ruleset, create or update, names its own session file. `reconcile_settings` writes both session files, then syncs `Protect main` with the manifest's approval count and `Protect release branches` as its template stands. The owner command for `G-MERGE-SETTINGS` sets all eight values, and its settings-page text says: allow squash merging with the pull request title, allow merge commits with the pull request title and description, turn off rebase merging, delete head branches.

- [ ] **Step 5: Run the suite, commit**

Run: `scaffold/dev/run-tests`
Expected: OK. `test_everything_is_set_on_a_public_repo` reads `fake.rulesets[1]`; keep it true by syncing `Protect main` first.

```bash
git add scaffold/templates scaffold/firstsession scaffold/dev
git commit -m "feat(tool): apply the release ruleset, merge commits and the assignee"
```

### Task 4: `check` verifies the new state

**Files:**
- Modify: `scaffold/firstsession/deliverables.py`, `scaffold/firstsession/check_github.py`, `scaffold/firstsession/check_files.py`, `scaffold/firstsession/cli.py`, `scaffold/DELIVERABLES.md`
- Modify: `scaffold/dev/tests/fixtures/docs/agents.md`
- Test: `scaffold/dev/tests/test_check_github.py`, `scaffold/dev/tests/test_check_files.py`, `scaffold/dev/tests/test_deliverables.py`

**Interfaces:**
- Consumes: `RELEASE_RULESET_NAME`, `MERGE_SETTINGS`, `SETTINGS_ITEMS` from Task 3.
- Produces: the deliverable `G-RULESET-RELEASE`, titled `Protect release branches ruleset`, listed after `G-RULESET` and in `CONFIRMABLE`. `F-AGENTS` requires the line `Workflow conventions: Scaffold 2` and the two tier lines.

- [ ] **Step 1: Write the failing tests**

```python
# test_check_github.py — the docs pull request is #7 since Task 2
def release(self): return next(r for r in self.fake.rulesets.values() if r["name"] == "Protect release branches")
def main_rs(self): return next(r for r in self.fake.rulesets.values() if r["name"] == "Protect main")

def test_the_release_ruleset_is_checked(self):
    self.assertEqual(self.res()["G-RULESET-RELEASE"].status, Status.PASS)
    cases = {
        "no non_fast_forward rule": lambda r: r["rules"].pop(0),
        "has a deletion rule": lambda r: r["rules"].append({"type": "deletion"}),
        "does not include refs/heads/release/*": lambda r: r["conditions"]["ref_name"].update(include=["~DEFAULT_BRANCH"]),
        "allows the merge methods": lambda r: r["rules"][1]["parameters"].update(allowed_merge_methods=["rebase"]),
        "enforced when the branch is created": lambda r: r["rules"][2]["parameters"].update(do_not_enforce_on_create=False),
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
    del self.fake.rulesets[self.release()["id"]]
    r = self.res(unavailable={"G-RULESET-RELEASE": "Upgrade to GitHub Pro"})["G-RULESET-RELEASE"]
    self.assertEqual((r.status, r.detail), (Status.NOT_AVAILABLE, "Upgrade to GitHub Pro"))

def test_an_unassigned_issue_fails(self):
    self.fake.issues[3]["assignees"] = []
    r = self.res()["G-SUB-ISSUES"]
    self.assertEqual(r.status, Status.FAIL); self.assertIn("#3 is not assigned to octo-maintainer", r.detail)

def test_the_docs_branch_is_exactly_docs_first_session(self):
    self.fake.pulls[7]["head"]["ref"] = "docs/roadmap"
    self.assertEqual(self.res(pr=7)["G-PR"].status, Status.FAIL)

# test_check_files.py — use the module's existing way of checking one item on an applied instance
def test_agents_states_the_conventions_and_the_tiers(self):
    agents = self.p.root / "AGENTS.md"; text = agents.read_text()
    for line in ("Workflow conventions: Scaffold 2\n",
                 "- **Task tier:** `PR Conventions`, `Secret scan`\n",
                 "- **Release tier:** `PR Conventions`, `Secret scan`\n"):
        with self.subTest(line):
            agents.write_text(text.replace(line, ""))
            self.assertEqual(self.item("F-AGENTS").status, Status.FAIL)
    agents.write_text(text.replace("`Secret scan`\n", "\n", 1))        # the task tier no longer names it
    self.assertIn("the task tier does not name `Secret scan`", self.item("F-AGENTS").detail)
```

- [ ] **Step 2: Run them and see them fail**

Run: `cd scaffold && python3 -m unittest dev.tests.test_check_github dev.tests.test_check_files -v`
Expected: FAIL on the new tests.

- [ ] **Step 3: Implement**

- `deliverables.py`: add the deliverable and extend `CONFIRMABLE`.
- `check_github.py`:
  - `Protect main` no longer needs `required_linear_history`, and its `pull_request` rule's `allowed_merge_methods` must equal `["merge"]`; otherwise the gap reads `the pull_request rule allows the merge methods <found>, not merge`.
  - A second check for `G-RULESET-RELEASE`, with the same reading and the same handling of an absent ruleset as `G-RULESET`. Its gaps, first one wins: not active; `does not include refs/heads/release/*`; `no non_fast_forward rule`; `has a deletion rule, so GitHub cannot delete a merged release branch`; no `pull_request` rule; approval count not 0; `the pull_request rule allows the merge methods <found>, not squash and merge` (compared as sets); no strict `required_status_checks` rule; `the required_status_checks rule is enforced when the branch is created`; each of `REQUIRED_CHECKS` missing.
  - `check_issue` also fails with `#<n> is not assigned to <maintainer>` when no assignee equals the maintainer ignoring case.
  - `_DOCS_BRANCH` matches only `docs/first-session`.
- `check_files.py`: `agents` also requires, outside fenced code, the line `Workflow conventions: Scaffold 2`, and one line starting `- **Task tier:**` and one starting `- **Release tier:**`, each naming every `REQUIRED_CHECKS` job in backticks. The problems read `no line "Workflow conventions: Scaffold 2"`, `no task tier line`, `the task tier does not name \`Secret scan\``, and the same for the release tier.
- `cli.py`: the help text of `record confirm` says eight settings.
- `fixtures/docs/agents.md`: add the three lines to its workflow section.
- `DELIVERABLES.md`: its opening paragraph lists eight settings; add the `G-RULESET-RELEASE` row; reword `G-RULESET`, `G-MERGE-SETTINGS`, `G-EPICS`, `G-SUB-ISSUES`, `G-PR` and `F-AGENTS` to what is now checked.

- [ ] **Step 4: Run the suite, commit**

Run: `scaffold/dev/run-tests`
Expected: OK. `test_deliverables.py` already compares the IDs in `DELIVERABLES.md` with the registry.

```bash
git add scaffold/firstsession scaffold/DELIVERABLES.md scaffold/dev/tests
git commit -m "feat(tool): check the release ruleset, the assignee and the conventions line"
```

### Task 5: The shipped workflows know release branches

**Files:**
- Modify: `.github/workflows/pr-conventions.yml`, `.github/workflows/secret-scan.yml`, `scaffold/templates/shipped.sha256`
- Test: `scaffold/dev/tests/test_shipped_files.py`

**Interfaces:**
- Produces: `pr-conventions.yml` holds three Python heredocs, in this order: title, head branch, base branch. The third reads `HEAD_REF`, `BASE_REF`, `DEFAULT_BRANCH` and `IS_TEMPLATE` from its environment.

- [ ] **Step 1: Write the failing tests**

`heredocs` now returns three scripts, so the two existing tests unpack three.

```python
def test_pr_conventions_branches(self):
    _, branch_script, _ = heredocs((WF / "pr-conventions.yml").read_text())
    for ok in ["feat/8-stripe-adapter", "docs/first-session", "chore/sync-main-v0.3.0", "release/v0.1.0",
               "release/v12.0.3", "dependabot/github_actions/actions/checkout-7"]:
        self.assertTrue(verdict(branch_script, HEAD_REF=ok), ok)
    for bad in ["claude/focused-goodall-ubvycr", "Feat/x", "build/x", "feat/", "main", "release/5-publish-v1.0.0",
                "release/prepare-v0.2.0", "release/v1.0", "release/v1.0.0-rc.1"]:
        self.assertFalse(verdict(branch_script, HEAD_REF=bad), bad)

def test_pr_conventions_bases(self):
    *_, base_script = heredocs((WF / "pr-conventions.yml").read_text())
    def ok(head, base, template="false"):
        return verdict(base_script, HEAD_REF=head, BASE_REF=base, DEFAULT_BRANCH="main", IS_TEMPLATE=template)
    for head, base in [("feat/8-x", "release/v0.1.0"), ("docs/typo", "release/v0.1.0"),
                       ("chore/sync-main-v0.3.0", "release/v0.3.0"), ("release/v0.1.0", "main"),
                       ("docs/first-session", "main"), ("dependabot/npm/x", "main")]:
        self.assertTrue(ok(head, base), (head, base))
    for head, base in [("feat/8-x", "main"), ("docs/typo", "main"), ("release/v0.1.0", "release/v0.2.0"),
                       ("docs/first-session", "release/v0.1.0"), ("feat/8-x", "release/next")]:
        self.assertFalse(ok(head, base), (head, base))
    self.assertTrue(ok("feat/8-x", "main", template="true"))          # Scaffold's own pull requests

def test_secret_scan_runs_on_release_branches(self):
    text = (WF / "secret-scan.yml").read_text()
    self.assertRegex(text, r'pull_request:\n\s+branches: \[main, "release/\*\*"\]')
    self.assertRegex(text, r"push:\n\s+branches: \[main\]")
```

- [ ] **Step 2: Run them and see them fail**

Run: `cd scaffold && python3 -m unittest dev.tests.test_shipped_files -v`
Expected: FAIL.

- [ ] **Step 3: Implement**

`pr-conventions.yml`, head branch: the pattern is `(feat|fix|docs|chore|refactor|test|ci|perf|security)/[a-z0-9][a-z0-9._-]*`, or `release/v\d+\.\d+\.\d+`, or `(dependabot|renovate)/.+`. Its error names the task prefixes and `release/vX.Y.Z`.

A third step, `Validate base branch`, with `HEAD_REF: ${{ github.head_ref }}`, `BASE_REF: ${{ github.base_ref }}`, `DEFAULT_BRANCH: ${{ github.event.repository.default_branch }}` and `IS_TEMPLATE: ${{ github.event.pull_request.base.repo.is_template }}`:

```python
import os, re, sys

head, base = os.environ["HEAD_REF"].strip(), os.environ["BASE_REF"].strip()
default = os.environ["DEFAULT_BRANCH"].strip()
release = re.compile(r"^release/v\d+\.\d+\.\d+$")
if os.environ.get("IS_TEMPLATE", "").strip().lower() == "true":
    print("Base branch not checked in the template itself"); sys.exit(0)
if re.match(r"^(dependabot|renovate)/", head):
    print("Bot branch: base not checked"); sys.exit(0)
if release.match(head) or head == "docs/first-session":
    ok, expected = base == default, f"the default branch '{default}'"
else:
    ok, expected = bool(release.match(base)), "a release branch, release/vX.Y.Z"
if not ok:
    print(f"::error::A pull request from '{head}' must target {expected}, not '{base}'"); sys.exit(1)
print(f"Base branch valid: {base}")
```

`secret-scan.yml`: `pull_request` runs for `branches: [main, "release/**"]`. Nothing else changes.

- [ ] **Step 4: Update the digests, run the suite, commit**

Run: `sha256sum .github/workflows/pr-conventions.yml .github/workflows/secret-scan.yml`, and put the two lines in `scaffold/templates/shipped.sha256`.
Run: `scaffold/dev/run-tests`
Expected: OK.

```bash
git add .github/workflows scaffold/templates/shipped.sha256 scaffold/dev/tests/test_shipped_files.py
git commit -m "ci: check base branches and scan pull requests into release branches"
```

### Task 6: The installed documents state the conventions

**Files:**
- Modify: `scaffold/templates/CONTRIBUTING.md`, `scaffold/templates/SECURITY.md`, `scaffold/templates/PULL_REQUEST_TEMPLATE.md`
- Test: `scaffold/dev/tests/test_templates.py`

**Interfaces:**
- Produces: fixed text that Task 7's specs describe and that `F-CONTRIBUTING`, `F-SECURITY` and `F-PR-TEMPLATE` compare against.

- [ ] **Step 1: Write the failing tests**

```python
T = Path(__file__).resolve().parents[2] / "templates"

def test_contributing_states_conventions_version_2(self):
    text = (T / "CONTRIBUTING.md").read_text()
    for phrase in ["`release/vX.Y.Z`", "**Protect release branches**", "merge commit", "**Task tier**",
                   "**Release tier**", "`Closes #<epic>`", "assignee", "release candidate"]:
        self.assertIn(phrase, text, phrase)
    for gone in ["Linear history enforced", "Rebase & Merge", "| `release/` | Release preparation branches |"]:
        self.assertNotIn(gone, text, gone)
    self.assertEqual(text.count("<!-- scaffold:write documents.md#"), 4)

def test_security_says_how_a_vulnerability_is_handled(self):
    text = (T / "SECURITY.md").read_text()
    for phrase in ["security advisory", "patch release", "48 hours"]:
        self.assertIn(phrase, text, phrase)
    self.assertEqual(text.count("<!-- scaffold:write documents.md#"), 2)

def test_pr_template_names_the_release_branch(self):
    text = (T / "PULL_REQUEST_TEMPLATE.md").read_text()
    self.assertIn("release branch", text)
    self.assertEqual(text.count("<!-- scaffold:write documents.md#"), 1)
```

- [ ] **Step 2: Run them and see them fail**

Run: `cd scaffold && python3 -m unittest dev.tests.test_templates -v`
Expected: FAIL.

- [ ] **Step 3: Rewrite the fixed text**

`CONTRIBUTING.md` keeps its six numbered sections, their order and its four markers.

1. **Branch protection.** Both rulesets, as spec 6.4 has them: what each blocks and allows, the two merge methods and where each is used, and that only the maintainer merges into `main`. The required checks are given as the **Task tier** and the **Release tier**, each starting from `PR Conventions` and `Secret scan`, with the sentence that the scaffold sub-issue adds the project's checks to each tier.
2. **Branch naming.** The release branch `release/vX.Y.Z`, cut from `main`; task branches cut from it and targeting it; the prefix table without `release/`; the rule for a branch with no issue number, which also targets the release branch.
3. **Commit messages and pull request titles.** Unchanged, plus the release pull request's title, `chore(devops): release vX.Y.Z`.
4. **Issues and milestones.** One milestone; every issue and pull request carries an assignee, its `area:` labels and the milestone; a sub-issue closes when its pull request merges into the release branch; the epic closes when the release pull request merges, through `` `Closes #<epic>` ``.
5. **Pull request checklist.** Item 1 adds the base branch. A new fixed item before the invariants marker: a task is reviewed by an agent that did not write it, and its findings are fixed, filed or dismissed with a reason, before it merges.
6. **Versioning and releases.** A release is prepared by its phase's last sub-issue, audited on the commit that ships, and reaches `main` in one pull request merged with a merge commit; a release candidate is a tag `vX.Y.Z-rc.N` on the release branch.

`SECURITY.md`: the supported-versions sentence says fixes ship in a release, and as a patch release where a published version is affected. A new paragraph under "Reporting a Vulnerability" says a report is handled privately in a GitHub security advisory, fixed in a release, and published with it. Both markers stay.

`PULL_REQUEST_TEMPLATE.md`: the linked-issue comment says a task pull request targets the release branch, and that the keyword records which sub-issue it completes.

- [ ] **Step 4: Run the suite, commit**

Run: `scaffold/dev/run-tests`
Expected: OK.

```bash
git add scaffold/templates scaffold/dev/tests/test_templates.py
git commit -m "docs: state the release conventions in the installed documents"
```

### Task 7: The specs describe the conventions

**Files:**
- Modify: `scaffold/specs/agents.md`, `scaffold/specs/documents.md`, `scaffold/specs/roadmap.md`, `scaffold/specs/pr.md`, `scaffold/specs/brief.md`
- Test: `scaffold/dev/tests/test_specs.py`

**Interfaces:**
- Consumes: the manifest keys and gates of Tasks 1 and 2, the check's lines from Task 4, the fixed text of Task 6.

- [ ] **Step 1: Write the failing tests**

```python
def test_agents_spec_states_the_release_workflow(self):
    text = (SPECS / "agents.md").read_text()
    for phrase in ["Workflow conventions: Scaffold 2", "- **Task tier:**", "- **Release tier:**",
                   "`release/vX.Y.Z`", "never merge into `main`", "`scaffold` plugin"]:
        self.assertIn(phrase, text, phrase)
    self.assertNotIn("`release/`", section("agents.md", "Example"))

def test_roadmap_spec_names_the_new_keys_and_sub_issues(self):
    text = (SPECS / "roadmap.md").read_text()
    for name in ("`maintainer`", "`ui`", "`prepare-v0-1-0`", "`design-foundation`", *(f"`{g}`" for g in DESIGN_GATES)):
        self.assertIn(name, text, name)
    for phrase in ["task tier", "release tier", "`Protect release branches`"]:
        self.assertIn(phrase, text, phrase)

def test_documents_spec_examples_follow_the_conventions(self):
    text = (SPECS / "documents.md").read_text()
    self.assertIn("`release/v0.1.0`", text)
    self.assertNotIn("release/5-publish-v1.0.0", text)

def test_pr_spec_names_the_branch_and_the_merge_commit(self):
    text = (SPECS / "pr.md").read_text()
    self.assertIn("merge commit", text)
    self.assertNotIn("is a good name", text)          # the head branch is docs/first-session, not any docs/ name

def test_brief_spec_asks_for_the_maintainer_and_the_interface(self):
    text = (SPECS / "brief.md").read_text()
    self.assertIn("maintainer", text); self.assertIn("user interface", text)
```

`test_roadmap_spec_example_is_a_valid_manifest` already loads the spec's example, so it fails until the example has the new keys and sub-issues.

- [ ] **Step 2: Run them and see them fail**

Run: `cd scaffold && python3 -m unittest dev.tests.test_specs -v`
Expected: FAIL.

- [ ] **Step 3: Rewrite the specs**

- **`agents.md`.** The workflow section's required content becomes spec 6.7's: the branch model of 6.1; a task pull request per sub-issue, into the release branch; that agents merge task pull requests only inside a leg run by the `scaffold` plugin, and never merge into `main` or approve anything; the metadata of 6.2 and 6.3; when a sub-issue and an epic close; the two tier lines in the exact form Task 4 checks, saying the scaffold sub-issue adds the project's checks to each; that legs, audits and releases run through the plugin; and the line `Workflow conventions: Scaffold 2`. Lendwell's example and the Copilot quick reference follow. "What the check looks for" names the new lines.
- **`roadmap.md`.** The `[project]` table gains `maintainer` and `ui`. A section for the release-preparation sub-issue: last in every phase, key `prepare-v0-1-0` for `v0.1.0`, area `devops`, holding only the version and the README's status. A section for the design-foundation sub-issue, required when `ui` is true, with its five gates and where it sits. The scaffold gates `ci` and `required_checks` are reworded for the two tiers and the two rulesets. The validation rules, the example manifest and its issue numbers follow; the final phase's "Publish v1.0.0" becomes "Prepare v1.0.0", and the text says the release itself follows the maintainer's merge.
- **`documents.md`.** The atomicity section and the branch examples follow 6.1: a `release/v0.1.0` example, a `chore/<n>-prepare-v0.1.0` example, and the note that every example but the release branch targets the release branch. The title examples add `chore(devops): release v0.1.0`.
- **`pr.md`.** The head branch is `docs/first-session`. The owner merges the docs pull request with a merge commit, the only method `Protect main` allows.
- **`brief.md`.** The playback includes the maintainer's GitHub login and whether the product has a user interface, each asked only if the brief leaves it open.
- Every "See also" link to `edward-sf/baas.to` stays pinned to its commit; `test_baas_links_are_pinned` holds.

- [ ] **Step 4: Run the suite, commit**

Run: `scaffold/dev/run-tests`
Expected: OK.

```bash
git add scaffold/specs scaffold/dev/tests/test_specs.py
git commit -m "docs: describe the release conventions in the specs"
```

### Task 8: `init` removes the plugin, and the playbook and READMEs follow

**Files:**
- Modify: `scaffold/firstsession/paths.py`, `scaffold/firstsession/lifecycle.py`, `scaffold/dev/tests/helpers.py`
- Modify: `scaffold/PLAYBOOK.md`, `README.md`, `scaffold/dev/README.md`, `scaffold/dev/specs/2026-12-09-first-session-design.md`
- Test: `scaffold/dev/tests/test_lifecycle.py`, `scaffold/dev/tests/test_playbook.py`

**Interfaces:**
- Produces: `Paths.plugin` (`<root>/plugin`) and `Paths.marketplace` (`<root>/.claude-plugin`). `helpers.SKIPPED` also skips `plugin/` and `.claude-plugin/`, so a test instance looks like one after `init`.

- [ ] **Step 1: Write the failing tests**

```python
# test_lifecycle.py, class Init — setUp also creates the two directories before its commit:
#   for d in (self.p.plugin, self.p.marketplace): d.mkdir(); (d / "x.json").write_text("{}")
def test_init_removes_the_plugin_and_its_marketplace(self):
    with captured():
        self.assertEqual(init(self.p, FakeGitHub().runner, {"GH_REPO": "octo/demo"}), 0)
    self.assertFalse(self.p.plugin.exists()); self.assertFalse(self.p.marketplace.exists())

def test_a_refused_init_keeps_them(self):
    with captured():
        self.assertEqual(init(self.p, FakeGitHub(has_issues=False).runner, {"GH_REPO": "octo/demo"}), 2)
    self.assertTrue(self.p.plugin.exists()); self.assertTrue(self.p.marketplace.exists())

# test_playbook.py
def test_the_playbook_follows_conventions_version_2(self):
    for phrase in ["`plugin/`", "`.claude-plugin/`", "maintainer", "user interface", "`Protect release branches`",
                   "`G-RULESET-RELEASE`", "merge commit", "`scaffold:leg`"]:
        self.assertIn(phrase, self.text, phrase)
    self.assertNotIn("seven settings items", self.text)

def test_the_readme_says_what_comes_after_the_first_session(self):
    readme = (PB.parents[1] / "README.md").read_text()
    for phrase in ["`scaffold` plugin", "release branch", "merge commit"]:
        self.assertIn(phrase, readme, phrase)
```

- [ ] **Step 2: Run them and see them fail**

Run: `cd scaffold && python3 -m unittest dev.tests.test_lifecycle dev.tests.test_playbook -v`
Expected: FAIL.

- [ ] **Step 3: Implement**

- `lifecycle.init` removes `paths.plugin` and `paths.marketplace` where it removes `paths.dev`, after every prerequisite has passed.
- **`PLAYBOOK.md`**, within its 220-line limit:
  - Stage 0: `init` also removes `plugin/` and `.claude-plugin/`.
  - Stage 1: the playback names the maintainer and says whether there is a user interface.
  - Stage 4: the manifest ends every phase with its release preparation, and holds the design foundation where there is an interface.
  - Stage 6: `apply` applies `Protect main` and `Protect release branches`; step 5 pushes both ruleset files.
  - Stage 7: the head branch is `docs/first-session`.
  - Stage 8: the owner merges with a merge commit; then the owner turns on the `scaffold` plugin, and feature work starts with `scaffold:leg`.
  - "When a step is refused" lists eight settings items, with `G-RULESET-RELEASE`.
- **`README.md`**: what the first session delivers names both rulesets and the merge settings of spec 6.4; a short section says what follows the first session, and that the loops are the `scaffold` plugin's, served from this repository.
- **`scaffold/dev/README.md`**: the layout gains `plugin/` and `.claude-plugin/`; the conventions list names the second ruleset and the conventions line; the organisation limitation now covers only `record --by`; the unverified list gains the ruleset fields `allowed_merge_methods` and `do_not_enforce_on_create`, the `refs/heads/release/*` condition, and creating a release branch under its ruleset.
- **The first-session design**: one line under its status says that `2026-12-17-release-workflow-design.md` changes it, and where.

- [ ] **Step 4: Run the suite, commit**

Run: `scaffold/dev/run-tests`
Expected: OK. `test_playbook.py` and `test_specs.py` hold assertions about phrases that have moved; update each to the new wording, never delete one without a replacement.

```bash
git add scaffold README.md
git commit -m "feat(tool): remove the plugin at init and follow the conventions in the playbook"
```

### Task 9: A whole first session still reaches `finish`

**Files:**
- Modify: `scaffold/dev/tests/test_e2e.py`, `scaffold/dev/tests/test_fakegh.py`
- Test: the same.

**Interfaces:**
- Consumes: everything above.

- [ ] **Step 1: Extend the end-to-end test**

In `test_e2e.py`, after `apply`, assert:

```python
state = json.loads(Path(os.environ["FAKE_GH_STATE"]).read_text())      # or the module's own way of reading the state
self.assertEqual(sorted(r["name"] for r in state["rulesets"].values()), ["Protect main", "Protect release branches"])
self.assertTrue(all(i["assignees"] for i in state["issues"].values()))
self.assertTrue((repo / "scaffold/session/protect-release.json").is_file())
```

and that the final `check` reports `G-RULESET-RELEASE` as passing. Add a second run on a private repository, where both rulesets read as not available and `finish` still succeeds.

- [ ] **Step 2: Run it**

Run: `cd scaffold && python3 -m unittest dev.tests.test_e2e dev.tests.test_fakegh -v`
Expected: PASS. If it fails, the fault is in an earlier task's code; fix it there, with a test in that task's module.

- [ ] **Step 3: Run everything, commit**

Run: `scaffold/dev/run-tests`
Expected: OK, with no warning in the output.

```bash
git add scaffold/dev/tests
git commit -m "test: run a whole first session under the release conventions"
```
