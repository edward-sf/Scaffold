# Commands for each step after the merge

Every GitHub step is `gh api` on a REST endpoint, or plain `git` for the tag. Run them from the repository's root, after `git fetch origin --tags`. `OWNER/NAME` is the repository on GitHub, `<n>` a pull request's or an issue's number, `vX.Y.Z` the version, `<file>` a file you wrote outside the clone, and `<directory>` a directory outside the clone that does not exist yet.

Where GitHub refuses a step, do not look for another way round: no other token, no other login, no other endpoint, no web page. Give the owner the exact command from this file, with every value filled in, and go on to nothing that depends on it.

## Confirming the merge

- **Find the release pull request,** if the owner did not name it: the latest merged pull request from `release/vX.Y.Z` into `main`. `gh api "repos/OWNER/NAME/pulls?state=closed&base=main&head=OWNER:release/vX.Y.Z&per_page=100" --jq '[.[] | select(.merged_at)] | max_by(.merged_at) | .number'`. `null` means none has merged.
- **Read it:** `gh api repos/OWNER/NAME/pulls/<n>`. It gives `merged`, `merge_commit_sha`, `head.sha` (the release branch's last head) and `body` (the release record).
- **The merge commit's parents:** `gh api repos/OWNER/NAME/commits/<merge_commit_sha> --jq '[.parents[].sha]'`.
- **That `main` holds the merge commit:** `gh api repos/OWNER/NAME/compare/<merge_commit_sha>...main --jq .status`. `identical` or `ahead` means it does; anything else means it does not.
- **The epic's state:** `gh api repos/OWNER/NAME/issues/<epic> --jq '{state, state_reason}'`.
- **Close the epic, on the owner's word only:** `gh api --method POST repos/OWNER/NAME/issues/<epic>/comments -f body="Released in #<n>, merged into main."`, then `gh api --method PATCH repos/OWNER/NAME/issues/<epic> -f state=closed -f state_reason=completed`.

## A release candidate's starting point

- **The open release pull request:** `gh api "repos/OWNER/NAME/pulls?state=open&base=main&head=OWNER:release/vX.Y.Z"`. Its `body` is the release record so far.
- **The head of the release branch:** `gh api repos/OWNER/NAME/git/ref/heads/release/vX.Y.Z --jq .object.sha`.
- **The release candidates there are:** `git ls-remote --tags origin 'refs/tags/vX.Y.Z-rc.*'`. Each name that does not end in `^{}` is one; `N` is one more than the highest number among them, or 1 if none is printed.

## The tag

`vX.Y.Z` below stands for the tag's name: `vX.Y.Z` for a release, `vX.Y.Z-rc.N` for a release candidate. `<commit>` is the merge commit, or for a release candidate the head of the release branch.

- **Is the name free?** `git ls-remote --tags origin refs/tags/vX.Y.Z`. Nothing printed means it is.
- **Make it:** write the message to `<file>`, then `git tag -a vX.Y.Z <commit> -F <file>`.
- **Check it:** `git cat-file -t vX.Y.Z` prints `tag`, and `git rev-parse 'vX.Y.Z^{commit}'` prints `<commit>`.
- **Push it, and nothing else:** `git push origin refs/tags/vX.Y.Z`.
- **For the owner, when the push is refused:** the same commands, with the message inline. If you already made the tag in the clone the owner will run them in, give only the last line, the push.

  ```
  git fetch origin --tags
  git tag -a vX.Y.Z <commit> -F - <<'EOF'
  <the message, in full>
  EOF
  git push origin refs/tags/vX.Y.Z
  ```

- **Is the tag on GitHub, on the right commit?** `git ls-remote --tags origin refs/tags/vX.Y.Z 'refs/tags/vX.Y.Z^{}'`. It prints two lines, and the `^{}` line's SHA is `<commit>`. Read this whoever pushed the tag.

## The advisories

- **Read one:** `gh api repos/OWNER/NAME/security-advisories/<GHSA id> --jq '{ghsa_id, state, summary, html_url}'`.
- **Publish one:** `gh api --method PATCH repos/OWNER/NAME/security-advisories/<GHSA id> -f state=published`. One command for each advisory; give the owner each one, with its identifier filled in, when it is refused.

## The GitHub Release

Only once the tag is on GitHub on the right commit (above). If it is not, GitHub makes the tag itself, a lightweight one on `main`'s head, and the release is of the wrong commit.

- **Publish it:** write the notes to `<file>`, then `gh api --method POST repos/OWNER/NAME/releases -f tag_name=vX.Y.Z -f name=vX.Y.Z -F body=@<file> -F draft=false -F prerelease=false`.
- **A release candidate's pre-release:** `gh api --method POST repos/OWNER/NAME/releases -f tag_name=vX.Y.Z-rc.N -f name=vX.Y.Z-rc.N -F body=@<file> -F draft=false -F prerelease=true`.
- **Check it:** `gh api repos/OWNER/NAME/releases/tags/vX.Y.Z --jq '{html_url, draft, prerelease}'`.

## Bringing `main` into an open release branch

The same commands as the leg's, for another open release branch, `release/vA.B.C`.

- **If the clone is shallow** (`git rev-parse --is-shallow-repository` prints `true`), first run `git fetch --unshallow --tags origin`: the steps below need the history.
- **The open release branches:** `gh api repos/OWNER/NAME/git/matching-refs/heads/release/ --jq '.[].ref'`.
- **The commits it would bring in:** `git fetch origin`, then `git log --oneline origin/release/vA.B.C..origin/main`.
- **Cut the branch from the head of the release branch, in a worktree outside the clone:** `git worktree add -B chore/sync-main-vA.B.C <directory> origin/release/vA.B.C` (`-B`, because an earlier sync leaves a local branch of that name).
- **Merge `main` into it:** `git -C <directory> merge --no-edit origin/main`. If it stops on a conflict, list the files with `git -C <directory> diff --name-only --diff-filter=U`, run `git -C <directory> merge --abort`, remove the worktree, and pause with that list. Do not resolve the conflict.
- **Push it:** `git -C <directory> push -u origin chore/sync-main-vA.B.C`, then `git worktree remove <directory>`.
- **Open its pull request:** `gh api --method POST repos/OWNER/NAME/pulls -f title="chore(devops): bring main into release/vA.B.C" -f head=chore/sync-main-vA.B.C -f base=release/vA.B.C -F body=@<file>`, with a body that says it brings `main` in and names no issue.
- **Set its metadata:** `gh api --method PATCH repos/OWNER/NAME/issues/<n> -f "assignees[]=<login>" -f "labels[]=<label>" -F milestone=<milestone number>`.
- **The task tier on its head:** `gh api "repos/OWNER/NAME/commits/<head sha>/check-runs?per_page=100&page=1"`, and the next page until one comes back with fewer than 100. The runs are under `check_runs`.
- **Merge it with a merge commit:** `gh api --method PUT repos/OWNER/NAME/pulls/<n>/merge -f merge_method=merge -f sha=<head sha>`. GitHub refuses it if the head has moved since you read it.
