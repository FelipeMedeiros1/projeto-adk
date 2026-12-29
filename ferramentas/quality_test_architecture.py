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


def avaliar_arquitetura_testes(architecture_json: str) -> dict:
    """Review a declared architecture and propose tests by component and interface.

    Input: context_id, platform, paradigm, documentation_refs, components
    (id, kind, technologies, external_properties, source_ref, tests with
    test_id, level, source_ref), dependencies (consumer, provider, interface,
    source_ref), optional changed_components. Missing evidence is flagged.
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
