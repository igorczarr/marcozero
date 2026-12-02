"""
MARCO ZERO - Coletores de sinais públicos do Radar de Mercado (Briefing §3, §5 - Módulo 3).

Princípios de integridade (inegociáveis):
- Toda observação carrega FONTE, DATA, LINK e GRAU DE CONFIANÇA.
- Nenhuma estatística, volume ou faturamento é inventado. Quando o dado não existe, a lacuna é declarada.
- Interesse de busca NÃO equivale a intenção de compra. Anúncio visto NÃO é investimento conhecido.
- Recomendações são HIPÓTESES a testar; nunca promessa de viralização ou de venda.

Fontes (públicas e verificáveis):
- Google Trends (RSS "Em alta" - Brasil)     -> aba Tendências   (temas emergentes)
- Google Autocomplete (pt-BR)                  -> aba SEO          (dúvidas recorrentes)
- Google Notícias (RSS, janela de 7 dias)      -> aba Notícias     (contexto do setor)
- Derivação determinística dos sinais acima    -> aba Creator Studio (propostas de peça)

O índice aqui (radar-feeds-v1) é uma HEURÍSTICA de ordenação (afinidade + atualidade/intenção),
distinta do índice de 6 critérios das oportunidades curadas (radar-v1).
"""
from __future__ import annotations

import hashlib
import re
import threading
import time
import unicodedata
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from typing import Any, Callable, Dict, List, Optional, Tuple
from urllib.parse import quote

import feedparser
import requests

SCORING_VERSION = "radar-feeds-v1"
CACHE_TTL_SECONDS = 1800  # 30 min
HTTP_TIMEOUT = 12
USER_AGENT = {"User-Agent": "Mozilla/5.0 (compatible; VRTICE-Marco-Zero-Radar/1.0)"}

TRENDS_URL = "https://trends.google.com/trending/rss?geo=BR"
TRENDS_PAGE = "https://trends.google.com/trending?geo=BR"
NEWS_URL = "https://news.google.com/rss/search"
SUGGEST_URL = "https://suggestqueries.google.com/complete/search"

_CACHE: Dict[str, Tuple[float, Any]] = {}
_LOCK = threading.Lock()

STOPWORDS = {
    "de", "da", "do", "das", "dos", "para", "com", "sem", "que", "uma", "uns", "umas", "por", "como",
    "mais", "menos", "sobre", "entre", "pela", "pelo", "pelas", "pelos", "nos", "nas", "aos", "seu",
    "sua", "seus", "suas", "este", "esta", "isso", "essa", "esse", "ser", "ter", "tem", "foi", "sao",
    "and", "the", "for", "servicos", "especializados", "negocio", "empresa", "marca",
}


# --------------------------------------------------------------------------- utilidades
def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: Optional[datetime]) -> Optional[str]:
    return dt.astimezone(timezone.utc).isoformat() if dt else None


def _norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c))
    return text.lower()


def _stem(token: str) -> str:
    return token[:6] if len(token) > 6 else token


def tokens_of(text: str) -> set:
    raw = re.findall(r"[a-z0-9]+", _norm(text))
    return {_stem(t) for t in raw if len(t) >= 4 and t not in STOPWORDS}


def _cached(key: str, loader: Callable[[], Any], force: bool = False, ttl: int = CACHE_TTL_SECONDS):
    now = time.time()
    with _LOCK:
        hit = _CACHE.get(key)
        if hit and not force and (now - hit[0]) < ttl:
            return hit[1], int(now - hit[0])
    value = loader()
    with _LOCK:
        _CACHE[key] = (time.time(), value)
    return value, 0


def _sid(kind: str, title: str) -> str:
    return hashlib.sha1(f"{kind}:{_norm(title)}".encode("utf-8")).hexdigest()[:10]


def _parse_traffic(raw: Optional[str]) -> Optional[int]:
    if not raw:
        return None
    digits = re.sub(r"[^\d]", "", raw)
    return int(digits) if digits else None


def _freshness(age_hours: Optional[float], steps: List[Tuple[float, int]], floor: int) -> int:
    if age_hours is None:
        return floor
    for limit, value in steps:
        if age_hours <= limit:
            return value
    return floor


def _fit_from_matches(n_matches: int, none_value: int = 15, single_value: int = 55) -> int:
    """
    Afinidade com o negócio a partir de quantos termos DISTINTOS do perfil o sinal contém.
    Um único termo em comum é ambíguo (ex.: 'reforma' pode ser a de um banheiro ou a tributária),
    por isso nunca é suficiente, sozinho, para priorizar um sinal.
    """
    if n_matches <= 0:
        return none_value
    if n_matches == 1:
        return single_value
    if n_matches == 2:
        return 80
    return 95


def _verdict(relevance: int, fit: int) -> str:
    # Atualidade ou intenção nunca promovem um sinal sem afinidade comprovada.
    if relevance >= 65 and fit >= 75:
        return "priorizar"
    if relevance >= 40 and fit >= 40:
        return "avaliar"
    return "ignorar"


def _clean_phrase(text: str, max_words: int = 4) -> str:
    text = re.sub(r"[&/|]+", " e ", text or "")
    text = re.sub(r"[^\w\s\-áàâãéêíóôõúçÁÀÂÃÉÊÍÓÔÕÚÇ]", " ", text)
    words = [w for w in text.split() if w]
    return " ".join(words[:max_words]).strip()


# --------------------------------------------------------------------------- perfil do negócio
def build_profile(niche: Optional[str], keywords_raw: Optional[str], name: Optional[str] = None) -> Dict[str, Any]:
    kws: List[str] = []
    if keywords_raw:
        raw = keywords_raw
        if isinstance(raw, str) and raw.strip().startswith("["):
            try:
                import json
                raw = json.loads(raw)
            except Exception:
                raw = re.sub(r"[\[\]\"']", "", raw)
        if isinstance(raw, (list, tuple)):
            parts = [str(x) for x in raw]
        else:
            parts = re.split(r"[,;\n|]+", str(raw))
        # descarta vazios e valores sem nenhum caractere alfanumérico (ex.: "[]")
        kws = [k.strip() for k in parts if k and re.search(r"\w", k)]
    niche_clean = _clean_phrase(niche or "", 5) or "pequenos negócios"
    seeds: List[Tuple[str, str]] = [(niche_clean, "niche")]
    seeds += [(_clean_phrase(k, 4), "keyword") for k in kws[:2] if _clean_phrase(k, 4)]
    # remove duplicadas mantendo ordem
    seen, uniq = set(), []
    for s, origin in seeds:
        if _norm(s) not in seen:
            seen.add(_norm(s))
            uniq.append((s, origin))
    toks: set = set()
    for s, _ in uniq:
        toks |= tokens_of(s)
    toks |= tokens_of(" ".join(kws))
    return {
        "niche": niche_clean,
        "seeds": uniq[:3],
        "keywords": kws[:6],
        "tokens": toks,
        "has_specific_niche": bool(toks),
    }


def _match_terms(text: str, profile: Dict[str, Any]) -> List[str]:
    stems = tokens_of(text)
    hit = stems & profile["tokens"]
    return sorted(hit)


# --------------------------------------------------------------------------- coletores
def _fetch_trends() -> List[Dict[str, Any]]:
    resp = requests.get(TRENDS_URL, headers=USER_AGENT, timeout=HTTP_TIMEOUT)
    resp.raise_for_status()
    root = ET.fromstring(resp.content)
    ns = {"ht": "https://trends.google.com/trending/rss"}
    items = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        if not title:
            continue
        pub_raw = item.findtext("pubDate")
        try:
            published = parsedate_to_datetime(pub_raw).astimezone(timezone.utc) if pub_raw else None
        except Exception:
            published = None
        news = []
        for n in item.findall("ht:news_item", ns):
            news.append({
                "title": (n.findtext("ht:news_item_title", default="", namespaces=ns) or "").strip(),
                "url": (n.findtext("ht:news_item_url", default="", namespaces=ns) or "").strip(),
                "source": (n.findtext("ht:news_item_source", default="", namespaces=ns) or "").strip(),
            })
        items.append({
            "title": title,
            "traffic": _parse_traffic(item.findtext("ht:approx_traffic", namespaces=ns)),
            "traffic_raw": (item.findtext("ht:approx_traffic", namespaces=ns) or "").strip(),
            "published": published,
            "news": [n for n in news if n["title"]][:3],
        })
    return items


def _fetch_news(query: str) -> List[Dict[str, Any]]:
    params = {"q": f"{query} when:7d", "hl": "pt-BR", "gl": "BR", "ceid": "BR:pt-419"}
    resp = requests.get(NEWS_URL, params=params, headers=USER_AGENT, timeout=HTTP_TIMEOUT)
    resp.raise_for_status()
    feed = feedparser.parse(resp.content)
    out = []
    for e in feed.entries[:25]:
        title = (e.get("title") or "").strip()
        source = ""
        try:
            source = (e.get("source", {}) or {}).get("title", "") or ""
        except Exception:
            source = ""
        if source and title.endswith(f" - {source}"):
            title = title[: -len(source) - 3].strip()
        published = None
        if e.get("published_parsed"):
            published = datetime(*e.published_parsed[:6], tzinfo=timezone.utc)
        out.append({"title": title, "url": e.get("link", ""), "source": source or "Google Notícias", "published": published})
    return out


def _fetch_suggest(query: str) -> List[str]:
    resp = requests.get(
        SUGGEST_URL,
        params={"client": "firefox", "q": query, "hl": "pt-BR"},
        headers=USER_AGENT,
        timeout=HTTP_TIMEOUT,
    )
    resp.raise_for_status()
    data = resp.json()
    return [s for s in (data[1] if len(data) > 1 else []) if isinstance(s, str)]


# --------------------------------------------------------------------------- classificação de intenção (SEO)
_TRANSACTIONAL = re.compile(r"(quanto custa|pre[cç]o|valor|or[cç]amento|contratar|vale a pena|perto de|onde (fazer|encontrar|comprar))", re.I)
_COMPARISON = re.compile(r"(melhor|vs\b| ou |diferen[cç]a|comparar|compar[aá]vel|qual (a|o) )", re.I)


def _intent(query: str) -> str:
    if _TRANSACTIONAL.search(query):
        return "transacional"
    if _COMPARISON.search(query):
        return "comparacao"
    return "informacional"


_INTENT_SCORE = {"transacional": 100, "comparacao": 70, "informacional": 45}
_INTENT_LABEL = {
    "transacional": "Decisão de compra",
    "comparacao": "Comparação de opções",
    "informacional": "Dúvida recorrente",
}


# --------------------------------------------------------------------------- construtores de cartão (8 campos - Briefing §7.3)
def _validity(start: datetime, hours: int) -> Dict[str, Optional[str]]:
    return {"identified_at": _iso(start), "valid_until": _iso(start + timedelta(hours=hours))}


def _card_trend(it: Dict[str, Any], matched: List[str], niche: str, captured: datetime) -> Dict[str, Any]:
    title = it["title"]
    traffic = it["traffic_raw"] or "volume não informado"
    related = it["news"][0] if it["news"] else None
    aligned = bool(matched)
    return {
        "happened": f'"{title}" aparece entre as buscas em alta no Brasil (volume aproximado informado pela fonte: {traffic}).',
        "evidence": {
            "source": "Google Trends — Em alta no Brasil",
            "url": TRENDS_PAGE,
            "captured_at": _iso(captured),
            "published_at": _iso(it["published"]),
            "detail": (f'Matéria associada: "{related["title"]}" ({related["source"]}).' if related else "Sem matéria associada na fonte."),
            "detail_url": related["url"] if related else None,
        },
        "why_it_matters": (
            f"Há aderência com termos do seu negócio ({', '.join(matched)})."
            if aligned else
            "Sem aderência direta ao seu nicho. Interesse de busca geral não equivale a intenção de compra da sua audiência."
        ),
        "opportunity": (
            "Conectar o assunto a uma dúvida real do seu público, sem forçar relação com a oferta."
            if aligned else
            "Provável descarte. Só vale explorar se existir um gancho legítimo com a sua oferta."
        ),
        "content_angles": ([
            {"format": "Reels 30–45s", "objective": "Ser descoberto",
             "hook": f'Todo mundo está falando de "{title}". O que isso muda para quem busca {niche}?'},
            {"format": "Carrossel 6 telas", "objective": "Ser compreendido",
             "hook": f'3 pontos sobre "{title}" que influenciam a decisão de quem procura {niche}.'},
            {"format": "Story com enquete", "objective": "Desenvolver relacionamento",
             "hook": f'Você já percebeu o impacto de "{title}" no seu dia a dia? Vote.'},
        ] if aligned else []),
        "next_action": {
            "steps": (["Confirmar o gancho real entre o assunto e a sua oferta.",
                       "Escolher UM dos três ângulos e escrever a abertura (até 3 segundos).",
                       "Gravar/produzir e publicar em até 48h, com CTA para a página."]
                      if aligned else ["Nenhuma ação recomendada. Registrar como ‘não se aplica’ para calibrar o Radar."]),
            "estimated_minutes": 25 if aligned else 0,
            "cta": "Convidar para conversar pelo WhatsApp a partir da página." if aligned else None,
        },
        "experiment": {
            "hypothesis": f'Aproveitar "{title}" com um gancho legítimo aumenta visitas qualificadas à página (hipótese a testar).',
            "metric": "Visitas à página com UTM do conteúdo",
            "window_days": 7,
        },
        "validity": _validity(captured, 24),
        "caveat": "Tendência de busca é sinal de atenção, não de compra. Não há garantia de alcance.",
    }


def _card_seo(query: str, intent: str, origin: str, captured: datetime) -> Dict[str, Any]:
    why = {
        "transacional": "Quem pergunta isso costuma estar próximo de decidir. É uma dúvida de decisão.",
        "comparacao": "Quem pergunta isso está comparando alternativas. É o momento de mostrar critérios de escolha.",
        "informacional": "Dúvida recorrente do consumidor. Oportunidade de ser descoberto com uma explicação útil.",
    }[intent]
    opp = {
        "transacional": "Explicar o que está incluído, para quem é indicado e o que determina o preço (sem prometer resultado).",
        "comparacao": "Apresentar 3 critérios objetivos de escolha, com a sua forma de trabalhar como exemplo.",
        "informacional": "Responder a dúvida de forma direta e útil, ligando a resposta ao seu método.",
    }[intent]
    return {
        "happened": f'A busca "{query}" é sugerida pelo autocomplete do Google no Brasil.',
        "evidence": {
            "source": "Google Autocomplete (pt-BR)",
            "url": f"https://www.google.com/search?q={quote(query)}",
            "captured_at": _iso(captured),
            "published_at": None,
            "detail": "Sugestões refletem buscas frequentes. O volume exato não está disponível nesta fonte.",
            "detail_url": None,
        },
        "why_it_matters": why + (" Termo derivado de uma palavra-chave informada por você." if origin == "keyword" else " Termo derivado do seu nicho."),
        "opportunity": opp,
        "content_angles": [
            {"format": "Reels 30–45s", "objective": "Ser descoberto", "hook": f'{query[:1].upper() + query[1:]}? Resposta direta em 40 segundos.'},
            {"format": "Carrossel 7 telas", "objective": "Ser compreendido", "hook": f'Guia rápido: {query}. O que considerar antes de decidir.'},
            {"format": "Post estático + legenda longa", "objective": "Gerar confiança", "hook": f'A pergunta que mais ouvimos: "{query}".'},
        ],
        "next_action": {
            "steps": [
                "Escrever a resposta em 3 frases (o que, para quem, o que influencia).",
                "Escolher um dos três formatos e produzir a peça.",
                "Publicar com link da página e UTM para medir visitas.",
            ],
            "estimated_minutes": 30,
            "cta": "Solicitar orçamento ou iniciar conversa pelo WhatsApp." if intent == "transacional" else "Ver como funciona na página.",
        },
        "experiment": {
            "hypothesis": f'Responder "{query}" publicamente gera mais contatos qualificados do que um conteúdo genérico (hipótese a testar).',
            "metric": "Cliques no CTA principal" if intent == "transacional" else "Visitas à página",
            "window_days": 7,
        },
        "validity": {"identified_at": _iso(captured), "valid_until": None, "note": "Dúvida recorrente (evergreen). Reavaliar a cada 30 dias."},
        "caveat": "Autocomplete indica buscas frequentes, não volume nem intenção de compra individual.",
    }


def _card_news(it: Dict[str, Any], matched: List[str], niche: str, captured: datetime) -> Dict[str, Any]:
    published = it["published"] or captured
    return {
        "happened": it["title"],
        "evidence": {
            "source": it["source"],
            "url": it["url"],
            "captured_at": _iso(captured),
            "published_at": _iso(it["published"]),
            "detail": "Matéria jornalística indexada pelo Google Notícias nos últimos 7 dias.",
            "detail_url": None,
        },
        "why_it_matters": (
            f"Relaciona-se a termos do seu negócio ({', '.join(matched)})." if matched
            else f"Contexto geral do setor de {niche}; relação direta com a sua oferta não identificada."
        ),
        "opportunity": "Comentar a notícia sob a ótica do seu método, com opinião própria — sem reproduzir a matéria.",
        "content_angles": [
            {"format": "Carrossel 6 telas", "objective": "Gerar confiança",
             "hook": "Saiu esta notícia no setor. O que ela significa, na prática, para quem vai contratar?"},
            {"format": "Reels 30–45s", "objective": "Ser descoberto",
             "hook": "Você viu a notícia? Aqui está o que eu observaria antes de tomar uma decisão."},
            {"format": "Story + link da matéria", "objective": "Desenvolver relacionamento",
             "hook": "Notícia da semana no nosso setor e a minha leitura em 3 linhas."},
        ],
        "next_action": {
            "steps": [
                "Ler a matéria completa na fonte original.",
                "Escrever 3 linhas com a sua opinião e um exemplo do seu trabalho.",
                "Publicar citando a fonte e direcionar para a página.",
            ],
            "estimated_minutes": 20,
            "cta": "Ver como aplico isso nos meus projetos (link da página).",
        },
        "experiment": {
            "hypothesis": "Uma leitura autoral de uma notícia do setor aumenta salvamentos e visitas qualificadas (hipótese a testar).",
            "metric": "Visitas à página com UTM do conteúdo",
            "window_days": 5,
        },
        "validity": _validity(published, 72),
        "caveat": "Notícia indica contexto, não demanda. Cite sempre a fonte original e não copie o texto.",
    }


# --------------------------------------------------------------------------- montagem dos sinais por aba
def _trend_signals(profile: Dict[str, Any], force: bool) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    meta = {"id": "google_trends_br", "name": "Google Trends — Em alta no Brasil", "url": TRENDS_PAGE,
            "kind": "emergente", "status": "ok", "count": 0, "fetched_at": None, "error": None,
            "notice": "Tendências nacionais gerais; a aderência ao seu nicho é calculada pelo Marco Zero."}
    try:
        raw, _ = _cached("trends:BR", _fetch_trends, force)
    except Exception as exc:
        meta.update(status="error", error=str(exc)[:160])
        return [], meta
    captured = _now()
    out = []
    for it in raw:
        text = " ".join([it["title"]] + [n["title"] for n in it["news"]])
        matched = _match_terms(text, profile)
        fit = _fit_from_matches(len(matched), none_value=10)
        age_h = (captured - it["published"]).total_seconds() / 3600 if it["published"] else None
        fresh = _freshness(age_h, [(3, 100), (12, 80), (24, 60)], 30)
        rel = round(0.65 * fit + 0.35 * fresh)
        out.append({
            "id": _sid("trend", it["title"]), "kind": "trend", "title": it["title"], "fit": fit,
            "relevance": rel, "verdict": _verdict(rel, fit), "confidence": "medium" if len(matched) >= 2 else "low",
            "traffic": it["traffic"], "traffic_raw": it["traffic_raw"], "matched_terms": matched,
            "tag": "Emergente" if matched else "Tendência geral",
            "breakdown": [{"label": "Afinidade com o negócio", "weight": 65, "value": fit},
                          {"label": "Atualidade do sinal", "weight": 35, "value": fresh}],
            "card": _card_trend(it, matched, profile["niche"], captured),
        })
    out.sort(key=lambda s: s["relevance"], reverse=True)
    meta.update(count=len(raw), fetched_at=_iso(captured))
    return out, meta


def _seo_signals(profile: Dict[str, Any], force: bool) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    meta = {"id": "google_autocomplete", "name": "Google Autocomplete (pt-BR)", "url": "https://www.google.com",
            "kind": "recorrente", "status": "ok", "count": 0, "fetched_at": None, "error": None,
            "notice": "Mostra buscas frequentes, não o volume. Dúvidas recorrentes, não picos."}
    modifiers = ["como", "quanto custa", "melhor", "vale a pena", "preço", "o que é"]
    queries: List[Tuple[str, str]] = []
    for seed, origin in profile["seeds"]:
        for m in modifiers:
            queries.append((f"{m} {seed}", origin))

    def load(q: str) -> List[str]:
        try:
            res, _ = _cached(f"suggest:{_norm(q)}", lambda: _fetch_suggest(q), force)
            return res
        except Exception:
            return []

    try:
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(lambda qo: (qo, load(qo[0])), queries))
    except Exception as exc:
        meta.update(status="error", error=str(exc)[:160])
        return [], meta

    captured = _now()
    seen, out = set(), []
    for (q, origin), sugg in results:
        for s in sugg:
            key = _norm(s)
            if key in seen or key == _norm(q) or len(s) < 10:
                continue
            seen.add(key)
            intent = _intent(s)
            matched = _match_terms(s, profile)
            fit = _fit_from_matches(len(matched), none_value=20)
            intent_score = _INTENT_SCORE[intent]
            rel = round(0.7 * fit + 0.3 * intent_score)
            out.append({
                "id": _sid("seo", s), "kind": "seo", "title": s, "fit": fit, "relevance": rel,
                "verdict": _verdict(rel, fit),
                "confidence": "medium" if len(matched) >= 2 else "low", "intent": intent, "tag": _INTENT_LABEL[intent],
                "matched_terms": matched,
                "breakdown": [{"label": "Afinidade com o negócio", "weight": 70, "value": fit},
                              {"label": "Intenção da busca", "weight": 30, "value": intent_score}],
                "card": _card_seo(s, intent, origin, captured),
            })
    out.sort(key=lambda s: s["relevance"], reverse=True)
    meta.update(count=len(out), fetched_at=_iso(captured))
    if not out and meta["status"] == "ok":
        meta.update(status="empty")
    return out, meta


def _news_signals(profile: Dict[str, Any], force: bool) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    meta = {"id": "google_news", "name": "Google Notícias (7 dias)", "url": "https://news.google.com",
            "kind": "contexto", "status": "ok", "count": 0, "fetched_at": None, "error": None,
            "notice": "Matérias de terceiros: sempre cite a fonte original e não copie o texto."}
    # Palavra-chave de um só termo é ambígua em notícias: qualifica com o nicho para evitar ruído.
    queries = []
    for seed, _ in profile["seeds"][:3]:
        q = seed if len(tokens_of(seed)) > 1 else f'{seed} {profile["niche"]}'
        if q not in queries:
            queries.append(q)
    queries = queries[:2]
    raw: List[Dict[str, Any]] = []
    errors = 0
    for q in queries:
        try:
            res, _ = _cached(f"news:{_norm(q)}", lambda q=q: _fetch_news(q), force)
            raw.extend(res)
        except Exception:
            errors += 1
    if errors == len(queries):
        meta.update(status="error", error="Falha ao consultar a fonte.")
        return [], meta
    captured = _now()
    seen, out = set(), []
    for it in raw:
        key = _norm(it["title"])
        if not it["title"] or key in seen:
            continue
        seen.add(key)
        matched = _match_terms(it["title"], profile)
        n = len(matched)
        fit = _fit_from_matches(n, none_value=15, single_value=35)
        age_h = (captured - it["published"]).total_seconds() / 3600 if it["published"] else None
        fresh = _freshness(age_h, [(12, 100), (48, 85), (96, 65), (168, 45)], 25)
        rel = round(0.6 * fit + 0.4 * fresh)
        out.append({
            "id": _sid("news", it["title"]), "kind": "news", "title": it["title"], "fit": fit, "relevance": rel,
            "verdict": _verdict(rel, fit), "confidence": "medium" if n >= 2 else "low", "matched_terms": matched,
            "source_name": it["source"], "published_at": _iso(it["published"]), "url": it["url"], "tag": "Matéria",
            "breakdown": [{"label": "Afinidade com o negócio", "weight": 60, "value": fit},
                          {"label": "Atualidade da matéria", "weight": 40, "value": fresh}],
            "card": _card_news(it, matched, profile["niche"], captured),
        })
    out.sort(key=lambda s: s["relevance"], reverse=True)
    meta.update(count=len(out), fetched_at=_iso(captured))
    if not out:
        meta.update(status="empty")
    return out, meta


def _creator_pieces(tabs: Dict[str, List[Dict[str, Any]]], niche: str) -> List[Dict[str, Any]]:
    """Transforma os melhores sinais em peças executáveis (Briefing §5 - Módulo 4). Determinístico e rastreável."""
    pool: List[Dict[str, Any]] = []
    for kind in ("trends", "seo", "news"):
        eligible = [s for s in tabs.get(kind, []) if s["verdict"] != "ignorar" and s["card"]["content_angles"]]
        pool.extend(eligible[:2])
    pool.sort(key=lambda s: s["relevance"], reverse=True)

    pieces = []
    for s in pool[:6]:
        card = s["card"]
        angles = card["content_angles"]
        primary = angles[0]
        intent = s.get("intent")
        objective = ("Estimular uma ação" if intent == "transacional" else primary["objective"])
        pieces.append({
            "id": f'piece-{s["id"]}',
            "signal": {"id": s["id"], "kind": s["kind"], "title": s["title"], "relevance": s["relevance"]},
            "objective": objective,
            "format": primary["format"],
            "hooks": [a["hook"] for a in angles],
            "structure": [
                "Abertura (0–3s): use o gancho escolhido, direto ao ponto.",
                "Desenvolvimento: 3 pontos objetivos, com a sua forma de trabalhar como exemplo.",
                "Prova: um caso real autorizado ou um bastidor do seu processo (não invente números).",
                f'Chamada para ação: {card["next_action"]["cta"] or "Convite para conversar."}',
            ],
            "visual_direction": "Fundo limpo, paleta e tipografia da marca, legenda curta e legível no celular.",
            "caption_seed": f'{primary["hook"]} Link da página na bio.',
            "hypothesis": card["experiment"]["hypothesis"],
            "metric": card["experiment"]["metric"],
            "estimated_minutes": card["next_action"]["estimated_minutes"] or 25,
            "validity": card["validity"],
            "confidence": "hypothesis",
        })
    return pieces


# --------------------------------------------------------------------------- API do módulo
def collect(profile: Dict[str, Any], force: bool = False, per_tab: int = 8) -> Dict[str, Any]:
    with ThreadPoolExecutor(max_workers=3) as pool:
        f_trends = pool.submit(_trend_signals, profile, force)
        f_seo = pool.submit(_seo_signals, profile, force)
        f_news = pool.submit(_news_signals, profile, force)
        trends, m_trends = f_trends.result()
        seo, m_seo = f_seo.result()
        news, m_news = f_news.result()

    def trim(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        keep = [s for s in items if s["verdict"] != "ignorar"][:per_tab]
        ignored = [s for s in items if s["verdict"] == "ignorar"]
        keep += ignored[: max(0, 3 if not keep else 1)]
        return keep

    tabs = {"trends": trim(trends), "seo": trim(seo), "news": trim(news)}
    tabs["creator"] = _creator_pieces(tabs, profile["niche"])

    return {
        "generated_at": _iso(_now()),
        "scoring_version": SCORING_VERSION,
        "profile": {"niche": profile["niche"], "seeds": [s for s, _ in profile["seeds"]],
                    "keywords": profile["keywords"], "has_specific_niche": profile["has_specific_niche"]},
        "sources": [m_trends, m_seo, m_news],
        "tabs": tabs,
        "totals": {"trends": len(trends), "seo": len(seo), "news": len(news)},
        "notices": [
            "Interesse de busca não equivale a intenção de compra.",
            "Anúncio ou matéria observada não revela investimento, vendas ou retorno.",
            "O índice do Radar é um modelo do Marco Zero (heurístico) e será calibrado com os resultados reais.",
            "Todas as propostas são hipóteses a testar, não promessas de alcance ou venda.",
        ],
    }
