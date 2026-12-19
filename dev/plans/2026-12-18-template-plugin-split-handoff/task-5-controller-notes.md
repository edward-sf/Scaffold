# Task 5: what the brief cannot tell you

Read the brief first (`task-5-brief.md` in this folder). These notes add what it cannot know. Where they differ from the brief, ask before you start.

## The state you start from

- Repository `/home/user/Scaffold`, branch `claude/awesome-wright-drg8rb`, clean. The first-session tool is `plugin/scripts/firstsession/`; it runs from the plugin against the project in the current directory. Earlier tasks changed its start, its finish, what it installs and how it checks files.
- The suite is `dev/run-tests` and, on the floor version, `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`. A focused run is `PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.<module>` from the repository root; the brief's form `dev/run-tests <module>` does not work.
- `dev/rehearse` builds a scratch repository, with a bare `origin` and a fake GitHub, in which a person or an agent can run a whole first session. `dev/tests/test_e2e.py` drives one from `init` to `finish`.

## Decisions for this task

- **`init` refuses on the default branch**, so a session creates its branch (`docs/first-session`) before `init`, in both starts. The test does the same.
- **The `empty` start** is a repository whose `main` holds one commit with a `README.md` alone, of two lines: a heading and one sentence. It has no workflow, no `.gitignore` and no `AGENTS.md`; the tool installs what it needs. In that start code scanning is available unless the test says otherwise, so `codeql.yml` is installed.
- **The helper names in the brief's test** (`self.first_session`, `session.finish_code`, `session.failing_items()`, `session.root`, `session.private`) are the test's own; shape them as suits the present test, which already does these steps once.
- **The docstring of `dev/rehearse`** has a sentence that runs PATH, the two variables and the guard together. Rewrite the docstring in plain sentences while you add the option, and say what each start builds. No line over 120 characters.
- **The fake GitHub and the stand-in `gh`** change only where a call the tool now makes is not served. If you add one, serve it as GitHub would, and say so in your report.
- **Three leftovers in `plugin/scripts/firstsession/render.py`**, from the last review of the task before yours: the module's docstring and `render_all`'s docstring still say the install-once files are compared with "the default branch's" file, `_baseline_bytes`'s docstring says "where the default branch had it", and the function `_equals_default_branch` is named for what it no longer does. All four now mean the commit the session's branch started from. Correct the three docstrings and rename the function (`_equals_start`), changing no behaviour.
- **A baseline file is judged against where the session's branch started** (the merge base with the default branch), and the tool reads that from `origin` as last fetched. The scratch repository has an `origin`; fetch before `check` as a session would.
- If the `empty` start shows a fault in the tool itself (something earlier tasks should have handled), do not work round it in the test: fix it test-first if it is small and plainly within what the brief's interfaces say, and otherwise stop and report it.

## Checks before you report

1. `dev/run-tests`
2. `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`
3. `claude plugin validate .`
4. `dev/rehearse --from template <a temporary folder>` and `dev/rehearse --from empty <another>` both build, and print the shell lines a session needs.
5. `git status --short` is empty after your commit.

Output must be pristine.

## Commit and report

- One commit, with the message the brief gives, ending with your session's own attribution trailer and the line `Claude-Session: https://claude.ai/code/session_012WWhN6ndUPKQKbXoAuhzLu`. Put no model name anywhere else. Do not push.
- Do not start any subagent. Do not touch `.superpowers/` except to write your report.
- Write your full report to `/home/user/Scaffold/.superpowers/sdd/2026-12-18-template-plugin-split/task-5-report.md`, in the form `implementer-rules.md` (same folder) gives.
