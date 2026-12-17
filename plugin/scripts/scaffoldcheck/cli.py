"""The command line: `scaffold-check conventions [--repo OWNER/NAME] [--root PATH] [--format text|markdown]`."""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

from scaffoldcheck import conventions
from scaffoldcheck.github import GitHub, Runner
from scaffoldcheck.report import exit_code, render

_REPO = re.compile(r"[\w.-]+/[\w.-]+")
_REMOTE = re.compile(r"(?:https://(?:[^@/]+@)?github\.com/|ssh://git@github\.com/|git@github\.com:)"
                     r"([\w.-]+)/([\w.-]+?)(?:\.git)?/?")


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="scaffold-check",
        description="Read a repository and GitHub, and report each item as PASS, FAIL, UNVERIFIED or NOT AVAILABLE. "
                    "Exits 0 only when every item is PASS or NOT AVAILABLE, 1 otherwise, 2 for a usage error.")
    sub = p.add_subparsers(dest="command", required=True, metavar="{conventions}")
    c = sub.add_parser("conventions", help="report how the repository differs from the Scaffold conventions")
    c.add_argument("--repo", metavar="OWNER/NAME",
                   help="the repository on GitHub; default: the origin remote of --root")
    c.add_argument("--root", type=Path, default=Path("."), help="the repository's directory; default: this one")
    c.add_argument("--format", choices=("text", "markdown"), default="text", help="how to write the report")
    return p


def _origin(root: Path) -> tuple[str, str] | None:
    try:
        done = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"], capture_output=True, text=True)
    except OSError:
        return None
    m = _REMOTE.fullmatch(done.stdout.strip()) if done.returncode == 0 else None
    return (m.group(1), m.group(2)) if m else None


def main(argv: list[str], runner: Runner | None = None) -> int:
    parser = _parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:      # argparse has printed its message; --help exits 0, a usage error 2
        return e.code if isinstance(e.code, int) else 2
    try:
        if args.repo is not None:
            if not _REPO.fullmatch(args.repo):
                parser.error(f'--repo must look like OWNER/NAME, not "{args.repo}"')
            owner, name = args.repo.split("/")
        else:
            origin = _origin(args.root)
            if origin is None:
                parser.error(f"cannot tell the repository from the origin remote of {args.root}; "
                             "pass --repo OWNER/NAME")
            owner, name = origin
        if not args.root.is_dir():
            parser.error(f"--root {args.root} is not a directory")
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else 2
    results = conventions.check(GitHub(owner, name, runner), args.root)
    print(render(results, args.format))
    return exit_code(results)
