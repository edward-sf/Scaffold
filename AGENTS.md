# Working on the scaffold plugin

This repository is the `scaffold` Claude Code plugin and nothing else. Everything a user installs is under `plugin/`: four skills (`scaffold:first-session`, `scaffold:leg`, `scaffold:release` and `scaffold:design-foundation`), two command-line tools (`scaffold-first-session` and `scaffold-check`), and the templates and document standards the first session uses. Everything for working on the plugin is under `dev/`, which is never installed. `README.md` is the plugin's own, for the people who install it.

Read [`dev/README.md`](dev/README.md) first. It is the developer guide: the layout, how to run the tests, how a skill is changed, what is still owed before this work reaches `main`, and what has not yet been checked against live GitHub.

- **Run the tests** from the repository root with `dev/run-tests`, and on the floor version with `PYTHONPATH=plugin/scripts python3.11 -B -m unittest discover -s dev/tests -t .`. Their output must be pristine. `claude plugin validate .` must also pass.
- **Nothing under `plugin/` imports from `dev/`,** and nothing under `dev/` is installed with the plugin. Both tools are Python 3.11 or later, standard library only, and reach GitHub only through `gh api` on REST endpoints.
- **A skill is changed test-first,** as `dev/README.md` describes under "Changing a skill": run its scenario without the skill, change the skill, run the scenario with it, and record both in the scenario file.
- **Pull requests** go from a task branch to `main`. The branch name is `<type>/<short-kebab-summary>`, and the title is a Conventional Commit. `dev/README.md` lists the rest of the conventions.
- **Do not push to `main`.**
