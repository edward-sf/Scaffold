"""Shared test helpers: a fresh instance of the template, a client on the fake, the fixture manifest and docs,
and the AppliedInstance mixin."""

import contextlib
import io
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from dev.fake_github import FakeGitHub
from firstsession.apply import reconcile
from firstsession.cli import main
from firstsession.git import Git
from firstsession.lifecycle import install_skeletons
from firstsession.github import GitHub
from firstsession.manifest import Manifest, load
from firstsession.markers import BANNER_BEGIN, BANNER_END
from firstsession.paths import Paths
from firstsession.render import INSTALL_ONCE, render_all
from firstsession.state import IssueRef, Lock, RepoIdentity, load_lock, save_repo

FIXTURES = Path(__file__).resolve().parent / "fixtures"
TEMPLATE = FIXTURES / "template"
# The agent-guide fixtures have lowercase names so that no agent harness loads them as instructions.
DOCS ={"README.md": "README.md", "LICENSE": "LICENSE", "PRODUCT.md": "docs/PRODUCT.md",   # fixture -> destination
        "adr.md": "docs/adr/0001-stack.md", "agents.md": "AGENTS.md", "claude.md": "CLAUDE.md",
        "copilot-instructions.md": ".github/copilot-instructions.md"}
_WRITE_LINE = re.compile(r"(?m)^.*<!--\s*scaffold:write\b.*$")

LOCK = Lock(1, {"v0.1.0": IssueRef(1, 1001), "scaffold": IssueRef(2, 1002), "reserve": IssueRef(3, 1003),
                "prepare-v0-1-0": IssueRef(4, 1004), "v1.0.0": IssueRef(5, 1005),
                "prepare-v1-0-0": IssueRef(6, 1006)})
REPO = RepoIdentity("octo", "demo", False, "main")


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def make_instance(tmp: Path, template: bool = True) -> Paths:
    """Build a new repository in tmp from the template fixture (with template=False, from a one-line README alone),
    then install the three skeletons as init does: what init leaves behind."""
    tmp = Path(tmp)
    if template:
        shutil.copytree(TEMPLATE, tmp, dirs_exist_ok=True)
    else:
        (tmp / "README.md").write_text("# Demo\n", encoding="utf-8")
    _git(tmp, "init", "-q", "-b", "main")
    _git(tmp, "config", "user.name", "Scaffold Tests")
    _git(tmp, "config", "user.email", "tests@example.invalid")
    _git(tmp, "config", "commit.gpgsign", "false")
    _git(tmp, "add", "-A")
    _git(tmp, "commit", "-q", "-m", "Initial commit")
    _git(tmp, "switch", "-q", "-c", "docs/first-session")         # init refuses on main
    p = Paths(tmp)
    install_skeletons(p)
    save_repo(p, RepoIdentity("octo", "demo", False, "main"))
    return p


def commit_on_main(p: Paths, *rels: str, merge: bool = False) -> None:
    """Commit the working-tree content of `rels` to the local `main`, leaving the checked-out branch, its index and
    its working tree as they are. With no `origin`, `main` is what the tool reads as the default branch. With
    `merge`, the session's branch then takes `main` in, so that the files are what the branch started from."""
    root, index = p.root, p.root / ".git" / "scratch-index"
    env = {**os.environ, "GIT_INDEX_FILE": str(index)}
    def run(*args: str, **kw) -> str:
        return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True, env=env,
                              **kw).stdout.strip()
    run("read-tree", "main")
    for rel in rels:
        blob = run("hash-object", "-w", rel)
        run("update-index", "--add", "--cacheinfo", f"100644,{blob},{rel}")
    commit = run("commit-tree", "-p", "main", "-m", "On main", run("write-tree"))
    run("update-ref", "refs/heads/main", commit)
    index.unlink()
    if merge:
        for rel in rels:      # the branch takes main's version of the file in: its own is put aside
            if subprocess.run(["git", "cat-file", "-e", f"HEAD:{rel}"], cwd=root, capture_output=True).returncode == 0:
                subprocess.run(["git", "checkout", "-q", "HEAD", "--", rel], cwd=root, check=True, capture_output=True)
            else:
                (root / rel).unlink()
        subprocess.run(["git", "merge", "-q", "--no-edit", "main"], cwd=root, check=True, capture_output=True)


def client(fake: FakeGitHub) -> GitHub:
    return GitHub(fake.owner, fake.repo, fake.runner)


def fixture_manifest() -> Manifest:
    return load(FIXTURES / "manifest.toml")


def write_valid_docs(p: Paths) -> None:
    """Complete the documents of the instance at p: copy fixtures/docs into place, keeping the banner at the top
    of AGENTS.md, and replace every scaffold:write line of the installed templates with "Written for the test."."""
    agents = (p.root / "AGENTS.md").read_text(encoding="utf-8")
    banner = agents[agents.index(BANNER_BEGIN):agents.index(BANNER_END) + len(BANNER_END)]
    for name, dest in DOCS.items():
        text = (FIXTURES / "docs" / name).read_text(encoding="utf-8")
        if dest == "AGENTS.md":
            text = f"{banner}\n\n{text}"
        target = p.root / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    for dest in INSTALL_ONCE:
        target = p.root / dest
        text = _WRITE_LINE.sub("Written for the test.", target.read_text(encoding="utf-8"))
        target.write_text(text, encoding="utf-8")


class AppliedInstance:
    """A mixin for unittest.TestCase: an instance with Gate 2 recorded, the fixture manifest applied to
    `self.fake`, its files rendered and written, docs pull request #7 open on the fake, and everything staged.

    Sets self.p, self.m, self.repo, self.fake and self.lock.
    """

    def setUp(self):
        super().setUp()
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.p = make_instance(Path(self.tmp.name))
        self.m = fixture_manifest(); self.repo = REPO; self.fake = FakeGitHub()
        shutil.copy(FIXTURES / "manifest.toml", self.p.manifest)
        (self.p.root / "docs/adr").mkdir(parents=True); (self.p.root / "docs/adr/0001-stack.md").write_text("x")
        with contextlib.redirect_stdout(io.StringIO()):
            main(["record", "gate", "2", "--text", "Approved."], paths=self.p)
        reconcile(client(self.fake), self.m, self.repo, self.p, dry_run=False)
        self.lock = load_lock(self.p); render_all(self.m, self.repo, self.lock, self.p); write_valid_docs(self.p)
        self.fake.add_pull(7, "docs: establish product spec and roadmap", "docs/first-session")
        Git(self.p.root).run("add", "-A")
