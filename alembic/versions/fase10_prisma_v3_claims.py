"""Fase 10 (S1): Claim Ledger, Propostas Meu Negocio, Feedback de Telemetria e Registro de Modelos

Revision ID: fase10_prisma_v3_claims
Revises: fase9_prisma_s0_collector_runs
Create Date: 2026-11-27 00:18:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector


revision: str = "fase10_prisma_v3_claims"
down_revision: Union[str, Sequence[str], None] = "fase9_prisma_s0_collector_runs"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _add_col_if_missing(insp: Inspector, table: str, column: sa.Column) -> None:
    if table not in insp.get_table_names():
        return
    cols = {c["name"] for c in insp.get_columns(table)}
    if column.name not in cols:
        op.add_column(table, column)


def upgrade() -> None:
    conn = op.get_bind()
    insp = Inspector.from_engine(conn)
    existing = set(insp.get_table_names())

    if "prisma_claims" not in existing:
        op.create_table(
            "prisma_claims",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("study_id", sa.Integer(), sa.ForeignKey("persona_studies.id", ondelete="CASCADE"), nullable=False),
            sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
            sa.Column("code", sa.String(16), nullable=False),
            sa.Column("kind", sa.String(40), nullable=False),
            sa.Column("pillar", sa.String(30), nullable=False, server_default="persona"),
            sa.Column("text", sa.Text(), nullable=False),
            sa.Column("client_belief_text", sa.Text(), nullable=True),
            sa.Column("verdict", sa.String(30), nullable=True),
            sa.Column("prior_confidence", sa.Float(), nullable=False, server_default="0.5"),
            sa.Column("confidence", sa.Float(), nullable=False, server_default="0.5"),
            sa.Column("status", sa.String(20), nullable=False, server_default="hypothesis"),
            sa.Column("n_evidences", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("n_sources", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("recency_score", sa.Float(), nullable=False, server_default="1.0"),
            sa.Column("red_team_status", sa.String(30), nullable=False, server_default="pending"),
            sa.Column("metadata_json", sa.JSON(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_prisma_claims_study_id", "prisma_claims", ["study_id"])
        op.create_index("ix_prisma_claims_tenant_id", "prisma_claims", ["tenant_id"])
        op.create_index("ix_prisma_claims_status", "prisma_claims", ["status"])

    if "prisma_claim_evidence" not in existing:
        op.create_table(
            "prisma_claim_evidence",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("claim_id", sa.Integer(), sa.ForeignKey("prisma_claims.id", ondelete="CASCADE"), nullable=False),
            sa.Column("evidence_id", sa.Integer(), sa.ForeignKey("prisma_evidence.id", ondelete="CASCADE"), nullable=False),
            sa.Column("role", sa.String(20), nullable=False, server_default="support"),
            sa.Column("weight", sa.Float(), nullable=False, server_default="1.0"),
            sa.PrimaryKeyConstraint("id"),
            sa.UniqueConstraint("claim_id", "evidence_id", "role", name="uq_prisma_claim_evidence_role"),
        )
        op.create_index("ix_prisma_claim_evidence_claim_id", "prisma_claim_evidence", ["claim_id"])
        op.create_index("ix_prisma_claim_evidence_evidence_id", "prisma_claim_evidence", ["evidence_id"])

    if "prisma_claim_feedback" not in existing:
        op.create_table(
            "prisma_claim_feedback",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("claim_id", sa.Integer(), sa.ForeignKey("prisma_claims.id", ondelete="CASCADE"), nullable=False),
            sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
            sa.Column("content_asset_id", sa.Integer(), sa.ForeignKey("content_assets.id", ondelete="SET NULL"), nullable=True),
            sa.Column("plan_item_id", sa.Integer(), sa.ForeignKey("studio_plan_items.id", ondelete="SET NULL"), nullable=True),
            sa.Column("source", sa.String(40), nullable=False, server_default="studio_telemetry"),
            sa.Column("metric", sa.String(50), nullable=False),
            sa.Column("value", sa.Float(), nullable=False, server_default="0.0"),
            sa.Column("baseline_value", sa.Float(), nullable=False, server_default="0.0"),
            sa.Column("confidence_delta", sa.Float(), nullable=False, server_default="0.0"),
            sa.Column("observation_window", sa.String(30), nullable=True),
            sa.Column("dedupe_key", sa.String(140), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_prisma_claim_feedback_claim_id", "prisma_claim_feedback", ["claim_id"])
        op.create_index("ix_prisma_claim_feedback_tenant_id", "prisma_claim_feedback", ["tenant_id"])
        op.create_index("ix_prisma_claim_feedback_dedupe_key", "prisma_claim_feedback", ["dedupe_key"])

    if "prisma_suggestions" not in existing:
        op.create_table(
            "prisma_suggestions",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False),
            sa.Column("study_id", sa.Integer(), sa.ForeignKey("persona_studies.id", ondelete="CASCADE"), nullable=False),
            sa.Column("field", sa.String(60), nullable=False),
            sa.Column("field_label", sa.String(120), nullable=False),
            sa.Column("current_value", sa.Text(), nullable=True),
            sa.Column("proposed_value", sa.Text(), nullable=False),
            sa.Column("final_value", sa.Text(), nullable=True),
            sa.Column("rationale", sa.Text(), nullable=True),
            sa.Column("claim_ids", sa.JSON(), nullable=False),
            sa.Column("evidence_codes", sa.JSON(), nullable=False),
            sa.Column("confidence", sa.Float(), nullable=False, server_default="0.5"),
            sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
            sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_prisma_suggestions_tenant_id", "prisma_suggestions", ["tenant_id"])
        op.create_index("ix_prisma_suggestions_study_id", "prisma_suggestions", ["study_id"])
        op.create_index("ix_prisma_suggestions_status", "prisma_suggestions", ["status"])

    if "prisma_model_registry" not in existing:
        op.create_table(
            "prisma_model_registry",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("name", sa.String(80), nullable=False),
            sa.Column("version", sa.String(40), nullable=False),
            sa.Column("niche", sa.String(120), nullable=True),
            sa.Column("metrics_json", sa.JSON(), nullable=False),
            sa.Column("artifact_path", sa.String(500), nullable=True),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("trained_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_prisma_model_registry_name", "prisma_model_registry", ["name"])

    # Colunas aditivas em tabelas existentes
    _add_col_if_missing(insp, "persona_studies", sa.Column("schema_version", sa.Integer(), nullable=True, server_default="1"))
    _add_col_if_missing(insp, "persona_studies", sa.Column("depth_tier", sa.String(30), nullable=True))
    _add_col_if_missing(insp, "persona_studies", sa.Column("confidence_report", sa.JSON(), nullable=True))

    _add_col_if_missing(insp, "content_assets", sa.Column("claim_ids", sa.JSON(), nullable=True))
    _add_col_if_missing(insp, "content_assets", sa.Column("cep_code", sa.String(30), nullable=True))
    _add_col_if_missing(insp, "content_assets", sa.Column("swipe_item_id", sa.String(60), nullable=True))
    _add_col_if_missing(insp, "content_assets", sa.Column("hypothesis_id", sa.Integer(), nullable=True))

    _add_col_if_missing(insp, "studio_plan_items", sa.Column("claim_ids", sa.JSON(), nullable=True))
    _add_col_if_missing(insp, "studio_plan_items", sa.Column("cep_code", sa.String(30), nullable=True))
    _add_col_if_missing(insp, "studio_plan_items", sa.Column("hypothesis_id", sa.Integer(), nullable=True))

    _add_col_if_missing(insp, "library_usage_records", sa.Column("claim_ids", sa.JSON(), nullable=True))
    _add_col_if_missing(insp, "library_usage_records", sa.Column("cep_code", sa.String(30), nullable=True))


def downgrade() -> None:
    conn = op.get_bind()
    existing = set(Inspector.from_engine(conn).get_table_names())
    for tbl in (
        "prisma_model_registry",
        "prisma_suggestions",
        "prisma_claim_feedback",
        "prisma_claim_evidence",
        "prisma_claims",
    ):
        if tbl in existing:
            op.drop_table(tbl)
