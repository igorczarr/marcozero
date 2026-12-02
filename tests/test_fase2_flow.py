"""Testes de Aceite para a Fase 2: Onboarding Progressivo (AC-03, AC-12)

Cobertura:
1. GET /briefing/draft inicializa e pré-preenche com dados da Linkpage e Tenant sem duplicidade.
2. PATCH /briefing/draft faz merge incremental das respostas com autosave resiliente.
3. Recarregar a página (novo GET) preserva 100% dos dados já digitados.
4. Validação da camada essencial: bloqueia avanço prematuro e libera com sucesso quando completa.
5. Upload de ativos de marca com armazenamento físico, autorização de direitos e preview servido.
"""
import io
import uuid
import secrets
import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from main import app
from database.connection import SessionLocal
from database.models import User, Tenant, ClientBriefing, BrandAsset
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


def create_authenticated_client(db: Session, email_prefix: str = "fase2"):
    """Helper para criar usuário e tenant autenticados com token JWT."""
    unique_suffix = secrets.token_hex(4)
    email = f"{email_prefix}_{unique_suffix}@teste.com"
    user = User(
        email=email,
        hashed_password="hash_teste_seguro",
        name=f"Cliente {unique_suffix}",
        role="client",
        is_active=True,
    )
    db.add(user)
    db.flush()

    tenant = Tenant(
        owner_id=user.id,
        name=f"Studio {unique_suffix}",
        social_handle=f"@studio_{unique_suffix}",
        niche="Design e Branding",
        lifecycle_stage="onboarding_started",
        linkpage_completed=True,
        linkpage_data={
            "data": {
                "title": f"Studio {unique_suffix}",
                "bio": "Identidade visual e posicionamento de alto valor.",
                "city_state": "Curitiba - PR"
            }
        }
    )
    db.add(tenant)
    db.commit()
    db.refresh(user)
    db.refresh(tenant)

    token = create_access_token(data={"sub": user.email})
    return user, tenant, token


def test_get_briefing_draft_initializes_and_prefills(client, db_session: Session):
    """AC-03: Dados já informados na Linkpage ou cadastro são pré-preenchidos sem redundância."""
    user, tenant, token = create_authenticated_client(db_session, "prefill")
    headers = {"Authorization": f"Bearer {token}"}

    res = client.get("/api/client-portal/briefing/draft", headers=headers)
    assert res.status_code == 200
    data = res.json()

    assert data["status"] == "draft"
    assert data["current_step"] == 1
    # Verifica que o nome e a bio da Linkpage foram herdados
    assert data["answers"]["project_name"] == tenant.name
    assert data["answers"]["offer_description"] == "Identidade visual e posicionamento de alto valor."
    assert data["answers"]["expert_instagram"] == tenant.social_handle
    assert data["answers"]["city_state"] == "Curitiba - PR"


def test_patch_briefing_draft_autosave_incremental(client, db_session: Session):
    """AC-03: Autosave por bloco faz merge incremental sem apagar respostas anteriores."""
    user, tenant, token = create_authenticated_client(db_session, "autosave")
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Primeiro salvamento do Bloco 1 e 2
    patch_1 = {
        "answers": {
            "project_name": "Studio Aurora",
            "niche": "Arquitetura de Alto Padrão",
            "primary_goal": "gerar_contatos_whatsapp"
        },
        "current_step": 2
    }
    res1 = client.patch("/api/client-portal/briefing/draft", json=patch_1, headers=headers)
    assert res1.status_code == 200
    data1 = res1.json()
    assert data1["status"] == "saved"
    assert data1["completeness"] > 0

    # 2. Segundo salvamento do Bloco 3 (adiciona novos campos)
    patch_2 = {
        "answers": {
            "offer_description": "Projetos arquitetônicos residenciais completos.",
            "ticket_price": "R$ 15.000"
        },
        "current_step": 3
    }
    res2 = client.patch("/api/client-portal/briefing/draft", json=patch_2, headers=headers)
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["status"] == "saved"
    assert data2["is_minimal_complete"] is True

    # 3. Verificar no banco que os campos anteriores NÃO foram sobrescritos
    briefing = db_session.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    assert briefing is not None
    assert briefing.answers["project_name"] == "Studio Aurora"
    assert briefing.answers["niche"] == "Arquitetura de Alto Padrão"
    assert briefing.answers["ticket_price"] == "R$ 15.000"
    assert briefing.current_step == 3


def test_reload_preserves_draft_answers(client, db_session: Session):
    """AC-12: Recarregar a página (novo GET) preserva 100% dos dados salvos no rascunho."""
    user, tenant, token = create_authenticated_client(db_session, "reload")
    headers = {"Authorization": f"Bearer {token}"}

    # Salva dados
    client.patch("/api/client-portal/briefing/draft", json={
        "answers": {
            "project_name": "Clínica Bem Estar",
            "problem_solved": "Dores crônicas e reabilitação postural",
            "buyer_audience": "Adultos acima de 40 anos"
        },
        "current_step": 4
    }, headers=headers)

    # Simula recarregamento
    res = client.get("/api/client-portal/briefing/draft", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["answers"]["project_name"] == "Clínica Bem Estar"
    assert data["answers"]["problem_solved"] == "Dores crônicas e reabilitação postural"
    assert data["answers"]["buyer_audience"] == "Adultos acima de 40 anos"
    assert data["current_step"] == 4


def test_submit_minimal_validation_and_unlock(client, db_session: Session):
    """A camada mínima valida campos essenciais e libera o plano de 30 dias."""
    user, tenant, token = create_authenticated_client(db_session, "minimal")
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Tentar submeter sem preencher o essencial -> 400
    fail_res = client.post("/api/client-portal/briefing/submit-minimal", headers=headers)
    assert fail_res.status_code == 400
    assert "Campos essenciais pendentes" in fail_res.json()["detail"]

    # 2. Preencher os 4 campos essenciais
    client.patch("/api/client-portal/briefing/draft", json={
        "answers": {
            "project_name": "Advocacia Silva",
            "niche": "Direito Médico",
            "primary_goal": "gerar_contatos_whatsapp",
            "offer_description": "Defesa jurídica preventiva para clínicas e consultórios médicos."
        }
    }, headers=headers)

    # 3. Submeter camada essencial -> 200
    success_res = client.post("/api/client-portal/briefing/submit-minimal", headers=headers)
    assert success_res.status_code == 200
    data = success_res.json()
    assert data["status"] == "success"

    # Verifica transição do tenant para brief_in_progress
    db_session.refresh(tenant)
    assert tenant.lifecycle_stage == "brief_in_progress"


def test_upload_brand_asset_flow(client, db_session: Session):
    """Upload de ativos de marca com armazenamento físico e validação de MIME."""
    user, tenant, token = create_authenticated_client(db_session, "assets")
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Arquivo inválido (ex: .txt ou executável) -> 400
    bad_file = ("script.sh", b"#!/bin/bash", "text/plain")
    bad_res = client.post(
        "/api/client-portal/briefing/upload-asset",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": bad_file},
        data={"asset_type": "logo", "rights_authorized": "true"}
    )
    assert bad_res.status_code == 400

    # 2. Imagem PNG válida -> 200
    fake_png_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15c4"
    valid_file = ("logo_marca.png", fake_png_bytes, "image/png")
    upload_res = client.post(
        "/api/client-portal/briefing/upload-asset",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": valid_file},
        data={"asset_type": "logo", "rights_authorized": "true"}
    )
    assert upload_res.status_code == 200
    upload_data = upload_res.json()
    asset_id = upload_data["asset_id"]
    assert upload_data["asset_type"] == "logo"
    assert upload_data["filename"] == "logo_marca.png"

    # 3. Listar ativos do tenant
    list_res = client.get("/api/client-portal/briefing/assets", headers=headers)
    assert list_res.status_code == 200
    assets_list = list_res.json()
    assert len(assets_list) >= 1
    assert any(a["id"] == asset_id for a in assets_list)

    # 4. Baixar / Visualizar ativo via /api/client-portal/assets/{id}
    preview_res = client.get(f"/api/client-portal/assets/{asset_id}")
    assert preview_res.status_code == 200
    assert preview_res.headers["content-type"] == "image/png"
    assert preview_res.content == fake_png_bytes
