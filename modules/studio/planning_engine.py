"""
MARCO ZERO — Motor de Planejamento Estratégico em 4 Horizontes (Fase 2).

Implementa a espinha dorsal científica do Estúdio v3 (`plano_estudio_planejamento_marco_zero.md`):
- Cadeia coerente: Plano Mestre (12m) -> Semestral (6m) -> Trimestral (3m) -> Imediato (1m).
- Gate obrigatório do Estudo PRISMA (`prisma_ready == True`).
- Extração real de CEPs (Jenni Romaniuk), Ativos Distintivos (Byron Sharp) e Argumentos de Schwartz.
- As 10 Regras Inteligentes da Seção 3.3:
  1. Âncora de datas comemorativas relevantes ao nicho + janelas de preparação.
  2. Ciclos de venda parametrizados por modelo de negócio (consultivo, perpétuo, lançamento, recorrência, sazonal).
  3. Fases de campanha (aquecer, educar, provar, abrir carrinho, fechar, reter).
  4. Mix Marca/Ativação dinâmico (60/40, 50/50, 70/30 e 30/70 em abertura de carrinho).
  5. Balanço de funil pelos 5 níveis de consciência de Eugene Schwartz.
  6. Cobertura sistemática de CEPs (Category Entry Points) do PRISMA.
  7. Proporção saudável Hero / Hub / Help (~10% / 30% / 60%).
  8. Respeito estrito à capacidade semanal de produção (`cadence_per_week`).
  9. Controle anti-repetição (títulos 100% únicos, rotação de cartas do Swipe File e limite de formato consecutivo).
  10. Alternância de ciclos de crescimento (ganho de seguidores via Reels, autoridade via Carrossel e conversão).
"""
from __future__ import annotations

from collections import Counter
from datetime import date, timedelta
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from sqlalchemy.orm import Session

from database.models import ClientBriefing, Tenant, User
from database.studio_v3_models import (
    StudioCampaign,
    StudioPlan,
    StudioPlanGoal,
    StudioPlanItem,
)
from modules.billing.access import resolve_access
from modules.prisma_engine.flags import is_prisma_enabled
from modules.studio.calendar_engine import (
    add_months,
    build_commercial_calendar_window,
)
from modules.studio.domain_vocabulary import (
    FORMAT_PLATFORM_SPECS,
    AwarenessStage,
    BusinessModelArchetype,
    CampaignPhase,
    CampaignType,
    CialdiniLever,
    ContentRoleFamily,
    ContentTier,
    MetricSource,
    PlanHorizon,
    PlanItemStatus,
    PlanStatus,
    StudioChannel,
    StudioFormat,
    evaluate_goal_pace,
    resolve_brand_activation_mix,
    resolve_studio_capabilities,
)
from modules.studio.editorial_blueprint import (
    _adapt_text_to_persona_world,
    extract_study_dna_and_gate,
)
from modules.studio.sales_cycles import (
    instantiate_sales_cycle_schedule,
    recommend_sales_cycle_for_business,
)


class PrismaPrerequisiteError(PermissionError):
    """Disparado quando se tenta gerar um plano sem o Estudo PRISMA concluído."""


# =====================================================================
# 1. EXTRAÇÃO ESTRUTURADA DO PRISMA (CEPs, DBAs, MODELO DE NEGÓCIO)
# =====================================================================

WEEKDAYS_BY_CADENCE: Dict[int, List[int]] = {
    1: [2],                    # Qua
    2: [1, 3],                 # Ter, Qui
    3: [1, 3, 5],              # Ter, Qui, Sáb
    4: [0, 1, 3, 5],           # Seg, Ter, Qui, Sáb
    5: [0, 1, 2, 3, 4],        # Seg a Sex
    6: [0, 1, 2, 3, 4, 5],     # Seg a Sáb
    7: [0, 1, 2, 3, 4, 5, 6],  # Seg a Dom
}


def infer_business_model_from_context(
    niche: str,
    business_type: str = "",
    offer: str = "",
    operation_mode: str = "hybrid",
) -> BusinessModelArchetype:
    """Infere o arquétipo de modelo de negócio caso o usuário não o especifique manualmente."""
    combined = f"{niche} {business_type} {offer}".lower()
    op = (operation_mode or "hybrid").lower()

    if any(k in combined for k in ("varejo", "loja", "ecommerce", "e-commerce", "moda", "gastronom", "restaurante", "confeitaria", "presente")):
        return BusinessModelArchetype.SEASONAL_RETAIL
    if any(k in combined for k in ("saas", "assinatura", "recorren", "clube", "comunidade paga", "mensalidade")):
        return BusinessModelArchetype.RECURRING_SAAS_CLUB
    if op == "launch" or any(k in combined for k in ("lançamento", "lancamento", "imersão", "turma fechada")):
        return BusinessModelArchetype.LAUNCH_INFOPRODUCT
    if any(k in combined for k in ("infoprodut", "curso online", "treinamento digital", "perpétuo", "perpetuo", "ebook")):
        return BusinessModelArchetype.PERPETUAL_INFOPRODUCT
    if any(k in combined for k in ("medicin", "médic", "medic", "advocac", "jurídic", "juridic", "patrimôn", "patrimon", "alto ticket", "mentoria individual")):
        return BusinessModelArchetype.HIGH_TICKET_AUTHORITY
    if any(k in combined for k in ("b2b", "consultoria", "agência", "agencia", "corporativ", "empresarial", "gestão", "gestao")):
        return BusinessModelArchetype.CONSULTATIVE_B2B
    if any(k in combined for k in ("clínica", "clinica", "estética", "estetica", "local", "presencial", "arquitet")):
        return BusinessModelArchetype.LOCAL_SERVICE

    return BusinessModelArchetype.CONSULTATIVE_B2B


def extract_ceps_from_prisma(study_result: Dict[str, Any], dna: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Extrai os Category Entry Points (Jenni Romaniuk / Ehrenberg-Bass) do Estudo PRISMA.
    Combina `market.category_entry_points` (ponderados por `frequência × intensidade × gap_score`),
    `fase_s.category_entry_points`, gatilhos situacionais de `fase_i.segments` e outcomes ODI,
    garantindo ao menos 6 CEPs reais, específicos, ordenados por peso e não duplicados.
    """
    market_v2 = study_result.get("market") if isinstance(study_result.get("market"), dict) else {}
    fase_s = study_result.get("fase_s") or {}
    fase_i = study_result.get("fase_i") or {}
    niche = dna.get("niche") or "seu mercado"
    pain = dna.get("persona_pain") or f"falta de previsibilidade em {niche}"
    desire = dna.get("persona_desire") or f"resultado consistente em {niche}"
    bottleneck = dna.get("market_bottleneck") or "soluções genéricas que não entregam resultado"
    enemy = dna.get("common_enemy") or "improviso operacional"

    ceps: List[Dict[str, Any]] = []
    seen_keys: Set[str] = set()

    def _add_cep(
        cep_label: str,
        trigger: str,
        mental_goal: str,
        *,
        weight: float = 0.68,
        gap_score: float = 0.55,
        white_space_code: Optional[str] = None,
    ) -> None:
        clean_label = " ".join(str(cep_label or "").split()).strip()
        if not clean_label or len(clean_label) < 8:
            return
        norm_key = clean_label.lower()[:65]
        if norm_key in seen_keys:
            return
        seen_keys.add(norm_key)
        ceps.append({
            "code": f"CEP-{len(ceps) + 1:02d}",
            "cep": clean_label[:260],
            "trigger": (" ".join(str(trigger or clean_label).split()).strip())[:260],
            "mental_availability": (" ".join(str(mental_goal or f"Lembrar de {dna.get('brand_name', 'nossa marca')}").split()).strip())[:240],
            "weight": round(float(weight), 3),
            "gap_score": round(float(gap_score), 3),
            "white_space_code": white_space_code,
        })

    # 1. CEPs ponderados do Market Intel S4 + Fase S do PRISMA
    combined_raw_ceps = list(market_v2.get("category_entry_points") or []) + list(fase_s.get("category_entry_points") or [])
    for raw_cep in combined_raw_ceps:
        if isinstance(raw_cep, dict):
            _add_cep(
                raw_cep.get("cep") or raw_cep.get("trigger") or "",
                raw_cep.get("trigger") or raw_cep.get("cep") or "",
                raw_cep.get("mental_availability") or "",
                weight=float(raw_cep.get("weight") or 0.78),
                gap_score=float(raw_cep.get("gap_score") or 0.65),
                white_space_code=raw_cep.get("white_space_code"),
            )
        elif isinstance(raw_cep, str):
            _add_cep(raw_cep, raw_cep, "", weight=0.72, gap_score=0.60)

    # 2. Eventos-gatilho situacionais da Fase I (Jobs to Be Done)
    for seg in fase_i.get("segments") or []:
        if isinstance(seg, dict) and seg.get("trigger_event"):
            seg_p = float(seg.get("priority_index") or 0.68)
            _add_cep(
                f"Quando ocorre: {seg.get('trigger_event')}",
                seg.get("anxieties") or seg.get("trigger_event"),
                seg.get("job_functional") or "",
                weight=min(0.92, max(0.55, seg_p)),
                gap_score=round(min(0.90, max(0.50, seg_p * 0.9)), 3),
            )

    # 3. Outcomes mal atendidos (ODI)
    for odi in fase_i.get("odi_outcomes") or []:
        if isinstance(odi, dict) and odi.get("outcome"):
            opp_sc = float(odi.get("opportunity_score") or 12.0)
            odi_w = min(0.94, max(0.58, opp_sc / 18.0))
            _add_cep(
                f"Ao buscar: {odi.get('outcome')}",
                pain,
                f"Associar {dna.get('unique_mechanism', 'nosso método')} ao resultado",
                weight=odi_w,
                gap_score=round(odi_w * 0.88, 3),
            )

    # 4. Complemento determinístico ancorado nos 4 pilares reais do cliente caso o estudo tenha < 6 CEPs
    contextual_fallbacks = [
        (f"Quando percebe o sintoma de {pain}", pain, "Diagnóstico preciso da causa-raiz"),
        (f"Depois de se frustrar com {enemy}", bottleneck, "Alternativa estruturada e comprovada"),
        (f"No momento de planejar como alcançar {desire}", desire, f"Método {dna.get('unique_mechanism', 'autoral')}"),
        (f"Quando compara opções em {niche} sem saber qual critério usar", bottleneck, "Critérios claros de decisão segura"),
        ("Ao enfrentar urgência de resultado sem tempo para tentativa e erro", pain, "Caminho validado passo a passo"),
        (f"Quando precisa justificar o investimento na solução certa em {niche}", dna.get("persona_objection") or bottleneck, "Segurança e retorno demonstrável"),
    ]
    for c_label, c_trig, c_goal in contextual_fallbacks:
        if len(ceps) >= 6:
            break
        _add_cep(c_label, c_trig, c_goal, weight=0.55, gap_score=0.45)

    ceps.sort(key=lambda c: float(c.get("weight") or 0.5), reverse=True)
    top_ceps = ceps[:10]
    for idx_c, item_c in enumerate(top_ceps, start=1):
        item_c["code"] = f"CEP-{idx_c:02d}"
    return top_ceps


def extract_distinctive_brand_assets(
    study_result: Dict[str, Any],
    briefing: Optional[ClientBriefing],
    dna: Dict[str, Any],
) -> Dict[str, Any]:
    """Audita e congela os Ativos Distintivos de Marca (Byron Sharp / Romaniuk) para consistência das peças."""
    fase_m = study_result.get("fase_m") or {}
    raw_dba = fase_m.get("distinctive_brand_assets") or {}
    colors = (briefing.brand_colors if briefing and isinstance(briefing.brand_colors, list) else []) or ["#261810", "#C7A96F", "#FAF8F4"]
    typo = (briefing.brand_typography if briefing and isinstance(briefing.brand_typography, dict) else {}) or {"primary": "Editorial Serif", "secondary": "Sans"}

    return {
        "brand_name": dna.get("brand_name"),
        "signature_mechanism": dna.get("unique_mechanism"),
        "positioning_thesis": dna.get("positioning_thesis"),
        "voice_tone": dna.get("voice_tone"),
        "cta_keyword": dna.get("cta_keyword"),
        "palette": colors,
        "typography": typo,
        "verbal_markers": raw_dba.get("verbal_markers") if isinstance(raw_dba, dict) else [],
    }


def extract_prisma_planning_inputs(
    db: Session,
    tenant: Tenant,
    current_user: User,
) -> Dict[str, Any]:
    """Carrega e valida todos os insumos do Estudo PRISMA necessários para o Motor de Planejamento."""
    gate_and_dna = extract_study_dna_and_gate(db, tenant, current_user)
    prisma_active = is_prisma_enabled()
    if not gate_and_dna.get("prisma_ready"):
        msg = (
            (gate_and_dna.get("prerequisites") or {}).get("missing_message")
            or (
                "Preencha os Dados do Negócio em 'Meu Negócio' antes de gerar o planejamento estratégico."
                if not prisma_active
                else "O Estudo PRISMA precisa estar concluído antes de gerar o planejamento estratégico."
            )
        )
        raise PrismaPrerequisiteError(msg)

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    dna = dict(gate_and_dna["dna"])
    if prisma_active:
        from modules.prisma_engine.claims import serialize_claims_for_study
        from modules.prisma_engine.dossier_store import get_dossier_view, get_latest_dossier

        latest_study = get_latest_dossier(db, tenant.id, only_completed=True)
        study_result = get_dossier_view(latest_study, version="v2") if latest_study else {}
        if latest_study:
            dna["_active_claims"] = serialize_claims_for_study(db, latest_study.id)
    else:
        latest_study = None
        study_result = {}
    b_summary = study_result.get("briefing_summary") or {}

    billing_subject = current_user
    if tenant.owner_id and tenant.owner_id != current_user.id:
        owner_user = db.query(User).filter(User.id == tenant.owner_id).first()
        if owner_user:
            billing_subject = owner_user
    access_ctx = resolve_access(db, billing_subject)
    tier_caps = resolve_studio_capabilities(access_ctx.tier, is_staff=access_ctx.is_staff)

    ceps = extract_ceps_from_prisma(study_result, dna)
    dbas = extract_distinctive_brand_assets(study_result, briefing, dna)

    return {
        "persona_study_id": latest_study.id if latest_study else None,
        "study_result": study_result,
        "briefing_summary": b_summary,
        "dna": dna,
        "ceps": ceps,
        "distinctive_assets": dbas,
        "tier_capabilities": tier_caps,
    }


# =====================================================================
# 2. ORQUESTRADOR DE METAS E CAMPANHAS POR HORIZONTE
# =====================================================================

def _build_goals_for_horizon(
    *,
    plan: StudioPlan,
    horizon: PlanHorizon,
    business_model: BusinessModelArchetype,
    cep_count: int,
    target_followers_12m: int,
    target_leads_12m: int,
    target_revenue_brl_12m: float,
) -> List[StudioPlanGoal]:
    """
    Cria metas quantitativas separadas em Marca (longo prazo) e Ativação (curto prazo)
    escalonadas proporcionalmente ao horizonte (`12m = 1.0`, `6m = 0.5`, `3m = 0.25`, `1m = 0.085`).
    """
    scale_map = {
        PlanHorizon.HORIZON_12M: 1.0,
        PlanHorizon.HORIZON_6M: 0.50,
        PlanHorizon.HORIZON_3M: 0.25,
        PlanHorizon.HORIZON_1M: 1.0 / 12.0,
    }
    factor = scale_map[horizon]

    followers_goal = max(50, round(target_followers_12m * factor))
    reach_goal = max(1500, followers_goal * 18)
    cep_target_pct = 100.0 if horizon in {PlanHorizon.HORIZON_12M, PlanHorizon.HORIZON_6M, PlanHorizon.HORIZON_3M} else round(min(100.0, (12 / max(1, cep_count)) * 100.0), 1)

    leads_goal = max(5, round(target_leads_12m * factor))
    rev_goal = round(max(1000.0, target_revenue_brl_12m * factor), 2)

    is_consultative = business_model in {
        BusinessModelArchetype.CONSULTATIVE_B2B,
        BusinessModelArchetype.HIGH_TICKET_AUTHORITY,
        BusinessModelArchetype.LOCAL_SERVICE,
    }
    mid_metric_code = "scheduled_meetings" if is_consultative else "link_clicks"
    mid_metric_label = "Reuniões / Diagnósticos Agendados" if is_consultative else "Cliques Qualificados na Oferta"
    mid_metric_target = max(3, round(leads_goal * 0.35)) if is_consultative else max(30, leads_goal * 4)
    mid_source = MetricSource.MANUAL_SELF_REPORTED.value if is_consultative else MetricSource.FIRST_PARTY_LINKPAGE.value

    specs = [
        # Família Marca (Binet & Field / Byron Sharp / Romaniuk)
        ("reach", "brand", "Contas Alcançadas no Período", float(reach_goal), "count", MetricSource.META_GRAPH_API.value),
        ("net_new_followers", "brand", "Novos Seguidores Qualificados", float(followers_goal), "count", MetricSource.META_GRAPH_API.value),
        ("cep_coverage_pct", "brand", "Cobertura de Gatilhos de Entrada (CEPs)", float(cep_target_pct), "percent", MetricSource.INTERNAL_PLAN_AUDIT.value),
        # Família Ativação (Resposta Direta)
        ("qualified_leads", "activation", "Leads / Interessados Qualificados", float(leads_goal), "count", MetricSource.FIRST_PARTY_LINKPAGE.value),
        (mid_metric_code, "activation", mid_metric_label, float(mid_metric_target), "count", mid_source),
        ("closed_sales_brl", "activation", "Receita Atribuída ao Plano (R$)", float(rev_goal), "BRL", MetricSource.MANUAL_SELF_REPORTED.value),
    ]

    goals: List[StudioPlanGoal] = []
    for code, fam, label, target_val, unit, src in specs:
        goals.append(
            StudioPlanGoal(
                plan_id=plan.id,
                tenant_id=plan.tenant_id,
                metric_code=code,
                family=fam,
                label=label,
                baseline_value=0.0,
                target_value=target_val,
                current_value=0.0,
                unit=unit,
                pace_status="on_track",
                deadline=plan.end_date,
                primary_source=src,
            )
        )
    return goals


def _plan_campaigns_for_window(
    db: Session,
    *,
    plan: StudioPlan,
    niche: str,
    business_model: BusinessModelArchetype,
    operation_mode: str,
    product_name: str,
    offer_promise: str,
    price_brl: Optional[float],
    muted_slugs: Sequence[str],
    market_intel: Optional[Dict[str, Any]] = None,
) -> Tuple[List[StudioCampaign], Dict[str, Any]]:
    """
    Regra #1, #2, #3 e #10:
    Cruza o Calendário Comercial filtrado pelo nicho com os Ciclos de Venda e os Sprints de Crescimento
    (seguidores -> autoridade -> conversão), gerando campanhas sem sobreposição caótica.
    """
    span_days = (plan.end_date - plan.start_date).days + 1
    approx_months = max(1, round(span_days / 30.0))

    cal_window = build_commercial_calendar_window(
        db,
        niche=niche,
        start_date=plan.start_date,
        months=approx_months,
        end_date=plan.end_date,
        tenant_id=plan.tenant_id,
        muted_slugs=muted_slugs,
    )

    default_cycle = recommend_sales_cycle_for_business(business_model)["code"]
    op_mode = (operation_mode or "hybrid").lower()

    # 1. Seleciona eventos-âncora de alto peso comercial dentro da janela (espaçados em >= 32 dias)
    high_impact_events = [
        ev for ev in cal_window["events"]
        if int(ev.get("commercial_weight", 3)) >= 4 or ev.get("is_custom")
    ]
    high_impact_events.sort(key=lambda e: (-int(e.get("is_custom", False)), -int(e["commercial_weight"]), e["event_date"]))

    chosen_anchors: List[Dict[str, Any]] = []
    for ev in high_impact_events:
        ev_dt = date.fromisoformat(ev["event_date"])
        if all(abs((ev_dt - date.fromisoformat(other["event_date"])).days) >= 35 for other in chosen_anchors):
            chosen_anchors.append(ev)
    chosen_anchors.sort(key=lambda e: e["event_date"])

    campaigns: List[StudioCampaign] = []
    occupied_ranges: List[Tuple[date, date]] = []

    for ev in chosen_anchors:
        ev_dt = date.fromisoformat(ev["event_date"])
        if business_model == BusinessModelArchetype.SEASONAL_RETAIL or ev["recommended_sales_cycle"] == "sazonal":
            cyc_code = "sazonal"
            anchor_mode = "event_end"
        elif op_mode in {"launch", "hybrid"} and ev["commercial_weight"] >= 5:
            cyc_code = "lancamento_classico" if span_days >= 45 else "lancamento_semente"
            anchor_mode = "open_cart"
        else:
            cyc_code = ev.get("recommended_sales_cycle") or default_cycle
            anchor_mode = "open_cart"

        sched = instantiate_sales_cycle_schedule(
            cyc_code,
            anchor_date=ev_dt,
            anchor_mode=anchor_mode,
            market_intel=market_intel,
        )
        c_start = max(plan.start_date, date.fromisoformat(sched["start_date"]))
        c_end = min(plan.end_date, date.fromisoformat(sched["end_date"]))
        if c_end < c_start:
            continue

        # Evita colisão com campanha já alocada
        if any(not (c_end < occ_s or c_start > occ_e) for occ_s, occ_e in occupied_ranges):
            continue

        has_peak = any(p["phase"] in {CampaignPhase.OPEN_CART.value, CampaignPhase.CLOSE_CART.value} for p in sched["phases_schedule"])
        camp = StudioCampaign(
            plan_id=plan.id,
            tenant_id=plan.tenant_id,
            calendar_event_id=ev.get("event_id"),
            name=f"{ev['title']} · {product_name}",
            campaign_type=ev.get("recommended_campaign_type") or sched["recommended_campaign_type"],
            sales_cycle_code=cyc_code,
            product_name=product_name,
            offer_promise=offer_promise,
            price_brl=price_brl,
            start_date=c_start,
            end_date=c_end,
            anchor_date=ev_dt,
            phases_schedule=sched["phases_schedule"],
            brand_mix_override_pct=30 if has_peak and cyc_code in {"lancamento_classico", "lancamento_semente", "sazonal"} else None,
            status="planned",
        )
        campaigns.append(camp)
        occupied_ranges.append((c_start, c_end))

    # 2. Preenche janelas livres >= 21 dias alternando Sprints de Crescimento (Regra #10) e Ciclo Base do Negócio
    growth_rotation = [
        ("perpetuo" if op_mode == "perpetual" else default_cycle, CampaignType.PERPETUAL.value, f"Motor Contínuo · {product_name}"),
        ("perpetuo", CampaignType.FOLLOWER_SPRINT.value, f"Sprint de Alcance & Novos Seguidores · {product_name}"),
        ("consultivo", CampaignType.AUTHORITY_SPRINT.value, f"Sprint de Autoridade & Provas Reais · {product_name}"),
    ]
    rot_idx = 0
    cursor = plan.start_date
    occupied_ranges.sort(key=lambda r: r[0])

    gaps: List[Tuple[date, date]] = []
    for occ_s, occ_e in occupied_ranges:
        if (occ_s - cursor).days >= 14:
            gaps.append((cursor, occ_s - timedelta(days=1)))
        cursor = max(cursor, occ_e + timedelta(days=1))
    if (plan.end_date - cursor).days >= 13:
        gaps.append((cursor, plan.end_date))

    # Se a janela for curta (ex.: 1 mês sem grande feriado) e não houver nenhuma campanha ainda, cria 1 ciclo completo para o período
    if not campaigns and not gaps:
        gaps.append((plan.start_date, plan.end_date))

    for gap_s, gap_e in gaps:
        sub_cursor = gap_s
        while (gap_e - sub_cursor).days >= 13:
            cyc_code, c_type, title_label = growth_rotation[rot_idx % len(growth_rotation)]
            if op_mode == "launch" and rot_idx == 0:
                cyc_code = "lancamento_semente"
                c_type = CampaignType.LAUNCH_SEED.value
                title_label = f"Lançamento Semente · {product_name}"

            sched = instantiate_sales_cycle_schedule(
                cyc_code,
                anchor_date=sub_cursor,
                anchor_mode="start",
                market_intel=market_intel,
            )
            c_end = min(gap_e, date.fromisoformat(sched["end_date"]))
            camp = StudioCampaign(
                plan_id=plan.id,
                tenant_id=plan.tenant_id,
                calendar_event_id=None,
                name=title_label,
                campaign_type=c_type,
                sales_cycle_code=cyc_code,
                product_name=product_name,
                offer_promise=offer_promise,
                price_brl=price_brl,
                start_date=sub_cursor,
                end_date=c_end,
                anchor_date=sub_cursor,
                phases_schedule=sched["phases_schedule"],
                brand_mix_override_pct=None,
                status="planned",
            )
            campaigns.append(camp)
            rot_idx += 1
            sub_cursor = c_end + timedelta(days=1)

    campaigns.sort(key=lambda c: c.start_date)
    return campaigns, cal_window


# =====================================================================
# 3. CONSTRUTOR DE PAUTAS DO CALENDÁRIO IMEDIATO (SWIPE FILE + 10 REGRAS)
# =====================================================================

def _normalize_format_slug(raw_fmt: str) -> StudioFormat:
    low = (raw_fmt or "").strip().lower()
    if "carrossel" in low or "carousel" in low or "slide" in low:
        return StudioFormat.CARROSSEL
    if "story" in low or "stories" in low:
        return StudioFormat.STORIES
    if "anúncio" in low or "anuncio" in low or "ad" in low or "tráfego" in low:
        return StudioFormat.ANUNCIO_META
    if "carta" in low or "vsl" in low or "página" in low:
        return StudioFormat.CARTA_VENDAS
    if "estático" in low or "estatico" in low or "post" in low or "frase" in low:
        return StudioFormat.POST_ESTATICO
    return StudioFormat.REELS


def _build_swipe_candidate_pool(
    dna: Dict[str, Any],
    max_letters: Optional[int],
) -> List[Dict[str, Any]]:
    """
    Carrega as cartas ranqueadas do Swipe File respeitando o limite do plano (`pro = 20`, `studio/partner = todas`)
    e extrai pautas reais do Módulo 3 adaptadas ao universo da Persona do cliente.
    """
    from modules.prisma_engine.swipe_selector import select_swipe

    highlights = select_swipe(dna, limit=80)
    if max_letters is not None:
        highlights = highlights[:max_letters]

    pool: List[Dict[str, Any]] = []
    for letter in highlights:
        m3 = letter.get("module_3_deliverables") or {}
        topics = (m3.get("topic_bank_24") or {}).get("items") or []
        hooks = (m3.get("five_hooks") or {}).get("items") or []
        letter_db_id = letter.get("db_id")
        letter_label = letter.get("title") or "Swipe File"
        why_selected = letter.get("why_selected") or ""

        for idx, tp in enumerate(topics):
            raw_t = (tp.get("title") or "").strip()
            if not raw_t:
                continue
            adapted_t = _adapt_text_to_persona_world(raw_t, dna)
            cat_raw = (tp.get("category") or "Autoridade").strip()
            is_comm = idx >= 18 or any(
                w in cat_raw.lower() for w in ("comerc", "ofert", "convers", "venda", "fechamento")
            )
            pool.append({
                "swipe_db_id": letter_db_id,
                "swipe_label": letter_label,
                "why_swipe_selected": why_selected,
                "title": adapted_t,
                "pillar": _adapt_text_to_persona_world(cat_raw, dna)[:140] or "Autoridade Estratégica",
                "preferred_format": _normalize_format_slug(tp.get("suggested_format") or "Carrossel"),
                "family_hint": ContentRoleFamily.ACTIVATION if is_comm else ContentRoleFamily.BRAND,
            })

        for idx, hk in enumerate(hooks):
            raw_h = (hk.get("hook") or "").strip()
            if not raw_h:
                continue
            adapted_h = _adapt_text_to_persona_world(raw_h, dna)
            pool.append({
                "swipe_db_id": letter_db_id,
                "why_swipe_selected": why_selected,
                "swipe_label": letter_label,
                "title": adapted_h,
                "pillar": _adapt_text_to_persona_world(hk.get("angle") or "Gancho de Atenção", dna)[:140],
                "preferred_format": StudioFormat.REELS if idx % 2 == 0 else StudioFormat.POST_ESTATICO,
                "family_hint": ContentRoleFamily.BRAND if idx < 3 else ContentRoleFamily.ACTIVATION,
            })

    return pool


def _active_campaign_and_phase(
    slot_date: date,
    campaigns: Sequence[StudioCampaign],
) -> Tuple[Optional[StudioCampaign], str, Optional[int]]:
    """Localiza a campanha e a fase exata vigentes em `slot_date`."""
    for camp in campaigns:
        if camp.start_date <= slot_date <= camp.end_date:
            for ph in camp.phases_schedule or []:
                ps = date.fromisoformat(ph["start_date"])
                pe = date.fromisoformat(ph["end_date"])
                if ps <= slot_date <= pe:
                    return camp, ph["phase"], ph.get("brand_pct")
            return camp, CampaignPhase.WARMUP.value, camp.brand_mix_override_pct
    return None, CampaignPhase.WARMUP.value, None


def _choose_format_with_guard(
    *,
    role_family: ContentRoleFamily,
    phase: str,
    content_tier: ContentTier,
    campaign_type: Optional[str],
    preferred: StudioFormat,
    recent_formats: Sequence[StudioFormat],
    slot_idx: int,
) -> StudioFormat:
    """
    Seleciona o formato alinhado aos sinais do Instagram (Mosseri) e aplica a Regra #9:
    NUNCA permite mais de 2 peças consecutivas com o mesmo formato.
    """
    if role_family == ContentRoleFamily.BRAND:
        if campaign_type == CampaignType.FOLLOWER_SPRINT.value:
            candidates = [StudioFormat.REELS, StudioFormat.CARROSSEL, StudioFormat.POST_ESTATICO]
        elif campaign_type == CampaignType.AUTHORITY_SPRINT.value:
            candidates = [StudioFormat.CARROSSEL, StudioFormat.REELS, StudioFormat.POST_ESTATICO]
        else:
            candidates = [preferred, StudioFormat.REELS, StudioFormat.CARROSSEL, StudioFormat.POST_ESTATICO]
    else:
        if content_tier == ContentTier.HERO and phase in {CampaignPhase.OPEN_CART.value, CampaignPhase.CLOSE_CART.value}:
            candidates = [StudioFormat.CARTA_VENDAS, StudioFormat.ANUNCIO_META, StudioFormat.STORIES, StudioFormat.REELS]
        elif phase in {CampaignPhase.OPEN_CART.value, CampaignPhase.CLOSE_CART.value}:
            candidates = [StudioFormat.STORIES, StudioFormat.ANUNCIO_META, StudioFormat.CARROSSEL, StudioFormat.REELS]
        else:
            candidates = [StudioFormat.STORIES, StudioFormat.CARROSSEL, StudioFormat.ANUNCIO_META, StudioFormat.REELS]

    # Rotaciona levemente pelo índice para variedade orgânica dentro da semana
    ordered = candidates[slot_idx % len(candidates):] + candidates[:slot_idx % len(candidates)]
    if preferred in candidates and slot_idx % 2 == 0:
        ordered = [preferred] + [c for c in ordered if c != preferred]

    forbidden: Optional[StudioFormat] = None
    if len(recent_formats) >= 2 and recent_formats[-1] == recent_formats[-2]:
        forbidden = recent_formats[-1]

    for cand in ordered:
        if cand != forbidden:
            return cand

    for fallback in StudioFormat:
        if fallback != forbidden:
            return fallback
    return StudioFormat.REELS


def _choose_awareness_stage(
    role_family: ContentRoleFamily,
    phase: str,
    brand_slot_idx: int,
    activation_slot_idx: int,
    copy_profile: Optional[Dict[str, Any]] = None,
) -> AwarenessStage:
    """
    Regra #5 (evoluída em S3 — corrige B9):
    Deriva os níveis de consciência de Eugene Schwartz da distribuição empírica medida na Persona ML
    (`copy_profile.awareness`), usando a rotação fixa histórica apenas como fallback quando não há `copy_profile`.
    """
    from modules.prisma_engine.flags import is_prisma_flag_enabled

    stage_by_key = {
        "unaware": AwarenessStage.UNAWARE,
        "problem_aware": AwarenessStage.PROBLEM_AWARE,
        "solution_aware": AwarenessStage.SOLUTION_AWARE,
        "product_aware": AwarenessStage.PRODUCT_AWARE,
        "most_aware": AwarenessStage.MOST_AWARE,
    }

    if is_prisma_flag_enabled("PRISMA_V3_STUDIO") and isinstance(copy_profile, dict):
        aw_block = copy_profile.get("awareness") if isinstance(copy_profile.get("awareness"), dict) else {}
        dist = aw_block.get("distribution") if isinstance(aw_block.get("distribution"), dict) else {}

        if dist:
            if role_family == ContentRoleFamily.BRAND:
                # Constrói ciclo ponderado proporcional à concentração real de Topo/Meio da persona
                brand_keys = ("unaware", "problem_aware", "solution_aware")
                weighted_brand: List[AwarenessStage] = []
                ordered_b = sorted(brand_keys, key=lambda k: float(dist.get(k) or 0.0), reverse=True)
                for rank_i, k in enumerate(ordered_b):
                    repeats = 2 if rank_i == 0 else 1
                    weighted_brand.extend([stage_by_key[k]] * repeats)
                if weighted_brand:
                    return weighted_brand[brand_slot_idx % len(weighted_brand)]
            else:
                if phase in {CampaignPhase.OPEN_CART.value, CampaignPhase.CLOSE_CART.value}:
                    peak_keys = ("most_aware", "product_aware")
                    ordered_p = sorted(peak_keys, key=lambda k: float(dist.get(k) or 0.0), reverse=True)
                    weighted_peak = [stage_by_key[ordered_p[0]], stage_by_key[ordered_p[0]], stage_by_key[ordered_p[-1]]]
                    return weighted_peak[activation_slot_idx % len(weighted_peak)]

                act_keys = ("solution_aware", "product_aware", "most_aware")
                ordered_a = sorted(act_keys, key=lambda k: float(dist.get(k) or 0.0), reverse=True)
                weighted_act: List[AwarenessStage] = []
                for rank_i, k in enumerate(ordered_a):
                    repeats = 2 if rank_i == 0 else 1
                    weighted_act.extend([stage_by_key[k]] * repeats)
                if weighted_act:
                    return weighted_act[activation_slot_idx % len(weighted_act)]

    # Fallback legado (quando não há `copy_profile` medido)
    if role_family == ContentRoleFamily.BRAND:
        brand_cycle = [
            AwarenessStage.UNAWARE,
            AwarenessStage.PROBLEM_AWARE,
            AwarenessStage.SOLUTION_AWARE,
            AwarenessStage.PROBLEM_AWARE,
        ]
        return brand_cycle[brand_slot_idx % len(brand_cycle)]

    if phase in {CampaignPhase.OPEN_CART.value, CampaignPhase.CLOSE_CART.value}:
        peak_cycle = [
            AwarenessStage.MOST_AWARE,
            AwarenessStage.PRODUCT_AWARE,
            AwarenessStage.MOST_AWARE,
        ]
        return peak_cycle[activation_slot_idx % len(peak_cycle)]

    act_cycle = [
        AwarenessStage.SOLUTION_AWARE,
        AwarenessStage.PRODUCT_AWARE,
        AwarenessStage.MOST_AWARE,
    ]
    return act_cycle[activation_slot_idx % len(act_cycle)]


def _choose_cialdini_lever(
    role_family: ContentRoleFamily,
    phase: str,
    slot_idx: int,
) -> CialdiniLever:
    if phase in {CampaignPhase.OPEN_CART.value, CampaignPhase.CLOSE_CART.value}:
        levers = [CialdiniLever.SCARCITY, CialdiniLever.SOCIAL_PROOF, CialdiniLever.COMMITMENT, CialdiniLever.AUTHORITY]
    elif role_family == ContentRoleFamily.BRAND:
        levers = [CialdiniLever.AUTHORITY, CialdiniLever.RECIPROCITY, CialdiniLever.LIKING, CialdiniLever.UNITY, CialdiniLever.SOCIAL_PROOF]
    else:
        levers = [CialdiniLever.SOCIAL_PROOF, CialdiniLever.AUTHORITY, CialdiniLever.COMMITMENT, CialdiniLever.SCARCITY]
    return levers[slot_idx % len(levers)]


def _generate_plan_items_for_period(
    *,
    plan: StudioPlan,
    campaigns: Sequence[StudioCampaign],
    dna: Dict[str, Any],
    ceps: Sequence[Dict[str, str]],
    max_letters: Optional[int],
    is_custom_mix_locked: bool,
) -> List[StudioPlanItem]:
    """
    Gera todos os `StudioPlanItem` datados para o horizonte imediato (ou trimestral sob demanda),
    obedecendo rigorosamente às 10 regras científicas.
    """
    cadence = max(1, min(7, int(plan.cadence_per_week or 5)))
    allowed_weekdays = set(WEEKDAYS_BY_CADENCE[cadence])

    # Coleta todas as datas de publicação respeitando a capacidade semanal (Regra #8)
    slot_dates: List[date] = []
    cursor = plan.start_date
    while cursor <= plan.end_date:
        if cursor.weekday() in allowed_weekdays:
            slot_dates.append(cursor)
        cursor += timedelta(days=1)

    if not slot_dates:
        slot_dates = [plan.start_date]

    swipe_pool = _build_swipe_candidate_pool(dna, max_letters=max_letters)
    territories = dna.get("editorial_territories") or [{"name": "Série Autoral"}]

    items: List[StudioPlanItem] = []
    used_norm_titles: Set[str] = set()
    recent_formats: List[StudioFormat] = []
    last_swipe_db_id: Optional[int] = None

    brand_count = 0
    activation_count = 0
    hero_count = 0
    hub_count = 0

    total_slots = len(slot_dates)
    target_hero_total = max(1, round(total_slots * 0.10))
    target_hub_total = max(2, round(total_slots * 0.30))

    # Agrupa cartas distintas para garantir rotação real sem repetição consecutiva
    brand_pool = [c for c in swipe_pool if c["family_hint"] == ContentRoleFamily.BRAND] or swipe_pool
    act_pool = [c for c in swipe_pool if c["family_hint"] == ContentRoleFamily.ACTIVATION] or swipe_pool
    b_cursor = 0
    a_cursor = 0

    for idx, s_date in enumerate(slot_dates):
        active_camp, phase, phase_brand_pct = _active_campaign_and_phase(s_date, campaigns)

        # Regra #4: Mix Marca/Ativação dinâmico por acumulador de déficit
        if not is_custom_mix_locked and phase in {CampaignPhase.OPEN_CART.value, CampaignPhase.CLOSE_CART.value}:
            effective_brand_ratio = 0.30
        elif not is_custom_mix_locked and active_camp and active_camp.brand_mix_override_pct is not None and phase == CampaignPhase.PROVE.value:
            effective_brand_ratio = 0.50
        else:
            effective_brand_ratio = plan.brand_mix_pct / 100.0

        expected_brand_so_far = (idx + 1) * effective_brand_ratio
        if brand_count + 0.5 <= expected_brand_so_far:
            role_family = ContentRoleFamily.BRAND
        else:
            role_family = ContentRoleFamily.ACTIVATION

        # Regra #7: Proporção Hero (10%) / Hub (30%) / Help (60%)
        is_campaign_milestone = bool(
            active_camp and (s_date == active_camp.start_date or s_date == active_camp.anchor_date)
        )
        if hero_count < target_hero_total and (is_campaign_milestone or (idx > 0 and idx % max(1, total_slots // target_hero_total) == 0)):
            content_tier = ContentTier.HERO
            hero_count += 1
        elif hub_count < target_hub_total and idx % 3 == 1:
            content_tier = ContentTier.HUB
            hub_count += 1
        else:
            content_tier = ContentTier.HELP

        # Regra #6: Cobertura rotativa de 100% dos CEPs do Estudo PRISMA
        cep_obj = ceps[idx % len(ceps)]
        cep_text = cep_obj["cep"]

        # Regra #9: Escolha de pauta ancorada no Swipe File sem repetir carta consecutiva nem título
        source_pool = brand_pool if role_family == ContentRoleFamily.BRAND else act_pool
        chosen_cand: Optional[Dict[str, Any]] = None
        if source_pool:
            start_ptr = b_cursor if role_family == ContentRoleFamily.BRAND else a_cursor
            for offset in range(len(source_pool)):
                cand = source_pool[(start_ptr + offset) % len(source_pool)]
                norm_t = cand["title"].strip().lower()
                same_consecutive_letter = (
                    last_swipe_db_id is not None
                    and cand["swipe_db_id"] is not None
                    and cand["swipe_db_id"] == last_swipe_db_id
                    and len({c["swipe_db_id"] for c in source_pool if c["swipe_db_id"] is not None}) > 1
                )
                if norm_t not in used_norm_titles and not same_consecutive_letter:
                    chosen_cand = cand
                    if role_family == ContentRoleFamily.BRAND:
                        b_cursor = start_ptr + offset + 1
                    else:
                        a_cursor = start_ptr + offset + 1
                    break

            # Fallback caso todas as pautas já tenham sido usadas em planos muito longos: combina com o CEP evitando carta consecutiva
            if chosen_cand is None:
                has_multi_letters = len({c["swipe_db_id"] for c in source_pool if c["swipe_db_id"] is not None}) > 1
                base_cand = source_pool[start_ptr % len(source_pool)]
                selected_offset = 0
                for offset in range(len(source_pool)):
                    cand = source_pool[(start_ptr + offset) % len(source_pool)]
                    if not (has_multi_letters and last_swipe_db_id is not None and cand["swipe_db_id"] == last_swipe_db_id):
                        base_cand = cand
                        selected_offset = offset
                        break
                chosen_cand = {
                    **base_cand,
                    "title": f"{base_cand['title']} — {cep_text}",
                }
                if role_family == ContentRoleFamily.BRAND:
                    b_cursor = start_ptr + selected_offset + 1
                else:
                    a_cursor = start_ptr + selected_offset + 1

        if chosen_cand:
            raw_title = chosen_cand["title"]
            pillar_name = chosen_cand["pillar"]
            pref_fmt = chosen_cand["preferred_format"]
            swipe_db_id = chosen_cand["swipe_db_id"]
            swipe_label = chosen_cand["swipe_label"]
            why_swipe_selected = chosen_cand.get("why_swipe_selected") or ""
        else:
            raw_title = f"{dna['positioning_thesis'][:90]} ({cep_obj['code']})"
            pillar_name = territories[idx % len(territories)]["name"]
            pref_fmt = StudioFormat.REELS if role_family == ContentRoleFamily.BRAND else StudioFormat.STORIES
            swipe_db_id = None
            swipe_label = "Acervo Swipe File Marco Zero"
            why_swipe_selected = "Estrutura base do Estúdio alinhada à tese central."

        # Se for marco direto de uma campanha sazonal / abertura de carrinho, contextualiza o título sem engessar
        if active_camp and s_date == active_camp.anchor_date and phase in {CampaignPhase.OPEN_CART.value, CampaignPhase.CLOSE_CART.value}:
            event_prefix = active_camp.name.split("·")[0].strip()
            candidate_milestone_title = f"{event_prefix}: {raw_title}"
            if candidate_milestone_title.lower() not in used_norm_titles:
                raw_title = candidate_milestone_title[:280]

        # Garantia absoluta de unicidade de título (Regra #9)
        final_title = raw_title[:285].strip()
        if final_title.lower() in used_norm_titles:
            final_title = f"{final_title[:220]} · {cep_obj['code']}"
        if final_title.lower() in used_norm_titles:
            final_title = f"{final_title[:210]} (#{idx + 1})"
        used_norm_titles.add(final_title.lower())
        last_swipe_db_id = swipe_db_id

        chosen_format = _choose_format_with_guard(
            role_family=role_family,
            phase=phase,
            content_tier=content_tier,
            campaign_type=active_camp.campaign_type if active_camp else None,
            preferred=pref_fmt,
            recent_formats=recent_formats,
            slot_idx=idx,
        )
        recent_formats.append(chosen_format)

        awareness = _choose_awareness_stage(
            role_family=role_family,
            phase=phase,
            brand_slot_idx=brand_count,
            activation_slot_idx=activation_count,
            copy_profile=dna.get("copy_profile") if isinstance(dna, dict) else None,
        )
        lever = _choose_cialdini_lever(role_family=role_family, phase=phase, slot_idx=idx)

        if role_family == ContentRoleFamily.BRAND:
            brand_count += 1
        else:
            activation_count += 1

        fmt_spec = FORMAT_PLATFORM_SPECS[chosen_format]
        primary_sig = fmt_spec["primary_signals"][0]
        target_kpi = "reach" if primary_sig == "watch_time" else primary_sig

        series_name = None
        if content_tier == ContentTier.HUB:
            terr_name = territories[hub_count % len(territories)]["name"]
            series_name = f"Série Hub · {terr_name}"[:145]

        # Vincula o slot aos claims do Estudo PRISMA que esta peça coloca à prova (S1)
        active_claims = dna.get("_active_claims") or []
        non_hyp = [c for c in active_claims if c.get("kind") != "client_hypothesis"] or active_claims
        item_claim_ids: List[str] = []
        if non_hyp:
            primary_c = non_hyp[idx % len(non_hyp)]
            if primary_c.get("code"):
                item_claim_ids.append(primary_c["code"])

        camp_label = active_camp.name if active_camp else "Construção Contínua"
        claim_tag = f" · Testa afirmação [{', '.join(item_claim_ids)}]" if item_claim_ids else ""
        rationale = (
            f"Campanha '{camp_label}' (fase: {phase}) · Papel: {'Construção de Marca' if role_family == ContentRoleFamily.BRAND else 'Ativação Comercial'} "
            f"· Ancorado no gatilho [{cep_obj['code']}] \"{cep_text}\" · Nível de consciência: {awareness.value}"
            f"{claim_tag} · Formato {fmt_spec['label_pt']} escolhido para maximizar '{target_kpi}' usando a engenharia de '{swipe_label}'."
        )

        items.append(
            StudioPlanItem(
                plan_id=plan.id,
                campaign_id=active_camp.id if active_camp else None,
                tenant_id=plan.tenant_id,
                scheduled_date=s_date,
                slot_order=idx + 1,
                channel=StudioChannel.INSTAGRAM.value,
                format=chosen_format.value,
                role_family=role_family.value,
                content_tier=content_tier.value,
                campaign_phase=phase,
                awareness_stage=awareness.value,
                cialdini_lever=lever.value,
                cep_trigger=cep_text,
                cep_code=cep_obj["code"],
                claim_ids=item_claim_ids,
                pillar_name=pillar_name,
                series_name=series_name,
                title=final_title,
                strategic_rationale=rationale,
                target_kpi=target_kpi,
                swipe_library_item_id=swipe_db_id,
                swipe_study_label=swipe_label[:250] if swipe_label else None,
                status=PlanItemStatus.PLANNED.value,
                metadata_json={
                    "cep_code": cep_obj["code"],
                    "claim_ids": item_claim_ids,
                    "why_swipe_selected": why_swipe_selected,
                    "swipe_deliverable_key": fmt_spec["swipe_deliverable_key"],
                },
            )
        )

    return items


# =====================================================================
# 4. AUDITORIA CIENTÍFICA DE QUALIDADE DO PLANO
# =====================================================================

def audit_plan_quality(plan: StudioPlan, items: Sequence[StudioPlanItem]) -> Dict[str, Any]:
    """
    Audita matematicamente se o plano gerado respeita todas as invariantes científicas:
    capacidade semanal, zero títulos repetidos, zero cartas idênticas seguidas,
    máximo de 2 formatos iguais seguidos, cobertura de CEPs e mix Marca/Ativação.
    """
    total = len(items)
    if total == 0:
        return {
            "has_items": False,
            "total_items": 0,
            "cep_coverage_pct": 0.0,
            "respects_capacity": True,
            "has_duplicate_titles": False,
        }

    ordered = sorted(items, key=lambda it: (it.scheduled_date, it.slot_order))

    # 1. Capacidade semanal (ISO year, ISO week)
    per_week: Counter[Tuple[int, int]] = Counter()
    for it in ordered:
        iso = it.scheduled_date.isocalendar()
        per_week[(iso[0], iso[1])] += 1
    max_in_week = max(per_week.values()) if per_week else 0
    respects_capacity = max_in_week <= int(plan.cadence_per_week)

    # 2. Anti-repetição de títulos, cartas e formatos consecutivos
    norm_titles = [it.title.strip().lower() for it in ordered]
    unique_titles_count = len(set(norm_titles))
    has_duplicate_titles = unique_titles_count < total

    consecutive_same_swipe = 0
    max_consecutive_format = 1
    curr_fmt_run = 1
    for i in range(1, total):
        prev, curr = ordered[i - 1], ordered[i]
        if (
            prev.swipe_library_item_id is not None
            and curr.swipe_library_item_id == prev.swipe_library_item_id
        ):
            consecutive_same_swipe += 1
        if curr.format == prev.format:
            curr_fmt_run += 1
            max_consecutive_format = max(max_consecutive_format, curr_fmt_run)
        else:
            curr_fmt_run = 1

    # 3. Cobertura de CEPs do PRISMA (contagem absoluta e cobertura ponderada por `weight` / `gap_score` S4)
    cep_weights_map: Dict[str, float] = {}
    for c in (plan.cep_targets or []):
        if isinstance(c, dict) and c.get("cep"):
            cep_weights_map[str(c["cep"]).strip().lower()] = max(0.1, float(c.get("weight") or 0.65))
        elif c:
            cep_weights_map[str(c).strip().lower()] = 0.65

    target_ceps = set(cep_weights_map.keys())
    covered_ceps = {
        (it.cep_trigger or "").strip().lower()
        for it in ordered
        if it.cep_trigger
    }
    matched_ceps = target_ceps.intersection(covered_ceps)
    cep_coverage_pct = round((len(matched_ceps) / len(target_ceps)) * 100.0, 1) if target_ceps else 100.0
    total_cep_weight = sum(cep_weights_map.values())
    covered_cep_weight = sum(cep_weights_map[k] for k in matched_ceps)
    weighted_cep_coverage_pct = round((covered_cep_weight / total_cep_weight) * 100.0, 1) if total_cep_weight > 0 else 100.0

    # 4. Mix Marca vs. Ativação realizado
    brand_items = sum(1 for it in ordered if it.role_family == ContentRoleFamily.BRAND.value)
    realized_brand_pct = round((brand_items / total) * 100.0, 1)
    realized_act_pct = round(100.0 - realized_brand_pct, 1)

    # 5. Distribuições por Consciência (Schwartz), Hero/Hub/Help e Formato
    awareness_dist = dict(Counter(it.awareness_stage for it in ordered))
    tier_counts = Counter(it.content_tier for it in ordered)
    tier_pct = {k: round((v / total) * 100.0, 1) for k, v in tier_counts.items()}
    format_dist = dict(Counter(it.format for it in ordered))

    return {
        "has_items": True,
        "total_items": total,
        "weeks_spanned": len(per_week),
        "max_items_in_any_week": max_in_week,
        "cadence_limit_per_week": plan.cadence_per_week,
        "respects_capacity": respects_capacity,
        "unique_titles_count": unique_titles_count,
        "has_duplicate_titles": has_duplicate_titles,
        "consecutive_same_swipe_count": consecutive_same_swipe,
        "max_consecutive_same_format": max_consecutive_format,
        "target_brand_pct": plan.brand_mix_pct,
        "realized_brand_pct": realized_brand_pct,
        "realized_activation_pct": realized_act_pct,
        "target_ceps_count": len(target_ceps),
        "covered_ceps_count": len(matched_ceps),
        "cep_coverage_pct": cep_coverage_pct,
        "weighted_cep_coverage_pct": weighted_cep_coverage_pct,
        "awareness_distribution": awareness_dist,
        "tier_distribution_pct": tier_pct,
        "format_distribution": format_dist,
    }


# =====================================================================
# 5. SERVIÇO PRINCIPAL DE GERAÇÃO ENCADEADA E DERIVAÇÃO DE HORIZONTES
# =====================================================================

def generate_plan_suite(
    db: Session,
    *,
    tenant: Tenant,
    current_user: User,
    primary_objective: str,
    start_date: Optional[date] = None,
    root_horizon: PlanHorizon = PlanHorizon.HORIZON_12M,
    business_model: Optional[BusinessModelArchetype] = None,
    operation_mode: str = "hybrid",
    cadence_per_week: int = 5,
    custom_brand_pct: Optional[int] = None,
    product_name: Optional[str] = None,
    offer_promise: Optional[str] = None,
    offer_price_brl: Optional[float] = None,
    target_followers_12m: int = 6000,
    target_leads_12m: int = 360,
    target_revenue_brl_12m: float = 240000.0,
    muted_calendar_slugs: Optional[List[str]] = None,
    populate_items_for_3m_too: bool = False,
) -> Dict[str, Any]:
    """
    Gera de forma atômica e coerente a cadeia de horizontes a partir de `root_horizon`:
    - Se `root_horizon == 12m`: cria `12m (Mestre)` -> `6m (Semestre 1)` -> `3m (Trimestre 1)` -> `1m (Mês 1 com itens diários)`.
    - Se `root_horizon == 6m`: cria `6m` -> `3m` -> `1m`.
    - Se `root_horizon == 3m`: cria `3m` -> `1m`.
    - Se `root_horizon == 1m`: cria `1m` direto.
    """
    prisma_ctx = extract_prisma_planning_inputs(db, tenant, current_user)
    dna = prisma_ctx["dna"]
    ceps = prisma_ctx["ceps"]
    dbas = prisma_ctx["distinctive_assets"]
    tier_caps = prisma_ctx["tier_capabilities"]

    if root_horizon not in tier_caps.horizons_enabled:
        raise PermissionError(
            f"O horizonte '{root_horizon.value}' não está habilitado no plano '{tier_caps.tier}'."
        )

    eff_start = start_date or date.today()
    b_summary = prisma_ctx["briefing_summary"]
    eff_model = business_model or infer_business_model_from_context(
        niche=dna["niche"],
        business_type=str(b_summary.get("business_type") or ""),
        offer=dna["offer"],
        operation_mode=operation_mode,
    )
    mix_cfg = resolve_brand_activation_mix(
        business_model=eff_model,
        custom_brand_pct=custom_brand_pct,
    )
    eff_cadence = max(1, min(7, int(cadence_per_week)))
    eff_product = (product_name or dna["unique_mechanism"] or dna["offer"] or dna["brand_name"]).strip()[:240]
    eff_promise = (offer_promise or dna["persona_desire"]).strip()
    muted = list(muted_calendar_slugs or [])

    horizon_chain_map: Dict[PlanHorizon, List[PlanHorizon]] = {
        PlanHorizon.HORIZON_12M: [
            PlanHorizon.HORIZON_12M,
            PlanHorizon.HORIZON_6M,
            PlanHorizon.HORIZON_3M,
            PlanHorizon.HORIZON_1M,
        ],
        PlanHorizon.HORIZON_6M: [
            PlanHorizon.HORIZON_6M,
            PlanHorizon.HORIZON_3M,
            PlanHorizon.HORIZON_1M,
        ],
        PlanHorizon.HORIZON_3M: [
            PlanHorizon.HORIZON_3M,
            PlanHorizon.HORIZON_1M,
        ],
        PlanHorizon.HORIZON_1M: [
            PlanHorizon.HORIZON_1M,
        ],
    }
    chain = horizon_chain_map[root_horizon]
    months_by_h = {
        PlanHorizon.HORIZON_12M: 12,
        PlanHorizon.HORIZON_6M: 6,
        PlanHorizon.HORIZON_3M: 3,
        PlanHorizon.HORIZON_1M: 1,
    }
    title_prefix_by_h = {
        PlanHorizon.HORIZON_12M: "Plano Mestre Anual (12m)",
        PlanHorizon.HORIZON_6M: "Plano Semestral S1 (6m)",
        PlanHorizon.HORIZON_3M: "Plano Trimestral Q1 (3m)",
        PlanHorizon.HORIZON_1M: "Plano Imediato Mês 1 (1m)",
    }

    created_plans: Dict[str, StudioPlan] = {}
    parent_plan: Optional[StudioPlan] = None
    master_campaigns: List[StudioCampaign] = []
    calendar_summary: Dict[str, Any] = {}

    for h in chain:
        h_end = add_months(eff_start, months_by_h[h])
        plan = StudioPlan(
            tenant_id=tenant.id,
            parent_plan_id=parent_plan.id if parent_plan else None,
            persona_study_id=prisma_ctx["persona_study_id"],
            horizon=h.value,
            title=f"{title_prefix_by_h[h]} · {dna['brand_name']}"[:250],
            business_model=eff_model.value,
            primary_objective=primary_objective.strip(),
            cadence_per_week=eff_cadence,
            start_date=eff_start,
            end_date=h_end,
            brand_mix_pct=mix_cfg.brand_pct,
            activation_mix_pct=mix_cfg.activation_pct,
            channel_scope=[StudioChannel.INSTAGRAM.value],
            cep_targets=ceps,
            distinctive_assets_snapshot=dbas,
            muted_calendar_slugs=muted,
            strategic_summary=(
                f"{mix_cfg.rationale} Modo operacional: {operation_mode}. "
                f"Cadência máxima: {eff_cadence} peças/semana. "
                f"Tese central: {dna['positioning_thesis']}"
            ),
            status=PlanStatus.ACTIVE.value,
            version=1,
            created_by=current_user.id,
        )
        db.add(plan)
        db.flush()

        goals = _build_goals_for_horizon(
            plan=plan,
            horizon=h,
            business_model=eff_model,
            cep_count=len(ceps),
            target_followers_12m=target_followers_12m,
            target_leads_12m=target_leads_12m,
            target_revenue_brl_12m=target_revenue_brl_12m,
        )
        db.add_all(goals)

        if not master_campaigns:
            # O horizonte raiz planeja a linha mestra de campanhas; horizontes filhos herdam o recorte exato do período!
            camps, cal_win = _plan_campaigns_for_window(
                db,
                plan=plan,
                niche=dna["niche"],
                business_model=eff_model,
                operation_mode=operation_mode,
                product_name=eff_product,
                offer_promise=eff_promise,
                price_brl=offer_price_brl,
                muted_slugs=muted,
                market_intel=dna.get("market") if isinstance(dna.get("market"), dict) else None,
            )
            db.add_all(camps)
            db.flush()
            master_campaigns = camps
            calendar_summary = cal_win
            plan_campaigns = camps
        else:
            # Recorta de forma 100% coerente as campanhas do plano pai que cruzam o período deste horizonte filho
            plan_campaigns = []
            for mc in master_campaigns:
                if mc.end_date < plan.start_date or mc.start_date > plan.end_date:
                    continue
                clipped = StudioCampaign(
                    plan_id=plan.id,
                    tenant_id=plan.tenant_id,
                    calendar_event_id=mc.calendar_event_id,
                    name=mc.name,
                    campaign_type=mc.campaign_type,
                    sales_cycle_code=mc.sales_cycle_code,
                    product_name=mc.product_name,
                    offer_promise=mc.offer_promise,
                    price_brl=mc.price_brl,
                    start_date=max(plan.start_date, mc.start_date),
                    end_date=min(plan.end_date, mc.end_date),
                    anchor_date=mc.anchor_date,
                    phases_schedule=mc.phases_schedule,
                    brand_mix_override_pct=mc.brand_mix_override_pct,
                    status=mc.status,
                )
                db.add(clipped)
                plan_campaigns.append(clipped)
            db.flush()

        should_populate_items = h == PlanHorizon.HORIZON_1M or (
            populate_items_for_3m_too and h == PlanHorizon.HORIZON_3M
        )
        if should_populate_items:
            items = _generate_plan_items_for_period(
                plan=plan,
                campaigns=plan_campaigns,
                dna=dna,
                ceps=ceps,
                max_letters=tier_caps.swipe_max_letters,
                is_custom_mix_locked=mix_cfg.is_custom_override,
            )
            db.add_all(items)
            db.flush()
            # Atualiza o valor inicial da meta `cep_coverage_pct` com a cobertura planejada do calendário
            qa = audit_plan_quality(plan, items)
            for g in goals:
                if g.metric_code == "cep_coverage_pct":
                    g.current_value = qa["cep_coverage_pct"]

        created_plans[h.value] = plan
        parent_plan = plan

    db.commit()
    for p in created_plans.values():
        db.refresh(p)

    immediate_plan = created_plans[PlanHorizon.HORIZON_1M.value]
    immediate_quality = audit_plan_quality(immediate_plan, immediate_plan.items)

    return {
        "root_horizon": root_horizon.value,
        "business_model": eff_model.value,
        "brand_mix_pct": mix_cfg.brand_pct,
        "activation_mix_pct": mix_cfg.activation_pct,
        "plans_by_horizon": {h_key: serialize_plan_detail(p, include_items=(h_key == "1m" or populate_items_for_3m_too)) for h_key, p in created_plans.items()},
        "calendar_anchors_count": calendar_summary.get("total_events", 0),
        "immediate_prep_alerts": calendar_summary.get("immediate_prep_alerts", []),
        "immediate_plan_quality": immediate_quality,
    }


def derive_next_horizon_slice(
    db: Session,
    *,
    parent_plan: StudioPlan,
    current_user: User,
    slice_start_date: date,
    target_horizon: PlanHorizon,
) -> StudioPlan:
    """
    Deriva sob demanda um novo semestre (`6m`), trimestre (`3m`) ou mês (`1m`)
    a partir de um plano pai já existente (ex.: gerar Mês 2 a partir do Trimestre Q1).
    """
    tenant = db.query(Tenant).filter(Tenant.id == parent_plan.tenant_id).first()
    if not tenant:
        raise ValueError("Tenant do plano pai não encontrado.")

    prisma_ctx = extract_prisma_planning_inputs(db, tenant, current_user)
    dna = prisma_ctx["dna"]
    ceps = parent_plan.cep_targets or prisma_ctx["ceps"]
    tier_caps = prisma_ctx["tier_capabilities"]

    months_map = {
        PlanHorizon.HORIZON_6M: 6,
        PlanHorizon.HORIZON_3M: 3,
        PlanHorizon.HORIZON_1M: 1,
    }
    if target_horizon not in months_map:
        raise ValueError("target_horizon para derivação deve ser '6m', '3m' ou '1m'.")

    slice_end = min(parent_plan.end_date, add_months(slice_start_date, months_map[target_horizon]))
    if slice_end < slice_start_date:
        raise ValueError("slice_start_date está fora do intervalo do plano pai.")

    child = StudioPlan(
        tenant_id=tenant.id,
        parent_plan_id=parent_plan.id,
        persona_study_id=parent_plan.persona_study_id,
        horizon=target_horizon.value,
        title=f"Plano Derivado ({target_horizon.value}) · {slice_start_date.isoformat()} · {dna['brand_name']}"[:250],
        business_model=parent_plan.business_model,
        primary_objective=parent_plan.primary_objective,
        cadence_per_week=parent_plan.cadence_per_week,
        start_date=slice_start_date,
        end_date=slice_end,
        brand_mix_pct=parent_plan.brand_mix_pct,
        activation_mix_pct=parent_plan.activation_mix_pct,
        channel_scope=parent_plan.channel_scope,
        cep_targets=ceps,
        distinctive_assets_snapshot=parent_plan.distinctive_assets_snapshot,
        muted_calendar_slugs=parent_plan.muted_calendar_slugs,
        strategic_summary=parent_plan.strategic_summary,
        status=PlanStatus.ACTIVE.value,
        version=1,
        created_by=current_user.id,
    )
    db.add(child)
    db.flush()

    parent_camps = parent_plan.campaigns or []
    child_camps: List[StudioCampaign] = []
    for pc in parent_camps:
        if pc.end_date < child.start_date or pc.start_date > child.end_date:
            continue
        cc = StudioCampaign(
            plan_id=child.id,
            tenant_id=child.tenant_id,
            calendar_event_id=pc.calendar_event_id,
            name=pc.name,
            campaign_type=pc.campaign_type,
            sales_cycle_code=pc.sales_cycle_code,
            product_name=pc.product_name,
            offer_promise=pc.offer_promise,
            price_brl=pc.price_brl,
            start_date=max(child.start_date, pc.start_date),
            end_date=min(child.end_date, pc.end_date),
            anchor_date=pc.anchor_date,
            phases_schedule=pc.phases_schedule,
            brand_mix_override_pct=pc.brand_mix_override_pct,
            status=pc.status,
        )
        db.add(cc)
        child_camps.append(cc)
    db.flush()

    if target_horizon == PlanHorizon.HORIZON_1M:
        items = _generate_plan_items_for_period(
            plan=child,
            campaigns=child_camps,
            dna=dna,
            ceps=ceps,
            max_letters=tier_caps.swipe_max_letters,
            is_custom_mix_locked=False,
        )
        db.add_all(items)

    db.commit()
    db.refresh(child)
    return child


def serialize_plan_detail(plan: StudioPlan, include_items: bool = True) -> Dict[str, Any]:
    """Serializa um `StudioPlan` completo com metas (e semáforo), campanhas, itens e auditoria de qualidade."""
    today = date.today()
    total_days = max(1, (plan.end_date - plan.start_date).days + 1)
    elapsed_days = max(0, min(total_days, (today - plan.start_date).days))
    elapsed_ratio = round(elapsed_days / total_days, 3)

    goals_out = []
    for g in plan.goals or []:
        pace = evaluate_goal_pace(
            metric_code=g.metric_code,
            target_value=max(0.01, float(g.target_value)),
            current_value=float(g.current_value or 0.0),
            elapsed_ratio=elapsed_ratio,
        )
        goals_out.append({
            "id": g.id,
            "metric_code": g.metric_code,
            "family": g.family,
            "label": g.label,
            "target_value": g.target_value,
            "current_value": g.current_value,
            "unit": g.unit,
            "deadline": g.deadline.isoformat() if g.deadline else None,
            "primary_source": g.primary_source,
            "achievement_pct": pace.achievement_pct,
            "pace_status": pace.pace_status.value,
            "recommended_action": pace.recommended_action,
        })

    campaigns_out = [
        {
            "id": c.id,
            "name": c.name,
            "campaign_type": c.campaign_type,
            "sales_cycle_code": c.sales_cycle_code,
            "product_name": c.product_name,
            "start_date": c.start_date.isoformat(),
            "end_date": c.end_date.isoformat(),
            "anchor_date": c.anchor_date.isoformat() if c.anchor_date else None,
            "brand_mix_override_pct": c.brand_mix_override_pct,
            "phases_schedule": c.phases_schedule or [],
            "status": c.status,
        }
        for c in sorted(plan.campaigns or [], key=lambda x: x.start_date)
    ]

    ordered_items = sorted(plan.items or [], key=lambda x: (x.scheduled_date, x.slot_order))
    quality = audit_plan_quality(plan, ordered_items)

    out: Dict[str, Any] = {
        "id": plan.id,
        "tenant_id": plan.tenant_id,
        "parent_plan_id": plan.parent_plan_id,
        "horizon": plan.horizon,
        "title": plan.title,
        "business_model": plan.business_model,
        "primary_objective": plan.primary_objective,
        "cadence_per_week": plan.cadence_per_week,
        "start_date": plan.start_date.isoformat(),
        "end_date": plan.end_date.isoformat(),
        "brand_mix_pct": plan.brand_mix_pct,
        "activation_mix_pct": plan.activation_mix_pct,
        "channel_scope": plan.channel_scope,
        "cep_targets": plan.cep_targets,
        "distinctive_assets_snapshot": plan.distinctive_assets_snapshot,
        "strategic_summary": plan.strategic_summary,
        "status": plan.status,
        "version": plan.version,
        "goals": goals_out,
        "campaigns": campaigns_out,
        "quality_audit": quality,
        "child_plan_ids": [cp.id for cp in (plan.child_plans or [])],
    }
    if include_items:
        out["items"] = [
            {
                "id": it.id,
                "scheduled_date": it.scheduled_date.isoformat(),
                "slot_order": it.slot_order,
                "channel": it.channel,
                "format": it.format,
                "role_family": it.role_family,
                "content_tier": it.content_tier,
                "campaign_id": it.campaign_id,
                "campaign_phase": it.campaign_phase,
                "awareness_stage": it.awareness_stage,
                "cialdini_lever": it.cialdini_lever,
                "cep_trigger": it.cep_trigger,
                "pillar_name": it.pillar_name,
                "series_name": it.series_name,
                "title": it.title,
                "strategic_rationale": it.strategic_rationale,
                "target_kpi": it.target_kpi,
                "swipe_library_item_id": it.swipe_library_item_id,
                "swipe_study_label": it.swipe_study_label,
                "cep_code": it.cep_code or (it.metadata_json or {}).get("cep_code"),
                "claim_ids": it.claim_ids or (it.metadata_json or {}).get("claim_ids") or [],
                "why_swipe_selected": (it.metadata_json or {}).get("why_swipe_selected") or "",
                "status": it.status,
            }
            for it in ordered_items
        ]
    return out
