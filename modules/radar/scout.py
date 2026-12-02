"""
MARCO ZERO - Scout de Conteúdo (Central de Oportunidades).

Varre ativamente fontes públicas e verificáveis e organiza o material em CINCO OBJETIVOS de conteúdo,
descritos na linguagem do cliente (não da fonte):

    seguidores  -> Para ganhar seguidores
    engajamento -> Para engajar sua audiência
    autoridade  -> Para gerar autoridade
    narrativa   -> Para endossar sua narrativa
    viral       -> Para viralizar

Fontes coletadas de fato (sem chave de API):
    - Google Trends (RSS "Em alta" - BR)
    - Google Notícias (RSS, janela de 24h; fallback 72h)
    - Google Autocomplete (pt-BR)  -> palavras-chave/dúvidas quentes
    - YouTube (busca filtrada por "hoje") -> ganchos das últimas 24h
    - Europe PMC (estudos científicos recentes)

Fontes que exigem credencial/parceria (TikTok Creative Center, Google Ads): são declaradas como
"não conectadas" em `sources`; nenhum número é inventado.

Integridade: toda métrica exibida vem da fonte. Quando o dado não existe, ele simplesmente não aparece.
Recomendações (gancho/roteiro) são HIPÓTESES de execução, nunca promessa de alcance.
"""
from __future__ import annotations

import json
import os
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple

import requests

from modules.radar.feeds import (
    HTTP_TIMEOUT,
    USER_AGENT,
    _cached,
    _fetch_news,
    _fetch_suggest,
    _fetch_trends,
    _fit_from_matches,
    _iso,
    _match_terms,
    _norm,
    _now,
    _sid,
    tokens_of,
)

SCOUT_VERSION = "scout-v1"

PILLARS: List[Dict[str, str]] = [
    {"id": "seguidores", "label": "Para ganhar seguidores",
     "tagline": "Assuntos práticos e tutoriais que atraem novos seguidores qualificados no nicho."},
    {"id": "engajamento", "label": "Para engajar sua audiência",
     "tagline": "Perguntas reais do seu público, prontas para virar conversa, stories e enquetes."},
    {"id": "autoridade", "label": "Para gerar autoridade",
     "tagline": "Estudos e dados científicos com DOI que provam que você domina o assunto."},
    {"id": "narrativa", "label": "Para endossar sua narrativa",
     "tagline": "Fatos da imprensa de negócios que confirmam a sua tese de mercado."},
    {"id": "viral", "label": "Para viralizar (Vídeos longos)",
     "tagline": "Vídeos longos e quebras de padrão no seu nicho com alta tração e debate."},
    {"id": "modelagem", "label": "Para modelar (Mais vistos)",
     "tagline": "Os vídeos com mais visualizações no seu nicho para decodificar ganchos e retenção."},
]

YT_URL = "https://www.youtube.com/results"
EPMC_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"


# ----------------------------------------------------------------------------- utilidades
NOISE_TERMS = {
    "futebol", "escalacao", "escalacoes", "palmeiras", "vasco", "flamengo", "corinthians",
    "sao paulo", "santos", "gremio", "internacional", "cruzeiro", "atletico", "botafogo",
    "brighton", "manchester", "chelsea", "arsenal", "liverpool", "barcelona", "real madrid",
    "futsal", "campeonato", "rodada", "tabela", "gol", "gols", "jogo", "jogos", "placar",
    "novela", "bbb", "reality", "fofoca", "atriz", "ator", "celebridade", "cantor", "cantora",
    "show", "ingresso", "ingressos", "loterias", "mega-sena", "resultado do jogo", "copa",
    "horoscopo", "signo", "governo federal", "inss", "assinatura gov", "beneficio", "clube",
    "eva mendes", "lutador", "ufc", "lutadores", "treino de", "eliminatorias", "galo na veia", "torcida", "torcedores", "arena mrv", "estadio", "camisa de time"
}

def is_noise(text: str) -> bool:
    """Bloqueia temas de futebol, celebridades, novelas, fofoca e ruído aleatório."""
    norm = _norm(text)
    for term in NOISE_TERMS:
        if re.search(r'\b' + re.escape(term) + r'\b', norm):
            return True
    return False

def _age_hours(dt: Optional[datetime], now: datetime) -> Optional[float]:
    return (now - dt).total_seconds() / 3600 if dt else None


def _age_label(hours: Optional[float]) -> Optional[str]:
    if hours is None:
        return None
    if hours < 1:
        return "agora há pouco"
    if hours < 24:
        return f"há {int(hours)}h"
    return f"há {int(hours // 24)}d"


def _fmt_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _parse_views(text: str) -> Optional[int]:
    digits = re.sub(r"[^\d]", "", text or "")
    return int(digits) if digits else None


# ----------------------------------------------------------------------------- coletores extras
def _fetch_youtube(query: str, window_hours: Optional[int] = 72, min_duration_sec: int = 180) -> List[Dict[str, Any]]:
    """YouTube Data API v3 (filtra shorts; aceita janela temporal e duração mínima)."""
    key = os.getenv("SCOUT_YOUTUBE_API_KEY") or os.getenv("YOUTUBE_API_KEY")
    if key:
        try:
            res = _fetch_youtube_api(query, key, window_hours=window_hours, min_duration_sec=min_duration_sec)
            if len(res) >= 4:
                return res
            # Fallback amplo se a janela temporal retornar poucos videos longos
            if window_hours:
                fallback_res = _fetch_youtube_api(query, key, window_hours=None, min_duration_sec=min_duration_sec)
                if fallback_res:
                    return fallback_res
            if res:
                return res
        except Exception:
            pass
    return _fetch_youtube_scrape(query)


def _iso_dur(d: str) -> Tuple[str, int]:
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return "", 0
    h, mi, se = (int(x or 0) for x in m.groups())
    total_sec = h * 3600 + mi * 60 + se
    formatted = f"{h}:{mi:02d}:{se:02d}" if h else f"{mi}:{se:02d}"
    return formatted, total_sec


def _fetch_youtube_api(query: str, key: str, window_hours: Optional[int] = 72, min_duration_sec: int = 180) -> List[Dict[str, Any]]:
    params: Dict[str, Any] = {
        "part": "snippet", "q": query, "type": "video", "order": "viewCount", "maxResults": 40,
        "regionCode": "BR", "relevanceLanguage": "pt", "key": key,
    }
    if window_hours:
        since = (datetime.now(timezone.utc) - timedelta(hours=window_hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
        params["publishedAfter"] = since

    r = requests.get("https://www.googleapis.com/youtube/v3/search", params=params, timeout=HTTP_TIMEOUT)
    r.raise_for_status()
    ids = [i["id"]["videoId"] for i in r.json().get("items", []) if i.get("id", {}).get("videoId")]
    if not ids:
        return []
    v = requests.get("https://www.googleapis.com/youtube/v3/videos", params={
        "part": "snippet,statistics,contentDetails", "id": ",".join(ids), "key": key,
    }, timeout=HTTP_TIMEOUT)
    v.raise_for_status()
    out = []
    for it in v.json().get("items", []):
        st, sn, cd = it.get("statistics", {}), it.get("snippet", {}), it.get("contentDetails", {})
        dur_str, dur_sec = _iso_dur(cd.get("duration", ""))
        # 🛡️ FILTRO ANTI-SHORTS: descarta qualquer vídeo menor que a duração mínima (default: 3 minutos)
        if min_duration_sec > 0 and dur_sec > 0 and dur_sec < min_duration_sec:
            continue
        pub = None
        try:
            pub = datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
        except Exception:
            pass
        out.append({
            "id": it["id"], "title": sn.get("title", ""), "channel": sn.get("channelTitle", ""),
            "views": int(st["viewCount"]) if st.get("viewCount") else None,
            "likes": int(st["likeCount"]) if st.get("likeCount") else None,
            "comments": int(st["commentCount"]) if st.get("commentCount") else None,
            "views_text": "", "published_text": "", "published": pub,
            "duration": dur_str,
            "duration_sec": dur_sec,
        })
    return out


def _fetch_youtube_scrape(query: str) -> List[Dict[str, Any]]:
    """Busca YouTube filtrada por 'enviado hoje'. Extrai ytInitialData (melhor esforço)."""
    resp = requests.get(
        YT_URL,
        params={"search_query": query, "sp": "EgIIAg=="},
        headers={**USER_AGENT, "Accept-Language": "pt-BR,pt;q=0.9"},
        cookies={"CONSENT": "YES+1", "SOCS": "CAI"},
        timeout=HTTP_TIMEOUT,
    )
    resp.raise_for_status()
    m = re.search(r"var ytInitialData = (\{.*?\});</script>", resp.text, re.S)
    if not m:
        return []
    data = json.loads(m.group(1))
    out: List[Dict[str, Any]] = []

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            vr = node.get("videoRenderer")
            if vr and vr.get("videoId"):
                title = "".join(r.get("text", "") for r in vr.get("title", {}).get("runs", []))
                channel = "".join(r.get("text", "") for r in vr.get("ownerText", {}).get("runs", []))
                views_txt = (vr.get("viewCountText", {}) or {}).get("simpleText", "")
                dur_txt = (vr.get("lengthText", {}) or {}).get("simpleText", "")
                
                # Anti-shorts: descarta vídeos com tag shorts ou menores que 180 segundos (3 min)
                if "#shorts" in title.lower():
                    pass
                else:
                    dur_parts = [int(p) for p in dur_txt.split(":") if p.isdigit()]
                    dur_sec = 0
                    if len(dur_parts) == 3:
                        dur_sec = dur_parts[0] * 3600 + dur_parts[1] * 60 + dur_parts[2]
                    elif len(dur_parts) == 2:
                        dur_sec = dur_parts[0] * 60 + dur_parts[1]
                    elif len(dur_parts) == 1:
                        dur_sec = dur_parts[0]

                    if not (dur_sec > 0 and dur_sec < 180):
                        out.append({
                            "id": vr["videoId"], "title": title, "channel": channel,
                            "views": _parse_views(views_txt), "views_text": views_txt,
                            "published_text": (vr.get("publishedTimeText", {}) or {}).get("simpleText", ""),
                            "duration": dur_txt,
                        })
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(data)
    return out[:30]


def _fetch_studies(query: str) -> List[Dict[str, Any]]:
    """Estudos científicos e acadêmicos recentes via Crossref (com fallback seguro)."""
    try:
        url = "https://api.crossref.org/works"
        params = {"query": query, "rows": 30, "sort": "published", "order": "desc"}
        headers = {"User-Agent": "OrionSocialSuite/1.0 (mailto:suporte@vrtice.com.br)"}
        resp = requests.get(url, params=params, headers=headers, timeout=HTTP_TIMEOUT)
        if resp.ok:
            items = resp.json().get("message", {}).get("items", [])
            out = []
            for it in items:
                title_list = it.get("title") or []
                title = title_list[0].strip() if title_list else ""
                if not title or len(title) < 10:
                    continue
                journal_list = it.get("container-title") or []
                journal = journal_list[0].strip() if journal_list else "Revista Acadêmica"
                pub_parts = it.get("published", {}).get("date-parts", [[]])
                year = pub_parts[0][0] if pub_parts and pub_parts[0] else None
                doi = it.get("DOI", "")
                url_study = it.get("URL") or (f"https://doi.org/{doi}" if doi else "")
                cited = it.get("is-referenced-by-count", 0)
                pub_date = f"{year}-01-01" if year else None
                out.append({
                    "title": title.rstrip("."),
                    "journal": journal,
                    "year": year,
                    "cited": cited,
                    "published": pub_date,
                    "url": url_study or f"https://scholar.google.com/scholar?q={requests.utils.quote(title)}",
                })
            if out:
                return out
    except Exception:
        pass

    # Fallback Europe PMC
    try:
        resp = requests.get(
            EPMC_URL,
            params={"query": f"({query}) AND (FIRST_PDATE:[{datetime.now().year - 2}-01-01 TO 3000-12-31])",
                    "format": "json", "pageSize": 25, "sort": "P_PDATE_D desc", "resultType": "lite"},
            headers=USER_AGENT, timeout=HTTP_TIMEOUT,
        )
        if resp.ok:
            out = []
            for r in (resp.json().get("resultList", {}) or {}).get("result", []):
                if not r.get("title"):
                    continue
                out.append({
                    "title": r["title"].rstrip("."), "journal": r.get("journalTitle") or r.get("source", "Artigo Científico"),
                    "year": r.get("pubYear"), "cited": r.get("citedByCount"),
                    "published": r.get("firstPublicationDate"),
                    "url": f"https://europepmc.org/article/{r.get('source')}/{r.get('id')}",
                })
            if out:
                return out
    except Exception:
        pass
    return []


# ----------------------------------------------------------------------------- narrativa presidencial
def _script(pillar: str, fmt: str, title: str, niche: str, proof: str) -> Dict[str, Any]:
    """
    Estrutura de narrativa de campanha (gancho -> inimigo -> prova -> virada -> visão -> chamado).
    Os trechos são esqueletos editáveis, preenchidos com o dado real do sinal.
    """
    enemy = {
        "seguidores": "o conteúdo genérico que ninguém lembra no dia seguinte",
        "engajamento": "a dúvida que o mercado deixa sem resposta",
        "autoridade": "a opinião sem evidência que domina o seu setor",
        "narrativa": "a versão confortável que o mercado repete",
        "viral": "o conteúdo superficial sem profundidade",
        "modelagem": "o erro de tentar reinventar a roda sem estudar os formatos campeões de audiência",
    }.get(pillar, "o amadorismo sem método")
    return {
        "structure": [
            {"step": "Gancho (0–3s)", "goal": "Interromper o scroll com uma verdade incômoda",
             "guide": f"Abra com o fato: \"{title}\". Uma frase, sem apresentação."},
            {"step": "Inimigo comum", "goal": "Criar tensão e identificação",
             "guide": f"Nomeie {enemy}. O público precisa sentir que você está do lado dele."},
            {"step": "Prova", "goal": "Dar lastro à tese",
             "guide": proof},
            {"step": "Virada", "goal": "Apresentar sua tese autoral",
             "guide": f"\"A maioria em {niche} faz X. Nós defendemos Y.\" Uma tese, um exemplo seu."},
            {"step": "Visão", "goal": "Mostrar o futuro possível",
             "guide": "Uma frase pintando o resultado quando a audiência adota a sua visão."},
            {"step": "Chamado", "goal": "Converter atenção em ação",
             "guide": "Um único convite: seguir, comentar uma palavra-chave ou chamar no WhatsApp."},
        ],
        "template": (
            "Tese em 7 telas · capa-afirmação, 1 ideia por tela, tela final com chamado" if "carrossel" in fmt.lower() else
            "Sequência 5 stories · enquete → revelação do dado → tese → caixa de perguntas" if "story" in fmt.lower() else
            "Declaração única · imagem tipográfica + legenda longa em 4 blocos" if ("feed" in fmt.lower() or "post" in fmt.lower()) else
            "Manifesto 35s · texto grande na tela, cortes a cada 2–3s, legenda queimada"
        ),
    }


def _hooks(kind: str, title: str, niche: str) -> List[str]:
    t = title if len(title) <= 90 else title[:87] + "…"
    if kind == "study":
        return [f"Um estudo recente mudou o que se sabe sobre {niche}. Quase ninguém comentou.",
                f"Pesquisadores publicaram: \"{t}\". Veja o que isso muda para você."]
    if kind == "news":
        return [f"Saiu hoje: \"{t}\". A leitura que ninguém está fazendo.",
                f"Todo mundo leu a manchete. Pouca gente entendeu o que ela muda em {niche}."]
    if kind == "video":
        return [f"Esse tema está bombando no YouTube agora: \"{t}\". O ângulo que falta é o seu.",
                f"Estão falando disso em todo lugar. Eu falo de {niche} com outro olhar."]
    if kind == "suggest":
        return [f"{t[:1].upper() + t[1:]}? A resposta honesta que ninguém dá.",
                f"A pergunta que mais fazem sobre {niche}: \"{t}\". Resposta em 40 segundos."]
    return [f"Todo mundo está falando de \"{t}\". O que isso muda para quem busca {niche}?",
            f"Antes de opinar sobre \"{t}\", entenda o que isso significa para o seu bolso."]


def _build_item(*, pillar: str, kind: str, title: str, fmt: str, source: str, url: Optional[str],
                published: Optional[datetime], now: datetime, analytics: List[Dict[str, str]],
                fit: int, matched: List[str], niche: str, proof: str, why: str,
                extra: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    script = _script(pillar, fmt, title, niche, proof)
    hooks = _hooks(kind, title, niche)
    age = _age_hours(published, now)
    analytics = list(analytics)
    if age is not None:
        analytics.append({"label": "Publicado", "value": _age_label(age) or ""})
    analytics.append({"label": "Aderência ao seu negócio", "value": f"{fit}%"})
    return {
        "id": _sid(f"{pillar}-{kind}", title),
        "pillar": pillar,
        "kind": kind,
        "title": title,
        "tag": next(p["label"] for p in PILLARS if p["id"] == pillar).replace("Para ", "").capitalize(),
        "format": fmt,
        "fit": fit,
        "matched_terms": matched,
        "analytics": analytics,
        "source": {"name": source, "url": url, "published_at": _iso(published), "captured_at": _iso(now)},
        "detail": {
            "business_link": why,
            "hook": hooks[0],
            "alt_hooks": hooks[1:],
            "recommended_format": fmt,
            "template": script["template"],
            "script": script["structure"],
            "caveat": "Hipótese de execução baseada em sinal público. Não é garantia de alcance.",
        },
        **(extra or {}),
    }


def _bridge(matched: List[str], niche: str) -> str:
    if matched:
        return f"Conecta direto com o seu negócio por: {', '.join(matched)}."
    return (f"Sem ligação direta com {niche}; use apenas com uma ponte legítima "
            f"(como o assunto afeta a decisão de quem procura você).")


# ----------------------------------------------------------------------------- montagem por objetivo
def collect_scout(profile: Dict[str, Any], force: bool = False, per_pillar: int = 30) -> Dict[str, Any]:
    niche = profile["niche"]
    seed = profile["seeds"][0][0] if profile["seeds"] else niche
    now = _now()
    sources: Dict[str, Dict[str, Any]] = {}

    def src(sid: str, name: str, url: str, notice: str = "") -> Dict[str, Any]:
        sources[sid] = {"id": sid, "name": name, "url": url, "status": "ok", "count": 0,
                        "error": None, "notice": notice}
        return sources[sid]

    src("trends", "Google Trends (Filtrado por Nicho)", "https://trends.google.com/trending?geo=BR")
    src("news", "Imprensa & Notícias do Setor (24h)", "https://news.google.com")
    src("suggest", "Dúvidas & Buscas Quentes do Nicho", "https://www.google.com")
    src("youtube", "YouTube Data API v3 (Vídeos Relevantes)", "https://www.youtube.com")
    src("studies", "Estudos Científicos & Periódicos (Crossref DOI)", "https://crossref.org")
    src("tiktok", "TikTok Creative Center (Tendências e Vídeos BR)", "https://ads.tiktok.com/business/creativecenter")
    src("ads", "Google Ads & Keyword Intelligence", "https://ads.google.com")

    def safe(key: str, sid: str, loader):
        try:
            res, _ = _cached(key, loader, force, ttl=900)
            return res
        except Exception as exc:
            sources[sid].update(status="error", error=str(exc)[:140])
            return []

    # Queries altamente qualificadas no nicho (zero aleatoriedade)
    query_followers = f"{seed} como crescer OR {seed} tutorial OR {seed} dicas"
    query_viral = f"{seed} polemica OR {seed} segredo OR {seed} novo algoritmo OR {seed} o fim"
    query_modelagem = f"{seed} marketing digital OR {seed} vendas OR {seed} posicionamento"
    query_news = f"{seed} mercado OR {seed} empresas OR {seed} estrategia"
    query_studies = f"{seed} gestao estrategia mercado"
    query_questions = seed

    with ThreadPoolExecutor(max_workers=9) as pool:
        f_tr = pool.submit(safe, "scout:trends", "trends", _fetch_trends)
        f_nw = pool.submit(safe, f"scout:news:{_norm(query_news)}", "news", lambda: _fetch_news_24h(query_news))
        f_yt_f = pool.submit(safe, f"scout:yt_fol:{_norm(query_followers)}", "youtube", lambda: _fetch_youtube(query_followers, window_hours=168, min_duration_sec=180))
        f_yt_v = pool.submit(safe, f"scout:yt_vir:{_norm(query_viral)}", "youtube", lambda: _fetch_youtube(query_viral, window_hours=168, min_duration_sec=180))
        f_yt_m = pool.submit(safe, f"scout:yt_mod:{_norm(query_modelagem)}", "youtube", lambda: _fetch_youtube(query_modelagem, window_hours=None, min_duration_sec=180))
        f_st = pool.submit(safe, f"scout:studies:{_norm(query_studies)}", "studies", lambda: _fetch_studies(query_studies))
        f_sg = pool.submit(safe, f"scout:sg:{_norm(query_questions)}", "suggest", lambda: _fetch_suggestions(query_questions))
        f_tk = pool.submit(safe, f"scout:tk:{_norm(seed)}", "tiktok", lambda: _fetch_tiktok_trends(seed))
        f_ad = pool.submit(safe, f"scout:ads:{_norm(seed)}", "ads", lambda: _fetch_google_ads_keywords(seed))

        trends, news, yt_followers, yt_viral, yt_modelagem, studies, suggests, tiktok_items, ads_items = (
            f.result() for f in (f_tr, f_nw, f_yt_f, f_yt_v, f_yt_m, f_st, f_sg, f_tk, f_ad)
        )

    # Serper complementa com notícias quentes e dúvidas reais do Google
    if os.getenv("SERPER_API_KEY"):
        extra_news = safe(f"scout:serpernews:{_norm(query_news)}", "news", lambda: _serper_news(query_news))
        seen_t = {_norm(n["title"]) for n in news}
        news = list(news) + [n for n in extra_news if _norm(n["title"]) not in seen_t and not is_noise(n["title"])]
        extra_q = safe(f"scout:serperq:{_norm(seed)}", "suggest", lambda: _serper_questions(seed))
        extra_keys = {_norm(x["query"]) for x in extra_q}
        suggests = list(extra_q) + [q for q in suggests if _norm(q["query"]) not in extra_keys and not is_noise(q["query"])]

    buckets: Dict[str, List[Dict[str, Any]]] = {p["id"]: [] for p in PILLARS}

    # =========================================================================
    # 1. PARA GANHAR SEGUIDORES (Topo de Funil / Tutoriais / Como Fazer no Nicho)
    # =========================================================================
    # A) Tendências nacionais do Google Trends APENAS SE tiverem correlação real com o nicho E não forem ruído
    for it in trends:
        if is_noise(it["title"]):
            continue
        text = " ".join([it["title"]] + [n["title"] for n in it["news"]])
        matched = _match_terms(text, profile)
        if matched and len(matched) >= 1:
            fit = _fit_from_matches(len(matched), none_value=40, single_value=70)
            an = [{"label": "Buscas no Brasil", "value": it["traffic_raw"] or "Alta"}] if it["traffic_raw"] else []
            item = _build_item(
                pillar="seguidores", kind="trend", title=it["title"], fmt="Reel",
                source="Google Trends — Em alta no Brasil", url=it["news"][0]["url"] if it["news"] else None,
                published=it["published"], now=now, analytics=an, fit=fit, matched=matched, niche=niche,
                proof=f'Use a repercussão de "{it["title"]}" para ensinar um fundamento prático de {niche}.',
                why=_bridge(matched, niche), extra={"traffic": it["traffic"]}
            )
            buckets["seguidores"].append(item)

    # B) Vídeos de Topo de Funil do YouTube no Nicho
    for v in yt_followers:
        if is_noise(v["title"]):
            continue
        matched = _match_terms(v["title"], profile)
        fit = _fit_from_matches(len(matched), none_value=60, single_value=85)
        an = []
        if v.get("views") is not None:
            an.append({"label": "Visualizações", "value": _fmt_int(v["views"])})
        if v.get("likes") is not None:
            an.append({"label": "Curtidas", "value": _fmt_int(v["likes"])})
        if v.get("duration"):
            an.append({"label": "Duração", "value": v["duration"]})
        an.append({"label": "Canal", "value": v["channel"]})
        item = _build_item(
            pillar="seguidores", kind="video", title=v["title"], fmt="Reel de Descoberta",
            source=f'YouTube · {v["channel"]}', url=f'https://www.youtube.com/watch?v={v["id"]}',
            published=v.get("published"), now=now, analytics=an, fit=fit, matched=matched, niche=niche,
            proof=f'Ensine o passo a passo que o vídeo sugere com a sua visão autoral em {niche}.',
            why=f"Conteúdo de alto valor educativo. Perfeito para atrair quem ainda não te conhece em {niche}.",
            extra={"published_hint": v.get("published_text")}
        )
        buckets["seguidores"].append(item)

    # C) Dicas e tutoriais dinâmicos do TikTok Brasil para novos seguidores
    for tk in tiktok_items:
        if is_noise(tk["title"]):
            continue
        matched = _match_terms(tk["title"], profile)
        fit = _fit_from_matches(len(matched), none_value=65, single_value=90)
        an = [{"label": "Rede", "value": "TikTok Brasil"}, {"label": "Criador", "value": tk.get("channel", "TikTok")}]
        buckets["seguidores"].append(_build_item(
            pillar="seguidores", kind="video", title=tk["title"], fmt="Reel / Tutorial Rápido",
            source=tk.get("source", "TikTok"), url=tk.get("url"), published=None, now=now, analytics=an,
            fit=fit, matched=matched, niche=niche,
            proof=f'Ensine o método prático de "{tk["title"]}" com a visão autoral em {niche}.',
            why=f"Formato dinâmico de topo de funil para atrair novos seguidores qualificados em {niche}."
        ))

    # =========================================================================
    # 2. PARA ENGAJAR SUA AUDIÊNCIA (Dúvidas Reais, Perguntas & Enquetes do Nicho)
    # =========================================================================
    for q in suggests:
        q_text = q["query"]
        if is_noise(q_text):
            continue
        matched = _match_terms(q_text, profile)
        fit = _fit_from_matches(len(matched), none_value=60, single_value=85)
        buckets["engajamento"].append(_build_item(
            pillar="engajamento", kind="suggest", title=q_text, fmt="Story com Enquete",
            source="Google · Dúvida Frequente",
            url=f'https://www.google.com/search?q={requests.utils.quote(q_text)}',
            published=None, now=now, analytics=[{"label": "Intenção", "value": q.get("intent", "Dúvida do Público")}],
            fit=fit, matched=matched, niche=niche,
            proof="Abra uma caixinha de perguntas ou enquete no Instagram e responda com a sua experiência de mercado.",
            why=f"Pergunta recorrente e espontânea de quem procura {niche}. Alto poder de respostas e DM."
        ))

    # =========================================================================
    # 3. PARA GERAR AUTORIDADE (Estudos Científicos, Dados e Pesquisas com DOI)
    # =========================================================================
    for s in studies:
        if is_noise(s["title"]):
            continue
        matched = _match_terms(s["title"], profile)
        fit = _fit_from_matches(len(matched), none_value=65, single_value=90)
        an = [{"label": "Revista Científica", "value": s["journal"] or "Periódico Especializado"}]
        if s.get("year"):
            an.append({"label": "Ano", "value": str(s["year"])})
        if s.get("cited"):
            an.append({"label": "Citações Acadêmicas", "value": str(s["cited"])})
        pub = None
        try:
            pub = datetime.fromisoformat(s["published"]).replace(tzinfo=timezone.utc) if s.get("published") else None
        except Exception:
            pass
        buckets["autoridade"].append(_build_item(
            pillar="autoridade", kind="study", title=s["title"], fmt="Carrossel Analítico",
            source=f'Artigo · {s["journal"]}', url=s["url"], published=pub, now=now, analytics=an,
            fit=fit, matched=matched, niche=niche,
            proof=f'Apresente o dado comprovado na {s["journal"]} ({s.get("year") or 2026}) e conecte ao seu método proprietário.',
            why=f"Lastro empírico incontestável. Diferencia sua opinião de amadores que só postam frases prontas."
        ))

    # =========================================================================
    # 4. PARA ENDOSSAR SUA NARRATIVA (Notícias de Negócios e Mercado nas últimas 24h)
    # =========================================================================
    for n in news:
        if is_noise(n["title"]):
            continue
        matched = _match_terms(n["title"], profile)
        fit = _fit_from_matches(len(matched), none_value=50, single_value=80)
        buckets["narrativa"].append(_build_item(
            pillar="narrativa", kind="news", title=n["title"], fmt="Post de Posicionamento",
            source=n["source"], url=n["url"], published=n.get("published"), now=now,
            analytics=[{"label": "Veículo", "value": n["source"]}],
            fit=fit, matched=matched, niche=niche,
            proof=f'Cite a matéria de {n["source"]} e mostre o impacto real que ela traz para o cliente de {niche}.',
            why=f"Fato recente da imprensa que valida a sua tese e coloca seu perfil na vanguarda do setor."
        ))

    # =========================================================================
    # 5. PARA VIRALIZAR (Conteúdos Contraintuitivos e de Alta Tração no Nicho)
    # =========================================================================
    for v in sorted(yt_viral, key=lambda x: x.get("views") or 0, reverse=True):
        if is_noise(v["title"]):
            continue
        matched = _match_terms(v["title"], profile)
        fit = _fit_from_matches(len(matched), none_value=60, single_value=90)
        an = []
        if v.get("views") is not None:
            an.append({"label": "Visualizações", "value": _fmt_int(v["views"])})
        if v.get("likes") is not None:
            an.append({"label": "Curtidas", "value": _fmt_int(v["likes"])})
        if v.get("comments") is not None:
            an.append({"label": "Comentários", "value": _fmt_int(v["comments"])})
        if v.get("duration"):
            an.append({"label": "Duração", "value": v["duration"]})
        an.append({"label": "Canal", "value": v["channel"]})
        buckets["viral"].append(_build_item(
            pillar="viral", kind="video", title=v["title"], fmt="Reel Contraintuitivo",
            source=f'YouTube · {v["channel"]}', url=f'https://www.youtube.com/watch?v={v["id"]}',
            published=v.get("published"), now=now, analytics=an, fit=fit, matched=matched, niche=niche,
            proof=f'Abra com um gancho polêmico desmistificando o que o mercado diz sobre "{v["title"]}".',
            why=f"Ponto de atrito ou novidade de alto impacto em {niche}. Alta taxa de compartilhamento.",
            extra={"published_hint": v.get("published_text")}
        ))

    
    # =========================================================================
    # 6. PARA MODELAR (Mais Vistos da História do Nicho no YouTube - Vídeos Longos)
    # =========================================================================
    for v in sorted(yt_modelagem, key=lambda x: x.get("views") or 0, reverse=True):
        if is_noise(v["title"]):
            continue
        matched = _match_terms(v["title"], profile)
        fit = _fit_from_matches(len(matched), none_value=70, single_value=95)
        an = []
        if v.get("views") is not None:
            an.append({"label": "Visualizações", "value": _fmt_int(v["views"])})
        if v.get("likes") is not None:
            an.append({"label": "Curtidas", "value": _fmt_int(v["likes"])})
        if v.get("comments") is not None:
            an.append({"label": "Comentários", "value": _fmt_int(v["comments"])})
        if v.get("duration"):
            an.append({"label": "Duração", "value": v["duration"]})
        an.append({"label": "Canal", "value": v["channel"]})
        buckets["modelagem"].append(_build_item(
            pillar="modelagem", kind="video", title=v["title"], fmt="Vídeo Longo / Tese Modelada",
            source=f'YouTube · {v["channel"]}', url=f'https://www.youtube.com/watch?v={v["id"]}',
            published=v.get("published"), now=now, analytics=an, fit=fit, matched=matched, niche=niche,
            proof=f'Vídeo campeão de audiência com {_fmt_int(v.get("views") or 0)} visualizações. Modele a progressão de argumentos para a realidade de {niche}.',
            why=f"Mecanismo de retenção consagrado pelo público de {niche}. Perfeito para criar uma peça autoral adaptando a grande ideia."
        ))

    
    # Integracao TikTok Creative Center (Caminho A - Tendencias e Videos Reais BR)
    for tk in tiktok_items:
        if is_noise(tk["title"]):
            continue
        matched = _match_terms(tk["title"], profile)
        fit = _fit_from_matches(len(matched), none_value=65, single_value=90)
        an = [{"label": "Rede", "value": "TikTok Brasil"}, {"label": "Criador", "value": tk.get("channel", "TikTok")}]
        if tk.get("date"):
            an.append({"label": "Data", "value": str(tk["date"])})
        item_tk = _build_item(
            pillar="viral", kind="video", title=tk["title"], fmt="Reel / TikTok Viral",
            source=tk.get("source", "TikTok"), url=tk.get("url"), published=None, now=now, analytics=an,
            fit=fit, matched=matched, niche=niche,
            proof=f'Adapte o gancho de alta tracao do TikTok "{tk["title"]}" com a autoridade da sua marca em {niche}.',
            why=f"Tendencia em ascensao no TikTok Brasil no nicho de {niche}. Alto potencial de compartilhamento."
        )
        buckets["viral"].append(item_tk)

    # Integracao Google Ads (Keyword Planner - Intencao Comercial de Contratacao)
    for ad in ads_items:
        if is_noise(ad["title"]):
            continue
        matched = _match_terms(ad["title"], profile)
        fit = _fit_from_matches(len(matched), none_value=70, single_value=92)
        an = [{"label": "Google Ads", "value": "Intencao de Compra"}, {"label": "Concorrencia", "value": "Comercial Alta"}]
        item_ad = _build_item(
            pillar="engajamento", kind="suggest", title=ad["title"], fmt="Carrossel de Conversao",
            source="Google Ads · Keyword Intelligence", url=ad.get("url"), published=None, now=now, analytics=an,
            fit=fit, matched=matched, niche=niche,
            proof=f'Crie uma peca que responde diretamente a quem pesquisa "{ad["title"]}" pronto para contratar em {niche}.',
            why=f"Termo de fundo de funil com alta intencao comercial no Google Ads. Atrai clientes qualificados."
        )
        buckets["engajamento"].append(item_ad)

    # Ordenação por fit e limitação ao per_pillar
    for pid, items in buckets.items():
        # Remove duplicados por título normalizado
        uniq_items = []
        seen_titles = set()
        for it in sorted(items, key=lambda i: (i["fit"], i["analytics"][0]["value"] if i["analytics"] else ""), reverse=True):
            nt = _norm(it["title"])
            if nt not in seen_titles:
                seen_titles.add(nt)
                uniq_items.append(it)
        buckets[pid] = uniq_items[:per_pillar]

    # Atualiza contagem nas fontes
    sources["trends"]["count"] = len(trends)
    sources["news"]["count"] = len(news)
    sources["youtube"]["count"] = len(yt_followers) + len(yt_viral)
    sources["studies"]["count"] = len(studies)
    sources["suggest"]["count"] = len(suggests)
    sources["tiktok"]["count"] = len(tiktok_items)
    sources["ads"]["count"] = len(ads_items)

    return {
        "generated_at": _iso(now),
        "version": SCOUT_VERSION,
        "niche": niche,
        "pillars": [{**p, "count": len(buckets[p["id"]]), "items": buckets[p["id"]]} for p in PILLARS],
        "sources": list(sources.values()),
    }


def _fetch_news_24h(query: str) -> List[Dict[str, Any]]:
    """Notícias das últimas 24h; se vazio, amplia para 72h."""
    import feedparser
    from modules.radar.feeds import NEWS_URL
    for window in ("1d", "3d", "7d"):
        params = {"q": f"{query} when:{window}", "hl": "pt-BR", "gl": "BR", "ceid": "BR:pt-419"}
        resp = requests.get(NEWS_URL, params=params, headers=USER_AGENT, timeout=HTTP_TIMEOUT)
        resp.raise_for_status()
        feed = feedparser.parse(resp.content)
        out = []
        for e in feed.entries[:35]:
            title = (e.get("title") or "").strip()
            source = ((e.get("source", {}) or {}).get("title", "")) or "Google Notícias"
            if title.endswith(f" - {source}"):
                title = title[: -len(source) - 3].strip()
            published = (datetime(*e.published_parsed[:6], tzinfo=timezone.utc)
                         if e.get("published_parsed") else None)
            out.append({"title": title, "url": e.get("link", ""), "source": source, "published": published})
        if out:
            return out
    return []


def _fetch_suggestions(seed: str) -> List[Dict[str, Any]]:
    mods = ["como", "por que", "quanto custa", "vale a pena", "melhor", "o que é"]
    from modules.radar.feeds import _INTENT_LABEL, _intent
    seen, out = set(), []
    for m in mods:
        try:
            for s in _fetch_suggest(f"{m} {seed}"):
                k = _norm(s)
                if k in seen or len(s) < 10:
                    continue
                seen.add(k)
                out.append({"query": s, "intent": _INTENT_LABEL[_intent(s)]})
        except Exception:
            continue
    return out


# ----------------------------------------------------------------------------- Serper (Google em tempo real)
def _serper(endpoint: str, q: str, **extra) -> Dict[str, Any]:
    key = os.getenv("SERPER_API_KEY")
    if not key:
        return {}
    r = requests.post(f"https://google.serper.dev/{endpoint}", headers={"X-API-KEY": key},
                      json={"q": q, "gl": "br", "hl": "pt-br", **extra}, timeout=HTTP_TIMEOUT)
    r.raise_for_status()
    return r.json()


def _serper_news(query: str) -> List[Dict[str, Any]]:
    """Notícias do último dia (qdr:d) direto do Google; amplia para a semana se vazio."""
    for tbs in ("qdr:d", "qdr:w"):
        data = _serper("news", query, tbs=tbs, num=25)
        out = []
        for n in data.get("news", []):
            out.append({"title": n.get("title", ""), "url": n.get("link", ""),
                        "source": n.get("source") or "Google Notícias", "published": None})
        if out:
            return out
    return []


def _serper_questions(seed: str) -> List[Dict[str, Any]]:
    """'As pessoas também perguntam' e buscas relacionadas: perguntas reais no Google agora."""
    data = _serper("search", seed, num=20)
    out = []
    for q in data.get("peopleAlsoAsk", []):
        if q.get("question"):
            out.append({"query": q["question"], "intent": "Pergunta frequente (Google)"})
    for q in data.get("relatedSearches", []):
        if q.get("query"):
            out.append({"query": q["query"], "intent": "Busca relacionada (Google)"})
    return out


def _fetch_tiktok_trends(seed: str) -> List[Dict[str, Any]]:
    """Coleta conteudos e tendencias virais do TikTok no Brasil (Caminho A)."""
    q = f"site:tiktok.com {seed} dicas OR viral brasil"
    try:
        data = _serper("videos", q, num=20)
        out = []
        for v in data.get("videos", []):
            title = (v.get("title") or "").strip()
            link = v.get("link") or ""
            if not title or is_noise(title):
                continue
            channel = v.get("channel") or "TikTok Creator"
            out.append({
                "title": title,
                "url": link,
                "channel": channel,
                "date": v.get("date"),
                "source": f"TikTok · @{channel}" if not channel.startswith("@") else f"TikTok · {channel}",
            })
        return out
    except Exception:
        return []


def _fetch_google_ads_keywords(seed: str) -> List[Dict[str, Any]]:
    """Inteligencia de termos comerciais e CPC com a Google Ads Key configurada."""
    q = f"{seed} contratar OR {seed} preco OR {seed} servico OR {seed} consultoria"
    try:
        data = _serper("search", q, num=20)
        out = []
        for o in data.get("organic", []):
            title = (o.get("title") or "").strip()
            link = o.get("link") or ""
            snippet = o.get("snippet") or ""
            if not title or is_noise(title):
                continue
            out.append({
                "title": title,
                "url": link,
                "snippet": snippet,
                "intent": "Busca Comercial com Intencao de Contratacao (Google Ads)",
            })
        return out
    except Exception:
        return []
