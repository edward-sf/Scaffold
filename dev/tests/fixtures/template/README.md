<!-- scaffold:template-readme -->
# Scaffold

Scaffold is a GitHub template repository for starting a software project from a clear, well-founded direction. In a repository made from it, an AI coding agent runs a first session that turns your brief idea into a researched stack decision, a roadmap to `v1.0.0` and the project's documents, carried by one docs pull request for you to review and merge, and that sets up the repository on GitHub before opening the pull request, with issues mirroring the roadmap, branch protection and security scanning.

> **Status:** rehearsed against a fake GitHub, and not yet run against live GitHub. The `scaffold` plugin, which runs the work after the first session, is written but not yet proven: most of the scenarios of its release-leg and design-foundation skills are still to be run with the plugins those skills depend on, it has not yet been installed from the template's own repository, and it has not yet run a release from start to finish.

## Use it

1. Create a repository from this template: **Use this template → Create a new repository**.
2. Optionally, replace this README with a short brief: what you want to build, for whom, and anything you have already decided. A few lines are enough.
3. Open an agent session in the new repository and state your idea, such as "I want to make a habit tracking app", or say "run the first session".

The agent finds its instructions through `AGENTS.md`. It asks only what your brief leaves open, then waits for you at four points: to confirm its playback of your brief, to approve the direction (Gate 1), to approve the roadmap (Gate 2), and, at the end, until you say you are satisfied with the pull request, before it removes Scaffold's own files and hands the pull request to you to merge. Approving the roadmap (Gate 2) is what authorises the agent to create the issues and change the repository's settings, and issues cannot be deleted through the API, so any made from a roadmap you later change stay for you to close. The agent hands you any step its credential is refused, with the command to run or the settings page to visit.

## What the first session delivers

The full list, with how each item is checked, is in [`scaffold/DELIVERABLES.md`](scaffold/DELIVERABLES.md). In short:

- a product specification, `docs/PRODUCT.md`;
- a stack decision, `docs/adr/0001-<slug>.md`, made by comparing your idea with real projects in its domain;
- a roadmap, `docs/ROADMAP.md`, with a `v1.0.0` milestone, one epic per phase and sub-issues on GitHub, assigned to the maintainer, starting with the code scaffold and ending each phase with its release preparation;
- a product README, `AGENTS.md` with its Claude Code and Copilot entry points, `CONTRIBUTING.md`, `SECURITY.md`, a license, and issue and pull request templates;
- workflows that check pull request conventions, scan for secrets and run CodeQL, and Dependabot for GitHub Actions;
- the `Protect main` and `Protect release branches` rulesets; merge settings that squash with the pull request title and commit messages, make merge commits with the pull request title and body, allow no rebase merging and delete merged branches; and GitHub's security features, wherever GitHub offers them to the repository;
- one docs pull request carrying the files above, opened after the GitHub setup, with a readiness report that covers both.

The session ends by removing Scaffold's own files, so none of them are in `main`'s files after you merge; the session's commits, which added and then removed them, stay in its history.

## Requirements

- An AI coding agent that can run commands in the repository, and open web pages for the research.
- The GitHub CLI, `gh`, signed in with write access to the repository. The repository's default branch is `main` and its issues are turned on; the agent checks both first.
- Python 3.11 or later, for the setup tool, which uses only the standard library.
- A public repository, for every protection. On the GitHub Free plan, GitHub offers rulesets, secret scanning with push protection, and code scanning only to public repositories, and it offers private vulnerability reporting only to public repositories on any plan. In a private repository, the first session records each feature GitHub declines as not available, and `SECURITY.md` states each gap and what covers it.

## What it will not do

- Write product code, build files or language CI. They come with the first sub-issue of `v0.1.0`, once the stack is decided.
- Merge or approve the pull request. You review it and merge it, with a merge commit.

## After the first session

Feature work follows the conventions the first session installed. Each phase of the roadmap is built on a release branch, `release/vX.Y.Z`, cut from `main`. Each sub-issue's task pull request targets that branch, and the phase reaches `main` in one release pull request, which you merge with a merge commit. Agents never merge into `main`.

The loops that run this work, building a release, auditing it and finishing it after your merge, are the `scaffold` plugin's. Repositories made from the template do not carry the plugin; the first session removes its files. You get it from the template's own repository, `edward-sf/Scaffold`, which serves it as a plugin marketplace as well as being a template.

## The `scaffold` plugin

It works in a repository whose `AGENTS.md` holds the line `Workflow conventions: Scaffold 2`, as every repository made from this template does once its first session is done. Its skills:

- `scaffold:leg` runs one leg of a release: it cuts the release branch, has each sub-issue built as a task pull request, reviewed by a fresh agent and merged into the release branch, audits the whole release until an audit round is clean, and marks the release pull request ready for you to merge.
- `scaffold:release` runs the steps after you merge a release pull request: the tag, the security advisories, the GitHub Release, and bringing `main` into another open release branch, each only once you approve it. It also makes a release candidate when you ask for one.
- `scaffold:design-foundation` lays the design foundation of a product with a user interface, once: it shapes the visual direction with Impeccable, has you approve it in your own words, and records it in `DESIGN.md`. From then on, the interface loop of `scaffold:leg` also checks, with Impeccable, the pages each task and each release changes.

Its script, `scaffold-check`, reads the repository and GitHub and reports whether the repository follows the conventions and whether a leg is ready for its release pull request to be marked ready. It needs Python 3.11 or later and the GitHub CLI, `gh`.

`scaffold:adopt`, which will bring a repository made from an earlier template to conventions version 2, is still to come.

The plugin depends on three other plugins: `superpowers`, `ponytail` and `impeccable`. A skill that needs one that is missing stops and tells you which plugin to install and turn on. [`plugin/README.md`](plugin/README.md) says which marketplace each comes from.

**For local sessions,** add `edward-sf/Scaffold` as a marketplace and install the plugin, in a Claude Code session:

```
/plugin marketplace add edward-sf/Scaffold
/plugin install scaffold@scaffold
```

Claude Code installs the three dependencies with it. Then run `/reload-plugins`, or start a new session.

**For cloud sessions,** turn on `scaffold`, `superpowers`, `ponytail` and `impeccable` for your Claude account, at claude.ai/customize/plugins; add the marketplace of any of them that is not listed there, `edward-sf/Scaffold` for `scaffold`. Cloud sessions load only the plugins turned on for your account: a setting in the repository does not install a plugin there.

## Working on Scaffold itself

Read [`scaffold/dev/README.md`](scaffold/dev/README.md). The `scaffold/dev/`, `plugin/` and `.claude-plugin/` directories are removed at the start of every first session.
