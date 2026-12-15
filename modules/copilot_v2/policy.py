"""Política de risco, matriz Plano x RBAC e token stateless do Copilot Contextual v2."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
from typing import Any, Dict, Tuple
import uuid

from jose import JWTError, jwt
from sqlalchemy.orm import Session

from api.dependencies import ALGORITHM, SECRET_KEY
from database.models import Tenant, User
from database.studio_v3_models import WorkspaceMember
from modules.billing.access import STAFF_ROLES, AccessContext

STRONG_CONFIRMATION_PHRASE = "CONFIRMAR"
PREVIEW_TOKEN_TTL_SECONDS = 900
_TOKEN_PURPOSE = "copilot_preview_v2"

OPERATION_RISK_LEVEL: Dict[str, int] = {
    "read_brand_memory": 1,
    "read_brand_health": 1,
    "read_overview_cockpit": 1,
    "create_draft_asset": 2,
    "create_project_task": 2,
    "upsert_brand_memory_entry": 3,
    "review_brand_memory_entry": 3,
    "create_decision": 3,
    "update_decision": 3,
    "issue_external_approval_link": 4,
    "delete_draft_asset": 4,
    "archive_decision": 4,
}

TIER_MAX_RISK: Dict[str, int] = {
    "trial": 1,
    "pro": 2,
    "recurring": 2,
    "growth": 3,
    "consultoria": 3,
    "consultoria_avulsa": 3,
    "consultoria_anual": 3,
    "annual": 3,
    "studio": 3,
    "legacy": 3,
    "partner": 4,
    "staff": 4,
}

ROLE_MAX_RISK: Dict[str, int] = {
    "viewer": 1,
    "editor": 2,
    "copywriter": 2,
    "designer": 2,
    "approver": 4,
    "client_approver": 4,
    "strategist": 4,
    "owner": 4,
    "staff": 4,
}


class CopilotPolicyError(PermissionError):
    """Erro de autorização com detalhe estruturado (tier/RBAC/feature)."""

    def __init__(self, message: str, detail: Dict[str, Any]) -> None:
        super().__init__(message)
        self.detail = detail


class CopilotConflictError(Exception):
    """Erro de conflito (409) para idempotência em andamento ou reversão duplicada."""


def resolve_member_role(db: Session, user: User, tenant: Tenant) -> str:
    """Resolve papel efetivo do usuário no workspace para cálculo de risco permitido."""
    if (user.role or "").lower() in STAFF_ROLES:
        return "staff"
    if tenant.owner_id == user.id:
        return "owner"
    member = (
        db.query(WorkspaceMember)
        .filter(
            WorkspaceMember.tenant_id == tenant.id,
            WorkspaceMember.user_id == user.id,
            WorkspaceMember.is_active.is_(True),
        )
        .first()
    )
    if not member:
        raise PermissionError("Usuário não possui vínculo ativo neste workspace.")
    return (member.role or "viewer").strip().lower()


def assert_operation_allowed(
    db: Session,
    user: User,
    tenant: Tenant,
    access: AccessContext,
    operation_type: str,
) -> Tuple[int, int, str]:
    """Valida operação na matriz Risco (1..4) x Plano x Papel RBAC."""
    clean_op = (operation_type or "").strip()
    if clean_op not in OPERATION_RISK_LEVEL:
        raise ValueError(f"Operação '{operation_type}' não faz parte do catálogo Copilot v2.")

    required = OPERATION_RISK_LEVEL[clean_op]
    tier_max = 4 if access.is_staff else TIER_MAX_RISK.get(access.tier, 1)
    role = resolve_member_role(db, user, tenant)
    role_max = ROLE_MAX_RISK.get(role, 1)
    allowed = min(tier_max, role_max)

    if required > allowed:
        raise CopilotPolicyError(
            f"Operação '{clean_op}' (Nível {required}) excede o limite permitido (Nível {allowed}).",
            detail={
                "code": "COPILOT_RISK_NOT_ALLOWED",
                "operation_type": clean_op,
                "required_risk_level": required,
                "allowed_risk_level": allowed,
                "tier": access.tier,
                "role": role,
            },
        )

    if clean_op == "issue_external_approval_link" and not (
        access.is_staff or access.has("external_approval_links")
    ):
        raise CopilotPolicyError(
            "Recurso 'external_approval_links' indisponível no plano atual.",
            detail={
                "code": "FEATURE_LOCKED",
                "feature": "external_approval_links",
                "tier": access.tier,
            },
        )

    return required, allowed, role


def canonical_payload_hash(payload: Dict[str, Any]) -> str:
    """Hash SHA-256 determinístico do payload para impedir adulteração entre preview e execute."""
    serialized = json.dumps(
        payload or {},
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def create_preview_token(
    *,
    tenant_id: int,
    actor_user_id: int,
    operation_type: str,
    risk_level: int,
    payload: Dict[str, Any],
) -> str:
    """Emite JWT assinado de curta duração vinculando preview a tenant, ator e payload."""
    now = datetime.now(timezone.utc)
    claims = {
        "purpose": _TOKEN_PURPOSE,
        "tenant_id": tenant_id,
        "actor_user_id": actor_user_id,
        "operation_type": operation_type,
        "risk_level": risk_level,
        "payload_hash": canonical_payload_hash(payload),
        "jti": uuid.uuid4().hex,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=PREVIEW_TOKEN_TTL_SECONDS)).timestamp()),
    }
    return jwt.encode(claims, SECRET_KEY, algorithm=ALGORITHM)


def verify_preview_token(
    token: str,
    *,
    tenant_id: int,
    actor_user_id: int,
    operation_type: str,
    payload: Dict[str, Any],
) -> Dict[str, Any]:
    """Valida integridade, expiração e vínculo estrito do preview_token."""
    if not (token or "").strip():
        raise ValueError("preview_token é obrigatório para executar ações do Copilot.")
    try:
        claims = jwt.decode(token.strip(), SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError as exc:
        raise ValueError("preview_token inválido ou expirado; gere uma nova prévia.") from exc

    if claims.get("purpose") != _TOKEN_PURPOSE:
        raise ValueError("Token informado não pertence ao protocolo de prévia do Copilot.")
    if int(claims.get("tenant_id") or 0) != tenant_id:
        raise PermissionError("preview_token pertence a outro workspace.")
    if int(claims.get("actor_user_id") or 0) != actor_user_id:
        raise PermissionError("preview_token pertence a outro usuário.")
    if claims.get("operation_type") != operation_type:
        raise ValueError("operation_type diverge da prévia autorizada.")
    if claims.get("payload_hash") != canonical_payload_hash(payload):
        raise ValueError("Payload foi alterado após a geração da prévia.")
    return claims
