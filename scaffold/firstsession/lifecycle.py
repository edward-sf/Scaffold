"""The start and the end of the first session: `init` (Stage 0) and `finish` (Stage 8).

Every import is at module top, because `finish` deletes the package it is running from.
"""

import shutil
import sys
from collections.abc import Mapping

from firstsession import check, report
from firstsession.git import Git
from firstsession.github import GhError, GhMissing, GitHub, Runner
from firstsession.markers import BANNER_BEGIN, BANNER_END, find_markers, strip_banner
from firstsession.paths import Paths
from firstsession.state import NotInitialised, RepoIdentity, load_repo, save_repo

REFUSED = "finish refused: nothing was removed"
SCAFFOLD_COMMIT = "chore: remove first-session scaffold"
WORKFLOW_COMMIT = "ci: remove first-session workflow"
FINISHED = """\
Scaffold is removed in two commits. Push them, then update the pull request body with the report above.
If the push is refused because it changes a workflow file, run:
    git reset --hard HEAD~1 && git push
and ask the owner to delete .github/workflows/first-session.yml on this branch."""


def _error(message: str) -> None:
    print(f"first-session: {message}", file=sys.stderr)


# -- init ----------------------------------------------------------------------

def init(paths: Paths, runner: Runner, env: Mapping[str, str]) -> int:
    """Check the prerequisites, then remove scaffold/dev/ and record the repository's identity. Changes nothing
    unless every prerequisite holds; running it again is harmless."""
    git = Git(paths.root)
    where = _repository(env, git)
    if where is None:
        _error("cannot tell which GitHub repository this is; set GH_REPO=owner/name")
        return 2
    owner, name = where
    try:
        answer = GitHub(owner, name, runner).request("GET", "")
    except GhMissing:
        _error("the GitHub CLI (gh) is not installed")
        return 2
    except GhError:
        answer = None
    if answer is None or not answer.ok or not isinstance(answer.data, dict):
        _error(f"gh cannot read {owner}/{name}; sign in with gh auth login or give this agent access to the repository")
        return 2
    data = answer.data
    if data.get("is_template"):
        _error("this is the Scaffold template itself; create a repository from it and run the first session there")
        return 2

    problems = []
    if data.get("default_branch") != "main":
        problems.append(f'the default branch is "{data.get("default_branch")}"; the conventions and workflows here '
                        'expect "main" — rename it under Settings → Branches')
    if not data.get("has_issues"):
        problems.append("issues are turned off; turn them on under Settings → General → Features")
    pushable, message = git.can_push()
    if not pushable:
        first_line = message.partition("\n")[0]
        problems.append(f"this agent cannot push to the repository: {first_line}; give its credential write access")
    if problems:
        for problem in problems:
            _error(problem)
        return 2

    if paths.dev.exists():
        shutil.rmtree(paths.dev)
    paths.session.mkdir(parents=True, exist_ok=True)
    private = bool(data.get("private"))
    save_repo(paths, RepoIdentity(owner, name, private, data["default_branch"]))
    print(f"Repository: {owner}/{name} ({'private' if private else 'public'})")
    print("Next: read Stage 1 in scaffold/PLAYBOOK.md.")
    return 0


def _repository(env: Mapping[str, str], git: Git) -> tuple[str, str] | None:
    """(owner, name) from GH_REPO when it is set, otherwise from the origin remote; None if neither tells."""
    value = env.get("GH_REPO", "")
    if not value:
        return git.origin()
    owner, _, name = value.partition("/")
    return (owner, name) if owner and name and "/" not in name else None


# -- finish --------------------------------------------------------------------

def finish(paths: Paths, runner: Runner) -> int:
    """Refuse unless the tree is clean and nothing blocks; then remove scaffold/ and the banner in one commit and
    the first-session workflow in a second. Any git failure puts the repository back where it was."""
    try:
        repo = load_repo(paths)
    except NotInitialised as e:
        _error(str(e))
        return 2
    git = Git(paths.root)
    if not git.is_clean():
        _error("commit or discard your changes first")
        return 1
    results = check.run(paths, GitHub(repo.owner, repo.name, runner))
    blockers = check.blocking(results)
    if blockers:
        for r in blockers:
            print(f"{r.status.value}  {r.id}  {r.detail}", file=sys.stderr)
        _error(REFUSED)
        return 1
    summary = report.markdown(results, repo)
    start = git.run("rev-parse", "HEAD").stdout.strip()

    removed = git.run("rm", "-r", "-q", "scaffold")
    if removed.returncode != 0:
        return _put_back(git, start, removed.stderr)
    agents = paths.root / "AGENTS.md"
    agents.write_text(strip_banner(agents.read_text(encoding="utf-8")), encoding="utf-8")
    added = git.run("add", "AGENTS.md")
    if added.returncode != 0:
        return _put_back(git, start, added.stderr)
    left = _markers(paths, git.ls_files())
    if left:
        return _put_back(git, start, "\n".join(left))
    workflow = paths.workflow.relative_to(paths.root).as_posix()
    steps = (("commit", "-q", "-m", SCAFFOLD_COMMIT), ("rm", "-q", workflow), ("commit", "-q", "-m", WORKFLOW_COMMIT))
    for step in steps:
        done = git.run(*step)
        if done.returncode != 0:
            return _put_back(git, start, done.stderr or done.stdout)

    print(summary)
    print()
    print(FINISHED)
    return 0


def _markers(paths: Paths, tracked: list[str]) -> list[str]:
    """`<path>:<line>: <text>` of every marker line in the tracked files, in line order. Once the banner has been
    stripped, a banner line that is left counts as a marker too: no trace of the first session may survive."""
    found = []
    for rel in tracked:
        path = paths.root / rel
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")
            banner = [(n, line) for n, line in enumerate(text.splitlines(), 1)
                      if line.strip() in (BANNER_BEGIN, BANNER_END)]
            found += [f"{rel}:{n}: {line.strip()}" for n, line in sorted(banner + find_markers(text))]
    return found


def _put_back(git: Git, start: str, message: str) -> int:
    """Reset the repository to the commit `finish` started from, print why and refuse."""
    git.run("reset", "-q", "--hard", start)
    print(message.strip(), file=sys.stderr)
    _error(REFUSED)
    return 1
