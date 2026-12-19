# Stages 0 to 3: from the branch to Gate 1

Commands are written `scaffold-first-session <command>`: the plugin's first-session tool, run as `SKILL.md` gives it. A card's **Read:** names a spec in the plugin's `specs/` directory.

## Stage 0: Start

Before anything else, make sure no first session is under way, as "Where am I?" in `SKILL.md` says.

- **Inputs:** the project's repository, with one commit on `main` and nothing on `main` but a README, a license, `.gitignore`, `.gitattributes`, `.editorconfig`, `AGENTS.md`, `CLAUDE.md` and files under `.github/`, such as a repository made from the template or one GitHub created with a README; and the owner's brief, in their first message, the README, or both.
- **Read:** nothing.
- **Do:**
  1. The repository needs one commit on `main`. If `main` has none, the owner gives it its first commit: adding a README on the repository's page on GitHub is enough. Tell them so, and wait. You never push to `main`, whatever the owner has said.
  2. Work on one branch for the whole first session, created from `main`: `git switch -c docs/first-session`. If your checkout has no commit but `main` on `origin` has, cut it from there: `git switch -c docs/first-session origin/main`. If your harness assigned you a branch with another name, stay on it; Stage 7 deals with the name.
  3. Run `scaffold-first-session init`. It first checks that `gh` can read the repository, that you can push, that issues are on and that the default branch is `main`, and reports every problem with its fix before changing anything: pass them to the owner, and run it again when they say they are fixed. If it cannot tell which repository this is, run it with `GH_REPO=<owner>/<name>` set. Then it refuses, changing nothing, in each case below. A refusal is not worked round: do what the list says, and nothing else.
     - **The scaffold plugin's own repository:** you are in the wrong checkout. Run the first session in the project's repository.
     - **`main` has no commit yet:** step 1. Tell the owner, and run `init` again once they say `main` has its first commit.
     - **This checkout has no commit, but `main` on `origin` has:** cut the session's branch from `origin/main`, as step 2 says, and run `init` again.
     - **Not a new project** (it names what `main` already holds): tell the owner that `init` found the repository is not a new project, which files it named, that the first session sets up a new project only, and that bringing an existing project to the conventions is not part of it. They can start the first session in a new repository; offer that, and no way to make this repository pass. Do not delete, move or rename their files on any branch, even on their word, do not start a branch with other history, and do not write by hand what `init` installs. Wait for their answer.
     - **You are on `main`, or no branch is checked out:** create the session's branch first (step 2), and run `init` again.
     - **A first session is already under way on `origin/docs/first-session`:** do not start another, and do not run `init` again until you have resumed. The message says which case this is. Where the branch you are on is not named `docs/first-session` (you are on `main`, or no branch is checked out, or your harness gave you a branch of its own): resume as "Where am I?" in `SKILL.md` says, with `git switch docs/first-session`, or, if your harness pins you to a branch of its own, by starting that branch from the session's head. Where you are on a local `docs/first-session` that does not hold the session, for example one you cut from `main`: `init` has written nothing, so run what the message gives, `git switch -C docs/first-session origin/docs/first-session`. Where the message says instead that this branch has commits of its own, do not reset it: start your own branch from origin's head, as the message says. Then run `scaffold-first-session check` and resume at the stage it points to. Starting over is the owner's choice and theirs alone: they delete that branch on GitHub; you never do.
     - **A file it would replace has uncommitted changes:** it names each file. Tell the owner which, and ask whether to commit or discard the changes; never discard them yourself.
  4. `init` deletes nothing. It installs `AGENTS.md` with the first-session banner, `CLAUDE.md` and `.github/copilot-instructions.md`, prints `Installed:`, and for each of them that was already there with other text prints `Replaced:` with the file and where its earlier text is; a file that was already there with the same text is installed without a `Replaced:` line. Tell the owner the name of each replaced file and where `Replaced:` says its earlier text is. It records the repository in `scaffold/session/repo.json`. Run a second time, it does not install the three files again. Commit (`chore: start the first session`) and push.
- **Output:** `AGENTS.md` with its banner, `CLAUDE.md`, `.github/copilot-instructions.md`, and `scaffold/session/repo.json`.
- **Exit:** `scaffold-first-session init` exits 0.

## Stage 1: Brief

- **Inputs:** the brief: the owner's first message and the README on `main`. No marker tells a template's README from a brief: read the README, take what it says about the project the owner wants as part of the brief, and what it says only about the template the repository was made from as not part of it, and say in the playback which parts you took as which.
- **Read:** `specs/brief.md`.
- **Do:**
  1. Before you ask anything, copy the brief verbatim into `scaffold/session/brief.md`, saying where each part came from.
  2. Ask only what the brief leaves open and what would change the product or the stack, one question at a time; state smaller details as assumptions. If the brief holds no product idea, propose two to four directions and let the owner choose.
  3. Present the playback: the product statement, saying whether it has a user interface; what `v1.0.0` means; the constraints, sorted into fixed and open; distribution, license, reviewers and the maintainer's GitHub login; the known non-goals; each of your assumptions labelled as one. If a `LICENSE` is already in the repository, put its license to the owner as the choice they appear to have made; the license they confirm decides the file. Correct the playback until the owner confirms it.
  4. Add each question with its answer and the confirmed playback to `scaffold/session/brief.md`. Only once you have the owner's words confirming it, add them, verbatim, under a `## Confirmation` heading, so that the heading means the playback was confirmed. Commit and push.
- **Output:** `scaffold/session/brief.md`.
- **Exit:** the owner's confirming words are under `## Confirmation` in `scaffold/session/brief.md`. Until the owner confirms, wait for them; do not start Stage 2.

## Stage 2: Research

- **Inputs:** the confirmed playback in `scaffold/session/brief.md`.
- **Read:** `specs/research.md`.
- **Do:**
  1. Choose three to six production-grade peers that solve the product's core requirement, preferring open source. Never choose a peer because it uses the stack the brief proposed.
  2. For each, record what it is, its stack, the decisions that bear on the core requirement and its published lessons, and, if the brief gives no users' pains, the pains its users report in its issues, release notes or documentation; each fact with a link to a source you opened in this session. A later session that resumes after this stage does not open them again. If you cannot open web pages at all, stop and tell the owner; only they can waive this.
  3. Synthesise: where the peers converge, where the brief's stack diverges and whether that is justified, which guarantees the domain treats as non-negotiable, and what is core and what is an extension.
  4. Name the emerging stack's quality gates. Install nothing.
  5. Commit and push `scaffold/session/research.md`.
- **Output:** `scaffold/session/research.md`.
- **Exit:** `scaffold/session/research.md` holds the peers and the synthesis, every claim sourced.

## Stage 3: Direction

- **Inputs:** `scaffold/session/brief.md` and `scaffold/session/research.md`.
- **Read:** `specs/product.md`, then `specs/adr.md`.
- **Do:**
  1. Write `docs/PRODUCT.md`, then `docs/adr/0001-<slug>.md` with the status `Proposed`.
  2. Run the challenge pass on the ADR, by a fresh agent if your harness can dispatch one. Fold the findings in and record in the ADR's review notes what the pass changed.
  3. Commit and push, then present Gate 1: the stack by component, what changed from the brief and why, the alternatives, the open risks, and where to read both documents. Stop until the owner approves; if they ask for changes, make them and present the changed parts again.
  4. Record the approval in the owner's words: `scaffold-first-session record gate 1 --text "<the owner's words>"`. Set the ADR's status to `Accepted`, then commit and push.
- **Output:** `docs/PRODUCT.md`, the ADR, and the Gate 1 record in `scaffold/session/approvals.json`.
- **Exit:** `F-PRODUCT`, `F-ADR` and `P-GATE-1` pass.
