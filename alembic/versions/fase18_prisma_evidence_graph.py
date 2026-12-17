"""Fase 18: Tabelas canônicas do Evidence Graph PRISMA 2.0 (prisma_evidence_nodes, prisma_evidence_edges).

Revision ID: fase18_prisma_evidence_graph
Revises: fase17_merge_mz2_heads
Create Date: 2026-12-17 14:20:00.000000

"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "fase18_prisma_evidence_graph"
down_revision: Union[str, Sequence[str], None] = "fase17_merge_mz2_heads"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_tables = set(inspector.get_table_names())

    if "prisma_evidence_nodes" not in existing_tables:
        op.create_table(
            "prisma_evidence_nodes",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("study_id", sa.Integer(), nullable=False),
            sa.Column("tenant_id", sa.Integer(), nullable=False),
            sa.Column("node_code", sa.String(length=40), nullable=False),
            sa.Column("node_type", sa.String(length=30), nullable=False),
            sa.Column("evidence_class", sa.String(length=20), nullable=False, server_default="D_digital"),
            sa.Column("epistemic_level", sa.String(length=20), nullable=False, server_default="E1_observed"),
            sa.Column("dimension_code", sa.String(length=12), nullable=False, server_default="D04"),
            sa.Column("label", sa.String(length=300), nullable=False),
            sa.Column("payload_json", sa.JSON(), nullable=False),
            sa.Column("status", sa.String(length=24), nullable=False, server_default="active"),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.ForeignKeyConstraint(["study_id"], ["persona_studies.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"], ondelete="CASCADE"),
            sa.PrimaryKeyConstraint("id"),
            sa.UniqueConstraint("study_id", "node_code", name="uq_prisma_ev_node_study_code"),
        )
        for col in ("study_id", "tenant_id", "node_code", "node_type", "dimension_code", "status"):
            op.create_index(f"ix_prisma_evidence_nodes_{col}", "prisma_evidence_nodes", [col], unique=False)

    if "prisma_evidence_edges" not in existing_tables:
        op.create_table(
            "prisma_evidence_edges",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("study_id", sa.Integer(), nullable=False),
            sa.Column("source_node_id", sa.Integer(), nullable=False),
            sa.Column("target_node_id", sa.Integer(), nullable=False),
            sa.Column("relation_type", sa.String(length=30), nullable=False),
            sa.Column("weight", sa.Float(), nullable=False, server_default="1.0"),
            sa.Column("rationale", sa.Text(), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.ForeignKeyConstraint(["study_id"], ["persona_studies.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["source_node_id"], ["prisma_evidence_nodes.id"], ondelete="CASCADE"),
            sa.ForeignKeyConstraint(["target_node_id"], ["prisma_evidence_nodes.id"], ondelete="CASCADE"),
            sa.PrimaryKeyConstraint("id"),
            sa.UniqueConstraint("source_node_id", "target_node_id", "relation_type", name="uq_prisma_ev_edge_src_tgt_rel"),
        )
        for col in ("study_id", "source_node_id", "target_node_id", "relation_type"):
            op.create_index(f"ix_prisma_evidence_edges_{col}", "prisma_evidence_edges", [col], unique=False)


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    existing_tables = set(inspector.get_table_names())
    if "prisma_evidence_edges" in existing_tables:
        op.drop_table("prisma_evidence_edges")
    if "prisma_evidence_nodes" in existing_tables:
        op.drop_table("prisma_evidence_nodes")
