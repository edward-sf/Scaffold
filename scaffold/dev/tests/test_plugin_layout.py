import json
import tempfile
import unittest
from pathlib import Path

from dev.tests.helpers import make_instance

ROOT = Path(__file__).resolve().parents[3]
DEPENDENCIES = {"superpowers": "superpowers-marketplace", "ponytail": "ponytail", "impeccable": "impeccable"}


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

    def test_an_instance_holds_none_of_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = make_instance(Path(tmp))
            self.assertFalse(p.plugin.exists())
            self.assertFalse(p.marketplace.exists())

    def test_nothing_in_the_plugin_imports_the_first_session_tool(self):
        for f in (ROOT / "plugin").rglob("*.py"):
            self.assertNotRegex(f.read_text(), r"\b(firstsession|dev\.)", f.name)


if __name__ == "__main__":
    unittest.main()
