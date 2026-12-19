# Task 4: what the brief cannot tell you

Read the brief first (`task-4-brief.md` in this folder). These notes add what it cannot know. Where they differ from the brief, ask before you start.

## The state you start from

- Repository `/home/user/Scaffold`, branch `claude/awesome-wright-drg8rb`, clean. The first-session tool is `plugin/scripts/firstsession/`, the conventions and leg check is `plugin/scripts/scaffoldcheck/`, what both share is `plugin/scripts/scaffoldcore/`. Tests are in `dev/tests/`.
- The suite is `dev/run-tests` and, on the floor version, `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`. A focused run is `PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.<module>` from the repository root; the brief's form `dev/run-tests <module>` does not work.
- Today the tool knows five files as "shipped": it holds their SHA-256 digests in `plugin/templates/shipped.sha256` and fails a project in which one differs. `scaffold-check conventions` does the same for two of them from `plugin/scripts/scaffoldcheck/data/shipped.sha256`. That breaks as soon as a project takes a Dependabot update to a pinned action in `secret-scan.yml`. This task replaces the digests with the two rules in the brief.

## Decisions for this task

- **The scratch repositories.** `helpers.make_instance` leaves its repository on the branch `docs/first-session`, created after the first commit, with `main` as the default branch; `init` refuses on the default branch. A test that needs a change on `main` commits it there and comes back.

- **The two template folders.**
  - `plugin/templates/baseline/` holds byte-for-byte copies of today's root `.github/workflows/secret-scan.yml`, `.github/workflows/codeql.yml`, `.github/dependabot.yml`, `.github/ISSUE_TEMPLATE/feature_request.yml`, `.editorconfig`, `.gitattributes` and `.gitignore`, at the same relative paths.
  - `plugin/templates/lifecycle/.github/workflows/pr-conventions.yml` is today's root file with one thing removed: in the step that validates the base branch, the `IS_TEMPLATE` environment line and the two lines that print "Base branch not checked in the template itself" and exit. Nothing else changes in it.
  - The root files under `.github/` stay exactly as they are in this task. A later task changes them.
- **The fixture** `dev/tests/fixtures/template/`: its `pr-conventions.yml` becomes a general one, which is the lifecycle file without the whole base-branch step and without the `release/v…` alternative in the head-branch pattern and its message lines. Its `first-session.yml` is removed. Its other files stay.
- **`render`** writes the lifecycle and baseline files in the same run as the files it already writes, and lists them in its output like the others.
- **The default branch's content** is read from `origin/<default branch>` as last fetched, with the default branch's name from the session's recorded repository; `check` does not fetch. Where the scratch repository has no `origin`, it reads the local branch, as `Git.branch_files` does.
- **Unverified items here are not ones the owner can confirm.** They are not added to the list of confirmable items; the way out is to fetch and check again.
- **The secret scan's trigger.** `runs_on_release_pull_requests` reads the workflow's `on:` block without a YAML parser, which the standard library does not have. Keep it small and honest: it answers `None` whenever the block is not in one of the forms the brief lists, and never guesses `True`.
- **`scaffold-check conventions`.** `C-WORKFLOWS` follows the brief's table. Two of its messages still point at files that have moved: the text `scaffold/templates/{file} in the Scaffold template repository` and `restore each from the Scaffold template`. A remedy now names the plugin's own file by its path, for example `restore it from the plugin's copy at <absolute path of the lifecycle file>`, and a ruleset's remedy names `<absolute path of plugin/templates/protect-main.json>`. Change their pins with them.
- **`dev/tests/test_shipped_files.py` becomes `dev/tests/test_workflow_files.py`.** Its digest test goes. Its tests of the pull request conventions' title, branch and base rules read the lifecycle copy, and lose the case for a template repository. Its tests that every action is pinned to a commit and every workflow declares permissions read the root `.github/workflows/`, the baseline folder and the lifecycle folder. Its test that the secret scan runs on release branches reads the baseline copy. Its tests of the root `first-session.yml`, of the banner and of the README's marker stay as they are; a later task deals with those files.
- **The test helpers** that stand for a rendered repository (`write_valid_docs`, `AppliedInstance` and the like in `dev/tests/helpers.py`) install the lifecycle file as `render` does, so the tests built on them still start from a passing check.
- **Other documents.** `plugin/specs/DELIVERABLES.md` describes each item; reword the rows that spoke of shipped files or digests to the new rules. `dev/README.md` has a known limitation about Dependabot bumps and `shipped.sha256` that a test pins: rewrite that sentence to what is now true (a bump to a pinned action no longer fails a check) and change its pin. Leave the playbook (`plugin/specs/PLAYBOOK.md`) alone unless a test ties one of its sentences to what you changed; say which in your report.
- **What goes.** `plugin/templates/shipped.sha256`, the folder `plugin/scripts/scaffoldcheck/data/`, `Paths.shipped`, `Paths.workflow`, the digest reader in `check_files.py`, and `first-session.yml` in the list of workflow files `F-PATHS` allows.

## Checks before you report

1. `dev/run-tests`
2. `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`
3. `claude plugin validate .`
4. `grep -rn "shipped.sha256\|not_shipped" plugin dev/tests` prints nothing.
5. `git status --short` is empty after your commit.

Output must be pristine.

## Commit and report

- One commit, with the message the brief gives, ending with your session's own attribution trailer and the line `Claude-Session: https://claude.ai/code/session_012WWhN6ndUPKQKbXoAuhzLu`. Put no model name anywhere else. Do not push.
- Do not start any subagent. Do not touch `.superpowers/` except to write your report.
- Write your full report to `/home/user/Scaffold/.superpowers/sdd/2026-12-18-template-plugin-split/task-4-report.md`, in the form `implementer-rules.md` (same folder) gives, with the failing run of each new test before the change and the passing runs after.
