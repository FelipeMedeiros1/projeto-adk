import json
import unittest
from ferramentas.quality_ai_maturity import avaliar_automacao_ia


def record(**changes):
    return dict(dict(capability="creation", method="ai_assisted", context_id="web",
                     source_ref="fixture-reference", execution_id="test-1",
                     reviewer="reviewer", model_ref="example-model", outcome="passed"), **changes)


class AiMaturityTests(unittest.TestCase):
    def assess(self, *records):
        return avaliar_automacao_ia("web", json.dumps(records))["capabilities"]

    def test_empty_keeps_five_dimensions_unproven(self):
        rows = self.assess()
        self.assertEqual(set(rows), {"creation", "maintenance", "coverage", "execution", "test_data"})
        self.assertTrue(all(r["status"] == "not_evidenced" for r in rows.values()))

    def test_ai_requires_model_and_review(self):
        row = self.assess(record(model_ref="", reviewer=""))["creation"]
        self.assertEqual(row["status"], "not_evidenced")
        self.assertIn("missing:reviewer,model_ref", row["gaps"])

    def test_traditional_does_not_prove_ai(self):
        row = self.assess(record(method="traditional", model_ref=""))["creation"]
        self.assertEqual(row["status"], "traditional_reported")

    def test_both_methods_with_evidence(self):
        row = self.assess(record(), record(method="traditional"))["creation"]
        self.assertEqual(row["status"], "both_reported")

    def test_cross_context_ignored(self):
        row = self.assess(record(context_id="mobile"))["creation"]
        self.assertEqual(row["status"], "not_evidenced")
        self.assertIn("evidence_context_mismatch", row["gaps"])

    def test_failed_not_green(self):
        row = self.assess(record(), record(outcome="failed"))["creation"]
        self.assertEqual(row["status"], "review_required")

    def test_duplicate_not_double_counted(self):
        self.assertEqual(len(self.assess(record(), record())["creation"]["evidence"]), 1)

    def test_invalid_capability(self):
        with self.assertRaises(ValueError):
            self.assess(record(capability="unknown"))

    def test_human_review_and_no_skipping(self):
        rows = self.assess()
        self.assertIn("nao aplicar self-healing silencioso", rows["maintenance"]["next_step"])
        self.assertIn("sem omitir testes", rows["execution"]["next_step"])
