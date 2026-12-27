"""
MARCO ZERO — Governança de Feature Flags do PRISMA v3 (Rollout Padrão v3 & Rollback por Tenant — S8).
"""
from __future__ import annotations

import os
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

# Janela oficial de retenção da projeção retrocompatível `project_to_v1` após a virada S8
V1_COMPAT_RETENTION_RELEASES: int = 2


def is_prisma_enabled() -> bool:
    """Retorna True somente se PRISMA_ENABLED estiver explicitamente ativo no ambiente (aposentado por padrao)."""
    return os.getenv("PRISMA_ENABLED", "false").strip().lower() in {"1", "true", "yes", "on"}

DEFAULT_FLAGS: Dict[str, bool] = {
    "PRISMA_V3_SHADOW": True,        # Executa Claim Ledger + Confidence Report sem quebrar consumidores v1
    "PRISMA_V3_COLLECTORS": True,    # Ativa os 9 coletores unificados + Data Lake Bronze/Silver + Chroma (S2)
    "PRISMA_V3_ML_PERSONA": True,    # Ativa o motor ML de Persona Antropológica (léxico, clusters, ODI, psicometria IC — S3)
    "PRISMA_V3_MARKET": True,        # Ativa Memória Macro/Micro de Subnichos + Market Intel + Gap-Field + Radar + Swipe Vivo (S4)
    "PRISMA_V3_INTERNATIONAL": True, # Ativa Arbitragem Internacional (EN/ES/Ásia), Difusão Temporal & Sazonalidade Preditiva (S5)
    "PRISMA_V3_BRAND_COPY": True,    # Ativa Brand Guard Verificável, Copy Profile 5x5, LTR LightGBM & Persona Sintética (S6)
    "PRISMA_V3_VALIDATION": True,    # Ativa Agente Red Team, Anexo H, Dossiê Profundo & Loop Delta (S7)
    "PRISMA_V3_MEUNEGOCIO": True,    # Gera e expõe propostas `prisma_suggestions` em Meu Negócio
    "PRISMA_V3_STUDIO": True,        # Vincula `claim_ids` e `prisma_claim_feedback` no Estúdio
    "PRISMA_V3_SWIPE": True,         # Usa `select_swipe` completo explicado com fallback seguro
    "PRISMA_V3_DEFAULT": True,       # S8: Promove PRISMA v3 a padrão por tenant (desligar volta ao v1 sem migração reversa)
}


def is_prisma_flag_enabled(
    flag_name: str,
    *,
    raw_data: Optional[Dict[str, Any]] = None,
    default: Optional[bool] = None,
) -> bool:
    """
    Resolve uma flag do PRISMA v3 respeitando:
    1. Override explícito por tenant em `ClientBriefing.raw_data["prisma_flags"][flag_name]`.
    2. Variável de ambiente de processo (`os.environ[flag_name]`).
    3. Valor padrão da fase (`DEFAULT_FLAGS`).
    """
    if isinstance(raw_data, dict):
        tenant_flags = raw_data.get("prisma_flags")
        if isinstance(tenant_flags, dict) and flag_name in tenant_flags:
            val = tenant_flags[flag_name]
            if isinstance(val, bool):
                return val
            return str(val).strip().lower() in {"1", "true", "yes", "on"}

    env_val = os.getenv(flag_name)
    if env_val is not None and env_val.strip() != "":
        return env_val.strip().lower() in {"1", "true", "yes", "on"}

    if default is not None:
        return default
    return DEFAULT_FLAGS.get(flag_name, False)


def get_tenant_prisma_flags(db: Session, tenant_id: int) -> Dict[str, Any]:
    """Retorna o mapa resolvido de flags PRISMA v3 para o `tenant_id`, incluindo overrides explícitos."""
    from database.models import ClientBriefing

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant_id).first()
    raw = (briefing.raw_data or {}) if briefing and isinstance(briefing.raw_data, dict) else {}
    overrides = dict(raw.get("prisma_flags") or {}) if isinstance(raw.get("prisma_flags"), dict) else {}

    resolved = {
        flag_key: is_prisma_flag_enabled(flag_key, raw_data=raw)
        for flag_key in DEFAULT_FLAGS
    }
    return {
        "tenant_id": tenant_id,
        "active_contract": "v3" if resolved.get("PRISMA_V3_DEFAULT", True) else "v1",
        "v1_compat_retained_releases": V1_COMPAT_RETENTION_RELEASES,
        "flags": resolved,
        "tenant_overrides": overrides,
    }


def set_tenant_prisma_flags(
    db: Session,
    tenant_id: int,
    flag_updates: Dict[str, bool],
) -> Dict[str, Any]:
    """
    Atualiza overrides por tenant em `ClientBriefing.raw_data['prisma_flags']`.
    Desligar `PRISMA_V3_DEFAULT=False` faz rollback imediato do contrato primário para `v1` sem migração reversa.
    """
    from database.models import ClientBriefing, Tenant

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant_id).first()
    if briefing is None:
        tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
        briefing = ClientBriefing(
            tenant_id=tenant_id,
            project_name=(tenant.name if tenant else f"Workspace {tenant_id}"),
            niche=(tenant.niche if tenant else "Geral"),
            raw_data={},
        )
        db.add(briefing)
        db.flush()

    raw = dict(briefing.raw_data or {})
    cur_overrides = dict(raw.get("prisma_flags") or {}) if isinstance(raw.get("prisma_flags"), dict) else {}
    for k, v in (flag_updates or {}).items():
        if k in DEFAULT_FLAGS:
            cur_overrides[k] = bool(v)

    raw["prisma_flags"] = cur_overrides
    briefing.raw_data = raw
    db.commit()
    return get_tenant_prisma_flags(db, tenant_id)
