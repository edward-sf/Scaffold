# Task 1: what the brief cannot tell you

Read the brief first (`task-1-brief.md` in this folder). These notes add what it cannot know. Where they differ from the brief, ask before you start.

## The state you start from

- Repository `/home/user/Scaffold`, branch `claude/awesome-wright-drg8rb`, clean, at commit `e3836de`.
- Today the suite runs with `scaffold/dev/run-tests`, which changes into `scaffold/` and runs `python3 -B -m unittest discover -s dev/tests -t .`. So today `firstsession` and `dev` are importable from `scaffold/`, and the tests reach the plugin's package by inserting `plugin/scripts` into `sys.path`. Run it once before you change anything and note the count: 507 tests, OK. The same suite must pass after the move, less the two tests the brief deletes, plus the three it adds.
- The floor version is run as `cd scaffold && python3.11 -B -m unittest discover -s dev/tests -t .` today.

## Decisions for this task

- **The plan moves too.** The plan and its design are under `scaffold/dev/`, so they move to `dev/plans/` and `dev/specs/` in your commit. Your brief is a copy; keep working from it.
- **Use `git mv`** so that history follows the files. After the moves nothing may be left under `scaffold/`: delete the untracked bytecode folders (`__pycache__`) that remain, and nothing else that is untracked. If anything else is left there, stop and say what.
- **Historical documents keep their text.** Do not edit the words of anything under `dev/plans/`, `dev/specs/`, `dev/rehearsals/` or the hand-off folder `dev/plans/2026-12-17-scaffold-plugin-handoff/`, even where they name a path that has moved.
- **Living documents change only as far as a test needs in this task.** `README.md`, `plugin/README.md`, `dev/README.md`, the skills under `plugin/skills/`, the scenario files and the tooling README are rewritten in a later task. Where a test pins a sentence in one of them that states a command or a path you have moved (for example the developer README's line on how to run the tests), change that sentence and its pin together, and nothing around it. Where a test only reads a file from a place that moved, change the place the test reads.
- **The fixture** `dev/tests/fixtures/template/` is a byte-for-byte copy of the thirteen files as they are when you start: everything `git ls-files` lists outside `scaffold/`, `plugin/` and `.claude-plugin/`. The root files themselves stay where they are.
- **`make_instance`** today copies the template's own tree, tool included, into the scratch repository. After this task the scratch repository holds only the fixture's files, and the tool runs from `plugin/scripts/` against it. Tests that built paths such as `<instance>/scaffold/templates/...` or `<instance>/scaffold/first-session` now mean the plugin's files; tests that use `<instance>/scaffold/session/...` are unchanged.
- **`init` and `finish` keep their behaviour.** `init` still removes `scaffold/dev/`, `plugin/` and `.claude-plugin/` from a project that has them, and `finish` still removes `scaffold/` and the first-session workflow in two commits. A later task changes both. Their tests stay, adjusted only for where things are.
- **The scenario tooling** under `dev/skill-tests/tooling/` holds this checkout's absolute paths. Change a path there only where it names a file you moved.
- **The first-session workflow** `.github/workflows/first-session.yml`: only its `Tool tests` job changes, to run `dev/run-tests`. Leave its other job and its conditions.
- **`.superpowers/`** is the coordinator's scratch folder and is ignored by git. Do not touch it, except to write your report.

## Checks before you report

1. `dev/run-tests`
2. `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`
3. `claude plugin validate .`
4. `git status --short` is empty after your commit, and `ls scaffold` fails: the directory is gone.

Output must be pristine: no warning, no stray print.

## Commit and report

- One commit, with the message the brief gives, ending with your session's own attribution trailer and the line `Claude-Session: https://claude.ai/code/session_012WWhN6ndUPKQKbXoAuhzLu`. Put no model name anywhere else. Do not push.
- Do not start any subagent.
- Write your full report to `/home/user/Scaffold/.superpowers/sdd/2026-12-18-template-plugin-split/task-1-report.md`, in the form `implementer-rules.md` (same folder) gives, including the failing run of the new test before the change and the passing runs after.
