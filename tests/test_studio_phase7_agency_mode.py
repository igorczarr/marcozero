"""
Testes automatizados da Fase 7 — Modo Agência:
- Limite de criação de workspaces por plano (`pro` bloqueia no 2º; `partner` opera carteira multi-cliente);
- Operação simultânea de 3 clientes distintos (Consultoria B2B, Infoproduto, Varejo Sazonal);
- 5 papéis distintos (`owner`, `strategist`, `copywriter`, `designer`, `client_approver`) com RBAC real;
- Fila unificada de aprovação interna entre clientes com decisão direta;
- Relatórios White-Label por cliente e herança de capacidades do titular Partner para o estrategista convidado;
- Biblioteca de modelos de plano reutilizáveis (`StudioPlanTemplate`) aplicada entre clientes.
"""
import uuid
from datetime import date

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from database.billing_models import AccountEntitlement
from database.connection import SessionLocal, engine
from database.models import ClientBriefing, PersonaStudy, Tenant, User
from database.studio_v3_models import StudioPlanItem, ensure_studio_v3_schema
from modules.billing.access import invalidate as invalidate_access_cache
from modules.studio import PlanItemStatus
from routers.studio_extras import (
    InternalDecisionIn,
    InviteIn,
    TemplateApplyIn,
    TemplateSaveIn,
    WorkspaceCreateIn,
    agency_accessible_workspaces,
    agency_create_workspace,
    agency_invite,
    agency_portfolio,
    agency_queue,
    agency_queue_decide,
    agency_remove_member,
    agency_team,
    agency_template_apply,
    agency_template_delete,
    agency_template_save,
    agency_templates,
    export_monthly_report_html,
)
from routers.studio_plans import GeneratePlanRequest, create_strategic_plan_suite
from routers.studio_production import (
    BatchGenerateRequest,
    QueueItemDraftUpdate,
    batch_generate_week_endpoint,
    update_queue_item_draft_endpoint,
)


@pytest.fixture
def db_session():
    ensure_studio_v3_schema(engine, force=True)
    s = SessionLocal()
    try:
        yield s
    finally:
        s.rollback()
        s.close()


def _make_user(db: Session, prefix: str, name: str, tier: str = "trial") -> User:
    tag = uuid.uuid4().hex[:8]
    u = User(email=f"{prefix}_{tag}@agencia-f7.com", hashed_password="pw", role="client", name=name)
    db.add(u)
    db.flush()
    db.add(AccountEntitlement(user_id=u.id, tier=tier, billing_status="active"))
    db.commit()
    invalidate_access_cache(u.id)
    return u


def _seed_prisma_for_tenant(db: Session, tenant: Tenant, offer: str, enemy: str):
    ceps = [f"Situação decisiva {i} em {tenant.niche}" for i in range(1, 7)]
    db.add_all(
        [
            ClientBriefing(
                tenant_id=tenant.id,
                project_name=tenant.name,
                niche=tenant.niche,
                answers={
                    "identificacao": {"brand_name": tenant.name, "niche": tenant.niche},
                    "modelo_negocio": {"offer_description": offer, "tangible_result": "crescimento previsível"},
                    "mecanismo_unico": {"differentiation": f"Método {tenant.name}", "common_enemy": enemy},
                    "comprador": {"problem_solved": "falta de previsibilidade"},
                },
            ),
            PersonaStudy(
                tenant_id=tenant.id,
                study_name=f"PRISMA · {tenant.name}",
                platforms_config={"method": "PRISMA"},
                status="complete",
                synthesis_result={
                    "briefing_summary": {"study_name": tenant.name, "business_type": tenant.niche},
                    "fase_p": {"commercial_bottleneck": "aquisição irregular"},
                    "fase_i": {"segments": [{"segment_name": "Decisor", "anxieties": "estagnação"}]},
                    "fase_s": {
                        "positioning_options": [
                            {"name": "Soberania", "thesis": "Método vence improviso.", "right_to_win": offer}
                        ],
                        "category_entry_points": [
                            {"cep": c, "trigger": "urgência", "mental_availability": tenant.name} for c in ceps
                        ],
                    },
                    "fase_m": {"editorial_territories": [{"name": "Autoridade", "hook": "h", "angle": "a"}]},
                },
            ),
        ]
    )
    db.commit()


def test_phase7_workspace_limits_and_agency_guard(db_session: Session):
    pro_user = _make_user(db_session, "pro_solo", "Consultor Solo", tier="pro")

    # Pro cria seu 1º workspace
    ws1 = agency_create_workspace(
        WorkspaceCreateIn(name="Marca Solo 01", niche="Arquitetura", social_handle="@marcasolo01"),
        current_user=pro_user,
        db=db_session,
    )
    assert ws1["name"] == "Marca Solo 01"

    # Pro não pode criar um 2º workspace nem abrir Modo Agência
    with pytest.raises(HTTPException) as exc_limit:
        agency_create_workspace(
            WorkspaceCreateIn(name="Marca Solo 02", niche="Design", social_handle="@marcasolo02"),
            current_user=pro_user,
            db=db_session,
        )
    assert exc_limit.value.status_code == 403

    with pytest.raises(HTTPException) as exc_guard:
        agency_portfolio(current_user=pro_user, db=db_session)
    assert exc_guard.value.status_code == 403


def test_phase7_agency_three_simultaneous_clients_distinct_roles_and_templates(db_session: Session):
    # Agência Partner + 4 membros com papéis distintos
    owner = _make_user(db_session, "owner", "Agência Meridiano", tier="partner")
    strategist = _make_user(db_session, "strat", "Clara Estrategista", tier="trial")
    copywriter = _make_user(db_session, "copy", "Lucas Redator", tier="trial")
    designer = _make_user(db_session, "design", "Marina Designer", tier="trial")
    approver = _make_user(db_session, "approver", "Dr. Roberto Cliente", tier="trial")

    # Cria 3 clientes simultâneos na carteira Partner
    c1_info = agency_create_workspace(
        WorkspaceCreateIn(name="Vértice B2B", niche="Consultoria Empresarial", social_handle="@verticeb2b"),
        current_user=owner,
        db=db_session,
    )
    c2_info = agency_create_workspace(
        WorkspaceCreateIn(name="Academia Atlas", niche="Educação e Infoprodutos", social_handle="academiaatlas"),
        current_user=owner,
        db=db_session,
    )
    c3_info = agency_create_workspace(
        WorkspaceCreateIn(name="Atelier Lumina", niche="Moda e Varejo Sazonal", social_handle="@atelierlumina"),
        current_user=owner,
        db=db_session,
    )

    c1 = db_session.query(Tenant).filter(Tenant.id == c1_info["tenant_id"]).first()
    c2 = db_session.query(Tenant).filter(Tenant.id == c2_info["tenant_id"]).first()
    c3 = db_session.query(Tenant).filter(Tenant.id == c3_info["tenant_id"]).first()

    _seed_prisma_for_tenant(db_session, c1, "Consultoria de Governança", "gestão no escuro")
    _seed_prisma_for_tenant(db_session, c2, "Formação Executiva Perpétua", "cursos rasos")
    _seed_prisma_for_tenant(db_session, c3, "Coleção Cápsula Autoral", "fast fashion descartável")

    # Aloca papéis distintos nos 3 clientes
    agency_invite(c1.id, InviteIn(email=strategist.email, role="strategist"), current_user=owner, db=db_session)
    agency_invite(c1.id, InviteIn(email=copywriter.email, role="copywriter"), current_user=owner, db=db_session)
    agency_invite(c1.id, InviteIn(email=designer.email, role="designer"), current_user=owner, db=db_session)
    agency_invite(c1.id, InviteIn(email=approver.email, role="client_approver"), current_user=owner, db=db_session)

    agency_invite(c2.id, InviteIn(email=strategist.email, role="strategist"), current_user=owner, db=db_session)
    agency_invite(c2.id, InviteIn(email=copywriter.email, role="copywriter"), current_user=owner, db=db_session)
    agency_invite(c3.id, InviteIn(email=strategist.email, role="strategist"), current_user=owner, db=db_session)

    team_c1 = agency_team(c1.id, current_user=owner, db=db_session)
    assert len(team_c1["team"]) == 5

    # Estrategista NÃO pode gerenciar equipe (somente owner)
    with pytest.raises(HTTPException) as exc_team:
        agency_invite(c1.id, InviteIn(email=designer.email, role="strategist"), current_user=strategist, db=db_session)
    assert exc_team.value.status_code == 403

    # Redator NÃO pode criar plano estratégico
    with pytest.raises(HTTPException) as exc_copy_plan:
        create_strategic_plan_suite(
            GeneratePlanRequest(primary_objective="Tentar burlar", start_date=date(2026, 4, 6), tenant_id=c1.id),
            current_user=copywriter,
            db=db_session,
        )
    assert exc_copy_plan.value.status_code == 403

    # Estrategista cria o plano de 4 horizontes no Cliente 1 e no Cliente 2 (herdando tier Partner do owner!)
    suite_c1 = create_strategic_plan_suite(
        GeneratePlanRequest(
            primary_objective="Fechar 30 contratos enterprise",
            start_date=date(2026, 4, 6),
            cadence_per_week=5,
            tenant_id=c1.id,
        ),
        current_user=strategist,
        db=db_session,
    )
    suite_c2 = create_strategic_plan_suite(
        GeneratePlanRequest(
            primary_objective="Vender 200 matrículas perpétuas",
            start_date=date(2026, 4, 6),
            cadence_per_week=4,
            tenant_id=c2.id,
        ),
        current_user=strategist,
        db=db_session,
    )
    c1_plan_12m = suite_c1["plans_by_horizon"]["12m"]["id"]
    c1_plan_1m = suite_c1["plans_by_horizon"]["1m"]["id"]
    c2_plan_1m = suite_c2["plans_by_horizon"]["1m"]["id"]

    # Estrategista salva o plano do Cliente 1 como Modelo Reutilizável e aplica no Cliente 3!
    saved_tpl = agency_template_save(
        TemplateSaveIn(plan_id=c1_plan_12m, name="Playbook Consultivo 5x"),
        current_user=strategist,
        db=db_session,
    )
    tpl_list = agency_templates(current_user=strategist, db=db_session)["templates"]
    assert any(t["id"] == saved_tpl["id"] for t in tpl_list)

    suite_c3 = agency_template_apply(
        template_id=saved_tpl["id"],
        payload=TemplateApplyIn(tenant_id=c3.id, start_date=date(2026, 4, 6)),
        current_user=strategist,
        db=db_session,
    )
    assert "12m" in suite_c3["plans_by_horizon"] and "1m" in suite_c3["plans_by_horizon"]

    # Redator produz lote semanal no Cliente 1 e no Cliente 2 e envia peças para revisão interna
    batch_c1 = batch_generate_week_endpoint(
        plan_id=c1_plan_1m,
        payload=BatchGenerateRequest(week_monday=date(2026, 4, 6)),
        current_user=copywriter,
        db=db_session,
    )
    batch_c2 = batch_generate_week_endpoint(
        plan_id=c2_plan_1m,
        payload=BatchGenerateRequest(week_monday=date(2026, 4, 6)),
        current_user=copywriter,
        db=db_session,
    )
    c1_item0 = batch_c1["queue"][0]["item_id"]
    c2_item0 = batch_c2["queue"][0]["item_id"]

    # Redator edita legenda e move para IN_REVIEW, mas é BLOQUEADO se tentar APROVAR direto
    update_queue_item_draft_endpoint(
        item_id=c1_item0,
        payload=QueueItemDraftUpdate(caption_cta="Comente GOVERNANCA no Direct.", target_status=PlanItemStatus.IN_REVIEW),
        current_user=copywriter,
        db=db_session,
    )
    update_queue_item_draft_endpoint(
        item_id=c2_item0,
        payload=QueueItemDraftUpdate(target_status=PlanItemStatus.IN_REVIEW),
        current_user=copywriter,
        db=db_session,
    )
    with pytest.raises(HTTPException) as exc_copy_approve:
        update_queue_item_draft_endpoint(
            item_id=c1_item0,
            payload=QueueItemDraftUpdate(target_status=PlanItemStatus.APPROVED),
            current_user=copywriter,
            db=db_session,
        )
    assert exc_copy_approve.value.status_code == 403

    # Designer atualiza direção de arte em c1_item0, mas é BLOQUEADO se tentar alterar texto de legenda
    update_queue_item_draft_endpoint(
        item_id=c1_item0,
        payload=QueueItemDraftUpdate(visual_direction="Fundo marfim #FAF8F4 com tipografia serifada editorial."),
        current_user=designer,
        db=db_session,
    )
    with pytest.raises(HTTPException) as exc_design_copy:
        update_queue_item_draft_endpoint(
            item_id=c1_item0,
            payload=QueueItemDraftUpdate(caption_body="Tentativa de alterar copy pelo designer."),
            current_user=designer,
            db=db_session,
        )
    assert exc_design_copy.value.status_code == 403

    # Fila unificada da agência enxerga as peças em revisão dos clientes
    q_owner = agency_queue(current_user=owner, db=db_session)
    assert q_owner["total"] >= 2
    queued_ids = {x["item_id"] for x in q_owner["queue"]}
    assert c1_item0 in queued_ids and c2_item0 in queued_ids

    # Aprovador do cliente aprova c1_item0; Estrategista pede ajuste em c2_item0 direto pela fila multi-cliente
    res_app = agency_queue_decide(
        item_id=c1_item0,
        payload=InternalDecisionIn(decision="approved"),
        current_user=approver,
        db=db_session,
    )
    assert res_app["item_status"] == "approved"

    res_chg = agency_queue_decide(
        item_id=c2_item0,
        payload=InternalDecisionIn(decision="changes_requested", notes="Reforçar prova social no bloco 3."),
        current_user=strategist,
        db=db_session,
    )
    assert res_chg["item_status"] == "changes_requested"

    # Visão consolidada do portfólio mostra os 3 clientes simultâneos com planos ativos
    portfolio = agency_portfolio(current_user=owner, db=db_session)
    assert portfolio["total_clients"] == 3
    assert all(c["has_plan"] is True for c in portfolio["clients"])

    # Estrategista exporta relatório mensal White-Label do Cliente 1 (assinado por Agência Meridiano, sem Marco Zero)
    wl_rep = export_monthly_report_html(
        plan_id=c1_plan_12m,
        reference_month="2026-04",
        white_label_name=None,
        current_user=strategist,
        db=db_session,
    ).body.decode("utf-8")
    assert "Agência Meridiano" in wl_rep
    assert "marco zero" not in wl_rep.lower()

    # Redator é bloqueado ao tentar exportar relatório executivo
    with pytest.raises(HTTPException) as exc_copy_exp:
        export_monthly_report_html(
            plan_id=c1_plan_12m,
            reference_month="2026-04",
            white_label_name=None,
            current_user=copywriter,
            db=db_session,
        )
    assert exc_copy_exp.value.status_code == 403

    # Remoção de membro e exclusão de modelo funcionam limpa e seguramente
    ws_strat_before = agency_accessible_workspaces(current_user=strategist, db=db_session)
    assert len(ws_strat_before["workspaces"]) == 3

    agency_remove_member(tenant_id=c3.id, member_user_id=strategist.id, current_user=owner, db=db_session)
    ws_strat_after = agency_accessible_workspaces(current_user=strategist, db=db_session)
    assert len(ws_strat_after["workspaces"]) == 2

    del_res = agency_template_delete(template_id=saved_tpl["id"], current_user=strategist, db=db_session)
    assert del_res["deleted_id"] == saved_tpl["id"]
