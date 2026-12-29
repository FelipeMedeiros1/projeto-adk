"""Evidence-based comparison of traditional and AI-assisted test automation."""
import json

CAPABILITIES = {
    "creation": {
        "traditional": "Scripts e templates deterministicos",
        "ai_assisted": "Geracao de cenarios ou scripts por linguagem natural",
        "next_step": "Validar compilacao, assertions, rastreabilidade e revisao humana.",
    },
    "maintenance": {
        "traditional": "Investigacao e manutencao manual de scripts",
        "ai_assisted": "Sugestao de seletores e ajustes com base no contexto da mudanca",
        "next_step": "Comparar seletor anterior e proposto, preservar assertions e exigir revisao; nao aplicar self-healing silencioso.",
    },
    "coverage": {
        "traditional": "Cenarios previamente definidos e mapeados",
        "ai_assisted": "Sugestao contextual de cenarios de borda e lacunas",
        "next_step": "Validar novos cenarios contra requisitos, riscos e testes executados; nao inferir cobertura por quantidade.",
    },
    "execution": {
        "traditional": "Execucao sequencial ou paralela predefinida",
        "ai_assisted": "Priorizacao sugerida por IA usando riscos, mudancas e historico",
        "next_step": "Manter regressao obrigatoria; priorizar ordem sem omitir testes ou mascarar falhas.",
    },
    "test_data": {
        "traditional": "Fixtures, mocks e geradores deterministicos",
        "ai_assisted": "Proposta de dados sinteticos por IA conforme regras do dominio",
        "next_step": "Validar esquema, limites, isolamento, reproducibilidade e privacidade; nao usar dados pessoais sem autorizacao.",
    },
}


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def avaliar_automacao_ia(context_id: str, evidence_json: str = "[]") -> dict:
    """Classify each capability from declared, context-specific reviewed execution evidence.

    Evidence JSON is a list of records with capability, method (traditional or
    ai_assisted), context_id, source_ref, execution_id, reviewer and outcome
    (passed, failed, inconclusive); AI-assisted records also require model_ref.
    No model is invoked or external evidence independently verified by this tool.
    """
    if not _nonempty(context_id):
        raise ValueError("context_id is required")
    evidence = json.loads(evidence_json)
    if not isinstance(evidence, list):
        raise ValueError("evidence_json must be a list")
    rows = {key: {**value, "status": "not_evidenced", "evidence": [], "gaps": []}
            for key, value in CAPABILITIES.items()}
    for item in evidence:
        if not isinstance(item, dict):
            raise ValueError("each evidence record must be an object")
        cap, method, outcome = (item.get(k) for k in ("capability", "method", "outcome"))
        if cap not in CAPABILITIES or method not in ("traditional", "ai_assisted"):
            raise ValueError("unknown capability or method")
        if outcome not in ("passed", "failed", "inconclusive"):
            raise ValueError("unknown outcome")
        row = rows[cap]
        if item.get("context_id") != context_id:
            row["gaps"].append("evidence_context_mismatch")
            continue
        required = ["source_ref", "execution_id", "reviewer"]
        if method == "ai_assisted":
            required.append("model_ref")
        missing = [key for key in required if not _nonempty(item.get(key))]
        if missing:
            row["gaps"].append("missing:" + ",".join(missing))
            continue
        record = {key: item[key] for key in required}
        record.update(method=method, outcome=outcome)
        if record not in row["evidence"]:
            row["evidence"].append(record)
    for row in rows.values():
        passed = {e["method"] for e in row["evidence"] if e["outcome"] == "passed"}
        unresolved = any(e["outcome"] != "passed" for e in row["evidence"])
        if unresolved:
            row["status"] = "review_required"
        elif passed == {"traditional", "ai_assisted"}:
            row["status"] = "both_reported"
        elif passed:
            row["status"] = next(iter(passed)) + "_reported"
        if not row["evidence"]:
            row["gaps"].append("no_eligible_execution_evidence")
    return {"schema": "qa-ai-automation-assessment/v1", "context_id": context_id,
            "capabilities": rows,
            "limitations": ["Evidence is supplied by the caller and not independently verified.",
                            "AI assistance is not autonomous execution or proof of improved performance.",
                            "No automatic selector repair, deployment, test omission or approval is performed."]}
