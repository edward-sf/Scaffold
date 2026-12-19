import os
import re
import subprocess
import sys
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WF = ROOT / ".github/workflows"
LIFECYCLE = ROOT / "plugin/templates/lifecycle/.github/workflows/pr-conventions.yml"
BASELINE = ROOT / "plugin/templates/baseline/.github/workflows"
WORKFLOW_FOLDERS = (WF, BASELINE, LIFECYCLE.parent)


def heredocs(text):                      # python bodies of `python3 - <<'PY'` blocks
    return [textwrap.dedent(b) for b in re.findall(r"python3 - <<'PY'\n(.*?)\n\s*PY\n", text, re.S)]


def verdict(script, **env):              # True if the script exits 0
    return subprocess.run([sys.executable, "-c", script], env={**os.environ, **env},
                          capture_output=True).returncode == 0


def job_ifs(text, job):                  # values of the `if:` lines set on `jobs.<job>` itself
    lines = text.splitlines()
    key = lines.index(f"  {job}:", lines.index("jobs:"))
    ifs = []
    for line in lines[key + 1:]:
        if line.strip() and not line.startswith("    "):
            break                        # the next job or top-level key ends this job's block
        if line.startswith("    if: "):
            ifs.append(line[len("    if: "):])
    return ifs


def block_keys(text, key):               # keys set directly under the top-level `key:` block
    lines = text.splitlines()
    keys = []
    for line in lines[lines.index(f"{key}:") + 1:]:
        if line.strip() and not line.startswith(" "):
            break                        # the next top-level key ends the block
        found = re.match(r"  ([\w-]+):", line)
        if found:
            keys.append(found.group(1))
    return keys


class WorkflowFiles(unittest.TestCase):
    def test_actions_are_pinned_to_commit_shas(self):
        for wf in (f for folder in WORKFLOW_FOLDERS for f in folder.glob("*.yml")):
            for line in wf.read_text().splitlines():
                if "uses:" in line:
                    self.assertRegex(line, r"uses: [\w./-]+@[0-9a-f]{40} # v\d+\.\d+\.\d+$", wf.name)

    def test_every_workflow_declares_permissions(self):
        for wf in (f for folder in WORKFLOW_FOLDERS for f in folder.glob("*.yml")):
            self.assertRegex(wf.read_text(), r"(?m)^permissions:", wf.name)

    def test_pr_conventions_titles(self):
        title_script, _, _ = heredocs(LIFECYCLE.read_text())
        for ok in ["feat(ingest): add x", "docs: establish product spec", "feat(api)!: drop v0"]:
            self.assertTrue(verdict(title_script, PR_TITLE=ok), ok)
        for bad in ["Add stuff", "feat(Ingest): x", "release: v1", "feat:x"]:
            self.assertFalse(verdict(title_script, PR_TITLE=bad), bad)

    def test_pr_conventions_branches(self):
        _, branch_script, _ = heredocs(LIFECYCLE.read_text())
        for ok in ["feat/8-stripe-adapter", "docs/first-session", "chore/sync-main-v0.3.0", "release/v0.1.0",
                   "release/v12.0.3", "dependabot/github_actions/actions/checkout-7"]:
            self.assertTrue(verdict(branch_script, HEAD_REF=ok), ok)
        for bad in ["claude/focused-goodall-ubvycr", "Feat/x", "build/x", "feat/", "main", "release/5-publish-v1.0.0",
                    "release/prepare-v0.2.0", "release/v1.0", "release/v1.0.0-rc.1"]:
            self.assertFalse(verdict(branch_script, HEAD_REF=bad), bad)

    def test_pr_conventions_bases(self):
        *_, base_script = heredocs(LIFECYCLE.read_text())
        def ok(head, base):
            return verdict(base_script, HEAD_REF=head, BASE_REF=base, DEFAULT_BRANCH="main")
        for head, base in [("feat/8-x", "release/v0.1.0"), ("docs/typo", "release/v0.1.0"),
                           ("chore/sync-main-v0.3.0", "release/v0.3.0"), ("release/v0.1.0", "main"),
                           ("docs/first-session", "main"), ("dependabot/npm/x", "main")]:
            self.assertTrue(ok(head, base), (head, base))
        for head, base in [("feat/8-x", "main"), ("docs/typo", "main"), ("release/v0.1.0", "release/v0.2.0"),
                           ("docs/first-session", "release/v0.1.0"), ("feat/8-x", "release/next")]:
            self.assertFalse(ok(head, base), (head, base))

    def test_secret_scan_runs_on_release_branches(self):
        text = (BASELINE / "secret-scan.yml").read_text()
        self.assertRegex(text, r'pull_request:\n\s+branches: \[main, "release/\*\*"\]')
        self.assertRegex(text, r"push:\n\s+branches: \[main\]")

    def test_required_check_names_exist_as_jobs(self):
        self.assertIn("name: PR Conventions", LIFECYCLE.read_text())
        self.assertIn("name: Secret scan", (BASELINE / "secret-scan.yml").read_text())

    def test_the_repository_s_own_workflows(self):
        tests = (WF / "tests.yml").read_text()
        self.assertEqual(job_ifs(tests, "tool-tests"), [])           # no condition on the repository being a template
        self.assertEqual(block_keys(tests, "on"), ["pull_request"])
        self.assertNotIn("branches", tests)                          # every pull request, whatever its base
        self.assertIn("    name: Tool tests", tests)
        self.assertIn("run: dev/run-tests", tests)
        self.assertEqual(sorted(f.name for f in WF.glob("*.yml")),
                         ["codeql.yml", "pr-conventions.yml", "secret-scan.yml", "tests.yml"])

    def test_the_pr_conventions_workflow_is_the_general_form(self):
        """The title and head-branch steps only: no release branches, and no check of the base branch. It is not
        held equal to the template's copy, which may change on its own."""
        conventions = (WF / "pr-conventions.yml").read_text()
        for step in ("Validate PR title (Conventional Commits)", "Validate head branch naming convention"):
            self.assertIn(f"      - name: {step}\n", conventions)
        self.assertNotIn("release/", conventions)
        self.assertNotIn("Validate base branch", conventions); self.assertNotIn("BASE_REF", conventions)

    def test_the_agent_guide_and_claude_md(self):
        agents = (ROOT / "AGENTS.md").read_text()
        self.assertNotIn("scaffold:banner", agents)
        self.assertNotIn("First session", agents)
        self.assertIn("dev/README.md", agents)
        self.assertEqual((ROOT / "CLAUDE.md").read_text().splitlines(), ["@AGENTS.md"])


if __name__ == "__main__":
    unittest.main()
