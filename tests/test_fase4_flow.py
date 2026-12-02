"""Testes de Aceite para a Fase 4: Página: Ciclo de publicação, QA e Kit de Lançamento

Spec: §5.4, §10, AC-07, AC-08, Decisões D3 e D5.

Cobertura:
1. GET /api/client-portal/page inicializa o workspace e rascunho com QA sem publicar.
2. PUT /api/client-portal/page/draft salva alterações em rascunho sem publicar e roda QA prévio.
3. POST /api/client-portal/page/publish bloqueia publicação com HTTP 422 quando o QA falha.
4. POST /api/client-portal/page/publish publica com sucesso quando aprovado pelo QA,
   cria Asset durável, atualiza o status do tenant e gera o Kit de Lançamento (SVG QR + 3 copies).
5. GET /api/client-portal/public/linkpage/{slug} serve os dados da versão publicada oficial.
6. POST /api/client-portal/page/request-revision aplica cota estrita de 2 revisões assistidas (D5)
   e gera solicitação com contexto no suporte.
"""
import secrets
import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from main import app
from database.connection import SessionLocal
from database.models import User, Tenant, PageVersion, PageRevision
from database.mission_models import Asset, SupportRequest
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


def create_fase4_tenant(db: Session, email_prefix: str = "fase4"):
    """Cria um cliente e tenant para teste da Fase 4."""
    unique_suffix = secrets.token_hex(4)
    email = f"{email_prefix}_{unique_suffix}@teste.com"
    user = User(
        email=email,
        hashed_password="hash_teste_seguro",
        name=f"Dra. Valéria {unique_suffix}",
        role="client",
        is_active=True,
    )
    db.add(user)
    db.flush()

    tenant = Tenant(
        owner_id=user.id,
        name=f"Clínica Estética {unique_suffix}",
        social_handle=f"@clinica_{unique_suffix}",
        niche="Dermatologia e Estética Avançada",
        lifecycle_stage="paid",
        page_status="draft",
        published_page_slug=None,
    )
    db.add(tenant)
    db.commit()
    db.refresh(user)
    db.refresh(tenant)

    token = create_access_token(data={"sub": user.email, "role": user.role})
    headers = {"Authorization": f"Bearer {token}"}
    return user, tenant, headers


def test_get_page_workspace_initializes_draft(client, db_session):
    """AC-07: Acessar a página pela primeira vez inicializa o workspace e rascunho com QA sem publicar."""
    user, tenant, headers = create_fase4_tenant(db_session, "init")

    resp = client.get("/api/client-portal/page", headers=headers)
    assert resp.status_code == 200
    data = resp.json()

    assert data["page_status"] == "draft"
    assert data["published_slug"] is None
    assert data["published_version"] is None
    assert data["draft_version"] is not None
    assert data["draft_version"]["status"] == "draft"
    assert "qa_results" in data
    assert data["revisions"]["limit"] == 2
    assert data["revisions"]["used"] == 0
    assert data["revisions"]["remaining"] == 2
    assert data["launch_kit"] is None


def test_put_page_draft_saves_without_publishing(client, db_session):
    """Spec §10.2: Salvar rascunho persiste dados e QA, mas NÃO publica nem libera URL pública."""
    user, tenant, headers = create_fase4_tenant(db_session, "draft")

    draft_slug = f"dra-valeria-{secrets.token_hex(3)}"
    draft_payload = {
        "title": "Dra. Valéria Silveira",
        "slug": draft_slug,
        "model_template": "classic",
        "data": {
            "name": "Dra. Valéria Silveira",
            "slug": draft_slug,
            "bio": "Dermatologista e especialista em harmonização facial autoral.",
            "whatsapp": "11999998888",
            "whatsapp_message": "Olá Dra. Valéria! Gostaria de agendar uma avaliação.",
            "instagram": "dra.valeria",
            "website": "https://dravaleria.com.br",
            "primary_color": "#C5A059",
            "cta_title": "Agendar Avaliação Personalizada",
            "links": [
                {"title": "Tratamentos Faciais", "url": "https://dravaleria.com.br/tratamentos"}
            ]
        }
    }

    resp = client.put("/api/client-portal/page/draft", json=draft_payload, headers=headers)
    assert resp.status_code == 200
    save_data = resp.json()
    assert save_data["status"] == "draft_saved"
    assert "qa" in save_data

    # Verificar que o tenant continua como draft
    db_session.refresh(tenant)
    assert tenant.page_status == "draft"
    assert tenant.published_page_slug is None

    # Tentar acessar a URL pública antes de publicar deve retornar 404
    public_resp = client.get(f"/api/client-portal/public/linkpage/{draft_slug}")
    assert public_resp.status_code == 404


def test_publish_page_blocks_on_qa_failure_422(client, db_session):
    """AC-07: Publicação é estritamente bloqueada com HTTP 422 se os critérios de QA falharem."""
    user, tenant, headers = create_fase4_tenant(db_session, "qa_fail")

    # Salvar rascunho com dados inválidos que violam o QA:
    # 1. Slug com espaços e caracteres inválidos
    # 2. WhatsApp com menos de 10 dígitos
    # 3. CTA genérico proibido ("clique aqui")
    invalid_slug = "dra valeria com espacos!"
    invalid_payload = {
        "title": "Dra Inválida",
        "slug": invalid_slug,
        "model_template": "classic",
        "data": {
            "name": "Dra Inválida",
            "slug": invalid_slug,
            "bio": "Bio curta",
            "whatsapp": "123",  # Menos de 10 dígitos -> erro
            "whatsapp_message": "Oi",  # Muito curta -> erro
            "primary_color": "#C5A059",
            "cta_title": "Clique aqui",  # Genérico proibido -> erro
            "links": []
        }
    }

    client.put("/api/client-portal/page/draft", json=invalid_payload, headers=headers)

    # Tentar publicar -> DEVE FALHAR COM 422
    pub_resp = client.post("/api/client-portal/page/publish", json={}, headers=headers)
    assert pub_resp.status_code == 422
    err_detail = pub_resp.json()["detail"]
    assert "não passou nos critérios de qualidade" in err_detail["message"]
    assert len(err_detail["errors"]) > 0

    # Confirma que não foi publicado no banco
    db_session.refresh(tenant)
    assert tenant.page_status == "draft"
    assert tenant.published_page_slug is None


def test_publish_page_succeeds_and_generates_launch_kit(client, db_session):
    """AC-07, AC-08: Publicação aprovada gera Kit de Lançamento, SVG QR e página pública."""
    user, tenant, headers = create_fase4_tenant(db_session, "pub_ok")

    clean_slug = f"dra-valeria-{secrets.token_hex(3)}"
    valid_payload = {
        "title": "Dra. Valéria Silveira",
        "slug": clean_slug,
        "model_template": "classic",
        "data": {
            "name": "Dra. Valéria Silveira",
            "slug": clean_slug,
            "bio": "Dermatologista e especialista em harmonização facial autoral em São Paulo.",
            "whatsapp": "11999998888",
            "whatsapp_message": "Olá Dra. Valéria! Gostaria de agendar uma avaliação presencial.",
            "instagram": "dra.valeria",
            "website": "https://dravaleria.com.br",
            "primary_color": "#C5A059",
            "cta_title": "Agendar Consulta Presencial",
            "links": [
                {"title": "Conheça Nossos Procedimentos", "url": "https://dravaleria.com.br/procedimentos"}
            ]
        }
    }

    # Salva o rascunho válido
    client.put("/api/client-portal/page/draft", json=valid_payload, headers=headers)

    # Publica a página
    pub_resp = client.post("/api/client-portal/page/publish", json={}, headers=headers)
    assert pub_resp.status_code == 200
    pub_data = pub_resp.json()

    assert pub_data["status"] == "published"
    assert pub_data["slug"] == clean_slug
    assert "vrtice.com.br" in pub_data["public_url"]
    assert clean_slug in pub_data["public_url"]

    # Validação do Kit de Lançamento (AC-08)
    kit = pub_data["launch_kit"]
    assert kit["slug"] == clean_slug
    assert "<svg" in kit["qr_code_svg"]
    assert "data:image/svg+xml;base64," in kit["qr_code_data_uri"]
    assert "copy_templates" in kit
    assert "stories" in kit["copy_templates"]
    assert len(kit["copy_templates"]["stories"]["screens"]) == 3
    assert "whatsapp" in kit["copy_templates"]
    assert "instagram_bio" in kit["copy_templates"]
    assert len(kit["instructions"]) >= 4

    # Verificar banco de dados
    db_session.refresh(tenant)
    assert tenant.page_status == "published"
    assert tenant.published_page_slug == clean_slug
    assert tenant.linkpage_completed is True

    # Verificar que Asset foi registrado no cofre
    page_asset = db_session.query(Asset).filter(
        Asset.tenant_id == tenant.id,
        Asset.asset_type == "page"
    ).first()
    assert page_asset is not None
    assert clean_slug in page_asset.content

    # Verificar acesso público à página publicada
    public_resp = client.get(f"/api/client-portal/public/linkpage/{clean_slug}")
    assert public_resp.status_code == 200
    pub_body = public_resp.json()
    assert pub_body["brand_name"] == tenant.name
    assert pub_body["linkpage"]["data"]["name"] == "Dra. Valéria Silveira"

    # Endpoint direto de kit de lançamento
    kit_resp = client.get("/api/client-portal/page/launch-kit", headers=headers)
    assert kit_resp.status_code == 200
    assert kit_resp.json()["slug"] == clean_slug


def test_revision_quota_enforced_max_2(client, db_session):
    """Decisão D5: Limite estrito de 2 revisões assistidas inclusas pelo plano."""
    user, tenant, headers = create_fase4_tenant(db_session, "rev_quota")

    # Primeiro publica a página para ter uma versão base
    clean_slug = f"dra-revisao-{secrets.token_hex(3)}"
    valid_payload = {
        "title": "Dra. Revisão",
        "slug": clean_slug,
        "model_template": "classic",
        "data": {
            "name": "Dra. Revisão",
            "slug": clean_slug,
            "bio": "Bio completa e profissional para teste de revisões assistidas.",
            "whatsapp": "11988887777",
            "whatsapp_message": "Olá Dra! Gostaria de agendar uma consulta.",
            "primary_color": "#C5A059",
            "cta_title": "Agendar Consulta",
            "links": []
        }
    }
    client.put("/api/client-portal/page/draft", json=valid_payload, headers=headers)
    pub = client.post("/api/client-portal/page/publish", json={}, headers=headers)
    assert pub.status_code == 200

    # 1ª Revisão: DEVE PASSAR
    r1 = client.post("/api/client-portal/page/request-revision", json={
        "reason": "Atualização de Identidade Visual",
        "changes_requested": "Gostaria de mudar a cor principal para um dourado mais escuro."
    }, headers=headers)
    assert r1.status_code == 200
    data1 = r1.json()
    assert data1["revision_number"] == 1
    assert data1["revisions_remaining"] == 1

    # 2ª Revisão: DEVE PASSAR
    r2 = client.post("/api/client-portal/page/request-revision", json={
        "reason": "Ajuste na Chamada de WhatsApp",
        "changes_requested": "Atualizar o número de telefone e o texto da mensagem."
    }, headers=headers)
    assert r2.status_code == 200
    data2 = r2.json()
    assert data2["revision_number"] == 2
    assert data2["revisions_remaining"] == 0

    # 3ª Revisão: DEVE SER BLOQUEADA COM 400 (COTA ESGOTADA)
    r3 = client.post("/api/client-portal/page/request-revision", json={
        "reason": "Terceira revisão excedente",
        "changes_requested": "Tentativa de ultrapassar a cota de 2 revisões."
    }, headers=headers)
    assert r3.status_code == 400
    assert "2 revisões assistidas inclusas" in r3.json()["detail"]

    # Verificar registro na tabela SupportRequest
    support_reqs = db_session.query(SupportRequest).filter(
        SupportRequest.tenant_id == tenant.id,
        SupportRequest.category == "page_review"
    ).all()
    assert len(support_reqs) == 2
