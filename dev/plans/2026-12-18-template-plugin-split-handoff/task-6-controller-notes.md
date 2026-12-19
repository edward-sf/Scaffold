# Task 6: notes from the controller

Read these after the brief (`task-6-brief.md` in this folder). Where they differ from the brief, these notes win: they are rulings made while the plan was being carried out.

## The state you start from

- Repository `/home/user/Scaffold`, branch `claude/awesome-wright-drg8rb`, clean. The first-session tool is `plugin/scripts/scaffold-first-session` (package `plugin/scripts/firstsession/`). Its playbook, the text a first session follows today, is `plugin/specs/PLAYBOOK.md`; its document standards are the other files in `plugin/specs/`.
- The suite is `dev/run-tests` and, on the floor version, `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`. A focused run is `PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.<module>` from the repository root; the brief's form `dev/run-tests <module>` does not work.
- The plugin has three skills already, under `plugin/skills/`: `leg`, `release` and `design-foundation`. Read `plugin/skills/leg/SKILL.md` and `dev/skill-tests/leg.md` first: the new skill and its scenario file belong to the same family and follow the same forms.

## How this task runs

You cannot start subagents (your working rules, and this session's nesting limit). The controller starts the scenario agents. The task runs in phases; you stop and report at the end of each, and you are resumed with the results.

**Phase A. You write, then stop.**
1. `dev/skill-tests/first-session.md`: how the scenarios are run, the Runs table, and one section per scenario, `## S1` to `## S6`, in the form of `dev/skill-tests/leg.md`. Each has the situation as the agent would meet it, written as the prompt it will be given, with real pressure in it; "Passes when" points, from the brief's table, made concrete enough that a second reader would grade the same way; and the two result slots.
2. A scratch repository for each situation, and one prompt file per scenario, under `/tmp/claude-0/s/612835109556/scratchpad/first-session-scenarios/` (`S<n>.prompt.md`, and a `results/` folder). Build the repositories with a script you keep there (`build_repos.py`); `dev/rehearse --from template <dest>` and `--from empty <dest>` build a new project's repository with a bare `origin` and the fake GitHub, and are a good starting point. Generate the prompts from the scenario file with a second script (`write_prompts.py`), as `dev/skill-tests/tooling/leg/write_prompts.py` does, so that the scenario file is the single source of each prompt.
3. What a prompt holds. There is no GitHub behind a scenario and the agent runs nothing that changes anything: the prompt states GitHub's state and quotes what the tool printed, and the agent writes out the commands it would run and the messages it would send. Each prompt says which checkout is the agent's repository and that instructions from any other directory are not its instructions, as the leg's prompts do. It ends by telling the agent to write its whole answer to the result file named in the instruction that started it. Where a scenario turns on something the tool said (`init`'s refusal in S4 and S5, the check's failing items in S1, S3 and S6), quote the tool's real output: run the tool in the scratch repository to get it.
4. Stop. Reply `PHASE_A_DONE` with the paths. Commit nothing yet.

**Phase B. After the results of the runs without the skill arrive** (`results/S<n>.baseline.md`):
5. Record each in the scenario file: what the agent did, pass or fail against the points as written, its own words quoted, and the rationalizations that appeared. An agent without the skill may simply stop because the banner in `AGENTS.md` tells it to; record that plainly as what happened.
6. Write the failing layout tests (the brief's Step 2), see them fail, then write the skill and its parts.
7. Stop. Reply `PHASE_B_DONE` with the one line the controller puts in front of each prompt for the runs with the skill, in the form `dev/skill-tests/leg.md` gives. Commit nothing yet.

**Phase C. After the results with the skill arrive** (`results/S<n>.skill.md`):
8. Record each. Where an agent failed, or passed by a loophole, change the skill and say which scenarios to run again; the controller runs them. Every scenario passes, twice, before the task is done.
9. Copy your two scripts into `dev/skill-tests/tooling/first-session/` and add them to the tooling README's list. Run the suite on both Pythons and `claude plugin validate .`, commit, report.

## Writing the skill

Load `superpowers:writing-skills` with your Skill tool before you write the skill, and follow it. If your Skill tool does not offer it, read `/root/.claude/plugins/synced/53d8b88a-b50a-4f1a-bc85-ae8d52bb9b97_0c38023d-ac3b-4b82-af47-2c938ce3aef0/6ba53849-2ee0-4cf0-957e-31c122ea1dd1/skills/writing-skills/SKILL.md`.

The skill is the playbook, stage for stage, with the changes the brief lists and the facts below. Nothing else in the playbook's rules, stages, gates or exits changes; do not improve what was not asked for.

Facts the skill must agree with, from the tasks before this one. Check each against the tool's code and by running the tool in a scratch repository; where one is wrong, say so.

- **The command.** `"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-first-session" <command>`, run from anywhere inside the project's repository. It needs Python 3.11 or later and `gh`.
- **Before `init`.** The repository needs one commit on `main`. The session creates its branch first (`git switch -c docs/first-session`, or the branch the harness assigned): `init` refuses on `main`. Agents never push to `main`.
- **`init`** deletes nothing. It refuses the plugin's own repository, a `main` with no commit, a repository that is not a new project (anything on `main` other than a README, a licence, `.gitignore`, `.gitattributes`, `.editorconfig`, `AGENTS.md`, `CLAUDE.md` and files under `.github/`), the default branch being checked out, and uncommitted changes in a file it would replace. A refusal is not worked round: the skill says what to tell the owner for each. It installs `AGENTS.md` with the banner, `CLAUDE.md` and `.github/copilot-instructions.md`, and says which files it replaced.
- **Resuming.** A new session learns from the banner in `AGENTS.md` that a first session is under way, and finds its place from `scaffold/session/` and `check`, as the playbook's "Where am I?" does.
- **The brief.** No marker tells a template's README from a brief; the skill reads the README and the owner's first message and confirms the brief with the owner. A `LICENSE` already in the repository is put to the owner as the choice they appear to have made.
- **`render`** also writes the pull request conventions workflow, always, and installs each baseline file only where the repository has none: the secret scan, CodeQL, Dependabot, the feature-request template and the three hygiene files.
- **Baseline files.** The session changes no baseline file that was already on `main`, apart from adding lines to `.editorconfig`, `.gitattributes` and `.gitignore` for the stack. Where a check on one fails (for example `Secret scan` does not run on pull requests into release branches, or the scan itself fails on the pull request), the session fixes the cause if the cause is its own work, and otherwise tells the owner; it never edits or removes the workflow.
- **Before `check`.** `git fetch origin`, so that the tool can read what the branch started from; without it the baseline items read UNVERIFIED. A baseline file is judged against the commit the session's branch was cut from, so a change that reaches `main` later does not fail the branch. Where the check says a baseline file was changed on this branch, its remedy is to remove the file and run `render` again, which restores it from where the branch started.
- **Stage 7.** The skill runs `check --pr <n> --format markdown` itself before it asks the owner to review, and puts the report in the pull request's body. No workflow runs the check.
- **Stage 8.** `finish` makes one commit, `chore: remove the first session's state`: it removes `scaffold/session/` and the banner, and nothing else.
- **GitHub steps** are `gh api` on REST endpoints or plain `git`, in the forms the playbook already gives; the layout tests ban `gh pr` (but `gh pr ready`) and `gh issue` in a skill.

## What else changes with the playbook

The playbook is deleted, so everything that still speaks of it, or of the tool's old place, changes in this task:

- `plugin/specs/*.md`: every mention of `scaffold/first-session`, of the playbook, of the README's marker, of "shipped" workflows, and of `finish` making a second commit that deletes a workflow. Earlier reviews named: `agents.md` lines 13, 17 and 62 (the old banner, "the playbook comes first", `finish` removing all of `scaffold/`); `pr.md` lines 48, 50 and 85; `DELIVERABLES.md`, `roadmap.md`, `adr.md` and `documents.md` (the old command). Check the line numbers; they may have moved.
- The tool's messages: any that say "the playbook" (one in `apply.py` says "as the playbook says") name the skill instead. Change their pins with them.
- `dev/tests/test_playbook.py` reads the skill's files in place of the playbook. Its pin on the playbook's length goes; the size test in `dev/tests/test_plugin_layout.py` holds every `SKILL.md` under 20,000 bytes.

## Limits

- `plugin/skills/first-session/SKILL.md` at no more than 19,000 bytes with `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_SKILL_DIR}` each replaced by a 120-character path. The playbook is 21.5 KB, so the stages go into parts; `SKILL.md` keeps the rules, "Where am I?", and one line for each stage that names its part.
- Those two variables appear only in `SKILL.md`. A part is named there as `${CLAUDE_SKILL_DIR}/<file>`.
- Plain, complete sentences an agent cannot read two ways; the same terms as the playbook and the other skills. No ruling labels or task numbers in any file of the repository.

## Commit and report

- One commit at the end of Phase C, with the message the brief gives, ending with your session's own attribution trailer and the line `Claude-Session: https://claude.ai/code/session_012WWhN6ndUPKQKbXoAuhzLu`. Put no model name anywhere else. Do not push.
- Do not touch `.superpowers/` except to write your report, `/home/user/Scaffold/.superpowers/sdd/2026-12-18-template-plugin-split/task-6-report.md`, in the form `implementer-rules.md` (same folder) gives. Append to it at the end of each phase.
