"""
MARCO ZERO — Léxico Distintivo da Persona via Log-Odds com Prior Informativo de Dirichlet (`lexicon.py`).

Referência científica:
- Monroe, B. L., Colaresi, M. P., & Quinn, K. M. (2008). "Fightin' Words: Lexical Feature Selection
  and Evaluation for Identifying the Content of Political Conflict." Political Analysis, 16(4), 372–403.

Objetivo no PRISMA v3 (S3):
1. Descobrir os unigramas e bigramas que **só esta persona** usa (alto z-score de log-odds contra
   o corpus geral PT-BR + clichês corporativos + outros nichos do Data Lake).
2. Extrair o **Vocabulário de Status** (quem a persona admira como autoridade real vs. quem ela
   despreza como farsante/amador), alimentando o Sistema de Marca e os ganchos do Estúdio.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

# Stopwords funcionais e ruído estrutural de coleta (PT/ES/EN + artefatos de busca)
STOPWORDS_PT_EXTENDED: set[str] = {
    "a", "ao", "aos", "aquela", "aquelas", "aquele", "aqueles", "aquilo", "as", "ate", "até",
    "com", "como", "contra", "da", "das", "de", "dela", "delas", "dele", "deles", "depois",
    "do", "dos", "e", "ela", "elas", "ele", "eles", "em", "entre", "era", "essa", "essas",
    "esse", "esses", "esta", "está", "estao", "estão", "estar", "este", "estes", "eu", "foi",
    "for", "foram", "fosse", "ha", "há", "isso", "isto", "ja", "já", "la", "lá", "lhe", "lhes",
    "mais", "mas", "me", "mesmo", "meu", "meus", "minha", "minhas", "muito", "na", "nas", "nao",
    "não", "nem", "no", "nos", "nós", "nossa", "nossas", "nosso", "nossos", "num", "numa", "o",
    "os", "ou", "para", "pela", "pelas", "pelo", "pelos", "por", "porque", "qual", "quando",
    "que", "quem", "se", "seja", "sem", "ser", "sera", "será", "seu", "seus", "so", "só", "sua",
    "suas", "tambem", "também", "te", "tem", "têm", "tendo", "tenho", "ter", "teu", "teve",
    "tinha", "todo", "toda", "todos", "todas", "tu", "tua", "tudo", "um", "uma", "umas", "uns",
    "vai", "vao", "vão", "voce", "você", "voces", "vocês", "vou", "sobre", "fazer", "feito",
    "assim", "entao", "então", "ainda", "onde", "cada", "outro", "outra", "outros", "outras",
    "algum", "alguma", "nada", "coisa", "coisas", "pessoa", "pessoas", "buscam", "ativamente",
    "usuario", "usuário", "protegido", "email", "telefone", "video", "vídeo", "post", "publico",
    "público", "avaliacao", "avaliação", "estrelas", "comentario", "comentário", "fonte",
    "the", "and", "with", "this", "that", "from", "have", "they", "would", "there", "their",
    "pero", "para", "como", "esta", "este", "todo", "muy",
}

# Prior informativo de frequência de fundo (PT-BR geral + marketing genérico, escala base = 10.000)
# Palavras genéricas recebem prior alto (\alpha_w grande), suprimindo seu log-odds a ~0.
BACKGROUND_PRIOR_COUNTS: Dict[str, float] = {
    "mercado": 85.0,
    "negocio": 80.0,
    "negócios": 80.0,
    "empresa": 90.0,
    "cliente": 95.0,
    "clientes": 95.0,
    "servico": 70.0,
    "serviço": 70.0,
    "produto": 75.0,
    "venda": 75.0,
    "vendas": 80.0,
    "marketing": 70.0,
    "digital": 75.0,
    "instagram": 85.0,
    "conteudo": 65.0,
    "conteúdo": 65.0,
    "resultado": 75.0,
    "resultados": 75.0,
    "melhor": 80.0,
    "tempo": 90.0,
    "dinheiro": 80.0,
    "preco": 65.0,
    "preço": 65.0,
    "valor": 70.0,
    "forma": 70.0,
    "jeito": 60.0,
    "sempre": 75.0,
    "nunca": 65.0,
    "hoje": 85.0,
    "dia": 90.0,
    "dias": 70.0,
    "ano": 80.0,
    "anos": 80.0,
    "vida": 80.0,
    "trabalho": 75.0,
    "trabalhar": 60.0,
    "curso": 55.0,
    "cursos": 50.0,
    "mentoria": 45.0,
    "metodo": 55.0,
    "método": 55.0,
    "estrategia": 55.0,
    "estratégia": 55.0,
    "processo": 55.0,
    "atendimento": 50.0,
    "suporte": 45.0,
    "problema": 70.0,
    "ajuda": 65.0,
    "bom": 85.0,
    "boa": 85.0,
    "ruim": 55.0,
    "caro": 45.0,
    "barato": 40.0,
    "comprar": 60.0,
    "pagar": 55.0,
    "funciona": 55.0,
    "verdade": 55.0,
    "certo": 60.0,
    "errado": 45.0,
    "preciso": 65.0,
    "quero": 70.0,
    "achar": 50.0,
    "acho": 65.0,
    "saber": 70.0,
    "alguem": 55.0,
    "alguém": 55.0,
    "mundo": 65.0,
    "parte": 65.0,
    "hora": 65.0,
    "vez": 75.0,
    "vezes": 65.0,
}

_ADMIRED_PATTERNS: Tuple[Tuple[str, str], ...] = (
    (r"\b(explica\w+|did[aá]tic\w+|clareza|transparente|transpar[êe]ncia)\b", "Didática cristalina e transparência sobre o processo real"),
    (r"\b(s[eé]ri\w+|ética|ético|honest\w+|verdadeir\w+|sincer\w+)\b", "Postura ética e honestidade brutal sem falsas promessas"),
    (r"\b(individualizad\w+|personalizad\w+|sob medida|acompanhamento de perto|aten[çc][ãa]o)\b", "Diagnóstico individualizado e acompanhamento próximo"),
    (r"\b(especialista|refer[êe]ncia|dom[íi]nio t[eé]cnico|base cient[íi]fica|comprovad\w+|evid[êe]ncia)\b", "Rigor técnico e critério comprovável"),
    (r"\b(natural\w*|sem exagero\w*|segur\w+|previs[íi]vel|consistente)\b", "Segurança, previsibilidade e ausência de exageros artificiais"),
)

_DESPISED_PATTERNS: Tuple[Tuple[str, str], ...] = (
    (r"\b(f[óo]rmula m[áa]gica|milagre\w*|resultado imediato|da noite pro dia|f[áa]cil demais)\b", "Promessas mágicas de resultado fácil sem mostrar os bastidores"),
    (r"\b(empurra\w+|venda casada|s[óo] quer vender|vendedor\w* insistente\w*|roteiro pronto)\b", "Abordagem comercial agressiva que empurra solução sem diagnosticar"),
    (r"\b(raso|superficial|gen[ée]ric\w+|copia e cola|receita de bolo|franquia popular|linha de produ[çc][ãa]o)\b", "Atendimento em linha de produção / receita de bolo padronizada"),
    (r"\b(sumiu|abandono\w*|sem suporte|p[óo]s[- ]venda p[ée]ssimo|descaso)\b", "Abandono pós-compra e falta de suporte quando surgem dúvidas"),
    (r"\b(guru\w*|farsante\w*|golpe|engana[çc][ãa]o|mentira|artificial)\b", "Estética ou discurso artificial de 'guru' desconectado da prática"),
)


def _strip_accents(s: str) -> str:
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")


def tokenize_clean(text: str) -> List[str]:
    """Tokeniza preservando acentuação para exibição, mas filtrando stopwords e artefatos."""
    if not text:
        return []
    cleaned = re.sub(r"\[(?:e-mail protegido|telefone protegido|usuário)\]", " ", text, flags=re.I)
    cleaned = re.sub(r'como as pessoas buscam ativamente:\s*', " ", cleaned, flags=re.I)
    raw_tokens = re.findall(r"[a-zA-ZáàâãéêíóôõúüçñÁÀÂÃÉÊÍÓÔÕÚÜÇÑ]{3,}", cleaned.lower())
    out: List[str] = []
    for tok in raw_tokens:
        norm = _strip_accents(tok)
        if tok in STOPWORDS_PT_EXTENDED or norm in STOPWORDS_PT_EXTENDED:
            continue
        if len(norm) < 3:
            continue
        out.append(tok)
    return out


def extract_distinctive_lexicon(
    items: Sequence[Dict[str, Any]],
    *,
    contrast_texts: Optional[Sequence[str]] = None,
    top_k: int = 24,
    prior_strength: float = 1.5,
) -> List[Dict[str, Any]]:
    """
    Calcula o Léxico Distintivo da Persona via Monroe et al. (2008) Log-Odds Ratio
    com Prior Informativo de Dirichlet (unigramas + bigramas semânticos).

    Cada item em `items` aceita `{"text": ..., "code": "E001", "platform": ..., "weight": ...}`.
    Retorna lista ordenada por `z_score` decrescente:
    `[{"term", "ngram", "count", "z_score", "log_odds", "evidence_codes", "platforms", "category_role"}]`
    """
    if not items:
        return []

    fg_counts: Counter[str] = Counter()
    term_evidences: Dict[str, List[str]] = {}
    term_platforms: Dict[str, set[str]] = {}
    term_ngram_size: Dict[str, int] = {}

    for entry in items:
        txt = str(entry.get("text") or entry.get("excerpt") or "").strip()
        code = str(entry.get("code") or "").strip()
        plat = str(entry.get("platform") or "web").strip()
        toks = tokenize_clean(txt)
        if not toks:
            continue

        seen_in_doc: set[str] = set()
        for t in toks:
            fg_counts[t] += 1
            term_ngram_size[t] = 1
            seen_in_doc.add(t)

        # Bigramas contíguos informativos
        for i in range(len(toks) - 1):
            bg = f"{toks[i]} {toks[i + 1]}"
            fg_counts[bg] += 1
            term_ngram_size[bg] = 2
            seen_in_doc.add(bg)

        for term in seen_in_doc:
            if code:
                ev_list = term_evidences.setdefault(term, [])
                if code not in ev_list and len(ev_list) < 6:
                    ev_list.append(code)
            term_platforms.setdefault(term, set()).add(plat)

    if not fg_counts:
        return []

    # Constrói o prior Dirichlet \alpha_w combinando o léxico geral PT-BR e eventual corpus de contraste
    bg_counts: Counter[str] = Counter()
    for w, c in BACKGROUND_PRIOR_COUNTS.items():
        bg_counts[w] += c * prior_strength

    if contrast_texts:
        for c_txt in contrast_texts:
            ctoks = tokenize_clean(c_txt)
            for t in ctoks:
                bg_counts[t] += 2.0
            for i in range(len(ctoks) - 1):
                bg_counts[f"{ctoks[i]} {ctoks[i + 1]}"] += 1.5

    # Suavização base (\alpha_w mínimo) para vocabulário específico inédito no fundo geral
    vocab = set(fg_counts.keys()) | set(bg_counts.keys())
    alpha_map: Dict[str, float] = {}
    for w in vocab:
        base_alpha = 0.35 if term_ngram_size.get(w, 1) == 2 else 0.65
        alpha_map[w] = bg_counts.get(w, 0.0) + base_alpha

    n_fg = float(sum(fg_counts.values()))
    alpha_0 = float(sum(alpha_map.values()))

    min_count = 2 if len(items) >= 8 else 1
    scored: List[Dict[str, Any]] = []

    for term, y_w in fg_counts.items():
        if y_w < min_count:
            continue
        alpha_w = alpha_map[term]
        # Monroe et al. (2008) eq. 16–19:
        num_fg = y_w + alpha_w
        den_fg = max(1e-6, (n_fg + alpha_0) - num_fg)
        num_bg = alpha_w
        den_bg = max(1e-6, alpha_0 - alpha_w)

        delta_w = math.log(num_fg / den_fg) - math.log(num_bg / den_bg)
        sigma_sq = (1.0 / num_fg) + (1.0 / num_bg)
        z_w = delta_w / math.sqrt(sigma_sq)

        # Bigramas específicos da tribo ganham leve bônus de expressividade quando recorrentes
        if term_ngram_size.get(term, 1) == 2 and y_w >= 2:
            z_w *= 1.12

        if z_w <= 0.15:
            continue

        scored.append({
            "term": term,
            "ngram": term_ngram_size.get(term, 1),
            "count": int(y_w),
            "log_odds": round(delta_w, 4),
            "z_score": round(z_w, 4),
            "evidence_codes": term_evidences.get(term, []),
            "platforms": sorted(term_platforms.get(term, set())),
            "category_role": _classify_lexical_role(term),
        })

    # Remove unigramas redundantes totalmente contidos em um bigrama de z_score superior
    scored.sort(key=lambda x: (x["z_score"], x["count"]), reverse=True)
    top_bigrams = [x["term"] for x in scored[: top_k * 2] if x["ngram"] == 2]
    filtered: List[Dict[str, Any]] = []
    for item in scored:
        if item["ngram"] == 1:
            # Mantém o unigrama se ele aparece bem mais que o bigrama ou não está num bigrama já eleito
            shadowed = any(
                item["term"] in bg.split() and item["count"] <= next((b["count"] for b in scored if b["term"] == bg), 0)
                for bg in top_bigrams[:8]
            )
            if shadowed and len(filtered) >= 6:
                continue
        filtered.append(item)
        if len(filtered) >= top_k:
            break

    return filtered


def _classify_lexical_role(term: str) -> str:
    low = _strip_accents(term.lower())
    if any(k in low for k in ("medo", "dor", "pavor", "sofr", "cansad", "travad", "erro", "risco", "artificial", "cirurgia")):
        return "tensao_visceral"
    if any(k in low for k in ("golpe", "engan", "franquia", "caro", "reclama", "atraso", "promessa", "fars")):
        return "ceticismo_mercado"
    if any(k in low for k in ("natural", "segur", "previs", "protocolo", "exame", "diagnostico", "clareza", "autoral")):
        return "criterio_valor"
    return "jargao_tribal"


def extract_status_vocabulary(items: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Mapeia o vocabulário de status da persona (Proposta PRISMA v3 §3.1.8):
    - `admired`: o que ela admira e reconhece como autoridade legítima.
    - `despised`: o que ela despreza como amadorismo, oportunismo ou 'farsante'.
    """
    admired_hits: Dict[str, Dict[str, Any]] = {}
    despised_hits: Dict[str, Dict[str, Any]] = {}

    for entry in items:
        txt = str(entry.get("text") or entry.get("excerpt") or "")
        code = str(entry.get("code") or "")
        for pat, label in _ADMIRED_PATTERNS:
            m = re.search(pat, txt, flags=re.I)
            if m:
                slot = admired_hits.setdefault(label, {"trait": label, "count": 0, "examples": [], "evidence_codes": []})
                slot["count"] += 1
                matched_word = m.group(0).lower()
                if matched_word not in slot["examples"] and len(slot["examples"]) < 4:
                    slot["examples"].append(matched_word)
                if code and code not in slot["evidence_codes"] and len(slot["evidence_codes"]) < 5:
                    slot["evidence_codes"].append(code)

        for pat, label in _DESPISED_PATTERNS:
            m = re.search(pat, txt, flags=re.I)
            if m:
                slot = despised_hits.setdefault(label, {"trait": label, "count": 0, "examples": [], "evidence_codes": []})
                slot["count"] += 1
                matched_word = m.group(0).lower()
                if matched_word not in slot["examples"] and len(slot["examples"]) < 4:
                    slot["examples"].append(matched_word)
                if code and code not in slot["evidence_codes"] and len(slot["evidence_codes"]) < 5:
                    slot["evidence_codes"].append(code)

    admired_sorted = sorted(admired_hits.values(), key=lambda x: x["count"], reverse=True)
    despised_sorted = sorted(despised_hits.values(), key=lambda x: x["count"], reverse=True)

    authority_posture = (
        f"Assumir postura de '{admired_sorted[0]['trait']}' em oposição frontal a '{despised_sorted[0]['trait']}'."
        if admired_sorted and despised_sorted
        else "Comunicar método verificável com sobriedade técnica, evitando hipérboles promocionais."
    )

    return {
        "admired_in_authorities": admired_sorted,
        "despised_in_market": despised_sorted,
        "recommended_authority_posture": authority_posture,
    }
