import uuid
import pyotp
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient
from main import app
from database.connection import SessionLocal
from database.models import User
from api.utils import get_password_hash, verify_password

client = TestClient(app)

def test_check_email_dynamic_detection():
    """Valida se o endpoint /api/auth/check-email detecta corretamente papéis corporativos vs clientes."""
    db = SessionLocal()
    uid = uuid.uuid4().hex[:8]
    admin_email = f"admin_{uid}@marcozero.com"
    gestor_email = f"gestor_{uid}@marcozero.com"
    colab_email = f"colab_{uid}@marcozero.com"
    client_email = f"client_{uid}@empresa.com"
    
    try:
        # Admin
        u_admin = User(
            email=admin_email,
            hashed_password=get_password_hash("Senha123!"),
            role="admin",
            name="Admin Test",
            is_active=True,
            is_totp_enabled=True,
            totp_secret=pyotp.random_base32()
        )
        # Gestor
        u_gestor = User(
            email=gestor_email,
            hashed_password=get_password_hash("Senha123!"),
            role="gestor",
            name="Gestor Test",
            is_active=True
        )
        # Colaborador
        u_colab = User(
            email=colab_email,
            hashed_password=get_password_hash("Senha123!"),
            role="colaborador",
            name="Colaborador Test",
            is_active=True
        )
        # Cliente regular
        u_client = User(
            email=client_email,
            hashed_password=get_password_hash("Senha123!"),
            role="client",
            name="Cliente Test",
            is_active=True
        )
        db.add_all([u_admin, u_gestor, u_colab, u_client])
        db.commit()
    finally:
        db.close()

    # 1. Checagem Admin
    res_admin = client.post("/api/auth/check-email", json={"email": admin_email})
    assert res_admin.status_code == 200
    d_admin = res_admin.json()
    assert d_admin["exists"] is True
    assert d_admin["is_staff"] is True
    assert d_admin["auth_mode"] == "access_code"
    assert d_admin["role_label"] == "Administrador"

    # 2. Checagem Gestor
    res_gestor = client.post("/api/auth/check-email", json={"email": gestor_email})
    assert res_gestor.status_code == 200
    d_gestor = res_gestor.json()
    assert d_gestor["exists"] is True
    assert d_gestor["is_staff"] is True
    assert d_gestor["auth_mode"] == "access_code"
    assert d_gestor["role_label"] == "Gestor"

    # 3. Checagem Colaborador
    res_colab = client.post("/api/auth/check-email", json={"email": colab_email})
    assert res_colab.status_code == 200
    d_colab = res_colab.json()
    assert d_colab["exists"] is True
    assert d_colab["is_staff"] is True
    assert d_colab["auth_mode"] == "access_code"
    assert d_colab["role_label"] == "Colaborador"

    # 4. Checagem Cliente regular
    res_client = client.post("/api/auth/check-email", json={"email": client_email})
    assert res_client.status_code == 200
    d_client = res_client.json()
    assert d_client["exists"] is True
    assert d_client["is_staff"] is False
    assert d_client["auth_mode"] == "password"
    assert d_client["role_label"] == "Cliente"

    # 5. Checagem e-mail inexistente
    res_none = client.post("/api/auth/check-email", json={"email": "desconhecido@teste.com"})
    assert res_none.status_code == 200
    d_none = res_none.json()
    assert d_none["exists"] is False
    assert d_none["is_staff"] is False
    assert d_none["auth_mode"] == "password"


def test_login_access_code_direct():
    """Valida login direto de staff via Código de Acesso do Google Authenticator."""
    db = SessionLocal()
    uid = uuid.uuid4().hex[:8]
    staff_email = f"gestor_totp_{uid}@marcozero.com"
    secret = pyotp.random_base32()
    
    try:
        user = User(
            email=staff_email,
            hashed_password=get_password_hash("SenhaForte!"),
            role="gestor",
            name="Gestor TOTP Test",
            is_active=True,
            is_totp_enabled=True,
            totp_secret=secret
        )
        db.add(user)
        db.commit()
    finally:
        db.close()

    # 1. Código incorreto
    bad_res = client.post(
        "/api/auth/login-access-code",
        json={"email": staff_email, "code": "999999"}
    )
    assert bad_res.status_code == 401

    # 2. Código correto do Google Authenticator
    totp = pyotp.TOTP(secret)
    valid_code = totp.now()

    ok_res = client.post(
        "/api/auth/login-access-code",
        json={"email": staff_email, "code": valid_code}
    )
    assert ok_res.status_code == 200, ok_res.text
    d_ok = ok_res.json()
    assert "access_token" in d_ok
    assert d_ok["role"] == "gestor"


def test_password_reset_flow():
    """Valida o fluxo completo de redefinição de senha para usuários."""
    db = SessionLocal()
    uid = uuid.uuid4().hex[:8]
    user_email = f"cliente_reset_{uid}@empresa.com"
    initial_pwd = "SenhaAntiga123!"
    new_pwd = "NovaSenhaForte2026!"
    
    try:
        user = User(
            email=user_email,
            hashed_password=get_password_hash(initial_pwd),
            role="client",
            name="Cliente Reset Test",
            is_active=True
        )
        db.add(user)
        db.commit()
    finally:
        db.close()

    # 1. Solicita recuperação de senha
    forgot_res = client.post("/api/auth/forgot-password", json={"email": user_email})
    assert forgot_res.status_code == 200
    f_data = forgot_res.json()
    assert f_data["status"] == "sent"
    code = f_data.get("preview_code")
    assert code is not None
    assert len(code) == 6

    # 2. Tenta redefinir com código errado
    bad_reset = client.post(
        "/api/auth/reset-password",
        json={"email": user_email, "code": "000000", "new_password": new_pwd}
    )
    assert bad_reset.status_code == 400

    # 3. Tenta redefinir com senha curta
    short_reset = client.post(
        "/api/auth/reset-password",
        json={"email": user_email, "code": code, "new_password": "123"}
    )
    assert short_reset.status_code == 400

    # 4. Redefine com sucesso
    ok_reset = client.post(
        "/api/auth/reset-password",
        json={"email": user_email, "code": code, "new_password": new_pwd}
    )
    assert ok_reset.status_code == 200, ok_reset.text
    r_data = ok_reset.json()
    assert r_data["status"] == "success"
    assert "access_token" in r_data

    # 5. Valida que a nova senha funciona no login padrão
    login_res = client.post(
        "/api/auth/login",
        data={"username": user_email, "password": new_pwd},
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    assert login_res.status_code == 200
    l_data = login_res.json()
    assert "access_token" in l_data
