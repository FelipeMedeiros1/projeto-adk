"""Contextual technique selection for QA research and controlled proofs of concept."""
import json

METHODS = {
    "rules_baseline": {
        "goals": ["flaky", "logs", "temporal", "defects", "prioritization", "generation", "maintenance",
                  "documentation", "support", "performance", "security"],
        "requires": ["task_definition"], "validation": "Versioned deterministic baseline; same input and comparison criteria.",
    },
    "supervised_ml": {
        "goals": ["flaky", "defects", "prioritization", "performance"],
        "requires": ["task_definition", "labeled_history", "time_split", "baseline", "evaluation_metric"],
        "validation": "Holdout by time/project; confusion matrix, precision, recall and leakage checks. Random Forest or Gradient Boosting are candidate models.",
    },
    "deep_learning_logs": {
        "goals": ["logs", "flaky", "defects"],
        "requires": ["task_definition", "sanitized_logs", "labeled_history", "time_split", "baseline", "evaluation_metric"],
        "validation": "Compare against simple log parsing; validate on independent runs, check false alerts and leakage.",
    },
    "time_series": {
        "goals": ["temporal", "flaky", "performance"],
        "requires": ["task_definition", "timestamped_history", "environment_metadata", "time_split", "baseline", "evaluation_metric"],
        "validation": "Chronological backtest; correlate events, changes and environments without inferring causation.",
    },
    "reinforcement_learning": {
        "goals": ["flaky", "prioritization", "performance"],
        "requires": ["task_definition", "isolated_environment", "authorized_experiment", "reward_definition",
                     "safe_action_space", "rollback_plan", "baseline", "evaluation_metric"],
        "validation": "Offline or isolated simulation; bound actions and retries, preserve failures, compare safety and reward against baseline.",
    },
    "evolutionary_search": {
        "goals": ["generation", "prioritization"],
        "requires": ["task_definition", "fitness_function", "search_budget", "test_oracle", "baseline", "evaluation_metric"],
        "validation": "Compare seeded runs against baseline; validate oracle, constraints, cost and actual coverage where measured.",
    },
    "llm_nlp": {
        "goals": ["generation", "maintenance", "documentation", "support", "logs"],
        "requires": ["task_definition", "authorized_context", "human_review", "validation_plan", "baseline", "evaluation_metric"],
        "validation": "Check generated scenarios against requirements; validate syntax, assertions and behavior; cite report data and reject invented metrics.",
    },
    "fuzzing": {
        "goals": ["security", "generation", "defects"],
        "requires": ["task_definition", "isolated_environment", "authorized_experiment", "input_schema",
                     "test_oracle", "search_budget", "baseline", "evaluation_metric"],
        "validation": "Bounded authorized test target; reproducible seeds, crashes, invalid input and oracle; do not confuse bug discovery with defect prediction.",
    },
}

# Names supplied in the reference slide. No claims about current product availability.
REFERENCE_TOOLS = ["Testim", "Functionize", "TestCraft", "Appvance AI", "Microsoft IntelliTest"]


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def recomendar_metodo_ia(context_json: str) -> dict:
    """Return applicable experiment hypotheses, unmet prerequisites and validation plans.

    Input: context_id, goal, evidence (list of prerequisite, context_id,
    source_ref, reviewer, status confirmed/unavailable/pending). Evidence is declared,
    not independently verified. No training, fuzzing, model invocation or deployment.
    """
    context = json.loads(context_json)
    if not isinstance(context, dict) or not _text(context.get("context_id")):
        raise ValueError("context_id is required")
    goal = context.get("goal")
    if not isinstance(goal, str) or goal not in METHODS["rules_baseline"]["goals"]:
        raise ValueError("unsupported goal")
    evidence = context.get("evidence", [])
    if not isinstance(evidence, list):
        raise ValueError("evidence must be a list")
    known = {key for method in METHODS.values() for key in method["requires"]}
    observed, rejected = {}, []
    for item in evidence:
        if not isinstance(item, dict) or not isinstance(item.get("prerequisite"), str) or item["prerequisite"] not in known:
            raise ValueError("unknown prerequisite")
        key = item["prerequisite"]
        if item.get("status") not in ("confirmed", "unavailable", "pending"):
            raise ValueError("invalid evidence status")
        if item.get("context_id") != context["context_id"]:
            rejected.append({"prerequisite": key, "reason": "context_mismatch"})
            continue
        if item["status"] == "confirmed" and not all(_text(item.get(k)) for k in ("source_ref", "reviewer")):
            rejected.append({"prerequisite": key, "reason": "missing_source_or_reviewer"})
            continue
        observed.setdefault(key, set()).add(item["status"])
    ready = {k for k, values in observed.items() if values == {"confirmed"}}
    results = []
    for name, method in METHODS.items():
        if goal not in method["goals"]:
            continue
        missing = [key for key in method["requires"] if key not in ready]
        conflicts = [key for key in method["requires"] if len(observed.get(key, set())) > 1]
        blocked = [key for key in method["requires"] if "unavailable" in observed.get(key, set())]
        status = ("prerequisites_reported" if not missing else
                  "blocked_or_conflicting" if blocked or conflicts else "needs_evidence")
        results.append({"method": name, "status": status, "missing_prerequisites": missing,
                        "conflicts": conflicts, "unavailable": blocked, "validation_plan": method["validation"]})
    candidate_methods = [r["method"] for r in results if r["method"] != "rules_baseline"
                         and r["status"] == "prerequisites_reported"]
    return {"schema": "qa-ai-method-selection/v1", "context_id": context["context_id"], "goal": goal,
            "baseline": "rules_baseline", "method_assessments": results,
            "poc_candidates": candidate_methods, "rejected_evidence": rejected,
            "reference_tools": [{"name": n, "status": "reference_only_current_availability_unverified"}
                                for n in REFERENCE_TOOLS],
            "limits": ["No model is trained or executed; no performance or superiority is established.",
                       "Fuzzing is a test technique, not necessarily AI; defect discovery is not prediction.",
                       "Do not alter production, suppress failures or skip required regression.",
                       "Use baseline and a controlled PoC before selecting any model or product."]}
