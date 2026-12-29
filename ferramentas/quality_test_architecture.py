"""Contextual architecture inventory and testability review (no execution claims)."""
import json

LEVELS = {
    "ui": ["component", "e2e", "accessibility"],
    "api": ["unit", "contract", "integration"],
    "service": ["unit", "contract", "integration"],
    "database": ["integration", "migration", "data_integrity"],
    "queue": ["contract", "integration", "resilience"],
    "external": ["contract", "integration", "resilience"],
    "library": ["unit", "component"],
    "other": [],
}


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _strings(value, label):
    if not isinstance(value, list) or not all(_text(x) for x in value):
        raise ValueError(label + " must be a list of nonempty strings")
    if len(value) != len(set(value)):
        raise ValueError(label + " must not contain duplicates")
    return value



ATTRIBUTES = {
    "maintainability": "Versionar scripts, centralizar componentes reutilizaveis e revisar impacto.",
    "extensibility": "Separar adaptadores e configuracoes; adicionar cenarios sem duplicacao.",
    "reliability": "Medir falhas intermitentes, validar assertions e preservar falhas originais.",
    "concurrency": "Isolar dados e estado; validar recursos compartilhados em paralelo.",
    "distribution": "Identificar ambientes, workers, versoes e consolidar resultados por execucao.",
    "security": "Restringir acesso, proteger segredos e mascarar dados nos artefatos.",
    "recovery": "Validar backup, restauracao e limpeza de ambiente de teste isolado.",
}
STAGES = {
    "planning": "Plano, riscos e criterios de aceitacao.",
    "development": "Scripts, fixtures, mocks e revisao.",
    "execution": "Execucao identificada, ambiente e resultados.",
    "failure_analysis": "Classificacao, evidencias e encaminhamento de falhas.",
    "measurement": "Metricas com fonte, periodo, denominador e metodo.",
}


def _review_controls(data):
    """Review caller-declared quality evidence and versioned test artifacts."""
    controls = data.get("quality_controls", [])
    artifacts = data.get("test_artifacts", [])
    if not isinstance(controls, list) or not isinstance(artifacts, list):
        raise ValueError("quality_controls and test_artifacts must be lists")
    attributes = {k: {"recommended_control": v, "status": "not_evidenced", "evidence": [], "gaps": []}
                  for k, v in ATTRIBUTES.items()}
    for control in controls:
        if not isinstance(control, dict):
            raise ValueError("quality_control must be an object")
        key = control.get("attribute")
        if not isinstance(key, str) or key not in attributes:
            raise ValueError("unknown quality attribute")
        row = attributes[key]
        if control.get("outcome") not in ("passed", "failed", "inconclusive"):
            raise ValueError("invalid control outcome")
        required = ("source_ref", "execution_id", "reviewer")
        if control.get("context_id") != data["context_id"]:
            row["gaps"].append("context_mismatch")
            continue
        if not all(_text(control.get(k)) for k in required):
            row["gaps"].append("missing_control_evidence")
            continue
        item = {k: control[k] for k in (*required, "outcome")}
        if item not in row["evidence"]:
            row["evidence"].append(item)
    for row in attributes.values():
        if any(e["outcome"] != "passed" for e in row["evidence"]):
            row["status"] = "review_required"
        elif row["evidence"]:
            row["status"] = "passed_reported"
    stages = {k: {"expected_artifacts": v, "status": "not_evidenced", "artifact_ids": []}
              for k, v in STAGES.items()}
    inventory, seen = [], set()
    for item in artifacts:
        if not isinstance(item, dict) or not _text(item.get("id")):
            raise ValueError("artifact id is required")
        ident, stage = item["id"], item.get("stage")
        if ident in seen:
            raise ValueError("duplicate artifact id")
        seen.add(ident)
        if not isinstance(stage, str) or stage not in STAGES:
            raise ValueError("unknown test lifecycle stage")
        required = ("source_ref", "revision", "owner")
        if stage in ("execution", "failure_analysis", "measurement"):
            required += ("execution_id",)
        missing = [k for k in required if not _text(item.get(k))]
        if item.get("context_id") != data["context_id"]:
            missing.append("matching_context")
        inventory.append({"id": ident, "stage": stage,
                          **{k: item.get(k) for k in required}, "gaps": missing})
        if not missing:
            stages[stage]["artifact_ids"].append(ident)
    execution_ids = {a["execution_id"] for a in inventory if a["stage"] == "execution" and not a["gaps"]}
    for a in inventory:
        if a["stage"] in ("failure_analysis", "measurement") and not a["gaps"] and a["execution_id"] not in execution_ids:
            a["gaps"].append("execution_reference_unmapped")
            stages[a["stage"]]["artifact_ids"].remove(a["id"])
    for stage, row in stages.items():
        if any(a["stage"] == stage and a["gaps"] for a in inventory):
            row["status"] = "review_required"
        elif row["artifact_ids"]:
            row["status"] = "mapped_reported"
    return {"quality_attributes": attributes, "lifecycle": stages, "artifact_inventory": inventory,
            "limitations": ["Evidence and artifact references are caller-declared.",
                            "Mapped artifacts do not prove stage completion or measurement validity.",
                            "No configuration, security, parallel execution or disaster recovery is performed by this review."]}



BASE_LAYERS = {
    "environment": "Provisionar ambientes, runners, dependencias e configuracao segura.",
    "test_plan": "Versionar casos de teste e requisitos vinculados.",
    "test_data": "Preparar, ler, isolar e limpar dados; validar fixtures e mocks.",
    "application_under_test": "Identificar versao, interfaces e ambiente do sistema testado.",
    "libraries_utilities": "Organizar bibliotecas reutilizaveis de automacao, relatorios, dados, execucao remota e utilitarios.",
    "reporting": "Consolidar resultados, falhas, evidencias e encaminhamento ao sistema de gestao.",
}
TARGET_LAYERS = {
    "web": "execution_web_desktop",
    "desktop": "execution_web_desktop",
    "mobile": "execution_mobile",
    "device_sensor": "execution_device_sensor",
    "services": "execution_services",
}
EXECUTION_LAYERS = {
    "execution_web_desktop": "Adaptador web/desktop; validar compatibilidade com plataforma e navegador.",
    "execution_mobile": "Adaptador mobile; validar sistema operacional, dispositivo e emulador.",
    "execution_device_sensor": "Virtualizacao ou equipamento real; validar limites da simulacao.",
    "execution_services": "Adaptador API/servicos e contratos; validar autenticacao e dependencias.",
}


def _review_layers(data):
    """Identify contextual layers and review declared adapter/tool inventory."""
    targets_declared = "execution_targets" in data
    targets = _strings(data.get("execution_targets", []), "execution_targets")
    if any(x not in TARGET_LAYERS for x in targets):
        raise ValueError("unknown execution target")
    if targets_declared and not targets:
        targets_declared = False
    needed = set(TARGET_LAYERS[target] for target in targets)
    layers = {key: {"purpose": value, "applicability": "required", "status": "not_evidenced",
                    "items": [], "gaps": []} for key, value in BASE_LAYERS.items()}
    for key, value in EXECUTION_LAYERS.items():
        applicability = ("required" if key in needed else
                         "not_selected" if targets_declared else "context_required")
        layers[key] = {"purpose": value, "applicability": applicability,
                       "status": "not_evidenced", "items": [], "gaps": []}
    items = data.get("layer_inventory", [])
    if not isinstance(items, list):
        raise ValueError("layer_inventory must be a list")
    seen = set()
    for item in items:
        if not isinstance(item, dict) or not _text(item.get("id")) or not _text(item.get("name")):
            raise ValueError("layer inventory id and name are required")
        ident, layer = item["id"], item.get("layer")
        if ident in seen:
            raise ValueError("duplicate layer inventory id")
        seen.add(ident)
        if not isinstance(layer, str) or layer not in layers:
            raise ValueError("unknown architecture layer")
        row = layers[layer]
        status = item.get("status")
        if status not in ("candidate", "declared", "validated"):
            raise ValueError("invalid layer item status")
        record = {"id": ident, "name": item["name"], "status": status, "gaps": []}
        if item.get("context_id") != data["context_id"]:
            record["gaps"].append("context_mismatch")
        if row["applicability"] != "required":
            record["gaps"].append("layer_not_selected_or_context_missing")
        if status in ("declared", "validated"):
            for key in ("source_ref", "version"):
                if not _text(item.get(key)):
                    record["gaps"].append("missing:" + key)
                record[key] = item.get(key)
        if status == "validated":
            for key in ("execution_id", "reviewer"):
                if not _text(item.get(key)):
                    record["gaps"].append("missing:" + key)
                record[key] = item.get(key)
            outcome = item.get("outcome")
            if outcome not in ("passed", "failed", "inconclusive"):
                raise ValueError("validated layer item requires outcome")
            record["outcome"] = outcome
        row["items"].append(record)
    for row in layers.values():
        if any(i["gaps"] or i.get("outcome") in ("failed", "inconclusive") for i in row["items"]):
            row["status"] = "review_required"
        elif any(i.get("outcome") == "passed" for i in row["items"]):
            row["status"] = "validation_reported"
        elif any(i["status"] == "declared" for i in row["items"]):
            row["status"] = "declared_not_validated"
        elif row["items"]:
            row["status"] = "candidate_only"
        if row["applicability"] == "required" and not row["items"]:
            row["gaps"].append("required_layer_inventory_missing")
    return {"execution_targets": targets, "targets_status": "declared" if targets_declared else "context_required",
            "layers": layers,
            "flow": ["environment", "test_plan", "test_data", "execution", "reporting"],
            "cross_cutting": ["application_under_test", "libraries_utilities"],
            "limitations": ["Layer inventory and validation are caller-declared, not independently verified.",
                            "Tool selection requires contextual PoC and compatibility evidence.",
                            "No environment, runner, remote device, service or reporting integration is created by this review."]}


def avaliar_arquitetura_testes(architecture_json: str) -> dict:
    """Review a declared architecture and propose tests by component and interface.

    Input: context_id, platform, paradigm, documentation_refs, components
    (id, kind, technologies, external_properties, source_ref, tests with
    test_id, level, source_ref), dependencies (consumer, provider, interface,
    source_ref), optional changed_components, quality_controls, test_artifacts, execution_targets and layer_inventory. Missing evidence is flagged.
    """
    data = json.loads(architecture_json)
    if not isinstance(data, dict) or not _text(data.get("context_id")):
        raise ValueError("context_id is required")
    docs = _strings(data.get("documentation_refs", []), "documentation_refs")
    gaps = [key + "_missing" for key in ("platform", "paradigm") if not _text(data.get(key))]
    if not docs:
        gaps.append("documentation_missing")
    components = data.get("components", [])
    if not isinstance(components, list):
        raise ValueError("components must be a list")
    if not components:
        gaps.append("component_inventory_missing")
    reviewed = {}
    for comp in components:
        if not isinstance(comp, dict) or not _text(comp.get("id")):
            raise ValueError("component id is required")
        ident = comp["id"]
        if ident in reviewed:
            raise ValueError("duplicate component id")
        kind = comp.get("kind", "other")
        if not isinstance(kind, str) or kind not in LEVELS:
            raise ValueError("unsupported component kind")
        tech = _strings(comp.get("technologies", []), "technologies")
        props = _strings(comp.get("external_properties", []), "external_properties")
        tests = comp.get("tests", [])
        if not isinstance(tests, list):
            raise ValueError("tests must be a list")
        mapped, seen = [], set()
        alerts = []
        for test in tests:
            if not isinstance(test, dict) or not _text(test.get("test_id")) or not _text(test.get("level")):
                raise ValueError("test_id and level are required")
            if test["test_id"] in seen:
                raise ValueError("duplicate component test id")
            seen.add(test["test_id"])
            if not _text(test.get("source_ref")):
                alerts.append("test_mapping_source_missing:" + test["test_id"])
                continue
            mapped.append({k: test[k] for k in ("test_id", "level", "source_ref")})
        if not _text(comp.get("source_ref")):
            alerts.append("component_source_missing")
        if not tech:
            alerts.append("technology_missing")
        if not props:
            alerts.append("external_properties_missing")
        if not mapped:
            alerts.append("no_sourced_test_mapping")
        levels = sorted({t["level"] for t in mapped})
        reviewed[ident] = {"id": ident, "kind": kind, "technologies": tech,
                           "external_properties": props, "source_ref": comp.get("source_ref"),
                           "suggested_levels": LEVELS[kind], "mapped_tests": mapped,
                           "unmapped_suggested_levels": [level for level in LEVELS[kind] if level not in levels],
                           "alerts": alerts}
    raw_dependencies = data.get("dependencies")
    if raw_dependencies is None:
        gaps.append("dependency_inventory_missing")
        raw_dependencies = []
    if not isinstance(raw_dependencies, list):
        raise ValueError("dependencies must be a list")
    dependencies, edges = [], set()
    for dep in raw_dependencies:
        if not isinstance(dep, dict) or not all(_text(dep.get(k)) for k in ("consumer", "provider", "interface")):
            raise ValueError("consumer, provider and interface are required")
        edge = (dep["consumer"], dep["provider"], dep["interface"])
        if edge in edges:
            raise ValueError("duplicate dependency")
        edges.add(edge)
        alerts = []
        if any(ident not in reviewed for ident in edge[:2]):
            alerts.append("unmapped_dependency_endpoint")
        if not _text(dep.get("source_ref")):
            alerts.append("dependency_source_missing")
        dependencies.append({"consumer": edge[0], "provider": edge[1], "interface": edge[2],
                             "source_ref": dep.get("source_ref"),
                             "suggested_checks": ["contract", "integration", "error_handling"],
                             "alerts": alerts})
    changed = _strings(data.get("changed_components", []), "changed_components")
    impacted = set(changed)
    # Propagate provider changes to its consumers, including transitive users.
    while True:
        before = set(impacted)
        impacted.update(d["consumer"] for d in dependencies if d["provider"] in before)
        if impacted == before:
            break
    unknown = sorted(impacted - reviewed.keys())
    if unknown:
        gaps.append("changed_or_impacted_component_not_in_inventory")
    if any(d["alerts"] for d in dependencies):
        gaps.append("dependency_review_required")
    return {"schema": "qa-test-architecture/v1", "context_id": data["context_id"],
            "platform": data.get("platform"), "paradigm": data.get("paradigm"),
            "documentation_refs": docs, "components": list(reviewed.values()),
            "dependencies": dependencies, "gaps": gaps,
            "automation_control": _review_controls(data),
            "layered_architecture": _review_layers(data),
            "change_impact": {"declared_changed": changed, "potentially_impacted": sorted(impacted),
                              "unknown_components": unknown,
                              "candidate_tests": [{"component": ident, **t} for ident in sorted(impacted)
                                                  if ident in reviewed for t in reviewed[ident]["mapped_tests"]]},
            "design_checklist": ["testability and stable interfaces from architecture design",
                                 "environment and CI integration", "data isolation and mocks",
                                 "traceability and architecture documentation", "observability and failure diagnostics"],
            "limitations": ["Inventory and references are caller-declared, not independently verified.",
                            "Suggested and mapped tests do not prove execution or coverage.",
                            "Impact depends on the supplied graph; do not skip mandatory regression."]}
