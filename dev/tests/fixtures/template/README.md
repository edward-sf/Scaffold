# scaffold-template

A starting point for a new repository on GitHub. It holds the checks and settings files that are the same in every project, so they are not built again each time. Nothing in it is specific to a product, a language or a way of working.

## What a new project gets

| File | What it does |
| :--- | :--- |
| `.github/workflows/secret-scan.yml` | Runs on every pull request and on every push to `main`. Scans the full git history for secrets with gitleaks. The gitleaks version is pinned and the download is checked against a SHA-256 before it runs. |
| `.github/workflows/codeql.yml` | Runs on pushes and pull requests to `main`, every Monday, and on demand. As shipped it analyses the workflow files themselves (the language `actions`). Add the project's languages to the matrix. |
| `.github/workflows/pr-conventions.yml` | Checks two things on a pull request. The title must follow Conventional Commits, with one of the types `feat`, `fix`, `docs`, `chore`, `refactor`, `test`, `ci`, `perf`, `security`, `build` or `revert`. The head branch must start with `feat/`, `fix/`, `docs/`, `chore/`, `refactor/`, `test/`, `ci/`, `perf/` or `security/`, or with `dependabot/` or `renovate/`. |
| `.github/dependabot.yml` | Opens a pull request each week for out-of-date GitHub Actions, with the commit prefix `ci`. |
| `.github/ISSUE_TEMPLATE/feature_request.yml` | An issue form for a feature request: problem or use case, proposed solution, acceptance criteria. |
| `.editorconfig` | UTF-8, LF line endings, a final newline, no trailing whitespace except in Markdown files, two-space indents; tabs in a `Makefile`. |
| `.gitattributes` | Normalises text files to LF line endings. |
| `.gitignore` | Ignores local environment files (`.env` and similar, but not `.env.example`), editor and operating-system files, and a `tmp/` folder. |
| `AGENTS.md`, `CLAUDE.md` | Tell a coding agent that the project is not set up yet and that it should ask the owner how to proceed. `CLAUDE.md` points to `AGENTS.md`. Replace `AGENTS.md` when the project is set up; `CLAUDE.md` stays as it is, pointing to it. |

## How to use it

1. On GitHub, choose "Use this template", then "Create a new repository".
2. Replace this README with the project's own.
3. Add the project's languages to the matrix in `codeql.yml`.
4. Replace `AGENTS.md` with the project's own instructions for agents.

GitHub copies files, not settings. No check here is required for merging and no branch is protected until the owner sets that up in the new repository's settings.

CodeQL uploads its results to GitHub's code scanning. GitHub offers code scanning to public repositories and, for private ones, only where GitHub Code Security is enabled. Where it is not offered, the CodeQL run fails with the message `Code scanning is not enabled for this repository`. In that case, remove `.github/workflows/codeql.yml` or make the repository public.

## The scaffold plugin

One way to run a project created from this template is the `scaffold` plugin for Claude Code, at <https://github.com/edward-sf/Scaffold>. Its first session takes a new repository from an idea to planned, tracked work and applies the repository's settings; its other skills run the releases after that. The plugin's first session becomes installable when the plugin is released. The template does not need the plugin, and the plugin does not need the template.
