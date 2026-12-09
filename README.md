<!-- scaffold:template-readme -->
# Scaffold

Scaffold is a GitHub template repository for starting a software project from a clear, well-founded direction. In a repository made from it, an AI coding agent runs a first session that turns your brief idea into a researched stack decision, a roadmap to `v1.0.0` and the project's documents, carried by one docs pull request for you to review and merge, and that sets up the repository on GitHub before opening it, with issues mirroring the roadmap, branch protection and security scanning.

## Use it

1. Create a repository from this template: **Use this template → Create a new repository**.
2. Optionally, replace this README with a short brief: what you want to build, for whom, and anything you have already decided. A few lines are enough.
3. Open an agent session in the new repository and state your idea, such as "I want to make a habit tracking app", or say "run the first session".

The agent finds its instructions through `AGENTS.md`. It asks only what your brief leaves open and stops twice for your approval: first of the direction, then of the roadmap. Approving the roadmap (Gate 2) is what authorises the agent to create the issues and change the repository's settings, and issues cannot be deleted through the API, so any made from a roadmap you later change stay for you to close. The agent hands you any step its credential is refused, with the command to run or the settings page to visit.

## What the first session delivers

The full list, with how each item is checked, is in [`scaffold/DELIVERABLES.md`](scaffold/DELIVERABLES.md). In short:

- a product specification, `docs/PRODUCT.md`;
- a stack decision, `docs/adr/0001-<slug>.md`, made by comparing your idea with real projects in its domain;
- a roadmap, `docs/ROADMAP.md`, with a `v1.0.0` milestone, one epic per phase and sub-issues on GitHub, starting with the code scaffold;
- a product README, `AGENTS.md` with its Claude Code and Copilot entry points, `CONTRIBUTING.md`, `SECURITY.md`, a license, and issue and pull request templates;
- workflows that check pull request conventions, scan for secrets and run CodeQL, and Dependabot for GitHub Actions;
- a `Protect main` ruleset; merge settings that squash with the pull request title, allow no merge commits and delete merged branches; and GitHub's security features, wherever GitHub offers them to the repository;
- one docs pull request carrying the files above, opened after the GitHub setup, with a readiness report that covers both.

The session ends by removing Scaffold's own files, so none of them reach `main` when you merge.

## Requirements

- An AI coding agent that can run commands in the repository, and open web pages for the research.
- The GitHub CLI, `gh`, signed in with write access to the repository. The repository's default branch is `main` and its issues are turned on; the agent checks both first.
- Python 3.11 or later, for the setup tool, which uses only the standard library.

## What it will not do

- Write product code, build files or language CI. They come with the first sub-issue of `v0.1.0`, once the stack is decided.
- Merge or approve the pull request. You review it and merge it.

## Working on Scaffold itself

Read [`scaffold/dev/README.md`](scaffold/dev/README.md). The `scaffold/dev/` directory is removed at the start of every first session.
