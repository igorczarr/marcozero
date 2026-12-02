"""Fase 9 (S0): Telemetria de saude por fonte do PRISMA (prisma_collector_runs)

Revision ID: fase9_prisma_s0_collector_runs
Revises: fase8_billing_entitlements
Create Date: 2026-11-26 23:45:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector


revision: str = "fase9_prisma_s0_collector_runs"
down_revision: Union[str, Sequence[str], None] = "fase8_billing_entitlements"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()
    existing = Inspector.from_engine(conn).get_table_names()

    if "prisma_collector_runs" not in existing:
        op.create_table(
            "prisma_collector_runs",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("study_id", sa.Integer(), sa.ForeignKey("persona_studies.id", ondelete="CASCADE"), nullable=True),
            sa.Column("tenant_id", sa.Integer(), sa.ForeignKey("tenants.id", ondelete="CASCADE"), nullable=True),
            sa.Column("source", sa.String(60), nullable=False),
            sa.Column("status", sa.String(30), nullable=False, server_default="ok"),
            sa.Column("items_collected", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("queries_attempted", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("queries_succeeded", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("coverage", sa.Float(), nullable=False, server_default="0"),
            sa.Column("latency_ms", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("error", sa.Text(), nullable=True),
            sa.Column("meta_json", sa.JSON(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_prisma_collector_runs_study_id", "prisma_collector_runs", ["study_id"])
        op.create_index("ix_prisma_collector_runs_tenant_id", "prisma_collector_runs", ["tenant_id"])
        op.create_index("ix_prisma_collector_runs_source", "prisma_collector_runs", ["source"])
        op.create_index("ix_prisma_collector_runs_status", "prisma_collector_runs", ["status"])


def downgrade() -> None:
    conn = op.get_bind()
    existing = Inspector.from_engine(conn).get_table_names()
    if "prisma_collector_runs" in existing:
        op.drop_table("prisma_collector_runs")
