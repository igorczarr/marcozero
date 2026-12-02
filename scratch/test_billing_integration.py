"""
Automated End-to-End Billing & Asaas Integration Test Suite
Tests:
1. 7-Day Trial creation and firm feature restrictions (persona locked, library locked, linkpage locked).
2. Asaas Webhook: PAYMENT_CONFIRMED (Monthly/Recurring) -> tier=recurring, persona=OK, library=OK, linkpage=BLOCKED (annual only).
3. Asaas Webhook: PAYMENT_CONFIRMED (Annual) -> tier=annual, all features OK including linkpage.
4. Asaas Webhook: PAYMENT_OVERDUE -> grace period transition -> suspension -> HTTP 402 with invoice URL.
5. Asaas Webhook: PAYMENT_RECEIVED / Sync -> instant reactivation.
6. Webhook Idempotency -> repeated events handled without duplicates.
"""
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone

# Ensure workspace root is in path
sys.path.insert(0, os.path.abspath("."))

from sqlalchemy import text
from fastapi.testclient import TestClient
from main import app
from database.connection import SessionLocal
from database.models import User, Tenant
from database.billing_models import AccountEntitlement, BillingEvent
from modules.billing import config as billing_config

client = TestClient(app)
db = SessionLocal()

TEST_EMAIL_TRIAL = f"test_trial_{uuid.uuid4().hex[:6]}@vrtice.com.br"
TEST_EMAIL_RECURRING = f"test_rec_{uuid.uuid4().hex[:6]}@vrtice.com.br"
TEST_EMAIL_ANNUAL = f"test_ann_{uuid.uuid4().hex[:6]}@vrtice.com.br"

print("=" * 70)
print("INICIANDO SUITE DE TESTES: ASAAS + BILLING + TRIAL + GATING")
print("=" * 70)

def cleanup():
    print("\n[CLEANUP] Removendo dados de teste...")
    test_emails = [TEST_EMAIL_TRIAL, TEST_EMAIL_RECURRING, TEST_EMAIL_ANNUAL]
    for email in test_emails:
        u = db.query(User).filter(User.email == email).first()
        if u:
            db.execute(text("DELETE FROM account_entitlements WHERE user_id = :uid"), {"uid": u.id})
            db.execute(text("DELETE FROM tenants WHERE owner_id = :uid"), {"uid": u.id})
            db.execute(text("DELETE FROM users WHERE id = :uid"), {"uid": u.id})
    db.execute(text("DELETE FROM billing_events WHERE event_key LIKE 'test_evt_%'"))
    db.commit()

try:
    # -------------------------------------------------------------
    # TESTE 1: CRIAR TRIAL DE 7 DIAS E VERIFICAR RESTRIÇÕES FIRMES
    # -------------------------------------------------------------
    print("\n[TESTE 1] Criação de Trial de 7 Dias...")
    res = client.post(
        "/api/billing/start-trial",
        json={
            "name": "Cliente Trial Teste",
            "email": TEST_EMAIL_TRIAL,
            "password": "Password123!",
            "company_name": "Empresa Trial Ltda"
        }
    )
    assert res.status_code in (200, 201), f"Erro ao criar trial: {res.text}"
    trial_data = res.json()
    assert "access_token" in trial_data, "Token JWT não retornado"
    assert trial_data["access"]["tier"] == "trial"
    assert trial_data["access"]["status"] == "trial"
    assert trial_data["access"]["trial_days_left"] == 7
    trial_token = trial_data["access_token"]
    trial_headers = {"Authorization": f"Bearer {trial_token}"}
    print(" -> Trial de 7 dias criado com sucesso! Token emitido.")

    # 1.1 Verificar que Estudo de Persona (PRISMA) está BLOQUEADO para trial
    print(" -> Verificando bloqueio firme do Estudo de Persona no Trial...")
    res_persona = client.post(
        "/api/prisma/studies",
        headers=trial_headers,
        json={"depth": "essencial"}
    )
    assert res_persona.status_code == 403, f"Esperado 403 para persona, obtido {res_persona.status_code}: {res_persona.text}"
    err_body = res_persona.json()
    detail = err_body.get("detail", err_body)
    assert detail.get("code") == "FEATURE_LOCKED"
    assert detail.get("feature") == "persona_study"
    print(" -> Sucesso: Estudo de Persona bloqueado com HTTP 403 (FEATURE_LOCKED).")

    # 1.2 Verificar que Swipe File (Biblioteca) lista títulos mas bloqueia full_text
    print(" -> Verificando catálogo do Swipe File no Trial (is_locked=True)...")
    res_lib = client.get("/api/library/items?limit=5", headers=trial_headers)
    assert res_lib.status_code == 200, f"Erro ao listar biblioteca: {res_lib.text}"
    lib_items = res_lib.json().get("items", [])
    if lib_items:
        first_item = lib_items[0]
        assert first_item.get("is_locked") is True, f"Item global deveria estar travado para trial: {first_item}"
        assert "[CONTEÚDO BLOQUEADO" in first_item.get("full_text"), "full_text deveria conter aviso de bloqueio para trial"
        print(f" -> Sucesso: Swipe File exibiu '{first_item.get('title')}' com is_locked=True e texto protegido.")

    # 1.3 Verificar que Linkpage está BLOQUEADA para trial
    print(" -> Verificando bloqueio da Linkpage no Trial...")
    res_lp = client.post(
        "/api/business-memory/linkpage-briefing",
        headers=trial_headers,
        json={"headline": "Bio de teste"}
    )
    assert res_lp.status_code == 403, f"Esperado 403 para linkpage, obtido {res_lp.status_code}: {res_lp.text}"
    detail_lp = res_lp.json().get("detail", res_lp.json())
    assert detail_lp.get("code") == "FEATURE_LOCKED"
    print(" -> Sucesso: Linkpage bloqueada para Trial (FEATURE_LOCKED).")

    # -------------------------------------------------------------
    # TESTE 2: WEBHOOK ASAAS - PAGAMENTO MENSAL / RECORRENTE
    # -------------------------------------------------------------
    print("\n[TESTE 2] Webhook Asaas: PAYMENT_CONFIRMED (Plano Mensal / Recorrência)...")
    event_id_rec = f"test_evt_{uuid.uuid4().hex[:8]}"
    cus_id_rec = f"cus_test_{uuid.uuid4().hex[:8]}"

    payload_rec = {
        "id": event_id_rec,
        "event": "PAYMENT_CONFIRMED",
        "payment": {
            "id": f"pay_{uuid.uuid4().hex[:8]}",
            "customer": cus_id_rec,
            "subscription": f"sub_{uuid.uuid4().hex[:8]}",
            "value": 297.00,
            "billingType": "CREDIT_CARD",
            "status": "CONFIRMED",
            "description": "Assinatura Mensal Marco Zero",
            "invoiceUrl": "https://www.asaas.com/i/test_monthly_inv",
            "confirmedDate": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "customer_email": TEST_EMAIL_RECURRING,
            "customer_name": "Cliente Mensal Recorrente",
        }
    }

    # Processa via event_processor diretamente
    from modules.billing.event_processor import process_asaas_event
    out_rec = process_asaas_event(db, payload_rec)
    assert out_rec.get("outcome") == "payment_confirmed"
    assert out_rec.get("tier") == "recurring"
    assert out_rec.get("is_new_user") is True

    user_rec = db.query(User).filter(User.email == TEST_EMAIL_RECURRING).first()
    assert user_rec is not None
    ent_rec = db.query(AccountEntitlement).filter(AccountEntitlement.user_id == user_rec.id).first()
    assert ent_rec.tier == "recurring"
    assert ent_rec.billing_status == "active"
    print(f" -> Cliente Recorrente criado! Tier={ent_rec.tier}, Status={ent_rec.billing_status}")

    # Emitir token para o cliente recorrente
    from api.dependencies import create_access_token
    token_rec = create_access_token(data={"sub": user_rec.email, "user_id": user_rec.id})
    headers_rec = {"Authorization": f"Bearer {token_rec}"}

    # 2.1 Verificar Swipe File desbloqueado para cliente recorrente
    res_rec_lib = client.get("/api/library/items?limit=5", headers=headers_rec)
    if res_rec_lib.json().get("items"):
        assert res_rec_lib.json()["items"][0].get("is_locked") is False
        print(" -> Sucesso: Swipe File liberado integralmente para cliente recorrente.")

    # 2.2 Verificar REGRA DE NEGÓCIO CRÍTICA: Linkpage é EXCLUSIVA DO ANUAL!
    print(" -> Verificando que cliente RECORRENTE NÃO TEM ACESSO À LINKPAGE...")
    res_rec_lp = client.post(
        "/api/business-memory/linkpage-briefing",
        headers=headers_rec,
        json={"headline": "Bio de teste mensal"}
    )
    assert res_rec_lp.status_code == 403, f"Recorrência não deveria acessar linkpage! Obtido {res_rec_lp.status_code}"
    detail_rec_lp = res_rec_lp.json().get("detail", res_rec_lp.json())
    assert detail_rec_lp.get("code") == "FEATURE_LOCKED"
    print(" -> Sucesso: Linkpage BLOQUEADA para recorrência mensal (exclusivo do plano anual).")

    # -------------------------------------------------------------
    # TESTE 3: WEBHOOK ASAAS - PAGAMENTO ANUAL
    # -------------------------------------------------------------
    print("\n[TESTE 3] Webhook Asaas: PAYMENT_CONFIRMED (Plano Anual)...")
    event_id_ann = f"test_evt_{uuid.uuid4().hex[:8]}"
    cus_id_ann = f"cus_test_{uuid.uuid4().hex[:8]}"
    payload_ann = {
        "id": event_id_ann,
        "event": "PAYMENT_CONFIRMED",
        "payment": {
            "id": f"pay_{uuid.uuid4().hex[:8]}",
            "customer": cus_id_ann,
            "value": 2990.00,  # Valor anual
            "billingType": "PIX",
            "status": "RECEIVED",
            "cycle": "YEARLY",
            "description": "Assinatura Anual Marco Zero",
            "invoiceUrl": "https://www.asaas.com/i/test_annual_inv",
            "confirmedDate": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "customer_email": TEST_EMAIL_ANNUAL,
            "customer_name": "Cliente Anual VIP",
        }
    }

    out_ann = process_asaas_event(db, payload_ann)
    assert out_ann.get("outcome") == "payment_confirmed"
    assert out_ann.get("tier") == "annual"

    user_ann = db.query(User).filter(User.email == TEST_EMAIL_ANNUAL).first()
    ent_ann = db.query(AccountEntitlement).filter(AccountEntitlement.user_id == user_ann.id).first()
    assert ent_ann.tier == "annual"
    assert ent_ann.paid_until > datetime.now(timezone.utc) + timedelta(days=300)
    print(f" -> Cliente Anual criado! Tier={ent_ann.tier}, Pago até={ent_ann.paid_until.strftime('%Y-%m-%d')}")

    token_ann = create_access_token(data={"sub": user_ann.email, "user_id": user_ann.id})
    headers_ann = {"Authorization": f"Bearer {token_ann}"}

    # 3.1 Verificar que cliente ANUAL TEM ACESSO À LINKPAGE
    print(" -> Verificando que cliente ANUAL TEM ACESSO À LINKPAGE...")
    res_ann_lp = client.post(
        "/api/business-memory/linkpage-briefing",
        headers=headers_ann,
        json={
            "headline": "Bio Oficial do Cliente Anual",
            "bio": "Estrategista de Negócios e Crescimento",
            "whatsapp": "11999999999",
            "typography": "Editorial Serif",
            "colors": "#D4AF37,#090909",
        }
    )
    assert res_ann_lp.status_code == 200, f"Cliente anual deveria salvar linkpage: {res_ann_lp.text}"
    print(" -> Sucesso: Cliente Anual publicou briefing da Linkpage com sucesso!")

    # -------------------------------------------------------------
    # TESTE 4: INADIMPLÊNCIA, CARÊNCIA E SUSPENSÃO DE ACESSO (402)
    # -------------------------------------------------------------
    print("\n[TESTE 4] Inadimplência: PAYMENT_OVERDUE e Suspensão de Acesso...")
    # Simula webhook PAYMENT_OVERDUE
    payload_overdue = {
        "id": f"test_evt_{uuid.uuid4().hex[:8]}",
        "event": "PAYMENT_OVERDUE",
        "payment": {
            "id": payload_rec["payment"]["id"],
            "customer": payload_rec["payment"]["customer"],
            "subscription": payload_rec["payment"]["subscription"],
            "value": 297.00,
            "status": "OVERDUE",
            "invoiceUrl": "https://www.asaas.com/i/fatura_vencida_123"
        }
    }
    process_asaas_event(db, payload_overdue)
    db.refresh(ent_rec)
    assert ent_rec.billing_status == "grace", f"Esperado grace, obtido {ent_rec.billing_status}"
    assert ent_rec.last_invoice_url == "https://www.asaas.com/i/fatura_vencida_123"
    print(" -> Webhook PAYMENT_OVERDUE processado: cliente entrou em CARÊNCIA (grace).")

    # Agora simula expiração da carência (atraso de mais de 3 dias)
    ent_rec.overdue_since = datetime.now(timezone.utc) - timedelta(days=5)
    ent_rec.billing_status = "suspended"
    db.commit()

    # Habilita enforcement estrito para testar o bloqueio 402
    orig_enforce = os.environ.get("BILLING_ENFORCE", "false")
    os.environ["BILLING_ENFORCE"] = "true"

    try:
        print(" -> Testando chamada à API protegida durante suspensão...")
        res_suspended = client.get("/api/central/today", headers=headers_rec)
        assert res_suspended.status_code == 402, f"Esperado HTTP 402, obtido {res_suspended.status_code}: {res_suspended.text}"
        body_402 = res_suspended.json()
        detail_402 = body_402.get("detail", body_402)
        assert detail_402.get("code") == "BILLING_SUSPENDED"
        assert detail_402.get("invoice_url") == "https://www.asaas.com/i/fatura_vencida_123"
        print(" -> Sucesso: Chamada bloqueada com HTTP 402 (BILLING_SUSPENDED) e invoice_url retornado!")
    finally:
        os.environ["BILLING_ENFORCE"] = orig_enforce

    # -------------------------------------------------------------
    # TESTE 5: RESTAURAÇÃO / PAGAMENTO CONFIRMADO APÓS ATRASO
    # -------------------------------------------------------------
    print("\n[TESTE 5] Restauração de Acesso após Regularização Financeira...")
    payload_restored = {
        "id": f"test_evt_{uuid.uuid4().hex[:8]}",
        "event": "PAYMENT_RECEIVED",
        "payment": {
            "id": payload_rec["payment"]["id"],
            "customer": payload_rec["payment"]["customer"],
            "subscription": payload_rec["payment"]["subscription"],
            "value": 297.00,
            "status": "RECEIVED",
            "invoiceUrl": "https://www.asaas.com/i/fatura_vencida_123",
            "confirmedDate": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "customer_email": TEST_EMAIL_RECURRING,
        }
    }
    process_asaas_event(db, payload_restored)
    db.refresh(ent_rec)
    assert ent_rec.billing_status == "active"
    assert ent_rec.overdue_since is None
    print(" -> Sucesso: Acesso reativado instantaneamente após pagamento confirmado!")

    # -------------------------------------------------------------
    # TESTE 6: IDEMPOTÊNCIA DE WEBHOOKS
    # -------------------------------------------------------------
    print("\n[TESTE 6] Teste de Idempotência do Webhook Asaas...")
    # Reenvia exatamente o mesmo payload_ann (mesmo ID de evento)
    out_duplicate = process_asaas_event(db, payload_ann)
    assert out_duplicate.get("status") == "ignored"
    assert out_duplicate.get("reason") == "already_processed"
    print(" -> Sucesso: Evento duplicado ignorado de forma idempotente sem alterações no banco.")

    print("\n" + "=" * 70)
    print("TODOS OS 6 TESTES DE INTEGRAÇÃO PASSARAM COM 100% DE SUCESSO!")
    print("=" * 70)

finally:
    cleanup()
    db.close()
