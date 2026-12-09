"""Plan and apply: bring GitHub in line with the manifest, idempotently.

The issues side reconciles the labels, the v1.0.0 milestone, one epic per phase with its sub-issues,
and the sub-issue links. It never closes or deletes anything.
"""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass, field
from typing import Any, Callable
from urllib.parse import quote

from .desired import MILESTONE_TITLE, epic_body, epic_labels, epic_title, issue_body, issue_labels, labels
from .github import GitHub, Response
from .manifest import Manifest
from .state import IssueRef, Lock

APPLY_COMMAND = "scaffold/first-session apply"
APPLY_UI = "Run this command yourself with a credential that can create issues, labels and milestones."


@dataclass(frozen=True)
class Action:
    kind: str    # "create" | "update" | "link" | "set"
    target: str


@dataclass(frozen=True)
class Refusal:
    item: str    # a deliverable ID
    what: str
    command: str
    ui: str


@dataclass
class Outcome:
    actions: list[Action] = field(default_factory=list)
    refusals: list[Refusal] = field(default_factory=list)
    unavailable: dict[str, str] = field(default_factory=dict)
    orphans: list[str] = field(default_factory=list)


class ApplyError(Exception):
    """GitHub answered with an unexpected status; the message names the step and the response."""


class _Refused(Exception):
    """A write was refused (401 or 403)."""

    def __init__(self, refusal: Refusal):
        super().__init__(refusal.what)
        self.refusal = refusal


@dataclass(frozen=True)
class _Wanted:
    key: str
    title: str
    body: str
    labels: list[str]


def _describe(r: Response) -> str:
    return f"HTTP {r.status}: {r.message or json.dumps(r.data)}"


def _number(issue: dict) -> int:
    return issue["number"]


class _IssueSide:
    def __init__(self, gh: GitHub, m: Manifest, lock: Lock, adr_path: str, dry_run: bool,
                 save: Callable[[Lock], None]):
        self.gh = gh
        self.m = m
        self.lock = lock
        self.adr_path = adr_path
        self.dry_run = dry_run
        self.save = save
        self.known = {label.name for label in labels(m)}
        self.adoptable: dict[str, dict] | None = None
        self.out = Outcome()

    # -- requests ------------------------------------------------------------

    def _check(self, step: str, r: Response) -> Any:
        if not r.ok:
            raise ApplyError(f"{step}: {_describe(r)}")
        return r.data

    def _read(self, step: str, path: str) -> Any:
        return self._check(step, self.gh.request("GET", path))

    def _read_all(self, step: str, path: str, params: dict[str, str] | None = None) -> list:
        return self._check(step, self.gh.get_all(path, params))

    def _write(self, item: str, action: Action, method: str, path: str, body: dict) -> Any:
        """Make the write and record its action; in a dry run only record it and return None."""
        if self.dry_run:
            self.out.actions.append(action)
            return None
        r = self.gh.request(method, path, body)
        step = f"{action.kind} {action.target}"
        if r.refused:
            raise _Refused(Refusal(item, f"{step} was refused ({_describe(r)})", APPLY_COMMAND, APPLY_UI))
        data = self._check(step, r)
        self.out.actions.append(action)
        return data

    # -- steps ---------------------------------------------------------------

    def sync_labels(self) -> None:
        have = {label["name"]: label for label in self._read_all("list labels", "labels")}
        for label in labels(self.m):
            current = have.get(label.name)
            target = f'label "{label.name}"'
            if current is None:
                self._write("G-LABELS", Action("create", target), "POST", "labels",
                            {"name": label.name, "description": label.description, "color": label.color})
            elif current.get("description") != label.description or \
                    (current.get("color") or "").lower() != label.color:
                self._write("G-LABELS", Action("update", target), "PATCH", f"labels/{quote(label.name, safe='')}",
                            {"description": label.description, "color": label.color})

    def sync_milestone(self) -> None:
        listed = self._read_all("list milestones", "milestones", {"state": "all"})
        current = min((ms for ms in listed if ms["title"] == MILESTONE_TITLE), key=_number, default=None)
        target = f'milestone "{MILESTONE_TITLE}"'
        description = self.m.milestone_description
        if current is None:
            current = self._write("G-MILESTONE", Action("create", target), "POST", "milestones",
                                  {"title": MILESTONE_TITLE, "description": description})
        elif current.get("description") != description:
            self._write("G-MILESTONE", Action("update", target), "PATCH", f"milestones/{current['number']}",
                        {"description": description})
        number = current["number"] if current else None    # None only in a dry run
        if self.lock.milestone != number:
            self.lock.milestone = number
            self.save(self.lock)

    def wanted(self) -> list[_Wanted]:
        """Each phase's epic followed by its sub-issues, in manifest order."""
        out = []
        for p in self.m.phases:
            out.append(_Wanted(p.version, epic_title(p), epic_body(p, self.adr_path), epic_labels(p)))
            out += [_Wanted(i.key, i.title, issue_body(i), issue_labels(i)) for i in p.issues]
        return out

    def sync_issue(self, w: _Wanted) -> None:
        ref = self.lock.issues.get(w.key)
        issue = self._read(f"read issue #{ref.number}", f"issues/{ref.number}") if ref else self._adopt(w.title)
        if issue is None:
            created = self._write("G-EPICS", Action("create", f'issue "{w.title}"'), "POST", "issues",
                                  {"title": w.title, "body": w.body, "milestone": self.lock.milestone,
                                   "labels": w.labels})
            if created is not None:
                self._remember(w.key, created)
            return
        if ref is None:
            self._remember(w.key, issue)
        changes = self._changes(issue, w)
        if changes:
            self._write("G-EPICS", Action("update", f'issue "{w.title}"'), "PATCH", f"issues/{issue['number']}",
                        changes)

    def _adopt(self, title: str) -> dict | None:
        """An issue in the milestone, not a pull request and not in the lock, titled exactly `title`."""
        if self.lock.milestone is None:
            return None
        if self.adoptable is None:
            listed = self._read_all("list issues in the milestone", "issues",
                                    {"milestone": str(self.lock.milestone), "state": "all"})
            taken = {ref.number for ref in self.lock.issues.values()}
            self.adoptable = {}
            for issue in sorted(listed, key=_number):
                if "pull_request" not in issue and issue["number"] not in taken:
                    self.adoptable.setdefault(issue["title"], issue)
        return self.adoptable.pop(title, None)

    def _remember(self, key: str, issue: dict) -> None:
        self.lock.issues[key] = IssueRef(issue["number"], issue["id"])
        self.save(self.lock)

    def _changes(self, issue: dict, w: _Wanted) -> dict:
        """The fields to PATCH; labels the manifest does not know about are kept."""
        names = [label["name"] for label in issue.get("labels") or []]
        changes: dict[str, Any] = {}
        if issue.get("title") != w.title:
            changes["title"] = w.title
        if issue.get("body") != w.body:
            changes["body"] = w.body
        if (issue.get("milestone") or {}).get("number") != self.lock.milestone:
            changes["milestone"] = self.lock.milestone
        if {n for n in names if n in self.known} != set(w.labels):
            changes["labels"] = w.labels + [n for n in names if n not in self.known]
        return changes

    def sync_links(self) -> None:
        for p in self.m.phases:
            epic = self.lock.issues.get(p.version)
            linked = set()
            if epic is not None:
                linked = {i["id"] for i in self._read_all(f"list sub-issues of #{epic.number}",
                                                           f"issues/{epic.number}/sub_issues")}
            for i in p.issues:
                child = self.lock.issues.get(i.key)
                if child is not None and child.id in linked:
                    continue
                action = Action("link", f'"{i.title}" under "{epic_title(p)}"')
                if self.dry_run:    # the epic or the sub-issue may not exist yet
                    self.out.actions.append(action)
                    continue
                self._write("G-EPICS", action, "POST", f"issues/{epic.number}/sub_issues", {"sub_issue_id": child.id})

    def find_orphans(self) -> None:
        keys = {p.version for p in self.m.phases} | {i.key for p in self.m.phases for i in p.issues}
        for key, ref in self.lock.issues.items():
            if key not in keys:
                issue = self._read(f"read issue #{ref.number}", f"issues/{ref.number}")
                self.out.orphans.append(f"#{ref.number} {issue['title']}")


def reconcile_issues(gh: GitHub, m: Manifest, lock: Lock, adr_path: str, *,
                     dry_run: bool, save: Callable[[Lock], None]) -> Outcome:
    """Labels, milestone, each phase's epic and sub-issues, then the links; `save(lock)` after each change.

    A refused write stops the issue work and is reported as a Refusal. With `dry_run`, only GET requests
    are made, `lock` is left untouched and the actions say what would be done.
    """
    side = _IssueSide(gh, m, copy.deepcopy(lock) if dry_run else lock, adr_path, dry_run,
                      (lambda _: None) if dry_run else save)
    try:
        side.sync_labels()
        side.sync_milestone()
        for w in side.wanted():
            side.sync_issue(w)
        side.sync_links()
    except _Refused as refused:
        side.out.refusals.append(refused.refusal)
    side.find_orphans()
    return side.out
