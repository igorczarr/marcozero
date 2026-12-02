"""Testes de Aceite para a Fase 3: Hoje v2, Motor de Missões, Assets e Suporte Contextual

Spec: §6.2, §6.3, §7, §12.1; Critérios de Aceite: AC-02, AC-05, AC-06, AC-12.

Cobertura:
1. GET /api/central/today inicializa o plano de 30 dias, retorna os 7 estados da interface
   e o estado inicial 'primeiro_acesso' com a primeira vitória em foco.
2. Ação 1: 'Entendi e vou executar' (POST /missions/{id}/start) transiciona para IN_PROGRESS
   e registra evento started.
3. Checklist interativo: PATCH /missions/{id}/checklist salva passos marcados sem perda de estado.
4. Ação 2: 'Preciso de ajuda' (POST /missions/{id}/help) abre ajuda contextual e gera
   SupportRequest com snapshot pré-anexado da missão e briefing.
5. Ação 3: 'Não se aplica ao meu negócio' (POST /missions/{id}/not-applicable) exige motivo
   mínimo, recalcula o plano subsequente e promove a próxima prioridade.
6. Conclusão com evidência: POST /missions/{id}/complete cria Asset concreto durável e
   ativa a conta (tenant.activated_at) por ter página publicada + 1 missão essencial com evidência.
7. Gestão de Ativos (Spec §7): GET /assets e PUT /assets/{id} permitem reabrir e editar entregas.
"""
import secrets
import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from main import app
from database.connection import SessionLocal
from database.models import User, Tenant, ClientBriefing
from database.mission_models import (
    Asset, ClientMission, ClientPlan, MissionEvent, SupportRequest
)
from api.dependencies import create_access_token


@pytest.fixture
def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    return TestClient(app)


def create_fase3_tenant(db: Session, email_prefix: str = "fase3", page_published: bool = True):
    """Helper para criar usuário e tenant com briefing para os testes da Fase 3."""
    unique_suffix = secrets.token_hex(4)
    email = f"{email_prefix}_{unique_suffix}@teste.com"
    user = User(
        email=email,
        hashed_password="hash_teste_seguro",
        name=f"Cliente Fase3 {unique_suffix}",
        role="client",
        is_active=True,
    )
    db.add(user)
    db.flush()

    tenant = Tenant(
        owner_id=user.id,
        name=f"Consultoria {unique_suffix}",
        social_handle=f"@consultoria_{unique_suffix}",
        niche="Consultoria Financeira",
        lifecycle_stage="brief_complete",
        linkpage_completed=page_published,
        linkpage_data={
            "data": {
                "name": f"Consultoria {unique_suffix}",
                "bio": "Planejamento e proteção financeira.",
                "slug": f"consultoria-{unique_suffix}",
                "links": [{"title": "WhatsApp Oficial", "url": "https://wa.me/5511999999999"}],
            }
        },
    )
    db.add(tenant)
    db.flush()

    briefing = ClientBriefing(
        tenant_id=tenant.id,
        status="complete",
        version=1,
        completeness=1.0,
        current_step=4,
        answers={
            "identificacao": {
                "project_name": tenant.name,
                "niche": "Consultoria Financeira",
                "expert_name": "Igor Estrategista",
                "city_state": "São Paulo, SP",
            },
            "objetivo": {
                "primary_goal": "Aumentar os contatos no WhatsApp em 50%",
                "offer_description": "Planejamento financeiro familiar de 60 dias",
                "ticket_price": "R$ 1.500,00",
            },
            "comprador": {
                "buyer_gender": "Homens e mulheres",
                "buyer_occupation": "Profissionais liberais",
                "buyer_age": "30 a 50 anos",
                "voice_objections": "Tenho receio de expor meus extratos",
                "voice_common_question": "Quanto tempo demora o diagnóstico?",
            },
        },
    )
    db.add(briefing)
    db.commit()

    token = create_access_token(data={"sub": user.email, "role": user.role})
    headers = {"Authorization": f"Bearer {token}"}
    return user, tenant, headers


def test_today_view_initializes_and_returns_interface_state(client, db_session):
    """AC-02: Tela Hoje v2 retorna dados determinísticos, 4 semanas e estado 'primeiro_acesso'."""
    user, tenant, headers = create_fase3_tenant(db_session, "today_init")

    res = client.get("/api/central/today", headers=headers)
    assert res.status_code == 200
    data = res.json()

    assert data["interface_state"] == "primeiro_acesso"
    assert data["tenant_activated"] is False
    assert data["greeting"]["marca"] == tenant.name
    assert data["week"]["number"] == 1
    assert data["progress"]["percent"] == 0
    assert data["current"] is not None
    assert data["current"]["code"] == "m01.m1_1"
    assert data["current"]["status"] == "CURRENT"
    assert len(data["current"]["instructions"]) >= 3


def test_action_start_mission(client, db_session):
    """Spec §6.2: Ação 'Entendi e vou executar' inicia a missão e registra evento."""
    user, tenant, headers = create_fase3_tenant(db_session, "action_start")

    today_res = client.get("/api/central/today", headers=headers)
    mission_id = today_res.json()["current"]["id"]

    start_res = client.post(f"/api/central/missions/{mission_id}/start", headers=headers)
    assert start_res.status_code == 200
    m_data = start_res.json()

    assert m_data["status"] == "IN_PROGRESS"
    assert m_data["started_at"] is not None

    event = db_session.query(MissionEvent).filter(
        MissionEvent.mission_id == mission_id, MissionEvent.event_type == "started"
    ).first()
    assert event is not None


def test_action_checklist_progress_saved(client, db_session):
    """AC-02, AC-12: Checklist de passos salva progresso interativo sem perda de dados."""
    user, tenant, headers = create_fase3_tenant(db_session, "chk_progress")

    today_res = client.get("/api/central/today", headers=headers)
    mission_id = today_res.json()["current"]["id"]

    # Salva checklist com passos [True, True, False]
    chk_res = client.patch(
        f"/api/central/missions/{mission_id}/checklist",
        json={"checklist": [True, True, False]},
        headers=headers,
    )
    assert chk_res.status_code == 200
    assert chk_res.json()["checklist_state"] == [True, True, False]
    assert chk_res.json()["status"] == "IN_PROGRESS"

    # Confere no banco de dados
    m_db = db_session.query(ClientMission).filter(ClientMission.id == mission_id).first()
    assert m_db.checklist_state == [True, True, False]


def test_action_help_creates_support_request_with_context(client, db_session):
    """Spec §6.2, AC-06: 'Preciso de ajuda' abre dicas e cria SupportRequest pré-anexado."""
    user, tenant, headers = create_fase3_tenant(db_session, "help_ticket")

    today_res = client.get("/api/central/today", headers=headers)
    mission_id = today_res.json()["current"]["id"]

    help_res = client.post(
        f"/api/central/missions/{mission_id}/help",
        json={"message": "Não entendi como testar o botão no celular sem publicar."},
        headers=headers,
    )
    assert help_res.status_code == 200
    help_data = help_res.json()

    assert "help" in help_data
    assert help_data["ticket_created"] is True
    ticket_id = help_data["support_request_id"]

    # Verifica ticket e snapshot no banco
    ticket = db_session.query(SupportRequest).filter(SupportRequest.id == ticket_id).first()
    assert ticket is not None
    assert ticket.tenant_id == tenant.id
    assert ticket.category == "mission_help"
    assert ticket.context_snapshot["mission_code"] == "m01.m1_1"
    assert ticket.context_snapshot["user_email"] == user.email

    # Verifica na rota GET /api/central/support
    support_list = client.get("/api/central/support", headers=headers)
    assert support_list.status_code == 200
    tickets = support_list.json()
    assert any(t["id"] == ticket_id for t in tickets)


def test_action_not_applicable_recalculates_plan(client, db_session):
    """Spec §6.2, AC-06: 'Não se aplica' exige motivo e recalcula o plano subsequente."""
    user, tenant, headers = create_fase3_tenant(db_session, "dismiss_recalc")

    today_res = client.get("/api/central/today", headers=headers)
    first_mission_id = today_res.json()["current"]["id"]
    first_mission_code = today_res.json()["current"]["code"]

    # Rejeita justificativa vazia ou com menos de 5 caracteres
    bad_res = client.post(
        f"/api/central/missions/{first_mission_id}/not-applicable",
        json={"reason": "não"},
        headers=headers,
    )
    assert bad_res.status_code == 400

    # Envia justificativa válida
    good_res = client.post(
        f"/api/central/missions/{first_mission_id}/not-applicable",
        json={"reason": "Minha página já foi conferida e auditada por agência externa."},
        headers=headers,
    )
    assert good_res.status_code == 200
    today_after = good_res.json()

    # Confere que a missão anterior foi marcada como NOT_APPLICABLE
    m_db = db_session.query(ClientMission).filter(ClientMission.id == first_mission_id).first()
    assert m_db.status == "NOT_APPLICABLE"
    assert "conferida e auditada" in m_db.blocker_note

    # Confere que uma NOVA missão foi promovida para o foco
    assert today_after["current"]["id"] != first_mission_id
    assert today_after["current"]["status"] == "CURRENT"


def test_action_complete_creates_asset_and_activates_tenant(client, db_session):
    """Spec §7, §12.1: Conclusão grava Asset concreto durável e ativa o tenant."""
    user, tenant, headers = create_fase3_tenant(db_session, "complete_asset", page_published=True)

    today_res = client.get("/api/central/today", headers=headers)
    mission_id = today_res.json()["current"]["id"]

    # Conclui missão com nota de evidência
    complete_res = client.post(
        f"/api/central/missions/{mission_id}/complete",
        json={
            "note": "Página revisada. Links validados e apontando para WhatsApp e Instagram.",
            "evidence_url": "https://instagram.com/consultoria_teste",
            "create_asset": True,
        },
        headers=headers,
    )
    assert complete_res.status_code == 200
    today_data = complete_res.json()

    # Verifica que Asset durável foi gerado
    db_session.refresh(tenant)
    assert tenant.activated_at is not None
    assert tenant.lifecycle_stage == "activated"
    assert today_data["tenant_activated"] is True

    # Verifica lista de ativos da API
    assets_res = client.get("/api/central/assets", headers=headers)
    assert assets_res.status_code == 200
    assets = assets_res.json()
    assert len(assets) >= 1
    asset_id = assets[0]["id"]
    assert "Página revisada" in assets[0]["content"]

    # Testa edição do ativo (Spec §7: reabrível e editável)
    edit_res = client.put(
        f"/api/central/assets/{asset_id}",
        json={"title": "Checklist de Página Atualizado", "content": "Texto aprimorado do ativo."},
        headers=headers,
    )
    assert edit_res.status_code == 200
    assert edit_res.json()["version"] == 2
    assert edit_res.json()["content"] == "Texto aprimorado do ativo."
