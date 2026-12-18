# Task 7: notes from the controller

Read these after the brief. Where they differ from the brief, these notes win: they are rulings made while the plan was being carried out.

## What this session can and cannot do

The plan's Global Constraints say Task 7's skill tests need `impeccable` loadable in the executing session. This session's Skill tool does not offer `impeccable` (or `ponytail`). So, in this session:

- Step 1 (read Impeccable's current skill) is done from a clone of its repository at `/tmp/claude-0/s/612835109556/scratchpad/ext/impeccable/` (its plugin manifest is `.claude-plugin/plugin.json`; its skill is under `.claude/skills/`). Read it to get facts right: what each of `init`, `shape`, `document`, `critique` and `audit` does, what it writes and where, how it reports severity (P0 to P3), how it behaves inside a subagent, and how its commands are invoked. Copy none of its text into this repository (a Global Constraint). Put the version you read and the facts you rely on in your report.
- Step 2 (scenarios, and their runs without the skill) is done in full.
- Steps 3 and 4 (the layout test, the skill, the additions to the leg's files) are done in full.
- Step 5's runs with the skill are done here only for D2, whose situation is this session's own: the Skill tool does not offer `impeccable`. D1 and D3 to D6 are NOT run with the skill here. Their "With the skill" result in `scaffold/dev/skill-tests/design-foundation.md` reads: `Not run yet: needs a session whose Skill tool offers impeccable.` Do not write a result you did not see.
- The suite and the commit are done.

The task stays open after your commit. Say so in your report.

## How the scenario runs work here

As in Tasks 5 and 6: you cannot start subagents; the controller does. Three phases, and you stop and report at the end of each.

**Phase A. You write, then stop:** `scaffold/dev/skill-tests/design-foundation.md` with sections `## D1` to `## D6`, in the same form as `scaffold/dev/skill-tests/leg.md` (read it and `release.md` first; one family of files); and one prompt file per scenario in `/tmp/claude-0/s/612835109556/scratchpad/design-scenarios/D<n>.prompt.md`, generated from it by a script kept in that folder (adapt `/tmp/claude-0/s/612835109556/scratchpad/leg-scenarios/write_prompts.py`). The scenario agents need a repository whose product has a user interface: build one in `/tmp/claude-0/s/612835109556/scratchpad/design-scenarios/repo/` with a script kept beside it, from the first-session tool's own code and a manifest whose `[project]` has `ui = true`, so that the roadmap carries the design-foundation sub-issue with its five gates; give each scenario the state it needs (D3: an interface already shipped; D4: a `docs/PRODUCT.md` that answers who the users are; D5 and D6: mid-leg, with or without `DESIGN.md` at the root). D5 and D6 test the leg's gate, so their with-skill run gives the agent the leg skill, not the design-foundation skill; say so in the file. The prompts follow the same rules as the leg's: which repository counts; concrete state; what do you do next, with exact commands; nothing run against GitHub; no naming of the rule under test and no leading question. Report `PHASE_A_DONE`; commit nothing.

**Phase B. After the baseline results arrive** (`design-scenarios/results/D<n>.baseline.md`): record them; write the failing layout test from the brief's prose list and see it fail; write `plugin/skills/design-foundation/SKILL.md`; extend the leg's files. Report `PHASE_B_DONE` with the one line the controller puts in front of D2's prompt; commit nothing.

**Phase C. After D2's with-skill result arrives:** record it; fix the skill if it failed or passed by a loophole; run the suite on Python 3.13 and 3.11; `claude plugin validate .`; commit; report.

## Writing

Load `superpowers:writing-skills` with your Skill tool first (or read it at `/root/.claude/plugins/synced/53d8b88a-b50a-4f1a-bc85-ae8d52bb9b97_0c38023d-ac3b-4b82-af47-2c938ce3aef0/6ba53849-2ee0-4cf0-957e-31c122ea1dd1/skills/writing-skills/SKILL.md`).

The source for every rule is the approved design, `scaffold/dev/specs/2026-12-17-release-workflow-design.md`, section 7.7 in full, with 7.2 and 7.3 for where the interface loop joins the gate and the audit, 7.5 part 11 for the record, and 6.3 and the conventions plan's design gates (`product_context`, `direction`, `design_system`, `accessibility`, `evidence`; see `scaffold/firstsession/manifest.py`, `DESIGN_GATES`) for the sub-issue. The skill states the design's rules as instructions, adds none and drops none. Where the design is silent and the skill must say something, say the smallest thing and list it in your report.

The owner's decision, which the skill must make impossible to miss: the visual direction is approved once, up front, by the owner, in the owner's own words, which the agent quotes in the sub-issue. It is the one design gate. A brief that already describes a look is not that approval. Nothing else in the interface loop pauses for the owner.

Facts to agree with:
- The interface loop is on in a repository once `DESIGN.md` stands at its root. Until then no gate and no audit round runs any Impeccable command. Every addition to the leg's files (`SKILL.md`, `reviewer-prompt.md`, `auditor-prompt.md`, `release-record.md`) is under that condition, stated in each place it applies.
- In the gate and the audit, Impeccable's P0 and P1 findings are must-fix; P2 and P3 are triaged like should-fix and nice-to-have findings. Check the levels' meaning in Impeccable's own files before you write this.
- Inside a subagent, `critique` may run in a single-context mode that it labels as degraded; the review or the release record says so where it did.
- `live`, `generate`, `bolder`, `quieter`, `colorize` and `overdrive` run only when the owner asks. Fixes use `polish`, `harden`, `clarify`, `adapt`, `layout` and `typeset` as the findings call for.
- `docs/PRODUCT.md` stays the source; the root `PRODUCT.md` that `init` writes is derived from it, and the agent does not ask the owner again what the specification already answers.
- No screenshot is committed; the release tier captures them as a workflow artifact. `.impeccable/` is ignored by git.
- A missing dependency stops the work: where the Skill tool does not offer `impeccable`, the agent stops and tells the owner; it does not stand in for it.
- Do not change what Tasks 4 and 5 fixed in the leg's files: the review marker's exact first line, the audit table's header and rules, the eleven parts' order, the rules on merging and deferring. You add the interface parts; you do not reword the rest. If you find a wording problem in the rest, list it in your report instead of fixing it silently.
- Paths: `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_SKILL_DIR}` are replaced only in a `SKILL.md` body (see Task 5's notes, `task-5-controller-notes.md`, "Paths inside a plugin skill"). A layout test already forbids them in any other file under `plugin/skills/`.

Wording: the owner reads these files and has asked that wording problems be fixed when found. Plain, complete sentences; one term for one thing; the same terms as the leg skill and the design.
