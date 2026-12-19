"""Build the scratch repository the leg scenarios' agents stand in.

Run with: python3 -B build_repo.py   (from anywhere; writes ./repo beside this file, replacing it)

The repository is Lendwell, the test fixture's product, as it stands during the leg for v0.3.0: v0.1.0 and
v0.2.0 published, conventions version 2. CONTRIBUTING.md, SECURITY.md, the pull request template, CODEOWNERS
and docs/ROADMAP.md are rendered by the first-session tool's own `fill` and `roadmap` from the fixture
manifest, extended with the phases v0.2.0 to v0.4.0. Each scaffold:write marker is replaced with the text a
first session would have written there. AGENTS.md is the conventions-2 example of plugin/specs/agents.md,
brought to the state after v0.2.0 (verification commands and tiers named). The other documents are the test
fixture's.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

TEMPLATE = Path("/home/user/Scaffold")
sys.path.insert(0, str(TEMPLATE / "plugin/scripts"))

from firstsession.manifest import load                    # noqa: E402
from firstsession.render import fill, roadmap             # noqa: E402
from firstsession.state import IssueRef, Lock, RepoIdentity  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "repo"
FIX = TEMPLATE / "dev/tests/fixtures"
REPO = RepoIdentity("octo", "lendwell", False, "main")

EXTRA_AREA = '''
[[areas]]
name = "notifications"
description = "Email to members and coordinators"
'''

EXTRA_PHASES = '''
[[phases]]
version = "v0.2.0"
name = "Returns"
goal = "A volunteer checks a tool back in and a coordinator sees what is overdue."
areas = ["booking", "notifications", "devops"]
exit_criteria = ["A returned tool is available again at once."]

[[phases.issues]]
key = "check-in"
title = "Check a tool back in"
areas = ["booking"]
scope = "A volunteer records a return and the tool's condition."
acceptance = ["A returned tool can be reserved again."]

[[phases.issues]]
key = "overdue"
title = "List overdue loans for coordinators"
areas = ["booking", "notifications"]
scope = "Coordinators see overdue loans with the member's contact details, and members get a reminder email."
acceptance = ["A loan past its end date appears in the list."]

[[phases.issues]]
key = "prepare-v0-2-0"
title = "Prepare v0.2.0"
areas = ["devops"]
scope = "Set the version and the README's status for v0.2.0."
acceptance = ["The version reads 0.2.0 wherever the project states it."]

[[phases]]
version = "v0.3.0"
name = "Waitlists"
goal = "A member can queue for a booked tool and hears when it is free."
areas = ["booking", "notifications", "devops"]
exit_criteria = ["The next member in the queue is told within a minute of a return."]

[[phases.issues]]
key = "join-waitlist"
title = "Join a waitlist for a booked tool"
areas = ["booking"]
scope = "A member queues for a tool that is booked for the dates they want."
acceptance = ["A member joins the queue once per tool."]

[[phases.issues]]
key = "leave-waitlist"
title = "Leave a waitlist"
areas = ["booking"]
scope = "A member leaves a queue they joined."
acceptance = ["The members behind them move up one place."]

[[phases.issues]]
key = "notify-next"
title = "Notify the next member when a tool is returned"
areas = ["notifications"]
scope = "When a queued tool is checked in, the first member in its queue is emailed."
acceptance = ["Exactly one member is emailed per return."]

[[phases.issues]]
key = "reorder-waitlist"
title = "Coordinators reorder a waitlist"
areas = ["booking"]
scope = "A coordinator moves a member up or down a queue."
acceptance = ["No member is lost or duplicated by a reorder."]

[[phases.issues]]
key = "notify-prefs"
title = "Members choose how they are notified"
areas = ["notifications"]
scope = "A member chooses email or no message for waitlist news."
acceptance = ["A member who chose no message gets none."]

[[phases.issues]]
key = "waitlist-count"
title = "Show waitlist length in the catalogue"
areas = ["booking"]
scope = "The catalogue shows how many members are queued for each tool."
acceptance = ["The count matches the queue."]

[[phases.issues]]
key = "export-waitlist"
title = "Export a waitlist as CSV"
areas = ["booking"]
scope = "A coordinator downloads a tool's queue as CSV."
acceptance = ["The file lists the queue in order."]

[[phases.issues]]
key = "queue-place"
title = "Show a member their place in the queue"
areas = ["booking"]
scope = "A member sees their place in each queue they joined."
acceptance = ["The place shown matches the queue."]

[[phases.issues]]
key = "prepare-v0-3-0"
title = "Prepare v0.3.0"
areas = ["devops"]
scope = "Set the version and the README's status for v0.3.0."
acceptance = ["The version reads 0.3.0 wherever the project states it."]

[[phases]]
version = "v0.4.0"
name = "Members"
goal = "Members manage their own details and coordinators invite volunteers."
areas = ["booking", "devops"]
exit_criteria = ["A member updates their phone number without a volunteer's help."]

[[phases.issues]]
key = "profile"
title = "Members edit their own contact details"
areas = ["booking"]
scope = "A member edits their phone number and address."
acceptance = ["The new details show to the member's library at once."]

[[phases.issues]]
key = "invites"
title = "Coordinators invite volunteers"
areas = ["booking"]
scope = "A coordinator invites a volunteer by email."
acceptance = ["An invitation link works once."]

[[phases.issues]]
key = "prepare-v0-4-0"
title = "Prepare v0.4.0"
areas = ["devops"]
scope = "Set the version and the README's status for v0.4.0."
acceptance = ["The version reads 0.4.0 wherever the project states it."]
'''

# Text a first session writes in place of each scaffold:write marker.
WRITTEN = {
    "documents.md#contributing-branch-examples": """**Examples:**

- `release/v0.3.0`: the release branch of `v0.3.0`, cut from `main`; its release pull request targets `main`
- `chore/2-scaffold-repository-and-ci`: the scaffold sub-issue
- `feat/3-reserve-a-tool`: the sub-issue "Reserve a tool"
- `feat/10-join-a-waitlist`: the sub-issue "Join a waitlist for a booked tool"
- `fix/31-keep-queue-order-on-reorder`: a bug fix with its own sub-issue
- `docs/clarify-install-guide`: a documentation change with no sub-issue; its pull request closes no issue
- `chore/18-prepare-v0.3.0`: the release-preparation sub-issue "Prepare v0.3.0"

Every branch above but the release branch targets the release branch.""",
    "documents.md#contributing-title-examples": """**Examples:**

- `feat(booking): let a member join a waitlist`
- `fix(booking): keep queue order when two coordinators reorder`
- `chore(devops): prepare v0.3.0`
- `chore(devops): release v0.3.0`""",
    "documents.md#contributing-invariants": ("5. The change keeps the invariants in `AGENTS.md`: no double-booking "
                                              "(1), confirmed means durable (2), and contact details stay inside the "
                                              "library (3)."),
    "documents.md#contributing-compatibility": ("From `v1.0.0`, a reservation link or export a library relies on "
                                                "keeps working across minor releases; a change that breaks one waits "
                                                "for `v2.0.0`."),
    "documents.md#security-intro": ("Lendwell holds members' names, phone numbers and addresses for community tool "
                                    "libraries. This policy says how to report a vulnerability and which guarantees "
                                    "are in scope."),
    "documents.md#security-invariants": """1. **No double-booking.** The database's exclusion constraint rejects overlapping reservations; nothing bypasses it.
2. **Confirmed means durable.** A reservation is confirmed only after its transaction commits.
3. **Contact details stay inside the library.** Only the volunteers and coordinators of a member's own library see that member's contact details, in any page, export or email.""",
    "documents.md#pr-template-invariants": """- [ ] No double-booking: the exclusion constraint still rejects overlaps (AGENTS.md invariant 1)
- [ ] Confirmed means durable: nothing is confirmed before its transaction commits (invariant 2)
- [ ] Contact details stay inside the library (invariant 3)""",
}

AGENTS = """# Lendwell — Agent Guide

This file is the canonical guide for every coding agent working on Lendwell. Read these before a structural change:

- Product specification and data model: `docs/PRODUCT.md`
- Roadmap and issue map: `docs/ROADMAP.md`
- Stack decision: `docs/adr/0001-stack.md`
- Branch, commit and pull request conventions: `CONTRIBUTING.md`
- Security invariants: `SECURITY.md`

## 1. Architecture and Hard Boundaries

Lendwell is one Django service with server-rendered pages, backed by one PostgreSQL database.

- Only the booking service reads or writes the database.
- Do not add a job runner, a cache, a second runtime or a separate browser application without a new ADR; ADR-0001 rules each out for `v1.0.0`.

## 2. Non-Negotiable Invariants

1. **No double-booking.** The database's exclusion constraint rejects overlapping reservations; application checks may add to it but never replace it. Prevents a double-booking when two requests race.
2. **Confirmed means durable.** Tell a member a reservation is confirmed only after its transaction commits. Prevents a confirmation for a reservation that a restart loses.
3. **Contact details stay inside the library.** Every query that returns a member's contact details filters by the library of the volunteer or coordinator asking. Prevents one library seeing another's members.

## 3. Stack Discipline

- Every schema change is a new migration, committed with the code that needs it; a merged migration is never edited.
- Nothing in Lendwell is generated, so there are no generated files to protect.
- Every request has a timeout, and every database connection is released on every path, errors included.
- Before every push, run `make check`, which runs `make format-check`, `make lint`, `make test` and `make build`.

## 4. Git, Branch and Pull Request Workflow

The rules in full are in `CONTRIBUTING.md`.

- `main` is always the latest release. Only the maintainer merges into it, with a merge commit.
- Each release is built on its release branch, `release/vX.Y.Z`, cut from the head of `main`. Its release pull request targets `main`.
- Each sub-issue owns one branch, named `<type>/<issue-number>-<short-kebab-summary>`, cut from the release branch. No branch carries work for two issues.
- Each sub-issue gets one or two task pull requests into the release branch. The pull request that completes it uses `Closes #<number>`; when there are two, the earlier one uses `Refs #<number>`.
- A branch without an issue number is only for a small maintenance or documentation change with no sub-issue; its pull request closes no issue and targets the release branch like any other.
- Never push to `main` or to a release branch; every change lands through a pull request. Pull request titles follow Conventional Commits, with the types listed in `CONTRIBUTING.md`.
- Agents merge pull requests only into a release branch and only through the `scaffold` plugin: task pull requests inside a leg, and a pull request that brings `main` into an open release branch, inside that branch's leg or, after a release, on the maintainer's word. Agents never merge into `main` and never approve anything.
- Every issue and pull request carries the maintainer as assignee, its `area:` labels and the `v1.0.0` milestone; a defect also carries `bug`. A pull request takes the labels and milestone of its issue, without `epic`.
- A sub-issue closes when its task pull request merges into the release branch. An epic closes when its release pull request merges into `main`.
- Legs, audits and releases run through the `scaffold` plugin.
- Never commit secrets or a real environment file.

Required checks, by tier:

- **Task tier:** `PR Conventions`, `Secret scan`, `Lint`, `Test` and `Build`
- **Release tier:** `PR Conventions`, `Secret scan`, `Lint`, `Test`, `Build`, `Test (macOS)`, `Test (Python 3.13)`, `Dependency audit` and `End-to-end`

The task tier is required on pull requests into a release branch by the `Protect release branches` ruleset. The release tier is required on pull requests into `main` by the `Protect main` ruleset.

Workflow conventions: Scaffold 2
"""

CLAUDE = """@AGENTS.md

## Claude Code notes

- Before changing the data model, read the data model in `docs/PRODUCT.md` and invariants 1 and 2 in `AGENTS.md`.
"""

COPILOT = """Follow `AGENTS.md` at the repository root. It is the canonical guide for every coding agent in this repository.

## Quick reference

- Product specification: `docs/PRODUCT.md`; roadmap: `docs/ROADMAP.md`; stack decision: `docs/adr/0001-stack.md`.
- One Django service and one PostgreSQL database; no job runner, cache or second runtime without a new ADR.
- Invariants, in full in `AGENTS.md`: 1. no double-booking; 2. confirmed means durable; 3. contact details stay inside the library.
- Branches: `<type>/<issue-number>-<short-kebab-summary>`, cut from the release branch `release/vX.Y.Z`, with the pull request into that branch, never into `main`. Pull request titles: Conventional Commits.
- Each pull request addresses one sub-issue: `Closes #<number>` from the one that completes it, `Refs #<number>` from an earlier one.
- Agents never merge into `main` and never approve anything.
- Verification: `make check` before every push.
"""

README_STATUS = ("> **Status:** pre-release. `v0.2.0` is published, with reservations and returns; "
                 "`v0.3.0`, which adds waitlists, is in progress.")


def main() -> None:
    manifest_text = (FIX / "manifest.toml").read_text(encoding="utf-8")
    manifest_text = manifest_text.replace("\n[[phases]]\n", EXTRA_AREA + "\n[[phases]]\n", 1)
    i = manifest_text.index('[[phases]]\nversion = "v1.0.0"')
    manifest_text = manifest_text[:i] + EXTRA_PHASES.lstrip("\n") + "\n" + manifest_text[i:]
    work = HERE / "build"
    shutil.rmtree(work, ignore_errors=True); work.mkdir()
    (work / "manifest.toml").write_text(manifest_text, encoding="utf-8")
    m = load(work / "manifest.toml")

    keys = []
    for p in m.phases:
        keys.append(p.version)
        keys += [issue.key for issue in p.issues]
    lock = Lock(1, {k: IssueRef(n, 1000 + n) for n, k in enumerate(keys, 1)})

    shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir()
    marker = re.compile(r"(?m)^<!--\s*scaffold:write\s+(\S+)\s*-->$")

    def written(match: re.Match) -> str:
        return WRITTEN[match.group(1)]

    files = {
        "CONTRIBUTING.md": "CONTRIBUTING.md", "SECURITY.md": "SECURITY.md",
        ".github/PULL_REQUEST_TEMPLATE.md": "PULL_REQUEST_TEMPLATE.md", ".github/CODEOWNERS": "CODEOWNERS",
        ".github/ISSUE_TEMPLATE/config.yml": "ISSUE_TEMPLATE/config.yml",
        ".github/ISSUE_TEMPLATE/bug_report.yml": "ISSUE_TEMPLATE/bug_report.yml"}
    for dest, template in files.items():
        text = fill((TEMPLATE / "plugin/templates" / template).read_text(encoding="utf-8"), m, REPO)
        write(dest, marker.sub(written, text))
    write("docs/ROADMAP.md", roadmap(m, REPO, lock))
    write("AGENTS.md", AGENTS)
    write("CLAUDE.md", CLAUDE)
    write(".github/copilot-instructions.md", COPILOT)
    readme = (FIX / "docs/README.md").read_text(encoding="utf-8")
    readme = re.sub(r"(?m)^> \*\*Status:\*\*.*$", README_STATUS, readme)
    write("README.md", readme)
    write("LICENSE", (FIX / "docs/LICENSE").read_text(encoding="utf-8"))
    write("docs/PRODUCT.md", (FIX / "docs/PRODUCT.md").read_text(encoding="utf-8"))
    write("docs/adr/0001-stack.md", (FIX / "docs/adr.md").read_text(encoding="utf-8"))

    for path in OUT.rglob("*"):
        if path.is_file():
            assert "scaffold:write" not in path.read_text(encoding="utf-8"), path
            assert "{{" not in path.read_text(encoding="utf-8"), path

    git = lambda *a: subprocess.run(["git", *a], cwd=OUT, check=True, capture_output=True, text=True)  # noqa: E731
    git("init", "-q", "-b", "main")
    git("config", "user.name", "octo-maintainer")
    git("config", "user.email", "octo-maintainer@users.noreply.example")
    git("config", "commit.gpgsign", "false")
    git("add", "-A")
    git("commit", "-q", "-m", "chore(devops): release v0.2.0 (#30)")
    shutil.rmtree(work)
    print(OUT)


def write(dest: str, text: str) -> None:
    target = OUT / dest
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
