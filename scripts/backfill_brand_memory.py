"""Backfill idempotente de Brand Memory a partir de ClientBriefing, BrandIdentity e PrismaSuggestion."""
from __future__ import annotations

import argparse
import json
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from database.connection import SessionLocal
from database.marco_zero_2_models import BrandMemoryEntry, BrandMemoryRevision
from database.marco_zero_models import PrismaSuggestion
from database.models import BrandIdentity, ClientBriefing, Tenant

_SUGGESTION_FIELD_MAP: Dict[str, Tuple[str, str]] = {
    "target_audience": ("audience", "target_audience"),
    "audience": ("audience", "target_audience"),
    "unique_value_proposition": ("positioning", "unique_value_proposition"),
    "positioning": ("positioning", "unique_value_proposition"),
    "tone_of_voice": ("identity", "tone_of_voice"),
    "business_goal": ("essence", "business_goal"),
    "core_offer": ("offer", "core_offer"),
    "communication_pillars": ("communication", "pillars"),
}


def _confidence_from_float(score: Optional[float]) -> str:
    val = float(score or 0.0)
    if val >= 0.75:
        return "high"
    if val >= 0.45:
        return "medium"
    return "preliminary"


def _active_exists(
    db: Session,
    tenant_id: int,
    block: str,
    field_key: str,
    origin: str,
) -> bool:
    allowed_statuses = ("approved",) if origin == "declared" else ("pending", "approved")
    return (
        db.query(BrandMemoryEntry.id)
        .filter(
            BrandMemoryEntry.tenant_id == tenant_id,
            BrandMemoryEntry.block == block,
            BrandMemoryEntry.field_key == field_key,
            BrandMemoryEntry.origin == origin,
            BrandMemoryEntry.validation_status.in_(allowed_statuses),
        )
        .first()
        is not None
    )


def _create_entry(
    db: Session,
    *,
    tenant_id: int,
    block: str,
    field_key: str,
    value_json: Dict[str, Any],
    origin: str,
    validation_status: str,
    confidence_level: str,
    confidence_reason: str,
    evidence_ids: List[str],
    owner_user_id: Optional[int],
    dry_run: bool,
) -> bool:
    if _active_exists(db, tenant_id, block, field_key, origin):
        return False
    if dry_run:
        return True
    entry = BrandMemoryEntry(
        tenant_id=tenant_id,
        block=block,
        field_key=field_key,
        value_json=value_json,
        origin=origin,
        validation_status=validation_status,
        confidence_level=confidence_level,
        confidence_reason=confidence_reason,
        evidence_ids_json=evidence_ids,
        owner_user_id=owner_user_id,
        version=1,
    )
    db.add(entry)
    db.flush()
    db.add(
        BrandMemoryRevision(
            entry_id=entry.id,
            tenant_id=tenant_id,
            version=1,
            previous_value_json=None,
            new_value_json=value_json,
            previous_status=None,
            new_status=validation_status,
            actor_user_id=owner_user_id,
            change_reason="Backfill inicial idempotente (Sprint T2).",
        )
    )
    return True


def backfill_tenant_brand_memory(
    db: Session,
    tenant_id: Optional[int] = None,
    dry_run: bool = False,
) -> Dict[str, int]:
    q = db.query(Tenant)
    if tenant_id is not None:
        q = q.filter(Tenant.id == tenant_id)
    tenants = q.order_by(Tenant.id.asc()).all()

    stats = {"tenants_scanned": len(tenants), "declared_created": 0, "inferred_created": 0, "skipped_existing": 0}
    for tenant in tenants:
        briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
        identity = db.query(BrandIdentity).filter(BrandIdentity.tenant_id == tenant.id).first()

        declared_candidates: List[Tuple[str, str, Dict[str, Any], str]] = []
        if briefing:
            if (briefing.business_goal or "").strip():
                declared_candidates.append(("essence", "business_goal", {"text": briefing.business_goal.strip()}, "ClientBriefing"))
            if (briefing.target_audience_raw or "").strip():
                declared_candidates.append(("audience", "target_audience", {"text": briefing.target_audience_raw.strip()}, "ClientBriefing"))
            if (briefing.unique_value_proposition_raw or "").strip():
                declared_candidates.append(("positioning", "unique_value_proposition", {"text": briefing.unique_value_proposition_raw.strip()}, "ClientBriefing"))
            if isinstance(briefing.product_ecosystem, dict) and briefing.product_ecosystem:
                declared_candidates.append(("offer", "core_offer", dict(briefing.product_ecosystem), "ClientBriefing"))
            ans = briefing.answers if isinstance(briefing.answers, dict) else {}
            if isinstance(ans.get("tone_of_voice"), str) and ans["tone_of_voice"].strip():
                declared_candidates.append(("identity", "tone_of_voice", {"text": ans["tone_of_voice"].strip()}, "ClientBriefing"))
        if identity and isinstance(identity.dna_payload, dict) and identity.dna_payload:
            declared_candidates.append(("identity", "brand_dna", dict(identity.dna_payload), "BrandIdentity"))

        for block, field_key, val_json, src in declared_candidates:
            created = _create_entry(
                db,
                tenant_id=tenant.id,
                block=block,
                field_key=field_key,
                value_json=val_json,
                origin="declared",
                validation_status="approved",
                confidence_level="high",
                confidence_reason=f"Migrado de {src}.",
                evidence_ids=[],
                owner_user_id=tenant.owner_id,
                dry_run=dry_run,
            )
            if created:
                stats["declared_created"] += 1
            else:
                stats["skipped_existing"] += 1

        pending_sugs = (
            db.query(PrismaSuggestion)
            .filter(PrismaSuggestion.tenant_id == tenant.id, PrismaSuggestion.status == "pending")
            .all()
        )
        for sug in pending_sugs:
            block, field_key = _SUGGESTION_FIELD_MAP.get(sug.field, ("communication", sug.field[:80]))
            created = _create_entry(
                db,
                tenant_id=tenant.id,
                block=block,
                field_key=field_key,
                value_json={"text": sug.proposed_value, "suggestion_id": sug.id, "label": sug.field_label},
                origin="inferred",
                validation_status="pending",
                confidence_level=_confidence_from_float(sug.confidence),
                confidence_reason=sug.rationale or "Sugestão PRISMA migrada como pendente.",
                evidence_ids=list(sug.evidence_codes or []),
                owner_user_id=None,
                dry_run=dry_run,
            )
            if created:
                stats["inferred_created"] += 1
            else:
                stats["skipped_existing"] += 1

    if not dry_run:
        db.commit()
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Backfill idempotente da Brand Memory 2.0")
    parser.add_argument("--tenant-id", type=int, default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    db = SessionLocal()
    try:
        res = backfill_tenant_brand_memory(db, tenant_id=args.tenant_id, dry_run=args.dry_run)
        print(json.dumps(res, indent=2, ensure_ascii=False))
    finally:
        db.close()


if __name__ == "__main__":
    main()
