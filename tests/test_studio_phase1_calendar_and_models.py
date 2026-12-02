"""
MARCO ZERO — Testes Automatizados da Fase 1 (Modelo de Dados, Datas Móveis, Calendário 12m e Ciclos de Venda).

Cobre integralmente os entregáveis e o critério de saída da Fase 1:
1. Migração PostgreSQL das 8 tabelas `studio_*` / `workspace_members` + coluna `content_assets.plan_item_id`.
2. Hierarquia relacional `12m -> 6m -> 3m -> 1m`, metas, campanhas, itens, snapshots e pedidos de aprovação.
3. Cálculo determinístico de datas móveis (Páscoa, Carnaval, Dia das Mães, Dia dos Pais, Black Friday real
   inclusive em anos com 5 sextas-feiras em novembro como 2024 e 2030, e Cyber Monday).
4. Critério de saída: dado um nicho e uma data inicial (inclusive com virada de ano 2026->2027),
   o sistema devolve o calendário comercial de 12 meses filtrado corretamente com janelas de preparação.
5. Biblioteca dos 6 ciclos de venda (`consultivo`, `perpetuo`, `lancamento_semente`, `lancamento_classico`,
   `recorrencia`, `sazonal`) com agendamento prospectivo (`start`) e retroativo (`open_cart`, `event_end`).
6. Rotas da API `/api/studio/calendar/*`, datas próprias do cliente, acesso por membro de equipe e governança Admin.
"""
import hashlib
import uuid
from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from database.connection import SessionLocal, engine
from database.marco_zero_models import ContentAsset
from database.models import Tenant, User
from database.studio_v3_models import (
    StudioApprovalRequest,
    StudioCampaign,
    StudioMetricSnapshot,
    StudioPlan,
    StudioPlanGoal,
    StudioPlanItem,
    WorkspaceMember,
    ensure_studio_v3_schema,
)
from modules.studio import (
    BusinessModelArchetype,
    CampaignPhase,
    PlanHorizon,
    build_commercial_calendar_window,
    compute_easter_sunday,
    instantiate_sales_cycle_schedule,
    list_sales_cycles,
    recommend_sales_cycle_for_business,
    resolve_movable_rule,
)
from routers.studio_calendar import (
    AdminCalendarEventPayload,
    CustomCalendarEventCreate,
    admin_create_official_event,
    create_tenant_custom_event,
    delete_tenant_custom_event,
    get_commercial_calendar_window,
    get_sales_cycles_catalog,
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


def test_studio_v3_database_migration_and_hierarchical_relations(db_session: Session):
    """Valida a persistência completa das entidades da Fase 1 e o vínculo `ContentAsset.plan_item_id`."""
    tag = uuid.uuid4().hex[:8]
    owner = User(email=f"f1_owner_{tag}@test.com", hashed_password="pw", role="client", name="Owner F1")
    copywriter = User(email=f"f1_copy_{tag}@test.com", hashed_password="pw", role="client", name="Copywriter F1")
    db_session.add_all([owner, copywriter])
    db_session.flush()

    tenant = Tenant(
        owner_id=owner.id,
        name=f"Marca Fase 1 {tag}",
        social_handle=f"@marca_f1_{tag}",
        niche="Consultoria Empresarial B2B",
    )
    db_session.add(tenant)
    db_session.flush()

    # Membro de equipe (Modo Agência)
    member = WorkspaceMember(
        tenant_id=tenant.id,
        user_id=copywriter.id,
        role="copywriter",
        invited_by=owner.id,
    )
    db_session.add(member)

    # Hierarquia 12m -> 6m -> 3m -> 1m
    plan_12m = StudioPlan(
        tenant_id=tenant.id,
        horizon=PlanHorizon.HORIZON_12M.value,
        title="Plano Mestre 12 Meses",
        business_model=BusinessModelArchetype.CONSULTATIVE_B2B.value,
        primary_objective="Gerar 120 diagnósticos qualificados no ano",
        cadence_per_week=5,
        start_date=date(2026, 1, 1),
        end_date=date(2026, 12, 31),
        brand_mix_pct=50,
        activation_mix_pct=50,
        created_by=owner.id,
    )
    db_session.add(plan_12m)
    db_session.flush()

    plan_6m = StudioPlan(
        tenant_id=tenant.id,
        parent_plan_id=plan_12m.id,
        horizon=PlanHorizon.HORIZON_6M.value,
        title="Plano Semestral S1",
        business_model=BusinessModelArchetype.CONSULTATIVE_B2B.value,
        primary_objective="Consolidar série autoral e 60 diagnósticos",
        cadence_per_week=5,
        start_date=date(2026, 1, 1),
        end_date=date(2026, 6, 30),
        brand_mix_pct=50,
        activation_mix_pct=50,
    )
    db_session.add(plan_6m)
    db_session.flush()

    plan_3m = StudioPlan(
        tenant_id=tenant.id,
        parent_plan_id=plan_6m.id,
        horizon=PlanHorizon.HORIZON_3M.value,
        title="Plano Trimestral Q1",
        business_model=BusinessModelArchetype.CONSULTATIVE_B2B.value,
        primary_objective="30 diagnósticos no Q1",
        cadence_per_week=5,
        start_date=date(2026, 1, 1),
        end_date=date(2026, 3, 31),
        brand_mix_pct=50,
        activation_mix_pct=50,
    )
    db_session.add(plan_3m)
    db_session.flush()

    plan_1m = StudioPlan(
        tenant_id=tenant.id,
        parent_plan_id=plan_3m.id,
        horizon=PlanHorizon.HORIZON_1M.value,
        title="Plano Imediato Janeiro",
        business_model=BusinessModelArchetype.CONSULTATIVE_B2B.value,
        primary_objective="10 diagnósticos em janeiro",
        cadence_per_week=5,
        start_date=date(2026, 1, 1),
        end_date=date(2026, 1, 31),
        brand_mix_pct=50,
        activation_mix_pct=50,
    )
    db_session.add(plan_1m)
    db_session.flush()

    goal = StudioPlanGoal(
        plan_id=plan_12m.id,
        tenant_id=tenant.id,
        metric_code="scheduled_meetings",
        family="activation",
        label="Diagnósticos Agendados",
        target_value=120.0,
        current_value=14.0,
        unit="count",
    )
    campaign = StudioCampaign(
        plan_id=plan_1m.id,
        tenant_id=tenant.id,
        name="Sprint Executivo Q1",
        campaign_type="authority_sprint",
        sales_cycle_code="consultivo",
        start_date=date(2026, 1, 1),
        end_date=date(2026, 1, 30),
    )
    db_session.add_all([goal, campaign])
    db_session.flush()

    item = StudioPlanItem(
        plan_id=plan_1m.id,
        campaign_id=campaign.id,
        tenant_id=tenant.id,
        scheduled_date=date(2026, 1, 6),
        slot_order=1,
        channel="instagram",
        format="carrossel",
        role_family="brand",
        content_tier="hub",
        campaign_phase="warmup",
        awareness_stage="problem_aware",
        cialdini_lever="authority",
        cep_trigger="Quando o faturamento cresce mas o lucro líquido encolhe",
        pillar_name="Diagnóstico Operacional",
        title="Por que dobrar vendas sem processo quebra empresas B2B",
        target_kpi="saves_per_reach_pct",
        assigned_to_user_id=copywriter.id,
    )
    db_session.add(item)
    db_session.flush()

    asset = ContentAsset(
        tenant_id=tenant.id,
        plan_item_id=item.id,
        title=item.title,
        channel="instagram",
        format="carrossel",
        status="draft",
        hook="Sua empresa fatura mais do que no ano passado, mas sobra menos caixa?",
        body="Slide 1 ... Slide 12",
        cta="Comente DIAGNOSTICO",
    )
    db_session.add(asset)
    db_session.flush()

    snap = StudioMetricSnapshot(
        tenant_id=tenant.id,
        plan_id=plan_1m.id,
        plan_item_id=item.id,
        content_asset_id=asset.id,
        snapshot_date=date(2026, 1, 10),
        source="apify_radar",
        metrics_payload={"reach": 4200, "saves_per_reach_pct": 4.8},
    )
    approval = StudioApprovalRequest(
        tenant_id=tenant.id,
        plan_id=plan_1m.id,
        plan_item_id=item.id,
        content_asset_id=asset.id,
        public_token_hash=hashlib.sha256(f"tok_{tag}".encode()).hexdigest(),
        reviewer_name="Diretor Cliente",
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        created_by=owner.id,
    )
    db_session.add_all([snap, approval])
    db_session.flush()

    assert plan_1m.parent_plan.id == plan_3m.id
    assert plan_3m.parent_plan.id == plan_6m.id
    assert plan_6m.parent_plan.id == plan_12m.id
    assert asset.plan_item.id == item.id
    assert len(item.content_assets) == 1
    assert len(item.metric_snapshots) == 1
    assert len(item.approval_requests) == 1


def test_movable_brazilian_dates_precision_across_years():
    """Valida Páscoa, Carnaval, Dia das Mães, Dia dos Pais, Black Friday e Cyber Monday em múltiplos anos."""
    # 2026 (ano corrente de referência)
    assert compute_easter_sunday(2026) == date(2026, 4, 5)
    assert resolve_movable_rule("easter_offset:-47", 2026) == date(2026, 2, 17)  # Terça de Carnaval 2026
    assert resolve_movable_rule("nth_weekday:5:6:2", 2026) == date(2026, 5, 10)  # Dia das Mães 2026
    assert resolve_movable_rule("nth_weekday:8:6:2", 2026) == date(2026, 8, 9)   # Dia dos Pais 2026
    assert resolve_movable_rule("after_nth_weekday:11:3:4:1", 2026) == date(2026, 11, 27)  # Black Friday 2026
    assert resolve_movable_rule("after_nth_weekday:11:3:4:4", 2026) == date(2026, 11, 30)  # Cyber Monday 2026

    # 2024 e 2030: anos em que 1º de novembro cai numa sexta-feira!
    # A 4ª quinta-feira (Thanksgiving) é dia 28/11, portanto a Black Friday REAL é 29/11 (5ª sexta-feira).
    assert resolve_movable_rule("after_nth_weekday:11:3:4:1", 2024) == date(2024, 11, 29)
    assert resolve_movable_rule("after_nth_weekday:11:3:4:1", 2030) == date(2030, 11, 29)

    # 2027
    assert compute_easter_sunday(2027) == date(2027, 3, 28)
    assert resolve_movable_rule("easter_offset:-47", 2027) == date(2027, 2, 9)
    assert resolve_movable_rule("after_nth_weekday:11:3:4:1", 2027) == date(2027, 11, 26)


def test_commercial_calendar_12_months_niche_filtering_and_year_rollover(db_session: Session):
    """
    Critério de saída oficial da Fase 1:
    Dado um nicho e uma data inicial, devolve o calendário comercial correto para 12 meses.
    """
    # 1. Nicho Saúde (ano fechado 2026)
    saude_cal = build_commercial_calendar_window(
        db_session,
        niche="Clínica de Medicina Integrativa & Longevidade",
        start_date=date(2026, 1, 1),
        months=12,
    )
    saude_slugs = {e["slug"] for e in saude_cal["events"]}
    assert saude_cal["end_date"] == "2026-12-31"
    assert len(saude_cal["events_by_month"]) == 12
    assert "janeiro-branco-saude-mental" in saude_slugs
    assert "dia-mundial-da-saude" in saude_slugs
    assert "outubro-rosa-saude" in saude_slugs
    assert "dia-do-medico" in saude_slugs
    # Não deve vazar datas estritamente jurídicas ou de IRPF contábil para clínica médica
    assert "mes-da-advocacia" not in saude_slugs
    assert "temporada-irpf-abertura" not in saude_slugs

    # 2. Nicho Consultoria B2B (não deve receber Páscoa comercial nem Dia das Crianças)
    b2b_cal = build_commercial_calendar_window(
        db_session,
        niche="Consultoria de Gestão e Vendas B2B",
        start_date=date(2026, 1, 1),
        months=12,
    )
    b2b_slugs = {e["slug"] for e in b2b_cal["events"]}
    assert "fechamento-q1" in b2b_slugs
    assert "planejamento-orcamentario-ano-seguinte" in b2b_slugs
    assert "dia-do-empreendedor" in b2b_slugs
    assert "dia-das-criancas" not in b2b_slugs
    assert "pascoa" not in b2b_slugs

    # 3. Virada de ano (26/11/2026 -> 25/11/2027) para E-commerce / Varejo + alerta imediato de Black Friday
    varejo_rollover = build_commercial_calendar_window(
        db_session,
        niche="Loja e E-commerce de Moda Feminina",
        start_date=date(2026, 11, 26),
        months=12,
    )
    assert varejo_rollover["start_date"] == "2026-11-26"
    assert varejo_rollover["end_date"] == "2027-11-25"
    # Black Friday 2026 é 27/11/2026 -> em 26/11/2026 já deve disparar alerta imediato de preparação!
    alert_slugs = {a["slug"] for a in varejo_rollover["immediate_prep_alerts"]}
    assert "black-friday" in alert_slugs
    # E deve conter Dia das Mães de 2027 (09/05/2027) resolvido no ano seguinte!
    maes_2027 = [e for e in varejo_rollover["events"] if e["slug"] == "dia-das-maes"]
    assert len(maes_2027) == 1
    assert maes_2027[0]["event_date"] == "2027-05-09"


def test_sales_cycles_library_and_backward_anchor_scheduling():
    """Valida todos os 6 ciclos de venda e os 3 modos de ancoragem (`start`, `open_cart`, `event_end`)."""
    cycles = list_sales_cycles()
    codes = {c["code"] for c in cycles}
    assert codes == {
        "consultivo",
        "perpetuo",
        "lancamento_semente",
        "lancamento_classico",
        "recorrencia",
        "sazonal",
    }

    assert recommend_sales_cycle_for_business(BusinessModelArchetype.CONSULTATIVE_B2B)["code"] == "consultivo"
    assert recommend_sales_cycle_for_business(BusinessModelArchetype.LAUNCH_INFOPRODUCT)["code"] == "lancamento_classico"

    # Lançamento Clássico ancorado na abertura de carrinho da Black Friday (27/11/2026):
    # Fases antes de open_cart somam 14 (warmup) + 7 (educate) + 7 (prove) = 28 dias -> início exato em 30/10/2026!
    plf_sched = instantiate_sales_cycle_schedule(
        "lancamento_classico",
        anchor_date=date(2026, 11, 27),
        anchor_mode="open_cart",
    )
    assert plf_sched["start_date"] == "2026-10-30"
    assert plf_sched["total_duration_days"] == 42
    open_phase = next(p for p in plf_sched["phases_schedule"] if p["phase"] == CampaignPhase.OPEN_CART.value)
    assert open_phase["start_date"] == "2026-11-27"
    assert (open_phase["brand_pct"], open_phase["activation_pct"]) == (30, 70)

    # Verifica contiguidade perfeita sem buracos nem sobreposição entre fases
    phases = plf_sched["phases_schedule"]
    for i in range(len(phases) - 1):
        curr_end = date.fromisoformat(phases[i]["end_date"])
        next_start = date.fromisoformat(phases[i + 1]["start_date"])
        assert next_start == curr_end + timedelta(days=1)

    # Campanha Sazonal ancorada no encerramento do Dia das Mães 2026 (10/05/2026):
    sazonal_sched = instantiate_sales_cycle_schedule(
        "sazonal",
        anchor_date=date(2026, 5, 10),
        anchor_mode="event_end",
    )
    close_phase = next(p for p in sazonal_sched["phases_schedule"] if p["phase"] == CampaignPhase.CLOSE_CART.value)
    assert close_phase["end_date"] == "2026-05-10"


def test_calendar_api_custom_events_workspace_member_and_admin_governance(db_session: Session):
    """Valida criação/remoção de datas próprias do cliente, acesso de equipe e bloqueio de não-admin na base global."""
    tag = uuid.uuid4().hex[:8]
    owner = User(email=f"cal_owner_{tag}@test.com", hashed_password="pw", role="client", name="Cliente Autônomo")
    strategist = User(email=f"cal_strat_{tag}@test.com", hashed_password="pw", role="client", name="Estrategista Agência")
    admin_user = User(email=f"cal_admin_{tag}@test.com", hashed_password="pw", role="admin", name="Admin MZ")
    db_session.add_all([owner, strategist, admin_user])
    db_session.flush()

    tenant = Tenant(
        owner_id=owner.id,
        name=f" Mentoria Alpha {tag}",
        social_handle=f"@alpha_{tag}",
        niche="Educação & Mentoria de Carreira",
    )
    db_session.add(tenant)
    db_session.flush()

    db_session.add(
        WorkspaceMember(tenant_id=tenant.id, user_id=strategist.id, role="strategist", invited_by=owner.id)
    )
    db_session.commit()

    # Estrategista convidado cria evento personalizado para o cliente
    created = create_tenant_custom_event(
        CustomCalendarEventCreate(
            title="Imersão Presencial Alpha SP",
            event_date=date(2026, 9, 19),
            recurring_annually=False,
            duration_days=2,
            prep_days_before=45,
            tenant_id=tenant.id,
        ),
        current_user=strategist,
        db=db_session,
    )
    assert created["success"] is True
    custom_id = created["event"]["id"]

    # Janela de 12 meses devolve o evento próprio do cliente junto às datas do nicho
    win = get_commercial_calendar_window(
        start_date=date(2026, 1, 1),
        months=12,
        niche=None,
        tenant_id=tenant.id,
        muted_slugs=None,
        include_all_niches=False,
        current_user=strategist,
        db=db_session,
    )
    assert any(ev["event_id"] == custom_id and ev["is_custom"] is True for ev in win["events"])

    # Usuário comum NÃO pode criar evento na base global Marco Zero
    with pytest.raises(HTTPException) as exc_info:
        admin_create_official_event(
            AdminCalendarEventPayload(
                title="Evento Tentativa Invasão",
                fixed_month=7,
                fixed_day=20,
            ),
            current_user=owner,
            db=db_session,
        )
    assert exc_info.value.status_code == 403

    # Admin Marco Zero consegue criar evento oficial na base global
    adm_res = admin_create_official_event(
        AdminCalendarEventPayload(
            slug=f"semana-ia-aplicada-{tag}",
            title="Semana Nacional de IA Aplicada",
            fixed_month=7,
            fixed_day=22,
            prep_days_before=21,
            target_niches=["b2b_consultoria"],
        ),
        current_user=admin_user,
        db=db_session,
    )
    assert adm_res["success"] is True

    # Simulação de ciclo via endpoint
    cat = get_sales_cycles_catalog(
        cycle_code="perpetuo",
        anchor_date=date(2026, 3, 1),
        anchor_mode="start",
        current_user=owner,
    )
    assert cat["total"] == 6
    assert cat["simulated_schedule"]["total_duration_days"] == 28

    # Remove evento personalizado
    del_res = delete_tenant_custom_event(custom_id, tenant_id=tenant.id, current_user=owner, db=db_session)
    assert del_res["success"] is True
