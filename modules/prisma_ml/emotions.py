"""
MARCO ZERO — Taxonomia Emocional Granular, Arco Narrativo JTBD Switch e Mineração do Não-Dito (`emotions.py`).

Entrega científica S3 (Proposta PRISMA v3 §3.1.2–3.1.4):
1. Taxonomia emocional de 10 emoções granulares (Plutchik / GoEmotions adaptada PT-BR/ES/EN)
   com escala contínua de intensidade `[0.0, 1.0]` modulada por intensificadores sintáticos e engajamento.
2. Reconstrução de Arco Narrativo JTBD Switch (*situação -> gatilho -> luta -> tentativa fracassada ->
   ponto de virada -> resultado desejado*) diretamente de relatos longos sem entrevistar ninguém.
3. Mineração de Pensamentos Não-Ditos:
   - Divergência estatística Busca Anônima (`google_autocomplete`) × Rede Social Pública (`youtube`, `reddit`, `instagram`, `x`, `tiktok`).
   - Marcadores linguísticos de vergonha, eufemismo e hedging ("sei que parece bobo", "vergonha de falar", "ninguém admite").
   - Contradições comportamentais ("diz priorizar X, mas reclama/compra por Y").
"""
from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .lexicon import tokenize_clean

# 10 emoções granulares ancoradas em Plutchik & GoEmotions (PT/ES/EN)
EMOTION_LEXICON: Dict[str, Tuple[str, ...]] = {
    "vergonha": (
        "vergonha", "vergonhoso", "constrangid", "humilha", "ridículo", "ridiculo",
        "esconder", "escondo", "insegur", "autoestima", "julgad", "parece bobo",
    ),
    "medo_julgamento": (
        "medo", "pavor", "receio", "assusta", "artificial", "exagerad", "comparad",
        "falar mal", "cair em golpe", "errar", "arrepend", "risco", "perigoso", "cirurgia",
    ),
    "ansiedade": (
        "ansiedade", "ansios", "tira o sono", "sem dormir", "preocupad", "angústia",
        "angustia", "urgente", "desespero", "desesperad", "travad", "perdido", "pressão",
    ),
    "frustracao": (
        "frustrad", "frustra", "cansad", "exausto", "exausta", "não consigo", "nao consigo",
        "difícil", "dificil", "tentei", "não funciona", "nao funciona", "patinando", "estagnad",
    ),
    "ressentimento": (
        "revoltad", "indignad", "enganad", "prometeram", "mentira", "absurdo", "descaso",
        "paguei caro", "joguei dinheiro fora", "perdi dinheiro", "abandonad", "raiva",
    ),
    "desconfianca": (
        "desconfi", "cético", "cetico", "será que funciona", "sera que funciona", "golpe",
        "falácia", "falacia", "propaganda", "fórmula mágica", "guru", "duvido", "suspeito",
    ),
    "inveja_comparativa": (
        "concorrente", "outros conseguem", "todo mundo", "ficando para trás", "ficando pra tras",
        "fila de espera", "enquanto eu", "comparação", "comparacao",
    ),
    "esperanca": (
        "esperança", "esperanca", "sonho", "quero muito", "quem sabe", "acredito",
        "voltar a", "recuperar", "resolver de vez", "mudar de vida", "destravar",
    ),
    "alivio": (
        "alívio", "alivio", "finalmente", "paz", "tranquil", "segurança", "seguranca",
        "evitei", "sem dor", "clareza", "funcionou", "salvou",
    ),
    "orgulho_autonomia": (
        "orgulho", "confiança", "confianca", "autonomia", "controle", "autoridade",
        "respeitad", "reconhecid", "previsível", "previsivel", "sólido", "solido",
    ),
}

POSITIVE_EMOTIONS = {"esperanca", "alivio", "orgulho_autonomia"}

_INTENSIFIERS = re.compile(
    r"\b(muito|demais|extremamente|totalmente|completamente|absurdamente|pavor|nunca|jamais|sempre|horr[íi]vel|p[ée]ssim\w+|desesper\w+)\b",
    re.IGNORECASE,
)

_HEDGING_SHAME_PATTERNS: Tuple[Tuple[str, str], ...] = (
    (r"(sei que parece bob\w+|pode parecer besteira|pergunta idiota|vergonha de perguntar|vergonha de admitir)", "Admissão reprimida por medo de parecer amador/ingênuo"),
    (r"(ningu[ée]m fala sobre|ningu[ée]m conta|o que n[ãa]o te contam|por tr[áa]s das c[âa]meras)", "Percepção de tabu ou verdade ocultada pelo mercado"),
    (r"(medo de ficar artificial|medo de parecer for[çc]ad\w+|medo de parecer vendedor)", "Ansiedade de perda de status e rejeição estética/social pelos pares"),
    (r"(j[áa] gastei|j[áa] comprei dezenas|j[áa] contratei .* e n[ãa]o tive|vergonha de ter ca[íi]do)", "Humilhação silenciosa por tentativas anteriores frustradas"),
    (r"(n[ãa]o [ée] pelo pre[çc]o|n[ãa]o [ée] falta de tempo|o problema n[ãa]o [ée] dinheiro)", "Racionalização defensiva: a objeção declarada esconde insegurança com o método"),
)


def score_signal_emotions(text: str, engagement: int = 0) -> Dict[str, Any]:
    """
    Classifica um único sinal nas 10 emoções granulares com intensidade `[0.0, 1.0]`.
    """
    low = (text or "").lower()
    raw_scores: Dict[str, float] = {}

    intensifier_hits = len(_INTENSIFIERS.findall(low))
    exclam_boost = 0.08 if "!" in low or "?" in low else 0.0
    eng_boost = min(0.18, math.log1p(max(0, int(engagement or 0))) * 0.035)

    for emo, stems in EMOTION_LEXICON.items():
        hits = sum(1 for st in stems if st in low)
        if hits > 0:
            base = min(0.82, 0.38 + (hits - 1) * 0.18)
            intensity = min(1.0, round(base + intensifier_hits * 0.08 + exclam_boost + eng_boost, 3))
            raw_scores[emo] = intensity

    if not raw_scores:
        # Inferência suave por tipo sintático (pergunta = ansiedade/esperança leve)
        if "?" in low or "como " in low:
            raw_scores["ansiedade"] = round(min(0.65, 0.34 + eng_boost), 3)
        else:
            raw_scores["frustracao"] = round(min(0.60, 0.30 + eng_boost), 3)

    dominant = max(raw_scores.items(), key=lambda kv: kv[1])
    valence = "positivo" if dominant[0] in POSITIVE_EMOTIONS else "negativo"

    return {
        "dominant_emotion": dominant[0],
        "intensity": dominant[1],
        "valence": valence,
        "scores": raw_scores,
    }


def analyze_corpus_emotions(items: Sequence[Dict[str, Any]]) -> Tuple[Dict[str, Any], Dict[str, Dict[str, Any]]]:
    """
    Analisa todo o corpus de evidências retornando:
    1. Agregado emocional da persona (`distribution`, `mean_intensity`, `dominant_triad`, `emotional_tension_index`).
    2. Mapa `evidence_code -> emotion_json` para persistir em `PrismaEvidence.emotion_json`.
    """
    per_evidence: Dict[str, Dict[str, Any]] = {}
    emo_totals: Dict[str, List[float]] = {k: [] for k in EMOTION_LEXICON}
    emo_codes: Dict[str, List[str]] = {k: [] for k in EMOTION_LEXICON}

    for entry in items:
        txt = str(entry.get("text") or entry.get("excerpt") or "")
        code = str(entry.get("code") or "")
        eng = int(entry.get("weight") or entry.get("engagement") or 0)
        scored = score_signal_emotions(txt, engagement=eng)
        if code:
            per_evidence[code] = scored
        for emo, val in scored["scores"].items():
            emo_totals.setdefault(emo, []).append(val)
            if code and code not in emo_codes.setdefault(emo, []) and len(emo_codes[emo]) < 6:
                emo_codes[emo].append(code)

    n_docs = max(1, len(items))
    profile_rows: List[Dict[str, Any]] = []
    for emo, vals in emo_totals.items():
        if not vals:
            continue
        freq = len(vals) / n_docs
        mean_int = sum(vals) / len(vals)
        salience = round(freq * 0.55 + mean_int * 0.45, 4)
        profile_rows.append({
            "emotion": emo,
            "count": len(vals),
            "prevalence": round(freq, 4),
            "mean_intensity": round(mean_int, 4),
            "salience_score": salience,
            "valence": "positivo" if emo in POSITIVE_EMOTIONS else "negativo",
            "evidence_codes": emo_codes.get(emo, []),
        })

    profile_rows.sort(key=lambda r: (r["salience_score"], r["count"]), reverse=True)
    neg_salience = sum(r["salience_score"] for r in profile_rows if r["valence"] == "negativo")
    pos_salience = sum(r["salience_score"] for r in profile_rows if r["valence"] == "positivo")
    tension_idx = round(neg_salience / max(0.01, neg_salience + pos_salience), 4)

    summary = {
        "dominant_triad": [r["emotion"] for r in profile_rows[:3]],
        "emotional_tension_index": tension_idx,
        "distribution": profile_rows,
    }
    return summary, per_evidence


# =========================================================================
# ARCO NARRATIVO JTBD SWITCH (Reconstrução sem entrevista)
# =========================================================================

_ARC_STAGE_PATTERNS: Dict[str, Tuple[str, ...]] = {
    "situacao_atual": ("hoje eu", "no meu dia a dia", "atualmente", "trabalho com", "minha rotina", "tenho uma", "sou "),
    "gatilho_troca": ("quando percebi", "depois que", "gota d'água", "cansado de", "decidi buscar", "começou a doer", "caiu"),
    "luta_friccao": ("não consigo", "nao consigo", "difícil", "dificil", "sozinho", "travado", "medo de", "esbarro em"),
    "tentativa_fracassada": ("já tentei", "ja tentei", "já comprei", "ja comprei", "já contratei", "fui numa", "usei", "gastei com"),
    "ponto_virada": ("até encontrar", "ate encontrar", "explicaram", "entendi que", "diferença foi", "sem precisar de", "método"),
    "resultado_desejado": ("quero", "preciso de", "sonho em", "voltar a", "previsibilidade", "segurança", "sem cirurgia", "natural"),
}


def extract_jtbd_narrative_arcs(items: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Reconstrói os estágios da Entrevista de Troca (JTBD Switch) a partir dos sinais coletados:
    `situacao_atual -> gatilho_troca -> luta_friccao -> tentativa_fracassada -> ponto_virada -> resultado_desejado`.
    """
    stage_buckets: Dict[str, List[Dict[str, str]]] = {k: [] for k in _ARC_STAGE_PATTERNS}

    for entry in items:
        txt = str(entry.get("text") or entry.get("excerpt") or "").strip()
        code = str(entry.get("code") or "")
        plat = str(entry.get("platform") or "web")
        low = txt.lower()
        if len(txt) < 25:
            continue

        for stage, markers in _ARC_STAGE_PATTERNS.items():
            if any(m in low for m in markers):
                if len(stage_buckets[stage]) < 4:
                    stage_buckets[stage].append({
                        "code": code,
                        "platform": plat,
                        "excerpt": txt[:240],
                    })

    synthesized_arc: Dict[str, Any] = {}
    for stage, hits in stage_buckets.items():
        synthesized_arc[stage] = {
            "evidence_count": len(hits),
            "evidence_codes": [h["code"] for h in hits if h["code"]],
            "anchor_quote": hits[0]["excerpt"] if hits else None,
            "samples": hits,
        }

    covered_stages = sum(1 for v in synthesized_arc.values() if v["evidence_count"] > 0)
    return {
        "stages_reconstructed": covered_stages,
        "completeness_ratio": round(covered_stages / len(_ARC_STAGE_PATTERNS), 3),
        "switch_timeline": synthesized_arc,
    }


# =========================================================================
# MINERAÇÃO DE PENSAMENTOS NÃO-DITOS (Divergência Busca × Social + Hedging)
# =========================================================================

SEARCH_PLATFORMS = {"google_autocomplete", "google_busca"}
SOCIAL_PLATFORMS = {"youtube", "reddit", "x", "instagram", "tiktok", "reclame_aqui", "amazon", "google_business"}


def mine_unspoken_thoughts(items: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Descobre o que a persona pensa e pesquisa em privado, mas evita declarar em público:
    1. Divergência Busca Anônima × Rede Social (termos com log-odds elevado em buscas anônimas).
    2. Marcadores de vergonha, eufemismo e racionalização defensiva (hedging).
    3. Contradições comportamentais entre discurso racional (preço/tempo) e dor emocional real (medo/status).
    """
    search_tokens: Counter[str] = Counter()
    social_tokens: Counter[str] = Counter()
    search_ev_by_tok: Dict[str, List[str]] = {}
    hedging_findings: List[Dict[str, Any]] = []

    price_time_mentions = 0
    trust_fear_mentions = 0
    contradiction_codes: List[str] = []

    for entry in items:
        txt = str(entry.get("text") or entry.get("excerpt") or "").strip()
        code = str(entry.get("code") or "")
        plat = str(entry.get("platform") or "").lower()
        low = txt.lower()
        toks = tokenize_clean(txt)

        if plat in SEARCH_PLATFORMS:
            for t in set(toks):
                search_tokens[t] += 1
                if code:
                    search_ev_by_tok.setdefault(t, []).append(code)
        else:
            for t in set(toks):
                social_tokens[t] += 1

        for pat, interpretation in _HEDGING_SHAME_PATTERNS:
            if re.search(pat, low):
                hedging_findings.append({
                    "mechanism": "hedging_ou_vergonha",
                    "interpretation": interpretation,
                    "excerpt": txt[:220],
                    "evidence_code": code,
                    "platform": plat,
                })

        has_surface_obj = any(w in low for w in ("preço", "preco", "caro", "tempo", "correria"))
        has_deep_fear = any(w in low for w in ("artificial", "golpe", "engan", "medo", "cirurgia", "sem suporte", "frustrad"))
        if has_surface_obj:
            price_time_mentions += 1
        if has_deep_fear:
            trust_fear_mentions += 1
        if has_surface_obj and has_deep_fear and code and len(contradiction_codes) < 6:
            contradiction_codes.append(code)

    # Divergência Busca × Social: termos presentes nas buscas privadas com sub-representação social
    n_s = float(sum(search_tokens.values())) + 1.0
    n_soc = float(sum(social_tokens.values())) + 1.0
    private_queries_div: List[Dict[str, Any]] = []

    for tok, s_cnt in search_tokens.items():
        soc_cnt = social_tokens.get(tok, 0)
        p_search = (s_cnt + 0.5) / (n_s + 1.0)
        p_social = (soc_cnt + 0.5) / (n_soc + 1.0)
        div_ratio = math.log2(p_search / p_social)
        if div_ratio > 0.65:
            private_queries_div.append({
                "term": tok,
                "search_count": int(s_cnt),
                "social_count": int(soc_cnt),
                "privacy_divergence_bits": round(div_ratio, 3),
                "evidence_codes": search_ev_by_tok.get(tok, [])[:4],
                "insight": f"Pesquisado anonimamente no Google ({s_cnt}x) mais do que admitido em redes abertas ({soc_cnt}x).",
            })

    private_queries_div.sort(key=lambda x: (x["privacy_divergence_bits"], x["search_count"]), reverse=True)

    contradictions: List[Dict[str, Any]] = []
    if trust_fear_mentions > 0:
        contradictions.append({
            "declared_surface": "Alega falta de tempo ou sensibilidade a preço na abordagem comercial inicial.",
            "latent_truth": (
                f"Os sinais revelam {trust_fear_mentions} menções diretas a medo de erro, resultado artificial ou "
                f"quebra de confiança (vs. {price_time_mentions} menções a preço/tempo): o bloqueio real é risco percebido."
            ),
            "evidence_codes": contradiction_codes,
        })

    # Síntese consolidada de itens `unspoken` para claims e UI
    unspoken_summary: List[Dict[str, Any]] = []
    for hf in hedging_findings[:4]:
        unspoken_summary.append({
            "kind": "tabu_hedging",
            "thought": hf["interpretation"],
            "anchor_excerpt": hf["excerpt"],
            "evidence_codes": [hf["evidence_code"]] if hf["evidence_code"] else [],
        })
    for pq in private_queries_div[:4]:
        unspoken_summary.append({
            "kind": "busca_silenciosa",
            "thought": f"Dúvida silenciosa de busca privada sobre '{pq['term']}': {pq['insight']}",
            "anchor_excerpt": None,
            "evidence_codes": pq["evidence_codes"],
        })
    for ct in contradictions:
        unspoken_summary.append({
            "kind": "contradicao_comportamental",
            "thought": f"{ct['declared_surface']} Porém: {ct['latent_truth']}",
            "anchor_excerpt": None,
            "evidence_codes": ct["evidence_codes"],
        })

    return {
        "unspoken_items": unspoken_summary,
        "search_vs_social_divergence": private_queries_div[:10],
        "hedging_markers": hedging_findings[:8],
        "contradictions": contradictions,
    }
