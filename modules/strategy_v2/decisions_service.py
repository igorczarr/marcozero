"""Serviço de decisões estratégicas rastreáveis (`BrandDecision`)."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from database.marco_zero_2_models import BrandDecision
from database.marco_zero_models import Opportunity
from database.models import Tenant, User
from modules.brand_memory.serialization import actor_payload, iso_dt

VALID_DECISION_STATUSES = ("active", "in_review", "completed", "archived")
DEFAULT_HORIZON_MIX: Dict[str, Any] = {
    "brand_building_pct": 60,
    "commercial_activation_pct": 40,
    "rationale": "Referência Dual-Horizon adaptável ao estágio do negócio.",
}


def serialize_decision(db: Session, decision: BrandDecision) -> Dict[str, Any]:
    return {
        "id": decision.id,
        "tenant_id": decision.tenant_id,
        "title": decision.title,
        "objective": decision.objective,
        "rationale": decision.rationale,
        "evidence_ids": list(decision.evidence_ids_json or []),
        "horizon_mix": dict(decision.horizon_mix_json or DEFAULT_HORIZON_MIX),
        "success_criteria": decision.success_criteria,
        "review_date": iso_dt(decision.review_date),
        "owner_actor": actor_payload(db, decision.owner_user_id, decision.tenant_id),
        "status": decision.status,
        "created_at": iso_dt(decision.created_at),
        "updated_at": iso_dt(decision.updated_at),
    }


def list_decisions(
    db: Session,
    tenant_id: int,
    status_filter: Optional[str] = None,
) -> List[BrandDecision]:
    q = db.query(BrandDecision).filter(BrandDecision.tenant_id == tenant_id)
    if status_filter:
        clean = status_filter.strip().lower()
        if clean not in VALID_DECISION_STATUSES:
            raise ValueError(f"Status inválido: '{status_filter}'.")
        q = q.filter(BrandDecision.status == clean)
    return q.order_by(BrandDecision.updated_at.desc(), BrandDecision.id.desc()).all()


def _parse_review_date(raw: Optional[str]) -> Optional[datetime]:
    if not raw or not raw.strip():
        return None
    dt = datetime.fromisoformat(raw.strip().replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def create_decision(
    db: Session,
    *,
    tenant: Tenant,
    actor: User,
    title: str,
    objective: str,
    rationale: str,
    success_criteria: str,
    evidence_ids: Optional[List[str]] = None,
    horizon_mix: Optional[Dict[str, Any]] = None,
    review_date: Optional[str] = None,
    opportunity_id: Optional[int] = None,
) -> BrandDecision:
    fields = {"title": title, "objective": objective, "rationale": rationale, "success_criteria": success_criteria}
    for name, val in fields.items():
        if not (val or "").strip():
            raise ValueError(f"Campo obrigatório não preenchido: '{name}'.")

    evidences = list(dict.fromkeys(str(e).strip() for e in (evidence_ids or []) if str(e).strip()))
    if opportunity_id is not None:
        opp = (
            db.query(Opportunity)
            .filter(Opportunity.id == opportunity_id, Opportunity.tenant_id == tenant.id)
            .first()
        )
        if not opp:
            raise LookupError("Oportunidade não encontrada neste workspace.")
        opp.status = "accepted"
        if opp.prisma_claim_id and opp.prisma_claim_id not in evidences:
            evidences.append(opp.prisma_claim_id)

    decision = BrandDecision(
        tenant_id=tenant.id,
        title=title.strip(),
        objective=objective.strip(),
        rationale=rationale.strip(),
        evidence_ids_json=evidences,
        horizon_mix_json=dict(horizon_mix or DEFAULT_HORIZON_MIX),
        success_criteria=success_criteria.strip(),
        review_date=_parse_review_date(review_date),
        owner_user_id=actor.id,
        status="active",
    )
    db.add(decision)
    db.commit()
    db.refresh(decision)
    return decision


def update_decision(
    db: Session,
    *,
    tenant_id: int,
    decision_id: int,
    patch_data: Dict[str, Any],
) -> BrandDecision:
    decision = (
        db.query(BrandDecision)
        .filter(BrandDecision.id == decision_id, BrandDecision.tenant_id == tenant_id)
        .first()
    )
    if not decision:
        raise LookupError("Decisão não encontrada neste workspace.")

    if "status" in patch_data and patch_data["status"] is not None:
        next_status = str(patch_data["status"]).strip().lower()
        if next_status not in VALID_DECISION_STATUSES:
            raise ValueError(f"Status inválido: '{next_status}'.")
        decision.status = next_status

    for key in ("title", "objective", "rationale", "success_criteria"):
        if key in patch_data and patch_data[key] is not None:
            val = str(patch_data[key]).strip()
            if not val:
                raise ValueError(f"'{key}' não pode ficar vazio.")
            setattr(decision, key, val)

    if "evidence_ids" in patch_data and patch_data["evidence_ids"] is not None:
        decision.evidence_ids_json = list(dict.fromkeys(str(e).strip() for e in patch_data["evidence_ids"] if str(e).strip()))
    if "horizon_mix" in patch_data and patch_data["horizon_mix"] is not None:
        decision.horizon_mix_json = dict(patch_data["horizon_mix"])
    if "review_date" in patch_data and patch_data["review_date"] is not None:
        decision.review_date = _parse_review_date(str(patch_data["review_date"]))

    db.commit()
    db.refresh(decision)
    return decision
