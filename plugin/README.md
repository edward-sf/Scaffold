# scaffold plugin

A Claude Code plugin for repositories made from the Scaffold template. It carries the skills that run a release and set the design foundation, and a script, `scaffold-check`, that checks a repository and a release against GitHub.

It works with workflow conventions version 2: the repository's `AGENTS.md` holds the line `Workflow conventions: Scaffold 2`.

It is written but not yet proven: most of the scenarios of its release-leg and design-foundation skills are still to be run with the plugins those skills depend on, it has not yet been installed from the Scaffold repository, and it has not yet run a release from start to finish. The Scaffold repository's `scaffold/dev/README.md` lists what is still owed.

## The script

`scaffold-check` has two subcommands. `scaffold-check conventions` reads the repository and GitHub and reports each item as PASS, FAIL, UNVERIFIED or NOT AVAILABLE: the version line in `AGENTS.md`, the two tier lines, the PR conventions workflow and the secret scan, the two rulesets and the merge settings. An item it could not read is UNVERIFIED, never PASS, and the script exits 1 unless every item is PASS or NOT AVAILABLE. `scaffold-check leg --release vX.Y.Z` reports whether a release leg is ready for its release pull request to be marked ready. It prints seven items, in this order:

- `L-RELEASE-PR`: the open pull request from `release/vX.Y.Z` is a draft, has an assignee, a label and a milestone, and its body begins with `Closes #<epic>`.
- `L-TASK-METADATA`: each pull request merged into `release/vX.Y.Z` has an assignee, a label and a milestone, and at least one has merged.
- `L-TASK-REVIEWS`: the last scaffold review on each of those pull requests leaves nothing to fix now, and was made on the pull request's head commit. A pull request that only brings `main` in (head branch `chore/sync-main-...`) needs none.
- `L-ISSUES-CLOSED`: every issue those pull requests close is closed, and the epic has no open sub-issue.
- `L-ISSUE-METADATA`: the epic and each of its sub-issues have an assignee, an `area:` label and a milestone.
- `L-AUDIT`: the last audit round in the release record is clean and ran on the head commit.
- `L-RELEASE-TIER`: each check the release tier names has completed with `success` on the head commit.

Both subcommands take `--repo OWNER/NAME` (default: the environment variable `GH_REPO`, as `OWNER/NAME` or `HOST/OWNER/NAME`, if it is set, otherwise the `origin` remote of `--root`), `--root PATH` and `--format text|markdown`; `leg` also takes `--release`. Both exit the same way. Run them from the repository's root; if one says it cannot tell the repository, pass `--repo OWNER/NAME`. The script needs Python 3.11 or later, and uses only its standard library. It reads GitHub only through `gh api` on REST endpoints, with GET requests, so `gh` must be installed and signed in; it changes nothing.

## Skills

- `scaffold:leg`: start, resume or carry on one leg of a release, from cutting the release branch to a release pull request marked ready for the owner to merge.
- `scaffold:release`: after the owner has merged a release pull request, tag the release, publish its security advisories and its GitHub Release, and bring `main` into another open release branch, each on the owner's approval; also a release candidate, when the owner asks for one.
- `scaffold:design-foundation`: once per product with a user interface, lay its design foundation with Impeccable: derive `PRODUCT.md`, shape the visual direction, have the owner approve it in their own words, and record it in `DESIGN.md`, which turns on the interface loop in `scaffold:leg`.

`scaffold:adopt`, which will bring a repository made from an earlier template to conventions version 2, is still to come.

## Other plugins it needs

- `superpowers`: taken from the marketplace `claude-plugins-official` (`anthropics/claude-plugins-official`). Claude Code adds that marketplace itself the first time you start an interactive terminal session.
- `ponytail`: taken from the marketplace `ponytail` (`DietrichGebert/ponytail`).
- `impeccable`: taken from the marketplace `impeccable` (`pbakaus/impeccable`).

Claude Code installs them with this plugin. The `scaffold` marketplace lists those three marketplaces as allowed, so the install does not stop to ask. A dependency you have already installed and enabled at the same scope is used as it is.

## Install for local sessions

In a Claude Code session:

```
/plugin marketplace add edward-sf/Scaffold
/plugin install scaffold@scaffold
```

Then run `/reload-plugins`, or start a new session.

To try the plugin from a clone of the Scaffold repository without installing it, start Claude Code there with `claude --plugin-dir ./plugin`. The plugin loads only if its three dependencies are installed and enabled, or are also passed with their own `--plugin-dir` flag.

## Turn on for cloud sessions

Cloud sessions load the plugins turned on for your Claude account. Turn on `scaffold`, `superpowers`, `ponytail` and `impeccable` there, at claude.ai/customize/plugins; add the marketplace of any of them that is not listed there, `edward-sf/Scaffold` for `scaffold`. A dependency counts as met when it is also turned on for your account, or installed from its marketplace.

Cloud sessions do not add the marketplaces a repository lists in `extraKnownMarketplaces`, so a repository setting does not install the plugin there.
