"""
MARCO ZERO — PRISMA v3 (S7): Tier `Dossiê Profundo`, Controle de Quota & Curadoria Humana Especialista (`deep_dossier.py`).

Regras de Produto e Governança (Plano Integrado §7 S7 & §9):
1. O `Dossiê Profundo` (`depth == "profundo"`) exige entitlement `consultoria_dossiers` (ou perfil `staff`),
   separando o custo/profundidade de consultoria do plano recorrente básico.
2. Possui cota mensal controlada por workspace (`DEEP_DOSSIER_MONTHLY_QUOTA = 4` por janela de 30 dias,
   com override explícito em `ClientBriefing.raw_data["deep_dossier_quota"]` e ilimitado para `staff`).
3. Oferece ferramenta de **Curadoria Humana Especialista** sobre o Claim Ledger (`approve`, `edit`,
   `downgrade_hypothesis`, `reject`) + chancela final (`signoff_study_human_curation`) que grava
   `human_review_status = "curated_verified"` no estudo e no Anexo H.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from database.marco_zero_models import PrismaClaim, PrismaEvidence
from database.models import ClientBriefing, PersonaStudy, Tenant, User
from modules.billing.access import resolve_access
from modules.prisma_engine.claims import serialize_claims_for_study
from modules.prisma_engine.schema_init import ensure_prisma_v3_s1_schema
from modules.prisma_ml.validation_annex import build_annex_h_report

DEEP_DOSSIER_MONTHLY_QUOTA = 4


class DeepDossierEntitlementError(PermissionError):
    """Lançado quando um plano sem `consultoria_dossiers` tenta disparar `depth='profundo'`."""


class DeepDossierQuotaExceededError(ValueError):
    """Lançado quando o workspace atinge o limite mensal de Dossiês Profundos."""


def get_deep_dossier_quota_status(
    db: Session,
    *,
    user: User,
    tenant: Tenant,
) -> Dict[str, Any]:
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    access = resolve_access(db, user)
    has_entitlement = bool(access.has("consultoria_dossiers") or access.is_staff)

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    raw = briefing.raw_data if (briefing and isinstance(briefing.raw_data, dict)) else {}
    custom_quota = raw.get("deep_dossier_monthly_quota")

    if access.is_staff:
        monthly_quota = 999
    elif custom_quota is not None and str(custom_quota).isdigit():
        monthly_quota = int(custom_quota)
    elif has_entitlement:
        monthly_quota = DEEP_DOSSIER_MONTHLY_QUOTA
    else:
        monthly_quota = 0

    cutoff = datetime.now(timezone.utc) - timedelta(days=30)
    recent_studies = (
        db.query(PersonaStudy)
        .filter(
            PersonaStudy.tenant_id == tenant.id,
            PersonaStudy.created_at >= cutoff,
            PersonaStudy.status != "error",
        )
        .all()
    )
    used_30d = 0
    for st in recent_studies:
        d_val = (st.depth_tier or (st.platforms_config or {}).get("depth") or "").lower()
        if d_val == "profundo":
            used_30d += 1

    remaining = max(0, monthly_quota - used_30d)
    return {
        "tier": access.tier,
        "is_staff": access.is_staff,
        "entitled": has_entitlement,
        "monthly_quota": monthly_quota,
        "used_last_30d": used_30d,
        "remaining_last_30d": remaining,
        "can_launch_deep": bool(has_entitlement and remaining > 0),
    }


def enforce_deep_dossier_access_and_quota(
    db: Session,
    *,
    user: User,
    tenant: Tenant,
    requested_depth: str,
) -> Dict[str, Any]:
    depth_norm = (requested_depth or "essencial").strip().lower()
    status_info = get_deep_dossier_quota_status(db, user=user, tenant=tenant)
    if depth_norm != "profundo":
        return {"depth": depth_norm, **status_info}

    if not status_info["entitled"]:
        raise DeepDossierEntitlementError(
            "O tier 'Dossiê Profundo' (coleta exaustiva + Red Team + Anexo H completo + revisão especialista) "
            "requer o pacote Consultoria / Studio ('consultoria_dossiers'). Utilize 'essencial' ou 'avancado', "
            "ou faça upgrade do seu plano."
        )

    if status_info["remaining_last_30d"] <= 0 and not status_info["is_staff"]:
        raise DeepDossierQuotaExceededError(
            f"Cota mensal de Dossiês Profundos atingida ({status_info['used_last_30d']}/{status_info['monthly_quota']} nos últimos 30 dias)."
        )

    return {"depth": depth_norm, **status_info}


def curate_study_claim(
    db: Session,
    *,
    study: PersonaStudy,
    claim_code: str,
    curator_user: User,
    action: str,
    edited_text: Optional[str] = None,
    notes: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Revisão humana especialista de um `PrismaClaim` individual:
    - `approve`: confirma claim como `accepted` (`human_verdict='approved'`).
    - `edit`: refina a redação estratégica mantendo rastreabilidade (`human_verdict='edited'`).
    - `downgrade_hypothesis`: rebaixa para `hypothesis` (`human_verdict='downgraded'`).
    - `reject`: descarta afirmação (`status='rejected'`, `human_verdict='rejected'`).
    Recalcula imediatamente `claims`, `confidence_report` e `annex_h` do estudo.
    """
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    norm_action = (action or "").strip().lower()
    if norm_action not in {"approve", "edit", "downgrade_hypothesis", "reject"}:
        raise ValueError("Ação inválida. Use 'approve', 'edit', 'downgrade_hypothesis' ou 'reject'.")

    code_clean = (claim_code or "").strip().upper()
    claim = (
        db.query(PrismaClaim)
        .filter(PrismaClaim.study_id == study.id, PrismaClaim.code == code_clean)
        .first()
    )
    if not claim:
        raise LookupError(f"Claim '{code_clean}' não encontrado no estudo #{study.id}.")

    now = datetime.now(timezone.utc)
    if norm_action == "approve":
        claim.status = "accepted"
        claim.human_verdict = "approved"
        claim.confidence = round(max(0.82, float(claim.confidence or 0.80)), 4)
        if claim.red_team_status == "challenged":
            claim.red_team_status = "survived"
    elif norm_action == "edit":
        if not edited_text or len(edited_text.strip()) < 8:
            raise ValueError("Informe 'edited_text' com ao menos 8 caracteres para editar o claim.")
        claim.text = edited_text.strip()
        claim.status = "accepted"
        claim.human_verdict = "edited"
        claim.confidence = round(max(0.84, float(claim.confidence or 0.82)), 4)
    elif norm_action == "downgrade_hypothesis":
        claim.status = "hypothesis"
        claim.human_verdict = "downgraded"
        claim.confidence = round(min(0.65, float(claim.confidence or 0.55)), 4)
    elif norm_action == "reject":
        claim.status = "rejected"
        claim.human_verdict = "rejected"
        claim.confidence = 0.05

    meta = dict(claim.metadata_json or {})
    meta["curated_by"] = curator_user.name or curator_user.email
    meta["curated_at"] = now.isoformat()
    if notes:
        meta["curator_notes"] = notes.strip()[:600]
    claim.metadata_json = meta
    claim.updated_at = now

    if getattr(study, "human_review_status", "automated") == "automated":
        study.human_review_status = "in_curation"
    db.flush()

    _refresh_study_validation_snapshots(db, study)
    db.commit()
    db.refresh(claim)

    return {
        "success": True,
        "study_id": study.id,
        "claim_code": claim.code,
        "status": claim.status,
        "human_verdict": claim.human_verdict,
        "confidence": claim.confidence,
        "human_review_status": study.human_review_status,
    }


def signoff_study_human_curation(
    db: Session,
    *,
    study: PersonaStudy,
    curator_user: User,
    curator_notes: Optional[str] = None,
) -> Dict[str, Any]:
    """Formaliza a chancela final da curadoria humana especialista no Dossiê Profundo e Anexo H."""
    if db.bind is not None:
        ensure_prisma_v3_s1_schema(db.bind)

    now = datetime.now(timezone.utc)
    study.human_review_status = "curated_verified"
    study.curated_by = (curator_user.name or curator_user.email or "Estrategista Chefe")[:140]
    study.curated_at = now

    syn = dict(study.synthesis_result or {})
    if curator_notes:
        syn["curator_executive_notes"] = curator_notes.strip()[:1500]
    study.synthesis_result = syn
    db.flush()

    _refresh_study_validation_snapshots(db, study)
    db.commit()
    db.refresh(study)

    return {
        "success": True,
        "study_id": study.id,
        "human_review_status": study.human_review_status,
        "curated_by": study.curated_by,
        "curated_at": study.curated_at.isoformat() if study.curated_at else None,
        "confidence_report": study.confidence_report,
    }


def _refresh_study_validation_snapshots(db: Session, study: PersonaStudy) -> None:
    all_claims = db.query(PrismaClaim).filter(PrismaClaim.study_id == study.id).order_by(PrismaClaim.id.asc()).all()
    all_evs = db.query(PrismaEvidence).filter(PrismaEvidence.study_id == study.id).all()
    syn = dict(study.synthesis_result or {})

    serialized_claims = serialize_claims_for_study(db, study.id)
    syn["claims"] = serialized_claims

    survived = sum(1 for c in all_claims if c.red_team_status == "survived")
    challenged = sum(1 for c in all_claims if c.red_team_status == "challenged")
    crit_tot = survived + challenged
    rt_summary = {
        "total_evaluated": len(all_claims),
        "survived_count": survived,
        "challenged_count": challenged,
        "survival_rate": round(survived / crit_tot, 4) if crit_tot > 0 else 1.0,
    }

    old_cr = dict(syn.get("confidence_report") or study.confidence_report or {})
    annex_h = build_annex_h_report(
        db,
        study=study,
        synthesis_result=syn,
        claims=all_claims,
        evidences=all_evs,
        red_team_summary=rt_summary,
        base_limitations=old_cr.get("limitations") or [],
    )
    syn["annex_h"] = annex_h

    active_claims = [c for c in all_claims if c.status != "rejected"]
    old_cr.update(
        {
            "total_claims": len(all_claims),
            "accepted_claims": sum(1 for c in all_claims if c.status == "accepted"),
            "hypothesis_claims": sum(1 for c in all_claims if c.status == "hypothesis"),
            "avg_claim_confidence": (
                round(sum(float(c.confidence or 0.0) for c in active_claims) / len(active_claims), 4)
                if active_claims
                else 0.0
            ),
            "saturation_reached": annex_h["saturation"]["saturation_reached"],
            "marginal_novelty_tail": annex_h["saturation"]["marginal_novelty_tail"],
            "krippendorff_alpha": annex_h["annotation_agreement"]["krippendorff_alpha"],
            "claims_support_rate": annex_h["claims_audit"]["supported_rate"],
            "red_team_survival_rate": annex_h["red_team"]["survival_rate"],
            "human_review_status": study.human_review_status or "automated",
            "limitations": annex_h["declared_limitations"],
        }
    )
    syn["confidence_report"] = old_cr
    study.confidence_report = old_cr
    study.synthesis_result = syn
