import re

with open("modules/radar/scout.py", "r", encoding="utf-8") as f:
    code = f.read()

# 1. Atualizar PILLARS com a nova categoria de Modelagem
old_pillars = '''PILLARS: List[Dict[str, str]] = [
    {"id": "seguidores", "label": "Para ganhar seguidores",
     "tagline": "Assuntos que o público já procura e fazem estranhos seguirem você."},
    {"id": "engajamento", "label": "Para engajar sua audiência",
     "tagline": "Perguntas reais do seu público, prontas para virar conversa."},
    {"id": "autoridade", "label": "Para gerar autoridade",
     "tagline": "Estudos e dados que provam que você domina o assunto."},
    {"id": "narrativa", "label": "Para endossar sua narrativa",
     "tagline": "Fatos do dia que confirmam a sua tese e a tornam inevitável."},
    {"id": "viral", "label": "Para viralizar",
     "tagline": "O que está explodindo agora, com ponte para o seu negócio."},
]'''

new_pillars = '''PILLARS: List[Dict[str, str]] = [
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
]'''

if old_pillars in code:
    code = code.replace(old_pillars, new_pillars)
    print("PILLARS atualizado com a categoria de Modelagem!")

# 2. Atualizar _iso_dur para retornar tupla (formatado, segundos)
old_iso_dur = '''def _iso_dur(d: str) -> str:
    m = re.match(r"PT(?:(\\d+)H)?(?:(\\d+)M)?(?:(\\d+)S)?", d or "")
    if not m:
        return ""
    h, mi, se = (int(x or 0) for x in m.groups())
    return f"{h}:{mi:02d}:{se:02d}" if h else f"{mi}:{se:02d}"'''

new_iso_dur = '''def _iso_dur(d: str) -> Tuple[str, int]:
    m = re.match(r"PT(?:(\\d+)H)?(?:(\\d+)M)?(?:(\\d+)S)?", d or "")
    if not m:
        return "", 0
    h, mi, se = (int(x or 0) for x in m.groups())
    total_sec = h * 3600 + mi * 60 + se
    formatted = f"{h}:{mi:02d}:{se:02d}" if h else f"{mi}:{se:02d}"
    return formatted, total_sec'''

code = code.replace(old_iso_dur, new_iso_dur)

# 3. Atualizar _fetch_youtube e _fetch_youtube_api com min_duration_sec (filtro anti-shorts) e window_hours flexível
old_yt_block = '''def _fetch_youtube(query: str) -> List[Dict[str, Any]]:
    """YouTube Data API v3 (vídeos das últimas 24h por tração); se indisponível, cai para o scraping."""
    key = os.getenv("SCOUT_YOUTUBE_API_KEY") or os.getenv("YOUTUBE_API_KEY")
    if key:
        try:
            res = _fetch_youtube_api(query, key)
            if res:
                return res
        except Exception:
            pass
    return _fetch_youtube_scrape(query)'''

new_yt_block = '''def _fetch_youtube(query: str, window_hours: Optional[int] = 72, min_duration_sec: int = 180) -> List[Dict[str, Any]]:
    """YouTube Data API v3 (filtra shorts; aceita janela temporal e duração mínima)."""
    key = os.getenv("SCOUT_YOUTUBE_API_KEY") or os.getenv("YOUTUBE_API_KEY")
    if key:
        try:
            res = _fetch_youtube_api(query, key, window_hours=window_hours, min_duration_sec=min_duration_sec)
            if res:
                return res
        except Exception:
            pass
    return _fetch_youtube_scrape(query)'''

code = code.replace(old_yt_block, new_yt_block)

# Atualizar corpo de _fetch_youtube_api
pattern_api = re.compile(r'def _fetch_youtube_api\(query: str, key: str.*?\n    return out', re.DOTALL)
new_api_body = '''def _fetch_youtube_api(query: str, key: str, window_hours: Optional[int] = 72, min_duration_sec: int = 180) -> List[Dict[str, Any]]:
    params: Dict[str, Any] = {
        "part": "snippet", "q": query, "type": "video", "order": "viewCount", "maxResults": 20,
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
    return out'''

code = pattern_api.sub(new_api_body, code)

# 4. Atualizar _script para ter 'modelagem'
old_enemy = '''    enemy = {
        "seguidores": "o conteúdo genérico que ninguém lembra no dia seguinte",
        "engajamento": "a dúvida que o mercado deixa sem resposta",
        "autoridade": "a opinião sem evidência que domina o seu setor",
        "narrativa": "a versão confortável que o mercado repete",
        "viral": "o barulho que passa sem deixar posicionamento",
    }[pillar]'''

new_enemy = '''    enemy = {
        "seguidores": "o conteúdo genérico que ninguém lembra no dia seguinte",
        "engajamento": "a dúvida que o mercado deixa sem resposta",
        "autoridade": "a opinião sem evidência que domina o seu setor",
        "narrativa": "a versão confortável que o mercado repete",
        "viral": "o conteúdo superficial sem profundidade",
        "modelagem": "o erro de tentar reinventar a roda sem estudar os formatos campeões de audiência",
    }.get(pillar, "o amadorismo sem método")'''

code = code.replace(old_enemy, new_enemy)

# 5. Atualizar collect_scout para incluir a busca e povoamento de 'modelagem'
old_collect_body = '''    query_followers = f"{seed} como crescer OR {seed} tutorial OR {seed} dicas"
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
        )'''

new_collect_body = '''    query_followers = f"{seed} como crescer OR {seed} tutorial OR {seed} dicas"
    query_viral = f"{seed} polemica OR {seed} segredo OR {seed} novo algoritmo OR {seed} o fim"
    query_modelagem = f"{seed} marketing digital OR {seed} vendas OR {seed} posicionamento"
    query_news = f"{seed} mercado OR {seed} empresas OR {seed} estrategia"
    query_studies = f"{seed} gestao estrategia mercado"
    query_questions = seed

    with ThreadPoolExecutor(max_workers=7) as pool:
        f_tr = pool.submit(safe, "scout:trends", "trends", _fetch_trends)
        f_nw = pool.submit(safe, f"scout:news:{_norm(query_news)}", "news", lambda: _fetch_news_24h(query_news))
        # Vídeos longos de topo de funil (>= 3 min, sem shorts)
        f_yt_f = pool.submit(safe, f"scout:yt_fol:{_norm(query_followers)}", "youtube", lambda: _fetch_youtube(query_followers, window_hours=168, min_duration_sec=180))
        # Vídeos longos de alto debate (>= 3 min, sem shorts)
        f_yt_v = pool.submit(safe, f"scout:yt_vir:{_norm(query_viral)}", "youtube", lambda: _fetch_youtube(query_viral, window_hours=168, min_duration_sec=180))
        # Vídeos mais vistos de todos os tempos do nicho para modelagem (>= 3 min, sem shorts)
        f_yt_m = pool.submit(safe, f"scout:yt_mod:{_norm(query_modelagem)}", "youtube", lambda: _fetch_youtube(query_modelagem, window_hours=None, min_duration_sec=180))
        f_st = pool.submit(safe, f"scout:studies:{_norm(query_studies)}", "studies", lambda: _fetch_studies(query_studies))
        f_sg = pool.submit(safe, f"scout:sg:{_norm(query_questions)}", "suggest", lambda: _fetch_suggestions(query_questions))

        trends, news, yt_followers, yt_viral, yt_modelagem, studies, suggests = (
            f.result() for f in (f_tr, f_nw, f_yt_f, f_yt_v, f_yt_m, f_st, f_sg)
        )'''

code = code.replace(old_collect_body, new_collect_body)

# Adicionar povoamento de buckets["modelagem"] logo após o loop de viral
model_block = '''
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
'''

if "buckets[\"modelagem\"].append" not in code:
    code = code.replace('# Ordenação por fit e limitação ao per_pillar', model_block + '\n    # Ordenação por fit e limitação ao per_pillar')

with open("modules/radar/scout.py", "w", encoding="utf-8") as f:
    f.write(code)

print("modules/radar/scout.py atualizado com sucesso com anti-shorts e pilar de modelagem!")
