"""The few git commands the tool runs, in the repository at `root`."""

import subprocess
from pathlib import Path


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
