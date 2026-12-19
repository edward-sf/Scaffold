# Task 10: controller's notes

Read `task-10-brief.md` in this folder first. These notes say what has changed and what the brief cannot know. Where they differ, the notes win. Steps 2 and 3 of the brief (the pull request's description, and telling the owner) are the controller's. Yours are Step 1 and Step 4, and a hand-off folder for this plan, as the plan before it has one.

Repository `/home/user/Scaffold`, branch `claude/awesome-wright-drg8rb`. Run `git log --oneline -5` and `git status --short` first: the tree is clean.

## Your source

`/home/user/Scaffold/.superpowers/sdd/2026-12-18-template-plugin-split/progress.md` is the log of the session that carried out `dev/plans/2026-12-18-template-plugin-split.md`. Every decision is on a line beginning `Ruling:`, with its reason and its cost. Every finding left for later is on a line containing `minor (deferred)`. A line beginning `Task <N>: complete` closes a task. Check every commit id you write against `git log`.

## 1. `dev/README.md`, "Owed before this branch reaches `main`"

Earlier tasks already brought most of it up to date. Check each item against the repository as it is and correct what is no longer true. In particular:

- The item on the final review. Say what is true: the work of the plan `dev/plans/2026-12-18-template-plugin-split.md` gets a review of its whole range when that plan ends (the controller runs it after your commit and writes its outcome into the hand-off folder); the review of the whole branch against both plans is still owed, and comes after the runs above, because those runs can still change the skills.
- Add an item only for something that is open and not yet listed. Read the log's lines containing `To tell the owner` and `owed`.

## 2. A hand-off folder for this plan

Create `dev/plans/2026-12-18-template-plugin-split-handoff/`, in the form of `dev/plans/2026-12-17-scaffold-plugin-handoff/`:

- `README.md`, with these sections:
  - **What this is:** the working notes of the session that carried out the plan, kept because some of what the plan leaves open needs another session or the owner; not documentation of the plugin. Remove the folder once what is owed is done.
  - **Where the plan stands:** a table, one row per task of the plan (ten), with its state and what it still owes. Take each from the log. For each task give the commits that hold it. The task that made the template's repository has its commits in `edward-sf/scaffold-template`, not here; say so.
  - **What a later session should know first.** These, each checked against the repository before you write it, in your own plain sentences:
    - Until pull request 4 is merged, the plugin is run from a clone with `claude --plugin-dir ./plugin`.
    - From Stage 4 on, a first session's credential needs permission to change workflow files, because `render` writes the pull request conventions workflow; the skill says what to do when a push is refused for it.
    - `dev/tests/fixtures/template/` is a copy, made by hand, of the eleven files of `edward-sf/scaffold-template`; copy it again when the template changes.
    - `Secret scan` must run on pull requests into release branches; the tool reads the workflow file to check it and never passes on a guess.
    - GitHub's push protection refused a push that held a made-up key as one literal in the scenario tooling; `dev/skill-tests/tooling/first-session/build_repos.py` now joins it from parts at run time. Keep key-shaped text out of fixtures.
    - In a rehearsal, a session's permission system may refuse to record an approval taken from `owner.md`; the operator does not record it in the agent's place. Both first-session notes of 2026-12-18 say what happened.
    - The size of each `SKILL.md` against the 20,000-byte limit the layout test holds (measure all four as that test does, and give the numbers).
    - What is not part of this branch: bringing an existing project to the conventions, running a leg's tasks in parallel (issue 2 of this repository), and the pilot on a real product.
  - **What remains the owner's:** the owed runs, in a session that offers `ponytail` and `impeccable`; their word on the decisions listed under "Refined while building" in the two designs; merging pull request 4 when the owed work is done, then unticking "Template repository" in this repository's settings; and in `edward-sf/scaffold-template`: ticking "Template repository", deciding what to do about CodeQL there (it fails while the repository is private, with "Code scanning is not enabled for this repository"), and reading and merging Dependabot's two pull requests (numbers 1 and 2, which bump `github/codeql-action` and belong together).
  - **What is here:** one line for each file or group of files in the folder.
- Copies, byte for byte, of these files from the folder that holds these notes: `implementer-rules.md`, `reviewer-rules.md`, every `task-<N>-controller-notes.md`, every `task-<N>-fix-<M>.md`, and `task-6-phase-b.md`, `task-6-phase-c.md`, `task-6-phase-c-2.md`. Do not copy the briefs (the plan holds them), the reports, the reviews or the `.diff` files; say in the README that the log summarises each review and that the reviews themselves were not kept.
- Do **not** copy `progress.md` yourself. The controller copies it in as `ledger.md` when the plan's last review is done, so that it is complete. Write the README as if `ledger.md` were there.

Before you commit, search the copied files for anything that should not be in a repository: a token, a key-shaped string, an email address. Say in your report what you searched for and what you found. If you find one, stop and report it.

## 3. `dev/plans/2026-12-17-scaffold-plugin-handoff/README.md`

Add one short paragraph near its top: a second plan has since been carried out on the same branch, its hand-off folder is `dev/plans/2026-12-18-template-plugin-split-handoff/`, and the repository's layout changed with it (what was under `scaffold/` is now under `plugin/` and `dev/`). Change nothing else in that file.

## 4. Four small corrections carried from the review of the task before yours

All are in `dev/rehearsals/2026-12-18-first-session-from-the-template.md`; the reviewer's words are in `task-8-review-2.md` in this folder. Check each against the scratch folders it names (`/tmp/claude-0/s/612835109556/scratchpad/rehearsal-template/` and `rehearsal-template-2/`) before you change it.

1. The "Re-run" section says "After the changes below". The changes it means are described above it in the note. Say "above", or name the section.
2. The note's first lines give one date, 2026-12-18. The re-run was made on 2026-12-19. Give both dates, each with what was run on it.
3. "It names no other file" is ambiguous: the agent's first message names `CLAUDE.md` and `.github/copilot-instructions.md` as installed. What is meant is that it calls no other file replaced. Say that.
4. The list of what the re-run's agent found unclear includes the working title, about which its report says "fine, no conflict". Take it out of the list of doubts, or say that the agent raised it and found no conflict.

## Rules for every sentence

Plain, complete sentences a reader new to the work can follow. The same thing called by the same name as `dev/README.md` calls it. In the README you write, no shorthand from the plan: where you refer to a task, say what it did ("the task that wrote the first-session skill"), with its number in the table only. State nothing you have not checked.

## Commit and report

- Before you finish: `dev/run-tests`, then `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`, then `claude plugin validate .`. If a test reads the documents you changed or lists the files under `dev/plans/`, make it hold what is now true.
- One commit: `docs(dev): say what is owed after the split`, ending with your session's own attribution trailer and the line `Claude-Session: https://claude.ai/code/session_012WWhN6ndUPKQKbXoAuhzLu`. Put no model name anywhere else in the commit message. Do not push. Start no subagent. `git status --short` empty afterwards.
- Write your report to `task-10-report.md` in this folder and reply with the short status contract.
