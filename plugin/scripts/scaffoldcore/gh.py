"""The one `gh api` call. Each tool wraps it in its own client, so that scaffold-check has no way to send anything
but GET."""

import json
import re
import subprocess
from dataclasses import dataclass
from typing import Any, Callable

Runner = Callable[[list[str], str | None], tuple[int, str, str]]


class GhMissing(Exception):
    """gh is not installed."""


class GhError(Exception):
    """gh ran but returned no usable HTTP response (network, auth, a body that is not JSON)."""


@dataclass(frozen=True)
class Response:
    status: int
    data: Any

    @property
    def ok(self) -> bool:
        return 200 <= self.status < 300

    @property
    def refused(self) -> bool:
        return self.status in (401, 403)

    @property
    def message(self) -> str:
        if isinstance(self.data, dict) and "message" in self.data:
            return self.data["message"]
        return ""


def run_gh(argv: list[str], stdin: str | None) -> tuple[int, str, str]:
    done = subprocess.run(argv, input=stdin, capture_output=True, text=True, encoding="utf-8")
    return done.returncode, done.stdout, done.stderr


_STATUS_LINE = re.compile(r"HTTP/\S+ (\d{3})")
_BLANK_LINE = re.compile(r"\r?\n\r?\n")


def call(runner: Runner, method: str, target: str, body: dict | None = None) -> Response:
    """Run `gh api --include --method <method> <target>` and read the answer.

    Raises GhMissing if gh is not installed, GhError if no HTTP response came or its body is not JSON."""
    argv = ["gh", "api", "--include", "--method", method, target]
    stdin = None
    if body is not None:
        argv += ["--input", "-"]
        stdin = json.dumps(body)
    try:
        code, out, err = runner(argv, stdin)
    except FileNotFoundError as e:
        raise GhMissing("gh is not installed; install the GitHub CLI and run `gh auth login`") from e
    match = _STATUS_LINE.match(out.split("\n", 1)[0])
    if not match:
        raise GhError(err.strip() or out.strip() or f"gh exited {code} without an HTTP response")
    status = int(match.group(1))
    parts = _BLANK_LINE.split(out, 1)
    text = parts[1].strip() if len(parts) > 1 else ""
    try:
        return Response(status, json.loads(text) if text else None)
    except json.JSONDecodeError as e:
        raise GhError(f"HTTP {status}: the response body is not JSON") from e
