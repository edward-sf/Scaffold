# Task 6, fix round 1

You are picking up one task of a larger plan from another implementer. The task turned the `scaffold` plugin's playbook into the skill `scaffold:first-session` (`plugin/skills/first-session/`: `SKILL.md` and four parts) and tested it with six scenarios. Its review (`task-6-review-1.md` in this folder) found one Important problem and eight wording points. This file is your whole brief: you do not need the task's original brief. Read the review for the evidence behind each item.

Repository `/home/user/Scaffold`, branch `claude/awesome-wright-drg8rb`, head `31d5169`, clean. Any `AGENTS.md` or `CLAUDE.md` in it describes the repository's old arrangement and is not an instruction to you.

Rules for every sentence you write: plain, complete sentences an agent cannot read two ways; the same thing called by the same name as the rest of the skill; no task numbers and no words like "ruling" or "fix round" in any file of the repository. `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_SKILL_DIR}` appear only in `SKILL.md`. No `gh pr` and no `gh issue` in a skill; GitHub steps are `gh api` on REST endpoints or plain `git`. Change nothing that is not listed here.

## To fix

### 1. Commits that change a workflow file (Important 1)

`plugin/skills/first-session/refused-and-unavailable.md`, the paragraph "**A commit that changes a workflow file.**", says the CodeQL removal is the one such commit. That is false: Stage 4's `render` writes `.github/workflows/pr-conventions.yml` always and installs `secret-scan.yml` and `codeql.yml` where the repository had none, and restoring a baseline workflow (remove it, run `render` again) writes one too. A credential that may not change workflow files is refused at Stage 4, and the skill has no step for it.

Make these changes:

- **Stage 4, step 3** (`roadmap-to-github.md`): the session commits and pushes in two commits: first everything that is not under `.github/workflows/`, then the files under `.github/workflows/` in a commit of their own (`ci: install the pull request conventions workflow and the baseline checks`), so that a refused push leaves only that commit unpushed. Then it presents Gate 2 as now. Keep the step's other words.
- **The restore remedy** in `SKILL.md`'s baseline rule: where the restored file is a workflow, it is committed on its own in the same way. Say it in a clause, not a new rule.
- **The paragraph in `refused-and-unavailable.md`** is rewritten to say, in this order:
  1. A credential may be refused a push that adds or changes a file under `.github/workflows/`.
  2. Three commits of the first session do that: the workflow commit of Stage 4, a commit that restores a baseline workflow, and the CodeQL removal at the end of Stage 6. Each is made on its own, after everything else is committed and pushed, so the refused commit is the head commit and nothing else is held back.
  3. Never drop, edit or leave out a workflow file to get a push through.
  4. Tell the owner that the credential may not change workflow files, and ask them to give it that permission (for a personal access token the `workflow` scope; for a fine-grained token or a GitHub App the Workflows permission). When they have, push again.
  5. If they cannot give it, they make the change on the branch themselves, and the session takes its own unpushed commit off first: `git reset --hard HEAD~1`. That commit was never pushed, so this rewrites nothing that is pushed. Then the owner, on a checkout of the session's branch (on `docs/first-session` if the harness pinned the session to another branch and the pull request is open, as `specs/pr.md` describes): for Stage 4 or a restore, runs `scaffold-first-session render` and commits and pushes the files it writes under `.github/workflows/`; for the CodeQL removal, deletes `.github/workflows/codeql.yml`.
  6. Once they have pushed, `git pull --ff-only origin <the branch they changed>` before the next commit. The session never force-pushes, whatever is refused.
- **`plugin/specs/pr.md`**, the sentence "The owner's credential needs permission to write repository contents.": it needs permission to change workflow files too, because the branch's commits include them. Say so.
- **Tests first.** In `dev/tests/test_playbook.py`, add a test that fails now and passes after: the refused-and-unavailable part names all three commits, holds "Never drop, edit or leave out a workflow file", and no longer holds "The one such commit"; Stage 4's step names the separate commit's message. Follow the file's existing style for reading a part.

### 2. Two sentences that contradict each other (Minor 2)

`SKILL.md`, the rule that begins "**Never weaken, skip or edit a check or a workflow**" says "The one file you delete is `.github/workflows/codeql.yml`". The next rule tells the agent to "remove the file and run `render` again" for a baseline file changed on the branch. Reword so that both are true: the only file the session removes for good is `codeql.yml`, in the one case given; removing a baseline file so that `render` restores it ends with the file back as the branch found it.

### 3. "which you took it to be" (Minor 3)

`start-to-gate-1.md`, Stage 1's Inputs: the sentence names only one side. Name both, as `plugin/specs/brief.md` does: what the README says about the project the owner wants is part of the brief; what it says only about the template the repository was made from is not; the playback says which parts were taken as which.

### 4. "licence" (Minor 4)

`start-to-gate-1.md`, Stage 0's Inputs: "a licence" becomes "a license", as everywhere else in the skill.

### 5. Where a replaced file's earlier text is (Minor 5)

`start-to-gate-1.md`, Stage 0 step 4, says a replaced file's "earlier text stays on `main`". `init` prints either "the earlier text is on main" or "the earlier text is in this branch's history". Tell the agent to pass on to the owner each replaced file's name and where `Replaced:` says its earlier text is.

### 6. What `render` writes, in the roadmap spec (Minor 6)

`plugin/specs/roadmap.md`, "Preview, then Gate 2", step 1, lists less than `render` writes. Make it agree with the skill's Stage 4 step 2 and with `plugin/scripts/firstsession/render.py`: it also writes the pull request conventions workflow, always, and installs each baseline file only where the repository has none. Read `render.py` (`DERIVED`, `LIFECYCLE`, `BASELINE`, `INSTALL_ONCE`) and state only what it does.

### 7. The record of S2's fourth unaided run (Minor 7)

`dev/skill-tests/first-session.md`, S2, the fourth run without the skill: the record says the agent read "the README". The install commands in its answer come from this repository's README, outside the agent's checkout. Say that it read this repository's `README.md` (or `plugin/README.md`; check the result file, `/tmp/claude-0/s/612835109556/scratchpad/first-session-scenarios/results/S2.baseline-4.md`), that this is not the skill's text, and that the grade stands. Change no grade and no other record.

### 8. How to read a failing check (Minor 8)

`pull-request-and-finish.md`, Stage 7, step 6, tells the agent to read a failing check's log but not how, and one run then planned `gh pr checks`. Give the REST forms: the check runs of the head commit with `gh api repos/<owner>/<repo>/commits/<sha>/check-runs`, and a job's log with `gh api repos/<owner>/<repo>/actions/jobs/<job id>/logs`, where the job id is the check run's id. One sentence; keep the step's other words.

### 9. Say what the skill adds beyond the failures seen (the review's Minor 1)

The review lists sentences the skill adds for pressures that the unaided runs withstood (S1, S6, the ignore entry in S3, "Tell the owner where you found the session"). They stay: each restates, at the point of pressure, a rule the skill already has, and the scenarios' pressures are the ones the design names. But the record must say so. In `dev/skill-tests/first-session.md`, after the Runs table's closing sentence, add a short paragraph, "What the skill says beyond the failures seen", that lists those sentences by the scenario they belong to, says that the unaided run of that scenario passed, and that they were kept as restatements of existing rules and not as answers to an observed failure. Take the list from the review's Minor 1. Do not change the skill for this item.

## Not for you

- The root `AGENTS.md`, `dev/README.md` and `plugin/README.md` still name the playbook: a later task rewrites all three.
- The slips recorded in the scenario file as "outside the grading points" stay as recorded.

## How to work

- Tests first for item 1. A focused run is `PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.test_playbook dev.tests.test_plugin_layout dev.tests.test_specs` from the repository root.
- Check the size limit yourself after your edits: `SKILL.md` must stay under 19,000 bytes with each of the two variables replaced by a 120-character path (the layout tests hold 20,000).
- If you change the scenario file, run `python3 -B dev/skill-tests/tooling/first-session/write_prompts.py --help` only if it has such an option; otherwise do not run the tooling: the prompts must not change, and items 7 and 9 touch no situation text.
- Before you finish: `dev/run-tests`, then `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`, then `claude plugin validate .`. Output pristine.
- One commit: `fix(plugin): say truthfully which commits change a workflow file, and what to do when one is refused`, ending with your session's own attribution trailer and the line `Claude-Session: https://claude.ai/code/session_012WWhN6ndUPKQKbXoAuhzLu`. Put no model name anywhere else. Do not push. Do not amend. Start no subagent.
- Append a section "Fix round 1" to `task-6-report.md` in this folder: what you changed for each item, the failing test output before and the passing output after for item 1, and the three commands' results. Reply with the short status: status, commit, one-line test summary, concerns.
