"""
MARCO ZERO - Gerenciador de Fila Sequencial PRISMA (FIFO Queue Manager).

Garante execução estritamente sequencial (1 cliente por vez) do pipeline analítico,
respeitando quotas de APIs (OpenAI, Serper/Google, YouTube) e calculando a posição na fila
e o tempo estimado de entrega para cada cliente.
"""
import logging
import threading
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from database.connection import SessionLocal, engine
from database.marco_zero_models import PrismaCollectorRun
from database.models import Base, PersonaStudy

logger = logging.getLogger("prisma.queue")

ACTIVE_STATUSES = ("extracting", "cleaning", "analyzing", "synthesizing")
QUEUED_STATUSES = ("queued", "pending")
ALL_PENDING_STATUSES = ACTIVE_STATUSES + QUEUED_STATUSES
STALE_HEARTBEAT_AFTER = timedelta(minutes=20)
ORPHAN_AUTO_RETRY_MAX_AGE = timedelta(minutes=30)
ORPHAN_MAX_RETRIES = 1

_queue_lock = threading.Lock()
_worker_running = False


def _as_utc(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _is_prisma_study(study: PersonaStudy) -> bool:
    cfg = study.platforms_config or {}
    return isinstance(cfg, dict) and cfg.get("method") == "PRISMA"


def touch_study_heartbeat(
    study: PersonaStudy,
    *,
    phase: Optional[str] = None,
    status: Optional[str] = None,
    now: Optional[datetime] = None,
) -> None:
    """Atualiza o heartbeat operacional do estudo em `platforms_config` sem DDL."""
    ts = (now or datetime.now(timezone.utc)).isoformat()
    cfg = dict(study.platforms_config or {}) if isinstance(study.platforms_config, dict) else {}
    cfg["last_heartbeat_at"] = ts
    study.platforms_config = cfg
    if phase is not None:
        study.phase = phase
    if status is not None:
        study.status = status


def get_last_activity_at(study: PersonaStudy) -> Optional[datetime]:
    """Retorna o timestamp UTC mais recente de heartbeat (ou fallback started_at/created_at)."""
    cfg = study.platforms_config if isinstance(study.platforms_config, dict) else {}
    raw_hb = cfg.get("last_heartbeat_at")
    if isinstance(raw_hb, str) and raw_hb.strip():
        try:
            return _as_utc(datetime.fromisoformat(raw_hb.strip()))
        except ValueError:
            pass
    return _as_utc(study.started_at or study.created_at)


def is_study_stale(
    study: PersonaStudy,
    *,
    now: Optional[datetime] = None,
    stale_after: timedelta = STALE_HEARTBEAT_AFTER,
) -> bool:
    """Indica se um estudo em estado ativo excedeu a janela sem heartbeat."""
    if (study.status or "").lower() not in ACTIVE_STATUSES:
        return False
    last_ts = get_last_activity_at(study)
    if last_ts is None:
        return False
    ref_now = now or datetime.now(timezone.utc)
    return (ref_now - last_ts) > stale_after


def is_worker_running() -> bool:
    """Informa se há uma thread do worker sequencial em execução neste processo."""
    with _queue_lock:
        return _worker_running


def reap_stale_prisma_studies(
    db: Session,
    *,
    tenant_id: Optional[int] = None,
    stale_after: timedelta = STALE_HEARTBEAT_AFTER,
    now: Optional[datetime] = None,
) -> int:
    """Persiste `status='error'` no banco para estudos PRISMA ativos cujo heartbeat expirou."""
    ref_now = now or datetime.now(timezone.utc)
    q = db.query(PersonaStudy).filter(PersonaStudy.status.in_(ACTIVE_STATUSES))
    if tenant_id is not None:
        q = q.filter(PersonaStudy.tenant_id == tenant_id)

    reaped = 0
    for study in q.all():
        if _is_prisma_study(study) and is_study_stale(study, now=ref_now, stale_after=stale_after):
            study.status = "error"
            study.phase = "Execução interrompida (tempo excedido ou servidor reiniciado). Inicie novamente."
            study.error_log = (
                study.error_log
                or "Worker PRISMA interrompido sem heartbeat dentro da janela de 20 minutos."
            )
            study.completed_at = ref_now
            reaped += 1

    if reaped > 0:
        db.commit()
    return reaped


def recover_orphaned_prisma_studies(
    db: Session,
    *,
    start_worker: bool = True,
    now: Optional[datetime] = None,
) -> Dict[str, int]:
    """
    Recupera estudos PRISMA órfãos no boot do servidor:
    - Ativos recentes (<30min) com retry==0 são reenfileirados 1x.
    - Demais órfãos são marcados como 'error' persistido no banco.
    - Se houver estudos na fila, religa o worker sequencial.
    """
    ref_now = now or datetime.now(timezone.utc)
    active_rows: List[PersonaStudy] = (
        db.query(PersonaStudy)
        .filter(PersonaStudy.status.in_(ACTIVE_STATUSES))
        .all()
    )

    requeued = 0
    marked_error = 0
    for study in active_rows:
        if not _is_prisma_study(study):
            continue
        last_ts = get_last_activity_at(study)
        age = (ref_now - last_ts) if last_ts else ORPHAN_AUTO_RETRY_MAX_AGE
        cfg = dict(study.platforms_config or {}) if isinstance(study.platforms_config, dict) else {}
        retries = int(cfg.get("worker_retry_count") or 0)

        if age < ORPHAN_AUTO_RETRY_MAX_AGE and retries < ORPHAN_MAX_RETRIES:
            cfg["worker_retry_count"] = retries + 1
            cfg["last_heartbeat_at"] = ref_now.isoformat()
            study.platforms_config = cfg
            study.status = "queued"
            study.phase = "PRISMA · Retomando após reinício do servidor"
            study.started_at = None
            requeued += 1
        else:
            study.status = "error"
            study.phase = "Execução interrompida (servidor reiniciado). Inicie novamente."
            study.error_log = study.error_log or "Execução interrompida por reinício do servidor."
            study.completed_at = ref_now
            marked_error += 1

    if requeued > 0 or marked_error > 0:
        db.commit()

    queued_rows = (
        db.query(PersonaStudy)
        .filter(PersonaStudy.status.in_(QUEUED_STATUSES))
        .all()
    )
    queued_pending = sum(1 for row in queued_rows if _is_prisma_study(row))
    if queued_pending > 0 and start_worker:
        trigger_queue_worker()

    return {
        "requeued": requeued,
        "marked_error": marked_error,
        "queued_pending": queued_pending,
    }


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

    # Total de estudos aguardando ou processando em todo o sistema (desconsiderando órfãos expirados)
    pending_rows = (
        db.query(PersonaStudy)
        .filter(PersonaStudy.status.in_(ALL_PENDING_STATUSES))
        .all()
    )
    active_rows = [
        r for r in pending_rows
        if (r.status or "").lower() in ACTIVE_STATUSES and not is_study_stale(r)
    ]
    queued_rows = [
        r for r in pending_rows
        if (r.status or "").lower() in QUEUED_STATUSES
    ]
    queue_total = len(active_rows) + len(queued_rows)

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
    active_count = len(active_rows)

    # 2. Quantos estudos na fila foram criados antes deste?
    queued_ahead = sum(1 for r in queued_rows if r.id < study.id)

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

                # Marca o início e registra heartbeat inicial
                touch_study_heartbeat(
                    next_study,
                    status="extracting",
                    phase="Fase P · Diagnóstico de Realidade e Alavancas Comerciais",
                )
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
                        failed_study.error_log = str(exc)[:4000]
                        failed_study.completed_at = datetime.now(timezone.utc)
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
