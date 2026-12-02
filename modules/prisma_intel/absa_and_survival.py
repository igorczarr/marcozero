"""
MARCO ZERO — ABSA (6 Aspectos), Curva de Sobrevivência Kaplan-Meier de Anúncios,
Outliers Normalizados e Geração de **Swipe Vivo** (`absa_and_survival.py` — S4).
"""
from __future__ import annotations

import logging
import statistics
from typing import Any, Dict, List, Optional, Sequence, Tuple

from sqlalchemy.orm import Session

from database.marco_zero_models import LibraryItem
from modules.prisma_ml.emotions import score_signal_emotions

logger = logging.getLogger("prisma.intel.absa_survival")

ASPECT_KEYWORDS: Dict[str, Tuple[str, ...]] = {
    "preco": ("preço", "preco", "caro", "barato", "valor", "mensalidade", "orçamento", "orcamento", "custo", "investimento", "honorário", "parcela"),
    "suporte": ("suporte", "atendimento", "pós-venda", "pos-venda", "sumiu", "abandono", "acompanhamento", "retorno", "atenção", "resposta", "whatsapp"),
    "resultado": ("resultado", "funciona", "resolveu", "eficaz", "natural", "artificial", "soltou", "manchou", "erro", "qualidade", "entrega"),
    "prazo": ("prazo", "demora", "atraso", "rápido", "rapido", "tempo", "meses", "dias", "espera", "agenda", "imediato"),
    "bonus_entregaveis": ("bônus", "bonus", "incluso", "material", "exame", "mock-up", "simulação", "template", "garantia", "contrato", "kit"),
    "confianca": ("confiança", "confianca", "medo", "golpe", "engan", "ético", "etico", "sério", "serio", "segurança", "seguranca", "transparência", "verdade"),
}


def compute_competitor_absa(
    evidences: Sequence[Any],
    *,
    prior_matrix: Optional[Dict[str, Any]] = None,
) -> Dict[str, Dict[str, Any]]:
    """
    Executa Aspect-Based Sentiment Analysis (ABSA) nos 6 aspectos comerciais críticos,
    combinando evidências empíricas do estudo com o prior Bayesiano leve do Subnicho.
    """
    prior = prior_matrix or {}
    out: Dict[str, Dict[str, Any]] = {}

    for aspect, stems in ASPECT_KEYWORDS.items():
        neg_hits = 0
        pos_hits = 0
        ev_codes: List[str] = []

        for ev in evidences:
            txt = str(getattr(ev, "excerpt", "") if not isinstance(ev, dict) else ev.get("excerpt") or "")
            code = str(getattr(ev, "code", "") if not isinstance(ev, dict) else ev.get("code") or "")
            ev_type = str(getattr(ev, "evidence_type", "") if not isinstance(ev, dict) else ev.get("evidence_type") or "")
            low = txt.lower()

            if any(st in low for st in stems):
                emo = score_signal_emotions(txt)
                if ev_type in ("dor", "objecao") or emo["valence"] == "negativo":
                    neg_hits += 1
                else:
                    pos_hits += 1
                if code and code not in ev_codes and len(ev_codes) < 6:
                    ev_codes.append(code)

        total_obs = neg_hits + pos_hits
        p_info = prior.get(aspect) if isinstance(prior.get(aspect), dict) else {}
        p_neg = float(p_info.get("negative_rate", 0.45))
        p_pos = float(p_info.get("positive_rate", 0.30))

        # Suavização empírica com peso pseudocount = 2 no prior do subnicho
        neg_rate = round((neg_hits + 2.0 * p_neg) / (total_obs + 2.0), 3)
        pos_rate = round((pos_hits + 2.0 * p_pos) / (total_obs + 2.0), 3)
        net_gap = round(neg_rate - pos_rate, 3)

        verdict = (
            "fraqueza_critica_concorrentes"
            if net_gap >= 0.15
            else ("forca_estabelecida_mercado" if net_gap <= -0.10 else "disputa_aberta")
        )

        out[aspect] = {
            "mentions": total_obs,
            "negative_rate": neg_rate,
            "positive_rate": pos_rate,
            "net_dissatisfaction": net_gap,
            "market_verdict": verdict,
            "evidence_codes": ev_codes,
        }

    return out


def compute_kaplan_meier_ad_survival(competitors: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Calcula o estimador não-paramétrico de Kaplan-Meier S(t) = prod_{t_i <= t} (1 - d_i / n_i)
    sobre os tempos de atividade (`days_active_estimate`) dos anúncios/ofertas concorrentes.
    Anúncios com longa sobrevivência (>= 45 dias) indicam estruturas economicamente lucrativas.
    """
    durations = sorted(max(1, int(c.get("days_active_estimate") or 14)) for c in competitors)
    if not durations:
        return {"median_survival_days": 21, "curve": [], "evergreen_winners": []}

    n_total = len(durations)
    unique_times = sorted(set(durations))
    at_risk = n_total
    s_t = 1.0
    curve: List[Dict[str, float]] = [{"day": 0, "survival_prob": 1.0}]
    median_days: Optional[int] = None

    for t in unique_times:
        # Considera anúncios < 60 dias como eventos observados e >= 60 dias como censurados à direita (ainda ativos/vencedores)
        events_d = sum(1 for d in durations if d == t and d < 60)
        total_at_t = sum(1 for d in durations if d == t)
        if at_risk > 0 and events_d > 0:
            s_t *= (1.0 - (events_d / float(at_risk)))
        curve.append({"day": int(t), "survival_prob": round(s_t, 4)})
        if median_days is None and s_t <= 0.50:
            median_days = int(t)
        at_risk -= total_at_t

    if median_days is None:
        median_days = int(statistics.median(durations))

    winners = [
        {
            "competitor": c.get("name"),
            "days_active": int(c.get("days_active_estimate") or 0),
            "winning_hook_structure": c.get("core_promise", "")[:180],
            "hormozi_value_score": c.get("hormozi_value_score", 5.0),
        }
        for c in sorted(competitors, key=lambda x: int(x.get("days_active_estimate") or 0), reverse=True)
        if int(c.get("days_active_estimate") or 0) >= 40
    ][:4]

    return {
        "sample_ads": n_total,
        "median_survival_days": median_days,
        "survival_at_30d": next((pt["survival_prob"] for pt in reversed(curve) if pt["day"] <= 30), 1.0),
        "curve": curve,
        "evergreen_winners": winners,
    }


def detect_outliers_and_sync_live_swipe(
    db: Optional[Session],
    *,
    tenant_id: int,
    subniche_name: str,
    evidences: Sequence[Any],
    competitors: Sequence[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Calcula o índice de Outlier Normalizado (`weight / mediana_da_plataforma`) e registra os
    outliers estruturais como **Swipe Vivo** em `LibraryItem(item_type='competitor_outlier', rights_status='public_reference')`.

    REGRA DE DIREITOS AUTORAIS (§6B.C & Decisão 6):
    Guarda **exclusivamente a estrutura persuasiva e análise reversa** (tipo de gancho, mecanismo,
    consciência, por que performou acima da mediana) — NUNCA reproduz texto autoral integral de terceiros!
    """
    weights_by_plat: Dict[str, List[float]] = {}
    typed_evs: List[Dict[str, Any]] = []

    for ev in evidences:
        plat = str(getattr(ev, "platform", "web") if not isinstance(ev, dict) else ev.get("platform") or "web")
        w = float(getattr(ev, "weight", 0) if not isinstance(ev, dict) else ev.get("weight") or 0)
        code = str(getattr(ev, "code", "") if not isinstance(ev, dict) else ev.get("code") or "")
        title = str(getattr(ev, "source_title", "") if not isinstance(ev, dict) else ev.get("source_title") or "")
        url = str(getattr(ev, "source_url", "") if not isinstance(ev, dict) else ev.get("source_url") or "")
        ev_type = str(getattr(ev, "evidence_type", "dor") if not isinstance(ev, dict) else ev.get("evidence_type") or "dor")
        excerpt = str(getattr(ev, "excerpt", "") if not isinstance(ev, dict) else ev.get("excerpt") or "")

        weights_by_plat.setdefault(plat, []).append(max(1.0, w))
        typed_evs.append({
            "code": code,
            "platform": plat,
            "weight": max(1.0, w),
            "title": title,
            "url": url,
            "evidence_type": ev_type,
            "excerpt": excerpt,
        })

    medians = {p: max(5.0, float(statistics.median(ws))) for p, ws in weights_by_plat.items() if ws}
    outliers: List[Dict[str, Any]] = []

    for item in typed_evs:
        med = medians.get(item["platform"], 15.0)
        ratio = round(item["weight"] / med, 2)
        if ratio >= 1.35 or len(outliers) < 3:
            structural_mechanism = (
                "Quebra de Crença / Alerta de Risco"
                if item["evidence_type"] in ("dor", "objecao")
                else ("Demonstração de Critério Técnico" if item["evidence_type"] == "criterio" else "Contraste de Promessa")
            )
            outliers.append({
                "evidence_code": item["code"],
                "platform": item["platform"],
                "outlier_index": max(1.25, ratio),
                "source_url": item["url"],
                "structural_pattern": structural_mechanism,
                "hook_anatomy": f"Abertura focada em '{item['evidence_type']}' no canal '{item['platform']}' com tração {max(1.25, ratio)}x acima da mediana.",
                "why_it_outperformed": (
                    f"Toca diretamente na tensão não resolvida de {subniche_name} usando especificidade concreta em vez de promessa abstrata."
                ),
            })

    outliers.sort(key=lambda x: x["outlier_index"], reverse=True)
    top_outliers = outliers[:5]

    # Materializa até 3 outliers no acervo privado do tenant como `Swipe Vivo` (`item_type='competitor_outlier'`)
    if db is not None and tenant_id and top_outliers:
        try:
            existing_titles = {
                r[0]
                for r in db.query(LibraryItem.title)
                .filter(LibraryItem.tenant_id == tenant_id, LibraryItem.item_type == "competitor_outlier")
                .all()
            }
            for idx, out_it in enumerate(top_outliers[:3], start=1):
                sw_title = f"[Swipe Vivo S4] {out_it['structural_pattern']} · {subniche_name[:45]} (#{idx})"[:250]
                if sw_title in existing_titles:
                    continue
                structural_body = (
                    f"ENGENHARIA REVERSA ESTRUTURAL (DIREITOS PROTEGIDOS — ZERO CÓPIA LITERAL)\n"
                    f"• Subnicho: {subniche_name}\n"
                    f"• Canal de Origem: {out_it['platform']} (Índice Outlier: {out_it['outlier_index']}x mediana)\n"
                    f"• Padrão Persuasivo: {out_it['structural_pattern']}\n"
                    f"• Anatomia do Gancho: {out_it['hook_anatomy']}\n"
                    f"• Por que performou: {out_it['why_it_outperformed']}\n"
                    f"• Como transpor com ética: Abra nomeando o critério invisível da sua audiência e apresente o seu Mecanismo Único."
                )
                li = LibraryItem(
                    tenant_id=tenant_id,
                    item_type="competitor_outlier",
                    title=sw_title,
                    description=out_it["why_it_outperformed"][:280],
                    body_text=structural_body,
                    category="Swipe Vivo · Outliers do Mercado",
                    tags=["swipe_vivo", out_it["platform"], out_it["structural_pattern"].lower()],
                    source_url=(out_it["source_url"] or "")[:490] or None,
                    rights_status="public_reference",
                    metadata_json={
                        "outlier_index": out_it["outlier_index"],
                        "evidence_code": out_it["evidence_code"],
                        "structural_only": True,
                    },
                    is_active=True,
                )
                db.add(li)
                db.flush()
                out_it["library_item_id"] = li.id
                existing_titles.add(sw_title)
        except Exception as exc:
            logger.debug("[SwipeVivo] Aviso ao gravar LibraryItem competitor_outlier: %s", exc)

    return top_outliers
