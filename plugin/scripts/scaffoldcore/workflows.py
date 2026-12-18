"""What the tools ask of a project's workflow files, read without a YAML parser (the standard library has none).

`job_names` lists the names the workflows define. `runs_on_release_pull_requests` tells whether the workflow that
holds a named job runs on a pull request into a release branch. It reads only the forms the conventions use and
answers None for anything else, so it never guesses that a check runs.
"""

from __future__ import annotations

import re
from pathlib import Path

WORKFLOWS = ".github/workflows"
RELEASE_BRANCH = "release/v0.0.0"      # a branch a release pull request targets: the pattern "release/**" matches it
_NAME = re.compile(r"^\s*(?:-\s+)?name:\s*(.*?)\s*$")
_KEY = re.compile(r"^(\s*)([\w-]+|\"[\w-]+\"|'[\w-]+'):(?:\s+(.*?))?\s*$")
_INDICATORS = "&*|>!%@`{"          # an unquoted value that starts with one of these is an alias, a block scalar, ... : not read
_GLOB_SPECIAL = frozenset("!?+[]{}")   # a branch pattern that holds one of these is not read: its meaning is not plain


def _files(root: Path) -> list[Path]:
    folder = Path(root) / WORKFLOWS
    return sorted(f for pattern in ("*.yml", "*.yaml") for f in folder.glob(pattern) if f.is_file())


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def _unquote(value: str) -> str:
    """`value` without a trailing comment and without one pair of surrounding quotes."""
    value = value.strip()
    if value and value[0] in "\"'":
        end = value.find(value[0], 1)
        return value[1:end] if end > 0 else value
    return re.sub(r"(^|\s)#.*$", "", value).strip()


def job_names(root: Path) -> set[str]:
    """The value of every `name:` line, at any depth, in `.github/workflows/*.yml` and `*.yaml`, without quotes."""
    names = set()
    for path in _files(root):
        for line in _text(path).splitlines():
            found = _NAME.match(line)
            if found:
                names.add(_unquote(found.group(1)))
    return names


def runs_on_release_pull_requests(root: Path, job: str) -> tuple[bool | None, str | None]:
    """Whether the workflow file that holds the line `name: <job>` runs on pull requests into `release/v0.0.0`,
    and that file's path relative to `root`. True where its `on:` has `pull_request` with no `branches` filter, or
    a `branches:` list one of whose patterns matches (`**` matches anything, `*` anything but `/`). False where it
    has no `pull_request` trigger or a list that does not match. None where it cannot tell, and (None, None) where
    no file holds the job."""
    for path in _files(root):
        text = _text(path)
        if any((m := _NAME.match(line)) and _unquote(m.group(1)) == job for line in text.splitlines()):
            return _on_pull_request(text), path.relative_to(root).as_posix()
    return None, None


def secret_scan_findings(root: Path, job: str = "Secret scan") -> tuple[list[str], list[str]]:
    """What the workflows lack of the secret scan, as (problems, unread): no job named `job`, one that does not run
    on pull requests into release branches (the task tier and `Protect release branches` require its check on every
    task pull request), or one whose `on:` block could not be read. Both lists are empty where it is as wanted."""
    if job not in job_names(root):
        return [f'no workflow defines a job named "{job}"'], []
    runs, where = runs_on_release_pull_requests(root, job)
    if runs is False:
        return [f'"{job}" does not run on pull requests into release branches; add "release/**" to the '
                f"pull_request branches of {where}"], []
    if runs is None:
        return [], [f'could not tell whether "{job}" runs on pull requests into release branches; read the "on:" '
                    f'block of {where}']
    return [], []


def _lines(text: str) -> list[str]:
    """The non-blank lines of `text` that are not comments, with trailing comments left on (they are cut later)."""
    return [line.rstrip() for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")]


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip())


def _scalar(value: str | None) -> str:
    return "" if value is None else _unquote(value)


def _flow_list(value: str) -> list[str] | None:
    """The raw items of `[a, "b"]`, or None if `value` is not a flow list on one line."""
    value = re.sub(r"(^|\s)#.*$", "", value.strip()).strip()
    if not (value.startswith("[") and value.endswith("]")):
        return None
    return [item.strip() for item in value[1:-1].split(",") if item.strip()]


def _on_pull_request(text: str) -> bool | None:
    lines = _lines(text)
    start = next((n for n, line in enumerate(lines) if re.match(r"""^(on|"on"|'on'):(\s|$)""", line)), None)
    if start is None:
        return None
    rest = lines[start].partition(":")[2]
    block = []
    for line in lines[start + 1:]:
        if _indent(line) == 0 and not line.startswith("- "):
            break
        block.append(line)
    if _scalar(rest):                                                # on: pull_request   or   on: [push, pull_request]
        if block:
            return None
        events = _flow_list(rest)
        if events is None and _scalar(rest)[0] not in _INDICATORS + "[":
            events = [rest]
        return None if events is None else "pull_request" in map(_scalar, events)
    if not block:
        return None
    top = _indent(block[0])
    if block[0].lstrip().startswith("- "):                           # on:\n  - push\n  - pull_request
        events = [line.lstrip()[2:] for line in block if _indent(line) == top and line.lstrip().startswith("- ")]
        return "pull_request" in map(_scalar, events) if len(events) == len(block) else None
    keys = {}
    for n, line in enumerate(block):
        if _indent(line) == top:
            found = _KEY.match(line)
            if found is None:
                return None
            keys[_scalar(found.group(2))] = n
    if "pull_request" not in keys:
        return False
    first = keys["pull_request"]
    if _scalar(_KEY.match(block[first]).group(3)):
        return None                                                  # pull_request: {branches: [main]}
    end = min((n for n in keys.values() if n > first), default=len(block))
    return _filters(block[first + 1:end])


def _filters(lines: list[str]) -> bool | None:
    """Whether the filters under `pull_request:` let a pull request into `release/v0.0.0` through."""
    if not lines:
        return True
    level = _indent(lines[0])
    keys = {}
    for n, line in enumerate(lines):
        if _indent(line) == level and not line.lstrip().startswith("- "):
            found = _KEY.match(line)
            if found is None:
                return None
            keys[_scalar(found.group(2))] = n
    if keys.keys() & {"branches-ignore", "paths", "paths-ignore"}:
        return None
    if "branches" not in keys:
        return True
    n = keys["branches"]
    value = _KEY.match(lines[n]).group(3) or ""
    if _scalar(value):
        raw = _flow_list(value) if _scalar(value).startswith("[") else [value]
        if raw is None:
            return None
    else:
        raw = []
        for line in lines[n + 1:]:
            if line.lstrip().startswith("- "):                       # a list may sit at its key's indent
                raw.append(line.lstrip()[2:])
            elif _indent(line) <= level:
                break
            else:
                return None
    patterns = []
    for item in raw:
        item = item.strip()
        pattern = _scalar(item)
        if not pattern or (item[0] not in "\"'" and item[0] in _INDICATORS) or _GLOB_SPECIAL & set(pattern):
            return None
        patterns.append(pattern)
    if not patterns:
        return None
    return any(re.fullmatch(_glob(p), RELEASE_BRANCH) for p in patterns)


def _glob(pattern: str) -> str:
    """A branch filter's pattern as a regular expression: `**` matches anything, `*` anything but `/`."""
    return "".join(".*" if part == "**" else "[^/]*" if part == "*" else re.escape(part)
                   for part in re.split(r"(\*\*|\*)", pattern))
