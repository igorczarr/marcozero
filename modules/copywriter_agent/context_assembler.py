"""MARCO ZERO — Montagem do Contexto Vivo do Cliente para Prompt Caching (`context_assembler.py`)."""
from __future__ import annotations

import hashlib
import json
import logging
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from database.copywriter_models import CopywriterFeedback
from database.marco_zero_models import PrismaEvidence
from database.models import BrandEquity, ClientBriefing, PersonaStudy, Tenant, User
from database.studio_v3_models import StudioPlan
from modules.conversion.attribution_loop import OutcomeStore
from modules.prisma_engine.complete_study_adapter import build_prisma_complete_modules
from modules.prisma_engine.flags import is_prisma_enabled
from modules.prisma_engine.xray_validators import is_regulated_niche
from modules.studio.instagram_analytics import build_deep_instagram_profile
from modules.studio.live_metrics import compute_persona_performance_learnings
from modules.triangulation.style_memory import StyleMemoryStore
from modules.triangulation.style_memory_hydration import ensure_style_memory_hydrated

logger = logging.getLogger("marco_zero.copywriter.context")


def _extract_ig_summary(db: Session, tenant: Tenant, user: Optional[User]) -> Dict[str, Any]:
    effective_user = user
    if effective_user is None and tenant.owner_id:
        effective_user = db.query(User).filter(User.id == tenant.owner_id).first()
    if effective_user is not None:
        try:
            deep = build_deep_instagram_profile(db, effective_user, tenant_id=tenant.id)
            fmt_rows = deep.get("format_breakdown") or []
            top_fmt = next((r["format"] for r in fmt_rows if r.get("is_top_format")), "")
            top_hooks = [
                (p.get("caption") or "").split("\n")[0][:120]
                for p in (deep.get("top_posts") or [])[:3]
                if p.get("caption")
            ]
            return {
                "handle": deep.get("handle") or tenant.social_handle or "",
                "biography": deep.get("biography") or "",
                "followers": deep.get("followers"),
                "engagement_rate_pct": (deep.get("engagement") or {}).get("engagement_rate_pct"),
                "sync_status": deep.get("sync_status") or "pending_sync",
                "top_format": top_fmt,
                "top_hooks": top_hooks,
                "audited_posts_count": (deep.get("engagement") or {}).get("audited_posts_count") or 0,
            }
        except Exception as exc:
            logger.warning("Falha ao ler perfil profundo de Instagram do tenant %s: %s", tenant.id, exc)

    lp = tenant.linkpage_data if isinstance(tenant.linkpage_data, dict) else {}
    ig_real = lp.get("instagram_real") if isinstance(lp.get("instagram_real"), dict) else {}
    return {
        "handle": tenant.social_handle or ig_real.get("username") or "",
        "biography": ig_real.get("biography") or "",
        "followers": ig_real.get("followers"),
        "engagement_rate_pct": ig_real.get("engagement_rate"),
        "sync_status": "synced" if ig_real.get("last_synced_at") else "pending_sync",
        "top_format": "",
        "top_hooks": [],
        "audited_posts_count": len(ig_real.get("recent_posts") or []),
    }


def _extract_prisma_summary(db: Session, tenant: Tenant) -> Dict[str, Any]:
    if not is_prisma_enabled():
        regulated = is_regulated_niche(tenant.niche or "", "")
        return {
            "has_study": False,
            "study_id": None,
            "macro_niche_slug": "",
            "subniche_slug": "",
            "subniche_name": tenant.niche or "",
            "big_idea": "",
            "unique_mechanism": "",
            "commercial_bottleneck": "",
            "ceps": [],
            "competitors": [],
            "voice_quotes": [],
            "valid_evidence_codes": [],
            "is_regulated": regulated,
        }

    study = (
        db.query(PersonaStudy)
        .filter(PersonaStudy.tenant_id == tenant.id)
        .order_by(PersonaStudy.id.desc())
        .first()
    )
    if not study:
        regulated = is_regulated_niche(tenant.niche or "", "")
        return {
            "has_study": False,
            "study_id": None,
            "macro_niche_slug": "",
            "subniche_slug": "",
            "subniche_name": tenant.niche or "",
            "big_idea": "",
            "unique_mechanism": "",
            "commercial_bottleneck": "",
            "ceps": [],
            "competitors": [],
            "voice_quotes": [],
            "valid_evidence_codes": [],
            "is_regulated": regulated,
        }

    evidences = (
        db.query(PrismaEvidence)
        .filter(PrismaEvidence.study_id == study.id)
        .order_by(PrismaEvidence.id.asc())
        .limit(40)
        .all()
    )
    complete = build_prisma_complete_modules(study, tenant, evidences)
    mods = complete.get("modules") or {}
    m1 = mods.get("m1_voice_and_persona") or {}
    m2 = mods.get("m2_competition_and_ads") or {}
    m3 = mods.get("m3_positioning_and_offer") or {}
    m4 = mods.get("m4_funnel_and_ceps") or {}
    tax = complete.get("taxonomy") or {}
    reg = complete.get("regulatory_audit") or {}

    return {
        "has_study": True,
        "study_id": study.id,
        "macro_niche_slug": tax.get("macro_niche_slug") or "",
        "subniche_slug": tax.get("subniche_slug") or "",
        "subniche_name": tax.get("subniche_name") or tenant.niche or "",
        "big_idea": m3.get("big_idea") or "",
        "unique_mechanism": m3.get("unique_mechanism") or "",
        "commercial_bottleneck": m1.get("commercial_bottleneck") or "",
        "objections": (m1.get("objections") or [])[:5],
        "ceps": (m4.get("category_entry_points") or [])[:6],
        "competitors": (m2.get("competitors") or [])[:5],
        "voice_quotes": (m1.get("voice_quotes") or [])[:6],
        "valid_evidence_codes": [e["code"] for e in (complete.get("evidence_index") or []) if e.get("code")],
        "is_regulated": bool(reg.get("regulated", False)),
        "olavo_config_pack": complete.get("olavo_config_pack") or {},
    }


def _extract_past_performance(db: Session, tenant: Tenant) -> Dict[str, Any]:
    """Extrai resultados regressos reais (métricas do plano + conversões atribuídas) para calibrar o Olavo."""
    top_formats: List[str] = []
    top_hooks: List[str] = []
    best_swipe = ""
    try:
        latest_plan = (
            db.query(StudioPlan)
            .filter(StudioPlan.tenant_id == tenant.id)
            .order_by(StudioPlan.id.desc())
            .first()
        )
        if latest_plan is not None:
            learnings = compute_persona_performance_learnings(db, tenant=tenant, plan=latest_plan)
            top_formats = [
                str(r.get("format") or "")
                for r in (learnings.get("format_leaderboard") or [])[:3]
                if r.get("format")
            ]
            top_hooks = [
                str(r.get("title") or "")[:90]
                for r in (learnings.get("top_pieces") or [])[:3]
                if r.get("title")
            ]
            swipe_board = learnings.get("swipe_leaderboard") or []
            if swipe_board and isinstance(swipe_board[0], dict):
                best_swipe = str(swipe_board[0].get("swipe_study") or "")
    except Exception as exc:
        logger.warning("Falha ao ler learnings de performance do tenant %s: %s", tenant.id, exc)

    attributed_winners: List[Dict[str, Any]] = []
    try:
        outcomes = OutcomeStore().list_outcomes(tenant.id)
        for row in outcomes[:5]:
            if int(row.get("leads_generated") or 0) > 0 or float(row.get("revenue_attributed_brl") or 0) > 0:
                attributed_winners.append({
                    "title": str(row.get("piece_title") or "")[:80],
                    "format": str(row.get("format") or ""),
                    "leads": int(row.get("leads_generated") or 0),
                    "revenue_brl": float(row.get("revenue_attributed_brl") or 0),
                })
    except Exception as exc:
        logger.warning("Falha ao ler outcomes atribuídos do tenant %s: %s", tenant.id, exc)

    return {
        "top_formats": top_formats,
        "top_hooks": top_hooks,
        "best_swipe": best_swipe,
        "attributed_winners": attributed_winners[:3],
    }


def _build_stable_system_prompt(
    tenant: Tenant,
    ig: Dict[str, Any],
    briefing_data: Dict[str, Any],
    brand_voice: Dict[str, Any],
    prisma_data: Dict[str, Any],
    style_profile: Dict[str, Any],
    recent_feedbacks: List[Dict[str, Any]],
    past_performance: Optional[Dict[str, Any]] = None,
) -> str:
    reg_block = (
        "TRAVA REGULATÓRIA ATIVA (CFO/CFM/CONAR/OAB/CVM): PROIBIDO prometer resultado garantido, "
        "cura definitiva, 100% garantido ou ausência absoluta de risco."
        if prisma_data["is_regulated"]
        else "Comunique sem promessas irreais ou exageros não comprovados."
    )

    lines = [
        f"# OLAVO — COPYWRITER SÊNIOR DEDICADO DO CLIENTE: {tenant.name} ({ig['handle'] or 'sem @'})",
        f"Nicho / Subnicho: {tenant.niche or prisma_data['subniche_name'] or 'Posicionamento Estratégico'} "
        f"(Macro: {prisma_data['macro_niche_slug'] or 'n/a'})",
        "",
        "## 1. IDENTIDADE DO INSTAGRAM & PERFORMANCE REAL",
        f"- Bio: {ig['biography'] or 'Não sincronizada'}",
        f"- Seguidores: {ig['followers'] if ig['followers'] is not None else 'n/a'} | "
        f"Engajamento: {ig['engagement_rate_pct'] if ig['engagement_rate_pct'] is not None else 'n/a'}% | "
        f"Formato líder: {ig['top_format'] or 'a calibrar'}",
        f"- Ganchos que já rodaram no perfil: {json.dumps(ig['top_hooks'], ensure_ascii=False)}",
        "",
        "## 2. BRIEFING DO NEGÓCIO & TOM DE VOZ",
        f"- Objetivo comercial: {briefing_data.get('business_goal') or 'Autoridade e conversão qualificada'}",
        f"- Proposta única de valor: {briefing_data.get('unique_value_proposition') or 'A definir'}",
        f"- Ecossistema de produtos: {json.dumps(briefing_data.get('product_ecosystem') or {}, ensure_ascii=False)}",
        f"- Tom de voz: {brand_voice.get('tone_of_voice') or 'Direto, lúcido e humano'} | "
        f"Medo sombrio da audiência: {brand_voice.get('shadow_fear') or 'n/a'}",
        f"- Termos tribais: {json.dumps(brand_voice.get('lexicon_tribal') or [], ensure_ascii=False)} | "
        f"Tabus: {json.dumps(brand_voice.get('lexicon_taboo') or [], ensure_ascii=False)}",
        "",
        "## 3. ESTUDO PRISMA DO CLIENTE (ESTRATÉGIA & VOZ REAL)",
        f"- Big Idea: {prisma_data['big_idea'] or 'Não gerada ainda'}",
        f"- Mecanismo Único: {prisma_data['unique_mechanism'] or 'Não definido ainda'}",
        f"- Gargalo comercial central: {prisma_data['commercial_bottleneck'] or 'n/a'}",
        f"- Objeções mapeadas: {json.dumps(prisma_data.get('objections') or [], ensure_ascii=False)}",
        f"- Gatilhos de entrada (CEPs): {json.dumps(prisma_data['ceps'], ensure_ascii=False)}",
        f"- Vozes reais [E0xx]: {json.dumps(prisma_data['voice_quotes'], ensure_ascii=False)}",
        "",
        "## 4. MEMÓRIA DE ESTILO APRENDIDA COM O CLIENTE",
        f"- Edições reais aprendidas: {style_profile.get('learned_edits_count', 0)}",
        f"- Termos preferidos: {json.dumps(style_profile.get('preferred_terms') or [], ensure_ascii=False)}",
        f"- Termos evitados: {json.dumps(style_profile.get('avoided_terms') or [], ensure_ascii=False)}",
        f"- Notas recentes de ajuste de tom: {json.dumps(recent_feedbacks, ensure_ascii=False)}",
        "",
        "## 5. RESULTADOS REGRESSOS & APRENDIZADOS DE CONVERSÃO",
        f"- Formatos líderes no histórico: {json.dumps((past_performance or {}).get('top_formats') or [], ensure_ascii=False)}",
        f"- Peças/ganchos com maior alcance: {json.dumps((past_performance or {}).get('top_hooks') or [], ensure_ascii=False)}",
        f"- Swipe vencedor: {(past_performance or {}).get('best_swipe') or 'em calibração'}",
        f"- Peças com conversão/leads atribuídos: {json.dumps((past_performance or {}).get('attributed_winners') or [], ensure_ascii=False)}",
        "",
        "## 6. REGRAS EDITORIAIS & ESTÚDIO 50/50 (OBRIGATÓRIAS)",
        "- Escreva em português humano, direto, com parágrafos curtos e zero clichês de IA "
        "(proibido: destravar, alavancar, potencializar, ecossistema, sinergia, holístico, atendimento humanizado, "
        "solução completa, diferencial competitivo, excelência, tecnologia de ponta, dossiê).",
        f"- {reg_block}",
        "- ESTÚDIO 50/50: inclua pelo menos 1 bloco explícito com `[SEU TOQUE AUTORAL: ...]` ou "
        "`[SUA PROVA REAL: ...]` para o cliente preencher com um caso real ou bastidor verdadeiro.",
        "- NUNCA invente relatos em 1ª pessoa dentro dos colchetes ('Eu atendi...', 'Meu paciente...').",
        f"- Cite APENAS códigos `[E0xx]` existentes nesta lista: {prisma_data['valid_evidence_codes']}.",
        "",
        "## 6. SCHEMA JSON OBRIGATÓRIO DE RESPOSTA",
        'Retorne EXCLUSIVAMENTE JSON válido com as chaves: '
        '{"title": str, "format": str, "hook": str, '
        '"blocks_50_50": [{"label": str, "type": "estrutura"|"autoral", "text": str}], '
        '"caption": str, "cta": str, "strategic_rationale": str, '
        '"cited_evidences": [str], "swipe_reference_used": str}.',
    ]
    return "\n".join(lines)


def assemble_client_context(
    db: Session,
    tenant: Tenant,
    user: Optional[User] = None,
    style_store: Optional[StyleMemoryStore] = None,
) -> Dict[str, Any]:
    """Monta o Contexto Vivo completo e determinístico do cliente (otimizado para Prompt Caching)."""
    ig = _extract_ig_summary(db, tenant, user)
    prisma_data = _extract_prisma_summary(db, tenant)

    briefing = (
        db.query(ClientBriefing)
        .filter(ClientBriefing.tenant_id == tenant.id)
        .order_by(ClientBriefing.id.desc())
        .first()
    )
    briefing_data = {
        "has_briefing": briefing is not None,
        "business_goal": getattr(briefing, "business_goal", None) or "",
        "unique_value_proposition": getattr(briefing, "unique_value_proposition_raw", None) or "",
        "current_challenges": getattr(briefing, "current_challenges", None) or "",
        "product_ecosystem": getattr(briefing, "product_ecosystem", None) or {},
    }

    brand = db.query(BrandEquity).filter(BrandEquity.tenant_id == tenant.id).first()
    brand_voice = {
        "tone_of_voice": getattr(brand, "tone_of_voice", None) or "",
        "category_pov": getattr(brand, "category_pov", None) or "",
        "shadow_fear": getattr(brand, "shadow_fear", None) or "",
        "archetype": getattr(brand, "archetype", None) or "",
        "lexicon_tribal": getattr(brand, "lexicon_tribal", None) or [],
        "lexicon_taboo": getattr(brand, "lexicon_taboo", None) or [],
    }

    store = style_store or StyleMemoryStore()
    style_profile = ensure_style_memory_hydrated(db, tenant.id, style_store=store)

    fb_rows = (
        db.query(CopywriterFeedback)
        .filter(
            CopywriterFeedback.tenant_id == tenant.id,
            CopywriterFeedback.verdict.in_(["approved", "edited"]),
        )
        .order_by(CopywriterFeedback.id.desc())
        .limit(5)
        .all()
    )
    recent_feedbacks = [
        {"verdict": fb.verdict, "notes": (fb.user_diff_notes or "")[:200]}
        for fb in fb_rows
        if fb.user_diff_notes
    ]

    system_prompt_prefix = _build_stable_system_prompt(
        tenant=tenant,
        ig=ig,
        briefing_data=briefing_data,
        brand_voice=brand_voice,
        prisma_data=prisma_data,
        style_profile=style_profile,
        recent_feedbacks=recent_feedbacks,
        past_performance=_extract_past_performance(db, tenant),
    )
    context_hash = hashlib.sha256(system_prompt_prefix.encode("utf-8")).hexdigest()[:16]

    warnings: List[str] = []
    if is_prisma_enabled() and not prisma_data["has_study"]:
        warnings.append("Estudo PRISMA ainda não gerado para este cliente: execute na aba PRISMA para aprofundar provas e Big Idea.")
    if ig["sync_status"] != "synced":
        warnings.append("Perfil do Instagram ainda não sincronizado com dados reais da conta.")
    if not briefing_data["has_briefing"]:
        warnings.append("Briefing comercial não preenchido em Dados do Negócio.")

    context_summary = {
        "tenant_id": tenant.id,
        "tenant_name": tenant.name,
        "context_hash": context_hash,
        "instagram": ig,
        "prisma": {
            "has_study": prisma_data["has_study"],
            "study_id": prisma_data["study_id"],
            "macro_niche_slug": prisma_data["macro_niche_slug"],
            "subniche_slug": prisma_data["subniche_slug"],
            "subniche_name": prisma_data["subniche_name"],
            "big_idea": prisma_data["big_idea"],
            "unique_mechanism": prisma_data["unique_mechanism"],
            "evidences_count": len(prisma_data["valid_evidence_codes"]),
            "ceps_count": len(prisma_data["ceps"]),
        },
        "briefing": briefing_data,
        "brand_voice": brand_voice,
        "style_memory": style_profile,
        "olavo_config_pack": prisma_data.get("olavo_config_pack") or {},
        "regulatory": {
            "is_regulated": prisma_data["is_regulated"],
            "badge": "Trava Regulatória CFO/CFM/CONAR Ativa" if prisma_data["is_regulated"] else "Sem trava setorial estrita",
        },
        "warnings": warnings,
        "valid_evidence_codes": prisma_data["valid_evidence_codes"],
    }

    return {
        "system_prompt_prefix": system_prompt_prefix,
        "context_hash": context_hash,
        "context_summary": context_summary,
    }
