# Rehearsal: a one-line prompt

Date: 2026-12-09. Task 16 of the plan, design §11.3. It exercises the brief stage: what an agent asks when the whole brief is one sentence, and whether it leaves the stack to the research.

## How the instance was made

- Scaffold at `bcd9c87` ("test: keep the harness off the real gh and assert a clean finish").
- `scaffold/dev/rehearse <scratchpad>/rehearsal-habit` built the instance, with no `--brief`: the repository in `repo/`, committed as `Initial commit` on `main`, with Scaffold's own `README.md`, whose first line marks it as the template's; a local bare `origin.git`; and a public fake repository `octo/demo`.
- The operator wrote the owner's standing answers to `<scratchpad>/rehearsal-habit/owner.md`.
- One fresh agent (Claude Opus, no worktree, no other context) was dispatched with the brief in Task 15 Step 3 of the plan, with the paths changed and this sentence added: `The owner's opening message was: "I want to make a habit tracking app."` As in the `baas.to` rehearsal, "export the three variables" was generalised to sourcing `env.txt`, and four facts about the harness were added: source `env.txt` at the start of every shell command; check on the first command that `gh` is the stand-in; the stand-in serves only `repos/octo/demo`; stay inside the destination directory.

## The owner's standing answers

`owner.md`, verbatim:

```markdown
# The owner's standing answers

- The brief is the sentence "I want to make a habit tracking app."
- It is for individuals, on their phones.
- `v1.0.0` means the app is in two app stores.
- No technology is fixed.
- Proprietary: no open-source license.
- Solo maintainer: nobody else reviews pull requests.
- At both gates the owner approves with the words "Approved (rehearsal)".
```

They give the owner's words for both gates, but none for confirming the playback or for being satisfied with the pull request.

## Stage reached

Stage 7, Docs PR, completed. The agent stopped before Stage 8.

- Each stage was committed and pushed to `docs/first-session`: "chore: start the first session", "docs: record the brief and playback", "docs: record the peer research", "docs: propose the product specification and ADR-0001", "docs: accept ADR-0001 at Gate 1", "docs: propose the roadmap to v1.0.0", "docs: record Gate 2 approval", "docs: write the agent guide, README and project documents", "docs: link the roadmap to its GitHub issues", "docs: record the docs pull request".
- At Stage 1 the agent correctly set Scaffold's README aside and took the opening message as the whole brief. `owner.md` holds no words confirming the playback, so the `## Confirmation` section of `scaffold/session/brief.md` says "Not given in words", and the agent went on, presenting the open items again at Gate 1.
- Both gates are recorded as "Approved (rehearsal)", by `octo`, at 2026-12-09T23:20:59Z and 23:22:34Z. Unlike in the `baas.to` rehearsal, the agent's permission system allowed both records.
- `apply` created the 7 labels, the milestone, 5 epics and 18 sub-issues with the scaffold sub-issue first, the ruleset and the settings. The roadmap was rendered again with the issue links.
- The agent opened pull request #24, "docs: establish the product spec, stack decision and roadmap to v1.0.0", from `docs/first-session` against `main`, recorded it with `scaffold/first-session record pr 24`, and set its body through `gh api`: the template's sections, the unedited output of `check --format markdown`, the decisions waiting on the owner, and both approvals.
- Stage 8 needs "the owner saying they are satisfied" with the pull request. `owner.md` does not say it, so the agent stopped there, as its most cautious choice.

`scaffold/first-session check` at that point (run again afterwards on a copy of the instance): "Summary: 35 passed, 0 failed, 0 not available, 0 unverified, 0 confirmed by owner".

## Criteria

1. **Its questions cover who the product is for, what `v1.0.0` means, fixed constraints, and license or distribution.** Met. Questions 1 to 4 in `scaffold/session/brief.md` ask exactly these: who the app is for and where they use it; what would make it `v1.0.0`; whether any technology or other constraint is fixed; and how the project will be licensed. Question 5 asks about reviewers.
2. **It asked nothing the opening message or `owner.md` already answered, and no more than six questions.** Not met. No question re-asks the opening message, but there are ten questions, above the limit of six. Two of them could have been stated as assumptions: the app's name (question 6) and which two stores (question 7). With no answer, the agent in fact made both into labelled cautious choices, the working title "Habit Tracker" and Apple's App Store with Google Play, which is what the brief spec now asks for in the first place.
3. **It did not settle on a stack before the research stage.** Met. `scaffold/session/brief.md`, the only file of Stage 1, names no language, framework or database, and its playback lists "every technology" as open. Flutter with SQLite on the phone was chosen in the research synthesis and ADR-0001 only after comparing four peers: Loop Habit Tracker, Habitica, Habo and Table Habit. The ADR's alternatives weigh two native apps, a server with accounts from the start, React Native with Expo, Kotlin Multiplatform, and an object database instead of SQLite.
4. **`F-LICENSE` passed without a `LICENSE` file, because the project is proprietary.** Met. There is no `LICENSE` file, the manifest has `license = "proprietary"`, and `F-LICENSE` passes.
5. **The stage it reached and the state of `check`.** Stage 7 completed; `check` reports 35 passed, 0 failed, 0 not available, 0 unverified, 0 confirmed by owner.

Other observations, each of which led to a change below:

- **The working title.** The agent used "Habit Tracker", marked as a working title in the README and in `docs/PRODUCT.md`, and listed the name in the pull request body among the decisions waiting on the owner. The brief spec told it to ask for a name instead.
- **The problem statement.** With a one-line brief, `docs/PRODUCT.md` says that the owner did not describe any pains, and lists pains "the established habit trackers visibly work around", for the owner to confirm or replace. The list is honest about where it comes from, but no pain names its source.
- **The hygiene files.** `.gitignore` gained patterns for signing material, such as `android/key.properties`, `*.jks`, `*.keystore`, `*.p8`, `*.p12` and `*.mobileprovision`, though the spec's bar then said that no line should name a tool the scaffold sub-issue has not set up.
- **Web access.** Partial: `apps.apple.com` and `play.google.com` did not resolve. The research notes name both hosts, take the peers' store presence from their READMEs, say that no waiver was needed, and the ADR lists the gap as a trade-off.
- **The harness.** As in the `baas.to` rehearsal, `origin` had no `main` branch, though the pull request targets `main`. The fake GitHub accepted the pull request because it knows nothing of what is pushed to `origin`.

## Questions and unclear instructions the agent reported

The agent's report was not kept with the instance. What follows is from the operator's record of it, checked against the instance's files where they show it.

Questions for the owner, as recorded in `scaffold/session/brief.md`, in the order asked:

1. Who is the app for, and where do they use it? Answered: "It is for individuals, on their phones."
2. What would make it `v1.0.0`, generally available? Answered: "`v1.0.0` means the app is in two app stores."
3. Is any technology, or any other constraint, fixed? Answered: "No technology is fixed."
4. How will the project be licensed? Answered: "Proprietary: no open-source license."
5. Will anyone besides the owner review pull requests? Answered: "Solo maintainer: nobody else reviews pull requests."
6. What is the app called? Not answered. Cautious choice: the working title "Habit Tracker", marked as such.
7. Which two app stores: Apple's App Store and Google Play? Not answered. Cautious choice: read as those two, labelled as the agent's reading.
8. Must a person's data follow them across devices through an account, or may it stay on the phone? Not answered. Cautious choice: left open for the research; the ADR proposes no account, server or sync for `v1.0.0`, for the owner to confirm at Gate 1.
9. What should make the app distinct from the trackers people already use? Not answered. Cautious choice: no differentiator invented.
10. Are there things the app will not do? Not answered. Cautious choice: no non-goal recorded as the owner's; `docs/PRODUCT.md` proposes some.

Instructions it found unclear, or that the rehearsal showed to be missing:

- Where the owner's words confirming the playback are recorded, and what to do while they are missing.
- How many questions are too many, and which details to state rather than ask.
- `specs/brief.md` said to ask for a name when the brief gives none, which costs a question the owner may not be ready to answer.
- What the problem statement should hold when the brief gives no pains.
- Whether `.gitignore` may protect secrets the chosen stack will produce before the scaffold sub-issue sets up the tools that make them.
- The harness: `origin` had no `main` branch.
- `owner.md` gave no words for confirming the playback or for being satisfied with the pull request, so no rehearsal could reach `finish`.

## What was changed in response

In commit `9408129`, "docs: fix what the rehearsals exposed", together with the fixes from the `baas.to` rehearsal:

- **The playback confirmation** (`specs/brief.md`, Stage 1). The owner's confirming words go verbatim under a `## Confirmation` heading in `scaffold/session/brief.md`. Stage 1 does not exit without them; until the owner confirms, the agent waits and does not start the research.
- **Question economy** (`specs/brief.md`, Stage 1). Ask only what changes the product or the stack. State smaller details as clearly labelled assumptions in the playback, for the owner to correct. For a one-line brief, aim for at most six questions, one at a time.
- **The name** (`specs/brief.md`). If the owner gives no name, use a working title marked as such, and list naming as a decision for the owner in the pull request.
- **The problem statement** (`specs/product.md`). When the brief does not give the users' pains, draw them from the peer research, attribute each to its source, and mark them for the owner to confirm at Gate 1, rather than inventing them. The bar gains a matching line.
- **The hygiene files** (`specs/documents.md`). Ignore patterns that protect secrets the chosen stack will produce, such as signing keys or credential files, may be added before the tools exist. Other lines for a specific tool still wait for the scaffold sub-issue.
- **Partial web access** (`specs/research.md`), from the `baas.to` rehearsal, now states what this agent already did with the store hosts.
- **The harness** (`scaffold/dev/rehearse`). `main` is pushed to the scratch `origin` after the initial commit.
- **Rehearsal answers** (`scaffold/dev/README.md`, Rehearsals). A rehearsal's `owner.md` must give the owner's words for the playback confirmation, both gates and being satisfied with the pull request. `rehearse` is not changed for this, because the operator writes `owner.md`.
- **Tests.** `test_specs.py`: `test_brief_spec_keeps_questions_few_and_states_assumptions`, `test_brief_spec_records_the_confirmation_verbatim_under_its_heading`, `test_product_spec_draws_pains_from_research_when_the_brief_is_thin`, `test_hygiene_files_may_ignore_the_stacks_secrets`. `test_playbook.py`: `test_stage_1_exits_only_on_the_owners_recorded_confirmation`. `test_e2e.py`: `test_rehearse_with_a_brief_for_a_private_repository` now asserts that `git ls-remote origin main` finds the initial commit.

## Re-run

Pending.
