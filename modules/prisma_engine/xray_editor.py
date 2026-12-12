"""MARCO ZERO — Editor Executivo Restrito e Auditado para o Raio-X (`xray_editor.py`).

Recebe EXCLUSIVAMENTE saídas reais dos motores (`xray_engine` + `xray_studio_sample`), extrai um recorte enxuto
dos 4 Pilares do PRISMA (sem canibalizar o produto pago) e, quando online, usa `gpt-4o` apenas como editor de
narrativa restrito aos códigos reais `[E0xx]`. Um validador estrito rejeita alucinações e ativa o fallback
determinístico ancorado nos mesmos dados reais.
"""
from __future__ import annotations

import json
import logging
import os
import re
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger("prisma.xray_editor")

SCHWARTZ_STAGE_LABELS = {
    1: "Estágio 1/5 · Mercado Virgem (promessa direta ainda funciona)",
    2: "Estágio 2/5 · Promessa Ampliada (exige prova quantitativa)",
    3: "Estágio 3/5 · Era do Mecanismo (quem não explica o método vira commodity)",
    4: "Estágio 4/5 · Mecanismo Saturado (exige protocolo proprietário e prova visual)",
    5: "Estágio 5/5 · Ceticismo Máximo (só converte quem desmascara clichês e gera identificação)",
}

BANNED_AI_TERMS = (
    "destravar", "alavancar", "potencializar", "ecossistema", "sinergia",
    "holístico", "holistico", "sem promessas vazias", "9 em cada 10",
    "o céu é o limite", "métrica de vaidade", "métricas de vaidade",
    "no cenário atual", "no mundo atual", "mergulhar",
)
FORBIDDEN_FAKE_MARKERS = ("rival 1", "relato público", "relato publico", "sorriso_facil_rival", "implantes_express_rival")


def _build_evidence_lookup(study: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    return {str(e.get("code")): e for e in (study.get("evidence") or []) if e.get("code")}


_NON_VOC_PLATFORMS = {"meta_ads_library", "google_business", "google_seo", "google_seo_serp"}


def _is_organic_voc_quote(text: str, platform: str) -> bool:
    plat = (platform or "").strip().lower()
    low = (text or "").strip().lower()
    if plat in _NON_VOC_PLATFORMS:
        return False
    if not low or low.startswith("estabelecimento '") or low.startswith("anúncio ativo (") or low.startswith("anuncio ativo ("):
        return False
    return True


def _extract_persona_snapshot(study: Dict[str, Any], ev_by_code: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    persona = study.get("persona") or {}
    vb_raw = persona.get("voice_bank") or []
    quotes: List[Dict[str, str]] = []
    seen_q: set[str] = set()
    for item in vb_raw:
        if isinstance(item, dict):
            q = str(item.get("quote") or "").strip()
            code = str(item.get("code") or "")
            emo = str(item.get("emotion") or "")
        else:
            q, code, emo = str(item or "").strip(), "", ""
        ev = ev_by_code.get(code) or {}
        plat = str(ev.get("platform") or "web")
        if not _is_organic_voc_quote(q, plat) or q.lower()[:60] in seen_q:
            continue
        seen_q.add(q.lower()[:60])
        quotes.append({
            "code": code or "E001",
            "quote": q[:220],
            "platform": plat,
            "url": str(ev.get("url") or ""),
            "emotion": emo,
        })
        if len(quotes) >= 3:
            break

    # Fallback factual se voice_bank estiver vazio mas houver evidências reais orgânicas
    if len(quotes) < 3:
        for ev in (study.get("evidence") or []):
            txt = str(ev.get("excerpt") or "").strip()
            plat = str(ev.get("platform") or "web")
            if not _is_organic_voc_quote(txt, plat) or txt.lower()[:60] in seen_q:
                continue
            seen_q.add(txt.lower()[:60])
            quotes.append({
                "code": str(ev.get("code") or ""),
                "quote": txt[:220],
                "platform": plat,
                "url": str(ev.get("url") or ""),
                "emotion": "atencao",
            })
            if len(quotes) >= 3:
                break

    lex_terms = [
        str(x.get("term")).strip()
        for x in (persona.get("lexicon") or [])
        if isinstance(x, dict) and x.get("term")
    ][:5]
    emotions = (persona.get("emotions") or {}).get("dominant_triad") or []
    return {
        "voice_quotes": quotes,
        "lexicon_top": lex_terms,
        "dominant_emotions": [str(e) for e in emotions[:3]],
    }


def _extract_market_snapshot(study: Dict[str, Any]) -> Dict[str, Any]:
    market = study.get("market") or {}
    absa_raw = market.get("absa") or {}
    absa_top = []
    for asp, stats in sorted(
        absa_raw.items(),
        key=lambda kv: float((kv[1] or {}).get("net_dissatisfaction") or 0.0),
        reverse=True,
    )[:3]:
        absa_top.append({
            "aspect": asp,
            "negative_rate": round(float((stats or {}).get("negative_rate") or 0.0) * 100, 1),
            "mentions": int((stats or {}).get("mentions") or 0),
        })

    ws_list = market.get("white_spaces") or []
    primary_ws = ws_list[0] if ws_list and isinstance(ws_list[0], dict) else {}
    local_comps = [
        {
            "name": c.get("name"),
            "rating": c.get("rating"),
            "reviews": c.get("reviews"),
            "category": c.get("category"),
            "website": c.get("website"),
            "observed_promise": c.get("observed_promise") or "",
            "scrape_status": c.get("scrape_status") or "",
        }
        for c in (study.get("local_competitors") or [])[:4]
    ]
    return {
        "local_competitors": local_comps,
        "absa_critical": absa_top,
        "primary_white_space": {
            "code": primary_ws.get("code") or "WS-01",
            "title": primary_ws.get("title") or "",
            "blue_ocean_angle": primary_ws.get("blue_ocean_angle") or "",
            "gap_score": primary_ws.get("gap_score") or 0.0,
        },
        "errc_base": market.get("errc") or {},
    }


def validate_editor_output(
    parsed: Any,
    *,
    valid_codes: set[str],
) -> Tuple[bool, str]:
    """Rejeita qualquer saída da LLM que invente códigos [E0xx], nomes falsos ou léxico proibido."""
    if not isinstance(parsed, dict):
        return False, "json_invalido"
    pos = parsed.get("positioning_opportunity")
    pains = parsed.get("top_audience_pains")
    blind = parsed.get("competitor_blindspot")
    errc = parsed.get("errc_action_plan")
    wa = parsed.get("whatsapp_closing_playbook")
    qw = parsed.get("quick_win_72h")
    if not isinstance(pos, dict) or not str(pos.get("title") or "").strip():
        return False, "positioning_ausente"
    if not isinstance(pains, list) or len(pains) != 3:
        return False, "top_audience_pains_tamanho_invalido"
    if not isinstance(blind, dict) or not str(blind.get("summary") or "").strip():
        return False, "blindspot_ausente"
    if not isinstance(errc, dict) or not isinstance(wa, dict) or not isinstance(qw, list):
        return False, "blocos_obrigatorios_ausentes"

    if valid_codes:
        for p in pains:
            if not isinstance(p, dict):
                return False, "pain_invalida"
            code = str(p.get("evidence_code") or "").strip()
            if code not in valid_codes:
                return False, f"evidence_code_alucinado:{code}"

    serialized = json.dumps(parsed, ensure_ascii=False).lower()
    for term in BANNED_AI_TERMS:
        if term in serialized:
            return False, f"termo_banido:{term}"
    for fake in FORBIDDEN_FAKE_MARKERS:
        if fake in serialized:
            return False, f"marcador_falso:{fake}"
    return True, "ok"


def _deterministic_narrative(
    study: Dict[str, Any],
    persona_snap: Dict[str, Any],
    market_snap: Dict[str, Any],
    studio_sample: Dict[str, Any],
    business_name: str,
    city: str,
) -> Dict[str, Any]:
    sub = study.get("subniche") or {}
    label = sub.get("label") or "seu mercado"
    reg_body = sub.get("regulatory_body") or "LGPD / CONAR"
    red = [str(x) for x in (sub.get("red_ocean") or []) if x][:3] or [
        "Atendimento personalizado e de qualidade",
        "Equipe especializada com tecnologia de ponta",
        "Agende uma avaliação sem compromisso",
    ]
    quotes = persona_snap.get("voice_quotes") or []
    comps = market_snap.get("local_competitors") or []
    ws = market_snap.get("primary_white_space") or {}
    errc_raw = market_snap.get("errc_base") or {}
    bonuses = (sub.get("bonuses_guarantees") or {}).get("common_bonuses") or []
    guarantees = (sub.get("bonuses_guarantees") or {}).get("ethical_guarantees") or []
    bonus_ex = bonuses[0] if bonuses else "etapa diagnóstica clara antes do orçamento"
    guar_ex = guarantees[0] if guarantees else f"transparência de etapas conforme {reg_body}"

    comp_names = ", ".join(str(c.get("name")) for c in comps[:3] if c.get("name"))
    first_obs = next((c.get("observed_promise") for c in comps if c.get("observed_promise")), "")

    ws_title = ws.get("title") or f"Transparência técnica antes do preço em {label}"
    pos_title = f"Em {label}, quem mostra o critério antes do orçamento sai da guerra de preço"
    pos_summary = (
        f"Na praça de {city}, players como {comp_names or 'os concorrentes locais'} disputam a atenção do mesmo público. "
        + (f'Nos sites observados aparece discurso focado em "{first_obs[:110]}...". ' if first_obs else "")
        + f"A oportunidade central para {business_name} é ocupar a lacuna '{ws_title[:120]}', "
        f"entregando {bonus_ex.lower()} antes de discutir preço."
    )

    def _flat(val: Any, default_txt: str) -> str:
        if isinstance(val, list):
            clean = [str(x).strip() for x in val if x]
            return "; ".join(clean[:2]) or default_txt
        return str(val or "").strip() or default_txt

    errc_action = {
        "eliminar": _flat(errc_raw.get("eliminar"), "; ".join(red[:2])),
        "reduzir": _flat(errc_raw.get("reduzir"), "Conversa de WhatsApp sem filtro prévio que cai direto em pedido de preço"),
        "elevar": _flat(errc_raw.get("elevar"), "Prova documental do método antes do orçamento"),
        "criar": _flat(errc_raw.get("criar"), f"Protocolo diagnóstico próprio de {business_name} com {bonus_ex.lower()}"),
    }

    pains: List[Dict[str, str]] = []
    for idx in range(3):
        q = quotes[idx] if idx < len(quotes) else None
        if q:
            pains.append({
                "rank": str(idx + 1),
                "evidence_code": q["code"],
                "source_platform": q["platform"],
                "pain": f"Tensão real capturada ({q['platform']} · {q['code']})",
                "buyer_inner_monologue": q["quote"],
                "commercial_impact": "Sem resposta prévia a essa dúvida real, o comprador compara apenas preço ou adia a decisão.",
                "antidote": f"Responda essa objeção antes da proposta usando {bonus_ex.lower()}.",
            })
        else:
            pains.append({
                "rank": str(idx + 1),
                "evidence_code": "N/A",
                "source_platform": "amostra_limitada",
                "pain": "Sem evidência adicional nesta coleta pontual",
                "buyer_inner_monologue": "",
                "commercial_impact": "Coleta pontual não trouxe relatos adicionais além dos exibidos acima.",
                "antidote": "Amplie a coleta com a plataforma completa (9 fontes) para capturar mais falas do público.",
            })

    blind_summary = (
        f"Os perfis mapeados em {city} ({comp_names or label}) concentram autoridade em notas do Google e títulos institucionais, "
        f"deixando aberta a lacuna: {ws_title[:130]}."
    )
    competitor_blindspot = {
        "title": "Lacuna real entre demanda e discurso local",
        "summary": blind_summary,
        "strategic_warning": f"Publique esta semana a peça Reels 50/50 da carta '{(studio_sample.get('letter') or {}).get('title', 'Swipe File')}', preenchendo os blocos de identidade com um caso real seu.",
    }

    kw = re.sub(r"[^A-Z]", "", label.upper().split()[0])[:12] or "CRITERIO"
    whatsapp_playbook = {
        "cta_keyword": kw,
        "opening_reply": f"Oi! Vi que você mandou {kw}. Antes de te passar qualquer valor, o que mais pesou para você procurar {label.lower()} agora?",
        "qualifying_question": "Você já chegou a fazer alguma avaliação antes ou está começando a pesquisar do zero?",
        "risk_reversal_offer": f"{bonus_ex}, com {guar_ex}.",
    }
    quick_win = [
        f"Dia 1 · Ajuste a bio e a primeira dobra do site para atacar diretamente: {ws_title[:100]}.",
        f"Dia 2 · Grave o Reels 50/50 abaixo preenchendo os blocos de identidade com sua prova real e convide para mandar {kw}.",
        "Dia 3 · Retome os últimos 10 contatos que pediram preço perguntando o que faltou para decidirem com segurança.",
    ]
    return {
        "positioning_opportunity": {
            "title": pos_title,
            "summary": pos_summary,
            "saturated_promises_to_avoid": red,
        },
        "errc_action_plan": errc_action,
        "top_audience_pains": pains,
        "competitor_blindspot": competitor_blindspot,
        "whatsapp_closing_playbook": whatsapp_playbook,
        "quick_win_72h": quick_win,
        "editor_mode": "deterministic_real_data",
    }


def _try_llm_editor(
    study: Dict[str, Any],
    persona_snap: Dict[str, Any],
    market_snap: Dict[str, Any],
    studio_sample: Dict[str, Any],
    business_name: str,
    city: str,
    valid_codes: set[str],
) -> Optional[Dict[str, Any]]:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key or "PYTEST_CURRENT_TEST" in os.environ:
        return None
    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key, timeout=45.0, max_retries=1)
        sub = study.get("subniche") or {}
        compact_facts = {
            "business_name": business_name,
            "city": city,
            "subniche": sub.get("label"),
            "regulatory_body": sub.get("regulatory_body"),
            "red_ocean_promises": (sub.get("red_ocean") or [])[:3],
            "voice_quotes": persona_snap.get("voice_quotes") or [],
            "lexicon_top": persona_snap.get("lexicon_top") or [],
            "local_competitors": market_snap.get("local_competitors") or [],
            "absa_critical": market_snap.get("absa_critical") or [],
            "primary_white_space": market_snap.get("primary_white_space") or {},
            "studio_letter": (studio_sample.get("letter") or {}).get("title"),
        }
        sys_prompt = (
            "Você é editor executivo sênior brasileiro. Redija síntese em português do Brasil claro, direto e concreto, "
            "baseando-se EXCLUSIVAMENTE no JSON de fatos reais enviado.\n"
            "REGRAS ESTRITAS:\n"
            "1. Cada item de `top_audience_pains` (exatamente 3) DEVE usar um `evidence_code` real de `voice_quotes` e reproduzir "
            "o sentido exato da fala real sem inventar estatísticas, percentuais ou concorrentes.\n"
            "2. Cite apenas concorrentes presentes em `local_competitors`.\n"
            "3. PROIBIDO usar palavras de IA genérica: destravar, alavancar, potencializar, ecossistema, sinergia, holístico, "
            "sem promessas vazias, 9 em cada 10, no cenário atual, mergulhar.\n"
            f"4. Respeite rigorosamente as normas éticas de {sub.get('regulatory_body') or 'LGPD / CONAR'}: em saúde, "
            "odontologia, psicologia ou advocacia, NUNCA sugira reembolso ou garantia de resultado clínico; prefira "
            "transparência de etapas, simulação prévia ou plano de acompanhamento.\n"
            "5. Retorne apenas JSON válido no schema pedido."
        )
        user_prompt = (
            f"Fatos reais coletados:\n{json.dumps(compact_facts, ensure_ascii=False)}\n\n"
            "Retorne JSON com:\n"
            '- "positioning_opportunity": {"title": string, "summary": string (2-3 frases), "saturated_promises_to_avoid": [3 strings]}\n'
            '- "errc_action_plan": {"eliminar": string, "reduzir": string, "elevar": string, "criar": string} (1 linha por quadrante)\n'
            '- "top_audience_pains": 3 objetos {"rank": "1"|"2"|"3", "evidence_code": string, "source_platform": string, "pain": string, "buyer_inner_monologue": string, "commercial_impact": string, "antidote": string}\n'
            '- "competitor_blindspot": {"title": string, "summary": string, "strategic_warning": string}\n'
            '- "whatsapp_closing_playbook": {"cta_keyword": string, "opening_reply": string, "qualifying_question": string, "risk_reversal_offer": string}\n'
            '- "quick_win_72h": [3 strings curtas para Dia 1, Dia 2, Dia 3]'
        )
        resp = client.chat.completions.create(
            model=os.getenv("XRAY_LLM_MODEL", "gpt-4o"),
            temperature=0.35,
            max_tokens=1700,
            response_format={"type": "json_object"},
            messages=[{"role": "system", "content": sys_prompt}, {"role": "user", "content": user_prompt}],
        )
        parsed = json.loads((resp.choices[0].message.content or "").strip())
        ok, reason = validate_editor_output(parsed, valid_codes=valid_codes)
        if not ok:
            logger.warning("Saída da LLM rejeitada pelo validador (%s); usando fallback determinístico.", reason)
            return None
        parsed["editor_mode"] = "llm_audited_on_real_evidence"
        return parsed
    except Exception as exc:
        logger.warning("Editor LLM indisponível (%s); usando montagem determinística.", exc)
        return None


def synthesize_executive_dossier(
    study: Dict[str, Any],
    studio_sample: Dict[str, Any],
    *,
    business_name: str,
    segment: str,
    city: str,
) -> Dict[str, Any]:
    """Compila o Dossiê Executivo enxuto (4 Pilares + Peça 50/50 do Estúdio) com rastreabilidade total."""
    ev_by_code = _build_evidence_lookup(study)
    persona_snap = _extract_persona_snapshot(study, ev_by_code)
    market_snap = _extract_market_snapshot(study)
    valid_codes = {q["code"] for q in persona_snap.get("voice_quotes") or [] if q.get("code") in ev_by_code}

    narrative = _try_llm_editor(
        study, persona_snap, market_snap, studio_sample, business_name, city, valid_codes
    ) or _deterministic_narrative(study, persona_snap, market_snap, studio_sample, business_name, city)

    sub = study.get("subniche") or {}
    stage = int(sub.get("sophistication_stage") or 4)
    blocks = (studio_sample.get("blocks") or []) if studio_sample.get("available") else []
    ready_script = {
        "swipe_reference": (
            f"{(studio_sample.get('letter') or {}).get('title', 'Carta Clássica')} · "
            f"{(studio_sample.get('letter') or {}).get('author', 'Acervo Marco Zero')}"
        ),
        "why_this_structure_works": (studio_sample.get("letter") or {}).get("big_idea")
        or studio_sample.get("human_slots_note", ""),
        "blocks": [
            {
                "stage": str(b.get("tag") or "BLOCO"),
                "role": str(b.get("role") or "swipe_50"),
                "spoken_copy": str(b.get("content") or ""),
                "evidence_code": str(b.get("evidence_code") or ""),
            }
            for b in blocks
        ],
    }

    cited_codes = {
        str(p.get("evidence_code"))
        for p in (narrative.get("top_audience_pains") or [])
        if p.get("evidence_code") in ev_by_code
    }
    for q in persona_snap.get("voice_quotes") or []:
        if q.get("code") in ev_by_code:
            cited_codes.add(q["code"])
    evidence_index = [ev_by_code[c] for c in sorted(cited_codes)]

    return {
        "business_name": business_name,
        "segment": segment,
        "city_or_scope": city,
        "resolved_subniche": sub.get("slug"),
        "resolved_macro": sub.get("macro_slug"),
        "data_quality": study.get("data_quality", "limited"),
        "editor_mode": narrative.get("editor_mode"),
        "source_telemetry": {
            "elapsed_s": study.get("elapsed_s"),
            "memory": study.get("memory") or {},
            "sources": study.get("sources") or [],
            "page_reading": study.get("page_reading") or {},
            "sources_ok": study.get("sources_ok") or [],
        },
        "sector_intelligence": {
            "canonical_subniche": sub.get("name") or sub.get("label") or segment,
            "macro_sector": sub.get("macro") or "Serviços Especializados",
            "sophistication_stage": stage,
            "sophistication_label": SCHWARTZ_STAGE_LABELS.get(stage, SCHWARTZ_STAGE_LABELS[4]),
            "regulatory_body": sub.get("regulatory_body") or "LGPD / CONAR",
            "typical_price_bands": sub.get("price_bands") or ["Ticket consultivo definido por escopo"],
            "porter_diagnosis": sub.get("porter_summary") or "",
        },
        "persona_snapshot": persona_snap,
        "market_snapshot": market_snap,
        "studio_sample": studio_sample,
        "evidence_index": evidence_index,
        "positioning_opportunity": narrative["positioning_opportunity"],
        "errc_action_plan": narrative["errc_action_plan"],
        "top_audience_pains": narrative["top_audience_pains"],
        "competitor_blindspot": narrative["competitor_blindspot"],
        "weekly_commercial_angle": {
            "title": (studio_sample.get("letter") or {}).get("title") or narrative["positioning_opportunity"]["title"],
            "hook": ((studio_sample.get("caption") or {}).get("hook_line") or ""),
            "structure": [f"{b['stage']}: {b['spoken_copy']}" for b in ready_script["blocks"]],
        },
        "ready_to_record_script": ready_script,
        "whatsapp_closing_playbook": narrative["whatsapp_closing_playbook"],
        "quick_win_72h": narrative["quick_win_72h"],
        "sample_transparency": {
            "mode": "real_prisma_xray_v3",
            "note": (
                "Este Raio-X usa o motor real do Marco Zero (Memória Viva + coleta pontual da praça + "
                "Peça 50/50 do Estúdio). Na plataforma completa, liberamos todas as 9 fontes, 150+ evidências, "
                "6 formatos em lote, calendário 60/40, Radar 24h + Internacional e Estudo Delta mensal."
            ),
        },
    }
