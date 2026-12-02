"""
Testes automatizados ponta a ponta da Fase 6:
1. PDF do Plano Completo com métricas vivas, 4 horizontes e recomendações;
2. PDF de Conteúdos para Avaliação (1 peça por página, Swipe File, roteiro, legenda e parecer);
3. Relatório Mensal Automático (JSON estruturado + HTML executivo A4);
4. Conformidade White-Label no plano Partner (zero menção a Marco Zero) e bloqueio no Trial;
5. Fluxo completo de Aprovação Externa sem login (hashing SHA-256, aprovação, pedido de ajuste
   com comentário obrigatório refletindo no rascunho, bloqueio de duplicidade e expiração 410).
"""
import uuid
from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi import HTTPException
from sqlalchemy.orm import Session

from database.billing_models import AccountEntitlement
from database.connection import SessionLocal, engine
from database.marco_zero_models import ContentAsset
from database.models import ClientBriefing, PersonaStudy, Tenant, User
from database.studio_v3_models import StudioApprovalRequest, StudioPlanItem, ensure_studio_v3_schema
from modules.billing.access import invalidate as invalidate_access_cache
from modules.studio import PlanItemStatus
from routers.studio_extras import (
    ManualMetricIn,
    PublicDecisionIn,
    SendApprovalIn,
    approvals_status,
    export_and_approval_capabilities,
    export_evaluation,
    export_monthly_report_html,
    export_monthly_report_json,
    export_plan,
    metrics_manual,
    public_decide,
    public_view,
    send_for_approval,
)
from routers.studio_plans import GeneratePlanRequest, create_strategic_plan_suite
from routers.studio_production import BatchGenerateRequest, batch_generate_week_endpoint


@pytest.fixture
def db_session():
    ensure_studio_v3_schema(engine, force=True)
    s = SessionLocal()
    try:
        yield s
    finally:
        s.rollback()
        s.close()


def _create_ready_tenant(db: Session, tier: str = "consultoria_anual", user_name: str = "Estrategista F6"):
    tag = uuid.uuid4().hex[:8]
    user = User(email=f"f6_{tag}@test.com", hashed_password="pw", role="client", name=user_name)
    db.add(user)
    db.flush()

    tenant = Tenant(
        owner_id=user.id,
        name=f"Clínica Horizonte {tag}",
        social_handle=f"@horizonte_{tag}",
        niche="Consultoria B2B",
    )
    db.add(tenant)
    db.flush()

    ceps = [f"Quando ocorre o gatilho decisório {i} na operação" for i in range(1, 7)]
    ent = AccountEntitlement(user_id=user.id, tenant_id=tenant.id, tier=tier, billing_status="active")
    db.add_all(
        [
            ent,
            ClientBriefing(
                tenant_id=tenant.id,
                project_name=tenant.name,
                niche=tenant.niche,
                answers={
                    "identificacao": {"brand_name": tenant.name, "niche": tenant.niche},
                    "modelo_negocio": {
                        "offer_description": "Assessoria Estratégica Anual",
                        "tangible_result": "previsibilidade comercial",
                    },
                    "mecanismo_unico": {
                        "differentiation": "Método Bússola Trimestral",
                        "common_enemy": "planejamento improvisado",
                    },
                    "comprador": {"problem_solved": "oscilação de demanda"},
                },
            ),
            PersonaStudy(
                tenant_id=tenant.id,
                study_name="PRISMA F6",
                platforms_config={"method": "PRISMA"},
                status="complete",
                synthesis_result={
                    "briefing_summary": {"study_name": tenant.name, "business_type": tenant.niche},
                    "fase_p": {"commercial_bottleneck": "dependência de indicação"},
                    "fase_i": {"segments": [{"segment_name": "Sócio Diretor", "anxieties": "agenda instável"}]},
                    "fase_s": {
                        "positioning_options": [
                            {
                                "name": "Bússola",
                                "thesis": "Previsibilidade nasce de método e cadência.",
                                "right_to_win": "Método Bússola Trimestral",
                            }
                        ],
                        "category_entry_points": [
                            {"cep": c, "trigger": "queda de margem", "mental_availability": tenant.name}
                            for c in ceps
                        ],
                    },
                    "fase_m": {"editorial_territories": [{"name": "Gestão", "hook": "h", "angle": "a"}]},
                },
            ),
        ]
    )
    db.commit()
    return user, tenant, ent


def test_phase6_plan_pdf_evaluation_pdf_monthly_report_and_white_label(db_session: Session):
    user, tenant, ent = _create_ready_tenant(db_session, tier="consultoria_anual")
    suite = create_strategic_plan_suite(
        GeneratePlanRequest(
            primary_objective="Fechar 24 contratos anuais",
            start_date=date(2026, 3, 2),
            cadence_per_week=5,
            tenant_id=tenant.id,
        ),
        current_user=user,
        db=db_session,
    )
    plan_12m = suite["plans_by_horizon"]["12m"]["id"]
    plan_1m = suite["plans_by_horizon"]["1m"]["id"]

    # Produz semana 1 e registra métricas reais
    batch_generate_week_endpoint(
        plan_id=plan_1m,
        payload=BatchGenerateRequest(week_monday=date(2026, 3, 2)),
        current_user=user,
        db=db_session,
    )
    metrics_manual(
        ManualMetricIn(metric_type="lead", quantity=9, tenant_id=tenant.id),
        current_user=user,
        db=db_session,
    )
    metrics_manual(
        ManualMetricIn(metric_type="sale", quantity=1, revenue_brl=6800.0, tenant_id=tenant.id),
        current_user=user,
        db=db_session,
    )

    caps_auto = export_and_approval_capabilities(current_user=user, db=db_session)
    assert caps_auto["plan_pdf_enabled"] is True
    assert caps_auto["evaluation_pdf_enabled"] is True
    assert caps_auto["white_label_pdf_enabled"] is False
    assert caps_auto["external_approval_link_enabled"] is False

    # 1. PDF do Plano Completo (Identidade Marco Zero)
    plan_resp = export_plan(plan_id=plan_12m, white_label_name=None, current_user=user, db=db_session)
    plan_html = plan_resp.body.decode("utf-8")
    assert "marco zero." in plan_html
    assert "Arquitetura dos 4 Horizontes Encadeados" in plan_html
    assert "R$ 6.800" in plan_html
    assert "Recomendações Ativas do Plano Vivo" in plan_html

    # 2. PDF de Conteúdos para Avaliação (chamado a partir do plano 12m, resolvendo os itens produzidos)
    eval_resp = export_evaluation(
        plan_id=plan_12m,
        week_monday=date(2026, 3, 2),
        only_produced=True,
        item_ids=None,
        white_label_name=None,
        current_user=user,
        db=db_session,
    )
    eval_html = eval_resp.body.decode("utf-8")
    assert "PEÇA 1" in eval_html and "PEÇA 5" in eval_html
    assert "page-break-after: always" in eval_html
    assert "Referência do Swipe File:" in eval_html
    assert "1ª Linha Monitorada pelo Radar:" in eval_html
    assert "Parecer de Aprovação da Peça" in eval_html

    # 3. Relatório Mensal Automático (JSON + HTML)
    monthly_json = export_monthly_report_json(
        plan_id=plan_12m,
        reference_month="2026-03",
        current_user=user,
        db=db_session,
    )
    assert monthly_json["reference_month"] == "2026-03"
    assert monthly_json["execution_summary"]["planned_count"] >= 20
    assert monthly_json["execution_summary"]["produced_count"] == 5
    assert len(monthly_json["next_month_priorities"]) >= 3

    monthly_html_resp = export_monthly_report_html(
        plan_id=plan_12m,
        reference_month="2026-03",
        white_label_name=None,
        current_user=user,
        db=db_session,
    )
    monthly_html = monthly_html_resp.body.decode("utf-8")
    assert "Fechamento Executivo · Competência 2026-03" in monthly_html
    assert "Prioridades Automáticas para o Próximo Ciclo" in monthly_html

    # 4. Modo White-Label no plano Partner (zero menção a Marco Zero)
    ent.tier = "partner"
    db_session.commit()
    invalidate_access_cache(user.id)

    wl_plan_html = export_plan(
        plan_id=plan_12m,
        white_label_name="Agência Vértice Editorial",
        current_user=user,
        db=db_session,
    ).body.decode("utf-8")
    wl_eval_html = export_evaluation(
        plan_id=plan_12m,
        week_monday=date(2026, 3, 2),
        only_produced=True,
        item_ids=None,
        white_label_name="Agência Vértice Editorial",
        current_user=user,
        db=db_session,
    ).body.decode("utf-8")
    wl_monthly_html = export_monthly_report_html(
        plan_id=plan_12m,
        reference_month="2026-03",
        white_label_name="Agência Vértice Editorial",
        current_user=user,
        db=db_session,
    ).body.decode("utf-8")

    for doc in (wl_plan_html, wl_eval_html, wl_monthly_html):
        assert "Agência Vértice Editorial" in doc
        assert "marco zero" not in doc.lower()

    # 5. Trial bloqueado para exportação em PDF
    ent.tier = "trial"
    db_session.commit()
    invalidate_access_cache(user.id)
    with pytest.raises(HTTPException) as exc_trial:
        export_plan(plan_id=plan_12m, white_label_name=None, current_user=user, db=db_session)
    assert exc_trial.value.status_code == 403


def test_phase6_public_approval_link_end_to_end_security_and_decisions(db_session: Session):
    user, tenant, ent = _create_ready_tenant(
        db_session, tier="consultoria_anual", user_name="Agência Ômega"
    )
    suite = create_strategic_plan_suite(
        GeneratePlanRequest(
            primary_objective="Escalar aquisição consultiva",
            start_date=date(2026, 3, 2),
            cadence_per_week=5,
            tenant_id=tenant.id,
        ),
        current_user=user,
        db=db_session,
    )
    plan_12m = suite["plans_by_horizon"]["12m"]["id"]
    plan_1m = suite["plans_by_horizon"]["1m"]["id"]

    batch = batch_generate_week_endpoint(
        plan_id=plan_1m,
        payload=BatchGenerateRequest(week_monday=date(2026, 3, 2)),
        current_user=user,
        db=db_session,
    )
    produced_ids = [q["item_id"] for q in batch["queue"]][:3]

    # Plano não-Partner recebe 403 ao tentar gerar link público externo
    with pytest.raises(HTTPException) as exc_forbidden:
        send_for_approval(
            plan_id=plan_12m,
            payload=SendApprovalIn(item_ids=produced_ids, reviewer_name="Cliente"),
            current_user=user,
            db=db_session,
        )
    assert exc_forbidden.value.status_code == 403

    # Upgrade para Partner habilita link público externo (mesmo disparando pelo plan_12m)
    ent.tier = "partner"
    db_session.commit()
    invalidate_access_cache(user.id)

    sent = send_for_approval(
        plan_id=plan_12m,
        payload=SendApprovalIn(
            item_ids=produced_ids,
            reviewer_name="Dra. Helena Costa",
            reviewer_email="helena@cliente.com",
            ttl_days=7,
        ),
        current_user=user,
        db=db_session,
    )
    raw_token = sent["token"]
    assert raw_token and len(raw_token) >= 20
    assert sent["public_path"] == f"/aprovacao/{raw_token}"
    assert set(sent["included_item_ids"]) == set(produced_ids)

    # Verifica que o banco armazena apenas hashes SHA-256 (nunca o token bruto)
    stored_reqs = (
        db_session.query(StudioApprovalRequest)
        .filter(StudioApprovalRequest.tenant_id == tenant.id)
        .all()
    )
    assert len(stored_reqs) == 3
    for sr in stored_reqs:
        assert raw_token not in sr.batch_token_hash
        assert raw_token not in sr.public_token_hash
        assert len(sr.public_token_hash) == 64

    # Consulta pública sem login
    pub = public_view(token=raw_token, db=db_session)
    assert pub["brand_name"] == tenant.name
    assert pub["white_label_agency"] == "Agência Ômega"
    assert pub["expired"] is False
    assert pub["summary"] == {"total": 3, "decided": 0, "approved": 0, "pending": 3}
    assert all(len(it["script"]) > 20 and len(it["caption"]) > 20 for it in pub["items"])

    # Peça 1: aprovação pública
    res_ok = public_decide(
        token=raw_token,
        item_id=produced_ids[0],
        payload=PublicDecisionIn(decision="approved", reviewer_name="Dra. Helena Costa"),
        db=db_session,
    )
    assert res_ok["item_status"] == "approved"
    item0 = db_session.query(StudioPlanItem).filter(StudioPlanItem.id == produced_ids[0]).first()
    assert item0.status == PlanItemStatus.APPROVED.value

    # Peça 1 não aceita segunda decisão no mesmo link
    with pytest.raises(HTTPException) as exc_dup:
        public_decide(
            token=raw_token,
            item_id=produced_ids[0],
            payload=PublicDecisionIn(decision="approved"),
            db=db_session,
        )
    assert exc_dup.value.status_code == 422

    # Peça 2: solicitar ajuste SEM comentário deve falhar com 422
    with pytest.raises(HTTPException) as exc_nocomment:
        public_decide(
            token=raw_token,
            item_id=produced_ids[1],
            payload=PublicDecisionIn(decision="changes_requested", comment="   "),
            db=db_session,
        )
    assert exc_nocomment.value.status_code == 422

    # Peça 2: solicitar ajuste COM comentário grava review_notes no ContentAsset e muda status para changes_requested
    res_chg = public_decide(
        token=raw_token,
        item_id=produced_ids[1],
        payload=PublicDecisionIn(
            decision="changes_requested",
            comment="Trocar o CTA final para agendamento de diagnóstico.",
            reviewer_name="Dra. Helena Costa",
        ),
        db=db_session,
    )
    assert res_chg["item_status"] == "changes_requested"
    asset1 = db_session.query(ContentAsset).filter(ContentAsset.plan_item_id == produced_ids[1]).first()
    assert asset1.sources_cited[0]["review_notes"] == "Trocar o CTA final para agendamento de diagnóstico."

    # Peça 3: expiração do link bloqueia decisão com 410 Gone
    req2 = (
        db_session.query(StudioApprovalRequest)
        .filter(StudioApprovalRequest.plan_item_id == produced_ids[2])
        .first()
    )
    req2.expires_at = datetime.now(timezone.utc) - timedelta(hours=2)
    db_session.commit()

    with pytest.raises(HTTPException) as exc_exp:
        public_decide(
            token=raw_token,
            item_id=produced_ids[2],
            payload=PublicDecisionIn(decision="approved"),
            db=db_session,
        )
    assert exc_exp.value.status_code == 410

    # Visão autenticada na aba Exportar & Aprovação lista os pareceres do cliente
    history = approvals_status(plan_id=plan_12m, current_user=user, db=db_session)["requests"]
    by_item = {r["item_id"]: r for r in history}
    assert by_item[produced_ids[0]]["status"] == "approved"
    assert by_item[produced_ids[1]]["status"] == "changes_requested"
    assert by_item[produced_ids[1]]["comment"] == "Trocar o CTA final para agendamento de diagnóstico."
    assert by_item[produced_ids[2]]["expired"] is True
