"""
Servico de Gestao do Scout de Conteudo com Controle de Quota e Ciclo de 3 Dias.

Regras de Negocio:
1. Apenas 1 pesquisa externa por dia por tenant para preservar cota de APIs (YouTube, Serper, etc.).
2. Recarregamentos no mesmo dia consom dados ja salvos no banco de dados.
3. Ciclo de 3 dias cumulativo:
   - Dia 1: pesquisa e exibe itens do Dia 1.
   - Dia 2: pesquisa e exibe itens acumulados do Dia 1 + Dia 2, ranqueados pelos mais recentes.
   - Dia 3: pesquisa e exibe itens acumulados do Dia 1 + Dia 2 + Dia 3, ranqueados pelos mais recentes.
   - Dia 4: reinicia a contagem (novo ciclo, Dia 1), exibindo apenas a nova leva.
4. Persistencia definitiva: todos os itens permanecem salvos para sempre em `ScoutItemHistory`,
   permitindo buscas historicas a qualquer momento.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import or_, and_, desc
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database.marco_zero_models import ScoutItemHistory, ScoutRunLog
from database.models import Tenant
from modules.radar.feeds import build_profile
from modules.radar.scout import PILLARS, collect_scout

logger = logging.getLogger(__name__)


def _utcnow():
    return datetime.now(timezone.utc)


def _today_date():
    return datetime.now(timezone.utc).date()


def _item_to_dict(item: ScoutItemHistory) -> Dict[str, Any]:
    """Serializa um ScoutItemHistory para o formato limpo consumido pelo frontend."""
    analytics_data = item.analytics if isinstance(item.analytics, dict) else {}
    analytics_list = analytics_data.get("items")
    if not isinstance(analytics_list, list):
        if isinstance(item.analytics, list):
            analytics_list = item.analytics
        else:
            analytics_list = []

    script_data = item.script_template if isinstance(item.script_template, dict) else {}
    tag = analytics_data.get("tag") or item.pillar.capitalize()
    fit = analytics_data.get("fit", 85)
    kind = analytics_data.get("kind", item.pillar)

    return {
        "id": item.external_id,
        "pillar": item.pillar,
        "kind": kind,
        "title": item.title,
        "tag": tag,
        "format": item.format,
        "fit": fit,
        "matched_terms": analytics_data.get("matched_terms", []),
        "analytics": analytics_list,
        "source": {
            "name": item.source,
            "url": item.source_url,
            "published_at": item.captured_at.isoformat() if item.captured_at else None,
            "captured_at": item.captured_at.isoformat() if item.captured_at else None,
        },
        "detail": {
            "business_link": item.why_it_works or item.summary or "",
            "hook": item.hook or script_data.get("hook", ""),
            "alt_hooks": script_data.get("alt_hooks", []),
            "recommended_format": item.format,
            "template": script_data.get("template", "Estrutura Estratégica"),
            "script": script_data.get("script", []),
            "caveat": script_data.get("caveat", "Hipótese de execução baseada em sinal público."),
        },
    }


def get_active_scout_data(
    db: Session,
    tenant: Tenant,
    force_refresh: bool = False
) -> Dict[str, Any]:
    """
    Obtem o scout do tenant respeitando o limite diario e o ciclo de 3 dias.
    """
    today = _today_date()

    # 1. Verifica se ja houve execucao hoje
    today_run = db.query(ScoutRunLog).filter(
        ScoutRunLog.tenant_id == tenant.id,
        ScoutRunLog.run_date == today
    ).first()

    # Se ja rodou hoje e nao e forcado, recupera direto do banco
    if today_run and not force_refresh:
        # Se o tenant tiver apenas o limite legado (<= 36 itens no total ou < 7 por pilar),
        # forca uma re-coleta expandida para preencher as listas com o acervo completo
        total_in_db = db.query(ScoutItemHistory).filter(ScoutItemHistory.tenant_id == tenant.id).count()
        if total_in_db > 36:
            return _assemble_scout_from_db(db, tenant.id, today_run)

    # 2. Se nao rodou hoje (ou foi forcado), calcula ciclo e executa pesquisa externa
    last_run = db.query(ScoutRunLog).filter(
        ScoutRunLog.tenant_id == tenant.id
    ).order_by(desc(ScoutRunLog.run_date)).first()

    if not last_run:
        cycle_number = 1
        cycle_day = 1
    elif last_run.run_date == today:
        # Se for refresh forcado hoje, mantem o mesmo ciclo e dia
        cycle_number = last_run.cycle_number
        cycle_day = last_run.cycle_day
    else:
        days_diff = (today - last_run.run_date).days
        if days_diff > 3:
            # Mais de 3 dias sem acesso: inicia um novo ciclo limpo
            cycle_number = (last_run.cycle_number or 1) + 1
            cycle_day = 1
        elif last_run.cycle_day >= 3:
            # Concluiu o ciclo de 3 dias: dia 4 reinicia a contagem
            cycle_number = (last_run.cycle_number or 1) + 1
            cycle_day = 1
        else:
            # Continua no ciclo cumulativo atual
            cycle_number = last_run.cycle_number or 1
            cycle_day = last_run.cycle_day + 1

    # Executa a coleta externa com perfil de nicho do cliente enriquecido com CEPs e Oceano Azul do PRISMA (S4)
    merged_keywords: List[str] = []
    raw_tkw = getattr(tenant, "keywords", None)
    if isinstance(raw_tkw, list):
        merged_keywords.extend([str(k).strip() for k in raw_tkw if str(k).strip()])
    elif isinstance(raw_tkw, str) and raw_tkw.strip():
        merged_keywords.extend([k.strip() for k in raw_tkw.split(",") if k.strip()])

    try:
        from modules.prisma_engine.dossier_store import get_dossier_view, get_latest_dossier
        from modules.prisma_engine.subniche_memory import load_subniche_pre_study

        latest_study = get_latest_dossier(db, tenant.id, only_completed=True)
        if latest_study:
            d_view = get_dossier_view(latest_study, version="v2")
            m_ceps = ((d_view.get("market") or {}).get("category_entry_points")) or ((d_view.get("fase_s") or {}).get("category_entry_points")) or []
            for c_obj in m_ceps[:4]:
                if isinstance(c_obj, dict) and c_obj.get("cep"):
                    cep_clean = str(c_obj["cep"]).replace("Quando o cliente busca:", "").replace("Quando", "").strip(" :.")
                    if cep_clean:
                        merged_keywords.append(cep_clean[:70])
        elif getattr(tenant, "subniche_slug", None) or tenant.niche:
            pre = load_subniche_pre_study(
                db,
                macro_slug=getattr(tenant, "macro_niche_slug", None),
                subniche_slug=getattr(tenant, "subniche_slug", None),
                custom_label=getattr(tenant, "custom_niche_label", None),
                fallback_niche_text=tenant.niche,
            ).get("pre_study") or {}
            for c_obj in (pre.get("canonical_ceps") or [])[:3]:
                if isinstance(c_obj, dict) and c_obj.get("cep"):
                    merged_keywords.append(str(c_obj["cep"])[:70])
    except Exception as cep_exc:
        logger.debug("[Scout] Aviso ao enriquecer queries com CEPs PRISMA: %s", cep_exc)

    effective_niche = tenant.niche or getattr(tenant, "custom_niche_label", None) or "Negócios"
    profile = build_profile(effective_niche, merged_keywords or None, tenant.name)
    fresh_scout = collect_scout(profile, force=True, per_pillar=30)

    # 3. Persiste cada item coletado em ScoutItemHistory (salvo para sempre)
    total_saved = 0
    now_dt = _utcnow()

    for p in fresh_scout.get("pillars", []):
        pillar_id = p.get("id")
        for it in p.get("items", []):
            ext_id = it.get("id") or f"{pillar_id}:{abs(hash(it.get('title', '') + it.get('source_url', '')))}"
            
            existing = db.query(ScoutItemHistory).filter(
                ScoutItemHistory.tenant_id == tenant.id,
                ScoutItemHistory.external_id == ext_id
            ).first()

            src_obj = it.get("source") if isinstance(it.get("source"), dict) else {}
            src_name = src_obj.get("name") or str(it.get("source") or "Radar")
            src_url = src_obj.get("url") or str(it.get("source_url") or "")
            detail_obj = it.get("detail") if isinstance(it.get("detail"), dict) else {}
            hook_text = detail_obj.get("hook") or str(it.get("hook") or "")
            why_text = detail_obj.get("business_link") or str(it.get("why_it_works") or "")
            analytics_payload = {
                "items": it.get("analytics") if isinstance(it.get("analytics"), list) else [],
                "tag": it.get("tag", ""),
                "fit": it.get("fit", 85),
                "kind": it.get("kind", pillar_id),
                "matched_terms": it.get("matched_terms", [])
            }

            if existing:
                # Atualiza com as metricas e vincula ao ciclo atual
                existing.pillar = pillar_id
                existing.title = it.get("title", existing.title)
                existing.summary = why_text or existing.summary
                existing.source = src_name
                existing.source_url = src_url
                existing.evidence_level = it.get("evidence_level", existing.evidence_level)
                existing.format = it.get("format", existing.format)
                existing.hook = hook_text or existing.hook
                existing.why_it_works = why_text or existing.why_it_works
                existing.script_template = detail_obj or existing.script_template
                existing.analytics = analytics_payload
                existing.captured_date = today
                existing.captured_at = now_dt
                existing.cycle_number = cycle_number
                existing.cycle_day = cycle_day
            else:
                new_item = ScoutItemHistory(
                    tenant_id=tenant.id,
                    external_id=ext_id,
                    pillar=pillar_id,
                    title=it.get("title", "Sem título"),
                    summary=why_text,
                    source=src_name,
                    source_url=src_url,
                    evidence_level=it.get("evidence_level", "verificada"),
                    format=it.get("format", "Post"),
                    hook=hook_text,
                    why_it_works=why_text,
                    script_template=detail_obj,
                    analytics=analytics_payload,
                    captured_date=today,
                    captured_at=now_dt,
                    cycle_number=cycle_number,
                    cycle_day=cycle_day,
                )
                db.add(new_item)
            total_saved += 1

    # 4. Registra log da execucao diaria
    if today_run:
        today_run.items_count = total_saved
        today_run.sources_summary = fresh_scout.get("sources", [])
        today_run.cycle_number = cycle_number
        today_run.cycle_day = cycle_day
    else:
        run_record = ScoutRunLog(
            tenant_id=tenant.id,
            run_date=today,
            cycle_number=cycle_number,
            cycle_day=cycle_day,
            items_count=total_saved,
            sources_summary=fresh_scout.get("sources", [])
        )
        db.add(run_record)
        today_run = run_record

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing_run = db.query(ScoutRunLog).filter(
            ScoutRunLog.tenant_id == tenant.id,
            ScoutRunLog.run_date == today,
        ).first()
        if existing_run:
            return _assemble_scout_from_db(db, tenant.id, existing_run)
        raise

    return _assemble_scout_from_db(db, tenant.id, today_run, sources_override=fresh_scout.get("sources"))


def _assemble_scout_from_db(
    db: Session,
    tenant_id: int,
    run_log: Optional[ScoutRunLog] = None,
    sources_override: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    """
    Carrega todos os itens salvos cumulativamente para o tenant,
    ranqueados pelos mais recentes em cada um dos 6 pilares.
    """
    all_items = db.query(ScoutItemHistory).filter(
        ScoutItemHistory.tenant_id == tenant_id
    ).order_by(
        desc(ScoutItemHistory.captured_date),
        desc(ScoutItemHistory.captured_at),
        desc(ScoutItemHistory.id)
    ).all()

    # Agrupa por pilar mantendo os mais recentes no topo e sem duplicacoes de titulo
    grouped: Dict[str, List[Dict[str, Any]]] = {p["id"]: [] for p in PILLARS}
    seen_titles: Dict[str, set] = {p["id"]: set() for p in PILLARS}
    for item in all_items:
        if item.pillar in grouped:
            norm_t = (item.title or "").strip().lower()
            if norm_t not in seen_titles[item.pillar]:
                seen_titles[item.pillar].add(norm_t)
                grouped[item.pillar].append(_item_to_dict(item))

    sources = sources_override or (run_log.sources_summary if run_log else []) or []
    created_iso = run_log.created_at.isoformat() if run_log and run_log.created_at else _utcnow().isoformat()

    return {
        "generated_at": created_iso,
        "version": "scout-v2",
        "pillars": [
            {
                **p,
                "count": len(grouped.get(p["id"], [])),
                "items": grouped.get(p["id"], [])
            }
            for p in PILLARS
        ],
        "sources": sources,
    }


def search_historical_scout(
    db: Session,
    tenant_id: int,
    query: Optional[str] = None,
    pillar: Optional[str] = None,
    limit: int = 60
) -> Dict[str, Any]:
    """
    Busca no historico permanente de todos os itens coletados para o tenant.
    Permite filtrar por palavra-chave e/ou pilar.
    """
    q = db.query(ScoutItemHistory).filter(ScoutItemHistory.tenant_id == tenant_id)

    if pillar and pillar != "all":
        q = q.filter(ScoutItemHistory.pillar == pillar)

    if query and query.strip():
        term = f"%{query.strip()}%"
        q = q.filter(
            or_(
                ScoutItemHistory.title.ilike(term),
                ScoutItemHistory.hook.ilike(term),
                ScoutItemHistory.summary.ilike(term),
                ScoutItemHistory.source.ilike(term),
            )
        )

    items = q.order_by(
        desc(ScoutItemHistory.captured_date),
        desc(ScoutItemHistory.captured_at),
        desc(ScoutItemHistory.id)
    ).limit(limit).all()

    total_count = q.count()

    return {
        "total": total_count,
        "returned": len(items),
        "query": query or "",
        "pillar": pillar or "all",
        "items": [_item_to_dict(it) for it in items]
    }
