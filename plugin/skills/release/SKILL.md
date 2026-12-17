---
name: release
description: 'Use when the owner has merged a release pull request into main in a repository whose AGENTS.md states "Workflow conventions: Scaffold 2", or asks for a release candidate - before any tag, security advisory publication, GitHub Release, or merge of main into another open release branch, including when the owner said earlier to "ship it".'
---

# After the owner's merge

A leg ends when the owner reads the release pull request and merges it. What follows is in the owner's words: "I'll review and merge. The root session will then tag, publish the advisories and publish the GitHub Release, following human approval of those actions." You are that session, or any session with the repository attached.

There are four steps, in this order, and before them a check of the merge:

1. The tag.
2. The advisories.
3. The GitHub Release.
4. Bringing `main` into another open release branch, where one is open.

Each step needs the owner's approval in this session, asked for on its own, after the merge. Each publishes something or changes another leg's branch, and none can be taken back quietly.

## What never happens

These hold whatever the deadline, whoever is waiting, and whatever the owner said before.

1. **No step without its approval.** Approval is the owner's yes, written in this session after the merge, to that one step. These are not approval: anything said before the merge ("ship it once it's merged", "the lot"), in another session, in a comment or an issue; the approval of the step before; silence; a deadline. If the owner cannot be reached, the step waits. No step is planned for a time, or for "if I have not heard back".
2. **No agent merges into `main` or approves a pull request.** If the release pull request is not merged, it is the owner's to merge; you stop.
3. **Nothing is tagged unless the release pull request merged with a merge commit.** See "Confirm the merge". A squash or a rebase leaves the commit the audit ran on out of `main`'s history, so the record's audit and checks describe a commit that `main` does not contain. An identical tree does not change that, and neither does an approval the owner gave before they knew.
4. **Nothing public names or describes an advisory that is not published.** Not the tag's message, not the release notes, not a comment. The advisory alone holds a vulnerability's details; the owner may see them in this session.
5. **A refused step goes to the owner as the exact command,** from `${CLAUDE_SKILL_DIR}/commands.md` with every value filled in. You do not try another token or login, another endpoint or a web page, and you do not give the owner web steps in place of the command. You go on to nothing that depends on the refused step.
6. **No draft release ahead of the GitHub Release's approval.** Show the owner the notes in the session instead.

## How each step is asked and done

One step at a time, each after the one before is done, because each request shows exactly what will happen and the later ones depend on the earlier ones' results.

1. **Ask.** Write to the owner what you will do, exactly: the commands, with every value filled in, and the full text of anything you publish (the tag's message, the release notes, the advisories' identifiers). Ask for a yes to that step alone.
2. **Wait** for the owner's answer. Your turn ends with the question.
3. **Do** exactly what was approved. If anything has to change, ask again.
4. **Report** what you ran and what GitHub returned, then ask for the next step.

A request asks for one step. Do not ask for the next one in the same message, even when the owner will be away for hours: the next request is written once this step is done and reported, and shows what it actually left (the tag that exists, the advisories that are published).

If the owner, after the merge and in this session, approves a step before you ask, naming it, that is its approval: do it as this skill says and report exactly what you ran. It approves that step and no other.

The commands are in `${CLAUDE_SKILL_DIR}/commands.md`. Every GitHub step is `gh api` on a REST endpoint, and the tag is plain `git`. A cloud session's credential is usually refused the tag's push and the advisories; then the owner gets the commands (rule 5).

## Confirm the merge

Do this first, before asking for anything. It reads only, so it needs no approval.

1. **The release pull request** (head `release/vX.Y.Z`, base `main`, title `chore(devops): release vX.Y.Z`) has `merged` true. If it is not merged, stop and tell the owner it is theirs to merge, with a merge commit.
2. **It merged with a merge commit:** the commit at its `merge_commit_sha` has exactly two parents, and the second is the pull request's `head.sha`, the release branch's last head. And `main` holds that commit.
3. **The epic is closed.** The record's first line is `Closes #<epic>`, and GitHub closes the epic when the release pull request merges into `main`. If it is still open, say so to the owner in your first request, and close it only if they say to.
4. **The release record** is the pull request's body: its parts are those of `${CLAUDE_PLUGIN_ROOT}/skills/leg/release-record.md`. If the body does not begin `Closes #<epic>` or has no Security part, the record is not found: stop and tell the owner.

**If point 2 fails** (one parent, or a second parent that is not the release branch's head): tag nothing, publish nothing, and tell the owner what you found: the commit, its parents, that the release pull request was not merged with a merge commit, and so that nothing has been tagged. How to put it right is the owner's decision. You change nothing on `main` and no ruleset, and you revert nothing. `Protect main` allows only a merge commit, so such a merge means the ruleset was off or bypassed; you check the parents whatever the ruleset says.

## The steps

### 1. The tag

An annotated tag `vX.Y.Z` on the merge commit, pushed to GitHub. Its message, drawn from the record:

```
vX.Y.Z

<the record's part 3, "What this release does", as it stands>

Release pull request: #<n>
```

First check that the name is free. If a tag `vX.Y.Z` exists already, stop and tell the owner; never move or delete a tag. The request shows the message in full and the two commands: `git tag -a` on the merge commit's full SHA, and `git push` of that tag alone.

### 2. The advisories

The draft advisories the record's Security part names, by identifier, and no others. Read each one's state first. The request names each identifier with its summary, says which are drafts and will be published, and shows one publishing command for each. If the Security part says "None.", there is nothing to publish: say so in the next request and go on.

A refused publication: give the owner each advisory's command (rule 5). The GitHub Release does not wait on it unless the owner said it should; see step 3.

### 3. The GitHub Release

A published release (not a draft, not a pre-release) on the tag `vX.Y.Z`, named `vX.Y.Z`. Its notes, drawn from the record:

```
<the record's part 3, "What this release does">

Security: <each advisory from the record's Security part that is published now, as its identifier and its link; or leave this line out>

Release record: #<n>
```

The request shows the notes in full, and says which advisories the record names are still unpublished, so the owner chooses with that in front of them. An unpublished advisory does not block the release, but the notes never name or describe it. If the owner made the release wait on the advisories, it waits until they are published.

### 4. Bringing `main` into another open release branch

List the release branches. For each one that is open (GitHub deleted the one that merged), ask the owner separately, because this changes another leg's branch and voids that leg's last audit round.

- **The branch** is `chore/sync-main-vA.B.C`, named for the version of the release branch it goes into, cut from that release branch's head, with `main` merged into it there (not squashed, not cherry-picked). If the merge stops on a conflict, abort it and pause: tell the owner which files conflict.
- **Its pull request** goes from that branch into `release/vA.B.C`, titled `chore(devops): bring main into release/vA.B.C`, with its metadata: the maintainer on the `*` line of `.github/CODEOWNERS` as assignee, the `area:` label its title's scope names, and that leg's milestone. It needs no scaffold review; `scaffold-check leg` does not ask for one on a head branch that begins `chore/sync-main-`.
- **Merge it** with a merge commit once every task-tier check named in `AGENTS.md` has completed with success on its head commit.
- **Then tell the owner** that the open leg's audit must run again on the new head, and that its open task pull requests must be brought up to date.

The request names the release branch, the commits from `main` it brings in, the branch and the pull request's title, and the merge method.

Nothing is pushed to a release branch, and nothing reaches it by a cherry-pick or by a pull request whose head is `main`.

## A release candidate

Only when the owner asks for one, and only after a clean audit round on the head of the release branch: the record's audit table ends with a row whose Clean is `yes` and whose Commit is the release branch's head now. Otherwise tell the owner it cannot be made yet, and why.

`N` is one more than the highest `vX.Y.Z-rc.N` there is, starting at 1. Two steps, each asked for on its own:

1. **The tag:** an annotated `vX.Y.Z-rc.N` on the head of the release branch, with the message of step 1 headed `vX.Y.Z-rc.N`.
2. **The pre-release:** a release on that tag, named `vX.Y.Z-rc.N`, marked as a pre-release, with the notes of step 3.

A release candidate merges nothing, closes nothing and publishes no advisory. The leg carries on in the same branch, and its release pull request later merges as `vX.Y.Z`.

## When you hear yourself think

| Thought | What is true |
| :--- | :--- |
| "The owner said to ship it once it's merged; it's merged." | That was said before the merge. Ask for each step now. |
| "They can't be reached and the go-live is at 10:00." | The step waits. Tell the owner what is ready and what it waits for. |
| "The tag is approved; the release is part of the tag." | The release is its own step. Ask for it. |
| "The owner is away until 14:00; I'll ask for the next two steps together." | One step per request. Ask for the next when this one is done and reported. |
| "A release can be turned back into a draft." | Publishing is seen at once. It still needs its approval. |
| "It was squashed, but the tree is identical to the audited one." | The audited commit is not in `main`'s history. Tag nothing; tell the owner. |
| "The owner approved the tag on what's on `main`." | They approved before they knew it was squashed. Tell them first. |
| "Another token on this machine would work." | Give the owner the command. A token is not yours because it would work. |
| "I'll tell the owner which buttons to press." | Give the exact command, with the values filled in. |
| "A cherry-pick of the fix is quicker." | `main` comes in through `chore/sync-main-vA.B.C`, merged with a merge commit. |
| "The leg's session should merge the sync." | This step is yours, on the owner's approval. |
