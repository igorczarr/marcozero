"""
MARCO ZERO - Benchmarks Anonimizados por Nicho (Fase 4 · Data Moat Nacional LGPD).

Agrega sinais estritamente anonimizados (zero nomes de marca, zero handles, zero PII)
entre contas do mesmo nicho para revelar:
- Score STEPPS médio do nicho
- Estruturas do Swipe File com maior tração (conversas DM / leads / vendas)
- Alavancas de Cialdini predominantes
- Transparência estatística explícita (`sample_tenants`, `sample_pieces`, `confidence`).
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from database.growth_models import CommercialAttribution
from database.marco_zero_models import ContentAsset
from database.models import Tenant
from modules.conversion.attribution_loop import OutcomeStore, _extract_xray_from_piece

# P2.1: Limiar estrito de k-anonimato LGPD para publicação de taxas comerciais agregadas
MIN_K_ANONYMITY_TENANTS = 10


def _norm_niche(text: str) -> str:
    s = unicodedata.normalize("NFKD", (text or "").strip().lower())
    s = s.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def compute_niche_benchmarks(
    db: Session,
    target_niche: str,
    outcome_store: Optional[OutcomeStore] = None,
) -> Dict[str, Any]:
    """
    Calcula benchmark anonimizado do nicho-alvo a partir de peças e outcomes reais.
    Nunca expõe tenant_id, nome de cliente, handle ou conteúdo privado.
    """
    norm_target = _norm_niche(target_niche)
    store = outcome_store or OutcomeStore()

    all_tenants = db.query(Tenant).all()
    matching_ids: List[int] = []
    for t in all_tenants:
        tn = _norm_niche(t.niche or "")
        if not tn:
            continue
        if tn == norm_target or (len(norm_target) >= 5 and (norm_target in tn or tn in norm_target)):
            matching_ids.append(t.id)

    if not matching_ids:
        return {
            "niche": target_niche,
            "lgpd_anonymized": True,
            "sample_tenants": 0,
            "sample_pieces": 0,
            "sample_outcomes": 0,
            "confidence": "sem_dados",
            "avg_stepps_score": None,
            "top_swipe_structures": [],
            "top_cialdini_levers": [],
            "transparency_note": "Ainda não há amostras suficientes neste nicho. Nenhum benchmark externo foi fabricado.",
        }

    pieces = (
        db.query(ContentAsset)
        .filter(ContentAsset.tenant_id.in_(matching_ids))
        .all()
    )

    stepps_vals: List[float] = []
    swipe_agg: Dict[str, Dict[str, Any]] = {}
    cialdini_agg: Dict[str, Dict[str, Any]] = {}

    for p in pieces:
        xray = _extract_xray_from_piece(p)
        if not xray:
            continue
        sc = (xray.get("stepps") or {}).get("score")
        if isinstance(sc, (int, float)):
            stepps_vals.append(float(sc))

        sb = xray.get("swipe_blueprint") if isinstance(xray.get("swipe_blueprint"), dict) else {}
        if sb and sb.get("id"):
            sid = str(sb["id"])
            entry = swipe_agg.setdefault(
                sid,
                {
                    "swipe_id": sid,
                    "swipe_title": str(sb.get("title") or "Estrutura Clássica"),
                    "cialdini_lever": str(sb.get("cialdini_lever") or "Autoridade"),
                    "usage_count": 0,
                    "total_dms": 0,
                    "total_leads": 0,
                    "total_sales": 0,
                },
            )
            entry["usage_count"] += 1

    total_outcomes = 0
    for tid in matching_ids:
        for oc in store.list_outcomes(tid):
            total_outcomes += 1
            sid = str(oc.get("swipe_id") or "manual")
            if sid in swipe_agg:
                swipe_agg[sid]["total_dms"] += int(oc.get("dm_conversations", 0))
                swipe_agg[sid]["total_leads"] += int(oc.get("leads", 0))
                swipe_agg[sid]["total_sales"] += int(oc.get("sales", 0))
            lever = str(oc.get("cialdini_lever") or "Autoridade")
            c_entry = cialdini_agg.setdefault(
                lever,
                {"lever": lever, "total_dms": 0, "total_leads": 0, "total_sales": 0},
            )
            c_entry["total_dms"] += int(oc.get("dm_conversations", 0))
            c_entry["total_leads"] += int(oc.get("leads", 0))
            c_entry["total_sales"] += int(oc.get("sales", 0))

    top_swipes = sorted(
        swipe_agg.values(),
        key=lambda x: (x["total_sales"] * 40 + x["total_leads"] * 12 + x["total_dms"] * 4 + x["usage_count"]),
        reverse=True,
    )[:6]
    top_levers = sorted(
        cialdini_agg.values(),
        key=lambda x: (x["total_sales"] * 40 + x["total_leads"] * 12 + x["total_dms"] * 4),
        reverse=True,
    )[:5]

    sample_tenants = len(matching_ids)
    k_anonymity_met = sample_tenants >= MIN_K_ANONYMITY_TENANTS
    confidence = (
        "alta"
        if k_anonymity_met and total_outcomes >= 20
        else ("moderada" if sample_tenants >= 3 and len(pieces) >= 5 else "sinal_inicial")
    )

    # P2.1: Benchmarks comerciais agregados (WhatsApp -> Conversa -> Venda) protegidos por k-anonimato >= 10
    if k_anonymity_met:
        attrs = (
            db.query(CommercialAttribution)
            .filter(CommercialAttribution.tenant_id.in_(matching_ids))
            .all()
        )
        clicks = sum(1 for a in attrs if a.stage == "whatsapp_click")
        convs = sum(1 for a in attrs if a.stage == "conversation_started")
        sales = sum(1 for a in attrs if a.stage == "sale_closed")
        commercial_benchmark: Dict[str, Any] = {
            "suppressed_for_k_anonymity": False,
            "min_k_required": MIN_K_ANONYMITY_TENANTS,
            "current_tenants": sample_tenants,
            "whatsapp_to_conversation_pct": round((convs / clicks) * 100.0, 1) if clicks else None,
            "conversation_to_sale_pct": round((sales / convs) * 100.0, 1) if convs else None,
            "total_commercial_events": len(attrs),
        }
    else:
        commercial_benchmark = {
            "suppressed_for_k_anonymity": True,
            "min_k_required": MIN_K_ANONYMITY_TENANTS,
            "current_tenants": sample_tenants,
            "whatsapp_to_conversation_pct": None,
            "conversation_to_sale_pct": None,
            "note": (
                f"Taxas comerciais agregadas exigem no mínimo {MIN_K_ANONYMITY_TENANTS} contas distintas "
                "no segmento (proteção LGPD k-anonimato)."
            ),
        }

    return {
        "niche": target_niche,
        "lgpd_anonymized": True,
        "k_anonymity_threshold": MIN_K_ANONYMITY_TENANTS,
        "k_anonymity_met": k_anonymity_met,
        "sample_tenants": sample_tenants,
        "sample_pieces": len(pieces),
        "sample_outcomes": total_outcomes,
        "confidence": confidence,
        "avg_stepps_score": round(sum(stepps_vals) / len(stepps_vals), 1) if stepps_vals else None,
        "top_swipe_structures": top_swipes,
        "top_cialdini_levers": top_levers,
        "commercial_conversion_benchmark": commercial_benchmark,
        "transparency_note": (
            f"Agregado anonimizado (LGPD, k>={MIN_K_ANONYMITY_TENANTS} para conversão comercial) sobre "
            f"{sample_tenants} conta(s) e {len(pieces)} peça(s) no nicho '{target_niche}'. Nenhuma identidade individual é exposta."
        ),
    }
