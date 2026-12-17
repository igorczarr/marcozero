"""
MARCO ZERO — Construtor e Propagador de Linhagem do Evidence Graph PRISMA 2.0 (`evidence_graph.py`).

Cadeia rastreável persistida por estudo:
  Source (`SRC:*`) <-extracted_from- Evidence (`EV:E0xx`) -supports|contradicts-> Insight (`CLM:C-xx`)
  -informs-> Decision (`DEC:01..N`) <-validates|refutes- Experiment (`EXP:01..N`)
"""
from __future__ import annotations

from collections import Counter, deque
from typing import Any, Dict, List, Optional, Sequence

from sqlalchemy.orm import Session

from database.marco_zero_models import (
    PrismaClaim,
    PrismaClaimEvidence,
    PrismaEvidence,
    PrismaEvidenceEdge,
    PrismaEvidenceNode,
)
from database.models import PersonaStudy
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


def build_study_evidence_graph(
    db: Session,
    *,
    study: PersonaStudy,
    evidences: Sequence[PrismaEvidence],
    claims: Sequence[PrismaClaim],
    synthesis_result: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Constrói (de forma idempotente) os nós e arestas do Evidence Graph para o estudo."""
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    # Reconstrói de forma limpa e idempotente para este estudo
    db.query(PrismaEvidenceEdge).filter(PrismaEvidenceEdge.study_id == study.id).delete(synchronize_session=False)
    db.query(PrismaEvidenceNode).filter(PrismaEvidenceNode.study_id == study.id).delete(synchronize_session=False)
    db.flush()

    nodes_by_code: Dict[str, PrismaEvidenceNode] = {}
    edges_seen: set[tuple[int, int, str]] = set()
    edges_created: List[PrismaEvidenceEdge] = []

    def add_node(
        *,
        code: str,
        node_type: str,
        evidence_class: str,
        epistemic_level: str,
        dimension_code: str,
        label: str,
        payload: Optional[Dict[str, Any]] = None,
    ) -> PrismaEvidenceNode:
        c = code[:40]
        if c in nodes_by_code:
            return nodes_by_code[c]
        node = PrismaEvidenceNode(
            study_id=study.id,
            tenant_id=study.tenant_id,
            node_code=c,
            node_type=node_type,
            evidence_class=evidence_class,
            epistemic_level=epistemic_level,
            dimension_code=dimension_code,
            label=(label or c)[:300],
            payload_json=payload or {},
            status="active",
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
        edge = PrismaEvidenceEdge(
            study_id=study.id,
            source_node_id=src.id,
            target_node_id=tgt.id,
            relation_type=rel,
            weight=float(weight),
            rationale=rationale or None,
        )
        db.add(edge)
        edges_created.append(edge)

    # 1. Nós de Fonte (`SRC`) + Evidência (`EV`)
    ev_nodes_by_id: Dict[int, PrismaEvidenceNode] = {}
    ev_nodes_by_code: Dict[str, PrismaEvidenceNode] = {}
    for ev in evidences or []:
        plat = str(ev.platform or "web").strip()
        ev_cls = infer_evidence_class(plat, str(getattr(ev, "licence_basis", None) or ""))
        src_node = add_node(
            code=f"SRC:{plat[:32]}",
            node_type="source",
            evidence_class=ev_cls,
            epistemic_level="E1_observed",
            dimension_code="D04" if ev.territory != "concorrencia" else "D03",
            label=f"Fonte {plat}",
            payload={"platform": plat},
        )
        ep_lvl = "E4_hypothesis" if getattr(ev, "licence_basis", None) == "contextual_market_baseline" else "E1_observed"
        ev_node = add_node(
            code=f"EV:{ev.code}",
            node_type="evidence",
            evidence_class=ev_cls,
            epistemic_level=ep_lvl,
            dimension_code="D03" if ev.territory == "concorrencia" else "D04",
            label=str(ev.excerpt or ev.source_title or ev.code)[:300],
            payload={"evidence_id": ev.id, "code": ev.code, "platform": plat, "url": ev.source_url},
        )
        ev_nodes_by_id[ev.id] = ev_node
        ev_nodes_by_code[str(ev.code).upper()] = ev_node
        add_edge(ev_node, src_node, "extracted_from", weight=1.0)

    # 2. Nós de Constructo/Insight (`CLM`) + arestas com Evidência
    claim_nodes_by_id: Dict[int, PrismaEvidenceNode] = {}
    claim_nodes_by_kind: Dict[str, List[PrismaEvidenceNode]] = {}
    for cl in claims or []:
        c_node = add_node(
            code=f"CLM:{cl.code}",
            node_type="insight",
            evidence_class="derived",
            epistemic_level=_claim_epistemic_level(cl),
            dimension_code=_CLAIM_KIND_TO_DIMENSION.get(cl.kind, "D10"),
            label=str(cl.text or cl.code)[:300],
            payload={"claim_id": cl.id, "code": cl.code, "kind": cl.kind, "status": cl.status},
        )
        claim_nodes_by_id[cl.id] = c_node
        claim_nodes_by_kind.setdefault(cl.kind, []).append(c_node)

    if claim_nodes_by_id:
        links = (
            db.query(PrismaClaimEvidence)
            .filter(PrismaClaimEvidence.claim_id.in_(list(claim_nodes_by_id.keys())))
            .all()
        )
        for lk in links:
            ev_n = ev_nodes_by_id.get(lk.evidence_id)
            cl_n = claim_nodes_by_id.get(lk.claim_id)
            if ev_n and cl_n:
                rel = "contradicts" if lk.role == "counter" else "supports"
                add_edge(ev_n, cl_n, rel, weight=float(lk.weight or 1.0))

    # 3. Nós de Decisão Estratégica (`DEC`) + Experimento (`EXP`)
    syn = synthesis_result or {}
    decisions_src: List[Dict[str, str]] = []
    for idx, opt in enumerate((syn.get("fase_s") or {}).get("positioning_options") or [], 1):
        if isinstance(opt, dict) and (opt.get("name") or opt.get("core_promise")):
            decisions_src.append({
                "code": f"DEC:POS-{idx:02d}",
                "dim": "D11",
                "label": f"Posicionamento: {opt.get('name') or opt.get('core_promise')}",
            })
    for idx, card in enumerate((syn.get("fase_s") or {}).get("opportunity_cards") or [], 1):
        if isinstance(card, dict) and card.get("title"):
            decisions_src.append({
                "code": f"DEC:OPP-{idx:02d}",
                "dim": "D10",
                "label": f"Oportunidade: {card['title']}",
            })

    dec_nodes: List[PrismaEvidenceNode] = []
    for dec in decisions_src[:6]:
        d_node = add_node(
            code=dec["code"],
            node_type="decision",
            evidence_class="derived",
            epistemic_level="E3_inferred",
            dimension_code=dec["dim"],
            label=dec["label"][:300],
            payload={"dimension": dec["dim"]},
        )
        dec_nodes.append(d_node)
        for cl_n in list(claim_nodes_by_id.values())[:4]:
            add_edge(cl_n, d_node, "informs", weight=1.0)

    for idx, exp in enumerate((syn.get("fase_a") or {}).get("experiments") or [], 1):
        if isinstance(exp, dict) and exp.get("experiment"):
            exp_node = add_node(
                code=f"EXP:{idx:02d}",
                node_type="experiment",
                evidence_class="derived",
                epistemic_level="E4_hypothesis",
                dimension_code="D15",
                label=str(exp["experiment"])[:300],
                payload=exp,
            )
            for d_node in dec_nodes[:2]:
                add_edge(exp_node, d_node, "validates", weight=1.0)

    db.flush()

    by_type = Counter(n.node_type for n in nodes_by_code.values())
    by_ep = Counter(n.epistemic_level for n in nodes_by_code.values())
    by_cls = Counter(n.evidence_class for n in nodes_by_code.values())
    total_nodes = len(nodes_by_code)
    linked_insights = sum(
        1 for n in nodes_by_code.values()
        if n.node_type == "insight" and any(e.target_node_id == n.id for e in edges_created)
    )
    total_insights = by_type.get("insight", 0)
    chain_ratio = round(linked_insights / total_insights, 3) if total_insights > 0 else (1.0 if total_nodes > 0 else 0.0)

    return {
        "nodes_count": total_nodes,
        "edges_count": len(edges_created),
        "by_node_type": dict(by_type),
        "by_epistemic_level": dict(by_ep),
        "by_evidence_class": dict(by_cls),
        "chain_integrity_ratio": chain_ratio,
    }


def propagate_node_invalidation(
    db: Session,
    *,
    study_id: int,
    node_code: str,
    reason: str = "",
) -> List[str]:
    """Invalida um nó do Evidence Graph e propaga `needs_review` para nós dependentes a jusante."""
    root = (
        db.query(PrismaEvidenceNode)
        .filter(PrismaEvidenceNode.study_id == study_id, PrismaEvidenceNode.node_code == node_code)
        .first()
    )
    if not root:
        return []

    root.status = "invalidated"
    if reason:
        payload = dict(root.payload_json or {})
        payload["invalidation_reason"] = reason
        root.payload_json = payload

    edges = (
        db.query(PrismaEvidenceEdge)
        .filter(
            PrismaEvidenceEdge.study_id == study_id,
            PrismaEvidenceEdge.relation_type.in_(["supports", "informs", "validates"]),
        )
        .all()
    )
    adj: Dict[int, List[int]] = {}
    for e in edges:
        adj.setdefault(e.source_node_id, []).append(e.target_node_id)

    affected_codes: List[str] = []
    visited = {root.id}
    queue: deque[int] = deque(adj.get(root.id, []))
    nodes_by_id = {
        n.id: n
        for n in db.query(PrismaEvidenceNode).filter(PrismaEvidenceNode.study_id == study_id).all()
    }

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
