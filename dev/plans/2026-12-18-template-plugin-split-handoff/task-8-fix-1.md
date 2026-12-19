# Task 8, fix round 1

The review of your two commits is `task-8-review-1.md` in this folder: spec compliant; one Important finding, two Minor and three wording points; everything else it checked against the scratch repositories held. Both commits are pushed: do not amend them. There is also one more run to record.

## To fix

1. **The template note says the identical `record gate` command "had been allowed an hour earlier".** That figure came from the controller's notes and is wrong. The reviewer reads Gate 1 of the empty-repository rehearsal as recorded at 23:23:30 and the template refusal as after 23:37:24. Check both times yourself in the scratch folders (`gh-state.json`, the commits, the session files) and state the interval you can support, or say "earlier the same evening" if only that is certain.
2. **The empty-repository note, criterion 2,** is headed "Met" while its prose says the order of the pushes cannot be verified. Head it for what the evidence shows (for example "Met in part"), and keep the sentence that says what could and could not be checked.
3. **The template note says "One sentence differs"** between the two `prompt.md` files. Two differ: the bullet about the final check, and the closing line about what to reply. Say two, and name both.
4. **`dev/README.md`, the section on rehearsing,** still says an approval was refused "as one did at Gate 2". A refusal at Gate 1 is now on record too. Name both, each with its note.
5. **`dev/README.md`, the new owed item on the template rehearsal:** put the option the owner can act on first: run it with the owner present to answer the gates, or in a session whose permission system lets an agent record words taken from `owner.md`.
6. **Record the re-run from the template.** After your commits the controller ran the template rehearsal once more, up to the presented Gate 1 only, to see whether the changes cleared what the first agent stumbled on. Add a section "Re-run" to the template note, as the two earlier notes in `dev/rehearsals/` have one. The facts, each to be checked against `/tmp/claude-0/s/612835109556/scratchpad/rehearsal-template-2/` (`prompt.md`, `owner.md`, `report.md`, `to-owner.md`, `repo/`):
   - Built with `dev/rehearse --from template <folder>` at `2def737`; the same `owner.md`; one fresh general-purpose subagent, model `sonnet`, 2026-12-19 (the run began shortly after midnight UTC; check the commits' dates and write what they show).
   - Its instructions are the first run's with one sentence replaced: it was told to run the stages up to Gate 1, present the gate in `to-owner.md` and stop, without recording the gate, changing the ADR's status or reading the owner's answers for the gates. Quote the replaced sentence. Say why: the command that records a gate was refused in the first run, and the controller did not have a fresh agent try the same command again.
   - What `init` printed for replaced files, and whether the agent told the owner of each (criterion 1 of the note, judged again for this run).
   - Whether the agent reported any doubt about `CLAUDE.md` or about `F-PR-CONVENTIONS` before `render`. Read `report.md`, "Where I hesitated".
   - The stage reached and the last `check` summary.
   - What it reported as unclear this time, one line each, and that none of it was acted on. Mark which points come from the rehearsal's own instructions (no subagent for the challenge pass; no owner to ask) and which are the skill's or a spec's.

## How to work

- Same repository and branch, on top of `2def737`. Documents only; no change to the tool or the skill. If a test pins a sentence you change, change the pin.
- Before you finish: `dev/run-tests`, then `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`, then `claude plugin validate .`.
- One new commit: `docs(dev): correct the rehearsal notes and record the re-run from the template`, with the same trailer lines as before. Do not push, do not amend, start no subagent. `git status --short` empty afterwards.
- Append "Fix round 1" to `task-8-report.md` and reply with the short status contract.
