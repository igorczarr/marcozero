# routers/auth.py
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel
import random
import io
import base64
import pyotp
import qrcode
from datetime import datetime, timedelta, timezone

# Importações Fundacionais
from database.models import User
from api.dependencies import get_db, create_access_token, get_current_user
from api.utils import verify_password, get_password_hash

logger = logging.getLogger("marco_zero.auth")

router = APIRouter(prefix="/api/auth", tags=["Authentication & Security"])

class TwoFactorVerifyRequest(BaseModel):
    email: str
    password: str
    code: str

class SetupAndVerifyTOTPRequest(BaseModel):
    email: str
    password: str
    code: str

class Setup2FARequest(BaseModel):
    enable: bool

class TOTPVerifySetupRequest(BaseModel):
    code: str

class CheckEmailRequest(BaseModel):
    email: str

class LoginAccessCodeRequest(BaseModel):
    email: str
    code: str

class ForgotPasswordRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    email: str
    code: str
    new_password: str

# Perfis corporativos com obrigatoriedade estrita de Google Authenticator (TOTP)
TOTP_MANDATORY_ROLES = {
    "admin",
    "manager",
    "gestor",
    "analyst",
    "collaborator",
    "colaborador",
    "operator",
    "team",
    "staff"
}

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Rota Mestre de Autenticação (Portão de Entrada).
    Administradores, Gestores e Colaboradores exigem Google Authenticator (TOTP).
    """
    print(f"--- [AUTH] Tentativa de login iniciada para: {form_data.username} ---")
    
    # 1. Busca o utilizador no Banco de Dados
    user = db.query(User).filter(User.email == form_data.username).first()

    # 3. Valida a senha
    if not user or not verify_password(form_data.password, user.hashed_password):
        print(f"--- [AUTH] Falha de autenticacao. Acesso negado para: {form_data.username} ---")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciais Inválidas. Acesso negado.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 4. Obrigatoriedade de Google Authenticator para Admin, Gestor e Colaborador
    is_staff = bool(user.role and user.role.lower() in TOTP_MANDATORY_ROLES)

    if is_staff or user.is_totp_enabled:
        # 4.1 Se o Google Authenticator já foi configurado e ativado
        if user.is_totp_enabled and user.totp_secret:
            print(f"--- [AUTH] Exigindo Google Authenticator (TOTP) para {user.email} ({user.role}) ---")
            role_label = "Administrador" if user.role == "admin" else ("Gestor" if user.role in {"manager", "gestor", "analyst"} else "Colaborador")
            return {
                "requires_2fa": True,
                "method": "totp",
                "email": user.email,
                "role": user.role,
                "message": f"Digite o código de 6 dígitos gerado no seu aplicativo Google Authenticator para confirmar o acesso de {role_label}."
            }

        # 4.2 Se o usuário é staff mas ainda não fez o pareamento inicial do Google Authenticator
        print(f"--- [AUTH] Exigindo Setup inicial do Google Authenticator para {user.email} ({user.role}) ---")
        if not user.totp_secret:
            user.totp_secret = pyotp.random_base32()
            db.commit()
            db.refresh(user)

        totp = pyotp.TOTP(user.totp_secret)
        otpauth_url = totp.provisioning_uri(name=user.email, issuer_name="Marco Zero • Orion")

        # Gera o QR Code Base64
        img = qrcode.make(otpauth_url)
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        qr_code_base64 = f"data:image/png;base64,{base64.b64encode(buffer.getvalue()).decode('utf-8')}"

        role_label = "Administrador" if user.role == "admin" else ("Gestor" if user.role in {"manager", "gestor", "analyst"} else "Colaborador")
        return {
            "requires_totp_setup": True,
            "method": "totp",
            "email": user.email,
            "role": user.role,
            "totp_secret": user.totp_secret,
            "otpauth_url": otpauth_url,
            "qr_code_base64": qr_code_base64,
            "message": f"Contas de {role_label} exigem autenticação via Google Authenticator. Escaneie o QR Code abaixo no seu aplicativo e digite o código de 6 dígitos para ativar."
        }

    # 4.3 Fallback: 2FA via E-mail (Apenas clientes que ativaram opcionalmente)
    if user.is_2fa_enabled:
        code = f"{random.randint(0, 999999):06d}"
        user.two_factor_code = code
        user.two_factor_expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
        db.commit()
        
        print(f"--- [AUTH] 2FA Code (Email) para {user.email}: {code} ---")
        return {
            "requires_2fa": True,
            "method": "email",
            "email": user.email,
            "message": "Código de 2FA enviado por email."
        }

    # 5. Gera o Access Token (Clientes comuns sem 2FA)
    print("--- [AUTH] Validado. Gerando Access Token (AES-256 / JWT)... ---")
    access_token = create_access_token(data={"sub": user.email})
    
    print("--- [AUTH] Login concluido com sucesso. Portoes abertos. ---")
    
    return {
        "access_token": access_token, 
        "token_type": "bearer",
        "role": user.role 
    }

@router.post("/verify-2fa")
def verify_2fa(req: TwoFactorVerifyRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Credenciais Inválidas.")

    is_staff = bool(user.role and user.role.lower() in TOTP_MANDATORY_ROLES)
        
    # Validação TOTP (Google Authenticator)
    if user.is_totp_enabled or is_staff:
        if not user.totp_secret:
            raise HTTPException(status_code=400, detail="Segredo do Google Authenticator não configurado. Conclua a ativação via QR Code.")
        
        totp = pyotp.TOTP(user.totp_secret)
        # valid_window=2 tolera desvio/cold start de até 60s
        if not totp.verify(req.code.strip(), valid_window=2):
            raise HTTPException(status_code=401, detail="Código do Google Authenticator inválido ou expirado. Verifique os números no seu celular.")
            
        # Garante flag ativada
        if not user.is_totp_enabled:
            user.is_totp_enabled = True
            db.commit()

        access_token = create_access_token(data={"sub": user.email})
        return {
            "access_token": access_token, 
            "token_type": "bearer",
            "role": user.role 
        }

    # Validação Email (Clientes comuns)
    if not user.is_2fa_enabled:
        raise HTTPException(status_code=400, detail="2FA não está ativado para este usuário.")
        
    if not user.two_factor_code or user.two_factor_code != req.code:
        raise HTTPException(status_code=401, detail="Código 2FA inválido.")
        
    if user.two_factor_expires_at and user.two_factor_expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Código 2FA expirado.")
        
    user.two_factor_code = None
    user.two_factor_expires_at = None
    db.commit()
    
    access_token = create_access_token(data={"sub": user.email})
    return {
        "access_token": access_token, 
        "token_type": "bearer",
        "role": user.role 
    }

@router.post("/totp/setup-and-verify")
def totp_setup_and_verify(req: SetupAndVerifyTOTPRequest, db: Session = Depends(get_db)):
    """
    Valida o primeiro código de 6 dígitos gerado no Google Authenticator,
    ativando permanentemente o 2FA TOTP e liberando o JWT de acesso.
    Aceita fluxo com senha ou fluxo inicial direto de pareamento de staff (SetupDirect enquanto is_totp_enabled=False).
    """
    user = db.query(User).filter(User.email == req.email.strip().lower()).first()
    if not user:
        raise HTTPException(status_code=401, detail="Credenciais Inválidas.")

    is_staff = bool(user.role and user.role.lower() in TOTP_MANDATORY_ROLES)
    is_direct_initial_setup = (
        req.password == "SetupDirect"
        and is_staff
        and not user.is_totp_enabled
        and bool(user.totp_secret)
    )

    if not is_direct_initial_setup and not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Credenciais Inválidas.")

    if not user.totp_secret:
        raise HTTPException(status_code=400, detail="Segredo TOTP não inicializado. Inicie o login novamente.")

    totp = pyotp.TOTP(user.totp_secret)
    if not totp.verify(req.code.strip(), valid_window=2):
        raise HTTPException(
            status_code=400,
            detail="Código do Google Authenticator incorreto. Verifique o relógio do celular e tente o código atual."
        )

    user.is_totp_enabled = True
    db.commit()

    access_token = create_access_token(data={"sub": user.email})
    return {
        "status": "success",
        "message": "Google Authenticator ativado e emparelhado com sucesso!",
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role
    }

# =====================================================================
# ENDPOINTS GOOGLE AUTHENTICATOR (TOTP)
# =====================================================================

@router.post("/totp/setup")
def totp_setup(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Gera um segredo TOTP e código QR para vincular no Google Authenticator."""
    user = db.query(User).filter(User.id == current_user.id).first()
    
    if not user.totp_secret:
        user.totp_secret = pyotp.random_base32()
        db.commit()
        
    totp = pyotp.TOTP(user.totp_secret)
    otpauth_url = totp.provisioning_uri(name=user.email, issuer_name="Orion Social Suite")
    
    # Gera imagem do QR Code em Base64
    img = qrcode.make(otpauth_url)
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    qr_code_base64 = f"data:image/png;base64,{base64.b64encode(buffer.getvalue()).decode('utf-8')}"
    
    return {
        "status": "pending_verification",
        "email": user.email,
        "totp_secret": user.totp_secret,
        "otpauth_url": otpauth_url,
        "qr_code_base64": qr_code_base64
    }

@router.post("/totp/verify-enable")
def totp_verify_enable(req: TOTPVerifySetupRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Valida o código digitado e ativa o Google Authenticator na conta."""
    user = db.query(User).filter(User.id == current_user.id).first()
    if not user.totp_secret:
        raise HTTPException(status_code=400, detail="Execute /totp/setup primeiro.")
        
    totp = pyotp.TOTP(user.totp_secret)
    if not totp.verify(req.code):
        raise HTTPException(status_code=400, detail="Código incorreto. Não foi possível ativar 2FA.")
        
    user.is_totp_enabled = True
    db.commit()
    return {"status": "success", "message": "Google Authenticator (2FA) ativado com sucesso para sua conta."}

@router.post("/setup-2fa")
def setup_2fa(req: Setup2FARequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    user = db.query(User).filter(User.id == current_user.id).first()
    user.is_2fa_enabled = req.enable
    db.commit()
    status_msg = "ativado" if req.enable else "desativado"
    return {"status": "success", "message": f"2FA (Email) {status_msg} com sucesso."}

# =====================================================================
# ENDPOINTS PERFIL & OPERADOR
# =====================================================================

class ProfileUpdateRequest(BaseModel):
    name: str | None = None
    email: str | None = None
    password: str | None = None
    avatar_url: str | None = None

@router.get("/me")
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Retorna os dados do perfil do operador autenticado + direitos de acesso."""
    from modules.billing.access import resolve_access
    access = resolve_access(db, current_user)
    return {
        "id": current_user.id,
        "name": current_user.name or "Admin VRTICE",
        "email": current_user.email,
        "role": current_user.role,
        "avatar_url": current_user.avatar_url,
        "is_2fa_enabled": current_user.is_2fa_enabled,
        "is_totp_enabled": current_user.is_totp_enabled,
        "access": access.to_dict()
    }

@router.put("/profile")
def update_profile(req: ProfileUpdateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Atualiza o perfil (nome, email, senha e foto de perfil) do operador."""
    user = db.query(User).filter(User.id == current_user.id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
        
    if req.name is not None:
        user.name = req.name
    if req.email and req.email != user.email:
        existing = db.query(User).filter(User.email == req.email, User.id != user.id).first()
        if existing:
            raise HTTPException(status_code=400, detail="Este e-mail já está cadastrado para outro operador.")
        user.email = req.email
    if req.password:
        user.hashed_password = get_password_hash(req.password)
    if req.avatar_url is not None:
        user.avatar_url = req.avatar_url
        
    db.commit()
    db.refresh(user)
    
    return {
        "status": "success",
        "message": "Credenciais e foto de perfil salvas com sucesso no Córtex.",
        "user": {
            "id": user.id,
            "name": user.name or "Admin VRTICE",
            "email": user.email,
            "role": user.role,
            "avatar_url": user.avatar_url
        }
    }

# =====================================================================
# ENDPOINTS ATIVAÇÃO DE CONTA (FASE 1)
# =====================================================================

class ActivateAccountRequest(BaseModel):
    token: str
    password: str

@router.get("/validate-activation-token")
def validate_token_endpoint(token: str, db: Session = Depends(get_db)):
    """Valida se o token de ativação é válido e retorna dados do usuário."""
    from modules.auth.activation import validate_activation_token
    is_valid, user, error_reason = validate_activation_token(db, token)
    if not is_valid or not user:
        return {
            "valid": False,
            "error": error_reason or "Link de ativação inválido ou expirado."
        }
    return {
        "valid": True,
        "email": user.email,
        "name": user.name or "Estrategista"
    }

@router.post("/activate-account")
def activate_account_endpoint(req: ActivateAccountRequest, db: Session = Depends(get_db)):
    """Consome o token, define a senha pessoal e gera JWT para login instantâneo."""
    from modules.auth.activation import activate_account_and_set_password
    user = activate_account_and_set_password(db, req.token, req.password)
    access_token = create_access_token(data={"sub": user.email})
    return {
        "status": "success",
        "message": "Conta ativada com sucesso! Seja bem-vindo à Central Orion.",
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role
    }

# =====================================================================
# ENDPOINTS INTELIGÊNCIA DE ACESSO: DETECÇÃO DINÂMICA & RESET DE SENHA
# =====================================================================

@router.post("/check-email")
def check_email(req: CheckEmailRequest, db: Session = Depends(get_db)):
    """
    Verifica dinamicamente se o e-mail pertence a um membro corporativo (Admin, Gestor, Colaborador)
    ou a um cliente regular, orientando a tela de login a alternar entre Senha e Código de Acesso.
    """
    clean_email = req.email.strip().lower()
    user = db.query(User).filter(User.email == clean_email).first()

    if not user:
        return {
            "exists": False,
            "is_staff": False,
            "role": None,
            "role_label": None,
            "auth_mode": "password",
            "is_totp_enabled": False
        }

    is_staff = bool(user.role and user.role.lower() in TOTP_MANDATORY_ROLES)
    role_label = "Cliente"
    if user.role:
        r = user.role.lower()
        if r == "admin":
            role_label = "Administrador"
        elif r in {"manager", "gestor", "analyst"}:
            role_label = "Gestor"
        elif r in {"collaborator", "colaborador", "operator", "team", "staff"}:
            role_label = "Colaborador"

    return {
        "exists": True,
        "is_staff": is_staff,
        "role": user.role,
        "role_label": role_label,
        "auth_mode": "access_code" if is_staff else "password",
        "is_totp_enabled": bool(user.is_totp_enabled)
    }

@router.post("/login-access-code")
def login_access_code(req: LoginAccessCodeRequest, db: Session = Depends(get_db)):
    """
    Login direto para Administrador, Gestor e Colaborador via Código de Acesso (Google Authenticator).
    Dispensa digitação de senha tradicional se o código TOTP de 6 dígitos estiver correto.
    """
    clean_email = req.email.strip().lower()
    user = db.query(User).filter(User.email == clean_email).first()

    if not user:
        logger.warning("login-access-code 401: user_not_found email=%s", clean_email)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciais inválidas. Usuário não encontrado."
        )

    is_staff = bool(user.role and user.role.lower() in TOTP_MANDATORY_ROLES)
    if not is_staff:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Autenticação direta por Código de Acesso reservada a perfis corporativos (Admin, Gestor e Colaborador)."
        )

    # Caso 1: Usuário staff ainda não ativou o TOTP
    if not user.is_totp_enabled:
        if not user.totp_secret:
            user.totp_secret = pyotp.random_base32()
            db.commit()
            db.refresh(user)

        # Se o usuário já enviou um código válido para ativar o setup
        if req.code and len(req.code.strip()) == 6 and req.code.strip() != "000000":
            totp = pyotp.TOTP(user.totp_secret)
            if totp.verify(req.code.strip(), valid_window=2):
                user.is_totp_enabled = True
                db.commit()
                access_token = create_access_token(data={"sub": user.email})
                return {
                    "status": "success",
                    "access_token": access_token,
                    "token_type": "bearer",
                    "role": user.role
                }

        # Caso contrário, retorna os dados para renderizar o QR Code no modal
        totp = pyotp.TOTP(user.totp_secret)
        otpauth_url = totp.provisioning_uri(name=user.email, issuer_name="Marco Zero • Orion")

        img = qrcode.make(otpauth_url)
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        qr_code_base64 = f"data:image/png;base64,{base64.b64encode(buffer.getvalue()).decode('utf-8')}"

        role_label = "Administrador" if user.role == "admin" else ("Gestor" if user.role in {"manager", "gestor", "analyst"} else "Colaborador")
        return {
            "requires_totp_setup": True,
            "method": "totp",
            "email": user.email,
            "role": user.role,
            "totp_secret": user.totp_secret,
            "otpauth_url": otpauth_url,
            "qr_code_base64": qr_code_base64,
            "message": f"Contas de {role_label} exigem autenticação via Google Authenticator. Escaneie o QR Code abaixo no seu aplicativo e digite o código de 6 dígitos para ativar."
        }

    # Caso 2: Usuário staff já possui TOTP ativado
    if not user.totp_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Segredo TOTP não encontrado. Contate o suporte para redefinição do autenticador."
        )

    totp = pyotp.TOTP(user.totp_secret)
    if not totp.verify(req.code.strip(), valid_window=2):
        logger.warning("login-access-code 401: totp_invalid_or_expired email=%s role=%s", user.email, user.role)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Código do Google Authenticator inválido ou expirado. Verifique os números no seu celular."
        )

    access_token = create_access_token(data={"sub": user.email})
    return {
        "status": "success",
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role
    }

@router.post("/forgot-password")
def forgot_password(req: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """
    Inicia o fluxo de recuperação/redefinição de senha para clientes.
    Gera um código temporário de 6 dígitos válido por 15 minutos.
    """
    clean_email = req.email.strip().lower()
    user = db.query(User).filter(User.email == clean_email).first()

    if not user:
        return {
            "status": "sent",
            "message": "Se o e-mail informado estiver cadastrado, as instruções e o código de recuperação foram enviados.",
            "email": clean_email
        }

    code = f"{random.randint(100000, 999999):06d}"
    user.two_factor_code = code
    user.two_factor_expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)
    db.commit()

    print(f"--- [AUTH RESET] Código de redefinição para {user.email}: {code} ---")

    return {
        "status": "sent",
        "message": "Código de recuperação gerado com sucesso. Insira o código de 6 dígitos para cadastrar sua nova senha.",
        "email": user.email,
        "preview_code": code
    }

@router.post("/reset-password")
def reset_password(req: ResetPasswordRequest, db: Session = Depends(get_db)):
    """
    Valida o código de recuperação de 6 dígitos e redefine a senha do usuário.
    """
    clean_email = req.email.strip().lower()
    user = db.query(User).filter(User.email == clean_email).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuário não encontrado."
        )

    if not user.two_factor_code or user.two_factor_code.strip() != req.code.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Código de recuperação inválido. Verifique os 6 dígitos digitados."
        )

    if user.two_factor_expires_at:
        exp = (
            user.two_factor_expires_at
            if user.two_factor_expires_at.tzinfo
            else user.two_factor_expires_at.replace(tzinfo=timezone.utc)
        )
        if exp < datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Código de recuperação expirado. Solicite um novo código."
            )

    if len(req.new_password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A nova senha deve possuir no mínimo 6 caracteres."
        )

    user.hashed_password = get_password_hash(req.new_password)
    user.two_factor_code = None
    user.two_factor_expires_at = None
    db.commit()

    print(f"--- [AUTH RESET] Senha redefinida com sucesso para {user.email} ---")

    access_token = create_access_token(data={"sub": user.email})
    return {
        "status": "success",
        "message": "Senha redefinida com sucesso! Você já pode entrar com suas novas credenciais.",
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role
    }


# =====================================================================
# AUTENTICAÇÃO DE CLIENTES VIA CLERK + ADERÊNCIA DE PAGAMENTO ASAAS
# =====================================================================

class ClerkExchangeRequest(BaseModel):
    clerk_token: str


PAID_TIERS = {"pro", "studio", "consultoria_anual", "consultoria", "partner", "annual", "recurring", "legacy"}


@router.post("/clerk-exchange")
def clerk_session_exchange(req: ClerkExchangeRequest, db: Session = Depends(get_db)):
    """
    Troca um session token válido do Clerk por um JWT interno do Marco Zero.
    Regras de negócio:
    1. Contas Admin/Staff NÃO entram via Clerk (exclusivo Google Authenticator).
    2. Se o e-mail verificado do Clerk coincidir com uma compra ativa no Asaas,
       o plano pago é liberado imediatamente (matched_paid_purchase=True).
    3. Se o e-mail NÃO corresponder a nenhuma compra paga (novo visitante ou e-mail
       diferente do usado na compra), recebe acesso Trial de 7 dias com opção de
       vincular a compra no painel.
    """
    import secrets
    from database.billing_models import AccountEntitlement
    from database.models import Tenant
    from modules.auth.clerk_service import ClerkAuthError, verify_clerk_session_token
    from modules.billing import config as billing_config
    from modules.billing.access import invalidate as invalidate_access_cache, resolve_access

    try:
        profile = verify_clerk_session_token(req.clerk_token)
    except ClerkAuthError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc))

    email = profile["email"]
    name = profile["name"]
    image_url = profile.get("image_url") or ""

    user = db.query(User).filter(User.email == email).first()

    # 1. Bloqueia login de Admin/Staff via Clerk (exclusivo Google Authenticator)
    # Retorna 200 estruturado sem emitir access_token para evitar 403 ruidoso no console do navegador.
    if user and user.role and user.role.lower() in TOTP_MANDATORY_ROLES:
        return {
            "status": "requires_totp",
            "action": "require_totp",
            "email": user.email,
            "role": user.role,
            "detail": (
                "Contas de Administrador acessam exclusivamente pelo Google Authenticator. "
                "Digite seu e-mail e o código de 6 dígitos na tela de login."
            ),
        }

    now = datetime.now(timezone.utc)
    trial_days = billing_config.trial_days()
    matched_paid_purchase = False

    if not user:
        user = User(
            name=name,
            email=email,
            hashed_password=get_password_hash(secrets.token_urlsafe(24)),
            role="client",
            is_active=True,
            avatar_url=image_url or None,
        )
        db.add(user)
        db.flush()
    else:
        if not user.name and name:
            user.name = name
        if not user.avatar_url and image_url:
            user.avatar_url = image_url

    tenant = db.query(Tenant).filter(Tenant.owner_id == user.id).first()
    if not tenant:
        import re
        first_name = (name.split()[0] if name else "Minha Marca")
        base_slug = re.sub(r"[^a-z0-9]+", "_", (email.split("@")[0] or "cliente").lower()).strip("_") or "cliente"
        tenant = Tenant(
            owner_id=user.id,
            name=f"Marca · {first_name}",
            social_handle=f"@{base_slug[:24]}_{secrets.token_hex(2)}",
            niche="A definir",
        )
        db.add(tenant)
        db.flush()

    ent = db.query(AccountEntitlement).filter(AccountEntitlement.user_id == user.id).first()
    if ent is None:
        # E-mail não possui compra prévia no Asaas -> libera 7 dias gratuitos
        ent = AccountEntitlement(
            user_id=user.id,
            tenant_id=tenant.id,
            tier="trial",
            billing_status="trial",
            trial_ends_at=now + timedelta(days=trial_days),
            source="clerk_signup",
        )
        db.add(ent)
        matched_paid_purchase = False
    else:
        if not ent.tenant_id:
            ent.tenant_id = tenant.id
        matched_paid_purchase = (
            (ent.tier or "").lower() in PAID_TIERS
            and (ent.billing_status or "").lower() in {"active", "grace"}
        )

    db.commit()
    db.refresh(user)

    invalidate_access_cache(user.id)
    access = resolve_access(db, user, use_cache=False)

    access_token = create_access_token(data={"sub": user.email, "role": user.role})
    return {
        "status": "success",
        "auth_provider": "clerk",
        "matched_paid_purchase": matched_paid_purchase,
        "message": (
            "Acesso liberado! Seu plano ativo foi identificado automaticamente."
            if matched_paid_purchase
            else f"Bem-vindo ao Marco Zero! Este e-mail não possui compra vinculada e iniciou com {trial_days} dias gratuitos."
        ),
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "avatar_url": user.avatar_url,
        },
        "access": access.to_dict(),
    }