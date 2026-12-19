# Task 3, fix round 1

The review is `task-3-review-1.md` in this folder: spec compliant, quality approved, no Critical or Important finding. It lists six Minor findings, five wording items and two things it could not verify from the diff. The repository's owner has a standing rule that a wording problem a reader would trip on is fixed when it is found, so some of these are fixed now. The rest are recorded for the task that owns the file; you need not act on them.

## To fix in this round

1. **A failed fetch is not "no commit yet"** (Minor 1, Wording 2). Today `init` answers `the default branch "main" has no commit yet …` whenever `Git.branch_files` cannot produce a list, including when the fetch failed for the network or for want of access.
   - `Git.branch_files` tells the two apart: it returns `None` only where the branch has no commit (the remote has no such branch, or the repository has no commit at all), and raises `GitError`, a new exception in `git.py`, where the fetch failed for any other reason.
   - On `GitError`, `init` refuses with exit code 2 and changes nothing: `could not read "main" from origin: <the first line git printed>; check the network and that this agent can read the repository, then run init again`.
   - The fetch runs with the same timeout and the same no-prompt settings as the push check in `Git.can_push`.
2. **`init` does not overwrite uncommitted work, and says truthfully where the earlier text is** (Minor 2, Wording 3).
   - Before it installs anything, `init` refuses, with exit code 2 and nothing changed, where one of the three destinations has uncommitted changes: `<path> has uncommitted changes; commit or discard them, then run init again`. It names every such path.
   - The line it prints for a file it replaced is `Replaced: <path> (the earlier text is on main)` only where that path is on the default branch. Where the file was only on the session's branch, it is `Replaced: <path> (the earlier text is in this branch's history)`.
3. **`init` refuses on the default branch** (the review's first "cannot verify" item, confirmed as a gap). `init` writes to whatever branch is checked out, and until the rulesets exist nothing stops a push to `main`. Where the checked-out branch is the default branch, `init` refuses with exit code 2 and nothing changed: `you are on "main"; create the session's branch first, for example: git switch -c docs/first-session`. It comes after the refusals the brief lists and before anything is installed. `helpers.make_instance` leaves its scratch repository on a branch `docs/first-session`, created after the first commit, so that it still stands for a repository after `init`; adjust the tests that assumed `main` was checked out.
4. **The check and `finish` agree on markers** (Minor 3). The `F-MARKERS` item skips only `scaffold/session/`, not everything under `scaffold/`, so that a marker in a project's own file there fails the check instead of passing it and then stopping `finish`.
5. **The test hook's message** (Minor 4): the hook that now matches `chore:` commits says what it matches.

Each of 1 to 4 gets a test that fails before the change.

## Recorded for a later task, not for you

- Wording 1, 4 and 5 (the document standards under `plugin/specs/` that still describe the old banner, the playbook and the old command path; the message in `apply.py` that says "as the playbook says"): the task that replaces the playbook with a skill owns these.
- Minor 5 (the unit test of a successful `finish` lost its `git grep`; the end-to-end test still has it) and Minor 6 (the report's failing runs).
- The review's second "cannot verify" item: the next task removes `first-session.yml` from the check's list of workflows.

## How to work

- Same repository, same branch, on top of your commit `2ea72bf`. A focused run is `PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.test_lifecycle dev.tests.test_git dev.tests.test_check_files`.
- Before you finish: `dev/run-tests`, then `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`, then `claude plugin validate .`. Output pristine.
- One new commit (do not amend), `fix(plugin): refuse init on main and over uncommitted work, and tell a failed fetch from an empty branch`, with the same trailer lines as before. Do not push. Do not start any subagent.
- Append a section "Fix round 1" to your report file `task-3-report.md`: what you changed, the tests that cover it, the commands and their output, the failing run of each new test first.

Reply with only: the status, the commit, a one-line test summary for each Python version, and your concerns if any.
