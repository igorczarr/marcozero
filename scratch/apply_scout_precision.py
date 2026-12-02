import re

with open("modules/radar/scout.py", "r", encoding="utf-8") as f:
    code = f.read()

# 1. Adicionar o filtro de ruído no início das utilidades
noise_filter_code = '''NOISE_TERMS = {
    "futebol", "escalacao", "escalacoes", "palmeiras", "vasco", "flamengo", "corinthians",
    "sao paulo", "santos", "gremio", "internacional", "cruzeiro", "atletico", "botafogo",
    "brighton", "manchester", "chelsea", "arsenal", "liverpool", "barcelona", "real madrid",
    "futsal", "campeonato", "rodada", "tabela", "gol", "gols", "jogo", "jogos", "placar",
    "novela", "bbb", "reality", "fofoca", "atriz", "ator", "celebridade", "cantor", "cantora",
    "show", "ingresso", "ingressos", "loterias", "mega-sena", "resultado do jogo", "copa",
    "horoscopo", "signo", "governo federal", "inss", "assinatura gov", "beneficio", "clube",
    "eva mendes", "lutador", "ufc", "lutadores", "treino de", "eliminatorias"
}

def is_noise(text: str) -> bool:
    """Bloqueia temas de futebol, celebridades, novelas, fofoca e ruído aleatório."""
    norm = _norm(text)
    for term in NOISE_TERMS:
        if re.search(r'\\b' + re.escape(term) + r'\\b', norm):
            return True
    return False
'''

if "def is_noise(" not in code:
    code = code.replace("# ----------------------------------------------------------------------------- utilidades",
                        "# ----------------------------------------------------------------------------- utilidades\n" + noise_filter_code)

# 2. Refatorar a função de busca no YouTube para aceitar ordenação e parâmetros opcionais
old_fetch_yt = '''def _fetch_youtube_api(query: str, key: str) -> List[Dict[str, Any]]:
    since = (datetime.now(timezone.utc) - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")
    r = requests.get("https://www.googleapis.com/youtube/v3/search", params={
        "part": "snippet", "q": query, "type": "video", "order": "viewCount", "maxResults": 15,
        "publishedAfter": since, "regionCode": "BR", "relevanceLanguage": "pt", "key": key,
    }, timeout=HTTP_TIMEOUT)'''

new_fetch_yt = '''def _fetch_youtube_api(query: str, key: str, window_hours: int = 72) -> List[Dict[str, Any]]:
    since = (datetime.now(timezone.utc) - timedelta(hours=window_hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
    r = requests.get("https://www.googleapis.com/youtube/v3/search", params={
        "part": "snippet", "q": query, "type": "video", "order": "viewCount", "maxResults": 15,
        "publishedAfter": since, "regionCode": "BR", "relevanceLanguage": "pt", "key": key,
    }, timeout=HTTP_TIMEOUT)'''

if old_fetch_yt in code:
    code = code.replace(old_fetch_yt, new_fetch_yt)

# 3. Reescrever a função collect_scout para montar os 5 pilares com precisão cirúrgica no nicho
# Vamos localizar o início de collect_scout e seu corpo
collect_start = code.find("def collect_scout(profile: Dict[str, Any]")
if collect_start != -1:
    # Achar onde termina collect_scout (antes de _fetch_news_24h)
    next_def = code.find("def _fetch_news_24h(", collect_start)
    assert next_def != -1, "Não encontrou _fetch_news_24h"

    new_collect = '''def collect_scout(profile: Dict[str, Any], force: bool = False, per_pillar: int = 6) -> Dict[str, Any]:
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
    for sid, name, why in (
        ("tiktok", "TikTok Creative Center", "Exige credencial oficial de parceiro. Não conectado."),
        ("ads", "Google Ads (Keyword Planner)", "Exige conta Google Ads conectada."),
    ):
        sources[sid] = {"id": sid, "name": name, "url": None, "status": "not_connected",
                        "count": 0, "error": None, "notice": why}

    def safe(key: str, sid: str, loader):
        try:
            res, _ = _cached(key, loader, force, ttl=900)
            return res
        except Exception as exc:
            sources[sid].update(status="error", error=str(exc)[:140])
            return []

    # Queries altamente qualificadas no nicho (zero aleatoriedade)
    query_followers = f"{seed} como crescer OR {seed} tutorial OR {seed} dicas"
    query_viral = f"{seed} segredo OR {seed} polemica OR {seed} novo algoritmo OR {seed} o fim"
    query_news = f"{seed} mercado OR {seed} empresas OR {seed} estrategia"
    query_studies = f"{seed} gestao estrategia mercado"
    query_questions = seed

    with ThreadPoolExecutor(max_workers=6) as pool:
        f_tr = pool.submit(safe, "scout:trends", "trends", _fetch_trends)
        f_nw = pool.submit(safe, f"scout:news:{_norm(query_news)}", "news", lambda: _fetch_news_24h(query_news))
        f_yt_f = pool.submit(safe, f"scout:yt_fol:{_norm(query_followers)}", "youtube", lambda: _fetch_youtube(query_followers))
        f_yt_v = pool.submit(safe, f"scout:yt_vir:{_norm(query_viral)}", "youtube", lambda: _fetch_youtube(query_viral))
        f_st = pool.submit(safe, f"scout:studies:{_norm(query_studies)}", "studies", lambda: _fetch_studies(query_studies))
        f_sg = pool.submit(safe, f"scout:sg:{_norm(query_questions)}", "suggest", lambda: _fetch_suggestions(query_questions))

        trends, news, yt_followers, yt_viral, studies, suggests = (
            f.result() for f in (f_tr, f_nw, f_yt_f, f_yt_v, f_st, f_sg)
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

    return {
        "generated_at": _iso(now),
        "version": SCOUT_VERSION,
        "niche": niche,
        "pillars": [{**p, "count": len(buckets[p["id"]]), "items": buckets[p["id"]]} for p in PILLARS],
        "sources": list(sources.values()),
    }
'''

    code = code[:collect_start] + new_collect + "\n\n" + code[next_def:]
    with open("modules/radar/scout.py", "w", encoding="utf-8") as f:
        f.write(code)
    print("modules/radar/scout.py refatorado com sucesso com direcionamento por nicho e anti-ruído!")
else:
    print("collect_scout não encontrado.")
