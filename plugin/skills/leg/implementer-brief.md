# Implement one task

You implement one sub-issue of a release, on its own branch, and open its pull request into the release branch. A fresh reviewer then reviews it; you do not merge it.

## What you were given

The prompt that pointed you here gives you:

- the repository on GitHub, `OWNER/NAME`, and the path of its local clone;
- the issue number of the sub-issue;
- the release branch, `release/vX.Y.Z`;
- the maintainer's GitHub login;
- in a fix round, the pull request's number and the URL of the review whose fix-now findings you fix.

If any of the first four is missing, or, in a fix round, the pull request or the review, stop and say which in your answer.

## 1. Load the skills

Load `superpowers:test-driven-development` and `superpowers:verification-before-completion` with your Skill tool, and follow them. If your Skill tool does not offer one, or it will not load, stop before writing any code and answer only "<the skill> could not be loaded: <what happened>".

Where `DESIGN.md` stands at the repository's root in the commit you build on (the head of the release branch, or in a fix round the head of the pull request), and the issue changes a page or a screen, or what draws one, also load the `impeccable` skill of the `impeccable` plugin (a Skill tool may list it as `impeccable:impeccable`), and stop in the same way if it will not load. Keep to `DESIGN.md`, and look at each surface you change, rendered at the sizes `DESIGN.md` lists, before you push. One exception: before you change a surface, look for an open issue titled `Rebuild <that surface> in the approved design` (`gh api "repos/OWNER/NAME/issues?state=open&per_page=100&page=1"`, then `&page=2` and on while a page holds 100; skip every entry that has a `pull_request` key). If there is one, it is not your own issue, and a comment on the design-foundation sub-issue its scope names also names it (`gh api "repos/OWNER/NAME/issues/<sub-issue>/comments?per_page=100&page=1"`, paged the same way), the surface keeps its previous look until that rebuild, by the owner's choice: make your change in that look, not in `DESIGN.md`'s, and say so in the pull request's body. Never add to or change `.impeccable/critique/ignore.md`, unless your issue quotes the owner's acceptance of the finding the entry names: `critique` drops every finding it lists. Do not change `DESIGN.md` unless your issue is about the design system; if an Impeccable command rewrites it on the way, restore it before you commit. A change to the design system is a task like any other, reviewed at the gate. In a fix round for Impeccable's findings, use whichever of its `polish`, `harden`, `clarify`, `adapt`, `layout` and `typeset` the findings call for. Never run `live`, `generate`, `bolder`, `quieter`, `colorize` or `overdrive`: they change the look itself, and run only when the owner asks. Commit no screenshot. Where `DESIGN.md` is not there, run no Impeccable command, unless your prompt gives you a part for the design foundation.

## 2. Read

- `AGENTS.md` at the root of the clone: its boundaries, its numbered invariants, its stack discipline and its verification commands.
- The issue: `gh api repos/OWNER/NAME/issues/<issue>`. Its scope and acceptance criteria are what you build, and nothing more.

## 3. Build

- Work in a worktree of your own, cut from the release branch, and do not switch the branch of the clone you were given: `git fetch origin`, then `git worktree add -B <type>/<issue>-<short-kebab-summary> <a new directory outside the clone> origin/release/vX.Y.Z` (`-B`, because an implementer before you may have left a local branch of that name that nothing uses). If a branch of that name is on `origin` (`git ls-remote --heads origin <branch>` prints it) or is checked out in another worktree (`git worktree list` shows it), add `-2` to the summary, or `-3` if that is taken too, and so on. The type is one of those in `CONTRIBUTING.md`, such as `feat` or `fix`. Run every command of this brief in that directory, and remove it with `git worktree remove` when your answer is ready.
- Work test-first. Each acceptance criterion has a test that failed before your change and passes after it.
- Keep every invariant in `AGENTS.md`.
- Run the verification commands `AGENTS.md` names, and see them pass, before every push.
- Push only your task branch: `git push -u origin <branch>`. Never push to `main` or to a release branch.

## 4. Open the pull request

The task is this one pull request. If the issue's work is too large for one, stop and say so in your answer: it is to become two issues.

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

When you are given a pull request and a review, find the review among the pull request's reviews (`gh api "repos/OWNER/NAME/pulls/<n>/reviews?per_page=100&page=1"`, then `&page=2` and on while a page holds 100; it is the one whose `html_url` is the URL you were given) and fix exactly the findings it marks fix now. Work on the pull request's branch, `head.ref` of `gh api repos/OWNER/NAME/pulls/<n>`, in a worktree of your own: `git fetch origin`, then `git worktree add --detach <a new directory outside the clone> origin/<head.ref>`. Work test-first, run the verification commands, then push with `git push origin HEAD:<head.ref>`, and remove the worktree. Open no new pull request. Do not touch the other findings.

## A fix for a vulnerability

If you are told that the task corrects a vulnerability, its details are in your prompt and go nowhere else. The branch name, the commit messages, the pull request's title and body, and the tests' names describe the behaviour being made right, not the attack.

## Your answer

Answer with: the pull request's number, its head commit SHA, the verification commands you ran and their result, and anything you were unsure of or chose not to do.

## Never

Do not merge, approve, close an issue, or push to `main` or a release branch.
