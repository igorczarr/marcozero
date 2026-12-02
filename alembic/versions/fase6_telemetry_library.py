"""Fase 6: Telemetria e Medicao Honesta, Biblioteca de Recursos e Comunicacao Contextual

Revision ID: fase6_telemetry_library
Revises: fase5_strategic_map
Create Date: 2026-10-14 00:30:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector


# revision identifiers, used by Alembic.
revision: str = 'fase6_telemetry_library'
down_revision: Union[str, Sequence[str], None] = 'fase5_strategic_map'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    insp = Inspector.from_engine(conn)
    existing_tables = insp.get_table_names()

    # 1. Tabela linkpage_events (Criar se nao existir, ou adicionar colunas se ja existir)
    if 'linkpage_events' not in existing_tables:
        op.create_table(
            'linkpage_events',
            sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
            sa.Column('tenant_id', sa.Integer(), nullable=False),
            sa.Column('event_type', sa.String(length=50), nullable=False),
            sa.Column('user_agent', sa.String(length=500), nullable=True),
            sa.Column('ip_hash', sa.String(length=64), nullable=True),
            sa.Column('session_id', sa.String(length=64), nullable=True),
            sa.Column('is_bot', sa.Boolean(), nullable=False, server_default='false'),
            sa.Column('is_test', sa.Boolean(), nullable=False, server_default='false'),
            sa.Column('metadata_json', sa.JSON(), nullable=False, server_default='{}'),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index('ix_linkpage_events_tenant_id', 'linkpage_events', ['tenant_id'])
        op.create_index('ix_linkpage_events_event_type', 'linkpage_events', ['event_type'])
    else:
        dm_cols = [c['name'] for c in insp.get_columns('linkpage_events')]
        if 'is_bot' not in dm_cols:
            op.add_column('linkpage_events', sa.Column('is_bot', sa.Boolean(), nullable=False, server_default='false'))
        if 'is_test' not in dm_cols:
            op.add_column('linkpage_events', sa.Column('is_test', sa.Boolean(), nullable=False, server_default='false'))
        if 'session_id' not in dm_cols:
            op.add_column('linkpage_events', sa.Column('session_id', sa.String(length=64), nullable=True))
        if 'metadata_json' not in dm_cols:
            op.add_column('linkpage_events', sa.Column('metadata_json', sa.JSON(), nullable=False, server_default='{}'))

    # 2. Comunicacao Contextual em direct_messages
    dm_cols = [c['name'] for c in insp.get_columns('direct_messages')] if 'direct_messages' in existing_tables else []
    if 'sender_type' not in dm_cols:
        op.add_column('direct_messages', sa.Column('sender_type', sa.String(length=20), nullable=False, server_default='client'))
    if 'context_meta' not in dm_cols:
        op.add_column('direct_messages', sa.Column('context_meta', sa.JSON(), nullable=False, server_default='{}'))

    # 3. Tabela hypotheses (Ciclo de melhoria continua: Hipotese -> Janela -> Medicao -> Decisao)
    if 'hypotheses' not in existing_tables:
        op.create_table(
            'hypotheses',
            sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
            sa.Column('tenant_id', sa.Integer(), nullable=False),
            sa.Column('mission_id', sa.Integer(), nullable=True),
            sa.Column('title', sa.String(length=255), nullable=False),
            sa.Column('status', sa.String(length=30), nullable=False, server_default='observing'),
            sa.Column('baseline_metrics', sa.JSON(), nullable=False, server_default='{}'),
            sa.Column('applied_change', sa.Text(), nullable=False),
            sa.Column('observation_window_days', sa.Integer(), nullable=False, server_default='7'),
            sa.Column('started_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.Column('ends_at', sa.DateTime(timezone=True), nullable=True),
            sa.Column('client_reading', sa.Text(), nullable=True),
            sa.Column('decision', sa.String(length=50), nullable=True),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
            sa.ForeignKeyConstraint(['mission_id'], ['client_missions.id'], ondelete='SET NULL'),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index('ix_hypotheses_tenant_id', 'hypotheses', ['tenant_id'])
        op.create_index('ix_hypotheses_status', 'hypotheses', ['status'])

    # 4. Tabela self_reported_metrics (Contatos e vendas informados honestamente pelo cliente)
    if 'self_reported_metrics' not in existing_tables:
        op.create_table(
            'self_reported_metrics',
            sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
            sa.Column('tenant_id', sa.Integer(), nullable=False),
            sa.Column('metric_type', sa.String(length=50), nullable=False, server_default='lead'),
            sa.Column('quantity', sa.Integer(), nullable=False, server_default='1'),
            sa.Column('revenue', sa.Float(), nullable=False, server_default='0.0'),
            sa.Column('notes', sa.Text(), nullable=True),
            sa.Column('channel', sa.String(length=50), nullable=False, server_default='whatsapp'),
            sa.Column('reported_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
            sa.PrimaryKeyConstraint('id')
        )
        op.create_index('ix_self_reported_metrics_tenant_id', 'self_reported_metrics', ['tenant_id'])

    # 5. Tabela practical_resources (Biblioteca de Recursos: Swipe Files, Modelos e Scripts)
    if 'practical_resources' not in existing_tables:
        op.create_table(
            'practical_resources',
            sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
            sa.Column('code', sa.String(length=100), nullable=False),
            sa.Column('title', sa.String(length=255), nullable=False),
            sa.Column('pillar', sa.String(length=50), nullable=False),
            sa.Column('resource_type', sa.String(length=50), nullable=False),
            sa.Column('summary', sa.Text(), nullable=False),
            sa.Column('content', sa.Text(), nullable=False),
            sa.Column('recommended_mission_code', sa.String(length=80), nullable=True),
            sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
            sa.PrimaryKeyConstraint('id'),
            sa.UniqueConstraint('code', name='uq_practical_resources_code')
        )
        op.create_index('ix_practical_resources_pillar', 'practical_resources', ['pillar'])


def downgrade() -> None:
    op.drop_table('practical_resources')
    op.drop_table('self_reported_metrics')
    op.drop_table('hypotheses')
    op.drop_column('direct_messages', 'context_meta')
    op.drop_column('direct_messages', 'sender_type')
    op.drop_table('linkpage_events')
