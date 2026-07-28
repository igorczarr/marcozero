# routers/auth.py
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

router = APIRouter(prefix="/api/auth", tags=["Authentication & Security"])

class TwoFactorVerifyRequest(BaseModel):
    email: str
    password: str
    code: str

class Setup2FARequest(BaseModel):
    enable: bool

class TOTPVerifySetupRequest(BaseModel):
    code: str

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Rota Mestre de Autenticação (Portão de Entrada).
    """
    print(f"--- [AUTH] Tentativa de login iniciada para: {form_data.username} ---")
    
    # 1. Busca o utilizador no Banco de Dados
    user = db.query(User).filter(User.email == form_data.username).first()
    
    # (O Auto-seed inseguro que permitia criação on-the-fly foi removido na Fase 4)

    # 3. Valida a senha
    if not user or not verify_password(form_data.password, user.hashed_password):
        print(f"--- [AUTH] Falha de autenticacao. Acesso negado para: {form_data.username} ---")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciais Inválidas. Acesso negado.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 4. Verifica 2FA TOTP (Google Authenticator)
    if user.is_totp_enabled:
        print(f"--- [AUTH] Exigindo 2FA via Google Authenticator para {user.email} ---")
        return {
            "requires_2fa": True,
            "method": "totp",
            "email": user.email,
            "message": "Digite o código de 6 dígitos do seu Google Authenticator."
        }

    # 4.1 Verifica 2FA Email (Fallback)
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
            "message": "Código de 2FA enviado por email (simulado no console)."
        }

    # 5. Gera o Access Token (Assinatura JWT usando a SECRET_KEY)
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
        
    # Validação TOTP (Google Authenticator)
    if user.is_totp_enabled:
        if not user.totp_secret:
            raise HTTPException(status_code=400, detail="Segredo TOTP não configurado.")
        
        totp = pyotp.TOTP(user.totp_secret)
        if not totp.verify(req.code):
            raise HTTPException(status_code=401, detail="Código do Google Authenticator inválido.")
            
        access_token = create_access_token(data={"sub": user.email})
        return {
            "access_token": access_token, 
            "token_type": "bearer",
            "role": user.role 
        }

    # Validação Email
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
def get_me(current_user: User = Depends(get_current_user)):
    """Retorna os dados do perfil do operador autenticado."""
    return {
        "id": current_user.id,
        "name": current_user.name or "Admin VRTICE",
        "email": current_user.email,
        "role": current_user.role,
        "avatar_url": current_user.avatar_url,
        "is_2fa_enabled": current_user.is_2fa_enabled,
        "is_totp_enabled": current_user.is_totp_enabled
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