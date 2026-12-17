# Commands for each GitHub step

Every GitHub step of a leg is `gh api` on a REST endpoint, or plain `git`. The one other form is `gh pr ready`, because REST cannot mark a pull request ready or put it back to draft. The same commands then work in a local session and in a cloud session.

Run them from the repository's root. `OWNER/NAME` is the repository on GitHub, `<n>` a pull request's or an issue's number, and `<file>` a file you wrote outside the clone. Where GitHub refuses a step, do not look for another way round: that is a pause, and you give the owner the exact command.

## Reading

- **A pull request:** `gh api repos/OWNER/NAME/pulls/<n>`. It gives `head.ref`, `head.sha`, `base.ref`, `body` and `draft`.
- **A pull request's diff:** `git fetch origin <head.ref> <base.ref>`, then `git diff origin/<base.ref>...<head.sha>`.
- **Its reviews:** `gh api repos/OWNER/NAME/pulls/<n>/reviews`.
- **The check runs on a commit:** `gh api repos/OWNER/NAME/commits/<sha>/check-runs`.
- **An issue:** `gh api repos/OWNER/NAME/issues/<n>`.
- **An epic's sub-issues:** `gh api repos/OWNER/NAME/issues/<epic>/sub_issues`.

## Branches and pull requests

- **Cut the release branch** from the head of `main`: `gh api --method POST repos/OWNER/NAME/git/refs -f ref=refs/heads/release/vX.Y.Z -f sha=<head of main>`.
- **Cut a branch that brings `main` in** to an open release branch: the same, with `ref=refs/heads/chore/sync-main-vX.Y.Z` and the head of `main`.
- **Open a pull request:** `gh api --method POST repos/OWNER/NAME/pulls -f title="<title>" -f head=<branch> -f base=<base branch> -F body=@<file>`. Then set its metadata.
- **Retarget a pull request** to the release branch: `gh api --method PATCH repos/OWNER/NAME/pulls/<n> -f base=release/vX.Y.Z`.
- **Bring a pull request's branch up to date** with its base: `gh api --method PUT repos/OWNER/NAME/pulls/<n>/update-branch`.
- **Squash-merge a task pull request:** `gh api --method PUT repos/OWNER/NAME/pulls/<n>/merge -f merge_method=squash -f sha=<head.sha>`. GitHub refuses it if the head has moved since you read it.
- **Merge a pull request that brings `main` in,** with a merge commit: `gh api --method PUT repos/OWNER/NAME/pulls/<n>/merge -f merge_method=merge -f sha=<head.sha>`.
- **Run again a job that failed for want of a runner:** find its workflow run with `gh api "repos/OWNER/NAME/actions/runs?head_sha=<sha>"`, then `gh api --method POST repos/OWNER/NAME/actions/runs/<run id>/rerun-failed-jobs`.

## The release pull request

- **Open it as a draft:** `gh api --method POST repos/OWNER/NAME/pulls -f title="chore(devops): release vX.Y.Z" -f head=release/vX.Y.Z -f base=main -F draft=true -F body=@<file>`, with the release record in the file. Then set its metadata.
- **Rewrite its body,** the release record: `gh api --method PATCH repos/OWNER/NAME/pulls/<n> -F body=@<file>`.
- **Comment on it:** `gh api --method POST repos/OWNER/NAME/issues/<n>/comments -F body=@<file>`.
- **Mark it ready:** `gh pr ready <n>`. If that is refused, use your harness's own way; if there is none, ask the owner to.
- **Put it back to draft:** `gh pr ready <n> --undo`.

## Issues and metadata

- **Set the metadata** of an issue or a pull request: `gh api --method PATCH repos/OWNER/NAME/issues/<n> -f "assignees[]=<login>" -f "labels[]=<label>" -F milestone=<milestone number>`, with one `labels[]` for each label. The labels given replace the ones there.
- **Put a sub-issue under its epic:** `gh api --method POST repos/OWNER/NAME/issues/<epic>/sub_issues -F sub_issue_id=<the issue's id>`. The id is the `id` field of `gh api repos/OWNER/NAME/issues/<n>`, not its number.
- **Close an issue, saying why:** `gh api --method POST repos/OWNER/NAME/issues/<n>/comments -f body="Merged in #<pull request> into release/vX.Y.Z."`, then `gh api --method PATCH repos/OWNER/NAME/issues/<n> -f state=closed -f state_reason=completed`.
- **Open an issue:** `gh api --method POST repos/OWNER/NAME/issues -f title="<title>" -F body=@<file> -f "assignees[]=<login>" -f "labels[]=<label>" -F milestone=<milestone number>`.
