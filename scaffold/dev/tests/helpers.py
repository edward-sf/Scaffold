"""Shared test helpers: a fresh instance of the template, a client on the fake, the fixture manifest."""

import shutil
import subprocess
from pathlib import Path

from dev.fake_github import FakeGitHub
from firstsession.github import GitHub
from firstsession.manifest import Manifest, load
from firstsession.paths import Paths
from firstsession.state import IssueRef, Lock, RepoIdentity, save_repo

FIXTURES = Path(__file__).resolve().parent / "fixtures"
TEMPLATE_ROOT = Path(__file__).resolve().parents[3]
SKIPPED = ("scaffold/dev/", "scaffold/session/")

LOCK = Lock(1, {"v0.1.0": IssueRef(1, 1001), "scaffold": IssueRef(2, 1002), "reserve": IssueRef(3, 1003),
                "v1.0.0": IssueRef(4, 1004), "release": IssueRef(5, 1005)})
REPO = RepoIdentity("octo", "demo", False, "main")


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def make_instance(tmp: Path) -> Paths:
    """Copy the template's files, except scaffold/dev and scaffold/session, into tmp as a new repository."""
    tmp = Path(tmp)
    listed = _git(TEMPLATE_ROOT, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    for name in sorted(set(filter(None, listed.split("\0")))):
        src = TEMPLATE_ROOT / name
        if name.startswith(SKIPPED) or not src.is_file():
            continue
        dst = tmp / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    _git(tmp, "init", "-q", "-b", "main")
    _git(tmp, "config", "user.name", "Scaffold Tests")
    _git(tmp, "config", "user.email", "tests@example.invalid")
    _git(tmp, "config", "commit.gpgsign", "false")
    _git(tmp, "add", "-A")
    _git(tmp, "commit", "-q", "-m", "Initial commit")
    p = Paths(tmp)
    save_repo(p, RepoIdentity("octo", "demo", False, "main"))
    return p


def client(fake: FakeGitHub) -> GitHub:
    return GitHub(fake.owner, fake.repo, fake.runner)


def fixture_manifest() -> Manifest:
    return load(FIXTURES / "manifest.toml")
