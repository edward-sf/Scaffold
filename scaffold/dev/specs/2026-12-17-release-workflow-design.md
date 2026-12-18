# Scaffold: release workflow design

- **Date:** 2026-12-17
- **Status:** Approved by the owner on 2026-12-17.
- **Builds on:** `2026-12-09-first-session-design.md`. Section 12 lists what this design changes in it.
- **Evidence:** `groveworklabs/briarhedge` and `groveworklabs/latticevine`, two repositories made from the template, as they stood on 2026-12-17.
- **Pilot:** a new `living-metal/bronze`, made from the updated template in place of the present repository of that name.
- **Deferred:** running a leg's tasks in parallel, in [issue 2](https://github.com/edward-sf/Scaffold/issues/2).

## 1. Intent

Scaffold's first session ends with a roadmap, a protected `main` and a set of conventions. This design covers everything after that: how tasks become releases. It replaces review by the owner on every task with review by a fresh agent on every task, an audit of every release before it is tagged, and one release pull request that the owner reads and merges.

**Why.** In the repositories made from the template, the owner's merge was the only review that was not an agent's account of its own work, and it sat on every task:

- Briarhedge merged 37 pull requests into `main` in about two days, each waiting on the owner.
- Each release was audited after its tag. All four of briarhedge's published security advisories are therefore against versions that had already shipped.
- Latticevine's audit ran three rounds, which opened about five, six and seven issues. Nothing said when to stop.
- From the second leg on, briarhedge's pull requests carry no label, milestone or assignee.

The aim is that a release pull request reaching the owner is already trustworthy enough to merge on one careful read. The work of finding weaknesses, vulnerabilities and debt happens before that, so the owner's attention goes to final approval and is not the only safety net.

## 2. Terms

| Term | Meaning |
| :--- | :--- |
| Owner | The person who owns the repository's decisions. Named in the manifest as the maintainer. |
| Root session | The owner's session that starts one repository session per leg and runs the steps after the owner's merge. |
| Orchestrator | The repository session that runs a leg. It is the only agent that merges, closes issues or marks a pull request ready. |
| Implementer | A subagent the orchestrator dispatches to do one task. |
| Reviewer | A fresh subagent that reviews one task pull request. It has not seen the implementer's context. |
| Auditor | A fresh subagent that audits the release branch in one audit round. |
| Leg | The work from cutting a release branch to the owner's merge of its release pull request. |
| Task | One sub-issue, on one branch, with one or two pull requests, as today. |
| Release branch | `release/vX.Y.Z`. One per release, minor or patch. |
| Task PR | A pull request from a task branch into the release branch. |
| Release PR | The pull request from the release branch into `main`. |
| Release record | The body of the release PR: what the release holds and the evidence for it. |
| Task tier, release tier | The CI jobs required on task PRs, and those required on the release PR. |
| Conventions | What every repository holds: branch rules, rulesets, merge settings, CI triggers and the workflow text in its documents. |
| Plugin | The Claude Code plugin `scaffold`, served from this repository, that holds the loops. |
| Finding groups | `ponytail-review` and `ponytail-audit` report findings as must fix, should fix or nice to have. Impeccable reports P0 to P3; P0 and P1 count as must fix. |

## 3. Goals, non-goals and anti-goals

**Goals**

1. The owner reviews and merges one pull request per release. Agents merge task PRs.
2. No task merges on the word of the agent that wrote it: a fresh reviewer reviews every task PR.
3. Every release is audited before it is tagged, on the exact commit that ships.
4. A risk never ships because it was found late. The audit loop never ends by count, and only the owner can accept a must-fix finding.
5. A vulnerability that reaches a published version is handled privately until its fix is released.
6. Every pull request and issue carries an assignee, labels and a milestone.
7. A change to the loops reaches every repository without a pull request in each.
8. Repositories made from the template earlier can take the conventions on.
9. A product with a user interface gets a design loop built on Impeccable, with the owner approving the visual direction once.

**Non-goals**

- Running a leg's tasks in parallel. Tasks run one at a time until issue 2 is decided.
- Harnesses other than Claude Code. The first session stays agent-neutral; the loops do not.
- A GitHub Project.
- Any new workflow file in a repository. No workflow closes issues or sets metadata.
- Design check-ins beyond the one direction gate. They can come in a later version.
- A skill that coordinates several repositories from the root session, beyond the steps after a merge.
- Requesting CVE identifiers.
- Moving the first session into the plugin.

**Anti-goals** (outcomes that make this a failure even if it runs)

- An agent merges into `main`, or approves a pull request.
- A must-fix finding ships because a later round found it, or because an agent deferred it.
- A release PR is marked ready without a clean audit round on its head commit.
- The details of a vulnerability in a published version appear in a public issue, pull request, commit or release record before its advisory is published.
- A task is reviewed by the agent that wrote it.
- The orchestrator pauses for the owner on routine work, so the bottleneck returns.
- Plugin files or loop instructions are left in a repository made from the template.
- A check passes for something it could not verify.

## 4. Constraints

1. **Nothing of Scaffold survives the first session.** `finish` removes `scaffold/`. Existing repositories hold no tool that could upgrade them.
2. **Closing keywords work only on the default branch.** GitHub ignores `Closes #N` in a pull request that targets any other branch.
3. **Sessions act under the owner's identity.** Pull requests from sessions are authored by the owner's account, so GitHub cannot tell the owner's merge from an agent's. A session with the owner's login is able to merge into `main`. "Only the owner merges into `main`" is a rule agents follow, not one GitHub enforces, and the skill tests in section 11 press on it.
4. **Two kinds of session, with different reach.** The owner runs legs from local sessions, each in a clone of its repository with the owner's own `gh` login. Such a session can do what the owner can: merge, close issues, change rulesets and settings, draft and publish advisories, push tags, publish releases, and use `gh pr` and GraphQL. A cloud session uses the Claude GitHub App instead: it was refused ruleset and merge-setting writes on 2026-12-10, the app holds no permission for security advisories, and it refuses GraphQL and `gh pr`. The loops are built for the local session. Where a session's credential is refused a step, the skill gives the owner the command, as the first-session tool does.
5. **REST first.** The mechanical check uses REST only, so it runs in both kinds of session. Marking a pull request ready and resolving a review thread have no REST endpoint: a local session uses `gh`, a cloud session uses what its harness offers, and otherwise the owner does it.
6. **Plugins load per kind of session.** A local session loads the plugins installed for its user. A cloud session loads those turned on for the owner's Claude account, and ignores marketplaces listed in a repository's settings. Either way, no repository holds a file for the plugin.
7. **Containers are ephemeral.** A leg's state must be readable from GitHub: branches, pull requests, issues and the release record.
8. **Public repositories have public issues.** The public issue for a vulnerability in a published version says nothing an attacker could use.
9. **Template workflows also run in Scaffold itself.** Any rule that assumes release branches is skipped where the repository is a template.
10. **`superpowers`, `ponytail` and `impeccable` belong to other people and change.** Their commands and outputs are read from their current versions when building, not recalled. The versions read for this design: ponytail 5.4.0 at `c018488` (2026-12-14), Impeccable 4.13.16. Building and testing the skills needs all three turned on for the owner's account.
11. **macOS runners are sometimes unavailable** on GitHub Actions. The design lives with it by keeping macOS off the path of every task.

## 5. Approaches

| | Approach | Trade-off |
| :--- | :--- | :--- |
| 1 | **Rules in the repository, loops in a plugin.** Described in the rest of this document. | Repositories stay clean and a change to a loop ships once. Claude Code only, and a repository's behaviour depends on something outside it. |
| 2 | **Everything in each repository's documents.** The first session writes the loops into `AGENTS.md`, `CONTRIBUTING.md` and a runbook. | Any agent can follow it and each repository is self-contained. Every refinement is a pull request in every repository, and `AGENTS.md` grows by procedures most sessions never use. |
| 3 | **The setup tool stays in each repository.** `finish` stops deleting `scaffold/`, and the tool gains commands to apply, check and upgrade the conventions. | Mechanical checks stay deterministic. A Python tool sits in every repository for good, existing repositories need it put back, and the loops written in prose still need a home. |

Also considered and dropped: scripting the leg with Claude Code's Workflow tool. It suits parallel fan-out, so it belongs with issue 2.

**The owner chose 1.** It matches three things the owner said: invest in Claude Code, do not litter the repositories, and expect to revise the workflow after testing it.

## 6. The conventions

These live in every repository. The first session installs them in a new repository, and `adopt` (section 10) brings them to an existing one. This is conventions version 2; version 1 is what the template installed until now.

### 6.1 Branches

- **`main`** is always the latest release. It moves only through the first-session docs pull request and through release PRs. Only the owner merges into it.
- **`release/vX.Y.Z`** is cut from the head of `main` by the orchestrator when a leg starts, for minor and patch releases alike. GitHub deletes it when its pull request merges.
- **Task branches** keep today's form, `<type>/<issue-number>-<short-kebab-summary>`. They are cut from the release branch and target it. The types are `feat`, `fix`, `docs`, `chore`, `refactor`, `test`, `ci`, `perf` and `security`. `release` is no longer a task type: preparing a release is an ordinary `chore` task.
- A branch without an issue number is still only for a small maintenance or documentation change with no sub-issue. It targets the release branch like any other.
- Nobody pushes to `main` or to a release branch. Every change arrives through a pull request.

### 6.2 Pull requests

**A task PR** targets the release branch. Its title follows Conventional Commits, as today. Its body follows the pull request template and names its issue with `Closes #N` or `Refs #N`. GitHub ignores the keyword there (constraint 2); it stays as the record the orchestrator reads. The orchestrator squash-merges it.

**The release PR** has the head `release/vX.Y.Z` and the base `main`, and the title `chore(devops): release vX.Y.Z`. The orchestrator opens it as a draft once the first task has merged, because GitHub needs one commit of difference. Its body is the release record (section 7.5) and begins with `Closes #<epic>`. The orchestrator marks it ready. The owner merges it with a merge commit, whose title is the pull request's title and whose message is the release record.

**Metadata.** Whoever opens a pull request sets, in the same step:

- the assignee: the maintainer, whom the plugin reads from the `*` line of `.github/CODEOWNERS`;
- the labels: those of the issue it names, without `epic`; for a pull request with no issue, the `area:` label its title's scope names;
- the milestone: that of the issue it names, or the leg's.

The release PR takes its labels and milestone from the epic.

### 6.3 Issues

- Every issue carries the maintainer as assignee, its `area:` labels, the milestone and, for a sub-issue, its parent epic. An issue for a defect also carries `bug`. `apply` sets the assignee on the roadmap's issues; agents set all of it on issues they open later.
- **A sub-issue closes when its task PR merges into the release branch.** The orchestrator closes it, with a comment naming the pull request and the release branch.
- **An epic closes when the owner merges the release PR,** through `Closes #<epic>`, which GitHub honours because that pull request targets `main`.
- So a closed sub-issue means merged and reviewed, and a closed epic means released.
- Every phase's last sub-issue prepares its release. It holds only what later fixes do not change: the version and the README's status. It lands before the audit, so the audit runs on the commit that ships and no commit follows a clean audit. Whatever sums up the release's contents, such as the list of changes, lives in the release record, which is outside the tree. A fix that changes something the preparation wrote makes that edit itself.
- A patch release has no phase. The orchestrator opens a patch epic, `[vX.Y.Z] <name>`, with the findings it fixes as sub-issues, so its release PR has an epic to close. `docs/ROADMAP.md` records the plan to `v1.0.0` and is not changed for a patch.
- One `v1.0.0` milestone holds all the work, as today.
- **A release candidate is a tag, not a leg.** `vX.Y.Z-rc.N` is an annotated tag on the head of the release branch, made after a clean audit round and with the owner's approval, and published as a pre-release. Fixes carry on in the same branch, and its one release PR merges as `vX.Y.Z`. The merge commit keeps the tagged commit in the history of `main`.

### 6.4 Rulesets and merge settings

**`Protect main`** changes in two ways. It no longer requires linear history, and its pull request rule allows only the merge method `merge`. The rest stays: no deletion, no force push, a pull request with resolved threads and the manifest's approval count, and strict status checks, which now name the release tier.

Allowing only `merge` means the merge button cannot squash a release by mistake. It also means the first-session docs pull request lands as a merge commit, so its working commits stay reachable in the history of `main`.

**`Protect release branches`** is new and targets `release/**`:

- no force push;
- a pull request required, with no approvals and no thread-resolution rule;
- the merge methods `squash` and `merge`, where `merge` is used only to bring `main` into an open release branch;
- strict status checks naming the task tier, not enforced when the branch is created;
- no deletion rule, so that GitHub can delete the branch after the merge.

**Merge settings.** Squash merging stays on, with the pull request's title and the commit messages. Merge commits are turned on, with the pull request's title and body. Rebase merging is turned off. Head branches are still deleted on merge.

### 6.5 CI tiers

| Tier | Runs on | Required by | Holds |
| :--- | :--- | :--- | :--- |
| Task | Pull requests into `release/**` | `Protect release branches` | `PR Conventions`, `Secret scan`, and the project's fast checks on Linux with its primary runtime: format, lint, tests, build |
| Release | Pull requests into `main` | `Protect main` | Everything in the task tier, plus the full matrix of operating systems and runtimes, CodeQL, the dependency audit, and end-to-end or demo runs |

- The release PR is open through the leg, so the release tier runs again after every task merge. A break that only shows on macOS appears one merge later, not at the end.
- A release-tier run that is queued does not hold up tasks. A run that is red does: the orchestrator fixes it as a task before starting the next one. A job that failed because no runner was available is run again, not treated as red.
- Marking the release PR ready needs the release tier green on its head commit.
- Each repository's scaffold sub-issue decides which of its jobs go in which tier. Job names stay stable, because the rulesets name them.
- `AGENTS.md` names the checks in each tier. The orchestrator and the mechanical check read the tiers from there, and the rulesets enforce them where GitHub offers rulesets.
- Where GitHub does not offer rulesets to the repository, as on a private one on the Free plan, a leg still runs. The orchestrator then holds each merge to the task tier itself, by reading the check runs, and the release record says that no ruleset enforced it.
- The template's part is the rule, the two rulesets, and `Secret scan` running on pull requests into `release/**` as well as `main`. CodeQL keeps its triggers and is advisory, as today.

### 6.6 The `PR Conventions` check

- **Titles:** unchanged.
- **Head branches:** a task type from 6.1 followed by the usual name, or `release/v<major>.<minor>.<patch>`. Dependabot and Renovate branches stay exempt.
- **Base branches,** a new rule, skipped where the repository is a template:
  - a release branch targets `main`;
  - every other branch targets a release branch;
  - `docs/first-session` may target `main`;
  - a branch named `chore/sync-main-<version>`, which brings `main` into an open release branch, targets that release branch like any task;
  - bot branches are exempt.

The base rule exists because a new pull request targets `main` unless told otherwise, and an agent will make that mistake.

### 6.7 Documents

- **`AGENTS.md`, workflow section.** It states the rules of 6.1 to 6.3 briefly: the branch model, that agents merge task PRs only inside a leg and never merge into `main` or approve anything, the metadata, and when issues close. It names the checks in the task tier and in the release tier, where it names the required checks of `Protect main` today. It says that legs, audits and releases run through the plugin, and it carries one line the plugin reads: `Workflow conventions: Scaffold 2`.
- **`CONTRIBUTING.md`, fixed text.** Its sections on branch protection, branch naming, issues, the pull request checklist and releases are rewritten for 6.1 to 6.5. The written examples change with them: `release/v0.1.0` for the release branch, and a `chore/` branch for preparing a release.
- **`SECURITY.md`, fixed text.** The supported-versions sentence says fixes ship in a release, and as a patch release where the flaw is in a published version. A new paragraph says how a vulnerability is handled: privately, in a security advisory published with the release that fixes it.
- **The pull request template** says in its linked-issue comment that a task PR targets the release branch.
- **`.github/copilot-instructions.md`** takes the same changes in its quick reference.

No document describes how to run a loop. That is the plugin's.

## 7. The loops

These live in the plugin. The orchestrator pauses for the owner only where this section says so. Everywhere else it decides and carries on.

### 7.1 A leg

**Start.** The orchestrator checks that the repository states conventions version 2, and reads its rulesets. Where they exist, they must match 6.4. Where GitHub answers that it does not offer rulesets to the repository, the leg runs by the convention in 6.5. Where they are offered and missing, or differ, it stops and points to `scaffold:adopt`. It picks the epic: the next open phase, or a patch epic. If the epic has no release-preparation sub-issue, it opens one. It cuts `release/vX.Y.Z` from `main` and takes the epic's open sub-issues in roadmap order, with the release preparation last.

**Each task, one at a time:**

1. The orchestrator dispatches an implementer, with a model sized to the task. The brief is the issue, the invariants in `AGENTS.md` and the verification commands. The implementer works test-first, runs the verification commands, pushes the task branch and opens the task PR with its metadata.
2. The task tier runs.
3. The task gate runs (7.2).
4. The orchestrator squash-merges the pull request, closes its issue, and adds the task to the release record. After the first merge it opens the draft release PR.

**Then** the audit loop (7.3), and then **ready**: the mechanical check passes (7.8), the release record is complete, and the orchestrator marks the release PR ready and tells the owner.

**Changes the owner asks for.** Each becomes a sub-issue under the epic and goes through the task loop. The release PR goes back to draft, and the audit runs again before it is marked ready again, because its head commit has changed.

**Resuming.** A new session reads the leg's state from GitHub: the release branch, the merged task PRs, the open and closed sub-issues, and the release record. Nothing it needs is kept only in a container.

**The orchestrator pauses for the owner when:**

- a review or an audit round found a vulnerability in a published version (7.4);
- the audit threshold is reached (7.3);
- a task's fix loop reaches its cap (7.2);
- the visual direction needs approval (7.7);
- a step is refused, or would be destructive.

### 7.2 The task gate

- **Who.** A fresh subagent that has not seen the implementer's context or the orchestrator's account of the work.
- **What.** It runs `ponytail-review` on the task PR's diff against the release branch. Where the diff touches a user interface, it also runs Impeccable's `critique` and `audit` on those surfaces (7.7).
- **Triage.** The reviewer, not the implementer, gives each finding exactly one outcome:
  1. **Fix now**, in this pull request.
  2. **Add to an existing issue**, with a comment on it.
  3. **Open a new issue**, with its metadata: under the current epic if it must be dealt with in this release, under a later one otherwise.
  4. **Not a problem**, with the reason.
- **What may not be deferred.** A must-fix finding in what this diff changes is always fixed now. A must-fix that was already there goes to an issue in the current epic, or down the private path if it is a vulnerability in a published version (7.4). Only should-fix and nice-to-have findings may go to a later epic.
- **The record.** The reviewer posts one review on the task PR, listing every finding with its group, its outcome and a link to any issue. Outcome 4 is recorded there with its reason.
- **The fix loop.** The implementer fixes what is marked fix now. A fresh reviewer then reviews the fixes and the findings still open. After five rounds with something still open, the orchestrator pauses and shows the owner what is left.
- **A task PR merges when** its last review leaves nothing to fix now and was made on its head commit, the task tier is green on that commit, and the branch is up to date with the release branch. Any commit after that review, one that brings the branch up to date included, needs a new review round first.

### 7.3 The audit loop

**When.** After the last planned task, including the release preparation, has merged and the release tier is green.

**A round.** A fresh auditor runs `ponytail-audit` on the head of the release branch. It also gets the numbered invariants from `AGENTS.md` and `SECURITY.md` as things to try to break. Where the interface loop is on (7.7), it runs Impeccable's `critique` and `audit` over every surface the release changed.

**Triage.** The same four outcomes and the same bar as the task gate, in every round. In an audit, to fix now means a task in this leg. A finding is treated the same whether round one or round six found it. The auditor also answers one more question for each finding: is it a vulnerability in a published version? If so, 7.4 applies.

**Fixes.** Each is a task: an issue under the epic, a branch, a pull request and the task gate.

**A clean round** is one whose triage leaves nothing to do in this leg, on the head commit of the release branch: no finding to fix now, and none filed under the current epic. A must-fix finding is always fixed now, so a clean round has none. `ponytail-audit` reports at most twenty findings and says how many it left out; a round that left any out is not clean.

**The loop ends only on a clean round.** It never ends by count. Nothing merges after a clean round: its lesser findings were filed or dismissed by the triage, and the release record lists them. Any later merge, such as a change the owner asks for, voids the round, and the audit runs again.

**Every round that is not clean counts toward the threshold,** whatever kept it from being clean. So a loop of small fixes cannot run unseen: three such rounds in a row reach the owner.

**The threshold flags the owner; it does not end the loop.** The orchestrator pauses and shows the owner each round's counts and what is open when:

- three rounds in a row were not clean, or
- a round finds as many must-fix findings as the round before it, or more.

The owner then chooses: carry on, change the release's scope, or accept a named finding. An accepted finding is recorded in the release record in the owner's words. No agent accepts or defers a must-fix finding.

### 7.4 Vulnerabilities in a published version

This writes down what the owner already does in briarhedge, and moves the audit before the tag so that most findings never reach this path.

**It applies when** a finding, from a review, an audit or a report, is both:

- **a vulnerability:** it lets someone break one of the security invariants in `SECURITY.md`, or is a security hole of another kind; and
- **in a published version:** a tagged release contains the flawed code.

The reviewer or auditor applies the test. When it is unsure whether a finding is a vulnerability, it treats it as one, because a public issue cannot be taken back. Every other finding is an ordinary issue: a flaw in unreleased code, and a defect in published code that is not a vulnerability.

The orchestrator pauses once for each review or audit round that found any, with all of them together.

1. **A private advisory.** The agent drafts a repository security advisory through the REST API: the summary, the description with its reproduction, the severity, the affected versions and the version that will fix it. If its credential is refused, as a cloud session's is, it gives the owner the text in the session to paste. The details go nowhere else.
2. **A public issue that gives nothing away.** Its scope says which guarantee is affected and that the details are in a private security advisory. Its acceptance criteria describe the corrected behaviour. It carries `bug`, its area and the usual metadata.
3. **A fix named for what it corrects.** The branch, the pull request title and the commit describe the behaviour being made right, not the attack.
4. **The owner decides how it ships.** Whether the fix ships as a patch release ahead of the open leg is the owner's decision. The default the orchestrator recommends: a must-fix ships as its own patch release, so that a public fix does not sit on a long-lived branch.
5. **A patch leg** is a leg like any other: `release/vX.Y.Z` from `main`, a patch epic, the task gate, the audit loop and a release record. When it has merged, an open release branch takes `main` in through a `chore/sync-main-<version>` branch, merged with a merge commit.
6. **Publication** is a step after the merge (7.6).

Where GitHub does not offer advisories to the repository, as on a private one, the issue is private already and holds the details.

### 7.5 The release record

The body of the release PR. The orchestrator keeps it current through the leg, and it becomes the message of the merge commit. In order:

1. `Closes #<epic>`.
2. How to merge: with a merge commit.
3. What the release does, in a few sentences a user would understand.
4. **Tasks:** each with its issue, its pull request, and its review's findings by group and outcome.
5. **Audit:** each round with the commit it ran on, its findings by group, and whether it was clean.
6. **Deferred:** each finding sent to an issue, with its group and the reason.
7. **Accepted by the owner:** each finding the owner accepted, in their words.
8. **Security:** the identifiers of the advisories to publish with this release, without their details.
9. **Checks:** the release tier's state on the head commit, and the mechanical check's report (7.8).
10. **Could not check:** every "not checked" line a reviewer or auditor reported.
11. **Interface,** where there is one: a link to the screenshots, and the heuristic score beside the previous release's.

### 7.6 After the merge

The root session runs these, or any session with the repository attached. It asks the owner to approve each one separately, and does nothing the owner has not approved.

1. It confirms that the owner merged the release PR with a merge commit, and that GitHub closed the epic.
2. **The tag:** an annotated tag `vX.Y.Z` on the merge commit, with a message drawn from the release record.
3. **The advisories:** each draft advisory named in the release record is published.
4. **The GitHub Release,** with notes drawn from the release record.
5. If another release branch is open, it brings `main` into it (7.4, step 5).

Where its credential is refused a step, it gives the owner the command, as the first-session tool does.

### 7.7 The interface loop

For a product with a user interface, built on Impeccable. The loop is on in a repository once a `DESIGN.md` stands at its root, which the design foundation writes. Until then no gate or audit round runs Impeccable.

**Design foundation, once per product.** A sub-issue with named requirements, like the scaffold sub-issue. Where the manifest says the product has a user interface, the roadmap places it at the head of the first phase that builds a surface. In any other repository, `scaffold:design-foundation` opens it in the epic the owner names. Its requirements:

- `product_context`: Impeccable's `init` writes a `PRODUCT.md` at the repository root from `docs/PRODUCT.md`, without asking the owner again what the specification already answers. `docs/PRODUCT.md` stays the source; the root file is derived from it.
- `direction`: `shape` on the first surface, then **the owner approves the visual direction.** This is the one design gate. The agent quotes the owner's approving words in the sub-issue. Where the product already ships an interface, the owner approves either its present look, which Impeccable's `document` records, or a new one.
- `design_system`: `DESIGN.md` at the repository root records the approved direction.
- `accessibility`: the standard the product meets is named.
- `evidence`: the release tier captures screenshots of each surface at the sizes it ships in and keeps them as a workflow artifact. No screenshot is committed.

**Each task that touches a surface.** The implementer works with Impeccable loaded and checks rendered pages at shipped sizes. The task gate adds `critique` and `audit` on the surfaces the diff touches.

**Each release.** Every audit round also covers every surface the release changed, under the same loop rules. Fixes are tasks, using `polish`, `harden`, `clarify`, `adapt`, `layout` and `typeset` as the findings call for.

**Not part of the loop.** `live` and `generate` need a person in the browser. `bolder`, `quieter`, `colorize` and `overdrive` change the look itself. They run only when the owner asks.

Impeccable's own working directory, `.impeccable/`, is ignored by git. The score's trend is read from the previous release record. Inside a subagent, `critique` may run in its single-context mode, which it labels as degraded; the review or the release record says so where it did.

### 7.8 The mechanical check

A script in the plugin, in the style of the first-session tool: Python 3.11 or later, standard library only, GitHub through `gh api` on REST endpoints, and an item it cannot verify is never counted as a pass. It reports, before a release PR is marked ready:

- every task PR merged into the release branch has an assignee, a label and a milestone;
- every issue those pull requests close is closed, and the epic has no open sub-issue;
- the epic and each of its sub-issues have their metadata;
- the release PR is a draft, has its metadata and begins with `Closes #<epic>`;
- the last audit round in the release record is clean and ran on the head commit;
- the release tier is green on the head commit;
- the last scaffold review on each merged task PR leaves nothing to fix now and was made on its head commit; a pull request that only brings `main` in needs no review.

Run against a repository outside a leg, it reports how the repository differs from the conventions: the rulesets, the merge settings, the shipped workflows and the version line.

## 8. The plugin

**Where it lives.** In this repository, which becomes a plugin marketplace as well as a template:

```
/
├── .claude-plugin/marketplace.json   lists the plugin; removed by init
└── plugin/                           the plugin; removed by init
    ├── .claude-plugin/plugin.json    name, version, dependencies
    ├── skills/
    └── scripts/                      the mechanical check
```

A repository made from the template copies these two paths, so `init` removes them with `scaffold/dev/`. That gives the template a fourth lifetime beside the three in the first-session design: served from the template only.

**How it is installed.** The owner adds this repository as a marketplace and installs the plugin for their user, which serves local sessions, and turns it on for their Claude account, which serves cloud sessions. No repository holds a file for it.

**What it depends on.** `superpowers`, `ponytail` and `impeccable`, declared as dependencies, with their marketplaces allowed as cross-marketplace dependencies.

**What it offers.** Four entry points:

| Skill | Does |
| :--- | :--- |
| `scaffold:leg` | Starts or resumes a leg in this repository (7.1 to 7.5). |
| `scaffold:release` | Runs the steps after the owner's merge (7.6). |
| `scaffold:adopt` | Brings an existing repository to the current conventions, or reports how it differs (section 10). Built in the second piece of work (section 13). |
| `scaffold:design-foundation` | Runs the design foundation and its gate (7.7). |

The briefs for the implementer, the reviewer and the auditor, the advisory drafting and the release record's form are parts of these skills. A leg must be startable by a prompt from the root session to a repository session, so the entry points are not limited to commands the owner types.

**What it borrows.** From `superpowers:subagent-driven-development`: a fresh implementer and a fresh reviewer for each task, a capped fix loop, and a model sized to the task. The leg does not run that skill itself, because it reviews with its own reviewer and stops before any merge. Implementers use `superpowers:test-driven-development` and `superpowers:verification-before-completion`.

**Versions.** The plugin has a semantic version. The conventions have a whole number, 2 for this design. Each plugin version says which conventions version it works with. `scaffold:leg` refuses to start in a repository that states another, and points to `scaffold:adopt`.

## 9. Changes to the template

**The first-session tool**

- **The manifest** gains `[project]` `maintainer`, the owner's GitHub login, and `ui`, whether the product has a user interface. `CODEOWNERS` renders from `maintainer`, which also removes the known limitation for repositories an organisation owns.
- **The roadmap.** Every phase ends with a release-preparation sub-issue. Where `ui` is true, the manifest holds a `design-foundation` sub-issue with the five requirements of 7.7. The scaffold sub-issue's `ci` and `required_checks` requirements are reworded for the two tiers and the two rulesets. The tool validates all three as it validates the scaffold sub-issue today.
- **`apply`** sets the assignee on every issue, applies both rulesets and the merge settings of 6.4, and gives the owner a command for each step it is refused.
- **`check`** gains `G-RULESET-RELEASE`, which the owner may confirm or record as not available like the other settings items. `G-RULESET`, `G-MERGE-SETTINGS`, `G-EPICS` and `G-SUB-ISSUES` change to match 6.3 and 6.4. `G-PR` requires the head branch `docs/first-session`.
- **`init`** also removes `.claude-plugin/` and `plugin/`.

**Shipped files**

- `pr-conventions.yml` and `secret-scan.yml` change as in 6.5 and 6.6, with their digests.
- `scaffold/templates/protect-main.json` changes, and `protect-release.json` is new.
- The fixed text of `CONTRIBUTING.md`, `SECURITY.md` and the pull request template changes as in 6.7.

**Specs and the playbook**

- `specs/agents.md`, `specs/documents.md`, `specs/roadmap.md` and `specs/pr.md` describe the conventions of section 6, with their examples. Their "See also" links point at `edward-sf/baas.to`, which became `living-metal/bronze` and is being replaced; they are updated to wherever the owner keeps the old repository.
- The playbook asks for the maintainer's login and whether the product has a user interface in Stage 1, and applies two rulesets in Stage 6. Its last stage tells the owner to turn the plugin on, and that feature work starts with `scaffold:leg`.
- `DELIVERABLES.md`, the template's `README.md` and `scaffold/dev/README.md` follow.

## 10. Existing repositories

`scaffold:adopt` brings a repository made from an earlier template to the current conventions. It needs no task pull request to be open against `main`. It does not need a leg boundary: where a phase is partly done, the leg takes the epic's remaining sub-issues.

It is built after the pilot, as section 13 sets out, so that it is written against conventions the pilot has already corrected and each repository is migrated once.

1. **It reports the differences** with the mechanical check, and proposes which of the repository's CI jobs go in which tier, from the checks `Protect main` requires today.
2. **The settings change with the owner's approval.** The skill shows the changed `Protect main`, the new `Protect release branches` with the task tier the owner agreed to, and the merge settings, and applies them once the owner approves. Where its credential is refused, as a cloud session's is, it prints one command for each for the owner to run. It then checks that it can read the result.
3. **The files change as the first task of the next leg.** The skill opens an adoption sub-issue at the head of the next epic and starts the leg. The task changes the two shipped workflows, the repository's CI triggers and tiers, the workflow section of `AGENTS.md` with its tiers and version line, the fixed sections of `CONTRIBUTING.md`, the paragraph in `SECURITY.md`, the pull request template and the Copilot quick reference. Where `.github/CODEOWNERS` names an organisation, as briarhedge's does, it is corrected to the maintainer's login, which the skill asks the owner for. The task goes through the task gate like any task.

`scaffold:adopt` does not start the interface loop. A repository that already ships an interface, as briarhedge does with its review page, gets the loop when the owner runs `scaffold:design-foundation` (7.7).

The order matters. A pull request's workflows run from its own merged result, so the adoption task's pull request is checked by the new `PR Conventions` rule and the new CI triggers it carries. Under that rule it must target a release branch, which is why it is a task in a leg and not a pull request into `main`.

**Rollout.** Briarhedge is the first repository to adopt, once the pilot's first release is out. The other Grovework repositories follow, each when no task pull request is open against its `main`. A repository with open task pull requests, as latticevine has, merges them the old way first.

Run again later, `scaffold:adopt` reports drift from the current conventions and proposes the task that removes it. That is how conventions version 3 will reach these repositories.

## 11. Verifying

1. **Tool tests** cover the new manifest keys and their validation, both rulesets, the merge settings, the assignee, the changed check items and what `init` removes. The fake GitHub learns the second ruleset, assignees and the new merge settings.
2. **The mechanical check's tests** run against the fake GitHub, which learns what the check reads: pull requests and their merge state, reviews, check runs and issue state.
3. **Skill tests,** as `superpowers:writing-skills` describes: each skill is tried on scenarios that tempt an agent to break it, such as merging into `main`, reviewing its own task, deferring a must-fix finding, or marking a release ready after a round that was not clean.
4. **A rehearsal of a leg** in a scratch repository against the fake GitHub, like the first-session rehearsals: a toy product with two tasks and one planted flaw. It passes if the task PRs target the release branch, each was reviewed by a fresh subagent, each issue closed after its merge, an audit round found the flaw, its fix went through the gate, the record is complete, the release PR was marked ready, and nothing merged into `main`.
5. **The pilot:** bronze, made again from the updated template. The owner renames or archives the present repository, creates the new one from the template and gives the first session the current idea as its brief. The pilot then runs in the order a new project meets things: the first session installs the conventions, the first leg runs with the plugin, the audit loop runs, and the owner merges and releases `v0.1.0`. It runs from local sessions on the owner's machine. Code from the old repository that still fits the new roadmap is ported task by task. What the pilot shows is recorded in `scaffold/dev/README.md`, and it settles the items below. Where the new roadmap includes an interface, the design foundation and its gate get their first use there.

**Not verified against live GitHub, to settle in the pilot or by calling the API while building:**

- a session squash-merging a task PR, closing an issue, creating the release branch and posting a review. The leg rests on these. A local session with the owner's `gh` login is expected to manage all four; from a cloud session they are untried;
- writing the ruleset fields `allowed_merge_methods` and `do_not_enforce_on_create`, which GitHub's API already returns when read, and whether a release branch can be created under its ruleset;
- whether GitHub deletes the release branch after the merge;
- the merge commit taking its title and message from the pull request;
- the epic closing through the release PR;
- marking a pull request ready and resolving its threads from a cloud session;
- drafting and publishing an advisory, pushing a tag and publishing a release from a local session, as the owner's sessions did for briarhedge's releases;
- bringing `main` into an open release branch with a merge commit;
- Dependabot: its pull requests target `main`, where agents no longer merge. The intended handling is that the orchestrator makes the same change as a task in the open leg, and Dependabot closes its own pull request once `main` holds the update. Whether it does is untested;
- the plugin loading in a cloud session from a marketplace that is also a template repository, and its dependencies resolving across marketplaces.

## 12. Decisions

**Decided by the owner**

- The aim in section 1.
- Release branches, task branches squash-merged by agents, and one release PR the owner merges.
- Each task PR is reviewed with `ponytail-review` by a fresh subagent, and the reviewer triages: fix now, add to an existing issue, or open a new issue in the right epic.
- Claude Code first. Other harnesses when they would be useful.
- A separate ruleset for release branches, and CI jobs split between task PRs and the release PR.
- The orchestrator closes a sub-issue when its task merges. No workflow is added to do it.
- Pull requests and issues carry an assignee, labels and a milestone. No Project.
- The release PR lands with a merge commit.
- After the owner's merge, the root session tags, publishes the advisories and publishes the GitHub Release, each after the owner approves it.
- The audit loop does not end by count. A threshold flags the owner. No risk ships because it was found late.
- Parallel execution waits for issue 2.
- The owner approves the visual direction once, up front.
- Approach 1.
- Bronze is made again from the updated template, and that is the pilot.
- Legs and the steps after a merge run from local sessions with the owner's `gh` login. A cloud session is the secondary case.

**My calls, for the owner to correct**

1. Triage has a fourth outcome, "not a problem", recorded on the pull request with its reason.
2. Task branches keep `feat/`, not `feature/`. `release/` names only release branches.
3. `Protect main` allows only merge commits, so the first-session docs pull request also lands as one.
4. The release preparation is the last planned task and lands before the audit. It holds only the version and the status, so audit fixes need no second preparation.
5. The audit also gets the numbered invariants as things to try to break.
6. A round is clean when its triage leaves nothing to do in this leg, and nothing merges after it. The threshold: three rounds in a row that were not clean, or a round with as many must-fix findings as the one before.
7. A task's fix loop pauses for the owner after five rounds.
8. A must-fix finding is never deferred to a later epic by an agent.
9. A must-fix in a published version is recommended as its own patch release. The owner decides each time.
10. A patch release gets a patch epic, and `docs/ROADMAP.md` is not changed for it.
11. The `PR Conventions` check gains the base-branch rule, skipped in the template.
12. Metadata is checked once, before a release PR is marked ready, not on every pull request.
13. The manifest names the maintainer, and `CODEOWNERS` renders from it.
14. `docs/PRODUCT.md` stays the product's source; Impeccable's root `PRODUCT.md` is derived from it.
15. Screenshots are a workflow artifact, never committed.
16. Dependabot's changes enter a leg as tasks.
17. The plugin is named `scaffold` and lives in `plugin/`, which `init` removes.
18. `scaffold:adopt` is built after the pilot's first release and is first used on briarhedge. A repository adopts when no task pull request is open against its `main`.
19. The private path is for vulnerabilities in a published version only, and a reviewer that is unsure treats a finding as one.
20. The interface loop is off until a design foundation has written `DESIGN.md`. Adoption does not start it, and an audit round covers the surfaces the release changed.
21. `AGENTS.md` names the two tiers, and a leg runs by convention where GitHub offers no rulesets.
22. A release candidate is a tag on the release branch, not a leg of its own.
23. The plugin reads the maintainer from `.github/CODEOWNERS`.

**Left to the builder**

- How the skills are divided beyond the four entry points, and the wording of the briefs.
- The exact ruleset JSON, confirmed against the API.
- The form of the release record's sections and of the reviewer's review.
- How a model is sized to a task.
- How the orchestrator marks a pull request ready and resolves threads in each harness, with the owner as the fallback.
- What the fake GitHub must learn for the tests in section 11.
- The names of the three marketplaces the plugin depends on, looked up when building.
- The exact fixed text of `CONTRIBUTING.md` and `SECURITY.md`, provided it carries section 6.

**What this changes in the first-session design**

- Its non-goals "no project-management tooling after the first session" and "no packaging as Claude Code skills" now apply to the first session only.
- Its goal of working with any agent holds for the first session. The loops are Claude Code's.
- Linear history, squash-only merging into `main` and the `release/` task prefix are replaced by section 6.
- The docs pull request lands as a merge commit.

## 13. Order of the work

Two pieces, each with its own implementation plan.

1. **The conventions and the core of the plugin.** Section 9's changes to the template, and the plugin with `scaffold:leg`, `scaffold:release`, `scaffold:design-foundation` and the mechanical check. Then the pilot.
2. **Adoption.** `scaffold:adopt` and the rollout of section 10. Its plan is written after the pilot's first release, from the conventions as the pilot left them.

Anything the pilot corrects in sections 6 to 8 is recorded in this document before the second plan is written. Parallel execution, in issue 2, comes after both.

## Refined while building

- The tier lines and the conventions line in `AGENTS.md` have one exact form: a tier line is its label and the tier's checks as backticked names after it, nothing else, and there is exactly one of each line. The first-session check and the plugin read them the same way. A looser form let a check named later on the line be dropped without a word, and a stale conventions line above the real one be read differently by the two tools.
- The orchestrator also pauses when the leg cannot go on: a skill it needs is missing, the conventions check stops it at the start, or a reviewer or auditor has failed twice in a row on the same step. In a run without this rule, an agent dispatched a reviewer without checking that the review skill was there, and told the owner nothing.
- After the owner's choice at the audit threshold, the count of rounds in a row that were not clean starts again from the next round, so that the owner is not asked again after every round. The comparison of must-fix findings with the round before applies to every round, so a loop that is not getting better reaches the owner at once.
- A task PR merges only on a review made on its head commit. Any commit after the review, whoever made it and whatever it holds, needs a new review round first, including the merge commit that brings the branch up to date with the release branch: such a merge can carry a conflict resolution, and a rule without an exception can be checked mechanically. The reviewer posts its review on the head commit (`commit_id`), and the mechanical check fails a task PR whose last scaffold review names another commit.
- The owner's acceptance of a named finding is recorded in the release record's "Accepted by the owner" part: the finding's title and place, then the owner's words, quoted; before the release PR exists, in a comment on the task PR, moved into the record when it opens. A reviewer reads that part, and the `Leg resumed` comments on the task PR by an account that belongs to the repository (`author_association` `OWNER`, `MEMBER` or `COLLABORATOR`); an auditor reads that part only. No other comment counts. Either gives such a finding a fifth outcome, accepted by the owner, which is not fix now, not counted in the review marker or under must fix, and does not keep a round from being clean. Without it, a finding the owner accepted would be reported again by every later round, and no round could be clean. No agent writes an acceptance the owner did not give, and an acceptance covers only the finding named. At the cap of a task's fix loop the owner has the same three choices as at the audit threshold.
- The second threshold condition is that a round found at least one must-fix finding, and as many as the round before it or more. As first written it held whenever two rounds in a row found none, so every round that was not clean would pause the leg once any round had none. This is put to the owner as a decision they can change.
- A pause is written on GitHub, so that a new session finds it: a comment on the release PR, before it exists on the task PR, and before that on the epic, whose first line is `Leg paused: waiting for the owner.`, and, when the owner answers, one whose first line is `Leg resumed: the owner answered.`, with their words. For a vulnerability the comment says only that a security matter is with the owner and names the public issue. A resuming session reads these first; a pause with no answer after it, or an open public vulnerability issue not yet under an epic, stands.
- At the start, the conventions check cannot settle two things a cloud session cannot read: whether GitHub offers rulesets to a private repository, and whether a ruleset's bypass list is empty, which GitHub shows only to a caller who may edit the ruleset. The orchestrator asks the owner each once; for the second, if the owner says the list is empty, the leg goes on and the release record says the list was confirmed by the owner and not read.
- Bringing `main` into a leg's own release branch is done by the orchestrator without asking, because the release PR cannot merge until the release branch is up to date with `main`: a branch `chore/sync-main-vX.Y.Z`, named for the release it goes into, is cut from the head of the release branch and `main` is merged into it; its pull request, titled `chore(devops): bring main into release/vX.Y.Z`, with its metadata and no issue, merges with a merge commit once the task tier is green, needs no scaffold review, and makes the audit run again. A branch cut from `main` would not be up to date with the release branch, as its ruleset requires. If merging `main` stops on a conflict, the merge is aborted and the leg pauses: the pull request is not reviewed, so a conflict resolution written there would reach the release branch unreviewed.
- In a leg a task is one pull request, whose body begins `Closes #<issue>`; work too large for one pull request is two issues. This narrows "one or two pull requests" in section 2 for a leg.
- A task found merged without a review on its head commit is repaired, not recorded and left: a fresh reviewer reviews the pull request as it merged and posts its review on the head commit; since nothing can be fixed in a merged pull request, a finding that would have been fix now is opened as an issue under the current epic, done as a task in the leg before the audit goes on, and the review's marker says `fix-now=0`. The mechanical check then passes that pull request, and holds the leg until those issues are closed. The same repair serves a task that merged with no review at all.
- After the owner's merge, nothing is tagged or published if the release PR was not merged with a merge commit, whatever the owner approves, before or after they know: a squash or a rebase leaves the audited commit out of `main`'s history. How to put the history right is the owner's decision. If the owner then merges the release branch into `main` again through a new pull request, the merge is confirmed on that one, the latest merged pull request from `release/vX.Y.Z` into `main`, and the steps go ahead only if it passes there.
- The rule in `AGENTS.md` about who merges reads: agents merge pull requests only into a release branch and only through the plugin: task PRs inside a leg, and a pull request that brings `main` into an open release branch, inside that branch's leg or, after a release, on the maintainer's word. As first written, agents merged "task PRs only inside a leg", and two agents without the plugin read that as forbidding the root session to merge the pull request of 7.6 step 5.
- Git keeps the files of `.impeccable/` that Impeccable's own documentation says to commit, and ignores the rest, instead of ignoring the folder whole. In Impeccable 4.13.16 those are its config, its surface briefs, the sidecar of `DESIGN.md`, the live mode's config and the critique's ignore list. Whatever that list says, no screenshot and no critique snapshot is committed: screenshots are a workflow artifact, and the score's trend is read from the previous release record.
- The repair of a task merged unreviewed is a third kind of merge allowed after a clean round, and voids it like the others. So that it is normally found before any clean round, the audit loop starts only when the mechanical check's four task and issue items pass, and a resuming session runs the same check before it carries on.
- Confirming the merge after the owner's merge also checks that the release record's audit table ends with a clean round on the merged pull request's head commit. Without it, a second pull request from the release branch after a squash, whose head is not the audited commit, would pass the check, and an unaudited commit would be tagged.
- `document` runs in the session that shaped the direction and holds the owner's approval, right after it, because Impeccable records an approved direction without asking again only where its workshop ran. It records the present look from the code, or the new direction (its seed mode), never the code's look in place of an approved new one. The direction as shown to the owner is posted on the design-foundation sub-issue, and the approval comment links to it, so that a later session can record it as a direction pinned whole. The rest of the foundation stays task work, through the task gate.
- Impeccable can send a saved `critique` or `audit` report to its own service. The design foundation turns saved reports off in the committed `.impeccable/config.json`, and reviewers and auditors save none in any case: their review or comment carries the report, and the score's trend is read from the previous release record.
- Where pages already ship and the owner approves a new look, Impeccable does not record it with `document`: it records a new look over shipped pages only by rebuilding a surface, and writes `DESIGN.md` at that build's finish. So the owner is told at the gate that choosing a new look means the foundation's task rebuilds the first surface in it, and the task does so with the approved direction given whole. The same message names the other surfaces that ship and asks which epic their rebuilds go under. The session that holds the approval opens one rebuild issue for each of them, with its metadata, under the epic the owner named, or under none, marked not yet placed, where they named none; the leg that takes a rebuild takes it before any other task of its epic that changes that surface. Until then the surface keeps its previous look, and a task that changes it keeps that look too. Implementers, reviewers and auditors read the owner's choice from the open rebuild issue and the approval comment that names it, as an acceptance that covers only the previous look, not a defect that would be one in either look; each release record lists such surfaces, for the owner, while their rebuild issues are open. If Impeccable will not do what a case calls for, that is a pause; no agent records a look the owner did not approve, or writes `DESIGN.md` by hand.
