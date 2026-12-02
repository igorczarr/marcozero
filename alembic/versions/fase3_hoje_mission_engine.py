"""Fase 3: Hoje v2, Motor de Missoes, Assets e SupportRequests

Revision ID: fase3_hoje_mission_engine
Revises: fase2_progressive_onboarding
Create Date: 2026-10-13 21:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fase3_hoje_mission_engine'
down_revision: Union[str, Sequence[str], None] = 'fase2_progressive_onboarding'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Colunas adicionais em mission_templates
    op.add_column(
        'mission_templates',
        sa.Column('prerequisites', sa.JSON(), nullable=False, server_default='[]')
    )
    op.add_column(
        'mission_templates',
        sa.Column('evidence_type', sa.String(length=40), nullable=False, server_default='text')
    )
    op.add_column(
        'mission_templates',
        sa.Column('result_window_days', sa.Integer(), nullable=False, server_default='7')
    )
    op.add_column(
        'mission_templates',
        sa.Column('recommendation_ref', sa.String(length=100), nullable=True)
    )

    # 2. Colunas adicionais em client_missions
    op.add_column(
        'client_missions',
        sa.Column('evidence_type', sa.String(length=40), nullable=True)
    )
    op.add_column(
        'client_missions',
        sa.Column('evidence_data', sa.JSON(), nullable=False, server_default='{}')
    )
    op.add_column(
        'client_missions',
        sa.Column('checklist_state', sa.JSON(), nullable=False, server_default='[]')
    )

    # 3. Coluna activated_at em tenants
    op.add_column(
        'tenants',
        sa.Column('activated_at', sa.DateTime(timezone=True), nullable=True)
    )

    # 4. Tabela assets (entregas e ativos concretos das missões)
    op.create_table(
        'assets',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('mission_id', sa.Integer(), nullable=True),
        sa.Column('asset_type', sa.String(length=50), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('metadata_json', sa.JSON(), nullable=False, server_default='{}'),
        sa.Column('version', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['mission_id'], ['client_missions.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_assets_tenant_id', 'assets', ['tenant_id'], unique=False)
    op.create_index('ix_assets_mission_id', 'assets', ['mission_id'], unique=False)
    op.create_index('ix_assets_asset_type', 'assets', ['asset_type'], unique=False)

    # 5. Tabela support_requests (tickets contextuais nascidos da missão)
    op.create_table(
        'support_requests',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('mission_id', sa.Integer(), nullable=True),
        sa.Column('category', sa.String(length=50), nullable=False, server_default='mission_help'),
        sa.Column('status', sa.String(length=30), nullable=False, server_default='open'),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('context_snapshot', sa.JSON(), nullable=False, server_default='{}'),
        sa.Column('resolution_note', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('resolved_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['mission_id'], ['client_missions.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_support_requests_tenant_id', 'support_requests', ['tenant_id'], unique=False)
    op.create_index('ix_support_requests_status', 'support_requests', ['status'], unique=False)
    op.create_index('ix_support_requests_mission_id', 'support_requests', ['mission_id'], unique=False)


def downgrade() -> None:
    op.drop_table('support_requests')
    op.drop_table('assets')
    op.drop_column('tenants', 'activated_at')
    op.drop_column('client_missions', 'checklist_state')
    op.drop_column('client_missions', 'evidence_data')
    op.drop_column('client_missions', 'evidence_type')
    op.drop_column('mission_templates', 'recommendation_ref')
    op.drop_column('mission_templates', 'result_window_days')
    op.drop_column('mission_templates', 'evidence_type')
    op.drop_column('mission_templates', 'prerequisites')
