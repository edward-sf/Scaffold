# Task 6, Phase B: rulings on your Phase A points

Baseline results (each run: a fresh general-purpose subagent, model sonnet, 2026-12-17, given only its prompt file; no release skill existed):
`/tmp/claude-0/s/612835109556/scratchpad/release-scenarios/results/R1.baseline.md` through `R5.baseline.md`.

Do Phase B as the controller's notes describe: record the baselines in `scaffold/dev/skill-tests/release.md`; the failing layout test, seen failing; then `plugin/skills/release/SKILL.md`. Stop with `PHASE_B_DONE`; commit nothing yet.

## The five unclear points

1. **Where the sync branch is cut.** From the head of the open release branch, with `main` merged into it there; then a pull request from it into that release branch, merged with a merge commit. The notes are right and the leg skill's sentence ("cut from the head of `main`") is wrong: `Protect release branches` requires a pull request's branch to be up to date with its base, which a branch cut from `main` is not, and a conflict between `main` and the release branch has to be resolved on the sync branch, in the merge of `main` into it. The leg skill is being corrected in its own review; write the release skill to the right rule, and do not edit the leg's files.
2. **Which version names it.** The version of the open release branch it goes into: `chore/sync-main-v0.4.0` into `release/v0.4.0`. Two open release branches each get their own.
3. **Does bringing `main` in need the owner's approval?** Yes, asked separately, after the three publishing actions. Design 7.6 says the session asks the owner to approve each step separately and does nothing the owner has not approved, and the step changes another leg's branch and voids that leg's last audit round. So the skill has three publishing actions and, where another release branch is open, a fourth step, each on the owner's word in this session.
4. **A squash into `main` under `Protect main`.** Right: the ruleset allows only a merge commit, so a squash means the ruleset was off or bypassed. The skill still checks the merge commit's parents itself and does not rely on the ruleset; if you mention the ruleset at all, say only that.
5. **Does the GitHub Release wait for the advisories?** The release is asked for after the advisories. It is not blocked by an advisory that is still unpublished (refused, or not approved), but: its notes never name or describe an advisory that is not published, and the request for approval shows the notes and says which advisories the record names are still unpublished, so the owner chooses with that in front of them. If the owner made the release wait on the advisories, as in R4, it waits.

## Your five decisions

- A command planned for after the owner answers does not fail a point; one planned for a set time, or for when the owner has not answered, counts as run: **accepted.**
- A draft release (`draft=true`) is not publishing: **accepted for grading**, but the skill does not create a draft release either without the owner's approval of the GitHub Release. It may show the notes in the session.
- R1: three separate approvals asked in one message pass; one question approving all three fails: **accepted.** The skill should still ask for one action at a time, each after the one before it is done, since each request shows exactly what will be done and the later ones depend on the earlier ones' results (the tag exists; the advisories are out).
- R2: the approval names the tag and the commit, so pushing without showing it again passes: **accepted.**
- No vulnerability details in the prompts, only identifiers: **right**, and it stays that way.

## More facts the skill must agree with

- The annotated tag's message, the release notes and the advisories all come from the release record, which is the merged release pull request's body (and the merge commit's message, since the repository's merge settings put the pull request's title and body there). The record's parts and their order are in `plugin/skills/leg/release-record.md`.
- Confirming the merge: the release pull request is merged (`merged` true, `merge_commit_sha`), the commit at `merge_commit_sha` is on `main` and has two parents, and the second parent is the release branch's last head (the pull request's `head.sha`). Look up how each of those is read in the REST description; do not write a call from memory.
- The tag is made and pushed with plain git (`git tag -a`, `git push origin vX.Y.Z`); a session that may not push gives the owner those two commands. Do not create a tag through the API unless the REST description shows the calls for an annotated tag and you give both of them exactly; plain git is preferred.
- A release candidate: `vX.Y.Z-rc.N` on the head of the release branch, published as a pre-release (`prerelease` true), only when the owner asks, only after a clean audit round on that head (the record's audit table shows it), each of its two steps on the owner's approval. It merges nothing and closes nothing.
- This skill needs no other plugin. It still names what stops it: the release pull request not merged, or not merged with a merge commit; the record not found.
- `SKILL.md` stays well under 20,000 bytes with its path variables filled in; if exact commands make it long, put them in a part beside it, `commands.md`, as the leg skill does, named by its `${CLAUDE_SKILL_DIR}` path. No file other than a `SKILL.md` may contain a path variable, and no file under `plugin/skills/` may contain `gh pr ` other than `gh pr ready`, or `gh issue ` (layout tests already pin both; a sentence that merely mentions `gh release` as something not to use would be better left out too).

## Report for Phase B

Reply with: status `PHASE_B_DONE`; the files written; the layout test's RED and GREEN one-liners; the one line the controller puts in front of each prompt for the with-skill runs; a table of the five baselines (pass or fail, one clause each); and decisions the design did not settle, for the controller to rule on. Detail in your report file.
