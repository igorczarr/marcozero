"""
MARCO ZERO — Motor de Aquisição & Isca Real: "Raio-X de Mercado" (PRISMA + Estúdio 50/50).

Religa o Raio-X aos motores reais do sistema:
1. Carrega a Memória Viva do Subnicho (`load_subniche_pre_study` + Data Lake Silver) e faz coleta pontual
   local (Google Autocomplete, YouTube, Reclame Aqui, Reddit, Amazon, X, Google Maps + scraping ético).
2. Executa `PersonaMLEngine` (VoC pura) + `MarketIntelEngine` + `build_studio_sample` (Peça Reels 50/50 real).
3. Sintetiza com editor LLM restrito aos códigos `[E0xx]` (ou fallback determinístico) sem inventar dados.
4. Persiste Lead (`MarketXRaySession` + `data/leads/xray_leads.json`), compila PDF e envia via Resend.
"""
from __future__ import annotations

import csv
import io
import json
import logging
import os
import secrets
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.connection import SessionLocal
from database.growth_models import MarketXRaySession, PublicSharedReport
from database.models import User
from modules.billing.access import resolve_access
from modules.email.resend_service import send_xray_dossier_email
from modules.exports.xray_editorial_html import build_xray_editorial_html
from modules.exports.xray_pdf_generator import save_xray_pdf
from modules.prisma_engine.taxonomy import CANONICAL_MACROS
from modules.prisma_engine.xray_deep_analyzer import run_deep_analysis
from modules.prisma_engine.xray_editor import synthesize_executive_dossier
from modules.prisma_engine.xray_engine import humanize_label, run_real_xray
from modules.scale.partner_program import track_referral_event
from modules.studio.xray_studio_sample import build_studio_sample
from modules.telemetry.cost_ledger import record_usage

logger = logging.getLogger("marco_zero.market_xray")

router = APIRouter(prefix="/api/public/market-xray", tags=["Raio-X de Mercado (Aquisição & Leads)"])

BASE_DIR = Path(__file__).resolve().parent.parent
XRAY_LEADS_JSON = BASE_DIR / "data" / "leads" / "xray_leads.json"

_JOBS_LOCK = threading.Lock()
_XRAY_JOBS: Dict[str, Dict[str, Any]] = {}


class MarketXRayRequest(BaseModel):
    segment: str = Field(..., min_length=2, max_length=160, description="Segmento ou especialidade")
    business_name: str = Field(..., min_length=2, max_length=160, description="Nome do negócio ou profissional")
    city_or_scope: Optional[str] = Field("Brasil", max_length=120)
    handle_or_url: Optional[str] = Field("", max_length=240)
    macro_slug: Optional[str] = Field(None, max_length=80)
    subniche_slug: Optional[str] = Field(None, max_length=120)
    lead_name: Optional[str] = Field(None, max_length=140)
    contact_email: Optional[str] = Field(None, max_length=180)
    contact_whatsapp: Optional[str] = Field(None, max_length=40)
    referral_code: Optional[str] = Field(None, max_length=40)


def _persist_xray_lead_json(record: Dict[str, Any]) -> None:
    if "PYTEST_CURRENT_TEST" in os.environ:
        return
    if not record.get("email") and not record.get("whatsapp"):
        return
    try:
        XRAY_LEADS_JSON.parent.mkdir(parents=True, exist_ok=True)
        existing: List[Dict[str, Any]] = []
        if XRAY_LEADS_JSON.exists():
            data = json.loads(XRAY_LEADS_JSON.read_text(encoding="utf-8"))
            if isinstance(data, list):
                existing = data
        existing.insert(0, record)
        XRAY_LEADS_JSON.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as exc:
        logger.warning("Aviso ao gravar xray_leads.json: %s", exc)


def _execute_xray_pipeline(
    req: MarketXRayRequest,
    db: Session,
    *,
    progress: Optional[Callable[[str, int], None]] = None,
) -> Dict[str, Any]:
    in_pytest = "PYTEST_CURRENT_TEST" in os.environ
    city = (req.city_or_scope or "Brasil").strip()
    biz = req.business_name.strip()
    seg = req.segment.strip()

    study = run_real_xray(
        db,
        segment=seg,
        business_name=biz,
        city=city,
        handle_or_url=req.handle_or_url,
        assets_dir=BASE_DIR / "output" / "xray_assets",
        macro_slug=req.macro_slug,
        subniche_slug=req.subniche_slug,
        progress=progress,
        collectors={} if in_pytest else None,
        places_fn=(lambda _b, _c, _o: []) if in_pytest else None,
    )
    if progress:
        progress("Montando amostra real do Estúdio 50/50…", 90)
    studio_sample = build_studio_sample(study, biz)

    if progress:
        progress("Redigindo análise profunda em 4 pilares e gerando PDF…", 95)
    if in_pytest:
        payload = synthesize_executive_dossier(
            study,
            studio_sample,
            business_name=biz,
            segment=seg,
            city=city,
        )
    else:
        payload = run_deep_analysis(
            study,
            studio_sample,
            business_name=biz,
            segment=seg,
            city=city,
        )

    clean_lead_name = (req.lead_name or "").strip() or None
    clean_email = (req.contact_email or "").strip().lower() or None
    clean_whatsapp = (req.contact_whatsapp or "").strip() or None
    if clean_lead_name:
        payload["lead_name"] = clean_lead_name

    sub_info = study.get("subniche") or {}
    macro_slug = str(sub_info.get("macro_slug") or req.macro_slug or "b2b_gestao_marketing")
    subniche_slug = str(sub_info.get("slug") or req.subniche_slug or "")
    share_token = f"rx_{secrets.token_urlsafe(12)}"
    share_path = f"/r/{share_token}"
    pdf_download_path = f"/api/public/market-xray/{share_token}/pdf"
    ref_code = (req.referral_code or "").strip().upper() or None

    session_row = MarketXRaySession(
        share_token=share_token,
        segment_input=seg,
        resolved_macro_slug=macro_slug,
        resolved_subniche_slug=subniche_slug,
        business_name=biz,
        city_or_scope=city,
        handle_or_url=(req.handle_or_url or "").strip() or None,
        contact_email=clean_email,
        contact_whatsapp=clean_whatsapp,
        referral_code=ref_code,
        diagnostic_payload=payload,
    )
    db.add(session_row)

    shared_report = PublicSharedReport(
        share_token=share_token,
        tenant_id=None,
        created_by_user_id=None,
        report_type="market_xray",
        title=f"Raio-X de Mercado · {biz}",
        subtitle=f"{seg} · {city}",
        payload_json=payload,
        partner_ref_code=ref_code,
        hide_platform_branding=False,
    )
    db.add(shared_report)
    db.commit()

    _persist_xray_lead_json(
        {
            "id": session_row.id,
            "share_token": share_token,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "lead_name": clean_lead_name or biz,
            "email": clean_email,
            "whatsapp": clean_whatsapp,
            "business_name": biz,
            "segment": seg,
            "resolved_macro_slug": macro_slug,
            "resolved_subniche_slug": subniche_slug,
            "city_or_scope": city,
            "handle_or_url": (req.handle_or_url or "").strip() or None,
            "referral_code": ref_code,
        }
    )

    if ref_code:
        track_referral_event(db, ref_code, event_type="xray_lead")

    email_delivery = {"sent": False, "mode": "skipped_no_email"}
    try:
        _pdf_path, pdf_bytes, pdf_filename = save_xray_pdf(share_token, payload)
        if clean_email:
            email_delivery = send_xray_dossier_email(
                db,
                recipient_email=clean_email,
                recipient_name=clean_lead_name or biz,
                business_name=biz,
                segment=seg,
                share_path=share_path,
                pdf_path_url=pdf_download_path,
                pdf_bytes=pdf_bytes,
                pdf_filename=pdf_filename,
                diagnostic=payload,
            )
    except Exception as exc:
        logger.warning("Aviso na geração/envio do PDF do Raio-X (%s): %s", share_token, exc)

    record_usage(
        db,
        tenant_id=None,
        operation_type="market_xray",
        provider="prisma_xray_v3",
        metadata={
            "segment": seg,
            "subniche": subniche_slug,
            "lead_captured": bool(clean_email or clean_whatsapp),
            "data_quality": study.get("data_quality"),
        },
    )

    return {
        "share_token": share_token,
        "share_path": share_path,
        "pdf_download_path": pdf_download_path,
        "lead_saved": bool(clean_email or clean_whatsapp),
        "email_delivery": email_delivery,
        "diagnostic": payload,
    }


@router.get("/segments")
def list_popular_segments():
    """Retorna todos os 16 Macro-Nichos e seus subnichos canônicos para o seletor guiado 16×148 + Outro."""
    items = []
    for macro in CANONICAL_MACROS:
        subs = macro.get("subniches") or ()
        items.append(
            {
                "macro_slug": macro.get("slug"),
                "macro_label": macro.get("name"),
                "subniches": [
                    {
                        "slug": s[0],
                        "label": humanize_label(s[1]),
                        "full_name": s[1],
                    }
                    for s in subs
                    if isinstance(s, (tuple, list)) and len(s) >= 2
                ],
            }
        )
    return {"segments": items, "total_macros": len(items)}


@router.post("")
def generate_market_xray(req: MarketXRayRequest, db: Session = Depends(get_db)):
    """Gera o Estudo 'Raio-X de Mercado' real de forma síncrona."""
    return _execute_xray_pipeline(req, db)


@router.post("/jobs")
def start_market_xray_job(req: MarketXRayRequest):
    """Inicia a geração do Raio-X real em background com telemetria de progresso por etapas."""
    job_id = f"xj_{secrets.token_urlsafe(10)}"
    with _JOBS_LOCK:
        _XRAY_JOBS[job_id] = {
            "job_id": job_id,
            "status": "running",
            "stage": "Iniciando análise de mercado…",
            "pct": 5,
            "result": None,
            "error": None,
        }

    def _worker():
        db = SessionLocal()
        try:
            def _progress(msg: str, pct: int) -> None:
                with _JOBS_LOCK:
                    if job_id in _XRAY_JOBS:
                        _XRAY_JOBS[job_id]["stage"] = msg
                        _XRAY_JOBS[job_id]["pct"] = int(pct)

            res = _execute_xray_pipeline(req, db, progress=_progress)
            with _JOBS_LOCK:
                _XRAY_JOBS[job_id].update(
                    {"status": "done", "stage": "Estudo pronto!", "pct": 100, "result": res}
                )
        except Exception as exc:
            logger.exception("Erro no job Raio-X %s: %s", job_id, exc)
            with _JOBS_LOCK:
                _XRAY_JOBS[job_id].update({"status": "error", "error": str(exc)[:300]})
        finally:
            db.close()

    threading.Thread(target=_worker, daemon=True).start()
    return {"job_id": job_id, "status": "running"}


@router.get("/jobs/{job_id}")
def get_market_xray_job(job_id: str):
    """Consulta progresso e resultado do job assíncrono do Raio-X."""
    with _JOBS_LOCK:
        job = _XRAY_JOBS.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job do Raio-X não encontrado.")
        return dict(job)


@router.get("/{share_token}/pdf")
def download_market_xray_pdf(share_token: str, db: Session = Depends(get_db)):
    """Baixa o Estudo Raio-X de Mercado diagramado em PDF."""
    row = (
        db.query(MarketXRaySession)
        .filter(MarketXRaySession.share_token == share_token.strip())
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Estudo Raio-X não encontrado.")

    diag = row.diagnostic_payload or {}
    _, pdf_bytes, download_filename = save_xray_pdf(row.share_token, diag)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{download_filename}"', "Cache-Control": "no-store"},
    )


@router.get("/{share_token}/html")
def view_market_xray_html(share_token: str, db: Session = Depends(get_db)):
    """Exibe a edição HTML interativa oficial VRTICE / Marco Zero do Estudo."""
    row = (
        db.query(MarketXRaySession)
        .filter(MarketXRaySession.share_token == share_token.strip())
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Estudo Raio-X não encontrado.")

    html_doc = build_xray_editorial_html(row.diagnostic_payload or {})
    return Response(
        content=html_doc,
        media_type="text/html; charset=utf-8",
        headers={"Cache-Control": "no-store"},
    )


@router.get("/leads")
def list_xray_leads(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    access = resolve_access(db, current_user)
    if not access.is_staff:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso restrito a administradores e estrategistas.")

    rows = (
        db.query(MarketXRaySession)
        .filter((MarketXRaySession.contact_email.isnot(None)) | (MarketXRaySession.contact_whatsapp.isnot(None)))
        .order_by(MarketXRaySession.id.desc())
        .limit(500)
        .all()
    )
    items = []
    for r in rows:
        diag = r.diagnostic_payload or {}
        items.append(
            {
                "id": r.id,
                "share_token": r.share_token,
                "lead_name": diag.get("lead_name") or r.business_name,
                "email": r.contact_email,
                "whatsapp": r.contact_whatsapp,
                "business_name": r.business_name,
                "segment": r.segment_input,
                "resolved_macro": r.resolved_macro_slug,
                "resolved_subniche": r.resolved_subniche_slug,
                "city_or_scope": r.city_or_scope,
                "handle_or_url": r.handle_or_url,
                "referral_code": r.referral_code,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
        )
    return {"total_leads": len(items), "leads": items}


@router.get("/leads.csv")
def export_xray_leads_csv(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    access = resolve_access(db, current_user)
    if not access.is_staff:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso restrito a administradores e estrategistas.")

    rows = (
        db.query(MarketXRaySession)
        .filter((MarketXRaySession.contact_email.isnot(None)) | (MarketXRaySession.contact_whatsapp.isnot(None)))
        .order_by(MarketXRaySession.id.desc())
        .all()
    )
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "created_at", "lead_name", "email", "whatsapp", "business_name", "segment", "macro_slug", "subniche_slug", "city_or_scope", "handle_or_url", "share_token"])
    for r in rows:
        diag = r.diagnostic_payload or {}
        writer.writerow([
            r.id, r.created_at.isoformat() if r.created_at else "",
            diag.get("lead_name") or r.business_name, r.contact_email or "", r.contact_whatsapp or "",
            r.business_name, r.segment_input, r.resolved_macro_slug or "", r.resolved_subniche_slug or "",
            r.city_or_scope or "", r.handle_or_url or "", r.share_token,
        ])
    return Response(
        content=buf.getvalue().encode("utf-8-sig"),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="leads-raio-x-marco-zero.csv"'},
    )
