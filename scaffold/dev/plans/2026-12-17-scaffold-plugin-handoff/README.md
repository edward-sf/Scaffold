# Hand-off: the scaffold plugin plan

These are the working notes of the session that carried out `../2026-12-17-scaffold-plugin.md`, first copied here late on 2026-12-17. They are copied here because that session was interrupted by a usage limit, and because the steps that remain need a session whose Skill tool offers the plugin's dependencies, which that session's did not. They are not part of the product. Remove this folder after the plan's final review.

## Where the plan stands

Updated on 2026-12-18, with Task 9.

| Task | State | Still owed |
| :--- | :--- | :--- |
| 1 to 4: skeleton, fake GitHub, `scaffold-check conventions`, `scaffold-check leg` | Complete, reviewed | Nothing |
| 5: the skill `scaffold:leg` | Written; four reviews, each with its fixes applied (the last, round 4, is commit 79faf5d). L7 passes with the skill, run twice. | L1 to L6, L8 and L9 run with the skill, in a session whose Skill tool offers `ponytail` |
| 6: the skill `scaffold:release` | Complete: three reviews, fixes applied (last commit 67727ef). All six scenarios, R1 to R6, pass with the skill on the committed text. | Nothing |
| 7: the skill `scaffold:design-foundation` and the interface loop | Written (commit ec0806d) and reviewed; fix round 1 applied (commit 8f900e4). Its re-review (`task-7-review-2.md` in the run's notes, summarised in the ledger) asked for a second round, which was under way in a worktree when this table was written. D2 passes with the skill. | Fix round 2 and its review. D1 and D3 to D6 run with the skill, in a session whose Skill tool offers `impeccable` (and `ponytail` for D5 and D6) |
| 8: a leg, rehearsed | The harness is complete and reviewed (last commit 457e5fb); a leg walked by hand with the skills' commands passes `scaffold-check leg` | The rehearsal itself, in a session with the plugin, `superpowers` and `ponytail` loaded, and its note |
| 9: the plugin in the documents | Written, with this table and the ledger brought up to date | Its review; then the plan's final whole-branch review |

The branch must not reach the template's `main` before what is owed is done. `scaffold/dev/README.md`, "Owed before this branch reaches `main`", lists it for a later session.

## What is here

- `ledger.md`: the run's log, copied again on 2026-12-18 with Task 9. Every decision the controller made is on a line beginning `Ruling:`, with its reason and its cost; every finding left for later is on a line containing `minor (deferred)`. Rulings marked "to put to the owner" change or refine the approved design and are the owner's to confirm.
- `task-5-*.md`, `task-6-*.md`, `task-7-*.md`, `task-8-*.md`: the notes and rulings given to each task's implementer beyond the plan's text, as they stood when the folder was first made. `task-5-review-1.md` is the leg skill's first review; `task-5-fix-1.md` is the list of fixes ruled from it; `task-5-fix-1-report.md` is what the fixer did. The later reviews and fix lists are not copied here; the ledger records each one's findings and rulings.
- `implementer-rules.md`, `reviewer-rules.md`: the working rules every implementer and reviewer was given.

Paths in these notes that begin `/tmp/claude-0/` or `.superpowers/` belonged to that session's machine and are gone. The scripts that build the scenarios' scratch repositories and prompt files are kept in `../../skill-tests/tooling/`.

## How to finish

Carry on with the same method (one implementer and one fresh reviewer per task, fixes until the review is clean, the ledger kept current), starting with what the table lists as owed. The scenario runs that need `ponytail` or `impeccable`, and the rehearsal, are the reason for a different session: run them where those plugins are installed, record each result in `scaffold/dev/skill-tests/`, and change a skill only when a run shows it failing or passing by a loophole.
