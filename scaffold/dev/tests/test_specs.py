import re
import tempfile
import unittest
from pathlib import Path

from firstsession.manifest import SCAFFOLD_GATES, load
from firstsession.sections import REQUIRED

SPECS = Path(__file__).resolve().parents[2] / "specs"
ROOT = Path(__file__).resolve().parents[3]


def anchors(path):                         # GitHub-style slugs of every heading
    return {re.sub(r"[^a-z0-9 -]", "", h.lower()).strip().replace(" ", "-")
            for h in re.findall(r"(?m)^#{1,6} (.+)$", path.read_text())}


class Specs(unittest.TestCase):
    def test_all_eight_exist_with_the_common_parts(self):
        for name in ["brief", "research", "product", "adr", "roadmap", "agents", "documents", "pr"]:
            text = (SPECS / f"{name}.md").read_text()
            for part in ["Purpose", "Required content", "The bar", "Example"]:
                self.assertIn(part, text, name)
            self.assertNotRegex(text, r"\b(TODO|TBD)\b", name)

    def test_every_marker_reference_resolves(self):
        refs = set()
        for f in [*(ROOT / "scaffold/templates").rglob("*"), ROOT / ".github/copilot-instructions.md"]:
            if f.is_file(): refs |= set(re.findall(r"scaffold:write (\S+)", f.read_text(errors="ignore")))
        self.assertEqual(len(refs), 8)
        for ref in refs:
            file, anchor = ref.split("#"); self.assertIn(anchor, anchors(SPECS / file), ref)

    def test_checked_documents_list_the_keywords_the_check_uses(self):
        for doc, spec in {"product": "product.md", "adr": "adr.md", "agents": "agents.md", "readme": "documents.md"}.items():
            text = (SPECS / spec).read_text().lower()
            for section, keywords in REQUIRED[doc].items():
                self.assertIn(keywords[0], text, f"{spec}: {section}")

    def test_adr_spec_has_the_seven_challenge_questions(self):
        text = (SPECS / "adr.md").read_text().lower()
        for phrase in ["two runtimes", "both be written", "peers manage without", "one vendor",
                       "target user operate", "contradict each other", "makes hard"]:
            self.assertIn(phrase, text)

    def test_roadmap_spec_names_every_gate_and_manifest_table(self):
        text = (SPECS / "roadmap.md").read_text()
        for gate in SCAFFOLD_GATES: self.assertIn(f"`{gate}`", text)
        for table in ["[project]", "[milestone]", "[[areas]]", "[[phases]]", "[[phases.issues]]",
                      "[phases.issues.gates]", "[release]", "[horizons]"]:
            self.assertIn(table, text)

    def test_roadmap_spec_example_is_a_valid_manifest(self):
        block = re.search(r"```toml\n(.*?)```", (SPECS / "roadmap.md").read_text(), re.S).group(1)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "m.toml"; p.write_text(block); self.assertEqual(load(p).project.name, "Lendwell")

    def test_baas_links_are_pinned(self):
        for f in SPECS.glob("*.md"):
            for url in re.findall(r"https://github\.com/edward-sf/baas\.to/\S+", f.read_text()):
                self.assertIn("/blob/a86c41f0ce93745ac3399d5f0d8ee6de5554fc2e/", url, f.name)

    def test_specs_stay_stack_neutral(self):
        for f in SPECS.glob("*.md"):
            self.assertNotRegex(f.read_text(), r"(?i)\b(stripe|webhook|ledger)\b", f.name)


if __name__ == "__main__":
    unittest.main()
