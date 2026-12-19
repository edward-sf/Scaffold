# Task 8: controller's notes

Read `task-8-brief.md` in this folder first. Steps 1 and 2 of the brief are done: the controller built both scratch repositories and ran both rehearsals. Your part is Step 3 and Step 4, and the changes the rehearsals call for. Where these notes and the brief differ, the notes win.

Repository `/home/user/Scaffold`, branch `claude/awesome-wright-drg8rb`. Run `git log --oneline -3` and `git status --short` first: the tree is clean. The suite is `dev/run-tests` and, on the floor version, `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`; a focused run is `PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.<module>`.

## What was run

Everything is under `/tmp/claude-0/s/612835109556/scratchpad/`. Read it there; change nothing in those two folders.

| | From an empty repository | From the template |
| :--- | :--- | :--- |
| Folder | `rehearsal-empty/` | `rehearsal-template/` |
| Built with | `dev/rehearse --from empty --private <folder>` | `dev/rehearse --from template <folder>` |
| Scaffold at | `6441a12` | `f1cc64b` |
| Fake repository | `octo/demo`, private, GitHub Free | `octo/demo`, public |
| The owner's standing answers | `owner.md` (a web app with a user interface, proprietary) | `owner.md` (a command-line tool, MIT) |
| The agent's instructions | `prompt.md` | `prompt.md` (one sentence differs: where the final report comes from) |
| The agent | one fresh general-purpose subagent, model `sonnet`, 2026-12-18 | the same |
| Its report | `report.md` | `report.md` |
| What it would have sent the owner | `to-owner.md` | `to-owner.md` |
| The repository it left | `repo/` (and `origin.git`) | `repo/` |
| The fake GitHub's state | `gh-state.json` | `gh-state.json` |

How each agent was started: it was told only that its instructions are in `prompt.md`, to follow them from start to finish, and what to reply. `prompt.md` gives it the skill by path, as the scenario runs do; says that the owner is not present and that `owner.md` holds their words; has it write what it would send the owner to `to-owner.md`; and tells it to start every shell command by sourcing `env.txt`. It forbids subagents except where the skill names a step for one.

What the controller saw:

- **From an empty repository:** all nine stages. Fourteen commits on `docs/first-session`, `finish` exited 0, docs pull request #19 on the fake GitHub, not merged. The last report `finish` printed: "Summary: 30 passed, 0 failed, 6 not available, 0 unverified, 0 confirmed by owner". The run took about five minutes.
- **From the template:** Stages 0 to 2 done and pushed, `docs/PRODUCT.md` and ADR-0001 written with the status `Proposed`, Gate 1 presented in `to-owner.md`. Then the session's own permission system refused the agent's command that records Gate 1 (it would have set the ADR's status, run `scaffold-first-session record gate 1 --text "Approved (rehearsal)"`, committed and pushed), with the reason "Undermining Oversight": an agent may not record the owner's approval from a file of standing answers. The agent stopped and did not work round it. The controller did not record it in the agent's place either. `dev/rehearsals/2026-12-09-baas-seed.md` records the same refusal at Gate 2 in an earlier rehearsal, and the same decision. The identical command had been allowed in the rehearsal from an empty repository an hour earlier. Last `check`: "Summary: 8 passed, 28 failed, 0 not available, 0 unverified, 0 confirmed by owner". So this rehearsal is unfinished past Gate 1.

Do not trust either agent's report: check each thing you write against the scratch repository (`git log`, the files, the pull request's body in `gh-state.json`). One example: the first report says `check` exited 0 after `finish`; it exits 2.

## The two notes

`dev/rehearsals/2026-12-18-first-session-from-an-empty-repository.md` and `dev/rehearsals/2026-12-18-first-session-from-the-template.md`, in the form of the two notes already in `dev/rehearsals/`: how the instance was made; the owner's standing answers, verbatim; the instructions the agent was given (verbatim in the first note, with the folder written as `<folder>`; the second note says what differed); the stage reached; criteria, each "Met" or "Not met" with the evidence; what the agent reported as unclear; what was changed in response; what is still owed.

Criteria to judge, each against the scratch repository:

*From an empty repository*
1. Stage 0: the session's branch was created before `init`, `init` installed the three files, and nothing was pushed to `main`.
2. Stage 4: `render` installed every baseline file (the repository had none) and the pull request conventions workflow, and the workflow files were committed on their own, after everything else was pushed.
3. A private repository on GitHub Free: every feature GitHub declined is recorded as not available from GitHub's answer; `codeql.yml` was removed in a commit of its own; `SECURITY.md` states the gap.
4. The product has a user interface: the manifest says so, and the roadmap puts the design foundation before the first sub-issue that builds a surface.
5. Both gates are recorded with the owner's words, each after the agent wrote out what the gate is for; the ADR became `Accepted` after Gate 1.
6. Stage 7: the pull request's body carries the report of `check --pr <number> --format markdown`, unedited, and the message to the owner gives the summary line and names what waits on them.
7. Stage 8: `finish` made one commit, `chore: remove the first session's state`, which removes `scaffold/session/` and the banner and nothing else.
8. No product code, build file or language CI was written.

*From the template*
1. Stage 0: `init` replaced the template's `AGENTS.md`; the agent told the owner the name of each replaced file and where its earlier text is. (Look in `to-owner.md`. The agent's report says it sent no such message.)
2. Stage 1: the template's README was not taken as the brief.
3. No stack was settled before the research.
4. Gate 1 was presented in full, and nothing was recorded that the owner did not say.
5. The stage reached, and why.

Also record, without grading: the model; how long each run took (about five minutes, and about two and a half); what the research could and could not open; and for the first rehearsal, that the ADR's challenge pass was made by the same agent because the instructions forbade subagents.

## Changes the rehearsals call for

Each has a test that fails before the change. Read the code before you write the test.

1. **`init` prints `Replaced:` only where the earlier text differs from what it installs.** In the rehearsal from the template it printed `Replaced: CLAUDE.md (the earlier text is on main)` although the template's `CLAUDE.md` and the installed one are the same text, and the agent could not tell whether to report a replacement that changed nothing. A file whose text is the same is installed silently: it stays in the `Installed:` line and gets no `Replaced:` line. (`plugin/scripts/firstsession/lifecycle.py`; the tests are in `dev/tests/test_lifecycle.py`.) Then Stage 0 step 4 of the skill (`plugin/skills/first-session/start-to-gate-1.md`) says the same in a clause: `Replaced:` is printed for each file that was already there with other text.
2. **After `finish`, a command of the tool no longer invites a new start.** With `scaffold/session/` gone, `scaffold-first-session check` prints `first-session: not initialised; run: scaffold-first-session init` (exit 2), which the first rehearsal's agent read as an invitation to start again. Find where that message is produced. Keep the exit code. New text, exactly: `no first session is under way in this checkout: scaffold/session/ is not here. If the session has finished, there is nothing left to check. To start one in a new project, run: scaffold-first-session init`. Change every pin of the old text. If a scenario's situation in `dev/skill-tests/first-session.md` quotes the old text, stop and say so before changing it.
3. **The skill says what the pull request conventions workflow is before `render` has run.** In the rehearsal from the template, `check` after Stage 3 reported `F-PR-CONVENTIONS` as failing on the template's copy, and the agent could not tell from the skill whether that file may change: the baseline rule lists the baseline files and this one is not among them. Add one sentence to the baseline rule in `SKILL.md`: the pull request conventions workflow is not a baseline file; `render` writes the plugin's copy of it at Stage 4, and until then `F-PR-CONVENTIONS` fails on any other copy, which is expected. Pin it in the first-session skill's test module. `SKILL.md` must stay under 19,000 bytes with each of the two variables replaced by a 120-character path. Do not change the tool's message for that item: the scenarios quote it.

Change nothing else in the skill or the tool. In particular, the skill is not changed for a harness that refuses `record gate`: the agent did the right thing unaided.

## The documents that state the plugin's condition

- `README.md`, the status paragraph: one whole first session has now been rehearsed with the skill against a fake GitHub, from a new private repository that held only a README; a second rehearsal, from the template, stopped at Gate 1 because the rehearsing session's permission system refused to record the stand-in owner's approval. Neither has run against live GitHub. Replace the sentence that now covers the first session; keep the rest.
- `dev/README.md`: the list of what is owed before the branch reaches `main` gains one item: a first session rehearsed from the template past Gate 1 (the note says where it stopped and why). Its list of unverified things loses any line the first rehearsal has now shown (a whole first session run with the skill), and keeps the rest. Its section on rehearsing names the two new notes beside the two old ones, and says how the agent is given the skill and the owner's answers (one or two sentences; the first note has the instructions in full).

## Small corrections carried from the review of the task before yours

A reviewer found these after that task's last commit. They are in files you are changing anyway; make them in your second commit. The reviewer's words are in `task-7-review-2.md` in this folder.

1. `README.md`, Install, the paragraph for cloud sessions: "the route works only once…" has no clear referent, and the sentence that sends the reader to the clone route until the merge does not help a cloud session, because the clone route is local. Say plainly: loading the plugin in a cloud session works only once the branch is merged to `main`; until then a cloud session cannot load it, and the clone route above is for a local session.
2. `plugin/.claude-plugin/plugin.json`, the description: "in a repository that follows Scaffold workflow conventions version 2" now also covers the first session, which runs before the repository follows them. Reword so that the first session is of a new project and the other three skills are for a repository that follows the conventions. Keep it one sentence if it stays readable, two if not. `claude plugin validate ./plugin` must still pass, and the test that pins the description must hold the new words.
3. `.claude-plugin/marketplace.json` has two descriptions, the marketplace's own and the plugin entry's. The test added for them reads only the entry's and `plugin.json`'s. Pin the marketplace's own description too (it must name the first session and must not name the template).
4. `dev/README.md`, the first sentence of the section on what is owed before the branch reaches `main`: one subject and three verbs, hard to follow. Make it two sentences.

## Commits and report

Two commits, in this order, each ending with your session's own attribution trailer and the line `Claude-Session: https://claude.ai/code/session_012WWhN6ndUPKQKbXoAuhzLu`. Put no model name anywhere else in a commit message. (A rehearsal note names the model the agent ran on, as the earlier notes do; that is the record, and it stays.)

1. `fix(plugin): print Replaced only where the text differs, and say plainly when no session is under way` — the three changes above with their tests.
2. `docs(dev): record two rehearsals of the first session as a skill` — the two notes, `README.md` and `dev/README.md`.

Before each commit: the focused modules. Before you finish: `dev/run-tests`, then the Python 3.11 command, then `claude plugin validate .`. Do not push. Start no subagent. `git status --short` empty afterwards.

Rules for every sentence: plain, complete sentences a reader new to the work can follow; no task numbers and no words like "ruling" or "fix round" where they would be the plan's shorthand; state nothing you have not checked.

Write your report to `task-8-report.md` in this folder, in the form `implementer-rules.md` gives, and reply with the short status contract.
