"""scaffoldcore.gh: the one `gh api` call both tools make."""

import unittest

from scaffoldcheck.github import GitHub
from scaffoldcore import gh


class Call(unittest.TestCase):
    def test_a_missing_gh_says_how_to_get_it(self):
        def runner(argv, stdin):
            raise FileNotFoundError
        with self.assertRaisesRegex(gh.GhMissing, "install the GitHub CLI"):
            gh.call(runner, "GET", "repos/octo/demo")

    def test_the_call_reads_the_status_and_the_body(self):
        seen = []
        def runner(argv, stdin):
            seen.append((argv, stdin))
            return 0, 'HTTP/2 403\r\n\r\n{"message": "no"}', ""
        r = gh.call(runner, "POST", "repos/octo/demo/x", {"a": 1})
        self.assertEqual((r.status, r.ok, r.refused, r.message), (403, False, True, "no"))
        self.assertEqual(seen, [(["gh", "api", "--include", "--method", "POST", "repos/octo/demo/x", "--input", "-"],
                                 '{"a": 1}')])

    def test_an_answer_without_an_http_response_is_an_error(self):
        with self.assertRaises(gh.GhError):
            gh.call(lambda argv, stdin: (1, "", "boom"), "GET", "repos/octo/demo")

    def test_the_check_s_client_only_ever_sends_get(self):
        seen = []
        def runner(argv, stdin):
            seen.append(argv[argv.index("--method") + 1])
            return 0, "HTTP/2 200\n\n[]", ""
        client = GitHub("octo", "demo", runner)
        client.get("pulls")
        client.get_all("issues")
        self.assertEqual(set(seen), {"GET"})
        self.assertFalse(hasattr(client, "request"))

    def test_both_tools_use_the_one_definition(self):
        from firstsession import github as first
        from scaffoldcheck import github as check
        for name in ("Runner", "GhMissing", "GhError", "Response", "run_gh"):
            self.assertIs(getattr(first, name), getattr(gh, name))
            self.assertIs(getattr(check, name), getattr(gh, name))


if __name__ == "__main__":
    unittest.main()
