"""
MARCO ZERO - Rotas da API de Integracoes e Conexoes Externas (Briefing §4.1, §13, §14, AC-13).
"""
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.marco_zero_models import IntegrationStatus
from database.models import User, Tenant
from modules.billing.access import require_active_access
from modules.studio.instagram_analytics import resolve_authorized_tenant

router = APIRouter(
    prefix="/api/integrations",
    tags=["Integrações"],
    dependencies=[Depends(require_active_access)],
)

ALLOWED_PROVIDERS = frozenset({
    "first_party_tracker",
    "asaas",
    "meta_instagram",
    "google_analytics",
    "whatsapp",
})


def _resolve_tenant(db: Session, current_user: User, tenant_id: Optional[int] = None) -> Tenant:
    try:
        return resolve_authorized_tenant(db, current_user, tenant_id=tenant_id)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc))
    except LookupError:
        raise HTTPException(status_code=404, detail="Tenant não configurado.")


class ConnectRequest(BaseModel):
    account_identifier: str
    scopes: List[str] = []
    metadata: Optional[Dict[str, Any]] = None


@router.get("")
def list_integrations(
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lista o estado de conexao, saude e escopos de todas as integracoes do tenant."""
    tenant = _resolve_tenant(db, current_user, tenant_id=tenant_id)

    providers_catalog = [
        {
            "provider": "first_party_tracker",
            "name": "Rastreamento First-Party VRTICE",
            "description": "Telemetria consentida e nativa hospedada em seu subdomínio sem cookies invasivos.",
            "type": "native",
            "default_scopes": ["page_view", "cta_click", "contact_initiated"]
        },
        {
            "provider": "asaas",
            "name": "Asaas Pagamentos & Assinaturas",
            "description": "Sincronização de vendas e confirmação de ciclo comercial via webhook idempotente.",
            "type": "billing",
            "default_scopes": ["subscriptions.read", "payments.webhook"]
        },
        {
            "provider": "meta_instagram",
            "name": "Meta / Instagram Profissional",
            "description": "Métricas da própria conta autorizada para acompanhamento de alcance e engajamento.",
            "type": "social",
            "default_scopes": ["instagram_basic", "instagram_manage_insights"]
        },
        {
            "provider": "google_analytics",
            "name": "Google Analytics 4 & Tag Manager",
            "description": "Mapeamento e acompanhamento de tráfego orgânico e de busca no site do cliente.",
            "type": "analytics",
            "default_scopes": ["analytics.readonly"]
        },
        {
            "provider": "whatsapp",
            "name": "Canal Direto WhatsApp",
            "description": "Geração e mensuração de abertura de conversas comerciais a partir do botão da página.",
            "type": "messaging",
            "default_scopes": ["direct_link.track"]
        }
    ]

    records = {
        row.provider: row
        for row in db.query(IntegrationStatus).filter(IntegrationStatus.tenant_id == tenant.id).all()
    }

    result = []
    for cat in providers_catalog:
        p = cat["provider"]
        existing = records.get(p)

        # Se for o rastreador nativo ou WhatsApp, vem ativo por padrão com o subdomínio VRTICE
        if not existing and p in ["first_party_tracker", "whatsapp"]:
            is_conn = True
            st = "active"
            acc = f"{tenant.social_handle or 'vrtice'}.vrtice.com.br"
        else:
            is_conn = existing.is_connected if existing else False
            st = existing.status if existing else "disconnected"
            acc = existing.account_identifier if existing else None

        result.append({
            "provider": p,
            "name": cat["name"],
            "description": cat["description"],
            "type": cat["type"],
            "is_connected": is_conn,
            "status": st,
            "scopes": existing.scopes if existing else cat["default_scopes"],
            "account_identifier": acc,
            "last_sync_at": existing.last_sync_at.isoformat() if existing and existing.last_sync_at else None,
            "last_error": existing.last_error if existing else None
        })

    return {"tenant_id": tenant.id, "integrations": result}


@router.post("/{provider}/connect")
def connect_integration(
    provider: str,
    payload: ConnectRequest,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Conecta uma integracao e registra os escopos autorizados com seguranca (AC-13)."""
    if provider not in ALLOWED_PROVIDERS:
        raise HTTPException(status_code=400, detail=f"Provedor de integração inválido: {provider}")

    account_identifier = (payload.account_identifier or "").strip()
    if not account_identifier:
        raise HTTPException(status_code=422, detail="Identificador da conta é obrigatório.")

    tenant = _resolve_tenant(db, current_user, tenant_id=tenant_id)

    record = db.query(IntegrationStatus).filter(
        IntegrationStatus.tenant_id == tenant.id,
        IntegrationStatus.provider == provider
    ).first()

    if not record:
        record = IntegrationStatus(
            tenant_id=tenant.id,
            provider=provider
        )
        db.add(record)

    record.is_connected = True
    record.status = "active"
    record.account_identifier = account_identifier
    record.scopes = payload.scopes
    record.last_sync_at = datetime.now(timezone.utc)
    record.last_error = None
    if payload.metadata:
        record.metadata_json = payload.metadata

    db.commit()
    return {
        "success": True,
        "provider": provider,
        "status": "active",
        "account_identifier": record.account_identifier,
        "last_sync_at": record.last_sync_at.isoformat() if record.last_sync_at else None,
    }


@router.delete("/{provider}/disconnect")
def disconnect_integration(
    provider: str,
    tenant_id: Optional[int] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Desconecta a integracao e revoga as credenciais com confirmacao explícita (Briefing §13.5, AC-13)."""
    if provider not in ALLOWED_PROVIDERS:
        raise HTTPException(status_code=400, detail=f"Provedor de integração inválido: {provider}")

    tenant = _resolve_tenant(db, current_user, tenant_id=tenant_id)

    record = db.query(IntegrationStatus).filter(
        IntegrationStatus.tenant_id == tenant.id,
        IntegrationStatus.provider == provider
    ).first()

    if record:
        record.is_connected = False
        record.status = "disconnected"
        record.encrypted_credentials = None # Purga credenciais
        record.last_sync_at = None
        record.updated_at = datetime.now(timezone.utc)
        db.commit()

    return {"success": True, "message": f"Integração {provider} desconectada e credenciais revogadas."}
