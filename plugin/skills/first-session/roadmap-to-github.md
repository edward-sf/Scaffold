# Stages 4 to 6: from the roadmap to GitHub

Commands are written `scaffold-first-session <command>`: the plugin's first-session tool, run as `SKILL.md` gives it. A card's **Read:** names a spec in the plugin's `specs/` directory.

## Stage 4: Roadmap

- **Inputs:** `docs/PRODUCT.md`, the ADR and the research notes.
- **Read:** `specs/roadmap.md`.
- **Do:**
  1. Write the roadmap as the manifest `scaffold/session/manifest.toml`: the scaffold sub-issue first in `v0.1.0`, every phase ending with its release preparation, and, where the product has a user interface, the design foundation before the first sub-issue that builds a surface.
  2. Run `scaffold-first-session render` for a preview of `docs/ROADMAP.md`. It also writes `.github/CODEOWNERS`, the issue templates and the pull request conventions workflow, always; installs `CONTRIBUTING.md`, `SECURITY.md` and the pull request template; and installs each baseline file only where the repository has none: the secret scan, CodeQL, Dependabot, the feature-request template and the three hygiene files. It never overwrites a baseline file. For each of the repository's own files it replaces, it prints `Replaced:` with the file and where its earlier text is; name each of them to the owner when you present Gate 2. Run `scaffold-first-session plan` to list what `apply` would change. Fix every problem either reports. Never edit `docs/ROADMAP.md` by hand.
  3. Commit everything that is not under `.github/workflows/` and push it; then commit the files under `.github/workflows/` in a commit of their own, `ci: install the pull request conventions workflow and the baseline checks`, and push that, so that a refused push leaves only that commit unpushed. Then present Gate 2: the phases; what `apply` will create and change, counted from `plan`; and that approving authorises those changes, while issues cannot be deleted through the API. Stop until the owner approves.
  4. Record the approval: `scaffold-first-session record gate 2 --text "<the owner's words>"`. Commit and push.
- **Output:** the manifest, the preview of `docs/ROADMAP.md`, the rendered and installed files, and the Gate 2 record.
- **Exit:** `scaffold-first-session plan` exits 0, and `P-GATE-2` passes.

## Stage 5: Documents

- **Inputs:** everything written so far.
- **Read:** `specs/agents.md`, then `specs/documents.md`.
- **Do:**
  1. Write `AGENTS.md` below its banner, which stays until `finish`; keep the `@AGENTS.md` line in `CLAUDE.md`; write `.github/copilot-instructions.md` in place of its marker.
  2. Write `README.md`, replacing what is there, and `LICENSE` from the license's official text for the license the owner confirmed, unless the owner declared the project proprietary.
  3. Replace each marker in `CONTRIBUTING.md`, `SECURITY.md` and `.github/PULL_REQUEST_TEMPLATE.md` with written text. Leave their fixed text exactly as installed, apart from the rename exception in `specs/documents.md`.
  4. Extend `.editorconfig`, `.gitattributes` and `.gitignore` for the chosen stack, by adding lines only: keep every line they have. Add no other file.
  5. Run `git fetch origin`, then `scaffold-first-session check`; fix what it reports for these files, then commit and push.
- **Output:** the documents above.
- **Exit:** every `F-` item except `F-ROADMAP` passes.

## Stage 6: GitHub setup

- **Inputs:** the Gate 2 record and the manifest.
- **Read:** nothing.
- **Do:**
  1. Run `scaffold-first-session apply`. It creates the labels, the milestone, the epics and the sub-issues and links them, assigns them to the maintainer, then applies the `Protect main` and `Protect release branches` rulesets, the merge settings and the security features. It never closes or deletes anything and can be run again after an error. Steps it lists under "Needs the owner:" are covered in "When a step is refused"; issues it lists under "In the lock but not in the manifest:" are for the owner to close.
  2. Run `scaffold-first-session render` again, so that `docs/ROADMAP.md` links to the real issues.
  3. In the branch examples in `CONTRIBUTING.md`, replace the predicted numbers with the real issue numbers, which `docs/ROADMAP.md` now links to.
  4. Run `git fetch origin`, then `scaffold-first-session check`. If it reports a feature as not available, or `F-CODEQL` fails with "remove it, code scanning cannot run here", write the gap into `SECURITY.md` as "When a feature is not available" describes.
  5. Commit and push `docs/ROADMAP.md`, `CONTRIBUTING.md` and `SECURITY.md` with the rest of the session state, including `scaffold/session/protect-main.json` and `scaffold/session/protect-release.json`: a refused ruleset step tells the owner to import its file.
  6. Last, and only if code scanning is not available, remove `codeql.yml` in a commit of its own, as "When a feature is not available" describes.
- **Output:** the labels, milestone, issues, rulesets and settings on GitHub; the lock in `scaffold/session/`; `docs/ROADMAP.md` with issue links.
- **Exit:** `F-ROADMAP` passes, and every `G-` item except `G-PR` passes, is not available, or is confirmed by the owner. A step still waiting on the owner need not hold up Stage 7, except deleting `codeql.yml`, which `F-CODEQL` needs before the pull request is opened: the pull request body lists the rest, and `finish` refuses until they are settled.
