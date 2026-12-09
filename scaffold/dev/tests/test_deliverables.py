import re
import unittest
from pathlib import Path

from firstsession.deliverables import DELIVERABLES


class Registry(unittest.TestCase):
    def test_ids_are_unique_and_grouped(self):
        ids = [d.id for d in DELIVERABLES]
        self.assertEqual(len(ids), 35); self.assertEqual(len(set(ids)), 35)
        for d in DELIVERABLES:
            self.assertEqual(d.group, {"P": "process", "F": "files", "G": "github"}[d.id[0]])

    def test_deliverables_md_lists_exactly_the_registry(self):
        text = (Path(__file__).resolve().parents[2] / "DELIVERABLES.md").read_text()
        self.assertEqual(re.findall(r"(?m)^\| `([PFG]-[A-Z0-9-]+)` \|", text), [d.id for d in DELIVERABLES])


if __name__ == "__main__":
    unittest.main()
