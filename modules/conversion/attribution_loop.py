"""
MARCO ZERO - Loop de Atribuição, Ranking do Swipe File, Kit DM/WhatsApp & Relatório Assinatura (Fase 3).

Conecta o resultado real (conversas DM, cliques WhatsApp, leads, vendas) de volta ao
blueprint do Swipe File e à Alavanca de Cialdini que originaram cada peça — fechando o
ciclo de aprendizado sem fabricar nenhum dado.
"""
from __future__ import annotations

import json
import os
import re
import unicodedata
import urllib.parse
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import desc
from sqlalchemy.orm import Session

from database.marco_zero_models import ContentAsset, ScoutItemHistory
from database.models import LinkpageEvent, SelfReportedMetric, Tenant
from modules.conversion.proof_vault import ProofVaultStore
from modules.conversion.true_fans import compute_editorial_mix
from modules.triangulation.style_memory import StyleMemoryStore

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_OUTCOMES_DIR = os.path.join(BASE_DIR, "data", "piece_outcomes")


def _slug(text: str) -> str:
    s = unicodedata.normalize("NFKD", (text or "").lower())
    s = s.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40] or "campanha"


def _extract_xray_from_piece(piece: ContentAsset) -> Dict[str, Any]:
    sources = piece.sources_cited if isinstance(piece.sources_cited, list) else []
    for entry in sources:
        if isinstance(entry, dict) and isinstance(entry.get("xray"), dict):
            return entry["xray"]
    return {}


class OutcomeStore:
    """Persistência atômica por tenant dos resultados atribuídos por peça/Swipe File."""

    def __init__(self, outcomes_dir: Optional[str] = None):
        self.outcomes_dir = outcomes_dir or DEFAULT_OUTCOMES_DIR
        os.makedirs(self.outcomes_dir, exist_ok=True)

    def _path(self, tenant_id: int) -> str:
        return os.path.join(self.outcomes_dir, f"tenant_{tenant_id}.json")

    def list_outcomes(self, tenant_id: int) -> List[Dict[str, Any]]:
        path = self._path(tenant_id)
        if not os.path.exists(path):
            return []
        try:
            with open(path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            return data if isinstance(data, list) else []
        except Exception:
            return []

    def append_outcome(self, tenant_id: int, record: Dict[str, Any]) -> Dict[str, Any]:
        items = self.list_outcomes(tenant_id)
        items.insert(0, record)
        path = self._path(tenant_id)
        tmp = f"{path}.tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(items[:250], fh, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
        return record


def build_conversion_kit(
    brand_name: str,
    offer_name: str,
    keyword: str = "METODO",
    whatsapp_number: str = "",
    destination_url: str = "",
    objection_hint: str = "",
) -> Dict[str, Any]:
    """
    Gera um Kit de Conversão Pragmática pronto para 1-a-1 ou ManyChat:
    Palavra-Mágica + link wa.me pré-preenchido + URL com UTM + fluxo DM em 3 mensagens (Fogg + Cialdini).
    """
    clean_kw = re.sub(r"[^A-Za-z0-9]", "", (keyword or "METODO").upper())[:20] or "METODO"
    clean_phone = re.sub(r"\D+", "", whatsapp_number or "")
    if clean_phone and len(clean_phone) in (10, 11) and not clean_phone.startswith("55"):
        clean_phone = f"55{clean_phone}"

    wa_message = (
        f"Olá! Vim pelo Instagram da {brand_name} (palavra {clean_kw}) e quero entender "
        f"como funciona {offer_name}."
    )
    wa_link = (
        f"https://wa.me/{clean_phone}?text={urllib.parse.quote(wa_message)}"
        if clean_phone
        else f"https://wa.me/55SEUNUMERO?text={urllib.parse.quote(wa_message)}"
    )

    utm_campaign = _slug(f"{clean_kw}-{offer_name}")
    tracked_url = ""
    if destination_url:
        sep = "&" if "?" in destination_url else "?"
        tracked_url = (
            f"{destination_url}{sep}utm_source=instagram&utm_medium=dm_keyword"
            f"&utm_campaign={utm_campaign}"
        )

    objection_line = (
        f"Muita gente chega travada justamente por causa de {objection_hint}. "
        if objection_hint
        else ""
    )

    messages = [
        {
            "step": 1,
            "principle": "Reciprocidade imediata (Cialdini)",
            "timing": "Imediato após comentário (janela 24h)",
            "text": (
                f"Oi [Nome]! Vi seu comentário com {clean_kw}. Como prometido, sem formulário longo: "
                f"aqui está o material/resumo de {offer_name}. Me diga uma coisa rápida: hoje seu maior "
                f"gargalo é falta de tempo ou falta de previsibilidade de clientes?"
            ),
        },
        {
            "step": 2,
            "principle": "Micro-compromisso + Afinidade",
            "timing": "Após resposta do interessado",
            "text": (
                f"Faz total sentido! {objection_line}É exatamente esse ponto que estruturamos primeiro "
                f"em {brand_name} para tirar você do improviso."
            ),
        },
        {
            "step": 3,
            "principle": "Baixa fricção 1-toque (Fogg B=MAP)",
            "timing": "Transição limpa para WhatsApp",
            "text": (
                f"Se quiser, abro 15 minutos no WhatsApp para olhar seu cenário atual e te mostrar "
                f"o plano prático. É só tocar aqui que já abre direto comigo: {tracked_url or wa_link}"
            ),
        },
    ]

    return {
        "keyword": clean_kw,
        "whatsapp_link": wa_link,
        "whatsapp_prefilled_message": wa_message,
        "tracked_destination_url": tracked_url or wa_link,
        "utm_campaign": utm_campaign,
        "messages": messages,
        "manychat_ready_note": (
            f"Configure o gatilho 'Usuário comenta {clean_kw}' no ManyChat (ou responda manualmente) "
            "respeitando a janela oficial de 24h da Meta."
        ),
    }


def record_piece_outcome(
    db: Session,
    tenant_id: int,
    piece_id: Optional[int] = None,
    dm_conversations: int = 0,
    leads: int = 0,
    sales: int = 0,
    revenue_brl: float = 0.0,
    saves: int = 0,
    shares: int = 0,
    notes: str = "",
    outcome_store: Optional[OutcomeStore] = None,
) -> Dict[str, Any]:
    """Registra retorno real atribuído a uma peça/Swipe File e sincroniza com SelfReportedMetric."""
    store = outcome_store or OutcomeStore()
    swipe_id = "manual"
    swipe_title = "Peça Autoral"
    cialdini_lever = "Autoridade"
    piece_title = "Registro Direto"
    piece_format = "instagram"

    if piece_id:
        piece = (
            db.query(ContentAsset)
            .filter(ContentAsset.id == piece_id, ContentAsset.tenant_id == tenant_id)
            .first()
        )
        if piece:
            piece_title = piece.title or piece_title
            piece_format = piece.format or piece_format
            xray = _extract_xray_from_piece(piece)
            sb = xray.get("swipe_blueprint") if isinstance(xray.get("swipe_blueprint"), dict) else {}
            if sb:
                swipe_id = str(sb.get("id") or swipe_id)
                swipe_title = str(sb.get("title") or swipe_title)
                cialdini_lever = str(sb.get("cialdini_lever") or cialdini_lever)

    now = datetime.now(timezone.utc)
    record = {
        "piece_id": piece_id,
        "piece_title": piece_title,
        "piece_format": piece_format,
        "swipe_id": swipe_id,
        "swipe_title": swipe_title,
        "cialdini_lever": cialdini_lever,
        "dm_conversations": max(0, int(dm_conversations)),
        "leads": max(0, int(leads)),
        "sales": max(0, int(sales)),
        "revenue_brl": round(max(0.0, float(revenue_brl)), 2),
        "saves": max(0, int(saves)),
        "shares": max(0, int(shares)),
        "notes": (notes or "").strip(),
        "recorded_at": now.isoformat(),
    }
    store.append_outcome(tenant_id, record)

    # Sincroniza com SelfReportedMetric (tabela oficial de métricas honestas)
    if leads > 0:
        db.add(
            SelfReportedMetric(
                tenant_id=tenant_id,
                metric_type="lead",
                quantity=leads,
                revenue=0.0,
                channel="instagram",
                notes=f"[Peça #{piece_id or 'direta'}] {swipe_title}: {notes}".strip()[:400],
                reported_at=now,
            )
        )
    if sales > 0 or revenue_brl > 0:
        db.add(
            SelfReportedMetric(
                tenant_id=tenant_id,
                metric_type="sale",
                quantity=max(1, sales) if revenue_brl > 0 else sales,
                revenue=round(max(0.0, float(revenue_brl)), 2),
                channel="whatsapp",
                notes=f"[Peça #{piece_id or 'direta'}] {swipe_title}: {notes}".strip()[:400],
                reported_at=now,
            )
        )
    if leads > 0 or sales > 0 or revenue_brl > 0:
        db.commit()

    return record


def compute_swipe_leaderboard(
    db: Session,
    tenant_id: int,
    outcome_store: Optional[OutcomeStore] = None,
) -> Dict[str, Any]:
    """
    Ranqueia quais estruturas do Swipe File e Alavancas de Cialdini mais geram
    conversas, leads e receita reais para o tenant.
    """
    store = outcome_store or OutcomeStore()
    outcomes = store.list_outcomes(tenant_id)
    pieces = (
        db.query(ContentAsset)
        .filter(ContentAsset.tenant_id == tenant_id)
        .order_by(desc(ContentAsset.created_at))
        .limit(100)
        .all()
    )

    by_swipe: Dict[str, Dict[str, Any]] = {}
    by_cialdini: Dict[str, Dict[str, Any]] = {}

    for p in pieces:
        xray = _extract_xray_from_piece(p)
        sb = xray.get("swipe_blueprint") if isinstance(xray.get("swipe_blueprint"), dict) else {}
        if not sb:
            continue
        sid = str(sb.get("id") or "custom")
        entry = by_swipe.setdefault(
            sid,
            {
                "swipe_id": sid,
                "swipe_title": str(sb.get("title") or "Estrutura Autoral"),
                "cialdini_lever": str(sb.get("cialdini_lever") or "Autoridade"),
                "pieces_created": 0,
                "dm_conversations": 0,
                "leads": 0,
                "sales": 0,
                "revenue_brl": 0.0,
                "saves": 0,
                "shares": 0,
                "avg_stepps": [],
            },
        )
        entry["pieces_created"] += 1
        stepps_score = (xray.get("stepps") or {}).get("score")
        if isinstance(stepps_score, (int, float)):
            entry["avg_stepps"].append(float(stepps_score))

    for oc in outcomes:
        sid = str(oc.get("swipe_id") or "manual")
        entry = by_swipe.setdefault(
            sid,
            {
                "swipe_id": sid,
                "swipe_title": str(oc.get("swipe_title") or "Peça Autoral"),
                "cialdini_lever": str(oc.get("cialdini_lever") or "Autoridade"),
                "pieces_created": 1,
                "dm_conversations": 0,
                "leads": 0,
                "sales": 0,
                "revenue_brl": 0.0,
                "saves": 0,
                "shares": 0,
                "avg_stepps": [],
            },
        )
        entry["dm_conversations"] += int(oc.get("dm_conversations", 0))
        entry["leads"] += int(oc.get("leads", 0))
        entry["sales"] += int(oc.get("sales", 0))
        entry["revenue_brl"] = round(entry["revenue_brl"] + float(oc.get("revenue_brl", 0.0)), 2)
        entry["saves"] += int(oc.get("saves", 0))
        entry["shares"] += int(oc.get("shares", 0))

        lever = entry["cialdini_lever"]
        c_entry = by_cialdini.setdefault(
            lever,
            {"lever": lever, "dm_conversations": 0, "leads": 0, "sales": 0, "revenue_brl": 0.0},
        )
        c_entry["dm_conversations"] += int(oc.get("dm_conversations", 0))
        c_entry["leads"] += int(oc.get("leads", 0))
        c_entry["sales"] += int(oc.get("sales", 0))
        c_entry["revenue_brl"] = round(c_entry["revenue_brl"] + float(oc.get("revenue_brl", 0.0)), 2)

    leaderboard: List[Dict[str, Any]] = []
    for item in by_swipe.values():
        scores = item.pop("avg_stepps")
        avg_stepps = round(sum(scores) / len(scores), 1) if scores else None
        # Impacto ponderado auditável (vendas > leads > DMs > saves/shares)
        impact_score = (
            item["sales"] * 40
            + item["leads"] * 12
            + item["dm_conversations"] * 4
            + item["saves"] * 1
            + item["shares"] * 2
        )
        leaderboard.append({
            **item,
            "avg_stepps": avg_stepps,
            "impact_score": impact_score,
        })

    leaderboard.sort(key=lambda x: (x["impact_score"], x["revenue_brl"], x["pieces_created"]), reverse=True)
    cialdini_rank = sorted(
        by_cialdini.values(),
        key=lambda x: (x["sales"], x["leads"], x["dm_conversations"]),
        reverse=True,
    )

    return {
        "total_outcomes_recorded": len(outcomes),
        "leaderboard": leaderboard[:10],
        "top_cialdini_levers": cialdini_rank[:6],
        "editorial_mix_30d": compute_editorial_mix(db, tenant_id, days=30),
    }


def build_weekly_signature_report(
    db: Session,
    tenant: Tenant,
    days: int = 7,
    proof_vault: Optional[ProofVaultStore] = None,
    outcome_store: Optional[OutcomeStore] = None,
    style_memory: Optional[StyleMemoryStore] = None,
) -> Dict[str, Any]:
    """
    Artefato Assinatura ("Relatório Semanal Marco Zero"):
    100% lastreado em eventos reais do período + versão textual pronta para WhatsApp.
    """
    since = datetime.now(timezone.utc) - timedelta(days=max(1, days))
    pv = proof_vault or ProofVaultStore()
    os_store = outcome_store or OutcomeStore()
    sm = style_memory or StyleMemoryStore()

    pieces = (
        db.query(ContentAsset)
        .filter(ContentAsset.tenant_id == tenant.id, ContentAsset.created_at >= since)
        .all()
    )
    stepps_scores = []
    for p in pieces:
        xray = _extract_xray_from_piece(p)
        sc = (xray.get("stepps") or {}).get("score")
        if isinstance(sc, (int, float)):
            stepps_scores.append(float(sc))

    radar_signals_count = (
        db.query(ScoutItemHistory)
        .filter(ScoutItemHistory.tenant_id == tenant.id, ScoutItemHistory.captured_at >= since)
        .count()
    )

    page_views = (
        db.query(LinkpageEvent)
        .filter(
            LinkpageEvent.tenant_id == tenant.id,
            LinkpageEvent.created_at >= since,
            LinkpageEvent.is_bot == False,  # noqa: E712
            LinkpageEvent.is_test == False,  # noqa: E712
            LinkpageEvent.event_type == "page_view",
        )
        .count()
    )
    whatsapp_clicks = (
        db.query(LinkpageEvent)
        .filter(
            LinkpageEvent.tenant_id == tenant.id,
            LinkpageEvent.created_at >= since,
            LinkpageEvent.is_bot == False,  # noqa: E712
            LinkpageEvent.is_test == False,  # noqa: E712
            LinkpageEvent.event_type == "whatsapp_click",
        )
        .count()
    )

    outcomes_all = os_store.list_outcomes(tenant.id)
    recent_outcomes = []
    for oc in outcomes_all:
        try:
            dt = datetime.fromisoformat(oc.get("recorded_at", ""))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            if dt >= since:
                recent_outcomes.append(oc)
        except Exception:
            continue

    dm_total = sum(int(o.get("dm_conversations", 0)) for o in recent_outcomes)
    leads_total = sum(int(o.get("leads", 0)) for o in recent_outcomes)
    sales_total = sum(int(o.get("sales", 0)) for o in recent_outcomes)
    revenue_total = round(sum(float(o.get("revenue_brl", 0.0)) for o in recent_outcomes), 2)

    mix = compute_editorial_mix(db, tenant.id, days=max(days, 30))
    lb = compute_swipe_leaderboard(db, tenant.id, outcome_store=os_store)
    proof_cov = pv.coverage_summary(tenant.id)
    style_prof = sm.get_profile(tenant.id)
    top_swipe = lb["leaderboard"][0]["swipe_title"] if lb["leaderboard"] else "Aguardando primeiras peças"

    avg_stepps = round(sum(stepps_scores) / len(stepps_scores), 1) if stepps_scores else None
    period_label = f"Últimos {days} dias"

    whatsapp_text = (
        f"*RELATÓRIO SEMANAL MARCO ZERO · {tenant.name}*\n"
        f"Período: {period_label} | Nicho: {tenant.niche or 'Serviços Especializados'}\n"
        f"────────────────────\n"
        f"• Peças moldadas no Estúdio: {len(pieces)}"
        + (f" (Score STEPPS médio: {avg_stepps}/100)\n" if avg_stepps is not None else "\n")
        + f"• Sinais reais captados no Radar Vivo: {radar_signals_count}\n"
        + f"• Visitas na Página: {page_views} | Cliques WhatsApp: {whatsapp_clicks}\n"
        + f"• Conversas DM: {dm_total} | Leads: {leads_total} | Vendas: {sales_total}"
        + (f" (R$ {revenue_total:,.2f})\n" if revenue_total > 0 else "\n")
        + f"• Mix Marca × Ativação (30d): {mix['brand_pct']}% / {mix['activation_pct']}%\n"
        + f"• Estrutura líder do Swipe File: {top_swipe}\n"
        + f"• Provas sociais autorizadas (LGPD): {proof_cov['publishable_proofs']} | Style Memory: {style_prof['learned_edits_count']} edições\n"
        + f"────────────────────\n"
        + f"Próximo foco: {mix['recommendation']}"
    )

    return {
        "tenant_id": tenant.id,
        "brand_name": tenant.name,
        "niche": tenant.niche or "Serviços Especializados",
        "period_days": days,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "metrics": {
            "pieces_created": len(pieces),
            "avg_stepps_score": avg_stepps,
            "radar_signals_captured": radar_signals_count,
            "page_views_observed": page_views,
            "whatsapp_clicks_observed": whatsapp_clicks,
            "dm_conversations_reported": dm_total,
            "leads_reported": leads_total,
            "sales_reported": sales_total,
            "revenue_reported_brl": revenue_total,
            "publishable_proofs_count": proof_cov["publishable_proofs"],
            "style_memory_edits": style_prof["learned_edits_count"],
        },
        "editorial_mix": mix,
        "top_swipe_structure": top_swipe,
        "leaderboard_preview": lb["leaderboard"][:3],
        "whatsapp_share_text": whatsapp_text,
        "integrity_note": "Métricas observadas (Página/Radar/Estúdio) separadas explicitamente de resultados declarados pelo cliente.",
    }
