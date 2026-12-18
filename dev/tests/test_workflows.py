import tempfile
import unittest
from pathlib import Path

from scaffoldcore.workflows import job_names, runs_on_release_pull_requests


class Workflows(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); self.root = Path(tmp.name)
        (self.root / ".github/workflows").mkdir(parents=True)

    def write(self, name, text): (self.root / ".github/workflows" / name).write_text(text)

    def on(self, block, name="scan.yml"):
        self.write(name, f"name: Scan\n\n{block}\npermissions:\n  contents: read\n\njobs:\n  scan:\n    name: Secret scan\n"
                         "    runs-on: ubuntu-latest\n")
        return runs_on_release_pull_requests(self.root, "Secret scan")

    def test_job_names_are_every_name_line_at_any_depth_without_quotes(self):
        self.write("a.yml", "name: One\njobs:\n  a:\n    name: \"Two\"\n    steps:\n      - name: 'Three'\n")
        self.write("b.yaml", "name: Four  # a comment\n")
        self.write("c.txt", "name: Ignored\n")
        self.assertEqual(job_names(self.root), {"One", "Two", "Three", "Four"})

    def test_there_may_be_no_workflows(self):
        (self.root / ".github/workflows").rmdir()
        self.assertEqual(job_names(self.root), set())
        self.assertEqual(runs_on_release_pull_requests(self.root, "Secret scan"), (None, None))

    def test_the_file_is_the_one_that_holds_the_job(self):
        self.assertEqual(self.on("on: pull_request\n"), (True, ".github/workflows/scan.yml"))

    def test_forms_with_no_branches_filter_run_on_every_pull_request(self):
        for block in ("on: pull_request\n", "on: [push, pull_request]\n", 'on: ["pull_request"]\n',
                      "on:\n  - push\n  - pull_request\n",
                      "on:\n  pull_request:\n", "on:\n  push:\n  pull_request:\n    types: [opened]\n",
                      "on:\n  pull_request: # always\n"):
            with self.subTest(block):
                self.assertEqual(self.on(block)[0], True)

    def test_a_workflow_without_a_pull_request_trigger_does_not_run(self):
        for block in ("on: push\n", "on: [push, workflow_dispatch]\n", "on:\n  push:\n    branches: [main]\n",
                      "on:\n  pull_request_target:\n"):
            with self.subTest(block):
                self.assertEqual(self.on(block)[0], False)

    def test_a_branches_list_must_match_release_v0_0_0(self):
        for pattern, matches in (("main", False), ('"release/**"', True), ("'release/*'", True), ("release/v0.0.0", True),
                                 ('"**"', True), ("release/v*", True), ("release/v1.*", False), ('"*"', False),
                                 ('"*/*/*"', False), ("releases/**", False), ('"release/v?.0.0"', None),
                                 ('"release/v[0-9].0.0"', None)):
            with self.subTest(pattern):
                self.assertEqual(self.on(f"on:\n  pull_request:\n    branches: [main, {pattern}]\n")[0], matches)
                self.assertEqual(self.on(f"on:\n  pull_request:\n    branches:\n      - main\n      - {pattern}\n")[0],
                                 matches)
                self.assertEqual(self.on(f"on:\n  pull_request:\n    branches:\n    - {pattern}\n")[0], matches)

    def test_a_single_pattern_is_a_list_of_one(self):
        self.assertEqual(self.on("on:\n  pull_request:\n    branches: main\n")[0], False)
        self.assertEqual(self.on('on:\n  pull_request:\n    branches: "**"\n')[0], True)

    def test_what_it_cannot_read_is_none_and_never_true(self):
        for block in ("on:\n  pull_request:\n    branches-ignore: [main]\n",
                      "on:\n  pull_request:\n    branches: [main]\n    paths: ['src/**']\n",
                      "on:\n  pull_request:\n    paths-ignore: ['docs/**']\n",
                      "on: {pull_request: {branches: [main]}}\n",
                      "on:\n  pull_request:\n    branches: [main, '!release/**']\n",
                      "on:\n  pull_request:\n    branches: *anchor\n",
                      "on:\n  pull_request:\n    branches: |\n      release/**\n",
                      "on: [pull_request\n",
                      "triggers: pull_request\n"):
            with self.subTest(block):
                self.assertEqual(self.on(block)[0], None)

    def test_the_job_may_be_in_another_file_than_the_first(self):
        self.write("a.yml", "name: A\non: push\n")
        self.write("b.yml", "on: pull_request\njobs:\n  s:\n    name: Secret scan\n")
        self.assertEqual(runs_on_release_pull_requests(self.root, "Secret scan"), (True, ".github/workflows/b.yml"))

    def test_the_workflow_name_alone_does_not_hold_the_job_in_another_file(self):
        self.write("a.yml", "name: Secret scan\non: push\n")
        self.assertEqual(runs_on_release_pull_requests(self.root, "Secret scan"), (False, ".github/workflows/a.yml"))


if __name__ == "__main__":
    unittest.main()
