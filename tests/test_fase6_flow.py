"""
Testes Automatizados da Fase 6 — Medição e Resultados, Biblioteca e Comunicação
(Spec §5.5, §9, §11, AC-09, AC-10, AC-11, D6)
"""

import uuid
from datetime import datetime, timezone
import pytest
from fastapi.testclient import TestClient

from main import app
from database.connection import get_db
from database.models import (
    Tenant, User, PageVersion, LinkpageEvent, DirectMessage,
    Hypothesis, SelfReportedMetric, PracticalResource
)
from database.mission_models import SupportRequest
from api.dependencies import create_access_token

client = TestClient(app)


@pytest.fixture
def auth_tenant_fase6():
    """Cria um usuário e tenant isolado com página publicada para testes da Fase 6."""
    db = next(get_db())
    unique_id = uuid.uuid4().hex[:8]
    email = f"fase6_tester_{unique_id}@orion.com"

    user = User(
        email=email,
        name=f"Tester Fase 6 {unique_id}",
        hashed_password="mock_hashed_password",
        role="client"
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    tenant = Tenant(
        owner_id=user.id,
        name=f"Consultoria Fase 6 {unique_id}",
        social_handle=f"fase6_{unique_id}",
        niche="Consultoria Empresarial",
        page_status="published",
        published_page_slug=f"slug-fase6-{unique_id}",
        onboarding_completed_at=datetime.now(timezone.utc),
        activated_at=datetime.now(timezone.utc)
    )
    db.add(tenant)
    db.commit()
    db.refresh(tenant)

    # Publicar uma versão da página
    pv = PageVersion(
        tenant_id=tenant.id,
        version_number=1,
        status="published",
        title=tenant.name,
        slug=tenant.published_page_slug,
        model_template="classic",
        data={
            "name": tenant.name,
            "headline": "Especialista em Gestão",
            "primary_cta_label": "Agendar Diagnóstico",
            "whatsapp": "5511999999999",
            "whatsapp_message": "Olá, vim pela página!",
            "links": [{"title": "Artigos", "url": "https://orion.com/artigos"}]
        },
        qa_results={"status": "approved", "score": 100}
    )
    db.add(pv)
    db.commit()

    token = create_access_token({"sub": user.email, "role": user.role})
    headers = {"Authorization": f"Bearer {token}"}

    yield {
        "db": db,
        "user": user,
        "tenant": tenant,
        "slug": tenant.published_page_slug,
        "headers": headers
    }


def test_public_tracking_records_event_and_hashes_ip(auth_tenant_fase6):
    """Verifica se o rastreamento público registra eventos honestamente e anonimiza o IP via HMAC (AC-09)."""
    slug = auth_tenant_fase6["slug"]
    db = auth_tenant_fase6["db"]
    tenant = auth_tenant_fase6["tenant"]

    # Dispara page_view público
    res = client.post(
        f"/api/client-portal/public/linkpage/{slug}/track",
        json={"event_type": "page_view", "session_id": "sess_123"},
        headers={"X-Forwarded-For": "203.0.113.195", "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    )
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    # Dispara clique no whatsapp
    res2 = client.post(
        f"/api/client-portal/public/linkpage/{slug}/track",
        json={"event_type": "whatsapp_click", "session_id": "sess_123"},
        headers={"X-Forwarded-For": "203.0.113.195", "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0)"}
    )
    assert res2.status_code == 200

    # Verifica no banco que o IP não foi gravado em texto puro
    ev = db.query(LinkpageEvent).filter(
        LinkpageEvent.tenant_id == tenant.id,
        LinkpageEvent.event_type == "whatsapp_click"
    ).first()
    assert ev is not None
    assert ev.ip_hash is not None
    assert "203.0.113.195" not in ev.ip_hash
    assert len(ev.ip_hash) <= 32


def test_bot_filtering_and_dnt_compliance(auth_tenant_fase6):
    """Verifica se bots conhecidos são filtrados e o cabeçalho DNT é respeitado (Spec §11)."""
    slug = auth_tenant_fase6["slug"]
    db = auth_tenant_fase6["db"]
    tenant = auth_tenant_fase6["tenant"]

    # Simula crawler automatizado
    res = client.post(
        f"/api/client-portal/public/linkpage/{slug}/track",
        json={"event_type": "page_view"},
        headers={"User-Agent": "Googlebot/2.1 (+http://www.google.com/bot.html)"}
    )
    assert res.status_code == 200

    bot_ev = db.query(LinkpageEvent).filter(
        LinkpageEvent.tenant_id == tenant.id,
        LinkpageEvent.user_agent.ilike("%googlebot%")
    ).first()
    assert bot_ev is not None
    assert bot_ev.is_bot is True

    # Simula requisição com Do-Not-Track
    res_dnt = client.post(
        f"/api/client-portal/public/linkpage/{slug}/track",
        json={"event_type": "page_view"},
        headers={"X-Forwarded-For": "198.51.100.5", "DNT": "1", "User-Agent": "Mozilla/5.0"}
    )
    assert res_dnt.status_code == 200

    # Com DNT ativado, ip_hash deve ser nulo
    last_ev = db.query(LinkpageEvent).filter(
        LinkpageEvent.tenant_id == tenant.id
    ).order_by(LinkpageEvent.id.desc()).first()
    assert last_ev.ip_hash is None


def test_qa_debug_mode_and_isolation(auth_tenant_fase6):
    """Verifica se eventos em modo debug/QA não poluem as métricas de produção (AC-09)."""
    slug = auth_tenant_fase6["slug"]
    headers = auth_tenant_fase6["headers"]

    # Evento marcado como teste pelo QA
    res = client.post(
        f"/api/client-portal/public/linkpage/{slug}/track",
        json={"event_type": "whatsapp_click", "is_test": True},
        headers={"User-Agent": "Mozilla/5.0"}
    )
    assert res.status_code == 200
    assert res.json()["is_test"] is True

    # Consulta métricas normais de produção
    metrics_res = client.get("/api/central/metrics", headers=headers)
    assert metrics_res.status_code == 200
    prod_data = metrics_res.json()
    assert prod_data["summary"]["whatsapp_clicks"] == 0

    # Consulta métricas com modo debug ativado
    debug_res = client.get("/api/central/metrics?debug=true", headers=headers)
    assert debug_res.status_code == 200
    debug_data = debug_res.json()
    assert debug_data["debug"]["test_events_count"] >= 1
    assert len(debug_data["debug"]["recent_test_events"]) >= 1


def test_click_is_not_conversion_and_self_reported_metrics(auth_tenant_fase6):
    """Garante que clique não é chamado de conversão e permite registrar contatos reais (AC-10)."""
    slug = auth_tenant_fase6["slug"]
    headers = auth_tenant_fase6["headers"]

    # Gera 3 cliques no WhatsApp
    for _ in range(3):
        client.post(
            f"/api/client-portal/public/linkpage/{slug}/track",
            json={"event_type": "whatsapp_click"},
            headers={"User-Agent": "Mozilla/5.0"}
        )

    # Verifica métricas: cliques aumentaram, mas leads continuam 0
    m1 = client.get("/api/central/metrics", headers=headers).json()
    assert m1["summary"]["whatsapp_clicks"] == 3
    assert m1["summary"]["self_reported_leads"] == 0
    assert "não faturamento garantido" in m1["honest_notice"].lower()

    # Cliente registra um contato real fechado
    rec_res = client.post(
        "/api/central/metrics/record",
        json={
            "metric_type": "lead",
            "quantity": 1,
            "channel": "whatsapp",
            "notes": "Cliente Maria agendou consultoria para sexta"
        },
        headers=headers
    )
    assert rec_res.status_code == 200
    assert rec_res.json()["quantity"] == 1

    # Nova leitura agora reflete o lead auto-reportado
    m2 = client.get("/api/central/metrics", headers=headers).json()
    assert m2["summary"]["self_reported_leads"] == 1


def test_improvement_hypothesis_cycle(auth_tenant_fase6):
    """Testa o ciclo de melhoria contínua da Spec §11 (Hipótese -> Janela -> Medição -> Decisão)."""
    headers = auth_tenant_fase6["headers"]

    # 1. Criação da hipótese
    hyp_res = client.post(
        "/api/central/metrics/hypothesis",
        json={
            "title": "Mudar CTA para Agendamento Imediato",
            "applied_change": "Troquei o texto do botão de 'Fale Conosco' para 'Agendar Diagnóstico Gratuito'",
            "observation_window_days": 7
        },
        headers=headers
    )
    assert hyp_res.status_code == 200
    hyp_data = hyp_res.json()
    hyp_id = hyp_data["id"]
    assert hyp_data["status"] == "observing"
    assert "7d_visits" in hyp_data["baseline_metrics"]

    # 2. Atualização com leitura e decisão
    upd_res = client.put(
        f"/api/central/metrics/hypothesis/{hyp_id}",
        json={
            "status": "analyzed",
            "client_reading": "Aumento de 40% nas mensagens qualificadas",
            "decision": "keep"
        },
        headers=headers
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["decision"] == "keep"

    # 3. Listagem de hipóteses
    list_res = client.get("/api/central/metrics/hypotheses", headers=headers)
    assert list_res.status_code == 200
    assert any(h["id"] == hyp_id for h in list_res.json())


def test_practical_resources_catalog_and_filtering(auth_tenant_fase6):
    """Verifica a Biblioteca de Recursos Práticos com modelos, scripts e swipe files (Spec §5.5, §9)."""
    headers = auth_tenant_fase6["headers"]

    # 1. Listagem completa
    res = client.get("/api/central/resources", headers=headers)
    assert res.status_code == 200
    resources = res.json()
    assert len(resources) >= 10

    # 2. Filtro por pilar (copywriting)
    copy_res = client.get("/api/central/resources?pillar=copy", headers=headers)
    assert copy_res.status_code == 200
    copy_items = copy_res.json()
    assert len(copy_items) >= 2
    assert all(it["pillar"] == "copy" for it in copy_items)

    # 3. Detalhes de um recurso específico
    single_res = client.get("/api/central/resources/fundacao.bio_autoridade_modelo", headers=headers)
    assert single_res.status_code == 200
    data = single_res.json()
    assert "Template de 4 Linhas" in data["title"]
    assert "Linha 1" in data["content"]


def test_direct_messages_and_support_requests_with_context(auth_tenant_fase6):
    """Testa o canal de comunicação direta e histórico de tickets de ajuda (Spec §11, AC-11, D6)."""
    headers = auth_tenant_fase6["headers"]
    db = auth_tenant_fase6["db"]
    tenant = auth_tenant_fase6["tenant"]
    user = auth_tenant_fase6["user"]

    # 1. Enviar mensagem direta
    msg_res = client.post(
        "/api/central/messages",
        json={
            "content": "Gostaria de tirar uma dúvida sobre a bio aprovada no Mapa.",
            "context_meta": {"pillar": "branding", "mission_code": "fundacao.bio_clareza"}
        },
        headers=headers
    )
    assert msg_res.status_code == 200
    assert "nossa equipe e nossos agentes" in msg_res.json()["acknowledgement"]

    # 2. Listar mensagens
    list_msgs = client.get("/api/central/messages", headers=headers)
    assert list_msgs.status_code == 200
    messages = list_msgs.json()
    assert len(messages) >= 1
    assert messages[0]["content"] == "Gostaria de tirar uma dúvida sobre a bio aprovada no Mapa."

    # 3. Inserir ticket de suporte contextual e listar
    ticket = SupportRequest(
        tenant_id=tenant.id,
        user_id=user.id,
        category="mission_help",
        status="open",
        message="Travei na gravação do vídeo de 60 segundos.",
        context_snapshot={"mission_code": "copy.script_video_60s"}
    )
    db.add(ticket)
    db.commit()

    sup_res = client.get("/api/central/support-requests", headers=headers)
    assert sup_res.status_code == 200
    tickets = sup_res.json()
    assert len(tickets) >= 1
    assert tickets[0]["message"] == "Travei na gravação do vídeo de 60 segundos."
