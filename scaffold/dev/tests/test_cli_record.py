import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from dev.tests.helpers import make_instance
from firstsession.cli import main
from firstsession.state import load_approvals, load_lock


class Record(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.p = make_instance(Path(self.tmp.name))
        self.out, self.err = io.StringIO(), io.StringIO()
        self.quiet = contextlib.ExitStack()
        self.quiet.enter_context(contextlib.redirect_stdout(self.out))
        self.quiet.enter_context(contextlib.redirect_stderr(self.err))
    def tearDown(self): self.quiet.close(); self.tmp.cleanup()

    def test_gate_is_recorded_verbatim(self):
        self.assertEqual(main(["record", "gate", "2", "--text", "Approved, go ahead."], paths=self.p), 0)
        a = load_approvals(self.p).gates["2"]
        self.assertEqual((a.text, a.by), ("Approved, go ahead.", "octo")); self.assertRegex(a.at, r"^\d{4}-\d\d-\d\dT")

    def test_confirm_only_for_github_items(self):
        self.assertEqual(main(["record", "confirm", "G-DEPENDABOT-ALERTS", "--text", "It is on."], paths=self.p), 0)
        self.assertIn("G-DEPENDABOT-ALERTS", load_approvals(self.p).confirmations)
        self.assertEqual(main(["record", "confirm", "F-README", "--text", "fine"], paths=self.p), 2)
        self.assertEqual(main(["record", "confirm", "G-NOPE", "--text", "fine"], paths=self.p), 2)

    def test_empty_text_is_refused(self):
        self.assertEqual(main(["record", "gate", "1", "--text", "  "], paths=self.p), 2)

    def test_pr_number(self):
        self.assertEqual(main(["record", "pr", "6"], paths=self.p), 0); self.assertEqual(load_lock(self.p).pr, 6)

    def test_uninitialised(self):
        self.p.repo.unlink(); self.assertEqual(main(["record", "pr", "6"], paths=self.p), 2)


if __name__ == "__main__":
    unittest.main()
