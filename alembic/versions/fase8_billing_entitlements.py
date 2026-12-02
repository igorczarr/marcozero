"""Fase 8: Integracao Asaas - entitlements por cliente e trilha de eventos de cobranca

Revision ID: fase8_billing_entitlements
Revises: fase7_marco_zero_core
Create Date: 2026-11-04 14:40:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector


revision: str = 'fase8_billing_entitlements'
down_revision: Union[str, Sequence[str], None] = 'fase7_marco_zero_core'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    existing = Inspector.from_engine(conn).get_table_names()

    if 'account_entitlements' not in existing:
        op.create_table(
            'account_entitlements',
            sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
            sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
            sa.Column('tenant_id', sa.Integer(), sa.ForeignKey('tenants.id', ondelete='SET NULL'), nullable=True),
            sa.Column('tier', sa.String(20), nullable=False, server_default='recurring'),
            sa.Column('billing_status', sa.String(20), nullable=False, server_default='active'),
            sa.Column('suspension_reason', sa.String(60), nullable=True),
            sa.Column('trial_started_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('trial_ends_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('paid_until', sa.DateTime(timezone=True), nullable=True),
            sa.Column('overdue_since', sa.DateTime(timezone=True), nullable=True),
            sa.Column('suspended_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('canceled_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('asaas_customer_id', sa.String(100), nullable=True),
            sa.Column('asaas_subscription_id', sa.String(100), nullable=True),
            sa.Column('last_invoice_url', sa.Text(), nullable=True),
            sa.Column('manual_override', sa.String(10), nullable=True),
            sa.Column('override_reason', sa.Text(), nullable=True),
            sa.Column('source', sa.String(30), nullable=False, server_default='webhook'),
            sa.Column('last_synced_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.PrimaryKeyConstraint('id'),
        )
        op.create_index('ix_account_entitlements_user_id', 'account_entitlements', ['user_id'], unique=True)
        op.create_index('ix_account_entitlements_tenant_id', 'account_entitlements', ['tenant_id'])
        op.create_index('ix_account_entitlements_tier', 'account_entitlements', ['tier'])
        op.create_index('ix_account_entitlements_billing_status', 'account_entitlements', ['billing_status'])
        op.create_index('ix_account_entitlements_asaas_customer_id', 'account_entitlements', ['asaas_customer_id'])
        op.create_index('ix_account_entitlements_asaas_subscription_id', 'account_entitlements', ['asaas_subscription_id'])

    if 'billing_events' not in existing:
        op.create_table(
            'billing_events',
            sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
            sa.Column('event_key', sa.String(160), nullable=False),
            sa.Column('event_type', sa.String(60), nullable=False),
            sa.Column('asaas_customer_id', sa.String(100), nullable=True),
            sa.Column('asaas_payment_id', sa.String(100), nullable=True),
            sa.Column('user_id', sa.Integer(), nullable=True),
            sa.Column('payload', sa.JSON(), nullable=True),
            sa.Column('outcome', sa.String(40), nullable=True),
            sa.Column('error', sa.Text(), nullable=True),
            sa.Column('received_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.Column('processed_at', sa.DateTime(timezone=True), nullable=True),
            sa.PrimaryKeyConstraint('id'),
        )
        op.create_index('ix_billing_events_event_key', 'billing_events', ['event_key'], unique=True)
        op.create_index('ix_billing_events_event_type', 'billing_events', ['event_type'])
        op.create_index('ix_billing_events_asaas_customer_id', 'billing_events', ['asaas_customer_id'])
        op.create_index('ix_billing_events_asaas_payment_id', 'billing_events', ['asaas_payment_id'])
        op.create_index('ix_billing_events_user_id', 'billing_events', ['user_id'])


def downgrade() -> None:
    conn = op.get_bind()
    existing = Inspector.from_engine(conn).get_table_names()
    if 'billing_events' in existing:
        op.drop_table('billing_events')
    if 'account_entitlements' in existing:
        op.drop_table('account_entitlements')
