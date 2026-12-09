# Working on Scaffold

This directory holds Scaffold's own development files. `scaffold/first-session init` removes it from every repository created from the template, so nothing here reaches an instance's first session. The design is in `specs/` and the implementation plan in `plans/`.

## Layout

```
scaffold/
├── first-session      the tool's entry point; run `scaffold/first-session --help`
├── firstsession/      the tool: Python 3.11 or later, standard library only, one module per responsibility
├── PLAYBOOK.md        the stage cards an agent follows in an instance
├── DELIVERABLES.md    the contract: one row per item the readiness check reports
├── specs/             one spec per written deliverable, read stage by stage
├── templates/         fixed-text files with markers, rendered files, the ruleset JSON, and
│                      shipped.sha256, the digests of the files shipped verbatim
├── session/           created by init in an instance; absent here
└── dev/               this directory; removed by init
    ├── README.md
    ├── run-tests      runs every test
    ├── fake_github.py an in-memory GitHub that answers the tool's `gh api` calls
    ├── fakegh/gh      a stand-in `gh` that serves a saved fake GitHub
    ├── tests/         unittest modules and their fixtures
    ├── specs/         the first-session design
    └── plans/         the implementation plan
```

At the root, `README.md` is this template's own, marked by its first line; `AGENTS.md` carries the first-session banner that points an agent to the playbook. `.github/workflows/first-session.yml` holds two jobs: the readiness check, which runs only in an instance, and these tests, which run only in the template.

## Running the tests

Run `scaffold/dev/run-tests` from the repository root. To run one module: `cd scaffold && python3 -m unittest dev.tests.<module> -v`. The tests use `unittest` and the fake GitHub, never the network, and their output must be pristine.

## Conventions for Scaffold's own pull requests

Scaffold follows the conventions it sets up in an instance, and its `PR Conventions` and `Secret scan` workflows run on its own pull requests.

- **Branches:** `<type>/<issue-number>-<short-kebab-summary>`, or `<type>/<short-kebab-summary>` for a small change with no issue. The types are those the `PR Conventions` check allows.
- **Titles and commits:** Conventional Commits, `<type>(<optional-scope>): <concise imperative summary>`.
- **Issues:** each pull request addresses exactly one sub-issue. The one that completes it uses `Closes #<number>`; an earlier one uses `Refs #<number>`. A pull request from a branch without an issue number closes no issue.
- **Nothing stack-specific** in the template: no language CI, linter configuration, build files, container files or product code. Scaffold's own development files live here, and the root `docs/` directory stays absent, because it becomes the product's `docs/` in every instance.
- **The tool** is Python 3.11 or later, standard library only. It reaches GitHub only through `gh api`, on REST endpoints under `repos/{owner}/{repo}`, and never merges, approves, force-pushes, closes or deletes. An unverified item is never counted as a pass.
- **Workflows** pin every action to a full commit SHA followed by `# vX.Y.Z`, and declare `permissions`. When you change a file shipped verbatim, update its line in `scaffold/templates/shipped.sha256` with `sha256sum <path>`; the tests fail until you do.
- **Names that must agree everywhere:** the jobs `PR Conventions` and `Secret scan`, the ruleset `Protect main`, the milestone `v1.0.0`, the labels `epic` and `area:<name>`, and the area `devops`.
- **Facts from outside:** GitHub API behaviour, action SHAs, tool versions and checksums are looked up or probed, never recalled.

## Rehearsals

Task 14's `scaffold/dev/rehearse` fills in this section.

## What this credential could do

Observed on 2026-12-09 with the Claude GitHub App installed on `edward-sf/Scaffold`, in a Claude Code cloud session:

- **Pushing workflow files:** allowed. The commit that added the four files under `.github/workflows/` was pushed to a feature branch without being refused.
- **Reading settings:** merge settings, security settings, rulesets and the code-scanning setup could be read.
- **Refused by the session's proxy:** the Dependabot alert and Dependabot security-update endpoints.
- **Not yet tried:** creating issues, labels, milestones, rulesets or pull requests, and changing any setting.
