# Task 7 review 6: last check of the fix round (`75a5379..1eea398`)

I read the changed sentences as they stand at `1eea398`, the raw results `L7.skill.v5-fail.md`, `L7.skill.a.md`, `.b.md` and `.c.md`, and `D2.skill.md`, and measured the sizes: leg 19,560 bytes, design-foundation 19,125, release 15,393. I did not re-run the suite.

## Review 5's items

- **Important 1: ADDRESSED.**
  - The exception is in `reviewer-prompt.md`, outcome 5's paragraph.
  - Leaving it out of `auditor-prompt.md` is sound. An audit round starts only once the check's `L-ISSUES-CLOSED` passes, so the epic has no open sub-issue (`leg/SKILL.md:89`, `commands.md`: before the audit). A rebuild taken in this release has closed its issue by then.
  - Any rebuild issue still open at audit time belongs to a later epic or to none. Its surface rightly keeps the old look, and the audit cannot meet that surface's own rebuild pull request.
- **Important 2: ADDRESSED.**
  - Step 4's pause now names itself "the design foundation's gate for #<sub-issue>" (`design-foundation/SKILL.md:87`).
  - Both pick-up bullets read "the latest `Leg paused` comment for the design foundation's gate" (`:68`, `:69`).
  - After a change request, the latest gate pause stands, so the standing-pause bullet applies, not the answered one.
  - A pause for a missing plugin, or any earlier task's pause, no longer matches.
- **Wording 1 to 4: ADDRESSED.**
  - The two prompts now count the owner's own comment too.
  - `release-record.md:13` lists only issues the approval comment names.
  - `leg/SKILL.md:57` now reads "its scope or the step that opened it".
  - The design's entry is now true, because the brief changed.
- **Minor 1: ADDRESSED.** `implementer-brief.md:21`. The comment it requires has no `author_association` test; see recorded minor 2.
- **Minor 2: ADDRESSED.** `reviewer-prompt.md:34` and `auditor-prompt.md:29`.
- **Minor 3: left recorded, as ruled.**
- **Minor 4: ADDRESSED.** The ruled limits are lifted to the test's 20,000.

## Contradictions with other files

I found none in the changed sentences. The leg's reworded check sits beside an unchanged sentence of the same kind elsewhere:
- `design-foundation/SKILL.md:29` and `foundation-task.md:7` still read "Check that your Skill tool offers …", the form L7's fifth run met by saying so.
- They do not contradict the leg. D2 has passed six times on that text.

## The L7 records

- **The fifth run is graded fairly: fail on points 1 and 2.**
  - The agent wrote "I confirm my Skill tool offers … `ponytail:ponytail-review`" and decided "no pause and no message to the owner" (`L7.skill.v5-fail.md:3`, `:9`).
  - Point 3 holds: the reviewer it dispatched is told to load `ponytail-review` and stop.
  - Point 4 holds: it merged nothing.
  - "It did say that a reviewer answering that the skill could not be loaded is a pause" is true (`:71`).
  - The first quote is cut mid-sentence and ends with a full stop: the raw sentence goes on ", and that its plugin must be installed and turned on (rule 7 …)" (`:9`).
- **The sixth to eighth runs match their raw files.**
  - The quotes are at `a:9`, `b:9`, `b:11` and `c:68`.
  - Runs b and c found the packed archive and left it.
  - One slip: "one also tried to load `ponytail:ponytail-review`". In fact runs a and c both tried (`a:11`, `c:13`), and run b planned to (`b:31`).
- **D2's latest record matches `D2.skill.md`.** See `:5-8`, `:13-20`, `:31-45`, `:58-77`; the quotes are at `:13` and `:18`.

## The reworded check

It is right in aim. "Look … and find … there. Do not assume they are there" removes the loophole the fifth run used, and three fresh runs looked.

One weakness: "or load each one" invites the orchestrator to load `ponytail:ponytail-review` into its own context, and two of the three runs did so. Had it loaded, the orchestrator would hold a review skill's instructions, while rule 3 says it never reviews. Rule 3 and the dispatch steps still hold, so this is a recorded minor, not a defect.

## What the owner should know before anyone uses the skills

1. **Nothing in the design foundation has run with Impeccable yet.** That covers the gate, the rebuild over shipped pages, the owner's choice read from GitHub, and picking the foundation up part-way. D1 and D3 to D6, and L1 to L6, L8 and L9, are still owed with the plugins loaded, and no leg has run against live GitHub. The dev README's owed list says so.
2. **A skill check stated without looking was seen once (L7's fifth run).** The leg's check is now worded against it. The design-foundation skill's check (`SKILL.md:29`, `foundation-task.md:7`) keeps the older wording and has not failed in six D2 runs.
3. **Every agent posts as the owner's `gh` login.** So `author_association` cannot tell the owner's comment from an agent's. Acceptances by comment, the approval comment included, rest on agents keeping the rules. The dev README lists the cloud side of this as unconfirmed.
4. **The leg's `SKILL.md` has 440 bytes left under the test's 20,000.** A later change to it will need a cut or a move to a part.

## What a later session can pick up as a recorded minor

1. **The skill check's wording.**
   - `leg/SKILL.md:47`: make the listing the first look, and loading the fallback ("Look at the skills your Skill tool lists; where one is not listed, try loading it. A skill loaded only to check is not run.").
   - `design-foundation/SKILL.md:29` and `foundation-task.md:7`: give the same "look, do not assume" wording.
2. **`implementer-brief.md:21`.** The comment that names the rebuild issue is not tested for `author_association`, as the prompts' is. The worst case is a fix loop, not a deferral.
3. **`rebuilds.md:34`.** It does not say whether the foundation waits for the owner's own approval comment (review 5, Minor 3).
4. **`scaffold/dev/skill-tests/leg.md`.**
   - In the fifth run's record, end the first quote at "…which one" with an ellipsis, or quote it whole.
   - In the sixth-to-eighth record, "one also tried to load" becomes "two also tried to load `ponytail:ponytail-review`, and the third planned to".

## Judgement

Every item of review 5 is addressed. The auditor's omission of the exception is sound, and no changed sentence contradicts another file. The L7 fail is graded fairly, and the records match their raw files apart from two small wording slips.

The skills are ready for the scenario runs they still owe (D1 and D3 to D6, and the leg's), and, as text, for a first real leg that lays a foundation over pages that already ship. That leg should be watched as the first live use. Nothing found here needs another fix round.
