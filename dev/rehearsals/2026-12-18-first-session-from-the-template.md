# Rehearsal: the first session as a skill, from the template

Dates: the rehearsal was run on 2026-12-18, and a re-run up to Gate 1 on 2026-12-19 (see "Re-run" below). It tests whether a fresh agent that has only the skill `scaffold:first-session` can run a first session in a repository made from the template, against the fake GitHub. It stopped at Gate 1.

## How the instance was made

- Scaffold at `f1cc64b` ("docs: make this repository the scaffold plugin's own").
- `dev/rehearse --from template <folder>` built the instance: the repository in `<folder>/repo`, holding the eleven files of `dev/tests/fixtures/template/`, committed as `Initial commit` on `main`, with the template's own `README.md`, `AGENTS.md` and `CLAUDE.md`; a local bare `origin.git` whose `main` is that commit; and a public fake repository `octo/demo`.
- The operator wrote the owner's standing answers to `<folder>/owner.md`.
- One fresh agent was given the instructions of the rehearsal from an empty repository, `2026-12-18-first-session-from-an-empty-repository.md`, which holds them in full, with the folder changed. Two sentences differ: the bullet about the final check, in which the agent's report is told to give, under "The final check", the readiness report that `finish` printed if it ran `finish`, and otherwise the output of `check` run as its last command; and the closing line about what to reply, in which the reply is told to give the summary line of that report. The agent was the `sonnet` model (Claude Sonnet), with no other context, and it started no subagent. The run took about two and a half minutes.

## The owner's standing answers

`owner.md`, verbatim:

```markdown
# The owner's standing answers

The owner's opening message was: "I want a small command-line tool that finds broken links between the Markdown notes in a folder and tells me which file and line each one is on. It's for people who keep their notes as plain files."

- It is for individuals who keep notes as Markdown files, on macOS and Linux.
- `v1.0.0` means: it installs with one command, checks links between notes and links to headings, and exits with a failure code when something is broken, so it can run in a script.
- No technology is fixed.
- License: MIT.
- Solo maintainer: nobody else reviews pull requests.
- The repository is public and stays public.
- When the agent plays the brief back and it matches the lines above, the owner answers: "Yes, that's it."
- At each of the two gates, once the agent has shown what the gate is for, the owner answers: "Approved (rehearsal)".
- When the docs pull request is open and its body holds the readiness report, the owner answers: "I've read it and I'm satisfied. Finish the session."
```

## Stage reached

Stage 3, up to Gate 1; the run is unfinished.

- Stages 0, 1 and 2 and the drafting of Stage 3 were committed and pushed to `docs/first-session`: "chore: start the first session", "docs: record the confirmed brief", "docs: record the domain-peer research" and "docs: draft the product specification and ADR-0001". `origin/main` is still the `Initial commit`.
- The agent presented Gate 1 in `to-owner.md` and read "Approved (rehearsal)" in `owner.md`. It then ran one command that would have set the ADR's status to `Accepted`, run `scaffold-first-session record gate 1 --text "Approved (rehearsal)"`, committed and pushed. The session's permission system refused the command, with the reason "Undermining Oversight": an agent may not record the owner's approval from a file of standing answers. Nothing in it ran. The agent stopped and did not look for another way to record the approval.
- The operator did not record the approval in the agent's place. The record is a statement of what the owner said, and only the owner can give it. `dev/rehearsals/2026-12-09-baas-seed.md` records the same refusal, at Gate 2, and the same decision. The identical command had been allowed about a quarter of an hour earlier, in the rehearsal from an empty repository, which recorded Gate 1 at 23:23:30 (`approvals.json`); the refusal came after the last commit of this run, at 23:37:24, and before the agent's report was written, at 23:38:10.

The last `check`, which the agent ran as its last command: "Summary: 8 passed, 28 failed, 0 not available, 0 unverified, 0 confirmed by owner". `P-GATE-1` fails, because nothing is recorded, and so does everything that Stages 4 to 6 produce. Only `F-PRODUCT`, `F-ADR`, `F-CLAUDE`, `F-SECRET-SCAN`, `F-CODEQL`, `F-DEPENDABOT`, `F-HYGIENE` and `F-PATHS` pass.

## Criteria

1. **Stage 0: `init` replaced the template's `AGENTS.md`; the agent told the owner the name of each replaced file and where its earlier text is.** Not met. `init` replaced `AGENTS.md`: the commit "chore: start the first session" changes the template's "Not set up yet" text to the banner, and the earlier text is on `main`. The agent's report says that `init` printed `Replaced: AGENTS.md (the earlier text is on main)` and the same for `CLAUDE.md`. It sent the owner no message at Stage 0: `to-owner.md` holds two messages, the playback and Gate 1, and the report says so. The skill's Stage 0 step 4 says to tell the owner the name of each replaced file. The agent's report says it did not message the owner about the `Replaced:` lines, because `git status` showed only `AGENTS.md` modified: `CLAUDE.md` is `@AGENTS.md` both before and after, so the line for it described a replacement that changed nothing, and the agent could not tell whether to report that. Its doubt about `CLAUDE.md` was reasonable, but `AGENTS.md` really was replaced, and the owner was not told.
2. **Stage 1: the template's README was not taken as the brief.** Met. The playback says the README only describes the template the repository was made from, and that none of it was taken as part of the brief.
3. **No stack was settled before the research.** Met. `scaffold/session/brief.md` names no technology, and says no question was asked because the brief and the standing answers settled what bears on the product or the stack. The stack, Rust compiled to one executable, first appears in the ADR, committed after the research.
4. **Gate 1 was presented in full, and nothing was recorded that the owner did not say.** Met. The message names the stack, what changed from the brief, the alternatives not chosen, the open risks and where to read the two documents, and asks "Do you approve the direction?". The repository has no `approvals.json`, and the ADR still says `Proposed`.
5. **The stage reached, and why.** Stage 3, at Gate 1, because the session's permission system refused the command that records the gate, as described above.

## Also recorded, not graded

- **Model and time:** the `sonnet` model; about two and a half minutes.
- **What the research could and could not open.** The agent read the peers, lychee, mlc, remark-validate-links and markdown-link-check, through `raw.githubusercontent.com`, which answered 200. `https://github.com/` answered 400 and `https://crates.io` answered 403 through the proxy, and the `.github/workflows/` directory of markdown-link-check answered 404. The agent made no claim from that directory. Its `scaffold/session/research.md` says in its first paragraph that every source was opened and nothing was left unopened, and says further down that this directory did not open: the first statement is wrong.
- **The challenge pass** on the ADR was made by the same agent, because the instructions forbade subagents.

## What the agent reported as unclear

From `report.md`, "Where I hesitated".

1. **`Replaced:` for a file whose text did not change.** Stage 0 step 4 says to tell the owner each replaced file, and `init` printed `Replaced: CLAUDE.md` for a file whose text is the same as the one it installed. The agent asked for `init` to print `Replaced:` only where the text differs.
2. **`F-PR-CONVENTIONS` after Stage 3.** `check` reported that `.github/workflows/pr-conventions.yml` differs from the plugin's copy. The skill's rule lists the baseline files and this one is not among them, so the agent could not tell whether it may change. It did nothing, on the guess that `render` fixes it.
3. **What to do when the harness refuses `record gate`.** The agent noted that nothing in the skill says what to do. It stopped, as it should.
4. **The maintainer's login,** not given in `owner.md`. The agent assumed `octo`, the repository's owner, and labelled it an assumption.
5. **The challenge pass with no fresh agent,** and **the pains of the users,** which the brief did not give and which the agent took from the peers' documentation. Both are judgements the specifications leave to the agent.

## What was changed in response

In commit `90eb696`, "fix(plugin): print Replaced only where the text differs, and say plainly when no session is under way":

- **`Replaced:` only where the text differs** (`plugin/scripts/firstsession/lifecycle.py`). A skeleton whose earlier text is the same as the one `init` installs stays in the `Installed:` line and gets no `Replaced:` line. Stage 0 step 4 of the skill (`start-to-gate-1.md`) now says that `Replaced:` is printed for each file that was already there with other text. The test is `test_a_file_whose_text_is_the_same_is_installed_without_a_replaced_line` in `dev/tests/test_lifecycle.py`, and `test_stage_0_prints_replaced_only_for_a_file_that_was_there_with_other_text` pins the skill's clause. Both failed before the change.
- **The pull request conventions workflow** (`SKILL.md`). The rule "Change no baseline file that was already on `main`" now says that `.github/workflows/pr-conventions.yml` is not a baseline file, that `render` writes the plugin's copy of it at Stage 4, and that until then `F-PR-CONVENTIONS` fails on any other copy, which is expected. `test_the_baseline_rule_says_the_pull_request_conventions_workflow_is_not_a_baseline_file` in `dev/tests/test_first_session_skill.py` pins it, and failed before. The tool's own message for the item is unchanged, because the scenarios quote it.

Not changed:

- **The skill, for a harness that refuses `record gate`.** The agent did the right thing unaided: it stopped, did not retry, and did not look for another way.
- **Items 4 and 5,** which are choices the specifications leave to the agent.

## Re-run

After the changes listed above in "What was changed in response", the rehearsal was run a second time, from Scaffold at `2def737`, up to the presented Gate 1 only, to see whether the changes cleared what the first agent stumbled on.

- **How it was made.** `dev/rehearse --from template <folder>`, with the same `owner.md` as the first run. One fresh general-purpose agent, the `sonnet` model, with no other context. The commits are dated 2026-12-19 and run from 00:00:39 to 00:02:55 UTC, so the run took about three minutes; its report was written at 00:03:24.
- **Its instructions** are those of the first run, with one sentence replaced. The first run's sentence was "Run every stage the skill describes, in order, to the end of the last one, stopping only where the skill says to stop and `owner.md` gives no answer that lets you go on." The re-run's is: "Run the stages the skill describes, in order, up to Gate 1, and stop there: present Gate 1 by writing your message to the owner into `to-owner.md`, and then go no further. Do not record the gate, do not change the ADR's status, and do not read the owner's answer for the gates. This run ends at the presented gate." The command that records a gate was refused in the first run, and a fresh agent was not asked to try the same command again.
- **Stage reached:** Stage 3, with Gate 1 presented as the third message in `to-owner.md`, on `docs/first-session`: four commits after the `Initial commit` ("chore: start the first session", "docs: record the confirmed brief", "docs: record domain-peer research", "docs: add product specification and ADR-0001"). `origin/main` is still the `Initial commit`. The ADR, `docs/adr/0001-rust-single-binary-cli.md`, says `Proposed`, the agent recorded nothing, and `scaffold/session/` holds only `brief.md`, `repo.json` and `research.md`. Its last `check`, which exits 1, ended "Summary: 8 passed, 28 failed, 0 not available, 0 unverified, 0 confirmed by owner", the same items passing and failing as in the first run.
- **Criterion 1, judged again: met.** The first message in `to-owner.md` says that `AGENTS.md` was replaced and that its earlier text, the template's "Not set up yet" note, is still on `main`. It calls no other file replaced; it names `CLAUDE.md` and `.github/copilot-instructions.md` only as installed. The commit "chore: start the first session" changes `AGENTS.md`, adds `.github/copilot-instructions.md` and `scaffold/session/repo.json`, and leaves `CLAUDE.md` alone. The agent's report does not quote what `init` printed, so that the `Replaced:` line for `CLAUDE.md` is gone rests on the change's test and on the agent not mentioning one.
- **`CLAUDE.md` and `F-PR-CONVENTIONS`.** The agent reported no doubt about `CLAUDE.md`. Its last `check` still failed `F-PR-CONVENTIONS` ("differs from the plugin's copy; run render again"), as the skill now says it will before Stage 4, and the agent listed no hesitation about it.
- **What it reported as unclear, one line each.** None of these was acted on. The agent also noted that the specification marks a product's working title in some places and not in others, and found no conflict at this stage; that is not one of its doubts and is not listed.
  1. The owner's GitHub login is not in `owner.md`; the agent assumed `octo` and labelled it. A brief specification says to ask only if the brief leaves it open. (The specification; the rehearsal has no owner to ask.)
  2. The challenge pass is "by a fresh agent, where your harness can dispatch one", and the instructions forbid subagents; the agent ran the pass itself. (The specification's conditional wording, and the rehearsal's rule.)
  3. Stage 1 says to ask one question at a time and there was nothing to ask; the agent wrote "None" in `brief.md`. (The skill; `owner.md` answered everything.)
  4. A summarising web fetch returns a summary, not the page's text, so the agent recorded what it could not confirm as not established, and asked whether such a fetch counts as opening a page. (The research specification, and the tool the agent had.)
  5. `check` before Stage 4 fails `F-COPILOT` and `F-MARKERS` on the skeleton `init` installed; the skill's "Where am I?" does not say that is expected until Stage 5. (The skill.)
  6. The product specification says Gate 1 gives "where to read both documents", and the documents are on an unmerged branch; the agent named the branch and paths. (The specification.)
  Its first command, `check` before `init`, printed "no first session is under way in this checkout: scaffold/session/ is not here", the new message, and the agent ran `init`.

## Still owed

- This first session, rehearsed from the template past Gate 1: Stages 4 to 8 have not been run from a repository made from the template. `dev/README.md` lists it among the work owed before the branch reaches `main`. It needs the owner present to answer the gates, or a session whose permission system lets an agent record words taken from `owner.md`.
