"""
MARCO ZERO — Testes Automatizados da Fase P1:
- P1.1 Raio-X de Mercado Gratuito (`/api/public/market-xray`)
- P1.2 Relatórios Públicos Navegáveis (`/r/[token]`) com PLG e White-Label
- P1.3 Programa de Parceiros & Indicações Rastreáveis
- P1.4 Atribuição Nativa WhatsApp (`/w/[code]`), Funil Comercial, Métrica Norteadora (NSM) e Study Diff
"""
import secrets
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from database.connection import SessionLocal, init_db
from database.marco_zero_models import Opportunity
from database.models import PersonaStudy, Tenant, User
from modules.prisma_engine.study_diff import compute_study_temporal_diff
from modules.scale.partner_program import get_partner_program_summary, track_referral_event
from routers.market_xray import MarketXRayRequest, generate_market_xray
from routers.public_reports import CreateSharedReportRequest, create_shared_report, get_public_shared_report
from routers.whatsapp_attribution import (
    CreateWhatsAppLinkRequest,
    RecordOutcomeRequest,
    create_tracked_whatsapp_link,
    get_workspace_north_star_metric,
    record_commercial_outcome,
)


def _create_test_user_and_tenant(db):
    suffix = secrets.token_hex(4)
    user = User(
        email=f"p1_tester_{suffix}@test.com",
        hashed_password="pw",
        role="admin",
        name=f"Tester P1 {suffix}",
    )
    db.add(user)
    db.flush()
    tenant = Tenant(
        owner_id=user.id,
        name=f"Empresa P1 {suffix}",
        niche="Odontologia Estética",
        social_handle=f"@empresap1_{suffix}",
    )
    db.add(tenant)
    db.commit()
    db.refresh(user)
    db.refresh(tenant)
    return user, tenant


def test_p1_1_and_p1_3_market_xray_and_partner_referral_tracking():
    init_db()
    db = SessionLocal()
    try:
        user, _ = _create_test_user_and_tenant(db)
        partner_info = get_partner_program_summary(db, user)
        ref_code = partner_info["referral_code"]
        assert ref_code
        assert "/raio-x?ref=" in partner_info["share_links"]["market_xray"]

        res = generate_market_xray(
            MarketXRayRequest(
                segment="Odontologia Estética",
                business_name="Clínica Sorriso Real",
                city_or_scope="Curitiba",
                referral_code=ref_code,
            ),
            db=db,
        )
        assert res["share_token"].startswith("rx_")
        assert res["share_path"] == f"/r/{res['share_token']}"
        diag = res["diagnostic"]
        assert len(diag["top_audience_pains"]) == 3
        assert diag["positioning_opportunity"]["title"]
        assert diag["competitor_blindspot"]["summary"]
        assert diag["weekly_commercial_angle"]["hook"]

        # Relatório público gerado automaticamente pelo Raio-X é consultável
        pub = get_public_shared_report(res["share_token"], db=db)
        assert pub["view_count"] >= 1
        assert pub["viral_cta"] is not None
        assert ref_code in pub["viral_cta"]["href"]

        # Indicação contabilizou xray_lead + simula conversão pagante
        track_referral_event(db, ref_code, event_type="paying_conversion", commission_brl=59.4)
        updated = get_partner_program_summary(db, user)
        assert updated["metrics"]["xray_leads"] >= 1
        assert updated["metrics"]["active_paying"] >= 1
        assert updated["metrics"]["accrued_commission_brl"] >= 59.4
    finally:
        db.close()


def test_p1_2_shared_report_white_label_vs_plg():
    init_db()
    db = SessionLocal()
    try:
        user, tenant = _create_test_user_and_tenant(db)
        opp = Opportunity(
            tenant_id=tenant.id,
            title="Demanda por lentes sem desgaste excessivo",
            summary="Pacientes temem resultado artificial e buscam naturalidade verificável.",
            opportunity_type="customer_pain",
            evidence_sources=[{"source": "youtube", "url": "https://www.youtube.com/watch?v=demo"}],
            confidence_level="high",
            relevance_score=91.5,
        )
        db.add(opp)
        db.commit()

        # White-label (user é admin/staff -> tem white_label_export)
        wl = create_shared_report(
            CreateSharedReportRequest(
                report_type="opportunity_map",
                tenant_id=tenant.id,
                hide_platform_branding=True,
                agency_brand_name="Agência Alfa",
            ),
            db=db,
            current_user=user,
        )
        assert wl["white_label"] is True
        pub_wl = get_public_shared_report(wl["share_token"], db=db)
        assert pub_wl["hide_platform_branding"] is True
        assert pub_wl["agency_brand_name"] == "Agência Alfa"
        assert pub_wl["viral_cta"] is None
    finally:
        db.close()


def test_p1_4_whatsapp_attribution_redirect_nsm_and_study_diff():
    init_db()
    db = SessionLocal()
    try:
        user, tenant = _create_test_user_and_tenant(db)
        opp = Opportunity(
            tenant_id=tenant.id,
            title="Objeção sobre dor e recuperação",
            summary="Dúvida recorrente antes do agendamento.",
            opportunity_type="customer_pain",
            evidence_sources=[],
            confidence_level="high",
            relevance_score=88.0,
        )
        db.add(opp)
        db.commit()
        db.refresh(opp)

        link = create_tracked_whatsapp_link(
            CreateWhatsAppLinkRequest(
                tenant_id=tenant.id,
                opportunity_id=opp.id,
                campaign_label="Campanha Objeção Dor",
                whatsapp_phone="11988887777",
                prefilled_message="Olá! Quero agendar avaliação.",
            ),
            db=db,
            current_user=user,
        )
        assert link["tracked_path"].startswith("/w/")

        # Testa redirecionamento real /w/{code} via TestClient (humano contabiliza, bot ignora)
        import main

        client = TestClient(main.app)
        resp_human = client.get(
            link["tracked_path"],
            headers={"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)"},
            follow_redirects=False,
        )
        assert resp_human.status_code == 302
        assert "wa.me/5511988887777" in resp_human.headers["location"]

        resp_bot = client.get(
            link["tracked_path"],
            headers={"User-Agent": "Googlebot/2.1"},
            follow_redirects=False,
        )
        assert resp_bot.status_code == 302

        # Registra avanço comercial (conversa + venda de R$ 3.500)
        record_commercial_outcome(
            RecordOutcomeRequest(
                tenant_id=tenant.id,
                whatsapp_link_id=link["id"],
                stage="conversation_started",
            ),
            db=db,
            current_user=user,
        )
        record_commercial_outcome(
            RecordOutcomeRequest(
                tenant_id=tenant.id,
                whatsapp_link_id=link["id"],
                stage="sale_closed",
                revenue_brl=3500.0,
                notes="Fechado via WhatsApp",
            ),
            db=db,
            current_user=user,
        )

        nsm = get_workspace_north_star_metric(tenant_id=tenant.id, db=db, current_user=user)
        assert nsm["funnel"]["evidenced_opportunities"] >= 1
        assert nsm["funnel"]["whatsapp_clicks"] == 1  # Bot foi ignorado!
        assert nsm["funnel"]["conversations_started"] == 1
        assert nsm["funnel"]["sales_closed"] == 1
        assert nsm["nsm_closed_loop_opportunities"] == 1
        assert nsm["attributed_revenue_brl"] == 3500.0

        # Memória Estratégica Contínua (Study Diff)
        now = datetime.now(timezone.utc)
        s1 = PersonaStudy(
            tenant_id=tenant.id,
            study_name="Diagnóstico Mês 1",
            platforms_config={},
            status="complete",
            completed_at=now - timedelta(days=30),
            synthesis_result={
                "fase_i": {"segments": [{"anxieties": "Medo de preço alto"}]},
                "market": {"white_spaces": [{"title": "Transparência de etapas"}]},
            },
        )
        s2 = PersonaStudy(
            tenant_id=tenant.id,
            study_name="Diagnóstico Mês 2",
            platforms_config={},
            status="complete",
            completed_at=now,
            synthesis_result={
                "fase_i": {"segments": [{"anxieties": "Medo de resultado artificial"}]},
                "market": {"white_spaces": [{"title": "Garantia de naturalidade"}]},
            },
        )
        db.add_all([s1, s2])
        db.commit()

        diff = compute_study_temporal_diff(db, tenant.id)
        assert diff["has_comparison"] is True
        assert "Medo de resultado artificial" in diff["changes"]["new_objections"]
        assert "Garantia de naturalidade" in diff["changes"]["new_white_spaces"]
    finally:
        db.close()
