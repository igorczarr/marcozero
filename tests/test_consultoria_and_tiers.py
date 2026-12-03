"""
MARCO ZERO - Testes Automatizados da Separação Assinatura vs Consultoria & Entrega dos 4 Dossiês.

Cobre:
- Carência de 15 dias (BILLING_GRACE_DAYS).
- Diferenciação conceitual e técnica entre Assinatura Comum (Software Self-Service)
  e Consultoria Estratégica (Pacote Anual com 4 Dossiês + Reunião).
- Geração dos 4 Eixos de Estudo (Persona VoC, Branding, Linha Editorial 60/40, Copywriting Completo).
- Deck de Apresentação de Slides para a Reunião com Estrategista.
- Gestão do Agendamento da Reunião (Data/Hora, Google Meet, Status).
- Endpoints da API /api/consultoria/*.
"""
import pytest
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy.orm import Session

from database.connection import SessionLocal
from database.models import User, Tenant
from database.billing_models import AccountEntitlement
from modules.billing import config
from modules.billing.plans import PLANS_CATALOG, DUNNING_POLICY, get_plan_by_id
from modules.billing.access import resolve_access, TIER_FEATURES
from modules.consultoria.meeting_store import MeetingStore
from modules.consultoria.dossier_engine import ConsultingDossierEngine


@pytest.fixture
def db_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def test_consulting_tenant(db_session: Session):
    user = db_session.query(User).filter(User.email == "consulting_pilot@test.com").first()
    if not user:
        user = User(email="consulting_pilot@test.com", hashed_password="pw", role="client", name="Dra. Helena Consultora")
        db_session.add(user)
        db_session.flush()

    tenant = db_session.query(Tenant).filter(Tenant.social_handle == "@dra_helena_consultoria").first()
    if not tenant:
        tenant = Tenant(
            owner_id=user.id,
            name="Clínica Helena · Medicina e Gestão",
            social_handle="@dra_helena_consultoria",
            niche="Medicina & Saúde Integrativa",
        )
        db_session.add(tenant)
        db_session.flush()

    # Entitlement de Consultoria Anual
    ent = db_session.query(AccountEntitlement).filter(AccountEntitlement.user_id == user.id).first()
    if not ent:
        ent = AccountEntitlement(
            user_id=user.id,
            tenant_id=tenant.id,
            tier="consultoria_anual",
            billing_status="active",
        )
        db_session.add(ent)
        db_session.flush()
    else:
        ent.tier = "consultoria_anual"
        ent.billing_status = "active"

    db_session.commit()
    return user, tenant


def test_grace_period_is_15_days():
    """Valida se a carência do Marco Zero foi atualizada para 15 dias."""
    assert config.grace_days() == 15, "Carência padrão deve ser de 15 dias."
    assert DUNNING_POLICY["grace_period_default_days"] == 15
    assert "15 dias" in DUNNING_POLICY["policy_note"]


def test_commercial_plans_separation_subscription_vs_consulting():
    """Valida se o catálogo de planos separa explicitamente Assinatura de Software e Consultoria Anual."""
    # Consultoria Anual deve ser o produto principal
    consulting_plan = get_plan_by_id("consultoria_anual")
    assert consulting_plan is not None
    assert consulting_plan["product_type"] == "consulting"
    assert consulting_plan["is_consulting"] is True
    assert consulting_plan["featured"] is True
    assert "consulting_deliverables" in consulting_plan
    assert len(consulting_plan["consulting_deliverables"]) >= 4

    # Assinatura Pro deve ser do tipo software self-service
    pro_plan = get_plan_by_id("pro")
    assert pro_plan is not None
    assert pro_plan["product_type"] == "subscription"
    assert pro_plan["is_consulting"] is False
    assert "subscription_limitations" in pro_plan


def test_consulting_tier_features_and_access_context(db_session: Session, test_consulting_tenant):
    """Valida se o entitlement de consultoria concede as features dos 4 dossiês e reunião."""
    user, tenant = test_consulting_tenant
    access = resolve_access(db_session, user, use_cache=False)

    assert access.is_consulting is True
    assert access.has("consultoria_dossiers") is True
    assert access.has("consultoria_meeting") is True
    assert access.has("library_full") is True


def test_dossier_engine_builds_4_axes_and_slides(db_session: Session, test_consulting_tenant):
    """Valida a compilação completa dos 4 eixos de estudo e do deck de apresentação."""
    _, tenant = test_consulting_tenant
    engine = ConsultingDossierEngine(db_session)
    data = engine.build_all_dossiers(tenant)

    eixos = data["eixos"]
    assert len(eixos) == 4

    eixo_ids = [e["id"] for e in eixos]
    assert "persona" in eixo_ids
    assert "branding" in eixo_ids
    assert "linha_editorial" in eixo_ids
    assert "copywriting" in eixo_ids

    # Eixo Persona VoC
    p = next(e for e in eixos if e["id"] == "persona")
    assert "Dores Viscerais" in str(p["sections"])
    assert len(p["voc_quotes"]) >= 1

    # Eixo Branding
    b = next(e for e in eixos if e["id"] == "branding")
    assert "Category POV" in str(b["sections"])

    # Eixo Linha Editorial 60/40
    le = next(e for e in eixos if e["id"] == "linha_editorial")
    assert "Binet & Field" in str(le["sections"])

    # Eixo Copywriting
    c = next(e for e in eixos if e["id"] == "copywriting")
    assert "Big Idea" in str(c["sections"])
    assert "Ganchos Magnéticos" in str(c["sections"])
    assert "Carta de Vendas" in str(c["sections"])

    # Slides da Apresentação
    slides = data["slides"]
    assert len(slides) >= 10
    slide_titles = [s["title"] for s in slides]
    assert any("Persona" in t for t in slide_titles)
    assert any("Category POV" in t for t in slide_titles)
    assert any("60/40" in t for t in slide_titles)
    assert any("Big Idea" in t for t in slide_titles)


def test_meeting_store_lifecycle(tmp_path: Path):
    """Valida o ciclo de vida e persistência da Reunião de Consultoria."""
    store = MeetingStore(base_dir=tmp_path / "meetings")

    meeting = store.get_meeting(999, tenant_name="Empresa Teste", founder_name="Carlos")
    assert meeting["tenant_id"] == 999
    assert meeting["status"] == "agendada"
    assert "meet.google.com" in meeting["meet_url"]
    assert len(meeting["agenda"]) == 5

    # Atualiza dados da reunião
    updated = store.update_meeting(
        999,
        scheduled_at="2026-12-05 às 14:00",
        meet_url="https://meet.google.com/novo-link-mz",
        status="concluida",
    )
    assert updated["meet_url"] == "https://meet.google.com/novo-link-mz"
    assert updated["status"] == "concluida"
    assert updated["status_label"] == "Consultoria Realizada com Sucesso"


def test_studio_tier_grants_consulting_and_full_library(db_session: Session, test_consulting_tenant):
    """Garante que compras via ASAAS_CHECKOUT_STUDIO_ANNUAL (tier='studio') liberam Consultoria + Swipe File completo."""
    user, tenant = test_consulting_tenant
    tenant.falsa_crenca = "Consultas superficiais de 10 minutos"
    tenant.maior_medo = "Perder autoridade para clínicas populares"
    tenant.transformacao_desejada = "Agenda particular disputada"
    tenant.map_status = "ready"
    db_session.commit()
    ent = db_session.query(AccountEntitlement).filter(AccountEntitlement.user_id == user.id).first()
    ent.tier = "studio"
    ent.billing_status = "active"
    db_session.commit()

    access = resolve_access(db_session, user, use_cache=False)
    assert access.is_consulting is True
    assert access.has("consultoria_dossiers") is True
    assert access.has("consultoria_meeting") is True
    assert access.has("library_full") is True


def test_swipe_file_limited_quota_for_pro_vs_full_for_consulting(db_session: Session, test_consulting_tenant):
    """Valida enforcement real do Swipe File: Assinatura Pro tem cota limitada (20 amostras); Consultoria tem 100%."""
    from modules.billing.access import invalidate
    from routers.library import list_library_items, SWIPE_LIMITED_SAMPLE_QUOTA

    user, tenant = test_consulting_tenant
    tenant.falsa_crenca = "Consultas superficiais de 10 minutos"
    tenant.maior_medo = "Perder autoridade para clínicas populares"
    tenant.transformacao_desejada = "Agenda particular disputada"
    tenant.map_status = "ready"
    db_session.commit()
    ent = db_session.query(AccountEntitlement).filter(AccountEntitlement.user_id == user.id).first()

    # 1. Como Assinatura Comum (pro) -> acesso limitado
    ent.tier = "pro"
    ent.billing_status = "active"
    db_session.commit()
    invalidate(user.id)

    res_pro = list_library_items(q=None, category=None, item_type=None, limit=50, offset=0, current_user=user, db=db_session)
    assert res_pro["has_full_access"] is False
    assert res_pro["access_mode"] == "limited"
    assert res_pro["unlocked_global_quota"] == SWIPE_LIMITED_SAMPLE_QUOTA
    if res_pro["total"] > SWIPE_LIMITED_SAMPLE_QUOTA:
        unlocked_count = sum(1 for it in res_pro["items"] if not it["is_locked"])
        locked_count = sum(1 for it in res_pro["items"] if it["is_locked"])
        assert unlocked_count == SWIPE_LIMITED_SAMPLE_QUOTA
        assert locked_count > 0

    # 2. Como Consultoria Anual -> acervo 100% liberado
    ent.tier = "consultoria_anual"
    db_session.commit()
    invalidate(user.id)

    res_consult = list_library_items(q=None, category=None, item_type=None, limit=50, offset=0, current_user=user, db=db_session)
    assert res_consult["has_full_access"] is True
    assert res_consult["access_mode"] == "full"
    assert all(not it["is_locked"] for it in res_consult["items"])


def test_consultoria_admin_console_and_pro_restriction(db_session: Session, test_consulting_tenant):
    """Valida bloqueio de slides para Pro e liberação via Console do Estrategista (grant-consulting)."""
    from fastapi import HTTPException
    from modules.billing.access import invalidate
    from routers.consultoria import (
        GrantConsultingRequest,
        get_presentation_slides,
        grant_consulting_package_admin,
        list_consulting_clients_admin,
    )

    client_user, client_tenant = test_consulting_tenant
    ent = db_session.query(AccountEntitlement).filter(AccountEntitlement.user_id == client_user.id).first()
    ent.tier = "pro"
    ent.billing_status = "active"
    db_session.commit()
    invalidate(client_user.id)

    # 1. Cliente Pro não pode acessar slides da Consultoria nem listar carteira admin
    with pytest.raises(HTTPException) as exc_slides:
        get_presentation_slides(tenant_id=None, current_user=client_user, db=db_session)
    assert exc_slides.value.status_code == 403

    with pytest.raises(HTTPException) as exc_admin:
        list_consulting_clients_admin(current_user=client_user, db=db_session)
    assert exc_admin.value.status_code == 403

    # 2. Admin / Estrategista lista clientes e ativa Consultoria Anual com 1 clique
    admin_user = db_session.query(User).filter(User.role == "admin").first()
    if not admin_user:
        admin_user = User(email="strategist_admin@test.com", hashed_password="pw", role="admin", name="Estrategista Admin")
        db_session.add(admin_user)
        db_session.commit()

    admin_list = list_consulting_clients_admin(current_user=admin_user, db=db_session)
    assert admin_list["total_clients"] >= 1

    granted = grant_consulting_package_admin(
        tenant_id=client_tenant.id,
        payload=GrantConsultingRequest(tier="consultoria_anual", duration_days=370, notes="Piloto Coorte 1"),
        current_user=admin_user,
        db=db_session,
    )
    assert granted["status"] == "success"
    assert granted["tier"] == "consultoria_anual"

    # 3. Agora o cliente consegue acessar seus slides imediatamente
    slides_res = get_presentation_slides(tenant_id=None, current_user=client_user, db=db_session)
    assert slides_res["is_consulting_client"] is True
    assert slides_res["total_slides"] >= 10


def test_frente3_cohort_store_and_pilot_enrollment(tmp_path: Path, db_session: Session):
    """Valida a Frente 3: CohortStore, cadastro de piloto em 1 clique, convite WhatsApp e marcos D+0..D+14."""
    from modules.consultoria.cohort_store import CohortStore

    store = CohortStore(file_path=tmp_path / "cohort_test.json", target_size=10)
    member = store.enroll_member(
        tenant_id=501,
        user_id=901,
        client_name="Dra. Camila Teste",
        business_name="Instituto Camila",
        email="camila.piloto@test.com",
        niche="Marketing & Gestão",
        plan_tier="consultoria_anual",
        social_handle="@dra_camila",
    )
    assert member["tenant_id"] == 501
    assert member["milestones"]["d0_meeting_delivered"] is False

    store.update_milestones(
        501,
        {"d0_meeting_delivered": True, "d7_weekly_report_done": True},
        notes="Reunião realizada com 4 PDFs entregues",
    )
    summary = store.compute_summary(pmf_summary={"very_disappointed_pct": 50.0, "total_responses": 2})
    assert summary["enrolled_count"] == 1
    assert summary["remaining_slots"] == 9
    assert summary["d0_delivered_rate"] == 100.0
    assert summary["d7_activation_rate"] == 100.0
    assert summary["pmf_very_disappointed_pct"] == 50.0
    assert summary["gate_ready_to_scale"] is False  # Ainda falta completar os 10 pilotos

    # Valida novos valores oficiais P0.3 (SaaS Recorrente vs. Consultoria Avulsa R$ 1.000)
    pro = get_plan_by_id("pro")
    growth = get_plan_by_id("growth")
    consultoria = get_plan_by_id("consultoria_anual")
    partner = get_plan_by_id("partner")
    assert pro["monthly_brl"] == 49.0
    assert pro["annual_total_brl"] == 490.0
    assert growth["monthly_brl"] == 147.0
    assert consultoria["annual_total_brl"] == 1000.0
    assert consultoria["billing_model"] == "one_time_service"
    assert partner["monthly_brl"] == 297.0
    assert partner["extra_workspace_monthly_brl"] == 59.0


def test_real_time_views_simulator_and_lead_capture():
    """Valida o Simulador de Views em Tempo Real (6 eixos empíricos + projeção de views + captura de lead)."""
    from routers.public_simulator import ViewSimulationRequest, simulate_views_and_capture_lead

    req = ViewSimulationRequest(
        name="Dr. Rafael Nutricionista",
        email="rafael.nutri@test.com",
        phone="11999998888",
        niche="Nutrição Clínica & Emagrecimento",
        followers_band="5k_25k",
        swipe_template_id="carta_01_bifurcacao",
        hook_text="Temos lado a lado duas pessoas igualmente disciplinadas. Uma já eliminou 10kg. A outra ainda depende de dietas restritivas. O que separou as duas?",
        myth_break_text="Não é metabolismo acelerado, nem o treino em dobro, tampouco fármacos. O corpo não reage a quem trabalha dobrado — reage a quem reproduz o esforço certo.",
        mechanism_text="Quando você ajusta a resposta inflamatória e a janela de saciedade no protocolo clínico, a fome noturna desaparece em 14 dias.",
        cta_text="Comente METABOLISMO aqui embaixo que eu te envio no Direct os 3 marcadores que avalio na consulta.",
    )
    res = simulate_views_and_capture_lead(req)
    assert res["status"] == "success"
    assert res["lead_captured"] is True

    sim = res["simulation"]
    assert sim["overall_score"] >= 80.0
    assert sim["projected_views_max"] >= 100000
    assert len(sim["axes"]) == 6
    axis_ids = {a["id"] for a in sim["axes"]}
    assert axis_ids == {"retention", "identification", "timing", "likes_saves", "comments", "action"}


def test_clerk_exchange_blocks_admin_and_handles_payment_adherence(
    db_session: Session, monkeypatch
):
    """
    Valida toda a arquitetura Clerk + Aderência de Pagamento Asaas:
    1. Admin tentando entrar via Clerk recebe HTTP 403 (exclusivo Google Authenticator).
    2. Cliente cujo e-mail Clerk coincide com compra paga no Asaas libera plano pago imediatamente.
    3. Cliente cujo e-mail Clerk NÃO coincide com compra paga recebe trial de 7 dias.
    4. Cliente no trial de 7 dias pode vincular sua compra feita com outro e-mail via /api/billing/claim-purchase.
    """
    import uuid
    from datetime import timedelta
    from fastapi import HTTPException
    from modules.auth import clerk_service
    from routers.auth import ClerkExchangeRequest, clerk_session_exchange
    from routers.billing import ClaimPurchaseRequest, claim_purchase_by_email

    tag = uuid.uuid4().hex[:8]
    admin_email = f"admin_clerk_test_{tag}@test.com"
    paid_email = f"buyer_asaas_{tag}@test.com"
    clerk_other_email = f"clerk_personal_{tag}@test.com"

    created_user_ids = []
    try:
        # Setup 1: Admin user
        admin_u = User(
            name="Admin Teste",
            email=admin_email,
            hashed_password="pw",
            role="admin",
            is_active=True,
        )
        db_session.add(admin_u)
        db_session.flush()
        created_user_ids.append(admin_u.id)

        # Setup 2: Cliente com compra paga no Asaas (webhook)
        buyer_u = User(
            name="Comprador Asaas",
            email=paid_email,
            hashed_password="pw",
            role="client",
            is_active=True,
        )
        db_session.add(buyer_u)
        db_session.flush()
        created_user_ids.append(buyer_u.id)

        buyer_tenant = Tenant(
            owner_id=buyer_u.id,
            name="Marca Comprador",
            social_handle=f"@buyer_{tag}",
            niche="Consultoria",
        )
        db_session.add(buyer_tenant)
        db_session.flush()

        buyer_ent = AccountEntitlement(
            user_id=buyer_u.id,
            tenant_id=buyer_tenant.id,
            tier="pro",
            billing_status="active",
            paid_until=datetime.now(timezone.utc) + timedelta(days=30),
            asaas_customer_id=f"cus_test_{tag}",
            source="webhook",
        )
        db_session.add(buyer_ent)
        db_session.commit()

        # Caso 1: Admin bloqueado no Clerk (403)
        monkeypatch.setattr(
            clerk_service,
            "verify_clerk_session_token",
            lambda _tok: {
                "clerk_user_id": f"user_admin_{tag}",
                "email": admin_email,
                "name": "Admin Teste",
                "image_url": "",
            },
        )
        with pytest.raises(HTTPException) as exc_admin:
            clerk_session_exchange(ClerkExchangeRequest(clerk_token="fake_admin_tok"), db=db_session)
        assert exc_admin.value.status_code == 403

        # Caso 2: Cliente entra no Clerk com o MESMO e-mail da compra Asaas -> plano pago imediato
        monkeypatch.setattr(
            clerk_service,
            "verify_clerk_session_token",
            lambda _tok: {
                "clerk_user_id": f"user_buyer_{tag}",
                "email": paid_email,
                "name": "Comprador Asaas",
                "image_url": "",
            },
        )
        res_paid = clerk_session_exchange(ClerkExchangeRequest(clerk_token="fake_paid_tok"), db=db_session)
        assert res_paid["status"] == "success"
        assert res_paid["matched_paid_purchase"] is True
        assert res_paid["access"]["tier"] == "pro"
        assert res_paid["access"]["status"] == "active"

        # Caso 3: Cliente entra no Clerk com OUTRO e-mail -> recebe apenas 7 dias de trial
        monkeypatch.setattr(
            clerk_service,
            "verify_clerk_session_token",
            lambda _tok: {
                "clerk_user_id": f"user_other_{tag}",
                "email": clerk_other_email,
                "name": "Cliente Outro Email",
                "image_url": "",
            },
        )
        res_trial = clerk_session_exchange(ClerkExchangeRequest(clerk_token="fake_trial_tok"), db=db_session)
        assert res_trial["status"] == "success"
        assert res_trial["matched_paid_purchase"] is False
        assert res_trial["access"]["tier"] == "trial"
        assert res_trial["access"]["trial_days_left"] == 7

        other_user = db_session.query(User).filter(User.email == clerk_other_email).first()
        assert other_user is not None
        created_user_ids.append(other_user.id)

        # Caso 4: Cliente no trial vincula a compra feita no Asaas com o e-mail original
        res_claim = claim_purchase_by_email(
            ClaimPurchaseRequest(purchase_email=paid_email),
            current_user=other_user,
            db=db_session,
        )
        assert res_claim["status"] == "success"
        assert res_claim["tier"] == "pro"
        assert res_claim["access"]["tier"] == "pro"
        assert res_claim["access"]["status"] == "active"

        # Verifica que o placeholder original foi cancelado/transferido para evitar duplicidade
        db_session.refresh(buyer_ent)
        assert buyer_ent.billing_status == "canceled"
    finally:
        # Limpeza completa dos dados de teste
        db_session.rollback()
        if created_user_ids:
            db_session.query(AccountEntitlement).filter(
                AccountEntitlement.user_id.in_(created_user_ids)
            ).delete(synchronize_session=False)
            db_session.query(Tenant).filter(
                Tenant.owner_id.in_(created_user_ids)
            ).delete(synchronize_session=False)
            db_session.query(User).filter(
                User.id.in_(created_user_ids)
            ).delete(synchronize_session=False)
            db_session.commit()


def test_integrated_studio_gate_editorial_line_templates_and_surveillance(
    db_session: Session,
):
    """
    Valida o Estúdio Integrado OverDelivery:
    1. Gate bloqueia cliente sem Formulário do Negócio e sem Estudo Completo entregue.
    2. Após preencher o Formulário (ClientBriefing) e ter o Estudo Completo (PersonaStudy complete),
       o Estúdio destrava automaticamente.
    3. A Linha Editorial vem pré-feita peça a peça (3x, 5x ou 7x) com base nos 4 Pilares.
    4. POST /api/content/apply-template molda blocos 50/50 + Template de Legenda do Swipe File.
    5. POST /api/content/mark-ready salva a peça como 'ready_monitoring' e ativa o Radar à Espreita.
    """
    import uuid
    from fastapi import HTTPException
    from database.marco_zero_models import ContentAsset
    from database.models import ClientBriefing, PersonaStudy
    from routers.content_studio import (
        ApplyTemplateRequest,
        MarkReadyRequest,
        apply_studio_template,
        get_studio_attribution,
        get_studio_workspace,
        mark_content_ready_and_watch,
    )

    tag = uuid.uuid4().hex[:8]
    u = User(
        name="Dr. Henrique Studio",
        email=f"studio_gate_{tag}@test.com",
        hashed_password="pw",
        role="client",
        is_active=True,
    )
    db_session.add(u)
    db_session.flush()

    t = Tenant(
        owner_id=u.id,
        name=f"Clínica Henrique {tag}",
        social_handle=f"@dr_henrique_{tag}",
        niche="Medicina Integrativa & Performance",
        map_status="draft",
    )
    db_session.add(t)
    db_session.commit()

    try:
        # 1. Sem formulário e sem estudo -> studio_unlocked = False e apply-template retorna 403
        ws_locked = get_studio_workspace(cadence="crescimento_5x", current_user=u, db=db_session)
        assert ws_locked["studio_unlocked"] is False
        assert ws_locked["prerequisites"]["form_completed"] is False
        assert ws_locked["prerequisites"]["study_delivered"] is False

        with pytest.raises(HTTPException) as exc_locked:
            apply_studio_template(
                ApplyTemplateRequest(title="Peça Bloqueada"),
                current_user=u,
                db=db_session,
            )
        assert exc_locked.value.status_code == 403

        # 2. Preenche Formulário do Negócio + entrega Estudo dos 4 Pilares
        briefing = ClientBriefing(
            tenant_id=t.id,
            project_name=t.name,
            niche=t.niche,
            answers={
                "brand_name": t.name,
                "niche": t.niche,
                "problem_solved": "exaustão crônica às 15h com exames laboratoriais ditos normais",
                "tangible_result": "recuperar foco e vitalidade celular em 30 dias",
                "common_enemy": "consultas de 10 minutos que olham apenas TSH isolado",
                "differentiation": "Protocolo de Conversão Periférica & Ritmo Mitocondrial",
            },
        )
        db_session.add(briefing)

        study = PersonaStudy(
            tenant_id=t.id,
            status="complete",
            phase="complete",
            platforms_config={"method": "PRISMA", "depth": "profundo"},
            synthesis_result={
                "fase_p": {
                    "commercial_bottleneck": "pacientes céticos após diagnósticos superficiais",
                },
                "fase_i": {
                    "segments": [
                        {
                            "segment_name": "Executivo Exausto",
                            "anxieties": "exaustão às 15h mesmo com hemograma padrão normal",
                        }
                    ],
                    "odi_outcomes": [
                        {"outcome": "acordar com energia e foco mental estável o dia inteiro"}
                    ],
                },
                "fase_s": {
                    "positioning_options": [
                        {
                            "name": "Medicina de Precisão",
                            "thesis": "Exames normais de convênio detectam doença instalada, não vitalidade celular.",
                            "right_to_win": "Protocolo Mitocondrial 360",
                        }
                    ]
                },
                "fase_m": {
                    "editorial_territories": [
                        {"name": "Autópsia do Exame Normal", "hook": "Por que seu exame diz normal", "angle": "Contraste"},
                        {"name": "Mecanismo Mitocondrial", "hook": "O marcador esquecido", "angle": "Autoridade"},
                    ]
                },
            },
        )
        db_session.add(study)
        db_session.commit()

        # 3. Agora o Estúdio está destravado com Linha Editorial pré-montada e DNA dos 4 pilares
        ws_unlocked = get_studio_workspace(cadence="crescimento_5x", current_user=u, db=db_session)
        assert ws_unlocked["studio_unlocked"] is True
        assert len(ws_unlocked["editorial_line"]) == 5
        assert len(ws_unlocked["content_templates"]) >= 8
        assert len(ws_unlocked["caption_templates"]) >= 6
        assert "TSH" in ws_unlocked["study_dna"]["common_enemy"]

        # 4. Aplica Template 50/50 (Carta nº 14 + Legenda nº 02)
        first_slot = ws_unlocked["editorial_line"][0]
        applied = apply_studio_template(
            ApplyTemplateRequest(
                title=first_slot["title"],
                format="Reels",
                pillar=first_slot["pillar"],
                content_template_id="carta_14_autopsia",
                caption_template_id="legenda_02_autopsia",
            ),
            current_user=u,
            db=db_session,
        )
        assert applied["success"] is True
        assert len(applied["content"]["blocks"]) >= 5
        assert any(b["role"] == "identity_50" for b in applied["content"]["blocks"])
        assert len(applied["caption"]["hook_line"]) > 15

        # 5. Marca como Conteúdo Pronto -> Entra no Radar à Espreita
        ready_res = mark_content_ready_and_watch(
            MarkReadyRequest(
                editorial_slot_id=first_slot["slot_id"],
                title=first_slot["title"],
                format="Reels",
                pillar=first_slot["pillar"],
                content_template_id="carta_14_autopsia",
                content_template_name=applied["content"]["swipe_letter"],
                caption_template_id="legenda_02_autopsia",
                caption_template_name=applied["caption"]["caption_template_name"],
                script_blocks=applied["content"]["blocks"],
                assembled_script="Bloco 1...\nBloco 2...",
                caption_hook=applied["caption"]["hook_line"],
                assembled_caption=applied["caption"]["assembled_caption"],
            ),
            current_user=u,
            db=db_session,
        )
        assert ready_res["success"] is True
        assert ready_res["status"] == "ready_monitoring"
        assert ready_res["tracking_code"].startswith("MZ-")

        # 6. Verifica que a peça aparece na fila do Radar à Espreita na Auditoria
        attr = get_studio_attribution(current_user=u, db=db_session)
        assert attr["summary"]["watching_count"] >= 1
        assert any(wp["id"] == ready_res["piece_id"] for wp in attr["watching_pieces"])
    finally:
        db_session.rollback()
        db_session.query(ContentAsset).filter(ContentAsset.tenant_id == t.id).delete(synchronize_session=False)
        db_session.query(PersonaStudy).filter(PersonaStudy.tenant_id == t.id).delete(synchronize_session=False)
        db_session.query(ClientBriefing).filter(ClientBriefing.tenant_id == t.id).delete(synchronize_session=False)
        db_session.query(Tenant).filter(Tenant.id == t.id).delete(synchronize_session=False)
        db_session.query(User).filter(User.id == u.id).delete(synchronize_session=False)
        db_session.commit()


def test_curated_3_module_letters_consumption_and_studio_supply(
    db_session: Session, test_consulting_tenant
):
    """
    Valida que o Swipe File consome as 71+ Cartas Curadas no modelo de 3 Módulos
    (Módulo 1: Carta, Módulo 2: Debriefing Estratégico, Módulo 3: Ganchos, Templates e Aplicação),
    salva novas cartas nesse mesmo padrão e abastece diretamente o Estúdio 50/50.
    """
    from database.marco_zero_models import LibraryItem, LibraryItemStudy
    from routers.content_studio import (
        ApplyTemplateRequest,
        apply_studio_template,
        get_studio_workspace,
        transpose_swipe_letter_for_client,
    )
    from routers.library import (
        CreateLibraryItemRequest,
        create_library_item,
        list_library_items,
    )

    user, tenant = test_consulting_tenant
    tenant.falsa_crenca = "Consultas superficiais de 10 minutos"
    tenant.maior_medo = "Perder autoridade para clínicas populares"
    tenant.transformacao_desejada = "Agenda particular disputada"
    tenant.map_status = "ready"
    db_session.commit()

    # 1. Lista as cartas curadas do Swipe File (curated_only=True)
    res_lib = list_library_items(
        q=None,
        category=None,
        item_type=None,
        curated_only=True,
        limit=100,
        offset=0,
        current_user=user,
        db=db_session,
    )
    assert res_lib["total"] >= 71
    sample = res_lib["items"][0]
    assert sample["has_curated_study"] is True
    assert len(sample["module_1_letter"]) > 100
    assert len(sample["module_2_debriefing"]) > 100
    assert len(sample["module_3_application"]) > 100
    assert isinstance(sample["framework_stages"], list)
    assert isinstance(sample["hook_variations"], list)
    m3d = sample.get("module_3_deliverables") or {}
    for key in (
        "big_idea",
        "five_hooks",
        "ad_template",
        "carousel_template",
        "editorial_line",
        "topic_bank_24",
        "offer_engineering",
        "guarantee_engineering",
        "contemporary_applications",
    ):
        assert key in m3d, f"Missing module_3_deliverables key: {key}"
    assert len(m3d["ad_template"]["stages"]) >= 5
    assert len(m3d["carousel_template"]["slides"]) >= 6
    assert len(m3d["editorial_line"]["pillars"]) >= 4
    assert len(m3d["topic_bank_24"]["items"]) >= 8

    # 2. Abastece o Estúdio com uma carta curada real do banco (ex.: Study #71 / Item #3556)
    ws = get_studio_workspace(cadence="crescimento_5x", current_user=user, db=db_session)
    assert len(ws["swipe_highlights"]) >= 50
    top_curated = ws["swipe_highlights"][0]
    assert top_curated["id"].startswith("db-")

    applied = apply_studio_template(
        ApplyTemplateRequest(
            title="Janela de Convergência no Meu Mercado",
            format="Reels",
            pillar="Autoridade Técnica",
            content_template_id="carta_01_bifurcacao",
            caption_template_id="legenda_01_contraste",
            swipe_letter_id=top_curated["id"],
        ),
        current_user=user,
        db=db_session,
    )
    assert applied["success"] is True
    assert applied["content"]["curated_dossier"] is not None
    assert applied["content"]["curated_dossier"]["title"] == top_curated["title"]
    assert applied["content"]["curated_dossier"]["prisma_transposition"]["prisma_ready"] is True

    # 2a. Valida o Motor de Transposição (Swipe x PRISMA 4 Pilares)
    transposed = transpose_swipe_letter_for_client(
        letter_id=top_curated["id"],
        current_user=user,
        db=db_session,
    )
    assert transposed["prisma_ready"] is True
    assert set(transposed["prisma_bridge"].keys()) == {"mercado", "persona", "branding", "estrategia"}
    assert len(transposed["transposed_hooks"]) >= 3
    assert len(transposed["transposed_pillars"]) >= 6
    assert len(transposed["transposed_topics_24"]) >= 18
    assert all(tp.get("client_title") and tp.get("primary_prisma_pillar") for tp in transposed["transposed_topics_24"])

    # 2b. Valida Template de Anúncio (10 etapas), Carrossel (12 slides) e Carta de Vendas (Engenharia Reversa)
    applied_ad = apply_studio_template(
        ApplyTemplateRequest(
            title="Anúncio de Conversão · Protocolo Clínico",
            format="Anúncio",
            pillar="Conversão",
            content_template_id="carta_anuncio_10_etapas",
            caption_template_id="legenda_06_conversao",
            swipe_letter_id=top_curated["id"],
        ),
        current_user=user,
        db=db_session,
    )
    assert len(applied_ad["content"]["blocks"]) >= 5

    applied_carousel = apply_studio_template(
        ApplyTemplateRequest(
            title="Carrossel 12 Slides · Quebra de Crença",
            format="Carrossel",
            pillar="Quebra de Crenças",
            content_template_id="carta_01_bifurcacao",
            caption_template_id="legenda_01_contraste",
            swipe_letter_id=top_curated["id"],
        ),
        current_user=user,
        db=db_session,
    )
    assert len(applied_carousel["content"]["blocks"]) >= 6

    applied_sales = apply_studio_template(
        ApplyTemplateRequest(
            title="Carta de Vendas Completa do Cliente",
            format="Carta de Vendas",
            pillar="Oferta & Conversão",
            content_template_id="carta_vendas_cliente",
            caption_template_id="legenda_06_conversao",
            swipe_letter_id=top_curated["id"],
        ),
        current_user=user,
        db=db_session,
    )
    assert len(applied_sales["content"]["blocks"]) == 8
    sales_tags = " ".join(b["tag"] for b in applied_sales["content"]["blocks"])
    assert "STATUS QUO" in sales_tags
    assert "BIG IDEA" in sales_tags
    assert "MECANISMO" in sales_tags
    assert "OFERTA" in sales_tags
    assert "GARANTIA" in sales_tags

    # 3. Salva uma nova carta seguindo o modelo de 3 Módulos via POST /api/library/items
    created = create_library_item(
        CreateLibraryItemRequest(
            title="Carta Teste 3 Módulos · Marco Zero",
            category="Hall da Fama",
            original_author="Eugene Schwartz",
            niche="Saúde & Longevidade",
            framework="Quebra de Paradigma + Mecanismo Bioquímico",
            unique_mechanism_type="Desmistificação Tática",
            unique_mechanism="Ativação Mitocondrial",
            big_idea="A fadiga às 15h não é falta de sono — é bloqueio de conversão celular.",
            hook="Por que dormir 8 horas não resolve sua exaustão às 15h?",
            body_text="MÓDULO 1 — Transcrição integral da carta histórica...",
            study_text="MÓDULO 2 — Debriefing estratégico e arquitetura persuasiva...",
            practical_implementation='MÓDULO 3 — Ganchos e aplicação prática. BIG IDEA REUTILIZÁVEL "Quando você corrige a raiz celular, o sintoma desaparece."',
            actionable_steps=["Passo 1: Diagnosticar a dor", "Passo 2: Apresentar o mecanismo"],
            key_takeaways=["Lição 1: Nunca culpe o cliente"],
            target_niches=["Medicina Integrativa", "Nutrição Clínica"],
        ),
        current_user=user,
        db=db_session,
    )
    created_id = created["id"]
    try:
        assert created["success"] is True
        assert created["item"]["has_curated_study"] is True
        assert "MÓDULO 2" in created["item"]["module_2_debriefing"]
        assert "MÓDULO 3" in created["item"]["module_3_application"]
    finally:
        db_session.query(LibraryItemStudy).filter(
            LibraryItemStudy.library_item_id == created_id
        ).delete(synchronize_session=False)
        db_session.query(LibraryItem).filter(
            LibraryItem.id == created_id
        ).delete(synchronize_session=False)
        db_session.commit()
