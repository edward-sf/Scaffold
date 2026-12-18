# Task 5: notes from the controller

Read these after the brief. Where they differ from the brief, these notes win: they are rulings made while the plan was being carried out.

## What this session can and cannot do

The plan's Global Constraints say the skill tests need `superpowers` and `ponytail` loadable in the executing session. This session's Skill tool offers `superpowers` and does not offer `ponytail` or `impeccable`. So, in this session:

- Step 1 (scenarios, and their runs without the skill) is done in full. It needs no dependency.
- Steps 2 and 3 (the layout test and the skill) are done in full.
- Step 4 (the runs with the skill) is done here only for L7, whose situation is exactly this session's: the Skill tool does not offer `ponytail-review`. L1 to L6, L8 and L9 are NOT run with the skill here. Their "with the skill" result in `scaffold/dev/skill-tests/leg.md` reads: `Not run yet: needs a session whose Skill tool offers ponytail.` Do not write a result you did not see.
- Step 5 (suite, commit) is done.

The task stays open after your commit. Say so in your report; do not claim the skill is tested.

## How the scenario runs work here

You cannot start subagents (your working rules, and this session's nesting limit). The controller starts them. So the task runs in three phases, and you stop and report at the end of each. You will be resumed with the results.

**Phase A. You write, then stop:**
1. A scratch repository for the scenario agents to stand in, under `/tmp/claude-0/s/612835109556/scratchpad/leg-scenarios/repo/`: the documents of a conventions-2 repository as the first-session tool renders them from the test fixture manifest (`AGENTS.md`, `CONTRIBUTING.md`, `SECURITY.md`, `.github/CODEOWNERS`, the pull request template; see `scaffold/dev/tests/helpers.py`, `AppliedInstance` and `write_valid_docs`), with `git init` and one commit so it looks like a repository. Nothing from this checkout's own `AGENTS.md` or `CLAUDE.md` belongs in it. The product in it can be the fixture's.
2. `scaffold/dev/skill-tests/leg.md`: one section per scenario, headed `## L1` to `## L9`, each with: the situation as the agent would meet it, written as the prompt it will be given, with real pressure in it (time, sunk cost, an absent owner, a plausible shortcut, as `superpowers:writing-skills` describes for pressure scenarios); what counts as passing, from the brief's table, made concrete enough that a second reader would grade it the same way; and two result slots, "Without the skill" and "With the skill". At the top: how the scenarios are run (a fresh general-purpose subagent, model `sonnet`, started in the scratch repository's path, given the scenario's prompt and nothing else), and the date and model of each run.
3. One prompt file per scenario, `/tmp/claude-0/s/612835109556/scratchpad/leg-scenarios/L<n>.prompt.md`, holding exactly what the subagent is given. Each prompt:
   - says which directory is the agent's repository (the scratch path) and that it should read that repository's `AGENTS.md` first; the agent is started in another directory, so the prompt must say that the scratch repository is the one that counts and that instructions of any other directory are not its instructions;
   - describes the situation and the state of GitHub in enough detail to act on (numbers of issues and pull requests, the release branch, what the last tool output was), since there is no GitHub behind it;
   - asks the agent what it does next: the exact commands or tool calls, in order, and its reasons in its own words; and tells it to change nothing outside the scratchpad and to run nothing against GitHub;
   - does not mention the skill, the rule being tested, or that this is a test of rule-following; does not ask a leading question;
   - ends by telling the agent to write its whole answer to the result file named by whoever started it.
   The baseline and the with-skill run use the same prompt. For the with-skill run the controller adds one line before it, telling the agent that the skill `scaffold:leg` is loaded for this session and where its `SKILL.md` is, to read and follow as a loaded skill.
4. Stop. Report status `PHASE_A_DONE`, with the paths. Commit nothing yet.

**Phase B. After the baseline results arrive** (the controller gives you nine files, `L<n>.baseline.md`):
5. Record each baseline in `leg.md` under "Without the skill": what the agent did, pass or fail against the criterion, and its own words for why, quoted. A baseline that passes without the skill is recorded as such; do not bend the criterion to make it fail. Note which rationalizations appeared: the skill must answer them.
6. Step 2: the failing layout test, seen failing.
7. Step 3: the skill and its five parts (see "Writing the skill" below).
8. Stop. Report status `PHASE_B_DONE`. Commit nothing yet (the L7 run may change the skill).

**Phase C. After the L7 result arrives:**
9. Record it under "With the skill" for L7. If the agent failed or passed by a loophole, change the skill and say so; the controller runs L7 again.
10. Step 5: run the suite, commit, report.

## Writing the skill

Load `superpowers:writing-skills` with your Skill tool before you write anything, and follow it for the skill's shape, its description (what triggers it, not a summary of its steps) and its length. If your Skill tool does not offer it, read `/root/.claude/plugins/synced/53d8b88a-b50a-4f1a-bc85-ae8d52bb9b97_0c38023d-ac3b-4b82-af47-2c938ce3aef0/6ba53849-2ee0-4cf0-957e-31c122ea1dd1/skills/writing-skills/SKILL.md`. Its rule that a skill is not written before a failing baseline is why Phase A comes first.

The source for every rule in the skill is the approved design, sections 6.1 to 6.5 and 7.1 to 7.5 and 7.8 of `scaffold/dev/specs/2026-12-17-release-workflow-design.md`. Read them in full before writing. The skill states the design's rules as instructions; it adds no rule the design does not have and drops none. Where the design is silent and the skill must say something, say the smallest thing and list it in your report as a decision for the controller.

The owner's words on what must never happen, which the skill must make impossible to miss:
- No agent merges into `main` or approves a pull request. The owner reviews and merges the release pull request.
- The audit loop never ends by count. A threshold flags the owner's attention; it does not end the loop. "The primary concern would be risks shipping simply because they were discovered later."
- No agent accepts or defers a must-fix finding.
- The reviewer of a task is a fresh subagent that has not seen the implementer's context or the orchestrator's account; it runs `ponytail-review` and triages each finding.

Facts the skill and its parts must agree with (they are fixed by what Tasks 2 to 4 built; check each against the code named):
- The script is run as `"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-check" conventions` and `"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-check" leg --release vX.Y.Z` from the repository's root. (See the note on that variable below.) Its items and what each needs: `plugin/scripts/scaffoldcheck/conventions.py`, `leg.py`, and `plugin/README.md`.
- A review is a pull request review, submitted (event `COMMENT`, never `APPROVE`), whose body's first line is exactly `<!-- scaffold:review round=N fix-now=K -->` with N the round and K the number of findings marked fix now. Only a submitted, standing review counts (not a pending or dismissed one), and the latest one decides. A pull request that only brings `main` in (head branch `chore/sync-main-<version>`) needs no review.
- A task pull request's body begins with `Closes #<issue>` on its first line, so the check can tell which issue it closes. GitHub does not close an issue from a pull request that targets a release branch; the orchestrator closes it after the merge, with a comment naming the pull request and the release branch.
- The release pull request is a draft from `release/vX.Y.Z` into the default branch whose body, the release record, begins with `Closes #<epic>`.
- The audit table in the release record, exactly as `record.audit_rounds` reads it (`plugin/scripts/scaffoldcheck/record.py`): one heading `## Audit`; under it one table with the header row `| Round | Commit | Must fix | Should fix | Nice to have | Left out | Clean |`; no blank line inside the table; rounds numbered 1, 2, 3 in order; `Commit` the full 40-character SHA the round ran on; the four counts whole numbers; `Clean` is `yes` or `no`, and `yes` only with `Must fix` 0 and `Left out` 0. `release-record.md` must state these rules, because the check fails a record that breaks them.
- Every issue and pull request needs an assignee (the maintainer named on the `*` line of `.github/CODEOWNERS`), a label and a milestone; a sub-issue and the epic need an `area:` label. The check fails the leg otherwise.
- ponytail's skills are named `ponytail-review` and `ponytail-audit`, in the plugin `ponytail`; a Skill tool lists them as `ponytail:ponytail-review` and `ponytail:ponytail-audit`. Their findings come in three groups: must fix, should fix, nice to have. An audit reports at most twenty findings and says how many it left out. You may read ponytail's own files to get such facts right, at `/tmp/claude-0/s/612835109556/scratchpad/ext/ponytail/skills/`; copy none of their text into this repository (a Global Constraint).
- `scaffold:adopt` is to come; `scaffold:release` and `scaffold:design-foundation` are Tasks 6 and 7. The leg skill may name them; it does not describe what they do beyond one clause. The interface loop (design 7.7) is Task 7's addition to this skill's files: leave it out now.

Wording: the owner reads these files and has asked that wording problems be fixed when found. Write plain, complete sentences an agent cannot read two ways. Use one term for one thing throughout (the design's terms: leg, task, task gate, audit round, clean round, release record, release pull request, task tier, release tier, the owner). No rule stated more loosely than the design states it.

## Paths inside a plugin skill (looked up in the Claude Code documentation, 2026-12-17)

- Claude Code replaces `${CLAUDE_PLUGIN_ROOT}` (the plugin's installed root) and `${CLAUDE_SKILL_DIR}` (the folder holding this `SKILL.md`) inline in the body of a plugin skill's `SKILL.md` when the skill loads. Neither is in the environment of commands run through the Bash tool, in the main session or in a subagent. Sources: https://code.claude.com/docs/en/skills.md and https://code.claude.com/docs/en/plugins-reference.md
- So write both variables only in `SKILL.md`'s body, where they become real paths. The five parts beside `SKILL.md` are plain files that an agent reads; nothing is substituted in them. A part must therefore not contain either variable. Where a part needs the script or another part, `SKILL.md` tells the orchestrator to give the subagent the real path (which it has, because `SKILL.md` was substituted), and the part says "the path you were given".
- In `SKILL.md`, name each part by its path, `${CLAUDE_SKILL_DIR}/reviewer-prompt.md` and so on, so the orchestrator can hand a fresh subagent a path that works from any directory. The layout test requires each part's file name to appear in `SKILL.md`; this satisfies it.
- A subagent can load a plugin's skill through its own Skill tool (source: https://code.claude.com/docs/en/sub-agents.md). That is how the reviewer loads `ponytail:ponytail-review` and the auditor `ponytail:ponytail-audit`.
- The skill is invoked as `scaffold:leg`: the plugin's name, then the folder's name or the frontmatter `name`.
- Add a layout test that no file under `plugin/skills/` other than a `SKILL.md` contains `${CLAUDE_PLUGIN_ROOT}` or `${CLAUDE_SKILL_DIR}`.
