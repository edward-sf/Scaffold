# Wordcount: Agent Guide

This file is the canonical guide for every coding agent working on Wordcount. Read these before making structural changes:

- Product specification: `docs/PRODUCT.md`
- Roadmap and issue map: `docs/ROADMAP.md`
- Stack decision: `docs/adr/0001-stack.md`
- Branch, commit and pull request conventions: `CONTRIBUTING.md`
- Security invariants: `SECURITY.md`

## 1. Architecture Summary and Hard Boundaries

Wordcount is one Python package, `wordcount`, in the standard library only.

- Do not add a dependency or a second runtime without a new ADR.
- Do not add an interface: the package is imported, not run.

## 2. Non-Negotiable Invariants

1. **Text is only read.** Text given to the package is counted and never evaluated, imported or run.
2. **A failed read is reported.** A file that cannot be read raises an error; the package never returns a count for text it could not read.

## 3. Stack Discipline

- Python 3.11 or later; the standard library only.
- Verify with `python3 -m unittest discover -s tests` before every push.

## 4. Git, Branch and Pull Request Workflow

Workflow conventions: Scaffold 2

- **Task tier:** `PR Conventions`, `Secret scan`
- **Release tier:** `PR Conventions`, `Secret scan`

- `main` is always the latest release. Nobody pushes to `main` or to a release branch: every change arrives through a pull request, and only the owner merges into `main`.
- A release is one leg: the branch `release/vX.Y.Z` is cut from `main`, each task is a pull request into it, and one release pull request brings it into `main`. Agents merge pull requests only into a release branch and only through the `scaffold` plugin: task pull requests inside a leg, after a review, and a pull request that brings `main` into an open release branch, inside that branch's leg or, after a release, on the maintainer's word. Agents never merge into `main` and never approve anything.
- Each sub-issue owns one branch named `<type>/<issue-number>-<short-kebab-summary>`, cut from the release branch. The pull request that completes a sub-issue uses `Closes #<number>`; an earlier one uses `Refs #<number>`.
- A pull request has an assignee (the maintainer), the labels of its issue without `epic`, and the milestone of its issue.
- A sub-issue closes when its pull request merges into the release branch; the epic closes when the owner merges the release pull request.
- Legs, audits and releases run through the `scaffold` plugin.
