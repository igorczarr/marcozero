"""Fase 16 — PRISMA v3 Sprint S7: Red Team, Anexo H, Curadoria Humana e Estudo Delta.

Revision ID: fase16_prisma_s7_validation
Revises: fase15_prisma_s6_brand_ltr_and_swipe_perf
Create Date: 2026-12-02 00:03:00
"""
from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "fase16_prisma_s7_validation"
down_revision = "fase15_prisma_s6_brand_ltr_and_swipe_perf"
branch_labels = None
depends_on = None


def _has_col(insp: sa.engine.reflection.Inspector, table: str, col: str) -> bool:
    if table not in insp.get_table_names():
        return True
    return any(c["name"] == col for c in insp.get_columns(table))


def upgrade() -> None:
    bind = op.get_bind()
    insp = inspect(bind)

    if not _has_col(insp, "persona_studies", "parent_study_id"):
        op.add_column("persona_studies", sa.Column("parent_study_id", sa.Integer(), nullable=True))
    if not _has_col(insp, "persona_studies", "human_review_status"):
        op.add_column(
            "persona_studies",
            sa.Column("human_review_status", sa.String(length=30), server_default="automated", nullable=True),
        )
    if not _has_col(insp, "persona_studies", "curated_by"):
        op.add_column("persona_studies", sa.Column("curated_by", sa.String(length=140), nullable=True))
    if not _has_col(insp, "persona_studies", "curated_at"):
        op.add_column("persona_studies", sa.Column("curated_at", sa.DateTime(timezone=True), nullable=True))

    if not _has_col(insp, "prisma_claims", "red_team_notes"):
        op.add_column("prisma_claims", sa.Column("red_team_notes", sa.Text(), nullable=True))
    if not _has_col(insp, "prisma_claims", "human_verdict"):
        op.add_column("prisma_claims", sa.Column("human_verdict", sa.String(length=30), nullable=True))

    if not _has_col(insp, "prisma_suggestions", "red_team_status"):
        op.add_column(
            "prisma_suggestions",
            sa.Column("red_team_status", sa.String(length=30), server_default="pending", nullable=True),
        )


def downgrade() -> None:
    pass
