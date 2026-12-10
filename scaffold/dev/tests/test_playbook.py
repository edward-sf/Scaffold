import re
import unittest
from pathlib import Path

from firstsession.deliverables import by_id

PB = Path(__file__).resolve().parents[2] / "PLAYBOOK.md"


class Playbook(unittest.TestCase):
    def setUp(self): self.text = PB.read_text()

    def cards(self):
        parts = re.split(r"(?m)^## (Stage \d: .+)$", self.text)[1:]
        return {parts[i]: parts[i + 1].split("\n## ")[0] for i in range(0, len(parts), 2)}

    def test_is_short(self): self.assertLessEqual(len(self.text.splitlines()), 220)

    def test_nine_stage_cards_with_the_five_labels(self):
        cards = self.cards()
        self.assertEqual([c.split(":")[0] for c in cards], [f"Stage {n}" for n in range(9)])
        for name, body in cards.items():
            for label in ["**Inputs:**", "**Read:**", "**Do:**", "**Output:**", "**Exit:**"]:
                self.assertIn(label, body, name)

    def test_each_stage_reads_an_existing_spec(self):
        for ref in re.findall(r"`(specs/[a-z]+\.md)`", self.text):
            self.assertTrue((PB.parent / ref).exists(), ref)
        self.assertEqual(len(set(re.findall(r"`specs/([a-z]+)\.md`", self.text))), 8)

    def test_every_command_is_named(self):
        for cmd in ["init", "plan", "apply", "render", "check", "finish", "record gate 1", "record gate 2",
                    "record confirm", "record pr"]:
            self.assertIn(f"scaffold/first-session {cmd}", self.text, cmd)

    def test_rules_are_present(self):
        for phrase in ["product code", "never approve or merge", "could not verify", "weaken"]:
            self.assertIn(phrase, self.text.lower())

    def test_stage_1_exits_only_on_the_owners_recorded_confirmation(self):
        card = self.cards()["Stage 1: Brief"]
        do, exit_text = card.split("**Do:**")[1].split("**Output:**")[0], card.split("**Exit:**")[1]
        for phrase in ["verbatim", "`## Confirmation`", "`scaffold/session/brief.md`", "Only once you have the owner's words"]:
            self.assertIn(phrase, do)
        for phrase in ["`## Confirmation`", "wait"]:
            self.assertIn(phrase, exit_text)
        resume = self.text.split("## Where am I?")[1].split("\n## ")[0]
        for phrase in ["`## Confirmation` heading", "written only with the owner's words"]:
            self.assertIn(phrase, resume)

    def test_stage_2_and_stage_7_name_the_pains_and_the_decisions_waiting_on_the_owner(self):
        cards = self.cards()
        for phrase in ["pains its users report", "issues, release notes or documentation"]:
            self.assertIn(phrase, cards["Stage 2: Research"])
        self.assertIn("every decision waiting on the owner", cards["Stage 7: Docs PR"])

    def test_exit_conditions_name_real_items(self):
        for id in re.findall(r"`([PFG]-[A-Z0-9-]+)`", self.text):
            by_id(id)


class Readmes(unittest.TestCase):
    def test_scaffold_readme(self):
        text = (PB.parents[1] / "README.md").read_text()
        self.assertTrue(text.startswith("<!-- scaffold:template-readme -->\n"))
        for part in ["## Use it", "## What the first session delivers", "## Requirements", "## What it will not do",
                     "## Working on Scaffold itself", "scaffold/DELIVERABLES.md", "Python 3.11"]:
            self.assertIn(part, text)


if __name__ == "__main__":
    unittest.main()
