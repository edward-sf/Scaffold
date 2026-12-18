# Commands for each GitHub step

Every GitHub step of a leg is `gh api` on a REST endpoint, or plain `git`. The one other form is `gh pr ready`, because REST cannot mark a pull request ready or put it back to draft. The same commands then work in a local session and in a cloud session.

Run them from the repository's root. `OWNER/NAME` is the repository on GitHub, `<n>` a pull request's or an issue's number, and `<file>` a file you wrote outside the clone. Where GitHub refuses a step, do not look for another way round: that is a pause, and you give the owner the exact command.

## Reading

- **A pull request:** `gh api repos/OWNER/NAME/pulls/<n>`. It gives `head.ref`, `head.sha`, `base.ref`, `body` and `draft`.
- **A pull request's diff:** `git fetch origin <head.ref> <base.ref>`, then `git diff origin/<base.ref>...<head.sha>`.
- **The head of `main`:** `gh api repos/OWNER/NAME/git/ref/heads/main --jq .object.sha`.
- **An issue:** `gh api repos/OWNER/NAME/issues/<n>`.

Every list comes in pages. Ask for 100 a page, and read the next page (`&page=2`, then `&page=3`, and so on) until one comes back with fewer than 100:

- **A pull request's reviews:** `gh api "repos/OWNER/NAME/pulls/<n>/reviews?per_page=100&page=1"`. Each gives its `body`, its `state` and `commit_id`, the commit it was made on.
- **An epic's sub-issues:** `gh api "repos/OWNER/NAME/issues/<epic>/sub_issues?per_page=100&page=1"`.
- **The check runs on a commit:** `gh api "repos/OWNER/NAME/commits/<sha>/check-runs?per_page=100&page=1"`. The runs are under `check_runs`; count those, not the object.
- **The pull requests into the release branch:** `gh api "repos/OWNER/NAME/pulls?base=release/vX.Y.Z&state=all&per_page=100&page=1"`.
- **The comments on an issue or a pull request:** `gh api "repos/OWNER/NAME/issues/<n>/comments?per_page=100&page=1"`.
- **The open issues:** `gh api "repos/OWNER/NAME/issues?state=open&per_page=100&page=1"`. This list also holds pull requests: skip every entry that has a `pull_request` key.
- **The previous release's record:** `gh api "repos/OWNER/NAME/pulls?base=main&state=closed&per_page=100&page=1"`. Of the entries whose `merged_at` is set and whose `head.ref` begins with `release/`, take the one with the latest `merged_at`: its `body` is the previous release's record.
- **The open issues labelled `bug`:** `gh api "repos/OWNER/NAME/issues?labels=bug&state=open&per_page=100&page=1"`. This list also holds pull requests that carry the label: skip every entry that has a `pull_request` key.

## Conventions at the start

When `scaffold-check conventions` runs at the start of a leg (its full path is in `SKILL.md`), act on its report:

- Any FAIL: do not start. Show the owner the report and say that bringing an existing repository to the conventions is a later stage of the plugin that is not built yet (for `C-VERSION`, the repository needs bringing to conventions version 2).
- `C-RULESET-MAIN` or `C-RULESET-RELEASE` UNVERIFIED because a private repository has no such ruleset: ask the owner, once, whether GitHub offers it rulesets. If it does, stop as for a FAIL. If not, the leg runs by convention: merge only once you have read that the tier's checks all succeeded, and the record's Checks part says no ruleset enforced the tiers.
- Either UNVERIFIED because GitHub hid the ruleset's bypass list from this credential: ask the owner, once, whether it is empty. If so, carry on; the record's Checks part says the bypass list was confirmed by the owner and not read. If not, stop as for a FAIL.
- Anything else UNVERIFIED: tell the owner what could not be read, and stop.

## Check out for the check

Run `scaffold-check` with the release branch checked out at its fetched head: `git fetch origin`, then `git switch --detach origin/release/vX.Y.Z` (before the branch exists, `origin/main`).

## Pause and resume

- **Pause:** post a comment on the release pull request; before it exists, on the task pull request; before that too, on the epic the leg takes (Start, step 2, which you work out first if you have not): `gh api --method POST repos/OWNER/NAME/issues/<n>/comments -F body=@<file>`. Its first line is exactly `Leg paused: waiting for the owner.`; then what happened, what is open and what the owner can choose. It never describes a withheld finding: for one, it says only that a security matter is with the owner, and names the public issue.
- **Resume:** when the owner answers, post a comment the same way whose first line is exactly `Leg resumed: the owner answered.`, then their words, quoted. On a task pull request this comment is how an acceptance before the release pull request reaches the reviewer, and it counts only if its author's `author_association` is `OWNER`, `MEMBER` or `COLLABORATOR` (`reviewer-prompt.md`, outcome 5). Where the account this session posts as is none of these, its comment does not count as an acceptance: ask the owner to write the acceptance on the pull request themselves, beginning with the same first line.
- **A standing pause:** read the comments on the release pull request, on each open task pull request into the release branch, and on the epic. A `Leg paused` comment with no `Leg resumed` comment after it stands. Also read the open issues labelled `bug` (skipping entries with a `pull_request` key) whose scope says the details are in a private security advisory: one that is not yet under an epic is a standing pause. A draft advisory that no such issue names is one too, where the advisories can be read: `gh api "repos/OWNER/NAME/security-advisories?state=draft&per_page=100"` (this list has no page numbers; a cloud session cannot read it).

## Branches and pull requests

- **Cut the release branch** from the head of `main`: `gh api --method POST repos/OWNER/NAME/git/refs -f ref=refs/heads/release/vX.Y.Z -f sha=<head of main>`.
- **Open a pull request:** `gh api --method POST repos/OWNER/NAME/pulls -f title="<title>" -f head=<branch> -f base=<base branch> -F body=@<file>`. Then set its metadata.
- **Retarget a pull request** to the release branch: `gh api --method PATCH repos/OWNER/NAME/pulls/<n> -f base=release/vX.Y.Z`.
- **Bring a branch up to date** with its base: `gh api --method PUT repos/OWNER/NAME/pulls/<n>/update-branch`. This makes a commit, so the task needs a new review round on it.
- **Squash-merge a task pull request:** `gh api --method PUT repos/OWNER/NAME/pulls/<n>/merge -f merge_method=squash -f sha=<head commit>`, where the head commit is the one the latest review that carries the marker was made on. GitHub refuses it if the head has moved since.
- **Run again a job that failed for want of a runner:** find its workflow run with `gh api "repos/OWNER/NAME/actions/runs?head_sha=<sha>&per_page=100&page=1"`, then `gh api --method POST repos/OWNER/NAME/actions/runs/<run id>/rerun-failed-jobs`.

## Before the audit

Before the first audit round, run `scaffold-check leg --release vX.Y.Z` (the full path is in `SKILL.md`). Its four task and issue items, `L-TASK-METADATA`, `L-TASK-REVIEWS`, `L-ISSUES-CLOSED` and `L-ISSUE-METADATA`, must each read PASS; the release pull request, audit and release-tier items are read at Ready. Put a FAIL right first: a task with no review on its head commit, or one whose review leaves findings to fix now, by the repair in `SKILL.md` (a fresh reviewer, told the pull request has merged); missing metadata by setting it; an open issue of a merged task by closing it with its comment; an open sub-issue by doing it as a task, never by taking it out of the epic. An UNVERIFIED is fixed at its cause as at Ready, and one that cannot be is a pause. On resuming mid-leg, run it the same way but act only on what it says of merged task pull requests and their issues: the epic's other open sub-issues, "no pull request has merged" and a missing release pull request are the leg's remaining work.

## Split an issue

When an implementer answers that its issue is too large for one pull request: open the further issue under the same epic, with its metadata, and put it under the epic; rewrite the first issue's scope and acceptance criteria to what stays (`gh api --method PATCH repos/OWNER/NAME/issues/<n> -F body=@<file>`), and say in a comment on it what moved to the new one; note the split in the record's Tasks part. Then the task loop carries on in order, the new issue right after the first, and the release preparation still last. This is routine, not a pause.

## Bring `main` in

If the clone is shallow (`git rev-parse --is-shallow-repository` prints `true`), first run `git fetch --unshallow --tags origin`: the steps below need the history.

When `main` has moved: `git fetch origin`, then `git merge-base --is-ancestor origin/main origin/release/vX.Y.Z` exits 1.

1. Cut the branch from the head of the release branch, in a worktree outside the clone: `git worktree add -B chore/sync-main-vX.Y.Z <directory> origin/release/vX.Y.Z` (`-B`, because an earlier sync leaves a local branch of that name).
2. Merge `main` into it: `git -C <directory> merge --no-edit origin/main`. If it stops on a conflict, list the files with `git -C <directory> diff --name-only --diff-filter=U`, run `git -C <directory> merge --abort`, remove the worktree, and pause with that list. Do not resolve the conflict.
3. Push it: `git -C <directory> push -u origin chore/sync-main-vX.Y.Z`, then `git worktree remove <directory>`.
4. Open its pull request into `release/vX.Y.Z`, titled `chore(devops): bring main into release/vX.Y.Z`, with a body that says it brings `main` in and names no issue; set the maintainer as assignee, the `area:devops` label and the leg's milestone.
5. Once the task tier is green on it, merge it with a merge commit: `gh api --method PUT repos/OWNER/NAME/pulls/<n>/merge -f merge_method=merge -f sha=<head.sha>`. It needs no scaffold review. Then the audit runs again on the release branch's new head.

## The release pull request

- **Open it as a draft:** `gh api --method POST repos/OWNER/NAME/pulls -f title="chore(devops): release vX.Y.Z" -f head=release/vX.Y.Z -f base=main -F draft=true -F body=@<file>`, with the release record in the file. Then set its metadata.
- **Rewrite its body,** the release record: `gh api --method PATCH repos/OWNER/NAME/pulls/<n> -F body=@<file>`.
- **Comment on it:** `gh api --method POST repos/OWNER/NAME/issues/<n>/comments -F body=@<file>`.
- **Mark it ready:** `gh pr ready <n>`. If that is refused, use your harness's own way; if there is none, ask the owner to.
- **Put it back to draft:** `gh pr ready <n> --undo`.

## Issues and metadata

What each issue and pull request carries, set in the step that opens it:

- **Assignee:** the maintainer on the `*` line of `.github/CODEOWNERS`.
- **Labels:** an issue carries its `area:` labels, and `bug` if it is a defect. A pull request carries the labels of the issue it names, without `epic`; one with no issue carries the `area:` label its title's scope names. The release pull request carries the epic's labels, without `epic`.
- **Milestone:** the named issue's, or the leg's.
- **Parent:** a sub-issue sits under its epic.

The commands:

- **Set the metadata** of an issue or a pull request: `gh api --method PATCH repos/OWNER/NAME/issues/<n> -f "assignees[]=<login>" -f "labels[]=<label>" -F milestone=<milestone number>`, with one `labels[]` for each label. The labels and assignees given replace the ones there: give every label the item should carry.
- **Put a sub-issue under its epic:** `gh api --method POST repos/OWNER/NAME/issues/<epic>/sub_issues -F sub_issue_id=<the issue's id>`. The id is the `id` field of `gh api repos/OWNER/NAME/issues/<n>`, not its number.
- **Close an issue, saying why,** only after its pull request has merged: `gh api --method POST repos/OWNER/NAME/issues/<n>/comments -f body="Merged in #<pull request> into release/vX.Y.Z."`, then `gh api --method PATCH repos/OWNER/NAME/issues/<n> -f state=closed -f state_reason=completed`.
- **Open an issue:** `gh api --method POST repos/OWNER/NAME/issues -f title="<title>" -F body=@<file> -f "assignees[]=<login>" -f "labels[]=<label>" -F milestone=<milestone number>`.
