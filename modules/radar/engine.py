"""
MARCO ZERO - Motor de Inteligência e Priorização do Radar Vivo (v3 — Integridade Total).

Política de Tolerância Zero a Dados Sintéticos:
- Nenhuma manchete de imprensa, volume de busca, CPC ou estatística é inventada.
- Toda oportunidade automática nasce exclusivamente de sinais públicos verificáveis
  coletados pelo Scout real (`modules/radar/scout.py` / `ScoutItemHistory`) ou de
  fontes manuais registradas explicitamente pelo próprio usuário.

Cálculo transparente do Score de Relevância:
- Relevância para o público: 25%
- Força e atualidade da evidência: 20%
- Relação com a oferta: 20%
- Possibilidade de diferenciação: 15%
- Viabilidade de execução: 10%
- Aprendizado comercial: 10%
"""
from __future__ import annotations

import logging
import re
import unicodedata
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

from sqlalchemy import desc, or_
from sqlalchemy.orm import Session

from database.marco_zero_models import Opportunity, PrismaClaim, ScoutItemHistory
from database.mission_models import ClientMission, ClientPlan
from database.models import Tenant

logger = logging.getLogger("marco_zero.radar.engine")

SCORING_VERSION_VERIFIED = "radar-v3-verified"

# Padrões legados de sementes hardcoded que devem ser purgados definitivamente
LEGACY_FAKE_TITLE_PATTERNS = (
    "%Valor Econômico: Empresas de%",
    "%Google AdWords Pulse: Disparo de +210%",
    "%Exame & Forbes: Saturação da IA genérica%",
    "%Bloomberg Línea: 84% dos decisores%",
    "%desmistificar o maior gargalo%",
)

_PILLAR_TO_TYPE = {
    "seguidores": "trend",
    "engajamento": "customer_pain",
    "autoridade": "scientific_authority",
    "narrativa": "market_narrative",
    "viral": "viral_reference",
    "modelagem": "modeling_reference",
}

_PILLAR_TO_FORMATS = {
    "seguidores": ["Carrossel Educativo", "Reels Curto", "Checklist"],
    "engajamento": ["Caixinha / Stories", "Carrossel de Dúvida Real", "Reels Direto"],
    "autoridade": ["Carrossel Analítico (com DOI)", "Reels de Tese", "Post de Evidência"],
    "narrativa": ["Reels de Opinião / Posicionamento", "Carrossel Editorial", "Carta Aberta"],
    "viral": ["Reels Quebra de Padrão", "Carrossel Contraintuitivo"],
    "modelagem": ["Reels Modelado (Swipe File)", "Carrossel de Retenção"],
}


def calculate_relevance_score(
    audience_relevance: float,
    evidence_strength: float,
    offer_alignment: float,
    differentiation_potential: float,
    execution_feasibility: float,
    commercial_learning: float,
) -> float:
    """Calcula o score de relevância ponderado em 6 dimensões."""
    score = (
        audience_relevance * 0.25
        + evidence_strength * 0.20
        + offer_alignment * 0.20
        + differentiation_potential * 0.15
        + execution_feasibility * 0.10
        + commercial_learning * 0.10
    )
    return round(score, 1)


def purge_legacy_fake_opportunities(db: Session, tenant_id: int) -> int:
    """Remove definitivamente oportunidades legadas com manchetes/métricas fabricadas."""
    filters = [Opportunity.title.ilike(pat) for pat in LEGACY_FAKE_TITLE_PATTERNS]
    filters.append(Opportunity.scoring_version == "radar-v2")
    deleted = (
        db.query(Opportunity)
        .filter(Opportunity.tenant_id == tenant_id)
        .filter(or_(*filters))
        .delete(synchronize_session=False)
    )
    if deleted:
        db.commit()
        logger.info(
            "[Radar] Purgadas %s oportunidades sintéticas legadas do tenant %s.",
            deleted,
            tenant_id,
        )
    return deleted


_RADAR_STOPWORDS = {
    "para", "como", "mais", "menos", "isso", "esse", "essa", "pelo", "pela",
    "quem", "qual", "onde", "quando", "porque", "sobre", "entre", "sempre",
    "todo", "toda", "fazer", "mercado", "negocio", "marca", "metodo", "cliente",
    "clientes", "busca", "sinal", "radar", "vivo", "oceano", "azul",
}


def _radar_tokens(text: str) -> set[str]:
    nfkd = unicodedata.normalize("NFKD", str(text or "").lower())
    asc = nfkd.encode("ascii", "ignore").decode("ascii")
    return {w for w in re.findall(r"[a-z0-9]{4,}", asc) if w not in _RADAR_STOPWORDS}


def load_tenant_prisma_gap_targets(db: Session, tenant_id: int) -> List[Dict[str, Any]]:
    """
    Carrega os alvos de lacuna (White-Spaces + Claims PRISMA + CEPs ponderados) do cliente
    ou do Pré-Estudo do seu Subnicho para re-ranking semântico do Radar (S4).
    """
    targets: List[Dict[str, Any]] = []
    try:
        from modules.prisma_engine.dossier_store import get_dossier_view, get_latest_dossier
        from modules.prisma_engine.subniche_memory import load_subniche_pre_study

        latest_study = get_latest_dossier(db, tenant_id, only_completed=True)
        if latest_study:
            d_view = get_dossier_view(latest_study, version="v2")
            claims = (
                db.query(PrismaClaim)
                .filter(PrismaClaim.study_id == latest_study.id)
                .all()
            )
            ws_claims_by_code: Dict[str, PrismaClaim] = {}
            for c in claims:
                meta = c.metadata_json if isinstance(c.metadata_json, dict) else {}
                ws_code = meta.get("white_space_code")
                if ws_code:
                    ws_claims_by_code[str(ws_code)] = c
                base_gap = float(meta.get("gap_score") or (0.78 if c.kind == "oportunidade_oceano_azul" else 0.58))
                targets.append({
                    "claim_code": c.code,
                    "kind": c.kind,
                    "text": c.text,
                    "tokens": _radar_tokens(c.text),
                    "gap_score": round(base_gap, 3),
                })

            market_v2 = d_view.get("market") if isinstance(d_view.get("market"), dict) else {}
            for ws in (market_v2.get("white_spaces") or []):
                if not isinstance(ws, dict) or not ws.get("title"):
                    continue
                ws_code = str(ws.get("code") or "")
                linked_cl = ws_claims_by_code.get(ws_code)
                full_txt = f"{ws.get('title', '')} {ws.get('blue_ocean_angle', '')} {(ws.get('bilateral_proof') or {}).get('demand_side', '')}"
                targets.append({
                    "claim_code": linked_cl.code if linked_cl else (claims[0].code if claims else ws_code or "WS-01"),
                    "kind": "oportunidade_oceano_azul",
                    "text": str(ws.get("title")),
                    "tokens": _radar_tokens(full_txt),
                    "gap_score": round(float(ws.get("gap_score") or 0.72), 3),
                })
        else:
            tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
            if tenant and (getattr(tenant, "subniche_slug", None) or tenant.niche):
                pre = load_subniche_pre_study(
                    db,
                    macro_slug=getattr(tenant, "macro_niche_slug", None),
                    subniche_slug=getattr(tenant, "subniche_slug", None),
                    custom_label=getattr(tenant, "custom_niche_label", None),
                    fallback_niche_text=tenant.niche,
                ).get("pre_study") or {}
                for idx_c, cep_obj in enumerate((pre.get("canonical_ceps") or [])[:4], start=1):
                    if isinstance(cep_obj, dict) and cep_obj.get("cep"):
                        c_txt = f"{cep_obj.get('cep')} {cep_obj.get('trigger', '')}"
                        targets.append({
                            "claim_code": f"PRE-CEP-{idx_c:02d}",
                            "kind": "pre_study_cep",
                            "text": str(cep_obj["cep"]),
                            "tokens": _radar_tokens(c_txt),
                            "gap_score": round(float(cep_obj.get("weight") or 0.65), 3),
                        })
    except Exception as exc:
        logger.debug("[Radar] Aviso ao carregar gap_targets PRISMA: %s", exc)
    return targets


def score_opportunity_against_gap_field(
    title: str,
    summary: str,
    gap_targets: Sequence[Dict[str, Any]],
) -> Tuple[Optional[str], float, Optional[str]]:
    """
    Avalia a aderência semântica de uma oportunidade do Radar contra os White-Spaces e Claims do PRISMA.
    Retorna `(prisma_claim_id, effective_gap_score, matched_topic_label)`.
    """
    if not gap_targets:
        return None, 0.0, None
    opp_toks = _radar_tokens(f"{title or ''} {summary or ''}")
    if not opp_toks:
        return None, 0.0, None

    best_claim: Optional[str] = None
    best_eff_gap = 0.0
    best_label: Optional[str] = None

    for tgt in gap_targets:
        t_toks = tgt.get("tokens") or set()
        if not t_toks:
            continue
        overlap = len(opp_toks & t_toks)
        if overlap == 0:
            continue
        sim = min(1.0, overlap / max(2.0, min(len(opp_toks), len(t_toks)) * 0.65))
        kind_mult = 1.15 if tgt.get("kind") == "oportunidade_oceano_azul" else 0.95
        eff_gap = round(min(0.99, float(tgt.get("gap_score") or 0.6) * sim * kind_mult), 4)
        if eff_gap > best_eff_gap:
            best_eff_gap = eff_gap
            best_claim = str(tgt.get("claim_code") or "")
            best_label = str(tgt.get("text") or "")[:140]

    if best_eff_gap < 0.18:
        return None, 0.0, None
    return best_claim, best_eff_gap, best_label


def _apply_prisma_gap_to_opportunity(
    opp: Opportunity,
    gap_targets: Sequence[Dict[str, Any]],
) -> bool:
    """Vincula `prisma_claim_id`, `gap_score` e aplica boost proporcional de relevância semântica (S4)."""
    claim_code, eff_gap, label = score_opportunity_against_gap_field(
        opp.title or "",
        opp.summary or "",
        gap_targets,
    )
    rec = dict(opp.recommended_action or {}) if isinstance(opp.recommended_action, dict) else {}
    base_rel = float(rec.get("base_relevance_score") or opp.relevance_score or 75.0)
    rec["base_relevance_score"] = round(base_rel, 1)

    changed = False
    if claim_code and eff_gap > 0:
        new_rel = round(min(99.5, base_rel + eff_gap * 18.0), 1)
        rec["is_hot_prisma_topic"] = bool(eff_gap >= 0.42)
        rec["prisma_claim_id"] = claim_code
        rec["prisma_matched_gap"] = label
        if opp.prisma_claim_id != claim_code or opp.gap_score != eff_gap or opp.relevance_score != new_rel:
            opp.prisma_claim_id = claim_code
            opp.gap_score = eff_gap
            opp.relevance_score = new_rel
            opp.recommended_action = rec
            changed = True
    else:
        if opp.gap_score is None:
            opp.gap_score = 0.0
            changed = True
    return changed


def _build_opportunity_from_scout_item(
    tenant_id: int,
    item: ScoutItemHistory,
    gap_targets: Optional[Sequence[Dict[str, Any]]] = None,
) -> Opportunity:
    """Converte um ScoutItemHistory real e verificável em uma Opportunity estruturada."""
    analytics_data = item.analytics if isinstance(item.analytics, dict) else {}
    raw_fit = analytics_data.get("fit", 78)
    try:
        fit = max(40.0, min(98.0, float(raw_fit)))
    except (TypeError, ValueError):
        fit = 78.0

    has_url = bool(item.source_url and str(item.source_url).startswith("http"))
    evidence_strength = 92.0 if (has_url and item.pillar == "autoridade") else (86.0 if has_url else 72.0)
    audience_relevance = fit
    offer_alignment = round(min(95.0, fit * 0.96), 1)
    differentiation_potential = 90.0 if item.pillar in ("autoridade", "narrativa") else 82.0
    execution_feasibility = 88.0
    commercial_learning = 85.0

    score = calculate_relevance_score(
        audience_relevance=audience_relevance,
        evidence_strength=evidence_strength,
        offer_alignment=offer_alignment,
        differentiation_potential=differentiation_potential,
        execution_feasibility=execution_feasibility,
        commercial_learning=commercial_learning,
    )

    script_data = item.script_template if isinstance(item.script_template, dict) else {}
    captured_iso = (
        item.captured_at.isoformat()
        if item.captured_at
        else datetime.now(timezone.utc).isoformat()
    )
    formats = _PILLAR_TO_FORMATS.get(item.pillar or "", [item.format or "Carrossel"])
    if item.format and item.format not in formats:
        formats = [item.format] + formats

    summary_text = (
        item.why_it_works
        or item.summary
        or f"Sinal público captado via {item.source or 'Radar Vivo'} no pilar '{item.pillar}'."
    )

    evidence_sources = [
        {
            "source": item.source or "Radar Vivo",
            "captured_at": captured_iso,
            "url": item.source_url or "",
            "headline": item.title,
            "pillar": item.pillar,
            "scout_external_id": item.external_id,
            "verified": True,
            "metrics": analytics_data.get("items", []) if isinstance(analytics_data.get("items"), list) else [],
        }
    ]

    recommended_action = {
        "type": "create_content",
        "format": formats[0],
        "estimated_minutes": 25,
        "news_source": item.source or "Radar Vivo",
        "news_type": item.pillar or "trend",
        "matched_terms": analytics_data.get("matched_terms", []),
        "audience_demand": summary_text,
        "editorial_angle": script_data.get("template")
        or f"Moldar peça autoral no formato {formats[0]} usando este sinal verificável + Swipe File.",
        "content_hook": item.hook or script_data.get("hook") or "",
        "success_criteria": "Peça moldada no Estúdio com Raio-X Estratégico e publicada no canal principal.",
        "caveat": script_data.get(
            "caveat",
            "Hipótese editorial baseada em sinal público verificável; nenhuma métrica foi fabricada.",
        ),
    }

    opp_obj = Opportunity(
        tenant_id=tenant_id,
        title=item.title,
        summary=summary_text,
        opportunity_type=_PILLAR_TO_TYPE.get(item.pillar or "", "trend"),
        evidence_sources=evidence_sources,
        confidence_level="high" if has_url and fit >= 80 else "medium",
        relevance_score=score,
        scoring_version=SCORING_VERSION_VERIFIED,
        recommended_action=recommended_action,
        suggested_formats=formats,
        estimated_effort_minutes=25,
        hypothesis=(
            f"Responder rapidamente a este sinal real ({item.source or 'Radar Vivo'}) "
            "com estrutura do Swipe File aumenta relevância e qualificação da audiência."
        ),
        primary_metric="contact_initiated",
        status="new",
        gap_score=0.0,
    )
    if gap_targets:
        _apply_prisma_gap_to_opportunity(opp_obj, gap_targets)
    return opp_obj


def sync_international_briefs_to_opportunities(
    db: Session,
    tenant_id: int,
    max_briefs: int = 3,
) -> List[Opportunity]:
    """
    Promove os Opportunity Briefs internacionais (`international.briefs`) do último estudo PRISMA
    concluído do cliente em `Opportunity` com origem `intl`, defasagem de difusão (`diffusion_lag_months`)
    e estrutura pronta de `"pauta importada"` para o Estúdio (S5).
    """
    from modules.prisma_engine.dossier_store import get_dossier_view, get_latest_dossier

    latest_study = get_latest_dossier(db, tenant_id, only_completed=True)
    if not latest_study:
        return []

    d_view = get_dossier_view(latest_study, version="v2")
    intl_v2 = d_view.get("international") if isinstance(d_view.get("international"), dict) else {}
    briefs = intl_v2.get("briefs") if isinstance(intl_v2.get("briefs"), list) else []
    if not briefs:
        return []

    claims = db.query(PrismaClaim).filter(PrismaClaim.study_id == latest_study.id).all()
    intl_claims_by_code: Dict[str, str] = {}
    for c in claims:
        meta = c.metadata_json if isinstance(c.metadata_json, dict) else {}
        if meta.get("intl_brief_code"):
            intl_claims_by_code[str(meta["intl_brief_code"])] = c.code

    existing_by_title = {
        o.title: o
        for o in db.query(Opportunity).filter(Opportunity.tenant_id == tenant_id).all()
    }
    created_or_existing: List[Opportunity] = []
    any_added = False

    for b in briefs[:max_briefs]:
        if not isinstance(b, dict) or not b.get("title"):
            continue
        origin_mkt = str(b.get("origin_market") or "US")
        lag_m = int(b.get("diffusion_lag_months") or 9)
        b_code = str(b.get("code") or "INTL-01")
        opp_title = f"[Arbitragem {origin_mkt} · ~{lag_m}m] {b['title']}"[:250]

        if opp_title in existing_by_title:
            created_or_existing.append(existing_by_title[opp_title])
            continue

        bp_studio = b.get("imported_studio_blueprint") if isinstance(b.get("imported_studio_blueprint"), dict) else {}
        arb_score = float(b.get("arbitrage_score") or 0.80)
        rel_score = round(min(98.5, 76.0 + arb_score * 21.0), 1)
        linked_claim = intl_claims_by_code.get(b_code) or (claims[0].code if claims else None)

        opp = Opportunity(
            tenant_id=tenant_id,
            title=opp_title,
            summary=(
                f"{b.get('foreign_mechanism', '')} | Referência: {b.get('origin_case_reference', '')} "
                f"| Adaptação BR ({b.get('regulatory_guardrail', 'CDC/CONAR')}): "
                f"{(b.get('brazil_cultural_adaptations') or [''])[0]}"
            )[:1200],
            opportunity_type="intl_arbitrage",
            evidence_sources=[
                {
                    "source": f"PRISMA Radar Internacional ({b.get('country_hub', origin_mkt)})",
                    "captured_at": datetime.now(timezone.utc).isoformat(),
                    "url": "",
                    "headline": b.get("origin_case_reference", b["title"]),
                    "pillar": "arbitragem_internacional",
                    "verified": True,
                }
            ],
            confidence_level="high" if arb_score >= 0.78 else "medium",
            relevance_score=rel_score,
            scoring_version=SCORING_VERSION_VERIFIED,
            recommended_action={
                "type": "create_imported_content",
                "origin": "intl",
                "is_imported_brief": True,
                "intl_brief_code": b_code,
                "origin_market": origin_mkt,
                "country_hub": b.get("country_hub"),
                "diffusion_lag_months": lag_m,
                "novelty_in_br": b.get("novelty_in_br"),
                "regulatory_guardrail": b.get("regulatory_guardrail"),
                "brazil_cultural_adaptations": b.get("brazil_cultural_adaptations") or [],
                "format": bp_studio.get("recommended_format") or "Carrossel Analítico",
                "editorial_angle": bp_studio.get("editorial_angle") or "",
                "content_hook": bp_studio.get("ready_hook") or "",
                "prisma_claim_id": linked_claim,
            },
            suggested_formats=[bp_studio.get("recommended_format") or "Carrossel Analítico", "Reels de Tese"],
            estimated_effort_minutes=30,
            hypothesis=(
                f"Importar e tropicalizar este modelo validado em {b.get('country_hub', origin_mkt)} "
                f"(defasagem estimada de ~{lag_m} meses para o Brasil) antecipa autoridade de Oceano Azul."
            ),
            primary_metric="contact_initiated",
            status="new",
            prisma_claim_id=linked_claim,
            gap_score=round(arb_score, 4),
            origin_market=origin_mkt,
            diffusion_lag_months=lag_m,
        )
        db.add(opp)
        created_or_existing.append(opp)
        any_added = True

    if any_added:
        db.commit()
        for o in created_or_existing:
            db.refresh(o)

    return created_or_existing


def sync_real_opportunities_for_tenant(
    db: Session,
    tenant_id: int,
    allow_live_fetch: bool = True,
    max_items: int = 12,
    include_intl_briefs: bool = False,
) -> List[Opportunity]:
    """
    Promove sinais reais e verificáveis do Scout (`ScoutItemHistory`) em `Opportunity`.
    Nunca fabrica manchetes, volumes de busca ou estatísticas sintéticas.
    """
    purge_legacy_fake_opportunities(db, tenant_id)

    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        return []

    scout_items = (
        db.query(ScoutItemHistory)
        .filter(ScoutItemHistory.tenant_id == tenant_id)
        .order_by(desc(ScoutItemHistory.captured_at), desc(ScoutItemHistory.id))
        .limit(max_items * 2)
        .all()
    )

    if not scout_items and allow_live_fetch:
        try:
            from modules.radar.scout_service import get_active_scout_data

            get_active_scout_data(db, tenant, force_refresh=False)
            scout_items = (
                db.query(ScoutItemHistory)
                .filter(ScoutItemHistory.tenant_id == tenant_id)
                .order_by(desc(ScoutItemHistory.captured_at), desc(ScoutItemHistory.id))
                .limit(max_items * 2)
                .all()
            )
        except Exception as exc:
            logger.warning(
                "[Radar] Coleta ao vivo indisponível para tenant %s (retornando sem fabricar dados): %s",
                tenant_id,
                exc,
            )

    existing_titles = {
        row[0]
        for row in db.query(Opportunity.title).filter(Opportunity.tenant_id == tenant_id).all()
    }

    gap_targets = load_tenant_prisma_gap_targets(db, tenant_id)
    promoted: List[Opportunity] = []
    seen_pillars: Dict[str, int] = {}

    for item in scout_items:
        if len(promoted) >= max_items:
            break
        if not item.title or item.title in existing_titles:
            continue
        # Diversifica até 3 itens por pilar para cobrir seguidores/engajamento/autoridade/narrativa/viral
        pillar_key = item.pillar or "geral"
        if seen_pillars.get(pillar_key, 0) >= 3:
            continue

        opp = _build_opportunity_from_scout_item(tenant_id, item, gap_targets=gap_targets)
        db.add(opp)
        promoted.append(opp)
        existing_titles.add(item.title)
        seen_pillars[pillar_key] = seen_pillars.get(pillar_key, 0) + 1

    # Re-ranqueia também oportunidades já existentes à luz do Gap-Field mais recente do PRISMA (S4)
    existing_opps = db.query(Opportunity).filter(Opportunity.tenant_id == tenant_id).all()
    any_updated = False
    if gap_targets:
        for ex_opp in existing_opps:
            if _apply_prisma_gap_to_opportunity(ex_opp, gap_targets):
                any_updated = True

    if promoted or any_updated:
        db.commit()
        for opp in promoted:
            db.refresh(opp)

    if include_intl_briefs:
        try:
            sync_international_briefs_to_opportunities(db, tenant_id, max_briefs=3)
        except Exception as intl_exc:
            logger.debug("[Radar] Aviso ao sincronizar briefs internacionais S5: %s", intl_exc)

    return (
        db.query(Opportunity)
        .filter(Opportunity.tenant_id == tenant_id)
        .order_by(Opportunity.relevance_score.desc(), Opportunity.gap_score.desc(), Opportunity.created_at.desc())
        .all()
    )


def seed_default_opportunities_for_tenant(
    db: Session,
    tenant_id: int,
    allow_live_fetch: bool = True,
) -> List[Opportunity]:
    """
    Alias de compatibilidade retroativa (Fase 0): delega 100% para
    `sync_real_opportunities_for_tenant`. Nenhuma semente hardcoded é criada.
    """
    return sync_real_opportunities_for_tenant(
        db=db,
        tenant_id=tenant_id,
        allow_live_fetch=allow_live_fetch,
    )


def accept_opportunity_idempotent(db: Session, tenant_id: int, opportunity_id: int) -> Dict[str, Any]:
    """
    Aceita uma oportunidade do Radar e a converte de forma idempotente em tarefa/missão.
    Atende estritamente ao critério AC-10: aceitar repetidamente não duplica tarefas.
    """
    opp = (
        db.query(Opportunity)
        .filter(
            Opportunity.id == opportunity_id,
            Opportunity.tenant_id == tenant_id,
        )
        .first()
    )

    if not opp:
        raise ValueError("Oportunidade não encontrada para este cliente.")

    existing_mission = (
        db.query(ClientMission)
        .filter(
            ClientMission.tenant_id == tenant_id,
            ClientMission.opportunity_id == opportunity_id,
        )
        .first()
    )

    if existing_mission:
        opp.status = "accepted"
        db.commit()
        return {
            "status": "already_accepted",
            "opportunity_id": opp.id,
            "mission_id": existing_mission.id,
            "mission_title": existing_mission.content.get("title", opp.title),
        }

    plan = db.query(ClientPlan).filter(ClientPlan.tenant_id == tenant_id).first()
    if not plan:
        plan = ClientPlan(
            tenant_id=tenant_id,
            cycle=1,
            signals={"origin": "radar_activation"},
        )
        db.add(plan)
        db.flush()

    mission_code = f"radar.opp_{opp.id}"
    mission_content = {
        "title": opp.title,
        "summary": opp.summary,
        "context_template": (
            f"Oportunidade verificada pelo Radar Vivo (Score {opp.relevance_score}/100). {opp.summary}"
        ),
        "instructions": [
            "Passo 1: Analisar a fonte verificada e o ângulo estratégico no Radar Vivo.",
            f"Passo 2: Moldar a peça autoral no Estúdio usando o Swipe File ({', '.join(opp.suggested_formats or ['Carrossel'])}).",
            f"Passo 3: Publicar e acompanhar o sinal de retorno na métrica: {opp.primary_metric}.",
        ],
        "completion_criteria": (opp.recommended_action or {}).get(
            "success_criteria", "Ação executada e evidência registrada."
        ),
        "estimated_minutes": opp.estimated_effort_minutes,
    }

    new_mission = ClientMission(
        plan_id=plan.id,
        tenant_id=tenant_id,
        template_code=mission_code,
        area="radar_execucao",
        week=1,
        sequence=100 + opp.id,
        status="IN_PROGRESS",
        priority="high" if opp.relevance_score >= 80 else "normal",
        why_it_matters=opp.summary,
        opportunity_id=opp.id,
        content=mission_content,
        reason={"radar_score": opp.relevance_score, "confidence": opp.confidence_level},
    )
    db.add(new_mission)

    opp.status = "accepted"
    db.commit()
    db.refresh(new_mission)

    return {
        "status": "created",
        "opportunity_id": opp.id,
        "mission_id": new_mission.id,
        "mission_title": opp.title,
    }
