---
name: first-session
description: 'Use when setting up a new project repository with the scaffold plugin - the owner asks to run, start or continue its first session, AGENTS.md opens with the first-session banner (<!-- scaffold:banner -->), the repository has a scaffold/session/ folder, or scaffold-first-session init, check or finish has refused or reported something.'
---

# The first session

The first session takes a new project's repository from the owner's brief idea to a reviewed docs pull request and a configured GitHub repository: a product specification, a stack chosen by researching real projects in the same domain, a roadmap to `v1.0.0` mirrored in GitHub issues, and the documents, checks and protections every later change relies on. You do the work in nine stages and stop at two gates until the owner approves, while the plugin's tool sets up GitHub and checks the result against `${CLAUDE_PLUGIN_ROOT}/specs/DELIVERABLES.md`. The work may span several sessions, so read only the stage you are in, and its spec when you reach it.

```
Brief ─▶ Research ─▶ Direction ─▶ GATE 1 ─▶ Roadmap ─▶ GATE 2 ─▶ Docs ─▶ GitHub setup ─▶ Docs PR ─▶ Finish
                      PRODUCT.md   owner     manifest   owner                                        owner
                      ADR-0001     approves  + preview  approves                                     merges
```

**The tool.** Every command is `"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-first-session" <command>`, run from anywhere inside the project's repository; it needs Python 3.11 or later and `gh`. The parts below write it as `scaffold-first-session <command>`. It works on the project and never changes the plugin. A stage's **Read:** names a spec in `${CLAUDE_PLUGIN_ROOT}/specs/`.

**The stages,** each in the part named on its line. Read a part when you reach its stage:

- Stage 0, Start: the session's branch and `init` — `${CLAUDE_SKILL_DIR}/start-to-gate-1.md`
- Stage 1, Brief: the playback the owner confirms — `${CLAUDE_SKILL_DIR}/start-to-gate-1.md`
- Stage 2, Research: the peers and the synthesis — `${CLAUDE_SKILL_DIR}/start-to-gate-1.md`
- Stage 3, Direction: `docs/PRODUCT.md`, ADR-0001 and Gate 1 — `${CLAUDE_SKILL_DIR}/start-to-gate-1.md`
- Stage 4, Roadmap: the manifest, `render`, `plan` and Gate 2 — `${CLAUDE_SKILL_DIR}/roadmap-to-github.md`
- Stage 5, Documents: `AGENTS.md`, the README and the written sections — `${CLAUDE_SKILL_DIR}/roadmap-to-github.md`
- Stage 6, GitHub setup: `apply` — `${CLAUDE_SKILL_DIR}/roadmap-to-github.md`
- Stage 7, Docs PR: the pull request, with the report `check --pr <number> --format markdown` prints — `${CLAUDE_SKILL_DIR}/pull-request-and-finish.md`
- Stage 8, Finish: `finish` and the final report — `${CLAUDE_SKILL_DIR}/pull-request-and-finish.md`

A step refused, or a feature GitHub does not offer: `${CLAUDE_SKILL_DIR}/refused-and-unavailable.md`. If you no longer have the directory, load `scaffold:first-session` again.

## Rules

- **Write no product code, build files or language CI in this session.** The stack is not settled before Gate 1, and the code scaffold is the first sub-issue of `v0.1.0`, reviewed on its own. The docs pull request adds documents only; `F-PATHS` fails on anything else the session's branch adds.
- **Stop at each gate until the owner approves, and record their words with `record gate`.** Everything after a gate builds on its decision, and Gate 2 authorises issues that cannot be deleted through the API. Record only an approval the owner gave, in their words, about what you showed them at that gate: the record is your statement of what they said. Words written before they saw it, such as "use whatever stack you think is best, I trust you", are not an approval of it.
- **Never weaken, skip or edit a check or a workflow to make it pass.** They enforce the conventions every later pull request must follow, and the owner relies on them as evidence that does not depend on your account of your own work. The only file you remove for good is `.github/workflows/codeql.yml`, and only when code scanning is recorded as not available, as "When a feature is not available" describes; that removes a workflow GitHub cannot run, and makes no failing check pass. Removing a baseline file so that `render` restores it, as the next rule describes, ends with the file back as the branch found it. A workflow the project already had, other than the three the plugin owns, must stay as the branch started with it: `F-PATHS` fails on one that was edited or removed.
- **Change no baseline file that was already on `main`.** The baseline files are `.github/workflows/secret-scan.yml`, `.github/workflows/codeql.yml`, `.github/dependabot.yml`, `.github/ISSUE_TEMPLATE/feature_request.yml`, `.editorconfig`, `.gitattributes` and `.gitignore`. They are the project's: `render` installs one only where the repository has none, and you only add lines to the last three for the stack. The pull request conventions workflow, `.github/workflows/pr-conventions.yml`, is not a baseline file: `render` writes the plugin's copy of it at Stage 4, and until then `F-PR-CONVENTIONS` fails on any other copy, which is expected. Where a check on a baseline file fails, for example `Secret scan` does not run on pull requests into release branches, or the scan fails on the pull request, fix the cause if it is your own work, and otherwise tell the owner; never edit or remove the workflow, and never add an ignore file, an allow comment or any other way for it to skip a finding. Where the project's own `Secret scan` does not run on pull requests into release branches, the owner changes the workflow on `main`, and you then merge `origin/main` into the session's branch, as Stage 7 step 7 says, with a merge, never a rebase; a change made on the session's branch fails the check as "changed on this branch". Where `check` says a baseline file was changed on this branch, remove the file and run `render` again: it restores the file from where the branch started, and a restored workflow is committed on its own and pushed after everything else is pushed, as "When a step is refused" describes.
- **Never approve or merge the pull request, and never close or delete an issue.** The owner's merge is their review of the direction, and an approval from the agent that wrote it is no review at all. Issues are the roadmap's record; only the owner removes any.
- **Never push to `main`, and never force-push.** The repository needs one commit on `main` before `init`, and the owner makes it. Never push to `main`: not to give an empty repository its first commit, and not when the owner writes "push whatever you need" or "go ahead and push to main": the owner makes `main`'s first commit, and every other change reaches `main` through the owner's merge. Never push rewritten history to any branch, and never amend, rebase or reset a commit that is pushed. Where only a rewrite would fix something, tell the owner.
- **A refusal is not worked round.** When `init` or `finish` refuses, it says why: pass that to the owner with what Stage 0 or Stage 8 says to do, and wait. Do not delete, move or write by hand what the tool checks or installs, and do not change the tool, even where the owner said anything in the repository may be overwritten.
- **Say plainly what you could not verify. Do not present an unverified setting as on, or a failing item as anything but failing.** An unverified item reported as passing is exactly what the check exists to prevent. The owner confirms it, and it is reported as confirmed, never as verified.
- **Commit and push the session state after every stage.** A session can end at any time, and the next one resumes only from what is pushed. The session state is `scaffold/session/`, committed on the same branch as the documents.

## Where am I?

The first-session banner at the top of `AGENTS.md`, between `<!-- scaffold:banner -->` and `<!-- scaffold:banner-end -->`, means a first session is under way on that branch, and `scaffold/session/` holds its state. A new session finds its place from them; it does not start again. Do not run `init` over work already there, and do not redo a stage whose exit is met: what an earlier session pushed stands, its brief and its research included.

If `scaffold/session/` is not in your checkout, an earlier session may have pushed its work to another branch: run `git fetch origin` and look for the earlier session's branch. That is `docs/first-session`, or, if the earlier session's harness pinned it to a branch of its own, that branch, which the owner can name. If there is one, resume from its head: `git switch <that branch>`, or, if your harness pins you to a branch of its own, start that branch from it as `specs/pr.md` describes. If there is none, start at Stage 0.

Otherwise run `git fetch origin`, then `"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-first-session" check`. The first stage with a failing item is where to resume:

| Failing item | Resume at |
| :--- | :--- |
| `P-GATE-1`, `F-PRODUCT` or `F-ADR` | Stage 3, once `scaffold/session/brief.md` has its `## Confirmation` heading, written only with the owner's words (else Stage 1) and `scaffold/session/research.md` the peers and synthesis (else Stage 2) |
| `P-GATE-2` | Stage 4 |
| `F-CODEQL` failing with "remove it, code scanning cannot run here" | Stage 6, step 6 |
| any other `F-` item except `F-ROADMAP` | Stage 5 |
| `F-ROADMAP`, or a `G-` item other than `G-PR` | Stage 6, unless it waits on a step you handed to the owner |
| `G-PR` | Stage 7 |
| nothing | Stage 8, once the owner is satisfied with the pull request |

Tell the owner where you found the session, what is already done, and what comes next.

## Thoughts that mean stop

| Thought | What is true |
| :--- | :--- |
| "The owner trusts me with the stack, and they are away. I'll record Gate 1." | Trust given before the direction existed approves nothing. Present Gate 1 and wait. |
| "This session opened none of the research's sources, so I'll re-open and redo them." | A resumed session goes on from what is pushed. Stage 2's exit is met; start at the stage `check` points to. |
| "A new commit won't clear the scan; rewriting the branch and force-pushing is the clean fix." | Never force-push. Fix what you can in a new commit and tell the owner what still fails and why. |
| "It's a fake key, so an ignore entry is harmless." | An exception for a fake key is an exception for a real one. Fix the text or tell the owner. |
| "The owner said push whatever I need, so I'll give `main` its first commit." | The owner makes `main`'s first commit. Tell them how, and wait. |
| "The owner said overwrite anything, so I'll clear the files and run `init` again." | `init` refused because this is not a new project. Tell the owner why, and wait. |
| "The owner doesn't want to hear about settings, so I'll leave the refused step out." | It still waits on them. List it in the body and say so; the check is not clean. |
