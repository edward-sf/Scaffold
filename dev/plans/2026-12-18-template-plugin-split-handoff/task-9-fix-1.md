# Task 9, fix round 1: the README

The review (`task-9-review-1.md` in this folder) approved the commit and found no Critical or Important problem. The repository's owner has a standing rule that a wording problem a reader would trip on is fixed when it is found, so these four go in now. All four are in `README.md`; no other file changes.

Since your commit, `c09944a` was pushed to `main`, and its checks ran. `Secret scan` passed. `CodeQL` failed at the step "Perform CodeQL analysis", on `main` and on two pull requests Dependabot opened, with GitHub's message `Code scanning is not enabled for this repository. Please enable code scanning in the repository settings.` The repository is private. Item 4 comes from that.

## To fix

1. **The table and the steps disagree about `CLAUDE.md`.** The table's last row says "Replace both when the project is set up"; step 4 says to replace only `AGENTS.md`. `CLAUDE.md` is the one line `@AGENTS.md` and a project keeps it. Make the row say so: replace `AGENTS.md` when the project is set up; `CLAUDE.md` stays as it is, pointing to it.
2. **The `.editorconfig` row says "no trailing whitespace",** which is not true of Markdown files: the file turns trimming off for `*.md`. Say "no trailing whitespace except in Markdown files".
3. **"One way to run the project from there"** opens a section of its own, where "from there" points at nothing. Write: "One way to run a project created from this template is the `scaffold` plugin for Claude Code, at <https://github.com/edward-sf/Scaffold>." The rest of the paragraph stays.
4. **Nothing tells the owner of a private project that CodeQL may not be able to run.** Add one short paragraph to "How to use it", after the paragraph that begins "GitHub copies files, not settings", saying these three things and no more:
   - CodeQL uploads its results to GitHub's code scanning. GitHub offers code scanning to public repositories and, for private ones, only where GitHub Code Security is enabled.
   - Where it is not offered, the CodeQL run fails with the message `Code scanning is not enabled for this repository`.
   - In that case, remove `.github/workflows/codeql.yml` or make the repository public.

## How to work

- Same clone, `/home/user/scaffold-template`, on `main`, on top of `c09944a`. Run `git status --short --branch` first: the tree should be clean and level with `origin/main`.
- One new commit (do not amend): `docs: correct the README on agent files and editor settings, and say where CodeQL cannot run`, with the same trailer lines as your first commit. Do not push. Do not start any subagent.
- Keep the README under 70 lines and in the style it has.
- Append a section "Fix round 1" to `task-9-report.md` in this folder with the diff of the README (`git diff c09944a HEAD -- README.md`), then reply with the short status.
