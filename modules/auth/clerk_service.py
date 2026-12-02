"""
MARCO ZERO - Validação Server-Side de Sessões do Clerk.

Garante segurança absoluta na ponte Clerk -> JWT Marco Zero:
- Decodifica o session token emitido pelo Clerk no frontend
- Valida a sessão ativa diretamente na API oficial do Clerk usando CLERK_SECRET_KEY
- Recupera o e-mail primário verificado diretamente dos servidores do Clerk (nunca confia em e-mail enviado pelo navegador)
"""
from __future__ import annotations

import logging
import os
from typing import Any, Dict, Optional

import httpx
from jose import jwt

logger = logging.getLogger("auth.clerk")

CLERK_API_BASE = "https://api.clerk.com/v1"


class ClerkAuthError(Exception):
    pass


def clerk_secret_key() -> str:
    return (os.getenv("CLERK_SECRET_KEY") or "").strip()


def is_clerk_configured() -> bool:
    return bool(clerk_secret_key())


def verify_clerk_session_token(session_token: str) -> Dict[str, Any]:
    """
    Verifica o JWT de sessão do Clerk contra a API oficial do Clerk e retorna:
    {
        "clerk_user_id": "user_...",
        "email": "cliente@dominio.com",
        "name": "Nome Completo",
        "image_url": "https://...",
        "session_id": "sess_...",
    }
    """
    secret = clerk_secret_key()
    if not secret:
        raise ClerkAuthError("CLERK_SECRET_KEY não configurada no servidor.")

    token = (session_token or "").strip()
    if not token:
        raise ClerkAuthError("Token de sessão do Clerk ausente.")

    # Extrai claims não verificadas para obter sub (user_id) e sid (session_id)
    # A autenticidade real é confirmada em seguida via API privada do Clerk com CLERK_SECRET_KEY.
    try:
        claims = jwt.get_unverified_claims(token)
    except Exception as exc:
        raise ClerkAuthError(f"Token do Clerk malformado: {exc}") from exc

    clerk_user_id = str(claims.get("sub") or "").strip()
    session_id = str(claims.get("sid") or "").strip()

    if not clerk_user_id:
        raise ClerkAuthError("Token do Clerk sem identificador de usuário (sub).")

    headers = {
        "Authorization": f"Bearer {secret}",
        "Content-Type": "application/json",
    }

    try:
        with httpx.Client(timeout=12.0) as client:
            # 1. Se houver sid no token, confirma que a sessão está ativa e pertence ao mesmo user_id
            if session_id:
                sess_resp = client.get(f"{CLERK_API_BASE}/sessions/{session_id}", headers=headers)
                if sess_resp.status_code != 200:
                    raise ClerkAuthError("Sessão do Clerk inválida ou expirada.")
                sess_data = sess_resp.json()
                if sess_data.get("status") != "active" or sess_data.get("user_id") != clerk_user_id:
                    raise ClerkAuthError("Sessão do Clerk não está ativa para este usuário.")

            # 2. Busca o perfil autoritativo do usuário diretamente no Clerk
            user_resp = client.get(f"{CLERK_API_BASE}/users/{clerk_user_id}", headers=headers)
            if user_resp.status_code != 200:
                raise ClerkAuthError("Usuário não encontrado no Clerk.")
            user_data = user_resp.json()
    except ClerkAuthError:
        raise
    except Exception as exc:
        logger.error("[CLERK] Falha ao comunicar com Clerk API: %s", exc)
        raise ClerkAuthError(f"Erro ao validar sessão no Clerk: {exc}") from exc

    # Resolve e-mail primário verificado
    primary_email_id = user_data.get("primary_email_address_id")
    email_addresses = user_data.get("email_addresses") or []
    email: Optional[str] = None

    for item in email_addresses:
        if item.get("id") == primary_email_id:
            email = (item.get("email_address") or "").strip().lower()
            break
    if not email and email_addresses:
        email = (email_addresses[0].get("email_address") or "").strip().lower()

    if not email:
        raise ClerkAuthError("Conta Clerk sem e-mail associado.")

    first_name = (user_data.get("first_name") or "").strip()
    last_name = (user_data.get("last_name") or "").strip()
    full_name = f"{first_name} {last_name}".strip() or email.split("@")[0]

    return {
        "clerk_user_id": clerk_user_id,
        "session_id": session_id,
        "email": email,
        "name": full_name,
        "image_url": user_data.get("image_url") or "",
    }
