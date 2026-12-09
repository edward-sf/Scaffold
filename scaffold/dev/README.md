# Working on Scaffold

## Running the tests

Run `scaffold/dev/run-tests` from the repository root.

## What this credential could do

Observed on 2026-12-09 with the Claude GitHub App installed on `edward-sf/Scaffold`, in a Claude Code cloud session:

- **Pushing workflow files:** allowed. The commit that added the four files under `.github/workflows/` was pushed to a feature branch without being refused.
- **Reading settings:** merge settings, security settings, rulesets and the code-scanning setup could be read.
- **Refused by the session's proxy:** the Dependabot alert and Dependabot security-update endpoints.
- **Not yet tried:** creating issues, labels, milestones, rulesets or pull requests, and changing any setting.
