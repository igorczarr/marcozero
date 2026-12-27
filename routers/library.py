"""
MARCO ZERO - Rotas da API de Biblioteca Permanente (Briefing §6, §11.3, AC-06, AC-07, AC-08).
"""
import json
import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import or_, func, text

from api.dependencies import get_current_user, get_db
from database.marco_zero_models import LibraryItem, LibraryAsset, LibraryUsageRecord, ContentAsset, LibraryItemStudy
from sqlalchemy.orm import joinedload
from database.models import User, Tenant
from modules.billing.access import resolve_access
from modules.swipefile.curated_reader import serialize_curated_item

router = APIRouter(prefix="/api/library", tags=["Biblioteca Permanente"])

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST_PATH = os.path.join(BASE_DIR, "database", "library_manifest.json")
SWIPE_LIMITED_SAMPLE_QUOTA = 20  # Assinatura Comum: 20 amostras essenciais do acervo global


def _get_limited_unlocked_global_ids(db: Session, quota: int = SWIPE_LIMITED_SAMPLE_QUOTA) -> set:
    """Retorna de forma determinística os IDs das cartas curadas liberadas para a Assinatura Comum."""
    curated_rows = (
        db.query(LibraryItem.id)
        .filter(
            LibraryItem.tenant_id.is_(None),
            LibraryItem.is_active.is_(True),
            LibraryItem.study.has(),
        )
        .order_by(LibraryItem.id.asc())
        .limit(quota)
        .all()
    )
    if len(curated_rows) >= quota:
        return {r[0] for r in curated_rows}
    rows = (
        db.query(LibraryItem.id)
        .filter(LibraryItem.tenant_id.is_(None), LibraryItem.is_active.is_(True))
        .order_by(LibraryItem.category.asc(), LibraryItem.title.asc(), LibraryItem.id.asc())
        .limit(quota)
        .all()
    )
    return {r[0] for r in curated_rows} | {r[0] for r in rows}


class CloneItemRequest(BaseModel):
    destination_type: str = "content" # 'content' ou 'task'
    custom_title: Optional[str] = None


class UpsertStudyRequest(BaseModel):
    study_text: str
    practical_implementation: Optional[str] = None
    title: Optional[str] = None
    actionable_steps: List[str] = []
    key_takeaways: List[str] = []
    framework_breakdown: Dict[str, Any] = {}
    target_niches: List[str] = []
    metadata: Dict[str, Any] = {}


class CreateLibraryItemRequest(BaseModel):
    title: str
    category: str = "Hall da Fama"
    item_type: str = "letter"
    description: Optional[str] = None
    body_text: str
    tags: List[str] = []
    original_author: Optional[str] = None
    source_url: Optional[str] = None
    # Campos estruturados do Modelo de 3 Módulos (Atualização de Cartas)
    niche: Optional[str] = None
    product_type: Optional[str] = None
    offer_type: Optional[str] = None
    awareness_level: Optional[str] = None
    framework: Optional[str] = None
    primary_emotion: Optional[str] = None
    big_idea: Optional[str] = None
    hook: Optional[str] = None
    unique_mechanism: Optional[str] = None
    unique_mechanism_type: Optional[str] = None
    big_idea_type: Optional[str] = None
    study_title: Optional[str] = None
    study_text: Optional[str] = None  # MÓDULO 2 — Debriefing Estratégico
    practical_implementation: Optional[str] = None  # MÓDULO 3 — Ganchos, Templates e Aplicação
    actionable_steps: List[str] = []
    key_takeaways: List[str] = []
    target_niches: List[str] = []
    framework_breakdown: Dict[str, Any] = {}
    letter_number: Optional[int] = None
    study_number: Optional[int] = None
    is_global_curated: bool = False


@router.post("/items")
def create_library_item(
    payload: CreateLibraryItemRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Salva uma nova carta/dossiê no Swipe File seguindo o modelo de 3 Módulos
    (Módulo 1: Carta Original, Módulo 2: Debriefing Estratégico, Módulo 3: Ganchos, Templates e Aplicação).
    """
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant and not payload.is_global_curated:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    is_staff = (current_user.role or "").lower() in {"admin", "analyst", "manager", "gestor"}
    target_tenant_id = None if (payload.is_global_curated and is_staff) else (tenant.id if tenant else None)

    meta_json: Dict[str, Any] = {
        "author": payload.original_author or (tenant.name if tenant else "Marco Zero"),
        "original_author": payload.original_author or (tenant.name if tenant else "Marco Zero"),
        "niche": payload.niche or (tenant.niche if tenant else "Negócios & Copywriting"),
        "product_type": payload.product_type or "Carta de Vendas & Estrutura Autoral",
        "offer_type": payload.offer_type or "Front-End / Core Offer",
        "awareness_level": payload.awareness_level or "Problem Aware / Solution Aware",
        "framework": payload.framework or "Arquitetura Clássica 50/50",
        "primary_emotion": payload.primary_emotion or "Ambição & Clareza Estratégica",
        "big_idea": payload.big_idea or payload.description or payload.title,
        "hook": payload.hook or payload.big_idea or payload.title,
        "unique_mechanism": payload.unique_mechanism or payload.framework or "Mecanismo Autoral",
        "unique_mechanism_type": payload.unique_mechanism_type or "Desmistificação Tática",
        "big_idea_type": payload.big_idea_type or "Oportunidade Oculta",
        "key_lessons": payload.key_takeaways or [],
        "letter_number": payload.letter_number,
    }
    if payload.study_text:
        meta_json["commented_study"] = payload.study_text.strip()
    if payload.practical_implementation:
        meta_json["practical_implementation"] = payload.practical_implementation.strip()

    # Garante sincronia das sequences do PostgreSQL caso cartas tenham sido importadas com IDs explícitos
    try:
        db.execute(
            text(
                "SELECT setval(pg_get_serial_sequence('library_items', 'id'), "
                "COALESCE((SELECT MAX(id) FROM library_items), 1), true)"
            )
        )
        db.execute(
            text(
                "SELECT setval(pg_get_serial_sequence('library_item_studies', 'id'), "
                "COALESCE((SELECT MAX(id) FROM library_item_studies), 1), true)"
            )
        )
    except Exception:
        pass

    item = LibraryItem(
        tenant_id=target_tenant_id,
        title=payload.title.strip(),
        category=payload.category.strip() or "Hall da Fama",
        item_type=payload.item_type or "letter",
        description=payload.description or payload.big_idea or payload.title.strip(),
        body_text=payload.body_text.strip(),
        tags=payload.tags or [],
        original_author=payload.original_author or (tenant.name if tenant else "Marco Zero"),
        rights_status="curated_internal" if target_tenant_id is None else "tenant_saved",
        source_url=payload.source_url,
        metadata_json=meta_json,
        is_active=True
    )
    db.add(item)
    db.flush()

    # Cria o registro em LibraryItemStudy (Módulo 2 + Módulo 3 + Framework Breakdown)
    study_body = (payload.study_text or payload.description or payload.big_idea or payload.body_text).strip()
    study = LibraryItemStudy(
        library_item_id=item.id,
        title=payload.study_title or f"Estudo — {item.title}",
        study_text=study_body,
        practical_implementation=(payload.practical_implementation or "").strip() or None,
        actionable_steps=payload.actionable_steps or [],
        key_takeaways=payload.key_takeaways or [],
        framework_breakdown=payload.framework_breakdown or {
            "nome": meta_json["framework"],
            "pilar_1": meta_json["big_idea"],
            "pilar_2": meta_json["unique_mechanism"],
        },
        target_niches=payload.target_niches or ([meta_json["niche"]] if meta_json.get("niche") else []),
        metadata_json={
            "author": item.original_author,
            "letter_number": payload.letter_number,
            "study_number": payload.study_number,
        },
    )
    db.add(study)
    db.flush()
    meta_json["study_id"] = study.id
    item.metadata_json = meta_json

    db.commit()
    db.refresh(item)
    return {
        "success": True,
        "id": item.id,
        "study_id": study.id,
        "title": item.title,
        "category": item.category,
        "item": serialize_curated_item(item, is_locked=False, access_mode="full"),
        "message": "Carta e Dossiê em 3 Módulos salvos com sucesso no Swipe File!"
    }


@router.get("/items")
def list_library_items(
    q: Optional[str] = Query(None, description="Busca textual em título, corpo, categoria ou tags"),
    category: Optional[str] = Query(None, description="Filtro por categoria"),
    item_type: Optional[str] = Query(None, description="Filtro por tipo: letter, swipe, template, study"),
    curated_only: bool = Query(True, description="Filtra o acervo global para exibir apenas as cartas curadas com dossiê de 3 módulos"),
    sort_by: Optional[str] = Query(None, description="Ordenação opcional: study_fit"),
    limit: int = Query(500, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna as cartas curadas em 3 Módulos da biblioteca global e os ativos salvos pelo tenant."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    tenant_id = tenant.id if tenant else None

    if curated_only:
        ownership_clause = or_(
            (LibraryItem.tenant_id.is_(None) & LibraryItem.study.has()),
            LibraryItem.tenant_id == tenant_id,
        )
    else:
        ownership_clause = or_(
            LibraryItem.tenant_id.is_(None),
            LibraryItem.tenant_id == tenant_id,
        )

    query = db.query(LibraryItem).filter(
        ownership_clause,
        LibraryItem.is_active.is_(True),
    )

    if category:
        query = query.filter(LibraryItem.category == category)

    if item_type:
        query = query.filter(LibraryItem.item_type == item_type)

    if q:
        term = f"%{q}%"
        query = query.filter(
            or_(
                LibraryItem.title.ilike(term),
                LibraryItem.category.ilike(term),
                LibraryItem.description.ilike(term),
                LibraryItem.body_text.ilike(term),
            )
        )

    total = query.count()
    items = (
        query.options(joinedload(LibraryItem.study))
        .order_by(LibraryItem.id.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    access = resolve_access(db, current_user)
    has_full_library = access.has("library_full")
    has_limited_library = access.has("library_limited")
    unlocked_limited_ids = (
        _get_limited_unlocked_global_ids(db)
        if (has_limited_library and not has_full_library)
        else set()
    )
    access_mode = "full" if has_full_library else ("limited" if has_limited_library else "trial")

    items_res = []
    for it in items:
        is_global = (it.tenant_id is None)
        if not is_global or has_full_library:
            is_locked = False
        elif has_limited_library:
            is_locked = it.id not in unlocked_limited_ids
        else:
            is_locked = True

        items_res.append(
            serialize_curated_item(
                it,
                is_locked=is_locked,
                access_mode=access_mode,
                limited_quota=SWIPE_LIMITED_SAMPLE_QUOTA,
            )
        )

    if tenant_id:
        try:
            from modules.prisma_engine.flags import is_prisma_enabled
            if is_prisma_enabled():
                from modules.prisma_engine.swipe_selector import compute_library_study_fit
                items_res = compute_library_study_fit(db, tenant_id=tenant_id, serialized_items=items_res)
                if sort_by == "study_fit":
                    items_res.sort(
                        key=lambda x: int((x.get("study_fit") or {}).get("fit_score_pct") or 0),
                        reverse=True,
                    )
        except Exception:
            pass

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_full_access": has_full_library,
        "access_mode": access_mode,
        "unlocked_global_quota": None if has_full_library else (SWIPE_LIMITED_SAMPLE_QUOTA if has_limited_library else 0),
        "items": items_res
    }


@router.get("/items/{item_id}")
def get_library_item_details(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna o conteudo integral e metadados de uma carta ou swipe file."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    tenant_id = tenant.id if tenant else None

    item = (
        db.query(LibraryItem)
        .options(joinedload(LibraryItem.study))
        .filter(
            LibraryItem.id == item_id,
            or_(
                LibraryItem.tenant_id.is_(None),
                LibraryItem.tenant_id == tenant_id
            ),
            LibraryItem.is_active.is_(True)
        )
        .first()
    )

    if not item:
        raise HTTPException(status_code=404, detail="Ativo da biblioteca não encontrado.")

    access = resolve_access(db, current_user)
    has_full_library = access.has("library_full")
    has_limited_library = access.has("library_limited")
    is_global = (item.tenant_id is None)
    if not is_global or has_full_library:
        is_locked = False
    elif has_limited_library:
        is_locked = item.id not in _get_limited_unlocked_global_ids(db)
    else:
        is_locked = True

    access_mode = "full" if has_full_library else ("limited" if has_limited_library else "trial")
    serialized = serialize_curated_item(
        item,
        is_locked=is_locked,
        access_mode=access_mode,
        limited_quota=SWIPE_LIMITED_SAMPLE_QUOTA,
    )
    if tenant_id:
        try:
            from modules.prisma_engine.flags import is_prisma_enabled
            if is_prisma_enabled():
                from modules.prisma_engine.swipe_selector import compute_library_study_fit
                enriched = compute_library_study_fit(db, tenant_id=tenant_id, serialized_items=[serialized])
                if enriched:
                    serialized = enriched[0]
        except Exception:
            pass
    assets = (
        []
        if is_locked
        else db.query(LibraryAsset).filter(LibraryAsset.library_item_id == item.id).all()
    )

    return {
        **serialized,
        "body_text": serialized["module_1_letter"],
        "study": {
            "id": item.study.id,
            "title": item.study.title,
            "study_text": serialized["module_2_debriefing"],
            "practical_implementation": serialized["module_3_application"],
            "actionable_steps": serialized["actionable_steps"],
            "key_takeaways": serialized["key_takeaways"],
            "framework_breakdown": serialized["framework_breakdown"],
            "framework_stages": serialized["framework_stages"],
            "target_niches": serialized["target_niches"],
        } if item.study else None,
        "assets": [
            {
                "id": a.id,
                "original_filename": a.original_filename,
                "file_path": a.file_path,
                "byte_size": a.byte_size,
                "sha256": a.sha256,
                "mime_type": a.mime_type,
                "extraction_status": a.extraction_status
            }
            for a in assets
        ],
    }


@router.post("/items/{item_id}/study")
@router.put("/items/{item_id}/study")
def upsert_library_item_study(
    item_id: int,
    payload: UpsertStudyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Salva ou atualiza o estudo comentado e implementacao pratica de uma carta/ativo."""
    item = db.query(LibraryItem).filter(LibraryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item da biblioteca não encontrado.")

    study = db.query(LibraryItemStudy).filter(LibraryItemStudy.library_item_id == item_id).first()
    if not study:
        study = LibraryItemStudy(
            library_item_id=item_id,
            title=payload.title or f"Estudo: {item.title}",
            study_text=payload.study_text.strip(),
            practical_implementation=payload.practical_implementation.strip() if payload.practical_implementation else None,
            actionable_steps=payload.actionable_steps or [],
            key_takeaways=payload.key_takeaways or [],
            framework_breakdown=payload.framework_breakdown or {},
            target_niches=payload.target_niches or [],
            metadata_json=payload.metadata or {}
        )
        db.add(study)
    else:
        if payload.title:
            study.title = payload.title
        study.study_text = payload.study_text.strip()
        if payload.practical_implementation is not None:
            study.practical_implementation = payload.practical_implementation.strip()
        if payload.actionable_steps:
            study.actionable_steps = payload.actionable_steps
        if payload.key_takeaways:
            study.key_takeaways = payload.key_takeaways
        if payload.framework_breakdown:
            study.framework_breakdown = payload.framework_breakdown
        if payload.target_niches:
            study.target_niches = payload.target_niches
        if payload.metadata:
            study.metadata_json = payload.metadata
        study.updated_at = datetime.now(timezone.utc)

    # Espelho no metadata_json para resiliencia e alta performance
    meta = dict(item.metadata_json or {})
    meta["commented_study"] = payload.study_text.strip()
    if payload.practical_implementation:
        meta["practical_implementation"] = payload.practical_implementation.strip()
    item.metadata_json = meta

    db.commit()
    db.refresh(study)
    return {
        "success": True,
        "study_id": study.id,
        "library_item_id": item.id,
        "message": "Estudo comentado e guia de implementação prática salvos com sucesso!"
    }


@router.get("/categories")
def list_categories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lista as categorias com o total de ativos disponiveis."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    tenant_id = tenant.id if tenant else None

    results = db.query(
        LibraryItem.category,
        func.count(LibraryItem.id).label("count")
    ).filter(
        or_(
            LibraryItem.tenant_id.is_(None),
            LibraryItem.tenant_id == tenant_id
        ),
        LibraryItem.is_active.is_(True)
    ).group_by(LibraryItem.category).order_by(LibraryItem.category.asc()).all()

    return {
        "categories": [
            {"name": r[0], "count": r[1]}
            for r in results
        ]
    }


@router.post("/items/{item_id}/clone")
def clone_library_item(
    item_id: int,
    payload: CloneItemRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Clona ou referencia uma carta/swipe da biblioteca como novo rascunho de conteudo,
    registrando o LibraryUsageRecord sem sobrescrever o original (Briefing §6.2, §6.3).
    """
    tenant = db.query(Tenant).filter(Tenant.owner_id == current_user.id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não encontrado.")

    item = db.query(LibraryItem).filter(
        LibraryItem.id == item_id,
        or_(
            LibraryItem.tenant_id.is_(None),
            LibraryItem.tenant_id == tenant.id
        )
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Ativo da biblioteca não encontrado.")

    access = resolve_access(db, current_user)
    is_global = item.tenant_id is None
    if is_global and not access.has("library_full"):
        can_clone_limited = access.has("library_limited") and (item.id in _get_limited_unlocked_global_ids(db))
        if not can_clone_limited:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=(
                    "Clonagem do acervo integral de 526+ Swipe Files é exclusiva do Pacote Anual de Consultoria Marco Zero. "
                    f"Assinantes de software podem clonar as {SWIPE_LIMITED_SAMPLE_QUOTA} amostras essenciais e seus próprios swipes salvos."
                ),
            )

    from modules.prisma_engine.flags import is_prisma_enabled
    if is_prisma_enabled():
        from modules.prisma_engine.claims import select_claims_for_studio_piece
        cloned_claims = select_claims_for_studio_piece(db, tenant.id, pillar=item.category or "", topic_hint=item.title or "")
    else:
        cloned_claims = []

    created_id = None
    created_type = payload.destination_type

    if payload.destination_type == "content":
        content_piece = ContentAsset(
            tenant_id=tenant.id,
            title=payload.custom_title or f"Rascunho derivado: {item.title}",
            channel="instagram",
            format="carrossel",
            status="draft",
            concept=f"Inspirado na referência da biblioteca '{item.title}' (Categoria: {item.category}).",
            angle="Adaptação autoral dos princípios para o nicho.",
            hook="O que ninguém te conta sobre este ponto cego do mercado...",
            body=item.body_text[:2000] if len(item.body_text) > 100 else item.body_text,
            cta="Toque no link da bio para entender nossa metodologia completa.",
            visual_direction="Estilo sóbrio com tipografia clássica e contraste refinado.",
            hypothesis="Usar a estrutura argumentativa desta referência aumentará a retenção e o clique no link.",
            sources_cited=[{"title": item.title, "category": item.category, "url": item.source_url or "", "claim_ids": cloned_claims}],
            linked_library_item_id=item.id,
            claim_ids=cloned_claims,
            swipe_item_id=f"db-{item.id}",
        )
        db.add(content_piece)
        db.flush()
        created_id = content_piece.id

    # Registra o histórico de uso vinculado aos claims do estudo
    usage = LibraryUsageRecord(
        tenant_id=tenant.id,
        library_item_id=item.id,
        used_in_type=created_type,
        used_in_id=created_id,
        claim_ids=cloned_claims,
    )
    db.add(usage)
    db.commit()

    return {
        "success": True,
        "message": f"Ativo clonado com sucesso para {created_type}.",
        "created_id": created_id,
        "library_item_id": item.id
    }


@router.get("/public-stats")
def get_public_library_stats():
    """Retorna a contagem verificada do Swipe File para consumo transparente pela Landing Page."""
    from modules.library.manifest import get_verified_swipe_counts

    counts = get_verified_swipe_counts(db=None)
    return {
        "verified_floor": counts["public_verified_floor"],
        "indexed_vector_sources": counts["indexed_vector_sources"],
        "manifest_files": counts["manifest_files"],
        "curated_blueprints": counts["curated_blueprints"],
    }


@router.get("/manifest")
def get_library_manifest_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retorna o manifesto de inventario auditavel do acervo."""
    from modules.library.manifest import get_verified_swipe_counts

    counts = get_verified_swipe_counts(db=db)
    if os.path.exists(MANIFEST_PATH):
        with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
            return {
                "product": data.get("product"),
                "version": data.get("version"),
                "total_files": data.get("total_files"),
                "total_bytes": data.get("total_bytes"),
                "total_mb": round(data.get("total_bytes", 0) / (1024 * 1024), 2),
                "generated_at": data.get("generated_at"),
                "indexed_vector_sources": counts["indexed_vector_sources"],
                "curated_blueprints": counts["curated_blueprints"],
                "db_active_global_items": counts["db_active_global_items"],
                "public_verified_floor": counts["public_verified_floor"],
                "first_5_samples": data.get("items", [])[:5]
            }

    total_db = db.query(LibraryAsset).count()
    return {
        "status": "manifest_file_pending",
        "total_assets_db": total_db,
        **counts,
    }
