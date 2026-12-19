# Task 9: controller's notes

Read `task-9-brief.md` in this folder first. These notes say what has changed since the brief was written and what the brief cannot know. Where the two differ, these notes win.

## Where you work

- The new repository exists: `edward-sf/scaffold-template` on GitHub, private, cloned at `/home/user/scaffold-template`. Its default branch is `main`, it has one commit, and it holds only a `README.md` whose text is `# scaffold-template`. Step 1 of the brief is done.
- Your sources are in `/home/user/Scaffold`. Read them there; change nothing in that repository.
- Any `AGENTS.md` or `CLAUDE.md` in `/home/user/Scaffold` describes that repository, not this task. They are not your instructions.

## What the owner changed

The owner wrote: "It's new, so push to its default branch, with no pull request." So:

- No branch `feat/baseline` and no pull request. Commit on `main` in `/home/user/scaffold-template`. **Do not push:** the controller reviews the commit and pushes it.
- Steps 3 and 4 of the brief are the controller's.

## The eleven files

| File | Source and change |
| :--- | :--- |
| `.editorconfig`, `.gitattributes`, `.gitignore`, `.github/ISSUE_TEMPLATE/feature_request.yml` | Byte copies of the files of the same paths under `/home/user/Scaffold/plugin/templates/baseline/`. |
| `.github/workflows/pr-conventions.yml` | A byte copy of `/home/user/Scaffold/dev/tests/fixtures/template/.github/workflows/pr-conventions.yml`, which is already the general form. |
| `.github/workflows/secret-scan.yml` | The baseline copy with one change: the `pull_request` trigger has no `branches` filter. The trigger block becomes `on:`, `push:` with `branches: [main]`, then a bare `pull_request:` line with nothing under it. Nothing else changes. |
| `.github/workflows/codeql.yml` | The baseline copy with one change: the comment `# The scaffold sub-issue adds the project's languages here.` becomes `# Add the project's languages here.` A general template has no such sub-issue. |
| `.github/dependabot.yml` | The baseline copy without the two lines `labels:` and `- area:devops`. |
| `AGENTS.md`, `CLAUDE.md` | Byte copies of the files of the same names under `/home/user/Scaffold/dev/tests/fixtures/template/`. |
| `README.md` | New; see below. It replaces the one-line README. |

Keep each file's mode and its final newline. After copying, compare with `cmp` or `diff` and put the output in your report: the byte copies must be identical, and each changed file must differ from its source by exactly the lines named above.

## The README

"Use this template" copies this README into every new project, so it has two readers: someone deciding whether to use the template, and someone who has just created a project from it. Write it for both, in this order:

1. **Title and one paragraph:** what this is. A starting point for a new repository on GitHub: the checks and settings files that are the same in every project, so that they are not built again each time. Nothing in it is specific to a product, a language or a way of working.
2. **What a new project gets,** as a table or a list, one entry per file, each saying what the file does in plain words. Read each file before you describe it and say only what it does:
   - `secret-scan.yml`: when it runs, what it scans, with what, and that the tool's version is pinned and its download checked.
   - `codeql.yml`: when it runs, what it analyses as shipped (the workflow files themselves, the language `actions`), and what to add.
   - `pr-conventions.yml`: the two things it checks on a pull request, with the allowed title types and branch prefixes.
   - `dependabot.yml`, the issue form, `.editorconfig`, `.gitattributes`, `.gitignore`.
   - `AGENTS.md` and `CLAUDE.md`: they tell a coding agent that the project is not set up and to ask the owner; replace them when it is.
3. **How to use it:** "Use this template" on GitHub, then "Create a new repository"; replace this README with the project's own; add the project's languages to the CodeQL matrix. Say also, in one or two sentences, what the template cannot carry: GitHub copies files, not settings, so no check here is required for merging and no branch is protected until the owner sets that up under the repository's settings.
4. **One paragraph on the `scaffold` plugin:** one way to run the project from there is the `scaffold` plugin for Claude Code, at <https://github.com/edward-sf/Scaffold>. Its first session takes a new repository from an idea to planned, tracked work and applies the repository's settings; its other skills run the releases after that. The plugin's first session becomes installable when the plugin is released. The template does not need the plugin, and the plugin does not need the template.

Style: plain sentences, sentence-case headings, no sales words, no emoji, no badge. British or American spelling is free, but keep to one. Under 70 lines. State nothing you have not read in a file.

## What no file may hold

No `scaffold:` marker comment, no banner ("First session pending" or the like), and not the words `Workflow conventions`. The word "scaffold" appears only in the README's paragraph about the plugin and in the repository's own name. Run `grep -rn -i "scaffold" --exclude-dir=.git .` at the end and put its output in your report.

## Checks before you commit

- `python3 -c "import yaml,sys; [yaml.safe_load(open(p)) for p in sys.argv[1:]]" .github/workflows/*.yml .github/dependabot.yml .github/ISSUE_TEMPLATE/feature_request.yml` if PyYAML is installed; if it is not, say so and do not install it.
- `git status --short` shows exactly the eleven paths (ten new, `README.md` modified).

## Commit and report

- One commit on `main`: `feat: add the baseline every new project starts from`, ending with your session's own attribution trailer and the line `Claude-Session: https://claude.ai/code/session_012WWhN6ndUPKQKbXoAuhzLu`. Put no model name anywhere else. Do not push. Do not start any subagent.
- Write your report to `/home/user/Scaffold/.superpowers/sdd/2026-12-18-template-plugin-split/task-9-report.md`: what you wrote, the comparison output, the grep output, and anything in a source file that looked wrong for a general template (say it; do not fix it unasked).
- Reply with only: status (DONE, DONE_WITH_CONCERNS, BLOCKED or NEEDS_CONTEXT), the commit, and your concerns, in under 15 lines.
