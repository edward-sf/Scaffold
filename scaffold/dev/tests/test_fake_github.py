import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from dev.fake_github import FakeGitHub
from firstsession.github import GhError


class Fake(unittest.TestCase):
    def test_issues_get_sequential_numbers_and_ids(self):
        f = FakeGitHub()
        self.assertEqual(f.handle("POST", "issues", {"title": "a"})[1]["number"], 1)
        s, d = f.handle("POST", "issues", {"title": "b"})
        self.assertEqual((s, d["number"], d["id"]), (201, 2, 1002))

    def test_sub_issue_links_by_id(self):
        f = FakeGitHub(); f.handle("POST", "issues", {"title": "epic"}); f.handle("POST", "issues", {"title": "sub"})
        self.assertEqual(f.handle("POST", "issues/1/sub_issues", {"sub_issue_id": 1002})[0], 201)
        self.assertEqual([i["number"] for i in f.handle("GET", "issues/1/sub_issues", None)[1]], [2])

    def test_pull_requests_appear_in_the_issue_listing(self):
        f = FakeGitHub(); f.handle("POST", "milestones", {"title": "v1.0.0", "description": "d"})
        f.add_pull(9, "Reserve a tool", "docs/x", milestone=1)
        self.assertIn("pull_request", f.handle("GET", "issues?milestone=1&state=all&per_page=100&page=1", None)[1][0])

    def test_non_admin_cannot_see_settings(self):
        d = FakeGitHub(admin=False).handle("GET", "", None)[1]
        self.assertIsNone(d["allow_squash_merge"]); self.assertIsNone(d["security_and_analysis"])

    def test_private_repo_without_paid_security(self):
        f = FakeGitHub(private=True)
        s, d = f.handle("PATCH", "", {"security_and_analysis": {"secret_scanning": {"status": "enabled"}}})
        self.assertEqual((s, d["message"]), (422, "Secret scanning is not available for this repository."))
        self.assertEqual(f.handle("GET", "code-scanning/alerts?per_page=1", None)[0], 403)

    def test_patching_private_changes_what_a_read_reports(self):
        f = FakeGitHub()
        self.assertEqual(f.handle("PATCH", "", {"private": True})[0], 200)
        self.assertTrue(f.private)
        self.assertTrue(f.handle("GET", "", None)[1]["private"])
        self.assertNotIn("private", f.repo_settings)

    def test_fail_after_counts_successes_from_when_it_is_set(self):
        f = FakeGitHub(); f.handle("POST", "issues", {"title": "seed"})
        f.fail_after[("POST", "issues")] = 2
        f.handle("POST", "issues", {"title": "a"})
        f.calls.clear()
        f.handle("POST", "issues", {"title": "b"})
        with self.assertRaises(GhError):
            f.handle("POST", "issues", {"title": "c"})
        with self.assertRaises(GhError):
            f.handle("POST", "issues", {"title": "d"})
        self.assertEqual(sorted(f.issues), [1, 2, 3])
        f.fail_after.clear()
        self.assertEqual(f.handle("POST", "issues", {"title": "e"})[0], 201)

    def test_fail_after_ignores_requests_that_did_not_succeed(self):
        f = FakeGitHub(); f.fail_after[("POST", "issues")] = 1
        self.assertEqual(f.handle("POST", "issues", {})[0], 422)
        f.refuse.add(("POST", "issues"))
        self.assertEqual(f.handle("POST", "issues", {"title": "a"})[0], 403)
        f.refuse.clear()
        self.assertEqual(f.handle("POST", "issues", {"title": "a"})[0], 201)
        with self.assertRaises(GhError):
            f.handle("POST", "issues", {"title": "b"})

    def test_every_assignment_to_fail_after_starts_a_fresh_count(self):
        key = ("POST", "issues")
        f = FakeGitHub(); f.fail_after[key] = 1
        self.assertEqual(f.handle("POST", "issues", {"title": "a"})[0], 201)
        f.fail_after.clear(); f.fail_after[key] = 1
        self.assertEqual(f.handle("POST", "issues", {"title": "b"})[0], 201)
        f.fail_after[key] = 1
        self.assertEqual(f.handle("POST", "issues", {"title": "c"})[0], 201)
        with self.assertRaises(GhError):
            f.handle("POST", "issues", {"title": "d"})
        del f.fail_after[key]
        self.assertEqual(f.handle("POST", "issues", {"title": "e"})[0], 201)

    def test_a_request_that_raised_is_not_counted(self):
        f = FakeGitHub(); f.fail_after[("POST", "issues")] = 1; f.fail_after[("POST", "")] = 0
        with self.assertRaises(GhError):
            f.handle("POST", "issues", {"title": "a"})
        f.fail_after.pop(("POST", ""))
        self.assertEqual(f.handle("POST", "issues", {"title": "b"})[0], 201)
        with self.assertRaises(GhError):
            f.handle("POST", "issues", {"title": "c"})

    def test_a_not_found_is_not_counted(self):
        f = FakeGitHub(); f.handle("POST", "issues", {"title": "a"})
        f.fail_after[("PATCH", "issues")] = 1
        self.assertEqual(f.handle("PATCH", "issues/99", {"title": "x"})[0], 404)
        self.assertEqual(f.handle("PATCH", "issues/1", {"title": "b"})[0], 200)
        with self.assertRaises(GhError):
            f.handle("PATCH", "issues/1", {"title": "c"})

    def test_dump_and_load_round_trip(self):
        f = FakeGitHub(); f.handle("POST", "issues", {"title": "a"})
        self.assertEqual(FakeGitHub.load(f.dump()).issues[1]["title"], "a")

    def test_shim_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            state = Path(d) / "s.json"; state.write_text(json.dumps(FakeGitHub().dump()))
            shim = Path(__file__).resolve().parents[1] / "fakegh/gh"
            out = subprocess.run([str(shim), "api", "--include", "--method", "POST", "repos/octo/demo/issues", "--input", "-"],
                                 input='{"title":"a"}', text=True, capture_output=True, env={**os.environ, "FAKE_GH_STATE": str(state)})
            self.assertTrue(out.stdout.startswith("HTTP/1.1 201"))
            self.assertEqual(FakeGitHub.load(json.loads(state.read_text())).issues[1]["title"], "a")

    def test_shim_carries_the_fail_after_count_between_calls(self):
        with tempfile.TemporaryDirectory() as d:
            f = FakeGitHub(); f.handle("POST", "issues", {"title": "seed"})
            f.fail_after[("POST", "issues")] = 1
            state = Path(d) / "s.json"; state.write_text(json.dumps(f.dump()))
            shim = Path(__file__).resolve().parents[1] / "fakegh/gh"
            argv = [str(shim), "api", "--include", "--method", "POST", "repos/octo/demo/issues", "--input", "-"]
            env = {**os.environ, "FAKE_GH_STATE": str(state)}
            first = subprocess.run(argv, input='{"title":"a"}', text=True, capture_output=True, env=env)
            second = subprocess.run(argv, input='{"title":"b"}', text=True, capture_output=True, env=env)
            self.assertTrue(first.stdout.startswith("HTTP/1.1 201"))
            self.assertEqual((second.returncode, second.stdout), (1, ""))
            self.assertEqual(sorted(FakeGitHub.load(json.loads(state.read_text())).issues), [1, 2])


if __name__ == "__main__":
    unittest.main()
