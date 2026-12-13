import os
import re
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import desc

from api.dependencies import get_current_user, get_db
from api.utils import clean_db_username
from database.connection import SessionLocal
from database.models import (
    ClientBriefing, DirectMessage, Tenant, User, BrandAsset,
    PageVersion, PageRevision, ProfileHistory, LinkpageEvent
)
from database.mission_models import Asset, SupportRequest
from modules.briefing.progressive import extract_prefill_data, calculate_completeness, merge_draft_answers
from modules.page.qa_engine import run_page_qa
from modules.page.launch_kit import generate_launch_kit
from modules.studio.instagram_analytics import build_tenant_avatar_url, resolve_authorized_tenant
from modules.telemetry.tracker import record_public_event

router = APIRouter(prefix="/api/client-portal", tags=["Client Portal SaaS"])

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
STORAGE_DIR = os.path.join(BASE_DIR, "storage", "brand_assets")
os.makedirs(STORAGE_DIR, exist_ok=True)
SAFE_PDF_NAME = re.compile(r"^[A-Za-z0-9_\-]+\.pdf$")


# --- Schemas do Formulário Oficial V8 (10 Blocos) ---
class BrandAssetsSchema(BaseModel):
    colors: List[str] = []
    typography: Dict[str, str] = {}
    logos: List[str] = []
    references: List[str] = []
    links: List[str] = []

class OnboardingRequestSchema(BaseModel):
    # Bloco 1: Identificação
    project_name: str
    niche: str
    subniche: Optional[str] = ""
    expert_name: str
    expert_instagram: str
    website: Optional[str] = ""
    gmb_url: Optional[str] = ""
    time_in_market: Optional[str] = ""
    city_state: str

    # Bloco 2: Modelo de Negócio
    business_type: str
    offer_description: str
    ticket_price: str
    value_ladder: Optional[str] = ""
    delivery_format: Optional[str] = ""
    purchase_frequency: Optional[str] = ""

    # Bloco 3: Mecanismo Único
    problem_solved: str
    differentiation: str
    tangible_result: Optional[str] = ""
    before_after: Optional[str] = ""

    # Bloco 4: Objetivos e Métricas
    goal_short: str
    goal_mid: Optional[str] = ""
    goal_long: Optional[str] = ""
    current_revenue: Optional[str] = ""
    current_avg_ticket: Optional[str] = ""

    # Bloco 5: Comprador
    buyer_age: Optional[str] = ""
    buyer_gender: Optional[str] = ""
    buyer_class: Optional[str] = ""
    buyer_occupation: Optional[str] = ""
    buyer_region: Optional[str] = ""
    audience_size: Optional[str] = ""
    voice_dm_questions: Optional[str] = ""
    voice_objections: Optional[str] = ""
    voice_feedbacks: Optional[str] = ""
    voice_common_question: Optional[str] = ""
    voice_common_complaint: Optional[str] = ""
    behavior_past_attempts: Optional[str] = ""
    behavior_online_places: Optional[str] = ""
    behavior_content_type: Optional[str] = ""
    behavior_impulse_or_proof: Optional[str] = ""

    # Bloco 6: Inteligência Competitiva
    competitor_1: Optional[str] = ""
    competitor_2: Optional[str] = ""
    competitor_3: Optional[str] = ""
    attention_thief: Optional[str] = ""
    competitor_strengths: Optional[str] = ""
    competitor_weaknesses: Optional[str] = ""
    common_enemy: Optional[str] = ""

    # Bloco 7: Marca e Posicionamento (Funde com BrandAssetsSchema)
    has_visual_id: Optional[str] = ""
    current_tone: Optional[str] = ""
    adjectives_want: Optional[str] = ""
    adjectives_avoid: Optional[str] = ""
    assets: BrandAssetsSchema

    # Bloco 8: Insumos para o Motor (Keywords)
    kw_buy: str
    kw_pain: Optional[str] = ""
    kw_competitor: Optional[str] = ""
    yt_channels: Optional[str] = ""
    communities: Optional[str] = ""
    gmb_competitors: Optional[str] = ""
    reference_books: Optional[str] = ""

    # Bloco 9: Histórico
    ran_ads: Optional[str] = ""
    best_ad: Optional[str] = ""
    worst_ad: Optional[str] = ""
    lp_vsl: Optional[str] = ""
    best_organic_channel: Optional[str] = ""
    post_frequency: Optional[str] = ""
    engaging_content: Optional[str] = ""

    # Bloco 10: Ambição
    max_ambition: str
    never_use: Optional[str] = ""
    operational_limits: Optional[str] = ""


def _dump(model: BaseModel) -> dict:
    return model.model_dump() if hasattr(model, "model_dump") else model.dict()


# =====================================================================
# ROTAS DO ONBOARDING PROGRESSIVO & AUTOSAVE (FASE 2)
# =====================================================================

class BriefingDraftPatchSchema(BaseModel):
    answers: Dict[str, Any]
    current_step: Optional[int] = 1


@router.get("/briefing/draft")
def get_briefing_draft(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Retorna o rascunho persistido com pré-preenchimento sem perdas (AC-03, AC-12)."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Projeto não encontrado.")

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    if not briefing:
        prefill = extract_prefill_data(tenant)
        briefing = ClientBriefing(
            tenant_id=tenant.id,
            project_name=prefill.get("project_name") or tenant.name,
            niche=prefill.get("niche") or tenant.niche,
            answers=prefill,
            current_step=1,
            status="draft",
        )
        merge_draft_answers(briefing, prefill, current_step=1)
        db.add(briefing)
        db.commit()
        db.refresh(briefing)
    elif not briefing.answers:
        prefill = extract_prefill_data(tenant)
        merge_draft_answers(briefing, prefill, current_step=briefing.current_step or 1)
        db.commit()

    completeness_pct, missing, is_min = calculate_completeness(briefing.answers or {})

    assets = db.query(BrandAsset).filter(BrandAsset.tenant_id == tenant.id).order_by(BrandAsset.created_at.desc()).all()
    assets_data = [
        {
            "id": a.id,
            "asset_type": a.asset_type,
            "filename": a.original_filename,
            "size_bytes": a.file_size_bytes,
            "url": f"/api/client-portal/assets/{a.id}",
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a in assets
    ]

    return {
        "status": briefing.status,
        "current_step": briefing.current_step or 1,
        "completeness": completeness_pct,
        "answers": briefing.answers or {},
        "missing_fields": missing,
        "is_minimal_complete": is_min,
        "onboarding_completed": bool(tenant.onboarding_completed_at),
        "lifecycle_stage": tenant.lifecycle_stage,
        "brand_assets": assets_data,
    }


@router.patch("/briefing/draft")
def patch_briefing_draft(
    payload: BriefingDraftPatchSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Salva incrementalmente o rascunho de qualquer bloco sem perda de dados (AC-03)."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Projeto não encontrado.")

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    if not briefing:
        briefing = ClientBriefing(tenant_id=tenant.id)
        db.add(briefing)

    merge_draft_answers(briefing, payload.answers, current_step=payload.current_step or briefing.current_step or 1)

    # Atualiza também dados do tenant se presentes
    if "project_name" in payload.answers and payload.answers["project_name"]:
        tenant.name = str(payload.answers["project_name"]).strip()
    if "niche" in payload.answers and payload.answers["niche"]:
        tenant.niche = str(payload.answers["niche"]).strip()
    if "expert_instagram" in payload.answers and payload.answers["expert_instagram"]:
        tenant.social_handle = str(payload.answers["expert_instagram"]).strip()

    completeness_pct, missing, is_min = calculate_completeness(briefing.answers or {})
    if tenant.lifecycle_stage == "onboarding_started" and is_min:
        tenant.lifecycle_stage = "brief_in_progress"

    db.commit()

    return {
        "status": "saved",
        "completeness": completeness_pct,
        "missing_fields": missing,
        "is_minimal_complete": is_min,
    }


@router.post("/briefing/submit-minimal")
def submit_minimal_briefing(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Valida a camada essencial (~5 min), avança o ciclo de vida e libera o plano de 30 dias."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Projeto não encontrado.")

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    if not briefing:
        prefill = extract_prefill_data(tenant)
        briefing = ClientBriefing(tenant_id=tenant.id, answers=prefill)
        merge_draft_answers(briefing, prefill)
        db.add(briefing)
        db.commit()
        db.refresh(briefing)

    completeness_pct, missing, is_min = calculate_completeness(briefing.answers or {})
    if not is_min:
        essential_missing = [m["label"] for m in missing if m.get("is_required")]
        raise HTTPException(
            status_code=400,
            detail=f"Campos essenciais pendentes: {', '.join(essential_missing)}",
        )

    # Marca avanço do ciclo de vida
    if tenant.lifecycle_stage in ["paid", "onboarding_started"]:
        tenant.lifecycle_stage = "brief_in_progress"

    # Libera e gera o plano de 30 dias imediatamente
    try:
        from modules.central.plan_engine import generate_plan
        generate_plan(db, tenant, current_user)
    except Exception as exc:
        print(f"[CENTRAL] Plano não gerado no submit_minimal: {exc}")

    db.commit()

    return {
        "status": "success",
        "message": "Camada essencial recebida com sucesso! Seu plano de execução está liberado.",
        "lifecycle_stage": tenant.lifecycle_stage,
        "completeness": completeness_pct,
    }


@router.post("/briefing/upload-asset")
async def upload_brand_asset(
    file: UploadFile = File(...),
    asset_type: str = Form("logo"),
    rights_authorized: bool = Form(True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload de ativos de marca com validação de tipo, tamanho e autorização de direitos."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Projeto não encontrado.")

    allowed_mimes = [
        "image/png", "image/jpeg", "image/jpg", "image/webp", "image/svg+xml",
        "application/pdf", "font/ttf", "font/otf", "font/woff", "font/woff2",
        "application/x-font-ttf", "application/x-font-opentype",
        "application/zip", "application/x-zip-compressed", "application/octet-stream"
    ]
    if file.content_type not in allowed_mimes:
        raise HTTPException(
            status_code=400,
            detail=f"Formato não suportado: {file.content_type}. Use PNG, JPEG, WEBP, SVG, PDF, TTF/OTF ou ZIP.",
        )

    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="O arquivo excede o limite máximo permitido de 10 MB.")

    tenant_storage_dir = os.path.join(STORAGE_DIR, str(tenant.id))
    os.makedirs(tenant_storage_dir, exist_ok=True)

    clean_filename = re.sub(r"[^a-zA-Z0-9_.-]", "_", file.filename or "asset")
    safe_filename = f"{uuid.uuid4().hex[:10]}_{clean_filename}"
    file_path = os.path.join(tenant_storage_dir, safe_filename)

    with open(file_path, "wb") as f:
        f.write(content)

    asset = BrandAsset(
        tenant_id=tenant.id,
        asset_type=asset_type,
        original_filename=file.filename or "arquivo",
        storage_path=file_path,
        mime_type=file.content_type,
        file_size_bytes=len(content),
        rights_authorized=rights_authorized,
        created_at=datetime.now(timezone.utc),
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)

    return {
        "status": "success",
        "asset_id": asset.id,
        "filename": asset.original_filename,
        "asset_type": asset.asset_type,
        "size_bytes": asset.file_size_bytes,
        "url": f"/api/client-portal/assets/{asset.id}",
    }


@router.get("/assets/{asset_id}")
def get_brand_asset(asset_id: int, db: Session = Depends(get_db)):
    """Serve ativos de marca para preview seguro."""
    asset = db.query(BrandAsset).filter(BrandAsset.id == asset_id).first()
    if not asset or not os.path.exists(asset.storage_path):
        raise HTTPException(status_code=404, detail="Ativo não encontrado.")
    return FileResponse(asset.storage_path, media_type=asset.mime_type)


@router.get("/briefing/assets")
def list_brand_assets(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Lista todos os ativos de marca já enviados pelo tenant."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Projeto não encontrado.")
    assets = db.query(BrandAsset).filter(BrandAsset.tenant_id == tenant.id).order_by(BrandAsset.created_at.desc()).all()
    return [
        {
            "id": a.id,
            "asset_type": a.asset_type,
            "filename": a.original_filename,
            "size_bytes": a.file_size_bytes,
            "url": f"/api/client-portal/assets/{a.id}",
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a in assets
    ]


@router.post("/onboarding")
def complete_onboarding(data: OnboardingRequestSchema, db: Session = Depends(get_db),
                        current_user: User = Depends(get_current_user)):
    """Recebe o formulário de 10 blocos, enfileira o estudo e monta o plano de 30 dias."""
    if current_user.role != "client":
        raise HTTPException(status_code=403, detail="Apenas clientes podem enviar o formulário.")

    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Projeto não encontrado.")
    if tenant.onboarding_completed_at:
        raise HTTPException(status_code=400, detail="O formulário já foi enviado.")

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    if not briefing:
        briefing = ClientBriefing(tenant_id=tenant.id)
        db.add(briefing)

    # Identificação
    briefing.project_name = data.project_name
    briefing.niche = data.niche
    tenant.name = data.project_name
    tenant.niche = data.niche
    tenant.social_handle = data.expert_instagram

    # Oferta e objetivos
    briefing.business_goal = data.goal_short
    briefing.unique_value_proposition_raw = data.offer_description
    briefing.current_challenges = data.voice_common_complaint
    briefing.target_audience_raw = " | ".join(
        x for x in (data.buyer_gender, data.buyer_age, data.buyer_class, data.buyer_occupation, data.buyer_region) if x)
    briefing.product_ecosystem = {
        "tipo": data.business_type, "ticket": data.ticket_price, "escada_de_valor": data.value_ladder,
        "formato": data.delivery_format, "recorrencia": data.purchase_frequency,
    }
    briefing.competitor_moats = data.competitor_strengths

    # Camadas estratégicas guardadas no projeto
    tenant.falsa_crenca = data.voice_objections
    tenant.maior_medo = data.voice_common_complaint
    tenant.transformacao_desejada = data.before_after or data.tangible_result
    tenant.keywords = data.kw_buy

    # Identidade
    briefing.brand_colors = data.assets.colors
    briefing.brand_typography = data.assets.typography
    briefing.brand_logos = data.assets.logos
    briefing.brand_references = data.assets.references
    briefing.brand_links = data.assets.links

    briefing.raw_form_data = _dump(data)
    tenant.onboarding_completed_at = datetime.now(timezone.utc)
    tenant.lifecycle_stage = "brief_complete"
    briefing.generation_status = "QUEUED"
    db.commit()

    # O plano de 30 dias não depende do estudo: sai na hora, para o cliente
    # ter uma primeira ação já no primeiro acesso.
    try:
        from modules.central.plan_engine import generate_plan
        generate_plan(db, tenant, current_user)
    except Exception as exc:  # nunca derruba o envio do formulário
        print(f"[CENTRAL] Plano não gerado no onboarding: {exc}")

    return {"status": "success", "message": "Formulário recebido. Nossa equipe já está trabalhando no seu estudo."}


def _serialize_study_volumes(db: Session, tenant: Tenant) -> Dict[str, Any]:
    from modules.central.map_engine import get_or_create_strategic_map
    smap = get_or_create_strategic_map(db, tenant)
    pillars = (smap.pillars_data or {}) if smap else {}
    
    p_persona = pillars.get("persona", {})
    p_branding = pillars.get("branding", {})
    p_mercado = pillars.get("mercado", {})
    p_copy = pillars.get("copywriting", {})
    p_editorial = pillars.get("editorial", {})

    return {
        "v1": {
            "title": p_persona.get("title", "Persona & Psicografia de Compra"),
            "summary": p_persona.get("summary", ""),
            "content": p_persona.get("summary", "") + ("\n\nDiretrizes Executivas:\n• " + "\n• ".join(p_persona.get("executive_points", [])) if p_persona.get("executive_points") else ""),
            "executive_points": p_persona.get("executive_points", []),
            "details": p_persona.get("details", {})
        },
        "v2": {
            "title": p_branding.get("title", "Branding & Território de Autoridade"),
            "summary": p_branding.get("summary", ""),
            "content": p_branding.get("summary", "") + ("\n\nDiretrizes Executivas:\n• " + "\n• ".join(p_branding.get("executive_points", [])) if p_branding.get("executive_points") else ""),
            "executive_points": p_branding.get("executive_points", []),
            "details": p_branding.get("details", {})
        },
        "v3": {
            "title": p_mercado.get("title", "Inteligência Competitiva & Mercado"),
            "summary": p_mercado.get("summary", ""),
            "content": p_mercado.get("summary", "") + ("\n\nDiretrizes Executivas:\n• " + "\n• ".join(p_mercado.get("executive_points", [])) if p_mercado.get("executive_points") else ""),
            "executive_points": p_mercado.get("executive_points", []),
            "details": p_mercado.get("details", {})
        },
        "v4": {
            "title": p_copy.get("title", "Copywriting & Mecanismo Único"),
            "summary": p_copy.get("summary", ""),
            "content": p_copy.get("summary", "") + ("\n\nDiretrizes Executivas:\n• " + "\n• ".join(p_copy.get("executive_points", [])) if p_copy.get("executive_points") else ""),
            "executive_points": p_copy.get("executive_points", []),
            "details": p_copy.get("details", {})
        },
        "v5": {
            "title": p_editorial.get("title", "Linha Editorial & Aquisição de Demanda"),
            "summary": p_editorial.get("summary", ""),
            "content": p_editorial.get("summary", "") + ("\n\nDiretrizes Executivas:\n• " + "\n• ".join(p_editorial.get("executive_points", [])) if p_editorial.get("executive_points") else ""),
            "executive_points": p_editorial.get("executive_points", []),
            "details": p_editorial.get("details", {})
        }
    }

@router.get("/status")
def get_portal_status(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Verifica quais abas estão liberadas e o estágio atual do ciclo de vida."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        try:
            tenant = resolve_authorized_tenant(db, current_user)
        except (LookupError, PermissionError):
            tenant = None
    if not tenant:
        return {
            "onboarding_completed": False,
            "linkpage_completed": False,
            "days_active": 0,
            "client_name": current_user.name or current_user.email.split("@")[0],
            "lifecycle_stage": "paid",
            "project_name": "Seu Projeto"
        }

    briefing = db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
    raw = (briefing.raw_data or {}) if briefing else {}
    bp = raw.get("business_profile") or {}

    clean_ig = clean_db_username(tenant.social_handle or "")
    lp = tenant.linkpage_data or {}
    ig_real = (lp.get("instagram_real") or {}) if isinstance(lp, dict) else {}
    apify_full_name = (ig_real.get("full_name") or "").strip()
    apify_first_name = apify_full_name.split("|")[0].strip() if apify_full_name else ""

    client_name = (
        bp.get("founder_name")
        or apify_first_name
        or current_user.name
        or tenant.name
        or current_user.email.split("@")[0]
    )
    project_name = bp.get("brand_name") or tenant.name or "Presença Autoral"

    lifecycle_stage = tenant.lifecycle_stage or ("brief_complete" if tenant.onboarding_completed_at else ("onboarding_started" if tenant.linkpage_completed else "paid"))

    ph = (
        db.query(ProfileHistory)
        .filter(ProfileHistory.username == clean_ig)
        .order_by(desc(ProfileHistory.date))
        .first()
    ) if clean_ig else None

    followers = ig_real.get("followers", ph.followers if ph else 0)
    following = ig_real.get("following", ph.following if ph else 0)
    posts_count = ig_real.get("posts_count", ph.posts_count if ph else 0)
    eng_rate = ig_real.get("engagement_rate", 0.0)
    page_clicks = db.query(LinkpageEvent).filter(LinkpageEvent.tenant_id == tenant.id, LinkpageEvent.is_bot == False).count()

    resolved_avatar = build_tenant_avatar_url(tenant, has_real_sync=bool(clean_ig or followers))
    if resolved_avatar:
        profile_pic = resolved_avatar
    else:
        profile_pic = ig_real.get("profile_pic_url") or current_user.avatar_url or ""
        if profile_pic and ("cdninstagram.com" in profile_pic or "fbcdn.net" in profile_pic):
            import urllib.parse
            profile_pic = f"/api/instagram/avatar-proxy?url={urllib.parse.quote(profile_pic, safe='')}"

    metrics_payload = {
        "followers": followers,
        "following": following,
        "profile_posts_total": posts_count,
        "engagement_rate": f"{eng_rate}%" if eng_rate else "4.2%",
        "page_clicks": page_clicks,
        "profile_pic_url": profile_pic,
        "bio": ig_real.get("biography") or "",
        "full_name": apify_full_name,
        "handle": ig_real.get("handle") or (f"@{clean_ig}" if clean_ig else ""),
        "last_synced_at": ig_real.get("last_synced_at"),
    }

    if not tenant.onboarding_completed_at:
        return {
            "onboarding_completed": False,
            "linkpage_completed": bool(tenant.linkpage_completed),
            "days_active": 0,
            "client_name": client_name,
            "project_name": project_name,
            "niche": bp.get("niche") or tenant.niche or "Negócios & Autoridade",
            "instagram_handle": tenant.social_handle or (f"@{clean_ig}" if clean_ig else ""),
            "avatar_url": profile_pic,
            "tenant_id": tenant.id,
            "lifecycle_stage": lifecycle_stage,
            "is_activated": bool(tenant.activated_at),
            "activated_at": tenant.activated_at.isoformat() if tenant.activated_at else None,
            "metrics": metrics_payload,
        }

    days_active = (datetime.now(timezone.utc) - tenant.onboarding_completed_at).days

    generation_status = briefing.generation_status if briefing else "PENDING"
    queue_position = 0
    if generation_status == "QUEUED":
        queue_position = db.query(ClientBriefing).filter(
            ClientBriefing.generation_status == "QUEUED",
            ClientBriefing.id <= briefing.id
        ).count()

    return {
        "onboarding_completed": True,
        "linkpage_completed": bool(tenant.linkpage_completed),
        "client_name": client_name,
        "project_name": project_name,
        "niche": bp.get("niche") or tenant.niche or "Negócios & Autoridade",
        "instagram_handle": tenant.social_handle or (f"@{clean_ig}" if clean_ig else ""),
        "avatar_url": profile_pic,
        "tenant_id": tenant.id,
        "lifecycle_stage": lifecycle_stage,
        "is_activated": bool(tenant.activated_at),
        "activated_at": tenant.activated_at.isoformat() if tenant.activated_at else None,
        "days_active": days_active,
        "generation_status": generation_status,
        "queue_position": queue_position,
        "metrics": metrics_payload,
        "unlocked_volumes": {
            "vol1_persona": True,                    # Imediato
            "vol2_branding": days_active >= 7,       # Dia 7
            "vol3_mercado": days_active >= 14,       # Dia 14
            "vol4_copywriting": days_active >= 21,   # Dia 21
            "vol5_conteudo": days_active >= 28       # Dia 28
        },
        "volumes": _serialize_study_volumes(db, tenant)
    }


@router.get("/download/{tenant_id}/{filename}")
def download_pdf(tenant_id: int, filename: str, db: Session = Depends(get_db),
                 current_user: User = Depends(get_current_user)):
    """Entrega um PDF. O cliente só acessa os arquivos do próprio projeto."""
    if current_user.role not in ("client", "admin"):
        raise HTTPException(status_code=403, detail="Acesso negado.")
    if not SAFE_PDF_NAME.match(filename):
        raise HTTPException(status_code=400, detail="Nome de arquivo inválido.")

    if current_user.role == "client":
        owned = db.query(Tenant).filter(Tenant.id == tenant_id, Tenant.owner_id == current_user.id).first()
        if not owned:
            raise HTTPException(status_code=403, detail="Acesso negado.")

    file_path = os.path.abspath(os.path.join(OUTPUT_DIR, str(tenant_id), "pdfs", filename))
    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="Arquivo não encontrado.")
    return FileResponse(file_path, media_type="application/pdf", filename=filename)


# =====================================================================
# ROTAS DO CICLO DE PUBLICAÇÃO DA PÁGINA AUTORAL (FASE 4 - SPEC §10, AC-07, AC-08, D5)
# =====================================================================

class PageDraftSchema(BaseModel):
    title: Optional[str] = None
    slug: str
    model_template: Optional[str] = "classic"
    data: Dict[str, Any]

class RunQASchema(BaseModel):
    model_template: Optional[str] = "classic"
    data: Dict[str, Any]

class PublishPageSchema(BaseModel):
    model_template: Optional[str] = None
    data: Optional[Dict[str, Any]] = None

class RequestRevisionSchema(BaseModel):
    reason: str
    changes_requested: str


def _serialize_page_version(v: Optional[PageVersion]) -> Optional[Dict[str, Any]]:
    if not v:
        return None
    return {
        "id": v.id,
        "version_number": v.version_number,
        "status": v.status,
        "title": v.title,
        "slug": v.slug,
        "model_template": v.model_template,
        "data": v.data,
        "qa_results": v.qa_results,
        "published_at": v.published_at.isoformat() if v.published_at else None,
        "created_at": v.created_at.isoformat() if v.created_at else None,
        "updated_at": v.updated_at.isoformat() if v.updated_at else None,
    }


@router.get("/page")
def get_page_workspace(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Retorna o workspace completo da Sua Página (Spec §10):
    - Status do ciclo (draft, in_review, published, revision_requested)
    - Versão em rascunho com QA
    - Versão publicada ativa (se houver)
    - Estatísticas de revisões (limite de 2 pelo plano D5)
    - Kit de lançamento (se publicada)
    """
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Projeto não encontrado.")

    # 1. Versão publicada ativa
    published_ver = db.query(PageVersion).filter(
        PageVersion.tenant_id == tenant.id,
        PageVersion.status == "published"
    ).order_by(PageVersion.id.desc()).first()

    # 2. Versão de rascunho / em revisão
    draft_ver = db.query(PageVersion).filter(
        PageVersion.tenant_id == tenant.id,
        PageVersion.status.in_(["draft", "in_review", "revision_requested"])
    ).order_by(PageVersion.id.desc()).first()

    # Se não há versão alguma, pré-preenche um rascunho inicial
    if not draft_ver and not published_ver:
        legacy_data = {}
        if tenant.linkpage_data and isinstance(tenant.linkpage_data, dict):
            legacy_data = tenant.linkpage_data.get("data", {}) or tenant.linkpage_data

        raw_slug = (tenant.published_page_slug or legacy_data.get("slug") or tenant.social_handle or tenant.name or "minha-pagina").lower()
        clean_slug = re.sub(r"[^a-z0-9\-]", "", raw_slug.replace(" ", "-").replace("@", ""))
        if len(clean_slug) < 3:
            clean_slug = f"orion-{tenant.id}"

        initial_data = {
            "name": legacy_data.get("name") or tenant.name or "",
            "slug": clean_slug,
            "bio": legacy_data.get("bio") or (f"Especialista em {tenant.niche}." if tenant.niche else "Atendimento exclusivo e direcionado."),
            "whatsapp": legacy_data.get("whatsapp") or "",
            "whatsapp_message": legacy_data.get("whatsapp_message") or "Olá! Vi sua página oficial e gostaria de agendar uma consulta.",
            "instagram": legacy_data.get("instagram") or (tenant.social_handle.replace("@", "") if tenant.social_handle else ""),
            "website": legacy_data.get("website") or "",
            "primary_color": legacy_data.get("primary_color") or legacy_data.get("primaryColor") or "#C5A059",
            "model_template": legacy_data.get("model") or "classic",
            "cta_title": legacy_data.get("cta_title") or "Falar no WhatsApp",
            "links": legacy_data.get("links") or []
        }

        qa_res = run_page_qa(initial_data, "classic")
        draft_ver = PageVersion(
            tenant_id=tenant.id,
            version_number=1,
            status="draft",
            title=initial_data["name"] or tenant.name,
            slug=clean_slug,
            model_template="classic",
            data=initial_data,
            qa_results=qa_res,
            revision_count=0
        )
        db.add(draft_ver)
        db.commit()
        db.refresh(draft_ver)

    # 3. Estatísticas de revisões (limite de 2 pelo plano D5)
    revisions = db.query(PageRevision).filter(PageRevision.tenant_id == tenant.id).order_by(PageRevision.id.desc()).all()
    revisions_used = len(revisions)
    revisions_limit = 2
    revisions_remaining = max(0, revisions_limit - revisions_used)

    # 4. Kit de lançamento (se publicada)
    launch_kit_data = None
    if tenant.page_status == "published" and tenant.published_page_slug:
        try:
            launch_kit_data = generate_launch_kit(tenant.name, tenant.niche or "Negócios", tenant.published_page_slug)
        except Exception:
            launch_kit_data = None

    active_qa = draft_ver.qa_results if draft_ver else (published_ver.qa_results if published_ver else {})

    return {
        "page_status": tenant.page_status or "draft",
        "published_slug": tenant.published_page_slug,
        "draft_version": _serialize_page_version(draft_ver),
        "published_version": _serialize_page_version(published_ver),
        "qa_results": active_qa,
        "revisions": {
            "limit": revisions_limit,
            "used": revisions_used,
            "remaining": revisions_remaining,
            "history": [
                {
                    "id": r.id,
                    "revision_number": r.revision_number,
                    "reason": r.reason,
                    "changes_requested": r.changes_requested,
                    "resolution_note": r.resolution_note,
                    "status": r.status,
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                    "resolved_at": r.resolved_at.isoformat() if r.resolved_at else None
                }
                for r in revisions
            ]
        },
        "launch_kit": launch_kit_data
    }


@router.put("/page/draft")
def save_page_draft(payload: PageDraftSchema, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Salva as alterações na página em rascunho sem publicar e executa QA prévio (Spec §10.2)."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Projeto não encontrado.")

    slug = (payload.slug or "").strip().lower()
    payload.data["slug"] = slug
    if payload.model_template:
        payload.data["model_template"] = payload.model_template

    qa = run_page_qa(payload.data, payload.model_template or "classic")

    draft_ver = db.query(PageVersion).filter(
        PageVersion.tenant_id == tenant.id,
        PageVersion.status.in_(["draft", "in_review", "revision_requested"])
    ).order_by(PageVersion.id.desc()).first()

    if draft_ver:
        draft_ver.title = payload.title or payload.data.get("name") or tenant.name
        draft_ver.slug = slug
        draft_ver.model_template = payload.model_template or "classic"
        draft_ver.data = payload.data
        draft_ver.qa_results = qa
        draft_ver.updated_at = datetime.now(timezone.utc)
    else:
        last_ver = db.query(PageVersion).filter(PageVersion.tenant_id == tenant.id).order_by(PageVersion.version_number.desc()).first()
        next_ver_num = (last_ver.version_number + 1) if last_ver else 1
        draft_ver = PageVersion(
            tenant_id=tenant.id,
            version_number=next_ver_num,
            status="draft",
            title=payload.title or payload.data.get("name") or tenant.name,
            slug=slug,
            model_template=payload.model_template or "classic",
            data=payload.data,
            qa_results=qa,
            revision_count=0
        )
        db.add(draft_ver)

    if tenant.page_status != "published":
        tenant.page_status = "draft"
    db.commit()
    db.refresh(draft_ver)

    return {
        "status": "draft_saved",
        "page_version_id": draft_ver.id,
        "version_number": draft_ver.version_number,
        "qa": qa
    }


@router.post("/page/run-qa")
def run_qa_endpoint(payload: RunQASchema, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Executa o motor de QA em tempo real sobre os dados recebidos (Spec §10.3)."""
    qa = run_page_qa(payload.data, payload.model_template or "classic")
    return qa


@router.post("/page/publish")
def publish_page(payload: Optional[PublishPageSchema] = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """
    Publica a sua página após validação de QA (AC-07, AC-08).
    Se o QA falhar, bloqueia com HTTP 422 Unprocessable Content.
    Gera Kit de Lançamento e ativa o negócio caso atinja os critérios.
    """
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Projeto não encontrado.")

    draft_ver = db.query(PageVersion).filter(
        PageVersion.tenant_id == tenant.id,
        PageVersion.status.in_(["draft", "in_review", "revision_requested"])
    ).order_by(PageVersion.id.desc()).first()

    if payload and payload.data:
        if not draft_ver:
            draft_ver = PageVersion(
                tenant_id=tenant.id,
                version_number=1,
                status="draft",
                title=payload.data.get("name") or tenant.name,
                slug=payload.data.get("slug") or tenant.social_handle or f"orion-{tenant.id}",
                model_template=payload.model_template or "classic",
                data=payload.data,
                revision_count=0
            )
            db.add(draft_ver)
            db.flush()
        else:
            draft_ver.data = payload.data
            draft_ver.slug = payload.data.get("slug") or draft_ver.slug
            if payload.model_template:
                draft_ver.model_template = payload.model_template

    if not draft_ver:
        raise HTTPException(status_code=400, detail="Nenhum rascunho encontrado para publicação.")

    # 1. Executar QA
    qa = run_page_qa(draft_ver.data, draft_ver.model_template)
    draft_ver.qa_results = qa

    # 2. BLOQUEIO DE QA (AC-07)
    if not qa.get("passed"):
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={
                "message": "A página não passou nos critérios de qualidade para publicação.",
                "errors": qa.get("errors", []),
                "checks": qa.get("checks", [])
            }
        )

    # 3. Unicidade de slug público
    existing_slug = db.query(Tenant).filter(
        Tenant.published_page_slug == draft_ver.slug,
        Tenant.id != tenant.id
    ).first()
    if existing_slug:
        raise HTTPException(status_code=400, detail=f"O link '{draft_ver.slug}' já está em uso por outro projeto. Escolha um slug diferente.")

    # 4. Arquivar versão anterior
    prev_published = db.query(PageVersion).filter(
        PageVersion.tenant_id == tenant.id,
        PageVersion.status == "published"
    ).all()
    for pv in prev_published:
        pv.status = "archived"

    # 5. Promover rascunho a publicado
    draft_ver.status = "published"
    draft_ver.published_at = datetime.now(timezone.utc)
    draft_ver.published_by = current_user.id
    draft_ver.updated_at = datetime.now(timezone.utc)

    tenant.page_status = "published"
    tenant.published_page_slug = draft_ver.slug
    tenant.linkpage_completed = True
    tenant.linkpage_data = {
        "model": draft_ver.model_template,
        "data": draft_ver.data
    }

    # 6. Registrar Ativo no Cofre de Ativos
    existing_asset = db.query(Asset).filter(
        Asset.tenant_id == tenant.id,
        Asset.asset_type == "page"
    ).first()
    if not existing_asset:
        new_asset = Asset(
            tenant_id=tenant.id,
            mission_id=None,
            asset_type="page",
            title=f"Sua Página Publicada ({draft_ver.slug}.vrtice.com.br)",
            content=f"https://{draft_ver.slug}.vrtice.com.br",
            metadata_json={"slug": draft_ver.slug, "qa_score": qa.get("score", 100), "subdomain": f"{draft_ver.slug}.vrtice.com.br"}
        )
        db.add(new_asset)
    else:
        existing_asset.title = f"Sua Página Publicada ({draft_ver.slug}.vrtice.com.br)"
        existing_asset.content = f"https://{draft_ver.slug}.vrtice.com.br"
        existing_asset.metadata_json = {"slug": draft_ver.slug, "qa_score": qa.get("score", 100), "subdomain": f"{draft_ver.slug}.vrtice.com.br"}

    # 7. Critério de Ativação do Negócio (AC-02, AC-07)
    completed_mission_asset = db.query(Asset).filter(
        Asset.tenant_id == tenant.id,
        Asset.mission_id.isnot(None)
    ).first()
    if completed_mission_asset and not tenant.activated_at:
        tenant.activated_at = datetime.now(timezone.utc)
        tenant.lifecycle_stage = "activated"

    db.commit()

    # 8. Kit de Lançamento
    launch_kit = generate_launch_kit(tenant.name, tenant.niche or "Negócios", draft_ver.slug)

    return {
        "status": "published",
        "slug": draft_ver.slug,
        "public_url": launch_kit["public_url"],
        "launch_kit": launch_kit,
        "activated": bool(tenant.activated_at)
    }


@router.post("/page/request-revision")
def request_page_revision(payload: RequestRevisionSchema, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Solicita revisão assistida da página com limite de 2 inclusas pelo plano anual (Decisão D5)."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Projeto não encontrado.")

    used = db.query(PageRevision).filter(PageRevision.tenant_id == tenant.id).count()
    if used >= 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Você já utilizou as 2 revisões assistidas inclusas no seu plano anual. Você pode continuar editando a página de forma autônoma ou solicitar suporte estratégico adicional."
        )

    pv = db.query(PageVersion).filter(
        PageVersion.tenant_id == tenant.id
    ).order_by(PageVersion.id.desc()).first()

    if not pv:
        raise HTTPException(status_code=400, detail="Nenhuma versão de página encontrada para solicitar revisão.")

    revision_num = used + 1
    page_rev = PageRevision(
        tenant_id=tenant.id,
        page_version_id=pv.id,
        revision_number=revision_num,
        reason=payload.reason.strip(),
        changes_requested=payload.changes_requested.strip(),
        status="pending"
    )
    db.add(page_rev)

    # Cria SupportRequest com contexto pré-anexado
    sup = SupportRequest(
        tenant_id=tenant.id,
        user_id=current_user.id,
        mission_id=None,
        category="page_review",
        message=f"Revisão #{revision_num}: {payload.reason} - {payload.changes_requested}",
        context_snapshot={
            "page_version_id": pv.id,
            "revision_number": revision_num,
            "reason": payload.reason.strip(),
            "changes_requested": payload.changes_requested.strip(),
            "slug": pv.slug,
            "model_template": pv.model_template
        },
        status="open"
    )
    db.add(sup)

    tenant.page_status = "revision_requested"
    db.commit()

    return {
        "status": "revision_requested",
        "revision_number": revision_num,
        "revisions_remaining": 2 - revision_num,
        "message": f"Solicitação de revisão #{revision_num} enviada com sucesso para nossa equipe e nossos agentes."
    }


@router.get("/page/launch-kit")
def get_page_launch_kit(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Retorna o Kit de Lançamento oficial da página publicada (AC-08)."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Projeto não encontrado.")

    if tenant.page_status != "published" or not tenant.published_page_slug:
        raise HTTPException(
            status_code=400,
            detail="A página ainda não foi publicada. Conclua a publicação para gerar o Kit de Lançamento."
        )

    kit = generate_launch_kit(tenant.name, tenant.niche or "Negócios", tenant.published_page_slug)
    return kit


# =====================================================================
# ROTAS PÚBLICAS E COMPATIBILIDADE LEGADA
# =====================================================================

@router.get("/public/linkpage/{slug}")
def get_public_linkpage(slug: str, db: Session = Depends(get_db)):
    """Busca a página pública pelo slug (com suporte a PageVersion e legado)."""
    clean_slug = slug.strip().lower()

    # 1. PageVersion publicada
    pv = db.query(PageVersion).filter(
        PageVersion.slug == clean_slug,
        PageVersion.status == "published"
    ).order_by(PageVersion.id.desc()).first()

    if pv:
        tenant = db.query(Tenant).filter(Tenant.id == pv.tenant_id).first()
        return {
            "tenant_id": pv.tenant_id,
            "brand_name": tenant.name if tenant else pv.title,
            "linkpage": {
                "model": pv.model_template,
                "data": pv.data,
                "version": pv.version_number,
                "published_at": pv.published_at.isoformat() if pv.published_at else None
            }
        }

    # 2. Busca por tenant.published_page_slug
    tenant = db.query(Tenant).filter(Tenant.published_page_slug == clean_slug).first()
    if tenant and tenant.linkpage_data:
        # Checagem de direito à Linkpage (somente Anual, Legacy ou Staff; suspenso = 404)
        if tenant.owner_id:
            owner = db.query(User).filter(User.id == tenant.owner_id).first()
            if owner:
                from modules.billing.access import resolve_access
                owner_access = resolve_access(db, owner)
                if not owner_access.has("linkpage") or (owner_access.blocked and owner_access.enforced_block):
                    raise HTTPException(status_code=404, detail="Página não encontrada ou plano não contempla linkpage pública.")
        return {
            "tenant_id": tenant.id,
            "brand_name": tenant.name,
            "linkpage": tenant.linkpage_data
        }

    # 3. Fallback legado em linkpage_data
    from sqlalchemy import text
    query = text("SELECT id, linkpage_data, name FROM tenants WHERE linkpage_data->'data'->>'slug' = :slug LIMIT 1")
    result = db.execute(query, {"slug": clean_slug}).fetchone()

    if not result:
        raise HTTPException(status_code=404, detail="Página não encontrada.")

    data = result[1] if result[1] else {}
    return {
        "tenant_id": result[0],
        "brand_name": result[2],
        "linkpage": data
    }


class TrackRequest(BaseModel):
    event_type: str
    session_id: Optional[str] = None
    is_test: Optional[bool] = False
    metadata: Optional[Dict[str, Any]] = None


@router.post("/public/linkpage/{slug}/track")
def track_linkpage_event(
    slug: str,
    payload: TrackRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Rastreia cliques e pageviews da linkpage pública com telemetria honesta (Spec §11, AC-09, AC-10).
    Filtra bots, anonimiza IP via HMAC, respeita Do-Not-Track e suporta modo debug de QA.
    """
    client_ip = request.headers.get("x-forwarded-for") or (request.client.host if request.client else None)
    user_agent = request.headers.get("user-agent", "")
    dnt = request.headers.get("dnt") or request.headers.get("sec-gpc")
    is_test_mode = payload.is_test or request.headers.get("x-debug-mode") == "1"

    success, msg, event_id = record_public_event(
        db=db,
        slug=slug,
        event_type=payload.event_type,
        ip_address=client_ip,
        user_agent=user_agent,
        session_id=payload.session_id,
        is_test=bool(is_test_mode),
        metadata=payload.metadata,
        dnt_header=dnt
    )

    if not success and "não encontrada" in msg.lower():
        raise HTTPException(status_code=404, detail=msg)

    return {"status": "ok", "message": msg, "event_id": event_id, "is_test": is_test_mode}


class LinkpageRequestSchema(BaseModel):
    model: str
    data: dict


@router.post("/linkpage")
def submit_linkpage(payload: LinkpageRequestSchema, db: Session = Depends(get_db),
                    current_user: User = Depends(get_current_user)):
    """Rota legada mantida para compatibilidade retroativa."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        tenant = Tenant(owner_id=current_user.id, name=current_user.name or "Meu projeto", social_handle="")
        db.add(tenant)
        db.commit()
        db.refresh(tenant)

    tenant.linkpage_completed = True
    tenant.linkpage_data = _dump(payload)
    if tenant.lifecycle_stage == "paid":
        tenant.lifecycle_stage = "onboarding_started"
    db.commit()
    return {"status": "success"}


@router.get("/linkpage/stats")
def get_linkpage_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Retorna as métricas de pageviews e cliques para o dashboard do cliente."""
    from database.models import LinkpageEvent
    from sqlalchemy import func

    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Projeto não encontrado.")

    stats = db.query(
        LinkpageEvent.event_type,
        func.count(LinkpageEvent.id).label("count")
    ).filter(LinkpageEvent.tenant_id == tenant.id).group_by(LinkpageEvent.event_type).all()

    result = {
        "pageview": 0,
        "click_whatsapp": 0,
        "click_website": 0,
        "click_instagram": 0
    }

    for row in stats:
        if row.event_type in result:
            result[row.event_type] = row.count

    slug = tenant.published_page_slug or ""
    if not slug and tenant.linkpage_data:
        slug = tenant.linkpage_data.get("data", {}).get("slug", "")

    return {
        "stats": result,
        "slug": slug,
        "page_status": tenant.page_status or "draft"
    }

