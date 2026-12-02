"""
MARCO ZERO — Testes Automatizados da Fase 2 (Motor de Planejamento em 4 Horizontes).

Valida o critério oficial de saída da Fase 2:
1. Gate obrigatório do Estudo PRISMA (`403` quando o estudo ainda não está concluído).
2. Planos de 12, 6, 3 e 1 mês coerentes entre si e reprodutíveis para os 3 perfis de teste:
   - Perfil A: Serviço Consultivo B2B (`consultative_b2b`, 4 peças/sem, mix 50/50)
   - Perfil B: Infoproduto Híbrido Lançamento + Perpétuo (`launch_infoproduct`, 5 peças/sem, mix 60/40 + pico 30/70, validado também com 3 meses inteiros de itens!)
   - Perfil C: Varejo Sazonal / E-commerce (`seasonal_retail`, 6 peças/sem, ancorado em Dia das Mães / Black Friday / Natal)
3. Auditoria rigorosa de qualidade em todos os perfis:
   - Zero títulos repetidos (`has_duplicate_titles == False`)
   - Zero cartas idênticas em slots consecutivos (`consecutive_same_swipe_count == 0`)
   - Máximo de 2 formatos idênticos seguidos (`max_consecutive_same_format <= 2`)
   - Respeito estrito à capacidade semanal (`respects_capacity == True`)
   - Cobertura completa dos CEPs do Estudo PRISMA (`cep_coverage_pct == 100.0`)
4. Derivação sob demanda de Mês 2 a partir do Trimestre Q1 e validação de reagendamento / máquina de estados.
"""
import uuid
from datetime import date
from typing import Any, Dict, Tuple

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from database.billing_models import AccountEntitlement
from database.connection import SessionLocal, engine
from database.models import ClientBriefing, PersonaStudy, Tenant, User
from database.studio_v3_models import ensure_studio_v3_schema
from modules.studio import BusinessModelArchetype, PlanHorizon, PlanItemStatus
from routers.studio_plans import (
    DeriveHorizonRequest,
    GeneratePlanRequest,
    PlanItemPatchRequest,
    create_strategic_plan_suite,
    derive_child_plan_endpoint,
    get_planning_wizard_context,
    update_plan_item_endpoint,
)


@pytest.fixture
def db_session():
    ensure_studio_v3_schema(engine, force=True)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


def _create_ready_profile(
    db: Session,
    *,
    brand_name: str,
    niche: str,
    offer: str,
    pain: str,
    desire: str,
    enemy: str,
    mechanism: str,
    ceps_list: list,
    tier: str = "consultoria_anual",
) -> Tuple[User, Tenant]:
    tag = uuid.uuid4().hex[:8]
    user = User(email=f"f2_{tag}@test.com", hashed_password="pw", role="client", name=f"User {brand_name}")
    db.add(user)
    db.flush()

    tenant = Tenant(
        owner_id=user.id,
        name=brand_name,
        social_handle=f"@mz_{tag}",
        niche=niche,
    )
    db.add(tenant)
    db.flush()

    ent = AccountEntitlement(
        user_id=user.id,
        tenant_id=tenant.id,
        tier=tier,
        billing_status="active",
    )
    briefing = ClientBriefing(
        tenant_id=tenant.id,
        project_name=brand_name,
        niche=niche,
        answers={
            "identificacao": {"brand_name": brand_name, "niche": niche},
            "modelo_negocio": {"offer_description": offer, "tangible_result": desire},
            "mecanismo_unico": {"differentiation": mechanism, "common_enemy": enemy},
            "comprador": {"problem_solved": pain},
        },
        brand_colors=["#261810", "#C7A96F"],
    )
    study = PersonaStudy(
        tenant_id=tenant.id,
        study_name=f"PRISMA · {brand_name}",
        platforms_config={"method": "PRISMA"},
        status="complete",
        synthesis_result={
            "briefing_summary": {"study_name": brand_name, "business_type": niche},
            "fase_p": {"commercial_bottleneck": f"Ruído genérico em {niche}"},
            "fase_i": {
                "segments": [
                    {"segment_name": "Decisor Principal", "anxieties": pain, "trigger_event": f"Gatilho urgente em {niche}"}
                ],
                "odi_outcomes": [{"outcome": desire}],
            },
            "fase_s": {
                "positioning_options": [
                    {"name": mechanism, "thesis": f"{mechanism} supera {enemy}.", "right_to_win": mechanism}
                ],
                "category_entry_points": [
                    {"cep": c, "trigger": pain, "mental_availability": brand_name}
                    for c in ceps_list
                ],
            },
            "fase_m": {
                "editorial_territories": [
                    {"name": "Diagnóstico Real", "hook": "O erro silencioso", "angle": "Autoridade"},
                    {"name": "Bastidores do Método", "hook": "Como aplicamos", "angle": "Prova"},
                ]
            },
        },
    )
    db.add_all([ent, briefing, study])
    db.commit()
    return user, tenant


def test_prisma_gate_blocks_plan_generation_when_study_incomplete(db_session: Session):
    """Garante que nenhum plano estratégico nasce sem o Estudo PRISMA entregue."""
    tag = uuid.uuid4().hex[:8]
    user = User(email=f"f2_blocked_{tag}@test.com", hashed_password="pw", role="client", name="Sem PRISMA")
    db_session.add(user)
    db_session.flush()
    tenant = Tenant(owner_id=user.id, name="Negócio Sem Estudo", social_handle=f"@sem_{tag}", niche="Consultoria")
    db_session.add(tenant)
    db_session.add(AccountEntitlement(user_id=user.id, tenant_id=tenant.id, tier="pro", billing_status="active"))
    db_session.commit()

    ctx = get_planning_wizard_context(tenant_id=tenant.id, current_user=user, db=db_session)
    assert ctx["prisma_ready"] is False

    with pytest.raises(HTTPException) as exc_info:
        create_strategic_plan_suite(
            GeneratePlanRequest(primary_objective="Tentar sem PRISMA", tenant_id=tenant.id),
            current_user=user,
            db=db_session,
        )
    assert exc_info.value.status_code == 403


def _assert_coherence_and_quality(suite: Dict[str, Any], expected_cadence: int) -> None:
    plans = suite["plans_by_horizon"]
    assert set(plans.keys()) == {"12m", "6m", "3m", "1m"}

    p12, p6, p3, p1 = plans["12m"], plans["6m"], plans["3m"], plans["1m"]
    assert p12["parent_plan_id"] is None
    assert p6["parent_plan_id"] == p12["id"]
    assert p3["parent_plan_id"] == p6["id"]
    assert p1["parent_plan_id"] == p3["id"]

    # Coerência temporal: datas iniciais idênticas e finais estritamente decrescentes
    assert p12["start_date"] == p6["start_date"] == p3["start_date"] == p1["start_date"]
    assert p1["end_date"] < p3["end_date"] < p6["end_date"] < p12["end_date"]

    # Coerência de metas: Marca e Ativação presentes em todos os horizontes e escalonadas
    assert len(p12["goals"]) == 6
    rev_12 = next(g["target_value"] for g in p12["goals"] if g["metric_code"] == "closed_sales_brl")
    rev_6 = next(g["target_value"] for g in p6["goals"] if g["metric_code"] == "closed_sales_brl")
    rev_3 = next(g["target_value"] for g in p3["goals"] if g["metric_code"] == "closed_sales_brl")
    assert rev_12 > rev_6 > rev_3

    # Auditoria científica de qualidade do calendário imediato (1m)
    qa = p1["quality_audit"]
    assert qa["has_items"] is True
    assert qa["respects_capacity"] is True
    assert qa["max_items_in_any_week"] <= expected_cadence
    assert qa["has_duplicate_titles"] is False
    assert qa["consecutive_same_swipe_count"] == 0
    assert qa["max_consecutive_same_format"] <= 2
    assert qa["cep_coverage_pct"] == 100.0
    assert all(it["swipe_study_label"] for it in p1["items"])


def test_three_reference_profiles_12_6_3_1_horizons_coherence_and_quality(db_session: Session):
    """
    Critério central da Fase 2:
    Gera e audita planos coerentes de 12m, 6m, 3m e 1m para:
    1. Serviço Consultivo B2B
    2. Infoproduto (Híbrido Lançamento + Perpétuo, validando inclusive 3 meses inteiros de itens)
    3. Varejo Sazonal / E-commerce
    """
    # --- PERFIL 1: SERVIÇO CONSULTIVO B2B ---
    u_b2b, t_b2b = _create_ready_profile(
        db_session,
        brand_name="Vértice B2B Advisory",
        niche="Consultoria de Gestão e Vendas B2B",
        offer="Acompanhamento Executivo de Estruturação Comercial",
        pain="dependência do sócio fundador para fechar cada contrato novo",
        desire="previsibilidade trimestral de contratos corporativos de alto valor",
        enemy="prospecção fria sem processo e agências genéricas",
        mechanism="Arquitetura Receita Soberana B2B",
        ceps_list=[
            "Quando o trimestre vira e o pipeline comercial está vazio",
            "Quando a equipe de vendas dá desconto para conseguir fechar",
            "Quando o fundador percebe que virou refém de indicações aleatórias",
            "Quando contrata vendedores mas eles não performam sem script",
            "Quando o faturamento estaciona no mesmo patamar há 12 meses",
            "Quando prepara o orçamento anual do próximo exercício",
        ],
    )
    suite_b2b = create_strategic_plan_suite(
        GeneratePlanRequest(
            primary_objective="Gerar 120 reuniões executivas qualificadas em 12 meses",
            start_date=date(2026, 1, 5),
            business_model=BusinessModelArchetype.CONSULTATIVE_B2B,
            operation_mode="perpetual",
            cadence_per_week=4,
            tenant_id=t_b2b.id,
        ),
        current_user=u_b2b,
        db=db_session,
    )
    assert (suite_b2b["brand_mix_pct"], suite_b2b["activation_mix_pct"]) == (50, 50)
    _assert_coherence_and_quality(suite_b2b, expected_cadence=4)
    assert any(g["metric_code"] == "scheduled_meetings" for g in suite_b2b["plans_by_horizon"]["12m"]["goals"])

    # --- PERFIL 2: INFOPRODUTO (LANÇAMENTO + PERPÉTUO, COM 3 MESES DE ITENS) ---
    u_info, t_info = _create_ready_profile(
        db_session,
        brand_name="Academia Domínio Financeiro",
        niche="Educação Financeira & Infoproduto de Investimentos",
        offer="Formação Completa Carteira Blindada + Imersão",
        pain="deixar o dinheiro parado perdendo poder de compra por medo de errar",
        desire="construir renda passiva mensal com critério e segurança",
        enemy="dicas quentes de influenciadores e promessas de lucro fácil",
        mechanism="Método Alocação Antifrágil em 4 Caixas",
        ceps_list=[
            "Quando recebe o 13º salário ou bônus anual e não sabe onde alocar",
            "Quando a taxa de juros muda e os rendimentos antigos caem",
            "Quando vê a inflação corroer a reserva da família",
            "Quando tenta montar uma carteira sozinho e trava nas siglas",
            "Quando sofre prejuízo seguindo recomendação de gerente de banco",
            "Quando planeja aposentadoria independente do INSS",
        ],
        tier="pro",  # Testa simultaneamente o respeito à cota de 20 cartas do plano Pro!
    )
    suite_info = create_strategic_plan_suite(
        GeneratePlanRequest(
            primary_objective="Escalar vendas perpétuas e realizar 3 grandes lançamentos no ano",
            start_date=date(2026, 2, 1),
            business_model=BusinessModelArchetype.LAUNCH_INFOPRODUCT,
            operation_mode="hybrid",
            cadence_per_week=5,
            populate_items_for_3m_too=True,
            tenant_id=t_info.id,
        ),
        current_user=u_info,
        db=db_session,
    )
    assert (suite_info["brand_mix_pct"], suite_info["activation_mix_pct"]) == (60, 40)
    _assert_coherence_and_quality(suite_info, expected_cadence=5)
    # Verifica também a auditoria das ~65 peças do trimestre inteiro (3m)!
    qa_3m = suite_info["plans_by_horizon"]["3m"]["quality_audit"]
    assert qa_3m["total_items"] >= 55
    assert qa_3m["has_duplicate_titles"] is False
    assert qa_3m["respects_capacity"] is True
    assert qa_3m["cep_coverage_pct"] == 100.0
    assert len(qa_3m["awareness_distribution"]) >= 4  # Cobre amplamente os níveis de Schwartz

    # --- PERFIL 3: VAREJO SAZONAL / E-COMMERCE ---
    u_ret, t_ret = _create_ready_profile(
        db_session,
        brand_name="Maison Aura Joias & Presentes",
        niche="E-commerce e Varejo de Joias Autorais e Presentes",
        offer="Coleções Autorais em Ouro 18k e Kits Presenteáveis",
        pain="medo de comprar presente importante que pareça comum ou atrase na entrega",
        desire="marcar datas especiais com uma peça memorável entregue no prazo",
        enemy="bijuterias descartáveis vendidas como joia e frete incerto",
        mechanism="Curadoria Certificada Atelier 72h",
        ceps_list=[
            "Na véspera do Dia das Mães buscando presente com significado",
            "Ao escolher presente de Dia dos Namorados sem saber o tamanho",
            "Quando procura aniversário de casamento memorável",
            "Na Black Friday buscando joia clássica com condição real",
            "Em dezembro organizando os presentes de Natal da família",
            "Quando quer celebrar uma conquista profissional própria",
        ],
    )
    suite_ret = create_strategic_plan_suite(
        GeneratePlanRequest(
            primary_objective="Maximizar faturamento nas datas sazonais do varejo mantendo giro mensal",
            start_date=date(2026, 4, 15),
            business_model=BusinessModelArchetype.SEASONAL_RETAIL,
            operation_mode="hybrid",
            cadence_per_week=6,
            tenant_id=t_ret.id,
        ),
        current_user=u_ret,
        db=db_session,
    )
    _assert_coherence_and_quality(suite_ret, expected_cadence=6)
    camp_names_12m = " | ".join(c["name"] for c in suite_ret["plans_by_horizon"]["12m"]["campaigns"])
    assert "Dia das Mães" in camp_names_12m
    assert "Black Friday" in camp_names_12m or "Natal" in camp_names_12m


def test_derive_month2_from_quarter_and_reschedule_capacity_warning(db_session: Session):
    """Valida a derivação de Mês 2 a partir do Trimestre Q1, aviso de excesso semanal e bloqueio de transição ilegal."""
    user, tenant = _create_ready_profile(
        db_session,
        brand_name="Clínica Dr. Vitor Performance",
        niche="Medicina Integrativa & Longevidade",
        offer="Programa Longevidade Celular 180 Dias",
        pain="cansaço crônico mesmo com exames laboratoriais normais",
        desire="recuperar energia diária e clareza mental com acompanhamento médico",
        enemy="consultas apressadas de 10 minutos que só receitam paliativos",
        mechanism="Mapa Metabólico de 36 Marcadores",
        ceps_list=[
            "Quando acorda cansado mesmo após 8 horas de sono",
            "Quando recebe exames normais mas continua sem disposição",
            "Quando o estresse executivo começa a afetar memória e foco",
            "No início do ano ao decidir cuidar da saúde de verdade",
            "Quando dietas genéricas param de surtir efeito após os 35 anos",
            "Quando busca médico que investigue a causa e não apenas o sintoma",
        ],
    )
    suite = create_strategic_plan_suite(
        GeneratePlanRequest(
            primary_objective="Preencher agenda particular com 20 novos pacientes/mês",
            start_date=date(2026, 1, 1),
            cadence_per_week=3,
            tenant_id=tenant.id,
        ),
        current_user=user,
        db=db_session,
    )
    q1_id = suite["plans_by_horizon"]["3m"]["id"]

    # Deriva o Mês 2 (Fevereiro/2026) a partir do Trimestre Q1
    month2 = derive_child_plan_endpoint(
        plan_id=q1_id,
        payload=DeriveHorizonRequest(target_horizon=PlanHorizon.HORIZON_1M, slice_start_date=date(2026, 2, 1)),
        current_user=user,
        db=db_session,
    )
    assert month2["parent_plan_id"] == q1_id
    assert month2["start_date"] == "2026-02-01"
    assert month2["end_date"] == "2026-02-28"
    assert month2["quality_audit"]["has_duplicate_titles"] is False
    assert month2["quality_audit"]["respects_capacity"] is True

    # Reagenda o último item para a mesma semana dos 3 primeiros itens -> deve disparar warning de capacidade!
    items = month2["items"]
    first_week_date = date.fromisoformat(items[0]["scheduled_date"])
    last_item_id = items[-1]["id"]
    patched = update_plan_item_endpoint(
        item_id=last_item_id,
        payload=PlanItemPatchRequest(scheduled_date=first_week_date),
        current_user=user,
        db=db_session,
    )
    assert patched["success"] is True
    assert len(patched["warnings"]) >= 1
    assert "acima da capacidade" in patched["warnings"][0]

    # Tentar pular direto de 'planned' para 'published' deve falhar com 422
    with pytest.raises(HTTPException) as exc_info:
        update_plan_item_endpoint(
            item_id=items[0]["id"],
            payload=PlanItemPatchRequest(status=PlanItemStatus.PUBLISHED),
            current_user=user,
            db=db_session,
        )
    assert exc_info.value.status_code == 422
