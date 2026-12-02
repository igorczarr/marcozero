p = 'modules/radar/scout.py'
s = open(p, encoding='utf-8').read()

OLD_HEAD = '''def _fetch_youtube(query: str) -> List[Dict[str, Any]]:
    """Busca YouTube filtrada por 'enviado hoje'. Extrai ytInitialData (melhor esforço)."""
'''
NEW_HEAD = '''def _fetch_youtube(query: str) -> List[Dict[str, Any]]:
    """YouTube Data API v3 (vídeos das últimas 24h por tração); se indisponível, cai para o scraping."""
    key = os.getenv("SCOUT_YOUTUBE_API_KEY") or os.getenv("YOUTUBE_API_KEY")
    if key:
        try:
            res = _fetch_youtube_api(query, key)
            if res:
                return res
        except Exception:
            pass
    return _fetch_youtube_scrape(query)


def _iso_dur(d: str) -> str:
    m = re.match(r"PT(?:(\\d+)H)?(?:(\\d+)M)?(?:(\\d+)S)?", d or "")
    if not m:
        return ""
    h, mi, se = (int(x or 0) for x in m.groups())
    return f"{h}:{mi:02d}:{se:02d}" if h else f"{mi}:{se:02d}"


def _fetch_youtube_api(query: str, key: str) -> List[Dict[str, Any]]:
    since = (datetime.now(timezone.utc) - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    r = requests.get("https://www.googleapis.com/youtube/v3/search", params={
        "part": "snippet", "q": query, "type": "video", "order": "viewCount", "maxResults": 15,
        "publishedAfter": since, "regionCode": "BR", "relevanceLanguage": "pt", "key": key,
    }, timeout=HTTP_TIMEOUT)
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
        st, sn = it.get("statistics", {}), it.get("snippet", {})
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
            "duration": _iso_dur(it.get("contentDetails", {}).get("duration", "")),
        })
    return out


def _fetch_youtube_scrape(query: str) -> List[Dict[str, Any]]:
    """Busca YouTube filtrada por 'enviado hoje'. Extrai ytInitialData (melhor esforço)."""
'''
assert OLD_HEAD in s
s = s.replace(OLD_HEAD, NEW_HEAD)
s = s.replace("import json\nimport re\n", "import json\nimport os\nimport re\n")
s = s.replace("from datetime import datetime, timezone", "from datetime import datetime, timedelta, timezone")

OLD_AN = '''        if v["duration"]:
            an.append({"label": "Duração", "value": v["duration"]})'''
NEW_AN = '''        if v.get("likes") is not None:
            an.append({"label": "Curtidas", "value": _fmt_int(v["likes"])})
        if v.get("comments") is not None:
            an.append({"label": "Comentários", "value": _fmt_int(v["comments"])})
        if v["duration"]:
            an.append({"label": "Duração", "value": v["duration"]})'''
assert OLD_AN in s
s = s.replace(OLD_AN, NEW_AN)

OLD_PUB = "published=None, now=now, analytics=an,\n            fit=fit, matched=matched, niche=niche,\n            proof=f'Mostre o que o vídeo"
NEW_PUB = "published=v.get(\"published\"), now=now, analytics=an,\n            fit=fit, matched=matched, niche=niche,\n            proof=f'Mostre o que o vídeo"
assert OLD_PUB in s
s = s.replace(OLD_PUB, NEW_PUB)

s += '''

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
        data = _serper("news", query, tbs=tbs, num=15)
        out = []
        for n in data.get("news", []):
            out.append({"title": n.get("title", ""), "url": n.get("link", ""),
                        "source": n.get("source") or "Google Notícias", "published": None})
        if out:
            return out
    return []


def _serper_questions(seed: str) -> List[Dict[str, Any]]:
    """'As pessoas também perguntam' e buscas relacionadas: perguntas reais no Google agora."""
    data = _serper("search", seed, num=10)
    out = []
    for q in data.get("peopleAlsoAsk", []):
        if q.get("question"):
            out.append({"query": q["question"], "intent": "Pergunta frequente (Google)"})
    for q in data.get("relatedSearches", []):
        if q.get("query"):
            out.append({"query": q["query"], "intent": "Busca relacionada (Google)"})
    return out
'''

OLD_LOOP = '    for sid, data in (("trends", trends), ("news", news), ("youtube", videos),'
NEW_LOOP = '''    # Serper complementa notícias (24h) e perguntas reais do Google quando a chave existe
    if os.getenv("SERPER_API_KEY"):
        extra_news = safe(f"scout:serpernews:{_norm(news_q)}", "news", lambda: _serper_news(news_q))
        seen_t = {_norm(n["title"]) for n in news}
        news = list(news) + [n for n in extra_news if _norm(n["title"]) not in seen_t]
        extra_q = safe(f"scout:serperq:{_norm(seed)}", "suggest", lambda: _serper_questions(seed))
        extra_keys = {_norm(x["query"]) for x in extra_q}
        suggests = list(extra_q) + [q for q in suggests if _norm(q["query"]) not in extra_keys]
''' + OLD_LOOP
assert OLD_LOOP in s
s = s.replace(OLD_LOOP, NEW_LOOP, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched')
