# Working on Scaffold

This directory holds Scaffold's own development files. `scaffold/first-session init` removes it from every repository created from the template, so nothing here reaches an instance's first session. The designs are in `specs/` and the implementation plans in `plans/`.

## Layout

```
scaffold/
├── first-session      the tool's entry point; run `scaffold/first-session --help`
├── firstsession/      the tool: Python 3.11 or later, standard library only, one module per responsibility
├── PLAYBOOK.md        the stage cards an agent follows in an instance
├── DELIVERABLES.md    the contract: one row per item the readiness check reports
├── specs/             one spec per written deliverable, read stage by stage
├── templates/         fixed-text files with markers, rendered files, the two rulesets' JSON, and
│                      shipped.sha256, the digests of the files shipped verbatim
├── session/           created by init in an instance; absent here
└── dev/               this directory; removed by init
    ├── README.md
    ├── run-tests      runs every test
    ├── rehearse       builds a scratch instance for a rehearsal
    ├── fake_github.py an in-memory GitHub that answers the tool's `gh api` calls
    ├── fakegh/gh      a stand-in `gh` that serves a saved fake GitHub
    ├── tests/         unittest modules and their fixtures
    ├── rehearsals/    a note on each rehearsal of the first session
    ├── specs/         the designs
    └── plans/         the implementation plans
```

Two directories sit at the repository root, beside `scaffold/`:

```
.claude-plugin/        the marketplace that lists the `scaffold` plugin; removed by init
plugin/                the `scaffold` plugin, served from this repository only; removed by init
```

`plugin/` and `.claude-plugin/` are being built, as `specs/2026-12-17-release-workflow-design.md` section 8 describes, and are absent until then. `init` removes them wherever they exist.

At the root, `README.md` is this template's own, marked by its first line; `AGENTS.md` carries the first-session banner that points an agent to the playbook. `.github/workflows/first-session.yml` holds two jobs: the readiness check, which runs only in an instance, and these tests, which run only in the template.

## Running the tests

Run `scaffold/dev/run-tests` from the repository root. To run one module: `cd scaffold && python3 -m unittest dev.tests.<module> -v`. The tests use `unittest` and the fake GitHub, never the network, and their output must be pristine.

## Conventions for Scaffold's own pull requests

Scaffold follows the branch, title and commit conventions it sets up in an instance, and its `PR Conventions` and `Secret scan` workflows run on its own pull requests. It does not follow the release conventions: it has no release branches, its pull requests target `main`, and `PR Conventions` skips its base-branch rule in the template.

- **Branches:** `<type>/<issue-number>-<short-kebab-summary>`, or `<type>/<short-kebab-summary>` for a small change with no issue. The types are those the `PR Conventions` check allows.
- **Titles and commits:** Conventional Commits, `<type>(<optional-scope>): <concise imperative summary>`.
- **Issues:** each pull request addresses exactly one sub-issue. The one that completes it uses `Closes #<number>`; an earlier one uses `Refs #<number>`. A pull request from a branch without an issue number closes no issue.
- **Nothing stack-specific** in the template: no language CI, linter configuration, build files, container files or product code. Scaffold's own development files live here, and the root `docs/` directory stays absent, because it becomes the product's `docs/` in every instance.
- **The tool** is Python 3.11 or later, standard library only. It reaches GitHub only through `gh api`, on REST endpoints under `repos/{owner}/{repo}`, and never merges, approves, force-pushes, closes or deletes. An unverified item is never counted as a pass.
- **Workflows** pin every action to a full commit SHA followed by `# vX.Y.Z`, and declare `permissions`. When you change a file shipped verbatim, update its line in `scaffold/templates/shipped.sha256` with `sha256sum <path>`; the tests fail until you do.
- **Names that must agree everywhere:** the jobs `PR Conventions` and `Secret scan`, the rulesets `Protect main` and `Protect release branches`, the milestone `v1.0.0`, the labels `epic` and `area:<name>`, the area `devops`, and the line `Workflow conventions: Scaffold 2`.
- **Facts from outside:** GitHub API behaviour, action SHAs, tool versions and checksums are looked up or probed, never recalled.

## Rehearsals

A rehearsal runs a first session in a scratch instance against the fake GitHub, so that the playbook can be tried without a real repository. Build one in a directory outside this checkout and outside any other git work tree, that does not exist yet or is empty:

```
scaffold/dev/rehearse <dest> [--private] [--brief FILE]
```

It copies this checkout's files, tracked and untracked but not ignored, into `<dest>/repo`, puts `FILE` in place of `README.md` if `--brief` is given, and commits them as `Initial commit` on `main`, with a local git identity. Its `origin` is the bare repository `<dest>/origin.git`, so pushes stay on this machine, and `main` is pushed there, so the docs pull request has its base. `<dest>/gh-state.json` holds the fake GitHub's `octo/demo`, public unless `--private` is given. It prints these lines and saves them in `<dest>/env.txt`:

```
export PATH=<this checkout>/scaffold/dev/fakegh:"$PATH"
export FAKE_GH_STATE=<dest>/gh-state.json
export GH_REPO=octo/demo
export GH_HOST=fake.invalid
export GH_CONFIG_DIR=<dest>/gh-config
unset GH_TOKEN GITHUB_TOKEN GH_ENTERPRISE_TOKEN GITHUB_ENTERPRISE_TOKEN
```

Run them, or `. <dest>/env.txt`, in the shell the session uses, then work in `<dest>/repo`. `gh` is then the stand-in in `fakegh/`, which answers from `gh-state.json` and saves every change back to it. The last three lines are a guard: should a real `gh` ever run in its place, it has no token, an empty configuration and a host that does not exist, so it cannot reach GitHub. For the same reason `rehearse` refuses to run while the stand-in is not executable.

The fake accepts every write: the credential has admin rights and nothing is refused, so no step reaches "Needs the owner". A `--private` repository is on the GitHub Free plan: it has no paid security features and no paid plan, so rulesets, secret scanning, push protection and private vulnerability reporting are not available there, and code scanning cannot run. The fake declines a ruleset there with a message of its own making, since GitHub's live answer is not yet known (see below).

The stand-in takes `gh api [options] <path>` for any path under `repos/`, with `-X`, `-f`, `-F` (`@file` and `@-` included, and nested `key[subkey]=value` fields), `--input`, `-i` and `-H`, as `gh` does. So the agent opens the docs pull request and updates its body itself, with the commands in `specs/pr.md`, and nothing is added to the state by hand. The owner's commands there, which create and move `docs/first-session`, work too, but the fake knows nothing of what is pushed to `origin.git` and cannot tell a fast-forward. Any other command or option, such as `gh pr create` or `--jq`, exits 2 and says what is not supported. `tests/test_e2e.py` runs a whole first session this way, from `init` to `finish`.

The owner is not present in a rehearsal. The operator writes the owner's standing answers to `<dest>/owner.md`, and the rehearsing agent's brief points to it; `rehearse` does not write it. Besides the answers to what the brief leaves open, `owner.md` must give the owner's words for each point where the playbook waits for the owner: confirming the playback in Stage 1, approving at Gate 1 and at Gate 2, and being satisfied with the pull request in Stage 8. Without them a rehearsal cannot reach `finish`. In the two rehearsals of 2026-12-09, whose notes are in `rehearsals/`, `owner.md` gave words for the gates only: both agents went on from Stage 1 without the owner's confirmation, and the one that reached Stage 7 stopped there. Each rehearsal was then run again with all four given, and both re-runs reached `finish`; each note's "Re-run" section records its second run. Even with the words given, an agent's own permission system may refuse to record an approval it read from a file, as one did at Gate 2; that is a limit of the harness, and the operator does not record the approval in the agent's place.

## What this credential could do

Observed on 2026-12-09 with the Claude GitHub App installed on `edward-sf/Scaffold`, in a Claude Code cloud session:

- **Pushing workflow files:** allowed. The commit that added the four files under `.github/workflows/` was pushed to a feature branch without being refused.
- **Reading settings:** merge settings, security settings, rulesets and the code-scanning setup could be read.
- **Refused by the session's proxy:** the Dependabot alert and Dependabot security-update endpoints.
- **Opening a pull request:** allowed. Pull request #1 was opened through the REST API on 2026-12-10.
- **Changing settings, refused by the session's proxy (2026-12-10):** creating a ruleset, changing merge settings, and turning on private vulnerability reporting, Dependabot alerts or Dependabot security updates. The owner applies these by hand, with the commands `apply` gives for refused steps.
- **Not yet tried:** creating issues, labels or milestones.

## Not yet verified against live GitHub

The tool has run only against the fake GitHub. Design §11.4's live rehearsal, on a throwaway repository created from the template, ideally a private one on the GitHub Free plan, is still to come. Until it has run, these are unverified:

- **The rulesets:** whether GitHub accepts the payloads in `scaffold/templates/protect-main.json` and `scaffold/templates/protect-release.json`, and whether the settings page imports them; whether it accepts writing the fields `allowed_merge_methods` and `do_not_enforce_on_create`, which it already returns when read; whether the condition `refs/heads/release/*` matches release branches; and whether a release branch can be created under its ruleset.
- **The merge settings:** whether GitHub accepts `squash_merge_commit_title=PR_TITLE` with `squash_merge_commit_message=COMMIT_MESSAGES`, and `merge_commit_title=PR_TITLE` with `merge_commit_message=PR_BODY`; and, beyond accepting them, whether a merge commit then takes its title and message from the pull request.
- **The settings page's labels:** the exact labels GitHub's settings page gives the default commit message options that `apply` names for `G-MERGE-SETTINGS`, "Pull request title and commit details" and "Pull request title and description".
- **Deleting a merged release branch:** whether GitHub deletes a release branch after its release pull request merges, which `Protect release branches` allows by having no deletion rule.
- **Assignees:** what GitHub does with an assignee who cannot be assigned to an issue. If it drops the login without an error, every `apply` writes that issue again.
- **Sub-issues:** the REST sub-issue endpoints, linking an issue that already has a parent, and moving it with `replace_parent: true`.
- **Values sent back:** whether GitHub returns issue titles and bodies, label descriptions and colours exactly as sent. If it does not, every `apply` updates them again.
- **Refusals:** whether a 403 is always a refused credential. GitHub's secondary rate limit also answers 403, and `apply` treats every 403 as a refusal.
- **Renaming a label:** the `new_name` field, which the fake takes.
- **Rulesets on a private repository:** what GitHub answers when it declines one on the Free plan. `apply` looks for "upgrade" or "public" in the message; the fake's message is a model.
- **Code scanning:** the messages of its 403 answers. `apply` looks for "must be enabled".
- **The readiness job:** what the `GITHUB_TOKEN` of the `First-session readiness` job can read.
- **The workflows in an instance:** the readiness job has only been skipped, in the template. Its run in an instance, and what its `GITHUB_TOKEN` can read, are still unverified.
- **`pull_request.base.repo.is_template` in an instance:** that it is false in a repository made from the template. The readiness job and the base-branch rule of `PR Conventions` both rely on it.

Verified on GitHub on 2026-12-10, on pull request #1 in this repository: all four workflows ran. `PR Conventions`, `Secret scan` (the pinned gitleaks download and its checksum), `Tool tests` and `Analyze (actions)` passed, and `First-session readiness` was skipped. That confirms the pinned action SHAs and the `pull_request.base.repo.is_template` guard in the template.

## Known limitations

- **Not to be merged before the plugin.** The release conventions, `Workflow conventions: Scaffold 2`, must not reach the template's `main` before the `scaffold` plugin exists in `plugin/`. An instance made in between would be told to use a plugin it cannot get, and its `AGENTS.md` would leave only the owner able to merge.
- **Organisation-owned repositories.** `record --by` defaults to the repository's owner, which is then the organisation's name, not the person who approved. Pass `--by <login>` to name them. `CODEOWNERS` and the assignees name the manifest's `maintainer`, a person, so they are not affected.
- **The security-advisory link on a private repository.** The issue template's contact link, `/security/advisories/new`, does not work on a private repository, which has no private vulnerability reporting, and `F-ISSUE-TEMPLATES` requires it as rendered.
- **Dependabot bumps.** Dependabot proposes updates to the pinned actions. In an instance, leave its pull requests unmerged until the docs pull request is merged: a bump merged into `main` and brought into the docs branch before `finish` makes `F-CODEQL` or `F-SECRET-SCAN` fail with "differs from the shipped file", and the agent may not edit those files. In Scaffold itself, a bump to a file shipped verbatim fails the tool tests until its line in `scaffold/templates/shipped.sha256` is regenerated with `sha256sum <path>`.
- **Enterprise Managed User logins.** The manifest's `maintainer` must match a GitHub login pattern that rejects underscores, so a managed user's login, of the form `handle_shortcode`, cannot be the maintainer.
- **The specs' "See also" links** still point at `edward-sf/baas.to`. They are to be updated once the owner has moved that repository.
