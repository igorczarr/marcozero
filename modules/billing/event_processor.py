"""
Processador de eventos do Asaas.

Garante:
  1. Idempotência estrita: cada evento (por event_key) é processado apenas uma vez.
  2. Transição correta de status (active, grace, suspended, canceled).
  3. Diferenciação automática entre anual e recorrência.
  4. Criação de usuário e e-mail de ativação SOMENTE no 1º pagamento.
  5. Registro de auditoria completo na tabela billing_events.
"""
from datetime import datetime, timedelta, timezone
import logging
import secrets
from typing import Any, Dict, Optional, Tuple

from sqlalchemy.orm import Session

from api.utils import get_password_hash
from database.billing_models import AccountEntitlement, BillingEvent
from database.models import Subscription, Tenant, User
from modules.auth.activation import generate_activation_token
from modules.billing import asaas_client, config
from modules.billing.access import invalidate
from modules.email.resend_service import send_activation_email

logger = logging.getLogger("billing.processor")


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _parse_date(val: Optional[str]) -> Optional[datetime]:
    if not val:
        return None
    val = val.strip()
    try:
        if "T" in val:
            return datetime.fromisoformat(val.replace("Z", "+00:00"))
        # Asaas geralmente envia 'YYYY-MM-DD'
        parts = [int(p) for p in val.split("-")]
        return datetime(parts[0], parts[1], parts[2], tzinfo=timezone.utc)
    except Exception:
        return None


def is_annual_cycle(
    payment: Dict[str, Any],
    sub_data: Optional[Dict[str, Any]] = None,
    tier: Optional[str] = None,
) -> bool:
    """Retorna True quando o pagamento/assinatura corresponde a um ciclo anual (v2.1 ou legado)."""
    if (tier or "").lower() == "annual":
        return True

    cycle = str((sub_data or {}).get("cycle") or payment.get("cycle") or "").upper().strip()
    if cycle in {"YEARLY", "ANNUALLY", "ANUAL", "YEAR"}:
        return True

    ext_ref = str(payment.get("externalReference") or (sub_data or {}).get("externalReference") or "").lower()
    desc = str(payment.get("description") or (sub_data or {}).get("description") or "").lower()
    combined = f"{ext_ref} {desc}"
    if any(k in combined for k in ("_annual", "anual", "annual", "yearly")):
        return True

    min_annual = config.annual_min_value()
    value = float(payment.get("value") or 0.0)
    if min_annual > 0 and value >= min_annual:
        return True

    return False


def determine_tier(payment: Dict[str, Any], sub_data: Optional[Dict[str, Any]] = None) -> str:
    """Identifica o tier comercial Marco Zero v2.1 (partner, studio, pro) ou legado (annual, recurring)."""
    ext_ref = str(payment.get("externalReference") or (sub_data or {}).get("externalReference") or "").lower()
    desc = str(payment.get("description") or (sub_data or {}).get("description") or "").lower()
    combined = f"{ext_ref} {desc}"

    # 1. Planos comerciais v2.1 explícitos (externalReference mz_partner_*, mz_studio_*, mz_consultoria_*, mz_pro_* ou descrição)
    if "mz_partner" in combined or "partner" in combined or "white-label" in combined:
        return "partner"
    if "mz_studio" in combined or "studio" in combined or "mz_consultoria" in combined or "consultoria" in combined:
        return "studio"
    if "mz_pro" in combined or "plano pro" in combined or "pro · especialista" in combined:
        return "pro"

    # 2. Ciclo explícito da assinatura no Asaas (legado / avulso anual)
    cycle = (sub_data or {}).get("cycle") or payment.get("cycle") or ""
    cycle = str(cycle).upper().strip()
    if cycle in {"YEARLY", "ANNUALLY", "ANUAL", "YEAR"}:
        return "annual"

    # 3. Referência externa ou descrição contendo indicação anual
    if any(k in combined for k in ("anual", "annual", "ano")):
        return "annual"

    # 4. Valor mínimo configurado para plano anual
    min_annual = config.annual_min_value()
    value = float(payment.get("value") or 0.0)
    if min_annual > 0 and value >= min_annual:
        return "annual"

    # 5. Caso padrão para pagamentos recorrentes
    return "recurring"


def _get_or_create_customer_user(
    db: Session, customer_id: str, payment: Dict[str, Any]
) -> Tuple[User, Tenant, bool]:
    """Recupera ou provisiona usuário + tenant a partir do customer do Asaas."""
    customer_email: Optional[str] = None
    customer_name: Optional[str] = None

    if customer_id.startswith("cus_test"):
        customer_name = payment.get("customer_name") or "Cliente Teste Asaas"
        customer_email = payment.get("customer_email") or f"test_{secrets.token_hex(4)}@orion.com"
    else:
        try:
            cust = asaas_client.get_customer(customer_id)
            customer_name = cust.get("name") or "Cliente VIP"
            customer_email = cust.get("email")
        except Exception as exc:
            logger.error("[BILLING] Erro ao consultar cliente %s no Asaas: %s", customer_id, exc)
            customer_email = payment.get("customer_email")
            customer_name = payment.get("customer_name") or "Cliente VIP"

    if not customer_email:
        raise ValueError(f"Customer {customer_id} não possui e-mail cadastrado.")

    customer_email = customer_email.lower().strip()
    user = db.query(User).filter(User.email == customer_email).first()
    is_new = False

    if not user:
        is_new = True
        random_pw = secrets.token_urlsafe(32)
        user = User(
            email=customer_email,
            hashed_password=get_password_hash(random_pw),
            role="client",
            name=customer_name or "Cliente Marco Zero",
            is_active=True,
        )
        db.add(user)
        db.flush()

    tenant = db.query(Tenant).filter(Tenant.owner_id == user.id).first()
    if not tenant:
        first_name = (customer_name or "Cliente").split()[0]
        tenant = Tenant(
            owner_id=user.id,
            name=f"Projeto {first_name}",
            social_handle="@meunegocio",
            lifecycle_stage="paid",
        )
        db.add(tenant)
        db.flush()
    elif not tenant.lifecycle_stage:
        tenant.lifecycle_stage = "paid"
        db.flush()

    return user, tenant, is_new


def process_asaas_event(db: Session, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Ponto de entrada único e idempotente para processar qualquer webhook do Asaas."""
    event = payload.get("event")
    payment = payload.get("payment") or {}
    subscription_payload = payload.get("subscription") or {}

    payment_id = payment.get("id") or payload.get("id")
    customer_id = payment.get("customer") or subscription_payload.get("customer")

    if not event:
        return {"status": "ignored", "reason": "missing_event"}

    # Chave única para idempotência por evento + identificador
    unique_target = payment_id or subscription_payload.get("id") or customer_id or secrets.token_hex(8)
    event_key = f"{event}_{unique_target}"

    # 1. Checagem de idempotência estrita
    existing_event = db.query(BillingEvent).filter(BillingEvent.event_key == event_key).first()
    if existing_event and existing_event.processed_at is not None and existing_event.outcome != "error":
        logger.info("[BILLING] Evento %s já processado anteriormente. Ignorando.", event_key)
        return {
            "status": "ignored",
            "reason": "already_processed",
            "event_key": event_key,
            "processed_at": existing_event.processed_at.isoformat() if existing_event.processed_at else None,
        }

    billing_evt = existing_event or BillingEvent(
        event_key=event_key,
        event_type=event,
        asaas_customer_id=customer_id,
        asaas_payment_id=payment_id,
        payload=payload,
        received_at=_now(),
    )
    if not existing_event:
        db.add(billing_evt)
        db.flush()

    try:
        outcome, extra = _dispatch_event(db, event, payment, subscription_payload, customer_id)
        billing_evt.outcome = outcome
        billing_evt.processed_at = _now()
        billing_evt.error = None
        db.commit()
        return {"status": "success", "outcome": outcome, "event_key": event_key, **extra}
    except Exception as exc:
        db.rollback()
        logger.exception("[BILLING] Falha ao processar evento %s: %s", event_key, exc)
        try:
            billing_evt.outcome = "error"
            billing_evt.error = str(exc)[:1000]
            billing_evt.processed_at = _now()
            db.commit()
        except Exception:
            db.rollback()
        raise


def _dispatch_event(
    db: Session,
    event: str,
    payment: Dict[str, Any],
    subscription_payload: Dict[str, Any],
    customer_id: Optional[str],
) -> Tuple[str, Dict[str, Any]]:
    now = _now()

    # ------------------------------------------------------------------ PAGAMENTO CONFIRMADO
    if event in {"PAYMENT_CONFIRMED", "PAYMENT_RECEIVED"}:
        if not customer_id:
            return "ignored", {"reason": "missing_customer_id"}

        user, tenant, is_new_user = _get_or_create_customer_user(db, customer_id, payment)

        # Buscar dados de assinatura no Asaas se existir
        sub_id = payment.get("subscription")
        sub_data = None
        if sub_id:
            try:
                sub_data = asaas_client.get_subscription(sub_id)
            except Exception as e:
                logger.warning("[BILLING] Não foi possível buscar assinatura %s: %s", sub_id, e)

        tier = determine_tier(payment, sub_data)

        # Calcular paid_until baseado no ciclo (anual = 370 dias, mensal = 33 dias)
        due_date = _parse_date(payment.get("dueDate")) or now
        if is_annual_cycle(payment, sub_data, tier):
            paid_until = due_date + timedelta(days=370)
        else:
            paid_until = due_date + timedelta(days=33)

        invoice_url = payment.get("invoiceUrl") or payment.get("bankSlipUrl")

        ent = db.query(AccountEntitlement).filter(AccountEntitlement.user_id == user.id).first()
        if not ent:
            ent = AccountEntitlement(
                user_id=user.id,
                tenant_id=tenant.id,
                tier=tier,
                billing_status="active",
                paid_until=paid_until,
                asaas_customer_id=customer_id,
                asaas_subscription_id=sub_id,
                last_invoice_url=invoice_url,
                source="webhook",
                last_synced_at=now,
            )
            db.add(ent)
        else:
            # Upgrade ou renovação de status
            ent.tier = tier
            ent.billing_status = "active"
            ent.suspension_reason = None
            ent.overdue_since = None
            ent.suspended_at = None
            # Estende paid_until se for maior que o atual
            if not ent.paid_until or paid_until > ent.paid_until:
                ent.paid_until = paid_until
            ent.asaas_customer_id = customer_id
            if sub_id:
                ent.asaas_subscription_id = sub_id
            if invoice_url:
                ent.last_invoice_url = invoice_url
            ent.last_synced_at = now

        # Registrar no livro de pagamentos Subscription (para compatibilidade histórica)
        payment_id = payment.get("id")
        if payment_id:
            existing_sub = db.query(Subscription).filter(Subscription.asaas_payment_id == payment_id).first()
            if not existing_sub:
                new_sub = Subscription(
                    user_id=user.id,
                    tenant_id=tenant.id,
                    plan=f"marco_zero_{tier}",
                    status="active",
                    amount=payment.get("value"),
                    asaas_customer_id=customer_id,
                    asaas_payment_id=payment_id,
                    lead_uuid=payment.get("externalReference"),
                    created_at=now,
                )
                db.add(new_sub)

        # Enviar e-mail de ativação SOMENTE se for um novo usuário criado agora
        if is_new_user:
            try:
                raw_token = generate_activation_token(db, user, expires_in_days=7)
                send_activation_email(db, user, raw_token)
                logger.info("[BILLING] Novo usuário criado e e-mail de ativação despachado para %s", user.email)
            except Exception as mail_err:
                logger.error("[BILLING] Falha ao enviar ativação para %s: %s", user.email, mail_err)

        invalidate(user.id)
        return "payment_confirmed", {
            "user_id": user.id,
            "tier": tier,
            "paid_until": paid_until.isoformat(),
            "is_new_user": is_new_user,
        }

    # ------------------------------------------------------------------ PAGAMENTO ATRASADO
    if event == "PAYMENT_OVERDUE":
        if not customer_id:
            return "ignored", {"reason": "missing_customer_id"}

        ent = db.query(AccountEntitlement).filter(
            (AccountEntitlement.asaas_customer_id == customer_id)
            | (AccountEntitlement.asaas_subscription_id == payment.get("subscription"))
        ).first()

        if not ent:
            return "ignored", {"reason": "entitlement_not_found"}

        due_date = _parse_date(payment.get("dueDate")) or now
        if not ent.overdue_since:
            ent.overdue_since = due_date

        ent.billing_status = "grace"
        invoice_url = payment.get("invoiceUrl") or payment.get("bankSlipUrl")
        if invoice_url:
            ent.last_invoice_url = invoice_url
        ent.last_synced_at = now

        invalidate(ent.user_id)
        logger.warning("[BILLING] Pagamento atrasado para usuário %s. Entrou em carência (grace).", ent.user_id)
        return "payment_overdue", {"user_id": ent.user_id, "overdue_since": due_date.isoformat()}

    # ------------------------------------------------------------------ ESTORNO OU CHARGEBACK
    if event in {"PAYMENT_REFUNDED", "PAYMENT_CHARGEBACK_REQUESTED"}:
        ent = db.query(AccountEntitlement).filter(
            (AccountEntitlement.asaas_customer_id == customer_id)
            | (AccountEntitlement.asaas_subscription_id == payment.get("subscription"))
        ).first()

        if not ent:
            return "ignored", {"reason": "entitlement_not_found"}

        ent.billing_status = "suspended"
        ent.suspension_reason = "refunded" if event == "PAYMENT_REFUNDED" else "chargeback"
        ent.suspended_at = now
        ent.last_synced_at = now

        invalidate(ent.user_id)
        logger.warning("[BILLING] Acesso suspenso imediatamente para usuário %s por %s", ent.user_id, ent.suspension_reason)
        return "access_suspended", {"user_id": ent.user_id, "reason": ent.suspension_reason}

    # ------------------------------------------------------------------ CANCELAMENTO DE ASSINATURA
    if event in {"SUBSCRIPTION_DELETED", "SUBSCRIPTION_INACTIVATED", "PAYMENT_DELETED"}:
        sub_id = subscription_payload.get("id") or payment.get("subscription")
        ent = db.query(AccountEntitlement).filter(
            (AccountEntitlement.asaas_subscription_id == sub_id)
            | (AccountEntitlement.asaas_customer_id == customer_id)
        ).first()

        if not ent:
            return "ignored", {"reason": "entitlement_not_found"}

        ent.billing_status = "canceled"
        ent.canceled_at = now
        ent.last_synced_at = now

        invalidate(ent.user_id)
        logger.info("[BILLING] Assinatura cancelada para usuário %s. Acesso ativo até paid_until (%s).", ent.user_id, ent.paid_until)
        return "subscription_canceled", {"user_id": ent.user_id, "canceled_at": now.isoformat()}

    # ------------------------------------------------------------------ PAGAMENTO RESTAURADO
    if event == "PAYMENT_RESTORED":
        ent = db.query(AccountEntitlement).filter(
            (AccountEntitlement.asaas_customer_id == customer_id)
            | (AccountEntitlement.asaas_subscription_id == payment.get("subscription"))
        ).first()

        if ent and ent.billing_status in {"grace", "suspended"}:
            ent.billing_status = "active"
            ent.suspension_reason = None
            ent.overdue_since = None
            ent.suspended_at = None
            ent.last_synced_at = now
            invalidate(ent.user_id)
            return "payment_restored", {"user_id": ent.user_id}

    return "ignored", {"reason": f"unhandled_event_{event}"}
