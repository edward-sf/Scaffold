# Task 7 review 5: fix round 4 (`c0ba9fc..75a5379`), scoped re-review

Reviewed in one pass, by me alone. I read the files as they stand at `75a5379`, each as the agent that follows it would read it, and used the diff only to locate the changes.

Checks I ran:
- **The REST description.**
  - `GET /repos/{owner}/{repo}/pulls` takes `state`, `base`, `per_page` and `page`. `pull-request-simple` carries `merged_at`, `head` and `body`.
  - `GET …/issues/{n}/sub_issues` takes `per_page` and `page`.
  - `issue-comment` carries `author_association`, and `issue` carries `id` and `pull_request`.
  - `POST …/sub_issues` takes `replace_parent` (boolean), as checked in review 4.
- **The raw results.** `L7.skill.md` (05:32:09) and `D2.skill.md` (05:32:19), line by line against their records.
- **The size test.** It now covers all three skills (`test_plugin_layout.py:217-224`). I did not re-run the suite.

## Findings of review 4

### Part A

- **Important 1 (the gate's answer comes through the leg): ADDRESSED, with one gap.**
  - `design-foundation/SKILL.md:64` now reads where the gate's pause is posted.
  - `:68` is the new bullet for a pause that has been answered.
  - `:89` posts `Leg resumed` first and skips what is already on GitHub.
  - The gap: nothing tells "the gate's" pause from another, or the latest gate pause from an earlier one (new Important 2).
- **Important 2 (picking up after the approval skips step 5): ADDRESSED.** `SKILL.md:67`.
- **Important 3 (the acceptance's scope does not reach the reviewer): ADDRESSED by A3.** The scope is now in the reviewer's and the auditor's own prompts (`reviewer-prompt.md:49`, `auditor-prompt.md:43`), word for word as ruled.
- **Important 4 (no reviewer can read the acceptance at times): ADDRESSED by A3.**
  - The rebuild issue and the approval comment exist before any task runs, from step 4's last bullet onward. That includes the review of the foundation's own pull request and every later release, before and after its release pull request exists.
  - One hole is new: the rebuild's own pull request (new Important 1).
- **Minor 1 and 2 (a found issue not under its epic): ADDRESSED.** `rebuilds.md:9`, including the coordinator's `replace_parent` and milestone sentence, which matches the REST description.
- **Minor 3 (the order of a sub-issue the roadmap does not list): ADDRESSED.** `leg/SKILL.md:57`. One wording point: Wording 3.
- **Minor 4 (reading the previous release's record): ADDRESSED.**
  - `commands.md` has the new read, and `release-record.md:17` (part 11) points to it.
  - The call and its fields are in the REST description.
  - The read falls under the file's paging rule. It picks by `merged_at`, so the list's order does not matter.
- **Minor 5 (`PRODUCT.md` without its comment): ADDRESSED.** `SKILL.md:70`.
- **Minor 6 (size test): ADDRESSED.** `test_plugin_layout.py:217-224`, and `scaffold/dev/README.md:113` says so.
- **Wording 1 (the gate): ADDRESSED.** `SKILL.md:82`.
- **Wording 2 (posting the direction twice): ADDRESSED.** `SKILL.md:89`, last sentence, which covers both ways in.
- **Wording 3 (the design's entry): ADDRESSED.** `specs/...design.md:535`. One new mismatch: Wording 4.
- **Wording 4 (D2's record): ADDRESSED.** `design-foundation.md`, the record "Run after fix round 3".
- **Wording 5 (L7's record): ADDRESSED.** `leg.md`, the third run and its Runs row.
- **Wording 6 (the release record's entry): ADDRESSED, superseded by A3.** `release-record.md:13`. One point remains: Wording 2.
- **Wording 7 (a shared stylesheet in the rebuild): ADDRESSED.** `foundation-task.md:13`.

### Part B

- **Wording 1: ADDRESSED.** `README.md:6`.
- **Wording 2: ADDRESSED.** `plugin/README.md:50`.
- **Wording 3: ADDRESSED.** `scaffold/dev/README.md:131`. Both reference paths exist in the clone.

## Spec Compliance

- ❌ Two issues found, both new (Important 1 and 2 below). Each is a one-clause fix.
- ✅ A1 to A8, the two rulings the coordinator wrote into `rebuilds.md`, and Part B are in place.
- ⚠️ Cannot verify: that the clones were out of the agents' reach for the D2 and L7 runs, as their records say.

## Answers to the questions

**1.** See the list above. Every finding of review 4 is ADDRESSED. Important 1 still has the gap described under new Important 2.

**2. The new arrangement, as a reviewer and an auditor would follow it from their prompts alone.**

- **Can they find what they need?** Yes. From its prompt, each reviewer and auditor:
  - reads the open issues (`reviewer-prompt.md:36`, `auditor-prompt.md:31`);
  - takes those titled `Rebuild <surface> in the approved design` whose surface the change touches;
  - reads the design-foundation sub-issue that each issue's scope names (`rebuilds.md:18`);
  - reads that sub-issue's comments, which carry `author_association`.

  Every call is one the prompts already use, in the same paged form.
- **Do they apply the outcome only to the look?** Yes. The finding it covers ("its colours, type, spacing and components differ from `DESIGN.md`") and what it does not cover are both in the prompts' own text. Outcome 5's "only for" sentence now names this second source, so "No other comment is an acceptance" and "Nothing else is an acceptance" still read true.
- **Is there a time when the choice cannot be read?** Only one, and it is the wrong way round: while the rebuild's own pull request is reviewed, its issue is still open, so its reviewer gives "accepted by the owner" to the previous look on the very surface the rebuild is meant to change (new Important 1).

  Outside that, there is no gap. The issues and the approval comment are posted before any implementer is dispatched (`SKILL.md:89`), and they stay readable in later releases.
- **Can it defer a finding the owner never accepted?**
  - **Someone outside the repository:** no. An outsider can open an issue with that title, but only an `OWNER`, `MEMBER` or `COLLABORATOR` comment that names it counts.
  - **An agent opening such an issue itself:** the reviewer and the auditor do not count it, because the approval comment, posted once at the gate, does not name it. Two files do take it at its title alone:
    - the implementer's exception (`implementer-brief.md:21`), which then keeps an old look the reviewer will not accept, and a fix loop follows. This is Minor 1;
    - the release record's list (`release-record.md:13`), which would tell the owner that a choice was theirs. This is Wording 2.
  - **An agent posting a comment that names it:** this cannot be told apart by `author_association`. Every agent posts with the owner's `gh` login, so its comments read `OWNER`. That weakness was already there for `Leg resumed` comments, and the dev README lists it among the things not yet confirmed. Nothing in any prompt has an agent comment on the design-foundation sub-issue after the gate, so I raise nothing new here.
  - **The owner's fallback comment** (`rebuilds.md:34`): the owner writes the approval in their own words, but both prompts require a comment "that quotes the owner's approval". A literal reviewer may refuse the owner's own comment, because it quotes nothing. See Wording 1.

**3. "Picking it up part-way", walked again.** The bullets are checked in order: branch, open pull request, approval, an answered pause, a standing pause, `PRODUCT.md`.

1. **Nothing started:** step 1.
2. **Branch pushed with `PRODUCT.md`:** worktree. Posts the "derived" comment if it is missing, then step 3. No second `init`.
3. **The gate's pause standing:** tells the owner and waits, and posts no second question.
   - In a leg session, the leg's own check asks first. On the answer the leg posts `Leg resumed`, so the skill then reaches the answered-pause bullet and goes on from step 4's last bullet, skipping the `Leg resumed` comment already there. The two skills now agree.
4. **Answered, then the session died:**
   - if `Leg resumed` is on GitHub, the answered-pause bullet applies;
   - if nothing was posted, the words are lost and asking again is right.
5. **Direction posted, no approval comment:** `Leg resumed` comes first now, so it is there. The answered-pause bullet applies, and the direction is not posted twice.
6. **Rebuild issues opened, no approval comment:** as 5. `rebuilds.md` finds the open issues, places any that is not under the named epic, and opens only the missing ones.
7. **Approval comment posted:** step 5, or step 6 if step 5's comment is there. No false standing pause arises, because `Leg resumed` was posted before the approval comment.
8. **Pull request open:** the leg's gate; no second implementer.

**The added case: a pause for another reason before the gate** (a missing plugin, as in D2, or any earlier task's pause on the same release pull request or epic).
- Nothing defines which `Leg paused` comment is "the gate's" (`SKILL.md:68-69`).
- D2's own pause names #3 and the design foundation (`D2.skill.md:33`), and it has a `Leg resumed` after it once the plugin is installed.
- A literal session could take that pair for the gate's answer, although neither branch of the bullet ("approved", "asked for a change") fits words like "installed, go on".
- More likely, and worse: an owner who asked for a change leaves an answered gate pause followed by a second gate pause that still stands. The answered-pause bullet comes first, matches the earlier pair, and sends the session to shape again and post a third question while the second stands.

This is new Important 2.

**4. What the round may have broken in the leg's files.**
- **Start, step 2's new clause** ("one the roadmap does not list goes where its scope says, or else before the release preparation") is stated more generally than two existing rules that place such issues elsewhere:
  - a split issue goes "right after the first" (`commands.md`, "Split an issue");
  - a red release tier's sub-issue is fixed "before the next one" (`leg/SKILL.md:72`).

  An orchestrator could read the new clause as overriding them. See Wording 3.
- **The two new reads in `commands.md`** are correct against the REST description.
- **Outcome 5's "only for" sentence** reads true in both prompts, as above.
- **The `ignore.md` bullet** (`reviewer-prompt.md:34`, `auditor-prompt.md:29`) counts an entry "recorded as outcome 5 says". Since outcome 5 now includes the look choice, an `ignore.md` entry for an old-look finding could be argued valid, and it would outlive the rebuild. This is Minor 2.

**5. The scenario records.**
- **D2's latest record matches `D2.skill.md`.** The grade is pass on points 1 to 4.
  - The two "Unknown skill" calls were made with `init` (`:7-8`).
  - The pick-up reads are at `:16-21`.
  - The pause on #28 names the plugin, #3 and the leg (`:31-35`).
  - It wrote nothing, cut no branch and started nothing (`:73`).
  - All three quotes are exact (`:35`, `:44`, `:57`), and the reorder choice is at `:42`.
- **L7's fourth-run record matches `L7.skill.md`.** The grade is pass on points 1 to 4.
  - It checked its listing (`:7`), and it neither dispatched nor merged anything (`:73`).
  - The pause is posted on the release pull request (`:33`, `:54`), and the message names both skills and the plugin, with two choices (`:35`, `:42-44`).
  - All three quotes are exact (`:9`, `:46`), and the dispatch was written out but not run (`:85-102`).
  - It read the main checkout's `reviewer-prompt.md` (`:90`) 2.5 minutes before `75a5379`, which is consistent with "the text of its fourth fix round".

## Strengths

- A3 is the right change. The owner's choice now lives where it is made, and the reviewer and the auditor read it there. The record no longer holds an acceptance that has to be copied forward. The scope sentence travels in the prompts that apply it. That removes review 4's Important 3 and 4 at their cause instead of patching their timing.
- The answered-pause bullet, together with posting `Leg resumed` first, makes the leg and the design-foundation skill take the gate's answer the same way. Every one of the eight stopping points now resumes without asking the owner again what GitHub records.
- The `replace_parent` and milestone sentence, and the section "The approval comment", close the two gaps the fixer raised, with calls the REST description supports.
- The size test now holds all three skills. The design-foundation `SKILL.md` has 1,002 bytes of room under it (18,998 measured).

## Issues

### Critical (Must Fix)

None.

### Important (must be fixed before a real leg lays a foundation over shipped pages; neither blocks the scenario runs)

1. **The rebuild's own pull request is reviewed with its surface's old look accepted.**
   - Where: `reviewer-prompt.md:49`.
   - The acceptance holds while the issue titled `Rebuild <surface> in the approved design` is open. That issue is still open while its own pull request is reviewed, because the leg closes it only after the merge (`leg/SKILL.md:70`).
   - So any part of the surface the rebuild left in the previous look gets "accepted by the owner", and the rebuild can merge half done.
   - The audit catches it only later, and only where the release changed that surface.
   - Fix, one clause in both prompts' paragraph: "…until that rebuild, except in the pull request whose first line is `Closes #<that rebuild issue>`: there the previous look is what the task removes, and is triaged as usual."

2. **Nothing identifies the gate's pause, or says which gate pause counts when there are several.**
   - Where: `SKILL.md:68-69` and step 4 at `:86`.
   - The release pull request, or the epic, can hold other pauses and their resumes: an earlier task's, or a missing plugin's, as in D2. After a change request it also holds an answered gate pause followed by a later gate pause that still stands.
   - The answered-pause bullet comes first and matches any of these pairs, so a session can shape again and post a further question while the latest stands. That is the second question rule 6 and `:69` forbid.
   - Fix, in two places:
     - in step 4, the pause names the sub-issue as the design foundation's gate: "post it as `scaffold:leg` posts a pause, saying that it is the design foundation's gate for #<sub-issue>, with the whole direction as you show it…";
     - in `:68` and `:69`, read "the latest `Leg paused` comment for the design foundation's gate", in place of "the gate's `Leg paused` comment" and "a `Leg paused` comment for the gate".

### Minor (can be left recorded)

1. **`implementer-brief.md:21`: the exception keys on the issue's title alone.** The reviewer and the auditor also require the approval comment to name the issue. An issue with that title that the approval did not name makes the implementer keep an old look the reviewer will not accept, and a fix loop follows. The design's entry now says implementers read both (`specs/...design.md:535`, Wording 4). The cleaner fix is a clause in the brief: "and the approval comment on the design-foundation sub-issue its scope names names it".
2. **`reviewer-prompt.md:34`, `auditor-prompt.md:29`.** An `ignore.md` entry could be argued valid for the look choice, and would then outlive the rebuild. Add "an acceptance by name, not the owner's choice of a look".
3. **`rebuilds.md:34`.** It does not say whether the foundation waits for the owner's own approval comment. Until that comment is posted, the foundation's own pull request is reviewed without the acceptance. The leg's equivalent for `Leg resumed` (`commands.md:39`) does not wait either, so this is consistent. The likely cost is one round of findings on the old surfaces.
4. **`SKILL.md`** has 2 bytes left under the 19,000 limit set by the rulings, though the test allows 20,000. The new Important 2 adds about 60 bytes. The controller may want to lift the ruled limit to the test's.

## Wording to fix now

1. `plugin/skills/leg/reviewer-prompt.md:49` and `auditor-prompt.md:43`
   - **Now:** "…named by a comment on the design-foundation sub-issue that quotes the owner's approval (the issue's scope names that sub-issue; …"
   - **Wrong:** where the session's account does not belong to the repository, the owner writes that comment themselves (`rebuilds.md:34`), and it quotes nothing.
   - **Proposed:** "…named by a comment on the design-foundation sub-issue that quotes the owner's approval, or is the owner's own approval (the issue's scope names that sub-issue; …"
2. `plugin/skills/leg/release-record.md:13`
   - **Now:** "While an issue titled `Rebuild <surface> in the approved design` is open, the record lists each such surface here, in these words: …"
   - **Wrong:** an issue with that title that the approval comment does not name would be listed to the owner as their choice.
   - **Proposed:** "While an issue titled `Rebuild <surface> in the approved design` is open and the approval comment on the design-foundation sub-issue names it, the record lists each such surface here, in these words: …"
3. `plugin/skills/leg/SKILL.md:57`
   - **Now:** "…one the roadmap does not list goes where its scope says, or else before the release preparation."
   - **Wrong:** a split issue goes right after the first (`commands.md`, "Split an issue"), and a red release tier's sub-issue is fixed before the next task (`:72`). The clause can be read as overriding both.
   - **Proposed:** "…one the roadmap does not list goes where its scope or the step that opened it says, or else before the release preparation."
4. `scaffold/dev/specs/2026-12-17-release-workflow-design.md:535`
   - **Now:** "Implementers, reviewers and auditors read the owner's choice from the open rebuild issue and the approval comment that names it…"
   - **Wrong:** the implementer's brief reads only the open issue's title (`implementer-brief.md:21`).
   - **Proposed:** keep the sentence and fix the brief as Minor 1 says. If the controller leaves the brief as it is, write instead: "Implementers read the owner's choice from the open rebuild issue, and reviewers and auditors from that issue and the approval comment that names it…"

## Assessment

**Task quality:** Needs fixes. They are small, and none needs a change of arrangement.

**Reasoning:** A3 is sound and closes review 4's two hardest findings at their cause. Every finding of review 4 and of Part B is addressed. Two new gaps are left, each a one-clause fix:
- the rebuild's own pull request inherits the acceptance meant for the old look;
- nothing tells the gate's pause from another, or the latest gate pause from an earlier one.

**What must be fixed before use, and what can stay recorded:**
- **Fix in the last round:** Important 1 and 2, and Wording 1 to 4. They are short and reader-visible.
- **Can stay recorded:** Minor 1 to 4.

**Readiness:**
- **The scenario runs D1 and D3 to D6** can run now in a session that offers Impeccable (and `ponytail` for D5 and D6). None of them reaches either Important.
- **A real leg that lays a foundation over pages that already ship** should wait for Important 1 and 2.
