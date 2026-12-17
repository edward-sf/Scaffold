"""What AGENTS.md says about the conventions: the version line and the two tiers of required checks.

Only lines outside fenced code count, so an example in a code block is never read as the repository's own.
"""

import re
from typing import Iterator

_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
_VERSION = re.compile(r"Workflow conventions: Scaffold (\d+)\s*")
_TIER = re.compile(r"- \*\*(Task|Release) tier:\*\*(.*)")
_CHECK = re.compile(r"\s*`([^`]+)`")
_SEPARATOR = re.compile(r",\s*and\s+|,\s*|\s+and\s+")


def _unfenced(text: str) -> Iterator[str]:
    fence = ""
    for line in text.splitlines():
        f = _FENCE.match(line)
        if fence:
            if f and f.group(1)[0] == fence[0] and len(f.group(1)) >= len(fence) and not f.group(2).strip():
                fence = ""
        elif f and not (f.group(1)[0] == "`" and "`" in f.group(2)):    # a backtick fence's info has no backtick
            fence = f.group(1)
        else:
            yield line


def conventions_version(agents: str) -> int | None:
    """The N of the line `Workflow conventions: Scaffold N`, or None if there is none outside fenced code."""
    for line in _unfenced(agents):
        if m := _VERSION.fullmatch(line):
            return int(m.group(1))
    return None


def _check_names(rest: str) -> list[str]:
    """The backticked names that open `rest`, joined by commas or "and"; what follows them is prose."""
    names: list[str] = []
    pos = 0
    while m := _CHECK.match(rest, pos):
        names.append(m.group(1))
        pos = m.end()
        sep = _SEPARATOR.match(rest, pos)
        if not sep:
            break
        pos = sep.end()
    return names


def parse_tiers(agents: str) -> dict[str, list[str]] | None:
    """{"task": [...], "release": [...]}, the checks each tier line names; None unless both lines are there."""
    tiers: dict[str, list[str]] = {}
    for line in _unfenced(agents):
        if (m := _TIER.match(line)) and m.group(1).lower() not in tiers:
            tiers[m.group(1).lower()] = _check_names(m.group(2))
    return tiers if set(tiers) == {"task", "release"} else None
