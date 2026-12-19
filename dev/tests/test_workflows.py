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
        self.write(name, f"name: Scan\n\n{block}\npermissions:\n  contents: read\n\njobs:\n  scan:\n"
                         "    name: Secret scan\n"
                         "    runs-on: ubuntu-latest\n")
        return runs_on_release_pull_requests(self.root, "Secret scan")

    def test_job_names_are_the_jobs_own_names_or_their_keys_and_nothing_else(self):
        self.write("a.yml", "name: One\njobs:\n  a:\n    name: \"Two\"\n    runs-on: x\n    steps:\n"
                            "      - name: 'Three'\n        run: x\n  b:\n    runs-on: x\n    steps:\n"
                            "      - name: Five\n"
                            "  c:\n    name: Six  # a comment\n")
        self.write("b.yaml", "name: Four\njobs:\n  d:\n    name: Seven\n")
        self.write("c.txt", "name: Ignored\njobs:\n  e:\n    name: Ignored\n")
        self.write("d.yml", "name: Eight\n")
        self.assertEqual(job_names(self.root), {"Two", "b", "Six", "Seven"})

    def test_a_jobs_block_it_cannot_read_adds_nothing(self):
        self.write("a.yml", "jobs: {a: {name: Nine}}\n")
        self.assertEqual(job_names(self.root), set())

    def test_a_step_or_workflow_named_like_the_job_is_not_the_job(self):
        self.write("a.yml", "name: Secret scan\non: pull_request\njobs:\n  scan:\n    name: Gitleaks\n"
                            "    steps:\n      - name: Secret scan\n")
        self.assertNotIn("Secret scan", job_names(self.root))
        self.assertEqual(runs_on_release_pull_requests(self.root, "Secret scan"), (None, None))

    def test_there_may_be_no_workflows(self):
        (self.root / ".github/workflows").rmdir()
        self.assertEqual(job_names(self.root), set())
        self.assertEqual(runs_on_release_pull_requests(self.root, "Secret scan"), (None, None))

    def test_the_file_is_the_one_that_holds_the_job(self):
        self.assertEqual(self.on("on: pull_request\n"), (True, ".github/workflows/scan.yml"))

    def test_forms_with_no_branches_filter_run_on_every_pull_request(self):
        for block in ("on: pull_request\n", "on: [push, pull_request]\n", 'on: ["pull_request"]\n',
                      "on:\n  - push\n  - pull_request\n",
                      "on:\n  pull_request:\n",
                      "on:\n  push:\n  pull_request:\n    types: [opened, synchronize, reopened]\n",
                      "on:\n  pull_request:\n    types:\n      - opened\n      - synchronize\n",
                      "on:\n  pull_request: # always\n"):
            with self.subTest(block):
                self.assertEqual(self.on(block)[0], True)

    def test_a_workflow_without_a_pull_request_trigger_does_not_run(self):
        for block in ("on: push\n", "on: [push, workflow_dispatch]\n", "on:\n  push:\n    branches: [main]\n",
                      "on:\n  pull_request_target:\n"):
            with self.subTest(block):
                self.assertEqual(self.on(block)[0], False)

    def test_a_branches_list_must_match_release_v0_0_0(self):
        for pattern, matches in (("main", False), ('"release/**"', True), ("'release/*'", True),
                                 ("release/v0.0.0", True),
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

    def test_a_types_filter_must_hold_opened_and_synchronize(self):
        for types in ("[closed]", "[opened]", "[synchronize]", "[opened, closed]", "[opened, synchronize", "closed"):
            with self.subTest(types):
                self.assertEqual(self.on(f"on:\n  pull_request:\n    types: {types}\n")[0], None)
        self.assertEqual(self.on('on:\n  pull_request:\n    types: [synchronize, "opened", closed]\n')[0], True)

    def test_a_body_under_pull_request_that_was_not_read_is_none(self):
        for body in ("    - foo\n", "    branches: [main]\n    branches: ['release/**']\n", "    colour: red\n",
                     "    branches: ['**']\n    - stray\n", "    branches: ['**']\n    types:\n      nested: x\n"):
            with self.subTest(body):
                self.assertEqual(self.on(f"on:\n  pull_request:\n{body}")[0], None)

    def test_a_file_github_would_refuse_is_not_understood(self):
        jobs = "jobs:\n  scan:\n    name: Secret scan\n"
        for text in ("on: pull_request\n" + jobs.replace("  scan", "\tscan"),
                     "on: pull_request\non: push\n" + jobs,
                     "on: pull_request\n" + jobs + jobs,
                     "on: pull_request\njobs:\n  scan:\n    name: Other\n  scan:\n    name: Secret scan\n"):
            with self.subTest(text):
                self.write("a.yml", text)
                self.assertEqual(job_names(self.root), set())
                self.assertEqual(runs_on_release_pull_requests(self.root, "Secret scan"), (None, None))

    def test_a_name_that_is_a_block_scalar_or_an_alias_is_not_read(self):
        for value in (">", "|", "*alias", "&anchor x"):
            with self.subTest(value):
                self.write("a.yml", f"jobs:\n  scan:\n    name: {value}\n  other:\n    name: Fine\n")
                self.assertEqual(job_names(self.root), {"Fine"})

    def test_a_repeated_pull_request_key_is_none(self):
        self.assertEqual(self.on("on:\n  pull_request:\n  pull_request:\n    branches: ['**']\n")[0], None)


if __name__ == "__main__":
    unittest.main()
