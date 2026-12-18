import tempfile
import unittest
from pathlib import Path

from firstsession.manifest import DESIGN_GATES, SCAFFOLD_GATES, ManifestError, load

FIX = Path(__file__).parent / "fixtures/manifest.toml"


def load_with(edit):
    """Load the fixture after a text substitution."""
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "m.toml"
        p.write_text(edit(FIX.read_text()))
        return load(p)


def problems(edit):
    try:
        load_with(edit)
    except ManifestError as e:
        return e.problems
    return []

DESIGN_ISSUE = '''
[[phases.issues]]
key = "design-foundation"
title = "Establish the design foundation"
areas = ["booking"]
scope = "Set the product's visual direction."

[phases.issues.gates]
product_context = "PRODUCT.md is derived from docs/PRODUCT.md."
direction = "The owner approves the direction on the booking page."
design_system = "DESIGN.md records the approved direction."
accessibility = "The product meets WCAG 2.2 AA."
evidence = "The release tier keeps screenshots of each surface."
'''
AFTER_SCAFFOLD = 'secrets = "An example environment file exists and no secret is committed."\n'


def with_ui(text, block=DESIGN_ISSUE, after=AFTER_SCAFFOLD):
    return text.replace("ui = false", "ui = true").replace(after, after + block)


class ManifestTests(unittest.TestCase):
    def test_loads_the_fixture(self):
        m = load(FIX)
        self.assertEqual((m.project.name, m.project.required_approvals), ("Lendwell", 0))
        self.assertEqual([p.version for p in m.phases], ["v0.1.0", "v1.0.0"])
        self.assertEqual([i.key for i in m.phases[0].issues], ["scaffold", "reserve", "prepare-v0-1-0"])
        self.assertEqual(tuple(m.phases[0].issues[0].gates), SCAFFOLD_GATES)
        self.assertEqual(m.phases[0].issues[1].acceptance[1], "An overlapping reservation is rejected.")
        self.assertEqual((m.release_checklist, m.horizons), (("No open P0 bugs.",), ("Multi-branch libraries.",)))

    def test_maintainer_and_ui(self):
        m = load(FIX)
        self.assertEqual((m.project.maintainer, m.project.ui), ("octo-maintainer", False))
        cases = {
            "project.maintainer: must be a non-empty string": lambda t: t.replace('maintainer = "octo-maintainer"\n', ""),
            "project.maintainer: '-bad' must be a GitHub login": lambda t: t.replace('"octo-maintainer"', '"-bad"'),
            "project.ui: must be true or false": lambda t: t.replace("ui = false\n", ""),
        }
        for expected, edit in cases.items():
            with self.subTest(expected):
                self.assertIn(expected, problems(edit))
        self.assertIn("project.ui: must be true or false", problems(lambda t: t.replace("ui = false", 'ui = "yes"')))

    def test_reports_every_problem_at_once(self):
        found = problems(lambda t: t.replace('name = "Lendwell"', 'name = ""').replace('"v1.0.0"', '"v0.9.0"'))
        self.assertTrue(any(p.startswith("project.name") for p in found))
        self.assertTrue(any("v1.0.0" in p for p in found))

    def test_rules(self):
        cases = {
            "devops": lambda t: t.replace('name = "devops"', 'name = "ops"'),
            "unknown area": lambda t: t.replace('areas = ["booking"]', 'areas = ["billing"]'),
            "scaffold": lambda t: t.replace('key = "scaffold"', 'key = "setup"'),
            "generated_code": lambda t: t.replace('generated_code = "Not applicable: nothing is generated."\n', ""),
            "unique": lambda t: t.replace('key = "prepare-v1-0-0"', 'key = "reserve"'),
            "v0.1.0": lambda t: t.replace('version = "v0.1.0"', 'version = "v0.2.0"'),
            "acceptance": lambda t: t.replace('acceptance = ["The version reads 1.0.0 wherever the project states it."]\n', ""),
            "unknown key": lambda t: t.replace('tagline =', 'tagline = "x"\nslogan ='),
            "required_approvals": lambda t: t.replace("required_approvals = 0", "required_approvals = 11"),
            "horizons": lambda t: t.replace('items = ["Multi-branch libraries."]', "items = []"),
        }
        for expected, edit in cases.items():
            with self.subTest(expected):
                self.assertTrue(any(expected in p for p in problems(edit)), problems(edit))

    def test_patterns_reject_a_trailing_newline(self):
        cases = {
            "areas[1].name": lambda t: t.replace('name = "booking"', 'name = "booking\\n"'),
            "phases[0].issues[1].key": lambda t: t.replace('key = "reserve"', 'key = "reserve\\n"'),
            "phases[1].version": lambda t: t.replace('version = "v1.0.0"', 'version = "v1.0.0\\n"'),
        }
        for location, edit in cases.items():
            with self.subTest(location):
                found = problems(edit)
                self.assertTrue(any(p.startswith(location) and "must match" in p for p in found), found)

    def test_invalid_toml_is_one_problem(self):
        self.assertEqual(len(problems(lambda t: t + "\n[[")), 1)

    def test_every_phase_ends_with_its_release_preparation(self):
        self.assertEqual([p.issues[-1].key for p in load(FIX).phases], ["prepare-v0-1-0", "prepare-v1-0-0"])
        found = problems(lambda t: t.replace('key = "prepare-v0-1-0"', 'key = "ship"'))
        self.assertIn("phases[0].issues[2].key: the last issue of a phase must be 'prepare-v0-1-0'", found)
        found = problems(lambda t: t.replace('key = "prepare-v1-0-0"\ntitle = "Prepare v1.0.0"\nareas = ["devops"]',
                                             'key = "prepare-v1-0-0"\ntitle = "Prepare v1.0.0"\nareas = ["booking"]'))
        self.assertIn("phases[1].issues[0].areas: the release preparation's areas must include 'devops'", found)

    def test_design_foundation(self):
        m = load_with(with_ui)
        self.assertEqual(tuple(m.phases[0].issues[1].gates), DESIGN_GATES)
        cases = {
            "phases: a product with a user interface needs one issue with the key 'design-foundation'":
                lambda t: t.replace("ui = false", "ui = true"),
            "phases[0].issues[1].key: 'design-foundation' is only for a product with a user interface":
                lambda t: with_ui(t).replace("ui = true", "ui = false"),
            "phases[0].issues[1].gates: missing gate 'direction'":
                lambda t: with_ui(t).replace('direction = "The owner approves the direction on the booking page."\n', ""),
            "phases[0].issues[2].key: 'design-foundation' must be the first issue of its phase, or the second of "
            "the first phase":
                lambda t: with_ui(t, after='acceptance = ["A reservation for an available tool succeeds.", '
                                           '"An overlapping reservation is rejected."]\n'),
            "phases[0].issues[1].gates: only the scaffold and design-foundation issues may have gates":
                lambda t: t.replace('key = "reserve"', 'key = "reserve"\n[phases.issues.gates]\nlayout = "x"'),
        }
        for expected, edit in cases.items():
            with self.subTest(expected):
                self.assertIn(expected, problems(edit))

    def test_several_new_problems_are_reported_at_once(self):
        found = problems(lambda t: t.replace("ui = false", "ui = true").replace('key = "prepare-v0-1-0"', 'key = "ship"'))
        self.assertEqual(len([p for p in found if "design-foundation" in p or "last issue" in p]), 2)


if __name__ == "__main__":
    unittest.main()
