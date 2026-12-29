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


class ArchitectureControlTests(unittest.TestCase):
    def control(self, **changes):
        return dict(dict(attribute="recovery", context_id="demo", outcome="passed",
                         source_ref="fixture", execution_id="run1", reviewer="reviewer"), **changes)

    def artifact(self, ident, stage, **changes):
        return dict(dict(id=ident, stage=stage, context_id="demo", source_ref="fixture",
                         revision="abc", owner="role", execution_id="run1"), **changes)

    def test_all_attributes_and_stages_initially_unproven(self):
        r = assess()["automation_control"]
        self.assertEqual(len(r["quality_attributes"]), 7)
        self.assertEqual(len(r["lifecycle"]), 5)
        self.assertTrue(all(v["status"] == "not_evidenced" for v in r["quality_attributes"].values()))

    def test_reported_evidence_and_failure(self):
        r = assess(quality_controls=[self.control(), self.control(outcome="failed")])
        self.assertEqual(r["automation_control"]["quality_attributes"]["recovery"]["status"], "review_required")

    def test_wrong_context_or_missing_reviewer(self):
        r = assess(quality_controls=[self.control(context_id="other"), self.control(reviewer="")])
        row = r["automation_control"]["quality_attributes"]["recovery"]
        self.assertEqual(row["status"], "not_evidenced")
        self.assertEqual(len(row["gaps"]), 2)

    def test_versioned_lifecycle_trace(self):
        rows = [self.artifact(str(i), stage) for i, stage in enumerate(
            ("planning", "development", "execution", "failure_analysis", "measurement"))]
        r = assess(test_artifacts=rows)["automation_control"]
        self.assertTrue(all(v["status"] == "mapped_reported" for v in r["lifecycle"].values()))

    def test_unmapped_execution_blocks_measurement_mapping(self):
        r = assess(test_artifacts=[self.artifact("m", "measurement")])["automation_control"]
        self.assertEqual(r["lifecycle"]["measurement"]["status"], "review_required")
        self.assertIn("execution_reference_unmapped", r["artifact_inventory"][0]["gaps"])

    def test_no_revision_blocks_artifact_mapping(self):
        r = assess(test_artifacts=[self.artifact("p", "planning", revision="")])["automation_control"]
        self.assertEqual(r["lifecycle"]["planning"]["status"], "review_required")

    def test_duplicate_artifacts_rejected(self):
        with self.assertRaises(ValueError):
            assess(test_artifacts=[self.artifact("p", "planning"), self.artifact("p", "development")])

    def test_unknown_quality_attribute_rejected(self):
        with self.assertRaises(ValueError):
            assess(quality_controls=[self.control(attribute="unknown")])


class ArchitectureLayersTests(unittest.TestCase):
    def item(self, **changes):
        return dict(dict(id="tool", name="Example adapter", layer="execution_mobile",
                         context_id="demo", status="validated", source_ref="fixture",
                         version="1", reviewer="reviewer", execution_id="run", outcome="passed"), **changes)

    def layers(self, **kwargs):
        return assess(**kwargs)["layered_architecture"]

    def test_unknown_targets_do_not_select_tools(self):
        r = self.layers()
        self.assertEqual(r["targets_status"], "context_required")
        self.assertEqual(r["layers"]["execution_mobile"]["applicability"], "context_required")
        self.assertIn("required_layer_inventory_missing", r["layers"]["environment"]["gaps"])

    def test_web_and_desktop_share_layer(self):
        r = self.layers(execution_targets=["web", "desktop"])
        self.assertEqual(r["layers"]["execution_web_desktop"]["applicability"], "required")
        self.assertEqual(r["layers"]["execution_mobile"]["applicability"], "not_selected")

    def test_all_target_types(self):
        r = self.layers(execution_targets=["web", "mobile", "device_sensor", "services"])
        self.assertTrue(all(v["applicability"] == "required" for v in r["layers"].values()))

    def test_validated_item_requires_evidence_and_context(self):
        r = self.layers(execution_targets=["mobile"], layer_inventory=[self.item()])
        self.assertEqual(r["layers"]["execution_mobile"]["status"], "validation_reported")
        r = self.layers(execution_targets=["mobile"], layer_inventory=[self.item(reviewer="")])
        self.assertEqual(r["layers"]["execution_mobile"]["status"], "review_required")

    def test_candidate_never_claimed_validated(self):
        r = self.layers(execution_targets=["mobile"], layer_inventory=[self.item(status="candidate")])
        self.assertEqual(r["layers"]["execution_mobile"]["status"], "candidate_only")

    def test_incompatible_layer_flags_review(self):
        r = self.layers(execution_targets=["web"], layer_inventory=[self.item()])
        self.assertEqual(r["layers"]["execution_mobile"]["status"], "review_required")

    def test_failed_validation_is_review(self):
        r = self.layers(execution_targets=["mobile"], layer_inventory=[self.item(outcome="failed")])
        self.assertEqual(r["layers"]["execution_mobile"]["status"], "review_required")

    def test_unknown_execution_target_rejected(self):
        with self.assertRaises(ValueError):
            self.layers(execution_targets=["unknown"])
