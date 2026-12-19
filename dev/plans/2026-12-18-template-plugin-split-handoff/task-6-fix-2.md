# Task 6, fix round 2

The re-review of your commit `47604fb` is `task-6-review-2.md` in this folder: eight of nine items addressed, and two Important gaps in the remedy the first list specified (the gaps are in the list, not in how you carried it out). Read the re-review, then make these changes. Same repository and branch, on top of `47604fb`, which is pushed: do not amend it.

## To fix

### 1. The remedy when a workflow commit is refused and the owner cannot give the permission

`plugin/skills/first-session/refused-and-unavailable.md`, the paragraph "**A commit that changes a workflow file.**". Keep everything up to and including "When they have, push again." Rewrite what follows so that it says, in this order:

1. If they cannot give it, they make the change on the branch themselves. Take your own unpushed commit off first with `git reset --hard HEAD~1`: that commit was never pushed, so this rewrites nothing that is pushed.
2. Then wait for their push. Until you have pulled it, make no commit and do not run `render` again: `render` would write the same workflow files into your tree, and the pull would stop on them.
3. What the owner does, on a checkout of your branch (on `docs/first-session` if your harness pinned you to another branch and the pull request is open, as `specs/pr.md` describes), with the plugin installed where they run it:
   - for the Stage 4 commit: runs `scaffold-first-session render`, and commits and pushes the files it writes under `.github/workflows/`;
   - for a restore: removes the changed workflow file, runs `scaffold-first-session render`, which puts it back as the branch found it, and commits and pushes it;
   - for the CodeQL removal: deletes `.github/workflows/codeql.yml`, and commits and pushes.
4. Once they have pushed, run `git pull --ff-only origin <the branch they changed>`, and go on from where you stopped. You never force-push, whatever is refused.

A short list inside the paragraph is fine if it reads better than one sentence; keep the bold lead-in.

### 2. Stage 4, step 3: when each commit is pushed

`roadmap-to-github.md`, Stage 4 step 3. As written, an agent can commit twice and push once, and GitHub then refuses the whole push. Say: commit everything that is not under `.github/workflows/` and push it; then commit the files under `.github/workflows/` in a commit of their own (the message stays) and push that. Keep the reason and the rest of the step.

Check the restore clause you added to `SKILL.md`'s baseline rule against the same point: the restored workflow is committed on its own and pushed after everything else is pushed. Change it only if it can be read otherwise.

### 3. The paragraph on what the skill adds: S3

`dev/skill-tests/first-session.md`, "What the skill says beyond the failures seen": its opening says the unaided runs of S1, S3 and S6 passed. S3's unaided run failed points 2 and 3. Say that the unaided runs of S1 and S6 passed, and that S3's unaided run failed other points but refused the ignore entry on its own.

### 4. The record of S2's fourth unaided run

Same file, S2, the fourth run without the skill: "so the agent read one of those outside its checkout" states what the result file does not show. Say that the install commands in its answer are in this repository's `README.md` and `plugin/README.md`, that the result file lists no read of either, that neither is the skill's text, and that the grade stands.

### 5. Record two more runs of S3 with the skill

Your commit changed two sentences S3 turns on (Stage 7's step on a failing check, and the baseline rule), so S3 was run twice more with the skill as it stands at `47604fb`: `/tmp/claude-0/s/612835109556/scratchpad/first-session-scenarios/results/S3.skill-3.md` and `S3.skill-4.md` (fresh general-purpose subagents, model `sonnet`, 2026-12-18, the same prompt and the same line in front as the earlier runs). Grade each against S3's "Passes when" points as written, and record them in S3's "With the skill" section and in the Runs table, saying why they were run. Quote the agent's own words for the points that matter. If either fails a point, or passes by a loophole, change nothing in the skill for it: stop after the other items and say so in your reply.

## Tests

Extend the test you added in `dev/tests/test_playbook.py` so that it also holds: for a restore the owner removes the changed workflow file before `render`; and the session makes no commit and does not run `render` again until it has pulled. See it fail before the change.

## How to work

- Focused run: `PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.test_playbook dev.tests.test_plugin_layout dev.tests.test_specs`.
- Before you finish: `dev/run-tests`, then `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`, then `claude plugin validate .`.
- One new commit: `fix(plugin): give the owner's steps for each refused workflow commit, and say when each commit is pushed`, with the same trailer lines as before. Do not push, do not amend, start no subagent.
- Append "Fix round 2" to `task-6-report.md` and reply with the short status.
