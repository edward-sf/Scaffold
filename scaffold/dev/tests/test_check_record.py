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

    def test_a_tier_line_in_the_form_the_spec_gives_names_only_its_checks(self):
        agents = ("- **Task tier:** `PR Conventions` and `Secret scan`, required on pull requests into a release "
                  "branch by the `Protect release branches` ruleset. The sub-issue adds the project's checks.\n"
                  "- **Release tier:** `A`, `B`, and `C`; the `Protect main` ruleset requires them.\n")
        tiers = record.parse_tiers(agents)
        self.assertEqual(tiers["task"], ["PR Conventions", "Secret scan"])
        self.assertEqual(tiers["release"], ["A", "B", "C"])

    def test_tier_lines_inside_fenced_code_are_ignored(self):
        agents = "~~~\n- **Task tier:** `A`\n- **Release tier:** `A`\n~~~\n"
        self.assertIsNone(record.parse_tiers(agents))

    def test_the_version_line_must_stand_alone(self):
        self.assertIsNone(record.conventions_version("See Workflow conventions: Scaffold 2 here\n"))
        self.assertEqual(record.conventions_version("Workflow conventions: Scaffold 12\n"), 12)
        self.assertIsNone(record.conventions_version("# G\n"))


if __name__ == "__main__":
    unittest.main()
