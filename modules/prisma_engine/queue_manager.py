"""
MARCO ZERO - Gerenciador de Fila Sequencial PRISMA (FIFO Queue Manager).

Garante execução estritamente sequencial (1 cliente por vez) do pipeline analítico,
respeitando quotas de APIs (OpenAI, Serper/Google, YouTube) e calculando a posição na fila
e o tempo estimado de entrega para cada cliente.
"""
import logging
import threading
import time
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from sqlalchemy.orm import Session

from database.connection import SessionLocal, engine
from database.marco_zero_models import PrismaCollectorRun
from database.models import Base, PersonaStudy

logger = logging.getLogger("prisma.queue")

ACTIVE_STATUSES = ("extracting", "cleaning", "analyzing", "synthesizing")
QUEUED_STATUSES = ("queued", "pending")
ALL_PENDING_STATUSES = ACTIVE_STATUSES + QUEUED_STATUSES

_queue_lock = threading.Lock()
_worker_running = False


def get_queue_metrics(study_id: int, db: Session) -> Dict[str, Any]:
    """
    Calcula posição na fila, quantas pessoas estão na frente e tempo estimado de entrega.
    """
    study = db.query(PersonaStudy).filter(PersonaStudy.id == study_id).first()
    if not study:
        return {
            "queue_position": 0,
            "people_ahead": 0,
            "estimated_minutes": 0,
            "queue_total": 0,
            "is_processing_now": False,
            "queue_message": "",
        }

    status = (study.status or "").lower()

    # Total de estudos aguardando ou processando em todo o sistema
    queue_total = (
        db.query(PersonaStudy)
        .filter(PersonaStudy.status.in_(ALL_PENDING_STATUSES))
        .count()
    )

    if status in ("complete", "completed", "error"):
        return {
            "queue_position": 0,
            "people_ahead": 0,
            "estimated_minutes": 0,
            "queue_total": queue_total,
            "is_processing_now": False,
            "queue_message": "Estudo concluído." if status != "error" else "Execução finalizada com erro.",
        }

    if status in ACTIVE_STATUSES:
        return {
            "queue_position": 1,
            "people_ahead": 0,
            "estimated_minutes": 2,
            "queue_total": queue_total,
            "is_processing_now": True,
            "queue_message": "Seu estudo está sendo processado agora pela inteligência PRISMA.",
        }

    # Se o estudo está na fila (status 'queued' ou 'pending')
    # 1. Há algum estudo atualmente em processamento ativo?
    active_count = (
        db.query(PersonaStudy)
        .filter(PersonaStudy.status.in_(ACTIVE_STATUSES))
        .count()
    )

    # 2. Quantos estudos na fila foram criados antes deste?
    queued_ahead = (
        db.query(PersonaStudy)
        .filter(
            PersonaStudy.status.in_(QUEUED_STATUSES),
            PersonaStudy.id < study.id,
        )
        .count()
    )

    people_ahead = active_count + queued_ahead
    queue_position = people_ahead + 1
    # Cada estudo leva ~3 a 4 minutos no pipeline profundo
    estimated_minutes = max(3, (people_ahead + 1) * 4)

    if people_ahead == 0:
        msg = "Você é o próximo na fila. O motor iniciará sua pesquisa em instantes."
    elif people_ahead == 1:
        msg = "Há 1 pessoa na sua frente. Previsão de início em aproximadamente 4 minutos."
    else:
        msg = f"Há {people_ahead} pessoas na sua frente. Previsão de entrega em aproximadamente {estimated_minutes} minutos."

    return {
        "queue_position": queue_position,
        "people_ahead": people_ahead,
        "estimated_minutes": estimated_minutes,
        "queue_total": queue_total,
        "is_processing_now": False,
        "queue_message": msg,
    }


def trigger_queue_worker() -> None:
    """
    Aciona o worker sequencial em background caso não haja uma thread ativa.
    """
    global _worker_running
    with _queue_lock:
        if _worker_running:
            logger.info("[PRISMA Queue] Worker já em execução. Solicitação anotada.")
            return
        _worker_running = True

    thread = threading.Thread(target=_worker_loop, name="PrismaSequentialWorker", daemon=True)
    thread.start()
    logger.info("[PRISMA Queue] Worker sequencial iniciado em background.")


def _worker_loop() -> None:
    """
    Consome os estudos da fila FIFO (1 por vez) até esvaziar.
    """
    global _worker_running
    from modules.prisma_engine.pipeline import PrismaPipeline

    logger.info("[PRISMA Queue] Iniciando ciclo de consumo sequencial.")

    try:
        while True:
            db = SessionLocal()
            try:
                # Busca o próximo estudo elegível (mais antigo primeiro)
                next_study = (
                    db.query(PersonaStudy)
                    .filter(PersonaStudy.status.in_(QUEUED_STATUSES))
                    .order_by(PersonaStudy.id.asc())
                    .first()
                )

                if not next_study:
                    # Nenhum estudo na fila; encerra o worker
                    logger.info("[PRISMA Queue] Fila vazia. Worker finalizado.")
                    break

                study_id = next_study.id
                logger.info("[PRISMA Queue] Iniciando processamento do estudo #%s...", study_id)

                # Marca o início
                next_study.status = "extracting"
                next_study.phase = "Fase P · Diagnóstico de Realidade e Alavancas Comerciais"
                next_study.started_at = datetime.now(timezone.utc)
                db.commit()

            finally:
                db.close()

            # Executa o pipeline com uma nova sessão isolada
            pipeline_db = SessionLocal()
            try:
                PrismaPipeline(pipeline_db).run(study_id)
                logger.info("[PRISMA Queue] Estudo #%s concluído com sucesso.", study_id)
            except Exception as exc:
                logger.error("[PRISMA Queue] Erro ao processar estudo #%s: %s", study_id, exc)
                # Tenta registrar o erro no estudo
                try:
                    failed_study = pipeline_db.query(PersonaStudy).filter(PersonaStudy.id == study_id).first()
                    if failed_study and failed_study.status not in ("complete", "error"):
                        failed_study.status = "error"
                        failed_study.phase = "Falha no pipeline de inteligência"
                        failed_study.error_log = str(exc)
                        pipeline_db.commit()
                except Exception:
                    pass
            finally:
                pipeline_db.close()

            # Intervalo suave de 2s para arrefecer requisições de API antes do próximo
            time.sleep(2.0)

    except Exception as exc:
        logger.error("[PRISMA Queue] Falha catastrófica no worker de fila: %s", exc)
    finally:
        with _queue_lock:
            _worker_running = False
        logger.info("[PRISMA Queue] Lock liberado.")


def get_collector_health_panel(
    db: Session,
    *,
    tenant_id: Optional[int] = None,
    study_id: Optional[int] = None,
    limit: int = 100,
) -> Dict[str, Any]:
    """
    Painel de saúde operacional das fontes do PRISMA (`prisma_collector_runs`).
    Agrega execuções recentes por fonte: taxa de sucesso, itens coletados, cobertura média e latência.
    """
    try:
        Base.metadata.create_all(bind=engine, tables=[PrismaCollectorRun.__table__])
    except Exception:
        pass

    q = db.query(PrismaCollectorRun)
    if study_id is not None:
        q = q.filter(PrismaCollectorRun.study_id == study_id)
    if tenant_id is not None:
        q = q.filter(PrismaCollectorRun.tenant_id == tenant_id)

    rows = q.order_by(PrismaCollectorRun.id.desc()).limit(limit).all()
    by_source: Dict[str, Dict[str, Any]] = {}
    recent_runs = []

    for r in rows:
        recent_runs.append({
            "id": r.id,
            "study_id": r.study_id,
            "tenant_id": r.tenant_id,
            "source": r.source,
            "status": r.status,
            "items_collected": r.items_collected,
            "queries_attempted": r.queries_attempted,
            "queries_succeeded": r.queries_succeeded,
            "coverage": r.coverage,
            "latency_ms": r.latency_ms,
            "error": r.error,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        })
        agg = by_source.setdefault(r.source, {
            "source": r.source,
            "runs": 0,
            "ok_runs": 0,
            "partial_runs": 0,
            "skipped_runs": 0,
            "error_runs": 0,
            "total_items": 0,
            "avg_coverage": 0.0,
            "avg_latency_ms": 0.0,
            "last_status": r.status,
            "last_error": r.error,
            "last_run_at": r.created_at.isoformat() if r.created_at else None,
        })
        agg["runs"] += 1
        if r.status == "ok":
            agg["ok_runs"] += 1
        elif r.status == "partial":
            agg["partial_runs"] += 1
        elif r.status == "skipped":
            agg["skipped_runs"] += 1
        else:
            agg["error_runs"] += 1
        agg["total_items"] += int(r.items_collected or 0)
        agg["avg_coverage"] += float(r.coverage or 0.0)
        agg["avg_latency_ms"] += float(r.latency_ms or 0)

    sources_list = []
    for src_name, agg in sorted(by_source.items()):
        n = max(1, agg["runs"])
        agg["avg_coverage"] = round(agg["avg_coverage"] / n, 3)
        agg["avg_latency_ms"] = round(agg["avg_latency_ms"] / n, 1)
        agg["success_rate"] = round((agg["ok_runs"] + agg["partial_runs"]) / n, 3)
        sources_list.append(agg)

    return {
        "total_runs": len(recent_runs),
        "sources": sources_list,
        "runs": recent_runs,
    }
