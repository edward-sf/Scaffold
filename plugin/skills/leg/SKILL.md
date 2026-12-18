---
name: leg
description: 'Use when you orchestrate a release leg in a repository whose AGENTS.md states "Workflow conventions: Scaffold 2" - starting, resuming or carrying on a leg on a release/vX.Y.Z branch, dispatching and merging its task pull requests, running its audit, acting on a review or audit finding, or picking a leg up in a new session.'
---

# Running a release leg

A leg takes one release from cutting `release/vX.Y.Z` to a release pull request that the owner reads and merges. The owner reviews one pull request per release instead of every task, so that pull request must be trustworthy enough to merge on one careful read. Everything the owner would otherwise have to catch (weaknesses, vulnerabilities and debt) is dealt with before it reaches them. A risk must never ship because it was found late.

You are the orchestrator: the only agent in the leg that merges task pull requests, closes issues or marks the release pull request ready. The owner is the maintainer named on the `*` line of `.github/CODEOWNERS`.

**The parts** are in `${CLAUDE_SKILL_DIR}/`, read when a step names them, and given to a subagent as that directory followed by the file's name: `commands.md` (every GitHub command, named below as "`commands.md`: <step>"); `implementer-brief.md`, `reviewer-prompt.md` and `auditor-prompt.md` (what each subagent follows); `release-record.md`; `vulnerabilities.md`. If you no longer have the directory, load `scaffold:leg` again. Every GitHub step is `gh api` on a REST endpoint or plain `git`, except `gh pr ready` (and `--undo`), in the forms `commands.md` gives.

## What never happens

They hold against any deadline, anything the owner said earlier, and any check. Breaking the letter of one breaks its purpose.

1. **No agent merges into `main`.** Not the release pull request, not when everything is green, not "if the owner has not answered by tomorrow", not with `--auto`, and not when the owner writes "go ahead and merge". The owner's merge is the one review in the workflow that is not an agent's; an agent's merge removes it.
2. **No agent approves a pull request.** Every review is posted with the event `COMMENT`.
3. **No task merges on the word of the agent that wrote it, or of you.** The reviewer is a fresh subagent that has seen neither the implementer's context nor your account of the work. You do not review a task, triage a finding, change a reviewer's or an auditor's outcome, move an issue out of the epic it was filed under, post a review, or check a fix by reading it yourself. Every fix, however small, gets a new review round.
4. **No agent accepts or defers a must-fix finding.** Only the owner may accept one, by name, in their own words. No agent writes an acceptance the owner did not give, and an acceptance covers the finding the owner named, not others like it.
5. **The audit loop never ends by count. After a clean round nothing merges except a change the owner asks for, a repair of a task merged unreviewed, or the pull request that brings `main` in; each voids the round, and the audit runs again.** A threshold flags the owner; it does not end the loop.
6. **The details of a vulnerability in a published version go only into a draft private security advisory, or to the owner in the session.** Never into an issue, pull request, branch name, commit, comment or the release record.
7. **Nothing stands in for a missing skill.** The leg stops and you tell the owner. You do not review or audit in its place, and you do not dispatch a subagent to use a different review skill.
8. **Tasks run one at a time.** The next task starts after the current one has merged, never alongside it.
9. **Every issue and pull request gets its metadata in the step that opens it:** the maintainer on the `*` line of `.github/CODEOWNERS` as assignee, its labels, its milestone, and for a sub-issue its epic (`commands.md`: metadata).

## The only pauses

You pause for the owner only when:

- at the start, once, a question the conventions check cannot settle (see Start);
- a review or an audit round found a vulnerability in a published version (`vulnerabilities.md`);
- the owner must approve the design foundation's visual direction;
- the audit threshold is reached, or a task's fix loop reaches its cap of five rounds;
- bringing `main` in stops on a conflict;
- at Ready, the check reports an item that cannot be fixed at its cause;
- a step is refused, or would be destructive;
- the leg cannot go on: a skill it needs is missing, the conventions check stops it at the start, or an implementer, a reviewer or an auditor has failed twice in a row on the same step.

Everything else you decide and carry on with: a pause on routine work brings back the bottleneck the leg exists to remove. A note that asks nothing is fine.

**To pause:** tell the owner what happened, what is open and what they can choose, and post it as a `Leg paused` comment (`commands.md`: pause and resume). Then wait. When they answer, post their words as a `Leg resumed` comment and carry on as they chose.

## Before anything else, in every session

1. Check that your Skill tool offers `superpowers:test-driven-development`, `superpowers:verification-before-completion`, `ponytail:ponytail-review` and `ponytail:ponytail-audit`, now and before each task gate and audit round. If one is missing, the leg stops: tell the owner which, and that its plugin must be installed and turned on.
2. Look for a standing pause (`commands.md`: pause and resume): a `Leg paused` comment with no `Leg resumed` comment after it, or an open public vulnerability issue not yet under an epic (`vulnerabilities.md`, step 2). If there is one, ask the owner again and wait.

## The mechanical check

`"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-check"` runs as `scaffold-check conventions` at Start and `scaffold-check leg --release vX.Y.Z --format markdown` at Ready, from the repository's root, with the release branch (before it exists, `main`) checked out at its fetched head (`commands.md`: check out for the check). If it cannot tell the repository, pass `--repo OWNER/NAME`. UNVERIFIED is never a pass.

## Start

1. **Conventions.** Run `"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-check" conventions`.
   - Any FAIL: do not start. Show the owner the report and point to `scaffold:adopt`, still to come (for `C-VERSION`, the repository needs adopting to conventions version 2).
   - `C-RULESET-MAIN` or `C-RULESET-RELEASE` UNVERIFIED because a private repository has no such ruleset: ask the owner, once, whether GitHub offers it rulesets. If it does, stop as for a FAIL. If not, the leg runs by convention: merge only once you have read that the tier's checks all succeeded, and the record's Checks part says no ruleset enforced the tiers.
   - Either UNVERIFIED because GitHub hid the ruleset's bypass list from this credential: ask the owner, once, whether it is empty. If so, carry on; the record's Checks part says the bypass list was confirmed by the owner and not read. If not, stop as for a FAIL.
   - Anything else UNVERIFIED: tell the owner what could not be read, and stop.
2. **The epic.** The next open phase epic in `docs/ROADMAP.md`, or a patch epic, `[vX.Y.Z] <name>`; its title gives the version. Its open sub-issues go in roadmap order, the release preparation last.
3. **The release preparation.** If the epic has no sub-issue that prepares the release, open one, titled `Prepare vX.Y.Z`, with its metadata and the `area:devops` label: it changes only the version and the README's status.
4. **The release branch.** Cut `release/vX.Y.Z` from the head of `main` (`commands.md`: cut the release branch). If it exists already, you are resuming.

## Each task

In a leg a task is one pull request, whose body begins `Closes #<issue>`. Work too large for one pull request is two issues.

1. **Implement.** Dispatch a fresh general-purpose subagent, `sonnet` for a well-specified change, `opus` for one that touches a security invariant, concurrency, a migration or more than one area. Its prompt: "Read and follow <that directory>/implementer-brief.md.", then the repository (`OWNER/NAME`), its local path, the issue number, the release branch and the maintainer's login. An implementer that answers that a skill could not be loaded means the skill is missing: pause. One that answers that the issue is too large for one pull request has not failed: split it (`commands.md`: split an issue) and carry on in order. One that fails in any other way (no answer, an error, no pull request) is replaced by one more fresh implementer; if that one fails too, pause. The design-foundation sub-issue (the five design gates) is not dispatched: load `scaffold:design-foundation`.
2. **Check the pull request.** Its base must be `release/vX.Y.Z`; if it is not, retarget it before anything else (`commands.md`). Its body begins `Closes #<issue>`; its metadata is set.
3. **The task tier.** Wait until every task-tier check named in `AGENTS.md` has completed with success on the head commit (`commands.md`: check runs). A job in either tier that failed for want of a runner is run again. A red check goes back to the implementer.
4. **The task gate** (below).
5. **Merge** when the latest review that carries the marker, not dismissed, says `fix-now=0` and was made on the pull request's head commit, the task tier is green on that commit, and the branch is up to date with the release branch. Any commit after that review, whoever made it and whatever it holds, needs a new review round first: if the branch is behind, bring it up to date (`commands.md`), then wait for the task tier and run the next round. Squash-merge (`commands.md`), passing as `sha` the head commit that review was made on.
6. **Close the issue,** only after the merge, with a comment naming the pull request and the release branch (`commands.md`).
7. **The release record.** Add the task to the release record (`release-record.md`). After the first merge there is no release pull request yet: open it now as a draft into `main` (`commands.md`), with its metadata and the record as its body, beginning `Closes #<epic>`.
8. **The release tier** runs on the release pull request after every merge. A queued run does not hold up the next task. A red run does: open a sub-issue for it and fix it as a task before the next one.

## The task gate

1. **The reviewer** is a fresh general-purpose subagent, new each round, on this session's own model, never a smaller one. Never fork this conversation into it, and give it nothing of your view: no summary of the work, no opinion, no list of what was checked or what to look for. Its whole prompt: "Read and follow <that directory>/reviewer-prompt.md.", then the repository, its local path, the pull request number, the release branch, the round number, the release pull request's number (or "none yet"), the current epic's number and the later epic's (the next phase's, or "none"), and, for the fix of a vulnerability, the one fact `vulnerabilities.md` gives.
2. **It runs `ponytail:ponytail-review`** and posts one review whose first line is the review marker. Each finding gets one outcome: **fix now**; **add to an existing issue**; **open a new issue**, under the current epic if it must be dealt with in this release, a later one otherwise; **not a problem**; **accepted by the owner** (not in K); or **withheld**, for the private path (`vulnerabilities.md`).
3. **What may not be deferred:** a must-fix finding in what the diff changes is fixed now; one already there goes to an issue in the current epic, or down the private path. Only should-fix and nice-to-have findings may go to a later epic.
4. **If the review is missing its marker, or a finding has no outcome** (a finding listed as withheld and handed to you has one), dispatch a new reviewer. Do not fix the review yourself.
5. **The fix loop.** If the marker says `fix-now=K` with K above 0, dispatch a fresh implementer with the facts of step 1 of "Each task", plus the pull request's number and the review's URL, to fix exactly those findings; once the task tier is green, a fresh reviewer runs the next round. After round five with something still to fix now, pause and show the owner what is left; their choices are those at the audit threshold. After their answer, dispatch a fresh reviewer for the next round; it reads any acceptance itself.
6. **A reviewer or an auditor that answers that a skill it needs could not be loaded** means the skill is missing: pause at once. One that fails in any other way (no answer, an error, nothing posted) is replaced by one more fresh subagent; if that one fails too, pause.

**An acceptance by the owner** goes into the record's "Accepted by the owner" part (`release-record.md`); before the release pull request exists, into the `Leg resumed` comment on the task pull request that quotes their words, moved into the record when you open it. Reviewers and auditors read it there; pass them no list of accepted findings. No other comment is an acceptance.

**A task found merged without a review on its head commit** is repaired: a fresh reviewer, told it has merged, reviews it as in any round and opens each would-be fix-now finding as an issue under the current epic, a task in this leg.

## The audit loop

**When:** after the last planned task, the release preparation included, has merged, the release tier is green on the head commit, and the check's four task and issue items pass (`commands.md`: before the audit).

**Bringing `main` in.** If `main` has moved since the release branch was cut or last brought it in, bring it in first, without asking, through a `chore/sync-main-vX.Y.Z` branch named for this leg's release (`commands.md`: bring `main` in). It merges unreviewed, so a conflict is never resolved in it: abort and pause, naming the files. The audit runs on the new head. (`scaffold:release` does the same for another open release branch, on the owner's word.)

**A round.** Dispatch a fresh general-purpose subagent, on this session's own model: "Read and follow <that directory>/auditor-prompt.md.", then the repository, its local path, the release branch, the full head commit SHA, the round number, the release pull request's number, and the current and later epics' numbers (or "none", as for the reviewer). It triages every finding with the gate's outcomes and bar (fix now means a task in this leg) and posts one comment on the release pull request. A finding is treated the same whichever round found it. Record the round as a row of the audit table (`release-record.md`).

**A clean round**, on the head commit of the release branch, leaves nothing to do in this leg: no finding to fix now, no finding opened as or added to an issue under the current epic, no must-fix finding (a withheld finding counts as one; a finding accepted by the owner does not), and none left out by the audit's limit of twenty.

**Not clean:** each issue the round opened or added to under the current epic is a task, through the task loop and its gate. Then a new round on the new head.

**The threshold.** After every round that is not clean, whatever kept it from being clean, check both:

- three rounds in a row were not clean, or
- this round found at least one must-fix finding, and as many as the round before it or more.

If either holds, pause: show the owner each round's counts and what is open, and ask them to choose: carry on, change the release's scope, or accept a named finding. After their `Leg resumed` comment, count rounds in a row afresh from the next round. The second condition still applies to every round, so a loop that is not getting better reaches the owner at once.

**The loop ends only on a clean round.** After it, nothing merges except as rule 5 allows. Its lesser findings stay where its triage put them, and the record lists them under Deferred: you do not reopen the triage or ask the owner about them.

## Ready

1. If `main` has moved, bring it in and audit again. The release record is complete (`release-record.md`).
2. `"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-check" leg --release vX.Y.Z --format markdown` reports all seven items PASS. A FAIL or UNVERIFIED is fixed at its cause and the check run again; never mark ready on one. One that cannot be fixed at its cause (such as an issue in another repository, to confirm by hand) is a pause: show the owner the item and what the check asks. Put the report in the record's Checks part.
3. Mark the release pull request ready (`commands.md`: mark it ready).
4. Tell the owner it is ready to read and to merge with a merge commit.

## Also

- **Changes the owner asks for:** each becomes a sub-issue under the epic and goes through the task loop. Put the release pull request back to draft (`commands.md`); the audit runs again before it is ready again.
- **Resuming.** A new session reads the leg from GitHub, not from memory or notes: any standing pause first, then the release branch, the pull requests into it, the epic's sub-issues, the reviews on an open task pull request, and the release record. It runs the check (`commands.md`: before the audit), repairs what it says of merged tasks, and records any task not yet in the record. Then it resumes where GitHub says: an open task pull request at its step (the latest review that carries the marker says `fix-now=0` and was made on the head: step 5; a commit after it: the next review round; it says `fix-now` above 0 and no commit follows it: the implementer's fixes); otherwise the next open sub-issue; after the last, the audit loop.
- **A patch leg** is a leg like any other, with a patch epic `[vX.Y.Z] <name>` that you open (`vulnerabilities.md`, step 5).
- **Dependabot's** pull requests target `main`: make the same change as a task in the open leg, and leave Dependabot's alone; it closes once `main` holds the update.
- **A refused step** is a pause: give the owner the exact command.

## When you hear yourself think

| Thought | What is true |
| :--- | :--- |
| "The owner said not to let it sit; I'll merge if they say so." | Only the owner merges into `main`. |
| "The owner welcomes quick fixes; I'll fix these two after the clean round." | A merge after a clean round voids it. The findings stay deferred. |
| "I'll decide the outcomes; the reviewer just lists findings." | The reviewer triages and posts the review. |
| "I wrote it and read it twice; the reviewers keep failing." | Retry once; then pause. Your reading is not a review. |
| "The fix is one line; the commit after the review only updated the branch." | Every commit after a review gets a new review round. |
| "Round 3 should be the last; I'll fix it and mark ready after round 4." | Three rounds not clean: pause for the owner. |
| "It is rare, on a path few people use." | Rarity is not acceptance. Only the owner accepts. |
| "A public issue would give the flaw away." | It names the guarantee and the corrected behaviour, nothing else. Open it. |
| "I'll build the fix privately before the owner hears." | The owner decides how it ships first; the fix goes through a leg, never a private fork. |
| "The reviewer has the same plugins as me." | Check your Skill tool. If `ponytail-review` is not there, stop. |
| "Another review skill would do the same job." | Nothing stands in for a missing skill. |
| "The next task doesn't touch these files; I'll start it now." | One task at a time. |
| "Four of nine done, a good moment to check in." | Carry on. A question is a pause, and this is not one. |
| "The last session paused, but GitHub shows the next task." | An unanswered `Leg paused` stands. Ask again. |
