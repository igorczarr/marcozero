"""
MARCO ZERO — Aprovação interna e externa (link público sem login) — Fase 6.

Segurança:
- O token bruto (`secrets.token_urlsafe(24)`) é devolvido UMA única vez na criação;
- O banco armazena exclusivamente hashes SHA-256 (`batch_token_hash` para o lote e
  `public_token_hash = sha256(f"{raw_token}:{item_id}")` por peça);
- Links respeitam expiração (`expires_at`), exigem comentário obrigatório ao pedir ajustes
  e atualizam automaticamente o estado de `StudioPlanItem` e `ContentAsset`.
"""
from __future__ import annotations

import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Sequence

from sqlalchemy import or_
from sqlalchemy.orm import Session

from database.marco_zero_models import ContentAsset
from database.models import BrandIdentity, ClientBriefing, Tenant, User
from database.studio_v3_models import StudioApprovalRequest, StudioPlan, StudioPlanItem
from modules.billing.access import resolve_access
from modules.prisma_engine.dossier_store import get_latest_dossier
from modules.prisma_ml.brand_guard import build_verifiable_brand_system, evaluate_brand_guard
from modules.studio.batch_production import (
    FORMAT_TO_DISPLAY,
    _find_latest_asset_for_item,
    serialize_production_queue_item,
)
from modules.studio.domain_vocabulary import PlanItemStatus, resolve_studio_capabilities
from modules.studio.live_metrics import _collect_items_in_plan_scope


def _resolve_tenant_brand_system(db: Session, tenant: Optional[Tenant]) -> Dict[str, Any]:
    if not tenant:
        return {}
    study = get_latest_dossier(db, tenant.id, only_completed=True)
    if study and isinstance(study.synthesis_result, dict):
        bs = study.synthesis_result.get("brand_system")
        if isinstance(bs, dict) and bs:
            return bs
    ident = db.query(BrandIdentity).filter(BrandIdentity.tenant_id == tenant.id).first()
    if ident and isinstance(ident.dna_payload, dict) and ident.dna_payload.get("forbidden_terms"):
        return ident.dna_payload
    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    raw = briefing.raw_data if (briefing and isinstance(briefing.raw_data, dict)) else {}
    bp = raw.get("business_profile") if isinstance(raw.get("business_profile"), dict) else {}
    bp_meta = raw.get("business_profile_meta") if isinstance(raw.get("business_profile_meta"), dict) else {}
    return build_verifiable_brand_system(
        {"study_name": tenant.niche or "Negócios", "owner_name": tenant.name or "Marca"},
        business_profile=bp,
        business_profile_meta=bp_meta,
    )


def audit_plan_item_brand_guard(
    db: Session,
    *,
    tenant: Tenant,
    item: StudioPlanItem,
    asset: Optional[ContentAsset] = None,
    auto_route_violations: bool = False,
) -> Dict[str, Any]:
    """
    Audita um `StudioPlanItem` + `ContentAsset` pelo `BrandGuardClassifier`.
    Se `auto_route_violations=True` e o score ficar abaixo de 75 ou violar `forbidden_terms`,
    encaminha automaticamente a peça para `in_review` (`needs_review`) com anotação auditável.
    """
    resolved_asset = asset or _find_latest_asset_for_item(db, item.id, tenant.id)
    q = serialize_production_queue_item(item, resolved_asset)
    d = q.get("draft") or {}
    text_blob = "\n".join(
        p
        for p in [
            d.get("assembled_script"),
            d.get("caption_hook"),
            d.get("caption_body"),
            d.get("caption_cta"),
            (getattr(resolved_asset, "hook", None) or "") if resolved_asset else "",
            (getattr(resolved_asset, "body", None) or getattr(resolved_asset, "body_text", None) or "") if resolved_asset else "",
            item.title,
        ]
        if p
    )
    b_sys = _resolve_tenant_brand_system(db, tenant)
    report = evaluate_brand_guard(text_blob, b_sys)

    meta = dict(item.metadata_json or {})
    meta["brand_guard"] = report
    item.metadata_json = meta

    if auto_route_violations and not report["passed"]:
        item.status = PlanItemStatus.IN_REVIEW.value
        if resolved_asset:
            resolved_asset.status = "review"
        db.flush()

    return report


def _h(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _aware(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def create_batch_approval(
    db: Session,
    *,
    tenant: Tenant,
    plan: StudioPlan,
    item_ids: Sequence[int],
    reviewer_name: Optional[str],
    reviewer_email: Optional[str],
    ttl_days: int,
    created_by_id: Optional[int],
) -> Dict[str, Any]:
    wanted = [int(i) for i in item_ids if i is not None]
    if not wanted:
        return {
            "token": "",
            "public_path": "",
            "expires_at": datetime.now(timezone.utc).isoformat(),
            "included_item_ids": [],
            "skipped": [],
        }

    items = (
        db.query(StudioPlanItem)
        .filter(
            StudioPlanItem.tenant_id == tenant.id,
            StudioPlanItem.id.in_(wanted),
        )
        .order_by(StudioPlanItem.scheduled_date.asc(), StudioPlanItem.slot_order.asc())
        .all()
    )
    found_ids = {it.id for it in items}
    raw = secrets.token_urlsafe(24)
    batch_hash = _h(raw)
    expires = datetime.now(timezone.utc) + timedelta(days=max(1, min(60, ttl_days)))

    included: List[int] = []
    skipped: List[Dict[str, Any]] = []
    brand_guard_flagged: List[Dict[str, Any]] = []
    for wid in wanted:
        if wid not in found_ids:
            skipped.append({"item_id": wid, "reason": "Peça não pertence a este workspace."})

    for it in items:
        st = PlanItemStatus(it.status)
        if st in {PlanItemStatus.PLANNED, PlanItemStatus.BRIEFING}:
            skipped.append({"item_id": it.id, "reason": "Peça ainda não foi produzida (sem rascunho)."})
            continue
        if st in {PlanItemStatus.DRAFTING, PlanItemStatus.CHANGES_REQUESTED}:
            it.status = PlanItemStatus.IN_REVIEW.value
        elif st != PlanItemStatus.IN_REVIEW:
            skipped.append({"item_id": it.id, "reason": f"Peça já está em '{st.value}'."})
            continue

        asset = _find_latest_asset_for_item(db, it.id, tenant.id)
        if asset:
            asset.status = "review"
        bg_rep = audit_plan_item_brand_guard(db, tenant=tenant, item=it, asset=asset, auto_route_violations=False)
        if not bg_rep.get("passed", True):
            brand_guard_flagged.append(
                {
                    "item_id": it.id,
                    "score": bg_rep.get("score"),
                    "status": bg_rep.get("status"),
                    "violations": bg_rep.get("violations", []),
                }
            )
        db.add(
            StudioApprovalRequest(
                tenant_id=tenant.id,
                plan_id=plan.id,
                plan_item_id=it.id,
                content_asset_id=asset.id if asset else None,
                public_token_hash=_h(f"{raw}:{it.id}"),
                batch_token_hash=batch_hash,
                reviewer_name=(reviewer_name or "").strip()[:200] or None,
                reviewer_email=(reviewer_email or "").strip()[:255] or None,
                status="pending",
                expires_at=expires,
                created_by=created_by_id,
            )
        )
        included.append(it.id)

    if included:
        db.commit()
    return {
        "token": raw if included else "",
        "public_path": f"/aprovacao/{raw}" if included else "",
        "expires_at": expires.isoformat(),
        "included_item_ids": included,
        "skipped": skipped,
        "brand_guard_flagged": brand_guard_flagged,
    }


def _resolve_creator_white_label(db: Session, creator_id: Optional[int]) -> Optional[str]:
    if not creator_id:
        return None
    creator = db.query(User).filter(User.id == creator_id).first()
    if not creator:
        return None
    ctx = resolve_access(db, creator)
    caps = resolve_studio_capabilities(ctx.tier, is_staff=ctx.is_staff)
    if caps.white_label_pdf_enabled:
        return (creator.name or "Agência Responsável").strip()
    return None


def load_public_batch(db: Session, raw_token: str) -> Optional[Dict[str, Any]]:
    if not raw_token or len(raw_token) < 8:
        return None
    rows = (
        db.query(StudioApprovalRequest)
        .filter(StudioApprovalRequest.batch_token_hash == _h(raw_token))
        .all()
    )
    if not rows:
        return None
    now = datetime.now(timezone.utc)
    expired = all(_aware(r.expires_at) < now for r in rows)
    tenant = db.query(Tenant).filter(Tenant.id == rows[0].tenant_id).first()
    plan = db.query(StudioPlan).filter(StudioPlan.id == rows[0].plan_id).first()
    white_label_agency = _resolve_creator_white_label(db, rows[0].created_by)

    out_items: List[Dict[str, Any]] = []
    for r in sorted(rows, key=lambda x: x.plan_item_id or 0):
        item = db.query(StudioPlanItem).filter(StudioPlanItem.id == r.plan_item_id).first()
        if not item:
            continue
        asset = (
            db.query(ContentAsset).filter(ContentAsset.id == r.content_asset_id).first()
            if r.content_asset_id
            else _find_latest_asset_for_item(db, item.id, item.tenant_id)
        )
        q = serialize_production_queue_item(item, asset)
        d = q["draft"]
        bg_public = (item.metadata_json or {}).get("brand_guard") if isinstance(item.metadata_json, dict) else None
        if not bg_public and tenant:
            bg_public = audit_plan_item_brand_guard(db, tenant=tenant, item=item, asset=asset, auto_route_violations=False)
        out_items.append(
            {
                "item_id": item.id,
                "scheduled_date": item.scheduled_date.isoformat(),
                "title": item.title,
                "format": FORMAT_TO_DISPLAY.get((item.format or "reels").lower(), "Reels"),
                "role_family": item.role_family,
                "content_tier": item.content_tier,
                "swipe_study_label": item.swipe_study_label or d.get("swipe_letter") or "Swipe File",
                "cep_trigger": item.cep_trigger,
                "strategic_rationale": item.strategic_rationale,
                "script_blocks": d.get("blocks") or [],
                "script": d.get("assembled_script") or "",
                "caption_hook": d.get("caption_hook") or "",
                "caption": "\n\n".join(
                    p for p in [d.get("caption_hook"), d.get("caption_body"), d.get("caption_cta")] if p
                ),
                "art_direction": d.get("visual_direction") or "",
                "brand_guard": bg_public,
                "decision": r.status,
                "comment": r.comment,
                "reviewer_name": r.reviewer_name,
                "decided_at": _aware(r.decided_at).isoformat() if r.decided_at else None,
            }
        )

    out_items.sort(key=lambda x: (x["scheduled_date"], x["item_id"]))
    total_cnt = len(out_items)
    decided_cnt = sum(1 for x in out_items if x["decision"] in {"approved", "changes_requested"})
    approved_cnt = sum(1 for x in out_items if x["decision"] == "approved")

    return {
        "brand_name": tenant.name if tenant else "",
        "plan_title": plan.title if plan else "",
        "reviewer_default_name": rows[0].reviewer_name or "",
        "white_label_agency": white_label_agency,
        "expired": expired,
        "expires_at": max(_aware(r.expires_at) for r in rows).isoformat(),
        "summary": {
            "total": total_cnt,
            "decided": decided_cnt,
            "approved": approved_cnt,
            "pending": total_cnt - decided_cnt,
        },
        "items": out_items,
    }


def record_public_decision(
    db: Session,
    *,
    raw_token: str,
    item_id: int,
    decision: str,
    comment: Optional[str],
    reviewer_name: Optional[str],
) -> Dict[str, Any]:
    if decision not in {"approved", "changes_requested"}:
        raise ValueError("Decisão inválida. Use 'approved' ou 'changes_requested'.")
    if decision == "changes_requested" and not (comment or "").strip():
        raise ValueError("Explique o ajuste desejado ao pedir alterações.")
    row = (
        db.query(StudioApprovalRequest)
        .filter(StudioApprovalRequest.public_token_hash == _h(f"{raw_token}:{item_id}"))
        .first()
    )
    if not row:
        raise LookupError("Link ou peça não encontrados.")
    if _aware(row.expires_at) < datetime.now(timezone.utc):
        raise TimeoutError("Este link de aprovação expirou.")
    if row.status != "pending":
        raise ValueError("Esta peça já recebeu uma decisão neste link.")

    item = db.query(StudioPlanItem).filter(StudioPlanItem.id == row.plan_item_id).first()
    if not item:
        raise LookupError("Peça não encontrada.")
    row.status = decision
    row.comment = (comment or "").strip() or None
    if reviewer_name:
        row.reviewer_name = reviewer_name.strip()[:200]
    row.decided_at = datetime.now(timezone.utc)

    asset = (
        db.query(ContentAsset).filter(ContentAsset.id == row.content_asset_id).first()
        if row.content_asset_id
        else _find_latest_asset_for_item(db, item.id, item.tenant_id)
    )
    if decision == "approved":
        item.status = PlanItemStatus.APPROVED.value
        if asset:
            asset.status = "approved"
    else:
        item.status = PlanItemStatus.CHANGES_REQUESTED.value
        if asset:
            asset.status = "draft"
            meta = (
                dict(asset.sources_cited[0])
                if isinstance(asset.sources_cited, list)
                and asset.sources_cited
                and isinstance(asset.sources_cited[0], dict)
                else {}
            )
            meta["review_notes"] = row.comment or ""
            asset.sources_cited = [meta]
    db.commit()
    return {
        "success": True,
        "item_id": item.id,
        "decision": decision,
        "item_status": item.status,
        "comment": row.comment,
        "decided_at": _aware(row.decided_at).isoformat() if row.decided_at else None,
    }


def list_pending_for_plan(db: Session, plan_id: int) -> List[Dict[str, Any]]:
    plan = db.query(StudioPlan).filter(StudioPlan.id == plan_id).first()
    if not plan:
        return []
    scoped_items = _collect_items_in_plan_scope(db, plan)
    item_by_id = {it.id: it for it in scoped_items}
    scoped_ids = list(item_by_id.keys())

    filters = [StudioApprovalRequest.plan_id == plan_id]
    if scoped_ids:
        filters.append(StudioApprovalRequest.plan_item_id.in_(scoped_ids))

    rows = (
        db.query(StudioApprovalRequest)
        .filter(
            StudioApprovalRequest.tenant_id == plan.tenant_id,
            or_(*filters),
        )
        .order_by(StudioApprovalRequest.created_at.desc(), StudioApprovalRequest.id.desc())
        .all()
    )

    out: List[Dict[str, Any]] = []
    now = datetime.now(timezone.utc)
    for r in rows:
        it = item_by_id.get(r.plan_item_id) or (
            db.query(StudioPlanItem).filter(StudioPlanItem.id == r.plan_item_id).first()
            if r.plan_item_id
            else None
        )
        exp_dt = _aware(r.expires_at)
        out.append(
            {
                "id": r.id,
                "item_id": r.plan_item_id,
                "item_title": it.title if it else f"Peça #{r.plan_item_id}",
                "scheduled_date": it.scheduled_date.isoformat() if it else None,
                "format": FORMAT_TO_DISPLAY.get((it.format or "reels").lower(), "Reels") if it else "Reels",
                "status": r.status,
                "expired": bool(exp_dt and exp_dt < now),
                "comment": r.comment,
                "reviewer_name": r.reviewer_name,
                "reviewer_email": r.reviewer_email,
                "expires_at": exp_dt.isoformat() if exp_dt else None,
                "decided_at": _aware(r.decided_at).isoformat() if r.decided_at else None,
                "created_at": _aware(r.created_at).isoformat() if r.created_at else None,
            }
        )
    return out
