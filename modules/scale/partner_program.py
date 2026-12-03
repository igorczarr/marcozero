"""
MARCO ZERO — Programa de Parceiros, Especialistas e Indicações Rastreáveis (P1.3).

Permite que agências, consultores e especialistas ganhem comissão recorrente (20%)
e créditos de workspaces adicionais — mesmo quando optam por entregas White-Label.
"""
from __future__ import annotations

import re
import secrets
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from database.growth_models import PartnerReferral
from database.models import User


def _generate_referral_code(user: User) -> str:
    base = re.sub(r"[^a-z0-9]", "", (user.name or user.email.split("@")[0]).lower())[:8] or "partner"
    suffix = secrets.token_hex(2)
    return f"{base}{suffix}".upper()


def get_or_create_partner_referral(db: Session, user: User) -> PartnerReferral:
    ref = db.query(PartnerReferral).filter(PartnerReferral.partner_user_id == user.id).first()
    if ref:
        return ref
    code = _generate_referral_code(user)
    while db.query(PartnerReferral).filter(PartnerReferral.referral_code == code).first():
        code = _generate_referral_code(user)
    ref = PartnerReferral(
        partner_user_id=user.id,
        referral_code=code,
        commission_rate_pct=20.0,
    )
    db.add(ref)
    db.commit()
    db.refresh(ref)
    return ref


def resolve_partner_tier_badge(active_paying: int) -> str:
    if active_paying >= 10:
        return "Agência Destaque · 25% recorrente"
    if active_paying >= 3:
        return "Especialista Certificado · 20% recorrente"
    return "Parceiro Ativo · 20% recorrente"


def get_partner_program_summary(db: Session, user: User, base_url: str = "https://orion.vrtice.com.br") -> Dict[str, Any]:
    ref = get_or_create_partner_referral(db, user)
    clean_base = base_url.rstrip("/")
    return {
        "referral_code": ref.referral_code,
        "badge": resolve_partner_tier_badge(ref.active_paying_count),
        "commission_rate_pct": ref.commission_rate_pct,
        "share_links": {
            "market_xray": f"{clean_base}/raio-x?ref={ref.referral_code}",
            "direct_signup": f"{clean_base}/trial?ref={ref.referral_code}",
        },
        "metrics": {
            "clicks": ref.clicks_count,
            "xray_leads": ref.xray_leads_count,
            "signups": ref.signups_count,
            "active_paying": ref.active_paying_count,
            "accrued_commission_brl": round(float(ref.accrued_commission_brl or 0.0), 2),
            "workspace_credits_earned": ref.workspace_credits_earned,
        },
        "white_label_note": (
            "Mesmo utilizando entregas 100% White-Label para seus clientes, você acumula "
            "comissão recorrente e créditos de workspaces adicionais sempre que indicar colegas ou clientes via seu código."
        ),
    }


def track_referral_event(
    db: Session,
    referral_code: str,
    event_type: str = "click",
    commission_brl: float = 0.0,
) -> Optional[PartnerReferral]:
    code = (referral_code or "").strip().upper()
    if not code:
        return None
    ref = db.query(PartnerReferral).filter(PartnerReferral.referral_code == code).first()
    if not ref:
        return None
    if event_type == "click":
        ref.clicks_count += 1
    elif event_type == "xray_lead":
        ref.xray_leads_count += 1
    elif event_type == "signup":
        ref.signups_count += 1
    elif event_type == "paying_conversion":
        ref.active_paying_count += 1
        ref.accrued_commission_brl = round(float(ref.accrued_commission_brl or 0.0) + max(0.0, float(commission_brl)), 2)
        if ref.active_paying_count % 3 == 0:
            ref.workspace_credits_earned += 1
    db.commit()
    db.refresh(ref)
    return ref
