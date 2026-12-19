"""The start and the end of the first session: `init` (Stage 0) and `finish` (Stage 8).

The tool runs from the plugin against the project, so neither command touches the tool itself.
"""

import shutil
import sys
from collections.abc import Mapping
from pathlib import Path

from firstsession import check, report
from firstsession.git import PUSH_CHECK_TIMED_OUT, Git, GitError
from firstsession.github import GhError, GhMissing, GitHub, Runner
from firstsession.markers import BANNER_BEGIN, BANNER_END, find_markers, strip_banner
from firstsession.paths import Paths
from firstsession.state import NotInitialised, RepoIdentity, load_repo, save_repo

REFUSED = "finish refused: nothing was removed"
SESSION_COMMIT = "chore: remove the first session's state"
# Skeletons `init` installs: the project's path -> the template, under the plugin's templates/.
SKELETONS = {"AGENTS.md": "project/AGENTS.md", "CLAUDE.md": "project/CLAUDE.md",
             ".github/copilot-instructions.md": "project/copilot-instructions.md"}
# A repository is a new project when every path on its default branch is one of these or lies under .github/.
NEW_PROJECT_FILES = ("README", "README.md", "LICENSE", "LICENSE.md", "LICENSE.txt", ".gitignore", ".gitattributes",
                     ".editorconfig", "AGENTS.md", "CLAUDE.md")
LISTED_PATHS = 10
SESSION_BRANCH = "docs/first-session"         # the branch a first session works on, unless its harness names another
NEW_BRANCH = f"git switch -c {SESSION_BRANCH}"
PRIVATE_ON_FREE = """\
On the GitHub Free plan, GitHub offers rulesets, secret scanning and push protection, and code scanning only to
public repositories. If GitHub declines any of them for this private repository, the first session records it as
not available, and SECURITY.md states the gap."""
FINISHED = ("The first session's state is removed in one commit. Push it, then update the pull request body with the "
            "report above.")


def _error(message: str) -> None:
    print(f"first-session: {message}", file=sys.stderr)


# -- init ----------------------------------------------------------------------

def init(paths: Paths, runner: Runner, env: Mapping[str, str]) -> int:
    """Check the prerequisites, then install the three skeletons and record the repository's identity. Changes
    nothing unless every prerequisite holds; run again, it does not install the skeletons again. GH_REPO, when set,
    must name the same repository as a GitHub `origin`."""
    git = Git(paths.root)
    if not git.has_origin():
        where = _repository(env, git)
        of = f"{where[0]}/{where[1]}" if where else "a GitHub repository"
        _error(f"this directory is not a checkout of {of}: it has no origin remote; run init in a clone of the "
               "repository")
        return 2
    where = _repository(env, git)
    if where is None:
        _error("cannot tell which GitHub repository this is; set GH_REPO=owner/name")
        return 2
    owner, name = where
    origin = git.origin()
    if origin is not None and "/".join(origin).lower() != f"{owner}/{name}".lower():   # GitHub ignores letter case
        _error(f"GH_REPO names {owner}/{name}, but origin is {origin[0]}/{origin[1]} on GitHub; set GH_REPO to the "
               "repository this checkout belongs to, or unset it")
        return 2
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

    problems = []
    if data.get("default_branch") != "main":
        problems.append(f'the default branch is "{data.get("default_branch")}"; the conventions and workflows here '
                        'expect "main" — rename it under Settings → Branches')
    if not data.get("has_issues"):
        problems.append("issues are turned off; turn them on under Settings → General → Features")
    # With no commit in the checkout there is nothing to push, so the check could only fail for the wrong reason.
    pushable, message = git.can_push() if git.has_commit() else (True, "")
    if not pushable:
        first_line = message.partition("\n")[0]
        remedy = ("check the network and that `origin` is reachable, then run init again"
                  if first_line.startswith(PUSH_CHECK_TIMED_OUT) else "give its credential write access")
        problems.append(f"this agent cannot push to the repository: {first_line}; {remedy}")
    if problems:
        for problem in problems:
            _error(problem)
        return 2

    if _is_inside(paths.home, paths.root):
        _error("this is the scaffold plugin's own repository; run the first session in the project's repository")
        return 2
    try:
        on_main = git.branch_files("main")
    except GitError as e:
        return _unreadable("main", e)
    if on_main is None:
        _error('the default branch "main" has no commit yet; the repository\'s owner gives it its first commit '
               "(adding a README on GitHub is enough), then run init again")
        return 2
    held = sorted(path for path in on_main if path not in NEW_PROJECT_FILES and not path.startswith(".github/"))
    if held:
        more = f", and {len(held) - LISTED_PATHS} more" if len(held) > LISTED_PATHS else ""
        _error(f"this repository is not a new project: it already holds {', '.join(held[:LISTED_PATHS])}{more}; "
               "bringing an existing project to the conventions is not part of the first session")
        return 2

    if not git.has_commit():
        _error('this checkout has no commit, but "main" on origin has; cut the session\'s branch from it, for example: '
               "git switch -c docs/first-session origin/main")
        return 2
    branch = git.current_branch()
    if not paths.repo.exists():
        try:
            under_way = git.origin_branch_holds(SESSION_BRANCH, paths.repo.relative_to(paths.root).as_posix())
        except GitError as e:
            return _unreadable(SESSION_BRANCH, e)
        if under_way is not None and not git.descends_from(under_way):
            _error(_under_way(git, branch, under_way))
            return 2
    if branch == "main":
        _error(f'you are on "main"; create the session\'s branch first, for example: {NEW_BRANCH}')
        return 2
    if branch is None:
        _error("no branch is checked out (HEAD is detached); create the session's branch first, for example: "
               f"{NEW_BRANCH}")
        return 2
    if not paths.repo.exists():
        unsaved = git.uncommitted(*SKELETONS)
        if unsaved:
            for path in unsaved:
                _error(f"{path} has uncommitted changes; commit or discard them, then run init again")
            return 2
        earlier = {path: (paths.root / path).read_bytes() for path in SKELETONS if (paths.root / path).is_file()}
        replaced = install_skeletons(paths)
        print(f"Installed: {', '.join(SKELETONS)}")
        for path in replaced:
            where = "on main" if _main_text(git, path) == earlier.get(path) else "in this branch's history"
            print(f"Replaced: {path} (the earlier text is {where})")
    paths.session.mkdir(parents=True, exist_ok=True)
    private = bool(data.get("private"))
    save_repo(paths, RepoIdentity(owner, name, private, data["default_branch"]))
    print(f"Repository: {owner}/{name} ({'private' if private else 'public'})")
    if private:
        print(PRIVATE_ON_FREE)
    print("Next: follow Stage 1 of the scaffold:first-session skill.")
    return 0


def install_skeletons(paths: Paths) -> list[str]:
    """Write the three skeletons into the project, replacing what is there; return the paths that were there with
    other text."""
    replaced = []
    for path, template in SKELETONS.items():
        target = paths.root / path
        if target.exists() and target.read_bytes() != (paths.templates / template).read_bytes():
            replaced.append(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(paths.templates / template, target)
    return replaced


def _under_way(git: Git, branch: str | None, session: str) -> str:
    """The refusal for a session already under way on `origin`, with the remedy that works from where the checkout is:
    `session` is the ref `origin`'s session branch was fetched to, and `branch` the checked-out branch."""
    start_over = "To start over instead, the owner deletes that branch on GitHub"
    under_way = f"a first session is already under way on origin/{SESSION_BRANCH}"
    if branch != SESSION_BRANCH:
        return (f"{under_way}; resume it there (git switch {SESSION_BRANCH}), or start your own branch from its head, "
                f"then run check. {start_over}")
    if git.has_own_commits(session):
        return (f"{under_way}, and this local {SESSION_BRANCH} has commits of its own that origin's lacks; start your "
                f"own branch from origin's head (git switch -c <a-new-branch-name> origin/{SESSION_BRANCH}), then run "
                f"check. {start_over}")
    return (f"{under_way}, and this local {SESSION_BRANCH} does not hold it; put this branch on it "
            f"(git switch -C {SESSION_BRANCH} origin/{SESSION_BRANCH}), then run check. {start_over}")


def _unreadable(branch: str, error: GitError) -> int:
    _error(f'could not read "{branch}" from origin: {error}; check the network and that this agent can read the '
           "repository, then run init again")
    return 2


def _main_text(git: Git, rel: str) -> bytes | None:
    """The bytes of `rel` on `main` as just fetched; None where `main` has no such file or cannot be read."""
    try:
        return git.branch_file("main", rel)
    except GitError:
        return None


def _is_inside(path: Path, folder: Path) -> bool:
    return path.resolve().is_relative_to(folder.resolve())


def _repository(env: Mapping[str, str], git: Git) -> tuple[str, str] | None:
    """(owner, name) from GH_REPO when it is set, otherwise from the origin remote; None if neither tells."""
    value = env.get("GH_REPO", "")
    if not value:
        return git.origin()
    owner, _, name = value.partition("/")
    return (owner, name) if owner and name and "/" not in name else None


# -- finish --------------------------------------------------------------------

def finish(paths: Paths, runner: Runner) -> int:
    """Refuse unless the tree is clean and nothing blocks; then remove scaffold/session/ and the banner in one commit.
    Any failure on the way, an exception or an interrupt included, puts
    the repository back at the commit it started from."""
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
    try:
        problem = _remove(paths, git)
    except Exception as e:
        problem = " ".join(f"{type(e).__name__}: {e}".splitlines())
    except BaseException:
        if not _reset(git, start):
            _error(_unrestored(start))
        raise
    if problem is not None:
        return _put_back(git, start, problem)
    shutil.rmtree(paths.session, ignore_errors=True)       # files git ignored, such as caches, are all that is left
    try:
        paths.scaffold.rmdir()                             # only where the session was all it held
    except OSError:
        pass
    print(summary)
    print()
    print(FINISHED)
    return 0


def _remove(paths: Paths, git: Git) -> str | None:
    """Make the commit. None if it is made; otherwise why not, with the repository left for the caller to
    reset. AGENTS.md is read and written without decoding loss or newline translation."""
    removed = git.run("rm", "-r", "-q", paths.session.relative_to(paths.root).as_posix())
    if removed.returncode != 0:
        return removed.stderr
    agents = paths.root / "AGENTS.md"
    with agents.open(encoding="utf-8", errors="surrogateescape", newline="") as f:
        stripped = strip_banner(f.read())
    with agents.open("w", encoding="utf-8", errors="surrogateescape", newline="") as f:
        f.write(stripped)
    added = git.run("add", "AGENTS.md")
    if added.returncode != 0:
        return added.stderr
    left = _markers(paths, git.ls_files())
    if left:
        return "\n".join(left)
    done = git.run("commit", "-q", "-m", SESSION_COMMIT)
    if done.returncode != 0:
        return done.stderr or done.stdout
    return None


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
    """Reset the repository to the commit finish started from, then print why finish stopped and refuse. The reset
    comes first, so that nothing that goes wrong while printing can stop it."""
    restored = _reset(git, start)
    print(message.strip(), file=sys.stderr)
    _error(REFUSED if restored else _unrestored(start))
    return 1


def _reset(git: Git, start: str) -> bool:
    """`git reset --hard start`; True if it worked."""
    return git.run("reset", "-q", "--hard", start).returncode == 0


def _unrestored(start: str) -> str:
    return f"could not restore the repository; run: git reset --hard {start}"
