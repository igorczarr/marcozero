"""
Router do Webhook do Asaas (Marco Zero - Financeiro & Acesso).

Recebe notificações de cobrança e assinatura do Asaas, valida o token
com segurança em tempo constante e delega para o processador de eventos.
"""
import hmac
import logging
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from api.dependencies import get_db
from modules.billing import config
from modules.billing.event_processor import process_asaas_event

logger = logging.getLogger("routers.asaas")
router = APIRouter(prefix="/api/asaas-webhook", tags=["Webhooks Asaas"])


@router.post("")
async def receive_webhook(request: Request, db: Session = Depends(get_db)):
    # 1. Validação estrita do token via header
    configured_token = config.asaas_webhook_token()
    if not configured_token:
        logger.error("[ASAAS WEBHOOK] ASAAS_WEBHOOK_TOKEN não configurado no ambiente. Recusando webhook por segurança.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Webhook token not configured on server"
        )

    received_token = request.headers.get("asaas-access-token") or ""
    if not hmac.compare_digest(received_token, configured_token):
        logger.warning("[ASAAS WEBHOOK] Tentativa de acesso com token inválido.")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid webhook token"
        )

    try:
        payload = await request.json()
    except Exception as e:
        logger.warning("[ASAAS WEBHOOK] Payload JSON inválido: %s", e)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid JSON payload")

    event = payload.get("event")
    logger.info("[ASAAS WEBHOOK] Evento recebido: %s", event)

    # 2. Processamento idempotente através do motor financeiro
    result = process_asaas_event(db, payload)
    return result
