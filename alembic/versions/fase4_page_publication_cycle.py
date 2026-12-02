"""Fase 4: Pagina Autoral, Ciclo de Publicacao, Motor de QA e Revisoes

Revision ID: fase4_page_publication_cycle
Revises: fase3_hoje_mission_engine
Create Date: 2026-10-13 22:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fase4_page_publication_cycle'
down_revision: Union[str, Sequence[str], None] = 'fase3_hoje_mission_engine'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Colunas de status de pagina no tenant
    op.add_column(
        'tenants',
        sa.Column('page_status', sa.String(length=30), nullable=False, server_default='draft')
    )
    op.add_column(
        'tenants',
        sa.Column('published_page_slug', sa.String(length=100), nullable=True)
    )

    # 2. Tabela page_versions (historico e ciclo de rascunhos vs publicacoes)
    op.create_table(
        'page_versions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('version_number', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('status', sa.String(length=30), nullable=False, server_default='draft'),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('slug', sa.String(length=100), nullable=False),
        sa.Column('model_template', sa.String(length=50), nullable=False, server_default='classic'),
        sa.Column('data', sa.JSON(), nullable=False, server_default='{}'),
        sa.Column('qa_results', sa.JSON(), nullable=False, server_default='{}'),
        sa.Column('revision_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('published_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('published_by', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['published_by'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_page_versions_tenant_id', 'page_versions', ['tenant_id'], unique=False)
    op.create_index('ix_page_versions_slug', 'page_versions', ['slug'], unique=False)
    op.create_index('ix_page_versions_status', 'page_versions', ['status'], unique=False)

    # 3. Tabela page_revisions (politica de revisões do plano - D5)
    op.create_table(
        'page_revisions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('tenant_id', sa.Integer(), nullable=False),
        sa.Column('page_version_id', sa.Integer(), nullable=False),
        sa.Column('revision_number', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('reason', sa.String(length=255), nullable=False),
        sa.Column('changes_requested', sa.Text(), nullable=False),
        sa.Column('resolution_note', sa.Text(), nullable=True),
        sa.Column('status', sa.String(length=30), nullable=False, server_default='pending'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('resolved_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['page_version_id'], ['page_versions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_page_revisions_tenant_id', 'page_revisions', ['tenant_id'], unique=False)
    op.create_index('ix_page_revisions_page_version_id', 'page_revisions', ['page_version_id'], unique=False)
    op.create_index('ix_page_revisions_status', 'page_revisions', ['status'], unique=False)


def downgrade() -> None:
    op.drop_table('page_revisions')
    op.drop_table('page_versions')
    op.drop_column('tenants', 'published_page_slug')
    op.drop_column('tenants', 'page_status')
