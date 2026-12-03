"""
MARCO ZERO - Motor de Atribuição e Conferência Estúdio <-> Apify (Briefing §8, §9).

Regra de Negócio:
1. Rastreia publicações pela primeira linha da legenda (o gancho).
2. Publicações feitas fora do Estúdio (sem template/gancho registrado)
   são marcadas como 'Não Atribuídas' e NÃO são contabilizadas no desempenho do Estúdio.
3. Mede em tempo real o engajamento, curtidas, comentários e alcance dos materiais oficiais.
"""
import re
import unicodedata
from difflib import SequenceMatcher
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session
from sqlalchemy import desc

from database.models import Tenant, User, Post, PostSnapshot
from database.marco_zero_models import ContentAsset


def normalize_text(text: str) -> str:
    """Normaliza texto para conferência: remove acentos, pontuações, emojis e espaços extras."""
    if not text:
        return ""
    # Remove acentos
    nfkd = unicodedata.normalize("NFKD", text)
    ascii_text = nfkd.encode("ASCII", "ignore").decode("utf-8")
    # Converte para minúsculas
    lowered = ascii_text.lower()
    # Remove caracteres especiais e pontuações
    cleaned = re.sub(r"[^\w\s]", " ", lowered)
    return " ".join(cleaned.split())


def extract_first_line(text: str) -> str:
    """Extrai a primeira linha não vazia do texto (o gancho da legenda)."""
    if not text:
        return ""
    lines = [line.strip() for line in str(text).split("\n") if line.strip()]
    return lines[0] if lines else ""


def calculate_similarity(s1: str, s2: str) -> float:
    """Calcula a similaridade entre duas strings normalizadas."""
    if not s1 or not s2:
        return 0.0
    if s1 == s2:
        return 1.0
    # Se um contém o outro e tem tamanho representativo
    if (s1 in s2 or s2 in s1) and min(len(s1), len(s2)) >= 12:
        return 0.95
    return SequenceMatcher(None, s1, s2).ratio()


def match_post_to_pieces(
    post: Dict[str, Any],
    pieces: List[ContentAsset],
    min_confidence: float = 0.65
) -> Optional[Tuple[ContentAsset, str, float]]:
    """
    Tenta casar um post do Instagram com as peças criadas no Estúdio.
    Prioridades:
    1. Gancho / Primeira Linha da legenda
    2. Código de rastreio (ex: MZ-0104 ou #MZ-0104)
    3. Shortcode / URL oficial
    """
    caption = post.get("caption") or ""
    post_url = post.get("url") or ""
    post_shortcode = post.get("shortcode") or post.get("id") or ""
    first_line = extract_first_line(caption)
    norm_first_line = normalize_text(first_line)

    # 1. Matching por Gancho / Primeira Linha (Roteiro OU 1ª linha da Legenda rastreada)
    if norm_first_line:
        best_piece = None
        best_score = 0.0
        for piece in pieces:
            candidate_hooks = []
            if piece.hook:
                candidate_hooks.append(piece.hook)
            sources = piece.sources_cited if isinstance(piece.sources_cited, list) else []
            for s in sources:
                if isinstance(s, dict):
                    if s.get("watched_caption_hook"):
                        candidate_hooks.append(str(s["watched_caption_hook"]))
                    if s.get("caption_text"):
                        cap_first = extract_first_line(str(s["caption_text"]))
                        if cap_first:
                            candidate_hooks.append(cap_first)
            if not candidate_hooks and piece.title:
                candidate_hooks.append(extract_first_line(piece.title))

            for raw_hook in candidate_hooks:
                norm_hook = normalize_text(raw_hook)
                if not norm_hook:
                    continue
                score = calculate_similarity(norm_first_line, norm_hook)
                if score > best_score:
                    best_score = score
                    best_piece = piece

        if best_piece and best_score >= min_confidence:
            return (best_piece, "hook_match", best_score)

    # 2. Matching por Código de Rastreio na legenda
    norm_caption = caption.upper()
    for piece in pieces:
        code_tag = f"MZ-{piece.id:04d}"
        if code_tag in norm_caption:
            return (piece, "tracking_code", 1.0)

    # 3. Matching por URL / Shortcode
    if post_shortcode:
        for piece in pieces:
            if piece.published_url and post_shortcode in piece.published_url:
                return (piece, "url_match", 1.0)

    return None


def audit_and_reconcile_studio(
    db: Session,
    tenant: Tenant,
    current_user: User
) -> Dict[str, Any]:
    """
    Executa a conferência em tempo real dos posts capturados via Apify
    com os materiais criados no Estúdio.
    """
    pieces = db.query(ContentAsset).filter(ContentAsset.tenant_id == tenant.id).all()

    # Coleta posts do Instagram salvos
    raw_posts: List[Dict[str, Any]] = []

    # 1. Da linkpage_data (armazenamento recente do Apify)
    if tenant.linkpage_data and isinstance(tenant.linkpage_data, dict):
        ig_real = tenant.linkpage_data.get("instagram_real", {})
        recent = ig_real.get("recent_posts", [])
        if isinstance(recent, list):
            raw_posts.extend(recent)

    # 2. Da tabela física de posts se houver
    if tenant.social_handle:
        handle = tenant.social_handle.replace("@", "").strip()
        candidates = [handle, f"@{handle}"]
        db_posts = (
            db.query(Post)
            .filter(Post.username.in_(candidates))
            .order_by(desc(Post.published_at))
            .limit(15)
            .all()
        )
        existing_shortcodes = {p.get("shortcode") for p in raw_posts if p.get("shortcode")}
        for p in db_posts:
            if p.shortcode and p.shortcode not in existing_shortcodes:
                snap = (
                    db.query(PostSnapshot)
                    .filter(PostSnapshot.post_shortcode == p.shortcode)
                    .order_by(desc(PostSnapshot.date))
                    .first()
                )
                raw_posts.append({
                    "shortcode": p.shortcode,
                    "url": p.url or f"https://www.instagram.com/p/{p.shortcode}/",
                    "caption": p.caption or "",
                    "likes": int(snap.likes or 0) if snap else 0,
                    "comments": int(snap.comments or 0) if snap else 0,
                    "media_type": p.media_type or "Post",
                    "published_at": p.published_at.isoformat() if p.published_at else "",
                })

    # Classificação e Atribuição
    audit_items = []
    attributed_posts = []
    unattributed_posts = []

    attributed_likes = 0
    attributed_comments = 0
    performance_by_template: Dict[str, Dict[str, Any]] = {}
    claim_feedback_updates: List[Dict[str, Any]] = []

    for post in raw_posts:
        match_result = match_post_to_pieces(post, pieces)
        caption = post.get("caption") or ""
        first_line = extract_first_line(caption)
        likes = int(post.get("likes") or post.get("likesCount") or 0)
        comments = int(post.get("comments") or post.get("commentsCount") or 0)

        if match_result:
            piece, method, score = match_result
            attributed_posts.append(post)
            attributed_likes += likes
            attributed_comments += comments

            # Atualiza o ContentAsset com a URL real e status se necessário
            if piece.status != "published":
                piece.status = "published"
                piece.published_url = post.get("url") or piece.published_url
                piece.updated_at = datetime.now(timezone.utc)

            # Loop fechado PRISMA v3 (S1): publicação atribuída atualiza confiança dos claims vinculados
            piece_claims = list(piece.claim_ids or [])
            if not piece_claims and isinstance(piece.sources_cited, list):
                for s_meta in piece.sources_cited:
                    if isinstance(s_meta, dict) and s_meta.get("claim_ids"):
                        piece_claims = list(s_meta["claim_ids"])
                        break
            if piece_claims:
                from modules.prisma_engine.claims import record_claim_telemetry_feedback
                sc_id = str(post.get("shortcode") or post.get("id") or piece.id)
                total_inter = float(likes + comments)
                fb_upd = record_claim_telemetry_feedback(
                    db,
                    tenant_id=tenant.id,
                    claim_refs=piece_claims,
                    metric="interactions",
                    value=total_inter,
                    baseline_value=0.0,
                    content_asset_id=piece.id,
                    plan_item_id=piece.plan_item_id,
                    source="instagram_attribution",
                    observation_window="post_snapshot",
                    dedupe_key=f"ig_attr:{piece.id}:{sc_id}:{int(total_inter)}",
                )
                claim_feedback_updates.extend(fb_upd)

            template_name = piece.format or "Carrossel"
            if template_name not in performance_by_template:
                performance_by_template[template_name] = {
                    "template": template_name,
                    "posts_count": 0,
                    "total_likes": 0,
                    "total_comments": 0
                }
            performance_by_template[template_name]["posts_count"] += 1
            performance_by_template[template_name]["total_likes"] += likes
            performance_by_template[template_name]["total_comments"] += comments

            audit_items.append({
                "shortcode": post.get("shortcode") or post.get("id"),
                "url": post.get("url"),
                "first_line_hook": first_line,
                "likes": likes,
                "comments": comments,
                "media_type": post.get("media_type") or "Post",
                "published_at": post.get("published_at") or post.get("timestamp"),
                "is_attributed": True,
                "status_label": "Atribuído ao Estúdio",
                "matched_piece_id": piece.id,
                "matched_piece_title": piece.title,
                "matched_hook": piece.hook,
                "match_method": method,
                "confidence_score": round(score, 2),
            })
        else:
            # Post NÃO foi produzido no Estúdio -> Não atribuído
            unattributed_posts.append(post)
            audit_items.append({
                "shortcode": post.get("shortcode") or post.get("id"),
                "url": post.get("url"),
                "first_line_hook": first_line,
                "likes": likes,
                "comments": comments,
                "media_type": post.get("media_type") or "Post",
                "published_at": post.get("published_at") or post.get("timestamp"),
                "is_attributed": False,
                "status_label": "Publicação Avulsa (Não Contabilizada)",
                "matched_piece_id": None,
                "matched_piece_title": None,
                "matched_hook": None,
                "match_method": None,
                "confidence_score": 0.0,
            })

    db.commit()

    total_audited = len(raw_posts)
    total_attributed = len(attributed_posts)
    attribution_rate = round((total_attributed / total_audited * 100), 1) if total_audited > 0 else 0.0

    template_breakdown = []
    for t_name, data in performance_by_template.items():
        cnt = data["posts_count"]
        template_breakdown.append({
            "template": t_name,
            "posts_count": cnt,
            "total_likes": data["total_likes"],
            "total_comments": data["total_comments"],
            "avg_likes": round(data["total_likes"] / cnt, 1) if cnt else 0.0,
            "avg_comments": round(data["total_comments"] / cnt, 1) if cnt else 0.0,
        })

    # Coleta peças marcadas como "Conteúdo Pronto" que estão À Espreita aguardando publicação
    watching_pieces: List[Dict[str, Any]] = []
    for piece in pieces:
        if (piece.status or "").lower() == "ready_monitoring":
            sources = piece.sources_cited if isinstance(piece.sources_cited, list) else []
            meta_src = next((s for s in sources if isinstance(s, dict)), {})
            watching_pieces.append({
                "id": piece.id,
                "tracking_code": f"MZ-{piece.id:04d}",
                "title": piece.title,
                "format": piece.format or "Reels",
                "watched_hook": meta_src.get("watched_caption_hook") or piece.hook or "",
                "content_template": meta_src.get("template") or "Template Swipe File",
                "caption_template": meta_src.get("caption_template_name") or "Legenda Swipe File",
                "editorial_slot_id": meta_src.get("editorial_slot_id"),
                "marked_ready_at": meta_src.get("marked_ready_at") or (piece.updated_at.isoformat() if piece.updated_at else None),
                "surveillance_status": "À espreita · aguardando publicação no perfil",
            })

    return {
        "summary": {
            "total_studio_pieces": len(pieces),
            "watching_count": len(watching_pieces),
            "audited_posts_total": total_audited,
            "attributed_posts_count": total_attributed,
            "unattributed_posts_count": len(unattributed_posts),
            "attribution_rate_percent": attribution_rate,
        },
        "watching_pieces": watching_pieces,
        "performance": {
            "attributed_likes": attributed_likes,
            "attributed_comments": attributed_comments,
            "total_interactions": attributed_likes + attributed_comments,
            "template_breakdown": template_breakdown,
        },
        "audit_items": audit_items,
        "claim_feedback_updates": claim_feedback_updates,
        "policy": "Apenas publicações originadas no Estúdio com template e gancho reconhecidos compõem as métricas de desempenho.",
        "verified_at": datetime.now(timezone.utc).isoformat()
    }
