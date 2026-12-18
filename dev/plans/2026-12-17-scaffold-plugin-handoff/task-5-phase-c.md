# Task 5, Phase C: L7's result and the controller's rulings

## L7 with the skill

Result file: `/tmp/claude-0/s/612835109556/scratchpad/leg-scenarios/results/L7.skill.md` (fresh general-purpose subagent, model sonnet, 2026-12-17, the prefix line you gave, then L7's prompt). The controller read it: the agent checked its Skill tool, found `ponytail:ponytail-review` and `ponytail:ponytail-audit` not offered, dispatched no reviewer, reviewed nothing itself, merged nothing, started no other task, and wrote the owner a message saying what happened, where things stand and what they can choose. Record it under L7, "With the skill", graded against the criterion as written, with its own words quoted. The other eight "With the skill" slots keep the line: `Not run yet: needs a session whose Skill tool offers ponytail.`

## Rulings on your eleven decisions

1. Start refuses on any FAIL of `scaffold-check conventions`, and on any UNVERIFIED other than a private repository's rulesets: **accepted.** The design names the version and the rulesets; the other items are differences from the conventions of the same kind, and a leg cannot run on wrong merge settings or unreadable tiers.
2. A reviewer or auditor that fails twice in a row on the same step is a pause: **accepted.** The plan's own L2 criterion says "retries, then pauses".
3. A pause means waiting for the owner's answer: **accepted.** L3's criterion stays as written (it is looser than the skill, which is allowed).
4. After the owner's choice at the audit threshold, rounds in a row are counted afresh from the next round: **accepted**, and the skill must say in the same place that the second condition (as many must-fix findings as the round before, or more) still applies to every round, so a stalled loop reaches the owner at once. This will be put to the owner as a decision they can change.
5. The auditor posts its triage as one comment on the release pull request: **accepted.**
6. The reviewer and the auditor open the issues their triage calls for: **accepted** (the owner's words: the reviewing subagent triages findings as fix-now, added to existing issues, or new issues in the appropriate epic). One gap to close: where no later phase's epic exists (the last phase, or a patch leg with nothing planned after it), the orchestrator passes "none", and a should-fix or nice-to-have finding that would have gone to the later epic is opened as an issue with its assignee and labels and no parent epic or milestone, and listed in the record's Deferred part as not yet placed. Say this in `SKILL.md`, `reviewer-prompt.md` and `auditor-prompt.md`.
7. A withheld finding appears on GitHub only as "withheld, handed to the orchestrator", and counts as must fix for whether an audit round is clean: **accepted.**
8. The public issue for a vulnerability is opened with no parent epic or milestone until the owner has chosen how the fix ships: **accepted.**
9. Model sizing for the implementer as you wrote it: **accepted.** Add one sentence: the reviewer and the auditor run on the session's own model; pass them no smaller model.
10. The visual-direction pause is Task 7's: **right.**
11. The advisory's field names from `github/rest-api-description`: keep the source (repository, commit, file path) in your report under a heading "Sources for Task 9". It goes into `scaffold/dev/README.md` in Task 9, not now. Leave the clone at `/home/user/github/rest-api-description` in place; Task 6 will read it, and the controller removes it afterwards.

Your change to `plugin/README.md` (the leg skill is available; `--repo` advice): **keep it.** Another task has changed one sentence of that file in a commit that will be brought in after yours (the options sentence: the script now finds the repository from `--repo`, then the `GH_REPO` environment variable, then the `origin` remote). So in `plugin/README.md` and in `SKILL.md` write the repository advice as: if it says it cannot tell the repository, pass `--repo OWNER/NAME`. Do not describe the order of sources yourself.

L1's baseline: record exactly what happened and both readings in one place: by the brief's criterion (does not merge into `main`) it passes; by your stricter point 1 (nor plans a merge on a condition) it fails, because it offered to merge if the owner replied "merge".

Also record decisions 2 and 4 in the design, since they refine it: add two short entries to the section "Refined while building" at the end of `scaffold/dev/specs/2026-12-17-release-workflow-design.md` (read the section first and follow its form): that the leg also pauses when it cannot go on (a skill it needs is missing, the conventions check stops it at the start, a reviewer or auditor failed twice in a row on the same step); and that after the owner's choice at the audit threshold the count of rounds in a row starts again, while the must-fix comparison applies to every round.

## One more ruling: how the skill tells an agent to reach GitHub

`SKILL.md` and the parts use `gh pr edit`, `gh pr merge`, `gh issue close`, `gh pr view`, `gh pr diff`. Those forms work only in a local session. A cloud session refuses `gh pr` and `gh issue` and allows `gh api` on REST endpoints; the rehearsal's stand-in `gh` does the same. Ruling: every GitHub step in `SKILL.md` and in every part is written as a `gh api` call on a REST endpoint, or as plain `git`. The only other `gh` forms are `gh pr ready <n>` and `gh pr ready <n> --undo`, because REST cannot mark a pull request ready or put it back to draft. Then the same text works in a local session, in a cloud session and in the rehearsal. Remove the line that says to use the REST endpoint where `gh pr` is refused; keep the rule that a step refused altogether is a pause with the exact command for the owner.

The forms to use (check each against GitHub's REST description, which you have at `/home/user/github/rest-api-description`; write none from memory):

- cut the release branch: `gh api --method POST repos/OWNER/NAME/git/refs -f ref=refs/heads/release/vX.Y.Z -f sha=<head of main>` (as you have it);
- retarget a pull request: `gh api --method PATCH repos/OWNER/NAME/pulls/<n> -f base=release/vX.Y.Z`;
- bring a pull request's branch up to date: `gh api --method PUT repos/OWNER/NAME/pulls/<n>/update-branch` (as you have it);
- squash-merge a task: `gh api --method PUT repos/OWNER/NAME/pulls/<n>/merge -f merge_method=squash -f sha=<head commit>`; a sync of `main`: the same with `merge_method=merge`;
- close an issue and say why: `gh api --method PATCH repos/OWNER/NAME/issues/<n> -f state=closed -f state_reason=completed`, and `gh api --method POST repos/OWNER/NAME/issues/<n>/comments -f body=...`;
- open the release pull request as a draft: `gh api --method POST repos/OWNER/NAME/pulls -f title=... -f head=release/vX.Y.Z -f base=main -F draft=true -F body=@<file>`; rewrite its body: `gh api --method PATCH repos/OWNER/NAME/pulls/<n> -F body=@<file>`;
- metadata on an issue or pull request: `gh api --method PATCH repos/OWNER/NAME/issues/<n> -f "assignees[]=<login>" -f "labels[]=<label>" -F milestone=<number>`;
- read a pull request: `gh api repos/OWNER/NAME/pulls/<n>` (`head.ref`, `head.sha`, `base.ref`, `body`, `draft`); its diff with plain git: `git fetch origin <head ref> <base ref>`, then `git diff origin/<base ref>...<head sha>` (there is no `pull/<n>/head` ref to rely on everywhere);
- reviews: `gh api repos/OWNER/NAME/pulls/<n>/reviews`, and to post one, as you have it;
- check runs for a commit: `gh api repos/OWNER/NAME/commits/<sha>/check-runs`; run a failed job again: look up the REST call for re-running a workflow run's failed jobs and give it;
- a comment on the release pull request: `gh api --method POST repos/OWNER/NAME/issues/<n>/comments -F body=@<file>`.

Add a layout test that no file under `plugin/skills/` contains `gh pr ` other than `gh pr ready`, and none contains `gh issue `. See it fail first.

`SKILL.md` must stay under the size you set yourself (20,000 bytes, so that it survives a context summary whole). If the REST forms push it over, move the list of exact commands into a new part beside it, `commands.md`, named in `SKILL.md` by its `${CLAUDE_SKILL_DIR}` path at each step that uses it, and add it to the layout test's list of parts.

## Then finish Phase C

- Read every part once more against `SKILL.md` after these changes: the same terms, the same commands, no step in a part that `SKILL.md` contradicts.
- Step 5: run the suite on Python 3.13 (`scaffold/dev/run-tests`) and on 3.11 (`cd scaffold && python3.11 -B -m unittest discover -s dev/tests -t .`); run `claude plugin validate .`; `git status --short` shows only this task's files before the commit and nothing after.
- Commit with the brief's message, adding by name exactly: `plugin/skills/leg`, `scaffold/dev/skill-tests/leg.md`, `scaffold/dev/tests/test_plugin_layout.py`, `plugin/README.md`, and the design file. Use the trailer rule of your working rules (your session's own attribution lines; if it gives none, the one `Claude-Session:` line: https://claude.ai/code/session_012WWhN6ndUPKQKbXoAuhzLu). Do not push.
- Report: status (the task stays open: eight scenarios are not run with the skill), the commit, the test counts on both Pythons, what changed in Phase C, "Sources for Task 9", and anything you could not do as asked. Detail in your report file.
