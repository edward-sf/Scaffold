"""The first-session check and the plugin read AGENTS.md's conventions lines separately, by design. This is the one
place both are imported together: they must accept and reject the same lines and read the same names."""

import re
import sys
import unittest
from pathlib import Path

from firstsession import check_files
from firstsession.sections import unfenced

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "plugin/scripts"))
from scaffoldcheck import record  # noqa: E402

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


def first_session_accepts(body: str) -> bool:
    return check_files._Checker.conventions(body) == []


def plugin_accepts(body: str) -> bool:
    tiers = record.parse_tiers(body)
    return (record.conventions_version(body) == 2 and tiers is not None
            and all({"PR Conventions", "Secret scan"} <= set(names) for names in tiers.values()))


class Agree(unittest.TestCase):
    def test_both_readers_accept_and_reject_the_same_lines(self):
        for name, body in ROWS.items():
            with self.subTest(name):
                self.assertEqual(first_session_accepts(body), plugin_accepts(body))

    def test_the_table_has_both_accepted_and_rejected_rows(self):
        accepted = {name for name, body in ROWS.items() if plugin_accepts(body)}
        self.assertIn("valid", accepted)
        self.assertGreater(len(accepted), 2)
        self.assertGreater(len(ROWS) - len(accepted), 10)

    def test_where_both_accept_they_read_the_same_names(self):
        for name, body in ROWS.items():
            if not plugin_accepts(body):
                continue
            with self.subTest(name):
                tiers = record.parse_tiers(body)
                for tier in ("task", "release"):
                    self.assertEqual(check_files.tier_names(body, tier), tiers[tier])

    def test_the_specs_example_passes_both_readers(self):
        spec = (ROOT / "scaffold/specs/agents.md").read_text()
        example = re.search(r"(?s)Lendwell's `AGENTS.md`.*?```markdown\n(.*?)\n```\n", spec).group(1)
        self.assertEqual(check_files._Checker.conventions(example), [])
        self.assertEqual(record.conventions_version(example), 2)
        tiers = record.parse_tiers(example)
        self.assertIsNotNone(tiers)
        for names in tiers.values():
            self.assertTrue({"PR Conventions", "Secret scan"} <= set(names))

    def test_both_fence_readers_yield_the_same_lines(self):
        texts = ["a\n```\nb\n```\nc\n", "a\n```\n```not a close\nb\n```\nc\n", "a\n````\n```\nb\n````\nc\n",
                 "a\n```x``` rest\nb\n", "a\n``` js\nb\n```\nc\n", "a\n~~~\nb\n```\nc\n~~~\nd\n",
                 "a\n~~~ ~\nb\n~~~\nc\n", "a\n   ```\nb\n   ```\nc\n", "a\n    ```\nb\n    ```\nc\n",
                 "a\n```\nb\n", "a\n~~~~\nb\n~~~\nc\n~~~~\nd\n", "a\n```a`b\nb\n```\nc\n", "", "\n\n"]
        texts += ROWS.values()
        for text in texts:
            with self.subTest(text):
                self.assertEqual(list(record._unfenced(text)), [line for _, line in unfenced(text.splitlines())])


if __name__ == "__main__":
    unittest.main()
