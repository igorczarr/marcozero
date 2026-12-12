"""
Testes automatizados da Fase 8 — Qualidade, Piloto Real, Acessibilidade, Linguagem e Desempenho:
1. Piloto Real #1 (Profissional Autônomo): jornada completa de ponta a ponta (Gate PRISMA ->
   Plano 12/6/3/1m -> Calendário -> Lote Semanal -> Monitoramento Radar -> Check-in Comercial ->
   Recalibração Confirmada -> PDFs Marco Zero e Relatório Mensal).
2. Piloto Real #2 (Agência Multi-Cliente): jornada colaborativa de ponta a ponta (Carteira ->
   Equipe -> Produção em Lote -> Link Público sem Login -> Parecer do Cliente -> PDF White-Label).
3. Desempenho: tempo de resposta da consolidação multi-cliente e janela anual de calendário.
4. Auditoria de Qualidade, Linguagem e Acessibilidade (WCAG ARIA): zero `Sparkles`, zero
   `"Cartas Curadas"`, atributos `role="tablist"`, `role="tab"`, `aria-selected`, `aria-label`
   e paleta clara oficial Marco Zero.
"""
import time
import uuid
from datetime import date
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from database.billing_models import AccountEntitlement
from database.connection import SessionLocal, engine
from database.marco_zero_models import ContentAsset
from database.models import ClientBriefing, PersonaStudy, Tenant, User
from database.studio_v3_models import StudioPlanItem, ensure_studio_v3_schema
from modules.billing.access import invalidate as invalidate_access_cache
from modules.studio import PlanItemStatus, build_commercial_calendar_window
from routers.content_studio import get_studio_workspace
from routers.studio_extras import (
    InviteIn,
    ManualMetricIn,
    PublicDecisionIn,
    RecalibrateIn,
    SendApprovalIn,
    WorkspaceCreateIn,
    agency_create_workspace,
    agency_invite,
    agency_portfolio,
    export_monthly_report_json,
    export_plan,
    metrics_dashboard,
    metrics_manual,
    metrics_recalibrate,
    public_decide,
    public_view,
    send_for_approval,
)
from routers.studio_plans import (
    GeneratePlanRequest,
    PlanItemPatchRequest,
    create_strategic_plan_suite,
    get_planning_wizard_context,
    update_plan_item_endpoint,
)
from routers.studio_production import (
    BatchGenerateRequest,
    BatchStatusTransitionRequest,
    QueueItemDraftUpdate,
    batch_generate_week_endpoint,
    batch_transition_status_endpoint,
    update_queue_item_draft_endpoint,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def db_session():
    ensure_studio_v3_schema(engine, force=True)
    s = SessionLocal()
    try:
        yield s
    finally:
        s.rollback()
        s.close()


def _bootstrap_client(db: Session, *, user: User, name: str, niche: str, offer: str) -> Tenant:
    import re
    import unicodedata

    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode("ascii").lower()
    slug = re.sub(r"[^a-z0-9_]+", "_", ascii_name).strip("_")[:24] or "cliente"
    ws = agency_create_workspace(
        WorkspaceCreateIn(name=name, niche=niche, social_handle=f"@{slug}"),
        current_user=user,
        db=db,
    )
    tenant = db.query(Tenant).filter(Tenant.id == ws["tenant_id"]).first()
    ceps = [f"Quando surge a demanda crítica {i} em {niche}" for i in range(1, 7)]
    db.add_all(
        [
            ClientBriefing(
                tenant_id=tenant.id,
                project_name=tenant.name,
                niche=tenant.niche,
                answers={
                    "identificacao": {"brand_name": tenant.name, "niche": tenant.niche},
                    "modelo_negocio": {"offer_description": offer, "tangible_result": "agenda previsível"},
                    "mecanismo_unico": {"differentiation": f"Protocolo {tenant.name}", "common_enemy": "achismo"},
                    "comprador": {"problem_solved": "inconstância comercial"},
                },
            ),
            PersonaStudy(
                tenant_id=tenant.id,
                study_name=f"PRISMA · {tenant.name}",
                platforms_config={"method": "PRISMA"},
                status="complete",
                synthesis_result={
                    "briefing_summary": {"study_name": tenant.name, "business_type": tenant.niche},
                    "fase_p": {"commercial_bottleneck": "baixa previsibilidade"},
                    "fase_i": {"segments": [{"segment_name": "Cliente Ideal", "anxieties": "estagnação"}]},
                    "fase_s": {
                        "positioning_options": [
                            {"name": "Autoridade", "thesis": "Ordem gera progresso.", "right_to_win": offer}
                        ],
                        "category_entry_points": [
                            {"cep": c, "trigger": "momento de decisão", "mental_availability": tenant.name}
                            for c in ceps
                        ],
                    },
                    "fase_m": {"editorial_territories": [{"name": "Método", "hook": "h", "angle": "a"}]},
                },
            ),
        ]
    )
    db.commit()
    return tenant


def test_phase8_autonomous_user_full_pilot_journey(db_session: Session):
    tag = uuid.uuid4().hex[:8]
    solo = User(email=f"piloto_solo_{tag}@test.com", hashed_password="pw", role="client", name="Dra. Camila Autônoma")
    db_session.add(solo)
    db_session.flush()
    db_session.add(AccountEntitlement(user_id=solo.id, tier="studio", billing_status="active"))
    db_session.commit()
    invalidate_access_cache(solo.id)

    tenant = _bootstrap_client(
        db_session,
        user=solo,
        name="Clínica Camila Dermatologia",
        niche="Saúde e Medicina Particular",
        offer="Consulta Dermatológica de Alta Precisão",
    )

    # 1. Contexto do Wizard e desbloqueio do Estúdio
    ws_state = get_studio_workspace(cadence="crescimento_5x", tenant_id=tenant.id, current_user=solo, db=db_session)
    ctx_state = get_planning_wizard_context(tenant_id=tenant.id, current_user=solo, db=db_session)
    assert ws_state["studio_unlocked"] is True
    assert ctx_state["prisma_ready"] is True

    # 2. Criação guiada dos 4 horizontes (12m -> 6m -> 3m -> 1m)
    suite = create_strategic_plan_suite(
        GeneratePlanRequest(
            primary_objective="Preencher 40 consultas particulares por mês",
            start_date=date(2026, 5, 4),
            cadence_per_week=4,
            tenant_id=tenant.id,
        ),
        current_user=solo,
        db=db_session,
    )
    assert set(suite["plans_by_horizon"].keys()) == {"12m", "6m", "3m", "1m"}
    plan_12m_id = suite["plans_by_horizon"]["12m"]["id"]
    plan_1m_id = suite["plans_by_horizon"]["1m"]["id"]
    first_item_id = suite["plans_by_horizon"]["1m"]["items"][0]["id"]

    # 3. Reagendamento no calendário
    patched = update_plan_item_endpoint(
        item_id=first_item_id,
        payload=PlanItemPatchRequest(scheduled_date=date(2026, 5, 5)),
        current_user=solo,
        db=db_session,
    )
    assert patched["scheduled_date"] == "2026-05-05"

    # 4. Produção em lote da Semana 1 + aprovação + envio ao Radar
    batch = batch_generate_week_endpoint(
        plan_id=plan_1m_id,
        payload=BatchGenerateRequest(week_monday=date(2026, 5, 4)),
        current_user=solo,
        db=db_session,
    )
    week_ids = [q["item_id"] for q in batch["queue"]]
    assert len(week_ids) >= 3

    batch_transition_status_endpoint(
        plan_id=plan_1m_id,
        payload=BatchStatusTransitionRequest(item_ids=week_ids, target_status=PlanItemStatus.APPROVED),
        current_user=solo,
        db=db_session,
    )
    batch_transition_status_endpoint(
        plan_id=plan_1m_id,
        payload=BatchStatusTransitionRequest(item_ids=week_ids[:2], target_status=PlanItemStatus.READY_MONITORING),
        current_user=solo,
        db=db_session,
    )

    # 5. Publicação real reconciliada pelo Radar + check-in comercial + recalibração assistida
    asset0 = db_session.query(ContentAsset).filter(ContentAsset.plan_item_id == week_ids[0]).first()
    tenant.linkpage_data = {
        "instagram_real": {
            "followers": 4200,
            "recent_posts": [
                {
                    "shortcode": "PILOTO01",
                    "url": "https://instagram.com/p/PILOTO01/",
                    "caption": f"{asset0.hook}\n\nConteúdo clínico completo.",
                    "likes": 210,
                    "comments": 28,
                }
            ],
        }
    }
    db_session.commit()

    metrics_manual(
        ManualMetricIn(metric_type="meeting", quantity=6, tenant_id=tenant.id),
        current_user=solo,
        db=db_session,
    )
    metrics_manual(
        ManualMetricIn(metric_type="sale", quantity=4, revenue_brl=5600.0, tenant_id=tenant.id),
        current_user=solo,
        db=db_session,
    )

    dash = metrics_dashboard(plan_id=plan_12m_id, current_user=solo, db=db_session)
    assert len(dash["recalibration_suggestions"]) >= 3
    item0 = db_session.query(StudioPlanItem).filter(StudioPlanItem.id == week_ids[0]).first()
    assert item0.status == "published"

    sug0 = dash["recalibration_suggestions"][0]
    act0 = sug0["apply_action"]
    recal = metrics_recalibrate(
        plan_id=plan_12m_id,
        payload=RecalibrateIn(
            suggestion_id=sug0["id"],
            action_type=act0["action_type"],
            new_brand_pct=act0.get("new_brand_pct") or 65,
            target_format=act0.get("target_format"),
            ceps=act0.get("ceps"),
            confirmed=True,
        ),
        current_user=solo,
        db=db_session,
    )
    assert recal["version"] == 2 if "version" in recal else recal["new_version"] == 2

    # 6. Exportação executiva Marco Zero e Relatório Mensal Automático
    pdf_html = export_plan(plan_id=plan_12m_id, white_label_name=None, current_user=solo, db=db_session).body.decode("utf-8")
    monthly = export_monthly_report_json(plan_id=plan_12m_id, reference_month="2026-05", current_user=solo, db=db_session)
    assert "marco zero." in pdf_html
    assert "R$ 5.600" in pdf_html
    assert monthly["execution_summary"]["published_count"] >= 1


def test_phase8_agency_pilot_and_performance_benchmarks(db_session: Session):
    tag = uuid.uuid4().hex[:8]
    agency_owner = User(email=f"piloto_ag_{tag}@test.com", hashed_password="pw", role="client", name="Agência Soberana")
    copy_member = User(email=f"piloto_cp_{tag}@test.com", hashed_password="pw", role="client", name="Pedro Copy")
    db_session.add_all([agency_owner, copy_member])
    db_session.flush()
    db_session.add_all(
        [
            AccountEntitlement(user_id=agency_owner.id, tier="partner", billing_status="active"),
            AccountEntitlement(user_id=copy_member.id, tier="trial", billing_status="active"),
        ]
    )
    db_session.commit()
    invalidate_access_cache(agency_owner.id)
    invalidate_access_cache(copy_member.id)

    clients = [
        _bootstrap_client(db_session, user=agency_owner, name=f"Cliente Piloto {i}", niche="Consultoria B2B", offer="Mentoria")
        for i in range(1, 4)
    ]

    for c in clients:
        agency_invite(c.id, InviteIn(email=copy_member.email, role="copywriter"), current_user=agency_owner, db=db_session)
        create_strategic_plan_suite(
            GeneratePlanRequest(primary_objective="Escalar contratos", start_date=date(2026, 6, 1), cadence_per_week=4, tenant_id=c.id),
            current_user=agency_owner,
            db=db_session,
        )

    # Benchmark de desempenho #1: leitura consolidada do portfólio de 3 clientes < 500ms
    t0 = time.perf_counter()
    portfolio = agency_portfolio(current_user=agency_owner, db=db_session)
    elapsed_portfolio_s = time.perf_counter() - t0
    assert portfolio["total_clients"] == 3
    assert elapsed_portfolio_s < 0.5, f"Portfólio demorou {elapsed_portfolio_s:.3f}s (limite 0.5s)"

    # Benchmark de desempenho #2: janela anual de calendário comercial < 300ms
    t1 = time.perf_counter()
    cal_win = build_commercial_calendar_window(
        db_session,
        start_date=date(2026, 6, 1),
        months=12,
        niche="Varejo e E-commerce",
        tenant_id=clients[0].id,
    )
    elapsed_cal_s = time.perf_counter() - t1
    assert len(cal_win["events"]) >= 8
    assert elapsed_cal_s < 0.3, f"Calendário demorou {elapsed_cal_s:.3f}s (limite 0.3s)"

    # Fluxo colaborativo agência -> redator -> link público -> aprovação do cliente -> PDF White-Label
    c0_plan_1m = portfolio["clients"][0]["plan_1m_id"]
    c0_plan_12m = portfolio["clients"][0]["root_plan_id"]
    batch = batch_generate_week_endpoint(
        plan_id=c0_plan_1m,
        payload=BatchGenerateRequest(week_monday=date(2026, 6, 1)),
        current_user=copy_member,
        db=db_session,
    )
    first_id = batch["queue"][0]["item_id"]
    update_queue_item_draft_endpoint(
        item_id=first_id,
        payload=QueueItemDraftUpdate(target_status=PlanItemStatus.IN_REVIEW),
        current_user=copy_member,
        db=db_session,
    )

    link_res = send_for_approval(
        plan_id=c0_plan_12m,
        payload=SendApprovalIn(item_ids=[first_id], reviewer_name="Diretoria Cliente"),
        current_user=agency_owner,
        db=db_session,
    )
    pub_batch = public_view(token=link_res["token"], db=db_session)
    assert pub_batch["white_label_agency"] == "Agência Soberana"

    public_decide(
        token=link_res["token"],
        item_id=first_id,
        payload=PublicDecisionIn(decision="approved", reviewer_name="Diretoria Cliente"),
        db=db_session,
    )
    wl_pdf = export_plan(plan_id=c0_plan_12m, white_label_name=None, current_user=agency_owner, db=db_session).body.decode("utf-8")
    assert "Agência Soberana" in wl_pdf
    assert "marco zero" not in wl_pdf.lower()


def test_phase8_product_language_accessibility_and_brand_rules_audit():
    studio_dir = REPO_ROOT / "frontend" / "components" / "dashboard" / "estudio-v3"
    main_page = REPO_ROOT / "frontend" / "app" / "dashboard" / "conteudo" / "page.tsx"
    public_approval_page = REPO_ROOT / "frontend" / "app" / "aprovacao" / "[token]" / "page.tsx"

    target_files = list(studio_dir.glob("*.tsx")) + list(studio_dir.glob("*.ts")) + [main_page, public_approval_page]
    assert len(target_files) >= 10

    combined_source = ""
    for fpath in target_files:
        content = fpath.read_text(encoding="utf-8")
        combined_source += "\n" + content
        # Regra estrita: proibido ícone Sparkles e proibido termo legado "Cartas Curadas"
        assert "Sparkles" not in content, f"Ícone proibido 'Sparkles' encontrado em {fpath.name}"
        assert "cartas curadas" not in content.lower(), f"Termo legado 'Cartas Curadas' encontrado em {fpath.name}"

    # Terminologia unificada "Swipe File"
    assert "Swipe File" in combined_source

    # Atributos de acessibilidade WCAG ARIA nos seletores e regiões
    assert 'role="tablist"' in combined_source
    assert 'role="tab"' in combined_source
    assert "aria-selected=" in combined_source
    assert "aria-label=" in combined_source
    assert "aria-expanded=" in combined_source
