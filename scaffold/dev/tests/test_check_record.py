import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "plugin/scripts"))
from scaffoldcheck import record  # noqa: E402


class Record(unittest.TestCase):
    def test_tiers_and_version(self):
        agents = ("# G\n\nWorkflow conventions: Scaffold 2\n- **Task tier:** `PR Conventions`, `Secret scan`\n"
                  "- **Release tier:** `PR Conventions`, `Secret scan`, `Test (macOS)`\n")
        self.assertEqual(record.conventions_version(agents), 2)
        self.assertEqual(record.parse_tiers(agents)["release"], ["PR Conventions", "Secret scan", "Test (macOS)"])
        self.assertIsNone(record.parse_tiers("# G\n- **Task tier:** `A`\n"))
        self.assertIsNone(record.conventions_version("```\nWorkflow conventions: Scaffold 2\n```\n"))

    def test_a_tier_line_with_prose_after_the_list_is_malformed(self):
        agents = ("- **Task tier:** `PR Conventions` and `Secret scan`, required on pull requests into a release "
                  "branch by the `Protect release branches` ruleset.\n- **Release tier:** `A`, `B` and `C`\n")
        self.assertIsNone(record.parse_tiers(agents))
        self.assertEqual(record.read_tier(agents, "release"), (["A", "B", "C"], None))

    def test_tier_lines_inside_fenced_code_are_ignored(self):
        agents = "~~~\n- **Task tier:** `A`\n- **Release tier:** `A`\n~~~\n"
        self.assertIsNone(record.parse_tiers(agents))

    def test_the_version_line_must_stand_alone(self):
        self.assertIsNone(record.conventions_version("See Workflow conventions: Scaffold 2 here\n"))
        self.assertEqual(record.conventions_version("Workflow conventions: Scaffold 12\n"), 12)
        self.assertIsNone(record.conventions_version("# G\n"))

    def test_a_tier_line_has_one_exact_form(self):
        for tail in ("`A`, `B`", "`A` and `B`", "`A`, `B` and `C`", "`A`"):
            with self.subTest(tail):
                self.assertIsNotNone(record.read_tier(f"- **Task tier:** {tail}\n", "task")[0])
        for tail in ("`A`, `B`; `C`", "`A` plus `B`", "`A` & `B`", "`A`, `B`, required by `X`", "`A`, and `B`",
                     "`A`,`B`", "A, B", "`A`, `B`.", ""):
            with self.subTest(tail):
                names, problem = record.read_tier(f"- **Task tier:** {tail}\n", "task")
                self.assertIsNone(names)
                self.assertIn(f"- **Task tier:** {tail}", problem)

    def test_a_malformed_line_gives_no_partial_list(self):
        agents = "- **Task tier:** `A`\n- **Release tier:** `A`, `B`; `Test`\n"
        self.assertIsNone(record.parse_tiers(agents))
        self.assertEqual(record.read_tier(agents, "task"), (["A"], None))

    def test_two_tier_lines_or_two_version_lines_are_a_problem(self):
        agents = "- **Task tier:** `A`\n- **Task tier:** `B`\n- **Release tier:** `A`\n"
        self.assertIsNone(record.parse_tiers(agents))
        names, problem = record.read_tier(agents, "task")
        self.assertIsNone(names)
        self.assertIn("2 task tier lines", problem)
        both = "Workflow conventions: Scaffold 1\nWorkflow conventions: Scaffold 2\n"
        self.assertIsNone(record.conventions_version(both))
        self.assertEqual(record.version_lines(both), [1, 2])

    def test_an_indented_line_is_not_a_tier_line(self):
        agents = "  - **Task tier:** `A`; x\n- **Task tier:** `A`\n- **Release tier:** `A`\n"
        self.assertEqual(record.parse_tiers(agents), {"task": ["A"], "release": ["A"]})
        self.assertIsNone(record.conventions_version(" Workflow conventions: Scaffold 2\n"))


if __name__ == "__main__":
    unittest.main()
