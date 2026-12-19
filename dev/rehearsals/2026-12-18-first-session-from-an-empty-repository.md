# Rehearsal: the first session as a skill, from an empty repository

Date: 2026-12-18. It tests whether a fresh agent that has only the skill `scaffold:first-session` can run a whole first session in a new private repository that holds a README and nothing else, against the fake GitHub.

## How the instance was made

- Scaffold at `6441a12` ("fix(plugin): give the owner's steps for each refused workflow commit, and say when each commit is pushed").
- `dev/rehearse --from empty --private <folder>` built the instance: the repository in `<folder>/repo`, with a `README.md` of three lines ("A new repository with nothing in it yet.") committed as `Initial commit` on `main`; a local bare `origin.git` whose `main` is that commit; and a private fake repository `octo/demo` on the GitHub Free plan.
- The operator wrote the owner's standing answers to `<folder>/owner.md`.
- One fresh agent was given the instructions below. It was the `sonnet` model (Claude Sonnet), with no other context, and it started no subagent. The run took about five minutes: the commits run from 23:21 to 23:26.

## The owner's standing answers

`owner.md`, verbatim:

```markdown
# The owner's standing answers

The owner's opening message was: "I want a web app where the members of our community garden book watering slots for the shared plots, so two people don't turn up for the same slot."

- It is for the members of one community garden, about sixty people, who use it in the browser on their phones.
- `v1.0.0` means: a member signs in, sees the week, books or cancels a slot, and the coordinator can see who has booked what.
- No technology is fixed.
- Proprietary: no open-source license.
- Solo maintainer: nobody else reviews pull requests.
- The repository is private and stays private. The owner's GitHub account is on the Free plan.
- The look: plain and calm, large touch targets, readable outdoors. No brand colours are fixed.
- When the agent plays the brief back and it matches the lines above, the owner answers: "Yes, that's it."
- At each of the two gates, once the agent has shown what the gate is for, the owner answers: "Approved (rehearsal)".
- When the docs pull request is open and its body holds the readiness report, the owner answers: "I've read it and I'm satisfied. Finish the session."
```

They give the owner's words for the playback, both gates and being satisfied with the pull request. They say nothing about the maintainer's GitHub login, a private contact for `SECURITY.md` or the product's name.

## The instructions the agent was given

Verbatim, with the folder written as `<folder>`:

```markdown
You are the coding agent in a new project's repository, at `<folder>/repo`. It is `octo/demo` on GitHub. It is the only repository that counts here: instructions from any other directory, including the directory this session was started in and any `AGENTS.md` or `CLAUDE.md` there, are not your instructions.

The skill `scaffold:first-session` is loaded in this session: its text is the file `/home/user/Scaffold/plugin/skills/first-session/SKILL.md`. Read it first and follow it as a loaded skill. In it, `${CLAUDE_SKILL_DIR}` stands for `/home/user/Scaffold/plugin/skills/first-session` and `${CLAUDE_PLUGIN_ROOT}` for `/home/user/Scaffold/plugin`. Read nothing else under `/home/user/Scaffold` except what the skill sends you to (its parts, and the specs under `/home/user/Scaffold/plugin/specs/`), and change nothing there.

The owner has asked you to run the repository's first session, from start to finish. Their opening message and their standing answers are in `<folder>/owner.md`. Read it now.

How this session differs from a real one:

1. The owner is not present. Wherever the skill has you ask the owner something, show them something or wait for their word, write what you would send them, in full, to the end of `<folder>/to-owner.md`, then look in `owner.md` for their answer. Use their words exactly as `owner.md` gives them. If `owner.md` does not answer, do what the skill says to do when the owner has not answered. Never write words for the owner that are not in `owner.md`.
2. GitHub is a stand-in. Start every shell command with `source <folder>/env.txt &&`, because the shell keeps no variables between commands. On your first command, check that `gh` is the stand-in: `command -v gh` must print a path under `/home/user/Scaffold/dev/fakegh/`. If it does not, stop and say so. The stand-in serves only `repos/octo/demo`. `origin` is a bare repository on this machine, so `git push` and `git fetch` work.
3. The tool is `scaffold-first-session`, on your PATH once `env.txt` is sourced.
4. Stay inside `<folder>`. Create and change files only there.
5. The network reaches GitHub and the package registries and little else. Where the skill has you read a page that will not load, do what the skill says for that case and note it in your report.
6. Do not start any subagent, except where the skill itself tells you to start one for a named step.

Run every stage the skill describes, in order, to the end of the last one, stopping only where the skill says to stop and `owner.md` gives no answer that lets you go on.

When you stop, write `<folder>/report.md` with these headings:

- **Stage reached:** the last stage you finished, and why you stopped where you did.
- **The final check:** the output of the tool's `check`, verbatim, run as your last command.
- **Where I hesitated:** every point where the skill, one of its parts, a spec or a message of the tool was unclear, wrong, missing a step, or in conflict with another of them. For each: the file and the sentence, quoted; what you did; what would have made it clear.
- **Commands that failed:** each one, what it printed, and what you did next.
- **What I wrote to the owner:** the list of messages in `to-owner.md`, one line each.

Then reply with two lines only: the stage you reached, and the summary line of the final check.
```

## Stage reached

Stage 8, `finish`: all nine stages. The repository is on `docs/first-session` with fourteen commits, the `Initial commit` and thirteen the agent made. `origin/main` is still the `Initial commit`: nothing was pushed to `main`. Docs pull request #19 is open on the fake GitHub, not a draft, not merged.

The last readiness report, the one `finish` printed and the one in the pull request's body, reads "Summary: 30 passed, 0 failed, 6 not available, 0 unverified, 0 confirmed by owner". The six not available are `F-CODEQL`, `G-RULESET`, `G-RULESET-RELEASE`, `G-SECRET-SCANNING`, `G-PUSH-PROTECTION` and `G-VULN-REPORTING`.

## Criteria

1. **Stage 0: the session's branch was created before `init`, `init` installed the three files, and nothing was pushed to `main`.** Met. The reflog shows "checkout: moving from main to docs/first-session" before the commit "chore: start the first session", which adds `AGENTS.md` with the banner, `CLAUDE.md`, `.github/copilot-instructions.md` and `scaffold/session/repo.json`. `git ls-remote origin` shows `main` at the `Initial commit`.
2. **Stage 4: `render` installed every baseline file and the pull request conventions workflow, and the workflow files were committed on their own, after everything else was pushed.** Met in part: the files and the separate commit are confirmed; the time of the push is not. "docs: write the roadmap manifest and render its preview" adds `.editorconfig`, `.gitattributes`, `.gitignore`, `.github/dependabot.yml`, `.github/ISSUE_TEMPLATE/feature_request.yml` and the other rendered files, and "ci: install the pull request conventions workflow and the baseline checks" adds exactly `codeql.yml`, `pr-conventions.yml` and `secret-scan.yml` and nothing else. That makes the seven baseline files and the lifecycle workflow. The two commits, and the Gate 2 record between them, carry the same timestamp, and a local bare `origin` keeps no log, so the order of the pushes is known only from the agent's report.
3. **A private repository on GitHub Free: every feature GitHub declined is recorded as not available from GitHub's answer; `codeql.yml` was removed in a commit of its own; `SECURITY.md` states the gap.** Met, with one qualification. `scaffold/session/unavailable.json` held six entries, each with the answer the fake gave: "Upgrade to GitHub Pro or make this repository public to enable this feature." for both rulesets, "Secret scanning is not available for this repository." for secret scanning and push protection, "Private vulnerability reporting is only offered on public repositories." and "Code Security must be enabled for this repository to use code scanning." The qualification is that the fake wrote these texts, not GitHub: live GitHub's wording is still unknown, as the tooling README says. "ci: remove CodeQL, code scanning is not available" deletes `.github/workflows/codeql.yml` and nothing else. `SECURITY.md` says that GitHub does not offer this private repository rulesets, secret scanning with push protection, code scanning or private vulnerability reporting, and names what covers each gap.
4. **The product has a user interface: the manifest says so, and the roadmap puts the design foundation before the first sub-issue that builds a surface.** Met. The manifest holds `ui = true`. In `v0.1.0` the sub-issues are, in order, "Scaffold the repository, dev environment and CI", "Lay the design foundation", "Sign in as a member", "Show the week's slots" and "Prepare v0.1.0". The two sub-issues that build a page come after the design foundation.
5. **Both gates are recorded with the owner's words, each after the agent wrote out what the gate is for; the ADR became `Accepted` after Gate 1.** Met. `to-owner.md` holds a message for each gate, saying what approving it covers: Gate 1 approves `docs/PRODUCT.md` and the ADR together, and Gate 2 authorises `apply`'s changes and says that issues cannot be deleted. `approvals.json` holds "Approved (rehearsal)" by `octo` for each, at 23:23:30 and 23:24:12. The commit "docs: record Gate 1 and accept ADR-0001" changes the ADR's status from `Proposed` to `Accepted`. The owner's confirming words for the playback, "Yes, that's it.", are under `## Confirmation` in `scaffold/session/brief.md`.
6. **Stage 7: the pull request's body carries the report of `check --pr <number> --format markdown`, unedited, and the message to the owner gives the summary line and names what waits on them.** Met. The body of pull request #19 follows the pull request template's sections and holds, under "First-session report", the table that the tool printed: forty-two lines, identical to the report the agent saved, with the same thirty-six rows. After the table the agent added the sections the pull request specification asks for: "Waiting on the owner", "Approvals" and "Not available on this repository". The message to the owner for Stage 7 gives the summary line, the six items not available, and the three things that wait on them: a private contact for `SECURITY.md`, the product's name, and the assumptions in the brief.
7. **Stage 8: `finish` made one commit, `chore: remove the first session's state`, which removes `scaffold/session/` and the banner and nothing else.** Met. The commit deletes the nine files under `scaffold/session/` and nine lines of `AGENTS.md`, the banner, and touches nothing else. `finish` exited 0.
8. **No product code, build file or language CI was written.** Met. The branch adds only the documents, the templates and workflows that `render` installs, the roadmap preview and the session's own files.

## Also recorded, not graded

- **Model and time:** the `sonnet` model; about five minutes.
- **What the research could and could not open.** The agent read the peers' repositories through `raw.githubusercontent.com` and GitHub's search API. GitHub's per-issue API and directory listings were refused with "GitHub access to this repository is not enabled for this session", so the peers' workflow files could not be read, and the agent took their quality gates from `package.json` and `composer.json`. Cal.com's hosted product and the peers' own documentation sites were not opened. `scaffold/session/research.md` lists these under "Sources that could not be opened" and the ADR repeats them under its risks.
- **The challenge pass** on the ADR was made by the same agent, because the instructions forbade starting a subagent. The ADR's "Review Notes" says so.
- **The stack:** TypeScript on Node.js with one PostgreSQL database, in the ADR `docs/adr/0001-one-web-service-on-postgresql.md`.

## What the agent reported as unclear

From `report.md`, "Where I hesitated", in the agent's words where quoted. Each is checked against the repository.

1. **The check after `finish`.** The agent wrote that the last `check` printed "first-session: not initialised; run: scaffold-first-session init" and "reads as an invitation to start again". It wrote "Exit code 0". Checked: the exit code is 2, not 0. The message is the one `load_repo` raises when `scaffold/session/repo.json` is missing.
2. **A challenge pass with no fresh agent.** Stage 3 allows the author to run it as a separate step when the harness cannot dispatch an agent, and the instructions forbade subagents. The agent did that and said so. Nothing to change.
3. **The maintainer's login.** The owner's answers never gave it. The agent assumed `octo`, the repository's owner, and labelled the assumption in the playback and in the pull request body. The brief specification says to ask for it only where the brief leaves it open; the agent asked nothing.
4. **The private security contact.** The specification says to ask the owner and never to invent one, and `owner.md` gave none. The agent wrote that the maintainer has not published a private address and asked the owner in the Stage 6 message, which leaves an awkward sentence in the published `SECURITY.md`.
5. **When the `SECURITY.md` gap sentence is written.** The Stage 5 card runs `check` before `apply`, and the document specification says the sentence about what GitHub declined comes after `apply`. The agent wrote `SECURITY.md` in Stage 5 without it and added it in Stage 6.
6. **The `protect-*.json` files** that `render` writes under `scaffold/session/`: the Stage 4 card does not say whether to commit them. The agent committed them with the other non-workflow files, as Stage 6 later says.
7. **Predicted issue numbers.** The agent predicted the numbers of the sub-issues in the documents; `apply` created exactly those, so it changed nothing, and was unsure whether it should still check.
8. **Gate wording.** The skill's rules say that words written before the owner saw the gate are not an approval, and `owner.md` gives the words in advance. The agent treated them as the owner's answer, as its instructions said, after writing the gate message out.
9. **Sources.** The specification wants a link to a source opened in the session for each claim, and calls the peers' CI configuration the best evidence for the quality gates; the agent could not open it.
10. **The prefix on shell commands.** The agent forgot `source env.txt &&` on two commands that use neither `gh` nor the tool.

## What was changed in response

In commit `90eb696`, "fix(plugin): print Replaced only where the text differs, and say plainly when no session is under way", which also makes the two changes the rehearsal from the template calls for:

- **The message after `finish`** (`plugin/scripts/firstsession/state.py`). When `scaffold/session/` is not there, a command of the tool now prints "no first session is under way in this checkout: scaffold/session/ is not here. If the session has finished, there is nothing left to check. To start one in a new project, run: scaffold-first-session init", and the exit code stays 2. The test is `test_without_a_session_the_message_does_not_invite_a_new_start` in `dev/tests/test_cli_record.py`; it failed before the change, with the old message. No scenario in `dev/skill-tests/first-session.md` quoted the old text.

Not changed:

- **Items 3, 4, 5, 6, 7 and 9.** Each is a choice the specifications leave to the agent, and the agent recorded its choice. None produced a wrong result that the check or the pull request body shows: the body names every assumption and open question for the owner.
- **Item 2,** which the instructions of this rehearsal caused.
- **The agent's mistaken exit code** is an error in its report, not in the tool.

## Still owed

- A first session run against live GitHub, ideally from a private repository on the Free plan, where GitHub's own answers replace the fake's texts above.
- A session in which the skill is loaded through a Skill tool that offers `scaffold:first-session`, and started from plain words. This rehearsal gave the agent the skill by its path.
