# The design-foundation task

You implement the rest of a design-foundation sub-issue, after the owner has approved its visual direction. Follow your implementer brief for everything it covers, except where this part says otherwise: test-first work, the verification commands, the pull request and its metadata. This part adds what is particular to this task.

## Before you start

- Check that your Skill tool offers the `impeccable` skill of the `impeccable` plugin. A Skill tool may list it as `impeccable:impeccable`. If it does not offer it, or the skill will not load, stop before writing anything and answer only "`impeccable` could not be loaded: <what happened>". Do not do this task another way.
- Read the sub-issue and its comments. One comment quotes the owner's approving words, and the direction they approved is the one shown to them just before that comment. If no comment quotes the owner's approval, stop and say so: nothing in this task is done before the approval.
- Work on the branch you were given, not on a new one: it already holds the root `PRODUCT.md`. In place of cutting a branch as your brief's section 3 says, take a worktree of it outside the clone (`git fetch origin`, then `git worktree add --detach <a new directory outside the clone> origin/<branch>`), and push with `git push origin HEAD:<branch>`.

## What you do

1. **`design_system`.** Run Impeccable's `document`, which writes `DESIGN.md` at the repository's root and its sidecar `.impeccable/design.json`.
   - Where the owner approved a new direction, `DESIGN.md` records that direction as it was approved, and nothing else.
   - Where the owner chose the present look, `document` records it from the code as it stands.
   - `document` asks questions about names and mood. Answer them from the approved direction and the owner's words. Do not ask the owner again.
2. **`accessibility`.** Name the standard the product meets, as the sub-issue gives it or the owner named it in the comment that quotes their approval, in `DESIGN.md` and in the root `PRODUCT.md`. Do not change `docs/PRODUCT.md`.
3. **What git keeps of `.impeccable/`.** Commit the files of `.impeccable/` that Impeccable's own documentation says to commit, and ignore the rest. Check the list in the installed version's `init` reference, at the step where it tells the user which files to commit; it may change between versions. In version 4.13.16 the list is `PRODUCT.md`, `DESIGN.md`, `.impeccable/config.json`, `.impeccable/surfaces/`, `.impeccable/design.json`, `.impeccable/live/config.json` and `.impeccable/critique/ignore.md`. For that list, these lines in `.gitignore` keep exactly those files of `.impeccable/`:

   ```
   .impeccable/*
   !.impeccable/config.json
   !.impeccable/surfaces/
   !.impeccable/design.json
   !.impeccable/live/
   .impeccable/live/*
   !.impeccable/live/config.json
   !.impeccable/critique/
   .impeccable/critique/*
   !.impeccable/critique/ignore.md
   ```

   Whatever the list says, never commit a screenshot or a critique snapshot.
4. **`evidence`.** Add a job, or steps in a job, that the release tier runs on the release pull request. It starts the product, captures a screenshot of each surface at each size the product ships in, and uploads them as a workflow artifact. It commits nothing. Prefer steps in a job the release tier already runs, so that the checks named in `AGENTS.md` and required by the rulesets stay the same. If no such job exists and a new required check is needed, say so in your answer: the checks the rulesets require are the owner's to change. List the surfaces and the sizes in one place, so a later task that adds a surface adds it there.
5. **Check the pages.** Render the pages at the sizes they ship in and look at them before you push.

Then open the pull request as your brief says, with `Closes #<sub-issue>`.

## Never

- Do not change the approved direction.
- Do not run `live`, `generate`, `bolder`, `quieter`, `colorize` or `overdrive`.
- Do not commit a screenshot or a critique snapshot.
