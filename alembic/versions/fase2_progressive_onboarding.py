"""Fase 2: Progressive Onboarding, Draft Autosave, Brand Assets

Revision ID: fase2_progressive_onboarding
Revises: fase1_subscription_activation
Create Date: 2026-10-13 20:30:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'fase2_progressive_onboarding'
down_revision: Union[str, Sequence[str], None] = 'fase1_subscription_activation'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Adicionar colunas de autosave e versionamento em client_briefings
    op.add_column(
        'client_briefings',
        sa.Column('status', sa.String(length=50), nullable=False, server_default='draft')
    )
    op.add_column(
        'client_briefings',
        sa.Column('version', sa.Integer(), nullable=False, server_default='1')
    )
    op.add_column(
        'client_briefings',
        sa.Column('completeness', sa.Float(), nullable=False, server_default='0.0')
    )
    op.add_column(
        'client_briefings',
        sa.Column('current_step', sa.Integer(), nullable=False, server_default='1')
    )
    op.add_column(
        'client_briefings',
        sa.Column('answers', sa.JSON(), nullable=False, server_default='{}')
    )
    op.add_column(
        'client_briefings',
        sa.Column('missing_fields', sa.JSON(), nullable=False, server_default='[]')
    )

    # 2. Criar tabela brand_assets
    op.create_table(
        'brand_assets',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('asset_type', sa.String(length=50), nullable=False),
        sa.Column('original_filename', sa.String(length=255), nullable=False),
        sa.Column('storage_path', sa.String(length=500), nullable=False),
        sa.Column('mime_type', sa.String(length=100), nullable=False),
        sa.Column('file_size_bytes', sa.Integer(), nullable=False),
        sa.Column('rights_authorized', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('version', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_brand_assets_tenant_id', 'brand_assets', ['tenant_id'], unique=False)
    op.create_index('ix_brand_assets_asset_type', 'brand_assets', ['asset_type'], unique=False)


def downgrade() -> None:
    op.drop_table('brand_assets')
    op.drop_column('client_briefings', 'missing_fields')
    op.drop_column('client_briefings', 'answers')
    op.drop_column('client_briefings', 'current_step')
    op.drop_column('client_briefings', 'completeness')
    op.drop_column('client_briefings', 'version')
    op.drop_column('client_briefings', 'status')
