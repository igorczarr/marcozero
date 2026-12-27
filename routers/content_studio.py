"""
MARCO ZERO - Rotas da API de Estudio de Conteudo (Briefing §8, §11.3, AC-11).
"""
from datetime import datetime, timezone
import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.marco_zero_models import ContentAsset, LibraryItem
from database.models import User, Tenant
from modules.triangulation import (
    TriangulationEngine,
    evaluate_stepps_and_slop,
)
from modules.triangulation.style_memory_hydration import (
    ensure_style_memory_hydrated,
    record_style_edit_safely,
)

router = APIRouter(prefix="/api/content", tags=["Estúdio de Conteúdo"])
logger = logging.getLogger("marco_zero.content_studio")


class GenerateContentRequest(BaseModel):
    objective: str = "gerar_conversas" # gerar_conversas, quebrar_objecao, provar_metodo, educar
    channel: str = "instagram" # instagram, whatsapp, linkedin, email
    format: str = "carrossel" # carrossel, reels, linha_editorial, plano_conteudo, stories, post
    pillar: str = "Autoridade Técnica"
    target_theme: Optional[str] = None
    library_item_id: Optional[int] = None
    reference_id: Optional[str] = None
    opportunity_id: Optional[int] = None
    scout_item_id: Optional[str] = None
    use_llm: bool = True


class EvaluateSteppsRequest(BaseModel):
    hook: str = ""
    body: str
    cta: str = ""
    has_persona_evidence: bool = True
    has_radar_signal: bool = False


class PieceUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[str] = None # idea, draft, review, approved, published
    hook: Optional[str] = None
    body: Optional[str] = None
    cta: Optional[str] = None
    visual_direction: Optional[str] = None
    hypothesis: Optional[str] = None
    scheduled_at: Optional[str] = None


class PublishRecordRequest(BaseModel):
    published_url: str
    notes: Optional[str] = None


@router.get("/pieces")
def list_content_pieces(
    status_filter: Optional[str] = Query(None, alias="status"),
    channel_filter: Optional[str] = Query(None, alias="channel"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lista as pecas do Estudio de Conteudo do tenant."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    query = db.query(ContentAsset).filter(ContentAsset.tenant_id == tenant.id)
    if status_filter:
        query = query.filter(ContentAsset.status == status_filter)
    if channel_filter:
        query = query.filter(ContentAsset.channel == channel_filter)

    pieces = query.order_by(ContentAsset.created_at.desc()).all()

    # Se ainda nao tem pecas, gera rascunhos iniciais estruturados
    if not pieces and not status_filter:
        seed_piece = ContentAsset(
            tenant_id=tenant.id,
            title="Apresentação da Metodologia e Quebra do Improviso",
            channel="instagram",
            format="carrossel",
            status="draft",
            concept="Mostrar que crescimento autêntico não depende de dancinhas ou truques diários, mas de clareza de posicionamento.",
            angle="Contraste entre amadorismo fragmentado vs. postura autoral com processo.",
            hook="O motivo pelo qual você passa a semana inteira produzindo conteúdo e não vê clientes qualificados no WhatsApp.",
            body=(
                "Slide 1: Você não sofre com falta de ideias. Sofre com fragmentação.\n"
                "Slide 2: Uma técnica num curso, um post isolado na rede, um anúncio sem acompanhamento.\n"
                "Slide 3: Quando você não tem um método transparente, seu cliente sente a insegurança.\n"
                "Slide 4: O nosso trabalho existe exatamente para estruturar sua autoridade e transformar sua presença em vendas conscientes.\n"
                "Slide 5: O próximo passo para quem quer parar de improvisar."
            ),
            cta="Toque no link da nossa bio para conhecer nosso plano e agendar sua sessão de alinhamento.",
            visual_direction="Grid limpo em fundo escuro (#0B101E), tipografia sóbria e destaque em dourado suave.",
            hypothesis="Se demonstrarmos empatia com a fragmentação do empreendedor, atrairemos clientes mais conscientes com menor custo de aquisição.",
            sources_cited=[{"source": "Briefing Marco Zero", "note": "Pilar de Conteúdo e Posicionamento"}]
        )
        db.add(seed_piece)
        db.commit()
        db.refresh(seed_piece)
        pieces = [seed_piece]

    return {
        "total": len(pieces),
        "pieces": [
            {
                "id": p.id,
                "title": p.title,
                "channel": p.channel,
                "format": p.format,
                "status": p.status,
                "concept": p.concept,
                "angle": p.angle,
                "hook": p.hook,
                "body": p.body,
                "cta": p.cta,
                "visual_direction": p.visual_direction,
                "hypothesis": p.hypothesis,
                "sources_cited": p.sources_cited,
                "scheduled_at": p.scheduled_at.isoformat() if p.scheduled_at else None,
                "published_at": p.published_at.isoformat() if p.published_at else None,
                "published_url": p.published_url,
                "created_at": p.created_at.isoformat() if p.created_at else None
            }
            for p in pieces
        ]
    }


@router.get("/triangulation-context")
def get_triangulation_context(
    topic: str = Query("", description="Tema opcional para ranquear referências do Swipe File"),
    objective: str = Query("gerar_conversas"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retorna os insumos reais disponíveis do tenant para a Triangulação (Persona VoC + Radar + Swipe File + Style Memory)."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    engine = TriangulationEngine()
    ctx = engine.gather_context(db=db, tenant=tenant, topic=topic, objective=objective)
    return {
        "tenant_id": tenant.id,
        "niche": ctx["persona"]["niche"],
        "brand_name": ctx["persona"]["brand_name"],
        "persona": ctx["persona"],
        "radar": ctx["radar"],
        "suggested_swipes": [ctx["swipe_primary"]] + ctx["swipe_alternatives"],
        "style_memory": ctx["style_memory"],
    }


@router.get("/style-memory")
def get_style_memory(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retorna o perfil de Memória de Voz (Style Memory) aprendido com as edições do cliente."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")
    return ensure_style_memory_hydrated(db, tenant.id)


@router.post("/evaluate-stepps")
def evaluate_draft_stepps(
    payload: EvaluateSteppsRequest,
    current_user: User = Depends(get_current_user),
):
    """Avalia em tempo real qualquer rascunho em STEPPS (Jonah Berger) e detector anti-AI-slop."""
    return evaluate_stepps_and_slop(
        hook=payload.hook,
        body=payload.body,
        cta=payload.cta,
        has_persona_evidence=payload.has_persona_evidence,
        has_radar_signal=payload.has_radar_signal,
    )


@router.post("/generate")
def generate_structured_content(
    payload: GenerateContentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Executa a Triangulação Real Marco Zero (Persona VoC × Radar Vivo × Swipe File Moldado)
    e retorna peça autoral com Cartão de Raio-X Estratégico, Score STEPPS e Style Memory.
    """
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    ref_id = payload.reference_id
    if not ref_id and payload.library_item_id:
        lib_item = db.query(LibraryItem).filter(LibraryItem.id == payload.library_item_id).first()
        if lib_item and lib_item.title:
            ref_id = lib_item.title

    engine = TriangulationEngine()
    result = engine.generate(
        db=db,
        tenant=tenant,
        format_type=payload.format,
        objective=payload.objective,
        pillar=payload.pillar,
        topic=payload.target_theme or "",
        opportunity_id=payload.opportunity_id,
        scout_item_id=payload.scout_item_id,
        reference_id=ref_id,
        use_llm=payload.use_llm,
    )

    piece = ContentAsset(
        tenant_id=tenant.id,
        title=result["title"],
        channel=payload.channel,
        format=result["format"],
        status="draft",
        concept=result["concept"],
        angle=result["angle"],
        hook=result["hook"],
        body=result["body"],
        cta=result["cta"],
        visual_direction=result["visual_direction"],
        hypothesis=result["hypothesis"],
        sources_cited=result["sources_cited"],
        linked_library_item_id=payload.library_item_id,
        linked_opportunity_id=payload.opportunity_id,
    )
    db.add(piece)
    db.commit()
    db.refresh(piece)

    return {
        "success": True,
        "message": "Peça moldada via Triangulação Marco Zero com Raio-X Estratégico pronta para revisão.",
        "piece": {
            "id": piece.id,
            "title": piece.title,
            "channel": piece.channel,
            "format": piece.format,
            "status": piece.status,
            "concept": piece.concept,
            "angle": piece.angle,
            "hook": piece.hook,
            "body": piece.body,
            "cta": piece.cta,
            "visual_direction": piece.visual_direction,
            "hypothesis": piece.hypothesis,
            "xray": result["xray"],
        }
    }


@router.patch("/pieces/{piece_id}")
def update_content_piece(
    piece_id: int,
    payload: PieceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Atualiza o conteudo do rascunho da peca."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    piece = db.query(ContentAsset).filter(
        ContentAsset.id == piece_id,
        ContentAsset.tenant_id == tenant.id
    ).first()

    if not piece:
        raise HTTPException(status_code=404, detail="Peça não encontrada.")

    previous_body = piece.body or ""
    update_data = payload.model_dump(exclude_unset=True)
    for field, val in update_data.items():
        if val is not None:
            setattr(piece, field, val)

    if payload.body and payload.body.strip() != previous_body.strip() and previous_body.strip():
        existing_sources = list(piece.sources_cited or []) if isinstance(piece.sources_cited, list) else []
        first_meta = dict(existing_sources[0]) if existing_sources and isinstance(existing_sources[0], dict) else {}
        first_meta.setdefault("original_ai_draft", previous_body)
        piece.sources_cited = [first_meta] + existing_sources[1:]

    piece.updated_at = datetime.now(timezone.utc)
    db.commit()

    style_profile = None
    if payload.body and payload.body.strip() != previous_body.strip():
        try:
            style_profile = record_style_edit_safely(
                db,
                tenant.id,
                piece_id=piece.id,
                format_type=piece.format or "post",
                ai_draft=previous_body,
                client_final=payload.body,
                hook_final=piece.hook or "",
            )
        except Exception:
            style_profile = None

    return {
        "success": True,
        "id": piece.id,
        "status": piece.status,
        "style_memory": style_profile,
    }


@router.post("/pieces/{piece_id}/approve")
def approve_content_piece(
    piece_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Aprova a peca formalmente para publicacao (Briefing §8.2: intervencao humana obrigatoria)."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    piece = db.query(ContentAsset).filter(
        ContentAsset.id == piece_id,
        ContentAsset.tenant_id == tenant.id
    ).first()

    if not piece:
        raise HTTPException(status_code=404, detail="Peça não encontrada.")

    piece.status = "approved"
    piece.updated_at = datetime.now(timezone.utc)
    db.commit()

    return {"success": True, "message": "Peça aprovada para publicação!", "id": piece.id}


@router.post("/pieces/{piece_id}/publish-record")
def record_publication(
    piece_id: int,
    payload: PublishRecordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Registra a publicacao manual ou via link externo para auditoria e acompanhamento de experimentos."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    piece = db.query(ContentAsset).filter(
        ContentAsset.id == piece_id,
        ContentAsset.tenant_id == tenant.id
    ).first()

    if not piece:
        raise HTTPException(status_code=404, detail="Peça não encontrada.")

    piece.status = "published"
    piece.published_url = payload.published_url
    piece.published_at = datetime.now(timezone.utc)
    piece.updated_at = datetime.now(timezone.utc)
    db.commit()

    return {"success": True, "message": "Publicação registrada com sucesso!", "id": piece.id, "url": payload.published_url}


class SaveScriptPayload(BaseModel):
    title: str
    format: str = "Reels"
    pillar: Optional[str] = "Autoridade Técnica"
    objective: Optional[str] = "Atrair clientes qualificados"
    hook: str
    body: str
    cta: Optional[str] = ""
    template_name: Optional[str] = "Modelo Autoral"
    reference_id: Optional[str] = None
    original_ai_draft: Optional[str] = None
    xray: Optional[Dict[str, Any]] = None
    status: str = "draft"


@router.post("/save-script")
def save_studio_script(
    payload: SaveScriptPayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Salva diretamente uma peça produzida no Estúdio com o gancho registrado e alimenta a Style Memory."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    clean_hook = payload.hook.strip()
    if not clean_hook:
        lines = [line.strip() for line in payload.body.split("\n") if line.strip()]
        clean_hook = lines[0] if lines else payload.title

    source_entry: Dict[str, Any] = {
        "template": payload.template_name or "Modelo Autoral",
        "reference_id": payload.reference_id,
        "created_in": "Studio",
    }
    if payload.original_ai_draft:
        source_entry["original_ai_draft"] = payload.original_ai_draft
    if payload.xray:
        source_entry["xray"] = payload.xray

    piece = ContentAsset(
        tenant_id=tenant.id,
        title=payload.title,
        channel="instagram",
        format=payload.format.lower(),
        status=payload.status,
        concept=f"{payload.pillar} - {payload.objective}",
        angle="Autoridade fundamentada e clareza de processo",
        hook=clean_hook,
        body=payload.body,
        cta=payload.cta,
        visual_direction="Grid limpo, tipografia editorial e ausência de ruído",
        hypothesis=f"Peça com foco em {payload.pillar} atrairá decisores no {tenant.niche or 'mercado'}.",
        sources_cited=[source_entry]
    )
    db.add(piece)
    db.commit()
    db.refresh(piece)

    # Captura Delta de Edição na Style Memory (Data Moat por marca)
    style_profile = None
    try:
        style_profile = record_style_edit_safely(
            db,
            tenant.id,
            piece_id=piece.id,
            format_type=payload.format.lower(),
            ai_draft=payload.original_ai_draft or payload.body,
            client_final=payload.body,
            hook_final=clean_hook,
        )
    except Exception:
        style_profile = None

    return {
        "success": True,
        "message": "Peça salva no Estúdio com gancho registrado e Style Memory atualizada!",
        "piece_id": piece.id,
        "hook": piece.hook,
        "tracking_code": f"MZ-{piece.id:04d}",
        "style_memory": style_profile,
    }


@router.get("/attribution")
def get_studio_attribution(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Executa a conferência em tempo real com os posts capturados via Apify.
    Posts não originados no Estúdio são rotulados como 'Não Atribuídos' e não entram nas métricas.
    """
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    from modules.analytics.content_attribution import audit_and_reconcile_studio
    return audit_and_reconcile_studio(db, tenant, current_user)


@router.post("/attribution/reconcile")
def force_attribution_reconcile(
    run_apify_live: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Força reprocessamento da conferência, opcionalmente chamando o Apify ao vivo."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    if run_apify_live and tenant.social_handle:
        try:
            from routers.business_memory import run_live_apify_sync
            clean_handle = tenant.social_handle.replace("@", "").strip()
            run_live_apify_sync(clean_handle, current_user, db, True)
            db.refresh(tenant)
        except Exception as e:
            print(f"[RECONCILE APIFY WARNING] {e}")

    from modules.analytics.content_attribution import audit_and_reconcile_studio
    return audit_and_reconcile_studio(db, tenant, current_user)


# =====================================================================
# ESTÚDIO INTEGRADO OVERDELIVERY (GATE 4 PILARES + LINHA EDITORIAL + TEMPLATES + RADAR À ESPREITA)
# =====================================================================

class ApplyTemplateRequest(BaseModel):
    title: str
    format: str = "Reels"
    pillar: str = "Autoridade Técnica"
    content_template_id: str = "carta_01_bifurcacao"
    caption_template_id: str = "legenda_01_contraste"
    swipe_letter_id: Optional[str] = None


class MarkReadyRequest(BaseModel):
    piece_id: Optional[int] = None
    plan_item_id: Optional[int] = None
    editorial_slot_id: Optional[str] = None
    title: str
    format: str = "Reels"
    pillar: str = "Autoridade Técnica"
    objective: Optional[str] = "Gerar autoridade e conversas comerciais"
    content_template_id: str = "carta_01_bifurcacao"
    content_template_name: Optional[str] = None
    caption_template_id: str = "legenda_01_contraste"
    caption_template_name: Optional[str] = None
    swipe_letter_label: Optional[str] = None
    swipe_letter_id: Optional[str] = None
    claim_ids: Optional[List[str]] = None
    cep_code: Optional[str] = None
    script_blocks: List[Dict[str, Any]] = []
    assembled_script: str
    caption_hook: str
    assembled_caption: str
    cta: Optional[str] = ""


@router.get("/studio-workspace")
def get_studio_workspace(
    cadence: str = Query("crescimento_5x", description="essencial_3x | crescimento_5x | autoridade_7x"),
    tenant_id: Optional[int] = Query(None, description="ID do cliente/workspace ativo (Modo Agência)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Retorna o estado completo do Estúdio Integrado Marco Zero:
    - Gate de pré-requisitos (Formulário preenchido + Estudo dos 4 Pilares entregue).
    - DNA dos 4 Pilares (Persona, Mercado, Branding/Inimigo Comum, Estratégia/Copy).
    - Linha Editorial pré-montada peça a peça (60% Marca / 40% Vendas).
    - Catálogo de Templates 50/50 (Reels, Carrossel, Post, Stories) e Templates de Legenda do Swipe File.
    - Peças atualmente "À Espreita" aguardando detecção de publicação.
    """
    from modules.studio import (
        CAPTION_TEMPLATES_META,
        CONTENT_TEMPLATES_META,
        build_prebuilt_editorial_line,
        extract_study_dna_and_gate,
    )
    from routers.studio_calendar import resolve_authorized_tenant

    tenant = resolve_authorized_tenant(db, current_user, tenant_id=tenant_id)

    gate_and_dna = extract_study_dna_and_gate(db, tenant, current_user)
    dna = gate_and_dna["dna"]

    existing_pieces = (
        db.query(ContentAsset)
        .filter(ContentAsset.tenant_id == tenant.id)
        .order_by(ContentAsset.updated_at.desc())
        .all()
    )

    editorial_line = build_prebuilt_editorial_line(
        dna=dna,
        cadence=cadence,
        existing_pieces=existing_pieces,
    )

    watching_pieces = []
    for p in existing_pieces:
        if (p.status or "").lower() == "ready_monitoring":
            sources = p.sources_cited if isinstance(p.sources_cited, list) else []
            meta_src = next((s for s in sources if isinstance(s, dict)), {})
            watching_pieces.append({
                "id": p.id,
                "tracking_code": f"MZ-{p.id:04d}",
                "title": p.title,
                "format": p.format or "Reels",
                "watched_hook": meta_src.get("watched_caption_hook") or p.hook or "",
                "content_template": meta_src.get("template") or "Swipe File",
                "caption_template": meta_src.get("caption_template_name") or "Legenda Swipe",
                "editorial_slot_id": meta_src.get("editorial_slot_id"),
                "marked_ready_at": meta_src.get("marked_ready_at") or (p.updated_at.isoformat() if p.updated_at else None),
                "assembled_script": p.body or "",
                "assembled_caption": meta_src.get("caption_text") or "",
            })

    from modules.prisma_engine.swipe_selector import select_swipe

    return {
        "studio_unlocked": gate_and_dna["studio_unlocked"],
        "prisma_ready": gate_and_dna["prisma_ready"],
        "prisma_readiness": gate_and_dna.get("prisma_readiness"),
        "is_staff": gate_and_dna["is_staff"],
        "prerequisites": gate_and_dna["prerequisites"],
        "cadence": cadence,
        "study_dna": dna,
        "dna_provenance": gate_and_dna.get("dna_provenance"),
        "editorial_line": editorial_line,
        "content_templates": CONTENT_TEMPLATES_META,
        "caption_templates": CAPTION_TEMPLATES_META,
        "swipe_highlights": select_swipe(dna, limit=80),
        "watching_pieces": watching_pieces,
    }


@router.get("/transpose-swipe")
def transpose_swipe_letter_for_client(
    letter_id: str = Query(..., description="ID da carta do Swipe File (ex: db-3556 ou 3556)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Transpõe qualquer carta do Swipe File para os 4 Pilares do Estudo PRISMA do cliente
    (Mercado, Persona, Branding e Estratégia). Exige que o Estudo PRISMA esteja pronto.
    """
    from modules.studio import (
        extract_study_dna_and_gate,
        get_swipe_highlights,
        transpose_swipe_to_prisma_dna,
    )

    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    gate_and_dna = extract_study_dna_and_gate(db, tenant, current_user)
    dna = gate_and_dna["dna"]

    target_id = str(letter_id).strip()
    matched_letter = None
    for sw in get_swipe_highlights(dna["niche"], limit=100):
        if sw["id"] == target_id or str(sw.get("db_id")) == target_id.replace("db-", ""):
            matched_letter = sw
            break

    if not matched_letter:
        raise HTTPException(status_code=404, detail="Carta do Swipe File não encontrada.")

    return transpose_swipe_to_prisma_dna(matched_letter, gate_and_dna)


@router.post("/apply-template")
def apply_studio_template(
    payload: ApplyTemplateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Aplica um Template 50/50 de Conteúdo + um Template de Legenda do Swipe File
    cruzando os 4 Pilares do Estudo do cliente e a Carta Curada em 3 Módulos selecionada.
    """
    from modules.studio import (
        extract_study_dna_and_gate,
        render_caption_template,
        render_content_template_blocks,
        transpose_swipe_to_prisma_dna,
    )

    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    gate_and_dna = extract_study_dna_and_gate(db, tenant, current_user)
    if not gate_and_dna["studio_unlocked"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=gate_and_dna["prerequisites"]["missing_message"]
            or "Complete os Dados do Negócio em 'Meu Negócio' para liberar o Estúdio.",
        )

    from modules.prisma_engine.flags import is_prisma_enabled
    from modules.prisma_engine.swipe_selector import select_swipe

    dna = gate_and_dna["dna"]
    ranked_swipes = select_swipe(dna, objective=payload.pillar, limit=100)
    swipe_override = None
    if payload.swipe_letter_id:
        target_id = str(payload.swipe_letter_id).strip()
        for sw in ranked_swipes:
            if sw["id"] == target_id or str(sw.get("db_id")) == target_id.replace("db-", ""):
                swipe_override = sw
                break
    elif ranked_swipes:
        swipe_override = ranked_swipes[0]

    if is_prisma_enabled():
        from modules.prisma_engine.claims import select_claims_for_studio_piece
        tested_claims = select_claims_for_studio_piece(
            db,
            tenant.id,
            pillar=payload.pillar,
            topic_hint=payload.title,
        )
    else:
        tested_claims = []

    content_rendered = render_content_template_blocks(
        template_id=payload.content_template_id,
        dna=dna,
        topic=payload.title,
        format_name=payload.format,
        pillar=payload.pillar,
        swipe_override=swipe_override if payload.swipe_letter_id else None,
    )
    if payload.swipe_letter_id and swipe_override and content_rendered.get("curated_dossier"):
        content_rendered["curated_dossier"]["prisma_transposition"] = transpose_swipe_to_prisma_dna(
            swipe_override, gate_and_dna
        )
    why_swipe = (swipe_override or {}).get("why_selected") or (
        f"Template '{payload.content_template_id}' selecionado para o pilar '{payload.pillar}'."
    )
    content_rendered["claim_ids"] = tested_claims
    content_rendered["why_swipe_selected"] = why_swipe
    if swipe_override:
        content_rendered["selected_swipe_id"] = swipe_override.get("id")
        content_rendered["persona_fit_score"] = swipe_override.get("persona_fit_score")

    caption_rendered = render_caption_template(
        caption_template_id=payload.caption_template_id,
        dna=dna,
        topic=payload.title,
        pillar=payload.pillar,
        swipe_override=swipe_override if payload.swipe_letter_id else None,
    )

    return {
        "success": True,
        "claim_ids": tested_claims,
        "why_swipe_selected": why_swipe,
        "content": content_rendered,
        "caption": caption_rendered,
    }


@router.post("/mark-ready")
def mark_content_ready_and_watch(
    payload: MarkReadyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Marca a peça como 'Conteúdo Pronto' e coloca o Radar Marco Zero 'À Espreita',
    aguardando a publicação no perfil para atribuir e rastrear resultados automaticamente.
    """
    from modules.studio import extract_study_dna_and_gate

    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    gate_and_dna = extract_study_dna_and_gate(db, tenant, current_user)
    if not gate_and_dna["studio_unlocked"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Estúdio bloqueado até a conclusão do Formulário do Negócio e do Estudo Completo.",
        )

    now_iso = datetime.now(timezone.utc).isoformat()
    watched_caption_hook = (
        payload.caption_hook.strip()
        or (payload.assembled_caption.strip().splitlines()[0] if payload.assembled_caption.strip() else "")
        or payload.title.strip()
    )

    from database.marco_zero_models import LibraryUsageRecord
    from modules.prisma_engine.flags import is_prisma_enabled

    linked_item = None
    if payload.plan_item_id is not None:
        from database.studio_v3_models import StudioPlanItem
        linked_item = (
            db.query(StudioPlanItem)
            .filter(StudioPlanItem.id == payload.plan_item_id, StudioPlanItem.tenant_id == tenant.id)
            .first()
        )

    fallback_claims = []
    if is_prisma_enabled() and not (payload.claim_ids or (linked_item and linked_item.claim_ids)):
        from modules.prisma_engine.claims import select_claims_for_studio_piece
        fallback_claims = select_claims_for_studio_piece(db, tenant.id, pillar=payload.pillar, topic_hint=payload.title)

    resolved_claims = list(
        payload.claim_ids
        or (linked_item.claim_ids if linked_item and linked_item.claim_ids else [])
        or fallback_claims
    )
    resolved_cep = payload.cep_code or (linked_item.cep_code if linked_item else None)
    resolved_swipe_id = (
        payload.swipe_letter_id
        or (f"db-{linked_item.swipe_library_item_id}" if linked_item and linked_item.swipe_library_item_id else None)
        or payload.content_template_id
    )
    resolved_lib_int_id: Optional[int] = linked_item.swipe_library_item_id if linked_item else None
    if resolved_lib_int_id is None and resolved_swipe_id and str(resolved_swipe_id).startswith("db-"):
        raw_num = str(resolved_swipe_id).replace("db-", "").strip()
        if raw_num.isdigit():
            resolved_lib_int_id = int(raw_num)

    source_meta = {
        "created_in": "Studio_Integrated_v2",
        "monitoring_state": "watching",
        "marked_ready_at": now_iso,
        "editorial_slot_id": payload.editorial_slot_id,
        "claim_ids": resolved_claims,
        "cep_code": resolved_cep,
        "swipe_item_id": resolved_swipe_id,
        "content_template_id": payload.content_template_id,
        "template": payload.content_template_name or payload.swipe_letter_label or payload.content_template_id,
        "caption_template_id": payload.caption_template_id,
        "caption_template_name": payload.caption_template_name or payload.caption_template_id,
        "watched_caption_hook": watched_caption_hook,
        "caption_text": payload.assembled_caption,
        "script_blocks": payload.script_blocks,
    }

    piece: Optional[ContentAsset] = None
    if payload.piece_id:
        piece = (
            db.query(ContentAsset)
            .filter(ContentAsset.id == payload.piece_id, ContentAsset.tenant_id == tenant.id)
            .first()
        )

    if piece:
        piece.title = payload.title
        piece.format = payload.format
        piece.status = "ready_monitoring"
        if payload.plan_item_id is not None:
            piece.plan_item_id = payload.plan_item_id
        piece.concept = f"{payload.pillar} · {payload.objective or ''}".strip(" ·")
        piece.hook = watched_caption_hook
        piece.body = payload.assembled_script
        piece.cta = payload.cta or ""
        piece.sources_cited = [source_meta]
        piece.claim_ids = resolved_claims
        piece.cep_code = resolved_cep
        piece.swipe_item_id = str(resolved_swipe_id) if resolved_swipe_id else None
        if resolved_lib_int_id is not None:
            piece.linked_library_item_id = resolved_lib_int_id
        piece.updated_at = datetime.now(timezone.utc)
    else:
        piece = ContentAsset(
            tenant_id=tenant.id,
            plan_item_id=payload.plan_item_id,
            linked_library_item_id=resolved_lib_int_id,
            claim_ids=resolved_claims,
            cep_code=resolved_cep,
            swipe_item_id=str(resolved_swipe_id) if resolved_swipe_id else None,
            title=payload.title,
            channel="instagram",
            format=payload.format,
            status="ready_monitoring",
            concept=f"{payload.pillar} · {payload.objective or ''}".strip(" ·"),
            angle=f"Template {payload.swipe_letter_label or payload.content_template_id}",
            hook=watched_caption_hook,
            body=payload.assembled_script,
            cta=payload.cta or "",
            visual_direction="Identidade Autoral Marco Zero · Estrutura Swipe File + Moldagem",
            hypothesis=f"Peça integrada ao Estudo 4 Pilares ({payload.pillar}) testando claims {resolved_claims}.",
            sources_cited=[source_meta],
        )
        db.add(piece)
        db.flush()

    if resolved_lib_int_id is not None:
        db.add(
            LibraryUsageRecord(
                tenant_id=tenant.id,
                library_item_id=resolved_lib_int_id,
                used_in_type="content",
                used_in_id=piece.id,
                claim_ids=resolved_claims,
                cep_code=resolved_cep,
            )
        )

    if linked_item is not None:
        linked_item.status = "ready_monitoring"
        linked_item.title = payload.title
        if not linked_item.claim_ids and resolved_claims:
            linked_item.claim_ids = resolved_claims

    db.commit()
    db.refresh(piece)

    # Registra na Style Memory para o motor aprender continuamente o estilo autoral do cliente
    try:
        record_style_edit_safely(
            db,
            tenant.id,
            piece_id=piece.id,
            format_type=(payload.format or "reels").lower(),
            ai_draft=payload.assembled_script,
            client_final=payload.assembled_script,
            hook_final=watched_caption_hook,
        )
    except Exception as exc:
        logger.warning("Falha ao atualizar StyleMemory em ready-monitoring: %s", exc)

    return {
        "success": True,
        "status": "ready_monitoring",
        "piece_id": piece.id,
        "claim_ids": piece.claim_ids or [],
        "cep_code": piece.cep_code,
        "swipe_item_id": piece.swipe_item_id,
        "tracking_code": f"MZ-{piece.id:04d}",
        "watched_hook": watched_caption_hook,
        "message": (
            f"Conteúdo marcado como pronto ({f'MZ-{piece.id:04d}'}). "
            "Monitoramento ativado: assim que você publicar mantendo esta 1ª linha da legenda, "
            "o sistema registrará os resultados automaticamente."
        ),
    }
