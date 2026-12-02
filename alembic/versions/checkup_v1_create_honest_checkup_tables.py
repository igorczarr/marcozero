"""Checkup v1 honest architecture

Revision ID: checkup_v1
Revises: 100227e882b3
Create Date: 2026-10-13 18:55:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'checkup_v1'
down_revision: Union[str, Sequence[str], None] = '7be1b1c468cf'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 0. Renomear diagnostic_leads para diagnostic_leads_legacy se existir
    op.execute("ALTER TABLE IF EXISTS diagnostic_leads RENAME TO diagnostic_leads_legacy;")

    # 5.1 Conteúdo versionado
    op.create_table(
        'checkup_questionnaires',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('version', sa.Integer(), nullable=False),
        sa.Column('status', sa.Text(), server_default='draft', nullable=False),
        sa.Column('title', sa.Text(), nullable=False),
        sa.Column('engine_version', sa.Text(), server_default='1', nullable=False),
        sa.Column('published_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint("status IN ('draft', 'active', 'retired')", name='ck_checkup_questionnaires_status'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('version', name='uq_checkup_questionnaires_version')
    )
    op.create_index('uq_checkup_one_active', 'checkup_questionnaires', ['status'], unique=True, postgresql_where=sa.text("status = 'active'"))

    op.create_table(
        'checkup_dimensions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('questionnaire_id', sa.Integer(), nullable=False),
        sa.Column('code', sa.Text(), nullable=False),
        sa.Column('name', sa.Text(), nullable=False),
        sa.Column('weight', sa.Numeric(precision=5, scale=4), nullable=False),
        sa.Column('position', sa.SmallInteger(), nullable=False),
        sa.Column('mission_code', sa.Text(), nullable=True),
        sa.CheckConstraint('weight > 0 AND weight <= 1', name='ck_checkup_dimension_weight'),
        sa.ForeignKeyConstraint(['questionnaire_id'], ['checkup_questionnaires.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('questionnaire_id', 'code', name='uq_checkup_dim_questionnaire_code')
    )

    op.create_table(
        'checkup_questions',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('questionnaire_id', sa.Integer(), nullable=False),
        sa.Column('dimension_id', sa.Integer(), nullable=True),
        sa.Column('code', sa.Text(), nullable=False),
        sa.Column('kind', sa.Text(), nullable=False),
        sa.Column('prompt', sa.Text(), nullable=False),
        sa.Column('help_text', sa.Text(), nullable=True),
        sa.Column('position', sa.SmallInteger(), nullable=False),
        sa.Column('required', sa.Boolean(), server_default='true', nullable=False),
        sa.CheckConstraint("kind IN ('profile', 'scored')", name='ck_checkup_questions_kind'),
        sa.CheckConstraint("((kind = 'scored') = (dimension_id IS NOT NULL))", name='ck_checkup_questions_dimension_required'),
        sa.ForeignKeyConstraint(['dimension_id'], ['checkup_dimensions.id'], ),
        sa.ForeignKeyConstraint(['questionnaire_id'], ['checkup_questionnaires.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('questionnaire_id', 'code', name='uq_checkup_question_questionnaire_code')
    )

    op.create_table(
        'checkup_options',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('question_id', sa.Integer(), nullable=False),
        sa.Column('code', sa.Text(), nullable=False),
        sa.Column('label', sa.Text(), nullable=False),
        sa.Column('value', sa.SmallInteger(), nullable=True),
        sa.Column('is_unknown', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('tag', sa.Text(), nullable=True),
        sa.Column('position', sa.SmallInteger(), nullable=False),
        sa.CheckConstraint('value IS NULL OR (value BETWEEN 0 AND 3)', name='ck_checkup_option_value_range'),
        sa.ForeignKeyConstraint(['question_id'], ['checkup_questions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('question_id', 'code', name='uq_checkup_option_question_code')
    )

    op.create_table(
        'checkup_bands',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('questionnaire_id', sa.Integer(), nullable=False),
        sa.Column('code', sa.Text(), nullable=False),
        sa.Column('label', sa.Text(), nullable=False),
        sa.Column('min_score', sa.SmallInteger(), nullable=False),
        sa.Column('max_score', sa.SmallInteger(), nullable=False),
        sa.Column('summary', sa.Text(), nullable=False),
        sa.Column('cta_text', sa.Text(), nullable=False),
        sa.CheckConstraint('min_score <= max_score', name='ck_checkup_band_min_max'),
        sa.ForeignKeyConstraint(['questionnaire_id'], ['checkup_questionnaires.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('questionnaire_id', 'code', name='uq_checkup_band_questionnaire_code')
    )

    op.create_table(
        'checkup_findings',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('questionnaire_id', sa.Integer(), nullable=False),
        sa.Column('dimension_id', sa.Integer(), nullable=False),
        sa.Column('level', sa.Text(), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('first_step', sa.Text(), nullable=False),
        sa.CheckConstraint("level IN ('low', 'mid', 'high')", name='ck_checkup_finding_level'),
        sa.ForeignKeyConstraint(['dimension_id'], ['checkup_dimensions.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['questionnaire_id'], ['checkup_questionnaires.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('dimension_id', 'level', name='uq_checkup_finding_dimension_level')
    )

    # 5.2 Pessoas e consentimento
    op.create_table(
        'contacts',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('email', sa.Text(), nullable=False),
        sa.Column('whatsapp_e164', sa.Text(), nullable=True),
        sa.Column('instagram_handle', sa.Text(), nullable=True),
        sa.Column('name', sa.Text(), nullable=True),
        sa.Column('status', sa.Text(), server_default='active', nullable=False),
        sa.Column('email_verified_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('first_source', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint("status IN ('active', 'unsubscribed', 'erased')", name='ck_contacts_status'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('uq_contacts_email', 'contacts', [sa.text('lower(email)')], unique=True)

    # 5.3 Execução do check-up
    op.create_table(
        'checkup_sessions',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('public_token', sa.Text(), nullable=False),
        sa.Column('questionnaire_id', sa.Integer(), nullable=False),
        sa.Column('contact_id', sa.BigInteger(), nullable=True),
        sa.Column('status', sa.Text(), server_default='started', nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('last_activity_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('utm_source', sa.Text(), nullable=True),
        sa.Column('utm_medium', sa.Text(), nullable=True),
        sa.Column('utm_campaign', sa.Text(), nullable=True),
        sa.Column('utm_content', sa.Text(), nullable=True),
        sa.Column('utm_term', sa.Text(), nullable=True),
        sa.Column('referrer', sa.Text(), nullable=True),
        sa.Column('landing_path', sa.Text(), nullable=True),
        sa.Column('ip_hash', sa.Text(), nullable=True),
        sa.Column('ua_family', sa.Text(), nullable=True),
        sa.Column('device_class', sa.Text(), nullable=True),
        sa.CheckConstraint("status IN ('started', 'completed', 'abandoned')", name='ck_checkup_sessions_status'),
        sa.CheckConstraint("device_class IS NULL OR device_class IN ('mobile', 'desktop', 'tablet', 'unknown')", name='ck_checkup_sessions_device_class'),
        sa.ForeignKeyConstraint(['contact_id'], ['contacts.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['questionnaire_id'], ['checkup_questionnaires.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('public_token', name='uq_checkup_sessions_public_token')
    )
    op.create_index('ix_checkup_sessions_contact', 'checkup_sessions', ['contact_id'])
    op.create_index('ix_checkup_sessions_started', 'checkup_sessions', ['started_at'])

    op.create_table(
        'consent_logs',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('contact_id', sa.BigInteger(), nullable=True),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('purpose', sa.Text(), nullable=False),
        sa.Column('granted', sa.Boolean(), nullable=False),
        sa.Column('shown_text', sa.Text(), nullable=False),
        sa.Column('text_version', sa.Text(), nullable=False),
        sa.Column('policy_version', sa.Text(), nullable=False),
        sa.Column('ip_hash', sa.Text(), nullable=True),
        sa.Column('user_agent', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint("purpose IN ('report_delivery', 'marketing_email', 'marketing_whatsapp', 'product_contact')", name='ck_consent_logs_purpose'),
        sa.ForeignKeyConstraint(['contact_id'], ['contacts.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['session_id'], ['checkup_sessions.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_consent_contact_purpose', 'consent_logs', ['contact_id', 'purpose', 'created_at'])

    op.create_table(
        'checkup_answers',
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('question_id', sa.Integer(), nullable=False),
        sa.Column('option_id', sa.Integer(), nullable=False),
        sa.Column('answered_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('time_spent_ms', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['option_id'], ['checkup_options.id'], ),
        sa.ForeignKeyConstraint(['question_id'], ['checkup_questions.id'], ),
        sa.ForeignKeyConstraint(['session_id'], ['checkup_sessions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('session_id', 'question_id')
    )

    op.create_table(
        'checkup_results',
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('questionnaire_id', sa.Integer(), nullable=False),
        sa.Column('engine_version', sa.Text(), server_default='1', nullable=False),
        sa.Column('score_total', sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column('band_id', sa.Integer(), nullable=False),
        sa.Column('dimension_scores', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('strengths', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('top_gaps', postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column('unknown_count', sa.SmallInteger(), server_default='0', nullable=False),
        sa.Column('profile', postgresql.JSONB(astext_type=sa.Text()), server_default='{}', nullable=False),
        sa.Column('computed_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint('score_total BETWEEN 0 AND 100', name='ck_checkup_results_score_total'),
        sa.ForeignKeyConstraint(['band_id'], ['checkup_bands.id'], ),
        sa.ForeignKeyConstraint(['questionnaire_id'], ['checkup_questionnaires.id'], ),
        sa.ForeignKeyConstraint(['session_id'], ['checkup_sessions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('session_id')
    )
    op.create_index('ix_checkup_results_q_score', 'checkup_results', ['questionnaire_id', 'score_total'])

    op.create_table(
        'checkup_events',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('event_name', sa.Text(), nullable=False),
        sa.Column('params', postgresql.JSONB(astext_type=sa.Text()), server_default='{}', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['session_id'], ['checkup_sessions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_checkup_events_name', 'checkup_events', ['event_name', 'created_at'])
    op.create_index('ix_checkup_events_session', 'checkup_events', ['session_id', 'created_at'])

    op.create_table(
        'checkup_conversions',
        sa.Column('id', sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column('session_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('contact_id', sa.BigInteger(), nullable=True),
        sa.Column('subscription_id', sa.Integer(), nullable=True),
        sa.Column('method', sa.Text(), nullable=False),
        sa.Column('converted_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.CheckConstraint("method IN ('external_reference', 'email_match', 'manual')", name='ck_checkup_conversions_method'),
        sa.ForeignKeyConstraint(['contact_id'], ['contacts.id'], ),
        sa.ForeignKeyConstraint(['session_id'], ['checkup_sessions.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('session_id', 'subscription_id', name='uq_checkup_conversions_session_subscription')
    )


def downgrade() -> None:
    op.drop_table('checkup_conversions')
    op.drop_table('checkup_events')
    op.drop_table('checkup_results')
    op.drop_table('checkup_answers')
    op.drop_table('consent_logs')
    op.drop_table('checkup_sessions')
    op.drop_table('contacts')
    op.drop_table('checkup_findings')
    op.drop_table('checkup_bands')
    op.drop_table('checkup_options')
    op.drop_table('checkup_questions')
    op.drop_table('checkup_dimensions')
    op.drop_table('checkup_questionnaires')
    op.execute("ALTER TABLE IF EXISTS diagnostic_leads_legacy RENAME TO diagnostic_leads;")
