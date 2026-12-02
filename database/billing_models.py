"""
Modelos financeiros: direito de acesso (entitlement) por cliente e trilha de eventos do Asaas.

Separacao de responsabilidades:
  * User.role            -> QUEM e (admin / analyst / client).
  * AccountEntitlement   -> O QUE o cliente pode usar, conforme o financeiro (tier + situacao).
  * BillingEvent         -> auditoria e idempotencia de cada evento recebido do Asaas.
  * Subscription         -> livro de pagamentos (ja existente em database.models).
"""
from datetime import datetime, timezone

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean, JSON
from sqlalchemy.orm import relationship

from database.models import Base


def _now():
    return datetime.now(timezone.utc)


class AccountEntitlement(Base):
    """Direito de acesso de um cliente (1 por usuario dono)."""
    __tablename__ = "account_entitlements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="SET NULL"), nullable=True, index=True)

    # 'trial' | 'recurring' | 'annual' | 'legacy'
    tier = Column(String(20), nullable=False, default="recurring", index=True)
    # 'active' | 'trial' | 'grace' | 'suspended' | 'canceled'
    billing_status = Column(String(20), nullable=False, default="active", index=True)
    suspension_reason = Column(String(60), nullable=True)

    trial_started_at = Column(DateTime(timezone=True), nullable=True)
    trial_ends_at = Column(DateTime(timezone=True), nullable=True)

    paid_until = Column(DateTime(timezone=True), nullable=True)
    overdue_since = Column(DateTime(timezone=True), nullable=True)
    suspended_at = Column(DateTime(timezone=True), nullable=True)
    canceled_at = Column(DateTime(timezone=True), nullable=True)

    asaas_customer_id = Column(String(100), nullable=True, index=True)
    asaas_subscription_id = Column(String(100), nullable=True, index=True)
    last_invoice_url = Column(Text, nullable=True)

    # 'allow' | 'block' | None  -> decisao manual do admin, vence qualquer regra automatica
    manual_override = Column(String(10), nullable=True)
    override_reason = Column(Text, nullable=True)

    # 'webhook' | 'trial' | 'backfill' | 'auto_provisioned' | 'admin'
    source = Column(String(30), nullable=False, default="webhook")
    last_synced_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_now, onupdate=_now, nullable=False)

    user = relationship("User", foreign_keys=[user_id])


class BillingEvent(Base):
    """Cada evento do Asaas (ou reconciliacao). Chave unica garante idempotencia."""
    __tablename__ = "billing_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    event_key = Column(String(160), nullable=False, unique=True, index=True)
    event_type = Column(String(60), nullable=False, index=True)
    asaas_customer_id = Column(String(100), nullable=True, index=True)
    asaas_payment_id = Column(String(100), nullable=True, index=True)
    user_id = Column(Integer, nullable=True, index=True)
    payload = Column(JSON, nullable=True)
    outcome = Column(String(40), nullable=True)
    error = Column(Text, nullable=True)
    received_at = Column(DateTime(timezone=True), default=_now, nullable=False)
    processed_at = Column(DateTime(timezone=True), nullable=True)
