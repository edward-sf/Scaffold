# The release record

The release record is the body of the release pull request. You keep it current through the leg: after every task merges, after every audit round, and before the pull request is marked ready. When the owner merges with a merge commit, the record becomes that commit's message, so it is written for a reader who was not there: plain sentences, no shorthand.

It has eleven parts, in this order. A part with nothing in it says so ("None."), except part 11, which appears only where it applies.

1. **`Closes #<epic>`,** alone on the first line. GitHub closes the epic through it when the owner merges.
2. **How to merge:** "Merge with a merge commit." The release branch's history stays in `main` that way.
3. **What the release does,** in a few sentences a user of the product would understand.
4. **Tasks:** one row per merged task pull request: its issue, its pull request, and its review's findings by group and outcome, across every round (for example "round 1: 1 must fix (fixed now), 2 should fix (one fixed now, one filed as #27); round 2: none").
5. **Audit:** the audit table, below.
6. **Deferred:** every finding, from a review or an audit round, that was sent to an issue: the issue, the finding's group (must fix, should fix or nice to have), and the reason given in the triage. An issue opened with no epic, because no later phase exists, is marked "not yet placed".
7. **Accepted by the owner:** every finding the owner accepted, in the owner's own words, quoted, with where they said it. Only the owner's words go here; no agent writes an entry of its own.
8. **Security:** the identifier of each draft security advisory to publish with this release, such as `GHSA-xxxx-xxxx-xxxx`, and nothing else about it.
9. **Checks:** the release tier's state on the head commit, check by check, and the report of `scaffold-check leg` in its Markdown form. Where GitHub offers the repository no rulesets, add the sentence "No ruleset enforced the task tier or the release tier; the orchestrator checked each merge against them."
10. **Could not check:** every "Not checked" line a reviewer or an auditor reported, with the pull request or round it came from.
11. **Interface:** only where the repository has a `DESIGN.md` at its root. Its form is set by `scaffold:design-foundation`.

## The audit table

`scaffold-check leg` reads the audit from this table and fails the leg if the table breaks any of these rules:

- The record has exactly one heading `## Audit`, and under it exactly one table.
- The table's header row is exactly:

  ```
  | Round | Commit | Must fix | Should fix | Nice to have | Left out | Clean |
  ```

  followed by the separator row `| :--- | :--- | :--- | :--- | :--- | :--- | :--- |`.
- One row per audit round, in order, numbered 1, 2, 3 and so on, with no round missing and none repeated.
- No blank line inside the table, and no other table row anywhere under `## Audit`.
- **Commit** is the full 40-character SHA, in lower case, of the commit the round ran on.
- **Must fix, Should fix, Nice to have** and **Left out** are whole numbers, 0 or more. Left out is the number of findings the audit said it left out.
- **Clean** is `yes` or `no`. It is `yes` only when the round's triage left nothing to do in this leg: Must fix is 0, Left out is 0, no finding was fixed now and none was filed under the current epic.

The leg can be marked ready only when the last row is clean and its commit is the head of the release branch. A row is never changed after it is written; a later round gets a new row.

## A record in the making

```markdown
Closes #12

**How to merge:** merge with a merge commit.

## What this release does

Readers can export their saved articles as a file, and import one from another reader.

## Tasks

| Issue | Pull request | Review findings |
| :--- | :--- | :--- |
| #13 | #20 | round 1: 2 should fix (fixed now), 1 nice to have (not a problem) |
| #14 | #22 | round 1: 1 must fix (fixed now); round 2: none |

## Audit

| Round | Commit | Must fix | Should fix | Nice to have | Left out | Clean |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 4b9e2c7a1d6f3e8b0c5a9d2f7e4b1c6a8d3f0e52 | 2 | 1 | 3 | 0 | no |
| 2 | a07c3e9b5d1f8a2c6e4b0d9f3a7c5e1b8d2f6a43 | 0 | 1 | 0 | 0 | yes |

## Deferred

- #27, should fix, from audit round 2: the export reads every article before writing the file. Filed under the next phase's epic: the largest library today holds 300 articles.

## Accepted by the owner

None.

## Security

None.

## Checks

(the release tier on the head commit, and the report of `scaffold-check leg --format markdown`)

## Could not check

None.
```
