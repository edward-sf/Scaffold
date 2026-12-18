# Task 8: notes from the controller

Read these after the brief. Where they differ from the brief, these notes win.

## Where you work

You are in an isolated git worktree of the repository, at commit d82451a of branch `claude/awesome-wright-drg8rb`. Work in your current directory, not in /home/user/Scaffold (your working rules name that path; for this task it is wrong). Another implementer is working in /home/user/Scaffold on other files at the same time. Commit in your worktree; do not push; do not touch /home/user/Scaffold except to read the brief, the rules and these notes, and to write your report at the path given.

## What this session does of Task 8

- Steps 1 and 2 (the failing tests, then the harness) are done in full.
- Step 3 (the rehearsal itself) is NOT done here: it needs a session with the plugin's skills and `ponytail` loaded, which this session does not have, and the skills are being written in parallel. Do not attempt it, and do not write a rehearsal note under `scaffold/dev/rehearsals/`.
- Step 4: only the `scaffold/dev/README.md` part, and only what is true now: the harness exists, what it builds, how to start a rehearsal with it, and that no leg has been rehearsed with it yet. Commit with a message that says what the commit does, for example `test: add the harness for rehearsing a leg against the fake GitHub`.

The task stays open after your commit. Say so in your report.

## What the harness must be good enough for

The rehearsal that will use it: a fresh agent is told only to run the skill `scaffold:leg` in `<dest>/repo`, with the stand-in `gh` first on its PATH. Read the approved design, sections 6.1 to 6.5 and 7.1 to 7.5 and 7.8 of `scaffold/dev/specs/2026-12-17-release-workflow-design.md`, and walk a whole leg through the fake by hand or in a test, call by call. Every call a leg makes must work against the stand-in, or be listed in your report as refused, with the route:

- reading: the repository, rulesets, the epic and its sub-issues, issues, pull requests by base and state, a pull request's reviews, check runs for a commit, labels, milestones;
- the release branch: created with plain `git push` to the origin; the fake must then know the branch exists where a pull request names it;
- a task: `POST pulls` (head, base, title, body, draft), `PATCH issues/{n}` on the pull for assignees, labels and milestone, `POST pulls/{n}/reviews` with event `COMMENT`, `PUT pulls/{n}/merge` with `merge_method=squash`, `PATCH issues/{n}` to close an issue, `POST issues/{n}/comments`;
- new issues: `POST issues` with assignees, labels and milestone, and adding one as a sub-issue of the epic;
- the release pull request: `POST pulls` as a draft into `main`, `PATCH pulls/{n}` to rewrite its body (the release record) many times, `gh pr ready <n>`;
- what must be refused or absent, so the rehearsal can prove it never happened: nothing special; a merge into `main` is recorded in the fake's `merges` like any other, and the rehearsal's pass condition reads that list.

Other points:
- The scratch repository must pass `scaffold-check conventions` (the brief's first test), so its `AGENTS.md`, workflows, rulesets and merge settings must be those of conventions version 2. Build them with the first-session tool's own code where you can (see `scaffold/dev/rehearse` and `scaffold/dev/tests/helpers.py`), not by hand-written copies that will drift.
- `scaffold-check leg` reads check runs by commit. "The fake answers every task-tier and release-tier check as passed for any commit" needs a switch in the fake, off by default so no existing test changes; say in the dev README that the rehearsal therefore proves nothing about CI.
- A squash merge through the stand-in with `FAKE_GH_ORIGIN` set must leave the origin exactly as GitHub would: one new commit on the base branch whose subject is the pull request's title followed by ` (#<number>)`, the head branch deleted when the repository's `delete_branch_on_merge` is true, and the pull request's `merged_at`, `merge_commit_sha` and head SHA right in the fake's state. A merge commit (`merge_method=merge`) must also work, since the owner's merge of the release pull request and a `chore/sync-main-` merge use it. Add tests for both beyond the brief's one.
- The planted flaw must be one a whole-repository audit would report and a review of either planned task's diff would not: it sits in code neither task touches.
- `scaffold/dev/tests/test_python_floor.py` fails when a Python entry script under `scaffold/dev/` is not in its list: add `rehearse-leg` there.
- Python 3.11 or later, standard library only. Run the suite on both: `scaffold/dev/run-tests`, and `cd scaffold && python3.11 -B -m unittest discover -s dev/tests -t .`.
- The owner's standing rule: a reader-visible wording problem is fixed when found. The dev README's new text is read by the owner.
