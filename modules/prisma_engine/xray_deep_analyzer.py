"""MARCO ZERO — Orquestrador da Análise Profunda em 4 Pilares (`xray_deep_analyzer.py`).

Consome o Arquivo Bruto (`raw_corpus.json`) + amostra real do Estúdio 50/50, executa os 4 Prompts
Especialistas em `gpt-4o` (Pilares 1–3 em paralelo -> Pilar 4 encadeado), audita códigos `[E0xx]`,
léxico proibido e slots humanos `identity_50`, e gera o Arquivo de Análise (`dossier_analysis.json`).
"""
from __future__ import annotations

import json
import logging
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Tuple

from modules.prisma_engine.xray_editor import (
    SCHWARTZ_STAGE_LABELS,
    _extract_market_snapshot,
    _extract_persona_snapshot,
)
from modules.prisma_engine.xray_prompts import (
    BANNED_AI_TERMS,
    BROKEN_TEMPLATE_MARKERS,
    build_pillar1_persona_prompt,
    build_pillar2_market_prompt,
    build_pillar3_branding_prompt,
    build_pillar4_studio_prompt,
)
from modules.prisma_engine.xray_validators import (
    find_regulatory_violations,
    is_regulated_niche,
    sanitize_and_validate_authorial_slots,
)

logger = logging.getLogger("prisma.xray_deep_analyzer")

FORBIDDEN_FAKE_MARKERS = ("rival 1", "relato público", "relato publico", "sorriso_facil_rival", "implantes_express_rival")

LLMCallFn = Callable[[str, str, str], Optional[Dict[str, Any]]]


def _default_gpt4o_call(pillar_name: str, sys_prompt: str, user_prompt: str) -> Optional[Dict[str, Any]]:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key or "PYTEST_CURRENT_TEST" in os.environ:
        return None
    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key, timeout=60.0, max_retries=1)
        resp = client.chat.completions.create(
            model=os.getenv("XRAY_LLM_MODEL", "gpt-4o"),
            temperature=0.45,
            max_tokens=2200,
            response_format={"type": "json_object"},
            messages=[{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_prompt}],
        )
        return json.loads((resp.choices[0].message.content or "").strip())
    except Exception as exc:
        logger.warning("Chamada gpt-4o falhou em %s: %s", pillar_name, exc)
        return None


def validate_pillar_json(
    pillar_key: str,
    data: Any,
    *,
    valid_codes: set[str],
    required_keys: Tuple[str, ...],
    regulated: bool = False,
) -> Tuple[bool, str]:
    if not isinstance(data, dict):
        return False, f"{pillar_key}:nao_e_dict"
    for rk in required_keys:
        if rk not in data or not data[rk]:
            return False, f"{pillar_key}:chave_ausente:{rk}"

    # Checa termos banidos apenas na voz autoral (excluindo citações literais de concorrentes/vozes em `saturated_promises_to_avoid` e `verbatim_anchor`)
    audit_copy = json.loads(json.dumps(data, ensure_ascii=False))
    if isinstance(audit_copy.get("positioning_opportunity"), dict):
        audit_copy["positioning_opportunity"].pop("saturated_promises_to_avoid", None)
        audit_copy["positioning_opportunity"].pop("common_enemy", None)
    if isinstance(audit_copy.get("errc_action_plan"), dict):
        audit_copy["errc_action_plan"].pop("eliminar", None)
    for obj in (audit_copy.get("deep_objections") or []) if isinstance(audit_copy.get("deep_objections"), list) else []:
        if isinstance(obj, dict):
            obj.pop("verbatim_anchor", None)

    serialized = json.dumps(audit_copy, ensure_ascii=False).lower()
    for term in BANNED_AI_TERMS:
        if term in serialized:
            return False, f"{pillar_key}:termo_banido:{term}"
    for fake in FORBIDDEN_FAKE_MARKERS:
        if fake in serialized:
            return False, f"{pillar_key}:marcador_falso:{fake}"

    reg_violations = find_regulatory_violations(data, regulated=regulated)
    if reg_violations:
        return False, f"{pillar_key}:promessa_regulatoria_proibida:{reg_violations[0]}"

    # Sanitiza códigos de evidência citados contra o conjunto real (evita alucinação de [E999])
    if pillar_key == "pillar1_persona" and valid_codes:
        objs = data.get("deep_objections") or []
        if not isinstance(objs, list) or len(objs) != 3:
            return False, "pillar1:deep_objections_tamanho_invalido"
        for obj in objs:
            codes = [str(c).strip() for c in (obj.get("evidence_codes") or []) if str(c).strip() in valid_codes]
            if not codes:
                return False, "pillar1:evidence_codes_invalidos"
            obj["evidence_codes"] = codes
        for trig in data.get("decision_triggers") or []:
            c = str(trig.get("evidence_code") or "").strip()
            if c not in valid_codes:
                trig["evidence_code"] = next(iter(sorted(valid_codes)))

    if pillar_key == "pillar4_studio":
        for broken in BROKEN_TEMPLATE_MARKERS:
            if broken in serialized:
                return False, f"pillar4:placeholder_quebrado:{broken}"
        blocks = data.get("reels_50_50_blocks") or []
        for b in blocks:
            c = str(b.get("evidence_code") or "").strip()
            if c and valid_codes and c not in valid_codes:
                b["evidence_code"] = ""
        slot_violations, cleaned_p4 = sanitize_and_validate_authorial_slots(data)
        if slot_violations:
            return False, f"pillar4:slot_autoral_preenchido_em_primeira_pessoa:{slot_violations[0]}"
        if isinstance(cleaned_p4, dict):
            if "caption_blueprint" in cleaned_p4:
                data["caption_blueprint"] = cleaned_p4["caption_blueprint"]
            if "reels_50_50_blocks" in cleaned_p4:
                data["reels_50_50_blocks"] = cleaned_p4["reels_50_50_blocks"]
    return True, "ok"


def _fallback_pillar1(raw_corpus: Dict[str, Any], persona_snap: Dict[str, Any], business_name: str, city: str) -> Dict[str, Any]:
    ig = raw_corpus.get("client_instagram") or {}
    quotes = persona_snap.get("voice_quotes") or []
    lex = persona_snap.get("lexicon_top") or []
    sub = raw_corpus.get("subniche") or {}
    label = sub.get("label") or "seu segmento"
    objs = []
    for i in range(3):
        q = quotes[i] if i < len(quotes) else {"code": "E001", "quote": f"Dúvida recorrente sobre {label}", "platform": "web"}
        objs.append({
            "rank": str(i + 1),
            "title": f"Receio de resultado insatisfatório ({q['platform']})",
            "evidence_codes": [q["code"]],
            "verbatim_anchor": q["quote"],
            "psychological_root": "Falta de critério prévio verificável antes da decisão comercial.",
            "commercial_bleed": "Leads pedem preço, comparam com ofertas baratas e somem do WhatsApp.",
            "communication_antidote": f"Antecipar diagnóstico claro e protocolo visual da {business_name}.",
        })
    return {
        "client_profile_audit": {
            "headline": f"Auditoria inicial de @{ig.get('username')}" if ig.get("captured") else f"Perfil digital de {business_name}",
            "bio_diagnosis": (ig.get("biography") or "Sem bio capturada — explicite praça e critério técnico logo na 1ª linha.")[:240],
            "engagement_reading": f"{ig.get('followers_count', 0)} seguidores e taxa de {ig.get('engagement_rate_pct', 0)}% nos últimos posts." if ig.get("captured") else "Dados do perfil não informados.",
            "content_pattern": "Predomínio de vitrine institucional sem tensão comercial clara.",
            "immediate_fix": "Substituir CTA genérico por chamada diagnóstica ligada ao mecanismo próprio.",
        },
        "buyer_anthropology": {
            "decision_profile": f"Comprador criterioso em {city} pesquisando segurança e previsibilidade em {label}.",
            "hidden_desire": "Sentir segurança técnica sem parecer artificial ou correr risco de retrabalho.",
            "dominant_emotions": persona_snap.get("dominant_emotions") or ["ansiedade", "cautela", "esperança"],
            "tribal_lexicon_insight": f"Vocabulário dominante capturado: {', '.join(lex[:5]) or label}.",
        },
        "deep_objections": objs,
        "decision_triggers": [
            {"trigger": "Explicação passo a passo do método antes de falar preço", "evidence_code": objs[0]["evidence_codes"][0], "how_to_activate": "Mostrar checklist técnico no primeiro contato."}
        ],
    }


def _fallback_pillar2(raw_corpus: Dict[str, Any], market_snap: Dict[str, Any], business_name: str, city: str) -> Dict[str, Any]:
    comps = market_snap.get("local_competitors") or []
    seo = raw_corpus.get("seo_dossier") or {}
    ads = raw_corpus.get("meta_ads") or {}
    comp_map = [
        {
            "name": c.get("name"),
            "authority_score": min(10, max(5, round(float(c.get("rating") or 4.5) * 1.6))),
            "differentiation_score": 5 if c.get("observed_promise") else 4,
            "observed_angle": (c.get("observed_promise") or "Presença concentrada em nota do Google Maps.")[:160],
            "vulnerability": "Baixa explicação de método proprietário antes do contato.",
        }
        for c in comps[:5]
    ]
    comp_map.append({"name": business_name, "authority_score": 7, "differentiation_score": 8, "observed_angle": "Espaço aberto de posicionamento por protocolo proprietário", "vulnerability": "Consolidar prova digital contínua"})
    return {
        "market_reality_thesis": f"Em {city}, {len(comps)} players disputam atenção com notas altas no Google, enquanto {ads.get('total_ads', 0)} anúncios na Meta repetem promessas similares.",
        "local_competition_map": comp_map,
        "seo_and_search_intelligence": {
            "who_owns_google": ", ".join(d.get("domain") for d in (seo.get("top_domains") or [])[:4]) or "portais e blogs generalistas",
            "dominant_content_format": "Artigos informativos amplos sem ponte de diagnóstico local.",
            "missing_opportunity_in_serp": f"Páginas locais em {city} respondendo objeções reais de segurança e etapas.",
            "top_keywords_to_attack": [q for q in (seo.get("queries_run") or [])[:4]],
        },
        "meta_ads_teardown": {
            "dominant_hooks": [a.get("hook") for a in (ads.get("ads") or [])[:3] if a.get("hook")] or ["Chamadas genéricas para avaliação"],
            "format_trend": "Predomínio de vídeos curtos em Reels falados direto para câmera.",
            "saturation_trap": "Todos prometem transformação sem explicar critério de indicação.",
            "counter_angle": "Abrir desconstruindo o erro mais temido pelo público antes de ofertar avaliação.",
        },
        "competitor_blindspot": {
            "title": "Falta de educação pré-orçamento na praça",
            "summary": f"Concorrentes em {city} exibem credenciais, mas poucos mostram o critério técnico antes do preço.",
            "strategic_warning": "Publicar o roteiro de contraste esta semana usando provas reais da própria equipe.",
        },
    }


def _fallback_pillar3(raw_corpus: Dict[str, Any], market_snap: Dict[str, Any], business_name: str, city: str) -> Dict[str, Any]:
    sub = raw_corpus.get("subniche") or {}
    label = sub.get("label") or "seu segmento"
    ws = market_snap.get("primary_white_space") or {}
    red = [str(x) for x in (sub.get("red_ocean") or []) if x][:3] or ["Avaliação sem compromisso", "Atendimento personalizado", "Transformação rápida"]
    return {
        "positioning_opportunity": {
            "title": f"Em {label}, quem explica o critério antes do preço lidera a praça",
            "executive_argument": f"{business_name} pode sair da comparação por preço em {city} ocupando o espaço '{ws.get('title') or label}'.",
            "category_pov": "A qualidade da decisão vem antes do procedimento.",
            "common_enemy": red[0],
            "saturated_promises_to_avoid": red,
        },
        "proprietary_mechanism": {
            "name": f"Protocolo Critério {business_name.split()[0]}",
            "tagline": "Previsibilidade documentada antes de qualquer etapa.",
            "how_it_works_3_steps": ["1. Triagem de expectativa e risco", "2. Demonstração técnica em consulta", "3. Plano de acompanhamento por fases"],
        },
        "errc_action_plan": {
            "eliminar": "; ".join(red[:2]),
            "reduzir": "Respostas secas de tabela de preço no WhatsApp sem contexto",
            "elevar": "Transparência documental das etapas antes do orçamento",
            "criar": f"Avaliação diagnóstica estruturada da {business_name}",
        },
        "offer_and_risk_reversal": {
            "entry_ritual": "Avaliação diagnóstica com explicação visual das opções.",
            "ethical_guarantee": f"Transparência integral de escopo conforme {sub.get('regulatory_body') or 'normas éticas vigentes'}.",
            "price_anchor_argument": "Comparar custo de retrabalho vs. execução planejada.",
        },
        "category_entry_points": [
            {"moment": "Medo de resultado artificial", "buyer_thought": "E se eu me arrepender depois?", "angle_to_publish": "Critérios de naturalidade e previsibilidade"},
        ],
    }


def _fallback_pillar4(studio_sample: Dict[str, Any], pillar3: Dict[str, Any], business_name: str) -> Dict[str, Any]:
    blocks = [
        {
            "stage": str(b.get("tag") or "BLOCO"),
            "role": str(b.get("role") or "swipe_50"),
            "spoken_copy": str(b.get("content") or ""),
            "evidence_code": str(b.get("evidence_code") or ""),
        }
        for b in (studio_sample.get("blocks") or [])
    ]
    cap = studio_sample.get("caption") or {}
    return {
        "studio_editorial_rationale": "Estrutura baseada em carta clássica do Swipe File combinada com falas reais do comprador e blocos reservados para sua prova autoral.",
        "reels_50_50_blocks": blocks,
        "caption_blueprint": {
            "hook_line": str(cap.get("hook_line") or f"O critério que separa um resultado natural em {business_name}"),
            "body": str(cap.get("body") or "[SEU TOQUE AUTORAL: conte um caso prático da sua semana.]"),
            "cta_line": str(cap.get("cta_line") or "Comente CRITERIO para receber o roteiro de avaliação."),
        },
        "whatsapp_closing_playbook": {
            "cta_keyword": "CRITERIO",
            "opening_reply": "Oi! Vi que você comentou CRITERIO. Antes de falar de valores, o que mais te preocupa hoje na sua escolha?",
            "qualifying_question": "Você já fez alguma avaliação antes ou está pesquisando pela primeira vez?",
            "objection_handling_script": "Justamente por esse receio, mostramos cada etapa na avaliação diagnóstica antes de você decidir.",
            "risk_reversal_offer": (pillar3.get("offer_and_risk_reversal") or {}).get("entry_ritual", "Avaliação diagnóstica transparente"),
        },
        "quick_win_72h": [
            "Dia 1 · Atualizar bio e destaque principal do Instagram com o critério proprietário.",
            "Dia 2 · Gravar o Reels 50/50 abaixo inserindo sua prova real no bloco de identidade.",
            "Dia 3 · Retomar os últimos 10 contatos no WhatsApp aplicando a pergunta de qualificação.",
        ],
    }


def _run_pillar_with_retry(
    call_llm: LLMCallFn,
    pillar_key: str,
    sys_prompt: str,
    user_prompt: str,
    *,
    valid_codes: set[str],
    required_keys: Tuple[str, ...],
    regulated: bool = False,
) -> Tuple[Optional[Dict[str, Any]], bool, str]:
    r = call_llm(pillar_key, sys_prompt, user_prompt)
    ok, err = validate_pillar_json(
        pillar_key,
        r,
        valid_codes=valid_codes,
        required_keys=required_keys,
        regulated=regulated,
    )
    if ok and r:
        return r, True, "ok"
    # 1 retry corretivo apenas se houver resposta LLM que violou regra editorial (nunca em offline/None)
    if r is not None:
        extra_guidance = ""
        if "promessa_regulatoria_proibida" in err:
            extra_guidance = (
                " PROIBIDO usar 'garante', 'garantimos', 'garantindo', 'garantido', 'asseguramos' ou promessas absolutas; "
                "use 'permite acompanhar', 'estrutura o planejamento', 'reduz a previsibilidade de falhas'."
            )
        elif "slot_autoral_preenchido_em_primeira_pessoa" in err:
            extra_guidance = (
                " Dentro de [SEU TOQUE AUTORAL: ...] e [SUA PROVA REAL: ...], escreva APENAS instrução orientativa neutra "
                "para o profissional preencher; NUNCA invente caso em 1ª pessoa ('eu atendi', 'nossa clínica atendeu', 'meu paciente')."
            )
        retry_usr = (
            f"{user_prompt}\n\nATENÇÃO CRÍTICA: Sua tentativa anterior foi rejeitada por '{err}'. "
            "NUNCA use o termo rejeitado nem flexões dele (ex.: em vez de 'personalizado/personalizada', escreva "
            "'sob medida para cada caso', 'específico' ou 'planejado caso a caso')."
            f"{extra_guidance} Reescreva o JSON corrigido."
        )
        r2 = call_llm(pillar_key, sys_prompt, retry_usr)
        ok2, err2 = validate_pillar_json(
            pillar_key,
            r2,
            valid_codes=valid_codes,
            required_keys=required_keys,
            regulated=regulated,
        )
        if ok2 and r2:
            return r2, True, "ok_after_retry"
        return None, False, err2
    return None, False, err


def run_deep_analysis(
    raw_corpus: Dict[str, Any],
    studio_sample: Dict[str, Any],
    *,
    business_name: str,
    segment: str,
    city: str,
    llm_fn: Optional[LLMCallFn] = None,
) -> Dict[str, Any]:
    """Executa os 4 Prompts Especialistas sobre `raw_corpus`, audita e monta `dossier_analysis`."""
    call_llm = llm_fn or _default_gpt4o_call
    ev_by_code = {str(e.get("code")): e for e in (raw_corpus.get("evidence") or []) if e.get("code")}
    valid_codes = set(ev_by_code.keys())

    # Adapta visão compatível para helpers de snapshot
    study_view = {
        **raw_corpus,
        "persona": raw_corpus.get("persona_ml") or raw_corpus.get("persona") or {},
        "market": raw_corpus.get("market_intel") or raw_corpus.get("market") or {},
    }
    persona_snap = _extract_persona_snapshot(study_view, ev_by_code)
    market_snap = _extract_market_snapshot(study_view)

    sub = raw_corpus.get("subniche") or {}
    regulated = is_regulated_niche(segment, str(sub.get("macro_slug") or ""))

    p1_sys, p1_usr = build_pillar1_persona_prompt(raw_corpus, business_name, city)
    p2_sys, p2_usr = build_pillar2_market_prompt(raw_corpus, business_name, city)
    p3_sys, p3_usr = build_pillar3_branding_prompt(raw_corpus, business_name, city)

    with ThreadPoolExecutor(max_workers=3) as pool:
        f1 = pool.submit(_run_pillar_with_retry, call_llm, "pillar1_persona", p1_sys, p1_usr, valid_codes=valid_codes, required_keys=("client_profile_audit", "buyer_anthropology", "deep_objections"), regulated=regulated)
        f2 = pool.submit(_run_pillar_with_retry, call_llm, "pillar2_market", p2_sys, p2_usr, valid_codes=valid_codes, required_keys=("market_reality_thesis", "local_competition_map", "seo_and_search_intelligence", "meta_ads_teardown", "competitor_blindspot"), regulated=regulated)
        f3 = pool.submit(_run_pillar_with_retry, call_llm, "pillar3_branding", p3_sys, p3_usr, valid_codes=valid_codes, required_keys=("positioning_opportunity", "proprietary_mechanism", "errc_action_plan"), regulated=regulated)
        (r1, ok1, err1), (r2, ok2, err2), (r3, ok3, err3) = f1.result(), f2.result(), f3.result()

    modes: Dict[str, str] = {}
    p1 = r1 if ok1 and r1 else _fallback_pillar1(raw_corpus, persona_snap, business_name, city)
    modes["pillar1"] = "gpt-4o" if ok1 else f"fallback:{err1}"

    p2 = r2 if ok2 and r2 else _fallback_pillar2(raw_corpus, market_snap, business_name, city)
    modes["pillar2"] = "gpt-4o" if ok2 else f"fallback:{err2}"

    p3 = r3 if ok3 and r3 else _fallback_pillar3(raw_corpus, market_snap, business_name, city)
    modes["pillar3"] = "gpt-4o" if ok3 else f"fallback:{err3}"

    p4_sys, p4_usr = build_pillar4_studio_prompt(raw_corpus, studio_sample, p1, p3, business_name, city, pillar2=p2)
    r4, ok4, err4 = _run_pillar_with_retry(call_llm, "pillar4_studio", p4_sys, p4_usr, valid_codes=valid_codes, required_keys=("reels_50_50_blocks", "caption_blueprint", "whatsapp_closing_playbook", "quick_win_72h"), regulated=regulated)
    p4 = r4 if ok4 and r4 else _fallback_pillar4(studio_sample, p3, business_name)
    _, p4 = sanitize_and_validate_authorial_slots(p4)
    modes["pillar4"] = "gpt-4o" if ok4 else f"fallback:{err4}"

    # Converte para formato retrocompatível com router / PDF / frontend
    stage = int(sub.get("sophistication_stage") or 4)
    top_pains = [
        {
            "rank": str(o.get("rank") or idx),
            "evidence_code": (o.get("evidence_codes") or ["E001"])[0],
            "evidence_codes": o.get("evidence_codes") or [],
            "source_platform": str((ev_by_code.get((o.get("evidence_codes") or [""])[0]) or {}).get("platform") or "web"),
            "pain": str(o.get("title") or ""),
            "buyer_inner_monologue": str(o.get("verbatim_anchor") or ""),
            "commercial_impact": str(o.get("commercial_bleed") or ""),
            "antidote": str(o.get("communication_antidote") or ""),
            "psychological_root": str(o.get("psychological_root") or ""),
        }
        for idx, o in enumerate((p1.get("deep_objections") or [])[:3], start=1)
    ]

    pos_p3 = p3.get("positioning_opportunity") or {}
    pos_compat = {
        "title": str(pos_p3.get("title") or ""),
        "summary": str(pos_p3.get("executive_argument") or ""),
        "category_pov": str(pos_p3.get("category_pov") or ""),
        "common_enemy": str(pos_p3.get("common_enemy") or ""),
        "saturated_promises_to_avoid": list(pos_p3.get("saturated_promises_to_avoid") or []),
    }
    blocks_p4 = p4.get("reels_50_50_blocks") or []
    ready_script = {
        "swipe_reference": f"{(studio_sample.get('letter') or {}).get('title', 'Swipe File')} · {(studio_sample.get('letter') or {}).get('author', 'Marco Zero')}",
        "why_this_structure_works": str(p4.get("studio_editorial_rationale") or ""),
        "blocks": blocks_p4,
    }
    cited_codes = {c for p in top_pains for c in (p.get("evidence_codes") or []) if c in ev_by_code}
    for q in persona_snap.get("voice_quotes") or []:
        if q.get("code") in ev_by_code:
            cited_codes.add(q["code"])

    return {
        "schema": "marco_zero_dossier_analysis_v2",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "business_name": business_name,
        "segment": segment,
        "city_or_scope": city,
        "resolved_subniche": sub.get("slug"),
        "resolved_macro": sub.get("macro_slug"),
        "editor_mode": "deep_4_pillars_gpt4o" if all(v == "gpt-4o" for v in modes.values()) else "hybrid_deep_analysis",
        "pillar_modes": modes,
        "source_telemetry": {
            "elapsed_s": raw_corpus.get("elapsed_s"),
            "memory": raw_corpus.get("memory") or {},
            "sources": raw_corpus.get("sources") or [],
            "page_reading": raw_corpus.get("page_reading") or {},
            "total_evidence_corpus": len(raw_corpus.get("evidence") or []),
        },
        "sector_intelligence": {
            "canonical_subniche": sub.get("name") or sub.get("label") or segment,
            "macro_sector": sub.get("macro") or "Serviços Especializados",
            "sophistication_stage": stage,
            "sophistication_label": SCHWARTZ_STAGE_LABELS.get(stage, SCHWARTZ_STAGE_LABELS[4]),
            "regulatory_body": sub.get("regulatory_body") or "LGPD / CONAR",
            "typical_price_bands": sub.get("price_bands") or [],
            "porter_diagnosis": sub.get("porter_summary") or "",
        },
        # 4 Pilares Profundos
        "pillar1_persona": p1,
        "pillar2_market": p2,
        "pillar3_branding": p3,
        "pillar4_studio": p4,
        # Dados factuais de lastro para gráficos e mídia no PDF
        "client_instagram": raw_corpus.get("client_instagram") or {},
        "seo_dossier": raw_corpus.get("seo_dossier") or {},
        "meta_ads": raw_corpus.get("meta_ads") or {},
        "persona_snapshot": persona_snap,
        "market_snapshot": market_snap,
        "studio_sample": {**studio_sample, "blocks": [
            {
                "tag": b.get("stage"),
                "swipe_structure_origin": b.get("swipe_structure_origin") or "",
                "role": b.get("role"),
                "content": b.get("spoken_copy"),
                "evidence_code": b.get("evidence_code", ""),
            }
            for b in blocks_p4
        ], "caption": {**(studio_sample.get("caption") or {}), **(p4.get("caption_blueprint") or {})}},
        "evidence_index": [ev_by_code[c] for c in sorted(cited_codes)],
        # Chaves retrocompatíveis
        "positioning_opportunity": pos_compat,
        "errc_action_plan": p3.get("errc_action_plan") or {},
        "top_audience_pains": top_pains,
        "competitor_blindspot": p2.get("competitor_blindspot") or {},
        "weekly_commercial_angle": {
            "title": (studio_sample.get("letter") or {}).get("title") or pos_compat["title"],
            "hook": str((p4.get("caption_blueprint") or {}).get("hook_line") or ""),
            "structure": [f"{b.get('stage')}: {b.get('spoken_copy')}" for b in blocks_p4],
        },
        "ready_to_record_script": ready_script,
        "whatsapp_closing_playbook": p4.get("whatsapp_closing_playbook") or {},
        "quick_win_72h": p4.get("quick_win_72h") or [],
        "sample_transparency": {
            "mode": "deep_4_pillars_v2",
            "note": (
                f"Estudo construído sobre {len(raw_corpus.get('evidence') or [])} evidências reais, "
                "auditoria de Instagram, leitura SEO do Google e Biblioteca de Anúncios da Meta."
            ),
        },
    }


def export_dossier_analysis(dossier: Dict[str, Any], output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(dossier, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    return output_path
