"""Fase 12 (S3): Tabelas swipe_profiles e prisma_annotations + colunas emotion_json e claim_ids em prisma_evidence

Revision ID: fase12_prisma_s3_persona_ml
Revises: fase11_prisma_s2_lake
Create Date: 2026-11-27 15:40:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector


revision: str = "fase12_prisma_s3_persona_ml"
down_revision: Union[str, Sequence[str], None] = "fase11_prisma_s2_lake"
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
    existing_tables = set(insp.get_table_names())

    if "swipe_profiles" not in existing_tables:
        op.create_table(
            "swipe_profiles",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("library_item_id", sa.Integer(), sa.ForeignKey("library_items.id", ondelete="CASCADE"), nullable=True, index=True),
            sa.Column("source_key", sa.String(255), nullable=False, unique=True, index=True),
            sa.Column("title", sa.String(300), nullable=False),
            sa.Column("category", sa.String(120), nullable=True),
            sa.Column("awareness_target", sa.String(40), nullable=False, server_default="problem_aware", index=True),
            sa.Column("sophistication_stage", sa.Integer(), nullable=False, server_default="3"),
            sa.Column("emotion_primary", sa.String(50), nullable=False, server_default="esperanca", index=True),
            sa.Column("mechanism", sa.String(60), nullable=False, server_default="contraste", index=True),
            sa.Column("hook_type", sa.String(80), nullable=False, server_default="historia_contraste"),
            sa.Column("length_bucket", sa.String(30), nullable=False, server_default="long_form"),
            sa.Column("proof_type", sa.String(60), nullable=False, server_default="demonstracao_logica"),
            sa.Column("cta_type", sa.String(60), nullable=False, server_default="oferta_ancorada"),
            sa.Column("niche_affinity", sa.JSON(), nullable=False),
            sa.Column("embedding_ref", sa.String(255), nullable=True),
            sa.Column("review_status", sa.String(30), nullable=False, server_default="auto_profiled", index=True),
            sa.Column("reviewed_by", sa.String(120), nullable=True),
            sa.Column("metadata_json", sa.JSON(), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        )

    if "prisma_annotations" not in existing_tables:
        op.create_table(
            "prisma_annotations",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("study_id", sa.Integer(), sa.ForeignKey("persona_studies.id", ondelete="CASCADE"), nullable=True, index=True),
            sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=True, index=True),
            sa.Column("evidence_id", sa.Integer(), sa.ForeignKey("prisma_evidence.id", ondelete="SET NULL"), nullable=True, index=True),
            sa.Column("text_excerpt", sa.Text(), nullable=False),
            sa.Column("platform", sa.String(50), nullable=True),
            sa.Column("llm_labels", sa.JSON(), nullable=False),
            sa.Column("human_labels", sa.JSON(), nullable=True),
            sa.Column("status", sa.String(30), nullable=False, server_default="pending", index=True),
            sa.Column("reviewer_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
            sa.Column("review_notes", sa.Text(), nullable=True),
            sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )

    _add_col_if_missing(insp, "prisma_evidence", sa.Column("emotion_json", sa.JSON(), nullable=True))
    _add_col_if_missing(insp, "prisma_evidence", sa.Column("claim_ids", sa.JSON(), nullable=True))


def downgrade() -> None:
    pass
