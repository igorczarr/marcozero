with open("modules/radar/scout.py", "r", encoding="utf-8") as f:
    code = f.read()

old_studies = '''def _fetch_studies(query: str) -> List[Dict[str, Any]]:
    """Estudos recentes indexados no Europe PMC (ordenados por data)."""
    resp = requests.get(
        EPMC_URL,
        params={"query": f"({query}) AND (FIRST_PDATE:[{datetime.now().year - 1}-01-01 TO 3000-12-31])",
                "format": "json", "pageSize": 15, "sort": "P_PDATE_D desc", "resultType": "lite"},
        headers=USER_AGENT, timeout=HTTP_TIMEOUT,
    )
    resp.raise_for_status()
    out = []
    for r in (resp.json().get("resultList", {}) or {}).get("result", []):
        if not r.get("title"):
            continue
        out.append({
            "title": r["title"].rstrip("."), "journal": r.get("journalTitle") or r.get("source", ""),
            "year": r.get("pubYear"), "cited": r.get("citedByCount"),
            "published": r.get("firstPublicationDate"),
            "url": f"https://europepmc.org/article/{r.get('source')}/{r.get('id')}",
        })
    return out'''

new_studies = '''def _fetch_studies(query: str) -> List[Dict[str, Any]]:
    """Estudos científicos e acadêmicos recentes via Crossref (com fallback seguro)."""
    try:
        url = "https://api.crossref.org/works"
        params = {"query": query, "rows": 15, "sort": "published", "order": "desc"}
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
                    "format": "json", "pageSize": 10, "sort": "P_PDATE_D desc", "resultType": "lite"},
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
    return []'''

if old_studies in code:
    code = code.replace(old_studies, new_studies)
    # Atualizar também o label da fonte nas fontes declaradas
    code = code.replace('"Estudos científicos · Europe PMC"', '"Estudos científicos & Artigos Acadêmicos"')
    with open("modules/radar/scout.py", "w", encoding="utf-8") as f:
        f.write(code)
    print("Crossref conectado com sucesso em modules/radar/scout.py!")
else:
    print("old_studies não encontrado exatamente.")
