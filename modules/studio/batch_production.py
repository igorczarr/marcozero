"""
MARCO ZERO — Motor de Produção em Lote e Esteira de Confecção por Semana (Fase 4).

Responsabilidades:
1. Transformar uma semana inteira (ou seleção de `StudioPlanItem`) em rascunhos completos (`ContentAsset`)
   em uma única operação em lote, respeitando a carta do Swipe File, formato (Reels, Carrossel 12 slides,
   Anúncio, Carta de Vendas, Post Estático, Stories), CEP, nível de Schwartz e Ativos Distintivos da Marca.
2. Gerenciar as 4 frentes operacionais de cada item na fila:
   - Roteiro em blocos (`script_blocks` + `assembled_script`)
   - Legenda com 1ª linha rastreada (`caption_hook` + `caption_body` + `cta`)
   - Direção de Arte & Ativos Distintivos (`visual_direction` + `art_checklist`)
   - Revisão & Estado (`planned` -> `drafting` -> `in_review` -> `approved` -> `scheduled` -> `ready_monitoring` -> `published`)
3. Sincronizar alterações e aprovações em lote sem sair da fila, alimentando a `StyleMemoryStore`.
"""
from __future__ import annotations

import logging
from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Sequence

from sqlalchemy.orm import Session

from database.marco_zero_models import ContentAsset
from database.models import Tenant, User
from database.studio_v3_models import StudioPlan, StudioPlanItem
from modules.prisma_engine.xray_validators import is_regulated_niche
from modules.studio.domain_vocabulary import (
    PlanItemStatus,
    can_transition_item_status,
)
from modules.studio.editorial_blueprint import (
    extract_study_dna_and_gate,
    get_swipe_highlights,
    render_caption_template,
    render_content_template_blocks,
)
from modules.studio.planning_engine import PrismaPrerequisiteError
from modules.triangulation.style_memory_hydration import record_style_edit_safely

logger = logging.getLogger("marco_zero.studio.batch_production")


FORMAT_TO_DISPLAY: Dict[str, str] = {
    "reels": "Reels",
    "carrossel": "Carrossel",
    "post_estatico": "Post Estático",
    "stories": "Stories",
    "anuncio_meta": "Anúncio",
    "carta_vendas": "Carta de Vendas",
}

FORMAT_TO_TEMPLATE_ID: Dict[str, str] = {
    "reels": "carta_01_bifurcacao",
    "carrossel": "carta_14_autopsia",
    "post_estatico": "carta_64_post_tese",
    "stories": "carta_51_stories_diagnostico",
    "anuncio_meta": "carta_anuncio_10_etapas",
    "carta_vendas": "carta_vendas_cliente",
}

ROLE_TO_CAPTION_TEMPLATE_ID: Dict[str, str] = {
    "brand": "legenda_01_contraste",
    "activation": "legenda_06_conversao",
}


def _monday_of(d: date) -> date:
    return d - timedelta(days=d.weekday())


def build_visual_direction_brief(
    *,
    format_slug: str,
    role_family: str,
    content_tier: str,
    title: str,
    distinctive_assets: Dict[str, Any],
    dna: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Gera a Direção de Arte e o Checklist Visual da peça usando os Ativos Distintivos
    da Marca (Byron Sharp / Romaniuk) congelados no Plano.
    """
    palette = distinctive_assets.get("palette") or ["#261810", "#C7A96F", "#FAF8F4"]
    typo_dict = distinctive_assets.get("typography") or {}
    primary_font = typo_dict.get("primary") or "Serif Editorial"
    voice = distinctive_assets.get("voice_tone") or dna.get("voice_tone") or "Sóbrio, direto e autoral"
    brand = dna.get("brand_name") or "Sua Marca"

    fmt = (format_slug or "reels").lower()
    if fmt == "carrossel":
        layout_guide = (
            f"Carrossel vertical 4:5 (1080x1350px) · Paleta {palette[0]} sobre fundo claro {palette[-1]} "
            f"com acentos em {palette[1] if len(palette) > 1 else '#8A6832'}. Capa tipográfica limpa em {primary_font} "
            f"destacando o gancho sem poluição visual; lâminas intermediárias com 1 ideia central por slide."
        )
        checklist = [
            "Capa 4:5 com contraste alto e promessa legível em menos de 2 segundos",
            "Indicador discreto de continuidade nas lâminas 1 a 3",
            "Gráfico/comparativo simples na lâmina de Mecanismo Único",
            "Última lâmina com chamada clara e assinatura visual da marca",
        ]
    elif fmt == "reels":
        layout_guide = (
            f"Vídeo vertical 9:16 (1080x1920px) · Enquadramento firme na altura dos olhos, iluminação natural/quente, "
            f"legendas dinâmicas na área segura central usando {primary_font} e destaque cromático {palette[1] if len(palette) > 1 else '#C7A96F'}."
        )
        checklist = [
            "Corte seco nos primeiros 2 segundos sem saudação ('Oi pessoal')",
            "Legenda centralizada respeitando margens da interface do Instagram",
            "Mudança sutil de enquadramento ou B-roll na entrada do Mecanismo Único",
            "Capa 4:5 harmonizada para a Grade do Feed",
        ]
    elif fmt == "stories":
        layout_guide = (
            f"Sequência nativa 9:16 em 5 telas · Visual orgânico de bastidor com texto curto sobre fundo semitransparente "
            f"({palette[0]}) para leitura rápida com uma mão."
        )
        checklist = [
            "Tela 1 contextual sem cara de panfleto",
            "Tela 2 com enquete binária da dor real (baixa fricção)",
            "Tela 4 com recorte/print real de prova ou bastidor",
            "Tela 5 com link ou instrução direta para responder no Direct",
        ]
    elif fmt == "anuncio_meta":
        layout_guide = (
            f"Criativo patrocinado 4:5 ou 9:16 de resposta direta · Headline fixa no topo contrastando com o feed, "
            f"identidade {brand} consistente ({', '.join(palette[:2])}) e foco absoluto na clareza da oferta."
        )
        checklist = [
            "Primeiros 3 segundos/topo da arte qualificam imediatamente o comprador",
            "Prova tangível visível antes da chamada de clique",
            "Botão/CTA espelhando exatamente a página de destino",
        ]
    elif fmt == "carta_vendas":
        layout_guide = (
            f"Layout editorial de coluna única (leitura confortável 680px) em fundo marfim ({palette[-1]}), "
            f"títulos em {primary_font}, subtítulos escaneáveis e bloco destacado de Garantia."
        )
        checklist = [
            "Headline e Sub-headline acima da dobra sem distrações",
            "Blocos visuais separando Oferta, Bônus e Reversão de Risco",
            "P.S. final resumindo a Grande Ideia e o próximo passo",
        ]
    else:
        layout_guide = (
            f"Post estático 4:5 (1080x1350px) estilo editorial de tese · Tipografia protagonista ({primary_font}), "
            f"margens generosas e contraste {'claro autoral' if role_family == 'brand' else 'escuro soberano'}."
        )
        checklist = [
            "Hierarquia tipográfica clara (1 tese central, zero excesso de texto)",
            "Assinatura discreta da marca mantendo consistência de Ativos Distintivos",
        ]

    return {
        "summary": f"{layout_guide} · Tom visual/verbal: {voice} · Camada: {content_tier.upper()}.",
        "palette": palette,
        "primary_font": primary_font,
        "checklist": checklist,
    }


def _find_latest_asset_for_item(db: Session, item_id: int, tenant_id: int) -> Optional[ContentAsset]:
    return (
        db.query(ContentAsset)
        .filter(ContentAsset.plan_item_id == item_id, ContentAsset.tenant_id == tenant_id)
        .order_by(ContentAsset.updated_at.desc(), ContentAsset.id.desc())
        .first()
    )


def craft_draft_for_plan_item(
    db: Session,
    *,
    item: StudioPlanItem,
    plan: StudioPlan,
    gate_and_dna: Dict[str, Any],
    swipe_by_id: Dict[str, Dict[str, Any]],
    regenerate: bool = False,
) -> ContentAsset:
    """
    Confecciona (ou retorna, se já existir e `regenerate=False`) o `ContentAsset` completo
    de um `StudioPlanItem`, preenchendo Roteiro em blocos, Legenda e Direção de Arte.
    """
    existing = _find_latest_asset_for_item(db, item.id, item.tenant_id)
    if existing and not regenerate:
        if item.status == PlanItemStatus.PLANNED.value:
            item.status = PlanItemStatus.DRAFTING.value
        return existing

    dna = gate_and_dna["dna"]
    fmt_slug = (item.format or "reels").lower()
    display_fmt = FORMAT_TO_DISPLAY.get(fmt_slug, "Reels")
    tpl_id = FORMAT_TO_TEMPLATE_ID.get(fmt_slug, "carta_01_bifurcacao")
    cap_tpl_id = ROLE_TO_CAPTION_TEMPLATE_ID.get(item.role_family, "legenda_01_contraste")

    swipe_override = None
    if item.swipe_library_item_id:
        swipe_override = swipe_by_id.get(str(item.swipe_library_item_id)) or swipe_by_id.get(
            f"db-{item.swipe_library_item_id}"
        )
    if swipe_override is None and swipe_by_id:
        swipe_override = next(iter(swipe_by_id.values()))

    tenant_obj = db.query(Tenant).filter(Tenant.id == item.tenant_id).first()
    olavo_snapshot: Optional[Dict[str, Any]] = None
    olavo_evidences: List[str] = []
    if tenant_obj is not None:
        from modules.copywriter_agent.olavo_studio_service import draft_piece_with_olavo

        olavo_draft = draft_piece_with_olavo(
            db,
            tenant=tenant_obj,
            item=item,
            plan=plan,
            swipe_override=swipe_override,
        )
        blocks = olavo_draft["script_blocks"]
        assembled_script = olavo_draft["assembled_script"]
        cap_hook = olavo_draft["caption_hook"]
        cap_body = olavo_draft["caption_body"]
        cap_cta = olavo_draft["caption_cta"]
        assembled_caption = olavo_draft["assembled_caption"]
        olavo_snapshot = olavo_draft["olavo_formula_snapshot"]
        olavo_evidences = olavo_draft["cited_evidences"]
    else:
        content_rendered = render_content_template_blocks(
            template_id=tpl_id,
            dna=dna,
            topic=item.title,
            format_name=display_fmt,
            pillar=item.pillar_name,
            swipe_override=swipe_override,
        )
        caption_rendered = render_caption_template(
            caption_template_id=cap_tpl_id,
            dna=dna,
            topic=item.title,
            pillar=item.pillar_name,
            swipe_override=swipe_override,
        )
        blocks = content_rendered.get("blocks") or []
        assembled_script = "\n\n".join(
            f"[{idx + 1}. {b.get('tag', 'Bloco')}]\n{str(b.get('content', '')).strip()}"
            for idx, b in enumerate(blocks)
        )
        raw_tpl_hook = (caption_rendered.get("hook_line") or "").strip()
        cap_hook = (item.title or raw_tpl_hook).strip()
        raw_body = (caption_rendered.get("body") or "").strip()
        cap_body = "\n\n".join(part for part in [raw_tpl_hook, raw_body] if part) if (raw_tpl_hook and raw_tpl_hook.lower() != cap_hook.lower()) else raw_body
        cap_cta = (caption_rendered.get("cta_line") or "").strip()
        assembled_caption = "\n\n".join(part for part in [cap_hook, cap_body, cap_cta] if part)

    visual_brief = build_visual_direction_brief(
        format_slug=fmt_slug,
        role_family=item.role_family,
        content_tier=item.content_tier,
        title=item.title,
        distinctive_assets=plan.distinctive_assets_snapshot or {},
        dna=dna,
    )

    item_claim_ids = list(item.claim_ids or (item.metadata_json or {}).get("claim_ids") or [])
    if not item_claim_ids:
        from modules.prisma_engine.claims import select_claims_for_studio_piece
        item_claim_ids = select_claims_for_studio_piece(
            db,
            item.tenant_id,
            pillar=item.pillar_name or "",
            role_family=item.role_family or "brand",
            topic_hint=item.title or "",
        )
    item_cep_code = item.cep_code or (item.metadata_json or {}).get("cep_code")
    swipe_id_str = (
        str(swipe_override.get("id"))
        if isinstance(swipe_override, dict) and swipe_override.get("id")
        else (f"db-{item.swipe_library_item_id}" if item.swipe_library_item_id else tpl_id)
    )

    source_meta = {
        "created_in": "Olavo_Studio_v1" if olavo_snapshot else "Studio_Batch_v3",
        "plan_id": plan.id,
        "plan_item_id": item.id,
        "claim_ids": item_claim_ids,
        "cep_code": item_cep_code,
        "why_swipe_selected": (swipe_override or {}).get("why_selected") or (item.metadata_json or {}).get("why_swipe_selected") or "",
        "content_template_id": tpl_id,
        "template": (swipe_override or {}).get("title") or item.swipe_study_label or "Swipe File",
        "caption_template_id": cap_tpl_id,
        "caption_template_name": "Olavo Copywriter Sênior" if olavo_snapshot else "Legenda Swipe File",
        "watched_caption_hook": cap_hook,
        "caption_body": cap_body,
        "caption_text": assembled_caption,
        "script_blocks": blocks,
        "art_brief": visual_brief,
        "review_notes": "",
        "cited_evidences": olavo_evidences,
        "olavo_formula_snapshot": olavo_snapshot,
        "formula_override_acknowledged": False,
        "formula_divergence_warnings": [],
    }

    sched_dt = datetime(
        item.scheduled_date.year,
        item.scheduled_date.month,
        item.scheduled_date.day,
        12,
        0,
        tzinfo=timezone.utc,
    )

    if existing:
        existing.title = item.title
        existing.format = fmt_slug
        existing.hook = cap_hook
        existing.body = assembled_script
        existing.cta = cap_cta
        existing.visual_direction = visual_brief["summary"]
        existing.concept = f"{item.pillar_name} · {item.role_family} · {item.content_tier}"
        existing.angle = item.strategic_rationale or ""
        existing.hypothesis = f"Meta primária: {item.target_kpi} · CEP: {item.cep_trigger or ''}"
        existing.sources_cited = [source_meta]
        existing.linked_library_item_id = item.swipe_library_item_id
        existing.claim_ids = item_claim_ids
        existing.cep_code = item_cep_code
        existing.swipe_item_id = swipe_id_str
        existing.scheduled_at = sched_dt
        if existing.status == "idea":
            existing.status = "draft"
        asset = existing
    else:
        asset = ContentAsset(
            tenant_id=item.tenant_id,
            plan_item_id=item.id,
            title=item.title,
            channel=item.channel or "instagram",
            format=fmt_slug,
            status="draft",
            concept=f"{item.pillar_name} · {item.role_family} · {item.content_tier}",
            angle=item.strategic_rationale or "",
            hook=cap_hook,
            body=assembled_script,
            cta=cap_cta,
            visual_direction=visual_brief["summary"],
            hypothesis=f"Meta primária: {item.target_kpi} · CEP: {item.cep_trigger or ''}",
            sources_cited=[source_meta],
            linked_library_item_id=item.swipe_library_item_id,
            claim_ids=item_claim_ids,
            cep_code=item_cep_code,
            swipe_item_id=swipe_id_str,
            scheduled_at=sched_dt,
        )
        db.add(asset)
        db.flush()
        if item.swipe_library_item_id:
            from database.marco_zero_models import LibraryUsageRecord
            db.add(
                LibraryUsageRecord(
                    tenant_id=item.tenant_id,
                    library_item_id=item.swipe_library_item_id,
                    used_in_type="content",
                    used_in_id=asset.id,
                    claim_ids=item_claim_ids,
                    cep_code=item_cep_code,
                )
            )

    if item.status == PlanItemStatus.PLANNED.value:
        item.status = PlanItemStatus.DRAFTING.value

    return asset


def serialize_production_queue_item(item: StudioPlanItem, asset: Optional[ContentAsset]) -> Dict[str, Any]:
    """Serializa um item da fila de produção com suas 4 etapas (Roteiro, Legenda, Arte e Revisão)."""
    meta: Dict[str, Any] = {}
    if asset and isinstance(asset.sources_cited, list) and asset.sources_cited:
        first_src = asset.sources_cited[0]
        if isinstance(first_src, dict):
            meta = first_src

    blocks = meta.get("script_blocks") or []
    cap_hook = meta.get("watched_caption_hook") or (asset.hook if asset else "") or ""
    cap_body = meta.get("caption_body") or ""
    if not cap_body and meta.get("caption_text"):
        raw_cap = str(meta["caption_text"])
        cap_body = raw_cap[len(cap_hook):].strip() if raw_cap.startswith(cap_hook) else raw_cap
    cap_cta = (asset.cta if asset else "") or ""
    art_brief = meta.get("art_brief") or {
        "summary": (asset.visual_direction if asset else "") or "",
        "palette": ["#261810", "#C7A96F", "#FAF8F4"],
        "checklist": [],
    }

    has_script = bool(asset and (len(blocks) > 0 or bool((asset.body or "").strip())))
    has_caption = bool(asset and cap_hook.strip() and (cap_body.strip() or (meta.get("caption_text") or "").strip()))
    has_art = bool(asset and (asset.visual_direction or "").strip())
    is_reviewed = item.status in {
        PlanItemStatus.APPROVED.value,
        PlanItemStatus.SCHEDULED.value,
        PlanItemStatus.READY_MONITORING.value,
        PlanItemStatus.PUBLISHED.value,
    }

    monday = _monday_of(item.scheduled_date)
    return {
        "item_id": item.id,
        "plan_id": item.plan_id,
        "week_monday": monday.isoformat(),
        "scheduled_date": item.scheduled_date.isoformat(),
        "slot_order": item.slot_order,
        "title": item.title,
        "format": item.format,
        "display_format": FORMAT_TO_DISPLAY.get((item.format or "reels").lower(), "Reels"),
        "role_family": item.role_family,
        "content_tier": item.content_tier,
        "campaign_phase": item.campaign_phase,
        "awareness_stage": item.awareness_stage,
        "cialdini_lever": item.cialdini_lever,
        "cep_trigger": item.cep_trigger,
        "pillar_name": item.pillar_name,
        "series_name": item.series_name,
        "strategic_rationale": item.strategic_rationale,
        "target_kpi": item.target_kpi,
        "swipe_library_item_id": item.swipe_library_item_id,
        "swipe_study_label": item.swipe_study_label,
        "status": item.status,
        "asset_id": asset.id if asset else None,
        "tracking_code": f"MZ-{asset.id:04d}" if asset and asset.id else None,
        "stage_progress": {
            "script_ready": has_script,
            "caption_ready": has_caption,
            "art_ready": has_art,
            "review_approved": is_reviewed,
        },
        "draft": {
            "blocks": blocks,
            "assembled_script": (asset.body if asset else "") or "",
            "caption_template_id": meta.get("caption_template_id") or "legenda_01_contraste",
            "caption_template_name": meta.get("caption_template_name") or "Legenda Swipe File",
            "caption_hook": cap_hook,
            "caption_body": cap_body,
            "caption_cta": cap_cta,
            "visual_direction": (asset.visual_direction if asset else "") or "",
            "art_brief": art_brief,
            "review_notes": meta.get("review_notes") or "",
            "olavo_formula_snapshot": meta.get("olavo_formula_snapshot"),
            "formula_override_acknowledged": bool(meta.get("formula_override_acknowledged", False)),
            "formula_divergence_warnings": meta.get("formula_divergence_warnings") or [],
        },
    }


def get_plan_production_queue(
    db: Session,
    *,
    plan: StudioPlan,
    week_monday: Optional[date] = None,
) -> Dict[str, Any]:
    """
    Devolve a fila estruturada de produção de um plano agrupada por semanas,
    com contadores de progresso do lote semanal.
    """
    ordered_items = sorted(plan.items or [], key=lambda it: (it.scheduled_date, it.slot_order))
    assets = (
        db.query(ContentAsset)
        .filter(
            ContentAsset.tenant_id == plan.tenant_id,
            ContentAsset.plan_item_id.in_([it.id for it in ordered_items]) if ordered_items else False,
        )
        .order_by(ContentAsset.updated_at.desc(), ContentAsset.id.desc())
        .all()
        if ordered_items
        else []
    )
    asset_by_item: Dict[int, ContentAsset] = {}
    for a in assets:
        if a.plan_item_id and a.plan_item_id not in asset_by_item:
            asset_by_item[a.plan_item_id] = a

    weeks_summary: Dict[str, Dict[str, Any]] = {}
    serialized_all: List[Dict[str, Any]] = []

    for it in ordered_items:
        mon = _monday_of(it.scheduled_date)
        mon_iso = mon.isoformat()
        sun_iso = (mon + timedelta(days=6)).isoformat()
        if mon_iso not in weeks_summary:
            weeks_summary[mon_iso] = {
                "week_monday": mon_iso,
                "week_sunday": sun_iso,
                "label": f"Semana {len(weeks_summary) + 1} ({mon_iso[8:10]}/{mon_iso[5:7]} a {sun_iso[8:10]}/{sun_iso[5:7]})",
                "total_items": 0,
                "drafted_count": 0,
                "approved_or_ready_count": 0,
            }
        row = serialize_production_queue_item(it, asset_by_item.get(it.id))
        weeks_summary[mon_iso]["total_items"] += 1
        if row["stage_progress"]["script_ready"]:
            weeks_summary[mon_iso]["drafted_count"] += 1
        if row["stage_progress"]["review_approved"]:
            weeks_summary[mon_iso]["approved_or_ready_count"] += 1

        if week_monday is None or mon == week_monday:
            serialized_all.append(row)

    weeks_list = [weeks_summary[k] for k in sorted(weeks_summary.keys())]
    return {
        "plan_id": plan.id,
        "plan_title": plan.title,
        "horizon": plan.horizon,
        "weeks": weeks_list,
        "selected_week_monday": week_monday.isoformat() if week_monday else None,
        "total_queue_items": len(serialized_all),
        "queue": serialized_all,
    }


def generate_weekly_batch_drafts(
    db: Session,
    *,
    plan: StudioPlan,
    tenant: Tenant,
    current_user: User,
    week_monday: Optional[date] = None,
    item_ids: Optional[Sequence[int]] = None,
    regenerate: bool = False,
) -> Dict[str, Any]:
    """
    Gera em lote o roteiro em blocos, a legenda oficial e a direção visual
    para todos os itens de uma semana (ou lista explícita de `item_ids`).
    """
    gate_and_dna = extract_study_dna_and_gate(db, tenant, current_user)
    if not gate_and_dna.get("prisma_ready"):
        raise PrismaPrerequisiteError(
            "O Estudo PRISMA precisa estar concluído para gerar peças em lote."
        )

    dna = gate_and_dna["dna"]
    highlights = get_swipe_highlights(dna["niche"], limit=100)
    swipe_by_id: Dict[str, Dict[str, Any]] = {}
    for sw in highlights:
        if sw.get("id"):
            swipe_by_id[str(sw["id"])] = sw
        if sw.get("db_id") is not None:
            swipe_by_id[str(sw["db_id"])] = sw

    candidates = sorted(plan.items or [], key=lambda it: (it.scheduled_date, it.slot_order))
    if item_ids:
        target_set = set(item_ids)
        targets = [it for it in candidates if it.id in target_set]
    elif week_monday is not None:
        targets = [it for it in candidates if _monday_of(it.scheduled_date) == week_monday]
    else:
        # Se nenhuma semana foi informada, seleciona a primeira semana com itens pendentes ou a semana 1
        first_mon = _monday_of(candidates[0].scheduled_date) if candidates else None
        for it in candidates:
            if it.status == PlanItemStatus.PLANNED.value:
                first_mon = _monday_of(it.scheduled_date)
                break
        targets = [it for it in candidates if first_mon and _monday_of(it.scheduled_date) == first_mon]
        week_monday = first_mon

    crafted_count = 0
    for it in targets:
        craft_draft_for_plan_item(
            db,
            item=it,
            plan=plan,
            gate_and_dna=gate_and_dna,
            swipe_by_id=swipe_by_id,
            regenerate=regenerate,
        )
        crafted_count += 1

    db.commit()
    queue_state = get_plan_production_queue(db, plan=plan, week_monday=week_monday)
    return {
        "success": True,
        "crafted_count": crafted_count,
        **queue_state,
    }


def save_and_transition_queue_item(
    db: Session,
    *,
    item: StudioPlanItem,
    tenant: Tenant,
    title: Optional[str] = None,
    format_slug: Optional[str] = None,
    blocks: Optional[List[Dict[str, Any]]] = None,
    caption_hook: Optional[str] = None,
    caption_body: Optional[str] = None,
    caption_cta: Optional[str] = None,
    visual_direction: Optional[str] = None,
    review_notes: Optional[str] = None,
    target_status: Optional[PlanItemStatus] = None,
    acknowledge_formula_override: bool = False,
) -> Dict[str, Any]:
    """
    Salva edições de roteiro, legenda, direção de arte e observações de revisão de um item
    e aplica opcionalmente a transição de status (`drafting`, `in_review`, `approved`, `scheduled`, `ready_monitoring`, `published`).
    """
    plan = db.query(StudioPlan).filter(StudioPlan.id == item.plan_id).first()
    if not plan:
        raise ValueError("Plano associado ao item não encontrado.")

    asset = _find_latest_asset_for_item(db, item.id, tenant.id)
    if asset is None:
        # Cria o ContentAsset se o usuário editou diretamente um item ainda sem rascunho
        asset = ContentAsset(
            tenant_id=tenant.id,
            plan_item_id=item.id,
            title=item.title,
            channel=item.channel or "instagram",
            format=item.format or "reels",
            status="draft",
            hook=caption_hook or item.title,
            body="",
            cta=caption_cta or "",
            visual_direction=visual_direction or "",
            sources_cited=[{"created_in": "Studio_Batch_v3", "plan_id": plan.id, "plan_item_id": item.id}],
        )
        db.add(asset)
        db.flush()

    prev_body = asset.body or ""
    meta: Dict[str, Any] = {}
    if isinstance(asset.sources_cited, list) and asset.sources_cited and isinstance(asset.sources_cited[0], dict):
        meta = dict(asset.sources_cited[0])

    if title is not None and title.strip():
        item.title = title.strip()
        asset.title = title.strip()

    if format_slug is not None and format_slug.strip():
        clean_fmt = format_slug.strip().lower()
        item.format = clean_fmt
        asset.format = clean_fmt

    if blocks is not None:
        meta["script_blocks"] = blocks
        asset.body = "\n\n".join(
            f"[{idx + 1}. {b.get('tag', 'Bloco')}]\n{str(b.get('content', '')).strip()}"
            for idx, b in enumerate(blocks)
        )

    eff_hook = caption_hook.strip() if caption_hook is not None else (meta.get("watched_caption_hook") or asset.hook or item.title)
    eff_cap_body = caption_body.strip() if caption_body is not None else (meta.get("caption_body") or "")
    eff_cta = caption_cta.strip() if caption_cta is not None else (asset.cta or "")

    meta["watched_caption_hook"] = eff_hook
    meta["caption_body"] = eff_cap_body
    meta["caption_text"] = "\n\n".join(p for p in [eff_hook, eff_cap_body, eff_cta] if p)

    asset.hook = eff_hook
    asset.cta = eff_cta

    if visual_direction is not None:
        asset.visual_direction = visual_direction.strip()
        art_brief = dict(meta.get("art_brief") or {})
        art_brief["summary"] = visual_direction.strip()
        meta["art_brief"] = art_brief

    if review_notes is not None:
        meta["review_notes"] = review_notes.strip()

    formula_snap = meta.get("olavo_formula_snapshot")
    if isinstance(formula_snap, dict):
        from modules.copywriter_agent.olavo_studio_service import detect_formula_divergence

        div = detect_formula_divergence(
            formula_snapshot=formula_snap,
            edited_blocks=meta.get("script_blocks") or [],
            edited_hook=eff_hook,
            edited_caption_body=eff_cap_body,
            edited_cta=eff_cta,
            is_regulated=is_regulated_niche(tenant.niche or "", ""),
        )
        meta["formula_divergence_warnings"] = div["warnings"]
        if div["diverged"] and acknowledge_formula_override:
            meta["formula_override_acknowledged"] = True
            meta["formula_override_at"] = datetime.now(timezone.utc).isoformat()
        elif not div["diverged"]:
            meta["formula_override_acknowledged"] = False

    if target_status is not None:
        curr_st = PlanItemStatus(item.status)
        # Flexibiliza avanço fluido dentro da esteira de produção (ex.: planned -> in_review/approved após rascunhar)
        if curr_st == PlanItemStatus.PLANNED and target_status in {
            PlanItemStatus.IN_REVIEW,
            PlanItemStatus.APPROVED,
            PlanItemStatus.READY_MONITORING,
        }:
            item.status = PlanItemStatus.DRAFTING.value
            curr_st = PlanItemStatus.DRAFTING

        if curr_st == PlanItemStatus.DRAFTING and target_status == PlanItemStatus.SCHEDULED:
            item.status = PlanItemStatus.APPROVED.value
            curr_st = PlanItemStatus.APPROVED

        if not can_transition_item_status(curr_st, target_status):
            raise ValueError(
                f"Transição inválida de status na esteira: '{curr_st.value}' -> '{target_status.value}'."
            )

        item.status = target_status.value
        asset_status_map = {
            PlanItemStatus.DRAFTING: "draft",
            PlanItemStatus.IN_REVIEW: "review",
            PlanItemStatus.CHANGES_REQUESTED: "draft",
            PlanItemStatus.APPROVED: "approved",
            PlanItemStatus.SCHEDULED: "approved",
            PlanItemStatus.READY_MONITORING: "ready_monitoring",
            PlanItemStatus.PUBLISHED: "published",
        }
        if target_status in asset_status_map:
            asset.status = asset_status_map[target_status]
        if target_status == PlanItemStatus.READY_MONITORING:
            meta["monitoring_state"] = "watching"
            meta["marked_ready_at"] = datetime.now(timezone.utc).isoformat()
    elif item.status == PlanItemStatus.PLANNED.value:
        item.status = PlanItemStatus.DRAFTING.value

    if asset.body and asset.body.strip() != prev_body.strip() and prev_body.strip():
        meta.setdefault("original_ai_draft", prev_body)

    asset.sources_cited = [meta]
    asset.updated_at = datetime.now(timezone.utc)
    item.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(item)
    db.refresh(asset)

    # Alimenta Style Memory quando o cliente edita o roteiro (com re-hidratação híbrida no cold-start)
    if asset.body and asset.body.strip() != prev_body.strip():
        try:
            record_style_edit_safely(
                db,
                tenant.id,
                piece_id=asset.id,
                format_type=asset.format or "reels",
                ai_draft=prev_body or asset.body,
                client_final=asset.body,
                hook_final=eff_hook,
            )
        except Exception as exc:
            logger.warning("Falha ao atualizar StyleMemory na fila do Estúdio: %s", exc)

    return serialize_production_queue_item(item, asset)


def batch_transition_week_items(
    db: Session,
    *,
    plan: StudioPlan,
    tenant: Tenant,
    item_ids: Sequence[int],
    target_status: PlanItemStatus,
) -> Dict[str, Any]:
    """Aplica transição em lote (ex.: enviar semana p/ revisão, aprovar semana ou colocar semana À Espreita)."""
    target_set = set(item_ids)
    items = [it for it in (plan.items or []) if it.id in target_set and it.tenant_id == tenant.id]
    updated_rows = []
    for it in items:
        row = save_and_transition_queue_item(
            db,
            item=it,
            tenant=tenant,
            target_status=target_status,
        )
        updated_rows.append(row)

    return {
        "success": True,
        "updated_count": len(updated_rows),
        "target_status": target_status.value,
        "items": updated_rows,
    }
