# The release record

The release record is the body of the release pull request. You keep it current through the leg: after every task merges, after every audit round, and before the pull request is marked ready. When the owner merges with a merge commit, the record becomes that commit's message, so it is written for a reader who was not there: plain sentences, no shorthand.

It has eleven parts, in this order. From part 3 on, each part begins with its own `##` heading, as in the example below; the heading after `## Audit` is what ends the audit table. A part with nothing in it says so ("None."), except part 11, which appears only where it applies.

1. **`Closes #<epic>`,** alone on the first line. GitHub closes the epic through it when the owner merges.
2. **How to merge:** "Merge with a merge commit." The release branch's history stays in `main` that way.
3. **What the release does,** in a few sentences a user of the product would understand.
4. **Tasks:** one row per merged task pull request: its issue, its pull request, and its review's findings by group and outcome, across every round (for example "round 1: 1 must fix (fixed now), 2 should fix (one fixed now, one filed as #26); round 2: none").
5. **Audit:** the audit table, below.
6. **Deferred:** every finding, from a review or an audit round, that was sent to an issue: the issue, the finding's group (must fix, should fix or nice to have), and the reason given in the triage. An issue opened with no epic, because no later phase exists, is marked "not yet placed".
7. **Accepted by the owner:** every finding the owner accepted by name: the finding's title and place (file and lines, and the review or audit round that reported it), then the owner's words, quoted, with where they said it. Only the owner's words go here; no agent writes an acceptance the owner did not give, and an acceptance covers the finding the owner named, not others like it. An acceptance given before the release pull request existed is the `Leg resumed: the owner answered.` comment on the task pull request that quotes it (`reviewer-prompt.md`, outcome 5, says which comments count); it is moved here when the release pull request opens. No other comment is an acceptance. Reviewers and auditors read this part to give such a finding the outcome "accepted by the owner". Where the accepted finding came from Impeccable's `critique`, you may have an entry for it added to `.impeccable/critique/ignore.md`, quoting the acceptance: open an issue under the current epic that quotes it, and dispatch an implementer for it as for any task; no entry is added without such an acceptance. Such a task merges before the audit's clean round, or afterwards only as a change the owner asks for (rule 5 of the leg). Where the owner chose, at the design foundation's gate, a new look over pages that already ship, you enter that choice here when the foundation's pull request merges: each surface that keeps the previous look until its rebuild, its rebuild issue, and the owner's words from the approval comment on the design-foundation sub-issue, with its link. The entry holds until the rebuild issues it names are closed, in later releases too: when you open a later release's record, copy into it, from the record of the release before it (the body of that release's merged pull request into `main`), each such entry that names a rebuild issue that is still open, with the owner's words and the link, and leave out the surfaces already rebuilt. That entry covers the finding that such a surface still has the previous look (its colours, type, spacing and components differ from `DESIGN.md`), and no other finding on it: a defect that would be one in either look, such as a contrast failure against the named accessibility standard or a layout that breaks at a size `DESIGN.md` lists, is triaged as usual.
8. **Security:** the identifier of each draft security advisory to publish with this release, such as `GHSA-xxxx-xxxx-xxxx`, and nothing else about it.
9. **Checks:** the release tier's state on the head commit, check by check, and the report of `scaffold-check leg` in its Markdown form. Where GitHub offers the repository no rulesets, add the sentence "No ruleset enforced the task tier or the release tier; the orchestrator checked each merge against them." Where the owner confirmed that a ruleset's bypass list is empty because this session could not read it, add "The bypass lists of the rulesets were confirmed empty by the owner, not read." Where an implementer said that a job it added is not yet required by a ruleset, say so here, and tell the owner in your next note.
10. **Could not check:** every "Not checked" line a reviewer or an auditor reported, with the pull request or round it came from.
11. **Interface:** only where `DESIGN.md` stands at the root of the release branch's head commit. It holds a link to the screenshots the release tier kept as a workflow artifact on the head commit; each surface's `critique` heuristic score from the last audit round, with its maximum, beside its score in the previous release record (or "first score" where that record has none), so that the trend is read from the records and not from saved critiques; the number of each audit round in which `critique` ran in its single-context (degraded) mode; and any report a reviewer or an auditor said a helper saved to Impeccable's service, which you also tell the owner in your next note. No screenshot is committed.

A finding handed to you as withheld appears in Tasks and Audit only as "withheld", with no group, and in Deferred only as its public issue's number and "see Security".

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
- **Clean** is `yes` or `no`. It is `yes` only when the round's triage left nothing to do in this leg: Must fix is 0 (a withheld finding counts as must fix; a finding accepted by the owner is not counted), Left out is 0, no finding's outcome was fix now, and no finding was opened as or added to an issue under the current epic.

The leg can be marked ready only when the last row is clean and its commit is the head of the release branch. A row's counts and its Clean value are never changed after they are written; a later round gets a new row. Before writing a row, check it against the rules above: a round reported clean with Must fix or Left out above 0 is not clean; write `no` and dispatch a new auditor.

## A record in the making

```markdown
Closes #12

**How to merge:** merge with a merge commit.

## What this release does

Readers can export their saved articles as a file, and import one from another reader.

## Tasks

| Issue | Pull request | Review findings |
| :--- | :--- | :--- |
| #13 | #20 | round 1: 2 should fix (fixed now), 1 nice to have (not a problem); round 2: none |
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
