"""
MARCO ZERO — Construtor e Propagador de Linhagem do Evidence Graph PRISMA 2.1 (`evidence_graph.py`).

Cadeia rastreável persistida por estudo:
  Source (`SRC:*`) <-extracted_from- Evidence (`EV:E0xx`) -supports|contradicts-> Insight (`CLM:C-xx`)
  -informs-> Decision (`DEC:*`) <-validates|refutes- Experiment (`EXP:*`)
"""
from __future__ import annotations

from collections import Counter, defaultdict, deque
from typing import Any, Dict, List, Optional, Sequence

from sqlalchemy.orm import Session

from database.models import PersonaStudy  # noqa: F401 - ordem obrigatória antes de marco_zero_models
from database.marco_zero_models import (
    PrismaClaim,
    PrismaClaimEvidence,
    PrismaEvidence,
    PrismaEvidenceEdge,
    PrismaEvidenceNode,
)
from modules.prisma_engine.collectors.base import infer_evidence_class
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema

_CLAIM_KIND_TO_DIMENSION = {
    "dor": "D04",
    "desejo": "D04",
    "objecao": "D06",
    "crenca_limitante": "D06",
    "gargalo_mercado": "D02",
    "inimigo_comum": "D12",
    "posicionamento": "D11",
    "mecanismo_unico": "D09",
    "proposta_valor": "D09",
    "oportunidade_oceano_azul": "D10",
    "arbitragem_internacional": "D10",
    "client_hypothesis": "D07",
}


def _claim_epistemic_level(claim: PrismaClaim) -> str:
    meta = claim.metadata_json if isinstance(claim.metadata_json, dict) else {}
    if meta.get("epistemic_level"):
        return str(meta["epistemic_level"])
    if int(claim.n_evidences or 0) == 0:
        return "E5_unknown"
    if claim.status == "accepted" and int(claim.n_sources or 0) >= 2:
        return "E2_corroborated"
    if int(claim.n_evidences or 0) >= 1 and claim.kind != "client_hypothesis":
        return "E3_inferred"
    return "E4_hypothesis"


def _extract_decisions_and_experiments(syn: Dict[str, Any]) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    dec_map: Dict[str, Dict[str, Any]] = {}

    def add_dec(code: str, dim: str, label: str, refs: Optional[Sequence[str]] = None) -> None:
        c = code[:40]
        if c not in dec_map:
            dec_map[c] = {"code": c, "dim": dim, "label": label, "refs": [str(r).upper() for r in (refs or []) if r]}

    fase_s = syn.get("fase_s") or {}
    for idx, opt in enumerate(fase_s.get("positioning_options") or [], 1):
        if isinstance(opt, dict) and (opt.get("name") or opt.get("core_promise")):
            add_dec(f"DEC:POS-{idx:02d}", "D11", f"Posicionamento: {opt.get('name') or opt.get('core_promise')}")
    for idx, card in enumerate(fase_s.get("opportunity_cards") or [], 1):
        if isinstance(card, dict) and card.get("title"):
            add_dec(f"DEC:OPP-{idx:02d}", "D10", f"Oportunidade: {card['title']}")

    d4_dims = ((syn.get("domains_iv_v") or {}).get("domain_iv_strategy") or {}).get("dimensions") or {}
    for idx, alt in enumerate((d4_dims.get("D11") or {}).get("positioning_alternatives") or [], 1):
        if isinstance(alt, dict) and (alt.get("title") or alt.get("categoria_referencia")):
            add_dec(f"DEC:POS-{idx:02d}", "D11", f"Posicionamento: {alt.get('title') or alt.get('categoria_referencia')}", alt.get("evidence_refs"))
    for idx, opp in enumerate((d4_dims.get("D10") or {}).get("opportunities") or [], 1):
        if isinstance(opp, dict) and opp.get("title"):
            add_dec(f"DEC:OPP-{idx:02d}", "D10", f"Oportunidade: {opp['title']}", opp.get("evidence_refs"))
    for idx, pr in enumerate(syn.get("priority_decisions") or [], 1):
        if isinstance(pr, dict) and pr.get("title"):
            raw_c = str(pr.get("decision_code") or f"PRIO-{idx:02d}").strip().upper()
            code = f"DEC:{raw_c.replace('DEC-', '').replace('DEC:', '')}"
            add_dec(code, "D11", f"Decisão Prioritária: {pr['title']}", pr.get("evidence_refs"))

    exp_map: Dict[str, Dict[str, Any]] = {}
    d5_dims = ((syn.get("domains_iv_v") or {}).get("domain_v_growth") or {}).get("dimensions") or {}
    raw_exps = list((syn.get("fase_a") or {}).get("experiments") or []) + list((d5_dims.get("D15") or {}).get("causal_experiments_plan") or [])
    for idx, exp in enumerate(raw_exps, 1):
        if not isinstance(exp, dict):
            continue
        lbl = exp.get("experiment") or exp.get("hypothesis") or exp.get("primary_metric") or exp.get("experiment_code")
        if not lbl:
            continue
        raw_code = str(exp.get("experiment_code") or f"{idx:02d}").strip().upper().replace("EXP-", "").replace("EXP:", "")
        code = f"EXP:{raw_code}"[:40]
        if code not in exp_map:
            exp_map[code] = {"code": code, "label": str(lbl)[:300], "payload": exp}
    return list(dec_map.values())[:10], list(exp_map.values())[:8]


def _compute_lineage_and_metrics(
    nodes: Sequence[PrismaEvidenceNode],
    edges: Sequence[PrismaEvidenceEdge],
) -> Dict[str, Any]:
    by_id = {n.id: n for n in nodes}
    in_edges: Dict[int, List[PrismaEvidenceEdge]] = defaultdict(list)
    out_edges: Dict[int, List[PrismaEvidenceEdge]] = defaultdict(list)
    for e in edges:
        out_edges[e.source_node_id].append(e)
        in_edges[e.target_node_id].append(e)

    isolated = [n.node_code for n in nodes if not in_edges[n.id] and not out_edges[n.id]]
    insights = [n for n in nodes if n.node_type == "insight"]
    decisions = [n for n in nodes if n.node_type == "decision"]

    linked_insights = sum(1 for n in insights if any(e.relation_type == "supports" for e in in_edges[n.id]))
    linked_decisions = sum(1 for n in decisions if any(e.relation_type == "informs" for e in in_edges[n.id]))
    orphan_decisions = [n.node_code for n in decisions if not any(e.relation_type == "informs" for e in in_edges[n.id])]
    contradicted_claims = [n.node_code for n in insights if any(e.relation_type == "contradicts" for e in in_edges[n.id])]

    if not insights:
        chain_ratio = 0.0
    else:
        ins_ratio = linked_insights / len(insights)
        if decisions:
            dec_ratio = linked_decisions / len(decisions)
            chain_ratio = round(0.5 * ins_ratio + 0.5 * dec_ratio, 3)
        else:
            chain_ratio = round(ins_ratio, 3)

    lineage: Dict[str, Any] = {}
    for dec in decisions:
        clm_ids = [e.source_node_id for e in in_edges[dec.id] if e.relation_type == "informs" and e.source_node_id in by_id]
        exp_codes = [by_id[e.source_node_id].node_code for e in in_edges[dec.id] if e.relation_type == "validates" and e.source_node_id in by_id]
        ev_codes: List[str] = []
        src_codes: List[str] = []
        has_contra = False
        for cid in clm_ids:
            for e_ev in in_edges[cid]:
                if e_ev.relation_type == "contradicts":
                    has_contra = True
                ev_n = by_id.get(e_ev.source_node_id)
                if ev_n and ev_n.node_type == "evidence":
                    if ev_n.node_code not in ev_codes:
                        ev_codes.append(ev_n.node_code)
                    for e_src in out_edges[ev_n.id]:
                        src_n = by_id.get(e_src.target_node_id)
                        if src_n and src_n.node_type == "source" and src_n.node_code not in src_codes:
                            src_codes.append(src_n.node_code)
        lineage[dec.node_code] = {
            "label": dec.label,
            "dimension": dec.dimension_code,
            "claims": [by_id[cid].node_code for cid in clm_ids],
            "evidence_codes": ev_codes,
            "sources": src_codes,
            "experiments": exp_codes,
            "has_contradictions": has_contra,
        }

    return {
        "nodes_count": len(nodes),
        "edges_count": len(edges),
        "by_node_type": dict(Counter(n.node_type for n in nodes)),
        "by_edge_type": dict(Counter(e.relation_type for e in edges)),
        "by_epistemic_level": dict(Counter(n.epistemic_level for n in nodes)),
        "by_evidence_class": dict(Counter(n.evidence_class for n in nodes)),
        "isolated_nodes_count": len(isolated),
        "isolated_node_codes": isolated[:20],
        "orphan_decisions_count": len(orphan_decisions),
        "orphan_decision_codes": orphan_decisions,
        "contradicted_claims_count": len(contradicted_claims),
        "contradicted_claim_codes": contradicted_claims,
        "chain_integrity_ratio": chain_ratio,
        "decision_lineage": lineage,
    }


def build_study_evidence_graph(
    db: Session,
    *,
    study: PersonaStudy,
    evidences: Sequence[PrismaEvidence],
    claims: Sequence[PrismaClaim],
    synthesis_result: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Constrói (de forma idempotente) os nós e arestas do Evidence Graph PRISMA 2.1 para o estudo."""
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    db.query(PrismaEvidenceEdge).filter(PrismaEvidenceEdge.study_id == study.id).delete(synchronize_session=False)
    db.query(PrismaEvidenceNode).filter(PrismaEvidenceNode.study_id == study.id).delete(synchronize_session=False)
    db.flush()

    nodes_by_code: Dict[str, PrismaEvidenceNode] = {}
    edges_seen: set[tuple[int, int, str]] = set()
    edges_created: List[PrismaEvidenceEdge] = []

    def add_node(*, code: str, node_type: str, evidence_class: str, epistemic_level: str, dimension_code: str, label: str, payload: Optional[Dict[str, Any]] = None) -> PrismaEvidenceNode:
        c = code[:40]
        if c in nodes_by_code:
            return nodes_by_code[c]
        node = PrismaEvidenceNode(
            study_id=study.id, tenant_id=study.tenant_id, node_code=c, node_type=node_type,
            evidence_class=evidence_class, epistemic_level=epistemic_level, dimension_code=dimension_code,
            label=(label or c)[:300], payload_json=payload or {}, status="active",
        )
        db.add(node)
        db.flush()
        nodes_by_code[c] = node
        return node

    def add_edge(src: PrismaEvidenceNode, tgt: PrismaEvidenceNode, rel: str, weight: float = 1.0, rationale: str = "") -> None:
        key = (src.id, tgt.id, rel)
        if key in edges_seen:
            return
        edges_seen.add(key)
        edge = PrismaEvidenceEdge(study_id=study.id, source_node_id=src.id, target_node_id=tgt.id, relation_type=rel, weight=float(weight), rationale=rationale or None)
        db.add(edge)
        edges_created.append(edge)

    ev_nodes_by_id: Dict[int, PrismaEvidenceNode] = {}
    ev_code_by_id: Dict[int, str] = {}
    for ev in evidences or []:
        plat = str(ev.platform or "web").strip()
        ev_cls = infer_evidence_class(plat, str(getattr(ev, "licence_basis", None) or ""))
        src_node = add_node(code=f"SRC:{plat[:32]}", node_type="source", evidence_class=ev_cls, epistemic_level="E1_observed", dimension_code="D04" if ev.territory != "concorrencia" else "D03", label=f"Fonte {plat}", payload={"platform": plat})
        ep_lvl = "E4_hypothesis" if getattr(ev, "licence_basis", None) == "contextual_market_baseline" else "E1_observed"
        ev_node = add_node(code=f"EV:{ev.code}", node_type="evidence", evidence_class=ev_cls, epistemic_level=ep_lvl, dimension_code="D03" if ev.territory == "concorrencia" else "D04", label=str(ev.excerpt or ev.source_title or ev.code)[:300], payload={"evidence_id": ev.id, "code": ev.code, "platform": plat, "url": ev.source_url})
        ev_nodes_by_id[ev.id] = ev_node
        ev_code_by_id[ev.id] = str(ev.code).upper()
        add_edge(ev_node, src_node, "extracted_from", weight=1.0)

    claim_nodes_by_id: Dict[int, PrismaEvidenceNode] = {}
    claim_ev_codes: Dict[int, set[str]] = defaultdict(set)
    ordered_claims: List[tuple[PrismaClaim, PrismaEvidenceNode]] = []
    for cl in claims or []:
        c_node = add_node(code=f"CLM:{cl.code}", node_type="insight", evidence_class="derived", epistemic_level=_claim_epistemic_level(cl), dimension_code=_CLAIM_KIND_TO_DIMENSION.get(cl.kind, "D10"), label=str(cl.text or cl.code)[:300], payload={"claim_id": cl.id, "code": cl.code, "kind": cl.kind, "status": cl.status})
        claim_nodes_by_id[cl.id] = c_node
        ordered_claims.append((cl, c_node))

    if claim_nodes_by_id:
        for lk in db.query(PrismaClaimEvidence).filter(PrismaClaimEvidence.claim_id.in_(list(claim_nodes_by_id.keys()))).all():
            ev_n = ev_nodes_by_id.get(lk.evidence_id)
            cl_n = claim_nodes_by_id.get(lk.claim_id)
            if ev_n and cl_n:
                add_edge(ev_n, cl_n, "contradicts" if lk.role == "counter" else "supports", weight=float(lk.weight or 1.0))
                if lk.evidence_id in ev_code_by_id:
                    claim_ev_codes[lk.claim_id].add(ev_code_by_id[lk.evidence_id])

    decisions_src, exps_src = _extract_decisions_and_experiments(synthesis_result or {})
    dec_nodes: List[PrismaEvidenceNode] = []
    for dec in decisions_src:
        d_node = add_node(code=dec["code"], node_type="decision", evidence_class="derived", epistemic_level="E3_inferred", dimension_code=dec["dim"], label=dec["label"][:300], payload={"dimension": dec["dim"]})
        dec_nodes.append(d_node)
        refs = set(dec.get("refs") or [])
        ranked = sorted(
            ordered_claims,
            key=lambda pair: (
                1 if (refs & claim_ev_codes.get(pair[0].id, set())) else 0,
                1 if pair[0].status == "accepted" else 0,
                int(pair[0].n_sources or 0),
            ),
            reverse=True,
        )
        for _cl, cl_n in ranked[:4]:
            add_edge(cl_n, d_node, "informs", weight=1.0)

    for exp in exps_src:
        exp_node = add_node(code=exp["code"], node_type="experiment", evidence_class="derived", epistemic_level="E4_hypothesis", dimension_code="D15", label=exp["label"], payload=exp["payload"])
        for d_node in dec_nodes[:2]:
            add_edge(exp_node, d_node, "validates", weight=1.0)

    db.flush()
    return _compute_lineage_and_metrics(list(nodes_by_code.values()), edges_created)


def export_evidence_graph_snapshot(db: Session, *, study_id: int) -> Dict[str, Any]:
    """Exporta todos os nós, arestas e linhagem de decisões persistidos para auditoria."""
    nodes = db.query(PrismaEvidenceNode).filter(PrismaEvidenceNode.study_id == study_id).order_by(PrismaEvidenceNode.id.asc()).all()
    edges = db.query(PrismaEvidenceEdge).filter(PrismaEvidenceEdge.study_id == study_id).order_by(PrismaEvidenceEdge.id.asc()).all()
    by_id = {n.id: n.node_code for n in nodes}
    summary = _compute_lineage_and_metrics(nodes, edges)
    return {
        "study_id": study_id,
        "summary": summary,
        "nodes": [{"node_code": n.node_code, "node_type": n.node_type, "evidence_class": n.evidence_class, "epistemic_level": n.epistemic_level, "dimension_code": n.dimension_code, "status": n.status, "label": n.label} for n in nodes],
        "edges": [{"source_code": by_id.get(e.source_node_id, ""), "target_code": by_id.get(e.target_node_id, ""), "relation_type": e.relation_type, "weight": e.weight} for e in edges],
    }


def propagate_node_invalidation(db: Session, *, study_id: int, node_code: str, reason: str = "") -> List[str]:
    """Invalida um nó do Evidence Graph e propaga `needs_review` para nós dependentes a jusante."""
    root = db.query(PrismaEvidenceNode).filter(PrismaEvidenceNode.study_id == study_id, PrismaEvidenceNode.node_code == node_code).first()
    if not root:
        return []
    root.status = "invalidated"
    if reason:
        payload = dict(root.payload_json or {})
        payload["invalidation_reason"] = reason
        root.payload_json = payload

    edges = db.query(PrismaEvidenceEdge).filter(PrismaEvidenceEdge.study_id == study_id, PrismaEvidenceEdge.relation_type.in_(["supports", "informs", "validates"])).all()
    adj: Dict[int, List[int]] = {}
    for e in edges:
        adj.setdefault(e.source_node_id, []).append(e.target_node_id)

    affected_codes: List[str] = []
    visited = {root.id}
    queue: deque[int] = deque(adj.get(root.id, []))
    nodes_by_id = {n.id: n for n in db.query(PrismaEvidenceNode).filter(PrismaEvidenceNode.study_id == study_id).all()}
    while queue:
        nid = queue.popleft()
        if nid in visited:
            continue
        visited.add(nid)
        node = nodes_by_id.get(nid)
        if node is not None:
            node.status = "needs_review"
            affected_codes.append(node.node_code)
        for nxt in adj.get(nid, []):
            if nxt not in visited:
                queue.append(nxt)
    db.flush()
    return affected_codes
