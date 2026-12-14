"""
MARCO ZERO - Router da Comunidade Soberana & Market de Networking.

1. Feed Exclusivo:
   - Publicacao restrita a administradores, gestores e colaboradores credenciados.
   - Audiencia interage curtindo (like), salvando (save) e comentando (comments).
2. Market & Networking:
   - Membros publicam servicos (offering), demandas de contratacao (hiring) e parcerias (partnership).
   - Conexao direta e propostas registradas no banco de dados.
"""
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from database.connection import engine
from database.models import Base, ClientBriefing, Tenant, User
from modules.billing.access import require_active_access, require_feature
from database.marco_zero_models import (
    CommunityComment,
    CommunityMarketInquiry,
    CommunityMarketListing,
    CommunityPost,
    CommunityReaction,
)

router = APIRouter(
    prefix="/api/community",
    tags=["Comunidade & Market Marco Zero"],
    dependencies=[Depends(require_active_access)],
)

PRIVILEGED_ROLES = {"admin", "gestor", "colaborador", "superadmin", "team"}
PRIVILEGED_EMAILS = {
    "admin@vrtice.com.br",
    "igor@vrtice.com.br",
    "gestor@vrtice.com.br",
    "colaborador@vrtice.com.br",
    "contato@vrtice.com.br",
}

_TABLES_ENSURED = False


def _ensure_tables_and_seed(db: Session) -> None:
    global _TABLES_ENSURED
    if not _TABLES_ENSURED:
        try:
            Base.metadata.create_all(bind=engine)
            _TABLES_ENSURED = True
        except Exception as e:
            print(f"[COMMUNITY] Aviso ao criar tabelas: {e}")

    # Se nao houver nenhuma publicacao oficial no Feed Exclusivo, cria os comunicados fundacionais da Direcao Vrtice
    try:
        if db.query(CommunityPost).count() == 0:
            admin_user = (
                db.query(User)
                .filter((User.role.in_(list(PRIVILEGED_ROLES))) | (User.email.in_(list(PRIVILEGED_EMAILS))))
                .first()
                or db.query(User).order_by(User.id.asc()).first()
            )
            if admin_user:
                p1 = CommunityPost(
                    author_id=admin_user.id,
                    author_name="Igor · Direção Vrtice",
                    author_role_badge="Direção Executiva Vrtice",
                    category="Tese & Estratégia",
                    title="Ordem gera progresso: Como extrair o máximo da sua Trilha no Marco Zero",
                    body=(
                        "Bem-vindo à Comunidade Oficial do Marco Zero.\n\n"
                        "Este espaço foi desenhado com uma regra clara: aqui não há ruído. Apenas estrategistas e colaboradores credenciados da Vrtice publicam neste feed principal, trazendo análises táticas de posicionamento, dissecações reais de funis, ajustes de oferta e diretrizes práticas para o seu negócio.\n\n"
                        "Como usar este ambiente:\n"
                        "1. Salve os conteúdos estratégicos que se aplicam diretamente à etapa atual da sua missão.\n"
                        "2. Utilize os comentários de cada publicação para discutir a aplicação prática no seu nicho.\n"
                        "3. Acesse a aba 'Market & Networking' para oferecer seus serviços aos demais membros da elite Marco Zero ou contratar especialistas validados da nossa base."
                    ),
                    is_pinned=True,
                )
                p2 = CommunityPost(
                    author_id=admin_user.id,
                    author_name="Equipe Estratégica Vrtice",
                    author_role_badge="Colaborador Credenciado",
                    category="Análise de Funil",
                    title="A regra da 1ª linha da legenda: Por que auditamos seus ganchos pelo início",
                    body=(
                        "Nos testes conduzidos pela Vrtice, mais de 74% da retenção e da conversão em chamadas qualificadas no Direct/WhatsApp nascem na primeira frase do conteúdo.\n\n"
                        "Quando você vincula um roteiro da Biblioteca à sua missão da semana, garanta que a primeira linha da legenda no Instagram ataque frontalmente a objeção oculta ou o sintoma diário do seu comprador ideal. Salve este post para consultar antes da sua próxima publicação."
                    ),
                    is_pinned=False,
                )
                db.add_all([p1, p2])
                db.commit()
    except Exception as e:
        db.rollback()
        print(f"[COMMUNITY] Aviso ao inicializar posts: {e}")


def _is_privileged(user: User) -> bool:
    role = (getattr(user, "role", None) or "").strip().lower()
    email = (getattr(user, "email", None) or "").strip().lower()
    if role in PRIVILEGED_ROLES or email in PRIVILEGED_EMAILS:
        return True
    if getattr(user, "is_totp_enabled", False):
        return True
    if any( email.startswith(prefix) for prefix in ("admin@", "gestor@", "equipe@", "suporte@", "igor@") ):
        return True
    return False


def _resolve_member_identity(db: Session, user: User) -> Dict[str, str]:
    """Busca no banco os dados reais do membro (nome, marca, nicho, @instagram e whatsapp)."""
    tenant = db.query(Tenant).filter(Tenant.owner_id == user.id).first()
    briefing = (
        db.query(ClientBriefing).filter(ClientBriefing.tenant_id == tenant.id).first()
        if tenant
        else None
    )
    raw = (briefing.raw_data or {}) if briefing and isinstance(briefing.raw_data, dict) else {}
    bp = (raw.get("business_profile") or {}) if isinstance(raw.get("business_profile"), dict) else {}
    ans = (briefing.answers or {}) if briefing and isinstance(briefing.answers, dict) else {}
    ident = (ans.get("identificacao") or {}) if isinstance(ans.get("identificacao"), dict) else {}

    founder_name = (
        bp.get("founder_name")
        or ident.get("expert_name")
        or getattr(user, "name", None)
        or (tenant.name if tenant else None)
        or user.email.split("@")[0].capitalize()
    )
    brand_name = (
        bp.get("brand_name")
        or raw.get("project_name")
        or ident.get("project_name")
        or (tenant.name if tenant else None)
        or founder_name
    )
    niche = (
        bp.get("niche")
        or raw.get("niche")
        or (tenant.niche if tenant else None)
        or "Negócios & Especialidades"
    )
    ig = (
        bp.get("instagram_handle")
        or raw.get("expert_instagram")
        or (tenant.social_handle if tenant else None)
        or ""
    )
    whatsapp = bp.get("whatsapp") or ""

    role_badge = "Direção Vrtice" if _is_privileged(user) else f"Fundador · {brand_name}"

    return {
        "tenant_id": tenant.id if tenant else None,
        "author_name": str(founder_name).strip(),
        "brand_name": str(brand_name).strip(),
        "niche": str(niche).strip(),
        "instagram_handle": str(ig).strip(),
        "whatsapp": str(whatsapp).strip(),
        "role_badge": role_badge,
    }


# --------------------------------------------------------------------------- Schemas
class CommunityPostCreate(BaseModel):
    title: str
    body: str
    category: str = "Tese & Estratégia"
    media_url: Optional[str] = None
    is_pinned: bool = False
    author_role_badge: Optional[str] = None


class CommunityReactPayload(BaseModel):
    reaction_type: str  # 'like' | 'save'


class CommunityCommentCreate(BaseModel):
    content: str


class MarketListingCreate(BaseModel):
    listing_type: str = "offering"  # 'offering' | 'hiring' | 'partnership'
    category: str = "Consultoria & Gestão"
    title: str
    description: str
    deliverables: Optional[str] = ""
    price_label: str = "Sob consulta"
    whatsapp_contact: Optional[str] = ""
    portfolio_url: Optional[str] = ""


class MarketInquiryCreate(BaseModel):
    message: str
    sender_contact: Optional[str] = ""


class MarketInquiryStatusUpdate(BaseModel):
    status: str  # 'accepted' | 'archived'


# --------------------------------------------------------------------------- Feed Exclusivo
@router.get("/feed")
def get_community_feed(
    category: Optional[str] = Query(None),
    saved_only: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Lista os conteudos exclusivos da comunidade com contadores de curtidas, salvamentos e comentarios."""
    _ensure_tables_and_seed(db)
    identity = _resolve_member_identity(db, current_user)
    can_publish = _is_privileged(current_user)

    q = db.query(CommunityPost)
    if category and category != "Todos":
        q = q.filter(CommunityPost.category == category)

    posts = q.order_by(CommunityPost.is_pinned.desc(), CommunityPost.created_at.desc()).all()

    result_posts = []
    for p in posts:
        likes = [r for r in p.reactions if r.reaction_type == "like"]
        saves = [r for r in p.reactions if r.reaction_type == "save"]
        liked_by_me = any(r.user_id == current_user.id for r in likes)
        saved_by_me = any(r.user_id == current_user.id for r in saves)

        if saved_only and not saved_by_me:
            continue

        comments_sorted = sorted(p.comments, key=lambda c: c.created_at or datetime.min.replace(tzinfo=timezone.utc))
        result_posts.append({
            "id": p.id,
            "author_id": p.author_id,
            "author_name": p.author_name,
            "author_role_badge": p.author_role_badge,
            "category": p.category,
            "title": p.title,
            "body": p.body,
            "media_url": p.media_url,
            "is_pinned": p.is_pinned,
            "created_at": p.created_at.isoformat() if p.created_at else None,
            "likes_count": len(likes),
            "saves_count": len(saves),
            "comments_count": len(comments_sorted),
            "liked_by_me": liked_by_me,
            "saved_by_me": saved_by_me,
            "comments": [
                {
                    "id": c.id,
                    "user_id": c.user_id,
                    "author_name": c.author_name,
                    "author_brand": c.author_brand,
                    "author_role": c.author_role,
                    "content": c.content,
                    "created_at": c.created_at.isoformat() if c.created_at else None,
                    "can_delete": c.user_id == current_user.id or can_publish,
                }
                for c in comments_sorted
            ],
        })

    return {
        "can_publish_exclusive": can_publish,
        "member": identity,
        "posts": result_posts,
    }


@router.post("/posts", dependencies=[Depends(require_feature("community_write"))])
def create_exclusive_post(
    payload: CommunityPostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Publica conteudo exclusivo na Comunidade (restrito a Admin, Gestor ou Colaborador credenciado)."""
    _ensure_tables_and_seed(db)
    if not _is_privileged(current_user):
        raise HTTPException(
            status_code=403,
            detail="Apenas administradores, gestores ou colaboradores credenciados podem publicar conteúdos no Feed Exclusivo.",
        )

    title = payload.title.strip()
    body = payload.body.strip()
    if not title or not body:
        raise HTTPException(status_code=400, detail="Título e conteúdo são obrigatórios.")

    identity = _resolve_member_identity(db, current_user)
    badge = (payload.author_role_badge or "").strip() or "Direção Executiva Vrtice"

    post = CommunityPost(
        author_id=current_user.id,
        author_name=f"{identity['author_name']} · Vrtice",
        author_role_badge=badge,
        category=payload.category or "Tese & Estratégia",
        title=title,
        body=body,
        media_url=(payload.media_url or "").strip() or None,
        is_pinned=bool(payload.is_pinned),
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return {"success": True, "post_id": post.id}


@router.delete("/posts/{post_id}", dependencies=[Depends(require_feature("community_write"))])
def delete_exclusive_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not _is_privileged(current_user):
        raise HTTPException(status_code=403, detail="Sem permissão para remover publicações oficiais.")
    post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Publicação não encontrada.")
    db.delete(post)
    db.commit()
    return {"success": True}


@router.post("/posts/{post_id}/react", dependencies=[Depends(require_feature("community_write"))])
def toggle_post_reaction(
    post_id: int,
    payload: CommunityReactPayload,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Alterna curtida ('like') ou salvamento ('save') de um membro em um conteudo exclusivo."""
    rtype = payload.reaction_type.strip().lower()
    if rtype not in ("like", "save"):
        raise HTTPException(status_code=400, detail="Tipo de reação inválido. Use 'like' ou 'save'.")

    post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Publicação não encontrada.")

    existing = (
        db.query(CommunityReaction)
        .filter(
            CommunityReaction.post_id == post_id,
            CommunityReaction.user_id == current_user.id,
            CommunityReaction.reaction_type == rtype,
        )
        .first()
    )
    if existing:
        db.delete(existing)
        active = False
    else:
        db.add(CommunityReaction(post_id=post_id, user_id=current_user.id, reaction_type=rtype))
        active = True

    db.commit()

    likes_count = (
        db.query(CommunityReaction)
        .filter(CommunityReaction.post_id == post_id, CommunityReaction.reaction_type == "like")
        .count()
    )
    saves_count = (
        db.query(CommunityReaction)
        .filter(CommunityReaction.post_id == post_id, CommunityReaction.reaction_type == "save")
        .count()
    )
    return {
        "success": True,
        "reaction_type": rtype,
        "active": active,
        "likes_count": likes_count,
        "saves_count": saves_count,
    }


@router.post("/posts/{post_id}/comments", dependencies=[Depends(require_feature("community_write"))])
def add_post_comment(
    post_id: int,
    payload: CommunityCommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Adiciona um comentario da audiencia em um conteudo exclusivo."""
    text = payload.content.strip()
    if not text:
        raise HTTPException(status_code=400, detail="O comentário não pode estar vazio.")

    post = db.query(CommunityPost).filter(CommunityPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Publicação não encontrada.")

    identity = _resolve_member_identity(db, current_user)
    role_label = "Equipe Vrtice" if _is_privileged(current_user) else identity["niche"]

    comment = CommunityComment(
        post_id=post_id,
        user_id=current_user.id,
        author_name=identity["author_name"],
        author_brand=identity["brand_name"],
        author_role=role_label,
        content=text,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)

    return {
        "id": comment.id,
        "user_id": comment.user_id,
        "author_name": comment.author_name,
        "author_brand": comment.author_brand,
        "author_role": comment.author_role,
        "content": comment.content,
        "created_at": comment.created_at.isoformat() if comment.created_at else None,
        "can_delete": True,
    }


@router.delete("/comments/{comment_id}", dependencies=[Depends(require_feature("community_write"))])
def delete_post_comment(
    comment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    comment = db.query(CommunityComment).filter(CommunityComment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Comentário não encontrado.")
    if comment.user_id != current_user.id and not _is_privileged(current_user):
        raise HTTPException(status_code=403, detail="Sem permissão para excluir este comentário.")
    db.delete(comment)
    db.commit()
    return {"success": True}


# --------------------------------------------------------------------------- Market & Networking
@router.get("/market")
def list_market_listings(
    listing_type: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Lista oportunidades de servicos, contratacoes e networking entre os membros do Marco Zero."""
    _ensure_tables_and_seed(db)
    identity = _resolve_member_identity(db, current_user)

    q = db.query(CommunityMarketListing).filter(CommunityMarketListing.status == "active")
    if listing_type and listing_type != "all":
        q = q.filter(CommunityMarketListing.listing_type == listing_type)
    if category and category != "Todas":
        q = q.filter(CommunityMarketListing.category == category)
    if search and search.strip():
        term = f"%{search.strip()}%"
        q = q.filter(
            (CommunityMarketListing.title.ilike(term))
            | (CommunityMarketListing.description.ilike(term))
            | (CommunityMarketListing.brand_name.ilike(term))
            | (CommunityMarketListing.author_name.ilike(term))
        )

    rows = q.order_by(CommunityMarketListing.created_at.desc()).all()

    # Propostas recebidas nos anuncios do usuario logado
    my_listing_ids = [
        r.id
        for r in db.query(CommunityMarketListing)
        .filter(CommunityMarketListing.user_id == current_user.id)
        .all()
    ]
    received_inquiries = []
    if my_listing_ids:
        inq_rows = (
            db.query(CommunityMarketInquiry)
            .filter(CommunityMarketInquiry.listing_id.in_(my_listing_ids))
            .order_by(CommunityMarketInquiry.created_at.desc())
            .all()
        )
        for inq in inq_rows:
            received_inquiries.append({
                "id": inq.id,
                "listing_id": inq.listing_id,
                "listing_title": inq.listing.title if inq.listing else "Anúncio",
                "sender_name": inq.sender_name,
                "sender_brand": inq.sender_brand,
                "sender_contact": inq.sender_contact,
                "message": inq.message,
                "status": inq.status,
                "created_at": inq.created_at.isoformat() if inq.created_at else None,
            })

    sent_inquiries = [
        {
            "id": inq.id,
            "listing_id": inq.listing_id,
            "listing_title": inq.listing.title if inq.listing else "Anúncio",
            "target_brand": inq.listing.brand_name if inq.listing else "",
            "message": inq.message,
            "status": inq.status,
            "created_at": inq.created_at.isoformat() if inq.created_at else None,
        }
        for inq in db.query(CommunityMarketInquiry)
        .filter(CommunityMarketInquiry.sender_id == current_user.id)
        .order_by(CommunityMarketInquiry.created_at.desc())
        .all()
    ]

    return {
        "member": identity,
        "listings": [
            {
                "id": r.id,
                "user_id": r.user_id,
                "author_name": r.author_name,
                "brand_name": r.brand_name,
                "author_niche": r.author_niche,
                "instagram_handle": r.instagram_handle,
                "listing_type": r.listing_type,
                "category": r.category,
                "title": r.title,
                "description": r.description,
                "deliverables": r.deliverables,
                "price_label": r.price_label,
                "whatsapp_contact": r.whatsapp_contact,
                "portfolio_url": r.portfolio_url,
                "inquiries_count": len(r.inquiries),
                "is_mine": r.user_id == current_user.id or _is_privileged(current_user),
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
        "inquiries_received": received_inquiries,
        "inquiries_sent": sent_inquiries,
    }


@router.post("/market", dependencies=[Depends(require_feature("community_write"))])
def create_market_listing(
    payload: MarketListingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Publica um servico, vaga/demanda de contratacao ou oportunidade de parceria no Market."""
    _ensure_tables_and_seed(db)
    title = payload.title.strip()
    desc = payload.description.strip()
    if not title or not desc:
        raise HTTPException(status_code=400, detail="Título e descrição são obrigatórios.")

    ltype = payload.listing_type.strip().lower()
    if ltype not in ("offering", "hiring", "partnership"):
        ltype = "offering"

    identity = _resolve_member_identity(db, current_user)
    listing = CommunityMarketListing(
        user_id=current_user.id,
        tenant_id=identity["tenant_id"],
        author_name=identity["author_name"],
        brand_name=identity["brand_name"],
        author_niche=identity["niche"],
        instagram_handle=identity["instagram_handle"],
        listing_type=ltype,
        category=payload.category or "Consultoria & Gestão",
        title=title,
        description=desc,
        deliverables=(payload.deliverables or "").strip() or None,
        price_label=(payload.price_label or "Sob consulta").strip(),
        whatsapp_contact=(payload.whatsapp_contact or identity["whatsapp"] or "").strip() or None,
        portfolio_url=(payload.portfolio_url or "").strip() or None,
        status="active",
    )
    db.add(listing)
    db.commit()
    db.refresh(listing)
    return {"success": True, "listing_id": listing.id}


@router.delete("/market/{listing_id}", dependencies=[Depends(require_feature("community_write"))])
def delete_market_listing(
    listing_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    listing = db.query(CommunityMarketListing).filter(CommunityMarketListing.id == listing_id).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Anúncio não encontrado.")
    if listing.user_id != current_user.id and not _is_privileged(current_user):
        raise HTTPException(status_code=403, detail="Sem permissão para remover este anúncio.")
    db.delete(listing)
    db.commit()
    return {"success": True}


@router.post("/market/{listing_id}/inquire", dependencies=[Depends(require_feature("community_write"))])
def send_market_inquiry(
    listing_id: int,
    payload: MarketInquiryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Envia proposta de contratacao ou conexao de networking para o autor de um anuncio no Market."""
    listing = db.query(CommunityMarketListing).filter(CommunityMarketListing.id == listing_id).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Anúncio não encontrado.")

    msg = payload.message.strip()
    if not msg:
        raise HTTPException(status_code=400, detail="Escreva uma mensagem apresentando sua demanda ou proposta.")

    identity = _resolve_member_identity(db, current_user)
    contact = (payload.sender_contact or identity["whatsapp"] or identity["instagram_handle"] or current_user.email).strip()

    inquiry = CommunityMarketInquiry(
        listing_id=listing.id,
        sender_id=current_user.id,
        sender_name=identity["author_name"],
        sender_brand=identity["brand_name"],
        sender_contact=contact,
        message=msg,
        status="pending",
    )
    db.add(inquiry)
    db.commit()
    db.refresh(inquiry)
    return {"success": True, "inquiry_id": inquiry.id}


@router.patch("/market/inquiries/{inquiry_id}", dependencies=[Depends(require_feature("community_write"))])
def update_market_inquiry_status(
    inquiry_id: int,
    payload: MarketInquiryStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    inquiry = db.query(CommunityMarketInquiry).filter(CommunityMarketInquiry.id == inquiry_id).first()
    if not inquiry or not inquiry.listing:
        raise HTTPException(status_code=404, detail="Proposta não encontrada.")
    if inquiry.listing.user_id != current_user.id and not _is_privileged(current_user):
        raise HTTPException(status_code=403, detail="Sem permissão para alterar esta proposta.")
    if payload.status in ("pending", "accepted", "archived"):
        inquiry.status = payload.status
        db.commit()
    return {"success": True, "status": inquiry.status}
