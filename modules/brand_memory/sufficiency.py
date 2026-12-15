"""Matriz de suficiência mínima de dados da Brand Memory (PRD §2 / CA-01 / CA-02)."""
from __future__ import annotations

from typing import Any, Dict, List

from sqlalchemy.orm import Session

from database.marco_zero_2_models import BrandMemoryEntry
from database.marco_zero_models import ContentAsset, IntegrationStatus
from database.models import ClientBriefing, Tenant, TrackedProfile


def _has_approved_entry(approved: List[BrandMemoryEntry], block: str, field_key: str) -> bool:
    return any(
        e.block == block and e.field_key == field_key and bool(e.value_json)
        for e in approved
    )


def compute_sufficiency(db: Session, tenant: Tenant) -> Dict[str, Any]:
    approved = (
        db.query(BrandMemoryEntry)
        .filter(
            BrandMemoryEntry.tenant_id == tenant.id,
            BrandMemoryEntry.validation_status == "approved",
        )
        .all()
    )
    pending_count = (
        db.query(BrandMemoryEntry)
        .filter(
            BrandMemoryEntry.tenant_id == tenant.id,
            BrandMemoryEntry.validation_status == "pending",
        )
        .count()
    )
    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()

    has_name = bool((tenant.name or "").strip())
    has_niche = bool((tenant.niche or tenant.custom_niche_label or (briefing.niche if briefing else "") or "").strip())
    has_goal = _has_approved_entry(approved, "essence", "business_goal") or bool(
        briefing and (briefing.business_goal or "").strip()
    )

    prelim_missing = []
    if not has_name:
        prelim_missing.append({"block": "essence", "field_key": "brand_name", "label": "Nome da marca"})
    if not has_niche:
        prelim_missing.append({"block": "essence", "field_key": "niche", "label": "Nicho ou subnicho"})
    if not has_goal:
        prelim_missing.append({"block": "essence", "field_key": "business_goal", "label": "Objetivo principal (90 dias)"})

    has_audience = _has_approved_entry(approved, "audience", "target_audience") or bool(
        briefing and (briefing.target_audience_raw or "").strip()
    )
    has_uvp = _has_approved_entry(approved, "positioning", "unique_value_proposition") or bool(
        briefing and (briefing.unique_value_proposition_raw or "").strip()
    )
    has_offer = _has_approved_entry(approved, "offer", "core_offer") or bool(
        briefing and isinstance(briefing.product_ecosystem, dict) and len(briefing.product_ecosystem) > 0
    )

    prisma_missing = list(prelim_missing)
    if not has_audience:
        prisma_missing.append({"block": "audience", "field_key": "target_audience", "label": "Público-alvo prioritário"})
    if not has_uvp:
        prisma_missing.append(
            {"block": "positioning", "field_key": "unique_value_proposition", "label": "Proposta de valor / diferencial"}
        )
    if not has_offer:
        prisma_missing.append({"block": "offer", "field_key": "core_offer", "label": "Oferta principal"})

    distinct_blocks = {e.block for e in approved}
    health_ready = len(approved) >= 3 and len(distinct_blocks) >= 2
    health_missing = [] if health_ready else [
        {
            "block": "identity",
            "field_key": "approved_baseline",
            "label": f"Aprovar ao menos 3 atributos em 2 blocos (atual: {len(approved)} em {len(distinct_blocks)})",
        }
    ]

    connected_integrations = (
        db.query(IntegrationStatus)
        .filter(IntegrationStatus.tenant_id == tenant.id, IntegrationStatus.is_connected.is_(True))
        .count()
    )
    has_client_ig = (
        db.query(TrackedProfile)
        .filter(
            TrackedProfile.tenant_id == tenant.id,
            TrackedProfile.is_client_account.is_(True),
            TrackedProfile.is_active.is_(True),
        )
        .count()
        > 0
    )
    published_count = (
        db.query(ContentAsset)
        .filter(ContentAsset.tenant_id == tenant.id, ContentAsset.status == "published")
        .count()
    )
    perf_ready = connected_integrations > 0 or has_client_ig or published_count >= 3

    return {
        "tenant_id": tenant.id,
        "approved_entries_count": len(approved),
        "pending_review_count": pending_count,
        "gates": {
            "preliminary": {
                "ready": len(prelim_missing) == 0,
                "status": "evaluated" if len(prelim_missing) == 0 else "insufficient_data",
                "instagram_required": False,
                "missing_fields": prelim_missing,
            },
            "prisma_complete": {
                "ready": len(prisma_missing) == 0,
                "status": "evaluated" if len(prisma_missing) == 0 else "insufficient_data",
                "missing_fields": prisma_missing,
            },
            "health_consistency": {
                "ready": health_ready,
                "status": "evaluated" if health_ready else "insufficient_data",
                "missing_fields": health_missing,
            },
            "channel_performance": {
                "ready": perf_ready,
                "status": "evaluated" if perf_ready else "insufficient_data",
                "missing_fields": [] if perf_ready else [
                    {
                        "block": "channels",
                        "field_key": "instagram_or_manual_outcomes",
                        "label": "Conectar Instagram ou registrar métricas/peças publicadas manualmente",
                    }
                ],
            },
        },
    }
