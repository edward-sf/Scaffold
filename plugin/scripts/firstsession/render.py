"""Rendering: `docs/ROADMAP.md` from the manifest and lock, and the project files from the plugin's `templates/`.

DERIVED files are always overwritten. LIFECYCLE files are the plugin's: always written from `templates/lifecycle/`.
BASELINE files are the project's: written only where the working tree has none, as the session's branch found
them or, where that start had none, from `templates/baseline/`.
INSTALL_ONCE files are written only when they do not exist yet, or are still what the session's branch started
from, because the agent completes their marked sections in place.
"""

from __future__ import annotations

import json
import re

from firstsession.desired import MILESTONE_TITLE
from firstsession.git import Git, GitError, unreadable_reason
from firstsession.manifest import Manifest
from firstsession.paths import Paths
from firstsession.state import Lock, RepoIdentity, load_unavailable

DERIVED = {                                   # always overwritten
    "docs/ROADMAP.md": None,                  # produced by roadmap()
    ".github/CODEOWNERS": "CODEOWNERS",
    ".github/ISSUE_TEMPLATE/config.yml": "ISSUE_TEMPLATE/config.yml",
    ".github/ISSUE_TEMPLATE/bug_report.yml": "ISSUE_TEMPLATE/bug_report.yml"}
INSTALL_ONCE = {                              # written where missing, or still the file the branch started from
    "CONTRIBUTING.md": "CONTRIBUTING.md", "SECURITY.md": "SECURITY.md",
    ".github/PULL_REQUEST_TEMPLATE.md": "PULL_REQUEST_TEMPLATE.md"}

LIFECYCLE = (".github/workflows/pr-conventions.yml",)
HYGIENE = (".editorconfig", ".gitattributes", ".gitignore")
BASELINE = (".github/workflows/secret-scan.yml", ".github/workflows/codeql.yml", ".github/dependabot.yml",
            ".github/ISSUE_TEMPLATE/feature_request.yml", *HYGIENE)

_TOKEN = re.compile(r"\{\{(.*?)\}\}")


class TemplateError(Exception):
    """A template holds a token that `fill` does not know."""


def _chart_text(text: str) -> str:
    """Text for a quoted Mermaid label: `#` and `"` become entity codes, which Mermaid shows as the characters."""
    return text.replace("#", "#35;").replace('"', "#quot;")


def roadmap(m: Manifest, repo: RepoIdentity, lock: Lock) -> str:
    """`docs/ROADMAP.md`. Issue and milestone references appear only where the lock has a number."""
    ga, url, phases = MILESTONE_TITLE, repo.html_url, m.phases

    def number(key: str) -> int | None:
        ref = lock.issues.get(key)
        return None if ref is None else ref.number

    def link(n: int) -> str:
        return f"[#{n}]({url}/issues/{n})"

    milestone = f"**`{ga}` GitHub Milestone**"
    if lock.milestone is not None:
        milestone = f"[{milestone}]({url}/milestone/{lock.milestone})"
    out = [f"# `{m.project.name}` — Roadmap to `{ga}`", "",
           f"All work toward General Availability is tracked under the single {milestone}, organized into "
           f"**{len(phases)} vertical phases** (`{phases[0].version}` → `{phases[-1].version}`) "
           "using GitHub Parent Issues (`epic`) and native Sub-Issues.", "",
           "Each phase ships runnable, tested, documented software rather than disconnected horizontal layers.", "",
           "```mermaid", "flowchart LR"]
    nodes = []
    for i, p in enumerate(phases, 1):
        n = number(p.version)
        label = p.version if n is None else f"{p.version} (#{n})"
        nodes.append(f'M{i}["{label}\\n{_chart_text(p.name)}"]')
    out.append(f"    {nodes[0]} --> {nodes[1]}")
    out += [f"    M{i} --> {node}" for i, node in enumerate(nodes[2:], 2)]
    out += ["```", ""]
    for i, p in enumerate(phases, 1):
        n = number(p.version)
        heading = f"## Phase {i} — `{p.version}`: {p.name}"
        if n is not None:
            heading += f" ({link(n)})"
        out += ["---", "", heading, "", f"**Goal:** {p.goal}", "", "### Sub-Issues"]
        for issue in p.issues:
            n = number(issue.key)
            out.append(f"- {issue.title}" if n is None else f"- {link(n)} — {issue.title}")
        out += ["", "### Exit Criteria", *(f"- {c}" for c in p.exit_criteria), ""]
        if i == len(phases):
            out += [f"### `{ga}` GA Release Checklist", *(f"- [ ] {c}" for c in m.release_checklist), ""]
    out += ["---", "", f"## Post-`{ga}` Horizons (Future)", *(f"- {h}" for h in m.horizons)]
    return "\n".join(out) + "\n"


def fill(template_text: str, m: Manifest, repo: RepoIdentity) -> str:
    """Replace `{{owner}}`, `{{repo}}`, `{{name}}`, `{{maintainer}}` and `{{areas}}`; raise TemplateError on any other
    token."""
    values = {"owner": repo.owner, "repo": repo.name, "name": m.project.name,
              "maintainer": m.project.maintainer,
              "areas": "\n".join("        - " + json.dumps(f"{a.name}: {a.description}", ensure_ascii=False)
                                 for a in m.areas)}

    def replace(match: re.Match) -> str:
        if match.group(1) not in values:
            raise TemplateError(f"unknown template token {match.group(0)}")
        return values[match.group(1)]

    return _TOKEN.sub(replace, template_text)


def _equals_start(paths: Paths, rel: str, default_branch: str) -> bool:
    """True if the working tree's `rel` is byte for byte the file the session's branch started from. Raises GitError
    where what the branch started from cannot be read."""
    held = Git(paths.root).start_file(default_branch, rel)
    return held is not None and (paths.root / rel).read_bytes() == held


def _baseline_bytes(paths: Paths, rel: str, default_branch: str) -> bytes:
    """A missing baseline file as the session's branch found it, where the commit the branch started from had it;
    otherwise the plugin's copy. Raises GitError where what the branch started from cannot be read."""
    found = Git(paths.root).start_file(default_branch, rel)
    return found if found is not None else (paths.templates / "baseline" / rel).read_bytes()


def render_all(m: Manifest, repo: RepoIdentity, lock: Lock, paths: Paths, notes: list[str] | None = None,
               replaced: list[str] | None = None) -> list[str]:
    """Write every DERIVED and LIFECYCLE file, each BASELINE file the working tree lacks (not `codeql.yml` where
    code scanning is recorded as not available), and each INSTALL_ONCE file that is missing or still equals the
    file at the commit the session's branch started from; return the destinations written, in that order. A
    baseline file is not written where what the branch started from cannot be read, and where it cannot be read,
    `render` cannot tell which files it replaces were the repository's own: `notes` then gets the reason, once, with
    that. `replaced` gets each destination whose text was the repository's own, the file the session's branch
    started from, and is now replaced with other text."""
    unavailable = load_unavailable(paths)
    unreadable: list[str] = []                # why the branch's start could not be read, once

    def equals_start(rel: str) -> bool:
        """`_equals_start`, where a start that cannot be read counts as no match, and the reason is kept."""
        try:
            return _equals_start(paths, rel, repo.default_branch)
        except GitError as e:
            if not unreadable:
                unreadable.append(unreadable_reason(e, repo.default_branch, "render"))
            return False

    pending: list[tuple[str, str | bytes]] = []
    for dest, template in [*DERIVED.items(), *((d, None) for d in LIFECYCLE), *INSTALL_ONCE.items()]:
        target = paths.root / dest
        if dest in INSTALL_ONCE and target.exists() and not equals_start(dest):
            continue
        if dest in LIFECYCLE:
            text: str | bytes = (paths.templates / "lifecycle" / dest).read_bytes()
        elif template is None:
            text = roadmap(m, repo, lock)
        else:
            text = fill((paths.templates / template).read_text(encoding="utf-8"), m, repo)
        pending.append((dest, text))
    for dest in BASELINE:
        if (paths.root / dest).exists() or (dest.endswith("codeql.yml") and "F-CODEQL" in unavailable):
            continue
        try:
            pending.append((dest, _baseline_bytes(paths, dest, repo.default_branch)))
        except GitError as e:
            if not unreadable:
                unreadable.append(unreadable_reason(e, repo.default_branch, "render"))
    for dest, text in pending:
        target = paths.root / dest
        new = text if isinstance(text, bytes) else text.encode("utf-8")
        if (replaced is not None and target.is_file() and target.read_bytes() != new
                and equals_start(dest)):
            replaced.append(dest)
        target.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(text, bytes):
            target.write_bytes(text)
        else:
            target.write_text(text, encoding="utf-8")
    if unreadable and notes is not None:
        notes.append(f"{unreadable[0]}; render cannot tell which of the files it replaces were the repository's own, "
                     "so it names none with Replaced:")
    return [dest for dest, _ in pending]
