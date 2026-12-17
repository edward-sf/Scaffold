"""The script's only door to GitHub: `gh api` GET calls under repos/{owner}/{repo}."""

import json
import re
import subprocess
from dataclasses import dataclass
from typing import Any, Callable
from urllib.parse import urlencode

Runner = Callable[[list[str], str | None], tuple[int, str, str]]

PER_PAGE = 100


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


def run_gh(argv: list[str], stdin: str | None) -> tuple[int, str, str]:
    done = subprocess.run(argv, input=stdin, capture_output=True, text=True, encoding="utf-8")
    return done.returncode, done.stdout, done.stderr


_STATUS_LINE = re.compile(r"HTTP/\S+ (\d{3})")
_BLANK_LINE = re.compile(r"\r?\n\r?\n")


class GitHub:
    def __init__(self, owner: str, name: str, runner: Runner | None = None):
        self.owner = owner
        self.name = name
        self.runner = runner or run_gh

    def get(self, path: str, params: dict[str, str] | None = None) -> Response:
        """GET repos/{owner}/{name}/{path}. Raises GhMissing if gh is not installed, GhError if no answer came."""
        target = f"repos/{self.owner}/{self.name}" + (f"/{path}" if path else "")
        if params:
            target += "?" + urlencode(params)
        try:
            code, out, err = self.runner(["gh", "api", "--include", "--method", "GET", target], None)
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

    def get_all(self, path: str, params: dict[str, str] | None = None, key: str | None = None) -> Response:
        """GET every page of a list, which is the answer itself or, given `key`, the list under that key of an object.
        The first answer that does not hold a list of items is returned as it is."""
        items: list = []
        page = 1
        while True:
            r = self.get(path, {**(params or {}), "per_page": str(PER_PAGE), "page": str(page)})
            if key is not None and r.ok and isinstance(r.data, dict) and isinstance(r.data.get(key), list):
                r = Response(r.status, r.data[key])
            if not r.ok or not isinstance(r.data, list):
                return r
            items.extend(r.data)
            if len(r.data) < PER_PAGE:
                return Response(r.status, items)
            page += 1


RETRY = "check `gh auth status` and the network, then run the check again"
SHAPE = ("GitHub's answer was not in the expected form; run the check again, and if it happens again, look at that "
         "item on GitHub by hand")


class Remedied(str):
    """A message about something unread that already ends with what to do about it."""


def retry(message: str) -> Remedied:
    """`message`, about a call that failed (the network, authentication, an error status), with what to do."""
    return Remedied(f"{message}; {RETRY}")


def shaped(message: str) -> Remedied:
    """`message`, about an answer of the wrong shape, with what to do."""
    return message if isinstance(message, Remedied) else Remedied(f"{message}; {SHAPE}")


def read(gh: GitHub, path: str, what: str, params: dict[str, str] | None = None, *, every_page: bool = False,
         key: str | None = None) -> tuple[Any, str | None]:
    """(the answer's data, None), or (None, why it could not be read). An empty body reads as `None` data."""
    try:
        r: Response = gh.get_all(path, params, key) if every_page else gh.get(path, params)
    except (GhMissing, GhError) as e:
        return None, (Remedied(f"could not read {what}: {e}") if isinstance(e, GhMissing)
                      else retry(f"could not read {what}: {e}"))
    if not r.ok:
        return None, retry(f"could not read {what}: GitHub answered HTTP {r.status}")
    return r.data, None
