"""
MARCO ZERO - Motor Integrado do Estúdio de Conteúdo (OverDelivery).

Responsável por:
1. Validar o Gate de Pré-requisitos do Estúdio (Formulário do Negócio + Estudo 4 Pilares entregue).
2. Extrair o DNA completo dos 4 Pilares (Persona VoC, Mercado, Branding/Inimigo Comum, Estratégia/Copy).
3. Gerar a Linha Editorial Pré-Feita peça a peça (60% Marca / 40% Vendas) alinhada ao Estudo.
4. Fornecer o catálogo de Templates 50/50 (Reels, Carrossel, Post Estático, Stories) e
   Templates de Legenda baseados no Swipe File, com pontos de personalização destacados e
   sugestões contextualizadas vindas do Estudo.
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import desc
from sqlalchemy.orm import Session

from database.marco_zero_models import ContentAsset, Opportunity
from database.models import ClientBriefing, PersonaStudy, Tenant, User
from modules.prisma_engine.dossier_store import (
    get_dossier_view,
    get_latest_dossier,
    get_latest_study_attempt,
)
from modules.prisma_engine.flags import is_prisma_enabled
from modules.prisma_engine.provenance import (
    extract_non_default_business_profile,
    is_any_stock_string,
    is_stock_default_value,
)
from modules.triangulation.swipe_indexer import SwipeBlueprintIndexer


STAFF_ROLES = {"admin", "analyst", "manager", "gestor"}


def _clean(val: Any, fallback: str = "") -> str:
    if val is None:
        return fallback
    text = str(val).strip()
    return text if text else fallback


def _short_keyword(niche: str, fallback: str = "METODO") -> str:
    tokens = re.findall(r"[A-Za-zÀ-ÿ]{4,}", niche or "")
    for t in tokens:
        norm = t.upper()
        if norm not in {"PARA", "COM", "GESTAO", "MERCADO", "NEGOCIOS", "EMPRESAS"}:
            return norm[:14]
    return fallback


def _usable_or(val: Any, fallback: str) -> str:
    txt = str(val or "").strip()
    if not txt or txt.startswith("[sem evidência"):
        return fallback
    return txt


def _extract_dna_lexicon_terms(dna: Dict[str, Any]) -> List[str]:
    raw_lex = dna.get("lexicon")
    if not isinstance(raw_lex, list):
        return []
    terms: List[str] = []
    for item in raw_lex:
        t = str(item.get("term") if isinstance(item, dict) else item or "").strip()
        if t and not t.startswith("[sem evidência"):
            terms.append(t)
    return terms


def build_voice_bank_hook_suggestions(dna: Dict[str, Any], limit: int = 5) -> List[Dict[str, Any]]:
    """
    Helper de S3 para `ContentAsset` e transposição de Swipe File:
    gera ganchos prontos para uso ancorados diretamente no Banco de Voz (`voice_bank`)
    e no Léxico Distintivo (`lexicon`) da Persona ML.
    """
    vb = dna.get("voice_bank") if isinstance(dna.get("voice_bank"), list) else []
    lex_terms = _extract_dna_lexicon_terms(dna)
    mechanism = _usable_or(dna.get("unique_mechanism"), "nosso método")
    niche = _usable_or(dna.get("niche"), "seu mercado")

    out: List[Dict[str, Any]] = []
    for idx, entry in enumerate(vb[:limit]):
        if isinstance(entry, dict):
            q = str(entry.get("quote") or "").strip()
            code = str(entry.get("code") or "")
            emo = str(entry.get("emotion") or "tensao")
            anchors = list(entry.get("lexical_anchors") or [])
        else:
            q = str(entry or "").strip()
            code = ""
            emo = "tensao"
            anchors = []
        if not q:
            continue
        lex_focus = anchors[0] if anchors else (lex_terms[idx % len(lex_terms)] if lex_terms else niche)
        out.append({
            "hook": f'“{q[:135]}” — por que {lex_focus} exige {mechanism}',
            "voice_quote": q,
            "evidence_code": code,
            "emotion": emo,
            "lexical_anchor": lex_focus,
        })
    return out


def _adapt_text_to_persona_world(text: str, dna: Dict[str, Any]) -> str:
    """
    Traduz variáveis entre colchetes e termos setoriais do exemplo original da carta
    (ex.: FIIs, ações na Bolsa, dividend yield, aluguel vs. imóvel) para o universo
    da Persona do cliente em português natural e fluido — usando o **Léxico Distintivo**
    e o **Banco de Voz** reais quando disponíveis (DNA v2 — S3).
    """
    if not text:
        return ""
    niche = _usable_or(dna.get("niche"), "seu mercado")
    brand = _usable_or(dna.get("brand_name"), "sua marca")
    mechanism = _usable_or(dna.get("unique_mechanism"), "nosso método")
    offer = _usable_or(dna.get("offer"), "nosso acompanhamento")
    kw = _usable_or(dna.get("cta_keyword"), "DIAGNOSTICO")

    lex_terms = _extract_dna_lexicon_terms(dna)
    primary_lex = lex_terms[0] if len(lex_terms) >= 1 else ""
    secondary_lex = lex_terms[1] if len(lex_terms) >= 2 else primary_lex
    vb = dna.get("voice_bank") if isinstance(dna.get("voice_bank"), list) else []
    top_vb_quote = ""
    if vb:
        first_vb = vb[0]
        top_vb_quote = str(first_vb.get("quote") if isinstance(first_vb, dict) else first_vb or "").strip()

    out = text.strip()
    # 1. Substitui variáveis entre colchetes do template do Módulo 3 com termos curtos e naturais + DNA v2
    out = re.sub(r"\[(?:nicho|mercado/rotina/setor|mercado|setor|seu mercado|área|area)\]", niche, out, flags=re.I)
    out = re.sub(r"\[(?:marca|sua marca|empresa|nome da marca)\]", brand, out, flags=re.I)
    out = re.sub(r"\[(?:mecanismo|nome do método|nome do metodo|método|metodo|seu método)\]", mechanism, out, flags=re.I)
    out = re.sub(r"\[(?:oferta|produto|serviço|servico|programa)\]", offer, out, flags=re.I)
    out = re.sub(r"\[(?:palavra-chave|cta)\]", kw, out, flags=re.I)
    out = re.sub(r"\[(?:público|publico|perfil do cliente|leitor)\]", f"Quem atua e decide em {niche}", out, flags=re.I)
    if primary_lex:
        out = re.sub(r"\[(?:termo_tribal|léxico|lexico|dor_especifica)\]", primary_lex, out, flags=re.I)
    if top_vb_quote:
        out = re.sub(r"\[(?:voz_cliente|citacao_real|citação_real)\]", top_vb_quote[:140], out, flags=re.I)

    # 2. Se o nicho do cliente NÃO for investimentos financeiros, adapta jargões estritamente financeiros
    # ancorando nos termos reais do Léxico Distintivo da persona (DNA v2) quando medidos!
    niche_low = niche.lower()
    is_finance_client = any(k in niche_low for k in ("finan", "invest", "bolsa", "fii", "patrim", "renda", "cripto", "banco", "contab"))
    if not is_finance_client:
        trad_model = f"abordagens comuns sobre {primary_lex}" if primary_lex else "o caminho tradicional do mercado"
        opp_lex = f"critérios reais sobre {secondary_lex}" if secondary_lex else "oportunidades fora do radar óbvio"
        domain_swaps = [
            (r"\bcomprar (?:a )?casa própria\b", f"insistir em {trad_model}"),
            (r"\bcomprar um imóvel\b", f"investir em {trad_model}"),
            (r"\bimóvel físico\b", trad_model),
            (r"\bfundos? imobiliários?\b", f"método estruturado ({mechanism})"),
            (r"\bFIIs?\b", f"processos do {mechanism}"),
            (r"\baluguel versus prestação\b", f"atalho improvisado versus domínio de {primary_lex or 'processo'}"),
            (r"\bcompra\s*x\s*aluguel\b", f"{trad_model} x {mechanism}"),
            (r"\bpagar aluguel é jogar dinheiro fora\b", "investir em método antes de escalar é perda de tempo"),
            (r"\baluguel é jogar dinheiro fora\b", "estruturar o processo antes de acelerar é perda de tempo"),
            (r"\bdividend yield alto\b", "promessa de resultado rápido e fácil"),
            (r"\bdividendos\b", "resultados consistentes"),
            (r"\bmarcação a mercado\b", "mudança de cenário no meio da execução"),
            (r"\btítulos? públicos?\b", "pilares estruturais do método"),
            (r"\btítulo com cupom semestral\b", "ciclo planejado de entregas e retorno"),
            (r"\bcupom semestral\b", "marco periódico de resultado"),
            (r"\bcupom\b", "retorno intermediário"),
            (r"\bações pouco negociadas\b", opp_lex),
            (r"\bação pouco negociada\b", opp_lex),
            (r"\bna Bolsa\b", f"em {niche}"),
            (r"\bem Bolsa\b", f"em {niche}"),
            (r"\bcarteira de investimentos\b", f"estratégia de {primary_lex}" if primary_lex else "estratégia da operação"),
            (r"\brevisão de carteira\b", "sessão de diagnóstico e revisão estratégica"),
            (r"\bpublicação financeira\b", f"consultoria ou solução em {niche}"),
            (r"\bdo investidor\b", "do cliente"),
            (r"\bo investidor\b", "o decisor"),
            (r"\binvestidores\b", "decisores e clientes"),
        ]
        for pat, repl in domain_swaps:
            out = re.sub(pat, repl, out, flags=re.I)

    return out


# =====================================================================
# 1. EXTRAÇÃO DO DNA DOS 4 PILARES + VALIDAÇÃO DO GATE DO ESTÚDIO
# =====================================================================

def extract_study_dna_and_gate(
    db: Session,
    tenant: Tenant,
    current_user: User,
) -> Dict[str, Any]:
    """
    Inspeciona o banco para verificar os pré-requisitos reais do Estúdio e extrair
    os 4 pilares do Estudo Estratégico do cliente.
    """
    is_staff = (current_user.role or "").lower() in STAFF_ROLES

    briefing = (
        db.query(ClientBriefing)
        .filter(ClientBriefing.tenant_id == tenant.id)
        .first()
    )
    prisma_active = is_prisma_enabled()
    latest_completed = get_latest_dossier(db, tenant.id, only_completed=True) if prisma_active else None
    latest_attempt = get_latest_study_attempt(db, tenant.id) if prisma_active else None
    latest_study = latest_completed or latest_attempt
    opportunities = (
        db.query(Opportunity)
        .filter(Opportunity.tenant_id == tenant.id)
        .order_by(desc(Opportunity.relevance_score))
        .limit(5)
        .all()
    )

    raw_data_dict = briefing.raw_data if (briefing and isinstance(briefing.raw_data, dict)) else {}
    bp_meta = raw_data_dict.get("business_profile_meta") if isinstance(raw_data_dict.get("business_profile_meta"), dict) else {}
    non_default_bp = extract_non_default_business_profile(raw_data_dict)

    # Chaves de raw_data que espelham campos de business_profile
    _RAW_TO_BP_FIELD = {
        "project_name": "brand_name",
        "niche": "niche",
        "expert_instagram": "instagram_handle",
        "founder_name": "founder_name",
        "problem_solved": "core_promise",
        "voice_objections": "core_pain",
        "voice_common_complaint": "false_belief",
        "differentiation": "unique_mechanism",
        "ticket_price": "flagship_price",
        "delivery_format": "delivery_format",
        "buyer_occupation": "target_buyer_role",
        "current_tone": "tone_of_voice",
        "attention_thief": "common_enemy",
    }

    def _is_valid_declared_entry(key: str, val: Any) -> bool:
        if val is None or str(val).strip() in {"", "{}", "[]", "None"}:
            return False
        mapped_bp = _RAW_TO_BP_FIELD.get(key, key)
        m_src = (bp_meta.get(mapped_bp) or {}).get("source") if isinstance(bp_meta.get(mapped_bp), dict) else None
        if m_src == "default":
            return False
        if m_src in ("declared", "prisma_accepted"):
            return True
        # Quando não há meta explícita, bloqueia placeholders estáticos conhecidos do Meu Negócio
        if mapped_bp in ("monthly_revenue_tier", "brand_archetype", "core_pain", "core_desire", "sales_objection",
                         "daily_symptoms", "false_belief", "unique_mechanism", "common_enemy", "tone_of_voice",
                         "hidden_problem", "forbidden_terms"):
            if is_stock_default_value(mapped_bp, val) or is_any_stock_string(val):
                return False
        return True

    briefing_answers: Dict[str, Any] = {}
    # 1. Incorpora campos não-default de business_profile
    for bpk, bpv in non_default_bp.items():
        if not isinstance(bpv, (dict, list)) and str(bpv).strip():
            briefing_answers[bpk] = bpv

    # 2. Incorpora raw_data e answers estruturados (exceto dicionários de controle/meta e defaults estáticos)
    _SKIP_DICT_KEYS = {"business_profile", "business_profile_meta", "study_draft", "studio_dna_overrides"}
    if briefing:
        for raw_src in (briefing.raw_data, briefing.answers):
            if isinstance(raw_src, dict):
                for k, v in raw_src.items():
                    if k in _SKIP_DICT_KEYS:
                        continue
                    if isinstance(v, dict):
                        for sub_k, sub_v in v.items():
                            if _is_valid_declared_entry(sub_k, sub_v):
                                briefing_answers[sub_k] = sub_v
                    elif _is_valid_declared_entry(k, v):
                        briefing_answers[k] = v

    _CONTROL_KEYS = {
        "study_status",
        "study_form_submitted",
        "study_form_submitted_at",
        "business_profile_updated_at",
        "active_positioning",
        "value_proposition",
        "elevator_pitch",
    }
    filled_keys = [
        k for k, v in briefing_answers.items()
        if k not in _CONTROL_KEYS and v is not None and str(v).strip() not in {"", "{}", "[]", "None"}
    ]
    form_completed = bool(
        (briefing and (len(filled_keys) >= 3 or bool(briefing.project_name and briefing.niche)))
        or tenant.onboarding_completed_at is not None
        or (
            tenant.falsa_crenca
            and not is_stock_default_value("false_belief", tenant.falsa_crenca)
            and tenant.maior_medo
            and not is_stock_default_value("core_pain", tenant.maior_medo)
        )
    )

    if prisma_active:
        study_result = get_dossier_view(latest_completed, version="v2") if latest_completed else {}
        study_status = (
            latest_attempt.status
            if (latest_attempt and latest_completed is None)
            else ("complete" if latest_completed else "not_started")
        )
        study_delivered = bool(
            (latest_completed is not None and bool(study_result))
            or (
                tenant.map_status == "ready"
                and form_completed
                and (tenant.falsa_crenca or tenant.transformacao_desejada)
            )
        )
        prisma_ready = bool(form_completed and study_delivered)
    else:
        study_result = {}
        study_status = "ready" if form_completed else "not_started"
        study_delivered = bool(form_completed)
        prisma_ready = bool(form_completed)
    studio_unlocked = bool(prisma_ready)

    # Extração estruturada dos 4 pilares (PRISMA + Briefing + Tenant) com Proveniência Explícita (B10)
    fase_p = study_result.get("fase_p") or {}
    fase_r = study_result.get("fase_r") or {}
    fase_i = study_result.get("fase_i") or {}
    fase_s = study_result.get("fase_s") or {}
    fase_m = study_result.get("fase_m") or {}
    briefing_summary = study_result.get("briefing_summary") or {}

    dna_provenance: Dict[str, Dict[str, Any]] = {}
    missing_evidence_fields: List[str] = []
    evidence_backed_fields: List[str] = []
    declared_only_fields: List[str] = []

    def _clean_tenant_attr(val: Any, bp_field: str) -> str:
        if not val or is_stock_default_value(bp_field, val):
            return ""
        m_src = (bp_meta.get(bp_field) or {}).get("source") if isinstance(bp_meta.get(bp_field), dict) else None
        if m_src == "default":
            return ""
        return _clean(val)

    def _resolve_field(
        field_key: str,
        label: str,
        prisma_candidates: List[Any],
        declared_candidates: List[Any],
        identity_fallback: Optional[str] = None,
    ) -> str:
        for pc in prisma_candidates:
            cleaned = _clean(pc)
            if cleaned:
                dna_provenance[field_key] = {
                    "source": "prisma",
                    "evidence_backed": True,
                    "status": "verificado_prisma",
                }
                evidence_backed_fields.append(field_key)
                return cleaned
        for dc in declared_candidates:
            cleaned = _clean(dc)
            if cleaned:
                dna_provenance[field_key] = {
                    "source": "declared",
                    "evidence_backed": False,
                    "status": "declarado_cliente",
                }
                declared_only_fields.append(field_key)
                return cleaned

        missing_evidence_fields.append(field_key)
        dna_provenance[field_key] = {
            "source": "unverified",
            "evidence_backed": False,
            "status": "sem_evidencia",
        }
        if identity_fallback is not None:
            return identity_fallback
        return f"[sem evidência: {label}]"

    brand_name = _resolve_field(
        "brand_name",
        "nome da marca",
        [briefing_summary.get("study_name")],
        [
            briefing_answers.get("brand_name"),
            briefing_answers.get("project_name"),
            _clean_tenant_attr(tenant.name, "brand_name"),
        ],
        identity_fallback="Sua Marca",
    )
    niche = _resolve_field(
        "niche",
        "nicho de atuação",
        [briefing_summary.get("business_type")],
        [
            briefing_answers.get("niche"),
            _clean_tenant_attr(tenant.niche, "niche"),
        ],
        identity_fallback="Seu Mercado",
    )
    offer = _resolve_field(
        "offer",
        "oferta principal",
        [(fase_m.get("verbal_system") or {}).get("value_proposition")],
        [
            briefing_answers.get("offer_description"),
            briefing_answers.get("mainOffer"),
            briefing_answers.get("core_promise"),
            _clean_tenant_attr(tenant.transformacao_desejada, "core_promise"),
        ],
    )

    # Pilar 1: Persona (VoC & Persona ML v2 — S3)
    persona_v2 = study_result.get("persona") if isinstance(study_result.get("persona"), dict) else {}
    copy_profile_v2 = study_result.get("copy_profile") if isinstance(study_result.get("copy_profile"), dict) else {}
    raw_claims_list = study_result.get("claims") if isinstance(study_result.get("claims"), list) else []

    voice_bank_v2 = persona_v2.get("voice_bank") if isinstance(persona_v2.get("voice_bank"), list) else []
    lexicon_v2 = persona_v2.get("lexicon") if isinstance(persona_v2.get("lexicon"), list) else []
    emotions_v2 = persona_v2.get("emotions") if isinstance(persona_v2.get("emotions"), dict) else {}
    status_vocab_v2 = persona_v2.get("status_vocabulary") if isinstance(persona_v2.get("status_vocabulary"), dict) else {}
    subpersonas_v2 = persona_v2.get("subpersonas") if isinstance(persona_v2.get("subpersonas"), list) else []

    segments = fase_i.get("segments") or subpersonas_v2 or []
    first_seg = segments[0] if isinstance(segments, list) and segments else {}
    highlights = fase_r.get("sample_highlights") or []
    first_highlight = highlights[0] if isinstance(highlights, list) and highlights else {}
    odi_outcomes = fase_i.get("odi_outcomes") or persona_v2.get("odi_outcomes") or []
    first_odi = odi_outcomes[0] if isinstance(odi_outcomes, list) and odi_outcomes else {}

    first_vb_quote = ""
    if voice_bank_v2:
        vb0 = voice_bank_v2[0]
        first_vb_quote = str(vb0.get("quote") if isinstance(vb0, dict) else vb0 or "").strip()

    persona_pain = _resolve_field(
        "persona_pain",
        "dor central da persona",
        [first_seg.get("anxieties")],
        [
            briefing_answers.get("core_pain"),
            briefing_answers.get("problem_solved"),
            briefing_answers.get("voice_common_complaint"),
            _clean_tenant_attr(tenant.maior_medo, "core_pain"),
        ],
    )
    persona_desire = _resolve_field(
        "persona_desire",
        "desejo / resultado esperado da persona",
        [first_odi.get("outcome"), first_seg.get("job_emotional")],
        [
            briefing_answers.get("core_desire"),
            briefing_answers.get("tangible_result"),
            briefing_answers.get("goal_short"),
            _clean_tenant_attr(tenant.transformacao_desejada, "core_desire"),
        ],
    )
    persona_quote = _resolve_field(
        "persona_quote",
        "citação literal da persona",
        [first_highlight.get("excerpt"), first_vb_quote],
        [
            briefing_answers.get("voice_dm_questions"),
            briefing_answers.get("voice_common_question"),
        ],
    )
    persona_objection = _resolve_field(
        "persona_objection",
        "objeção real de compra",
        [first_seg.get("habit_inertia")],
        [
            briefing_answers.get("sales_objection"),
            briefing_answers.get("voice_objections"),
        ],
    )

    # Pilar 2: Mercado & Radar
    market_bottleneck = _resolve_field(
        "market_bottleneck",
        "gargalo comercial do mercado",
        [fase_p.get("commercial_bottleneck")],
        [
            briefing_answers.get("competitor_weaknesses"),
            briefing_answers.get("competitor_1"),
        ],
    )
    radar_signals = [
        {
            "id": o.id,
            "title": o.title,
            "summary": o.summary,
            "angle": (o.recommended_action or {}).get("editorial_angle") or o.summary,
            "relevance_score": round(float(o.relevance_score or 85), 1),
        }
        for o in opportunities
    ]

    # Pilar 3: Branding & Inimigo Comum
    pos_options = fase_s.get("positioning_options") or []
    top_pos = pos_options[0] if isinstance(pos_options, list) and pos_options else {}
    errc = fase_s.get("errc_matrix") or {}
    eliminar_list = errc.get("eliminar") if isinstance(eliminar_list := errc.get("eliminar"), list) else []
    verbal_sys = fase_m.get("verbal_system") or {}

    common_enemy = _resolve_field(
        "common_enemy",
        "inimigo comum da categoria",
        [eliminar_list[0] if eliminar_list else ""],
        [
            briefing_answers.get("common_enemy"),
            briefing_answers.get("attention_thief"),
            _clean_tenant_attr(tenant.falsa_crenca, "false_belief"),
        ],
    )
    positioning_thesis = _resolve_field(
        "positioning_thesis",
        "tese de posicionamento",
        [top_pos.get("thesis"), verbal_sys.get("value_proposition")],
        [briefing_answers.get("differentiation")],
    )
    unique_mechanism = _resolve_field(
        "unique_mechanism",
        "mecanismo único",
        [top_pos.get("right_to_win"), top_pos.get("name")],
        [
            briefing_answers.get("unique_mechanism"),
            briefing_answers.get("differentiation"),
            offer if not offer.startswith("[sem evidência") else "",
        ],
    )
    voice_tone = _resolve_field(
        "voice_tone",
        "tom de voz da marca",
        [verbal_sys.get("voice_tone"), verbal_sys.get("brand_voice")],
        [
            briefing_answers.get("tone_of_voice"),
            briefing_answers.get("current_tone"),
            briefing_answers.get("adjectives_want"),
        ],
    )

    # Pilar 4: Estratégia (Copy Schwartz + Territórios Editoriais 60/40)
    raw_territories = fase_m.get("editorial_territories") or []
    editorial_territories: List[Dict[str, str]] = []
    if isinstance(raw_territories, list):
        for t in raw_territories[:6]:
            if isinstance(t, dict) and t.get("name"):
                editorial_territories.append({
                    "name": _clean(t.get("name")),
                    "hook": _clean(t.get("hook")),
                    "angle": _clean(t.get("angle")),
                })

    if len(editorial_territories) < 4:
        editorial_territories = [
            {
                "name": "Quebra de Mito & Inimigo Comum",
                "hook": f"Por que {common_enemy} mantém seu público travado",
                "angle": f"Desmontar falsas crenças em {niche} com lógica cirúrgica.",
            },
            {
                "name": "Mecanismo Único & Autoridade Técnica",
                "hook": f"Como {unique_mechanism} resolve o que a abordagem rasa ignora",
                "angle": "Demonstrar domínio técnico traduzindo a dor real da persona.",
            },
            {
                "name": "Bastidores, Provas & Estudo de Caso",
                "hook": "O detalhe invisível que separa o amador do especialista disputado",
                "angle": "Tangibilizar resultados reais sem parecer autopromoção.",
            },
            {
                "name": "Diagnóstico & Conversão Qualificada",
                "hook": f"O teste rápido para saber se você está perdendo resultado em {niche}",
                "angle": "Converter audiência consciente em conversas no Direct.",
            },
        ]

    raw_schwartz = fase_m.get("schwartz_arguments") or {}
    schwartz_arguments: List[Dict[str, str]] = []
    if isinstance(raw_schwartz, dict):
        for k, v in raw_schwartz.items():
            if isinstance(v, dict):
                schwartz_arguments.append({
                    "stage": _clean(v.get("stage") or k),
                    "headline": _clean(v.get("headline")),
                    "core_argument": _clean(v.get("core_argument")),
                })

    cta_keyword = _short_keyword(niche, "METODO")

    # Calcula `prisma_readiness` (B10: nível real de profundidade, confiança, frescor e lacunas)
    stats = study_result.get("stats") or {}
    total_evidences = int(stats.get("total_evidences") or len(fase_r.get("evidence_codes") or []))
    study_depth = (
        ((latest_completed.platforms_config or {}).get("depth") if latest_completed and isinstance(latest_completed.platforms_config, dict) else None)
        or briefing_summary.get("depth")
        or ""
    ).lower()

    stale = False
    bp_updated_iso = raw_data_dict.get("business_profile_updated_at")
    if latest_completed and bp_updated_iso:
        try:
            bp_dt = datetime.fromisoformat(str(bp_updated_iso).replace("Z", "+00:00"))
            if bp_dt.tzinfo is None:
                bp_dt = bp_dt.replace(tzinfo=timezone.utc)
            st_dt = latest_completed.completed_at or latest_completed.created_at
            if st_dt is not None:
                if st_dt.tzinfo is None:
                    st_dt = st_dt.replace(tzinfo=timezone.utc)
                stale = bp_dt > st_dt
        except Exception:
            stale = False

    total_tracked_fields = max(1, len(dna_provenance))
    ev_ratio = len(evidence_backed_fields) / total_tracked_fields
    decl_ratio = len(declared_only_fields) / total_tracked_fields
    ev_volume_factor = min(1.0, total_evidences / 20.0) if latest_completed else 0.0
    confidence_score = (
        round(min(1.0, 0.55 * ev_ratio + 0.25 * decl_ratio + 0.20 * ev_volume_factor), 2)
        if prisma_ready
        else 0.0
    )

    if not prisma_ready:
        readiness_level = "none"
    elif latest_completed and (study_depth == "profundo" or total_evidences >= 15) and len(evidence_backed_fields) >= 5:
        readiness_level = "deep"
    else:
        readiness_level = "light"

    prisma_readiness = {
        "level": readiness_level,
        "confidence": confidence_score,
        "stale": stale,
        "missing": missing_evidence_fields,
        "evidence_backed_fields": evidence_backed_fields,
        "declared_only_fields": declared_only_fields,
        "total_evidences": total_evidences,
    }

    # Mapeamento de rastreabilidade `claim_ids` por campo do DNA v2 (S3)
    kind_to_dna_field = {
        "dor": "persona_pain",
        "desejo": "persona_desire",
        "objecao": "persona_objection",
        "gargalo_mercado": "market_bottleneck",
        "inimigo_comum": "common_enemy",
        "posicionamento": "positioning_thesis",
        "mecanismo_unico": "unique_mechanism",
        "proposta_valor": "offer",
    }
    claim_ids_by_field: Dict[str, List[str]] = {}
    for cl in raw_claims_list:
        if isinstance(cl, dict) and cl.get("code") and cl.get("kind") in kind_to_dna_field:
            target_f = kind_to_dna_field[cl["kind"]]
            claim_ids_by_field.setdefault(target_f, []).append(str(cl["code"]))

    brand_rules_v2 = {
        "allow": [str(x.get("term") if isinstance(x, dict) else x) for x in lexicon_v2[:10] if x],
        "deny": [
            str(d.get("trait"))
            for d in (status_vocab_v2.get("despised_in_market") or [])[:5]
            if isinstance(d, dict) and d.get("trait")
        ],
    }

    return {
        "studio_unlocked": studio_unlocked,
        "prisma_ready": prisma_ready,
        "prisma_readiness": prisma_readiness,
        "is_staff": is_staff,
        "prerequisites": {
            "prisma_ready": prisma_ready,
            "prisma_readiness": prisma_readiness,
            "form_completed": form_completed,
            "study_delivered": study_delivered,
            "study_status": study_status,
            "study_id": latest_study.id if latest_study else None,
            "missing_message": (
                None
                if prisma_ready
                else (
                    "Preencha os Dados do Negócio em 'Meu Negócio' para liberar o Estúdio e o Planejamento."
                    if not prisma_active
                    else (
                        "Preencha o Formulário do Negócio em 'Meu Negócio' e conclua seu Estudo PRISMA (Persona, Mercado, Branding & Estratégia) para alimentar o Motor de Transposição e liberar o Estúdio."
                        if not form_completed
                        else "Seu Estudo PRISMA (Persona, Mercado, Branding & Estratégia) precisa estar pronto para alimentar a conversão das cartas do Swipe File e liberar o Estúdio."
                    )
                )
            ),
        },
        "dna": {
            "tenant_id": tenant.id,
            "brand_name": brand_name,
            "niche": niche,
            "offer": offer,
            "market": study_result.get("market") if isinstance(study_result.get("market"), dict) else {},
            "international": study_result.get("international") if isinstance(study_result.get("international"), dict) else {},
            "persona_pain": persona_pain,
            "persona_desire": persona_desire,
            "persona_quote": persona_quote,
            "persona_objection": persona_objection,
            "market_bottleneck": market_bottleneck,
            "common_enemy": common_enemy,
            "positioning_thesis": positioning_thesis,
            "unique_mechanism": unique_mechanism,
            "voice_tone": voice_tone,
            "studio_dna_overrides": raw_data_dict.get("studio_dna_overrides") if isinstance(raw_data_dict.get("studio_dna_overrides"), dict) else {},
            "cta_keyword": cta_keyword,
            "editorial_territories": editorial_territories,
            "schwartz_arguments": schwartz_arguments,
            "radar_signals": radar_signals,
            # Extensões DNA v2 (S3 Persona ML)
            "voice_bank": voice_bank_v2,
            "lexicon": lexicon_v2,
            "emotions": emotions_v2,
            "subpersona": first_seg if isinstance(first_seg, dict) else {},
            "copy_profile": copy_profile_v2,
            "brand_rules": brand_rules_v2,
            "claim_ids_by_field": claim_ids_by_field,
        },
        "dna_provenance": dna_provenance,
    }


# =====================================================================
# 2. CATÁLOGO DE TEMPLATES 50/50 DE CONTEÚDO (REELS, CARROSSEL, POST, STORIES)
# =====================================================================

CONTENT_TEMPLATES_META: List[Dict[str, Any]] = [
    {
        "id": "carta_01_bifurcacao",
        "swipe_letter": "Carta nº 01",
        "name": "A Bifurcação de Destinos",
        "author": "Martin Conroy · Wall Street Journal",
        "formats": ["Reels", "Carrossel"],
        "funnel_fit": "Descoberta & Autoridade",
        "principle": "Abre colocando dois perfis iguais em esforço com destinos opostos, forçando o cérebro a buscar a variável oculta.",
        "best_for": "Vídeos de alto alcance e quebra de mito com retenção máxima nos primeiros 4 segundos.",
    },
    {
        "id": "carta_14_autopsia",
        "swipe_letter": "Carta nº 14",
        "name": "A Autópsia do Sintoma Ignorado",
        "author": "Eugene Schwartz · Breakthrough Advertising",
        "formats": ["Reels", "Carrossel", "Post Estático"],
        "funnel_fit": "Autoridade & Mecanismo",
        "principle": "Valida a frustração de quem ouviu respostas genéricas e revela a causa invisível que o mercado ignora.",
        "best_for": "Posicionar mecanismo único e gerar salvamentos + pedidos de diagnóstico no Direct.",
    },
    {
        "id": "carta_27_vazamento",
        "swipe_letter": "Carta nº 27",
        "name": "O Vazamento Silencioso",
        "author": "Gary Bencivenga · Boardroom",
        "formats": ["Reels", "Carrossel", "Post Estático"],
        "funnel_fit": "Conversão & Fundo de Funil",
        "principle": "Mostra que o perigo real não está onde a persona olha todo dia, mas no ralo invisível que drena resultado.",
        "best_for": "Atrair decisores prontos para comprar ou agendar avaliação executiva.",
    },
    {
        "id": "carta_42_precisao",
        "swipe_letter": "Carta nº 42",
        "name": "A Prova Tangível de Precisão",
        "author": "Claude Hopkins · Scientific Advertising",
        "formats": ["Carrossel", "Reels"],
        "funnel_fit": "Desejo & Diferenciação Premium",
        "principle": "Troca adjetivos vazios ('qualidade', 'exclusivo') por um detalhe técnico visível que separa o artesanal da cópia barata.",
        "best_for": "Justificar preço premium e eliminar comparação por preço.",
    },
    {
        "id": "carta_09_inimigo_comum",
        "swipe_letter": "Carta nº 09",
        "name": "Manifesto Contra o Inimigo Comum",
        "author": "David Ogilvy & Dan Kennedy",
        "formats": ["Carrossel", "Post Estático", "Reels"],
        "funnel_fit": "Posicionamento & Comunidade",
        "principle": "Polariza com elegância atacando uma prática errada do mercado (nunca o cliente), criando pertencimento imediato.",
        "best_for": "Aumentar comentários, compartilhamentos e fidelidade à tese da marca.",
    },
    {
        "id": "carta_33_estudo_caso",
        "swipe_letter": "Carta nº 33",
        "name": "Bastidor & Estudo de Caso Real",
        "author": "John Caples · Tested Advertising Methods",
        "formats": ["Carrossel", "Reels", "Stories"],
        "funnel_fit": "Prova Social & Conversão",
        "principle": "Documenta uma transformação real (antes → intervenção do mecanismo → depois) sem parecer autopromoção.",
        "best_for": "Destravar clientes que acompanham há semanas e precisam de prova concreta.",
    },
    {
        "id": "carta_51_stories_diagnostico",
        "swipe_letter": "Carta nº 51",
        "name": "Sequência de 5 Stories · Diagnóstico & Direct",
        "author": "BJ Fogg & Gary Halbert",
        "formats": ["Stories"],
        "funnel_fit": "Relacionamento & Vendas no Direct",
        "principle": "Sequência de baixa fricção (contexto → enquete da dor → prova → mecanismo → caixinha/Direct).",
        "best_for": "Gerar respostas diretas no WhatsApp/DM com quem já te acompanha.",
    },
    {
        "id": "carta_64_post_tese",
        "swipe_letter": "Carta nº 64",
        "name": "Post-Manifesto de Tese Incontestável",
        "author": "Joseph Sugarman · Triggers",
        "formats": ["Post Estático", "Carrossel"],
        "funnel_fit": "Autoridade Intelectual",
        "principle": "Abre com uma frase curta de alto contraste e conduz o leitor num escorregador lógico até a conclusão inevitável.",
        "best_for": "Posts estáticos, threads e peças densas de posicionamento executivo.",
    },
    {
        "id": "carta_anuncio_10_etapas",
        "swipe_letter": "Módulo 3 · Anúncio",
        "name": "Template de Anúncio em 10 Etapas",
        "author": "Engenharia de Resposta Direta · Marco Zero",
        "formats": ["Anúncio"],
        "funnel_fit": "Aquisição & Tráfego Pago",
        "principle": "Estrutura completa de anúncio de alta conversão: Gancho → Contextualização → Problema → Amplificação → Quebra de Crença → Big Idea → Mecanismo → Prova → Oferta → CTA.",
        "best_for": "Criativos de tráfego pago (Reels/Vídeo/Carrossel patrocinado) casados com os 5 Ganchos da carta.",
    },
    {
        "id": "carta_vendas_cliente",
        "swipe_letter": "Engenharia Reversa · Vendas",
        "name": "Carta de Vendas do Cliente (Engenharia Reversa)",
        "author": "Dossiê 3 Módulos · Marco Zero",
        "formats": ["Carta de Vendas"],
        "funnel_fit": "Conversão & Página de Vendas",
        "principle": "Aplica a engenharia reversa da carta histórica ao produto do cliente: Big Idea, Mecanismo Único, Inimigo em Comum, Ataque ao Status Quo, Provas, Oferta, Garantia e P.S.",
        "best_for": "Páginas de vendas, VSLs, propostas executivas e cartas comerciais completas.",
    },
]


# =====================================================================
# 3. CATÁLOGO DE TEMPLATES DE LEGENDA BASEADOS NO SWIPE FILE
# =====================================================================

CAPTION_TEMPLATES_META: List[Dict[str, Any]] = [
    {
        "id": "legenda_01_contraste",
        "swipe_ref": "Carta nº 01 · Contraste",
        "name": "Micro-História de Contraste + CTA Direct",
        "goal": "Maximizar cliques em 'ver mais' e comentários com palavra-chave.",
    },
    {
        "id": "legenda_02_autopsia",
        "swipe_ref": "Carta nº 14 · Autópsia",
        "name": "Diagnóstico da Dor Real + Quebra de Objeção",
        "goal": "Fazer o seguidor sentir que você leu a mente dele (VoC literal).",
    },
    {
        "id": "legenda_03_inimigo",
        "swipe_ref": "Carta nº 09 · Manifesto",
        "name": "Manifesto Contra o Inimigo Comum",
        "goal": "Gerar debate qualificado, salvamentos e compartilhamentos no Direct.",
    },
    {
        "id": "legenda_04_checklist",
        "swipe_ref": "Carta nº 42 · Precisão",
        "name": "Checklist Salvável em 3 Critérios Técnicos",
        "goal": "Elevar a taxa de salvamentos (principal sinal de entrega orgânica).",
    },
    {
        "id": "legenda_05_bastidor",
        "swipe_ref": "Carta nº 33 · Prova Real",
        "name": "Bastidor de Caso Real + Lição Aplicável",
        "goal": "Provar autoridade sem soar arrogante e abrir conversas comerciais.",
    },
    {
        "id": "legenda_06_conversao",
        "swipe_ref": "Carta nº 27 · Oferta Executiva",
        "name": "Ponte Direta para Avaliação / Oferta",
        "goal": "Converter seguidores quentes em agendamentos ou pedidos de proposta.",
    },
]


def render_content_template_blocks(
    template_id: str,
    dna: Dict[str, Any],
    topic: str,
    format_name: str,
    pillar: str,
    swipe_override: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Gera os blocos 50/50 personalizados (50% estrutura Swipe + 50% pontos de personalização
    com sugestões vindas do Estudo de Persona, Mercado, Branding e Estratégia).
    """
    meta = next((t for t in CONTENT_TEMPLATES_META if t["id"] == template_id), CONTENT_TEMPLATES_META[0])
    niche = dna["niche"]
    brand = dna["brand_name"]
    pain = dna["persona_pain"]
    desire = dna["persona_desire"]
    enemy = dna["common_enemy"]
    mechanism = dna["unique_mechanism"]
    thesis = dna["positioning_thesis"]
    quote = dna["persona_quote"]
    kw = dna["cta_keyword"]
    focus_topic = _clean(topic, f"{pillar} em {niche}")

    # Se nenhuma carta foi explicitamente passada, seleciona automaticamente a carta #1 do Swipe File com Módulo 3 completo
    if not swipe_override or not isinstance(swipe_override, dict):
        top_swipes = get_swipe_highlights(niche, limit=1)
        if top_swipes:
            swipe_override = top_swipes[0]

    swipe_label = (
        f"{swipe_override.get('title')} ({swipe_override.get('category', 'Swipe File')})"
        if swipe_override and swipe_override.get("title")
        else f"{meta['swipe_letter']} · {meta['name']}"
    )

    is_carousel = "carrossel" in format_name.lower()
    is_stories = "stories" in format_name.lower()
    is_post = "post" in format_name.lower()
    is_reels = "reels" in format_name.lower()
    is_ad = "anúncio" in format_name.lower() or "anuncio" in format_name.lower() or template_id == "carta_anuncio_10_etapas"
    is_sales_letter = "carta de vendas" in format_name.lower() or template_id == "carta_vendas_cliente"

    sw_m3 = (swipe_override.get("module_3_deliverables") if isinstance(swipe_override, dict) else None) or {}
    sw_reels_scenes = (sw_m3.get("reels_template") or {}).get("scenes") or []
    sw_reels_extracted = len(sw_reels_scenes) >= 3
    sw_hooks_m3 = (sw_m3.get("five_hooks") or {}).get("items") or (swipe_override.get("hook_variations") if isinstance(swipe_override, dict) else None) or []
    sw_first_hook = sw_hooks_m3[0].get("hook") if sw_hooks_m3 and isinstance(sw_hooks_m3[0], dict) else ""
    sw_reusable_bi_m3 = (
        (sw_m3.get("big_idea") or {}).get("reusable_big_idea")
        or (swipe_override.get("reusable_big_idea") if isinstance(swipe_override, dict) else None)
        or (swipe_override.get("big_idea") if isinstance(swipe_override, dict) else None)
        or thesis
    )
    sw_offer_eng = (sw_m3.get("offer_engineering") or {}).get("content") or ""
    sw_guar_eng = (sw_m3.get("guarantee_engineering") or {}).get("content") or ""

    if is_sales_letter:
        blocks = [
            {
                "id": "sl-1",
                "tag": "SEÇÃO 01 · HEADLINE & LEAD DE INTERRUPÇÃO (CASADO COM OS 5 GANCHOS)",
                "role": "swipe_50",
                "template_pattern": "Headline principal que quebra o padrão + Lead que entra na conversa mental da persona em 4 linhas.",
                "content": (
                    f"{sw_first_hook or f'Por que profissionais dedicados em {niche} continuam presos em {pain} enquanto poucos constroem {desire}'}\n\n"
                    f"Se você atua em {niche} e já se pegou pensando: {quote} — leia esta carta até a última linha. "
                    f"O que está travando {desire} não é falta de esforço."
                ),
                "markers": [
                    {"label": "Dor da Persona (VoC)", "pillar": "Persona VoC", "suggestion": pain},
                    {"label": "Fala literal da Persona", "pillar": "Persona VoC", "suggestion": quote},
                ],
            },
            {
                "id": "sl-2",
                "tag": "SEÇÃO 02 · ATAQUE AO STATUS QUO & INIMIGO EM COMUM",
                "role": "swipe_50",
                "template_pattern": "Desarmar o leitor retirando a culpa dele e apontando o verdadeiro vilão estrutural do mercado.",
                "content": (
                    f"Durante anos, o mercado de {niche} repetiu o mesmo roteiro: {enemy}.\n\n"
                    f"O gargalo real ({dna['market_bottleneck']}) existe justamente porque essa abordagem rasa foi feita para vender volume, "
                    f"não para sustentar {desire} no mundo real."
                ),
                "markers": [
                    {"label": "Inimigo em Comum", "pillar": "Branding", "suggestion": enemy},
                    {"label": "Gargalo de Mercado", "pillar": "Mercado", "suggestion": dna["market_bottleneck"]},
                ],
            },
            {
                "id": "sl-3",
                "tag": "SEÇÃO 03 · QUEBRA DE CRENÇA & BIG IDEA PARA O PRODUTO DO CLIENTE",
                "role": "swipe_50",
                "template_pattern": "Apresentar a nova tese comercial que reposiciona completamente o problema e torna a solução anterior obsoleta.",
                "content": (
                    f"A verdade que reorganiza todo o jogo em {focus_topic}:\n"
                    f"“{thesis}”\n\n"
                    f"Inspirada na tese da carta ({sw_reusable_bi_m3[:220]}), esta é a Big Idea que separa quem disputa preço "
                    f"de quem opera com previsibilidade na {brand}."
                ),
                "markers": [
                    {"label": "Tese de Posicionamento", "pillar": "Branding", "suggestion": thesis},
                    {"label": "Big Idea da Carta", "pillar": "Módulo 3 · Swipe", "suggestion": sw_reusable_bi_m3[:260]},
                ],
            },
            {
                "id": "sl-4",
                "tag": "SEÇÃO 04 · MECANISMO ÚNICO PROPRIETÁRIO",
                "role": "identity_50",
                "template_pattern": "Nomear e explicar em 3 passos concretos como o mecanismo proprietário resolve a causa raiz.",
                "content": (
                    f"É exatamente para atacar a raiz desse problema que criamos o {mechanism} na {brand}.\n\n"
                    f"Como funciona na prática em 3 etapas:\n"
                    f"1. Diagnóstico Cirúrgico — mapeamos onde está o vazamento real antes de qualquer ação.\n"
                    f"2. Implementação Guiada — substituímos {enemy} por critérios verificáveis.\n"
                    f"3. Escala com Previsibilidade — consolidamos {desire}.\n\n"
                    f"[MOLDAGEM COM SUA IDENTIDADE: insira aqui o detalhe técnico proprietário ou ritual exclusivo da sua entrega]."
                ),
                "markers": [
                    {"label": "Mecanismo Único", "pillar": "Branding", "suggestion": mechanism},
                    {"label": "Transformação Desejada", "pillar": "Persona VoC", "suggestion": desire},
                ],
            },
            {
                "id": "sl-5",
                "tag": "SEÇÃO 05 · DEMONSTRAÇÃO & PROVAS IRREFUTÁVEIS (MOLDAGEM COM SUA IDENTIDADE)",
                "role": "identity_50",
                "template_pattern": "Provas concretas, casos reais, números verificáveis e quebra preventiva da maior objeção.",
                "content": (
                    f"Você pode estar se perguntando: “{dna['persona_objection']}”.\n\n"
                    f"Por isso, não pedimos que você acredite em promessas — olhe para os critérios verificáveis:\n"
                    f"[INSIRA AQUI 2 A 3 CASOS REAIS, NÚMEROS AUDITÁVEIS, PRINTS OU DEPOIMENTOS CONCRETOS DA {brand}]."
                ),
                "markers": [
                    {"label": "Principal Objeção", "pillar": "Persona VoC", "suggestion": dna["persona_objection"]},
                    {"label": "Tom de Voz", "pillar": "Branding", "suggestion": dna["voice_tone"]},
                ],
            },
            {
                "id": "sl-6",
                "tag": "SEÇÃO 06 · ENGENHARIA DA OFERTA (EMPILHAMENTO + BÔNUS + ANCORAGEM)",
                "role": "swipe_50",
                "template_pattern": "Produto principal + entregáveis tangíveis + bônus estratégicos + ancoragem de valor contra o custo da inação.",
                "content": (
                    f"O que você recebe ao entrar para {dna['offer']} ({brand}):\n"
                    f"• Entregável Principal: implementação completa do {mechanism}.\n"
                    f"• Bônus 01 (Acelerador): diagnóstico individualizado dos gargalos iniciais.\n"
                    f"• Bônus 02 (Redução de Fricção): templates, checklists e roteiros prontos.\n"
                    f"• Ancoragem de Preço: compare o investimento com o custo mensal de continuar perdendo resultado com {pain}.\n\n"
                    f"[PERSONALIZE VALORES, PARCELAMENTO E CONDIÇÕES COMERCIAIS DA SUA OFERTA]."
                ),
                "markers": [
                    {"label": "Oferta do Cliente", "pillar": "Estratégia", "suggestion": dna["offer"]},
                    {
                        "label": "Engenharia da Oferta (Módulo 3)",
                        "pillar": "Módulo 3 · Swipe",
                        "suggestion": (sw_offer_eng[:280] if sw_offer_eng else "Empilhe valor tangível, bônus complementares e ancore o preço contra o custo da inação."),
                    },
                ],
            },
            {
                "id": "sl-7",
                "tag": "SEÇÃO 07 · ENGENHARIA DA GARANTIA (REVERSÃO DE RISCO)",
                "role": "swipe_50",
                "template_pattern": "Assumir o risco no lugar do comprador com garantia clara (incondicional + condicional de implementação).",
                "content": (
                    f"Nossa Garantia Dupla na {brand}:\n"
                    f"1. Garantia Incondicional de Avaliação: se dentro do prazo combinado você entender que este método não é para o seu momento, devolvemos 100% do valor.\n"
                    f"2. Garantia Condicional de Implementação: aplicando o protocolo do {mechanism} conosco, você nunca caminha no escuro.\n\n"
                    f"[AJUSTE O PRAZO EXATO (7, 15 OU 30 DIAS) E OS TERMOS DA SUA GARANTIA]."
                ),
                "markers": [
                    {
                        "label": "Engenharia da Garantia (Módulo 3)",
                        "pillar": "Módulo 3 · Swipe",
                        "suggestion": (sw_guar_eng[:280] if sw_guar_eng else "Combine garantia de satisfação incondicional com garantia condicional de acompanhamento."),
                    },
                ],
            },
            {
                "id": "sl-8",
                "tag": "SEÇÃO 08 · URGÊNCIA REAL, CTA & P.S. DECISIVO",
                "role": "swipe_50",
                "template_pattern": "Bifurcação final de escolha + CTA direto + P.S. resumindo promessa, mecanismo e garantia.",
                "content": (
                    f"Você tem dois caminhos a partir de hoje: continuar insistindo em {enemy} esperando um resultado diferente, "
                    f"ou estruturar {desire} com {mechanism}.\n\n"
                    f"→ Clique no botão abaixo (ou comente {kw} no Direct) para garantir sua vaga / agendar seu diagnóstico com a {brand}.\n\n"
                    f"P.S.: Lembre-se — você está protegido pela nossa garantia integral. O único risco real é adiar por mais um trimestre o que pode ser resolvido agora."
                ),
                "markers": [
                    {"label": "Palavra-Chave / CTA", "pillar": "Copy & CTA", "suggestion": kw},
                ],
            },
        ]
    elif is_ad:
        ad_stages = (sw_m3.get("ad_template") or {}).get("stages") or []
        ad_extracted = bool((sw_m3.get("ad_template") or {}).get("extracted")) and len(ad_stages) >= 3
        stage_defaults = [
            ("Gancho", sw_first_hook or f"Você ainda sofre com {pain} em {niche}? O motivo não é falta de esforço."),
            ("Contextualização", f"Todos os dias, profissionais capazes em {niche} seguem o roteiro tradicional esperando {desire}."),
            ("Problema", f"Mesmo se dedicando, continuam travados em {pain} e ouvindo: {quote}"),
            ("Amplificação", f"Cada mês mantendo esse gargalo ({dna['market_bottleneck']}) custa tempo, margem e clientes qualificados."),
            ("Quebra de Crença", f"A culpa não é sua — o erro é confiar em {enemy}, que ataca só a superfície."),
            ("Big Idea", f"A nova regra em {focus_topic}: {thesis}"),
            ("Mecanismo", f"Por isso desenvolvemos o {mechanism} na {brand}, atacando a causa raiz em passos objetivos."),
            ("Prova", f"[MOLDAGEM COM SUA IDENTIDADE: insira em 1 frase 1 resultado concreto, número ou bastidor real de cliente da {brand}]."),
            ("Oferta", f"No programa/diagnóstico {dna['offer']}, você recebe o mapa completo sem depender de achismo."),
            ("CTA", f"Toque em Saiba Mais ou comente {kw} agora para receber o diagnóstico prático da {brand}."),
        ]
        blocks = []
        if ad_extracted:
            total_st = len(ad_stages)
            for idx, m3_stage in enumerate(ad_stages, start=1):
                st_label = m3_stage.get("stage") or f"Etapa {idx:02d}"
                st_guidance = (m3_stage.get("guidance") or "").strip()
                # Substitui placeholders genéricos comuns pelos dados reais do Estudo do cliente
                adapted_copy = st_guidance
                adapted_copy = re.sub(r"\[(?:nicho|mercado/rotina/setor|mercado|setor)\]", niche, adapted_copy, flags=re.I)
                adapted_copy = re.sub(r"\[(?:marca|sua marca|empresa)\]", brand, adapted_copy, flags=re.I)
                adapted_copy = re.sub(r"\[(?:mecanismo|método|metodo)\]", mechanism, adapted_copy, flags=re.I)
                adapted_copy = re.sub(r"\[(?:oferta|produto)\]", dna["offer"], adapted_copy, flags=re.I)
                adapted_copy = re.sub(r"\[(?:palavra-chave|cta)\]", kw, adapted_copy, flags=re.I)
                blocks.append({
                    "id": f"ad-{idx}",
                    "tag": f"ETAPA {idx:02d}/{total_st:02d} · {st_label.upper()}",
                    "role": "identity_50" if idx in {max(1, total_st - 3), max(1, total_st - 2)} else "swipe_50",
                    "template_pattern": st_guidance,
                    "content": adapted_copy,
                    "markers": [
                        {"label": "Dor da Persona", "pillar": "Persona VoC", "suggestion": pain},
                        {"label": "Mecanismo Único", "pillar": "Branding", "suggestion": mechanism},
                        {"label": "Inimigo em Comum", "pillar": "Branding", "suggestion": enemy},
                    ],
                })
        else:
            for idx, (st_name, default_copy) in enumerate(stage_defaults, start=1):
                m3_stage = ad_stages[idx - 1] if idx - 1 < len(ad_stages) else {}
                st_label = m3_stage.get("stage") or st_name
                st_guidance = m3_stage.get("guidance") or f"Etapa {idx} do anúncio de resposta direta."
                blocks.append({
                    "id": f"ad-{idx}",
                    "tag": f"ETAPA {idx:02d}/10 · {st_label.upper()}",
                    "role": "identity_50" if idx in {7, 8} else "swipe_50",
                    "template_pattern": st_guidance,
                    "content": default_copy,
                    "markers": [
                        {
                            "label": f"Diretriz Módulo 3 · {st_label}",
                            "pillar": "Módulo 3 · Anúncio",
                            "suggestion": st_guidance[:240],
                        },
                    ],
                })
    elif is_carousel:
        carousel_slides = (sw_m3.get("carousel_template") or {}).get("slides") or []
        car_extracted = bool((sw_m3.get("carousel_template") or {}).get("extracted")) and len(carousel_slides) >= 6
        slide_defaults = [
            ("Gancho (Capa)", sw_first_hook or f"O erro invisível em {focus_topic} que impede {desire}."),
            ("Contexto", f"Você faz o que todo mundo recomenda em {niche}, mas no fim do mês continua sentindo {pain}."),
            ("O Problema Real", f"Na prática, a frase que mais ouvimos é: {quote}"),
            ("Por que o Óbvio Falha", f"O mercado insiste em {enemy} — e isso só amplifica {dna['market_bottleneck']}."),
            ("Quebra de Crença", f"Mais volume na direção errada nunca gera {desire}. O jogo muda quando você troca o critério."),
            ("Big Idea", f"A tese central da {brand}: {thesis}"),
            ("Mecanismo Único", f"É aqui que entra o {mechanism}: método claro em vez de tentativa e erro."),
            ("Detalhe Técnico", f"[MOLDAGEM COM SUA IDENTIDADE: explique em 2 linhas o detalhe técnico que diferencia a {brand}]."),
            ("Prova / Bastidor", "[MOLDAGEM COM SUA IDENTIDADE: conte 1 caso real ou número concreto observado recentemente]."),
            ("Implicação Prática", f"Quando você elimina {enemy}, ganha clareza, margem e previsibilidade para {desire}."),
            ("Resumo Salvável", f"Salve este checklist: 1) Corte {enemy[:45]} · 2) Aplique {mechanism[:45]} · 3) Meça resultado real."),
            ("CTA & Direct", f"Comente {kw} aqui embaixo que eu te envio no Direct o mapa prático da {brand}."),
        ]
        blocks = []
        if car_extracted:
            total_sl = len(carousel_slides)
            for idx, m3_slide in enumerate(carousel_slides, start=1):
                s_heading = m3_slide.get("title") or f"Slide {idx:02d}"
                s_guidance = (m3_slide.get("guidance") or "").strip()
                adapted_slide = s_guidance
                adapted_slide = re.sub(r"\[(?:nicho|mercado/rotina/setor|mercado|setor)\]", niche, adapted_slide, flags=re.I)
                adapted_slide = re.sub(r"\[(?:marca|sua marca|empresa)\]", brand, adapted_slide, flags=re.I)
                adapted_slide = re.sub(r"\[(?:mecanismo|método|metodo)\]", mechanism, adapted_slide, flags=re.I)
                adapted_slide = re.sub(r"\[(?:palavra-chave|cta)\]", kw, adapted_slide, flags=re.I)
                blocks.append({
                    "id": f"slc-{idx}",
                    "tag": f"SLIDE {idx:02d}/{total_sl:02d} · {s_heading.upper()}",
                    "role": "identity_50" if idx in {8, 9} else "swipe_50",
                    "template_pattern": s_guidance,
                    "content": adapted_slide,
                    "markers": [
                        {"label": "Tese da Marca", "pillar": "Branding", "suggestion": thesis},
                        {"label": "Mecanismo Único", "pillar": "Branding", "suggestion": mechanism},
                        {"label": "Dor da Persona", "pillar": "Persona VoC", "suggestion": pain},
                    ],
                })
        else:
            for idx, (sl_title, default_copy) in enumerate(slide_defaults, start=1):
                m3_slide = carousel_slides[idx - 1] if idx - 1 < len(carousel_slides) else {}
                s_heading = m3_slide.get("title") or sl_title
                s_guidance = m3_slide.get("guidance") or f"Slide {idx:02d} do carrossel de 12 slides."
                blocks.append({
                    "id": f"slc-{idx}",
                    "tag": f"SLIDE {idx:02d}/12 · {s_heading.upper()}",
                    "role": "identity_50" if idx in {8, 9} else "swipe_50",
                    "template_pattern": s_guidance,
                    "content": default_copy,
                    "markers": [
                        {
                            "label": f"Estrutura Slide {idx:02d} (Módulo 3)",
                            "pillar": "Módulo 3 · Carrossel",
                            "suggestion": s_guidance[:240],
                        },
                    ],
                })
    elif is_reels and sw_reels_extracted:
        blocks = []
        total_sc = len(sw_reels_scenes)
        for idx, sc in enumerate(sw_reels_scenes, start=1):
            timing = sc.get("timing") or f"CENA {idx:02d}"
            sc_title = sc.get("title") or f"Cena {idx:02d}"
            sc_script = (sc.get("script") or "").strip()
            adapted_sc = _adapt_text_to_persona_world(sc_script, dna)
            blocks.append({
                "id": f"rl-{idx}",
                "tag": f"{timing} · {sc_title.upper()}",
                "role": "identity_50" if idx == max(2, total_sc - 1) else "swipe_50",
                "template_pattern": sc_script,
                "content": adapted_sc,
                "markers": [
                    {"label": "Dor da Persona", "pillar": "Persona VoC", "suggestion": pain},
                    {"label": "Mecanismo Único", "pillar": "Branding", "suggestion": mechanism},
                    {"label": "CTA Palavra-Chave", "pillar": "Copy & CTA", "suggestion": kw},
                ],
            })
    else:
        # Post Estático, Stories ou Reels: deriva diretamente das cenas/etapas do Anúncio do Módulo 3 da Carta!
        ad_stages = (sw_m3.get("ad_template") or {}).get("stages") or []
        source_items = sw_reels_scenes if sw_reels_scenes else [
            {"timing": f"BLOCO {st.get('number', i + 1):02d}", "title": st.get("stage") or f"Etapa {i + 1}", "script": st.get("guidance") or ""}
            for i, st in enumerate(ad_stages[:6])
        ]
        blocks = []
        prefix = "STORY" if is_stories else ("BLOCO" if is_post else "CENA")
        for idx, item in enumerate(source_items, start=1):
            sc_title = item.get("title") or f"Etapa {idx:02d}"
            sc_script = (item.get("script") or "").strip()
            adapted_sc = _adapt_text_to_persona_world(sc_script, dna)
            blocks.append({
                "id": f"m3-{idx}",
                "tag": f"{prefix} {idx:02d} · {sc_title.upper()}",
                "role": "identity_50" if idx == max(2, len(source_items) - 1) else "swipe_50",
                "template_pattern": sc_script,
                "content": adapted_sc,
                "markers": [
                    {"label": "Mecanismo Único", "pillar": "Branding", "suggestion": mechanism},
                    {"label": "CTA Palavra-Chave", "pillar": "Copy & CTA", "suggestion": kw},
                ],
            })

    curated_dossier: Optional[Dict[str, Any]] = None
    if swipe_override and isinstance(swipe_override, dict):
        sw_hooks = swipe_override.get("hook_variations") or []
        sw_stages = swipe_override.get("framework_stages") or []
        sw_steps = swipe_override.get("actionable_steps") or []
        sw_takeaways = swipe_override.get("key_lessons") or swipe_override.get("key_takeaways") or []
        sw_reusable_bi = swipe_override.get("reusable_big_idea") or swipe_override.get("big_idea") or ""
        sw_mech = swipe_override.get("unique_mechanism") or swipe_override.get("framework") or ""

        if sw_hooks and blocks:
            for h in sw_hooks[:5]:
                if h.get("hook"):
                    blocks[0]["markers"].insert(
                        0,
                        {
                            "label": f"Gancho Módulo 3 ({h.get('angle', 'Carta')})",
                            "pillar": "Módulo 3 · 5 Ganchos",
                            "suggestion": _adapt_text_to_persona_world(h["hook"], dna),
                        },
                    )

        if sw_reusable_bi and len(blocks) >= 2:
            blocks[1]["markers"].insert(
                0,
                {
                    "label": "Big Idea Reutilizável (Módulo 3)",
                    "pillar": "Módulo 3 · Swipe",
                    "suggestion": sw_reusable_bi,
                },
            )

        if sw_steps and len(blocks) >= 3:
            blocks[2]["markers"].insert(
                0,
                {
                    "label": "Passo Prático da Carta",
                    "pillar": "Módulo 3 · Swipe",
                    "suggestion": sw_steps[0],
                },
            )

        curated_dossier = {
            "id": swipe_override.get("id"),
            "db_id": swipe_override.get("db_id"),
            "study_id": swipe_override.get("study_id"),
            "study_number": swipe_override.get("study_number"),
            "letter_number": swipe_override.get("letter_number"),
            "title": swipe_override.get("title"),
            "author": swipe_override.get("author"),
            "category": swipe_override.get("category"),
            "framework": swipe_override.get("framework"),
            "unique_mechanism": sw_mech,
            "big_idea": swipe_override.get("big_idea"),
            "reusable_big_idea": sw_reusable_bi,
            "hook_variations": sw_hooks,
            "framework_stages": sw_stages,
            "actionable_steps": sw_steps,
            "key_takeaways": sw_takeaways,
            "target_niches": swipe_override.get("target_niches") or [],
            "module_3_deliverables": swipe_override.get("module_3_deliverables") or {},
        }

    return {
        "template_id": meta["id"],
        "template_name": meta["name"],
        "swipe_letter": swipe_label,
        "author": (swipe_override.get("author") if swipe_override else None) or meta["author"],
        "principle": (
            (swipe_override.get("reusable_big_idea") or swipe_override.get("big_idea"))
            if swipe_override
            else None
        )
        or meta["principle"],
        "format": format_name,
        "blocks": blocks,
        "curated_dossier": curated_dossier,
    }


def render_caption_template(
    caption_template_id: str,
    dna: Dict[str, Any],
    topic: str,
    pillar: str,
    swipe_override: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Gera a legenda baseada no Swipe File com 1ª linha (gancho rastreável pelo Radar à Espreita)
    + corpo integrado ao Estudo (e ao Módulo 3 da Carta Curada, se selecionada) + espaço autoral + CTA.
    """
    meta = next(
        (c for c in CAPTION_TEMPLATES_META if c["id"] == caption_template_id),
        CAPTION_TEMPLATES_META[0],
    )
    niche = dna["niche"]
    brand = dna["brand_name"]
    pain = dna["persona_pain"]
    desire = dna["persona_desire"]
    enemy = dna["common_enemy"]
    mechanism = dna["unique_mechanism"]
    thesis = dna["positioning_thesis"]
    kw = dna["cta_keyword"]
    focus = _clean(topic, pillar)

    if caption_template_id == "legenda_02_autopsia":
        hook_line = f"O verdadeiro motivo pelo qual você ainda enfrenta {pain} (e ninguém te contou)."
        body = (
            f"Quase toda semana alguém chega na {brand} dizendo que já tentou de tudo sobre {focus}.\n\n"
            f"O problema nunca foi falta de dedicação — foi confiar em {enemy}.\n\n"
            f"Quando aplicamos {mechanism}, 3 coisas mudam imediatamente:\n"
            f"1. Você elimina o ruído e enxerga a causa real.\n"
            f"2. Para de desperdiçar energia em táticas que não trazem retorno.\n"
            f"3. Constrói caminho previsível para {desire}.\n\n"
            f"[SEU TOQUE AUTORAL: adicione 1 frase de bastidor real da sua semana aqui]."
        )
        cta_line = f"Comente {kw} aqui embaixo que eu te envio no Direct o checklist que usamos no diagnóstico."
    elif caption_template_id == "legenda_03_inimigo":
        hook_line = f"Vamos parar de romantizar {enemy} em {niche}."
        body = (
            f"Pode parecer impopular dizer isso em voz alta, mas alguém precisava colocar na mesa.\n\n"
            f"{thesis}\n\n"
            f"Enquanto a maioria continua repetindo o óbvio sobre {focus}, quem decide operar com {mechanism} joga outro campeonato.\n\n"
            f"[SEU TOQUE AUTORAL: conte brevemente por que você decidiu defender esse padrão na sua operação]."
        )
        cta_line = f"Salve esta publicação e comente {kw} se você também escolhe método acima de improviso."
    elif caption_template_id == "legenda_04_checklist":
        hook_line = f"3 critérios técnicos para avaliar {focus} antes de perder tempo ou dinheiro:"
        body = (
            f"Salve esta legenda para consultar sempre que precisar decidir em {niche}:\n\n"
            f"01 · Diagnóstico antes de ação — nunca aceite {enemy}.\n"
            f"02 · Mecanismo claro — exija entender como {mechanism} opera na prática.\n"
            f"03 · Resultado verificável — foque no que realmente gera {desire}.\n\n"
            f"[SEU TOQUE AUTORAL: inclua um 4º critério exclusivo da sua experiência]."
        )
        cta_line = f"Envie este post para alguém da sua equipe e comente {kw} para receber o material completo no Direct."
    elif caption_template_id == "legenda_05_bastidor":
        hook_line = f"Bastidor real desta semana na {brand}: como destravamos {focus}."
        body = (
            f"O cenário inicial era clássico: {pain}.\n\n"
            f"Em vez de aplicar mais do mesmo ({enemy}), rodamos {mechanism} passo a passo.\n\n"
            f"[SEU TOQUE AUTORAL: descreva em 2 linhas o resultado concreto observado nesse atendimento ou projeto].\n\n"
            f"Lição prática: {thesis}"
        )
        cta_line = f"Quer aplicar esse mesmo diagnóstico no seu caso? Comente {kw} que eu te chamo no Direct."
    elif caption_template_id == "legenda_06_conversao":
        hook_line = f"Se você quer {desire} ainda neste trimestre, leia estas 4 linhas."
        body = (
            f"Você não precisa de mais informação solta sobre {focus} — precisa de execução orientada por evidência.\n\n"
            f"Na {brand}, utilizamos {mechanism} para eliminar {pain} sem depender de {enemy}.\n\n"
            f"[SEU TOQUE AUTORAL: informe brevemente para quem esta oferta/vaga faz sentido agora]."
        )
        cta_line = f"Comente {kw} ou toque no link da bio para agendar seu diagnóstico estratégico."
    else:
        # legenda_01_contraste
        hook_line = f"Dois profissionais com o mesmo talento em {niche}. Um tem fila de espera. O outro ainda luta por atenção."
        body = (
            f"O que separou os dois em {focus} nunca foi sorte.\n\n"
            f"Enquanto um continua preso em {enemy}, o outro domina a dor real do comprador e aplica {mechanism}.\n\n"
            f"{thesis}\n\n"
            f"[SEU TOQUE AUTORAL: escreva em 1 frase o que você viu acontecer com um cliente real esta semana]."
        )
        cta_line = f"Comente {kw} aqui embaixo que eu te envio no Direct os 3 pilares práticos que usamos na {brand}."

    # Se houver carta curada com variações de gancho do Módulo 3, enriquece a legenda com a Big Idea Reutilizável
    if swipe_override and isinstance(swipe_override, dict):
        sw_hooks = swipe_override.get("hook_variations") or []
        sw_bi = swipe_override.get("reusable_big_idea") or swipe_override.get("big_idea") or ""
        if sw_hooks and sw_hooks[0].get("hook"):
            hook_line = sw_hooks[0]["hook"]
        if sw_bi and sw_bi not in body:
            body = f"Tese da Carta ({swipe_override.get('title', 'Swipe File')}):\n“{sw_bi}”\n\n{body}"

    assembled = f"{hook_line}\n\n{body}\n\n{cta_line}"
    return {
        "caption_template_id": meta["id"],
        "caption_template_name": meta["name"],
        "swipe_ref": (
            f"{swipe_override.get('title')} · {meta['swipe_ref']}"
            if swipe_override and swipe_override.get("title")
            else meta["swipe_ref"]
        ),
        "goal": meta["goal"],
        "hook_line": hook_line,
        "body": body,
        "cta_line": cta_line,
        "assembled_caption": assembled,
    }


# =====================================================================
# 4. GERADOR DE LINHA EDITORIAL PRÉ-FEITA (INTEGRAÇÃO 4 PILARES + SWIPE)
# =====================================================================

def build_prebuilt_editorial_line(
    dna: Dict[str, Any],
    cadence: str = "crescimento_5x",
    existing_pieces: Optional[List[ContentAsset]] = None,
) -> List[Dict[str, Any]]:
    """
    Constrói a Linha Editorial pré-montada (peça a peça) integrando os 4 pilares do Estudo
    (Persona, Mercado, Branding, Estratégia 60/40) e reconciliando o status com peças já salvas.
    """
    territories = dna["editorial_territories"]
    radar_signals = dna.get("radar_signals") or []
    niche = dna["niche"]
    enemy = dna["common_enemy"]
    mechanism = dna["unique_mechanism"]
    pain = dna["persona_pain"]
    desire = dna["persona_desire"]

    top_radar_title = radar_signals[0]["title"] if radar_signals else f"O movimento invisível em {niche}"

    master_slots: List[Dict[str, Any]] = [
        {
            "slot_id": "slot-1-segunda",
            "order": 1,
            "day_label": "Segunda · Peça 01",
            "format": "Reels",
            "pillar": territories[0]["name"] if len(territories) > 0 else "Quebra de Mito",
            "ratio_tag": "60% Marca",
            "funnel_stage": "Topo · Descoberta",
            "objective": "Atrair atenção qualificada e quebrar crença limitante",
            "title": f"Por que dois perfis igualmente dedicados em {niche} têm resultados opostos",
            "strategic_angle": f"Contraste direto atacando {enemy} com base na dor real da persona.",
            "recommended_content_template_id": "carta_01_bifurcacao",
            "recommended_caption_template_id": "legenda_01_contraste",
        },
        {
            "slot_id": "slot-2-terca",
            "order": 2,
            "day_label": "Terça · Peça 02",
            "format": "Carrossel",
            "pillar": territories[1]["name"] if len(territories) > 1 else "Mecanismo Único",
            "ratio_tag": "60% Marca",
            "funnel_stage": "Meio · Autoridade",
            "objective": "Provar domínio técnico e gerar salvamentos",
            "title": f"A causa invisível por trás de {pain[:72]}",
            "strategic_angle": f"Autópsia do sintoma conectada ao seu mecanismo: {mechanism}.",
            "recommended_content_template_id": "carta_14_autopsia",
            "recommended_caption_template_id": "legenda_02_autopsia",
        },
        {
            "slot_id": "slot-3-quarta",
            "order": 3,
            "day_label": "Quarta · Peça 03",
            "format": "Post Estático",
            "pillar": "Posicionamento & Inimigo Comum",
            "ratio_tag": "60% Marca",
            "funnel_stage": "Meio · Tese Autoral",
            "objective": "Gerar identificação visceral, comentários e compartilhamentos",
            "title": f"Por que {enemy[:68]} destrói resultado em {niche}",
            "strategic_angle": f"Manifesto autoral defendendo a tese central da {dna['brand_name']}.",
            "recommended_content_template_id": "carta_09_inimigo_comum",
            "recommended_caption_template_id": "legenda_03_inimigo",
        },
        {
            "slot_id": "slot-4-quinta",
            "order": 4,
            "day_label": "Quinta · Peça 04",
            "format": "Carrossel",
            "pillar": territories[2]["name"] if len(territories) > 2 else "Bastidores & Provas",
            "ratio_tag": "40% Vendas",
            "funnel_stage": "Fundo · Prova Social",
            "objective": "Tangibilizar precisão técnica e eliminar comparação por preço",
            "title": f"O detalhe técnico que separa {mechanism[:48]} de soluções padronizadas",
            "strategic_angle": "Prova tangível inspirada em Claude Hopkins (Carta nº 42).",
            "recommended_content_template_id": "carta_42_precisao",
            "recommended_caption_template_id": "legenda_04_checklist",
        },
        {
            "slot_id": "slot-5-sexta",
            "order": 5,
            "day_label": "Sexta · Peça 05",
            "format": "Reels",
            "pillar": territories[3]["name"] if len(territories) > 3 else "Diagnóstico & Conversão",
            "ratio_tag": "40% Vendas",
            "funnel_stage": "Fundo · Conversão Direct",
            "objective": "Converter audiência consciente em conversas comerciais",
            "title": f"O vazamento silencioso que impede {desire[:64]}",
            "strategic_angle": "Auditoria executiva com chamada de baixa fricção para o Direct.",
            "recommended_content_template_id": "carta_27_vazamento",
            "recommended_caption_template_id": "legenda_06_conversao",
        },
        {
            "slot_id": "slot-6-sabado",
            "order": 6,
            "day_label": "Sábado · Peça 06",
            "format": "Stories",
            "pillar": "Relacionamento & Direct",
            "ratio_tag": "40% Vendas",
            "funnel_stage": "Fundo · Interação Direta",
            "objective": "Abrir conversas 1-a-1 com seguidores aquecidos",
            "title": f"Sequência de Diagnóstico: {top_radar_title[:65]}",
            "strategic_angle": "5 telas com enquete da dor, bastidor real e palavra-chave no Direct.",
            "recommended_content_template_id": "carta_51_stories_diagnostico",
            "recommended_caption_template_id": "legenda_05_bastidor",
        },
        {
            "slot_id": "slot-7-domingo",
            "order": 7,
            "day_label": "Domingo · Peça 07",
            "format": "Carrossel",
            "pillar": "Estudo de Caso & Movimento",
            "ratio_tag": "60% Marca",
            "funnel_stage": "Meio → Fundo · Prova",
            "objective": "Consolidar autoridade semanal com caso prático real",
            "title": f"Estudo de Caso: como estruturamos {desire[:58]} na prática",
            "strategic_angle": "Narrativa antes → mecanismo → depois baseada na Carta nº 33.",
            "recommended_content_template_id": "carta_33_estudo_caso",
            "recommended_caption_template_id": "legenda_05_bastidor",
        },
    ]

    if cadence == "essencial_3x":
        selected = [master_slots[0], master_slots[1], master_slots[4]]
    elif cadence == "autoridade_7x":
        selected = master_slots
    else:
        selected = master_slots[:5]

    # Reconcilia com peças já criadas / marcadas como prontas / publicadas
    by_slot: Dict[str, ContentAsset] = {}
    for p in existing_pieces or []:
        sources = p.sources_cited if isinstance(p.sources_cited, list) else []
        for s in sources:
            if isinstance(s, dict) and s.get("editorial_slot_id"):
                sid = str(s["editorial_slot_id"])
                if sid not in by_slot:
                    by_slot[sid] = p

    # Vincula cada peça da Linha Editorial à Carta #1 do Swipe File com Módulo 3 completo,
    # usando as pautas REAIS da carta adaptadas para a Persona do cliente!
    ranked_curated = get_swipe_highlights(niche, limit=max(10, len(selected)))
    top_letter = ranked_curated[0] if ranked_curated else None
    top_topics = ((top_letter.get("module_3_deliverables") or {}).get("topic_bank_24") or {}).get("items") or [] if top_letter else []
    picked_indices = [0, 3, 7, 12, 16, 19, 23]

    enriched: List[Dict[str, Any]] = []
    for idx, slot in enumerate(selected):
        linked = by_slot.get(slot["slot_id"])
        status = "pending"
        linked_piece_id = None
        tracking_code = None
        if linked:
            linked_piece_id = linked.id
            tracking_code = f"MZ-{linked.id:04d}"
            st = (linked.status or "draft").lower()
            if st == "published":
                status = "published"
            elif st in {"ready_monitoring", "approved"}:
                status = "ready_monitoring"
            else:
                status = "in_progress"

        t_idx = picked_indices[idx] if idx < len(picked_indices) else idx
        real_tp = top_topics[t_idx] if t_idx < len(top_topics) else (top_topics[idx] if idx < len(top_topics) else None)
        slot_title = _adapt_text_to_persona_world(real_tp["title"], dna) if real_tp and real_tp.get("title") else slot["title"]
        slot_format = real_tp.get("suggested_format") if real_tp and real_tp.get("suggested_format") else slot["format"]
        slot_pillar = _adapt_text_to_persona_world(real_tp["category"], dna) if real_tp and real_tp.get("category") else slot["pillar"]

        enriched.append({
            **slot,
            "title": slot_title,
            "format": slot_format,
            "pillar": slot_pillar,
            "recommended_swipe_letter_id": top_letter["id"] if top_letter else "",
            "recommended_swipe_letter_title": top_letter["title"] if top_letter else "",
            "status": status,
            "linked_piece_id": linked_piece_id,
            "tracking_code": tracking_code,
        })

    return enriched


def get_swipe_highlights(niche: str, limit: int = 80) -> List[Dict[str, Any]]:
    """
    Retorna as Cartas Curadas em 3 Módulos do banco PostgreSQL (`library_item_studies`),
    ranqueadas pela aderência ao nicho do cliente para abastecer o Estúdio.
    """
    try:
        indexer = SwipeBlueprintIndexer()
        ranked = indexer.rank(topic=niche or "autoridade", niche=niche or "", limit=limit)
        return [
            {
                "id": str(item.get("id") or ""),
                "db_id": item.get("db_id"),
                "study_id": item.get("study_id"),
                "study_number": item.get("study_number"),
                "letter_number": item.get("letter_number"),
                "title": item.get("title") or "Carta Clássica",
                "category": item.get("category") or "Hall da Fama",
                "author": item.get("author") or "Acervo Clássico",
                "framework": item.get("framework") or "Resposta Direta",
                "unique_mechanism": item.get("unique_mechanism") or "",
                "unique_mechanism_type": item.get("unique_mechanism_type") or "Desmistificação Tática",
                "cialdini_lever": item.get("cialdini_lever") or "Autoridade",
                "schwartz_stage": item.get("schwartz_stage") or "Nível 2 · Problema",
                "big_idea": item.get("big_idea") or "",
                "reusable_big_idea": item.get("reusable_big_idea") or item.get("big_idea") or "",
                "hook": item.get("hook") or "",
                "hook_variations": item.get("hook_variations") or [],
                "framework_stages": item.get("framework_stages") or [],
                "actionable_steps": item.get("actionable_steps") or [],
                "key_lessons": item.get("key_lessons") or [],
                "target_niches": item.get("target_niches") or [],
                "module_3_deliverables": item.get("module_3_deliverables") or {},
            }
            for item in ranked
        ]
    except Exception:
        return []


# =====================================================================
# 5. MOTOR DE TRANSPOSIÇÃO (SWIPE FILE x ESTUDO PRISMA 4 PILARES DO CLIENTE)
# =====================================================================

def transpose_swipe_to_prisma_dna(
    letter: Dict[str, Any],
    gate_and_dna: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Converte a engenharia persuasiva de qualquer carta do Swipe File (Big Idea, 5 Ganchos,
    8 Pilares Editoriais e 24 Pautas) diretamente para os 4 Pilares do Estudo PRISMA do cliente:
    1. Persona (VoC: dor, fala literal, desejo, objeção)
    2. Mercado (gargalo comercial e ruído dos concorrentes)
    3. Branding (inimigo em comum, mecanismo único e tese de posicionamento)
    4. Estratégia (divisão 60% Marca / 40% Vendas, oferta e CTA)

    IMPORTANTE: Exige que o Estudo PRISMA esteja pronto (`prisma_ready == True`).
    Quando `prisma_ready == False`, retorna o Gate PRISMA bloqueado com status explícito.
    """
    prisma_ready = bool(gate_and_dna.get("prisma_ready"))
    prereq = gate_and_dna.get("prerequisites") or {}
    dna = gate_and_dna.get("dna") or {}

    if not prisma_ready:
        return {
            "prisma_ready": False,
            "prerequisites": prereq,
            "letter_id": letter.get("id"),
            "letter_title": letter.get("title"),
            "message": (
                prereq.get("missing_message")
                or "O Estudo PRISMA (Mercado, Persona, Branding e Estratégia) deve estar pronto para alimentar o Motor de Transposição."
            ),
        }

    brand = dna["brand_name"]
    niche = dna["niche"]
    offer = dna["offer"]
    pain = dna["persona_pain"]
    desire = dna["persona_desire"]
    quote = dna["persona_quote"]
    objection = dna["persona_objection"]
    bottleneck = dna["market_bottleneck"]
    enemy = dna["common_enemy"]
    mechanism = dna["unique_mechanism"]
    thesis = dna["positioning_thesis"]
    kw = dna["cta_keyword"]

    m3 = letter.get("module_3_deliverables") or (letter.get("metadata") or {}).get("module_3_deliverables") or {}
    orig_bi = (
        (m3.get("big_idea") or {}).get("reusable_big_idea")
        or letter.get("reusable_big_idea")
        or letter.get("big_idea")
        or letter.get("title")
        or ""
    )
    letter_fw = letter.get("framework") or "Arquitetura Persuasiva"
    letter.get("unique_mechanism") or letter_fw

    # 1. Ponte Estratégica dos 4 Pilares PRISMA
    prisma_bridge = {
        "mercado": {
            "pillar_label": "01 · Mercado (Fase P & S do PRISMA)",
            "study_input": bottleneck,
            "application": (
                f"Enquanto o mercado de {niche} trava em '{bottleneck}', esta carta usa '{letter_fw}' "
                f"para abrir espaço próprio sem disputar preço."
            ),
        },
        "persona": {
            "pillar_label": "02 · Persona VoC (Fase R & I do PRISMA)",
            "study_input": f"Dor: {pain} · Desejo: {desire}",
            "application": (
                f"Conecta o gancho da carta diretamente a quem diz {quote}, validando a dor de '{pain}' "
                f"e apontando para '{desire}'."
            ),
        },
        "branding": {
            "pillar_label": "03 · Branding & Posicionamento (Fase S & M do PRISMA)",
            "study_input": f"Inimigo: {enemy} · Mecanismo: {mechanism}",
            "application": (
                f"Substitui o vilão original da carta pelo seu Inimigo em Comum ('{enemy}') e posiciona "
                f"o '{mechanism}' da {brand} como a única resposta lógica."
            ),
        },
        "estrategia": {
            "pillar_label": "04 · Estratégia & Copy 60/40 (Fase M & A do PRISMA)",
            "study_input": f"Oferta: {offer} · CTA: {kw}",
            "application": (
                f"Converte os 8 Pilares e as 24 Pautas desta carta em distribuição 60% Marca / 40% Vendas "
                f"para conduzir o comprador até '{offer}' via palavra-chave '{kw}'."
            ),
        },
    }

    # 2. Big Idea Convertida para a Persona do Cliente
    client_big_idea = _adapt_text_to_persona_world(orig_bi, dna)

    # 3. Os 5 Ganchos REAIS da Carta Adaptados para a Persona do Cliente (sem f-strings engessadas!)
    raw_hooks = (m3.get("five_hooks") or {}).get("items") or letter.get("hook_variations") or []
    pillar_labels_cycle = [
        "Persona · Atenção & Identificação",
        "Mercado · Leitura de Cenário",
        "Branding · Quebra de Crença",
        "Branding · Mecanismo & Critério",
        "Estratégia · Decisão & Próximo Passo",
    ]
    dna_lex_terms = _extract_dna_lexicon_terms(dna)
    transposed_hooks: List[Dict[str, Any]] = []
    for idx, orig_h in enumerate(raw_hooks[:5]):
        orig_hook_txt = (orig_h.get("hook") or orig_bi).strip()
        orig_angle = (orig_h.get("angle") or f"Gancho 0{idx + 1}").strip()
        orig_why = (orig_h.get("why_it_works") or "Mecanismo persuasivo extraído do Módulo 3 da carta.").strip()
        pilar_tag = pillar_labels_cycle[idx % len(pillar_labels_cycle)]
        adapted_hook = _adapt_text_to_persona_world(orig_hook_txt, dna)
        lex_anchor = dna_lex_terms[idx % len(dna_lex_terms)] if dna_lex_terms else ""
        if lex_anchor and lex_anchor.lower() not in adapted_hook.lower():
            adapted_hook = f"{adapted_hook} (foco em {lex_anchor})"
        transposed_hooks.append({
            "number": idx + 1,
            "original_angle": orig_angle,
            "original_hook": orig_hook_txt,
            "prisma_pillar": pilar_tag,
            "client_hook": adapted_hook,
            "lexical_anchor_used": lex_anchor or None,
            "why_it_fits_client": orig_why,
        })

    # 4. Os 8 Pilares REAIS da Carta Adaptados para a Linha Editorial do Cliente
    raw_pillars = (m3.get("editorial_line") or {}).get("pillars") or []
    pillar_axis_cycle = [
        ("Mercado & Cenário", "60% Marca"),
        ("Persona & Crenças", "60% Marca"),
        ("Critérios de Decisão", "60% Marca"),
        ("Branding & Mecanismo", "60% Marca"),
        ("Provas & Estudos de Caso", "60% Marca"),
        ("Comparação & Alternativas", "40% Vendas"),
        ("Bastidores & Objeções", "40% Vendas"),
        ("Oferta & Próximo Passo", "40% Vendas"),
    ]
    transposed_pillars: List[Dict[str, Any]] = []
    for idx, orig_p in enumerate(raw_pillars[:8]):
        orig_name = (orig_p.get("name") or f"Pilar 0{idx + 1}").strip()
        orig_desc = (orig_p.get("description") or "").strip()
        anchor_label, ratio_tag = pillar_axis_cycle[idx % len(pillar_axis_cycle)]
        transposed_pillars.append({
            "number": idx + 1,
            "original_name": orig_name,
            "original_description": orig_desc,
            "client_pillar_name": _adapt_text_to_persona_world(orig_name, dna),
            "prisma_anchor": anchor_label,
            "ratio_tag": ratio_tag,
            "client_direction": _adapt_text_to_persona_world(orig_desc, dna),
        })

    # 5. As 24 Pautas REAIS da Carta Adaptadas para a Persona do Cliente (preservando a lógica única de cada pauta!)
    raw_topics = (m3.get("topic_bank_24") or {}).get("items") or []
    transposed_topics_24: List[Dict[str, Any]] = []
    for idx, orig_t in enumerate(raw_topics[:24]):
        orig_title = (orig_t.get("title") or f"Pauta #{idx + 1:02d}").strip()
        orig_cat = (orig_t.get("category") or "Conteúdo").strip()
        orig_fmt = (orig_t.get("suggested_format") or "Carrossel").strip()
        orig_obj = (orig_t.get("objective") or "").strip()

        adapted_title = _adapt_text_to_persona_world(orig_title, dna)
        is_commercial = idx >= 18 or orig_cat.lower() in {"comerciais", "oferta", "conversão", "conversao"} or orig_fmt in {"Anúncio", "Carta de Vendas"}
        ratio_tag = "40% Vendas" if is_commercial else "60% Marca"

        low_t = adapted_title.lower()
        if any(k in low_t for k in ("oferta", "assinatura", "acompanhamento", "contratar", "diagnóstico", "garantia")):
            focus_pillar = "Estratégia & Oferta"
        elif any(k in low_t for k in ("método", "metodo", "mecanismo", "etapas", "como funciona", "critérios", "criterios", "curadoria")):
            focus_pillar = "Branding & Método"
        elif any(k in low_t for k in ("cenário", "cenario", "mercado", "tendência", "tendencia", "mudança", "mudanca")):
            focus_pillar = "Mercado & Contexto"
        else:
            focus_pillar = "Persona & Decisão"

        transposed_topics_24.append({
            "number": idx + 1,
            "original_title": orig_title,
            "client_title": adapted_title,
            "category": _adapt_text_to_persona_world(orig_cat, dna),
            "suggested_format": orig_fmt,
            "ratio_tag": ratio_tag,
            "primary_prisma_pillar": focus_pillar,
            "objective": _adapt_text_to_persona_world(orig_obj, dna),
            "prisma_tags": {
                "persona": pain[:70],
                "mercado": bottleneck[:70],
                "branding": mechanism[:65],
                "estrategia": f"{ratio_tag} · CTA: {kw}",
            },
        })

    return {
        "prisma_ready": True,
        "prisma_readiness": gate_and_dna.get("prisma_readiness"),
        "dna_provenance": gate_and_dna.get("dna_provenance"),
        "prerequisites": prereq,
        "letter_id": letter.get("id"),
        "letter_title": letter.get("title"),
        "study_dna_summary": {
            "brand_name": brand,
            "niche": niche,
            "offer": offer,
            "persona_pain": pain,
            "persona_desire": desire,
            "persona_quote": quote,
            "persona_objection": objection,
            "market_bottleneck": bottleneck,
            "common_enemy": enemy,
            "unique_mechanism": mechanism,
            "positioning_thesis": thesis,
            "cta_keyword": kw,
        },
        "prisma_bridge": prisma_bridge,
        "transposed_big_idea": {
            "original": orig_bi,
            "client_big_idea": client_big_idea,
        },
        "transposed_hooks": transposed_hooks,
        "transposed_pillars": transposed_pillars,
        "transposed_topics_24": transposed_topics_24,
        # Ativos de Persona ML / DNA v2 expostos na transposição (S3)
        "voice_bank": (dna.get("voice_bank") or [])[:15],
        "distinctive_lexicon": dna_lex_terms[:15],
        "voice_bank_hook_helpers": build_voice_bank_hook_suggestions(dna, limit=5),
        "claim_traceability": dna.get("claim_ids_by_field") or {},
    }


def import_international_brief_to_studio(
    db: Session,
    *,
    tenant: Tenant,
    study: PersonaStudy,
    brief_code: str,
) -> Dict[str, Any]:
    """
    Converte um Opportunity Brief internacional (`INTL-01`..) em:
    1. `Opportunity(opportunity_type='intl_arbitrage', origin_market=..., diffusion_lag_months=...)` no Radar.
    2. `ContentAsset` estruturado como **Pauta Importada** no Estúdio, já tropicalizado para regulação e pagamento BR (S5).
    """
    from database.marco_zero_models import ContentAsset
    from modules.radar.engine import sync_international_briefs_to_opportunities

    syn = study.synthesis_result if isinstance(study.synthesis_result, dict) else {}
    intl = syn.get("international") if isinstance(syn.get("international"), dict) else {}
    briefs = intl.get("briefs") if isinstance(intl.get("briefs"), list) else []

    target_brief = next(
        (b for b in briefs if isinstance(b, dict) and str(b.get("code") or "").upper() == str(brief_code or "").upper()),
        briefs[0] if briefs else None,
    )
    if not target_brief:
        raise LookupError(f"Opportunity Brief internacional '{brief_code}' não encontrado no estudo #{study.id}.")

    synced_opps = sync_international_briefs_to_opportunities(db, tenant.id, max_briefs=5)
    linked_opp = next(
        (
            o for o in synced_opps
            if isinstance(o.recommended_action, dict)
            and o.recommended_action.get("intl_brief_code") == target_brief.get("code")
        ),
        synced_opps[0] if synced_opps else None,
    )

    bp = target_brief.get("imported_studio_blueprint") if isinstance(target_brief.get("imported_studio_blueprint"), dict) else {}
    adaptations = target_brief.get("brazil_cultural_adaptations") or []
    asset_title = f"[Pauta Importada · {target_brief.get('origin_market', 'INTL')}] {target_brief.get('title', '')}"[:250]

    existing_asset = (
        db.query(ContentAsset)
        .filter(ContentAsset.tenant_id == tenant.id, ContentAsset.title == asset_title)
        .first()
    )
    if existing_asset:
        return {
            "content_asset_id": existing_asset.id,
            "opportunity_id": linked_opp.id if linked_opp else None,
            "title": existing_asset.title,
            "is_imported_brief": True,
            "origin_market": target_brief.get("origin_market"),
            "diffusion_lag_months": target_brief.get("diffusion_lag_months"),
        }

    body_txt = (
        f"PAUTA IMPORTADA & TROPICALIZADA (RADAR INTERNACIONAL PRISMA S5)\n"
        f"• Origem: {target_brief.get('country_hub')} ({target_brief.get('origin_market')}) · Defasagem Brasil: ~{target_brief.get('diffusion_lag_months')} meses\n"
        f"• Caso de Referência: {target_brief.get('origin_case_reference')}\n"
        f"• Mecanismo Estrangeiro: {target_brief.get('foreign_mechanism')}\n\n"
        f"ADAPTAÇÕES OBRIGATÓRIAS PARA O BRASIL ({target_brief.get('regulatory_guardrail')}):\n"
        + "\n".join(f"- {ad}" for ad in adaptations)
    )

    claim_codes = [linked_opp.prisma_claim_id] if (linked_opp and linked_opp.prisma_claim_id) else []
    asset = ContentAsset(
        tenant_id=tenant.id,
        title=asset_title,
        channel="instagram",
        format="carrossel",
        status="draft",
        concept=f"Arbitragem Internacional ({target_brief.get('code')}) · {target_brief.get('origin_case_reference')}",
        angle=bp.get("editorial_angle") or "",
        hook=bp.get("ready_hook") or target_brief.get("title"),
        body=body_txt,
        cta=bp.get("cta") or "Chame no Direct para diagnóstico.",
        visual_direction=f"Estética editorial comparativa ({target_brief.get('country_hub')} -> Brasil) respeitando {target_brief.get('regulatory_guardrail')}.",
        hypothesis=f"Testar modelo internacional com ineditismo {round(float(target_brief.get('novelty_in_br', 0.8))*100)}% no Brasil.",
        sources_cited=[
            {
                "type": "prisma_international_brief",
                "code": target_brief.get("code"),
                "origin_market": target_brief.get("origin_market"),
                "reference": target_brief.get("origin_case_reference"),
            }
        ],
        linked_opportunity_id=linked_opp.id if linked_opp else None,
        claim_ids=claim_codes,
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)

    return {
        "content_asset_id": asset.id,
        "opportunity_id": linked_opp.id if linked_opp else None,
        "title": asset.title,
        "hook": asset.hook,
        "is_imported_brief": True,
        "origin_market": target_brief.get("origin_market"),
        "diffusion_lag_months": target_brief.get("diffusion_lag_months"),
        "claim_ids": claim_codes,
    }
