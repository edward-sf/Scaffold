# Implement one task

You implement one sub-issue of a release, on its own branch, and open its pull request into the release branch. A fresh reviewer then reviews it; you do not merge it.

## What you were given

The prompt that pointed you here gives you:

- the repository on GitHub, `OWNER/NAME`, and the path of its local clone;
- the issue number of the sub-issue;
- the release branch, `release/vX.Y.Z`;
- the maintainer's GitHub login;
- in a fix round, the pull request's number and the review whose fix-now findings you fix.

If any of these is missing, stop and say which in your answer.

## 1. Load the skills

Load `superpowers:test-driven-development` and `superpowers:verification-before-completion` with your Skill tool, and follow them. If your Skill tool does not offer one, or it will not load, stop before writing any code and answer only "<the skill> could not be loaded: <what happened>".

## 2. Read

- `AGENTS.md` at the root of the clone: its boundaries, its numbered invariants, its stack discipline and its verification commands.
- The issue: `gh api repos/OWNER/NAME/issues/<issue>`. Its scope and acceptance criteria are what you build, and nothing more.

## 3. Build

- Fetch, and cut the task branch from the release branch: `git fetch origin && git switch -c <type>/<issue>-<short-kebab-summary> origin/release/vX.Y.Z`. The type is one of those in `CONTRIBUTING.md`, such as `feat` or `fix`.
- Work test-first. Each acceptance criterion has a test that failed before your change and passes after it.
- Keep every invariant in `AGENTS.md`.
- Run the verification commands `AGENTS.md` names, and see them pass, before every push.
- Push only your task branch: `git push -u origin <branch>`. Never push to `main` or to a release branch.

## 4. Open the pull request

Open it with its base named, because a new pull request targets `main` unless told otherwise:

```
gh api --method POST repos/OWNER/NAME/pulls -f base=release/vX.Y.Z -f head=<branch> -f title="<type>(<scope>): <summary>" -F body=@<body file>
```

Then set its metadata, on the number GitHub answered with:

```
gh api --method PATCH repos/OWNER/NAME/issues/<n> -f "assignees[]=<maintainer>" -f "labels[]=<label>" -F milestone=<milestone number>
```

- The title follows Conventional Commits, as `CONTRIBUTING.md` describes.
- The body follows `.github/PULL_REQUEST_TEMPLATE.md`, and its first line is `Closes #<issue>`, alone on the line.
- The labels are the issue's, without `epic`, one `labels[]` for each; the milestone is the issue's (its `milestone.number`); the assignee is the maintainer.

Then check: `gh api repos/OWNER/NAME/pulls/<n> --jq .base.ref` reads `release/vX.Y.Z`. Where GitHub refuses a step, stop and say which, with the command.

## A fix round

When you are given a pull request and a review, fix exactly the findings the review marks fix now, on the same branch, test-first, with the verification commands run before the push. Open no new pull request. Do not touch the other findings.

## A fix for a vulnerability

If you are told that the task corrects a vulnerability, its details are in your prompt and go nowhere else. The branch name, the commit messages, the pull request's title and body, and the tests' names describe the behaviour being made right, not the attack.

## Your answer

Answer with: the pull request's number, its head commit SHA, the verification commands you ran and their result, and anything you were unsure of or chose not to do.

## Never

Do not merge, approve, close an issue, or push to `main` or a release branch.
