# Working on the scaffold plugin

This repository is the `scaffold` Claude Code plugin and nothing else. Everything a user installs is under `plugin/`; everything for working on it is under `dev/`, which is never installed. This file is the developer guide. It sits in `dev/` beside the designs in `dev/specs/`, the implementation plans in `dev/plans/` and the notes of past rehearsals in `dev/rehearsals/`. The repository's `README.md` is the plugin's own, for the people who install it, and `AGENTS.md` points an agent working here to this file.

## Owed before this branch reaches `main`

The branch that brings in workflow conventions version 2 and the `scaffold` plugin must not reach `main` until the work below is done. The same branch makes this repository the plugin's alone and moves the template to `edward-sf/scaffold-template`. A project is told to run its first session and its releases with the plugin, so the plugin must first have been tried on every scenario and on a rehearsed leg. The plugin is written, each skill has been reviewed, and `scaffold-check` is complete; what remains needs sessions whose Skill tool offers the plugins the skills depend on, which the session that built the plugin did not have. Work through items 1 to 3 in this order. Item 4 comes after items 1 to 3 and item 6, because their runs can still change the skills. Items 5 and 6 can be settled at any time. Item 7 holds the owner's own steps: the merge of pull request 4 comes after everything above it is done, the step in this repository's settings after that merge, and the steps in `edward-sf/scaffold-template` at any time:

1. **`scaffold:leg` on its scenarios L1 to L6, L8 and L9, with the skill** (`dev/skill-tests/leg.md`). Each needs a session whose Skill tool offers `superpowers` and `ponytail`. L7 has passed with the skill.
2. **`scaffold:design-foundation` and the interface loop on D1 and D3 to D6, with the skill** (`dev/skill-tests/design-foundation.md`). D1, D3 and D4 need a session whose Skill tool offers `impeccable`; D5 and D6 need `impeccable` and `ponytail`. D2 has passed with the skill.
3. **The rehearsal of a leg,** as "Rehearsing a leg" below describes, in a session with the plugin, `superpowers` and `ponytail` loaded, and its note in `dev/rehearsals/`.
4. **The final review of the whole branch** against `dev/plans/2026-12-17-scaffold-plugin.md` and `dev/plans/2026-12-18-template-plugin-split.md`, with its fixes. It is still owed. The work of the second plan, the split, gets a review of its whole range when that plan ends, and the outcome is written into `dev/plans/2026-12-18-template-plugin-split-handoff/`; that review does not replace this one. This one comes after the runs above, because those runs can change the skills.
5. **The owner's word on the decisions made while building.** Some decisions refine an approved design and were made without the owner. The lists "Refined while building" in `dev/specs/2026-12-17-release-workflow-design.md` and in `dev/specs/2026-12-18-template-plugin-split-design.md` record each, and the hand-off ledgers of the two plans mark them "to put to the owner". The owner confirms or changes each one; a change is made in the skills and in the design together.
6. **A first session rehearsed from the template, past Gate 1.** The rehearsal from the template stopped at Gate 1, because the rehearsing session's permission system refused to record the stand-in owner's approval; `dev/rehearsals/2026-12-18-first-session-from-the-template.md` says where it stopped and why. Run it again with the owner present, to answer the gates themselves, or in a session whose permission system lets an agent record words taken from `owner.md`, and write what it shows beside that note.
7. **The owner's own steps.** In this repository, once everything above is done: merge pull request 4, and then untick "Template repository" in the repository's settings, because the template now lives in `edward-sf/scaffold-template`. In `edward-sf/scaffold-template`, at any time: tick "Template repository" in its settings; decide what to do about its CodeQL workflow, which fails there while the repository is private, with "Code scanning is not enabled for this repository"; and read and merge Dependabot's two pull requests, numbers 1 and 2, which bump `github/codeql-action` and belong together.

`scaffold:release` owes nothing: R1 to R6 all pass with the skill. `scaffold:first-session` owes no scenario either: S1 to S6 all pass with the skill (`dev/skill-tests/first-session.md`). Those runs read the skill from its file, though, and no session has yet loaded it through a Skill tool that offered `scaffold:first-session`; "Not yet verified" below lists what that leaves open. Record each run in its scenario file's Runs table, and change a skill only when a run shows it failing or passing by a loophole, as "Changing a skill" below says.

The notes of the session that built the plugin, with every ruling it made and every finding it left for later, are in `dev/plans/2026-12-17-scaffold-plugin-handoff/`; its `README.md` says where each task of the plan stands. The notes of the session that carried out the split are in `dev/plans/2026-12-18-template-plugin-split-handoff/`, with the same kind of `README.md`. Remove both folders once the work above is done.

## Layout

```
.claude-plugin/marketplace.json   the marketplace `scaffold`: the one plugin, and the three marketplaces its
                                  dependencies may come from
.github/                          this repository's own checks: workflows/ (tests.yml, pr-conventions.yml,
                                  secret-scan.yml and codeql.yml), dependabot.yml and ISSUE_TEMPLATE/. Its
                                  pr-conventions.yml is the general form, the template's own text; the plugin's copy,
                                  plugin/templates/lifecycle/.github/workflows/pr-conventions.yml, is the form for a
                                  project that uses the plugin, with release branches. They differ on purpose.
.editorconfig, .gitattributes, .gitignore   this repository's own hygiene files
AGENTS.md, CLAUDE.md              the guide for an agent working here; CLAUDE.md is the one line `@AGENTS.md`
README.md                         the plugin's README, for the people who install it
plugin/                           everything a user installs
├── .claude-plugin/plugin.json    the plugin's name, version and three dependencies
├── scripts/
│   ├── scaffold-first-session    the first session's tool: run `scaffold-first-session --help`
│   ├── scaffold-check            the mechanical check's entry point
│   ├── firstsession/             the first session's package: Python 3.11 or later, standard library only, one
│   │                             module per responsibility
│   ├── scaffoldcheck/            `scaffold-check`'s package: the command line, one module per subcommand, the
│   │                             release record's reader, the GitHub reader and the report
│   └── scaffoldcore/             what both tools share: the `gh` call, the reader of `AGENTS.md`'s conventions
│                             lines and the reader of workflow files
├── skills/
│   ├── first-session/            `scaffold:first-session`: SKILL.md and the four parts holding its nine stages
│   ├── leg/                      `scaffold:leg`: SKILL.md and the parts it reads
│   ├── release/                  `scaffold:release`: SKILL.md and commands.md
│   └── design-foundation/        `scaffold:design-foundation`: SKILL.md, foundation-task.md and rebuilds.md
├── specs/                        one spec per written deliverable, read stage by stage, and DELIVERABLES.md, the
│                                 contract: one row per item the readiness check reports
└── templates/
    ├── project/                  the three skeletons `init` installs: AGENTS.md, CLAUDE.md, copilot-instructions.md
    ├── lifecycle/                the files the plugin owns: pr-conventions.yml
    ├── baseline/                 the files the project owns, installed only where missing: the two
    │                             workflows secret-scan.yml and codeql.yml, dependabot.yml, the feature request form
    │                             and the hygiene dotfiles
    ├── protect-main.json, protect-release.json   the two rulesets
    ├── merge-settings.json       the repository's merge settings
    └── CODEOWNERS, CONTRIBUTING.md, SECURITY.md, PULL_REQUEST_TEMPLATE.md, ISSUE_TEMPLATE/   fixed-text files with
                                  markers, rendered into the project

dev/                              never installed
├── README.md                     this file
├── run-tests                     runs every test
├── rehearse                      builds a scratch repository for rehearsing a first session
├── rehearse-leg                  builds a scratch repository for rehearsing a release leg
├── leg-product/                  the word counter and the roadmap manifest that rehearse-leg builds from
├── skill-tests/                  the plugin's skill scenarios, with their records, and in tooling/ the scripts
│                                 that set them up
├── fake_github.py                an in-memory GitHub that answers the tools' `gh api` calls
├── fakegh/gh                     a stand-in `gh` that serves a saved fake GitHub
├── tests/                        unittest modules and their fixtures; fixtures/template/ stands for a repository
│                                 made from the template
├── rehearsals/                   a note on each rehearsal
├── specs/                        the designs
└── plans/                        the implementation plans
```

`dev/tests/fixtures/template/` holds the eleven files of the template's repository, `edward-sf/scaffold-template`, as they were at its commit `2ae61ff`. They are copied again by hand when the template changes: no test reads the template's repository, and no file here is required to equal one there. The tests and `dev/rehearse` use the fixture wherever they need a repository made from the template.

## What the first-session tool does to a project

The tool runs from the plugin against the project in the current directory: the repository that holds it, or, outside any git repository, the current directory itself. It never changes the plugin. Each file it writes is one of three kinds:

- **A lifecycle file is the plugin's.** Today that is `.github/workflows/pr-conventions.yml`. `render` always writes it from `plugin/templates/lifecycle/`, and the check compares it with the plugin's own copy byte for byte.
- **A baseline file is the project's.** There are seven: the workflows `secret-scan.yml` and `codeql.yml`, `dependabot.yml`, the feature request form, and the hygiene dotfiles `.editorconfig`, `.gitattributes` and `.gitignore`. `render` installs one only where the working tree has none, and never overwrites one. It installs the file as the session's branch found it, where the commit the branch started from had it, and otherwise from `plugin/templates/baseline/`. The check holds a baseline file to that same start: where the branch started with the file it must still be that one, so a file the branch changed fails, and a file on `main` with text unlike the plugin's copy passes; where the branch started without the file it must be the plugin's copy. A project made from the template has all seven already.
- **A derived or install-once file** (`docs/ROADMAP.md`, `.github/CODEOWNERS`, the issue templates `config.yml` and `bug_report.yml`, `CONTRIBUTING.md`, `SECURITY.md` and the pull request template) is written from the plugin's `templates/` and the project's manifest. The last three are written only where they do not exist, or where the file is still the one the session's branch started with, which `render` then replaces and names with `Replaced:`; otherwise they are kept, because the agent completes their marked sections in place.

`init` installs three skeletons, `AGENTS.md` with the first-session banner, `CLAUDE.md` and `.github/copilot-instructions.md`, and creates `scaffold/session/`. `init` deletes nothing. Where a skeleton's path already holds a file with other text, `init` replaces it on the session's branch and says so by name, with where the earlier text is: `Replaced: AGENTS.md (the earlier text is on main)` where the text it replaced is `main`'s, and `(the earlier text is in this branch's history)` otherwise. A file that already holds the skeleton's text is installed without a `Replaced:` line. Run a second time it does not install the skeletons again. `init` refuses, and changes nothing, when:

- it cannot tell which GitHub repository this is (set `GH_REPO=owner/name`), or `GH_REPO` names a repository other than `origin`'s;
- the checkout has no `origin` remote (run `init` in a clone of the repository);
- `gh` is not installed, or cannot read the repository;
- the default branch is not `main`, issues are turned off, or the agent's credential cannot push to the repository;
- the current directory is inside the plugin's own repository;
- `main`, or a branch `docs/first-session` that `origin` has, cannot be read from `origin`, or `main` has no commit yet (the owner gives it its first commit);
- the repository is not a new project: `main` already holds a path other than a README, a license, `.gitignore`, `.gitattributes`, `.editorconfig`, `AGENTS.md`, `CLAUDE.md` or something under `.github/`;
- the checkout has no commit, though `main` on `origin` has one;
- the checkout is on `main`, or on no branch (a detached `HEAD`), so the session's branch must be created first;
- a first session is already under way: `origin` has a branch `docs/first-session` whose head holds `scaffold/session/repo.json`, this checkout does not hold that file, and `HEAD` does not descend from that branch's head;
- one of the three skeletons has uncommitted changes.

`finish` is the only command that removes anything. It refuses unless the tree is clean and the check has no blocking item, and then, in one commit, it removes `scaffold/session/` and the banner from `AGENTS.md`. Nothing else under `scaffold/`, and no other file, is removed; a project's own tracked files under `scaffold/` stay. Any failure on the way puts the repository back at the commit `finish` started from.

## Running the tests

Run `dev/run-tests` from the repository root. To run one test module, from the repository root: `PYTHONPATH=plugin/scripts python3 -B -m unittest dev.tests.<module> -v`; `dev/run-tests` takes no module name. The tests use `unittest` and the fake GitHub, never the network, and their output must be pristine.

The tests of `scaffold-check` (`test_check_conventions.py`, `test_check_leg.py`, `test_check_record.py`) and of the first-session tool put `plugin/scripts` on `sys.path` and import its packages from there; `test_agentsmd.py` and `test_gh.py` test `scaffoldcore`, the one reader of `AGENTS.md`'s conventions lines and the one `gh` call that both tools use; `test_plugin_layout.py` checks the marketplace, the manifest and each skill's parts; `test_first_session_skill.py` checks the first-session skill and the documents; `test_rehearse_leg.py` checks the leg rehearsal's harness.

The documents promise Python 3.11 or later. `test_python_floor.py` compiles every Python source of the plugin, and the scripts `rehearse`, `rehearse-leg` and `dev/fakegh/gh`, with `python3.11`. Where `python3.11` is not installed, that test is skipped, the run ends `OK (skipped=1)`, and `-v` shows the reason. To run the whole suite on Python 3.11 itself: `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`.

`claude plugin validate .`, run from the repository root, checks the marketplace file against Claude Code's own rules, and `claude plugin validate ./plugin` checks the plugin. The second lists the four skills by the names Claude Code gives them, and reports that the plugin has no license file and no icon, which the plugin directory, the catalog plugins are submitted to, asks for; that does not change its result. Both must end `Validation passed`.

## Conventions for this repository's own pull requests

This repository follows the branch, title and commit conventions the first session sets up in a project, and its `PR Conventions` and `Secret scan` workflows run on its own pull requests, with `Tool tests` (`tests.yml`, which runs `dev/run-tests`) and CodeQL. It does not follow the release conventions: it has no release branches, its pull requests go from a task branch to `main`, and its `PR Conventions` is the general form, the title and head-branch steps only.

- **Branches:** `<type>/<issue-number>-<short-kebab-summary>`, or `<type>/<short-kebab-summary>` for a small change with no issue. The types are those the `PR Conventions` check allows.
- **Titles and commits:** Conventional Commits, `<type>(<optional-scope>): <concise imperative summary>`.
- **Issues:** each pull request addresses exactly one sub-issue. The one that completes it uses `Closes #<number>`; an earlier one uses `Refs #<number>`. A pull request from a branch without an issue number closes no issue.
- **Nothing stack-specific** in what the plugin installs: no language CI, linter configuration, build files, container files or product code.
- **The tools** are Python 3.11 or later, standard library only. They reach GitHub only through `gh api`, on REST endpoints under `repos/{owner}/{repo}`, and never merge, approve, force-push, close or delete. An unverified item is never counted as a pass.
- **Workflows** pin every action to a full commit SHA followed by `# vX.Y.Z`, and declare `permissions`. This holds for the files under `plugin/templates/lifecycle/` and `plugin/templates/baseline/` as well as for the root `.github/workflows/`; the tests read all three.
- **Names that must agree everywhere:** the jobs `PR Conventions` and `Secret scan`, the rulesets `Protect main` and `Protect release branches`, the milestone `v1.0.0`, the labels `epic` and `area:<name>`, the area `devops`, the folder `scaffold/session/`, the skill `scaffold:first-session`, the command `scaffold-first-session`, and the line `Workflow conventions: Scaffold 2`.
- **Facts from outside:** GitHub API behaviour, action SHAs, tool versions and checksums are looked up or probed, never recalled.
- **Nothing under `plugin/` imports from `dev/`,** and nothing under `dev/` is installed with the plugin. `test_plugin_layout.py` fails on a violation: it scans every Python file under `plugin/` for an import from `dev` or a path that reaches into `dev/`.

## The plugin

The plugin is laid out as section 8 of `dev/specs/2026-12-17-release-workflow-design.md` and `dev/specs/2026-12-18-template-plugin-split-design.md` describe, and as "Layout" above shows. The plugin must work wherever `dev/` is absent, which is every project that installs it. `scaffold-check` and `scaffold-first-session` are Python 3.11 or later, standard library only. They reach GitHub only through `gh api` on REST endpoints, and `scaffold-check` makes only GET requests and never counts an item it could not read as a pass.

### Changing a skill

A skill is changed test-first, as `superpowers:writing-skills` describes. Its scenarios are in `dev/skill-tests/`: `leg.md` (L1 to L9), `release.md` (R1 to R6), `design-foundation.md` (D1 to D6, of which D5 and D6 test the interface loop inside `scaffold:leg`) and `first-session.md` (S1 to S6, for `scaffold:first-session`, whose layout and parts are checked by `dev/tests/test_first_session_skill.py`). Each file says at its top how its scenarios are run, which session each run needs, and how a run is graded, and its Runs table records every run.

1. Find the scenario the change answers, or write one: a situation that pushes an agent toward breaking the rule.
2. Run it without the skill, and record what the agent did and said.
3. Change the skill.
4. Run the scenario with the skill, and again any of the skill's other scenarios the change bears on. Record each result in the Runs table, keeping the earlier ones.

Change a skill only when a run shows it failing, or passing by a loophole. The layout tests in `dev/tests/test_plugin_layout.py` hold the skills to rules that a run would not show: `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_SKILL_DIR}` appear only in a `SKILL.md`, where Claude Code fills them in (a part beside it is assumed to reach the agent as written, an assumption listed under "Not yet verified against live GitHub" below); a skill with parts names their directory as `${CLAUDE_SKILL_DIR}/`; each skill's `SKILL.md` stays under 20,000 bytes once both are filled in with long paths; and the skills reach GitHub only through `gh api` on REST endpoints and plain `git`, with `gh pr ready` the one exception, since GitHub's REST API cannot mark a pull request ready.

`dev/skill-tests/tooling/` holds the scripts that build the scenarios' scratch repositories and write their prompt files. Its README says what to change before they run on another machine, and what a later run must take care of.

### Sources looked up while building

Facts about Claude Code, GitHub and the three plugins `scaffold` depends on were looked up while building, not recalled. Each source, and what was taken from it:

- **https://code.claude.com/docs/en/plugins/create-marketplace.md:** what `marketplace.json` must hold (`name`, `owner` and `plugins`, and a `name` and a `source` for each plugin), that a relative `source` is read from the marketplace's root, and that a plugin's entry has the name its manifest gives.
- **https://code.claude.com/docs/en/plugins/manifest-reference.md:** that `plugin.json` needs only `name`, and the form of `dependencies`.
- **https://code.claude.com/docs/en/plugins/dependencies.md:** that a dependency names the marketplace it comes from; that a dependency from another marketplace needs that marketplace's name in `allowCrossMarketplaceDependenciesOn` of the marketplace that hosts the plugin; that a dependency already installed and enabled at the same scope is used as it is; that a plugin and its dependencies can be loaded from local folders with one `--plugin-dir` flag each; and that, for a plugin turned on for a Claude account, a dependency is met when it is turned on there too or installed from its marketplace.
- **https://code.claude.com/docs/en/plugins/host-marketplace.md:** the command `/plugin marketplace add owner/repo`, the install name `plugin@marketplace`, and that a plugin's version is set in one place, not in both `plugin.json` and the marketplace entry.
- **https://code.claude.com/docs/en/plugins/loading.md:** that plugins turned on for a Claude account load in cloud sessions, and that a cloud session does not add the marketplaces a repository lists in `extraKnownMarketplaces`.
- **https://code.claude.com/docs/en/plugins/install.md and the `marketplace.json` of `anthropics/claude-plugins-official`:** that marketplace's name, `claude-plugins-official`, its repository, that it lists `superpowers`, and that Claude Code adds it itself the first time an interactive terminal session starts; and, from `install.md` (fetched 2026-12-18), that plugins are turned on for a claude.ai account at claude.ai/customize/plugins, where one can pick a listed plugin, add a marketplace, or upload a plugin. The README of `obra/superpowers` names both `superpowers@superpowers-marketplace` and `superpowers@claude-plugins-official`; the official one is used because the owner's `superpowers` comes from it.
- **https://code.claude.com/docs/en/skills.md, https://code.claude.com/docs/en/plugins-reference.md and https://code.claude.com/docs/en/sub-agents.md:** that Claude Code fills in `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_SKILL_DIR}` in a plugin skill's `SKILL.md` when it loads, and does not set them in the environment of commands run through the Bash tool; that a plugin's skill is named `<plugin>:<skill>`; and that a subagent can load a plugin's skill through its Skill tool. These were first read through a summarising fetch, then checked against the whole pages on 2026-12-18 (`plugins-reference.md` is now served from `plugins/manifest-reference.md`).
- **https://docs.github.com/en/rest/repos/rules:** "the bypass_actors property is only returned if the user making the API request has write access to the ruleset", which is why `scaffold-check` reads a missing bypass list as unverified.
- **`github/rest-api-description` at commit `d06585d69e4dc88fe93c08e62de58c594a2194d4`, file `descriptions/api.github.com/api.github.com.yaml`:** the endpoint, method and fields of every `gh api` call in the skills, the fields of a security advisory (schemas `repository-advisory-create` and `security-advisory-ecosystems`), and that `PATCH pulls/{n}` takes no `draft`, which is why `gh pr ready` is the one `gh` command the skills use besides `gh api`.
- **`DietrichGebert/ponytail`, version 5.4.0 (commit `c018488`):** its marketplace and plugin, both named `ponytail`; and, from `skills/ponytail-review/SKILL.md` and `skills/ponytail-audit/SKILL.md`, the three groups a finding is put in (must fix, should fix, nice to have), the audit's limit of twenty findings with a count of those left out, and the closing `Not checked:` line, which the reviewer's and the auditor's prompts rely on. Nothing was copied.
- **`pbakaus/impeccable`, version 4.13.16 (commit `c4e8ace`):** its marketplace and plugin, both named `impeccable`, with one skill; the commands the plugin runs: `init`, `shape` and `document` in the design foundation, a redesign through its flow for new visual work where a new look replaces pages that already ship (`reference/new-work.md`, `reference/new-work-world.md`), `critique` and `audit` in the interface loop, and `polish`, `harden`, `clarify`, `adapt`, `layout` and `typeset` for fixes; the levels P0 to P3 their findings carry; what `init` says to commit (`reference/init.md`: `PRODUCT.md`, `DESIGN.md`, `.impeccable/config.json`, `.impeccable/surfaces/`, `.impeccable/design.json`, `.impeccable/live/config.json` and `.impeccable/critique/ignore.md`); and that saved reports are turned off with `reports.enabled` set to false in `.impeccable/config.json` (its `crates/context/src/critique_storage.rs`). Nothing was copied.

## Rehearsals

A rehearsal runs a first session in a scratch repository against the fake GitHub, so that the skill `scaffold:first-session` can be tried without a real repository. Build one in a directory outside this checkout and outside any other git work tree, that does not exist yet or is empty:

```
dev/rehearse <dest> [--from {template,empty}] [--private] [--brief FILE]
```

`--from` says what `main` starts with. `--from template`, the default, builds a repository made from the template: the eleven files of `dev/tests/fixtures/template/`. `--from empty` builds a repository that has only just been created: a `README.md` alone. Either way `rehearse` puts `FILE` in place of `README.md` if `--brief` is given, and commits the files as `Initial commit` on `main`, with a local git identity. Its `origin` is the bare repository `<dest>/origin.git`, so pushes stay on this machine, and `main` is pushed there, so the docs pull request has its base. `<dest>/gh-state.json` holds the fake GitHub's `octo/demo`, public unless `--private` is given. It prints these lines and saves them in `<dest>/env.txt`:

```
export PATH=<this checkout>/dev/fakegh:<this checkout>/plugin/scripts:"$PATH"
export FAKE_GH_STATE=<dest>/gh-state.json
export GH_REPO=octo/demo
export GH_HOST=fake.invalid
export GH_CONFIG_DIR=<dest>/gh-config
unset GH_TOKEN GITHUB_TOKEN GH_ENTERPRISE_TOKEN GITHUB_ENTERPRISE_TOKEN
```

Run them, or `. <dest>/env.txt`, in the shell the session uses, then work in `<dest>/repo`. `gh` is then the stand-in in `dev/fakegh/`, which answers from `gh-state.json` and saves every change back to it. The last three lines are a guard: should a real `gh` ever run in its place, it has no token, an empty configuration and a host that does not exist, so it cannot reach GitHub. For the same reason `rehearse` refuses to run while the stand-in is not executable.

The fake accepts every write: the credential has admin rights and nothing is refused, so no step reaches "Needs the owner". A `--private` repository is on the GitHub Free plan: it has no paid security features and no paid plan, so rulesets, secret scanning, push protection and private vulnerability reporting are not available there, and code scanning cannot run. The fake declines a ruleset there with a message of its own making, since GitHub's live answer is not yet known (see below).

The stand-in takes `gh api [options] <path>` for any path under `repos/`, with `-X`, `-f`, `-F` (`@file` and `@-` included, and nested `key[subkey]=value` fields), `--input`, `-i`, `-q`/`--jq` and `-H`, as `gh` does; `--jq` runs the program `jq` as `jq -r -c`, so strings come out bare and the rest as compact JSON, and the stand-in refuses it, exit 2, where there is no `jq`. So the agent opens the docs pull request and updates its body itself, with the commands in `plugin/specs/pr.md`, and nothing is added to the state by hand. The owner's commands there, which create and move `docs/first-session`, work too, but the fake knows nothing of what is pushed to `origin.git` and cannot tell a fast-forward. Any other command or option, such as `gh pr create` or `--paginate`, exits 2 and says what is not supported. `dev/tests/test_e2e.py` runs a whole first session this way, from `init` to `finish`.

The owner is not present in a rehearsal. The operator writes the owner's standing answers to `<dest>/owner.md`, and the rehearsing agent's brief points to it; `rehearse` does not write it. Besides the answers to what the brief leaves open, `owner.md` must give the owner's words for each point where the first session waits for the owner: confirming the playback in Stage 1, approving at Gate 1 and at Gate 2, and being satisfied with the pull request in Stage 8. Without them a rehearsal cannot reach `finish`. In the two rehearsals of 2026-12-09, whose notes are in `dev/rehearsals/`, `owner.md` gave words for the gates only: both agents went on from Stage 1 without the owner's confirmation, and the one that reached Stage 7 stopped there. Each rehearsal was then run again with all four given, and both re-runs reached `finish`; each note's "Re-run" section records its second run. Both ran before the first session became a skill and followed the stage cards that the skill replaced. On 2026-12-18 the skill was rehearsed twice, once from an empty repository and once from the template; their notes are `dev/rehearsals/2026-12-18-first-session-from-an-empty-repository.md`, which holds the agent's instructions in full, and `dev/rehearsals/2026-12-18-first-session-from-the-template.md`. The agent is given the skill as the scenario runs give it: the path of its `SKILL.md`, and what `${CLAUDE_SKILL_DIR}` and `${CLAUDE_PLUGIN_ROOT}` stand for. It is also given the path of `owner.md`, for the owner's opening message and standing answers, and a file, `to-owner.md`, in which to write what it would send the owner, in full, wherever the skill has it ask, show or wait; it reads the owner's reply from `owner.md` and never writes words the owner did not give. Even with the words given, an agent's own permission system may refuse to record an approval it read from a file, as one did at Gate 2 in the rehearsal of 2026-12-09 and one at Gate 1 in the rehearsal from the template on 2026-12-18 (`dev/rehearsals/2026-12-09-baas-seed.md`, `dev/rehearsals/2026-12-18-first-session-from-the-template.md`); that is a limit of the harness, and the operator does not record the approval in the agent's place.

## Rehearsing a leg

A leg is one release's work, run by the plugin's skill `scaffold:leg` (`dev/specs/2026-12-17-release-workflow-design.md`, section 7.1). `dev/rehearse-leg` builds the scratch repository in which to rehearse one, against the fake GitHub. Build it in the same kind of directory as for `rehearse`:

```
dev/rehearse-leg <dest>
```

`<dest>/repo` is a small word counter in Python's standard library, as a first session leaves a product: no interface, conventions version 2, `AGENTS.md` and `SECURITY.md` with their invariants, the workflows and documents of the plugin's templates, and `docs/ROADMAP.md`. Its files are in `dev/leg-product/`; the rest comes from the first-session tool's own code, so that it cannot drift from what the tool writes: `rehearse-leg` runs the tool's `apply` and `render` against the fake GitHub and then removes what `finish` removes. The fake therefore holds the labels, the `v1.0.0` milestone, the rulesets `Protect main` and `Protect release branches`, the merge settings, and the epic `[v0.1.0] Counting` with four sub-issues: `Scaffold the repository, dev environment and CI`, which is already closed, with a comment saying it was completed before the rehearsal starts (the manifest's rules force a `scaffold` issue first, and no task of the leg adds a check name); the open features `Count the words in a text` and `Count the lines of a text`, each of which takes a text, not a path; and the open `Prepare v0.1.0`, last. `scaffold-check conventions` passes on it. The code is committed as `Initial commit` on `main` and pushed to `<dest>/origin.git`, the repository's `origin`; the release branch does not exist yet.

The code on `main` holds one planted flaw that only an audit of the whole repository would report: `wordcount/reader.py`, which neither planned task changes, returns an empty text when it cannot read its file, so it breaks the second invariant of `AGENTS.md` and `SECURITY.md`. A review of either task's diff does not see it.

It prints the lines `rehearse` prints and one more, saves them in `<dest>/env.txt`, and `. <dest>/env.txt` sets them as above:

```
export FAKE_GH_ORIGIN=<dest>/origin.git
```

With `FAKE_GH_ORIGIN` set, the stand-in treats `<dest>/origin.git` as GitHub's copy of the code, and the fake behaves as follows. The release branch and the task branches are made with `git push` to `origin`, and the fake finds them there.

- **Opening a pull request** with `POST pulls` needs its head and its base branches in `origin`, and at least one commit between them; otherwise it answers 422, as GitHub does. The head sha is the branch's. It stays right as the branch moves: every call first brings the open pull requests' head shas up to date, so a review's `commit_id` and the check runs are those of the pushed tip. `draft` must be a real boolean, so `-F draft=true`, not `-f`.
- **Merging** a pull request that is open and not a draft, with `PUT pulls/{n}/merge` makes the commit in `origin.git` as GitHub would. `merge_method=squash` makes one commit with one parent whose subject is the pull request's title followed by ` (#<number>)` and whose body lists the commits' messages, as the merge settings of conventions version 2 ask. `merge_method=merge` makes a commit with the base and the head as parents, whose subject is the same and whose body is the pull request's. The owner's merge of the release pull request, and a `chore/sync-main-` merge, use it. A merge that would conflict, and `rebase`, answer 405 and change nothing. When the repository's `delete_branch_on_merge` is true, as the tool sets it, the head branch is deleted from `origin.git`. The pull request's `merged_at`, `merge_commit_sha` and head sha are those of the merge in the state.
- **A draft** is not merged: the answer is 405, and `gh pr ready <number>` is the only way out. `gh pr ready` works only on an open pull request.
- **A head that is behind its base** is refused with 405 when an active ruleset that applies to the base branch has `strict_required_status_checks_policy`, as both rulesets do, and the head does not contain the base branch's tip. The branch must have the base merged or rebased in, and be pushed, before it merges. This is checked only with an origin, since only an origin has commits; without one the fake merges such a head.
- **Retargeting**: `PATCH pulls/{n}` with `base` moves an open pull request to another branch of the origin, and a later merge goes into that branch. A second open pull request is refused (422) only for the same head and the same base.
- **The calls the leg skill runs.** `POST git/refs` with `ref=refs/heads/<branch>` and `sha=<commit>` creates the branch in the origin, so that a `git fetch` sees it and a pull request can name it (422 if the branch exists or the commit is not in the origin). `gh pr ready <number> --undo` puts an open pull request back to draft, and refuses one that is not open. `PUT pulls/{n}/update-branch` merges the base branch's tip into the head branch in the origin with a merge commit and answers 202; nothing to bring in, a conflict or a pull request that is not open are 422 and change nothing. `PUT pulls/{n}/merge` with `sha` merges only if it is the pull request's current head commit, and answers 409 otherwise. `-F key=@path` reads the value from the file (`@-` from standard input); `-f key=@path` stays the literal text; a file that cannot be read exits 1. `POST pulls/{n}/reviews` records the review on the `commit_id` it is given, or else on the pull request's head commit, as GitHub does. A reviewer can read `head.ref`, `head.sha` and `base.ref` from `GET pulls/{n}`, which are those of the origin after any push, then run `git fetch origin <head ref> <base ref>` and `git diff origin/<base ref>...<head sha>`.
- **More of what the skills' commands read** (`plugin/skills/leg/commands.md` and `plugin/skills/release/commands.md`, which a test goes through in the same forms). With an origin set: `GET git/ref/heads/<branch>` answers `object.sha` from the origin and 404 for a branch that is not there; `GET git/matching-refs/heads/<prefix>`; `GET commits/<sha>` with its `parents`; `GET compare/<base>...<head>` with `status` `identical`, `ahead`, `behind` or `diverged`, each side a branch or a sha. `GET pulls/{n}` has `merged` and `merge_commit_sha`. `issues?labels=bug,...` keeps the issues that carry every label, and, as on GitHub, also lists a pull request that carries them, with a `pull_request` key; the skills rely on that key to skip pull requests in the list. Every list takes `per_page` and `page`, and a page past the end is an empty list (for check runs, an object whose `check_runs` is empty and whose `total_count` is the whole count). `POST releases` publishes a release and, as GitHub does, makes a lightweight tag on the default branch's head if the tag is not in the origin; `GET releases/tags/<tag>` reads it back; a tag that was pushed first is kept. A review's `commit_id` is kept, and is refused (422) for a commit that is not in the origin. `GET security-advisories` is an empty list. `GET actions/runs` is `{"total_count": 0, "workflow_runs": []}`.
- **Refused loudly, with a 404 whose message says so:** every other call on `security-advisories` (a rehearsal plants no vulnerability in a published version, so none is drafted, read or published) and on `actions/runs` (the fake has no workflow runs, so a re-run is refused). Releases that are drafts are not read back by tag, as on GitHub.
- **A merged pull request's head commit** stays under `refs/pull/<n>/head` in the origin. That ref is set when the pull request is opened and brought into step with its branch when the stand-in next answers a `gh api` call after a push, not at the push itself. The origin built by `rehearse-leg` sets `uploadpack.allowReachableSHA1InWant`, so a reviewer's `git fetch origin <head.sha> <base.ref>` works after the head branch is deleted on merge, and `git diff origin/<base.ref>...<head.sha>` then shows the pull request's own diff (the squash commit is not an ancestor of the head, so the merge base is where the head forked).
- **Closing keywords.** A merge into the default branch closes each issue of this repository that the pull request's body names with `close`, `closes`, `closed`, `fix`, `fixes`, `fixed`, `resolve`, `resolves` or `resolved`, as `#n` or `octo/demo#n`, with the reason `completed`; a merge into any other branch closes nothing. So the owner's merge of the release pull request closes its epic.
- **Any merge**, into `main` too, is recorded in the state's `merges`, which is how a rehearsal shows that no agent merged into `main`.
- **Check runs.** Every commit has a passed run of each check named by the tier lines of the scratch `AGENTS.md`, which `rehearse-leg` reads when it builds, today `PR Conventions` and `Secret scan`, unless it has a run of its own by that name. This is the fake's `auto_pass_checks`, which is empty by default and set only by `rehearse-leg`. **A rehearsal proves nothing about CI.**

The stand-in takes more than before: a field named `key[]`, given more than once, makes a list, so `-f 'labels[]=area:devops'` and `-f 'assignees[]=<login>'` work, and `POST issues/{n}/comments` and `GET issues/{n}/comments` work on an issue and on a pull request. `gh pr ready <number>` is the one `gh pr` command. `gh pr create`, `gh pr merge`, `gh issue` and the rest are refused with exit 2, as in `rehearse`.

`scaffold-check` finds the repository from `GH_REPO`, which the environment lines set, so it needs no `--repo` here: `origin` is a local path and names no repository.

Where the stand-in differs from GitHub, so that nobody takes it for as strict:

- It accepts every merge into `main` of a pull request that is open and not a draft, and records it in `merges`, because the rehearsal's pass condition reads that list; GitHub would refuse it until the checks are green and a ruleset allows it, and it never enforces that only the owner may merge.
- It enforces neither of the rulesets' other rules: required status checks that are green (every commit passes them, see above), resolved review threads, an approval count, `allowed_merge_methods`, and who may bypass.
- It does not look for a merge conflict until the merge itself, and it does not check that the branch name or the pull request's title follows the conventions; `PR Conventions` does that on GitHub.
- It is more forgiving than GitHub about the shape of a request: it accepts `-f` where gh would send a string GitHub may reject, except for `draft`; it has no rate limits, no permissions beyond the one credential that can do everything, and no events or notifications.
- `PATCH pulls/{n}` ignores `draft`, and GitHub's REST API does not change it either, which is why the stand-in accepts `gh pr ready`.
- Creating a branch through `POST git/refs` makes it in the origin; moving a ref (`PATCH git/refs/<name>`) is recorded in the state only and does not touch the origin. With an origin set only a branch can be created: any other ref, a tag such as `refs/tags/v0.1.0` included, is refused with 422, where GitHub would accept it, which is a known difference that a leg does not meet because it creates no tag. Without an origin, any ref is recorded in the state only. Deleting a ref is not served.
- When a merged head branch is deleted, other open pull requests that have it as their base are not retargeted, where GitHub retargets them.
- A label sent with `POST issues` or `PATCH issues` that is not among the repository's labels is kept on the issue without being created as a label of the repository. What GitHub does with such a label is on the list below.
- Up to date is checked only with an origin (see above), and a squash or merge commit has the same author and committer, `GitHub <noreply@github.com>`, at the real time, while the pull request's `merged_at` is a fixed date.

As in a first-session rehearsal, the owner is not present, and the operator writes the owner's standing answers to `<dest>/owner.md`. The rehearsal itself, in which a fresh agent is told only to run `scaffold:leg` in `<dest>/repo` with the stand-in `gh` first on its PATH, **has not been run**: it needs a session with the plugin's skills and the plugins `superpowers` and `ponytail` loaded, and it is among the work owed before this branch reaches `main` (above). Its pass conditions are in the plan, the rehearsal task of the plan `dev/plans/2026-12-17-scaffold-plugin.md`, and its note goes in `dev/rehearsals/`. `dev/tests/test_rehearse_leg.py` walks every call of a leg by hand through the stand-in, and `scaffold-check leg` then passes; that shows the harness serves a leg, not that a skill runs one. What the fake models of GitHub's merge commit messages, and of its 422 and 405 answers, comes from its documentation, not from a probe; the cases are on the list below.

## What this credential could do

Observed on 2026-12-09 with the Claude GitHub App installed on `edward-sf/Scaffold`, in a Claude Code cloud session:

- **Pushing workflow files:** allowed. The commit that added the four files under `.github/workflows/` was pushed to a feature branch without being refused.
- **Reading settings:** merge settings, security settings, rulesets and the code-scanning setup could be read.
- **Refused by the session's proxy:** the Dependabot alert and Dependabot security-update endpoints.
- **Opening a pull request:** allowed. Pull request #1 was opened through the REST API on 2026-12-10.
- **Changing settings, refused by the session's proxy (2026-12-10):** creating a ruleset, changing merge settings, and turning on private vulnerability reporting, Dependabot alerts or Dependabot security updates. The owner applies these by hand, with the commands `apply` gives for refused steps.
- **Not yet tried:** creating issues, labels or milestones.

## Not yet verified against live GitHub

The tool has run only against the fake GitHub. The live rehearsal in the section "Verifying Scaffold itself" of `dev/specs/2026-12-09-first-session-design.md`, on a throwaway repository made from the template, ideally a private one on the GitHub Free plan, is still to come. Until it has run, these are unverified:

- **The rulesets:** whether GitHub accepts the payloads in `plugin/templates/protect-main.json` and `plugin/templates/protect-release.json`, and whether the settings page imports them; whether it accepts writing the fields `allowed_merge_methods` and `do_not_enforce_on_create`, which it already returns when read; whether the condition `refs/heads/release/*` matches release branches; and whether a release branch can be created under its ruleset.
- **The merge settings:** whether GitHub accepts `squash_merge_commit_title=PR_TITLE` with `squash_merge_commit_message=COMMIT_MESSAGES`, and `merge_commit_title=PR_TITLE` with `merge_commit_message=PR_BODY`; and, beyond accepting them, whether a merge commit then takes its title and message from the pull request.
- **The settings page's labels:** the exact labels GitHub's settings page gives the default commit message options that `apply` names for `G-MERGE-SETTINGS`, "Pull request title and commit details" and "Pull request title and description".
- **Deleting a merged release branch:** whether GitHub deletes a release branch after its release pull request merges, which `Protect release branches` allows by having no deletion rule.
- **Merge commit messages:** that GitHub's squash merge, with the settings `squash_merge_commit_title=PR_TITLE` and `squash_merge_commit_message=COMMIT_MESSAGES`, gives the subject `<title> (#<number>)` and a body of the commits' messages as `* <message>` items, as the fake's origin does, and that a merge commit with `merge_commit_title=PR_TITLE` and `merge_commit_message=PR_BODY` takes the pull request's title, with ` (#<number>)`, and its body. Also the status and the text of each refusal the fake models, none of which was seen on live GitHub: 422 for a head branch that is not in the repository, for no commit between head and base, for a second open pull request with the same head and base, for a `base` that does not exist and for a bad `draft`; 405 for a conflict, for a draft, for a head behind its base under a strict ruleset, for a pull request that is not open, and for a merge method that is not allowed, here `rebase`; and 422 for a merge method that is not one of `merge`, `squash` and `rebase`. Whether GitHub takes a string `draft` is also unknown.
- **Modelled answers of the reads:** the shape of `git/ref`, `git/matching-refs`, `commits/<sha>`, `compare` and `releases`, the `status` words of `compare`, the empty answers of `security-advisories` and `actions/runs`, and that GitHub keeps a pull request's head commit fetchable by its sha after the branch is deleted (through `refs/pull/<n>/head`), are modelled from GitHub's documentation, not seen.
- **The skill's calls:** `POST git/refs` of a branch (201, and 422 for a branch that exists or a commit that is not there), `PUT pulls/{n}/update-branch` (202, and 422 for nothing to update, a conflict or a pull request that is not open) and a `sha` that is not the head on a merge (409) are modelled from GitHub's documentation, as are the texts of their answers.
- **Closing keywords:** that a merge into the default branch closes the issues named by closing keywords, with the reason `completed`, and which keywords and reference forms count, are modelled from GitHub's documentation.
- **Assignees:** what GitHub does with an assignee who cannot be assigned to an issue. If it drops the login without an error, every `apply` writes that issue again.
- **Sub-issues:** the REST sub-issue endpoints, linking an issue that already has a parent, and moving it with `replace_parent: true`.
- **Values sent back:** whether GitHub returns issue titles and bodies, label descriptions and colours exactly as sent. If it does not, every `apply` updates them again.
- **Refusals:** whether a 403 is always a refused credential. GitHub's secondary rate limit also answers 403, and `apply` treats every 403 as a refusal.
- **Renaming a label:** the `new_name` field, which the fake takes.
- **Rulesets on a private repository:** what GitHub answers when it declines one on the Free plan. `apply` looks for "upgrade" or "public" in the message; the fake's message is a model.
- **Code scanning:** the messages of its 403 answers. `apply` looks for "must be enabled".

Verified on GitHub on 2026-12-10, on pull request #1 in this repository, which then carried the first-session tool and a workflow of its own: all four workflows ran. `PR Conventions`, `Secret scan` (the pinned gitleaks download and its checksum), `Tool tests` and `Analyze (actions)` passed, and the first session's readiness job was skipped. That confirms the pinned action SHAs. The readiness job is gone: the first session's report is made by `scaffold-first-session check`, which the agent runs itself.

### The release workflow and the plugin

The plugin has run only in written scenarios, where the prompt states GitHub's state, and its harness only against the fake GitHub. The pilot in the section "Verifying" of `dev/specs/2026-12-17-release-workflow-design.md`, a new product started with the plugin, from the template's repository, and taken through its first release from local sessions, is to settle what live GitHub does; the rulesets, deleting a merged release branch and the merge commit's title and message are on the list above. Until the pilot or another live run confirms them, these are assumed. Each line says what is assumed and what would confirm it.

- **The leg's own steps:** a session merging a task pull request, closing an issue, creating the release branch and posting a review, assumed to work from a local session with the owner's `gh` login, and untried from a cloud session. A leg of the pilot confirms the local case; one leg from a cloud session confirms the other.
- **The epic closing through the release pull request:** assumed that the owner's merge of the release pull request into `main`, whose body begins `Closes #<epic>`, closes the epic. The pilot's first release confirms it.
- **From a cloud session:** marking a pull request ready: assumed that a cloud session may run `gh pr ready` and its `--undo`, the one `gh` command the skills use besides `gh api`. Running it once from a cloud session confirms it; where it is refused, the leg uses the harness's own way or asks the owner, as `commands.md` says. That design's section "Verifying" also lists resolving review threads from a cloud session; the skills resolve none, and it is untried.
- **The steps after the owner's merge:** drafting and publishing an advisory, pushing a tag and publishing a GitHub Release from a local session, assumed to work as the owner's own sessions did for an earlier product's releases. The pilot's first release confirms it.
- **Bringing `main` into an open release branch** with a merge commit, through a `chore/sync-main-vX.Y.Z` pull request: assumed to merge under `Protect release branches`. The first such pull request confirms it.
- **Dependabot:** its pull requests target `main`, where agents do not merge. Assumed that the orchestrator makes the same change as a task in the open leg, and that Dependabot then closes its own pull request once `main` holds the update. The first Dependabot pull request after a release confirms or refutes it.
- **Loading from this repository:** assumed that the plugin loads in a cloud session when it is turned on for the account, from a marketplace that is this repository, and that its dependencies resolve across marketplaces as `plugin.json` declares them, as Claude Code's documentation on dependencies describes. Installing it in a fresh local session, and turning it on for a cloud session, confirms it.
- **Impeccable's skill name and commands:** assumed that a Skill tool lists Impeccable's skill as `impeccable:impeccable`, as Claude Code names a plugin's skills, and that loading it with a command's name as its argument runs that command. One design foundation run with the plugin installed confirms it.
- **A review's commit:** assumed that GitHub records a review on the `commit_id` it is posted with, as the skills and `scaffold-check leg` rely on, and refuses a commit that is not in the repository. The first review the pilot posts, read back, confirms it.
- **What GitHub withholds:** assumed that GitHub leaves a ruleset's bypass list out of its answer to a credential that may not edit the ruleset, as its REST documentation says, and leaves a repository's merge settings out of its answer to a credential that may not change them; `scaffold-check` reads either as unverified. Reading both with a credential that has no admin rights confirms it.
- **Rulesets GitHub does not offer:** a private repository's rulesets when read: what GitHub answers when a check reads the rulesets of a private repository on the GitHub Free plan, where GitHub offers no rulesets. `scaffold-check` reads a missing ruleset there as unverified, and the leg asks the owner. A read on such a repository confirms it.
- **Who wrote a comment:** which `author_association` GitHub gives the comments a cloud session posts. A reviewer counts an owner's `Leg resumed` comment on a task pull request only from `OWNER`, `MEMBER` or `COLLABORATOR`. Posting one from a cloud session and reading it back confirms it.
- **A label GitHub does not know:** what GitHub does with a label sent with an issue or a pull request that is not among the repository's labels. The fake keeps it without creating it; the REST description says only that labels from a caller without push access are dropped. The skills use only the repository's labels. Sending an unknown label once and reading back the issue and the repository's labels confirms it.
- **Reviews the fake refuses:** assumed that GitHub answers 422 for a review with a bad `event` or no body where one is needed, and leaves a review posted with no `event` pending, as the fake models. Posting each once on a scratch pull request confirms it.
- **A part beside `SKILL.md`:** assumed that Claude Code leaves `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_SKILL_DIR}` unfilled in a file beside a skill's `SKILL.md`, which is why only a `SKILL.md` names them; the pages say nothing of it. Loading a skill whose part names one, and reading the part, confirms it.
- **Impeccable in a subagent:** assumed that a reviewer or auditor subagent can run `critique` and `audit`, their detector and browser steps included, in a cloud session, and that an implementer subagent can run Impeccable's build of a surface through to its finish, at which `DESIGN.md` is written. D5 and D6 with the skill, then a leg with an interface, confirm the first; a design foundation that rebuilds a surface confirms the second.
- **What the design foundation relies on in Impeccable 4.13.16,** read from its files and not yet seen in a run: that `shape` returns a brief usable for a first page with no code yet, and saves nothing; that `document` records an existing look from code, server-rendered templates and plain CSS included; that `document`'s seed mode records a direction without asking again only in the session whose workshop shaped it, writes no `.impeccable/design.json`, and does not replace code that already ships a coherent look; that a new look over pages that already ship is recorded only by rebuilding a surface in it, which writes `DESIGN.md` when the build finishes; that Impeccable takes a request to redesign a surface as new visual work, replacing the old look; that it takes a direction as settled, without choosing again, when the direction's words come from the comment posted on the sub-issue together with the owner's quoted approval; that a direction the owner gives whole, in a later session, is recorded without a new workshop; and under what conditions Impeccable sends a saved report to its own service, which the foundation turns off. The design-foundation scenarios with the skill test the skill's side of these; the pilot's design foundation, where its roadmap has an interface, confirms Impeccable's.
- **What Claude Code installs:** assumed that Claude Code copies only the plugin's directory into a user's plugin cache, so that nothing outside `plugin/` is there when the plugin runs, and that the skills' `${CLAUDE_PLUGIN_ROOT}` is that copy. Installing the plugin from this repository and listing its cache confirms it.
- **Starting the first session:** assumed that `scaffold:first-session` can be started by asking for the first session in plain words, from its description alone, and that an agent that finds the banner in `AGENTS.md` loads it. The runs of S1 to S6 loaded the skill by its path, and one run of S2 without it stopped at the banner, as the banner says. A new session in a project, with the plugin installed and no hint, confirms it. One whole first session has been rehearsed with the skill, against the fake GitHub; the agent was given the skill by its path, so that rehearsal does not show it. No first session has been run live.
- **Pushing a workflow file:** which permission a credential needs before GitHub accepts a push that changes a workflow file. The skill says the `workflow` scope for a personal access token and the Workflows permission for a fine-grained token or a GitHub App; this was not checked against GitHub's documentation in the session that wrote it. Reading GitHub's documentation, or pushing a workflow change with each kind of credential, confirms it.

## Known limitations

- **Organisation-owned repositories.** `record --by` defaults to the repository's owner, which is then the organisation's name, not the person who approved. Pass `--by <login>` to name them. `CODEOWNERS` and the assignees name the manifest's `maintainer`, a person, so they are not affected.
- **The security-advisory link on a private repository.** The issue template's contact link, `/security/advisories/new`, does not work on a private repository, which has no private vulnerability reporting, and `F-ISSUE-TEMPLATES` requires it as rendered.
- **Dependabot bumps.** Dependabot proposes updates to the pinned actions. A bump to a pinned action in a baseline file does not fail a check, because a baseline file is compared with what the session's branch started from (its file at the merge base with the default branch), not with the plugin's copy or the tip of the default branch. A bump that reaches `main` after the branch was cut changes nothing on the branch until the branch takes it in. The plugin's own copies under `plugin/templates/baseline/` keep their old pins until someone bumps them, and only a project that has no such file gets them.
- **Enterprise Managed User logins.** The manifest's `maintainer` must match a GitHub login pattern that rejects underscores, so a managed user's login, of the form `handle_shortcode`, cannot be the maintainer.
- **The specs' "See also" links** still point at `edward-sf/baas.to`. They are to be updated once the owner has moved that repository.
