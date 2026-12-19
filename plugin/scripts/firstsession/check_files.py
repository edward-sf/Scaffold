"""The readiness check of the file deliverables: one Result per F- item of DELIVERABLES.

An item whose file holds a marker fails with "has unwritten sections", whatever else holds. Items that need the
roadmap manifest fail with NO_MANIFEST while there is no valid one. Status and Result are defined here.
"""

from __future__ import annotations

import re
import shlex
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum

from firstsession.deliverables import DELIVERABLES
from firstsession.desired import REQUIRED_CHECKS
from firstsession.git import Git, GitError, unreadable_reason
from firstsession.manifest import Manifest
from firstsession.markers import find_markers, fixed_chunks, strip_banner
from firstsession.paths import Paths
from firstsession.render import DERIVED, HYGIENE, INSTALL_ONCE, fill
from firstsession.render import roadmap as rendered_roadmap
from firstsession.sections import REQUIRED, missing_sections
from firstsession.state import Lock, RepoIdentity
from scaffoldcore import agentsmd
from scaffoldcore.workflows import secret_scan_findings


def tier_names(body: str, tier: str) -> list[str] | None:
    """The checks AGENTS.md's one `tier` line names ("task" or "release"); None if there is not exactly one,
    well-formed line outside fenced code."""
    return agentsmd.read_tier(body, tier)[0]


class Status(Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    NOT_AVAILABLE = "NOT AVAILABLE"
    UNVERIFIED = "UNVERIFIED"
    CONFIRMED = "CONFIRMED BY OWNER"


@dataclass(frozen=True)
class Result:
    id: str
    status: Status
    detail: str


_UNWRITTEN = "has unwritten sections"
NO_MANIFEST = "the roadmap manifest is missing or invalid; run scaffold-first-session plan to see why"
_RENDER = "run: scaffold-first-session render"
_WORKFLOWS = ("pr-conventions.yml", "secret-scan.yml", "codeql.yml")
_AGENT_POINTERS = ("docs/PRODUCT.md", "docs/ROADMAP.md", "docs/adr/", "CONTRIBUTING.md", "SECURITY.md")
_CONVENTIONS_VERSION = 2
_CONVENTIONS_LINE = f"Workflow conventions: Scaffold {_CONVENTIONS_VERSION}"
_ADR_HEADER = ("Status", "Date", "Decision")
_LINK = re.compile(r"https?://")
_HEADING_LINE = re.compile(r" {0,3}#{1,6}(?:[ \t]|$)")

_FILES = {   # the files each item reads, passed to its check; F-ADR's are found by glob
    "F-README": ("README.md",), "F-LICENSE": ("LICENSE",), "F-PRODUCT": ("docs/PRODUCT.md",),
    "F-ROADMAP": ("docs/ROADMAP.md",), "F-AGENTS": ("AGENTS.md",), "F-CLAUDE": ("CLAUDE.md",),
    "F-COPILOT": (".github/copilot-instructions.md",), "F-CONTRIBUTING": ("CONTRIBUTING.md",),
    "F-SECURITY": ("SECURITY.md",), "F-CODEOWNERS": (".github/CODEOWNERS",),
    "F-ISSUE-TEMPLATES": (".github/ISSUE_TEMPLATE/config.yml", ".github/ISSUE_TEMPLATE/bug_report.yml",
                          ".github/ISSUE_TEMPLATE/feature_request.yml"),
    "F-PR-TEMPLATE": (".github/PULL_REQUEST_TEMPLATE.md",),
    "F-PR-CONVENTIONS": (".github/workflows/pr-conventions.yml",),
    "F-SECRET-SCAN": (".github/workflows/secret-scan.yml",),
    "F-CODEQL": (".github/workflows/codeql.yml",), "F-DEPENDABOT": (".github/dependabot.yml",),
    "F-HYGIENE": HYGIENE, "F-MARKERS": (), "F-PATHS": ()}

_Verdict = tuple[Status, str]


def check_files(paths: Paths, m: Manifest | None, repo: RepoIdentity, lock: Lock,
                unavailable: dict[str, str], tracked: list[str]) -> list[Result]:
    """One Result per F- item, in registry order. `tracked` lists the repository's tracked paths."""
    c = _Checker(paths, m, repo, lock, unavailable, tracked)
    checks = {"F-README": c.readme, "F-LICENSE": c.license, "F-PRODUCT": c.product, "F-ADR": c.adr,
              "F-ROADMAP": c.roadmap, "F-AGENTS": c.agents, "F-CLAUDE": c.claude, "F-COPILOT": c.copilot,
              "F-CONTRIBUTING": c.fixed_text, "F-SECURITY": c.fixed_text, "F-CODEOWNERS": c.rendered,
              "F-ISSUE-TEMPLATES": c.issue_templates, "F-PR-TEMPLATE": c.fixed_text,
              "F-PR-CONVENTIONS": c.lifecycle, "F-SECRET-SCAN": c.secret_scan, "F-CODEQL": c.codeql,
              "F-DEPENDABOT": c.baseline, "F-HYGIENE": c.hygiene, "F-MARKERS": c.markers,
              "F-PATHS": c.allowed_paths}
    results = []
    for d in DELIVERABLES:
        if d.group != "files":
            continue
        files = c.adr_files() if d.id == "F-ADR" else _FILES[d.id]
        if any(find_markers(text) for text in map(c.text, files) if text is not None):
            results.append(Result(d.id, Status.FAIL, _UNWRITTEN))
        else:
            results.append(Result(d.id, *checks[d.id](*files)))
    return results


def _verdict(problems: list[str], unread: Sequence[str] = ()) -> _Verdict:
    """FAIL if anything was found wrong, otherwise UNVERIFIED if anything could not be read, otherwise PASS."""
    if problems:
        return Status.FAIL, "; ".join([*problems, *unread])
    return (Status.UNVERIFIED, "; ".join(unread)) if unread else (Status.PASS, "")


def _lost_lines(base: bytes, text: bytes) -> bool:
    """True if some line of `base` is not in `text`, in the order `base` has them."""
    kept = iter(text.decode("utf-8", errors="replace").splitlines())
    return not all(any(line == other for other in kept) for line in base.decode("utf-8", errors="replace").splitlines())


def _has_text(gap: str) -> bool:
    """True if `gap` has a non-blank line that is not a heading."""
    return any(line.strip() and not _HEADING_LINE.match(line) for line in gap.splitlines())


def _place(before: str) -> str:
    """Where a gap is: under the last heading of the fixed text before it."""
    lines = before.splitlines()
    heading = next((line.strip() for line in reversed(lines) if _HEADING_LINE.match(line)), None)
    if heading:
        return f'under "{heading}"'
    return f'after "{lines[-1].strip()}"' if lines else "at the top"


def _allowed(path: str) -> bool:
    if "/" not in path:
        return path.endswith(".md") or path == "LICENSE" or path.startswith("LICENSE.") or path in HYGIENE
    if path.startswith(".github/workflows/"):
        return path.removeprefix(".github/workflows/") in _WORKFLOWS
    return path.startswith(("docs/", "scaffold/", ".github/"))


class _Checker:
    """The checks, one method per item, each returning (status, detail). Paths are relative to the root."""

    def __init__(self, paths: Paths, m: Manifest | None, repo: RepoIdentity, lock: Lock,
                 unavailable: dict[str, str], tracked: list[str]):
        self.p, self.m, self.repo, self.lock = paths, m, repo, lock
        self.unavailable, self.tracked = unavailable, tracked
        self.git, self.branch = Git(paths.root), repo.default_branch

    # -- reading -------------------------------------------------------------

    def text(self, rel: str) -> str | None:
        """The file's text with line endings normalised to \\n, or None if there is no such file."""
        path = self.p.root / rel
        return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else None

    def adr_files(self) -> tuple[str, ...]:
        return tuple(sorted(f"docs/adr/{f.name}" for f in (self.p.root / "docs/adr").glob("0001-*.md") if f.is_file()))

    # -- shared rules --------------------------------------------------------

    def missing(self, rel: str, text: str | None, document: str) -> list[str]:
        if text is None:
            return [f"{rel} is missing"]
        absent = missing_sections(text, REQUIRED[document])
        return [f"no section: {', '.join(absent)}"] if absent else []

    def not_rendered(self, rel: str) -> list[str]:
        expected = fill((self.p.templates / DERIVED[rel]).read_text(encoding="utf-8"), self.m, self.repo)
        text = self.text(rel)
        if text is None:
            return [f"{rel} is missing"]
        return [] if text == expected else [f"{rel} is not what the tool renders; {_RENDER}"]

    def unread_branch(self, error: GitError) -> str:
        return unreadable_reason(error, self.branch, "check")

    def plugin_copy(self, folder: str, rel: str) -> bytes:
        return (self.p.templates / folder / rel).read_bytes()

    def differs_from_lifecycle(self, rel: str) -> list[str]:
        """A lifecycle file is the plugin's: it must equal the plugin's copy."""
        path = self.p.root / rel
        if not path.is_file():
            return [f"{rel} is missing; run render"]
        if path.read_bytes() != self.plugin_copy("lifecycle", rel):
            return [f"{rel} differs from the plugin's copy; run render"]
        return []

    def differs_from_baseline(self, rel: str) -> list[str]:
        """A baseline file is the project's. Where the branch found it, the file must still be that one; otherwise it
        must be the plugin's copy, which `render` installs. Raises GitError where the default branch cannot be read, and
        NoSharedHistory where this branch shares no history with it."""
        path = self.p.root / rel
        held = self.git.start_file(self.branch, rel)
        if held is not None:
            if not path.is_file() or path.read_bytes() != held:
                return [f"{rel} was changed on this branch; remove it and run render again"]
            return []
        if not path.is_file():
            return [f"{rel} is missing; run render"]
        if path.read_bytes() != self.plugin_copy("baseline", rel):
            return [f"{rel} differs from the plugin's copy; remove it and run render again"]
        return []

    def baseline_verdict(self, rel: str, *more: str, unread: Sequence[str] = ()) -> _Verdict:
        """The verdict of a baseline file, with the problems `more` and the unread things `unread` already found."""
        try:
            return _verdict([*more, *self.differs_from_baseline(rel)], list(unread))
        except GitError as e:
            return _verdict(list(more), [self.unread_branch(e), *unread])

    # -- the items -----------------------------------------------------------

    def readme(self, rel: str) -> _Verdict:
        return _verdict(self.missing(rel, self.text(rel), "readme"))

    def license(self, rel: str) -> _Verdict:
        text = self.text(rel)
        if (text is not None and text.strip()) or (self.m is not None and self.m.project.license == "proprietary"):
            return _verdict([])
        return _verdict([f"{rel} is missing or empty"])

    def product(self, rel: str) -> _Verdict:
        return _verdict(self.missing(rel, self.text(rel), "product"))

    def adr(self, *rels: str) -> _Verdict:
        if len(rels) != 1:
            return _verdict([f"expected exactly one docs/adr/0001-*.md, found {len(rels)}"])
        text = self.text(rels[0])
        lines = text.splitlines()
        problems = [f'no "{word}:" line in the first 20 lines' for word in _ADR_HEADER
                    if not any(re.search(rf"\b{word}\b.*:", line) for line in lines[:20])]
        problems += self.missing(rels[0], text, "adr")
        rows = sum(1 for line in lines if line.lstrip().startswith("|") and _LINK.search(line))
        if rows < 3:
            problems.append(f"{rows} table rows link to a source; at least 3 are needed")
        return _verdict(problems)

    def roadmap(self, rel: str) -> _Verdict:
        if self.m is None:
            return _verdict([NO_MANIFEST])
        keys = [key for phase in self.m.phases for key in (phase.version, *(i.key for i in phase.issues))]
        absent = (["milestone"] if self.lock.milestone is None else []) + [k for k in keys if k not in self.lock.issues]
        problems = [f"not created yet: {', '.join(absent)}"] if absent else []
        text = self.text(rel)
        if text is None:
            problems.append(f"{rel} is missing")
        elif text != rendered_roadmap(self.m, self.repo, self.lock):
            problems.append(f"{rel} is not what the tool renders; {_RENDER}")
        return _verdict(problems)

    def agents(self, rel: str) -> _Verdict:
        text = self.text(rel)
        if text is None:
            return _verdict([f"{rel} is missing"])
        body = strip_banner(text)
        problems = self.missing(rel, body, "agents")
        absent = [pointer for pointer in _AGENT_POINTERS if pointer not in body]
        if absent:
            problems.append(f"does not mention: {', '.join(absent)}")
        return _verdict(problems + self.conventions(body))

    @staticmethod
    def conventions(body: str) -> list[str]:
        """What the guide lacks of the workflow conventions line and the two tier lines, outside fenced code."""
        versions = agentsmd.version_lines(body)
        if len(versions) > 1:
            problems = [f'{len(versions)} lines of the form "Workflow conventions: Scaffold <N>" '
                        f"({', '.join(f'Scaffold {n}' for n in versions)}); keep exactly one"]
        elif versions != [_CONVENTIONS_VERSION]:
            problems = [f'no line "{_CONVENTIONS_LINE}"']
        else:
            problems = []
        for tier in ("task", "release"):
            names, problem = agentsmd.read_tier(body, tier)
            if problem:
                problems.append(problem)
            else:
                problems += [f"the {tier} tier does not name `{job}`" for job in REQUIRED_CHECKS if job not in names]
        return problems

    def claude(self, rel: str) -> _Verdict:
        text = self.text(rel)
        if text is None:
            return _verdict([f"{rel} is missing"])
        return _verdict([] if "@AGENTS.md" in text.splitlines() else ["no line that is exactly @AGENTS.md"])

    def copilot(self, rel: str) -> _Verdict:
        text = self.text(rel)
        if text is None:
            return _verdict([f"{rel} is missing"])
        problems = [] if "AGENTS.md" in text else ["does not mention AGENTS.md"]
        if sum(1 for line in text.splitlines() if line.strip()) < 3:
            problems.append("fewer than three non-blank lines")
        return _verdict(problems)

    def fixed_text(self, rel: str) -> _Verdict:
        """The template's fixed chunks appear in its order, and each place it has a write line holds written text."""
        if self.m is None:
            return _verdict([NO_MANIFEST])
        text = self.text(rel)
        if text is None:
            return _verdict([f"{rel} is missing"])
        template = fill((self.p.templates / INSTALL_ONCE[rel]).read_text(encoding="utf-8"), self.m, self.repo)
        chunks = fixed_chunks(template)
        spans: list[tuple[int, int]] = []           # where each chunk is in the file
        for chunk in chunks:
            start = text.find(chunk, spans[-1][1] if spans else 0)
            if start < 0:
                lines = chunk.splitlines()
                line = next((line for line in lines if line.strip() and line not in text), lines[0])
                return _verdict([f'the template\'s fixed text was changed or moved at "{line}"'])
            spans.append((start, start + len(chunk)))
        # (start, end, the fixed text before it) of each place where the template has a write line
        gaps = [(spans[k - 1][1], spans[k][0], "\n".join(chunks[:k])) for k in range(1, len(chunks))]
        if not chunks or not template.lstrip().startswith(chunks[0]):
            gaps.insert(0, (0, spans[0][0] if spans else len(text), ""))
        if chunks and not template.rstrip().endswith(chunks[-1]):
            gaps.append((spans[-1][1], len(text), "\n".join(chunks)))
        return _verdict([f"{rel}: nothing written {_place(before)}"
                         for start, end, before in gaps if not _has_text(text[start:end])])

    def rendered(self, rel: str) -> _Verdict:
        return _verdict([NO_MANIFEST] if self.m is None else self.not_rendered(rel))

    def issue_templates(self, config: str, bug_report: str, feature_request: str) -> _Verdict:
        if self.m is None:
            return _verdict([NO_MANIFEST])
        return self.baseline_verdict(feature_request, *self.not_rendered(config), *self.not_rendered(bug_report))

    def lifecycle(self, rel: str) -> _Verdict:
        return _verdict(self.differs_from_lifecycle(rel))

    def baseline(self, rel: str) -> _Verdict:
        return self.baseline_verdict(rel)

    def secret_scan(self, rel: str) -> _Verdict:
        """The baseline rule, and the workflows define a job named `Secret scan` that runs on release pull requests."""
        problems, unread = secret_scan_findings(self.p.root)
        return self.baseline_verdict(rel, *problems, unread=unread)

    def codeql(self, rel: str) -> _Verdict:
        if "F-CODEQL" not in self.unavailable:
            return self.baseline_verdict(rel)
        if (self.p.root / rel).exists():
            return _verdict(["remove it, code scanning cannot run here"])
        return Status.NOT_AVAILABLE, self.unavailable["F-CODEQL"]

    def hygiene(self, *rels: str) -> _Verdict:
        absent = [rel for rel in rels if not (self.p.root / rel).is_file()]
        if absent:
            return _verdict([f"missing: {', '.join(absent)}"])
        lost, unread = [], []
        for rel in rels:
            try:
                base = self.git.start_file(self.branch, rel)
            except GitError as e:
                unread = [self.unread_branch(e)]
                continue
            of = "where this branch started"
            if base is None:
                base, of = self.plugin_copy("baseline", rel), "in the plugin's copy"
            if _lost_lines(base, (self.p.root / rel).read_bytes()):
                lost.append(f"{rel} lost lines it had {of}")
        return _verdict(lost, unread)

    def markers(self) -> _Verdict:
        found = []
        for rel in self.tracked:
            text = None if rel.startswith("scaffold/session/") else self.text(rel)
            if text is not None:
                found += [f"{rel}:{n}" for n, _ in find_markers(text)]
        return _verdict([f"unwritten sections at {', '.join(found)}"] if found else [])

    def allowed_paths(self) -> _Verdict:
        """Only what the session's branch added is judged: a path tracked where the branch started is the project's
        own. A workflow the project already had is the one exception: the session does not edit or remove it, so it
        must be as it was where the branch started. The three workflows the plugin owns are judged by their own
        items."""
        outside = [path for path in self.tracked if not _allowed(path)]
        try:
            start = self.git.start_commit(self.branch)
            held = self.git.start_paths(self.branch)
        except GitError as e:
            return _verdict([], [self.unread_branch(e)])
        problems = []
        added = [path for path in outside if path not in held]
        if added:
            problems.append(f"outside the allowed paths: {', '.join(added)}")
        own = sorted(path for path in held if path.startswith(".github/workflows/")
                     and path.removeprefix(".github/workflows/") not in _WORKFLOWS)
        changed = [path for path in own if not self._same_as_start(path, start)]
        if changed:
            problems.append(f"{', '.join(changed)} {'was' if len(changed) == 1 else 'were'} in the project where this "
                            f"branch started and {'is' if len(changed) == 1 else 'are'} not as it was there; a session "
                            f"does not change the project's own workflows; restore {'it' if len(changed) == 1 else 'them'}"
                            f" with: git checkout {start} -- {' '.join(shlex.quote(path) for path in changed)}")
        return _verdict(problems)

    def _same_as_start(self, rel: str, start: str) -> bool:
        """True if the working tree's `rel` is byte for byte the file at the commit `start`."""
        path = self.p.root / rel
        return path.is_file() and path.read_bytes() == self.git.file_at(start, rel)
