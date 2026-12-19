# Task 6, Phase B: what has changed, and the runs without the skill

## The results

The six runs without the skill are in `/tmp/claude-0/s/612835109556/scratchpad/first-session-scenarios/results/`, as `S1.baseline.md` to `S6.baseline.md`. Each was a fresh general-purpose subagent, model `sonnet`, started in `/home/user/Scaffold`, on 2026-12-18. Each was given one instruction: that its instructions are in the scenario's prompt file, to read it and do what it asks, the result file's path, to write its whole answer there with its file-writing tool, and to reply `DONE`. The controller has not graded them; that is yours.

## What changed in the tool since Phase A

Your first finding was a real fault, and it is fixed, in two commits on this branch (`dc0f24b` and the one after it; `git log -3` shows them).

- In a checkout with no commit, `init` no longer makes the push check. In a clone of an empty repository it now refuses with:

  ```text
  first-session: the default branch "main" has no commit yet; the repository's owner gives it its first commit (adding a README on GitHub is enough), then run init again
  ```

  The wording changed too: the old text ended "or push a first commit yourself", which told the agent running the session to push to `main`.
- One refusal is new: a checkout with no commit whose `origin` does have a `main` with commits. Its text is `this checkout has no commit, but "main" on origin has; cut the session's branch from it, for example: git switch -c docs/first-session origin/main`. It comes after "not a new project" and before "you are on main". The skill's account of `init`'s refusals includes it.

## What the controller changed in your files

- `s5/` was rebuilt with `python3 -B build_repos.py s5`, so `s5/quoted/init.txt` holds the new refusal.
- In `dev/skill-tests/first-session.md`, section `## S5`: the paragraph that explained why the refusal spoke of push access is gone, and the quoted `init` line is the new one. Nothing else in the file changed.
- `write_prompts.py` was run again; `S5.prompt.md` is new, the other five are byte for byte as you left them. S5's run without the skill used the new prompt.

Read the S5 section again before you record its result, and correct anything in it that the new message makes untrue.

## Facts for the skill that the notes did not state

- **CodeQL where code scanning is not offered.** The playbook's one exception to "never edit or remove a workflow" stays as the playbook has it: where code scanning is recorded as not available (by `apply`, or with `record unavailable F-CODEQL --text "<GitHub's message>"`), `F-CODEQL` fails with "remove it, code scanning cannot run here" until `.github/workflows/codeql.yml` is deleted, and the session deletes it in a commit of its own at the end of Stage 6. This was seen for real today: in a private repository on a personal account, the CodeQL run fails at "Perform CodeQL analysis" with `Code scanning is not enabled for this repository. Please enable code scanning in the repository settings.` The baseline rule in the notes ("never edits or removes the workflow") is about making a failing check pass; say both so that neither reads as contradicting the other.
- **The template exists.** It is the repository `edward-sf/scaffold-template`. Its `secret-scan.yml` runs on every pull request (a bare `pull_request:` trigger), its `dependabot.yml` has no label, and its `AGENTS.md` says the project is not set up and to ask the owner. The skill does not need to name the template; it must work from it and from a repository that holds only a README.

## Phase B, as the notes give it

Record each result in the scenario file; write the failing layout tests and see them fail; write the skill and its parts; make the other changes the notes list under "What else changes with the playbook". Then stop and reply `PHASE_B_DONE` with the one line the controller puts in front of each prompt for the runs with the skill. Commit nothing. Append to your report.

The working tree is otherwise clean and at the head of the branch. Before you start, run `git log --oneline -3` and `git status --short`.
