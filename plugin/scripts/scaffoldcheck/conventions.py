"""`scaffold-check conventions`: how a repository differs from conventions version 2.

One Result per item. An item is FAIL if anything was found wrong, otherwise UNVERIFIED if anything could not be
read, otherwise PASS. So a failure already found stays a failure, and nothing passes that was not read.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from scaffoldcheck import CONVENTIONS, record
from scaffoldcheck.github import GitHub, read
from scaffoldcheck.report import Findings, Result, Status
from scaffoldcore import agentsmd
from scaffoldcore.workflows import secret_scan_findings

# The plugin's own copies: rulesets, merge settings, lifecycle files.
TEMPLATES = Path(__file__).resolve().parents[2] / "templates"
PR_CONVENTIONS = ".github/workflows/pr-conventions.yml"
MAIN, RELEASE = "Protect main", "Protect release branches"
_ABSENT = object()


def _create(file: str) -> str:
    return f"create it from {TEMPLATES / file}"


def _fix_ruleset(file: str) -> str:
    return f"change the ruleset in Settings, Rules, Rulesets to match {TEMPLATES / file}"


_NO_CHECK = "the required_status_checks rule does not require "
_BYPASS_HIDDEN = ("GitHub shows a ruleset's bypass actors only to someone who can edit the ruleset; ask the owner to "
                  "confirm that the list is empty")


def _data(name: str) -> Any:
    return json.loads((TEMPLATES / name).read_text(encoding="utf-8"))


def check(gh: GitHub, root: Path) -> list[Result]:
    """The six conventions items, in order, for the repository at `root` and on GitHub."""
    agents, unreadable = record.read_agents(root)
    tiers = {t: (agentsmd.read_tier(agents, t)[0] or []) if agents is not None else [] for t in ("task", "release")}
    repo, repo_why = read(gh, "", "the repository")
    listed, listed_why = read(gh, "rulesets", "the rulesets", every_page=True)
    private = repo.get("private") if isinstance(repo, dict) and isinstance(repo.get("private"), bool) else None
    return [
        _version(agents, unreadable),
        _tiers(agents, unreadable),
        _workflows(Path(root)),
        _ruleset("C-RULESET-MAIN", MAIN, "protect-main.json", tiers["release"], "required_linear_history",
                 'has a "required_linear_history" rule, which blocks the merge commit a release needs; remove it',
                 gh, listed, listed_why, private, other=RELEASE, unreadable=unreadable),
        _ruleset("C-RULESET-RELEASE", RELEASE, "protect-release.json", tiers["task"], "deletion",
                 'has a "deletion" rule, so GitHub cannot delete a merged release branch; remove it',
                 gh, listed, listed_why, private, other=MAIN, unreadable=unreadable),
        _merge_settings(repo, repo_why),
    ]


def _version(agents: str | None, unreadable: str | None) -> Result:
    if unreadable:
        return Result("C-VERSION", Status.UNVERIFIED, unreadable)
    if agents is None:
        return Result("C-VERSION", Status.FAIL, "no AGENTS.md at the root of the repository")
    found = agentsmd.version_lines(agents)
    line = f"Workflow conventions: Scaffold {CONVENTIONS}"
    if not found:
        return Result("C-VERSION", Status.FAIL,
                      f'AGENTS.md has no line "{line}" outside code blocks; add it on a line of its own, not indented')
    if len(found) > 1:
        listed = ", ".join(f"Scaffold {n}" for n in found)
        return Result("C-VERSION", Status.FAIL,
                      f'AGENTS.md has {len(found)} lines of the form "Workflow conventions: Scaffold <N>" ({listed}); '
                      "keep exactly one")
    if found[0] != CONVENTIONS:
        return Result("C-VERSION", Status.FAIL,
                      f"AGENTS.md states version {found[0]}, and this plugin works with {CONVENTIONS}; update the "
                      f"repository to conventions {CONVENTIONS}, or use a plugin version that works with {found[0]}")
    return Result("C-VERSION", Status.PASS, "")


def _tiers(agents: str | None, unreadable: str | None) -> Result:
    f = Findings()
    if unreadable:
        f.unread.append(unreadable)
        return f.result("C-TIERS")
    if agents is None:
        f.problems.append("no AGENTS.md at the root of the repository")
        return f.result("C-TIERS")
    for tier in ("task", "release"):
        names, problem = agentsmd.read_tier(agents, tier)
        if problem:
            f.problems.append(problem)
        else:
            f.problems += [f'the {tier} tier does not name "{n}"' for n in ("PR Conventions", "Secret scan")
                           if n not in names]
    return f.result("C-TIERS")


def _workflows(root: Path) -> Result:
    """`pr-conventions.yml` is the plugin's, so it must equal the plugin's copy. Any other workflow is the project's:
    all that is asked of them is a job named "Secret scan" that runs on pull requests into release branches."""
    f = Findings()
    ours = TEMPLATES / "lifecycle" / PR_CONVENTIONS
    path = root / PR_CONVENTIONS
    remedy = f"restore it from the plugin's copy at {ours}"
    if not path.is_file():
        f.problems.append(f"{PR_CONVENTIONS} is missing; {remedy}")
    elif path.read_bytes() != ours.read_bytes():
        f.problems.append(f"{PR_CONVENTIONS} differs from the plugin's copy; {remedy}")
    problems, unread = secret_scan_findings(root)
    f.problems += problems
    f.unread += unread
    return f.result("C-WORKFLOWS")


def _ruleset(id: str, name: str, data_file: str, tier: list[str], banned: str, banned_why: str, gh: GitHub,
             listed: Any, listed_why: str | None, private: bool | None, *, other: str,
             unreadable: str | None) -> Result:
    result = _ruleset_result(id, name, data_file, tier, banned, banned_why, gh, listed, listed_why, private, other)
    if unreadable and result.status is not Status.FAIL:
        why = f"the tier line is not known, so the required checks were not compared: {unreadable}"
        return Result(id, Status.UNVERIFIED, "; ".join(filter(None, [result.detail, why])))
    return result


def _ruleset_result(id: str, name: str, data_file: str, tier: list[str], banned: str, banned_why: str, gh: GitHub,
                    listed: Any, listed_why: str | None, private: bool | None, other: str) -> Result:
    f = Findings()
    if listed_why:
        f.unread.append(listed_why)
        return f.result(id)
    named = [r for r in listed if isinstance(r, dict) and r.get("name") == name]
    if not named:
        if any(isinstance(r, dict) and r.get("name") == other for r in listed):     # then GitHub offers rulesets here
            f.problems.append(f'no ruleset "{name}", though "{other}" exists; {_create(data_file)}')
        elif private is False:
            f.problems.append(f'no ruleset "{name}"; {_create(data_file)}')
        else:      # a private repository may not be offered rulesets; or its privacy could not be read
            f.unread.append(f'no ruleset "{name}"; ask the owner whether GitHub offers rulesets to this private '
                            "repository")
        return f.result(id)
    ruleset_id = min(named, key=lambda r: r["id"])["id"]
    stored, why = read(gh, f"rulesets/{ruleset_id}", f'ruleset "{name}"')
    if why:
        f.unread.append(why)
    else:
        if "bypass_actors" not in stored:
            f.unread.append(_BYPASS_HIDDEN)
        gaps = _ruleset_gaps(_data(data_file), stored, tier, banned, banned_why)
        absent = [g[len(_NO_CHECK):] for g in gaps if g.startswith(_NO_CHECK)]
        f.problems += gaps
        if absent:
            f.problems.append(f'add {", ".join(absent)} to the required status checks of the ruleset "{name}": it '
                              f"must require every check the {'release' if name == MAIN else 'task'} tier line in "
                              "AGENTS.md names")
        if len(gaps) > len(absent):
            f.problems.append(_fix_ruleset(data_file))
    return f.result(id)


def _ruleset_gaps(wanted: dict, stored: dict, tier: list[str], banned: str, banned_why: str) -> list[str]:
    """What `stored` lacks of `wanted`. The approval count may be any number, the required checks must include
    the tier's, and a rule `wanted` lacks is a difference only if it is `banned`."""
    gaps = [g for key, value in wanted.items() if key != "rules" and not (key == "bypass_actors" and key not in stored)
            for g in _differences(value, stored.get(key, _ABSENT), key)]
    stored_rules: dict[str, dict] = {}
    for rule in stored.get("rules") or []:
        if isinstance(rule, dict):
            stored_rules.setdefault(rule.get("type"), rule.get("parameters") or {})
    for rule in wanted["rules"]:
        kind, found = rule["type"], stored_rules.get(rule["type"])
        if found is None:
            gaps.append(f'no "{kind}" rule')
            continue
        for key, value in (rule.get("parameters") or {}).items():
            if (kind, key) not in {("pull_request", "required_approving_review_count"),
                                   ("required_status_checks", "required_status_checks")}:
                gaps += _differences(value, found.get(key, _ABSENT), f'the {kind} rule\'s {key}')
        if kind == "required_status_checks":
            have = {c.get("context") for c in found.get("required_status_checks") or [] if isinstance(c, dict)}
            needed = [c["context"] for c in rule["parameters"]["required_status_checks"]]
            gaps += [f'{_NO_CHECK}"{n}"'
                     for n in dict.fromkeys(needed + tier) if n not in have]
    if banned in stored_rules:
        gaps.append(banned_why)
    return gaps


def _differences(wanted: Any, found: Any, label: str) -> list[str]:
    """Where `found` differs from `wanted`. Lists of plain strings are compared as sets, as the first-session
    tool compares them; fields only `found` has are not a difference."""
    if found is _ABSENT:
        return [f"{label} is missing"]
    if isinstance(wanted, dict):
        if not isinstance(found, dict):
            return [f"{label} is {json.dumps(found)}, expected an object"]
        return [g for k, v in wanted.items() for g in _differences(v, found.get(k, _ABSENT), f"{label}.{k}")]
    if isinstance(wanted, list) and all(isinstance(x, str) for x in wanted):
        same = isinstance(found, list) and all(isinstance(x, str) for x in found) and set(wanted) == set(found)
    else:
        same = wanted == found
    return [] if same else [f"{label} is {json.dumps(found)}, expected {json.dumps(wanted)}"]


def _merge_settings(repo: Any, why: str | None) -> Result:
    f = Findings()
    if why:
        f.unread.append(why)
        return f.result("C-MERGE-SETTINGS")
    unread = []
    for key, value in _data("merge-settings.json").items():
        if repo.get(key) is None:
            unread.append(key)
        elif repo[key] != value:
            f.problems.append(f"{key} is {json.dumps(repo[key])}, expected {json.dumps(value)}")
    if unread:
        f.unread.append(f"could not read {', '.join(unread)}: GitHub does not return them to this credential; "
                        "the owner or an admin can check them in Settings, General, Pull Requests")
    return f.result("C-MERGE-SETTINGS")
