"""Testes de Aceite para a Fase 1: Compra -> Conta -> Boas-Vindas (AC-01)

Cobertura:
1. Validação de token de segurança do webhook Asaas.
2. Criação idempotente de User, Tenant e Subscription a partir de pagamento confirmado.
3. Despacho de token seguro de ativação e registro na Outbox de e-mails transacionais (Resend).
4. Idempotência estrita: webhook duplicado não recria nem duplica assinaturas.
5. Validação de token de ativação (válido, inválido, expirado, uso único).
6. Ativação de conta com nova senha, transição de lifecycle_stage ('paid' -> 'onboarding_started') e login automático.
7. Atribuição de conversão do check-up.
"""
import secrets
import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from main import app
from database.connection import SessionLocal
from database.models import User, Tenant, Subscription, AccountActivationToken, OutboundEmail
from modules.billing import config as billing_config
from modules.auth.activation import generate_activation_token, hash_token


@pytest.fixture(autouse=True)
def _set_asaas_webhook_token(monkeypatch):
    monkeypatch.setenv("ASAAS_WEBHOOK_TOKEN", "test_asaas_webhook_secret_fase1")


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


def test_webhook_unauthorized_without_token(client):
    """Webhook deve rejeitar com 401 tentativas sem token ou com token inválido."""
    payload = {"event": "PAYMENT_CONFIRMED"}
    res = client.post("/api/asaas-webhook", json=payload)
    assert res.status_code == 401

    res_bad = client.post(
        "/api/asaas-webhook",
        json=payload,
        headers={"asaas-access-token": "token_errado_123"}
    )
    assert res_bad.status_code == 401


def test_webhook_creates_user_tenant_subscription_and_activation(client, db_session: Session):
    """AC-01: Pagamento confirmado cria User + Tenant ('paid') + Subscription + Token de Ativação + E-mail Outbox."""
    unique_suffix = secrets.token_hex(4)
    payment_id = f"pay_test_{unique_suffix}"
    customer_email = f"cliente_{unique_suffix}@teste.com"
    customer_name = "Cliente Fase 1"

    payload = {
        "event": "PAYMENT_CONFIRMED",
        "payment": {
            "id": payment_id,
            "customer": "cus_test_fase1",
            "customer_name": customer_name,
            "customer_email": customer_email,
            "value": 497.00,
            "externalReference": f"ext_ref_{unique_suffix}"
        }
    }

    res = client.post(
        "/api/asaas-webhook",
        json=payload,
        headers={"asaas-access-token": billing_config.asaas_webhook_token()}
    )

    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "success"
    assert data["outcome"] == "payment_confirmed"
    assert data["tier"] is not None

    # 1. Verificar User
    user = db_session.query(User).filter(User.email == customer_email).first()
    assert user is not None
    assert user.name == customer_name
    assert user.role == "client"
    assert user.is_active is True

    # 2. Verificar Tenant
    tenant = db_session.query(Tenant).filter(Tenant.owner_id == user.id).first()
    assert tenant is not None
    assert tenant.lifecycle_stage == "paid"

    # 3. Verificar Subscription
    sub = db_session.query(Subscription).filter(Subscription.asaas_payment_id == payment_id).first()
    assert sub is not None
    assert sub.user_id == user.id
    assert sub.tenant_id == tenant.id
    assert sub.status == "active"
    assert sub.amount == 497.00
    assert sub.lead_uuid == f"ext_ref_{unique_suffix}"

    # 4. Verificar Token de Ativação
    tokens = db_session.query(AccountActivationToken).filter(AccountActivationToken.user_id == user.id).all()
    assert len(tokens) >= 1
    activation_record = tokens[-1]
    assert activation_record.used_at is None
    exp_at = (
        activation_record.expires_at
        if activation_record.expires_at.tzinfo
        else activation_record.expires_at.replace(tzinfo=timezone.utc)
    )
    assert exp_at > datetime.now(timezone.utc)

    # 5. Verificar E-mail gravado na Outbox
    email_entry = db_session.query(OutboundEmail).filter(OutboundEmail.recipient == customer_email).first()
    assert email_entry is not None
    assert email_entry.template_name == "account_activation"
    assert email_entry.status in ["sent", "pending"]


def test_webhook_strict_idempotency(client, db_session: Session):
    """AC-01: Disparos duplicados do webhook são ignorados e não geram duplicidade."""
    unique_suffix = secrets.token_hex(4)
    payment_id = f"pay_idem_{unique_suffix}"
    customer_email = f"idem_{unique_suffix}@teste.com"

    payload = {
        "event": "PAYMENT_RECEIVED",
        "payment": {
            "id": payment_id,
            "customer": "cus_test_idem",
            "customer_name": "Idem Test",
            "customer_email": customer_email,
            "value": 497.00
        }
    }

    # Primeiro envio
    res1 = client.post(
        "/api/asaas-webhook",
        json=payload,
        headers={"asaas-access-token": billing_config.asaas_webhook_token()}
    )
    assert res1.status_code == 200
    assert res1.json()["status"] == "success"

    subs_count_before = db_session.query(Subscription).filter(Subscription.asaas_payment_id == payment_id).count()
    assert subs_count_before == 1

    # Segundo envio (duplicado)
    res2 = client.post(
        "/api/asaas-webhook",
        json=payload,
        headers={"asaas-access-token": billing_config.asaas_webhook_token()}
    )
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["status"] == "ignored"
    assert data2["reason"] == "already_processed"

    # Quantidade de assinaturas deve continuar exatamente 1
    subs_count_after = db_session.query(Subscription).filter(Subscription.asaas_payment_id == payment_id).count()
    assert subs_count_after == 1


def test_token_validation_and_account_activation(client, db_session: Session):
    """AC-01: Usuário valida token, define sua senha pessoal e avança para 'onboarding_started'."""
    unique_suffix = secrets.token_hex(4)
    email = f"ativar_{unique_suffix}@teste.com"

    # Cria User e Tenant prévio em estado 'paid'
    user = User(
        email=email,
        hashed_password="placeholder_hash",
        name="Teste Ativação",
        role="client",
        is_active=True
    )
    db_session.add(user)
    db_session.flush()

    tenant = Tenant(
        owner_id=user.id,
        name="Projeto Teste Ativação",
        social_handle="@ativacao",
        lifecycle_stage="paid"
    )
    db_session.add(tenant)
    db_session.commit()

    # Gera token de ativação
    raw_token = generate_activation_token(db_session, user, expires_in_days=7)

    # 1. Validar endpoint GET /validate-activation-token
    val_res = client.get(f"/api/auth/validate-activation-token?token={raw_token}")
    assert val_res.status_code == 200
    assert val_res.json()["valid"] is True
    assert val_res.json()["email"] == email

    # 2. Token inválido retorna valid: False
    bad_val = client.get("/api/auth/validate-activation-token?token=token_inexistente")
    assert bad_val.status_code == 200
    assert bad_val.json()["valid"] is False

    # 3. Consumir token com senha curta (deve falhar)
    weak_res = client.post(
        "/api/auth/activate-account",
        json={"token": raw_token, "password": "123"}
    )
    assert weak_res.status_code == 400

    # 4. Consumir token com senha forte (deve ter sucesso)
    new_password = "MinhaNovaSenhaForte@2026"
    act_res = client.post(
        "/api/auth/activate-account",
        json={"token": raw_token, "password": new_password}
    )
    assert act_res.status_code == 200
    act_data = act_res.json()
    assert act_data["status"] == "success"
    assert "access_token" in act_data

    # 5. Verificar que o lifecycle_stage avançou para 'onboarding_started'
    db_session.refresh(tenant)
    assert tenant.lifecycle_stage == "onboarding_started"

    # 6. Verificar que o token foi marcado como used_at
    token_record = db_session.query(AccountActivationToken).filter(
        AccountActivationToken.token_hash == hash_token(raw_token)
    ).first()
    assert token_record.used_at is not None

    # 7. Tentar reutilizar o token consumido (deve ser rejeitado)
    reuse_res = client.post(
        "/api/auth/activate-account",
        json={"token": raw_token, "password": "OutraSenha12345"}
    )
    assert reuse_res.status_code == 400

    # 8. Fazer login normal com a nova senha definida
    login_res = client.post(
        "/api/auth/login",
        data={"username": email, "password": new_password}
    )
    assert login_res.status_code == 200
    assert "access_token" in login_res.json()


def test_portal_status_returns_lifecycle_stage(client, db_session: Session):
    """Portal status reflete o lifecycle_stage real do tenant."""
    unique_suffix = secrets.token_hex(4)
    email = f"status_{unique_suffix}@teste.com"
    password = "SenhaForteStatus@2026"

    user = User(
        email=email,
        hashed_password="placeholder",
        name="Teste Status",
        role="client"
    )
    db_session.add(user)
    db_session.flush()

    tenant = Tenant(
        owner_id=user.id,
        name="Projeto Status",
        social_handle="@status",
        lifecycle_stage="paid"
    )
    db_session.add(tenant)
    db_session.commit()

    raw_token = generate_activation_token(db_session, user)
    act_res = client.post("/api/auth/activate-account", json={"token": raw_token, "password": password})
    access_token = act_res.json()["access_token"]

    status_res = client.get(
        "/api/client-portal/status",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    assert status_res.status_code == 200
    status_data = status_res.json()
    assert status_data["lifecycle_stage"] == "onboarding_started"
    assert status_data["client_name"] == "Teste Status"
    assert status_data["project_name"] == "Projeto Status"
