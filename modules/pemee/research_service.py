"""PEMEE — Servico deterministico de Pesquisa, Espionagem Etica de Funis e Gate Pesquisa."""
from __future__ import annotations

import uuid
from typing import Any, Callable, Dict, List, Optional
from urllib.parse import urlparse

from sqlalchemy.orm import Session

from database.pemee_models import PemeeProject
from modules.pemee.constitution import KnowledgeState, OfferPerformanceClass
from modules.pemee.method_library import select_methods_for_question
from modules.pemee.public_fetcher import (
    PublicFetchResult, compute_content_sha256, extract_funnel_signals,
    fetch_public_url, segment_raw_text,
)
from modules.pemee.repository import (
    find_source_by_ref, get_project, save_creative_asset, save_observation,
    save_offer, save_question, save_snapshot_idempotent, save_source,
    upsert_competitor, upsert_project,
)
from modules.pemee.research_audit import evaluate_project_research_gate, render_research_audit_markdown
from modules.pemee.schemas import (
    Competitor, CreativeAsset, Observation, OfferRecord, ResearchCharter,
    ResearchProject, ResearchQuestion, SourceRecord, SourceSnapshot,
)
from modules.pemee.source_catalog import assert_source_allowed

_COMPETITIVE_SOURCE_CATEGORIES = frozenset({
    "competitive_web", "offer_marketplace", "ads_creative", "funnel_material",
})


def _uid(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:16]}"


def _infer_competitor_name(url: str) -> str:
    host = (urlparse(url).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host.split(".")[0].replace("-", " ").title() or host or "Concorrente"


def _ensure_project_exists(db: Session, tenant_id: int, project_id: str) -> PemeeProject:
    project = get_project(db, tenant_id, project_id)
    if project is None:
        raise LookupError(f"Projeto PEMEE nao encontrado: tenant={tenant_id}, project='{project_id}'.")
    return project


def _get_or_create_source(
    db: Session,
    *,
    tenant_id: int,
    project_id: str,
    catalog_source_id: str,
    url_or_ref: str,
    permissions_verified: bool,
    limitations: str,
    metadata_json: Optional[Dict[str, Any]] = None,
) -> Any:
    entry = assert_source_allowed(
        catalog_source_id, commercial_use=True, has_explicit_permission=permissions_verified
    )
    existing = find_source_by_ref(db, tenant_id, project_id, catalog_source_id, url_or_ref)
    if existing is not None:
        return existing
    src_schema = SourceRecord(
        id=_uid("src"),
        tenant_id=tenant_id,
        project_id=project_id,
        catalog_source_id=catalog_source_id,
        url_or_ref=url_or_ref,
        access_policy=entry.access_policy,
        permissions_verified=permissions_verified,
        limitations=(limitations or "").strip() or entry.methodological_limits,
    )
    return save_source(db, src_schema, commercial_use=True, metadata_json=metadata_json)


def init_research_project(
    db: Session,
    *,
    tenant_id: int,
    slug: str,
    name: str,
    category: str,
    charter: ResearchCharter,
    is_pilot: bool = False,
    questions: Optional[List[Dict[str, Any]]] = None,
    project_id: Optional[str] = None,
) -> PemeeProject:
    pid = (project_id or slug).strip()
    if not pid or len(pid) > 64:
        raise ValueError("project_id deve ter entre 1 e 64 caracteres.")
    if charter.tenant_id != tenant_id or charter.project_id != pid:
        charter = charter.model_copy(update={"tenant_id": tenant_id, "project_id": pid})
    proj = ResearchProject(
        id=pid, tenant_id=tenant_id, project_id=pid, name=name, slug=slug,
        category=category, is_pilot=is_pilot, charter=charter,
    )
    row = upsert_project(db, proj)
    items = questions if questions is not None else [
        {"question_text": q, "dimension": "general", "priority": 1} for q in charter.questions
    ]
    for item in items:
        q_text = str(item.get("question_text") or "").strip()
        if not q_text:
            continue
        tag = str(item.get("question_tag") or "").strip()
        selected_ids = list(item.get("selected_method_ids") or [])
        if tag and not selected_ids:
            methods = select_methods_for_question(
                tag,
                business_type=str(item.get("business_type") or "general"),
                available_data=item.get("available_data"),
            )
            selected_ids = [m.id for m in methods]
        save_question(db, ResearchQuestion(
            id=_uid("qry"), tenant_id=tenant_id, project_id=pid,
            question_text=q_text, dimension=str(item.get("dimension") or "general"),
            priority=int(item.get("priority") or 1), selected_method_ids=selected_ids,
        ))
    db.flush()
    db.expunge(row)
    db.commit()
    return row


def capture_public_funnel_url(
    db: Session, *, tenant_id: int, project_id: str, url: str,
    surface: str = "landing_pages", competitor_name: Optional[str] = None,
    catalog_source_id: str = "competitor_public_web", limitations: str = "",
    fetcher: Optional[Callable[[str], PublicFetchResult]] = None,
) -> Dict[str, Any]:
    project = _ensure_project_exists(db, tenant_id, project_id)
    entry = assert_source_allowed(catalog_source_id, commercial_use=True)
    is_competitive = entry.category in _COMPETITIVE_SOURCE_CATEGORIES
    result = (fetcher or fetch_public_url)(url)
    signals = extract_funnel_signals(result.raw_html, result.final_url)
    src_row = _get_or_create_source(
        db, tenant_id=tenant_id, project_id=project_id,
        catalog_source_id=catalog_source_id, url_or_ref=result.final_url,
        permissions_verified=False, limitations=limitations,
        metadata_json={"robots_allowed": result.robots_allowed, "title": signals.title},
    )
    snap_row, created = save_snapshot_idempotent(
        db, SourceSnapshot(
            id=_uid("snp"), tenant_id=tenant_id, project_id=project_id,
            source_id=src_row.id, content_hash=result.content_hash,
            captured_at=result.fetched_at, surface=surface, raw_ref=result.final_url,
        ),
        capture_mode="public_http", raw_text=result.plain_text,
        http_status=result.status_code, content_type=result.content_type,
        extracted_meta_json=signals.model_dump(),
    )
    comp_id: Optional[str] = None
    comp_name = (competitor_name or (_infer_competitor_name(result.final_url) if is_competitive else entry.name)).strip()
    if is_competitive:
        comp_id = upsert_competitor(db, Competitor(
            id=_uid("cmp"), tenant_id=tenant_id, project_id=project_id,
            name=comp_name, category=project.category, website_url=result.final_url,
            positioning_summary=signals.h1_headings[0] if signals.h1_headings else signals.meta_description,
            pricing_summary="; ".join(signals.price_mentions[:5]), funnel_surfaces_audited=[surface],
        )).id
    obs_created, offer_id, asset_id = 0, None, None
    if created:
        for excerpt in signals.excerpt_candidates[:5]:
            save_observation(db, Observation(
                id=_uid("obs"), tenant_id=tenant_id, project_id=project_id,
                source_id=src_row.id, snapshot_id=snap_row.id, excerpt=excerpt,
                context_summary=f"Superficie publica '{surface}' ({result.final_url})",
                entity_label=comp_name, observed_at=result.fetched_at,
                knowledge_state=KnowledgeState.OBSERVED,
            ))
            obs_created += 1
        if is_competitive and (signals.h1_headings or signals.price_mentions or signals.guarantee_mentions):
            offer_id = save_offer(
                db, OfferRecord(
                    id=_uid("ofr"), tenant_id=tenant_id, project_id=project_id,
                    competitor_id=comp_id,
                    offer_name=(signals.title or f"Oferta observada - {comp_name}")[:240],
                    promise=signals.h1_headings[0] if signals.h1_headings else "",
                    price_structure="; ".join(signals.price_mentions[:5]),
                    guarantee_type=signals.guarantee_mentions[0] if signals.guarantee_mentions else "",
                    performance_class=OfferPerformanceClass.UNKNOWN_RESULT,
                    limitations="Extraido automaticamente de superficie publica; sem prova de conversao ou lucro.",
                ),
                source_snapshot_id=snap_row.id,
            ).id
        if is_competitive and (signals.h1_headings or signals.ctas):
            asset_id = save_creative_asset(db, CreativeAsset(
                id=_uid("crt"), tenant_id=tenant_id, project_id=project_id,
                competitor_id=comp_id, offer_id=offer_id, source_snapshot_id=snap_row.id,
                surface=surface, format_type="web_page",
                hook=signals.h1_headings[0] if signals.h1_headings else "",
                lead=signals.meta_description, cta=signals.ctas[0] if signals.ctas else "",
                pattern_status="observed_format",
            )).id
    result_payload = {
        "source_id": src_row.id, "snapshot_id": snap_row.id, "deduplicated": not created,
        "content_hash": snap_row.content_hash, "observations_created": obs_created,
        "competitor_id": comp_id, "offer_id": offer_id, "creative_asset_id": asset_id,
        "signals": signals.model_dump(),
    }
    db.commit()
    return result_payload


def ingest_manual_capture(
    db: Session, *, tenant_id: int, project_id: str, catalog_source_id: str,
    url_or_ref: str, surface: str, raw_text: str, has_explicit_permission: bool = False,
    limitations: str = "", competitor_name: Optional[str] = None,
    excerpts: Optional[List[str]] = None, offer_data: Optional[Dict[str, Any]] = None,
    creative_data: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    project = _ensure_project_exists(db, tenant_id, project_id)
    src_row = _get_or_create_source(
        db, tenant_id=tenant_id, project_id=project_id,
        catalog_source_id=catalog_source_id, url_or_ref=url_or_ref,
        permissions_verified=has_explicit_permission, limitations=limitations,
    )
    snap_row, created = save_snapshot_idempotent(
        db, SourceSnapshot(
            id=_uid("snp"), tenant_id=tenant_id, project_id=project_id,
            source_id=src_row.id, content_hash=compute_content_sha256(raw_text),
            surface=surface, raw_ref=url_or_ref,
        ),
        capture_mode="manual_ingest", raw_text=raw_text, content_type="text/plain",
    )
    comp_id = None
    if competitor_name:
        comp_id = upsert_competitor(db, Competitor(
            id=_uid("cmp"), tenant_id=tenant_id, project_id=project_id,
            name=competitor_name.strip(), category=project.category,
            funnel_surfaces_audited=[surface],
        )).id
    obs_created, offer_id, asset_id = 0, None, None
    if created:
        for block in (excerpts if excerpts is not None else segment_raw_text(raw_text)):
            clean = block.strip()
            if not clean:
                continue
            save_observation(db, Observation(
                id=_uid("obs"), tenant_id=tenant_id, project_id=project_id,
                source_id=src_row.id, snapshot_id=snap_row.id, excerpt=clean,
                context_summary=f"Ingestao manual '{surface}' ({url_or_ref})",
                entity_label=competitor_name or "", knowledge_state=KnowledgeState.OBSERVED,
            ))
            obs_created += 1
        if offer_data:
            p = dict(offer_data)
            p.setdefault("id", _uid("ofr"))
            p.update({"tenant_id": tenant_id, "project_id": project_id})
            if comp_id and not p.get("competitor_id"):
                p["competitor_id"] = comp_id
            offer_id = save_offer(db, OfferRecord.model_validate(p), source_snapshot_id=snap_row.id).id
        if creative_data:
            p = dict(creative_data)
            p.setdefault("id", _uid("crt"))
            p.setdefault("surface", surface)
            p.setdefault("format_type", "manual_asset")
            p.update({"tenant_id": tenant_id, "project_id": project_id, "source_snapshot_id": snap_row.id})
            if comp_id and not p.get("competitor_id"):
                p["competitor_id"] = comp_id
            if offer_id and not p.get("offer_id"):
                p["offer_id"] = offer_id
            asset_id = save_creative_asset(db, CreativeAsset.model_validate(p)).id
    result_payload = {
        "source_id": src_row.id, "snapshot_id": snap_row.id, "deduplicated": not created,
        "content_hash": snap_row.content_hash, "observations_created": obs_created,
        "competitor_id": comp_id, "offer_id": offer_id, "creative_asset_id": asset_id,
    }
    db.commit()
    return result_payload


__all__ = [
    "capture_public_funnel_url",
    "evaluate_project_research_gate",
    "ingest_manual_capture",
    "init_research_project",
    "render_research_audit_markdown",
]
