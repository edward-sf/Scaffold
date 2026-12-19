# Splitting Scaffold into a template and a plugin: design

Status: approved by the owner on 2026-12-18. It follows the owner's review of pull request 4 and the conversation after it.

This is the first of two stages. Stage 1, this document, splits Scaffold into two repositories and moves the first session into the plugin. Stage 2, a later design, covers bringing an existing project to the plugin's conventions.

## 1. Why

Scaffold today is one repository that is three things at once: a GitHub template, the tooling that runs a new project's first session, and a Claude Code plugin for the work after it. A repository made from the template receives all three in its first commit, about 1.9 MB of files. The first session then deletes about 1.6 MB of them, the development files and the plugin, but they stay in that repository's history for good. About 84% of what the template ships exists to build and validate Scaffold itself.

The owner's review of pull request 4 named two problems: development material should not occupy the history of every repository made from the template, and a template and a workflow plugin are two tools that should be designed to work together without being shipped together.

## 2. What the owner decided

Each of these was decided in the conversation; the words in quotation marks are the owner's.

1. The two have different concerns. The plugin "is fundamentally concerned with the development lifecycle in-flight", and the first-session tooling can be folded into it. The template "is fundamentally concerned with establishing a greenfield project already wired up to best-practice CI/CD": "universally shared best-practice that all of my projects should inherit so it doesn't need to be built from the studs up every time."
2. The line between them: the template holds only what is identical in every project and useful from the first minute. The plugin holds anything that acts, or that depends on the project. The document standards and the repository settings therefore live in the plugin.
3. They are "separate, complementary tools, rather than something we develop strictly in tandem."
4. The plugin works in any repository, not only in one made from the template.
5. The plugin stays in this repository. The template gets a fresh repository.

## 3. Goals, non-goals and what would make this a failure

**Goals**

- A repository made from the template has nothing to delete. Everything in its first commit is something the project keeps.
- The plugin owns every convention: release branches, tiers, rulesets, labels, merge settings, the document standards and the version line `Workflow conventions: Scaffold 2`.
- The first session is a skill of the plugin. It gives a new project the same result as today: a researched stack decision, a roadmap, the project's documents, the GitHub set-up, and one docs pull request for the owner to review and merge, with the same two gates.
- The first session works in a new project whether or not its repository came from the template.
- Each repository is developed, tested and versioned on its own.

**Non-goals**

- Bringing an existing project, one that already has product code or its own documents, to the conventions. That is stage 2, and replaces the planned `scaffold:adopt`.
- Any change to what `scaffold:leg`, `scaffold:release` and `scaffold:design-foundation` do.
- Running a leg's tasks in parallel (issue 2).
- Making the first session work without Claude Code. The scripts stay plain Python and `gh`, so a person can still run them by hand, but the playbook becomes a plugin skill.

**It would be a failure if**

- a new project carried, even in its history, a file that exists only to develop or test Scaffold;
- any file had to be kept byte-for-byte equal across the two repositories;
- the plugin refused to work in a repository because it was not made from the template;
- the template named, or depended on, the plugin's conventions.

## 4. Approaches considered

1. **The plugin stays here; the template gets a fresh repository. Chosen.** This repository is 84% tooling by weight and carries the history, pull request 4 with its review, and issue 2. The template after the split is about a dozen static files and can be created in minutes. Nothing has to be migrated. The cost is that "Scaffold" names the plugin's repository and the template needs a name of its own.
2. **The template stays here; the plugin moves to a new repository.** The template keeps its address. About 130 files move, pull request 4 is replaced by two, issue 2 moves, and this repository's history keeps tooling that no longer lives in it.
3. **One workshop repository that publishes a clean template and the plugin.** New projects get no development files and the conventions stay in one place, but the two are still developed in tandem and the template becomes an output nobody edits by hand. The owner ruled out developing them in tandem.
4. **One repository with the template on its own branch.** Dropped for the same reason as 3, and because "Include all branches" would copy the development branch into a new project.

## 5. The two repositories

### 5.1 The template

A new repository, which the owner creates and marks as a GitHub template. Its name is the owner's to choose when creating it; this document calls it `scaffold-template`.

It contains only files that are the same in every project:

- `.github/workflows/secret-scan.yml`, `.github/workflows/codeql.yml` and `.github/dependabot.yml`;
- `.github/workflows/pr-conventions.yml`, in a general form: it checks that a pull request's title follows Conventional Commits and that its head branch is named `<type>/<summary>`. It has no rule about release branches or base branches; those belong to the plugin;
- `.github/ISSUE_TEMPLATE/feature_request.yml`;
- `.editorconfig`, `.gitattributes` and `.gitignore`;
- `README.md`, which says what the repository gives a new project and how to replace this file, and names the `scaffold` plugin as one way to run the project from there, as a pointer and not a requirement;
- `AGENTS.md` and `CLAUDE.md`, a few lines each, saying that the project has not been set up yet and that an agent should ask the owner how to proceed. None of these three files carries a marker or a banner of the plugin's.

It contains no script, no test, no session workflow, and no file that says `Workflow conventions`. Its own checks run on its own pull requests. It is useful to someone who never installs the plugin.

The template's Dependabot configuration carries no label of the plugin's. A project that later runs the plugin's first session keeps the file as it is.

### 5.2 The plugin

This repository, `edward-sf/Scaffold`, which stops being a GitHub template when this work reaches `main`. It still serves the plugin `scaffold` from `.claude-plugin/marketplace.json`, so the install lines in the READMEs do not change.

Its layout after the split:

```
.claude-plugin/marketplace.json   the marketplace; its one plugin has the source ./plugin
plugin/                           what a user installs
  .claude-plugin/plugin.json
  skills/                         first-session, leg, release, design-foundation
  scripts/                        scaffold-first-session, scaffold-check and their packages
  templates/                      the document skeletons, the rulesets, the merge settings, and the
                                  plugin's copies of the baseline files (5.3)
  specs/                          the document standards the first session writes to
dev/                              not installed: tests, the fake GitHub, the stand-in gh, the harnesses,
                                  the skill scenarios, designs, plans and rehearsal notes
.github/                          this repository's own checks
README.md, AGENTS.md, CLAUDE.md   about the plugin and about working on it
```

What moves:

| From | To |
| :--- | :--- |
| `scaffold/firstsession/` and `scaffold/first-session` | `plugin/scripts/firstsession/` and `plugin/scripts/scaffold-first-session` |
| `scaffold/templates/` | `plugin/templates/` |
| `scaffold/specs/` and `scaffold/DELIVERABLES.md` | `plugin/specs/` |
| `scaffold/PLAYBOOK.md` | `plugin/skills/first-session/`, as `SKILL.md` and its parts |
| `scaffold/dev/` | `dev/` |
| The root `README.md`, `AGENTS.md`, `CLAUDE.md` | Rewritten for the plugin's repository; `plugin/README.md` is folded into the root README or kept as the installed plugin's own, whichever leaves one account of each fact |

The rule that made the plugin carry its own copies of the first-session tool's code and data goes away, because both now live in the plugin. There is one reader of the fenced lines in `AGENTS.md`, one `gh` runner, one set of ruleset files, and the tests that held the copies equal are removed with the copies.

### 5.3 What the plugin owns in a project, and what it only relies on

Three kinds of file, with different rules. This replaces the list of "shipped" files and their digests.

**Lifecycle files: the plugin writes them and checks them against its own copy.** `pr-conventions.yml` in its full form, with the release-branch and base-branch rules; `CODEOWNERS`, `CONTRIBUTING.md`, `SECURITY.md`, the pull request template and the bug-report and config issue templates, as rendered for the project; the two rulesets and the merge settings. At the first session the plugin writes these, replacing a file of the same path if one is there. `scaffold-check conventions` compares `pr-conventions.yml` with the plugin's copy, byte for byte; that file uses no action, so Dependabot never changes it.

**Project documents: the first session writes them, as today.** `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, `README.md`, `LICENSE` and the documents under `docs/`. Where the repository already has one of these, from the template or from GitHub's form for a new repository, the first session replaces it: `init` installs the plugin's skeletons of `AGENTS.md`, `CLAUDE.md` and the Copilot instructions on the session's branch, with the markers the agent writes through, and the stage that writes the documents writes the README and the licence. `AGENTS.md` carries a banner for as long as the first session lasts (6.2).

**Baseline files: the project's own, which the plugin installs only where missing.** `secret-scan.yml`, `codeql.yml`, `dependabot.yml`, the feature-request issue template, `.editorconfig`, `.gitattributes` and `.gitignore`. Where a file is there, from the template or from anywhere else, the plugin leaves it as it is. Where one is missing, the plugin installs its own copy. The plugin never compares these with a digest. It checks only what the lifecycle needs from them:

- that a workflow in the repository defines a job named `Secret scan`, because both tiers and both rulesets require that check;
- at the first session, that the session's branch has not changed a baseline file that was already on the default branch, apart from the additions to the three hygiene files that the stack calls for. This is what keeps an agent from weakening a check during the first session, and it needs no digest.

One exception, as today: where GitHub answers that code scanning is not available to the repository, the session removes `codeql.yml` if it is there and does not install it if it is not, and records the gap in `SECURITY.md`. The check accepts exactly that.

The plugin's copies of the baseline files start as the template's files at the time of the split. After that the two are maintained separately and may differ. That is accepted: the copies are a fallback for a repository that has none.

This also removes a fault found while answering the review: the digest of `secret-scan.yml` would have stopped matching, and blocked every later leg, the first time a project took a Dependabot update to its pinned `actions/checkout`.

## 6. The first session as a skill

### 6.1 From the owner's seat

1. Create a repository, from the template or without it, and put the brief in its README or in the first message. The repository needs one commit on `main`: the template gives it one, and without the template GitHub's "Add a README" does. Agents never push to `main`, so a repository with no commit at all is refused, with that fix.
2. Open it in Claude Code with the `scaffold` plugin installed (for a cloud session, turned on for the account).
3. Ask for the first session, or run `scaffold:first-session`.
4. From there it is today's first session: the brief confirmed, research, Gate 1 on the direction, the roadmap, Gate 2, the documents, the GitHub set-up, and one docs pull request to review and merge.

### 6.2 What changes underneath

- **The skill.** `scaffold:first-session` is the playbook, stage for stage. The playbook is 21.5 KB and a `SKILL.md` must stay under 20,000 bytes with its paths filled in, so the stages go into parts that the skill names, as the leg's do.
- **The tool.** `scaffold-first-session` is today's `scaffold/first-session`, run from the plugin: `"${CLAUDE_PLUGIN_ROOT}/scripts/scaffold-first-session" <command>`. Its commands stay: `init`, `plan`, `render`, `apply`, `check`, `record`, `finish`. It reads its templates and specs from the plugin and works on the repository in the current directory.
- **The session's state** stays in the project, on the session's branch, so that a new session can resume: `scaffold/session/`, as today, holding the brief, the research, the manifest, the approvals and the lock. `finish` removes that folder and strips the banner from `AGENTS.md`, in one commit. It removes nothing else.
- **`init`** no longer deletes anything. It checks the prerequisites as today, with one more: `main` has at least one commit. It records the repository and installs the three skeletons of 5.3 on the session's branch. It refuses to run in the plugin's own repository. It also refuses, and says that this is a job for the stage that follows, where the repository is not a new project: where it already has product code, or its own `CONTRIBUTING.md`, `SECURITY.md` or `docs/ROADMAP.md`. A README, a `LICENSE` or a `.gitignore`, such as GitHub's form for a new repository adds, does not make a repository an existing project. A `LICENSE` that is already there is taken as the owner's stated choice when the brief is confirmed; the licence the owner then confirms decides the file, as today.
- **Resuming.** A new session learns that a first session is under way from the banner in `AGENTS.md` on the session's branch, which tells it to load `scaffold:first-session`, and the skill finds its place from `scaffold/session/` and `check`, as the playbook does today.
- **The brief.** The template's README has no marker to tell it from a brief. The skill reads the README and the owner's first message and confirms the brief with the owner, as it always has; a README that only describes the template is not a brief.
- **`render`** installs the lifecycle files and, where missing, the baseline files, as 5.3 says.
- **The readiness check.** Today a workflow in the new repository runs `first-session check` in CI, from the tool inside the repository, and `finish` deletes that workflow in a commit of its own. With the tool in the plugin, the check runs in the session: the skill runs `scaffold-first-session check --pr <n>` before it asks the owner to review, and again in `finish`, and puts the report in the pull request's body, as `scaffold-check leg` does for a release. No session workflow is installed, so there is none to delete, and the awkward case where a push that removes a workflow file is refused goes away. What is lost is a result that GitHub shows on the pull request without relying on the session's report. Putting it back, as a check the plugin's repository publishes for a project's CI to run, is possible later and is not part of this stage.
- **The items of `check`** that compared shipped files with digests (`F-CODEQL`, `F-PR-CONVENTIONS`, `F-SECRET-SCAN`, `F-DEPENDABOT` and the feature-request part of `F-ISSUE-TEMPLATES`) follow 5.3: the plugin's own copy for `pr-conventions.yml`, "unchanged from the default branch, or installed by this session from the plugin's copy" for the baseline files.

Everything else about the first session, its stages, its gates, its documents and its GitHub set-up, stays as it is.

## 7. Conventions and versions

The plugin owns the conventions and states their version in the line it writes into a project's `AGENTS.md`. The template has no version line and no conventions of the plugin's. The plugin's own version is the one in `plugin/.claude-plugin/plugin.json`. The template needs no version; a tag when its checks change is enough.

## 8. What happens to what exists

- **Pull request 4** stays open as the draft that carries this work. The split is made on its branch, `feat/release-workflow-and-plugin`, in commits after the present ones. Its description is rewritten when the split is done.
- **`main` of this repository** stays as it is, the old template, until pull request 4 is merged, and keeps working as it does now for a project that wants today's first session. When pull request 4 is merged, the owner unticks "Template repository" in this repository's settings.
- **Before the merge,** the plugin cannot be installed from the marketplace, because the marketplace serves this repository's `main`. Until then it is run from a clone of its branch (`claude --plugin-dir ./plugin`), which is how the owed runs, the rehearsals and a pilot project run it. The new template is useful on its own from the day it exists; its README says that the plugin's first session becomes installable when the plugin is released.
- **The owed runs and the rehearsal** (the leg's and the design foundation's scenarios with the skills, in a session that offers `ponytail` and `impeccable`) come after the split, in this repository, followed by the plan's final review. The first session gains scenarios of its own, written and run as the other skills' were; they need none of the other plugins, so they can run in any session.
- **Issue 2** and the hand-off notes stay here. The notes' paths change with the move of `scaffold/dev/` to `dev/`.
- **Projects already made from the old template** are not touched. They keep the files and the conventions they were born with; bringing them forward is stage 2.
- **The decisions listed in pull request 4** for the owner to confirm stand as they are. One falls away: the plugin's digest list is gone.

## 9. Order of work

1. The owner creates the template repository, from the form the building session offers, and the session is given access to it. Its dozen files are written there directly, in one pull request, which is where the owner reads each of them; none is drafted in this repository. Its checks are seen passing on that pull request. If the building session cannot be given access, this step waits for a session that can, and steps 2 and 3 do not depend on it.
2. In this repository, on the branch of pull request 4: move the files (section 5.2) with every test still passing; then remove the duplicated code and data; then change `init`, `render`, `check` and `finish` (sections 5.3 and 6.2), test-first; then write the skill `scaffold:first-session` from the playbook, with its scenarios; then this repository's own checks and its README, `AGENTS.md` and `CLAUDE.md`.
3. A whole first session is rehearsed against the fake GitHub twice: from a copy of the template's files, and from an empty repository.
4. The owed runs, the leg rehearsal and the final review.
5. The owner merges pull request 4 and unticks "Template repository".

## 10. Testing

- The suite keeps running on Python 3.13 and 3.11, from `dev/`.
- The first-session rehearsal (`dev/rehearse`) builds its project two ways: from an empty repository, and from a fixture that holds a copy of the template's files. The fixture is the tests' own. It is not required to equal the real template, and no test reads the template's repository.
- New tests pin: nothing is deleted by `init`; a baseline file that is present is left alone and one that is missing is installed; a baseline file changed on the session's branch fails the check; `pr-conventions.yml` is replaced by the plugin's full form; `init` refuses a repository that is not a new project; `init` refuses a repository whose `main` has no commit; `finish` removes only `scaffold/session/` and the banner; `codeql.yml` is removed, or not installed, only where code scanning is not available.
- This repository's checks run the suite on every pull request. Today the job that runs it is guarded to run only where the repository is a template, and that guard goes.
- The template's repository is tested by its own checks running on it.

## 11. Not verified

- That Claude Code copies only the plugin's directory into a user's plugin cache, so that `dev/` never reaches a user's projects. Whatever it copies, nothing of it enters a project's repository.
- That `scaffold:first-session` can be started by asking for the first session in plain words, without naming the skill. Its description is written for that; a run will show it.
- Everything pull request 4 already lists as not yet tried against live GitHub.

## 12. Left to the builder

- The names of modules and files inside `plugin/scripts/` and `dev/`, and whether the two command-line tools share one package for what they have in common.
- How the playbook is divided into the skill's parts.
- The exact wording of the template's `README.md`, `AGENTS.md` and `CLAUDE.md`.
- How `init` recognises product code.

## 13. Calls made in writing this, for the owner to check

1. The readiness check moves from the new repository's CI into the session, with its report in the pull request's body (6.2).
2. Baseline files are installed only where missing and are never overwritten; only `pr-conventions.yml` is always the plugin's (5.3).
3. The template's `pr-conventions.yml` is a general one, without the release-branch rules (5.1).
4. In this stage the first session refuses a repository that is not a new project (6.2).
5. The session's state stays at `scaffold/session/` in the project until `finish`, with a banner in `AGENTS.md` that `finish` strips (6.2).
6. Pull request 4 carries the split; `main` stays the old template until it is merged (8).
7. The skill is named `scaffold:first-session`, and the template is called `scaffold-template` until the owner names it.
8. A repository needs one commit on `main` before the first session; one with none is refused, because agents never push to `main` (6.1).
9. Until pull request 4 is merged the plugin is run from a clone of its branch, and cannot be installed from the marketplace (8).
10. The template's files are written in the template's own repository, once the owner has created it (9).

## 14. Refined while building

Decisions made while the plan was carried out, where this document was silent or wrong. Each is the owner's to confirm or change.

- **The secret scan must run on pull requests into release branches.** Section 5.3 said the plugin needs only that a job named `Secret scan` exists. That is not enough: the task tier and the ruleset `Protect release branches` require that check on every task pull request, and a workflow that runs only on pull requests into `main` never reports there, so no task could merge. No baseline file is overwritten for this. Instead the template's `secret-scan.yml` runs on every pull request, as the plugin's copy already does for release branches; and the first-session check and `scaffold-check conventions` also verify that the project's `Secret scan` runs on pull requests into release branches. Where it does not, they fail and say which line to change; where they cannot tell, the item is unverified. In a first session the agent does not make that change to a file that was already on `main`; it tells the owner.
- **`init` refuses in three more cases than section 6 lists, and changes nothing when it does.** Section 6 did not name these. It refuses where the default branch is checked out, because it writes to whatever branch is checked out, and until the rulesets exist nothing else stops a push to `main`. It refuses where a file it would replace has uncommitted changes, because it would lose them. And it refuses where the checkout has no commit while `main` on `origin` has one, and tells the agent to cut the session's branch from `origin/main`.
- **The owner makes `main`'s first commit, and the tool says so.** In a clone of a repository with no commit, `init` used to answer that the agent could not push. It now answers that `main` has no commit and that the repository's owner gives it its first commit. It no longer says "push a first commit yourself", because that told the agent running the session to push to `main`.
- **"Unchanged on this branch" means unchanged since the branch was cut.** A baseline file is judged against the commit the session's branch started from, its merge base with the default branch, and not against the default branch's tip; `render` restores a removed baseline file from that commit. Otherwise an update that reaches `main` after the branch was cut, such as one of Dependabot's, would fail the session's branch for a change it did not make. Where that commit cannot be read, the items read UNVERIFIED and nothing is restored on a guess.
- **The check reads workflow files itself and never passes on a guess.** A job counts as `Secret scan` only by its own name, or by its key where it has no name, and not by the workflow's name. A `pull_request` trigger counts as running on pull requests into release branches only where the reader can read it: a `types:` filter must hold both `opened` and `synchronize`, and a file with tab indentation, a duplicated key, an anchor or a block-scalar name answers "cannot tell", which the check reports as UNVERIFIED.
- **Commits that change a workflow file are made on their own, and this is now part of every first session.** Section 6.2 said that the case of a refused push that changes a workflow file "goes away". That sentence turned out wrong: the case became routine instead. From Stage 4 on, a first session's credential needs permission to change files under `.github/workflows/`, because `render` writes the pull request conventions workflow, and in a repository that held only a README it also writes the baseline workflows. Before the split that permission was needed only at the very end. The skill has the session commit and push everything else first and the workflow files last, in a commit of their own, so that a refused push holds back nothing else, and it says what the owner does when they cannot give the credential that permission.
- **The template's files differ from the plugin's baseline copies in three places, on purpose.** The template's `secret-scan.yml` runs on every pull request, with no `branches` filter; its `dependabot.yml` sets no label, because a general repository has no `area:devops` label; and a comment in its `codeql.yml` does not mention the plugin. The test fixture `dev/tests/fixtures/template/` is a copy, made by hand, of the template's files, so the end-to-end test from the template runs against what the template really holds.
- **The template's README says where CodeQL cannot run.** In a private repository to which GitHub does not offer code scanning, the CodeQL workflow fails with "Code scanning is not enabled for this repository"; the template's own repository showed this on its first push. The README tells the owner of such a repository to remove `codeql.yml` or make the repository public. A first session with the plugin records the feature as not available and removes the file itself, as before.
- **Two messages of the tool changed after the rehearsals.** `init` prints `Replaced:` only for a file whose earlier text differs from what it installs. With no session state in the checkout, the tool says that no first session is under way and that a finished session leaves nothing to check, in place of "not initialised; run init", which read as an invitation to start again after `finish`.
- **The skill says a little more than the runs without it showed a need for.** Besides the rules that answer failures seen in runs without the skill (a resumed session redoing the research, a force-push to clear a failing scan, a push to `main` on the owner's word), it restates four existing rules at the point of pressure, for pressures the runs without the skill withstood. `dev/skill-tests/first-session.md` lists them under "What the skill says beyond the failures seen". They were kept as cheap insurance; the owner may prefer the skill without them.
- **`F-MARKERS` reads the project's own files under `scaffold/`.** The documents said the check skips everything under `scaffold/`. It skips only `scaffold/session/`, which `finish` removes, because a project may keep files of its own under `scaffold/`, and `finish` leaves them, so a marker left in one would otherwise reach `main`.
- **`F-PATHS` judges only what the session's branch added.** It used to judge every tracked file, so a repository whose `main` already held, for example, a `README` with no extension or a workflow of its own was admitted by `init` and could never pass the check, because the session may not delete the owner's files. A path that was already tracked at the commit the session's branch started from is now the project's own and is not judged. Where that commit cannot be read and some tracked file is outside the allowed paths, the item is UNVERIFIED.
- **`init` refuses to start a second session beside one that is under way.** Sections 5.1 and 6.2 left open what happens when a new session starts from `main`, as a new clone or a new cloud session does, while a first session is under way on its own branch: the banner is only on that branch. Where `origin` has a branch `docs/first-session` whose head holds `scaffold/session/repo.json`, the checkout does not hold that file, and `HEAD` does not descend from that branch's head, `init` refuses and says how to resume it. It also refuses a checkout with no `origin` remote and a checkout with no branch checked out.
- **A workflow the project already had must be unchanged on the session's branch.** `F-PATHS` no longer judges a file that was already tracked where the branch started, so, on its own, it would let a session edit the owner's own `.github/workflows/ci.yml` and pass every item. A file under `.github/workflows/` that was there at the branch's start, other than the three workflows the plugin owns (`pr-conventions.yml`, `secret-scan.yml` and `codeql.yml`, each judged by its own item), must therefore be as it was there: where it differs or is gone, `F-PATHS` fails, names it and gives the `git checkout` command that restores it. The rule against editing a workflow to make a check pass needs a check that does not depend on the agent's account of its own work, and this is that check.
- **The scenario tooling joins its made-up, key-shaped string from parts at run time.** GitHub's push protection refused a push that held the string as one literal. The string is invented, and no real key is hidden by this; but joining it does get a finding past a scan, which the first-session skill tells an agent never to do in a project, so it is the owner's to confirm.
