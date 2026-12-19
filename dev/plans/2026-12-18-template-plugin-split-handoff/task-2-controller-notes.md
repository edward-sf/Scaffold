# Task 2: what the brief cannot tell you

Read the brief first (`task-2-brief.md` in this folder). These notes add what it cannot know. Where they differ from the brief, ask before you start.

## The state you start from

- Repository `/home/user/Scaffold`, branch `claude/awesome-wright-drg8rb`, clean. Task 1 moved the tree: the first-session tool is `plugin/scripts/firstsession/`, the leg and conventions check is `plugin/scripts/scaffoldcheck/`, the tests are `dev/tests/`.
- The suite is `dev/run-tests` (508 tests, OK) and, on the floor version, `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`.

## Why this task exists

Until now the plugin had to work without the first-session tool beside it, so it carried its own copies of three things: the code that calls `gh`, the code that reads the conventions lines of `AGENTS.md`, and the ruleset and merge-setting data. Tests held each pair equal. Both tools now live in `plugin/scripts/`, so each thing is defined once and those tests go.

## Decisions for this task

- **The readers.** `scaffoldcore.agentsmd.unfenced` is the first-session tool's `sections.unfenced` (it takes a list of lines and yields `(index, line)`). The other four functions are `scaffoldcheck.record`'s, moved. `record._unfenced` goes, and its callers use `unfenced`. `firstsession.sections` imports `unfenced` from `scaffoldcore.agentsmd` for its own use.
- **What the first-session check keeps.** `check_files.tier_names(body, tier)` and `_Checker.conventions(body)` stay as that check's entry points, now built on `scaffoldcore.agentsmd`. `_read_tier`, the tier line's pattern and the tier form's text leave `check_files`.
- **Wording.** Where the two tools worded the same fault differently, the plugin's wording (today's `scaffoldcheck.record`) stays, and the first-session tests' expected text changes to it. List each such change in your report, old text and new.
- **Behaviour must not change.** Before you delete a reader, run the table `ROWS` of `dev/tests/test_conventions_agree.py` and the fence cases through both readers and keep what they yield as the expected values of the new tests. The brief's `ACCEPTED` set is what both accept today.
- **The `gh` call.** `scaffoldcore.gh` defines `Runner`, `GhMissing`, `GhError`, `Response`, `run_gh` and `call` once. `firstsession.github` and `scaffoldcheck.github` import them, so code and tests that import these names from either module keep working; neither module defines them again. Each keeps its own `GitHub` class. `Response` has `ok`, `refused` and `message`.
- **The data.** Before deleting a copy under `plugin/scripts/scaffoldcheck/data/`, check that it equals what replaces it: the two ruleset files against `plugin/templates/protect-main.json` and `protect-release.json`, and `merge-settings.json` against `firstsession.desired.MERGE_SETTINGS`. If one differs, stop and report it. `plugin/scripts/scaffoldcheck/data/shipped.sha256` stays in this task.
- **Tests that pinned the old arrangement** go with it: the class `Data`, `test_conventions_agree.py`. If another test exists only to hold two copies equal, delete it and name it in your report. Do not delete or weaken any other test.
- The Python floor test (`dev/tests/test_python_floor.py`) lists the sources it compiles; `scaffoldcore` joins them.

## Checks before you report

1. `dev/run-tests`
2. `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`
3. `claude plugin validate .`
4. `git status --short` is empty after your commit.

Output must be pristine.

## Commit and report

- One commit, with the message the brief gives, ending with your session's own attribution trailer and the line `Claude-Session: https://claude.ai/code/session_012WWhN6ndUPKQKbXoAuhzLu`. Put no model name anywhere else. Do not push.
- Do not start any subagent. Do not touch `.superpowers/` except to write your report.
- Write your full report to `/home/user/Scaffold/.superpowers/sdd/2026-12-18-template-plugin-split/task-2-report.md`, in the form `implementer-rules.md` (same folder) gives.
