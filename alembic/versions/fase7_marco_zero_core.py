"""Fase 7: Marco Zero Core - Biblioteca Permanente, Radar de Mercado, Estudio de Conteudo e Integracoes

Revision ID: fase7_marco_zero_core
Revises: fase6_telemetry_library
Create Date: 2026-10-20 17:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector


# revision identifiers, used by Alembic.
revision: str = 'fase7_marco_zero_core'
down_revision: Union[str, Sequence[str], None] = 'fase6_telemetry_library'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    insp = Inspector.from_engine(conn)
    existing_tables = insp.get_table_names()

    # 1. Tabela library_items (Cartas, Swipe File, Templates e Estudos)
    if 'library_items' not in existing_tables:
        op.create_table(
            'library_items',
            sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
            sa.Column('tenant_id', sa.Integer(), nullable=True),
            sa.Column('item_type', sa.String(length=50), nullable=False, server_default='swipe'),
            sa.Column('title', sa.String(length=255), nullable=False),
            sa.Column('description', sa.Text(), nullable=True),
            sa.Column('body_text', sa.Text(), nullable=False),
            sa.Column('category', sa.String(length=100), nullable=False, server_default='Geral'),
            sa.Column('tags', sa.JSON(), nullable=False, server_default='[]'),
            sa.Column('original_author', sa.String(length=200), nullable=True),
            sa.Column('source_url', sa.String(length=500), nullable=True),
            sa.Column('rights_status', sa.String(length=50), nullable=False, server_default='curated_internal'),
            sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index('ix_library_items_tenant_id', 'library_items', ['tenant_id'])
        op.create_index('ix_library_items_category', 'library_items', ['category'])
        op.create_index('ix_library_items_item_type', 'library_items', ['item_type'])

    # 2. Tabela library_assets (Arquivos originais, hashes sha256 e proveniencia)
    if 'library_assets' not in existing_tables:
        op.create_table(
            'library_assets',
            sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
            sa.Column('library_item_id', sa.Integer(), nullable=False),
            sa.Column('original_filename', sa.String(length=255), nullable=False),
            sa.Column('file_path', sa.String(length=500), nullable=False),
            sa.Column('mime_type', sa.String(length=100), nullable=False, server_default='text/plain'),
            sa.Column('byte_size', sa.Integer(), nullable=False, server_default='0'),
            sa.Column('sha256', sa.String(length=64), nullable=False),
            sa.Column('extraction_status', sa.String(length=30), nullable=False, server_default='extracted'),
            sa.Column('extracted_text', sa.Text(), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.ForeignKeyConstraint(['library_item_id'], ['library_items.id'], ondelete='CASCADE'),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index('ix_library_assets_library_item_id', 'library_assets', ['library_item_id'])
        op.create_index('ix_library_assets_sha256', 'library_assets', ['sha256'])

    # 3. Tabela library_usage_records (Rastreabilidade de reuso em pecas, tarefas e experimentos)
    if 'library_usage_records' not in existing_tables:
        op.create_table(
            'library_usage_records',
            sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
            sa.Column('tenant_id', sa.Integer(), nullable=False),
            sa.Column('library_item_id', sa.Integer(), nullable=False),
            sa.Column('used_in_type', sa.String(length=50), nullable=False),
            sa.Column('used_in_id', sa.Integer(), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
            sa.ForeignKeyConstraint(['library_item_id'], ['library_items.id'], ondelete='CASCADE'),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index('ix_library_usage_records_tenant_id', 'library_usage_records', ['tenant_id'])
        op.create_index('ix_library_usage_records_library_item_id', 'library_usage_records', ['library_item_id'])

    # 4. Tabela opportunities (Radar de Mercado e Inteligencia Competitiva)
    if 'opportunities' not in existing_tables:
        op.create_table(
            'opportunities',
            sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
            sa.Column('tenant_id', sa.Integer(), nullable=False),
            sa.Column('title', sa.String(length=255), nullable=False),
            sa.Column('summary', sa.Text(), nullable=False),
            sa.Column('opportunity_type', sa.String(length=50), nullable=False, server_default='trend'),
            sa.Column('evidence_sources', sa.JSON(), nullable=False, server_default='[]'),
            sa.Column('confidence_level', sa.String(length=20), nullable=False, server_default='medium'),
            sa.Column('relevance_score', sa.Float(), nullable=False, server_default='50.0'),
            sa.Column('scoring_version', sa.String(length=20), nullable=False, server_default='radar-v1'),
            sa.Column('recommended_action', sa.JSON(), nullable=False, server_default='{}'),
            sa.Column('suggested_formats', sa.JSON(), nullable=False, server_default='[]'),
            sa.Column('estimated_effort_minutes', sa.Integer(), nullable=False, server_default='30'),
            sa.Column('hypothesis', sa.Text(), nullable=True),
            sa.Column('primary_metric', sa.String(length=50), nullable=False, server_default='cta_click_rate'),
            sa.Column('status', sa.String(length=30), nullable=False, server_default='new'),
            sa.Column('feedback_reason', sa.Text(), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index('ix_opportunities_tenant_id', 'opportunities', ['tenant_id'])
        op.create_index('ix_opportunities_status', 'opportunities', ['status'])

    # 5. Tabela content_assets (Estudio de Conteudo)
    if 'content_assets' not in existing_tables:
        op.create_table(
            'content_assets',
            sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
            sa.Column('tenant_id', sa.Integer(), nullable=False),
            sa.Column('title', sa.String(length=255), nullable=False),
            sa.Column('channel', sa.String(length=50), nullable=False, server_default='instagram'),
            sa.Column('format', sa.String(length=50), nullable=False, server_default='carrossel'),
            sa.Column('status', sa.String(length=30), nullable=False, server_default='draft'),
            sa.Column('concept', sa.Text(), nullable=True),
            sa.Column('angle', sa.Text(), nullable=True),
            sa.Column('hook', sa.Text(), nullable=True),
            sa.Column('body', sa.Text(), nullable=True),
            sa.Column('cta', sa.Text(), nullable=True),
            sa.Column('visual_direction', sa.Text(), nullable=True),
            sa.Column('hypothesis', sa.Text(), nullable=True),
            sa.Column('sources_cited', sa.JSON(), nullable=False, server_default='[]'),
            sa.Column('linked_library_item_id', sa.Integer(), nullable=True),
            sa.Column('linked_opportunity_id', sa.Integer(), nullable=True),
            sa.Column('scheduled_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('published_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('published_url', sa.String(length=500), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
            sa.ForeignKeyConstraint(['linked_library_item_id'], ['library_items.id'], ondelete='SET NULL'),
            sa.ForeignKeyConstraint(['linked_opportunity_id'], ['opportunities.id'], ondelete='SET NULL'),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index('ix_content_assets_tenant_id', 'content_assets', ['tenant_id'])
        op.create_index('ix_content_assets_status', 'content_assets', ['status'])

    # 6. Tabela integrations_status (Painel e Auditoria de Integracoes)
    if 'integrations_status' not in existing_tables:
        op.create_table(
            'integrations_status',
            sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
            sa.Column('tenant_id', sa.Integer(), nullable=False),
            sa.Column('provider', sa.String(length=50), nullable=False),
            sa.Column('is_connected', sa.Boolean(), nullable=False, server_default='false'),
            sa.Column('status', sa.String(length=30), nullable=False, server_default='disconnected'),
            sa.Column('scopes', sa.JSON(), nullable=False, server_default='[]'),
            sa.Column('account_identifier', sa.String(length=255), nullable=True),
            sa.Column('encrypted_credentials', sa.Text(), nullable=True),
            sa.Column('last_sync_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('last_error', sa.Text(), nullable=True),
            sa.Column('metadata_json', sa.JSON(), nullable=False, server_default='{}'),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
            sa.PrimaryKeyConstraint('id'),
            sa.UniqueConstraint('tenant_id', 'provider', name='uq_tenant_provider_integration')
        )
        op.create_index('ix_integrations_status_tenant_id', 'integrations_status', ['tenant_id'])

    # 7. Atualizacoes em client_missions (Colunas para semantica rica de tarefas)
    cm_cols = [c['name'] for c in insp.get_columns('client_missions')] if 'client_missions' in existing_tables else []
    if 'priority' not in cm_cols:
        op.add_column('client_missions', sa.Column('priority', sa.String(length=20), nullable=False, server_default='normal'))
    if 'why_it_matters' not in cm_cols:
        op.add_column('client_missions', sa.Column('why_it_matters', sa.Text(), nullable=True))
    if 'opportunity_id' not in cm_cols:
        op.add_column('client_missions', sa.Column('opportunity_id', sa.Integer(), nullable=True))
        op.create_foreign_key('fk_client_missions_opportunity', 'client_missions', 'opportunities', ['opportunity_id'], ['id'], ondelete='SET NULL')


def downgrade() -> None:
    pass
