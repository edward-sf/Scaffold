# Task 4, fix round 2

The re-review is `task-4-review-2.md` in this folder: all seven findings of round 1 addressed, no new Critical or Important problem. It lists four Minor findings, two wording items and one observation outside the round's scope. They are small, and two are messages that send the reader to a fix that cannot work, so all are fixed now. Each change of behaviour gets a test that fails first.

## To fix in this round

1. **The remedy for a baseline file changed on the branch** (Minor 1, Wording 1). The message says to restore the file from the default branch. Since round 1 the file is judged against where the branch started, so where `main` has moved since, restoring from `main` still fails. The message becomes `<path> was changed on this branch; remove it and run render again`, which works, because `render` restores it from where the branch started. Change every place that states this remedy, the test pins and `plugin/specs/DELIVERABLES.md` included.
2. **No history in common** (Minor 2, Wording 2). Where `HEAD` and the default branch have no merge base, the item is UNVERIFIED with a message that fetching cannot help with. That case gets its own message: `this branch shares no history with <branch>; cut the session's branch from <branch>`. The message about fetching stays for the case where the default branch's ref cannot be read. Correct the docstring that describes these cases.
3. **Files GitHub would refuse do not pass** (Minor 3). A workflow file is not understood, and so makes nothing pass, where it has a tab in a line's indentation, or the same top-level key twice (`on:`, `jobs:`), or the same job key twice: `runs_on_release_pull_requests` answers `None` for it and `job_names` adds nothing for it. A job's `name:` whose value is a block scalar indicator (`>`, `|`) or an alias (`*…`) is not read as a name: that job adds nothing.
4. **`render` does not fall back to the plugin's copy where it could not read the start** (Minor 4). Where what the branch started from cannot be read, `render` leaves a missing baseline file missing and prints one line saying why and what to do (the same two cases as item 2). It writes the plugin's copy only where the start was read and has no such file.
5. **The three install-once files are judged against the same commit** (the observation outside the round's scope). `CONTRIBUTING.md`, `SECURITY.md` and `.github/PULL_REQUEST_TEMPLATE.md` are replaced where the file still equals the one the branch started from, not the default branch's tip.

## How to work

- Same repository, same branch, on top of your commit `0cae65f`. A focused run is `PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.<module>` for the modules you touch.
- Before you finish: `dev/run-tests`, then `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`, then `claude plugin validate .`. Output pristine.
- One new commit (do not amend), `fix(plugin): give remedies that work, and pass no workflow file GitHub would refuse`, with the same trailer lines as before. Do not push. Do not start any subagent.
- Append a section "Fix round 2" to your report file `task-4-report.md`: what you changed, the tests that cover it, the commands and their output, the failing run of each new test first.

Reply with only: the status, the commit, a one-line test summary for each Python version, and your concerns if any.
