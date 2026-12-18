"""scaffoldcore.agentsmd and scaffoldcore.gh: the one reader of AGENTS.md's conventions lines and the one `gh` call."""

import re
import unittest
from pathlib import Path

from scaffoldcore import agentsmd

ROOT = Path(__file__).resolve().parents[2]

VERSION = "Workflow conventions: Scaffold 2\n"
TASK = "- **Task tier:** `PR Conventions`, `Secret scan`\n"
RELEASE = "- **Release tier:** `PR Conventions`, `Secret scan` and `Test (macOS)`\n"

ROWS = {
    "valid": VERSION + TASK + RELEASE,
    "valid, one name with and": VERSION + TASK.replace(", ", " and ") + RELEASE,
    "valid, trailing spaces": VERSION.rstrip() + "  \n" + TASK.rstrip() + " \n" + RELEASE,
    "semicolon": VERSION + TASK + RELEASE.replace(" and ", "; "),
    "plus": VERSION + TASK + RELEASE.replace(" and ", " plus "),
    "ampersand": VERSION + TASK + RELEASE.replace(" and ", " & "),
    "comma before and": VERSION + TASK + RELEASE.replace(" and ", ", and "),
    "trailing prose": VERSION + TASK.rstrip() + ", required by `Protect release branches`.\n" + RELEASE,
    "trailing sentence": VERSION + TASK.rstrip() + ". The sub-issue adds more.\n" + RELEASE,
    "names later on the line": VERSION + TASK + RELEASE.rstrip() + "; `Test`\n",
    "duplicate tier line": VERSION + TASK + TASK + RELEASE,
    "duplicate conventions line": "Workflow conventions: Scaffold 1\n" + VERSION + TASK + RELEASE,
    "no tier names": VERSION + "- **Task tier:**\n" + RELEASE,
    "missing tier": VERSION + RELEASE,
    "missing version": TASK + RELEASE,
    "in a fence": "```\n" + VERSION + TASK + RELEASE + "```\n",
    "in a tilde fence": "~~~\n" + VERSION + TASK + RELEASE + "~~~\n",
    "fence line then real lines": "```x``` rest\n" + VERSION + TASK + RELEASE,
    "real lines then a duplicate in a fence": VERSION + TASK + RELEASE + "```\n" + TASK + "```\n",
    "indented tier line": VERSION + "  " + TASK + RELEASE,
    "indented real plus one": VERSION + "  - **Task tier:** `A`; x\n" + TASK + RELEASE,
    "indented version line": " " + VERSION + TASK + RELEASE,
    "leading zero": "Workflow conventions: Scaffold 02\n" + TASK + RELEASE,
    "arabic-indic digit": "Workflow conventions: Scaffold \u0662\n" + TASK + RELEASE,
    "version with trailing spaces": "Workflow conventions: Scaffold 2   \n" + TASK + RELEASE,
    "version 12": "Workflow conventions: Scaffold 12\n" + TASK + RELEASE,
    "version with prose": "Workflow conventions: Scaffold 2 (see below)\n" + TASK + RELEASE,
}



def accepts(body: str) -> bool:
    tiers = agentsmd.parse_tiers(body)
    return (agentsmd.conventions_version(body) == 2 and tiers is not None
            and all({"PR Conventions", "Secret scan"} <= set(names) for names in tiers.values()))


ACCEPTED = {"valid", "valid, one name with and", "valid, trailing spaces", "fence line then real lines",
            "real lines then a duplicate in a fence", "indented real plus one", "version with trailing spaces"}

FENCE_CASES = [
    ("a\n```\nb\n```\nc\n", ["a", "c"]),
    ("a\n```\n```not a close\nb\n```\nc\n", ["a", "c"]),
    ("a\n````\n```\nb\n````\nc\n", ["a", "c"]),
    ("a\n```x``` rest\nb\n", ["a", "```x``` rest", "b"]),
    ("a\n``` js\nb\n```\nc\n", ["a", "c"]),
    ("a\n~~~\nb\n```\nc\n~~~\nd\n", ["a", "d"]),
    ("a\n~~~ ~\nb\n~~~\nc\n", ["a", "c"]),
    ("a\n   ```\nb\n   ```\nc\n", ["a", "c"]),
    ("a\n    ```\nb\n    ```\nc\n", ["a", "    ```", "b", "    ```", "c"]),
    ("a\n```\nb\n", ["a"]),
    ("a\n~~~~\nb\n~~~\nc\n~~~~\nd\n", ["a", "d"]),
    ("a\n```a`b\nb\n```\nc\n", ["a", "```a`b", "b"]),
    ("", []),
    ("\n\n", ["", ""]),
]


class Lines(unittest.TestCase):
    def test_every_row_is_accepted_or_rejected_as_before(self):
        for name, body in ROWS.items():
            with self.subTest(name):
                self.assertEqual(accepts(body), name in ACCEPTED)

    def test_where_it_accepts_it_reads_the_names(self):
        for name in ACCEPTED:
            with self.subTest(name):
                tiers = agentsmd.parse_tiers(ROWS[name])
                self.assertEqual(agentsmd.read_tier(ROWS[name], "task")[0], tiers["task"])
                self.assertEqual(tiers["task"][:2], ["PR Conventions", "Secret scan"])

    def test_the_specs_example_is_accepted(self):
        spec = (ROOT / "plugin/specs/agents.md").read_text()
        example = re.search(r"(?s)Lendwell's `AGENTS.md`.*?```markdown\n(.*?)\n```\n", spec).group(1)
        self.assertTrue(accepts(example))

    def test_the_fence_reader_yields_the_lines_it_always_has(self):
        for text, expected in FENCE_CASES:
            with self.subTest(text):
                self.assertEqual([line for _, line in agentsmd.unfenced(text.splitlines())], expected)

    def test_unfenced_gives_the_index_of_each_line(self):
        text = "a\n```\nb\n```\nc\n"
        self.assertEqual(list(agentsmd.unfenced(text.splitlines())), [(0, "a"), (4, "c")])

    def test_version_lines_lists_every_one_and_the_version_needs_exactly_one(self):
        both = "Workflow conventions: Scaffold 1\nWorkflow conventions: Scaffold 2\n"
        self.assertEqual(agentsmd.version_lines(both), [1, 2])
        self.assertIsNone(agentsmd.conventions_version(both))

    def test_a_missing_tier_line_says_how_to_write_one(self):
        names, problem = agentsmd.read_tier("", "task")
        self.assertIsNone(names)
        self.assertIn(agentsmd.TIER_FORM, problem)


if __name__ == "__main__":
    unittest.main()
