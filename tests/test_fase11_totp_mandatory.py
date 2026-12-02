import uuid
import pyotp
from fastapi.testclient import TestClient
from main import app
from database.connection import SessionLocal
from database.models import User, Tenant
from api.utils import get_password_hash

client = TestClient(app)

def test_admin_requires_google_authenticator_setup_and_login():
    """Administrador deve obrigatoriamente configurar e usar Google Authenticator (TOTP)."""
    db = SessionLocal()
    uid = uuid.uuid4().hex[:8]
    admin_email = f"admin_totp_{uid}@marcozero.com"
    pwd = "SenhaForte123!"
    try:
        user = User(
            email=admin_email,
            hashed_password=get_password_hash(pwd),
            role="admin",
            name="Admin Test",
            is_active=True,
            is_totp_enabled=False
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    finally:
        db.close()

    # 1. Primeiro Login: Deve exigir Setup do Google Authenticator com QR Code
    res = client.post(
        "/api/auth/login",
        data={"username": admin_email, "password": pwd},
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    assert res.status_code == 200, res.text
    data = res.json()
    assert data.get("requires_totp_setup") is True
    assert data.get("method") == "totp"
    assert "qr_code_base64" in data
    assert "totp_secret" in data
    secret = data["totp_secret"]

    # 2. Tentativa de Setup com código incorreto deve falhar
    bad_res = client.post(
        "/api/auth/totp/setup-and-verify",
        json={"email": admin_email, "password": pwd, "code": "000000"}
    )
    assert bad_res.status_code == 400

    # 3. Setup com código gerado pelo pyotp (simulando app Google Authenticator no celular)
    totp = pyotp.TOTP(secret)
    valid_code = totp.now()

    setup_res = client.post(
        "/api/auth/totp/setup-and-verify",
        json={"email": admin_email, "password": pwd, "code": valid_code}
    )
    assert setup_res.status_code == 200, setup_res.text
    setup_data = setup_res.json()
    assert "access_token" in setup_data
    assert setup_data["role"] == "admin"

    # 4. Próximo login: Deve exigir 2FA TOTP diretamente (sem precisar reenviar QR Code)
    login2_res = client.post(
        "/api/auth/login",
        data={"username": admin_email, "password": pwd},
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    assert login2_res.status_code == 200
    login2_data = login2_res.json()
    assert login2_data.get("requires_2fa") is True
    assert login2_data.get("method") == "totp"

    # 5. Validação via /api/auth/verify-2fa
    verify_res = client.post(
        "/api/auth/verify-2fa",
        json={"email": admin_email, "password": pwd, "code": totp.now()}
    )
    assert verify_res.status_code == 200, verify_res.text
    assert "access_token" in verify_res.json()

def test_gestor_and_colaborador_require_google_authenticator():
    """Gestores e Colaboradores também devem obrigatoriamente passar pelo Google Authenticator."""
    db = SessionLocal()
    uid = uuid.uuid4().hex[:8]
    roles_to_test = [
        (f"gestor_{uid}@marcozero.com", "gestor"),
        (f"colaborador_{uid}@marcozero.com", "colaborador")
    ]
    pwd = "SenhaForte123!"

    try:
        for email, role in roles_to_test:
            u = User(
                email=email,
                hashed_password=get_password_hash(pwd),
                role=role,
                name=f"User {role}",
                is_active=True,
                is_totp_enabled=False
            )
            db.add(u)
        db.commit()
    finally:
        db.close()

    for email, role in roles_to_test:
        # Login primário deve exigir setup do Google Authenticator
        res = client.post(
            "/api/auth/login",
            data={"username": email, "password": pwd},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert res.status_code == 200
        d = res.json()
        assert d.get("requires_totp_setup") is True
        assert d.get("method") == "totp"
        assert d.get("totp_secret") is not None

        # Validação do código TOTP ativa e libera o JWT
        code = pyotp.TOTP(d["totp_secret"]).now()
        setup_res = client.post(
            "/api/auth/totp/setup-and-verify",
            json={"email": email, "password": pwd, "code": code}
        )
        assert setup_res.status_code == 200
        assert "access_token" in setup_res.json()
        assert setup_res.json()["role"] == role

def test_regular_client_logs_in_without_mandatory_totp():
    """Clientes regulares não têm obrigatoriedade de TOTP por padrão."""
    db = SessionLocal()
    uid = uuid.uuid4().hex[:8]
    client_email = f"cliente_{uid}@marcozero.com"
    pwd = "SenhaForte123!"
    try:
        user = User(
            email=client_email,
            hashed_password=get_password_hash(pwd),
            role="client",
            name="Cliente Normal",
            is_active=True,
            is_totp_enabled=False
        )
        db.add(user)
        db.commit()
    finally:
        db.close()

    res = client.post(
        "/api/auth/login",
        data={"username": client_email, "password": pwd},
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert data.get("requires_totp_setup") is not True
    assert data.get("requires_2fa") is not True
