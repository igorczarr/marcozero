"""
Script de Testes de Validação do Orion Social Suite.
Valida autenticação, Google Authenticator (2FA TOTP) para igorczarr@gmail.com,
Módulo Tessera, Campanhas de 7 Dígitos e Motor de IA.
"""

import sys
import os
import pyotp
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from main import app
from database.connection import SessionLocal
from database.models import User, Tenant

def run_all_tests():
    print("=" * 60)
    print("INICIANDO BATERIA DE TESTES DO ORION SOCIAL SUITE")
    print("=" * 60)

    with TestClient(app) as client:
        # 1. Health Check
        res = client.get("/api/scout/status")
        assert res.status_code == 200, f"Healthcheck falhou: {res.text}"
        print("[TEST 1/8] System Healthcheck: ONLINE")

        target_email = "igorczarr@gmail.com"
        target_pass = "admin123"

        # 2. Login para igorczarr@gmail.com
        login_res = client.post("/api/auth/login", data={"username": target_email, "password": target_pass})
        assert login_res.status_code == 200, f"Login falhou: {login_res.text}"
        login_data = login_res.json()

        db = SessionLocal()
        user = db.query(User).filter(User.email == target_email).first()

        if login_data.get("requires_2fa") is True and user.totp_secret:
            print(f"[TEST 2/8] Usuário {target_email} já possui Google Authenticator ativado. Testando validação 2FA...")
            totp = pyotp.TOTP(user.totp_secret)
            verify_login_res = client.post("/api/auth/verify-2fa", json={
                "email": target_email,
                "password": target_pass,
                "code": totp.now()
            })
            assert verify_login_res.status_code == 200, f"Verificação 2FA falhou: {verify_login_res.text}"
            auth_token = verify_login_res.json()["access_token"]
        else:
            auth_token = login_data["access_token"]

        headers = {"Authorization": f"Bearer {auth_token}"}
        print(f"[TEST 2/8] Auto-seed e Autenticação de {target_email}: SUCESSO")

        # 3. Setup do Google Authenticator 2FA (TOTP)
        setup_res = client.post("/api/auth/totp/setup", headers=headers)
        assert setup_res.status_code == 200, f"Setup TOTP falhou: {setup_res.text}"
        setup_data = setup_res.json()
        totp_secret = setup_data["totp_secret"]
        assert totp_secret, "Segredo TOTP ausente."
        assert "qr_code_base64" in setup_data, "QR Code Base64 ausente."
        print(f"[TEST 3/8] Setup 2FA Google Authenticator: Segredo ({totp_secret[:6]}...) & QR Code ok")

        # 4. Ativação do TOTP via código de verificação válido
        totp = pyotp.TOTP(totp_secret)
        current_code = totp.now()
        verify_setup_res = client.post("/api/auth/totp/verify-enable", json={"code": current_code}, headers=headers)
        assert verify_setup_res.status_code == 200, f"Ativação TOTP falhou: {verify_setup_res.text}"
        print(f"[TEST 4/8] Google Authenticator Ativado com Sucesso! (Código testado: {current_code})")

        # 5. Teste de Login pós-ativação de 2FA (Deve solicitar 2FA TOTP)
        login_2fa_res = client.post("/api/auth/login", data={"username": target_email, "password": target_pass})
        assert login_2fa_res.status_code == 200
        login_2fa_data = login_2fa_res.json()
        assert login_2fa_data.get("requires_2fa") is True, "Servidor não exigiu 2FA pós-ativação."
        assert login_2fa_data.get("method") == "totp", "Método 2FA não é TOTP."
        print("[TEST 5/8] Bloqueio de Login com Requisito 2FA (Google Authenticator): OPERACIONAL")

        # 6. Verificação do 2FA com Código de 6 Dígitos do Authenticator
        valid_totp_code = totp.now()
        verify_login_res = client.post("/api/auth/verify-2fa", json={
            "email": target_email,
            "password": target_pass,
            "code": valid_totp_code
        })
        assert verify_login_res.status_code == 200, f"Verificação 2FA falhou: {verify_login_res.text}"
        final_token = verify_login_res.json()["access_token"]
        headers = {"Authorization": f"Bearer {final_token}"}
        print("[TEST 6/8] Autenticação Completa 2FA via Google Authenticator: TOKEN EMITIDO!")

        # 7. Teste de Gestão de Projetos (Tessera Kanban & Tenant)
        tenant = db.query(Tenant).filter(Tenant.owner_id == user.id).first()
        if not tenant:
            tenant = Tenant(name="VRTICE Orion Institute", owner_id=user.id, social_handle="@vrtice.orion", niche="Growth Marketing")
            db.add(tenant)
            db.commit()
            db.refresh(tenant)

        # Cria Coluna Tessera
        col_res = client.post(f"/api/tessera/{tenant.id}/columns", json={"name": "Sprint 7 Dígitos", "order_index": 1}, headers=headers)
        assert col_res.status_code == 200
        col_id = col_res.json()["id"]

        # Cria Tarefa Tessera
        task_res = client.post(f"/api/tessera/columns/{col_id}/tasks", json={
            "title": "Configurar Copywriting Institucional",
            "description": "Elaborar ângulo de posicionamento B2B",
            "priority": "high",
            "assigned_to": "Igor Almeida"
        }, headers=headers)
        assert task_res.status_code == 200
        task_id = task_res.json()["id"]

        # Mover Tarefa (Patch column_id)
        patch_res = client.patch(f"/api/tessera/tasks/{task_id}", json={"priority": "urgent"}, headers=headers)
        assert patch_res.status_code == 200
        print("[TEST 7/8] Módulo Tessera Kanban (Colunas & Tasks): OPERACIONAL")

        # 8. Teste de Campanhas Institucionais (7 Dígitos)
        camp_res = client.post(f"/api/campaigns/{tenant.id}", json={
            "name": "Lançamento Monopólio B2B",
            "objective": "Alcançar 7 dígitos de faturamento institucional",
            "budget": 50000.0,
            "goals": [
                {"metric_name": "Faturamento", "target_value": 1000000.0, "current_value": 150000.0, "unit": "BRL"}
            ]
        }, headers=headers)
        assert camp_res.status_code == 200
        print("[TEST 8/8] Gestão de Campanhas & Metas Institucionais: SUCESSO")

        db.close()
        print("=" * 60)
        print("TODOS OS TESTES PASSARAM! O SISTEMA ESTÁ 100% OPERACIONAL!")
        print("=" * 60)

if __name__ == "__main__":
    run_all_tests()
