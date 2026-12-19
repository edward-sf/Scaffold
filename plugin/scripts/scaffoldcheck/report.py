"""The report: one Result per item, as text for a terminal or Markdown for a pull request."""

from dataclasses import dataclass
from enum import Enum


class Status(Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNVERIFIED = "UNVERIFIED"
    NOT_AVAILABLE = "NOT AVAILABLE"


@dataclass(frozen=True)
class Result:
    id: str
    status: Status
    detail: str


_COUNTED = ((Status.PASS, "passed"), (Status.FAIL, "failed"), (Status.NOT_AVAILABLE, "not available"),
            (Status.UNVERIFIED, "unverified"))


def summary(results: list[Result]) -> str:
    """For example "5 passed, 1 failed, 0 not available, 0 unverified"."""
    return ", ".join(f"{sum(r.status is status for r in results)} {label}" for status, label in _COUNTED)


def render(results: list[Result], fmt: str) -> str:
    if fmt == "text":
        lines = [f"  {r.status.value:<13}  {r.id}" + (f" — {r.detail}" if r.detail else "") for r in results]
        return "\n".join([*lines, "", f"Summary: {summary(results)}"])
    if fmt == "markdown":
        rows = [f"| {r.status.value} | `{r.id}` | {_cell(r.detail)} |" for r in results]
        return "\n".join([f"Summary: {summary(results)}", "", "| Result | ID | Detail |", "| :--- | :--- | :--- |", *rows])
    raise ValueError(f"unknown format {fmt!r}")


def exit_code(results: list[Result]) -> int:
    """0 only when every item passed or is not available; an item that could not be verified is not a pass."""
    return 0 if all(r.status in (Status.PASS, Status.NOT_AVAILABLE) for r in results) else 1


def _cell(value: str) -> str:
    """`value` made safe for one table cell."""
    return " ".join(value.replace("|", "\\|").splitlines())


class Findings:
    """What one item has found. It is FAIL if anything was found wrong, otherwise UNVERIFIED if anything could not be
    read, otherwise PASS. So a failure already found stays a failure, and nothing passes that was not read."""

    def __init__(self) -> None:
        self.problems: list[str] = []
        self.unread: list[str] = []

    def result(self, id: str) -> Result:
        if self.problems:
            return Result(id, Status.FAIL, "; ".join(self.problems + self.unread))
        if self.unread:
            return Result(id, Status.UNVERIFIED, "; ".join(self.unread))
        return Result(id, Status.PASS, "")
