"""The tool's only door to GitHub: `gh api` calls under repos/{owner}/{repo}."""

from urllib.parse import urlencode

from scaffoldcore.gh import GhError, GhMissing, Response, Runner, call, run_gh

__all__ = ["GhError", "GhMissing", "GitHub", "Response", "Runner", "run_gh"]

PER_PAGE = 100


class GitHub:
    def __init__(self, owner: str, repo: str, runner: Runner = run_gh):
        self.owner = owner
        self.repo = repo
        self.runner = runner

    def request(self, method: str, path: str, body: dict | None = None) -> Response:
        target = f"repos/{self.owner}/{self.repo}" + (f"/{path}" if path else "")
        return call(self.runner, method, target, body)

    def get_all(self, path: str, params: dict[str, str] | None = None) -> Response:
        items: list = []
        page = 1
        while True:
            query = urlencode({**(params or {}), "per_page": str(PER_PAGE), "page": str(page)})
            r = self.request("GET", f"{path}?{query}")
            if not r.ok or not isinstance(r.data, list):
                return r
            items.extend(r.data)
            if len(r.data) < PER_PAGE:
                return Response(r.status, items)
            page += 1
