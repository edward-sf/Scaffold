# Task 4, fix round 1

The review is `task-4-review-1.md` in this folder: spec compliant, quality needs fixes. One Important finding, six Minor, five wording items. The items below are to be fixed now. Each change of behaviour gets a test that fails first.

## To fix in this round

1. **Only a job's name counts as a job name** (Important 1). The brief told you to count every `name:` line, and that was wrong: a workflow named "Secret scan" whose job was renamed still passes, while on GitHub the required check would never report. The design asks for "a job named `Secret scan`". `scaffoldcore.workflows.job_names(root)` returns the check names of the jobs only: for each job under the top-level `jobs:` key, the value of the `name:` that is that job's own (one level inside the job), or the job's key where it has none. A workflow's own `name:`, a step's `name:` and any other `name:` do not count. Where it cannot read a file's `jobs:` block it adds nothing for that file. Tests: the workflow named "Secret scan" with a job named otherwise fails both checks; a job with no `name:` is known by its key; a step named "Secret scan" does not count.
2. **`runs_on_release_pull_requests` never guesses** (Minor 1). Where the body under `pull_request:` holds anything it did not read (list items with no key, the same key twice, a key it does not know), the answer is `None`.
3. **A `types:` filter** (Minor 2). A `pull_request` with `types:` runs on a new pull request and on each push to it only where the list holds both `opened` and `synchronize`. Where `types:` is there and holds both, it is not a restriction for this question; where it lacks one of them, or cannot be read, the answer is `None`.
4. **The hygiene message says what the file was compared with** (Minor 3, Wording 2): `<path> lost lines it had on <branch>` where the base was the default branch's file, and `<path> lost lines it had in the plugin's copy` where the base was the plugin's copy.
5. **`render` restores a baseline file from where it came** (Minor 4, Minor 5). Where a baseline file is missing from the working tree and the default branch has it, `render` writes the default branch's bytes, not the plugin's copy; only where the default branch has none does it write the plugin's copy. Tests: a baseline file deleted on the session's branch fails the check, and after `render` it is back with the default branch's bytes and the check passes; and one test of `Git.branch_file` against a real `origin` (a bare repository in a temporary folder).
6. **"Unchanged on this branch" is judged against where the branch started** (Wording 1). Today a baseline file is compared with the tip of the default branch as last fetched, so a Dependabot update that reaches `main` after the session's branch was cut makes the check blame the session's branch. Compare instead with the file at the merge base of `HEAD` and the default branch (`git merge-base HEAD <the default branch's ref>`): that is the file as the branch found it. `render` in item 5 restores from the same commit. Where there is no merge base, treat the default branch as unreadable (UNVERIFIED, as now). Tests: a baseline file that changes on `main` after the branch was cut still passes on the branch; one changed on the branch still fails. Then make the sentence in `dev/README.md` about Dependabot bumps true and exact: a bump to a pinned action no longer fails a check, because a baseline file is compared with what the session's branch started from; change its pin with it.
7. **The stray comma** in the fixture's `pr-conventions.yml` (Minor 6).

## Recorded for a later task, not for you

- Wording 3 (the developer README's layout tree): the task that rewrites that README.
- Wording 4 and 5 ("shipped workflows" and the second commit of `finish`, in the playbook and `plugin/specs/pr.md`): the task that replaces the playbook with a skill.
- The review's "cannot verify" items need nothing from you.

## How to work

- Same repository, same branch, on top of your commit `862a229`. A focused run is `PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.<module>` for the modules you touch.
- Before you finish: `dev/run-tests`, then `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`, then `claude plugin validate .`. Output pristine.
- One new commit (do not amend), `fix(plugin): count only job names, judge a baseline file against where the branch started, and never guess a trigger`, with the same trailer lines as before. Do not push. Do not start any subagent.
- Append a section "Fix round 1" to your report file `task-4-report.md`: what you changed, the tests that cover it, the commands and their output, the failing run of each new test first.

Reply with only: the status, the commit, a one-line test summary for each Python version, and your concerns if any.
