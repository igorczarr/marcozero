"""
MARCO ZERO — Inicializador Idempotente das Tabelas e Colunas Aditivas do PRISMA v3 (S1).

Garante que bancos PostgreSQL (Neon) e SQLite (testes/local) possuam todas as tabelas novas
(`prisma_claims`, `prisma_claim_evidence`, `prisma_claim_feedback`, `prisma_suggestions`,
`prisma_model_registry`, `prisma_collector_runs`) e todas as colunas aditivas em tabelas
existentes (`persona_studies`, `content_assets`, `studio_plan_items`, `library_usage_records`)
sem quebrar nenhum registro preexistente.
"""
from __future__ import annotations

import logging
from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

from database.marco_zero_models import (
    PrismaAnnotation,
    PrismaClaim,
    PrismaClaimEvidence,
    PrismaClaimFeedback,
    PrismaCollectorRun,
    PrismaEvidence,
    PrismaEvidenceEdge,
    PrismaEvidenceNode,
    PrismaModelRegistry,
    PrismaSubnicheDossier,
    PrismaSuggestion,
    PrismaTaxonomyNode,
    SwipePerformance,
    SwipeProfile,
)
from database.models import (
    Base,
    BrandEquity,
    BrandIdentity,
    CompetitorAd,
    CompetitorWarRoom,
    TrackedProfile,
    WebTrafficIntel,
)

logger = logging.getLogger("prisma.schema_init")

_PRISMA_V3_ENSURED_ENGINES: set[int] = set()

PRISMA_V3_TABLES = [
    PrismaEvidence.__table__,
    PrismaEvidenceNode.__table__,
    PrismaEvidenceEdge.__table__,
    PrismaCollectorRun.__table__,
    PrismaClaim.__table__,
    PrismaClaimEvidence.__table__,
    PrismaClaimFeedback.__table__,
    PrismaSuggestion.__table__,
    PrismaModelRegistry.__table__,
    SwipeProfile.__table__,
    PrismaAnnotation.__table__,
    PrismaTaxonomyNode.__table__,
    PrismaSubnicheDossier.__table__,
    SwipePerformance.__table__,
    TrackedProfile.__table__,
    CompetitorAd.__table__,
    CompetitorWarRoom.__table__,
    WebTrafficIntel.__table__,
    BrandEquity.__table__,
    BrandIdentity.__table__,
]

# (table_name, column_name, pg_type_ddl, sqlite_type_ddl)
ADDITIVE_COLUMNS = [
    ("tenants", "macro_niche_slug", "VARCHAR(120)", "VARCHAR(120)"),
    ("tenants", "subniche_slug", "VARCHAR(120)", "VARCHAR(120)"),
    ("tenants", "custom_niche_label", "VARCHAR(220)", "VARCHAR(220)"),
    ("persona_studies", "schema_version", "INTEGER DEFAULT 1", "INTEGER DEFAULT 1"),
    ("persona_studies", "depth_tier", "VARCHAR(30)", " VARCHAR(30)"),
    ("persona_studies", "confidence_report", "JSON", "JSON"),
    ("persona_studies", "lake_path", "VARCHAR(500)", "VARCHAR(500)"),
    ("persona_studies", "macro_niche_slug", "VARCHAR(120)", "VARCHAR(120)"),
    ("persona_studies", "subniche_slug", "VARCHAR(120)", "VARCHAR(120)"),
    ("persona_studies", "custom_niche_label", "VARCHAR(220)", "VARCHAR(220)"),
    ("persona_studies", "parent_study_id", "INTEGER", "INTEGER"),
    ("persona_studies", "human_review_status", "VARCHAR(30) DEFAULT 'automated'", "VARCHAR(30) DEFAULT 'automated'"),
    ("persona_studies", "curated_by", "VARCHAR(140)", "VARCHAR(140)"),
    ("persona_studies", "curated_at", "TIMESTAMPTZ", "DATETIME"),
    ("prisma_claims", "red_team_notes", "TEXT", "TEXT"),
    ("prisma_claims", "human_verdict", "VARCHAR(30)", "VARCHAR(30)"),
    ("prisma_suggestions", "red_team_status", "VARCHAR(30) DEFAULT 'pending'", "VARCHAR(30) DEFAULT 'pending'"),
    ("opportunities", "prisma_claim_id", "VARCHAR(30)", "VARCHAR(30)"),
    ("opportunities", "gap_score", "FLOAT DEFAULT 0.0", "FLOAT DEFAULT 0.0"),
    ("opportunities", "origin_market", "VARCHAR(40)", "VARCHAR(40)"),
    ("opportunities", "diffusion_lag_months", "INTEGER", "INTEGER"),
    ("prisma_subniche_dossiers", "international_benchmarks", "JSON", "JSON"),
    ("prisma_subniche_dossiers", "seasonality_curve", "JSON", "JSON"),
    ("prisma_evidence", "lang", "VARCHAR(12) DEFAULT 'pt'", "VARCHAR(12) DEFAULT 'pt'"),
    ("prisma_evidence", "licence_basis", "VARCHAR(60)", "VARCHAR(60)"),
    ("prisma_evidence", "lake_ref", "VARCHAR(500)", "VARCHAR(500)"),
    ("prisma_evidence", "emotion_json", "JSON", "JSON"),
    ("prisma_evidence", "claim_ids", "JSON", "JSON"),
    ("content_assets", "claim_ids", "JSON", "JSON"),
    ("content_assets", "cep_code", "VARCHAR(30)", "VARCHAR(30)"),
    ("content_assets", "swipe_item_id", "VARCHAR(60)", "VARCHAR(60)"),
    ("content_assets", "hook_features", "JSON", "JSON"),
    ("content_assets", "hypothesis_id", "INTEGER", "INTEGER"),
    ("studio_plan_items", "claim_ids", "JSON", "JSON"),
    ("studio_plan_items", "cep_code", "VARCHAR(30)", "VARCHAR(30)"),
    ("studio_plan_items", "hook_features", "JSON", "JSON"),
    ("studio_plan_items", "hypothesis_id", "INTEGER", "INTEGER"),
    ("library_usage_records", "claim_ids", "JSON", "JSON"),
    ("library_usage_records", "cep_code", "VARCHAR(30)", "VARCHAR(30)"),
]


def ensure_prisma_v3_s1_schema(bind_engine: Engine, force: bool = False) -> None:
    eng_id = id(bind_engine)
    if eng_id in _PRISMA_V3_ENSURED_ENGINES and not force:
        return

    try:
        Base.metadata.create_all(bind=bind_engine, tables=PRISMA_V3_TABLES)
    except Exception as exc:
        logger.warning("Aviso ao criar tabelas PRISMA v3 S1: %s", exc)

    dialect_name = bind_engine.dialect.name.lower()
    with bind_engine.connect() as conn:
        try:
            insp = inspect(bind_engine)
            existing_tables = set(insp.get_table_names())
            existing_cols_by_table = {
                tbl: {c["name"] for c in insp.get_columns(tbl)}
                for tbl in {t for t, *_ in ADDITIVE_COLUMNS}
                if tbl in existing_tables
            }

            for tbl, col, pg_ddl, sq_ddl in ADDITIVE_COLUMNS:
                if tbl not in existing_tables:
                    continue
                if col in existing_cols_by_table.get(tbl, set()):
                    continue
                if dialect_name == "postgresql":
                    conn.execute(text(f"ALTER TABLE {tbl} ADD COLUMN IF NOT EXISTS {col} {pg_ddl};"))
                else:
                    conn.execute(text(f"ALTER TABLE {tbl} ADD COLUMN {col} {sq_ddl};"))

            if dialect_name == "postgresql":
                cascade_fks = [
                    ("competitor_war_room", "competitor_war_room_tracked_profile_id_fkey", "tracked_profile_id", "tracked_profiles(id)"),
                    ("competitor_ads", "competitor_ads_tracked_profile_id_fkey", "tracked_profile_id", "tracked_profiles(id)"),
                    ("tracked_profiles", "tracked_profiles_tenant_id_fkey", "tenant_id", "tenants(id)"),
                    ("web_traffic_intel", "web_traffic_intel_tenant_id_fkey", "tenant_id", "tenants(id)"),
                    ("brand_equity", "brand_equity_tenant_id_fkey", "tenant_id", "tenants(id)"),
                    ("brand_identities", "brand_identities_tenant_id_fkey", "tenant_id", "tenants(id)"),
                ]
                for tbl_fk, cname, col_fk, ref_target in cascade_fks:
                    if tbl_fk not in existing_tables:
                        continue
                    rule_row = conn.execute(
                        text(
                            "SELECT delete_rule FROM information_schema.referential_constraints "
                            "WHERE constraint_name = :cn"
                        ),
                        {"cn": cname},
                    ).fetchone()
                    if rule_row is None or str(rule_row[0]).upper() != "CASCADE":
                        conn.execute(text(f"ALTER TABLE {tbl_fk} DROP CONSTRAINT IF EXISTS {cname};"))
                        conn.execute(
                            text(
                                f"ALTER TABLE {tbl_fk} ADD CONSTRAINT {cname} "
                                f"FOREIGN KEY ({col_fk}) REFERENCES {ref_target} ON DELETE CASCADE NOT VALID;"
                            )
                        )

            conn.commit()
        except Exception as exc:
            conn.rollback()
            logger.warning("Aviso ao aplicar colunas aditivas do PRISMA v3 S1: %s", exc)

    _PRISMA_V3_ENSURED_ENGINES.add(eng_id)
