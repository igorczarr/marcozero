"""MARCO ZERO — Hidratação híbrida e proteção contra cold-start da `StyleMemoryStore`."""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Set

from sqlalchemy.orm import Session

from database.copywriter_models import CopywriterFeedback, CopywriterMessage
from database.marco_zero_models import ContentAsset
from modules.triangulation.style_memory import StyleMemoryStore

_ACTIVE_ASSET_STATUSES = ("draft", "review", "approved", "ready_monitoring", "published")


def _extract_asset_original_draft(asset: ContentAsset) -> str:
    """Extrai o rascunho base da IA preservado em `sources_cited[0]` ou faz fallback seguro."""
    meta: Dict[str, Any] = {}
    if isinstance(asset.sources_cited, list) and asset.sources_cited and isinstance(asset.sources_cited[0], dict):
        meta = asset.sources_cited[0]

    raw_draft = meta.get("original_ai_draft")
    if isinstance(raw_draft, str) and raw_draft.strip():
        return raw_draft.strip()

    snap = meta.get("olavo_formula_snapshot")
    if isinstance(snap, dict):
        orig_blocks = snap.get("original_blocks")
        if isinstance(orig_blocks, list) and orig_blocks:
            joined = "\n\n".join(
                f"[{idx + 1}. {blk.get('tag', 'Bloco')}]\n{str(blk.get('content', '')).strip()}"
                for idx, blk in enumerate(orig_blocks)
                if isinstance(blk, dict)
            ).strip()
            if joined:
                return joined
        orig_hook = snap.get("original_hook")
        if isinstance(orig_hook, str) and orig_hook.strip():
            return orig_hook.strip()

    return (asset.body or "").strip()


def ensure_style_memory_hydrated(
    db: Session,
    tenant_id: int,
    style_store: Optional[StyleMemoryStore] = None,
    *,
    exclude_piece_ids: Optional[Set[Any]] = None,
) -> Dict[str, Any]:
    """
    Re-hidrata o `StyleMemoryStore` a partir de `copywriter_feedbacks` + `content_assets`
    quando o arquivo local `tenant_{id}.json` ainda não existir (ex.: redeploy no Render).
    """
    store = style_store or StyleMemoryStore()
    if store.has_local_state(tenant_id):
        return store.get_profile(tenant_id)

    excluded = set(exclude_piece_ids or ())
    merged: List[Dict[str, Any]] = []

    fb_rows = (
        db.query(CopywriterFeedback, CopywriterMessage)
        .join(CopywriterMessage, CopywriterMessage.id == CopywriterFeedback.message_id)
        .filter(
            CopywriterFeedback.tenant_id == tenant_id,
            CopywriterFeedback.verdict.in_(["approved", "edited"]),
        )
        .order_by(CopywriterFeedback.id.desc())
        .limit(40)
        .all()
    )
    for fb, msg in fb_rows:
        pid = f"cw_msg_{msg.id}"
        if pid in excluded:
            continue
        hook_final = ""
        if isinstance(msg.structured_piece_json, dict):
            hook_final = str(msg.structured_piece_json.get("hook") or "")
        final_text = (fb.edited_copy or "").strip() or (
            f"{msg.content}\n{fb.user_diff_notes}".strip() if fb.user_diff_notes else (msg.content or "")
        )
        if not final_text.strip():
            continue
        merged.append(
            {
                "piece_id": pid,
                "format_type": msg.format_requested or "reels",
                "ai_draft": msg.content or "",
                "client_final": final_text,
                "hook_final": hook_final,
                "recorded_at": fb.created_at.isoformat() if fb.created_at else None,
            }
        )

    asset_rows = (
        db.query(ContentAsset)
        .filter(
            ContentAsset.tenant_id == tenant_id,
            ContentAsset.body.isnot(None),
            ContentAsset.status.in_(_ACTIVE_ASSET_STATUSES),
        )
        .order_by(ContentAsset.updated_at.desc(), ContentAsset.id.desc())
        .limit(40)
        .all()
    )
    for asset in asset_rows:
        if asset.id in excluded:
            continue
        final_body = (asset.body or "").strip()
        if not final_body:
            continue
        ts = asset.updated_at or asset.created_at
        merged.append(
            {
                "piece_id": asset.id,
                "format_type": asset.format or "reels",
                "ai_draft": _extract_asset_original_draft(asset),
                "client_final": final_body,
                "hook_final": (asset.hook or "").strip(),
                "recorded_at": ts.isoformat() if ts else None,
            }
        )

    if not merged:
        return store.get_profile(tenant_id)

    merged.sort(key=lambda rec: str(rec.get("recorded_at") or ""))
    return store.rehydrate_from_records(tenant_id, merged[-40:])


def record_style_edit_safely(
    db: Session,
    tenant_id: int,
    *,
    piece_id: Any,
    format_type: str,
    ai_draft: str,
    client_final: str,
    hook_final: str = "",
    style_store: Optional[StyleMemoryStore] = None,
) -> Dict[str, Any]:
    """
    Evita sobrescrever histórico no cold-start: se o JSON local ainda não existe,
    re-hidrata o histórico prévio do PostgreSQL (excluindo `piece_id` atual) antes de gravar o novo delta.
    """
    store = style_store or StyleMemoryStore()
    had_local_state = store.has_local_state(tenant_id)
    if not had_local_state:
        ensure_style_memory_hydrated(
            db,
            tenant_id,
            style_store=store,
            exclude_piece_ids={piece_id},
        )
    return store.record_edit_delta(
        tenant_id=tenant_id,
        piece_id=piece_id,
        format_type=format_type,
        ai_draft=ai_draft,
        client_final=client_final,
        hook_final=hook_final,
    )
