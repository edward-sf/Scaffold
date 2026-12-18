"""Where the tool finds the repository, its own files and the session state."""

import subprocess
from pathlib import Path


class Paths:
    """`root` is the project's repository; `home` is the plugin's directory, where the templates and specs live."""

    def __init__(self, root: Path, home: Path | None = None):
        self.root = Path(root)
        self.home = Path(home) if home is not None else Path(__file__).resolve().parents[2]
        self.scaffold = self.root / "scaffold"
        self.session = self.scaffold / "session"
        self.templates = self.home / "templates"
        self.specs = self.home / "specs"
        self.dev = self.scaffold / "dev"
        self.plugin = self.root / "plugin"                  # the scaffold plugin as a template carries it
        self.marketplace = self.root / ".claude-plugin"
        self.manifest = self.session / "manifest.toml"
        self.repo = self.session / "repo.json"
        self.lock = self.session / "lock.json"
        self.approvals = self.session / "approvals.json"
        self.unavailable = self.session / "unavailable.json"
        self.ruleset_out = self.session / "protect-main.json"
        self.release_ruleset_out = self.session / "protect-release.json"
        self.shipped = self.templates / "shipped.sha256"
        self.workflow = self.root / ".github/workflows/first-session.yml"

    @classmethod
    def discover(cls, cwd: Path | None = None) -> "Paths":
        """The project is the repository that holds `cwd`; outside any repository it is `cwd` itself."""
        cwd = Path.cwd() if cwd is None else Path(cwd)
        done = subprocess.run(["git", "-C", str(cwd), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        top = done.stdout.strip()
        return cls(Path(top) if done.returncode == 0 and top else cwd)
