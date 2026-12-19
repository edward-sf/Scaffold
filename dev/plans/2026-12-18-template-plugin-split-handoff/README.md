# Hand-off: the template and plugin split

## What this is

These are the working notes of the session that carried out `../2026-12-18-template-plugin-split.md`. They are kept because some of what that plan leaves open needs another session, or the owner. They are not documentation of the plugin. Remove this folder once what is owed is done; `dev/README.md`, "Owed before this branch reaches `main`", lists it. The earlier plan's notes are in `../2026-12-17-scaffold-plugin-handoff/`, and the same advice holds for that folder.

## Where the plan stands

Every task is complete and was reviewed, with the fixes its review asked for. These notes call the session that carried out the plan, and gave each task to an implementer and a reviewer, "the controller". Each commit below is in this repository unless the row says otherwise.

| Task | State | Commits | Still owed |
| :--- | :--- | :--- | :--- |
| 1: move the tree, so that the first-session tool runs from the plugin and development files are under `dev/` | Complete | `d7ff770`, after `e3836de`, which corrected four points of the plan before the work began | Nothing |
| 2: one copy of what the two tools share (the reader of `AGENTS.md`'s conventions lines, the one `gh` call, the rulesets) | Complete | `75174b8`; `d32d6c6` followed it, the controller's own commit, which changed the plan and the design so that `Secret scan` must run on pull requests into release branches | Nothing |
| 3: `init` and `finish` for a project that never held the tool | Complete after three fix rounds | `2ea72bf`, `8525635`, `dc0f24b`, `024c932` | Nothing of its own. A few small findings are in the ledger as `minor (deferred)` |
| 4: lifecycle files and baseline files, without the lists of digests | Complete after two fix rounds | `862a229`, `0cae65f`, `aef1e8f` | Nothing of its own |
| 5: a whole first session as a test, from the template and from an empty repository | Complete | `a1dc702` | Nothing |
| 6: the skill `scaffold:first-session`, in place of the playbook | Complete after two fix rounds. S1 to S6 pass with the skill, each twice or more | `68ebe6e`, `31d5169`, `47604fb`, `6441a12` | No scenario. No session has yet loaded the skill through a Skill tool that offered it; `dev/README.md`, "Not yet verified against live GitHub", says what that leaves open |
| 7: this repository as the plugin's alone, and its documents | Complete after one fix round | `f1cc64b`, `a31d3f6` | Nothing of its own |
| 8: two rehearsals of a first session with the skill (from an empty repository and from the template), and the three changes they led to | Complete after one fix round | `90eb696`, `2def737`, `f33d039` | The rehearsal from the template stopped at Gate 1 and has not been run past it; `dev/README.md`, owed item 6 |
| 9: the template's own repository, `edward-sf/scaffold-template` | Complete. Its commits are in that repository, not here | `c09944a` and `2ae61ff` there, after the owner's first commit `81091fc` | The owner's steps below |
| 10: hand over | This commit (`docs(dev): say what is owed after the split`): the owed list, this folder, a paragraph in the earlier hand-off's `README.md`, and four corrections to the template rehearsal's note | The commit that adds this folder | Nothing of its own: its review has since approved it. Beyond it, the controller owes the pull request's description and the message to the owner, the account of this plan's outcome that the controller sends the owner when it ends. The review of the plan's whole range has been done, and the commits after this one make the fixes it asked for |

`ledger.md` is the log of the run, copied here when the plan's last review was done. Every decision is on a line beginning `Ruling:`, with its reason and its cost; every finding left for later is on a line containing `minor (deferred)`; a line beginning `Task <N>: complete` closes a task. The ledger summarises each review. The reviews themselves were not kept, nor were the briefs (the plan holds them), the reports or the diffs reviewed. The controller writes the outcome of the review of the plan's whole range into the ledger once it is done.

The review of the whole branch against both plans is still owed. It comes after the owed runs, because those can change the skills.

## What a later session should know first

- **Until pull request 4 is merged,** the plugin is run from a clone of this repository: Claude Code is started in the project's repository with `claude --plugin-dir <clone>/plugin`. The marketplace is not yet on `main`.
- **A first session's credential needs permission to change workflow files** from Stage 4 on, because `render` writes the pull request conventions workflow and Stage 4 commits and pushes it. Before the split the first session needed that permission only at its very end. `plugin/skills/first-session/refused-and-unavailable.md` says what the session does when GitHub refuses the push: it drops its unpushed commit, and the owner runs `render` on the branch. Which permission GitHub asks for was not checked; `dev/README.md` lists it among the facts not yet verified.
- **`dev/tests/fixtures/template/` is a copy, made by hand, of the eleven files of `edward-sf/scaffold-template`.** No test reads the template's repository. When the template changes, copy its files again.
- **`Secret scan` must run on pull requests into release branches.** The first-session tool reads the secret-scan workflow file to check this, and where it cannot read the trigger it reports the item as unverified; it never passes on a guess. The template's own `secret-scan.yml` runs on every pull request. A project whose scan runs only on pull requests into `main` would never be able to merge a task pull request.
- **GitHub's push protection refused a push that held a made-up key as one literal** in the scenario tooling. `dev/skill-tests/tooling/first-session/build_repos.py` now joins the key from three parts at run time. Keep key-shaped text out of fixtures, even made-up text.
- **In a rehearsal, a session's permission system may refuse to record an approval taken from `owner.md`.** It did in the rehearsal from the template, at Gate 1, and had allowed the same command about a quarter of an hour earlier in the rehearsal from an empty repository. The agent stopped and did not work round it, and the operator did not record the approval in the agent's place. The two notes `dev/rehearsals/2026-12-18-first-session-from-the-template.md` and `dev/rehearsals/2026-12-18-first-session-from-an-empty-repository.md` say what happened.
- **Each `SKILL.md` must stay under 20,000 bytes** once its two path variables are filled in with 120-character paths, as `dev/tests/test_plugin_layout.py` measures them. At the end of this plan they measure: `design-foundation` 19,125, `first-session` 12,439, `leg` 19,560, `release` 15,393. The next change to the leg's or the design foundation's skill needs a cut, or a move of text into one of its parts.
- **What is not part of this branch:** bringing an existing project to the conventions; running a leg's tasks in parallel (issue 2 of this repository); and the pilot on a real product.

## What remains the owner's

- **The owed runs,** in a session whose Skill tool offers `ponytail` and `impeccable`: the leg's and the design foundation's scenarios with the skills, and the rehearsal of a leg. `dev/README.md` lists them as owed items 1 to 3.
- **A word on the decisions** listed under "Refined while building" in `dev/specs/2026-12-17-release-workflow-design.md` and in `dev/specs/2026-12-18-template-plugin-split-design.md`. The ledgers mark each "to put to the owner". The owner confirms or changes each one; a change is made in the skills and in the design together.
- **The first session rehearsed from the template past Gate 1,** with the owner present to answer the gates, or in a session whose permission system lets an agent record words taken from `owner.md`. `dev/README.md`, owed item 6.
- **Merging pull request 4** when the owed work is done, and then unticking "Template repository" in this repository's settings.
- **In `edward-sf/scaffold-template`:** ticking "Template repository" in its settings; deciding what to do about CodeQL there, which fails while the repository is private, at the step "Perform CodeQL analysis", with "Code scanning is not enabled for this repository"; and reading and merging Dependabot's two pull requests, numbers 1 and 2, which bump `github/codeql-action` and belong together.

## What is here

- `ledger.md`: the log of the run, as described above.
- `implementer-rules.md`, `reviewer-rules.md`: the working rules every implementer and reviewer was given.
- `task-<N>-controller-notes.md`, one for each of the ten tasks: what the controller told that task's implementer beyond the plan's text. Where they differ from the plan, the notes won. The notes for the last task are the instructions for this hand-over.
- `task-3-fix-1.md` to `task-3-fix-3.md`, `task-4-fix-1.md`, `task-4-fix-2.md`, `task-6-fix-1.md`, `task-6-fix-2.md`, `task-7-fix-1.md`, `task-8-fix-1.md`, `task-9-fix-1.md`: the exact lists of fixes ruled from each review, given to the implementer who made them.
- `task-6-phase-b.md`, `task-6-phase-c.md`, `task-6-phase-c-2.md`: what the controller told the implementer of the task that wrote the first-session skill at its three later steps: after the runs without the skill (phase B, which wrote the skill), after the first runs with it (phase C), and before the second round of runs and the commit.

Paths in these notes that begin `/tmp/claude-0/`, `.superpowers/` or `/home/user/` belonged to that session's machine and are gone. The scripts that build the first-session scenarios' scratch repositories and prompt files are kept in `../../skill-tests/tooling/first-session/`.
