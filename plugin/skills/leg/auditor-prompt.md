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

- Audit exactly the commit you were given. In the clone: `git fetch origin release/vX.Y.Z`, then check it out where it changes nothing of the clone's own branch: `git worktree add --detach <a new directory outside the clone> <SHA>`. Audit that directory, and remove it with `git worktree remove` when you are done.
- Run `ponytail-audit` on the repository at that commit.
- Read the numbered invariants in `AGENTS.md` and the security invariants in `SECURITY.md`. Try to break each one, as an attacker or a careless caller would. Each way you find is a finding.

## 3. Give every finding one outcome

`ponytail-audit` puts each finding in one group, must fix, should fix or nice to have, reports at most twenty findings, and says how many it left out. Give each finding exactly one outcome:

1. **Fix now:** a task in this leg. Open a new issue for it under the current epic; it is fixed through its own pull request.
2. **Add to an existing issue:** comment on that issue with the finding, and the round and commit that found it.
3. **Open a new issue:** under the current epic if it must be dealt with in this release, under the later epic otherwise.
4. **Not a problem,** with the reason.

What may not be deferred: a must-fix finding is always fix now, or, if it is a vulnerability in a published version, handed to the orchestrator (section 4). Only should-fix and nice-to-have findings may go to the later epic.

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

```
gh api --method POST repos/OWNER/NAME/issues/<release pull request>/comments -F body=@<comment file>
```

Write the comment file outside the clone. It holds, in this order:

1. `Audit round <N> of release/vX.Y.Z at <full SHA>, with ponytail-audit.`
2. The counts: must fix, should fix, nice to have, and left out (the number `ponytail-audit` said it left out, or 0).
3. Every finding, numbered: its group, a short title, the file and lines, the problem in a sentence or two, and its outcome: "fix now: opened #<issue>", "added to #<issue>", "opened #<issue> under #<epic>", or "not a problem: <reason>". Withheld findings appear only as in section 4.
4. Clean: `yes` only if no finding is fix now, none was filed under the current epic, and none was left out; otherwise `no`, with what kept it from being clean.
5. `Not checked:` every line `ponytail-audit` gave under that heading, or "nothing".

## 6. Your answer

Answer the orchestrator with: the comment's URL; the round, the full SHA, the four counts and clean `yes` or `no`; each finding's number, group and outcome, with any issue's link; the `Not checked:` lines; and, for each withheld finding, its full details: what it is, where, how to reproduce it, which invariant it breaks, and which published versions contain it.

## Never

Do not change code, push, merge, approve, or close anything. Do not post more than one comment. Do not give a finding two outcomes, or none.
