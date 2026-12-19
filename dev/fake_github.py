"""An in-memory GitHub that answers the `gh api` calls the tool makes."""

import copy
import fnmatch
import json
import os
import re
import subprocess
from http import HTTPStatus
from typing import Any
from urllib.parse import parse_qs, unquote, urlsplit

from firstsession.github import GhError

PULL_HEAD_SHA = "0123456789abcdef0123456789abcdef01234567"
_SHA = re.compile(r"[0-9a-f]{40}")
NOT_FOUND = (404, {"message": "Not Found"})
INVALID = (422, {"message": "Validation Failed"})
NOT_AN_OBJECT = (400, {"message": "fake GitHub: the request body is not a JSON object"})
REFUSED = "Resource not accessible by integration"
NO_SECRET_SCANNING = "Secret scanning is not available for this repository."
NO_CODE_SCANNING = "Code Security must be enabled for this repository to use code scanning."
# How the fake declines a ruleset on a private repository without a paid plan. A model, not GitHub's recorded text: the
# tool looks only for "upgrade" or "public" in it, and the live text is on the dev README's list of what is unverified.
RULESETS_NEED_A_PLAN = "Upgrade to GitHub Pro or make this repository public to enable this feature."
MERGE_FIELDS = ("allow_squash_merge", "allow_merge_commit", "allow_rebase_merge",
                "delete_branch_on_merge", "squash_merge_commit_title", "squash_merge_commit_message",
                "merge_commit_title", "merge_commit_message")
SECURITY_FIELDS = ("secret_scanning", "secret_scanning_push_protection", "dependabot_security_updates")
INT_KEYED = ("issues", "milestones", "sub_issues", "rulesets", "pulls", "reviews", "comments", "releases")
MERGE_METHODS = ("merge", "squash", "rebase")
# Review events and the state GitHub gives each. No event leaves a review pending, which has not been submitted.
REVIEW_STATES = {"APPROVE": "APPROVED", "REQUEST_CHANGES": "CHANGES_REQUESTED", "COMMENT": "COMMENTED"}
GIT_IDENTITY = {"GIT_AUTHOR_NAME": "GitHub", "GIT_AUTHOR_EMAIL": "noreply@github.com",
                "GIT_COMMITTER_NAME": "GitHub", "GIT_COMMITTER_EMAIL": "noreply@github.com"}
NO_ADVISORIES = (404, {"message": "Not Found: the fake GitHub does not serve security advisories; a rehearsal "
                                  "plants no vulnerability in a published version"})
NO_WORKFLOW_RUNS = (404, {"message": "Not Found: the fake GitHub has no workflow runs, so none can be run again"})
NOT_MERGEABLE = (405, {"message": "Pull Request is not mergeable"})
# GitHub's closing keywords, as its documentation lists them, then `#n` or `owner/repo#n`.
_CLOSING = re.compile(r"(?<![\w-])(?:close[sd]?|fix(?:es|ed)?|resolve[sd]?):?\s+(?:([\w.-]+/[\w.-]+))?#([0-9]+)\b",
                      re.IGNORECASE)
MERGED_AT = "2026-01-01T00:00:00Z"      # every merge and every submitted review is stamped with this: the fake has no clock


class FailAfter(dict):
    """(METHOD, path prefix) -> limit. Assigning or removing a key restarts its success count."""

    def __init__(self, *args, **kwargs):
        super().__init__()
        self.succeeded: dict[tuple[str, str], int] = {}
        self.update(*args, **kwargs)

    def __setitem__(self, key, limit):
        super().__setitem__(key, limit)
        self.succeeded[key] = 0

    def __delitem__(self, key):
        super().__delitem__(key)
        self.succeeded.pop(key, None)

    def pop(self, key, *default):
        self.succeeded.pop(key, None)
        return super().pop(key, *default)

    def popitem(self):
        key, limit = super().popitem()
        self.succeeded.pop(key, None)
        return key, limit

    def clear(self):
        super().clear()
        self.succeeded.clear()

    def update(self, *args, **kwargs):
        for key, limit in dict(*args, **kwargs).items():
            self[key] = limit

    def setdefault(self, key, limit=None):
        if key not in self:
            self[key] = limit
        return self[key]

    def __ior__(self, other):
        self.update(other)
        return self


class FakeGitHub:
    def __init__(self, owner="octo", repo="demo", *, private=False, is_template=False,
                 admin=True, paid_security=False, paid_plan=False, default_branch="main", has_issues=True):
        self.owner = owner
        self.repo = repo
        self.private = private
        self.admin = admin
        self.paid_security = paid_security      # secret scanning and code scanning on a private repository
        self.paid_plan = paid_plan              # rulesets on a private repository
        self.refuse: set[tuple[str, str]] = set()
        self.fail_after = FailAfter()
        self.calls: list[tuple[str, str, dict | None]] = []
        self.issues: dict[int, dict] = {}
        self.labels: dict[str, dict] = {}
        self.milestones: dict[int, dict] = {}
        self.sub_issues: dict[int, list[int]] = {}
        self.rulesets: dict[int, dict] = {}
        self.pulls: dict[int, dict] = {}
        self.merges: list[tuple[int, str, str]] = []        # (number, base_ref, merge_method), one per API merge
        self.reviews: dict[int, list[dict]] = {}            # pull request number -> its reviews, oldest first
        self.comments: dict[int, list[dict]] = {}           # issue or pull request number -> its comments
        self.releases: dict[int, dict] = {}                 # release id -> the release
        self.check_runs: dict[str, list[dict]] = {}         # commit sha -> its check runs, oldest first
        self.refs: dict[str, str] = {}            # "refs/heads/<branch>" -> sha, only those made through the API
        # Names of checks that every commit has passed, unless it has a run of its own by that name. Empty: none does.
        self.auto_pass_checks: list[str] = []
        # A bare git repository standing for GitHub's copy of the code, or None. Not saved: the caller sets it each time.
        # With it the fake looks branches up, keeps each open pull request's head sha right, and merges in it.
        self.origin: str | None = None
        self.vulnerability_alerts = False
        self.private_vulnerability_reporting = False
        self.repo_settings: dict = {
            "is_template": is_template,
            "default_branch": default_branch,
            "has_issues": has_issues,
            "allow_squash_merge": True,
            "allow_merge_commit": True,
            "allow_rebase_merge": True,
            "delete_branch_on_merge": False,
            "squash_merge_commit_title": "COMMIT_OR_PR_TITLE",
            "squash_merge_commit_message": "COMMIT_MESSAGES",
            "merge_commit_title": "MERGE_MESSAGE",
            "merge_commit_message": "PR_TITLE",
            "security_and_analysis": {name: {"status": "disabled"} for name in SECURITY_FIELDS},
        }

    @property
    def fail_after(self) -> FailAfter:
        return self._fail_after

    @fail_after.setter
    def fail_after(self, value: dict) -> None:
        self._fail_after = FailAfter(value)

    # -- state helpers -------------------------------------------------------

    def add_pull(self, number: int, title: str, head_ref: str, state: str = "open",
                 milestone: int | None = None, *, base_ref: str = "main", body: str | None = None,
                 draft: bool = False, merged: bool = False, assignees=(), labels=(),
                 sha: str = PULL_HEAD_SHA) -> None:
        """A merged pull request is closed, whatever `state` says."""
        self.pulls[number] = {
            "number": number,
            "title": title,
            "body": body,
            "state": "closed" if merged else state,
            "draft": draft,
            "merged": merged,
            "merged_at": MERGED_AT if merged else None,
            "merge_commit_sha": None,
            "head": {"ref": head_ref, "sha": sha},
            "base": {"ref": base_ref},
            "milestone": self._milestone_ref(milestone),
            "assignees": [{"login": login} for login in assignees],
            "labels": self._label_refs(list(labels)),
        }

    def add_review(self, number: int, body: str, event: str = "COMMENT", *, commit_id: str | None = None) -> None:
        """A submitted review on a pull request, as the fake's one reviewer leaves it: on `commit_id` if it is given,
        otherwise on the pull request's head commit."""
        given = {} if commit_id is None else {"commit_id": commit_id}
        status, data = self._post_review(str(number), {"body": body, "event": event, **given})
        assert status == 200, data

    def add_check_run(self, sha: str, name: str, conclusion: str | None = "success", status: str = "completed") -> None:
        """A check run on a commit. One that has not completed has no conclusion, whatever is passed."""
        number = 1 + sum(len(runs) for runs in self.check_runs.values())
        self.check_runs.setdefault(sha, []).append({
            "id": number, "name": name, "head_sha": sha, "status": status,
            "conclusion": conclusion if status == "completed" else None})

    def _milestone_ref(self, number: int | None) -> dict | None:
        if number is None:
            return None
        return {"number": number, "title": self.milestones[number]["title"]}

    def _label_refs(self, names: list[str]) -> list[dict]:
        return [copy.deepcopy(self.labels.get(name, {"name": name})) for name in names]

    def _pull_as_issue(self, pull: dict) -> dict:
        n = pull["number"]
        return {"number": n, "id": 1000 + n, "title": pull["title"], "body": pull.get("body"),
                "state": pull["state"], "labels": pull["labels"], "milestone": pull["milestone"],
                "assignees": pull["assignees"],
                "pull_request": {"url": f"https://api.github.com/repos/{self.owner}/{self.repo}/pulls/{n}"}}

    def _issue_or_pull(self, n: int) -> dict | None:
        if n in self.issues:
            return self.issues[n]
        if n in self.pulls:
            return self._pull_as_issue(self.pulls[n])
        return None

    def _apply_issue_fields(self, issue: dict, body: dict) -> tuple[int, Any] | None:
        for key in ("title", "body", "state"):
            if key in body:
                issue[key] = body[key]
        if "assignees" in body:
            issue["assignees"] = [{"login": login} for login in body["assignees"]]
        if "labels" in body:
            issue["labels"] = self._label_refs(body["labels"])
        if "milestone" in body:
            if body["milestone"] is not None and body["milestone"] not in self.milestones:
                return INVALID
            issue["milestone"] = self._milestone_ref(body["milestone"])
        return None

    # -- the request door ----------------------------------------------------

    def handle(self, method: str, path: str, body: dict | None) -> tuple[int, Any]:
        self.calls.append((method, path, copy.deepcopy(body)))
        self._follow_branches()
        watched = [key for key in self.fail_after if key[0] == method and path.startswith(key[1])]
        for key in watched:
            if self.fail_after.succeeded[key] >= self.fail_after[key]:
                raise GhError(f"fake network failure on {method} {path}")
        if any(m == method and path.startswith(prefix) for m, prefix in self.refuse):
            return 403, {"message": REFUSED}
        split = urlsplit(path)
        query = {k: v[-1] for k, v in parse_qs(split.query).items()}
        parts = [unquote(p) for p in split.path.split("/")] if split.path else []
        status, data = self._route(method, parts, query, body or {})
        if 200 <= status < 300:
            for key in watched:
                self.fail_after.succeeded[key] += 1
        return status, copy.deepcopy(data)

    def _route(self, method: str, parts: list[str], query: dict, body: dict) -> tuple[int, Any]:
        if parts[:2] == ["git", "refs"]:
            return self._git_ref(method, parts[2:], body)
        if method == "GET" and parts[:2] == ["git", "ref"] and len(parts) > 2:
            return self._get_ref("/".join(parts[2:]))
        if method == "GET" and parts[:2] == ["git", "matching-refs"] and len(parts) > 2:
            return self._matching_refs("/".join(parts[2:]))
        if parts[:1] == ["security-advisories"]:
            return (200, []) if method == "GET" and len(parts) == 1 else NO_ADVISORIES
        if parts[:2] == ["actions", "runs"]:
            return (200, {"total_count": 0, "workflow_runs": []}) if method == "GET" and len(parts) == 2 \
                else NO_WORKFLOW_RUNS
        if method == "GET" and parts[:1] == ["compare"] and len(parts) > 1:
            return self._compare("/".join(parts[1:]))
        if parts[:1] == ["releases"]:
            return self._releases(method, parts[1:], body)
        route = (method, len(parts), parts[0] if parts else "")
        tail = parts[1:]
        handlers = {
            ("GET", 0, ""): lambda: self._get_repo(),
            ("PATCH", 0, ""): lambda: self._patch_repo(body),
            ("GET", 1, "labels"): lambda: (200, _page(list(self.labels.values()), query)),
            ("POST", 1, "labels"): lambda: self._post_label(body),
            ("PATCH", 2, "labels"): lambda: self._patch_label(tail[0], body),
            ("GET", 1, "milestones"): lambda: self._get_milestones(query),
            ("POST", 1, "milestones"): lambda: self._post_milestone(body),
            ("PATCH", 2, "milestones"): lambda: self._patch_milestone(tail[0], body),
            ("GET", 1, "issues"): lambda: self._get_issues(query),
            ("POST", 1, "issues"): lambda: self._post_issue(body),
            ("GET", 2, "issues"): lambda: self._get_issue(tail[0]),
            ("PATCH", 2, "issues"): lambda: self._patch_issue(tail[0], body),
            ("GET", 3, "issues"): lambda: self._get_issue_children(tail, query),
            ("POST", 3, "issues"): lambda: self._post_issue_child(tail, body),
            ("GET", 1, "rulesets"): lambda: (200, [{"id": r["id"], "name": r.get("name")}
                                                  for r in self.rulesets.values()]),
            ("POST", 1, "rulesets"): lambda: self._post_ruleset(body),
            ("GET", 2, "rulesets"): lambda: self._get_ruleset(tail[0]),
            ("PUT", 2, "rulesets"): lambda: self._put_ruleset(tail[0], body),
            ("GET", 1, "vulnerability-alerts"): lambda: (204, None) if self.vulnerability_alerts else NOT_FOUND,
            ("PUT", 1, "vulnerability-alerts"): lambda: self._set("vulnerability_alerts"),
            ("PUT", 1, "automated-security-fixes"): lambda: self._enable_security_fixes(),
            ("GET", 1, "private-vulnerability-reporting"):
                lambda: (200, {"enabled": self.private_vulnerability_reporting}),
            ("PUT", 1, "private-vulnerability-reporting"): lambda: self._set("private_vulnerability_reporting"),
            ("GET", 2, "code-scanning"): lambda: self._get_code_scanning_alerts(tail[0]),
            ("GET", 1, "pulls"): lambda: self._get_pulls(query),
            ("POST", 1, "pulls"): lambda: self._post_pull(body),
            ("GET", 2, "pulls"): lambda: self._get_pull(tail[0]),
            ("PATCH", 2, "pulls"): lambda: self._patch_pull(tail[0], body),
            ("PUT", 3, "pulls"): lambda: self._put_pull(tail, body),
            ("GET", 3, "pulls"): lambda: self._pull_reviews(tail, "GET", body, query),
            ("POST", 3, "pulls"): lambda: self._pull_reviews(tail, "POST", body, query),
            ("GET", 3, "commits"): lambda: self._get_check_runs(tail, query),
            ("GET", 2, "commits"): lambda: self._get_commit(tail[0]),
        }
        handler = handlers.get(route)
        return handler() if handler else NOT_FOUND

    # -- repository ----------------------------------------------------------

    def _get_repo(self) -> tuple[int, Any]:
        data = copy.deepcopy(self.repo_settings)
        if not self.admin:
            for key in MERGE_FIELDS + ("security_and_analysis",):
                data[key] = None
        data.update({
            "name": self.repo,
            "full_name": f"{self.owner}/{self.repo}",
            "private": self.private,
            "permissions": {"admin": self.admin, "maintain": self.admin, "push": True,
                            "triage": True, "pull": True},
        })
        return 200, data

    def _patch_repo(self, body: dict) -> tuple[int, Any]:
        security = body.get("security_and_analysis") or {}
        enables_scanning = (security.get("secret_scanning") or {}).get("status") == "enabled"
        if enables_scanning and self.private and not self.paid_security:
            return 422, {"message": NO_SECRET_SCANNING}
        for key, value in body.items():
            if key == "private":
                self.private = value
            elif key == "security_and_analysis":
                self.repo_settings[key].update(copy.deepcopy(value))
            else:
                self.repo_settings[key] = copy.deepcopy(value)
        return self._get_repo()

    def _set(self, flag: str) -> tuple[int, Any]:
        setattr(self, flag, True)
        return 204, None

    def _enable_security_fixes(self) -> tuple[int, Any]:
        self.repo_settings["security_and_analysis"]["dependabot_security_updates"] = {"status": "enabled"}
        return 204, None

    def _get_code_scanning_alerts(self, name: str) -> tuple[int, Any]:
        if name != "alerts":
            return NOT_FOUND
        if self.private and not self.paid_security:
            return 403, {"message": NO_CODE_SCANNING}
        return 200, []

    # -- labels and milestones -----------------------------------------------

    def _post_label(self, body: dict) -> tuple[int, Any]:
        name = body.get("name")
        if not name or name in self.labels:
            return INVALID
        self.labels[name] = {"name": name, "description": body.get("description", ""),
                             "color": body.get("color", "ededed")}
        return 201, self.labels[name]

    def _patch_label(self, name: str, body: dict) -> tuple[int, Any]:
        if name not in self.labels:
            return NOT_FOUND
        label = self.labels.pop(name)
        label.update({k: body[k] for k in ("description", "color") if k in body})
        label["name"] = body.get("new_name", name)
        self.labels[label["name"]] = label
        return 200, label

    def _get_milestones(self, query: dict) -> tuple[int, Any]:
        state = query.get("state", "open")
        found = [m for _, m in sorted(self.milestones.items()) if state == "all" or m["state"] == state]
        return 200, _page(found, query)

    def _post_milestone(self, body: dict) -> tuple[int, Any]:
        title = body.get("title")
        if not title or any(m["title"] == title for m in self.milestones.values()):
            return INVALID
        number = max(self.milestones, default=0) + 1
        self.milestones[number] = {"number": number, "title": title,
                                   "description": body.get("description"),
                                   "state": body.get("state", "open")}
        return 201, self.milestones[number]

    def _patch_milestone(self, n: str, body: dict) -> tuple[int, Any]:
        milestone = self.milestones.get(_int(n))
        if milestone is None:
            return NOT_FOUND
        milestone.update({k: body[k] for k in ("title", "description", "state") if k in body})
        return 200, milestone

    # -- issues --------------------------------------------------------------

    def _get_issues(self, query: dict) -> tuple[int, Any]:
        state = query.get("state", "open")
        wanted = query.get("milestone")
        labels = [name for name in query.get("labels", "").split(",") if name]
        found = []
        for n in sorted(set(self.issues) | set(self.pulls)):
            issue = self._issue_or_pull(n)
            if state != "all" and issue["state"] != state:
                continue
            if any(name not in {label["name"] for label in issue["labels"]} for name in labels):
                continue
            number = issue["milestone"]["number"] if issue["milestone"] else None
            if wanted == "none" and number is not None:
                continue
            if wanted == "*" and number is None:
                continue
            if wanted not in (None, "none", "*") and str(number) != wanted:
                continue
            found.append(issue)
        return 200, _page(found, query)

    def _post_issue(self, body: dict) -> tuple[int, Any]:
        if not body.get("title"):
            return INVALID
        number = max(set(self.issues) | set(self.pulls), default=0) + 1
        issue = {"number": number, "id": 1000 + number, "title": body["title"],
                 "body": body.get("body"), "state": "open", "state_reason": None, "labels": [],
                 "milestone": None, "assignees": []}
        error = self._apply_issue_fields(issue, {k: v for k, v in body.items() if k != "state"})
        if error:
            return error
        self.issues[number] = issue
        return 201, issue

    def _get_issue(self, n: str) -> tuple[int, Any]:
        issue = self._issue_or_pull(_int(n))
        return (200, issue) if issue else NOT_FOUND

    def _patch_issue(self, n: str, body: dict) -> tuple[int, Any]:
        """An issue, or a pull request through its number: its title, body, state, labels, assignees and milestone."""
        store = self.issues if _int(n) in self.issues else self.pulls
        issue = store.get(_int(n))
        if issue is None:
            return NOT_FOUND
        updated = copy.deepcopy(issue)
        error = self._apply_issue_fields(updated, body)
        if error:
            return error
        if store is self.issues and not self._set_state_reason(issue, updated, body.get("state_reason")):
            return INVALID
        store[issue["number"]] = updated
        return 200, (updated if store is self.issues else self._pull_as_issue(updated))

    @staticmethod
    def _set_state_reason(before: dict, after: dict, given: Any) -> bool:
        """Closing an issue stores the given reason, `completed` if none; reopening sets `reopened`; any other change
        keeps it. False for a reason GitHub has no such value for."""
        if given not in (None, "completed", "not_planned", "duplicate"):
            return False
        if after["state"] == "closed" and (before["state"] != "closed" or given):
            after["state_reason"] = given or "completed"
        elif after["state"] == "open" and before["state"] != "open":
            after["state_reason"] = "reopened"
        return True

    def _get_issue_children(self, tail: list[str], query: dict) -> tuple[int, Any]:
        if tail[1] == "comments":
            number = _int(tail[0])
            return (200, _page(self.comments.get(number, []), query)) if self._issue_or_pull(number) else NOT_FOUND
        return self._get_sub_issues(tail, query)

    def _post_issue_child(self, tail: list[str], body: dict) -> tuple[int, Any]:
        if tail[1] == "comments":
            return self._post_comment(tail[0], body)
        return self._post_sub_issue(tail, body)

    def _post_comment(self, n: str, body: dict) -> tuple[int, Any]:
        """A comment on an issue or a pull request, through its number."""
        number = _int(n)
        if self._issue_or_pull(number) is None:
            return NOT_FOUND
        if not isinstance(body.get("body"), str) or not body["body"]:
            return INVALID
        comments = self.comments.setdefault(number, [])
        comment = {"id": 1 + sum(len(c) for c in self.comments.values()), "user": {"login": self.owner},
                   "body": body["body"], "created_at": MERGED_AT}
        comments.append(comment)
        return 201, comment

    def _get_sub_issues(self, tail: list[str], query: dict) -> tuple[int, Any]:
        parent = _int(tail[0])
        if tail[1] != "sub_issues" or parent not in self.issues:
            return NOT_FOUND
        return 200, _page([self.issues[n] for n in self.sub_issues.get(parent, [])], query)

    def _post_sub_issue(self, tail: list[str], body: dict) -> tuple[int, Any]:
        """Link an issue under the parent. An issue that has another parent moves only with `replace_parent: true`."""
        parent = _int(tail[0])
        if tail[1] != "sub_issues" or parent not in self.issues:
            return NOT_FOUND
        child = next((n for n, i in self.issues.items() if i["id"] == body.get("sub_issue_id")), None)
        current = next((p for p, subs in self.sub_issues.items() if child in subs), None)
        if child is None or child == parent or current == parent:
            return INVALID
        if current is not None:
            if body.get("replace_parent") is not True:
                return INVALID
            self.sub_issues[current].remove(child)
        self.sub_issues.setdefault(parent, []).append(child)
        return 201, self.issues[parent]

    # -- rulesets and pulls --------------------------------------------------

    def _post_ruleset(self, body: dict) -> tuple[int, Any]:
        if self.private and not self.paid_plan:
            return 403, {"message": RULESETS_NEED_A_PLAN}
        ruleset_id = max(self.rulesets, default=0) + 1
        self.rulesets[ruleset_id] = {**copy.deepcopy(body), "id": ruleset_id}
        return 201, self.rulesets[ruleset_id]

    def _get_ruleset(self, ruleset_id: str) -> tuple[int, Any]:
        ruleset = self.rulesets.get(_int(ruleset_id))
        return (200, ruleset) if ruleset else NOT_FOUND

    def _put_ruleset(self, ruleset_id: str, body: dict) -> tuple[int, Any]:
        key = _int(ruleset_id)
        if key not in self.rulesets:
            return NOT_FOUND
        if self.private and not self.paid_plan:
            return 403, {"message": RULESETS_NEED_A_PLAN}
        self.rulesets[key] ={**self.rulesets[key], **copy.deepcopy(body), "id": key}
        return 200, self.rulesets[key]

    def _get_pull(self, n: str) -> tuple[int, Any]:
        pull = self.pulls.get(_int(n))
        return (200, pull) if pull else NOT_FOUND

    def _get_pulls(self, query: dict) -> tuple[int, Any]:
        """Filtered by `state` (default open), by `base` and by `head`, as `owner:branch` or a bare branch."""
        state, base = query.get("state", "open"), query.get("base")
        owner, _, ref = query.get("head", "").rpartition(":")
        found = [p for _, p in sorted(self.pulls.items()) if (state == "all" or p["state"] == state)
                 and (base is None or p["base"]["ref"] == base)
                 and (not ref or (p["head"]["ref"] == ref and owner in ("", self.owner)))]
        return 200, _page(found, query)

    def _post_pull(self, body: dict) -> tuple[int, Any]:
        """An open pull request numbered with the issues, a draft if `draft` is true. Without an origin the fake has no
        branches and the head is not looked up; with one, both branches must be there and differ by a commit."""
        title, head, base = body.get("title"), body.get("head"), body.get("base")
        draft = body.get("draft", False)
        if not (title and isinstance(head, str) and head and base and isinstance(draft, bool)):
            return INVALID
        ref = head.removeprefix(f"{self.owner}:")
        if any(p["state"] == "open" and p["head"]["ref"] == ref and p["base"]["ref"] == base
               for p in self.pulls.values()):
            return INVALID                  # GitHub refuses only the same head and base twice
        sha = PULL_HEAD_SHA
        if self.origin is not None:
            heads = self._origin_heads()
            missing = [(field, name) for field, name in (("head", ref), ("base", base)) if name not in heads]
            if missing:
                return 422, {"message": "Validation Failed", "errors": [
                    {"resource": "PullRequest", "field": field, "code": "invalid",
                     "message": f"the branch {name} is not in the repository"} for field, name in missing]}
            sha = heads[ref]
            if self._origin("rev-list", "--count", f"{heads[base]}..{sha}").stdout.strip() == "0":
                return 422, {"message": "Validation Failed", "errors": [
                    {"resource": "PullRequest", "code": "custom", "message": f"No commits between {base} and {ref}"}]}
        number = max(set(self.issues) | set(self.pulls), default=0) + 1
        self.add_pull(number, title, ref, base_ref=base, body=body.get("body"), draft=draft, sha=sha)
        if self.origin is not None:
            self._origin("update-ref", f"refs/pull/{number}/head", sha)
        return 201, self.pulls[number]

    def _patch_pull(self, n: str, body: dict) -> tuple[int, Any]:
        pull = self.pulls.get(_int(n))
        if pull is None:
            return NOT_FOUND
        if body.get("state", "open") not in ("open", "closed"):
            return INVALID
        if "base" in body:
            base = body["base"]
            if (not isinstance(base, str) or not base or pull["state"] != "open"
                    or (self.origin is not None and base not in self._origin_heads())
                    or any(p is not pull and p["state"] == "open" and p["head"]["ref"] == pull["head"]["ref"]
                           and p["base"]["ref"] == base for p in self.pulls.values())):
                return INVALID
            pull["base"]["ref"] = base
        pull.update({key: body[key] for key in ("title", "body", "state") if key in body})
        return 200, pull

    def _put_pull(self, tail: list[str], body: dict) -> tuple[int, Any]:
        """Merge a pull request. Without an origin only the fake's state changes. One that is not open, or that cannot be
        merged in the origin, is refused with 405, which is how GitHub refuses a merge it will not make."""
        pull = self.pulls.get(_int(tail[0]))
        if tail[1] == "update-branch" and pull is not None:
            return self._update_branch(pull)
        if tail[1] != "merge" or pull is None:
            return NOT_FOUND
        method = body.get("merge_method", "merge")
        if method not in MERGE_METHODS:
            return INVALID
        if pull["state"] != "open":
            return NOT_MERGEABLE
        if pull["draft"]:
            return 405, {"message": "Pull Request is still a draft"}
        if "sha" in body and body["sha"] != pull["head"]["sha"]:
            return 409, {"message": "Head branch was modified. Review and try the merge again."}
        sha = pull["head"]["sha"]
        if self.origin is not None:
            sha, refused = self._merge_in_origin(pull, method)
            if sha is None:
                return 405, {"message": refused}
            pull["merge_commit_sha"] = sha
        pull["state"], pull["merged"], pull["merged_at"] = "closed", True, MERGED_AT
        if pull["base"]["ref"] == self.repo_settings["default_branch"]:
            self._close_named_issues(pull.get("body") or "")
        self.merges.append((pull["number"], pull["base"]["ref"], method))
        return 200, {"sha": sha, "merged": True, "message": "Pull Request successfully merged"}

    def _close_named_issues(self, body: str) -> None:
        """A merge into the default branch closes each issue of this repository that the body names with a closing
        keyword, as GitHub does; a merge into any other branch closes nothing."""
        for repo, number in _CLOSING.findall(body):
            issue = self.issues.get(int(number))
            if issue is not None and repo.lower() in ("", f"{self.owner}/{self.repo}".lower()):
                issue["state"], issue["state_reason"] = "closed", "completed"

    def _pull_reviews(self, tail: list[str], method: str, body: dict, query: dict) -> tuple[int, Any]:
        if tail[1] != "reviews" or _int(tail[0]) not in self.pulls:
            return NOT_FOUND
        if method == "GET":
            return 200, _page(self.reviews.get(_int(tail[0]), []), query)
        return self._post_review(tail[0], body)

    def _post_review(self, n: str, body: dict) -> tuple[int, Any]:
        """Submit a review: `event` is APPROVE, REQUEST_CHANGES or COMMENT; without one it stays PENDING. As on GitHub,
        a comment or a request for changes needs a body, and the review is made on the `commit_id` given, or else on the
        head commit."""
        number, event = _int(n), body.get("event")
        if event is not None and event not in REVIEW_STATES:
            return INVALID
        if event in ("COMMENT", "REQUEST_CHANGES") and not body.get("body"):
            return INVALID
        commit = body.get("commit_id") or self.pulls[number]["head"]["sha"]
        if not (isinstance(commit, str) and _SHA.fullmatch(commit)) or (
                self.origin is not None and self._origin("cat-file", "-e", f"{commit}^{{commit}}").returncode != 0):
            return INVALID
        review = {"id": 1 + sum(len(r) for r in self.reviews.values()), "user": {"login": self.owner},
                  "body": body.get("body", ""), "state": REVIEW_STATES.get(event, "PENDING"),
                  "commit_id": commit,
                  "submitted_at": MERGED_AT if event else None}
        self.reviews.setdefault(number, []).append(review)
        return 200, review

    def _get_check_runs(self, tail: list[str], query: dict) -> tuple[int, Any]:
        if tail[1] != "check-runs":
            return NOT_FOUND
        runs = list(self.check_runs.get(tail[0], []))
        for index, name in enumerate(self.auto_pass_checks):
            if not any(run["name"] == name for run in runs):
                runs.append({"id": 1_000_000 + index, "name": name, "head_sha": tail[0], "status": "completed",
                             "conclusion": "success"})
        return 200, {"total_count": len(runs), "check_runs": _page(runs, query)}

    # -- the origin ----------------------------------------------------------

    def _origin(self, *args: str, stdin: str | None = None) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "--git-dir", str(self.origin), *args], input=stdin, capture_output=True,
                              text=True, env={**os.environ, **GIT_IDENTITY, "GIT_CONFIG_GLOBAL": os.devnull,
                                              "GIT_CONFIG_SYSTEM": os.devnull})

    def _origin_heads(self) -> dict[str, str]:
        """Branch name -> commit sha, for every branch in the origin."""
        listed = self._origin("for-each-ref", "--format=%(refname:strip=2) %(objectname)", "refs/heads").stdout
        return {name: sha for name, _, sha in (line.rpartition(" ") for line in listed.splitlines())}

    def _follow_branches(self) -> None:
        """Each open pull request's head sha is that of its branch in the origin, as on GitHub, and its head commit
        stays reachable under refs/pull/<n>/head, which is also how it stays fetchable once the branch is deleted."""
        if self.origin is not None:
            heads = self._origin_heads()
            for pull in self.pulls.values():
                if pull["state"] == "open" and pull["head"]["ref"] in heads:
                    pull["head"]["sha"] = heads[pull["head"]["ref"]]
                    self._origin("update-ref", f"refs/pull/{pull['number']}/head", pull["head"]["sha"])

    def _resolve(self, name: str) -> str | None:
        """The commit a branch name or a sha names in the origin, or None."""
        if self.origin is None:
            return None
        for candidate in (f"refs/heads/{name}", name):
            found = self._origin("rev-parse", "--verify", "-q", f"{candidate}^{{commit}}")
            if found.returncode == 0:
                return found.stdout.strip()
        return None

    def _get_ref(self, name: str) -> tuple[int, Any]:
        """GET git/ref/<name>, such as heads/main: from the origin, else from the refs made through the API."""
        ref = f"refs/{name}"
        sha = self._origin("rev-parse", "--verify", "-q", ref).stdout.strip() if self.origin is not None \
            else self.refs.get(ref)
        if not sha:
            return NOT_FOUND
        return 200, {"ref": ref, "object": {"type": "commit", "sha": sha}}

    def _matching_refs(self, prefix: str) -> tuple[int, Any]:
        """GET git/matching-refs/<prefix>, such as heads/release/: the refs that start with refs/<prefix>."""
        start = f"refs/{prefix}"
        if self.origin is not None:
            listed = self._origin("for-each-ref", "--format=%(refname) %(objectname)", "refs/heads", "refs/tags")
            found = {name: sha for name, _, sha in (line.rpartition(" ") for line in listed.stdout.splitlines())}
        else:
            found = self.refs
        return 200, [{"ref": ref, "object": {"type": "commit", "sha": sha}}
                     for ref, sha in sorted(found.items()) if ref.startswith(start)]

    def _get_commit(self, sha: str) -> tuple[int, Any]:
        """GET commits/<sha> with its parents, from the origin."""
        if self.origin is None or not _SHA.fullmatch(sha):
            return NOT_FOUND
        done = self._origin("rev-list", "--parents", "-n", "1", f"{sha}^{{commit}}")
        if done.returncode != 0:
            return NOT_FOUND
        found = done.stdout.split()
        message = self._origin("log", "-1", "--format=%B", found[0]).stdout.strip()
        return 200, {"sha": found[0], "parents": [{"sha": parent} for parent in found[1:]],
                     "commit": {"message": message}}

    def _compare(self, spec: str) -> tuple[int, Any]:
        """GET compare/<base>...<head>, each a branch or a sha: its status, as `identical`, `ahead`, `behind` or
        `diverged`, and the number of commits the head is ahead and behind."""
        base_name, dots, head_name = spec.partition("...")
        base, head = self._resolve(base_name), self._resolve(head_name)
        if not dots or base is None or head is None:
            return NOT_FOUND
        ahead = int(self._origin("rev-list", "--count", f"{base}..{head}").stdout)
        behind = int(self._origin("rev-list", "--count", f"{head}..{base}").stdout)
        status = "identical" if not (ahead or behind) else "ahead" if not behind else "behind" if not ahead else "diverged"
        return 200, {"status": status, "ahead_by": ahead, "behind_by": behind, "total_commits": ahead,
                     "base_commit": {"sha": base}, "merge_base_commit": {"sha": self._origin(
                         "merge-base", base, head).stdout.strip() or None}}

    def _releases(self, method: str, tail: list[str], body: dict) -> tuple[int, Any]:
        """POST releases publishes one (a tag that is not in the origin is made, as a lightweight tag on the default
        branch's head, as GitHub does); GET releases/tags/<tag> reads a published one."""
        if method == "GET" and len(tail) == 2 and tail[0] == "tags":
            found = next((r for r in self.releases.values() if r["tag_name"] == tail[1] and not r["draft"]), None)
            return (200, found) if found else NOT_FOUND
        flags = [body.get(key, False) for key in ("draft", "prerelease")]
        if method != "POST" or tail:
            return NOT_FOUND
        if not body.get("tag_name") or not all(isinstance(f, bool) for f in flags) \
                or any(r["tag_name"] == body["tag_name"] for r in self.releases.values()):
            return INVALID
        tag = body["tag_name"]
        if self.origin is not None and not flags[0] and self._origin(
                "rev-parse", "--verify", "-q", f"refs/tags/{tag}").returncode != 0:
            head = self._origin_heads().get(self.repo_settings["default_branch"])
            if head:
                self._origin("update-ref", f"refs/tags/{tag}", head)
        number = max(self.releases, default=0) + 1
        self.releases[number] = {"id": number, "tag_name": tag, "name": body.get("name", tag),
                                 "body": body.get("body"), "draft": flags[0], "prerelease": flags[1],
                                 "html_url": f"https://github.com/{self.owner}/{self.repo}/releases/tag/{tag}"}
        return 201, self.releases[number]

    def _update_branch(self, pull: dict) -> tuple[int, Any]:
        """PUT pulls/{n}/update-branch: with an origin, the base branch's tip is merged into the head branch with a merge
        commit and the answer is 202. Nothing to bring in, a conflict, a pull request that is not open and a fake with no
        origin are 422 and change nothing."""
        base, head = pull["base"]["ref"], pull["head"]["ref"]
        heads = self._origin_heads() if self.origin is not None else {}
        if pull["state"] != "open" or base not in heads or head not in heads:
            return INVALID
        if self._origin("merge-base", "--is-ancestor", heads[base], heads[head]).returncode == 0:
            return 422, {"message": "There are no new commits on the base branch."}
        merged = self._origin("merge-tree", "--write-tree", heads[base], heads[head])
        if merged.returncode != 0:
            return 422, {"message": "merge conflict between base and head"}
        made = self._origin("commit-tree", merged.stdout.splitlines()[0], "-p", heads[head], "-p", heads[base], "-F", "-",
                            stdin=f"Merge branch '{base}' into {head}\n")
        if made.returncode != 0 or self._origin("update-ref", f"refs/heads/{head}", made.stdout.strip(),
                                                heads[head]).returncode != 0:
            return INVALID
        pull["head"]["sha"] = made.stdout.strip()
        return 202, {"message": "Updating pull request branch.", "url": f"https://api.github.com/repos/{self.owner}/{self.repo}/pulls/{pull['number']}"}

    def _strict(self, base: str) -> bool:
        """Whether an active ruleset that applies to the branch `base` requires it to be up to date: its
        `required_status_checks` rule has `strict_required_status_checks_policy` true."""
        def applies(ruleset: dict) -> bool:
            names = (ruleset.get("conditions") or {}).get("ref_name") or {}
            def matches(patterns: list) -> bool:
                return any(p == "~ALL" or (p == "~DEFAULT_BRANCH" and base == self.repo_settings["default_branch"])
                           or fnmatch.fnmatchcase(f"refs/heads/{base}", p) for p in patterns)
            return matches(names.get("include", [])) and not matches(names.get("exclude", []))
        return any(ruleset.get("enforcement") == "active" and applies(ruleset) and rule["type"] == "required_status_checks"
                   and (rule.get("parameters") or {}).get("strict_required_status_checks_policy") is True
                   for ruleset in self.rulesets.values() for rule in ruleset.get("rules", []))

    def _merge_in_origin(self, pull: dict, method: str) -> tuple[str | None, str]:
        """Merge the pull request's head into its base branch in the origin as GitHub does: a squash is one commit with
        one parent, a merge is a commit with two. The commit's message follows the repository's merge settings, as
        modelled here from GitHub's documentation. The head branch goes if the settings say so. (The new commit's sha, ""),
        or (None, why not) with the origin unchanged. Where a ruleset on the base branch has the strict policy, a head
        that does not contain the base's tip is refused: this is checked only here, since only an origin has commits."""
        base, head = pull["base"]["ref"], pull["head"]["ref"]
        heads = self._origin_heads()
        if base not in heads or head not in heads or method == "rebase":
            return None, "Pull Request is not mergeable"
        if self._strict(base) and self._origin("merge-base", "--is-ancestor", heads[base], heads[head]).returncode != 0:
            return None, f"Head branch is not up to date with the base branch {base}"
        merged = self._origin("merge-tree", "--write-tree", heads[base], heads[head])
        if merged.returncode != 0:
            return None, "Pull Request is not mergeable"
        title, number, settings = pull["title"], pull["number"], self.repo_settings
        parents = ["-p", heads[base]]
        if method == "squash":
            commits = [m.strip() for m in self._origin("log", "--reverse", "--format=%B%x00",
                                                       f"{heads[base]}..{heads[head]}").stdout.split("\0") if m.strip()]
            if settings["squash_merge_commit_title"] == "COMMIT_OR_PR_TITLE" and len(commits) == 1:
                title = commits[0].splitlines()[0]
            text = {"COMMIT_MESSAGES": "\n\n".join("* " + m for m in commits), "PR_BODY": pull["body"] or "",
                    "BLANK": ""}.get(settings["squash_merge_commit_message"], "")
            subject = f"{title} (#{number})"
        else:
            parents += ["-p", heads[head]]
            text = {"PR_TITLE": title, "PR_BODY": pull["body"] or "", "BLANK": ""}.get(
                settings["merge_commit_message"], "")
            subject = (f"{title} (#{number})" if settings["merge_commit_title"] == "PR_TITLE"
                       else f"Merge pull request #{number} from {self.owner}/{head}")
        message = subject + (f"\n\n{text}" if text else "") + "\n"
        made = self._origin("commit-tree", merged.stdout.splitlines()[0], *parents, "-F", "-", stdin=message)
        if made.returncode != 0:
            return None, "Pull Request is not mergeable"
        sha = made.stdout.strip()
        if self._origin("update-ref", f"refs/heads/{base}", sha, heads[base]).returncode != 0:
            return None, "Base branch was modified"
        pull["head"]["sha"] = heads[head]
        if settings["delete_branch_on_merge"] and head != settings["default_branch"]:
            self._origin("update-ref", "-d", f"refs/heads/{head}", heads[head])
        return sha, ""

    # -- branches ------------------------------------------------------------

    def _git_ref(self, method: str, name: list[str], body: dict) -> tuple[int, Any]:
        """POST git/refs creates a ref; PATCH git/refs/<name> moves one made that way. Without an origin the fake has no
        commits, so a sha is checked for its form only and a move is never refused as not a fast-forward. With one,
        POST of a branch (refs/heads/...) makes it in the origin, at a commit that must be there and under a name that
        is not taken, as 422 otherwise; a move and any other ref are recorded in the state only."""
        if method == "POST" and not name and self.origin is not None:
            ref, sha = body.get("ref"), body.get("sha")
            if not (isinstance(ref, str) and ref.startswith("refs/heads/") and isinstance(sha, str)
                    and _SHA.fullmatch(sha)) or self._origin("rev-parse", "--verify", "-q", ref).returncode == 0 \
                    or self._origin("cat-file", "-e", f"{sha}^{{commit}}").returncode != 0 \
                    or self._origin("update-ref", ref, sha, "").returncode != 0:
                return INVALID
            self.refs[ref] = sha
            return 201, {"ref": ref, "object": {"type": "commit", "sha": sha}}
        if method == "POST" and not name:
            ref, status = body.get("ref"), 201
            valid = isinstance(ref, str) and ref.startswith("refs/") and ref.count("/") >= 2 and ref not in self.refs
        elif method == "PATCH" and name:
            ref, status = "/".join(["refs", *name]), 200
            valid = ref in self.refs
        else:
            return NOT_FOUND
        sha = body.get("sha")
        if not (valid and isinstance(sha, str) and _SHA.fullmatch(sha)):
            return INVALID
        self.refs[ref] = sha
        return status, {"ref": ref, "object": {"type": "commit", "sha": sha}}

    # -- the gh command line -------------------------------------------------

    def runner(self, argv: list[str], stdin: str | None) -> tuple[int, str, str]:
        if argv[:4] != ["gh", "api", "--include", "--method"] or len(argv) not in (6, 8):
            return 1, "", f"fake gh: unsupported call {argv}"
        if len(argv) == 8 and argv[6:] != ["--input", "-"]:
            return 1, "", f"fake gh: unsupported call {argv}"
        method, target = argv[4], argv[5]
        body = None
        if len(argv) == 8:
            try:
                body = json.loads(stdin or "")
            except json.JSONDecodeError:
                pass
        base = f"repos/{self.owner}/{self.repo}"
        if len(argv) == 8 and not isinstance(body, dict):
            status, data = NOT_AN_OBJECT
        elif target == base:
            status, data = self.handle(method, "", body)
        elif target.startswith(base + "/"):
            status, data = self.handle(method, target[len(base) + 1:], body)
        else:
            status, data = NOT_FOUND
        reason = HTTPStatus(status).phrase
        text = "" if data is None else json.dumps(data)
        out = f"HTTP/1.1 {status} {reason}\nContent-Type: application/json; charset=utf-8\n\n{text}"
        if 200 <= status < 300:
            return 0, out, ""
        message = data.get("message", reason) if isinstance(data, dict) else reason
        return 1, out, f"gh: {message} (HTTP {status})"

    # -- persistence ---------------------------------------------------------

    def dump(self) -> dict:
        data = {
            "owner": self.owner, "repo": self.repo, "private": self.private, "admin": self.admin,
            "paid_security": self.paid_security, "paid_plan": self.paid_plan,
            "refuse": sorted(list(r) for r in self.refuse),
            "fail_after": [[m, p, n, self.fail_after.succeeded[(m, p)]]
                           for (m, p), n in self.fail_after.items()],
            "calls": [list(c) for c in self.calls], "merges": [list(m) for m in self.merges],
            "check_runs": self.check_runs, "auto_pass_checks": self.auto_pass_checks,
            "labels": self.labels, "refs": self.refs, "repo_settings": self.repo_settings,
            "vulnerability_alerts": self.vulnerability_alerts,
            "private_vulnerability_reporting": self.private_vulnerability_reporting,
        }
        for name in INT_KEYED:
            data[name] = {str(k): v for k, v in getattr(self, name).items()}
        return copy.deepcopy(data)

    @classmethod
    def load(cls, data: dict) -> "FakeGitHub":
        data = copy.deepcopy(data)
        fake = cls(data["owner"], data["repo"], private=data["private"], admin=data["admin"],
                   paid_security=data["paid_security"], paid_plan=data["paid_plan"])
        fake.refuse = {tuple(r) for r in data["refuse"]}
        for m, p, limit, succeeded in data["fail_after"]:
            fake.fail_after[(m, p)] = limit
            fake.fail_after.succeeded[(m, p)] = succeeded
        fake.calls = [tuple(c) for c in data["calls"]]
        fake.merges = [tuple(m) for m in data["merges"]]
        fake.check_runs = data["check_runs"]
        fake.auto_pass_checks = data.get("auto_pass_checks", [])
        fake.labels = data["labels"]
        fake.refs = data["refs"]
        fake.repo_settings = data["repo_settings"]
        fake.vulnerability_alerts = data["vulnerability_alerts"]
        fake.private_vulnerability_reporting = data["private_vulnerability_reporting"]
        for name in INT_KEYED:
            setattr(fake, name, {int(k): v for k, v in data.get(name, {}).items()})
        for pull in fake.pulls.values():
            pull.setdefault("merged", bool(pull.get("merged_at")))
        for issue in fake.issues.values():          # a state saved before the key existed
            issue.setdefault("state_reason", "completed" if issue["state"] == "closed" else None)
        return fake


def _int(text: str) -> int | None:
    return int(text) if text.isdigit() else None


def _page(items: list, query: dict) -> list:
    per_page = int(query.get("per_page", 30))
    page = int(query.get("page", 1))
    return items[(page - 1) * per_page:page * per_page]
