"""The command line: `scaffold-check conventions|leg [--repo OWNER/NAME] [--root PATH] [--format text|markdown]`;
`leg` also takes `--release vX.Y.Z`. The repository is found as `gh` finds it: `--repo`, else the environment variable
GH_REPO, else the origin remote of `--root`."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
from pathlib import Path
from typing import Mapping

from scaffoldcheck import conventions, leg
from scaffoldcheck.github import GitHub, Runner
from scaffoldcheck.report import exit_code, render

_REPO = re.compile(r"[\w.-]+/[\w.-]+")
_GH_REPO = re.compile(r"(?:[\w.-]+/)?([\w.-]+/[\w.-]+)")      # OWNER/NAME or HOST/OWNER/NAME
_VERSION = re.compile(r"v[0-9]+\.[0-9]+\.[0-9]+")
_REMOTE = re.compile(r"(?:https://(?:[^@/]+@)?github\.com/|ssh://git@github\.com/|git@github\.com:)"
                     r"([\w.-]+)/([\w.-]+?)(?:\.git)?/?")


def _release(text: str) -> str:
    if not _VERSION.fullmatch(text):
        raise argparse.ArgumentTypeError(f'"{text}" is not a version; write it as vX.Y.Z, for example v0.1.0')
    return text


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="scaffold-check",
        description="Read a repository and GitHub, and report each item as PASS, FAIL, UNVERIFIED or NOT AVAILABLE. "
                    "Exits 0 only when every item is PASS or NOT AVAILABLE, 1 otherwise, 2 for a usage error.")
    sub = p.add_subparsers(dest="command", required=True, metavar="{conventions,leg}")
    c = sub.add_parser("conventions", help="report how the repository differs from the Scaffold conventions")
    leg_parser = sub.add_parser("leg", help="report whether a release leg is ready for its release pull request to be "
                                   "marked ready")
    leg_parser.add_argument("--release", required=True, type=_release, metavar="vX.Y.Z", help="the release the leg builds")
    for sp in (c, leg_parser):
        sp.add_argument("--repo", metavar="OWNER/NAME",
                        help="the repository on GitHub; default: the environment variable GH_REPO, as OWNER/NAME or "
                             "HOST/OWNER/NAME, if it is set, otherwise the origin remote of --root")
        sp.add_argument("--root", type=Path, default=Path("."), help="the repository's directory; default: this one")
        sp.add_argument("--format", choices=("text", "markdown"), default="text", help="how to write the report")
    return p


def _origin(root: Path) -> tuple[str, str] | None:
    try:
        done = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"], capture_output=True, text=True)
    except OSError:
        return None
    m = _REMOTE.fullmatch(done.stdout.strip()) if done.returncode == 0 else None
    return (m.group(1), m.group(2)) if m else None


def main(argv: list[str], runner: Runner | None = None, env: Mapping[str, str] | None = None) -> int:
    env = os.environ if env is None else env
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
        elif env.get("GH_REPO"):
            found = _GH_REPO.fullmatch(env["GH_REPO"])
            if found is None:
                parser.error(f'the environment variable GH_REPO is "{env["GH_REPO"]}", which is not OWNER/NAME or '
                             "HOST/OWNER/NAME; correct it or pass --repo OWNER/NAME")
            owner, name = found.group(1).split("/")
        else:
            origin = _origin(args.root)
            if origin is None:
                parser.error(f"cannot tell the repository from --repo, from the environment variable GH_REPO or from "
                             f"the origin remote of {args.root}; pass --repo OWNER/NAME")
            owner, name = origin
        if not args.root.is_dir():
            parser.error(f"--root {args.root} is not a directory")
    except SystemExit as e:
        return e.code if isinstance(e.code, int) else 2
    gh = GitHub(owner, name, runner)
    results = leg.check(gh, args.root, args.release) if args.command == "leg" else conventions.check(gh, args.root)
    print(render(results, args.format))
    return exit_code(results)
