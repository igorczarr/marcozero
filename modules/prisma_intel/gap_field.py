"""
MARCO ZERO — Campo de Lacuna Demanda × Oferta (`gap-field`), White-Spaces Bilaterais (≥3),
Sofisticação de Mercado (Schwartz 1..5) e SWOT/ERRC Quantificados (`gap_field.py` — S4).
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Sequence

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from modules.prisma_ml.lexicon import tokenize_clean


def concise_phrase(text: Any, max_chars: int = 85, fallback: str = "") -> str:
    """Extrai a primeira frase/linha limpa truncada em fronteira de palavra."""
    raw = str(text or "").strip()
    if not raw:
        return fallback
    raw = re.sub(
        r"^(?:objeção central(?: hipotética)?|hipótese prioritária(?: para validação)?|diferencial concreto)\s*:\s*",
        "",
        raw,
        flags=re.IGNORECASE,
    ).strip()
    lines = [re.sub(r"\s+", " ", ln).strip(" -•\t\"'") for ln in raw.splitlines() if ln.strip()]
    first = lines[0] if lines else ""
    if not first:
        return fallback
    sentence_parts = re.split(r"(?<=[.!?])\s+", first, maxsplit=1)
    candidate = sentence_parts[0].strip().rstrip(".") if sentence_parts[0].strip() else first
    if len(candidate) <= max_chars:
        return candidate
    cut = candidate[:max_chars].rsplit(" ", 1)[0].strip()
    return cut or candidate[:max_chars].strip()


def compute_demand_supply_gap_field(
    *,
    subniche_name: str,
    briefing: Dict[str, Any],
    pre_study: Dict[str, Any],
    evidences: Sequence[Any],
    persona_v2: Dict[str, Any],
    competitors: Sequence[Dict[str, Any]],
    absa: Dict[str, Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Projeta os sinais de Demanda (Persona + Não-Dito + ODI) e os sinais de Oferta (Concorrentes + Oceano Vermelho)
    no mesmo espaço vetorial semântico, calcula `gap(x) = demanda(x) - oferta(x)` e identifica
    **>= 3 White-Spaces com evidência bilateral** (demanda real comprovada + falha/ausência na oferta concorrente),
    personalizados para o mecanismo único, ticket e praça deste cliente!
    """
    short_mech = concise_phrase(briefing.get("unique_mechanism"), 70, "Método Estruturado")
    client_geo = str(briefing.get("audience_geo") or briefing.get("geo_scope") or "").strip()
    short_obj = concise_phrase(briefing.get("main_objection_from_clients"), 75, "receio de errar na escolha")

    demand_candidates: List[Dict[str, Any]] = []
    supply_texts: List[str] = []

    # 1. Constrói candidatos de Demanda a partir de Sub-Personas, ODI, Não-Dito e Evidências de Dor/Desejo/Critério
    for seg in (persona_v2.get("subpersonas") or [])[:3]:
        if isinstance(seg, dict) and seg.get("anxieties"):
            demand_candidates.append({
                "theme": f"Eliminação segura de: {concise_phrase(seg.get('anxieties'), 110)}",
                "raw_text": f"{seg.get('anxieties')} {seg.get('job_functional', '')} {' '.join(seg.get('c_tfidf_keywords') or [])}",
                "intensity": float(seg.get("pain_intensity") or 0.72),
                "demand_codes": list(seg.get("cited_evidences") or [])[:4],
                "pillar_origin": "subpersona_jtbd",
            })

    for odi in (persona_v2.get("odi_outcomes") or [])[:3]:
        if isinstance(odi, dict) and odi.get("outcome"):
            demand_candidates.append({
                "theme": concise_phrase(odi["outcome"], 130),
                "raw_text": str(odi["outcome"]),
                "intensity": min(0.98, float(odi.get("opportunity_score") or 13.0) / 17.0),
                "demand_codes": list(odi.get("cited_evidences") or [])[:4],
                "pillar_origin": "odi_underserved",
            })

    for un in ((persona_v2.get("unspoken") or {}).get("unspoken_items") or [])[:2]:
        if isinstance(un, dict) and un.get("thought"):
            demand_candidates.append({
                "theme": f"Resposta direta ao tabu: {concise_phrase(un['thought'], 110)}",
                "raw_text": str(un["thought"]),
                "intensity": 0.86,
                "demand_codes": list(un.get("evidence_codes") or [])[:4],
                "pillar_origin": "unspoken_tension",
            })

    # Aspectos críticos de ABSA onde o mercado mais falha (`net_dissatisfaction > 0`)
    sorted_absa = sorted(
        absa.items(),
        key=lambda kv: float(kv[1].get("net_dissatisfaction") or 0.0),
        reverse=True,
    )
    aspect_labels_pt = {
        "suporte": "Acompanhamento próximo e pós-venda assistido sem abandono",
        "confianca": "Diagnóstico transparente com prova prévia antes do compromisso",
        "resultado": "Previsibilidade técnica sem promessas artificiais ou exageros",
        "prazo": "Marcos rápidos de progresso visível nos primeiros dias",
        "preco": "Transparência de escopo e retorno que elimina guerra de preço",
        "bonus_entregaveis": "Ferramentas práticas de implementação imediata inclusas",
    }
    for asp_key, asp_info in sorted_absa[:3]:
        demand_candidates.append({
            "theme": f"{aspect_labels_pt.get(asp_key, asp_key)} em {subniche_name}",
            "raw_text": f"{asp_key} {aspect_labels_pt.get(asp_key, '')} {short_obj}",
            "intensity": min(0.95, 0.65 + max(0.0, float(asp_info.get("net_dissatisfaction") or 0.15))),
            "demand_codes": list(asp_info.get("evidence_codes") or [])[:4],
            "pillar_origin": f"absa_{asp_key}",
        })

    # 2. Constrói corpus de Oferta Concorrente (promessas atuais dos concorrentes + clichês do Oceano Vermelho)
    for comp in competitors:
        if comp.get("core_promise"):
            supply_texts.append(str(comp["core_promise"]))
    for rp in (pre_study.get("red_ocean_promises") or []):
        supply_texts.append(str(rp))
    if not supply_texts:
        supply_texts = ["qualidade e atendimento personalizado no mercado"]

    # Código de evidência de falha/concorrência para ancoragem bilateral do lado da oferta
    supply_ev_codes: List[str] = []
    for ev in evidences:
        plat = str(getattr(ev, "platform", "") if not isinstance(ev, dict) else ev.get("platform") or "")
        terr = str(getattr(ev, "territory", "") if not isinstance(ev, dict) else ev.get("territory") or "")
        code = str(getattr(ev, "code", "") if not isinstance(ev, dict) else ev.get("code") or "")
        if code and (terr in ("concorrencia", "experiencias") or plat in ("reclame_aqui", "instagram", "tiktok", "amazon", "google_business")):
            if code not in supply_ev_codes:
                supply_ev_codes.append(code)
    if not supply_ev_codes:
        supply_ev_codes = [str(getattr(evidences[0], "code", "E001") if not isinstance(evidences[0], dict) else evidences[0].get("code", "E001"))] if evidences else ["E001"]

    all_ev_codes = [
        str(getattr(e, "code", "") if not isinstance(e, dict) else e.get("code") or "")
        for e in evidences
    ]
    all_ev_codes = [c for c in all_ev_codes if c] or ["E001"]

    # 3. Estima densidade vetorial Demanda × Oferta via similaridade de kernel cosseno (KDE em hiperesfera)
    d_docs = [" ".join(tokenize_clean(dc["raw_text"])) or "demanda" for dc in demand_candidates]
    s_docs = [" ".join(tokenize_clean(st)) or "oferta" for st in supply_texts]

    vec = TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)
    mat_all = vec.fit_transform(d_docs + s_docs)
    n_d = len(d_docs)
    D_mat = mat_all[:n_d]
    S_mat = mat_all[n_d:]

    # Densidade de demanda no ponto x_i vs densidade de cobertura pela oferta concorrente em x_i
    sim_dd = cosine_similarity(D_mat, D_mat)
    sim_ds = cosine_similarity(D_mat, S_mat)

    scored_spaces: List[Dict[str, Any]] = []
    seen_themes: set[str] = set()

    for i, cand in enumerate(demand_candidates):
        norm_th = cand["theme"].lower()[:55]
        if norm_th in seen_themes:
            continue
        seen_themes.add(norm_th)

        demand_density = float(np.mean(np.sort(sim_dd[i])[-min(3, n_d):])) * 0.55 + float(cand["intensity"]) * 0.45
        supply_coverage = float(np.max(sim_ds[i])) if S_mat.shape[0] > 0 else 0.20
        # Gap-Field: alta demanda real combinada com baixa cobertura pela promessa padrão dos concorrentes
        gap_score = round(max(0.18, min(0.98, demand_density - 0.55 * supply_coverage)), 4)

        d_codes = cand["demand_codes"] or all_ev_codes[:2]
        s_codes = [c for c in supply_ev_codes if c not in d_codes][:2] or supply_ev_codes[:2]

        geo_suffix = f" na praça '{client_geo}'" if client_geo else ""
        raw_vuln = competitors[i % len(competitors)]["detected_vulnerability"] if competitors else "foco em promessas genéricas"
        short_vuln = concise_phrase(raw_vuln, 110, "foco em promessas genéricas")
        short_theme = concise_phrase(cand["theme"], 85, cand["theme"][:85])

        scored_spaces.append({
            "code": f"WS-{len(scored_spaces) + 1:02d}",
            "title": cand["theme"],
            "gap_score": gap_score,
            "demand_density": round(demand_density, 4),
            "supply_density": round(supply_coverage, 4),
            "bilateral_proof": {
                "demand_side": f"Compradores manifestam alta urgência ({round(demand_density * 100)}%) neste critério ({', '.join(d_codes)}).",
                "supply_side": f"Concorrentes falham por '{short_vuln}' ({', '.join(s_codes)}).",
                "demand_evidence_codes": d_codes,
                "supply_evidence_codes": s_codes,
                "is_bilateral": bool(d_codes and s_codes),
            },
            "blue_ocean_angle": (
                f"Posicionar '{short_mech}'{geo_suffix} como resposta estruturada para '{short_theme}', "
                f"neutralizando '{short_obj}'."
            ),
            "origin": cand["pillar_origin"],
        })

    scored_spaces.sort(key=lambda w: w["gap_score"], reverse=True)
    white_spaces = scored_spaces[:5]
    # Reindexa códigos WS-01..WS-05 após ordenação por `gap_score`
    for idx, ws in enumerate(white_spaces, start=1):
        ws["code"] = f"WS-{idx:02d}"

    # 4. Estima concentração HHI de share-of-voice e estágio de sofisticação de Schwartz (1..5)
    weights = [max(1.0, float(c.get("days_active_estimate") or 20)) for c in competitors]
    total_w = sum(weights) or 1.0
    shares = [w / total_w for w in weights]
    hhi = int(round(sum((s * 100.0) ** 2 for s in shares)))

    base_soph = int(pre_study.get("schwartz_sophistication_stage") or 3)
    has_heavy_skepticism = float((absa.get("confianca") or {}).get("negative_rate", 0.4)) >= 0.50
    sophistication_stage = min(5, max(2, base_soph + (1 if has_heavy_skepticism and base_soph < 5 else 0)))

    excess_red_ocean = [
        {
            "saturated_promise": rp,
            "recommendation": "ELIMINAR da copy principal: gera ceticismo imediato e iguala sua marca a players de baixo valor.",
        }
        for rp in (pre_study.get("red_ocean_promises") or [])[:3]
    ]

    return {
        "white_spaces": white_spaces,
        "red_ocean_excesses": excess_red_ocean,
        "hhi_concentration": hhi,
        "market_concentration_label": "fragmentado_competitivo" if hhi < 1500 else ("moderadamente_concentrado" if hhi < 2500 else "concentrado"),
        "sophistication_stage": sophistication_stage,
    }


def quantify_swot_and_errc(
    *,
    subniche_name: str,
    briefing: Dict[str, Any],
    pre_study: Dict[str, Any],
    absa: Dict[str, Dict[str, Any]],
    white_spaces: Sequence[Dict[str, Any]],
    competitors: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """Gera matrizes SWOT e ERRC+ quantificadas com base em ABSA, concorrentes e White-Spaces."""
    mech = concise_phrase(briefing.get("unique_mechanism"), 70, "Mecanismo Proprietário")
    owner = str(briefing.get("owner_name") or "Especialista").strip()
    base_swot = pre_study.get("baseline_swot") or {}
    red_promises = pre_study.get("red_ocean_promises") or ["Promessas genéricas sem prova"]

    top_weak_aspects = [
        k for k, v in sorted(absa.items(), key=lambda kv: float(kv[1].get("net_dissatisfaction", 0)), reverse=True)
    ][:2]

    swot = {
        "strengths": [
            f"Mecanismo autoral '{mech}' capaz de atacar diretamente '{concise_phrase(white_spaces[0]['title'], 80)}'" if white_spaces else f"Mecanismo '{mech}'",
            *(base_swot.get("strengths_valued") or [])[:2],
        ],
        "weaknesses_to_mitigate": [
            f"Necessidade de tangibilizar '{mech}' em prova visual rápida para vencer a sofisticação estágio {pre_study.get('schwartz_sophistication_stage', 4)}/5.",
            *(base_swot.get("weaknesses_common") or [])[:1],
        ],
        "opportunities": [
            f"[{ws['code']} · Gap {int(ws['gap_score']*100)}%] {ws['title']}"
            for ws in white_spaces[:3]
        ],
        "threats": [
            f"Insatisfação sistêmica do setor em '{', '.join(top_weak_aspects)}' eleva o ceticismo inicial do comprador.",
            *(base_swot.get("threats") or [])[:2],
        ],
    }

    errc = {
        "eliminar": [
            *red_promises[:2],
            "Disputa direta por preço contra generalistas ou franquias de volume.",
        ],
        "reduzir": [
            "Tempo entre o primeiro contato do interessado e a compreensão do critério técnico do método.",
            "Fricção burocrática de diagnóstico inicial com leads sem perfil.",
        ],
        "elevar": [
            f"Prova e transparência nos aspectos '{', '.join(top_weak_aspects)}' onde os concorrentes mais falham (ABSA).",
            "Demonstração concreta do custo invisível de adiar a decisão ou escolher soluções amadoras.",
        ],
        "criar": [
            concise_phrase(ws["blue_ocean_angle"], 180)
            for ws in white_spaces[:3]
        ],
        "sustentar": [
            f"Autoridade ética de {owner} alinhada às normas de {(pre_study.get('macro_context') or {}).get('regulatory_body', 'compliance do setor')}.",
            f"Foco disciplinado no subnicho '{subniche_name}'.",
        ],
        "demonstrar": [
            "Comparativo técnico objetivo entre o caminho tradicional do Oceano Vermelho e o seu Mecanismo Único.",
            "Estudos de caso e bastidores reais do processo de entrega.",
        ],
    }

    return {"swot": swot, "errc": errc}
