"""PEMEE — Servico de persistencia idempotente e LGPD para Netnografia / VoC Social."""
from __future__ import annotations

import uuid
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import httpx
from sqlalchemy.orm import Session

from modules.pemee.constitution import KnowledgeState
from modules.pemee.public_fetcher import PublicFetchResult, compute_content_sha256
from modules.pemee.repository import (
    find_source_by_ref,
    get_project,
    save_observation,
    save_snapshot_idempotent,
    save_source,
)
from modules.pemee.schemas import Observation, SourceRecord, SourceSnapshot
from modules.pemee.source_catalog import assert_source_allowed
from modules.pemee.voc_collectors import (
    VocSignal,
    collect_instagram_voc_apify,
    collect_public_reviews_url,
    collect_x_voc_apify,
    collect_youtube_voc,
    pseudonymize_author,
    scrub_voc_pii,
)


def _uid(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:16]}"


def _ensure_project(db: Session, tenant_id: int, project_id: str) -> None:
    if get_project(db, tenant_id, project_id) is None:
        raise LookupError(f"Projeto PEMEE nao encontrado: tenant={tenant_id}, project='{project_id}'.")


def ingest_voc_signals(
    db: Session,
    *,
    tenant_id: int,
    project_id: str,
    signals: Sequence[VocSignal],
    limitations: str = "",
    permissions_verified: bool = False,
    capture_mode: str = "voc_api_ingest",
) -> Dict[str, Any]:
    """Agrupa e persiste sinais VoC com SHA-256 idempotente, scrubbing LGPD e guard expire_on_commit."""
    _ensure_project(db, tenant_id, project_id)
    grouped: Dict[Tuple[str, str], List[VocSignal]] = {}
    for sig in signals:
        entry = assert_source_allowed(
            sig.catalog_source_id,
            commercial_use=True,
            has_explicit_permission=permissions_verified,
        )
        _ = entry
        grouped.setdefault((sig.catalog_source_id, sig.source_url), []).append(sig)

    sources_touched: List[str] = []
    snapshots_created = 0
    snapshots_deduplicated = 0
    observations_created = 0

    for (cat_id, src_url), group in grouped.items():
        entry = assert_source_allowed(
            cat_id, commercial_use=True, has_explicit_permission=permissions_verified
        )
        src_row = find_source_by_ref(db, tenant_id, project_id, cat_id, src_url)
        if src_row is None:
            src_row = save_source(
                db,
                SourceRecord(
                    id=_uid("src"),
                    tenant_id=tenant_id,
                    project_id=project_id,
                    catalog_source_id=cat_id,
                    url_or_ref=src_url,
                    access_policy=entry.access_policy,
                    permissions_verified=permissions_verified,
                    limitations=(limitations or "").strip() or entry.methodological_limits,
                ),
                commercial_use=True,
                metadata_json={"platform": group[0].platform, "title": group[0].source_title},
            )
        sources_touched.append(src_row.id)

        cleaned_texts: List[str] = []
        clean_group: List[Tuple[VocSignal, str, str]] = []
        for sig in group:
            c_txt = scrub_voc_pii(sig.text)
            if not c_txt:
                continue
            p_auth = sig.pseudonymized_author or pseudonymize_author(sig.platform, "anon")
            if "@" in p_auth:
                p_auth = pseudonymize_author(sig.platform, p_auth)
            cleaned_texts.append(f"[{p_auth}] {c_txt}")
            clean_group.append((sig, c_txt, p_auth))
        if not clean_group:
            continue

        joined = "\n\n".join(sorted(cleaned_texts))
        content_hash = compute_content_sha256(joined)
        snap_row, created = save_snapshot_idempotent(
            db,
            SourceSnapshot(
                id=_uid("snp"),
                tenant_id=tenant_id,
                project_id=project_id,
                source_id=src_row.id,
                content_hash=content_hash,
                surface=group[0].surface,
                raw_ref=src_url,
            ),
            capture_mode=capture_mode,
            raw_text=joined,
            content_type="text/plain",
            extracted_meta_json={"signal_count": len(clean_group), "platform": group[0].platform},
        )
        if created:
            snapshots_created += 1
            for sig, c_txt, p_auth in clean_group:
                save_observation(
                    db,
                    Observation(
                        id=_uid("obs"),
                        tenant_id=tenant_id,
                        project_id=project_id,
                        source_id=src_row.id,
                        snapshot_id=snap_row.id,
                        excerpt=c_txt,
                        context_summary=f"VoC publico '{sig.platform}' ({sig.surface}) — {sig.source_title}"[:240],
                        entity_label=sig.platform,
                        observed_at=sig.published_at,
                        pseudonymized_author=p_auth,
                        knowledge_state=KnowledgeState.OBSERVED,
                    ),
                )
                observations_created += 1
        else:
            snapshots_deduplicated += 1

    payload = {
        "signals_received": len(signals),
        "sources_touched": len(set(sources_touched)),
        "snapshots_created": snapshots_created,
        "snapshots_deduplicated": snapshots_deduplicated,
        "observations_created": observations_created,
    }
    db.commit()
    return payload


def collect_and_ingest_youtube_voc(
    db: Session,
    *,
    tenant_id: int,
    project_id: str,
    queries: Sequence[str],
    max_videos_per_query: int = 4,
    max_comments_per_video: int = 15,
    include_transcripts: bool = False,
    limitations: str = "",
    api_key: Optional[str] = None,
    client: Optional[httpx.Client] = None,
) -> Dict[str, Any]:
    sigs = collect_youtube_voc(
        queries,
        max_videos_per_query=max_videos_per_query,
        max_comments_per_video=max_comments_per_video,
        include_transcripts=include_transcripts,
        api_key=api_key,
        client=client,
    )
    res = ingest_voc_signals(
        db, tenant_id=tenant_id, project_id=project_id,
        signals=sigs, limitations=limitations, permissions_verified=False,
    )
    res["platform"] = "youtube"
    return res


def collect_and_ingest_x_voc(
    db: Session,
    *,
    tenant_id: int,
    project_id: str,
    queries: Sequence[str],
    max_items: int = 25,
    lang: str = "pt",
    actor_id: Optional[str] = None,
    limitations: str = "",
    apify_token: Optional[str] = None,
    apify_client: Optional[Any] = None,
) -> Dict[str, Any]:
    sigs = collect_x_voc_apify(
        queries, max_items=max_items, lang=lang,
        actor_id=actor_id, apify_token=apify_token, apify_client=apify_client,
    )
    res = ingest_voc_signals(
        db, tenant_id=tenant_id, project_id=project_id,
        signals=sigs, limitations=limitations, permissions_verified=True,
    )
    res["platform"] = "x"
    return res


def collect_and_ingest_instagram_voc(
    db: Session,
    *,
    tenant_id: int,
    project_id: str,
    targets: Sequence[str],
    max_items: int = 15,
    actor_id: Optional[str] = None,
    limitations: str = "",
    apify_token: Optional[str] = None,
    apify_client: Optional[Any] = None,
) -> Dict[str, Any]:
    sigs = collect_instagram_voc_apify(
        targets, max_items=max_items, actor_id=actor_id,
        apify_token=apify_token, apify_client=apify_client,
    )
    res = ingest_voc_signals(
        db, tenant_id=tenant_id, project_id=project_id,
        signals=sigs, limitations=limitations, permissions_verified=True,
    )
    res["platform"] = "instagram"
    return res


def collect_and_ingest_public_reviews(
    db: Session,
    *,
    tenant_id: int,
    project_id: str,
    url: str,
    catalog_source_id: str = "public_reviews_voc",
    limitations: str = "",
    fetcher: Optional[Callable[[str], PublicFetchResult]] = None,
) -> Dict[str, Any]:
    sigs = collect_public_reviews_url(url, catalog_source_id=catalog_source_id, fetcher=fetcher)
    res = ingest_voc_signals(
        db, tenant_id=tenant_id, project_id=project_id,
        signals=sigs, limitations=limitations, permissions_verified=False,
    )
    res["platform"] = "reviews"
    return res
