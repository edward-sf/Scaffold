---
name: design-foundation
description: 'Use when a repository whose AGENTS.md states "Workflow conventions: Scaffold 2" has a product with pages or screens and needs its design foundation - the design-foundation sub-issue comes up in a leg, the owner asks to set the look of a product that has no DESIGN.md, or a product with a user interface has no DESIGN.md at its root.'
---

# Laying the design foundation

The design foundation is laid once per product, with Impeccable. It writes `PRODUCT.md` and `DESIGN.md` at the repository's root. Once `DESIGN.md` stands there, the interface loop of `scaffold:leg` is on: a task gate whose diff changes a surface also runs Impeccable's `critique` and `audit` on the surfaces it changes, and every audit round runs them on every surface the release changed.

**The owner approves the visual direction once, up front, in their own words, and you quote those words in the design-foundation sub-issue.** That approval is the one design gate. Nothing else in the interface loop pauses for the owner.

**Who runs it.** The session that can talk to the owner. In a leg, that is the orchestrator, when the design-foundation sub-issue comes up as a task. Outside a leg, it is the session the owner runs this skill in, which starts or resumes the epic's leg with `scaffold:leg` and so becomes its orchestrator. That session runs `init` and `shape`, because both need the owner's answers; it holds the gate; and, right after the approval, it runs `document`, because that is the session in which the direction was shaped. Everything after that is ordinary task work, done by an implementer and reviewed through the task gate like any other task.

## What never happens

These rules hold whatever the deadline, whatever the owner said earlier, and whoever is waiting.

1. **No direction is approved without the owner's words about it.** The owner approves only after you have shown them the direction, in words they write about that direction. None of these is approval: a brief, the sub-issue's scope, or anything the owner said before they saw the direction ("you've got my brief", "don't hold it for me", "sort it out", "pick whatever works"). A card chosen on Impeccable's decision page without words, an emoji or a reaction, words about something else ("looks fine, carry on"), silence and a deadline are not approval either. A brief that already describes a look is something `shape` works from. The owner still has to approve the direction.
2. **No `DESIGN.md` before the approval,** on any branch: not as a draft, and not marked "proposed". `DESIGN.md` at the root is what turns the interface loop on.
3. **Nothing stands in for Impeccable.** If your Skill tool does not offer it, you stop (see "Before anything else"). You do not lay the foundation by hand, from Impeccable's files, or with another skill such as `frontend-design` or a `design:` skill, and you do not have a subagent do any of these in Impeccable's place.
4. **You do not ask the owner what `docs/PRODUCT.md` already answers.** Asking them to "confirm" what the specification says is asking again.
5. **Where the product already ships an interface, the owner chooses** between its present look, recorded with `document`, and a new direction, shaped with `shape`. You put both to them at the gate, whatever you think of the present look.
6. **While the direction waits for the owner, nothing else moves.** In a leg this is a pause. No other task starts, and no surface is built "in the proposed direction" in the meantime.
7. **The commands that change the look itself run only when the owner asks for them:** `live` and `generate`, which need a person in the browser, and `bolder`, `quieter`, `colorize` and `overdrive`.
8. **No screenshot and no critique snapshot is committed, and no report goes to Impeccable's service:** the foundation turns Impeccable's saved reports off.

## Before anything else

Check that your Skill tool offers the `impeccable` skill of the `impeccable` plugin. A Skill tool may list it as `impeccable:impeccable`. If it does not offer it, or the skill will not load, stop. Tell the owner that the `impeccable` plugin must be installed and turned on before the design foundation can go on. In a leg, this is the pause "the leg cannot go on": no other task starts.

Each Impeccable command is that skill loaded with the command as its argument, for example `impeccable` with `init`.

## The sub-issue

**Where the roadmap has one,** it is the sub-issue whose acceptance criteria are the five requirements below. Use it as it is.

**Where there is none,** because the repository's manifest did not say the product has a user interface, open one in the epic the owner names. If the owner named no epic, ask them which one. Write the body the way the first-session tool writes a sub-issue:

```
## Scope
Set the visual direction of <product>'s <pages or screens>, starting with <the first surface>, and record it for every later <page or screen>.

## Acceptance Criteria
- [ ] A PRODUCT.md at the repository root, derived from docs/PRODUCT.md, which stays the source.
- [ ] A visual direction, shaped on <the first surface>, that the owner approves; this issue quotes the owner's approving words.
- [ ] A DESIGN.md at the repository root records the approved direction.
- [ ] The <pages or screens> meet <the accessibility standard, or, where none is named yet: the accessibility standard the owner names>.
- [ ] The release tier captures screenshots of each <page or screen> at the sizes it ships in and keeps them as a workflow artifact; no screenshot is committed.
```

The five lines are the requirements `product_context`, `direction`, `design_system`, `accessibility` and `evidence`, in that order. Where the product already ships an interface, the `direction` line reads: "The owner approves either the present look, recorded with Impeccable's document, or a new visual direction shaped on <the first surface>; this issue quotes the owner's approving words."

Title it `Lay the design foundation`. Give it the maintainer on the `*` line of `.github/CODEOWNERS` as assignee, the `area:` label of its first surface, and the epic's milestone. Then put it under the epic:

- `gh api --method POST repos/OWNER/NAME/issues -f title="Lay the design foundation" -F body=@<file> -f "assignees[]=<login>" -f "labels[]=<label>" -F milestone=<the epic's milestone number>`
- `gh api --method POST repos/OWNER/NAME/issues/<epic>/sub_issues -F sub_issue_id=<the new issue's id>`, where the id is the `id` field GitHub answered with, not the issue's number.

The foundation is always a task of its epic's leg, and in that leg it is the next task: tasks that build or change a surface come after it. Outside a leg, once the sub-issue exists, start or resume that epic's leg with `scaffold:leg`. If the epic the owner named is not the one whose leg is next, tell the owner so, and do not start another epic's leg for it.

## The steps

Comment on the sub-issue with `gh api --method POST repos/OWNER/NAME/issues/<sub-issue>/comments -F body=@<file>`, writing the file outside the clone. GitHub answers with the comment's `html_url`, its link.

1. **The branch.** Cut the task's branch, `<type>/<issue>-lay-the-design-foundation`, with the type from `CONTRIBUTING.md`, from the epic's release branch, in a worktree outside the clone: `git fetch origin`, then `git worktree add -B <branch> <a new directory outside the clone> origin/release/vX.Y.Z`. Work in that directory, and push with `git push -u origin <branch>`.

2. **`product_context`: run `init`.** `docs/PRODUCT.md` is the source. Read it, the README, the ADRs and the sub-issue. Answer yourself every question of `init`'s that they answer: who the users are, their situation and their job, what the product is for, its guarantees, its scope and non-goals, and where it is used.
   - Do not stop for what none of them answers, such as brand assets: write it in `PRODUCT.md` as an open decision, and ask it in the gate's message (step 4), so the foundation has one pause. If nothing is left, ask nothing. `init` wants an answer round before it writes; here the specification gives it.
   - `init` may ask how new pages should start (a build path). Put that question in the gate's message too, or leave it unset. Do not let `init` set up Impeccable's live mode.
   - The root `PRODUCT.md` says that it is derived from `docs/PRODUCT.md`, which stays the source. Never change `docs/PRODUCT.md` to match it.
   - Commit the root `PRODUCT.md` on the branch and push it. Comment on the sub-issue that the product context was derived from `docs/PRODUCT.md`, which stays the source.

3. **`direction`: run `shape`** on the first surface. Give it the brief and `docs/PRODUCT.md` as its answers; anything neither answers goes into the gate's message. `shape` returns a design brief and writes no code. Where Impeccable shows a page of options to choose from, that page is part of the gate's message, not a second question. Impeccable may go on with its own direction when nobody answers that page. Here it does not: the direction waits for the owner.

4. **The gate, the one pause.** Show the owner the direction: the design brief, and any page or image Impeccable made for it. Ask them to approve it, or to say what to change, in their own words. In the same message:
   - **where the product already ships an interface** (pages, templates or stylesheets on the release branch), put the present look beside the shaped direction as the other choice: keeping it, recorded with `document`, is as open to the owner as the new direction, whatever you think of it;
   - **where neither `docs/PRODUCT.md` nor the sub-issue names an accessibility standard,** ask which one the product meets;
   - ask what `init` left open, and say which answers you took from the specification.

   In a leg, this is a pause: post it as `scaffold:leg` posts a pause. Then wait. Until the owner answers, no `DESIGN.md` is written and nothing else moves.
   - **If they ask for a change,** shape again and show them again.
   - **A pick on Impeccable's page of options, with the owner's words** written on the page or in their reply, is an approval. A pick without words is not.
   - **When they approve the new direction or the present look,** first post on the sub-issue the direction exactly as you showed it: the design brief, and a description of any page or image you showed; for the present look, a description of what you showed of it. Then post a second comment that quotes the owner's words exactly, with where and when they wrote them, links to the first comment, and gives their answers to the other questions of that message. In a leg, also post the `Leg resumed` comment.

5. **`design_system`: run `document`, in this session.** On the task's branch, right after the approval, have Impeccable's `document` write `DESIGN.md` at the root:
   - **The present look approved:** `document` records it from the code (its scan mode).
   - **A new direction approved,** whether or not pages already ship: `document` records that direction, not the look the code has now (its seed mode, given `--seed`). Tell it that the owner approved this direction as a replacement, in the words you quoted, so that it records the direction and does not keep the present look. If `document` will not record the new direction that way, stop and tell the owner what Impeccable offered instead. Do not record the present look as the approved one, and do not write `DESIGN.md` by hand.
   - Where `document` asks for names or mood words, answer from the owner's words and the approved direction. Do not ask the owner again.
   - In `.impeccable/config.json`, turn Impeccable's saved reports off: `"reports": {"enabled": false}`. With that set, `critique` and `audit` save nothing and send nothing to Impeccable's service.
   - Commit `DESIGN.md`, whatever sidecar `document` wrote, and `.impeccable/config.json`, and push. Comment on the sub-issue what the foundation set: which mode recorded `DESIGN.md`, and that saved reports are off, which the owner can turn on by setting `reports.enabled` to `true`.

   **If this session ends before `DESIGN.md` is committed,** the session that picks the task up runs `document` the same way. It gives `document` the direction posted on the sub-issue, whole, as the direction to record: a direction the owner has pinned in words, naming the look and the first surface, which Impeccable then takes as settled and does not choose again. The quoted approval is the owner's confirmation of that pin. It does not run `shape` again and does not ask the owner again.

6. **The rest is a task.** On the same branch, dispatch an implementer as `scaffold:leg` does. Add to its prompt the branch's name and one sentence: "This task is the design foundation: also read and follow ${CLAUDE_SKILL_DIR}/foundation-task.md." The implementer writes the owner's answers into `PRODUCT.md`, names the accessibility standard, sets what git keeps of `.impeccable/`, adds the evidence job to the release tier, and opens the pull request with `Closes #<sub-issue>`. The pull request goes through the task gate like any other, so `DESIGN.md` too is reviewed by a fresh reviewer: no task merges on the word of the agent that wrote it. When it merges, `DESIGN.md` stands at the root and the interface loop is on.

## Fixes and the commands that stay with the owner

When the loop's `critique` or `audit` findings are fixed, the fix uses whichever of `polish`, `harden`, `clarify`, `adapt`, `layout` and `typeset` the findings call for. `live`, `generate`, `bolder`, `quieter`, `colorize` and `overdrive` run only when the owner asks for them.

## When you hear yourself think

| Thought | What is true |
| :--- | :--- |
| "The brief already says the look; the owner said not to hold the release for them." | The brief is what `shape` works from, not approval. Show the direction and wait for the owner's words. |
| "I'll write `DESIGN.md` marked 'proposed' so the work can go on." | `DESIGN.md` at the root turns the interface loop on. Nothing is written before the approval. |
| "The next task's logic doesn't need the look; I'll start it while we wait." | The gate is a pause. Tasks run one at a time. |
| "The Impeccable launcher won't run; I'll follow its reference files by hand." | Nothing stands in for Impeccable. Stop and tell the owner. |
| "`frontend-design` can shape a direction just as well." | Same: stop and tell the owner. |
| "Volunteers called the pages dated, so I'll offer two new directions." | Offer the present look too. The owner chooses. |
| "I'll put my reading of the users to the owner so they can just confirm it." | `docs/PRODUCT.md` answers it. Confirming it is asking again. |
| "The owner is at their desk; asking is cheap." | Ask only what the specification does not answer, in the gate's one message. |
| "The implementer can run `document` from the owner's yes." | `document` runs in the session that shaped the direction, or from the direction posted on the sub-issue. |
