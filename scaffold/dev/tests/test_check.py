import contextlib
import io
import os
import re
import tempfile
import unittest
import unittest.mock
from pathlib import Path

from dev.tests.helpers import REPO, AppliedInstance, client
from firstsession.check import Result, Status, blocking, exit_code, run
from firstsession.cli import main
from firstsession.deliverables import DELIVERABLES
from firstsession.report import markdown, summary, text

_ROW = re.compile(r"(?m)^\| (?:" + "|".join(re.escape(s.value) for s in Status) + r") \|")


class Check(AppliedInstance, unittest.TestCase):
    def test_one_result_per_deliverable_in_order(self):
        self.assertEqual([r.id for r in run(self.p, client(self.fake))], [d.id for d in DELIVERABLES])

    def test_gates(self):
        ids = {r.id: r.status for r in run(self.p, client(self.fake))}
        self.assertEqual((ids["P-GATE-1"], ids["P-GATE-2"]), (Status.FAIL, Status.PASS))

    def test_confirmation_upgrades_only_unverified(self):
        self.fake.refuse.add(("GET", "vulnerability-alerts")); self.fake.labels.pop("epic")
        main(["record", "confirm", "G-DEPENDABOT-ALERTS", "--text", "It is on."], paths=self.p)
        main(["record", "confirm", "G-LABELS", "--text", "Trust me."], paths=self.p)
        ids = {r.id: r for r in run(self.p, client(self.fake))}
        self.assertEqual(ids["G-DEPENDABOT-ALERTS"].status, Status.CONFIRMED)
        self.assertIn("It is on.", ids["G-DEPENDABOT-ALERTS"].detail)
        self.assertEqual(ids["G-LABELS"].status, Status.FAIL)

    def test_exit_code_and_blocking(self):
        r = [Result("F-README", Status.PASS, ""), Result("G-RULESET", Status.UNVERIFIED, "x"), Result("G-PR", Status.NOT_AVAILABLE, "y")]
        self.assertEqual((exit_code(r), [b.id for b in blocking(r)]), (0, ["G-RULESET"]))
        self.assertEqual(exit_code(r + [Result("F-ADR", Status.FAIL, "z")]), 1)

    def test_summary_and_reports(self):
        r = [Result("F-README", Status.PASS, ""), Result("F-ADR", Status.FAIL, "no section: review"),
             Result("G-RULESET", Status.UNVERIFIED, "x"), Result("G-LABELS", Status.CONFIRMED, 'octo: "ok"')]
        self.assertEqual(summary(r), "1 passed, 1 failed, 0 not available, 1 unverified, 1 confirmed by owner")
        t = text(r, REPO); self.assertIn("Stack decision (ADR-0001) — no section: review", t); self.assertIn("Summary: 1 passed", t)
        self.assertEqual(len(_ROW.findall(markdown(r, REPO))), 4)          # one table row per result

    def test_cli_check(self):
        with tempfile.TemporaryDirectory() as d:
            step = Path(d) / "summary.md"
            with unittest.mock.patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": str(step)}), contextlib.redirect_stdout(io.StringIO()) as out:
                code = main(["check", "--pr", "6"], paths=self.p, runner=self.fake.runner)
            self.assertEqual(code, 1); self.assertIn("P-GATE-1", out.getvalue())
            self.assertIn("### First-session readiness", step.read_text())


if __name__ == "__main__":
    unittest.main()
