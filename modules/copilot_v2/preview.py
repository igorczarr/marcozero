"""Gerador somente leitura de prévia e diff (Antes -> Depois) do Copilot v2."""
from __future__ import annotations

from typing import Any, Dict, List

from sqlalchemy.orm import Session

from database.marco_zero_2_models import BrandDecision, BrandMemoryEntry
from database.marco_zero_models import ContentAsset, Opportunity
from database.models import Tenant, User
from database.studio_v3_models import StudioPlan, StudioPlanItem
from modules.billing.access import AccessContext
from modules.brand_memory.serialization import validate_block, validate_confidence
from modules.copilot_v2.policy import (
    PREVIEW_TOKEN_TTL_SECONDS,
    STRONG_CONFIRMATION_PHRASE,
    assert_operation_allowed,
    create_preview_token,
)
from modules.strategy_v2.decisions_service import DEFAULT_HORIZON_MIX, VALID_DECISION_STATUSES


def _require_text(payload: Dict[str, Any], key: str) -> str:
    val = str(payload.get(key) or "").strip()
    if not val:
        raise ValueError(f"Campo obrigatório não preenchido: '{key}'.")
    return val


def _ensure_decision(db: Session, tenant_id: int, decision_id: int) -> BrandDecision:
    decision = (
        db.query(BrandDecision)
        .filter(BrandDecision.id == decision_id, BrandDecision.tenant_id == tenant_id)
        .first()
    )
    if not decision:
        raise LookupError("Decisão estratégica não encontrada neste workspace.")
    return decision


def _ensure_asset(db: Session, tenant_id: int, asset_id: int) -> ContentAsset:
    asset = (
        db.query(ContentAsset)
        .filter(ContentAsset.id == asset_id, ContentAsset.tenant_id == tenant_id)
        .first()
    )
    if not asset:
        raise LookupError("Peça de conteúdo não encontrada neste workspace.")
    return asset


def _preview_l1(op: str, payload: Dict[str, Any]) -> tuple[str, Dict[str, Any]]:
    labels = {
        "read_brand_memory": "Consultar Brand Memory e suficiência de dados do workspace.",
        "read_brand_health": f"Consultar Brand Health (janela de {int(payload.get('window_days', 30))} dias).",
        "read_overview_cockpit": "Consultar Cockpit de Visão Geral e Next Best Action.",
    }
    return labels[op], {"before": None, "after": None}


def _preview_l2(db: Session, tenant: Tenant, op: str, payload: Dict[str, Any]) -> tuple[str, Dict[str, Any]]:
    title = _require_text(payload, "title")
    decision_id = payload.get("decision_id")
    if decision_id is not None:
        _ensure_decision(db, tenant.id, int(decision_id))
    if op == "create_draft_asset":
        after = {
            "title": title,
            "channel": str(payload.get("channel") or "instagram"),
            "format": str(payload.get("format") or "carrossel"),
            "status": "draft",
            "decision_id": int(decision_id) if decision_id is not None else None,
        }
        return f"Criar rascunho de peça '{title}' em status 'draft'.", {"before": None, "after": after}

    after = {
        "title": title,
        "area": str(payload.get("area") or "estrategia"),
        "priority": str(payload.get("priority") or "normal"),
        "status": "PLANNED",
        "decision_id": int(decision_id) if decision_id is not None else None,
    }
    return f"Criar tarefa planejada '{title}'.", {"before": None, "after": after}


def _preview_l3(db: Session, tenant: Tenant, op: str, payload: Dict[str, Any]) -> tuple[str, Dict[str, Any]]:
    if op == "upsert_brand_memory_entry":
        block = validate_block(str(payload.get("block") or ""))
        field_key = _require_text(payload, "field_key")
        value_json = payload.get("value_json")
        if not isinstance(value_json, dict) or not value_json:
            raise ValueError("value_json deve ser um objeto JSON não vazio.")
        validate_confidence(str(payload.get("confidence_level") or "high"))
        current = (
            db.query(BrandMemoryEntry)
            .filter(
                BrandMemoryEntry.tenant_id == tenant.id,
                BrandMemoryEntry.block == block,
                BrandMemoryEntry.field_key == field_key,
                BrandMemoryEntry.validation_status == "approved",
            )
            .first()
        )
        before = (
            {"id": current.id, "value_json": current.value_json, "version": current.version}
            if current
            else None
        )
        after = {"block": block, "field_key": field_key, "value_json": value_json, "validation_status": "approved"}
        return f"Atualizar verdade declarada '{block}.{field_key}'.", {"before": before, "after": after}

    if op == "review_brand_memory_entry":
        entry_id = int(payload.get("entry_id") or 0)
        action = str(payload.get("action") or "").strip().lower()
        if action not in ("approve", "reject", "edit_and_approve"):
            raise ValueError("action deve ser approve, reject ou edit_and_approve.")
        entry = (
            db.query(BrandMemoryEntry)
            .filter(BrandMemoryEntry.id == entry_id, BrandMemoryEntry.tenant_id == tenant.id)
            .first()
        )
        if not entry:
            raise LookupError("Registro de Brand Memory não encontrado neste workspace.")
        if action == "edit_and_approve" and not isinstance(payload.get("edited_value"), dict):
            raise ValueError("edited_value é obrigatório para edit_and_approve.")
        target_status = "rejected" if action == "reject" else "approved"
        target_val = payload.get("edited_value") if action == "edit_and_approve" else entry.value_json
        return (
            f"Revisar registro '{entry.block}.{entry.field_key}' com ação '{action}'.",
            {
                "before": {"id": entry.id, "validation_status": entry.validation_status, "value_json": entry.value_json},
                "after": {"id": entry.id, "validation_status": target_status, "value_json": target_val},
            },
        )

    if op == "create_decision":
        title = _require_text(payload, "title")
        objective = _require_text(payload, "objective")
        rationale = _require_text(payload, "rationale")
        success_criteria = _require_text(payload, "success_criteria")
        opp_id = payload.get("opportunity_id")
        if opp_id is not None:
            opp = (
                db.query(Opportunity)
                .filter(Opportunity.id == int(opp_id), Opportunity.tenant_id == tenant.id)
                .first()
            )
            if not opp:
                raise LookupError("Oportunidade não encontrada neste workspace.")
        after = {
            "title": title,
            "objective": objective,
            "rationale": rationale,
            "success_criteria": success_criteria,
            "horizon_mix": payload.get("horizon_mix") or DEFAULT_HORIZON_MIX,
            "status": "active",
        }
        return f"Registrar decisão estratégica '{title}'.", {"before": None, "after": after}

    decision_id = int(payload.get("decision_id") or 0)
    decision = _ensure_decision(db, tenant.id, decision_id)
    patch = payload.get("patch") if isinstance(payload.get("patch"), dict) else {}
    if not patch:
        raise ValueError("patch deve conter ao menos um campo para atualização.")
    if "status" in patch and str(patch["status"]).strip().lower() not in VALID_DECISION_STATUSES:
        raise ValueError(f"Status inválido: '{patch['status']}'.")
    before = {
        "id": decision.id,
        "title": decision.title,
        "objective": decision.objective,
        "rationale": decision.rationale,
        "success_criteria": decision.success_criteria,
        "status": decision.status,
    }
    after = {**before, **patch}
    return f"Atualizar decisão estratégica '{decision.title}'.", {"before": before, "after": after}


def _preview_l4(db: Session, tenant: Tenant, op: str, payload: Dict[str, Any]) -> tuple[str, Dict[str, Any]]:
    if op == "issue_external_approval_link":
        plan_id = int(payload.get("plan_id") or 0)
        plan = (
            db.query(StudioPlan)
            .filter(StudioPlan.id == plan_id, StudioPlan.tenant_id == tenant.id)
            .first()
        )
        if not plan:
            raise LookupError("Plano de produção não encontrado neste workspace.")
        raw_ids = payload.get("item_ids") or []
        item_ids: List[int] = [int(i) for i in raw_ids if i is not None]
        if not item_ids:
            raise ValueError("item_ids não pode estar vazio.")
        items = (
            db.query(StudioPlanItem)
            .filter(
                StudioPlanItem.tenant_id == tenant.id,
                StudioPlanItem.plan_id == plan.id,
                StudioPlanItem.id.in_(item_ids),
            )
            .all()
        )
        if not items:
            raise LookupError("Nenhuma peça encontrada neste plano para emissão de link.")
        eligible = [it.id for it in items if it.status in ("drafting", "changes_requested", "in_review")]
        if not eligible:
            raise ValueError("Nenhuma peça elegível para link externo (precisa estar em rascunho ou revisão).")
        return (
            f"Emitir link público externo de aprovação para {len(eligible)} peça(s).",
            {"before": {"plan_id": plan.id, "item_ids": eligible}, "after": {"external_link": "será_gerado"}},
        )

    if op == "delete_draft_asset":
        asset = _ensure_asset(db, tenant.id, int(payload.get("asset_id") or 0))
        if asset.status not in ("idea", "draft"):
            raise ValueError(
                "Peças aprovadas, agendadas ou publicadas são imutáveis (CA-04) e não podem ser excluídas."
            )
        before = {"id": asset.id, "title": asset.title, "status": asset.status}
        return f"Excluir permanentemente rascunho '{asset.title}'.", {"before": before, "after": None}

    decision = _ensure_decision(db, tenant.id, int(payload.get("decision_id") or 0))
    before = {"id": decision.id, "title": decision.title, "status": decision.status}
    return (
        f"Arquivar decisão estratégica '{decision.title}'.",
        {"before": before, "after": {**before, "status": "archived"}},
    )


def build_preview(
    db: Session,
    *,
    tenant: Tenant,
    actor: User,
    access: AccessContext,
    operation_type: str,
    payload: Dict[str, Any],
) -> Dict[str, Any]:
    """Gera prévia read-only, diff Antes->Depois e preview_token assinado."""
    clean_payload = dict(payload or {})
    risk_level, _, _ = assert_operation_allowed(db, actor, tenant, access, operation_type)

    if risk_level == 1:
        summary, diff = _preview_l1(operation_type, clean_payload)
    elif risk_level == 2:
        summary, diff = _preview_l2(db, tenant, operation_type, clean_payload)
    elif risk_level == 3:
        summary, diff = _preview_l3(db, tenant, operation_type, clean_payload)
    else:
        summary, diff = _preview_l4(db, tenant, operation_type, clean_payload)

    token = create_preview_token(
        tenant_id=tenant.id,
        actor_user_id=actor.id,
        operation_type=operation_type,
        risk_level=risk_level,
        payload=clean_payload,
    )
    return {
        "preview_token": token,
        "risk_level": risk_level,
        "operation_type": operation_type,
        "preview_summary": summary,
        "diff_before_after": diff,
        "reversible": risk_level in (2, 3),
        "requires_strong_confirmation": risk_level == 4,
        "confirmation_phrase_required": STRONG_CONFIRMATION_PHRASE if risk_level == 4 else None,
        "expires_in_seconds": PREVIEW_TOKEN_TTL_SECONDS,
    }
