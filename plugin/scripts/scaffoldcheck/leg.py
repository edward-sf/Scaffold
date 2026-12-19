"""`scaffold-check leg`: whether a release leg is ready for its release pull request to be marked ready.

One Result per item, decided as in `conventions`: FAIL if anything was found wrong, otherwise UNVERIFIED if anything
could not be read, otherwise PASS. An answer from GitHub that has not the shape the check needs is something unread.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from scaffoldcheck import record
from scaffoldcheck.github import GitHub, Remedied, read, shaped
from scaffoldcheck.report import Findings, Result
from scaffoldcore import agentsmd

_SHA = re.compile(r"[0-9a-f]{40}")             # a full commit SHA, as GitHub gives it
_SYNC_BRANCH = "chore/sync-main-"      # a pull request that brings main into the release branch is not a task


class _Unread(list):
    """The unread things of one item. Each ends with what to do about it: a message from `read` already does; any
    other is about an answer of the wrong shape."""

    def append(self, message: str) -> None:
        super().append(shaped(message))

    def by_hand(self, message: str) -> None:
        """A thing that cannot be read here, whose message already says what to do."""
        super().append(Remedied(message))


class _Findings(Findings):
    def __init__(self) -> None:
        super().__init__()
        self.unread = _Unread()


class _Unreadable(Exception):
    """An answer from GitHub that has not the shape the check needs."""


def _object(value: Any, what: str) -> dict:
    if not isinstance(value, dict):
        raise _Unreadable(f"{what} is not an object")
    return value


def _field(obj: dict, key: str, kind: type | tuple, what: str) -> Any:
    value = obj.get(key)
    if not isinstance(value, kind) or (kind is int and isinstance(value, bool)):
        raise _Unreadable(f"{what} has no usable `{key}`")
    return value


def _number(obj: Any, what: str) -> int:
    return _field(_object(obj, what), "number", int, what)


def _metadata(obj: dict, number: int, *, labels: str, area: bool = False) -> list[str]:
    """What is missing from the assignee, the labels and the milestone of an issue or a pull request."""
    what = f"#{number}"
    assignees = [_object(a, f"an assignee of {what}") for a in _field(obj, "assignees", list, what)]
    names = [_field(_object(label, f"a label of {what}"), "name", str, f"a label of {what}")
             for label in _field(obj, "labels", list, what)]
    if "milestone" not in obj or not isinstance(obj["milestone"], (dict, type(None))):
        raise _Unreadable(f"{what} has no usable `milestone`")
    problems = []
    if not assignees:
        problems.append(f"{what} has no assignee; set the maintainer as its assignee")
    if area and not any(n.startswith("area:") for n in names):
        problems.append(f"{what} has no `area:` label; add the `area:` label of its work")
    elif not area and not names:
        problems.append(f"{what} has no label; {labels}")
    if obj["milestone"] is None:
        problems.append(f"{what} has no milestone; set the leg's milestone")
    return problems


def _plural(n: int, noun: str) -> str:
    return f"{n} {noun}" + ("" if n == 1 else "s")


class _Leg:
    """What one run reads from GitHub, each thing once."""

    def __init__(self, gh: GitHub, root: Path, release: str):
        self.gh, self.root, self.release = gh, Path(root), release
        self.branch = f"release/{release}"
        self._issue_cache: dict[int, tuple[dict | None, str | None]] = {}
        self._release_pull: tuple[dict | None, str | None, str | None] | None = None
        self._tasks: tuple[list[dict] | None, str | None] | None = None
        self._sub_issues: tuple[list[dict] | None, str | None] | None = None

    # -- the release pull request -------------------------------------------

    def release_pull(self) -> tuple[dict | None, str | None, str | None]:
        """(the pull request, None, None), or (None, why there is none, None), or (None, None, why it is unread)."""
        if self._release_pull is None:
            self._release_pull = self._find_release_pull()
        return self._release_pull

    def _find_release_pull(self) -> tuple[dict | None, str | None, str | None]:
        repo, why = read(self.gh, "", "the repository")
        if why:
            return None, None, why
        try:
            default = _field(_object(repo, "the repository"), "default_branch", str, "the repository")
        except _Unreadable as e:
            return None, None, f"could not read the default branch: {e}"
        found, why = read(self.gh, "pulls", f"the pull requests from {self.branch}",
                          {"state": "open", "head": f"{self.gh.owner}:{self.branch}", "base": default},
                          every_page=True)
        if why:
            return None, None, why
        if not isinstance(found, list):
            return None, None, f"could not read the pull requests from {self.branch}: GitHub's answer is not a list"
        if not found:
            return None, (f"no open pull request from {self.branch} into {default}; open it as a draft, with the "
                          "release record as its body and `Closes #<epic>` as the body's first line"), None
        return found[0], None, None

    def release_facts(self) -> tuple[dict | None, str | None, str | None]:
        """(the release pull request's number, body and head commit, None, None), or why not, as `release_pull`."""
        pull, absent, why = self.release_pull()
        if pull is None:
            return None, absent, why
        try:
            number = _number(pull, "the release pull request")
            where = f"the release pull request #{number}"
            body = pull.get("body")
            if body is not None and not isinstance(body, str):
                raise _Unreadable(f"{where} has no usable `body`")
            sha = _field(_object(pull.get("head"), f"the head of {where}"), "sha", str, f"the head of {where}")
            return {"number": number, "body": body or "", "sha": sha, "pull": pull}, None, None
        except _Unreadable as e:
            return None, None, f"could not read the release pull request: {e}"

    # -- the task pull requests ----------------------------------------------

    def tasks(self) -> tuple[list[dict] | None, str | None]:
        """The pull requests merged into the release branch, or why they could not be read."""
        if self._tasks is None:
            found, why = read(self.gh, "pulls", f"the pull requests merged into {self.branch}",
                              {"state": "closed", "base": self.branch}, every_page=True)
            if why is None and not isinstance(found, list):
                why = f"could not read the pull requests merged into {self.branch}: GitHub's answer is not a list"
            if why is None:
                try:
                    for p in found:
                        n = _field(_object(p, "a pull request in the list"), "number", int,
                                   "a pull request in the list")
                        if "merged_at" not in p or not isinstance(p["merged_at"], (str, type(None))):
                            raise _Unreadable(f"#{n} has no usable `merged_at`")
                    found = [p for p in found if p["merged_at"]]
                except _Unreadable as e:
                    found, why = None, f"could not read the pull requests merged into {self.branch}: {e}"
            self._tasks = (found, why)
        return self._tasks

    # -- the epic and its issues ----------------------------------------------

    def issue(self, number: int) -> tuple[dict | None, str | None]:
        if number not in self._issue_cache:
            data, why = read(self.gh, f"issues/{number}", f"#{number}")
            if why is None:
                try:
                    _field(_object(data, f"#{number}"), "state", str, f"#{number}")
                except _Unreadable as e:
                    data, why = None, f"could not read #{number}: {e}"
            self._issue_cache[number] = (data if why is None else None, why)
        return self._issue_cache[number]

    def epic(self) -> tuple[int | None, str | None, str | None]:
        """(the epic's number, None, None), or (None, why it is not known, None), or (None, None, why it is unread)."""
        facts, absent, why = self.release_facts()
        if facts is None:
            return None, absent, why
        epic = record.epic_of(facts["body"])
        if epic is None:
            return None, (f"the epic is not known: the body of #{facts['number']} does not begin with "
                          "`Closes #<epic>`; make that its first line, naming the epic"), None
        return epic, None, None

    def sub_issues(self, epic: int) -> tuple[list[dict] | None, str | None]:
        if self._sub_issues is None:
            found, why = read(self.gh, f"issues/{epic}/sub_issues", f"the sub-issues of epic #{epic}", every_page=True)
            if why is None and not isinstance(found, list):
                why = f"could not read the sub-issues of epic #{epic}: GitHub's answer is not a list"
            self._sub_issues = (found if why is None else None, why)
        return self._sub_issues


def check(gh: GitHub, root: Path, release: str) -> list[Result]:
    """The seven leg items, in order, for the leg of `release` (for example "v0.1.0") in the repository on GitHub."""
    leg = _Leg(gh, root, release)
    return [_release_pr(leg), _task_metadata(leg), _task_reviews(leg), _issues_closed(leg), _issue_metadata(leg),
            _audit(leg), _release_tier(leg)]


def _release_gap(f: _Findings, absent: str | None, why: str | None) -> bool:
    """Record why the release pull request is not there; True if it is not."""
    if absent:
        f.problems.append(absent)
    elif why:
        f.unread.append(why)
    return bool(absent or why)


def _release_pr(leg: _Leg) -> Result:
    f = _Findings()
    facts, absent, why = leg.release_facts()
    if not _release_gap(f, absent, why):
        n, pull = facts["number"], facts["pull"]
        try:
            if _field(pull, "draft", bool, f"#{n}") is False:
                f.problems.append(f"#{n} is not a draft; convert it to a draft, and mark it ready only when this "
                                  "check passes")
            f.problems += _metadata(pull, n, labels="set the labels of the epic, without `epic`")
        except _Unreadable as e:
            f.unread.append(f"could not read the release pull request: {e}")
        if record.epic_of(facts["body"]) is None:
            f.problems.append(f"the body of #{n} does not begin with `Closes #<epic>`; make that its first line, "
                              "naming the epic")
    return f.result("L-RELEASE-PR")


def _task_metadata(leg: _Leg) -> Result:
    f = _Findings()
    tasks, why = leg.tasks()
    if why:
        f.unread.append(why)
    elif not tasks:
        f.problems.append(f"no pull request has merged into {leg.branch}; a leg has at least one task, so check that "
                          "the release is named right")
    for pull in tasks or []:
        try:
            f.problems += _metadata(pull, _number(pull, "a pull request"),
                                    labels="set the labels of the issue it names, without `epic`; for a pull request "
                                           "that names no issue, set the `area:` label its title's scope names")
        except _Unreadable as e:
            f.unread.append(f"could not read a task pull request: {e}")
    return f.result("L-TASK-METADATA")


def _task_reviews(leg: _Leg) -> Result:
    f = _Findings()
    tasks, why = leg.tasks()
    if why:
        f.unread.append(why)
    for pull in tasks or []:
        try:
            n = _number(pull, "a pull request")
            head = _object(pull.get("head"), f"the head of #{n}")
            ref = _field(head, "ref", str, f"the head of #{n}")
            if ref.startswith(_SYNC_BRANCH):
                continue
            sha = _field(head, "sha", str, f"the head of #{n}")
        except _Unreadable as e:
            f.unread.append(f"could not read a task pull request: {e}")
            continue
        reviews, why = read(leg.gh, f"pulls/{n}/reviews", f"the reviews of #{n}", every_page=True)
        if why is None and not isinstance(reviews, list):
            why = f"could not read the reviews of #{n}: GitHub's answer is not a list"
        if why:
            f.unread.append(why)
            continue
        try:
            standing = []
            for review in reviews:
                review = _object(review, f"a review of #{n}")
                where = f"a review of #{n}"
                rid, state = _field(review, "id", int, where), _field(review, "state", str, where)
                body = review.get("body") if "body" in review else _field(review, "body", str, where)
                if body is not None and not isinstance(body, str):
                    raise _Unreadable(f"{where} has no usable `body`")
                marker = record.review_marker(body or "")
                if state not in ("PENDING", "DISMISSED") and marker is not None:
                    standing.append((rid, marker, review))
            latest = max(standing, key=lambda r: r[0]) if standing else None
        except _Unreadable as e:
            f.unread.append(f"could not read the reviews of #{n}: {e}")
            continue
        repair = (f"run a review round on its head commit {sha[:8]} now, posted on that commit; as #{n} has merged, "
                  "each finding that would be fix now is opened as an issue under the current epic and done as a "
                  "task in this leg")
        if latest is None:
            f.problems.append(f"#{n} has no scaffold review; {repair}")
            continue
        left = latest[1][1]
        if left:
            f.problems.append(f"#{n}'s last review leaves {_plural(left, 'finding')} to fix now; {repair}")
            continue
        commit = latest[2].get("commit_id")
        if not (isinstance(commit, str) and _SHA.fullmatch(commit)):
            f.unread.append(f"could not read the reviews of #{n}: the last scaffold review of #{n} has no usable "
                            "`commit_id`")
        elif commit != sha:
            f.problems.append(f"#{n}'s last scaffold review was made on {commit[:8]}, not on its head commit "
                              f"{sha[:8]}; a task merges only on a review of its head commit, so {repair}")
    return f.result("L-TASK-REVIEWS")


def _no_sub_issues(leg: _Leg, epic: int) -> str:
    facts = leg.release_facts()[0]
    return (f"epic #{epic} has no sub-issue; a leg has at least its release-preparation sub-issue, so check that the "
            f"first line of the release pull request #{facts['number']} names the right epic")


def _issues_closed(leg: _Leg) -> Result:
    f = _Findings()
    tasks, why = leg.tasks()
    if why:
        f.unread.append(why)
    for pull in tasks or []:
        try:
            n = _number(pull, "a pull request")
            body = pull.get("body")
            if body is not None and not isinstance(body, str):
                raise _Unreadable(f"#{n} has no usable `body`")
        except _Unreadable as e:
            f.unread.append(f"could not read a task pull request: {e}")
            continue
        for ref in record.closes_elsewhere(body or "", (leg.gh.owner, leg.gh.name)):
            f.unread.by_hand(f"#{n} closes {ref}, in another repository, which this check cannot read; confirm by "
                             "hand that it is closed")
        for number in record.closes(body or "", (leg.gh.owner, leg.gh.name)):
            issue, why = leg.issue(number)
            if why:
                f.unread.append(why)
            elif issue["state"] != "closed":
                f.problems.append(f"#{number} is {issue['state']}, and #{n} closes it; close it with a comment "
                                  f"naming #{n} and {leg.branch}")
    epic, absent, why = leg.epic()
    if epic is None:
        _release_gap(f, absent, why)
        return f.result("L-ISSUES-CLOSED")
    subs, why = leg.sub_issues(epic)
    if why:
        f.unread.append(why)
    else:
        if not subs:
            f.problems.append(_no_sub_issues(leg, epic))
        try:
            open_ = [_number(s, "a sub-issue") for s in subs
                     if _field(_object(s, "a sub-issue"), "state", str, "a sub-issue") != "closed"]
        except _Unreadable as e:
            f.unread.append(f"could not read the sub-issues of epic #{epic}: {e}")
        else:
            if open_:
                f.problems.append(f"epic #{epic} has an open sub-issue{'' if len(open_) == 1 else 's'}: "
                                  f"{', '.join(f'#{n}' for n in open_)}; do it as a task in this leg and close it; "
                                  "only the owner moves an issue out of the epic")
    return f.result("L-ISSUES-CLOSED")


def _issue_metadata(leg: _Leg) -> Result:
    f = _Findings()
    epic, absent, why = leg.epic()
    if epic is None:
        _release_gap(f, absent, why)
        return f.result("L-ISSUE-METADATA")
    issue, why = leg.issue(epic)
    if why:
        f.unread.append(why)
    else:
        try:
            f.problems += _metadata(issue, epic, labels="", area=True)
        except _Unreadable as e:
            f.unread.append(f"could not read epic #{epic}: {e}")
    subs, why = leg.sub_issues(epic)
    if why:
        f.unread.append(why)
    elif not subs:
        f.problems.append(_no_sub_issues(leg, epic))
    for sub in subs or []:
        try:
            f.problems += _metadata(sub, _number(sub, "a sub-issue"), labels="", area=True)
        except _Unreadable as e:
            f.unread.append(f"could not read a sub-issue of epic #{epic}: {e}")
    return f.result("L-ISSUE-METADATA")


def _audit(leg: _Leg) -> Result:
    f = _Findings()
    facts, absent, why = leg.release_facts()
    if _release_gap(f, absent, why):
        return f.result("L-AUDIT")
    n, head = facts["number"], facts["sha"]
    try:
        rounds = record.audit_rounds(facts["body"])
    except ValueError as e:
        f.problems.append(f"{e}; fix the table in the release record of #{n}")
        return f.result("L-AUDIT")
    if not rounds:
        f.problems.append(f"no audit round is recorded in the release record of #{n}; run the audit, and add each "
                          "round to the table under `## Audit`")
    elif not rounds[-1].clean:
        f.problems.append(f"round {rounds[-1].round} is not clean; fix what it found and run another round on the "
                          f"head of {leg.branch}")
    elif rounds[-1].commit != head:
        f.problems.append(f"the last clean round ran on {rounds[-1].commit[:8]}, and the head of {leg.branch} is "
                          f"{head[:8]}; a merge after a clean round voids it, so run the audit again on the head")
    return f.result("L-AUDIT")


def _release_tier(leg: _Leg) -> Result:
    f = _Findings()
    names: list[str] = []
    agents, unreadable = record.read_agents(leg.root)
    if unreadable:
        f.unread.by_hand(f"the release tier is not known: {unreadable}")
    elif agents is None:
        f.problems.append("no AGENTS.md at the root of the repository, so the release tier is not known; restore the "
                          "repository's AGENTS.md with its tier lines")
    else:
        names, problem = agentsmd.read_tier(agents, "release")
        if problem:
            f.problems.append(problem)
    facts, absent, why = leg.release_facts()
    if _release_gap(f, absent, why) or not names:
        return f.result("L-RELEASE-TIER")
    head = facts["sha"]
    runs, why = read(leg.gh, f"commits/{head}/check-runs", f"the check runs on {head[:8]}", every_page=True,
                     key="check_runs")
    if why is None and not isinstance(runs, list):
        why = f"could not read the check runs on {head[:8]}: GitHub's answer has no list of check runs"
    if why:
        f.unread.append(why)
        return f.result("L-RELEASE-TIER")
    latest: dict[str, dict] = {}
    try:
        for run in runs:
            name = _field(_object(run, "a check run"), "name", str, "a check run")
            _field(run, "id", int, f"the check run `{name}`")
            _field(run, "status", str, f"the check run `{name}`")
            if name not in latest or run["id"] > latest[name]["id"]:
                latest[name] = run
    except _Unreadable as e:
        f.unread.append(f"could not read the check runs on {head[:8]}: {e}")
        return f.result("L-RELEASE-TIER")
    for name in names:
        run = latest.get(name)
        if run is None:
            f.problems.append(f"`{name}` has not run on {head[:8]}, the head of {leg.branch}; push or re-run it")
        elif run["status"] != "completed":
            f.problems.append(f"`{name}` is still running on {head[:8]}; wait for it to finish")
        elif run.get("conclusion") != "success":
            f.problems.append(f"`{name}` finished with `{run.get('conclusion')}` on {head[:8]}; fix it and run it "
                              "again")
    return f.result("L-RELEASE-TIER")
