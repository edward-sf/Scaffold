# Task 7, fix round 4: the controller's rulings on the fourth review

The fourth review is at `/home/user/Scaffold/.superpowers/sdd/2026-12-17-scaffold-plugin/task-7-review-4.md` (review head `c0ba9fc`). Part A is the design-foundation skill's third fix round; Part B is the documents. It found rulings Z1 to Z10 in place, four Important gaps, six Minor ones and seven wording items in Part A, and three wording items in Part B. Its numbering is used here. Read it whole first. Everything below is to be done in this round.

Your round-3 work was committed as `deb4729` (with one sentence the controller added to `release-record.md`, part 7, on copying the acceptance into later records, and the records of two scenario runs). The worktree you used is gone: **work in the main checkout, `/home/user/Scaffold`,** on the branch checked out there, now at `c0ba9fc`.

## Rulings

**A1. The owner's answer at the gate, when it comes through the leg (Important 1).** Apply the reviewer's three-part fix:
- (a) "Picking it up part-way" also reads the comments where the gate's pause was posted: the release pull request, or the epic before it exists (`commands.md`: pause and resume).
- (b) A new bullet before the standing-pause bullet, in the reviewer's words: if the gate's `Leg paused` comment has a `Leg resumed` comment after it and the sub-issue has no approval comment, the owner has answered, in the words that comment quotes; if they approved, go on from step 4's last bullet with those words and the direction as the `Leg paused` comment showed it; if they asked for a change, shape again and show them again.
- (c) In step 4's last bullet, the `Leg resumed` comment is posted first, as the leg does, then the direction, the rebuild issues and the approval comment.
- Wording 2 belongs here: going on from step 4's last bullet, the session skips any of its comments, and any rebuild issue, that is already on GitHub.

**A2. Picking up after the approval comment (Important 2).** As the reviewer proposes: go on from step 5, or from step 6 where the sub-issue already has step 5's comment on what the foundation set.

**A3. Where the owner's choice of a new look is read (Important 3 and 4). This replaces part 4 of ruling Z1 and ruling Z10.** The round-3 arrangement put the owner's choice into the release record as an entry that reviewers and auditors read there. That leaves times when no reviewer can read it, needs the entry copied from record to record, and does not carry its scope. Replace it: the choice is read from what is on GitHub from the moment of the approval until the rebuild is done, which is the open rebuild issue and the approval comment that names it. The implementer's exception already works this way. So:

1. **The rebuild issue names where the choice was made.** In `rebuilds.md`, the issue's `## Scope` gains: "Opened on the owner's choice of a new look at the design foundation's gate: the approval comment on #<the design-foundation sub-issue> names this issue."
2. **Reviewers and auditors read it there.** In `plugin/skills/leg/reviewer-prompt.md` and `auditor-prompt.md`, outcome 5 ("Accepted by the owner") gains one more source, for one finding only. Write it once in each file, in that file's style, to this effect:

   > One acceptance is read from GitHub and not from the record. Where an open issue titled `Rebuild <surface> in the approved design` is named by a comment on the design-foundation sub-issue that quotes the owner's approval (the issue's scope names that sub-issue; the comment's `author_association` is `OWNER`, `MEMBER` or `COLLABORATOR`), the owner chose at the design foundation's gate that the surface keeps its previous look until that rebuild. The finding that the surface still has the previous look (its colours, type, spacing and components differ from `DESIGN.md`) then has this outcome, with a pointer to the rebuild issue and to that comment. It covers no other finding on the surface: a defect that would be one in either look, such as a contrast failure against the named accessibility standard or a layout that breaks at a size `DESIGN.md` lists, is triaged as usual.

   Give the calls it needs in the forms those files already use (the open issues list is already there; the sub-issue's comments are read with the issue-comments call). Check that the sentence on what outcome 5 is "only for" still reads true with this second source, and adjust it so the two do not contradict. Where each prompt says where the owner's acceptances are read (the bullets "Read what the owner has accepted"), add this source.
3. **The release record lists it for the owner; nobody reads it from there.** In `plugin/skills/leg/release-record.md`, part 7, take out the two round-3 passages (the entry made "when the foundation's pull request merges" with its scope, and the copying into later records) and put in their place: while an issue titled `Rebuild <surface> in the approved design` is open, the record lists each such surface here, in these words: "<surface> keeps its previous look until #<rebuild issue>, by the owner's choice at the design foundation's gate (<link to the approval comment>). This covers no other finding on <surface>." The orchestrator reads the open issues for them each time it brings the record up to date; nothing is copied from an earlier record. Keep the sentence on when the task that adds an `ignore.md` entry may merge.
4. **The design-foundation skill, step 6:** take out the instruction to enter the choice in the record at the merge. In its place, one sentence: where the owner chose a new look over pages that already ship, the open rebuild issues and the approval comment that names them are what tell implementers, reviewers and auditors that those surfaces keep their previous look, and the leg's release record lists them (`release-record.md`, part 7 — name it as the skill names the leg's other parts).
5. **The implementer's exception** in `implementer-brief.md` stays as it is.
6. **The design's last "Refined while building" entry** (Wording 3): rewrite its second half to say this: one rebuild issue per other surface, under the epic the owner named or under none and marked not yet placed; the leg that takes a rebuild takes it before any other task of its epic that changes that surface; until then the surface keeps its previous look, which a task that changes it keeps too; implementers, reviewers and auditors read the owner's choice from the open rebuild issue and the approval comment that names it, as an acceptance that covers only the previous look; and each release record lists such surfaces while their rebuild issues are open.
7. **Wording 6** is replaced by point 3 above. **Wording 1 and 7:** apply as the reviewer gives them.

**A4. A rebuild issue found open but not under the epic (Minor 1 and 2).** In `rebuilds.md`, where a session finds a rebuild issue already open, it also checks that the issue is under the epic the owner named and puts it there if it is not, with the same command that places a new one. Use the read of an epic's sub-issues that the leg's `commands.md` already has, or the REST description's form if it has none; do not use a field or an endpoint the stand-in `scaffold/dev/fakegh/gh` and `scaffold/dev/fake_github.py` do not serve without saying so in your reply.

**A5. The order of a sub-issue the roadmap does not list (Minor 3).** In `plugin/skills/leg/SKILL.md`, Start, step 2, after "Its open sub-issues go in roadmap order, the release preparation last": one the roadmap does not list goes where its scope says, or else before the release preparation.

**A6. Reading the previous release's record (Minor 4).** Part 11 of the release record compares scores with the previous release's record, and no file says how to find it. Add the read to `plugin/skills/leg/commands.md`, where the other reads are: the merged pull requests into `main`, the latest merged one whose head is a `release/` branch. Check the call against the REST description (`/home/user/github/rest-api-description/descriptions/api.github.com/api.github.com.yaml`) and against what the stand-in serves.

**A7. `PRODUCT.md` on the branch without its comment (Minor 5).** As the reviewer proposes: if the root `PRODUCT.md` is on the branch, post the comment that it was derived from `docs/PRODUCT.md` if the sub-issue lacks it, and go on from step 3.

**A8. Every skill's `SKILL.md` is held under the size limit by a test (Minor 6).** The layout test holds only the leg's. Hold all three (`leg`, `release`, `design-foundation`) the same way. See the new assertion fail first, for example with the limit lowered for a moment.

**Wording 4 and 5** (the scenario records of D2's and L7's newest runs): apply as the reviewer gives them. The controller runs both scenarios once more on this round's final text and adds those records itself.

**Part B, wording 1 to 3** (`README.md:6`, `plugin/README.md:50`, `scaffold/dev/README.md:131`): apply as the reviewer gives them. For item 3, check the two reference paths it cites in Impeccable's clone (`/tmp/claude-0/s/612835109556/scratchpad/ext/impeccable`) before you write them.

## Limits

- `plugin/skills/leg/SKILL.md` at no more than 19,500 bytes and `plugin/skills/design-foundation/SKILL.md` at no more than 19,000, each with both path variables replaced by a 120-character path. Make room by saying a thing once.
- No path variable outside a `SKILL.md`. No `gh pr` but `gh pr ready`, no `gh issue`. Every new or changed call checked against the REST description.
- Nothing new about Impeccable. Plain, complete sentences. No ruling labels or task numbers in any file of the repository.
- A layout assertion you add or change is seen failing first. The round-3 pins in `scaffold/dev/tests/test_plugin_layout.py` for the passages A3 removes change with them.
- Do not edit the hand-off folder `scaffold/dev/plans/2026-12-17-scaffold-plugin-handoff/`.

## Working arrangements

- Do not dispatch any subagent, and do not run the scenarios.
- Checks before you stop: `scaffold/dev/run-tests`; `cd scaffold && python3.11 -B -m unittest discover -s dev/tests -t .`; from the root, `claude plugin validate .` and `sha256sum -c scaffold/templates/shipped.sha256`. All clean.
- When the text is done, read these together once more, as each agent would, and check that they tell one story about a surface that awaits its rebuild and about a foundation picked up part-way: the design-foundation `SKILL.md`, `rebuilds.md`, `foundation-task.md`; the leg's `SKILL.md`, `commands.md`, `release-record.md`, `implementer-brief.md`, `reviewer-prompt.md`, `auditor-prompt.md`. Walk the reviewer's eight stopping points (its question 3, in Part A's "Picking it up" section) and say in your report what a new session does at each.
- **Stop before committing,** at `FIXES_DONE`. Write your report to `/home/user/Scaffold/.superpowers/sdd/2026-12-17-scaffold-plugin/task-7-fix-4-report.md`: each ruling with the sentences as they now stand, the walk of the stopping points, the test evidence, and anything you could not do as asked or think is wrong in these rulings.

Reply, beginning with FIXES_DONE: the two sizes; one line per ruling; the test counts on both Pythons; anything not done as asked; any new gap you see.
