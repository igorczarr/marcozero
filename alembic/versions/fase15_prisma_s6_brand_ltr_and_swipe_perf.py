"""Fase 15 (S6): swipe_performance, hook_features em content_assets e studio_plan_items

Revision ID: fase15_prisma_s6_brand_ltr_and_swipe_perf
Revises: fase14_prisma_s5_international_and_seasonality
Create Date: 2026-11-28 00:18:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector


revision: str = "fase15_prisma_s6_brand_ltr_and_swipe_perf"
down_revision: Union[str, Sequence[str], None] = "fase14_prisma_s5_international_and_seasonality"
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

    if "swipe_performance" not in existing:
        op.create_table(
            "swipe_performance",
            sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
            sa.Column("library_item_id", sa.Integer(), sa.ForeignKey("library_items.id", ondelete="CASCADE"), nullable=False, index=True),
            sa.Column("niche", sa.String(120), nullable=False, server_default="geral", index=True),
            sa.Column("awareness", sa.String(40), nullable=False, server_default="problem_aware", index=True),
            sa.Column("persona_cluster", sa.String(120), nullable=True),
            sa.Column("uses_count", sa.Integer(), nullable=False, server_default="1"),
            sa.Column("avg_engagement_rate", sa.Float(), nullable=False, server_default="0.0"),
            sa.Column("lift_score", sa.Float(), nullable=False, server_default="0.0"),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
            sa.UniqueConstraint("library_item_id", "niche", "awareness", name="uq_swipe_perf_item_niche_aw"),
        )

    _add_col_if_missing(insp, "content_assets", sa.Column("hook_features", sa.JSON(), nullable=True))
    _add_col_if_missing(insp, "studio_plan_items", sa.Column("hook_features", sa.JSON(), nullable=True))


def downgrade() -> None:
    pass
