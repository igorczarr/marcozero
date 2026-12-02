"""Fase 13 (S4): Taxonomia Macro/Micro (prisma_taxonomy_nodes), Dossie Previo de Subnichos (prisma_subniche_dossiers) e colunas S4

Revision ID: fase13_prisma_s4_market_and_taxonomy
Revises: fase12_prisma_s3_persona_ml
Create Date: 2026-11-27 17:22:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector


revision: str = "fase13_prisma_s4_market_and_taxonomy"
down_revision: Union[str, Sequence[str], None] = "fase12_prisma_s3_persona_ml"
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

    if "prisma_taxonomy_nodes" not in existing_tables:
        op.create_table(
            "prisma_taxonomy_nodes",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("slug", sa.String(120), nullable=False, unique=True, index=True),
            sa.Column("level", sa.String(20), nullable=False, index=True),
            sa.Column("parent_slug", sa.String(120), nullable=True, index=True),
            sa.Column("name", sa.String(220), nullable=False),
            sa.Column("aliases", sa.JSON(), nullable=False),
            sa.Column("regulatory_body", sa.String(80), nullable=True),
            sa.Column("default_sales_cycle", sa.String(50), nullable=False, server_default="consultivo"),
            sa.Column("calendar_tag", sa.String(60), nullable=True),
            sa.Column("status", sa.String(30), nullable=False, server_default="canonical", index=True),
            sa.Column("studies_count", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("metadata_json", sa.JSON(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        )

    if "prisma_subniche_dossiers" not in existing_tables:
        op.create_table(
            "prisma_subniche_dossiers",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("subniche_slug", sa.String(120), nullable=False, unique=True, index=True),
            sa.Column("macro_slug", sa.String(120), nullable=False, index=True),
            sa.Column("subniche_name", sa.String(220), nullable=False),
            sa.Column("status", sa.String(30), nullable=False, server_default="seeded_prior", index=True),
            sa.Column("macro_context", sa.JSON(), nullable=False),
            sa.Column("red_ocean_promises", sa.JSON(), nullable=False),
            sa.Column("typical_price_bands", sa.JSON(), nullable=False),
            sa.Column("common_bonuses_guarantees", sa.JSON(), nullable=False),
            sa.Column("baseline_swot", sa.JSON(), nullable=False),
            sa.Column("baseline_errc", sa.JSON(), nullable=False),
            sa.Column("schwartz_sophistication_stage", sa.Integer(), nullable=False, server_default="3"),
            sa.Column("canonical_ceps", sa.JSON(), nullable=False),
            sa.Column("absa_pain_matrix", sa.JSON(), nullable=False),
            sa.Column("reference_competitors", sa.JSON(), nullable=False),
            sa.Column("studies_contributed_count", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("lake_gold_path", sa.String(500), nullable=True),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        )

    for tbl in ("tenants", "persona_studies"):
        _add_col_if_missing(insp, tbl, sa.Column("macro_niche_slug", sa.String(120), nullable=True))
        _add_col_if_missing(insp, tbl, sa.Column("subniche_slug", sa.String(120), nullable=True))
        _add_col_if_missing(insp, tbl, sa.Column("custom_niche_label", sa.String(220), nullable=True))

    _add_col_if_missing(insp, "opportunities", sa.Column("prisma_claim_id", sa.String(30), nullable=True))
    _add_col_if_missing(insp, "opportunities", sa.Column("gap_score", sa.Float(), nullable=True, server_default="0.0"))


def downgrade() -> None:
    pass
