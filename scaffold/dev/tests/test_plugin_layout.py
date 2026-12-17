import json
import re
import tempfile
import unittest
from pathlib import Path

from dev.tests.helpers import make_instance

ROOT = Path(__file__).resolve().parents[3]
DEPENDENCIES = {"superpowers": "claude-plugins-official", "ponytail": "ponytail", "impeccable": "impeccable"}


def _dependency_names(plugin):
    return {d if isinstance(d, str) else d["name"] for d in plugin["dependencies"]}


class PluginLayout(unittest.TestCase):
    def test_marketplace_lists_the_plugin_in_this_repository(self):
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(market["name"], "scaffold")
        self.assertTrue(market["owner"]["name"])
        self.assertEqual([(p["name"], p["source"]) for p in market["plugins"]], [("scaffold", "./plugin")])

    def test_marketplace_allows_the_marketplaces_the_dependencies_come_from(self):
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(set(market["allowCrossMarketplaceDependenciesOn"]), set(DEPENDENCIES.values()))

    def test_plugin_manifest(self):
        plugin = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text())
        self.assertEqual(plugin["name"], "scaffold")
        self.assertRegex(plugin["version"], r"^\d+\.\d+\.\d+$")
        names = _dependency_names(plugin)
        self.assertEqual({n.split("@")[0] for n in names}, {"superpowers", "ponytail", "impeccable"})

    def test_each_dependency_names_the_marketplace_it_comes_from(self):
        plugin = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text())
        found = {d["name"]: d["marketplace"] for d in plugin["dependencies"]}
        self.assertEqual(found, DEPENDENCIES)

    def test_marketplace_owner_is_a_real_name(self):
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertTrue(market["owner"]["name"].strip())
        self.assertNotEqual(market["owner"]["name"], "Scaffold")

    def test_plugin_manifest_has_an_author(self):
        plugin = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text())
        self.assertTrue(plugin["author"]["name"].strip())

    def test_readme_gives_the_install_line_without_a_placeholder(self):
        text = (ROOT / "plugin/README.md").read_text()
        self.assertIn("/plugin marketplace add edward-sf/Scaffold", text)
        self.assertNotIn("<owner>", text)

    def test_no_fenced_command_in_the_readme_holds_a_placeholder(self):
        text = (ROOT / "plugin/README.md").read_text()
        for block in re.findall(r"```[^\n]*\n(.*?)```", text, re.S):
            self.assertNotIn("<", block)

    def test_readme_says_what_the_script_offers_and_what_is_still_to_come(self):
        text = " ".join((ROOT / "plugin/README.md").read_text().split())
        self.assertIn("`scaffold-check conventions` is available", text)
        self.assertIn("`scaffold-check leg --release vX.Y.Z` reports whether a release leg is ready", text)
        for id in ("L-RELEASE-PR", "L-TASK-METADATA", "L-TASK-REVIEWS", "L-ISSUES-CLOSED", "L-ISSUE-METADATA",
                   "L-AUDIT", "L-RELEASE-TIER"):
            self.assertIn(f"- `{id}`:", text)
        self.assertIn("the last scaffold review on each of those pull requests leaves nothing to fix now", text)
        self.assertIn("the last audit round in the release record is clean and ran on the head commit", text)
        self.assertIn("the epic has no open sub-issue", text)
        self.assertIn("The three skills are still to come.", text)
        self.assertNotRegex(text, r"`leg` subcommand .{0,40}still to come")
        self.assertNotIn("neither is `scaffold-check`", text)

    def test_readme_names_the_marketplace_superpowers_comes_from(self):
        text = (ROOT / "plugin/README.md").read_text()
        line = next(l for l in text.splitlines() if l.startswith("- `superpowers`"))
        self.assertIn("`claude-plugins-official`", line)
        self.assertNotIn("superpowers-marketplace", text)

    def test_an_instance_holds_none_of_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = make_instance(Path(tmp))
            self.assertFalse(p.plugin.exists())
            self.assertFalse(p.marketplace.exists())

    def test_nothing_in_the_plugin_imports_the_first_session_tool(self):
        files = [*(ROOT / "plugin").rglob("*.py"), ROOT / "plugin/scripts/scaffold-check"]
        self.assertTrue(all(f.is_file() for f in files), "a Python file to scan is missing")
        self.assertGreater(len(files), 1, "no Python file under plugin/ to scan")
        imports = re.compile(r"^\s*(?:import|from)\s+(?:firstsession|dev)\b", re.M)
        for f in files:
            self.assertNotRegex(f.read_text(), imports, f.name)
            self.assertNotIn("firstsession", f.read_text(), f.name)


if __name__ == "__main__":
    unittest.main()
