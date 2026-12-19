# Task 3, fix round 2: `init` in a checkout with no commit

Found after your task closed, by the work on the first-session skill's test scenarios.

## The fault

In a clone of an empty GitHub repository (no commit on GitHub, none in the checkout, the usual way to meet one), `init` prints

```text
first-session: this agent cannot push to the repository: error: src refspec HEAD does not match any; give its credential write access
```

and exits 2. The push check (`git push --dry-run origin HEAD:refs/heads/first-session-access-check`) has nothing to push, fails, and is reported as missing write access. That is false, and its remedy cannot work. `init` never reaches `the default branch "main" has no commit yet; …`, which is the refusal that applies. `test_init_refuses_a_repository_whose_main_has_no_commit` covers only a checkout that has commits and an empty `origin`.

## The change

1. **Where the checkout has no commit, `init` does not make the push check,** because there is nothing it could push, and reports no push problem from it. `Git` gains one small method that says whether the checkout has a commit (`git rev-parse --verify -q HEAD^{commit}`); name it as the file's other methods are named. The other two prerequisites in that block (the default branch's name, issues turned on) are reported as today.
2. **The refusals after it then say what is wrong.** With no change to their text:
   - `main` on `origin` has no commit: `the default branch "main" has no commit yet; create the repository with a README, or push a first commit yourself, then run init again`.
   - `origin` cannot be read: the existing `could not read "main" from origin: …` message.
3. **A checkout with no commit whose `origin` does have a `main` with commits** (for example `git init` and `git remote add`, or a clone made before the first commit was pushed) is refused too, exit 2, nothing changed, with a message that names the fix. It comes after the "not a new project" refusal and before the "you are on main" refusal:

   ```text
   this checkout has no commit, but "main" on origin has; cut the session's branch from it, for example: git switch -c docs/first-session origin/main
   ```

   Before you settle the example command, run it by hand in a scratch checkout whose unborn branch is itself named `docs/first-session` and in one whose unborn branch is `main`. `init` has just fetched `origin/main` at that point. If the command fails in either case, use the shortest command that works in both and say in your report what you ran and what git printed.

## Tests, each failing before the change

- A clone of an empty bare repository, on an unborn `docs/first-session`: `init` exits 2, stderr holds the "no commit yet" message and does not hold `cannot push`, and nothing is written (`scaffold/session/repo.json` absent, working tree unchanged).
- A checkout with no commit whose `origin` has a `main` with one commit: `init` exits 2 with the new message, nothing written.
- The push check is still made, and still reported, in a checkout that has commits (an existing test may already hold this; say which).

Use real git repositories in a temporary directory, as the file's other tests do.

## How to work

- Same repository and branch, on top of `a1dc702`. Files: `plugin/scripts/firstsession/lifecycle.py`, `plugin/scripts/firstsession/git.py`, `dev/tests/test_lifecycle.py` (and `dev/tests/test_git.py` if you test the new method there). Nothing else.
- The working tree holds one untracked file, `dev/skill-tests/first-session.md`. It belongs to another task. Do not open, change, add or commit it: stage your own files by name.
- A focused run is `PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.test_lifecycle dev.tests.test_git`.
- Before you finish: `dev/run-tests`, then `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`, then `claude plugin validate .`. Output pristine.
- One new commit (do not amend), `fix(plugin): refuse a checkout with no commit for what is wrong, not for push access`, with the same trailer lines as your earlier commits. Do not push. Do not start any subagent.
- Append a section "Fix round 2" to `task-3-report.md` in this folder: what changed, the failing output before, the passing output after, and what you ran by hand for the example command. Reply with the short status contract.
