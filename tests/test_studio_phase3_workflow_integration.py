"""
MARCO ZERO — Teste Integrado Ponta a Ponta da Fase 3 (Assistente -> 4 Horizontes -> Reagendamento -> Produção Vinculada).

Valida:
1. Pré-voo do Assistente de 5 Perguntas (`/api/studio/plans/context`).
2. Criação completa dos 4 horizontes (`12m -> 6m -> 3m -> 1m`) em uma única operação.
3. Reagendamento Drag-and-Drop (`/api/studio/plans/items/{id}`) validando avisos de capacidade e fadiga de formato.
4. Confecção de um `StudioPlanItem` na aba Produção e conclusão com `/api/content/mark-ready`,
   confirmando que `ContentAsset.plan_item_id` é gravado e `StudioPlanItem.status` avança para `ready_monitoring`.
"""
import uuid
from datetime import date

import pytest
from sqlalchemy.orm import Session

from database.billing_models import AccountEntitlement
from database.connection import SessionLocal, engine
from database.marco_zero_models import ContentAsset
from database.models import ClientBriefing, PersonaStudy, Tenant, User
from database.studio_v3_models import StudioPlanItem, ensure_studio_v3_schema
from routers.content_studio import (
    ApplyTemplateRequest,
    MarkReadyRequest,
    apply_studio_template,
    mark_content_ready_and_watch,
)
from routers.studio_plans import (
    GeneratePlanRequest,
    PlanItemPatchRequest,
    create_strategic_plan_suite,
    get_plan_detail_by_id,
    get_planning_wizard_context,
    update_plan_item_endpoint,
)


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
):
    tag = uuid.uuid4().hex[:8]
    user = User(email=f"f3_{tag}@test.com", hashed_password="pw", role="client", name=f"User {brand_name}")
    db.add(user)
    db.flush()

    tenant = Tenant(owner_id=user.id, name=brand_name, social_handle=f"@f3_{tag}", niche=niche)
    db.add(tenant)
    db.flush()

    ent = AccountEntitlement(user_id=user.id, tenant_id=tenant.id, tier="consultoria_anual", billing_status="active")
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
    )
    study = PersonaStudy(
        tenant_id=tenant.id,
        study_name=f"PRISMA · {brand_name}",
        platforms_config={"method": "PRISMA"},
        status="complete",
        synthesis_result={
            "briefing_summary": {"study_name": brand_name, "business_type": niche},
            "fase_p": {"commercial_bottleneck": f"Gargalo em {niche}"},
            "fase_i": {"segments": [{"segment_name": "Decisor", "anxieties": pain}]},
            "fase_s": {
                "positioning_options": [{"name": mechanism, "thesis": f"{mechanism} supera {enemy}.", "right_to_win": mechanism}],
                "category_entry_points": [{"cep": c, "trigger": pain, "mental_availability": brand_name} for c in ceps_list],
            },
            "fase_m": {"editorial_territories": [{"name": "Autoridade", "hook": "Gancho", "angle": "Tese"}]},
        },
    )
    db.add_all([ent, briefing, study])
    db.commit()
    return user, tenant


@pytest.fixture
def db_session():
    ensure_studio_v3_schema(engine, force=True)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


def test_phase3_end_to_end_wizard_calendar_dragdrop_and_linked_production(db_session: Session):
    user, tenant = _create_ready_profile(
        db_session,
        brand_name="Atelier Estratégia Fase 3",
        niche="Consultoria de Branding e Posicionamento B2B",
        offer="Programa Posicionamento Soberano 90D",
        pain="ser comparado por preço com concorrentes tecnicamente inferiores",
        desire="ser reconhecido como primeira escolha indiscutível na categoria",
        enemy="conteúdo raso de tendências passageiras",
        mechanism="Sistema de Território Único",
        ceps_list=[
            "Quando perde uma proposta comercial para um concorrente mais barato",
            "Quando percebe que o perfil parece igual ao de todo o mercado",
            "Quando lança uma oferta nova e recebe poucos interessados",
            "Quando decide reposicionar a marca para subir o ticket",
            "Quando precisa alinhar o discurso comercial dos sócios",
            "Quando planeja a estratégia anual de crescimento",
        ],
    )

    # 1. Contexto do Assistente de 5 Passos
    wiz_ctx = get_planning_wizard_context(tenant_id=tenant.id, current_user=user, db=db_session)
    assert wiz_ctx["prisma_ready"] is True
    assert len(wiz_ctx["ceps"]) >= 6

    # 2. Gera Plano Completo (12m -> 6m -> 3m -> 1m)
    suite = create_strategic_plan_suite(
        GeneratePlanRequest(
            primary_objective="Consolidar posicionamento premium e gerar 100 propostas qualificadas",
            start_date=date(2026, 3, 2),
            cadence_per_week=4,
            tenant_id=tenant.id,
        ),
        current_user=user,
        db=db_session,
    )
    plan_1m_id = suite["plans_by_horizon"]["1m"]["id"]
    detail_1m = get_plan_detail_by_id(plan_id=plan_1m_id, tenant_id=tenant.id, current_user=user, db=db_session)
    assert len(detail_1m["items"]) >= 12

    # 3. Força 3 peças seguidas com mesmo formato para validar o alerta de fadiga de formato no Drag-and-Drop
    it0, it1, it2 = detail_1m["items"][0], detail_1m["items"][1], detail_1m["items"][2]
    update_plan_item_endpoint(it0["id"], PlanItemPatchRequest(format="reels"), current_user=user, db=db_session)
    update_plan_item_endpoint(it1["id"], PlanItemPatchRequest(format="reels"), current_user=user, db=db_session)
    res_fatigue = update_plan_item_endpoint(it2["id"], PlanItemPatchRequest(format="reels"), current_user=user, db=db_session)
    assert any("Fadiga de formato" in w for w in res_fatigue["warnings"])

    # 4. Abre o 1º item na aba Produção, aplica modelo do Swipe File e marca como Pronto vinculando `plan_item_id`
    applied = apply_studio_template(
        ApplyTemplateRequest(
            title=it0["title"],
            format="Reels",
            pillar=it0["pillar_name"],
            content_template_id="carta_01_bifurcacao",
            caption_template_id="legenda_01_contraste",
            swipe_letter_id=f"db-{it0['swipe_library_item_id']}" if it0["swipe_library_item_id"] else None,
        ),
        current_user=user,
        db=db_session,
    )
    assert applied["success"] is True

    ready = mark_content_ready_and_watch(
        MarkReadyRequest(
            plan_item_id=it0["id"],
            title=it0["title"],
            format="Reels",
            pillar=it0["pillar_name"],
            content_template_id="carta_01_bifurcacao",
            caption_template_id="legenda_01_contraste",
            script_blocks=applied["content"]["blocks"],
            assembled_script="Cena 1...\nCena 2...",
            caption_hook=applied["caption"]["hook_line"],
            assembled_caption=applied["caption"]["assembled_caption"],
        ),
        current_user=user,
        db=db_session,
    )
    assert ready["success"] is True

    db_asset = db_session.query(ContentAsset).filter(ContentAsset.id == ready["piece_id"]).first()
    db_item = db_session.query(StudioPlanItem).filter(StudioPlanItem.id == it0["id"]).first()
    assert db_asset is not None and db_asset.plan_item_id == it0["id"]
    assert db_item is not None and db_item.status == "ready_monitoring"
