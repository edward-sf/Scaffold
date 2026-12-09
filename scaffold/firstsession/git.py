"""The few git commands the tool runs, in the repository at `root`."""

import os
import re
import subprocess
from collections.abc import Mapping
from pathlib import Path

# A push of HEAD to this branch, with --dry-run, tells whether the remote would accept a push; nothing is created.
ACCESS_CHECK = "HEAD:refs/heads/first-session-access-check"

_GITHUB_REMOTE = re.compile(r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)"
                            r"([^/\s]+)/([^/\s]+?)(?:\.git)?")


def parse_remote(url: str) -> tuple[str, str] | None:
    """(owner, repo) of a GitHub remote URL in the https, scp-like or ssh form; None for anything else."""
    match = _GITHUB_REMOTE.fullmatch(url.strip())
    return (match.group(1), match.group(2)) if match else None


class Git:
    def __init__(self, root: Path):
        self.root = Path(root)

    def run(self, *args: str, env: Mapping[str, str] | None = None) -> subprocess.CompletedProcess:
        """Run `git <args>` in the repository and capture its output as text; a non-zero exit does not raise.
        `env` adds variables to the environment git runs in."""
        return subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True,
                              env={**os.environ, **env} if env else None)

    def ls_files(self) -> list[str]:
        """The tracked paths, relative to the root. Raises RuntimeError if git cannot list them."""
        result = self.run("ls-files", "-z")
        if result.returncode != 0:
            raise RuntimeError(f"git ls-files failed: {result.stderr.strip()}")
        return [path for path in result.stdout.split("\0") if path]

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
        Neither git nor ssh may prompt, so a missing credential fails at once instead of waiting for input."""
        no_prompt = {"GIT_TERMINAL_PROMPT": "0",
                     "GIT_SSH_COMMAND": os.environ.get("GIT_SSH_COMMAND", "ssh -o BatchMode=yes")}
        result = self.run("push", "--dry-run", "origin", ACCESS_CHECK, env=no_prompt)
        return result.returncode == 0, (result.stderr or result.stdout).strip()
