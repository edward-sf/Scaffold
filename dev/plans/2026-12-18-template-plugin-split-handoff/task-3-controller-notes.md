# Task 3: what the brief cannot tell you

Read the brief first (`task-3-brief.md` in this folder). These notes add what it cannot know. Where they differ from the brief, ask before you start.

## The state you start from

- Repository `/home/user/Scaffold`, branch `claude/awesome-wright-drg8rb`, clean. The first-session tool is `plugin/scripts/firstsession/`; it runs from the plugin against the project in the current directory. Its start and finish are in `lifecycle.py`, its tests in `dev/tests/test_lifecycle.py`.
- The suite is `dev/run-tests` and, on the floor version, `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`. Run it before you change anything and note the count.
- Until now a new repository held the tool itself, so `init` deleted the development files from it and `finish` deleted the tool. A project no longer holds any of that. This task makes `init` and `finish` say and do only what is still true.

## Decisions for this task

- **The three skeletons** in `plugin/templates/project/` are copies of today's root `AGENTS.md` (with the banner the brief gives, in place of the present one), `CLAUDE.md` and `.github/copilot-instructions.md`. The root files themselves stay as they are; a later task rewrites them.
- **The fixture's three plain files** (`dev/tests/fixtures/template/`), as a repository made from the new template would have them. Use exactly:
  - `AGENTS.md`: a heading `# Not set up yet`, a blank line, then `This repository was created from a template and its project has not been set up. Ask the owner how they want to proceed before changing anything.`
  - `CLAUDE.md`: the one line `@AGENTS.md`
  - `README.md`: a heading `# New project`, a blank line, then `This repository was created from a template. It holds baseline checks and settings that every project keeps. Replace this file with your project's own README.`
  - `.github/copilot-instructions.md` is removed from the fixture.
- **`helpers.make_instance`** stands for a repository after `init`. After its first commit it installs the three skeletons with the same function `init` uses, so every test that expects the banner or the Copilot marker still finds them.
- **The tool's own messages name its command as it now is.** Every message the tool prints that tells the reader to run `scaffold/first-session <something>` says `scaffold-first-session <something>` after this task, and every test that pins such a message changes with it. This covers all of `plugin/scripts/firstsession/`, not only `lifecycle.py`. List each changed message in your report.
- **The repository's tracked paths.** `Git.branch_files` fetches the default branch from `origin` where there is one. The scratch repositories in the tests have no `origin`, so there it reads the local branch. Give it at least one test with a real `origin` (a bare repository in a temporary folder) and one for a branch with no commit.
- **The second run of `init`.** The refusals are judged against the default branch, which the session's own work does not change, so a second run passes them. Only the skeleton step is skipped the second time.
- **What goes.** The tests that pinned the removal of `scaffold/dev/`, `plugin/` and `.claude-plugin/`, the refusal in a template repository, and the second commit of `finish`, are deleted, as the brief says. The fixture still holds `.github/workflows/first-session.yml`; `finish` leaves it alone now, and a later task removes the file and the attribute `Paths.workflow`. Keep that attribute.
- **`Paths.plugin`** and its comment go with `Paths.dev` and `Paths.marketplace`.
- **The playbook** (`plugin/specs/PLAYBOOK.md`) still describes the old start and finish. It is replaced by a skill in a later task. Change a sentence of it only where a test ties that sentence to what the tool now prints or does; say which in your report.
- **The whole first session's test** (`dev/tests/test_e2e.py`) drives `init` to `finish`. Adjust what it expects of `finish`; its other expectations stay.

- **A focused test run** is `PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.<module>` from the repository root. The brief's form, `dev/run-tests <module>`, does not work: `dev/run-tests` takes no module name and runs the whole suite.

## Checks before you report

1. `dev/run-tests`
2. `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`
3. `claude plugin validate .`
4. `git status --short` is empty after your commit.

Output must be pristine.

## Commit and report

- One commit, with the message the brief gives, ending with your session's own attribution trailer and the line `Claude-Session: https://claude.ai/code/session_012WWhN6ndUPKQKbXoAuhzLu`. Put no model name anywhere else. Do not push.
- Do not start any subagent. Do not touch `.superpowers/` except to write your report.
- Write your full report to `/home/user/Scaffold/.superpowers/sdd/2026-12-18-template-plugin-split/task-3-report.md`, in the form `implementer-rules.md` (same folder) gives, with the failing run of each new test before the change and the passing runs after.
