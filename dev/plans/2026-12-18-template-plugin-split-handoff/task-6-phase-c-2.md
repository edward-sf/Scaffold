# Task 6, Phase C, last step: the second round, then the commit

## The results

In `/tmp/claude-0/s/612835109556/scratchpad/first-session-scenarios/results/`:

- `S1.skill-2.md` to `S6.skill-2.md`: the second run of each scenario with the skill. Same model, same prompts, same line in front, fresh agents, 2026-12-18.
- `S2.baseline-4.md`: one run of S2 **without** the skill, as you suggested. For this run the controller moved `plugin/skills/first-session/` out of the repository (to the scratchpad) before starting the agent and moved it back afterwards, so the skill's files were not on disk. The playbook is deleted too, so this agent had neither. Same prompt as the other runs. Say in the record how the run was made. If the result shows that the agent found the skill's text some other way (for example in git history, or in `dev/skill-tests/first-session.md`), say so and do not count it.

The controller has not graded any of them.

## What to do

1. Record and grade every one of these runs in the scenario file and finish the Runs table. A scenario is done when it has passed twice with the skill.
2. If a second run failed, or passed by a loophole: change the skill (a failing layout test first where the tests can pin the rule), stop, and reply `PHASE_C_ROUND_DONE` again with the scenarios to run again. Commit nothing in that case.
3. If all six passed: say in the scenario file, plainly, what S2's unaided runs show taken together, and what they do not. Then run `dev/run-tests`, then `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`, then `claude plugin validate .`, and commit everything that is uncommitted as one commit: `test(plugin): record the first-session skill's runs`, ending with your session's own attribution trailer and the line `Claude-Session: https://claude.ai/code/session_012WWhN6ndUPKQKbXoAuhzLu`. Do not amend `68ebe6e`. Do not push. `git status --short` must be empty afterwards.
4. Append to your report, and reply with the short status contract: status, the commit, the one-line test summary, your concerns.

Start no subagent.
