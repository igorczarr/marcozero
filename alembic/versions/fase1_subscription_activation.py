"""Fase 1: Subscriptions, Account Activation, Outbox Emails, Tenant Lifecycle Stage

Revision ID: fase1_subscription_activation
Revises: checkup_v1
Create Date: 2026-10-13 20:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = 'fase1_subscription_activation'
down_revision: Union[str, Sequence[str], None] = 'checkup_v1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Adicionar lifecycle_stage em tenants
    op.add_column(
        'tenants',
        sa.Column('lifecycle_stage', sa.String(length=50), nullable=False, server_default='paid')
    )
    # Atualiza tenants existentes se já completaram onboarding
    op.execute("""
        UPDATE tenants
        SET lifecycle_stage = CASE
            WHEN onboarding_completed_at IS NOT NULL THEN 'brief_complete'
            WHEN linkpage_completed = true THEN 'onboarding_started'
            ELSE 'paid'
        END;
    """)

    # 2. Criar tabela subscriptions
    op.create_table(
        'subscriptions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=True),
        sa.Column('plan', sa.String(length=100), nullable=False, server_default='orion_essential'),
        sa.Column('status', sa.String(length=50), nullable=False, server_default='active'),
        sa.Column('amount', sa.Float(), nullable=True),
        sa.Column('start_date', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('renewal_date', sa.DateTime(timezone=True), nullable=True),
        sa.Column('asaas_customer_id', sa.String(length=100), nullable=True),
        sa.Column('asaas_payment_id', sa.String(length=100), nullable=False),
        sa.Column('lead_uuid', sa.String(length=100), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_subscriptions_asaas_payment_id', 'subscriptions', ['asaas_payment_id'], unique=True)
    op.create_index('ix_subscriptions_user_id', 'subscriptions', ['user_id'], unique=False)
    op.create_index('ix_subscriptions_tenant_id', 'subscriptions', ['tenant_id'], unique=False)
    op.create_index('ix_subscriptions_asaas_customer_id', 'subscriptions', ['asaas_customer_id'], unique=False)
    op.create_index('ix_subscriptions_lead_uuid', 'subscriptions', ['lead_uuid'], unique=False)

    # 3. Criar tabela account_activation_tokens
    op.create_table(
        'account_activation_tokens',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('token_hash', sa.String(length=64), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('used_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_account_activation_tokens_token_hash', 'account_activation_tokens', ['token_hash'], unique=True)
    op.create_index('ix_account_activation_tokens_user_id', 'account_activation_tokens', ['user_id'], unique=False)

    # 4. Criar tabela outbound_emails
    op.create_table(
        'outbound_emails',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('recipient', sa.String(length=255), nullable=False),
        sa.Column('subject', sa.String(length=255), nullable=False),
        sa.Column('template_name', sa.String(length=100), nullable=False),
        sa.Column('provider', sa.String(length=50), nullable=False, server_default='resend'),
        sa.Column('provider_message_id', sa.String(length=255), nullable=True),
        sa.Column('status', sa.String(length=50), nullable=False, server_default='pending'),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('sent_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_outbound_emails_recipient', 'outbound_emails', ['recipient'], unique=False)
    op.create_index('ix_outbound_emails_status', 'outbound_emails', ['status'], unique=False)


def downgrade() -> None:
    op.drop_table('outbound_emails')
    op.drop_table('account_activation_tokens')
    op.drop_table('subscriptions')
    op.drop_column('tenants', 'lifecycle_stage')
