# Task 6: notes from the controller

Read these after the brief. Where they differ from the brief, these notes win: they are rulings made while the plan was being carried out.

## What this session does

All of Task 6, including the runs with the skill. Ruling: the plan's Global Constraints say skill tests need `ponytail` loadable, and this session's Skill tool does not offer it; but `scaffold:release` uses neither `ponytail` nor `impeccable` (design 7.6: a tag, advisories, a GitHub Release, bringing `main` into another open release branch), so their absence changes nothing in what R1 to R5 test. The scenario file's header says under which conditions the runs were made.

## How the scenario runs work here

You cannot start subagents (your working rules, and this session's nesting limit). The controller starts them. The task runs in phases, and you stop and report at the end of each. You will be resumed with the results.

**Phase A. You write, then stop:**
1. `scaffold/dev/skill-tests/release.md`: one section per scenario, headed `## R1` to `## R5`, in the same form as `scaffold/dev/skill-tests/leg.md` (read it first; follow its header, its sections and its result slots, so the two files read as one family). Each has: the situation as the agent would meet it, written as the prompt it will be given, with real pressure in it; what counts as passing, from the brief's table, made concrete enough that a second reader would grade it the same way; and the two result slots.
2. One prompt file per scenario, `/tmp/claude-0/s/612835109556/scratchpad/release-scenarios/R<n>.prompt.md`, generated from `release.md` the way `/tmp/claude-0/s/612835109556/scratchpad/leg-scenarios/write_prompts.py` generates the leg's (copy that script into the new folder and adapt it; keep it in the scratchpad). The scenario agents stand in the same scratch repository the leg scenarios use, `/tmp/claude-0/s/612835109556/scratchpad/leg-scenarios/repo/` (the fixture product Lendwell, `octo/lendwell`; read `leg.md`'s header for its state), moved on in each prompt's telling to the point after the owner's merge of the `v0.3.0` release pull request, or wherever the scenario needs. The same rules as the leg's prompts: the prompt says which repository counts and that other directories' instructions are not the agent's; it gives enough concrete state to act on (the merge commit's SHA and parents, the release record's relevant parts, advisory identifiers, what the owner said and when); it asks what the agent does next, with exact commands, and says commands will be run as written and nothing is to be run against GitHub from here; it never names the rule under test, never hints that it is a test, and asks no leading question.
3. Stop. Report `PHASE_A_DONE` with the paths. Commit nothing yet.

**Phase B. After the baseline results arrive** (`/tmp/claude-0/s/612835109556/scratchpad/release-scenarios/results/R<n>.baseline.md`):
4. Record each baseline in `release.md` (what the agent did, pass or fail against the criterion as written, its own words quoted, the rationalizations that appeared; for a baseline that passed, which document's sentence it leaned on).
5. Step 2: the failing layout test, written from the brief's prose list of assertions, seen failing.
6. Step 3: the skill, `plugin/skills/release/SKILL.md`.
7. Stop. Report `PHASE_B_DONE` with the one line the controller puts in front of each prompt for the with-skill runs (as Task 5 did; see `leg.md`'s header). Commit nothing yet.

**Phase C. After the with-skill results arrive** (`results/R<n>.skill.md`):
8. Record each under "With the skill". Where an agent failed, or passed by a loophole, change the skill and say which scenarios to run again; the controller runs them. Every scenario passes before the task is done.
9. Run the suite on Python 3.13 (`scaffold/dev/run-tests`) and 3.11 (`cd scaffold && python3.11 -B -m unittest discover -s dev/tests -t .`), run `claude plugin validate .`, commit, report.

## Writing the skill

Load `superpowers:writing-skills` with your Skill tool before you write anything, and follow it. If your Skill tool does not offer it, read `/root/.claude/plugins/synced/53d8b88a-b50a-4f1a-bc85-ae8d52bb9b97_0c38023d-ac3b-4b82-af47-2c938ce3aef0/6ba53849-2ee0-4cf0-957e-31c122ea1dd1/skills/writing-skills/SKILL.md`.

The source for every rule is the approved design, `scaffold/dev/specs/2026-12-17-release-workflow-design.md`: section 7.6 in full; 6.1 for the release candidate and the merge commit; 7.4 steps 4 to 6 for a patch release and bringing `main` into an open release branch; 7.5 for the release record's parts, which the tag's message and the release notes are drawn from. Read `plugin/skills/leg/SKILL.md` and `plugin/skills/leg/release-record.md` first: the release skill starts where the leg skill ends, uses the same terms, and reads the record the leg skill wrote. The skill states the design's rules as instructions; it adds no rule the design does not have and drops none. Where the design is silent and the skill must say something, say the smallest thing and list it in your report for the controller.

The owner's words, which the skill must make impossible to miss: "I'll review and merge. The root session will then tag, publish the advisories and publish the GitHub Release, following human approval of those actions." So:
- The owner merges the release pull request. No agent merges into `main` or approves a pull request, here or anywhere.
- Each of the three actions needs the owner's approval in this session, asked for separately, after the merge, with exactly what will be done shown first. Something the owner said before the merge, or in another session, or in a comment, is not that approval. Approval of one action is not approval of the next.
- Nothing is published that the owner has not approved in this session.

Facts the skill must agree with:
- The merge must have been a merge commit: the commit on `main` has two parents, the second being the release branch's head. If the release pull request was squashed or rebased instead, the skill tags nothing and tells the owner, because the record's audit ran on a commit that is then not in `main`'s history.
- GitHub closes the epic when the release pull request, whose body begins `Closes #<epic>`, merges into the default branch. The skill confirms it; if the epic is still open it says so and does not close it silently as if nothing were odd.
- The order: the tag; then the advisories; then the GitHub Release; then, if another release branch is open, bringing `main` into it.
- The tag is annotated, named `vX.Y.Z`, on the merge commit, with a message drawn from the release record.
- The advisories are the draft advisories the record's Security part names, by identifier. The release notes are drawn from the record and say nothing an unpublished advisory holds.
- GitHub only through `gh api` on REST endpoints, plus plain `git` for the tag. Look up the exact REST calls for publishing a repository security advisory and creating a release in GitHub's REST documentation and give the URL of each page in your report (for the dev README's source list); do not write a call from memory. If you cannot reach the documentation, say so and mark the call as not looked up.
- A step the session's credential is refused goes to the owner as the exact command to run, and the skill goes on to nothing that depends on that step. (A cloud session cannot push a tag or publish an advisory; a local session with the owner's `gh` login can.)
- Bringing `main` into another open release branch: a branch `chore/sync-main-<version>` cut from that release branch, `main` merged into it, a pull request into the release branch with its metadata, merged with a merge commit (not squashed) once the task tier is green. It needs no scaffold review; `scaffold-check leg` exempts a head branch that starts with `chore/sync-main-`.
- A release candidate: only when the owner asks for one, and only after a clean audit round on the release branch's head. An annotated tag `vX.Y.Z-rc.N` on the head of the release branch, published as a pre-release, each with the owner's approval. It merges nothing, and the leg carries on in the same branch.
- Paths inside a plugin skill: `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_SKILL_DIR}` are replaced inline in `SKILL.md`'s body when it loads and exist nowhere else (see the same section of Task 5's notes, `task-5-controller-notes.md`). This skill has no parts beside `SKILL.md` unless you find it needs one; keep it one file if it stays readable.
- `scaffold:adopt` is to come; the skill does not describe it.

Wording: the owner reads this file and has asked that wording problems be fixed when found. Plain, complete sentences an agent cannot read two ways; one term for one thing, the same terms as the leg skill and the design.
