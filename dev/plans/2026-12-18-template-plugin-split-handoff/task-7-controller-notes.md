# Task 7: what the brief cannot tell you

Read the brief first (`task-7-brief.md` in this folder). These notes add what it cannot know. Where they differ from the brief, ask before you start.

## The state you start from

- Repository `/home/user/Scaffold`, branch `claude/awesome-wright-drg8rb`, clean. It used to be a GitHub template that also carried a plugin. It is now the plugin's repository alone: everything a user installs is under `plugin/` (four skills, two command-line tools, templates and document standards), and everything else for working on it is under `dev/`. A separate, small repository will be the template.
- The suite is `dev/run-tests` and, on the floor version, `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`. A focused run is `PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.<module>` from the repository root; `dev/run-tests` takes no module name.
- The root documents and the repository's own checks still describe the old arrangement. This task rewrites them.

## Changed since these notes were first written

- **The template's repository exists:** `edward-sf/scaffold-template`, cloned at `/home/user/scaffold-template` (read-only for you; commit `2ae61ff`). Its eleven files are final.
- **The fixture follows the template.** `dev/tests/fixtures/template/` stands for a repository made from the template, so it holds what the template holds. Make its eleven files byte copies of the files of the same paths in `/home/user/scaffold-template` (compare with `cmp`; four differ today: `README.md`, `.github/workflows/secret-scan.yml`, `.github/workflows/codeql.yml`, `.github/dependabot.yml`). Then run the suite: the first session's end-to-end test from the template must still reach `finish` with nothing failing. If a test fails because the tool cannot cope with the template's real files, stop and report it; do not bend the fixture back. Where a test pinned the old fixture's text, change the pin. `dev/README.md` says in one sentence where the fixture comes from and that it is copied again by hand when the template changes.
- **The skill `scaffold:first-session` exists** (`plugin/skills/first-session/`, a `SKILL.md` and four parts) and the playbook is gone. The root `AGENTS.md`, `dev/README.md` and every other living document that still speaks of "the playbook" or of `PLAYBOOK.md` names the skill instead. Its scenario file is `dev/skill-tests/first-session.md`; its tooling is under `dev/skill-tests/tooling/first-session/`.
- **`init` has one more refusal** than these notes knew: a checkout with no commit. If `dev/README.md` lists what `init` refuses, read the list from `plugin/scripts/firstsession/lifecycle.py`.

## Small corrections carried from the review of the task before yours

Each was found by a reviewer after the last commit of that task. Make them in your commit; they are part of your task.

1. `plugin/skills/first-session/refused-and-unavailable.md`, the paragraph "**A commit that changes a workflow file.**", its last lines: after "run `git pull --ff-only origin <the branch they changed>`", the agent has no next move if the pull refuses because the owner's commit does not descend from the session's head. Add one clause: in that case tell the owner what the pull printed and ask them to make their change again on top of the pushed head; never force. Change nothing else in the skill.
2. `dev/tests/test_playbook.py`, the test of that paragraph: the line `refused_text = refused` only renames a variable. Use `refused` and drop the line.
3. `dev/skill-tests/first-session.md`, S3, the paragraph that records the third and fourth runs with the skill: it says the third run "also offers a merge past the check", which implies the fourth does not, and that the fourth run's message "leaves two placeholders". Both runs offer the merge past the check, and the fourth leaves three placeholders: the third is the one that begins "what the new check run shows". Check both against `/tmp/claude-0/s/612835109556/scratchpad/first-session-scenarios/results/S3.skill-3.md` and `S3.skill-4.md` and correct the two statements. Change no grade.
4. `dev/README.md`, the list of things not yet verified, gains one more: which permission a credential needs before GitHub accepts a push that changes a workflow file (the skill says the `workflow` scope for a personal access token and the Workflows permission for a fine-grained token or a GitHub App; this was not checked against GitHub's documentation in the session that wrote it).

## What the documents must be true to

Read these before you write, and state nothing they do not support:

- the design, `dev/specs/2026-12-18-template-plugin-split-design.md`, including its last section, "Refined while building";
- the four skills under `plugin/skills/` (their frontmatter says what each is for);
- the tools: `plugin/scripts/scaffold-first-session --help` and `plugin/scripts/scaffold-check --help`;
- `plugin/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` for the plugin's name, its three dependencies and the marketplaces they come from;
- the present `README.md`, `plugin/README.md` and `dev/README.md`, which hold many facts that stay true and were checked against Claude Code's documentation: keep each such fact, stated once.

## Decisions for this task

- **The plugin's README is the root README.** `plugin/README.md` is deleted and every install fact it held moves to the root `README.md`: the two install commands, what Claude Code does about the three dependencies, cloud sessions and the address `claude.ai/customize/plugins`, the sentence about `extraKnownMarketplaces`, trying the plugin from a clone with `claude --plugin-dir ./plugin`, and what `scaffold-check` prints. If a test or `claude plugin validate` needs a README inside `plugin/`, stop and say so.
- **What the README must say plainly about the plugin's state:** it is written but not yet proven; most scenarios of the leg and design-foundation skills are still to be run with the plugins those skills depend on; it has not yet been installed from this repository; it has not run a release from start to finish; and until the branch that adds it is merged, it is run from a clone with `claude --plugin-dir ./plugin`.
- **The template.** One paragraph: a separate repository, `edward-sf/scaffold-template` (<https://github.com/edward-sf/scaffold-template>), holds the files every project keeps (baseline checks and settings); a project may be started from it or from an empty repository, and `scaffold:first-session` installs whatever is missing. The template does not need the plugin, and the plugin does not need the template. The template's repository exists and is private at present; say nothing about its visibility.
- **`scaffold:adopt` is no longer planned as a separate skill.** Bringing an existing project to the conventions is a later stage, built on the first session's machinery. Where the present documents say `scaffold:adopt` is to come, say that instead.
- **`AGENTS.md`** at the root is for agents working on the plugin: what the repository is, that `dev/README.md` is the guide, how to run the tests, and that nothing under `plugin/` may import from `dev/`. It has no banner and no marker. `CLAUDE.md` stays `@AGENTS.md`.
- **The repository's own checks.** `tests.yml` as the brief says. Its action is pinned to a full commit SHA with a version comment, and it declares `permissions`, as the test of workflow files requires of every workflow here. `first-session.yml` and `.github/copilot-instructions.md` are deleted. The root `pr-conventions.yml` becomes the general form: the same text as `dev/tests/fixtures/template/.github/workflows/pr-conventions.yml`.
- **Tests that still treat this repository as a template.** Some tests check the repository's own tree against rules for a new project (the allowed-paths test that now skips `dev/` and `first-session.yml`, the tests of the root `first-session.yml`, of the banner in the root `AGENTS.md` and of the root README's marker). Each either goes, because this repository is no longer a project made from a template, or is pointed at the fixture or the plugin's templates if what it protects still exists there. Say in your report what you did with each and why. Delete no test that protects something that still exists.
- **`dev/README.md`.**
  - The layout section shows the repository as it is: `plugin/` with its skills, scripts (the three packages `firstsession`, `scaffoldcheck`, `scaffoldcore`), templates (`project/`, `lifecycle/`, `baseline/`, the rulesets, the merge settings) and specs; `dev/` with its parts. One tree, rooted at the repository.
  - How to run one test module: the focused command above.
  - The section on rehearsing a first session says that `dev/rehearse` takes `--from {template,empty}` and what each start builds, and no longer describes copying this checkout's tree.
  - The section on what is owed before the branch reaches `main`: keep its five items, with their paths as they now are. If the task before yours could not run something for the first-session skill, its scenario file says so; add an item for it.
  - The sections that explained the digests of shipped files and what `init` removes are rewritten to what the tool does now (lifecycle and baseline files; `init` deletes nothing).
  - Its list of sources and its list of things not yet verified stay, corrected only where a path or a fact changed. Add to the unverified list: that Claude Code copies only the plugin's directory into a user's plugin cache; that `scaffold:first-session` can be started by asking for the first session in plain words.
- **Living documents that name moved paths:** the "how the scenarios are run" parts of `dev/skill-tests/leg.md`, `release.md`, `design-foundation.md` and `first-session.md`, `dev/skill-tests/tooling/README.md`, and the hand-off folder's `README.md` (only its sentences about where things are; its table of what was done stays). The records of past runs inside the scenario files are history: do not edit them.
- **Historical documents keep their text:** everything else under `dev/plans/`, `dev/specs/` and `dev/rehearsals/`.

## Wording

The owner reads these documents and has asked for plain, complete sentences a reader new to the work can follow, the same thing called by the same name throughout, and no shorthand from the plan (task numbers, ruling labels).

## Checks before you report

1. `dev/run-tests`
2. `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`
3. `claude plugin validate .`
4. Every command a document tells the reader to run: run it, or say why you could not.
5. `git status --short` is empty after your commit.

## Commit and report

- One commit, with the message the brief gives, ending with your session's own attribution trailer and the line `Claude-Session: https://claude.ai/code/session_012WWhN6ndUPKQKbXoAuhzLu`. Put no model name anywhere else. Do not push.
- Do not start any subagent. Do not touch `.superpowers/` except to write your report.
- Write your full report to `/home/user/Scaffold/.superpowers/sdd/2026-12-18-template-plugin-split/task-7-report.md`, in the form `implementer-rules.md` (same folder) gives.
