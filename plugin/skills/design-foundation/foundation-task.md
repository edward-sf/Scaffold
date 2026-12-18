# The design-foundation task

You implement the rest of a design-foundation sub-issue, after the owner has approved its visual direction and `DESIGN.md` has been written from it. Follow your implementer brief for everything it covers (test-first work, the verification commands, the pull request and its metadata), except where this part says otherwise.

## Before you start

- Check that your Skill tool offers the `impeccable` skill of the `impeccable` plugin. A Skill tool may list it as `impeccable:impeccable`. If it does not offer it, or the skill will not load, stop before writing anything and answer only "`impeccable` could not be loaded: <what happened>". Do not do this task another way.
- Read the sub-issue and its comments. One comment quotes the owner's approving words and links to the direction they approved, posted on the sub-issue as it was shown to them. If no comment quotes the owner's approval, or the branch has no `DESIGN.md` at its root, stop and say so: nothing in this task is done before them.
- Work on the branch you were given, not on a new one: it already holds the root `PRODUCT.md` and `DESIGN.md`. In place of cutting a branch as your brief's section 3 says, take a worktree of it outside the clone (`git fetch origin`, then `git worktree add --detach <a new directory outside the clone> origin/<branch>`), and push with `git push origin HEAD:<branch>`.

## What you do

1. **The owner's answers.** Write each answer the owner gave in the approval comment into the root `PRODUCT.md`, in place of its open decisions. Do not change `docs/PRODUCT.md`, except to add an answer the owner gave at the gate that changes what the product is; write every other answer into the root `PRODUCT.md`. Such a change to `docs/PRODUCT.md` goes in this pull request.
2. **`accessibility`.** Name the standard the product meets, as the sub-issue gives it or the owner named it in the approval comment, in `DESIGN.md` and in the root `PRODUCT.md`.
3. **The sizes.** Write in `DESIGN.md` the sizes each surface ships in, in one list. The evidence job and the interface loop's reviews use that list.
4. **What git keeps of `.impeccable/`.** Commit the files of `.impeccable/` that Impeccable's own documentation says to commit, and ignore the rest. Check the list in the installed version's `init` reference, at the step where it tells the user which files to commit; it may change between versions. In version 4.13.16 the list is `PRODUCT.md` and `DESIGN.md` at the root, and, of `.impeccable/`, `config.json`, `surfaces/`, `design.json`, `live/config.json` and `critique/ignore.md`. Impeccable writes its surface briefs into `surfaces/` as `.md` files, so these lines in `.gitignore` keep exactly those files of `.impeccable/`:

   ```
   .impeccable/*
   !.impeccable/config.json
   !.impeccable/surfaces/
   .impeccable/surfaces/*
   !.impeccable/surfaces/*.md
   !.impeccable/design.json
   !.impeccable/live/
   .impeccable/live/*
   !.impeccable/live/config.json
   !.impeccable/critique/
   .impeccable/critique/*
   !.impeccable/critique/ignore.md
   ```

   Whatever the list says, never commit a screenshot or a critique snapshot. Never add to or change `.impeccable/critique/ignore.md`: `critique` drops every finding it lists. Leave `"reports": {"enabled": false}` in `.impeccable/config.json` as it is.
5. **`evidence`.** Add a job, or steps in a job, that the release tier runs on the release pull request. It starts the product, captures a screenshot of each surface at each size the list in `DESIGN.md` gives, and uploads them as a workflow artifact. It commits nothing. Prefer steps in a job the release tier already runs, so that the checks named in `AGENTS.md` and required by the rulesets stay the same. If no such job exists, add one, and say in your answer that its check is not yet required: the checks the rulesets require are the owner's to change.
6. **Check the surfaces.** Render the surfaces at the sizes they ship in and look at them before you push.

Then open the pull request as your brief says, with `Closes #<sub-issue>`.

## Never

- Do not change the approved direction or `DESIGN.md`'s record of it.
- Do not run `live`, `generate`, `bolder`, `quieter`, `colorize` or `overdrive`.
- Do not commit a screenshot or a critique snapshot.
