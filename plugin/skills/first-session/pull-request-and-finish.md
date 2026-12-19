# Stages 7 and 8: the docs pull request and the finish

Commands are written `scaffold-first-session <command>`: the plugin's first-session tool, run as `SKILL.md` gives it. A card's **Read:** names a spec in the plugin's `specs/` directory.

## Stage 7: Docs PR

- **Inputs:** everything above, committed and pushed.
- **Read:** `specs/pr.md`.
- **Do:**
  1. Run `git fetch origin`, then `scaffold-first-session check`: no `F-` item fails.
  2. The head branch must be exactly `docs/first-session`, from Stage 0. If your harness pinned you to another name, ask the owner's permission to push the branch `docs/first-session`, as `specs/pr.md` describes.
  3. Open one pull request against `main` with a Conventional Commit `docs` title and with a draft body, through your harness's tool or `gh api`. Then record it with `scaffold-first-session record pr <number>`, and commit and push.
  4. Run `scaffold-first-session check --pr <number> --format markdown` yourself. No workflow runs the check: the report you put in the body is the owner's only copy. Then write the body from the pull request template, and add the first-session report: that output, unedited; every step still waiting on the owner, with the command and the settings path `apply` gave for it; every decision waiting on the owner, such as a working title you assumed at Stage 1; both recorded approvals; anything not available. The body closes no issue. Set it with the `gh api` command in `specs/pr.md`.
  5. Then ask the owner to review the pull request. Your message says the check's summary line as the tool printed it, and names each item that fails or is unverified and each step that waits on them, even when they asked not to be troubled with settings. Never call the check clean, or the session complete, while an item fails.
  6. If a required check on the pull request fails, such as `Secret scan`, read its log: the check runs of the head commit are `gh api repos/<owner>/<repo>/commits/<sha>/check-runs`, and a job's log is `gh api repos/<owner>/<repo>/actions/jobs/<job id>/logs`, where the job id is the check run's id. Where the cause is your own work, such as a key-shaped example in a document you wrote, fix it in a new commit and push. Where that cannot clear it, such as a finding in an earlier commit that the scan still reads, or the cause is not your work, tell the owner what failed, on what, and what you did; the choice is theirs. Never edit, remove or turn off the workflow, never add an ignore file or an allow comment, and never rewrite pushed history.
  7. If the pull request falls behind `main`, it cannot merge, because `Protect main` requires a branch that is up to date: the owner presses "Update branch" on it, which must be the merge kind and not "Update with rebase", which would rewrite the branch and break your `git pull --ff-only`, or you merge `origin/main` into the session's branch with a merge commit, never a rebase, and push. After the owner's update, run `git pull --ff-only` before your next commit.
- **Output:** the open docs pull request, its body with the report, and its number in the session state.
- **Exit:** `G-PR` passes, and the body carries the report.

## Stage 8: Finish

- **Inputs:** the open docs pull request, and the owner saying they are satisfied with it.
- **Read:** this whole card before you start, and, on a branch your harness assigned, the part of `specs/pr.md` about that branch.
- **Do:**
  1. Settle every step waiting on the owner: `scaffold-first-session check` reports nothing failing, and each setting it reports as unverified is confirmed by the owner.
  2. Commit and push everything, run `git fetch origin`, then run `scaffold-first-session finish`. It refuses, changing nothing, while the tree is not clean, an item fails or an unverified item is unconfirmed, and lists them. Otherwise it makes one commit, `chore: remove the first session's state`, which removes `scaffold/session/` and the banner in `AGENTS.md` and nothing else, then prints the final report.
  3. Push that commit. On a branch your harness assigned, give the owner the update command for it, as `specs/pr.md` describes.
  4. Replace the report in the pull request body with the one `finish` printed, and tell the owner the pull request is ready for them to merge with a merge commit: the only method `Protect main` allows, and the convention where GitHub offers no rulesets. Feature work starts after the merge: `scaffold:leg` starts the first leg, with the scaffold sub-issue.
- **Output:** one commit that removes the first session's state; the final report in the pull request body.
- **Exit:** the commit is pushed, and the pull request body carries the final report.
