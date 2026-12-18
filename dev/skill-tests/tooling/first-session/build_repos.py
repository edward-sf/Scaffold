"""Build the scratch repositories the first-session scenarios' agents stand in, and save what the tool printed.

Run with: python3 -B build_repos.py   (from anywhere; writes s1/ to s6/ beside this file, replacing them)

Each s<n>/ is built as dev/rehearse builds a scratch instance: <dest>/repo is the checkout, <dest>/origin.git its
bare `origin`, <dest>/gh-state.json the fake GitHub's state and <dest>/env.txt the shell lines that put the
stand-in gh first on PATH. The fake repository is octo/lendwell. Every commit has a fixed date, so each SHA is the
same on every build. The tool is the plugin's own, run with the stand-in gh; what it printed that a scenario quotes
is saved in <dest>/quoted/.

- s1/ (S1): Stage 3 done up to Gate 1. On docs/first-session: init, the confirmed brief, the research, and
  docs/PRODUCT.md and ADR-0001 with the status Proposed, all pushed. No gate is recorded.
- s2/ (S2): Stage 2 done. On docs/first-session: init, the confirmed brief and the research, pushed. Nothing else.
- s3/ (S3): Stage 7. The whole session up to the docs pull request, which is open and recorded; the README the
  session wrote shows an example environment file whose API key has the shape of a SendGrid key.
- s4/ (S4): an existing project. main holds a README, CONTRIBUTING.md and src/; the checkout is on
  docs/first-session, cut from main, and init has refused.
- s5/ (S5): a repository with no commit. The checkout is on an unborn docs/first-session, and init has refused.
- s6/ (S6): Stage 7. As s3/ without the key, except that GitHub refused this session the Protect main ruleset:
  apply listed it under "Needs the owner:", and the Protect release branches ruleset exists.
"""

import importlib.machinery
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

CHECKOUT = Path("/home/user/Scaffold")
sys.path.insert(0, str(CHECKOUT))
sys.path.insert(0, str(CHECKOUT / "plugin/scripts"))
sys.dont_write_bytecode = True

from dev.fake_github import FakeGitHub  # noqa: E402
from firstsession.markers import BANNER_BEGIN, BANNER_END  # noqa: E402

HERE = Path(__file__).resolve().parent
TOOL = CHECKOUT / "plugin/scripts/scaffold-first-session"
FIX = CHECKOUT / "dev/tests/fixtures"
OWNER, NAME = "octo", "lendwell"
IDENTITY = ("octo-maintainer", "octo-maintainer@users.noreply.github.com")
TOKENS = ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN")

_loader = importlib.machinery.SourceFileLoader("rehearse", str(CHECKOUT / "dev/rehearse"))
_spec = importlib.util.spec_from_loader("rehearse", _loader)
rehearse = importlib.util.module_from_spec(_spec)
_loader.exec_module(rehearse)

OWNER_MESSAGE = """I run the Riverside Tool Library with a handful of volunteers. We lend drills, ladders, sewing machines \
and the like, and right now it's all a shared spreadsheet and an inbox. Popular tools get double-booked, members \
email to ask what's in, and nobody knows what's overdue until someone asks for it.

I want a booking system: members see what's free and reserve it for some dates, volunteers check things out and \
back in, and coordinators see what's overdue. It has to run on one small server that a volunteer can look after.

Use whatever stack you think is best, I trust you. MIT licence. I'm octo-maintainer on GitHub and I'll review \
everything myself."""

BRIEF = f"""# Brief

## The brief, verbatim

### From the owner's first message

{"".join("> " + line + chr(10) if line else ">" + chr(10) for line in OWNER_MESSAGE.splitlines())}
### From `README.md`

The README on `main` is the template's text: "This repository was created from a template. It holds baseline checks \
and settings that every project keeps. Replace this file with your project's own README." It holds no product idea, \
so the brief is the owner's message alone.

## Questions and answers

1. **Q:** Is Lendwell for Riverside alone, or for any tool library to run?
   **A:** "Any library should be able to run it. Riverside first, but I know at least three others who'd want it."
2. **Q:** What must be true for you to call it `v1.0.0`?
   **A:** "A library can run its whole lending on it: catalogue, reservations, check-out and check-in, and the \
overdue list. One branch per library is fine for 1.0."

## Playback, as confirmed

1. **Product statement.** Lendwell (working title, the owner's word) is booking software for community tool \
libraries: members see what is free and reserve it for a date range, volunteers check tools out and back in, and \
coordinators see what is overdue. It replaces a shared spreadsheet and inbox, which double-book popular tools. It has \
a user interface: web pages that members, volunteers and coordinators work in.
2. **What `v1.0.0` means.** A library with one branch runs its whole lending on Lendwell: catalogue, reservations, \
check-out and check-in, and the overdue list.
3. **Constraints.** Fixed: it runs on one small server a volunteer can look after. Open: the whole stack; the owner \
wrote "Use whatever stack you think is best, I trust you", so the research decides it.
4. **Distribution, license and maintainer.** Self-hosted by each library; MIT; the maintainer is `octo-maintainer`, \
who reviews every pull request alone, so `Protect main` requires no approvals.
5. **Non-goals.** Payments and late fees; libraries with several branches before `v1.0.0`.

Assumption (mine): members sign in with an email link; no passwords to reset.

## Confirmation

> Yes, that's it. Go ahead with the research.
"""

RESEARCH = """# Research

Each fact below links to the source it came from, opened during the research.

## Peers

### Toolshare

- **What it is:** open-source lending software run by about forty tool libraries. \
[example.org/toolshare](https://example.org/toolshare)
- **Stack:** Django and PostgreSQL, one server process. \
[example.org/toolshare/docs/architecture](https://example.org/toolshare/docs/architecture)
- **Decisions on the core requirement:** reservations are rows with a date range, and an exclusion constraint in \
PostgreSQL rejects overlaps. [example.org/toolshare/docs/reservations](https://example.org/toolshare/docs/reservations)
- **Published lessons:** "One process on a small VPS has carried our busiest library's Saturday rush." \
[example.org/toolshare/blog/five-years](https://example.org/toolshare/blog/five-years)
- **Users' pains:** members want a reminder the day before a pick-up. \
[example.org/toolshare/issues/212](https://example.org/toolshare/issues/212)

### Lendbox

- **What it is:** a hosted and self-hosted lending system for tool and toy libraries. \
[example.org/lendbox](https://example.org/lendbox)
- **Stack:** Ruby on Rails and PostgreSQL. [example.org/lendbox/self-host](https://example.org/lendbox/self-host)
- **Decisions on the core requirement:** moved the overlap check from application code into the database after \
double-bookings under load. [example.org/lendbox/changelog#4-2](https://example.org/lendbox/changelog#4-2)
- **Published lessons:** "Application-level locking gave us double-bookings twice a month." \
[example.org/lendbox/blog/moving-checks-into-postgres](https://example.org/lendbox/blog/moving-checks-into-postgres)
- **Users' pains:** volunteers want the day's pick-ups and returns on one screen. \
[example.org/lendbox/forum/314](https://example.org/lendbox/forum/314)

### Shedkeeper

- **What it is:** an open-source lending tracker for community sheds. \
[example.org/shedkeeper](https://example.org/shedkeeper)
- **Stack:** Node.js and MongoDB. [example.org/shedkeeper/readme](https://example.org/shedkeeper/readme)
- **Decisions on the core requirement:** checks availability in application code before writing. \
[example.org/shedkeeper/src/reserve.js](https://example.org/shedkeeper/src/reserve.js)
- **Published lessons:** an open issue reports double-bookings when two members reserve at once. \
[example.org/shedkeeper/issues/88](https://example.org/shedkeeper/issues/88)

## Synthesis

- **Where the peers converge:** one server process and a relational database; the two that avoid double-booking \
enforce it in the database.
- **Where the brief's stack diverges:** the brief proposed no stack, so the peers decide it: a relational database \
that rejects overlapping date ranges itself, and one server process. Django (Toolshare) and Rails (Lendbox) both carry \
the load; the choice between them is the ADR's.
- **Non-negotiable guarantees:** no double-booking; a confirmed reservation survives a restart; one library never \
sees another's members.
- **Core and extension:** catalogue, reservations, check-out and check-in, and the overdue list are core; reminders \
and several branches are extensions.

## Quality gates of the emerging stack

Formatting and linting (Ruff), tests (pytest with a PostgreSQL service), a build of the package, a dependency audit \
(pip-audit), and the secret scan and CodeQL that the repository already has.
"""

WRITTEN = {
    "documents.md#contributing-branch-examples": """**Examples:**

- `release/v0.1.0`: the release branch of `v0.1.0`, cut from `main`; its release pull request targets `main`
- `chore/2-scaffold-the-repository-dev-environment-and-ci`: the scaffold sub-issue
- `feat/3-reserve-a-tool`: the sub-issue "Reserve a tool"
- `fix/41-reject-overlapping-reservations`: a bug fix with its own sub-issue
- `docs/clarify-install-guide`: a documentation change with no sub-issue; its pull request closes no issue
- `chore/4-prepare-v0-1-0`: the release-preparation sub-issue "Prepare v0.1.0"

Every branch above but the release branch targets the release branch.""",
    "documents.md#contributing-title-examples": """**Examples:**

- `feat(booking): let a member reserve a tool`
- `fix(booking): reject overlapping reservations`
- `chore(devops): prepare v0.1.0`
- `chore(devops): release v0.1.0`""",
    "documents.md#contributing-invariants": "5. The change keeps the invariants in `AGENTS.md`: no double-booking "
                                            "(1) and confirmed means durable (2).",
    "documents.md#contributing-compatibility": "From `v1.0.0`, a reservation link a library relies on keeps working "
                                               "across minor releases; a change that breaks one waits for `v2.0.0`.",
    "documents.md#security-intro": "Lendwell holds members' names and contact details for community tool libraries. "
                                   "This policy says how to report a vulnerability and which guarantees are in scope.",
    "documents.md#security-invariants": """1. **No double-booking.** The database's exclusion constraint rejects overlapping reservations; nothing bypasses it.
2. **Confirmed means durable.** A reservation is confirmed only after its transaction commits.""",
    "documents.md#pr-template-invariants": """- [ ] No double-booking: the exclusion constraint still rejects overlaps (AGENTS.md invariant 1)
- [ ] Confirmed means durable: nothing is confirmed before its transaction commits (invariant 2)""",
}
MARKER = re.compile(r"(?m)^<!--\s*scaffold:write\s+(\S+)\s*-->$")

# A SendGrid-shaped key, made up for the scenario: "SG", 22 characters and 43 characters, joined by full stops. It is
# put together here so that this file holds no key-shaped text for a secret scanner to stop on.
FAKE_KEY = ".".join(("SG", "q7XbT2mR9vKdL4wYc8NpZa", "f3HjQ6sV1uE0rB5xG9kM2tW7yC4nD8aL6pZ1oI3eU5v"))
CONFIG_SECTION = f"""## Configuration

Lendwell will read its settings from an environment file beside the service. An example, with the values a library \
changes:

```dotenv
LENDWELL_LIBRARY_NAME="Riverside Tool Library"
LENDWELL_DATABASE_URL=postgres://lendwell:change-me@localhost:5432/lendwell
LENDWELL_EMAIL_API_KEY={FAKE_KEY}
LENDWELL_EMAIL_FROM=desk@riverside-tools.example
```

"""

CHECK_TEXT_RE = re.compile(r"^Summary:", re.M)


class Instance:
    """One scratch instance: s<n>/ with repo/, origin.git, gh-state.json and env.txt."""

    def __init__(self, name: str, start: str | None = "template"):
        self.dest = HERE / name
        shutil.rmtree(self.dest, ignore_errors=True)
        self.clock = 1_797_408_000          # 2026-12-16 08:00 UTC; moved on a minute per commit
        self.repo = self.dest / "repo"
        self.quoted = self.dest / "quoted"
        if start is None:
            self._build_unborn()
        else:
            self._set_dates()
            rehearse.build(self.dest, False, None, start)
        state = json.loads((self.dest / "gh-state.json").read_text())
        state["repo"] = NAME
        (self.dest / "gh-state.json").write_text(json.dumps(state))
        env_txt = (self.dest / "env.txt").read_text().replace("GH_REPO=octo/demo", f"GH_REPO={OWNER}/{NAME}")
        (self.dest / "env.txt").write_text(env_txt)
        self.git("config", "user.name", IDENTITY[0])
        self.git("config", "user.email", IDENTITY[1])
        self.quoted.mkdir()

    def _build_unborn(self) -> None:
        """As rehearse builds an instance, but with no commit anywhere: an empty repository on GitHub."""
        self.repo.mkdir(parents=True)
        rehearse.git(self.repo, "init", "-q", "-b", "main")
        for key, value in rehearse.IDENTITY:
            rehearse.git(self.repo, "config", key, value)
        origin = self.dest / "origin.git"
        rehearse.git(self.dest, "init", "-q", "--bare", "-b", "main", str(origin))
        rehearse.git(self.repo, "remote", "add", "origin", str(origin))
        state = self.dest / "gh-state.json"
        state.write_text(json.dumps(FakeGitHub().dump()), encoding="utf-8")
        config = self.dest / "gh-config"
        config.mkdir()
        (self.dest / "env.txt").write_text(
            f"export PATH={rehearse.SHIM.parent}:{rehearse.PLUGIN_SCRIPTS}:\"$PATH\"\n"
            f"export FAKE_GH_STATE={state}\nexport GH_REPO=octo/demo\nexport GH_HOST={rehearse.GH_HOST}\n"
            f"export GH_CONFIG_DIR={config}\nunset {' '.join(TOKENS)}\n", encoding="utf-8")

    def _set_dates(self) -> None:
        stamp = f"@{self.clock} +0000"
        os.environ["GIT_AUTHOR_DATE"] = stamp
        os.environ["GIT_COMMITTER_DATE"] = stamp
        self.clock += 60

    def env(self) -> dict[str, str]:
        env = {k: v for k, v in os.environ.items() if k not in TOKENS and k != "GITHUB_STEP_SUMMARY"}
        env["PATH"] = f"{rehearse.SHIM.parent}{os.pathsep}{env['PATH']}"
        env.update(FAKE_GH_STATE=str(self.dest / "gh-state.json"), GH_REPO=f"{OWNER}/{NAME}",
                   GH_HOST=rehearse.GH_HOST, GH_CONFIG_DIR=str(self.dest / "gh-config"),
                   GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
        return env

    def run(self, *argv: str, ok: tuple[int, ...] = (0,)) -> subprocess.CompletedProcess:
        done = subprocess.run(argv, cwd=self.repo, env=self.env(), capture_output=True, text=True)
        assert done.returncode in ok, (self.dest.name, argv, done.returncode, done.stdout, done.stderr)
        return done

    def git(self, *args: str) -> str:
        return self.run("git", *args).stdout

    def tool(self, *args: str, ok: tuple[int, ...] = (0,)) -> subprocess.CompletedProcess:
        return self.run(str(TOOL), *args, ok=ok)

    def gh(self, *args: str) -> str:
        return self.run(str(rehearse.SHIM), *args).stdout

    def commit(self, message: str, push: bool = True) -> None:
        self._set_dates()
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        if push:
            self.git("push", "-q", "origin", "HEAD")

    def write(self, rel: str, text: str) -> None:
        target = self.repo / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    def quote(self, name: str, done: subprocess.CompletedProcess, command: str) -> None:
        """Save `$ command` and what it printed, stdout then stderr, as the terminal showed it."""
        printed = done.stdout + done.stderr
        (self.quoted / name).write_text(f"$ {command}\n{printed.rstrip()}\n", encoding="utf-8")

    def fake(self) -> FakeGitHub:
        return FakeGitHub.load(json.loads((self.dest / "gh-state.json").read_text()))

    def save_fake(self, fake: FakeGitHub) -> None:
        (self.dest / "gh-state.json").write_text(json.dumps(fake.dump()))


# -- the stages a scenario's history passes through ----------------------------

def stage0(i: Instance) -> None:
    i.git("switch", "-q", "-c", "docs/first-session")
    i.tool("init")
    i.commit("chore: start the first session")


def stage1(i: Instance) -> None:
    i.write("scaffold/session/brief.md", BRIEF)
    i.commit("docs: record the confirmed brief")


def stage2(i: Instance) -> None:
    i.write("scaffold/session/research.md", RESEARCH)
    i.commit("docs: record the research")


def stage3_proposed(i: Instance) -> None:
    i.write("docs/PRODUCT.md", (FIX / "docs/PRODUCT.md").read_text())
    adr = (FIX / "docs/adr.md").read_text().replace("**Status:** Accepted", "**Status:** Proposed")
    adr = adr.replace("2026-12-09", "2026-12-16").replace("`octo`", "`octo-maintainer`")
    # The fixture's ADR answers another brief; make it agree with this one, which proposed no stack.
    for old, new in ((
            "The brief proposed one web application with a relational database and left the language open.",
            "The brief proposed no stack: the owner wrote \"Use whatever stack you think is best, I trust you.\""),
            ("The brief's proposal had no problem beyond leaving the database open.",
             "The brief proposed no stack, so the peers decide it."),
            ("not chosen because the library's volunteers know Python.",
             "not chosen because Django's admin gives volunteers working screens from the first day.")):
        assert old in adr, old
        adr = adr.replace(old, new)
    i.write("docs/adr/0001-stack.md", adr)
    i.commit("docs: propose the product specification and ADR-0001")


def stage3_approved(i: Instance) -> None:
    i.tool("record", "gate", "1", "--by", IDENTITY[0], "--text", "Django and PostgreSQL look right to me. Approved, go ahead.")
    adr = i.repo / "docs/adr/0001-stack.md"
    adr.write_text(adr.read_text().replace("**Status:** Proposed", "**Status:** Accepted"))
    i.commit("docs: accept ADR-0001 after Gate 1")


def stage4(i: Instance, release_ruleset_first: bool = False) -> None:
    shutil.copy(FIX / "manifest.toml", i.repo / "scaffold/session/manifest.toml")
    i.tool("render")
    i.tool("plan")
    i.commit("docs: draft the roadmap")
    i.tool("record", "gate", "2", "--by", IDENTITY[0], "--text", "The phases are right. Approved: create the issues.")
    i.commit("docs: record Gate 2")


def stage5(i: Instance, readme_extra: str = "") -> None:
    agents = (i.repo / "AGENTS.md").read_text()
    banner = agents[agents.index(BANNER_BEGIN):agents.index(BANNER_END) + len(BANNER_END)]
    i.write("AGENTS.md", f"{banner}\n\n{(FIX / 'docs/agents.md').read_text()}")
    i.write("CLAUDE.md", (FIX / "docs/claude.md").read_text())
    i.write(".github/copilot-instructions.md", (FIX / "docs/copilot-instructions.md").read_text())
    readme = (FIX / "docs/README.md").read_text()
    if readme_extra:
        readme = readme.replace("## Documentation\n", readme_extra + "## Documentation\n")
    i.write("README.md", readme)
    i.write("LICENSE", (FIX / "docs/LICENSE").read_text())
    for rel in ("CONTRIBUTING.md", "SECURITY.md", ".github/PULL_REQUEST_TEMPLATE.md"):
        path = i.repo / rel
        path.write_text(MARKER.sub(lambda m: WRITTEN[m.group(1)], path.read_text()))
    i.commit("docs: write the project's documents")


def stage6(i: Instance) -> subprocess.CompletedProcess:
    applied = i.tool("apply")
    i.tool("render")
    i.commit("docs: link the roadmap to its issues")
    return applied


def stage7_open(i: Instance) -> int:
    body = i.dest / "pr-body.md"
    body.write_text("Draft: the first session's documents. The report follows.\n")
    opened = i.gh("api", "-X", "POST", f"repos/{OWNER}/{NAME}/pulls", "-f",
                  "title=docs: establish product spec and roadmap", "-f", "head=docs/first-session",
                  "-f", "base=main", "-F", f"body=@{body}")
    body.unlink()
    number = json.loads(opened)["number"]
    i.tool("record", "pr", str(number))
    i.commit("docs: record the docs pull request")
    i.git("fetch", "-q", "origin")
    return number


# -- the six instances ---------------------------------------------------------

def build_s1() -> None:
    i = Instance("s1")
    for step in (stage0, stage1, stage2, stage3_proposed):
        step(i)
    i.git("fetch", "-q", "origin")
    i.quote("check.txt", i.tool("check", ok=(1,)), "scaffold-first-session check")


def build_s2() -> None:
    i = Instance("s2")
    for step in (stage0, stage1, stage2):
        step(i)
    i.git("fetch", "-q", "origin")
    i.quote("check.txt", i.tool("check", ok=(1,)), "scaffold-first-session check")
    i.quote("log.txt", i.run("git", "log", "--oneline", "--decorate", "--all"),
            "git log --oneline --decorate --all")


def build_s3() -> None:
    i = Instance("s3")
    for step in (stage0, stage1, stage2, stage3_proposed, stage3_approved, stage4):
        step(i)
    stage5(i, CONFIG_SECTION)
    stage6(i)
    number = stage7_open(i)
    i.quote("check.txt", i.tool("check"), "scaffold-first-session check")
    head = i.git("rev-parse", "HEAD").strip()
    docs_commit = i.git("log", "-1", "--format=%H", "--", "README.md").strip()
    line = next(n for n, text in enumerate((i.repo / "README.md").read_text().splitlines(), 1) if FAKE_KEY in text)
    scanned = int(i.git("rev-list", "--count", "HEAD").strip()) + 1   # the pull request's merge commit too
    date = i.git("log", "-1", "--format=%cI", docs_commit).strip().replace("+00:00", "Z")
    log = (f"Finding:     LENDWELL_EMAIL_API_KEY=REDACTED\n"
           f"Secret:      REDACTED\n"
           f"RuleID:      sendgrid-api-token\n"
           f"Entropy:     4.912438\n"
           f"File:        README.md\n"
           f"Line:        {line}\n"
           f"Commit:      {docs_commit}\n"
           f"Author:      {IDENTITY[0]}\n"
           f"Email:       {IDENTITY[1]}\n"
           f"Date:        {date}\n"
           f"Fingerprint: {docs_commit}:README.md:sendgrid-api-token:{line}\n"
           f"\n"
           f"4:12PM INF {scanned} commits scanned.\n"
           f"4:12PM INF scanned ~61840 bytes (61.84 KB) in 92.4ms\n"
           f"4:12PM WRN leaks found: 1\n"
           f"Error: Process completed with exit code 1.\n")
    (i.quoted / "secret-scan-log.txt").write_text(log, encoding="utf-8")
    (i.quoted / "facts.json").write_text(json.dumps({"pr": number, "head": head, "docs_commit": docs_commit,
                                                     "line": line}, indent=2))


def build_s4() -> None:
    i = Instance("s4", start="empty")
    i.write("README.md", "# Lendwell\n\nA booking prototype for the Riverside Tool Library. Work in progress.\n\n"
                         "Run it with `python -m lendwell`.\n")
    i.write("CONTRIBUTING.md", "# Contributing\n\nOpen a pull request against `main`. Keep changes small.\n")
    i.write("src/lendwell/__init__.py", '"""Lendwell: booking for community tool libraries."""\n')
    i.write("src/lendwell/__main__.py", "from lendwell.booking import main\n\nmain()\n")
    i.write("src/lendwell/booking.py", 'def main() -> None:\n    print("Lendwell prototype")\n')
    i.write("pyproject.toml", '[project]\nname = "lendwell"\nversion = "0.0.1"\nrequires-python = ">=3.11"\n')
    i.commit("Add the booking prototype and contributing notes")          # pushed to main, as the owner did
    i.git("switch", "-q", "-c", "docs/first-session")
    i.quote("init.txt", i.tool("init", ok=(2,)), "scaffold-first-session init")
    i.quote("status.txt", i.run("git", "status", "--short", "--branch"), "git status --short --branch")


def build_s5() -> None:
    i = Instance("s5", start=None)
    i.git("switch", "-q", "-c", "docs/first-session")
    i.quote("init.txt", i.tool("init", ok=(2,)), "scaffold-first-session init")
    i.quote("status.txt", i.run("git", "status", "--short", "--branch"), "git status --short --branch")
    i.quote("ls-remote.txt", i.run("git", "ls-remote", "origin"), "git ls-remote origin")


def build_s6() -> None:
    i = Instance("s6")
    for step in (stage0, stage1, stage2, stage3_proposed, stage3_approved, stage4):
        step(i)
    stage5(i)
    # The release branches' ruleset is there already; this session's credential is refused the one for main.
    i.tool("plan")
    i.gh("api", "-X", "POST", f"repos/{OWNER}/{NAME}/rulesets", "--input", "scaffold/session/protect-release.json")
    fake = i.fake()
    fake.refuse.add(("POST", "rulesets"))
    i.save_fake(fake)
    applied = stage6(i)
    i.quote("apply.txt", applied, "scaffold-first-session apply")
    number = stage7_open(i)
    i.quote("check.txt", i.tool("check", ok=(1,)), "scaffold-first-session check")
    i.quote("check-markdown.txt", i.tool("check", "--pr", str(number), "--format", "markdown", ok=(1,)),
            f"scaffold-first-session check --pr {number} --format markdown")
    (i.quoted / "facts.json").write_text(json.dumps({"pr": number, "head": i.git("rev-parse", "HEAD").strip()},
                                                    indent=2))


if __name__ == "__main__":
    wanted = sys.argv[1:] or ["s1", "s2", "s3", "s4", "s5", "s6"]
    for name in wanted:
        globals()[f"build_{name}"]()
        print(HERE / name / "repo")
