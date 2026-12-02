"""
Motor de Reconciliação Periódica Asaas <-> Marco Zero.

Verifica:
  1. Expiração de períodos de teste de 7 dias (trial -> trial_expired).
  2. Término de carência para faturas vencidas (grace -> suspended).
  3. Consulta de faturas em atraso no Asaas para detectar inadimplência silenciosa.
  4. Auto-cura de assinaturas que voltaram a ser pagas.
"""
from datetime import datetime, timedelta, timezone
import logging
from typing import Dict, Any

from sqlalchemy.orm import Session

from database.billing_models import AccountEntitlement
from database.connection import SessionLocal
from modules.billing import asaas_client, config
from modules.billing.access import invalidate

logger = logging.getLogger("billing.reconciliation")


def _now() -> datetime:
    return datetime.now(timezone.utc)


def reconcile_all_accounts(db: Session) -> Dict[str, Any]:
    """Executa a varredura completa de todas as contas."""
    now = _now()
    grace_delta = timedelta(days=config.grace_days())

    entitlements = db.query(AccountEntitlement).all()
    stats = {
        "total_scanned": len(entitlements),
        "trials_expired": 0,
        "grace_started": 0,
        "suspended_from_grace": 0,
        "auto_restored": 0,
        "errors": 0,
    }

    for ent in entitlements:
        try:
            # 1. Pular administradores / staff com override
            if ent.manual_override == "allow":
                continue

            # 2. Checagem de Trial de 7 Dias
            if ent.tier == "trial":
                if ent.trial_ends_at:
                    trial_end = ent.trial_ends_at if ent.trial_ends_at.tzinfo else ent.trial_ends_at.replace(tzinfo=timezone.utc)
                    if now > trial_end and ent.billing_status != "suspended":
                        ent.billing_status = "suspended"
                        ent.suspension_reason = "trial_expired"
                        ent.suspended_at = now
                        invalidate(ent.user_id)
                        stats["trials_expired"] += 1
                        logger.info("[RECONCILE] Trial de 7 dias expirado para usuário %s.", ent.user_id)
                continue

            # 3. Clientes Legados
            if ent.tier == "legacy":
                continue

            # 4. Transição de Carência (Grace) para Suspensão
            if ent.billing_status == "grace" and ent.overdue_since:
                overdue = ent.overdue_since if ent.overdue_since.tzinfo else ent.overdue_since.replace(tzinfo=timezone.utc)
                if now > overdue + grace_delta:
                    ent.billing_status = "suspended"
                    ent.suspension_reason = "overdue_grace_expired"
                    ent.suspended_at = now
                    invalidate(ent.user_id)
                    stats["suspended_from_grace"] += 1
                    logger.warning("[RECONCILE] Carência de %d dias esgotada para usuário %s. Acesso suspenso.", config.grace_days(), ent.user_id)
                    continue

            # 5. Consulta Asaas se possuir asaas_customer_id
            if ent.asaas_customer_id:
                try:
                    overdue_list = asaas_client.list_payments(
                        customer=ent.asaas_customer_id,
                        status="OVERDUE",
                        limit=1
                    ).get("data", [])

                    if overdue_list:
                        overdue_payment = overdue_list[0]
                        due_str = overdue_payment.get("dueDate")
                        if due_str and not ent.overdue_since:
                            parts = [int(p) for p in due_str.split("-")]
                            ent.overdue_since = datetime(parts[0], parts[1], parts[2], tzinfo=timezone.utc)

                        if ent.billing_status == "active":
                            ent.billing_status = "grace"
                            stats["grace_started"] += 1
                            invalidate(ent.user_id)
                    else:
                        # Se não há mais faturas atrasadas e estava em carência ou suspenso por atraso
                        if ent.billing_status in {"grace", "suspended"} and ent.suspension_reason in {"overdue", "overdue_grace_expired", None}:
                            ent.billing_status = "active"
                            ent.suspension_reason = None
                            ent.overdue_since = None
                            ent.suspended_at = None
                            stats["auto_restored"] += 1
                            invalidate(ent.user_id)
                except Exception as api_err:
                    logger.warning("[RECONCILE] Falha ao consultar Asaas para customer %s: %s", ent.asaas_customer_id, api_err)

            ent.last_synced_at = now
        except Exception as e:
            stats["errors"] += 1
            logger.error("[RECONCILE] Erro ao reconciliar usuário %s: %s", ent.user_id, e)

    db.commit()
    return stats


def run_reconciliation_job():
    """Worker background autônomo chamado pelo scheduler."""
    db = SessionLocal()
    try:
        logger.info("[RECONCILE] Iniciando ciclo de reconciliação financeira Asaas...")
        res = reconcile_all_accounts(db)
        logger.info("[RECONCILE] Concluído: %s", res)
    except Exception as e:
        logger.error("[RECONCILE] Falha na execução: %s", e)
    finally:
        db.close()
