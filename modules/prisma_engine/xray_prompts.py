"""MARCO ZERO — Biblioteca de 4 Prompts Especialistas para o Dossiê Raio-X (`xray_prompts.py`).

Cada pilar tem seu próprio prompt especializado (Persona/VoC, Mercado/SEO/Meta Ads, Branding/Oceano Azul,
Estúdio 50/50 & Conversão) alimentado pelos sinais reais do `raw_corpus.json` com códigos `[E0xx]`.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List, Tuple

BANNED_AI_TERMS = (
    "destravar", "alavancar", "potencializar", "ecossistema", "sinergia",
    "holístico", "holistico", "9 em cada 10",
    "o céu é o limite", "métrica de vaidade", "métricas de vaidade",
    "no cenário atual", "no mundo atual", "mergulhar", "atendimento humanizado",
    "solução completa", "diferencial competitivo", "mapear suas dores",
    "excelência", "excelencia", "tecnologia de ponta",
    "garantia de satisfação", "garantia de resultados", "método validado",
    "brilhar nas festas", "sorriso dos sonhos",
    "vácuo econômico", "sangramento comercial", "severidade de atrito",
    "antropologia da decisão", "léxico tribal",
)

BROKEN_TEMPLATE_MARKERS = (
    "[nome do guia]", "[categorias]", "[tipos de fonte]",
    "[checklist ou roteiro]", "[etapa 1]", "informações financeiras",
    "comparar condições equivalentes", "comparar o custo total das opções",
)

MARCO_ZERO_VOICE_RULES = (
    "CONSTITUIÇÃO EDITORIAL VRTICE · MARCO ZERO (OBRIGATÓRIA):\n"
    "1. Escreva em português claro, humano e direto — como um estrategista experiente conversando cara a cara "
    "com o dono da empresa, sem pompa acadêmica e sem tom robótico de inteligência artificial.\n"
    "2. CLAREZA COGNITIVA (REGRAS DE LEITURA):\n"
    "   - Parágrafos curtos (máximo 2 a 3 frases curtas por bloco) e vocabulário simples e preciso.\n"
    "   - PROIBIDO jargões técnicos/acadêmicos ou clichês de IA: destravar, alavancar, potencializar, ecossistema, "
    "sinergia, holístico, atendimento humanizado, solução completa, diferencial competitivo, mapear suas dores, "
    "métricas de vaidade, excelência, tecnologia de ponta, método validado, promessas vazias, garantia de satisfação, "
    "sorriso dos sonhos, no cenário atual, no mundo atual, mergulhar, '9 em cada 10', vácuo econômico, "
    "sangramento comercial, severidade de atrito, antropologia da decisão, léxico tribal.\n"
    "3. PROFUNDIDADE SEM PROLIXIDADE: Em vez de palavras difíceis, traga raciocínio concreto: o que o cliente pensa "
    "em silêncio, por que ele foge de orçamentos frios e qual movimento prático muda a decisão dele.\n"
    "4. ZERO estatísticas inventadas: use apenas os números reais do JSON recebido (seguidores, engajamento, notas, reviews).\n"
    "5. RASTREABILIDADE REAL: cite apenas códigos `[E0xx]` existentes no JSON de fatos recebido. Nunca invente código.\n"
    "6. Retorne APENAS JSON válido seguindo exatamente o schema solicitado."
)


def _sample_voc_evidence(raw_corpus: Dict[str, Any], limit: int = 75) -> List[Dict[str, str]]:
    evs = raw_corpus.get("evidence") or []
    quotas = {"reclame_aqui": 20, "youtube": 20, "reddit": 8, "amazon": 8, "x": 5, "google_autocomplete": 14}
    picked: List[Dict[str, str]] = []
    seen_codes: set[str] = set()
    by_plat: Dict[str, int] = {}

    for e in evs:
        plat = str(e.get("platform") or "")
        code = str(e.get("code") or "")
        txt = str(e.get("excerpt") or "").strip()
        if not code or not txt or txt.startswith("Estabelecimento '"):
            continue
        cap = quotas.get(plat, 0)
        if cap <= 0 or by_plat.get(plat, 0) >= cap:
            continue
        by_plat[plat] = by_plat.get(plat, 0) + 1
        seen_codes.add(code)
        picked.append({"code": code, "platform": plat, "type": str(e.get("type") or ""), "excerpt": txt[:340]})
        if len(picked) >= limit:
            break

    if len(picked) < limit:
        for e in evs:
            code = str(e.get("code") or "")
            txt = str(e.get("excerpt") or "").strip()
            if code in seen_codes or not txt or txt.startswith("Estabelecimento '"):
                continue
            seen_codes.add(code)
            picked.append({"code": code, "platform": str(e.get("platform") or ""), "type": str(e.get("type") or ""), "excerpt": txt[:340]})
            if len(picked) >= limit:
                break
    return picked


def _compact_instagram(raw_corpus: Dict[str, Any]) -> Dict[str, Any]:
    ig = raw_corpus.get("client_instagram") or {}
    if not ig.get("captured"):
        return {"captured": False, "reason": ig.get("reason") or "não informado"}
    return {
        "captured": True,
        "username": ig.get("username"),
        "full_name": ig.get("full_name"),
        "biography": ig.get("biography"),
        "followers_count": ig.get("followers_count"),
        "posts_count": ig.get("posts_count"),
        "avg_likes": ig.get("avg_likes"),
        "avg_comments": ig.get("avg_comments"),
        "engagement_rate_pct": ig.get("engagement_rate_pct"),
        "post_types_breakdown": ig.get("post_types_breakdown"),
        "recent_captions": [
            {"type": p.get("type"), "likes": p.get("likes_count"), "comments": p.get("comments_count"), "caption": (p.get("caption") or "")[:220]}
            for p in (ig.get("recent_posts") or [])[:5]
        ],
    }


def _sample_seo_and_ads(raw_corpus: Dict[str, Any]) -> Dict[str, Any]:
    seo = raw_corpus.get("seo_dossier") or {}
    ads = raw_corpus.get("meta_ads") or {}
    return {
        "local_competitors": [
            {
                "name": c.get("name"),
                "rating": c.get("rating"),
                "reviews": c.get("reviews"),
                "category": c.get("category"),
                "website": c.get("website"),
                "observed_promise": (c.get("observed_promise") or "")[:220],
            }
            for c in (raw_corpus.get("local_competitors") or [])[:8]
        ],
        "seo": {
            "top_domains": (seo.get("top_domains") or [])[:8],
            "top_pages": [
                {
                    "domain": p.get("domain"),
                    "position": p.get("position"),
                    "h1": p.get("h1") or p.get("serp_title"),
                    "h2s": (p.get("h2s") or [])[:4],
                    "has_whatsapp_hint": p.get("has_whatsapp_hint"),
                    "copy_excerpt": (p.get("copy_excerpt") or "")[:260],
                }
                for p in (seo.get("top_pages_analyzed") or [])[:8]
            ],
            "google_ads_observed": (seo.get("google_ads_observed") or [])[:6],
            "people_also_ask": (seo.get("people_also_ask") or [])[:8],
        },
        "meta_ads": {
            "captured": bool(ads.get("captured")),
            "total_ads": int(ads.get("total_ads") or 0),
            "top_advertisers": (ads.get("top_advertisers") or [])[:8],
            "sample_ads": [
                {
                    "page_name": a.get("page_name"),
                    "media_type": a.get("media_type"),
                    "hook": a.get("hook"),
                    "ad_copy": (a.get("ad_copy") or "")[:260],
                    "cta_text": a.get("cta_text"),
                }
                for a in (ads.get("ads") or [])[:12]
            ],
        },
    }


def build_pillar1_persona_prompt(raw_corpus: Dict[str, Any], business_name: str, city: str) -> Tuple[str, str]:
    sub = raw_corpus.get("subniche") or {}
    persona_ml = raw_corpus.get("persona_ml") or {}
    reg = sub.get("regulatory_body") or "LGPD / CONAR"
    facts = {
        "business_name": business_name,
        "city": city,
        "subniche": sub.get("name") or sub.get("label"),
        "regulatory_body": reg,
        "total_evidence_corpus": len(raw_corpus.get("evidence") or []),
        "client_instagram": _compact_instagram(raw_corpus),
        "lexicon_monroe_top15": [x.get("term") for x in (persona_ml.get("lexicon") or [])[:15] if isinstance(x, dict)],
        "emotions_triad": (persona_ml.get("emotions") or {}).get("dominant_triad") or [],
        "voc_evidence": _sample_voc_evidence(raw_corpus, limit=75),
    }
    sys_p = (
        f"{MARCO_ZERO_VOICE_RULES}\n"
        f"Você é Antropólogo de Consumo & Estrategista de Persona. Respeite rigorosamente {reg} "
        "(em saúde/odontologia/direito jamais sugira reembolso ou resultado clínico garantido)."
    )
    usr_p = (
        f"Analise os sinais reais de {business_name} ({city}) e do público abaixo:\n"
        f"{json.dumps(facts, ensure_ascii=False)}\n\n"
        "Gere JSON com exatamente estas chaves:\n"
        '- "client_profile_audit": {"headline": string incisiva sem clichê, "bio_diagnosis": string citando literalmente o texto atual da bio e o que falta em termos de critério/mecanismo, "engagement_reading": string analisando exatamente seguidores vs posts vs curtidas/comentários médios e taxa %, "content_pattern": string analisando os formatos e legendas reais de `recent_captions`, "immediate_fix": string cirúrgica para aplicar na bio e próximos 3 posts}\n'
        '- "buyer_anthropology": {"decision_profile": string (2-3 frases concretas), "hidden_desire": string, "dominant_emotions": [3 strings], "tribal_lexicon_insight": string explicando o que os termos reais de `lexicon_monroe_top15` revelam sobre o medo/critério de compra}\n'
        '- "deep_objections": exatamente 3 objetos {"rank": "1"|"2"|"3", "title": string, "evidence_codes": [1-3 códigos E0xx reais], "verbatim_anchor": string (trecho fiel de uma evidência), "psychological_root": string (2 frases), "commercial_bleed": string (efeito real no faturamento/WhatsApp), "communication_antidote": string (compatível com ' + reg + ')}\n'
        '- "decision_triggers": 3 objetos {"trigger": string, "evidence_code": string, "how_to_activate": string}'
    )
    return sys_p, usr_p


def build_pillar2_market_prompt(raw_corpus: Dict[str, Any], business_name: str, city: str) -> Tuple[str, str]:
    sub = raw_corpus.get("subniche") or {}
    market_ml = raw_corpus.get("market_intel") or {}
    facts = {
        "business_name": business_name,
        "city": city,
        "subniche": sub.get("name") or sub.get("label"),
        "sophistication_stage": sub.get("sophistication_stage"),
        "porter_summary": sub.get("porter_summary"),
        "absa_matrix": market_ml.get("absa") or {},
        **_sample_seo_and_ads(raw_corpus),
    }
    sys_p = f"{MARCO_ZERO_VOICE_RULES}\nVocê é Analista Competitivo, Estrategista de SEO e Media Buyer Sênior."
    usr_p = (
        f"Disseque o mercado real de {business_name} em {city} usando os concorrentes locais, páginas do Google e anúncios da Meta:\n"
        f"{json.dumps(facts, ensure_ascii=False)}\n\n"
        "Gere JSON com exatamente estas chaves:\n"
        '- "market_reality_thesis": string (4 frases densas cruzando Google Maps, Google SEO e Meta Ads: por que os concorrentes locais disputam o mesmo discurso e onde está o vácuo econômico)\n'
        '- "local_competition_map": lista de 4 a 6 objetos {"name": string (concorrente real da lista ou a própria marca), "authority_score": number 1..10, "differentiation_score": number 1..10, "observed_angle": string, "vulnerability": string}\n'
        '- "seo_and_search_intelligence": {"who_owns_google": string (cite explicitamente os domínios reais de `seo.top_domains` e o padrão de H1/H2s de `seo.top_pages`), "dominant_content_format": string, "missing_opportunity_in_serp": string, "top_keywords_to_attack": [4 keywords específicas de busca local/comercial]}\n'
        '- "meta_ads_teardown": {"dominant_hooks": [3 hooks literais reais de `meta_ads.sample_ads`], "format_trend": string, "saturation_trap": string, "counter_angle": string}\n'
        '- "competitor_blindspot": {"title": string, "summary": string (2-3 frases), "strategic_warning": string (movimento tático concreto para esta semana)}'
    )
    return sys_p, usr_p


def build_pillar3_branding_prompt(raw_corpus: Dict[str, Any], business_name: str, city: str) -> Tuple[str, str]:
    sub = raw_corpus.get("subniche") or {}
    market_ml = raw_corpus.get("market_intel") or {}
    facts = {
        "business_name": business_name,
        "city": city,
        "subniche": sub.get("name") or sub.get("label"),
        "regulatory_body": sub.get("regulatory_body") or "LGPD / CONAR",
        "price_bands": sub.get("price_bands") or [],
        "red_ocean_promises": sub.get("red_ocean") or [],
        "white_spaces": (market_ml.get("white_spaces") or [])[:3],
        "client_instagram": _compact_instagram(raw_corpus),
        "voc_sample": _sample_voc_evidence(raw_corpus, limit=30),
    }
    sys_p = (
        f"{MARCO_ZERO_VOICE_RULES}\n"
        f"Você é Estrategista de Posicionamento & Brand Architect (Kim & Mauborgne / April Dunford). Respeite {facts['regulatory_body']}."
    )
    usr_p = (
        f"Construa a arquitetura de Branding e Oceano Azul exclusiva para {business_name} ({city}):\n"
        f"{json.dumps(facts, ensure_ascii=False)}\n\n"
        "Gere JSON com exatamente estas chaves:\n"
        '- "positioning_opportunity": {"title": string (até 12 palavras), "executive_argument": string (4 frases densas explicando a tese econômica e de posicionamento sem clichê), "category_pov": string, "common_enemy": string, "saturated_promises_to_avoid": [3-4 strings literais]}\n'
        '- "proprietary_mechanism": {"name": string (nome técnico/editorial concreto, NUNCA use "Método X de Confiança" genérico), "tagline": string, "how_it_works_3_steps": [3 etapas técnicas concretas]}\n'
        '- "errc_action_plan": {"eliminar": string, "reduzir": string, "elevar": string, "criar": string}\n'
        '- "offer_and_risk_reversal": {"entry_ritual": string, "ethical_guarantee": string (em saúde/odonto/direito use previsibilidade documental ou simulação física — NUNCA "garantia de satisfação"), "price_anchor_argument": string}\n'
        '- "category_entry_points": 3 objetos com momentos reais de busca e dor específica do subnicho (NUNCA use clichês como férias ou festas de fim de ano): {"moment": string, "buyer_thought": string, "angle_to_publish": string}'
    )
    return sys_p, usr_p


def build_pillar4_studio_prompt(
    raw_corpus: Dict[str, Any],
    studio_sample: Dict[str, Any],
    pillar1: Dict[str, Any],
    pillar3: Dict[str, Any],
    business_name: str,
    city: str,
    pillar2: Dict[str, Any] | None = None,
) -> Tuple[str, str]:
    sub = raw_corpus.get("subniche") or {}
    reg = sub.get("regulatory_body") or "LGPD / CONAR"
    letter = studio_sample.get("letter") or {}
    raw_swipe_scenes = studio_sample.get("raw_swipe_scenes") or [
        {"scene_number": 1, "timing": "00:00–00:04", "title": "Gancho (Interrupção)", "structure_blueprint": "Abertura direta atacando problema verificável da categoria."},
        {"scene_number": 2, "timing": "00:04–00:15", "title": "Contextualização + Problema", "structure_blueprint": "Pergunta que expõe o risco oculto na escolha atual."},
        {"scene_number": 3, "timing": "00:15–00:30", "title": "Amplificação + Quebra de Crença + Big Idea", "structure_blueprint": "Contraste entre promessa comum de mercado e critério real de decisão."},
        {"scene_number": 4, "timing": "00:30–00:46", "title": "Mecanismo + Prova + Oferta", "structure_blueprint": "Apresentar o método próprio em 3 etapas com espaço para prova humana real."},
        {"scene_number": 5, "timing": "00:46–00:58", "title": "CTA", "structure_blueprint": "Chamada direta ligada à palavra-chave do WhatsApp."},
    ]
    facts = {
        "business_name": business_name,
        "city": city,
        "subniche": sub.get("name") or sub.get("label"),
        "regulatory_body": reg,
        "client_instagram": _compact_instagram(raw_corpus),
        "persona_and_objections_p1": {
            "buyer_anthropology": pillar1.get("buyer_anthropology") or {},
            "client_profile_audit": pillar1.get("client_profile_audit") or {},
            "deep_objections": pillar1.get("deep_objections") or [],
        },
        "market_and_blindspot_p2": {
            "market_reality_thesis": (pillar2 or {}).get("market_reality_thesis") or "",
            "local_competition_map": (pillar2 or {}).get("local_competition_map") or [],
            "seo_and_search_intelligence": (pillar2 or {}).get("seo_and_search_intelligence") or {},
            "meta_ads_teardown": (pillar2 or {}).get("meta_ads_teardown") or {},
            "competitor_blindspot": (pillar2 or {}).get("competitor_blindspot") or {},
        },
        "branding_and_blue_ocean_p3": {
            "positioning_opportunity": pillar3.get("positioning_opportunity") or {},
            "proprietary_mechanism": pillar3.get("proprietary_mechanism") or {},
            "errc_action_plan": pillar3.get("errc_action_plan") or {},
            "offer_and_risk_reversal": pillar3.get("offer_and_risk_reversal") or {},
        },
        "swipe_file_source": {
            "title": letter.get("title") or "Carta Clássica de Resposta Direta",
            "author": letter.get("author") or "Acervo Swipe File VRTICE",
            "framework": letter.get("framework") or "Inimigo Comum + Mecanismo + Prova",
            "big_idea": letter.get("big_idea") or "",
            "raw_swipe_scenes": raw_swipe_scenes,
        },
    }
    sys_p = (
        f"{MARCO_ZERO_VOICE_RULES}\n"
        "Você é Copywriter Chefe e Diretor do Estúdio 50/50 da VRTICE / Marco Zero.\n"
        "MISSÃO PRINCIPAL: Demonstrar na prática como o motor extrai uma estrutura de Reels clássica do nosso "
        "Swipe File (`swipe_file_source.raw_swipe_scenes`) e a funde com o estudo completo do cliente (`client_instagram`, "
        "`persona_and_objections_p1`, `market_and_blindspot_p2`, `branding_and_blue_ocean_p3`) para gerar um roteiro ÚNICO, "
        f"ESPECÍFICO E IMPOSSÍVEL DE SERVIR PARA OUTRO NEGÓCIO que não seja {business_name} ({facts['subniche']} em {city}).\n"
        "REGRAS INVIOLÁVEIS DO ROTEIRO:\n"
        "1. SIGA EXATAMENTE o número de cenas, os `timing` e a função persuasiva de cada cena em `swipe_file_source.raw_swipe_scenes`.\n"
        "2. PROIBIDO texto raso ou genérico ('Você já ficou insatisfeito?', 'Quer saber mais?'). Cada cena `swipe_50` deve ter "
        "fala rica, natural e específica (2 frases densas e faláveis), citando o contexto real de Curitiba/praça, objeções reais `[E0xx]`, "
        "o contraste contra anúncios/concorrentes da cidade e o nome + passos do Mecanismo Proprietário de `pillar3`.\n"
        "3. NUNCA copie placeholders quebrados do template antigo (como [NOME DO GUIA], [CATEGORIAS], [ETAPA 1] ou frases financeiras).\n"
        "4. Na cena de Prova/Mecanismo (cena 4 ou correspondente a `identity_50`), escreva a explicação do mecanismo próprio da marca "
        "e inclua `[SUA PROVA REAL: descreva exatamente qual caso real, exame/antes-e-depois ou bastidor de "
        f"{business_name} o profissional deve mostrar na câmera neste trecho]`.\n"
        "5. Na legenda (`caption_blueprint.body`), escreva em 3 parágrafos curtos preservando `[SEU TOQUE AUTORAL: ...]`.\n"
        f"6. Respeite {reg}: em saúde/odontologia/direito NUNCA diga 'garantimos' ou 'asseguramos resultado'; use planejamento/previsibilidade visual. "
        "`cta_keyword` deve ser uma palavra curta de intenção (ex.: `CRITERIO`, `PROTOCOLO`, `AVALIACAO`)."
    )
    usr_p = (
        f"Usando a estrutura de Reels do Swipe File e o dossiê estratégico completo de {business_name} ({city}) abaixo, "
        "gere o roteiro final único, legenda, playbook de WhatsApp e plano de 72 horas:\n"
        f"{json.dumps(facts, ensure_ascii=False)}\n\n"
        "Gere JSON com exatamente estas chaves:\n"
        '- "studio_editorial_rationale": string (2 frases diretas mostrando por que a carta selecionada do Swipe File encaixa com a objeção central deste cliente)\n'
        '- "reels_50_50_blocks": lista com uma entrada para cada cena de `swipe_file_source.raw_swipe_scenes` '
        '({"stage": "timing · Título", "swipe_structure_origin": "Carta/Cena · função persuasiva original", '
        '"role": "swipe_50"|"identity_50", "spoken_copy": string pronta para ler na câmera com 2 frases específicas para a marca, "evidence_code": string})\n'
        '- "caption_blueprint": {"hook_line": string (até 12 palavras), "body": string em 3 parágrafos curtos contendo [SEU TOQUE AUTORAL: ...], "cta_line": string direta com `cta_keyword`}\n'
        '- "whatsapp_closing_playbook": {"cta_keyword": string, "opening_reply": string natural e humana, "qualifying_question": string, "objection_handling_script": string, "risk_reversal_offer": string}\n'
        '- "quick_win_72h": [3 strings práticas para Dia 1, Dia 2 e Dia 3 citando bio/destaques do Instagram real]'
    )
    return sys_p, usr_p
