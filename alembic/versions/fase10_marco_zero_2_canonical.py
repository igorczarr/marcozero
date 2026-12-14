"""Fase 10: Modelos canônicos aditivos do Marco Zero 2.0 (Brand Memory, Decisions, Copilot, Brand Health)

Revision ID: fase10_marco_zero_2_canonical
Revises: fase9_prisma_s0_collector_runs
Create Date: 2026-12-14 12:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector


revision: str = "fase10_marco_zero_2_canonical"
down_revision: Union[str, Sequence[str], None] = "fase9_prisma_s0_collector_runs"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


_DECISION_LINK_TABLES = (
    "studio_plan_items",
    "studio_campaigns",
    "content_assets",
    "opportunities",
)


def upgrade() -> None:
    conn = op.get_bind()
    inspector = Inspector.from_engine(conn)
    existing = set(inspector.get_table_names())

    if "brand_memory_entries" not in existing:
        op.create_table(
            "brand_memory_entries",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column(
                "tenant_id",
                sa.Integer(),
                sa.ForeignKey("tenants.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("block", sa.String(40), nullable=False),
            sa.Column("field_key", sa.String(80), nullable=False),
            sa.Column("value_json", sa.JSON(), nullable=False),
            sa.Column("origin", sa.String(20), nullable=False, server_default="declared"),
            sa.Column(
                "validation_status",
                sa.String(20),
                nullable=False,
                server_default="pending",
            ),
            sa.Column(
                "confidence_level",
                sa.String(20),
                nullable=False,
                server_default="preliminary",
            ),
            sa.Column("confidence_reason", sa.Text(), nullable=True),
            sa.Column("evidence_ids_json", sa.JSON(), nullable=False),
            sa.Column(
                "owner_user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index(
            "ix_brand_memory_entries_tenant_id",
            "brand_memory_entries",
            ["tenant_id"],
        )
        op.create_index(
            "ix_brand_memory_entries_lookup",
            "brand_memory_entries",
            ["tenant_id", "block", "field_key", "validation_status"],
        )

    if "brand_memory_revisions" not in existing:
        op.create_table(
            "brand_memory_revisions",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column(
                "entry_id",
                sa.Integer(),
                sa.ForeignKey("brand_memory_entries.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "tenant_id",
                sa.Integer(),
                sa.ForeignKey("tenants.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("version", sa.Integer(), nullable=False),
            sa.Column("previous_value_json", sa.JSON(), nullable=True),
            sa.Column("new_value_json", sa.JSON(), nullable=False),
            sa.Column("previous_status", sa.String(20), nullable=True),
            sa.Column("new_status", sa.String(20), nullable=False),
            sa.Column(
                "actor_user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column("change_reason", sa.Text(), nullable=True),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index(
            "ix_brand_memory_revisions_lookup",
            "brand_memory_revisions",
            ["tenant_id", "entry_id", "created_at"],
        )

    if "brand_decisions" not in existing:
        op.create_table(
            "brand_decisions",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column(
                "tenant_id",
                sa.Integer(),
                sa.ForeignKey("tenants.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("title", sa.String(200), nullable=False),
            sa.Column("objective", sa.Text(), nullable=True),
            sa.Column("rationale", sa.Text(), nullable=True),
            sa.Column("evidence_ids_json", sa.JSON(), nullable=False),
            sa.Column("horizon_mix_json", sa.JSON(), nullable=False),
            sa.Column("success_criteria", sa.Text(), nullable=True),
            sa.Column("review_date", sa.DateTime(timezone=True), nullable=True),
            sa.Column(
                "owner_user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column("status", sa.String(20), nullable=False, server_default="active"),
            sa.Column(
                "created_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index(
            "ix_brand_decisions_lookup",
            "brand_decisions",
            ["tenant_id", "status", "review_date"],
        )

    if "copilot_action_logs" not in existing:
        op.create_table(
            "copilot_action_logs",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column("idempotency_key", sa.String(64), nullable=False),
            sa.Column(
                "tenant_id",
                sa.Integer(),
                sa.ForeignKey("tenants.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "actor_user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("risk_level", sa.Integer(), nullable=False, server_default="1"),
            sa.Column("operation_type", sa.String(60), nullable=False),
            sa.Column("preview_payload_json", sa.JSON(), nullable=False),
            sa.Column("diff_before_after_json", sa.JSON(), nullable=False),
            sa.Column("result_payload_json", sa.JSON(), nullable=False),
            sa.Column("status", sa.String(20), nullable=False, server_default="pending"),
            sa.Column("revert_reference_json", sa.JSON(), nullable=False),
            sa.Column(
                "authorized_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
            sa.PrimaryKeyConstraint("id"),
            sa.UniqueConstraint("idempotency_key", name="uq_copilot_action_logs_idempotency"),
        )
        op.create_index(
            "ix_copilot_action_logs_actor",
            "copilot_action_logs",
            ["tenant_id", "actor_user_id", "authorized_at"],
        )

    if "brand_health_snapshots" not in existing:
        op.create_table(
            "brand_health_snapshots",
            sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
            sa.Column(
                "tenant_id",
                sa.Integer(),
                sa.ForeignKey("tenants.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "computed_at",
                sa.DateTime(timezone=True),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column("window_days", sa.Integer(), nullable=False, server_default="30"),
            sa.Column("health_dimensions_json", sa.JSON(), nullable=False),
            sa.Column("performance_dimensions_json", sa.JSON(), nullable=False),
            sa.Column("insufficient_reasons_json", sa.JSON(), nullable=False),
            sa.Column("source_tags_json", sa.JSON(), nullable=False),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index(
            "ix_brand_health_snapshots_lookup",
            "brand_health_snapshots",
            ["tenant_id", "computed_at"],
        )

    existing = set(Inspector.from_engine(conn).get_table_names())
    for table_name in _DECISION_LINK_TABLES:
        if table_name not in existing:
            continue
        cols = {c["name"] for c in Inspector.from_engine(conn).get_columns(table_name)}
        needs_decision = "decision_id" not in cols
        needs_feedback = table_name == "opportunities" and "relevance_feedback" not in cols
        if not needs_decision and not needs_feedback:
            continue
        with op.batch_alter_table(table_name) as batch_op:
            if needs_decision:
                batch_op.add_column(sa.Column("decision_id", sa.Integer(), nullable=True))
                batch_op.create_foreign_key(
                    f"fk_{table_name}_decision_id",
                    "brand_decisions",
                    ["decision_id"],
                    ["id"],
                    ondelete="SET NULL",
                )
                batch_op.create_index(f"ix_{table_name}_decision_id", ["decision_id"])
            if needs_feedback:
                batch_op.add_column(
                    sa.Column("relevance_feedback", sa.String(20), nullable=True)
                )


def downgrade() -> None:
    conn = op.get_bind()
    inspector = Inspector.from_engine(conn)
    existing = set(inspector.get_table_names())

    for table_name in _DECISION_LINK_TABLES:
        if table_name not in existing:
            continue
        cols = {c["name"] for c in Inspector.from_engine(conn).get_columns(table_name)}
        has_decision = "decision_id" in cols
        has_feedback = table_name == "opportunities" and "relevance_feedback" in cols
        if not has_decision and not has_feedback:
            continue
        with op.batch_alter_table(table_name) as batch_op:
            if has_feedback:
                batch_op.drop_column("relevance_feedback")
            if has_decision:
                batch_op.drop_index(f"ix_{table_name}_decision_id")
                batch_op.drop_constraint(f"fk_{table_name}_decision_id", type_="foreignkey")
                batch_op.drop_column("decision_id")

    for table_name in (
        "brand_health_snapshots",
        "copilot_action_logs",
        "brand_memory_revisions",
        "brand_memory_entries",
        "brand_decisions",
    ):
        if table_name in existing:
            op.drop_table(table_name)
