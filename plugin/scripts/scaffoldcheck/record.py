"""What AGENTS.md says about the conventions: the version line and the two tiers of required checks.

Only lines outside fenced code count, so an example in a code block is never read as the repository's own.
Both kinds of line have one exact form, and there is exactly one of each:

- `Workflow conventions: Scaffold <N>`, on a line of its own, not indented;
- `- **Task tier:**` and `- **Release tier:**`, each followed by a space and the tier's checks as backticked names
  separated by ", " (a last " and " is allowed), and nothing else on the line.

A line that is malformed, or a second line of the same kind, is a problem; nothing is read from it.
"""

import re
from dataclasses import dataclass
from typing import Iterator

_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
_VERSION = re.compile(r"Workflow conventions: Scaffold ([1-9][0-9]*)\s*")
_TIER_LINE = re.compile(r"- \*\*(?:Task|Release) tier:\*\* (`[^`]+`(?:, `[^`]+`)*(?: and `[^`]+`)?)\s*")
_NAME = re.compile(r"`([^`]+)`")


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


def version_lines(agents: str) -> list[int]:
    """The N of every line `Workflow conventions: Scaffold N` outside fenced code."""
    return [int(m.group(1)) for line in _unfenced(agents) if (m := _VERSION.fullmatch(line))]


def conventions_version(agents: str) -> int | None:
    """The N of the one line `Workflow conventions: Scaffold N`; None if there is none, or more than one."""
    found = version_lines(agents)
    return found[0] if len(found) == 1 else None


TIER_FORM = ("write the tier's checks as one list of backticked names after the label, with nothing else on the "
             'line: separate the names with ", " (a last " and " is allowed) and put any explanation in a separate paragraph below the two tier lines')


def read_tier(agents: str, tier: str) -> tuple[list[str] | None, str | None]:
    """(the checks the `tier` line ("task" or "release") names, None), or (None, what is wrong with its line)."""
    label = f"- **{tier.capitalize()} tier:**"
    found = [line for line in _unfenced(agents) if line.startswith(label)]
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


_REVIEW_MARKER = re.compile(r"<!-- scaffold:review round=([0-9]+) fix-now=([0-9]+) -->\s*")
_CLOSING = re.compile(r"(?<![\w-])(?:close[sd]?|fix(?:es|ed)?|resolve[sd]?):?\s+#([0-9]+)\b", re.IGNORECASE)
_EPIC = re.compile(r"Closes #([0-9]+)\s*")
_AUDIT_HEADING = re.compile(r"## Audit\s*")
_HEADING = re.compile(r"#{1,6}\s")
AUDIT_HEADER = ["Round", "Commit", "Must fix", "Should fix", "Nice to have", "Left out", "Clean"]
_SHA = re.compile(r"[0-9a-f]{40}")


def _first_line(text: str) -> str:
    lines = text.splitlines()
    return lines[0] if lines else ""


def review_marker(body: str) -> tuple[int, int] | None:
    """(the round, the findings left to fix now) from a first line `<!-- scaffold:review round=N fix-now=K -->`."""
    m = _REVIEW_MARKER.fullmatch(_first_line(body))
    return (int(m.group(1)), int(m.group(2))) if m else None


def closes(body: str) -> list[int]:
    """The issues `body` closes by GitHub's closing keywords, in order, once each. `Refs` is not one."""
    found: list[int] = []
    for m in _CLOSING.finditer(body):
        if int(m.group(1)) not in found:
            found.append(int(m.group(1)))
    return found


def epic_of(record_text: str) -> int | None:
    """The N of a first line `Closes #N`."""
    m = _EPIC.fullmatch(_first_line(record_text))
    return int(m.group(1)) if m else None


@dataclass(frozen=True)
class AuditRound:
    round: int
    commit: str
    clean: bool


def _cells(line: str) -> list[str] | None:
    line = line.strip()
    if not (line.startswith("|") and line.endswith("|")):
        return None
    return [c.strip() for c in line[1:-1].split("|")]


def audit_rounds(record_text: str) -> list[AuditRound]:
    """The rounds in the table under `## Audit`, in the order written; [] if there is no such table.

    Raises ValueError, naming the row, for a table whose header row is not the expected one or a row it cannot read.
    """
    lines = list(_unfenced(record_text))
    start = next((i for i, line in enumerate(lines) if _AUDIT_HEADING.fullmatch(line)), None)
    if start is None:
        return []
    table: list[list[str]] = []
    for line in lines[start + 1:]:
        if _HEADING.match(line):
            break
        cells = _cells(line)
        if cells is not None:
            table.append(cells)
        elif table:
            break
    if not table:
        return []
    if table[0] != AUDIT_HEADER:
        raise ValueError("the table under ## Audit must have the header row "
                         f"| {' | '.join(AUDIT_HEADER)} |, not | {' | '.join(table[0])} |")
    rounds = []
    for cells in table[2:] if len(table) > 1 and all(re.fullmatch(r":?-+:?", c) for c in table[1]) else table[1:]:
        row = f"| {' | '.join(cells)} |"
        if len(cells) != len(AUDIT_HEADER):
            raise ValueError(f"the audit row {row} has {len(cells)} cells, not {len(AUDIT_HEADER)}; "
                             "it needs 7 cells, one for each column of the header row")
        number, commit, clean = cells[0], cells[1], cells[-1]
        if not number.isdigit():
            raise ValueError(f"the audit row {row} does not start with a round number")
        if not _SHA.fullmatch(commit):
            raise ValueError(f"the audit row {row} names its commit as \"{commit}\", not a full 40-character SHA")
        if clean not in ("yes", "no"):
            raise ValueError(f'the audit row {row} has "{clean}" in the Clean column; write yes or no')
        rounds.append(AuditRound(int(number), commit, clean == "yes"))
    return rounds
