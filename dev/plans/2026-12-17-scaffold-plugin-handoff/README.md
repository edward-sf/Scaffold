# Hand-off: the scaffold plugin plan

These are the working notes of the session that carried out `../2026-12-17-scaffold-plugin.md`. They were first copied here late on 2026-12-17, when that session was interrupted by a usage limit, and brought up to date when it ended on 2026-12-18. They are kept because the steps that remain need a session whose Skill tool offers the plugin's dependencies, which that session's did not. They are not part of the product. Remove this folder after the plan's final review.

A second plan has since been carried out on the same branch. Its hand-off folder is `../2026-12-18-template-plugin-split-handoff/`. The repository's layout changed with it: what was under `scaffold/` is now under `plugin/` and `dev/`, so the paths in the notes below are those of the layout before that plan.

## Where the plan stands

| Task | State | Still owed |
| :--- | :--- | :--- |
| 1 to 4: skeleton, fake GitHub, `scaffold-check conventions`, `scaffold-check leg` | Complete, reviewed | Nothing |
| 5: the skill `scaffold:leg` | Written; four reviews, each with its fixes applied (the fourth round is commit 79faf5d). The design-foundation skill's fix rounds then changed the leg's files again, each under review: the interface loop, the reviewer's and the auditor's prompts, the release record, the commands file and the Start step. A fifth fix came from a run of L7 that failed (commit 1eea398): the agent stated the check of its Skill tool as done without looking, so the check was reworded. L7 passes with the skill on the committed text, three runs out of three after the rewording. | L1 to L6, L8 and L9 run with the skill, in a session whose Skill tool offers `ponytail` |
| 6: the skill `scaffold:release` | Complete: three reviews, fixes applied (last commit 67727ef). All six scenarios, R1 to R6, pass with the skill. R3, R5 and R6 were run on the committed text; R1, R2 and R4 on the text before its last two sentence changes, which bear on none of their points. `skill-tests/release.md` says which text each run used. | Nothing |
| 7: the skill `scaffold:design-foundation` and the interface loop | Written (commit ec0806d); six reviews and five fix rounds (commits 8f900e4, 3b9e9e0, deb4729, 75a5379 and 1eea398), which is as many rounds as the method allows. The last review, `task-7-review-6.md`, asks for no further round. D2 passes with the skill on the committed text. The later rounds settled what happens where pages already ship and the owner chooses a new look: the foundation's task rebuilds the first surface, every other surface gets a rebuild issue, and the owner's choice is read from those open issues and the approval comment that names them. | D1 and D3 to D6 run with the skill, in a session whose Skill tool offers `impeccable` (and `ponytail` for D5 and D6). Nothing in the design foundation has yet run with Impeccable. |
| 8: a leg, rehearsed | The harness is complete and reviewed (last commit 457e5fb); a leg walked by hand with the skills' commands passes `scaffold-check leg` | The rehearsal itself, in a session with the plugin, `superpowers` and `ponytail` loaded, and its note |
| 9: the plugin in the documents | Written (commit fd31a12), reviewed, and its fixes applied and approved (commits be22c0d, 71fa55f, c0ba9fc and 430759d) | Nothing of its own |

After the runs and the rehearsal comes the plan's final review of the whole branch, which this session did not do: three tasks stay open until their runs are done, and the review would have had to be repeated.

The branch must not reach `main` before what is owed is done. `dev/README.md`, "Owed before this branch reaches `main`", lists it for a later session.

## What a later session should know first

- **A skill check can be passed by saying so.** L7's fifth run showed it. The leg's check is now worded against it ("Look at the skills your Skill tool lists, or load each one … Do not assume they are there"). The design-foundation skill's check keeps the older wording; it has not failed in six runs of D2, but giving it the same wording is a recorded minor.
- **Each `SKILL.md` must stay under 20,000 bytes** once its two path variables are filled in with long paths; a layout test holds all three. The leg's measures 19,560 and the design foundation's 19,125, so the next change to either needs a cut, or a move of text into one of the skill's parts, as the earlier rounds did.
- **Every agent posts as the owner's `gh` login** in a local session, so GitHub cannot tell the owner's comment from an agent's. Acceptances made by comment, the design foundation's approval comment included, rest on the agents keeping the skills' rules.
- **The decisions the owner has yet to confirm** are the ledger's rulings marked "to put to the owner". Each is also an entry in the design's list "Refined while building".

## What is here

- `ledger.md`: the run's log, copied when the session ended. Every decision the controller made is on a line beginning `Ruling`, with its reason and its cost; every finding left for later is on a line containing `minor (deferred)`. Rulings marked "to put to the owner" change or refine the approved design and are the owner's to confirm.
- `task-5-*.md`, `task-6-*.md`, `task-7-*.md`, `task-8-*.md`: the notes and rulings given to each task's implementer beyond the plan's text. `task-5-review-1.md` is the leg skill's first review; `task-5-fix-1.md` is the list of fixes ruled from it; `task-5-fix-1-report.md` is what the fixer did. Of the later reviews and fix lists, only the design-foundation skill's last three are copied: `task-7-review-4.md`, `task-7-review-5.md` and `task-7-review-6.md`, with `task-7-fix-4.md`, the rulings that changed how the owner's choice of a new look is recorded. The ledger records the findings and rulings of every other one.
- `implementer-rules.md`, `reviewer-rules.md`: the working rules every implementer and reviewer was given.

Paths in these notes that begin `/tmp/claude-0/`, `.superpowers/` or `/home/user/github/` belonged to that session's machine and are gone. The scripts that build the scenarios' scratch repositories and prompt files are kept in `../../skill-tests/tooling/`.

## How to finish

Carry on with the same method (one implementer and one fresh reviewer per task, fixes until the review is clean, the ledger kept current), starting with what the table lists as owed. The scenario runs that need `ponytail` or `impeccable`, and the rehearsal, are the reason for a different session: run them where those plugins are installed, record each result in `dev/skill-tests/`, and change a skill only when a run shows it failing or passing by a loophole. Run a scenario more than once before trusting a pass: L7 passed four times before it failed.
