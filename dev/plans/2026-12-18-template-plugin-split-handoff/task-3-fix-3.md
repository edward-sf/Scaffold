# Task 3, fix round 3: who makes the first commit

Round 2 passed its re-review (`task-3-review-3.md`): three of three addressed, nothing new that is Critical or Important.

One wording change remains, from the controller. Now that a first session in an empty repository reaches this refusal, the agent running the session is its reader:

```text
the default branch "main" has no commit yet; create the repository with a README, or push a first commit yourself, then run init again
```

"push a first commit yourself" tells that agent to push to `main`. Agents never push to `main`: the owner gives the repository its first commit. The message must not invite what the first session forbids.

## The change

The refusal's text becomes, exactly:

```text
the default branch "main" has no commit yet; the repository's owner gives it its first commit (adding a README on GitHub is enough), then run init again
```

Change it in `plugin/scripts/firstsession/lifecycle.py` and in the two tests that pin it (`dev/tests/test_lifecycle.py`, near lines 116 and 196). Nothing else changes. Search for any other pin of the old text outside `dev/plans/`, `dev/specs/` and `.superpowers/` and change it too if you find one; say what you found.

## How to work

- Same repository and branch, on top of `dc0f24b`. The untracked file `dev/skill-tests/first-session.md` is still not yours: stage your own files by name.
- Run `PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.test_lifecycle`, then `dev/run-tests`, then `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`, then `claude plugin validate .`.
- One new commit (do not amend): `fix(plugin): say that the owner makes an empty repository's first commit`, with the same trailer lines as before. Do not push. Do not start any subagent.
- Append "Fix round 3" to `task-3-report.md` (the diff and the test output) and reply with the short status contract.
