"""Constantes canônicas, RBAC, serialização e dual-write seguro da Brand Memory."""
from __future__ import annotations

from datetime import datetime, timezone
import json
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from database.marco_zero_2_models import BrandMemoryEntry
from database.models import ClientBriefing, Tenant, User
from database.studio_v3_models import WorkspaceMember
from modules.billing.access import STAFF_ROLES

CANONICAL_BLOCKS = (
    "essence",
    "identity",
    "positioning",
    "audience",
    "offer",
    "communication",
    "proofs_lgpd",
    "channels",
)
VALID_ORIGINS = ("declared", "observed", "inferred")
VALID_STATUSES = ("pending", "approved", "rejected", "superseded")
VALID_CONFIDENCE = ("high", "medium", "preliminary")

_ROLE_SCOPES: Dict[str, frozenset] = {
    "read": frozenset({"owner", "strategist", "copywriter", "designer", "client_approver"}),
    "edit": frozenset({"owner", "strategist", "copywriter", "designer"}),
    "approve": frozenset({"owner", "strategist", "client_approver"}),
}


def iso_dt(dt: Optional[datetime]) -> Optional[str]:
    if dt is None:
        return None
    val = dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    return val.isoformat()


def validate_block(block: str) -> str:
    clean = (block or "").strip().lower()
    if clean not in CANONICAL_BLOCKS:
        raise ValueError(f"Bloco inválido: '{block}'. Permitidos: {', '.join(CANONICAL_BLOCKS)}.")
    return clean


def validate_confidence(level: str) -> str:
    clean = (level or "preliminary").strip().lower()
    if clean not in VALID_CONFIDENCE:
        raise ValueError(f"Confiança inválida: '{level}'. Use high, medium ou preliminary.")
    return clean


def _extract_text(value_json: Any) -> str:
    if isinstance(value_json, str):
        return value_json.strip()
    if isinstance(value_json, dict):
        for key in ("text", "value", "summary", "label"):
            v = value_json.get(key)
            if isinstance(v, str) and v.strip():
                return v.strip()
        return json.dumps(value_json, ensure_ascii=False)
    return str(value_json or "").strip()


def assert_workspace_permission(db: Session, user: User, tenant: Tenant, scope: str) -> None:
    if tenant.owner_id == user.id or (user.role or "").lower() in STAFF_ROLES:
        return
    member = (
        db.query(WorkspaceMember)
        .filter(
            WorkspaceMember.tenant_id == tenant.id,
            WorkspaceMember.user_id == user.id,
            WorkspaceMember.is_active.is_(True),
        )
        .first()
    )
    allowed_roles = _ROLE_SCOPES.get(scope, frozenset())
    if not member or (member.role or "").lower() not in allowed_roles:
        raise PermissionError(f"Papel sem permissão '{scope}' neste workspace.")


def actor_payload(db: Session, user_id: Optional[int], tenant_id: int) -> Optional[Dict[str, Any]]:
    if not user_id:
        return None
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        return {"user_id": user_id, "actor_name": "Usuário", "role": "member"}
    member = (
        db.query(WorkspaceMember)
        .filter(WorkspaceMember.tenant_id == tenant_id, WorkspaceMember.user_id == u.id)
        .first()
    )
    return {"user_id": u.id, "actor_name": u.name or u.email, "role": (member.role if member else u.role) or "client"}


def serialize_entry(db: Session, entry: BrandMemoryEntry) -> Dict[str, Any]:
    return {
        "id": entry.id,
        "tenant_id": entry.tenant_id,
        "block": entry.block,
        "field_key": entry.field_key,
        "value_json": entry.value_json,
        "origin": entry.origin,
        "validation_status": entry.validation_status,
        "confidence_level": entry.confidence_level,
        "confidence_reason": entry.confidence_reason,
        "evidences": list(entry.evidence_ids_json or []),
        "owner_actor": actor_payload(db, entry.owner_user_id, entry.tenant_id),
        "version": entry.version,
        "created_at": iso_dt(entry.created_at),
        "updated_at": iso_dt(entry.updated_at),
    }


def sync_legacy_briefing(db: Session, tenant: Tenant, block: str, field_key: str, value_json: Any) -> None:
    """Dual-write apenas em metadados de briefing; nunca altera ContentAsset aprovado/publicado (CA-04)."""
    text_val = _extract_text(value_json)
    if not text_val:
        return
    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    if briefing is None:
        briefing = ClientBriefing(tenant_id=tenant.id, project_name=tenant.name, niche=tenant.niche, answers={})
        db.add(briefing)
        db.flush()

    mapping = {
        ("essence", "business_goal"): "business_goal",
        ("audience", "target_audience"): "target_audience_raw",
        ("positioning", "unique_value_proposition"): "unique_value_proposition_raw",
    }
    attr = mapping.get((block, field_key))
    if attr:
        setattr(briefing, attr, text_val)
    elif (block, field_key) == ("identity", "tone_of_voice"):
        ans = dict(briefing.answers or {})
        ans["tone_of_voice"] = text_val
        briefing.answers = ans
