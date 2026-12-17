"""
PRISMA 2.0 — Decision Learning Loop Causal (`decision_loop.py`).
Registra desfechos reais de experimentos (`validated`, `refuted`, `inconclusive`)
no Evidence Graph (`PrismaEvidenceNode` + `PrismaEvidenceEdge`):
- Quando refutado: chama `propagate_node_invalidation` para marcar nós dependentes (`DEC:*`) como `needs_review`.
- Quando validado com amostra > 0: promove o experimento a `E1_observed` e decisões vinculadas a `E2_corroborated`.
"""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from database.models import PersonaStudy
from database.marco_zero_models import PrismaEvidenceEdge, PrismaEvidenceNode
from modules.prisma_engine.evidence_graph import propagate_node_invalidation

_ALLOWED_OUTCOMES = {"validated", "refuted", "inconclusive"}


def _normalize_code(prefix: str, code: str) -> str:
    clean = (code or "").strip()
    if clean.upper().startswith(f"{prefix}:"):
        return clean[:40]
    return f"{prefix}:{clean}"[:40]


def _get_or_create_node(
    db: Session,
    *,
    study_id: int,
    tenant_id: int,
    node_code: str,
    node_type: str,
    dimension_code: str,
    label: str,
    epistemic_level: str,
) -> PrismaEvidenceNode:
    node = (
        db.query(PrismaEvidenceNode)
        .filter(PrismaEvidenceNode.study_id == study_id, PrismaEvidenceNode.node_code == node_code)
        .first()
    )
    if node is not None:
        return node
    node = PrismaEvidenceNode(
        study_id=study_id,
        tenant_id=tenant_id,
        node_code=node_code[:40],
        node_type=node_type,
        evidence_class="A_primary" if node_type == "experiment" else "derived",
        epistemic_level=epistemic_level,
        dimension_code=dimension_code,
        label=label[:300],
        payload_json={},
        status="active",
    )
    db.add(node)
    db.flush()
    return node


def _ensure_validates_edge(
    db: Session,
    *,
    study_id: int,
    exp_node: PrismaEvidenceNode,
    dec_node: PrismaEvidenceNode,
) -> None:
    existing = (
        db.query(PrismaEvidenceEdge)
        .filter(
            PrismaEvidenceEdge.study_id == study_id,
            PrismaEvidenceEdge.source_node_id == exp_node.id,
            PrismaEvidenceEdge.target_node_id == dec_node.id,
        )
        .first()
    )
    if existing is None:
        db.add(
            PrismaEvidenceEdge(
                study_id=study_id,
                source_node_id=exp_node.id,
                target_node_id=dec_node.id,
                relation_type="validates",
                weight=1.0,
                rationale="Vínculo causal Decision Learning Loop",
            )
        )
        db.flush()


def record_experiment_outcome(
    db: Session,
    *,
    study_id: int,
    experiment_code: str,
    outcome: str,
    metric_observed: str,
    baseline_value: Optional[float] = None,
    sample_size: int = 0,
    target_decision_code: Optional[str] = None,
    notes: str = "",
) -> Dict[str, Any]:
    """Persiste desfecho empírico de experimento e propaga efeitos causais no Evidence Graph."""
    norm_outcome = (outcome or "").strip().lower()
    if norm_outcome not in _ALLOWED_OUTCOMES:
        raise ValueError(f"outcome inválido '{outcome}'. Use: {sorted(_ALLOWED_OUTCOMES)}")

    study = db.query(PersonaStudy).filter(PersonaStudy.id == study_id).first()
    if study is None:
        raise ValueError(f"Estudo {study_id} não encontrado.")

    exp_code = _normalize_code("EXP", experiment_code)
    exp_node = _get_or_create_node(
        db,
        study_id=study_id,
        tenant_id=study.tenant_id,
        node_code=exp_code,
        node_type="experiment",
        dimension_code="D15",
        label=f"Experimento {experiment_code}",
        epistemic_level="E4_hypothesis",
    )

    if target_decision_code:
        dec_code = _normalize_code("DEC", target_decision_code)
        dec_node = _get_or_create_node(
            db,
            study_id=study_id,
            tenant_id=study.tenant_id,
            node_code=dec_code,
            node_type="decision",
            dimension_code="D11",
            label=f"Decisão {target_decision_code}",
            epistemic_level="E4_hypothesis",
        )
        _ensure_validates_edge(db, study_id=study_id, exp_node=exp_node, dec_node=dec_node)

    payload = dict(exp_node.payload_json or {})
    payload.update(
        {
            "last_outcome": norm_outcome,
            "metric_observed": metric_observed,
            "baseline_value": baseline_value,
            "sample_size": int(sample_size or 0),
            "notes": notes,
            "recorded_at": datetime.now(timezone.utc).isoformat(),
        }
    )
    exp_node.payload_json = payload

    affected_codes: List[str] = []
    if norm_outcome == "refuted":
        exp_node.epistemic_level = "E1_observed"
        affected_codes = propagate_node_invalidation(
            db,
            study_id=study_id,
            node_code=exp_code,
            reason=notes or f"Experimento {exp_code} refutado ({metric_observed})",
        )
    elif norm_outcome == "validated":
        exp_node.status = "validated"
        exp_node.epistemic_level = "E1_observed" if int(sample_size or 0) > 0 else "E3_inferred"
        if int(sample_size or 0) > 0:
            edges = (
                db.query(PrismaEvidenceEdge)
                .filter(
                    PrismaEvidenceEdge.study_id == study_id,
                    PrismaEvidenceEdge.source_node_id == exp_node.id,
                    PrismaEvidenceEdge.relation_type == "validates",
                )
                .all()
            )
            tgt_ids = [e.target_node_id for e in edges]
            if tgt_ids:
                targets = db.query(PrismaEvidenceNode).filter(PrismaEvidenceNode.id.in_(tgt_ids)).all()
                for tgt in targets:
                    tgt.epistemic_level = "E2_corroborated"
                    if tgt.status == "needs_review":
                        tgt.status = "active"
                    affected_codes.append(tgt.node_code)
    else:
        exp_node.status = "inconclusive"
        exp_node.epistemic_level = "E4_hypothesis"

    db.commit()
    return {
        "study_id": study_id,
        "experiment_node_code": exp_code,
        "outcome": norm_outcome,
        "epistemic_level": exp_node.epistemic_level,
        "affected_nodes": affected_codes,
        "summary": get_decision_learning_summary(db, study_id=study_id),
    }


def get_decision_learning_summary(db: Session, *, study_id: int) -> Dict[str, Any]:
    """Sumariza o estado vivo das decisões e experimentos de campo do estudo."""
    nodes = db.query(PrismaEvidenceNode).filter(PrismaEvidenceNode.study_id == study_id).all()
    dec_counts: Counter[str] = Counter()
    exp_outcomes: Counter[str] = Counter()
    needs_review_codes: List[str] = []

    for n in nodes:
        if n.node_type == "decision":
            dec_counts[n.status or "active"] += 1
            if n.status == "needs_review":
                needs_review_codes.append(n.node_code)
        elif n.node_type == "experiment":
            last_out = ((n.payload_json or {}).get("last_outcome") if isinstance(n.payload_json, dict) else None)
            exp_outcomes[str(last_out or "pending")] += 1

    total_exps = sum(exp_outcomes.values())
    validated_exps = exp_outcomes.get("validated", 0)
    validation_rate = round(validated_exps / total_exps, 3) if total_exps > 0 else 0.0

    return {
        "study_id": study_id,
        "decisions_total": sum(dec_counts.values()),
        "decisions_by_status": dict(dec_counts),
        "decisions_needs_review_codes": needs_review_codes,
        "experiments_total": total_exps,
        "experiments_by_outcome": dict(exp_outcomes),
        "empirical_validation_rate": validation_rate,
    }
