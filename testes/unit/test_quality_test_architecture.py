import json
import unittest
from ferramentas.quality_test_architecture import avaliar_arquitetura_testes


def assess(**data):
    return avaliar_arquitetura_testes(json.dumps({"context_id": "demo", **data}))


def component(ident, kind="api", **changes):
    return dict(dict(id=ident, kind=kind, technologies=["example"], external_properties=["interface"],
                     source_ref="docs/architecture", tests=[]), **changes)


def edge(consumer, provider):
    return dict(consumer=consumer, provider=provider, interface="example", source_ref="docs/architecture")


class ArchitectureTests(unittest.TestCase):
    def test_empty_does_not_invent_architecture(self):
        r = assess()
        self.assertEqual(r["components"], [])
        self.assertIn("platform_missing", r["gaps"])
        self.assertIn("paradigm_missing", r["gaps"])
        self.assertIn("documentation_missing", r["gaps"])

    def test_contextual_levels(self):
        r = assess(components=[component("ui", "ui"), component("db", "database")])
        self.assertIn("e2e", r["components"][0]["suggested_levels"])
        self.assertNotIn("e2e", r["components"][1]["suggested_levels"])
        self.assertIn("migration", r["components"][1]["suggested_levels"])

    def test_no_mapping_without_source(self):
        r = assess(components=[component("api", tests=[dict(test_id="t", level="contract")])])
        self.assertEqual(r["components"][0]["mapped_tests"], [])
        self.assertIn("contract", r["components"][0]["unmapped_suggested_levels"])

    def test_transitive_impact_and_cycles(self):
        t = dict(test_id="t", level="e2e", source_ref="tests/t")
        r = assess(components=[component("ui", "ui", tests=[t]), component("api"), component("db", "database")],
                   dependencies=[edge("ui", "api"), edge("api", "db"), edge("db", "api")],
                   changed_components=["db"])
        self.assertEqual(r["change_impact"]["potentially_impacted"], ["api", "db", "ui"])
        self.assertEqual(r["change_impact"]["candidate_tests"], [{"component": "ui", **t}])

    def test_unmapped_dependency_alert(self):
        r = assess(components=[component("api")], dependencies=[edge("ui", "api")], changed_components=["api"])
        self.assertIn("dependency_review_required", r["gaps"])
        self.assertEqual(r["change_impact"]["unknown_components"], ["ui"])

    def test_duplicate_component_rejected(self):
        with self.assertRaises(ValueError):
            assess(components=[component("api"), component("api")])

    def test_duplicate_dependency_rejected(self):
        with self.assertRaises(ValueError):
            assess(dependencies=[edge("ui", "api"), edge("ui", "api")])

    def test_declared_no_dependencies_distinct_from_unknown(self):
        self.assertIn("dependency_inventory_missing", assess()["gaps"])
        self.assertNotIn("dependency_inventory_missing", assess(dependencies=[])["gaps"])

    def test_unknown_component_change_is_flagged(self):
        r = assess(changed_components=["unknown"])
        self.assertEqual(r["change_impact"]["unknown_components"], ["unknown"])
        self.assertIn("changed_or_impacted_component_not_in_inventory", r["gaps"])
