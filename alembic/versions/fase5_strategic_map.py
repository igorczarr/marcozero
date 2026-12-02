"""Fase 5: Mapa Estrategico, 5 Pilares, Drip-Feed e Fontes Observadas

Revision ID: fase5_strategic_map
Revises: fase4_page_publication_cycle
Create Date: 2026-10-13 23:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fase5_strategic_map'
down_revision: Union[str, Sequence[str], None] = 'fase4_page_publication_cycle'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Coluna map_status no tenant
    op.add_column(
        'tenants',
        sa.Column('map_status', sa.String(length=30), nullable=False, server_default='ready')
    )

    # 2. Tabela strategic_maps (Os 5 volumes/pilares estrategicos)
    op.create_table(
        'strategic_maps',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('version', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('status', sa.String(length=30), nullable=False, server_default='ready'),
        sa.Column('summary', sa.Text(), nullable=True),
        sa.Column('pillars_data', sa.JSON(), nullable=False),
        sa.Column('sources_meta', sa.JSON(), nullable=True),
        sa.Column('reviewed_pillars', sa.JSON(), nullable=False),
        sa.Column('pdf_path', sa.String(length=500), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_strategic_maps_tenant_id', 'strategic_maps', ['tenant_id'])
    op.create_index('ix_strategic_maps_status', 'strategic_maps', ['status'])


def downgrade() -> None:
    op.drop_index('ix_strategic_maps_status', table_name='strategic_maps')
    op.drop_index('ix_strategic_maps_tenant_id', table_name='strategic_maps')
    op.drop_table('strategic_maps')
    op.drop_column('tenants', 'map_status')
