# Hand-off: the scaffold plugin plan, as it stood late on 2026-12-17

These are the working notes of the session that carried out `../2026-12-17-scaffold-plugin.md`. They are copied here because that session was interrupted by a usage limit, and because the steps that remain need a session whose Skill tool offers the plugin's dependencies, which that session's did not. They are not part of the product. Remove this folder after the plan's final review.

## Where the plan stands

| Task | State | Still owed |
| :--- | :--- | :--- |
| 1 to 4: skeleton, fake GitHub, `scaffold-check conventions`, `scaffold-check leg` | Complete, reviewed | Nothing |
| 5: the skill `scaffold:leg` | Written and reviewed once; the review's fixes are applied (commits c42e5eb and 10cbd4a) | A re-review of those two commits. L7 run again on the fixed skill. L1 to L6, L8 and L9 run with the skill, in a session that offers `ponytail`. |
| 6: the skill `scaffold:release` | Written (commit a1dafda); all five scenarios pass with the skill | Its review |
| 7: the skill `scaffold:design-foundation` and the interface loop | Scenarios written, not run | The six baselines; the skill; the additions to the leg's files; D2 with the skill; then D1 and D3 to D6 with the skill, in a session that offers `impeccable`; its review |
| 8: a leg, rehearsed | The harness is complete and reviewed | The rehearsal itself, in a session with the plugin, `superpowers` and `ponytail` loaded, and its note |
| 9: the plugin in the documents | Not started | All of it, then the plan's final whole-branch review |

The branch must not reach the template's `main` before the plugin is complete (`scaffold/dev/README.md` says why).

## What is here

- `ledger.md`: the run's log. Every decision the controller made is on a line beginning `Ruling:`, with its reason and its cost; every finding left for later is on a line containing `minor (deferred)`. Rulings marked "to put to the owner" change or refine the approved design and are the owner's to confirm.
- `task-5-*.md`, `task-6-*.md`, `task-7-*.md`, `task-8-*.md`: the notes and rulings given to each task's implementer beyond the plan's text. `task-5-review-1.md` is the leg skill's review; `task-5-fix-1.md` is the list of fixes ruled from it; `task-5-fix-1-report.md` is what the fixer did.
- `task-7-phase-b.md` has not been sent to an implementer yet: it holds the rulings Task 7's next phase needs.
- `implementer-rules.md`, `reviewer-rules.md`: the working rules every implementer and reviewer was given.

Paths in these notes that begin `/tmp/claude-0/` or `.superpowers/` belonged to that session's machine and are gone. The scripts that build the scenarios' scratch repositories and prompt files are kept in `../../skill-tests/tooling/`.

## How to finish

Carry on with the same method (one implementer and one fresh reviewer per task, fixes until the review is clean, the ledger kept current), starting with what the table lists as owed. The scenario runs that need `ponytail` or `impeccable`, and the rehearsal, are the reason for a different session: run them where those plugins are installed, record each result in `scaffold/dev/skill-tests/`, and change a skill only when a run shows it failing or passing by a loophole.
