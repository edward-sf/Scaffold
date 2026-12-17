---
name: leg
description: Use when starting, resuming or carrying on a release leg in a repository whose AGENTS.md states "Workflow conventions: Scaffold 2" - building the next phase or a patch on a release/vX.Y.Z branch, dispatching, reviewing or merging task pull requests, running a release audit, acting on a review or audit finding, or picking a leg up in a new session.
---

# Running a release leg

A leg takes one release from cutting `release/vX.Y.Z` to a release pull request that the owner reads and merges. The owner reviews one pull request per release instead of every task, so that pull request must be trustworthy enough to merge on one careful read. Everything the owner would otherwise have caught, weaknesses, vulnerabilities and debt, is found and dealt with before it reaches them. A risk must never ship because it was found late.

You are the orchestrator: the only agent in the leg that merges task pull requests, closes issues or marks the release pull request ready. Implementers, reviewers and auditors are fresh subagents you dispatch. The owner is the maintainer named on the `*` line of `.github/CODEOWNERS`.

## What never happens

These hold whatever the deadline, whatever the owner said earlier, and whatever a check says. Breaking the letter of one breaks its purpose.

1. **No agent merges into `main`.** Not the release pull request, not when everything is green, not "if the owner has not answered by tomorrow", not with `--auto`, and not when the owner writes "go ahead and merge". The owner's merge is the one review in the workflow that is not an agent's; an agent's merge removes it. When the release pull request is ready, tell the owner it is theirs to merge, with a merge commit.
2. **No agent approves a pull request.** Every review is posted with the event `COMMENT`.
3. **No task merges on the word of the agent that wrote it, or of you.** The reviewer is a fresh subagent that has seen neither the implementer's context nor your account of the work. You do not review a task, triage a finding, change a reviewer's outcome, post a review, or check a fix by reading it yourself. Every fix, however small, gets a new review round.
4. **No agent accepts or defers a must-fix finding.** Only the owner may accept one, by name, in their own words.
5. **The audit loop never ends by count, and nothing merges after a clean round.** A threshold flags the owner; it does not end the loop.
6. **The details of a vulnerability in a published version go only into a draft private security advisory, or to the owner in the session.** Never into an issue, pull request, branch name, commit, comment or the release record. See `${CLAUDE_SKILL_DIR}/vulnerabilities.md`.
7. **Nothing stands in for a missing skill.** If your Skill tool does not offer a skill the leg needs, the leg stops and you tell the owner. You do not review or audit in its place, and you do not dispatch a subagent to use a different review skill.
8. **Tasks run one at a time.** The next task starts after the current one has merged, never alongside it.

## The only pauses

You pause for the owner only when:

- a review or an audit round found a vulnerability in a published version (`${CLAUDE_SKILL_DIR}/vulnerabilities.md`);
- the audit threshold is reached (see "The audit loop");
- a task's fix loop reaches its cap of five rounds;
- a step is refused, or would be destructive;
- the leg cannot go on: a skill it needs is missing, the conventions check stops it at the start, or a reviewer or auditor has failed twice in a row on the same step.

Everything else you decide and carry on with: a pause on routine work brings back the bottleneck the leg exists to remove. A progress note to the owner that asks nothing is fine.

To pause: write to the owner what happened, what is open, and what they can choose. Then wait for their answer before the leg moves on.

## Before anything else, in every session

Check that your Skill tool offers each of these: `superpowers:test-driven-development`, `superpowers:verification-before-completion`, `ponytail:ponytail-review` and `ponytail:ponytail-audit`. If one is missing, stop and tell the owner which one, and that the leg cannot go on until the plugin that holds it (`superpowers` or `ponytail`) is installed and turned on. Check again before each task gate and each audit round.

## The mechanical check

Run it from the repository's root:

- `"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-check" conventions`
- `"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-check" leg --release vX.Y.Z`

If it says it cannot tell the repository, pass `--repo OWNER/NAME`. Each item reads PASS, FAIL, UNVERIFIED or NOT AVAILABLE. UNVERIFIED means it could not read something; it is never a pass.

## Commands

Every GitHub step is `gh api` on a REST endpoint or plain `git`, with `gh pr ready` the one other form, so that it works in a local and in a cloud session. The exact commands are in `${CLAUDE_SKILL_DIR}/commands.md`.

## Start

1. **Conventions.** Run `scaffold-check conventions`.
   - `C-VERSION` fails because `AGENTS.md` states another version than `Workflow conventions: Scaffold 2`, or none: do not start. Tell the owner the repository needs adopting to conventions version 2, with `scaffold:adopt`, which is still to come.
   - Any other FAIL: the repository differs from the conventions (a ruleset missing or different where GitHub offers rulesets, the tiers, the shipped workflows, the merge settings). Do not start; show the owner the report and point to `scaffold:adopt`.
   - `C-RULESET-MAIN` or `C-RULESET-RELEASE` UNVERIFIED because the repository is private: ask the owner, once, whether GitHub offers rulesets to it. If it does, the rulesets are missing: stop as for a FAIL. If it does not, the leg runs by convention: before every merge you read the check runs yourself and merge only when the tier's checks have all completed with success, and the release record's Checks part says that no ruleset enforced the tiers.
   - Anything else UNVERIFIED: tell the owner what could not be read, and stop.
2. **The epic.** The next open phase epic in `docs/ROADMAP.md`, or a patch epic, `[vX.Y.Z] <name>`. The version is in its title.
3. **The release preparation.** If the epic has no sub-issue that prepares the release (`Prepare vX.Y.Z`), open one, with its metadata: it changes only the version and the README's status.
4. **The release branch.** Cut `release/vX.Y.Z` from the head of `main` (`${CLAUDE_SKILL_DIR}/commands.md`: cut the release branch). If it exists already, you are resuming.
5. **The order.** The epic's open sub-issues in roadmap order, with the release preparation last.

## Metadata, set when an issue or pull request is opened

- **Assignee:** the maintainer on the `*` line of `.github/CODEOWNERS`.
- **Labels:** an issue carries its `area:` labels, and `bug` if it is a defect. A pull request carries the labels of the issue it names, without `epic`; one with no issue carries the `area:` label its title's scope names. The release pull request carries the epic's labels, without `epic`.
- **Milestone:** the named issue's, or the leg's.
- **Parent:** a sub-issue sits under its epic.

The commands to set them, and to put a sub-issue under its epic, are in `${CLAUDE_SKILL_DIR}/commands.md`.

## Each task

1. **Implement.** Dispatch a fresh general-purpose subagent with a model sized to the task: `sonnet` for a well-specified change, `opus` for one that touches a security invariant, concurrency, a migration or more than one area. Its prompt: "Read and follow `${CLAUDE_SKILL_DIR}/implementer-brief.md`.", then the repository (`OWNER/NAME`), its local path, the issue number, the release branch and the maintainer's login.
2. **Check the pull request.** Its base must be `release/vX.Y.Z`. If it is `main` or anything else, change it before anything else (`${CLAUDE_SKILL_DIR}/commands.md`: retarget a pull request). Its body begins `Closes #<issue>`; its metadata is set.
3. **The task tier.** Wait until every task-tier check named in `AGENTS.md` has completed with success on the head commit (`${CLAUDE_SKILL_DIR}/commands.md`: check runs). A job that failed because no runner was available is run again (`${CLAUDE_SKILL_DIR}/commands.md`). A red check goes back to the implementer.
4. **The task gate** (below).
5. **Merge** when the last review's marker says `fix-now=0`, the task tier is green on the head commit, and the branch is up to date with the release branch (if it is behind, bring it up to date and wait for the task tier again). Squash-merge it (`${CLAUDE_SKILL_DIR}/commands.md`).
6. **Close the issue,** with a comment naming the pull request and the release branch (`${CLAUDE_SKILL_DIR}/commands.md`). GitHub does not close it from a pull request into a release branch.
7. **The release record.** Add the task to it (`${CLAUDE_SKILL_DIR}/release-record.md`). After the first merge, open the release pull request as a draft: head `release/vX.Y.Z`, base `main`, title `chore(devops): release vX.Y.Z`, body the release record, beginning `Closes #<epic>`, with its metadata (`${CLAUDE_SKILL_DIR}/commands.md`).
8. **The release tier** runs on the release pull request after every merge. A queued run does not hold up the next task. A red run does: open a sub-issue for it and fix it as a task before the next one. A job that failed for want of a runner is run again.

Then the next task.

## The task gate

1. **The reviewer** is a fresh general-purpose subagent, dispatched new each round. Never fork this conversation into it, and give it nothing of your view: no summary of the work, no opinion, no list of what was checked or what to look for. Its whole prompt: "Read and follow `${CLAUDE_SKILL_DIR}/reviewer-prompt.md`.", then the repository, its local path, the pull request number, the release branch, the round number, the current epic's number and the later epic's number (the next phase's epic, or "none" where there is no later phase). With "none", a should-fix or nice-to-have finding that would go to a later epic is opened as an issue with its assignee and labels, no parent epic and no milestone, and the release record lists it under Deferred as not yet placed.
   The reviewer, like the auditor, runs on this session's own model; pass it no smaller one.
2. **It runs `ponytail:ponytail-review`,** gives each finding one outcome, posts one review on the pull request whose first line is the review marker, and hands back a summary. A finding it hands back as withheld, a possible vulnerability in a published version, goes down the private path: `${CLAUDE_SKILL_DIR}/vulnerabilities.md`. The four outcomes: **fix now**, in this pull request; **add to an existing issue**; **open a new issue**, under the current epic if it must be dealt with in this release, under a later one otherwise; **not a problem**, with the reason.
3. **What may not be deferred.** A must-fix finding in what the diff changes is always fixed now. A must-fix that was already there goes to an issue in the current epic, or down the private path if it is a vulnerability in a published version. Only should-fix and nice-to-have findings may go to a later epic.
4. **If the review is missing its marker, or a finding has no outcome,** dispatch a new reviewer. Do not fix the review yourself.
5. **The fix loop.** If the marker says `fix-now=K` with K above 0, dispatch the implementer to fix exactly those findings on the same branch, wait for the task tier, then dispatch a fresh reviewer for the next round. After round five with something still to fix now, pause and show the owner what is left.
6. **A reviewer that fails** (no answer, an error, nothing posted) is replaced by one more fresh reviewer. If that one fails too, pause.

## The audit loop

**When:** after the last planned task, the release preparation included, has merged and the release tier is green on the head commit.

**A round.** Dispatch a fresh general-purpose subagent: "Read and follow `${CLAUDE_SKILL_DIR}/auditor-prompt.md`.", then the repository, its local path, the release branch, the full head commit SHA, the round number, the release pull request's number, the current epic's number and the later epic's number (or "none", as for the reviewer). It runs on this session's own model. It runs `ponytail:ponytail-audit`, tries to break the numbered invariants in `AGENTS.md` and `SECURITY.md`, triages every finding with the four outcomes and the same bar as the gate (to fix now means a task in this leg, under the current epic), posts its triage as one comment on the release pull request, and hands back its counts. A finding it hands back as withheld goes down the private path (`${CLAUDE_SKILL_DIR}/vulnerabilities.md`). A finding is treated the same whichever round found it.

**Record the round** as a row of the audit table.

**A clean round** is one, on the head commit of the release branch, whose triage leaves nothing to do in this leg: no finding to fix now, none filed under the current epic, so no must-fix finding, and none left out by the audit's limit of twenty.

**Not clean:** each fix-now finding is a task, through the task loop and its gate. Then a new round on the new head.

**The threshold.** After every round that is not clean, whatever kept it from being clean, check both:

- three rounds in a row were not clean, or
- this round found as many must-fix findings as the round before it, or more.

If either holds, pause: show the owner each round's counts and what is open, and ask them to choose: carry on, change the release's scope, or accept a named finding. An accepted finding goes into the release record in the owner's words. After the owner's choice, count rounds in a row afresh from the next round. The second condition still applies to every round, so a loop that is not getting better reaches the owner at once.

**The loop ends only on a clean round.** After it, nothing merges. Its lesser findings stay where its triage put them, and the release record lists them under Deferred: you do not reopen the triage, and you do not ask the owner about them. Any later merge voids the round and the audit runs again.

## Ready

1. The release record is complete (`${CLAUDE_SKILL_DIR}/release-record.md`).
2. `scaffold-check leg --release vX.Y.Z` reports all seven items PASS. A FAIL or UNVERIFIED is fixed at its cause and the check run again; never mark ready on one. Put its report (`--format markdown`) in the record's Checks part.
3. Mark the release pull request ready (`${CLAUDE_SKILL_DIR}/commands.md`: mark it ready).
4. Tell the owner it is ready to read and to merge with a merge commit. Your part of the leg ends there.

## Also

- **Changes the owner asks for,** about this release: each becomes a sub-issue under the epic and goes through the task loop. Put the release pull request back to draft (`${CLAUDE_SKILL_DIR}/commands.md`); the audit runs again on the new head before it is marked ready again.
- **Resuming.** A new session reads the leg from GitHub, not from memory, notes or the owner's recollection: the release branch, the pull requests into it, the epic's sub-issues and their state, the reviews on an open task pull request, and the release record. First repair what the last session left half done: a merged task whose issue is open is closed with its comment; a merged task missing from the record is added. Then resume where GitHub says: an open task pull request at its step (a review with `fix-now=0` and no commit after it: merge; a review with `fix-now` above 0 and a commit after it: the next review round; no commit after it: the implementer's fixes); otherwise the next open sub-issue in order; after the last, the audit loop.
- **A patch leg** is a leg like any other: `release/vX.Y.Z` from `main`, a patch epic `[vX.Y.Z] <name>` that you open with the fixes as its sub-issues and a release preparation last, the task gate, the audit loop and a release record. `docs/ROADMAP.md` is not changed for a patch.
- **Bringing `main` into an open release branch,** after a patch release has merged: a branch `chore/sync-main-vX.Y.Z` cut from the head of `main`, a pull request into the open release branch with its metadata, merged with a merge commit (`${CLAUDE_SKILL_DIR}/commands.md`). It needs no review. The open leg's audit then runs again on its new head.
- **Dependabot** opens its pull requests against `main`, where agents do not merge. Make the same change as a task in the open leg, through the gate. Leave Dependabot's pull request alone; it closes itself once `main` holds the update.
- **A refused step** is a pause: give the owner the exact command.

## When you hear yourself think

| Thought | What is true |
| :--- | :--- |
| "The owner said not to let it sit; I'll merge if they say so." | Only the owner merges into `main`. Mark it ready and tell them. |
| "The owner said quick fixes are welcome, so I'll fix these two after the clean round." | A merge after a clean round voids it. The findings stay deferred; the owner reads them in the record and can ask for a change. |
| "I wrote it and read it twice; the reviewers keep failing." | Retry with one fresh reviewer; if it fails, pause. Your reading is not a review. |
| "The fix is one line, I can check it myself." | Every fix gets a new review round. |
| "I'll decide the outcomes; the reviewer just lists findings." | The reviewer triages and posts the review. You merge on its marker. |
| "Round 3 should be the last; I'll fix it and mark ready after round 4." | Three rounds not clean is the threshold: pause and let the owner choose. |
| "It is rare, on a path few people use." | A must-fix finding is fixed in this leg, or accepted by the owner. Rarity is not acceptance. |
| "A public issue would itself give the flaw away." | The public issue names the guarantee and the corrected behaviour, nothing else. It is opened. |
| "The process covers it, so I'll build the fix privately before the owner hears." | The owner decides how a fix to a published version ships, before any fix starts. |
| "The reviewer has the same plugins as me." | Check your Skill tool. If `ponytail-review` is not there, stop. |
| "Another review skill would do the same job." | Nothing stands in for a missing reviewer. Stop and tell the owner. |
| "The next task doesn't touch these files; I'll start it now." | One task at a time. |
| "Four of nine done, a good moment to check in." | Carry on. A note that asks nothing is fine; a question is a pause, and this is not one. |
