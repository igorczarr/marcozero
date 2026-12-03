"""
MARCO ZERO — Motor de Telemetria de Custos (Unit Economics) e Heartbeat de Workers (P0.2 / P0.5).

Permite medir com precisão:
- Custo médio por estudo PRISMA (tokens OpenAI + Serper + YouTube + Apify + PDF)
- Custo mensal por workspace ativo
- Margem de contribuição estimada por plano comercial
- Saúde operacional do scheduler.py e do Flywheel diário
"""
from __future__ import annotations

import logging
import os
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from database.cost_models import WorkerHeartbeat, WorkspaceUsageLedger

logger = logging.getLogger("telemetry.cost_ledger")

# Tarifas de referência configuráveis via ambiente (conservadoras para evitar subestimação)
USD_TO_BRL = float(os.getenv("UNIT_ECON_USD_TO_BRL", "5.80"))
OPENAI_INPUT_USD_PER_1M = float(os.getenv("UNIT_ECON_OPENAI_IN_1M", "0.15"))     # gpt-4o-mini default
OPENAI_OUTPUT_USD_PER_1M = float(os.getenv("UNIT_ECON_OPENAI_OUT_1M", "0.60"))   # gpt-4o-mini default
SERPER_USD_PER_QUERY = float(os.getenv("UNIT_ECON_SERPER_QUERY_USD", "0.001"))   # ~US$ 1 / 1.000 queries
PDF_RENDER_USD = float(os.getenv("UNIT_ECON_PDF_USD", "0.002"))


def estimate_operation_cost_usd(
    *,
    prompt_tokens: int = 0,
    completion_tokens: int = 0,
    serper_queries: int = 0,
    apify_usd: float = 0.0,
    pdf_renders: int = 0,
) -> float:
    """Estima custo direto em USD de uma operação de inteligência ou geração."""
    token_usd = (
        (max(0, int(prompt_tokens)) / 1_000_000.0) * OPENAI_INPUT_USD_PER_1M
        + (max(0, int(completion_tokens)) / 1_000_000.0) * OPENAI_OUTPUT_USD_PER_1M
    )
    serper_usd = max(0, int(serper_queries)) * SERPER_USD_PER_QUERY
    pdf_usd = max(0, int(pdf_renders)) * PDF_RENDER_USD
    return round(token_usd + serper_usd + max(0.0, float(apify_usd)) + pdf_usd, 6)


def record_usage(
    db: Session,
    *,
    tenant_id: Optional[int],
    operation_type: str,
    provider: str = "mixed",
    study_id: Optional[int] = None,
    prompt_tokens: int = 0,
    completion_tokens: int = 0,
    serper_queries: int = 0,
    youtube_units: int = 0,
    apify_usd: float = 0.0,
    pdf_renders: int = 0,
    metadata: Optional[Dict[str, Any]] = None,
    commit: bool = True,
) -> Optional[WorkspaceUsageLedger]:
    """Registra um lançamento no ledger de custos sem derrubar o fluxo principal em caso de falha."""
    try:
        cost_usd = estimate_operation_cost_usd(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            serper_queries=serper_queries,
            apify_usd=apify_usd,
            pdf_renders=pdf_renders,
        )
        cost_brl = round(cost_usd * USD_TO_BRL, 4)
        row = WorkspaceUsageLedger(
            tenant_id=tenant_id,
            study_id=study_id,
            operation_type=operation_type[:60],
            provider=provider[:60],
            prompt_tokens=max(0, int(prompt_tokens)),
            completion_tokens=max(0, int(completion_tokens)),
            serper_queries=max(0, int(serper_queries)),
            youtube_units=max(0, int(youtube_units)),
            apify_usd=round(max(0.0, float(apify_usd)), 6),
            pdf_renders=max(0, int(pdf_renders)),
            estimated_cost_usd=cost_usd,
            estimated_cost_brl=cost_brl,
            metadata_json=metadata or {},
        )
        db.add(row)
        if commit:
            db.commit()
            db.refresh(row)
        else:
            db.flush()
        return row
    except Exception as exc:
        logger.warning("[CostLedger] Falha ao registrar uso (%s): %s", operation_type, exc)
        try:
            db.rollback()
        except Exception:
            pass
        return None


def record_worker_heartbeat(
    db: Session,
    *,
    worker_name: str,
    status: str = "ok",
    duration_ms: int = 0,
    details: Optional[Dict[str, Any]] = None,
    error_message: Optional[str] = None,
) -> None:
    """Atualiza ou cria o registro de batimento cardíaco de um worker de background."""
    try:
        now = datetime.now(timezone.utc)
        hb = db.query(WorkerHeartbeat).filter(WorkerHeartbeat.worker_name == worker_name).first()
        if not hb:
            hb = WorkerHeartbeat(worker_name=worker_name)
            db.add(hb)
        hb.status = status[:30]
        hb.last_run_at = now
        hb.duration_ms = max(0, int(duration_ms))
        hb.details_json = details or {}
        hb.error_message = (error_message or "")[:1000] if error_message else None
        hb.updated_at = now
        db.commit()
    except Exception as exc:
        logger.warning("[WorkerHeartbeat] Falha ao atualizar heartbeat '%s': %s", worker_name, exc)
        try:
            db.rollback()
        except Exception:
            pass


def get_unit_economics_summary(db: Session, days: int = 30) -> Dict[str, Any]:
    """Retorna visão consolidada de custos por estudo, por workspace e margem estimada."""
    since = datetime.now(timezone.utc) - timedelta(days=max(1, min(365, days)))
    rows: List[WorkspaceUsageLedger] = (
        db.query(WorkspaceUsageLedger)
        .filter(WorkspaceUsageLedger.created_at >= since)
        .all()
    )

    total_usd = round(sum(float(r.estimated_cost_usd or 0.0) for r in rows), 4)
    total_brl = round(sum(float(r.estimated_cost_brl or 0.0) for r in rows), 2)
    total_tokens = sum(int(r.prompt_tokens or 0) + int(r.completion_tokens or 0) for r in rows)
    total_serper = sum(int(r.serper_queries or 0) for r in rows)

    by_op: Dict[str, Dict[str, Any]] = {}
    by_tenant: Dict[int, float] = {}
    study_costs: Dict[int, float] = {}

    for r in rows:
        op = r.operation_type or "other"
        bucket = by_op.setdefault(op, {"count": 0, "cost_usd": 0.0, "cost_brl": 0.0, "tokens": 0})
        bucket["count"] += 1
        bucket["cost_usd"] = round(bucket["cost_usd"] + float(r.estimated_cost_usd or 0.0), 4)
        bucket["cost_brl"] = round(bucket["cost_brl"] + float(r.estimated_cost_brl or 0.0), 2)
        bucket["tokens"] += int(r.prompt_tokens or 0) + int(r.completion_tokens or 0)

        if r.tenant_id is not None:
            by_tenant[r.tenant_id] = round(by_tenant.get(r.tenant_id, 0.0) + float(r.estimated_cost_brl or 0.0), 2)
        if r.study_id is not None:
            study_costs[r.study_id] = round(study_costs.get(r.study_id, 0.0) + float(r.estimated_cost_brl or 0.0), 2)

    active_workspaces = len(by_tenant)
    avg_cost_per_workspace_brl = round(total_brl / active_workspaces, 2) if active_workspaces else 0.0
    avg_cost_per_study_brl = round(sum(study_costs.values()) / len(study_costs), 2) if study_costs else 0.0

    # Margem estimada frente aos novos planos SaaS (P0.3)
    plan_benchmarks_brl = {"pro": 49.0, "growth": 147.0, "partner_per_workspace": 99.0}
    estimated_margins = {
        plan: round(((price - avg_cost_per_workspace_brl) / price) * 100.0, 1) if price > 0 else 0.0
        for plan, price in plan_benchmarks_brl.items()
    }

    return {
        "window_days": days,
        "usd_to_brl_rate": USD_TO_BRL,
        "total_events": len(rows),
        "total_cost_usd": total_usd,
        "total_cost_brl": total_brl,
        "total_tokens": total_tokens,
        "total_serper_queries": total_serper,
        "active_workspaces_with_usage": active_workspaces,
        "studies_measured": len(study_costs),
        "avg_cost_per_workspace_brl": avg_cost_per_workspace_brl,
        "avg_cost_per_study_brl": avg_cost_per_study_brl,
        "estimated_gross_margin_pct_by_plan": estimated_margins,
        "breakdown_by_operation": by_op,
    }


def get_worker_heartbeats(db: Session) -> List[Dict[str, Any]]:
    """Lista estado de saúde dos workers registrados."""
    rows = db.query(WorkerHeartbeat).order_by(WorkerHeartbeat.worker_name.asc()).all()
    now = datetime.now(timezone.utc)
    result: List[Dict[str, Any]] = []
    for hb in rows:
        last = hb.last_run_at
        if last and last.tzinfo is None:
            last = last.replace(tzinfo=timezone.utc)
        age_hours = round((now - last).total_seconds() / 3600.0, 2) if last else None
        result.append({
            "worker_name": hb.worker_name,
            "status": hb.status,
            "last_run_at": last.isoformat() if last else None,
            "age_hours": age_hours,
            "stale": bool(age_hours is not None and age_hours > 26.0),
            "duration_ms": hb.duration_ms,
            "details": hb.details_json or {},
            "error_message": hb.error_message,
        })
    return result
