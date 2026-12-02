"""
MARCO ZERO - Calculadora de Fãs Verdadeiros & Auditoria do Mix 60/40 (Fase 3).

Fundamentação:
- Kevin Kelly ("1,000 True Fans", 2008) & Li Jin (a16z, "100 True Fans", 2020):
  profissionais e negócios de serviço precisam de uma base enxuta e fiel (100–300 fãs
  verdadeiros), não de métricas de vaidade.
- Les Binet & Peter Field (*The Long and the Short of It*, IPA, 2013):
  equilíbrio empírico de ~60% construção de marca (autoridade/tese/bastidor) e
  ~40% ativação comercial (oferta/quebra de objeção/DM).
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from database.marco_zero_models import ContentAsset

_ACTIVATION_HINTS = (
    "oferta", "convers", "venda", "whatsapp", "dm", "direct", "cta", "diagnostico",
    "agend", "proposta", "objec", "prova", "case", "depoimento", "palavra",
)


def compute_true_fans_plan(
    monthly_revenue_goal: float,
    average_ticket: float,
    purchases_per_year: float = 2.0,
    current_active_fans: int = 0,
    dm_to_client_rate: float = 0.15,
) -> Dict[str, Any]:
    """
    Calcula quantos Fãs Verdadeiros o negócio realmente precisa para bater sua meta
    e traduz em metas operacionais semanais na Escada de Fãs (zero vaidade).
    """
    goal_m = max(1000.0, float(monthly_revenue_goal))
    ticket = max(50.0, float(average_ticket))
    freq = max(1.0, float(purchases_per_year))
    active_now = max(0, int(current_active_fans))
    conv_rate = max(0.02, min(0.80, float(dm_to_client_rate)))

    annual_goal = round(goal_m * 12.0, 2)
    annual_ltv = round(ticket * freq, 2)
    true_fans_needed = max(1, int(math.ceil(annual_goal / annual_ltv)))
    gap = max(0, true_fans_needed - active_now)
    coverage_pct = round(min(100.0, (active_now / true_fans_needed) * 100.0), 1)

    # Meta de construção em 12 meses (suave e realista para profissional ocupado)
    new_fans_per_month = max(1, int(math.ceil(gap / 12.0))) if gap > 0 else 0
    dm_conversations_per_month = int(math.ceil(new_fans_per_month / conv_rate)) if new_fans_per_month > 0 else 0
    dm_conversations_per_week = max(1, int(math.ceil(dm_conversations_per_month / 4.0))) if dm_conversations_per_month > 0 else 0

    return {
        "monthly_revenue_goal": round(goal_m, 2),
        "annual_revenue_goal": annual_goal,
        "average_ticket": round(ticket, 2),
        "purchases_per_year": round(freq, 2),
        "annual_ltv_per_fan": annual_ltv,
        "true_fans_needed": true_fans_needed,
        "current_active_fans": active_now,
        "gap_to_goal": gap,
        "coverage_percent": coverage_pct,
        "monthly_plan": {
            "new_fans_target": new_fans_per_month,
            "dm_conversations_target": dm_conversations_per_month,
            "dm_conversations_per_week": dm_conversations_per_week,
            "assumed_dm_conversion_rate": round(conv_rate * 100.0, 1),
        },
        "editorial_insight": (
            f"Para faturar R$ {goal_m:,.0f}/mês com ticket de R$ {ticket:,.0f} ({freq:.1f}x/ano), "
            f"você não precisa de 100 mil seguidores: precisa de exatamente {true_fans_needed} Fãs Verdadeiros. "
            f"Meta prática: ~{dm_conversations_per_week} conversas qualificadas/semana no DM/WhatsApp."
        ).replace(",", "."),
        "caveat": (
            "Premissa de conversão DM→Cliente é editável e deve ser recalibrada com seus dados reais "
            "após os primeiros 30 dias de registros no Marco Zero."
        ),
    }


def _classify_piece_bucket(piece: ContentAsset) -> str:
    hay = " ".join([
        str(piece.concept or ""),
        str(piece.angle or ""),
        str(piece.title or ""),
        str(piece.cta or ""),
    ]).lower()
    if any(k in hay for k in _ACTIVATION_HINTS):
        return "activation"
    return "brand"


def compute_editorial_mix(db: Session, tenant_id: int, days: int = 30) -> Dict[str, Any]:
    """Audita o balanço real Marca (60%) vs Ativação (40%) das peças criadas no período."""
    since = datetime.now(timezone.utc) - timedelta(days=max(7, days))
    pieces: List[ContentAsset] = (
        db.query(ContentAsset)
        .filter(ContentAsset.tenant_id == tenant_id, ContentAsset.created_at >= since)
        .all()
    )
    total = len(pieces)
    if total == 0:
        return {
            "window_days": days,
            "total_pieces": 0,
            "brand_count": 0,
            "activation_count": 0,
            "brand_pct": 0.0,
            "activation_pct": 0.0,
            "target_brand_pct": 60.0,
            "target_activation_pct": 40.0,
            "status": "sem_dados",
            "recommendation": "Gere suas primeiras peças no Estúdio para acompanhar o equilíbrio 60/40 (Marca × Ativação).",
        }

    brand_count = sum(1 for p in pieces if _classify_piece_bucket(p) == "brand")
    activation_count = total - brand_count
    brand_pct = round((brand_count / total) * 100.0, 1)
    activation_pct = round((activation_count / total) * 100.0, 1)

    if brand_pct > 75.0:
        status = "excesso_marca"
        rec = "Seu perfil está muito educativo e com pouca chamada para conversa. Inclua 1–2 peças de Ativação com Palavra-Mágica esta semana."
    elif activation_pct > 55.0:
        status = "excesso_ativacao"
        rec = "Risco de fadiga comercial (panfletagem). Publique 2 peças de Tese/Bastidor Autoral para reconstruir autoridade antes da próxima oferta."
    else:
        status = "equilibrado"
        rec = "Equilíbrio saudável próximo à referência 60/40 (Binet & Field): autoridade sustentando conversão contínua."

    return {
        "window_days": days,
        "total_pieces": total,
        "brand_count": brand_count,
        "activation_count": activation_count,
        "brand_pct": brand_pct,
        "activation_pct": activation_pct,
        "target_brand_pct": 60.0,
        "target_activation_pct": 40.0,
        "status": status,
        "recommendation": rec,
    }
