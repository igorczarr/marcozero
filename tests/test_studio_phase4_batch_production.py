"""
MARCO ZERO — Testes Automatizados da Fase 4 (Esteira de Produção em Lote Semanal).

Valida o critério de saída oficial da Fase 4:
1. Agrupamento semanal da fila de produção (`/api/studio/production/plans/{id}/queue`).
2. Geração de lote semanal (`/batch-generate`) produzindo todas as 6 peças da semana de uma só vez
   com Roteiro em blocos (Módulo 3), Legenda Oficial rastreada e Direção de Arte com Ativos Distintivos.
3. Edição sequencial sem sair da fila (`/items/{id}/draft`) passando pelos estados:
   `planned -> drafting -> in_review -> approved -> scheduled -> ready_monitoring -> published`.
4. Transição em lote da semana inteira (`/batch-status`) aprovando e ativando monitoramento de todas as peças.
"""
import uuid
from datetime import date

import pytest
from sqlalchemy.orm import Session

from database.billing_models import AccountEntitlement
from database.connection import SessionLocal, engine
from database.models import ClientBriefing, PersonaStudy, Tenant, User
from database.studio_v3_models import ensure_studio_v3_schema
from modules.studio import PlanItemStatus
from routers.content_studio import get_studio_attribution
from routers.studio_plans import GeneratePlanRequest, create_strategic_plan_suite
from routers.studio_production import (
    BatchGenerateRequest,
    BatchStatusTransitionRequest,
    QueueItemDraftUpdate,
    batch_generate_week_endpoint,
    batch_transition_status_endpoint,
    get_production_queue_endpoint,
    update_queue_item_draft_endpoint,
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


def _setup_batch_tenant(db: Session):
    tag = uuid.uuid4().hex[:8]
    user = User(email=f"f4_{tag}@test.com", hashed_password="pw", role="client", name="Produtor Lote F4")
    db.add(user)
    db.flush()

    tenant = Tenant(
        owner_id=user.id,
        name=f"Instituto Escala F4 {tag}",
        social_handle=f"@escala_f4_{tag}",
        niche="Mentoria & Educação Executiva",
    )
    db.add(tenant)
    db.flush()

    ent = AccountEntitlement(user_id=user.id, tenant_id=tenant.id, tier="consultoria_anual", billing_status="active")
    briefing = ClientBriefing(
        tenant_id=tenant.id,
        project_name=tenant.name,
        niche=tenant.niche,
        answers={
            "identificacao": {"brand_name": tenant.name, "niche": tenant.niche},
            "modelo_negocio": {
                "offer_description": "Mentoria Gestão Previsível 12M",
                "tangible_result": "dobrar margem líquida com equipe autogerenciável",
            },
            "mecanismo_unico": {
                "differentiation": "Sistema Rituais de Gestão Semanal",
                "common_enemy": "microgerenciamento exaustivo do fundador",
            },
            "comprador": {"problem_solved": "agenda tomada por incêndios operacionais diários"},
        },
        brand_colors=["#261810", "#C7A96F", "#FAF8F4"],
        brand_typography={"primary": "Abhaya Libre", "secondary": "Inter"},
    )
    study = PersonaStudy(
        tenant_id=tenant.id,
        study_name="PRISMA · Instituto Escala",
        platforms_config={"method": "PRISMA"},
        status="complete",
        synthesis_result={
            "briefing_summary": {"study_name": tenant.name, "business_type": tenant.niche},
            "fase_p": {"commercial_bottleneck": "Falta de cadência consistente de conteúdo de conversão"},
            "fase_i": {"segments": [{"segment_name": "Empresário", "anxieties": "incêndios operacionais"}]},
            "fase_s": {
                "positioning_options": [
                    {
                        "name": "Rituais de Gestão",
                        "thesis": "Liberdade do fundador nasce de rituais claros, não de trabalhar 14h.",
                        "right_to_win": "Sistema Rituais de Gestão Semanal",
                    }
                ],
                "category_entry_points": [
                    {"cep": "Quando tira férias e a empresa trava sem o dono", "trigger": "caos", "mental_availability": tenant.name},
                    {"cep": "Quando promove um técnico a líder e ele se perde", "trigger": "gestão", "mental_availability": tenant.name},
                    {"cep": "Quando fatura bem mas não vê cor do lucro", "trigger": "margem", "mental_availability": tenant.name},
                    {"cep": "Quando passa a segunda-feira apagando incêndio", "trigger": "rotina", "mental_availability": tenant.name},
                    {"cep": "Quando perde talentos por falta de clareza de metas", "trigger": "equipe", "mental_availability": tenant.name},
                    {"cep": "Quando planeja abrir segunda unidade com segurança", "trigger": "expansão", "mental_availability": tenant.name},
                ],
            },
            "fase_m": {"editorial_territories": [{"name": "Rituais de Liderança", "hook": "O erro da segunda-feira", "angle": "Método"}]},
        },
    )
    db.add_all([ent, briefing, study])
    db.commit()
    return user, tenant


def test_phase4_produce_full_week_batch_without_leaving_queue(db_session: Session):
    """Produz, edita, revisa, aprova e ativa o monitoramento de uma semana inteira (6 peças) na fila."""
    user, tenant = _setup_batch_tenant(db_session)

    # 1. Gera plano com 6 peças/semana começando numa segunda-feira (02/03/2026)
    suite = create_strategic_plan_suite(
        GeneratePlanRequest(
            primary_objective="Formar 4 turmas executivas no ano",
            start_date=date(2026, 3, 2),
            cadence_per_week=6,
            tenant_id=tenant.id,
        ),
        current_user=user,
        db=db_session,
    )
    plan_1m_id = suite["plans_by_horizon"]["1m"]["id"]

    # 2. Inspeciona a fila inicial antes da geração do lote
    initial_q = get_production_queue_endpoint(plan_id=plan_1m_id, week_monday=None, current_user=user, db=db_session)
    assert len(initial_q["weeks"]) >= 4
    week1_mon = date.fromisoformat(initial_q["weeks"][0]["week_monday"])
    assert initial_q["weeks"][0]["total_items"] == 6
    assert initial_q["weeks"][0]["drafted_count"] == 0

    # 3. Gera o LOTE SEMANAL completo (6 peças confeccionadas de uma vez!)
    batch_res = batch_generate_week_endpoint(
        plan_id=plan_1m_id,
        payload=BatchGenerateRequest(week_monday=week1_mon, regenerate=False),
        current_user=user,
        db=db_session,
    )
    assert batch_res["success"] is True
    assert batch_res["crafted_count"] == 6
    assert len(batch_res["queue"]) == 6

    for q_item in batch_res["queue"]:
        assert q_item["status"] == "drafting"
        assert q_item["tracking_code"].startswith("MZ-")
        assert q_item["stage_progress"]["script_ready"] is True
        assert q_item["stage_progress"]["caption_ready"] is True
        assert q_item["stage_progress"]["art_ready"] is True
        assert len(q_item["draft"]["blocks"]) >= 3
        assert len(q_item["draft"]["caption_hook"]) >= 10
        assert "#261810" in q_item["draft"]["art_brief"]["palette"]

    # 4. Edita e percorre os estados da Peça #1 na bancada sequencial
    first_id = batch_res["queue"][0]["item_id"]
    rev = update_queue_item_draft_endpoint(
        item_id=first_id,
        payload=QueueItemDraftUpdate(
            caption_hook="Se sua empresa para quando você desliga o celular por 48h, o problema não é sua equipe.",
            review_notes="Gancho refinado para decisores B2B.",
            target_status=PlanItemStatus.IN_REVIEW,
        ),
        current_user=user,
        db=db_session,
    )
    assert rev["item"]["status"] == "in_review"
    assert rev["item"]["draft"]["review_notes"] == "Gancho refinado para decisores B2B."

    appr = update_queue_item_draft_endpoint(
        item_id=first_id,
        payload=QueueItemDraftUpdate(target_status=PlanItemStatus.APPROVED),
        current_user=user,
        db=db_session,
    )
    assert appr["item"]["status"] == "approved"
    assert appr["item"]["stage_progress"]["review_approved"] is True

    sched = update_queue_item_draft_endpoint(
        item_id=first_id,
        payload=QueueItemDraftUpdate(target_status=PlanItemStatus.SCHEDULED),
        current_user=user,
        db=db_session,
    )
    assert sched["item"]["status"] == "scheduled"

    # 5. Aprova e coloca TODAS as 6 peças da Semana 1 em monitoramento (`ready_monitoring`) em lote!
    week_ids = [q["item_id"] for q in batch_res["queue"]]
    batch_transition_status_endpoint(
        plan_id=plan_1m_id,
        payload=BatchStatusTransitionRequest(item_ids=week_ids, target_status=PlanItemStatus.APPROVED),
        current_user=user,
        db=db_session,
    )
    mon_batch = batch_transition_status_endpoint(
        plan_id=plan_1m_id,
        payload=BatchStatusTransitionRequest(item_ids=week_ids, target_status=PlanItemStatus.READY_MONITORING),
        current_user=user,
        db=db_session,
    )
    assert mon_batch["updated_count"] == 6
    assert all(it["status"] == "ready_monitoring" for it in mon_batch["items"])

    # 6. Confirma que as 6 peças da semana já estão ativas no Radar à Espreita!
    attr = get_studio_attribution(current_user=user, db=db_session)
    assert attr["summary"]["watching_count"] >= 6
