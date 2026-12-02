"""Módulo de emissão, validação e ativação de contas via token seguro.

Regras de Segurança:
- Tokens brutos NUNCA são persistidos no banco de dados. Apenas o hash SHA-256 é armazenado.
- Tokens têm validade de 7 dias e são de uso único (used_at preenchido na ativação).
- Ao ativar a conta e definir a senha, o ciclo de vida do negócio avança de 'paid' para 'onboarding_started'.
"""
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from database.models import User, Tenant, AccountActivationToken
from api.utils import get_password_hash


def hash_token(raw_token: str) -> str:
    """Calcula o hash SHA-256 do token para armazenamento seguro."""
    return hashlib.sha256(raw_token.strip().encode("utf-8")).hexdigest()


def generate_activation_token(db: Session, user: User, expires_in_days: int = 7) -> str:
    """Gera um token criptograficamente seguro e armazena o hash no banco."""
    raw_token = secrets.token_urlsafe(32)
    token_hash_val = hash_token(raw_token)
    expires_at = datetime.now(timezone.utc) + timedelta(days=expires_in_days)

    activation_entry = AccountActivationToken(
        user_id=user.id,
        token_hash=token_hash_val,
        expires_at=expires_at,
        created_at=datetime.now(timezone.utc),
    )
    db.add(activation_entry)
    db.commit()

    return raw_token


def validate_activation_token(db: Session, raw_token: str) -> Tuple[bool, Optional[User], Optional[str]]:
    """
    Valida se um token é existente, não expirado e não utilizado.
    Retorna (is_valid, user, error_reason).
    """
    if not raw_token or not raw_token.strip():
        return False, None, "Token não fornecido."

    token_hash_val = hash_token(raw_token)
    now = datetime.now(timezone.utc)

    record = db.query(AccountActivationToken).filter(
        AccountActivationToken.token_hash == token_hash_val
    ).first()

    if not record:
        return False, None, "Link de ativação inválido ou não encontrado."

    if record.used_at is not None:
        return False, None, "Este link de ativação já foi utilizado anteriormente."

    # Tratamento de timezone seguro
    record_expires = record.expires_at
    if record_expires.tzinfo is None:
        record_expires = record_expires.replace(tzinfo=timezone.utc)

    if record_expires < now:
        return False, None, "Este link de ativação expirou. Solicite um novo link de acesso."

    user = db.query(User).filter(User.id == record.user_id).first()
    if not user:
        return False, None, "Usuário associado ao link não foi encontrado."

    return True, user, None


def activate_account_and_set_password(db: Session, raw_token: str, new_password: str) -> User:
    """
    Consome o token de ativação, define a senha pessoal do usuário
    e avança o estágio de ciclo de vida do tenant para 'onboarding_started'.
    """
    if not new_password or len(new_password.strip()) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A senha deve conter no mínimo 8 caracteres.",
        )

    is_valid, user, error_reason = validate_activation_token(db, raw_token)
    if not is_valid or not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_reason or "Link de ativação inválido ou expirado.",
        )

    # 1. Definir senha
    user.hashed_password = get_password_hash(new_password.strip())
    user.is_active = True

    # 2. Marcar token como utilizado
    token_hash_val = hash_token(raw_token)
    record = db.query(AccountActivationToken).filter(
        AccountActivationToken.token_hash == token_hash_val
    ).first()
    if record:
        record.used_at = datetime.now(timezone.utc)

    # 3. Atualizar ciclo de vida do Tenant associado (paid -> onboarding_started)
    tenant = db.query(Tenant).filter(Tenant.owner_id == user.id).first()
    if tenant and tenant.lifecycle_stage == "paid":
        tenant.lifecycle_stage = "onboarding_started"
        print(f"[LIFECYCLE] Tenant {tenant.id} avançou para 'onboarding_started'")

    db.commit()
    db.refresh(user)
    return user
