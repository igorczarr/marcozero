"""
MARCO ZERO — Modelos de Telemetria de Custos (Unit Economics) e Saúde de Workers (P0.2 / P0.5).

Tabelas:
- workspace_usage_ledger: Contabiliza custo real por estudo, varredura de radar, geração de conteúdo e PDF por workspace.
- worker_heartbeats: Registra batimento cardíaco dos workers assíncronos (scheduler, flywheel, queue_worker).
"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text

from database.models import Base


def _utcnow():
    return datetime.now(timezone.utc)


class WorkspaceUsageLedger(Base):
    """Ledger transacional de Unit Economics por workspace e operação."""
    __tablename__ = "workspace_usage_ledger"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=True, index=True)
    study_id = Column(Integer, nullable=True, index=True)
    operation_type = Column(String(60), nullable=False, index=True)  # prisma_study, radar_scan, studio_batch, pdf_export, market_xray
    provider = Column(String(60), nullable=False, default="mixed")   # openai, serper, youtube, apify, internal
    prompt_tokens = Column(Integer, default=0, nullable=False)
    completion_tokens = Column(Integer, default=0, nullable=False)
    serper_queries = Column(Integer, default=0, nullable=False)
    youtube_units = Column(Integer, default=0, nullable=False)
    apify_usd = Column(Float, default=0.0, nullable=False)
    pdf_renders = Column(Integer, default=0, nullable=False)
    estimated_cost_usd = Column(Float, default=0.0, nullable=False)
    estimated_cost_brl = Column(Float, default=0.0, nullable=False)
    metadata_json = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False, index=True)


class WorkerHeartbeat(Base):
    """Monitoramento de integridade dos processos de background (scheduler, flywheel, queue)."""
    __tablename__ = "worker_heartbeats"

    worker_name = Column(String(80), primary_key=True)
    status = Column(String(30), nullable=False, default="ok")  # ok, running, error
    last_run_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    duration_ms = Column(Integer, default=0, nullable=False)
    details_json = Column(JSON, default=dict, nullable=False)
    error_message = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)
