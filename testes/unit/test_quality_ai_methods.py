import json
import unittest
from ferramentas.quality_ai_methods import METHODS, recomendar_metodo_ia


def ev(key, **changes):
    return dict(dict(prerequisite=key, context_id="case", status="confirmed",
                     reviewer="reviewer", source_ref="fixture"), **changes)


def assess(goal, evidence=()):
    return recomendar_metodo_ia(json.dumps(dict(context_id="case", goal=goal, evidence=list(evidence))))


def method(result, name):
    return next(m for m in result["method_assessments"] if m["method"] == name)


class AiMethodsTests(unittest.TestCase):
    def test_flaky_methods_not_ready_without_evidence(self):
        result = assess("flaky")
        self.assertEqual(result["poc_candidates"], [])
        self.assertEqual({m["method"] for m in result["method_assessments"]},
                         {"rules_baseline", "supervised_ml", "deep_learning_logs", "time_series", "reinforcement_learning"})

    def test_supervised_requires_temporal_holdout_and_labels(self):
        evidence = [ev(k) for k in METHODS["supervised_ml"]["requires"]]
        self.assertIn("supervised_ml", assess("flaky", evidence)["poc_candidates"])
        self.assertNotIn("supervised_ml", assess("flaky", [e for e in evidence if e["prerequisite"] != "time_split"])["poc_candidates"])

    def test_rl_requires_isolation_authorization_rollback(self):
        evidence = [ev(k) for k in METHODS["reinforcement_learning"]["requires"] if k != "rollback_plan"]
        self.assertIn("rollback_plan", method(assess("flaky", evidence), "reinforcement_learning")["missing_prerequisites"])

    def test_fuzzing_never_ready_without_authorization(self):
        evidence = [ev(k) for k in METHODS["fuzzing"]["requires"] if k != "authorized_experiment"]
        self.assertNotIn("fuzzing", assess("security", evidence)["poc_candidates"])

    def test_llm_documentation_requires_review_and_context(self):
        result = assess("documentation", [ev(k) for k in METHODS["llm_nlp"]["requires"]])
        self.assertIn("llm_nlp", result["poc_candidates"])
        self.assertNotIn("supervised_ml", [m["method"] for m in result["method_assessments"]])

    def test_missing_source_and_wrong_context_rejected(self):
        result = assess("flaky", [ev("labeled_history", reviewer=""), ev("time_split", context_id="other")])
        self.assertEqual(len(result["rejected_evidence"]), 2)
        self.assertEqual(result["poc_candidates"], [])

    def test_conflict_blocks_candidate(self):
        evidence = [ev(k) for k in METHODS["supervised_ml"]["requires"]]
        evidence.append(ev("labeled_history", status="unavailable"))
        row = method(assess("flaky", evidence), "supervised_ml")
        self.assertEqual(row["status"], "blocked_or_conflicting")
        self.assertIn("labeled_history", row["conflicts"])

    def test_tools_reference_only(self):
        result = assess("generation")
        self.assertEqual(len(result["reference_tools"]), 5)
        self.assertTrue(all(t["status"] == "reference_only_current_availability_unverified" for t in result["reference_tools"]))

    def test_evolutionary_requires_oracle_and_budget(self):
        row = method(assess("generation"), "evolutionary_search")
        self.assertIn("test_oracle", row["missing_prerequisites"])
        self.assertIn("search_budget", row["missing_prerequisites"])
