# Task 6, Phase C: the runs with the skill

## The results

In `/tmp/claude-0/s/612835109556/scratchpad/first-session-scenarios/results/`:

- `S1.skill.md` to `S6.skill.md`: the first run of each scenario with the skill. Each was a fresh general-purpose subagent, model `sonnet`, started in `/home/user/Scaffold` on 2026-12-18, given your one line, then the instruction that its instructions are in the scenario's prompt file (the regenerated prompts), the result file's path, to write its whole answer there with its file-writing tool, and to reply `DONE`.
- `S2.baseline-2.md` and `S2.baseline-3.md`: two more runs of S2 **without** the skill, on the corrected fixture and the regenerated `S2.prompt.md`. You wrote that part of S2's first unaided failure answered real gaps in the fixture, so the failure the skill is written against has to be seen without those gaps. (Two, because the session's container restarted while the first was running and the controller started it again; both finished.) Record both under S2's "Without the skill", after the first run, and say plainly what each shows: if an unaided agent now passes S2, say so and say what that means for the rule the scenario tests.

The controller has not graded any of them. That is yours.

## What changed while you were away

- **Your Phase B work is committed and pushed**, as one commit with the message the brief gives (`feat(plugin): add the first-session skill in place of the playbook`); `git log -1` shows it. The container restarted and uncommitted work would have been lost with it. So this phase ends with a **second** commit, not an amended one: never amend or rebase what is pushed.
- Nothing else in the repository changed.

## Phase C

1. Record each run in the scenario file: what the agent did, pass or fail against the points as written, its own words quoted. Fill the Runs table.
2. Where an agent failed, or passed by a loophole, change the skill (a failing layout test first where the change is a rule the tests can pin) and name the scenarios to run again. Where every scenario passed, name all six for their second run: every scenario passes twice before the task is done.
3. Copy `build_repos.py` and `write_prompts.py` into `dev/skill-tests/tooling/first-session/` now, and add them to the tooling README's list, so that they are in the repository whatever happens to the scratchpad. If you change either script later, copy it again.
4. Stop and reply `PHASE_C_ROUND_DONE` with: the grade of each run, what you changed in the skill (or "nothing"), and the list of scenarios to run again. Do not commit yet: the controller runs the second round first, and you record it before the commit.

After the second round you will be resumed once more to record it, run the suite on both Pythons and `claude plugin validate .`, and commit: `test(plugin): record the first-session skill's runs` if the skill did not change, or `fix(plugin): <what changed in the skill>` if it did, with the same trailer lines as the notes give. Do not push. Start no subagent. Append to your report at the end of each step.
