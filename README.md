# Scaffold

Scaffold is a Claude Code plugin, `scaffold`, for starting a software project from a clear, well-founded direction and then running its releases. Its first session turns your brief idea into a researched stack decision, a roadmap to `v1.0.0` and the project's documents, carried by one docs pull request for you to review and merge, and it sets up the repository on GitHub before opening that pull request, with issues mirroring the roadmap, branch protection and security scanning. Its other skills run each release after that, and lay the design foundation of a product with a user interface.

> **Status:** the plugin is written but not yet proven. The skill `scaffold:first-session` has been run on six separate scenarios, and one whole first session was run with it against a fake GitHub in a rehearsal, from a new private repository that held only a README. A second rehearsal, from the template, stopped at Gate 1, because the rehearsing session's permission system refused to record the stand-in owner's approval. Neither rehearsal has run against live GitHub. Most of the scenarios of the release-leg and design-foundation skills are still to be run with the plugins those skills depend on. The plugin has not yet been installed from this repository, and it has not yet run a release from start to finish. Until the branch that adds it is merged, it is run from a clone, as "Install" below describes. [`dev/README.md`](dev/README.md) lists what is still owed.

## What it offers

The plugin has four skills. The first session sets up a new project's repository and writes the line `Workflow conventions: Scaffold 2` into its `AGENTS.md`; the other three skills, for releases and the design foundation, work only in a repository whose `AGENTS.md` holds that line.

- `scaffold:first-session`: set up a new project's repository, in nine stages, from the owner's brief idea to a reviewed docs pull request and a configured GitHub repository.
- `scaffold:leg`: start, resume or carry on one leg of a release, from cutting the release branch to a release pull request marked ready for the owner to merge. It has each sub-issue built as a task pull request, reviewed by a fresh agent and merged into the release branch, and audits the whole release until an audit round is clean.
- `scaffold:release`: after the owner has merged a release pull request, tag the release, publish its security advisories and its GitHub Release, and bring `main` into another open release branch, each on the owner's approval; also a release candidate, when the owner asks for one.
- `scaffold:design-foundation`: once per product with a user interface, lay its design foundation with Impeccable: derive `PRODUCT.md`, shape the visual direction, have the owner approve it in their own words, and record it in `DESIGN.md`, which turns on the interface loop in `scaffold:leg`.

`scaffold:adopt`, a skill to bring an existing project to these conventions, is no longer planned as a separate skill. That work is a later stage, built on the first session's machinery.

You start the first session by asking an agent for it, for example "I want to make a habit tracking app" or "run the first session", in a new project's repository. The agent asks only what your brief leaves open, then waits for you at four points: to confirm its playback of your brief, to approve the direction (Gate 1), to approve the roadmap (Gate 2), and, at the end, until you say you are satisfied with the pull request, before it removes the first session's own state and hands the pull request to you to merge. Approving the roadmap (Gate 2) is what authorises the agent to create the issues and change the repository's settings, and issues cannot be deleted through the API, so any made from a roadmap you later change stay for you to close. The agent hands you any step its credential is refused for, with the command to run or the settings page to visit.

## What the first session delivers

The full list, with how each item is checked, is in [`plugin/specs/DELIVERABLES.md`](plugin/specs/DELIVERABLES.md). In short:

- a product specification, `docs/PRODUCT.md`;
- a stack decision, `docs/adr/0001-<slug>.md`, made by comparing your idea with real projects in its domain;
- a roadmap, `docs/ROADMAP.md`, with a `v1.0.0` milestone, one epic per phase and sub-issues on GitHub, assigned to the maintainer, starting with the code scaffold and ending each phase with its release preparation;
- a product README, `AGENTS.md` with its Claude Code and Copilot entry points, `CONTRIBUTING.md`, `SECURITY.md`, a license, and issue and pull request templates;
- workflows that check pull request conventions, scan for secrets and run CodeQL, and Dependabot for GitHub Actions;
- the `Protect main` and `Protect release branches` rulesets; merge settings that squash with the pull request title and commit messages, make merge commits with the pull request title and body, allow no rebase merging and delete merged branches; and GitHub's security features, wherever GitHub offers them to the repository;
- one docs pull request carrying the files above, opened after the GitHub setup, with a readiness report that covers both.

The session ends with one commit that removes its own working state, the folder `scaffold/session/` and the banner at the top of `AGENTS.md`. Of the baseline files (the check and settings files every project keeps) that were already on `main`, it adds lines for the chosen stack to the three hygiene files, `.editorconfig`, `.gitattributes` and `.gitignore`; it removes `.github/workflows/codeql.yml` only where GitHub has answered that code scanning is not available to the repository; and it leaves the others as it found them. It replaces the pull request conventions workflow, `.github/workflows/pr-conventions.yml`, with the plugin's copy; it writes `.github/CODEOWNERS` and the issue templates `config.yml` and `bug_report.yml` from the plugin's templates, and writes `CONTRIBUTING.md`, `SECURITY.md` and the pull request template where they are missing or still as the branch found them. For each of these files that the repository already had, it tells you so and says where the earlier text is. It deletes nothing else.

## What the first session needs

- An AI coding agent that can run commands in the repository, and open web pages for the research.
- The GitHub CLI, `gh`, signed in with write access to the repository. The repository's default branch is `main`, its issues are turned on, and it holds at least one commit, made by the owner; the tool checks each of these first. It also refuses a repository that already holds a project, since bringing an existing project to the conventions is not part of the first session.
- Python 3.11 or later, for the tools, which use only the standard library.
- A public repository, for every protection. On the GitHub Free plan, GitHub offers rulesets, secret scanning with push protection, and code scanning only to public repositories, and it offers private vulnerability reporting only to public repositories on any plan. In a private repository, the first session records each feature GitHub declines as not available, and `SECURITY.md` states each gap and what covers it.

It will not write product code, build files or language CI; they come with the first sub-issue of `v0.1.0`, once the stack is decided. It will not merge or approve the pull request: you review it and merge it, with a merge commit.

## After the first session

Feature work follows the conventions the first session installed. Each phase of the roadmap is built on a release branch, `release/vX.Y.Z`, cut from `main`. Each sub-issue's task pull request targets that branch, and the phase reaches `main` in one release pull request, which you merge with a merge commit. Agents never merge into `main`. `scaffold:leg` runs the building and the audit, and `scaffold:release` the steps after your merge.

## The script `scaffold-check`

`scaffold-check` has two subcommands. `scaffold-check conventions` reads the repository and GitHub and reports each item as PASS, FAIL, UNVERIFIED or NOT AVAILABLE: the version line in `AGENTS.md`, the two tier lines, the PR conventions workflow and the secret scan, the two rulesets and the merge settings. An item it could not read is UNVERIFIED, never PASS, and the script exits 1 unless every item is PASS or NOT AVAILABLE. `scaffold-check leg --release vX.Y.Z` reports whether a release leg is ready for its release pull request to be marked ready. It prints seven items, in this order:

- `L-RELEASE-PR`: the open pull request from `release/vX.Y.Z` is a draft, has an assignee, a label and a milestone, and its body begins with `Closes #<epic>`.
- `L-TASK-METADATA`: each pull request merged into `release/vX.Y.Z` has an assignee, a label and a milestone, and at least one has merged.
- `L-TASK-REVIEWS`: the last scaffold review on each of those pull requests leaves nothing to fix now, and was made on the pull request's head commit. A pull request that only brings `main` in (head branch `chore/sync-main-...`) needs none.
- `L-ISSUES-CLOSED`: every issue those pull requests close is closed, and the epic has no open sub-issue.
- `L-ISSUE-METADATA`: the epic and each of its sub-issues have an assignee, an `area:` label and a milestone.
- `L-AUDIT`: the last audit round in the release record is clean and ran on the head commit.
- `L-RELEASE-TIER`: each check the release tier names has completed with `success` on the head commit.

Both subcommands take `--repo OWNER/NAME` (default: the environment variable `GH_REPO`, as `OWNER/NAME` or `HOST/OWNER/NAME`, if it is set, otherwise the `origin` remote of `--root`), `--root PATH` and `--format text|markdown`; `leg` also takes `--release`. Both exit the same way. Run them from the repository's root; if one says it cannot tell the repository, pass `--repo OWNER/NAME`. The script needs Python 3.11 or later, and uses only its standard library. It reads GitHub only through `gh api` on REST endpoints, with GET requests, so `gh` must be installed and signed in; it changes nothing.

The first session has its own tool, `scaffold-first-session`, which the skill `scaffold:first-session` runs: `init`, `plan`, `apply`, `render`, `check`, `record` and `finish`. `scaffold-first-session --help` lists them.

Both scripts are in the plugin's `scripts/` directory: in a clone of this repository, `plugin/scripts/scaffold-check` and `plugin/scripts/scaffold-first-session`. Neither is on your `PATH`, so a command such as `scaffold-first-session apply`, which the agent may hand you, does not run as typed. You run it in one of two ways: in your own Claude Code session with the `scaffold` plugin, by asking it to run that command of the first-session tool; or from a clone of this repository, as `<clone>/plugin/scripts/scaffold-first-session <command>`, run inside the project's checkout.

## Other plugins it needs

- `superpowers`: taken from the marketplace `claude-plugins-official` (`anthropics/claude-plugins-official`). Claude Code adds that marketplace itself the first time you start an interactive terminal session.
- `ponytail`: taken from the marketplace `ponytail` (`DietrichGebert/ponytail`).
- `impeccable`: taken from the marketplace `impeccable` (`pbakaus/impeccable`).

Claude Code installs them with this plugin. The `scaffold` marketplace lists those three marketplaces as allowed, so the install does not stop to ask. A dependency you have already installed and enabled at the same scope is used as it is. A skill that needs one that is missing stops and tells you which plugin to install and turn on.

## Install

**For local sessions,** run these in a Claude Code session. The `/plugin marketplace add edward-sf/Scaffold` and `/plugin install scaffold@scaffold` commands work only once the branch that adds the plugin is merged to `main`; until then the clone route below is the one that works.

```
/plugin marketplace add edward-sf/Scaffold
/plugin install scaffold@scaffold
```

Then run `/reload-plugins`, or start a new session.

**To try the plugin from a clone** of this repository without installing it, start Claude Code in the project's repository, not in the clone, and give it the path of the clone's `plugin/` directory: `claude --plugin-dir <clone>/plugin`. Until the branch that adds the plugin is merged, this is how to run it on a project. The plugin loads only if its three dependencies are installed and enabled, or are also passed with their own `--plugin-dir` flag.

**For cloud sessions,** the plugins turned on for your Claude account are loaded. Loading the plugin in a cloud session works only once the branch that adds the plugin is merged to `main`; until then a cloud session cannot load it, and the clone route above is for a local session. Turn on `scaffold`, `superpowers`, `ponytail` and `impeccable` there, at claude.ai/customize/plugins; add the marketplace of any of them that is not listed there, `edward-sf/Scaffold` for `scaffold`. A dependency counts as met when it is also turned on for your account, or installed from its marketplace. Cloud sessions do not add the marketplaces a repository lists in `extraKnownMarketplaces`, so a repository setting does not install the plugin there.

## The template

A separate repository, [`edward-sf/scaffold-template`](https://github.com/edward-sf/scaffold-template), holds the files every project keeps: the baseline checks and settings that are the same in every project. A project may be started from it or from a new repository that holds only a README, and `scaffold:first-session` installs whatever is missing. The template does not need the plugin, and the plugin does not need the template.

## Working on the plugin

Read [`dev/README.md`](dev/README.md). Everything the plugin installs is under `plugin/`; everything else, the tests, the scenarios, the designs and the rehearsal tools, is under `dev/` and is never installed.
