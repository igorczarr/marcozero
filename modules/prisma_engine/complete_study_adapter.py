"""MARCO ZERO — Adaptador Canônico do Estudo PRISMA Completo em 6 Módulos (`complete_study_adapter.py`).

Unifica estudos PRISMA v1/v2/v3 com sinais enriquecidos (Instagram, Meta Ads, SEO),
citações rastreáveis `[E0xx]`, taxonomia Macro-Nicho -> Subnicho e auditoria regulatória.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List

from database.marco_zero_models import PrismaEvidence
from database.models import PersonaStudy, Tenant
from modules.prisma_engine.xray_validators import find_regulatory_violations, is_regulated_niche
from modules.prisma_intel.gap_field import concise_phrase


def _extract_ev_codes(text: str, valid_codes: set[str]) -> List[str]:
    found = re.findall(r"\bE\d{3,4}\b", text or "")
    out: List[str] = []
    for c in found:
        if (not valid_codes or c in valid_codes) and c not in out:
            out.append(c)
    return out


def _clean_list(raw: Any, limit: int = 8) -> List[Any]:
    return list(raw)[:limit] if isinstance(raw, list) else []


def build_prisma_complete_modules(
    study: PersonaStudy,
    tenant: Tenant,
    evidences: List[PrismaEvidence],
) -> Dict[str, Any]:
    """Constrói o payload estruturado em 6 módulos estratégicos aprofundados do Estudo PRISMA Completo."""
    res = study.synthesis_result if isinstance(study.synthesis_result, dict) else {}
    fase_p = res.get("fase_p") if isinstance(res.get("fase_p"), dict) else {}
    fase_i = res.get("fase_i") if isinstance(res.get("fase_i"), dict) else {}
    fase_s = res.get("fase_s") if isinstance(res.get("fase_s"), dict) else {}
    fase_m = res.get("fase_m") if isinstance(res.get("fase_m"), dict) else {}
    fase_a = res.get("fase_a") if isinstance(res.get("fase_a"), dict) else {}
    persona = res.get("persona") if isinstance(res.get("persona"), dict) else {}
    market = res.get("market") if isinstance(res.get("market"), dict) else {}
    brand_sys = res.get("brand_system") if isinstance(res.get("brand_system"), dict) else {}
    enrichment = res.get("enrichment_v2") if isinstance(res.get("enrichment_v2"), dict) else {}
    taxonomy = res.get("taxonomy") if isinstance(res.get("taxonomy"), dict) else {}
    briefing_sum = res.get("briefing_summary") if isinstance(res.get("briefing_summary"), dict) else {}

    macro_slug = str(study.macro_niche_slug or taxonomy.get("macro_slug") or briefing_sum.get("macro_niche_slug") or "")
    sub_slug = str(study.subniche_slug or taxonomy.get("subniche_slug") or briefing_sum.get("subniche_slug") or "")
    sub_name = str(taxonomy.get("subniche_name") or briefing_sum.get("subniche_name") or tenant.niche or "")

    evidence_index: List[Dict[str, Any]] = []
    valid_codes: set[str] = set()
    for idx, ev in enumerate(evidences or [], start=1):
        code = str(getattr(ev, "code", None) or f"E{idx:03d}")
        valid_codes.add(code)
        evidence_index.append({
            "code": code,
            "platform": getattr(ev, "platform", "web") or "web",
            "territory": getattr(ev, "territory", "geral") or "geral",
            "excerpt": str(getattr(ev, "excerpt", "") or "").strip(),
            "source_url": getattr(ev, "source_url", "") or "",
            "source_title": getattr(ev, "source_title", "") or "",
            "confidence": getattr(ev, "confidence", "moderada") or "moderada",
        })

    if not evidence_index and isinstance((res.get("fase_r") or {}).get("sample_highlights"), list):
        for idx, sh in enumerate(res["fase_r"]["sample_highlights"], start=1):
            code = str(sh.get("code") or f"E{idx:03d}")
            valid_codes.add(code)
            evidence_index.append({
                "code": code,
                "platform": sh.get("platform") or "web",
                "territory": sh.get("territory") or "geral",
                "excerpt": str(sh.get("excerpt") or "").strip(),
                "source_url": sh.get("source_url") or "",
                "source_title": sh.get("source_title") or "",
                "confidence": sh.get("confidence") or "moderada",
            })

    # Vozes orgânicas literais ancoradas em [E0xx] (prioriza PT-BR e descarta boilerplate de agregador)
    def _is_preferred_pt_quote(text: str) -> bool:
        low = text.lower()
        if any(ch in text for ch in ("¿", "¡", "ñ", "Ñ")):
            return False
        if re.search(r"\b(negocio|trabajo|pequeñ|gracias|quiero|clientes en el|comencé)\b", low):
            return False
        return "pesquise reputação de empresas antes de comprar" not in low

    pt_evs = [ev for ev in evidence_index if _is_preferred_pt_quote(ev["excerpt"])]
    fallback_evs = [ev for ev in evidence_index if not _is_preferred_pt_quote(ev["excerpt"])]
    ordered_evs = pt_evs if len(pt_evs) >= 4 else (pt_evs + fallback_evs)
    voice_quotes: List[Dict[str, Any]] = []
    for ev in ordered_evs:
        ex = ev["excerpt"]
        if len(ex) >= 24 and len(voice_quotes) < 8:
            voice_quotes.append({
                "code": ev["code"],
                "platform": ev["platform"],
                "quote": ex[:280],
                "source_url": ev["source_url"],
            })

    # Módulo 1: Voz do Mercado & Persona
    segments = _clean_list(fase_i.get("segments"), 6)
    raw_objections = (
        fase_p.get("objections")
        or persona.get("objections")
        or [concise_phrase(h, 160) for h in (fase_p.get("hypotheses") or []) if concise_phrase(h, 160)]
        or [
            u.get("thought")
            for u in ((persona.get("unspoken") or {}).get("unspoken_items") or [])
            if isinstance(u, dict) and u.get("thought")
        ]
    )
    objections = _clean_list(raw_objections, 8)
    lexicon = _clean_list(persona.get("lexicon") or fase_i.get("lexicon"), 15)
    schwartz_raw = (
        fase_m.get("schwartz_levels")
        or fase_m.get("awareness_angles")
        or (list((fase_m.get("schwartz_arguments") or {}).values()) if isinstance(fase_m.get("schwartz_arguments"), dict) else [])
    )
    schwartz_levels = _clean_list(schwartz_raw, 5)
    jtbd_summary = str(fase_i.get("jtbd_summary") or fase_i.get("core_job") or "")
    if not jtbd_summary and segments and isinstance(segments[0], dict):
        jf = str(segments[0].get("job_functional") or "").strip()
        je = str(segments[0].get("job_emotional") or "").strip()
        jtbd_summary = f"{jf} ({je})".strip(" ()") if (jf or je) else ""
    m1 = {
        "title": "Voz do Mercado & Persona",
        "commercial_bottleneck": str(fase_p.get("commercial_bottleneck") or ""),
        "segments": segments,
        "jtbd_summary": jtbd_summary,
        "objections": objections,
        "lexicon": lexicon,
        "schwartz_levels": schwartz_levels,
        "voice_quotes": voice_quotes,
    }

    # Módulo 2: Concorrência, Instagram & Anúncios Reais
    lp = tenant.linkpage_data if isinstance(tenant.linkpage_data, dict) else {}
    ig_data = enrichment.get("client_instagram") or lp.get("instagram_real") or {}
    meta_ads = enrichment.get("meta_ads") or {}
    seo_dossier = enrichment.get("seo_dossier") or {}
    errc = fase_s.get("errc_matrix") or fase_s.get("blue_ocean") or market.get("errc") or {}
    m2 = {
        "title": "Concorrência, Instagram & Anúncios Reais",
        "client_instagram": ig_data,
        "meta_ads": meta_ads,
        "seo_dossier": seo_dossier,
        "competitors": _clean_list(market.get("competitors") or fase_s.get("competitors"), 8),
        "white_spaces": _clean_list(market.get("white_spaces") or fase_s.get("white_spaces"), 6),
        "errc_matrix": errc,
    }

    # Módulo 3: Posicionamento, Big Idea & Arquitetura de Oferta
    pos_options = _clean_list(fase_s.get("positioning_options"), 4)
    primary_pos = pos_options[0] if pos_options and isinstance(pos_options[0], dict) else {}
    raw_mech = (
        fase_s.get("unique_mechanism")
        or primary_pos.get("right_to_win")
        or brand_sys.get("unique_mechanism")
        or ""
    )
    verbal_from_brand = {
        k: brand_sys[k]
        for k in ("tone_of_voice", "tone_adjectives", "allowed_vocabulary", "forbidden_terms")
        if brand_sys.get(k)
    }
    m3 = {
        "title": "Posicionamento, Big Idea & Arquitetura de Oferta",
        "positioning_options": pos_options,
        "big_idea": str(fase_m.get("big_idea") or primary_pos.get("thesis") or ""),
        "unique_mechanism": concise_phrase(raw_mech, 120, str(raw_mech)),
        "offer_architecture": (
            fase_s.get("offer_architecture")
            or brand_sys.get("offer_architecture")
            or market.get("offer_recommendations")
            or {}
        ),
        "verbal_identity": brand_sys.get("verbal_identity") or fase_m.get("verbal_system") or fase_m.get("tone_of_voice") or verbal_from_brand,
    }

    # Módulo 4: Funil, Gatilhos de Entrada (CEPs) & Ativos Distintivos
    ceps = _clean_list(fase_s.get("category_entry_points") or fase_s.get("ceps"), 12)
    assets_raw = (
        fase_s.get("distinctive_assets")
        or brand_sys.get("distinctive_assets")
        or (fase_m.get("distinctive_brand_assets") or {}).get("signature_concepts")
    )
    assets = _clean_list(assets_raw, 8)
    funnel_raw = (
        fase_s.get("funnel_architecture")
        or fase_m.get("funnel_stages")
        or (list((fase_m.get("schwartz_arguments") or {}).values()) if isinstance(fase_m.get("schwartz_arguments"), dict) else [])
    )
    m4 = {
        "title": "Funil, Gatilhos de Entrada (CEPs) & Ativos Distintivos",
        "category_entry_points": ceps,
        "distinctive_assets": assets,
        "funnel_stages": _clean_list(funnel_raw, 6),
    }

    # Módulo 5: Linha Editorial 60/40 & Banco de Pautas 50/50
    territories = _clean_list(fase_m.get("editorial_territories"), 8)
    topics = _clean_list(
        fase_m.get("topic_bank")
        or fase_m.get("pautas")
        or fase_a.get("content_topics")
        or fase_s.get("opportunity_cards")
        or brand_sys.get("editorial_pillars"),
        24,
    )
    hooks_raw = fase_m.get("hooks") or fase_m.get("copy_5x5") or [
        t.get("hook") for t in territories if isinstance(t, dict) and t.get("hook")
    ]
    hooks = _clean_list(hooks_raw, 12)
    m5 = {
        "title": "Linha Editorial 60/40 & Banco de Pautas 50/50",
        "editorial_ratio": {"brand_building_pct": 60, "commercial_activation_pct": 40},
        "editorial_territories": territories,
        "hooks": hooks,
        "topic_bank": topics,
        "studio_50_50_rule": (
            "50% estrutura validada + evidências [E0xx] e 50% espaços livres "
            "[SEU TOQUE AUTORAL] / [SUA PROVA REAL] para preenchimento humano."
        ),
    }

    # Módulo 6: Plano de Ação, Prioridades & Metas
    raw_roadmap = fase_a.get("priorities") or fase_a.get("plan_90_days") or fase_a.get("actions") or fase_a.get("roadmap")
    if isinstance(raw_roadmap, dict):
        roadmap_list: List[Any] = [
            {"period": k, **v} if isinstance(v, dict) else {"period": k, "detail": v}
            for k, v in raw_roadmap.items()
        ]
    else:
        roadmap_list = _clean_list(raw_roadmap, 12)
    if not roadmap_list:
        roadmap_list = _clean_list(fase_a.get("kpis"), 12)
    actions = roadmap_list[:12]
    m6 = {
        "title": "Plano de Ação, Prioridades & Metas",
        "horizon_priorities": actions,
        "quick_wins_7d": _clean_list(fase_a.get("quick_wins") or fase_a.get("experiments"), 6),
        "dual_horizon_goals_framework": {
            "long_term_brand": ["Contas Alcançadas no Período", "Novos Seguidores Qualificados", "Cobertura de CEPs"],
            "short_term_activation": ["Leads Qualificados", "Reuniões / Diagnósticos Agendados", "Receita Atribuída (R$)"],
        },
        "quality_gate": (res.get("audit") or {}).get("quality_gate") or {},
    }

    # Auditoria regulatória nos textos autorais dos módulos
    regulated = is_regulated_niche(tenant.niche or "", macro_slug)
    audit_payload = {"m1": m1, "m3": m3, "m4": m4, "m5": m5, "m6": m6}
    violations = find_regulatory_violations(audit_payload, regulated=regulated)

    return {
        "schema": "prisma_complete_6_modules_v1",
        "study_id": study.id,
        "tenant_id": tenant.id,
        "client_name": tenant.name,
        "social_handle": tenant.social_handle or "",
        "niche": tenant.niche or "",
        "status": study.status,
        "generated_at": res.get("generated_at") or (study.completed_at.isoformat() if study.completed_at else None),
        "taxonomy": {
            "macro_niche_slug": macro_slug,
            "subniche_slug": sub_slug,
            "subniche_name": sub_name,
        },
        "regulatory_audit": {
            "regulated": regulated,
            "passed": len(violations) == 0,
            "violations": violations,
        },
        "stats": {
            "total_evidences": len(evidence_index),
            "voice_quotes_count": len(voice_quotes),
            "ceps_count": len(ceps),
            "territories_count": len(territories),
        },
        "modules": {
            "m1_voice_and_persona": m1,
            "m2_competition_and_ads": m2,
            "m3_positioning_and_offer": m3,
            "m4_funnel_and_ceps": m4,
            "m5_editorial_and_topics": m5,
            "m6_action_and_goals": m6,
        },
        "olavo_config_pack": build_olavo_prisma_config(
            client_name=tenant.name,
            social_handle=tenant.social_handle or "",
            niche=tenant.niche or "",
            taxonomy={"macro_niche_slug": macro_slug, "subniche_slug": sub_slug, "subniche_name": sub_name},
            regulated=regulated,
            m1=m1,
            m3=m3,
            m4=m4,
            m5=m5,
        ),
        "evidence_index": evidence_index,
        "cited_evidence_codes": _extract_ev_codes(str(audit_payload), valid_codes),
    }


def build_olavo_prisma_config(
    *,
    client_name: str,
    social_handle: str,
    niche: str,
    taxonomy: Dict[str, Any],
    regulated: bool,
    m1: Dict[str, Any],
    m3: Dict[str, Any],
    m4: Dict[str, Any],
    m5: Dict[str, Any],
) -> Dict[str, Any]:
    """Módulo de Saída do PRISMA para configurar o Olavo no modo estratégico do cliente."""
    return {
        "schema": "olavo_prisma_config_v1",
        "client_identity": {
            "name": client_name,
            "handle": social_handle,
            "niche": niche,
            "macro_niche_slug": taxonomy.get("macro_niche_slug") or "",
            "subniche_slug": taxonomy.get("subniche_slug") or "",
            "subniche_name": taxonomy.get("subniche_name") or niche,
        },
        "persona_anchors": {
            "commercial_bottleneck": m1.get("commercial_bottleneck") or "",
            "jtbd_summary": m1.get("jtbd_summary") or "",
            "objections": (m1.get("objections") or [])[:6],
            "lexicon": (m1.get("lexicon") or [])[:12],
            "schwartz_levels": (m1.get("schwartz_levels") or [])[:4],
            "voice_quotes": (m1.get("voice_quotes") or [])[:6],
        },
        "positioning_core": {
            "big_idea": m3.get("big_idea") or "",
            "unique_mechanism": m3.get("unique_mechanism") or "",
            "offer_architecture": m3.get("offer_architecture") or {},
            "verbal_identity": m3.get("verbal_identity") or {},
        },
        "editorial_matrix": {
            "editorial_ratio": m5.get("editorial_ratio") or {"brand_building_pct": 60, "commercial_activation_pct": 40},
            "editorial_territories": (m5.get("editorial_territories") or [])[:6],
            "category_entry_points": (m4.get("category_entry_points") or [])[:8],
            "base_hooks": (m5.get("hooks") or [])[:8],
        },
        "brand_guardrails": {
            "distinctive_assets": (m4.get("distinctive_assets") or [])[:6],
            "is_regulated": bool(regulated),
            "studio_50_50_rule": m5.get("studio_50_50_rule") or "",
        },
    }
