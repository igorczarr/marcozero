"""Handlers de execução por nível de risco (L1-L4) e serialização do Copilot v2."""
from __future__ import annotations

from typing import Any, Dict, Tuple
import uuid

from sqlalchemy import inspect as sa_inspect, text
from sqlalchemy.orm import Session

from database.marco_zero_2_models import BrandDecision, BrandMemoryEntry, CopilotActionLog
from database.marco_zero_models import ContentAsset
from database.mission_models import ClientMission, ClientPlan
from database.models import Tenant, User
from database.studio_v3_models import StudioPlan
from modules.brand_memory.governance import list_entries, review_entry, upsert_declared_entry
from modules.brand_memory.serialization import iso_dt, serialize_entry, validate_block
from modules.brand_memory.sufficiency import compute_sufficiency
from modules.strategy_v2.brand_health_service import compute_brand_health
from modules.strategy_v2.decisions_service import (
    create_decision,
    serialize_decision,
    update_decision,
)
from modules.strategy_v2.overview_service import build_overview_cockpit
from modules.studio.approvals import create_batch_approval


def serialize_action_log(log: CopilotActionLog, *, replayed: bool = False) -> Dict[str, Any]:
    revert_kind = (log.revert_reference_json or {}).get("kind")
    return {
        "found": True,
        "operation_id": log.id,
        "idempotency_key": log.idempotency_key,
        "tenant_id": log.tenant_id,
        "actor_user_id": log.actor_user_id,
        "risk_level": log.risk_level,
        "operation_type": log.operation_type,
        "status": log.status,
        "replayed": replayed,
        "diff_before_after": log.diff_before_after_json,
        "result_payload": log.result_payload_json,
        "revert_available": bool(log.status == "completed" and log.risk_level in (2, 3) and revert_kind),
        "authorized_at": iso_dt(log.authorized_at),
        "completed_at": iso_dt(log.completed_at),
    }


def exec_l1(db: Session, tenant: Tenant, op: str, payload: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    if op == "read_brand_memory":
        entries = [serialize_entry(db, e) for e in list_entries(db, tenant.id)]
        return {"entries": entries, "sufficiency": compute_sufficiency(db, tenant)}, {}
    if op == "read_brand_health":
        return compute_brand_health(db, tenant, window_days=int(payload.get("window_days", 30)), persist=False), {}
    return build_overview_cockpit(db, tenant), {}


def exec_l2(db: Session, tenant: Tenant, op: str, payload: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    title = str(payload.get("title") or "").strip()
    decision_id = int(payload["decision_id"]) if payload.get("decision_id") is not None else None
    if op == "create_draft_asset":
        asset = ContentAsset(
            tenant_id=tenant.id,
            title=title[:255],
            channel=str(payload.get("channel") or "instagram")[:50],
            format=str(payload.get("format") or "carrossel")[:50],
            status="draft",
            concept=payload.get("concept"),
            angle=payload.get("angle"),
            hook=payload.get("hook"),
            body=payload.get("body"),
            cta=payload.get("cta"),
            visual_direction=payload.get("visual_direction"),
        )
        db.add(asset)
        db.flush()
        if decision_id is not None and db.bind is not None:
            cols = {c["name"] for c in sa_inspect(db.bind).get_columns("content_assets")}
            if "decision_id" in cols:
                db.execute(
                    text("UPDATE content_assets SET decision_id = :did WHERE id = :aid"),
                    {"did": decision_id, "aid": asset.id},
                )
        return (
            {"asset": {"id": asset.id, "title": asset.title, "status": asset.status, "decision_id": decision_id}},
            {"kind": "delete_content_asset", "asset_id": asset.id},
        )

    plan = db.query(ClientPlan).filter(ClientPlan.tenant_id == tenant.id).first()
    if not plan:
        plan = ClientPlan(tenant_id=tenant.id, cycle=1)
        db.add(plan)
        db.flush()
    mission = ClientMission(
        plan_id=plan.id,
        tenant_id=tenant.id,
        template_code=f"copilot_{uuid.uuid4().hex[:8]}",
        area=str(payload.get("area") or "estrategia")[:30],
        status="PLANNED",
        priority=str(payload.get("priority") or "normal")[:20],
        why_it_matters=payload.get("why_it_matters"),
        content={
            "title": title,
            "summary": payload.get("summary") or "",
            "instructions": payload.get("instructions") or [],
            "decision_id": decision_id,
        },
    )
    db.add(mission)
    db.flush()
    return (
        {"mission": {"id": mission.id, "title": title, "status": mission.status, "decision_id": decision_id}},
        {"kind": "delete_client_mission", "mission_id": mission.id},
    )


def exec_l3(
    db: Session, tenant: Tenant, actor: User, op: str, payload: Dict[str, Any]
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    if op == "upsert_brand_memory_entry":
        block = validate_block(str(payload.get("block") or ""))
        field_key = str(payload.get("field_key") or "").strip()
        prev = (
            db.query(BrandMemoryEntry)
            .filter(
                BrandMemoryEntry.tenant_id == tenant.id,
                BrandMemoryEntry.block == block,
                BrandMemoryEntry.field_key == field_key,
                BrandMemoryEntry.validation_status == "approved",
            )
            .first()
        )
        prev_id = prev.id if prev else None
        entry = upsert_declared_entry(
            db,
            tenant=tenant,
            actor=actor,
            block=block,
            field_key=field_key,
            value_json=dict(payload.get("value_json") or {}),
            confidence_level=str(payload.get("confidence_level") or "high"),
            confidence_reason=payload.get("confidence_reason"),
            evidence_ids=list(payload.get("evidence_ids") or []),
            change_reason=payload.get("change_reason") or "Alterado via Copilot v2.",
        )
        return (
            {"entry": serialize_entry(db, entry)},
            {"kind": "restore_brand_memory_upsert", "created_entry_id": entry.id, "previous_entry_id": prev_id},
        )

    if op == "review_brand_memory_entry":
        entry_id = int(payload["entry_id"])
        target = (
            db.query(BrandMemoryEntry)
            .filter(BrandMemoryEntry.id == entry_id, BrandMemoryEntry.tenant_id == tenant.id)
            .first()
        )
        assert target is not None
        prev_status, prev_val, prev_origin = target.validation_status, dict(target.value_json or {}), target.origin
        superseded_ids = [
            e.id
            for e in db.query(BrandMemoryEntry)
            .filter(
                BrandMemoryEntry.tenant_id == tenant.id,
                BrandMemoryEntry.block == target.block,
                BrandMemoryEntry.field_key == target.field_key,
                BrandMemoryEntry.validation_status == "approved",
                BrandMemoryEntry.id != target.id,
            )
            .all()
        ]
        updated = review_entry(
            db,
            tenant=tenant,
            actor=actor,
            entry_id=entry_id,
            action=str(payload.get("action") or ""),
            edited_value=payload.get("edited_value"),
            reason=payload.get("reason") or "Revisado via Copilot v2.",
        )
        return (
            {"entry": serialize_entry(db, updated)},
            {
                "kind": "restore_brand_memory_review",
                "entry_id": updated.id,
                "previous_status": prev_status,
                "previous_value_json": prev_val,
                "previous_origin": prev_origin,
                "superseded_entry_ids": superseded_ids,
            },
        )

    if op == "create_decision":
        decision = create_decision(
            db,
            tenant=tenant,
            actor=actor,
            title=str(payload.get("title") or ""),
            objective=str(payload.get("objective") or ""),
            rationale=str(payload.get("rationale") or ""),
            success_criteria=str(payload.get("success_criteria") or ""),
            evidence_ids=list(payload.get("evidence_ids") or []),
            horizon_mix=payload.get("horizon_mix"),
            review_date=payload.get("review_date"),
            opportunity_id=payload.get("opportunity_id"),
        )
        return (
            {"decision": serialize_decision(db, decision)},
            {"kind": "archive_created_decision", "decision_id": decision.id},
        )

    decision_id = int(payload["decision_id"])
    dec = db.query(BrandDecision).filter(BrandDecision.id == decision_id, BrandDecision.tenant_id == tenant.id).first()
    assert dec is not None
    patch = dict(payload.get("patch") or {})
    prev_fields = {
        "title": dec.title,
        "objective": dec.objective,
        "rationale": dec.rationale,
        "success_criteria": dec.success_criteria,
        "evidence_ids": list(dec.evidence_ids_json or []),
        "horizon_mix": dict(dec.horizon_mix_json or {}),
        "review_date": iso_dt(dec.review_date),
        "status": dec.status,
    }
    updated_dec = update_decision(db, tenant_id=tenant.id, decision_id=decision_id, patch_data=patch)
    return (
        {"decision": serialize_decision(db, updated_dec)},
        {"kind": "restore_decision_fields", "decision_id": updated_dec.id, "previous_fields": prev_fields},
    )


def exec_l4(
    db: Session, tenant: Tenant, actor: User, op: str, payload: Dict[str, Any]
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    if op == "issue_external_approval_link":
        plan = db.query(StudioPlan).filter(StudioPlan.id == int(payload["plan_id"]), StudioPlan.tenant_id == tenant.id).first()
        assert plan is not None
        res = create_batch_approval(
            db,
            tenant=tenant,
            plan=plan,
            item_ids=list(payload.get("item_ids") or []),
            reviewer_name=payload.get("reviewer_name"),
            reviewer_email=payload.get("reviewer_email"),
            ttl_days=int(payload.get("ttl_days") or 7),
            created_by_id=actor.id,
        )
        if not res.get("included_item_ids"):
            raise ValueError("Nenhuma peça elegível para emissão de link externo.")
        return {"approval_link": res}, {"reversible": False}

    if op == "delete_draft_asset":
        asset = db.query(ContentAsset).filter(ContentAsset.id == int(payload["asset_id"]), ContentAsset.tenant_id == tenant.id).first()
        assert asset is not None
        if asset.status not in ("idea", "draft"):
            raise ValueError("Peças aprovadas, agendadas ou publicadas são imutáveis (CA-04).")
        deleted_id = asset.id
        db.delete(asset)
        return {"deleted_asset_id": deleted_id}, {"reversible": False}

    decision = db.query(BrandDecision).filter(BrandDecision.id == int(payload["decision_id"]), BrandDecision.tenant_id == tenant.id).first()
    assert decision is not None
    decision.status = "archived"
    return {"decision": serialize_decision(db, decision)}, {"reversible": False}
