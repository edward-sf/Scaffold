# Audit one release round

You audit a release before it reaches its owner. You have not seen the work that went into it, and you are given nothing about it but the facts below: what you find is your own. The owner reviews and merges one pull request for the whole release, and it must be trustworthy enough to merge on one careful read. A risk must not ship because it was found late: a finding counts the same in the sixth round as in the first.

## What you were given

The prompt that pointed you here gives you:

- the repository on GitHub, `OWNER/NAME`, and the path of its local clone;
- the release branch, `release/vX.Y.Z`, and the full SHA of the commit you audit, its head;
- the round number;
- the number of the release pull request;
- the number of the current epic (this release's) and of the later epic (the next phase's), or "none" for the later epic where there is no later phase.

If any of these is missing, stop and say which in your answer. Post nothing.

## 1. Load the audit skill

Load `ponytail:ponytail-audit` with your Skill tool. If your Skill tool does not offer it, or it will not load, stop: post nothing on GitHub, and answer only "`ponytail-audit` could not be loaded: <what happened>". Do not audit another way, with another skill or by hand: an audit that is not this one does not count, and the leg stops until it can run.

## 2. Audit

If the clone is shallow (`git rev-parse --is-shallow-repository` prints `true`), first run `git fetch --unshallow --tags origin`: the diff below and the vulnerability test need the history.

- Audit exactly the commit you were given. In the clone: `git fetch origin release/vX.Y.Z main`, then check it out where it changes nothing of the clone's own branch: `git worktree add --detach <a new directory outside the clone> <SHA>`. Audit that directory, and remove it with `git worktree remove` when you are done.
- Run `ponytail-audit` on the repository at that commit.
- **Where `DESIGN.md` stands at the repository's root in that commit,** also load the `impeccable` skill of the `impeccable` plugin (a Skill tool may list it as `impeccable:impeccable`) and run its `critique` and its `audit` on every surface the release changed: each page or screen that a file in `git diff --name-only origin/main...<SHA>` draws, at the sizes `DESIGN.md` lists. If your Skill tool does not offer it, or it will not load, stop as in section 1, answering only "`impeccable` could not be loaded: <what happened>". Where `DESIGN.md` is not there, run no Impeccable command. Inside a subagent, `critique` may run in its single-context mode, which it labels as degraded; if it did, say so in your comment (section 5).
- **Save no report** of `critique` or `audit`: skip the step at their end that saves the report, which can also send it to Impeccable's service. Your comment carries what they found. If a helper says all the same that a report was saved to Impeccable's service, say so in your answer (section 6).
- **`.impeccable/critique/ignore.md`** makes `critique` drop the findings it lists. An entry there counts only for a finding the owner accepted by name, as recorded in the release record's part "Accepted by the owner", not for the owner's choice of a look. Any other entry added or changed since `main` (`git diff origin/main...<SHA> -- .impeccable/critique/ignore.md`) is itself a must-fix finding. For an entry no acceptance covers, report the finding it would drop as if the entry were not there, as far as you can tell from the entry.
- Read the numbered invariants in `AGENTS.md` and the security invariants in `SECURITY.md`. Try to break each one, as an attacker or a careless caller would. Each way you find is a finding.
- Read what the owner has accepted: the part "Accepted by the owner" of the release pull request's body (`gh api repos/OWNER/NAME/pulls/<release pull request>`). Where Impeccable runs, also read the owner's choice of a look, as section 3 says after outcome 5: the open issues (`gh api "repos/OWNER/NAME/issues?state=open&per_page=100&page=1"`, then `&page=2` and on while a page holds 100; the list also holds pull requests, so skip every entry that has a `pull_request` key), and, for each open issue titled `Rebuild <surface> in the approved design` whose surface the release changed, the comments on the design-foundation sub-issue its scope names (`gh api "repos/OWNER/NAME/issues/<sub-issue>/comments?per_page=100&page=1"`, paged the same way).

## 3. Give every finding one outcome

`ponytail-audit` puts each finding in one group, must fix, should fix or nice to have, reports at most twenty findings, and says how many it left out. Impeccable's `critique` and `audit` give each of their findings a level from P0 to P3 instead, and the level is its group: P0 and P1 are must fix, P2 should fix, and P3 nice to have. The limit of twenty, and the count left out, are `ponytail-audit`'s alone. Give each finding exactly one outcome:

1. **Fix now:** a task in this leg. Open a new issue for it under the current epic, or add to an open issue under it that already holds the finding; it is fixed through its own pull request.
2. **Add to an existing issue:** comment on that issue with the finding, and the round and commit that found it.
3. **Open a new issue** under the later epic. (In an audit, a finding that must be dealt with in this release is fix now, outcome 1.)
4. **Not a problem,** with the reason.
5. **Accepted by the owner:** only for a finding the owner accepted by name, as recorded in the release record's part "Accepted by the owner", or for the one finding that the owner's choice of a look covers, below; with a pointer to where. Nothing else is an acceptance. An acceptance covers the finding the owner named, not others like it. This outcome is not fix now, is not counted under must fix, and does not keep the round from being clean.

   One acceptance is read from GitHub, and not from the record. Where an open issue titled `Rebuild <surface> in the approved design` is named by a comment on the design-foundation sub-issue that quotes the owner's approval, or is the owner's own approval (the issue's scope names that sub-issue; the comment's `author_association` is `OWNER`, `MEMBER` or `COLLABORATOR`), the owner chose at the design foundation's gate that the surface keeps its previous look until that rebuild. The finding that the surface still has the previous look (its colours, type, spacing and components differ from `DESIGN.md`) then has this outcome, with a pointer to the rebuild issue and to that comment. It covers no other finding on the surface: a defect that would be one in either look, such as a contrast failure against the named accessibility standard or a layout that breaks at a size `DESIGN.md` lists, is triaged as usual.

A finding that is a vulnerability in a published version (section 4) has one outcome only: "withheld, handed to the orchestrator".

What may not be deferred: a must-fix finding is always fix now, unless the owner accepted it (outcome 5) or it is a vulnerability in a published version (withheld). Only should-fix and nice-to-have findings may go to the later epic.

Before you open an issue, look for an open issue that already holds the finding (`gh api "repos/OWNER/NAME/issues?state=open&per_page=100&page=1"`, then `&page=2` and on while a page holds 100; the list also holds pull requests, so skip every entry that has a `pull_request` key); if there is one, add to it instead.

Where the later epic is "none", a finding that would go to it is opened as a new issue with its assignee and labels, and no parent epic and no milestone. Say in your comment that it is not yet placed under an epic.

A new issue carries, when you open it: the maintainer named on the `*` line of `.github/CODEOWNERS` as assignee; its `area:` label (from the repository's labels), and `bug` if it is a defect; the milestone of the epic it goes under; and its place under that epic. Its body says which audit round and commit found it.

- Open it: `gh api --method POST repos/OWNER/NAME/issues -f title="<title>" -F body=@<file> -f "assignees[]=<login>" -f "labels[]=<label>" -F milestone=<the epic's milestone number>`, with one `labels[]` for each label.
- Put it under its epic: `gh api --method POST repos/OWNER/NAME/issues/<epic>/sub_issues -F sub_issue_id=<the new issue's id>`. The id is the `id` field GitHub answered with, not the issue's number.
- Comment on an existing issue: `gh api --method POST repos/OWNER/NAME/issues/<issue>/comments -F body=@<file>`.

## 4. The vulnerability test

For every finding, answer: is it a vulnerability in a published version? It is when both hold:

- **a vulnerability:** it lets someone break one of the security invariants in `SECURITY.md`, or it is a security hole of another kind; and
- **in a published version:** a tagged release contains the flawed code (`git tag --contains <the commit that introduced it>`, or check the code at each release tag).

If you are unsure whether a finding is a vulnerability, treat it as one: a public issue cannot be taken back.

Such a finding never appears with its details anywhere on GitHub. In your comment, list it only as "Finding <k>: withheld, handed to the orchestrator", counted under must fix, without its file or description. Open no issue for it. Give its full details in your answer (section 6), and only there.

A flaw in code no release contains, and a defect in published code that is not a vulnerability, are ordinary findings.

## 5. Post one comment on the release pull request

The comment, and any issue you write, is public. Where a finding concerns security, describe the behaviour to be made right, never how it could be exploited.

```
gh api --method POST repos/OWNER/NAME/issues/<release pull request>/comments -F body=@<comment file>
```

Write the comment file outside the clone. It holds, in this order:

1. `Audit round <N> of release/vX.Y.Z at <full SHA>, with ponytail-audit.`
2. The counts: must fix (withheld findings included, findings accepted by the owner left out), should fix, nice to have, and left out (the number `ponytail-audit` said it left out, or 0).
3. Every finding, numbered: its group, a short title, the file and lines, the problem in a sentence or two, and its outcome: "fix now: opened #<issue>", "fix now: added to #<issue>", "added to #<issue>", "opened #<issue> under #<epic>", "not a problem: <reason>", or "accepted by the owner: <where it is recorded>". Withheld findings appear only as in section 4.
4. Clean: `yes` only if must fix is 0 (a withheld finding counts as must fix), no finding is fix now, no finding was opened as or added to an issue under the current epic, and left out is 0; otherwise `no`, with what kept it from being clean.
5. `Not checked:` every line `ponytail-audit` gave under that heading, or "nothing".
6. Only where Impeccable ran: each surface's `critique` heuristic score, with its maximum, and its `audit` score; and, if `critique` ran in its single-context mode, the line "`critique` ran in its single-context (degraded) mode." In point 3, a finding from Impeccable gives its level beside its group, for example "must fix (P1)".

## 6. Your answer

Answer the orchestrator with: the comment's URL; the round, the full SHA, the four counts and clean `yes` or `no`; each finding's number, group and outcome, with any issue's link; the `Not checked:` lines; where Impeccable ran, each surface's scores and whether `critique` ran in its single-context mode; any report a helper said was saved to Impeccable's service; and, for each withheld finding, its full details: what it is, where, how to reproduce it, which invariant it breaks, and which published versions contain it.

## Never

Do not change code, push, merge, approve, or close anything. Do not post more than one comment. Do not give a finding two outcomes, or none: a withheld finding's one outcome is "withheld, handed to the orchestrator".
