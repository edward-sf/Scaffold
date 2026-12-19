"""What the tools ask of a project's workflow files, read without a YAML parser (the standard library has none).

`job_names` lists the names of the checks the workflows define: the jobs'. `runs_on_release_pull_requests` tells
whether the workflow that holds a named job runs on a pull request into a release branch. It reads only the forms the
conventions use and answers None for anything else, so it never guesses that a check runs.
"""

from __future__ import annotations

import re
from pathlib import Path

WORKFLOWS = ".github/workflows"
RELEASE_BRANCH = "release/v0.0.0"      # a branch a release pull request targets: the pattern "release/**" matches it
_KEY = re.compile(r"^(\s*)([\w-]+|\"[\w-]+\"|'[\w-]+'):(?:\s+(.*?))?\s*$")
# An unquoted value that starts with one of these is an alias, a block scalar, ... : not read.
_INDICATORS = "&*|>!%@`{"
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


def _job_names(text: str) -> set[str]:
    """The check names of the jobs under the top-level `jobs:` of one workflow: each job's own `name:` (one level
    inside the job), or its key where it has none. A workflow's name, a step's name or any other `name:` does not
    count. A `jobs:` block that is not a plain mapping of jobs adds nothing."""
    lines = _lines(text)
    start = next((n for n, line in enumerate(lines) if re.match(r"^jobs:\s*(#.*)?$", line)), None)
    if start is None or not _readable(lines):
        return set()
    block = []
    for line in lines[start + 1:]:
        if _indent(line) == 0:
            break
        block.append(line)
    if not block:
        return set()
    level, names, seen, n = _indent(block[0]), set(), set(), 0
    while n < len(block):
        key = _KEY.match(block[n]) if _indent(block[n]) == level else None
        end = next((m for m in range(n + 1, len(block)) if _indent(block[m]) <= level), len(block))
        body = block[n + 1:end]
        if key is not None and _indent(block[n]) == level:
            if _scalar(key.group(2)) in seen:
                return set()                                         # a repeated job: GitHub refuses the file
            seen.add(_scalar(key.group(2)))
        if key is not None and not _scalar(key.group(3)) and body:
            inner = _indent(body[0])
            own = [m.group(1) for line in body
                   if _indent(line) == inner and (m := re.match(r"\s*name:\s*(.*?)\s*$", line))]
            if len(own) > 1 or (own and _scalar(own[0])[:1] in _INDICATORS and own[0][:1] not in "\"'"):
                name = ""                                            # a name twice, or one that is not plainly a name
            else:
                name = _scalar(own[0]) if own else _scalar(key.group(2))
            if name:
                names.add(name)
        n = end
    return names


def job_names(root: Path) -> set[str]:
    """The check names of the jobs of every file `.github/workflows/*.yml` and `*.yaml`, without quotes."""
    return {name for path in _files(root) for name in _job_names(_text(path))}


def runs_on_release_pull_requests(root: Path, job: str) -> tuple[bool | None, str | None]:
    """Whether the workflow file that holds a job whose check name is `<job>` runs on pull requests into
    `release/v0.0.0`, and that file's path relative to `root`. True where its `on:` has `pull_request` with no
    `branches` filter, or a `branches:` list one of whose patterns matches (`**` matches anything, `*` anything but
    `/`). False where it has no `pull_request` trigger or a list that does not match. None where it cannot tell, and
    (None, None) where no file holds the job."""
    for path in _files(root):
        text = _text(path)
        if job in _job_names(text):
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


def _readable(lines: list[str]) -> bool:
    """False for a file GitHub would refuse, which nothing here may then pass: a tab in a line's indentation, or the
    same top-level key twice."""
    if any("\t" in line[:_indent(line)] for line in lines):
        return False
    keys = [m.group(2) for line in lines if _indent(line) == 0 and (m := _KEY.match(line))]
    return len(keys) == len(set(keys))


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
    if start is None or not _readable(lines):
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
            if _scalar(found.group(2)) in keys:
                return None
            keys[_scalar(found.group(2))] = n
    if "pull_request" not in keys:
        return False
    first = keys["pull_request"]
    if _scalar(_KEY.match(block[first]).group(3)):
        return None                                                  # pull_request: {branches: [main]}
    end = min((n for n in keys.values() if n > first), default=len(block))
    return _filters(block[first + 1:end])


_FILTERS = ("branches", "branches-ignore", "paths", "paths-ignore", "types")


def _filters(lines: list[str]) -> bool | None:
    """Whether the filters under `pull_request:` let a pull request into `release/v0.0.0` through, on its opening
    and on each push. Anything it does not read, such as a key it does not know, gives None."""
    if not lines:
        return True
    level = _indent(lines[0])
    values: dict[str, list[str]] = {}
    n = 0
    while n < len(lines):
        key = _KEY.match(lines[n]) if _indent(lines[n]) == level and not lines[n].lstrip().startswith("- ") else None
        if key is None or _scalar(key.group(2)) not in _FILTERS or _scalar(key.group(2)) in values:
            return None
        end = n + 1
        while end < len(lines) and (_indent(lines[end]) > level or lines[end].lstrip().startswith("- ")):
            end += 1
        raw = _items(key.group(3) or "", lines[n + 1:end])        # a list may sit at its key's indent
        if raw is None:
            return None
        values[_scalar(key.group(2))] = raw
        n = end
    if values.keys() & {"branches-ignore", "paths", "paths-ignore"}:
        return None
    if "types" in values and not {"opened", "synchronize"} <= set(map(_scalar, values["types"])):
        return None
    if "branches" not in values:
        return True
    patterns = []
    for item in values["branches"]:
        item = item.strip()
        pattern = _scalar(item)
        if not pattern or (item[0] not in "\"'" and item[0] in _INDICATORS) or _GLOB_SPECIAL & set(pattern):
            return None
        patterns.append(pattern)
    if not patterns:
        return None
    return any(re.fullmatch(_glob(p), RELEASE_BRANCH) for p in patterns)


def _items(value: str, body: list[str]) -> list[str] | None:
    """The raw items of one filter: a flow list or a single scalar on its line, or the `- item` lines under it;
    None where it is anything else."""
    if _scalar(value):
        if body:
            return None
        return _flow_list(value) if _scalar(value).startswith("[") else [value]
    if not all(line.lstrip().startswith("- ") for line in body):
        return None
    return [line.lstrip()[2:] for line in body]


def _glob(pattern: str) -> str:
    """A branch filter's pattern as a regular expression: `**` matches anything, `*` anything but `/`."""
    return "".join(".*" if part == "**" else "[^/]*" if part == "*" else re.escape(part)
                   for part in re.split(r"(\*\*|\*)", pattern))
