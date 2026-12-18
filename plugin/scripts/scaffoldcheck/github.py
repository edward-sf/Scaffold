"""The script's only door to GitHub: `gh api` GET calls under repos/{owner}/{repo}."""

from typing import Any
from urllib.parse import urlencode

from scaffoldcore.gh import GhError, GhMissing, Response, Runner, call, run_gh

PER_PAGE = 100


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
        return call(self.runner, "GET", target)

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
