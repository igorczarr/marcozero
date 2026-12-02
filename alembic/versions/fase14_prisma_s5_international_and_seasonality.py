"""Fase 14 (S5): Arbitragem Internacional (origin_market, diffusion_lag_months, international_benchmarks) e Sazonalidade Preditiva (seasonality_curve)

Revision ID: fase14_prisma_s5_international_and_seasonality
Revises: fase13_prisma_s4_market_and_taxonomy
Create Date: 2026-11-27 23:35:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector


revision: str = "fase14_prisma_s5_international_and_seasonality"
down_revision: Union[str, Sequence[str], None] = "fase13_prisma_s4_market_and_taxonomy"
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

    _add_col_if_missing(insp, "opportunities", sa.Column("origin_market", sa.String(40), nullable=True))
    _add_col_if_missing(insp, "opportunities", sa.Column("diffusion_lag_months", sa.Integer(), nullable=True))
    _add_col_if_missing(insp, "prisma_subniche_dossiers", sa.Column("international_benchmarks", sa.JSON(), nullable=True))
    _add_col_if_missing(insp, "prisma_subniche_dossiers", sa.Column("seasonality_curve", sa.JSON(), nullable=True))


def downgrade() -> None:
    pass
