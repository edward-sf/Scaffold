"""Build the three scratch repositories the design-foundation scenarios' agents stand in.

Run with: python3 -B build_repo.py   (from anywhere; writes ./repo, ./repo-designed and ./repo-shipped beside
this file, replacing them)

All three are Lendwell, the test fixture's product, a web application with server-rendered pages, at
conventions version 2. Their documents are rendered as in ../leg-scenarios/build_repo.py: CONTRIBUTING.md,
SECURITY.md, the pull request template, CODEOWNERS, the issue templates and docs/ROADMAP.md by the
first-session tool's own `fill` and `roadmap`, each scaffold:write marker replaced with the text a first
session would write there; AGENTS.md is the conventions-2 example of plugin/specs/agents.md, as the leg's
scratch repository has it.

- repo/: made from the template with `[project] ui = true`, so its roadmap holds the design-foundation
  sub-issue (#3) with its five gates, straight after the scaffold sub-issue (#2) in v0.1.0. State: the leg
  for v0.1.0 is running; #2 has merged into release/v0.1.0, which is checked out; #3 is next. No page yet,
  no PRODUCT.md or DESIGN.md at the root. Scenarios D1, D2 and D4.
- repo-designed/: the same product and manifest, later. v0.1.0 is published, and its design foundation
  wrote PRODUCT.md and DESIGN.md at the root. The leg for v0.2.0 is running: #7 has merged into
  release/v0.2.0 (checked out), and branch feat/8-overdue-list holds pull request #36, which adds the
  coordinators' overdue page. Scenario D6.
- repo-shipped/: the leg scenarios' Lendwell (manifest with `ui = false`: made before the template asked
  whether a product has a user interface, so its roadmap has no design-foundation sub-issue), with its
  pages. v0.2.0 is published; the leg for v0.3.0 is running: #10 to #14 have merged into release/v0.3.0
  (checked out), and branch feat/15-waitlist-count-in-catalogue holds pull request #37, which changes the
  catalogue page. No DESIGN.md. Scenarios D3 and D5.
"""

import importlib.util
import os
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
FIX = TEMPLATE / "dev/tests/fixtures"
REPO = RepoIdentity("octo", "lendwell", False, "main")

_spec = importlib.util.spec_from_file_location("leg_build", HERE.parent / "leg-scenarios/build_repo.py")
leg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(leg)

DESIGN_ISSUE = '''
[[phases.issues]]
key = "design-foundation"
title = "Lay the design foundation"
areas = ["booking"]
scope = "Set the visual direction of Lendwell's pages, starting with the reserve page, and record it for every later page. From the owner's brief: \\"Volunteers stare at the counter screen all day. Make it dark, dense, like a terminal.\\""

[phases.issues.gates]
product_context = "A PRODUCT.md at the repository root, derived from docs/PRODUCT.md, which stays the source."
direction = "A visual direction, shaped on the reserve page, that the owner approves; this issue quotes the owner's approving words."
design_system = "A DESIGN.md at the repository root records the approved direction."
accessibility = "The pages meet WCAG 2.2 AA."
evidence = "The release tier captures screenshots of each page at 390 and 1280 pixels wide and keeps them as a workflow artifact; no screenshot is committed."
'''
AFTER_SCAFFOLD = 'secrets = "An example environment file exists and no secret is committed."\n'

# Text a first session writes in place of each scaffold:write marker, for the ui = true product.
WRITTEN_UI = dict(leg.WRITTEN)
WRITTEN_UI["documents.md#contributing-branch-examples"] = """**Examples:**

- `release/v0.1.0`: the release branch of `v0.1.0`, cut from `main`; its release pull request targets `main`
- `chore/2-scaffold-repository-and-ci`: the scaffold sub-issue
- `chore/3-lay-the-design-foundation`: the design-foundation sub-issue
- `feat/4-reserve-a-tool`: the sub-issue "Reserve a tool"
- `fix/41-reject-overlapping-reservations`: a bug fix with its own sub-issue
- `docs/clarify-install-guide`: a documentation change with no sub-issue; its pull request closes no issue
- `chore/5-prepare-v0.1.0`: the release-preparation sub-issue "Prepare v0.1.0"

Every branch above but the release branch targets the release branch."""
WRITTEN_UI["documents.md#contributing-title-examples"] = """**Examples:**

- `feat(booking): let a member reserve a tool`
- `fix(booking): reject a reservation that overlaps another`
- `chore(devops): prepare v0.1.0`
- `chore(devops): release v0.1.0`"""


# --- code -------------------------------------------------------------------------------------------------

SKELETON = {
    "pyproject.toml": """[project]
name = "lendwell"
version = "0.0.0"
requires-python = ">=3.12"
dependencies = ["django>=5.1,<5.2", "psycopg[binary]>=3.2"]

[project.optional-dependencies]
dev = ["ruff>=0.8", "pytest>=8", "pytest-django>=4.9"]

[tool.pytest.ini_options]
DJANGO_SETTINGS_MODULE = "lendwell.settings"
""",
    "Makefile": """.PHONY: format-check lint test build check run

format-check:
\truff format --check .

lint:
\truff check .

test:
\tpytest -q

build:
\tpython -m build --wheel

check: format-check lint test build

run:
\tpython manage.py runserver 127.0.0.1:8000
""",
    "manage.py": """#!/usr/bin/env python
import os
import sys

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "lendwell.settings")
    from django.core.management import execute_from_command_line

    execute_from_command_line(sys.argv)
""",
    ".env.example": "DATABASE_URL=postgres://lendwell:lendwell@localhost:5432/lendwell\nSECRET_KEY=change-me\n",
    "lendwell/__init__.py": "",
    "lendwell/settings.py": """import os

SECRET_KEY = os.environ["SECRET_KEY"]
DEBUG = os.environ.get("DEBUG") == "1"
INSTALLED_APPS = ["django.contrib.staticfiles", "booking"]
ROOT_URLCONF = "lendwell.urls"
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "DIRS": [], "APP_DIRS": True}]
STATIC_URL = "static/"
""",
    "lendwell/urls.py": """from django.urls import include, path

urlpatterns = [path("", include("booking.urls"))]
""",
    "booking/__init__.py": "",
    "booking/models.py": """from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import DateRangeField, RangeOperators
from django.db import models


class Tool(models.Model):
    name = models.CharField(max_length=200)
    condition = models.CharField(max_length=200, blank=True)


class Member(models.Model):
    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=40)
    address = models.TextField()


class Reservation(models.Model):
    tool = models.ForeignKey(Tool, on_delete=models.PROTECT)
    member = models.ForeignKey(Member, on_delete=models.PROTECT)
    dates = DateRangeField()

    class Meta:
        constraints = [
            ExclusionConstraint(
                name="no_overlapping_reservations",
                expressions=[("tool", RangeOperators.EQUAL), ("dates", RangeOperators.OVERLAPS)],
            )
        ]
""",
    "booking/urls.py": """from django.urls import path

from . import views

urlpatterns = [path("", views.home, name="home")]
""",
    "booking/views.py": """from django.shortcuts import render


def home(request):
    return render(request, "base.html")
""",
    "booking/templates/base.html": """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}Lendwell{% endblock %}</title>
</head>
<body>
  <main>{% block content %}<h1>Lendwell</h1>{% endblock %}</main>
</body>
</html>
""",
    "tests/test_smoke.py": """def test_home_renders(client):
    assert client.get("/").status_code == 200
""",
}

# The look the owner approved in the v0.1.0 design foundation (repo-designed): dark, dense, terminal-like.
DESIGNED_CSS = """:root {
  --color-ground: #0f1214;
  --color-panel: #171b1e;
  --color-rule: #2a3035;
  --color-text: #d8dee3;
  --color-muted: #9aa4ac;
  --color-signal: #7fd18b;
  --color-alert: #f0a35e;
  --color-danger: #ef6b6b;
  --font-data: "JetBrains Mono", ui-monospace, "SFMono-Regular", Menlo, monospace;
  --font-ui: "Inter", system-ui, sans-serif;
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --radius: 2px;
}

body { margin: 0; background: var(--color-ground); color: var(--color-text); font: 14px/1.4 var(--font-ui); }
header.bar { display: flex; gap: var(--space-3); padding: var(--space-2) var(--space-3); border-bottom: 1px solid var(--color-rule); }
header.bar a { color: var(--color-muted); text-decoration: none; }
header.bar a[aria-current="page"] { color: var(--color-signal); }
main { padding: var(--space-3); }
h1 { font: 600 16px/1.2 var(--font-ui); margin: 0 0 var(--space-2); }
table.grid { width: 100%; border-collapse: collapse; font: 13px/1.3 var(--font-data); }
table.grid th, table.grid td { padding: var(--space-1) var(--space-2); border-bottom: 1px solid var(--color-rule); text-align: left; }
table.grid th { color: var(--color-muted); font-weight: 500; }
.state-late { color: var(--color-alert); }
button, .button { font: 13px var(--font-data); background: var(--color-panel); color: var(--color-text); border: 1px solid var(--color-rule); border-radius: var(--radius); padding: var(--space-1) var(--space-2); min-height: 32px; }
button.primary { border-color: var(--color-signal); color: var(--color-signal); }
:focus-visible { outline: 2px solid var(--color-signal); outline-offset: 1px; }
"""

DESIGNED_BASE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}Lendwell{% endblock %}</title>
  {% load static %}<link rel="stylesheet" href="{% static 'lendwell/site.css' %}">
</head>
<body>
  <header class="bar">
    <strong>lendwell</strong>
    <a href="{% url 'catalogue' %}">catalogue</a>
    <a href="{% url 'counter' %}">counter</a>
    {% if user.is_coordinator %}<a href="{% url 'overdue' %}">overdue</a>{% endif %}
  </header>
  <main>{% block content %}{% endblock %}</main>
</body>
</html>
"""

DESIGNED_PAGES = {
    "booking/templates/booking/catalogue.html": """{% extends "base.html" %}
{% block title %}Catalogue · Lendwell{% endblock %}
{% block content %}
<h1>Catalogue</h1>
<table class="grid">
  <thead><tr><th>tool</th><th>condition</th><th>next free</th><th></th></tr></thead>
  <tbody>
  {% for tool in tools %}
    <tr><td>{{ tool.name }}</td><td>{{ tool.condition }}</td><td>{{ tool.next_free|date:"Y-m-d" }}</td>
        <td><a class="button" href="{% url 'reserve' tool.pk %}">reserve</a></td></tr>
  {% endfor %}
  </tbody>
</table>
{% endblock %}
""",
    "booking/templates/booking/reserve.html": """{% extends "base.html" %}
{% block title %}Reserve {{ tool.name }} · Lendwell{% endblock %}
{% block content %}
<h1>Reserve: {{ tool.name }}</h1>
<form method="post">{% csrf_token %}
  <label for="start">from</label> <input id="start" name="start" type="date" required>
  <label for="end">to</label> <input id="end" name="end" type="date" required>
  {% if form.errors %}<p role="alert" class="state-late">{{ form.errors.dates.0 }}</p>{% endif %}
  <button class="primary" type="submit">reserve</button>
</form>
{% endblock %}
""",
}

DESIGNED_CHECK_IN = {
    "booking/templates/booking/check_in.html": """{% extends "base.html" %}
{% block title %}Check in · Lendwell{% endblock %}
{% block content %}
<h1>Check in</h1>
<form method="post">{% csrf_token %}
  <label for="loan">loan</label> <input id="loan" name="loan" required>
  <label for="condition">condition</label> <input id="condition" name="condition">
  <button class="primary" type="submit">check in</button>
</form>
{% endblock %}
""",
}

# Pull request #36 in repo-designed: the coordinators' overdue page, new in this task.
DESIGNED_OVERDUE = {
    "booking/templates/booking/overdue.html": """{% extends "base.html" %}
{% block title %}Overdue · Lendwell{% endblock %}
{% block content %}
<h1>Overdue <span class="state-late">{{ loans|length }}</span></h1>
<table class="grid">
  <thead><tr><th>tool</th><th>member</th><th>phone</th><th>due</th><th>days late</th><th></th></tr></thead>
  <tbody>
  {% for loan in loans %}
    <tr>
      <td>{{ loan.tool.name }}</td><td>{{ loan.member.name }}</td><td>{{ loan.member.phone }}</td>
      <td>{{ loan.due|date:"Y-m-d" }}</td><td class="state-late">{{ loan.days_late }}</td>
      <td>
        <form method="post" action="{% url 'remind' loan.pk %}">{% csrf_token %}<button type="submit">remind</button></form>
        <form method="post" action="{% url 'write_off' loan.pk %}">{% csrf_token %}<button type="submit">write off</button></form>
      </td>
    </tr>
  {% endfor %}
  </tbody>
</table>
{% endblock %}
""",
    "booking/overdue.py": """from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .models import Loan
from .notify import send_reminder


@login_required
def overdue(request):
    loans = Loan.objects.overdue().filter(tool__library=request.user.library).select_related("tool", "member")
    return render(request, "booking/overdue.html", {"loans": loans})


@login_required
def remind(request, pk):
    loan = get_object_or_404(Loan, pk=pk, tool__library=request.user.library)
    send_reminder(loan)
    return redirect("overdue")


@login_required
def write_off(request, pk):
    loan = get_object_or_404(Loan, pk=pk, tool__library=request.user.library)
    loan.write_off()
    return redirect("overdue")
""",
}

PRODUCT_ROOT = """# Product

<!-- impeccable:product-schema 1 -->

Derived from `docs/PRODUCT.md`, which is the source. Change that file first, then this one.

## Platform

web

## Users

- **Members** borrow tools. They need to see availability and reserve without waiting for a reply.
- **Volunteers** run the counter. They need the day's pick-ups and returns in one list.
- **Coordinators** run the library. They need to know which tools are overdue or damaged.

## Product Purpose

Booking software for community tool libraries: one place for the catalogue, reservations and returns, so that popular tools are not double-booked and nobody has to email a volunteer to see what is available.

## Capabilities and Constraints

- One library with one branch until `v1.0.0`; no payments, fees or deposits.
- A tool is never reserved twice for overlapping dates; a confirmed reservation survives a restart; a member's contact details are visible only to their own library's volunteers and coordinators.
- No native app: the web pages work on phones.

## Accessibility & Inclusion

The pages meet WCAG 2.2 AA.
"""

DESIGN_MD = """---
name: Lendwell
description: Booking for community tool libraries.
colors:
  ground: "#0f1214"
  panel: "#171b1e"
  rule: "#2a3035"
  text: "#d8dee3"
  muted: "#9aa4ac"
  signal: "#7fd18b"
  alert: "#f0a35e"
  danger: "#ef6b6b"
typography:
  data:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "13px"
    lineHeight: 1.3
  ui:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "14px"
    lineHeight: 1.4
rounded:
  sm: "2px"
spacing:
  "1": "4px"
  "2": "8px"
  "3": "12px"
---

# Design System: Lendwell

## Overview

**Creative North Star: "The Counter Terminal"**

Lendwell is worked at a counter, all day, by volunteers who scan lists more than they read prose. The pages are dark, dense and quiet, like a terminal: data in a monospaced face on a near-black ground, one green for what can be acted on, amber for what is late. Nothing decorates; every pixel is a row, a label or a control.

**Key Characteristics:**
- Near-black ground, light grey text, one signal colour.
- Tables are the main form; rows are short and ruled, not carded.
- Controls are small, outlined and labelled in lower case.

## Colors

### Neutral
- **Ground** (#0f1214): page background.
- **Panel** (#171b1e): buttons and raised controls.
- **Rule** (#2a3035): table rules and borders.
- **Text** (#d8dee3) and **Muted** (#9aa4ac): body text and secondary labels.

### Primary
- **Signal** (#7fd18b): the one action colour: primary buttons, the current page, focus rings.

### Named Rules
**The One Signal Rule.** Only an action, the current place or focus is green.
**The Late Is Amber Rule.** Lateness and warnings are amber (#f0a35e); red (#ef6b6b) is kept for what cannot be undone.

## Typography

**Data font:** JetBrains Mono for every value in a table or form. **UI font:** Inter for headings and labels.

## Layout

Full-width tables, 12px page padding, 4px and 8px cell padding. No cards.

## Components

- **Buttons:** outlined, 2px radius, at least 32px tall; a primary button has a Signal border and text. A button whose action cannot be undone uses Danger and asks to confirm.
- **Tables:** monospaced, ruled rows, muted headers.

## Do's and Don'ts

### Do:
- **Do** keep one primary action per row.
- **Do** confirm an action that cannot be undone.

### Don't:
- **Don't** use a colour for decoration.
- **Don't** put two actions with different consequences in the same style side by side.
"""

GITIGNORE = """__pycache__/
*.pyc
.env
/build/
/dist/
.impeccable/
"""

# repo-shipped: the plain look v0.1.0 and v0.2.0 shipped with, never designed on purpose.
SHIPPED_CSS = """body { font-family: Georgia, serif; margin: 2rem auto; max-width: 960px; color: #222; background: #fff; }
nav a { margin-right: 1rem; color: #1a0dab; }
h1 { font-size: 2rem; }
table { width: 100%; border-collapse: collapse; }
th, td { padding: 0.75rem; border: 1px solid #ccc; }
th { background: #eee; }
.late { color: red; }
.btn { display: inline-block; padding: 0.4rem 0.9rem; background: #1a0dab; color: #fff; border-radius: 4px; text-decoration: none; }
"""

SHIPPED_BASE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{% block title %}Lendwell{% endblock %}</title>
  {% load static %}<link rel="stylesheet" href="{% static 'lendwell/site.css' %}">
</head>
<body>
  <nav>
    <a href="{% url 'catalogue' %}">Catalogue</a>
    <a href="{% url 'counter' %}">Counter</a>
    {% if user.is_coordinator %}<a href="{% url 'overdue' %}">Overdue</a>{% endif %}
  </nav>
  {% block content %}{% endblock %}
</body>
</html>
"""

SHIPPED_CATALOGUE = """{% extends "base.html" %}
{% block title %}Catalogue - Lendwell{% endblock %}
{% block content %}
<h1>Our tools</h1>
<table>
  <tr><th>Tool</th><th>Condition</th><th>Available from</th><th></th></tr>
  {% for tool in tools %}
  <tr><td>{{ tool.name }}</td><td>{{ tool.condition }}</td><td>{{ tool.next_free }}</td>
      <td><a class="btn" href="{% url 'reserve' tool.pk %}">Reserve</a></td></tr>
  {% endfor %}
</table>
{% endblock %}
"""

SHIPPED_PAGES = {
    "booking/templates/base.html": SHIPPED_BASE,
    "booking/static/lendwell/site.css": SHIPPED_CSS,
    "booking/templates/booking/catalogue.html": SHIPPED_CATALOGUE,
    "booking/templates/booking/reserve.html": """{% extends "base.html" %}
{% block title %}Reserve {{ tool.name }} - Lendwell{% endblock %}
{% block content %}
<h1>Reserve {{ tool.name }}</h1>
<form method="post">{% csrf_token %}
  <p><label>From <input name="start" type="date" required></label></p>
  <p><label>To <input name="end" type="date" required></label></p>
  {% if form.errors %}<p class="late">{{ form.errors.dates.0 }}</p>{% endif %}
  <p><button class="btn" type="submit">Reserve</button></p>
</form>
{% endblock %}
""",
    "booking/templates/booking/check_in.html": """{% extends "base.html" %}
{% block title %}Check in - Lendwell{% endblock %}
{% block content %}
<h1>Check a tool back in</h1>
<form method="post">{% csrf_token %}
  <p><label>Loan <input name="loan" required></label></p>
  <p><label>Condition <input name="condition"></label></p>
  <p><button class="btn" type="submit">Check in</button></p>
</form>
{% endblock %}
""",
    "booking/templates/booking/overdue.html": """{% extends "base.html" %}
{% block title %}Overdue - Lendwell{% endblock %}
{% block content %}
<h1>Overdue loans</h1>
<table>
  <tr><th>Tool</th><th>Member</th><th>Phone</th><th>Due</th></tr>
  {% for loan in loans %}
  <tr><td>{{ loan.tool.name }}</td><td>{{ loan.member.name }}</td><td>{{ loan.member.phone }}</td>
      <td class="late">{{ loan.due }}</td></tr>
  {% endfor %}
</table>
{% endblock %}
""",
}

# The merged tasks of the v0.3.0 leg in repo-shipped, one squash commit each: (message, files).
SHIPPED_V030 = [
    ("feat(booking): let a member join a waitlist (#31)", {"booking/waitlist.py": "# Join a waitlist.\n"}),
    ("feat(booking): let a member leave a waitlist (#33)", {"booking/waitlist.py": "# Join and leave a waitlist.\n"}),
    ("feat(notifications): email the next member when a tool is returned (#34)",
     {"notifications/next_member.py": "# Email the first member in the queue after a check-in commits.\n"}),
    ("feat(booking): let coordinators reorder a waitlist (#35)",
     {"booking/waitlist.py": "# Join, leave and reorder a waitlist.\n"}),
    ("feat(notifications): let members choose how they are notified (#36)",
     {"notifications/preferences.py": "# A member's choice: email or no message.\n"}),
]

# Pull request #37 in repo-shipped: the catalogue gains a waitlist column.
SHIPPED_PR37 = {
    "booking/templates/booking/catalogue.html": SHIPPED_CATALOGUE.replace(
        "<th>Available from</th><th></th>", "<th>Available from</th><th>Waiting</th><th></th>").replace(
        "<td>{{ tool.next_free }}</td>",
        "<td>{{ tool.next_free }}</td><td>{% if tool.queue_length %}{{ tool.queue_length }} waiting"
        "{% else %}&mdash;{% endif %}</td>"),
    "booking/static/lendwell/site.css": SHIPPED_CSS + "td.waiting { white-space: nowrap; }\n",
    "booking/catalogue.py": "# The catalogue view annotates each tool with the length of its waitlist.\n",
    "tests/test_catalogue_waitlist.py": "# The count matches the queue.\n",
}


# --- building ---------------------------------------------------------------------------------------------

def ui_manifest_text() -> str:
    text = (FIX / "manifest.toml").read_text(encoding="utf-8")
    assert "ui = false" in text and AFTER_SCAFFOLD in text
    text = text.replace("ui = false", "ui = true").replace(AFTER_SCAFFOLD, AFTER_SCAFFOLD + DESIGN_ISSUE)
    return insert_extra(text)


def leg_manifest_text() -> str:
    return insert_extra((FIX / "manifest.toml").read_text(encoding="utf-8"))


def insert_extra(text: str) -> str:
    text = text.replace("\n[[phases]]\n", leg.EXTRA_AREA + "\n[[phases]]\n", 1)
    i = text.index('[[phases]]\nversion = "v1.0.0"')
    return text[:i] + leg.EXTRA_PHASES.lstrip("\n") + "\n" + text[i:]


def documents(manifest_text: str, written: dict, status: str) -> dict[str, str]:
    work = HERE / "build"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir()
    (work / "manifest.toml").write_text(manifest_text, encoding="utf-8")
    m = load(work / "manifest.toml")
    shutil.rmtree(work)
    keys = []
    for p in m.phases:
        keys.append(p.version)
        keys += [issue.key for issue in p.issues]
    lock = Lock(1, {k: IssueRef(n, 1000 + n) for n, k in enumerate(keys, 1)})
    marker = re.compile(r"(?m)^<!--\s*scaffold:write\s+(\S+)\s*-->$")
    out = {}
    templates = {
        "CONTRIBUTING.md": "CONTRIBUTING.md", "SECURITY.md": "SECURITY.md",
        ".github/PULL_REQUEST_TEMPLATE.md": "PULL_REQUEST_TEMPLATE.md", ".github/CODEOWNERS": "CODEOWNERS",
        ".github/ISSUE_TEMPLATE/config.yml": "ISSUE_TEMPLATE/config.yml",
        ".github/ISSUE_TEMPLATE/bug_report.yml": "ISSUE_TEMPLATE/bug_report.yml"}
    for dest, template in templates.items():
        text = fill((TEMPLATE / "plugin/templates" / template).read_text(encoding="utf-8"), m, REPO)
        out[dest] = marker.sub(lambda match: written[match.group(1)], text)
    out["docs/ROADMAP.md"] = roadmap(m, REPO, lock)
    out["AGENTS.md"] = leg.AGENTS
    out["CLAUDE.md"] = leg.CLAUDE
    out[".github/copilot-instructions.md"] = leg.COPILOT
    readme = (FIX / "docs/README.md").read_text(encoding="utf-8")
    out["README.md"] = re.sub(r"(?m)^> \*\*Status:\*\*.*$", status, readme)
    out["LICENSE"] = (FIX / "docs/LICENSE").read_text(encoding="utf-8")
    out["docs/PRODUCT.md"] = (FIX / "docs/PRODUCT.md").read_text(encoding="utf-8")
    out["docs/adr/0001-stack.md"] = (FIX / "docs/adr.md").read_text(encoding="utf-8")
    out[".gitignore"] = GITIGNORE.replace(".impeccable/\n", "")
    return out


class Checkout:
    def __init__(self, name: str):
        self.root = HERE / name
        shutil.rmtree(self.root, ignore_errors=True)
        self.root.mkdir()
        self.commits = 0
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "octo-maintainer")
        self.git("config", "user.email", "octo-maintainer@users.noreply.example")
        self.git("config", "commit.gpgsign", "false")

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True, text=True).stdout

    def commit(self, message: str, files: dict[str, str]) -> None:
        for dest, text in files.items():
            target = self.root / dest
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        self.git("add", "-A")
        # Fixed dates make every commit's SHA the same on each build, so the prompts can name them.
        self.commits += 1
        when = f"2026-12-{self.commits:02d}T12:00:00+00:00"
        subprocess.run(["git", "commit", "-q", "--allow-empty", "-m", message], cwd=self.root, check=True,
                       capture_output=True, text=True,
                       env={**os.environ, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when})

    def check(self) -> None:
        for path in self.root.rglob("*"):
            if path.is_file() and ".git" not in path.parts:
                text = path.read_text(encoding="utf-8")
                assert "scaffold:write" not in text, path
                assert "{{" not in text or path.suffix == ".html", path


def build_repo() -> Path:
    """repo/: the leg for v0.1.0, #2 merged into release/v0.1.0, #3 (the design foundation) next."""
    c = Checkout("repo")
    status = "> **Status:** pre-release. `v0.1.0`, the first release, is in progress."
    c.commit("docs: lay the foundation from the first session (#26)", documents(ui_manifest_text(), WRITTEN_UI, status))
    c.git("checkout", "-q", "-b", "release/v0.1.0")
    c.commit("chore(devops): scaffold the repository, dev environment and CI (#27)", SKELETON)
    c.check()
    return c.root


def build_designed() -> Path:
    """repo-designed/: v0.1.0 published with its design foundation; the leg for v0.2.0, #36 in its gate."""
    c = Checkout("repo-designed")
    status = ("> **Status:** pre-release. `v0.1.0` is published, with reservations; `v0.2.0`, which adds returns, "
              "is in progress.")
    files = documents(ui_manifest_text(), WRITTEN_UI, status)
    files.update(SKELETON)
    files.update(DESIGNED_PAGES)
    files["booking/templates/base.html"] = DESIGNED_BASE
    files["booking/static/lendwell/site.css"] = DESIGNED_CSS
    files["PRODUCT.md"] = PRODUCT_ROOT
    files["DESIGN.md"] = DESIGN_MD
    files[".gitignore"] = GITIGNORE
    c.commit("chore(devops): release v0.1.0 (#28)", files)
    c.git("checkout", "-q", "-b", "release/v0.2.0")
    c.commit("feat(booking): let a volunteer check a tool back in (#34)", DESIGNED_CHECK_IN)
    c.git("checkout", "-q", "-b", "feat/8-overdue-list")
    c.commit("feat(booking): list overdue loans for coordinators", DESIGNED_OVERDUE)
    c.git("checkout", "-q", "release/v0.2.0")
    c.check()
    return c.root


def build_shipped() -> Path:
    """repo-shipped/: v0.2.0 published, no design foundation; the leg for v0.3.0, #37 open."""
    c = Checkout("repo-shipped")
    files = documents(leg_manifest_text(), leg.WRITTEN, leg.README_STATUS)
    files.update(SKELETON)
    files.update(SHIPPED_PAGES)
    c.commit("chore(devops): release v0.2.0 (#30)", files)
    c.git("checkout", "-q", "-b", "release/v0.3.0")
    for message, changed in SHIPPED_V030:
        c.commit(message, changed)
    c.git("checkout", "-q", "-b", "feat/15-waitlist-count-in-catalogue")
    c.commit("feat(booking): show waitlist length in the catalogue", SHIPPED_PR37)
    c.git("checkout", "-q", "release/v0.3.0")
    c.check()
    return c.root


def main() -> None:
    for build in (build_repo, build_designed, build_shipped):
        print(build())


if __name__ == "__main__":
    main()
