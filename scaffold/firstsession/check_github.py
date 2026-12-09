"""The readiness check of the process and GitHub items: the gate approvals, and one Result per G- item.

Nothing passes unless GitHub answered and the answer showed it. A read GitHub refuses, or a value it does not
return to this credential, is UNVERIFIED. A 404 on a settings read is a failure only once admin read is
demonstrated, because a credential without it gets 404 for "you may not see this" too.
"""

from __future__ import annotations

import json
import re
from typing import Callable

from firstsession.apply import ADR_PLACEHOLDER, SETTINGS_ITEMS, VULN_REPORTING_PRIVATE
from firstsession.check_files import Result, Status
from firstsession.deliverables import DELIVERABLES
from firstsession.desired import (MERGE_SETTINGS, MILESTONE_TITLE, REQUIRED_CHECKS, RULESET_NAME, epic_body,
                                  epic_labels, epic_title, issue_body, issue_labels, labels)
from firstsession.github import GhError, GhMissing, GitHub, Response
from firstsession.manifest import Manifest, Phase
from firstsession.state import Approval, Approvals, IssueRef, Lock, RepoIdentity

_UNREACHABLE = "GitHub could not be reached"
_NOT_RETURNED = "GitHub does not return this setting to this credential; the owner must confirm"
_NO_MANIFEST = "no roadmap manifest yet"
_NO_PR = "no docs pull request recorded; open it, then run: scaffold/first-session record pr <number>"
_GATE_STEP = ("no recorded approval; record the owner's words with: "
              "scaffold/first-session record gate {gate} --text \"<the owner's words>\"")
_BRANCH_STEP = ('head branch "{ref}" does not conform; the owner can create a conforming branch from it with: '
                "gh api -X POST repos/{o}/{r}/git/refs -f ref=refs/heads/docs/first-session -f sha={sha} "
                "and open the pull request from docs/first-session")
_DOCS_BRANCH = re.compile(r"docs/[a-z0-9][a-z0-9._-]*")
_DOCS_TITLE = re.compile(r"docs(\([a-z0-9._-]+\))?!?: .+")
_ADR_PATH = re.compile(r"docs/adr/0001-[^/\n]+\.md")    # any path apply.find_adr can return
_ADR_SLOT = "\0"
_SECURITY = {"G-SECRET-SCANNING": "secret_scanning", "G-PUSH-PROTECTION": "secret_scanning_push_protection",
             "G-DEPENDABOT-UPDATES": "dependabot_security_updates"}
_FIRST_PHASE, _SCAFFOLD = "v0.1.0", "scaffold"      # lock keys that manifest validation fixes

_Verdict = tuple[Status, str]


def approval_detail(a: Approval) -> str:
    return f'{a.by}: "{a.text}"'


def check_process(approvals: Approvals) -> list[Result]:
    """P-GATE-1 and P-GATE-2: each passes when the owner's approval of the gate is recorded."""
    results = []
    for gate in ("1", "2"):
        a = approvals.gates.get(gate)
        results.append(Result(f"P-GATE-{gate}", Status.PASS, approval_detail(a)) if a else
                       Result(f"P-GATE-{gate}", Status.FAIL, _GATE_STEP.format(gate=gate)))
    return results


def check_github(gh: GitHub | None, m: Manifest | None, repo: RepoIdentity, lock: Lock,
                 unavailable: dict[str, str], pr: int | None) -> list[Result]:
    """One Result per G- item, in registry order. `pr` is the docs pull request's number, if one is recorded."""
    ids = [d.id for d in DELIVERABLES if d.group == "github"]
    try:
        first = gh.request("GET", "") if gh is not None else None
    except (GhMissing, GhError):
        first = None
    if first is None:
        return [Result(id, Status.UNVERIFIED, _UNREACHABLE) for id in ids]
    if not first.ok:      # the repository itself cannot be read, so no other answer can be trusted
        return [Result(id, Status.UNVERIFIED, _could_not_read(first.status)) for id in ids]
    c = _Checker(gh, m, repo, lock, pr, first.data if isinstance(first.data, dict) else {})
    checks: dict[str, Callable[[], _Verdict]] = {
        "G-LABELS": c.labels, "G-MILESTONE": c.milestone, "G-EPICS": c.epics, "G-SUB-ISSUES": c.sub_issues,
        "G-SCAFFOLD-ISSUE": c.scaffold_issue, "G-RULESET": c.ruleset, "G-MERGE-SETTINGS": c.merge_settings,
        "G-SECRET-SCANNING": lambda: c.security("G-SECRET-SCANNING"),
        "G-PUSH-PROTECTION": lambda: c.security("G-PUSH-PROTECTION"),
        "G-DEPENDABOT-ALERTS": c.dependabot_alerts,
        "G-DEPENDABOT-UPDATES": lambda: c.security("G-DEPENDABOT-UPDATES"),
        "G-VULN-REPORTING": c.vuln_reporting, "G-PR": c.pull_request}
    results = []
    for id in ids:
        try:
            status, detail = checks[id]()
        except _Stop as stop:
            status, detail = stop.status, stop.detail
        except (GhMissing, GhError):
            status, detail = Status.UNVERIFIED, _UNREACHABLE
        if id in SETTINGS_ITEMS and id in unavailable and status in (Status.FAIL, Status.UNVERIFIED):
            status, detail = Status.NOT_AVAILABLE, unavailable[id]
        results.append(Result(id, status, detail))
    return results


def _could_not_read(status: int) -> str:
    return f"could not read (HTTP {status}); the owner must confirm"


def _verdict(problems: list[str]) -> _Verdict:
    return (Status.FAIL, "; ".join(problems)) if problems else (Status.PASS, "")


def _not_created(absent: list[str]) -> list[str]:
    return [f"not created yet: {', '.join(absent)}"] if absent else []


def _is_epic_body(phase: Phase, body: str) -> bool:
    """The phase's epic body for some docs/adr/0001-<slug>.md; check_files checks that the ADR file exists."""
    head, _, tail = epic_body(phase, _ADR_SLOT).rpartition(_ADR_SLOT)
    if len(body) < len(head) + len(tail) or not (body.startswith(head) and body.endswith(tail)):
        return False
    adr = body[len(head):len(body) - len(tail)]
    return adr != ADR_PLACEHOLDER and _ADR_PATH.fullmatch(adr) is not None


class _Stop(Exception):
    """Ends an item's check with this status and detail."""

    def __init__(self, status: Status, detail: str):
        super().__init__(detail)
        self.status, self.detail = status, detail


class _Checker:
    """The checks, one method per item, each returning (status, detail) or raising _Stop."""

    def __init__(self, gh: GitHub, m: Manifest | None, repo: RepoIdentity, lock: Lock, pr: int | None,
                 settings: dict):
        self.gh, self.m, self.repo, self.lock, self.pr = gh, m, repo, lock, pr
        self.settings = settings                                   # the answer to GET repos/{o}/{r}
        self.security_and_analysis = settings.get("security_and_analysis")
        self.admin = self.security_and_analysis is not None        # admin read is demonstrated
        self.links: dict[int, set[int]] = {}

    # -- reading -------------------------------------------------------------

    def read(self, path: str, *, missing: tuple[int, ...] = (), every_page: bool = False,
             params: dict[str, str] | None = None) -> Response:
        """A 2xx answer, or one whose status is in `missing`; any other answer stops the item as UNVERIFIED."""
        r = self.gh.get_all(path, params) if every_page else self.gh.request("GET", path)
        if r.ok or r.status in missing:
            return r
        raise _Stop(Status.UNVERIFIED, _could_not_read(r.status))

    def setting(self, path: str, off: str, *, every_page: bool = False) -> Response:
        """A settings read; a 404 stops the item as FAIL with `off` once admin read is demonstrated."""
        r = self.read(path, missing=(404,), every_page=every_page)
        if r.status != 404:
            return r
        if self.admin:
            raise _Stop(Status.FAIL, off)
        raise _Stop(Status.UNVERIFIED, _could_not_read(404))

    def linked(self, epic: IssueRef) -> set[int]:
        """The numbers of the epic's sub-issues; none if the epic is gone."""
        if epic.number not in self.links:
            r = self.read(f"issues/{epic.number}/sub_issues", missing=(404, 410), every_page=True)
            self.links[epic.number] = {i["number"] for i in r.data} if r.ok else set()
        return self.links[epic.number]

    def issue_problems(self, ref: IssueRef, title: str, is_body: Callable[[str], bool],
                       wanted_labels: list[str]) -> list[str]:
        r = self.read(f"issues/{ref.number}", missing=(404, 410))
        if not r.ok:
            return [f"#{ref.number} not found"]
        issue, problems = r.data, []
        if issue.get("title") != title:
            problems.append(f"#{ref.number} has a different title")
        if not is_body(issue.get("body") or ""):
            problems.append(f"#{ref.number} has a different body")
        if (issue.get("milestone") or {}).get("number") != self.lock.milestone:
            problems.append(f"#{ref.number} is not in milestone {MILESTONE_TITLE}")
        names = {label.get("name") for label in issue.get("labels") or []}
        lacking = [name for name in wanted_labels if name not in names]
        if lacking:
            problems.append(f"#{ref.number} lacks the labels {', '.join(lacking)}")
        return problems

    def manifest(self) -> Manifest:
        if self.m is None:
            raise _Stop(Status.FAIL, _NO_MANIFEST)
        return self.m

    # -- the issues side -----------------------------------------------------

    def labels(self) -> _Verdict:
        m = self.manifest()
        have = {label["name"]: label for label in self.read("labels", every_page=True).data}
        problems = []
        for label in labels(m):
            if label.name not in have:
                problems.append(f'no label "{label.name}"')
            elif have[label.name].get("description") != label.description:
                problems.append(f'label "{label.name}" has a different description')
        return _verdict(problems)

    def milestone(self) -> _Verdict:
        m = self.manifest()
        number = self.lock.milestone
        if number is None:
            return _verdict(_not_created(["milestone"]))
        listed = self.read("milestones", every_page=True, params={"state": "all"}).data
        found = next((ms for ms in listed if ms.get("number") == number), None)
        if found is None:
            return _verdict([f"milestone #{number} not found"])
        problems = []
        if found.get("title") != MILESTONE_TITLE:
            problems.append(f'milestone #{number} is titled "{found.get("title")}", not "{MILESTONE_TITLE}"')
        if found.get("description") != m.milestone_description:
            problems.append(f"milestone #{number} has a different description")
        return _verdict(problems)

    def epics(self) -> _Verdict:
        m = self.manifest()
        absent = ["milestone"] if self.lock.milestone is None else []
        problems = []
        for p in m.phases:
            ref = self.lock.issues.get(p.version)
            if ref is None:
                absent.append(p.version)
            else:
                problems += self.issue_problems(ref, epic_title(p), lambda body: _is_epic_body(p, body),
                                                epic_labels(p))
        return _verdict(_not_created(absent) + problems)

    def sub_issues(self) -> _Verdict:
        m = self.manifest()
        absent = ["milestone"] if self.lock.milestone is None else []
        problems = []
        for p in m.phases:
            epic = self.lock.issues.get(p.version)
            if epic is None:
                absent.append(p.version)
            for i in p.issues:
                ref = self.lock.issues.get(i.key)
                if ref is None:
                    absent.append(i.key)
                    continue
                problems += self.issue_problems(ref, i.title, lambda body: body == issue_body(i), issue_labels(i))
                if epic is not None and ref.number not in self.linked(epic):
                    problems.append(f"#{ref.number} is not linked under #{epic.number}")
        return _verdict(_not_created(absent) + problems)

    def scaffold_issue(self) -> _Verdict:
        epic, child = self.lock.issues.get(_FIRST_PHASE), self.lock.issues.get(_SCAFFOLD)
        absent = [key for key, ref in ((_FIRST_PHASE, epic), (_SCAFFOLD, child)) if ref is None]
        if absent:
            return _verdict(_not_created(absent))
        return _verdict([] if child.number in self.linked(epic) else
                        [f"#{child.number} is not linked under #{epic.number}"])

    # -- the settings side ---------------------------------------------------

    def ruleset(self) -> _Verdict:
        m = self.manifest()
        listed = self.setting("rulesets", "the rulesets could not be listed (HTTP 404)", every_page=True).data
        named = [r for r in listed if r.get("name") == RULESET_NAME]
        if not named:
            return _verdict([f'no ruleset named "{RULESET_NAME}"'])
        ruleset_id = min(named, key=lambda r: r["id"])["id"]
        stored = self.setting(f"rulesets/{ruleset_id}", f"ruleset {ruleset_id} not found").data
        gap = self.ruleset_gap(stored, m.project.required_approvals)
        return _verdict([gap] if gap else [])

    def ruleset_gap(self, r: dict, approvals: int) -> str:
        """The first thing the ruleset lacks, or ""."""
        rules: dict[str, dict] = {}
        for rule in r.get("rules") or []:
            rules.setdefault(rule.get("type"), rule.get("parameters") or {})
        include = ((r.get("conditions") or {}).get("ref_name") or {}).get("include") or []
        review, checks = rules.get("pull_request", {}), rules.get("required_status_checks", {})
        contexts = {c.get("context") for c in checks.get("required_status_checks") or []}
        count = review.get("required_approving_review_count")
        requirements = [
            (r.get("enforcement") == "active", f'not active (enforcement is "{r.get("enforcement")}")'),
            ("~DEFAULT_BRANCH" in include or f"refs/heads/{self.repo.default_branch}" in include,
             "does not include the default branch"),
            ("deletion" in rules, "no deletion rule"),
            ("non_fast_forward" in rules, "no non_fast_forward rule"),
            ("required_linear_history" in rules, "no required_linear_history rule"),
            ("pull_request" in rules, "no pull_request rule"),
            (review.get("required_review_thread_resolution") is True,
             "the pull_request rule does not require conversation resolution"),
            (count == approvals, f"the pull_request rule's required approval count is {count}, not {approvals}"),
            ("required_status_checks" in rules, "no required_status_checks rule"),
            (checks.get("strict_required_status_checks_policy") is True,
             "the required_status_checks rule is not strict"),
            *((context in contexts, f'the required_status_checks rule does not require "{context}"')
              for context in REQUIRED_CHECKS)]
        return next((what for met, what in requirements if not met), "")

    def merge_settings(self) -> _Verdict:
        wrong = [f"{key} is {json.dumps(self.settings[key])}, expected {json.dumps(value)}"
                 for key, value in MERGE_SETTINGS.items()
                 if self.settings.get(key) is not None and self.settings[key] != value]
        if wrong:
            return _verdict(wrong)
        if any(self.settings.get(key) is None for key in MERGE_SETTINGS):
            return Status.UNVERIFIED, _NOT_RETURNED
        return _verdict([])

    def security(self, id: str) -> _Verdict:
        if self.security_and_analysis is None:
            return Status.UNVERIFIED, _NOT_RETURNED
        feature = _SECURITY[id]
        status = (self.security_and_analysis.get(feature) or {}).get("status")
        if status == "enabled":
            return _verdict([])
        return _verdict([f'GitHub reports {feature} as "{status}"' if status else f"GitHub does not report {feature}"])

    def dependabot_alerts(self) -> _Verdict:
        r = self.setting("vulnerability-alerts", "Dependabot alerts are not enabled")
        return _verdict([]) if r.status == 204 else (Status.UNVERIFIED, _could_not_read(r.status))

    def vuln_reporting(self) -> _Verdict:
        if self.repo.private:
            return Status.NOT_AVAILABLE, VULN_REPORTING_PRIVATE
        off = "private vulnerability reporting is not enabled"
        data = self.setting("private-vulnerability-reporting", off).data
        return _verdict([] if isinstance(data, dict) and data.get("enabled") is True else [off])

    # -- the pull request ----------------------------------------------------

    def pull_request(self) -> _Verdict:
        if self.pr is None:
            return _verdict([_NO_PR])
        r = self.read(f"pulls/{self.pr}", missing=(404,))
        if not r.ok:
            return _verdict([f"pull request #{self.pr} not found"])
        pull, problems = r.data, []
        if pull.get("state") != "open":
            problems.append(f"pull request #{self.pr} is {pull.get('state')}")
        head = pull.get("head") or {}
        ref = head.get("ref") or ""
        if not _DOCS_BRANCH.fullmatch(ref):
            problems.append(_BRANCH_STEP.format(ref=ref, o=self.repo.owner, r=self.repo.name, sha=head.get("sha")))
        title = pull.get("title") or ""
        if not _DOCS_TITLE.match(title):
            problems.append(f'title "{title}" is not a Conventional Commit docs title, such as "docs: <summary>"')
        return _verdict(problems)
