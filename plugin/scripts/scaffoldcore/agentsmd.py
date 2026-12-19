"""What AGENTS.md says about the conventions: the version line and the two tiers of required checks.

Only lines outside fenced code count, so an example in a code block is never read as the repository's own.
Both kinds of line have one exact form, and there is exactly one of each:

- `Workflow conventions: Scaffold <N>`, on a line of its own, not indented;
- `- **Task tier:**` and `- **Release tier:**`, each followed by a space and the tier's checks as backticked names
  separated by ", " (a last " and " is allowed), and nothing else on the line.

A line that is malformed, or a second line of the same kind, is a problem; nothing is read from it.
"""

import re
from typing import Iterator

_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
_VERSION = re.compile(r"Workflow conventions: Scaffold ([1-9][0-9]*)\s*")
_TIER_LINE = re.compile(r"- \*\*(?:Task|Release) tier:\*\* (`[^`]+`(?:, `[^`]+`)*(?: and `[^`]+`)?)\s*")
_NAME = re.compile(r"`([^`]+)`")


def unfenced(lines: list[str]) -> Iterator[tuple[int, str]]:
    """(line index, line) of every line outside fenced code blocks; the fence lines themselves are left out."""
    fence = ""
    for i, line in enumerate(lines):
        f = _FENCE.match(line)
        if fence:
            if f and f.group(1)[0] == fence[0] and len(f.group(1)) >= len(fence) and not f.group(2).strip():
                fence = ""
        elif f and not (f.group(1)[0] == "`" and "`" in f.group(2)):    # a backtick fence's info has no backtick
            fence = f.group(1)
        else:
            yield i, line


def _real_lines(agents: str) -> list[str]:
    return [line for _, line in unfenced(agents.splitlines())]


def version_lines(agents: str) -> list[int]:
    """The N of every line `Workflow conventions: Scaffold N` outside fenced code."""
    return [int(m.group(1)) for line in _real_lines(agents) if (m := _VERSION.fullmatch(line))]


def conventions_version(agents: str) -> int | None:
    """The N of the one line `Workflow conventions: Scaffold N`; None if there is none, or more than one."""
    found = version_lines(agents)
    return found[0] if len(found) == 1 else None


TIER_FORM = ("write the tier's checks as one list of backticked names after the label, with nothing else on the "
             'line: separate the names with ", " (a last " and " is allowed) and put any explanation in a separate '
             "paragraph below the two tier lines")


def read_tier(agents: str, tier: str) -> tuple[list[str] | None, str | None]:
    """(the checks the `tier` line ("task" or "release") names, None), or (None, what is wrong with its line)."""
    label = f"- **{tier.capitalize()} tier:**"
    found = [line for line in _real_lines(agents) if line.startswith(label)]
    if not found:
        return None, f'no {tier} tier line; add one starting "{label}" and {TIER_FORM}'
    if len(found) > 1:
        return None, f"{len(found)} {tier} tier lines; keep exactly one"
    m = _TIER_LINE.fullmatch(found[0])
    if m is None:
        return None, f'the {tier} tier line is malformed: "{found[0]}"; {TIER_FORM}'
    return _NAME.findall(m.group(1)), None


def parse_tiers(agents: str) -> dict[str, list[str]] | None:
    """{"task": [...], "release": [...]}; None unless each tier has exactly one well-formed line."""
    task, release = read_tier(agents, "task")[0], read_tier(agents, "release")[0]
    return {"task": task, "release": release} if task is not None and release is not None else None
