# ADR-0001: Python's standard library only

- **Status:** Accepted
- **Date:** 2026-12-17

## Decision

Wordcount is written in Python 3.11 or later and uses nothing outside its standard library, so that anyone can install it and nothing needs auditing but its own code.

## Consequences

- No dependency to update or audit.
- No interface: callers import `wordcount`.
