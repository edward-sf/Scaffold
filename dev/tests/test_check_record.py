import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "plugin/scripts"))
from scaffoldcheck import record  # noqa: E402
from scaffoldcore import agentsmd  # noqa: E402


HEADER = "| Round | Commit | Must fix | Should fix | Nice to have | Left out | Clean |"


class Record(unittest.TestCase):
    def test_tiers_and_version(self):
        agents = ("# G\n\nWorkflow conventions: Scaffold 2\n- **Task tier:** `PR Conventions`, `Secret scan`\n"
                  "- **Release tier:** `PR Conventions`, `Secret scan`, `Test (macOS)`\n")
        self.assertEqual(agentsmd.conventions_version(agents), 2)
        self.assertEqual(agentsmd.parse_tiers(agents)["release"], ["PR Conventions", "Secret scan", "Test (macOS)"])
        self.assertIsNone(agentsmd.parse_tiers("# G\n- **Task tier:** `A`\n"))
        self.assertIsNone(agentsmd.conventions_version("```\nWorkflow conventions: Scaffold 2\n```\n"))

    def test_a_tier_line_with_prose_after_the_list_is_malformed(self):
        agents = ("- **Task tier:** `PR Conventions` and `Secret scan`, required on pull requests into a release "
                  "branch by the `Protect release branches` ruleset.\n- **Release tier:** `A`, `B` and `C`\n")
        self.assertIsNone(agentsmd.parse_tiers(agents))
        self.assertEqual(agentsmd.read_tier(agents, "release"), (["A", "B", "C"], None))

    def test_tier_lines_inside_fenced_code_are_ignored(self):
        agents = "~~~\n- **Task tier:** `A`\n- **Release tier:** `A`\n~~~\n"
        self.assertIsNone(agentsmd.parse_tiers(agents))

    def test_the_version_line_must_stand_alone(self):
        self.assertIsNone(agentsmd.conventions_version("See Workflow conventions: Scaffold 2 here\n"))
        self.assertEqual(agentsmd.conventions_version("Workflow conventions: Scaffold 12\n"), 12)
        self.assertIsNone(agentsmd.conventions_version("# G\n"))

    def test_a_tier_line_has_one_exact_form(self):
        for tail in ("`A`, `B`", "`A` and `B`", "`A`, `B` and `C`", "`A`"):
            with self.subTest(tail):
                self.assertIsNotNone(agentsmd.read_tier(f"- **Task tier:** {tail}\n", "task")[0])
        for tail in ("`A`, `B`; `C`", "`A` plus `B`", "`A` & `B`", "`A`, `B`, required by `X`", "`A`, and `B`",
                     "`A`,`B`", "A, B", "`A`, `B`.", ""):
            with self.subTest(tail):
                names, problem = agentsmd.read_tier(f"- **Task tier:** {tail}\n", "task")
                self.assertIsNone(names)
                self.assertIn(f"- **Task tier:** {tail}", problem)

    def test_a_malformed_line_gives_no_partial_list(self):
        agents = "- **Task tier:** `A`\n- **Release tier:** `A`, `B`; `Test`\n"
        self.assertIsNone(agentsmd.parse_tiers(agents))
        self.assertEqual(agentsmd.read_tier(agents, "task"), (["A"], None))

    def test_two_tier_lines_or_two_version_lines_are_a_problem(self):
        agents = "- **Task tier:** `A`\n- **Task tier:** `B`\n- **Release tier:** `A`\n"
        self.assertIsNone(agentsmd.parse_tiers(agents))
        names, problem = agentsmd.read_tier(agents, "task")
        self.assertIsNone(names)
        self.assertIn("2 task tier lines", problem)
        both = "Workflow conventions: Scaffold 1\nWorkflow conventions: Scaffold 2\n"
        self.assertIsNone(agentsmd.conventions_version(both))
        self.assertEqual(agentsmd.version_lines(both), [1, 2])

    def test_an_indented_line_is_not_a_tier_line(self):
        agents = "  - **Task tier:** `A`; x\n- **Task tier:** `A`\n- **Release tier:** `A`\n"
        self.assertEqual(agentsmd.parse_tiers(agents), {"task": ["A"], "release": ["A"]})
        self.assertIsNone(agentsmd.conventions_version(" Workflow conventions: Scaffold 2\n"))

    def test_the_review_marker_must_be_the_first_line(self):
        self.assertEqual(record.review_marker("<!-- scaffold:review round=2 fix-now=1 -->\nThree findings."), (2, 1))
        self.assertEqual(record.review_marker("<!-- scaffold:review round=1 fix-now=0 -->"), (1, 0))
        self.assertIsNone(record.review_marker("Looks fine."))
        self.assertIsNone(record.review_marker(""))
        self.assertIsNone(record.review_marker("Notes\n<!-- scaffold:review round=1 fix-now=0 -->"))
        self.assertIsNone(record.review_marker("<!-- scaffold:review round=one fix-now=0 -->"))

    def test_closes_reads_the_closing_keywords_and_not_refs(self):
        self.assertEqual(record.closes("Closes #3"), [3])
        self.assertEqual(record.closes("fixes #4"), [4])
        self.assertEqual(record.closes("Refs #5"), [])
        self.assertEqual(record.closes("Closes #3 and closes #2.\nResolved: #9, refs #8, Fixes #3"), [3, 2, 9])
        self.assertEqual(record.closes(""), [])

    def test_the_epic_is_named_on_the_first_line(self):
        self.assertEqual(record.epic_of("Closes #12\n\nBody"), 12)
        self.assertIsNone(record.epic_of("Intro\nCloses #12"))
        self.assertIsNone(record.epic_of("Refs #12"))
        self.assertIsNone(record.epic_of(""))

    def test_audit_rounds_are_read_from_the_table(self):
        a, b = "a" * 40, "c" * 40
        text = (f"Closes #1\n\n## Audit\n\n{HEADER}\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                f"| 1 | {a} | 2 | 1 | 0 | 0 | no |\n| 2 | {b} | 0 | 1 | 2 | 0 | yes |\n\n## Deferred\n| 9 | x |\n")
        self.assertEqual(record.audit_rounds(text), [record.AuditRound(1, a, False), record.AuditRound(2, b, True)])
        self.assertEqual(record.audit_rounds("Closes #1\n"), [])
        self.assertEqual(record.audit_rounds(f"## Audit\n\nNo round yet.\n"), [])

    def test_a_row_the_parser_cannot_read_is_named(self):
        for row, why in ((f"| 2 | {'c' * 7} | 0 | 0 | 0 | 0 | yes |", "40-character"),
                         (f"| 2 | {'c' * 40} | 0 | 0 | 0 | 0 | maybe |", "yes or no"),
                         (f"| two | {'c' * 40} | 0 | 0 | 0 | 0 | yes |", "round"),
                         (f"| 2 | {'c' * 40} | 0 | yes |", "7 cells")):
            with self.assertRaises(ValueError) as cm:
                record.audit_rounds(f"## Audit\n\n{HEADER}\n| :--- | :--- |\n{row}\n")
            self.assertIn(row, str(cm.exception)); self.assertIn(why, str(cm.exception))
        with self.assertRaises(ValueError) as cm:
            record.audit_rounds("## Audit\n\n| Round | Commit |\n| :--- | :--- |\n| 1 | x |\n")
        self.assertIn("header row", str(cm.exception))

    def test_a_round_outside_the_one_table_is_an_error(self):
        a, b = "a" * 40, "c" * 40
        head = (f"## Audit\n\n{HEADER}\n| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
                f"| 1 | {a} | 0 | 0 | 0 | 0 | no |\n")
        row2 = f"| 2 | {b} | 0 | 0 | 0 | 0 | yes |"
        with self.assertRaises(ValueError) as cm:
            record.audit_rounds(head + "\n" + row2 + "\n")
        self.assertIn(row2, str(cm.exception)); self.assertIn("one table", str(cm.exception))
        self.assertIn("no blank line", str(cm.exception))
        with self.assertRaises(ValueError) as cm:
            record.audit_rounds(head + f"\n## Audit\n\n{HEADER}\n| :--- |\n{row2}\n")
        self.assertIn("more than one audit section", str(cm.exception))

    def test_a_clean_round_with_must_fix_or_left_out_findings_is_an_error(self):
        for counts, cell in (("1 | 0 | 0 | 0", "Must fix"), ("0 | 0 | 0 | 1", "Left out")):
            row = f"| 1 | {'c' * 40} | {counts} | yes |"
            with self.assertRaises(ValueError) as cm:
                record.audit_rounds(f"## Audit\n\n{HEADER}\n| :--- |\n{row}\n")
            self.assertIn("round 1", str(cm.exception)); self.assertIn(f"{cell} cell", str(cm.exception))
        ok = record.audit_rounds(f"## Audit\n\n{HEADER}\n| :--- |\n| 1 | {'c' * 40} | 0 | 3 | 4 | 0 | yes |\n")
        self.assertTrue(ok[0].clean)

    def test_the_counts_must_be_whole_numbers(self):
        for bad in ("-1", "1.5", "two", "", "\u00b2"):
            row = f"| 1 | {'c' * 40} | 0 | {bad} | 0 | 0 | no |"
            with self.assertRaises(ValueError) as cm:
                record.audit_rounds(f"## Audit\n\n{HEADER}\n| :--- |\n{row}\n")
            self.assertIn(row, str(cm.exception)); self.assertIn("whole number", str(cm.exception))

    def test_round_numbers_rise_by_one_from_one(self):
        c = "c" * 40
        for rows in ((2,), (1, 3), (1, 1), (1, 2, 1)):
            body = "".join(f"| {n} | {c} | 0 | 0 | 0 | 0 | no |\n" for n in rows)
            with self.assertRaises(ValueError) as cm:
                record.audit_rounds(f"## Audit\n\n{HEADER}\n| :--- |\n{body}")
            self.assertIn("round", str(cm.exception)); self.assertIn("1, 2, 3", str(cm.exception))

    def test_closes_reads_the_forms_that_name_this_repository(self):
        repo = ("Octo", "Demo")
        body = ("Closes octo/demo#3, fixes https://github.com/OCTO/demo/issues/4 and resolves #5. "
                "Closes other/repo#6 and fixes https://github.com/o/r/issues/7. Refs octo/demo#8")
        self.assertEqual(record.closes(body, repo), [3, 4, 5])
        self.assertEqual(record.closes(body), [5])
        self.assertEqual(record.closes_elsewhere(body, repo), ["other/repo#6", "o/r#7"])
        self.assertEqual(record.closes_elsewhere("Closes #1", repo), [])


if __name__ == "__main__":
    unittest.main()
