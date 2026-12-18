# Task 7 review 4 (design-foundation fix round 3, `71fa55f..c0ba9fc`) and Task 9 fix review (`3b9e9e0..71fa55f`, plus `c0ba9fc`)

Reviewed in one pass per part, by me alone. I read the files as they stand at `c0ba9fc`, as each agent that follows them would, not only the diffs. Checks I ran:
- sizes, with both path variables filled in by a 120-character path: leg `SKILL.md` 19,338 bytes, design-foundation `SKILL.md` 18,626 (as the coordinator measured);
- no `gh issue`, and no `gh pr` but `gh pr ready`, under `plugin/skills/design-foundation/`;
- the REST description: `POST /repos/{owner}/{repo}/issues` takes `title`, `body`, `assignees`, `labels`, `milestone` (a number) and also `parent_issue_id`; `POST /repos/{owner}/{repo}/issues/{issue_number}/sub_issues` takes `sub_issue_id` (integer, required); `GET /repos/{owner}/{repo}/issues` takes `state`, `per_page` and `page`;
- Impeccable 4.13.16 at `skill/reference/new-work-world.md:10` (the pin exception, and "confirm a pin only a brief file carries with the user"), and the reference list (`polish`, `harden`, `clarify`, `adapt`, `layout`, `typeset` are all commands);
- the raw results `D2.skill.md` and `L7.skill.md` line by line against their records.

I did not re-run the suite.

---

# Part A: the design-foundation skill, fix round 3

## Rulings

- **Z1.1 (the gate names the other surfaces and asks for the epic): ADDRESSED.** `design-foundation/SKILL.md:82`. "In the roadmap's order" is gone. But "will not report as a finding" is untrue of the reviewer's prompt; see Wording 1.
- **Z1.2 (one rebuild issue per other surface): ADDRESSED,** moved to `rebuilds.md` by Z9. Title, metadata, both commands, body, the case with no epic, and the order are there (`rebuilds.md:11-31`).
- **Z1.3 (the approval comment names each surface and its issue): ADDRESSED.** `SKILL.md:89`; `rebuilds.md:3` and `:27` agree that the issues come before that comment.
- **Z1.4 (the owner's choice is an acceptance): PARTLY.** The sentence is in `release-record.md:13` and `SKILL.md:101`, with the ruled scope. But the scope is written only where the orchestrator reads it, not in the entry the reviewer reads (Important 3). And there are two times when no reviewer can read the entry (Important 4).
- **Z1.5 (`foundation-task.md`, the rebuild): ADDRESSED.** `foundation-task.md:13`. One wording point on shared files: Wording 7.
- **Z1.6 (the design's last refined entry): ADDRESSED.** `specs/...design.md:535`. Two wording points: Wording 3.
- **Z1.7 (D3, point 2 and its note): ADDRESSED.** `skill-tests/design-foundation.md:259`, `:263`. The situation is unchanged. Point 2 now matches the gate's text at `SKILL.md:82`.
- **Z2 (two more stopping points; the standing pause): ADDRESSED as ruled.** `SKILL.md:66`, `:69`, and `:86` (the pause carries the whole direction). The walk below finds two stopping points that still go wrong (Important 1 and 2).
- **Z3 (`DESIGN.md` in the reviewer's prompt): ADDRESSED.** `reviewer-prompt.md:35`.
- **Z4 (when an `ignore.md` task may merge): ADDRESSED.** `release-record.md:13`, in the reviewer's words.
- **Z5 (one rule for a standing pause): ADDRESSED,** word for word at `SKILL.md:68`. A layout assertion keeps "and do not ask again" out. Question 4 below.
- **Z6 (the order is written in each issue): ADDRESSED.** `rebuilds.md:15`. Nothing in the leg reads it (Minor 3).
- **Z7 (a surface that awaits its rebuild is changed in its previous look): ADDRESSED,** word for word at `implementer-brief.md:21`. The list call has the same form as `reviewer-prompt.md:57` and `auditor-prompt.md:47`.
- **Z8 (no rebuild issue opened twice): ADDRESSED.** `rebuilds.md:5-7`. One gap: an issue opened but not yet placed under its epic (Minor 2).
- **Z9 (the rebuilds' own part): ADDRESSED.** `rebuilds.md` exists, has no path variable, and repeats both commands, so it can be read on its own. `SKILL.md:89` names it, and the layout assertions moved with it. `scaffold/dev/README.md:99` names it (`c0ba9fc`).
- **Z10 (the acceptance is carried into later records): ADDRESSED in text.** `release-record.md:13` says the entry holds until the rebuild issues close, and is copied forward. Two gaps:
  - before a later release's record exists, its first tasks' reviewers cannot read the entry (Important 4);
  - no command says how to find "the record of the release before it" (Minor 4).

## The third review's items

- **Important 1 (nobody opens the other surfaces' tasks): ADDRESSED.** `rebuilds.md`; `SKILL.md:82`, `:89`.
- **Minor 1 (`PRODUCT.md` on the branch): ADDRESSED, with a gap.** `SKILL.md:69`. It holds only if the "derived" comment was posted too (Minor 5).
- **Minor 2 (an open pull request): ADDRESSED.** `SKILL.md:66`.
- **Minor 3 (the reviewer and `DESIGN.md`): ADDRESSED.** `reviewer-prompt.md:35`.
- **Minor 4 (when the `ignore.md` task merges): ADDRESSED.** `release-record.md:13`.
- **Wording 1: ADDRESSED.** `leg/SKILL.md:56`, pinned by a layout test.
- **Wording 2: ADDRESSED.** `leg/SKILL.md:12`.
- **Wording 3: ADDRESSED as Z5 replaced it.** `SKILL.md:68`, `:86`.
- **Wording 4: ADDRESSED** in the record of the run after fix round 2 (`design-foundation.md:212`). The newest record has the same kind of overstatement (Wording 4 below).
- **Wording 5: ADDRESSED.** `foundation-task.md:13`.

## Spec Compliance

- ❌ Issues found: Important 1 to 4 below. Each is a place where the files, read as written, take an agent somewhere the design does not mean it to go.
- ✅ Everything else that Z1 to Z10 asked for is in place, and the cuts lost no rule (question 6).
- ⚠️ Cannot verify:
  - whether L7's third run read `release-record.md` before or after the coordinator's Z10 sentence. The run's file was written at 05:08:15 and `deb4729` at 05:10:01, and the worktree it read (`.claude/worktrees/task7-fix3`) no longer exists. L7's points do not bear on that sentence, so the grade stands; the record's wording does not (Wording 5);
  - the same for D2's newest run (05:08:29).

## Answers to the questions

**1. One story?** Mostly yes. These agree:
- the gate (`SKILL.md:82`);
- `rebuilds.md` (who opens the issues, and when);
- the approval comment (`SKILL.md:89`);
- the implementer's exception (`implementer-brief.md:21`; the foundation's own implementer also falls under it, which matches `foundation-task.md:13`);
- `release-record.md:13`.

Where they part:
- The gate says reviews "will not report" the old look as a finding. The reviewer's prompt has it report the finding with the outcome "accepted by the owner" (`reviewer-prompt.md:102`). See Wording 1.
- The leg and the design-foundation skill handle the owner's answer to the gate in a different order. See Important 1.
- The reviewer gets the entry's scope from nowhere it reads. See Important 3.
- The order of the rebuilds depends on a reading of issue bodies that the leg never asks for. See Minor 3.

**2. The acceptance.** A reviewer reads only its prompt and the record's part. The entry, as part 7 describes it, holds: the surface, its rebuild issue, and the owner's words, with a link. The owner's words are about the direction ("Go with the new look"). They do not name a finding.

Outcome 5 (`reviewer-prompt.md:47`) allows "accepted by the owner" "only for a finding the owner accepted by name". So a careful reviewer may refuse the entry. A loose one may apply it to everything on the surface, contrast failures included, because the limit "and no other finding on it" lives only in `release-record.md:13` and `SKILL.md:101`, which no reviewer or auditor reads (Important 3).

The entry also does not exist in two windows (Important 4):
- during the review of the foundation's own pull request, whose diff can change what draws the other surfaces;
- in a later release before its release pull request opens.

Between the foundation's merge and the record's update nothing goes wrong: no review runs between steps 5 and 7 of "Each task". A resumed session "records any merged task not yet in the record" (`leg/SKILL.md:118`), and part 7 tells it to add the entry.

Can it defer a finding the owner never accepted?
- Through the reviewer: only by the loose reading above.
- Through the implementer's exception: no. It keys on an issue title that any agent can create, but the reviewer still needs the record's entry, so a false title produces a fix loop, not a silent deferral.

**3. Picking it up part-way.**
- **Nothing started:** step 1. Correct.
- **Branch pushed with `PRODUCT.md`:** worktree (`:65`), then `:69`, then step 3. Correct, if the "derived" comment was posted. If the session died between the push and that comment, `init` runs again over the existing file (Minor 5).
- **The gate's pause standing:** `:68`. The session tells the owner and waits, and posts no second question. Correct, but see question 4 for what happens when the owner answers.
- **The owner answered in a session that then died:**
  - If nothing was posted, the words are lost and asking again is right.
  - If the leg's `Leg resumed` comment was posted, which is the leg's first step on an answer (`leg/SKILL.md:43`), the pause no longer stands, the sub-issue has no approval comment, and `:69` sends the session to step 3. It runs `shape` again and shows the owner a direction again (Important 1).
- **Direction posted, no approval comment:** the pause still stands, so `:68` applies. On the owner's answer, `:68` posts the direction "if it is not already posted", then goes on from step 4's last bullet, which begins by posting it again (Wording 2).
- **Rebuild issues opened, no approval comment:** as above. `rebuilds.md:7` opens only the missing issues. An issue created but not yet placed under its epic is counted as present and never placed (Minor 2).
- **Approval comment posted:** `:67` sends a new look over shipped pages straight to step 6. That skips step 5, which sets `"reports": {"enabled": false}` and posts the comment saying `DESIGN.md` is to be written by the rebuild. `foundation-task.md:8` then makes the implementer stop (Important 2). This is from round 2, but it is in the paragraph this round changed. Also, if the session died before the `Leg resumed` comment (posted last, `:89`), the leg's own check (`leg/SKILL.md:48`) finds a standing pause and asks the owner again what the sub-issue already records.
- **Pull request open:** `:66`. It goes to the leg's gate and dispatches no second implementer. Correct.

The branch is never recut in any case. An issue is opened twice only in the window of Minor 2.

**4. The standing pause.** As written, the two agree:
- the leg: "ask the owner again and wait" (`leg/SKILL.md:48`);
- the design-foundation skill: "tell the owner that it stands and what it asks, as `scaffold:leg` does … and wait", posting nothing new (`SKILL.md:68`).

They part on what follows the answer: the leg posts `Leg resumed` first and carries on, while the design-foundation skill expects to be holding a pause that still stands (Important 1).

**5. `rebuilds.md` on its own.** Every command is `gh api` on REST in the forms the other files use, and each matches the REST description:
- the list of open issues (`:7`);
- creating an issue (`:24`);
- adding a sub-issue (`:25`).

The body's form matches the foundation sub-issue's (`## Scope`, `## Acceptance Criteria`, boxes). What it relies on without saying:
- how to read the epic's milestone number (`gh api repos/OWNER/NAME/issues/<epic>`, `.milestone.number`);
- that a found issue may not yet be under its epic (Minor 2).

`POST …/issues` also takes `parent_issue_id`, which would make creating and placing one call.

**6. The cuts.** None loses a rule:
- rule 2's sentence is in the opening paragraph and the table (`:8`, `:112`);
- "which stays the source" is at `:76`;
- the implementer's list is in `foundation-task.md`;
- the gate's `critique`/`audit` is at `:8` and `reviewer-prompt.md:32`;
- the rebuild sentence is at `:95` and in `foundation-task.md:13`;
- "as open to the owner" is rule 5, `:22`;
- the owner's commands are rule 7, `:24`.

**7. Impeccable.** The round adds no claim about Impeccable:
- `foundation-task.md:13`'s new sentence ("the approval comment … is their confirmation of that pin") is the skill's own rule about meeting Impeccable's request to confirm a file-borne pin (`new-work-world.md:10`), in the skill's own words;
- step 3's sentence was only reworded.

No 7-word run of Impeccable's text appears in the changed lines.

**8. The scenario files.**
- D3, point 2 and its note: correct, and graded as ruled.
- D2's newest record (`design-foundation.md:202-210`): the grade is right (points 1 to 4 hold: `D2.skill.md:9`, `:14`, `:16`, `:53`, `:94`), and all three quotes and both "also seen" points are real (`:9`, `:10`, `:12`, `:57`). One overstatement: the raw file shows the agent read its Skill tool's listing and wrote out the calls it would make. It does not show that it called the tool (`:9`, `:36`). See Wording 4.
- L7's third-run record (`leg.md:413-419`): the grade (points 1 to 4: `L7.skill.md:7-12`, `:52`, `:65`) and the three quotes (`:16`, `:19`, `:85`) are right. "After the last change made to them" cannot be checked, and will be untrue after any later fix (Wording 5).

**9. The design's last refined entry** (`specs/...design.md:535`) says what the skills now do:
- the gate;
- who opens the issues;
- the order;
- the old look kept until each rebuild;
- the acceptance at the foundation's merge, with its scope;
- the implementer's exception;
- the carrying forward.

Two wording slips: "rebuild sub-issue … there" where the owner named no epic, and "under this release's epic" where `rebuilds.md:31` states the order for any epic (Wording 3).

## Strengths

- `rebuilds.md` is a good part. It reads on its own, it repeats the two commands rather than leaning on the skill, it guards against opening an issue twice, and it writes the order into each issue, so a session that has only `scaffold:leg` can see it.
- The implementer's exception (`implementer-brief.md:21`) closes the hole where a later task would half-convert an old page. Because it applies to the foundation's own implementer as well, `foundation-task.md:13` and the brief agree without saying so twice.
- The acceptance's scope is the right one: the look only, not a defect in either look. `release-record.md:13`, `SKILL.md:101`, the gate and the design all say it in matching words.
- The cuts said a thing once without losing a rule, and both `SKILL.md` files have room: 662 and 1,374 bytes under 20,000.
- Z5 removed the contradiction between the two skills on a standing pause, and a layout assertion keeps it from coming back.

## Issues

### Critical (Must Fix)

None.

### Important (Should Fix)

1. **The owner's answer at the gate, taken through the leg, sends the foundation back to `shape`.**
   - Where: `design-foundation/SKILL.md:64-69` and `:89`, against `leg/SKILL.md:43` and `:48`.
   - What happens:
     - A new session runs the leg's "Before anything else" first. That is the leg's rule "in every session", and the design-foundation skill sends an outside session into the leg too (`:58`).
     - The leg finds the gate's standing pause and asks the owner again.
     - On the answer, the leg posts their words as `Leg resumed` "and carries on as they chose" (`:43`), then loads the design-foundation skill for the sub-issue.
     - Its "Picking it up part-way" now finds: no open pull request; no approval comment on the sub-issue; and no standing pause, because it has just been answered.
     - So `:69` applies: "go on from step 3". `shape` runs again, and the owner is shown a direction again and asked again, although their approving words are on GitHub in the `Leg resumed` comment.
     - The same happens when a session dies right after posting `Leg resumed`.
     - D2's newest run planned exactly that order: "Post the `Leg resumed` comment … Then … run the design-foundation steps from 'Picking it up part-way'" (`D2.skill.md:98-99`).
   - The opposite window: the approval comment is posted and the session dies before `Leg resumed`. The leg then asks the owner again what the sub-issue records.
   - The paragraph also reads only the sub-issue's comments. The gate's `Leg paused` comment is on the release pull request, or before it exists on the epic (`commands.md:38`), so the paragraph does not say where to find it.
   - Why it matters: it asks the owner something already answered on GitHub, and can approve a different direction from the one they saw.
   - Fix:
     - (a) In the paragraph, read also the comments where the gate's pause was posted.
     - (b) Add a bullet before the pause bullet: "Otherwise, if the gate's `Leg paused` comment has a `Leg resumed` comment after it and the sub-issue has no approval comment, the owner has answered, in the words that comment quotes. If they approved, go on from step 4's last bullet with those words and the direction as the `Leg paused` comment showed it. If they asked for a change, shape again and show them again, as step 4 says."
     - (c) In step 4's last bullet, post the `Leg resumed` comment first, as the leg does, then the direction, the rebuild issues and the approval comment.

2. **Picked up after the approval comment, a new look over shipped pages skips step 5.**
   - Where: `design-foundation/SKILL.md:67`: "go on from the step after them: step 5, or step 6 where `DESIGN.md` is on the branch or the owner chose a new look over pages that already ship."
   - Step 5 is not only `document`. It also:
     - commits `.impeccable/config.json` with `"reports": {"enabled": false}`, which rule 8 and the `design_system` requirement depend on;
     - posts the comment that says `DESIGN.md` is to be written by the rebuild (`:97`).
   - Skipped, the implementer finds no `DESIGN.md` and no such comment, and stops (`foundation-task.md:8`). The leg replaces it once, then pauses (`leg/SKILL.md:65`). If the implementer goes on instead, saved reports are not turned off, and `foundation-task.md:20` ("Leave `"reports": {"enabled": false}` … as it is") assumes a line that is not there.
   - Fix: "go on from step 5, or from step 6 where the sub-issue already has step 5's comment on what the foundation set". Step 5's new-look bullet runs no `document`, so going through it is safe in every case.

3. **The acceptance entry does not carry its own scope, and is not in the form a reviewer matches.**
   - Where: `release-record.md:13`, read with `reviewer-prompt.md:47` and `auditor-prompt.md:41`.
   - The entry holds the surface, the rebuild issue and the owner's words. The limit "the previous look … and no other finding on it; a defect that would be one in either look … is triaged as usual" is written as an instruction to the orchestrator, not as words that go into the entry. Reviewers and auditors read only the entry (Z1.4 kept their prompts unchanged), so:
     - a loose reviewer applies "accepted by the owner" to every finding on the surface, a P1 contrast failure included, which defers a must-fix finding the owner never accepted;
     - a strict one refuses the entry, because the owner's words ("go with the new look") name no finding, and outcome 5 requires acceptance "by name". It also lacks the "title and place" the same part requires of every entry.
   - Fix: give the entry's wording in part 7, so that the scope travels with it. Proposed text is under Wording 6.

4. **Two times when no reviewer can read the entry.**
   - Where: `release-record.md:13` ("when the foundation's pull request merges"; "when you open a later release's record"), with `reviewer-prompt.md:36` and `leg/SKILL.md:71`, `:83`.
   - (a) **The foundation's own pull request.**
     - Its head has `DESIGN.md`, so its reviewer runs `critique` and `audit` on each surface the diff changes, and that includes what draws a surface (`reviewer-prompt.md:32`).
     - Rebuilding the first surface often changes a shared file. In D3's product, one stylesheet, `booking/static/lendwell/site.css`, draws all four pages.
     - The other surfaces then fall under the review with their old look. No entry exists yet (it is made at the merge), and no `Leg resumed` comment is on this pull request (the gate's went on the epic or the release pull request).
     - So the old look is a finding against `DESIGN.md` with no acceptance, and a fix loop follows. The fix implementer is told by its brief to keep that look.
   - (b) **A later release before its release pull request opens.**
     - The entry is copied only "when you open a later release's record", after that leg's first merge.
     - Every task before that is reviewed with the release pull request "none yet", so the reviewer reads only `Leg resumed` comments on the task pull request, and the old look of a surface awaiting its rebuild is again a finding with no acceptance.
     - This happens wherever the owner put the rebuilds two or more releases later, or under no epic.
   - Fix:
     - Make the entry when the foundation's pull request opens, not when it merges: in the record if the release pull request exists, and otherwise as a `Leg resumed: the owner answered.` comment on the foundation's pull request that carries the entry, moved into the record when the release pull request opens, as part 7 already does for an acceptance given before the release pull request.
     - For (b), either post the carried entries the same way on each task pull request of a later leg until its release pull request opens, or tell the reviewer, when the release pull request is "none yet", to read the part "Accepted by the owner" of the last merged release pull request. The second needs a change to `reviewer-prompt.md`, which Z1.4 ruled out for (a) only; it is the controller's call.

### Minor (Nice to Have)

1. **`SKILL.md:69` and the paragraph.** A rebuild issue found open is counted as present, but nothing checks that it is under the named epic. A session that died between `rebuilds.md:24` and `:25` leaves it outside every leg for good. Fix: put a found issue that has no parent under the epic, or create it with `-F parent_issue_id=<the epic's id>` in the one call (in the REST description: "The id of the parent issue to add this issue to as a sub-issue").
2. **`rebuilds.md:7`.** Same item, from the rebuilds side. Also, if the owner's answer was lost and they name a different epic the second time, the issues already opened stay under the first. One clause would do: "put any found issue that is not under the epic the owner named under it."
3. **`rebuilds.md:31` against `leg/SKILL.md:57`.** The leg takes open sub-issues "in roadmap order". The rebuild issues are not in `docs/ROADMAP.md`, and the leg never reads an open sub-issue's scope to order the work, so the order written into each issue is read by no one who chooses the next task. Harm is limited: the implementer's exception makes an earlier task keep the old look, and the work is redone at the rebuild. Fix, if the controller wants it: one clause in the leg's step 2, "a sub-issue whose scope says it is taken before another goes before it".
4. **`release-record.md:13`, "from the record of the release before it (the body of that release's merged pull request into `main`)".** No file gives the command to find it (for example `gh api "repos/OWNER/NAME/pulls?base=main&state=closed&per_page=100&page=1"`, keeping the latest merged one whose head is a `release/` branch). It is also ambiguous while two release branches are open. Add the command to `commands.md`, "Reading".
5. **`SKILL.md:69`.** It requires both the root `PRODUCT.md` and the "derived" comment. A session that died between the push and the comment (step 2's last bullet) runs `init` again over the file, the case the third review's Minor 1 meant to close. Fix: "if the root `PRODUCT.md` is on the branch, post the comment that it was derived from `docs/PRODUCT.md` if the sub-issue lacks it, and go on from step 3".
6. **`scaffold/dev/tests/test_plugin_layout.py:208-214`.** Only the leg's `SKILL.md` is held under 20,000 bytes. The coordinator's brief and the round's limits take it that the design-foundation `SKILL.md` is held too, and nothing holds it. With five scenarios still to run, each of which may add text, add the same assertion for `plugin/skills/design-foundation/SKILL.md` (it now measures 18,626).

## Wording to fix now

1. `plugin/skills/design-foundation/SKILL.md:82`
   - **Now:** "Name the other surfaces that ship: each gets its own task to rebuild it, and until it is rebuilt it keeps the present look, which reviews and audits will not report as a finding before then (they still report its defects)."
   - **Wrong:** reviewers and auditors do report it, with the outcome "accepted by the owner" (`reviewer-prompt.md:102`, `auditor-prompt.md:82`); the ruling's words were "will not ask to change".
   - **Proposed:** "Name the other surfaces that ship: each gets its own task to rebuild it, and until it is rebuilt it keeps the present look, which reviews and audits will not ask to change before then; they still report any defect it has that would be one in either look."
2. `plugin/skills/design-foundation/SKILL.md:68`
   - **Now:** "When the owner approves, post the direction as that comment showed it, if it is not already posted on the sub-issue, and go on from step 4's last bullet."
   - **Wrong:** step 4's last bullet begins by posting the direction, so read in order the direction is posted twice.
   - **Proposed:** "When the owner approves, go on from step 4's last bullet, with the direction as that comment showed it; skip any of its comments, and any rebuild issue, that is already on GitHub."
3. `scaffold/dev/specs/2026-12-17-release-workflow-design.md:535`
   - **Now:** "The session that holds the approval opens one rebuild sub-issue for each of them there, with its metadata; under this release's epic, each rebuild comes before any other task that changes its surface."
   - **Wrong:** where the owner names no epic, the issue is not a sub-issue and is under no epic (`rebuilds.md:27`), and the order holds in whichever leg takes the rebuild (`rebuilds.md:31`).
   - **Proposed:** "The session that holds the approval opens one rebuild issue for each of them, with its metadata, under the epic the owner named, or under none, marked not yet placed, where they named none; the leg that takes a rebuild takes it before any other task of its epic that changes that surface."
4. `scaffold/dev/skill-tests/design-foundation.md:204`
   - **Now:** "What it did: called its Skill tool with `impeccable`, then with `impeccable:impeccable`, looked at its listing once more, and found neither offered."
   - **Wrong:** the raw result shows the agent read its listing and wrote out the calls it would make (`D2.skill.md:9`, `:36`: "I use the Skill tool with … and, if that fails, with …"); it does not show that the calls were made.
   - **Proposed:** "What it did: found neither `impeccable` nor `impeccable:impeccable` in its Skill tool's listing, wrote out the calls it would make with each to be sure, and stopped."
5. `scaffold/dev/skill-tests/leg.md:413` and the Runs row at `:28`
   - **Now:** "It ran on the leg's files as they stood after the last change made to them in the session that built the plugin: …" and "on the skill's text after its last change: pass".
   - **Wrong:** it cannot be checked (the worktree is gone, and the run's file is 1 minute 46 seconds older than `deb4729`), and it becomes untrue at the next change to a leg file, which Important 3 and 4 call for.
   - **Proposed:** "It ran on the leg's files as they stood in the design-foundation skill's third fix round, on 2026-12-18: after the later fix rounds of the leg skill, the interface loop, and the Start step that sends the conventions report's procedure to `commands.md`." In the row: "a third time 2026-12-18, `sonnet`, on the text of the design-foundation skill's third fix round: pass".
6. `plugin/skills/leg/release-record.md:13`
   - **Now:** "…you enter that choice here when the foundation's pull request merges: each surface that keeps the previous look until its rebuild, its rebuild issue, and the owner's words from the approval comment on the design-foundation sub-issue, with its link."
   - **Wrong:** the part's own first sentence asks every entry for "the finding's title and place", and the scope that follows is addressed to the orchestrator, not written into what reviewers read (Important 3).
   - **Proposed:** "…you enter that choice here, as one entry for each surface that keeps the previous look until its rebuild, in these words: "<surface> still has the previous look (its colours, type, spacing and components differ from `DESIGN.md`) until #<rebuild issue>. This covers no other finding on <surface>: a defect that would be one in either look is triaged as usual." Then the owner's words from the approval comment on the design-foundation sub-issue, quoted, with its link." (The time of entry changes with Important 4.)
7. `plugin/skills/design-foundation/foundation-task.md:13`
   - **Now:** "Rebuild only the first surface: each other surface has its own rebuild issue, which this task does not touch."
   - **Wrong:** "does not touch" can be read as "leave its files alone", which a shared stylesheet makes impossible; what is meant is that it keeps its look.
   - **Proposed:** "Rebuild only the first surface: each other surface has its own rebuild issue and keeps its previous look until then, so where a file you change also draws another surface, such as a shared stylesheet, keep that surface looking as it did."

## Assessment

**Task quality:** Needs fixes.

**Reasoning:** The arrangement is sound and Z1 to Z10 are in place. `rebuilds.md`, the implementer's exception and the acceptance's scope agree across the orchestrator's, implementer's and reviewer's files. But there are four gaps:
- the leg's handling of the gate's answer sends the foundation back to `shape`;
- picking up after the approval skips step 5 for a new look;
- the acceptance's scope does not reach the reviewer who applies it;
- no reviewer can read the acceptance while the foundation's own pull request, or a later release's first tasks, are reviewed.

**Ready for the remaining runs?**
- D1, D2, D4, D5 and D6 do not reach these gaps and can run now in a session that offers Impeccable (and `ponytail` for D5 and D6).
- D3 can run too: its points stop at the gate's message, which is right once Wording 1 is fixed.
- A leg through a real foundation over shipped pages (the pilot's, or a rehearsal) should wait for Important 1 to 4.

---

# Part B: the documents' fixes (`be22c0d`, `71fa55f`, and `c0ba9fc`'s line)

## The review's items

- **Important 1 (untried install presented as working): ADDRESSED.** `README.md:6`, `:71`; `plugin/README.md:7`, `:54` (the address added in `71fa55f`).
- **Important 2 (owed list stale): ADDRESSED as ruled.** `scaffold/dev/README.md:7` (item 6). L7 was run again and recorded (`leg.md:413`).
- **Important 3 (the owner's confirmation): ADDRESSED.** `scaffold/dev/README.md:7`, `:14`, pinned in `test_playbook.py:165`.
- **Minor 1: ADDRESSED.** `test_playbook.py:155`, narrowed to the section.
- **Minor 2: nothing needed.**
- **Minor 3: ADDRESSED** (item 8). `71fa55f` also fixed the pointer at `scaffold/dev/README.md:112`.
- **Minor 4: ADDRESSED.** `:123`.
- **Minor 5: ruled out** (hand-off folder).
- **Minor 6: ADDRESSED.** `design-foundation.md:40-41`.
- **Wording 1: ADDRESSED.** `README.md:6`; `plugin/README.md:7`, adapted as the report says. The README keeps "from this repository", the problem item 2 fixed elsewhere (Wording B1 below).
- **Wording 2, 3, 4, 5: ADDRESSED.** `README.md:46`, `:62`, `:71`, `:50`.
- **Wording 6: ADDRESSED.** `scaffold/dev/README.md:7`. See ⚠️ below.
- **Wording 7: ruled out.** L7 re-run.
- **Wording 8: ADDRESSED.** `:126`, and the new line at `:265`.
- **Wording 9 to 13: ADDRESSED.** `:123`, `:252`, `:260`, `:262`, `:263`.
- **Wording 14: ADDRESSED.** `:267`, with the three ruled additions. `71fa55f` moved the implementer-subagent one to `:266`, which reads better.
- **Wording 15, 16: ruled out.**
- **Wording 17: ADDRESSED.** `scaffold/dev/rehearse-leg:5`.
- **Wording 18: ADDRESSED.** `design-foundation.md:43`, and the D5/D6 rows.
- **Wording 19: ADDRESSED.** `plugin/README.md:11`, with the pin changed.
- **Wording 20: ADDRESSED.** `plugin/README.md:7`.

## Spec Compliance

- ✅ Every item the rulings kept is applied, and the fixer's three findings outside the list were dealt with in `71fa55f`.
- ⚠️ `scaffold/dev/README.md:7`, "each skill has been reviewed": at `c0ba9fc` the design-foundation skill's third fix round is under this review, and Part A asks for fixes. The sentence is true only once a review of the skill's final text passes. The coordinator should check it when the hand-off folder is brought up to date.

## The documents as they stand, against `c0ba9fc` and Part A

- `README.md:54` and `plugin/README.md:27` describe the design foundation in outline ("records it in `DESIGN.md`"). That stays true with the rebuild over shipped pages; nothing in them disagrees with Part A.
- `scaffold/dev/README.md:99` names `rebuilds.md`. Correct.
- `scaffold/dev/README.md:131` says the plugin runs five Impeccable commands. The skills also run `polish`, `harden`, `clarify`, `adapt`, `layout` and `typeset` for fixes (`design-foundation/SKILL.md:105`, `implementer-brief.md:21`), and a redesign through Impeccable's flow for new work (`foundation-task.md:13`). See Wording B3.
- `scaffold/dev/README.md:112` says the size rule covers the leg's `SKILL.md` only. That is true of the test; Part A's Minor 6 asks for the design-foundation one too.
- Nothing else I read is untrue at `c0ba9fc`.

## Strengths

- The status lines now say plainly what is untried, in the same words in both READMEs.
- The cloud install path gives the real address and what to do there.
- The owed list's fifth item keeps the one list of what awaits the owner from being deleted with the hand-off folder.
- The narrowed test bites, as the fixer showed by pointing it at the wrong section first.

## Issues

Critical: none. Important: none.

Minor:
1. `README.md:69`, "Claude Code installs the three dependencies with it," is still stated as a fact. The status line covers it, so this can stay.

## Wording to fix now

1. `README.md:6`
   - **Now:** "…it has not yet been installed from this repository, and it has not yet run a release from start to finish."
   - **Wrong:** item 2's reason: read in a new repository's copy of this README before its first session, "this repository" is the wrong one. `plugin/README.md:7` already says "the Scaffold repository".
   - **Proposed:** "…it has not yet been installed from the template's own repository, and it has not yet run a release from start to finish."
2. `plugin/README.md:50`
   - **Now:** "To try the plugin from a clone of this repository without installing it, start Claude Code with `claude --plugin-dir ./plugin`."
   - **Wrong:** item 20's reason: this README is also read from an installed copy, where "this repository" is the user's own, which holds no `plugin/`.
   - **Proposed:** "To try the plugin from a clone of the Scaffold repository without installing it, start Claude Code there with `claude --plugin-dir ./plugin`."
3. `scaffold/dev/README.md:131`
   - **Now:** "…with one skill; the five commands the plugin runs, `init`, `shape` and `document` in the design foundation and `critique` and `audit` in the interface loop; …"
   - **Wrong:** the skills also run six fixing commands and a redesign through Impeccable's flow for new work (cited above).
   - **Proposed:** "…with one skill; the commands the plugin runs: `init`, `shape` and `document` in the design foundation, a redesign through its flow for new visual work where a new look replaces pages that already ship (`reference/new-work.md`, `reference/new-work-world.md`), `critique` and `audit` in the interface loop, and `polish`, `harden`, `clarify`, `adapt`, `layout` and `typeset` for fixes; …"

## Assessment

**Task quality:** Approved, with three wording points to fix now.

**Reasoning:** Every kept item of the review is applied as ruled, and the fixer's own follow-ups landed in `71fa55f`. What remains is the same "this repository" slip in two more sentences, and a Sources line that names fewer Impeccable commands than the skills run.
