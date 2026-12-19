"""The few git commands the tool runs, in the repository at `root`."""

import os
import re
import subprocess
from pathlib import Path

# A push of HEAD to this branch, with --dry-run, tells whether the remote would accept a push; nothing is created.
ACCESS_CHECK = "HEAD:refs/heads/first-session-access-check"
PUSH_CHECK_TIMEOUT = 60  # seconds
PUSH_CHECK_TIMED_OUT = "the push check timed out"    # how can_push's message begins when the check took too long

_GITHUB_REMOTE = re.compile(r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)"
                            r"([^/\s]+)/([^/\s]+?)(?:\.git)?")


def parse_remote(url: str) -> tuple[str, str] | None:
    """(owner, repo) of a GitHub remote URL in the https, scp-like or ssh form; None for anything else."""
    match = _GITHUB_REMOTE.fullmatch(url.strip())
    return (match.group(1), match.group(2)) if match else None


def _no_prompt_env() -> dict[str, str]:
    return {**os.environ, "GIT_TERMINAL_PROMPT": "0", "SSH_ASKPASS_REQUIRE": "never"}


class GitError(Exception):
    """git could not do what was asked, for a reason other than the answer being \"no\"."""


class NoSharedHistory(GitError):
    """`HEAD` and the default branch have no commit in common, so what the branch started from cannot be found."""


def unreadable_reason(error: GitError, branch: str, then: str) -> str:
    """What to tell the reader where `branch` could not be read: fetching helps where its ref is missing, and
    does not where the checked-out branch shares no history with it, or where a shallow clone lacks the shared
    commits. `then` is what they run again."""
    if isinstance(error, NoSharedHistory):
        return (f"this branch shares no history with {branch}, or this clone is shallow and lacks the commits they "
                f"share; git rev-parse --is-shallow-repository tells which: where it prints true, run git fetch "
                f"--unshallow origin first, and where it prints false, cut the session's branch from {branch}")
    return f"could not read {branch}; run git fetch origin and {then} again"


class Git:
    def __init__(self, root: Path):
        self.root = Path(root)

    def run(self, *args: str) -> subprocess.CompletedProcess:
        """Run `git <args>` in the repository and capture its output as text; a non-zero exit does not raise."""
        return subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True)

    def ls_files(self) -> list[str]:
        """The tracked paths, relative to the root. Raises RuntimeError if git cannot list them."""
        result = self.run("ls-files", "-z")
        if result.returncode != 0:
            raise RuntimeError(f"git ls-files failed: {result.stderr.strip()}")
        return [path for path in result.stdout.split("\0") if path]

    def _network(self, *args: str) -> subprocess.CompletedProcess:
        """Run `git <args>` where it may reach the remote: nothing can prompt, as in `can_push`, and it gives up after
        PUSH_CHECK_TIMEOUT seconds with GitError."""
        try:
            return subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True,
                                  stdin=subprocess.DEVNULL, env=_no_prompt_env(), start_new_session=os.name == "posix",
                                  timeout=PUSH_CHECK_TIMEOUT)
        except subprocess.TimeoutExpired:
            raise GitError(f"git {args[0]} timed out after {PUSH_CHECK_TIMEOUT} seconds") from None

    def branch_files(self, branch: str) -> list[str] | None:
        """The tracked paths of `origin/<branch>`, after fetching it, or of the local `<branch>` where the repository
        has no `origin`; None where that branch has no commit. Raises GitError where origin cannot be read."""
        if self.run("remote", "get-url", "origin").returncode == 0:
            ref = f"refs/remotes/origin/{branch}"
            listed = self._network("ls-remote", "--exit-code", "origin", f"refs/heads/{branch}")
            if listed.returncode == 2:                                  # origin answered: it has no such branch
                return None
            fetched = listed if listed.returncode != 0 else self._network(
                "fetch", "-q", "origin", f"+refs/heads/{branch}:{ref}")
            if fetched.returncode != 0:
                raise GitError(((fetched.stderr or fetched.stdout).strip().splitlines() or ["git failed"])[0])
        else:
            ref = f"refs/heads/{branch}"
        if self.run("rev-parse", "--verify", "-q", f"{ref}^{{commit}}").returncode != 0:
            return None
        result = self.run("ls-tree", "-r", "-z", "--name-only", ref)
        if result.returncode != 0:
            raise RuntimeError(f"git ls-tree failed: {result.stderr.strip()}")
        return [path for path in result.stdout.split("\0") if path]

    def _default_ref(self, branch: str) -> str:
        """The ref `branch` is read from: `origin/<branch>` as last fetched, or the local branch with no `origin`.
        Raises GitError where it is not there."""
        origin = self.run("remote", "get-url", "origin").returncode == 0
        ref = f"refs/remotes/origin/{branch}" if origin else f"refs/heads/{branch}"
        if self.run("rev-parse", "--verify", "-q", f"{ref}^{{commit}}").returncode != 0:
            raise GitError(f"{'origin/' if origin else ''}{branch} is not there")
        return ref

    def _file_at(self, ref: str, rel: str) -> bytes | None:
        tree = subprocess.run(["git", "ls-tree", "-z", ref, "--", rel], cwd=self.root, capture_output=True)
        if tree.returncode != 0:
            raise GitError(tree.stderr.decode(errors="replace").strip() or "git ls-tree failed")
        if not tree.stdout:
            return None
        shown = subprocess.run(["git", "cat-file", "blob", f"{ref}:{rel}"], cwd=self.root, capture_output=True)
        return shown.stdout if shown.returncode == 0 else None          # a folder is not a file

    def file_at(self, commit: str, rel: str) -> bytes | None:
        """The bytes of `rel` at `commit`; None if it was not there. Raises GitError where git cannot read it."""
        return self._file_at(commit, rel)

    def branch_file(self, branch: str, rel: str) -> bytes | None:
        """The bytes of `rel` on `origin/<branch>` as last fetched, or on the local `<branch>` where the repository
        has no `origin`; None if that branch has no such file. Nothing is fetched. Raises GitError where the branch
        cannot be read, for example because it was never fetched."""
        return self._file_at(self._default_ref(branch), rel)

    def _start(self, branch: str) -> str:
        """The commit the checked-out branch started from: the merge base of `HEAD` and `<branch>`, read as
        `branch_file` reads it. Raises GitError where `<branch>` cannot be read, and NoSharedHistory where it shares
        no history with `HEAD`."""
        ref = self._default_ref(branch)
        base = self.run("merge-base", "HEAD", ref)
        if base.returncode != 0 or not base.stdout.strip():
            raise NoSharedHistory(f"HEAD and {branch} have no commit in common")
        return base.stdout.strip()

    def start_commit(self, branch: str) -> str:
        """The commit the checked-out branch started from, as `start_file` finds it. Raises as `start_file` does."""
        return self._start(branch)

    def start_file(self, branch: str, rel: str) -> bytes | None:
        """The bytes of `rel` as the checked-out branch found it: at the merge base of `HEAD` and `<branch>` (read as
        `branch_file` reads it); None if the file was not there. Raises GitError where `<branch>` cannot be read, and
        NoSharedHistory where it shares no history with `HEAD`."""
        return self._file_at(self._start(branch), rel)

    def start_paths(self, branch: str) -> set[str]:
        """The paths tracked at the commit the checked-out branch started from, as `start_file` finds it. Raises as
        `start_file` does."""
        result = self.run("ls-tree", "-r", "-z", "--name-only", self._start(branch))
        if result.returncode != 0:
            raise GitError(result.stderr.strip() or "git ls-tree failed")
        return {path for path in result.stdout.split("\0") if path}

    def has_origin(self) -> bool:
        """True if the repository has a remote named `origin`, wherever it points."""
        return self.run("remote", "get-url", "origin").returncode == 0

    def origin_branch_holds(self, branch: str, rel: str) -> str | None:
        """The ref `origin/<branch>` is fetched to, where `origin` has that branch and its head holds the file `rel`;
        None where it has no such branch or the branch has no such file. Reads `origin` as `branch_files` does, and
        raises GitError where it cannot be read."""
        listed = self._network("ls-remote", "--exit-code", "origin", f"refs/heads/{branch}")
        if listed.returncode == 2:                                      # origin answered: it has no such branch
            return None
        ref = f"refs/remotes/origin/{branch}"
        fetched = listed if listed.returncode != 0 else self._network(
            "fetch", "-q", "origin", f"+refs/heads/{branch}:{ref}")
        if fetched.returncode != 0:
            raise GitError(((fetched.stderr or fetched.stdout).strip().splitlines() or ["git failed"])[0])
        return ref if self.run("cat-file", "-e", f"{ref}:{rel}").returncode == 0 else None

    def descends_from(self, ref: str) -> bool:
        """True if `HEAD` is `ref` or has it among its ancestors."""
        return self.run("merge-base", "--is-ancestor", ref, "HEAD").returncode == 0

    def has_own_commits(self, session: str) -> bool:
        """True if `HEAD` has a commit that neither `session` nor `origin/main` (as last fetched) has. Where `origin`
        has no `main` ref, every commit of `HEAD` that `session` lacks counts."""
        main = self.run("rev-parse", "--verify", "-q", "refs/remotes/origin/main^{commit}").returncode == 0
        result = self.run("rev-list", "-n", "1", "HEAD", f"^{session}", *(["^refs/remotes/origin/main"] if main else []))
        return result.returncode == 0 and bool(result.stdout.strip())

    def has_commit(self) -> bool:
        """True if the checkout has at least one commit (HEAD names one)."""
        return self.run("rev-parse", "--verify", "-q", "HEAD^{commit}").returncode == 0

    def current_branch(self) -> str | None:
        """The checked-out branch, or None where HEAD is detached."""
        result = self.run("symbolic-ref", "--short", "-q", "HEAD")
        return result.stdout.strip() or None if result.returncode == 0 else None

    def uncommitted(self, *paths: str) -> list[str]:
        """Which of `paths` have changes that are staged, unstaged or untracked."""
        return [path for path in paths
                if self.run("status", "--porcelain", "--untracked-files=all", "--", path).stdout.strip()]

    def is_clean(self) -> bool:
        """True if `git status --porcelain` succeeds and lists nothing: no change, staged or not, no untracked file."""
        result = self.run("status", "--porcelain")
        return result.returncode == 0 and not result.stdout

    def origin(self) -> tuple[str, str] | None:
        """(owner, repo) from the URL of the `origin` remote, or None if there is none or it is not on GitHub."""
        result = self.run("remote", "get-url", "origin")
        return parse_remote(result.stdout) if result.returncode == 0 else None

    def can_push(self) -> tuple[bool, str]:
        """Whether `origin` would accept a push from this credential, and git's message, by a dry-run push.

        Nothing can prompt, so a missing credential fails at once: no stdin, no controlling terminal (a new session,
        on POSIX), GIT_TERMINAL_PROMPT=0 and SSH_ASKPASS_REQUIRE=never. The user's own ssh setup is used as it is.
        A check that takes longer than PUSH_CHECK_TIMEOUT seconds counts as a failure.
        """
        try:
            result = subprocess.run(["git", "push", "--dry-run", "origin", ACCESS_CHECK], cwd=self.root,
                                    capture_output=True, text=True, stdin=subprocess.DEVNULL,
                                    env=_no_prompt_env(),
                                    start_new_session=os.name == "posix", timeout=PUSH_CHECK_TIMEOUT)
        except subprocess.TimeoutExpired:
            return False, f"{PUSH_CHECK_TIMED_OUT} after {PUSH_CHECK_TIMEOUT} seconds"
        return result.returncode == 0, (result.stderr or result.stdout).strip()
