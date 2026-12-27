"""PEMEE — Avaliacao automatica do Gate Pesquisa e renderizacao de relatorio Markdown auditavel."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from modules.pemee.constitution import (
    EPISTEMIC_DISCLAIMER,
    ResearchGateInput,
    evaluate_research_gate,
)
from modules.pemee.repository import load_project_bundle, save_gate_evaluation
from modules.pemee.source_catalog import SOURCE_CATALOG, assert_source_allowed


def evaluate_project_research_gate(
    db: Session,
    *,
    tenant_id: int,
    project_id: str,
    essential_source_ids: Optional[List[str]] = None,
    persist: bool = True,
) -> Dict[str, Any]:
    bundle = load_project_bundle(db, tenant_id, project_id)
    project, questions = bundle["project"], bundle["questions"]
    sources, snapshots, observations = bundle["sources"], bundle["snapshots"], bundle["observations"]
    charter = project.charter_json or {}
    scope_defined = bool(
        len(str(charter.get("problem_statement") or "").strip()) >= 5
        and (len(questions) >= 1 or len(charter.get("questions") or []) >= 1)
    )
    src_ids = {s.id for s in sources}
    snap_ids = {sn.id for sn in snapshots}
    snaps_by_src = {sn.source_id for sn in snapshots}
    all_permitted = len(sources) >= 1
    for s in sources:
        try:
            assert_source_allowed(
                s.catalog_source_id,
                commercial_use=True,
                has_explicit_permission=bool(s.permissions_verified),
            )
        except (KeyError, PermissionError):
            all_permitted = False
            break
    if essential_source_ids:
        located_cats = {s.catalog_source_id for s in sources if s.id in snaps_by_src}
        essential_ok = all(cid in located_cats for cid in essential_source_ids)
    else:
        essential_ok = len(snapshots) >= 1 and len(observations) >= 1
    checklist = ResearchGateInput(
        scope_defined=scope_defined,
        source_origins_registered=bool(sources)
        and all(s.catalog_source_id in SOURCE_CATALOG and bool((s.url_or_ref or "").strip()) for s in sources),
        inventory_reconciled=bool(snapshots)
        and src_ids.issubset(snaps_by_src)
        and all(o.source_id in src_ids and o.snapshot_id in snap_ids for o in observations),
        all_sources_permitted=all_permitted,
        essential_sources_located=essential_ok,
        limitations_recorded=bool(sources) and all(bool((s.limitations or "").strip()) for s in sources),
    )
    evaluation = evaluate_research_gate(checklist)
    summary = {
        "questions": len(questions),
        "sources": len(sources),
        "snapshots": len(snapshots),
        "observations": len(observations),
        "competitors": len(bundle["competitors"]),
        "offers": len(bundle["offers"]),
        "creative_assets": len(bundle["creative_assets"]),
    }
    if persist:
        save_gate_evaluation(
            db,
            tenant_id=tenant_id,
            project_id=project_id,
            evaluation=evaluation,
            checklist=checklist.model_dump(),
            inventory_summary=summary,
        )
        db.commit()
    return {"evaluation": evaluation, "checklist": checklist.model_dump(), "inventory": summary}


def render_research_audit_markdown(db: Session, *, tenant_id: int, project_id: str) -> str:
    bundle = load_project_bundle(db, tenant_id, project_id)
    project, charter = bundle["project"], (bundle["project"].charter_json or {})
    gate = bundle["latest_gate"]
    gate_status = ("PASS" if gate.passed else "FAIL") if gate else "NAO_AVALIADO"
    lines = [
        f"# Auditoria de Pesquisa PEMEE — {project.name} (`{project.id}`)",
        "",
        f"> {EPISTEMIC_DISCLAIMER}",
        "",
        f"- **Tenant:** `{project.tenant_id}` | **Categoria:** {project.category} | **Piloto:** `{project.is_pilot}` | **Gate Pesquisa:** **{gate_status}**",
        f"- **Problema:** {charter.get('problem_statement') or '(nao definido)'}",
        "",
        "## Fontes & Snapshots (SHA-256)",
        "| Fonte (Catalogo) | Referencia | Politica | Hash | Superficie | Limitacoes |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    snaps_by_src: Dict[str, List[Any]] = {}
    for sn in bundle["snapshots"]:
        snaps_by_src.setdefault(sn.source_id, []).append(sn)
    for src in bundle["sources"]:
        snaps = snaps_by_src.get(src.id) or []
        h = snaps[-1].content_hash[:16] if snaps else "-"
        surf = snaps[-1].surface if snaps else "-"
        lines.append(
            f"| `{src.catalog_source_id}` | {src.url_or_ref} | `{src.access_policy}` | `{h}` | `{surf}` | {src.limitations} |"
        )
    lines += ["", "## Concorrentes & Superficies Auditadas"]
    for c in bundle["competitors"]:
        lines.append(
            f"- **{c.name}** — superficies: `{', '.join(c.funnel_surfaces_audited or [])}` | precos: {c.pricing_summary or 'n/d'}"
        )
    lines += ["", "## Ofertas Observadas"]
    for o in bundle["offers"]:
        lines.append(
            f"- **{o.offer_name}** (`{o.performance_class}`) — preco: {o.price_structure or 'n/d'} | garantia: {o.guarantee_type or 'n/d'}"
        )
    lines += ["", "## Criativos, Hooks & CTAs"]
    for a in bundle["creative_assets"]:
        lines.append(
            f"- [{a.surface}/{a.format_type}] Hook: *{a.hook or 'n/d'}* | CTA: *{a.cta or 'n/d'}* (`{a.pattern_status}`)"
        )
    lines += ["", "## Observacoes Rastreadas"]
    for obs in bundle["observations"][:25]:
        lines.append(f"- `{obs.knowledge_state}` [{obs.source_id}/{obs.snapshot_id}]: {obs.excerpt}")
    if gate and gate.blocking_failures:
        lines += ["", "## Pendencias Bloqueantes do Gate Pesquisa"] + [f"- {f}" for f in gate.blocking_failures]
    return "\n".join(lines) + "\n"
