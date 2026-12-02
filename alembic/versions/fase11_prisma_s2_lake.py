"""Fase 11 (S2): Colunas aditivas do Data Lake Medalhao (lake_path, lang, licence_basis, lake_ref)

Revision ID: fase11_prisma_s2_lake
Revises: fase10_prisma_v3_claims
Create Date: 2026-11-27 14:52:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector


revision: str = "fase11_prisma_s2_lake"
down_revision: Union[str, Sequence[str], None] = "fase10_prisma_v3_claims"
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
    _add_col_if_missing(insp, "persona_studies", sa.Column("lake_path", sa.String(500), nullable=True))
    _add_col_if_missing(insp, "prisma_evidence", sa.Column("lang", sa.String(12), nullable=True, server_default="pt"))
    _add_col_if_missing(insp, "prisma_evidence", sa.Column("licence_basis", sa.String(60), nullable=True))
    _add_col_if_missing(insp, "prisma_evidence", sa.Column("lake_ref", sa.String(500), nullable=True))


def downgrade() -> None:
    pass
