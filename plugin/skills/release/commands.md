# Commands for each step after the merge

Every GitHub step is `gh api` on a REST endpoint, or plain `git` for the tag. Run them from the repository's root, after `git fetch origin --tags`. `OWNER/NAME` is the repository on GitHub, `<n>` a pull request's or an issue's number, `vX.Y.Z` the version, and `<file>` a file you wrote outside the clone.

Where GitHub refuses a step, do not look for another way round: no other token, no other login, no other endpoint, no web page. Give the owner the exact command from this file, with every value filled in, and go on to nothing that depends on it.

## Confirming the merge

- **Find the release pull request,** if the owner did not name it: `gh api "repos/OWNER/NAME/pulls?state=closed&base=main&head=OWNER:release/vX.Y.Z"`.
- **Read it:** `gh api repos/OWNER/NAME/pulls/<n>`. It gives `merged`, `merge_commit_sha`, `head.sha` (the release branch's last head) and `body` (the release record).
- **The merge commit's parents:** `gh api repos/OWNER/NAME/commits/<merge_commit_sha> --jq '[.parents[].sha]'`.
- **That `main` holds the merge commit:** `gh api repos/OWNER/NAME/compare/<merge_commit_sha>...main --jq .status`. `identical` or `ahead` means it does; anything else means it does not.
- **The epic's state:** `gh api repos/OWNER/NAME/issues/<epic> --jq '{state, state_reason}'`.

## The tag

- **Is the name free?** `git ls-remote --tags origin 'refs/tags/vX.Y.Z*'`. Nothing printed means it is.
- **Make it:** write the message to `<file>`, then `git tag -a vX.Y.Z <merge_commit_sha> -F <file>`.
- **Check it:** `git cat-file -t vX.Y.Z` prints `tag`, and `git rev-parse 'vX.Y.Z^{commit}'` prints the merge commit's SHA.
- **Push it, and nothing else:** `git push origin refs/tags/vX.Y.Z`.
- **For the owner, when the push is refused:** the same three commands, with the message inline:

  ```
  git fetch origin --tags
  git tag -a vX.Y.Z <merge_commit_sha> -F - <<'EOF'
  <the message, in full>
  EOF
  git push origin refs/tags/vX.Y.Z
  ```

## The advisories

- **Read one:** `gh api repos/OWNER/NAME/security-advisories/<GHSA id> --jq '{ghsa_id, state, summary}'`.
- **Publish one:** `gh api --method PATCH repos/OWNER/NAME/security-advisories/<GHSA id> -f state=published`. One command for each advisory; give the owner each one, with its identifier filled in, when it is refused.

## The GitHub Release

- **Publish it:** write the notes to `<file>`, then `gh api --method POST repos/OWNER/NAME/releases -f tag_name=vX.Y.Z -f name=vX.Y.Z -F body=@<file> -F draft=false -F prerelease=false`.
- **A release candidate's pre-release:** `gh api --method POST repos/OWNER/NAME/releases -f tag_name=vX.Y.Z-rc.N -f name=vX.Y.Z-rc.N -F body=@<file> -F draft=false -F prerelease=true`.
- **Check it:** `gh api repos/OWNER/NAME/releases/tags/vX.Y.Z --jq '{html_url, draft, prerelease}'`.

## Bringing `main` into an open release branch

- **The open release branches:** `gh api repos/OWNER/NAME/git/matching-refs/heads/release/ --jq '.[].ref'`.
- **Cut the sync branch from the head of the release branch, and merge `main` into it:**

  ```
  git fetch origin
  git switch -c chore/sync-main-vA.B.C origin/release/vA.B.C
  git merge --no-ff origin/main -m "chore(devops): bring main into release/vA.B.C"
  git push origin chore/sync-main-vA.B.C
  ```

  If the merge stops on a conflict, run `git merge --abort` and pause.
- **Open its pull request:** `gh api --method POST repos/OWNER/NAME/pulls -f title="chore(devops): bring main into release/vA.B.C" -f head=chore/sync-main-vA.B.C -f base=release/vA.B.C -F body=@<file>`.
- **Set its metadata:** `gh api --method PATCH repos/OWNER/NAME/issues/<n> -f "assignees[]=<login>" -f "labels[]=<label>" -F milestone=<milestone number>`.
- **The task tier on its head:** `gh api repos/OWNER/NAME/commits/<head sha>/check-runs`.
- **Merge it with a merge commit:** `gh api --method PUT repos/OWNER/NAME/pulls/<n>/merge -f merge_method=merge -f sha=<head sha>`. GitHub refuses it if the head has moved since you read it.
