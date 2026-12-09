"""Required sections of the written documents, recognised by heading keywords so that wording may vary.

Only ATX headings outside fenced code blocks count. A keyword matches a heading case-insensitively and must not
be preceded or followed by a letter. A section runs to the next heading of the same or a higher level, its
subsections included, and is present only if it holds a non-blank line that is not a heading.
"""

from __future__ import annotations

import re
from collections.abc import Mapping

REQUIRED: dict[str, dict[str, tuple[str, ...]]] = {
    "product": {
        "problem": ("problem", "pain", "why"),
        "users": ("user", "users", "audience", "customer", "customers", "who"),
        "scope": ("model", "scope", "strategy", "edition", "editions", "includes"),
        "guarantees": ("guarantee", "guarantees", "invariant", "invariants", "non-negotiable", "principle",
                       "principles"),
        "architecture": ("architecture", "data model", "design"),
        "non-goals": ("non-goal", "non-goals", "out of scope", "not building"),
    },
    "adr": {
        "context": ("context", "background"),
        "decision": ("decision",),
        "alternatives": ("alternative", "alternatives", "considered", "rejected", "options"),
        "consequences": ("consequence", "consequences", "trade-off", "trade-offs", "tradeoffs"),
        "review": ("review", "challenge"),
    },
    "agents": {
        "architecture": ("architecture", "boundary", "boundaries"),
        "invariants": ("invariant", "invariants", "non-negotiable", "guarantees"),
        "discipline": ("discipline", "codegen", "hygiene", "verification", "engineering", "conventions"),
        "workflow": ("git", "branch", "branching", "pull request"),
    },
    "readme": {
        "why": ("why", "problem", "motivation", "about"),
        "architecture": ("architecture",),
        "capabilities": ("capability", "capabilities", "features", "scope"),
        "stack": ("stack", "technology", "technologies", "built with"),
        "documentation": ("documentation", "docs"),
        "license": ("license", "licence"),
    },
}

_HEADING = re.compile(r" {0,3}(#{1,6})(?:[ \t]+(.*))?")
_FENCE = re.compile(r" {0,3}(`{3,}|~{3,})(.*)")
_LETTER = r"[^\W\d_]"


def missing_sections(markdown: str, required: Mapping[str, tuple[str, ...]]) -> list[str]:
    """The keys of `required`, in order, that no heading with content matches."""
    lines = markdown.splitlines()
    headings = _headings(lines)
    heading_lines = {i for i, _, _ in headings}
    written = []
    for k, (i, level, text) in enumerate(headings):
        end = next((j for j, other, _ in headings[k + 1:] if other <= level), len(lines))
        if any(lines[n].strip() and n not in heading_lines for n in range(i + 1, end)):
            written.append(text)
    return [key for key, words in required.items() if not any(_matches(text, words) for text in written)]


def _headings(lines: list[str]) -> list[tuple[int, int, str]]:
    """(line index, level, text) of every ATX heading outside fenced code blocks."""
    found: list[tuple[int, int, str]] = []
    fence = ""
    for i, line in enumerate(lines):
        f = _FENCE.match(line)
        if fence:
            if f and f.group(1)[0] == fence[0] and len(f.group(1)) >= len(fence) and not f.group(2).strip():
                fence = ""
        elif f and not (f.group(1)[0] == "`" and "`" in f.group(2)):    # a backtick fence's info has no backtick
            fence = f.group(1)
        elif h := _HEADING.fullmatch(line):
            found.append((i, len(h.group(1)), h.group(2) or ""))
    return found


def _matches(heading: str, words: tuple[str, ...]) -> bool:
    return any(re.search(rf"(?<!{_LETTER}){re.escape(w)}(?!{_LETTER})", heading, re.IGNORECASE) for w in words)
